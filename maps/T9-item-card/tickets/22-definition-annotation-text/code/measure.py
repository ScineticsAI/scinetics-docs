#!/usr/bin/env python3
"""T9-22 text measurement: full pass over the four source groups (sample phase first, timed). usage: measure.py SOURCE OUTJSON [--sample N]
SOURCE = interpro | pfam | go | pubchem"""
import collections, json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib22 as L
import pyarrow.parquet as pq

src, outp = sys.argv[1], sys.argv[2]
SAMPLE = int(sys.argv[sys.argv.index("--sample") + 1]) if "--sample" in sys.argv else 0
T0 = time.time()


def take(it, n):
    for i, x in enumerate(it):
        if n and i >= n: return
        yield x


def interpro():
    c = collections.Counter(); tot = collections.Counter()
    for o, rid, p, raw in take(L.iter_unit(L.UNIT["interpro"]), SAMPLE):
        c["records"] += 1; c["event_" + str(p["event_type"])] += 1
        tot["raw_bytes"] += len(raw or b"")
        if p["event_type"] != "entry": continue
        a = p["abstract_text"]; cl = L.clean_abstract(a)
        tot["name_chars"] += len(p["name"] or "")
        if a and a.strip(): c["with_abstract"] += 1
        tot["abstract_raw_chars"] += len(a or ""); tot["abstract_clean_chars"] += len(cl)
        if re.search(r"\[\s*\]|\(\s*\)", cl): c["residual_empty_brackets"] += 1
        if re.search(r"\[[\s,;]+\]", a or ""): c["had_cite_artifact"] += 1
        for x in p["cross_references"] or []:
            c["xref_" + ("PUBMED" if x["database"] == "PUBMED" else "other")] += 1
            if x["database"] != "PUBMED": c["xrefdb_" + x["database"]] += 1
        for x in p["relationships"] or []: c["rel_" + x["kind"]] += 1
        c["entry_type_" + str(p["entry_type"])] += 1
        if cl and len(cl) < 64: c["abstract_lt_64"] += 1
    return dict(counts=dict(c), totals=dict(tot))


def pfam():
    R = {}
    for k in ("pfam_clans", "pfam_hmmdat", "pfam_hmm", "pfam_seed", "pfam_txt", "pfam_version"):
        c = collections.Counter(); t0 = time.time()
        for o, rid, p, raw in take(L.iter_unit(L.UNIT[k]), SAMPLE):
            c["records"] += 1; c["raw_bytes"] += len(raw or b"")
            if k == "pfam_txt":
                f = p["fields"]
                cm = "" if (f["field_8"] or "").strip() == "NULL" else (f["field_8"] or "")      # NULL is the database dump's empty marker
                c["desc_chars"] += len(f["field_4"] or ""); c["comment_chars"] += len(cm); c["comment_nonempty"] += bool(cm.strip()); c["comment_NULL"] += int(not cm.strip())
                c["alignment_consensus_chars"] += len(f["field_36"] or "") + len(f["field_37"] or "")
            elif k == "pfam_seed":
                gf, hb, rest = L.seed_header(raw)
                c["gf_header_bytes"] += hb; c["rest_bytes_alignment"] += rest
                tags = set()
                for tag, v in gf:
                    c["gf_chars_" + tag] += len(v); tags.add(tag)
                for tag in tags: c["gf_has_" + tag] += 1
            elif k == "pfam_hmm":
                txt = (raw or b"").decode("utf-8", "replace")
                i = txt.find("\nHMM ")
                i = i if i > 0 else len(txt)
                c["hmm_header_bytes"] += i; c["hmm_matrix_bytes"] += len(txt) - i
            elif k == "pfam_hmmdat":
                c["text_chars"] += len((raw or b"").decode("utf-8", "replace"))
            elif k == "pfam_clans":
                c["payload_repr_chars"] += len(str(p))
        c["seconds"] = round(time.time() - t0, 2)
        R[k] = dict(c)
    return R


def go():
    R = {}
    c = collections.Counter(); tot = collections.Counter()
    for o, rid, p, raw in take(L.iter_unit(L.UNIT["go_obo"]), SAMPLE):
        c["records"] += 1; c["stanza_" + str(p["stanza_type"])] += 1
        if p["stanza_type"] != "Term": continue
        tg = L.go_tags(p["tags"]); d, refs = L.split_def(p["definition"])
        c["obsolete" if p["is_obsolete"] else "live"] += 1
        tot["def_chars"] += len(d); tot["def_ref_chars"] += len(refs); tot["name_chars"] += len(p["name"] or "")
        tot["raw_bytes"] += len(raw or b""); c["with_def"] += bool(d)
        for k, v in tg.items(): c["tag_" + k] += len(v)
        tot["comment_chars"] += sum(len(x) for x in tg.get("comment", [])); tot["synonym_chars"] += sum(len(x) for x in tg.get("synonym", []))
        if p["is_obsolete"] and d.startswith("OBSOLETE"): c["obsolete_def_boilerplate"] += 1
    R["obo"] = dict(counts=dict(c), totals=dict(tot))
    c = collections.Counter(); tot = collections.Counter(); pref = collections.Counter()
    for o, rid, p, raw in take(L.iter_unit(L.UNIT["go_owl"]), SAMPLE):
        c["records"] += 1; et = p["element_type"].split("}")[-1]; c["et_" + et] += 1
        tot["raw_bytes"] += len(raw or b"")
        if et == "Class":
            u = p["subject_uri"] or p["source_record_id"] or ""
            pre = re.sub(r"_[^_/]*$", "", u.rsplit("/", 1)[-1]) if "/obo/" in u else "other"
            pref[pre] += 1
            for pr in p["properties"] or []:
                pn = pr["predicate"].split("}")[-1]
                c["prop_" + pn] += 1
                if pr["text"]: tot["propchars_" + pn] += len(pr["text"])
    R["owl"] = dict(counts=dict(c), totals=dict(tot), class_prefix=dict(pref.most_common(30)))
    return R


def pubchem():
    rows = pq.read_table(L.V2 + L.PCDS + ".parquet").to_pylist()
    c = collections.Counter(); tot = collections.Counter(); pairs = collections.Counter(); srcs = collections.Counter(); ncid = collections.Counter()
    for r in rows:
        for o, rid, p, raw in take(L.iter_unit(r["output"]), SAMPLE):
            c["records"] += 1; tot["raw_bytes"] += len(raw or b"")
            pairs[(p["source_name"], p["description"], p["license_note"], p["license_url"])] += 1
            srcs[p["source_name"]] += 1
            nm = (p["name"] or "").strip(); tv = [x for x in (p["text_values"] or []) if isinstance(x, str)]
            tot["name_chars"] += len(nm); tot["tv_chars"] += sum(len(x) for x in tv); c["tv_values"] += len(tv)
            nov = [x for x in tv if x.strip() and x.strip() != nm]
            c["tv_equal_name"] += sum(1 for x in tv if x.strip() == nm); c["tv_other_values"] += len(nov); tot["tv_other_chars"] += sum(len(x) for x in nov)
            c["rec_with_other_tv"] += bool(nov)
            lc = p["linked_cids"] or []
            ncid[min(len(lc), 3)] += 1
            if not (p["description"] or "").strip(): c["no_description"] += 1
            if not nm: c["no_name"] += 1
        if SAMPLE and c["records"] >= SAMPLE: break
    return dict(counts=dict(c), totals=dict(tot), n_cids_hist=dict(ncid), sources=dict(srcs.most_common(40)),
                distinct_source_desc_license=len(pairs), top_pairs=[dict(source=k[0], description=(k[1] or "")[:200], license_note=k[2], license_url=k[3], records=v) for k, v in pairs.most_common(25)])


res = dict(interpro=interpro, pfam=pfam, go=go, pubchem=pubchem)[src]()
res["_run"] = dict(source=src, sample_n=SAMPLE or None, seconds=round(time.time() - T0, 1))
os.makedirs(os.path.dirname(outp), exist_ok=True)
json.dump(res, open(outp, "w"), indent=1, default=str)
print(src, json.dumps(res["_run"]))

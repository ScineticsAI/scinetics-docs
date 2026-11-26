#!/usr/bin/env python3
"""T9-22: compound annotation segment (kind `pc_annotation`) from pubchem-description-text.
usage: build_pcseg.py extract OUT TAG | lookup OUT TAG | seg OUT TAG
extract: all 430,202 records -> OUT/TAG/side/pc_records.parquet (one row per record; licence class per record from the record's own licence note)
lookup:  sharded over the compound items of T9-05 (RESOURCE_SHARD_INDEX/COUNT): item, base hash, split, hold state for the CIDs that have exactly one record CID
seg:     join, cap, screen, write seg/pc_annotation, ledger/pcdesc, retag table."""
import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
import collections, glob, hashlib, json, re, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import lib22 as L, render22 as R, build22 as B

CPD = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111"
T915 = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-15-cpd-facets-20261112"
NC_RE = re.compile(r"non-?commercial|by-nc|\bnc\b|share-?alike|\bnd\b|no-?deriv|commercial purposes", re.I)
PERM_RE = re.compile(r"\bCC0\b|public domain|free of copyright|Creative Commons Attribution(?!.{0,6}non)|\bCC[- ]BY\b(?!-?NC)", re.I)
SHARD = (int(os.environ.get("RESOURCE_SHARD_INDEX", 0)), int(os.environ.get("RESOURCE_SHARD_COUNT", 1)))


def classify(source, note, url, reg):
    """-> (tag_class, string found, rule). The record's own note is read first; no note: the T9-13 row of the same source (ChEBI), else 'unverified'."""
    if note and NC_RE.search(note): return "INTERNAL_RESEARCH_USER_APPROVED", note, "note_has_NC_SA_ND_or_commercial_restriction"
    if note and PERM_RE.search(note): return "CLEAN_ALLOW", note, "note_has_permissive_term"
    if note: return "INTERNAL_RESEARCH_USER_APPROVED", note, "note_present_without_permissive_licence_term"
    if source == "ChEBI": return reg["chebi"]["tag_class"], reg["chebi"]["string"], "T9-13 row C07 (record has no licence note)"
    return "INTERNAL_RESEARCH_USER_APPROVED", "unverified (record carries %s)" % ("only a licence URL " + url if url else "no licence note or URL"), "none_found"


def extract(out):
    reg = B.licence_registry()
    rows = pq.read_table(L.V2 + L.PCDS + ".parquet").to_pylist()
    cols = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: r["key"]):
        for o, rid, p, raw in L.iter_unit(r["output"]):
            tv = [t for t in (p["text_values"] or []) if isinstance(t, str)]
            lc = p["linked_cids"] or []
            cls, string, rule = classify(p["source_name"], p["license_note"], p["license_url"], reg)
            for k, v in (("record_id", rid), ("ordinal", o), ("source_name", p["source_name"]), ("source_id", p["source_id"]), ("name", p["name"]), ("text", "\x1f".join(tv)),
                         ("n_cids", len(lc)), ("cid", lc[0] if len(lc) == 1 else None), ("cids", lc), ("licence_class", cls), ("licence_string", string), ("licence_rule", rule),
                         ("license_note", p["license_note"]), ("license_url", p["license_url"]), ("cited_chars", len(p["name"] or "") + sum(len(t) for t in tv))):
                cols[k].append(v)
    t = pa.table(dict(cols))
    assert len(set(cols["record_id"])) == t.num_rows, "duplicate record_id"
    B_ = out + "/side"; os.makedirs(B_, exist_ok=True)
    pq.write_table(t, B_ + "/pc_records.parquet.tmp", compression="zstd"); os.replace(B_ + "/pc_records.parquet.tmp", B_ + "/pc_records.parquet")
    print("records", t.num_rows)


def lookup(out):
    recs = pq.read_table(out + "/side/pc_records.parquet", columns=["cid"])["cid"]
    want = pa.array(sorted({c for c in recs.to_pylist() if c is not None}), pa.int64())
    wants = pc.cast(want, pa.string())
    held = set(pq.read_table(CPD + "/patch/isolation_hold/held_cids.parquet", columns=["cid"])["cid"].to_pylist()) | set(pq.read_table(CPD + "/patch/isolation_hold/held_dev_test.parquet", columns=["cid"])["cid"].to_pylist())
    prot = set(pq.read_table(CPD + "/patch/isolation_hold/protected_keys.parquet", columns=["inchikey"])["inchikey"].to_pylist())
    fs = sorted(glob.glob(CPD + "/items/build3/*.parquet")); f5 = {os.path.basename(f): f for f in glob.glob(T915 + "/items/final/*.parquet")}
    ai = {os.path.basename(f): f for f in glob.glob(CPD + "/anchor_index/*.parquet")}
    res = collections.defaultdict(list); n_in = 0
    for i, f in enumerate(fs):
        if i % SHARD[1] != SHARD[0]: continue
        bn = os.path.basename(f)
        t = pq.read_table(f, columns=["item_id", "anchor_value", "content_sha256", "recipe_id", "recipe_version", "split", "license_id", "license_ids", "l1_unit_id", "l1_unit_row"],
                          filters=[("anchor_ns", "=", "pubchem_cid")]) if False else pq.read_table(f, columns=["item_id", "anchor_ns", "anchor_value", "content_sha256", "recipe_id", "recipe_version", "split", "license_id", "license_ids", "l1_unit_id", "l1_unit_row"])
        m = pc.and_(pc.is_in(t["anchor_value"], value_set=wants), pc.equal(t["anchor_ns"], "pubchem_cid"))
        t = t.filter(m)
        if t.num_rows == 0: continue
        a = pq.read_table(ai[bn], columns=["cid", "inchikey"]) if bn in ai else None
        ik = dict(zip(a["cid"].to_pylist(), a["inchikey"].to_pylist())) if a is not None else {}
        v5 = {}
        if bn in f5:
            t5 = pq.read_table(f5[bn], columns=["item_id", "content_sha256", "recipe_version"]); v5 = dict(zip(t5["item_id"].to_pylist(), zip(t5["content_sha256"].to_pylist(), t5["recipe_version"].to_pylist())))
        d = t.to_pylist(); n_in += len(d)
        for r in d:
            c = r["anchor_value"]; key = ik.get(c)
            r["held"] = (c in held) or (key in prot if key else False); r["inchikey"] = key
            r["v5_sha256"], r["v5_version"] = v5.get(r["item_id"], (None, None))
            for k, v in r.items(): res[k].append(v)
    p = out + "/side/cpd_lookup"; os.makedirs(p, exist_ok=True)
    pq.write_table(pa.table(dict(res)) if res else pa.table({"item_id": pa.array([], pa.string())}), "%s/part-%03d.parquet.tmp" % (p, SHARD[0]), compression="zstd")
    os.replace("%s/part-%03d.parquet.tmp" % (p, SHARD[0]), "%s/part-%03d.parquet" % (p, SHARD[0]))
    print("shard", SHARD, "items matched", n_in)


def seg(out, tag_dir):
    from tokenizers import Tokenizer
    from ops.pool_mvp_v1 import screen_v1 as SCR
    tok = Tokenizer.from_file(B.TOK); sc = SCR.Screener("/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1")
    reg = B.licence_registry(); t0 = time.time()
    rec = pq.read_table(out + "/side/pc_records.parquet").to_pylist()
    lk = {}
    for f in sorted(glob.glob(out + "/side/cpd_lookup/part-*.parquet")):
        for r in pq.read_table(f).to_pylist():
            assert r["anchor_value"] not in lk, ("duplicate cpd item", r["anchor_value"]); lk[r["anchor_value"]] = r
    chebi_cids = set(pq.read_table(T915 + "/side/chebi.parquet", columns=["cid"])["cid"].to_pylist())
    led = []; st = collections.Counter(); by_cid = collections.defaultdict(list)
    def L_(r, state, detail="", item_id="", rep=0):
        led.append(("pcdesc", "pubchem-description-text", r["record_id"], r["ordinal"], state, detail, item_id, r["cited_chars"], rep)); st["ledger_" + state] += 1
    for r in rec:
        if not r["text"].strip(): L_(r, "empty_text"); continue
        if r["n_cids"] == 0: L_(r, "no_anchor", "no_linked_cid"); continue
        if r["n_cids"] > 1: L_(r, "ambiguous_secondary_accession_candidate", "record_links_%d_cids_kept_as_candidate" % r["n_cids"]); continue
        c = str(r["cid"])
        if c not in lk: L_(r, "accession_not_in_built_items", "cid_has_no_compound_item"); continue
        if lk[c]["held"]: L_(r, "isolation_hold", "protected_molecule_item"); continue
        by_cid[c].append(r)
    segrows = []; ev = []; tok_total = 0
    for c in sorted(by_cid, key=int):
        item = lk[c]; rs = sorted(by_cid[c], key=lambda r: (r["source_name"], r["source_id"] or "", r["record_id"]))
        seen_lines = {}; cand = []
        for r in rs:
            line, txt = R.pc_line(r["source_name"], r["source_id"], r["name"], r["text"].split("\x1f"))
            if line in seen_lines: L_(r, "merged_into_other_row", "identical_line_for_same_cid", item["item_id"]); continue
            seen_lines[line] = r; cand.append((r["record_id"], 2 if True else 0, line, r))
        sel, tot = R.select(item["item_id"], "pc_annotation", [(x[0], x[1], x[2]) for x in cand], R.CAPS["section"])
        keep = {k for k, e, t in sel}
        for rid_, e, line, r in cand:
            if rid_ not in keep: L_(r, "facet_truncated", "more_than_%d_annotations_for_cid" % R.CAPS["section"], item["item_id"])
        lines = [(k, t, next(x[3] for x in cand if x[0] == k)) for k, e, t in sorted(sel, key=lambda x: next((x2[3]["source_name"], x2[3]["source_id"] or "", x2[0]) for x2 in cand if x2[0] == x[0]))]
        # screen: drop the lines that hit (exact), then the rest is screened again as a whole
        def render(ls): return R.PC_HEAD + "".join(l[1] + "\n" for l in ls)
        text = render(lines)
        sres = sc.screen_body(text)
        th = L.pdb_token_hits(text, sc.pdb)
        if th: sres.append(("pdb_token", "HIT_EXACT", "pdb_id " + th[0]))
        for chn, res, evd in sres:
            st["screen_%s:%s" % (chn, res)] += 1
            if res != "PASS_SCOPED": ev.append((item["item_id"], item["split"], chn, res, evd or ""))
        if any(res == "HIT_EXACT" for chn, res, evd in sres):
            keep2 = []
            for l in lines:
                if any(res == "HIT_EXACT" for chn, res, evd in sc.screen_body(R.PC_HEAD + l[1] + "\n")) or L.pdb_token_hits(l[1], sc.pdb): L_(l[2], "isolation_hold", "protected_exact_line", item["item_id"]); st["lines_withheld_protected"] += 1
                else: keep2.append(l)
            lines = keep2; text = render(lines)
            if any(res == "HIT_EXACT" for chn, res, evd in sc.screen_body(text)) or L.pdb_token_hits(text, sc.pdb): lines = []
        if not lines: continue
        text = render(lines); b = text.encode("utf-8")
        classes = [lines[i][2]["licence_class"] for i in range(len(lines))]
        tclass = "INTERNAL_RESEARCH_USER_APPROVED" if "INTERNAL_RESEARCH_USER_APPROVED" in classes else "CLEAN_ALLOW"
        ntok = len(tok.encode(text).ids); tok_total += ntok
        segrows.append(dict(item_id=item["item_id"], anchor_ns="pubchem_cid", anchor_value=c, kind="pc_annotation", base_sha256=item["content_sha256"], base_recipe=item["recipe_id"], base_recipe_version=int(item["recipe_version"]),
                            base_v5_sha256=item["v5_sha256"], base_v5_version=item["v5_version"], append_text=text, append_sha256=hashlib.sha256(b).hexdigest(), n_bytes=len(b), n_chars=len(text), n_tokens_text=ntok,
                            split=item["split"], evidence_level=2, license_id=tclass, src_dataset="pubchem-description-text", src_record_id=lines[0][2]["record_id"], n_records=len(lines),
                            record_ids=[l[0] for l in lines], base_license_id=item["license_id"], build_id=B.BUILD_ID, build_seed=L.SEED))
        for l in lines:
            L_(l[2], "referenced", "", item["item_id"], len(l[1])); st["lines"] += 1
            st["chebi_source_with_t915_chebi_facet"] += int(l[2]["source_name"] == "ChEBI" and l[2]["cid"] in chebi_cids)
            st["chebi_source_lines"] += int(l[2]["source_name"] == "ChEBI")
        st["items_with_section"] += 1; st["bytes"] += len(b); st["chars"] += len(text); st["split_" + item["split"]] += 1
    st["tokens"] = tok_total; st["seconds"] = round(time.time() - t0, 1)
    d = out + "/seg/pc_annotation"; os.makedirs(d, exist_ok=True)
    cols = {k: [r[k] for r in segrows] for k in segrows[0]}
    pq.write_table(pa.table(cols), d + "/part-0.parquet.tmp", compression="zstd"); os.replace(d + "/part-0.parquet.tmp", d + "/part-0.parquet")
    assert len({l[2] for l in led}) == len(led), "duplicate ledger key"
    os.makedirs(out + "/ledger", exist_ok=True)
    pq.write_table(pa.Table.from_pylist([dict(zip(B.LEDGER_T.names, r)) for r in led], schema=B.LEDGER_T), out + "/ledger/pcdesc.parquet", compression="zstd")
    os.makedirs(out + "/events", exist_ok=True)
    pq.write_table(pa.Table.from_pylist([dict(zip(B.EV_T.names, r)) for r in ev], schema=B.EV_T), out + "/events/pcdesc.parquet", compression="zstd")
    os.makedirs(out + "/stats", exist_ok=True); json.dump(dict(st), open(out + "/stats/pcdesc.json", "w"), indent=1, sort_keys=True)
    # licence retag table: one row per source
    g = collections.OrderedDict()
    for r in rec:
        k = r["source_name"]; x = g.setdefault(k, dict(source_name=k, records=0, licence_class=r["licence_class"], licence_string=r["licence_string"], rule=r["licence_rule"], license_url=r["license_url"]))
        x["records"] += 1
        if not (x["licence_class"] == r["licence_class"] and x["licence_string"] == r["licence_string"]): x["mixed"] = x.get("mixed", 0) + 1
    os.makedirs(out + "/license_retag", exist_ok=True)
    json.dump(list(g.values()), open(out + "/license_retag/pc_sources.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps(dict(st)))


if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2] + "/" + sys.argv[3]
    dict(extract=extract, lookup=lookup, seg=seg)[mode](out) if mode != "seg" else seg(out, None)

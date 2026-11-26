#!/usr/bin/env python3
"""T9-22 builder: definition items (InterPro, Pfam, GO) and PubChem source notes, plus the compound annotation segment.
usage: build22.py defs OUT TAG [--limit N]      items, facets, bodies, ledger for interpro / pfam / go / pcsrc
       build22.py pcsrc-only is part of defs. The compound segment is built by build_pcseg.py.
Rules are in render22.py (recipe `defn-pack` v1). Nothing here reads a clock or a random source except `time` for stats."""
import os, sys
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"; os.execv(sys.executable, [sys.executable, "-s"] + sys.argv)
import collections, csv, hashlib, json, re, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import pyarrow as pa, pyarrow.parquet as pq
import lib22 as L, render22 as R

TOK = "/nas/nas8/users/wzc/models/Qwen3.5-27B-h100-replica-20261023/tokenizer.json"
TICKETS = HERE + "/../.."
BUILD_ID = "t9-22-defn-text-20261112"
RECIPE_SHA = hashlib.sha256(open(HERE + "/render22.py", "rb").read() + open(HERE + "/lib22.py", "rb").read()).hexdigest()
DS = dict(interpro="source-1b5a15586ce7", pfam="source-0975d15c28a0", go="source-545bc49813eb", pcsrc="pubchem-description-text")
NS = dict(interpro="interpro", pfam="pfam", go="go", pcsrc="pubchem_annotation_source")
ITEM_TYPES = {'item_id': pa.string(), 'logical_id': pa.string(), 'item_type': pa.string(), 'anchor_ns': pa.string(), 'anchor_value': pa.string(),
              'chunk_idx': pa.int64(), 'n_chunks': pa.int64(), 'provenance': pa.string(), 'recipe_id': pa.string(), 'recipe_version': pa.int64(),
              'recipe_code_sha256': pa.string(), 'content_sha256': pa.string(), 'n_chars': pa.int64(), 'n_bytes': pa.int64(), 'n_tokens_text': pa.int64(),
              'facets_total_by_kind': pa.string(), 'facets_kept_by_kind': pa.string(), 'facets_truncated': pa.bool_(), 'withheld_protected': pa.int64(),
              'withheld_license': pa.int64(), 'evidence_best': pa.int64(), 'evidence_worst': pa.int64(), 'license_id': pa.string(),
              'license_ids': pa.list_(pa.string()), 'split': pa.string(), 'exposure_group': pa.string(), 'parent_ids': pa.list_(pa.string()),
              'build_id': pa.string(), 'build_seed': pa.int64(), 'l1_dataset': pa.string(), 'l1_key': pa.string(), 'l1_ordinal': pa.int64(),
              'reviewed': pa.bool_(), 'license_verdict': pa.string(), 'license_mode': pa.string(), 'n_facets': pa.int64(), 'def_chars': pa.int64()}
FACET_T = pa.schema([('item_id', pa.string()), ('facet_idx', pa.int32()), ('facet_kind', pa.string()), ('facet_key', pa.string()), ('l1_dataset', pa.string()), ('l1_record_id', pa.string()),
                     ('evidence_level', pa.int8()), ('license_id', pa.string()), ('state', pa.string()), ('fragment_sha256', pa.string())])
LEDGER_T = pa.schema([('source', pa.string()), ('unit', pa.string()), ('record_id', pa.string()), ('ordinal', pa.int64()), ('state', pa.string()), ('detail', pa.string()), ('item_id', pa.string()),
                      ('cited_chars', pa.int64()), ('repr_chars', pa.int64())])
EV_T = pa.schema([('item_id', pa.string()), ('split', pa.string()), ('channel', pa.string()), ('result', pa.string()), ('evidence', pa.string())])


def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def split_of(ns, value):
    b = int(sha("item-split|%s:%s" % (ns, value))[:8], 16) % 10000
    return "test" if b < 50 else ("dev" if b < 100 else "train")


def licence_registry():
    """licence strings and tag classes read from the T9-13 registry files (nothing typed here)."""
    reg = json.load(open(TICKETS + "/10-protein-bridge-facets/item-license-registry.t913.json"))["sources"]
    rows = {r["id"]: r for r in json.load(open(TICKETS + "/13-licence-verification/licence-table.rows.json"))}
    tc = {r["id"]: r["tag_class"] for r in csv.DictReader(open(TICKETS + "/13-licence-verification/licence-table.csv"))}
    out = {}
    for k, sid in (("go", "F01"), ("interpro", "F03"), ("pfam", "F04")):
        out[k] = dict(row=sid, tag_class=reg[sid]["tag_class"], string=reg[sid]["license_string"], evidence=reg[sid]["evidence"])
    for k, sid in (("pubchem", "C01"), ("chebi", "C07")):
        out[k] = dict(row=sid, tag_class=tc[sid], string=rows[sid]["found"], evidence="tickets/13-licence-verification/licence-table.csv row " + sid + "; " + rows[sid].get("ev_ids", ""))
    return out


class Sink:
    """collects item rows, facets, bodies, ledger rows and screen events for one source"""
    def __init__(self, name, reg, tok, sc):
        self.name, self.reg, self.tok, self.sc = name, reg, tok, sc
        self.items = {k: [] for k in ITEM_TYPES}; self.facets = []; self.bodies = []; self.ledger = []; self.events = []; self.stats = collections.Counter(); self.seen = set()

    def led(self, unit, rid, ordn, state, detail="", item_id="", cited=0, rep=0):
        assert rid not in self.seen, ("duplicate ledger key", rid)
        self.seen.add(rid)
        self.ledger.append((self.name, unit, rid, ordn, state, detail, item_id, cited, rep))
        self.stats["ledger_" + state] += 1

    def add_item(self, ns, value, body, info, anchor_rid, lic_key, parents=(), extra_lic=()):
        item_id = "B:%s:%s" % (ns, value); sp = split_of(ns, value)
        b = body.encode("utf-8"); ch = hashlib.sha256(b).hexdigest()
        sres = self.sc.screen_body(body) if self.sc else []
        if self.sc:
            th = L.pdb_token_hits(body, self.sc.pdb)
            if th: sres.append(("pdb_token", "HIT_EXACT", "pdb_id " + th[0]))
        held = False
        for chn, res, ev in sres:
            self.stats["screen_%s:%s" % (chn, res)] += 1
            if res != "PASS_SCOPED": self.events.append((item_id, sp, chn, res, ev or ""))
            if res == "HIT_EXACT": held = True
        if held:
            self.stats["isolation_hold_items"] += 1
            return item_id, "isolation_hold"
        key = anchor_rid.split(":v2:")[0] if ":v2:" in anchor_rid else anchor_rid.rsplit(":", 1)[0]
        ordn = int(anchor_rid.rsplit(":", 1)[1])
        lic = self.reg[lic_key]; lids = sorted(set(["%s:%s" % (self.reg[k]["tag_class"], k) for k in (lic_key,) + tuple(extra_lic)]))
        tclass = "INTERNAL_RESEARCH_USER_APPROVED" if any(self.reg[k]["tag_class"] != "CLEAN_ALLOW" for k in (lic_key,) + tuple(extra_lic)) else "CLEAN_ALLOW"
        facets = info["facets"]
        row = {'item_id': item_id, 'logical_id': item_id, 'item_type': 'B', 'anchor_ns': ns, 'anchor_value': value, 'chunk_idx': None, 'n_chunks': None, 'provenance': 'rendered',
               'recipe_id': 'defn-pack', 'recipe_version': 1, 'recipe_code_sha256': RECIPE_SHA, 'content_sha256': ch, 'n_chars': len(body), 'n_bytes': len(b),
               'n_tokens_text': len(self.tok.encode(body).ids), 'facets_total_by_kind': json.dumps(info["total"], sort_keys=True), 'facets_kept_by_kind': json.dumps(info["kept"], sort_keys=True),
               'facets_truncated': any(info["total"].get(k, 0) > v for k, v in info["kept"].items()) or bool(info["dropped"]), 'withheld_protected': 0, 'withheld_license': 0,
               'evidence_best': min(f[2] for f in facets), 'evidence_worst': max(f[2] for f in facets), 'license_id': tclass, 'license_ids': lids, 'split': sp,
               'exposure_group': 'ent:%s:%s' % (ns, value), 'parent_ids': ['%s:%s' % (ns, value)] + list(parents), 'build_id': BUILD_ID, 'build_seed': L.SEED,
               'l1_dataset': DS[self.name], 'l1_key': key, 'l1_ordinal': ordn, 'reviewed': False, 'license_verdict': tclass, 'license_mode': 'registry:t913:' + lic["row"],
               'n_facets': len(facets), 'def_chars': info.get("def_chars", 0)}
        for k in self.items: self.items[k].append(row[k])
        for i, (kind, fkey, ev, frag) in enumerate(facets):
            self.facets.append((item_id, i, kind, fkey, DS[self.name], anchor_rid if kind in ("entry", "family", "term", "source") else None, ev, tclass, "rendered", sha(frag)))
        self.bodies.append((item_id, body))
        self.stats["items"] += 1; self.stats["bytes"] += len(b); self.stats["chars"] += len(body); self.stats["tokens"] += row['n_tokens_text']; self.stats["def_chars"] += row["def_chars"]
        self.stats["split_" + sp] += 1; self.stats["lic_" + tclass] += 1
        if row["facets_truncated"]: self.stats["items_truncated"] += 1
        for k, n in info["total"].items():
            self.stats["total_" + k] += n; self.stats["kept_" + k] += info["kept"].get(k, 0)
        return item_id, "item"

    def write(self, out, tag):
        d = "%s/%s" % (out, tag); stem = self.name
        def w(sub, tbl):
            p = "%s/%s" % (d, sub); os.makedirs(p, exist_ok=True)
            pq.write_table(tbl, "%s/%s.parquet.tmp" % (p, stem), compression="zstd"); os.replace("%s/%s.parquet.tmp" % (p, stem), "%s/%s.parquet" % (p, stem))
        order = sorted(range(len(self.items["item_id"])), key=lambda i: self.items["item_id"][i])
        w("items/B/defn-pack-v1", pa.table({k: pa.array([v[i] for i in order], type=ITEM_TYPES[k]) for k, v in self.items.items()}))
        fo = sorted(self.facets, key=lambda r: (r[0], r[1]))
        w("facets/B/defn-pack-v1", pa.Table.from_pylist([dict(zip(FACET_T.names, r)) for r in fo], schema=FACET_T))
        w("bodies", pa.table({"item_id": pa.array([b[0] for b in sorted(self.bodies)], pa.string()), "body": pa.array([b[1] for b in sorted(self.bodies)], pa.string())}))
        w("ledger", pa.Table.from_pylist([dict(zip(LEDGER_T.names, r)) for r in self.ledger], schema=LEDGER_T))
        w("events", pa.Table.from_pylist([dict(zip(EV_T.names, r)) for r in self.events], schema=EV_T))
        os.makedirs(d + "/stats", exist_ok=True)
        json.dump(dict(self.stats), open("%s/stats/%s.json" % (d, stem), "w"), indent=1, sort_keys=True)


# ---------------------------------------------------------------- sources
def do_interpro(S, limit):
    recs = []
    for o, rid, p, raw in L.iter_unit(L.UNIT["interpro"]):
        recs.append((o, rid, p, raw))
        if limit and len(recs) >= limit: break
    names = {p["source_record_id"]: p["name"] for o, rid, p, raw in recs if p["event_type"] == "entry"}
    for o, rid, p, raw in recs:
        if p["event_type"] != "entry":
            S.led("interpro.xml", rid, o, "out_of_recipe", "release_metadata_no_definition" if p["event_type"] == "release" else "list_of_deleted_ids_no_text"); continue
        a = L.abstract_from_xml(raw)
        if a is None: a = L.clean_abstract(p["abstract_text"]); S.stats["abstract_from_payload_fallback"] += 1
        body, info = R.render_interpro(p, a, names)
        cited = len(p["abstract_text"] or "") + len(p["name"] or "")
        item_id, st = S.add_item("interpro", p["source_record_id"], body, info, rid, "interpro")
        if st == "isolation_hold": S.led("interpro.xml", rid, o, "isolation_hold", "protected_exact", "", cited, 0); continue
        S.led("interpro.xml", rid, o, "referenced", "", item_id, cited, info["def_chars"] + info["name_chars"])
        S.stats["cited_abstract_raw_chars"] += len(p["abstract_text"] or ""); S.stats["entries_without_abstract"] += int(not a)


def ws(s):
    return re.sub(r"\s+", " ", s or "").strip()


def do_pfam(S, limit):
    U = L.UNIT
    txt = {}
    for o, rid, p, raw in L.iter_unit(U["pfam_txt"], ["ordinal", "record_id", "payload"]) if False else L.iter_unit(U["pfam_txt"]):
        f = p["fields"]; acc = f["field_1"]
        assert acc not in txt, ("duplicate pfamA.txt accession", acc)
        txt[acc] = (o, rid, f)
        if limit and len(txt) >= limit: break
    clans = {}
    pf0 = L.files(U["pfam_clans"])[0]
    names = [x.name for x in pq.ParquetFile(pf0).schema_arrow.field("payload").type]
    assert len(names) == 5 and names[0].startswith("PF")
    clans[names[0]] = (None, None, (names[1], names[2], names[3], names[4]))          # the first data row is in the field names (T9-10 finding)
    for o, rid, p, raw in L.iter_unit(U["pfam_clans"]):
        v = list(p.values()); acc = v[0]
        assert acc not in clans, ("duplicate clans accession", acc)
        clans[acc] = (o, rid, tuple(v[1:5]))
    S.stats["clans_row_lost_into_field_names"] = 1
    seed = {}
    for o, rid, p, raw in L.iter_unit(U["pfam_seed"]):
        gf, hb, rest = L.seed_header(raw)
        acc = next(v for t, v in gf if t == "AC").split(".")[0]
        assert acc not in seed, ("duplicate seed accession", acc)
        seed[acc] = (o, rid, gf, hb, rest)
    hdat = {}
    for o, rid, p, raw in L.iter_unit(U["pfam_hmmdat"]):
        acc = p["accession"].split(".")[0]
        assert acc not in hdat; hdat[acc] = (o, rid, p)
    S.stats["accessions_txt"] = len(txt); S.stats["accessions_seed"] = len(seed); S.stats["accessions_hmmdat"] = len(hdat); S.stats["accessions_clans"] = len(clans)
    S.stats["txt_not_in_seed"] = len(set(txt) - set(seed)); S.stats["seed_not_in_txt"] = len(set(seed) - set(txt)); S.stats["txt_not_in_hmmdat"] = len(set(txt) - set(hdat))
    built = {}
    for acc in sorted(txt):
        o, rid, f = txt[acc]
        if acc not in seed or acc not in hdat:
            S.led("pfamA.txt", rid, o, "out_of_recipe", "family_missing_in_seed_or_hmm_dat"); continue
        cl = clans.get(acc); clan = (cl[2][0], cl[2][1]) if cl and cl[2][0] else None
        ml = hdat[acc][2]["model_length"]
        S.stats["model_length_f16_equals_hmmdat"] += int(str(ml) == f["field_16"])
        S.stats["desc_equal_seed_DE"] += int(ws(f["field_4"]) == ws(next((v for t, v in seed[acc][2] if t == "DE"), "")))
        cc = ws(" ".join(v for t, v in seed[acc][2] if t == "CC"))
        S.stats["comment_equal_seed_CC"] += int(ws("" if f["field_8"].strip() == "NULL" else f["field_8"]) == cc)
        body, info = R.render_pfam(acc, f, seed[acc][2], clan, ml)
        item_id, st = S.add_item("pfam", acc, body, info, rid, "pfam", extra_lic=("interpro",) if any(t == "DR" and v.startswith("INTERPRO") for t, v in seed[acc][2]) and False else ())
        built[acc] = (item_id, st, info)
    for acc in sorted(txt):
        if acc not in built: continue
        item_id, st, info = built[acc]
        o, rid, f = txt[acc]
        nz = lambda x: "" if (x or "").strip() == "NULL" else x
        cited = len(nz(f["field_4"])) + len(nz(f["field_8"]))
        if st == "isolation_hold":
            S.led("pfamA.txt", rid, o, "isolation_hold", "protected_exact", "", cited, 0)
            so, srid, gf, hb, rest = seed[acc]; S.led("Pfam-A.seed", srid, so, "isolation_hold", "protected_exact", "", 0, 0)
            ho, hrid, hp = hdat[acc]; S.led("Pfam-A.hmm.dat", hrid, ho, "isolation_hold", "protected_exact", "", 0, 0)
            continue
        S.led("pfamA.txt", rid, o, "referenced", "", item_id, cited, len(ws(nz(f["field_4"]))) + len(ws(nz(f["field_8"]))))
        so, srid, gf, hb, rest = seed[acc]
        tcited = sum(len(v) for t, v in gf if t in ("DE", "CC", "RT", "DR", "WK", "PI"))
        rep = sum(len(x[3]) for x in [] ) + sum(len(fr[3]) for fr in info["facets"] if fr[0] in ("ref", "dr", "wiki", "prev"))
        S.led("Pfam-A.seed", srid, so, "referenced", "", item_id, tcited, rep)
        S.stats["seed_header_bytes"] += hb; S.stats["seed_alignment_bytes_not_text"] += rest
        ho, hrid, hp = hdat[acc]
        S.led("Pfam-A.hmm.dat", hrid, ho, "referenced", "model_length", item_id, len(str(hp["model_length"])), len(str(hp["model_length"])))
    for acc in sorted(clans):
        o, rid, v = clans[acc]
        if rid is None: continue                       # the lost row has no record of its own
        if acc not in built:
            S.led("Pfam-A.clans", rid, o, "out_of_recipe", "family_without_item"); continue
        if built[acc][1] == "isolation_hold": S.led("Pfam-A.clans", rid, o, "isolation_hold", "protected_exact"); continue
        if v[0]: S.led("Pfam-A.clans", rid, o, "referenced", "", built[acc][0], len(v[0]) + len(v[1]), len(v[0]) + len(v[1]))
        else:
            same = ws(v[3]) == ws(txt[acc][2]["field_4"]) if acc in txt else False
            S.led("Pfam-A.clans", rid, o, "alias_of_canonical" if same else "out_of_recipe", "no_clan_row_repeats_family_fields" if same else "no_clan_row_differs")
    # hmm profile records and version records: header equality check, then out of recipe
    for o, rid, p, raw in L.iter_unit(U["pfam_hmm"]):
        acc = p["accession"].split(".")[0]
        same = acc in txt and p["family_id"] == txt[acc][2]["field_2"] and ws(p["description"]) == ws(txt[acc][2]["field_4"]) and acc in hdat and p["model_length"] == hdat[acc][2]["model_length"]
        S.stats["hmm_header_equals_pfamA_txt"] += int(same)
        S.led("Pfam-A.hmm", rid, o, "out_of_recipe", "hmm_profile_matrix_numbers" + ("_header_equals_pfamA_txt" if same else "_header_differs"))
    for o, rid, p, raw in L.iter_unit(U["pfam_version"]):
        S.led("Pfam.version", rid, o, "out_of_recipe", "release_metadata")


def parse_obo_def(definition):
    d, refs = L.split_def(definition)
    return d, refs


def do_go(S, limit):
    obo = {}
    for o, rid, p, raw in L.iter_unit(L.UNIT["go_obo"]):
        if p["stanza_type"] != "Term":
            S.led("go.obo", rid, o, "out_of_recipe", "typedef_stanza_not_a_term"); continue
        gid = p["source_record_id"]; assert gid not in obo
        obo[gid] = (o, rid, p)
        if limit and len(obo) >= limit: break
    built = {}
    for gid in sorted(obo):
        o, rid, p = obo[gid]; tg = L.go_tags(p["tags"]); d, refs = L.split_def(p["definition"])
        body, info = R.render_go(gid, p["name"] or "", p["namespace"], bool(p["is_obsolete"]), d, refs, tg)
        item_id, st = S.add_item("go", gid, body, info, rid, "go")
        built[gid] = (item_id, st)
        cited = len(p["definition"] or "") + len(p["name"] or "") + sum(len(x) for x in tg.get("comment", [])) + sum(len(x) for x in tg.get("synonym", []))
        if st == "isolation_hold": S.led("go.obo", rid, o, "isolation_hold", "protected_exact", "", cited, 0); continue
        S.led("go.obo", rid, o, "referenced", "", item_id, cited, info["def_chars"] + info["name_chars"] + info["syn_chars"])
        S.stats["obsolete_items"] += int(bool(p["is_obsolete"]))
    # ---- go.owl compared with go.obo
    ref = {}
    for gid, (o, rid, p) in obo.items():
        tg = L.go_tags(p["tags"]); d, refs = L.split_def(p["definition"])
        syn = {}
        for s in tg.get("synonym", []):
            m = re.match(r'^"(.*)"\s+(EXACT|BROAD|NARROW|RELATED)\b[^\[]*\[(.*)\]\s*$', s)
            if m: syn[(m.group(2), ws(m.group(1)))] = frozenset(x.strip() for x in m.group(3).split(",") if x.strip())
        xr = {}
        for s in tg.get("xref", []):
            m = re.match(r'^(\S+)(?:\s+"(.*)")?', s); xr[m.group(1)] = ws(m.group(2) or "")
        ref[gid] = dict(name=p["name"], ns=p["namespace"], d=d, refs=frozenset(x.strip() for x in refs.split(",") if x.strip()), syn=syn, xr=xr, obs=bool(p["is_obsolete"]),
                        alt=frozenset(tg.get("alt_id", [])), comment=ws(" ".join(tg.get("comment", []))))
    altowner = {a: g for g, r in ref.items() for a in r["alt"]}
    go_id = lambda u: u.rsplit("/", 1)[-1].replace("_", ":", 1) if u and "/obo/GO_" in u else None
    cnt = collections.Counter()
    for o, rid, p, raw in L.iter_unit(L.UNIT["go_owl"]):
        et = p["element_type"].split("}")[-1]; P = p["properties"] or []
        pr = collections.defaultdict(list)
        for x in P: pr[x["predicate"].split("}")[-1]].append(x["text"] if x["text"] is not None else x["resource"])
        if et == "Class":
            gid = go_id(p["subject_uri"])
            if gid in ref:
                r = ref[gid]; diffs = []
                if ws((p["labels"] or [""])[0]) != ws(r["name"]): diffs.append("label")
                if ws((pr.get("IAO_0000115") or [""])[0]) != r["d"]: diffs.append("definition")
                if (pr.get("hasOBONamespace") or [""])[0] != r["ns"]: diffs.append("namespace")
                osyn = {}
                for sc, key in (("EXACT", "hasExactSynonym"), ("BROAD", "hasBroadSynonym"), ("NARROW", "hasNarrowSynonym"), ("RELATED", "hasRelatedSynonym")):
                    for t in pr.get(key, []): osyn[(sc, ws(t))] = 1
                if set(osyn) != set(r["syn"]): diffs.append("synonyms")
                if set(pr.get("hasDbXref", [])) != set(r["xr"]): diffs.append("xrefs")
                if ws(" ".join(pr.get("comment", []))) != r["comment"]: diffs.append("comment")
                if (str(pr.get("deprecated", [""])[0]).lower() == "true") != r["obs"]: diffs.append("deprecated")
                if frozenset(pr.get("hasAlternativeId", [])) != r["alt"]: diffs.append("alt_ids")
                if diffs:
                    S.led("go.owl", rid, o, "out_of_recipe", "owl_class_differs_from_obo:" + ",".join(diffs))
                else:
                    S.led("go.owl", rid, o, "alias_of_canonical", "owl_class_equals_go_obo_term", built.get(gid, ("", ""))[0])
                cnt["class_term"] += 1; cnt["class_term_equal"] += int(not diffs)
            elif gid in altowner or (gid and "IAO_0100001" in pr):
                tgt = go_id((pr.get("IAO_0100001") or [""])[0])
                ok = altowner.get(gid) == tgt
                S.led("go.owl", rid, o, "alias_of_canonical" if ok else "out_of_recipe", "owl_alt_id_class_equals_obo_alt_id" if ok else "owl_alt_id_class_target_differs")
                cnt["class_alias"] += 1; cnt["class_alias_equal"] += int(ok)
            else:
                S.led("go.owl", rid, o, "out_of_recipe", "owl_class_not_in_obo"); cnt["class_other"] += 1
        elif et == "Axiom":
            src = go_id((pr.get("annotatedSource") or [None])[0]); prop = ((pr.get("annotatedProperty") or [""])[0] or "").rsplit("/", 1)[-1].rsplit("#", 1)[-1]
            tgt = (pr.get("annotatedTarget") or [""])[0]
            ok = False; kind = "other"
            if src in ref:
                r = ref[src]
                if prop == "IAO_0000115":
                    kind = "definition_refs"; ok = ws(tgt) == r["d"] and frozenset(pr.get("hasDbXref", [])) == r["refs"]
                elif prop in ("hasExactSynonym", "hasBroadSynonym", "hasNarrowSynonym", "hasRelatedSynonym"):
                    kind = "synonym_refs"; sc = prop[3:-7].upper(); k = (sc, ws(tgt)); ok = k in r["syn"] and frozenset(pr.get("hasDbXref", [])) == r["syn"][k]
                elif prop == "hasDbXref":
                    kind = "xref_label"; ok = tgt in r["xr"] and ws((p["labels"] or [""])[0]) == r["xr"][tgt]
            S.led("go.owl", rid, o, "alias_of_canonical" if ok else "out_of_recipe", ("owl_axiom_%s_equals_obo" % kind) if ok else ("owl_axiom_%s_not_matched_in_obo" % kind), built.get(src, ("", ""))[0] if ok else "")
            cnt["axiom_" + kind] += 1; cnt["axiom_" + kind + "_equal"] += int(ok)
        else:
            S.led("go.owl", rid, o, "out_of_recipe", "owl_%s_not_a_term" % et.lower())
    for k, v in cnt.items(): S.stats["owl_" + k] = v


def do_pcsrc(S, limit):
    rows = pq.read_table(L.V2 + L.PCDS + ".parquet").to_pylist()
    groups = collections.OrderedDict(); n = 0
    for r in sorted(rows, key=lambda r: r["key"]):
        for o, rid, p, raw in L.iter_unit(r["output"]):
            k = (p["source_name"], p["description"], p["license_note"], p["license_url"])
            g = groups.setdefault(k, [0, rid, o]); g[0] += 1
            n += 1
        if limit and n >= limit: break
    slugs = collections.Counter(R.slug(k[0]) for k in groups)
    assert max(slugs.values()) == 1, slugs
    for k in sorted(groups, key=lambda k: R.slug(k[0])):
        cnt, rid, o = groups[k]
        body, info0 = R.render_pc_source(*k)
        info = dict(facets=[("source", R.slug(k[0]), 2, body.split("\n")[0]), ("definition", R.slug(k[0]), 2, "Description: " + (k[1] or ""))], total={"source": 1}, kept={"source": 1}, dropped={}, def_chars=info0["def_chars"])
        reg = S.reg
        key = "pubchem"
        S.add_item("pubchem_annotation_source", R.slug(k[0]), body, info, rid, key, parents=["pubchem_source:" + k[0]])
        S.stats["source_records_total"] += cnt
    S.stats["source_notes"] = len(groups)


def main():
    a = sys.argv
    mode, out, tag = a[1], a[2], a[3]
    limit = int(a[a.index("--limit") + 1]) if "--limit" in a else 0
    only = a[a.index("--only") + 1].split(",") if "--only" in a else ["interpro", "pfam", "go", "pcsrc"]
    from tokenizers import Tokenizer
    from ops.pool_mvp_v1 import screen_v1 as SCR
    tok = Tokenizer.from_file(TOK); sc = SCR.Screener("/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1")
    reg = licence_registry()
    os.makedirs("%s/%s" % (out, tag), exist_ok=True)
    json.dump(reg, open("%s/%s/licence-sources.json" % (out, tag), "w"), indent=1, ensure_ascii=False)
    for name in only:
        t0 = time.time(); S = Sink(name, reg, tok, sc)
        dict(interpro=do_interpro, pfam=do_pfam, go=do_go, pcsrc=do_pcsrc)[name](S, limit)
        S.stats["seconds"] = round(time.time() - t0, 1); S.write(out, tag)
        print(name, json.dumps(dict(S.stats))[:800], flush=True)


if __name__ == "__main__":
    main()

"""J2: build side tables (facet candidates per CID) + candidate tables + stats, and the new bridge chebi->pubchem_cid.
Rules: only explicit identifier matches merge into a CID; ambiguous/many-to-many/conflicting go to cand_*.parquet (not rendered).
Writes OUT/side/*.parquet, OUT/cand/*.parquet, OUT/side/stats.json (tmp -> rename). Deterministic; no randomness."""
import glob, json, os, sys, time, hashlib
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cpdlib as L

OUT = os.environ.get("T905_OUT", "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111")
BR = "/nas/nas6/users/wzc/datasets/_l2_bridges/20261108-expansion"
NEWBR = "/nas/nas6/users/wzc/datasets/_l2_bridges/20261111-t905-chebi-pubchem"
BDB = "/nas/nas5/users/wzc/datasets/bindingdb/l1/20261102-schema-v2-scale-slim-v1/input-dd2f84a99f8e94f5b248"
CIDPMID = "/nas/nas5/users/wzc/datasets/pubchem-cid/l1/20261102-schema-v2-scale-slim-v1/input-686661a07b8e2063c73b"
CHEBI = "/nas/nas6/users/wzc/datasets/w1-nonprotein/l2/20261105-v1.1/chem_chebi_pg/segments/"
ST = {}
T0 = time.time()


def log(*a):
    print("[%7.1fs]" % (time.time() - T0), *a, flush=True)


def wr(tbl, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp%d" % os.getpid()
    pq.write_table(tbl, tmp, compression="zstd")
    os.replace(tmp, path)


def hkey(cid, kind, key):
    return hashlib.sha256(("%s|B:pubchem_cid:%s|%s|%s" % (L.SEED, cid, kind, key)).encode()).hexdigest()


def top_per_cid(rows, kind, level, cap):
    """rows: list of (cid, key, payload dict). Dedup by key; per cid keep `cap` by (level, hash). returns rows, totals."""
    by = {}
    for cid, key, p in rows:
        by.setdefault(cid, {})[key] = p
    out, tot = [], {}
    for cid, d in by.items():
        tot[cid] = len(d)
        ks = sorted(d, key=lambda k: hkey(cid, kind, k))[:cap]
        for k in ks:
            out.append((cid, k, d[k]))
    return out, tot


def save_kind(rows, tot, kind, level, license_ds, l1ds, name):
    rows.sort(key=lambda r: (int(r[0]), hkey(r[0], kind, r[1])))
    t = pa.table({"cid": pa.array([int(r[0]) for r in rows], pa.int64()), "facet_key": [r[1] for r in rows],
                  "payload": [json.dumps(r[2], sort_keys=True, ensure_ascii=False) for r in rows],
                  "n_total": pa.array([tot[r[0]] for r in rows], pa.int32()),
                  "evidence_level": pa.array([level] * len(rows), pa.int8()),
                  "license_src": [license_ds] * len(rows), "l1_dataset": [l1ds] * len(rows)})
    wr(t, f"{OUT}/side/{name}.parquet")
    ST[f"side_{name}_rows"] = len(rows); ST[f"side_{name}_cids"] = len(tot)
    log(name, len(rows), "rows", len(tot), "cids")


def main():
    # ---- anchor index as sorted numpy arrays (no 125M-entry Python dicts)
    cl, il, ul, rl, n_ai = [], [], [], [], 0
    fl = sorted(glob.glob(OUT + "/anchor_index/u*.parquet"))
    for fi_, f in enumerate(fl):
        t = pq.read_table(f, columns=["cid", "inchikey", "unit_row"])
        ul.append(np.full(t.num_rows, fi_, dtype=np.int32)); rl.append(np.array(t["unit_row"].to_pylist(), dtype=np.int64))
        cl.append(np.array(t["cid"].to_pylist(), dtype=np.int64)); il.append(np.array([x or "" for x in t["inchikey"].to_pylist()], dtype="S27")); n_ai += t.num_rows
    ST["anchor_rows"] = n_ai; log("anchor index", n_ai)
    cid_a = np.concatenate(cl); ik_a = np.concatenate(il); ua = np.concatenate(ul); ra = np.concatenate(rl); del cl, il, ul, rl
    o = np.argsort(cid_a, kind="stable"); cid_a = cid_a[o]; ik_a = ik_a[o]; ua = ua[o]; ra = ra[o]; del o
    dup = np.nonzero(cid_a[1:] == cid_a[:-1])[0] + 1       # every row after the first of a cid (first = lowest unit file, then unit_row)
    ST["dup_rows_noncanonical"] = int(len(dup))
    wr(pa.table({"cid": cid_a[dup], "unit_id": [os.path.basename(fl[i])[1:-8] for i in ua[dup]], "unit_row": ra[dup],
                 "canonical_unit_id": [os.path.basename(fl[i])[1:-8] for i in ua[dup - 1]], "canonical_unit_row": ra[dup - 1],
                 "same_inchikey": ik_a[dup] == ik_a[dup - 1]}), f"{OUT}/side/dup_rows.parquet")
    del ua, ra
    ST["anchor_unique_cid"] = int(1 + (cid_a[1:] != cid_a[:-1]).sum()); ST["anchor_null_inchikey"] = int((ik_a == b"").sum())
    ST["anchor_dup_cid_rows"] = int(len(cid_a) - ST["anchor_unique_cid"])
    log("anchor arrays", ST["anchor_unique_cid"], "unique cids")

    class A:
        @staticmethod
        def has(c):
            c = int(c); i = np.searchsorted(cid_a, c); return i < len(cid_a) and cid_a[i] == c
        @staticmethod
        def ik(c):
            c = int(c); i = np.searchsorted(cid_a, c)
            return ik_a[i].decode() if i < len(cid_a) and cid_a[i] == c else None
        @staticmethod
        def has_many(arr):
            i = np.searchsorted(cid_a, arr); i[i >= len(cid_a)] = len(cid_a) - 1; return cid_a[i] == arr

    def keys_to_cids(keys):
        ks = np.array(sorted(keys), dtype="S27")
        m = np.isin(ik_a, ks)
        d = {}
        for c, k in zip(cid_a[m].tolist(), ik_a[m].tolist()):
            d.setdefault(k.decode(), set()).add(str(c))
        return d

    cand = {"bindingdb": [], "stitch": [], "pubchemqc": [], "spice": [], "chebi": []}

    # ---- BindingDB activity
    F = "payload.fields."
    cols = ["Ligand InChI Key", "PubChem CID", "BindingDB MonomerID", "Target Name",
            "Target Source Organism According to Curator or DataSource", "Ki (nM)", "IC50 (nM)", "Kd (nM)", "EC50 (nM)", "PMID",
            "Number of Protein Chains in Target (>1 implies a multichain complex)", "UniProt (SwissProt) Primary ID of Target Chain 1"]
    pending = []
    acts, st = [], dict(rows=0, no_measure=0, multichain=0, no_uniprot=0, cid_merged=0, cid_absent=0, key_layer_mismatch=0,
                        key_conflict=0, ik_unique=0, ik_ambiguous=0, ik_absent=0, no_id=0)
    for f in sorted(glob.glob(BDB + "/records/part-*.parquet")):
        t = pq.read_table(f, columns=["record_id"] + [F + c for c in cols])
        d = {c: t[c].to_pylist() for c in cols}; rid = t["record_id"].to_pylist()
        for i in range(t.num_rows):
            st["rows"] += 1
            meas = [(ty, (d[ty + " (nM)"][i] or "").strip()) for ty in ("Ki", "IC50", "Kd", "EC50")]
            meas = [(a, b) for a, b in meas if b]
            if not meas: st["no_measure"] += 1; continue
            nch = (d["Number of Protein Chains in Target (>1 implies a multichain complex)"][i] or "").strip()
            if nch != "1": st["multichain"] += 1; continue
            up = (d["UniProt (SwissProt) Primary ID of Target Chain 1"][i] or "").strip()
            if not up: st["no_uniprot"] += 1; continue
            cid = (d["PubChem CID"][i] or "").strip(); ik = (d["Ligand InChI Key"][i] or "").strip()
            how = None
            if cid and not cid.isdigit(): cid = ""
            if cid:
                if not A.has(cid): st["cid_absent"] += 1; cand["bindingdb"].append((rid[i], cid, ik, "cid_absent_in_2d")); continue
                aik = A.ik(cid)
                if not ik or ik == aik: how, tgt = "explicit_cid", cid; st["cid_merged"] += 1
                elif ik[:14] == aik[:14]: st["key_layer_mismatch"] += 1; cand["bindingdb"].append((rid[i], cid, ik, "same_connectivity_different_layer")); continue
                else: st["key_conflict"] += 1; cand["bindingdb"].append((rid[i], cid, ik, "cid_key_conflict")); continue
            elif ik:
                pending.append((rid[i], ik, up, meas, d["Target Name"][i] or "", d["Target Source Organism According to Curator or DataSource"][i] or "",
                                (d["PMID"][i] or "").strip(), d["BindingDB MonomerID"][i] or "")); continue
            else: st["no_id"] += 1; continue
            for ty, v in meas:
                p = {"uniprot": up, "target": d["Target Name"][i] or "", "organism": d["Target Source Organism According to Curator or DataSource"][i] or "",
                     "type": ty, "value": v, "pmid": (d["PMID"][i] or "").strip(), "how": how, "monomer": d["BindingDB MonomerID"][i] or "", "rid": rid[i]}
                acts.append((tgt, "%s|%s|%s|%s" % (up, ty, v, p["pmid"]), p))
    # load ChEBI inchikeys now so one scan of the anchor arrays resolves every needed key
    chebi_ik = {}
    for f in sorted(glob.glob(CHEBI + "*.representations.parquet")):
        t = pq.read_table(f, columns=["entity_id", "repr_kind", "value", "l1_record_id"])
        m = t.filter(pc.equal(t["repr_kind"], "inchikey"))
        for e, v, r in zip(m["entity_id"].to_pylist(), m["value"].to_pylist(), m["l1_record_id"].to_pylist()):
            chebi_ik.setdefault(e, set()).add((v, r))
    need = {p[1] for p in pending} | {v for s_ in chebi_ik.values() for v, _ in s_}
    ik_cids = keys_to_cids(need); log("needed keys", len(need), "found", len(ik_cids))
    ST["needed_inchikeys"] = len(need)
    for rid_, ik, up, meas, tn, org, pmid, mono in pending:
        cs = ik_cids.get(ik)
        if not cs: st["ik_absent"] += 1; continue
        if len(cs) > 1: st["ik_ambiguous"] += 1; cand["bindingdb"].append((rid_, ",".join(sorted(cs)[:8]), ik, "inchikey_multi_cid")); continue
        st["ik_unique"] += 1; tgt = next(iter(cs))
        for ty, v in meas:
            p = {"uniprot": up, "target": tn, "organism": org, "type": ty, "value": v, "pmid": pmid, "how": "explicit_inchikey_unique", "monomer": mono, "rid": rid_}
            acts.append((tgt, "%s|%s|%s|%s" % (up, ty, v, pmid), p))
    del pending
    log("bindingdb", st)
    ST["bindingdb"] = st; ST["bindingdb_activity_candidates_raw"] = len(acts)
    rows, tot = top_per_cid(acts, "activity", 1, L.CAPS["activity"])
    save_kind(rows, tot, "activity", 1, "bindingdb", "bindingdb", "activity")
    del acts, rows

    # ---- STITCH unique endpoint paths -> protein_link (explicit source CID, both ends unique); ambiguity -> candidates
    t = pq.read_table(f"{BR}/chemical/stitch-paths-factorized/stitch-unique-endpoint-direct-paths.parquet",
                      columns=["pubchem_id", "uniprot_id", "src_status", "source_raw_score", "source_chemical_id", "source_inchikey"])
    rows, st = [], dict(rows=t.num_rows, merged=0, cid_absent=0, key_conflict=0)
    for pid, up, s, sc, sci, sik in zip(*[t[c].to_pylist() for c in ("pubchem_id", "uniprot_id", "src_status", "source_raw_score", "source_chemical_id", "source_inchikey")]):
        cid = pid.split(":")[1]
        if not A.has(cid): st["cid_absent"] += 1; cand["stitch"].append((sci, cid, "cid_absent_in_2d")); continue
        if sik and sik != A.ik(cid): st["key_conflict"] += 1; cand["stitch"].append((sci, cid, "cid_key_conflict")); continue
        st["merged"] += 1
        rows.append((cid, "%s|%s" % (up.split(":")[1], sci), {"uniprot": up.split(":")[1], "status": s, "score": sc}))
    c = pq.read_table(f"{BR}/chemical/stitch-paths-factorized/chemical-candidate-endpoints.parquet", columns=["entity_id", "pubchem_id"])
    nn = {}
    for e in c["entity_id"].to_pylist(): nn[e] = nn.get(e, 0) + 1
    amb = [(e, p.split(":")[1]) for e, p in zip(c["entity_id"].to_pylist(), c["pubchem_id"].to_pylist()) if nn[e] > 1]
    st["ambiguous_source_chemicals"] = sum(1 for v in nn.values() if v > 1); st["ambiguous_candidate_pairs"] = len(amb)
    for e, cid in amb: cand["stitch"].append((e, cid, "source_chemical_multi_cid"))
    ST["stitch"] = st; log("stitch", st)
    rows, tot = top_per_cid(rows, "protein_link", 5, L.CAPS["protein_link"])
    save_kind(rows, tot, "protein_link", 5, "stitch", "stitch", "protein_link")

    # ---- crossref: PubChemQC (full stated key agree only), SPICE (unique full-key candidate, formula equal)
    t = pq.read_table(f"{BR}/chemical/pubchemqc/pubchemqc-cid-structure.parquet", columns=["entity_id", "resolution"])
    xr, st = [], {}
    for e, r in zip(t["entity_id"].to_pylist(), t["resolution"].to_pylist()):
        st[r] = st.get(r, 0) + 1
        cid = e.split(":")[1]
        if r == "CID_AND_FULL_STATED_KEY_AGREE" and A.has(cid): xr.append((cid, "pubchemqc|" + cid, {"db": "PubChemQC", "id": "CID " + cid}))
        else: cand["pubchemqc"].append((cid, r))
    ST["pubchemqc"] = st; log("pubchemqc", st)
    t = pq.read_table(f"{BR}/chemical/spice-r2/spice-pubchem-candidates.parquet", columns=["l1_record_id", "pubchem_cid", "formula_equal", "assertion", "anchor_formula_count"])
    sp = dict(rows=t.num_rows, merged=0, not_merged=0)
    for rid, pc_, fe, a, n in zip(*[t[c].to_pylist() for c in ("l1_record_id", "pubchem_cid", "formula_equal", "assertion", "anchor_formula_count")]):
        cid = pc_.split(":")[1]
        if fe in (True, "True") and a == "full_key_structure_candidate" and str(n) == "1" and A.has(cid):
            xr.append((cid, "spice|" + rid, {"db": "SPICE", "id": rid.split(":")[0] + "/" + rid.split(":")[1][:12]})); sp["merged"] += 1
        else: sp["not_merged"] += 1; cand["spice"].append((rid, cid))
    ST["spice"] = sp
    rows, tot = top_per_cid(xr, "crossref", 2, L.CAPS["crossref"])
    save_kind(rows, tot, "crossref", 2, "pubchemqc", "pubchemqc-jcim2017-b3lyp", "crossref")

    # ---- NEW BRIDGE chebi -> pubchem_cid by full InChIKey, both sides unique; then Rhea participants
    ik_chebi = {}
    for e, s in chebi_ik.items():
        for v, r in s: ik_chebi.setdefault(v, set()).add(e)
    br, st = [], dict(chebi_entities_with_key=len(chebi_ik), unique_both=0, chebi_key_multi=0, cid_multi=0, no_pubchem=0)
    chebi_cid = {}
    for e in sorted(chebi_ik):
        ks = {v for v, _ in chebi_ik[e]}
        if len(ks) != 1: st["chebi_key_multi"] += 1; res = "CHEBI_MULTIPLE_KEYS"; cs = set()
        else:
            k = next(iter(ks)); cs = ik_cids.get(k, set())
            if not cs: st["no_pubchem"] += 1; res = "NO_PUBCHEM_RECORD_WITH_KEY"
            elif len(cs) > 1: st["cid_multi"] += 1; res = "KEY_MATCHES_MULTIPLE_CIDS"
            elif len(ik_chebi[k]) > 1: st["chebi_key_multi"] += 1; res = "KEY_SHARED_BY_MULTIPLE_CHEBI"
            else: st["unique_both"] += 1; res = "FULL_KEY_UNIQUE_BOTH_SIDES"; chebi_cid[e] = next(iter(cs))
        k = sorted(ks)[0] if ks else None
        br.append((e, k, ",".join(sorted(cs)[:8]), res, sorted(r for _, r in chebi_ik[e])[0]))
    bt = pa.table({"chebi_entity": [b[0] for b in br], "inchikey": [b[1] for b in br], "pubchem_cids": [b[2] for b in br],
                   "resolution": [b[3] for b in br], "chebi_l1_record_id": [b[4] for b in br],
                   "bridge_assertion": ["full_key_candidate" if b[3] == "FULL_KEY_UNIQUE_BOTH_SIDES" else "not_merged" for b in br]})
    wr(bt, f"{NEWBR}/chebi-pubchem-cid-full-inchikey.parquet")
    ST["new_bridge_chebi_pubchem"] = st; log("new bridge", st)
    t = pq.read_table(f"{BR}/chemical/rhea-r2/rhea-participant-chebi-paths.parquet", columns=["reaction_id", "source_side_role", "chebi_id"])
    rx, st = [], dict(rows=t.num_rows, merged=0, no_cid=0)
    for r, role, ch in zip(*[t[c].to_pylist() for c in ("reaction_id", "source_side_role", "chebi_id")]):
        cid = chebi_cid.get("chebi:" + ch.split(":")[1]) if ch else None
        if cid is None: st["no_cid"] += 1; cand["chebi"].append((r, ch, "no_unique_cid")); continue
        st["merged"] += 1
        rx.append((cid, "%s|%s" % (r, role), {"rhea": r.split(":")[1], "side": role, "chebi": ch}))
    ST["rhea"] = st; log("rhea", st)
    rows, tot = top_per_cid(rx, "reaction", 3, L.CAPS["reaction"])
    save_kind(rows, tot, "reaction", 3, "rhea", "w1-nonprotein", "reaction")

    # ---- CID-PMID literature (cid in 2D set); level 2 (source-given reference)
    lit, nrow = {}, 0
    for f in sorted(glob.glob(CIDPMID + "/records/part-*.parquet")):
        t = pq.read_table(f, columns=[F + "cid", F + "value"])
        cc = pc.cast(t["cid"], pa.int64(), safe=False).combine_chunks().fill_null(-1).to_numpy(zero_copy_only=False)
        pm = t["value"].to_pylist(); nrow += len(cc)
        hit = np.nonzero(A.has_many(cc))[0]
        for j in hit.tolist():
            if pm[j]: lit.setdefault(str(cc[j]), set()).add(pm[j])
    ST["cid_pmid"] = {"rows": nrow, "cids_in_2d": len(lit), "pairs_in_2d": sum(len(v) for v in lit.values())}
    log("cid-pmid", ST["cid_pmid"])
    rows = [(c, p, {"pmid": p}) for c, s in lit.items() for p in s]
    rows, tot = top_per_cid(rows, "literature", 2, L.CAPS["literature"])
    save_kind(rows, tot, "literature", 2, "pubchem-cid", "pubchem-cid", "literature")

    for k, v in cand.items():
        if v:
            wr(pa.table({"c%d" % i: [str(r[i]) for r in v] for i in range(len(v[0]))}), f"{OUT}/cand/{k}.parquet")
        ST[f"cand_{k}_rows"] = len(v)
    ST["elapsed_s"] = time.time() - T0
    tmp = f"{OUT}/side/stats.json.tmp"; json.dump(ST, open(tmp, "w"), indent=1, sort_keys=True); os.replace(tmp, f"{OUT}/side/stats.json")
    log("done")


if __name__ == "__main__":
    main()

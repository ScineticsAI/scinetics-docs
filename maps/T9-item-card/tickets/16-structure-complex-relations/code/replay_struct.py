"""Independent replay of ppi_interface / plinder_system sections for a sample of entries, in plain Python/pyarrow (no DuckDB SQL of the builder).
ppi_interface: re-reads the PPIRef v3 records of the sampled entries from the L1 units; plinder_system: re-reads annotation_table and ligand_affinity from the SHARED COPY
(/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/index, same row counts as L1, a different read path) and re-renders. usage: replay_struct.py KIND OUT N SEED"""
import glob, json, os, re, sys, hashlib
import duckdb, pyarrow.parquet as pq, pyarrow.compute as pc
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t16lib as L
kind, out, n, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
con = duckdb.connect()
rows = con.execute("SELECT anchor_value, append_text, append_sha256, n_kept, truncated FROM read_parquet('%s/seg/%s/*.parquet', union_by_name=true) ORDER BY sha256('%s|' || item_id) LIMIT %d" % (out, kind, seed, n)).fetchall()
want = {r[0] for r in rows}; ok = 0; bad = []
if kind == "ppi_interface":
    units = [r["v3_unit"] for r in pq.read_table(L.CATALOG, columns=["dataset", "v3_unit"]).to_pylist() if r["dataset"] == "ppiref"]
    by = {}
    for u in sorted(units):
        for f in sorted(glob.glob(u + "/records/part-*.parquet")):
            t = pq.read_table(f, columns=["record_id", "record_kind", "source_uri", "source_record_id", "pdb_id", "n_atoms", "chains"])
            for r in t.to_pylist():
                pid = (r["pdb_id"] or re.match(r"^[.]?([0-9a-zA-Z]{4})", os.path.basename(r["source_uri"])).group(1)).upper()
                if pid in want: by.setdefault(pid, []).append(r)
    for pid, text, sh, nk, trunc in rows:
        rs = by[pid]; ls = []; seen = set()
        for r in sorted(rs, key=lambda r: r["record_id"]):
            mv = re.search(r"/ppiref/([^/]+)/", r["source_uri"])
            if mv is None or mv.group(1).endswith("zip!"): continue
            var = mv.group(1)
            if r["record_kind"] == "structure":
                m = re.search(r"_([^_]+)_([^_]+)$", r["source_record_id"]); ch = r["chains"] or []
                c1 = (ch[0]["auth_asym_id"] if len(ch) > 0 and ch[0]["auth_asym_id"] else m.group(1)); c2 = (ch[1]["auth_asym_id"] if len(ch) > 1 and ch[1]["auth_asym_id"] else m.group(2))
                nr = " + ".join(str(c["n_residues"]) for c in (r["chains"] or [])) or "?"
                key = (var, c1, c2, "s")
                if key in seen: continue
                seen.add(key); ls.append((var, c1, c2, r["record_id"], "- %s: chains %s+%s: %s interface residues, %s atoms" % (var, c1, c2, nr, r["n_atoms"])))
            else:
                key = (var, "", "", "m")
                if key in seen: continue
                seen.add(key); ls.append((var, "", "", r["record_id"], "- %s: no protein-protein interface" % var))
        ls.sort(); body = [x[4] for x in ls[:64]]
        t = "PPIRef interface files for this entry (interface residues within the variant's distance cutoff; coordinates not repeated here):\n" + "\n".join(body) + "\n" + ("(%d more lines omitted)\n" % (len(ls) - 64) if len(ls) > 64 else "")
        if t == text and hashlib.sha256(t.encode()).hexdigest() == sh: ok += 1
        else: bad.append(pid)
else:
    S = "/nas/nas1/shared/RSI-BioMatrix-raw-ext-v1/S31_plinder/2026-09/index/"
    a = pq.read_table(S + "annotation_table.parquet"); a = a.filter(pc.is_in(pc.utf8_upper(a["entry_pdb_id"]), value_set=__import__("pyarrow").array(sorted(want)))).to_pylist()
    f = {r["ligand_id"]: r for r in pq.read_table(S + "ligand_affinity.parquet").to_pylist()}
    by = {}
    for r in a: by.setdefault(r["entry_pdb_id"].upper(), []).append(r)
    bm = pq.read_table(S + "bindingdb_measurements.parquet").to_pylist(); bmby = {}
    for i, r in enumerate(bm):
        if r["pdb_id"] and r["pdb_id"].upper() in want: bmby.setdefault(r["pdb_id"].upper(), []).append((r["ligand_het_id"] or "", r["endpoint"] or "", i, r))
    for pid, text, sh, nk, trunc in rows:
        rs = sorted(by.get(pid, []), key=lambda r: (r["system_id"], r["ligand_id"])); ls = []
        for r in rs:
            fa = f.get(r["ligand_id"])
            s = "- system %s (%s, receptor %s, %s protein chains, %s ligand chains, %s interactions): ligand %s (%s heavy atoms, MW %s, QED %s, %s)" % (
                r["system_id"], r["system_type"], r["system_receptor_type"], r["system_num_protein_chains"], r["system_num_ligand_chains"], r["system_num_interactions"], r["ligand_ccd_code"] or "?",
                r["ligand_num_heavy_atoms"] if r["ligand_num_heavy_atoms"] is not None else "?", ("%.1f" % r["ligand_molecular_weight"]) if r["ligand_molecular_weight"] is not None else "?",
                ("%.2f" % r["ligand_qed"]) if r["ligand_qed"] is not None else "?", "covalent" if r["ligand_is_covalent"] else "non-covalent")
            if fa and fa["ligand_binding_affinity"] is not None:
                s += "; binding affinity %.2f (%s, %s measurements, as stored in PLINDER)" % (fa["ligand_binding_affinity"], fa["ligand_binding_affinity_endpoint"] or "?", fa["ligand_binding_affinity_measurement_count"] if fa["ligand_binding_affinity_measurement_count"] is not None else "?")
            s += "; passes PLINDER validation" if r["system_pass_validation_criteria"] else "; fails PLINDER validation"
            ls.append(s)
        ms = sorted(bmby.get(pid, []), key=lambda x: (x[0], x[1], x[2])); ml = []
        for het, ep, i, r in ms:
            q = "- ligand %s: %s %s %s (%s nM%s)%s" % (r["ligand_het_id"] or "?", r["endpoint"] or "?", r["relation"] or "?", r["raw_value"] if r["raw_value"] is not None else "?", repr(r["value_nm"]) if r["value_nm"] is not None else "?",
                "; pChEMBL %.2f" % r["pchembl"] if r["pchembl"] is not None else "", "; DOI " + r["article_doi"] if r["article_doi"] else "")
            ml.append(q)
        nt = len(ls) + len(ml); body = ls[:32]
        if ml: body = body + ["BindingDB measurements for ligands of this entry (measured, as stored in PLINDER):\n" + ml[0]] + ml[1:32]
        nk = len(ls[:32]) + len(ml[:32])
        t = "PLINDER systems of this entry (annotation computed from the experimental structure by PLINDER; ligand rows):\n" + "\n".join(body) + "\n" + ("(%d more lines omitted)\n" % (nt - nk) if nt > nk else "")
        if t == text and hashlib.sha256(t.encode()).hexdigest() == sh: ok += 1
        else: bad.append(pid)
res = dict(kind=kind, n=len(rows), identical=ok, mismatches=bad[:10], seed=seed)
os.makedirs(out + "/stats", exist_ok=True); json.dump(res, open("%s/stats/replay-%s.json" % (out, kind), "w"), indent=1); print(res)

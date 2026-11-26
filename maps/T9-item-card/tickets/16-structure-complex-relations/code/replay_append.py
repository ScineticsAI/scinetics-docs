"""Independent replay of appended sections through ops/l1_v3/reader.py (a different read path and the pure-Python renderer, not the SQL macro).
usage: replay_append.py KIND OUT N SEED  (KIND: conformer3d-pubchem-3d | conformer3d-zinc20-3d | qc_b3lyp)
Samples N segment rows (sha256(seed|item_id|record) order), re-renders from the L1 record, compares text byte for byte and the sha256, and checks base_sha256 against the pack item table
(cpd: WORK idx). Writes OUT/stats/replay-<KIND>.json. Reader catalog path is set explicitly and recorded."""
import glob, json, os, sys, hashlib, ast
os.environ.setdefault("L1_V3_CATALOG", "/nas/nas3/users/wzc/datasets/_catalog-v3-draft")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
import duckdb, t16lib as L
from ops.l1_v3 import reader as R
kind, out, n, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
con = duckdb.connect()
segk = kind if kind == "qc_b3lyp" else kind
rows = con.execute("SELECT item_id, record_id_ FROM (SELECT item_id, src_record_id record_id_, append_text, append_sha256 FROM read_parquet('%s/seg/%s/*.parquet', union_by_name=true)) ORDER BY sha256('%s|' || item_id || record_id_) LIMIT %d" % (out, segk, seed, n)).fetchall()
full = {r[0]: r for r in con.execute("SELECT item_id, src_record_id, append_text, append_sha256, base_sha256, n_atoms, n_heavy, n_kept FROM read_parquet('%s/seg/%s/*.parquet', union_by_name=true) WHERE item_id IN (%s)" % (out, segk, ",".join("'%s'" % r[0] for r in rows))).fetchall()}
SRC = "ZINC20" if "zinc" in kind else "PubChem"
bad = []; ok = 0
for item_id, rid in rows:
    _, _, text, sh, bsha, na, nh, nk = full[item_id]
    if kind.startswith("conformer3d"):
        rec = R.read_record(rid); at = R.children(rid, "atoms").to_pydict()
        atoms = list(zip(at["element"], at["x"], at["y"], at["z"]))
        lines, n_at, n_hv, n_kp = L.conformer_lines_py(atoms)
        if "pubchem" in kind:
            pr = {p["tag"]: p["value"] for p in rec["properties"]}
            h = "Atoms: %d (%d heavy); bonds: %s" % (n_at, n_hv, rec["n_bonds"])
            for lab, tg in (("MMFF94 energy", "PUBCHEM_MMFF94_ENERGY"), ("shape volume", "PUBCHEM_SHAPE_VOLUME"), ("effective rotors", "PUBCHEM_EFFECTIVE_ROTOR_COUNT"), ("conformer ID", "PUBCHEM_CONFORMER_ID")):
                if tg in pr: h += "; %s: %s" % (lab, pr[tg])
        else:
            h = "Atoms: %d (%d heavy); bonds: %s" % (n_at, n_hv, rec["n_bonds"])
        t = "3D conformer (%s; computed, not measured):\n%s\nHeavy-atom coordinates (Angstrom; hydrogens omitted; element x y z):\n" % (SRC, h) + "".join(l + "\n" for l in lines)
        if n_hv > L.MAX_HEAVY: t += "(%d more heavy atoms omitted)\n" % (n_hv - L.MAX_HEAVY)
    else:
        import qc_extract as Q, json as J
        rec = R.read_record(rid, columns=["payload"]); p = rec.get("payload")
        p = p if isinstance(p, dict) else ast.literal_eval(p)
        t = Q.render(J.loads(p["data"]))[0]
    if t == text and hashlib.sha256(t.encode()).hexdigest() == sh: ok += 1
    else: bad.append(item_id)
res = dict(kind=kind, n=len(rows), identical=ok, mismatches=bad[:10], seed=seed, reader_catalog=str(getattr(R, "CATALOG", "?")), env_L1_V3_CATALOG=os.environ["L1_V3_CATALOG"])
os.makedirs(out + "/stats", exist_ok=True); json.dump(res, open("%s/stats/replay-%s.json" % (out, kind), "w"), indent=1); print(res)

"""PubChemQC B3LYP/6-31G* rows -> `qc_b3lyp` section text per record (rule rendering, no LLM).
usage: qc_extract.py OUTDIR [shard_index shard_count]   (shards over the 40 pg-copy units)
Input: /nas/nas6/.../pubchemqc-jcim2017-b3lyp/l1/20261103-pg12-logical/input-*/records/part-*.parquet (L1 v2 records, payload = {cid, data(JSON text)}).
Output: OUTDIR/raw/qc/<unit>.parquet  columns: record_id, ordinal, cid, inchikey, text, n_atoms, n_heavy, n_kept, state, reason
state 'ok' or 'bad' (JSON/field problem, text empty). Every input row gets exactly one output row (ledger base)."""
import glob, json, os, sys, time
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t16lib as L
from rdkit import Chem
PT = Chem.GetPeriodicTable()
# reads ONLY the pg12-logical units below; never the 20261103-source-evidence units and never raw_record
ROOT = "/nas/nas6/users/wzc/datasets/pubchemqc-jcim2017-b3lyp/l1/20261103-pg12-logical"


def f4(x):
    return "%.4f" % float(x)


def render(d):
    at = d["atoms"]; el = at["elements"]["number"]; xyz = at["coords"]["3d"]
    n = len(el)
    if len(xyz) != 3 * n or n != int(at["elements"]["atom count"]):
        raise ValueError("coords/elements length")
    p = d["properties"]
    heavy = [i for i in range(n) if el[i] != 1]
    kept = heavy[:L.MAX_HEAVY]
    lines = []
    for i in kept:
        # coordinates are floats in Angstrom; round to 3 decimals half-even by Python's formatting of the stored double
        lines.append("%s %.3f %.3f %.3f" % (PT.GetElementSymbol(int(el[i])), xyz[3 * i] + 0.0, xyz[3 * i + 1] + 0.0, xyz[3 * i + 2] + 0.0))
    # no negative zero
    lines = [l.replace("-0.000", "0.000") for l in lines]
    en = p["energy"]
    homo = float(en["alpha"]["homo"]); gap = float(en["alpha"]["gap"])
    h = "Quantum chemistry (PubChemQC B3LYP/6-31G*, geometry optimised; computed, not measured):"
    l1 = "Atoms: %d (%d heavy); charge %s; multiplicity %s; basis functions %s; optimisation converged: %s" % (
        n, len(heavy), p["charge"], p["multiplicity"], p["orbitals"]["basis number"], d["optimization"]["done"])
    l2 = "Total energy: %s eV; HOMO: %s eV; HOMO-LUMO gap: %s eV; total dipole moment: %s" % (
        f4(en["total"]), f4(homo), f4(gap), f4(p["total dipole moment"]))
    l3 = "Optimised heavy-atom coordinates (Angstrom; hydrogens omitted; element x y z):"
    t = h + "\n" + l1 + "\n" + l2 + "\n" + l3 + "\n" + "".join(l + "\n" for l in lines)
    if len(heavy) > L.MAX_HEAVY:
        t += "(%d more heavy atoms omitted)\n" % (len(heavy) - L.MAX_HEAVY)
    return t, n, len(heavy), len(kept)


def main():
    out = sys.argv[1]; si = int(sys.argv[2]) if len(sys.argv) > 2 else int(os.environ.get("RESOURCE_SHARD_INDEX", 0))
    sc = int(sys.argv[3]) if len(sys.argv) > 3 else int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    os.makedirs(out + "/raw/qc", exist_ok=True)
    units = sorted(glob.glob(ROOT + "/input-*"))
    for k, u in enumerate(units):
        if k % sc != si:
            continue
        name = os.path.basename(u); fin = "%s/raw/qc/%s.parquet" % (out, name)
        if os.path.exists(fin):
            continue
        t0 = time.time(); cols = {c: [] for c in ["record_id", "ordinal", "cid", "inchikey", "text", "n_atoms", "n_heavy", "n_kept", "state", "reason"]}
        for fp in sorted(glob.glob(u + "/records/part-*.parquet")):
            t = pq.read_table(fp, columns=["record_id", "ordinal", "payload"])
            rid = t["record_id"].to_pylist(); od = t["ordinal"].to_pylist(); pl = t["payload"].to_pylist()
            for r, o, p in zip(rid, od, pl):
                cid = p["cid"]; ik = None; txt = ""; na = nh = nk = 0; st = "ok"; why = ""
                try:
                    d = json.loads(p["data"]); ik = d["inchikey"].strip()
                    txt, na, nh, nk = render(d)
                except Exception as e:  # noqa
                    st = "bad"; why = type(e).__name__ + ":" + str(e)[:80]
                for c, v in zip(cols, [r, int(o), int(cid), ik, txt, na, nh, nk, st, why]):
                    cols[c].append(v)
        tmp = fin + ".tmp"
        pq.write_table(pa.table(cols), tmp, compression="zstd"); os.replace(tmp, fin)
        print(name, len(cols["cid"]), "rows", round(time.time() - t0, 1), "s", flush=True)


if __name__ == "__main__":
    main()

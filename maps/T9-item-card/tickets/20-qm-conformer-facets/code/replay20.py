"""Replay of segment rows through read paths and renderers that differ from the build (qm_extract.py).
usage: replay20.py OUT SRC N OUTJSON      SRC = pcqm4mv2 | lbdd | spice
pcqm4mv2: coordinates and elements from the v3 child tables via index.parquet (integers, T9-16 rule) instead of the reader's rebuilt mol block; bond count from the index; key from reader.raw
          (random-access path, not read_batch). lbdd: payload atoms (float x,y,z via Decimal, element_token) and payload bonds instead of raw_record text; key from raw_record.
spice: the original hdf5 file (h5py), group path from the L1 record; coordinates float32 * bohr factor rounded with ROUND_HALF_UP in a separate implementation.
Every compared row: append_text byte-equal, and RDKit key of the replay equals the key of the item the row is attached to (cpd idx / zinc anchor)."""
import duckdb, glob, json, os, sys, hashlib
from decimal import Decimal, ROUND_HALF_UP
import pyarrow.parquet as pq
import pyarrow as pa
pa.set_cpu_count(1); pa.set_io_thread_count(1)
out, src, n, oj = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from rdkit import Chem, RDLogger
from rdkit.Chem import inchi
RDLogger.DisableLog("rdApp.*")
con = duckdb.connect(); con.execute("PRAGMA threads=4; PRAGMA memory_limit='20GB'")
rows = con.execute("SELECT item_id, anchor_ns, anchor_value, src_record_id, append_text, n_atoms, n_heavy FROM read_parquet('%s/seg/conformer3d-%s/*.parquet') ORDER BY sha256('replay20|' || item_id) LIMIT %d" % (out, src, n)).fetchall()
T16W = "/nas/nas5/users/wzc/datasets/_t9-16-work"
def item_key(ns, av):
    if ns == "inchikey": return av
    return con.execute("SELECT inchikey FROM read_parquet('%s/idx/cpd_items.parquet') WHERE cid = %s" % (T16W, av)).fetchone()[0]
def r3(v4):   # integer with 4 decimals -> 3 decimals text, half away from zero (own implementation with Decimal)
    d = (Decimal(v4) / 10000).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP); s = format(d, "f"); return "0.000" if s == "-0.000" else s
HY = {"H", "D", "T"}
def sect(label, hdr, atoms, ):
    heavy = [a for a in atoms if a[0] not in HY]
    t = "3D conformer (%s; computed, not measured):\n%s\nHeavy-atom coordinates (Angstrom; hydrogens omitted; element x y z):\n" % (label, hdr)
    for e, x, y, z in heavy[:64]: t += "%s %s %s %s\n" % (e, r3(x), r3(y), r3(z))
    if len(heavy) > 64: t += "(%d more heavy atoms omitted)\n" % (len(heavy) - 64)
    return t, len(heavy)
bad = []; ok = 0; keybad = 0
if src == "pcqm4mv2":
    sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3"); os.environ.setdefault("L1_V3_CATALOG", "/nas/nas3/users/wzc/datasets/_catalog-v3-draft")
    import reader
    U = "/nas/nas5/users/wzc/datasets/pcqm4mv2/l1/20261102-schema-v2-scale-v3/input-b99cf19974229d8d6cce/members/f9a5cda936297aad567b"
    _t = pq.read_table(U + "/index.parquet", columns=["record_id", "atoms_shard", "atoms_row_group", "atoms_start", "atoms_count", "bonds_count"])
    _need = {x[3] for x in rows}; _m = [i for i, r_ in enumerate(_t["record_id"].to_pylist()) if r_ in _need]
    import types
    idx = {d["record_id"]: types.SimpleNamespace(**d) for d in _t.take(_m).to_pylist()}
    for item_id, ns, av, rid, text, na, nh in rows:
        r = idx[rid]; t = pq.ParquetFile("%s/%s" % (U, r.atoms_shard)).read_row_group(int(r.atoms_row_group), columns=["child_ordinal", "element", "x", "y", "z"]).slice(int(r.atoms_start), int(r.atoms_count))
        assert t.num_rows == r.atoms_count
        atoms = list(zip(t["element"].to_pylist(), t["x"].to_pylist(), t["y"].to_pylist(), t["z"].to_pylist()))
        heavy = sum(1 for a in atoms if a[0] not in HY)
        txt, _ = sect("PCQM4Mv2", "Atoms: %d (%d heavy); bonds: %d" % (len(atoms), heavy, r.bonds_count), atoms)
        raw = reader.raw(rid, dataset="pcqm4mv2"); raw = raw.decode() if isinstance(raw, bytes) else raw
        k = inchi.MolToInchiKey(Chem.MolFromMolBlock(raw, sanitize=True, removeHs=False))
        if txt != text: bad.append(rid)
        else: ok += 1
        if k != item_key(ns, av): keybad += 1
elif src == "lbdd":
    need = {r[3] for r in rows}; got = {}
    import glob as g
    for f in g.glob("/nas/nas2/users/wzc/datasets/lbdd/l1/20261103-molecule-charges/input-*/records/part-*.parquet"):
        t = pq.read_table(f, columns=["record_id"]);
        hit = [i for i, r in enumerate(t["record_id"].to_pylist()) if r in need]
        if hit:
            full = pq.read_table(f, columns=["record_id", "payload", "raw_record"]).take(hit)
            for rid, p, raw in zip(full["record_id"].to_pylist(), full["payload"].to_pylist(), full["raw_record"].to_pylist()): got[rid] = (p, raw)
    for item_id, ns, av, rid, text, na, nh in rows:
        p, raw = got[rid]
        atoms = [(a["element_token"], int(Decimal(repr(a["x"])) * 10000), int(Decimal(repr(a["y"])) * 10000), int(Decimal(repr(a["z"])) * 10000)) for a in p["atoms"]]
        heavy = sum(1 for a in atoms if a[0] not in HY)
        txt, _ = sect("LBDD", "Atoms: %d (%d heavy); bonds: %d" % (len(atoms), heavy, len(p["bonds"])), atoms)
        k = inchi.MolToInchiKey(Chem.MolFromMolBlock(raw.decode(), sanitize=True, removeHs=False))
        if txt != text: bad.append(rid)
        else: ok += 1
        if k != item_key(ns, av): keybad += 1
else:
    import h5py, numpy as np
    H = h5py.File("/nas/nas1/shared/wzc-nonprotein-audit-20261024/w1/spice-recovered-v1/SPICE-2.0.1.hdf5", "r")
    need = {r[3] for r in rows}; gp = {}
    for f in glob.glob("/nas/nas2/users/wzc/datasets/spice-2.0.1/l1/20261103-native/input-*/records/part-*.parquet"):
        t = pq.read_table(f, columns=["record_id", "group_path"])
        for rid, gpth in zip(t["record_id"].to_pylist(), t["group_path"].to_pylist()):
            if rid in need: gp[rid] = gpth
    PTn = Chem.GetPeriodicTable()
    for item_id, ns, av, rid, text, na, nh in rows:
        g = H[gp[rid]]
        z = g["atomic_numbers"][()]; c0 = g["conformations"][0].astype(np.float64); en = float(g["dft_total_energy"][0]); nconf = g["conformations"].shape[0]
        smi = g["smiles"][0]; smi = smi.decode() if isinstance(smi, bytes) else smi
        assert "bohr" in str(g["conformations"].attrs.get("units"))
        f = Decimal("0.529177210903")
        heavy = [i for i in range(len(z)) if z[i] != 1]
        t_ = "3D conformer (SPICE 2.0.1; computed, not measured):\nAtoms: %d (%d heavy); conformation 1 of %d; DFT total energy: %.6f hartree\nHeavy-atom coordinates (Angstrom; hydrogens omitted; element x y z):\n" % (len(z), len(heavy), nconf, en)
        for i in heavy[:64]:
            cs = []
            for j in range(3):
                d = (Decimal(float(c0[i][j])) * f).quantize(Decimal("0.001"), rounding=ROUND_HALF_UP); s = format(d, "f"); cs.append("0.000" if s == "-0.000" else s)
            t_ += "%s %s %s %s\n" % (PTn.GetElementSymbol(int(z[i])), *cs)
        if len(heavy) > 64: t_ += "(%d more heavy atoms omitted)\n" % (len(heavy) - 64)
        m = Chem.MolFromSmiles(smi)
        for a in m.GetAtoms(): a.SetAtomMapNum(0)
        k = inchi.MolToInchiKey(m)
        if t_ != text: bad.append(rid)
        else: ok += 1
        if k != item_key(ns, av): keybad += 1
R = dict(src=src, sampled=len(rows), text_equal=ok, text_mismatch=len(bad), item_key_mismatch=keybad, mismatching_record_ids=bad[:10], order="sha256('replay20|'||item_id), first %d" % n)
json.dump(R, open(oj, "w"), indent=1); print(R)

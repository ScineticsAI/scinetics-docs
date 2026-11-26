"""P1: one row per L1 record of pcqm4mv2 / lbdd 3D / SPICE: RDKit full InChIKey, ledger base state, rendered section text (rule rendering, no LLM).
usage: qm_extract.py SRC WORK [shard_index shard_count]     SRC = pcqm4mv2 | lbdd | spice
Output WORK/raw/<SRC>/<task>.parquet (tmp + rename; existing files skipped). Columns: src, record_id, ordinal, key, state ('ok'|'bad'|'multi'), reason, n_atoms,
n_heavy, n_kept, n_bonds, n_conf, text. Every input record gets exactly one row. Single-threaded readers (pyarrow cpu/io threads 1)."""
import glob, json, os, sys, time
import pyarrow as pa, pyarrow.parquet as pq
pa.set_cpu_count(1); pa.set_io_thread_count(1)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qmlib as Q
from rdkit import Chem, RDLogger
from rdkit.Chem import inchi
RDLogger.DisableLog("rdApp.*")
PT = Chem.GetPeriodicTable()
COLS = ["src", "record_id", "ordinal", "key", "state", "reason", "n_atoms", "n_heavy", "n_kept", "n_bonds", "n_conf", "text"]


def tasks(src):
    if src == "pcqm4mv2":
        return [("pcq-%06d" % s, s) for s in range(0, Q.PCQ_TOTAL, 10000)]
    if src == "lbdd":
        T = []
        for r in pq.read_table(Q.CAT2 + "/lbdd.parquet", columns=["key", "source_uri", "output", "records"]).to_pylist():
            b = os.path.basename(r["source_uri"])
            if "molblock" in b or b.endswith(".pkl"):
                for f in sorted(glob.glob(r["output"] + "/records/part-*.parquet")):
                    T.append(("lbdd-%s-%s" % (r["key"][:10], os.path.basename(f)[:-8]), f))
        return T
    T = []
    for r in pq.read_table(Q.CAT2 + "/source-995e05b92c35.parquet", columns=["key", "output"]).to_pylist():
        for f in sorted(glob.glob(r["output"] + "/records/part-*.parquet")):
            T.append(("spice-%s-%s" % (r["key"][:10], os.path.basename(f)[:-8]), f))
    return T


def row(src, rid, od, key="", state="ok", why="", na=0, nh=0, nk=0, nb=0, nc=0, text=""):
    return [src, rid, int(od), key, state, why, na, nh, nk, nb, nc, text]


def do_sdf(src, rid, od, txt):
    try:
        na, nb, atoms = Q.parse_molblock(txt)
    except Exception as e:
        return row(src, rid, od, state="bad", why="parse:" + str(e)[:80])
    try:
        m = Chem.MolFromMolBlock(txt, sanitize=True, removeHs=False)
        k = inchi.MolToInchiKey(m) if m is not None else ""
    except Exception as e:
        k = ""
    if not k:
        return row(src, rid, od, state="bad", why="no_inchikey", na=na, nb=nb)
    t, n, nh, nk = Q.section_text(Q.SRCLABEL[src], atoms, "Atoms: %d (%d heavy); bonds: %d" % (na, sum(1 for a in atoms if a[0] not in Q.HYD), nb))
    return row(src, rid, od, key=k, na=n, nh=nh, nk=nk, nb=nb, text=t)


def run_pcq(name, start):
    sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data/ops/l1_v3")
    import reader
    ids = ["%s:v2:%012d" % (Q.PCQ_KEY, o) for o in range(start, min(start + 10000, Q.PCQ_TOTAL))]
    out = []
    got = 0
    for rid, r, ch, raw in reader.read_batch(ids, columns="core", with_raw=True):
        got += 1
        out.append(do_sdf("pcqm4mv2", rid, r["ordinal"], raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw))
    assert got == len(ids), (name, got, len(ids))
    return out


def run_lbdd(name, f):
    t = pq.read_table(f, columns=["record_id", "ordinal", "raw_record"])
    out = []
    for rid, od, raw in zip(t["record_id"].to_pylist(), t["ordinal"].to_pylist(), t["raw_record"].to_pylist()):
        if raw is None:
            out.append(row("lbdd", rid, od, state="bad", why="no_raw_record"))
        else:
            out.append(do_sdf("lbdd", rid, od, raw.decode("utf-8", "replace")))
    return out


def run_spice(name, f):
    t = pq.read_table(f, columns=["record_id", "ordinal", "conformations_count", "payload"])
    out = []
    for rid, od, nc, p in zip(t["record_id"].to_pylist(), t["ordinal"].to_pylist(), t["conformations_count"].to_pylist(), t["payload"].to_pylist()):
        try:
            z = p["atomic_numbers"]["int16_values"]; cf = p["conformations"]; sh = cf["shape"]; v = cf["float32_values"]
            assert "bohr" in cf["attrs"], cf["attrs"]
            nconf, nat = int(sh[0]), int(sh[1])
            assert len(z) == nat and len(v) == nconf * nat * 3 and int(nc) == nconf, (len(z), nat, len(v), nc, nconf)
            smi = p["smiles"]["byte_strings"][0]; smi = smi.decode() if isinstance(smi, bytes) else smi
            en = p["dft_total_energy"]["float64_values"][0]
            assert "hartree" in p["dft_total_energy"]["attrs"]
        except Exception as e:
            out.append(row("spice", rid, od, state="bad", why="field:" + str(e)[:80])); continue
        if "." in smi:
            out.append(row("spice", rid, od, state="multi", why="components", na=nat, nc=nconf)); continue
        try:
            m = Chem.MolFromSmiles(smi)
            for a in m.GetAtoms(): a.SetAtomMapNum(0)
            k = inchi.MolToInchiKey(m) or ""
        except Exception:
            k = ""
        if not k:
            out.append(row("spice", rid, od, state="bad", why="no_inchikey", na=nat, nc=nconf)); continue
        heavy = [i for i in range(nat) if z[i] != 1]; kept = heavy[:Q.MAX_HEAVY]
        t_ = "3D conformer (%s; computed, not measured):\nAtoms: %d (%d heavy); conformation 1 of %d; DFT total energy: %.6f hartree\nHeavy-atom coordinates (Angstrom; hydrogens omitted; element x y z):\n" % (Q.SRCLABEL["spice"], nat, len(heavy), nconf, en)
        t_ += "".join("%s %s %s %s\n" % (PT.GetElementSymbol(int(z[i])), Q.fx_bohr(v[3 * i]), Q.fx_bohr(v[3 * i + 1]), Q.fx_bohr(v[3 * i + 2])) for i in kept)
        if len(heavy) > Q.MAX_HEAVY:
            t_ += "(%d more heavy atoms omitted)\n" % (len(heavy) - Q.MAX_HEAVY)
        out.append(row("spice", rid, od, key=k, na=nat, nh=len(heavy), nk=len(kept), nc=nconf, text=t_))
    return out


def main():
    src, work = sys.argv[1], sys.argv[2]
    si = int(sys.argv[3]) if len(sys.argv) > 3 else int(os.environ.get("RESOURCE_SHARD_INDEX", 0))
    sc = int(sys.argv[4]) if len(sys.argv) > 4 else int(os.environ.get("RESOURCE_SHARD_COUNT", 1))
    D = "%s/raw/%s" % (work, src); os.makedirs(D, exist_ok=True)
    if src == "pcqm4mv2":
        os.environ.setdefault("L1_V3_CATALOG", Q.CAT)
    for k, (name, arg) in enumerate(tasks(src)):
        if k % sc != si:
            continue
        fin = "%s/%s.parquet" % (D, name)
        if os.path.exists(fin):
            continue
        t0 = time.time()
        rows = {"pcqm4mv2": run_pcq, "lbdd": run_lbdd, "spice": run_spice}[src](name, arg)
        cols = list(zip(*rows)) if rows else [[] for _ in COLS]
        tab = pa.table({c: pa.array(list(v), type=(pa.int64() if c in ("ordinal",) else pa.int32() if c.startswith("n_") else pa.string())) for c, v in zip(COLS, cols)})
        tmp = fin + ".tmp%d" % os.getpid()
        pq.write_table(tab, tmp, compression="zstd"); os.replace(tmp, fin)
        print(name, len(rows), round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
# shortcut: SPICE renders only conformation 1 of each entry and skips multi-component SMILES; lbdd per-atom charges are not rendered. Upgrade when a ticket needs more conformations or dimers.
# shortcut: pcqm4mv2/lbdd keys come from RDKit on the source mol block (stereo from 3D); stereo-different molecules are counted (state 3) not attached. Upgrade with a connectivity-level attach rule if wanted.

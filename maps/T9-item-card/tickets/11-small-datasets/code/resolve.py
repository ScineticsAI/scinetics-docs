"""T9-11 stage R: per-key resolution of lbdd (MOSES csv) and MoleculeNet rows, jglaser/open-alphaseq/protein-epistasis measurements.
Inputs: OUT/rec/*, OUT/lk/*, protected sequence registry of T9-04 (ProteinGym lines). Outputs: OUT/resolve/{rec_status,own_keys}.parquet, OUT/resolve/stats.json.
Key resolution order: PubChem pack item (alias_pubchem) > protected register (protected_hold) > ZINC item (alias_zinc) > own item.
Records of the qm9 table and every key occurring in it are held (ref_dist_hold). One own item per key; first record in (group order, src, ordinal) owns the SMILES."""
import collections, glob, json, os, sys, time
import numpy as np
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

T0 = time.time(); R = C.OUT + "/resolve"; ST = {}
GORD = {"lbdd": 0, "mnet": 1}
REF_DIST_SRC = {"qm9.csv"}      # reference distribution of the protected QM9 generation benchmarks (benchmark/tasks.md); reason written in the ticket

def rd(g, cols):
    return pa.concat_tables([pq.read_table(f, columns=cols) for f in sorted(glob.glob(f"{C.OUT}/rec/{g}/*.parquet"))], promote_options="default")

lk = pa.concat_tables([pq.read_table(f) for f in sorted(glob.glob(f"{C.OUT}/lk/b*.parquet"))])
ST["lk_rows"] = lk.num_rows
L = {r: (c, z, p) for r, c, z, p in zip(lk["record_id"].to_pylist(), lk["pc_cid"].to_pylist(), lk["in_zinc"].to_pylist(), lk["prot"].to_pylist())}
rows = []
for g in ("lbdd", "mnet"):
    t = rd(g, ["group", "src", "record_id", "ordinal", "inchikey"])
    rows += list(zip(t["group"].to_pylist(), t["src"].to_pylist(), [int(x) for x in t["ordinal"].to_pylist()], t["record_id"].to_pylist(), t["inchikey"].to_pylist()))
rows.sort(key=lambda r: (GORD[r[0]], r[1], r[2]))
ST["rows_lbdd_mnet"] = len(rows)
qm9_keys = {r[4] for r in rows if r[1] in REF_DIST_SRC and r[4]}
ST["qm9_distinct_keys"] = len(qm9_keys)
owner = {}; out = []; cnt = collections.Counter(); percnt = collections.defaultdict(collections.Counter)
for g, src, od, rid, k in rows:
    if not k: st, aux = "no_inchikey", ""
    elif src in REF_DIST_SRC or k in qm9_keys:
        # held whether or not the key is aliased: nothing of the reference distribution is rendered; alias targets are other packs' items
        c, z, p = L[rid]
        st, aux = ("alias_pubchem" if c > 0 else "ref_dist_hold"), (str(c) if c > 0 else "")
        if src in REF_DIST_SRC and c > 0: st = "ref_dist_hold"; aux = "pubchem:%d" % c
    else:
        c, z, p = L[rid]
        if c > 0: st, aux = "alias_pubchem", str(c)
        elif p: st, aux = "protected_hold", ""
        elif z: st, aux = "alias_zinc", ""
        elif k in owner: st, aux = "own_facet", owner[k]
        else: owner[k] = rid; st, aux = "own", rid
    out.append((g, src, od, rid, k, st, aux)); cnt[st] += 1; percnt[(g, src)][st] += 1
ST["status_counts"] = dict(cnt)
ST["by_source"] = {f"{g}|{s}": dict(c) for (g, s), c in sorted(percnt.items())}
t = pa.table({n: [r[i] for r in out] for i, n in enumerate(["group", "src", "ordinal", "record_id", "inchikey", "status", "aux"])})
C.write_atomic(t, R + "/rec_status.parquet")
ok = collections.Counter(); 
own = [r for r in out if r[5] in ("own", "own_facet")]
ST["own_items"] = sum(1 for r in out if r[5] == "own"); ST["own_facet_rows"] = len(own)
# protected hits at key level (distinct), and what they were aliased/held as
pk = collections.Counter()
for g, src, od, rid, k, st, aux in out:
    if k and L[rid][2]: pk[st] += 1
ST["rows_with_protected_key_by_status"] = dict(pk)
ST["distinct_protected_keys_in_sets"] = len({k for g, s, o, rid, k, st, a in out if k and L[rid][2]})
# jglaser ligand overlap (distinct keys) + copy comparison + protein-line protected hits
jg = rd("jglaser", ["src", "ordinal", "inchikey", "seq_h64", "seq_len", "row_hash", "record_id"])
jr = {"A": {}, "B": {}}
for s, o, h in zip(jg["src"].to_pylist(), jg["ordinal"].to_pylist(), jg["row_hash"].to_pylist()): jr[s[-1]][int(o)] = h
ST["jglaser"] = dict(rows_A=len(jr["A"]), rows_B=len(jr["B"]), same_ordinal_same_row_hash=sum(1 for o, h in jr["A"].items() if jr["B"].get(o) == h))
jl = lk.filter(pc.equal(lk["group"], "jglaser"))
jk = {}
for k, c, z, p in zip(jl["inchikey"].to_pylist(), jl["pc_cid"].to_pylist(), jl["in_zinc"].to_pylist(), jl["prot"].to_pylist()): jk[k] = (c > 0, z, p)
ST["jglaser"].update(distinct_ligand_keys=len(jk), in_pubchem=sum(1 for v in jk.values() if v[0]), not_pc_in_zinc=sum(1 for v in jk.values() if not v[0] and v[1]), protected=sum(1 for v in jk.values() if v[2]),
                     neither=sum(1 for v in jk.values() if not v[0] and not v[1] and not v[2]))
copyA = jg.filter(pc.equal(pc.utf8_slice_codeunits(jg["src"], -1, 100), "A"))
ST["jglaser"]["rows_A_ligand_in_pubchem"] = sum(1 for k in copyA["inchikey"].to_pylist() if k and jk.get(k, (0,))[0])
ST["jglaser"]["rows_A_nokey"] = sum(1 for k in copyA["inchikey"].to_pylist() if not k)
# protected protein lines
pref = np.load("/nas/nas3/users/wzc/datasets/training-items-v1/prot-pack-s20261111/protected/seqB_prefix.npy")
def prot_hits(h64):
    h = np.asarray(h64, dtype=np.uint64); m = h != 0
    return int(np.isin(h[m], pref).sum()), int(m.sum())
h_all = jg["seq_h64"].to_numpy(); sA = np.array([s[-1] == "A" for s in jg["src"].to_pylist()])
ST["jglaser"]["copyA_rows_with_seq"] = prot_hits(h_all[sA])[1]; ST["jglaser"]["copyA_rows_seq_prefix_in_proteingym_registry"] = prot_hits(h_all[sA])[0]
ST["jglaser"]["distinct_seq_copyA"] = int(len(np.unique(h_all[sA]))); ST["jglaser"]["distinct_seq_copyA_prefix_in_registry"] = int(np.isin(np.unique(h_all[sA]), pref).sum())
# open-alphaseq / epistasis sequences
for g, cols in (("aseq", ["mata_sequence_h64", "matalpha_sequence_h64", "mata_sequence_len", "matalpha_sequence_len", "src"]), ("epi", ["aa_seq_h64", "mut_seq_h64", "wt_seq_h64", "aa_seq_len", "mut_seq_len", "wt_seq_len", "src", "WT_name", "pdb_id"])):
    t = rd(g, cols); d = {"rows": t.num_rows}
    if g == "aseq":
        isA = np.array([s.endswith("#A") for s in t["src"].to_pylist()]); d["rows_copyA"] = int(isA.sum())
        for c in ("mata_sequence", "matalpha_sequence"):
            h = t[c + "_h64"].to_numpy()[isA]; d[c + "_nonnull_copyA"] = int((h != 0).sum()); uh = np.unique(h[h != 0]); d[c + "_distinct_copyA"] = int(len(uh)); d[c + "_distinct_in_registry"] = int(np.isin(uh, pref).sum()); d[c + "_rows_in_registry"] = int(np.isin(h[h != 0], pref).sum())
        both = (t["mata_sequence_h64"].to_numpy()[isA] != 0) & (t["matalpha_sequence_h64"].to_numpy()[isA] != 0); d["rows_both_sequences_copyA"] = int(both.sum())
    else:
        srcs = t["src"].to_pylist()
        for c in ("aa_seq", "mut_seq", "wt_seq"):
            h = t[c + "_h64"].to_numpy(); m = h != 0; d[c + "_nonnull"] = int(m.sum()); uh = np.unique(h[m]); d[c + "_distinct"] = int(len(uh)); d[c + "_distinct_in_registry"] = int(np.isin(uh, pref).sum()); d[c + "_rows_in_registry"] = int(np.isin(h[m], pref).sum())
        anyseq = (t["aa_seq_h64"].to_numpy() != 0) | (t["mut_seq_h64"].to_numpy() != 0) | (t["wt_seq_h64"].to_numpy() != 0); d["rows_with_any_seq"] = int(anyseq.sum())
        hit = np.isin(t["aa_seq_h64"].to_numpy(), pref) | np.isin(t["mut_seq_h64"].to_numpy(), pref) | np.isin(t["wt_seq_h64"].to_numpy(), pref); d["rows_any_seq_in_registry"] = int(hit.sum())
        names = [x for x in t["WT_name"].to_pylist() if x] + [x for x in t["pdb_id"].to_pylist() if x]; d["rows_with_wt_name_or_pdb_id"] = len(names); d["distinct_wt_name_or_pdb_id"] = len(set(names))
    ST[g] = d
ST["seconds"] = round(time.time() - T0, 1)
C.write_json(ST, R + "/stats.json"); print(json.dumps(ST, indent=1)[:6000])

"""T9-19 same-seed comparison: tables of the first build and of the rebuild (every stage rerun from L1 into OUT-rebuild by rebuild_driver.py) must be equal after sorting.
Compared: seg/<kind>, items/B/rel-pack-v1/<kind>, facets/<kind>, ledger/final/<group>, resolve/*_status. Also reports the directories' file timestamps (rebuild newer than first build = really rebuilt)."""
import glob, json, os, sys
import pyarrow as pa, pyarrow.parquet as pq
A = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-19-relmeas-20261112"; B = A + "-rebuild"
def load(root, pat):
    fs = sorted(glob.glob(root + "/" + pat)); return pa.concat_tables([pq.read_table(f) for f in fs], promote_options="default") if fs else None, fs
R = {}
for name, pat, key in [("seg_ligand_affinity", "seg/ligand_affinity/*.parquet", ["item_id"]), ("seg_bdb_measure", "seg/bdb_measure/*.parquet", ["item_id"]), ("items_aseq", "items/B/rel-pack-v1/aseq/*.parquet", ["item_id"]),
                       ("items_stab", "items/B/rel-pack-v1/stab/*.parquet", ["item_id"])] + [("facets_" + k, "facets/%s/*.parquet" % k, ["item_id", "line_idx"]) for k in ("ligand_affinity", "bdb_measure", "aseq", "stab")] + \
                      [("ledger_" + g, "ledger/final/%s.parquet" % g, ["record_id"]) for g in ("jglaser-binding-affinity", "open-alphaseq", "protein-epistasis", "bindingdb")] + \
                      [("resolve_" + s, "resolve/%s_status.parquet" % s, ["record_id"]) for s in ("jg", "aseq", "epi", "bdb")]:
    a, fa = load(A, pat); b, fb = load(B, pat)
    if a is None or b is None: R[name] = dict(error="missing", a=len(fa), b=len(fb)); continue
    sk = [(k, "ascending") for k in key]
    a = a.sort_by(sk); b = b.sort_by(sk)
    R[name] = dict(rows_a=a.num_rows, rows_b=b.num_rows, equal=a.equals(b), files_a=len(fa), files_b=len(fb),
                   rebuild_files_newer_than_first_build=all(os.path.getmtime(x) > min(os.path.getmtime(y) for y in fa) for x in fb))
json.dump(R, open(os.path.dirname(os.path.abspath(__file__)) + "/../results/same_seed.json", "w"), indent=1); print(json.dumps(R, indent=1)); assert all(v.get("equal") for v in R.values())

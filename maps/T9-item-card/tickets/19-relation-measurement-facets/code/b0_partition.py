"""T9-19 stage B0: join the candidate records of R3 with their source fields (and, for the compound kinds, the compound-pack item row) and write 64 anchor
buckets per kind: OUT/part/<kind>/b<NN>.parquet. kinds: ligand_affinity, bdb_measure, aseq, stab. usage: b0_partition.py KIND. Rerun-safe (bucket files are renamed into place)."""
import glob, json, os, sys, time, collections
import duckdb, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t919 as T
kind = sys.argv[1]; NBK = 64; R = T.OUT + "/resolve"; t0 = time.time()
def rd(g, cols=None):
    return pa.concat_tables([pq.read_table(f, columns=cols) for f in sorted(glob.glob(f"{T.OUT}/rec/{g}/*.parquet"))], promote_options="default")
con = duckdb.connect(); con.execute("PRAGMA threads=8; PRAGMA memory_limit='36GB'; PRAGMA temp_directory='%s/idx/_tmp'" % T.OUT)
def items_for(cids):
    con.register("cc", pa.table({"cid": pa.array(sorted(set(cids)), pa.int64())}))
    t = con.execute("""SELECT q.cid, i.item_id, i.split, i.recipe_version, i.base_sha256 base_sha256 FROM cc q JOIN read_parquet('%s/idx/cpd_items.parquet') i USING (cid)""" % T.OUT).fetch_arrow_table()
    return {c: (a, b, d, e) for c, a, b, d, e in zip(*(t[n].to_pylist() for n in ["cid", "item_id", "split", "recipe_version", "base_sha256"]))}
if kind == "ligand_affinity":
    st = pq.read_table(R + "/jg_status.parquet"); m = pc.equal(st["status"], "candidate"); st = st.filter(m)
    cand = dict(zip(st["record_id"].to_pylist(), st["detail"].to_pylist()))
    jg = rd("jglaser", ["record_id", "src", "seq", "affinity_uM", "neg_log10"])
    jg = jg.filter(pc.is_in(jg["record_id"], value_set=st["record_id"]))
    rid = jg["record_id"].to_pylist(); cid = [int(cand[r]) for r in rid]; IT = items_for(cid)
    cols = dict(anchor=[str(c) for c in cid], cid=cid, record_id=rid, seq=jg["seq"].to_pylist(), affinity_uM=jg["affinity_uM"].to_pylist(), neg_log10=jg["neg_log10"].to_pylist(),
                item_id=[IT[c][0] for c in cid], split=[IT[c][1] for c in cid], base_recipe_version=[str(IT[c][2]) for c in cid], base_sha256=[IT[c][3] for c in cid], level=["full"] * len(cid))
    bk = [c % NBK for c in cid]
elif kind == "bdb_measure":
    st = pq.read_table(R + "/bdb_status.parquet"); st = st.filter(pc.equal(st["status"], "candidate"))
    cand = dict(zip(st["record_id"].to_pylist(), st["detail"].to_pylist()))
    # held per the earlier desk decision (T9-05): connectivity-only (stereo-layer mismatch) matches are not rendered; release = drop this filter
    held = [r for r, d in cand.items() if d.endswith("|connectivity-only")]
    T.write_atomic(pa.table({"record_id": held}), f"{T.OUT}/part/bdb_measure_held/stereo_layer_held.parquet")
    cand = {r: d for r, d in cand.items() if not d.endswith("|connectivity-only")}
    st = st.filter(pc.is_in(st["record_id"], value_set=pa.array(list(cand))))
    bd = rd("bdb"); bd = bd.filter(pc.is_in(bd["record_id"], value_set=st["record_id"]))
    rid = bd["record_id"].to_pylist(); cid = [int(cand[r].split("|")[0]) for r in rid]; lv = [cand[r].split("|")[1] for r in rid]; IT = items_for(cid)
    cols = dict(anchor=[str(c) for c in cid], cid=cid, record_id=rid, item_id=[IT[c][0] for c in cid], split=[IT[c][1] for c in cid], base_recipe_version=[str(IT[c][2]) for c in cid], base_sha256=[IT[c][3] for c in cid], level=lv)
    for n in bd.column_names:
        if n.startswith("c:"): cols[n] = bd[n].to_pylist()
    bk = [c % NBK for c in cid]
elif kind == "aseq":
    st = pq.read_table(R + "/aseq_status.parquet"); st = st.filter(pc.equal(st["status"], "candidate"))
    cand = dict(zip(st["record_id"].to_pylist(), st["detail"].to_pylist()))
    aq = rd("aseq"); aq = aq.filter(pc.is_in(aq["record_id"], value_set=st["record_id"]))
    rid = aq["record_id"].to_pylist(); an = [cand[r] for r in rid]
    cols = dict(anchor=an, record_id=rid)
    for n in ["mata_desc", "matalpha_desc", "mata_seq", "matalpha_seq", "matalpha_sha", "affinity", "lower", "upper", "normalized", "above_background", "sufficient"]: cols[n] = aq[n].to_pylist()
    bk = [int(T.sha(a)[:8], 16) % NBK for a in an]
elif kind == "stab":
    st = pq.read_table(R + "/epi_status.parquet"); st = st.filter(pc.equal(st["status"], "candidate"))
    cand = dict(zip(st["record_id"].to_pylist(), st["detail"].to_pylist()))
    ep = rd("epi", ["record_id", "src", "fields_json"]); ep = ep.filter(pc.is_in(ep["record_id"], value_set=st["record_id"]))
    rid = ep["record_id"].to_pylist(); an = [cand[r] for r in rid]
    cols = dict(anchor=an, record_id=rid, src=ep["src"].to_pylist(), fields_json=ep["fields_json"].to_pylist())
    bk = [int(T.sha(a)[:8], 16) % NBK for a in an]
n = len(cols["record_id"]); by = collections.defaultdict(list)
for i, b in enumerate(bk): by[b].append(i)
for b in range(NBK):
    idx = by.get(b, [])
    t = pa.table({k: pa.array([v[i] for i in idx]) for k, v in cols.items()})
    T.write_atomic(t, f"{T.OUT}/part/{kind}/b{b:02d}.parquet")
T.write_json(dict(kind=kind, candidate_rows=n, buckets=NBK, seconds=round(time.time() - t0, 1)), f"{T.OUT}/part/{kind}/_summary.json"); print(kind, n)

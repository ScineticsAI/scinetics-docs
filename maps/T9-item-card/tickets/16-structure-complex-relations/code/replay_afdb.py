"""Independent replay of afdb_train sections from the L1 member files (second implementation: pyarrow filters, no SQL of the builder).
Sampled rows whose anchor accession equals the AF accession (single-id items; others are counted and skipped). usage: replay_afdb.py OUT N SEED"""
import glob, json, os, re, sys
import duckdb, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
out, n, seed = sys.argv[1], int(sys.argv[2]), sys.argv[3]
M = glob.glob("/nas/nas5/users/wzc/datasets/proteina-training-index/l1/20261102-schema-v2-scale/input-eed*/members")[0]
con = duckdb.connect()
rows = con.execute("SELECT anchor_value, src_record_id, append_text, append_sha256 FROM read_parquet('%s/seg/afdb_train/*.parquet') ORDER BY sha256('%s|' || item_id) LIMIT %d" % (out, seed, n * 3)).fetchall()
single = [r for r in rows if r[0] == r[1] and "Further AlphaFold" not in r[2]][:n]; skipped = len(rows[:n * 3]) - len(single)
want = pa.array([r[0] for r in single])
def acc(a): return pc.replace_substring_regex(pc.replace_substring_regex(a, r"^AF-", ""), r"-F\d+-model_v4.*$", "")
def idset(m):
    s = set()
    for f in sorted(glob.glob("%s/%s/records/part-*.parquet" % (M, m))):
        a = acc(pq.read_table(f, columns=["payload"])["payload"].combine_chunks().field("source_record_id"))
        s.update(pc.filter(a, pc.is_in(a, value_set=want)).to_pylist())
    return s
d21 = idset("b73b8ea8334826ef4518"); fs = idset("3c8147d143b7dbd9b928")
first_rep = {}; cnt_rep = {}; wantset = set(r[0] for r in single); reps_needed = set()
tsv = sorted(glob.glob("%s/911cc6c769ed49c20c64/records/part-*.parquet" % M))
allrep = {}
for f in tsv:
    t = pq.read_table(f, columns=["record_id", "payload"]); fl = t["payload"].combine_chunks().field("fields")
    r0 = acc(fl.field(0)); r1 = acc(fl.field(1)); rid = t["record_id"]
    m = pc.is_in(r1, value_set=want)
    for rec, rep, mem in zip(pc.filter(rid, m).to_pylist(), pc.filter(r0, m).to_pylist(), pc.filter(r1, m).to_pylist()):
        if mem not in first_rep or rec < first_rep[mem][0]: first_rep[mem] = (rec, rep)
reps = set(v[1] for v in first_rep.values()) | wantset
csz = {}
for f in tsv:
    t = pq.read_table(f, columns=["payload"]); r0 = acc(t["payload"].combine_chunks().field("fields").field(0))
    vc = pc.value_counts(pc.filter(r0, pc.is_in(r0, value_set=pa.array(sorted(reps)))))
    for x in vc.to_pylist(): csz[x["values"]] = csz.get(x["values"], 0) + x["counts"]
ok = 0; bad = []
for a, afacc, text, sh in single:
    t = "AlphaFold DB structure source (predicted structure, not experimental): model AF-%s-F1-model_v4.\n" % afacc
    t += "Proteina training index: d_21M set: %s; Foldseek-cluster index d_FS: %s.\n" % ("yes" if afacc in d21 else "no", "yes" if afacc in fs else "no")
    rep = None; size = None
    if afacc in first_rep: rep = first_rep[afacc][1]; size = csz.get(rep)
    elif csz.get(afacc): rep = afacc; size = csz[afacc]
    if rep: t += "Sequence-identity 0.5 clustering of the d_21M set: representative %s%s; %d listed members.\n" % (rep, " (this entry)" if rep == afacc else "", size or 1)
    import hashlib
    if t == text and hashlib.sha256(t.encode()).hexdigest() == sh: ok += 1
    else: bad.append(a)
res = dict(kind="afdb_train", n=len(single), identical=ok, mismatches=bad[:10], skipped_multi_id_items=skipped, seed=seed)
json.dump(res, open(out + "/stats/replay-afdb_train.json", "w"), indent=1); print(res)

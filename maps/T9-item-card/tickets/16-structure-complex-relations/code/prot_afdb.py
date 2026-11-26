"""`afdb_train` facet on prot-pack items from proteina-training-index (5 members of one zip).
usage: prot_afdb.py WORK OUT THREADS MEM_GIB
Members (L1 v2 store, `members/<hash>`): 3c81.. = d_FS_index (idlist), 911c.. = cluster_seqid_0.5 tsv (rep, member by POSITION: the first data row became the
parquet column names), b73b.. = d_21M_index (idlist), d51e.. = seq_d_21M fasta chunks, fc01.. = cluster_seqid_0.5 fasta (representatives).
Facet text per anchored accession (no sequence is rendered; the sequence is already in the item):
  AlphaFold DB structure source (predicted, not experimental): model AF-<acc>-F1-model_v4.
  Proteina training index: d_21M set: yes|no; Foldseek-cluster index d_FS: yes|no.
  Sequence-identity 0.5 clustering of the d_21M set: representative <acc>; <n> listed members.   (only if the id is in the tsv)
Anchoring: AF accession -> prot-pack item B:uniprot:<acc> if <acc> is the primary of a built item, else the unique declared secondary (secondary_to_primary, n_owner_entries = 1).
Held: items of recipe prot-pack-v2-nosec (sequence appears in a protected registry, T9-04) get no facet. Ledger per source record, states:
 1 referenced (id line rendered into a facet), 2 not_item (accession not an item), 3 held_item, 4 duplicate_anchor (second id of the same item, folded into the same facet),
 5 sequence_chunk_not_rendered (seq fasta: sequence is already in the item; only counted), 6 cluster_rep_fasta_used_for_rep_check,
 7 screen_hit (text13/secret), 8 ambiguous_secondary (not merged)."""
import duckdb, glob, json, os, re, sys, time
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t16lib as L
sys.path.insert(0, "/nas/nas8/users/wzc/code/scinetics-data")
from ops.pool_mvp_v1 import screen_v1 as S

work, out, thr, mem = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
M = glob.glob("/nas/nas5/users/wzc/datasets/proteina-training-index/l1/20261102-schema-v2-scale/input-eed*/members")[0]
MEM = dict(fs="3c8147d143b7dbd9b928", tsv="911cc6c769ed49c20c64", d21="b73b8ea8334826ef4518", seq="d51ed0e10d5d7f8da9ce", cfa="fc016778fe1725130505")
P = L.PROT_B; T10 = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-10-prot-facets-20261111"
SEC = "/nas/nas6/users/wzc/datasets/_l2_bridges/20261111-protein-bridge-facets/secondary-accessions/secondary_to_primary.parquet"
for d in ("seg/afdb_train", "ledger/afdb_train", "stats"):
    os.makedirs(out + "/" + d, exist_ok=True)
os.makedirs(work + "/afdb", exist_ok=True)
AF = re.compile(r"^AF-([A-Z0-9]+)-F\d+-model_v4")
t0 = time.time(); R = {}
# 1. narrow tables (id lists, tsv pairs) -> work/afdb/*.parquet
def acc(arr):
    return pc.utf8_trim_whitespace(pc.replace_substring_regex(pc.replace_substring_regex(arr, r"^AF-", ""), r"-F\d+-model_v4.*$", ""))
if not os.path.exists(work + "/afdb/ids.parquet"):
    rows = {}
    for name in ("fs", "d21"):
        fs_ = sorted(glob.glob("%s/%s/records/part-*.parquet" % (M, MEM[name])))
        t = pa.concat_tables([pq.read_table(f, columns=["record_id", "payload"]) for f in fs_])
        sid = t["payload"].combine_chunks().field("source_record_id")
        pq.write_table(pa.table({"record_id": t["record_id"], "acc": acc(sid), "afid": sid}), "%s/afdb/%s.parquet" % (work, name))
        R[name + "_records"] = t.num_rows
    cols = []
    n = 0
    for f in sorted(glob.glob("%s/%s/records/part-*.parquet" % (M, MEM["tsv"]))):
        t = pq.read_table(f, columns=["record_id", "payload"]); fl = t["payload"].combine_chunks().field("fields")
        assert fl.type.num_fields == 2, f
        cols.append(pa.table({"record_id": t["record_id"], "rep": acc(fl.field(0)), "member": acc(fl.field(1))})); n += t.num_rows
    pq.write_table(pa.concat_tables(cols), work + "/afdb/tsv.parquet"); R["tsv_records"] = n
    # record counts of the sequence and cluster-fasta members (ledger only, text not read)
    for name in ("seq", "cfa"):
        fs_ = sorted(glob.glob("%s/%s/records/part-*.parquet" % (M, MEM[name])))
        R[name + "_records"] = sum(pq.ParquetFile(f).metadata.num_rows for f in fs_)
    open(work + "/afdb/ids.parquet", "w").close()
    json.dump(R, open(work + "/afdb/counts.json", "w"))
R = json.load(open(work + "/afdb/counts.json"))
con = duckdb.connect(); con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%dGB'; PRAGMA temp_directory='%s/afdb/_tmp'" % (thr, mem, work))
W = work + "/afdb"
con.execute("CREATE TABLE d21 AS SELECT record_id, acc FROM '%s/d21.parquet'" % W)
con.execute("CREATE TABLE fs AS SELECT record_id, acc FROM '%s/fs.parquet'" % W)
con.execute("CREATE TABLE tsv AS SELECT record_id, rep, member FROM '%s/tsv.parquet'" % W)
con.execute("""CREATE TABLE items AS SELECT anchor_value acc, item_id, content_sha256 base_sha256, split, recipe_version, 3 prio FROM read_parquet('%s/items/B/prot-pack-v3/*.parquet')
  UNION ALL SELECT anchor_value, item_id, content_sha256, split, recipe_version, 2 FROM read_parquet('%s/items/B/prot-pack-v2-nosec/*.parquet')
  UNION ALL SELECT anchor_value, item_id, content_sha256, split, recipe_version, 1 FROM read_parquet('%s/items/B/prot-pack-v1/*.parquet')""" % (T10, P, P))
con.execute("CREATE TABLE it AS SELECT arg_max(item_id, prio) item_id, acc, arg_max(base_sha256, prio) base_sha256, arg_max(split, prio) split, arg_max(recipe_version, prio) recipe_version, bool_or(prio=2) in_nosec FROM items GROUP BY acc")
R["items"] = con.execute("SELECT count(*) FROM it").fetchone()[0]; R["items_nosec"] = con.execute("SELECT count(*) FROM it WHERE in_nosec").fetchone()[0]
con.execute("CREATE TABLE sec AS SELECT secondary_accession s, primary_accession p, n_owner_entries n FROM '%s'" % SEC)
# 2. all ids with their roles; resolve to item accession
con.execute("""CREATE TABLE ids AS
   SELECT acc, true in_d21, false in_fs FROM d21 UNION ALL SELECT acc, false, true FROM fs""")
con.execute("CREATE TABLE idg AS SELECT acc, bool_or(in_d21) in_d21, bool_or(in_fs) in_fs FROM ids GROUP BY acc")
con.execute("""CREATE TABLE res AS SELECT g.acc afacc, g.in_d21, g.in_fs,
     CASE WHEN i.acc IS NOT NULL THEN i.acc WHEN s.n = 1 THEN s.p END item_acc,
     CASE WHEN i.acc IS NOT NULL THEN 'primary' WHEN s.n = 1 THEN 'secondary' WHEN s.n > 1 THEN 'ambiguous_secondary' ELSE 'not_item' END how
     FROM idg g LEFT JOIN it i ON i.acc = g.acc LEFT JOIN sec s ON s.s = g.acc""")
R["ids_distinct"] = con.execute("SELECT count(*) FROM res").fetchone()[0]
R["how"] = dict(con.execute("SELECT how, count(*) FROM res GROUP BY 1").fetchall())
# cluster info per AF accession (rep and listed members count)
con.execute("CREATE TABLE csz AS SELECT rep, count(*) n FROM tsv GROUP BY rep")
con.execute("CREATE TABLE cmem AS SELECT member acc, arg_min(rep, record_id) rep FROM tsv GROUP BY member")
con.execute("""CREATE TABLE facet AS
   SELECT r.item_acc, any_value(it.item_id) item_id, any_value(it.base_sha256) base_sha256, any_value(it.split) split, any_value(it.recipe_version) rv, min(r.afacc) afacc,
          bool_or(r.in_d21) in_d21, bool_or(r.in_fs) in_fs, count(*) n_af_ids, list(r.afacc ORDER BY r.afacc)[1:9] ids,
          min(coalesce(cm.rep, CASE WHEN cz.n IS NOT NULL THEN r.afacc END)) rep, max(coalesce(cz2.n, cz.n)) csize, bool_or(it.in_nosec) in_nosec
   FROM res r JOIN it ON it.acc = r.item_acc LEFT JOIN cmem cm ON cm.acc = r.afacc LEFT JOIN csz cz ON cz.rep = r.afacc LEFT JOIN csz cz2 ON cz2.rep = cm.rep
   WHERE r.how IN ('primary','secondary') GROUP BY r.item_acc""")
R["facet_items_before_holds"] = con.execute("SELECT count(*) FROM facet").fetchone()[0]
R["held_nosec"] = con.execute("SELECT count(*) FROM facet WHERE in_nosec").fetchone()[0]
# 3. render + screens
SC = S.Screener(S.B + "/screen-v1")
SECRET = [re.compile(p, re.I) for p in [r"BEGIN [A-Z ]*PRIVATE KEY", r"\b(password|passwd|pwd|secret|api[_-]?key|token)\s*[=:]\s*\S", r"\bAKIA[0-9A-Z]{16}\b", r"bearer\s+[A-Za-z0-9+/=_-]{40,}"]]
st = {"rendered": 0, "screen_text13": 0, "screen_secret": 0}
batch = []; part = 0
q = con.execute("SELECT item_acc, item_id, base_sha256, split, rv, afacc, in_d21, in_fs, n_af_ids, rep, csize, in_nosec, ids FROM facet ORDER BY item_acc")
def flush():
    global batch, part
    if batch:
        pq.write_table(pa.Table.from_pylist(batch), "%s/seg/afdb_train/part-%03d.parquet" % (out, part), compression="zstd"); part += 1; batch = []
while True:
    rows = q.fetchmany(200000)
    if not rows:
        break
    for acc_, item_id, bsha, split, rv, afacc, d21, fsf, nids, rep, csize, nosec, ids in rows:
        if nosec:
            continue
        t = "AlphaFold DB structure source (predicted structure, not experimental): model AF-%s-F1-model_v4.\n" % afacc
        if nids > 1:
            t += "Further AlphaFold DB models of accessions merged into this entry: %s%s.\n" % (", ".join("AF-%s-F1-model_v4" % x for x in ids[1:]), " (+%d more)" % (nids - len(ids)) if nids > len(ids) else "")
        t += "Proteina training index: d_21M set: %s; Foldseek-cluster index d_FS: %s.\n" % ("yes" if d21 else "no", "yes" if fsf else "no")
        if rep:
            t += "Sequence-identity 0.5 clustering of the d_21M set: representative %s%s; %d listed members.\n" % (rep, " (this entry)" if rep == afacc else "", csize or 1)
        r = SC.text(t)
        if r is not None and r[0] == "HIT_EXACT": st["screen_text13"] += 1; continue
        if any(p.search(t) for p in SECRET): st["screen_secret"] += 1; continue
        st["rendered"] += 1
        batch.append(dict(item_id=item_id, anchor_ns="uniprot", anchor_value=acc_, kind="afdb_train", base_sha256=bsha, base_recipe="prot-pack", base_recipe_version=str(rv), append_text=t,
                          append_sha256=L.sha256_hex(t), n_bytes=len(t.encode()), split=split, evidence_level=4, license_id="proteina-index", src_dataset="proteina-training-index",
                          src_record_id=afacc, n_atoms=0, n_heavy=0, n_kept=0, truncated=False, build_id=L.BUILD_ID, seed=L.SEED))
    flush()
flush()
R["stats"] = st; R["seconds"] = round(time.time() - t0, 1)
# 4. ledger per source record (index lists and tsv); sequence and cluster-fasta records are counted only
con.execute("""CREATE TABLE okacc AS SELECT afacc FROM res WHERE how IN ('primary','secondary')""")
for name, tbl in (("d21", "d21"), ("fs", "fs")):
    con.execute("""COPY (SELECT d.record_id, CASE WHEN r.how = 'not_item' THEN 2 WHEN r.how = 'ambiguous_secondary' THEN 8 WHEN f.in_nosec THEN 3 ELSE 1 END::TINYINT state
         FROM %s d JOIN res r ON r.afacc = d.acc LEFT JOIN facet f ON f.item_acc = r.item_acc) TO '%s/ledger/afdb_train/%s.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)""" % (tbl, out, name))
con.execute("""COPY (SELECT t.record_id, CASE WHEN r.afacc IS NULL THEN 2 WHEN r.how = 'not_item' THEN 2 WHEN r.how = 'ambiguous_secondary' THEN 8 WHEN f.in_nosec THEN 3 ELSE 1 END::TINYINT state
         FROM tsv t LEFT JOIN res r ON r.afacc = t.member LEFT JOIN facet f ON f.item_acc = r.item_acc) TO '%s/ledger/afdb_train/tsv.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)""" % out)
# sequence fasta and cluster-fasta records: per-record ledger. 5 = sequence already in the pack item (equality NOT checked), 3 = held item, 8 = ambiguous secondary, 10 = accession not in pack
for name, mem_ in (("seq", MEM["seq"]), ("cfa", MEM["cfa"])):
    con.execute("""COPY (SELECT q.record_id, CASE WHEN r.afacc IS NULL OR r.how = 'not_item' THEN 10 WHEN r.how = 'ambiguous_secondary' THEN 8 WHEN f.in_nosec THEN 3 ELSE 5 END::TINYINT state
        FROM (SELECT record_id, regexp_extract(payload.source_record_id, '^AF-([A-Z0-9]+)-F', 1) acc FROM read_parquet('%s/%s/records/part-*.parquet')) q
        LEFT JOIN res r ON r.afacc = q.acc LEFT JOIN facet f ON f.item_acc = r.item_acc) TO '%s/ledger/afdb_train/%s.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)""" % (M, mem_, out, name))
R["ledger_states"] = {k: dict(con.execute("SELECT state, count(*) FROM '%s/ledger/afdb_train/%s.parquet' GROUP BY 1" % (out, k)).fetchall()) for k in ("d21", "fs", "tsv", "seq", "cfa")}
R["note"] = "seq fasta (%s records) and cluster fasta (%s records): per-record states 5/3/8/10, text not rendered" % (R.get("seq_records"), R.get("cfa_records"))
json.dump(R, open(out + "/stats/afdb_train.json", "w"), indent=1, default=str); print(json.dumps(R, default=str)[:3000])

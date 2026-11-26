"""Sample check: for pcqm4mv2 records whose item already has a qc_b3lyp section (ledger state 5), are the heavy-atom coordinate lines the same as the pcqm4mv2 ones?
usage: qc_overlap20.py OUT WORK N OUTJSON   (sample: sha256('qcov|'||record_id) order, records whose key maps to a cpd item that has a qc_b3lyp row)"""
import duckdb, json, sys
out, work, n, oj = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
T16O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"; T16W = "/nas/nas5/users/wzc/datasets/_t9-16-work"
con = duckdb.connect(); con.execute("PRAGMA threads=8; PRAGMA memory_limit='60GB'")
rows = con.execute("""SELECT r.record_id, r.text, q.append_text FROM read_parquet('%s/raw/pcqm4mv2/*.parquet') r
  JOIN read_parquet('%s/ledger/pcqm4mv2/*.parquet') l USING (record_id)
  JOIN read_parquet('%s/idx/cpd_key_mincid.parquet') m ON m.inchikey = r.key
  JOIN read_parquet('%s/idx/cpd_items.parquet') c ON c.cid = m.min_cid
  JOIN read_parquet('%s/seg/qc_b3lyp/*.parquet') q ON q.item_id = c.item_id
  WHERE l.state = 5 ORDER BY sha256('qcov|' || r.record_id) LIMIT %d""" % (work, out, T16W, T16W, T16O, n)).fetchall()
def coords(t): return [l for l in t.split("\n") if l and l[0].isupper() and len(l.split()) == 4 and l.split()[1][-4].isdigit() or (l and len(l.split()) == 4 and l.split()[1].replace('-','').replace('.','').isdigit())]
def lines(t): return [l for l in t.split("\n") if len(l.split()) == 4 and l.split()[0].isalpha() and "." in l.split()[1]]
same = sameset = close = 0
for rid, tp, tq in rows:
    a, b = lines(tp), lines(tq)
    if a == b: same += 1
    if sorted(a) == sorted(b): sameset += 1
    if len(a) == len(b) and all(x.split()[0] == y.split()[0] and all(abs(float(u) - float(v)) <= 0.0015 for u, v in zip(x.split()[1:], y.split()[1:])) for x, y in zip(a, b)): close += 1
R = dict(sampled=len(rows), identical_lines_same_order=same, identical_as_sets=sameset, same_elements_and_coords_within_0_0015_same_order=close)
json.dump(R, open(oj, "w"), indent=1); print(R)

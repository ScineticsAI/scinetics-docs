"""Token estimate of appended sections: Qwen3.5 tokenizer of T9-04 (not the L4-bound one), sample of N rows per segment kind in sha256(seed|item_id) order.
usage: tokstats16.py OUT N SEED OUTJSON"""
import glob, json, os, sys, duckdb
from tokenizers import Tokenizer
out, n, seed, oj = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
tok = Tokenizer.from_file("/nas/nas8/users/wzc/models/Qwen3.5-27B-h100-replica-20261023/tokenizer.json")
con = duckdb.connect(); res = {}
for d in sorted(glob.glob(out + "/seg/*")):
    k = os.path.basename(d)
    tot = con.execute("SELECT count(*), sum(n_bytes) FROM read_parquet('%s/*.parquet', union_by_name=true)" % d).fetchone()
    rows = con.execute("SELECT append_text, n_bytes FROM read_parquet('%s/*.parquet', union_by_name=true) WHERE append_text IS NOT NULL ORDER BY sha256('%s|' || item_id) LIMIT %d" % (d, seed, n)).fetchall()
    tk = sum(len(tok.encode(t).ids) for t, _ in rows); by = sum(b for _, b in rows)
    res[k] = dict(rows=tot[0], bytes=int(tot[1]), sample_n=len(rows), tokens_per_byte=tk / by, tokens_estimate=int(tk / by * tot[1]), basis="sample n=%d, seed %s; estimate" % (len(rows), seed))
json.dump(res, open(oj, "w"), indent=1); print(json.dumps(res, indent=1))

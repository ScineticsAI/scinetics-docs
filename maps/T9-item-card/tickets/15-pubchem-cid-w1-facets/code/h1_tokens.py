"""H1: token estimate of the appended text from the hash sample (about 1/16,384) of dumped bodies (Qwen3.5-27B replica tokenizer.json, add_special_tokens=False; not the L4-bound tokenizer)."""
import os, sys, json, glob, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pyarrow.parquet as pq
from tokenizers import Tokenizer
T = Tokenizer.from_file("/nas/nas8/users/wzc/models/Qwen3.5-27B-h100-replica-20261023/tokenizer.json")
eb, et, bb, bt, n = [], [], 0, 0, 0
for f in glob.glob(f"{OUT}/bodies/final/*.parquet"):
    t = pq.read_table(f)
    for b in t["body"].to_pylist():
        i = b.find("\nPubChem title: ")
        if i < 0: continue
        base, ext = b[: i + 1], b[i + 1:]
        et.append(len(T.encode(ext, add_special_tokens=False).ids)); eb.append(len(ext.encode()))
        bt += len(T.encode(base, add_special_tokens=False).ids); bb += len(base.encode()); n += 1
m = sum(et) / n; sd = (sum((x - m) ** 2 for x in et) / (n - 1)) ** 0.5
R = dict(n=n, ext_tokens_mean=m, ext_tokens_sd=sd, ext_tokens_per_byte=sum(et) / sum(eb), base_tokens_per_byte=bt / bb, se_mean=sd / math.sqrt(n))
json.dump(R, open(os.path.dirname(os.path.abspath(__file__)) + "/../results/h1_tokens.json", "w"), indent=1); print(R)

import glob, json, sys, collections
sys.path.insert(0, '.')
import common as C, extlib as X
agg = collections.defaultdict(lambda: collections.Counter()); recs = collections.Counter(); cand = collections.Counter(); tok = collections.defaultdict(collections.Counter); secs = collections.Counter()
for f in glob.glob(C.OUT + "/astats/g*.json"):
    d = json.load(open(f)); r = d["rule"]; recs[r] += d["records"]; cand[r] += d["cand_rows"]; tok[r]["primary"] += d["tok_primary"]; tok[r]["secondary"] += d["tok_secondary"]; secs[r] += d["seconds"]
    for sid, cnt in d["states"].items():
        for k, v in cnt.items(): agg[r][X.STATE_NAME[int(k)]] += v
out = {r: dict(records=recs[r], cand_rows=cand[r], tok=dict(tok[r]), core_seconds=round(secs[r]), states=dict(agg[r])) for r in recs}
json.dump(out, open(sys.argv[1], "w"), indent=1)
for r, v in out.items(): print(r, v)

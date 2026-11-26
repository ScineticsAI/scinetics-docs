#!/usr/bin/env python3
"""T9-22 ledger check: every L1 record of the four source groups has exactly one disposition; denominator = catalog record counts AND the row counts of the L1 parquet files (two reads).
usage: check_ledger.py MAIN PC OUTJSON"""
import collections, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyarrow.parquet as pq, pyarrow.compute as pc
import lib22 as L
MAIN, PC, OUTJ = sys.argv[1:4]
V2 = L.V2
cat = {}
for ds, pat in (("source-1b5a15586ce7", "interpro.xml"), ("source-545bc49813eb", "go."), ("source-0975d15c28a0", "pfam38.2/")):
    for r in pq.read_table(V2 + ds + ".parquet", columns=["source_uri", "records", "output"]).to_pylist():
        u = r["source_uri"]
        if ds == "source-0975d15c28a0" and "regions" in u: continue
        if ds == "source-545bc49813eb" and not (u.endswith("go.obo") or u.endswith("go.owl")): continue
        if ds == "source-1b5a15586ce7" and not u.endswith("interpro.xml.gz"): continue
        cat[os.path.basename(u)] = (r["records"], r["output"])
pcrows = pq.read_table(V2 + L.PCDS + ".parquet", columns=["records", "output"]).to_pylist()
cat["pubchem-description-text"] = (sum(r["records"] for r in pcrows), None)
l1rows = {}
for name, (n, out) in cat.items():
    if out: l1rows[name] = sum(pq.ParquetFile(f).metadata.num_rows for f in sorted(glob.glob(out + "/records/*.parquet")))
l1rows["pubchem-description-text"] = sum(pq.ParquetFile(f).metadata.num_rows for r in pcrows for f in glob.glob(r["output"] + "/records/*.parquet"))
led = []
for f in sorted(glob.glob(MAIN + "/ledger/*.parquet")) + [PC + "/ledger/pcdesc.parquet"]:
    led.append(pq.read_table(f))
import pyarrow as pa
T = pa.concat_tables(led)
assert len(set(T["record_id"].to_pylist())) == T.num_rows, "duplicate record_id in ledger"
unit_name = {"interpro.xml": "interpro.xml.gz", "Pfam-A.clans": "Pfam-A.clans.tsv.gz", "Pfam-A.hmm.dat": "Pfam-A.hmm.dat.gz", "Pfam-A.hmm": "Pfam-A.hmm.gz", "Pfam-A.seed": "Pfam-A.seed.gz", "pfamA.txt": "pfamA.txt.gz",
             "Pfam.version": "Pfam.version.gz", "go.obo": "go.obo", "go.owl": "go.owl", "pubchem-description-text": "pubchem-description-text"}
res = {"by_unit": {}, "difference_total": 0}
by = collections.defaultdict(collections.Counter); chars = collections.defaultdict(lambda: [0, 0])
for r in T.select(["unit", "state", "detail", "cited_chars", "repr_chars"]).to_pylist():
    by[r["unit"]][r["state"]] += 1; chars[r["unit"]][0] += r["cited_chars"]; chars[r["unit"]][1] += r["repr_chars"]
tot = 0
for u, name in unit_name.items():
    n_led = sum(by[u].values()); n_cat = cat[name][0]; n_l1 = l1rows[name]
    # the clans file: the catalog counts 30,133 records; the 30,134th family row sits in the schema field names, not in a record
    res["by_unit"][u] = dict(ledger=n_led, catalog=n_cat, l1_parquet_rows=n_l1, difference=n_cat - n_led, difference_vs_l1_rows=n_l1 - n_led, states=dict(by[u]), cited_text_chars=chars[u][0], represented_chars=chars[u][1])
    res["difference_total"] += abs(n_cat - n_led) + abs(n_l1 - n_led); tot += n_led
res["ledger_total"] = tot; res["catalog_total"] = sum(v[0] for v in cat.values()); res["l1_rows_total"] = sum(l1rows.values()); res["unique_record_ids"] = T.num_rows
det = collections.Counter(); 
for r in T.select(["unit", "state", "detail"]).to_pylist():
    if r["state"] != "referenced": det["%s|%s|%s" % (r["unit"], r["state"], r["detail"])] += 1
res["non_referenced_by_detail"] = dict(det)
json.dump(res, open(OUTJ, "w"), indent=1); print(json.dumps({k: v for k, v in res.items() if k != "non_referenced_by_detail"}, indent=1)[:3500])

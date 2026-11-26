"""T9-14: per-unit reconciliation of the ledger with the full scan, and the protein-side (reverse facet) decision numbers. Writes results/ledger_check.json."""
import glob, json, duckdb, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
O = C.OUT; B = C.BOUT
units = C.link_units(); R = {}
c = duckdb.connect(); c.execute("SET threads=32; SET memory_limit='80GB'")
led = dict(c.execute(f"select ui, count(*) from read_parquet('{O}/ledger/hc700-state.parquet') group by 1").fetchall())
bad = []; tot_ge = tot_all = 0
for i, u in enumerate(units):
    h = json.load(open(f"{B}/scan/hist/{u['key']}.json"))
    ge = sum(n for s, n in h["hist"] if s >= 700); tot_ge += ge; tot_all += h["rows"]
    assert h["rows"] == u["records"]
    if led.get(i, 0) != ge: bad.append((u["key"][:12], led.get(i, 0), ge))
R["units"] = len(units); R["units_with_ledger_count_ne_scan_ge700"] = len(bad); R["examples"] = bad[:5]
R["scan_rows_total"] = tot_all; R["scan_ge700"] = tot_ge; R["scan_lt700"] = tot_all - tot_ge; R["ledger_rows"] = sum(led.values()); R["catalog_records"] = sum(u["records"] for u in units)
# reverse (protein-side) facet decision: per UniProt, top-32 compounds by score (same rule family); share already present among compound-side shown lines
c.execute(f"CREATE TABLE p AS SELECT cid, acc, score, reviewed, rank cr FROM read_parquet('{O}/pairs/pairs.parquet') WHERE has_item")
c.execute("CREATE TABLE pr AS SELECT *, row_number() OVER (PARTITION BY acc ORDER BY score DESC, cid) prk FROM p")
R["reverse"] = dict(zip(["pairs", "proteins", "proteins_reviewed"], c.execute("SELECT count(*), count(DISTINCT acc), count(DISTINCT acc) FILTER (WHERE reviewed) FROM p").fetchone()))
r = c.execute("SELECT count(*), count(*) FILTER (WHERE cr <= 32) FROM pr WHERE prk <= 32").fetchone()
R["reverse"].update(reverse_topk_pairs=r[0], of_which_already_in_compound_side_shown=r[1], share_already_present=r[1] / r[0], compound_side_shown_pairs=c.execute("SELECT count(*) FROM p WHERE cr <= 32").fetchone()[0])
R["reverse"]["proteins_with_pair_in_built_protein_pack_note"] = "protein pack primaries: Swiss-Prot 575,748 + TrEMBL 149,430,635; accessions here are UniProt primaries from idmapping/DR STRING"
json.dump(R, open(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/results/ledger_check.json", "w"), indent=1); print(json.dumps(R, indent=1))

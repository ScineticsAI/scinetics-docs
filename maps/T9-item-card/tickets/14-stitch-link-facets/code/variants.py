"""T9-14: the four rule variants side by side, same code path as prep_stitch.py (maps, ranking, cap 32), counts only.
 chem: E1 (stereo ids) | E1+E2 (plus flat ids);  protein: strict (exactly one candidate) | strict+extended (single Swiss-Prot among several). Writes results/variants.json."""
import json, os, sys, time
import duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
EV = C.BR + "/chemical/stitch-paths-factorized/stitch-source-association-evidence.parquet"
PE = C.BR + "/chemical/stitch-paths-factorized/protein-candidate-endpoints.parquet"
IDM = C.BOUT + "/string-uniprot-idmap/pairs.parquet"; CHM = C.BOUT + "/chemical-map/chem-map.parquet"
AI = "/nas/nas3/users/wzc/datasets/training-items-v1/t9-05-cpd-20261111/anchor_index"
SP = "/nas/nas5/users/wzc/datasets/uniprot-swiss-prot/l1/20261101-v3/input-6e3bca6ea9b6f35d/records/part-*.parquet"
c = duckdb.connect(); c.execute("SET threads=%d" % C.cores()); c.execute("SET memory_limit='%dGB'" % int(os.environ.get("T914_MEM", 100))); c.execute("SET temp_directory='%s/tmp'" % C.OUT)
c.execute("CREATE TABLE ev AS SELECT source_chemical_id ch, source_string_id st, try_cast(source_raw_score AS INT) sc FROM read_parquet('%s')" % EV)
c.execute("CREATE TABLE item_cid AS SELECT DISTINCT cid::BIGINT cid FROM read_parquet('%s/u*.parquet') WHERE cid IS NOT NULL AND inchikey IS NOT NULL" % AI)
c.execute("CREATE TABLE sp AS SELECT DISTINCT accession acc FROM read_parquet('%s')" % SP)
c.execute("CREATE TABLE cmall AS SELECT DISTINCT 'stitch:' || entity_id ch, cid::BIGINT cid, via FROM read_parquet('%s')" % CHM)
c.execute("""CREATE TABLE pm0 AS SELECT string_id st, acc FROM (SELECT string_id, replace(uniprot_id,'uniprot:','') acc FROM read_parquet('%s') UNION SELECT string_id, uniprot FROM read_parquet('%s') WHERE taxid_agree)""" % (PE, IDM))
c.execute("CREATE TABLE pd AS SELECT st, count(*) n, sum((acc IN (SELECT acc FROM sp))::INT) nrev FROM pm0 GROUP BY 1")
R = {}; t0 = time.time()
for chem in ("E1", "E1+E2"):
    for prot in ("strict", "strict+extended"):
        c.execute("DROP TABLE IF EXISTS cm"); c.execute("DROP TABLE IF EXISTS cdeg"); c.execute("DROP TABLE IF EXISTS pm"); c.execute("DROP TABLE IF EXISTS pr"); c.execute("DROP TABLE IF EXISTS rk")
        c.execute("CREATE TABLE cm AS SELECT * FROM cmall" + ("" if chem == "E1+E2" else " WHERE via LIKE 'E1%'"))
        c.execute("CREATE TABLE cdeg AS SELECT ch, count(DISTINCT cid) n FROM cm GROUP BY 1")
        cond = "pd.n = 1" if prot == "strict" else "(pd.n = 1 OR pd.nrev = 1)"
        c.execute("CREATE TABLE pm AS SELECT pm0.st, pm0.acc FROM pm0 JOIN pd USING(st) WHERE %s AND (pd.n = 1 OR pm0.acc IN (SELECT acc FROM sp))" % cond)
        c.execute("CREATE TABLE pr AS SELECT cm.cid, pm.acc, max(ev.sc) score, count(*) n_rows FROM ev JOIN cdeg ON cdeg.ch = ev.ch AND cdeg.n = 1 JOIN cm ON cm.ch = ev.ch JOIN pm ON pm.st = ev.st JOIN item_cid ic ON ic.cid = cm.cid GROUP BY 1,2")
        c.execute("CREATE TABLE rk AS SELECT *, row_number() OVER (PARTITION BY cid ORDER BY score DESC, (acc NOT IN (SELECT acc FROM sp)), acc) rank FROM pr")
        r = c.execute("SELECT count(*), count(DISTINCT cid), sum(n_rows), count(*) FILTER (WHERE rank <= 32), sum(n_rows) FILTER (WHERE rank <= 32) FROM rk").fetchone()
        R[chem + " | " + prot] = dict(pairs=r[0], compounds=r[1], hc_rows_behind_pairs=int(r[2]), shown_lines=r[3], hc_rows_behind_shown_pairs=int(r[4]), seconds=round(time.time() - t0))
        print(chem, prot, R[chem + " | " + prot], flush=True)
json.dump(R, open(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/results/variants.json", "w"), indent=1)

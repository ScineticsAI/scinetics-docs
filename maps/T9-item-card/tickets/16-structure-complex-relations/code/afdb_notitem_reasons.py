"""Why are AF accessions of the Proteina index not prot-pack items? Classifies the 'not_item' ids: present in UniProt idmapping_selected 2026_03 (current UniProtKB accession) or not.
usage: afdb_notitem_reasons.py WORK OUTJSON THREADS MEM_GIB.  Reads: WORK/afdb/{d21,fs}.parquet, prot-pack item tables (primary accession), secondary_to_primary, idmapping_selected.tab.gz column 1."""
import duckdb, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import t16lib as L
work, oj, thr, mem = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
con = duckdb.connect(); con.execute("PRAGMA threads=%d; PRAGMA memory_limit='%dGB'; PRAGMA temp_directory='%s/afdb/_tmp2'" % (thr, mem, work)); t0 = time.time()
T10 = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-10-prot-facets-20261111"; P = L.PROT_B
SEC = "/nas/nas6/users/wzc/datasets/_l2_bridges/20261111-protein-bridge-facets/secondary-accessions/secondary_to_primary.parquet"
con.execute("CREATE TABLE ids AS SELECT acc FROM '%s/afdb/d21.parquet' UNION SELECT acc FROM '%s/afdb/fs.parquet'" % (work, work))
con.execute("""CREATE TABLE it AS SELECT DISTINCT anchor_value acc FROM read_parquet('%s/items/B/prot-pack-v3/*.parquet') UNION SELECT anchor_value FROM read_parquet('%s/items/B/prot-pack-v2-nosec/*.parquet')
   UNION SELECT anchor_value FROM read_parquet('%s/items/B/prot-pack-v1/*.parquet')""" % (T10, P, P))
con.execute("CREATE TABLE sec AS SELECT secondary_accession s, n_owner_entries n FROM '%s'" % SEC)
con.execute("""CREATE TABLE ni AS SELECT i.acc FROM ids i LEFT JOIN it ON it.acc = i.acc LEFT JOIN sec s ON s.s = i.acc WHERE it.acc IS NULL AND s.s IS NULL""")
R = {"ids": con.execute("SELECT count(*) FROM ids").fetchone()[0], "not_item": con.execute("SELECT count(*) FROM ni").fetchone()[0]}
con.execute("""CREATE TABLE idm AS SELECT column00 ac FROM read_csv('/nas/nas3/users/wzc/datasets/uniprot-idmapping/raw/2026_03/idmapping_selected.tab.gz', delim='\\t', header=false, quote='', escape='', columns={'column00':'VARCHAR','column01':'VARCHAR','column02':'VARCHAR','column03':'VARCHAR','column04':'VARCHAR','column05':'VARCHAR','column06':'VARCHAR','column07':'VARCHAR','column08':'VARCHAR','column09':'VARCHAR','column10':'VARCHAR','column11':'VARCHAR','column12':'VARCHAR','column13':'VARCHAR','column14':'VARCHAR','column15':'VARCHAR','column16':'VARCHAR','column17':'VARCHAR','column18':'VARCHAR','column19':'VARCHAR','column20':'VARCHAR','column21':'VARCHAR'}, strict_mode=false, ignore_errors=true)""") if False else None
con.execute("""CREATE TABLE idm AS SELECT split_part(line, chr(9), 1) ac FROM read_csv('/nas/nas3/users/wzc/datasets/uniprot-idmapping/raw/2026_03/idmapping_selected.tab.gz', columns={'line':'VARCHAR'}, header=false, delim=chr(1), quote='', escape='', strict_mode=false)""")
R["idmapping_rows"] = con.execute("SELECT count(*) FROM idm").fetchone()[0]
R["not_item_in_idmapping_2026_03"] = con.execute("SELECT count(*) FROM ni JOIN idm ON idm.ac = ni.acc").fetchone()[0]
R["not_item_not_in_idmapping"] = R["not_item"] - R["not_item_in_idmapping_2026_03"]
R["items_in_idmapping"] = con.execute("SELECT count(*) FROM it JOIN idm ON idm.ac = it.acc").fetchone()[0]; R["items"] = con.execute("SELECT count(*) FROM it").fetchone()[0]
R["pattern_not_item"] = {k: v for k, v in con.execute("SELECT CASE WHEN acc LIKE 'A0A%' THEN 'A0A*' WHEN length(acc)=6 THEN 'len6' WHEN length(acc)=10 THEN 'len10' ELSE 'other' END p, count(*) FROM ni GROUP BY 1").fetchall()}
R["sample_not_item_ids"] = [r[0] for r in con.execute("SELECT acc FROM ni ORDER BY sha256('20261112|' || acc) LIMIT 10").fetchall()]
R["seconds"] = round(time.time() - t0, 1); json.dump(R, open(oj, "w"), indent=1); print(R)

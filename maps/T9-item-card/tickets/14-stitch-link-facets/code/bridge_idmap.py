"""T9-14 bridge A: STRING protein id -> UniProt accession through the UniProt idmapping_selected release file (2026_03, sha256 pinned in SOURCE.json).
Match rule (explicit identifier only): STRING id 'string:<taxid>.<rest>' matches a UniProt row when <rest> equals one entry of the row's
Ensembl_PRO column (col 21) or RefSeq column (col 4), version suffix '.N' stripped on the UniProt side, AND the row's NCBI-taxon (col 13) equals <taxid>.
Rows whose identifier matches but whose taxon differs are written with taxid_agree=false (HOLD, never merged).
Writes BOUT/string-uniprot-idmap/pairs.parquet (string_id, uniprot, via, uniprot_taxon, string_taxid, taxid_agree) and manifest.json.
usage: bridge_idmap.py"""
import json, os, sys, time, hashlib
import duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
IDM = "/nas/nas3/users/wzc/datasets/uniprot-idmapping/raw/2026_03/idmapping_selected.tab.gz"
EV = C.BR + "/chemical/stitch-paths-factorized/stitch-source-association-evidence.parquet"
out = C.BOUT + "/string-uniprot-idmap"; os.makedirs(out, exist_ok=True)
fin = out + "/pairs.parquet"
if os.path.exists(fin) and os.path.exists(out + "/manifest.json"):
    print("exists"); sys.exit(0)
t0 = time.time()
c = duckdb.connect(); c.execute("SET threads=%d" % C.cores()); c.execute("SET memory_limit='%dGB'" % int(os.environ.get("T914_MEM", 48)))
c.execute("SET temp_directory='%s/tmp'" % out); c.execute("SET preserve_insertion_order=false")
c.execute("CREATE TABLE sid AS SELECT DISTINCT source_string_id string_id, regexp_extract(source_string_id,'^string:(\\d+)\\.(.+)$',1) tax, regexp_extract(source_string_id,'^string:(\\d+)\\.(.+)$',2) rest FROM read_parquet('%s')" % EV)
assert c.execute("SELECT count(*) FROM sid WHERE tax='' OR rest=''").fetchone()[0] == 0
nsid = c.execute("SELECT count(*) FROM sid").fetchone()[0]
cols = ", ".join("'c%d': 'VARCHAR'" % i for i in range(1, 23))
c.execute("CREATE VIEW im AS SELECT c1 ac, c4 refseq, c13 taxon, c21 ensp FROM read_csv('%s', delim='\t', header=false, quote='', escape='', null_padding=true, compression='gzip', columns={%s}, parallel=true)" % (IDM, cols))
c.execute("""CREATE TABLE ex AS
 SELECT ac, 'Ensembl_PRO' via, taxon, regexp_replace(trim(x),'\\.\\d+$','') ident FROM (SELECT ac, taxon, unnest(string_split(ensp,'; ')) x FROM im WHERE ensp <> '')
 UNION ALL
 SELECT ac, 'RefSeq' via, taxon, regexp_replace(trim(x),'\\.\\d+$','') FROM (SELECT ac, taxon, unnest(string_split(refseq,'; ')) x FROM im WHERE refseq <> '')""")
nex = c.execute("SELECT count(*) FROM ex").fetchone()[0]
c.execute("COPY (SELECT DISTINCT s.string_id, e.ac uniprot, e.via, e.taxon uniprot_taxon, s.tax string_taxid, (e.taxon = s.tax) taxid_agree FROM sid s JOIN ex e ON e.ident = s.rest ORDER BY 1,2,3) TO '%s.tmp' (FORMAT PARQUET, COMPRESSION ZSTD)" % fin)
os.replace(fin + ".tmp", fin)
r = c.execute("SELECT count(*), count(DISTINCT string_id), sum(taxid_agree::INT), count(DISTINCT string_id) FILTER (WHERE taxid_agree) FROM read_parquet('%s')" % fin).fetchone()
m = dict(source=IDM, source_sha256_pinned=json.load(open(os.path.dirname(IDM)+"/SOURCE.json"))["files"]["idmapping_selected.tab.gz"]["sha256_local"], distinct_string_ids_in_hc700_rows=nsid, idmapping_identifier_rows=nex,
         pairs=r[0], string_ids_with_any_pair=r[1], pairs_taxid_agree=r[2], string_ids_with_taxid_agree_pair=r[3], seconds=time.time() - t0,
         rule="exact identifier equality (version stripped on UniProt side) + taxid equality; non-agreeing taxid rows kept with taxid_agree=false and never merged",
         code_sha256=hashlib.sha256(open(__file__, "rb").read()).hexdigest())
json.dump(m, open(out + "/manifest.json", "w"), indent=1); print(m)

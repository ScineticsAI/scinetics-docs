"""Band check: a band segment must (1) share no item_id and no src_record_id with the base segment, (2) have every row's id (CID | ZINC id) in the band's hash residue (sha256('conf3d|'||id) 32-bit mod M = R).
usage: band_check.py DS WORK BASE_SEG_DIR BAND_SEG_DIR M R OUTJSON.  For zinc20-3d the id is read from the record map (WORK/raw/map)."""
import duckdb, json, sys
ds, work, base, band, M, Rr, oj = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
con = duckdb.connect(); con.execute("PRAGMA threads=16; PRAGMA memory_limit='70GB'")
B = "read_parquet('%s/*.parquet', union_by_name=true)" % base; N = "read_parquet('%s/*.parquet', union_by_name=true)" % band
R = {"dataset": ds, "base": base, "band": band, "modulus": M, "residue": Rr}
R["band_rows"] = con.execute("SELECT count(*) FROM %s WHERE append_text IS NOT NULL" % N).fetchone()[0]
R["base_rows"] = con.execute("SELECT count(*) FROM %s WHERE append_text IS NOT NULL" % B).fetchone()[0]
R["item_overlap_with_base"] = con.execute("SELECT count(*) FROM %s n SEMI JOIN %s b ON b.item_id = n.item_id" % (N, B)).fetchone()[0]
R["record_overlap_with_base"] = con.execute("SELECT count(*) FROM %s n SEMI JOIN %s b ON b.src_record_id = n.src_record_id" % (N, B)).fetchone()[0]
if ds == "pubchem-3d":
    idq = "SELECT n.anchor_value src_id FROM %s n" % N
else:
    idq = "SELECT m.src_id FROM %s n JOIN read_parquet('%s/raw/map/zinc20-3d/*.parquet') m ON m.record_id = n.src_record_id" % (N, work)
R["rows_with_wrong_residue"] = con.execute("SELECT count(*) FROM (%s) WHERE ((('0x' || substr(sha256('conf3d|' || src_id), 1, 8))::BIGINT) %% %d) <> %d" % (idq, M, Rr)).fetchone()[0]
R["rows_checked"] = con.execute("SELECT count(*) FROM (%s)" % idq).fetchone()[0]
R["pass"] = R["item_overlap_with_base"] == 0 and R["record_overlap_with_base"] == 0 and R["rows_with_wrong_residue"] == 0 and R["rows_checked"] == R["band_rows"]
json.dump(R, open(oj, "w"), indent=1); print(R)

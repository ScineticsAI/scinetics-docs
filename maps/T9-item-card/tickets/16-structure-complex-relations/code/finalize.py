"""Assemble the T9-16 licence registry, retag table, ledger summary and manifest from the finished segments.
usage: finalize.py OUT TICKETDIR
Licence strings are READ from the T9-13 licence table (rows C01 PubChem, C05 PubChemQC, L01 ZINC20) and from the saved GitHub licence API replies in TICKETDIR/evidence
(PLINDER, PPIRef, Proteina: repository licences, not dataset licences -> dataset licence 'unverified')."""
import csv, glob, hashlib, json, os, sys, time
import duckdb
out, T = sys.argv[1], sys.argv[2]
sys.path.insert(0, T + "/code"); import t16lib as L
con = duckdb.connect(); con.execute("PRAGMA threads=16")
LT = {r["id"]: r for r in csv.DictReader(open(T + "/../13-licence-verification/licence-table.csv"))}
def gh(n):
    j = json.load(open(T + "/evidence/" + n)); t = open(T + "/evidence/" + n.replace(".json", ".time")).read().strip()
    return "GitHub repository licence API: %s (%s); %s; retrieved %s" % ((j.get("license") or {}).get("spdx_id"), (j.get("license") or {}).get("name"), j.get("html_url"), t)
REG = {
 "pubchem": dict(tag_class=LT["C01"]["tag_class"], license_string=LT["C01"]["found"], evidence=LT["C01"]["evidence"], source="T9-13 row C01"),
 "pubchemqc-b3lyp": dict(tag_class=LT["C05"]["tag_class"], license_string=LT["C05"]["found"], evidence=LT["C05"]["evidence"], source="T9-13 row C05"),
 "zinc20": dict(tag_class=LT["L01"]["tag_class"], license_string=LT["L01"]["found"], license_status="unverified: no licence text could be read (T9-13 row L01)", evidence=LT["L01"]["evidence"], source="T9-13 row L01"),
 "ppiref": dict(tag_class="INTERNAL_RESEARCH_USER_APPROVED", license_string="dataset licence unverified; code repository licence only: " + gh("lic_anton-bushuiev_PPIRef.json"), evidence="evidence/lic_anton-bushuiev_PPIRef.json", source="this ticket"),
 "plinder": dict(tag_class="INTERNAL_RESEARCH_USER_APPROVED", license_string="dataset licence unverified; code repository licence only: " + gh("lic_plinder-org_plinder.json"), evidence="evidence/lic_plinder-org_plinder.json", source="this ticket"),
 "proteina-index": dict(tag_class="INTERNAL_RESEARCH_USER_APPROVED", license_string="dataset licence unverified; only the code repository licence was read (the GitHub API names it LICENSE, SPDX NOASSERTION, 'Other'): " + gh("lic_proteina2.json"), evidence="evidence/lic_proteina2.json", source="this ticket"),
}
SEGLIC = {}
BANDS = {"conformer3d-pubchem-3d-band1": ("pubchem-3d", 4, 2), "conformer3d-pubchem-3d-band2": ("pubchem-3d", 4, 1), "conformer3d-pubchem-3d-band3": ("pubchem-3d", 4, 3), "conformer3d-zinc20-3d-band1": ("zinc20-3d", 16, 8)}
def segrole(k):
    if k in BANDS:
        ds, m, r = BANDS[k]
        return dict(segment_role="band", segment_tag="band:%s:mod%d=%d" % (ds, m, r), hash_rule="int(sha256('conf3d|'+id)[:8],16) mod %d = %d" % (m, r), generated="generated 3D coordinate text (computed, not measured)")
    return dict(segment_role="base", segment_tag="base", hash_rule=None, generated=("generated 3D coordinate text (computed, not measured)" if k.startswith("conformer3d") or k == "qc_b3lyp" else None))
R = {"written_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "licence_use": "internal non-commercial research only", "registry": REG, "segments": {}}
os.makedirs(out + "/license_retag", exist_ok=True)
rows = []
for d in sorted(glob.glob(out + "/seg/*")):
    k = os.path.basename(d)
    q = con.execute("SELECT license_id, count(*), sum(n_bytes), count(DISTINCT item_id) FROM read_parquet('%s/*.parquet') GROUP BY 1" % d).fetchall()
    for lid, n, b, ni in q:
        rows.append(dict(kind=k, license_id=lid, tag_class=REG[lid]["tag_class"], rows=n, items=ni, bytes=int(b), **segrole(k)))
    R["segments"][k] = dict(rows=sum(x[1] for x in q), bytes=int(sum(x[2] for x in q)), disk_bytes=sum(os.path.getsize(f) for f in glob.glob(d + "/*.parquet")), files=len(glob.glob(d + "/*.parquet")))
json.dump(dict(rows=rows, registry=REG), open(out + "/license_retag/retag.json", "w"), indent=1)
json.dump(REG, open(out + "/license-registry.json", "w"), indent=1)
# ledger uniqueness and totals
led = {}
for d in sorted(glob.glob(out + "/ledger/*")):
    k = os.path.basename(d)
    key = "unit_id || ':' || unit_row" if "conformer3d" in k else "record_id"
    n, nd = con.execute("SELECT count(*), count(DISTINCT %s) FROM read_parquet('%s/*.parquet', union_by_name=true)" % (key, d)).fetchone()
    st = dict(con.execute("SELECT state, count(*) FROM read_parquet('%s/*.parquet') GROUP BY 1 ORDER BY 1" % d).fetchall())
    led[k] = dict(rows=n, distinct_keys=nd, duplicate_keys=n - nd, states=st)
for d in sorted(glob.glob(out + "/ledger_rev2-*")):
    k = "REV2:" + os.path.basename(d)
    n, nd = con.execute("SELECT count(*), count(DISTINCT unit_id || ':' || unit_row) FROM read_parquet('%s/*.parquet')" % d).fetchone()
    led[k] = dict(rows=n, distinct_keys=nd, duplicate_keys=n - nd, states=dict(con.execute("SELECT state, count(*) FROM read_parquet('%s/*.parquet') GROUP BY 1 ORDER BY 1" % d).fetchall()))
R["ledgers"] = led
badk = {k: v["duplicate_keys"] for k, v in led.items() if v["duplicate_keys"]}
R["ledger_duplicate_keys_error"] = badk
if badk: print("ERROR duplicate ledger keys", badk)
R["segment_tags"] = {k: dict(segrole(k), license_use="internal non-commercial research only", license_ids=sorted({r["license_id"] for r in rows if r["kind"] == k}), tag_classes=sorted({r["tag_class"] for r in rows if r["kind"] == k}), rows=R["segments"][k]["rows"], catalog_sha256=hashlib.sha256(open(L.CATALOG, "rb").read()).hexdigest()) for k in R["segments"]}
R["inputs"] = dict(l1_catalog=L.CATALOG, l1_catalog_sha256=hashlib.sha256(open(L.CATALOG, "rb").read()).hexdigest(), reader_catalog_env="L1_V3_CATALOG=/nas/nas3/users/wzc/datasets/_catalog-v3-draft",
                   cpd_pack=L.CPD, zinc_pack=L.ZINC, struct_pack=L.STRUCT, prot_pack=L.PROT_B, protected=L.PROTECTED, seed=L.SEED, build_id=L.BUILD_ID)
R["code_sha256"] = {os.path.basename(f): hashlib.sha256(open(f, "rb").read()).hexdigest() for f in sorted(glob.glob(T + "/code/*.py"))}
json.dump(R, open(out + "/manifest.json", "w"), indent=1, default=str)
print(json.dumps({k: R[k] for k in ("segments", "ledgers")}, indent=1)[:4000])

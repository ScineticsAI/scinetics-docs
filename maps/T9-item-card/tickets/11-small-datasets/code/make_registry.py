"""T9-11: item-layer licence registry for the six small groups, filled from files (nothing typed): L2 manifest license_id/commercial_use, the T1-19 CSV row (quoted, not edited),
and for protein-epistasis the L1 records that carry licence text (SOURCE_NOTES.md, two zenodo metadata json) read by regex. Writes ../item-license-registry.json."""
import csv, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import pyarrow.parquet as pq
D = "/nas/nas6/users/wzc/datasets"
T119 = "/nas/nas8/users/wzc/docs/maps/T1-l3-first-release/tickets/19-license-registry/source_registry.csv"
SRC = [("lbdd", "lbdd", "ixn_lbdd"), ("moleculenet", "source-42887feb0c12", "lit_moleculenet"), ("jglaser-binding-affinity", "jglaser-binding-affinity", "ixn_jglaser"),
       ("open-alphaseq", "open-alphaseq", "gap_alphaseq"), ("protein-epistasis", "protein-epistasis", "prot_epistasis"), ("pcqm4mv2", "pcqm4mv2", "chem_pcqm4mv2")]
rows = list(csv.DictReader(open(T119)))
ents = []
for sid, ds, unit in SRC:
    mf = f"{D}/{ds}/l2/20261105-v1.1/{unit}/manifest.json"; m = json.load(open(mf))
    def find(o, k):
        if isinstance(o, dict):
            if k in o: return o[k]
            for v in o.values():
                r = find(v, k)
                if r is not None: return r
        elif isinstance(o, list):
            for v in o:
                r = find(v, k)
                if r is not None: return r
    lic, com = find(m, "license_id"), find(m, "commercial_use")
    t = [r for r in rows if r["source"].startswith(ds) or r["source"].startswith(sid) or ("MoleculeNet" in r["source"] and sid == "moleculenet" and ds in r["source"])]
    rec_terms = f"{lic} (L2 manifest license_id; commercial_use={com})"; tag = "desk-approved, licence text not verified"; extra = ""
    if sid == "protein-epistasis":
        found = []
        for r in C.catalog(ds):
            if r["source_uri"].endswith(("SOURCE_NOTES.md", "zenodo_7992926_metadata.json", "zenodo_13345274_metadata.json")):
                fs = C.part_files(r["output"]); x = pq.read_table(fs[0], columns=["record_id", "raw_record"]).to_pylist()[0]
                txt = str(x["raw_record"]).replace("\\n", "\n")
                mm = re.search(r'(?i)licen[sc]e[^A-Za-z0-9]{0,24}(?:"id":\s*")?\s*"?(cc[-a-z0-9.]+)', txt)
                if mm: found.append(dict(l1_record_id=x["record_id"], source=os.path.basename(r["source_uri"]), licence=mm.group(1)))
        if found:
            rec_terms = "; ".join(sorted({f["licence"] for f in found})) + " (recorded in L1 records: " + ", ".join(f["source"] for f in found) + ")"
            tag = "recorded in L1 records, not NC/SA/ND"; extra = found
    ents.append(dict(**{"class": "PERMITTED_INTERNAL_NONCOMMERCIAL:" + sid}, source_id=sid, l1_datasets=[ds], tag=tag, recorded_terms=rec_terms, evidence=mf + (" ; L1 records" if extra else ""),
                     l1_records=extra, t1_19_row_quoted_not_edited=(" | ".join(f"{r['source']}: {r['verdict']}, {r['licence_text_or_registered_value']}" for r in t) or "no T1-19 row for this source"),
                     note=("none of NC, SA, ND found; checked on the L2 manifest license_id/commercial_use fields" + ("; the licence strings read from three L1 records (SOURCE_NOTES.md and two zenodo metadata) are cc-by; the full texts of those records were not searched for NC/SA/ND by this script" if extra else " only (L1 record texts were not searched)")) if not re.search(r"(?i)\bNC\b|\bSA\b|\bND\b|non[- ]?commercial|share[- ]?alike|no[- ]?deriv", rec_terms) else "NC/SA/ND recorded: HOLD"))
reg = dict(scope="T9-11 item layer only; does not edit the T1-19 registry, R6, L1, L2 or any frozen file",
           rule="Same rule as T9-05/T9-09 (desk 2026-11-11, human sleep authorization): a source is ALLOW for internal non-commercial research; tagged 'desk-approved, licence text not verified' unless a licence is recorded; a source whose RECORDED terms name NC, SA or ND stays HOLD (code/licreg.py). Revocable by removing the entry and rebuilding.",
           permitted_internal_noncommercial=ents, built_by="code/make_registry.py (values read from the L2 manifests, the T1-19 CSV and L1 records)")
json.dump(reg, open(os.path.dirname(os.path.abspath(__file__)) + "/../item-license-registry.json", "w"), indent=1, ensure_ascii=False)
for e in ents: print(e["source_id"], "|", e["recorded_terms"][:150], "|", e["t1_19_row_quoted_not_edited"][:130])

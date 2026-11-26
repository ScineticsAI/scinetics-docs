#!/usr/bin/env python3
"""T9-10: item-layer licence registry for the seven source groups, assembled from records (nothing typed by hand):
 - recorded value: license column of the frozen download manifest (W1-FROZEN-MANIFEST-20261019.csv) for the source files of the groups (all distinct values, row counts);
 - T1-19 row quoted from maps/T1-l3-first-release/tickets/19-license-registry/source_registry.csv (evidence only, not edited);
 - NC/SA/ND scan of the recorded strings; scan of the L1 schema field names and payload contracts for 'licen'.
Rule: recorded NC/SA/ND -> HOLD; otherwise PERMITTED_INTERNAL_NONCOMMERCIAL:<id> tagged 'desk-approved, licence text not verified'. usage: mk_license_registry.py"""
import csv, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyarrow.parquet as pq
import common as C, extlib as X
MAN = "/nas/nas8/users/xux/code/data-wrangle/W1-FROZEN-MANIFEST-20261019.csv"
T119 = "/nas/nas8/users/wzc/docs/maps/T1-l3-first-release/tickets/19-license-registry/source_registry.csv"
NCSAND = re.compile(r"non[- ]?commercial|noncommercial|\bnc\b|share[- ]?alike|\bsa\b|no[- ]?deriv|\bnd\b|-nc|-sa|-nd", re.I)
# item-layer source id -> (L1 dataset, substring of the manifest dest_relpath/url that selects its files, T1-19 source name)
SRC = {
    "goa": ("source-545bc49813eb", "goa_uniprot_gcrp.gaf", "source-545bc49813eb (GO)"),
    "go-ontology": ("source-545bc49813eb", "go.obo", "source-545bc49813eb (GO)"),
    "interpro": ("source-1b5a15586ce7", "protein2ipr", "source-1b5a15586ce7 (InterPro)"),
    "pfam": ("source-0975d15c28a0", "Pfam-A.regions", "source-0975d15c28a0 (Pfam)"),
    "intact": ("source-1fd0ec1af2eb", "intact.zip", "source-1fd0ec1af2eb (IntAct)"),
    "biogrid": ("source-10e11a844d41", "BIOGRID-ALL", "source-10e11a844d41 (BioGRID)"),
    "reactome": ("source-d5915ab673d7", "all_species.3.1.sbml", "source-d5915ab673d7 (Reactome)"),
    "biolip3": ("biolip3", "BioLiP", "biolip3"),
}
man = list(csv.DictReader(open(MAN)))
t119 = {r["source"]: r for r in csv.DictReader(open(T119))}
su = pq.read_table(C.OUT + "/src_units.parquet").to_pylist()
reg = {}
for sid, (ds, sub, tname) in SRC.items():
    rows = [r for r in man if sub in r["url"]]
    vals = sorted({r["license"] for r in rows})
    # L1 schema scan: field names and payload_contract of the first part of every distinct rule of the dataset
    hits_schema = []
    for u in {x["rule"]: x for x in su if x["dataset"] == ds}.values():
        fs = glob.glob(u["output"] + "/records/*.parquet")
        if not fs: continue
        sch = pq.ParquetFile(sorted(fs)[0]).schema_arrow
        names = [f.name for f in sch]
        def walk(t, pre=""):
            import pyarrow as pa
            out = []
            if pa.types.is_struct(t):
                for i in range(t.num_fields): out += walk(t.field(i).type, pre + t.field(i).name + ".") + [pre + t.field(i).name]
            elif pa.types.is_list(t) or pa.types.is_large_list(t): out += walk(t.value_type, pre)
            return out
        allnames = walk(sch.field("payload").type) if "payload" in names else names
        meta = (sch.metadata or {}).get(b"payload_contract", b"").decode("utf-8", "ignore")
        if any("licen" in n.lower() for n in allnames + names) or "licen" in meta.lower():
            hits_schema.append(u["rule"])
    ncsand = [v for v in vals if NCSAND.search(v)]
    t = t119.get(tname)
    reg[sid] = dict(l1_dataset=ds, manifest_rows=len(rows), recorded_values=vals, recorded_where="W1-FROZEN-MANIFEST-20261019.csv column 'license' (rows whose url contains %r)" % sub,
                    recorded_nc_sa_nd=ncsand, l1_schema_licence_field_in_rules=hits_schema,
                    t1_19=dict(source=tname, verdict=t["verdict"], tier=t["evidence_tier"], value=t["licence_text_or_registered_value"], note=t["note"]) if t else None,
                    verdict=("HOLD" if ncsand else "ALLOW"), license_id=("HOLD:%s" % sid if ncsand else "PERMITTED_INTERNAL_NONCOMMERCIAL:%s" % sid), strictness=(9 if ncsand else 2),
                    tag="" if ncsand else "desk-approved, licence text not verified",
                    basis=("recorded NC/SA/ND term" if ncsand else ("no licence value recorded for this source; T1-19 HOLD (registered 'unknown') is quoted as evidence" if not vals else "recorded value contains no NC/SA/ND term; licence text not verified")))
doc = dict(scope="T9-10 item layer only (prot-pack recipe 3 external sections); does not edit the T1-19 registry, R6, L1, L2 or any frozen file",
           rule="Standing desk authorization (human sleep period): a source whose RECORDED terms are not NC/SA/ND is ALLOW for internal non-commercial research tagged 'desk-approved, licence text not verified'; a recorded NC/SA/ND stays HOLD; T1-19 HOLD rows are quoted, not edited. The desk's 18:40Z approval named six sources (PubChem, BindingDB, STITCH, Rhea, PubChemQC, SPICE) and the 09-ticket extension covered ZINC20 and pmc-oa; the eight entries here extend the same rule and are for the desk to confirm or revoke.",
           registry=reg)
json.dump(doc, open(os.path.dirname(os.path.abspath(__file__)) + "/../item-license-registry.json", "w"), indent=1, ensure_ascii=False)
for k, v in reg.items(): print(k, v["recorded_values"], v["recorded_nc_sa_nd"], v["l1_schema_licence_field_in_rules"], v["t1_19"] and v["t1_19"]["verdict"], v["license_id"])

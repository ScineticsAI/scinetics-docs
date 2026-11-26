#!/usr/bin/env python3
"""Licence relabel tables (the `license_id` column of the item tables is a builder label typed from memory and is superseded by these).
usage: license_relabel.py OUT
 license_relabel/by_dataset/part.parquet : one row per A dataset (join key l1_dataset)
 license_relabel/held_items/<ds>/<unit16>.parquet : one row per item held by patch/license_hold (join key item_id) with the record-level recorded term"""
import glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import build_a as B, pyarrow as pa, pyarrow.parquet as pq
OUT = sys.argv[1]
TAG = "PERMITTED_INTERNAL_NONCOMMERCIAL:"
NOTE_TAG = "desk-approved, licence text not verified"
card = "/nas/nas8/users/yjx/code/RSI-BioMatrix-CPT/data/megascience-public-v1/README.md"
D = {
 "pubmed": (TAG + "pubmed", "desk tag only", "", NOTE_TAG + "; no licence field in L1"),
 "biorxiv-abstracts-api-partial": (TAG + "biorxiv-abstracts-api-partial", "desk tag only", "", NOTE_TAG + "; records carry a `license` field (cc_by, cc0, cc_no, ...): NC/ND values are held item by item (see held_items), the other values are not mapped item by item"),
 "biorxiv-europe-pmc": (TAG + "biorxiv-europe-pmc", "desk tag only", "", NOTE_TAG + "; no licence field in L1"),
 "pes2o-v3": (TAG + "pes2o-v3", "desk tag only", "", NOTE_TAG + "; `oa_license` present in 11,063,281 of 45,200,821 records: NC/SA/ND values are held item by item (see held_items); records with no key stay under the tag"),
 "pmc-common-pile": (TAG + "pmc-common-pile", "desk tag only", "", NOTE_TAG + "; every record has `metadata.license` (CC BY, CC0, BY-SA); BY-SA records are held item by item (see held_items)"),
 "finefineweb": (TAG + "finefineweb", "desk tag only", "", NOTE_TAG + "; no licence key found in a full scan of extra_fields_json"),
 "fineweb-edu-sample-10bt": (TAG + "fineweb-edu-sample-10bt", "desk tag only", "", NOTE_TAG + "; no licence field in L1"),
 "moltextnet": (TAG + "moltextnet", "desk tag only", "", NOTE_TAG + "; no licence key found in a full scan of extra_fields_json"),
 "source-ccf889fe6089": ("cc-by-nc-sa-4.0", "dataset card (other copy)", card, "dataset card of a public copy of MegaScience, not of the L1 source directory; all items held (see held_items); copy vs L1 comparison in checks/megascience-compare.json"),
 "uspto-rxn-interleaved": (TAG + "uspto-rxn-interleaved", "desk tag only", "", NOTE_TAG + "; no licence field in L1"),
 "pmc-oa-xml-txt-partial": ("", "no items", "", "no items (out_of_recipe)"),
}
n = {}
for f in glob.glob(f"{OUT}/items/*/*.parquet"):
    ds = f.split("/")[-2]; n[ds] = n.get(ds, 0) + pq.ParquetFile(f).metadata.num_rows
sch = pa.schema([("l1_dataset", pa.string()), ("license_id", pa.string()), ("license_basis", pa.string()), ("license_source", pa.string()), ("note", pa.string()), ("items", pa.int64())])
os.makedirs(f"{OUT}/license_relabel/by_dataset", exist_ok=True)
B.atomic_write(f"{OUT}/license_relabel/by_dataset/part.parquet", pa.Table.from_pylist([dict(l1_dataset=k, license_id=v[0], license_basis=v[1], license_source=v[2], note=v[3], items=n.get(k, 0)) for k, v in D.items()], sch))
rec_src = {"pes2o-v3": "extra_fields_json metadata.oa_license of the L1 record", "pmc-common-pile": "extra_fields_json metadata.license of the L1 record", "biorxiv-abstracts-api-partial": "payload.license of the L1 record"}
hs = pa.schema([("item_id", pa.string()), ("license_id", pa.string()), ("license_basis", pa.string()), ("license_source", pa.string())])
tot = 0
for f in sorted(glob.glob(f"{OUT}/patch/license_hold/*/*.parquet")):
    ds = f.split("/")[-2]; t = pq.read_table(f, columns=["item_id", "recorded_license"])
    if ds == "source-ccf889fe6089":
        lic = ["cc-by-nc-sa-4.0"] * t.num_rows; basis = ["dataset card (other copy)"] * t.num_rows; src = [card] * t.num_rows
    else:
        lic = [str(x) for x in t["recorded_license"].to_pylist()]; basis = ["record field"] * t.num_rows; src = [rec_src[ds]] * t.num_rows
    os.makedirs(f"{OUT}/license_relabel/held_items/{ds}", exist_ok=True)
    B.atomic_write(f"{OUT}/license_relabel/held_items/{ds}/{os.path.basename(f)}", pa.Table.from_pydict(dict(item_id=t["item_id"].to_pylist(), license_id=lic, license_basis=basis, license_source=src), hs)); tot += t.num_rows
print("by_dataset rows", len(D), "held item rows", tot)

"""pmc-oa licence join r2: continuation fragments (empty pmcid) inherit the licence of their article = other items of the same source member (`member`).
Writes (additive; items/ and the r1 patch untouched): patch/license_hold/license_hold_r2.parquet (continuation items newly held), patch/license_label/license_label.parquet (per item: license_code, license_id, basis), checks_license_r2.json.
usage: pmc_oa_license_r2.py OUT"""
import collections, glob, json, os, re, sys
import pyarrow as pa, pyarrow.parquet as pq
OUT = sys.argv[1]
CAT = "/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/pmc-oa-xml-txt-partial.parquet"
lic = {}
for r in pq.read_table(CAT, columns=["output"]).to_pylist():
    for f in sorted(glob.glob(r["output"] + "/records/*.parquet")):
        t = pq.read_table(f, columns=["record_kind", "payload"]); kind = t["record_kind"].to_pylist(); nodes_all = t["payload"].combine_chunks().field("nodes").to_pylist()
        for k, nodes in zip(kind, nodes_all):
            if k != "source-metadata-fragment": continue
            d = {}
            for n in nodes:
                if n["name"] in ("pmcid", "version", "license_code") and n["kind"] != "object" and n["name"] not in d: d[n["name"]] = n["text"]
            lic[(d.get("pmcid"), d.get("version"))] = d.get("license_code")
HOLD = re.compile(r"(^|[ -])(NC|SA|ND)($|[ -])", re.I)
rows = []
for f in sorted(glob.glob(OUT + "/items/*.parquet")):
    rows += pq.read_table(f, columns=["item_id", "l1_record_id", "l1_part", "l1_row", "pmcid", "article_version", "member", "split"]).to_pylist()
mem_codes = collections.defaultdict(set)
for x in rows:
    if x["pmcid"] and (x["pmcid"], x["article_version"]) in lic: mem_codes[x["member"]].add(lic[(x["pmcid"], x["article_version"])])
lab = []; hold2 = []; basis_ct = collections.Counter(); unresolved = collections.Counter(); conflict = 0
for x in rows:
    if x["pmcid"]:
        key = (x["pmcid"], x["article_version"])
        if key in lic: code, basis = lic[key], "metadata_join"
        else: code, basis = "__no_metadata__", "no_metadata_match_for_header_pmcid"
    else:
        cs = mem_codes.get(x["member"], set())
        if len(cs) == 1: code, basis = next(iter(cs)), "member_inherit"
        elif len(cs) > 1: code, basis = "__conflict__", "member_has_several_codes"; conflict += 1
        else: code, basis = "__no_metadata__", "continuation_member_has_no_licensed_sibling"
    held = code not in ("__no_metadata__", "__conflict__", None) and bool(HOLD.search(code))
    if code is None: code_s = "null"
    else: code_s = code
    lid = "PERMITTED_INTERNAL_NONCOMMERCIAL:pmc-oa:" + (code_s if not code_s.startswith("__") else "unknown")
    if held: lid = "HOLD:pmc-oa:" + code_s
    lab.append((x["item_id"], code_s, lid, basis, held)); basis_ct[basis] += 1
    if held and basis == "member_inherit": hold2.append((x["item_id"], x["l1_record_id"], x["l1_part"], x["l1_row"], x["split"], code_s))
    if basis != "metadata_join" and basis != "member_inherit": unresolved[(basis, code_s)] += 1
os.makedirs(OUT + "/patch/license_label", exist_ok=True); os.makedirs(OUT + "/patch/license_hold", exist_ok=True)
pq.write_table(pa.table({k: [r[i] for r in lab] for i, k in enumerate(["item_id", "license_code", "license_id", "basis", "held"])}), OUT + "/patch/license_label/license_label.parquet", compression="zstd")
pq.write_table(pa.table({k: [r[i] for r in hold2] for i, k in enumerate(["item_id", "l1_record_id", "l1_part", "l1_row", "split", "recorded_license"])}), OUT + "/patch/license_hold/license_hold_r2.parquet", compression="zstd")
dist = collections.Counter(r[1] for r in lab)
res = dict(items=len(rows), basis=dict(basis_ct), items_by_license_code=dict(dist.most_common()), newly_held_continuation_items=len(hold2), newly_held_records=len({r[1] for r in hold2}),
           newly_held_by_code=dict(collections.Counter(r[5] for r in hold2)), unresolved_not_held=[dict(basis=k[0], code=k[1], items=v) for k, v in unresolved.items()], member_conflicts=conflict,
           held_total_items=sum(1 for r in lab if r[4]), rule="NC/SA/ND token in license_code -> HOLD; continuation fragments (empty pmcid) inherit the single code of other items of the same source member")
json.dump(res, open(OUT + "/checks_license_r2.json", "w"), indent=1); print(json.dumps(res, indent=1))

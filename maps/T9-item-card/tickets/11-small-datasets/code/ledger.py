"""T9-11 stage G: coverage ledger over ALL records of the six groups (denominator = sum of catalog `records`; pcqm4mv2 from the v3 catalog), run-length by (l1_key, ordinal).
lbdd csv + MoleculeNet rows: per-record status from resolve/rec_status.parquet. Other sources: whole-source runs with the reason below.
Writes OUT/coverage/coverage-v1.parquet and OUT/checks/ledger.json (difference per group must be 0)."""
import collections, json, os, sys
import pyarrow as pa, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

MAP = {"own": ("referenced", "", "small-mol-v1 item"), "own_facet": ("referenced", "", "small-mol-v1 item (additional source record)"),
       "alias_pubchem": ("excluded", "alias_of_canonical", "alias_pubchem_item"), "alias_zinc": ("excluded", "alias_of_canonical", "alias_zinc_item"),
       "protected_hold": ("excluded", "core_withheld", "isolation_hold"), "ref_dist_hold": ("excluded", "protected_record", "reference_distribution_of_protected_qm9_tasks"),
       "no_inchikey": ("excluded", "missing_core", "rdkit_no_inchikey"),
       "own_qm9": ("referenced", "", "small-mol-v1 patch segment small-mol-qm9 (flagged in patch/qm9_reference_candidates)"),
       "own_facet_qm9": ("referenced", "", "small-mol-v1 patch segment small-mol-qm9 (additional source record; flagged in patch/qm9_reference_candidates)")}
st = pq.read_table(C.OUT + "/resolve/rec_status.parquet", columns=["group", "record_id", "ordinal", "status"]).to_pylist()
REV = int(os.environ.get("T911_LEDGER_REV", 1))
if REV == 2:
    r2 = {r["record_id"]: r["status"] for r in pq.read_table(C.OUT + "/patch/qm9_reference_candidates/status_r2.parquet").to_pylist()}
    nrep = 0
    for r in st:
        if r["record_id"] in r2: r["status"] = r2[r["record_id"]]; nrep += 1
    assert nrep == len(r2) and not any(r["status"] == "ref_dist_hold" for r in st)
per = collections.defaultdict(list)
for r in st:
    per[r["record_id"].split(":")[0]].append((int(r["ordinal"]), r["status"]))
rows = []; led = {}
DS = {"lbdd": "lbdd", "source-42887feb0c12": "source-42887feb0c12", "jglaser-binding-affinity": "jglaser-binding-affinity", "open-alphaseq": "open-alphaseq", "protein-epistasis": "protein-epistasis"}
def whole(ds, key, n, disp, reason, detail):
    rows.append(dict(l1_dataset=ds, l1_key=key, ord_lo=0, ord_hi=n - 1, disposition=disp, reason=reason, detail=detail, n_records=n))
for ds in DS:
    cat = C.catalog(ds); tot = sum(int(r["records"]) for r in cat); cnt = collections.Counter()
    for r in cat:
        k, n, u = r["key"], int(r["records"]), r["source_uri"]; b = os.path.basename(u)
        if k in per:
            L = sorted(per[k]); assert len(L) == n and L[0][0] == 0 and L[-1][0] == n - 1, (ds, b, len(L), n)
            i = 0
            while i < len(L):
                j = i
                while j + 1 < len(L) and L[j + 1][1] == L[i][1] and L[j + 1][0] == L[j][0] + 1: j += 1
                d, rs, dt = MAP[L[i][1]]
                rows.append(dict(l1_dataset=ds, l1_key=k, ord_lo=L[i][0], ord_hi=L[j][0], disposition=d, reason=rs, detail=dt, n_records=j - i + 1)); cnt[(d, rs, dt)] += j - i + 1; i = j + 1
            continue
        if ds == "lbdd":
            d = ("excluded", "out_of_recipe", "lfs_pointer_not_data") if b.endswith("lfs-pointer") else ("excluded", "out_of_recipe", "3d_molblock_with_charges_no_3d_line_format")
        elif ds == "jglaser-binding-affinity":
            d = ("excluded", "alias_of_canonical", "identical_copy_of_snapshot_copy_A") if "wzc-missing-hf-raw" not in u else ("excluded", "out_of_recipe", "protein_ligand_pair_relation_no_target_pack_facet")
        elif ds == "open-alphaseq":
            d = ("excluded", "alias_of_canonical", "identical_copy_of_snapshot_copy_A") if "wzc-missing-hf-raw" not in u else ("excluded", "out_of_recipe", "yeast_display_pair_relation_no_accession")
        elif ds == "protein-epistasis":
            d = ("excluded", "out_of_recipe", "mutation_stability_relation_no_target_pack_facet") if n > 1 else ("excluded", "out_of_recipe", "repository_file_log_or_notes_single_record")
        else:
            raise SystemExit("unexpected uncovered source %s %s" % (ds, b))
        whole(ds, k, n, *d); cnt[d] += n
    led[ds] = dict(denominator=tot, covered=sum(cnt.values()), difference=tot - sum(cnt.values()), referenced=sum(v for k, v in cnt.items() if k[0] == "referenced"), by=[dict(disposition=k[0], reason=k[1], detail=k[2], records=v) for k, v in sorted(cnt.items())])
# pcqm4mv2 from the v3 catalog
u = pq.read_table("/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet", columns=["dataset", "unit_id", "records"]).to_pylist()
pu = [x for x in u if x["dataset"] == "pcqm4mv2"]; n = sum(int(x["records"]) for x in pu)
for x in pu: whole("pcqm4mv2", x["unit_id"], int(x["records"]), "excluded", "out_of_recipe", "3d_conformer_sdf_no_3d_line_format")
led["pcqm4mv2"] = dict(denominator=n, covered=n, difference=0, referenced=0, by=[dict(disposition="excluded", reason="out_of_recipe", detail="3d_conformer_sdf_no_3d_line_format", records=n)], basis="v3 catalog units.parquet records, units %d" % len(pu))
tot = sum(v["denominator"] for v in led.values()); led["_total"] = dict(denominator=tot, covered=sum(v["covered"] for k, v in led.items() if k != "_total"), referenced=sum(v["referenced"] for k, v in led.items() if k != "_total"))
led["_total"]["difference"] = tot - led["_total"]["covered"]
C.write_atomic(pa.Table.from_pylist(rows), C.OUT + f"/coverage/coverage-v{REV}.parquet"); C.write_json(led, C.OUT + ("/checks/ledger.json" if REV == 1 else "/checks/ledger-r2.json"))
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "by"} for k, v in led.items()}, indent=1))

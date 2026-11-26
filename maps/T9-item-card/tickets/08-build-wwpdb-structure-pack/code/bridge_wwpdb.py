#!/usr/bin/env python3
"""T9-08 bridge reinforcement -> NEW additive dir (old bridge files and prot-pack tables are only read).
tables: entry-to-uniprot (struct_ref UNP accession, explicit identifier; joined to prot-pack B:uniprot items), entry-to-pmid, entry-ligand-ccd,
entry-referenced-by (existing 20261108-expansion structure bridges: entry-level references to wwPDB entries, counted; not rendered: those sources have no licence row).
usage: bridge_wwpdb.py BUILD_DIR BRIDGE_OUT_DIR PROCS"""
import glob, json, multiprocessing as mp, os, sys, time, collections
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
b, out, procs = sys.argv[1], sys.argv[2], int(sys.argv[3])
PP = "/nas/nas3/users/wzc/datasets/training-items-v1/prot-pack-s20261111"
BR = "/nas/nas6/users/wzc/datasets/_l2_bridges/20261108-expansion/structure"
t0 = time.time()
fac = pa.concat_tables([pq.read_table(f, columns=["item_id", "facet_kind", "facet_key", "uniprot_acc", "pmid", "comp_id", "state"]) for f in sorted(glob.glob(b + "/facets/B/struct-pack-v1/*.parquet"))])
def sel(kind): return fac.filter(pc.equal(fac["facet_kind"], kind))
accs = sorted(set(x for x in sel("uniprot")["uniprot_acc"].to_pylist() if x))
files = sorted(glob.glob(PP + "/items/B/prot-pack-v1/*.parquet")) + sorted(glob.glob(PP + "/items/B/prot-pack-v2-nosec/*.parquet"))
vs = pa.array(["B:uniprot:" + a for a in accs])
def scan(f):
    t = pq.read_table(f, columns=["item_id"])
    return t.filter(pc.is_in(t["item_id"], value_set=vs))["item_id"].to_pylist()
with mp.get_context("fork").Pool(procs) as pool:
    found = set(x for r in pool.imap_unordered(scan, files, chunksize=8) for x in r)
print("prot-pack files", len(files), "accessions", len(accs), "found", len(found), "%.0fs" % (time.time() - t0), flush=True)
def w(table, name):
    d = "%s/%s" % (out, name); os.makedirs(d, exist_ok=True)
    pq.write_table(table, d + "/part-0.parquet.tmp", compression="zstd"); os.replace(d + "/part-0.parquet.tmp", d + "/part-0.parquet")
u = sel("uniprot").to_pydict()
rows = []
for iid, key, acc in zip(u["item_id"], u["facet_key"], u["uniprot_acc"]):
    pid = "B:uniprot:" + acc
    rows.append(dict(wwpdb_item_id=iid, pdb_id=iid.split(":")[2], struct_ref_id=key, uniprot_acc=acc, protein_item_id=pid if pid in found else None,
                     status="PRIMARY_ACCESSION_ITEM" if pid in found else "ACCESSION_NOT_IN_BUILT_ITEMS", source="wwpdb-mmcif struct_ref (db_name UNP, explicit)"))
w(pa.Table.from_pylist(rows), "entry-to-uniprot")
p = sel("literature").to_pydict()
w(pa.Table.from_pylist([dict(wwpdb_item_id=i, pdb_id=i.split(":")[2], citation_id=k, pmid=m) for i, k, m in zip(p["item_id"], p["facet_key"], p["pmid"])]), "entry-to-pmid")
l = sel("ligand").to_pydict()
w(pa.Table.from_pylist([dict(wwpdb_item_id=i, pdb_id=i.split(":")[2], entity_id=k, ccd_comp_id=c) for i, k, c in zip(l["item_id"], l["facet_key"], l["comp_id"])]), "entry-ligand-ccd")
have = set(i.split(":")[2] for i in set(fac["item_id"].to_pylist()))
rb = []
for name in ("chem_plinder-explicit-pdb-ccd", "prot_biolip3-source-objects", "prot_pdbbind-explicit-pdb-ccd", "prot_ppiref-source-objects", "gap_crossdocked_ppiref-source-objects"):
    t = pq.read_table("%s/%s.parquet" % (BR, name), columns=["source_rule", "tier", "target_entity_id"])
    c = collections.Counter()
    for tier, tg in zip(t["tier"].to_pylist(), t["target_entity_id"].to_pylist()):
        if tg.startswith("pdb_entry:") or (tg.startswith("pdb:") ):
            c[(tg.split(":", 1)[1].upper(), tier)] += 1
    for (pid, tier), n in sorted(c.items()):
        rb.append(dict(pdb_id=pid, source_file=name, tier=tier, n_rows=n, wwpdb_item_exists=pid in have))
w(pa.Table.from_pylist(rb), "entry-referenced-by")
man = dict(created_by="T9-08 code/bridge_wwpdb.py", build=b, prot_pack=PP, tables={}, notes="additive; old bridge dirs and prot-pack tables only read")
for n in ("entry-to-uniprot", "entry-to-pmid", "entry-ligand-ccd", "entry-referenced-by"):
    man["tables"][n] = pq.ParquetFile("%s/%s/part-0.parquet" % (out, n)).metadata.num_rows
st = collections.Counter(r["status"] for r in rows)
man["entry_to_uniprot_status"] = dict(st); man["distinct_accessions"] = len(accs); man["distinct_accessions_with_protein_item"] = len(found)
rbc = collections.Counter((r["source_file"], r["tier"], r["wwpdb_item_exists"]) for r in rb)
man["entry_referenced_by"] = {"%s|%s|exists=%s" % k: v for k, v in sorted(rbc.items())}
man["distinct_entries_referenced_by_source"] = {n: len(set(r["pdb_id"] for r in rb if r["source_file"] == n)) for n in sorted(set(r["source_file"] for r in rb))}
json.dump(man, open(out + "/manifest.json", "w"), indent=1); print(json.dumps(man, indent=1))

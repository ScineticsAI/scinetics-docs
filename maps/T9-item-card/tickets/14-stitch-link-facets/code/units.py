"""Read pubchem-2d-sdf L1 v3 units (read-only): record_id + properties (text family) per unit_row."""
import glob, os
import pyarrow.parquet as pq

CATALOG = "/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet"
TAGS = ["PUBCHEM_COMPOUND_CID", "PUBCHEM_SMILES", "PUBCHEM_IUPAC_INCHIKEY", "PUBCHEM_MOLECULAR_FORMULA",
        "PUBCHEM_MOLECULAR_WEIGHT", "PUBCHEM_IUPAC_NAME", "PUBCHEM_IUPAC_SYSTEMATIC_NAME",
        "PUBCHEM_IUPAC_OPENEYE_NAME", "PUBCHEM_IUPAC_CAS_NAME", "PUBCHEM_IUPAC_TRADITIONAL_NAME",
        "PUBCHEM_XLOGP3_AA", "PUBCHEM_XLOGP3", "PUBCHEM_CACTVS_TPSA", "PUBCHEM_HEAVY_ATOM_COUNT",
        "PUBCHEM_CACTVS_HBOND_DONOR", "PUBCHEM_CACTVS_HBOND_ACCEPTOR", "PUBCHEM_CACTVS_ROTATABLE_BOND",
        "PUBCHEM_TOTAL_CHARGE"]
TAGSET = frozenset(TAGS)


def list_units(dataset="pubchem-2d-sdf"):
    t = pq.read_table(CATALOG, columns=["unit_id", "dataset", "v3_unit", "records", "bytes"])
    rows = [(u, v, n, b) for u, d, v, n, b in zip(*[t[c].to_pylist() for c in ("unit_id", "dataset", "v3_unit", "records", "bytes")]) if d == dataset]
    return sorted(rows)


def part_files(unit, fam):
    return sorted(glob.glob(os.path.join(unit, fam, "part-*.parquet")))


def iter_unit(unit, max_rg=None):
    """yield (unit_row, record_id, props dict) in unit_row order."""
    idx = pq.read_table(os.path.join(unit, "index.parquet"), columns=["record_id", "unit_row"])
    rid = [None] * idx.num_rows
    for r, u in zip(idx["record_id"].to_pylist(), idx["unit_row"].to_pylist()):
        rid[u] = r
    n_rg = 0
    for fp in part_files(unit, "text"):
        pf = pq.ParquetFile(fp)
        for g in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(g, columns=["unit_row", "properties"])
            for ur, props in zip(t["unit_row"].to_pylist(), t["properties"].to_pylist()):
                d = {}
                for p in props:
                    if p["tag"] in TAGSET:
                        d[p["tag"]] = p["value"]
                yield ur, rid[ur], d
            n_rg += 1
            if max_rg and n_rg >= max_rg:
                return

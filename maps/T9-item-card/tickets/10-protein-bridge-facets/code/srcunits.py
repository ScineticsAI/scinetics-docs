#!/usr/bin/env python3
"""T9-10: list every L1 unit of the seven source groups with its rule. Output OUT/src_units.parquet (src_id = row index).
rule = what the recipe does with the unit's records; rules starting with 'out:' are exclusions with a stated reason."""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pyarrow as pa, pyarrow.parquet as pq
import common as C

GROUPS = [("source-545bc49813eb", "GO/GOA"), ("source-1b5a15586ce7", "InterPro"), ("source-0975d15c28a0", "Pfam"), ("source-1fd0ec1af2eb", "IntAct"),
          ("source-10e11a844d41", "BioGRID"), ("source-d5915ab673d7", "Reactome"), ("biolip3", "BioLiP3")]


def rule_of(ds, uri):
    u = uri.split("/")[-1] if "!" not in uri else uri.split("!/")[-1]
    if ds == "source-545bc49813eb":
        if u.endswith(".gaf.gz"): return "gaf"
        if u.endswith("go.obo"): return "lookup_go_obo"
        if u.endswith("go.owl"): return "out:go_owl_xml_copy_of_obo_not_compared"
        if u.endswith(".gpi.gz"): return "out:gpi_identity_table_bridge_input_only"
        if u.endswith(".gpa.gz"): return "out:gpa_alt_layout_of_gaf_not_compared"
    if ds == "source-1b5a15586ce7":
        if "protein2ipr" in u: return "p2ipr"
        if u.endswith("interpro.xml.gz"): return "out:interpro_entry_definitions_not_in_recipe"
    if ds == "source-0975d15c28a0":
        if "regions" in u: return "pfam_regions"
        if "clans" in u: return "lookup_pfam_clans"
        return "out:pfam_other_file_not_in_recipe"
    if ds == "source-1fd0ec1af2eb":
        if u == "intact.txt": return "intact"
        if "negative" in u: return "out:negative_interaction_not_rendered"
        return "out:micluster_cluster_level_rows_not_compared_with_intact_txt"
    if ds == "source-10e11a844d41": return "biogrid"
    if ds == "source-d5915ab673d7":
        if "sbml" in uri: return "react_sbml"
        return "out:reactome_fragment_without_in_record_protein_to_pathway_relation"
    if ds == "biolip3": return "out:biolip3_structure_file_unit_structure_pack"
    raise ValueError(uri)


def main():
    rows = []
    for ds, label in GROUPS:
        if ds == "biolip3":
            u = pq.read_table(C.UNITS, columns=["dataset", "stream", "v3_unit", "records", "unit_id"], filters=[("dataset", "=", "biolip3")]).to_pylist()
            for r in sorted(u, key=lambda r: (r["stream"], r["v3_unit"])):
                rule = "biolip" if r["stream"] == "s3-biolip3" else rule_of(ds, "")
                rows.append(dict(dataset=ds, group=label, key=os.path.basename(r["v3_unit"]), uri=r["stream"], records=int(r["records"]), output=r["v3_unit"], rule=rule, layout="v3"))
        else:
            for r in sorted(pq.read_table(C.V2CAT + "/%s.parquet" % ds).to_pylist(), key=lambda r: (r["source_uri"], r["key"])):
                rows.append(dict(dataset=ds, group=label, key=r["key"], uri=r["source_uri"], records=int(r["records"]), output=r["output"], rule=rule_of(ds, r["source_uri"]), layout="v2"))
    for i, r in enumerate(rows):
        r["src_id"] = i
    t = pa.Table.from_pylist(rows)
    C.atomic_write(t, C.OUT + "/src_units.parquet")
    import collections
    tot = collections.Counter(); byrule = collections.Counter()
    for r in rows:
        tot[r["group"]] += r["records"]; byrule[(r["group"], r["rule"])] += r["records"]
    print(len(rows), "units", sum(tot.values()), "records")
    for k, v in tot.items(): print(k, v)
    for k, v in sorted(byrule.items()): print(k, v)


if __name__ == "__main__":
    main()

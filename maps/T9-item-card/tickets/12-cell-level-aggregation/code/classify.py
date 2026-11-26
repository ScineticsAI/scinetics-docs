"""T9-12 shared: classify a nas4 catalog row of expression-atlas-human / change-seq-prjna625995 into (experiment, kind, variant)."""
import re
EA = "expression-atlas-human/"
CS = "change-seq-prjna625995/"

def classify(uri):
    """-> dict(group, exp, kind, variant). kinds: mtx, mtx_rows, mtx_cols, cellmeta, sdrf, idf, marker, markergenes, clusters, h5ad, software,
    analytics, bulkexpr, methods, config, fastq, geo_tar, other"""
    if CS in uri:
        rest = uri.split(CS)[1]
        if rest.startswith("ena-fastq/"):
            run, f = rest.split("/")[1:3]
            m = re.match(r"^(SRR\d+)(?:_(\d))?\.fastq", f)
            return dict(group="change-seq", exp=run, kind="fastq", variant=(m.group(2) or "0") if m else "?")
        return dict(group="change-seq", exp=rest.split("/")[-1], kind="geo_tar", variant="")
    mode, exp = uri.split(EA)[1].split("/")[:2]
    f = uri.split("/")[-1]
    s = f.replace(exp, "E", 1)
    s = re.sub(r"^E_A-[A-Z]+-\d+", "E_A", s) if s.startswith("E_A-") is False else s
    g = "single_cell" if mode == "single_cell" else "bulk"
    d = dict(group="expr-atlas-" + g, exp=exp, kind="other", variant=f[len(exp):])
    if not f.startswith(exp):      # a file named for another accession lying in this directory: never merged into this experiment
        d.update(kind="foreign", variant=f)
        return d
    rest = f[len(exp):]
    if g == "single_cell":
        m = re.match(r"^\.(aggregated_counts|aggregated_filtered_counts|aggregated_filtered_normalised_counts|expression_tpm)\.(decorated\.)?(mtx\.gz|mtx_rows\.gz|mtx_cols\.gz|mtx_rows|mtx_cols)$", rest)
        if m:
            k = {"mtx.gz": "mtx", "mtx_rows.gz": "mtx_rows", "mtx_rows": "mtx_rows", "mtx_cols.gz": "mtx_cols", "mtx_cols": "mtx_cols"}[m.group(3)]
            d.update(kind=k, variant=m.group(1) + (".decorated" if m.group(2) else ""))
        elif rest == ".cell_metadata.tsv": d.update(kind="cellmeta", variant="")
        elif rest == ".condensed-sdrf.tsv": d.update(kind="sdrf", variant="condensed")
        elif rest == ".sdrf.txt": d.update(kind="sdrf", variant="full")
        elif rest == ".idf.txt": d.update(kind="idf", variant="")
        elif rest.startswith(".marker_stats_"): d.update(kind="marker", variant=rest[len(".marker_stats_"):-4])
        elif rest.startswith(".marker_genes_"): d.update(kind="markergenes", variant=rest[len(".marker_genes_"):-4])
        elif rest == ".clusters.tsv": d.update(kind="clusters", variant="")
        elif rest == ".project.h5ad": d.update(kind="h5ad", variant="")
        elif rest == ".software.tsv": d.update(kind="software", variant="")
        return d
    # bulk
    m = re.match(r"^_(A-[A-Z0-9]+-\d+)-analytics\.tsv(.*)$", rest)
    if m: d.update(kind="analytics", variant=m.group(1) + "|" + m.group(2)); return d
    m = re.match(r"^-analytics\.tsv(.*)$", rest)
    if m: d.update(kind="analytics", variant="|" + m.group(1)); return d
    m = re.match(r"^-(raw-counts|tpms|fpkms|transcripts-tpms|transcripts-raw-counts)\.tsv(.*)$", rest)
    if m: d.update(kind="bulkexpr", variant=m.group(1) + "|" + m.group(2)); return d
    if rest == ".condensed-sdrf.tsv": d.update(kind="sdrf", variant="condensed")
    elif rest == ".sdrf.txt": d.update(kind="sdrf", variant="full")
    elif rest.startswith(".idf.txt"): d.update(kind="idf", variant=rest[8:])
    elif rest.startswith("-analysis-methods"): d.update(kind="methods", variant="")
    elif rest.startswith("-configuration.xml") or rest.startswith("-factors.xml"): d.update(kind="config", variant=rest)
    return d

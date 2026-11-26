#!/usr/bin/env python3
"""T9-22 independent replay. Re-derives sampled item bodies and sections from the RAW records (obo stanza text, interpro entry XML, Stockholm seed text, hmm.dat text, PubChem source JSON)
with a second implementation of the page rules (no import of render22/lib22/build22), then compares with the stored body hash and the stored body.
usage: replay22.py MAIN PC SEED N OUTJSON   (sample = the N items per source with the smallest sha256(seed|item_id); all InterPro abstracts are also compared in full)"""
import collections, glob, hashlib, json, re, sys, xml.etree.ElementTree as ET
import duckdb, pyarrow.parquet as pq
MAIN, PC, SEED, N, OUTJ = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
L1 = "/nas/nas2/users/wzc/datasets"
U = dict(interpro=L1 + "/source-1b5a15586ce7/l1/20261103-xml-go-v2/input-37b8f4aea38493f5b335", go=L1 + "/source-545bc49813eb/l1/20261103-xml-go/input-bb4e079e2c9ea9126293",
         seed=L1 + "/source-0975d15c28a0/l1/20261102-pfam/input-27cf7245e0ac287a1250", hmmdat=L1 + "/source-0975d15c28a0/l1/20261102-pfam/input-59ef243b62bc243e829b",
         txt=L1 + "/source-0975d15c28a0/l1/20261102-pfam-slim-v1/input-b67449cb2a8235fe8404", clans=L1 + "/source-0975d15c28a0/l1/20261101-slim-v1/input-c4ed50441e353b7f")
con = duckdb.connect()
sha = lambda s: hashlib.sha256(s.encode()).hexdigest()
W = lambda s: re.sub(r"\s+", " ", s or "").strip()


def sel(item, kind, rows, cap):                     # rows: (key, ev, payload) -> kept sorted by key bytes
    rows = sorted(set(rows), key=lambda r: (r[1], sha("%d|%s|%s|%s" % (SEED, item, kind, r[0]))))[:cap]
    return sorted(rows, key=lambda r: r[0].encode())


def raws(unit, ords):
    q = "SELECT ordinal, raw_record, payload FROM read_parquet('%s/records/*.parquet') WHERE ordinal IN (%s)" % (unit, ",".join(map(str, sorted(ords))))
    return {r[0]: (r[1], r[2]) for r in con.execute(q).fetchall()}


# ------------------------------------------------------------ GO from the obo stanza text
def go_body(raw):
    t = raw.decode()
    kv = collections.defaultdict(list)
    for ln in t.split("\n")[1:]:
        if ": " in ln: k, v = ln.split(": ", 1); kv[k].append(v)
    gid = kv["id"][0]; item = "B:go:" + gid
    d = kv["def"][0] if kv["def"] else ""
    m = re.match(r'^"(.*)"\s*\[(.*)\]\s*$', d, re.S)
    dtext, drefs = (W(m.group(1).replace('\\"', '"')), W(m.group(2))) if m else (W(d.strip('"')), "")
    obs = bool(kv["is_obsolete"]) and kv["is_obsolete"][0] == "true"
    out = ["Gene Ontology term %s: %s" % (gid, kv["name"][0]), "Namespace: " + kv["namespace"][0].replace("_", " ")]
    if obs: out.append("Status: obsolete")
    if dtext: out.append("Definition: " + dtext)
    if drefs: out.append("Definition references: " + drefs)
    cm = " ".join(W(c) for c in kv["comment"])
    if cm: out.append("Comment: " + cm)
    syn = []
    for s in kv["synonym"]:
        m = re.match(r'^"(.*)"\s+(EXACT|BROAD|NARROW|RELATED)\b', s)
        if m: syn.append((m.group(2) + ":" + m.group(1), 2, (m.group(2).lower(), m.group(1))))
    par = []
    for s in kv["is_a"]:
        a, _, n = s.partition(" ! "); par.append(("is_a:" + a.strip(), 2, "is_a %s (%s)" % (a.strip(), n.strip()) if n else "is_a " + a.strip()))
    for s in kv["relationship"]:
        a, _, n = s.partition(" ! "); par.append(("rel:" + a.strip(), 2, "%s (%s)" % (a.strip(), n.strip()) if n else a.strip()))
    alt = [("alt:" + s, 2, s) for s in kv["alt_id"]]; xr = [("xref:" + s, 2, s.strip()) for s in kv["xref"]]
    rep = [("rep:" + s, 2, s) for s in kv["replaced_by"]]; con_ = [("con:" + s, 2, s) for s in kv["consider"]]
    S = {k: sel(item, k, r, c) for k, r, c in (("synonym", syn, 32), ("parent", par, 16), ("alt", alt, 16), ("xref", xr, 32), ("replaced_by", rep, 8), ("consider", con_, 8))}
    lines = []
    by = collections.defaultdict(list)
    for k, e, (sc, tx) in S["synonym"]: by[sc].append(tx)
    for sc in ("exact", "broad", "narrow", "related"):
        if sc in by: lines.append("Synonyms (%s): %s." % (sc, "; ".join(by[sc])))
    if S["parent"]: lines.append("Parent terms: " + "; ".join(r[2] for r in S["parent"]) + ".")
    if S["alt"]: lines.append("Alternative identifiers: " + ", ".join(r[2] for r in S["alt"]) + ".")
    if S["replaced_by"]: lines.append("Replaced by: " + ", ".join(r[2] for r in S["replaced_by"]) + ".")
    if S["consider"]: lines.append("Consider instead: " + ", ".join(r[2] for r in S["consider"]) + ".")
    if S["xref"]: lines.append("Cross-references: " + "; ".join(r[2] for r in S["xref"]) + ".")
    used = sum(len(x) + 1 for x in out)
    for ln in lines:
        if used + len(ln) + 1 <= 24576: out.append(ln); used += len(ln) + 1
    return item, "\n".join(out) + "\n"


# ------------------------------------------------------------ InterPro from the entry XML
def ip_abstract(raw):
    """regex/state-machine version of the abstract rule (the builder uses ElementTree)."""
    import html
    LT, P = chr(0xE000), chr(0xE002)
    t = raw.decode(); m = re.search(r"<abstract[^>]*>(.*?)</abstract>", t, re.S)
    if not m: return ""
    s = m.group(1)
    s = re.sub(r"<cite\b[^>]*/>", "", s)
    s = re.sub(r'<db_xref\b[^>]*dbkey="([^"]*)"[^>]*/>', r"\1", s)
    s = re.sub(r"\s*<(sup|sub)\s*/>\s*(?=[-,.;:)\]])", LT, s, flags=re.I)        # empty sup/sub before punctuation: tight
    s = re.sub(r"\s*<(sup|sub)\s*/>", LT, s, flags=re.I)
    s = re.sub(r"\s*<(sup|sub)>", LT, s, flags=re.I)
    s = re.sub(r"</(sup|sub)>\s*(?=[-,.;:)\]])", "", s, flags=re.I)
    s = re.sub(r"</(sup|sub)>", " ", s, flags=re.I)
    s = re.sub(r"<li>", P + "- ", s, flags=re.I); s = re.sub(r"</li>", P, s, flags=re.I)
    s = re.sub(r"</?p>", P, s, flags=re.I); s = re.sub(r"</?(ul|ol|pre)>", P, s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    out = []
    for ln in s.split(P):
        ln = re.sub(r"\s+", " ", ln)
        ln = re.sub(r"\s*" + LT + r"\s*", "", ln)
        ln = re.sub(r"\s*\[[\s,;]*\]", "", ln); ln = re.sub(r"\(\s+", "(", ln); ln = re.sub(r"\s+([),.;:])", r"\1", ln)
        ln = W(ln)
        if ln: out.append(ln)
    return html.unescape("\n".join(out))


MEMBER = ("PFAM", "PROSITE", "PROFILE", "SMART", "CDD", "PRINTS", "PANTHER", "PIRSF", "HAMAP", "NCBIFAM", "SSF", "CATHGENE3D", "SFLD", "PROSITEDOC", "MOBIDB", "ANTIFAM", "CATH", "GENE3D")
COUNTDB = ("PDB", "PDBE", "REACTOME", "METACYC", "GP", "IUPHAR", "SWISSPROT", "CAZY", "GENPROP", "INTERPRO")


def ip_body(raw, names, payload):
    root = ET.fromstring(raw); iid = root.get("id"); item = "B:interpro:" + iid
    ab = root.find("abstract")
    xr = [(d.get("db"), d.get("dbkey")) for d in root.iter("db_xref") if ab is None or d not in set(ab.iter("db_xref"))] if False else None
    xr = [(x["database"], x["identifier"]) for x in payload["cross_references"] or []]            # cross-checked against the XML below
    xml_x = [(d.get("db"), d.get("dbkey")) for d in root.iter("db_xref")]
    rel = [r["identifier"] for r in payload["relationships"] or []]
    xml_rel = [r.get("ipr_ref") for r in root.iter("rel_ref")]
    a = ip_abstract(raw)
    out = ["InterPro entry %s: %s" % (iid, (root.findtext("name") or ""))]
    typ = root.get("type")
    if typ: out.append("Type: " + typ.replace("_", " "))
    if root.get("short_name"): out.append("Short name: " + root.get("short_name"))
    if root.get("protein_count") is not None: out.append("Proteins matched in UniProtKB: %d" % int(root.get("protein_count")))
    if a: out.append("Description: " + a)
    used = sum(len(x) + 1 for x in out)
    mem = [("%s:%s" % (d, k), 2, "%s %s" % (d, k)) for d, k in xr if d in MEMBER]; ec = [("EC:" + k, 2, k) for d, k in xr if d == "EC"]
    pm = [("PMID:" + k, 2, "PMID " + k) for d, k in xr if d == "PUBMED"]
    rl = [("REL:" + r, 2, "%s (%s)" % (r, names[r]) if r in names else r) for r in rel]
    S = {k: sel(item, k, r, c) for k, r, c in (("member", mem, 64), ("ec", ec, 16), ("related", rl, 32), ("pmid", pm, 20))}
    lines = []
    if S["member"]: lines.append("Member database signatures: " + "; ".join(r[2] for r in S["member"]) + ".")
    if S["ec"]: lines.append("Enzyme classification (EC): " + "; ".join(r[2] for r in S["ec"]) + ".")
    if S["related"]: lines.append("Related InterPro entries: " + "; ".join(r[2] for r in S["related"]) + ".")
    cl = ", ".join("%s %d" % (d, sum(1 for x, _ in xr if x == d)) for d in COUNTDB if any(x == d for x, _ in xr))
    if cl: lines.append("Cross-reference counts: %s." % cl)
    if S["pmid"]: lines.append("Literature: " + ", ".join(r[2] for r in S["pmid"]) + ".")
    for ln in lines:
        if used + len(ln) + 1 <= 24576: out.append(ln); used += len(ln) + 1
    return item, "\n".join(out) + "\n", (xr == xml_x), (rel == xml_rel)


# ------------------------------------------------------------ Pfam
def gf_lines(raw):
    out = []
    for ln in raw.decode("utf-8", "replace").split("\n"):
        if ln.startswith("# STOCKHOLM"): continue
        if not ln.startswith("#=GF "): break
        t, _, v = ln[5:].partition(" ")
        if t == "SQ": break
        out.append((t, v.strip()))
    return out


def pf_body(acc, txt, seedraw, clan, ml):
    f = txt; nz = lambda x: "" if (x or "").strip() == "NULL" else W(x)
    gf = gf_lines(seedraw); ver = next((v for t, v in gf if t == "AC"), "")
    fid, desc, typ, cm = nz(f["field_2"]), nz(f["field_4"]), nz(f["field_7"]), nz(f["field_8"])
    out = ["Pfam family %s (%s): %s" % (acc, fid, desc)]
    if typ: out.append("Type: " + typ)
    if ver and ver != acc: out.append("Accession with version: " + ver)
    if clan and clan[0]: out.append("Clan: %s (%s)" % (clan[0], clan[1]))
    if ml: out.append("Model length: %d" % ml)
    if cm: out.append("Comment: " + cm)
    item = "B:pfam:" + acc
    refs = []; cur = None
    for t, v in gf:
        if t == "RN": cur = {"m": "", "t": ""}; refs.append(cur)
        elif cur is not None and t == "RM": cur["m"] = v
        elif cur is not None and t == "RT": cur["t"] = (cur["t"] + " " + v).strip()
    rr = [("PMID:" + r["m"], 2, ("PMID %s: %s" % (r["m"], W(r["t"]))) if r["t"] else "PMID " + r["m"]) for r in refs if r["m"]]
    dr = []
    for t, v in gf:
        if t == "DR":
            p = [x.strip() for x in v.split(";") if x.strip()]
            if p: dr.append(("DR:" + " ".join(p), 2, " ".join(p)))
    wk = [("WK:" + v, 2, v) for t, v in gf if t == "WK" and v]; pi = [("PI:" + v, 2, v.rstrip(";")) for t, v in gf if t == "PI" and v]
    S = {k: sel(item, k, r, c) for k, r, c in (("ref", rr, 8), ("dr", dr, 32), ("wiki", wk, 4), ("prev", pi, 8))}
    lines = []
    if S["ref"]: lines.append("References: " + " | ".join(r[2] for r in S["ref"]))
    if S["dr"]: lines.append("Cross-references: " + "; ".join(r[2] for r in S["dr"]) + ".")
    if S["wiki"]: lines.append("Wikipedia: " + "; ".join(r[2] for r in S["wiki"]) + ".")
    if S["prev"]: lines.append("Previous identifiers: " + "; ".join(r[2] for r in S["prev"]) + ".")
    used = sum(len(x) + 1 for x in out)
    for ln in lines:
        if used + len(ln) + 1 <= 24576: out.append(ln); used += len(ln) + 1
    return item, "\n".join(out) + "\n"


def main():
    res = {}
    items = {s: con.execute("SELECT item_id, anchor_value, l1_ordinal, content_sha256 FROM read_parquet('%s/items/B/defn-pack-v1/%s.parquet')" % (MAIN, s)).fetchall() for s in ("go", "interpro", "pfam")}
    bodies = {s: dict(con.execute("SELECT item_id, body FROM read_parquet('%s/bodies/%s.parquet')" % (MAIN, s)).fetchall()) for s in items}
    def pick(rows): return sorted(rows, key=lambda r: sha("%d|replay|%s" % (SEED, r[0])))[:N]
    # GO
    smp = pick(items["go"]); R = raws(U["go"], [r[2] for r in smp]); ok = bad = 0; ex = []
    for iid, av, o, ch in smp:
        item, body = go_body(R[o][0]); good = item == iid and sha(body) == ch and body == bodies["go"][iid]; ok += good; bad += (not good)
        if not good and len(ex) < 3: ex.append((iid, body[:300], bodies["go"][iid][:300]))
    res["go"] = dict(n=len(smp), match=ok, mismatch=bad, examples=ex)
    # InterPro: names, then sample; plus every abstract compared with the builder's stored Description line
    allraw = con.execute("SELECT ordinal, raw_record, payload FROM read_parquet('%s/records/*.parquet')" % U["interpro"]).fetchall()
    names = {p["source_record_id"]: p["name"] for o, r, p in allraw if p["event_type"] == "entry"}
    smp = pick(items["interpro"]); want = {r[2] for r in smp}; byo = {o: (r, p) for o, r, p in allraw if o in want}; ok = bad = xok = rok = 0; ex = []
    for iid, av, o, ch in smp:
        item, body, xe, re_ = ip_body(byo[o][0], names, byo[o][1]); good = item == iid and sha(body) == ch and body == bodies["interpro"][iid]; ok += good; bad += (not good); xok += xe; rok += re_
        if not good and len(ex) < 3: ex.append((iid, body[:300], bodies["interpro"][iid][:300]))
    res["interpro"] = dict(n=len(smp), match=ok, mismatch=bad, xml_db_xref_list_equals_payload=xok, xml_rel_ref_list_equals_payload=rok, examples=ex)
    stored = {}
    for iid, body in bodies["interpro"].items():
        m = re.search(r"^Description: (.*?)(?=\n(?:Member database signatures|Enzyme classification \(EC\)|Related InterPro entries|Cross-reference counts|Literature):|\Z)", body, re.S | re.M)
        stored[iid.split(":")[-1]] = m.group(1).rstrip("\n") if m else ""
    n = d = 0
    for o, r, p in allraw:
        if p["event_type"] != "entry" or p["source_record_id"] not in stored: continue
        n += 1; d += (ip_abstract(r) != stored[p["source_record_id"]])
    res["interpro_all_abstracts"] = dict(compared=n, differ=d)
    # Pfam
    smp = pick(items["pfam"]); accs = {r[1] for r in smp}
    seedrows = con.execute("SELECT raw_record FROM read_parquet('%s/records/*.parquet')" % U["seed"]).fetchall() if False else None
    seeds = {}
    for raw, in con.execute("SELECT raw_record FROM read_parquet('%s/records/*.parquet')" % U["seed"]).fetchall():
        m = re.search(rb"#=GF AC   (PF\d+)", raw)
        if m and m.group(1).decode() in accs: seeds[m.group(1).decode()] = raw
    txt = {p["fields"]["field_1"]: p["fields"] for p, in con.execute("SELECT payload FROM read_parquet('%s/records/*.parquet')" % U["txt"]).fetchall() if p["fields"]["field_1"] in accs}
    mld = {}
    for raw, in con.execute("SELECT raw_record FROM read_parquet('%s/records/*.parquet')" % U["hmmdat"]).fetchall():
        t = raw.decode(); a = re.search(r"#=GF AC   (PF\d+)", t)
        if a and a.group(1) in accs: mld[a.group(1)] = int(re.search(r"#=GF ML   (\d+)", t).group(1))
    clans = {}
    pf0 = sorted(glob.glob(U["clans"] + "/records/*.parquet"))[0]
    first = [x.name for x in pq.ParquetFile(pf0).schema_arrow.field("payload").type]
    if first[0] in accs: clans[first[0]] = (first[1], first[2])
    for p, in con.execute("SELECT payload FROM read_parquet('%s/records/*.parquet')" % U["clans"]).fetchall():
        v = list(p.values())
        if v[0] in accs: clans[v[0]] = (v[1], v[2]) if v[1] else None
    ok = bad = 0; ex = []
    for iid, acc, o, ch in smp:
        item, body = pf_body(acc, txt[acc], seeds[acc], clans.get(acc), mld.get(acc)); good = item == iid and sha(body) == ch and body == bodies["pfam"][iid]; ok += good; bad += (not good)
        if not good and len(ex) < 3: ex.append((iid, body[:300], bodies["pfam"][iid][:300]))
    res["pfam"] = dict(n=len(smp), match=ok, mismatch=bad, examples=ex)
    # PubChem sections: raw JSON of the source record
    seg = pq.read_table(PC + "/seg/pc_annotation/part-0.parquet").to_pylist()
    smp = sorted(seg, key=lambda r: sha("%d|replay|%s" % (SEED, r["item_id"])))[:N]
    rids = {x for r in smp for x in r["record_ids"]}
    recs = {}
    for r in pq.read_table(PC + "/side/pc_records.parquet", columns=["record_id", "source_name", "source_id", "name"]).to_pylist():
        if r["record_id"] in rids: recs[r["record_id"]] = r
    key = lambda rid: rid.split(":v2:")[0]
    unitdirs = {r["key"]: r["output"] for r in pq.read_table("/nas/nas8/users/wzc/datasets/_catalog/l1-20261101/pubchem-description-text.parquet").to_pylist()}
    ok = bad = 0; ex = []
    for r in smp:
        lines = []
        for rid in r["record_ids"]:
            ordn = int(rid.rsplit(":", 1)[1]); raw = con.execute("SELECT raw_record FROM read_parquet('%s/records/*.parquet') WHERE ordinal = %d" % (unitdirs[key(rid)], ordn)).fetchone()[0]
            j = json.loads(raw.decode().strip().rstrip(","))
            tv = [s["String"] for d in j.get("Data", []) for s in d["Value"]["StringWithMarkup"]]
            nm = W(j.get("Name")); txt_ = " ".join(W(t) for t in tv if t.strip())
            if nm and nm.lower() not in txt_.lower(): txt_ = nm + ": " + txt_
            lines.append((j["SourceName"], j["SourceID"], "- %s %s: %s" % (j["SourceName"], j["SourceID"], txt_)))
        lines.sort(key=lambda x: (x[0], x[1]))
        text = "Annotations from PubChem source records (text as given by the source; the source descriptions are in the items B:pubchem_annotation_source:*):\n" + "".join(l[2] + "\n" for l in lines)
        good = sha(text) == r["append_sha256"] and text == r["append_text"]; ok += good; bad += (not good)
        if not good and len(ex) < 3: ex.append((r["item_id"], text[:300], r["append_text"][:300]))
    res["pc_annotation"] = dict(n=len(smp), match=ok, mismatch=bad, examples=ex)
    res["_basis"] = dict(seed=SEED, n_per_source=N, sample_rule="smallest sha256(seed|replay|item_id)")
    json.dump(res, open(OUTJ, "w"), indent=1, default=str); print(json.dumps({k: (v if k.startswith("_") else {a: b for a, b in v.items() if a != "examples"}) for k, v in res.items()}, indent=1))


main()

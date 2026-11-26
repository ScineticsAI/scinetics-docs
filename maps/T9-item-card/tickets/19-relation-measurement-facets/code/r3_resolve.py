"""T9-19 stage R3: per-record resolution of the four groups (statuses before the section caps, the page packing and the text screens, which stage B1 applies).
Inputs: OUT/rec/*, OUT/idx/* (R1), OUT/resolve/seq_flags.parquet (R2), T9-05 side/activity (BindingDB rows already in the compound pack), ZINC key table (read-only).
Outputs: OUT/resolve/{jg,aseq,epi,bdb}_status.parquet (record_id, status, detail, plus the fields stage B1 needs), OUT/resolve/stats.json.
Status precedence is the order of the tests below; every record gets exactly one status."""
import collections, glob, json, os, sys, time
import duckdb, numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t919 as T
t0 = time.time(); ST = {}; R = T.OUT + "/resolve"
con = duckdb.connect(); con.execute("PRAGMA threads=8; PRAGMA memory_limit='36GB'; PRAGMA temp_directory='%s/idx/_tmp'" % T.OUT)

def rd(g, cols=None):
    fs = sorted(glob.glob(f"{T.OUT}/rec/{g}/*.parquet"))
    return pa.concat_tables([pq.read_table(f, columns=cols) for f in fs], promote_options="default")

flags = pq.read_table(R + "/seq_flags.parquet"); PROT = {s: b for s, b in zip(flags["sha"].to_pylist(), flags["in_full"].to_pylist())}
prot_keys = set(pq.read_table(T.OUT + "/idx/protected_keys.parquet")["inchikey"].to_pylist()); ST["protected_molecule_keys"] = len(prot_keys)
H = None
if T.REL:   # released run: only the records the register held in the main build; the register is not applied
    H = {}
    for g in ("jglaser-binding-affinity", "protein-epistasis", "bindingdb"):
        l = pq.read_table(f"{T.MAIN}/ledger/final/{g}.parquet", columns=["record_id", "state"]); H[g] = pa.array([r for r, s in zip(l["record_id"].to_pylist(), l["state"].to_pylist()) if s in T.HOLD_STATES])
    PROT = {}; prot_keys = set(); ST["released_candidates_in"] = {g: len(v) for g, v in H.items()}

# ------------------------------------------------------------------ jglaser
jg = rd("jglaser")
if H: jg = jg.filter(pc.is_in(jg["record_id"], value_set=H["jglaser-binding-affinity"]))
ST["jglaser_rows_read"] = jg.num_rows
src = jg["src"].to_pylist(); ordn = jg["ordinal"].to_pylist(); rh = jg["row_hash"].to_pylist(); ik = jg["inchikey"].to_pylist(); ssha = jg["seq_sha"].to_pylist(); rid = jg["record_id"].to_pylist()
A = {o: h for s, o, h in zip(src, ordn, rh) if s == "A"}
ST["jglaser_rows_A"] = len(A)
keys = sorted({k for k, s in zip(ik, src) if s == "A" and k})
con.register("qk", pa.table({"inchikey": keys}))
kres = con.execute("""SELECT q.inchikey, k.n_cid, k.cid FROM qk q LEFT JOIN read_parquet('%s/idx/cpd_key.parquet') k USING (inchikey)""" % T.OUT).fetch_arrow_table()
KR = {a: (b, c) for a, b, c in zip(kres["inchikey"].to_pylist(), kres["n_cid"].to_pylist(), kres["cid"].to_pylist())}
absent = [k for k in keys if KR[k][0] is None]
# zinc key table lookup for the keys that are not pack items
byb = collections.defaultdict(list)
for k in absent: byb[T.h128(k)[0] >> 58].append(k)
zin = set()
for b, ks in byb.items():
    fs = sorted(glob.glob(f"{T.KB}/b{b:02d}/c*.parquet"))
    if not fs: continue
    t = pa.concat_tables([pq.read_table(f, columns=["h1", "h2"]) for f in fs])
    have = set(zip(t["h1"].to_pylist(), t["h2"].to_pylist()))
    for k in ks:
        if T.h128(k) in have: zin.add(k)
ST["jglaser_distinct_ligand_keys"] = len(keys); ST["jglaser_keys_not_pack"] = len(absent); ST["jglaser_keys_not_pack_in_zinc"] = len(zin)
cids = sorted({KR[k][1] for k in keys if KR[k][0] == 1})
con.register("qc", pa.table({"cid": pa.array(cids, pa.int64())}))
cres = con.execute("""SELECT q.cid, i.item_id, i.split, i.recipe_version, i.held, hex(i.base_sha256) bh FROM qc q JOIN read_parquet('%s/idx/cpd_items.parquet') i USING (cid)""" % T.OUT).fetch_arrow_table()
CI = {c: (it, sp, rv, h, bh) for c, it, sp, rv, h, bh in zip(*(cres[n].to_pylist() for n in ["cid", "item_id", "split", "recipe_version", "held", "bh"]))}
out = []; cnt = collections.Counter(); mism = 0
for i in range(jg.num_rows):
    k = ik[i]
    if src[i] == "B":
        if A.get(ordn[i]) == rh[i]: st, d = "alias_of_canonical", ""
        else: st, d = None, ""; mism += 1
    else: st, d = None, ""
    if st is None:
        if not ssha[i]: st = "no_sequence"
        elif PROT.get(ssha[i]): st = "protected_sequence"
        elif not k: st = "no_ligand_key"
        elif k in prot_keys: st = "protected_molecule"
        else:
            n, c = KR[k]
            if n is None: st = "zinc_only_no_section" if k in zin else "no_pack_item"
            elif n > 1: st = "inchikey_multi_cid"
            elif CI[c][3] and not T.REL: st, d = "isolation_hold_item", str(c)
            else: st, d = "candidate", str(c)
    cnt[st] += 1; out.append((rid[i], st, d))
ST["jglaser_B_rows_not_equal_to_A"] = mism; ST["jglaser_status"] = dict(cnt)
T.write_atomic(pa.table({"record_id": [o[0] for o in out], "status": [o[1] for o in out], "detail": [o[2] for o in out]}), R + "/jg_status.parquet")

# ------------------------------------------------------------------ open-alphaseq
aq = rd("aseq", ["record_id", "ordinal", "src", "mata_desc", "matalpha_desc", "mata_sha", "matalpha_sha", "row_hash"])
ST["aseq_rows_read"] = aq.num_rows
s_ = aq["src"].to_pylist(); o_ = aq["ordinal"].to_pylist(); h_ = aq["row_hash"].to_pylist(); md = aq["mata_desc"].to_pylist(); ms = aq["mata_sha"].to_pylist(); ls_ = aq["matalpha_sha"].to_pylist(); r_ = aq["record_id"].to_pylist()
AQ = {(x.split("|", 1)[1], o): h for x, o, h in zip(s_, o_, h_) if x.startswith("A|")}
out = []; cnt = collections.Counter()
for i in range(aq.num_rows):
    cp, f = s_[i].split("|", 1)
    if cp == "B" and AQ.get((f, o_[i])) == h_[i]: st, d = "alias_of_canonical", ""
    elif PROT.get(ms[i]) or PROT.get(ls_[i]): st, d = "protected_sequence", ""
    elif ms[i]: st, d = "candidate", "seq:" + ms[i][:32]
    elif md[i]: st, d = "candidate", "desc:" + md[i]
    else: st, d = "no_anchor", ""
    cnt[st] += 1; out.append((r_[i], st, d))
ST["aseq_status"] = dict(cnt)
T.write_atomic(pa.table({"record_id": [o[0] for o in out], "status": [o[1] for o in out], "detail": [o[2] for o in out]}), R + "/aseq_status.parquet")

# ------------------------------------------------------------------ protein-epistasis
ep = rd("epi", ["record_id", "kind", "fields_json", "seq_sha_json", "src"])
if H: ep = ep.filter(pc.is_in(ep["record_id"], value_set=H["protein-epistasis"]))
ST["epi_rows_read"] = ep.num_rows
r_ = ep["record_id"].to_pylist(); k_ = ep["kind"].to_pylist(); f_ = ep["fields_json"].to_pylist(); q_ = ep["seq_sha_json"].to_pylist()
out = []; cnt = collections.Counter(); dom_rows = collections.Counter(); dom_prot = collections.Counter()
for i in range(ep.num_rows):
    if k_[i] != "row": st, d = "not_a_table_row", k_[i]
    else:
        fl = json.loads(f_[i]); dk = T.domain_key(fl); sh = json.loads(q_[i]); pr = any(PROT.get(x) for x in sh)
        if dk: dom_rows[dk] += 1; dom_prot[dk] += 1 if pr else 0
        if pr: st, d = "protected_sequence", dk
        elif not dk: st, d = "no_domain_key", ""
        else: st, d = "candidate", dk
    cnt[st] += 1; out.append((r_[i], st, d))
ST["epi_status"] = dict(cnt)
ST["epi_distinct_domains"] = len(dom_rows); ST["epi_domains_with_a_protected_row"] = sum(1 for k, v in dom_prot.items() if v)
ST["epi_candidate_rows_in_domains_with_a_protected_row"] = sum(1 for o in out if o[1] == "candidate" and dom_prot.get(o[2]))
T.write_atomic(pa.table({"record_id": [o[0] for o in out], "status": [o[1] for o in out], "detail": [o[2] for o in out]}), R + "/epi_status.parquet")
cat = T.catalog("protein-epistasis"); miss = [r for r in cat if not os.path.exists(r["output"])]
ST["epi_unreadable_units"] = len(miss); ST["epi_unreadable_records"] = sum(int(r["records"]) for r in miss)
T.write_atomic(pa.table({"key": [r["key"] for r in miss], "source_uri": [r["source_uri"] for r in miss], "records": [int(r["records"]) for r in miss]}), R + "/epi_unreadable_units.parquet")

# ------------------------------------------------------------------ BindingDB
bd = rd("bdb")
if H: bd = bd.filter(pc.is_in(bd["record_id"], value_set=H["bindingdb"]))
ST["bdb_rows_read"] = bd.num_rows
col = lambda n: bd["c:" + n].to_pylist()
rid = bd["record_id"].to_pylist(); bik = col("Ligand InChI Key"); bcid = col("PubChem CID")
meas = {ty: col(ty + " (nM)") for ty in ("Ki", "IC50", "Kd", "EC50")}; kon = col("kon (M-1-s-1)"); koff = col("koff (s-1)")
nch = col("Number of Protein Chains in Target (>1 implies a multichain complex)"); up = col("UniProt (SwissProt) Primary ID of Target Chain 1")
side = pq.read_table(T.CPD + "/side/activity.parquet", columns=["cid", "facet_key", "payload"])
side_rids = set(json.loads(p)["rid"] for p in side["payload"].to_pylist()); side_pairs = set(zip(side["cid"].to_pylist(), side["facet_key"].to_pylist()))
pmid = col("PMID")
ST["side_activity_rows"] = side.num_rows; ST["side_activity_distinct_rids"] = len(side_rids)
need_keys = sorted({bik[i] for i in range(bd.num_rows) if bik[i] and not (bcid[i] and bcid[i].isdigit())})
con.register("bk", pa.table({"inchikey": need_keys}))
kres2 = con.execute("""SELECT q.inchikey, k.n_cid, k.cid FROM bk q LEFT JOIN read_parquet('%s/idx/cpd_key.parquet') k USING (inchikey)""" % T.OUT).fetch_arrow_table()
KR2 = {a: (b, c) for a, b, c in zip(kres2["inchikey"].to_pylist(), kres2["n_cid"].to_pylist(), kres2["cid"].to_pylist())}
want = sorted({int(c) for c in bcid if c and c.isdigit()} | {c for n, c in KR2.values() if n == 1})
con.register("bc", pa.table({"cid": pa.array(want, pa.int64())}))
c2 = con.execute("""SELECT q.cid, i.item_id, i.inchikey, i.split, i.recipe_version, i.held, hex(i.base_sha256) bh FROM bc q JOIN read_parquet('%s/idx/cpd_items.parquet') i USING (cid)""" % T.OUT).fetch_arrow_table()
CB = {c: (it, kk, sp, rv, h, bh) for c, it, kk, sp, rv, h, bh in zip(*(c2[n].to_pylist() for n in ["cid", "item_id", "inchikey", "split", "recipe_version", "held", "bh"]))}
out = []; cnt = collections.Counter()
for i in range(bd.num_rows):
    ms = [(ty, meas[ty][i]) for ty in ("Ki", "IC50", "Kd", "EC50") if meas[ty][i]]
    has_any = bool(ms or kon[i] or koff[i])
    if rid[i] in side_rids: st, d = "already_in_t9_05_activity", ""
    elif not has_any: st, d = "no_measurement", ""
    else:
        k = bik[i]; c = bcid[i]; level = ""; tcid = None
        if c and c.isdigit():
            ci = CB.get(int(c))
            if ci is None: st, d = "cid_absent_in_pack", ""
            elif not k or k == ci[1]: tcid, level = int(c), "full"
            elif k[:14] == (ci[1] or "")[:14]: tcid, level = int(c), "connectivity-only"
            else: st, d = "cid_key_conflict", ""
        elif k:
            n, cc = KR2[k]
            if n is None: st, d = "inchikey_absent_in_pack", ""
            elif n > 1: st, d = "inchikey_multi_cid", ""
            else: tcid, level = int(cc), "full"
        else: st, d = "no_id", ""
        if tcid is not None:
            ci = CB[tcid]
            if k and k in prot_keys: st, d = "protected_molecule", ""
            elif ci[4] and not T.REL: st, d = "isolation_hold_item", str(tcid)
            else:
                # rows whose every T9-05-style measure is already a facet of that compound (same uniprot|type|value|pmid key) add nothing
                if nch[i] == "1" and up[i] and ms and all((tcid, "%s|%s|%s|%s" % (up[i], ty, v, pmid[i])) in side_pairs for ty, v in ms) and not (kon[i] or koff[i]):
                    st, d = "duplicate_of_t9_05_facet", str(tcid)
                else: st, d = "candidate", "%d|%s" % (tcid, level)
    cnt[st] += 1; out.append((rid[i], st, d))
ST["bdb_status"] = dict(cnt)
T.write_atomic(pa.table({"record_id": [o[0] for o in out], "status": [o[1] for o in out], "detail": [o[2] for o in out]}), R + "/bdb_status.parquet")
ST["seconds"] = round(time.time() - t0, 1); T.write_json(ST, R + "/stats.json"); print(json.dumps(ST, indent=1))

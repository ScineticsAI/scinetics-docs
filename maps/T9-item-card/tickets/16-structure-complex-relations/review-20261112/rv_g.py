"""Reviewer's recomposition of ppi_interface under the CURRENT rule (tree files only; zip copies and in-tree duplicates not rendered), checked against seg + ledger for all entries; copy/duplicate claims verified. Counts only."""
import duckdb, pyarrow.parquet as pq, glob, json, re, sys, time, collections, random
O = "/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112"; ST = "/nas/nas6/users/wzc/datasets/training-items-v1/struct-pack-s20261111"
OUT = sys.argv[1]; R = {}; t0 = time.time()
con = duckdb.connect(); con.execute("PRAGMA threads=12; PRAGMA memory_limit='40GB'")
cat = pq.read_table("/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet", columns=["dataset", "v3_unit", "records"]).to_pylist()
us = sorted(r["v3_unit"] for r in cat if r["dataset"] == "ppiref")
files = [f for u in us for f in sorted(glob.glob(u + "/records/part-*.parquet"))]
con.execute("""CREATE TABLE r AS SELECT regexp_replace(filename, '^.*/packed/', '') || '#' || file_row_number ukey, record_id rid, record_kind k, source_uri su, source_record_id sr, pdb_id, n_atoms, chains
   FROM read_parquet(%r, filename=true, file_row_number=true)""" % files)
R["rows"] = con.execute("SELECT count(*), count(DISTINCT ukey), count(DISTINCT rid) FROM r").fetchone()
R["catalog_records"] = sum(r["records"] for r in cat if r["dataset"] == "ppiref")
# own classification of where the file lives
con.execute(r"""CREATE TABLE c AS SELECT ukey, rid, k, su, sr, pdb_id, n_atoms, chains,
  regexp_extract(su, '/ppiref/([^/]*)', 1) seg1, regexp_extract(su, '[^/]*$') fn FROM r""")
R["uri_shapes"] = [(a, b, n) for a, b, n in con.execute(r"""SELECT CASE WHEN su LIKE '%.zip!%' THEN 'inside zip' WHEN regexp_matches(su, '/ppiref/[^/]+/') THEN 'extracted tree' ELSE 'other' END, k, count(*) FROM c GROUP BY 1,2 ORDER BY 1,2""").fetchall()]
R["seg1_values_top"] = con.execute("SELECT seg1, count(*) FROM c GROUP BY 1 ORDER BY 2 DESC LIMIT 12").fetchall()
R["example_zip_uri_shape"] = con.execute(r"SELECT regexp_replace(regexp_replace(su, '[0-9a-f]{2}/[^/]*$', 'XX/F'), '^.*/ppiref/', '') FROM c WHERE su LIKE '%.zip!%' LIMIT 3").fetchall()
R["example_variantless_shape"] = con.execute(r"SELECT regexp_replace(su, '^.*/ppiref/', '') FROM c WHERE NOT regexp_matches(su, '/ppiref/[^/]+/') LIMIT 3").fetchall()
# tree = extracted dir uri; variant = first path element
con.execute(r"""CREATE TABLE t AS SELECT ukey, rid, k, upper(coalesce(nullif(pdb_id,''), regexp_extract(fn, '^[.]?([0-9a-zA-Z]{4})', 1))) pid, seg1 variant,
   CASE WHEN k='structure' THEN regexp_extract(sr, '_([^_]+)_([^_]+)$', 1) ELSE '' END c1, CASE WHEN k='structure' THEN regexp_extract(sr, '_([^_]+)_([^_]+)$', 2) ELSE '' END c2, n_atoms, chains,
   regexp_replace(fn, '^[.]', '') base FROM c WHERE regexp_matches(su, '/ppiref/[^/]+/') AND su NOT LIKE '%.zip!%' AND seg1 NOT LIKE '%.zip%'""")
R["tree_rows"] = con.execute("SELECT count(*) FROM t").fetchone()[0]
R["non_tree_rows"] = R["rows"][0] - R["tree_rows"]
# verify copy claim: of non-tree structure rows, how many have a same-name file in the tree?
con.execute(r"""CREATE TABLE nt AS SELECT regexp_extract(fn, '^[.]?([0-9a-zA-Z]{4})', 1) p4, fn, k FROM c WHERE NOT (regexp_matches(su, '/ppiref/[^/]+/') AND su NOT LIKE '%.zip!%' AND seg1 NOT LIKE '%.zip%')""")
R["non_tree_by_kind"] = con.execute("SELECT k, count(*) FROM nt GROUP BY 1").fetchall()
R["non_tree_with_same_filename_in_tree"] = con.execute("SELECT k, count(*) FROM nt WHERE EXISTS (SELECT 1 FROM t WHERE t.base = regexp_replace(nt.fn, '^[.]', '')) GROUP BY 1").fetchall()
R["non_tree_without_same_filename_in_tree"] = con.execute("SELECT k, count(*) FROM nt WHERE NOT EXISTS (SELECT 1 FROM t WHERE t.base = regexp_replace(nt.fn, '^[.]', '')) GROUP BY 1").fetchall()
# in-tree duplicates by (pid, variant, c1, c2, kind)
R["in_tree_duplicate_extra_rows"] = con.execute("SELECT sum(n-1) FROM (SELECT count(*) n FROM t GROUP BY pid, variant, c1, c2, k)").fetchone()[0]
# do the duplicate rows carry identical content? (n_atoms, chains)
R["in_tree_dup_groups_with_differing_content"] = con.execute("SELECT count(*) FROM (SELECT pid, variant, c1, c2, k FROM t GROUP BY 1,2,3,4,5 HAVING count(*)>1 AND (count(DISTINCT n_atoms)>1 OR count(DISTINCT CAST(chains AS VARCHAR))>1))").fetchone()[0]
# pack
con.execute("CREATE TABLE sit AS SELECT upper(anchor_value) pid, item_id, content_sha256 h, split, 1 prio FROM read_parquet('%s/items/B/struct-pack-v1/*.parquet') UNION ALL SELECT upper(anchor_value), item_id, content_sha256, split, 2 FROM read_parquet('%s/patch/items/B/struct-pack-v2-protected/*.parquet')" % (ST, ST))
con.execute("CREATE TABLE sitb AS SELECT pid, arg_max(item_id, prio) item_id, arg_max(h, prio) h, arg_max(split, prio) split FROM sit GROUP BY pid")
hold = set(x[0] for x in con.execute("SELECT upper(replace(item_id,'B:pdb:','')) FROM read_parquet('%s/patch/hold/isolation_hold.parquet')" % ST).fetchall())
prot = set(x.upper() for x in json.load(open("/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected/pdb_ids.json")))
items = {r[0]: r[1:] for r in con.execute("SELECT pid, item_id, h, split FROM sitb").fetchall()}
# compose
rows = con.execute("SELECT ukey, pid, variant, c1, c2, k, n_atoms, chains FROM t ORDER BY pid, variant, c1, c2, ukey").fetchall()
seen = set(); ent = collections.defaultdict(list); dups = 0
for ukey, pid, var, c1, c2, k, na, ch in rows:
    kk = (pid, var, c1, c2, k)
    if kk in seen: dups += 1; continue          # first by (unit#row) ukey = smallest ukey string
    seen.add(kk)
    if k == "structure":
        line = "- %s: chains %s+%s: %s interface residues, %s atoms" % (var, c1, c2, " + ".join(str(c["n_residues"]) for c in ch) if ch else "?", na)
    else:
        line = "- %s: no protein-protein interface" % var
    ent[pid].append((var, c1, c2, ukey, line, k))
R["compose_dup_dropped"] = dups
head = "PPIRef interface files for this entry (interface residues within the variant's distance cutoff; coordinates not repeated here):\n"; CAP = 64
own = {}
for p, v in ent.items():
    v.sort(key=lambda x: (x[0], x[1], x[2], x[3])); kept = v[:CAP]
    own[p] = (head + "\n".join(x[4] for x in kept) + "\n" + ("(%d more lines omitted)\n" % (len(v) - CAP) if len(v) > CAP else ""), len(v), len(kept))
seg = con.execute("SELECT anchor_value, item_id, append_text, base_sha256, split, n_kept, truncated FROM read_parquet('%s/seg/ppi_interface/*.parquet')" % O).fetchall()
bad = miss = basebad = splitbad = 0
for a, iid, txt, bs, sp, nk, tr in seg:
    o = own.get(a.upper())
    if o is None: miss += 1
    elif o[0] != txt or o[2] != nk or (o[1] > o[2]) != tr: bad += 1
    it = items.get(a.upper())
    if it is None or it[0] != iid or it[1] != bs: basebad += 1
    elif it[2] != sp: splitbad += 1
R["seg"] = dict(rows=len(seg), distinct=len(set(r[0] for r in seg)), text_or_counts_differ=bad, not_in_mine=miss, base_hash_or_item_mismatch=basebad, split_mismatch=splitbad,
                in_hold=sum(1 for r in seg if r[0].upper() in hold), in_protected=sum(1 for r in seg if r[0].upper() in prot))
segset = set(r[0].upper() for r in seg)
exp = [p for p in own if p in items and p not in hold and p not in prot]
R["expected_entries"] = len(exp); R["expected_missing_from_seg"] = len([p for p in exp if p not in segset]); R["seg_unexpected"] = len(segset - set(exp))
R["entries_no_item"] = len([p for p in own if p not in items]); R["entries_held_or_protected(control)"] = len([p for p in own if p in hold or p in prot]); R["held_with_seg(control)"] = len([p for p in own if (p in hold or p in prot) and p in segset])
# my ledger by state on unit#row keys
st = collections.Counter(); led_mine = {}
for p, v in ent.items():
    for i, x in enumerate(v):
        if p not in items: s = 2
        elif p in hold or p in prot: s = 3
        elif i >= CAP: s = 4
        else: s = 1
        led_mine[x[3]] = s; st[s] += 1
R["my_ledger_tree_states"] = dict(st)
con.execute("CREATE TABLE led AS SELECT record_id ukey, state FROM read_parquet('%s/ledger/ppi_interface/*.parquet')" % O)
R["worker_ledger"] = dict(con.execute("SELECT state, count(*) FROM led GROUP BY 1 ORDER BY 1").fetchall()); R["worker_ledger_rows_distinct"] = con.execute("SELECT count(*), count(DISTINCT ukey) FROM led").fetchone()
R["worker_ledger_keys_not_in_L1"] = con.execute("SELECT count(*) FROM led WHERE ukey NOT IN (SELECT ukey FROM r)").fetchone()[0]
R["L1_keys_not_in_worker_ledger"] = con.execute("SELECT count(*) FROM r WHERE ukey NOT IN (SELECT ukey FROM led)").fetchone()[0]
wl = dict(con.execute("SELECT ukey, state FROM led").fetchall())
dif = collections.Counter((led_mine.get(k_), s) for k_, s in ((k_, wl.get(k_)) for k_ in led_mine) if led_mine.get(k_) != s)
exs = collections.defaultdict(list)
for k_, s_ in led_mine.items():
    w_ = wl.get(k_)
    if w_ != s_ and len(exs[(s_, w_)]) < 3: exs[(s_, w_)].append(k_)
ex_info = {}
for kk_, ks in exs.items():
    for k_ in ks:
        r_ = con.execute("SELECT ukey, pid, variant, c1, c2, k, n_atoms FROM t WHERE ukey=?", [k_]).fetchone()
        grp = con.execute("SELECT count(*), min(ukey) FROM t WHERE pid=? AND variant=? AND c1=? AND c2=? AND k=?", [r_[1], r_[2], r_[3], r_[4], r_[5]]).fetchone()
        ex_info.setdefault(str(kk_), []).append([r_[0][-40:], r_[1], r_[2], r_[3], r_[4], r_[5], grp[0], grp[1][-40:], r_[1] in hold, r_[1] in prot, r_[1] in items])
R["disagreement_examples(mine,worker)"] = ex_info
dbg = []
for p_ in ("7QHM",):
    v_ = ent[p_]
    for i_, x_ in enumerate(v_):
        if 58 <= i_ <= 70: dbg.append([i_, x_[0], x_[1], x_[2], x_[3][-30:], x_[5], wl.get(x_[3])])
    dbg.append(["n", len(v_), "".join(str(wl.get(x_[3])) for x_ in v_)])
R["debug_7QHM"] = dbg
segtxt = {r[0].upper(): r[2] for r in seg}
mis = 0; mis_ent = []
for p_ in exp:
    v_ = ent[p_]
    lines_w = [x_[4] for x_ in v_ if wl.get(x_[3]) == 1]
    t_ = head + "\n".join(lines_w) + "\n" + ("(%d more lines omitted)\n" % (len(v_) - len(lines_w)) if len(v_) > len(lines_w) else "")
    if t_ != segtxt[p_]:
        mis += 1
        if len(mis_ent) < 3: mis_ent.append(p_)
R["entries_where_text_from_worker_state1_rows_differs_from_seg_text"] = mis; R["mis_examples"] = mis_ent
# do the state-1 rows number exactly min(64, n) per entry?
bad_n = sum(1 for p_ in exp if sum(1 for x_ in ent[p_] if wl.get(x_[3]) == 1) != min(CAP, len(ent[p_])))
R["entries_where_state1_count_ne_min64_n"] = bad_n
R["dbg_150L"] = dict(rows=[[x_[3][-34:], x_[0], x_[1], x_[2], x_[5], x_[4][-30:], wl.get(x_[3])] for x_ in ent["150L"]][:8], seg=segtxt.get("150L", "")[-300:],
   all_rows_in_t=con.execute("SELECT ukey, variant, c1, c2, k FROM t WHERE pid='150L' ORDER BY variant, c1, c2, ukey").fetchall()[:8])
R["ledger_state_disagreements_tree_rows(mine,worker)"] = [(a, b, n) for (a, b), n in dif.items()]
# rows my composer dropped as in-tree duplicates or non-tree: worker state must be 6
keys_in_ent = set(led_mine)
R["non_ent_rows_state"] = dict(collections.Counter(wl.get(k_) for k_ in (x[0] for x in con.execute("SELECT ukey FROM r").fetchall()) if k_ not in keys_in_ent))
# share: structure records of the L1 group that appear as a rendered line (state 1) vs all structure records
R["structure_rows_total"] = con.execute("SELECT count(*) FROM r WHERE k='structure'").fetchone()[0]
R["structure_rows_state1"] = con.execute("SELECT count(*) FROM r JOIN led USING (ukey) WHERE k='structure' AND state=1").fetchone()[0]
R["marker_rows_total"] = con.execute("SELECT count(*) FROM r WHERE k<>'structure'").fetchone()[0]
R["marker_rows_state1"] = con.execute("SELECT count(*) FROM r JOIN led USING (ukey) WHERE k<>'structure' AND state=1").fetchone()[0]
R["distinct_pdb_ids_in_L1_ppiref"] = con.execute("SELECT count(DISTINCT upper(coalesce(nullif(pdb_id,''), regexp_extract(fn,'^[.]?([0-9a-zA-Z]{4})',1)))) FROM c").fetchone()[0]
R["seconds"] = round(time.time() - t0, 1)
json.dump(R, open(OUT, "w"), indent=1, default=str); print(json.dumps(R, indent=1, default=str))

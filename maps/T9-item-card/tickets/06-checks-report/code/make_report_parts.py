#!/usr/bin/env python3
"""writes ../report-2-replay-determinism.md, ../report-3-isolation-licence.md, ../report-4-counts.md from the result JSONs (missing files are marked 'not regenerated')"""
import json, os, time, glob
CHK = os.environ.get("T906_CHK", "/nas/nas3/users/wzc/datasets/training-items-v1/t9-06-checks-20261111"); H = os.path.dirname(os.path.abspath(__file__)) + "/.."
START = float(open(H + "/run/START_EPOCH").read()) if os.path.exists(H + "/run/START_EPOCH") else 0
F = lambda x: format(x, ",") if isinstance(x, int) else str(x)
def J(n):
    p = "%s/%s.json" % (CHK, n)
    return (json.load(open(p)), os.path.getmtime(p)) if os.path.exists(p) else (None, 0)
def when(n):
    d, t = J(n); return "missing" if d is None else (time.strftime("regenerated %m-%dT%H:%MZ", time.gmtime(t)) if t > START else time.strftime("OLDER, not regenerated (%m-%dT%H:%MZ)", time.gmtime(t)))
NAMES = {"A": "1 A text", "protein": "2 protein", "compound": "3 compound", "gene_rna": "4 gene/RNA", "struct": "5 wwPDB", "zinc": "6a ZINC20", "pmc_oa": "6b pmc-oa", "small": "7 small mol", "protv3": "8 protein bridge v3", "cellagg": "9 cell aggregates"}
cov, _ = J("coverage"); LS = [l for l in NAMES if l in cov["lines"]]
# ---------------------------------------------------------------- part 2
L = ["# T9-06 part 2: rendering replay (check 2) and same-seed determinism (check 3)", "",
     "Replay rule (PASS: 0 mismatches, n at or above the floor): each item is re-rendered twice from L1 through `ops/l1_v3/reader.py` and compared on sha256 and n_bytes (B lines also on the kept/total facet counts). Recipe/facet code is the builders' own in every replay (only the read path and the sample are new). QUOTED = taken from the builder's Answer, not re-run.", "",
     "| line | seed | n replayed | mismatches | verdict | how | file state |", "|---|---:|---:|---:|---|---|---|"]
for l in LS:
    d, t = J("replay-" + l)
    if d is None: L.append("| %s | - | - | - | missing | | |" % NAMES[l]); continue
    how = d.get("how") or ("T9-06 replay over the line's item tables via reader.py (twice)")
    L.append("| %s | %s | %s | %s | %s | %s | %s |" % (NAMES[l], d.get("seed", "-"), F(d["items_replayed"]), d["mismatches"], d["verdict"], how[:150], when("replay-" + l)))
L += ["", "Timing: replay jobs ran after the T2-15 `docblock.py` change (2026-11-11 20:59Z); rates are post-change and not comparable with earlier tickets.",
      "ZINC20 (6a): the replay is the builder's OWN `zinc_check.replay` (via `code/zinc_replay_wrapper.py`), not independently re-run; a reviewer's own 400-item run did not finish in 35 minutes. Lines 4 and 5 run each builder's own `replay.py` with new seeds; 6b and lines 1 to 3 use T9-06's replay; lines 7, 8 and 9 are QUOTED.", "",
      "## Same-seed determinism (what was compared; gaps stated)"]
rp, _ = J("rebuild-protein"); rc, _ = J("rebuild-compound"); det, tdet = J("determinism")
L += ["- Line 1 A: builder's full second build, 17,216 of 17,216 items+coverage files equal (2026-11-11, QUOTED; not repeated; the A ledger/retag revisions r4, r5 were produced once).",
      "- Line 2 protein: builder rebuilt 2.17M items (2026-11-11); own rebuild this run: %s items in %s random parts, equal except `recipe_code_sha256`/`build_id` (%s). Gap: about 98.5%% of items have no second build." % (F(rp["items"]) if rp else "n/a", rp.get("parts") if rp else "n/a", when("rebuild-protein")),
      "- Line 3 compound: builder rebuilt 12 units (2026-11-11); own rebuild this run: %s items in %s units (%s), shared columns and facets equal. Gap: side tables, recipe-3 patch and relabel built once." % (F(rc["items"]) if rc else "n/a", rc.get("units") if rc else "n/a", when("rebuild-compound")),
      "- Lines 4, 5, 6a, 7, 8, 9: same-seed results QUOTED from the builders' Answers (gene/RNA tables + 25 RNA parts equal; wwPDB fresh rebuild equal in 200 files; ZINC20 43 tranches (6.2% of items) equal; T9-11 main and patch tables equal; T9-10 rebuild check; T9-12 'rebuild' directory); not re-run here. Line 6b: no same-seed check reported.",
      "- Protein different-seed control (T9-04, unit 808a, QUOTED): 71,100 of 1,085,955 hashes differ (6.55%); 35 of a 1,000 sample of the 64,429 non-truncated differences (3.5% of the sample, about 0.2% of the unit if representative) unexplained; never examined further.", ""]
open(H + "/report-2-replay-determinism.md", "w").write("\n".join(L) + "\n")
# ---------------------------------------------------------------- part 3
L = ["# T9-06 part 3: isolation and licence (check 4)", "",
     "Floor weakened by the user: protected content must not be in a train item; indirect homology is only reported. PARTLY_QUOTED = hold counts recomputed from the patch tables, screen results quoted from the builder's Answer.", "",
     "| line | verdict | what was recomputed (counted) | what is quoted | file state |", "|---|---|---|---|---|"]
for l in LS:
    d, t = J("isolation-" + l)
    if d is None: L.append("| %s | missing | | | |" % NAMES[l]); continue
    if l == "A":
        s = d["sample"]; cnt = "fresh 1%% sample: %s chunks, %s exact hits, %s held by the isolation patch, %s not held; isolation_hold items %s" % (F(s["chunks_screened"]), s["exact_hit_chunks"], s["exact_hits_held_by_patch"], s["exact_hits_not_held"], F(sum(d["held_patches"]["isolation_hold"]["items_by_split"].values())))
    elif l == "protein":
        s = d["sample"]; cnt = "%s records in %s parts: %s exact registry matches, all in the seq_withheld patch (%s unpatched)" % (F(s["records_checked"]), s["parts_sampled"], s["exact_matches_in_sample"], s["exact_matches_not_in_patch"])
    elif l == "compound":
        cnt = "%s full-InChIKey matches over the whole anchor index, status %s" % (F(d["full_key_matches"]), d["status_of_matched_items"])
    elif l == "gene_rna":
        s = d["sample"]; cnt = "hold counts equal the T9-07 Answer; fresh 15%% RNA sample: %s exact hits, %s not held" % (s["exact_registry_hits"], s["hits_not_in_hold"])
    elif l == "struct":
        s = d["sample"]; cnt = "hold counts equal the T9-08 Answer; %s final bodies screened: %s exact hits; protected ids in final bodies %s" % (s["final_set_bodies_screened"], s["exact_hits_in_final_bodies"], d["protected_pdb_ids"]["final_bodies_with_protected_id"])
    else:
        cnt = "hold rows recomputed: %s %s" % (F(d.get("hold_items", 0)), d.get("hold_rows_by_split", {}))
    q = d.get("quoted_from_ticket_answer_and_review")
    L.append("| %s | %s | %s | %s | %s |" % (NAMES[l], d["verdict"], cnt, ("QUOTED: " + json.dumps(q)[:260]) if q else "-", when("isolation-" + l)))
L += ["", "## Secrets screen (counts only; the matching text is never read out or stored)",
      "Patterns: private-key headers (`BEGIN ... PRIVATE KEY`), `password`/`passwd`/`secret`/`api_key`/`token` assignments, AKIA-style key ids, Bearer tokens, long base64 runs after such words. Applied to the rendered bodies of the replay samples (each body is re-rendered from L1, so this covers the rule-rendered facets and the A-text spans); ids only, no text. Triggered by the `.env` record in the L1 pubchemqc source (a security item queued to the user; not read, not copied, not touched here).", "",
      "| line | bodies screened (n) | seed | hits by pattern | verdict | state |", "|---|---:|---:|---|---|---|"]
for l in LS:
    d, t = J("replay-" + l); d2, t2 = J("isolation-" + l)
    sc = (d or {}).get("secrets_screen") or (d2 or {}).get("secrets_screen")
    tt = t if (d or {}).get("secrets_screen") else t2
    if not sc:
        L.append("| %s | - | - | not screened: the replay of this line is the builder's own script or quoted, T9-06 does not hold the rendered bodies | n/a | |" % NAMES[l]); continue
    ids = sc.get("hit_item_ids")
    L.append("| %s | %s | %s | %s | %s | %s |" % (NAMES[l], F(sc["n_bodies_screened"]), sc.get("seed"), json.dumps(sc["hits_by_pattern"]) + ((" ids: " + json.dumps(ids)[:300]) if ids else ""), sc["verdict"], time.strftime("%m-%dT%H:%MZ", time.gmtime(tt)) + ("" if tt > START else " OLDER")))
L += ["", "Gaps: no near-duplicate/homology screen; A molecule/nucleotide channels cover marker spans only; the ZINC20 molecule screen is a 0.086% sample; the T9-12 and T9-10 bodies were not re-screened by T9-06 (quoted).", "",
      "## Licence classes (T9-13, user decision 2026-11-12: nothing is held for licence reasons)",
      "Classes: CLEAN_ALLOW (permissive terms found) / INTERNAL_RESEARCH_USER_APPROVED (recorded NC/SA/ND, mixed per record, or no terms found = 'unverified'); licence use internal non-commercial research only; the retag tables are authoritative. Items recounted in this run from the retag tables (`licence-final.json`, %s) with the T9-13 Answer counts beside them:" % when("licence-final"), ""]
lic, _ = J("licence-final")
if lic:
    L += ["| line | CLEAN_ALLOW (recounted) | INTERNAL_RESEARCH_USER_APPROVED (recounted) | basis | T9-13 Answer (QUOTED) |", "|---|---:|---:|---|---|"]
    for l in LS:
        d = lic["lines"].get(l)
        if not d: continue
        qt = d.get("quoted_t913") or {}
        q = "CLEAN %s / RESEARCH %s" % (F((qt.get("CLEAN_ALLOW") or {}).get("items", qt.get("CLEAN_ALLOW"))) if isinstance(qt.get("CLEAN_ALLOW"), dict) else F(qt.get("CLEAN_ALLOW", "-")), F((qt.get("INTERNAL_RESEARCH_USER_APPROVED") or {}).get("items", "-")) if isinstance(qt.get("INTERNAL_RESEARCH_USER_APPROVED"), dict) else "-")
        L.append("| %s | %s | %s | %s | %s |" % (NAMES[l], F(d.get("CLEAN_ALLOW")), F(d.get("INTERNAL_RESEARCH_USER_APPROVED")), d.get("basis", "")[:150], q if l != "A" else "CLEAN 587,587,054 / RESEARCH 85,957,547"))
    A = lic["lines"]["A"]
    L += ["", "A text: two bases. The retag rows (%s items-table rows, %s CLEAN / %s RESEARCH, by dataset in `licence-final.json`) versus the r5 ledger's `item_count` sum (628,357,032: the ledger counts items of the records it references on its own run basis); they are not the same quantity and are not compared." % (F(A["items"]), F(A["CLEAN_ALLOW"]), F(A["INTERNAL_RESEARCH_USER_APPROVED"])),
          "MegaScience (`source-ccf889fe6089`, 1,253,229 items): INTERNAL_RESEARCH_USER_APPROVED by the retag (cc-by-nc-sa-4.0 on the evidence of the dataset card of another copy); it is NOT held (ledger r5 restored the 3,584,175 records formerly `license_hold`).",
          "Old rule in code: some builders still carry the old HOLD-on-NC rule (e.g. `licreg.py` in the compound and gene/RNA builders, the pmc-oa and A `license_hold` patch builders); the decision is applied through the retag tables and ledgers (A r5, gene/RNA r3), nothing was rebuilt. The superseded A patch `patch/license_hold` is not applied (directory `SUPERSEDED_NOT_APPLIED_coverage-final-r5-hold` and the `patch/license_hold` files remain on disk).",
          "Open human decisions about licence classes: PubChem, ZINC, BindingDB, STITCH, BioLiP3 research-only items; MegaScience; the run-qc items; see `report.md`."]
open(H + "/report-3-isolation-licence.md", "w").write("\n".join(L) + "\n")
# ---------------------------------------------------------------- part 4
c, _ = J("counts"); b, _ = J("l1bytes")
L = ["# T9-06 part 4: counts and ratios against L1 (check 5)", "",
     "**The bases overlap across packs: do not sum item counts, bytes or tokens across lines** (the same proteins are in the base pack and in prot-pack v3; ZINC20 and small-molecule rows alias PubChem items; pmc-oa is also in the A ledger; the T9-12 aggregates cite records other lines also touch). Token cells say counted or estimated.", "",
     "Each number is **counted** (all rows of the tables or L1 files read in this run) or **estimated** (sample; n and spread given) or QUOTED. Tokens: Qwen3.5-27B replica `tokenizer.json`, not the L4-bound tokenizer. `counts.json` %s." % when("counts"), ""]
if c:
    a = c["lines"]["A"]; p = c["lines"]["protein"]; q = c["lines"]["compound"]
    L += ["## Lines 1 to 3 (`counts.json`)", "| | 1 A text | 2 protein | 3 compound |", "|---|---:|---:|---:|",
          "| L1 records (ledger = catalog) | 682,016,749 | 150,006,383 | 125,234,916 |",
          "| items (counted) | %s (usable after isolation_hold%s: %s) | %s | %s final (%s build3) |" % (F(a["items"]["value"]), "" if not c.get("a_license_hold_applied_in_usable_items") else " and licence hold", F(a["usable_items"]["value"]), F(p["items"]["value"]), F(q["final_items"]["value"]), F(q["build3_items"]["value"])),
          "| text/body bytes (counted) | %s referenced text (not stored) | %s | %s |" % (F(a["text_bytes_referenced"]["value"]), F(p["text_bytes"]["value"]), F(q["text_bytes_final"]["value"])),
          "| item table bytes | %s | %s | %s |" % (F(a["item_table_bytes"]["value"]), F(p["item_table_bytes"]["value"]), F(q["item_table_bytes"]["value"])),
          "| L1 stored bytes | %s (read units) | %s | %s |" % (F(a["l1_stored_bytes_read_units"]["value"]), F(p["l1_stored_bytes"]["value"]), F(q["l1_stored_bytes"]["value"])),
          "| tokens | estimated %.1f B +- %.1f B (all items) | Swiss-Prot counted, TrEMBL estimated (hash sample): ~ %.2f B estimated total | counted %.2f B (build3 bodies) |" % (a["tokens"]["est_all_items"] / 1e9, a["tokens"]["se_all_items"] / 1e9, p["tokens"]["est_tokens"] / 1e9, q["tokens_build3"]["value"] / 1e9), "",
          "A licence-hold note: with ledger %s the licence hold is not applied in 'usable' (nothing is held for licence reasons); only the %s isolation_hold items are subtracted." % (c.get("a_ledger_revision_used"), F(a["held"]["isolation_hold_items"])), ""]
L += ["## Lines 4 to 9", "| line | items | body bytes | L1 stored bytes | tokens | state |", "|---|---:|---:|---:|---|---|"]
bl = (b or {}).get("lines", {})
for l in LS[3:]:
    d, t = J("counts-" + l)
    if d is None: L.append("| %s | missing | | | | |" % NAMES[l]); continue
    if l == "gene_rna":
        items = "%s (RNA %s, genes %s)" % (F(d["items_with_body"]["total"]), F(d["items_with_body"]["rna"]), F(d["items_with_body"]["gene"])); by = F(d["body_bytes"]["rna"] + d["body_bytes"]["gene"]); tok = "genes %s counted; RNA %.2f B estimated" % (F(d["tokens"]["gene"]["value"]), d["tokens"]["rna"]["value"] / 1e9)
    elif l == "struct":
        items = F(d["items_with_body"]["value"]); by = F(d["body_bytes"]["value"]); tok = "%s counted" % F(d["tokens"]["value"])
    else:
        items = F(d["item_rows"]); by = F(d["body_bytes"]); es = d.get("extra_column_sums") or {}
        tok = {"zinc": "ESTIMATED ~295.6 B (QUOTED: T9-09 sample, not re-measured)", "pmc_oa": "not counted", "small": "not measured", "protv3": "base %s bytes + ext %s bytes; tokens: ESTIMATED +40.3 B (QUOTED from T9-10; base-token column sum %s)" % (F(es.get("base_n_bytes", 0)), F(es.get("ext_n_bytes", 0)), F(es.get("n_tokens_base", 0))), "cellagg": "COUNTED 75,525,251 (QUOTED from T9-12, every body)"}.get(l, "-")
    L.append("| %s | %s | %s | %s | %s | %s |" % (NAMES[l], items, by, F(bl.get(l, {}).get("bytes", "n/a")), tok, when("counts-" + l)))
L += ["", "Line 7 (small molecules): library 398,296 items; **default view 304,039 main-segment items**: the qm9/qm8/qm7 patch items (94,257, 23.7%) stay in the library but are out of the default view until the FCD input-set protocol check (`benchmark/tasks.md` lines 104 to 110) is done (open item for the user/T7: 'qm9 protocol check'). Line 9 run-qc items (506) stay in the library but are out of the default stage-1 NTP mix.", "Line 8 (prot-pack v3): `items/B/prot-pack-v3` is a patch segment: its 124,817,862 items are the same proteins as 124.8M of the 150,006,383 base items; the final protein set is the base minus those ids plus the v3 rows; the base and the v3 numbers are never added. Bodies +40.4% (+86.9 GB, `ext_n_bytes` above), tokens about +40.3 B (estimated by T9-10, QUOTED).",
      "Line 9 (T9-12): 71,974 aggregate items (1,810 `ae_exp`, 69,658 `ae_gene`, 506 `sra_run`); bodies 153,418,693 bytes, 1 : 13,027 of the 1,998,620,604,494 L1 stored bytes cited (QUOTED, T9-12): a summary, not a compression.", "",
      "## Compression: what merges or references and what does not (headline compression only from the first group)",
      "**Merge / reference:** UniRef50 representatives (join to the rep-to-item bridge): %s representative items = %.2f%% of items (%.2f%% fewer), %s bytes = %.2f%% of bytes (counted); about %.1f B tokens = %.2f%% (estimated). The map's 'about 74%%' is the complement of 38,840,027/150,006,383 = 25.9%% (row-count division incl. UniParc-only clusters), not like for like. A-text references: item tables are %.2f%% of the referenced text bytes and %.2f%% of the L1 stored bytes, but there are %.3f items per referenced record (chunking). Aliases onto existing items: A 49.45M `.xml.gz`/unpacked alias records not built; ZINC20 rows aliased to PubChem items 36,022,542 and to earlier ZINC rows 10,266,265; compound duplicate-CID rows 570,710." % (
          F(p["uniref50_representatives"]["rep_items"]) if c else "n/a", p["uniref50_representatives"]["rep_items_pct_of_items"] if c else 0, p["uniref50_representatives"]["rep_items_fewer_pct"] if c else 0, F(p["uniref50_representatives"]["rep_bytes"]) if c else "n/a", p["uniref50_representatives"]["rep_bytes_pct_of_bytes"] if c else 0,
          (p["uniref50_representatives"]["rep_tokens_est"] / 1e9) if c else 0, p["uniref50_representatives"]["rep_tokens_pct_of_est_tokens"] if c else 0, (100.0 * a["item_table_bytes"]["value"] / a["text_bytes_referenced"]["value"]) if c else 0, a["ratio_item_table_to_l1_stored"] if c else 0, a["items_per_referenced_record"] if c else 0),
      "**Not compression (1:1 re-renderings, expansions, summaries):** the %s RNA items (1:1, body bytes %.2fx the L1 stored bytes of the 54 ledger units); ZINC20 items (%.3f items per `.txt` row, rendered text %.2fx the L1 bytes of both copies: expansion); compound items (%.4f items per record, bodies %.2fx L1); the base protein pack without representative selection (text %.2fx L1 bytes); prot-pack v3 (+40.4%% of body text bytes, QUOTED from T9-10; `ext_n_bytes` above); wwPDB (a selective view, %.1f%% of L1 v3 bytes, not lossless); the 71,974 T9-12 aggregate items (summaries; about 3%% of the cited records printed, QUOTED from T9-12). pmc-oa: A-type references (159,195 chunk items from 51,825 article records)." % (
          F(J("counts-gene_rna")[0]["items_with_body"]["rna"]), J("counts-gene_rna")[0]["body_bytes"]["rna"] / J("counts-gene_rna")[0]["l1_bytes_of_the_54_ledger_units"]["value"],
          J("counts-zinc")[0]["item_rows"] / 1930310026, J("counts-zinc")[0]["body_bytes"] / (bl.get("zinc", {}).get("bytes") or 1), q["items_per_l1_record"], q["ratio_text_to_l1_stored"], p["ratio_text_to_l1_stored"], J("counts-struct")[0]["body_over_l1_v3_pct"]) if c else "(counts.json missing)", "",      "## Honest gaps", "pmc-oa: 211,653 xml node fragments and 55,189 metadata fragments are `out_of_recipe`; ZINC20 L1 bytes differ between T9-06's stat of `records/*.parquet` and the T9-09 Answer's 199.4 GB (different stat, not reconciled); T9-10 tokens are an estimate; A output is on nas6 (spec says nas3); tokens from a non-L4 tokenizer."]
open(H + "/report-4-counts.md", "w").write("\n".join(L) + "\n")
print("parts written")

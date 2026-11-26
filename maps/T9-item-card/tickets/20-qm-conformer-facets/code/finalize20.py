"""Write licence registry, retag table and manifest of the T9-20 output. usage: finalize20.py OUT TICKETDIR
Licence strings are read from the T9-13 evidence files (not typed): ogb_pcq.txt line 'License: ...', spice_zenodo_v2.raw JSON licence id, moses_license.raw (code licence of MOSES) for lbdd."""
import glob, hashlib, json, os, re, sys, datetime
out, T = sys.argv[1:3]
E13 = os.path.join(T, "..", "13-licence-verification", "evidence")
def line(f, pat):
    return next(l.strip() for l in open(os.path.join(E13, f), errors="replace") if re.search(pat, l))
pcq = line("ogb_pcq.txt", r"License:")
spice = re.search(r'"license": *\{[^}]*\}', open(os.path.join(E13, "spice_zenodo_v2.raw"), errors="replace").read()).group(0)
moses = json.loads(open(os.path.join(E13, "moses_license.raw")).read())["license"]
reg = {
 "pcqm4mv2": dict(tag_class="CLEAN_ALLOW", license_string='OGB page: "%s"' % pcq, evidence="https://ogb.stanford.edu/docs/lsc/pcqm4mv2/ (T9-13 evidence/ogb_pcq.txt, ogb_pcq.raw, retrieved 2026-11-12T02:50:52Z per T9-13 licence-table row M06)", source="T9-13 row M06, strings re-read from the evidence files by finalize20.py"),
 "spice": dict(tag_class="CLEAN_ALLOW", license_string="Zenodo record 10975225 (SPICE 2.0.1) metadata: %s" % spice, evidence="T9-13 evidence/spice_zenodo_v2.raw (retrieved 2026-11-12T02:56:34Z per T9-13 row C06)", source="T9-13 row C06, string re-read from the evidence file"),
 "lbdd": dict(tag_class="INTERNAL_RESEARCH_USER_APPROVED", license_string="unverified: no card or licence file is held with the data; file names suggest MOSES-derived data, origin not confirmed. Code repository licence of molecularsets/moses only (GitHub API): %s (%s)" % (moses["name"], moses["spdx_id"]),
              evidence="T9-13 evidence/moses_license.raw, evidence/lbdd_api.txt (no dataset hit) (T9-13 licence-table row M01)", source="T9-13 row M01"),
}
st = json.load(open(out + "/stats/join.json")); tk = json.load(open(os.path.join(T, "results", "tokens.json")))
rows = []
for s in ("pcqm4mv2", "lbdd", "spice"):
    g = st["segment_stats"][s]
    rows.append(dict(kind="conformer3d-" + s, license_id=s, tag_class=reg[s]["tag_class"], rows=g["rendered"], items=g["rendered"], bytes=g["bytes"], tokens_estimate=tk["conformer3d-" + s]["tokens_estimate"],
                     segment_role="base", generated="generated 3D coordinate text (computed, not measured)"))
os.makedirs(out + "/license_retag", exist_ok=True)
json.dump(dict(rows=rows, note="tag classes per the map licence decision; R6 and the T1-19 registry untouched"), open(out + "/license_retag/retag.json", "w"), indent=1)
json.dump(reg, open(out + "/license-registry.json", "w"), indent=1)
code = {os.path.basename(f): hashlib.sha256(open(f, "rb").read()).hexdigest() for f in sorted(glob.glob(os.path.join(T, "code", "*.py")))}
man = dict(written_utc=datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), build_id="t9-20-qm-facets-20261112", licence_use="internal non-commercial research only", registry="license-registry.json", retag="license_retag/retag.json",
           segments={r["kind"]: dict(rows=r["rows"], bytes=r["bytes"]) for r in rows}, ledgers=st["ledger_rows"], join_stats="stats/join.json", catalog_v3="/nas/nas3/users/wzc/datasets/_catalog-v3-draft/units.parquet", catalog_v2="/nas/nas8/users/wzc/datasets/_catalog/l1-20261101", code_sha256=code,
           inputs=dict(t9_16_seg="/nas/nas6/users/wzc/datasets/training-items-v1/t9-16-facets-20261112/seg", cpd_idx="/nas/nas5/users/wzc/datasets/_t9-16-work/idx", zinc_items="/nas/nas6/users/wzc/datasets/training-items-v1/t9-09-zinc20-20261111/items"))
json.dump(man, open(out + "/manifest.json", "w"), indent=1); print(json.dumps(reg, indent=1)[:2500])

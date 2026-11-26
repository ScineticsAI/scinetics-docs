"""T9-19: item-layer licence registry (licence-registry.t919.json). Tag class, licence string and evidence pointer are COPIED from the T9-13 retag table
(licence-retag-sources.json rows C02 BindingDB, M03 jglaser, M04 Open-AlphaSeq, M05 protein-epistasis); nothing is typed here. R6 and the T1-19 registry are not touched."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
rows = {r["id"]: r for r in json.load(open("/nas/nas8/users/wzc/docs/maps/T9-item-card/tickets/13-licence-verification/licence-retag-sources.json"))}
out = {"ticket": "T9-19", "licence_use": "internal non-commercial research only", "source_table": "13-licence-verification/licence-retag-sources.json", "sources": {}}
for i in ("C02", "M03", "M04", "M05"):
    r = rows[i]; out["sources"][i] = {k: r[k] for k in ("source", "tag_class", "license_string", "evidence", "caveat", "previous_tag")}
json.dump(out, open(HERE + "/../licence-registry.t919.json", "w"), indent=1, ensure_ascii=False)
print({i: out["sources"][i]["tag_class"] for i in out["sources"]})

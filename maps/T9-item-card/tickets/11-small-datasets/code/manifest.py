import glob, hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import pyarrow.parquet as pq
here = os.path.dirname(os.path.abspath(__file__)); O = C.OUT; files = {}
for sub in ("items", "facets", "coverage", "crossref", "patch", "resolve", "checks", "profile", "pcq_sample"):
    for f in sorted(glob.glob(f"{O}/{sub}/**/*", recursive=True)):
        if os.path.isfile(f):
            d = hashlib.sha256(open(f, "rb").read()).hexdigest(); r = f[len(O) + 1:]
            files[r] = dict(bytes=os.path.getsize(f), sha256=d, rows=pq.ParquetFile(f).metadata.num_rows if f.endswith(".parquet") else None)
code = {os.path.basename(f): hashlib.sha256(open(f, "rb").read()).hexdigest() for f in sorted(glob.glob(here + "/*.py"))}
reg = here + "/../item-license-registry.json"
m = dict(build_id=os.path.basename(O), seed=C.SEED, recipe="small-mol v1", code_sha256=code, licence_registry_sha256=hashlib.sha256(open(reg, "rb").read()).hexdigest(),
         inputs="L1 v2 outputs named in /nas/nas8/users/wzc/datasets/_catalog/l1-20261101/{lbdd,source-42887feb0c12,jglaser-binding-affinity,open-alphaseq,protein-epistasis}.parquet; pcqm4mv2 via L1 v3 reader (sample only); PubChem keys pc/ and ZINC keys kb/ of t9-09-zinc20-20261111; protected_keys.parquet of t9-05",
         layout_notes="coverage is run-length by (l1_key, ordinal); items carry l1_dataset/l1_key/l1_ordinal (v2 units); bodies are not stored", files=files)
C.write_json(m, O + "/manifest.json"); import shutil; shutil.copy(reg, O + "/item-license-registry.json"); print(len(files), sum(v["bytes"] for v in files.values()))

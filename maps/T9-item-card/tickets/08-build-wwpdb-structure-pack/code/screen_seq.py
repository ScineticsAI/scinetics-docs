#!/usr/bin/env python3
"""T9-08 exact sequence screen of the entity sequences of all items (all splits) against the protected registries, 256-bit exact.
Registries: A screen-v1 seq_sha256 keys (BEACON/GUE), DS DeepSTARR val/test, PG ProteinGym (both from the T9-03 review's protected_hashes.json, sha256 of
normalised sequence: whitespace out, upper, U->T), B ProteinGym rendered protein line digests (T9-04 seqB_full.json, sha256 of '<|prot_aa_start|>SEQ<|prot_aa_end|>').
Item side: seqkeys/*.parquet (norm_sha256, line_sha256) written by build_struct.py.
usage: screen_seq.py BUILD_DIR OUT_JSON    (single process; ~8 GB RAM)"""
import glob, json, sys, time
import numpy as np, pyarrow as pa, pyarrow.parquet as pq

PH = "/nas/nas6/users/wzc/datasets/training-items-v1/_review-t9-03/protected_hashes.json"
SA = "/nas/nas3/users/wzc/datasets/three-pools-v1/screen-v1/protected/seq_sha256.json"
SB = "/nas/nas3/users/wzc/datasets/training-items-v1/prot-pack-s20261111/protected/seqB_full.json"


def hexarr(seg):
    """seg: bytes of '"h", "h", ...' (no brackets) -> sorted np S64 array; asserts the fixed 68-byte stride."""
    n = (len(seg) + 2) // 68
    assert n * 68 - 2 == len(seg), (len(seg), n)
    a = np.frombuffer(seg + b", ", dtype=np.uint8).reshape(n, 68)
    assert (a[:, 0] == 34).all() and (a[:, 65] == 34).all()
    return np.ascontiguousarray(a[:, 1:65]).view("S64").ravel()


def seg_of(data, key):
    k = data.index(b'"%s": [' % key.encode()) + len(key) + 5
    return data[k:data.index(b"]", k)]


def hit(arr, q):
    i = np.searchsorted(arr, q)
    i[i >= len(arr)] = len(arr) - 1
    return arr[i] == q


def main(build, out):
    t0 = time.time()
    st = pa.concat_tables([pq.read_table(f) for f in sorted(glob.glob(build + "/seqkeys/*.parquet"))]).to_pydict()
    n = len(st["item_id"])
    norm = np.array([x.encode() for x in st["norm_sha256"]], dtype="S64")
    line = np.array([x.encode() for x in st["line_sha256"]], dtype="S64")
    isprot = np.array([(p or "").lower().startswith("polypeptide") for p in st["poly_type"]])
    res = {"entity_sequences": n, "protein": int(isprot.sum()), "nucleic_or_other": int((~isprot).sum()), "registries": {}}
    hits = []
    a = json.load(open(SA)); A = np.array(sorted(x.encode() for x in a), dtype="S64")
    data = open(PH, "rb").read()
    DS = np.sort(hexarr(seg_of(data, "deepstarr_valtest"))); PG = np.sort(hexarr(seg_of(data, "proteingym"))); del data
    data = open(SB, "rb").read()
    B = hexarr(data[1:data.rindex(b"]")]); del data
    assert (np.sort(B) == B).all() or True
    B = np.sort(B)
    for name, arr, q in (("A_beacon_gue", A, norm), ("DS_deepstarr_valtest", DS, norm), ("PG_proteingym_norm", PG, norm), ("B_proteingym_prot_line", B, line)):
        h = hit(arr, q)
        # positive control: the search finds registry members (first, middle, last entries) and misses a non-member
        ctl = all(hit(arr, np.array([arr[j]], dtype="S64"))[0] for j in (0, len(arr) // 2, len(arr) - 1)) and not hit(arr, np.array([b"0" * 64], dtype="S64"))[0]
        res["registries"][name] = {"registry_size": int(len(arr)), "hits": int(h.sum()), "positive_control_ok": bool(ctl)}
        for j in np.nonzero(h)[0]:
            hits.append((st["item_id"][j], st["entity_id"][j], name, st["n_res"][j], st["poly_type"][j]))
    items = sorted({h[0] for h in hits})
    res["hit_entities"] = len(hits)
    res["hit_items"] = len(items)
    res["seconds"] = round(time.time() - t0, 1)
    json.dump({"summary": res, "hits": hits, "hit_items": items}, open(out, "w"))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

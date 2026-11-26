"""T9-10 extraction library: accession resolution, record-state codes, lookups, record-id formats. No clock, no randomness."""
import json, os, re, sys
import numpy as np, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
import common as C

NB = 128                                  # candidate buckets
NPARTS = 6981

# match-rule codes (resolve)
R_PRIM, R_SEC, R_NOID, R_ISO, R_NOTFOUND, R_AMBIG = 0, 1, 2, 3, 4, 5
# record state codes (ledger)
S_UNSET, S_NOT_DATA, S_NO_ID, S_ISOFORM, S_NOTFOUND, S_AMBIG, S_NEGATED, S_UNKNOWN_TERM = 0, 1, 2, 3, 4, 5, 6, 7
S_CAND = 20
S_REF, S_TRUNC, S_DUPBASE, S_PROT, S_DUPROW, S_LOOK_USED, S_LOOK_UNUSED, S_OUT = 10, 11, 12, 13, 14, 15, 16, 30
STATE_NAME = {0: "UNSET", 1: "not_a_data_row", 2: "no_uniprot_identifier", 3: "isoform_identifier_hold", 4: "accession_not_in_built_items",
              5: "ambiguous_secondary_accession_candidate", 6: "negated_annotation", 7: "unknown_or_obsolete_term", 20: "candidate",
              10: "referenced", 11: "facet_truncated", 12: "duplicate_of_base_facet", 13: "isolation_hold", 14: "merged_into_other_row",
              15: "lookup_referenced", 16: "lookup_not_used", 17: "item_not_built", 18: "withheld_license", 30: "out_of_recipe"}

ACC_PAT = r"^(?:[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9](?:[A-Z][A-Z0-9]{2}[0-9]){1,2})$"
ISO_PAT = r"^(?:[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9](?:[A-Z][A-Z0-9]{2}[0-9]){1,2})-[0-9A-Za-z_]+$"


def warm(path, chunk=1 << 26):
    """sequential read of a file so that the node's page cache holds it (random mmap faults over NFS are ~1 ms each)"""
    fd = os.open(path, os.O_RDONLY)
    try:
        try:
            os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_SEQUENTIAL)
        except OSError:
            pass
        while os.read(fd, chunk):
            pass
    finally:
        os.close(fd)


class Maps:
    def __init__(self):
        d = C.OUT + "/maps/"
        for n in ("prim_key", "prim_part"):
            warm(d + n + ".npy")
        self.pk = np.load(d + "prim_key.npy", mmap_mode="r"); self.pp = np.load(d + "prim_part.npy", mmap_mode="r")
        self.sk = np.load(d + "sec_key.npy"); self.st = np.load(d + "sec_target.npy")

    def resolve(self, toks):
        """toks: list/array of str|None -> (rule int8, akey int64, part int32). akey/part valid for R_PRIM/R_SEC only (else -1)."""
        a = pa.array(toks, type=pa.string())
        n = len(a)
        a = pc.fill_null(a, "")
        valid = pc.match_substring_regex(a, ACC_PAT).to_numpy(zero_copy_only=False)
        iso = pc.match_substring_regex(a, ISO_PAT).to_numpy(zero_copy_only=False)
        rule = np.full(n, R_NOID, np.int8); akey = np.full(n, -1, np.int64); part = np.full(n, -1, np.int32)
        rule[iso] = R_ISO
        vi = np.nonzero(valid)[0]
        if len(vi):
            keys = C.enc_array(a.take(pa.array(vi)).to_pylist())
            pos = np.searchsorted(self.pk, keys); pos[pos >= len(self.pk)] = len(self.pk) - 1
            ok = self.pk[pos] == keys
            rule[vi[ok]] = R_PRIM; akey[vi[ok]] = keys[ok]; part[vi[ok]] = self.pp[pos[ok]]
            nk = np.nonzero(~ok)[0]
            if len(nk):
                k2 = keys[nk]
                p2 = np.searchsorted(self.sk, k2); p2[p2 >= len(self.sk)] = max(len(self.sk) - 1, 0)
                f2 = (self.sk[p2] == k2) if len(self.sk) else np.zeros(len(k2), bool)
                tgt = np.where(f2, self.st[p2] if len(self.sk) else -1, -2)
                rule[vi[nk[~f2]]] = R_NOTFOUND
                rule[vi[nk[f2 & (tgt == -1)]]] = R_AMBIG
                u = f2 & (tgt >= 0)
                if u.any():
                    t = tgt[u]
                    p3 = np.searchsorted(self.pk, t); p3[p3 >= len(self.pk)] = len(self.pk) - 1
                    good = self.pk[p3] == t
                    idx = vi[nk[u]]
                    rule[idx[good]] = R_SEC; akey[idx[good]] = t[good]; part[idx[good]] = self.pp[p3[good]]
                    rule[idx[~good]] = R_NOTFOUND
        return rule, akey, part


def bucket_of(part):
    return (np.asarray(part, np.int64) * NB // NPARTS).astype(np.int16)


def rid_fmt(unit_dir, layout):
    """record_id prefix and width of a unit: first record_id of the first part -> (prefix, width) with width 0 = unpadded."""
    import glob
    f = sorted(glob.glob(unit_dir + "/records/*.parquet"))[0]
    t = pq.ParquetFile(f).read_row_group(0, columns=["record_id", "ordinal"])
    rid = t["record_id"][0].as_py(); o = t["ordinal"][0].as_py()
    pre, _, tail = rid.rpartition(":")
    assert int(tail) == o, (rid, o)
    return pre + ":", (len(tail) if len(tail) > 1 else 0)


def unit_files(unit_dir):
    import glob
    return sorted(glob.glob(unit_dir + "/records/*.parquet"))


def obo_terms():
    """GO term table from the go.obo L1 unit: id -> (name, namespace, obsolete). Also alt ids."""
    su = pq.read_table(C.OUT + "/src_units.parquet").to_pylist()
    u = [r for r in su if r["rule"] == "lookup_go_obo"][0]
    out = {}
    for f in unit_files(u["output"]):
        t = pq.ParquetFile(f).read(columns=["ordinal", "payload.source_record_id", "payload.stanza_type", "payload.name", "payload.namespace", "payload.is_obsolete"])
        p = t.column("payload").combine_chunks()
        ids = p.field("source_record_id").to_pylist(); st = p.field("stanza_type").to_pylist(); nm = p.field("name").to_pylist()
        ns = p.field("namespace").to_pylist(); ob = p.field("is_obsolete").to_pylist(); od = t["ordinal"].to_pylist()
        for i in range(len(ids)):
            if st[i] == "Term" and ids[i] and ids[i].startswith("GO:"):
                out[int(ids[i][3:])] = (nm[i] or "", ns[i] or "", bool(ob[i]), od[i])
    return out, u["src_id"]


def pfam_names():
    """Pfam-A.clans L1 unit: positional columns [acc, clan, clan_name, short_name, description]; the first data row is the struct field names."""
    su = pq.read_table(C.OUT + "/src_units.parquet").to_pylist()
    u = [r for r in su if r["rule"] == "lookup_pfam_clans"][0]
    out = {}
    for k, f in enumerate(unit_files(u["output"])):
        pf = pq.ParquetFile(f)
        if k == 0:
            names = [x.name for x in pf.schema_arrow.field("payload").type]
            assert len(names) == 5 and names[0].startswith("PF"), names
            out[int(names[0][2:])] = (names[3], names[4], names[2], -1)       # row lost into the field names (ordinal -1: no record of its own)
        for g in range(pf.metadata.num_row_groups):
            t = pf.read_row_group(g, columns=["ordinal", "payload"])
            ords = t["ordinal"].to_pylist(); p = t.column("payload").combine_chunks()
            cols = [p.field(i).to_pylist() for i in range(5)]
            for i in range(len(ords)):
                if cols[0][i] and cols[0][i].startswith("PF"):
                    out[int(cols[0][i][2:])] = (cols[3][i], cols[4][i], cols[2][i], ords[i])
    return out, u["src_id"]

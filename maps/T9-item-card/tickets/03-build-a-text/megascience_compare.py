#!/usr/bin/env python3
"""Full row comparison of the MegaScience public copy (dataset card with `license:`) against the L1 source records of source-ccf889fe6089.
usage: megascience_compare.py OUT.json   Compares all rows in order: sha256 over the five fields (question, answer, subject, reference_answer, source)."""
import glob, hashlib, json, sys
import pyarrow.parquet as pq
CARD_COPY = "/nas/nas8/users/yjx/code/RSI-BioMatrix-CPT/data/megascience-public-v1/data/train-00000-of-00001.parquet"
L1 = "/nas/nas5/users/wzc/datasets/source-ccf889fe6089/l1/20261101/input-fecc91a335117170/records"
COLS = ["question", "answer", "subject", "reference_answer", "source"]
def rows(files):
    for f in files:
        pf = pq.ParquetFile(f); names = pf.schema_arrow.names; pay = "payload" in names
        cols = [("payload." + c if pay else c) for c in COLS]
        for b in pf.iter_batches(batch_size=20000, columns=cols):
            t = {c: b.column(0).field(c).to_pylist() for c in COLS} if pay else {c: b.column(i).to_pylist() for i, c in enumerate(COLS)}
            for i in range(len(t[COLS[0]])):
                h = hashlib.sha256()
                for c in COLS: h.update((t[c][i] or "").encode("utf-8")); h.update(b"\x1f")
                yield h.digest()
a = rows([CARD_COPY]); b = rows(sorted(glob.glob(L1 + "/*.parquet")))
n = diff = 0; first = None
for x, y in zip(a, b):
    n += 1
    if x != y:
        diff += 1; first = first or n - 1
rest_a = sum(1 for _ in a); rest_b = sum(1 for _ in b)
res = dict(rows_compared=n, rows_different=diff, first_different_row=first, extra_rows_in_card_copy=rest_a, extra_rows_in_l1=rest_b, fields=COLS, card_copy=CARD_COPY, l1_records=L1)
json.dump(res, open(sys.argv[1], "w"), indent=1); print(res)

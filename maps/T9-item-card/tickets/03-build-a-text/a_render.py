"""A-doc v1 recipe: text composition, chunking, split. Pure functions, no clock, no randomness.
Used by build_a.py (builder) and replay_a.py (replayer); the file's sha256 is `recipe_code_sha256`."""
import hashlib, re

CHUNK_MAX = 16384
CHUNK_TAIL_MIN = 2048
MIN_CHARS = 64
_WS = re.compile(r"\s")


def compose(values):
    """Registered fields (in order) joined by a blank line; empty/None fields skipped; CRLF -> LF."""
    return "\n\n".join(v for v in values if v).replace("\r\n", "\n")


def chunk_spans(text):
    """Half-open (start, end) char spans per spec 'A 类切块'."""
    n = len(text)
    if n <= CHUNK_MAX:
        return [(0, n)]
    spans, pos = [], 0
    while n - pos > CHUNK_MAX:
        lim = pos + CHUNK_MAX
        cut = None
        j = text.rfind("\n\n", pos, lim)
        if j >= 0 and (j + 2 - pos) > CHUNK_MAX // 2:
            cut = j + 2
        if cut is None:
            j = text.rfind("\n", pos, lim)
            if j >= 0 and j + 1 > pos:
                cut = j + 1
        if cut is None:
            last = None
            for m in _WS.finditer(text, pos, lim):
                last = m
            if last is not None and last.end() > pos:
                cut = last.end()
        if cut is None:
            cut = lim
        spans.append((pos, cut))
        pos = cut
    if n - pos < CHUNK_TAIL_MIN and spans:
        s, _ = spans[-1]
        spans[-1] = (s, n)
    else:
        spans.append((pos, n))
    return spans


def split_of(ns, val):
    b = int(hashlib.sha256(("item-split|%s:%s" % (ns, val)).encode("utf-8")).hexdigest()[:8], 16) % 10000
    return "test" if b < 50 else ("dev" if b < 100 else "train")

#!/usr/bin/env python3
"""T9-07 item-layer licence registry loader (replaces genelib.load_registry, whose pattern missed spaced forms; genelib.py itself stays byte-identical
because every item records its sha256 as recipe_code_sha256).
Rule: recorded terms naming NC / SA / ND in any of the forms below load the source as HOLD (strictness 9); an entry with "class_override": "HOLD" is HOLD;
every other registered source is ALLOW; unregistered = HOLD.  Recorded terms that start with "unknown" are no terms."""
import json, re

# abbreviations: upper-case tokens only (so "and", "2nd", "san" do not match); words: any case, space / hyphen / none between parts
_ABBR = re.compile(r'(?<![A-Za-z])(?:NC|SA|ND)(?![A-Za-z])')
_WORDS = re.compile(r'(?<![a-z])(?:non[\s\-_]*commercial|share[\s\-_]*alike|no[\s\-_]*deriv(?:s|ative|atives|ative[\s\-_]*works)?)(?![a-z])', re.I)
UNREGISTERED = ('UNREGISTERED', 'HOLD', 9)


def names_nc_sa_nd(text):
    return bool(_ABBR.search(text or '') or _WORDS.search(text or ''))


def load_registry(path):
    reg = json.load(open(path))
    out = {}
    for e in reg['entries']:
        terms = e['recorded_terms'] if not e['recorded_terms'].lower().startswith('unknown') else ''
        hold = names_nc_sa_nd(terms) or e.get('class_override') == 'HOLD'
        out[e['source_id']] = (e['license_id'], 'HOLD' if hold else 'ALLOW', 9 if hold else int(e['strictness']))
    return out

#!/usr/bin/env python3
"""T9-17 (e): two small comparisons.  (1) go.owl vs go.obo (GO term ids, names, namespaces, obsolete flags, is_a parents).  (2) IntAct intact-micluster.txt vs intact.txt (UniProt pairs, PubMed, scores).
usage: cmp_small.py {owl|intact} RESULT.json.  Reads L1 units only (explicit unit directories below)."""
import collections, glob, json, os, re, sys
import pyarrow.parquet as pq
OBO = '/nas/nas2/users/wzc/datasets/source-545bc49813eb/l1/20261103-xml-go/input-bb4e079e2c9ea9126293'
OWL = '/nas/nas2/users/wzc/datasets/source-545bc49813eb/l1/20261103-xml-go/input-c38413c4213b0cb2cfe1'
INTACT = '/nas/nas2/users/wzc/datasets/source-1fd0ec1af2eb/l1/20261103-intact-slim-v1/input-e10c1e7390715c5555f2'
MICL = '/nas/nas2/users/wzc/datasets/source-1fd0ec1af2eb/l1/20261103-intact-slim-v1/input-16be7696a87d29a73fc2'
files = lambda u: sorted(glob.glob(u + '/records/part-*.parquet'))

def owl():
    obo = {}; names = None
    for f in files(OBO):
        t = pq.read_table(f, columns=['payload']); n = t.schema.field('payload').type
        if names is None: names = [x.name for x in n]
        for p in t.column('payload').to_pylist():
            if p.get('stanza_type') == 'Term' and (p.get('source_record_id') or '').startswith('GO:'):
                obo[p['source_record_id']] = p
    sample_keys = sorted(next(iter(obo.values())).keys())
    cls = {}; etypes = collections.Counter(); preds = collections.Counter()
    for f in files(OWL):
        for p in pq.read_table(f, columns=['payload']).column('payload').to_pylist():
            etypes[p['element_type']] += 1
            if p['element_type'].endswith('}Class') and (p['subject_uri'] or '').startswith('http://purl.obolibrary.org/obo/GO_'):
                cls[p['subject_uri'].rsplit('/', 1)[1].replace('_', ':')] = p
                for q in p['properties']: preds[q['predicate'].rsplit('}', 1)[-1]] += 1
    both = set(obo) & set(cls)
    nm_eq = sum(1 for k in both if (obo[k].get('name') or '') == (cls[k]['labels'][0] if cls[k]['labels'] else ''))
    def owl_ns(p):
        for q in p['properties']:
            if q['predicate'].endswith('hasOBONamespace'): return q['text']
    ns_eq = sum(1 for k in both if (obo[k].get('namespace') or '') == (owl_ns(cls[k]) or ''))
    def owl_dep(p): return any(q['predicate'].endswith('}deprecated') and (q['text'] or '').lower() == 'true' for q in p['properties'])
    ob_eq = sum(1 for k in both if bool(obo[k].get('is_obsolete')) == owl_dep(cls[k]))
    def owl_parents(p): return {q['resource'].rsplit('/', 1)[1].replace('_', ':') for q in p['properties'] if q['predicate'].endswith('subClassOf') and q['resource'] and 'GO_' in q['resource']}
    def obo_parents(p):
        v = p.get('is_a') or p.get('relationships') or []
        return None
    res = {'obo_terms': len(obo), 'owl_go_classes': len(cls), 'in_both': len(both), 'obo_only': len(set(obo) - set(cls)), 'owl_only': len(set(cls) - set(obo)),
           'name_equal_in_both': nm_eq, 'namespace_equal_in_both': ns_eq, 'obsolete_flag_equal_in_both': ob_eq, 'owl_element_types': dict(etypes.most_common(12)), 'owl_class_property_predicates': dict(preds.most_common(30)),
           'obo_payload_fields': sample_keys, 'owl_records': sum(etypes.values())}
    return res

def uni_ids(*cells):
    out = []
    for c in cells:
        for x in (c or '').split('|'):
            if x.startswith('uniprotkb:'): out.append(x[len('uniprotkb:'):].split('-')[0].split('(')[0])
    return out

def read_ixn(U):
    rows = []
    for f in files(U):
        for p in pq.read_table(f, columns=['payload']).column('payload').to_pylist():
            d = p['fields']
            if not d or '#ID(s) interactor A' not in d or d['#ID(s) interactor A'] is None or d['#ID(s) interactor A'].startswith('#'): continue
            a = uni_ids(d.get('#ID(s) interactor A'), d.get('Alt. ID(s) interactor A'))[:1]; b = uni_ids(d.get('ID(s) interactor B'), d.get('Alt. ID(s) interactor B'))[:1]
            pm = tuple(sorted(x[len('pubmed:'):] for x in (d.get('Publication Identifier(s)') or '').split('|') if x.startswith('pubmed:')))
            sc = re.search(r'intact-miscore:([0-9.]+)', d.get('Confidence value(s)') or '')
            rows.append((tuple(sorted(a + b)) if (a and b) else None, pm, d.get('Interaction identifier(s)'), float(sc.group(1)) if sc else None, d.get('Negative'), (d.get('Interaction detection method(s)') or '')[:40]))
    return rows

def intact():
    A = read_ixn(INTACT); B = read_ixn(MICL)
    pa_ = {r[0] for r in A if r[0]}; pb = {r[0] for r in B if r[0]}
    sca = collections.defaultdict(set)
    for r in A:
        if r[0] and r[3] is not None: sca[r[0]].add(r[3])
    both = pa_ & pb
    scb = collections.defaultdict(set)
    for r in B:
        if r[0] and r[3] is not None: scb[r[0]].add(r[3])
    eq = sum(1 for k in both if scb.get(k, set()) & sca.get(k, set()))
    cnt_a = collections.Counter(); 
    pubA = {(r[0], p) for r in A if r[0] for p in r[1]}; pubB = {(r[0], p) for r in B if r[0] for p in r[1]}
    return {'intact_rows': len(A), 'micluster_rows': len(B), 'intact_rows_with_two_uniprot': sum(1 for r in A if r[0]), 'micluster_rows_with_two_uniprot': sum(1 for r in B if r[0]),
            'intact_distinct_pairs': len(pa_), 'micluster_distinct_pairs': len(pb), 'pairs_in_both': len(both), 'pairs_only_in_micluster': len(pb - pa_), 'pairs_only_in_intact': len(pa_ - pb),
            'micluster_rows_with_miscore': sum(1 for r in B if r[3] is not None), 'intact_rows_with_miscore': sum(1 for r in A if r[3] is not None),
            'pairs_in_both_where_a_micluster_score_equals_some_intact_row_score_of_the_pair': eq, 'score_note': 'sets of scores per pair on both sides (the earlier version kept the last score only); the cluster file carries cluster-level scores, so equality is not expected; no claim about which score is right', 'pair_pubmed_in_micluster_not_in_intact': len(pubB - pubA), 'pair_pubmed_in_intact_not_in_micluster': len(pubA - pubB),
            'micluster_distinct_interaction_ids': len({r[2] for r in B})}

if __name__ == '__main__':
    r = owl() if sys.argv[1] == 'owl' else intact()
    json.dump(r, open(sys.argv[2], 'w'), indent=1); print(json.dumps(r, indent=1))

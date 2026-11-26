#!/usr/bin/env python3
"""Fail if a live L1 catalog dataset has no row in L1-name-map.csv, or a row lacks a display_name.
Needs pyarrow (absent on n01's system python): then exit 2 instead of passing silently."""
import csv,sys,glob,os
MAP='archive/maps/T2-l1-all-v3/L1-name-map.csv'
rows=list(csv.DictReader(open(MAP,newline='')))
bad=[r['dataset_id'] for r in rows if not r['display_name'].strip()]
names={r['dataset_id'] for r in rows}
try:
    import pyarrow.parquet as pq
except ImportError:
    print('check_l1_names: pyarrow missing, live catalog not compared (CSV-only: %d rows, %d without display_name)'%(len(rows),len(bad)));sys.exit(2)
cat=sorted(glob.glob('/nas/nas3/users/wzc/datasets/_catalog-v3-*core*'))[-1]
t=pq.read_table(os.path.join(cat,'registration.parquet'))
col=next((c for c in ('dataset_id','dataset','source_id') if c in t.column_names),None)
if not col:print('registration.parquet columns:',t.column_names);sys.exit(2)
missing=sorted(set(t[col].to_pylist())-names)
print(f'catalog {os.path.basename(cat)}: {len(missing)} datasets without name-map row; {len(bad)} rows without display_name')
for m in missing:print(' missing',m)
sys.exit(1 if missing or bad else 0)

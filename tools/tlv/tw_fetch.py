#!/usr/bin/env python3
"""All the buildings of Tel Aviv and Ramat Gan's edge from Overture Maps (OpenStreetMap's and others', with heights): python tools/tlv/tw_fetch.py
Needs pyarrow. Writes tools/tlv/raw-tw-*.pkl (ignored by git); towers.py reads them."""
import os, pickle
from concurrent.futures import ThreadPoolExecutor
import pyarrow.compute as pc, pyarrow.dataset as ds, pyarrow.fs as fs
REL = '2026-12-16.0'; B = (34.735, 32.02, 34.86, 32.135); D = os.path.dirname(os.path.abspath(__file__))
S = fs.S3FileSystem(anonymous=True, region='us-west-2')
def get(a):
    th, ty = a; d = ds.dataset(f'overturemaps-us-west-2/release/{REL}/theme={th}/type={ty}/', filesystem=S, format='parquet'); f = pc.field
    T = d.to_table(filter=(f('bbox', 'xmin') < B[2]) & (f('bbox', 'xmax') > B[0]) & (f('bbox', 'ymin') < B[3]) & (f('bbox', 'ymax') > B[1])).to_pylist()
    pickle.dump(T, open(os.path.join(D, f'raw-tw-{ty}.pkl'), 'wb')); print(ty, len(T), flush=True)
with ThreadPoolExecutor(2) as X: list(X.map(get, [('buildings', 'building'), ('buildings', 'building_part')]))

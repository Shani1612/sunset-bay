#!/usr/bin/env python3
"""The Azrieli area from Overture Maps (its buildings and streets are OpenStreetMap's; Overpass did not answer): python tools/tlv/az_fetch.py
Needs pyarrow. Writes tools/tlv/raw-az-*.pkl (ignored by git); azrieli.py reads them."""
import os, pickle, sys
from concurrent.futures import ThreadPoolExecutor
import pyarrow.compute as pc, pyarrow.dataset as ds, pyarrow.fs as fs
REL = '2026-12-16.0'; B = (34.7840, 32.0660, 34.8000, 32.0830); D = os.path.dirname(os.path.abspath(__file__))
S = fs.S3FileSystem(anonymous=True, region='us-west-2')
def get(a):
    th, ty = a; d = ds.dataset(f'overturemaps-us-west-2/release/{REL}/theme={th}/type={ty}/', filesystem=S, format='parquet'); f = pc.field
    T = d.to_table(filter=(f('bbox', 'xmin') < B[2]) & (f('bbox', 'xmax') > B[0]) & (f('bbox', 'ymin') < B[3]) & (f('bbox', 'ymax') > B[1])).to_pylist()
    pickle.dump(T, open(os.path.join(D, f'raw-az-{ty}.pkl'), 'wb')); print(ty, len(T))
with ThreadPoolExecutor(4) as X: list(X.map(get, [('buildings', 'building'), ('buildings', 'building_part'), ('transportation', 'segment'), ('base', 'infrastructure'), ('base', 'land_use'), ('base', 'water')]))

#!/usr/bin/env python3
"""Tel Aviv municipality's buildings (its open map, layer 513: outline, storeys, measured height, year) into the git-ignored
raw-muni.json: python tools/tlv/muni_fetch.py"""
import json, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
U = 'https://gisn.tel-aviv.gov.il/arcgis/rest/services/IView2/MapServer/513/query?'; F = 'oid_mivne,t_sug_mivne,ms_komot,shem_mivne,t_amudim,gova_mpi_2009,gova_simplex_2019,min_height,max_height,year,dsm_mean,dsm_max'
def get(**k):
    for i in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(U + urllib.parse.urlencode(dict(k, f='json')), headers={'User-Agent': 'game-map-builder/1.0'}), timeout=60))
        except Exception as e: print(e, file=sys.stderr); time.sleep(3 * (i + 1))
    raise SystemExit('failed')
ids = sorted(get(where='1=1', returnIdsOnly='true')['objectIds']); S = ids[::1000] + [ids[-1] + 1]
page = lambda i: get(where=f'oid_mivne>={S[i]} and oid_mivne<{S[i + 1]}', outFields=F, outSR=4326, geometryPrecision=7)['features']
with ThreadPoolExecutor(3) as P: R = [f for p in P.map(page, range(len(S) - 1)) for f in p]
json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw-muni.json'), 'w'), ensure_ascii=False); print(len(ids), len(R))

#!/usr/bin/env python3
"""Brings the airport project's raw data into tools/tlv/raw-ap (not in git). Needs pyarrow, rasterio, shapely, numpy.
python tools/tlv/airport/fetch.py [map|tags|height|sat]
map:    Overture Maps (the roads, buildings, land and airport of OpenStreetMap, ODbL; some houses Microsoft's) from AWS
tags:   every OSM tag of those ways (lanes, turn:lanes, destination, layer, ...) from the planet file on AWS (osm-pds; about 12 minutes)
height: Copernicus DEM GLO-30 (ESA) from AWS
sat:    Sentinel-2 L2A true colour, 10 m, 10.3.2026 (green) and 24.8.2026 (dry), from AWS (Copernicus)"""
import bisect, os, sys, urllib.request
from multiprocessing import Pool
import ap
def maps():
    import pyarrow.compute as pc, pyarrow.dataset as ds, pyarrow.fs as fs
    from concurrent.futures import ThreadPoolExecutor
    S = fs.S3FileSystem(anonymous=True, region='us-west-2'); R = sorted(i.base_name for i in S.get_file_info(fs.FileSelector('overturemaps-us-west-2/release/')))[-1]; B = ap.BB
    def get(a):
        f = pc.field; d = ds.dataset(f'overturemaps-us-west-2/release/{R}/theme={a[0]}/type={a[1]}/', filesystem=S, format='parquet')
        T = d.to_table(filter=(f('bbox', 'xmin') < B[2]) & (f('bbox', 'xmax') > B[0]) & (f('bbox', 'ymin') < B[3]) & (f('bbox', 'ymax') > B[1])).to_pylist(); ap.save(a[1], T); print(a[1], len(T), flush=True)
    with ThreadPoolExecutor(3) as X: list(X.map(get, [('transportation', 'segment'), ('transportation', 'connector'), ('buildings', 'building'), ('buildings', 'building_part'), ('base', 'infrastructure'), ('base', 'land_use'), ('base', 'water'), ('base', 'land'), ('base', 'land_cover'), ('places', 'place')]))
PL = 'osm-pds/planet/planet-latest.orc'
def opn():
    global F
    import pyarrow.fs as fs, pyarrow.orc as orc
    F = orc.ORCFile(fs.S3FileSystem(anonymous=True, region='us-east-1').open_input_file(PL))
def first(k): b = F.read_stripe(k, columns=['id', 'type']); return b.column(1)[0].as_py(), b.column(0)[0].as_py(), b.column(0)[b.num_rows - 1].as_py()
def job(a):
    import pyarrow as pa, pyarrow.compute as pc
    k, ids, t, c = a
    for z in range(4):
        try: b = F.read_stripe(k, columns=['id', 'type', 'tags'] + c); break
        except Exception:
            if z == 3: raise
            opn()
    return b.filter(pc.and_(pc.equal(b['type'], t), pc.is_in(b['id'], value_set=pa.array(ids, pa.int64())))).select(['id', 'tags'] + c).to_pylist()
def tags():
    I = {'w': set(), 'r': set(), 'n': set()}
    for n in 'segment building building_part infrastructure land_use water land'.split():
        for r in ap.raw(n):
            for s in r['sources']:
                if s['dataset'] == 'OpenStreetMap' and s['record_id']: I[s['record_id'][0]].add(int(s['record_id'][1:].split('@')[0]))
    opn(); n = F.nstripes; k0 = int(n * .72); ws = sorted(I['w']); J = []
    with Pool(12, opn) as P:
        H = P.map(first, range(k0, n), chunksize=8)
        for q, (t, a, b) in enumerate(H):
            nx = H[q + 1][0] if q + 1 < len(H) else None
            if t == 'way' or (t, nx) == ('node', 'way'):
                i, j = bisect.bisect_left(ws, a if t == 'way' else 0), bisect.bisect_right(ws, b if nx == t or t == 'node' else 1 << 60)
                if j > i: J.append((k0 + q, ws[i:j], 'way', []))
            if t == 'relation' or nx == 'relation': J.append((k0 + q, sorted(I['r']), 'relation', ['members']))
        O = {'way': {}, 'relation': {}}
        for i, r in enumerate(P.imap_unordered(job, J)):
            for x in r: O['relation' if 'members' in x else 'way'][x['id']] = x
            if i % 100 == 0: print(i, len(J), len(O['way']), flush=True)
    ap.save('tags', O)
def height():
    for a, f in (('N31', 'dem.tif'), ('N32', 'dem32.tif')):
        n = f'Copernicus_DSM_COG_10_{a}_00_E034_00_DEM'; urllib.request.urlretrieve(f'https://copernicus-dem-30m.s3.amazonaws.com/{n}/{n}.tif', os.path.join(ap.RAW, f))
def sat():
    import numpy as np, rasterio
    from rasterio.crs import CRS
    from rasterio.transform import from_origin
    from rasterio.warp import Resampling, reproject
    W, H = (ap.GX1 - ap.GX0) // 10, (ap.GZ1 - ap.GZ0) // 10; T = from_origin(ap.O['lon0'] + ap.GX0 / ap.KX, ap.O['lat0'] - ap.GZ0 / ap.KZ, 10 / ap.KX, 10 / ap.KZ)
    for n, p in (('mar', '3/S2B_36SXA_20260310_0_L2A'), ('aug', '8/S2A_36SXA_20260824_0_L2A')):
        o = []
        with rasterio.open(f'https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/36/S/XA/2026/{p}/TCI.tif') as d:
            for b in (1, 2, 3): D = np.zeros((H, W), np.uint8); reproject(rasterio.band(d, b), D, dst_transform=T, dst_crs=CRS.from_epsg(4326), resampling=Resampling.cubic); o.append(D)
        np.save(os.path.join(ap.RAW, f's2_{n}.npy'), np.stack(o, 2))
if __name__ == '__main__':
    os.makedirs(ap.RAW, exist_ok=True)
    for n in sys.argv[1:] or ['map', 'tags', 'height', 'sat']: {'map': maps, 'tags': tags, 'height': height, 'sat': sat}[n]()

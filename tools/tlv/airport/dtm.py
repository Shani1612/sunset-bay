#!/usr/bin/env python3
"""The ground's real height under the houses and trees, on a 10 m grid: raw-ap/dtm.npy, metres of the game.
Copernicus GLO-30 is a surface model (roofs, orchards). Where nothing stands the ground is the model itself; where houses or trees
stand it is the low fifth of what is round there; then smoothed. The city of the game lies flat at 0, so 0 is the real height of the
streets where the new area meets it (E0), and along that border the ground eases from 0 to its real height over 300 m."""
import json, glob, os, sys
import numpy as np, rasterio, rasterio.features, shapely
from rasterio.crs import CRS
from rasterio.transform import from_origin, Affine
from rasterio.warp import Resampling, reproject
from scipy import ndimage as nd
import ap
S = 10; W, H = (ap.GX1 - ap.GX0) // S + 1, (ap.GZ1 - ap.GZ0) // S + 1
A = Affine(S, 0, ap.GX0 - S / 2, 0, S, ap.GZ0 - S / 2)                     # a grid point is a pixel's middle
def rast(G, v=1, touch=False): G = [g for g in G if not g.is_empty]; return rasterio.features.rasterize([(g, v) for g in G], (H, W), transform=A, all_touched=touch) if G else np.zeros((H, W), np.uint8)
def main():
    T = from_origin(ap.O['lon0'] + (ap.GX0 - S / 2) / ap.KX, ap.O['lat0'] - (ap.GZ0 - S / 2) / ap.KZ, S / ap.KX, S / ap.KZ); D = np.full((H, W), np.nan, np.float32)
    for f in ('dem.tif', 'dem32.tif'):
        with rasterio.open(os.path.join(ap.RAW, f)) as d:
            o = np.full((H, W), np.nan, np.float32); reproject(rasterio.band(d, 1), o, dst_transform=T, dst_crs=CRS.from_epsg(4326), resampling=Resampling.cubic, dst_nodata=np.nan); D = np.where(np.isnan(D), o, D)
    np.save(os.path.join(ap.RAW, 'dsm.npy'), D)
    b = rast([g for r, g in ap.layer('building')], touch=True)
    t = rast([g for r, g in ap.layer('land') if r['class'] in ('forest', 'wood', 'scrub', 'tree_row') and g.area] + [g for r, g in ap.layer('land_use') if r['class'] in ('orchard', 'greenhouse_horticulture', 'plant_nursery', 'vineyard')])
    full = nd.binary_dilation(b | t, iterations=3)
    c = D[::2, ::2]; lo = nd.zoom(nd.percentile_filter(c, 20, size=15), 2, order=1)[:H, :W]; lo = np.pad(lo, ((0, H - lo.shape[0]), (0, W - lo.shape[1])), 'edge')
    w = nd.gaussian_filter((~full).astype(np.float32), 3); G = nd.gaussian_filter(np.where(full, lo, D), 2.5) * w + nd.gaussian_filter(lo, 8) * (1 - w); G = nd.gaussian_filter(G, 3)
    # the airfield: graded level, one smooth plane (the model's noise there is half a metre)
    af = rast([g.buffer(60) if g.geom_type != 'LineString' else g.buffer(150) for r, g in ap.layer('infrastructure') if r['class'] in ('runway', 'taxiway', 'apron', 'stopway')]); k = nd.gaussian_filter(af.astype(np.float32), 6); q = nd.gaussian_filter(G, 12); G = G * (1 - k) + q * k
    R = ap.region()[1]; rim = shapely.LineString([(300, 1640), (1160, 1640), (1160, 1722), (2100, 1722)]); i = [(int((z - ap.GZ0) / S), int((x - ap.GX0) / S)) for x, z in [rim.interpolate(s).coords[0] for s in range(0, int(rim.length), 20)]]
    E0 = float(np.median([G[q] for q in i])); print('the streets at the join, real metres above the sea:', round(E0, 1), 'least, most', round(min(G[q] for q in i), 1), round(max(G[q] for q in i), 1))
    # what of the old city lies in the area stays at 0: its outline, and its own roads and houses
    J = json.load(open(os.path.join(ap.ROOT, 'city/assets/tlv/roads.json.txt'))); keep = [shapely.box(-5000, -5000, 3400, 3100).difference(R)] + [shapely.LineString([(x / 10, z / 10) for x, z in e['p']]).buffer(12) for e in J['edges'] if max(p[1] for p in e['p']) > 16000 and len(e['p']) > 1]
    for f in glob.glob(os.path.join(ap.ROOT, 'city/assets/tlv/t_*.json.txt')):
        for q in json.load(open(f))['buildings']:
            if q['o'][0][1] > 16000: keep.append(shapely.Polygon([(x / 10, z / 10) for x, z in q['o']]).buffer(10))
    keep = shapely.union_all(keep); d = nd.distance_transform_edt(1 - rast([keep], touch=True)) * S; s = np.clip(d / 300, 0, 1); s = s * s * (3 - 2 * s); G = (G - E0) * s
    for k, g in ap.garages().items():                                      # (a car park of many storeys stands on level ground)
        q = rast([g.buffer(12)], touch=True); y = float(G[q > 0].mean()); w = np.clip(1 - nd.distance_transform_edt(1 - q) * S / 30, 0, 1); w = w * w * (3 - 2 * w); G = G * (1 - w) + y * w; print('level ground', k, round(y, 2))
    np.save(os.path.join(ap.RAW, 'dtm.npy'), G.astype(np.float32)); json.dump({'E0': E0}, open(os.path.join(ap.RAW, 'dtm.json'), 'w')); ap.save('keep', keep)
    at = lambda x, z: round(float(G[int((z - ap.GZ0) / S), int((x - ap.GX0) / S)]), 1)
    for n, p in (('runway 08', (7790, 7252)), ('runway 26', (11783, 6539)), ('runway 12', (8736, 7028)), ('runway 30', (11393, 8643)), ('runway 03', (10565, 9016)), ('runway 21', (11897, 6599))): print(n, 'real', round(at(*p) + E0, 1), 'game', at(*p))
if __name__ == '__main__': main()

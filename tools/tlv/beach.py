#!/usr/bin/env python3
"""The beach from Jaffa to the port, at its real places: python tools/tlv/beach.py [--plot x,z,half ... OUT.jpg]  (needs shapely)
Reads beach_src.json.gz (OpenStreetMap's coast, breakwaters, paths, pools and buildings; the municipality's lamp posts, trees, courts, fitness
corners and taps) and beach_read.py (what the aerial picture shows and no map has). Writes city/assets/tlv/beach.json.txt."""
import gzip, json, math, os, sys
from shapely.geometry import LineString, Point, Polygon, box, MultiPolygon
from shapely.ops import unary_union
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import beach_read as RD
S = json.loads(gzip.open(D + '/beach_src.json.gz').read()); px = RD.px
polys = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]
def shp(a): return Polygon(a['o'], a['h']).buffer(0) if 'o' in a else LineString(a['l']) if 'l' in a else Point(a['p']) if 'p' in a else unary_union([shp(q) for q in a['m']])
Z0, Z1, DZ = -2600, 3000, 5; NZ = (Z1 - Z0) // DZ + 1; zs = [Z0 + DZ * i for i in range(NZ)]
# ---- the wall line: the paving's west edge, by z
wl = sorted((p for s, t, L in RD.WALL for p in [px(s, t, q) for q in L]), key=lambda p: p[1])
def at(L, z):
    for a, b in zip(L, L[1:]):
        if a[1] <= z <= b[1]: return a[0] + (b[0] - a[0]) * ((z - a[1]) / (b[1] - a[1]) if b[1] > a[1] else 0)
    return None
coast = LineString(S['coast'])
def cross(z):
    g = coast.intersection(LineString([(-9e3, z), (1500, z)])); return sorted(c for q in getattr(g, 'geoms', [g]) if not q.is_empty for c in [q.coords[0][0]])
xs = []; wx = []
for z in zs:
    w = at(wl, z); c = cross(z); ok = [x for x in c if w is None or x < w + 1]
    x = (max(ok) if w is not None else min(ok)) if ok else (w - .5 if w is not None else None); xs.append(x); wx.append(w)
for A in (xs,):
    f = next(v for v in A if v is not None)
    for i in range(NZ): f = A[i] = A[i] if A[i] is not None else f
wx = [w if w is not None else x + 1 for w, x in zip(wx, xs)]
if '--plot' in sys.argv:
    from PIL import Image, ImageDraw
    import subprocess
    a = sys.argv[sys.argv.index('--plot') + 1:]; o = a[-1]; P = a[:-1]; N = 460; C = 4
    subprocess.run([sys.executable, '-I', os.environ['SP'] + '/bch/ort.py', o, str(N), *P], env=dict(os.environ, C=str(C))); im = Image.open(o); d = ImageDraw.Draw(im)
    for i, p in enumerate(P):
        x0, z0, h = map(float, p.split(',')); T = lambda q: (i % C * N + N / 2 + (q[0] - x0) * N / 2 / h, i // C * N + N / 2 + (q[1] - z0) * N / 2 / h); inn = lambda q: abs(q[0] - x0) < h and abs(q[1] - z0) < h
        for A, c in ((xs, 'cyan'), (wx, 'red')):
            for a_, b_ in zip(zip(A, zs), list(zip(A, zs))[1:]):
                if inn(a_) and inn(b_): d.line([T(a_), T(b_)], fill=c, width=2)
        for k, c in (('trees', 'lime'), ('poles', 'yellow'), ('sport', 'magenta')):
            for q in S['muni'][k]:
                if inn(q): t = T(q); d.ellipse([t[0] - 2, t[1] - 2, t[0] + 2, t[1] + 2], outline=c)
        for q in S['osm']:
            if q['c'] in ('breakwater', 'pier', 'swimming_pool') or q['k'] == 'building':
                g = shp(q)
                for r in polys(g):
                    L = list(r.exterior.coords)
                    for a_, b_ in zip(L, L[1:]):
                        if inn(a_) and inn(b_): d.line([T(a_), T(b_)], fill='orange')
    im.save(o); sys.exit()

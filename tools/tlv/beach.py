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
wx = [x + .8 if -1006 < z < -792 else w for w, x, z in zip(wx, xs, zs)]      # (the marina: its quay is the edge)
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

# ---- the zone between the wall and the first street, by z
seg = [(a, shp(a)) for a in S['osm'] if a['k'] == 'segment']; ROAD = ('primary', 'secondary', 'trunk', 'tertiary')
rd = unary_union([g for a, g in seg if a['c'] in ROAD and g.length > 12]); ex = []
for z, w in zip(zs, wx):
    g = rd.intersection(LineString([(w + 8, z), (w + 420, z)])); ex.append(min((q.coords[0][0] for q in getattr(g, 'geoms', [g]) if not q.is_empty), default=w + 60))
ex = [min(ex[max(0, i - 2):i + 3]) for i in range(NZ)]
band = lambda A, B, a, b: Polygon([(A[i], zs[i]) for i in range(NZ) if a <= zs[i] <= b] + [(B[i], zs[i]) for i in reversed(range(NZ)) if a <= zs[i] <= b]).buffer(0)
Z_ = band(wx, ex, -2350, 2330); off = lambda A, d: [v + d for v in A]
W_ = dict(footway=3.2, path=2.4, pedestrian=5, cycleway=3, steps=3, track=3, service=5, living_street=6, residential=7, unclassified=6)
ways = lambda K, a, b, r=0: unary_union([g.buffer(W_[q['c']] / 2 + r, cap_style=2) for q, g in seg if q['c'] in K and g.intersects(box(-3000, a, 500, b))])
# (what the streets' own surface covers, tools/tlv/roads_build.py: their asphalt, pavements, islands and gardens; the paving here meets it at the same height)
import base64, struct
AZ = json.load(open(D + '/../../city/assets/tlv/azr.json.txt')); RJ = json.load(open(D + '/../../city/assets/tlv/roads.json.txt')); zb = Z_.bounds; msk = []
def ring(s):
    v = struct.unpack('<%dh' % (len(base64.b64decode(s)) // 2), base64.b64decode(s)); x = z = 0; o = []
    for i in range(0, len(v), 2): x += v[i]; z += v[i + 1]; x = (x + 32768) % 65536 - 32768; z = (z + 32768) % 65536 - 32768; o.append((x / 100, z / 100))
    return o
for k in ('road', 'walk', 'isw', 'grass', 'gard', 'flush'):
    for cx, cz, Q in AZ.get(k, []):
        for q in Q:
            r = [[(cx + x, cz + z) for x, z in ring(s)] for s in q]
            if len(r[0]) > 2 and min(p[0] for p in r[0]) < zb[2]: msk.append(Polygon(r[0], [h for h in r[1:] if len(h) > 2]).buffer(0))
for e in RJ['edges']:
    if min(p[0] for p in e['p']) / 10 < zb[2] and not e.get('br'): msk.append(LineString([(x / 10, z / 10) for x, z in e['p']]).buffer(e['w'] / 2, cap_style=2))
msk = unary_union(msk).buffer(.03); print('streets in the zone', round(msk.intersection(Z_).area)); Z_ = Z_.difference(msk).buffer(0)
# (beyond the game's own streets, by Jaffa and the port: OpenStreetMap's streets on their lines, each kind's width, with a pavement either side)
RW = dict(primary=8.5, secondary=8, tertiary=7.5, residential=7, unclassified=6.5, living_street=5.5, service=4.5)
osl = [(q, g) for q, g in seg if q['c'] in RW and (g.centroid.y > 1640 or g.centroid.y < -1462)]; OZ = unary_union([box(-3000, 1634, 900, 2990), box(-3000, -2720, 900, -1461)]).difference(msk)
asp = unary_union([g.buffer(RW[q['c']] / 2, cap_style=1) for q, g in osl]).buffer(2).buffer(-2).intersection(OZ); osw = unary_union([g.buffer(RW[q['c']] / 2 + 2.6, cap_style=2) for q, g in osl if q['c'] not in ('service', 'living_street')]).intersection(OZ).difference(asp)
Z_ = Z_.difference(asp).buffer(0)
FT = ('footway', 'path', 'pedestrian', 'steps', 'track', 'service'); bld = [(a, shp(a)) for a in S['osm'] if a['k'] == 'building']; BU = unary_union([g for _, g in bld])
ar = []; clean = lambda g, m=6: [q.simplify(.12) for q in polys(g.buffer(-.15).buffer(.15)) if q.area > m]
def area(k, g, m=6):
    for q in clean(g, m): ar.append([k, [[round(x * 10), round(z * 10)] for x, z in q.exterior.coords[:-1]], *[[[round(x * 10), round(z * 10)] for x, z in r.coords[:-1]] for r in q.interiors if Polygon(r).area > 3]])
OV = lambda a, b: Z_.intersection(box(-3000, a, 900, b))
area('r', asp, 20); area('c', osw.difference(Z_.buffer(.02)).difference(BU.buffer(.1)), 8)
# the middle: the grey stone with its circles, from the wall to the street
WT = unary_union([shp(a) for a in S['osm'] if a['k'] == 'water' and 'o' in a and shp(a).area > 150]).intersection(Z_).buffer(0); PO = unary_union([shp(a) for a in S['osm'] if a['c'] == 'swimming_pool' and 'o' in a]).intersection(Z_)
WT = WT.difference(PO.buffer(1)); area('q', WT, 100); area('b', PO, 20); Z_ = Z_.difference(WT).difference(PO)
area('p', OV(-790, 1040)); area('c', OV(1040, 1090))
# the cycle track, one line from the port to Jaffa: the municipality's own list of tracks (OpenStreetMap has none by the marina, at Gordon and along Charles Clore), and OpenStreetMap's line wherever it has one beside it
cyl = unary_union([g for q, g in seg if q['c'] == 'cycleway']); trk = []
for n in ('נמל ת"א מחבקוק עד שער ציון', 'טיילת 2397 מחבקוק  עד ככר אתרים', 'טיילת גורדון', 'בריכת גורדון', 'הרברט סמואל מבריכת גורדון עד גולדמן', "נחום גולדמן השלמת רצף צ'ארלס קלור", 'טיילת יפו'):
    P = next(b[3] for b in S['muni']['bike'] if b[0] == n); trk += P if P[0][1] < P[-1][1] else P[::-1]
trk = LineString(trk); L_ = []; k = 0
for i in range(int(trk.length / 4) + 1):
    p = trk.interpolate(i * 4); q = cyl.interpolate(cyl.project(p)); n = 1 if p.distance(q) < 11 else 0; k += max(-.2, min(.2, n - k)); q = q if n else p; L_.append((p.x + (q.x - p.x) * k, p.y + (q.y - p.y) * k))
for _ in range(6): L_ = [L_[0]] + [tuple((a[j] + 2 * b[j] + c[j]) / 4 for j in (0, 1)) for a, b, c in zip(L_, L_[1:], L_[2:])] + [L_[-1]]
# (the game's asphalt beside it is as wide as the street's lanes and parking need, and the lines are a metre or two off: where the track would lie on it, it keeps to its own pavement, up to 11 m toward the sea; only where it really crosses a street does it cross)
azp = lambda k: unary_union([Polygon(r[0], [h for h in r[1:] if len(h) > 2]).buffer(0) for cx, cz, Q in AZ.get(k, []) for q in Q for r in [[[(cx + x, cz + z) for x, z in ring(t)] for t in q]] if len(r[0]) > 2 and min(p[0] for p in r[0]) < zb[2]])
RDX = unary_union([azp('road').intersection(box(*zb))] + [LineString([(x / 10, z / 10) for x, z in e['p']]).buffer(e['w'] / 2, cap_style=2) for e in RJ['edges'] if min(p[0] for p in e['p']) / 10 < zb[2] and not e.get('br')]).buffer(0); prx = __import__('shapely.prepared', fromlist=['prep']).prep(RDX.buffer(1.6).union(BU.buffer(1.5)))
for turn in range(7):
    M_ = []
    for x, z in L_: M_.append((next((d / 2 for d in range(23) if not prx.contains(Point(x - d / 2, z)) and x - d / 2 > at(list(zip(wx, zs)), z) + 2.2), 0)))
    M_ = [max(M_[max(0, i - 2):i + 3]) for i in range(len(M_))]
    for _ in range(4): M_ = [(M_[max(0, i - 1)] + 2 * m + M_[min(len(M_) - 1, i + 1)]) / 4 for i, m in enumerate(M_)]
    L_ = [(x - m, z) for (x, z), m in zip(L_, M_)]
trk = LineString(L_); trk = LineString([trk.interpolate(i * 4) for i in range(int(trk.length / 4) + 1)]); tkb = trk.buffer(9)
cy = unary_union([trk.buffer(1.3, cap_style=2)] + [g.difference(tkb).buffer(1.3, cap_style=2) for q, g in seg if q['c'] == 'cycleway']).difference(RDX).difference(asp).difference(BU.buffer(.2))
print('cycle track', round(trk.length), 'm; on the paving', round(trk.intersection(Z_).length), '; in houses', round(trk.intersection(BU).length, 1), '; on asphalt', round(trk.intersection(RDX.union(asp)).length), '; drawn', round(trk.intersection(cy).length))
# Charles Clore: the wave mosaic along the sea, lawns, the paths between them, the round courts and the pools
clo = OV(1090, 2330); wav = band(wx, off(wx, 13), 1255, 2140).buffer(1.5).buffer(-1.5).intersection(Z_); R = lambda t, p, r: Point(*px('B', t, p)).buffer(r * .375, 24)
cir = {'t': [R(4, (355, 565), 70), R(6, (1315, 585), 32)], 'b': [R(5, (690, 880), 42), R(4, (753, 930 - 450), 18).intersection(Point(0, 0).buffer(.1)), R(5, (752, 930), 19)], 'c': [R(5, (865, 725), 32), R(7, (1500, 920), 40)]}
pc = ways(FT, 1090, 2330).intersection(clo).union(unary_union([q.buffer(5) for q in cir['t'][:1] + cir['b']])).union(unary_union(cir['c']))
allc = unary_union(cir['t'] + cir['b']); lots = unary_union([shp(a) for a in S['osm'] if a['c'] == 'parking' and 'o' in a]).intersection(Z_)
area('w', wav.difference(allc)); area('c', pc.difference(wav).difference(allc).difference(lots)); area('t', unary_union(cir['t'])); area('b', unary_union(cir['b'])); area('a', lots.difference(wav), 30)
area('g', clo.difference(wav).difference(pc).difference(allc).difference(lots).difference(BU.buffer(.5)), 12)
# the north: the plain paving from the marina to the port, the boards along the port's edge
nor = OV(-1010, -790); area('c', nor); por = OV(-2350, -1838); dk_ = band(wx, off(wx, 24), -2350, -1838).intersection(Z_); area('d', dk_.difference(lots)); area('c', por.difference(dk_).difference(lots))
hil = OV(-1838, -1010); st = band(wx, off(wx, 9), -1838, -1010).intersection(Z_); area('c', st)
area('y', cy.difference(allc), 8)
area('u', Polygon([(-568.8, -955), (-546.7, -955), (-557.3, -882), (-561, -847), (-591, -847), (-580.4, -907)]).difference(BU.buffer(.1)).difference(PO))      # (the marina's working yard: asphalt)
# (the blue courts by Hilton beach, and old Jaffa's lawns, car parks and courts, between its streets)
for t in (0, .27, .54, .81):
    A, B_, C_, D__ = (-405.6, -1334), (-400.6, -1337), (-392.8, -1325), (-398, -1321.4); f = lambda p, q, u: (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u); area('e', Polygon([f(A, D__, t), f(B_, C_, t), f(B_, C_, t + .19), f(A, D__, t + .19)]), 3)
JZ = box(-2320, 1650, -900, 2985).difference(Z_).difference(asp).difference(osw).difference(BU.buffer(.6)).difference(msk).difference(Polygon([(x, z) for x, z in zip(wx, zs)] + [(-9000, zs[-1]), (-9000, zs[0])]).buffer(1)).difference(Point(-2130, 2660).buffer(332))
luse = lambda *K: unary_union([shp(a) for a in S['osm'] if a['c'] in K and 'o' in a and a['k'] in ('land_use', 'land', 'infrastructure')]); FW = ways(FT, 1640, 2990)
jp = luse('parking').intersection(JZ); jc = luse('pitch').intersection(JZ); area('a', jp.difference(FW), 60); area('e', jc, 60)
area('g', luse('park', 'garden', 'meadow', 'grass', 'wood').intersection(JZ).difference(jp.buffer(.5)).difference(jc.buffer(.5)).difference(FW), 20); area('c', FW.intersection(JZ).intersection(luse('park', 'garden', 'meadow', 'grass', 'wood')), 10)
# the port's boards rise and fall in long low waves: heights every metre, across (24) and along, 2 cm a step
dm = dk_.difference(lots).difference(BU.buffer(1.2)).difference(asp.buffer(1)).buffer(0); DU = dict(z0=-2342, n=501, m=25, h='')
for j in range(DU['n']):
    z = DU['z0'] + j; w = at(list(zip(wx, zs)), z)
    for i in range(DU['m']):
        q = Point(w + i, z); t = min(1, max(0, (q.distance(dm.boundary) - 1.6) / 4.5)) if dm.contains(q) else 0
        DU['h'] += chr(48 + round(25 * t * t * (3 - 2 * t) * (.5 + .5 * math.sin(z * .40 + i * .13 + 1.4 * math.sin(z * .06))) ** 1.4 * (.55 + .45 * math.sin(z * .043 + 1))))
# (the ground behind the streets' pavements, "fill", ends where the paving here begins, and never lies over the sand: each piece cut, by its place in the file)
wst = Polygon([(wx[i] + .3, zs[i]) for i in range(NZ)] + [(-9000, zs[-1]), (-9000, zs[0])]).buffer(0); own = unary_union([Polygon([(x / 10, z / 10) for x, z in q[1]], [[(x / 10, z / 10) for x, z in h] for h in q[2:]]).buffer(.02) for q in ar] + [wst]); FX = {}
for i, (cx, cz, Q) in enumerate(AZ['fill']):
    for j, q in enumerate(Q):
        r = [[(cx + x, cz + z) for x, z in ring(s)] for s in q]; g = Polygon(r[0], [h for h in r[1:] if len(h) > 2]).buffer(0)
        if g.intersects(own) and g.intersection(own).area > .5: FX['%d_%d' % (i, j)] = [[[[round(x * 10), round(z * 10)] for x, z in k.coords[:-1]] for k in [c.exterior, *c.interiors]] for c in clean(g.difference(own), 2)]
print('fills cut', len(FX))
# ---- Independence Park on its cliff, and old Jaffa's hill: heights every 2.5 m (0.2 m a step) and what grows there
GR = []; S85 = ''.join(chr(c) for c in range(35, 127) if chr(c) not in '\\"')
def grid(x0, z0, x1, z1, d, H, K):
    nx, nz = int((x1 - x0) / d) + 1, int((z1 - z0) / d) + 1; h = []; k = []
    for j in range(nz):
        for i in range(nx): p = Point(x0 + i * d, z0 + j * d); v = max(0, H(p)); h.append(S85[min(90, round(v / .25))]); k.append(K(p) if v > .1 else '.')
    GR.append(dict(x0=x0, z0=z0, d=d, nx=nx, nz=nz, h=''.join(h), k=''.join(k)))
from shapely.prepared import prep
hp = hil.difference(st.buffer(1)); keep = hp.buffer(0).difference(unary_union([rd.buffer(9), BU.intersection(hp.buffer(30)).buffer(3), ways(('service', 'residential', 'unclassified', 'living_street'), -1838, -1010, 1.5)])); kb = keep.boundary; pk = prep(keep)
pw = prep(ways(('footway', 'path', 'pedestrian', 'steps', 'cycleway'), -1838, -1010, .4)); wl_ = LineString([(w + 9, z) for w, z in zip(wx, zs)]); sm = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t)))
def Hp(p):
    if not pk.contains(p) or p.y > -1015 or p.y < -1640: return 0
    e = p.distance(kb); return 11 * sm(p.distance(wl_) / 17) * sm(e / 26) * sm((-1012 - p.y) / 40) * sm((p.y + 1640) / 60)
grid(-480, -1660, -180, -1010, 2.5, Hp, lambda p: 'k' if p.distance(wl_) < 19 else 'c' if pw.contains(p) else 'g')
JC = Point(-2130, 2660); cl = LineString(list(zip(xs, zs)))
Hj = lambda p: 21 * sm((330 - JC.distance(p)) / 230) * sm((p.x - at(list(zip(xs, zs)), min(2995, p.y)) - 12) / 60)
grid(-2480, 2310, -1780, 2990, 10, Hj, lambda p: 'g' if (p.x > -2140 and p.y < 2640) else 'k')
def ground(x, z):
    for g in GR:
        i, j = round((x - g['x0']) / g['d']), round((z - g['z0']) / g['d'])
        if 0 <= i < g['nx'] and 0 <= j < g['nz']: return S85.index(g['h'][j * g['nx'] + i]) * .25
    return 0
# ---- rocks: the breakwaters, the park's rocky edge, the port's outer wall
rk = [q for a in S['osm'] if a['c'] in ('breakwater', 'groyne') for q in polys(shp(a) if 'o' in a or 'm' in a else shp(a).buffer(5))]
rk += polys(band(off(xs, -5), wx, 1170, 1800)); rk += polys(band(off(wx, -5), off(wx, -.4), 1800, 2320).buffer(0))
RK = [[[round(x * 10), round(z * 10)] for x, z in q.simplify(.5).exterior.coords[:-1]] for q in rk if q.area > 30]
# ---- the things, each [x, z, turn, ...] in decimetres and hundredths
I = {}; nrm = lambda z: (lambda i: math.atan2(-(zs[i + 2] - zs[i - 2]), -(wx[i + 2] - wx[i - 2])))(min(NZ - 3, max(2, round((z - Z0) / DZ))))   # (facing the sea, off the wall)
CLR = dict(hex=2.6, pergola=4, food=3.2, bikes=2.6, kiosk=4, gym=4, play=6, tent=2.5)       # (how far a thing stands from the cycle track's middle: one nearer steps aside)
RDA = __import__('shapely.prepared', fromlist=['prep']).prep(RDX.union(asp).buffer(.4))
def put(n, x, z, a=0, *r):
    p = Point(x, z); m = CLR.get(n, 1.95); q = trk.distance(p)
    if q < m and n not in ('lampP',):
        c = trk.interpolate(trk.project(p)); e = trk.interpolate(trk.project(p) + .5); u, v = (x - c.x, z - c.y) if q > .05 else (c.y - e.y, e.x - c.x); l = math.hypot(u, v) or 1; x, z = c.x + u / l * m, c.y + v / l * m
        if RDA.contains(Point(x, z)): x, z = 2 * c.x - x, 2 * c.y - z
        if RDA.contains(Point(x, z)): return      # (no room beside the track there)
    I.setdefault(n, []).append([round(x * 10), round(z * 10), round(a * 100), *r])
sea = lambda z: math.atan2(-1, 0) + 0; along = lambda z: (lambda i: math.atan2(wx[i + 2] - wx[i - 2], zs[i + 2] - zs[i - 2]))(min(NZ - 3, max(2, round((z - Z0) / DZ))))
for s, t, L in RD.PERGOLA:
    for p in L: x, z = px(s, t, p); put('pergola', x, z, along(z))
for s, t, L in RD.HEX:
    for a, b, n in L:
        a, b = px(s, t, a), px(s, t, b); ln = math.dist(a, b)
        for i in range(n):
            f = i / max(1, n - 1); sd = 1.1 * (-1) ** i if n > 2 else 0; put('hex', a[0] + (b[0] - a[0]) * f + sd, a[1] + (b[1] - a[1]) * f, .3)
for s, t, L in RD.SAIL:
    for x, z, n in L: x, z = px(s, t, (x, z)); put('sail', x, z, along(z), n)
for s, t, L in RD.GUARD:
    for p in L: x, z = px(s, t, p); put('guard', x, z, along(z))
for s, t, L in RD.FOOD:
    for x, z, n in L:
        x, z = px(s, t, (x, z)); a = along(z); c, q = math.cos(a), math.sin(a)
        for i in range(n): u, v = (i % 3 - 1) * 5.3, (i // 3 - (n // 3 - 1) / 2) * 5.3; put('food', x + u * c + v * q, z - u * q + v * c, a, i)
for s, t, L in RD.BEDS:
    for Q, col in L:
        a, b, c, d = [px(s, t, p) for p in Q]; nu, nv = max(1, round(math.dist(a, b) / 4.2)), max(1, round(math.dist(a, d) / 3.1))
        for i in range(nu):
            for j in range(nv):
                u, v = (i + .5) / nu, (j + .5) / nv; f = lambda k: (a[k] * (1 - u) + b[k] * u) * (1 - v) + (d[k] * (1 - u) + c[k] * u) * v
                put('bed', f(0), f(1), math.atan2(-(b[1] - a[1]), b[0] - a[0]) if 0 else along(f(1)), 'wbp'.index(col))
for s, t, L in RD.DECK:
    for x, z, a, b, r, sh in L:
        for q in sh:
            q = px(s, t, q)
            for k in range(4): put('disc', q[0] + 1.75 * math.cos(k * 1.7), q[1] + 1.75 * math.sin(k * 1.7), 0, k)
# (the pools' white square shades, in rows round each pool)
for q in polys(PO):
    if q.area < 200 or q.centroid.y > 1000: continue
    for d in (3.2, 7.0):
        r = q.buffer(d, join_style=2).exterior; n = int(r.length / 4.3)
        for k in range(n):
            c = r.interpolate(k * r.length / n)
            if BU.distance(c) > 2.2 and Z_.contains(c): put('disc', c.x, c.y, 0, 0)
for s, t, L in RD.SHADE:
    for p in L:
        q = px(s, t, p)
        for k in range(3): put('disc', q[0] + 1.8 * math.cos(k * 2.1), q[1] + 1.8 * math.sin(k * 2.1), 0, k)
ZW = Z_.buffer(4); rdb = rd.buffer(7); inz = lambda x, z: ZW.contains(Point(x, z)) or (at(list(zip(xs, zs)), z) or 0) < x < (at(wl, z) or -9e9)
TK = lambda n: 'W' if 'ושינגטוני' in n or 'וושינגטוני' in n else 'D' if 'תמר' in n or 'דקל' in n else 'T' if 'אשל' in n else 'O'
for x, z, n in S['muni']['trees']:
    k = TK(n)
    if not inz(x, z) and not (k == 'W' and Z_.distance(Point(x, z)) < 24): continue
    if BU.distance(Point(x, z)) < .8: continue
    put('tree' + k, x, z, (x * 7.3 + z * 3.1) % 6.28, round(ground(x, z) * 10))
Lp = []
for x, z, n in S['muni']['poles']:
    if 'קיר' in n or 'שקוע' in n or 'רצפה' in n or not inz(x, z) or rdb.contains(Point(x, z)) or BU.distance(Point(x, z)) < .6 or any(math.hypot(x - a, z - b) < 7 for a, b in Lp): continue
    Lp.append((x, z)); put('lamp', x, z, along(z), round(ground(x, z) * 10))
def spread(n, step, dx, zone, ph=0, turn=0, zz=None):
    z = zone[0] + ph
    while z < zone[1]:
        x = (at(list(zip(wx, zs)), z)) + dx; e = at(list(zip(ex, zs)), z); q = Point(x, z)
        if x < e - 5 and not rdb.contains(q) and BU.distance(q) > 1.5 and all(math.hypot(x - o[0] / 10, z - o[1] / 10) > 8.5 for o in I.get('pergola', [])): put(n, x, z, along(z) + turn, round(ground(x, z) * 10))
        z += step
for zone in ((-780, 1050), (1260, 2120), (-1620, -1020), (-2300, -1850)): spread('bench', 17, 4.2, zone, 3, math.pi); spread('bin', 55, 6.5, zone, 9)
spread('shower', 95, -1.6, (-770, 1040), 30); spread('shower', 120, -1.6, (-1500, -1050), 30); spread('shower', 100, -2, (1820, 1960), 10); spread('cabin', 260, -4.5, (-700, 1000), 70)
for z in range(-2325, -1850, 21):      # (the port's own lamps, in no list: one row along the deck)
    x = at(list(zip(wx, zs)), z) + 8
    if all(math.hypot(x - a, z - b) > 13 for a, b in Lp) and BU.distance(Point(x, z)) > 1 and Z_.contains(Point(x, z)): put('lamp', x, z, along(z), 0)
# (the marina, read from the aerial picture: lamps and benches along its quay and its paved walk, boats laid up in the yard; the shades over Clore's playgrounds; its row of posts and cables, whose place is estimated)
for a, b, st, bn in [((-573, -951), (-589, -852), 20, 0), ((-546, -949), (-551.5, -893), 18, 1)]:
    L = LineString([a, b])
    for k in range(int(L.length / st) + 1):
        c = L.interpolate(k * st)
        if BU.distance(c) > .8 and all(math.hypot(c.x - u, c.y - v) > 11 for u, v in Lp): put('lamp', c.x, c.y, math.atan2(b[0] - a[0], b[1] - a[1]), 0)
        c = L.interpolate(min(L.length, k * st + st / 2))
        if BU.distance(c) > 1: put('bench', c.x, c.y, math.atan2(b[0] - a[0], b[1] - a[1]) + math.pi * bn, 0)
for x, z, k in [(-568.8, -878.7, 2), (-569.8, -872.3, 1), (-570.8, -866, 2), (-573, -858.8, 1), (-575, -851, 2)]: put('dry', x, z, 1.35, k)
for x, z in [(-1201, 1332.6), (-1206.8, 1507)]: put('play', x, z, .4)
put('cabl', -1248.6, 1671, 2.72)
# (Hilton beach's own cloth shades, brought by the bathers: [x, z, colour] in the aerial picture's pixels, 0.2 m each)
for x, z, k in [(513, 495, 0), (511, 523, 2), (476, 545, 3), (509, 556, 0), (501, 582, 1), (478, 627, 3), (446, 703, 0), (455, 739, 1), (553, 408, 3), (349, 11, 1), (422, 72, 2), (335, 52, 0), (478, 232, 0)]:
    x, z = -520 + x * .2, -1350 + z * .2; put('tent', x, z, along(z) + .2 * ((x * 7) % 1), k)
for x, z, n in S['muni']['water']:
    if inz(x, z): put('tap', x, z, along(z))
for x, z, n in S['muni']['fitness']:
    if inz(x, z): put('gym', x, z, along(z))
for x, z, n in S['muni']['telofun']:
    if inz(x, z) or Z_.distance(Point(x, z)) < 5: put('bikes', x, z, along(z))
for x, z, n in S['muni']['sport']:
    if at(wl, z) and x < at(wl, z) - 3 and ('עף' in n or 'חול' in n or 'וולי' in n): put('volley', x, z, along(z)); put('volley', x + 3, z + 19, along(z))
for x, z, n in S['muni']['toilets']:
    if inz(x, z) and BU.distance(Point(x, z)) > 1: put('kiosk', x, z, along(z))
# the wall's steps down to the sand (the middle), or a rail along it
dk = unary_union([Point(*px(s, t, (x, z))).buffer(max(a, b) * (.2667 if s == 'A' else .375) + 5) for s, t, L in RD.DECK for x, z, a, b, r, sh in L]); edge = []
for i in range(NZ - 1):
    z = zs[i] + 2.5; q = Point((wx[i] + wx[i + 1]) / 2, z); w = wx[i] - xs[i]
    edge.append('r' if dk.contains(q) else 's' if -785 < z < 1050 and w > 12 else 'b' if -1010 < z < -785 else 'r' if -2350 < z < -1838 or -1500 < z < -1010 else 'w' if z < 1090 and z > -1838 else '.')
# (the cycle track's broken white middle line, 1.2 m of every 3.6)
DS = []; dz_ = cy.difference(allc)
for i in range(int(trk.length / 3.6)):
    a, b = trk.interpolate(i * 3.6 + .6), trk.interpolate(i * 3.6 + 1.8)
    if dz_.contains(a) and dz_.contains(b): DS.append([round(v * 100) for v in (a.x, a.y, b.x, b.y)])
# (houses of the map that stand where the decks, the shades and the lifeguards are: the models here take their place)
hide = []
for f in sorted(os.listdir(os.path.join(D, '../../city/assets/tlv/'))):
    if f.startswith('t_') and not f.endswith('b.json.txt'):
        for b in json.load(open(os.path.join(D, '../../city/assets/tlv/', f)))['buildings']:
            c = Polygon([(x / 10, z / 10) for x, z in b['o']]).centroid
            if -560 < c.y < 1040 and at(list(zip(xs, zs)), c.y) < c.x < at(list(zip(ex, zs)), c.y) - 10 and b['h'] < 10.6: hide.append(b['id'])
# ---- the houses outside the game's map: tiles of their own, as the map's
O = os.path.join(D, '../../city/assets/tlv/'); IX = json.load(open(O + 'index.json.txt')); IX['tiles'] = [t for t in IX['tiles'] if not t.get('bch')]; have = set()
for f in os.listdir(O):
    if f.startswith('t_') and f.endswith('b.json.txt'): os.remove(O + f)
for t in IX['tiles']:
    if t['f'].startswith('t_'): have |= {b['id'] for b in json.load(open(O + t['f'] + '.json.txt'))['buildings']}
T = {}; nb = 0
for a, g in bld:
    c = g.centroid; i = (a['id'] or 'm%d_%d' % (c.x, c.y)).split('@')[0]
    if -1455 < c.y < 1630 and c.x > IX['bbox']['x0'] + 4 or i in have or g.area < 14 or c.y > 2990: continue
    if c.y < -2350 and c.x < -100: continue
    for q in polys(g)[:1]:
        o = [[round(x * 10), round(z * 10)] for x, z in q.simplify(.35).exterior.coords[:-1]]
        if len(o) < 3: continue
        if sum(o[k - 1][0] * o[k][1] - o[k][0] * o[k - 1][1] for k in range(len(o))) > 0: o.reverse()
        port = c.y < -1838; lv = a['fl'] or (1 if q.area < 60 else 2 if port else 3 if c.y > 2200 and q.area > 150 else 2); h = a['ht'] or (lv * 3 + 1 if not port else 7.5 if q.area > 300 else 4.5); b0 = math.floor(min(ground(*p) for p in q.exterior.coords) * 10) / 10
        k = 't_%d_%db' % (math.floor(c.x / 250), math.floor(c.y / 250)); T.setdefault(k, []).append(dict(id=i, o=o, h=round(b0 + h, 1), base=0, kind=a['c'] or ('warehouse' if port else 'yes'), lv=int(lv + b0 / 3))); nb += 1
for k, L in T.items():
    i, j = map(int, k[2:-1].split('_')); json.dump(dict(attribution='(c) OpenStreetMap contributors (ODbL)', i=i, j=j, size=250, x0=i * 250, z0=j * 250, buildings=L, trees=[], poi=[]), open(O + k + '.json.txt', 'w'), ensure_ascii=False, separators=(',', ':'))
    IX['tiles'].append(dict(f=k, i=i, j=j, s=250, n=len(L), hmax=max(b['h'] for b in L), bch=1))
json.dump(IX, open(O + 'index.json.txt', 'w'), ensure_ascii=False, separators=(',', ':'))
# ---- the front row's terraces: every house of 17 m and more by the promenade, its walls to the sea and beside it, storey by storey (their depth and
# rhythm are as on the photographs, not measured; which wall has them is a guess by the house's id)
import zlib
FR = {}; LMH = set(json.load(open(O + 'lm.json.txt')).get('hide', []))
for f in sorted(os.listdir(O)):
    if not (f.startswith('t_') and f.endswith('.json.txt')): continue
    for b in json.load(open(O + f))['buildings']:
        q = Polygon([(x / 10, z / 10) for x, z in b['o']]).buffer(0)
        if q.is_empty or b['h'] < 9 or b['id'] in FR or not -1500 < q.centroid.y < 2250: continue
        if -65 < q.centroid.x - at(list(zip(ex, zs)), q.centroid.y) < 78: FR[b['id']] = (b, max(polys(q), key=lambda g: g.area))
TE = []
for i, (b, q) in FR.items():
    h, lv, sd = b['h'], b.get('lv'), zlib.crc32(i.encode()) % 1000 / 1000
    if h < 17 or i in LMH or b.get('roofOnly') or sd > .86 or q.area < 90: continue
    t1 = h > 31 or b.get('kind') in ('office', 'commercial', 'hotel'); fl = lv or max(1, round((h - 1) / (3.4 if t1 else 3))); fh = (h - (.4 if t1 else .9)) / fl
    if not 2.6 <= fh <= 4.6: continue
    c = [p for p in q.simplify(.4).exterior.coords[:-1]]
    if sum(c[k - 1][0] * c[k][1] - c[k][0] * c[k - 1][1] for k in range(len(c))) < 0: c.reverse()
    for k in range(len(c)):
        (x0, z0), (x1, z1) = c[k], c[(k + 1) % len(c)]; L = math.hypot(x1 - x0, z1 - z0)
        if L < 4.2: continue
        ux, uz = (x1 - x0) / L, (z1 - z0) / L; nx, nz = uz, -ux
        if q.contains(Point((x0 + x1) / 2 + nx * .3, (z0 + z1) / 2 + nz * .3)): nx, nz = -nx, -nz
        if nx > .45 or abs(nx) <= .45 and (zlib.crc32((i + str(k)).encode()) % 100 > 55): continue
        w = Polygon([(x0 + ux + nx * .2, z0 + uz + nz * .2), (x1 - ux + nx * .2, z1 - uz + nz * .2), (x1 - ux + nx * 1.6, z1 - uz + nz * 1.6), (x0 + ux + nx * 1.6, z0 + uz + nz * 1.6)])
        lo = max([o['h'] for j, (o, r) in FR.items() if j != i and r.intersects(w)] + [b.get('base', 0) or 0])      # (over the neighbours)
        s = 1 if nx * -uz + nz * ux > 0 else 0
        TE.append([round(v * 10) for v in ((x0, z0, x1, z1) if s else (x1, z1, x0, z0))] + [round((b.get('base', 0) or 0) * 10), round(fh * 1000), fl, max(1, math.ceil((lo - (b.get('base', 0) or 0)) / fh + .05)), round(sd * 1000)])
# (the tall palms in their row along the promenade, where no map has them: every 9 m, as on the photographs)
from shapely.strtree import STRtree
hw = [(q[0] / 10, q[1] / 10) for q in I['treeW']]; ho = [g for _, g in FR.values()]
for z in range(-560, 1010, 9):
    x = at(list(zip(ex, zs)), z) - 2.4
    if min(math.hypot(x - u, z - v) for u, v in hw) > 6.5 and not any(g.distance(Point(x, z)) < 3 for g in ho): put('treeW', x, z, (z * 37 % 628) / 100, 100)
d = lambda A: [round(v * 10) for v in A]
B = dict(attribution='(c) OpenStreetMap contributors (ODbL); Tel Aviv-Yafo municipality open data', z0=Z0, dz=DZ, x=d(xs), w=d(wx), e=d(ex), edge=''.join(edge), areas=ar, rocks=RK, grids=GR, items=I, trk=[[round(x * 10), round(z * 10)] for x, z in trk.coords], terr=TE, hide=hide, fx=FX, dune=DU, dash=DS, port=[[[round(x * 10), round(z * 10)] for x, z in q.simplify(.5).buffer(.6, join_style=2).exterior.coords[:-1]] for _, g in bld for q in polys(g) if g.centroid.y < -1840 and g.centroid.x < at(list(zip(wx, zs)), max(-2350, g.centroid.y)) + 90])
json.dump(B, open(O + 'beach.json.txt', 'w'), ensure_ascii=False, separators=(',', ':'))
print('terraces', len(TE), 'palms', len(I['treeW']), 'areas', len(ar), 'rocks', len(RK), round(sum(q.area for q in rk)), 'houses', nb, 'tiles', len(T), {k: len(v) for k, v in I.items()}, os.path.getsize(O + 'beach.json.txt'))

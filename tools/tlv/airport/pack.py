#!/usr/bin/env python3
"""The airport's area for the game: city/assets/airport/index.json.txt and a file for each square of 500 m, c_I_J.txt (base64 of gzip:
a JSON head, then arrays, each coordinate as the difference from the one before it). Houses: OpenStreetMap's outlines; the height
from the tags (height, building:levels), else from the surface model less the ground (Copernicus), else from the neighbours."""
import base64, collections as C, gzip, json, math, os, pickle, sys
import numpy as np, shapely
from multiprocessing import Pool
from scipy import ndimage as nd
from shapely.geometry import LineString, Point, Polygon, box
import ap, net, surf
CELL = 500
FLAT = {'asph', 'walk', 'kerb', 'lot', 'dirt', 'verge', 'green', 'deckr', 'apron', 'rwy', 'taxi', 'shd'}                            # (what one stands on)
def houses(all_=False):
    import glob
    R = ap.region()[1]; shapely.prepare(R); dsm = np.load(os.path.join(ap.RAW, 'dsm.npy')); E0 = json.load(open(os.path.join(ap.RAW, 'dtm.json')))['E0']; D = np.load(os.path.join(ap.RAW, 'dtm.npy')) + E0
    at = lambda A, X, o=1: nd.map_coordinates(A, [(X[:, 1] - ap.GZ0) / 10, (X[:, 0] - ap.GX0) / 10], order=o, mode='nearest'); old = []
    for f in glob.glob(os.path.join(ap.ROOT, 'city/assets/tlv/t_*.json.txt')) + ['azt']:
        J = [json.load(open(f))] if f != 'azt' else [json.loads(v) for v in json.load(open(os.path.join(ap.ROOT, 'city/assets/tlv/azt.json.txt'))).values()]
        for t in J: old += [Polygon([(x / 10, z / 10) for x, z in q['o']]).buffer(0) for q in t['buildings'] if max(p[1] for p in q['o']) > 16000]
    from blds import T3; GT = shapely.STRtree([Point(q['x'], q['z']) for q in json.load(open(os.path.join(ap.OUT, 'parking.json.txt')))['gates'] if q['ty'] == 'bar']); FE = ap.region()[0]; shapely.prepare(FE)
    PW = ap.parkways(1.45); OT = shapely.STRtree(old); E = ap.raw('net'); roads = shapely.STRtree([LineString(e['P']) for e in E]); parts = shapely.STRtree([g for r, g in ap.layer('building_part')]); BP = ap.layer('building_part'); skip = {} if all_ else model_sites(); O = []; n = C.Counter()
    for r, g in ap.layer('building'):
        g = g.buffer(0); c = g.representative_point() if not g.is_empty else Point(0, 0)
        if g.is_empty or not R.contains(c) or g.area < 12 or OT.query(c, 'intersects').size: continue
        if GT.query(g, 'contains').size: n['a roof over barriers'] += 1; continue      # (drawn by city/airport/parking.js, with the barriers)
        bad = 0
        for k in roads.query(g, 'dwithin', 1.2):                            # (a house on a road: not built, unless the road goes through or under it)
            e = E[k]
            if e['k'] != 'rail' and e['c'] not in ('service', 'track') and not e['tn'] and not e['br'] and LineString(e['P']).intersection(g).length > 2: bad = 1
        if bad and not (all_ or 'ap' + r['id'][:10] in skip): n['on a road'] += 1; continue
        if g.area < 400 and r['id'][:5] not in T3 and PW.query(g, 'intersects').size:      # (a booth or a shed that juts into a car park's way: cut back from it)
            f = g.difference(shapely.union_all(PW.geometries[PW.query(g, 'intersects')])); f = max(getattr(f, 'geoms', [f]), key=lambda q: q.area, default=f); n['off a car park\'s way'] += 1
            if f.area < 8: continue
            g = f
        if not (r['id'][:5] in T3 or FE.contains(c)):                               # (the footprints, many of them traced by a machine, overlap narrow streets by a metre or two: cut back to the kerb)
            q = [roads.geometries[k].buffer(E[k]['w'] / 2 + E[k]['sh'][1] + .5, cap_style='flat') for k in roads.query(g, 'dwithin', 9) if E[k]['k'] != 'rail' and not (E[k]['tn'] or E[k]['br'] or E[k]['lay']) and E[k]['c'] not in ('service', 'track')]
            if q:
                f = g.difference(shapely.union_all(q))
                if f.area < g.area - .5:
                    f = max(getattr(f, 'geoms', [f]), key=lambda q: q.area, default=f); f = f.buffer(-.8, join_style='mitre').buffer(.8, join_style='mitre') if not f.is_empty else f; f = max(getattr(f, 'geoms', [f]), key=lambda q: q.area) if not f.is_empty else f
                    if f.area < max(12, g.area * .45): n['mostly on a road'] += 1; continue
                    n['cut back'] += 1; g = f
        t = ap.tags(r); cl = r['class'] or r['subtype'] or 'yes'; h = r['height'] or net.num(t.get('height')); lv = r['num_floors'] or net.num(t.get('building:levels')); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area).simplify(.25)
        if h: n['height tag'] += 1
        elif lv: n['levels'] += 1; h = lv * 3.1 + 1
        else:
            n['surface model'] += 1; X = np.array(shapely.get_coordinates(shapely.segmentize(g, 8))); X = np.vstack([X, c.coords[0]]); h = float(np.percentile(at(dsm, X) - at(D, X), 80)); a = g.area
            h *= 1.25 if a < 900 else 1.05; h = min(max(h, 3.2 if a < 60 else 4), 9.5 if a < 260 else 14 if a < 420 else 34 if a < 1500 else 20)
        hh = at(D, np.array(g.exterior.coords)) - E0; G = float(np.min(hh)); O.append(dict(g=g, h=round(float(h), 1), lv=int(lv) if lv else 0, kind=cl, G=G, id='ap' + r['id'][:10], name=(r['names'] or {}).get('primary'), base=net.num(t.get('min_height'), 0) or 0, gh=2 if t.get('amenity') == 'fuel' else skip.get('ap' + r['id'][:10], 0), roof=t.get('roof:shape'), col=t.get('building:colour'), ro=cl == 'roof'))
    # a house the map calls only 'yes': by the ground it stands on, so an industrial area has no blocks of flats with shops
    F = ap.region()[0].buffer(150); Z = [(('yard' if r['class'] in ('industrial', 'railway', 'quarry', 'construction', 'depot', 'landfill') else 'trade' if r['class'] in ('commercial', 'retail') else 'farm'), g.buffer(0)) for r, g in ap.layer('land_use') if r['class'] in ('industrial', 'railway', 'quarry', 'construction', 'depot', 'landfill', 'commercial', 'retail', 'farmland', 'farmyard', 'orchard', 'greenhouse_horticulture', 'animal_keeping')]; ZT = shapely.STRtree([g for _, g in Z]); nz = C.Counter()
    for h in O:
        if h['kind'] not in ('yes', 'building'): continue
        p = h['g'].representative_point(); z = {Z[q][0] for q in ZT.query(p, 'intersects')}; a = h['g'].area; k = None
        if F.contains(p): k = 'office' if a < 400 or h['h'] > 9 else 'hangar'
        elif 'yard' in z: k = 'industrial' if h['h'] < 13 or a > 1500 else 'office'
        elif 'trade' in z: k = 'office' if h['h'] > 7 and a < 2500 else 'warehouse'
        elif 'farm' in z and (a > 180 or 'yes' == h['kind'] and h['h'] < 4.5): k = 'barn'
        if k: h['kind'] = k; nz[k] += 1
    print('houses', len(O), dict(n), dict(nz)); return O
def model_sites():                                                          # (where the Blender models stand: the map's own blocks there are not drawn)
    f = os.path.join(ap.RAW, 'blds.json'); return {b['id']: 2 if b['k'] in ('canopy', 'ramp', 'gate', 'garage') else 1 for b in json.load(open(f))} if os.path.exists(f) else {}
def colour():                                                               # the ground's colours from Sentinel-2, spring and summer; roofs and roads smoothed out of them
    o = []; from affine import Affine; import rasterio.features as rf; W = None; rd = [LineString(e['P']).buffer(e['w'] / 2 + 1) for e in ap.raw('net') if e['k'] not in ('service', 'local') or e['br']]
    for n in ('mar', 'aug'):
        a = np.load(os.path.join(ap.RAW, f's2_{n}.npy')).astype(np.float32); 
        if W is None: W = 1. - np.clip(nd.uniform_filter(rf.rasterize([(g, 1) for g in [b['g'] for b in houses()] + rd if not g.is_empty], out_shape=(a.shape[0] * 5, a.shape[1] * 5), transform=Affine(2, 0, ap.GX0, 0, 2, ap.GZ0)).astype(np.float32), 9)[2::5, 2::5] * 1.6, 0, .995)
        b1, b2 = ((nd.gaussian_filter(W, s), [nd.gaussian_filter(a[..., k] * W, s) for k in range(3)]) for s in (.7, 4)); t = np.clip(b1[0] / .35, 0, 1); a = np.stack([t * b1[1][k] / np.maximum(b1[0], 1e-4) + (1 - t) * b2[1][k] / np.maximum(b2[0], 1e-4) for k in range(3)], 2); l = a.mean(-1, keepdims=True); a = a * np.minimum(1, (168 + .25 * (l - 168)) / np.maximum(l, 1))      # (roofs and roads are left out and filled from the ground beside them; and no ground is as white as a bright roof)
        o.append(np.pad(a, ((0, 1), (0, 1), (0, 0)), 'edge'))
    return o
def q16(a, s): return np.round(np.asarray(a) * s).astype(np.int64)
def enc(a, t): d = np.diff(np.asarray(a, np.int64), prepend=0); return d.astype(t, casting='unsafe').tobytes()      # (differences, wrapping round)
def one(a):
    I, J, H, EL = a; c = pickle.load(open(os.path.join(ap.RAW, 'cells', f'{I}_{J}.pkl'), 'rb')); x0, z0 = I * CELL, J * CELL; head = dict(g={}, e=EL[0], n=EL[1], b=H); body = []
    for k, (V, F, X) in sorted(c['mesh'].items()):
        V = np.asarray(V)
        if k == 'paint' and len(F): F = np.array(F); a, b, d = (V[F[:, q]][:, [0, 2]] for q in range(3)); cr = (b[:, 0] - a[:, 0]) * (d[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (d[:, 0] - a[:, 0]); F[cr > 0] = F[cr > 0][:, ::-1]     # (every line faces up)
        u, inv = np.unique(np.c_[q16(V[:, 0] - x0, 100), q16(V[:, 2] - z0, 100), q16(V[:, 1], 100)] if X is None else np.c_[q16(V[:, 0] - x0, 100), q16(V[:, 2] - z0, 100), q16(V[:, 1], 100), q16(X, 100 if k == 'track' else 1)], axis=0, return_inverse=True); F = inv.ravel()[F]
        F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; order = np.full(len(u), -1); f = F.ravel(); _, first = np.unique(f, return_index=True); used = f[np.sort(first)]; order[used] = np.arange(len(used)); u = u[used]; F = order[F]; nx = u.shape[1] - 3
        big = len(u) > 65535; head['g'][k] = [len(u), len(F), nx, int(big)]; u[:, 0] = np.clip(u[:, 0], -6000, 59000) + 6000; u[:, 1] = np.clip(u[:, 1], -6000, 59000) + 6000
        body += [enc(u[:, 0], np.uint16), enc(u[:, 1], np.uint16), enc(u[:, 2], np.int16)] + [enc(u[:, 3 + q] % 65536, np.uint16) for q in range(nx)] + [enc(F.ravel(), np.uint32 if big else np.uint16)]
        for q in range(len(body)): body[q] += b'\0' * (-len(body[q]) % 4)
    T = c['terr']; body.append(enc(q16(T, 100).ravel(), np.int16) + b'\0\0'); iz, ix = (z0 - ap.GZ0) // 10, (x0 - ap.GX0) // 10
    for a_, st in ((MAR, 1), (AUG, 1)): W = a_[max(iz, 0):iz + 51:st, max(ix, 0):ix + 51:st]; W = np.pad(W, ((0, 51 - W.shape[0]), (0, 51 - W.shape[1]), (0, 0)), 'edge'); W = np.clip(W / 4, 0, 63).astype(np.int64); body += [enc(W[..., k].ravel(), np.uint8) + b'\0\0\0' for k in range(3)]
    wl = []; pier = []; rail = []
    own = {k: list(L) for k, L in PR.get((I, J), {}).items()}
    for p in c['props']:
        if p[0] == 'plant': own.setdefault(p[1], []).append(tuple(p[2:])); continue
        if p[0] == 'wall': _, X, y, h = p; S = LineString(np.c_[X, np.broadcast_to(y, len(X))]).simplify(.15).coords; wl.append([round(float(h), 2)] + [round(float(v), 1) for q in S for v in (q[0] - x0, q[1] - z0, q[2])])
        elif p[0] == 'pier': pier.append([round(float(v), 1) for v in (*(np.mean(p[1], 0) - [x0, z0]), p[2], p[3])])
        elif p[0] == 'rail': S = LineString(np.c_[p[1], p[2]]).simplify(.3).coords; rail.append([round(float(v), 1) for q in S for v in (q[0] - x0, q[1] - z0, q[2])])
    head['p'] = props(own, x0, z0); head['w'] = wl; head['pi'] = pier; head['ra'] = rail; h = json.dumps(head, ensure_ascii=False, separators=(',', ':')).encode(); h += b' ' * (-(len(h)) % 4); B = np.array([len(h)], np.uint32).tobytes() + h + b''.join(body); z = base64.b64encode(gzip.compress(B, 9, mtime=0)); open(os.path.join(ap.OUT, f'c_{I}_{J}.txt'), 'wb').write(z); return len(z)
E0_ = [0]; PR = {}
def props(p, x0, z0):                                                       # (decimetres from the square's corner; heights in decimetres; angles in hundredths)
    d = lambda v, o=0: int(round((v - o) * 10)); o = {}
    for k, L in p.items():
        if k == 'tree': o[k] = [q for t in range(9) for q in [[v for a in sorted([d(x, x0), d(z, z0)] for x, z, u in L if u == t) for v in a]]]
        elif k == 'extra': o[k] = [[n, d(x, x0), d(z, z0), None if y is None else d(y), round(a * 100), s] for x, z, n, y, a, s in L]
        elif k == 'scrub': o[k] = [[v for x, z, u in L if u == t for v in (d(x, x0), d(z, z0))] for t in (0, 1)]
        elif k == 'bay': o[k] = [v for x, z, a, c in L for v in (d(x, x0), d(z, z0), round(a * 100), c)]
        elif k == 'al': o[k] = [v for x, z, c, h in L for v in (d(x, x0), d(z, z0), c)]
        elif k == 'fence': o[k] = [v for x, z, y, a, c, b, h, t in L for v in (d(x, x0), d(z, z0), d(y), d(a, x0), d(c, z0), d(b), d(h), t)]
        elif k == 'wire': o[k] = [v for x, z, y, a, c, b, n, h0, h1 in L for v in (d(x, x0), d(z, z0), d(y), d(a, x0), d(c, z0), d(b), n, round(h0 * 100), round(h1 * 100))]
        elif k in ('stand', 'rstand', 'as'): o[k] = [[d(x, x0), d(z, z0), round(a * 100), *(v if k == 'as' else [v[0], d(v[1], x0), d(v[2], z0)] if k == 'stand' else [])] for x, z, a, *v in L]
        else: o[k] = [[d(x, x0), d(z, z0), d(y), round(a * 100), *v] for x, z, y, a, *v in L]
    return o
def edges():                                                                # the net for the traffic: by the square of an edge's middle
    E = ap.raw('net'); N = surf.Net(); ids = {}; num = lambda n: int(n[4:]) if n.startswith('city') else ids.setdefault(n, 3000 + len(ids)); O = C.defaultdict(lambda: ([], {})); rl = []
    for k, e in enumerate(N.E):
        if e['kind'] != 'road': continue
        P = np.c_[e['P'], e['y']]; L = e['line'].length; S = LineString(P * [1, 1, 3]).simplify(.08).coords; s = []
        for n, z in ((e['i'], 0), (e['j'], -1)):
            X = [(N.E[q], w) for q, w in N.at[n] if N.E[q]['kind'] == 'road' and q != k]; u = e['P'][1 if z == 0 else -2] - e['P'][z]; u = u / (np.hypot(*u) + 1e-9); r = .3
            if len(X) >= 2:
                r = .6
                for f, w in X:
                    v = f['P'][1 if w == 0 else -2] - f['P'][0 if w == 0 else -1]; v = v / (np.hypot(*v) + 1e-9); sn = abs(u[0] * v[1] - u[1] * v[0])
                    if sn > .5: r = max(r, f['hw'] + 2)
            s.append(min(r, L / 2 - .01))
        m = e['line'].interpolate(.5, normalized=True); c = (int(m.x // CELL), int(m.y // CELL)); a, b = num(e['i']), num(e['j']); B = O[c]
        d = dict(k=k, a=a, b=b, p=[round(float(v), 1 if i % 3 < 2 else 2) for q in S for i, v in enumerate((q[0], q[1], q[2] / 3))], lf=e['lf'], lb=e['lb'], lw=e['lw'], t=e['type'], v=int(e['v']), s0=round(s[0], 1), s1=round(L - s[1], 1), o=e['one'])
        if e['name']: d['n'] = e['name']
        if e['lev']: d['lv'] = e['lev']
        if e['sh'] != (0, 0): d['sh'] = e['sh']
        if e.get('walk'): d['wk'] = e['walk']
        if e['c'] in ('service', 'track'): d['nt'] = 1
        B[0].append(d)
        for n, i in ((e['i'], a), (e['j'], b)): p = N.nodes[n]; B[1][i] = [round(float(p[0]), 1), round(float(p[1]), 1), 1 if n in N.sig else 0]
    print('nodes', len(ids)); E0_[0] = 3000 + len(ids); return {k: (v[0], [[i, *q] for i, q in v[1].items()]) for k, v in O.items()}
def main():
    global MAR, AUG, PR
    PR = pickle.load(open(os.path.join(ap.RAW, 'props.pkl'), 'rb'))
    os.makedirs(ap.OUT, exist_ok=True); H = houses(); E = edges(); MAR, AUG = colour(); CS = [c for c in surf.cells() if os.path.exists(os.path.join(ap.RAW, 'cells', f'{c[0]}_{c[1]}.pkl'))]; T = {c: [[], [], [], []] for c in CS}; out = 0
    for b in H:
        p = b['g'].representative_point(); i, j = int(p.x // CELL), int(p.y // CELL)
        if (i, j) not in T: out += 1; continue
        r = lambda R: [[round(x * 10), round(z * 10)] for x, z in list(R.coords)[:-1]]; d = dict(id=b['id'], o=r(b['g'].exterior), h=b['h'], base=b['base'], kind=b['kind'], G=round(b['G'], 2))
        if b['g'].interiors: d['holes'] = [r(q) for q in b['g'].interiors if Polygon(q).area > 4]
        for k, v in (('lv', b['lv']), ('name', b['name']), ('roof', b['roof']), ('colour', b['col']), ('roofOnly', b['ro']), ('gh', b['gh'])):
            if v: d[k] = v
        T[i, j][int(p.x % CELL >= 250) + 2 * int(p.y % CELL >= 250)].append(d)
    with Pool(4) as P: S = P.map(one, [(*c, T[c], E.get(c, ([], []))) for c in CS], chunksize=4)
    R = ap.region()[1]; far = far_grid(); ring = [[[round(x), round(z)] for x, z in r.coords] for p in surf.flatp(R) for r in (p.exterior, *p.interiors)]
    json.dump(dict(cell=CELL, nodes=E0_[0], c=[[*c, sum(map(len, T[c]))] for c in CS], ring=ring, far=far, attribution='© OpenStreetMap contributors (ODbL); Microsoft buildings (ODbL); Copernicus DEM GLO-30 © DLR/Airbus/ESA; contains modified Copernicus Sentinel data 2026'), open(os.path.join(ap.OUT, 'index.json.txt'), 'w'), separators=(',', ':'), ensure_ascii=False)
    print('squares', len(CS), 'MB', round(sum(S) / 1e6, 1), 'largest KB', max(S) // 1000, 'houses outside', out)
def far_grid():                                                             # the land beyond: every 100 m, height and colour, to the edge of what was fetched
    D = np.load(os.path.join(ap.RAW, 'dtm.npy'))[::10, ::10]; b = lambda a: base64.b64encode(a).decode(); c = [nd.uniform_filter(a, (7, 7, 1))[::10, ::10] for a in (MAR, AUG)]; return dict(x0=ap.GX0, z0=ap.GZ0, s=100, w=D.shape[1], h=D.shape[0], y=b(np.round(D * 10).astype('<i2').tobytes()), m=b(c[0].clip(0, 255).astype(np.uint8).tobytes()), a=b(c[1].clip(0, 255).astype(np.uint8).tobytes()))
if __name__ == '__main__': main()

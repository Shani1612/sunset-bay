#!/usr/bin/env python3
"""What stands along the roads and in the fields -> raw-ap/props.pkl {square: {kind: [...]}}, in the game's metres.
From OpenStreetMap: lamps, pylons and their lines, fences and walls, trees, orchards, woods, bus stops, signals, gates, the signs' destinations, car parks.
Reckoned (and so said in AIRPORT_LOG.md): the lamps of a lit road where the map has none (by the usual spacing), the trees inside towns (where Sentinel-2's
August picture is green: nothing grows green there in August that is not watered or a tree), a car park's bays and its cars."""
import collections as C, math, os, pickle, sys
import numpy as np, shapely
from scipy import ndimage as nd
from shapely.geometry import LineString, Point, Polygon, box
import ap, surf
CELL = 500
# a town's name in Hebrew, English, Arabic (as on the real signs)
NM = {'ירושלים': ('Jerusalem', 'أورشليم القدس'), 'תל אביב': ('Tel Aviv', 'تل أبيب'), 'תל אביב-יפו': ('Tel Aviv-Yafo', 'تل أبيب يافا'), 'רמלה': ('Ramla', 'الرملة'), 'יהוד': ('Yehud', 'يهود'), 'ראשון לציון': ('Rishon LeTsiyon', 'ريشون لتسيون'), 'לה גווארדיה': ('La Guardia', 'لا غوارديا'), 'המסגר': ('HaMasger', 'همسجر'),
      'אלנבי': ('Allenby', 'اللنبي'), 'איילון צפון': ('Ayalon North', 'أيالون شمال'), 'איילון דרום': ('Ayalon South', 'أيالون جنوب'), 'חולון': ('Holon', 'حولون'), 'בת ים': ('Bat Yam', 'بات يام'), 'אשדוד': ('Ashdod', 'أشدود'), 'נתב"ג': ('Ben Gurion Airport', 'مطار بن غوريون'), 'תחנה מרכזית': ('Central Bus Station', 'المحطة المركزية'), 'רחוב גולומב': ('Golomb St.', 'شارع غولومب'),
      'חיפה': ('Haifa', 'حيفا'), 'יפו': ('Yafo', 'يافا'), 'אור יהודה': ('Or Yehuda', 'أور يهودا'), 'אסף הרופא': ('Assaf HaRofeh', 'أساف هروفيه'), 'דרך קיבוץ גלויות': ('Kibuts Galuyot Rd.', 'طريق كيبوتس غلويوت'), 'יגאל אלון': ('Yigal Alon', 'يغآل ألون'), 'באר שבע': ("Be'er Sheva", 'بئر السبع'), 'פתח תקווה': ('Petah Tikva', 'بيتح تكفا'), 'לוד': ('Lod', 'اللد'), 'טרמינל 1': ('Terminal 1', 'صالة 1'), 'טרמינל 3': ('Terminal 3', 'صالة 3'),
      'נתיב מהיר': ('Fast Lane', 'المسلك السريع'), 'חניון שפירים': ('Shapirim Park & Ride', 'موقف شبيريم'), 'אזור': ('Azor', 'أزور'), 'שוהם': ('Shoham', 'شوهم'), 'קריית שדה התעופה': ('Airport City', 'إيربورت سيتي')}
FIX = {'תל אביב יפו': 'תל אביב-יפו', 'פתח תקוה': 'פתח תקווה', 'לה גוורדייה': 'לה גווארדיה', 'בת-ים': 'בת ים', 'בן גוריון': 'נתב"ג', "אזור (רח׳ הרצל)": 'אזור', 'נתיב מהיר לתל-אביב יפו': 'נתיב מהיר', 'Jerusalem': 'ירושלים', 'Haifa': 'חיפה', 'حيفا': 'חיפה', 'Tel Aviv': 'תל אביב', 'Rishon LeZiyyon': 'ראשון לציון', 'Yehud': 'יהוד', 'Assaf HaRofeh': 'אסף הרופא'}
def main():
    N = surf.N = surf.Net(); E = N.E; O = C.defaultdict(lambda: C.defaultdict(list)); R = N.R; shapely.prepare(R); DT = lambda X: surf.dtm(np.asarray(X, float).reshape(-1, 2)); rg = np.random.default_rng(7); fence, _ = ap.region()
    put = lambda k, x, z, *v: O[int(x // CELL), int(z // CELL)][k].append([float(x), float(z), *v]) if R.contains(Point(x, z)) else None; I = [(r, ap.tags(r), g) for r, g in ap.layer('infrastructure')]
    road = [k for k, e in enumerate(E) if e['kind'] != 'dirt']; RT = shapely.STRtree([E[k]['band'] if not E[k]['walk'] else E[k]['line'].buffer(E[k]['ht'] - .9) for k in road]); BT = N.BT; lotT = N.LT; air = N.air['all']
    def free(x, z, r): p = Point(x, z); return not RT.query(p, 'dwithin', r).size and not BT.query(p, 'dwithin', r).size
    # ---- lamps: the map's own, then along each lit road that has none near
    L0 = [(g.x, g.y) for r, t, g in I if r['class'] == 'street_lamp' and R.contains(g)]; taken = []; LT0 = shapely.STRtree([Point(p) for p in L0])
    def near_edge(x, z): q = N.T.query_nearest(Point(x, z)); return E[int(q[0])] if len(q) else None
    for x, z in L0: e = near_edge(x, z); p = e['line'].interpolate(e['line'].project(Point(x, z))); put('lamp', x, z, float(DT((x, z))[0]) if e['lev'] else float(np.interp(e['line'].project(p), e['S'], e['y'])), math.atan2(p.y - z, p.x - x), 9 if e['big'] or e['link'] else 7); taken.append((x, z))
    from collections import defaultdict; G = defaultdict(list)
    for x, z in taken: G[int(x // 20), int(z // 20)].append((x, z))
    def crowd(x, z, r): return any(math.hypot(a - x, b - z) < r for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in G[int(x // 20) + i, int(z // 20) + j])
    for k, e in enumerate(E):
        if e['kind'] != 'road' or e['lev'] < 0 or e['c'] == 'service' or e['t'].get('lit') == 'no' or not (e['big'] or e['link'] or e['walk'] or e['k'] in ('arterial', 'collector')): continue
        fast = e['big'] or e['link']; sp = 38 if fast else 32; h = 12 if e['big'] else 10 if fast or e['k'] == 'arterial' else 7; Lg = e['line'].length; side = 1; d = e['hw'] + (e['sh'][1] + 1.1 if not e['walk'] else .55); m = int(Lg // sp)
        if Lg < 24: continue
        wide = not e['one'] and e['w'] > 11
        for i in range(max(1, m)):
            s = (i + .5) * Lg / max(1, m); a, b = np.array(e['line'].interpolate(max(0, s - .5)).coords[0]), np.array(e['line'].interpolate(min(Lg, s + .5)).coords[0]); u = (b - a) / (np.hypot(*(b - a)) + 1e-9); n = np.array([-u[1], u[0]]); p = (a + b) / 2; y = float(np.interp(s, e['S'], e['y']))
            for sg in ((1, -1) if wide and fast else (1,) if e['one'] or not wide else (1 if i % 2 else -1,)):
                q = p + n * sg * (d if sg > 0 or e['walk'] else e['hw'] + e['sh'][0] + 1.1)
                if crowd(*q, 15) or not e['lev'] and any(E[road[c]] is not e and E[road[c]]['lev'] == e['lev'] for c in RT.query(Point(q), 'dwithin', .25)) or BT.query(Point(q), 'dwithin', .6).size: continue
                G[int(q[0] // 20), int(q[1] // 20)].append(tuple(q)); put('lamp', *q, y + (.15 if e['walk'] else 0) - (0 if e['lev'] or e['walk'] else .35), math.atan2(-n[1] * sg, -n[0] * sg), h)
    # ---- power: towers, poles, the lines between them
    TW = [(r, t, g) for r, t, g in I if r['class'] in ('power_tower', 'power_pole')]; PL = [(r, t, g) for r, t, g in I if r['class'] in ('power_line', 'minor_line') and g.geom_type == 'LineString']; PT = shapely.STRtree([g for _, _, g in PL]) ; TT = shapely.STRtree([g for _, _, g in TW]); hd = {}
    for r, t, g in TW:
        if not R.contains(g): continue
        q = PT.query(g, 'dwithin', 3); a = 0.; v = 0
        if q.size: l = PL[int(q[0])][2]; s = l.project(g); A, B = np.array(l.interpolate(max(0, s - 20)).coords[0]), np.array(l.interpolate(s + 20).coords[0]); a = math.atan2(B[1] - A[1], B[0] - A[0]); v = ap_num(PL[int(q[0])][1].get('voltage'))
        k = 'pole' if r['class'] == 'power_pole' else 'pylon'; h = 11 if k == 'pole' else 46 if v > 2e5 else 32; hd[g.wkb] = (a, h, k); put(k, g.x, g.y, float(DT((g.x, g.y))[0]), a, h)
    for r, t, g in PL:
        c = [(x, z) for x, z in g.coords if R.contains(Point(x, z))]; nc = 6 if ap_num(t.get('cables')) >= 6 else 3
        for (x0, z0), (x1, z1) in zip(c, c[1:]):
            A, B = hd.get(Point(x0, z0).wkb), hd.get(Point(x1, z1).wkb)
            if A and B and math.hypot(x1 - x0, z1 - z0) < 700: y0, y1 = DT([(x0, z0), (x1, z1)]); O[int((x0 + x1) / 2 // CELL), int((z0 + z1) / 2 // CELL)]['wire'].append([x0, z0, float(y0) + A[1], x1, z1, float(y1) + B[1], nc if A[2] == 'pylon' else 2, A[0], B[0]])
    # ---- fences: what the map has, and the airfield's own, with its gates where a road goes through
    roads = shapely.union_all([E[k]['band'].buffer(.8) for k in road if fence.boundary.distance(E[k]['line']) < 2]); F = [(fence.boundary.difference(roads), 3.2, 0)] + [(g, 2.2 if r['class'] == 'fence' else 2, 1 if r['class'] == 'fence' else 2) for r, t, g in I if r['class'] in ('fence', 'wall', 'retaining_wall') and R.intersects(g)]
    for g, h, kind in F:
        g = g.boundary if 'Polygon' in g.geom_type else g
        if kind: g = g.difference(shapely.union_all([E[road[c]]['band'].buffer(.5) for c in RT.query(g, 'intersects')])) if RT.query(g, 'intersects').size else g
        for l in surf.lines(shapely.line_merge(g) if g.geom_type == 'MultiLineString' else g):
            X = surf.dens(l.coords, 10); Y = DT(X)
            for i in range(len(X) - 1): m = (X[i] + X[i + 1]) / 2; (R.contains(Point(m)) and O[int(m[0] // CELL), int(m[1] // CELL)]['fence'].append([*X[i].tolist(), float(Y[i]), *X[i + 1].tolist(), float(Y[i + 1]), h, kind]))
    # ---- trees. kinds: 0 ficus, 1 jacaranda, 2 tipuana, 3 eucalyptus, 4 pine, 5 cypress, 6 olive, 7 orange, 8 palm
    T = C.defaultdict(list); tr = lambda k, x, z: T[int(x // 4), int(z // 4)] or (T[int(x // 4), int(z // 4)].append(1), put('tree', x, z, k))
    for r, g in ap.layer('land'):
        t = ap.tags(r)
        if r['class'] == 'tree' and free(g.x, g.y, .3): s = ((t.get('species') or '') + (t.get('genus') or '') + (t.get('leaf_type') or '')).lower(); tr(8 if 'palm' in s or 'phoenix' in s or 'washing' in s else 3 if 'euca' in s else 6 if 'olea' in s else 4 if 'needle' in s or 'pinus' in s else int(rg.choice([0, 0, 1, 2])), g.x, g.y)
        if r['class'] == 'tree_row' and g.geom_type == 'LineString':
            for s in np.arange(3, g.length, 7): p = g.interpolate(s); free(p.x, p.y, .5) and tr(5 if rg.random() < .25 else 3, p.x, p.y)
    def grid(g, sx, sz, kind, jit, pr=1.):
        g = g.intersection(R)
        for p in surf.flatp(g):
            m = p.minimum_rotated_rectangle; c = np.array(m.exterior.coords); u = c[1] - c[0]; u = u / (np.hypot(*u) + 1e-9); v = np.array([-u[1], u[0]]); a = np.array(p.exterior.coords); U, V = a @ u, a @ v; i, j = np.meshgrid(np.arange(U.min() + sx / 2, U.max(), sx), np.arange(V.min() + sz / 2, V.max(), sz)); X = np.c_[i.ravel(), j.ravel()] + rg.uniform(-jit, jit, (i.size, 2)); X = X[:, :1] * u + X[:, 1:] * v; X = X[shapely.contains_xy(p, X) & (rg.random(len(X)) < pr)]
            for x, z in X: free(x, z, 1.2) and tr(kind if isinstance(kind, int) else int(rg.choice(kind)), x, z)
    for r, g in ap.layer('land_use'):
        if not g.intersects(R): continue
        if r['class'] == 'orchard': t = ap.tags(r); k = 6 if 'oliv' in str(t) else 7; grid(g.buffer(-2), *((6, 5) if k == 7 else (8, 8)), k, .3, .97)
        elif r['class'] in ('park', 'village_green', 'cemetery', 'garden'): grid(g.buffer(-1), 13, 13, [0, 1, 2, 3, 4, 6, 8], 4, .55)
    for r, g in ap.layer('land'):
        if r['class'] in ('forest', 'wood') and g.intersects(R): grid(g.buffer(-1), 8, 8, [3, 3, 3, 4, 4, 5], 2.5, .8)
        if r['class'] == 'scrub' and g.intersects(R): grid(g, 20, 20, [6, 3, 4], 7, .3)
    A = np.load(os.path.join(ap.RAW, 's2_aug.npy')).astype(float); gr = A[..., 1] - np.maximum(A[..., 0], A[..., 2]); dark = A.mean(-1); farm = shapely.union_all([g for r, g in ap.layer('land_use') if r['class'] in ('farmland', 'meadow', 'pitch', 'orchard') and g.intersects(R)] + [air.buffer(120), fence.buffer(-80)]); shapely.prepare(farm); J, K = np.nonzero((gr > 4) & (dark < 105))
    X = np.c_[ap.GX0 + K * 10 + 5, ap.GZ0 + J * 10 + 5] + rg.uniform(-4, 4, (len(J), 2)); X = X[shapely.contains_xy(R, X) & ~shapely.contains_xy(farm, X)]; X = X[rg.random(len(X)) < .62]
    for x, z in X: free(x, z, 1.3) and tr(int(rg.choice([0, 0, 0, 1, 2, 2, 3, 5, 8])), x, z)
    # ---- a car park's bays: on both sides of its aisles; some of them taken
    lots = [(t, g.buffer(0)) for (r, g) in N.lots for t in [ap.tags(r)] if t.get('parking', 'surface') in ('surface', 'yes', 'street_side', 'lane') and g.intersects(R)]; OC = C.defaultdict(list)
    for t, g in lots:
        g = g.buffer(-.15); aisles = [E[road[c]] for c in RT.query(g, 'intersects') if E[road[c]]['c'] == 'service' and not E[road[c]]['lev']]; block = shapely.union_all([a['band'] for a in aisles]); shapely.prepare(g); shapely.prepare(block); first = []
        for a in aisles:
            l = a['line'].intersection(g)
            for h in surf.lines(l):
                for sg in (1, -1):
                    for i in range(int((h.length - 1) // 2.5)):
                        s = .8 + i * 2.5; p0, p1 = np.array(h.interpolate(s).coords[0]), np.array(h.interpolate(s + 2.5).coords[0]); u = (p1 - p0) / 2.5; n = np.array([-u[1], u[0]]) * sg; q = [p0 + n * (a['hw'] + .1), p1 + n * (a['hw'] + .1), p1 + n * (a['hw'] + 5.1), p0 + n * (a['hw'] + 5.1)]; Q = Polygon(q); c = (q[0] + q[2]) / 2
                        if abs(np.hypot(*(p1 - p0)) - 2.5) > .3 or not g.contains(Q) or block.intersects(Q.buffer(-.1)) or any(math.hypot(o[0] - c[0], o[1] - c[1]) < 2.35 or o[2].intersects(Q.buffer(-.3)) for i_ in (-1, 0, 1) for j_ in (-1, 0, 1) for o in OC[int(c[0] // 6) + i_, int(c[1] // 6) + j_]) or BT.query(Q, 'intersects').size: continue
                        OC[int(c[0] // 6), int(c[1] // 6)].append((*c, Q)); put('bay', *c, math.atan2(n[1], n[0]), int(rg.random() < .62) * (1 + int(rg.integers(0, 400))))
    # ---- signs: where the map says where a road goes
    done = []
    for k, e in enumerate(E):
        d = e['t'].get('destination'); j = e['i']
        if not d or not e['one'] or e['lev'] < 0: continue
        D = []
        for q in d.split(';'): q = FIX.get(q.strip(), q.strip()); q in NM and q not in D and D.append(q)
        if not D or any(o[0] == D and math.hypot(o[1] - e['P'][0][0], o[2] - e['P'][0][1]) < 150 for o in done): continue
        done.append((D, *e['P'][0])); Lg = e['line'].length; s = min(12., Lg * .5); p = np.array(e['line'].interpolate(s).coords[0]); u = np.array(e['line'].interpolate(min(Lg, s + 1)).coords[0]) - p; u = u / (np.hypot(*u) + 1e-9); n = np.array([-u[1], u[0]]); y = float(np.interp(s, e['S'], e['y'])); tx_ = [[q, *NM[q]] for q in D[:3]]; rf = [q for q in (e['t'].get('destination:ref') or '').split(';') if q.strip().isdigit()][:2]
        put('sign', *(p + n * (e['hw'] + e['sh'][1] + 2.2)), y, math.atan2(u[1], u[0]), dict(t=tx_, r=rf, w=0))
        up = [q for q, w in N.at[j] if w == 1 and E[q]['big'] and E[q]['lev'] >= 0]                            # (and over the fast road 250 m before its exit)
        if up and E[up[0]]['one']:
            f = E[up[0]]; z = f['line'].length - 250; seen = {up[0]}
            while z < 0:
                b = [q for q, w in N.at[f['i']] if w == 1 and E[q]['big'] and E[q]['one'] and q not in seen]
                if not b: z = 5; break
                seen.add(b[0]); f = E[b[0]]; z += f['line'].length
            p = np.array(f['line'].interpolate(z).coords[0]); u = np.array(f['line'].interpolate(min(f['line'].length, z + 1)).coords[0]) - p; u = u / (np.hypot(*u) + 1e-9); put('gantry', *p, float(np.interp(z, f['S'], f['y'])), math.atan2(u[1], u[0]), dict(t=tx_, r=rf, hw=round(f['hw'], 1), sh=list(f['sh'])))
    # ---- signals and the stops, bus stops, small things
    for n in N.sig:
        if not R.contains(Point(N.nodes[n])): continue
        for k, w in N.at[n]:
            e = E[k]
            if e['kind'] != 'road' or not (e['lf'] if w == 1 else e['lb']) or e['c'] == 'service' or e['line'].length < 12: continue
            X = [max([E[q]['hw'] for q, _ in N.at[n] if q != k] or [4])]; s = min(X[0] + 7, e['line'].length * .6); s = e['line'].length - s if w == 1 else s; p = np.array(e['line'].interpolate(s).coords[0]); u = (np.array(e['line'].interpolate(min(e['line'].length, s + 1)).coords[0]) - p) * (1 if w == 1 else -1); u = u / (np.hypot(*u) + 1e-9); nr = np.array([-u[1], u[0]])
            put('sig', *(p + nr * (e['hw'] + (e['sh'][1] if w == 1 else e['sh'][0]) + .7)), float(np.interp(s, e['S'], e['y'])) + (.15 if e['walk'] else 0), math.atan2(u[1], u[0]), k, int(w == 0))
    KD = dict(bus_stop='stop', bench='bench', waste_basket='bin', fire_hydrant='hyd', lift_gate='lift', gate='gate', water_tower='wtower', storage_tank='tank', communication_tower='mast', mobile_phone_tower='mast', fountain='fount', toll_booth='booth', silo='silo')
    for r, t, g in I:
        k = KD.get(r['class'])
        if not k or not R.intersects(g): continue
        c = g.centroid; e = near_edge(c.x, c.y); s = e['line'].project(c); q = e['line'].interpolate(s); d = q.distance(c); y = float(DT((c.x, c.y))[0]) if d > e['ht'] + 1 else float(np.interp(s, e['S'], e['y'])) + (.15 if e['walk'] else 0)
        if k == 'stop' and (d < e['hw'] + .2 or d > e['hw'] + 6): x = np.array(c.coords[0]) - np.array(q.coords[0]); x = x / np.hypot(*x) if d > .05 else np.array([1., 0]); m = np.array(q.coords[0]) + x * (e['hw'] + 1.6); c = Point(m)
        put(k, c.x, c.y, y, math.atan2(q.y - c.y, q.x - c.x), round(math.sqrt(g.area / math.pi), 1))
    # ---- the airfield: lights, signs, stands
    for x, z, k, h in N.air['lights']: put('al', x, z, k, h)
    for k, x, z, h, s in N.air['signs']: put('as', x, z, h, k, s)
    for s in N.air['stands']: put('stand', *s['face'], math.atan2(s['u'][1], s['u'][0]), s['name'], *s['p'])
    for x, z, a, b in N.air['far']: put('rstand', x, z, math.atan2(b, a))
    O = {k: {a: b for a, b in v.items()} for k, v in O.items()}; pickle.dump(O, open(os.path.join(ap.RAW, 'props.pkl'), 'wb')); c = C.Counter()
    for v in O.values():
        for k, l in v.items(): c[k] += len(l)
    print(c); print(C.Counter(t[2] for v in O.values() for t in v.get('tree', [])))
def ap_num(v):
    try: return float(str(v).split(';')[0])
    except ValueError: return 0
if __name__ == '__main__': main()

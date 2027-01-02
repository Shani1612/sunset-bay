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
    L1 = []
    for x, z in L0:                                                        # (a lamp the map has on the asphalt as we lay it: moved out to its edge)
        if not free(x, z, .3) or RT.query(Point(x, z), 'intersects').size:
            e = near_edge(x, z); s = e['line'].project(Point(x, z)); q = np.array(e['line'].interpolate(s).coords[0]); d = np.array([x, z]) - q; d = d / np.hypot(*d) if np.hypot(*d) > .05 else np.array([1., 0]); x, z = map(float, q + d * (e['hw'] + e['sh'][1] + 1))
            if RT.query(Point(x, z), 'dwithin', .2).size: continue
        L1.append((x, z))
    L0 = L1
    for x, z in L0: e = near_edge(x, z); p = e['line'].interpolate(e['line'].project(Point(x, z))); put('lamp', x, z, float(DT((x, z))[0]) if e['lev'] else float(np.interp(e['line'].project(p), e['S'], e['y'])), math.atan2(p.y - z, p.x - x), 9 if e['big'] or e['link'] else 7); taken.append((x, z))
    from collections import defaultdict; G = defaultdict(list)
    for x, z in taken: G[int(x // 20), int(z // 20)].append((x, z))
    def crowd(x, z, r): return any(math.hypot(a - x, b - z) < r for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in G[int(x // 20) + i, int(z // 20) + j])
    for k, e in enumerate(E):
        if e['kind'] != 'road' or e['lev'] < 0 or e['c'] == 'service' or e['t'].get('lit') == 'no' or not (e['big'] or e['link'] or e['walk'] or e['k'] in ('arterial', 'collector')): continue
        fast = e['big'] or e['link']; sp = 38 if fast else 32; h = 12 if e['big'] else 10 if fast or e['k'] == 'arterial' else 7; Lg = e['line'].length; side = 1; d = e['hw'] + (e['sh'][1] + 1.1 if not e['walk'] else 1.); m = int(Lg // sp)
        if Lg < 24: continue
        wide = not e['one'] and e['w'] > 11
        for i in range(max(1, m)):
            s = (i + .5) * Lg / max(1, m); a, b = np.array(e['line'].interpolate(max(0, s - .5)).coords[0]), np.array(e['line'].interpolate(min(Lg, s + .5)).coords[0]); u = (b - a) / (np.hypot(*(b - a)) + 1e-9); n = np.array([-u[1], u[0]]); p = (a + b) / 2; y = float(np.interp(s, e['S'], e['y']))
            for sg in ((1, -1) if wide and fast else (1,) if e['one'] or not wide else (1 if i % 2 else -1,)):
                q = p + n * sg * (d if sg > 0 or e['walk'] else e['hw'] + e['sh'][0] + 1.1)
                c0, c1, c2 = (np.array(e['line'].interpolate(min(Lg, max(0, s + k))).coords[0]) for k in (-9, 0, 9)); bend = math.atan2((c1 - c0)[0] * (c2 - c1)[1] - (c1 - c0)[1] * (c2 - c1)[0], (c1 - c0) @ (c2 - c1))
                if abs(bend) > .3 and bend * sg > 0: continue                  # (never on the inside of a sharp bend: there a car's side sweeps over the kerb)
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
    W = ap.parkways(); F = [(g.boundary if 'Polygon' in g.geom_type else g, h, kind) for g, h, kind in F]      # (no fence stands across a car park's way in or out)
    for g, h, kind in F:
        g = g.difference(shapely.union_all(W.geometries[W.query(g, 'intersects')])) if W.query(g, 'intersects').size else g
        if kind: g = g.difference(shapely.union_all([E[road[c]]['band'].buffer(.5) for c in RT.query(g, 'intersects')])) if RT.query(g, 'intersects').size else g
        for l in surf.lines(shapely.line_merge(g) if g.geom_type == 'MultiLineString' else g):
            X = surf.dens(l.coords, 10); Y = DT(X)
            for i in range(len(X) - 1): m = (X[i] + X[i + 1]) / 2; (R.contains(Point(m)) and O[int(m[0] // CELL), int(m[1] // CELL)]['fence'].append([*X[i].tolist(), float(Y[i]), *X[i + 1].tolist(), float(Y[i + 1]), h, kind]))
    extras(N, O, put, free, road, RT, I, DT)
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
    town = [g for r, g in ap.layer('land_use') if r['class'] in ('residential', 'farmyard', 'village') and g.intersects(R)]; town = shapely.union_all([g.buffer(0) for g in town]); shapely.prepare(town)      # (gardens: a pixel of 10 m mixes the tree with its roof, so a weaker green counts; the barer the picture, the fewer)
    J, K = np.nonzero((gr > -6) & (dark < 128) & ~((gr > 4) & (dark < 105))); X = np.c_[ap.GX0 + K * 10 + 5, ap.GZ0 + J * 10 + 5] + rg.uniform(-5, 5, (len(J), 2)); q = shapely.contains_xy(town, X) & shapely.contains_xy(R, X) & ~shapely.contains_xy(farm, X) & (rg.random(len(X)) < np.clip((gr[J, K] + 8) / 22, .1, .55)); n0 = sum(len(d['tree']) for d in O.values())
    for x, z in X[q]: free(x, z, 1.2) and tr(int(rg.choice([0, 1, 2, 2, 5, 6, 7, 7, 8])), x, z)
    print('garden trees', sum(len(d['tree']) for d in O.values()) - n0)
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
        q = p + n * (e['hw'] + e['sh'][1] + 2.2); z_ = 0
        while RT.query(Point(q), 'dwithin', 1).size and z_ < 12: q = q + n * .5; z_ += 1
        if z_ == 12: continue
        put('sign', *q, y, math.atan2(u[1], u[0]), dict(t=tx_, r=rf, w=0))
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
            q = p + nr * (e['hw'] + (e['sh'][1] if w == 1 else e['sh'][0]) + .7); z_ = 0
            while RT.query(Point(q), 'dwithin', .15).size and z_ < 8: q = q + nr * .5; z_ += 1
            if z_ == 8: continue
            put('sig', *q, float(np.interp(s, e['S'], e['y'])) + (.15 if e['walk'] else 0), math.atan2(u[1], u[0]), k, int(w == 0))
    KD = dict(bus_stop='stop', bench='bench', waste_basket='bin', fire_hydrant='hyd', lift_gate='lift', gate='gate', water_tower='wtower', storage_tank='tank', communication_tower='mast', mobile_phone_tower='mast', fountain='fount', toll_booth='booth', silo='silo')
    for r, t, g in I:
        k = KD.get(r['class'])
        if not k or not R.intersects(g): continue
        c = g.centroid; e = near_edge(c.x, c.y); s = e['line'].project(c); q = e['line'].interpolate(s); d = q.distance(c); y = float(DT((c.x, c.y))[0]) if d > e['ht'] + 1 else float(np.interp(s, e['S'], e['y'])) + (.15 if e['walk'] else 0)
        if k == 'stop' and (d < e['hw'] + .2 or d > e['hw'] + 6): x = np.array(c.coords[0]) - np.array(q.coords[0]); x = x / np.hypot(*x) if d > .05 else np.array([1., 0]); m = np.array(q.coords[0]) + x * (e['hw'] + 1.6); c = Point(m)
        if k in ('stop', 'bench', 'bin', 'hyd') and RT.query(c, 'dwithin', .1).size:      # (on the asphalt as we lay it: to its edge, or not at all)
            x = np.array(c.coords[0]) - np.array(q.coords[0]); x = x / np.hypot(*x) if np.hypot(*x) > .05 else np.array([1., 0]); c = Point(np.array(q.coords[0]) + x * (e['hw'] + e['sh'][1] + .9))
            if RT.query(c, 'dwithin', .1).size: continue
        if k in ('lift', 'booth') and RT.query(c, 'dwithin', .3 if k == 'lift' else 1.2).size:      # (the map marks a barrier in the lane's middle: its post stands at the edge)
            i = min(len(e['P']) - 2, int(np.searchsorted(e['S'], s))); u = e['P'][i + 1] - e['P'][i]; u = u / (np.hypot(*u) + 1e-9); r = .35 if k == 'lift' else 1.3; c = next((Point(w) for o in (0, .5, 1, 2, 3) for sg in (1, -1) for w in [np.array(q.coords[0]) + np.array([-u[1], u[0]]) * sg * (e['hw'] + r + o)] if not RT.query(Point(w), 'dwithin', r - .05).size), None)
            if c is None: continue
        put(k, c.x, c.y, y, math.atan2(q.y - c.y, q.x - c.x), round(math.sqrt(g.area / math.pi), 1))
    # ---- the airfield: lights, signs, stands
    for x, z, k, h in N.air['lights']: put('al', x, z, k, h)
    for k, x, z, h, s in N.air['signs']: put('as', x, z, h, k, s)
    for s in N.air['stands']: put('stand', *s['face'], math.atan2(s['u'][1], s['u'][0]), s['name'], *s['p'])
    for x, z, a, b in N.air['far']: put('rstand', x, z, math.atan2(b, a))
    # ---- and nothing small is left on a lane, whatever put it there (a big pylon: only moved off it)
    KL = [k for k in road if E[k]['kind'] == 'road' and not (E[k]['lev'] or E[k]['tn'] or E[k]['br'])]; AS = shapely.STRtree([E[k]['line'].buffer(E[k]['hw'] - .3, cap_style='flat') for k in KL]); cut = C.Counter()
    for d in O.values():
        for k in ('lamp', 'bench', 'stop', 'bin', 'hyd', 'scrub', 'tree', 'pole'):
            if k in d: q = [v for v in d[k] if not AS.query(Point(v[0], v[1]), 'intersects').size]; cut[k] += len(d[k]) - len(q); d[k] = q
        for v in d.get('pylon', []):
            for c in AS.query(Point(v[0], v[1]), 'intersects'):
                e = E[KL[c]]
                if e['c'] in ('service', 'track'): continue
                q = np.array(e['line'].interpolate(e['line'].project(Point(v[0], v[1]))).coords[0]); x = np.array(v[:2]) - q; x = x / (np.hypot(*x) + 1e-9); v[0], v[1] = map(float, q + x * (e['ht'] + 1.5)); cut['pylon moved'] += 1
    for d in O.values():
        for k in ('lamp', 'tree', 'pole', 'stop'):
            if k in d: q = [v for v in d[k] if not through(E, v, k, DT)]; cut[k + ' through a bridge'] += len(d[k]) - len(q); d[k] = q
    print('taken off the lanes', dict(cut))
    O = {k: {a: b for a, b in v.items()} for k, v in O.items()}; pickle.dump(O, open(os.path.join(ap.RAW, 'props.pkl'), 'wb')); c = C.Counter()
    for v in O.values():
        for k, l in v.items(): c[k] += len(l)
    print(c); print(C.Counter(t[2] for v in O.values() for t in v.get('tree', [])))
BRT = {}
def through(E, v, k, DT):                                                  # (does what stands there come up through the deck of a bridge above it?)
    if not BRT: BRT['k'] = [i for i, e in enumerate(E) if e['kind'] in ('road', 'rail') and (e['lev'] or e['br']) and not e['tn']]; BRT['t'] = shapely.STRtree([E[i]['line'].buffer(E[i]['hw'] + 1.1, cap_style='flat') for i in BRT['k']])
    c = BRT['t'].query(Point(v[0], v[1]), 'intersects')
    if not c.size: return None
    y = float(v[2]) if k == 'lamp' else float(DT((v[0], v[1]))[0]); h = v[4] if k == 'lamp' else 7 if k == 'tree' else 11 if k == 'pole' else 3
    return next((BRT['k'][i] for i in c for e in [E[BRT['k'][i]]] if y + 1.2 < float(np.interp(e['line'].project(Point(v[0], v[1])), e['S'], e['y'])) < y + h + .6), None)
def extras(N, O, put, free, road, RT, I, DT):                              # what stands by itself: petrol stations, the field's radio aids, hoardings, noise walls, the roadside's bushes
    E = N.E; R = N.R; g7 = np.random.default_rng(11); X = lambda k, x, z, a, s=1, y=None: put('extra', x, z, k, y, a, s); H = [(r, g) for r, g in ap.layer('building') if R.intersects(g)]; HT = shapely.STRtree([g for _, g in H]); S = []
    clear = lambda g: not RT.query(g, 'intersects').size and not HT.query(g, 'intersects').size
    def rect(x, z, a, x0, x1, z0, z1): return shapely.Polygon([(x + u * math.cos(a) - v * math.sin(a), z + u * math.sin(a) + v * math.cos(a)) for u, v in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])
    # petrol stations: where the map draws the canopy itself (the house there is left out: fuel_ids), else at the place's point if there is room beside a road
    for r, g in H:
        if ap.tags(r).get('amenity') != 'fuel': continue
        m = list(g.minimum_rotated_rectangle.exterior.coords); a, b = max(zip(m, m[1:]), key=lambda q: math.dist(*q)); t = math.atan2(b[1] - a[1], b[0] - a[0]); c = g.centroid
        if not HT.query(rect(c.x, c.y, t, -6, 6, 9, 15), 'intersects').size <= 1: t += math.pi
        X('canopy', c.x, c.y, t); S.append((c.x, c.y))
    for r, g in ap.layer('place'):
        if r.get('basic_category') != 'gas_station' or not R.contains(g) or any(math.hypot(g.x - x, g.y - z) < 130 for x, z in S): continue
        q = RT.query_nearest(g); e = E[road[int(q[0])]]; s = e['line'].project(g); p, w = (np.array(e['line'].interpolate(min(e['line'].length, max(0, s + k))).coords[0]) for k in (-1, 1)); t = math.atan2(w[1] - p[1], w[0] - p[0]); best = None
        for i in range(-10, 11):
            for j in range(-10, 11):
                x, z = g.x + i * 4, g.y + j * 4; d = math.hypot(i, j) * 4
                if best and d >= best[0]: continue
                for f in (t, t + math.pi):
                    if clear(rect(x, z, f, -12, 12, -7, 16)): best = (d, x, z, f); break
        if best: X('canopy', *best[1:]); S.append(best[1:3])
    print('petrol stations', len(S))
    # the field: a localizer 300 m past the far end of each runway with an instrument approach (12, 26, 21, 08), a wind sock by each touchdown, the radar by its building
    for n, v in N.air['rw'].items():
        a, b = np.array(v['a']), np.array(v['b']); u = (b - a) / np.hypot(*(b - a)); m = np.array([-u[1], u[0]]); t = math.atan2(u[1], u[0])
        for p, d, f in ((b, u, t + math.pi), (a, -u, t)):
            for k in (300, 260, 220, 180, 140, 340, 90):
                q = p + d * k
                if R.contains(Point(q)) and clear(rect(*q, f, -3, 3, -14, 14)): X('localizer', *q, f); break
            for w in (95, -95, 120, -120, 70, -70):
                q = p - d * 330 + m * w
                if clear(Point(q).buffer(4)) and not N.air['all'].contains(Point(q)): X('sock', *q, 0); break
    for r in range(20, 400, 15):
        c = [(11461 + r * math.cos(i * .4), 9329 + r * math.sin(i * .4)) for i in range(16)]; c = [p for p in c if clear(Point(p).buffer(9)) and not N.air['all'].intersects(Point(p).buffer(9))]
        if c: X('radar', *c[0], 0); print('radar', c[0]); break
    # the taxis' rank: the one-way service lane along the arrivals
    k = min((k for k in road if E[k]['c'] == 'service' and E[k]['one'] and not E[k]['lev'] and 90 < E[k]['line'].length < 200), key=lambda k: E[k]['line'].distance(Point(9175, 8680))); e = E[k]; P = surf.dens(e['line'].coords, 1); D = np.gradient(P, axis=0); D /= np.hypot(*D.T)[:, None] + 1e-9; n = 0
    for sg in (1, -1):
        q = P + np.c_[-D[:, 1], D[:, 0]] * sg * (e['hw'] + 1.15); ok = [not RT.query(Point(c), 'dwithin', .95).size or all(road[int(z)] == k for z in RT.query(Point(c), 'dwithin', .95)) for c in q]; s = 8.
        while s < len(P) - 8 and n < 18:
            if all(ok[int(s) - 2:int(s) + 3]): i = int(s); X('taxi', *q[i], math.atan2(D[i][1], D[i][0])); n += 1; s += 5.9
            else: s += 1
        if n > 5: break
    print('taxis', n)
    # guard posts inside the airfield's fence, by the gates the roads make in it
    F = ap.region()[0]; G = []
    for k in road:
        e = E[k]; q = F.boundary.intersection(e['line'])
        for p in ([q] if q.geom_type == 'Point' else list(getattr(q, 'geoms', []))):
            if p.geom_type != 'Point' or e['kind'] != 'road' or e['big'] or any(math.hypot(p.x - x, p.y - z) < 150 for x, z in G): continue
            for i in range(24):
                x, z = p.x + 13 * math.cos(i * .26), p.y + 13 * math.sin(i * .26)
                if F.contains(Point(x, z)) and clear(Point(x, z).buffer(3)): X('watch', x, z, i * .26); G.append((p.x, p.y)); break
    print('guard posts', len(G))
    # along the fast roads: hoardings each 800 m or so; noise walls (4 m, kind 3) where homes stand within 60 m; bushes and dry grass on the verges
    hm = [g for r, g in H if 60 < g.area < 2500 and (r.get('class') in ('residential', 'apartments', 'house', 'detached', 'semidetached_house', 'terrace') or not r.get('class') and g.area < 420)]; HM = shapely.STRtree(hm); nb = nw = ns = 0; BB = []; fld = F.buffer(40); shapely.prepare(fld)
    for k in road:
        e = E[k]
        if e['kind'] != 'road' or not (e['big'] or e['link'] or e['k'] == 'arterial') or e['lev']: continue
        P = surf.dens(e['line'].coords, 9); D = np.gradient(P, axis=0); D /= np.hypot(*D.T)[:, None] + 1e-9; n = np.c_[-D[:, 1], D[:, 0]]; S_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; Y = np.interp(S_, e['S'], e['y']); ed_ = e['hw'] + e['sh'][1]; run = []
        for i in range(len(P)):
            for sg in ((1,) if e['one'] else (1, -1)):
                for _ in range(2 if e['big'] or e['link'] else 1):
                    d = ed_ + 2.2 + 12 * g7.random() ** 1.4; q = P[i] + n[i] * sg * d + D[i] * g7.uniform(-4, 4)
                    if free(*q, 1.3) and not fld.contains(Point(q)): put('scrub', *q, int(g7.random() < .3)); ns += 1
            if not e['big']: continue
            q = P[i] + n[i] * (ed_ + 2.6); ok = e['t'].get('tunnel') != 'yes' and not RT.query(Point(q), 'dwithin', 1.5).size and not HT.query(Point(q), 'dwithin', 1).size and HM.query(Point(q), 'dwithin', 60).size > 1
            if ok: run.append((*q, float(Y[i])))
            if (not ok or i == len(P) - 1) and run:
                if len(run) > 4:
                    for a, b in zip(run, run[1:]): R.contains(Point(a[:2])) and (O[int((a[0] + b[0]) / 2 // CELL), int((a[1] + b[1]) / 2 // CELL)]['fence'].append([a[0], a[1], a[2] - .4, b[0], b[1], b[2] - .4, 4.2, 3]), nw := nw + 1)
                run = []
            if i % 6 == 3 and not any(math.hypot(P[i][0] - x, P[i][1] - z) < 800 for x, z in BB):
                q = P[i] + n[i] * (ed_ + 11); t = math.atan2(-D[i][1], -D[i][0]) - .12
                if R.contains(Point(q)) and clear(Point(q).buffer(7)) and not fld.contains(Point(q)): X('bill%d' % (len(BB) % 4), *q, t); BB.append(tuple(P[i])); nb += 1
    print('hoardings', nb, 'noise walls', nw, 'scrub', ns)
def ap_num(v):
    try: return float(str(v).split(';')[0])
    except ValueError: return 0
if __name__ == '__main__': main()

#!/usr/bin/env python3
"""The airfield's surfaces, markings, lights, signs and stands. Where things are: OpenStreetMap (runway, taxiway, apron, gate). What is painted and lit
there: the ICAO rules (Annex 14) for a runway of its width and approach; the sizes are in the code, each with its rule.  make() -> dict, used by surf.py"""
import math, numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
import ap
W_, Y_, K_, R_, B_ = 0, 1, 2, 3, 4                                         # white, yellow, black, red, blue
FONT = {'0': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)]], '1': [[(.1, 1.55), (.5, 2), (.5, 0)]], '2': [[(0, 2), (1, 2), (1, 1), (0, 1), (0, 0), (1, 0)]], '3': [[(0, 2), (1, 2), (1, 0), (0, 0)], [(.25, 1), (1, 1)]], '4': [[(0, 2), (0, .8), (1, .8)], [(.75, 1.4), (.75, 0)]],
        '5': [[(1, 2), (0, 2), (0, 1.1), (1, 1.1), (1, 0), (0, 0)]], '6': [[(1, 2), (0, 2), (0, 0), (1, 0), (1, 1), (0, 1)]], '7': [[(0, 2), (1, 2), (.35, 0)]], '8': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 0)], [(0, 1), (1, 1)]], '9': [[(0, 0), (1, 0), (1, 2), (0, 2), (0, 1), (1, 1)]],
        'A': [[(0, 0), (0, 1.5), (.5, 2), (1, 1.5), (1, 0)], [(0, .85), (1, .85)]], 'B': [[(0, 0), (0, 2), (.8, 2), (.8, 1.05), (1, .9), (1, 0), (0, 0)], [(0, 1.05), (.8, 1.05)]], 'C': [[(1, 2), (0, 2), (0, 0), (1, 0)]], 'D': [[(0, 0), (0, 2), (.7, 2), (1, 1.6), (1, .4), (.7, 0), (0, 0)]], 'E': [[(1, 2), (0, 2), (0, 0), (1, 0)], [(0, 1.05), (.8, 1.05)]]}
def text(s, o, u, hgt, wid, st):                                            # s painted so that it is read by one who comes along u; o: the middle of its foot
    n = np.array([-u[1], u[0]]); gap = wid * .45; w = len(s) * wid + (len(s) - 1) * gap; out = []
    for i, c in enumerate(s):
        for L in FONT.get(c, []): out.append(LineString([o + n * (-w / 2 + i * (wid + gap) + x * (wid - st) + st / 2) + u * (st / 2 + y / 2 * (hgt - st)) for x, y in L]).buffer(st / 2, cap_style='square', join_style='mitre'))
    return shapely.union_all(out)
def rect(o, u, s0, s1, a, b):                                              # s along u, a..b to the right of it
    n = np.array([-u[1], u[0]]); return Polygon([o + u * s0 + n * a, o + u * s1 + n * a, o + u * s1 + n * b, o + u * s0 + n * b])
def poly(o, u, P): n = np.array([-u[1], u[0]]); return Polygon([o + u * s + n * a for s, a in P])
def make():
    I = [(r, ap.tags(r), g) for r, g in ap.layer('infrastructure')]; fence = ap.region()[0]; P, LT, SG, ST = [], [], [], []; rw = {}; stop = []
    for r, t, g in I:
        if r['class'] == 'runway': rw.setdefault(t['ref'], []).append(g)
        if r['class'] == 'stopway': stop.append(g)
    lit = lambda p, k, h=0: LT.append((float(p[0]), float(p[1]), k, round(float(h), 2)))
    RW = {}
    for ref, G in rw.items():
        C = np.array([c for g in G for c in g.coords]); ax = max(G, key=lambda g: g.length); u = np.subtract(ax.coords[-1], ax.coords[0]); u = u / np.hypot(*u); s = C @ u; a, b = C[s.argmin()], C[s.argmax()]
        w = 60 if ref == '03/21' else 45; n0, n1 = ref.split('/'); d = {'12': (77, 0), '08': (407, 598), '03': (0, 0)}[n0]         # (displaced thresholds: the map's own pieces)
        if d_bearing(u, int(n0)) > 90: a, b, u = b, a, -u
        RW[n0] = dict(a=a, b=b, u=u, L=float(np.hypot(*(b - a))), w=w, n=(n0, n1), d=d, line=LineString([a, b]))
    runs = shapely.union_all([r['line'].buffer(r['w'] / 2, cap_style='flat') for r in RW.values()]); rsh = shapely.union_all([r['line'].buffer(r['w'] / 2 + 7.5, cap_style='flat') for r in RW.values()])      # (shoulders 7.5 m)
    stops = shapely.union_all([g.buffer(22.5, cap_style='flat') for g in stop])
    tx = [(t, g) for r, t, g in I if r['class'] in ('taxiway', 'taxilane') and g.geom_type == 'LineString' and fence.buffer(200).intersects(g)]; taxi = shapely.union_all([g.buffer(11.5) for _, g in tx]); taxi = taxi.union(runs).buffer(22).buffer(-22).difference(runs)      # (23 m wide, its corners on 22 m)
    tsh = taxi.buffer(7.5); apron = shapely.union_all([g.buffer(0) for r, t, g in I if r['class'] == 'apron']); helis = [g for r, t, g in I if r['class'] == 'helipad']
    bld = shapely.union_all([g.buffer(.1) for r, g in ap.layer('building') if g.intersects(fence)])
    rwy = runs; taxi = taxi.difference(shapely.union_all([rwy, bld])); apron = apron.difference(shapely.union_all([rwy, taxi, bld])); sh = shapely.union_all([rsh, tsh, stops]).difference(shapely.union_all([rwy, taxi, apron, bld]))
    # ---- the runways' paint
    for r in RW.values():
        w, L, u0 = r['w'], r['L'], r['u']
        for q, (o, u, dt, de) in enumerate(((r['a'], u0, r['d'][0], r['d'][1]), (r['b'], -u0, r['d'][1], r['d'][0]))):
            add = lambda s0, s1, a, b, c=W_: P.append((rect(o, u, s0, s1, a, b), c)); N = r['n'][q]
            if dt:                                                          # (before a displaced threshold: a bar 1.8 m, arrow heads, arrows along the middle)
                add(dt - 1.8, dt, -w / 2, w / 2)
                for a in np.arange(-w / 2 + 4.5, w / 2 - 1, 9): P.append((poly(o, u, [(dt - 15, a - 1.5), (dt - 3, a), (dt - 15, a + 1.5), (dt - 13, a)]), W_))
                for s in np.arange(dt - 50, 10, -45): add(s - 24, s - 9, -.45, .45); P.append((poly(o, u, [(s - 10, -2), (s, 0), (s - 10, 2)]), W_))
            m = 16 if w == 60 else 12; gp = (w - 6) / (m + 1)                   # (the threshold's stripes: 12 on 45 m, 16 on 60 m; 30 m long, 6 m after the threshold)
            for i in range(m // 2):
                for e in (-1, 1): c = e * (gp * (i + 1)); add(dt + 6, dt + 36, c - .9, c + .9)
            P.append((text(N, o + u * (dt + 48), u, 9, 4, 1), W_))         # (the number)
            add(dt + 400, dt + 460, -14, -4); add(dt + 400, dt + 460, 4, 14)      # (the aiming point: 400 m)
            for s, k in ((150, 3), (300, 2), (600, 2), (750, 1), (900, 1)):          # (the touchdown zone's pairs, coded 3-2-2-1-1)
                for i in range(k): x = 9 + i * 3; add(dt + s, dt + s + 22.5, x, x + 1.8); add(dt + s, dt + s + 22.5, -x - 1.8, -x)
            # lights: the threshold green, the end red, the approach's rows, PAPI
            n = np.array([-u[1], u[0]])
            for a in np.arange(-w / 2, w / 2 + .1, 3): lit(o + u * dt + n * a, 3); lit(o - u * 1 + n * a, 2) if a % 6 < 3 else 0
            for s in range(30, 301 if N in ('03', '30') else 721, 30):
                for a in (-1.5, -.5, .5, 1.5): lit(o + u * (dt - s) + n * a, 6) if s > dt or dt == 0 or True else 0
                if s == 300: [lit(o + u * (dt - s) + n * a, 6) for a in np.arange(-15, 16, 3)]
            for i in range(4): lit(o + u * (dt + 420) - n * (w / 2 + 15 + i * 9), 7 if i < 2 else 8)
            SG.append(('num', *(o + u * (dt + 300) - n * (w / 2 + 24)), math.atan2(u[1], u[0]), N))
        a0, a1 = 0, L; o, u = r['a'], u0; s0, s1 = r['d'][0] + 78, L - r['d'][1] - 78; other = [x['line'].buffer(x['w'] / 2 + 5) for x in RW.values() if x is not r and not (r['n'][0] == '08')]
        for s in np.arange(s0, s1 - 30, 50): P.append((rect(o, u, s, s + 30, -.45, .45), W_))      # (the middle: 30 m on, 20 m off)
        for e in (-1, 1): g = rect(o, u, 0, L, e * (w / 2) - (.9 if e > 0 else 0), e * (w / 2) + (.9 if e < 0 else 0)); P.append((g.difference(shapely.union_all(other)) if other else g, W_))
        n = np.array([-u[1], u[0]])
        for s in np.arange(0, L + 1, 60):
            for e in (-1, 1): lit(o + u * s + n * e * (w / 2 + 1.5), 1 if s > L - 600 or s < 600 else 0)
        for s in np.arange(15, L, 30): lit(o + u * s, 5)
    for g in stop:                                                          # (a stopway: yellow chevrons)
        c = np.array(g.coords); u = c[-1] - c[0]; L = np.hypot(*u); u = u / L; near = min(RW.values(), key=lambda r: r['line'].distance(Point(c[0])) + r['line'].distance(Point(c[-1]))); mid = (near['a'] + near['b']) / 2
        if (mid - c[0]) @ u < 0: c = c[::-1]; u = -u
        for s in np.arange(4, L - 22, 30):
            for e in (-1, 1): P.append((poly(c[0], u, [(s, e * 19), (s + 1.2, e * 19), (s + 20.2, 0), (s + 19, 0)]), Y_))
    # ---- the taxiways: the middle line yellow (on black where it is concrete), the edge's double line, the holding lines 90 m from a runway's middle
    mid = shapely.union_all([g for _, g in tx]); hold = shapely.union_all([r['line'].buffer(90 if r['w'] == 45 and r['n'][0] != '03' else 75, cap_style='square') for r in RW.values()])
    P.append((mid.buffer(.22, cap_style='flat').difference(runs.buffer(-9)), Y_)); edge = taxi.union(runs).union(apron.buffer(.5)).boundary.difference(rsh.union(apron.buffer(2)))
    e1 = taxi.union(runs).buffer(-.4); P.append((edge.buffer(.55).intersection(taxi).difference(edge.buffer(.2)), Y_))
    hb = hold.boundary
    for t, g in tx:
        x = g.intersection(hb)
        for p in getattr(x, 'geoms', [x]):
            if p.is_empty or p.geom_type != 'Point': continue
            s = g.project(p); a, b = np.array(g.interpolate(max(0, s - 2)).coords[0]), np.array(g.interpolate(s + 2).coords[0]); u = (b - a) / (np.hypot(*(b - a)) + 1e-9); o = np.array(p.coords[0])
            if hold.contains(Point(o - u * 3)): u = -u                            # (u: toward the runway)
            if not hold.contains(Point(o + u * 3)) or abs(1 - 0) < 0: continue
            n = np.array([-u[1], u[0]]); near = min(RW.values(), key=lambda r: r['line'].distance(p)); ang = abs(near['u'] @ u)
            if ang > .9: continue
            for q, dash in ((0, 0), (.6, 0), (1.2, 1), (1.8, 1)):
                if dash:
                    for a_ in np.arange(-11, 11, 1.8): P.append((rect(o, u, q, q + .3, a_, a_ + .9).intersection(taxi), Y_))
                else: P.append((rect(o, u, q, q + .3, -11.3, 11.3).intersection(taxi), Y_))
            for e in (-1, 1): SG.append(('hold', *(o + n * e * 17), math.atan2(u[1], u[0]), '-'.join(near['n']) + '|' + (t.get('ref') or '')))
            for a_ in np.arange(-11, 11.1, 3): lit(o + n * a_, 2)
    for t, g in tx:                                                         # (its lights: the middle green, 30 m; the edge blue, 50 m; where it is named, a sign: black on yellow)
        for s in np.arange(5, g.length, 30): lit(g.interpolate(s).coords[0], 9)
        if t.get('ref') and g.length > 60:
            s = min(g.length * .5, 90); a, b = np.array(g.interpolate(s).coords[0]), np.array(g.interpolate(s + 1).coords[0]); u = b - a; n = np.array([-u[1], u[0]]); q = a + n * 18
            if not runs.buffer(5).intersects(Point(q)): SG.append(('taxi', *q, math.atan2(u[1], u[0]), t['ref']))
    for l in getattr(edge, 'geoms', [edge]):
        for s in np.arange(10, l.length, 50): lit(l.interpolate(s).coords[0], 4)
    # ---- the stands: at the piers, one a gate; on the open aprons beside the terminal, one every 52 m
    piers = [g for r, g in ap.layer('building') if ((r['names'] or {}).get('primary') or '').startswith('Concourse')]; seen = []
    for r, t, g in I:
        if r['class'] != 'airport_gate' or g.geom_type != 'Point': continue
        nm = (t.get('ref') or '').split(',')[0]; b = min(piers, key=lambda q: q.distance(g)); core = b.buffer(-7).buffer(7); p = np.array(g.coords[0])
        if b.distance(g) > 60 or nm[1:] == '1' or any(np.hypot(*(p - q)) < 16 for q in seen): continue
        seen.append(p); bd = core.exterior; s = bd.project(g); a, c = np.array(bd.interpolate(max(0, s - 6)).coords[0]), np.array(bd.interpolate(min(bd.length, s + 6)).coords[0]); u = c - a; u = np.array([-u[1], u[0]]) / np.hypot(*u); f = np.array(bd.interpolate(s).coords[0])
        if core.contains(Point(f + u * 2)): u = -u
        ST.append(dict(name=nm, p=p.tolist(), face=f.tolist(), u=u.tolist(), nose=(f + u * 26).tolist()))
    for s in ST:
        o, u = np.array(s['face']), np.array(s['u']); a = lambda *q: P.append((rect(o, u, *q).intersection(apron.union(taxi)), Y_))
        a(26, 100, -.15, .15)
        for q in (26, 32, 38): a(q, q + .3, -2.4, 2.4)
        P.append((text(s['name'], o + u * 62 + np.array([-u[1], u[0]]) * 5, -u, 3.2, 2, .5), Y_)); rb = rect(o, u, 20, 90, -33, 33); P.append((rb.boundary.buffer(.15).intersection(apron), R_))
        for e in (-1, 1): P.append((rect(o, u, 21, 48, e * 24 - 7, e * 24 + 7).boundary.buffer(.1).intersection(apron), W_))
    far = []
    for g in getattr(apron, 'geoms', [apron]):                                 # (a long apron with no building in it: a row of stands across it)
        m = g.minimum_rotated_rectangle; c = np.array(m.exterior.coords); e = np.diff(c, axis=0); l = np.hypot(*e.T); k = int(l[:2].argmax()); Lg, Wd = l[k], l[1 - k]
        if g.area < 8000 or g.area / m.area < .55 or Wd < 60 or Lg < 90 or any(g.distance(Point(s['nose'])) < 1 for s in ST): continue
        u = e[k] / Lg; v = np.array([-u[1], u[0]]); mid_ = np.array(g.centroid.coords[0]); v = v if (c[k] + c[k + 1]) @ v / 2 < mid_ @ v else -v; o = (c[k] + c[k + 1]) / 2
        o = c[k]; v = v if (mid_ - o) @ v > 0 else -v; small = Wd < 75; step = 42 if small else 52
        for i in range(int((Lg - 20) // step)):
            q = o + u * (30 + i * step); ln = rect(q, v, 12, min(Wd, 90) - 4, -.15, .15).intersection(g)
            if ln.area < 5: continue
            P.append((ln, Y_)); far.append(q.tolist() + v.tolist()); [P.append((rect(q, v, z, z + .3, -2.4, 2.4).intersection(g), Y_)) for z in (14, 20)]; P.append((rect(q, v, 8, min(Wd, 90) - 6, -step / 2 + 2, step / 2 - 2).boundary.buffer(.12).intersection(g), R_))
    for g in helis: c = g.centroid; P.append((c.buffer(9).difference(c.buffer(8.4)), W_)); o = np.array(c.coords[0]); [P.append((rect(o, np.array([0., 1.]), a, b, x, y), W_)) for a, b, x, y in ((-3, 3, -2, -1.2), (-3, 3, 1.2, 2), (-.4, .4, -1.2, 1.2))]
    return dict(rwy=rwy, taxi=taxi, shd=sh, apron=apron, all=shapely.union_all([rwy, taxi, sh, apron]), paint=[(g, c) for g, c in P if not g.is_empty], lights=LT, signs=SG, stands=ST, far=far, rw={k: dict(a=v['a'].tolist(), b=v['b'].tolist(), L=v['L'], w=v['w']) for k, v in RW.items()})
def d_bearing(u, n): b = math.degrees(math.atan2(u[0], -u[1])) % 360; return abs((b - n * 10 - 5 + 180) % 360 - 180)
if __name__ == '__main__':
    import sys; D = make(); print({k: (len(v) if hasattr(v, '__len__') else round(v.area)) for k, v in D.items()}, D['rw'])
    from PIL import Image, ImageDraw
    x0, z0, x1, z1, s = map(float, sys.argv[1:6]) if len(sys.argv) > 5 else (7300, 6100, 12500, 9700, .25); im = Image.new('RGB', (int((x1 - x0) * s), int((z1 - z0) * s)), (150, 160, 110)); d = ImageDraw.Draw(im); f = lambda c: [((x - x0) * s, (z - z0) * s) for x, z in c]
    def dr(g, c):
        for p in getattr(g, 'geoms', [g]):
            if p.geom_type == 'Polygon': d.polygon(f(p.exterior.coords), fill=c); [d.polygon(f(q.coords), fill=(150, 160, 110) if c[0] < 200 or 1 else c) for q in p.interiors] if c[0] < 200 else 0
    for k, c in (('shd', (110, 105, 100)), ('apron', (170, 170, 165)), ('taxi', (90, 90, 90)), ('rwy', (55, 55, 58))): dr(D[k], c)
    for g, c in D['paint']: dr(g, [(255, 255, 255), (255, 200, 0), (0, 0, 0), (230, 30, 30), (0, 0, 255)][c])
    im.save(sys.argv[6] if len(sys.argv) > 6 else '/tmp/air.png')

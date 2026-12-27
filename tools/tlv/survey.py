#!/usr/bin/env python3
"""A crossing read point by point from the municipality's aerial picture (tools/tlv/survey/*.json, metres of the game): its kerbs, islands,
crossings, lines and arrows, and the lanes its roads really have. Where there is one it comes before OpenStreetMap (ROADS_RULES.md, 0a).
  python tools/tlv/survey.py   once after azrieli.py: the levels (roads_src.json.gz, az.json.txt); then roads_build.py
  lines(J)      the roads' own lines and lanes there (roads_align.py)
  paint(...)    what is drawn there (roads_steps.py)"""
import glob, gzip, json, math, os
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union, substring
D = os.path.dirname(os.path.abspath(__file__)); OUT = D + '/../../city/assets/tlv'
ALL = [json.load(open(f)) for f in sorted(glob.glob(D + '/survey/*.json'))]
AREA = [Polygon(s['area']) for s in ALL]; EDGES = {int(k) for s in ALL for k in s['edges']}
def inside(x, z, m=.5): return any(a.distance(Point(x, z)) < m for a in AREA)
d10 = lambda P: [[round(x * 10, 2), round(z * 10, 2)] for x, z in P]
def tag(s, i): return s['ramps'].get('ids', {}).get(str(i))
def lines(J):
    E, N = J['edges'], J['nodes']
    for s in ALL:
        for n, p in s['nodes'].items(): N[int(n)]['x'], N[int(n)]['z'] = p[0] * 10, p[1] * 10
        ex = [(int(k), v) for k, v in s['edges'].items()]
        if J.get('survey'):
            r = s['ramps']; n = N[r['from']]; n['x'], n['z'] = r['at'][0] * 10, r['at'][1] * 10
            for g in r['legs']:
                i = next(i for i, e in enumerate(E) if e.get('sv') == g['edge']); m = N[E[i]['b']]; m['x'], m['z'] = g['to'][0] * 10, g['to'][1] * 10; ex.append((i, dict(p=g['p'], lf=2, lw=g['lw'])))
            m = N[E[s['drop']['edge']]['a']]; m['x'], m['z'] = s['drop']['at'][0] * 10, s['drop']['at'][1] * 10
        for k, v in ex:
            e = E[k]; e['p'] = d10(v['p']); e['tag'] = 1; e['sv1'] = 1
            for a in ('pl', 'pr', 'cl', 'cr'): e.pop(a, None)
            if 'lf' in v: e['lf'], e['lb'], e['lw'] = v['lf'], 0, v['lw']; e['w'] = round(v['lf'] * v['lw'], 2); e.pop('tl', None); e['bf'] = 1 if e.get('bl') and e['lf'] > 2 and k not in s.get('nobus', []) else 0; e['bb'] = 0; e['tf'] = e['tb'] = ''; e.pop('nm', None); e.pop('pk', None)
        if J.get('survey'):                        # (the street that stops at the pavement: what is left of its line; the ramp that ends where its legs begin)
            for k, at, end in ((s['drop']['edge'], s['drop']['at'], 'b'), (s['ramps']['of'], s['ramps']['at'], 'a')):
                q = LineString([(x / 10, z / 10) for x, z in E[k]['p']]); t = q.project(Point(at)); q = substring(q, t, q.length) if end == 'b' else substring(q, 0, t); c = list(q.coords); c[0 if end == 'b' else -1] = tuple(at); E[k]['p'] = d10(c)
def polys(g): return [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > .05]
def shapes(s):                                     # (asphalt, the paved middles, the level way through, the islands walked on, the earth)
    under = unary_union([Polygon([(x - v * q + u * p, z + u * q + v * p) for p, q in ((-w / 2, l + .2), (w / 2, l + .2), (w / 2, h - .2), (-w / 2, h - .2))]) for x, z, u, v, l, h, w in map(crossing, s['cross'])])      # (stripes are painted on asphalt: the kerb goes round them)
    P = lambda r: Polygon(r).buffer(0).buffer(.25, join_style=1).buffer(-.5, join_style=1).buffer(.25, join_style=1); A = Polygon(s['area'])
    ro = unary_union([P(s['road']), under])
    fl = Polygon(s['flush']); mid = unary_union([P(s['median']), P(s['bridge']), fl]); isl = unary_union([P(i) for i in s['islands']]).difference(under); mid = mid.difference(under); gr = unary_union([Polygon(g) for g in s['green']])
    return A, ro.difference(unary_union([mid, isl])).intersection(A), mid.intersection(A), fl, isl, gr.difference(ro)
def crossing(c):                                   # (as roads_steps.py keeps one: [x, z, ux, uz, from, to, width], u the way the cars go)
    a, b = c['a'], c['b']; l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, d[1], -d[0], -l / 2, l / 2, c['w']]
# ---- once: where the streets are level and where they go down
def levels():
    f = D + '/roads_src.json.gz'; J = json.loads(gzip.open(f).read()); A = json.load(open(OUT + '/az.json.txt'))
    if J.get('survey'): print('the levels are in already'); return
    E, N = J['edges'], J['nodes']; YT = A['yt']
    for s in ALL:
        r = s['ramps']; o = E[r['of']]; n = N[r['from']]; q = LineString([(x / 10, z / 10) for x, z in o['p']]); t = q.project(Point(r['at'])); f_ = o['yp'][-1][0] / q.length; L0 = t * f_
        yo = next(a[1] + (b[1] - a[1]) * (L0 - a[0]) / (b[0] - a[0]) for a, b in zip(o['yp'], o['yp'][1:]) if a[0] <= L0 <= b[0]); up = r['y'] - yo
        o['yp'] = [[d, round(y + up * (lambda v: v * v * (3 - 2 * v))(min(1, max(0, (d - L0 + 110) / 110))), 3)] for d, y in o['yp'] if d < L0 - 1] + [[round(L0, 1), r['y']]]; n['y'] = r['y']
        for g in r['legs']:
            m, k = len(N), len(E); L_ = LineString(g['p']).length; N.append(dict(x=g['to'][0] * 10, z=g['to'][1] * 10, e=[k, g['edge']], az=1))
            E.append(dict({a: b for a, b in E[g['edge']].items() if a != 'yp'}, a=r['from'], b=m, sv=g['edge'], lf=2, lb=0, lanes=2, lw=g['lw'], w=2 * g['lw'], p=d10(g['p']), yl=1, yp=[[round(L_ * i / 20, 1), round(r['y'] * (1 - i / 20) ** 1.2, 3)] for i in range(21)]))
            E[g['edge']]['a'] = m; n['e'] = [k if v == g['edge'] else v for v in n['e']]
        for k in s['levelNodes']: N[k].pop('y', None)
        so = E[s['south']]; y0 = so['yp'][0][1]; so['yp'] = [[d, round(min(0, y - y0 * max(0, 1 - d / 120)), 3)] for d, y in so['yp']]
        for k in s['level']: E[k].pop('yp', None); E[k].pop('yl', None)
        d = s['drop']; m = len(N); old = E[d['edge']]['a']; N.append(dict(x=d['at'][0] * 10, z=d['at'][1] * 10, e=[d['edge']], az=1)); N[old]['e'].remove(d['edge']); E[d['edge']]['a'] = m
        # the trench, the ramps' ground, the walls
        rnd = lambda q: [[round(a, 2), round(b, 2)] for a, b in q]
        tr = Polygon(A['trench'][0], A['trench'][1:]); legs = unary_union([LineString(g['p']).buffer(g['lw'] + .45, cap_style=2) for g in r['legs']]).buffer(2, join_style=2).buffer(-2, join_style=2)
        t2 = unary_union([tr.difference(Polygon(s['flat'])), legs]).buffer(.05).buffer(-.05); t2 = max(polys(t2), key=lambda g: g.area).simplify(.05); old = tr.boundary; new = t2.boundary
        A['trench'] = [rnd(list(t2.exterior.coords)[:-1])] + [rnd(list(h.coords)[:-1]) for h in t2.interiors if Polygon(h).area > 60]
        dk = [Polygon(p) for p in A['deck']]; big = max(range(len(dk)), key=lambda i: dk[i].intersection(Polygon(s['deck'])).area); was = dk[big].boundary; dk[big] = max(polys(unary_union([dk[big], Polygon(s['deck'])]).buffer(.6, join_style=2).buffer(-.6, join_style=2)), key=lambda g: g.area)
        dk = [g for i, g in enumerate(dk) if i == big or not (g.area < 400 and Polygon(s['flat']).contains(g.centroid))]; A['deck'] = [rnd(list(g.exterior.coords)[:-1]) for g in dk]; dku = unary_union(dk)
        road = {k: LineString(g['p']) for k, g in enumerate(r['legs'])}; low = [(LineString([p[:2] for p in q['p']]), q) for q in A['ramps']]
        gone = set(s['level']); A['ramps'] = [q for q in A['ramps'] if q['k'] not in gone]
        def heights(k):
            e = E[k]; q = LineString([(x / 10, z / 10) for x, z in e['p']]); ln = e['yp'][-1][0]; c = max(2, int(ln / 8)); return [[round(q.interpolate(i / c, normalized=True).x, 2), round(q.interpolate(i / c, normalized=True).y, 2), round(next(a[1] + (b[1] - a[1]) * (i / c * ln - a[0]) / (b[0] - a[0]) for a, b in zip(e['yp'], e['yp'][1:]) if i / c * ln <= b[0] + .06), 2)] for i in range(c + 1)]
        q_ = LineString([(x / 10, z / 10) for x, z in o['p']]); o['p'] = d10(list(substring(q_, 0, t).coords)[:-1] + [tuple(r['at'])])
        for q in A['ramps']:
            if q['k'] in (r['of'], s['south']): q['p'] = heights(q['k'])
        A['ramps'] += [dict(k=k, p=heights(k), w=E[k]['w'], t=1) for k in range(len(E) - len(r['legs']), len(E))]
        fz = Polygon(s['flat']).buffer(.6); lz = legs.buffer(3.6); keep = []
        for p in A['par']:
            m = Point((p[0] + p[2]) / 2, (p[1] + p[3]) / 2); k = p[6] % 10
            if k == 0 and new.distance(m) > .3: continue
            if k == 2 and dku.boundary.distance(m) > .3: continue
            if k == 3 and (fz.contains(m) or lz.contains(m)): continue
            keep.append(p)
        def seg(R, st):
            R = list(R)
            for a, b in zip(R, R[1:]):
                n_ = max(1, round(math.dist(a, b) / st))
                for i in range(n_): yield [a[j] + (b[j] - a[j]) * i / n_ for j in (0, 1)], [a[j] + (b[j] - a[j]) * (i + 1) / n_ for j in (0, 1)]
        rm = [(LineString([p[:2] for p in q['p']]), q) for q in A['ramps']]
        for R in [t2.exterior] + list(t2.interiors):
            for a, b in seg(R.coords, 4):
                m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                if old.distance(m) < .3: continue
                mouth = any(l.distance(m) < q['w'] / 2 - .2 for l, q in rm); keep.append([*[round(v, 2) for v in (*a, *b)], 0, 0, (10 if dku.buffer(-.3).contains(m) else 0) + (120 if mouth else 0)])
        for a, b in seg(dk[0 if False else next(i for i, g in enumerate(dk) if g.intersects(Polygon(s['deck'])))].exterior.coords, 4):
            m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if was.distance(m) > .3 and t2.buffer(-.2).contains(m): keep.append([*[round(v, 2) for v in (*a, *b)], 0, 0, 2])
        for i, g in enumerate(r['legs']):          # (a parapet on the legs' free sides, where the trench beside them is open)
            q = rm[len(rm) - len(r['legs']) + i]
            for sg in (1, -1):
                for a, b in seg(q[0].offset_curve(sg * (g['lw'] + .3)).coords, 6):
                    m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    if not t2.buffer(-.5).contains(m) or any(l is not q[0] and l.distance(m) < k['w'] / 2 + .3 for l, k in rm): continue
                    y = [min(q[1]['p'], key=lambda p: math.dist(p[:2], c))[2] for c in (a, b)]; keep.append([*[round(v, 2) for v in (*a, *b)], *y, 3])
        A['par'] = keep; Z0 = Polygon([(1160, -950), (2600, -950), (2600, 1720), (1160, 1720)]); A['land'] = [[rnd(list(h.coords)[:-1]) for h in [g.exterior] + list(g.interiors)] for g in polys(Z0.difference(unary_union([t2] + [Polygon(c) for c in A['cut']]))) if g.area > .5]
        have = unary_union([Polygon(g[0], g[1:]).buffer(0) for g in A['lot2']]); A['lot2'] += [[rnd(list(Polygon(q).exterior.coords)[:-1])] + ([rnd(s['strip'])] if Polygon(q).contains(Polygon(s['strip'])) else []) for q in s['lots'] if not have.intersects(Polygon(q).buffer(-1))]; A['bays'] += s['bays']; A['lines'] += [[round(x + math.sin(a) * p + math.cos(a) * o, 2), round(z + math.cos(a) * p - math.sin(a) * o, 2), round(x - math.sin(a) * p + math.cos(a) * o, 2), round(z - math.cos(a) * p - math.sin(a) * o, 2)] for x, z, a in s['bays'] for p in (2.5,) for o in (-1.18, 1.18)]      # (the car park beside it)
        rd = unary_union([Polygon(s['road']).buffer(0)] + [Polygon(q) for q in s['lots']]).buffer(.6); A['earth'] = [[rnd(list(h.coords)[:-1]) for h in [g.exterior] + list(g.interiors)] for e in A['earth'] for g in polys(Polygon(e[0], e[1:]).buffer(0).difference(rd))]
        gf = D + '/az_gaps.json'; G = json.load(open(gf)); no = unary_union([Polygon(s['area']), Polygon(s['flat']), legs]).buffer(3); json.dump([g for g in G if not no.intersects(LineString([p[:2] for p in g]))], open(gf, 'w'))
    J['survey'] = 1; open(f, 'wb').write(gzip.compress(json.dumps(J, ensure_ascii=False, separators=(',', ':')).encode(), 9, mtime=0)); json.dump(A, open(OUT + '/az.json.txt', 'w'), ensure_ascii=False, separators=(',', ':')); print('levels in:', len(E), 'roads', len(N), 'nodes, trench', round(t2.area))
if __name__ == '__main__': levels()

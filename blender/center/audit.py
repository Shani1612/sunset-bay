from meshkit import cross, sub, dot
# (only with CTR_AUDIT=1: what is wrong inside, floor by floor. Run by make_outside.py at its end, in its names)
# no floor or ceiling where one walks, an edge one falls from, and things from outside that stand in the way
def tri2(P): q = Polygon([(p[0], p[2]) for p in P]); return q if q.is_valid and q.area > 1e-5 else None
FL, CE, ST = {}, {}, {}; YS = (-4.86, .14, 5.12, 10.12)
for (z, m), b in K.g.items():
    p = b['p']; I = b['i']; ins = re.match(r'(GA|GB|HA|HB)', z)
    for i in range(0, len(I), 3):
        T = [p[I[i + j]] for j in range(3)] if isinstance(p[0], (tuple, list)) else [p[3 * I[i + j]:3 * I[i + j] + 3] for j in range(3)]
        n = cross(sub(T[1], T[0]), sub(T[2], T[0])); L_ = math.sqrt(dot(n, n)) or 1; ny = n[1] / L_; y0_, y1_ = min(t[1] for t in T), max(t[1] for t in T)
        for y in YS:
            if ins and ny > .7 and abs(y0_ - y) < .08: q = tri2(T); q and FL.setdefault(y, []).append(q)
            if ny < -.7 and y + 2.2 < y0_ < y + 4.6: q = tri2(T); q and CE.setdefault(y, []).append(q)
            if not ins and y > 5 and y1_ > y + .015 and y0_ < y + 2.6: ST.setdefault(y, []).append((LineString([(t[0], t[2]) for t in T] + [(T[0][0], T[0][2])]).buffer(.01) if abs(ny) < .7 else tri2(T), z + ' ' + m))
rp = lambda q: (round(q.area, 2), [round(v, 1) for v in q.bounds])
VD = {-4.86: unary_union([V1, V0A if 'V0A' in globals() else Point(0, 0)])}
for y in YS:
    Lv = unary_union([Polygon(l['ring'], l['holes']).buffer(0) for l in OUT['lv'] if abs(l['y'] - y) < .1]); f = unary_union(FL.get(y, [])); c = unary_union([q.buffer(.02) for q in CE.get(y, [])])
    print('floor', y, 'area', round(Lv.area)); shops_ = unary_union([Polygon(s['r']).buffer(.05) for s in OUT['sh'] if abs(s['y'] - y) < .3])
    print('  no floor', [rp(q) for q in sorted(polys(Lv.difference(f.buffer(.03)).buffer(-.02)), key=lambda q: -q.area) if q.area > .04][:14])
    print('  no ceiling', [rp(q) for q in sorted(polys(Lv.difference(c).buffer(-.03)), key=lambda q: -q.area) if q.area > .05][:14])
    so = unary_union([Polygon(r).buffer(.3) for r, h, y0_ in OUT['solids'] if y0_ < y + .6 and h > y + .5]); rm = unary_union([LineString([(r['a'][0], r['a'][2]), (r['b'][0], r['b'][2])]).buffer((r.get('w') or 1.2) / 2 + .35, cap_style='square') for r in OUT['ramps'] if min(abs(r['a'][1] - y), abs(r['b'][1] - y)) < .5] or [Point(0, 0)])
    oldw = unary_union([Polygon(DZ['foot'][i]).buffer(.35) for i in OUT['keep'] if DZ['y0'][i] < y + .6 and DZ['h'][i] > y + .5])
    if y > 5: print('  open edges', [(round(l.length, 1), [round(v, 1) for v in l.bounds]) for l in sorted(lm(Lv.buffer(.03).buffer(-.03).boundary.difference(unary_union([so, rm, oldw, shops_]))), key=lambda l: -l.length) if l.length > .25][:18])
    hit = {}
    for q, nm in ST.get(y, []):
        if q is not None and q.intersects(Lv.buffer(-.35)): b = q.intersection(Lv.buffer(-.35)).bounds; o = hit.get(nm); hit[nm] = b if not o else (min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3]))
    print('  from outside', {k: [round(v, 1) for v in b] for k, b in hit.items()})

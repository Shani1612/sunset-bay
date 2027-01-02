#!/usr/bin/env python3
"""The airport's car parks: their places, storeys, ramps, bays, barriers and the ways in and out. -> raw-ap/parking.json (for blender/make_parking.py)
and city/assets/airport/parking.json.txt (the game: city/airport/parking.js). After net.py and blds.py. Everything stands where OpenStreetMap has it
(parking, lift_gate, toll_booth, parking_entrance, the ramps' own lines); what it has not is decided by rule and marked est=1 (PARKING_LOG.md)."""
import collections as C, heapq, json, math, os, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import ap
H = 2.95; HC = 2.5                                                          # a storey's height, and what is free under its beams
r1 = lambda v, n=2: round(float(v), n)
def fr(name):                                                              # a T3 car park's own axes: s along it (to the north-east), t to its right
    m = ap.osm(ap.GAR[name]).buffer(0).minimum_rotated_rectangle; c = np.array(m.exterior.coords); e = max((c[1] - c[0], c[2] - c[1]), key=lambda a: np.hypot(*a)); u = e / np.hypot(*e); u = u if u[1] < 0 else -u; n = np.array([-u[1], u[0]]); return np.array(m.centroid.coords[0]), u, n
def near_at(l, p): return float(l.project(Point(p)))
def right(P, o):                                                            # (a lane o metres right of a line)
    if abs(o) < .05: return P
    Q = []
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; d = math.dist(a[:2], b[:2])
        if d > 1e-6: Q.append((p[0] - (b[1] - a[1]) / d * o, p[1] + (b[0] - a[0]) / d * o, p[2]))
    return Q
class Net:
    def __init__(s):
        s.E = [e for e in ap.raw('net') if e['k'] != 'rail']; s.L = [LineString(e['P']) for e in s.E]; s.T = shapely.STRtree(s.L); s.out = C.defaultdict(list); s.inn = C.defaultdict(list); s.X = {}
        for k, e in enumerate(s.E):
            P = [(float(x), float(z), float(y)) for (x, z), y in zip(e['P'], e['y'])]; s.X[e['i']] = P[0]; s.X[e['j']] = P[-1]
            if e['lf']: s.add(e['i'], e['j'], P, e)
            if e['lb']: s.add(e['j'], e['i'], P[::-1], e)
    def add(s, a, b, P, e=None, off=0.):
        if e is not None: off = ((e['lf'] + e['lb']) * e['lw'] / 2 - e['lw'] / 2) if e['lf'] + e['lb'] > 1 else 0.
        L = sum(math.dist(p[:2], q[:2]) for p, q in zip(P, P[1:])); w = L * (1 if e is None or e['c'] == 'service' else 1.2); s.X[a] = P[0]; s.X[b] = P[-1]; P = right(P, off); s.out[a].append((b, P, w, e)); s.inn[b].append((a, P, w, e))
    def two(s, a, b, P): s.add(a, b, P, None, 1.4); s.add(b, a, P[::-1], None, 1.4)
    def near(s, p, d=6):
        b = None
        for n, q in s.X.items():
            v = math.dist(p, q[:2])
            if v < d: d = v; b = n
        return b
    def y(s, k, v): e = s.E[k]; S = np.r_[0, np.cumsum(np.hypot(*np.diff(e['P'], axis=0).T))]; return float(np.interp(v, S, e['y']))
    def reach(s, src, G, lim=1e9, stop=None):
        D = {src: 0}; B = {}; Q = [(0, src)]
        while Q:
            d, n = heapq.heappop(Q)
            if d > D[n]: continue
            for m, P, w, e in G[n]:
                if d + w < lim and d + w < D.get(m, 1e9): D[m] = d + w; B[m] = (n, P); heapq.heappush(Q, (d + w, m))
        return D, B
def way(B, a, b):                                                          # the line from a to b, by what reach() left behind
    O = []; n = b
    while n != a:
        if n not in B: return None
        m, P = B[n]; O.append(P); n = m
    R = []
    for P in O[::-1]: R += P if not R else P[1:]
    return R
# ---- the car parks of many storeys
def strip(P, w):                                                            # a line's own strip, as a polygon
    return LineString([p[:2] for p in P]).buffer(w / 2, cap_style='flat', join_style='mitre')
def t3(name, N):
    """Kerem and Pardes: five storeys (the ground, three over it and the roof): OpenStreetMap has the outline, and along the outer long side four straight
    ramps one after another, each with its level's number and the short bridge into that storey."""
    o, u, n = fr(name); K = name == 'kerem'; W = lambda s_, t_: o + u * s_ + n * t_; R = lambda s0, t0, s1, t1: Polygon([W(s0, t0), W(s1, t0), W(s1, t1), W(s0, t1)]); sg = -1 if K else 1
    body = R(-74.4, -25.9, 74.4, 25.9) if K else R(-72.6, -33.2, 72.6, 17.6); mid = 0. if K else -7.8; wings = [] if K else [R(-72.6, 17.5, -58.6, 35.2), R(59.6, 17.5, 72.4, 33.4)]; tr = -38.4 if K else 28.4; te = -25.9 if K else 17.6
    at = [-61.35, -32.4, -3.25, 24.1, 51.9] if K else [-62., -34.35, -5.45, 24.6, 49.6]; lw = 5.8     # (where each level's bridge is)
    out = dict(id=name, n='חניון כרם' if K else 'חניון פרדס', en='Kerem' if K else 'Pardes', cap=1016, src=ap.GAR[name], o=[*map(r1, o)], u=[*map(lambda v: r1(v, 5), u)], ramps=[], dk=[], H=H)
    j0 = N.near(W(at[0], tr), 12); y0 = N.X[j0][2] if j0 else float(np.mean([N.X[q][2] for q in [N.near(W(at[0], tr), 30)]])); out['y'] = Y = round(y0 + .03, 2); base = unary_union([body] + wings)
    link = [R(a + .35, te - .2, b - .35, te + (-1 if te < 0 else 1) * 5) for a, b in []]
    dk = [unary_union([base, R(at[0] - lw / 2, te - sg * .1, at[0] + lw / 2, tr + sg * 3.1)] if K else [base])]; flights = []
    for k in range(1, 5): dk.append(unary_union([base, R(at[k] - lw / 2, te - sg * .1, at[k] + lw / 2, tr + sg * 3.1)]))
    for k in range(4): a, b = at[k] + (lw / 2 if k or K else lw / 2 + .4), at[k + 1] - lw / 2; flights.append([(*W(a, tr), Y + H * k), (*W(a + 1.6, tr), Y + H * k + .09), (*W(b - 1.6, tr), Y + H * (k + 1) - .09), (*W(b, tr), Y + H * (k + 1))])
    out['ramps'] = [dict(w=6.2, p=f) for f in flights]
    # the aisles: three along, one across at each end
    A = [mid - 16, mid, mid + 16]; ss = np.linspace(-61.5, 61.5, 25); ng = lambda k, i, j: f'{name}{k}_{i}_{j}'
    for k in range(5):
        y = Y + H * k; P = lambda s_, t_: (*W(s_, t_), y)
        for i, t in enumerate(A):
            for j in range(24): N.two(ng(k, i, j), ng(k, i, j + 1), [P(ss[j], t), P(ss[j + 1], t)])
        for j in (0, 24):
            for i in (0, 1): N.two(ng(k, i, j), ng(k, i + 1, j), [P(ss[j], A[i]), P(ss[j], A[i + 1])])
        i = 0 if K else 2; j = int(np.argmin(abs(ss - at[k]))); c = f'{name}r{k}'; N.X[c] = P(at[k], tr); N.two(c, ng(k, i, j), [P(at[k], tr), P(at[k], A[i] + sg * 4), P(ss[j], A[i])])
        if k: f = flights[k - 1]; N.two(f'{name}r{k-1}', c, [N.X[f'{name}r{k-1}']] + f + [N.X[c]])
    if j0: N.two(j0, f'{name}r0', [N.X[j0], N.X[f'{name}r0']])
    extra = []
    if K:                                                                    # (the second way in, from the south, under the lift's bridge: OSM parking_entrance)
        e = N.near(W(-57, 27.5), 14)
        if e: N.add(e, ng(0, 2, 0), [N.X[e], (*W(-60, 25), Y), (*W(ss[0], A[2]), Y)]); extra.append((-60., 25.9, 1))
    else:                                                                    # (and Pardes's way out at the ground: one way, through its south side)
        e = N.near(W(-61.5, -37.), 14) or N.near(W(-113, -35), 12)
        if e: N.add(ng(0, 0, 0), e, [(*W(ss[0], A[0]), Y), (*W(-61.5, -33), Y), N.X[e]]); extra.append((-61.5, -33.2, 1))
    # the bays: six rows along, and a row at each end
    lk = ([(59.2, 72.3), (1, 16.2), (-57, -41.5)] if K else [(50.9, 65.6), (-4.4, 9.1), (-65.6, -49.2)]); ts = (25.9 if K else -33.2)      # (the lifts' lobbies: where the map has the three short links)
    for k in range(5):
        y = Y + H * k; B = []
        def row(s0, s1, t, face):
            m = int((s1 - s0) // 2.5); off = ((s1 - s0) - m * 2.5) / 2
            for q in range(m):
                s_ = s0 + off + 2.5 * (q + .5)
                if abs(s_ - at[k]) < lw / 2 + 1.35 and (t < 0) == (te < mid) and abs(t - te) < 7: continue
                if any(a - .6 < s_ < b + .6 for a, b in lk) and abs(t - ts) < 7 and min(abs(s_ - (a + b) / 2) for a, b in lk) < 2.6: continue      # (the way to the lifts)
                if k == 0 and any(abs(s_ - a) < 4.2 and abs(t - b) < 7 for a, b, c_ in extra): continue
                p = W(s_, t); d = n * face; B.append([r1(p[0]), r1(p[1]), r1(math.atan2(d[1], d[0]))])
        for t, f in ((mid - 21.8, -1), (mid - 10.3, 1), (mid - 5.6, -1), (mid + 5.6, 1), (mid + 10.3, -1), (mid + 21.8, 1)): row(-43.75, 43.75, t, f)       # (the map has 1016 places: 203 a storey; the ends stay free to turn)
        out['dk'].append(dict(y=round(y, 2), o=[[r1(x), r1(z)] for x, z in dk[k].exterior.coords[:-1]], b=B))
    out['col'] = [[*map(r1, W(s_, mid + t))] for s_ in np.arange(-60, 61, 7.5) for t in (-24.9, -7.95, 7.95, 24.9) if not (abs(t) < 20 and abs(s_) > 56) and not (abs(t) > 20 and any(abs(s_ - a) < 3.9 for a in at) and (t < 0) == (te < mid))]
    # the lifts' and stairs' towers, in half of each link; the other half is the bridge to the raised walk (OSM: layer 1)
    sg2 = 1 if K else -1; tf = ts + sg2 * 5.2; wy = Y + H; st = ap.osm('w198215706' if K else 'w198215708').buffer(0); q = [W(s_, 0) for s_ in (0, 1)]; out['tw'] = []; walk = [st]
    for a, b in lk:
        m = (a + b) / 2; s0, s1 = m - 6.4, m - .2; out['tw'].append(dict(p=[[*map(r1, W(x, t))] for x, t in ((s0, ts + sg2 * .25), (s1, ts + sg2 * .25), (s1, tf), (s0, tf))], f=[*map(r1, W((s0 + s1) / 2, ts + sg2 * .25))], a=r1(math.atan2(*(-n * sg2)[::-1]), 4), at=[*map(r1, W((s0 + s1) / 2, ts - sg2 * 1.1))])); walk.append(R(m + .1, ts, m + 5.6, (31.2 if K else -48) + sg2 * .3))
    WK = unary_union(walk).buffer(.02, join_style='mitre').buffer(-.02, join_style='mitre'); WK = max(getattr(WK, 'geoms', [WK]), key=lambda g: g.area); ends = []; c = np.array(st.centroid.coords[0]); sc, tc = float((c - o) @ u), float((c - o) @ n); S_ = [float((np.array(v) - o) @ u) for v in st.exterior.coords]
    for e, x in ((-1, min(S_)), (1, max(S_))):                             # (a wide stair down at each end)
        g0 = N.near(W(x + e * 9, tc), 40); gy = N.X[g0][2] + .14 if g0 else Y; r = (wy - gy) * 1.9; ends.append(dict(w=3.2, st=1, p=[(*W(x - e * .05, tc), wy), (*W(x + e * r, tc), gy)]))
    out['stairs'] = ends; out['walk'] = dict(y=r1(wy), o=[[r1(x), r1(z)] for x, z in WK.exterior.coords[:-1]], st=[[r1(x), r1(z)] for x, z in st.exterior.coords[:-1]], door=[[*map(r1, W((a + b) / 2 + 2.85, ts))] for a, b in lk]); out['c'] = [r1(sc), r1(tc)]
    out['ar'] = [[*map(r1, W(s_, t + 1.45 * f)), r1(math.atan2(*(u * f)[::-1]))] for t in A for f in (1, -1) for s_ in (-36, -12, 12, 36)]; nn = lambda f: r1(math.atan2(*(n * f)[::-1]))
    out['hg'] = [[*map(r1, W(at[0], te)), nn(-sg)]] + [[*map(r1, W(a, b)), nn(1)] for a, b, c_ in extra]; out['ki'] = [[*map(r1, W((a + b) / 2 + 3.2, ts - sg2 * .55)), nn(-sg2)] for a, b in lk]
    out['lk'] = [[a, b, ts, (31.2 if K else -48)] for a, b in lk]; out['mid'] = mid; out['at'] = at; out['tr'] = tr; out['te'] = te; out['open'] = [[a, b] for a, b, c_ in extra]; return out
def t1(N):
    """Terminal 1's: a bent house with a one-way round and two spiral ramps, up at its east end and down at its west (the map draws both, turn by turn)."""
    g = ap.osm(ap.GAR['t1']).buffer(0); S = {i: [] for i in ('w1165480683', 'w1165480685', 'w1165480690', 'w1165480688')}
    for r, l in ap.layer('segment'):
        i = str(r['sources'][0]['record_id']).split('@')[0]
        if i in S: S[i].append(np.array(l.coords))
    loop = shapely.ops.linemerge([LineString(p) for p in S['w1165480683']]); cross = LineString(S['w1165480685'][0]); up, dn = LineString(S['w1165480690'][0]), LineString(S['w1165480688'][0])
    cu, cd, R = np.array([11639.5, 9333.6]), np.array([11523., 9273.1]), 7.1; a_in = N.near(up.coords[0], 12); a_out = N.near(dn.coords[-1], 12); Y = round(N.X[a_in][2] + .03, 2); out = dict(id='t1', n='חניון טרמינל 1', en='Terminal 1', cap=1400, src=ap.GAR['t1'], o=[*map(r1, g.centroid.coords[0])], u=[1, 0], H=H, y=Y, ramps=[], dk=[])
    ang = lambda c, p: math.atan2(p[1] - c[1], p[0] - c[0]); ring = lambda c, a: c + R * np.array([math.cos(a), math.sin(a)]); A = Point(11661.9, 9335.7); B = Point(11527.1, 9251.6)
    LP = [(float(x), float(z)) for x, z in shapely.segmentize(loop, 5).coords]; LP = [LP[0]] + [p for a, p in zip(LP, LP[1:]) if math.dist(a, p) > .8]; closed = math.dist(LP[0], LP[-1]) < 2; M = len(LP) - 1; ng = lambda k, i: f't1_{k}_{i % M if closed else i}'
    ia = min(range(M), key=lambda i: math.dist(LP[i], A.coords[0])); ib = min(range(M), key=lambda i: math.dist(LP[i], B.coords[0])); ic, id_ = [min(range(M), key=lambda i: math.dist(LP[i], q)) for q in cross.coords]
    sgn = lambda c, l: np.sign(sum((a[0] - c[0]) * (b[1] - c[1]) - (a[1] - c[1]) * (b[0] - c[0]) for a, b in zip(l.coords, l.coords[1:]) if math.dist(a, c) < 9))
    # up: in at the map's point, one turn a storey, off towards the round at each
    d = sgn(cu, up); t0 = ang(cu, (11631.6, 9330.2)); te = ang(cu, (11641.6, 9340.4)); f = ((te - t0) * d) % (2 * math.pi); T_ = np.r_[np.arange(0, f + 2 * math.pi * 4, math.pi / 12), f + 2 * math.pi * 4, f + 2 * math.pi * 4 + np.arange(.2, 1.3, .2)]; yq = np.interp(T_, [.0, .15] + [f + 2 * math.pi * k for k in range(1, 5)], [0, 0] + [H * k for k in range(1, 5)]); uh = [(*ring(cu, t0 + d * t), Y + y) for t, y in zip(T_, yq)]; out['ramps'].append(dict(w=4.4, p=uh, c=[*cu, R]))
    pos = lambda t: (*ring(cu, t0 + d * t), Y + float(np.interp(t, T_, yq))); N.X['t1u'] = pos(0); gnd = [(*map(float, q), Y) for q in up.coords if math.dist(q, cu) > 7.6 and q[0] < 11634]; N.add(a_in, 't1u', [N.X[a_in]] + gnd + [pos(0)]); last = 't1u'; tl = 0; spur = []
    for k in range(1, 5):
        te_ = f + 2 * math.pi * k; N.add(last, f't1u{k}', [pos(t) for t in np.r_[np.arange(tl, te_, math.pi / 12), te_]]); last = f't1u{k}'; tl = te_; p = pos(te_)[:2]; q = (11651.8, 9337.9); N.add(last, ng(k, ia), [(*p, Y + H * k), (*q, Y + H * k), (*LP[ia], Y + H * k)]); spur.append(strip([p, q, LP[ia]], 4.6))
    # the ground's own way in and out (OSM parking_entrance 11641,9311 and 11544,9258)
    for a, b, q in ((N.near((11627.4, 9303.5), 9) or N.near((11621., 9306.6), 9), 'in', (11634., 9300.2)), (N.near((11627.2, 9318.2), 9) or N.near((11609.1, 9328.4), 12), 'in', (11640.9, 9310.6)), (N.near((11542.1, 9277.), 9), 'out', (11544., 9258.2)), (N.near((11484.8, 9252.5), 9) or N.near((11474.2, 9265.7), 9), 'out', (11487.5, 9250.5)), (N.near((11487.7, 9272.1), 9), 'out', (11494.6, 9264.4))):
        if a: i = min(range(M), key=lambda i: math.dist(LP[i], q)); P = [N.X[a], (*q, Y), (*LP[i], Y)]; N.add(a, ng(0, i), P) if b == 'in' else N.add(ng(0, i), a, P[::-1])
    # down: on at each storey, and off at the ground
    d = sgn(cd, dn); t0 = ang(cd, (11530.1, 9274.8)); te = ang(cd, (11529.6, 9267.4)); f = ((te - t0) * d) % (2 * math.pi); T2 = np.arange(0, 2 * math.pi * 3 + f + 1e-6, math.pi / 12); T2 = np.r_[T2, 2 * math.pi * 3 + f]; yd = np.interp(T2, [2 * math.pi * k for k in range(4)] + [2 * math.pi * 3 + f - .1], [H * (4 - k) for k in range(4)] + [0]); ps2 = lambda t: (*ring(cd, t0 + d * t), Y + float(np.interp(t, T2, yd))); out['ramps'].append(dict(w=4.4, p=[ps2(t) for t in np.r_[np.arange(-1.2, -.05, .2), T2]], c=[*cd, R]))
    for k in range(4, 0, -1):
        t = 2 * math.pi * (4 - k); nm = f't1d{k}'; N.X[nm] = ps2(t); q = (11530.4, 9266.); N.add(ng(k, ib), nm, [(*LP[ib], Y + H * k), (*q, Y + H * k), ps2(t)]); k < 4 and N.add(f't1d{k + 1}', nm, [ps2(v) for v in np.linspace(t - 2 * math.pi, t, 25)]); spur.append(strip([LP[ib], q, ps2(t)[:2]], 4.6)) if k == 4 else None
    N.X['t1e'] = ps2(T2[-1]); N.add('t1d1', 't1e', [ps2(v) for v in np.linspace(2 * math.pi * 3, T2[-1], 20)]); N.add('t1e', a_out, [ps2(T2[-1])] + [(*map(float, q), Y) for q in dn.coords[-6:-1]] + [N.X[a_out]])
    wells = unary_union([Point(*cu).buffer(R + 2.35), Point(*cd).buffer(R + 2.35)]); sp = unary_union(spur)
    for k in range(5):
        y = Y + H * k
        for i in range(M): N.add(ng(k, i), ng(k, i + 1), [(*LP[i], y), (*LP[i + 1], y)])
        N.two(ng(k, ic), ng(k, id_), [(*LP[ic], y), (*LP[id_], y)])
        D = g.buffer(0) if k == 0 else unary_union([g.difference(wells), sp.intersection(g.buffer(1)).difference(unary_union([Point(*c).buffer(R + 1.9) for c in (cu, cd)]))]).buffer(.05); D = max(getattr(D, 'geoms', [D]), key=lambda q: q.area); lane = unary_union([loop.buffer(2.9), cross.buffer(3), sp.buffer(.4), wells.buffer(.4)] + ([LineString([q, LP[min(range(M), key=lambda i: math.dist(LP[i], q))]]).buffer(3.1) for q in ((11634., 9300.2), (11640.9, 9310.6), (11544., 9258.2), (11487.5, 9250.5), (11494.6, 9264.4))] if k == 0 else []))
        Bs = []; inner = g.buffer(-.35); OC = []
        for sd in (1, -1):
            l = loop.parallel_offset(5.6, 'right' if sd > 0 else 'left'); l = max(getattr(l, 'geoms', [l]), key=lambda q: q.length)
            for s_ in np.arange(1.5, l.length - 1.5, 2.62 if sd < 0 else 2.56):
                p, q = np.array(l.interpolate(s_ - .5).coords[0]), np.array(l.interpolate(s_ + .5).coords[0]); v = (q - p) / np.hypot(*(q - p)); m = (p + q) / 2; w = loop.interpolate(loop.project(Point(m))).coords[0]; nn = (m - np.array(w)); nn = nn / np.hypot(*nn); tt = np.array([-nn[1], nn[0]]); Q = Polygon([m + tt * a + nn * b for a, b in ((-1.22, -2.5), (1.22, -2.5), (1.22, 2.5), (-1.22, 2.5))])
                if inner.contains(Q) and not lane.intersects(Q) and not any(Q.intersection(o).area > .25 for o in OC): OC.append(Q); Bs.append([r1(m[0]), r1(m[1]), r1(math.atan2(nn[1], nn[0]))])
        out['dk'].append(dict(y=round(y, 2), o=[[r1(x), r1(z)] for x, z in D.exterior.coords[:-1]], h=[[[r1(x), r1(z)] for x, z in r.coords[:-1]] for r in D.interiors if Polygon(r).area > 1], b=Bs))
    keep = unary_union([loop.buffer(3.05), cross.buffer(3.1), sp, wells.buffer(.3)]); bays = unary_union([Polygon([np.array(b[:2]) + np.array([math.cos(b[2]), math.sin(b[2])]) * a + np.array([-math.sin(b[2]), math.cos(b[2])]) * c for a, c in ((-2.5, -1.02), (2.3, -1.02), (2.3, 1.02), (-2.5, 1.02))]) for dk in out['dk'][:1] for b in dk['b']]); col = []
    for l, st in ((g.buffer(-.6).exterior, 8.), (loop.parallel_offset(8.35, 'right'), 7.8), (loop.parallel_offset(8.35, 'left'), 7.8)):
        for l in getattr(l, 'geoms', [l]):
            for s_ in np.arange(0, l.length, st):
                for e in (0, .6, -.6, 1.2, -1.2):
                    p = l.interpolate((s_ + e) % l.length)
                    if g.buffer(-.4).contains(p) and not keep.intersects(p.buffer(.32)) and not bays.intersects(p.buffer(.2)) and not any(math.dist(p.coords[0], q) < 4.5 for q in col): col.append([r1(p.x), r1(p.y)]); break
    out['ar'] = [[r1((a[0] + b[0]) / 2), r1((a[1] + b[1]) / 2), r1(math.atan2(b[1] - a[1], b[0] - a[0]))] for a, b in list(zip(LP, LP[1:]))[2::5]]; out['hg'] = [[11634., 9300.2, r1(math.atan2(-3.3, 6.6))], [11640.9, 9310.6, r1(math.atan2(-7.6, 13.7))]]; p = np.array((11552., 9300.)); q = np.array(shapely.ops.nearest_points(g.buffer(-.8), Point(p))[0].coords[0]); out['ki'] = [[*map(r1, q), r1(math.atan2(*(p - q)[::-1]))]]
    out['col'] = col; out['lk'] = []; return out
# ---- the walls one runs into: each storey's rim, but where a bridge or a way in goes through; the ramps' sides
def walls(G, N):
    W = []; R = unary_union([strip(r['p'], r['w'] + .5) for r in G['ramps']]); doors = []
    for k, d in enumerate(G['dk']):
        D = Polygon(d['o'], d.get('h') or []); cut = [strip(r['p'][max(0, 0):], r['w'] - .5) for r in []]
        ways = unary_union([LineString([p[:2] for p in P]).buffer(2.75 if G['id'] != 't1' else 2.0, cap_style='flat') for a, L in N.out.items() for b, P, w, e in L if (str(a).startswith(G['id']) or str(b).startswith(G['id'])) and all(abs(p[2] - d['y']) < .9 for p in P) and LineString([p[:2] for p in P]).intersects(D.boundary)] or [Point(0, 0).buffer(.1)])
        for r in G['ramps']:                                                # (where a ramp comes up to this storey, or leaves it: open across its whole width)
            for a, b in ((r['p'][0], r['p'][1]), (r['p'][-1], r['p'][-2])) if 'c' not in r else ():
                if abs(a[2] - d['y']) < .3: v = np.array(b[:2]) - a[:2]; v = v / np.hypot(*v); ways = ways.union(LineString([np.array(a[:2]) - v * 1.2, np.array(a[:2]) + v * 1.2]).buffer(r['w'] / 2 + .15, cap_style='flat'))
        if k == 0 and 'at' in G: ways = ways.union(Point(G['ramps'][0]['p'][0][:2]).buffer(9.5).difference(Polygon(d['o']).buffer(-.4).intersection(Polygon(G['dk'][0]['o']).buffer(-.4))))      # (the ground storey's own way in: level with the road before it)
        if k == 1 and 'walk' in G: ways = ways.union(unary_union([Point(p).buffer(2.6) for p in G['walk']['door']]))
        for r in [D.exterior, *D.interiors]:
            l = LineString(r.coords).difference(ways)
            for p in getattr(l, 'geoms', [l]):
                q = list(p.simplify(.05).coords)
                for a, b in zip(q, q[1:]):
                    if math.dist(a, b) > .15: W.append([r1(a[0]), r1(a[1]), r1(b[0]), r1(b[1]), round(d['y'], 2), round(d['y'], 2), k])
    if 'walk' in G:
        y = G['walk']['y']; l = Polygon(G['walk']['o']).exterior.difference(unary_union([Point(p).buffer(2.6) for p in G['walk']['door']] + [LineString([p[:2] for p in r['p']]).buffer(1.6, cap_style='square') for r in G['stairs']]))
        for p in getattr(l, 'geoms', [l]):
            q = list(p.coords); [W.append([r1(a[0]), r1(a[1]), r1(b[0]), r1(b[1]), y, y, 9]) for a, b in zip(q, q[1:]) if math.dist(a, b) > .15]
        for t in G['tw']: [W.append([*a, *b, G['y'], G['y'] + 4 * H, 8]) for a, b in zip(t['p'], t['p'][1:] + t['p'][:1])]
    for r in G['ramps'] + G.get('stairs', []):
        P = r['p']; l = LineString([p[:2] for p in P]);
        for sg in (1, -1):
            q = []
            for i, p in enumerate(P): a, b = np.array(P[max(0, i - 1)][:2]), np.array(P[min(len(P) - 1, i + 1)][:2]); v = (b - a) / np.hypot(*(b - a)); q.append((*(np.array(p[:2]) + np.array([-v[1], v[0]]) * sg * (r['w'] / 2 + .12)), p[2]))
            for a, b in list(zip(q, q[1:]))[int('c' not in r and abs(P[0][2] - G['y']) < .1):]:      # (its very foot is open: cars turn in there)
                if 'c' not in r and abs(P[0][2] - G['y']) < .1:                # (and the parapet begins only where the ramp is some .4 m up)
                    t0 = (P[0][2] + .4 - a[2]) / (b[2] - a[2]) if b[2] - a[2] > .01 else (1 if b[2] < P[0][2] + .4 else 0)
                    if t0 >= 1: continue
                    if t0 > 0: a = tuple(a[k] + (b[k] - a[k]) * t0 for k in range(3))
                m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); y = (a[2] + b[2]) / 2
                if any(abs(d['y'] - y) < 1.2 and (Polygon(d['o'], d.get('h') or []).buffer(.1).contains(Point(m))) for d in G['dk'][1:]) or 'c' in r and any(LineString([p[:2] for p in PP]).buffer(2.4, cap_style='flat').contains(Point(m)) and abs(PP[0][2] - y) < .8 for a_, L in N.out.items() for b_, PP, w_, e_ in L if (str(a_).startswith('t1') or str(b_).startswith('t1')) and not ('u' in str(a_)[2:3] and 'u' in str(b_)[2:3] or 'd' in str(a_)[2:3] and str(b_)[2:3] in 'de')): continue
                W.append([r1(a[0]), r1(a[1]), r1(b[0]), r1(b[1]), r1(a[2]), r1(b[2]), -1])
    return W
# ---- the open car parks
def lots(N):
    F = ap.region()[0].buffer(160); G = ap.garages(); BL = [g for r, g in ap.layer('building') if g.intersects(F)]; BT = shapely.STRtree(BL); O = []; VM = [(ap.tags(r), g) for r, g in ap.layer('infrastructure') if r['class'] == 'parking' and g.geom_type == 'Point']; zone = [((r['names'] or {}).get('primary'), g) for r, g in ap.layer('infrastructure') if g.geom_type == 'Point' and ((r['names'] or {}).get('primary') or '').startswith('אזור ')]
    band = [l.buffer(e['w'] / 2 + .05, cap_style='flat') for l, e in zip(N.L, N.E)]; RT = shapely.STRtree(band)
    for r, g in ap.layer('infrastructure'):
        t = ap.tags(r); i = str(r['sources'][0]['record_id']).split('@')[0]
        if t.get('amenity') != 'parking' or g.area < 60 or not F.contains(g.representative_point()) or t.get('parking') == 'multi-storey' or i in ap.GAR.values(): continue
        g = g.buffer(0); g = g.difference(unary_union([q.buffer(.5) for q in G.values()])); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area); O.append(dict(i=i, g=g, t=t, n=(r['names'] or {}).get('primary'), cap=int(t['capacity']) if t.get('capacity', '').isdigit() else None))
    O.sort(key=lambda o: -o['g'].area); seen = []; OC = C.defaultdict(list); P = []
    def clash(c, Q, gap=.22): return any(math.dist(c, o[0]) < 2.3 or o[1].intersection(Q).area > gap for a in (-1, 0, 1) for b in (-1, 0, 1) for o in OC[int(c[0] // 6) + a, int(c[1] // 6) + b])
    for o in O:
        g = o['g'].buffer(-.2); o['b'] = []
        if g.is_empty: continue
        A = [k for k in RT.query(g, 'intersects') if N.E[k]['c'] in ('service', 'unclassified', 'residential') and not N.E[k]['br'] and N.E[k]['lay'] <= 0] or [k for k in RT.query(g, 'intersects') if not N.E[k]['br'] and not N.E[k]['tn']]; near = [band[k] for k in A]; block = unary_union(near) if near else Polygon(); bl = BT.query(g, 'intersects'); blk = unary_union([BL[q].buffer(.4) for q in bl if 'n' not in o or True]) if len(bl) else Polygon(); blk = blk if blk.area < g.area * .5 else Polygon(); shapely.prepare(g); shapely.prepare(block); shapely.prepare(blk)
        def put(c, a, aisle):
            d = np.array([math.cos(a), math.sin(a)]); v = np.array([-d[1], d[0]]); Q = Polygon([c + d * x + v * y for x, y in ((-2.5, -1.25), (2.5, -1.25), (2.5, 1.25), (-2.5, 1.25))])
            if not g.contains(Q) or block.intersects(Q.buffer(-.08)) or blk.intersects(Q) or clash(c, Q): return 0
            OC[int(c[0] // 6), int(c[1] // 6)].append((tuple(c), Q)); o['b'].append([r1(c[0]), r1(c[1]), r1(a), aisle]); return 1
        for k in A:
            l = N.L[k].intersection(g); hw = N.E[k]['w'] / 2
            for h in [q for q in getattr(l, 'geoms', [l]) if q.geom_type == 'LineString' and q.length > 4]:
                for sg in (1, -1):
                    for i in range(int((h.length - .6) // 2.5)):
                        s = .4 + 2.5 * i; p, q = np.array(h.interpolate(s).coords[0]), np.array(h.interpolate(s + 2.5).coords[0]); u = (q - p) / 2.5
                        if abs(np.hypot(*(q - p)) - 2.5) > .25: continue
                        n = np.array([-u[1], u[0]]) * sg; put((p + q) / 2 + n * (hw + 2.62), math.atan2(n[1], n[0]), int(k))
        if len(o['b']) * 60 < g.area and g.area > 250:                     # (the map draws no aisle there: rows by the lot's own long side, an aisle of 6 m between two)
            m = g.minimum_rotated_rectangle; c = np.array(m.exterior.coords); e = sorted((c[1] - c[0], c[2] - c[1]), key=lambda a: -np.hypot(*a)); u = e[0] / np.hypot(*e[0]); n = np.array([-u[1], u[0]]); m0 = np.array(m.centroid.coords[0]); L, W = np.hypot(*e[0]), np.hypot(*e[1]); best = None; B0 = o['b'][:]; O0 = {k: v[:] for k, v in OC.items()}
            for sh in (0, 4, 8, 12):
                o['b'] = B0[:]; OC.clear(); OC.update({k: v[:] for k, v in O0.items()})
                for r_ in np.arange(-W / 2 - 16 + sh, W / 2 + 16, 16):
                    for dt, f in ((2.5, -1), (13.5, 1)):
                        for s in np.arange(-L / 2 + 1.25, L / 2, 2.5): put(m0 + u * s + n * (r_ + dt), math.atan2(n[1] * f, n[0] * f), -1)
                if best is None or len(o['b']) > len(best[0]): best = (o['b'], {k: v[:] for k, v in OC.items()})
            o['b'] = best[0]; OC.clear(); OC.update(best[1]); o['est'] = 1
        o['A'] = [int(k) for k in A]
        # the lights' masts: on the line between two rows, 30 m apart; the rows' signs on them
        o['m'] = []; corner = C.Counter()
        for b in o['b']:
            d = np.array([math.cos(b[2]), math.sin(b[2])]); v = np.array([-d[1], d[0]])
            for y in (-1.25, 1.25): c = np.array(b[:2]) + d * 2.62 + v * y; corner[round(c[0] / .9), round(c[1] / .9)] += 1
        for (a, b), q in sorted(corner.items(), key=lambda q: -q[1]):
            c = np.array([a * .9, b * .9])
            if block.distance(Point(c)) < .6 or any(math.dist(c, m) < 31 for m in o['m']): continue
            if len(o['b']) > 8: o['m'].append([r1(c[0]), r1(c[1])])
        o['ar'] = []
        for k in A:                                                         # (the arrows on its aisles)
            l = N.L[k].intersection(g); e = N.E[k]
            for h in [q for q in getattr(l, 'geoms', [l]) if q.geom_type == 'LineString' and q.length > 14]:
                for s in np.arange(7, h.length - 5, 26):
                    p, q = np.array(h.interpolate(s).coords[0]), np.array(h.interpolate(s + 1).coords[0]); d = (q - p); a = math.atan2(d[1], d[0]); w = np.array([-d[1], d[0]])
                    for f in ([1] if e['lf'] else []) + ([-1] if e['lb'] else []): c = p + w * f * (e['lw'] / 2 if e['lf'] + e['lb'] > 1 else 0); o['ar'].append([r1(c[0]), r1(c[1]), r1(a if f > 0 else a + math.pi)])
        z = [(q[0][5:], [r1(q[1].x), r1(q[1].y)]) for q in zone if o['g'].buffer(5).contains(q[1])]; o['z'] = z; P.append(o)
    return P
# ---- the barriers
def lead(l, s, d, need=7.5):                                               # (an estimated barrier: moved along its road by up to 8 m, until the road before it is straight for a car's length and more)
    L = l.length; hd = lambda q: np.subtract(l.interpolate(min(q + .5, L)).coords[0], l.interpolate(max(q - .5, 0)).coords[0]); best = (-1, s)
    for m in np.arange(0, 8.1, .5):
        for e in (d, -d):
            t = s + m * e
            if not 3 <= t <= L - 3: continue
            h = hd(t); h = h / np.hypot(*h); q = 0
            while q < need and 0 < t - d * q < L: q += .5
            while q > 0 and np.dot(h, hd(t - d * q * .999) / np.hypot(*hd(t - d * q * .999))) < .96: q -= .5
            if q >= need: return t
            if q > best[0] + .4: best = (q, t)
    return best[1]
def gates(N, L):
    F = ap.region()[0].buffer(160); I = []; band = [l.buffer(e['w'] / 2, cap_style='flat') for l, e in zip(N.L, N.E)]; BT = shapely.STRtree(band); G = []; LT = [(o, o['g']) for o in L]
    CP = {'4fc53': 'שער גפן', '477b4': 'שער ברוש', 'f4876': 'עמדת זיהוי לוחיות'}; BJ = {b['id'][2:7]: b for b in json.load(open(os.path.join(ap.RAW, 'blds.json')))}; chk = [(CP[k], Polygon(BJ[k]['o']), BJ[k]) for k in CP]
    def lane(k, s, off, d, **q):                                           # a barrier over one lane of edge k at s: off: the lane's middle, right of the road's; d: +1 with the line
        e = N.E[k]; l = N.L[k]; s = min(max(s, .6), l.length - .6); p = np.array(l.interpolate(s).coords[0]); u = np.array(l.interpolate(min(l.length, s + .6)).coords[0]) - np.array(l.interpolate(max(0, s - .6)).coords[0]); u = u / np.hypot(*u) * d; n = np.array([-u[1], u[0]]); tw = not e['one'] and off; off += .28 * bool(tw); c = p + n * off; hw = e['lw'] / 2; y = N.y(k, s)
        # the room to its left, for the island with the machines: to the next lane that runs there
        room = 3.;
        for v in (-5., 0., 3.):
            for x in np.arange(.15, 3., .15):
                w = Point(c + u * v - n * (hw + x))
                if any(j != k and band[j].contains(w) and abs(N.y(j, near_at(N.L[j], (w.x, w.y))) - y) < 2.5 for j in BT.query(w)): room = min(room, x); break
        if e['lf'] + e['lb'] > 1 and (not e['one'] and off or e['one']): inner = (e['lf'] + e['lb']) * e['lw'] / 2 - hw + off * (1 if e['one'] else 0); room = min(room, .01) if inner > .2 and e['one'] else room if e['one'] else -.3
        iw = round(float(np.clip(room - .12, 0, 1.5)), 2) if room > .55 else .5; sh = 0 if room > .55 else round(.5 - max(room, -.3) + .02, 2) / 2
        if tw: iw, sh = .5, 0.                                             # (two ways side by side share one island between them: each lane a little out)
        G.append(dict(x=r1(c[0]), z=r1(c[1]), y=r1(y), a=r1(math.atan2(u[1], u[0]), 4), hw=r1(hw), iw=iw, sh=r1(sh), e=int(k), s=r1(s), d=d, **q)); return G[-1]
    done = []
    for r, g in ap.layer('infrastructure'):
        t = ap.tags(r); b = t.get('barrier')
        if b not in ('lift_gate', 'toll_booth') or g.geom_type != 'Point' or not F.contains(g): continue
        k = int(N.T.nearest(g)); e = N.E[k]; s = N.L[k].project(g); i = str(r['sources'][0]['record_id']).split('@')[0]
        if N.L[k].distance(g) > 2.6: continue
        if any(q.buffer(2).contains(g) for _, q, _ in chk): continue        # (the checkpoints: below)
        east = 12200 < g.x < 12240 and 9640 < g.y < 9680                    # (the east gate: four lanes by a guard house, on the field's own rim)
        ty = dict(src=i, ty='chk' if east else 'bar', n='השער המזרחי' if east else None)
        if b == 'toll_booth': ty['booth'] = 1
        if e['one']:
            for j in range(e['lf']): lane(k, s, (j - (e['lf'] - 1) / 2) * e['lw'], 1, **ty)
        elif e['lf'] + e['lb'] == 2: lane(k, s, e['lw'] / 2, 1, **ty); lane(k, s, e['lw'] / 2, -1, **ty)
        done.append(g)
    for n, q, b in chk:                                                    # the security checkpoints: where the roads go under their roofs
        ax = np.array(q.minimum_rotated_rectangle.exterior.coords); c = q.centroid
        for k in N.T.query(q, 'intersects'):
            e = N.E[k]
            if N.L[k].intersection(q).length < 6 or e['br'] or abs(N.y(k, near_at(N.L[k], c.coords[0])) - b['g1']) > 3: continue
            s = N.L[k].project(N.L[k].intersection(q).interpolate(.5, normalized=True)) if N.L[k].intersection(q).geom_type == 'LineString' else N.L[k].project(c)
            for j in range(e['lf']): lane(k, s, (j - (e['lf'] - 1) / 2) * e['lw'], 1, src=b['id'], ty='chk', n=n, anpr=int('לוחיות' in n))
    # a paid or private car park whose barrier the map leaves out: one where its own road comes in from outside (marked est)
    for o in L:
        t = o['t']
        if not (t.get('fee') == 'yes' or o['n'] and any(w in o['n'] for w in ('מנויים', 'עובדים', 'תמך', 'השכרת', '28', '26', '30')) or t.get('access') in ('private', 'customers')) or o['g'].area < 1500: continue
        if any(o['g'].buffer(45).contains(g) for g in done): continue
        X = []
        for k in N.T.query(o['g'].boundary, 'intersects'):
            e = N.E[k]
            if e['c'] not in ('service', 'unclassified') or e['br'] or N.L[k].length < 8: continue
            x = N.L[k].intersection(o['g'].boundary)
            for p in getattr(x, 'geoms', [x]):
                if p.geom_type == 'Point': s = N.L[k].project(p); ins = o['g'].contains(N.L[k].interpolate(min(N.L[k].length, s + 2))); X.append((k, s, ins))
        D = [(k, s, ins, min([N.L[q].distance(N.L[k].interpolate(s)) for q in N.T.query(N.L[k].interpolate(s).buffer(150)) if N.E[q]['c'] not in ('service', 'track')] or [150])) for k, s, ins in X]; D.sort(key=lambda a: a[3]); use = []
        for k, s, ins, d in D:
            p = N.L[k].interpolate(s)
            if len(use) < 3 and all(p.distance(q) > 14 for q in use): use.append(p); e = N.E[k]; s2 = s - 5 if ins else s + 5; Lk = N.L[k].length; s2 = min(max(s2, 8), Lk - 8) if Lk > 17 else Lk / 2; [lane(k, lead(N.L[k], s2, d_), 0 if e['one'] else e['lw'] / 2, d_, src='est', est=1, ty='bar', n=None) for d_ in ((1,) if e['one'] else (1, -1))]
    # which way each leads: into a car park, or out of one
    nm = [(o['i'], o['g']) for o in L] + [(k, g) for k, g in ap.garages().items()]; T = shapely.STRtree([g for _, g in nm])
    for q in G:
        e = N.E[q['e']]; a, b = (e['i'], e['j']) if q['d'] > 0 else (e['j'], e['i']); p = Point(q['x'], q['z']); u = np.array([math.cos(q['a']), math.sin(q['a'])]); res = []
        for src, G_, sg in ((b, N.out, 1), (a, N.inn, -1)):
            D, _ = N.reach(src, G_, 420); h = {}; l = N.L[q['e']]
            for w in np.arange(1, 60, 4):
                z = Point(np.array([q['x'], q['z']]) + 0); s = q['s'] + w * q['d'] * sg
                if 0 <= s <= l.length:
                    for j in T.query(l.interpolate(s), 'within'): h.setdefault(nm[j][0], w)
            for n, d in D.items():
                for j in T.query(Point(N.X[n][:2]), 'within'): h[nm[j][0]] = min(h.get(nm[j][0], 1e9), d + 20)
                for g_ in ap.GAR:
                    if str(n).startswith(g_): h[g_] = min(h.get(g_, 1e9), d + 20)
            res.append(sorted(h.items(), key=lambda v: v[1]))
        FX = {'n1104452759': 'out', 'n10839590075': 'out'}; f, bk = res; df, db = (f[0][1] if f else 999), (bk[0][1] if bk else 999); q['k'] = 'chk' if q['ty'] == 'chk' else 'in' if df < db or (df == db and df < 999) else 'out'; q['lot'] = (f if q['k'] == 'in' else bk)[0][0] if (f if q['k'] == 'in' else bk) else None
        if q['src'] in FX: q['k'] = FX[q['src']]      # (the lane leads round the lot, by its other side)
    return G
# ---- the ways the parked cars' drivers take: in through a barrier to a bay, and out again through another
def trips(N, L, GR, G):
    rng = np.random.default_rng(5); O = []; gk = C.defaultdict(list)
    for i, g in enumerate(G): gk[g['lot']].append((i, g))
    big = {n for n, L_ in N.out.items() for b, P, w, e in L_ if e is not None and e['type'].split('_')[0] in ('motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified') and e['c'] != 'service'}
    T = [(o['i'], [(b, N.E[b[3]] if b[3] >= 0 else None, None) for b in o['b']]) for o in L if len(o['b']) > 30] + [(q['id'], [(b + [-2], None, k) for k, d in enumerate(q['dk']) for b in d['b']]) for q in GR]; rep = {}
    ids = {q['id']: {n: N.X[n] for n in N.X if str(n).startswith(q['id']) and '_' in str(n)} for q in GR}
    for nm, B in T:
        B = [b for b in B if b[0][3] != -1]; n_ = 0
        if not B: rep[nm] = (0, 0, 0); continue
        want = min(14, 4 + len(B) // 60) if nm not in ids else 20; order = rng.permutation(len(B)); ok = 0
        for t in order[:want * 3]:
            if ok >= want: break
            b, e, k = B[t]; c = np.array(b[:2]);
            if k is not None:
                y = next(q for q in GR if q['id'] == nm)['dk'][k]['y']; V = [n for n in ids[nm] if abs(N.X[n][2] - y) < .3]; n0 = min(V, key=lambda n: math.dist(N.X[n][:2], c))
            legs = []
            for ins in (1, 0):                                              # (on a two-way aisle: from the end, and to the end, that need no turning round)
                best = None
                for fw in ((None,) if k is not None else [f for f, l in ((1, e['lf']), (0, e['lb'])) if l]):
                    n_0 = n0 if k is not None else (e['i'] if fw else e['j']) if ins else (e['j'] if fw else e['i'])
                    D, B_ = N.reach(n_0, N.inn if ins else N.out, 1500); z = sorted((d, n) for n, d in D.items() if n in big)[:1]
                    if not z: continue
                    Q = []; n = z[0][1]
                    if ins:
                        while n != n_0: m, P = B_[n]; Q += P if not Q else P[1:]; n = m
                    else: Q = way(B_, n_0, n) or []
                    if k is None:                                           # (the bay's own aisle: as far as the bay, or on from it)
                        P = [(float(x), float(z_), float(y)) for (x, z_), y in zip(e['P'], e['y'])]; P = P if fw else P[::-1]; P = right(P, ((e['lf'] + e['lb']) * e['lw'] / 2 - e['lw'] / 2) if e['lf'] + e['lb'] > 1 else 0.); l = LineString([p[:2] for p in P]); s = l.project(Point(c)); S = np.r_[0, np.cumsum([math.dist(p[:2], q[:2]) for p, q in zip(P, P[1:])])]; m = (*l.interpolate(s).coords[0], float(np.interp(s, S, [p[2] for p in P])))
                        Q = Q + [p for p, v in zip(P, S) if v < s - .3] + [m] if ins else [m] + [p for p, v in zip(P, S) if v > s + .3] + Q
                    if len(Q) < 2: continue
                    Q = atgates(unloop(thin(Q)), G); w = LineString([p[:2] for p in Q]).length + 400 * hairpins(Q)
                    if best is None or w < best[0]: best = (w, Q)
                if best: legs.append(best)
            if len(legs) < 2 or hairpins(legs[0][1]) + hairpins(legs[1][1]) > (0 if np.flatnonzero(order == t)[0] < want * 2 else 1): continue
            pi, po = legs[0][1], legs[1][1]
            if len(pi) < 2 or len(po) < 2: continue
            f = lambda P: [[r1(x), r1(z_), r1(y)] for x, z_, y in P]; O.append(dict(l=nm, b=b[:3], g=k or 0, gar=int(k is not None), i=f(pi), o=f(po))); ok += 1
        rep[nm] = (len(B), ok, want)
    return O, rep
def near_y(P, y):                                                           # (the parts of a way that are at the height y)
    o = [[]]
    for p in P:
        if abs(p[2] - y) < .8: o[-1].append(p)
        elif o[-1]: o.append([])
    return [q for q in o if len(q) > 1]
def hairpins(P):                                                            # (turns right round within a car's length)
    h = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip(P, P[1:])]; l = [math.dist(a[:2], b[:2]) for a, b in zip(P, P[1:])]; n = i = 0
    while i < len(h) - 1:
        t = d = 0; j = i
        while j < len(h) - 1 and d < 4 and abs(t) < 2.6: t += math.remainder(h[j + 1] - h[j], 2 * math.pi); j += 1; d += l[j]
        if abs(t) >= 2.6: n += 1; i = j
        else: i += 1
    return n
def unloop(P):                                                              # (the knots where short pieces of road, each moved to its right, are joined: cut straight through)
    O = [P[0]]; i = 0
    while i < len(P) - 1:
        b = i + 1; l = 0
        for j in range(i + 1, min(len(P), i + 9)):
            l += math.dist(P[j - 1][:2], P[j][:2])
            if l > 24: break
            if j > i + 1 and math.dist(P[i][:2], P[j][:2]) < .72 * l and abs(P[i][2] - P[j][2]) < .6 and (l < 14 or math.dist(P[i][:2], P[j][:2]) < .35 * l) and (j == len(P) - 1 or hairpins(P[max(0, i - 1):j + 2])): b = j if j < len(P) - 1 else b
        O.append(P[b]); i = b
    return O
def atgates(P, G):                                                          # (where the way passes a barrier: by the middle of its lane)
    for g in G:
        l = LineString([p[:2] for p in P]); q = Point(g['x'], g['z'])
        if l.distance(q) > 2.3: continue
        s = l.project(q); u = np.array([math.cos(g['a']), math.sin(g['a'])]); a, b = (np.array(l.interpolate(min(max(s + v, 0), l.length)).coords[0]) for v in (-.7, .7))
        if s < .7 or s > l.length - .7 or (b - a) @ u / max(np.hypot(*(b - a)), 1e-6) < .75: continue
        if any(h is not g and math.dist((h['x'], h['z']), (g['x'], g['z'])) < 4 and math.cos(h['a'] - g['a']) > .8 and l.distance(Point(h['x'], h['z'])) < l.distance(q) - .01 for h in G): continue
        S = np.r_[0, np.cumsum([math.dist(p[:2], r[:2]) for p, r in zip(P, P[1:])])]; y = lambda v: float(np.interp(v, S, [p[2] for p in P])); m = np.array([-u[1], u[0]]) * .12 + [g['x'], g['z']]
        P = [p for p, v in zip(P, S) if v < s - 7.5] + [(*(m + u * v), y(s + v)) for v in (-4.2, 0, 3.) if 0 < s + v < l.length] + [p for p, v in zip(P, S) if v > s + 6]
    return P
def thin(P):                                                               # (without points that say nothing)
    P = [p for a, p in zip([(1e9, 0, 0)] + P, P) if math.dist(a[:2], p[:2]) > .05]; L = shapely.LineString([(p[0], p[1], p[2]) for p in P]); q = L.simplify(.12); S = {tuple(c) for c in q.coords}; O = [P[0]]
    for i, p in enumerate(P[1:], 1):
        if tuple(p) in S or math.dist(O[-1][:2], p[:2]) > 25 or abs(p[2] - O[-1][2]) > .5: O.append(p)
    if O[-1] != P[-1]: O.append(P[-1])
    D = np.r_[0, np.cumsum([math.dist(a[:2], b[:2]) for a, b in zip(P, P[1:])])]; K = sorted({P.index(p) for p in O}); go = True      # (and where the height bends: a ramp's foot and head)
    while go:
        go = False; yy = np.interp(D, D[K], [P[i][2] for i in K]); e = np.abs(yy - [p[2] for p in P]); i = int(np.argmax(e))
        if e[i] > .12 and i not in K: K = sorted(K + [i]); go = True
    return [P[i] for i in K]
def main():
    N = Net(); GR = [t3('kerem', N), t3('pardes', N), t1(N)]
    for g in GR: g['w'] = walls(g, N); print(g['id'], 'y', g['y'], 'storeys', len(g['dk']), 'bays', [len(d['b']) for d in g['dk']], sum(len(d['b']) for d in g['dk']), 'of', g['cap'], 'columns', len(g['col']), 'walls', len(g['w']))
    L = lots(N); G = gates(N, L); T, rep = trips(N, L, GR, G)
    W = shapely.STRtree([LineString([p[:2] for p in q[k]]) for q in T for k in 'io'])
    off = set()                                                             # (a barrier of ours that other ways would cross: not there after all)
    for g in G:
        u = np.array([math.cos(g['a']), math.sin(g['a'])]); c = np.array([g['x'], g['z']]) + np.array([-u[1], u[0]]) * (g['sh'] - g['hw'] - g['iw'] / 2)
        if g['src'] == 'est' and len(W.query(LineString([c - u * 4.1, c + u * 1.6]), 'dwithin', g['iw'] / 2 + .75)): off.add((g['e'], g['s']))
    print('barriers taken away', len(off)); G = [g for g in G if (g['e'], g['s']) not in off]
    own = {(r1(q['b'][0]), r1(q['b'][1]), q['g'] if q['gar'] else -1) for q in T}; n = 0      # (nor a bay in it)
    for dk, y, B in [(-1, None, o) for o in L] + [(k, d['y'], d) for q in GR for k, d in enumerate(q['dk'])]:
        PS = W if y is None else shapely.STRtree([LineString([p[:2] for p in h]) for q in T for k in 'io' for h in near_y(q[k], y)] or [Point(0, 0)]); m = len(B['b']); B['b'] = [b for b in B['b'] if (r1(b[0]), r1(b[1]), dk) in own or not len(PS.query(Point(b[0], b[1]), 'dwithin', 2.3))]; n += m - len(B['b'])
    print('bays in the way of cars, left out:', n)
    for o in L: o['m'] = [m for m in o['m'] if not len(W.query(Point(m[0], m[1]), 'dwithin', 1.9))]      # (no lamp in the way of a car)
    for o in L: print(o['i'], o['n'] or '-', 'm2', round(o['g'].area), 'bays', len(o['b']), 'of', o['cap'], 'masts', len(o['m']), 'est' if o.get('est') else '', 'trips', rep.get(o['i']))
    for g in GR: print(g['id'], 'trips', rep[g['id']])
    for g in G: print('gate', g['src'], g['ty'], g['k'], g['n'] or '', g['lot'], (g['x'], g['z'], g['y']), 'island', g['iw'], 'shift', g['sh'])
    lo = [dict(i=o['i'], n=o['n'], cap=o['cap'], p=[[r1(x, 1), r1(z, 1)] for x, z in o['g'].simplify(.4).exterior.coords[:-1]], c=[*map(lambda v: r1(v, 1), o['g'].representative_point().coords[0])], b=[v for b in o['b'] for v in (round(b[0] * 10), round(b[1] * 10), round(b[2] * 100))], m=o['m'], ar=o['ar'], z=o['z'], fee=int(o['t'].get('fee') == 'yes'), est=o.get('est', 0)) for o in L]
    J = dict(v=1, gar=GR, lots=lo, gates=G, trips=T); ap.save('parking', J); s = json.dumps(J, ensure_ascii=False, separators=(',', ':'), default=float); open(os.path.join(ap.OUT, 'parking.json.txt'), 'w').write(s); print('file', len(s) // 1024, 'KB; trips', len(T), 'gates', len(G))
if __name__ == '__main__': main()

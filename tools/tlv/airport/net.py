#!/usr/bin/env python3
"""The roads' net of the airport's area: where each road runs (OpenStreetMap only), its cross-section (the tags, then the numbers of
ROADS_RULES.md: road_rules.py) and its height. -> raw-ap/net.pkl
Heights: one least-squares problem for all the roads together: near the ground's real height, no sharp vertical bend, shared at the
junctions, a bridge 6 m over the road below and 7.2 over a railway."""
import heapq, collections as C, json, math, os
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl, shapely
from scipy import ndimage as nd
from shapely.geometry import LineString, Point
import ap, road_rules as rr
DRIVE = 'motorway trunk primary secondary tertiary unclassified residential living_street service track'.split()
RANK = {k: i for i, k in enumerate(DRIVE)}
DEF = dict(motorway=(4, 0), trunk=(3, 1), primary=(3, 1), secondary=(2, 1))      # (ROADS_RULES: the lanes where OSM has none: one way, each of two ways)
DTM = None
def ground(x, z):
    global DTM
    if DTM is None: DTM = np.load(os.path.join(ap.RAW, 'dtm.npy'))
    return nd.map_coordinates(DTM, [(np.asarray(z, float) - ap.GZ0) / 10, (np.asarray(x, float) - ap.GX0) / 10], order=1, mode='nearest')
def num(v, d=None):
    try: return float(str(v).split(';')[0].split()[0])
    except Exception: return d
def read():
    A, R = ap.region(); RP = R; shapely.prepare(RP); E = []; N = {}; syn = 0; miss = C.Counter()
    for s, g in ap.layer('segment'):
        rail = s['subtype'] == 'rail'
        if s['subtype'] not in ('road', 'rail') or not RP.intersects(g): continue
        c = s['class']; lk = s.get('subclass') == 'link'
        if not rail and c not in DRIVE: continue
        L = g.length; cuts = [(q['at'], q['connector_id']) for q in s['connectors']]
        for q in s['sources']:
            for v in q.get('between') or []:
                if 1e-6 < v < 1 - 1e-6 and all(abs(v - a) * L > .5 for a, _ in cuts): syn += 1; cuts.append((v, f'c{syn}'))
        cuts.sort(); out = []
        for (a, i), (b, j) in zip(cuts, cuts[1:]):
            if (b - a) * L < .05: continue
            mid = (a + b) / 2; src = [q for q in s['sources'] if q.get('between') is None or q['between'][0] <= mid <= q['between'][1]]
            src = [q for q in src if (q.get('record_id') or '')[:1] == 'w'] or src      # (the way's own tags, not those of a bus or road route it is part of)
            t = ap.tags(dict(sources=src)) if src else {}
            if 'construction' in t and t.get('highway') == 'construction' or t.get('railway') in ('construction', 'proposed', 'abandoned', 'disused'): continue
            p = shapely.ops.substring(g, a, b, normalized=True)
            if p.length < .05 or not RP.intersects(p.interpolate(.5, normalized=True)): continue
            if not rail and c == 'service' and ap.inside_garage(p, t): continue      # (parking.py's)
            if not t:                                                         # (a way whose tags did not come: what Overture itself keeps of them)
                miss[c] += 1; fl = [v for q in (s.get('rail_flags' if rail else 'road_flags') or []) if not q.get('between') or q['between'][0] <= mid <= q['between'][1] for v in q['values']]; lv = [q['value'] for q in s.get('level_rules') or [] if not q.get('between') or q['between'][0] <= mid <= q['between'][1]]
                if 'is_under_construction' in fl: continue
                t = {**({'bridge': 'yes'} if 'is_bridge' in fl else {}), **({'tunnel': 'yes'} if 'is_tunnel' in fl else {}), **({'layer': str(lv[0])} if lv else {})}
            out.append(dict(i=i, j=j, g=list(p.coords), t=t, c='rail' if rail else c, link=lk, name=(s['names'] or {}).get('primary'), dest=s.get('destinations')))
        E += out
    print('pieces', len(E), 'without tags', dict(miss)); return E
def profile(E):
    by = C.defaultdict(C.Counter)
    for e in E:
        t = e['t']; e['one'] = 1 if t.get('oneway') in ('yes', '1', 'true') or t.get('junction') in ('roundabout', 'circular') or e['c'] == 'motorway' and t.get('oneway') != 'no' else -1 if t.get('oneway') == '-1' else 0
        if e['one'] < 0: e['g'].reverse(); e['i'], e['j'] = e['j'], e['i']; e['one'] = 1
        e['lay'] = int(num(t.get('layer'), 0) or 0); e['br'] = int(t.get('bridge', 'no') not in ('no', '')); e['tn'] = int(t.get('tunnel', 'no') not in ('no', '', 'building_passage'))
        if e['br'] and e['lay'] <= 0: e['lay'] = 1
        if e['tn'] and e['lay'] >= 0: e['lay'] = -1
        n = num(t.get('lanes'))
        if n: by[e['name'], e['c'], e['link'], e['one']][int(n)] += 1
    nd_ = 0
    for e in E:
        t = e['t']; c = e['c']; n = num(t.get('lanes')); ty = c + ('_link' if e['link'] else ''); e['type'] = ty; e['k'] = k = 'rail' if c == 'rail' else rr.klass(ty)
        if c == 'rail': e['lf'], e['lb'], e['lw'] = 1, 0, 4; e['w'] = 4; e['r'] = -1; e['sh'] = (0, 0); e['side'] = 0; e['u'] = 0; e['v'] = 0; continue
        if not n and e['name'] and by[e['name'], c, e['link'], e['one']]: n = by[e['name'], c, e['link'], e['one']].most_common(1)[0][0]
        if not n: nd_ += 1; d = (1, 1) if e['link'] else DEF.get(c, (1, 1)); n = d[0] if e['one'] else 2 * d[1]
        n = int(max(1, n))
        if e['one']: lf, lb = n, 0
        else:
            lf = num(t.get('lanes:forward')); lb = num(t.get('lanes:backward'))
            if lf is None and lb is None: lf = (n + 1) // 2; lb = n - lf
            elif lf is None: lf = max(1, n - lb)
            elif lb is None: lb = max(1, n - lf)
            if n == 1: lf = lb = 1
        e['lf'], e['lb'] = int(lf), int(lb); e['lw'] = rr.LANE_SET[k] if k in rr.LANE_SET else 3.0
        if n == 1 and not e['one']: e['lw'] = 2.75 if c in ('service', 'track') else 2.9
        if c == 'track': e['lf'] = e['lb'] = 1; e['lw'] = 1.7
        e['v'] = num(t.get('maxspeed')) or dict(motorway=90, trunk=80, primary=60, secondary=50, tertiary=50, residential=30, living_street=20, service=20, track=20).get(c, 50)
        # a road out of town: paved shoulders, no pavement; in town: kerbs and pavements (the sidewalk tag first)
        big = c in ('motorway', 'trunk') or c == 'primary' and e['v'] >= 70; e['big'] = big
        e['sh'] = (.8, 2.6) if big and not e['link'] else (.6, 1.4) if big else (.5, .5) if e['v'] >= 70 else (0, 0)       # (paved, left and right of the lanes)
        e['w'] = (e['lf'] + e['lb']) * e['lw']; e['r'] = RANK[c] + (.5 if e['link'] else 0)
        sw = t.get('sidewalk') or ('both' if t.get('sidewalk:both') == 'yes' else None); e['sw'] = sw
        e['turn'] = (t.get('turn:lanes') or t.get('turn:lanes:forward'), t.get('turn:lanes:backward')); e['lit'] = t.get('lit')
        e['round'] = t.get('junction') in ('roundabout', 'circular')
    print('pieces with the rules\' default lanes', nd_)
def join(E):                                                               # (two pieces of one road, one cross-section: one line)
    key = lambda e: (e['type'], e['name'], e['lf'], e['lb'], e['one'], e['lay'], e['br'], e['tn'], e['sh'] if 'sh' in e else 0, e.get('turn'), e.get('sw'), e.get('round'))
    at = C.defaultdict(list)
    for e in E: e['x'] = 0; at[e['i']].append(e); at[e['j']].append(e)
    for n in list(at):
        L = at[n]
        if len(L) != 2 or L[0] is L[1] or key(L[0]) != key(L[1]): continue
        a, b = L
        if a['j'] != n and b['j'] == n: a, b = b, a
        if a['j'] != n or b['i'] != n:
            if a['one'] or a['lf'] != a['lb'] or a['turn'] != (None, None): continue
            if a['j'] != n: a['g'].reverse(); a['i'], a['j'] = a['j'], a['i']
            if b['i'] != n: b['g'].reverse(); b['i'], b['j'] = b['j'], b['i']
        if a['i'] == b['j']: continue
        a['g'] += b['g'][1:]; a['j'] = b['j']; a['dest'] = a.get('dest') or b.get('dest'); b['x'] = 1; q = at[b['j']]; q[[k for k, v in enumerate(q) if v is b][0]] = a; del at[n]
    E = [e for e in E if not e['x']]; print('roads', len(E)); return E
def resample(P, s):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(1, int(round(d[-1] / s))); q = np.linspace(0, d[-1], n + 1); return np.c_[np.interp(q, d, P[:, 0]), np.interp(q, d, P[:, 1])]
def smooth(e):                                                             # (rounded, no more than a metre off the map's line)
    P = np.asarray(e['g'], float); L = np.hypot(*np.diff(P, axis=0).T).sum(); s = 2.5 if L < 60 else 4
    Q = resample(P, s); sig = dict(motorway=7, arterial=4, link=3, rail=7).get(e['k'], 2)
    if len(Q) > 4:
        pad = min(len(Q) - 1, int(3 * sig)); q = np.r_[2 * Q[0] - Q[pad:0:-1], Q, 2 * Q[-1] - Q[-2:-pad - 2:-1]]; f = np.c_[nd.gaussian_filter1d(q[:, 0], sig), nd.gaussian_filter1d(q[:, 1], sig)][pad:pad + len(Q)]
        d = f - Q; l = np.hypot(*d.T)[:, None]; f = Q + d * np.minimum(1, .95 / np.maximum(l, 1e-6)); f[0] = P[0]; f[-1] = P[-1]; Q = f
    e['P'] = Q
def beside(E):                                                             # (a ramp that OSM draws out of its road's middle stands beside the road: pushed out to the asphalt's edge)
    at = C.defaultdict(list); n = 0
    for e in E:
        if e['k'] != 'rail': at[e['i']].append((e, 0)); at[e['j']].append((e, 1))
    for L in at.values():
        if len(L) < 3: continue
        for a, ea in L:
            if not a['link'] and not (a['one'] and a['r'] >= 1): continue
            for b, eb in L:
                if b is a or ea != eb or not (a['one'] and b['one']) or b['r'] > a['r'] or b['r'] == a['r'] and id(b) > id(a): continue      # (both leave the node, or both come to it)
                A = a['P'] if ea == 0 else a['P'][::-1]; B = b['P'] if ea == 0 else b['P'][::-1]; u = A[min(len(A) - 1, 4)] - A[0]; v = B[min(len(B) - 1, 4)] - B[0]
                if u @ v < .8 * np.hypot(*u) * np.hypot(*v): continue
                lb = LineString(B); m = min(len(A), 90); pr = [lb.project(Point(p)) for p in A[:m]]; fp = np.array([lb.interpolate(t).coords[0] for t in pr]); tg = np.array([np.subtract(lb.interpolate(min(t + 1, lb.length)).coords[0], lb.interpolate(max(t - 1, 0)).coords[0]) for t in pr]); tg /= np.hypot(*tg.T)[:, None] + 1e-9; nn = np.c_[-tg[:, 1], tg[:, 0]]
                d = ((A[:m] - fp) * nn).sum(1); far = d[min(m - 1, 12):].sum() if m > 12 else d[-1]; sg = 1 if far > 0 else -1; need = b['w'] / 2 + a['w'] / 2 + .2; eq = b['r'] == a['r']
                push = np.clip(need - sg * d, 0, need + 1); k = np.argmax(push <= 0) if (push <= 0).any() else m; push[k:] = 0
                if k >= m and m == 90 or not k: continue
                if k >= m: push *= np.linspace(1, 0, m) ** .5
                if m > 6: push[1:k] = nd.gaussian_filter1d(push, 2, mode='nearest')[1:k]
                mv = nn * (sg * push * (.5 if eq else 1))[:, None]; A[:m] += mv; n += 1
                if eq: j = min(m, len(B)); B[:j] -= mv[:j]
    print('ramps stood beside their roads', n)
def cityjoin(E):                                                           # (where the old city's roads end: the new ones start there)
    J = json.load(open(os.path.join(ap.ROOT, 'city/assets/tlv/roads.json.txt'))); deg = C.Counter(); L = []
    for e in J['edges']: deg[e['a']] += 1; deg[e['b']] += 1
    for k, e in enumerate(J['edges']):
        p = [(x / 10, z / 10) for x, z in e['p']]
        if len(p) > 1 and max(q[1] for q in p) > 1500: L.append((LineString(p), e))
    T = shapely.STRtree([l for l, e in L]); ends = [(e[n], Point(p), e) for l, e in L for n, p in (('a', l.coords[0]), ('b', l.coords[-1])) if deg[e[n]] == 1]; out = []; J2 = {}
    for e in E:
        g = LineString(e['P']); near = [L[i] for i in T.query(g.buffer(8))]
        if near and e['k'] != 'rail':
            cov = shapely.union_all([l.buffer(7) for l, _ in near]); q = g.difference(cov); q = max(getattr(q, 'geoms', [q]), key=lambda h: h.length)
            if q.is_empty or q.length < 8: continue
            if q.length < g.length - .5:
                P = np.array(q.coords)
                for end in (0, -1):
                    if min(math.dist(P[end], e['P'][0]), math.dist(P[end], e['P'][-1])) < .5: continue
                    c = min(ends, key=lambda w: w[1].distance(Point(P[end])), default=None); key = f'x{len(J2)}'
                    if c and c[1].distance(Point(P[end])) < 14: P = np.vstack([c[1].coords[0], P]) if end == 0 else np.vstack([P, c[1].coords[0]]); key = f'city{c[0]}'
                    J2[key] = 1; e['i' if end == 0 else 'j'] = key
                e['P'] = resample(P, 4)
        out.append(e)
    print('joins with the old city', sorted(k for k in J2 if k[0] == 'c')); return out
def stacked(E, G, step=10.):
    """Where the lanes of two roads of different layers lie over one another along their way: [(upper, lower, point)]. Not where the two part or meet: within 160 m by road."""
    at = C.defaultdict(list); out = []
    for e, g in zip(E, G): at[e['i']].append((e['j'], g.length)); at[e['j']].append((e['i'], g.length))
    def dist(n, lim=160.):
        D = {n: 0.}; H = [(0., 0, n)]; c = 0
        while H:
            d, _, m = heapq.heappop(H)
            if d > D[m]: continue
            for o, l in at[m]:
                if d + l < D.get(o, lim): D[o] = d + l; c += 1; heapq.heappush(H, (d + l, c, o))
        return D
    hw = np.array([e['w'] / 2 for e in E]); lane = [g.buffer(max(.5, w - .6), cap_style='flat') for g, w in zip(G, hw)]; T = shapely.STRtree(lane); memo = {}
    for a, b in T.query(lane, predicate='intersects').T:
        e, f = E[a], E[b]
        if e['lay'] <= f['lay'] or {e['i'], e['j']} & {f['i'], f['j']} or 'track' in (e['type'], f['type']) or not (e['br'] or f['tn']): continue
        o = lane[a].intersection(lane[b]); near = []
        for n in (e['i'], e['j']):
            if n not in memo: memo[n] = dist(n)
        for p in getattr(o, 'geoms', [o]):
            if p.geom_type != 'Polygon' or p.area < 1: continue
            s = [G[a].project(Point(c)) for c in p.exterior.coords]
            for t in np.linspace(min(s), max(s), int((max(s) - min(s)) // step) + 2):
                q = G[a].interpolate(t); u = G[b].project(q)
                if G[b].distance(q) > hw[a] + hw[b] - 1: continue
                if min(da + memo[n].get(m, 1e9) + db for n, da in ((e['i'], t), (e['j'], G[a].length - t)) for m, db in ((f['i'], u), (f['j'], G[b].length - u))) < 160: continue
                out.append((int(a), int(b), q))
    return out
def heights(E, level=False):
    idx = {}; X = []; n = 0
    for e in E:
        m = len(resample(e['P'], 8)) if 'P' in e else 0; e['Q'] = Q = resample(e['P'], 8); I = np.zeros(len(Q), int)
        for k in range(len(Q)):
            key = e['i'] if k == 0 else e['j'] if k == len(Q) - 1 else None
            if key is not None and key in idx: I[k] = idx[key]; continue
            I[k] = n; n += 1; X.append(Q[k])
            if key is not None: idx[key] = I[k]
        e['I'] = I
    X = np.array(X); g = ground(X[:, 0], X[:, 1]); w = np.full(n, .5); keep = ap.raw('keep'); shapely.prepare(keep)
    pin = shapely.contains_xy(keep, X[:, 0], X[:, 1])
    for e in E:
        if e['br'] or e['tn']: w[e['I'][1:-1]] = .002; w[e['I'][[0, -1]]] = np.minimum(w[e['I'][[0, -1]]], .05)
        elif e['k'] == 'rail': w[e['I']] = .25
    rows, cols, vals, rhs = [], [], [], []; r = 0
    def add(ix, v, b, wt):
        nonlocal r
        for i, q in zip(ix, v): rows.append(r); cols.append(i); vals.append(q * wt)
        rhs.append(b * wt); r += 1
    lam = dict(motorway=900, arterial=500, collector=250, link=250, local=120, service=60, rail=2500)
    def curv(I, ds, l):
        for a, b, c in zip(I, I[1:], I[2:]): add((a, b, c), (1, -2, 1), 0, l / ds ** 2)
    at = C.defaultdict(list)
    for e in E:
        ds = LineString(e['Q']).length / (len(e['Q']) - 1); e['ds'] = ds; curv(e['I'], max(ds, 3), lam[e['k']]); at[e['i']].append((e, 0)); at[e['j']].append((e, 1))
    for L in at.values():                                                  # (and no bend where one piece of a road goes over into the next)
        for a in range(len(L)):
            for b in range(a):
                (p, u), (q, v) = L[a], L[b]; i = p['I'] if not u else p['I'][::-1]; j = q['I'] if not v else q['I'][::-1]
                if len(i) < 2 or len(j) < 2: continue
                P, Q = X[i[1]] - X[i[0]], X[j[1]] - X[j[0]]; c = P @ Q / (np.hypot(*P) * np.hypot(*Q) + 1e-9)
                if c < -.7: add((i[1], i[0], j[1]), (1, -2, 1), 0, min(lam[p['k']], lam[q['k']]) / max(p['ds'], q['ds'], 3) ** 2)
                elif c > .8:
                    for k in range(1, min(len(i), len(j), 9)):             # (two that part side by side: one height till they are apart)
                        if math.dist(X[i[k]], X[j[k]]) < (p['w'] + q['w']) / 2 + 4: add((i[k], j[k]), (1, -1), 0, 2)
    for i in range(n): add((i,), (1,), 0 if pin[i] else g[i], 30 if pin[i] else w[i])
    # the crossings: who is over whom
    G = [LineString(e['P']) for e in E]; T = shapely.STRtree(G); over = []
    for a, b in T.query(G, predicate='intersects').T:
        e, f = E[a], E[b]
        if e['lay'] <= f['lay'] or {e['i'], e['j']} & {f['i'], f['j']}: continue
        q = G[a].intersection(G[b])
        for p in getattr(q, 'geoms', [q]):
            p = p.centroid; i = lambda e, l: min(int(l.project(p) / e['ds']), len(e['I']) - 2); t = lambda e, l: l.project(p) / e['ds'] - i(e, l)
            ia, ib, ta, tb = i(e, G[a]), i(f, G[b]), min(1, t(e, G[a])), min(1, t(f, G[b])); over.append(((e['I'][ia], e['I'][ia + 1], f['I'][ib], f['I'][ib + 1]), (1 - ta, ta, tb - 1, -tb), 7.2 if f['k'] == 'rail' else 6.2, a, b))
    st = 0
    for a, b, p in stacked(E, G):                                          # (and where one runs along over the other, as the terminal's decks do: over it all the way)
        e, f = E[a], E[b]; i = lambda e, l: min(int(l.project(p) / e['ds']), len(e['I']) - 2); ia, ib = i(e, G[a]), i(f, G[b]); ta, tb = min(1, G[a].project(p) / e['ds'] - ia), min(1, G[b].project(p) / f['ds'] - ib)
        over.append(((e['I'][ia], e['I'][ia + 1], f['I'][ib], f['I'][ib + 1]), (1 - ta, ta, tb - 1, -tb), 7.2 if f['k'] == 'rail' else 5.6, a, b)); st += 1
    print('held one over another along their way', st)
    for k, e in enumerate(E):                                              # (a bridge is drawn tight between what holds it, not swinging up and down like a spline; and it never goes under the ground)
        if not e['br'] or e['k'] == 'rail': continue
        for a, b in zip(e['I'], e['I'][1:]): add((a, b), (1, -1), 0, 4 / math.sqrt(max(e['ds'], 3)))
        up = 5.4 * max(0, min(e['lay'], 3) - 1); q = int(up / .06 / max(e['ds'], 1))      # (the map's layer 2 is a second storey, 3 a third; the first and last 90 m of each storey are its ramp)
        for j, a in enumerate(e['I'][2:-2]): over.append(((a, a, a, a), (1, 0, 0, 0), g[a] + .4 + (up if q <= j < len(e['I']) - 4 - q else 0), k, k))
    if level:                                                              # (two roads that cross on the ground, and the map has no node there: one surface)
        lane = [g.buffer(e['w'] / 2 + .2, cap_style='flat') for g, e in zip(G, E)]; TL = shapely.STRtree(lane); yat = lambda e, l, p: np.interp(l.project(p), np.r_[0, np.cumsum(np.hypot(*np.diff(e['P'], axis=0).T))], e['y']); m = 0
        for a, b in TL.query(lane, predicate='intersects').T:              # (and so wherever their lanes lie over one another)
            e, f = E[a], E[b]
            if a >= b or 'rail' in (e['k'], f['k']) or 'track' in (e['type'], f['type']) or e['br'] or e['tn'] or f['br'] or f['tn']: continue
            q = lane[a].intersection(lane[b])
            for o in getattr(q, 'geoms', [q]):
                if o.geom_type != 'Polygon' or o.area < .5: continue
                s = [G[a].project(Point(c)) for c in o.exterior.coords]
                for t in np.linspace(min(s), max(s), int((max(s) - min(s)) // 6) + 2):
                    p = G[a].interpolate(t); p = shapely.ops.nearest_points(o, p)[0]
                    if 'y' in e and 'y' in f and abs(yat(e, G[a], p) - yat(f, G[b], p)) > 2.5: continue
                    ia, ib = (min(int(l.project(p) / r['ds']), len(r['I']) - 2) for r, l in ((e, G[a]), (f, G[b]))); ta, tb = min(1, G[a].project(p) / e['ds'] - ia), min(1, G[b].project(p) / f['ds'] - ib)
                    add((e['I'][ia], e['I'][ia + 1], f['I'][ib], f['I'][ib + 1]), (1 - ta, ta, tb - 1, -tb), 0, 14); m += 1
        print('lanes over one another, held at one height', m)
        base = len(rhs)
    print('unknown heights', n, 'crossings over one another', len(over)); base = len(rhs); act = set(range(len(over))); h = g.copy(); pull = {}
    for it in range(24 if level else 9):
        rw, cl, vl, rh = rows[:], cols[:], vals[:], rhs[:]; q = base
        for k in act:
            ix, v, c, _, _ = over[k]
            for i, u in zip(ix, v): rw.append(q); cl.append(i); vl.append(u * 12)
            rh.append(c * 12); q += 1
        # a slope over what its class allows pulls straight
        for e in E:
            I = e['I']; s = np.abs(np.diff(h[I])) / max(e['ds'], 1); lim = .035 if e['k'] == 'rail' else .05 if e['k'] == 'motorway' else .065 if e['k'] in ('link', 'arterial') else .1
            if it: pull.update({(id(e), k): math.copysign(1, h[I[k + 1]] - h[I[k]]) for k in np.nonzero(s > lim)[0]})
            for k in range(len(s)):                                       # (once pulled it stays so: else it springs back in the next round)
                if (id(e), k) in pull: rw += [q, q]; cl += [I[k], I[k + 1]]; vl += [-9, 9]; rh.append(9 * pull[id(e), k] * lim * .92 * e['ds']); q += 1
        M = sp.csr_matrix((vl, (rw, cl)), shape=(q, n)); h = sl.spsolve((M.T @ M + sp.eye(n) * 1e-9).tocsc(), M.T @ np.array(rh)); gap = [np.dot(h[list(o[0])], o[1]) for o in over]; act = {k for k, o in enumerate(over) if gap[k] < o[2] + .02 or k in act and gap[k] < o[2] + .05}
    q = [k for k, o in enumerate(over) if o[3] != o[4]]; over = [over[k] for k in q]; gap = [gap[k] for k in q]
    print('least room under a bridge', round(min(gap), 2), 'under 5.5 m:', sum(v < 5.5 for v in gap), 'steepest', {k: round(max(np.abs(np.diff(h[e['I']])).max() / max(e['ds'], 2) for e in E if e['k'] == k), 3) for k in set(e['k'] for e in E)}, 'off the ground by', np.percentile(h - g, [1, 10, 50, 90, 99]).round(1))
    for o, v in sorted(zip(over, gap), key=lambda q: q[1])[:8]: print('  ', round(v, 1), [(E[i]['type'], E[i]['name'], E[i]['lay']) for i in o[3:]], X[o[0][0]].round())
    for e in E:
        y = h[e['I']]; d = np.linspace(0, 1, len(y)); e['y'] = np.interp(np.linspace(0, 1, len(e['P'])), d, y)
def bridges(E):                                                            # (where one road is well above another and the map has no bridge there, as just past a bridge's mapped end: the upper one is a bridge as far as it is over the lower)
    G = [LineString(e['P']) for e in E]; T = shapely.STRtree(G); cut = C.defaultdict(list); yat = lambda k, p: np.interp(G[k].project(p), np.r_[0, np.cumsum(np.hypot(*np.diff(E[k]['P'], axis=0).T))], E[k]['y'])
    lane = [g.buffer(e['w'] / 2 + .3, cap_style='flat') for g, e in zip(G, E)]; T = shapely.STRtree(lane)
    for a, b in T.query(lane, predicate='intersects').T:
        e, f = E[a], E[b]
        if a == b or 'rail' in (e['k'], f['k']) or 'track' in (e['type'], f['type']) or e['br'] or e['tn'] or f['br'] or f['tn'] or {e['i'], e['j']} & {f['i'], f['j']}: continue
        q = lane[a].intersection(lane[b])
        for p in getattr(q, 'geoms', [q]):
            if p.geom_type != 'Polygon' or p.area < 1 or yat(a, p.centroid) - yat(b, p.centroid) < 2.5: continue
            s = [G[a].project(Point(c)) for c in p.exterior.coords]; cut[a].append((min(s) - 2, max(s) + 2, f['lay'] + 1))
    out = []; n = 0
    for k, e in enumerate(E):
        if k not in cut: out.append(e); continue
        L = G[k].length; I = []
        for a, b, l in sorted(cut[k]):
            a, b = 0 if a < 8 else a, L if b > L - 8 else b
            if I and a < I[-1][1] + 8: I[-1] = (I[-1][0], max(b, I[-1][1]), max(l, I[-1][2]))
            else: I.append((a, b, l))
        S = [0.]; B = []
        for a, b, l in I:
            if a > S[-1]: S.append(a); B.append(None)
            S.append(b); B.append(l)
        if S[-1] < L: S.append(L); B.append(None)
        node = [e['i']] + [f'b{k}_{i}' for i in range(1, len(S) - 1)] + [e['j']]
        for i, l in enumerate(B):
            p = dict(e); p['P'] = resample(np.array(shapely.ops.substring(G[k], S[i], S[i + 1]).coords), 4); p['i'], p['j'] = node[i], node[i + 1]; p['y'] = np.interp(S[i] + np.r_[0, np.cumsum(np.hypot(*np.diff(p['P'], axis=0).T))], np.r_[0, np.cumsum(np.hypot(*np.diff(e['P'], axis=0).T))], e['y'])
            if l is not None: p['br'] = 1; p['lay'] = max(e['lay'], l); n += 1
            if 'turn' in p and i < len(B) - 1 and e['one']: p['turn'] = None
            out.append(p)
    print('bridges the map leaves out', n); return out
def main():
    E = read(); profile(E); E = join(E)
    for e in E: smooth(e)
    beside(E); E = cityjoin(E); E = [e for e in E if len(e['P']) > 1 and LineString(e['P']).length > .3]; heights(E); E = bridges(E); heights(E, True)
    for e in E:
        for k in ('I', 'Q', 'g', 'x'): e.pop(k, None)
    ap.save('net', E); print('roads', len(E), 'km', round(sum(LineString(e['P']).length for e in E) / 1000), C.Counter(e['k'] for e in E))
if __name__ == '__main__': main()

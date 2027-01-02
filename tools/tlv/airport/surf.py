#!/usr/bin/env python3
"""The surfaces of the airport's area, computed from the net (net.py) by the rules of ROADS_RULES.md: asphalt, pavements, kerbs,
verges, markings, bridges, tunnels, barriers, the railway, and the ground shaped round them. By squares of 500 m -> raw-ap/cells/I_J.pkl
A surface is {group: [vertices n x 3, triangles m x 3, extra n x k or None]}, in the game's metres.
python tools/tlv/airport/surf.py [I_J ...]   (4 processes, about 5 minutes for all)"""
import collections as C, json, math, os, pickle, sys, time
import mapbox_earcut as ec, numpy as np, shapely
from multiprocessing import Pool
from scipy import ndimage as nd
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
import airside, ap, net, road_rules as rr
CELL, SL = 500, 20
polys = lambda g: [p for p in (getattr(g, 'geoms', [g])) if p.geom_type == 'Polygon' and p.area > .02] if not g.is_empty else []
lines = lambda g: [p for p in (getattr(g, 'geoms', [g])) if p.geom_type == 'LineString' and p.length > .05] if not g.is_empty else []
def flatp(g):
    o = []
    for p in getattr(g, 'geoms', [g]): o += flatp(p) if hasattr(p, 'geoms') else [p] if p.geom_type == 'Polygon' and p.area > .01 else []
    return o
def crop(g, a, b, c, d):                                                   # (a straight-sided cut; the quick way fails on a sliver of three points)
    try: return shapely.clip_by_rect(g, a, b, c, d)
    except shapely.errors.GEOSException: return g.buffer(0).intersection(box(a, b, c, d))
def U(L): return shapely.union_all(L) if len(L) else Polygon()
def off(P, d):                                                             # a line d metres right of the line P (d may be one a point)
    T = np.gradient(P, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; return P + np.c_[-T[:, 1], T[:, 0]] * np.reshape(d, (-1, 1))
def dens(P, s):
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.unique(np.r_[d, np.arange(0, d[-1], s)]); return np.c_[np.interp(q, d, P[:, 0]), np.interp(q, d, P[:, 1])]
class Net:
    def __init__(s):
        s.E = E = ap.raw('net')
        for e in E:
            l, r = e.get('sh', (0, 0)); g = LineString(e['P']); e['line'] = g; e['hw'] = e['w'] / 2; c = g if l == r else LineString(off(e['P'], (r - l) / 2))
            e['lane'] = g.buffer(e['hw'], cap_style='flat', join_style='round'); e['band'] = c.buffer(e['hw'] + (l + r) / 2, cap_style='flat', join_style='round') if e['k'] != 'rail' else g.buffer(2.3, cap_style='flat')
            e['kind'] = 'rail' if e['k'] == 'rail' else 'dirt' if e['c'] == 'track' else 'road'
            d = np.hypot(*np.diff(e['P'], axis=0).T); e['S'] = np.r_[0, np.cumsum(d)]
            e['lev'] = 1 if e['br'] else -1 if e['tn'] else 0
        s.T = shapely.STRtree([e['line'] for e in E]); s.at = C.defaultdict(list)
        for k, e in enumerate(E): s.at[e['i']].append((k, 0)); s.at[e['j']].append((k, 1))
        s.nodes = {n: E[L[0][0]]['P'][0 if L[0][1] == 0 else -1] for n, L in s.at.items()}; s.nk = list(s.nodes); s.NT = shapely.STRtree([Point(s.nodes[n]) for n in s.nk])
        I = ap.layer('infrastructure'); pt = lambda *c: [(r, g) for r, g in I if r['class'] in c and g.geom_type == 'Point']
        sig = shapely.STRtree([g for r, g in pt('traffic_signals')]); s.sig = set()
        for n, L in s.at.items():
            if len([1 for k, _ in L if E[k]['kind'] == 'road']) >= 3 and sig.query(Point(s.nodes[n]), 'dwithin', 14).size: s.sig.add(n)
        s.X = [(g, r) for r, g in pt('crossing') if dict(r.get('source_tags') or []).get('crossing') != 'unmarked']; s.XT = shapely.STRtree([g for g, r in s.X])
        LU = [(r, g) for r, g in ap.layer('land_use')]; s.town = [g for r, g in LU if r['class'] in ('residential', 'commercial', 'industrial', 'retail', 'education', 'school', 'university', 'hospital')]; s.TT = shapely.STRtree(s.town)
        f = os.path.join(ap.RAW, 'blds.json'); s.GR = shapely.union_all([Polygon(b['o']).buffer(3.5, join_style='mitre') for b in json.load(open(f)) if b['k'] == 'gate']) if os.path.exists(f) else Polygon()      # (a checkpoint's forecourt: all under its roof is paved)
        s.B = [g for r, g in ap.layer('building')]; s.BT = shapely.STRtree(s.B)
        s.lots = [(r, g) for r, g in I if r['class'] == 'parking' and g.geom_type in ('Polygon', 'MultiPolygon')]; s.LT = shapely.STRtree([g for r, g in s.lots])
        s.air = airside.make(); s.PT = shapely.STRtree([g for g, _ in s.air['paint']]); shapely.prepare(s.air['all'])
        s.R = ap.region()[1]; s.DTM = np.load(os.path.join(ap.RAW, 'dtm.npy'))
        for e in E:
            u = e['kind'] == 'road' and e['sh'] == (0, 0) and e['c'] != 'service' and not (e['link'] and e['v'] >= 70)
            if u and not e.get('sw'): m = e['line'].interpolate(.5, normalized=True); u = bool(s.TT.query(m, 'intersects').size or s.BT.query(m, 'dwithin', 30).size)
            e['u'] = int(u and e.get('sw') != 'no'); e['walk'] = (2.2 if e['k'] in ('local',) else 3) if e['u'] else 0; e['ht'] = (max(e['sh']) if e['kind'] == 'road' else 0) + e['hw'] + e['walk']
        s.taper(); s.LT_ = shapely.STRtree([e['lane'].buffer(.12) for e in s.E]); s.part(); s.GT = shapely.STRtree(s.gaps)
    def taper(s):                                                          # (where a road goes over into a narrower one: not at once, but over the length the rules give, ROADS_RULES.md 4. e['dl']: how much wider each side is at each point)
        s.tapers = 0
        for n, L in s.at.items():
            L = [q for q in L if s.E[q[0]]['kind'] == 'road']
            if len(L) != 2 or L[0][0] == L[1][0]: continue
            (a, x), (b, y) = L; e, f = s.E[a], s.E[b]
            if e['one'] != f['one'] or e['round'] or f['round'] or e['lev'] != f['lev']: continue
            if e['w'] > f['w']: e, f, x, y = f, e, y, x
            q = (f['w'] - e['w']) / 2
            if q < .25: continue
            T = min(q * rr.TAPER.get(e['k'], 10), e['line'].length * .8); d = e['S'] if x == 0 else e['S'][-1] - e['S']; e['dl'] = np.maximum(e.get('dl', 0), q * np.clip(1 - d / max(T, .1), 0, 1)); s.tapers += 1
        for e in s.E:
            if 'dl' not in e: continue
            poly = lambda l, r: Polygon(np.concatenate([off(e['P'], r), off(e['P'], l)[::-1]])).buffer(0); h = e['hw'] + e['dl']; l, r = e['sh']
            e['lane'] = e['lane'].union(poly(-h, h)); e['band'] = e['band'].union(poly(-h - l, h + r)); e['ht'] += float(e['dl'].max())
    def part(s):                                                           # (two roads side by side at different heights: the lesser one's edge is cut back, .4 m clear, and nothing is filled in between, or one sheet of asphalt would climb from the one to the other. A shoulder gives way to a lane)
        import hashlib, inspect                                             # (kept between runs: it takes a minute and a half)
        E = s.E; f_ = os.path.join(ap.RAW, 'part.pkl'); key = hashlib.md5(b''.join(E[k]['P'].tobytes() + E[k]['y'].tobytes() + repr((E[k]['w'], E[k]['lev'], E[k].get('sh'))).encode() for k in range(len(E))) + inspect.getsource(Net.part).encode()).hexdigest()
        if os.path.exists(f_):
            o = pickle.load(open(f_, 'rb'))
            if o['key'] == key:
                for k, g in o['band'].items(): E[k]['band'] = g
                s.gaps, s.cuts, s.gaplev = o['gaps'], o['cuts'], o['gaplev']; return
        old = [e['band'] for e in E]; s.cuts = 0; s.gaps = []; s.gaplev = []; yat = lambda e, P: np.interp(shapely.line_locate_point(e['line'], P), e['S'], e['y'])
        for lev in (0, 1):
            K = [k for k, e in enumerate(E) if e['kind'] == 'road' and e['lev'] == lev]; T = shapely.STRtree([E[k]['band'] for k in K])
            for a, b in T.query(T.geometries, 'dwithin', 9).T:
                e, f = E[K[a]], E[K[b]]
                if a == b or lev and e['lay'] != f['lay'] or (f['r'], -f['w'], a) > (e['r'], -e['w'], b) or abs(e['y'].max() - f['y'].min()) < .3 and abs(f['y'].max() - e['y'].min()) < .3: continue      # (e: the lesser)
                g = e['band'].buffer(4.5).intersection(f['band'].buffer(4.5))
                if g.area < .05: continue
                x0, z0, x1, z1 = g.bounds; X, Z = np.meshgrid(np.arange(x0, x1 + 1.5, 1.5), np.arange(z0, z1 + 1.5, 1.5)); P = shapely.points(np.c_[X.ravel(), Z.ravel()]); P = P[shapely.dwithin(P, g, .5)]
                if not len(P): continue
                dh = np.abs(yat(e, P) - yat(f, P)); bad = dh > .3
                for n in {e['i'], e['j']} & {f['i'], f['j']}: bad &= ~(shapely.dwithin(P, Point(s.nodes[n]), e['hw'] + f['hw'] + 3) & (dh < .9))      # (at the junction they share they are one surface)
                if not bad.any(): continue
                z = shapely.union_all(shapely.buffer(P[bad], 1.6, quad_segs=2)).buffer(4).buffer(-4).buffer(-1).buffer(1).simplify(.35);      # (its edge straight, not in scallops)
                f['band'] = f['band'].difference(e['lane'].buffer(.4).difference(f['lane'].buffer(.4)).intersection(z)); e['band'] = e['band'].difference(f['band'].buffer(.4).intersection(z)); s.gaps.append(z); s.gaplev.append(lev); s.cuts += 1
        pickle.dump(dict(key=key, band={k: e['band'] for k, e in enumerate(E) if e['band'] is not old[k]}, gaps=s.gaps, cuts=s.cuts, gaplev=s.gaplev), open(f_, 'wb'))
N = None
def height(X, ks):                                                         # the surface's height at the points X, from the roads ks that make it
    E = N.E; y = np.zeros(len(X)); w = np.zeros(len(X)); P = shapely.points(X)
    L = np.array([E[k]['line'] for k in ks]); T = shapely.STRtree(L); H = np.array([E[k]['ht'] for k in ks]); i, j = T.query(P, 'dwithin', 12); d = shapely.distance(P[i], L[j]) - H[j]; ok = d < 3; i, j, d = i[ok], j[ok], d[ok]
    s = shapely.line_locate_point(L[j], P[i]); v = np.zeros(len(i))
    for q in np.unique(j): m = j == q; e = E[ks[q]]; v[m] = np.interp(s[m], e['S'], e['y'])
    if len(i):                                                             # (one road is the point's own: the one whose asphalt it stands on. What lies at another height beside it has no say here)
        B = np.array([E[k]['band'] for k in ks]); db = np.round(shapely.distance(P[i], B[j]), 1); bw = np.array([E[k]['hw'] + max(E[k]['sh'] if E[k]['kind'] == 'road' else (0, 0)) for k in ks])[j]; rel = (d + H[j]) / bw; db_ = shapely.distance(P[i], B[j]); o = np.lexsort((rel, db, i)); first = o[np.r_[True, i[o][1:] != i[o][:-1]]]; own = np.zeros(len(X)); own[i[first]] = v[first]
        w_ = np.clip((.5 - np.abs(v - own[i])) / .2, 0, 1)
    else: w_ = rel = db_ = np.zeros(0)
    u = w_ / (.3 + db_) ** 2 * (1.4 - np.clip(rel, 0, 1)) ** 2; np.add.at(y, i, u * v); np.add.at(w, i, u); bad = w == 0; y[~bad] /= w[~bad]
    if bad.any():
        q, _ = T.query_nearest(P[bad], return_distance=True, all_matches=False); z = np.zeros(bad.sum())
        for a, b in q.T: e = E[ks[b]]; z[a] = np.interp(e['line'].project(P[bad][a]), e['S'], e['y'])
        y[bad] = z
    return y
def dtm(X): return nd.map_coordinates(N.DTM, [(X[:, 1] - ap.GZ0) / 10, (X[:, 0] - ap.GX0) / 10], order=1, mode='nearest')
def tri(g, bx, s=SL):                                                       # a polygon in triangles, cut by squares of s metres so that it can follow the heights
    V, F = [], []; n = 0
    for p in flatp(g):
        a, b, c, d = p.bounds
        for i in range(int((a - bx[0]) // s), int((c - bx[0]) // s) + 1):
            col = crop(p, bx[0] + i * s, b - 1, bx[0] + i * s + s, d + 1)
            for j in range(int((b - bx[1]) // s), int((d - bx[1]) // s) + 1):
                for q in flatp(crop(col, bx[0] + i * s, bx[1] + j * s, bx[0] + i * s + s, bx[1] + j * s + s)):
                    R = [np.array(r.coords)[:-1] for r in (q.exterior, *q.interiors)]; v = np.concatenate(R); t = ec.triangulate_float64(v, np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1, 3).astype(np.int64)
                    if not len(t): continue
                    A, B_, C_ = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; cr = (B_[:, 0] - A[:, 0]) * (C_[:, 1] - A[:, 1]) - (B_[:, 1] - A[:, 1]) * (C_[:, 0] - A[:, 0]); t = t[np.abs(cr) > 1e-5]; cr = cr[np.abs(cr) > 1e-5]; t[cr > 0] = t[cr > 0][:, ::-1]      # (facing up)
                    V.append(v); F.append(t + n); n += len(v)
    return (np.concatenate(V), np.concatenate(F)) if V else (np.zeros((0, 2)), np.zeros((0, 3), int))
class Mesh:
    def __init__(s): s.g = C.defaultdict(lambda: [[], [], [], 0])
    def add(s, g, V, F, X=None):
        if not len(F): return
        G = s.g[g]; G[0].append(np.asarray(V, float)); G[1].append(np.asarray(F, int) + G[3]); G[3] += len(V)
        if X is not None: G[2].append(np.asarray(X, float))
    def out(s): return {k: (np.concatenate(v[0]), np.concatenate(v[1]), np.concatenate(v[2]) if v[2] else None) for k, v in s.g.items()}
    def strip(s, g, A, B, X=None, flip=False):                              # (a band between two lines of 3-D points, A left and B right of the way: facing up)
        n = len(A); V = np.concatenate([A, B]); i = np.arange(n - 1); F = np.concatenate([np.c_[i, i + 1, i + n], np.c_[i + 1, i + n + 1, i + n]]); s.add(g, V, F[:, ::-1] if flip else F, X)
class Sampler:                                                               # (heights read off triangles already made: what lies on them lies exactly)
    def __init__(s, V, F): s.V, s.F = V, F; s.T = shapely.STRtree(shapely.polygons(V[F][:, :, [0, 2]])) if len(F) else None
    def __call__(s, X, y):
        if s.T is None or not len(X): return y
        i, j = s.T.query(shapely.points(X), 'intersects'); q = s.V[s.F[j]]; a, b, c = q[:, 0], q[:, 1], q[:, 2]; p = X[i]; d = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 2] - c[:, 2]) + 1e-12
        u = ((b[:, 2] - c[:, 2]) * (p[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (p[:, 1] - c[:, 2])) / d; v = ((c[:, 2] - a[:, 2]) * (p[:, 0] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (p[:, 1] - c[:, 2])) / d; o = y.copy(); o[i] = u * a[:, 1] + v * b[:, 1] + (1 - u - v) * c[:, 1]; return o
def clip_(g, b): return g.intersection(b) if g.intersects(b) else Polygon()
def cap(w): return dict(cap_style='flat', join_style='mitre')
WH, YE = 0, 1
def marks(k, E, near, sig, bx):                                             # a road's painted lines: [(line, width, colour, dash on, dash off)]
    e = E[k]
    if e['kind'] != 'road' or e['c'] in ('service', 'track', 'living_street') or e['tn'] and 0: return [], []
    P, w, lw = e['P'], e['w'], e['lw']; big = e['sh'] != (0, 0); mw = e['k'] == 'motorway' or e['big']; L = []; X = []
    dash = (3, 9, .15) if mw else (3, 6, .12) if big or e['link'] else (1, 2, .1); n = e['lf'] + e['lb']
    if e['one']: L += [(-w / 2 + i * lw, dash[2], WH, *dash[:2], 0) for i in range(1, n)]
    elif w / lw >= 1.9 and not (e['k'] == 'local' and n <= 2):
        c = -w / 2 + e['lb'] * lw; L += [(-w / 2 + i * lw, dash[2], WH, *dash[:2], 0) for i in range(1, n) if i != e['lb']]
        L += [(c - .1, .1, WH, 0, 0, 0), (c + .1, .1, WH, 0, 0, 0)] if n > 2 or e['k'] == 'arterial' else [(c, .1, WH, 3, 3, 0)]
    if big: L += [(-w / 2 + .1, .15, YE, 0, 0, 1), (w / 2 - .1, .15, YE, 0, 0, 1)]
    cut, soft = [], []
    for f in near:
        q = E[f]
        if f == k or q['kind'] != 'road' or q['lev'] != e['lev'] and not {q['i'], q['j']} & {e['i'], e['j']}: continue
        sh = {q['i'], q['j']} & {e['i'], e['j']}
        if q['r'] < e['r'] or q['r'] == e['r'] and not e['round'] or q['round']: cut.append(q['lane'])
        elif q['link'] and q['one']: soft.append(q['lane'])
        elif sh & sig: cut.append(q['lane'])
        elif q['c'] != 'service' or not big: soft.append(q['lane'])
    cut = U(cut); soft = U(soft); o = []
    for d, wd, col, on, of, edge in L:
        g = LineString(off(P, d + math.copysign(1, d) * e['dl'] if edge and 'dl' in e else d)); g = g.difference(cut) if not cut.is_empty else g
        if edge and not soft.is_empty:
            x = g.intersection(soft); g = g.difference(soft)
            if e['one'] and big: o += [(h, .3, WH, 3, 1.5) for h in lines(shapely.line_merge(x) if x.geom_type == 'MultiLineString' else x) if h.length > 4]
        for h in lines(shapely.line_merge(g) if g.geom_type == 'MultiLineString' else g):
            if h.length > rr.LINE_MIN: o.append((h, wd, col, on, of))
    return o, cut
ARROW = np.array([(-.06, 0), (-.06, 2.6), (-.28, 2.6), (0, 4), (.28, 2.6), (.06, 2.6), (.06, 0)])
ARR_T = np.array([(-.06, 0), (-.06, 2.2), (.35, 2.75), (.2, 3.0), (.95, 3.1), (.75, 2.35), (.6, 2.6), (.06, 2.0), (.06, 0)])
def symbols(k, E, sig, cut, bx):                                            # the stop lines, the arrows of turn:lanes, the crossings: [(polygon, colour)]
    e = E[k]; o = []
    if e['kind'] != 'road' or e['c'] == 'track': return o
    g = e['line']; L = g.length; P, w, lw = e['P'], e['w'], e['lw']
    def fr(s): p = np.array(g.interpolate(s).coords[0]); a, b = g.interpolate(max(s - .5, 0)).coords[0], g.interpolate(min(s + .5, L)).coords[0]; t = np.subtract(b, a); t /= np.hypot(*t) + 1e-9; return p, t, np.array([-t[1], t[0]])
    def put(G, s, d, up, col=WH): p, t, n = fr(s); o.append((Polygon([p + n * (d + a * up) + t * (b * up) for a, b in G]), col))
    zs = []
    if e['c'] != 'service':
        for q in N.XT.query(g, 'dwithin', 1.5):
            x, r = N.X[q]; s = g.project(x)
            if s < 2 and len(N.at[e['i']]) > 2 or s > L - 2 and len(N.at[e['j']]) > 2 or any(abs(s - z) < 7 for z in zs) or e['v'] > 70: continue
            zs.append(s); m = max(1, int((w - .4) // 1)); a0 = -(m - .5) / 2
            for i in range(m): put([(a0 + i, -1.8), (a0 + i + .5, -1.8), (a0 + i + .5, 1.8), (a0 + i, 1.8)], s, 0, 1)
    for end, n in ((1, e['j']), (0, e['i'])):
        nl = e['lf'] if end else e['lb']
        if not nl or len([1 for q, _ in N.at[n] if E[q]['kind'] == 'road' and E[q]['c'] != 'service']) < 3 or e['c'] == 'service': continue
        L0 = g if end else LineString(P[::-1]); q = L0.difference(cut) if cut and not cut.is_empty else L0; q = lines(q)
        if not q: continue
        s = max(L0.project(Point(h.coords[-1])) for h in q); merge = any(E[f]['r'] < e['r'] and E[f]['one'] and e['one'] and E[f]['j' if z else 'i'] == n and abs(np.dot(*[(lambda v: v / (np.hypot(*v) + 1e-9))(np.subtract(E[a]['P'][-1 if b else 0], E[a]['P'][-3 if b else 2 if len(E[a]['P']) > 2 else -1])) for a, b in ((k, end), (f, z))])) > .7 for f, z in N.at[n] if len(E[f]['P']) > 2 and len(P) > 2)
        if s < 6 or merge or e['round'] or not (n in sig or s < L - 1): continue
        z = [v if end else L - v for v in zs if 0 < s - (v if end else L - v) < 12]; s = min(z) - 3.1 if z else s - .8; u = 1 if end else -1; ss = s if end else L - s
        if s < 2: continue
        d1 = w / 2; d0 = d1 - nl * lw; a, b = (d0, d1) if end else (-d1, -d0); put([(a + .15, -.15), (b - .15, -.15), (b - .15, .15), (a + .15, .15)], ss, 0, 1)
        tl = (e.get('turn') or (None, None))[0 if end else 1]
        if tl and n in sig or tl and e['k'] != 'motorway':
            T = tl.split('|')
            if len(T) == nl:
                for back in (9, 32):
                    if s - back < 6: break
                    for i, t in enumerate(T):
                        c = d0 + (i + .5) * lw
                        for m in t.split(';'):
                            G = ARROW if 'through' in m else ARR_T if 'right' in m else ARR_T * [-1, 1] if 'left' in m else None
                            if G is not None: put(G, (s - back) if end else L - (s - back), c if end else -c, u)
    return o
def clear(l, yf, top, skip=()):                                             # (a wall's or a rail's line without what would stand across a lane, at a car's height. yf: its foot's height at points; top: how high it is)
    E = N.E; cut = []
    for k in N.LT_.query(l, 'intersects'):
        e = E[k]
        if k in skip or e['kind'] != 'road': continue
        for h in lines(l.intersection(N.LT_.geometries[k])):
            P = np.array([h.interpolate(t, normalized=True).coords[0] for t in np.linspace(.02, .98, 2 + int(h.length // 12))]); yr = np.interp(shapely.line_locate_point(e['line'], shapely.points(P)), e['S'], e['y']); yw = yf(P); b = (yw + top > yr + .2) & (yw < yr + 1.7)
            if b.all(): cut.append(h.buffer(.05))
            elif b.any():
                for i in np.nonzero(b)[0]: cut.append(shapely.ops.substring(h, max(0, i - .6) / (len(b) - 1), min(1, (i + .6) / (len(b) - 1)), normalized=True).buffer(.05))
    return lines(l.difference(U(cut))) if cut else [l]
def level(A, gr, bx, sl):                                                    # (what is filled in between two roads, a corner's rounding say, and would be a steep face: left out)
    E = N.E
    for _ in range(5):
        v, f = tri(crop(A, bx[0] - 20, bx[1] - 20, bx[2] + 20, bx[3] + 20), (bx[0] - 20, bx[1] - 20), sl)
        if not len(f): break
        y = height(v, gr); t = np.c_[v[:, 0], y, v[:, 1]][f]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); bad = (np.hypot(c[:, 0], c[:, 2]) > .25 * np.abs(c[:, 1])) & (np.ptp(t[:, :, 1], axis=1) > .3)
        q = U([Polygon(p).buffer(.02) for p in t[bad][:, :, [0, 2]]]).difference(U([E[k]['band'].buffer(.02) for k in gr]))
        if q.area < .05: break
        A = U(flatp(A.difference(q.buffer(.03))))
    return A
def cell(ij):
    I, J = ij; E = N.E; bx = (I * CELL, J * CELL, I * CELL + CELL, J * CELL + CELL); Bx = box(*bx); M = Mesh(); big = Bx.buffer(70, join_style='mitre')
    ks = [int(k) for k in N.T.query(big, 'intersects')]; R = N.R; gr = [k for k in ks if E[k]['kind'] == 'road' and E[k]['lev'] == 0]; props = []
    nn = [N.nk[q] for q in N.NT.query(big, 'intersects')]; sig = N.sig
    bend = max([np.abs(e['y'][4:] - 2 * e['y'][2:-2] + e['y'][:-4]).max() for e in (E[k] for k in ks) if e['kind'] == 'road' and len(e['y']) > 8 and e['line'].intersects(Bx)], default=0); sl = 5 if bend > .5 else 10 if bend > .15 else SL      # (a road that bends up or down needs smaller pieces)
    # ---- the asphalt on the ground: one surface, its corners rounded
    A = U([E[k]['band'] for k in gr]); add = []
    for n in nn:
        L = [E[k] for k, _ in N.at[n] if E[k]['kind'] == 'road' and E[k]['lev'] == 0]
        if len(L) < 2: continue
        p = Point(N.nodes[n]); add.append(p.buffer(min(e['hw'] for e in L)))
        if len(L) >= 3: r = min(rr.KERB_R.get(e['k'], 5) for e in L); h = max(e['ht'] for e in L); add.append(('n', p, r, h))
    A = U([A] + [q for q in add if not isinstance(q, tuple)]); A = A.buffer(.6).buffer(-.6)
    clos = []
    for q in add:
        if isinstance(q, tuple): _, p, r, h = q; c = p.buffer(h + r * 1.7 + 3); l = A.intersection(c); clos.append(l.buffer(r, quad_segs=6).buffer(-r, quad_segs=6).intersection(c))
    A = U([A] + clos).simplify(.03); gp, gp1 = (U([N.gaps[q] for q in N.GT.query(big) if N.gaplev[q] == v]) for v in (0, 1));      # (a deck is not cut by what runs far below it)
    A = A.difference(gp.difference(U([E[k]['band'] for k in gr]))); house = U([N.B[q] for q in N.BT.query(big)]); dirt = U([E[k]['band'] for k in ks if E[k]['kind'] == 'dirt' and E[k]['lev'] == 0]).difference(A)
    A = level(A, gr, bx, sl) if gr else A
    lots = U([N.lots[q][1].buffer(0) for q in N.LT.query(big) if dict(N.lots[q][0].get('source_tags') or []).get('parking', 'surface') in ('surface', 'yes', 'street_side', 'lane')]); rail = U([E[k]['band'] for k in ks if E[k]['kind'] == 'rail' and E[k]['lev'] == 0])
    air = clip_(N.air['all'], big); lots = lots.difference(house).union(clip_(N.GR, big)).difference(U([A, rail, air]))
    # ---- the pavements and their kerbs
    W = U([E[k]['line'].buffer(E[k]['hw'] + E[k]['walk'], cap_style='flat') for k in gr if E[k]['walk']] + [A.intersection(Point(N.nodes[n]).buffer(1)).buffer(0) for n in ()])
    nob = U([E[k]['band'].buffer(1) for k in gr if E[k]['sh'] != (0, 0)] + [rail.buffer(1)]); W = W.union(W.buffer(2).buffer(-2)).difference(U([A, house.buffer(.05), nob, lots])); W = U([p for p in flatp(W.buffer(-.35).buffer(.35)) if p.area > 4]).difference(A)
    kerb = W.intersection(A.buffer(.16)); walk = W.difference(A.buffer(.16))
    hk = [k for k in gr] or None; clip = lambda g: g.intersection(Bx)
    gm = {}
    def lay(name, g, up, ks_, s=None, X=None):
        s = s or sl
        v, f = tri(clip(g), bx, s)
        if not len(f): return
        y = (height(v, ks_) if ks_ else dtm(v)) + up; V = np.c_[v[:, 0], y, v[:, 1]]; M.add(name, V, f, X); gm.setdefault(name, []).append((V, f))
    if gr:
        lay('asph', A, 0, gr); lay('walk', walk, .15, gr); lay('kerb', kerb, .15, gr)
        for l in lines(shapely.line_merge(W.boundary.intersection(A.boundary.buffer(.02))) if not W.is_empty else Polygon()):      # the kerb's face
            l = l.intersection(Bx)
            for h in lines(l): X = dens(h.coords, 10); y = height(X, gr); M.strip('kerb2', np.c_[X[:, 0], y - .05, X[:, 1]], np.c_[X[:, 0], y + .15, X[:, 1]])
    # ---- lots and dirt roads lie on the ground as it is
    terr = terrain(I, J, ks, A, W, lots)
    def onterr(name, g, up, s=10):
        v, f = tri(clip(g), bx, s)
        if len(f): V = np.c_[v[:, 0], tsample(terr, bx, v) + up, v[:, 1]]; M.add(name, V, f); gm.setdefault(name, []).append((V, f))
    onterr('lot', lots.difference(W), .26); onterr('dirt', dirt.difference(U([W, lots, house, air])), .3)
    for n_ in ('shd', 'apron', 'taxi', 'rwy') if not air.is_empty else (): onterr(n_, clip_(N.air[n_], Bx), .3)
    for g_ in (lots, air):                                                   # (their edge, down to the ground)
        for l in lines(shapely.line_merge(g_.boundary) if g_.boundary.geom_type == 'MultiLineString' else g_.boundary):
            for h in lines(l.intersection(Bx)): X = dens(h.coords, 10); y = tsample(terr, bx, X); cw = g_.contains(Point(off(X, .05)[len(X) // 2])); M.strip('kerb2', np.c_[X[:, 0], y - .3, X[:, 1]], np.c_[X[:, 0], y + (.26 if g_ is lots else .3), X[:, 1]], flip=cw)
    # ---- the verge: gravel from the asphalt's or the pavement's edge down to the ground
    hard = U([A, W]); ver = hard.boundary.difference(U([lots.buffer(.3), house.buffer(.3)])) if gr else Polygon()
    V0 = hard.buffer(1.5, join_style='round', quad_segs=2).difference(U([hard, lots, rail, air])) if gr else Polygon(); v, f = tri(clip(V0), bx, sl)
    if len(f):
        hb = hard.boundary; shapely.prepare(hb); d = shapely.distance(hb, shapely.points(v)); y = height(v, gr); w = W.buffer(.05); iw = shapely.contains_xy(W.buffer(.1), v) if not W.is_empty else np.zeros(len(v), bool); M.add('verge', np.c_[v[:, 0], y + np.where(iw, .15, 0) - np.clip(d / 1.5, 0, 1) * .55, v[:, 1]], f)
    # ---- the islands that are planted: in every roundabout, and between the streets by the terminals and in the office park (grass, shrubs, palms)
    if gr:
        over = U([E[k]['band'].buffer(1.5) for k in ks if E[k]['lev'] == 1] + [rail.buffer(2), lots.buffer(.3), house.buffer(.5), W]); ZN = ((8700, 8300, 9600, 9000), (11150, 8900, 11750, 9450), (12400, 9200, 13700, 10500))
        for g in flatp(A):
            for q in g.interiors:
                h = Polygon(q); x0, z0, x1, z1 = h.bounds; c = h.centroid
                if not 14 < h.area < 3200 or max(x1 - x0, z1 - z0) > 66 or not (4 * np.pi * h.area / h.length ** 2 > .8 and h.area > 30 or any(a < c.x < d and b < c.y < e for a, b, d, e in ZN)): continue
                h = h.buffer(-.25).difference(over).buffer(-.3).buffer(.3); v, f = tri(clip(h), bx, 4)
                if not len(f): continue
                y = np.maximum(height(v, gr) + .07, tsample(terr, bx, v) + .07); M.add('green', np.c_[v[:, 0], y, v[:, 1]], f)
                for l in lines(h.boundary.intersection(Bx)): X = dens(l.coords, 6); y = np.maximum(height(X, gr), tsample(terr, bx, X)) + .07; cw = h.contains(Point(off(X, .05)[len(X) // 2])); M.strip('kerb2', np.c_[X[:, 0], y - .3, X[:, 1]], np.c_[X[:, 0], y + .02, X[:, 1]], flip=cw)
                rn = np.random.default_rng(int(abs(c.x * 7 + c.y * 13))); i1, i2 = h.buffer(-1.3), h.buffer(-2.2); pl = []
                for x, z in ((x, z) for x in np.arange(x0, x1, 13.) for z in np.arange(z0, z1, 13.)) if h.area > 90 else ((c.x, c.y),):
                    p = Point(x + 5, z + 5) if h.area > 90 else Point(x, z)
                    if i2.contains(p): pl.append(p); Bx.contains(p) and props.append(('plant', 'tree', p.x, p.y, 8 if rn.random() < .6 else 6))
                for x in np.arange(x0, x1, 3.1):
                    for z in np.arange(z0, z1, 3.1):
                        p = Point(x + rn.uniform(-.7, .7), z + rn.uniform(-.7, .7)); k_ = rn.random() < .45
                        if k_ and i1.contains(p) and all(p.distance(t) > 1.5 for t in pl) and Bx.contains(p): props.append(('plant', 'extra', p.x, p.y, 'bush', None, round(float(rn.uniform(0, 6.2)), 2), round(float(rn.uniform(.45, .8)), 2)))
    # ---- the bridges: what joins at one height is one deck
    todo = [k for k in ks if E[k]['lev'] == 1 and E[k]['kind'] != 'dirt']; seen = set()
    for k0 in todo:
        if k0 in seen: continue
        S = [k0]; seen.add(k0)
        for k in S:
            for n in (E[k]['i'], E[k]['j']):
                for q, _ in N.at[n]:
                    if q not in seen and q in todo and E[q]['lay'] == E[k]['lay'] and E[q]['kind'] == E[k]['kind']: seen.add(q); S.append(q)
        kd = E[k0]['kind']; D = U([E[k]['line'].buffer(E[k]['ht'] + (1.3 if E[k]['kind'] == 'road' and E[k]['ht'] < 2.3 and E[k]['c'] != 'service' else .45), cap_style='flat')      # (a deck of one lane has a shoulder)
            for k in S] + [Point(N.nodes[n]).buffer(min(E[q]['hw'] for q in S if n in (E[q]['i'], E[q]['j']))) for k in S for n in (E[k]['i'], E[k]['j']) if sum(n in (E[q]['i'], E[q]['j']) for q in S) > 1]).buffer(.5).buffer(-.5); D = D.difference(gp1.difference(U([E[k]['band'] for k in S]))) if kd == 'road' else D; bd = U([E[k]['band'] for k in S]); D = U([level(D, S, bx, sl).buffer(-.35).buffer(1.65).buffer(-1.3).difference(gp1.difference(bd)), U([E[k]['lane'] for k in S])]).simplify(.04) if kd == 'road' else D; th = 1.3      # (no slits and no slivers in a deck's edge)
        ends = U([LineString([off(E[k]['P'], -E[k]['ht'] - 2)[z], off(E[k]['P'], E[k]['ht'] + 2)[z]]).buffer(.3) for k in S for z, n in ((0, E[k]['i']), (-1, E[k]['j'])) if any(q not in S for q, _ in N.at[n]) or len(N.at[n]) == 1])
        top = U([E[k]['band'] for k in S]) if kd == 'rail' else D
        lay('deckr' if kd == 'rail' else 'asph', D, 0, S); v, f = tri(clip(D), bx, sl)
        if not len(f): continue
        y = height(v, S); M.add('conc', np.c_[v[:, 0], y - th, v[:, 1]], f[:, ::-1])
        rim = D.boundary.difference(ends)
        for l in lines(shapely.line_merge(rim) if rim.geom_type == 'MultiLineString' else rim):
            for h in (q for w in lines(l.intersection(Bx)) for q in clear(w, lambda P: height(P, S), 1.05)):
                X = dens(h.coords, 8); y = height(X, S); inn = np.array([shapely.get_coordinates(p)[0] for p in shapely.ops.nearest_points(shapely.MultiPoint(X), X)[:0]]) if 0 else None
                ccw = D.contains(Point(off(X, .1)[len(X) // 2])); i_ = off(X, .28 if ccw else -.28); Y = lambda q, a: np.c_[q[:, 0], y + a, q[:, 1]]; ph = 1.05
                M.strip('conc', Y(X, -th), Y(X, ph), flip=ccw); M.strip('conc', Y(X, ph), Y(i_, ph), flip=ccw); M.strip('conc', Y(i_, ph), Y(i_, 0), flip=ccw); props.append(('wall', X, y, ph))
        for k in S:                                                         # the piers, none on a road below
            e = E[k]; g = e['line']; L = g.length; low = [q for q in ks if q not in S and E[q]['kind'] != 'dirt']; LB = [E[q]['band'].union(E[q]['lane']).buffer(1.2) for q in low]; LB = shapely.STRtree(LB)
            m = int(L // 24)
            for i in range(1, m + 1):
                s = L * i / (m + 1)
                for dv in (0, 4, -4, 8, -8):
                    p = g.interpolate(s + dv)
                    a, b = g.interpolate(max(0, s + dv - 1)).coords[0], g.interpolate(min(L, s + dv + 1)).coords[0]; t = np.subtract(b, a); t = t / (np.hypot(*t) + 1e-9); nr = np.array([-t[1], t[0]]); hw = e['hw'] * .62
                    Q = Polygon([np.array(p.coords[0]) + t * u * .6 + nr * v_ * hw for u, v_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                    yq = float(np.interp(g.project(p), e['S'], e['y'])); c_ = Q.centroid
                    if not any(np.interp(E[low[q]]['line'].project(c_), E[low[q]]['S'], E[low[q]]['y']) < yq - 1.2 for q in LB.query(Q, 'intersects')): break
                else: continue
                if not Bx.contains(p): continue
                yt = float(np.interp(g.project(p), e['S'], e['y'])) - th; yb = float(tsample(terr, bx, np.array(p.coords))[0]) - 1
                if yt - yb < 3.2: continue
                c = np.array(Q.exterior.coords)[:-1]
                for z in range(4): a, b = c[z], c[(z + 1) % 4]; M.add('conc', [(a[0], yb, a[1]), (b[0], yb, b[1]), (b[0], yt, b[1]), (a[0], yt, a[1])], [(0, 2, 1), (0, 3, 2)])
                props.append(('pier', c, yb, yt))
    # ---- the tunnels: walls, a ceiling, a headwall. None of it comes up through a road that passes over: kept .15 under that road's surface
    def cover(X, lay):
        X = np.asarray(X, float); t = np.full(len(X), 1e9); i, j = CT.query(shapely.points(X), 'intersects') if len(CK) else ((), ())
        for q in np.unique(j):
            e = E[CK[q]]
            if e['lay'] <= lay: continue
            m = i[j == q]; t[m] = np.minimum(t[m], np.interp(shapely.line_locate_point(e['line'], shapely.points(X[m])), e['S'], e['y']) - .15)
        return t
    CK = [k for k in ks if E[k]['lev'] == 0 and E[k]['kind'] == 'road']; CT = shapely.STRtree([E[k]['line'].buffer(E[k]['ht'] + .6, cap_style='flat') for k in CK])
    for k in ks:
        e = E[k]
        if e['lev'] != -1 or e['kind'] == 'dirt' or e['lay'] == 0: continue
        B = e['line'].buffer(e['ht'] + .4, cap_style='flat'); lay('asph' if e['kind'] == 'road' else 'deckr', B, 0, [k]); v, f = tri(clip(B), bx, sl)
        if len(f): M.add('conc', np.c_[v[:, 0], np.minimum(height(v, [k]) + 5.4, cover(v, e['lay'])), v[:, 1]], f[:, ::-1])
        for sg in (-1, 1):
            h = [q for w in lines(LineString(off(e['P'], sg * (e['ht'] + .4))).intersection(Bx)) for q in clear(w, lambda P: height(P, [k]), 5.4, (k,))]
            for l in h:
                X = dens(l.coords, 3); y = height(X, [k]); t = np.minimum(y + 5.4, cover(X, e['lay'])); M.strip('conc', np.c_[X[:, 0], y - .1, X[:, 1]], np.c_[X[:, 0], np.maximum(t, y - .1), X[:, 1]], flip=sg > 0); i0 = 0
                for i in range(1, len(X)):                                 # (what stops a car: runs of one height)
                    hh = min(t[i0:i + 1] - y[i0:i + 1])
                    if i == len(X) - 1 or i - i0 >= 8 or abs(min(t[i] - y[i], t[i + 1] - y[i + 1]) - hh) > .3:
                        if hh > 1.2: props.append(('wall', X[i0:i + 1], y[i0:i + 1], float(hh)))
                        i0 = i
        for z, d in ((0, 1), (-1, -1)):
            p = e['P'][z]
            if not Bx.contains(Point(p)) or any(E[q]['lev'] == -1 and q != k for q, _ in N.at[e['i'] if z == 0 else e['j']]): continue
            l, r = off(e['P'], -e['ht'] - 9)[z], off(e['P'], e['ht'] + 9)[z]; l1, r1 = off(e['P'], -e['ht'] - .4)[z], off(e['P'], e['ht'] + .4)[z]; y = e['y'][z]; yt = max(float(dtm(np.array([p]))[0]) + .9, y + 6)
            for a, b, y0, y1 in ((l, l1, y - .6, yt), (r1, r, y - .6, yt), (l1, r1, y + 5.4, yt)):
                F = [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)]; X = dens([a, b], 1.5); c = (X[1:] + X[:-1]) / 2; t = np.minimum(y1, np.minimum(cover(c, e['lay']), np.minimum(cover(X[1:], e['lay']), cover(X[:-1], e['lay']))))
                for q in range(len(c)):
                    if t[q] > y0 + .3: a, b = X[q], X[q + 1]; M.add('conc', [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], t[q], b[1]), (a[0], t[q], a[1])], F)
    # ---- the railway: ballast, and the track as one band (its picture drawn by the game)
    for k in ks:
        e = E[k]
        if e['kind'] != 'rail': continue
        up = .0 if e['lev'] else .25
        for h in lines(e['line'].intersection(Bx)):
            X = dens(h.coords, 12); s = shapely.line_locate_point(e['line'], shapely.points(X)); y = np.interp(s, e['S'], e['y']) + up; a, b = off(X, -1.5), off(X, 1.5); M.strip('track', np.c_[a[:, 0], y + .12, a[:, 1]], np.c_[b[:, 0], y + .12, b[:, 1]], np.r_[np.c_[s * 0, s - s[0]], np.c_[s * 0 + 3, s - s[0]]])
            if not e['lev']:
                for q, w0, w1 in ((-1, 1.5, 3.4), (1, 1.5, 3.4)): a, b = off(X, q * w0), off(X, q * w1); M.strip('ball', np.c_[a[:, 0], y + .12, a[:, 1]], np.c_[b[:, 0], y - .5, b[:, 1]], flip=q < 0)
            if e['lev'] >= 0: props.append(('rail', X, y))
    # ---- what is painted, lying on the asphalt's own triangles
    av = gm.get('asph', []); n = 0; VV, FF = [], []
    for v, f in av: VV.append(v); FF.append(f + n); n += len(v)
    smp = Sampler(np.concatenate(VV), np.concatenate(FF)) if VV else None; Q = []
    for k in ks:
        e = E[k]
        if e['kind'] != 'road' or not e['line'].intersects(Bx.buffer(20)): continue
        nr = [int(q) for q in N.T.query(e['line'], 'dwithin', 22)]; o, cut = marks(k, E, nr, sig, bx)
        for h, wd, col, on, of in o:
            g = h.intersection(Bx) if not on else h
            if not on:
                for l in lines(g): X = dens(l.coords, 10); a, b = off(X, -wd / 2), off(X, wd / 2); Q.append((a, b, col, e['lev'], k))
            else:
                L = h.length; m = int((L + of) // (on + of))
                for i in range(m):
                    s = i * (on + of); c = h.interpolate(s + on / 2)
                    if Bx.contains(c): X = np.array(shapely.ops.substring(h, s, min(L, s + on)).coords); X = X[[0, -1]] if len(X) > 1 else X; len(X) > 1 and Q.append((off(X, -wd / 2), off(X, wd / 2), col, e['lev'], k))
        for p, col in symbols(k, E, sig, cut or None, bx):
            if Bx.contains(p.centroid): v = np.array(p.exterior.coords)[:-1]; t = ec.triangulate_float64(v, np.array([len(v)], np.uint32)).reshape(-1, 3); Q.append((v, t.astype(int), col, e['lev'], k))
    if Q:
        by = C.defaultdict(list)
        for q in Q: by[q[3]].append(q)
        for lev, L in by.items():
            T_ = [smp] if smp else []
            for a, b, col, _, k in L:
                isp = b.dtype.kind == 'i'; v = a if isp else np.concatenate([a, b]); y = height(v, [k]); ys = smp(v, y) if smp else y; y = np.where(np.abs(ys - y) < .5, ys, y) + .015; V = np.c_[v[:, 0], y, v[:, 1]]; X = np.full((len(v), 1), col)
                if isp: cr = (v[b[:, 1], 0] - v[b[:, 0], 0]) * (v[b[:, 2], 1] - v[b[:, 0], 1]) - (v[b[:, 1], 1] - v[b[:, 0], 1]) * (v[b[:, 2], 0] - v[b[:, 0], 0]); b[cr > 0] = b[cr > 0][:, ::-1]; M.add('paint', V, b, X)
                else: m = len(a); i = np.arange(m - 1); M.add('paint', V, np.concatenate([np.c_[i, i + 1, i + m], np.c_[i + 1, i + m + 1, i + m]]), X)
    for q in N.PT.query(Bx, 'intersects') if not air.is_empty else ():
        g, col = N.air['paint'][q]; v, f = tri(clip(g), bx, 10)
        if len(f): M.add('paint', np.c_[v[:, 0], tsample(terr, bx, v) + .33, v[:, 1]], f, np.full((len(v), 1), col))
    # ---- barriers along the fast roads: a steel rail outside, a concrete wall between the two ways
    busy = U([E[k]['band'].buffer(.5) for k in ks if E[k]['kind'] != 'dirt' and E[k]['lev'] == 0])
    for k in gr:
        e = E[k]
        if not e['big'] and not (e['link'] and e['sh'] != (0, 0)): continue
        for sg, d in ((1, e['hw'] + e['sh'][1] + .55), (-1, e['hw'] + e['sh'][0] + .55)):
            l = LineString(off(e['P'], sg * (d + e.get('dl', 0)))); g = l.difference(busy); md = [q for n in (e['i'], e['j']) for q, _ in N.at[n] if q != k and E[q]['kind'] == 'road' and len(N.at[n]) > 2 and E[q]['lev'] == 0]; g = g.difference(U([E[q]['band'].buffer(2.6) for q in md])) if md else g; med = False      # (where two roads part, the rail begins behind the painted nose, not at its tip)
            for h in lines(shapely.line_merge(g) if g.geom_type == 'MultiLineString' else g):
                if h.length < 8: continue
                if sg < 0 and e['one'] and not e['link']: med = any(q != k and E[q]['one'] and E[q]['r'] == e['r'] and E[q]['lev'] == 0 for q in N.T.query(h.interpolate(.5, normalized=True), 'dwithin', 24))
                for h in (q for w in lines(h.intersection(Bx)) for q in clear(w, lambda P: height(P, gr), .8)):
                    X = dens(h.coords, 8); y = height(off(X, -sg * .6), gr) if len(X) > 1 else 0; Y = lambda D, a: np.c_[D[:, 0], y + a, D[:, 1]]
                    if med:
                        prof = [(.3, -.3), (.3, .08), (.13, .3), (.09, .85), (-.09, .85), (-.13, .3), (-.3, .08), (-.3, -.3)]
                        for (a, u), (b, w) in zip(prof, prof[1:]): M.strip('conc', Y(off(X, b), w), Y(off(X, a), u))
                        props.append(('wall', X, y, .85))
                    else:
                        for dd, fl in ((0, sg > 0), (.04, sg < 0)):
                            for a, b, u, w in ((0, .05, .42, .52), (.05, 0, .52, .62), (0, .05, .62, .72)): M.strip('steel', Y(off(X, -sg * (a + dd * 0)), u), Y(off(X, -sg * (b + dd * 0)), w), flip=fl)
                        L = h.length
                        for s in np.arange(1, L, 4): p = np.array(h.interpolate(s).coords[0]); yy = np.interp(s, shapely.line_locate_point(h, shapely.points(X)), y); M.add('steel', [(p[0] - .06, yy - .5, p[1]), (p[0] + .06, yy - .5, p[1]), (p[0] + .06, yy + .7, p[1]), (p[0] - .06, yy + .7, p[1])], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)])
                        props.append(('wall', X, y, .75))
    o = dict(mesh=M.out(), terr=terr, props=props, A=clip(A), W=clip(W), lots=clip(lots)); pickle.dump(o, open(os.path.join(ap.RAW, 'cells', f'{I}_{J}.pkl'), 'wb')); return ij, sum(len(f) for _, f, _ in o['mesh'].values())
def terrain(I, J, ks, A, W, lots):                                            # the ground's grid, 51 x 51, shaped to the roads; NaN nowhere. A road's own ground lies .3 under it
    E = N.E; x = I * CELL + np.arange(51) * 10.; z = J * CELL + np.arange(51) * 10.; Gx, Gz = np.meshgrid(x, z); X = np.c_[Gx.ravel(), Gz.ravel()]; h0 = dtm(X); h = h0.copy(); P = shapely.points(X)
    L = [k for k in ks if E[k]['lev'] == 0]
    if L:
        l = np.array([E[k]['line'] for k in L]); i, j = shapely.STRtree(l).query(P, 'dwithin', 62); H = np.array([E[k]['ht'] for k in L])[j]; d = shapely.distance(P[i], l[j]) - H; s = shapely.line_locate_point(l[j], P[i]); v = np.zeros(len(i))
        for q in np.unique(j): m = j == q; e = E[L[q]]; v[m] = np.interp(s[m], e['S'], e['y'])
        v -= np.where(np.array([E[k]['kind'] == 'dirt' for k in L])[j], .3, .36); lo = np.full(len(X), -1e9); hi = np.full(len(X), 1e9); near = np.full(len(X), 1e9); sl = np.maximum(d - 8, 0) / 2
        np.maximum.at(lo, i, v - sl); np.minimum.at(hi, i, v + sl); m = d < 8; np.minimum.at(near, i[m], v[m]); h = np.clip(h0, lo, np.maximum(hi, lo)); h = np.where(near < 1e8, near, h); bad = lo > hi; h = np.where(bad & (near > 1e8), hi, h)
    return h.reshape(51, 51).astype(np.float32)
def tsample(t, bx, X):                                                      # (the ground's height as it is drawn: each square in two triangles, cut from its north-east corner to its south-west)
    u = np.clip((X[:, 0] - bx[0]) / 10, 0, 49.9999); v = np.clip((X[:, 1] - bx[1]) / 10, 0, 49.9999); i, j = u.astype(int), v.astype(int); f, g = u - i, v - j; a, b, c, d = t[j, i], t[j, i + 1], t[j + 1, i], t[j + 1, i + 1]
    return np.where(f + g <= 1, a + (b - a) * f + (c - a) * g, d + (c - d) * (1 - f) + (b - d) * (1 - g))
def cells(): R = ap.region()[1]; a, b, c, d = R.bounds; return [(i, j) for i in range(int(a // CELL), int(c // CELL) + 1) for j in range(int(b // CELL), int(d // CELL) + 1) if R.intersection(box(i * CELL, j * CELL, i * CELL + CELL, j * CELL + CELL)).area > 400]
def safe(ij):
    try: t = time.time(); r = cell(ij); return r + (time.time() - t,)
    except Exception as e: import traceback; return ij, traceback.format_exc()[-900:], 0
if __name__ == '__main__':
    N = Net(); os.makedirs(os.path.join(ap.RAW, 'cells'), exist_ok=True); C_ = [tuple(map(int, a.split('_'))) for a in sys.argv[1:]] or cells(); t0 = time.time(); bad = 0; tr = 0
    with Pool(4) as P:
        for n, (ij, r, t) in enumerate(P.imap_unordered(safe, C_)):
            if isinstance(r, str): bad += 1; print(ij, r) if bad < 4 else 0
            else: tr += r
            if n % 50 == 0: print(n, len(C_), round(time.time() - t0), 's', flush=True)
    print('squares', len(C_), 'failed', bad, 'triangles', tr, round(time.time() - t0), 's')

"""The checker of the airport's roads, as roads_check.py is the city's: 0 errors before a commit.   python check.py [-v]
Each rule: what it measures, its limit, where the limit is from. It reads what the game is given (net, props, houses), not the drawing of it."""
import collections as C, gzip, heapq, json, math, os, pickle, sys
import numpy as np, shapely, scipy.ndimage as nd
from shapely.geometry import LineString, Point
import ap, pack, surf
GOALS = {'terminal 3, departures': (9060, 8545, 3), 'terminal 3, arrivals': (9060, 8560, 0), 'terminal 1': (11440, 9200, 0), 'airport city': (13050, 9900, 0), 'yehud': (10650, 5850, 0), 'or yehuda': (7250, 5750, 0), 'lod': (11150, 11500, 0), 'shoham road': (14700, 10300, 0), 'car park Pardes': (9105, 8738, 0)}
MAPGAP = [(1464, 3306), (2103, 2592)]                                          # (two dead ends that face each other in the map itself: no way through there)
def along(e, st=3.):                                                       # (points along a road's middle, and its height there)
    s = np.arange(st / 2, e['line'].length, st); return shapely.get_coordinates(shapely.line_interpolate_point(e['line'], s)).reshape(-1, 2), np.interp(s, e['S'], e['y'])
def main(v=False):
    N = surf.N = surf.Net(); E = N.E; R = N.R; ERR = C.defaultdict(list); err = lambda k, x, z, m: ERR[k].append((round(float(x)), round(float(z)), m)); road = [k for k, e in enumerate(E) if e['kind'] == 'road']; RS = set(road)
    # 1. one drives from the city to every goal and back (by the lanes' directions)
    out, inn = C.defaultdict(list), C.defaultdict(list)
    for k in road:
        e = E[k]; L = e['line'].length
        if e['lf']: out[e['i']].append((e['j'], L, k)); inn[e['j']].append((e['i'], L, k))
        if e['lb']: out[e['j']].append((e['i'], L, k)); inn[e['i']].append((e['j'], L, k))
    city = [n for n in N.at if str(n).startswith('city') and any(k in RS for k, _ in N.at[n])]
    def reach(G):
        D = {n: 0. for n in city}; H = [(0., i, n) for i, n in enumerate(city)]; heapq.heapify(H); c = len(H); B = {}
        while H:
            d, _, n = heapq.heappop(H)
            if d > D.get(n, 1e18): continue
            for m, L, k in G[n]:
                if d + L < D.get(m, 1e18): D[m] = d + L; B[m] = (n, k); c += 1; heapq.heappush(H, (d + L, c, m))
        return D, B
    (DO, BO), (DI, BI) = reach(out), reach(inn); print('joins with the city', len(city), 'nodes', len(N.at), 'reached', len(DO), 'and back', len(DI)); paths = {}
    for g, (x, z, lay) in GOALS.items():
        c = sorted((k for k in road if (E[k]['lay'] >= lay if lay else E[k]['lay'] <= 2)), key=lambda k: E[k]['line'].distance(Point(x, z)))[:6]; ok = [n for k in c for n in (E[k]['i'], E[k]['j']) if n in DO and n in DI]
        if not ok: err('no way there and back', x, z, g); continue
        n = min(ok, key=DO.get); paths[g] = []
        for B, rev in ((BO, 0), (BI, 1)):
            p = []; m = n
            while m in B: m, k = B[m]; p.append(k)
            paths[g].append(p if rev else p[::-1])
        v and print('  %-24s %5.1f km there, %5.1f back' % (g, DO[n] / 1000, DI[n] / 1000))
    lost = sum(E[k]['line'].length for k in road if E[k]['c'] not in ('service', 'track') and not (E[k]['i'] in DO or E[k]['j'] in DO)); tot = sum(E[k]['line'].length for k in road if E[k]['c'] not in ('service', 'track')); print('public roads %.0f km, not reached from the city %.1f km' % (tot / 1000, lost / 1000))
    # 2. heights: the same at a node for all its roads (0.12 m), no step along a road, no steeper than its kind may be
    lim = lambda e: .07 if e['c'] in ('motorway', 'trunk') and not e['link'] else .105 if e['big'] or e['link'] else .16
    for n, W in N.at.items():
        Y = [(float(E[k]['y'][0 if w == 0 else -1]), k) for k, w in W if k in RS]
        if len(Y) > 1 and max(Y)[0] - min(Y)[0] > .12: p = E[Y[0][1]]['P'][0 if E[Y[0][1]]['i'] == n else -1]; err('a step at a node', *p, '%.2f m' % (max(Y)[0] - min(Y)[0]))
        if str(n).startswith('city'):
            for y, k in Y:
                if abs(y) > .25: p = E[k]['P'][0 if E[k]['i'] == n else -1]; err('a step at the join with the city', *p, '%.2f m' % y)
    for k in road:
        e = E[k]; ds = np.diff(e['S']); s = np.abs(np.diff(e['y'])) / np.maximum(ds, .5); i = int(s.argmax()) if len(s) else 0
        if len(s) and s[i] > lim(e): err('too steep', *e['P'][min(i, len(e['P']) - 1)], '%s %.0f%%' % (e['type'], s[i] * 100))
    NB = lambda e: {n for q in (e['i'], e['j']) for k, _ in N.at[q] for n in (E[k]['i'], E[k]['j'])}      # (two that part or meet there touch on one height)
    # 3. room under every bridge and in every tunnel: 4.6 m from road to road (rail 5.2)
    LT = shapely.STRtree([E[k]['line'] for k in range(len(E)) if E[k]['kind'] in ('road', 'rail')]); ix = [k for k in range(len(E)) if E[k]['kind'] in ('road', 'rail')]
    for a, b in LT.query(LT.geometries, 'crosses').T:
        if a >= b: continue
        e, f = E[ix[a]], E[ix[b]]
        for p in [q for q in getattr(e['line'].intersection(f['line']), 'geoms', [e['line'].intersection(f['line'])]) if q.geom_type == 'Point']:
            ye, yf = (float(np.interp(q['line'].project(p), q['S'], q['y'])) for q in (e, f)); d = abs(ye - yf); hi, lo = (e, f) if ye > yf else (f, e)
            if min(p.distance(Point(c)) for q in (e, f) for c in (q['P'][0], q['P'][-1])) < 1 or d < .35 and NB(e) & NB(f) or d < .35 and (e['lay'] == f['lay'] == 0) and ('rail' in (e['kind'], f['kind']) or 'service' in (e['c'], f['c'])): continue      # (a level crossing; a yard's lanes that the map lets cross)
            if d < (4.6 if hi['kind'] == lo['kind'] == 'road' and not (e['c'] == 'service' or f['c'] == 'service') else 2.4 if lo['kind'] == 'road' and (e['c'] == 'service' or f['c'] == 'service') else 4.6): err('no room under a bridge', p.x, p.y, '%s over %s %.1f m' % (hi['type'], lo['type'], d))
    # 3b. and where one runs along over the other, there is the same room all the way
    import net; EE = [e for e in E if e['kind'] in ('road', 'rail')]; last = None
    for a, b, p in net.stacked([dict(e, type=e['c'], lay=e['lay']) for e in EE], [e['line'] for e in EE]):
        e, f = EE[a], EE[b]; d = float(np.interp(e['line'].project(p), e['S'], e['y']) - np.interp(f['line'].project(p), f['S'], f['y']))
        if d < 4.4 and (a, b) != last: err('two decks run into one another', p.x, p.y, '%s %s over %s, %.1f m' % (e['c'], e['name'] if 'name' in e else '', f['c'], d)); last = (a, b)
    # 4. nothing stands on a road: houses, lamps, trees, signs, hoardings, guard posts
    KB = [k for k in road if not (E[k]['tn'])]; BT = shapely.STRtree([E[k]['line'].buffer(max(1., E[k]['hw'] - .35), cap_style='flat') for k in KB])
    for b in pack.houses():
        if b['gh'] == 2 or b['ro']: continue
        for c in BT.query(b['g'], 'intersects'):
            e = E[KB[c]]
            if e['lev'] or e['br'] or e['c'] in ('service', 'track'): continue
            if BT.geometries[c].intersection(b['g']).area > 3: err('a house on a road', *BT.geometries[c].intersection(b['g']).centroid.coords[0], '%s %.0f m2 %s' % (e['type'], BT.geometries[c].intersection(b['g']).area, b['id'])); break
    for d in ap.raw('props').values():
        for k in ('lamp', 'tree', 'scrub', 'pole', 'pylon', 'sign', 'extra', 'sig', 'stop', 'bench', 'lift', 'booth'):
            for q in d.get(k, []):
                if k == 'extra' and q[2] == 'canopy': continue                 # (its own service road runs under it)
                for c in BT.query(Point(q[0], q[1]), 'intersects'):
                    e = E[KB[c]]
                    if k == 'lamp' and abs(q[2] - float(np.interp(e['line'].project(Point(q[0], q[1])), e['S'], e['y']))) > 3.5: continue      # (it stands on the bridge above)
                    if e['lev'] or e['br'] or k == 'pylon' and e['c'] in ('service', 'track'): continue
                    err('on the road: ' + k, q[0], q[1], e['type']); break
    import props
    for d in ap.raw('props').values():
        for k in ('lamp', 'tree', 'pole', 'stop'):
            for q in d.get(k, []):
                if props.through(E, q, k, lambda p: surf.dtm(np.array([p]))) is not None: err('comes up through a bridge: ' + k, q[0], q[1], '')
    # 5. lanes: as the map says where it says; a one-way road has no lane back
    for k in road:
        e = E[k]; n = e['t'].get('lanes')
        if e['one'] and e['lb']: err('a lane against a one-way road', *e['P'][0], e['type'])
        if not e['lf'] and not e['lb']: err('a road with no lane', *e['P'][0], e['type'])
        if n and n.isdigit() and e['big'] and e['one'] and abs(int(n) - e['lf']) > 0: err('lanes unlike the map', *e['P'][0], '%s: %s, the map %s' % (e['type'], e['lf'], n))
    # 6. ends that touch no road though another road's end is within 6 m (a gap in the map or in the join)
    EN = [(n, E[W[0][0]]['P'][0 if W[0][1] == 0 else -1]) for n, W in ((n, [w for w in W if w[0] in RS]) for n, W in N.at.items()) if len(W) == 1]; T = shapely.STRtree([Point(p) for _, p in EN]) if EN else None
    for a, b in (T.query(T.geometries, 'dwithin', 6).T if T else []):
        if min(math.dist(EN[a][1], q) for q in MAPGAP) < 6: continue
        if a < b and E[[w for w in N.at[EN[a][0]] if w[0] in RS][0][0]]['lev'] == E[[w for w in N.at[EN[b][0]] if w[0] in RS][0][0]]['lev']: err('a gap between two ends', *EN[a][1], '%.1f m' % math.dist(EN[a][1], EN[b][1]))
    # 7. the asphalt as it was laid (surf.py's squares): no steep face in a lane
    KA = [k for k in road if E[k]['lev'] == 0]; LA = shapely.STRtree([E[k]['line'].buffer(E[k]['hw'] - .4, cap_style='flat') for k in KA]); CD = os.path.join(ap.RAW, 'cells')
    for f in sorted(os.listdir(CD)) if os.path.exists(CD) else []:
        m = pickle.load(open(os.path.join(CD, f), 'rb'))['mesh'].get('asph')
        if not m: continue
        T_ = m[0][m[1]]; n = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); ar = np.hypot(n[:, 0], n[:, 2]) / np.maximum(np.abs(n[:, 1]), 1e-6); q = np.nonzero((ar > .3) & (np.abs(n[:, 1]) > .6) & (np.ptp(T_[:, :, 1], axis=1) > .35) & (np.abs(n[:, 1]) / np.max(np.hypot(*(T_ - T_[:, [1, 2, 0]])[:, :, [0, 2]].transpose(2, 0, 1)), axis=1) > .4))[0]      # (a sliver narrower than .4 m has no slope to speak of)
        for t in q:
            c = T_[t].mean(0)
            if LA.query(Point(c[0], c[2]), 'intersects').size: err('a steep face in the asphalt', c[0], c[2], '%.0f%%, %.1f m' % (ar[t] * 100, np.ptp(T_[t][:, 1])))
    # 8. there is asphalt under the middle of every road, at the road's own height
    tri_ = {}
    for f in sorted(os.listdir(CD)) if os.path.exists(CD) else []:
        m = pickle.load(open(os.path.join(CD, f), 'rb'))['mesh'].get('asph'); tri_[tuple(map(int, f[:-4].split('_')))] = m and m[0][m[1]]
    PX = [(k, q, y) for k in road for q, y in zip(*along(E[k]))]; PX = [p for p, ok in zip(PX, shapely.contains_xy(R.buffer(-3), np.array([q for _, q, _ in PX]))) if ok]; XY = np.array([q for _, q, _ in PX]); YY = np.array([y for _, _, y in PX]); cl = np.floor(XY / 500).astype(int)
    for c_ in np.unique(cl, axis=0):
        w = np.nonzero((cl == c_).all(1))[0]; t = tri_.get(tuple(int(v) for v in c_)); best = np.full(len(w), 99.)
        if t is None: continue
        T_ = shapely.STRtree(shapely.polygons(t[:, :, [0, 2]])); i, j = T_.query(shapely.points(XY[w]), 'dwithin', .02); a, b, d = t[j, 0], t[j, 1], t[j, 2]; p = XY[w][i]
        D = (b[:, 2] - d[:, 2]) * (a[:, 0] - d[:, 0]) + (d[:, 0] - b[:, 0]) * (a[:, 2] - d[:, 2]); D = np.where(np.abs(D) < 1e-9, 1e-9, D); u = np.clip(((b[:, 2] - d[:, 2]) * (p[:, 0] - d[:, 0]) + (d[:, 0] - b[:, 0]) * (p[:, 1] - d[:, 2])) / D, 0, 1); vv = np.clip(((d[:, 2] - a[:, 2]) * (p[:, 0] - d[:, 0]) + (a[:, 0] - d[:, 0]) * (p[:, 1] - d[:, 2])) / D, 0, 1)
        np.minimum.at(best, i, np.abs(u * a[:, 1] + vv * b[:, 1] + (1 - u - vv) * d[:, 1] - YY[w][i]))
        for q in np.nonzero(best > .5)[0]: k = PX[w[q]][0]; err('no asphalt under a road', *XY[w[q]], 'edge %d %s, %s' % (k, E[k]['c'], 'none' if best[q] > 90 else '%.1f m off' % best[q]))
    # 9. no rail, wall or pier across a lane, at a car's height
    LN = shapely.STRtree([E[k]['line'].buffer(E[k]['hw'] - .15, cap_style='flat') for k in road])
    for f in sorted(os.listdir(CD)) if os.path.exists(CD) else []:
        for p in pickle.load(open(os.path.join(CD, f), 'rb'))['props']:
            if p[0] == 'wall' and len(p[1]) > 7:                          # (a rail that turns to and fro each metre is a cut edge, not a road's)
                q_ = np.diff(np.asarray(p[1], float)[:, :2], axis=0); q_ = q_[np.hypot(*q_.T) > .25]; t_ = np.arctan2(q_[:-1, 0] * q_[1:, 1] - q_[:-1, 1] * q_[1:, 0], (q_[:-1] * q_[1:]).sum(1)); w_ = [i for i in range(len(t_) - 5) if sum(np.abs(t_[i:i + 6]) > .5) >= 4]
                if len(w_) > 5: err('a rail cut in teeth', *np.asarray(p[1], float)[w_[0], :2], '%d' % len(w_))
            if p[0] == 'wall': X, y, top = np.asarray(p[1], float)[:, :2], np.broadcast_to(p[2], len(p[1])), p[3]
            elif p[0] == 'pier': X, y, top = np.asarray(p[1], float)[:, :2], np.full(len(p[1]), float(p[2])), float(p[3]) - float(p[2])
            else: continue
            if len(X) < 2: continue
            g = LineString(X); S_ = np.r_[0, np.cumsum(np.hypot(*np.diff(X, axis=0).T))]
            for q in LN.query(g, 'intersects'):
                k = road[q]; h = g.intersection(LN.geometries[q])
                if h.length < .4: continue
                m = h.interpolate(.5, normalized=True) if h.geom_type == 'LineString' else h.centroid; yr = np.interp(E[k]['line'].project(m), E[k]['S'], E[k]['y']); yw = np.interp(g.project(m), S_, y)
                if yw + top > yr + .3 and yw < yr + 1.5: err('a wall across a lane', m.x, m.y, '%s, edge %d %s, %.1f m of it, %.1f to %.1f m over the road' % (p[0], k, E[k]['c'], h.length, yw - yr, yw + top - yr))
    # the way there and back as it is driven (the right lane's middle, a speed for each bend): for the drive in the game itself, tools/test/ap_drive.js
    J = {}
    for g, (there, back) in paths.items():
        for nm, p in ((g, there), (g + ', back', back)):
            Q = []; at_ = None
            for i, k in enumerate(p):
                e = E[k]; f = E[p[i + 1]] if i + 1 < len(p) else None; fw = (e['j'] in (f['i'], f['j']) if f else at_ == e['i']) if e['lf'] else False
                if f and e['i'] in (f['i'], f['j']) and e['j'] in (f['i'], f['j']): fw = bool(e['lf'])
                if at_ is not None and e['i'] != e['j']: fw = at_ == e['i']       # (it goes on from where the last piece ended; so too for the last of all)
                at_ = e['j'] if fw else e['i']
                P = np.asarray(e['P'] if fw else e['P'][::-1]); D = np.gradient(P, axis=0); D /= np.hypot(*D.T)[:, None] + 1e-9; o = ((e['lf'] + e['lb']) - 1) * e['lw'] / 2; Q += [(*(a + np.array([-d[1], d[0]]) * o), min(e['v'], 110)) for a, d in zip(P, D)]
            Q = np.array(Q); l = np.r_[0, np.cumsum(np.hypot(*np.diff(Q[:, :2], axis=0).T))]; u = np.arange(0, l[-1], 2.); X = np.c_[np.interp(u, l, Q[:, 0]), np.interp(u, l, Q[:, 1])]; V = np.interp(u, l, Q[:, 2]) / 3.6; w = 2.2; X = np.c_[nd.gaussian_filter1d(X[:, 0], w, mode='nearest'), nd.gaussian_filter1d(X[:, 1], w, mode='nearest')]
            d1 = np.gradient(X, axis=0); d2 = np.gradient(d1, axis=0); c = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]) / (np.hypot(*d1.T) ** 3 + 1e-9); V = np.minimum(V, np.sqrt(2.6 / np.maximum(nd.maximum_filter1d(c, 9), 1e-4))); V = np.maximum(V, 4)
            for i in range(len(V) - 2, -1, -1): V[i] = min(V[i], math.sqrt(V[i + 1] ** 2 + 2 * 2.2 * 2))      # (it brakes at 2.2 m/s2)
            J[nm] = [v for a, b in zip(X[::3], V[::3]) for v in (round(float(a[0]), 1), round(float(a[1]), 1), round(float(b), 1))]
    gzip.GzipFile(os.path.join(ap.HERE, 'paths.json.gz'), 'wb', mtime=0).write(json.dumps(J, separators=(',', ':')).encode())
    n = 0
    for k, L in sorted(ERR.items(), key=lambda q: -len(q[1])):
        n += len(L); print('%5d  %s' % (len(L), k)); v and [print('        ', *q) for q in L[:40]]
    print('errors', n); pickle.dump(dict(paths=paths, err=dict(ERR)), open(os.path.join(ap.RAW, 'check.pkl'), 'wb')); return n
if __name__ == '__main__': sys.exit(1 if main('-v' in sys.argv) else 0)

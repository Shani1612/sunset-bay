"""Step 1 of the road system (ROADS_RULES.md): the map's lines made into smooth roads with one steady profile.
In: roads_src.json.gz (the streets as the map and the survey have them; never drawn as they are). Out: align() -> the same network with
  p    the line, smooth (the least radius of its class), in decimetres with a fraction; the nodes moved onto it
  lw.. the lanes' widths inside the class's range; short pieces with a stray number of lanes put right
Several streets that run on into one another are smoothed as one line, the bigger ones first; a roundabout is a true circle."""
import collections, gzip, json, math, os, sys
import numpy as np
from scipy.linalg import solveh_banded
from scipy.ndimage import maximum_filter1d
from scipy.interpolate import CubicSpline
from shapely.geometry import LineString, Point
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapely, road_rules as RR, osm_ref, survey
from shapely.ops import substring
D = os.path.dirname(os.path.abspath(__file__)); dist = math.dist
RANK = dict(motorway=0, arterial=1, link=2, collector=3, local=4, service=5)
TIPS = []; STIFF = []                                         # (bends that could not reach the least radius)
def smooth(P0, fix, rmin, rcorner, rhair, lim, lam0, spread=True, ref=None):
    """The curve nearest to P0 (its points about 1.5 m apart) with no radius under the least; fix: {i: weight}; lim: how far it may go."""
    P0 = np.asarray(P0, float); n = len(P0); ref = P0 if ref is None else np.asarray(ref, float)
    if n < 4: return P0, None
    h = np.hypot(*np.diff(P0, axis=0).T); h = np.maximum(h, .2); w = np.ones(n) * 1.0
    for i, v in fix.items(): w[i] = v
    H = float(np.median(h)); a, b = h[:-1], h[1:]; c0, c1, c2 = 2 / (a * (a + b)) * H * H, -2 / (a * b) * H * H, 2 / (b * (a + b)) * H * H
    lam = np.ones(n - 2) * (lam0 / H) ** 4
    def solve(lam):
        A = np.zeros((3, n)); A[2] = w
        for r, u, v in ((0, c0, c0), (1, c1, c1), (2, c2, c2)): np.add.at(A[2], np.arange(n - 2) + r, lam * u * v)
        np.add.at(A[1], np.arange(n - 2) + 1, lam * c0 * c1); np.add.at(A[1], np.arange(n - 2) + 2, lam * c1 * c2); np.add.at(A[0], np.arange(n - 2) + 2, lam * c0 * c2)
        return solveh_banded(A, P0 * w[:, None])
    Q = solve(lam); pin = np.zeros(n, bool); pin[[0, -1]] = True
    for i, v in fix.items(): pin[i] = v > 1e4 or pin[i]
    win = max(3, int(24 / H)) | 1; free = ~pin; fac = np.ones(n - 2); w8 = max(3, int(12 / H)) | 1; lim = np.broadcast_to(np.asarray(lim, float), (n,))
    def held_(Q): e = Q - ref; r = np.hypot(*e.T); o = (r > lim) & ~pin; Q[o] = ref[o] + e[o] * (lim[o] / r[o])[:, None]; return r
    for _ in range(18):                            # (as smooth as the limit lets it be, place by place)
        e_ = np.hypot(*(Q - ref).T); o_ = (e_ > lim) & ~pin
        if not o_.any(): break
        lam = np.where(maximum_filter1d(o_.astype(float), w8)[1:-1] > 0, lam * .4, lam); Q = solve(lam)
    held_(Q)
    # (then only where it still bends too sharply: each such point moved to where its bend is just the least radius, until none is left)
    for it in range(2000):
        d = np.diff(Q, axis=0); t = np.arctan2(d[:-1, 0] * d[1:, 1] - d[:-1, 1] * d[1:, 0], (d[:-1] * d[1:]).sum(1)); l = np.hypot(*d.T); s = (l[:-1] + l[1:]) / 2; k = np.abs(t) / np.maximum(s, .05)
        if it % 50 == 0: tot = np.abs(np.convolve(t, np.ones(win), 'same')) if len(t) > win else np.full(len(t), abs(t.sum())); tot = maximum_filter1d(tot, win); R = np.where(tot > math.radians(RR.HAIR + 5), rhair, np.where(tot > math.radians(RR.BEND + 6), rcorner, rmin))
        if spread and it % 20 == 19 and l.min() < .75 * np.median(l):      # (the points spread evenly again between those that stay: they gather in a bend)
            I = np.flatnonzero(pin); o = Q.copy(); c = np.concatenate([[0], np.cumsum(l)])
            for a_, b_ in zip(I, I[1:]):
                if b_ - a_ > 1: g = np.linspace(c[a_], c[b_], b_ - a_ + 1); Q[a_:b_ + 1] = np.stack([np.interp(g, c[a_:b_ + 1], o[a_:b_ + 1, j]) for j in (0, 1)], 1)
            continue
        if it % 50 == 0:                           # (no wider than a bend can be there within the limit)
            w9 = max(3, int(13 / H)) | 1; a_ = maximum_filter1d(np.abs(np.convolve(t, np.ones(w9), 'same')) if len(t) > w9 else np.full(len(t), abs(t.sum())), w9)
            fac = np.minimum(fac, .85 * lim[1:-1] / np.maximum(1 / np.cos(np.clip(a_, 0, 2.6) / 2) - 1, 1e-6) / R)
        over = k * R * fac > 1.02
        if not over.any(): break
        m = (Q[:-2] * l[1:, None] + Q[2:] * l[:-1, None]) / np.maximum(l[:-1] + l[1:], 1e-6)[:, None] - Q[1:-1]; mv = np.zeros_like(Q); g = np.where(over, .8 * (1 - 1 / np.maximum(k * R * fac, 1.0001)), 0)[:, None] * m
        f = free[1:-1][:, None]; mv[1:-1] += g * f; mv[:-2] -= g * ~f / 2; mv[2:] -= g * ~f / 2; mv[pin] = 0; Q = Q + mv
        r_ = held_(Q)
        if it % 60 == 59:                          # (at the limit and still too sharp: as wide a bend there as the limit leaves, no wider)
            hit = maximum_filter1d((r_ > lim * .97)[1:-1].astype(float), w8) * over
            if hit.any(): fac = np.where(maximum_filter1d(hit, w8) > 0, np.maximum(fac * .86, 1.6 / R), fac)
    return Q, (float((k * R).max()), *np.round(Q[int((k * R).argmax()) + 1], 0)) if it > 1990 else None
def fine(Q, cut):                                  # (more points in the sharp bends, on one smooth curve through those there are)
    A = np.asarray(Q, float); n = len(A)
    if n < 4: return [[tuple(q) for q in Q[a:b + 1]] for a, b in zip(cut, cut[1:])]
    d = np.diff(A, axis=0); l = np.maximum(np.hypot(*d.T), 1e-4); u = np.concatenate([[0], np.cumsum(l)]); f = CubicSpline(u, A); t = np.zeros(n); t[1:-1] = np.degrees(np.abs(np.arctan2(d[:-1, 0] * d[1:, 1] - d[:-1, 1] * d[1:, 0], (d[:-1] * d[1:]).sum(1)))); o = []
    for a, b in zip(cut, cut[1:]):
        R = [tuple(A[a])]
        for i in range(a, b):
            m = int(min(12, math.ceil(max(t[i], t[i + 1]) / 3)))
            if m > 1 and l[i] > .05: R += [tuple(q) for q in f(np.linspace(u[i], u[i + 1], m + 1)[1:-1])]
            R.append(tuple(A[i + 1]))
        o.append(R)
    return o
def resample(P, h=.5):
    o = [P[0]]
    for a, b in zip(P, P[1:]):
        n = max(1, round(dist(a, b) / h)); o += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return o
def thin(P, tol=.006):                             # (points only where the line bends: at most 6 mm off, no two pieces more than 4 degrees apart)
    keep = [0]; i = 0; n = len(P); A = np.asarray(P)
    while i < n - 1:
        j = i + 1
        while j + 1 < n and dist(P[i], P[j + 1]) < 60:
            a, b = A[i], A[j + 1]; d = b - a; l = math.hypot(*d) or 1; q = A[i + 1:j + 1] - a
            if np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]).max() / l > tol * (4 if l > 6 else 1): break
            j += 1
        keep.append(j); i = j
    return [P[k] for k in keep]
def grade(e, N):                                   # (a low road's heights every 3 m, each change of slope an even curve of at least the class's radius)
    Y = e['yp']; L = sum(dist(a, b) for a, b in zip(e['P'], e['P'][1:])); n = max(3, round(L / 3)); h = L / n; f = L / (Y[-1][0] or L)
    y = np.interp(np.arange(n + 1) * h / f, [p[0] for p in Y], [p[1] for p in Y]); y[0], y[-1] = N[e['a']].get('y') or 0, N[e['b']].get('y') or 0; lim = h * h / RR.VR[e['c']] / 1.15
    for _ in range(6000):
        d = (y[:-2] + y[2:]) / 2 - y[1:-1]; o = np.abs(d) * 2 > lim
        if not o.any(): break
        m = np.where(o, d - np.sign(d) * lim / 2 * .98, 0) * .7; y[1:-1] += m; y[1:-2] -= m[1:] / 2; y[2:-1] -= m[:-1] / 2
    return [[round(k * h, 1), round(float(v), 2 if n < 4 else 3)] for k, v in enumerate(y)]
def rings(E):
    out = collections.defaultdict(list); L = lambda i: sum(dist(a, b) for a, b in zip(E[i]['P'], E[i]['P'][1:])); res = []; seen = set()
    for i, e in enumerate(E):
        if e.get('oneway') and not e.get('lo') and e['a'] != e['b']: f = e['lf'] > 0; out[e['a'] if f else e['b']].append((e['b'] if f else e['a'], i))
    def go(s, n, path, l):
        if l > 210 or len(path) > 10: return
        for m, i in out[n]:
            if i in path: continue
            if m == s:
                k = frozenset(path + [i])
                if k in seen: continue
                seen.add(k); pts = [p for j in path + [i] for p in (E[j]['P'] if E[j]['lf'] > 0 else E[j]['P'][::-1])[:-1]]; per = l + L(i); A = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2
                if per > 20 and A / (per * per / 12.57) > .93: res.append((path + [i], pts))
            else: go(s, m, path + [i], l + L(i))
    for s in list(out): go(s, s, [], 0)
    return res
LIM = .9                                                     # (how far a road may go from OpenStreetMap's line, m; the rule is 1)
def align(verbose=False):
    J = json.loads(gzip.open(D + '/roads_src.json.gz').read()); E, N = J['edges'], J['nodes']; XY = [(n['x'] / 10, n['z'] / 10) for n in N]
    st_, note_ = osm_ref.apply(J); survey.lines(J); XY = [(n['x'] / 10, n['z'] / 10) for n in N]; XY0 = list(XY)      # (every road on OSM's own line, its lanes by OSM's tags)
    if verbose: print('OSM', st_); print([x for x in note_ if x[1] != 'lanes' and x[1] != 'oneway'])
    # ---- a street down to an underpass is a street like any other as long as it is level: cut in two where it starts to go down (ROADS_RULES.md, 5a)
    for i in range(len(E)):
        e = E[i]; Y = e.get('yp')
        if not Y or e['type'].startswith('motorway') or e.get('tunnel'): continue
        for end in ('a', 'b'):
            V = Y if end == 'a' else [[Y[-1][0] - s, y] for s, y in Y[::-1]]; j = next((k for k, v in enumerate(V) if abs(v[1]) > .012), 0); lv = V[max(0, j - 1)][0] - 2
            if j < 2 or lv < 25: continue
            q = shapely.LineString([XY[e['a']]] + [(x / 10, z / 10) for x, z in e['p'][1:-1]] + [XY[e['b']]]); lv *= q.length / Y[-1][0]; cut = lv if end == 'a' else q.length - lv; n, k = len(N), len(E); old = e[end]
            c = q.interpolate(cut); N.append(dict({v: w for v, w in N[old].items() if v == 'az'}, x=round(c.x * 10, 2), z=round(c.y * 10, 2), e=[i, k])); XY.append((c.x, c.y)); XY0 = list(XY)
            t10 = lambda g: [[round(x * 10, 2), round(z * 10, 2)] for x, z in g.coords]; e.pop('pk', None); new = {v: w for v, w in e.items() if v != 'yp'}
            up, dn = (substring(q, 0, cut), substring(q, cut, q.length)) if end == 'a' else (substring(q, cut, q.length), substring(q, 0, cut)); new['p'] = t10(up); e['p'] = t10(dn); new[end] = old; new['b' if end == 'a' else 'a'] = n; e[end] = n; new['w'] = e['w']
            f = Y[-1][0] / q.length; e['yp'] = [[0, 0]] + [[round(s - cut * f, 1), y] for s, y in Y if s > cut * f + .5] if end == 'a' else [[s, y] for s, y in Y if s < cut * f - .5] + [[round(cut * f, 1), 0]]; E.append(new)
            N[old]['e'] = [k if v == i else v for v in N[old]['e']]
            for c in J.get('crossings', []) + J.get('signs', []):
                if c['e'] == i and (c['s'] < cut if end == 'a' else c['s'] > cut): c['e'] = k; c['s'] -= 0 if end == 'a' else cut
                elif c['e'] == i and end == 'a': c['s'] -= cut
            for r in J.get('restr', []):
                if r['v'] == old:
                    for v in ('f', 't'):
                        if r[v] == i: r[v] = k
            if verbose: print('level part of', i, e.get('name'), round(lv, 1), 'm: road', k, 'node', n)
            break
    # ---- a turning lane that opens before the junction (ROADS_RULES.md 5c): the street is cut in two where it opens, so that it has its lanes only from there on
    npk = 0
    for i in range(len(E)):
        e = E[i]; pk = e.pop('pk', None)
        if not pk or e.get('yp') or e['type'].startswith('motorway') or e.get('tunnel') or i in survey.EDGES: continue
        end = 'b' if pk[0] else 'a'; q = shapely.LineString([XY[e['a']]] + [(x / 10, z / 10) for x, z in e['p'][1:-1]] + [XY[e['b']]])
        if q.length < RR.POCKET + 40: continue
        cut = q.length - RR.POCKET if end == 'b' else RR.POCKET; n, k = len(N), len(E); old = e[end]; c = q.interpolate(cut); t10 = lambda g: [[round(x * 10, 2), round(z * 10, 2)] for x, z in g.coords]
        N.append(dict({v: w for v, w in N[old].items() if v == 'az'}, x=round(c.x * 10, 2), z=round(c.y * 10, 2), e=[i, k])); XY.append((c.x, c.y)); new = dict(e); near, far_ = (substring(q, cut, q.length), substring(q, 0, cut)) if end == 'b' else (substring(q, 0, cut), substring(q, cut, q.length))
        new['p'] = t10(near); e['p'] = t10(far_); new['a' if end == 'b' else 'b'] = n; e[end] = n; E.append(new); N[old]['e'] = [k if v == i else v for v in N[old]['e']]
        for x in ('tf', 'tb'): e[x] = ''
        e['rd'] = 0; e['lf' if pk[0] else 'lb'] = pk[1]; e['bf' if pk[0] else 'bb'] = pk[2]; e['w'] = round(e['w'] - (new['lf'] + new['lb'] - e['lf'] - e['lb']) * e['lw'], 2); npk += 1
        for c in J.get('crossings', []) + J.get('signs', []):
            if c['e'] == i and (c['s'] > cut if end == 'b' else c['s'] < cut): c['e'] = k; c['s'] -= cut if end == 'b' else 0
            elif c['e'] == i and end == 'a': c['s'] -= cut
        for r in J.get('restr', []):
            if r['v'] == old:
                for v in ('f', 't'):
                    if r[v] == i: r[v] = k
    XY0 = list(XY)
    if verbose: print('turning lanes that open before a junction', npk)
    inc = collections.defaultdict(list)
    for i, e in enumerate(E):
        e['P'] = [XY[e['a']]] + [(x / 10, z / 10) for x, z in e['p'][1:-1]] + [XY[e['b']]]; e['c'] = RR.klass(e['type']); e['P0'] = e['P']
        e['lo'] = bool(e.get('yp') or N[e['a']].get('y') or N[e['b']].get('y'))
        if e.get('bridge') and not e.get('az'): e.pop('bridge')        # (three driveways a few metres long: level)
        if not e.get('tunnel') and e['a'] != e['b']: inc[e['a']].append(i); inc[e['b']].append(i)
    # ---- the profile
    for e in E:
        lo, hi = RR.LANE[e['c']]
        if e['lw'] < lo or e['lw'] > hi: old = e['lw']; e['lw'] = max(lo, min(hi, RR.LANE_SET[e['c']])) if e['lw'] < lo else hi; e['w'] = round(e['w'] + (e['lw'] - old) * max(1, e['lf'] + e['lb']), 2)
    LEN = lambda e: sum(dist(a, b) for a, b in zip(e['P'], e['P'][1:])); KP = ('pl', 'pr', 'cl', 'cr', 'ml', 'mr'); fixed = 0
    def prof(e, n, out):                           # (the profile seen going out of node n (or into it))
        f = (e['a'] == n) == out; return (e['lf'], e['lb'], e['lw'], *[e.get(k, 0) for k in KP]) if f else (e['lb'], e['lf'], e['lw'], *[e.get(k, 0) for k in ('pr', 'pl', 'cr', 'cl', 'mr', 'ml')])
    def take(e, n, pr):                            # (e, going out of n, takes the profile pr)
        f = e['a'] == n; v = dict(zip(('lf', 'lb', 'lw') + KP, pr if f else (pr[1], pr[0], pr[2], pr[4], pr[3], pr[6], pr[5], pr[8], pr[7])))
        for k, x in v.items():
            if x or k in ('lf', 'lb', 'lw'): e[k] = x
            else: e.pop(k, None)
        e['w'] = round((e['lf'] + e['lb']) * e['lw'] + sum(e.get(k, 0) for k in ('pl', 'pr', 'cl', 'cr')), 2)
    for rnd in range(4):
        for i, e in enumerate(E):
            if e['lo'] or e.get('mp') or e.get('tag') or len(inc[e['a']]) != 2 or len(inc[e['b']]) != 2: continue
            A, B = (E[next((j for j in inc[n] if j != i), i)] for n in (e['a'], e['b']))
            if A is e or B is e or A.get('mp') or B.get('mp'): continue
            me, pa, pb = prof(e, e['a'], True), prof(A, e['a'], False), prof(B, e['b'], True); L = LEN(e)
            if me[:2] != pa[:2] and me[:2] != pb[:2] and pa[:2] == pb[:2] and L < 40 or L < 14 and me != pa and (e.get('oneway') or 0) == (A.get('oneway') or 0): take(e, e['a'], pa); fixed += 1
    for i, e in enumerate(E):                      # (a short piece between a junction and the street's full width: the full width from the junction on, there is no room to widen)
        if e['lo'] or e.get('mp') or e.get('tag') or LEN(e) > 26 or 'link' in e['type'] or e['c'] == 'service': continue
        for n, m in ((e['a'], e['b']), (e['b'], e['a'])):
            if len(inc[n]) != 2 or len(inc[m]) < 3: continue
            f = E[next((j for j in inc[n] if j != i), i)]
            if f is e or f['lo'] or f.get('mp') or f.get('name') != e.get('name') or f['type'] != e['type'] or (f.get('oneway') or 0) != (e.get('oneway') or 0): continue
            me, pa = prof(e, n, True), prof(f, n, False)
            if abs(f['lf'] + f['lb'] - e['lf'] - e['lb']) > 1: take(e, n, pa); fixed += 1
    OFF = {}                                       # (a line's end that stands beside its node, not on it: {(road, node): point})
    for i, e in enumerate(E):                      # (the Ayalon's: a ramp by the lanes it leaves)
        for n, p in ((e['a'], e['p'][0]), (e['b'], e['p'][-1])):
            if e['lo'] and e['a'] != e['b'] and dist((p[0] / 10, p[1] / 10), XY[n]) > .3: OFF[(i, n)] = (p[0] / 10, p[1] / 10)
    HW = lambda e: ((e['lf'] + e['lb']) * (e.get('lw') or 3.5) + e.get('cl', 0) + e.get('cr', 0) + e.get('pl', 0) + e.get('pr', 0)) / 2
    for i, e in enumerate(E):                      # (a ramp keeps the height of the road it leaves or joins until the two are side by side, and only then climbs)
        ya, yb = N[e['a']].get('y') or 0, N[e['b']].get('y') or 0
        if e['lo'] and e['type'].endswith('_link') and abs(ya - yb) > 3:
            low = e['a'] if ya < yb else e['b']; P = e['P'] if low == e['a'] else e['P'][::-1]; q = LineString([p for k, p in enumerate(P) if k == 0 or dist(p, P[k - 1]) > .01]); hold = 0
            for j in inc[low]:
                f = E[j]
                if f is e or f['type'] != 'motorway' or not f['lo'] or len(inc[f['a']]) < 2 or len(inc[f['b']]) < 2: continue
                m = LineString(f['P']); g = HW(e) + HW(f); s = 0
                while s < q.length * .7 and m.distance(q.interpolate(s)) < g - .5: s += 1
                if s > 12: hold = max(hold, s)
            if hold and not e.get('yp'):           # (one with heights of its own keeps them)
                yl, yh = min(ya, yb), max(ya, yb); Y = [[0, yl], [hold + 2, yl], [q.length, yh]]; e['yp'] = [[round(s, 1), y] for s, y in (Y if low == e['a'] else [[q.length - s, y] for s, y in Y[::-1]])]
                if verbose: print('ramp', i, 'level for', round(hold), 'of', round(q.length), 'm, then', round(100 * (yh - yl) / (q.length - hold - 2), 1), '%')
        if e.get('yp'): e['yp'] = grade(e, N)
    # ---- roundabouts: circles
    pin = {}; RING = {}
    for path, pts in rings(E):
        if any(i in RING for i in path): continue
        ps = resample(pts + pts[:1], 1)[:-1]; cx, cz = (sum(p[k] for p in ps) / len(ps) for k in (0, 1)); r = sum(dist(p, (cx, cz)) for p in ps) / len(ps); r = max(r, 6.5)
        for i in path:
            for n in (E[i]['a'], E[i]['b']): a = math.atan2(XY[n][1] - cz, XY[n][0] - cx); XY[n] = (cx + r * math.cos(a), cz + r * math.sin(a)); pin[n] = 1
        for i in path:
            e = E[i]; m = e['P'][len(e['P']) // 2] if len(e['P']) > 2 else ((e['P'][0][0] + e['P'][-1][0]) / 2, (e['P'][0][1] + e['P'][-1][1]) / 2); a0, a1 = (math.atan2(XY[n][1] - cz, XY[n][0] - cx) for n in (e['a'], e['b'])); d = (a1 - a0) % (2 * math.pi)
            am = (math.atan2(m[1] - cz, m[0] - cx) - a0) % (2 * math.pi); d = d if am < d else d - 2 * math.pi; k = max(2, math.ceil(abs(d) * r / 1.2)); e['P'] = [(cx + r * math.cos(a0 + d * t / k), cz + r * math.sin(a0 + d * t / k)) for t in range(k + 1)]; RING[i] = (cx, cz, r)
    RN_ = {n for i in RING for n in (E[i]['a'], E[i]['b'])}
    for i, e in enumerate(E):                      # (the arm of a roundabout, where the street parts in two: no parking, its kerb runs on with the street's)
        if i not in RING and e.get('oneway') and not e['lo'] and not e.get('mp') and (e['a'] in RN_ or e['b'] in RN_) and len(inc[e['a']]) > 2 and len(inc[e['b']]) > 2 and LEN(e) < 45:
            e['w'] -= e.get('pl', 0) + e.get('pr', 0); e['pl'] = e['pr'] = 0
    # ---- two roads that run beside one another each stand on their own ground (a street's two carriageways, a service road, a bus road): where the
    # map's lines leave too little room, nobody parks between them, then the lanes come down to the least of the class, then each moves off the other,
    # both inside the metre the rules allow. What is left between them is the island, as in the aerial
    def beside(e, f):                              # -> [(place on e, vector to f, the room that is missing)]
        q = LineString(e['P']); r = LineString(f['P']); o = []; s = 2
        he = (e['lf'] + e['lb']) * e['lw'] / 2; hf = (f['lf'] + f['lb']) * f['lw'] / 2
        while s < q.length - 2:
            a, b = q.interpolate(s), q.interpolate(s + .5); t = r.project(a)
            if 1 < t < r.length - 1:
                c, d = r.interpolate(t), r.interpolate(t + .5); u = ((b.x - a.x) * 2, (b.y - a.y) * 2); v = ((d.x - c.x) * 2, (d.y - c.y) * 2); w = (c.x - a.x, c.y - a.y); g = math.hypot(*w)
                if abs(u[0] * v[0] + u[1] * v[1]) > .93 and g > 1.5:
                    right = u[0] * w[1] - u[1] * w[0] > 0; fr = v[0] * -w[1] + v[1] * w[0] > 0      # (f to the right of e; e to the right of f)
                    kr, kl = ('pr', 'cr'), ('pl', 'cl'); pe, pf = sum(e.get(k, 0) for k in (kr if right else kl)), sum(f.get(k, 0) for k in (kr if fr else kl))
                    o.append((s, w, g, he + hf + pe + pf + RR.ISLE - g, right, fr))
            s += 2
        return o
    ang_ = lambda e, n: (lambda P: math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]))((lambda P: [P[0], next((p for p in P[1:] if dist(p, P[0]) > 6), P[-1])])(e['P'] if e['a'] == n else e['P'][::-1]))
    nb = collections.Counter(); OWN = lambda i: not E[i]['lo'] and i not in RING and E[i]['c'] != 'service' and not any(E[i].get(k) for k in ('mp', 'ctr', 'wk', 'sf', 'tunnel', 'dk')) and i not in survey.EDGES and E[i]['a'] != E[i]['b'] and LEN(E[i]) > 12
    IX = [i for i in range(len(E)) if OWN(i)]; TB = shapely.STRtree([LineString(E[i]['P']) for i in IX]); PAIR = sorted({(min(i, IX[j]), max(i, IX[j])) for i in IX for j in TB.query(LineString(E[i]['P']).buffer(E[i]['w'] / 2 + 9), predicate='intersects') if IX[j] != i})
    for i, j in PAIR:
        e, f = E[i], E[j]
        for x, y in ((e, f), (f, e)):              # (nobody parks between them)
            B = [b for b in beside(x, y) if b[3] > .2]
            if len(B) * 2 < min(12, .3 * LEN(x)): continue
            k = 'pr' if sum(b[4] for b in B) * 2 > len(B) else 'pl'
            if x.get(k): x['w'] = round(x['w'] - x[k], 2); x[k] = 0; nb['no parking between'] += 1
        B = [b for b in beside(e, f) if b[3] > .2]
        if len(B) >= 6 or len(B) * 2 > .5 * LEN(e):
            for x in (e, f):
                lo = RR.LANE[x['c']][0]
                if x['lw'] > lo + .02 and not x.get('tw'): n = max(1, x['lf'] + x['lb']); l = max(lo, x['lw'] - max(b[3] for b in B) / n); x['w'] = round(x['w'] - (x['lw'] - l) * n, 2); x['lw'] = round(l, 2); nb['lanes narrower'] += 1
    for e in E:                                    # (nobody parks on the way down into a tunnel)
        if (e.get('name') or '').startswith('מנהרת') and (e.get('pl') or e.get('pr')): e['w'] = round(e['w'] - (e.get('pl') or 0) - (e.get('pr') or 0), 2); e['pl'] = e['pr'] = 0; nb['no parking into a tunnel'] += 1
    # (one street is one street: the lanes stay as narrow on its next piece, and a short piece between two without parking has none; else its lines jump aside at every node)
    for _ in range(12):
        ch = 0
        for n, L in inc.items():
            R_ = [i for i in L if E[i]['c'] != 'service']
            for i in R_:
                for j in R_:
                    a, b = E[i], E[j]
                    if i == j or a.get('name') != b.get('name') or not (OWN(i) or LEN(a) <= 12) or b['lo'] or b.get('ctr') or b.get('mp') or b.get('wk') or j in survey.EDGES or i in RING or j in RING or abs(abs((ang_(a, n) - ang_(b, n) + math.pi) % (2 * math.pi) - math.pi) - math.pi) > .5: continue
                    if a['lf'] + a['lb'] == b['lf'] + b['lb'] and b['lw'] - a['lw'] > .02 and a['lw'] >= RR.LANE[b['c']][0] and len(R_) < 4: m = b['lf'] + b['lb']; b['w'] = round(b['w'] - (b['lw'] - a['lw']) * m, 2); b['lw'] = a['lw']; ch += 1
                    if LEN(b) < 32:
                        same_ = (a['b'] == n) != (b['b'] == n)
                        for q, r in (('pl', 'pl'), ('pr', 'pr')) if same_ else (('pl', 'pr'), ('pr', 'pl')):
                            if b.get(r) and not a.get(q): b['w'] = round(b['w'] - b[r], 2); b[r] = 0; ch += 1
        nb['pieces like the one before'] += ch
        if not ch: break
    PU = collections.defaultdict(lambda: [0., 0.]); IXS = {}
    for i, j in PAIR:                              # (what is still missing: half each, never more than PUSH, fading out at a node the two share)
        for a, b in ((i, j), (j, i)):
            B = [q for q in beside(E[a], E[b]) if q[3] > .05]
            if len(B) < 4: continue
            for s_, w, g, m, _, _ in B: v = IXS.setdefault(a, {}).setdefault(s_, [0., 0.]); d = min(m / 2, RR.PUSH) / g; v[0] -= w[0] * d; v[1] -= w[1] * d
    ND = collections.defaultdict(list)
    for i, M in IXS.items():
        e = E[i]; R = resample(e['P'], 1.5); q = LineString(R); L_ = q.length; ks = sorted(M); sm = []
        for p_ in R:
            s_ = q.project(Point(p_)); W_ = [(max(0, 1 - abs(s_ - k) / 14), M[k]) for k in range(int(s_ // 2 * 2) - 14, int(s_ // 2 * 2) + 16, 2) if k in M]; t_ = sum(max(0, 1 - abs(s_ - k) / 14) for k in range(int(s_ // 2 * 2) - 14, int(s_ // 2 * 2) + 16, 2) if 2 <= k < L_ - 2) or 1
            v = (sum(a * b[0] for a, b in W_) / t_, sum(a * b[1] for a, b in W_) / t_); l = math.hypot(*v); c = min(1, RR.PUSH / l) if l > 0 else 0; sm.append((v[0] * c, v[1] * c))
        e['P0_'] = [XY0[e['a']]] + list(e['P'][1:-1]) + [XY0[e['b']]]; e['P'] = [(p_[0] + v[0], p_[1] + v[1]) for p_, v in zip(R, sm)]; nb['moved off one another'] += 1
        ND[e['a']].append((i, sm[0])); ND[e['b']].append((i, sm[-1]))
    for n, L in ND.items():                        # (the node goes with its road; one that two such roads share stays)
        v = (sum(b[0] for _, b in L) / len(L), sum(b[1] for _, b in L) / len(L))
        if n in pin or any(E[i]['lo'] for i in inc[n]) or N[n].get('y'): continue
        XY[n] = XY0[n] = (XY[n][0] + v[0], XY[n][1] + v[1])
        for i in inc[n]:                           # (the shift fades along the road over 25 m: no jog at the node)
            e = E[i]
            if (i, n) in OFF: continue
            e.setdefault('P0_', list(e['P'])); R = resample(e['P'], 1.5); R = R if e['a'] == n else R[::-1]; dx, dz = XY[n][0] - R[0][0], XY[n][1] - R[0][1]; l = 0; o = []; D_ = min(25, LEN(e) * .9)
            for t, p_ in enumerate(R): l += dist(p_, R[t - 1]) if t else 0; f_ = max(0, 1 - l / D_); f_ = f_ * f_ * (3 - 2 * f_); o.append((p_[0] + dx * f_, p_[1] + dz * f_))
            e['P'] = o if e['a'] == n else o[::-1]
    for n in ND:
        for i in inc[n]: e = E[i]; e['P'] = [XY[e['a']] if (i, e['a']) not in OFF else e['P'][0]] + list(e['P'][1:-1]) + [XY[e['b']] if (i, e['b']) not in OFF else e['P'][-1]]
    if verbose: print('roads side by side', dict(nb))
    # ---- the strokes: streets that run on into one another
    nxt = {}; APART = set()
    ang = lambda i, n: (lambda P: math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]))((lambda P: [P[0], next((p for p in P[1:] if dist(p, P[0]) > 6), P[-1])])(E[i]['P'] if E[i]['a'] == n else E[i]['P'][::-1]))
    for n, L in inc.items():
        C = []
        for x in range(len(L)):
            for y in range(x + 1, len(L)):
                i, j = L[x], L[y]
                if i == j or i in RING or j in RING or E[i]['lo'] != E[j]['lo'] and len(L) > 2: continue
                d = abs((ang(i, n) - ang(j, n)) % (2 * math.pi) - math.pi); A, B = E[i], E[j]
                if ((i, n) in OFF or (j, n) in OFF) and not (len(L) == 2 and (i, n) in OFF and (j, n) in OFF and dist(OFF[(i, n)], OFF[(j, n)]) < .3): continue
                if len(L) == 2 and A.get('oneway') and B.get('oneway') and ((A['lf'] > 0) == (A['b'] == n)) == ((B['lf'] > 0) == (B['b'] == n)) and RR.APART(math.degrees(d), LEN(A), LEN(B)): APART.add(n); continue      # (both come, or both go: no road that runs on)
                if len(L) > 2 and (d > .6 or abs(RANK[A['c']] - RANK[B['c']]) > 1): continue
                C.append((d + .5 * (A.get('name') != B.get('name')) + .3 * abs(RANK[A['c']] - RANK[B['c']]), i, j))
        used = set()
        for _, i, j in sorted(C):
            if i in used or j in used: continue
            used |= {i, j}; nxt[(i, n)] = j; nxt[(j, n)] = i
    # ---- where two of a node's roads leave side by side: each on its own ground from the start. A street's two carriageways (one comes, one
    # goes) stand kerb to kerb; a branch leaves from the outer lane of the road that runs on. (Without it they lay over one another for 30 m)
    FORK = {}
    def half(e, n, sg):                            # (the half width on side sg, right +1, seen going out of n)
        r = (e['a'] == n) == (sg > 0); return (e['lf'] + e['lb']) * e['lw'] / 2 + e.get('cr' if r else 'cl', 0) + e.get('pr' if r else 'pl', 0)
    out = lambda i, n: resample(E[i]['P'] if E[i]['a'] == n else E[i]['P'][::-1], 1.5)
    def off(i, n, P):                              # (i's line out of n becomes P)
        OFF[(i, n)] = P[0]; E[i]['P'] = list(P) if E[i]['a'] == n else list(P)[::-1]
    for n, L in sorted(inc.items()):
        O = [i for i in L if not E[i]['lo'] and i not in RING and not (E[i].get('mp') and E[i].get('ctr'))]; pr = []
        for x in range(len(O)):
            for y in range(x + 1, len(O)):
                i, j = O[x], O[y]; e, f = E[i], E[j]; d = abs((ang(i, n) - ang(j, n) + math.pi) % (2 * math.pi) - math.pi)
                if e['a'] == e['b'] or f['a'] == f['b'] or d > .87: continue
                if e.get('oneway') and f.get('oneway') and ((e['lf'] > 0) == (e['b'] == n)) != ((f['lf'] > 0) == (f['b'] == n)):
                    if e.get('name') == f.get('name') or len(L) == 3: pr.append((0, d, i, j))
                elif 'service' not in (e['c'], f['c']) and len(L) == 3 and not N[n].get('sig'): pr.append((1, d, i, j))
        used = set()
        for k, d, i, j in sorted(pr):
            if i in used or j in used: continue
            p, q = out(i, n), out(j, n); m = min(len(p), len(q), 40)
            if m < 5: continue
            u = (p[min(9, m - 1)][0] - p[0][0], p[min(9, m - 1)][1] - p[0][1]); v = (q[min(9, m - 1)][0] - q[0][0], q[min(9, m - 1)][1] - q[0][1]); sd = 1 if u[0] * v[1] - u[1] * v[0] > 0 else -1      # (j on i's right: +1)
            def shift(P, Q, sg, need, share):      # (P pushed to the side sg until it is 'need' off Q)
                o = []
                for t in range(len(P)):
                    a, b = P[max(0, t - 1)], P[min(len(P) - 1, t + 1)]; l = dist(a, b) or 1; r = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l); g = max(0, need - (dist(P[t], Q[t]) if t < m else 1e9)) * share; o.append((P[t][0] + r[0] * g * sg, P[t][1] + r[1] * g * sg))
                return o
            if k == 0:
                nd = half(E[i], n, sd) + half(E[j], n, -sd) + .3; a, b = shift(p, q, -sd, nd, .5), shift(q, p, sd, nd, .5); off(i, n, a); off(j, n, b); used |= {i, j}
                for z in (i, j):
                    o = nxt.pop((z, n), None)
                    if o is not None: nxt.pop((o, n), None)
            else:                                  # (the one that runs on keeps its line, the other leaves from its side)
                if nxt.get((j, n)) is not None and nxt.get((i, n)) is None: i, j, p, q, sd = j, i, q, p, -sd
                if nxt.get((i, n)) is None or nxt.get((j, n)) is not None: continue
                nd = half(E[i], n, sd) - half(E[j], n, sd); FORK[n] = (i, nxt[(i, n)], j); used |= {i, j}
                if nd > .2: off(j, n, shift(q, p, sd, nd, 1))
    seen = set(); ST = []; LOOP = set()
    for i, e in enumerate(E):
        if i in seen or i in RING or e.get('tunnel'): continue
        S = [(i, True)]; seen.add(i)
        if e['a'] == e['b']:                       # (a loop on its own: smoothed round; one that hangs on another road stays)
            if not inc[e['a']] and not e['lo'] and len(e['P']) > 4: LOOP.add(id(S)); ST.append(S)
            continue
        for way in (1, 0):
            k, n = (i, e['b']) if way else (i, e['a'])
            while (j := nxt.get((k, n))) is not None and j not in seen:
                seen.add(j); f = E[j]['a'] == n
                if way: S.append((j, f))
                else: S.insert(0, (j, not f))
                n = E[j]['b'] if f else E[j]['a']; k = j
        n0, n1 = (E[S[0][0]]['a'] if S[0][1] else E[S[0][0]]['b']), (E[S[-1][0]]['b'] if S[-1][1] else E[S[-1][0]]['a'])
        if n0 == n1 and len(S) > 1 and nxt.get((S[-1][0], n1)) == S[0][0]: LOOP.add(id(S))      # (a street that comes back into itself: smoothed round, with no end)
        ST.append(S)
    ST.sort(key=lambda S: (min(RANK[E[i]['c']] for i, _ in S), not any(E[i]['lo'] or E[i].get('dk') for i, _ in S), -sum(LEN(E[i]) for i, _ in S))); mx = collections.Counter(); far = []
    for S in ST:
        P = []; at = {}; cut = [0]; held0 = set()
        for i, f in S:
            e = E[i]; pa, pb = OFF.get((i, e['a'])), OFF.get((i, e['b'])); Q = [pa or XY0[e['a']]] + list(e['P'][1:-1]) + [pb or XY0[e['b']]]; Q = [q for k, q in enumerate(Q) if k == 0 or k == len(Q) - 1 or dist(q, Q[k - 1]) > .3 and dist(q, Q[-1]) > .3]; Q = resample(Q if f else Q[::-1])
            if P: P += Q[1:]
            else:
                P = Q
                if (i, e['a'] if f else e['b']) in OFF: held0.add(0)
                else: at[0] = e['a'] if f else e['b']
            if (i, e['b'] if f else e['a']) in OFF: held0.add(len(P) - 1)
            else: at[len(P) - 1] = e['b'] if f else e['a']
            cut.append(len(P) - 1)
        c = min((E[i]['c'] for i, _ in S), key=lambda c: RANK[c]); c = max((E[i]['c'] for i, _ in S), key=lambda k: sum(LEN(E[i]) for i, _ in S if E[i]['c'] == k)); held = any(E[i]['lo'] or E[i].get('dk') for i, _ in S)
        fix = {k: (1e5 if n in pin else 60 if k in (0, len(P) - 1) else 1.5) for k, n in at.items()}; fix.update({k: 1e5 for k in held0})
        r1 = max(RR.R_MIN[c], max(E[i]['w'] for i, _ in S) / 2 + 2.5); r2 = max(RR.R_CORNER[c], max(E[i]['w'] for i, _ in S) / 2 + 2.5)
        REF = [tuple(q) for q in P]; P = list(P)
        for k, n in at.items(): P[k] = XY[n]
        LM = np.full(len(P), LIM)                  # (how far the line may go: the sunken roads between their walls hardly, streets by a bridge a little)
        for (i, _), a, b in zip(S, cut, cut[1:]):
            hy = max(abs(v[1]) for v in E[i].get('yp') or [[0, N[E[i]['a']].get('y') or 0], [0, N[E[i]['b']].get('y') or 0]])
            if E[i]['lo'] and hy > 1.6: LM[a:b + 1] = np.minimum(LM[a:b + 1], .45)
            if E[i]['lo'] and E[i].get('osm'):      # (it stands off OSM's line already: what is left of the metre)
                o_ = LineString(E[i]['osm'])
                for t in range(a, b + 1):
                    d_ = o_.distance(Point(P[t]))
                    LM[t] = min(LM[t], max(.1, .9 - d_) if d_ < .95 else .3)
            elif E[i].get('P0_'):                  # (it has moved off the road beside it: what is left of the metre)
                o_ = LineString(E[i].get('osm') or E[i]['P0_'])
                for t in range(a, b + 1): LM[t] = min(LM[t], max(.25, LIM - o_.distance(Point(P[t]))))
            elif E[i]['lo'] or E[i].get('dk'): LM[a:b + 1] = np.minimum(LM[a:b + 1], LIM)
        n_ = len(P) - 1; lp = id(S) in LOOP; fix = {k + n_ * j: v if v > 1e4 else 1.5 for k, v in fix.items() for j in range(3)} if lp else fix
        hair = 1e9
        r3 = max(RR.R_HAIR[c], max(E[i]['w'] for i, _ in S) / 2 + 1.2); r3 = min(r3, hair); X = P[:-1] * 3 + P[:1] if lp else P; lim = np.tile(LM, 3)[:3 * n_ + 1] if lp else LM; XR = REF[:-1] * 3 + REF[:1] if lp else REF; best = None
        for sp in (False,):
            Q, bad_ = smooth(X, fix, r1 * 1.1, r2 * 1.1, r3 * 1.1, lim, 3.5 if c == 'service' else 5, sp, XR)
            if best is None or not bad_ or bad_[0] < best[1][0]: best = (Q, bad_)
            if not bad_: break
        Q, bad_ = best
        if bad_: STIFF.append(bad_)
        if lp: Q = Q[n_:2 * n_ + 1]; Q[-1] = Q[0]
        Q = [tuple(q) for q in Q]; dv = max(dist(a, b) for a, b in zip(P, Q))
        if dv > 2.5: far.append((round(dv, 1), round(Q[len(Q) // 2][0]), round(Q[len(Q) // 2][1]), E[S[0][0]].get('name')))
        for k, n in at.items():
            if n not in pin: XY[n] = Q[k]; pin[n] = 1
            else: Q[k] = XY[n]
        for (i, f), R in zip(S, fine(Q, cut)): E[i]['P'] = R if f else R[::-1]
    for i, e in enumerate(E):
        if e['a'] == e['b'] and i not in seen or e.get('tunnel'): e['P'] = [XY[e['a']]] + list(e['P'][1:-1]) + [XY[e['b']]]
    if verbose: print('not reached', sorted(STIFF)[::-1][:30]); print('tips', TIPS); print('strokes', len(ST), 'roundabouts', len({v for v in RING.values()}), sorted({(round(a), round(b), round(r, 1)) for a, b, r in RING.values()}), 'stray pieces put right', fixed, 'side by side', len(OFF), 'forks', len(FORK), 'moved over 2.5 m', len(far), sorted(far, reverse=True)[:14])
    for n, p in zip(N, XY): n['x'], n['z'] = p[0] * 10, p[1] * 10
    gzip.open(D + '/osm_edges.json.gz', 'wt').write(json.dumps({i: dict(way=e['way'], P=[[round(x, 2), round(z, 2)] for x, z in e['osm']], n=e['lf'] + e['lb'] if e.get('tag') else 0, keep=1 if e.get('mp') or e.get('ctr') or e.get('wk') else 0) for i, e in enumerate(E) if 'way' in e}, separators=(',', ':')))      # (for roads_check.py)
    J['ring'] = RING; J['XY'] = XY; J['inc'] = inc; J['fork'] = FORK; J['off'] = OFF; J['apart'] = APART
    return J
if __name__ == '__main__':
    import time; t = time.time(); J = align(True); print(round(time.time() - t, 1), 's')

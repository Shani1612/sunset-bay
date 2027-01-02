"""The car parks' own check (parking.json.txt as the game reads it): every way stands on something at its own height, no wall and no column crosses it, no barrier stands where
another lane runs, no bay lies in a lane. python parking_check.py -v"""
import json, math, os, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); J = json.load(open(os.path.join(R, 'city/assets/airport/parking.json.txt'))); bad = []
def smooth(Q, r=5.2):                                                       # (the same bends as city/airport/parking.js)
    O = [Q[0]]
    for i in range(1, len(Q) - 1):
        a, b, c = O[-1], Q[i], Q[i + 1]; l, m = math.dist(a[:2], b[:2]), math.dist(b[:2], c[:2])
        if l < .05 or m < .05: continue
        d = ((b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])) / l / m
        if d > .995: O.append(b); continue
        q = min(r, l * .49, m * .49) * min(1, (1 - d) * 3); p0 = [b[k] + (a[k] - b[k]) * q / l for k in range(3)]; p1 = [b[k] + (c[k] - b[k]) * q / m for k in range(3)]
        for s in range(7): f = s / 6; O.append([p0[k] * (1 - f) ** 2 + 2 * b[k] * f * (1 - f) + p1[k] * f * f for k in range(3)])
    return O + [Q[-1]]
for g in J['gar']:
    dk = [Polygon(d['o'], d.get('h') or []).buffer(0) for d in g['dk']]; ramps = []
    for r in g['ramps']:
        for a, b in zip(r['p'], r['p'][1:]): ramps.append((LineString([a[:2], b[:2]]).buffer(r['w'] / 2 + .15, cap_style='flat').buffer(.1), a, b))
    RT = shapely.STRtree([q[0] for q in ramps]); WL = [(LineString([w[:2], w[2:4]]), w) for w in g['w']]; WT = shapely.STRtree([w[0] for w in WL]); CT = shapely.STRtree([Point(c) for c in g['col']]); seen = set(); box = shapely.union_all(dk + [q[0] for q in ramps]).envelope
    for i, t in enumerate(J['trips']):
        if t['l'] != g['id']: continue
        for leg in 'io':
            P = smooth(t[leg]); X = []
            for a, b in zip(P, P[1:]): n = max(1, int(math.dist(a[:2], b[:2]) / .8)); X += [[a[k] + (b[k] - a[k]) * s / n for k in range(3)] for s in range(n)]
            for a, b in zip(X, X[1:]):
                x, z, y = a; p = Point(x, z)
                if not box.contains(p) or not (dk[0].buffer(1).contains(p) and y < g['y'] + .9 or y > g['y'] + .6): continue
                h = [d['y'] for d, q in zip(g['dk'], dk) if abs(d['y'] - y) < .7 and q.contains(p)]
                for k in RT.query(p, 'within'): _, c, e = ramps[k]; l = math.dist(c[:2], e[:2]); f = min(max(((x - c[0]) * (e[0] - c[0]) + (z - c[1]) * (e[1] - c[1])) / l / l, 0), 1); h.append(c[2] + (e[2] - c[2]) * f)
                k = (round(x / 3), round(z / 3), round(y))
                if k in seen: continue
                if not any(abs(v - y) < .7 for v in h) and y > g['y'] + .6: seen.add(k); bad.append((g['id'], 'nothing under it', i, leg, round(x, 1), round(z, 1), round(y, 1), [round(v, 1) for v in h]))
                s = LineString([a[:2], b[:2]])
                for q in WT.query(s, 'dwithin', .75):
                    w = WL[q][1]; f = WL[q][0].project(p, normalized=True); lo = w[4] + (w[5] - w[4]) * f if w[6] != 8 else w[4]
                    if (w[6] == 8 and w[4] - 1 < y < w[5]) or (w[6] != 8 and lo - .9 < y < lo + .7): seen.add(k); bad.append((g['id'], 'a wall across it', i, leg, round(x, 1), round(z, 1), round(y, 1), w[6]))
                if len(CT.query(p, 'dwithin', 1.25)): seen.add(k); bad.append((g['id'], 'a column in it', i, leg, round(x, 1), round(z, 1), round(y, 1)))
ok = [(LineString([p[:2] for p in t[k]]), t[k][0][2], i, t) for i, t in enumerate(J['trips']) for k in 'io']; TT = shapely.STRtree([o[0] for o in ok])
for l in J['lots']:
    B = [(l['b'][i] / 10, l['b'][i + 1] / 10) for i in range(0, len(l['b']), 3)]; own = {(round(t['b'][0], 1), round(t['b'][1], 1)) for t in J['trips']}
    for b in B:
        if any(math.dist(b, o) < .3 for o in own): continue
        q = [ok[k][2] for k in TT.query(Point(b), 'dwithin', 2.1)]
        if q: bad.append((l['n'] or l['i'], 'a bay in the way', q[0], *b))
for i, g in enumerate(J['gates']):                                          # the islands, clear of the ways
    u = (math.cos(g['a']), math.sin(g['a'])); n = (-u[1], u[0]); c = -(g['hw'] + g['iw'] / 2) + g['sh']; at = lambda a, b: (g['x'] + u[0] * a + n[0] * b, g['z'] + u[1] * a + n[1] * b); s = LineString([at(-4.1, c), at(1.6, c)])
    for k in TT.query(s, 'dwithin', g['iw'] / 2 + .75):
        t = ok[k]; f = t[0].project(Point(at(0, c))); y = np.interp(f, np.r_[0, np.cumsum([math.dist(a[:2], b[:2]) for a, b in zip(*(lambda P: (P, P[1:]))(t[3]['i'] if k % 2 == 0 else t[3]['o']))])], [p[2] for p in (t[3]['i'] if k % 2 == 0 else t[3]['o'])])
        if abs(y - g['y']) < 2.5: bad.append((f'barrier {i}', "a way over its island", t[2], g['src'], round(t[0].distance(s), 2))); break
f = os.path.join(R, 'tools/tlv/raw-ap/props.pkl')                           # the map's fences and walls (props.py), off every way
if os.path.exists(f):
    import pickle; FL = [LineString([q[:2], q[3:5]]) for c in pickle.load(open(f, 'rb')).values() for q in c.get('fence', []) if q[:2] != q[3:5]]; FT = shapely.STRtree(FL); seen = set()
    for i, t in enumerate(J['trips']):
        if t.get('gar'): continue
        for k in 'io':
            w = LineString([p[:2] for p in t[k]]).buffer(1.1)
            for q in FT.query(w, 'intersects'):
                if q not in seen: seen.add(q); m = FL[q].centroid; bad.append((t['l'], 'a fence across it', i, k, round(m.x, 1), round(m.y, 1)))
n = {}
for b in bad: n[b[:2]] = n.get(b[:2], 0) + 1
if '-v' in sys.argv: [print(b) for b in bad[:60]]
print('errors', len(bad), n); sys.exit(1 if bad else 0)

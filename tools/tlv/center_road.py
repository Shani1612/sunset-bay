#!/usr/bin/env python3
"""The streets round Dizengoff Center: two lanes each way, no parking, wide sidewalks. python3 tools/tlv/center_road.py
Edits city/assets/tlv/roads.json.txt in place (once: an edge done has "ctr"). The lanes are 3.25 m; the two directions lie side by side
with a double white line between them, no island ('mp') (the map's lines are nearer to each other than two lanes, so they overlapped and
looked like three). The road lies between the buildings so that the room left is shared: on Dizengoff St 1.2 m more by building A (B's ground floor is set back 2 m), on King
George St 4.4 m by the Center (3.9 south of the junction) and the rest across the street.
Run again after the roads' file is built anew."""
import glob, json, math, os, re
from shapely.geometry import LineString, Point, Polygon
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'city', 'assets', 'tlv', 'roads.json.txt'); D = json.load(open(F))
MED = .2; LW = 3.25; H = LW           # half the median, a lane, half a carriageway
# the Center's side; the other direction; is the Center on that one's right too; the sidewalk's width, and the part of it people walk in (clear of the bicycle lane)
ENDS = dict(A=((58, 190), (164, 332)), B=((168, 324.2), (69, 194)), BK=((209, 242), (168, 324)), KO=((174, 332.6), (218, 247)), AK=((164, 332), (117, 413)), SO=((123, 415), (174, 332.6)))
PAIR = [('A', 'B', None), ('BK', 'KO', 4.4), ('AK', 'SO', 3.9)]        # (the sidewalk by the Center; None: both alike)
LANE = dict(A=2.42, B=2.95)          # the bicycle lane's far edge, from the curb (blender/center/details.py)
def pts(e): return [(x / 10, z / 10) for x, z in e['p']]
def find(k): a, b = ENDS[k]; return next(e for e in D['edges'] if math.dist(pts(e)[0], a) < 2.5 and math.dist(pts(e)[-1], b) < 2.5)
class Line:
    def __init__(s, P):
        s.P = P; s.S = [0]
        for p, q in zip(P, P[1:]): s.S.append(s.S[-1] + math.dist(p, q))
        s.L = s.S[-1]
    def at(s, v):
        i = next((i for i in range(1, len(s.S)) if v <= s.S[i] + 1e-9), len(s.S) - 1); t = (v - s.S[i - 1]) / (s.S[i] - s.S[i - 1]); a, b = s.P[i - 1], s.P[i]; return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
    def dir(s, v): a, b = s.at(max(0, v - 2)), s.at(min(s.L, v + 2)); d = math.dist(a, b); return (b[0] - a[0]) / d, (b[1] - a[1]) / d
    def gap(s, p): return min(math.dist(p, s.at(s.L * k / 800)) for k in range(801))
def move(e, ln, sh):
    """moved to its left (towards the median) by sh(place along it), from 5 m past each end's node on"""
    n = max(3, round((ln.L - 10) / 9)); out = [ln.P[0]]
    for k in range(n + 1): v = 5 + (ln.L - 10) * k / n; p, u = ln.at(v), ln.dir(v); w = sh(p); out.append((p[0] + u[1] * w, p[1] - u[0] * w))
    e['p'] = [[round(c * 10) for c in p] for p in out + [ln.P[-1]]]
if any(e.get('ctr') for e in D['edges']): raise SystemExit('done already')
# the buildings: the Center's own outline (blender/make_dizengoff.py), the others from the map
T = open(os.path.join(os.path.dirname(F), '..', '..', '..', 'blender', 'make_dizengoff.py')).read(); G = {}; exec(T[T.index('A_RAW = ['):T.index('BR1 = [')], G); HID = set(re.findall(r"'(w\d+)'", T[T.index('HIDE = ['):].split('\n')[0]))
HOUSES = [Polygon(G['A_RAW']), Polygon(G['B_RAW'])]
for f in glob.glob(os.path.join(os.path.dirname(F), 't_*.json.txt')):
    for h in json.load(open(f))['buildings']:
        if h['id'] in HID or len(h['o']) < 3 or h.get('base'): continue
        q = Polygon([(x / 10, z / 10) for x, z in h['o']]).buffer(0)
        if q.distance(Point(150, 300)) < 200: HOUSES.append(q)
def wall(p, u):
    """how far the first building is from p, on the right of the way u"""
    l = LineString([p, (p[0] - u[1] * 13, p[1] + u[0] * 13)]); return min([Point(p).distance(l.intersection(q)) for q in HOUSES if l.intersects(q)] or [13])
def smooth(V, r):
    V = [min(V[max(0, i - r):i + r + 1]) for i in range(len(V))]; return [sum(V[max(0, i - r):i + r + 1]) / len(V[max(0, i - r):i + r + 1]) for i in range(len(V))]
for a, b, near in PAIR:
    ea, eb = find(a), find(b); la, lb = Line(pts(ea)), Line(pts(eb)); n = int(la.L / 3); ST = []
    for k in range(n + 1):
        v = la.L * k / n; p = la.at(v); w = min((lb.L * i / 800 for i in range(801)), key=lambda w: math.dist(p, lb.at(w))); q = lb.at(w); ST.append((p, q, wall(p, la.dir(v)), wall(q, lb.dir(w))))
    dA, dB = smooth([x[2] for x in ST], 3), smooth([x[3] for x in ST], 3); Wd = [x + y + math.dist(p, q) - 4 * H - 2 * MED for (p, q, _, _), x, y in zip(ST, dA, dB)]
    wa = [w / 2 + .6 if near is None else min(near, w - 2.4) for w in Wd]; wb = [w - x for w, x in zip(Wd, wa)]
    def shift(i, w, d):
        def f(p): k = sorted(range(n + 1), key=lambda k: math.dist(p, ST[k][i]))[:2]; g = [1 / (.1 + math.dist(p, ST[j][i])) for j in k]; return sum((w[j] + H - d[j]) * t for j, t in zip(k, g)) / sum(g)
        return f
    move(ea, la, shift(0, wa, dA)); move(eb, lb, shift(1, wb, dB))
    for k, e, w in ((a, ea, wa), (b, eb, wb)):
        for t in ('pl', 'pr', 'lanes'): e.pop(t, None)
        m = sorted(w[2:-2]); sr = round(min(m[len(m) // 8], 6), 1); e['lf'] = 2; e['lw'] = LW; e['ml'] = MED; e['mp'] = 1; e['sr'] = sr; e['w'] = 2 * LW
        if k in 'AB': e['wk'] = [round((LANE[k] + .3) / sr, 2), round((sr + (-.5 if k == 'A' else 1.3)) / sr, 2)]        # (B's shops stand 2 m further in)
        elif k in ('BK', 'AK'): e['wk'] = [.32, .85]
        if k not in ('KO', 'SO'): e['ctr'] = 1
        print(k, e.get('name'), 'sidewalk', sr, 'from', round(min(w), 1), 'to', round(max(w), 1), e.get('wk'), len(e['p'])); W_ = [round(x, 1) for x in w]; print('   ', W_[::3])
open(F, 'w').write(json.dumps(D, ensure_ascii=False, separators=(',', ':')))

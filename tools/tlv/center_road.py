#!/usr/bin/env python3
"""The streets round Dizengoff Center: two lanes each way, no parking beside it, and wide sidewalks. python3 tools/tlv/center_road.py
Edits city/assets/tlv/roads.json.txt in place (once: an edge done has "ctr"). On the Center's side the parking goes; the lanes are
3 m; each carriageway moves so that the two directions lie side by side with a double white line between them, no island ('mp') (the map's lines are
nearer to each other than two lanes, so they overlapped and looked like three); the room left goes to the Center's sidewalks.
Across King George the other direction gets its second lane too, from its parking by the middle, and its curb stays where it was.
Run again after the roads' file is built anew."""
import json, math, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'city', 'assets', 'tlv', 'roads.json.txt'); D = json.load(open(F))
MED = .2; LW = 3.0; H = LW           # half the median, a lane, half a carriageway
# the Center's side; the other direction; is the Center on that one's right too; the sidewalk's width, and the part of it people walk in (clear of the bicycle lane)
ENDS = dict(A=((58, 190), (164, 332)), B=((168, 324.2), (69, 194)), BK=((209, 242), (168, 324)), KO=((174, 332.6), (218, 247)), AK=((164, 332), (117, 413)), SO=((123, 415), (174, 332.6)))
PAIR = [('A', 'B', 1), ('BK', 'KO', 0), ('AK', 'SO', 0)]
WALK = dict(A=(5.3, [.66, .84]), B=(5.0, [.78, .88]), BK=(4.7, [.32, .85]), AK=(4.6, [.3, .85]))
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
for a, b, both in PAIR:
    ea, eb = find(a), find(b); la, lb = Line(pts(ea)), Line(pts(eb)); d = {}
    if both: sa = lambda p: (lb.gap(p) - 2 * H - 2 * MED) / 2; sb = lambda p: (la.gap(p) - 2 * H - 2 * MED) / 2
    else:       # (the other side keeps its curb: its middle moves by what two lanes take more than a lane and a parking lane)
        ko = H + 2.2 - (eb['lw'] / 2 + eb['pr']); sb = lambda p: ko; sa = lambda p: lb.gap(p) - ko - 2 * H - 2 * MED
    move(ea, la, sa); move(eb, lb, sb)
    for k, e in ((a, ea), (b, eb)):
        e.pop('pl', None); e.pop('lanes', None); e['lf'] = 2; e['lw'] = LW; e['ml'] = MED; e['mp'] = 1
        if k in WALK: e.pop('pr', None); e['sr'], e['wk'] = WALK[k]; e['ctr'] = 1
        e['w'] = round(2 * LW + e.get('pr', 0), 1); print(k, e.get('name'), 'road', e['w'], 'sidewalk', e['sr'], len(e['p']))
open(F, 'w').write(json.dumps(D, ensure_ascii=False, separators=(',', ':')))

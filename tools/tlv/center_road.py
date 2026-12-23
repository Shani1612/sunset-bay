#!/usr/bin/env python3
"""The streets round Dizengoff Center: no parking beside it, and the room goes to its sidewalks. python3 tools/tlv/center_road.py
Edits city/assets/tlv/roads.json.txt in place (once: an edge done has "ctr"). Each carriageway that has the Center on its
right loses both parking lanes and moves towards the median by one of them (2.2 m), so its median stays where it was and its
sidewalk grows by up to 4.4 m. Run again after the roads' file is built anew."""
import json, math, os
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'city', 'assets', 'tlv', 'roads.json.txt'); T = open(F).read(); D = json.loads(T); N = D['nodes']
# (its two nodes; how wide the game's own sidewalk is there, up to the walls; the part of that width people walk in, clear of the bicycle lane)
WANT = [((168.0, 324.2), (69, 194), 6.2, [.57, .74]), ((58, 190), (164, 332), 6.6, [.54, .78]), ((209, 242), (168, 324), 5.6, [.32, .85]), ((164, 332), (117, 413), 6.2, [.3, .85])]; n = 0
for e in D['edges']:
    a, b = ([v / 10 for v in e['p'][k]] for k in (0, -1))
    W = next((w for w in WANT if math.dist(a, w[0]) < 2.5 and math.dist(b, w[1]) < 2.5), None)
    if e.get('ctr') or not W: continue
    P = [[v / 10 for v in p] for p in e['p']]; SH = e.get('pl', 0); G = SH + e.get('pr', 0); S = [0]
    for p, q in zip(P, P[1:]): S.append(S[-1] + math.dist(p, q))
    L = S[-1]; r0, r1 = 5.0, 5.0       # (full width from 5 m past each end's node on)
    def at(s):
        for i in range(1, len(S)):
            if s <= S[i] + 1e-9: t = (s - S[i - 1]) / (S[i] - S[i - 1]); u = [(P[i][k] - P[i - 1][k]) / (S[i] - S[i - 1]) for k in (0, 1)]; return [P[i - 1][k] + (P[i][k] - P[i - 1][k]) * t for k in (0, 1)], u
    out = [P[0]]
    for s in [r0] + [s for s in S if r0 + 2 < s < L - r1 - 2] + [L - r1]:
        p, u = at(s); i = [k for k, q in enumerate(S) if abs(q - s) < 1e-6]
        if i and 0 < i[0] < len(P) - 1: _, v = at(s + .01); m = math.hypot(u[0] + v[0], u[1] + v[1]); u = [(u[0] + v[0]) / m, (u[1] + v[1]) / m]
        out.append([p[0] + u[1] * SH, p[1] - u[0] * SH])       # (left of the way: towards the median)
    out.append(P[-1]); e['p'] = [[round(v * 10) for v in p] for p in out]
    for k in ('pl', 'pr'): e.pop(k, None)
    e['w'] = round(e['w'] - G, 1); e['sr'] = W[2]; e['wk'] = W[3]; e['ctr'] = 1; n += 1; print(e.get('name'), 'sidewalk', e['sr'], 'road', e['w'], e['p'])
if n: open(F, 'w').write(json.dumps(D, ensure_ascii=False, separators=(',', ':')))
print(n, 'streets')

"""The letters of the city's shop signs: city/assets/st/glyphs.json.txt (python3 blender/make_glyphs.py).

Outlines from two open faces (Rubik Bold and Secular One, SIL OFL 1.1) of just the characters the names use; the game stands
them up as raised letters (stLetters). {font: {char: [advance, [[x, y, ...] a contour, ...]]}}, 1000 to the letter's height."""
import json, os
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.varLib import instancer
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'city', 'assets'); F = os.path.expanduser('~/.cache/sunset-bay/fonts/')
T = ' '.join(s['he'] for s in json.load(open(os.path.join(A, 'tlv', 'city_shops.json.txt')))['shops']) + 'אבגדהוזחטיכלמנסעפצקרשתךםןףץ0123456789'
J = {}
for name in ('rubik', 'secular'):
    f = TTFont(F + name + '.ttf')
    if 'fvar' in f: f = instancer.instantiateVariableFont(f, {'wght': 700})
    gs, cm = f.getGlyphSet(), f.getBestCmap(); k = 1000 / f['head'].unitsPerEm; G = J[name] = {}
    for c in sorted(set(T)):
        g = gs[cm[ord(c)]]; pen = DecomposingRecordingPen(gs); g.draw(pen); C = []; cur = None
        for op, a in pen.value:
            if op == 'moveTo': C.append([a[0]]); cur = a[0]
            elif op == 'lineTo': C[-1].append(a[0]); cur = a[0]
            elif op == 'qCurveTo':
                P = list(a); on = []
                for i in range(len(P) - 1): on.append((P[i], P[i + 1] if i == len(P) - 2 else ((P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2)))
                for q, e in on:
                    for t in (0.33, 0.67, 1): C[-1].append(((1 - t) ** 2 * cur[0] + 2 * t * (1 - t) * q[0] + t * t * e[0], (1 - t) ** 2 * cur[1] + 2 * t * (1 - t) * q[1] + t * t * e[1]))
                    cur = e
            elif op == 'curveTo':
                p1, p2, e = a
                for t in (0.2, 0.4, 0.6, 0.8, 1): C[-1].append(tuple((1 - t) ** 3 * cur[i] + 3 * t * (1 - t) ** 2 * p1[i] + 3 * t * t * (1 - t) * p2[i] + t ** 3 * e[i] for i in (0, 1)))
                cur = e
        out = []
        for c_ in C:
            q = [(round(x * k), round(y * k)) for x, y in c_]; q = [p for i, p in enumerate(q) if p != q[i - 1]]
            if len(q) > 2: out.append([v for p in q for v in p])
        G[c] = [round(g.width * k), out]
p = os.path.join(A, 'st', 'glyphs.json.txt'); json.dump(J, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print(os.path.getsize(p), {k: len(v) for k, v in J.items()})

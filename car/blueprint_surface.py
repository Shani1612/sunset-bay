"""python car/blueprint_surface.py: the drawing's lines laid on the body's surface, each cast from the side it was drawn from -> car/blueprint_surface.json (the viewer shows them over the car from any side)."""
import os, json, numpy as np
import shape as S, surf
HERE = os.path.dirname(os.path.abspath(__file__)); V = json.load(open(os.path.join(HERE, 'blueprint_lines.json')))['views']; out = []
SKIP = dict(side=('mirror', 'antenna', 'wheel', 'handle'), top=('mirror', 'antenna'), front=('mirror', 'wheel', 'antenna'), rear=('mirror', 'wheel', 'antenna'))
for v, D, f in (('side', (0, -1., 0), lambda p: [p[0], 1.2, p[1]]), ('top', (0, 0, -1.), lambda p: [p[0], p[1], 1.7]), ('front', (-1., 0, 0), lambda p: [2.6, p[0], p[1]]), ('rear', (1., 0, 0), lambda p: [-2.5, p[0], p[1]])):
    for n, l in V[v]['lines'].items():
        if n.startswith(SKIP[v]): continue
        q = S.dense(np.array(l), .012)
        if len(q) < 2: continue
        P, no = surf.cast(lambda x: S.body(x, False), np.array([f(p) for p in q], float), np.array(D), 2.6, 200); nr = surf.normals(S.body, P); ok = ~no & (nr @ np.array(D) < -.12); P = P + nr * .005
        for k in np.split(np.arange(len(P)), np.flatnonzero(~ok | (np.r_[0, np.linalg.norm(np.diff(P, axis=0), axis=1)] > .06))):
            k = k[ok[k]]
            if len(k) > 1: out += [np.round(P[k], 3).tolist()] + ([np.round(P[k] * [1, -1, 1], 3).tolist()] if v == 'side' else [])
json.dump(out, open(os.path.join(HERE, 'blueprint_surface.json'), 'w'), separators=(',', ':')); print(len(out), 'lines')

"""Sets the systems built in the hatchback's frame into another car. spec.py's 'fit' says where that car has things:
  x  pairs (hatch, car) along the car; between two of them lengths stretch. Round an axle keep both sides of it at the same distance
  y  pairs (x, scale) across the car
  z  a list of (x, [(hatch, car), ...]): heights at that place along the car, in between a mix of the two
Small parts and whole assemblies are carried over unbent (only moved), the floor, pipes, dashboard and linings are bent into place."""
import numpy as np
from spec import C, HATCH
from pts import XF, XR, YF, YR, RW
F = C.get('fit')
if F: X = np.array(F['x'], float); Yk = np.array(F['y'], float); Zk = [(x, np.array(k, float)) for x, k in F['z']]


def line(v, k):
    """Straight between the pairs and beyond them at slope 1."""
    r = np.interp(v, k[:, 0], k[:, 1]); return np.where(v < k[0, 0], k[0, 1] + v - k[0, 0], np.where(v > k[-1, 0], k[-1, 1] + v - k[-1, 0], r))


def fit(p):
    p = np.asarray(p, float); x, y, z = p[..., 0], p[..., 1], p[..., 2]; xs = np.array([q[0] for q in Zk]); Z = np.stack([line(z, k) for _, k in Zk], -1); W = np.stack([np.interp(x, xs, np.eye(len(xs))[i]) for i in range(len(xs))], -1)
    return np.stack([line(x, X), y * np.interp(x, Yk[:, 0], Yk[:, 1]), (Z * W).sum(-1)], -1)


def unfit(p, it=12):
    """The other way (a few rounds of correction; the map is close to a shift)."""
    p = np.asarray(p, float); q = p.copy()
    q[..., 0] = np.interp(p[..., 0], np.r_[X[0, 1] - 1, X[:, 1], X[-1, 1] + 1], np.r_[X[0, 0] - 1, X[:, 0], X[-1, 0] + 1])
    for _ in range(it): q = q + (p - fit(q))
    return q


RIGID = .42                                             # parts smaller than this keep their shape
GROUPS = [('wheel_FL', (1.325, .775, .316)), ('wheel_FR', (1.325, -.775, .316)), ('wheel_RL', (-1.325, .775, .316)), ('wheel_RR', (-1.325, -.775, .316))]


def place(N, engine=('engine', 'drivetrain'), hatch=()):
    """Every node of a system (a list of parts as build.one() makes them) moved into the car."""
    e0 = np.array([1.5, -.05, .40]); E = fit(e0) - e0 + np.array(C['engine'].get('shift', (0, 0, 0))); out = []
    for d in N:
        n = d['name']; V = np.vstack([g[0] for _, g in d['geo']]) if d['geo'] else None; x = dict(d['x']); hub = next((np.array(h) for k, h in GROUPS if n.startswith((k, k.replace('wheel', 'upright') + '/brake', k.replace('wheel', 'upright') + '/caliper', k.replace('wheel', 'upright') + '/pad', k.replace('wheel', 'upright') + '/piston', k.replace('wheel', 'upright') + '/dust', k.replace('wheel', 'upright') + '/bearing', k.replace('wheel', 'upright') + '/handbrake'))), None)
        if hub is not None: mv = np.array([XF, np.sign(hub[1]) * YF, RW] if hub[0] > 0 else [XR, np.sign(hub[1]) * YR, RW]) - hub; f = lambda p, mv=mv: np.asarray(p, float) + mv
        elif d['sys'] in engine and d['root'] == 'engine': f = lambda p: np.asarray(p, float) + E
        elif V is not None and 'a' not in x and np.ptp(V, 0).max() < RIGID: m = (V.min(0) + V.max(0)) / 2; mv = fit(m) - m; f = lambda p, mv=mv: np.asarray(p, float) + mv
        else: f = fit
        for k in 'ab':
            if k in x and not isinstance(x[k], str): x[k] = fit(x[k]) if not (d['sys'] == 'drivetrain' and k == 'a') else np.asarray(x[k], float) + E
        if 'a' in x and 'b' in x and 'arm' not in x and d['geo'] and not isinstance(x['a'], str):      # a rod keeps its thickness: along its own line, from end to end
            a0, b0 = np.array(d['x']['a'], float), np.array(d['x']['b'], float); a1, b1 = x['a'], x['b']; R = frame(b1 - a1) @ frame(b0 - a0).T; k = np.linalg.norm(b1 - a1) / np.linalg.norm(b0 - a0); u = (b0 - a0) / np.linalg.norm(b0 - a0)
            f = lambda p, a0=a0, a1=a1, R=R, k=k, u=u: a1 + ((np.asarray(p, float) - a0) + np.outer((np.asarray(p, float) - a0) @ u, u) * (k - 1)) @ R.T
        out.append(dict(d, pivot=None if d['pivot'] is None else (fit(d['pivot']) if f is fit or (V is None and hub is None and d['root'] != 'engine') else f(np.atleast_2d(d['pivot']))[0]), x=x, geo=[(m, (f(v), nn, t)) for m, (v, nn, t) in d['geo']]))
    return out


def frame(w): w = w / np.linalg.norm(w); h = np.array([1., 0, 0]) if abs(w[0]) < .8 else np.array([0, 1., 0]); u = np.cross(h, w); u /= np.linalg.norm(u); return np.column_stack([u, np.cross(w, u), w])

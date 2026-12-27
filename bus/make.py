"""Builds a bus.   python bus/make.py bus12        -> city/assets/bus/bus12_parts.glb.gz (every part a node of its own)"""
import sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import skin                                              # (sets the path to car/)
import numpy as np, mats
from shell import *
from doors import doors
from cabin import cabin
from under import wheels, under
from buses import ALL
import kit, joint, van, build as car
from materials import M

OUT = os.path.join(HERE, '..', 'city', 'assets', 'bus'); CACHE = os.path.join(HERE, '.cache')


def below(S, d):
    """Nothing of the frame or the axles stands through the floor: a point over it that no wheel box, driver's platform or tail covers goes to the box beside it, or down under the floor's plate."""
    I = S['inside']; W = S['skin']['w'] - .075; fz = S['floor'] - .066; e = .016; D = I['driver']; tail = min([q[2] for q in I['podiums']] + [I['x0']])
    for m, g in d['geo']:
        for v, t, n in g.p:
            up = (v[:, 2] > fz) & (v[:, 2] < 1.4) & (v[:, 0] > tail) & ~((v[:, 0] > D['x0']) & (v[:, 1] > D['wall'])) & (np.abs(v[:, 1]) < S['skin']['w'] - .02)
            q = v[up]; best = np.stack([q[:, 0], q[:, 1], np.full(len(q), fz)], 1); far = np.where(q[:, 2] > S['floor'] + .02, .30, q[:, 2] - fz)
            for x, h, wd, zb in I['wheel_boxes']:
                for sg in (1, -1):
                    c = np.stack([np.clip(q[:, 0], x - h + e, x + h - e), sg * np.maximum(sg * q[:, 1], W - wd + e), np.minimum(q[:, 2], zb - e)], 1); r = np.linalg.norm(c - q, axis=1); k = r < far; best[k] = c[k]; far = np.where(k, r, far)
            v[up] = best


def parts(name, quiet=0):
    S = ALL[name](); BASE = parts.__dict__.setdefault('base', {k: M[k]['c'] for k in ('body_a', 'body_b', 'body_c')})
    for k in BASE: M[k]['c'] = S.get('paint', {}).get(k, BASE[k])            # (the livery's colours, each bus its own)
    b = B(S)
    for f in (shell, signs, roof_units, doors, cabin, wheels, under):
        t = time.time(); (van.van_under if f is under and S.get('van') else f)(b)
        if f is cabin and S.get('van'): van.lean(b)
        if not quiet: print('  %-10s %.1fs' % (f.__name__, time.time() - t), flush=True)
    N = {}
    for n in b.c.order:
        d = dict(b.c.nodes[n]); G = {}
        if d['sys'] in ('chassis', 'axles') and not S.get('van'): below(S, d)
        for m, g in d['geo']: G.setdefault(m, []).append(g)
        d['geo'] = [(m, kit.corners(kit.join(g))) for m, g in G.items()]; d['x'] = {k: (v.tolist() if hasattr(v, 'tolist') else v) for k, v in d['x'].items() if v is not None}; d['out'] = None if d.get('out') is None else np.array(d['out'], float); N[n] = d
    if S.get('joint'): N = joint.split(S, N)
    return S, N


def squeeze(p, out):
    """Plain gzip: smaller than Draco here, and it leaves no hairlines where two colours of a panel meet."""
    import gzip; os.makedirs(OUT, exist_ok=True); d = gzip.compress(open(p, 'rb').read(), 9, mtime=0); open(out, 'wb').write(d); print('%s: %.2f MB' % (os.path.relpath(out), len(d) / 1e6))


def write(S, N, path):
    car.HATCH = False; car.meta = lambda: dict(kind=S['kind'], L=S['L'], track=S['track'], ratio=18, r=S['wheel'][0], floor=S['floor'], prefix=S['prefix'], length=S['length'], artic=S.get('artic'), doors=[dict(n=d['n'], side=d['side'], x0=d['x0'], x1=d['x1']) for d in S['doors']], driver=[S['inside']['driver'][k] for k in 'xyz'])
    car.write(path, N)


if __name__ == '__main__':
    for n in [a for a in sys.argv[1:] if a[0] != '-']:
        S, N = parts(n); os.makedirs(CACHE, exist_ok=True); p = os.path.join(CACHE, n + '.glb'); write(S, N, p)
        if '--raw' not in sys.argv:
            squeeze(p, os.path.join(OUT, n + '_parts.glb.gz'))

"""An articulated bus: built in one length, then cut at its joint. Everything behind it goes to <bus>_rear_section (it turns about the joint; its axle hangs on it, its body on
<bus>_rear_chassis, which kneels with the front one); between the two the bellows, one node whose points the rig bends (bus_rig.js)."""
import numpy as np
from kit import *
import kit


def cut(v, n, t, x, sg):
    """The part of a surface on one side of the plane x (sg 1: in front), cut exactly along it."""
    d = (v[:, 0] - x) * sg; k = d[t] >= 0; c = k.sum(1); keep = t[c == 3]; V, N_, T = [v], [n], [keep]; m = len(v)
    for a in (1, 2):
        q = t[c == a]; kq = k[c == a]
        if not len(q): continue
        lone = np.argmax(kq if a == 1 else ~kq, 1); i = np.arange(len(q)); A, B, C = q[i, lone], q[i, (lone + 1) % 3], q[i, (lone + 2) % 3]
        def mid(p, r): s = d[p] / (d[p] - d[r]); s = s[:, None]; return v[p] + (v[r] - v[p]) * s, n[p] + (n[r] - n[p]) * s
        (p1, n1), (p2, n2) = mid(A, B), mid(A, C); V += [p1, p2]; N_ += [n1, n2]; I1 = m + i; I2 = I1 + len(q); m += 2 * len(q); T += [np.column_stack([A, I1, I2])] if a == 1 else [np.column_stack([B, C, I2]), np.column_stack([B, I2, I1])]
    v, n, t = np.vstack(V), np.vstack(N_), np.vstack(T)
    if not len(t): return None
    u, j = np.unique(t.ravel(), return_inverse=True); return v[u], n[u], j.reshape(-1, 3)


def split(S, N):
    J = S['joint']; p = S['prefix'] + '_'; X, a, c = J['x'], J['a'], J['c']; root = {'car', p + 'body', p + 'chassis'}; new = {}; side = {}; to = {'car': p + 'rear_section', p + 'body': p + 'rear_body', p + 'chassis': p + 'rear_chassis'}
    base = dict(geo=[], sys='chassis', x={}, out=None)
    for n, d in N.items():
        if n in root: new[n] = d; continue
        if d['parent'] not in root: side[n] = side.get(d['parent'], 1); new[n] = d; continue
        if not d['geo']: side[n] = 1 if d['pivot'][0] > X else -1; back = side[n] < 0; new[n] = dict(d, parent=to[d['parent']]) if back else d; continue
        lo = min(g[1][0][:, 0].min() for g in d['geo']); hi = max(g[1][0][:, 0].max() for g in d['geo'])
        if lo >= a: side[n] = 1; new[n] = d
        elif hi <= c: side[n] = -1; new[n] = dict(d, parent=to[d['parent']])
        else:
            if any(k in d['x'] for k in ('a', 'hinge', 'face')): raise ValueError(n + ' stands in the joint')
            for sg, x, nm in ((1, a, n), (-1, c, n + '_rear')):
                g = [(m, q) for m, q in ((m, cut(*g, x, sg)) for m, g in d['geo']) if q is not None]
                if g: v = np.vstack([q[0] for _, q in g]); new[nm] = dict(d, geo=g, pivot=(v.min(0) + v.max(0)) / 2, parent=d['parent'] if sg > 0 else to[d['parent']], x=dict(d['x'])); side[nm] = sg
    for n, d in new.items():
        if side.get(n) == -1: d['x'] = {k: (p + 'rear_chassis' if v == p + 'chassis' and k in ('ap', 'bp') else v) for k, v in d['x'].items()}
    R = {}
    for n, d in new.items():
        R[n] = d
        if n == p + 'body':
            R[p + 'rear_section'] = dict(base, name=p + 'rear_section', parent='car', pivot=np.array([X, 0, 0.]), x=dict(bend=1)); R[p + 'rear_chassis'] = dict(base, name=p + 'rear_chassis', parent=p + 'rear_section', pivot=np.zeros(3), x={}); R[p + 'rear_body'] = dict(base, name=p + 'rear_body', parent=p + 'rear_chassis', pivot=np.zeros(3), sys='body', x={})
    def add(n, geo, parent, sys, out=None, pivot=None, **x):
        G = {}
        for m, g in geo: G.setdefault(m, []).append(g)
        R[p + n] = dict(name=p + n, geo=[(m, kit.corners(kit.join(g))) for m, g in G.items()], parent=p + parent, sys=sys, out=None if out is None else np.array(out, float), pivot=np.array(pivot, float), x=x)
    sec, _ = section(J); W = J['w']
    g, g2 = bellows(J); add('bellows', [('bellows', g), ('bellows_dk', g2)], 'body', 'body', (0, 0, .6), (X, 0, 0), bellow=[a - .02 - X, c + .02 - X])
    ring = lambda x, t: [('frame', ext(outline(sec, .012), t, .004, holes=[outline(sec, -.075)[::1]], axis='x').at(x, 0, 0))]
    add('bellows_frame_front', ring(a - .035, .07), 'body', 'body', (.25, 0, .6), (a, 0, 1.4)); add('bellows_frame_rear', ring(c - .035, .07), 'rear_body', 'body', (-.25, 0, .6), (c, 0, 1.4))
    # the joint itself: a round table in the floor, a bearing under it, the two arms
    fl = S['floor']; add('turntable', [('vinyl', cyl(1.02, .03, .004, 56).at(X, 0, fl - .025)), ('step_edge', lathe([(1.02, 0), (1.045, 0), (1.045, .012), (1.02, .012)][::-1], 56).at(X, 0, fl - .004))], 'chassis', 'interior', (0, 0, -.2), (X, 0, fl))
    add('joint_bearing', [('cast_iron', lathe([(.20, 0), (.42, 0), (.42, .05), (.20, .05)][::-1], 48).at(X, 0, fl - .078))], 'chassis', 'chassis', (0, 0, -.5), (X, 0, fl - .1)); add('joint_arm_front', [('steel_black', box(a - X + .15, .70, .022, .004).at((a + X) / 2 + .10, 0, fl - .040))], 'chassis', 'chassis', (.3, 0, -.6), (a, 0, fl - .1)); add('joint_arm_rear', [('steel_black', box(X - c + .15, .60, .022, .004).at((c + X) / 2 - .10, 0, fl - .064))], 'rear_chassis', 'chassis', (-.3, 0, -.6), (c, 0, fl - .1))
    for sg, sd in ((1, 'left'), (-1, 'right')):
        add('joint_floor_%s' % sd, [('vinyl', box(a - c - .16, .24, .02, .003).at(X, sg * (W - .22), fl - .03))], 'chassis', 'interior', (0, sg * .2, -.2), (X, sg, fl))
        for x_, nm, par in ((a + .10, 'front', 'body'), (c - .10, 'rear', 'rear_body')): add('joint_rail_%s_%s' % (nm, sd), [('pole', tube(bend([(x_, sg * (W - .10), fl + .55), (x_, sg * (W - .34), fl + .55), (x_, sg * (W - .34), fl + 1.0), (x_, sg * (W - .10), fl + 1.0)], .06, 5), .0165, 10))], par, 'interior', (0, sg * .2, .3), (x_, sg, fl + .8))
    return R


def section(J, k=7, m=5):
    W, z0, z1 = J['w'], J['z0'], J['z1']; r = .16
    sec = np.vstack([[(W - r + r * np.cos(t), z1 - r + r * np.sin(t)) for t in np.linspace(0, np.pi / 2, k)], [(-W + r - r * np.sin(t), z1 - r + r * np.cos(t)) for t in np.linspace(0, np.pi / 2, k)], [(-W, z) for z in np.linspace(z1 - r - .3, z0 + .1, m)], [(-W + .07, z0)], [(y, z0) for y in np.linspace(-W + .4, W - .4, m)], [(W - .07, z0)], [(W, z) for z in np.linspace(z0 + .1, z1 - r - .3, m)]])
    d = np.roll(sec, -1, 0) - np.roll(sec, 1, 0); nn = np.column_stack([d[:, 1], -d[:, 0]]); return sec, nn / np.linalg.norm(nn, axis=1, keepdims=True)


def bellows(J, folds=None, k=7, m=5):
    """The cloth in its folds over the whole section, and its dark inner side."""
    a, c, z0, z1 = J['a'], J['c'], J['z0'], J['z1']; n = folds or J['folds']; sec, nn = section(J, k, m); m = len(sec); x = np.linspace(a - .02, c + .02, 4 * n + 1); o = np.array([0, .040, .052, .040])[np.arange(len(x)) % 4] - .046
    if folds: x = x[::2]; o = o[::2]
    V = np.vstack([np.column_stack([np.full(m, xx), sec + nn * oo]) for xx, oo in zip(x, o)]); i, j = np.meshgrid(np.arange(len(x) - 1), np.arange(m), indexing='ij'); i, j = i.ravel(), j.ravel(); k = (j + 1) % m; T = np.vstack([np.column_stack([i * m + j, i * m + k, (i + 1) * m + j]), np.column_stack([i * m + k, (i + 1) * m + k, (i + 1) * m + j])])
    e = V[T]; g = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); cen = e.mean(1) - [0, 0, (z0 + z1) / 2]; cen[:, 0] = 0
    if ((g * cen).sum(1) > 0).mean() < .5: T = T[:, ::-1]
    V2 = V - np.column_stack([np.zeros(len(V)), np.tile(nn * .012, (len(x), 1))]); return Geo(V, T), Geo(V2, T[:, ::-1])


def outline(sec, d):
    from shapely.geometry import Polygon
    q = Polygon(sec).buffer(d, join_style=1); return np.array(q.exterior.coords)[:-1]

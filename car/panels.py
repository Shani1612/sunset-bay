"""Cuts the outer surface into panels: gaps of 3.5 mm with rolled edges, holes for glass, lamps and grilles.
get() -> {(panel, feature): (v, n, t, edge)} for the left half (y >= 0), kept in car/.cache until the shape changes.
panel: shell roof hood fender FD RD gate spoiler fbump rbump sill fuel; feature: '' or one of FEATURES."""
import os, pickle, hashlib, numpy as np
import surf, shape as S
from surf import poly_sd, split, weld, compact, normals, rolled, _chunks
HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(HERE, '.cache')
G2 = .00175                                             # half the gap
RI = .0014                                              # the edge's radius
ROLL = [(0, 0), (.0007, .0002), (.0012, .0007), (.0014, .0015), (.0014, .014)]
ij = lambda Q, i, j: (lambda P: poly_sd(Q, P[:, [i, j]]))


def arch(P): return np.maximum(np.minimum(np.hypot(P[:, 0] - S.XF, P[:, 2] - S.AZ), np.hypot(P[:, 0] - S.XR, P[:, 2] - S.AZ)) - S.ARCH, .55 - P[:, 1])


# name, phi, where(P, n), half gap; the first one that holds a point wins
_F = surf.fair([(.0, .81), (.285, .775), (.60, .825), (.850, .810), (.920, .79), (.945, .86), (.994, .911), (1.038, .944), (1.06, 1.0), (1.2, 1.6)], .008)                   # the wing's rear edge, hidden behind the door, and its tip at the pillar
_seam = lambda Q, z: Q[0, 0] + (z - Q[0, 1]) * (Q[1, 0] - Q[0, 0]) / (Q[1, 1] - Q[0, 1])           # the bumpers' seams, as drawn
PANELS = [
    ('under', lambda P: P[:, 2] - S.under(P[:, 0]) - .010, lambda P, n: P[:, 2] < .36, 0),
    ('arch', arch, lambda P, n: P[:, 1] > .5, 0),
    ('hood', lambda P: np.maximum(ij(S.HOOD, 0, 1)(P), .60 - P[:, 2]), lambda P, n: (P[:, 0] > .8) & (P[:, 2] > .6), G2),
    ('FD', ij(S.FD, 0, 2), lambda P, n: (P[:, 1] > .45) & (np.abs(P[:, 0] - .264) < .66), G2),
    ('RD', ij(S.RD, 0, 2), lambda P, n: (P[:, 1] > .45) & (np.abs(P[:, 0] + .73) < .56), G2),
    ('fuel', ij(S.FUEL, 0, 2), lambda P, n: (P[:, 1] > .5) & (np.abs(P[:, 0] + 1.352) < .15), .0013),
    ('spoiler', S.spoiler, lambda P, n: (P[:, 0] < -1.2) & (P[:, 2] > 1.15), .0012),
    ('gate', S.gate, lambda P, n: P[:, 0] < -1.2, G2),
    ('fbump', lambda P: np.maximum(_seam(S.FENDER, P[:, 2]) - P[:, 0], P[:, 2] - .85), lambda P, n: P[:, 0] > 1.25, .0014),
    ('rbump', lambda P: np.maximum.reduce([P[:, 0] - _seam(S.QUARTER, P[:, 2]), P[:, 2] - .90, -np.where(P[:, 2] > .76, poly_sd(S.TAIL, np.column_stack([P @ S.TU, P[:, 2]])), 9.)]), lambda P, n: P[:, 0] < -1.25, .0014),
    ('sill', lambda P: np.maximum(P[:, 2] - .257 + .0295 * P[:, 0], np.abs(P[:, 0]) - 1.2), lambda P, n: P[:, 2] < .33, .0010),
    ('fender', lambda P: _F(P[:, 2]) - P[:, 0], lambda P, n: P[:, 0] > .6, G2),
    ('roof', lambda P: np.maximum(ij(S.ROOF, 0, 1)(P), 1.20 - P[:, 2]), lambda P, n: (P[:, 2] > 1.20) & (n[:, 2] > .3), .0045)]
side = lambda P, n: (P[:, 1] > .45) & (P[:, 2] > .88)
FEATURES = [
    ('wglass', lambda P: ij(S.WIND, 1, 2)(P), lambda P, n: (P[:, 0] > .25) & (P[:, 2] > .95) & (n[:, 0] > .2), .0014),
    ('rglass', S.rear_glass, lambda P, n: (P[:, 0] < -1.25) & (P[:, 2] > .98), .0014),
    ('GF', ij(S.GF, 0, 2), side, .0008), ('GR', ij(S.GR, 0, 2), side, .0008), ('GQ', ij(S.GQ, 0, 2), side, .0008),
    ('trim', ij(S.DLO, 0, 2), side, .0006),
    ('head', lambda P: poly_sd(S.HEAD, np.column_stack([P @ S.HU, P[:, 2]])), lambda P, n: (P[:, 0] > 1.50) & (n @ S.HD > -.1), .0018),
    ('tail', lambda P: poly_sd(S.TAIL, np.column_stack([P @ S.TU, P[:, 2]])), lambda P, n: (P[:, 0] < -1.45) & (P[:, 2] > .7) & (n @ S.TD > -.1), .0018),
    ('ugrille', ij(S.UGR, 1, 2), lambda P, n: P[:, 0] > 1.8, 0), ('mouth', ij(S.MOUTH, 1, 2), lambda P, n: P[:, 0] > 1.8, 0),
    ('fog', ij(S.FOG, 1, 2), lambda P, n: P[:, 0] > 1.6, 0),
    ('valance', lambda P: np.where(P[:, 0] > 0, P[:, 2] - .226 - .02 * surf.sstep(.55, .75, P[:, 1]), poly_sd(S.VALANCE, P[:, 1:])), lambda P, n: (np.abs(P[:, 0]) > 1.6) & (P[:, 2] < .62), .0006),
    ('cowl', lambda P: np.maximum(ij(S.COWL, 0, 1)(P), -ij(S.HOOD, 0, 1)(P)), lambda P, n: (P[:, 0] > .6) & (P[:, 0] < 1.40) & (P[:, 2] > .85), 0)]
WHOLE = ('head', 'wglass', 'ugrille', 'mouth', 'fog', 'cowl', 'GQ')                       # features that the panels' cuts don't cross


def nm0(F, v): g = np.column_stack([_chunks(F, v + d, 40000) - _chunks(F, v - d, 40000) for d in np.eye(3) * .0012]); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


_fair = []
def nm(F, v):
    """The skin's normals, evened out (fair.py)."""
    if F is not S.body: return nm0(F, v)
    if not _fair: import fair; _fair.append(fair.Fair(S.body, (-2.18, 0, .10), (2.29, .95, 1.50), os.path.join(CACHE, 'fair.pkl'), hashlib.md5(b''.join(open(os.path.join(HERE, q), 'rb').read() for q in ('shape.py', 'lines.py', 'fair.py'))).hexdigest()))
    return _fair[0](v)


def cut(h=.0085):
    F = S.body; v, t = surf.mesh(F, (-2.18, -.03, .10), (2.29, .95, 1.50), h); tag = np.zeros(len(t), int); v[np.abs(v[:, 1]) < 2e-4, 1] = 0
    v, t, tag, s = split(v, t, tag, v[:, 1] + 0.); t = t[s > 0]; v, t, _ = compact(v, t); v[:, 1] = np.maximum(v[:, 1], 0); tag = np.zeros(len(t), int)
    n = nm0(F, v)                                        # (normals only for the points each cut adds)
    for name, phi, where, g in PANELS + FEATURES:
        for l in ([0., RI] if g == 0 else [-g - RI, -g, g, g + RI] + []):
            if len(n) < len(v): n = np.vstack([n, nm0(F, v[len(n):])])
            w = where(v, n); ph = np.full(len(v), 9.); ph[w] = _chunks(phi, v[w], 20000) - l; ph[np.abs(ph) < 2e-6] = 2e-6; v, t, tag, _ = split(v, t, tag, ph, w[t].all(1))
    v, t, tag = weld(v, t, tag, eps=2e-6); n = nm(F, v); c = v[t].mean(1); nc = n[t].mean(1); res = {}
    def label(L):
        lab = np.full(len(t), -1); st = np.zeros(len(t), bool); ro = np.zeros(len(t), int)
        for i, (name, phi, where, g) in enumerate(L):
            w = where(c, nc); ph = np.full(len(c), 9.); ph[w] = _chunks(phi, c[w], 20000); free = (lab < 0) & ~st; hit = free & (ph < g); s_ = hit & (ph > -g); lab[hit] = i; st |= s_
            ro |= free & (ph > g) & (ph < g + RI); 
            if g: ro |= hit & (ph < -g) & (ph > -g - RI)
        return lab, st, ro.astype(bool)
    A, sa, ra = label(FEATURES); B, sb, rb = label(PANELS); whole = np.isin(A, [i for i, f in enumerate(FEATURES) if f[0] in WHOLE]) & ~sa
    sb &= ~whole; rb &= ~whole; pn = [p[0] for p in PANELS]; fn = [f[0] for f in FEATURES]
    # the fuel door is on the right only: on the left its cut is closed again
    fu = pn.index('fuel'); near = np.abs(poly_sd(S.FUEL, c[:, [0, 2]])) < .004; near &= (c[:, 1] > .5) & (B != pn.index('RD')); inside = B == fu
    ok = ~(sa | sb | ra | rb); left = ok | ((near | inside) & ~sa & ~ra)
    for b in list(range(len(pn))) + [-1]:
        if b >= 0 and pn[b] in ('under', 'arch'): continue
        for a in list(range(len(fn))) + [-1]:
            if a >= 0 and fn[a] in WHOLE: continue
            m = ok & (B == b) & (A == a)
            if m.sum() > 6: res[(pn[b] if b >= 0 else 'shell', fn[a] if a >= 0 else '')] = take(v, n, t[m])
    for a, f in enumerate(fn):
        if f in WHOLE: res[('', f)] = take(v, n, t[(A == a) & ok])
    m = left & (A == -1) & ((B == -1) | inside | near); res[('shell_left', '')] = take(v, n, t[m]); return res


def take(v, n, t, keep=.36):
    a, t, u = compact(v, t); n = n[u]
    if len(t) > 3000:                                       # thinner where it is flat; the edges stay as cut
        import pyfqmr
        s = pyfqmr.Simplify(); s.setMesh(a, t.astype(np.int32)); s.simplify_mesh(target_count=int(len(t) * keep), aggressiveness=3, preserve_border=True, verbose=False); a, t, _ = s.getMesh(); a = np.asarray(a, float); t = np.asarray(t, int); m = np.abs(a[:, 1]) < 1e-5; b = np.unique(surf.boundary(t)); q = surf.project(S.body, a, 1); q[b] = a[b]; q[m, 1] = 0; a = q; n = nm(S.body, a); n[m, 1] = 0
    return a, n, t


def get():
    k = hashlib.md5(b''.join(open(os.path.join(HERE, f), 'rb').read() for f in ('shape.py', 'panels.py', 'surf.py', 'lines.py', 'blueprint_lines.json'))).hexdigest(); p = os.path.join(CACHE, 'panels.pkl')
    if os.path.exists(p):
        d = pickle.load(open(p, 'rb'))
        if d['k'] == k: return d['r']
    r = cut(); os.makedirs(CACHE, exist_ok=True); pickle.dump(dict(k=k, r=r), open(p, 'wb')); return r


if __name__ == '__main__':
    import time; q = time.time(); r = get(); print('panels: %d pieces, %d triangles, %.1f s' % (len(r), sum(len(x[2]) for x in r.values()), time.time() - q)); print({k: len(x[2]) for k, x in r.items()})

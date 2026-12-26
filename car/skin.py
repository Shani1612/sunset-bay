"""Helpers shared by the body, doors, glass and lamps: pieces of the cut surface, and points cast onto it."""
from kit import *
import panels as P, shape as S
mid = lambda q: np.abs(q[:, 1]) < 1e-5
OUT = {'roof': (0, 0, .75), 'hood': (.25, 0, .95), 'fbump': (.75, 0, 0), 'rbump': (-.75, 0, 0), 'gate': (-.75, 0, .35)}
R = None


def piece(p, f=''):
    global R
    if R is None: R = P.get()
    return R[(p, f)]
def skin(q, rings=P.ROLL, off=0.): v, n, t = q; a, b, d = surf.rolled(v - n * off, n, t, rings, mid); return Geo(a, d, b)
def back(q, d=.0016):
    """The panel's inner face, set in by d (a number or a function of the points)."""
    v, n, t = q; return Geo(v - n * np.reshape(d(v), (-1, 1)), t[:, ::-1]) if callable(d) else Geo(v - n * d, t[:, ::-1], -n)
def tint(g, phi):
    """In two: below the window line it is the car's colour, above it the lining's black."""
    r = ([], [])
    for v, t, n in g.p:
        s = phi(v[t].mean(1)) < 0
        for k, m in ((0, ~s), (1, s)): m.any() and r[k].append((v, t[m], n))
    return tuple(Geo.of(q) for q in r)
ABOVE = lambda v: .94 - v[:, 2]           # over the window line the inside of the shell is black: that is what one sees through the glass
def whole(g): return join([g, g.flip()])
def on(O, D, back=0., far=1.6, n=80, F=None):
    D = np.array(D, float); p, _ = surf.cast(F or (lambda q: S.body(q, False)), np.atleast_2d(np.asarray(O, float)), D, far, n); return p + D * back
def front(yz, b=0.): yz = np.atleast_2d(yz); return on(np.column_stack([np.full(len(yz), 2.5), yz]), (-1, 0, 0), b, 2.6, 150)
def rear(yz, b=0.): yz = np.atleast_2d(yz); return on(np.column_stack([np.full(len(yz), -2.5), yz]), (1, 0, 0), b, 2.0, 120)
def side(xz, b=0.): xz = np.atleast_2d(xz); return on(np.column_stack([xz[:, 0], np.full(len(xz), 1.2), xz[:, 1]]), (0, -1, 0), b, 1.0)
def over(xy, b=0.): xy = np.atleast_2d(xy); return on(np.column_stack([xy, np.full(len(xy), 1.8)]), (0, 0, -1), b, 1.4)
def diag(U, D, uz, b=0.): uz = np.atleast_2d(uz); return on(U * uz[:, :1] + np.array([0, 0, 1.]) * uz[:, 1:] + D * 2.7, -D, b, 2.0, 120)
def ring(Q, n, d=0.):
    """n points evenly along a closed outline moved in by d."""
    q = np.vstack([Q, Q[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; k = np.r_[True, np.diff(s) > 1e-9]; u = np.linspace(0, s[-1], n, endpoint=False); p = np.column_stack([np.interp(u, s[k], q[k][:, i]) for i in (0, 1)])
    if d:
        a = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)); e = np.roll(p, -1, 0) - np.roll(p, 1, 0); e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); p = p + np.column_stack([-e[:, 1], e[:, 0]]) * d * np.sign(a)
    return p
def trimmed(F, lo, hi, h, cut, keep=.3):
    """A solid with everything where cut > 0 taken off clean (the cut is left open)."""
    v, t = surf.mesh(F, lo, hi, h, 3); p = cut(v); p = np.where(np.abs(p) < 1e-6, 1e-6, p); v, t, _, s = surf.split(v, t, np.zeros(len(t), int), p); v, t, _ = surf.compact(v, t[s < 0]); return thin(v, t, F, keep)
def band(Q, d, a, b, n=240, at=None):
    """A strip along an outline (moved in by d) from depth a to depth b under the car's side: it closes the cut edge of a pressing."""
    r = ring(Q, n, d); u, w = (at or side)(r, a), (at or side)(r, b); i = np.arange(n); j = (i + 1) % n; t = np.vstack([np.column_stack([i, j, j + n]), np.column_stack([i, j + n, i + n])]); return whole(Geo(np.vstack([u, w]), t))
def flat(p, w, up, cl=False): return sweep(p, w, cl, up=up)
def poly(Q): return lambda i, j: (lambda q: poly_sd(Q, q[:, [i, j]]))

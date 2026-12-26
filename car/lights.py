"""Lamps with depth: a clear cover, a dark housing, reflectors, projector lens, bulbs and light guides."""
from skin import *
from lines import L as L_
Z = np.array([0, 0, 1.])


def cover(q, off=.0004, t=.0028): v, n, f = q; a, b, d = surf.rolled(v - n * off, n, f, [(0, 0), (.0006, .0005), (.0006, .012)], mid); return Geo(a, d, b)
def tub(Q, U, D, d0, d1, w, part=None):
    """The housing behind a lamp: a dish as deep as d0 + d1, its walls within w of the outline; part(points) < 0 keeps one side of a split lamp."""
    dep = lambda u, z: diag(U, D, np.column_stack([u, z])) @ D; sd = lambda u, z: poly_sd(Q, np.column_stack([u, z])) if part is None else np.maximum(poly_sd(Q, np.column_stack([u, z])), part(diag(U, D, np.column_stack([u, z]))))
    f = lambda u, z: dep(u, z) - d0 - d1 * sstep(0, w, -sd(u, z)); g = sheet(f, Q[:, 0].min() - .004, Q[:, 0].max() + .004, Q[:, 1].min() - .004, Q[:, 1].max() + .004, .0042, [], lambda u, z: sd(u, z) + .0004, .0016, .6); return g._map(np.column_stack([U, Z, D]))
def aimed(g, p, D): return g.aim(p, np.array(p) + D)
def two(c, name, geo, mat, parent, out, sys='lights'):
    for s, k in (('L', 1), ('R', -1)): c.add(name.replace('#', s), geo if k > 0 else geo.flip(), mat.replace('#', s), parent.replace('#', s), sys, None if out is None else (out[0], k * out[1], out[2]))


def span(Q):
    """The outline's lower and upper edge over its length."""
    u = np.linspace(Q[:, 0].min() + .002, Q[:, 0].max() - .002, 240); a, b = Q, np.roll(Q, -1, 0); lo, hi = [], []
    for x in u: m = ((a[:, 0] - x) * (b[:, 0] - x) <= 0) & (a[:, 0] != b[:, 0]); z = a[m, 1] + (b[m, 1] - a[m, 1]) * (x - a[m, 0]) / (b[m, 0] - a[m, 0]); lo.append(z.min()); hi.append(z.max())
    return (lambda x: np.interp(x, u, lo)), (lambda x: np.interp(x, u, hi))


def lamps(c):
    """The lamps' own parts, as hatch_lamp.py describes them; the tail lamps in two pieces, on the body and on the tailgate."""
    import lamps as LP, hatch_lamp as X; BF = lambda q: S.body(q, False)
    LP.make(c, BF, piece('', 'head'), 'headlamp_#/', 'car', (.55, .12, .15), 'front', X.FRONT); LP.make(c, BF, piece('shell', 'tail'), 'taillamp_#/', 'car', (-.55, .35, .15), 'rear', X.REAR); LP.make(c, BF, piece('gate', 'tail'), 'taillamp_gate_#/', 'body/tailgate', (-.95, .05, .35), 'rear', X.GATE)


def build(c):
    lamps(c)
    # fog lamps
    p = front([[.588, .318]], .022)[0]; d = np.array([.95, .30, 0]) / np.hypot(.95, .30); two(c, 'foglamp_#/lens', aimed(lathe([(.029, 0), (.029, .004), (.022, .008), (0, .0095)], 36), p, d), 'lens', 'body/bumper_front', (.95, .15, -.05)); two(c, 'foglamp_#/reflector', aimed(lathe([(0, -.020), (.015, -.016), (.0275, .0), (.0285, .001)], 36), p, d) + aimed(lathe([(.029, -.010), (.032, -.006), (.033, .004), (.0305, .006), (.029, .003)], 36), p, d), 'reflector', 'foglamp_#/lens', (.85, .14, -.05)); two(c, 'foglamp_#/lamp', aimed(cyl(.010, .004, .001, 20), p - d * .012, d), 'L_drl', 'foglamp_#/lens', (.88, .14, -.05))
    # reflectors low on the bumper, the high brake lamp under the spoiler, plate lamps, the cabin lamp is inside
    g = L_('rear', 'reflector'); g = g[(g[:, 1] > .325) & (g[:, 1] < .52)]; two(c, 'reflector_#', sweep(rear(g[np.argsort(g[:, 1])] - [.010, 0], .0005), rrect(.005, .020, .002), up=np.array([0, 1., 0])), 'reflex_red', 'body/bumper_rear', (-.95, .1, 0)); y = np.linspace(-.15, .15, 20); c.add('brake_lamp_high', sweep(rear(np.column_stack([y, 1.337 + 0 * y]), .001), rrect(.006, .009, .002), up=Z), 'L_brake', 'body/spoiler', 'lights', (-1.0, 0, .62))
    x = rear([[0, .535]])[0][0]; c.add('body/plate_lamp_bar', box(.022, .34, .013, .004, (x - .005, 0, .537)), 'plastic_sm', 'body/bumper_rear', 'body', (-.98, 0, .30)); c.add('plate_lamp_L', join([box(.012, .030, .003, .001, (x - .007, k * .13, .5295)) for k in (1, -1)]), 'L_plate', 'body/bumper_rear', 'lights', (-1.0, .05, .30))

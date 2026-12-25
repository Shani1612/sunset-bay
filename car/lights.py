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


def build(c):
    # --- head lamps: the main beam where it is drawn, the high beam inward of it, the day light along the lower edge
    U, D = S.HU, S.HD; q = piece('', 'head'); phi = lambda v: poly_sd(S.HEAD, np.column_stack([v @ U, v[:, 2]])); H = 'headlamp_#/'; o = lambda a: (.55 + a, .12 + a * .5, .15); two(c, H + 'housing', tub(S.HEAD, U, D, .008, .060, .017), 'housing', 'car', o(0)); two(c, H + 'lens', cover(q), 'lens', H + 'housing', o(.55)); L = lambda u, z, b: diag(U, D, [[u, z]], b)[0]
    z0, z1 = span(S.HEAD); F = np.array([1., 0, 0]); ua, ub = S.HEAD[:, 0].min(), S.HEAD[:, 0].max(); m = front([[.690, .678]])[0]; u1 = m @ U; u2 = front([[.555, .674]])[0] @ U
    p = L(u1, (z0(u1) + z1(u1)) / 2 + .004, .046); r = .0260; a = np.linspace(0, np.pi / 2, 12); two(c, H + 'projector', aimed(lathe([(r * np.sin(q_), .017 * np.cos(q_)) for q_ in a][::-1] + [(0, .017)], 40), p, F), 'bulb', H + 'housing', o(.30)); two(c, H + 'projector_ring', aimed(lathe([(r + .009, -.022), (r + .0085, -.002), (r + .006, .006), (r + .002, .004), (r, -.002), (r, -.022)], 44), p, F), 'chrome', H + 'housing', o(.24)); two(c, H + 'low_beam', aimed(cyl(.0245, .003, .001, 32), p - F * .010, F), 'L_low', H + 'housing', o(.18)); P1 = p
    p = L(u2, (z0(u2) + z1(u2)) / 2, .044); R1 = min(.0285, (z1(u2) - z0(u2)) / 2 - .006); par = [(R_, .55 * R_ ** 2 / .026 - .020) for R_ in np.linspace(.005, R1, 14)]; two(c, H + 'high_reflector', aimed(lathe(par, 44), p, F) + aimed(lathe([(R1, par[-1][1]), (R1 + .0015, par[-1][1] + .001), (R1 + .002, par[-1][1] - .012)][::-1], 44), p, F), 'reflector', H + 'housing', o(.24)); two(c, H + 'high_reflector', aimed(lathe(par[::-1], 44), p, F), 'reflector', 'car', None); two(c, H + 'high_beam', aimed(lathe([(.0058, -.020), (.0058, -.004), (.0045, .001), (0, .003)], 18), p, F), 'L_high', H + 'housing', o(.28))
    u = np.linspace(ua + .075, u1 - .045, 60); two(c, H + 'drl', tube(diag(U, D, np.column_stack([u, z0(u) + .010]), .014), .0046, 10), 'L_drl', H + 'housing', o(.40)); k = np.linspace(u1 + .055, ub - .060, 26); two(c, H + 'drl', tube(diag(U, D, np.column_stack([k, z0(k) + .014]), .014), .0046, 10), 'L_drl', 'car', None)
    u = np.linspace(u1 + .045, ub - .055, 26); two(c, H + 'indicator', sweep(diag(U, D, np.column_stack([u, z1(u) - .016]), .022), rrect(.005, .010, .002), up=Z), 'L_ind#', H + 'housing', o(.36)); u = np.linspace(ua + .10, u1 - .02, 40); two(c, H + 'bezel', join([sweep(diag(U, D, np.column_stack([u, z1(u) - .008 - .0030 * k]), .020 + .007 * k), rrect(.006, .0012, .0004, 2), up=Z) for k in range(4)]), 'satin', H + 'housing', o(.32))
    two(c, H + 'socket', aimed(cyl(.030, .045, .004, 28), P1 - F * .065, F) + aimed(cyl(.022, .030, .004, 28), p - F * .060, F), 'nylon', H + 'housing', (.35, .10, .12))
    # fog lamps
    p = front([[.588, .318]], .022)[0]; d = np.array([.95, .30, 0]) / np.hypot(.95, .30); two(c, 'foglamp_#/lens', aimed(lathe([(.029, 0), (.029, .004), (.022, .008), (0, .0095)], 36), p, d), 'lens', 'body/bumper_front', (.95, .15, -.05)); two(c, 'foglamp_#/reflector', aimed(lathe([(0, -.020), (.015, -.016), (.0275, .0), (.0285, .001)], 36), p, d) + aimed(lathe([(.029, -.010), (.032, -.006), (.033, .004), (.0305, .006), (.029, .003)], 36), p, d), 'reflector', 'foglamp_#/lens', (.85, .14, -.05)); two(c, 'foglamp_#/lamp', aimed(cyl(.010, .004, .001, 20), p - d * .012, d), 'L_drl', 'foglamp_#/lens', (.88, .14, -.05))
    # --- tail lamps, in two pieces: on the body and on the tailgate
    U, D = S.TU, S.TD; phi = lambda v: poly_sd(S.TAIL, np.column_stack([v @ U, v[:, 2]])); lo_, up_ = span(S.TAIL); ta, tb = S.TAIL[:, 0].min(), S.TAIL[:, 0].max(); u = np.linspace(ta + .02, tb - .02, 200); w = diag(U, D, np.column_stack([u, (up_(u) + lo_(u)) / 2])); yg = np.interp(w[:, 2], [.80, .847, .89, .948, 1.0], [.588, .590, .606, .620, .620]); us = u[np.argmin(np.abs(w[:, 1] - yg))]
    for part, pr, ow, side_ in (('taillamp_#/', 'car', (-.55, .35, .15), lambda k: k > us + .014), ('taillamp_gate_#/', 'body/tailgate', (-.95, .05, .35), lambda k: k < us - .014)):
        q = piece('shell' if side_(0) else 'gate', 'tail'); h = np.array(ow); two(c, part + 'housing', tub(S.TAIL, U, D, .007, .034, .013, (lambda v: .0025 - S.gate(v)) if side_(0) else (lambda v: S.gate(v) + .0025)), 'housing', pr, tuple(h)); two(c, part + 'lens', cover(q), 'lens_red', part + 'housing', tuple(h + (-.40, .15, 0)))
        k = u[side_(u)]; e = .013; n = len(k); g = tube(diag(U, D, np.column_stack([k, up_(k) - e]), .012), .0042, 9) + tube(diag(U, D, np.column_stack([k, lo_(k) + e]), .012)[(up_(k) - lo_(k)) > 2.4 * e], .0042, 9); two(c, part + 'tail', g, 'L_tail', part + 'housing', tuple(h + (-.25, .1, 0)))
        if side_(0):
            m = np.linspace(us + .040, tb - .110, 6); two(c, part + 'brake', join([sweep(diag(U, D, [[a_ - .006, lo_(a_) + .026], [a_ + .006, (up_(a_) + lo_(a_)) / 2 + .014]], .020), rrect(.012, .007, .003), up=D) for a_ in m]), 'L_brake', part + 'housing', tuple(h + (-.20, .1, 0))); m = np.linspace(us + .030, tb - .060, 30); two(c, part + 'indicator', sweep(diag(U, D, np.column_stack([m, up_(m) - .030]), .018), rrect(.005, .010, .002), up=Z), 'L_ind#', part + 'housing', tuple(h + (-.20, .1, .05)))
        else: m = np.linspace(ta + .06, us - .040, 20); two(c, part + 'reverse', sweep(diag(U, D, np.column_stack([m, (up_(m) + lo_(m)) / 2]), .018), rrect(.006, .018, .003), up=Z), 'L_rev', part + 'housing', tuple(h + (-.20, 0, 0)))
    # reflectors low on the bumper, the high brake lamp under the spoiler, plate lamps, the cabin lamp is inside
    g = L_('rear', 'reflector'); g = g[(g[:, 1] > .325) & (g[:, 1] < .52)]; two(c, 'reflector_#', sweep(rear(g[np.argsort(g[:, 1])] - [.010, 0], .0005), rrect(.005, .020, .002), up=np.array([0, 1., 0])), 'L_tail', 'body/bumper_rear', (-.95, .1, 0)); y = np.linspace(-.15, .15, 20); c.add('brake_lamp_high', sweep(rear(np.column_stack([y, 1.337 + 0 * y]), .001), rrect(.006, .009, .002), up=Z), 'L_brake', 'body/spoiler', 'lights', (-1.0, 0, .62))
    x = rear([[0, .535]])[0][0]; two(c, 'plate_lamp_#', box(.018, .034, .006, .002, (x - .004, .13, .536)), 'L_plate', 'body/bumper_rear', (-1.0, .05, .30))

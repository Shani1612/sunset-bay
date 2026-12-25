"""Lamps with depth: a clear cover, a dark housing, reflectors, projector lens, bulbs and light guides."""
from skin import *
Z = np.array([0, 0, 1.])


def cover(q, off=.0004, t=.0028): v, n, f = q; a, b, d = surf.rolled(v - n * off, n, f, [(0, 0), (.0006, .0005), (.0006, .012)], mid); return Geo(a, d, b)
def tub(q, phi, D, d0, d1, w): v, n, f = q; return Geo(v - D * (d0 + d1 * sstep(0, w, -phi(v)))[:, None], f)
def aimed(g, p, D): return g.aim(p, np.array(p) + D)
def two(c, name, geo, mat, parent, out, sys='lights'):
    for s, k in (('L', 1), ('R', -1)): c.add(name.replace('#', s), geo if k > 0 else geo.flip(), mat.replace('#', s), parent.replace('#', s), sys, None if out is None else (out[0], k * out[1], out[2]))


def build(c):
    # --- head lamps
    U, D = S.HU, S.HD; q = piece('', 'head'); phi = lambda v: poly_sd(S.HEAD, np.column_stack([v @ U, v[:, 2]])); H = 'headlamp_#/'; o = lambda a: (.55 + a, .12 + a * .5, .15); two(c, H + 'housing', tub(q, phi, D, .008, .066, .017), 'housing', 'car', o(0)); two(c, H + 'lens', cover(q), 'lens', H + 'housing', o(.55)); L = lambda u, z, b: diag(U, D, [[u, z]], b)[0]
    z0 = lambda u: np.interp(u, [-.955, -.80, -.60, -.48, -.455], [.652, .646, .672, .748, .77]); z1 = lambda u: np.interp(u, [-.955, -.76, -.455], [.716, .752, .806])
    sh = np.vstack([np.diag([1, 1, 1])]); F = np.array([1., 0, 0])
    # low beam: a projector lens in its chrome ring, the bulb behind
    p = L(-.735, .702, .050); r = .0270; a = np.linspace(0, np.pi / 2, 12); two(c, H + 'projector', aimed(lathe([(r * np.sin(q_), .017 * np.cos(q_)) for q_ in a][::-1] + [(0, .017)], 40), p, F), 'bulb', H + 'housing', o(.30)); two(c, H + 'projector_ring', aimed(lathe([(r + .009, -.022), (r + .0085, -.002), (r + .006, .006), (r + .002, .004), (r, -.002), (r, -.022)], 44), p, F), 'chrome', H + 'housing', o(.24)); two(c, H + 'low_beam', aimed(cyl(.0245, .003, .001, 32), p - F * .010, F), 'L_low', H + 'housing', o(.18))
    # high beam: a bowl with its bulb
    p = L(-.862, .690, .052); par = [(R_, .55 * R_ ** 2 / .026 - .020) for R_ in np.linspace(.005, .0285, 14)]; two(c, H + 'high_reflector', aimed(lathe([(b, h) for b, h in par] + [(.0305, par[-1][1]), (.0305, -.026)][0:2], 44)._map(np.eye(3)), p, F) + aimed(lathe([(.0285, par[-1][1]), (.0300, par[-1][1] + .001), (.0305, par[-1][1] - .012)][::-1], 44), p, F), 'reflector', H + 'housing', o(.24)); two(c, H + 'high_reflector', aimed(lathe([(b, h) for b, h in par][::-1], 44), p, F), 'reflector', H + 'housing', None); two(c, H + 'high_beam', aimed(lathe([(.0058, -.020), (.0058, -.004), (.0045, .001), (0, .003)], 18), p, F), 'L_high', H + 'housing', o(.28))
    # the fluted inner bezel, the day light along the lower edge, the indicator
    u = np.linspace(-.925, -.500, 60); two(c, H + 'drl', tube(diag(U, D, np.column_stack([u, z0(u) + .0125]), .016), .0046, 10) + tube(diag(U, D, np.column_stack([np.linspace(-.938, -.925, 6), np.linspace(.700, z0(-.925) + .0125, 6)]), .016), .0046, 10), 'L_drl', H + 'housing', o(.40))
    u = np.linspace(-.64, -.49, 26); two(c, H + 'indicator', sweep(diag(U, D, np.column_stack([u, z1(u) - .020]), .024), rrect(.005, .012, .002), up=Z), 'L_ind#', H + 'housing', o(.36)); two(c, H + 'bezel', join([sweep(diag(U, D, np.column_stack([np.linspace(-.93, -.56, 40), z1(np.linspace(-.93, -.56, 40)) - .010 - .0030 * k]), .022 + .007 * k), rrect(.006, .0012, .0004, 2), up=Z) for k in range(4)]), 'satin', H + 'housing', o(.32))
    two(c, H + 'socket', aimed(cyl(.030, .045, .004, 28), L(-.735, .702, .115), F) + aimed(cyl(.030, .030, .004, 28), L(-.862, .690, .115), F), 'nylon', H + 'housing', (.35, .10, .12))
    # fog lamps
    p = front([[.745, .385]], .024)[0]; p[0] -= .0; d = np.array([.95, .30, 0]) / np.hypot(.95, .30); two(c, 'foglamp_#/lens', aimed(lathe([(.034, 0), (.034, .004), (.026, .008), (0, .0095)], 36), p, d), 'lens', 'body/bumper_front', (.95, .15, -.05)); two(c, 'foglamp_#/reflector', aimed(lathe([(0, -.020), (.016, -.016), (.032, .0), (.0335, .001)], 36), p, d) + aimed(lathe([(.034, -.010), (.037, -.006), (.038, .004), (.0355, .006), (.034, .003)], 36), p, d), 'reflector', 'foglamp_#/lens', (.85, .14, -.05)); two(c, 'foglamp_#/lamp', aimed(cyl(.010, .004, .001, 20), p - d * .012, d), 'L_drl', 'foglamp_#/lens', (.88, .14, -.05))
    # --- tail lamps, in two pieces: on the body and on the tailgate
    U, D = S.TU, S.TD; phi = lambda v: poly_sd(S.TAIL, np.column_stack([v @ U, v[:, 2]])); up_ = lambda u: np.interp(u, [-.945, -.72, -.42], [.868, .912, .945]); lo_ = lambda u: np.interp(u, [-.945, -.76, -.56, -.44, -.42], [.795, .770, .772, .862, .90]); u = np.linspace(-.93, -.44, 200); w = diag(U, D, np.column_stack([u, (up_(u) + lo_(u)) / 2])); yg = np.interp(w[:, 2], [.612, .74, .93, 1.0], [.535, .560, .640, .655]); us = u[np.argmin(np.abs(w[:, 1] - yg))]
    for part, pr, ow, side_ in (('taillamp_#/', 'car', (-.55, .35, .15), lambda k: k > us + .014), ('taillamp_gate_#/', 'body/tailgate', (-.95, .05, .35), lambda k: k < us - .014)):
        q = piece('shell' if side_(0) else 'gate', 'tail'); h = np.array(ow); two(c, part + 'housing', tub(q, phi, D, .007, .034, .013), 'housing', pr, tuple(h)); two(c, part + 'lens', cover(q), 'lens_red', part + 'housing', tuple(h + (-.40, .15, 0)))
        k = u[side_(u)]; e = .013; n = len(k); g = tube(diag(U, D, np.column_stack([k, up_(k) - e]), .012), .0042, 9) + tube(diag(U, D, np.column_stack([k, lo_(k) + e]), .012)[(up_(k) - lo_(k)) > 2.4 * e], .0042, 9); two(c, part + 'tail', g, 'L_tail', part + 'housing', tuple(h + (-.25, .1, 0)))
        if side_(0):
            m = np.linspace(us + .035, -.60, 7); two(c, part + 'brake', join([sweep(diag(U, D, [[a_ - .006, lo_(a_) + .032], [a_ + .006, (up_(a_) + lo_(a_)) / 2 + .012]], .020), rrect(.012, .007, .003), up=D) for a_ in m]), 'L_brake', part + 'housing', tuple(h + (-.20, .1, 0))); m = np.linspace(us + .030, -.50, 30); two(c, part + 'indicator', sweep(diag(U, D, np.column_stack([m, up_(m) - .030]), .018), rrect(.005, .010, .002), up=Z), 'L_ind#', part + 'housing', tuple(h + (-.20, .1, .05)))
        else: m = np.linspace(-.90, us - .035, 20); two(c, part + 'reverse', sweep(diag(U, D, np.column_stack([m, (up_(m) + lo_(m)) / 2]), .018), rrect(.006, .022, .003), up=Z), 'L_rev', part + 'housing', tuple(h + (-.20, 0, 0)))
    # reflectors low on the bumper, the high brake lamp under the spoiler, plate lamps, the cabin lamp is inside
    y = np.linspace(.60, .77, 16); two(c, 'reflector_#', sweep(rear(np.column_stack([y, .395 + 0 * y]), .0005), rrect(.005, .020, .002), up=Z), 'L_tail', 'body/bumper_rear', (-.95, .1, 0)); y = np.linspace(-.15, .15, 20); c.add('brake_lamp_high', sweep(np.column_stack([-1.856 + .22 * y ** 2, y, 1.299 + 0 * y]), rrect(.010, .010, .002), up=Z), 'L_brake', 'body/spoiler', 'lights', (-1.0, 0, .62))
    x = rear([[0, .782]])[0][0]; two(c, 'plate_lamp_#', box(.018, .034, .006, .002, (x + .010, .13, .785)), 'L_plate', 'body/tailgate', (-1.0, .05, .30))

"""Drive to the rear wheels, for an engine that stands along the car: gearbox, propeller shaft with its joints, final drive, half shafts; for four driven
wheels a transfer case, the front shaft and the front final drive. Built in the car's own frame (pts.py)."""
from kit import *
from pts import *
from spec import C as SP
S = 'drivetrain'


def ribs(P, xs, r, w=.0028): return np.minimum.reduce([np.maximum(np.abs(P[:, 0] - q) - w, r) for q in xs])


def gearbox(c, x1, z, L=.62, y=0.):
    """A long automatic: the bell housing at x1, the case tapering back, a pan under it, the tail flange. Returns where the propeller shaft starts."""
    A = c.add; x0 = x1 - L
    def case(P):
        x, q, h = P[:, 0], P[:, 1] - y, P[:, 2] - z; u = (x1 - x) / L; r = np.interp(u, [0, .16, .26, .62, .80, 1.0], [.176, .160, .112, .104, .070, .052]); d = smax((np.hypot(q, h * 1.04) - r) * .9, np.abs(x - (x0 + x1) / 2) - L / 2, .012); d = smin(d, dbox(P, (x1 - L * .42, y, z - .085), (L * .21, .115, .030), .018), .025)
        d = smin(d, ribs(P, np.linspace(x1 - .05, x1 - L * .72, 9), np.hypot(q, h) - r - .009), .006)
        for a in np.radians(np.arange(8) * 45 + 20): d = smin(d, dcyl(P, (x1 - .002, y + .170 * np.cos(a), z + .170 * np.sin(a)), (x1 - .034, y + .170 * np.cos(a), z + .170 * np.sin(a)), .013, .002), .006)
        return d
    A('drivetrain/gearbox', solid(case, (x0 - .02, y - .21, z - .21), (x1 + .02, y + .21, z + .21), .0078, .32), 'alu_cast', 'car', S, (-.05, 0, -.55), dirt=.6); A('drivetrain/gearbox', join([bolt(.010).rot('y', -90).at(x1 - .034, y + .170 * np.cos(a), z + .170 * np.sin(a)) for a in np.radians(np.arange(8) * 45 + 20)]), 'bolt')
    A('drivetrain/gearbox_pan', box(L * .40, .225, .016, .005, (x1 - L * .42, y, z - .121)) + join([bolt(.006).rot('x', 180).at(x1 - L * .42 + sx * L * k, y + sy * .104, z - .127) for sx in (1, -1) for sy in (1, -1) for k in (.06, .18)]), 'steel_black', 'car', S, (-.05, 0, -.72), dirt=.6)
    A('drivetrain/torque_converter', lathe([(0, .0), (.036, .0), (.110, .006), (.127, .020), (.130, .032), (.125, .055), (.090, .074), (.035, .080), (0, .085)], 60, 'x')._map(np.diag([-1, 1, 1])).at(x1 - .008, y, z), 'steel', 'car', S, (.05, 0, -.40)); A('drivetrain/flexplate', lathe([(0, 0), (.150, 0), (.150, .004), (0, .004)], 80, 'x').at(x1 - .002, y, z), 'steel', 'car', S, (.12, 0, -.40))
    m = x1 - L * .80; A('drivetrain/gearbox_mount', sweep([(m, y - .38, z - .115), (m, y - .15, z - .125), (m, y + .15, z - .125), (m, y + .38, z - .115)], rrect(.075, .022, .006), up=(0, 0, 1)), 'steel_black', 'car', S, (-.05, 0, -.85), dirt=.6); A('drivetrain/gearbox_mount', box(.07, .10, .035, .008, (m, y, z - .098)), 'rubber'); A('drivetrain/cooler_lines', join([tube(bend([(x1 - .30, y + s, z - .03), (x1 - .12, y + .02 + s * 1.1, z - .08), (x1 + .45, y + .15 + s * .4, z - .10), (x1 + .72, .28, z - .03)], .05), .0058, 8) for s in (.118, .135)]), 'alu', 'car', S, (.1, .1, -.45))
    return np.array([x0, y, z])


def uj(p, d):
    """A universal joint's cross and yokes at p along d."""
    p, d = np.array(p, float), np.array(d, float); return (cyl(.0095, .078, .001, 14, 'x').at(-.039, 0, 0) + cyl(.0095, .078, .001, 14, 'y').at(0, -.039, 0) + box(.018, .045, .052, .006, (.034, 0, -.014)) + box(.018, .045, .052, .006, (-.034, 0, -.014)) + box(.045, .018, .052, .006, (0, .034, .014)) + box(.045, .018, .052, .006, (0, -.034, .014)) + cyl(.040, .012, .003, 28).at(0, 0, -.046) + cyl(.040, .012, .003, 28).at(0, 0, .034)).aim(p, p + d)


def shaft(c, name, a, b, r=.032, mid=None, o=-.55):
    """A tube from a to b with a joint at each end, turning; mid: a bearing in rubber there."""
    A = c.add; P = [np.array(a, float)] + ([np.array(mid, float)] if mid is not None else []) + [np.array(b, float)]
    for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
        d = (q - p) / np.linalg.norm(q - p); L = np.linalg.norm(q - p); n = 'drivetrain/%s_%d' % (name, i + 1); c.group(n + '_axis', 'car', p, S, spin='prop', axis=tuple(d)); A(n, lathe([(.026, .045), (r, .075), (r, L - .075), (.026, L - .045)], 28).aim(p, q), 'steel_black', n + '_axis', S, (0, 0, o), dirt=.5); A(n, uj(p, d) + uj(q, d), 'steel')
    if mid is not None: A('drivetrain/%s_bearing' % name, cyl(.062, .030, .006, 32, 'x', hole=.036).at(mid[0] + .06, mid[1], mid[2]), 'rubber', 'car', S, (0, 0, o + .15)); A('drivetrain/%s_bearing' % name, sweep([(mid[0] + .075, mid[1] - .11, mid[2] + .062), (mid[0] + .075, mid[1] + .11, mid[2] + .062)], rrect(.036, .008, .002), up=(0, 0, 1)) + lathe([(.062, -.013), (.066, -.013), (.066, .013), (.062, .013)], 32, 'x').at(mid[0] + .075, mid[1], mid[2]), 'steel_black')


def final(c, name, C_, f=-1, s=1.0, parent='car', o=(0, 0, -.60)):
    """A final drive's case at C_, its pinion looking along f * x away from the wheels."""
    C_ = np.array(C_, float)
    def F(P):
        q = (P - C_) / s; x, y, z = q.T; d = smin(np.sqrt(x * x * 1.0 + (y * 1.12) ** 2 + z * z) - .112, dcap(q, (0, 0, -.004), (-f * .185, 0, -.010), .062, .046), .05); d = smin(d, dcyl(q, (0, -.140, 0), (0, .140, 0), .052, .006), .025); d = smin(d, np.maximum(np.abs(x - f * .030) - .006, np.hypot(y, z) - .128), .008)
        for zz in (-.05, 0, .05): d = smin(d, np.maximum(np.abs(z - zz) - .003, np.maximum(np.hypot(x, y) - .122, f * x - .02)), .006)
        return d * s
    c.add('drivetrain/' + name, solid(F, C_ - .22 * s, C_ + .22 * s, .0068, .32), 'cast_iron', parent, S, o, dirt=.7); c.add('drivetrain/' + name, join([bolt(.008).rot('y', 90 * f).at(C_[0] + f * .036 * s, C_[1] + .120 * s * np.cos(a), C_[2] + .120 * s * np.sin(a)) for a in np.arange(10) * np.pi / 5]), 'bolt'); return C_ + (-f * .195 * s, 0, -.010 * s)


def halfshafts(c, ax, C_, half=.150, name='halfshaft_'):
    """Shafts with ball joints from the final drive to the hubs."""
    for s, k in (('L', 1), ('R', -1)):
        x, y = (XF, YF) if ax == 'F' else (XR, YR); I = np.array([C_[0], C_[1] + k * half, C_[2]]); O = np.array([x, k * (y - .085), RW]); h = np.linalg.norm(O - I); D = 'drivetrain/%s%s%s' % (name, ax, s); Z = lambda g: g.aim(I, O); w = dict(a=I, ap='car', b=O, bp='upright_' + ax + s, turn=ax + s, stretch=1); o = lambda q: (0, k * q, -.35)
        def boot(z0, z1, r0, r1, n=5): z = np.linspace(z0, z1, 2 * n + 1); u = (z - z0) / (z1 - z0); g = lathe([(r0, z0)] + [(r0 + (r1 - r0) * a + (.0055 if i % 2 else -.0012), q) for i, (a, q) in enumerate(zip(u, z))] + [(r1, z1)], 32); return g if z1 > z0 else Geo(g.p[0][0], g.p[0][1][:, ::-1])
        c.add(D + '/shaft', Z(cyl(.0145, h - .05, .002, 24).at(0, 0, .03)), 'steel_black', 'car', S, o(.45), **w); c.add(D + '/joints', Z(lathe([(0, -.040), (.030, -.040), (.046, -.022), (.046, .026), (.030, .030)], 36) + lathe([(.030, h - .040), (.044, h - .034), (.044, h - .004), (.026, h + .016), (0, h + .024)], 36)), 'steel', D + '/shaft', S, o(.55)); c.add(D + '/boots', Z(boot(.030, .108, .040, .0185) + boot(h - .040, h - .112, .039, .0185)), 'rubber', D + '/shaft', S, o(.50))
        c.add('wheel_%s%s/stub_axle' % (ax, s), cyl(.0135, .080, .002, 20, 'y').at(x, y - .080, RW) if k > 0 else cyl(.0135, .080, .002, 20, 'y').at(x, y - .080, RW).flip(), 'steel', 'wheel_' + ax + s, S, (0, k * .33, 0))


def build(c):
    e = SP['engine']; g = SP.get('gearbox', {}); p = gearbox(c, g['x'], g['z'], g.get('L', .62), g.get('y', 0)); four = SP['drive'] == 'four'; D = np.array([XR, 0, g.get('zd', RW + .01)]); solid_ = SP['rear'] in ('leaf', 'coil')
    if four:                                            # the transfer case behind the gearbox, its front output on the left
        T = p + (-.10, .06, -.03)
        def tc(P): d = smin(dcyl(P, T + (-.13, -.06, .03), T + (.11, -.06, .03), .085, .012), dcyl(P, T + (-.06, .12, -.03), T + (.08, .12, -.03), .078, .012), .06); return smin(d, ribs(P, T[0] + np.linspace(-.09, .07, 5), d - .008), .006)
        c.add('drivetrain/transfer_case', solid(tc, T - (.18, .20, .16), T + (.16, .24, .18), .0075, .32), 'alu_cast', 'car', S, (-.15, .1, -.55), dirt=.6); fo = T + (.10, .12, -.03); fr = np.array([XF - .04, .20, RW + .02]); q = final(c, 'front_diff', fr, 1, .82); shaft(c, 'front_shaft', fo, q, .025); halfshafts(c, 'F', fr, .125); p = T + (-.15, -.06, .03)
    if solid_: q = D + (.235, 0, -.004)
    else: q = final(c, 'rear_diff', D, -1, .95); halfshafts(c, 'R', D, .135)
    m = (p + q) / 2 + (0, 0, .02) if abs(q[0] - p[0]) > 1.15 else None; shaft(c, 'propshaft', p + (-.045, 0, 0), q + (.045, 0, 0), .036 if solid_ else .032, m)

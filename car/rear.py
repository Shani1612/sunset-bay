"""Independent rear suspensions, in the car's own frame (pts.py): a multi link axle on its subframe, and a van's semi trailing arms.
upright_RL and upright_RR ride up and down (ride: the wheel's number); the links point from the subframe to them every frame."""
from kit import *
from pts import *
from spec import C as SP
S = 'suspension'


def rod(c, n, a, b, r=.011, mat='steel_black', o=(0, .3, -.4), ap='car', bp='upright_R#', flat=False):
    """A link with a bush at each end."""
    a, b = np.array(a, float), np.array(b, float); h = np.linalg.norm(b - a); eye = lambda z: cyl(.021, .036, .003, 24, 'x', hole=.008).at(-.018, 0, z); g = eye(0) + eye(h) + (sweep([(0, 0, .015), (0, 0, h - .015)], np.array([(-.017, -.013), (.017, -.013), (.017, .013), (.013, .013), (.013, -.009), (-.013, -.009), (-.013, .013), (-.017, .013)]) * (1.5 if flat else 1), up=(0, 1, 0)) if flat else cyl(r, h - .02, .002, 18).at(0, 0, .01)); c.both(n, g.aim(a, b), mat, 'car', S, o, a=a, ap=ap, b=b, bp=bp, dirt=.6)
    c.both(n, (join([cyl(.0155, .038, .002, 20, 'x', hole=.0065).at(-.019, 0, z) for z in (0, h)])).aim(a, b), 'rubber'); c.both(n, join([(bolt(.010).rot('y', 90).at(.020, 0, z) + cyl(.006, .044, .001, 10, 'x').at(-.022, 0, z)) for z in (0, h)]).aim(a, b), 'bolt')


def coil(c, n, a, b, R, ap, r=.0062, turns=5.2, o=(0, .05, -.30)):
    a, b = np.array(a, float), np.array(b, float); h = np.linalg.norm(b - a); c.both(n, helix(R, r, turns, h, 10, 28, R * .9).aim(a, b), 'spring', 'car', S, o, a=a, ap=ap, b=b, bp='car', stretch=1); st = lathe([(.016, -.010), (R + .008, -.008), (R + .012, .002), (.016, .002)], 30); c.both(n + '_seats', st.at(*b)._map(np.eye(3)), 'rubber', 'car', S, (o[0], o[1], o[2] + .12))


def damper(c, n, lo, hi, ap, o=(-.15, .42, -.18), r=.0245):
    lo, hi = np.array(lo, float), np.array(hi, float); H = np.linalg.norm(hi - lo); c.both(n + '/body', (lathe([(0, .016), (r * .8, .018), (r, .026), (r, H * .55), (r * .85, H * .56), (.006, H * .565)], 28) + cyl(.018, .040, .003, 22, 'y').at(0, -.020, 0)).aim(lo, hi), 'steel_black', 'car', S, o, a=lo, ap=ap, b=hi, bp='car', dirt=.6); c.both(n + '/rod', cyl(.0068, H * .58, .001, 14).aim(hi, lo), 'chrome', 'car', S, (o[0], o[1], o[2] + .24), a=hi, ap='car', b=lo, bp=ap)
    c.both(n + '/dust_tube', lathe([(.012, .018), (r + .003, .018), (r + .005, .024), (r + .005, H * .36), (r + .0035, H * .36), (r + .0035, .026), (.012, .022)], 26).aim(hi, lo), 'plastic', n + '/rod', S, (o[0], o[1] + .14, o[2] + .30)); c.both(n + '/top_mount', lathe([(.006, -.012), (.024, -.012), (.029, -.004), (.029, .010), (.016, .018), (.006, .018)], 26).at(*hi), 'rubber', 'car', S, (o[0], o[1], o[2] + .42))


def multilink(c):
    A, B = c.add, c.both; P = lambda x, y, z: np.array([XR + x, YR + y, RW + z])
    for i, (s, k) in enumerate((('L', 1), ('R', -1))): c.group('upright_R' + s, 'car', (XR, k * YR, RW), S, ride=2 + i)
    U = 'upright_R#'; H = P(0, -.070, 0)
    def kn(Q):
        x, y, z = (Q - H).T; d = np.maximum(np.hypot(x, z) - .062, np.abs(y) - .024); d = smin(d, dcap(Q, P(0, -.075, .02), P(-.02, -.095, .165), .026, .018), .03); d = smin(d, dcap(Q, P(0, -.075, -.02), P(-.02, -.080, -.115), .028, .020), .03); d = smin(d, dcap(Q, P(-.03, -.07, 0), P(-.125, -.075, -.03), .022, .016), .03); d = smin(d, dcap(Q, P(.03, -.07, 0), P(.105, -.085, -.02), .024, .018), .03); return smax(d, .036 - np.hypot(x, z), .003)
    B('rear_knuckle_#/knuckle', solid(kn, H - (.18, .08, .17), H + (.16, .06, .22), .0058, .32), 'alu_cast', U, S, (0, .30, 0), dirt=.4)
    # the subframe: two tubes across, two along, bolted up at four corners
    yi = YR - .40; z0 = RW - .055; q = [P(.20, 0, 0)[0], P(-.17, 0, 0)[0]]
    g = [sweep(smooth_path([(x, s * (YR - .23), RW + .045) for s in (1,)] + [(x, yi, z0), (x, 0, z0 - .01), (x, -yi, z0)] + [(x, -(YR - .23), RW + .045)], 8), rrect(.062, .052, .016), up=(0, 0, 1)) for x in q] + [sweep([(q[0], k * yi, z0), (XR, k * (yi - .03), z0 - .005), (q[1], k * yi, z0)], rrect(.05, .05, .014), up=(0, 0, 1)) for k in (1, -1)]; g += [cyl(.034, .07, .005, 28, hole=.009).at(x, k * (YR - .23), RW + .01) for x in q for k in (1, -1)]; A('suspension/rear_subframe', join(g), 'steel_black', 'car', S, (0, 0, -.55), dirt=.8); A('suspension/rear_subframe', join([bolt(.013, .010).rot('x', 180).at(x, k * (YR - .23), RW + .008) for x in q for k in (1, -1)]), 'bolt')
    # the lower spring link: a pressed trough that carries the coil
    a, b = np.array([q[1] - .01, yi + .01, z0 - .010]), P(-.02, -.080, -.115); c0 = (a + b) / 2
    for i, (s, k) in enumerate((('L', 1), ('R', -1))): c.group('rear_lower_' + s, 'car', a * [1, k, 1], S, arm=1, ride=2 + i, b=b * [1, k, 1], bp='upright_R' + s)
    o = outline([(a[0] + .035, a[1] - .02, .02), (a[0] + .085, c0[1], .05), (b[0] + .030, b[1] + .02, .02), (b[0] - .030, b[1] + .02, .02), (a[0] - .06, c0[1], .05), (a[0] - .035, a[1] - .02, .02)]); an = np.degrees(np.arctan2(b[2] - a[2], b[1] - a[1])); T = lambda g: g.at(0, -a[1], 0).rot('x', an).at(0, a[1], a[2] - .010)
    B('rear_lower_#/link', T(ext(o, .012, .003, [circle(.022, 18) + [a[0] + .005, c0[1] - .085]]) + lathe([(.050, .010), (.066, .010), (.070, .034), (.067, .034), (.063, .013), (.050, .013)], 36).at(c0[0] - .005, c0[1] + .012, 0)), 'steel_black', 'rear_lower_#', S, (0, .30, -.42), dirt=.8); sp = c0 + (-.005, .012, .010); coil(c, 'spring_R#/spring', sp, sp + (.0, -.005, .185), .058, 'rear_lower_#')
    rod(c, 'rear_links/upper_#', (XR - .02, yi + .06, RW + .115), P(-.02, -.095, .165), .012, 'alu', (0, .3, .20), flat=True); rod(c, 'rear_links/toe_#', (q[1] - .035, yi + .02, RW - .06), P(-.125, -.075, -.03), .010, o=(-.25, .3, -.25)); rod(c, 'rear_links/front_lower_#', (q[0] + .02, yi + .03, RW - .07), P(.02, -.075, -.110), .012, o=(.25, .3, -.35), flat=True)
    rod(c, 'rear_links/trailing_#', (XR + .46, YR - .16, RW + .03), P(.105, -.085, -.02), .014, o=(.35, .3, -.20), flat=True); damper(c, 'damper_R#', P(-.075, -.105, -.075), P(-.115, -.175, .34), U)
    x = XR + .26; A('stabilizer/rear_bar', tube(bend([(XR + .02, YR - .14, RW + .02), (x, YR - .20, RW + .03), (x, YR - .33, RW + .05), (x, -(YR - .33), RW + .05), (x, -(YR - .20), RW + .03), (XR + .02, -(YR - .14), RW + .02)], .06, 7), .0095, 12), 'steel_black', 'car', S, (.2, 0, -.40), dirt=.7)


def trailing(c):
    """A van's: one big pressed arm a side, hinged on a slanted axis at the cross member, the coil and the damper behind it."""
    A, B = c.add, c.both; pv = np.array([XR + .43, YR - .30, RW + .02]); L = .43
    for i, (s, k) in enumerate((('L', 1), ('R', -1))): c.group('rear_arm_' + s, 'car', pv * [1, k, 1], S, trail='R' + s, lever=L); c.group('upright_R' + s, 'rear_arm_' + s, (XR, k * YR, RW), S)
    P = 'rear_arm_#'; o = outline([(pv[0] + .035, pv[1] - .165, .03), (pv[0] + .035, pv[1] - .105, .03), (pv[0] - .05, pv[1] - .02, .06), (pv[0] + .035, pv[1] + .06, .03), (pv[0] + .035, pv[1] + .125, .03), (XR + .10, YR - .085, .05), (XR - .06, YR - .080, .03), (XR - .17, YR - .15, .05), (XR - .17, YR - .27, .05), (XR + .05, YR - .33, .06)], n=6); hs = [circle(.045, 24) + [XR + .20, YR - .20]]
    B('rear_arm_#/arm', ext(o, .062, .015, hs, steps=3).at(0, 0, RW - .045) + ext(rrect(.13, .13, .03), .014, .003, [circle(.03, 24)], 'y').at(XR, YR - .072, RW), 'steel_black', P, S, (0, .26, -.45), dirt=.8)
    for y in (-.135, .092): B('rear_arm_#/bushings', cyl(.036, .062, .004, 28, 'y', hole=.008).at(pv[0] + .005, pv[1] + y - .031, pv[2] - .034), 'rubber', P, S, (.12, .2, -.45))
    A('suspension/rear_crossmember', sweep(smooth_path([(pv[0] + .035, y, RW + .05 + .02 * (abs(y) < .3)) for y in (YR - .08, .30, 0, -.30, -(YR - .08))], 8), rrect(.085, .070, .02), up=(0, 0, 1)), 'steel_black', 'car', S, (.1, 0, -.35), dirt=.8)
    s0 = np.array([XR - .055, YR - .235, RW + .020]); coil(c, 'spring_R#/spring', s0, s0 + (0, 0, .235), .066, P, .0072, 5.4); damper(c, 'damper_R#', (XR - .150, YR - .120, RW - .02), (XR - .215, YR - .165, RW + .37), P, r=.028)
    A('stabilizer/rear_bar', tube(bend([(XR + .06, YR - .16, RW - .06), (XR + .33, YR - .22, RW - .05), (XR + .33, -(YR - .22), RW - .05), (XR + .06, -(YR - .16), RW - .06)], .06, 7), .0115, 12), 'steel_black', 'car', S, (.2, 0, -.55), dirt=.7)


def build(c): (multilink if SP['rear'] == 'multilink' else trailing)(c)

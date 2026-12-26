"""What stands on a ladder frame: the frame, front double wishbones, the rack, a solid rear axle on leaf springs or on coils and links, the tank, the
exhaust along the frame, the spare under the back. Built in the car's own frame (pts.py)."""
from kit import *
from pts import *
from spec import C as SP
from rear import rod, coil, damper
T = SP.get('truck', {}); S = 'suspension'
ZF = T.get('z', .50); X1, X0 = T.get('nose', 2.2), T.get('tail', -2.2); YA, YB = .40, T.get('yr', .50)       # the frame: middle height, ends, half widths in front and behind


def rail(x):
    """The rail's middle line: lower between the axles, up over both of them."""
    x = np.asarray(x, float); y = np.interp(x, [XR + .2, .2, XF - .5], [YB, YB, YA]); z = ZF + .085 * sstep(XF - .62, XF - .32, x) + T.get('kick', .11) * sstep(XR + .80, XR + .42, x) - .05 * sstep(XR - .55, XR - .95, x); return np.stack([x, y, z], -1)


def frame(c):
    A, B = c.add, c.both; x = np.linspace(X1, X0, 60); p = rail(x); h = np.interp(x, [X0, XR, XR + .6, 0, XF - .6, XF, X1], [.105, .115, .140, .150, .145, .125, .100]) / .14; sec = rrect(.066, .140, .014, 4); B('chassis/frame_rail_#', Geo.of(sweep(p, sec, up=(0, 0, 1), scale=h).p), 'steel_black', 'car', 'chassis', (0, .20, -.30), dirt=.8)
    for i, q in enumerate((X1 - .06, XF - .48, .15, XR + .62, XR + .05, X0 + .05)): e = rail(q); A('chassis/frame_cross_%d' % (i + 1), sweep([(q, e[1], e[2]), (q, e[1] * .5, e[2] - (.035 if i in (1, 2) else 0)), (q, 0, e[2] - (.045 if i in (1, 2) else 0)), (q, -e[1] * .5, e[2] - (.035 if i in (1, 2) else 0)), (q, -e[1], e[2])], rrect(.075, .070, .02, 4), up=(0, 0, 1)), 'steel_black', 'car', 'chassis', (0, 0, -.36), dirt=.8)
    for i, q in enumerate(T.get('mounts', (XF - .60, .0, XR + .45))): e = rail(q); B('chassis/body_mount_%d_#' % (i + 1), box(.10, .13, .012, .004, (q, e[1] + .08, e[2] + .03)) + box(.012, .12, .06, .003, (q, e[1] + .07, e[2])), 'steel_black', 'car', 'chassis', (0, .26, -.22), dirt=.7); B('chassis/body_mount_%d_#' % (i + 1), cyl(.036, .045, .006, 28).at(q, e[1] + .11, e[2] + .037), 'rubber')
    e = rail(X1); A('chassis/bumper_beam_front', sweep(smooth_path([(X1 - .02, .62, e[2]), (X1 + .035, .3, e[2]), (X1 + .045, 0, e[2]), (X1 + .035, -.3, e[2]), (X1 - .02, -.62, e[2])], 8), rrect(.05, .11, .012), up=(0, 0, 1)), 'steel_black', 'car', 'chassis', (.35, 0, -.15)); B('chassis/tow_hook_#', tube(bend([(X1 - .10, .36, e[2] - .07), (X1 + .02, .36, e[2] - .10), (X1 + .02, .31, e[2] - .10), (X1 - .10, .31, e[2] - .07)], .025), .009, 12), 'steel_black', 'car', 'chassis', (.35, 0, -.25))
    # brake and fuel lines clipped along the left rail
    q = np.linspace(XF - .3, XR + .3, 26); w = rail(q)
    for i, (n, d) in enumerate((('brake_line', -.050), ('fuel_line', -.062), ('fuel_return', -.074))): A('chassis/' + n, tube(w + [0, d, .02 - .02 * i], .0026 if i == 0 else .0042, 8), 'line', 'car', 'chassis', (0, -.05, -.45), dirt=.4)
    A('chassis/line_clips', join([box(.016, .05, .055, .004, rail(z) + (0, -.058, 0)) for z in np.linspace(XF - .6, XR + .7, 6)]), 'nylon', 'car', 'chassis', (0, -.05, -.48))
    # the tank on the right, between the rail and the propeller shaft
    K = np.array([T.get('tank_x', XR + 1.02), -.245, ZF - .035]); hf = np.array([T.get('tank_l', .40), .165, .115])
    def tank(P): d = dbox(P, K, hf, .045); x, y, z = (P - K).T; return d + .010 * np.exp(-((np.abs(x) - hf[0] * .55) / .024) ** 2) + .006 * np.exp(-(z / .012) ** 2)
    A('chassis/fuel_tank', solid(tank, K - hf - .03, K + hf + .03, .0105, .3), 'tank', 'car', 'chassis', (0, -.12, -.55), dirt=.8); A('chassis/fuel_tank_straps', join([sweep(bend([K + (sx * hf[0] * .55, -hf[1] - .004, .11), K + (sx * hf[0] * .55, -hf[1] - .004, -hf[2] - .003), K + (sx * hf[0] * .55, hf[1] + .004, -hf[2] - .003), K + (sx * hf[0] * .55, hf[1] + .004, .11)], .05), np.array([(-.0011, -.017), (.0011, -.017), (.0011, .017), (-.0011, .017)]), up=(1, 0, 0)) for sx in (1, -1)]), 'steel', 'car', 'chassis', (0, -.12, -.70))
    A('chassis/skid_plate', sheet(lambda x, y: ZF - T.get('skid', .13) + (T.get('skid', .13) - .01) * sstep(T.get('skid_x', XF + .30), X1, x) + .008 * np.cos(y * 40) * (np.abs(y) < .24), XF - .15, X1 - .02, -.34, .34, .014, [lambda x, y, a=a, b=b: poly_sd(rrect(.03, .10, .014) + [a, b], np.column_stack([x, y])) for a in (XF + .08, XF + .24) for b in (-.16, .16)], t=.003, keep=.45), 'steel', 'car', 'chassis', (.1, 0, -.70), dirt=.7)
    if T.get('spare'):                                  # the spare, hung under the tail on its winch
        q = np.array(T['spare']); r = RW - .012; w = SP['tyre']['half']; A('chassis/spare_wheel', lathe([(.21, -w * .8), (r - .03, -w), (r - .006, -w * .8), (r, 0), (r - .006, w * .8), (r - .03, w), (.21, w * .8)], 72).at(*q), 'rubber', 'car', 'chassis', (-.15, 0, -.50), dirt=.7); A('chassis/spare_wheel', lathe([(.03, .02), (.07, .02), (.12, -.01), (.17, -.03), (.20, .06), (.215, w * .8), (.21, w * .8), (.195, .055), (.165, -.035), (.12, -.016), (.07, .014), (.03, .014)], 56).at(*q), 'steel_black'); A('chassis/spare_carrier', tube([q + (0, 0, -.01), q + (0, 0, .13)], .006, 10) + box(.10, .10, .008, .003, q + (0, 0, -.012)) + box(.09, .07, .05, .01, q + (0, 0, .14)), 'zinc', 'car', 'chassis', (-.15, 0, -.35))


def wishbones(c):
    """Two arms a side with a coil over damper between them, on brackets welded to the frame."""
    P = lambda x, y, z: np.array([XF + x, YF + y, RW + z]); LB, UB = P(.0, -.075, -.115), P(-.02, -.125, T.get('ub', .235)); LI, UI = P(0, -.42, -.075), P(-.03, -.375, T.get('ub', .235) + .03); k_ = lambda v, k: v * np.array([1, k, 1])
    for i, (s, k) in enumerate((('FL', 1), ('FR', -1))): c.group('upright_' + s, 'car', (XF, k * YF, RW), S); c.group('lower_arm_' + s, 'car', k_(LI, k), S, arm=1, b=k_(LB, k), bp='upright_' + s, king=k_(UB, k)); c.group('upper_arm_' + s, 'car', k_(UI, k), S, arm=1, ride=i, b=k_(UB, k), bp='upright_' + s)
    def B(n, g, m, p='car', o=None, **x):
        for s, q, k in (('FL', g, 1), ('FR', g.flip(), -1)): f = lambda v: v if not isinstance(v, (tuple, list, np.ndarray)) else (v[0], k * v[1], v[2]); c.add(n.replace('#', s), q, m, p.replace('#', s), S, f(o), **{a: f(v) if a in 'ab' else v.replace('#', s) if isinstance(v, str) else v for a, v in x.items()})
    def arm(a, b, w, t, n, o):
        an = np.degrees(np.arctan2(b[2] - a[2], b[1] - a[1])); L = np.hypot(b[1] - a[1], b[2] - a[2]); u = b[0] - a[0]
        q = outline([(-w - .03, -.022, .02), (-w + .03, -.022, .02), (-w * .35, L * .42, .05), (w * .35, L * .42, .05), (w - .03, -.022, .02), (w + .03, -.022, .02), (u + .032, L + .02, .03), (u - .032, L + .02, .03)], n=6); g = ext(q, t, t * .28, steps=3).at(0, 0, -t / 2) + join([cyl(.026, .058, .004, 26, 'x').at(x - .029, 0, 0) for x in (-w, w)]); at = lambda g: g.rot('x', an).at(*a); B(n + '/arm', at(g), 'steel_black', n, o, dirt=.8); B(n + '/arm', at(join([cyl(.019, .064, .003, 22, 'x', hole=.008).at(x - .032, 0, 0) for x in (-w, w)])), 'rubber'); B(n + '/arm', at(join([bolt(.012).rot('y', 90 * np.sign(x)).at(x + .033 * np.sign(x), 0, 0) for x in (-w, w)])), 'bolt')
        B(n + '/ball_joint', lathe([(0, -.022), (.018, -.022), (.025, -.015), (.025, .010), (.018, .014)], 26).at(*b), 'steel', n, (o[0], o[1] + .1, o[2])); B(n + '/ball_joint', lathe([(.018, .014), (.022, .022), (.012, .034), (.009, .034)], 22).at(*b), 'rubber')
    arm(LI, LB, .165, .042, 'lower_arm_#', (0, .40, -.40)); arm(UI, UB, .105, .028, 'upper_arm_#', (0, .40, .22)); K = P(0, -.066, 0)
    def kn(Q): x, y, z = (Q - K).T; d = np.maximum(np.hypot(x, z) - .064, np.abs(y) - .026); d = smin(d, dcap(Q, K + (0, 0, .03), UB - (0, 0, .015), .030, .022), .035); d = smin(d, dcap(Q, K - (0, 0, .03), LB + (0, 0, .035), .032, .024), .03); d = smin(d, dcap(Q, K + (-.03, 0, -.02), P(-.155, -.085, -.03), .024, .016), .03); return smax(d, .038 - np.hypot(x, z), .003)
    B('upright_#/knuckle', solid(kn, K - (.20, .10, .17), K + (.10, .08, .28), .0062, .32), 'cast_iron', 'upright_#', (0, .28, 0))
    a, b = P(.01, -.215, -.075), P(-.01, -.325, T.get('top', .40)); h = np.linalg.norm(b - a); B('strut_#/spring', helix(.058, .0072, 5.6, h * .62, 10, 30)._map(np.eye(3), (0, 0, h * .34)).aim(a, b), 'spring', 'car', (0, .30, .30), a=a, ap='lower_arm_#', b=b, bp='car', stretch=1); B('strut_#/body', (lathe([(0, .015), (.024, .018), (.030, .03), (.030, h * .33), (.064, h * .335), (.066, h * .35), (.030, h * .352), (.030, h * .56), (.010, h * .57)], 32) + cyl(.024, .05, .004, 22, 'x').at(-.025, 0, 0)).aim(a, b), 'steel_black', 'car', (0, .38, .10), a=a, ap='lower_arm_#', b=b, bp='car'); B('strut_#/rod', cyl(.0095, h * .6, .001, 16).aim(b, a), 'chrome', 'car', (0, .38, .36), a=b, ap='car', b=a, bp='lower_arm_#'); B('strut_#/top_mount', lathe([(.012, -.012), (.050, -.012), (.068, -.002), (.066, .012), (.030, .022), (.012, .022)], 36).at(*b), 'steel_black', 'car', (0, .30, .55))
    e = rail(XF); c.both('chassis/suspension_tower_#', ext(outline([(-.20, -.12, .04), (.20, -.12, .04), (.12, T.get('top', .40) + .02 - (e[2] - RW), .05), (-.12, T.get('top', .40) + .02 - (e[2] - RW), .05)]), .010, .003, axis='y').at(XF, e[1] + .040, e[2]) + box(.22, .12, .010, .003, b + (0, -.02, .016)), 'steel_black', 'car', 'chassis', (0, .18, .10), dirt=.7)
    A = c.add; RX, RZ = XF - .165, RW - .035; A('steering/rack_housing', cyl(.025, .56, .003, 28, 'y').at(RX, -.28, RZ) + cyl(.033, .11, .004, 28, 'y').at(RX, .14, RZ) + cyl(.040, .13, .006, 26, 'y').at(RX - .06, -.12, RZ + .02), 'alu_cast', 'car', 'steering', (-.1, 0, -.34), dirt=.5); c.group('steering/rack', 'car', (RX, 0, RZ), 'steering', rack=1); A('steering/rack_bar', cyl(.0135, .66, .001, 18, 'y').at(RX, -.33, RZ), 'steel', 'steering/rack', 'steering', (-.1, 0, -.50)); z = np.linspace(0, .085, 15); c.both('steering/boot_#', lathe([(.026, -.01)] + [(.027 - .010 * q / .085 + (.006 if i % 2 else 0), q) for i, q in enumerate(z)] + [(.009, .095)], 24, 'y').at(RX, .28, RZ), 'rubber', 'car', 'steering', (-.1, .14, -.34))
    for s, k in (('L', 1), ('R', -1)): a, b = np.array([RX, k * .355, RZ]), k_(P(-.155, -.085, -.03), k); h = np.linalg.norm(b - a); A('steering/tie_rod_' + s, (cyl(.0085, h, .001, 14) + lathe([(0, -.016), (.013, -.011), (.017, 0), (.012, .012), (.009, .018)], 20) + lathe([(0, .02), (.015, .015), (.019, 0), (.015, -.015), (.012, -.05), (.009, -.06)][::-1], 20).at(0, 0, h)).aim(a, b), 'steel', 'car', 'steering', (-.05, k * .25, -.34), a=a, ap='steering/rack', b=b, bp='upright_F' + s, stretch=1)
    LK = P(-.26, -.25, .06); A('stabilizer/front_bar', tube(bend([P(-.02, -.20, .03), P(.23, -.26, .06), P(.25, -.42, .10), P(.25, -.42, .10) * [1, -1, 1], P(.23, -.26, .06) * [1, -1, 1], P(-.02, -.20, .03) * [1, -1, 1]], .06, 7), .0130, 14), 'steel_black', 'car', S, (.2, 0, -.45), dirt=.7)
    st = T.get('steer'); 
    if st is not None:                                  # the column's lower shaft down to the rack
        a, b = np.array(st, float), np.array([RX - .01, .20, RZ + .05]); d = (b - a) / np.linalg.norm(b - a); c.group('steering/intermediate', 'car', a, 'steering', spin='steer', axis=tuple(-d)); A('steering/intermediate_shaft', cyl(.0105, np.linalg.norm(b - a), .001, 16).aim(a, b) + cyl(.0165, .14, .002, 18).aim(a + d * .1, b) + cyl(.018, .04, .003, 16).aim(a, b) + cyl(.018, .04, .003, 16).aim(b - d * .04, b), 'steel', 'steering/intermediate', 'steering', (.05, .12, .1))


def axle(c):
    """The solid axle: a tube with the final drive in its middle; it lifts and leans with its two wheels."""
    A, B = c.add, c.both; O = np.array([XR, 0, RW]); G = 'rear_axle'; c.group(G, 'car', O, S, solid=1); leaf = SP['rear'] == 'leaf'
    for s, k in (('L', 1), ('R', -1)): c.group('upright_R' + s, G, (XR, k * YR, RW), S)
    def F(P):
        q = P - O; x, y, z = q.T; d = np.hypot(x, z) - np.interp(np.abs(y), [0, .16, .24, YR], [.070, .062, .043, .041]); d = np.maximum(d, np.abs(y) - YR + .085); d = smin(d, np.sqrt((x * .92) ** 2 + (y * .95) ** 2 + z * z) - .142, .045); d = smin(d, dcap(q, (0, 0, 0), (.215, 0, -.004), .066, .046), .04); d = smin(d, np.maximum(np.abs(x + .075) - .007, np.hypot(y, z) - .148), .01); return smin(d, np.maximum(np.abs(np.abs(y) - YR + .092) - .008, np.hypot(x, z) - .070), .01)
    A('rear_axle/housing', solid(F, O - (.20, YR, .19), O + (.26, YR, .19), .0088, .30), 'cast_iron', G, S, (0, 0, -.50), dirt=.8); A('rear_axle/housing', join([bolt(.009).rot('y', -90).at(XR - .083, .138 * np.cos(a), RW + .138 * np.sin(a)) for a in np.arange(10) * np.pi / 5]) + cyl(.016, .012, .002, 6, 'x').at(XR - .155, .03, RW - .03), 'bolt')
    top = float(rail(XR)[2]); y = T.get('ys', YB + .02)
    if leaf:
        z0 = RW + .075; za = T.get('eye', ZF - .03); xf, xr = XR + .62, XR - .66; mid_ = np.array([XR, y, z0])
        for s, nm, e in ((1, 'front', np.array([xf, y, za])), (-1, 'rear', np.array([xr, y, za - .015]))):      # each half of the pack points from its eye to the axle
            g = []
            for i in range(5):                          # the leaves, each shorter than the one above
                u = np.linspace(0 if i == 0 else .10 + .19 * i, 1, 14); p = e + (mid_ - e) * u[:, None]; p[:, 2] = e[2] + (z0 - e[2]) * (1 - (1 - u) ** 2) - .0095 * i; p = np.vstack([p, p[-1:] + (-s * .03, 0, 0)]); g.append(sweep(p, rrect(.062, .0085, .002, 2), up=(0, 0, 1)))
            B('spring_R#/leaf_' + nm, join(g) + cyl(.024, .064, .003, 24, 'y', hole=.012).at(e[0], y - .032, e[2]), 'spring', 'car', S, (s * .2, .15, -.30), a=e, ap='car', b=mid_, bp=G, stretch=1, dirt=.7); B('spring_R#/eye_' + nm, cyl(.012, .096, .002, 14, 'y').at(e[0], y - .048, e[2]) + bolt(.012).rot('x', -90).at(e[0], y + .048, e[2]), 'bolt', 'car', S, (s * .2, .2, -.20))
            r = rail(e[0]); B('spring_R#/hanger_' + nm, join([ext(outline([(e[0] - .045, r[2] - .02, .02), (e[0] + .045, r[2] - .02, .02), (e[0] + .026, e[2] - .026, .02), (e[0] - .026, e[2] - .026, .02)]), .006, .0015, axis='y').at(0, y + d, 0) for d in (.044, -.038)]), 'steel_black', 'car', S, (s * .2, .15, -.10), dirt=.7)
        B('spring_R#/u_bolts', join([tube(bend([(XR + d, y - .042, RW - .075), (XR + d, y - .042, RW + .095), (XR + d, y + .042, RW + .095), (XR + d, y + .042, RW - .075)], .02), .0065, 10) for d in (-.055, .055)]), 'zinc', G, S, (0, .1, -.05)); B('spring_R#/plate', box(.17, .125, .012, .004, (XR, y, RW - .058)) + box(.13, .07, .055, .008, (XR, y, RW + .052)), 'steel_black', G, S, (0, .1, -.62), dirt=.7)
    else:
        s0 = np.array([XR + .02, y - .02, RW + .06]); B('rear_axle/spring_seat_#', lathe([(.02, 0), (.074, 0), (.080, .014), (.076, .014), (.070, .005), (.02, .005)], 32).at(*(s0 - (0, 0, .006))), 'steel_black', G, S, (0, .1, -.40)); coil(c, 'spring_R#/spring', s0, s0 + (0, 0, top - .05 - s0[2] + .10), .066, G, .0078, 5.6)
        rod(c, 'rear_links/lower_#', (XR + .80, y - .03, ZF - .10), (XR + .03, y + .02, RW - .055), .018, o=(.25, .2, -.40), bp=G); rod(c, 'rear_links/upper_#', (XR + .52, y - .13, ZF + .06), (XR + .02, y - .16, RW + .105), .016, o=(.25, .1, -.10), bp=G); a, b = np.array([XR - .13, YB - .05, RW + .13]), np.array([XR - .13, -(YR - .22), RW + .06]); h = np.linalg.norm(b - a); A('rear_links/panhard', (cyl(.0150, h, .002, 18) + cyl(.024, .044, .003, 22, 'x', hole=.01).at(-.022, 0, 0) + cyl(.024, .044, .003, 22, 'x', hole=.01).at(-.022, 0, h)).aim(a, b), 'steel_black', 'car', S, (-.3, 0, -.30), a=a, ap='car', b=b, bp=G, dirt=.6)
    damper(c, 'damper_R#', (XR - .09 if leaf else XR - .12, y - .11, RW - .05), (XR - .27 if leaf else XR - .20, y - .15, top + .13), G, r=.027); tube_ = tube(bend([(XR + .035, YR - .18, RW + .055), (XR + .035, .12, RW + .060), (XR + .05, .06, RW + .12)], .03), .0026, 8); A('rear_axle/brake_pipe', tube_, 'line', G, S, (0, 0, -.40))


def exhaust(c):
    """Down from the manifold on the right, along inside the right rail, a silencer between the frames, over the axle and out behind the wheel."""
    from exhaust import can, hanger, flange
    A = c.add; Sx = 'exhaust'; p0 = np.array(T['exhaust']); r = .0290; z = ZF - .045; q = lambda x: rail(x) * [1, -1, 1]; dn = lambda d: (0, -.05, -d); xs = XR + 1.75; tail = np.array(T.get('tip', (X0 - .05, -YB - .10, ZF - .08)))
    A('exhaust/front_pipe', tube(bend([p0, p0 + (-.05, -.02, -.16), (p0[0] - .30, -.22, z), (xs + .42, -.20, z)], .08, 8), r, 22), 'cat_steel', 'car', Sx, dn(.40), rust=1); k = np.array([xs + .22, -.195, z]); A('exhaust/catalyst', lathe([(.030, -.20), (.066, -.15), (.070, -.13), (.070, .13), (.066, .15), (.030, .20)], 40, 'x').at(*k), 'cat_steel', 'car', Sx, dn(.45), rust=1); A('exhaust/flanges', flange(k + (.20, 0, 0), (1, 0, 0), r) + flange(k + (-.20, 0, 0), (-1, 0, 0), r), 'steel', 'car', Sx, dn(.48))
    m = np.array([xs - .32, .13, z + .01]); A('exhaust/link_pipe', tube(bend([k + (-.2, 0, 0), k + (-.28, 0, 0), m + (.30, 0, 0), m + (.2, 0, 0)], .08, 7), r, 22), 'stainless', 'car', Sx, dn(.45)); A('exhaust/silencer', can(m, 'x', .125, .078, .235), 'stainless', 'car', Sx, dn(.52))
    zt = float(rail(XR)[2]) + .0; A('exhaust/tail_pipe', tube(bend([m + (-.23, .0, 0), m + (-.33, .02, 0), (XR + .28, .27, ZF + .01), (XR + .02, .27, max(zt + .02, RW + .20)), (XR - .24, .28, ZF - .01), (XR - .42, tail[1] * -1 * .8 if tail[1] > 0 else .28, ZF - .06), tail * [1, 1, 1] if tail[1] > 0 else (tail[0], .30, tail[2])], .10, 8), .0265, 20), 'stainless', 'car', Sx, dn(.45)); e = np.array(tail if tail[1] > 0 else (tail[0], .30, tail[2])); A('exhaust/tip', lathe([(.0275, 0), (.0325, 0), (.0325, .10), (.0310, .103), (.0290, .10), (.0290, .01)], 32).aim(e + (.05, 0, 0), e + (-.05, 0, -.01)), 'chrome', 'exhaust/tail_pipe', Sx, (-.25, 0, -.45))
    for i, h in enumerate((k + (-.24, 0, .06), m + (.18, .10, .08), m + (-.2, .10, .08), (XR - .24, .31, ZF + .05))): a, b = hanger(h, .05); A('exhaust/hanger_%d' % (i + 1), a, 'rubber', 'car', Sx, dn(.30)); A('exhaust/hanger_%d' % (i + 1), b, 'steel_black')


def build(c): frame(c); wishbones(c); axle(c); exhaust(c)

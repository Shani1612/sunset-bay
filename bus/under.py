"""Underneath: the frame, the axles on their air springs, the wheels, the engine or the motor, the tanks."""
from shell import *


def wheel_shapes(R=.478, w=.275, rim=.286):
    """The tyre (tread and walls apart), the rim's outer and inner forms, a nut; about the y axis, the outside at +y."""
    h = w / 2; N = 180; pr = np.array([(R - .012, -h * .97), (R - .004, -h * .86), (R, -h * .70), (R + .001, 0), (R, h * .70), (R - .004, h * .86), (R - .012, h * .97)])
    ys = np.unique(np.r_[np.linspace(-h * .97, h * .97, 25), [c + e for c in (-h * .52, -h * .175, h * .175, h * .52) for e in (-.0085, -.0055, .0055, .0085)]]); r = np.interp(ys, pr[:, 1], pr[:, 0]); g = np.zeros((N, len(ys)))
    for c in (-h * .52, -h * .175, h * .175, h * .52): g[:, np.abs(ys - c) < .006] = .013
    i = np.arange(N)[:, None]; g = np.maximum(g, np.where((i % 5 == 0) & (np.abs(ys) > h * .60), .009, 0)); g = np.maximum(g, np.where((i % 5 == 2) & (np.abs(ys) < h * .5), .004, 0)); a = 2 * np.pi * i / N; rr_ = r - g; m = len(ys)
    V = np.stack([rr_ * np.cos(a), np.broadcast_to(ys, rr_.shape), rr_ * np.sin(a)], -1).reshape(-1, 3); I, J = [q.ravel() for q in np.meshgrid(np.arange(N), np.arange(m - 1), indexing='ij')]; K = (I + 1) % N; tr = Geo(V, np.vstack([np.column_stack([I * m + J, I * m + J + 1, K * m + J + 1]), np.column_stack([I * m + J, K * m + J + 1, K * m + J])]))
    wall = [(R - .012, h * .97), (R - .025, h * 1.0), (R - .06, h * 1.02), (R - .10, h * 1.04), (R - .135, h * 1.0), (rim + .022, h * .88), (rim + .006, h * .80), (rim - .004, h * .78)]; k = lathe(wall, 72, 'y'); wall_o = k; wall_i = k.flip()
    for q in (.03, .052, .118): k = k + lathe([(R - q, h * (1.0 + q * .4) - .002), (R - q - .002, h * (1.0 + q * .4) + .0025), (R - q - .005, h * (1.0 + q * .4) + .002), (R - q - .006, h * (1.0 + q * .4) - .002)], 72, 'y')
    # the disc: bulging out on the front wheels, deep on the rear; ten holes, ten nuts on a 335 mm circle
    hb = .1405; d = h * .92
    def disc(z0, z1): return [(rim - .004, z1 + .012), (rim - .012, z1 + .016), (rim - .020, z1 + .004), (rim - .030, z1 - .05), (rim - .045, z0 - .022), (.215, z0 - .006), (.196, z0), (hb, z0), (hb, z0 - .012), (.19, z0 - .012), (.21, z0 - .018), (rim - .055, z0 - .034)]
    def holes(g, z0, n=10, r0=.231, hr=.024):
        return g
    face = lathe(disc(.120, h * .80), 80, 'y'); back = lathe([(rim - .004, -h * .80), (rim - .02, -h * .78), (rim - .036, -.05), (rim - .036, .05), (rim - .02, h * .74)], 60, 'y')
    hole = join([lathe([(0, .0012), (.021, .0012), (.026, 0)][::-1], 14, 'y').at(.2305 * np.cos(q), 0, .2305 * np.sin(q)) for q in 2 * np.pi * (np.arange(10) + .5) / 10])
    nut = cyl(.0255, .006, .001, 20, 'y') + ext(np.column_stack([.0185 * np.cos(np.radians(np.arange(6) * 60)), .0185 * np.sin(np.radians(np.arange(6) * 60))]), .026, .002, axis='y').at(0, .030, 0) + cyl(.0105, .040, .002, 12, 'y')
    return tr, k, wall_i, face, back, hole, nut


def wheels(b):
    S = b.S; k = S['wheel'][0] / .478 if S.get('van') else 1; tr, wo, wi, face, back, hole, nut = wheel_shapes(*(q / k for q in S['wheel'])); hb = .1405
    for ax in S['axle']:
        x, R, n = ax['x'], S['wheel'][0], ax['n']; front = ax['steer']; b.group('axle_' + n, 'car', (x, 0, ax.get('z', R)), 'axles', axle=1)
        for sd, sg in (('left', 1), ('right', -1)):
            yw = ax['y']; hn = 'hub_%s_%s' % (n, sd); b.group(hn, 'axle_' + n, (x, sg * (yw - (0 if front else .16 * k)), R), 'axles', **({'steer': 1 if x > 0 else -1} if front else {}))
            W = 'wheel_%s_%s' % (n, sd); b.group(W, hn, (x, sg * yw, R), 'wheels', wheel=round(R, 4)); P = lambda g: (g if sg > 0 else g.flip()).scale(k).at(x, sg * yw, R); o = lambda d: (0, sg * d, 0); put = lambda nm, g, m, d, par=W: b.add(nm, P(g), m, par, 'wheels', o(d))
            dz = 0 if front else -(.120 + .062)                 # the rear wheels' discs sit deep: outer face to face with the inner one
            put(W + '_tyre', tr, 'tread', 1.1); put(W + '_tyre', wo, 'rubber', 0); put(W + '_tyre', wi, 'rubber', 0)
            f = face if front else rear_disc([q / k for q in S['wheel']]); put(W + '_rim', f, ax.get('rim', 'satin'), .85); put(W + '_rim', back, 'satin_dark', 0); z = .120 if front else -.046; put(W + '_rim', hole.at(0, z - .004, 0), 'void', 0)
            nn = 6 if S.get('van') else 10
            for i in range(nn): q = 2 * np.pi * i / nn; put('%s_nut_%d' % (W, i + 1), nut.at(.1675 * np.cos(q), z, .1675 * np.sin(q)), 'zinc', 1.4)
            cap = lathe([(0, z + .075), (.06, z + .074), (.095, z + .062), (.108, z + .03), (.112, z), (.139, z), (.139, z - .03)][::-1], 40, 'y') if front else lathe([(0, z + .16), (.085, z + .158), (.105, z + .145), (.110, z + .05), (.122, z + .045), (.125, z), (.139, z), (.139, z - .03)][::-1], 40, 'y'); put(W + '_hub_cap', cap, 'steel', 1.25)
            if not front:
                put(W + '_hub_cap', join([cyl(.009, .012, .002, 8, 'y').at(.092 * np.cos(q), z + .150, .092 * np.sin(q)) for q in np.linspace(0, 2 * np.pi, 8, endpoint=False)]), 'zinc', 0); W2 = 'wheel_%s_%s_inner' % (n, sd); g_ = lambda g: g.at(0, -.325, 0); put(W2 + '_tyre', g_(tr), 'tread', .45, W); put(W2 + '_tyre', g_(wo), 'rubber', 0, W); put(W2 + '_tyre', g_(wi), 'rubber', 0, W); put(W2 + '_rim', g_(rear_disc([q / k for q in S['wheel']]).flip()), 'satin_dark', .30, W); put(W2 + '_rim', g_(back), 'satin_dark', 0, W)
            put(W + '_valve', tube(smooth_path([(.225, z - .03, 0), (.240, z + .02, 0), (.246, z + .05, 0)], 5), .005, 8), 'brass', 1.3)
            # the brake: a disc and its caliper, on the hub
            yi = .015 if front else -.36; bk = lambda g: P(g.at(0, yi, 0)); b.add(hn + '_brake_disc', bk(lathe([(.10, -.022), (.215, -.022), (.215, -.004), (.19, -.002), (.19, .002), (.215, .004), (.215, .022), (.10, .022)], 48, 'y')), 'disc_face', W, 'axles', o(.12)); b.add(hn + '_caliper', bk(box(.16, .15, .22, .03).at(-.19, 0, .03) + cyl(.075, .13, .01, 20, 'y').at(-.19, -.20, .06)), 'cast_iron', hn, 'axles', (-.4, sg * .05, .1))


def rear_disc(w):
    R, wd, rim = w; h = wd / 2; return lathe([(rim - .004, h * .80 + .012), (rim - .012, h * .80 + .016), (rim - .020, h * .80), (rim - .034, h * .3), (rim - .040, -.02), (.222, -.040), (.205, -.046), (.1405, -.046), (.1405, -.058), (.215, -.058), (rim - .05, -.03)], 80, 'y')


def under(b):
    S, K = b.S, b.k; R = S['wheel'][0]; fl = S['floor'] - .05; U = S['under']; w = K.W
    # two long beams low between the wheels, with cross members; a ladder up front and at the back
    L = lambda x0, x1, y, z, h=.12, t=.06: ext(rrect(h, t, .008, 3), x1 - x0, .002, holes=[rrect(h - .016, t - .016, .004, 2)], axis='x')._map([[1, 0, 0], [0, 0, 1], [0, 1, 0]]).at(x0, y, z)
    # (the frame lies between the floor's plate and the body's lower edge, as deep as there is room, and where that edge climbs at the tail the beams end)
    fz, sl = S['floor'] - .068, lambda x: float(S['sill'](x)); up = lambda x: sl(x) - sl(0) > .04
    room = float(np.clip(fz - sl(0) + .02, .04, .12)); hc = min(room, .10); X0 = lambda x0, x1: min([x for x in np.linspace(x0, x1, 40) if not up(x)] or [x0])
    for i, (x0, x1, y, z) in enumerate(U['beams']):
        for sd, sg in (('left', 1), ('right', -1)): b.add('beam_%d_%s' % (i + 1, sd), L(X0(x0, x1), x1, sg * y, max(min(z, fz - room / 2), fz - room / 2 if room < .12 else 0), h=room), 'steel_black', 'chassis', 'chassis', (0, .15 * sg, -.45))
    for i, (x, y, z) in enumerate(U['cross']): b.add('cross_member_%02d' % (i + 1), box(.05, 2 * y, hc, .006).at(x, 0, max(z, sl(x) + .075) if up(x) else fz - hc / 2), 'steel_black', 'chassis', 'chassis', (0, 0, -.5))
    n = {}
    for ax in S['axle']:
        x, a = ax['x'], ax['n']; A = 'axle_' + a; y = ax['y']; nb = 2 if ax['steer'] else 4
        if ax['steer']:
            P = bend([(x, y - .20, R), (x, y - .30, R - .02), (x, .50, R - .22), (x, -.50, R - .22), (x, -y + .30, R - .02), (x, -y + .20, R)], .12, 6); b.add(A + '_beam', sweep(P, rrect(.10, .12, .02, 4), up=(1, 0, 0)), 'cast_iron', A, 'axles', (0, 0, -.55))
            for sd, sg in (('left', 1), ('right', -1)): b.add('hub_%s_%s_knuckle' % (a, sd), (cyl(.045, .30, .006, 20).at(x, sg * (y - .19), R - .15) + cyl(.06, .14, .006, 20, 'y').at(x, sg * (y - .17) - .07, R) + box(.30, .05, .04, .01).at(x - .15, sg * (y - .22), R - .10)), 'cast_iron', 'hub_%s_%s' % (a, sd), 'axles', (0, .1 * sg, -.3))
            b.add(A + '_track_rod', tube([(x - .28, y - .22, R - .10), (x - .28, -y + .22, R - .10)], .020, 12), 'steel', A, 'axles', (-.3, 0, -.45)); b.add('steering_box', box(.26, .22, .24, .03).at(x + .45, .66, .50) + cyl(.05, .16, .005, 18).at(x + .45, .66, .60), 'cast_iron', 'chassis', 'axles', (.3, 0, -.2)); b.add('drag_link', tube([(x + .41, .70, .40), (x + .06, y - .30, R - .06)], .018, 10), 'steel', 'chassis', 'axles', (.2, 0, -.3))
        elif ax.get('drive', 1):
            # a portal axle: low in the middle, its differential to the left
            P = bend([(x, y - .33, R), (x, y - .42, R - .02), (x, .52, R - .25), (x, -.52, R - .25), (x, -y + .42, R - .02), (x, -y + .33, R)], .10, 6); b.add(A + '_beam', sweep(P, rrect(.17, .13, .035, 5), up=(1, 0, 0)), 'cast_iron', A, 'axles', (0, 0, -.55)); e = ax.get('diff', .42); b.add(A + '_differential', lathe([(0, -.20), (.10, -.19), (.18, -.10), (.20, 0), (.18, .10), (.10, .19), (0, .20)][::-1] if 0 else [(0, .20), (.10, .19), (.18, .10), (.20, 0), (.18, -.10), (.10, -.19), (0, -.20)][::-1], 30, 'y').at(x, e, R - .10) + cyl(.09, .28, .01, 22, 'x').at(x - .38, e, R - .10), 'cast_iron', A, 'axles', (0, .1, -.65))
            for sd, sg in (('left', 1), ('right', -1)): b.add('hub_%s_%s_drive' % (a, sd), cyl(.17, .16, .02, 30, 'y').at(x, sg * (y - .44) - .08, R - .02), 'cast_iron', A, 'axles', (0, .2 * sg, -.2))
        else:
            P = bend([(x, y - .33, R), (x, y - .42, R - .02), (x, .52, R - .25), (x, -.52, R - .25), (x, -y + .42, R - .02), (x, -y + .33, R)], .10, 6); b.add(A + '_beam', sweep(P, rrect(.14, .13, .03, 5), up=(1, 0, 0)), 'cast_iron', A, 'axles', (0, 0, -.55))
        # the air springs, the dampers, the links; they stretch as the bus kneels
        for sd, sg in (('left', 1), ('right', -1)):
            for j, dx in enumerate((-.0,) if nb == 2 else (-.42, .42)):
                yy = sg * (y - .42 if ax['steer'] else y - .52); q = (x + (dx if dx else -.0), yy); zt = S['floor'] + .30; zb = R - .10 if not ax['steer'] else R - .02; nm = 'air_spring_%s_%s%s' % (a, sd, '' if nb == 2 else '_%d' % (j + 1)); h = zt - zb
                b.add(nm, lathe([(.10, 0), (.115, .02), (.132, h * .22), (.128, h * .42), (.112, h * .5), (.128, h * .58), (.132, h * .80), (.115, h - .02), (.09, h)][::-1], 28).at(q[0], q[1], zb), 'air_bag', 'chassis', 'axles', (0, .05 * sg, .25), pivot=(q[0], q[1], zb), a=(q[0], q[1], zb), b=(q[0], q[1], zt), ap=A, bp='chassis', stretch=1); b.add(nm + '_plate', cyl(.10, .02, .004, 24).at(q[0], q[1], zb - .02) + (box(abs(dx) + .05, .10, .05, .01).at(x + dx / 2, yy, zb - .045) if dx else box(.2, .16, .04, .01).at(x, yy, zb - .04)), 'cast_iron', A, 'axles', (0, .05 * sg, -.2))
                d0, d1 = (q[0] + (.20 if dx >= 0 else -.20), yy - sg * .06, zb - .04), (q[0] + (.23 if dx >= 0 else -.23), yy - sg * .08, zt - .0); dn = 'damper_%s_%s%s' % (a, sd, '' if nb == 2 else '_%d' % (j + 1)); b.add(dn, tube([d0, np.array(d0) * .42 + np.array(d1) * .58], .032, 14) + tube([np.array(d0) * .6 + np.array(d1) * .4, d1], .016, 10), 'satin_dark', 'chassis', 'axles', (.1, .05 * sg, .1), pivot=d0, a=d0, b=d1, ap=A, bp='chassis')
            r0, r1 = (x + .02, sg * .56, R - .24 if ax['steer'] else R - .16), (x + (-.85 if ax['steer'] else .85), sg * .50, .30); b.add('link_%s_%s' % (a, sd), tube([r0, r1], .024, 12) + cyl(.04, .07, .004, 16, 'y').at(r0[0], r0[1] - .035, r0[2]), 'steel_black', 'chassis', 'axles', (0, 0, -.35), pivot=r1, a=r1, b=r0, ap='chassis', bp=A)
    for i, t in enumerate(U['tanks']):
        if t['k'] == 'air': b.add('air_tank_%d' % (i + 1), lathe([(0, 0), (.07, .012), (t['r'] * .96, .05), (t['r'], .09), (t['r'], t['l'] - .09), (t['r'] * .96, t['l'] - .05), (.07, t['l'] - .012), (0, t['l'])], 26, 'x').at(*t['p']) + join([lathe([(t['r'] + .001, 0), (t['r'] + .005, 0), (t['r'] + .005, .03), (t['r'] + .001, .03)], 26, 'x').at(t['p'][0] + q, *t['p'][1:]) for q in (t['l'] * .25, t['l'] * .7)]), 'steel_black', 'chassis', 'chassis', (0, 0, -.6))
        else: s = t['s']; b.add(t['n'], box(*s, .03).at(*t['p']) + join([box(.04, s[1] + .01, s[2] + .01, .004).at(t['p'][0] + q * s[0], *t['p'][1:]) for q in (-.3, .3)]), t.get('m', 'tank'), 'chassis', 'chassis', (0, np.sign(t['p'][1]) * .3, -.5))
    b.add('air_pipes', join([hose([(x, y, fl - .04) for x, y in p], .007, 6, 4) for p in U['pipes']]), 'line', 'chassis', 'chassis', (0, 0, -.7)); b.add('cable_loom', join([hose([(x, y + .05, fl - .05) for x, y in p], .012, 6, 4) for p in U['pipes'][:1]]), 'cable', 'chassis', 'chassis', (0, 0, -.7))
    for ax in S['axle']:                                        # mud flaps behind the wheels
        for sd, sg in (('left', 1), ('right', -1)): b.add('mud_flap_%s_%s' % (ax['n'], sd), box(.008, .34 if ax['steer'] else .60, .30, .002).at(ax['x'] - S['arch'][0] - .02, sg * (w - .19 if ax['steer'] else w - .33), .32), 'rubber', 'chassis', 'chassis', (-.15, .1 * sg, -.2))
    {'diesel': diesel, 'electric': electric}[S['power']](b)


def diesel(b):
    """An upright six in the left rear corner behind its door, the gearbox in front of it, the shaft to the axle, the exhaust."""
    E = b.S['engine']; x, y, z = E['p']; o = lambda *q: q; add = lambda n, g, m, out: b.add(n, g, m, 'chassis', 'engine', out); X = lambda g: g.at(x, y, z)
    add('engine_block', X(box(1.02, .30, .46, .03).at(0, 0, .36)) + X(join([box(.03, .33, .40, .006).at(q, 0, .36) for q in np.linspace(-.46, .46, 9)])), 'cast_iron', o(-1.2, 0, 0)); add('engine_sump', X(box(.98, .26, .16, .05).at(0, 0, .08)), 'steel_black', o(-1.2, 0, -.3)); add('engine_head', X(box(1.0, .27, .12, .02).at(0, 0, .65)), 'alu_cast', o(-1.2, 0, .15)); add('valve_cover', X(box(.98, .23, .10, .035).at(0, 0, .76) + join([bolt(.010, .008).at(q, sg * .095, .811) for q in np.linspace(-.42, .42, 7) for sg in (1, -1)])), 'cover', o(-1.2, 0, .32))
    for i, q in enumerate(np.linspace(-.41, .41, 6)): add('injector_%d' % (i + 1), X(cyl(.016, .07, .003, 12).at(q, .02, .80) + hose([(q, .02, .86), (q + .01, .10, .88), (q + .02, .165, .74)], .005, 7, 6)), 'steel', o(-1.2, 0, .5))
    add('exhaust_manifold', X(tube([(-.46, -.20, .62), (.46, -.20, .62)], .045, 14) + join([tube([(q, -.12, .64), (q, -.20, .62)], .030, 10) for q in np.linspace(-.41, .41, 6)])), 'cast_iron', o(-1.2, -.3, .1)); add('turbocharger', X(lathe([(.03, 0), (.10, .01), (.125, .05), (.10, .09), (.05, .11)][::-1], 26, 'x').at(.02, -.30, .54) + tube([(.02, -.30, .54), (.02, -.20, .60)], .035, 12)), 'cast_iron', o(-1.2, -.5, .1)); add('turbocharger', X(lathe([(.03, 0), (.09, .01), (.11, .04), (.09, .08), (.045, .11)][::-1], 26, 'x').at(.16, -.30, .54)), 'alu_cast', None)
    add('air_filter', X(lathe([(0, 0), (.14, .01), (.15, .04), (.15, .40), (.14, .43), (0, .44)], 30, 'x').at(-.30, -.12, 1.10)), 'plastic', o(-1.2, 0, .8)); add('intake_pipe', X(hose([(.16, -.12, 1.10), (.30, -.18, 1.02), (.34, -.30, .80), (.27, -.30, .55)], .045, 14, 8, 6)), 'rubber', o(-1.2, -.2, .7)); add('belt_drive', X(lathe([(.02, 0), (.09, 0), (.095, .008), (.085, .016), (.095, .024), (.09, .032), (.02, .032)][::-1], 30, 'x').at(-.55, 0, .16) + lathe([(.02, 0), (.05, 0), (.055, .016), (.05, .032), (.02, .032)][::-1], 24, 'x').at(-.55, .16, .50) + lathe([(.02, 0), (.06, 0), (.065, .016), (.06, .032), (.02, .032)][::-1], 24, 'x').at(-.55, -.14, .44)), 'steel', o(-1.5, 0, 0)); add('alternator', X(cyl(.085, .20, .012, 24, 'x').at(-.52, .22, .50)), 'alu_cast', o(-1.3, .3, 0))
    q = E['rad']; add('radiator', box(*q['s'], .015).at(*q['p']), 'fins', o(-1.0, .8, .1)); add('radiator', join([box(q['s'][0], .05, .05, .01).at(q['p'][0], q['p'][1], q['p'][2] + sg * q['s'][2] / 2) for sg in (1, -1)]), 'plastic', None); add('gearbox', lathe([(0, 0), (.19, .005), (.20, .05), (.20, .16), (.17, .22), (.165, .46), (.12, .52), (.06, .56), (0, .565)], 30, 'x').at(*E['gear']) + box(.34, .30, .09, .02).at(E['gear'][0] + .28, E['gear'][1], E['gear'][2] - .17), 'alu_cast', o(-.8, 0, -.5))
    a, c = np.array(E['shaft'][0]), np.array(E['shaft'][1]); add('prop_shaft', tube([a, c], .042, 18) + join([lathe([(.03, -.03), (.062, -.02), (.062, .02), (.03, .03)][::-1], 18).aim(e, e + (c - a)) for e in (a, c)]), 'steel_black', o(0, 0, -.55)); s = E['silencer']; add('silencer', ext(rrect(s['s'][1], s['s'][2], .07, 5), s['s'][0], .02, axis='x').at(s['p'][0] - s['s'][0] / 2, s['p'][1], s['p'][2]), 'stainless', o(-.8, -.4, -.4)); add('tail_pipe', tube(bend([np.array(q, float) for q in E['pipe']], .08, 6), .045, 16), 'stainless', o(-1.0, -.2, -.3)); add('exhaust_pipe', tube(bend([(x + .04, y - .30, z + .50), (x + .04, y - .42, z + .3), (s['p'][0] + .1, s['p'][1] + .02, s['p'][2] + .05)], .08, 5), .045, 14), 'stainless', o(-1.0, -.3, 0))


def electric(b):
    E = b.S['engine']; add = lambda n, g, m, out: b.add(n, g, m, 'chassis', 'engine', out); x, y, z = E['p']
    add('drive_motor', lathe([(0, 0), (.13, .005), (.19, .03), (.20, .06), (.20, .44), (.19, .47), (.10, .50), (0, .505)], 40, 'x').at(x, y, z) + join([lathe([(.200, 0), (.212, .002), (.212, .008), (.200, .010)], 40, 'x').at(x + q, y, z) for q in np.arange(.08, .43, .035)]), 'alu_cast', (-.6, 0, -.5)); add('drive_motor', box(.20, .16, .10, .015).at(x + .25, y + .02, z + .23), 'orange_hv', None)
    a, c = np.array(E['shaft'][0]), np.array(E['shaft'][1]); add('prop_shaft', tube([a, c], .042, 18), 'steel_black', (0, 0, -.55))
    for i, q in enumerate(E['boxes']): add(q['n'], box(*q['s'], .02).at(*q['p']) + join([box(q['s'][0] - .06, .008, .012, .002).at(q['p'][0], q['p'][1] + q['s'][1] / 2, q['p'][2] + e) for e in np.linspace(-q['s'][2] * .35, q['s'][2] * .35, 6)]), q.get('m', 'alu_cast'), tuple(q.get('o', (-1.0, 0, .1 * i))))
    for i, p in enumerate(E['hv']): add('high_voltage_cable_%d' % (i + 1), hose([tuple(q) for q in p], .017, 10, 8), 'orange_hv', (-.9, .1 * i, .2))

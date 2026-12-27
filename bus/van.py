"""What a minibus built on a van has instead of a bus's: its place under the windscreen, its running gear, its grille; and its leaning walls."""
from shell import *
from kit import rrect


def van_front(b):
    """The inside of the front: the doors' linings, the shelf under the glass, the console, the mirror."""
    S, K = b.S, b.k; D = S['inside']['driver']; xd = D['dash']; z = D['z']
    for k, sg, sd in (('L', 1, 'left'), ('R', -1, 'right')):
        q = K.view(k, [(1.08, .42), (1.78, .42), (1.90, 1.0), (1.86, 1.40), (1.80, 1.34), (1.57, 1.02), (1.08, 1.10)]); m = K.mesh(q, -.060); n = 'front_door_lining_' + sd; b.add(n, Geo(m[0], m[2][:, ::-1], -m[1]), 'liner_dark', 'body', 'interior', (0, .4 * sg, 0)); b.add(n, tube(bend([(1.25, sg * (K.W - .06), .92), (1.25, sg * (K.W - .11), .92), (1.55, sg * (K.W - .11), .95), (1.55, sg * (K.W - .06), .95)], .03, 5), .014, 10), 'plastic', 'body', 'interior'); b.add(n, box(.5, .05, .12, .02).at(1.38, sg * (K.W - .085), .62), 'plastic', 'body', 'interior')
    b.add('front_shelf', ext(np.array([(xd + .14, -.84), (xd + .52, -.80), (xd + .62, -.45), (xd + .66, 0), (xd + .62, .45), (xd + .52, .80), (xd + .14, .84)]), .03, .008).at(0, 0, 1.425), 'dash', 'body', 'interior', (.4, 0, .3))
    b.add('front_wall', box(.03, 1.70, .92, .01).at(xd + .46, 0, .92), 'dash', 'body', 'interior', (.5, 0, 0))
    b.add('centre_console', box(.24, .34, .46, .04).rot('y', 14).at(xd + .05, 0, 1.16), 'dash', 'body', 'interior', (.2, 0, .5)); b.add('centre_console', box(.012, .22, .13, .006).rot('y', 14).at(xd - .085, 0, 1.27), 'gloss_black', 'body', 'interior'); b.add('gear_lever', tube([(xd - .05, -.02, 1.02), (xd - .13, -.02, 1.12)], .010, 8) + cyl(.024, .05, .015, 14).aim((xd - .12, -.02, 1.105), (xd - .16, -.02, 1.16)), 'plastic_sm', 'body', 'interior', (.1, 0, .5))
    b.add('coin_tray', box(.17, .22, .05, .012).at(xd - .02, -.12, 1.50), 'plastic', 'body', 'interior', (.2, 0, .6)); t = K.lift(K.end([[0, 2.0]]), -.10)[0]; b.add('inner_mirror', box(.03, .26, .08, .012).at(t[0] - .05, 0, 1.98), 'plastic_sm', 'body', 'interior', (.1, 0, .6))
    for sg, sd in ((1, 'left'), (-1, 'right')): p = K.lift(K.end([[sg * .42, 2.05]]), -.06)[0]; b.add('sun_visor_' + sd, box(.012, .52, .17, .005).rot('y', 40).at(p[0] - .06, sg * .42, 2.00), 'liner', 'body', 'interior', (.1, 0, .6))
    q = [K.mesh(K.view(k, r), -.052) for k, r in (('F', rr(-.80, 2.11, .80, 2.50, 0)), ('L', rr(.80, 2.14, 1.50, 2.44, 0)), ('R', rr(1.07, 2.14, 1.50, 2.44, 0)))]; b.add('front_headliner', join([Geo(m[0], m[2][:, ::-1], -m[1]) for m in q if m]), 'ceiling', 'body', 'interior', (.2, 0, .6))
    # the front passenger's seat stands with the others (cabin.py); the handle for getting in
    b.add('entry_handle', tube(bend([(1.03, -.60, .60), (1.03, -.30, .60), (1.03, -.30, 1.52), (1.03, -.60, 1.52)], .07, 6), .0165, 12), 'pole', 'body', 'interior', (0, .1, .3))


def grille_front(b):
    """The grille's dark opening with its bright bars, the lower intake, the lines of the bonnet and the vents before the glass."""
    K = b.k; out = (1.3, 0, 0); F = b.S['front']['grille']; on = lambda y, z, d: K.lift(K.end([[y, z]]), d)[0]
    for i, (z, w, h) in enumerate(F['bars']): Y = np.linspace(-w, w, 25); b.add('grille_bar_%d' % (i + 1), sweep([on(y, z - .012 * (y / w) ** 2, .010) for y in Y], rrect(h, .018, .006, 3), up=(0, 0, 1)), 'chrome' if i == 0 else 'lamp_silver', 'body', 'body', out)
    for i, z in enumerate(F['low']): b.add('intake_bar_%d' % (i + 1), sweep([on(y, z, .006) for y in np.linspace(-.35, .35, 15)], rrect(.010, .014, .003, 2), up=(0, 0, 1)), 'plastic', 'body', 'body', out)
    for sg, sd in ((1, 'left'), (-1, 'right')):
        q = K.view('F', np.array([(sg * .72, 1.392), (sg * .36, 1.392), (sg * .40, 1.350), (sg * .70, 1.350)])[::sg]); m = K.mesh(q, .002); b.add('bonnet_vent_' + sd, Geo(m[0], m[2], m[1]), 'net', 'body', 'body', out)


def van_under(b):
    """The running gear of a van: two rails, a beam and springs in front, a live axle on leaf springs behind, the tank, the exhaust; the engine under its bonnet."""
    S, K = b.S, b.k; R = S['wheel'][0]; w = K.W; C = lambda n, g, m, o=(0, 0, -.5), par='chassis', sys='chassis', **x: b.add(n, g, m, par, sys, o, **x); f, r = S['axle']
    L = lambda x0, x1, y, z, h, t: ext(rrect(h, t, .008, 3), x1 - x0, .002, axis='x')._map([[1, 0, 0], [0, 0, 1], [0, 1, 0]]).at(x0, y, z)
    for sg, sd in ((1, 'left'), (-1, 'right')):
        C('rail_' + sd, L(-3.62, -.42, sg * .44, .41, .12, .07) + L(1.10, 2.75, sg * .44, .41, .12, .07) + L(-.50, 1.18, sg * .44, .25, .08, .07) + join([box(.10, .072, .22, .008).at(x, sg * .44, .33) for x in (-.46, 1.14)]), 'steel_black', (0, .1 * sg, -.4)); C('sill_box_' + sd, L(-1.65, 1.62, sg * (w - .13), .36, .09, .08), 'steel_black', (0, .3 * sg, -.4))
        x = f['x']; A = 'axle_front'; H = 'hub_front_' + sd; b.add(H + '_knuckle', cyl(.04, .24, .006, 18).at(x, sg * (f['y'] - .20), R - .10) + cyl(.05, .13, .006, 18, 'y').at(x, sg * (f['y'] - .15) - .065, R), 'cast_iron', H, 'axles', (0, .1 * sg, -.3)); b.add('arm_front_' + sd, tube([(x + .20, sg * .36, R - .06), (x, sg * (f['y'] - .20), R - .10), (x - .24, sg * .36, R - .06)], .028, 12), 'cast_iron', A, 'axles', (0, .1 * sg, -.5))
        a, c = (x, sg * (f['y'] - .24), R + .02), (x, sg * (f['y'] - .30), .92); b.add('strut_front_' + sd, tube([a, c], .030, 14) + tube([np.array([x, sg * (f['y'] - .27) + .062 * np.cos(q), .56 + .028 * q / np.pi * 1.5]) + [.062 * np.sin(q), 0, 0] for q in np.linspace(0, 14 * np.pi / 2, 90)], .008, 7), 'satin_dark', 'chassis', 'axles', (0, .1 * sg, .2), pivot=a, a=a, b=c, ap=A, bp='chassis')
        x = r['x']; y = sg * .52; leaf = lambda l, d: sweep([(x + q * l, y, R - .115 - d + .10 * q * q * (l / .62)) for q in np.linspace(-1, 1, 21)], rrect(.010, .07, .002, 2), up=(0, 0, 1)); b.add('leaf_spring_' + sd, join([leaf(.64, 0), leaf(.50, .013), leaf(.36, .026), leaf(.22, .039)]) + join([box(.02, .09, .14, .004).at(x + e, y, R - .08) for e in (-.06, .06)]), 'steel_black', 'axle_rear', 'axles', (0, .2 * sg, -.4))
        a, c = (x - .12, sg * .42, R - .06), (x - .22, sg * .40, .49); b.add('damper_rear_' + sd, tube([a, np.array(a) * .4 + np.array(c) * .6], .028, 14) + tube([np.array(a) * .6 + np.array(c) * .4, c], .014, 10), 'satin_dark', 'chassis', 'axles', (0, .05 * sg, .1), pivot=a, a=a, b=c, ap='axle_rear', bp='chassis')
        for n, x, d in (('front', f['x'], .28), ('rear', r['x'], .44)): C('mud_flap_%s_%s' % (n, sd), box(.008, d, .26, .002).at(x - S['arch'][0] - .015, sg * (w - .03 - d / 2), .30), 'rubber', (-.15, .1 * sg, -.2))
    for i, (x, z) in enumerate(((2.55, .40), (1.35, .40), (.45, .25), (-.65, .40), (-1.45, .40), (-2.75, .40), (-3.5, .40))): C('cross_member_%d' % (i + 1), ext(rrect(.06, .09, .006, 3), .84, .002, axis='y').at(x, .42, z), 'steel_black')
    for i, (x0, x1, y0, y1, z) in enumerate(((-3.62, -.42, -.93, .93, .50), (-.42, 1.08, .04, .93, .50), (1.08, 1.72, -.93, .93, .50))): C('floor_plate_%d' % (i + 1), box(x1 - x0, y1 - y0, .012, .002).at((x0 + x1) / 2, (y0 + y1) / 2, z)._map(np.eye(3)), 'steel_body', (0, 0, -.3))
    b.add('axle_front_beam', box(.20, .74, .08, .02).at(f['x'], 0, R - .06), 'cast_iron', 'axle_front', 'axles', (0, 0, -.55)); b.add('axle_front_track_rod', tube([(f['x'] - .18, f['y'] - .16, R - .04), (f['x'] - .18, -f['y'] + .16, R - .04)], .014, 10), 'steel', 'axle_front', 'axles', (-.2, 0, -.45))
    b.add('axle_rear_beam', cyl(.052, 2 * (r['y'] - .34), .006, 22, 'y').at(r['x'], -(r['y'] - .34), R) + lathe([(0, .16), (.09, .15), (.15, .08), (.165, 0), (.15, -.08), (.09, -.15), (0, -.16)][::-1], 28, 'y').at(r['x'], 0, R) + cyl(.06, .22, .01, 18, 'x').at(r['x'], 0, R), 'cast_iron', 'axle_rear', 'axles', (0, 0, -.55))
    C('prop_shaft', tube([(r['x'] + .22, 0, R), (-.5, .10, .42), (1.30, .10, .44), (1.42, .02, .50)], .036, 16) + box(.05, .22, .10, .01).at(-.5, .10, .42), 'steel_black', (0, 0, -.65)); C('fuel_tank', box(1.0, .30, .20, .05).at(.50, .62 - .02, .40), 'tank', (0, .3, -.5)); C('battery_box', box(.42, .26, .18, .02).at(-.9, .62, .41), 'plastic', (0, .3, -.5)); C('air_conditioner_pipes', hose([(2.3, .30, .45), (.8, .33, .45), (-1.2, .33, .45), (-3.0, .30, .45)], .012, 8, 6), 'line', (0, 0, -.4))
    C('silencer', ext(rrect(.18, .30, .07, 5), .62, .02, axis='x').at(-1.15, -.24, .38)._map(np.eye(3)), 'stainless', (0, -.2, -.6)); C('exhaust_pipe', tube(bend([(2.0, -.22, .44), (1.12, -.24, .27), (-.40, -.24, .27), (-.53, -.24, .38)], .1, 6), .028, 14), 'stainless', (0, -.2, -.6)); C('tail_pipe', tube(bend([(-1.15, -.24, .38), (-1.6, -.24, .42), (-1.9, -.24, .465), (-2.5, -.24, .465), (-2.9, -.60, .40), (-3.72, -.62, .36)], .12, 6), .026, 14), 'stainless', (0, -.2, -.6))
    E = lambda n, g, m, o: b.add(n, g, m, 'chassis', 'engine', o); E('engine_block', box(.62, .34, .46, .04).at(2.30, 0, .70), 'cast_iron', (.6, 0, .6)); E('valve_cover', box(.60, .28, .10, .04).at(2.30, 0, .98), 'cover', (.6, 0, 1.0)); E('gearbox', lathe([(0, 0), (.17, .005), (.18, .10), (.13, .30), (.09, .60), (0, .605)], 26, 'x').at(1.37, 0, .56), 'alu_cast', (0, 0, -.7)); E('radiator', box(.05, .80, .46, .01).at(2.92, 0, .74), 'fins', (1.0, 0, .3)); E('air_filter', box(.30, .24, .16, .03).at(2.45, .36, .96), 'plastic', (.6, .4, .9)); E('battery', box(.24, .18, .19, .01).at(2.45, -.42, .92), 'plastic', (.6, -.4, .9))
    C('front_undertray', box(.80, 1.10, .008, .002).at(2.45, 0, .33), 'plastic', (.3, 0, -.6))


KEEP = ('wall_', 'rear_wall', 'front_door_lining', 'front_shelf', 'sign_')


def slices(v, t, n, Z):
    """The triangles cut along level lines, so that a tall part can bend with the wall."""
    P = np.asarray(v, float)[t]; Q = None if n is None else np.asarray(n, float); Q = None if Q is None else Q[t] if len(Q) == len(v) else Q
    for z in Z:
        h = P[:, :, 2] - z; c = (h.min(1) < -1e-4) & (h.max(1) > 1e-4)
        if not c.any(): continue
        A, H = P[c], h[c]; B = None if Q is None else Q[c]; s = H > 0; one = np.where(s.sum(1) == 1, np.argmax(s, 1), np.argmin(s, 1)); i = np.arange(len(A)); a, b, d = one, (one + 1) % 3, (one + 2) % 3
        def cut(X):
            m = lambda p, q: X[i, p] + (X[i, q] - X[i, p]) * (H[i, p] / (H[i, p] - H[i, q]))[:, None]
            x, y = m(a, b), m(a, d); return np.vstack([np.stack([X[i, a], x, y], 1), np.stack([x, X[i, b], X[i, d]], 1), np.stack([x, X[i, d], y], 1)])
        P = np.vstack([P[~c], cut(A)]); Q = None if Q is None else np.vstack([Q[~c], cut(B)])
    return P.reshape(-1, 3), np.arange(len(P) * 3).reshape(-1, 3), None if Q is None else Q.reshape(-1, 3)


def lean(b):
    """The walls lean in toward the roof: what was set out for upright ones goes with them."""
    K = b.k; p = b.S['prefix'] + '_'; Z = (1.15, 1.35, 1.55, 1.75, 1.95, 2.15)
    for n, d in b.c.nodes.items():
        if d['sys'] not in ('interior', 'doors') or n[len(p):].startswith(KEEP): continue
        if d['x'].get('hinge') and d['x'].get('axis') is not None: t = K.ins('s', 2.35) / 2.0; a = np.array([0, t, 1.]); d['x']['axis'] = tuple(a / np.linalg.norm(a))     # (the leaves turn on posts that lean as the wall does)
        c = lambda v: np.column_stack([v[:, 0], v[:, 1] * (1 - K.ins('s', np.minimum(v[:, 2], K.zc)) / K.W), v[:, 2]])
        d['geo'] = [(m, Geo.of([(c(v), t, nn) for v, t, nn in (slices(*q, Z) for q in g.p)])) for m, g in d['geo']]

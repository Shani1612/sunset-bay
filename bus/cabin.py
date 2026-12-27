"""Inside: the floor on its two levels, the walls and the ceiling with its lights, the seats, the poles, the driver's place."""
from shell import *
from shapely.geometry import Point


def slab(b, n, pts, z, t, mat, parent='body', out=(0, 0, .15), bev=.004): b.add(n, ext(np.array(pts, float), t, bev).at(0, 0, z - t), mat, parent, 'interior', out)


def cabin(b):
    S, K = b.S, b.k; I = S['inside']; fl = S['floor']; W = K.W - .075; zc = I['ceiling']; x0, x1 = I['x0'], I['x1']
    # the floor: the plan of the inside less the wheel boxes, and the raised places
    base = Polygon([(x0, -W), (I['x1'] - .35, -W), (x1, -W + .30), (x1, W - .30), (I['x1'] - .35, W), (x0, W)]); boxes = [Polygon(rr(x - h, sg * W - (wd if sg > 0 else 0), x + h, sg * W + (0 if sg > 0 else wd), 0)) for x, h, wd, zb in I['wheel_boxes'] for sg in (1, -1)]
    dr = unary_union([sbox(d['x0'] + .05, (-K.W + .09) if d['side'] == 'R' else W - .02, d['x1'] - .05, (-W + .02) if d['side'] == 'R' else K.W - .09) for d in S['doors']]); Q = base.union(dr).difference(unary_union(boxes))
    for h in I.get('floor_cut', ()): Q = Q.difference(sbox(*h))
    # (behind the last axle the body's lower edge climbs: the floor ends at the last row's step, and a dark pan under the tail follows the edge. Without it the floor hung under the bumper)
    tail = min(I['podiums'], key=lambda q: q[0]) if I['podiums'] and not S.get('van') else None; tail = tail if tail and tail[0] < x0 + .1 and S['kind'] != 'bus12' else None; low = lambda x: S['sill'](x) + .014
    if tail:
        Q = Q.difference(sbox(-99, -9, tail[2] - .03, 9)); cut = max([h[2] for h in I['floor_cut']])
        for y0, y1, xe in ((-W, tail[3] + .02, tail[2]), (tail[3] + .02, W, cut)):
            X = np.linspace(x0 - .06, xe, 9); v = np.array([(x, y, float(low(x))) for x in X for y in (y0, y1)]); f = np.array([q for i in range(8) for q in ((2 * i, 2 * i + 2, 2 * i + 1), (2 * i + 1, 2 * i + 2, 2 * i + 3))]); b.add('tail_pan', Geo(v, np.concatenate([f, f[:, ::-1]])), 'undertray', 'body', 'body', (0, 0, -.3))
    for g in polys(Q): b.add('floor', ext(np.array(g.exterior.coords)[:-1], .05, .002, holes=[np.array(h.coords)[:-1] for h in g.interiors]).at(0, 0, fl - .05), 'vinyl', 'body', 'interior', (0, 0, -.25)); b.add('floor_plate', ext(np.array(g.exterior.coords)[:-1], .008, 0, holes=[np.array(h.coords)[:-1] for h in g.interiors]).at(0, 0, fl - .062), 'steel_body', 'chassis', 'chassis', (0, 0, -.35))
    i = 0
    for x, h, wd, zb in I['wheel_boxes']:
        for sg in (1, -1): i += 1; hood(b, 'wheel_box_%d' % i, (x - h, min(sg * W, sg * (W - wd)), fl - .05), (x + h, max(sg * W, sg * (W - wd)), zb), 'liner_dark', out=(0, .2 * sg, .1), r=.05, open_y=sg); b.add('wheel_box_%d' % i, box(2 * h - .04, .03, .006, .002).at(x, sg * (W - wd + .03), zb + .003), 'step_edge', 'body', 'interior')
    for j, (a, y0, c, y1, z) in enumerate(I['podiums']):
        hood(b, 'podium_%d' % (j + 1), (a, y0, fl - .05 if not tail or a > x0 + .1 else float(low(a)) + .01), (c, y1, z), 'vinyl', out=(0, 0, -.1), r=.02);
        if tail and a <= x0 + .1: b.add('podium_%d' % (j + 1), box(.012, y1 - y0, .10, .002).at(c - .006, (y0 + y1) / 2, fl + .02), 'vinyl', 'body', 'interior')
        b.add('podium_%d' % (j + 1), box(c - a - .02, .03, .005, .001).at((a + c) / 2, y0 + .02 if y1 > 0 else y1 - .02, z + .008), 'step_edge', 'body', 'interior')
    # the walls under the windows, the posts between them, and the strip over them
    for k, sg, sd in (('L', 1, 'left'), ('R', -1, 'right')):
        dz = [(d['x0'] - .0, d['x1'] + .0) for d in S['doors'] if d['side'] == k]; free = [(x0, I.get('walls_to', x1 - .30))]
        for a, c in dz: free = [q for f0, f1 in free for q in ((f0, min(f1, a)), (max(f0, c), f1)) if q[1] - q[0] > .02]
        for j, (a, c) in enumerate(free):
            xs_ = np.linspace(a, c, 24); q = K.view(k, np.array([(x, max(fl - .02, float(S['sill'](x)) + .025) if tail else fl - .02) for x in xs_] + [(c, S['waist'] + .02), (a, S['waist'] + .02)])).difference(unary_union([K.view(k, archp(xa, S['arch'][0] + .02, S['arch'][1] + .02, S['arch'][2])) for xa in S['axles']])); m = K.mesh(q, -.075); b.add('wall_%s_%d' % (sd, j + 1), Geo(m[0], m[2][:, ::-1], -m[1]), 'liner', 'body', 'interior', (0, sg * .45, 0)); b.add('wall_%s_%d' % (sd, j + 1), box(c - a, .07, .02, .006).at((a + c) / 2, sg * (K.W - .045), S['waist'] + .025), 'liner_dark', 'body', 'interior')
        ed = sorted({round(v, 3) for w in S['panes'][k] if not w.get('dark') and 'r' in w for v in (w['r'][0], w['r'][2])} | {round(v, 3) for d in dz for v in d})
        for j, x in enumerate(ed): b.add('post_%s_%d' % (sd, j + 1), box(.085, .06, S['band_top'] - S['waist'] - .12, .015).at(x, sg * (K.W - .050 - .01), (S['band_top'] + S['waist'] - .10) / 2), 'liner', 'body', 'interior', (0, sg * .40, 0))
        # the slanted panel over the windows with its air holes, as one length
        P = [(sg * (K.W - .06), I['cove']), (sg * (K.W - .10), I['cove'] + .015), (sg * (K.W - .40), zc - .035), (sg * (K.W - .46), zc), (sg * (K.W - .46), zc + .03), (sg * (K.W - .06), zc + .03)]
        x1 = I.get('ceil_to', x1); g = ext(np.array(P), x1 - x0 - .28, .004, axis='x').at(x0 + .02, 0, 0); b.add('duct_' + sd, g, 'ceiling', 'body', 'interior', (0, sg * .2, .45)); a, c = np.array(P[1]), np.array(P[2]); u = (c - a) / np.linalg.norm(c - a); nrm = np.array([-u[1] * sg, u[0] * sg]); nrm = nrm if nrm[1] < 0 else -nrm; mid = a * .25 + c * .75 + nrm * .003
        L_ = []
        for x in np.arange(x0 + .5, x1 - 1.2, 1.32): L_.append(ext(rrect(1.22, .075, .02, 4), .012, .004).rot('x', np.degrees(np.arctan2(u[1], u[0])) + (0 if u[0] > 0 else 180)).at(x + .5, mid[0], mid[1] - .012))
        b.add('light_strip_' + sd, join(L_), 'L_int', 'body', 'interior', (0, sg * .1, .30)); m2 = a * .62 + c * .38 + nrm * .004
        b.add('air_nozzle_' + sd, join([lathe([(.0, .002), (.018, .004), (.03, .010), (.038, .002)][::-1], 14).aim((x, *m2), (x, *(m2 + nrm))) for x in np.arange(x0 + .6, x1 - .8, .66)]), 'liner_dark', 'body', 'interior', (0, sg * .1, .32))
    b.add('ceiling', ext(rrect(x1 - x0 - .28, 2 * (K.W - .455), .02, 3), .02, .003).at((x0 + x1) / 2 - .12, 0, zc + .006), 'ceiling', 'body', 'interior', (0, 0, .6))
    for j, x in enumerate(I.get('hatches', ())): b.add('ceiling_hatch_%d' % (j + 1), ext(rrect(.86, .62, .06, 5), .03, .008).at(x, 0, zc - .016), 'liner', 'body', 'interior', (0, 0, .5)); b.add('ceiling_hatch_%d' % (j + 1), box(.10, .03, .02, .006).at(x + .36, 0, zc - .024), 'stop_red', 'body', 'interior')
    seats(b); poles(b); driver(b)
    if I.get('tower'):
        a = I['tower']; hood(b, 'engine_tower', (a[0], a[1], fl - .05), (a[2], a[3], zc), 'liner', out=(.3, 0, 0))
    r = I['rear_wall']; q = K.view('B', rr(-W, r[0], W, r[1], 0)); m = K.mesh(q, -.075); b.add('rear_wall', Geo(m[0], m[2][:, ::-1], -m[1]), 'liner', 'body', 'interior', (-.4, 0, 0))
    if not I.get('screen'): return
    s = I['screen']; g = box(.045, s[3] + .05, s[4] + .05, .01).at(s[0] + .026, s[1], s[2]); b.add('next_stop_screen', g + box(.02, .04, .14, .004).at(s[0] + .03, s[1], s[2] + s[4] / 2 + .08), 'plastic_sm', 'body', 'interior', (.3, 0, .3), pivot=(s[0], s[1], s[2]), face=[s[3], s[4]]); b.add('next_stop_screen', quad_yz(s[0], s[1], s[2], s[3], s[4], -1), 'sign_next', 'body', 'interior')


def seat_shapes():
    """One passenger's seat facing forward, its middle at the origin on the floor of the seat's foot (z 0 under the cushion's frame)."""
    prof = curve([(.22, .435), (.235, .455), (.20, .470), (.05, .458), (-.10, .447), (-.165, .452), (-.195, .50), (-.225, .66), (-.262, .88), (-.285, 1.01), (-.300, 1.035), (-.315, 1.02)], .012, .02); n = len(prof)
    bk = curve([(-.330, 1.01), (-.305, .86), (-.265, .62), (-.235, .44), (-.18, .405), (0, .405), (.19, .415), (.22, .435)], .012, .02); sec = np.vstack([prof, bk])
    shell = ext(sec[:, [0, 1]], .425, .012, axis='y', steps=3).at(0, .2125, 0)
    cu = curve([(.205, .474), (.19, .488), (.05, .480), (-.09, .468), (-.13, .470), (-.135, .455)], .010, .02); c = np.vstack([cu, np.column_stack([cu[::-1, 0], np.interp(cu[::-1, 0], [-.135, .205], [.450, .464])])])
    cushion = ext(c, .385, .010, axis='y', steps=2).at(0, .1925, 0); q = np.array([(-.178, .53), (-.207, .68), (-.243, .88), (-.264, .985)]); q = curve(q, .01, .03); d = np.gradient(q, axis=0); nn = np.column_stack([-d[:, 1], d[:, 0]]); nn /= np.linalg.norm(nn, axis=1, keepdims=True); nn *= np.sign(nn[:, :1]); r = np.vstack([q + nn * .024, q[::-1] - nn[::-1] * .004]); back = ext(r, .375, .010, axis='y', steps=2).at(0, .1875, 0)
    top = tube(bend([(-.29, .16, .93), (-.315, .16, 1.075), (-.315, -.16, 1.075), (-.29, -.16, .93)], .045, 5), .0135, 9); return shell, cushion, back, top


def seats(b):
    S = b.S; shell_, cu, bk, top = seat_shapes(); fl = S['floor']; i = 0
    for s in S['inside']['seats']:
        x, ys, f, z = s['x'], s['y'], s.get('f', 1), s.get('z', fl)
        for y in ys:
            i += 1; n = 'seat_%02d' % i; T = (lambda g: g.at(x, y, z)) if f > 0 else (lambda g: g.rot('z', 180).at(x, y, z)) if f < 0 else None; T = T or (lambda g: g.rot('z', -90 if y > 0 else 90).at(x, y, z)); o = (0, .1 * np.sign(y), .55); pv = (x, y, z)
            b.add(n, T(shell_), 'seat_shell', 'body', 'interior', o, pivot=pv); b.add(n + '_cushion', T(cu), 'seat_cloth', n, 'interior', (0, .1 * np.sign(y), .75), pivot=pv); b.add(n + '_back', T(bk), 'seat_cloth2' if s.get('pri') else 'seat_cloth', n, 'interior', (0, .1 * np.sign(y), .75), pivot=pv); b.add(n, T(top), 'pole', 'body', 'interior')
        # (a frame under every bench of the row, none across the aisle)
        q = sorted(ys); cut = [k for k in range(1, len(q)) if q[k] - q[k - 1] > .6]
        for k, ys in enumerate([q[a:c] for a, c in zip([0] + cut, cut + [len(q)])]):
            yc = np.mean(ys); w = max(ys) - min(ys) + .30; sd = np.sign(yc) or 1; yi = min(ys, key=abs); n = 'seat_leg_%02d%s' % (i, 'ab'[k] if k else '')
            g = tube([(x - .10, min(ys) - .15, z + .40), (x - .10, max(ys) + .15, z + .40)], .02, 8) + tube([(x + .10, min(ys) - .15, z + .40), (x + .10, max(ys) + .15, z + .40)], .02, 8) + tube(bend([(x, yi + sd * .10, z + .39), (x, yi + sd * .10, z + .05), (x, yi + sd * .10, z)], .02, 3), .022, 10) + cyl(.055, .008, .002, 16).at(x, yi + sd * .10, z); b.add(n, g, 'frame', 'body', 'interior', (0, 0, .35))


def poles(b):
    S = b.S; I = S['inside']; zc = I['ceiling']; fl = S['floor']
    for i, p in enumerate(I['poles']):
        x, y, z = p[:3]; n = 'pole_%02d' % (i + 1); top = zc - (.02 if abs(y) < b.k.W - .46 else .02 + (abs(y) - b.k.W + .46) * .75); b.add(n, tube([(x, y, z), (x, y, top)], .0175, 14), 'pole', 'body', 'interior', (0, 0, .2)); b.add(n, lathe([(.0175, .03), (.032, .02), (.036, 0)][::-1], 16).at(x, y, z) + lathe([(.036, 0), (.030, -.02), (.0175, -.03)][::-1], 16).at(x, y, top + .004), 'frame', 'body', 'interior')
        if len(p) > 3 and p[3]: sg = 1 if y <= 0 else -1; q = (x, y + .0, 1.42 + z - fl); b.add('stop_button_%02d' % (i + 1), box(.052, .046, .105, .010).at(*q), 'frame', 'body', 'interior', (.1, 0, .2)); b.add('stop_button_%02d' % (i + 1), cyl(.017, .012, .003, 16).rot('x', 90 * -sg).at(q[0], q[1] + sg * .020, q[2] + .012), 'stop_red', 'body', 'interior')
    k = 0
    for i, r in enumerate(I['rails']):
        P = bend([np.array(q, float) for q in r['p']], .08, 6); b.add('rail_%d' % (i + 1), tube(P, .0165, 12), 'pole', 'body', 'interior', (0, 0, .35)); q0, q1 = np.array(r['p'][0], float), np.array(r['p'][-1], float); q0, q1 = (np.array(r['p'][1], float), np.array(r['p'][-2], float)) if len(r['p']) > 3 else (q0, q1)
        for t in np.arange(.5, np.linalg.norm(q1 - q0) - .3, r.get('hang', 1.3)): c = q0 + (q1 - q0) * t / np.linalg.norm(q1 - q0); b.add('rail_%d' % (i + 1), tube([c, (c[0], c[1], zc + .01)], .008, 8), 'pole_steel', 'body', 'interior')
        for t in np.arange(.30, np.linalg.norm(q1 - q0) - .2, r.get('straps', .62)):
            k += 1; c = q0 + (q1 - q0) * t / np.linalg.norm(q1 - q0); a = np.linspace(0, 2 * np.pi, 20, endpoint=False); lp = np.column_stack([.045 * np.sin(a) * (1 - .35 * np.cos(a)), np.zeros(20), -.215 + .062 * np.cos(a)]); g = sweep(lp, rrect(.008, .026, .003, 2), True, up=(0, 1, 0)); st = box(.004, .026, .155, .001).at(0, 0, -.080)
            b.add('strap_%02d' % k, (g + st + cyl(.021, .032, .003, 14, 'y').at(0, -.016, 0) if 0 else g + st).at(*c) , 'strap', 'body', 'interior', (0, 0, .2), pivot=tuple(c)); b.add('strap_%02d' % k, box(.044, .032, .044, .008).at(*c), 'frame', 'body', 'interior')
    for i, (x, y, z, sg) in enumerate(I['validators']):         # the ticket reader: a rounded box with a lit face on a pole
        n = 'validator_%d' % (i + 1); g = ext(rrect(.17, .27, .03, 5), .055, .008, axis='x').at(0, 0, 0); t = 90 if sg == 0 else 0 if sg > 0 else 180; q = g.rot('z', t).at(x, y, z); b.add(n, q, 'plastic_sm', 'body', 'interior', (.2, 0, .3), pivot=(x, y, z), face=[.13, .18]); f = quad_yz(.0565, 0, .03, .13, .18); b.add(n, f.rot('z', t).at(x, y, z), 'validator' if sg > 0 else 'validator_b', 'body', 'interior'); b.add(n, box(.004, .10, .035, .004).at(.057, 0, -.095).rot('z', t).at(x, y, z), 'L_int', 'body', 'interior'); b.add(n, box(.07, .06, .06, .01).at(-.03, 0, 0).rot('z', t).at(x, y, z), 'frame', 'body', 'interior')
    for i, w in enumerate(I.get('glass', ())):                 # wind screens by the doors: a pane in a yellow hoop
        (x, y0, y1, z0, z1) = w; n = 'screen_%d' % (i + 1); b.add(n, tube(bend([(x, y0, fl), (x, y0, z1), (x, y1, z1), (x, y1, fl)], .07, 6), .0165, 12), 'pole', 'body', 'interior', (0, 0, .4)); b.add(n, box(.006, abs(y1 - y0) - .05, z1 - z0 - .05, .002).at(x, (y0 + y1) / 2, (z0 + z1) / 2), 'pane_front', 'body', 'interior'); b.add(n, box(.012, abs(y1 - y0) - .05, z0 - fl - .12, .004).at(x, (y0 + y1) / 2, (z0 + fl) / 2 + .03), 'liner', 'body', 'interior')
    a = I.get('area')
    if a:                                                       # the wheelchair's and prams' place: a padded back rest and a wall rail
        x, y, sg = a; W = b.k.W - .08; b.add('wheelchair_rest', box(.05, .40, .95, .03).at(x, y, fl + .82), 'seat_cloth2', 'body', 'interior', (0, 0, .5)); b.add('wheelchair_rest', box(.03, .44, 1.30, .01).at(x + .035 * sg, y, fl + .65), 'seat_shell', 'body', 'interior'); x2 = x - sg * 1.45; b.add('wheelchair_rail', tube(bend([(x - sg * .1, W, .98), (x - sg * .1, W - .07, .98), (x2, W - .07, .98), (x2, W, .98)], .04, 5), .0165, 10), 'pole', 'body', 'interior', (0, -.2, .2)); b.add('wheelchair_button', box(.03, .02, .09, .006).at(x - sg * .7, W - .01, 1.1), 'frame', 'body', 'interior', (0, -.3, .2)); b.add('wheelchair_button', cyl(.018, .012, .003, 16).rot('x', 90).at(x - sg * .7, W - .018, 1.1), 'stop_red', 'body', 'interior')


def driver(b):
    S, K = b.S, b.k; D = S['inside']['driver']; x, y, z = D['x'], D['y'], D['z']; W = K.W - .08; xd = D['dash']
    b.add('driver_floor', box(D['x1'] - D['x0'], W - D['wall'], z - S['floor'] + .02, .01).at((D['x0'] + D['x1']) / 2, (W + D['wall']) / 2, (z + S['floor']) / 2), 'vinyl', 'body', 'interior', (0, .1, -.1))
    # his seat: on air, with arm rests and a belt
    n = 'driver_seat'; P = (x, y, z); prof = curve([(.25, .43), (.26, .47), (.20, .505), (.0, .485), (-.14, .480), (-.20, .52), (-.235, .70), (-.27, .95), (-.30, 1.12), (-.33, 1.15), (-.37, 1.12)], .02, .025); bk = curve([(-.38, 1.10), (-.36, .8), (-.31, .5), (-.22, .40), (0, .385), (.24, .40), (.25, .43)], .02, .025)
    g = ext(np.vstack([prof, bk]), .46, .035, axis='y', steps=4).at(0, .23, 0); b.add(n, g.at(*P), 'seat_cloth', 'body', 'interior', (0, .2, .6), pivot=P); hd = ext(rrect(.24, .20, .06, 5), .09, .03, axis='x', steps=4).rot('y', -8).at(-.40, 0, 1.30); b.add(n, hd.at(*P), 'seat_cloth', 'body', 'interior'); b.add(n, (tube([(-.35, .06, 1.1), (-.36, .06, 1.24)], .007, 8) + tube([(-.35, -.06, 1.1), (-.36, -.06, 1.24)], .007, 8)).at(*P), 'pole_steel', 'body', 'interior')
    b.add('driver_seat_base', (hose([(0, 0, .02), (0, 0, .10), (0, 0, .20), (0, 0, .28)], .17, 24, 8, 4) + box(.42, .40, .10, .03).at(0, 0, .335)).at(*P), 'plastic', 'body', 'interior', (0, .2, .3)); b.add(n, join([box(.30, .055, .05, .02).at(-.05, sg * .27, .70) for sg in (1, -1)]).at(*P), 'leather', 'body', 'interior'); b.add('driver_belt', tube([(x - .33, y + .24, z + 1.1), (x - .22, y + .23, z + .75), (x - .12, y + .25, z + .46)], .012, 6), 'belt', 'body', 'interior', (0, .3, .6))
    # the dashboard, the dials, the wheel on its column
    prof = [(xd - .02, z - .02), (xd + .30, z - .02), (xd + .44, z + .55), (xd + .42, z + .82), (xd + .18, z + .97), (xd + .10, z + .955), (xd - .01, z + .80), (xd - .05, z + .77), (xd - .02, z + .72)]; g = ext(np.array(prof), W - .10 - D['wall'], .02, axis='y', steps=3).at(0, W - .10, 0); b.add('dashboard', g, 'dash', 'body', 'interior', (.5, 0, .3))
    c = np.array([xd + .055, y, z + .905]); tl = 38; f = quad_yz(0, 0, 0, .42, .20, -1).rot('y', -tl); b.add('gauges', box(.03, .46, .24, .012).rot('y', -tl).at(*(c + [.016, 0, -.012])), 'plastic_sm', 'body', 'interior', (.4, 0, .5), pivot=tuple(c), face=[.42, .20], tilt=tl); b.add('gauges', f.at(*(c + [-.006, 0, .005])), 'bus_dials', 'body', 'interior'); hood = ext(np.array([(-.02, .12), (.10, .16), (.10, .15), (-.01, .105)]), .48, .003, axis='y').at(c[0] + .02, y + .24, c[2]); b.add('dashboard', hood, 'dash', 'body', 'interior')
    sw = np.array([xd - .20, y, z + .80]); ax = np.array([-.42, 0, .907]); st = lambda g: g.aim(sw, sw + ax); b.group('steering_wheel', 'body', tuple(sw), 'interior', spin='steer', axis=tuple(ax)); a = np.linspace(0, 2 * np.pi, 48, endpoint=False); b.add('steering_wheel_rim', st(tube(np.column_stack([.225 * np.cos(a), .225 * np.sin(a), np.zeros(48)]), .0145, 12, closed=True)), 'leather', 'steering_wheel', 'interior', (-.2, 0, .5)); b.add('steering_wheel_hub', st(lathe([(0, .012), (.05, .010), (.07, -.002), (.075, -.03), (.03, -.06)][::-1], 30) + join([box(.17, .030, .010, .004).at(.135, 0, -.008).rot('z', q) for q in (90 + 0, 210 + 0, 330)])), 'plastic_sm', 'steering_wheel', 'interior', (-.2, 0, .4))
    b.add('steering_column', tube([sw - ax * .05, sw - ax * .45, (xd - .02, y, z + .02)], .035, 14), 'plastic', 'body', 'interior', (-.1, 0, .2)); b.add('pedals', box(.13, .085, .02, .006).rot('y', -40).at(xd - .10, y - .13, z + .09) + box(.13, .085, .02, .006).rot('y', -40).at(xd - .10, y + .02, z + .09), 'rubber', 'body', 'interior', (.2, 0, .1))
    b.add('switches', join([box(.018, .026, .014, .003).at(xd + .02 + .03 * j, y + sg * (.27 + .035 * i), z + .855 + .021 * j) for sg in (1, -1) for i in range(3) for j in range(3)]), 'plastic_sm', 'body', 'interior', (.4, 0, .5)); 
    if S.get('van'): from van import van_front; return van_front(b)
    # the wall between the driver and the passengers, its little gate, the ticket machine
    yw = D['wall']; xp, ym, zt = D['x0'] - .02, (W + yw) / 2, S['floor'] + 2.10; b.add('driver_partition', box(.03, W - yw - .02, 1.02, .008).at(xp, ym, S['floor'] + .53), 'liner_dark', 'body', 'interior', (-.3, 0, .2)); b.add('driver_partition', box(.008, W - yw - .08, zt - S['floor'] - 1.12, .002).at(xp, ym, (zt + S['floor'] + 1.05) / 2), 'pane', 'body', 'interior'); b.add('driver_partition', tube(bend([(xp, yw + .02, S['floor']), (xp, yw + .02, zt), (xp, W - .02, zt), (xp, W - .02, S['floor'] + 1)], .06, 5), .0165, 10), 'pole', 'body', 'interior'); b.add('driver_partition', box(.034, W - yw - .3, .30, .006).at(xp - .005, ym, S['floor'] + .72), 'liner', 'body', 'interior')
    gx0, gx1 = D['x0'], xd + .02; b.add('driver_gate', box(gx1 - gx0 - .06, .035, .72, .02).at((gx0 + gx1) / 2, yw, S['floor'] + .62), 'liner_dark', 'body', 'interior', (0, -.4, 0)); b.add('driver_gate', box(gx1 - gx0 - .36, .008, .62, .003).at((gx0 + gx1) / 2 - .12, yw, S['floor'] + 1.36), 'pane_front', 'body', 'interior'); b.add('driver_gate', tube(bend([(gx0 + .02, yw, S['floor'] + 1.0), (gx0 + .02, yw, S['floor'] + 1.68), (gx1 - .30, yw, S['floor'] + 1.68), (gx1 - .24, yw, S['floor'] + 1.0)], .06, 5), .014, 10), 'pole', 'body', 'interior')
    q = (xd + .08, yw + .10, z + 1.03); b.add('ticket_machine', box(.10, .24, .20, .02).rot('y', -25).at(*q), 'plastic_sm', 'body', 'interior', (.3, -.2, .4), pivot=q, face=[.20, .14]); b.add('ticket_machine', quad_yz(-.052, 0, .01, .18, .13, -1).rot('y', -25).at(*q), 'validator_b', 'body', 'interior')
    # the front's lining: under the windscreen and over it, the sun blind
    pf = K.view('F', rr(-K.W + .02, S['floor'], K.W - .02, S['front']['screen_low'] - .02, 0)); m = K.mesh(pf, -.165); b.add('front_wall', Geo(m[0], m[2][:, ::-1], -m[1]), 'dash', 'body', 'interior', (.5, 0, 0)); fx = K.lift(K.end([[0, 1.0]]), -.05)[0, 0]
    b.add('front_shelf', ext(np.array([(xd + .16, D['wall'] + .02), (xd + .16, -.35), (fx - .10, -K.W + .22), (fx, 0), (fx - .10, K.W - .22), (xd + .30, K.W - .12), (xd + .30, D['wall'] + .02)]), .04, .008).at(0, 0, S['front']['screen_low'] + .0), 'dash', 'body', 'interior', (.5, 0, .3)); t = S['front']['screen_top']; b.add('sun_blind', box(.012, .95, .34, .003).rot('y', 6).at(K.lift(K.end([[0, t]]), -.10)[0, 0], .55, t - .14), 'pane_band', 'body', 'interior', (.3, 0, .5)); b.add('front_header', box(.22, 2 * (K.W - .16), .20, .03).at(K.lift(K.end([[0, t + .1]]), -.36)[0, 0], 0, S['inside']['ceiling'] - .06), 'liner', 'body', 'interior', (.3, 0, .6))

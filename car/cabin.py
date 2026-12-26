"""The cabin of the cars built on a drawing (hull.py): linings, headliner, seats, belts, door cards, boot. The dashboard, the console and the carpets are the shared ones (interior.py), set in place by fit.py.
spec.py, 'cab':  dy the driver's middle · front (x of the seat's hinge, z of the squab) · rows [(kind, x, z, width scale), ...] kind: bench | two · back x where the lined cabin ends · boot (x front, x back, floor z)"""
from coach import *
import coach as K, kit, interior as IN
from fit import fit as FIT
CB = SP.get('cab', {}); S_ = 'interior'; DY_ = CB.get('dy', .365 * WID / 1.79); FLO = float(FIT([0., .45, .215])[2]); EDGEY = W2 - .85
ZT = float(big('front', 'wind')[:, 1].max()); XW = float(front([[0, ZT - .01]])[0][0]); BK = CB.get('back', XT + .115); BOOT = CB.get('boot'); ds = [door_out(w) for w in DOOR]


def moved(c, make, d=(0, 0, 0), sy=1., name=None, sx=1.):
    """What another module builds, shifted (and made narrower by moving its parts)."""
    q = kit.Car(); make(q); d = np.array(d, float); f = lambda p: np.asarray(p, float) * [sx, sy, 1] + d
    for n in q.order:
        e = q.nodes[n]; r = (lambda s: s) if name is None else (lambda s: s.replace(*name)); c.order.append(r(n)); c.nodes[r(n)] = dict(e, name=r(n), parent=r(e['parent']), pivot=None if e['pivot'] is None else f(e['pivot']), geo=[(m, g._map(np.diag([sx, sy, 1.])).at(*d)) for m, g in e['geo']])


def seats(c):
    fx, fz = CB.get('front', (-.27, .50)); dz = FLO - .222 + .01; w = CB.get('seat_w', .250); h = CB.get('seat_h', .600)
    for n, k in (('seat_L', 1), ('seat_R', -1)): moved(c, lambda q, n=n, k=k: IN.seat(q, n, fx, k * DY_, fz - dz, w, .255, h, CB.get('lean', 20)), (0, 0, dz))
    for i, r in enumerate(CB.get('rows', [('bench', -1.05, .50, .9)])):
        kind, x, z, sy = r[:4]; n = ('rear_seat', 'third_seat')[i]
        if kind == 'bench': moved(c, IN.bench, (x + 1.150, 0, z - .455), sy, ('rear_seat', n))
        else:
            for k in (1, -1): moved(c, lambda q, k=k: IN.seat(q, '%s_%s' % (n, 'L' if k > 0 else 'R'), x, k * sy, z, .21, .22, .50, 22, rails=False))


def lining(c):
    A = c.add; un = lambda P: np.minimum.reduce([poly_sd(q, P[:, [0, 2]]) for q in ds]) + .058; side_ = lambda P: H.sides(P) + .0925; gl = [q for g in ('GX', 'GQ') for q in polys('side', g)]; gh = lambda v: -np.minimum.reduce([poly_sd(q, v[:, [0, 2]]) for q in gl]) + .004 if gl else 0 * v[:, 0] - 9
    zl = BELT + .05; xf = ds[0][:, 0].max() + .02
    def cut_(up): return lambda v, n: [-un(v), np.maximum(v[:, 0] - xf, BK - v[:, 0]), FLO + .05 - v[:, 2], .040 + F_(v), -H.wheelwell(v, .045), H.tail(v[:, 2]) + .115 - v[:, 0], gh(v), up * (zl - v[:, 2])]
    lo, hi = (BK - .03, W2 * .5, FLO), (xf + .05, W2 + .02, HIGH); a, b = [lining_(side_, lo, hi, .0095, cut_(k)) for k in (1, -1)]; c.both('trim/pillars_#', a, CB.get('head_mat', 'headliner'), 'car', S_, (0, .22, .50)); c.both('trim/side_lower_#', b, 'dash_low', 'car', S_, (0, .24, .10))
    roof_ = lambda P: F_(P) + .036; xb = max(BK, float(H.tail(np.array([ZT - .06]))[0]) + .10); g = lining_(roof_, (xb - .1, -.004, ZT - .16), (XW + .10, W2 * .85, HIGH + .02), .0095, lambda v, n: [-un(v), n[:, 0] - .30, -.40 - n[:, 0], .42 - n[:, 2], xb - v[:, 0], .0905 + H.sides(v), -v[:, 1]]); A('trim/headliner', g + g.flip(), CB.get('head_mat', 'headliner'), 'car', S_, (0, 0, .62)); HM = CB.get('head_mat', 'headliner')
    zc = lambda x, y: float(over([[x, y]])[0][2]) - .040
    for s, k in (('L', 1), ('R', -1)):
        yv = DY_ * .92; a_, b_ = np.array([XW - .055, k * yv, zc(XW - .055, k * yv) - .014]), np.array([XW - .205, k * yv, zc(XW - .205, k * yv) - .012]); d = a_ - b_; an = np.degrees(np.arctan2(-d[2], d[0])); m = (a_ + b_) / 2; A('trim/visor_' + s, ext(rrect(np.linalg.norm(d), .335, .022), .014, .005).at(0, 0, -.007).rot('y', an).at(*m), HM, 'trim/headliner', S_, (.1, k * .08, .50)); A('trim/visor_' + s, tube([a_ + (.010, -.14 * k, .004), a_ + (.010, .155 * k, .004), a_ + (.012, .175 * k, .020)], .0042, 10) + ext(rrect(.07, .13, .008), .002, .0005).rot('y', an).at(*(m + (0, 0, -.0095))), 'dash_low')
        for n, q in zip(('front', 'rear'), ds):
            if (n, s) == ('front', 'L'): continue
            x = float(q[:, 0].mean()) - (.32 if n == 'front' and __import__('spec').CAR != 'coupe' else .06); y = float(H.d['top']['cells'] and np.interp(x, *edge_of(piece('roof')[0]))) * .90; z = zc(x, y) - .002; p = np.array([(x - .095, k * y, z), (x - .080, k * (y - .012), z - .030), (x - .05, k * (y - .018), z - .040), (x + .05, k * (y - .018), z - .040), (x + .080, k * (y - .012), z - .030), (x + .095, k * y, z)]); A('trim/grab_handle_%s_%s' % (n, s), tube(smooth_path(p, 6), .0085, 12), HM, 'trim/headliner', S_, (0, k * .06, .52))
    x = XW - .28; z = zc(x, 0); A('trim/dome_lamp', ext(rrect(.13, .17, .025), .012, .004).at(x, 0, z - .012), HM, 'trim/headliner', S_, (0, 0, .48)); A('trim/dome_lamp', join([ext(rrect(.075, .060, .010), .003, .001).at(x + .01, y, z - .0145) for y in (-.038, .038)]), 'L_dome'); A('trim/dome_lamp', join([ext(rrect(.014, .022, .003), .004, .001).at(x - .045, y, z - .0145) for y in (-.045, 0, .045)]), 'plastic_sm')
    zm = ZT - .065; g = float(front([[0, zm]])[0][0]); A('trim/mirror_stem', tube([(g - .012, 0, zm), (g - .050, 0, zm - .015), (g - .070, 0, zm - .033)], .008, 12) + box(.020, .040, .055, .006, (g - .018, 0, zm - .007)), 'plastic_sm', 'car', S_, (-.12, 0, .40)); mo = outline([(-.118, -.028, .02), (.118, -.028, .02), (.125, .010, .02), (.105, .034, .02), (-.105, .034, .02), (-.125, .010, .02)]); T_ = lambda q, b=0.: q._map([[0, 0, -1], [-1, 0, 0], [0, 1, 0]]).rot('y', -6).rot('z', -13).at(g - .090 - b, .0, zm - .040); A('trim/mirror', T_(ext(mo, .022, .008), -.022), 'plastic_sm', 'trim/mirror_stem', S_, (-.24, 0, .40)); A('trim/mirror', T_(ext(mo * .92, .0015, .0004), .0004), 'mirror')


def boot(c):
    """A tub lined with felt between the wheels: floor, sides, back edge; a shelf over it."""
    if not BOOT: return
    A = c.add; xa, xb, z0 = BOOT[:3]; xs_ = xa; xa = CB.get('tub_x', xa); zt = BOOT[3] if len(BOOT) > 3 else BELT - .02
    def tub(P):
        x, y, z = P.T; tl = H.tail(np.clip(z, H.gl[1] + .3, HIGH * .8)) + .10; f = smax(smax(np.maximum(H.sides(P) + .085, F_(P) + .05), np.maximum(np.maximum(xb, tl) - x, x - xa), .04), z0 - z, .035); return smax(f, -H.wheelwell(P, CB.get('boot_well', .035)), .03)
    gv = piece('gate')[0]; zg = float(gv[:, 2].min()) + .02; yg = float(gv[gv[:, 2] < zg + .06, 1].max()) - .02; tl_ = lambda v: np.maximum(xb - .10, H.tail(np.clip(v[:, 2], H.gl[1] + .3, HIGH * .8)))
    g = lining_(tub, (min(xb, XT) , -.004, z0 - .02), (xa + .03, W2, zt + .02), .0120, lambda v, n: [v[:, 2] - (zt + (min(zt, zg) - zt) * sstep(tl_(v) + .22, tl_(v) + .16, v[:, 0]) * sstep(yg, yg - .06, np.abs(v[:, 1])) if BACK != 'lid' else np.interp(v[:, 0], [xb + .10, xb + .26], [min(zt, zg), zt])), v[:, 0] - xa + .012, -v[:, 1]], .003, .3); g = tuck_in(g, .02); A('trim/boot_tub', g + g.flip(), 'felt_mat', 'car', S_, (-.35, 0, .25)); A('trim/boot_floor', ext(outline([(xa - .02, .44, .03), (xa - .02, -.44, .03), (xb + .06, -.44, .05), (xb + .06, .44, .05)]), .008, .003).at(0, 0, z0 + .006), 'carpet', 'car', S_, (-.35, 0, .30)); A('trim/boot_floor', box(.05, .10, .004, .001, (xb + .12, 0, z0 + .0165)), 'plastic_sm')
    if CB.get('shelf'):
        x1, z = CB['shelf']; x = np.linspace(xs_ - .02, x1, 14); P = np.column_stack([x, 0 * x + W2, 0 * x + z]); w = side(np.column_stack([x, 0 * x + z]))[:, 1] - .10; w = np.minimum(w, W2 * .84) * np.interp(x, [x1, x1 + .12], [.84, 1]); q = np.vstack([np.column_stack([x, w]), np.column_stack([x, -w])[::-1]]); A('trim/parcel_shelf', ext(q, .014, .005).at(0, 0, z), 'felt_mat', 'car', S_, (-.20, 0, .45))
    if BACK == 'hatch':
        TL = wrap_('rear', 'tail'); gp = [p[1] for p in PANELS if p[0] == 'gate'][0]; v, n, t = piece('gate'); zc_ = lambda P: gp(P) + .045; z1, z2 = v[:, 2].min() + .05, min(BELT + .02, float(big('rear', 'rwin')[:, 1].min()) - .03) if has('rear', 'rwin') else BELT; card = lining_(lambda P: F_(P) + .052, (XT - .02, -.004, z1 - .02), (XT + .5, W2, z2 + .02), .010, lambda v, n: [np.maximum(zc_(v), .035 - TL(v)), z1 - v[:, 2], v[:, 2] - z2, n[:, 0] + .3, -v[:, 1]]); A('trim/tailgate_card', card + card.flip(), 'dash_low', 'body/tailgate', S_, (-.42, 0, .30))


def belts(c):
    rows = [('F', ds[0])] + ([('R', ds[1])] if len(ds) > 1 and CB.get('rows', 1) else [])
    for w, Q in rows:
        zt = HIGH - .28; x0 = back_edge(Q, zt - .05) - .015 if w == 'F' else CB.get('belt_r', back_edge(Q, zt - .10) - .05); xf = x0 - .02 if w == 'F' else x0 + .06; yt = float(side([[x0, zt]])[0][1]) - .104; zb = FLO + .13 if w == 'F' else CB.get('rows', [(0, 0, .5)])[0][2] + .14; yb = float(side([[xf, zb + .02]])[0][1]) - .105; zm = BELT; ym = float(side([[x0, zm]])[0][1]) - .104; o = (0, .10, .55); p = np.array([(x0, yt - .012, zt - .012), (x0, ym - .008, zm), (xf, yb - .004, (zm + zb) / 2), (xf, yb, zb)]); c.both('belts/webbing_%s_#' % w, sweep(smooth_path(p, 8), rrect(.047, .0014, .0005, 1), up=(0, 1, 0)), 'belt', 'car', S_, o)
        c.both('belts/guide_%s_#' % w, (ext(rrect(.066, .040, .012), .007, .002, [rrect(.050, .009, .003)])._map([[1, 0, 0], [0, 0, 1], [0, 1, 0]]) + cyl(.013, .012, .002, 24, 'y').at(0, -.004, .024)).at(x0, yt - .008, zt), 'plastic_sm', 'car', S_, (0, .12, .62)); tz = (zm + zb) / 2 + .08; ty = float(np.interp(tz, [(zm + zb) / 2, zm], [yb - .004, ym - .008])); c.both('belts/tongue_%s_#' % w, box(.052, .008, .030, .002, (x0 + (xf - x0) * .7, ty, tz)), 'plastic_sm', 'belts/webbing_%s_#' % w, S_, o); c.both('belts/tongue_%s_#' % w, box(.024, .003, .030, .001, (x0 + (xf - x0) * .7, ty, tz - .028)), 'chrome')


def cards(c):
    A = c.add; onto = IN.onto
    for w in DOOR:
        Q = door_out(w); GS = glass_of(w); bz = belt_z(w); GP = [q for g in GS for q in polys('side', g)]; gsd = (lambda U: np.minimum.reduce([poly_sd(q, U) for q in GP])) if GP else (lambda U: np.full(len(U), 9.)); za = BELT - .20 + .015 * (w == 'R'); a0, b0 = [float(z[0]) for z in hull.span([(Q, 1)], 1, np.array([za]))]; Wd = b0 - a0; xa, xb = a0 + .27 * Wd, a0 + .72 * Wd; xm = (xa + xb) / 2; zq = za - .265; a1, b1 = [float(z[0]) for z in hull.span([(Q, 1)], 1, np.array([zq]))]; sw = (b1 - .17, zq) if w == 'F' else ((a1 + b1) / 2, zq); zlow = Q[:, 1].min(); pz0, pz1 = zlow + .045, zlow + .045 + .165; cz = min(BELT - .06, .895 + BELT - .94)
        def F(P):
            D = -H.sides(P); x, y, z = P.T; U = P[:, [0, 2]]; u = poly_sd(Q, U) + .034; g = gsd(U) - .006; d0 = .0775; th = .0060; bulge = .050 * sstep(xa - .05, xa + .06, x) * sstep(xb + .05, xb - .06, x) * np.exp(-(np.maximum(np.abs(z - za) - .012, 0) / .022) ** 2) + .010 * sstep(BELT + .04, BELT, z) * sstep(za + .02, za + .10, z); pk = .038 * sstep(xa - .05, xa + .02, x) * sstep(xb + .03, xb - .08, x) * sstep(pz0, pz0 + .02, z) * sstep(pz1, pz1 - .012, z); f = smax((D - d0 - th - bulge - pk) * .8, (d0 - th) - D, .003); f = smax(f, u, .008); f = smax(f, -g, .004); return np.maximum(f, .034 + F_(P))
        a, b = IN.parts(F, (Q[:, 0].min(), W2 * .5, zlow - .01), (Q[:, 0].max(), W2 + .02, Q[:, 1].max()), .0080, lambda v: v[:, 2] - bz(v[:, 0]) - .002, .28); yy = lambda xz: onto(F, np.column_stack([np.atleast_2d(xz)[:, 0], 0 * np.atleast_2d(xz)[:, 0] + W2 * .38, np.atleast_2d(xz)[:, 1]]), (0, 1, 0), .6, 240)
        cl = outline([(xa - .02, za + .062, .02), (xb + .04, za + .062, .02), (xb + .02, cz, .04), (xa - .02, cz, .04)]); gx, gz = np.meshgrid(np.linspace(cl[:, 0].min(), cl[:, 0].max(), 40), np.linspace(cl[:, 1].min(), cl[:, 1].max(), 16), indexing='ij'); q = np.column_stack([gx.ravel(), gz.ravel()]); I, J = [z.ravel() for z in np.meshgrid(np.arange(39), np.arange(15), indexing='ij')]; k_ = I * 16 + J; tr = np.vstack([np.column_stack([k_, k_ + 16, k_ + 17]), np.column_stack([k_, k_ + 17, k_ + 1])]); v2, tr, _, sd = surf.split(np.column_stack([q, 0 * q[:, 0]]), tr, np.zeros(len(tr), int), poly_sd(cl, q) + 1e-7); v2, tr, _ = surf.compact(v2, tr[sd < 0]); p, nn = yy(v2[:, :2]); e = (np.cross(p[tr[0, 1]] - p[tr[0, 0]], p[tr[0, 2]] - p[tr[0, 0]]) @ nn[tr[0, 0]]) > 0; cloth = Geo(p + nn * .0012, tr if e else tr[:, ::-1], nn); r1, rn = yy(ring(cl, 200, -.004)); st = IN.stitch(np.vstack([r1, r1[:1]]), np.vstack([rn, rn[:1]]))
        P1 = lambda x, z: yy([[x, z]])[0][0]; ya = P1(xm, za)[1]; top_ = onto(F, [[xb - .10, ya + .030, za + .10]], (0, 0, -1), .2, 80)[0][0]; lv = P1(xb + .035, cz - .04); sp = P1(*sw); sr = .074 if w == 'F' else .058
        ls = lathe([(0, .004), (sr * .3, .006), (sr * .7, .0045), (sr, .001), (sr + .006, .0015), (sr + .008, -.004)], 56, 'y')._map(np.diag([1, -1, 1])).at(*sp); an = np.concatenate([np.column_stack([rr * np.cos(np.arange(k0) * 2 * np.pi / k0), rr * np.sin(np.arange(k0) * 2 * np.pi / k0)]) for rr, k0 in zip(np.linspace(.008, sr - .008, 6), (6, 12, 18, 25, 31, 37))]); dots_ = join([cyl(.0024, .0006, .0001, 6, 'y').at(sp[0] + i, sp[1] - np.interp(np.hypot(i, j), [0, sr * .3, sr * .7, sr], [.0045, .0066, .0050, .0014]) - .0002, sp[2] + j) for i, j in an])
        fr_ = [[1, 0, 0], [0, 0, 1], [0, 1, 0]]; cup = ext(rrect(.115, .050, .016), .004, .001, [rrect(.103, .038, .012)])._map(fr_).at(lv[0], lv[1] - .003, lv[2]); lev = sweep(smooth_path(np.array([lv + (.040, -.006, 0), lv + (.01, -.017, 0), lv + (-.036, -.020, 0)]), 6), rrect(.022, .006, .002), up=(0, 1, 0)); dark = ext(rrect(.106, .042, .013), .001, .0002)._map(fr_).at(lv[0], lv[1] - .001, lv[2]); n_sw = 4 if w == 'F' else 1; sws = join([box(.026, .018, .007, .002, top_ + (-.034 * (i // 2), (i % 2) * .024 - .012 if n_sw > 1 else 0, .004)) for i in range(n_sw)]); swp = ext(rrect(.105 if n_sw > 1 else .05, .062 if n_sw > 1 else .036, .010), .003, .001).at(top_[0] - .015 * (n_sw > 1), top_[1], top_[2] - .001); pull = tube(smooth_path(np.array([(xa + .10, ya - .004, za + .020), (xa + .14, ya - .020, za + .045), (xa + .24, ya - .022, za + .055), (xa + .28, ya - .004, za + .040)]), 6), .011, 14)
        for s, k in (('L', 1), ('R', -1)):
            f = (lambda g: g) if s == 'L' else (lambda g: g.flip()); n = 'door_%s/card' % (w + s); Hn = 'door_%s_hinge' % (w + s); o = lambda q, z=0.: (0, k * q, z); A(n, f(a), 'dash_low', Hn, S_, o(.42))
            if b.p: A(n, f(b), 'dash_low')
            A(n + '_cloth', f(cloth), 'fabric_acc', n, S_, o(.36)); A(n + '_cloth', f(st), 'thread'); A(n + '_lever', f(cup), 'satin', n, S_, o(.32)); A(n + '_lever', f(dark), 'plastic_sm'); A(n + '_lever', f(lev), 'chrome'); A(n + '_switches', f(swp), 'gloss_black', n, S_, o(.32, .05)); A(n + '_switches', f(sws), 'plastic_sm'); A(n + '_speaker', f(ls), 'dash', n, S_, o(.34)); A(n + '_speaker', f(dots_), 'cable'); A(n + '_pull', f(pull), 'satin', n, S_, o(.30))


def extras(c):
    """A bulkhead behind the seats (van, pickup), the van's floor and ribs, the taxi's sign and meter."""
    A = c.add
    if CB.get('wall'):
        x, z0 = CB['wall']; g = lining_(lambda P: np.maximum(np.maximum(H.sides(P) + .088, F_(P) + .04), P[:, 0] - x), (x - .03, -.004, z0), (x + .03, W2, HIGH), .012, lambda v, n: [np.abs(v[:, 0] - x) - .004, z0 + .01 - v[:, 2], -v[:, 1], (-(poly_sd(CB['wall_win'], np.column_stack([np.abs(v[:, 1]), v[:, 2]]))) if CB.get('wall_win') is not None else 0 * v[:, 0] - 9)], .012, .3); A('trim/bulkhead', g + g.flip(), 'dash_low', 'car', S_, (-.1, 0, .4))
    if CB.get('cargo'):
        xa, xb, z0 = CB['cargo']; A('trim/cargo_floor', sheet(lambda x, y: z0 + .0025 * np.clip(np.sin(y * 2 * np.pi / .07) * 3, -1, 1), xb, xa, -W2 + .10, W2 - .10, .0135, [lambda x, y: np.maximum(np.abs(x - XR) - H.arch[1][2] - .04, W2 - .30 - np.abs(y)) * -1 * -1], t=.004, keep=.35), 'plastic', 'car', S_, (0, 0, .25)); ribs = []
        for x in np.linspace(xb + .25, xa - .15, 6):
            z = np.linspace(z0 + (.42 if abs(x - XR) < .45 else .02), HIGH - .16, 20); p = side(np.column_stack([0 * z + x, z]), 0); ribs.append(sweep(p - [0, .045, 0], rrect(.07, .030, .006), up=(1, 0, 0)))
        ribs and c.both('trim/cargo_ribs_#', join(ribs), 'paint_in', 'car', S_, (0, .2, .3)); wl = lathe([(H.arch[1][2] + .035, W2 - .31), (H.arch[1][2] + .035, W2 - .08)], 40, 'y', 184, 356).at(XR, 0, RW) + lathe([(.02, W2 - .31), (H.arch[1][2] + .035, W2 - .31)], 40, 'y', 184, 356).at(XR, 0, RW); c.both('trim/cargo_wheelhouse_#', wl + Geo.of([(v, t[:, ::-1], None) for v, t, n in wl.p]), 'paint_in', 'car', S_, (0, .1, .3))

    if CB.get('taxi'):
        from fit import fit
        x, y = CB['taxi']; z = float(over([[x, y]])[0][2]); N = 'taxi/sign'; f = lambda P: smax(smax(np.abs(P[:, 0] - x) - .055 + (P[:, 2] - z - .02) * .16, np.abs(P[:, 1] - y) - .215 + (P[:, 2] - z) * .10, .022), np.maximum(P[:, 2] - z - .135, z + .012 - P[:, 2]), .016)
        c.add(N, solid(f, (x - .09, y - .25, z - .01), (x + .09, y + .25, z + .16), .006, .3), 'taxi', 'body/roof', 'body', (0, 0, 1.25), pivot=(x, y, z + .075)); c.add(N, box(.105, .34, .018, .006, (x, y, z + .009)), 'plastic_sm')
        for k, n in ((1, 'front'), (-1, 'rear')):
            g = ext(rrect(.330, .078, .010), .002, .0005); q = g._map([[0, 0, k], [-k, 0, 0], [0, 1, 0]] if 0 else [[0, 0, k], [k, 0, 0], [0, 1, 0]]).rot('y', -k * 9.1).at(x + k * .0465, y, z + .074); c.add('taxi/sign_' + n, q, 'taxi_' + n, N, 'body', (k * .1, 0, 1.25), pivot=(x + k * .0465, y, z + .074))
        o = fit(np.array(CB.get('meter', (.60, -.225, 1.000)), float)); T2 = lambda g, b=0.: g._map([[0, 0, -1], [-1, 0, 0], [0, 1, 0]]).rot('y', 14).at(*(o + np.array([-1, 0, .25]) * b)); c.add('taxi/meter', T2(ext(rrect(.150, .056, .007), .040, .003), -.022), 'plastic_sm', 'dash/top', 'interior', (-.5, 0, .95), pivot=tuple(o)); c.add('taxi/meter', box(.05, .06, .05, .006, (o[0] + .035, o[1], o[2] - .045)), 'plastic_sm'); c.add('taxi/meter_display', T2(ext(rrect(.128, .040, .003), .001, .0002), .0195), 'taxi_meter', 'taxi/meter', 'interior', (-.55, 0, .96), pivot=tuple(o))


def build(c, what=None): seats(c); lining(c); boot(c); belts(c); cards(c); extras(c)
lining_ = IN.lining_

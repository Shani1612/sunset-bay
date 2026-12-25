"""The outer panels and what is fixed to them: bonnet, wings, roof, sills, bumpers, grilles, tailgate, plates, wipers."""
from skin import *
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator


def heights(q, i, j, k):
    """A function (i, j) -> k through the panel's points (both halves)."""
    v = np.vstack([q[0], q[0] * [1, -1, 1]]); a = LinearNDInterpolator(v[:, [i, j]], v[:, k]); b = NearestNDInterpolator(v[:, [i, j]], v[:, k])
    def f(x, y): z = a(x, y); m = np.isnan(z); z = np.where(m, b(x, y), z); return z
    return f


def tuck(prof, x):
    """A wheel arch's liner, its lip kept inside the outer skin."""
    v, t, _ = lathe(prof, 72, 'y', 150, 392).at(x, 0, S.AZ).p[0]; v = v.copy(); m = v[:, 1] > .70; p, no = surf.cast(lambda q: S.body(q, False), np.column_stack([v[m, 0], 0 * v[m, 0] + 1.1, np.maximum(v[m, 2], .22)]), np.array([0, -1., 0]), .6, 60); v[m, 1] = np.where(no, .70, np.minimum(v[m, 1], p[:, 1] - .010)); return Geo(v, t)


def whole_(g): return Geo.of([q for v, t, n in g.p for q in ((v, t, None), (v, t[:, ::-1], None))])
def segd(x, y, a, b): a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1); return np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1])
def opening(c, name, f, D, depth, parent, mat='plastic', floor=None, both=False):
    v, n, t = piece('', f); D = np.array(D, float); e = surf.boundary(t); e = e[~mid(v[e].mean(1))]; k = len(v); w = np.vstack([np.column_stack([e[:, 1], e[:, 0], e[:, 0] + k]), np.column_stack([e[:, 1], e[:, 0] + k, e[:, 1] + k])]); g = Geo(np.vstack([v - n * .0015, v + D * depth]), w)
    if floor: g = g + Geo(v + D * depth, t, np.broadcast_to(-D, v.shape))
    (c.both(name, g, mat, parent, 'body', (.55, .1, 0)) if both else c.add(name, whole(g), mat, parent, 'body', (.95, 0, 0)))


def honeycomb(Q, s, sx, zoff, b, w=.0034, d=.014):
    A, B = [], []; lo, hi = Q.min(0), Q.max(0)
    for i in range(int(lo[0] / (1.5 * s * sx)) - 1, int(hi[0] / (1.5 * s * sx)) + 2):
        for j in range(-1, int((hi[1] - lo[1]) / (1.7 * s)) + 2):
            cx, cz = i * 1.5 * s * sx, lo[1] + (j + .5 * (i % 2)) * np.sqrt(3) * s; a = np.radians([0, 60, 120, 180]); q = np.column_stack([cx + s * sx * np.cos(a), cz + s * np.sin(a)])
            for k in range(3): A.append(q[k]); B.append(q[k + 1])
    A, B = np.array(A), np.array(B); m = poly_sd(Q, (A + B) / 2) < .004; A, B = A[m], B[m]; u, inv = np.unique(np.round(np.vstack([A, B]), 5), axis=0, return_inverse=True); inv = inv.ravel(); p = front(u, b); p0, p1 = p[inv[:len(A)]], p[inv[len(A):]]
    T = p1 - p0; T /= np.linalg.norm(T, axis=1, keepdims=True); D = np.array([-1., 0, 0]); W = np.cross(T, D); W /= np.linalg.norm(W, axis=1, keepdims=True); p0 = p0 - T * w * .3; p1 = p1 + T * w * .3
    V = np.stack([q + W * sg * w / 2 * (1 if dz else .55) + D * dz for q in (p0, p1) for dz in (0, d) for sg in (-1, 1)], 1).reshape(-1, 3); F = np.array([[0, 1, 5], [0, 5, 4], [0, 4, 6], [0, 6, 2], [1, 3, 7], [1, 7, 5]]); return Geo(V, (np.arange(len(p0))[:, None, None] * 8 + F[None]).reshape(-1, 3))


def plate(c, name, C_, tilt, parent, out, s='73-518-26'):
    """An Israeli plate: yellow, the blue strip on the left, embossed black figures; it faces +x before turning."""
    turn_ = lambda g: g._map([[0, 0, 1], [1, 0, 0], [0, 1, 0]]).rot('y', tilt)
    if C_[0] < 0: turn_ = lambda g: g._map([[0, 0, -1], [-1, 0, 0], [0, 1, 0]]).rot('y', tilt)
    P_ = lambda g: turn_(g).at(*C_); A = c.add
    A(name, P_(ext(rrect(.520, .110, .008), .0012, .0004).at(0, 0, .006)), 'plate', parent, 'body', out); A(name, P_(ext(rrect(.034, .098, .004), .0004, .0001).at(-.236, 0, .0072)), 'plate_blue'); A(name, P_(text(s, .098, .0010).scale(.86, 1, 1).at(.018, .002, .0072) + ext(rrect(.512, .102, .006), .0008, .0002, [rrect(.504, .094, .005)]).at(0, 0, .0072)), 'ink'); A(name, P_(text('IL', .020, .0006).at(-.236, -.034, .0076)), 'label')
    A(name + '_holder', P_(ext(rrect(.532, .122, .012), .006, .002) + join([cyl(.005, .0022, .0006, 14).at(x, 0, .0072) for x in (-.21, .245)])), 'plastic_sm', parent, 'body', tuple(np.array(out) * .85))


def build(c):
    A = c.add; S_ = 'body'
    # --- bonnet
    H = 'body/hood_hinge'; c.group(H, 'car', (1.010, 0, .900), S_, hinge='hood', axis=(0, -1, 0), open=.98); q = piece('hood'); A('body/hood', whole(skin(q)), 'paint', H, S_, OUT['hood']); hz = heights(q, 0, 1, 2)
    def inner(x, y):
        u = -poly_sd(S.HOOD, np.column_stack([x, y])); b = sstep(.115, .090, u)
        for a, e in (((1.96, 0), (1.21, .40)), ((1.96, 0), (1.21, -.40)), ((1.46, -.7), (1.46, .7)), ((1.80, -.6), (1.46, 0)), ((1.80, .6), (1.46, 0))): b = np.maximum(b, sstep(.048, .030, segd(x, y, a, e)))
        return hz(x, y) - .0085 - .020 * b * sstep(.004, .030, u) - .0015 * np.sin(x * 60) * 0
    A('body/hood_inner', sheet(inner, 1.02, 2.09, -.78, .78, .0125, [lambda x, y, a=a: np.hypot(x - a[0], y - a[1]) - .022 for a in ((1.66, .0), (1.33, .12), (1.33, -.12), (1.66, .32), (1.66, -.32), (1.28, .56), (1.28, -.56))], lambda x, y: poly_sd(S.HOOD, np.column_stack([x, y])) + .006, .0012, .5), 'paint_in', 'body/hood', S_, (.25, 0, .72))
    A('body/hood_striker', tube(bend([(1.955, .022, .792), (1.968, .022, .752), (1.968, -.022, .752), (1.955, -.022, .792)], .012), .0045, 8) + box(.05, .07, .004, .001, (1.955, 0, .792)), 'zinc', 'body/hood', S_, (.25, 0, .62)); se = ring(S.HOOD, 150, .040); A('body/hood_seal', tube(np.column_stack([se, hz(se[:, 0], se[:, 1]) - .030]), .0065, 8, True), 'seal', 'body/hood', S_, (.25, 0, .55))
    for s, k in (('L', 1), ('R', -1)):
        A('body/hood_hinge_' + s, sweep(bend([(1.14, k * .68, .897), (1.05, k * .68, .885), (1.010, k * .68, .900)], .02), rrect(.022, .004, .001), up=(0, k, 0)) + cyl(.010, .012, .002, 16, 'y').at(1.010, k * .68 - .006, .900), 'steel_black', H, S_, (.1, 0, .5)); x = dict(a=(1.16, k * .705, .790), ap='car', b=(1.46, k * .680, .872), bp=H)
        A('body/hood_strut_%s' % s, cyl(.0095, .27, .003, 18).aim(x['a'], x['b']), 'steel_black', 'car', S_, (0, k * .2, .55), **x); x2 = dict(a=x['b'], ap=H, b=x['a'], bp='car'); A('body/hood_strut_rod_%s' % s, cyl(.0045, .30, .001, 12).aim(x2['a'], x2['b']), 'chrome', 'car', S_, (0, k * .2, .62), **x2)
    # --- wings, roof, sides, sills
    q = piece('fender'); c.both('body/fender_#', skin(q), 'paint', 'car', S_, (.18, .62, .1)); c.both('body/fender_#', back(q), 'paint_in')
    A('body/roof', whole(skin(piece('roof'))), 'paint', 'car', S_, OUT['roof']); A('body/roof', whole(back(piece('roof'))), 'paint_in'); 
    e = [(x, .5555) for x in np.linspace(.42, -1.680, 72)]; yy = np.interp([p[0] for p in e], [-1.7, -1.2, -.5, .3, .45], [.5505, .568, .586, .579, .581]); d = over(np.column_stack([[p[0] for p in e], yy]), .0035); c.both('body/roof_ditch_#', sweep(d, rrect(.0095, .004, .0015, 2), up=(0, 0, 1)), 'seal', 'body/roof', S_, (0, .1, .85))
    # (the left flank has no fuel door)
    for s, n in (('L', 'shell_left'), ('R', 'shell')):
        g = skin(piece(n)); b = back(piece(n)); f = (lambda z: z) if s == 'L' else (lambda z: z.flip()); k = 1 if s == 'L' else -1; A('body/side_' + s, f(g), 'paint', 'car', S_, (0, k * .55, .30)); A('body/side_' + s, f(b), 'paint_in')
    br = [(0, 0), (.0004, .0003), (.0006, .008)]; c.both('body/blade_#', skin(piece('shell', 'blade'), br, .0008), 'gloss_black', 'body/side_#', S_, (0, .68, .32)); c.both('body/blade_#', back(piece('shell', 'blade'), .003), 'plastic_sm')
    c.both('body/sill_skirt_#', skin(piece('sill')), 'plastic', 'car', S_, (0, .55, -.25), dirt=.4); c.both('body/sill_skirt_#', back(piece('sill')), 'plastic')
    # the wheel arches' liners
    for x, n, y0 in ((XF, 'front', .56), (XR, 'rear', .688)): r = S.ARCH - .0015; c.both('body/liner_%s_#' % n, tuck([(r + .002, y0), (r + .002, .872), (r, .872), (r - .0015, .80), (r, .74), (r - .0015, .70), (r, y0)], x), 'felt', 'car', S_, (0, .42, .30), dirt=.8)
    r = S.ARCH - .003; c.both('body/liner_front_#', join([whole_(lathe([(r, .57), (r, .475), (r - .012, .468), (.20, .468)], 26, 'y', a, b).at(XF, 0, S.AZ)) for a, b in ((152, 226), (314, 390))]), 'felt')
    # --- bumpers
    F = 'body/bumper_front'; q = piece('fbump'); A(F, whole(skin(q)), 'paint', 'car', S_, OUT['fbump']); A(F, whole(back(q, .0025)), 'plastic_sm'); q = piece('fbump', 'valance'); A('body/splitter', whole(skin(q, [(0, 0), (.0008, .0006), (.001, .010)], -.002)), 'plastic', F, S_, (.75, 0, -.18), dirt=.3); yy = np.linspace(-.80, .80, 60); lp = front(np.column_stack([yy, 0 * yy + .203]), -.010); A('body/splitter', sweep(lp, rrect(.030, .009, .004), up=(0, 0, 1)), 'plastic')
    B = 'body/bumper_rear'; q = piece('rbump'); A(B, whole(skin(q)), 'paint', 'car', S_, OUT['rbump']); A(B, whole(back(q, .0025)), 'plastic_sm'); A('body/diffuser', whole(skin(piece('rbump', 'valance'), [(0, 0), (.0008, .0006), (.001, .010)], -.0015)), 'plastic', B, S_, (-.75, 0, -.18), dirt=.3)
    fin = join([box(.13, .009, .050, .003, rear([[y, .262]], .055)[0]) for y in (-.33, -.11, .11, .33)]); A('body/diffuser', fin, 'plastic')
    opening(c, 'body/grille_upper_frame', 'ugrille', (-1, 0, 0), .050, F, floor=1); opening(c, 'body/grille_lower_frame', 'mouth', (-1, 0, 0), .060, F); opening(c, 'body/fog_frame_#', 'fog', (-.9, -.43, 0), .045, F, floor=1, both=True)
    y = np.linspace(-.452, .452, 90); bars = []
    for z in (.700, .682, .664, .646, .628): m = np.abs(y) < np.interp(z, [.612, .655, .716], [.355, .458, .444]) - .003; bars.append(sweep(front(np.column_stack([y[m], np.full(m.sum(), z)]), .012), np.array([(-.009, -.0016), (.004, -.0035), (.009, -.0012), (.009, .0012), (.004, .0035), (-.009, .0016)]), up=(0, 0, 1)))
    A('body/grille_upper', join(bars) + join([box(.012, .005, .092, .002, front([[yy_, .664]], .024)[0]) for yy_ in (-.30, -.15, .0, .15, .30)]), 'gloss_black', F, S_, (1.0, 0, .05)); r = ring(S.UGR, 160, .0035); A('body/grille_trim', tube(front(r, .0005), .0032, 8, True), 'satin', F, S_, (1.12, 0, .05))
    A('body/grille_lower', honeycomb(S.MOUTH, .0150, 1.25, 0, .022), 'plastic_sm', F, S_, (1.0, 0, -.05)); y = np.linspace(-.60, .60, 60); A('body/grille_blade', sweep(front(np.column_stack([y, 0 * y + .345]), .010), np.array([(-.016, -.002), (.006, -.0065), (.012, 0), (.006, .0065), (-.016, .002)]), up=(0, 0, 1)), 'gloss_black', F, S_, (1.08, 0, -.05))
    sen = lambda p, d: lathe([(0, .0025), (.007, .0025), (.0085, .0012), (.0088, -.004)], 18).aim(p, np.array(p) + d); A('body/parking_sensors_front', join([sen(front([[yy_, .505]])[0], (1, .0, 0)) for yy_ in (-.62, -.33, .33, .62)]), 'gloss_black', F, S_, (.95, 0, 0)); A('body/parking_sensors_rear', join([sen(rear([[yy_, .50]])[0], (-1, 0, 0)) for yy_ in (-.66, -.24, .24, .66)]), 'gloss_black', B, S_, (-.95, 0, 0))
    p = front([[.62, .555]])[0]; A('body/tow_cover', ext(rrect(.056, .056, .010), .002, .0008, axis='x').rot('z', 12).at(*p) , 'paint', F, S_, (.95, .05, 0))
    p = front([[0, .550]])[0]; q_ = front([[.24, .550]])[0]; plate(c, 'body/plate_front', (q_[0] + .002, 0, .550), -1.5, F, (.95, 0, 0))
    # --- tailgate
    T = 'body/tailgate_hinge'; c.group(T, 'car', (-1.690, 0, 1.305), S_, hinge='tailgate', axis=(0, 1, 0), open=1.32); g = piece('gate'); A('body/tailgate', whole(skin(g)), 'paint', T, S_, OUT['gate'])
    A('body/gate_blade', whole(skin(piece('gate', 'blade'), br, .0008)), 'gloss_black', 'body/tailgate', S_, (-.95, 0, .40)); A('body/gate_blade', whole(back(piece('gate', 'blade'), .010)), 'plastic_sm')
    dd = lambda v: .006 + .030 * sstep(.004, .040, np.minimum(-S.gate(v), S.rear_glass(v))) ; A('body/tailgate_inner', whole(back(g, dd)), 'paint_in', 'body/tailgate', S_, (-.55, 0, .30))
    def sp(P_):
        x, y_, z = P_.T; ay = np.abs(y_); zt = S.roof(x) - .050 * ay ** 2 - .22 * smax(ay - .42, 0 * ay, .16) ** 2 + .0015; k = np.clip((-1.695 - x) / .17, 0, 1.2); return smax(smax(smax(z - zt, zt - .030 + .016 * k - z, .006), ay - .540 + .05 * k, .02), np.maximum(-1.868 + .22 * ay ** 2 - x, x + 1.717), .006)
    A('body/spoiler', solid(sp, (-1.96, -.58, 1.24), (-1.69, .58, 1.40), .0065, .3), 'paint', 'body/tailgate', S_, (-.80, 0, .60)); A('body/tailgate_latch', box(.05, .07, .035, .004, (-2.015, 0, .640)), 'zinc', 'body/tailgate', S_, (-.5, 0, .2)); hb = np.linspace(-.055, .055, 12); A('body/tailgate_handle', sweep(rear(np.column_stack([hb, 0 * hb + .806]), .004), rrect(.018, .024, .006), up=(0, 0, 1)), 'gloss_black', 'body/tailgate', S_, (-.90, 0, .35))
    A('body/badge', text('1.6', .042, .0022)._map([[0, 0, -1], [-1, 0, 0], [0, 1, 0]]).rot('y', 3).at(*(rear([[-.40, .735]])[0] + (.0015, 0, 0))), 'chrome', 'body/tailgate', S_, (-.90, 0, .30))
    for s, k in (('L', 1), ('R', -1)):
        a_, b_ = (-1.86, k * .625, .960), (-1.765, k * .560, 1.205); x = dict(a=a_, ap='car', b=b_, bp=T); A('body/gate_strut_' + s, cyl(.0095, .265, .003, 18).aim(a_, b_), 'steel_black', 'car', S_, (-.3, k * .2, .2), **x); x = dict(a=b_, ap=T, b=a_, bp='car'); A('body/gate_strut_rod_' + s, cyl(.0045, .27, .001, 12).aim(b_, a_), 'chrome', 'car', S_, (-.3, k * .2, .28), **x)
        A('body/gate_hinge_' + s, box(.07, .045, .005, .002, (-1.730, k * .36, 1.288)) + cyl(.008, .05, .002, 14, 'y').at(-1.690, k * .36 - .025, 1.300), 'steel_black', T, S_, (-.3, 0, .55))
    e = rear([[.24, .710]])[0]; e2 = rear([[0, .710]])[0]; plate(c, 'body/plate_rear', (e2[0] - .009, 0, .712), -4, 'body/tailgate', (-.95, 0, .30))
    # the frame that the tailgate shuts against
    def gf(P_):
        D = -S.body(P_, False); Dr = -S.rears(P_); u = poly_sd(S.GATE, np.column_stack([P_[:, 1], np.minimum(P_[:, 2], 1.25)])) + .048; x, y_, z = P_.T; top_ = np.maximum(-(z - 1.270), np.maximum(-1.730 - x, x + 1.625)); side_ = np.maximum(-u, Dr - .085); w = np.minimum(np.maximum(side_, z - 1.29), top_); return smax(smax(w, np.maximum(.024 - D, D - .075), .010), .585 - z, .01)
    A('body/gate_frame', solid(gf, (-2.12, -.86, .56), (-1.58, .86, 1.44), .0095, .3), 'paint_in', 'car', S_, (-.45, 0, .12)); se = ring(S.GATE, 170, .040); se = se[se[:, 1] < 1.245]; k = np.argmax(np.linalg.norm(np.diff(np.vstack([se, se[:1]]), axis=0), axis=1)); se = np.roll(se, -k - 1, 0); pp = rear(se, .040); top_l = np.array([[-1.740, pp[-1][1] * .96, 1.283], [-1.730, pp[-1][1] * .6, 1.297], [-1.730, pp[0][1] * .6, 1.297], [-1.740, pp[0][1] * .96, 1.283]]); A('body/gate_seal', tube(np.vstack([pp, top_l]), .0085, 8, True), 'seal', 'body/gate_frame', S_, (-.60, 0, .20)); A('body/gate_striker', tube(bend([(-2.008, .02, .600), (-2.008, .02, .63), (-2.008, -.02, .63), (-2.008, -.02, .600)], .008), .0045, 8), 'zinc', 'body/gate_frame', S_, (-.6, 0, .1))
    # --- fuel door (right)
    fh = side([[-1.250, .82]])[0]; c.group('body/fuel_hinge', 'car', (-1.262, -fh[1] + .012, .82), S_, hinge='fuel', axis=(0, 0, 1), open=1.9); A('body/fuel_door', skin(piece('fuel')).flip(), 'paint', 'body/fuel_hinge', S_, (0, -.85, .3)); A('body/fuel_door', back(piece('fuel'), .004).flip(), 'plastic_sm')
    cc = side([[-1.325, .82]])[0]; A('body/fuel_pocket', lathe([(.0655, .0), (.0640, .010), (.060, .045), (.034, .060), (.034, .064), (.066, .050), (.070, .0)], 40, 'y').scale(1, 1, 1).at(-1.325, -cc[1] + .006, .820), 'plastic_sm', 'car', S_, (0, -.65, .3))
    # --- the shelf between the firewall and the windscreen's foot; aerial, wipers, cowl
    A('body/cowl_shelf', sheet(lambda x, y: .905 - .035 * y ** 2 + .012 * sstep(.90, .96, x) + 0 * x, .70, 1.17, -.70, .70, .015, [], lambda x, y: x - (1.165 - .32 * y ** 2), .0015, .5), 'paint_in', 'car', S_, (.05, 0, .45))
    xa = -1.42; zr = float(over([[xa, 0]])[0][2])
    def fin_(P_): x, y_, z = P_.T; X = (x - xa) / .078; t = np.clip((z - zr + .01) / .062, 0, 1.2); return smax(np.abs(y_) - (.021 * (1 - t) + .003) * np.sqrt(np.clip(1 - np.abs(X + .10 * t) ** 2.2, 0, 1)), np.maximum(z - zr - .048 + .55 * np.maximum(x - xa + .035, 0), zr - .012 - z), .004)
    A('body/antenna', solid(fin_, (xa - .10, -.035, zr - .02), (xa + .10, .035, zr + .07), .0024, .5), 'paint', 'body/roof', S_, (0, 0, .95))
    q = piece('', 'cowl'); A('body/cowl', whole(skin(q, [(0, 0), (.0008, .0006), (.001, .012)], .010)), 'plastic', 'car', S_, (.1, 0, .70)); yv = np.r_[np.arange(-.60, -.15, .018), np.arange(.17, .62, .018)]; mx = 1.192 - .32 * yv ** 2; A('body/cowl', join([box(.036, .006, .005, .0015, p + (0, 0, -.007)) for p in over(np.column_stack([mx, yv]))]), 'plastic')
    for n, y0, y1, l in (('L', .52, -.10, .62), ('R', -.03, -.60, .53)):
        yy = np.linspace(y0 - .005, y1, 40); xg = np.array([surf.cast(lambda q: S.body(q, False), np.array([[2.0, b_, 1.004 + .020 * i / 39]]), np.array([-1., 0, 0]), 1.6, 120)[0][0] for i, b_ in enumerate(yy)]); N = surf.normals(S.body, xg); pv = np.array([1.166 - .32 * y0 ** 2, y0 + .035, .980]); nn = N[20]; W = 'body/wiper_%s_axis' % n; c.group(W, 'car', pv, S_, spin='wiper', axis=tuple(-nn), ratio=1.30 if n == 'L' else 1.25)
        A('body/wiper_' + n, sweep(xg + N * .0045, np.array([(-.0012, -.0045), (.0012, -.0045), (.0035, .002), (-.0035, .002)]), up=nn) + sweep(xg + N * .010, rrect(.012, .006, .002), up=nn) + tube(np.array([pv, pv * .75 + (xg[18] + nn * .022) * .25 + (0, 0, .010), xg[18] + nn * .021]), .0055, 10, scale=[1.7, 1.1, .8]) + cyl(.013, .020, .003, 20).at(pv[0], pv[1], pv[2] - .012), 'plastic_sm', W, S_, (.35, 0, .95))
    pv = rear([[0, 1.030]])[0] - (.012, 0, 0); yy = np.linspace(-.01, .30, 24); xg = rear(np.column_stack([yy, 1.062 + 0 * yy])); N = surf.normals(S.body, xg); W = 'body/wiper_rear_axis'; c.group(W, T, pv, S_, spin='wiper_rear', axis=tuple(-N[12]), ratio=1.6); A('body/wiper_rear', sweep(xg + N * .008, rrect(.011, .009, .002), up=N[12]) + tube(np.array([pv, pv + (0, .05, .012), xg[14] + N[14] * .016]), .006, 10) + cyl(.016, .022, .004, 24, 'x').at(pv[0] - .012, pv[1], pv[2]), 'plastic_sm', W, S_, (-1.0, 0, .45))

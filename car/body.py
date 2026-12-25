"""The outer panels and what is fixed to them: bonnet, wings, roof, sills, bumpers, grilles, tailgate, plates, wipers."""
from skin import *
from lines import L as L_
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator


def heights(q, i, j, k):
    """A function (i, j) -> k through the panel's points (both halves)."""
    v = np.vstack([q[0], q[0] * [1, -1, 1]]); a = LinearNDInterpolator(v[:, [i, j]], v[:, k]); b = NearestNDInterpolator(v[:, [i, j]], v[:, k])
    def f(x, y): z = a(x, y); m = np.isnan(z); z = np.where(m, b(x, y), z); return z
    return f


def tuck(prof, x):
    """A wheel arch's liner, its lip kept inside the outer skin."""
    v, t, _ = lathe(prof, 72, 'y', 159, 381).at(x, 0, S.AZ).p[0]; v = v.copy(); m = v[:, 1] > .70; p, no = surf.cast(lambda q: S.body(q, False), np.column_stack([v[m, 0], 0 * v[m, 0] + 1.1, np.maximum(v[m, 2], .22)]), np.array([0, -1., 0]), .6, 60); v[m, 1] = np.where(no, .70, np.minimum(v[m, 1], p[:, 1] - .010)); v[:, 2] = np.maximum(v[:, 2], S.under(v[:, 0]) + .004); return Geo(v, t)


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
    H = 'body/hood_hinge'; c.group(H, 'car', (1.140, 0, .902), S_, hinge='hood', axis=(0, -1, 0), open=.98); q = piece('hood'); A('body/hood', whole(skin(q)), 'paint', H, S_, OUT['hood']); hz = heights(q, 0, 1, 2)
    def inner(x, y):
        u = -poly_sd(S.HOOD, np.column_stack([x, y])); b = sstep(.115, .090, u)
        for a, e in (((2.08, 0), (1.30, .40)), ((2.08, 0), (1.30, -.40)), ((1.54, -.7), (1.54, .7)), ((1.88, -.6), (1.54, 0)), ((1.88, .6), (1.54, 0))): b = np.maximum(b, sstep(.048, .030, segd(x, y, a, e)))
        return hz(x, y) - .0085 - .020 * b * sstep(.004, .030, u) - .0015 * np.sin(x * 60) * 0
    A('body/hood_inner', sheet(inner, 1.12, 2.23, -.79, .79, .0125, [lambda x, y, a=a: np.hypot(x - a[0], y - a[1]) - .022 for a in ((1.74, .0), (1.42, .12), (1.42, -.12), (1.74, .32), (1.74, -.32), (1.38, .56), (1.38, -.56))], lambda x, y: poly_sd(S.HOOD, np.column_stack([x, y])) + .010, .0012, .5), 'paint_in', 'body/hood', S_, (.25, 0, .72))
    zs = float(hz(np.array([2.065]), np.array([0.]))[0]) - .032; A('body/hood_striker', tube(bend([(2.065, .022, zs), (2.078, .022, zs - .040), (2.078, -.022, zs - .040), (2.065, -.022, zs)], .012), .0045, 8) + box(.05, .07, .004, .001, (2.065, 0, zs)), 'zinc', 'body/hood', S_, (.25, 0, .62)); se = ring(S.HOOD, 150, .040); A('body/hood_seal', tube(np.column_stack([se, hz(se[:, 0], se[:, 1]) - .030]), .0065, 8, True), 'seal', 'body/hood', S_, (.25, 0, .55))
    for s, k in (('L', 1), ('R', -1)):
        A('body/hood_hinge_' + s, sweep(bend([(1.27, k * .66, .870), (1.18, k * .66, .885), (1.140, k * .66, .902)], .02), rrect(.022, .004, .001), up=(0, k, 0)) + cyl(.010, .012, .002, 16, 'y').at(1.140, k * .66 - .006, .902), 'steel_black', H, S_, (.1, 0, .5)); x = dict(a=(1.24, k * .700, .775), ap='car', b=(1.52, k * .660, .812), bp=H)
        A('body/hood_strut_%s' % s, cyl(.0095, .27, .003, 18).aim(x['a'], x['b']), 'steel_black', 'car', S_, (0, k * .2, .55), **x); x2 = dict(a=x['b'], ap=H, b=x['a'], bp='car'); A('body/hood_strut_rod_%s' % s, cyl(.0045, .30, .001, 12).aim(x2['a'], x2['b']), 'chrome', 'car', S_, (0, k * .2, .62), **x2)
    # --- wings, roof, sides, sills
    q = piece('fender'); c.both('body/fender_#', skin(q), 'paint', 'car', S_, (.18, .62, .1)); b, b2 = tint(back(q), ABOVE); c.both('body/fender_#', b, 'paint_in'); c.both('body/fender_#', b2, 'dash_low')
    A('body/roof', whole(skin(piece('roof'))), 'paint', 'car', S_, OUT['roof']); A('body/roof', whole(back(piece('roof'))), 'dash_low'); 
    e = L_('top', 'roof_line'); e = e[np.argsort(-e[:, 0])]; e = S.dense(e, .02); d = over(e + [0, .010], .0035); c.both('body/roof_ditch_#', sweep(d, rrect(.0095, .004, .0015, 2), up=(0, 0, 1)), 'seal', 'body/roof', S_, (0, .1, .85))
    # (the left flank has no fuel door)
    for s, n in (('L', 'shell_left'), ('R', 'shell')):
        g = skin(piece(n)); b = back(piece(n)); f = (lambda z: z) if s == 'L' else (lambda z: z.flip()); k = 1 if s == 'L' else -1; A('body/side_' + s, f(g), 'paint', 'car', S_, (0, k * .55, .30)); b, b2 = tint(b, ABOVE); A('body/side_' + s, f(b), 'paint_in'); A('body/side_' + s, f(b2), 'dash_low')
    br = [(0, 0), (.0004, .0003), (.0006, .008)]; c.both('body/window_trim_#', skin(piece('shell', 'trim'), br, .0008) + skin(piece('fender', 'trim'), br, .0008), 'gloss_black', 'body/fender_#', S_, (.05, .72, .25))
    c.both('body/sill_skirt_#', skin(piece('sill')), 'plastic', 'car', S_, (0, .55, -.25), dirt=.4); c.both('body/sill_skirt_#', back(piece('sill')), 'plastic')
    # the wheel arches' liners
    for x, n, y0 in ((S.XF, 'front', .56), (S.XR, 'rear', .688)): r = S.ARCH - .0015; c.both('body/liner_%s_#' % n, tuck([(r + .002, y0), (r + .002, .872), (r, .872), (r - .0015, .80), (r, .74), (r - .0015, .70), (r, y0)], x), 'felt', 'car', S_, (0, .42, .30), dirt=.8)
    c.both('body/liner_rear_#', box(.052, .13, .066, .006, (-.978, .765, .228)), 'felt')          # the air deflector before the rear wheel, as drawn
    r = S.ARCH - .003; c.both('body/liner_front_#', join([whole_(lathe([(r, .57), (r, .475), (r - .012, .468), (.20, .468)], 26, 'y', a, b).at(S.XF, 0, S.AZ)) for a, b in ((160, 226), (314, 380))]), 'felt')
    # --- bumpers
    F = 'body/bumper_front'; q = piece('fbump'); A(F, whole(skin(q)), 'paint', 'car', S_, OUT['fbump']); A(F, whole(back(q, .0025)), 'plastic_sm'); q = piece('fbump', 'valance'); A('body/splitter', whole(skin(q, [(0, 0), (.0008, .0006), (.001, .010)], -.002)), 'plastic', F, S_, (.75, 0, -.18), dirt=.3); yy = np.linspace(-.80, .80, 60); lp = front(np.column_stack([yy, 0 * yy + .204]), .006); A('body/splitter', sweep(lp, rrect(.030, .009, .004), up=(0, 0, 1)), 'plastic')
    B = 'body/bumper_rear'; q = piece('rbump'); A(B, whole(skin(q)), 'paint', 'car', S_, OUT['rbump']); A(B, whole(back(q, .0025)), 'plastic_sm'); A('body/diffuser', whole(skin(piece('rbump', 'valance'), [(0, 0), (.0008, .0006), (.001, .010)], -.0015)), 'plastic', B, S_, (-.75, 0, -.18), dirt=.3)
    fin = join([box(.13, .009, .040, .003, rear([[y, .318]], .055)[0]) for y in (-.33, -.11, .11, .33)]); A('body/diffuser', fin, 'plastic')
    opening(c, 'body/grille_upper_frame', 'ugrille', (-1, 0, 0), .050, F, floor=1); opening(c, 'body/grille_lower_frame', 'mouth', (-1, 0, 0), .060, F); opening(c, 'body/fog_frame_#', 'fog', (-.9, -.43, 0), .045, F, floor=1, both=True)
    y = np.linspace(-.30, .30, 90); bars = []
    for z in (.640, .624, .608, .594): m = poly_sd(S.UGR, np.column_stack([y, 0 * y + z])) < -.002; bars.append(sweep(front(np.column_stack([y[m], np.full(m.sum(), z)]), .012), np.array([(-.009, -.0016), (.004, -.0030), (.009, -.0012), (.009, .0012), (.004, .0030), (-.009, .0016)]), up=(0, 0, 1)))
    A('body/grille_upper', join(bars), 'gloss_black', F, S_, (1.0, 0, .05)); r = ring(S.UGR, 160, .0035); A('body/grille_trim', tube(front(r, .0005), .0032, 8, True), 'satin', F, S_, (1.12, 0, .05))
    A('body/grille_lower', honeycomb(S.MOUTH, .0150, 1.25, 0, .017), 'plastic_sm', F, S_, (1.0, 0, -.05)); y = np.linspace(-.525, .525, 80); A('body/grille_blade', sweep(front(np.column_stack([y, np.interp(np.abs(y), [0, .29, .366, .428, .469, .50, .53], [.226, .228, .236, .258, .282, .308, .338])]), .004), np.array([(-.016, -.002), (.006, -.0065), (.012, 0), (.006, .0065), (-.016, .002)]), up=(0, 0, 1)), 'gloss_black', F, S_, (1.08, 0, -.05))
    sen = lambda p, d: lathe([(0, .0025), (.007, .0025), (.0085, .0012), (.0088, -.004)], 18).aim(p, np.array(p) + d); A('body/parking_sensors_front', join([sen(front([[yy_, .505 if abs(yy_) > .5 else .572]])[0], (1, .0, 0)) for yy_ in (-.68, -.40, .40, .68)]), 'gloss_black', F, S_, (.95, 0, 0)); A('body/parking_sensors_rear', join([sen(rear([[yy_, .60]])[0], (-1, 0, 0)) for yy_ in (-.66, -.24, .24, .66)]), 'gloss_black', B, S_, (-.95, 0, 0))
    p = front([[.30, .580]])[0]; A('body/tow_cover', ext(rrect(.040, .040, .008), .002, .0008, axis='x').rot('z', 4).at(*p) , 'paint', F, S_, (.95, .05, 0))
    q_ = front([[0, .399]])[0]; plate(c, 'body/plate_front', (q_[0] - .006, 0, .399), 1.5, F, (.95, 0, 0))
    # --- tailgate
    T = 'body/tailgate_hinge'; c.group(T, 'car', (-1.325, 0, 1.372), S_, hinge='tailgate', axis=(0, 1, 0), open=1.32); g = piece('gate'); A('body/tailgate', whole(skin(g)), 'paint', T, S_, OUT['gate'])
    dd = lambda v: .006 + .030 * sstep(.004, .040, np.minimum(-S.gate(v), S.rear_glass(v))) ; A('body/tailgate_inner', whole(back(g, dd)), 'dash_low', 'body/tailgate', S_, (-.55, 0, .30))
    A('body/spoiler', whole(skin(piece('spoiler'))), 'paint', 'body/tailgate', S_, (-.80, 0, .62)); A('body/spoiler', whole(back(piece('spoiler'), .0025)), 'plastic_sm'); A('body/tailgate_latch', box(.05, .07, .035, .004, (-1.972, 0, .690)), 'zinc', 'body/tailgate', S_, (-.5, 0, .2)); hb = np.linspace(-.055, .055, 12); A('body/tailgate_handle', sweep(rear(np.column_stack([hb, 0 * hb + .690]), .004), rrect(.018, .024, .006), up=(0, 0, 1)), 'gloss_black', 'body/tailgate', S_, (-.90, 0, .35))
    A('body/badge', text('1.6', .042, .0022)._map([[0, 0, -1], [-1, 0, 0], [0, 1, 0]]).rot('y', 3).at(*(rear([[-.355, .735]])[0] + (.0015, 0, 0))), 'chrome', 'body/tailgate', S_, (-.90, 0, .30))
    for s, k in (('L', 1), ('R', -1)):
        a_, b_ = (-1.63, k * .590, .945), (-1.42, k * .535, 1.215); x = dict(a=a_, ap='car', b=b_, bp=T); A('body/gate_strut_' + s, cyl(.0095, .265, .003, 18).aim(a_, b_), 'steel_black', 'car', S_, (-.3, k * .2, .2), **x); x = dict(a=b_, ap=T, b=a_, bp='car'); A('body/gate_strut_rod_' + s, cyl(.0045, .27, .001, 12).aim(b_, a_), 'chrome', 'car', S_, (-.3, k * .2, .28), **x)
        A('body/gate_hinge_' + s, box(.07, .045, .005, .002, (-1.365, k * .36, 1.352)) + cyl(.008, .05, .002, 14, 'y').at(-1.325, k * .36 - .025, 1.362), 'steel_black', T, S_, (-.3, 0, .55))
    e2 = rear([[0, .461]])[0]; plate(c, 'body/plate_rear', (e2[0] - .009, 0, .461), -1, B, (-.95, 0, .30))
    # the frame that the tailgate shuts against
    def gf(P_):
        D = -S.body(P_, False); g_ = S.gate(P_); return smax(smax(smax(-.066 - g_, g_ - .030, .006), np.maximum(.024 - D, D - .070), .010), np.maximum(.640 - P_[:, 2], P_[:, 0] + 1.255), .01)
    lo_, up_ = tint(trimmed(gf, (-2.10, -.72, .62), (-1.24, .72, 1.44), .0085, lambda v: -.044 - S.gate(v)), ABOVE); A('body/gate_frame', lo_, 'paint_in', 'car', S_, (-.45, 0, .12)); A('body/gate_frame', up_, 'dash_low'); a = S.GATE[(S.GATE[:, 0] >= 0) & (S.GATE[:, 1] < 1.05)]; a = S.dense(a[np.argsort(a[:, 1] + .001 * a[:, 0])], .02) - [.036, 0]; a[:, 1] = np.maximum(a[:, 1], .700); a[:, 0] = np.maximum(a[:, 0], 0); pa = rear(a, .040); b = S.FIN[(S.FIN[:, 1] > 1.085) & (S.FIN[:, 1] < 1.32)]; b = S.dense(b[np.argsort(b[:, 1])], .02) - [.040, 0]; pb = side(b, .040); y = np.linspace(.42, 0, 8); pc = np.column_stack([0 * y - 1.368, y, 1.352 + 0 * y]); h = smooth_path(np.vstack([pa, pb, pc])[::3], 3); A('body/gate_frame', sweep(np.vstack([h, (h * [1, -1, 1])[::-1][1:-1]]) + [.004, 0, 0], rrect(.030, .030, .008, 3), True, up=(1, 0, 0)), 'dash_low'); A('body/gate_seal', tube(np.vstack([h, (h * [1, -1, 1])[::-1][1:-1]]), .0085, 8, True), 'seal', 'body/gate_frame', S_, (-.60, 0, .20)); A('body/gate_striker', tube(bend([(-1.965, .02, .650), (-1.965, .02, .68), (-1.965, -.02, .68), (-1.965, -.02, .650)], .008), .0045, 8), 'zinc', 'body/gate_frame', S_, (-.6, 0, .1))
    # --- fuel door (right)
    fh = side([[-1.275, .84]])[0]; c.group('body/fuel_hinge', 'car', (-1.290, -fh[1] + .012, .84), S_, hinge='fuel', axis=(0, 0, 1), open=1.9); A('body/fuel_door', skin(piece('fuel')).flip(), 'paint', 'body/fuel_hinge', S_, (0, -.85, .3)); A('body/fuel_door', back(piece('fuel'), .004).flip(), 'plastic_sm')
    cc = side([[-1.352, .84]])[0]; A('body/fuel_pocket', lathe([(.0655, .0), (.0640, .010), (.060, .045), (.034, .060), (.034, .064), (.066, .050), (.070, .0)], 40, 'y').scale(1, 1, 1).at(-1.352, -cc[1] + .006, .840), 'plastic_sm', 'car', S_, (0, -.65, .3))
    # --- the shelf between the firewall and the windscreen's foot; aerial, wipers, cowl
    A('body/cowl_shelf', sheet(lambda x, y: .905 - .035 * y ** 2 + .012 * sstep(.90, .96, x) + 0 * x, .70, 1.25, -.70, .70, .015, [], lambda x, y: x - (1.235 - .32 * y ** 2), .0015, .5), 'paint_in', 'car', S_, (.05, 0, .45))
    an = L_('side', 'antenna'); an = an[np.argsort(-an[:, 0])]; an = np.vstack([an, [an[:, 0].min(), 1.36], [an[:, 0].max(), 1.36]]); xm, xh = an[:, 0].mean(), np.ptp(an[:, 0]) / 2
    def fin_(P_): x, y_, z = P_.T; zr = S.roof(x) - .002; t = np.clip((z - zr) / .055, 0, 1.2); return smax(smax(poly_sd(an, P_[:, [0, 2]]), np.abs(y_) - (.023 * (1 - t) + .004) * np.sqrt(np.clip(1.02 - np.abs((x - an[:, 0].mean()) / .125) ** 2.4, 0, 1)), .004), zr - .010 - z, .002)
    A('body/antenna', solid(fin_, (an[:, 0].min() - .01, -.035, 1.38), (an[:, 0].max() + .01, .035, 1.49), .0024, .5), 'paint', 'body/roof', S_, (0, 0, .95))
    q = piece('', 'cowl'); A('body/cowl', whole(skin(q, [(0, 0), (.0008, .0006), (.001, .012)], .010)), 'plastic', 'car', S_, (.1, 0, .70)); yv = np.r_[np.arange(-.60, -.15, .018), np.arange(.17, .62, .018)]; mx = 1.262 - .32 * yv ** 2; A('body/cowl', join([box(.036, .006, .005, .0015, p + (0, 0, -.007)) for p in over(np.column_stack([mx, yv]))]), 'plastic')
    for n, y0, y1, l in (('L', .52, -.10, .62), ('R', -.03, -.60, .53)):
        yy = np.linspace(y0 - .005, y1, 40); xg = np.array([surf.cast(lambda q: S.body(q, False), np.array([[2.0, b_, .990 + .020 * i / 39]]), np.array([-1., 0, 0]), 1.6, 120)[0][0] for i, b_ in enumerate(yy)]); N = surf.normals(S.body, xg); pv = np.array([1.225 - .32 * y0 ** 2, y0 + .035, .962]); nn = N[20]; W = 'body/wiper_%s_axis' % n; c.group(W, 'car', pv, S_, spin='wiper', axis=tuple(-nn), ratio=1.30 if n == 'L' else 1.25)
        A('body/wiper_' + n, sweep(xg + N * .0045, np.array([(-.0012, -.0045), (.0012, -.0045), (.0035, .002), (-.0035, .002)]), up=nn) + sweep(xg + N * .0085, rrect(.012, .005, .002), up=nn) + tube(np.array([pv, pv * .75 + (xg[18] + nn * .017) * .25 + (0, 0, .006), xg[18] + nn * .015]), .0055, 10, scale=[1.7, 1.1, .8]) + cyl(.013, .020, .003, 20).at(pv[0], pv[1], pv[2] - .012), 'plastic_sm', W, S_, (.35, 0, .95))
    pv = rear([[0, 1.030]])[0] - (.005, 0, 0); yy = np.linspace(-.01, .30, 24); xg = rear(np.column_stack([yy, 1.062 + 0 * yy])); N = surf.normals(S.body, xg); W = 'body/wiper_rear_axis'; c.group(W, T, pv, S_, spin='wiper_rear', axis=tuple(-N[12]), ratio=1.6); A('body/wiper_rear', sweep(xg + N * .006, rrect(.011, .007, .002), up=N[12]) + tube(np.array([pv, pv + (0, .05, .008), xg[14] + N[14] * .011]), .005, 10) + cyl(.016, .022, .004, 24, 'x').at(pv[0] - .008, pv[1], pv[2]), 'plastic_sm', W, S_, (-1.0, 0, .45))

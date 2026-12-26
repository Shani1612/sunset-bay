"""The cabin: dashboard with working dials, screen and vents, console, pedals, seats, belts, door cards, carpets, headliner."""
from skin import *
import chassis as CH
DY = .365                                               # the driver's middle
S_ = 'interior'
WL = 1.005                                              # above it the pale trim, below it the dark


def parts(F, lo, hi, h, phi, keep=.35):
    """A solid cut in two along phi = 0: (where phi < 0, the rest)."""
    v, t = surf.mesh(F, lo, hi, h, 3); ph = phi(v); ph = np.where(np.abs(ph) < 1e-6, 1e-6, ph); v, t, _, s = surf.split(v, t, np.zeros(len(t), int), ph); r = []
    for k in (s < 0, s > 0): a, b, _ = surf.compact(v, t[k]); r.append(thin(a, b, F, keep))
    return r
def lining_(F, lo, hi, h, cuts, t=.003, keep=.35):
    """A sheet of lining on the surface F = 0, kept where every one of cuts(v, n) is under 0 (cut clean), with a back t further out."""
    v, f = surf.mesh(F, lo, hi, h, 3)
    for k in range(len(cuts(v[:2], v[:2]))):
        p = cuts(v, surf.normals(F, v))[k]; p = np.where(np.abs(p) < 1e-6, 1e-6, p); v, f, _, s = surf.split(v, f, np.zeros(len(f), int), p); v, f, _ = surf.compact(v, f[s < 0])
    g = thin(v, f, F, keep); a, b, n = g.p[0]; n = surf.normals(F, a); return Geo(a, b[:, ::-1], -n) if False else sheet_two(a, b, n, t)
def sheet_two(a, b, n, t):
    """Seen from the cabin and from behind."""
    e = np.cross(a[b[:, 1]] - a[b[:, 0]], a[b[:, 2]] - a[b[:, 0]]); out = np.einsum('ij,ij->i', e, n[b].sum(1)).sum() > 0; q = b if out else b[:, ::-1]; return Geo(a, q[:, ::-1], -n) + Geo(a + n * t, q, n)
def rbox(P, c, half, r): q = np.abs(P - np.array(c)) - np.array(half) + r; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
def tilt(P, c, deg): return turn(P, 'y', deg, c)
def stitch(p, n, step=.008, l=.0045, r=.00055):
    """A row of thread along a path p that lies on a surface with normals n."""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; g = []; at = lambda s: np.array([np.interp(s, d, p[:, i]) for i in range(3)]); u = np.arange(step / 2, d[-1] - l, step); N = np.column_stack([np.interp(u + l / 2, d, n[:, i]) for i in range(3)])
    a = np.column_stack([np.interp(u, d, p[:, i]) for i in range(3)]) + N * .0003; b = np.column_stack([np.interp(u + l, d, p[:, i]) for i in range(3)]) + N * .0003; T = b - a; T /= np.linalg.norm(T, axis=1, keepdims=True); W = np.cross(T, N); W /= np.linalg.norm(W, axis=1, keepdims=True)
    V = np.stack([a - W * r, a + N * r * 1.4, a + W * r, b - W * r, b + N * r * 1.4, b + W * r], 1).reshape(-1, 3); f = np.array([[0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4]]); return Geo(V, (np.arange(len(u))[:, None, None] * 6 + f).reshape(-1, 3))
def onto(F, P0, D, far=.4, n=90): D = np.array(D, float); p, _ = surf.cast(F, np.atleast_2d(P0).astype(float), D, far, n); return p, surf.normals(F, p)


# ---------------------------------------------------------------- the dashboard
DASH = outline([(1.120, .912, .02), (.900, .950, .3), (.660, .962, .10), (.578, .930, .045), (.572, .820, .05), (.622, .700, .06), (.655, .560, .05), (.760, .540, .04), (.980, .800, .1)])


def dash(P, cuts=True):
    x, y, z = P.T; ay = np.abs(y); X = x - .10 * ay ** 2 * 0 + .055 * smax(ay - .45, 0 * ay, .1); f = poly_sd(DASH, np.column_stack([X, z]))
    f = smin(f, np.maximum(rbox(tilt(P, (.68, DY, .970), -4), (.668, DY, .958), (.125, .188, .082), .038), -1), .030)                                       # the hood over the dials
    f = smin(f, rbox(tilt(P, (.60, 0, .78), 9), (.618, 0, .775), (.080, .152, .150), .030), .040)                                                          # the middle stack
    if cuts:
        f = smax(f, -rbox(tilt(P, (.60, DY, .965), -10), (.515, DY, .958), (.092, .158, .058), .022), .008)
        for yy, w in ((.640, .062), (-.640, .062), (.076, .064), (-.076, .064)): f = smax(f, -rbox(P, (.560 if abs(yy) > .3 else .528, yy, .868), (.050, w, .034), .010), .004)
        g = np.abs(poly_sd(outline([(-.225, .800, .02), (-.655, .800, .02), (-.655, .630, .03), (-.235, .630, .03)]), P[:, 1:])); f = np.maximum(f, np.where(x < .72, .0035 - g - 0 * x, -1) if False else -np.maximum(g - .0022, x - .74 + 0 * x) - 9 * (f < -.008))
    D = -S.sides(P); f = smax(f, .066 - D, .01); return smax(f, .012 - (-S.cabin(P)) - 9 * (z < .95), .004)


def disc(r, h=.002): return cyl(r, h, .0004, 56)


def dashboard(c):
    A = c.add; lo, hi = (.46, -.80, .52), (1.14, .80, 1.06); up, dn_ = parts(dash, lo, hi, .0078, lambda v: .842 - v[:, 2] + .0 * v[:, 0], .30)
    A('dash/top', up, 'dash', 'car', S_, (-.25, 0, .62)); A('dash/lower', dn_, 'dash_low', 'car', S_, (-.45, 0, .42)); F0 = lambda P: dash(P, False)
    for z, m in ((.842, 'satin'),):                      # a bright strip where the two halves meet, and a stitched seam on the padded top
        for a, b in ((.24, .72), (-.72, -.17)): y = np.linspace(a, b, 60); p, n = onto(F0, np.column_stack([0 * y + .40, y, 0 * y + z]), (1, 0, 0)); A('dash/strip', sweep(p + n * .0008, rrect(.0055, .0030, .0010, 2), up=(0, 0, 1)), m, 'dash/top', S_, (-.36, 0, .56))
    for a, b in ((.56, .73), (-.73, -.17)): y = np.linspace(a, b, 80); p, n = onto(F0, np.column_stack([0 * y + .40, y, 0 * y + .915]), (1, 0, 0)); A('dash/stitching', stitch(p, n), 'thread', 'dash/top', S_, (-.30, 0, .64))
    # vents: a frame, slats, a stem and a wheel
    for i, (y, x, w) in enumerate(((.640, .548, .060), (.076, .512, .062), (-.076, .512, .062), (-.640, .548, .060))):
        n = 'dash/vent_%d' % (i + 1); x = onto(F0, [[.3, y, .868]], (1, 0, 0), .5, 200)[0][0][0] - .001; o = (-.52, y * .25, .62); fr = ext(rrect(2 * w + .006, .074, .013), .010, .002, [rrect(2 * w - .008, .060, .009)])._map([[0, 0, -1], [1, 0, 0], [0, 1, 0]]).at(x + .006, y, .868); A(n, fr, 'satin', 'dash/top', S_, o)
        A(n, join([ext(rrect(.030, .0022, .0009), 2 * w - .012, .0004, axis='y').rot('y', 14).at(x + .020, y - w + .006, .868 + dz) for dz in (-.020, -.010, 0, .010, .020)] + [box(.02, .0022, .056, .0006, (x + .045, y + k, .868)) for k in np.linspace(-w + .012, w - .012, 9)]), 'plastic_sm'); A(n, box(.010, .020, .010, .003, (x + .004, y, .868)) + cyl(.010, .005, .001, 24, 'y').at(x + .010, y + w - .010, .868), 'gloss_black')
    # dials
    T_ = lambda g, C: g._map([[0, 0, -1], [-1, 0, 0], [0, 1, 0]]).rot('y', 10).at(*C); nn = np.array([-np.cos(np.radians(10)), 0, np.sin(np.radians(10))]); C = lambda y, b=0.: np.array([.606, DY + y, .957]) + nn * b
    A('dash/cluster', T_(ext(rrect(.300, .108, .018), .006, .001), C(0, -.008)), 'gloss_black', 'dash/top', S_, (-.44, 0, .64)); o = (-.50, 0, .68)
    for n, y, t in (('speed', .078, 'dial_speed'), ('rpm', -.078, 'dial_rpm')):
        c.add('dash/dial_' + n, T_(disc(.0500, .001), C(y, -.0015)), t, 'dash/cluster', S_, o, pivot=C(y)); A('dash/dial_ring_' + n, T_(lathe([(.0502, -.001), (.0502, .006), (.0520, .0075), (.0535, .006), (.0535, -.001)], 64), C(y)), 'satin', 'dash/cluster', S_, o)
        m = (0, 220, 0, np.radians(260)) if n == 'speed' else (0, 7000, 0, np.radians(260)); c.group('dash/needle_axis_' + n, 'dash/cluster', C(y), S_, spin=n, axis=tuple(-nn), map=[float(q) for q in m]); a = np.radians(220)       # at rest it points to zero, low on the left
        ne = ext(np.array([(-.012, -.0022), (.030, -.0013), (.0445, -.0004), (.0445, .0004), (.030, .0013), (-.012, .0022)]), .0012, .0002).rot('z', 220).at(0, 0, .0030); A('dash/needle_' + n, T_(ne, C(y)), 'needle', 'dash/needle_axis_' + n, S_, (-.58, 0, .70)); A('dash/needle_' + n, T_(cyl(.0085, .0045, .001, 30).at(0, 0, .0018), C(y)), 'gloss_black')
    c.add('dash/trip_display', T_(ext(rrect(.040, .066, .004), .001, .0002), C(0, -.0012)), 'trip', 'dash/cluster', S_, o, pivot=C(0)); A('dash/cluster_glass', T_(ext(rrect(.306, .112, .018), .002, .0005), C(0, .020)), 'glass_clear', 'dash/cluster', S_, (-.62, 0, .72))
    # the screen, the heating panel, the hazard button
    Q = np.array([.556, 0, .972]); T2 = lambda g, b=0.: g._map([[0, 0, -1], [-1, 0, 0], [0, 1, 0]]).rot('y', 8).at(*(Q + np.array([-1, 0, .14]) * b)); A('dash/screen', T2(ext(rrect(.262, .152, .012), .012, .003)), 'gloss_black', 'dash/top', S_, (-.50, 0, .84)); c.add('dash/screen_display', T2(ext(rrect(.244, .130, .004), .0006, .0001), .0121), 'screen', 'dash/screen', S_, (-.58, 0, .88), pivot=Q)
    A('dash/screen', box(.07, .10, .030, .008, (.590, 0, .905)), 'dash')
    xs = lambda y, z: onto(F0, [[.3, y, z]], (1, 0, 0), .5, 200)[0][0][0]; pz = .760; xp = xs(0, pz); T3 = lambda g, y, z, b=0.: g._map([[0, 0, -1], [-1, 0, 0], [0, 1, 0]]).rot('y', -9).at(xp + (z - pz) * -.158 * -1 * -1 - b, y, z)
    A('dash/climate', T3(ext(rrect(.256, .078, .012), .006, .002), 0, pz, -.002), 'gloss_black', 'dash/lower', S_, (-.62, 0, .42))
    for i, y in enumerate((.085, 0, -.085)): A('dash/climate_knob_%d' % (i + 1), T3(lathe([(.0225, 0), (.0225, .010), (.0205, .017), (.017, .0185), (0, .0185)], 40), y, pz, .004), 'plastic_sm', 'dash/climate', S_, (-.72, 0, .42)); A('dash/climate_knob_%d' % (i + 1), T3(lathe([(.0232, .001), (.0232, .006), (.0225, .007)], 40) + box(.002, .012, .0012, .0004, (0, .012, .0190)), y, pz, .004), 'satin')
    A('dash/buttons', join([T3(ext(rrect(.024, .012, .003), .004, .001), y, pz - .062, .000) for y in (-.105, -.070, -.035, .035, .070, .105)]), 'plastic_sm', 'dash/lower', S_, (-.66, 0, .40)); A('dash/hazard_button', T3(ext(rrect(.026, .014, .003), .005, .001), 0, pz - .062, .000), 'red_pl', 'dash/lower', S_, (-.66, 0, .40))
    A('dash/glovebox_handle', box(.010, .085, .020, .004, (xs(-.44, .770) - .003, -.44, .770)), 'gloss_black', 'dash/lower', S_, (-.62, 0, .40)); A('dash/light_switch', cyl(.020, .010, .002, 32).aim((xs(.62, .765) + .004, .62, .765), (xs(.62, .765) - 1, .62, .77)), 'plastic_sm', 'dash/lower', S_, (-.62, .1, .40))
    k = np.linspace(-.62, .62, 50); p = np.column_stack([0 * k + .985, k, .936 - .03 * k ** 2]); A('dash/defroster', join([box(.020, .006, .004, .001, q) for q in over_dash(np.column_stack([1.02 - .25 * k ** 2, k]))]), 'plastic_sm', 'dash/top', S_, (-.2, 0, .70))


def over_dash(xy): return onto(lambda P: dash(P, False), np.column_stack([xy, np.full(len(xy), 1.2)]), (0, 0, -1), .5, 200)[0] - (0, 0, .001)


# ---------------------------------------------------------------- seats
def cushion_f(w, l, th):
    """A squab lying flat: x forward, z up, its middle dished and quilted, the sides standing up."""
    def F(P):
        x, y, z = P.T; ay = np.abs(y); b = sstep(w * .56, w * .82, ay); top = th / 2 - .022 * (1 - b) + .020 * b - .012 * (x / l) ** 2 * 0 - .030 * sstep(.6 * l, 1.05 * l, x) * 1 + .010 * np.cos(np.clip(x / l, -1, 1) * 1.5)
        for xx in np.arange(-.68, .8, .34) * l: top = top - .0050 * np.exp(-((x - xx) / .0055) ** 2) * (1 - b)
        top = top - .0055 * np.exp(-((ay - w * .60) / .005) ** 2); q = np.maximum(np.abs(np.column_stack([x, y])) - np.array([l, w]) + .055, 0); side = np.linalg.norm(q, axis=1) - .055 + .010 * (z / th * 2) ** 2
        return smax(smax(side, z - top, .040), -th / 2 - z, .020)
    return F


def back_f(w, h, th, wing=.050):
    """A backrest standing up: z up from its foot, x forward."""
    def F(P):
        x, y, z = P.T; ay = np.abs(y); W = w * (1 - .16 * sstep(.45 * h, h, z)); b = sstep(W * .56, W * .84, ay); fr = th / 2 - .012 + wing * b * sstep(1.0 * h, .55 * h, z) + .014 * np.exp(-((z - .22 * h / .6 * .6) / .10) ** 2)
        for zz in np.arange(.20, .92, .17) * h: fr = fr - .0050 * np.exp(-((z - zz) / .0055) ** 2) * (1 - b)
        fr = fr - .0055 * np.exp(-((ay - W * .60) / .005) ** 2); q = np.maximum(np.column_stack([ay - W, np.abs(z - h / 2) - h / 2]) + .075, 0); side = np.linalg.norm(q, axis=1) - .075
        return smax(smax(side, x - fr, .040), -(x + th / 2 - .018 * sstep(.3 * h, h, z)), .025)
    return F


def seat(c, n, X, Y, Z, w, l, h, rec, parent='car', seams=True, rails=True):
    """One seat: squab, backrest, head rest. X, Z: the hinge between the two; rec the backrest's lean in degrees."""
    A = c.add; k = np.sign(Y) or 1; o = lambda a, b, e=0.: (e, k * a, b); th = .135; f = cushion_f(w, l, th); at = lambda g: g.rot('y', -5).at(X + l + .01, Y, Z)
    m, s = parts(f, (-l - .02, -w - .02, -th), (l + .02, w + .02, th), .0080, lambda v: np.maximum(np.abs(v[:, 1]) - w * .60, -v[:, 2] - .01), .33); A(n + '/cushion', at(m), 'fabric_acc', parent, S_, o(.0, .55)); A(n + '/cushion', at(s), 'leather')
    g = []
    for sy in (1, -1):
        for d in (-.007, .007): x = np.linspace(-l * .82, l * .86, 60); p, nn = onto(f, np.column_stack([x, 0 * x + sy * (w * .60 + d), 0 * x + .15]), (0, 0, -1), .3, 120); g.append(stitch(p, nn))
    A(n + '/cushion', at(join(g)), 'thread')
    F = back_f(w * .97, h, .115); at2 = lambda g: g.rot('y', -rec).at(X, Y, Z + .035); m, s = parts(F, (-.09, -w - .02, -.02), (.14, w + .02, h + .02), .0080, lambda v: np.maximum(np.abs(v[:, 1]) - w * .97 * (1 - .16 * sstep(.45 * h, h, v[:, 2])) * .60, -v[:, 0]), .33); A(n + '/backrest', at2(m), 'fabric_acc', parent, S_, o(.0, .80, -.12)); A(n + '/backrest', at2(s), 'leather'); g = []
    for sy in (1, -1):
        for d in (-.007, .007): z = np.linspace(.09, h * .90, 70); p, nn = onto(F, np.column_stack([0 * z + .2, sy * (w * .97 * (1 - .16 * sstep(.45 * h, h, z)) * .60 + d), z]), (-1, 0, 0), .3, 120); g.append(stitch(p, nn))
    A(n + '/backrest', at2(join(g)), 'thread')
    hr = lambda P: smax(((np.abs((P[:, 0]) / .052) ** 2.6 + np.abs(P[:, 1] / .135) ** 3.4 + np.abs(P[:, 2] / .088) ** 3 + 1e-9) ** (1 / 3) - 1) * .06, -(np.hypot(P[:, 0] + .0 - .16, P[:, 1] * .2) - .120), .01); H = lambda g: at2(g.at(.012, 0, h + .125)); A(n + '/headrest', H(solid(hr, (-.07, -.15, -.10), (.07, .15, .10), .0065, .35)), 'leather', n + '/backrest', S_, o(0, 1.05, -.18)); A(n + '/headrest', H(join([cyl(.0055, .13, .001, 14).at(-.008, y, -.165) for y in (-.058, .058)])), 'chrome'); A(n + '/headrest', H(join([lathe([(.011, 0), (.012, .003), (.012, .008), (.007, .011), (.0056, .011)], 20).at(-.008, y, -.128) for y in (-.058, .058)])), 'plastic_sm')
    if not rails: return
    fl = .222; A(n + '/rails', join([box(.52, .034, .022, .004, (X + l * .9, Y + s_ * .19, fl + .012)) + box(.44, .024, .020, .003, (X + l * .9, Y + s_ * .19, fl + .034)) for s_ in (1, -1)]), 'steel_black', parent, S_, o(0, .30)); A(n + '/frame', join([box(.44, .012, .085, .004, (X + l * .85, Y + s_ * .195, fl + .085)) for s_ in (1, -1)] + [tube([(X + l * 2 - .10, Y - .19, fl + .09), (X + l * 2 - .10, Y + .19, fl + .09)], .011, 14), tube([(X + .05, Y - .19, fl + .09), (X + .05, Y + .19, fl + .09)], .011, 14)]), 'steel_black', parent, S_, o(0, .38))
    q = outline([(-.255, .0, .04), (.24, .012, .03), (.23, .060, .03), (-.10, .095, .05), (-.235, .115, .05)]); sd = ext(q, .020, .006, axis='y'); A(n + '/side_cover', join([sd.at(X + l * .92, Y + (w - .012 if s_ > 0 else -w - .008), Z - .115) for s_ in (1, -1)]), 'dash', n + '/frame', S_, o(.14, .40)); y = Y + k * (w + .010); A(n + '/controls', cyl(.022, .010, .002, 28, 'y').at(X + .03, y - (.0 if k > 0 else .010), Z - .050) + box(.13, .012, .020, .005, (X + l + .06, y, Z - .072)), 'plastic_sm', n + '/side_cover', S_, o(.24, .40))
    y = Y - k * (w + .018); b = np.array([X + .05, y, fl + .06]); e = np.array([X - .02 + .03, y, Z + .075]); A(n + '/buckle', tube([b, e - (0, 0, .05)], .006, 10) + box(.024, .020, .075, .005, e), 'plastic_sm', 'car', S_, o(-.12, .45)); A(n + '/buckle', box(.016, .012, .004, .001, e + (0, 0, .0385)), 'red_pl')


def bench(c):
    """The rear seat: one squab, a backrest split 60/40, three head rests, belts."""
    A = c.add; X, Z, w, l, th, h = -1.150, .455, .620, .245, .150, .60; f0 = cushion_f(w, l, th)
    def f(P): y = P[:, 1]; yy = np.abs(np.abs(y) - .335) * .62 / .30; return f0(np.column_stack([P[:, 0], np.where(np.abs(y) > .10, np.minimum(yy, .60), .36), P[:, 2]])) * 0 + smax(f0(np.column_stack([P[:, 0], np.minimum(np.abs(np.abs(y) - .33) * 1.72, .42), P[:, 2]])), np.abs(y) - w, .035)
    at = lambda g: g.rot('y', -6).at(X + l + .02, 0, Z); m, s = parts(f, (-l - .02, -w - .02, -th), (l + .02, w + .02, th), .0095, lambda v: np.maximum(np.abs(np.abs(v[:, 1]) - .33) - .60 * .62 / 1.72, -v[:, 2] - .01), .30); A('rear_seat/cushion', at(m), 'fabric_acc', 'car', S_, (0, 0, .50)); A('rear_seat/cushion', at(s), 'leather')
    B0 = back_f(w, h, .125, .020); by = lambda y: np.minimum(np.abs(np.abs(y) - .33) * 1.66, .47)
    def B(P): y = P[:, 1]; return smax(B0(np.column_stack([P[:, 0], by(y), P[:, 2]])), np.abs(y) - w * (1 - .06 * sstep(.4 * h, h, P[:, 2])), .04)
    at2 = lambda g: g.rot('y', -24).at(X, 0, Z + .030); split_y = .125
    for n, lo, hi, sg in (('rear_seat/backrest_60', -w - .02, split_y, 1), ('rear_seat/backrest_40', split_y, w + .02, -1)):
        G = lambda P, sg=sg: smax(B(P), (P[:, 1] - split_y) * sg + .003, .010); m, s = parts(G, (-.09, lo - .01, -.02), (.12, hi + .01, h + .02), .0095, lambda v: np.maximum(np.abs(np.abs(v[:, 1]) - .33) - .60 * .62 / 1.66, -v[:, 0]), .30); o = (-.10, -.12 * sg, .72); A(n, at2(m), 'fabric_acc', 'car', S_, o); A(n, at2(s), 'leather')
    hr = lambda P: smax(((np.abs(P[:, 0] / .045) ** 2.6 + np.abs(P[:, 1] / .125) ** 3.4 + np.abs(P[:, 2] / .070) ** 3 + 1e-9) ** (1 / 3) - 1) * .05, -1 + 0 * P[:, 0], .01); g = solid(hr, (-.06, -.14, -.08), (.06, .14, .08), .0070, .35)
    for i, y in enumerate((.36, -.02, -.36)): A('rear_seat/headrest_%d' % (i + 1), at2((g if i != 1 else g.scale(1, .82, .8)).at(-.012, y, h + .060)), 'leather', 'rear_seat/backrest_60' if i else 'rear_seat/backrest_40', S_, (-.12, 0, .95)); A('rear_seat/headrest_%d' % (i + 1), at2(join([cyl(.0055, .06, .001, 12).at(-.012, y + q, h - .02) for q in (-.05, .05)])), 'chrome')
    for y in (.18, .13, -.13, -.18): p = np.array([-.915, y, Z + .070]); A('rear_seat/buckles', box(.020, .018, .060, .004, (X + .055, y, Z + .095)), 'plastic_sm', 'car', S_, (0, 0, .62)); A('rear_seat/buckles', box(.013, .010, .004, .001, (X + .055, y, Z + .126)), 'red_pl')


# ---------------------------------------------------------------- linings
def lining(c):
    A = c.add; Q1 = S.FD; import doors as DO; Q2 = DO.D_['R'][0]
    # pillars, sills and the boot's sides: a skin 91 mm in from the body's side, clear of the doors
    un = lambda P: np.minimum(poly_sd(Q1, P[:, [0, 2]]), poly_sd(Q2, P[:, [0, 2]])) + .058
    side_ = lambda P: S.sides(P) + .0925
    wl_ = lambda v: WL + .10 * sstep(-1.25, -1.45, v[:, 0]) - v[:, 2]
    def cut_(up): return lambda v, n: [-un(v), np.maximum(v[:, 0] - .80, -1.93 - v[:, 0]), .262 - v[:, 2], .040 + S.body(v, False), .392 - np.hypot(v[:, 0] - XR, v[:, 2] - S.AZ), S.tail(v[:, 2]) + .115 - v[:, 0], up * wl_(v)]
    lo, hi = (-1.95, .40, .25), (.82, .84, 1.42); a, b = [lining_(side_, lo, hi, .0095, cut_(k)) for k in (1, -1)]; c.both('trim/pillars_#', a, 'headliner', 'car', S_, (0, .22, .50)); c.both('trim/side_lower_#', b, 'dash_low', 'car', S_, (0, .24, .10))
    roof_ = lambda P: S.body(P, False) + .036
    g = lining_(roof_, (-1.68, -.004, 1.16), (.60, .66, 1.44), .0095, lambda v, n: [-un(v), n[:, 0] - .30, -.40 - n[:, 0], .42 - n[:, 2], -1.62 - v[:, 0], .0905 + S.sides(v), -v[:, 1]]); A('trim/headliner', g + g.flip(), 'headliner', 'car', S_, (0, 0, .62))
    # visors, lamp, grab handles, mirror
    zc = lambda x, y: float(over([[x, y]])[0][2]) - .040
    for s, k in (('L', 1), ('R', -1)):
        a_, b_ = np.array([.440, k * .33, zc(.440, k * .33) - .014]), np.array([.285, k * .33, zc(.285, k * .33) - .012]); d = a_ - b_; an = np.degrees(np.arctan2(-d[2], d[0])); M = (a_ + b_) / 2; A('trim/visor_' + s, ext(rrect(np.linalg.norm(d), .355, .022), .014, .005).at(0, 0, -.007).rot('y', an).at(*M), 'headliner', 'trim/headliner', S_, (.1, k * .08, .50)); A('trim/visor_' + s, tube([a_ + (.010, -.15 * k, .004), a_ + (.010, .165 * k, .004), a_ + (.012, .19 * k, .020)], .0042, 10) + ext(rrect(.07, .13, .008), .002, .0005).rot('y', an).at(*(M + (0, 0, -.0095))), 'dash_low')
        for n, x in (('front', .02), ('rear', -.78)):
            if (n, s) == ('front', 'L'): continue
            y = .515; z = float(-1) if False else zc(x, y) - .002; p = np.array([(x - .095, k * y, z), (x - .080, k * (y - .012), z - .030), (x - .05, k * (y - .018), z - .040), (x + .05, k * (y - .018), z - .040), (x + .080, k * (y - .012), z - .030), (x + .095, k * y, z)]); A('trim/grab_handle_%s_%s' % (n, s), tube(smooth_path(p, 6), .0085, 12), 'headliner', 'trim/headliner', S_, (0, k * .06, .52))
    z = zc(.20, 0); A('trim/dome_lamp', ext(rrect(.13, .17, .025), .012, .004).at(.20, 0, z - .012), 'headliner', 'trim/headliner', S_, (0, 0, .48)); A('trim/dome_lamp', join([ext(rrect(.075, .060, .010), .003, .001).at(.21, y, z - .0145) for y in (-.038, .038)]), 'L_dome'); A('trim/dome_lamp', join([ext(rrect(.014, .022, .003), .004, .001).at(.155, y, z - .0145) for y in (-.045, 0, .045)]), 'plastic_sm')
    g = float(front([[0, 1.325]])[0][0]); A('trim/mirror_stem', tube([(g - .012, 0, 1.325), (g - .050, 0, 1.310), (g - .070, 0, 1.292)], .008, 12) + box(.020, .040, .055, .006, (g - .018, 0, 1.318)), 'plastic_sm', 'car', S_, (-.12, 0, .40)); mo = outline([(-.118, -.028, .02), (.118, -.028, .02), (.125, .010, .02), (.105, .034, .02), (-.105, .034, .02), (-.125, .010, .02)]); T_ = lambda q, b=0.: q._map([[0, 0, -1], [-1, 0, 0], [0, 1, 0]]).rot('y', -6).rot('z', -13).at(g - .090 - b, .0, 1.285); A('trim/mirror', T_(ext(mo, .022, .008), -.022), 'plastic_sm', 'trim/mirror_stem', S_, (-.24, 0, .40)); A('trim/mirror', T_(ext(mo * .92, .0015, .0004), .0004), 'mirror')
    carpets(c)
    A('trim/boot_floor', sheet(lambda x, y: np.maximum(CH.rear_z(x, y) + .010, .450), -1.43, -1.12, -.462, .462, .0145, t=.003, keep=.4), 'carpet', 'car', S_, (-.35, 0, .20)); A('trim/boot_floor', ext(outline([(-1.40, .455, .03), (-1.40, -.455, .03), (-1.985, -.52, .05), (-1.985, .52, .05)]), .016, .004).at(0, 0, .434), 'carpet', 'car', S_, (-.35, 0, .20)); A('trim/boot_floor', box(.05, .10, .004, .001, (-1.93, 0, .4515)), 'plastic_sm')
    # the boot's sides: upright beside the floor, over the wheel houses and out to the shelf
    x_, z_ = np.linspace(0, 1, 28), np.r_[np.linspace(.400, .80, 12), np.linspace(.82, .965, 8)]; gx, gz = np.meshgrid(x_, z_, indexing='ij'); gx = -1.13 - gx * (.80 - .19 * sstep(.62, .965, gz)); e_ = np.interp(gx, [-1.93, -1.75, -1.40, -1.1], [.455, .56, .630, .640]); gy = np.minimum(np.interp(gx, [-1.93, -1.40], [.520, .462]) + (e_ - .47) * sstep(.74, .965, gz) + .012 * sstep(.05, .0, np.abs(gz - .60)), e_ + .03); m_ = len(z_); I, J = [q.ravel() for q in np.meshgrid(np.arange(27), np.arange(m_ - 1), indexing='ij')]; k_ = I * m_ + J; V_ = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()]); T_ = np.vstack([np.column_stack([k_, k_ + 1, k_ + m_ + 1]), np.column_stack([k_, k_ + m_ + 1, k_ + m_])]); g_ = Geo(V_, T_); c.both('trim/boot_side_#', g_ + Geo(V_, T_[:, ::-1]), 'felt_mat', 'car', S_, (-.30, .10, .22))
    A('trim/parcel_shelf', ext(outline([(-1.475, .625, .02), (-1.475, -.625, .02), (-1.690, -.565, .03), (-1.835, -.36, .05), (-1.850, 0, .05), (-1.835, .36, .05), (-1.690, .565, .03)]), .014, .005).at(0, 0, .985), 'felt_mat', 'car', S_, (-.20, 0, .45))
    def gt(P): x, y, z = P.T; D = -S.rears(P); return np.maximum(np.maximum(np.abs(D - .052) - .0032, S.gate(P) + .045), np.maximum(.665 - z, z - 1.012))
    A('trim/tailgate_card', solid(gt, (-2.03, -.70, .65), (-1.80, .70, 1.03), .0085, .3), 'dash_low', 'body/tailgate', S_, (-.42, 0, .30))


def carpets(c):
    A = c.add
    fz = lambda x, y: CH.floor_z(x, y) + .016; A('trim/carpet_front', sheet(fz, -.27, .685, -.70, .70, .0145, t=.003, keep=.35), 'carpet', 'car', S_, (0, 0, .16)); rz = lambda x, y: CH.rear_z(x, y) + .014 + .02 * sstep(-.62, -.70, x); A('trim/carpet_rear', sheet(rz, -.74, -.262, -.66, .66, .0145, t=.003, keep=.35), 'carpet', 'car', S_, (-.05, 0, .16))
    for s, k in (('L', 1), ('R', -1)):
        q = outline([(.02, k * .20, .03), (.02, k * .58, .04), (.56, k * .58, .06), (.56, k * .22, .05)]); mz = lambda x, y: CH.floor_z(x, 0 * y + .45) + .026; A('trim/mat_' + s, sheet(mz, .0, .58, min(k * .18, k * .60), max(k * .18, k * .60), .012, [], lambda x, y, q=q: poly_sd(q, np.column_stack([x, y])), .004, .4), 'felt_mat', 'trim/carpet_front', S_, (0, k * .05, .24)); r = ring(q, 120, .004); A('trim/mat_' + s, tube(np.column_stack([r, mz(r[:, 0], r[:, 1]) + .001]), .0028, 6, True), 'thread')
    # over the sills and at the foot of the firewall, where bare metal would show
    c.both('trim/sill_cover_#', ext(outline([(.690, .215, .004), (.690, .325, .012), (.700, .346, .012), (.800, .346, .008), (.800, .340, .003), (.704, .339, .010), (.696, .320, .010), (.696, .215, .003)]), 1.53, .001)._map([[0, 0, 1], [1, 0, 0], [0, 1, 0]]).at(-.80, 0, 0), 'plastic', 'car', S_, (0, .16, .08))
    A('trim/toe_carpet', sheet(lambda x, y: np.interp(x, [.60, .66, .700, .716], [.330, .420, .500, .640]), .60, .716, -.69, .69, .0145, [lambda x, y: np.abs(y) - .10 + 9 * (x > .70) * 0], t=.003, keep=.4), 'carpet', 'car', S_, (.05, 0, .20))


def console(c):
    A = c.add; top = surf.fair([(-.5, .515), (-.30, .515), (-.02, .492), (.30, .500), (.46, .560), (.60, .68)], .05)
    def F(P):
        x, y, z = P.T; w = .098 + .012 * sstep(.40, .56, x) ; f = smax(smax(np.abs(y) - w, z - top(x), .022), np.maximum(-.42 - x, x - .60), .02); f = smax(f, -rbox(P, (.300, 0, top(np.array([.3]))[0] + .012), (.082, .060, .026), .02), .008)
        for yy in (.0,): f = smax(f, -np.maximum(np.minimum(np.hypot(x - .165, y - .040), np.hypot(x - .165, y + .040)) - .0365, .430 - z), .004)
        return smax(f, -rbox(P, (.445, 0, .575), (.052, .075, .052), .012), .008)
    A('console/body', solid(F, (-.45, -.13, .30), (.62, .13, .72), .0072, .32), 'dash', 'car', S_, (-.10, 0, .45))
    A('console/cup_rings', join([lathe([(.0362, 0), (.0362, .002), (.0390, .0032), (.0415, .002), (.0415, 0)], 40).at(.165, y, float(top(np.array([.165]))[0]) - .0008) for y in (.040, -.040)]), 'satin', 'console/body', S_, (-.10, 0, .56))
    # the selector: gate plate, gaiter, lever
    z0 = float(top(np.array([.30]))[0]) - .013; A('console/selector_plate', ext(rrect(.156, .112, .018), .004, .001).at(.300, 0, z0), 'gloss_black', 'console/body', S_, (-.10, 0, .58)); A('console/selector_plate', join([text(q, .012, .0006).rot('z', -90).at(.355 - i * .030, .040, z0 + .0042) for i, q in enumerate('PRND')]), 'label'); G = 'console/selector'; c.group(G, 'car', (.300, 0, .44), S_, spin='shift', axis=(0, 1, 0), ratio=1)
    A('console/selector_gaiter', solid(lambda P: smax((np.hypot(P[:, 0] - .300, P[:, 1]) - .040 + .42 * (P[:, 2] - z0) + .0022 * np.sin(P[:, 2] * 520)) * .8, np.maximum(z0 - P[:, 2], P[:, 2] - z0 - .058), .004), (.25, -.05, z0 - .01), (.35, .05, z0 + .07), .0032, .4), 'leather', G, S_, (-.10, 0, .66))
    kn = lambda P: ((np.abs((P[:, 0] - .292) / .026) ** 2.4 + np.abs(P[:, 1] / .023) ** 2.4 + np.abs((P[:, 2] - z0 - .122) / .043) ** 2.6 + 1e-9) ** (1 / 2.5) - 1) * .025; A('console/selector_lever', cyl(.0065, .075, .001, 14).at(.300, 0, z0 + .03), 'chrome', G, S_, (-.10, 0, .74)); A('console/selector_lever', solid(kn, (.26, -.03, z0 + .07), (.33, .03, z0 + .17), .0034, .4), 'leather'); A('console/selector_lever', box(.010, .004, .018, .0015, (.2925, .0225, z0 + .125)) + lathe([(.0172, 0), (.0185, .002), (.0185, .006), (.0165, .008)], 30).at(.294, 0, z0 + .083), 'satin')
    # the hand brake and the arm rest with its lid
    a = np.array([-.115, .055, .515]); H = 'console/handbrake'; c.group(H, 'car', a, S_, spin='handbrake', axis=(0, -1, 0), ratio=.45); p = np.array([a, a + (.06, 0, .008), a + (.175, 0, .020)]); A('console/handbrake_lever', tube(p, .011, 16, scale=[1, 1, 1.1]) + box(.10, .034, .030, .008, a + (-.02, 0, -.004)), 'dash', H, S_, (-.12, .05, .62)); A('console/handbrake_lever', tube([p[2] - (.095, 0, .010), p[2] + (.004, 0, .0005)], .0165, 18, scale=[.9, 1.1]), 'leather'); A('console/handbrake_lever', cyl(.0072, .016, .002, 18, 'x').at(*(p[2] + (.003, 0, .0005))), 'chrome')
    ar = lambda P: rbox(P, (-.325, 0, .548), (.125, .088, .030), .022) + .0012 * np.cos(P[:, 0] * 0); A('console/armrest', solid(ar, (-.46, -.10, .50), (-.19, .10, .60), .0062, .35), 'leather', 'console/body', S_, (-.12, 0, .70)); g = []
    for s in (1, -1): x = np.linspace(-.43, -.22, 40); p_, n_ = onto(ar, np.column_stack([x, 0 * x + s * .062, 0 * x + .65]), (0, 0, -1), .2, 60); g.append(stitch(p_, n_))
    A('console/armrest', join(g), 'thread'); A('console/sockets', join([cyl(.0125, .006, .001, 24, 'x').at(.484, y, .578) for y in (-.030, .030)]) + box(.004, .05, .012, .002, (.487, 0, .552)), 'gloss_black', 'console/body', S_, (-.30, 0, .50))


def pedals(c):
    A = c.add
    for n, y, z, w, h, k, r in (('brake', .400, .372, .078, .050, 'brake', .16), ('accelerator', .285, .350, .048, .110, 'throttle', .22)):
        pv = (.660, y, .600); G = 'pedals/%s_axis' % n; c.group(G, 'car', pv, S_, spin=k, axis=(0, -1, 0), ratio=r); x = .545 if n == 'brake' else .570; o = (-.35, 0, .2); a = np.array([(.660, y, .600), (.640, y, .500), (x + .035, y, z + .040), (x + .010, y, z)]); A('pedals/' + n, sweep(smooth_path(a, 6), rrect(.024, .007, .002), up=(0, 1, 0)), 'steel_black', G, S_, o)
        T_ = lambda g: g._map([[0, 0, -1], [-1, 0, 0], [0, 1, 0]]).rot('y', 32).at(x, y, z); A('pedals/' + n, T_(ext(rrect(w, h, .008), .010, .003)), 'rubber'); A('pedals/' + n, T_(join([ext(rrect(w * .78, .0045, .002), .0016, .0005).at(0, q, .010) for q in np.linspace(-h * .34, h * .34, 4 if n == 'brake' else 8)])), 'satin')
    A('pedals/bracket', box(.05, .20, .06, .008, (.680, .345, .615)), 'steel_black', 'car', S_, (-.2, 0, .3)); A('pedals/foot_rest', ext(rrect(.082, .20, .015), .010, .003)._map([[0, 0, -1], [-1, 0, 0], [0, 1, 0]]).rot('y', 40).at(.575, .575, .345), 'rubber', 'car', S_, (-.3, .1, .2))


def belts(c):
    A = c.add
    for w, x0, xf, zt in (('F', -.235, -.255, 1.185), ('R', -1.335, -1.260, 1.150)):
        yt = float(side([[x0, zt]])[0][1]) - .104; yb = float(side([[xf, .36]])[0][1]) - .105; mid_ = float(side([[x0, .95]])[0][1]) - .104; o = (0, .10, .55); p = np.array([(x0, yt - .012, zt - .012), (x0, mid_ - .008, .95), (xf, yb - .004, .62), (xf, yb, .335 if w == 'F' else .60)]); c.both('belts/webbing_%s_#' % w, sweep(smooth_path(p, 8), rrect(.047, .0014, .0005, 1), up=(0, 1, 0)), 'belt', 'car', S_, o)
        c.both('belts/guide_%s_#' % w, (ext(rrect(.066, .040, .012), .007, .002, [rrect(.050, .009, .003)])._map([[1, 0, 0], [0, 0, 1], [0, 1, 0]]) + cyl(.013, .012, .002, 24, 'y').at(0, -.004, .024)).at(x0, yt - .008, zt), 'plastic_sm', 'car', S_, (0, .12, .62)); tz = .72 if w == 'F' else .80; ty = float(np.interp(tz, [.62, .95], [yb - .004, mid_ - .008])); c.both('belts/tongue_%s_#' % w, box(.052, .008, .030, .002, (x0 + (xf - x0) * .7, ty, tz)), 'plastic_sm', 'belts/webbing_%s_#' % w, S_, o); c.both('belts/tongue_%s_#' % w, box(.024, .003, .030, .001, (x0 + (xf - x0) * .7, ty, tz - .028)), 'chrome')


def cards(c):
    """The door cards, on the doors: the lining, arm rest, pull, lever, window switches, loudspeaker, pocket."""
    import doors as DO; A = c.add
    for w in 'FR':
        Q, GL, hp = DO.D_[w]; m = Q[:, 0].mean(); xa, xb = (.02, .52) if w == 'F' else (-.86, -.34); xm = (xa + xb) / 2; sw = (.62, .47) if w == 'F' else (-.50, .47); za = .735 if w == 'F' else .755
        def F(P):
            D = -S.sides(P); x, y, z = P.T; U = P[:, [0, 2]]; u = poly_sd(Q, U) + .034; g = poly_sd(GL, U) - .006; d0 = .0775; th = .0035
            bulge = .050 * sstep(xa - .05, xa + .06, x) * sstep(xb + .05, xb - .06, x) * np.exp(-(np.maximum(np.abs(z - za) - .012, 0) / .022) ** 2) + .010 * sstep(.99, .95, z) * sstep(za + .02, za + .10, z)
            pk = .038 * sstep(xa - .05, xa + .02, x) * sstep(xb + .03, xb - .08, x) * sstep(.325, .345, z) * sstep(.500, .488, z); outer = d0 + th + bulge + pk + (.0)
            f = smax((D - outer) * .8, (d0 - th) - D, .003); f = smax(f, u, .008); f = smax(f, -g, .004); f = np.maximum(f, .034 + S.body(P, False)); return np.maximum(f, -(np.maximum(np.abs(x - xm) - .19, .345 - z) + 0) - 99 * (np.minimum(np.abs(x - xm) - .19, 0) == 0) if False else -9)
        lo = (Q[:, 0].min(), .40, .27); hi = (Q[:, 0].max(), .86, 1.40); a, b = parts(F, lo, hi, .0075, lambda v: v[:, 2] - np.interp(v[:, 0], *DO.belt(GL)) - .002, .28)            # (a: below the window; over it the door's own black frame is seen)
        ins = lambda P, F=F: F(P); yy = lambda xz: onto(F, np.column_stack([np.atleast_2d(xz)[:, 0], 0 * np.atleast_2d(xz)[:, 0] + .30, np.atleast_2d(xz)[:, 1]]), (0, 1, 0), .6, 240)
        # the cloth panel above the arm rest
        cl = outline([(xa - .02, za + .062, .02), (xb + .04, za + .062, .02), (xb + .02, .895 + .02 * (w == 'R'), .04), (xa - .02, .895 + .02 * (w == 'R'), .04)]); v, t, _ = ext(cl, .001, .0002).p[0]; r = ring(cl, 160, 0); gx, gz = np.meshgrid(np.linspace(cl[:, 0].min(), cl[:, 0].max(), 40), np.linspace(cl[:, 1].min(), cl[:, 1].max(), 16), indexing='ij'); q = np.column_stack([gx.ravel(), gz.ravel()]); I, J = [z.ravel() for z in np.meshgrid(np.arange(39), np.arange(15), indexing='ij')]; k_ = I * 16 + J; tr = np.vstack([np.column_stack([k_, k_ + 16, k_ + 17]), np.column_stack([k_, k_ + 17, k_ + 1])]); v2, tr, _, sd = surf.split(np.column_stack([q, 0 * q[:, 0]]), tr, np.zeros(len(tr), int), poly_sd(cl, q) + 1e-7); v2, tr, _ = surf.compact(v2, tr[sd < 0]); p, nn = yy(v2[:, :2]); e = (np.cross(p[tr[0, 1]] - p[tr[0, 0]], p[tr[0, 2]] - p[tr[0, 0]]) @ nn[tr[0, 0]]) > 0; cloth = Geo(p + nn * .0012, tr if e else tr[:, ::-1], nn); r1, rn = yy(ring(cl, 200, -.004)); st = stitch(np.vstack([r1, r1[:1]]), np.vstack([rn, rn[:1]]))
        P1 = lambda x, z, d=0.: yy([[x, z]])[0][0] - np.array([0, d, 0]); ya = P1(xm, za)[1]; top_ = onto(F, [[xb - .10, ya + .030, za + .10]], (0, 0, -1), .2, 80)[0][0]; lv = P1(xb + .035 if w == 'F' else xb + .03, .855); sp = P1(sw[0], sw[1]); sr = .078 if w == 'F' else .060
        ls = lathe([(0, .004), (sr * .3, .006), (sr * .7, .0045), (sr, .001), (sr + .006, .0015), (sr + .008, -.004)], 56, 'y')._map(np.diag([1, -1, 1])).at(sp[0], sp[1], sp[2]); an = np.concatenate([np.column_stack([rr * np.cos(np.arange(k0) * 2 * np.pi / k0), rr * np.sin(np.arange(k0) * 2 * np.pi / k0)]) for rr, k0 in zip(np.linspace(.008, sr - .008, 8), (6, 12, 18, 25, 31, 37, 44, 50))]); dots = join([cyl(.0021, .0006, .0001, 6, 'y').at(sp[0] + i, sp[1] - np.interp(np.hypot(i, j), [0, sr * .3, sr * .7, sr], [.0045, .0066, .0050, .0014]) - .0002, sp[2] + j) for i, j in an])
        cup = ext(rrect(.115, .050, .016), .004, .001, [rrect(.103, .038, .012)])._map([[1, 0, 0], [0, 0, 1], [0, 1, 0]]).at(lv[0], lv[1] - .003, lv[2]); lev = sweep(smooth_path(np.array([lv + (.040, -.006, 0), lv + (.01, -.017, 0), lv + (-.036, -.020, 0)]), 6), rrect(.022, .006, .002), up=(0, 1, 0)); dark = ext(rrect(.106, .042, .013), .001, .0002)._map([[1, 0, 0], [0, 0, 1], [0, 1, 0]]).at(lv[0], lv[1] - .001, lv[2])
        n_sw = 4 if w == 'F' else 1; sws = join([box(.026, .018, .007, .002, top_ + (.0 - .034 * (i // 2), (i % 2) * .024 - .012 if n_sw > 1 else 0, .004)) for i in range(n_sw)]); swp = ext(rrect(.105 if n_sw > 1 else .05, .062 if n_sw > 1 else .036, .010), .003, .001).at(top_[0] - .015 * (n_sw > 1), top_[1], top_[2] - .001)
        pull = tube(smooth_path(np.array([(xa + .10, ya - .004, za + .020), (xa + .14, ya - .020, za + .045), (xa + .24, ya - .022, za + .055), (xa + .28, ya - .004, za + .040)]), 6), .011, 14)
        for s, k in (('L', 1), ('R', -1)):
            f = (lambda g: g) if s == 'L' else (lambda g: g.flip()); n = 'door_%s/card' % (w + s); H = 'door_%s_hinge' % (w + s); o = lambda q, z=0.: (0, k * q, z)
            A(n, f(a), 'dash_low', H, S_, o(.42)); A(n + '_cloth', f(cloth), 'fabric_acc', n, S_, o(.36)); A(n + '_cloth', f(st), 'thread'); A(n + '_lever', f(cup), 'satin', n, S_, o(.32)); A(n + '_lever', f(dark), 'plastic_sm'); A(n + '_lever', f(lev), 'chrome'); A(n + '_switches', f(swp), 'gloss_black', n, S_, o(.32, .05)); A(n + '_switches', f(sws), 'plastic_sm'); A(n + '_speaker', f(ls), 'dash', n, S_, o(.34)); A(n + '_speaker', f(dots), 'cable'); A(n + '_pull', f(pull), 'satin', n, S_, o(.30))


def build(c, what='DSLC'):
    if 'D' in what: dashboard(c); console(c); pedals(c)
    if 'S' in what: seat(c, 'seat_L', -.300, DY, .455, .262, .262, .620, 20); seat(c, 'seat_R', -.300, -DY, .455, .262, .262, .620, 20); bench(c)
    if 'L' in what: lining(c); belts(c)
    if 'C' in what: cards(c)
    if 'F' in what: carpets(c)

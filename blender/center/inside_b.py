# building B's inside, three floors round their void (run by make_outside.py after street.py, in its names). Everything of an
# upper floor is made as on the ground one and lifted by K.dy
TILE = 'ctr_tile'; IN = 'ctr_inb'; CEIL = lin('#efe8dc'); BAND = lin('#e9e4da'); INOX = lin('#b9bdc0'); GLS = lin('#dfeff0')
STO = [dict(z='GB0', o=OPEN0, v=None, up=V1, y=GYF - 5, c=3.92, yb=2.75), dict(z='GB1', o=OPEN1, v=V1, up=V2, y=GYF, c=3.92, yb=2.95, cols=1, port=Polygon([(60, 180), (230, 180), (230, 330), (60, 330)])), dict(z='GB2', o=OPEN2, v=V2, up=V3, y=5.12, c=3.78, yb=2.9, cols=1, par=1, frames=1), dict(z='GB3', o=OPEN3, v=V3, up=V3.difference(NV.buffer(.1)), y=10.12, c=3.02, yb=2.5, vine=1)]
OUT['ramps'] = []; rail_gaps = {1: [], 2: [], 3: []}; keepoff = {0: [], 1: [], 2: [], 3: []}
SOLID_ST = False; WHITE_ = lin('#efece5'); CREAM = (1, .965, .9)
WLN = []      # (every wall there is, by its floor's height: links.py closes what is left open)
def clad(x, h):
    """a plain wall: a dark foot, tall boards of wood between thin dark joints, a pale band with a line of light over them"""
    WLN.append((round(K.dy, 2), LineString(x.P))); n = max(1, round(x.L / 1.1)); q = x.cut([x.L * i / n for i in range(1, n)]); q.strip(IN, .03, 0, .03, .16, col=lin('#3a3632')); q.strip('ctr_wood', .02, .16, .02, h - .72, col=(.97, .93, .88)); q.strip(IN, .02, h - .66, .02, h, col=BAND); q.strip('ctr_lamp', .02, h - .72, .02, h - .66, col=(1, .88, .68))
    for i in range(1, n): (px, pz), e = x.at(x.L * i / n); K.box(IN, (px + e[0] * .02, (h - .56) / 2, pz + e[1] * .02), (e[1], -e[0]), (.025, h - .88, .02), lin('#2c2723'), skip='y+ y-')
def ramp(a, ya, b, yb, w): OUT['ramps'].append(dict(a=[round(a[0], 2), round(ya, 2), round(a[1], 2)], b=[round(b[0], 2), round(yb, 2), round(b[1], 2)], w=w))


def stairs(p, d, k):
    """a turning flight from floor k to the next: from p on the edge of the floor, out along d over the void, back beside itself"""
    y0 = STO[k]['y']; y1 = STO[k + 1]['y']; n = (d[1], -d[0]); W_, run, N = 1.45, .29, 15; rise = (y1 - y0) / (2 * N); L = N * run; o0, o1 = -.82, .82; ym = y0 + (y1 - y0) / 2; K.dy = 0
    for (o, ya, sg) in ((o0, y0, 1), (o1, ym, -1)):
        st = 0 if sg > 0 else L
        for i in range(N):
            c = along(p, d, st + sg * (i + .5) * run, n, o); y = ya + (i + 1) * rise
            K.box('ctr_tile', P3(c, y - .03), n, (W_, .06, run + .03), (.92, .9, .86)); K.box(IN, P3(along(c, d, -sg * run / 2), y - rise / 2), n, (W_, rise, .02), lin('#8f867a')); K.box(IN, P3(along(c, d, -sg * (run / 2 - .02)), y + .003), n, (W_, .006, .05), lin('#2b2a29'))
        a, b = along(p, d, st, n, o), along(p, d, st + sg * L, n, o); ramp(a, ya, b, ya + L / run * rise, W_ + .15)
        for s in (-1, 1):
            so = W_ / 2 + .03 * SOLID_ST; u, v = P3(along(a, n, s * so), ya), P3(along(b, n, s * so), ya + N * rise); m = lambda q, h: (q[0], q[1] + h, q[2])
            K.face(IN, [m(u, -.28), m(v, -.28), m(v, .1), m(u, .1)], (n[0] * s, 0, n[1] * s), col=BAND); K.face(IN, [m(u, -.28), m(v, -.28), m(v, .1), m(u, .1)], (-n[0] * s, 0, -n[1] * s), col=g(BAND, .8))
            if SOLID_ST: [K.face(IN, [m(u, .1), m(v, .1), m(v, .86), m(u, .86)], (n[0] * s * s2, 0, n[1] * s * s2), col=WHITE_) for s2 in (1, -1)]
            else: K.face('ctr_glass', [m(u, .14), m(v, .14), m(v, .95), m(u, .95)], (n[0] * s, 0, n[1] * s))
            K.tube('ctr_metal', m(u, 1.0), m(v, 1.0), .028, INOX, 8)
            for i in range(5): t = i / 4; q = tuple(u[j] + (v[j] - u[j]) * t for j in range(3)); K.tube('ctr_metal', m(q, .05), m(q, 1.0), .02, INOX, 6)
            for i in range(3): A_, B__ = along((u[0], u[2]), d, sg * L * i / 3), along((u[0], u[2]), d, sg * L * (i + 1) / 3); ya_, yb_ = ya + N * rise * i / 3, ya + N * rise * (i + 1) / 3; solid_line([A_, B__], .1, yb_ + 1.0, ya_ - .3)
        K.face(IN, [P3(along(a, n, -W_ / 2), ya - .28), P3(along(b, n, -W_ / 2), ya + N * rise - .28), P3(along(b, n, W_ / 2), ya + N * rise - .28), P3(along(a, n, W_ / 2), ya - .28)], (0, -1, 0), col=g(CEIL, .8))
    c = along(p, d, L + .7); q = [along(c, d, s * .72, n, t * 1.56) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    K.box('ctr_tile', P3(c, ym - .03), n, (3.12, .06, 1.44), (.92, .9, .86)); K.box(IN, P3(c, ym - .17), n, (3.1, .22, 1.42), BAND); level(Polygon(q), ym); P = [q[0], q[1], q[2], q[3]]
    for a, b in zip(P, P[1:]):
        [K.face(IN, [P3(a, ym - .28), P3(b, ym - .28), P3(b, ym + .86), P3(a, ym + .86)], (d[0] * s2, 0, d[1] * s2), col=WHITE_) for s2 in (1, -1)] if SOLID_ST else K.face('ctr_glass', [P3(a, ym + .1), P3(b, ym + .1), P3(b, ym + .95), P3(a, ym + .95)], (d[0], 0, d[1])); K.tube('ctr_metal', P3(a, ym + 1.0), P3(b, ym + 1.0), .028, INOX, 8); solid_line([a, b], .1, ym + 1.05, ym - .2)
        for q_ in (a, b): K.tube('ctr_metal', P3(q_, ym), P3(q_, ym + 1.0), .024, INOX, 6)
    foot = Polygon([along(p, d, s, n, t) for s, t in ((-.9, -2.1), (L + 2, -2.1), (L + 2, 2.1), (-.9, 2.1))]); keepoff[k].append(foot); keepoff[k + 1].append(foot); rail_gaps[k + 1].append(Polygon([along(p, d, s, n, t) for s, t in ((-1.2, -1.62), (.6, -1.62), (.6, 1.62), (-1.2, 1.62))]))


def escalator(a, b, k):
    """a pair of escalators from a on floor k to b on the next: flat ends, a slope of grooved steps, glass sides, black belts"""
    y0, y1 = STO[k]['y'], STO[k + 1]['y']; d = v2(a, b); n = (d[1], -d[0]); LL = math.dist(a, b); f = 1.5; s0, s1 = f, LL - f; K.dy = 0; dark = lin('#1b1c1e'); H = lambda s: y0 + (y1 - y0) * min(1, max(0, (s - s0) / (s1 - s0)))
    prof = [0, s0 - .35, s0 + .35, s1 - .35, s1 + .35, LL]; Y = [y0, y0 + .03, H(s0 + .35), H(s1 - .35), y1 - .03, y1]; S_ = list(zip(prof, Y))
    for o in (-.72, .72):
        for i in range(int((s1 - s0) / .4)):
            s = s0 + (i + .5) * (s1 - s0) / int((s1 - s0) / .4); y = H(s); K.box(IN, P3(along(a, d, s, n, o), y + .02), n, (.98, .03, .42), lin('#55585b')); K.box(IN, P3(along(a, d, s - .21, n, o), y - .1), n, (.98, .24, .015), lin('#303234')); K.box(IN, P3(along(a, d, s + .19, n, o), y + .037), n, (.98, .004, .03), lin('#d8b53a'))
        for e in (0, 1):
            c = along(a, d, (s0 + .05) / 2 if not e else (s1 + LL - .05) / 2, n, o); K.box('ctr_metal', P3(c, (y1 if e else y0) + .006), n, (1.0, .02, f), lin('#8f9396'))
            for j in range(9): K.box(IN, P3(along(c, n, -.44 + j * .11), (y1 if e else y0) + .018), d, (f * .5, .004, .05), lin('#4b4e51'))
        ramp(along(a, d, s0, n, o), y0, along(a, d, s1, n, o), y1, 1.05)
    for o in (-1.32, -.12, .12, 1.32):
        for (sa, ya), (sb, yb) in zip(S_, S_[1:]):
            pa, pb = along(a, d, sa, n, o), along(a, d, sb, n, o); K.face('ctr_glass', [P3(pa, ya + .22), P3(pb, yb + .22), P3(pb, yb + .92), P3(pa, ya + .92)], (n[0], 0, n[1])); K.tube(IN, P3(pa, ya + .97), P3(pb, yb + .97), .042, dark, 6)
            if abs(o) > 1 or True:
                for s in (-1, 1): K.face('ctr_metal', [P3(along(pa, n, s * .09), ya - .3), P3(along(pb, n, s * .09), yb - .3), P3(along(pb, n, s * .09), yb + .24), P3(along(pa, n, s * .09), ya + .24)], (n[0] * s, 0, n[1] * s), col=INOX)
                K.face('ctr_metal', [P3(along(pa, n, -.09), ya + .24), P3(along(pb, n, -.09), yb + .24), P3(along(pb, n, .09), yb + .24), P3(along(pa, n, .09), ya + .24)], (0, 1, 0), col=INOX)
        for s, y in ((0, y0), (LL, y1)): K.tube(IN, P3(along(a, d, s, n, o), y + .15), P3(along(a, d, s, n, o), y + .97), .042, dark, 6)
    for i in range(6):
        sa, sb = LL * i / 6, LL * (i + 1) / 6
        for o in (-1.32, 0, 1.32): solid_line([along(a, d, sa, n, o), along(a, d, sb, n, o)], .2, H(sb) + 1.0, H(sa) - .5)
    q = lambda s, o, y: P3(along(a, d, s, n, o), y); K.face('ctr_metal', [q(s0 - .4, -1.4, y0 - .02), q(s1 + .4, -1.4, y1 - .32), q(s1 + .4, 1.4, y1 - .32), q(s0 - .4, 1.4, y0 - .02)], (0, -1, 0), col=lin('#8d9194'))
    land = Polygon([along(a, d, s, n, t) for s, t in ((s1, -1.35), (LL + 1.3, -1.35), (LL + 1.3, 1.35), (s1, 1.35))]); level(land, y1); lip = land.intersection(STO[k + 1]['v']).difference(Polygon([along(a, d, s, n, t) for s, t in ((s1 - 1, -1.41), (LL, -1.41), (LL, 1.41), (s1 - 1, 1.41))])); flat(TILE, lip, y1, True); flat(IN, lip, y1 - .3, False, BAND)
    if k:      # (its foot stands out over the void too)
        land = Polygon([along(a, d, s, n, t) for s, t in ((-1.3, -1.35), (s0 + .1, -1.35), (s0 + .1, 1.35), (-1.3, 1.35))]); level(land, y0); lip = land.intersection(STO[k]['v']).difference(Polygon([along(a, d, s, n, t) for s, t in ((0, -1.41), (s0 + 1, -1.41), (s0 + 1, 1.41), (0, 1.41))])); flat(TILE, lip, y0, True); flat(IN, lip, y0 - .3, False, BAND)
        rail_gaps[k].append(Polygon([along(a, d, s, n, t) for s, t in ((-1.2, -1.42), (1.6, -1.42), (1.6, 1.42), (-1.2, 1.42))]))
    foot = Polygon([along(a, d, s, n, t) for s, t in ((-1.4, -2.0), (LL + 1.4, -2.0), (LL + 1.4, 2.0), (-1.4, 2.0))])
    keepoff[k].append(foot); keepoff[k + 1].append(foot); rail_gaps[k + 1].append(Polygon([along(a, d, s, n, t) for s, t in ((LL - 1.2, -1.42), (LL + 1.2, -1.42), (LL + 1.2, 1.42), (LL - 1.2, 1.42))]))


pp = lambda x, y: (x / 5 - 45, y / 5 + 195)
def stripes(poly, y):
    """the floor below: polished stone in wide curved stripes, dark red and black, round the middle of the island of shops"""
    c = Point(pp(900, 345)); w_ = 1.9
    for i in range(40):
        q = c.buffer((i + 1) * w_, quad_segs=48).difference(c.buffer(i * w_, quad_segs=48)).intersection(poly)
        if not q.is_empty: flat('ctr_gran', q, y, True, lin('#853c30') if i % 2 else lin('#434146'), 1 / 1.6)
def arch(x, h, yo=2.62):
    """the lower floor's wall: thick and pale, a wide opening with cut corners in front of each shop"""
    o = .34; L = x.L; m = min(1.0, L * .16); a, b = m, L - m; ch = .55; W_ = lin('#cfccc6'); F_ = x.off(o); wall_ = lambda s0, s1, y0, y1: x.sub(s0, s1).strip(IN, o, y0, o, y1, col=W_)
    wall_(0, a, .14, h); wall_(b, L, .14, h); wall_(a, b, yo, h)
    for s0, s1 in ((0, a), (b, L)): x.sub(s0, s1).strip(IN, o + .015, 0, o + .015, .14, col=lin('#2f2b29'))
    q = lambda s, y, of=o: (lambda p, e: (p[0] + e[0] * of, y, p[1] + e[1] * of))(*x.at(s))
    e = x.at(L / 2)[1]; O_ = [(a, 0), (a, yo - ch), (a + ch, yo), (b - ch, yo), (b, yo - ch), (b, 0)]
    K.face(IN, [q(a, yo - ch), q(a + ch, yo), q(a, yo)], (e[0], 0, e[1]), col=W_); K.face(IN, [q(b, yo - ch), q(b - ch, yo), q(b, yo)], (e[0], 0, e[1]), col=W_)
    cx_, cy_ = q(L / 2, 0)[0], q(L / 2, 0)[2]
    for (s0, y0), (s1, y1) in zip(O_, O_[1:]): p0, p1, p2, p3 = q(s0, y0), q(s1, y1), q(s1, y1, 0), q(s0, y0, 0); mid = tuple((p0[i] + p1[i]) / 2 for i in range(3)); K.face(IN, [p0, p1, p2, p3], (cx_ - mid[0], 1.2 - mid[1], cy_ - mid[2]), col=lin('#e9ddc6'))
    for s0, s1 in ((0, a), (b, L)): solid_line(x.sub(s0, s1).off(o - .12), .24, h)
def bigleaf(c, d, L, cg, dn=0.0):
    """a split leaf (philodendron): a bent midrib from c along d, with pointed lobes on both sides and gaps between them"""
    sd = unit((d[2], 0, -d[0])); P = [tuple(c[q] + d[q] * L * t + (0, 1, 0)[q] * (-.55 - dn) * L * t * t for q in range(3)) for t in (0, .3, .55, .78, 1)]
    for i in range(4):
        u, v = P[i], P[i + 1]; w = L * (.42, .56, .46, .22)[i]; ax_ = tuple(v[q] - u[q] for q in range(3)); m = tuple(u[q] + ax_[q] * .96 for q in range(3))
        for s_ in (-1, 1): tip = tuple(m[q] + sd[q] * s_ * w + ax_[q] * .35 - (0, 1, 0)[q] * w * .28 for q in range(3)); K.face(IN, [u, m, tip], (0, 1, 0), col=[g(cg, .6), cg, g(cg, 1.35)])
        K.face(IN, [tuple(u[q] - sd[q] * .02 for q in range(3)), tuple(u[q] + sd[q] * .02 for q in range(3)), v], (0, 1, 0), col=g(cg, 1.2))
def vines(run, y, off, k=1.0):
    """planting over an edge: clumps of big split leaves with bare stretches between them, and strands of small leaves that hang"""
    GR = [lin(c) for c in ('#355230', '#446339', '#294325', '#54733f', '#3c5a34')]; s = rnd.uniform(.3, .9)
    def leaf(c, sz, cg, e): a = rnd.uniform(0, 6.28); u = (math.cos(a) * sz, rnd.uniform(-.3, .5) * sz, math.sin(a) * sz); v = (-math.sin(a) * sz * .5, -sz * .6, math.cos(a) * sz * .5); K.face(IN, [tuple(c[i] - u[i] for i in range(3)), tuple(c[i] + v[i] for i in range(3)), tuple(c[i] + u[i] for i in range(3)), tuple(c[i] - v[i] for i in range(3))], (e[0], .6, e[1]), col=[g(cg, .7), cg, g(cg, 1.25), cg])
    while s < run.L:
        (x, z), e = run.at(s); d = (e[1], -e[0]); big = rnd.random() < .72 * k + .1; s += rnd.uniform(1.0, 1.7) if big else rnd.uniform(.7, 1.3)
        if big:
            for i in range(rnd.randint(8, 12)):
                a = rnd.uniform(-1.35, 1.35); el = rnd.uniform(.1, .95); h_ = (e[0] * math.cos(a) + d[0] * math.sin(a), e[1] * math.cos(a) + d[1] * math.sin(a)); bigleaf((x + d[0] * rnd.uniform(-.3, .3), y + rnd.uniform(0, .12), z + d[1] * rnd.uniform(-.3, .3)), unit((h_[0], el, h_[1])), rnd.uniform(.42, .78), rnd.choice(GR), rnd.uniform(0, .5))
        for _ in range(rnd.choice((1, 2, 3)) if rnd.random() < .75 else 0):
            L = rnd.choice((.5, .9, 1.4, 2.1)) * rnd.uniform(.8, 1.2); cg = rnd.choice(GR); w = rnd.uniform(-.45, .45); o_ = off + rnd.uniform(.04, .12)
            K.tube(IN, (x + d[0] * w + e[0] * o_, y, z + d[1] * w + e[1] * o_), (x + d[0] * w + e[0] * o_, y - L, z + d[1] * w + e[1] * o_), .006, g(cg, .7), 3)
            for i in range(int(L / .1)): leaf((x + d[0] * (w + .06 * math.sin(i * 1.9)) + e[0] * o_, y - i * .1, z + d[1] * (w + .06 * math.sin(i * 1.9)) + e[1] * o_), rnd.uniform(.045, .085), g(cg, rnd.uniform(.8, 1.2)), e)
def portal(run, h, step=6.0):
    """the pale wall on a void's edge as one opening after another with cut corners: piers that widen to their foot and head"""
    n = max(1, round(run.L / step)); W_ = lin('#e4e1db'); q = lambda s, y, o: (lambda p, e: (p[0] + e[0] * o, y, p[1] + e[1] * o))(*run.at(min(run.L, max(0, s)))); w, c_, T_ = .26, .55, .13
    for i in range(n + 1):
        s0 = run.L * i / n; e = run.at(min(run.L - .01, max(.01, s0)))[1]
        if any(LineString(w_).distance(Point(run.at(s0)[0])) < .85 for w_ in OUT['walk'] if len(w_) > 1): continue      # (not on the way in from a gate)
        for sg in ((1,) if i == 0 else (-1,) if i == n else (1, -1)):
            P = [(0, 0), (w + .28, 0), (w + .28, .1), (w, .38), (w, h - c_ - .1), (w + c_, h - .1), (w + c_, h), (0, h)]
            for o, f in ((T_, 1), (-T_, -1)):
                for k_ in ([0, 1, 2, 3], [0, 3, 4, 7], [7, 4, 5, 6]): K.face(IN, [q(s0 + sg * P[m][0], P[m][1], o) for m in k_], (e[0] * f, 0, e[1] * f), col=W_ if f > 0 else g(lin('#f0dfc0'), 1))
            for a, b in zip(P[1:6], P[2:7]): K.face(IN, [q(s0 + sg * a[0], a[1], T_), q(s0 + sg * b[0], b[1], T_), q(s0 + sg * b[0], b[1], -T_), q(s0 + sg * a[0], a[1], -T_)], (e[1] * sg * fw(run), .01 if a[1] < h / 2 else -.01, -e[0] * sg * fw(run)), col=lin('#f3e3c6'))
        (x, z), e = run.at(s0); solid([(x + math.cos(t) * .28, z + math.sin(t) * .28) for t in (0, 1.05, 2.1, 3.14, 4.19, 5.24)], h)
def fw(run): a, b = run.at(run.L * .4)[0], run.at(run.L * .4 + .1)[0]; e = run.at(run.L * .4)[1]; return 1 if (b[0] - a[0]) * e[1] - (b[1] - a[1]) * e[0] > 0 else -1
def screen(p, e, w=1.9, h=1.06):
    """a lit screen on a parapet: a dark frame, a made-up advertisement"""
    d = (e[1], -e[0]); K.box(IN, (p[0] + e[0] * .05, p[1], p[2] + e[1] * .05), d, (w, h, .08), lin('#17181a')); c = rnd.choice(('#e9c7a8', '#b9d2dc', '#f0d9d9', '#cfe0c2', '#e6d6ee')); q = lambda u, v: (p[0] + d[0] * u + e[0] * .095, p[1] + v, p[2] + d[1] * u + e[1] * .095); w2, h2 = w / 2 - .06, h / 2 - .06
    K.face('ctr_lamp', [q(-w2, -h2), q(w2, -h2), q(w2, h2), q(-w2, h2)], (e[0], 0, e[1]), col=[g(lin(c), .75), g(lin(c), .75), g(lin(c), 1.1), g(lin(c), 1.1)]); SG.put(K, f's{rnd.randrange(18)}', (p[0] + e[0] * .11, p[1] + .05, p[2] + e[1] * .11), e, w * .74, mat='ctr_signlit')
def cafe(p, R):
    """a round café on the lower floor: a pale floor, a counter, tables under lamps, a low rail"""
    K.zone = STO[0]['z']; K.dy = STO[0]['y'] - GYF; K.lathe(IN, p[0], p[1], [(R, .14), (R - .02, .16), (.0001, .16)], 40, lin('#ddd6ca')); cafe_floor(p, R); a0 = math.atan2(dl0[1], dl0[0])
    K.lathe('ctr_wood', p[0], p[1], [(1.3, .15), (1.3, 1.12)], 20, (.95, .9, .84)); K.lathe(IN, p[0], p[1], [(1.38, 1.1), (1.38, 1.17), (.85, 1.17), (.85, 1.1)], 20, lin('#2a2827')); K.lathe(IN, p[0], p[1], [(.85, 1.1), (.85, .15)], 20, lin('#544a40'), inside=True)
    solid([(p[0] + 1.36 * math.cos(t * math.pi / 6), p[1] + 1.36 * math.sin(t * math.pi / 6)) for t in range(12)], 1.2)
    for i in range(3): t = a0 + i * 2.09; cx, cz = p[0] + 1.1 * math.cos(t), p[1] + 1.1 * math.sin(t); dd = (-math.sin(t), math.cos(t)); K.box(IN, (cx, 1.33, cz), dd, (.5, .3, .32), lin('#2b2d30')); K.box('ctr_metal', (cx, 1.5, cz), dd, (.54, .05, .36), INOX); [K.lathe(IN, cx + dd[0] * u_, cz + dd[1] * u_, [(.03, 1.525), (.04, 1.61), (.0001, 1.61)], 8, WHITE) for u_ in (-.17, -.06, .05, .16)]; K.box('ctr_metal', (cx + math.cos(t) * .18, 1.3, cz + math.sin(t) * .18), dd, (.3, .05, .1), INOX)
    for i in range(8):
        t = a0 + i * math.pi / 4 + .2; x, z = p[0] + (R - 1.05) * math.cos(t), p[1] + (R - 1.05) * math.sin(t); K.lathe('ctr_wood', x, z, [(.34, .86), (.36, .87), (.36, .9), (.0001, .9)], 14, (.8, .7, .6)); K.tube('ctr_metal', (x, .16, z), (x, .87, z), .035, DARK2, 6); K.lathe('ctr_metal', x, z, [(.24, .16), (.22, .19), (.0001, .2)], 10, DARK2); solid([(x + .33 * math.cos(j * 1.05), z + .33 * math.sin(j * 1.05)) for j in range(6)], .95)
        for s_ in (-1, 1):
            cx, cz = x - math.sin(t) * .66 * s_, z + math.cos(t) * .66 * s_; dd = (math.cos(t), math.sin(t)); K.box('ctr_wood', (cx, .6, cz), dd, (.42, .04, .42), (.78, .66, .54)); K.box('ctr_wood', (cx - math.sin(t) * .2 * s_, .92, cz + math.cos(t) * .2 * s_), dd, (.42, .3, .03), (.78, .66, .54))
            for u, v in ((-.18, -.18), (.18, -.18), (.18, .18), (-.18, .18)): K.tube('ctr_metal', (cx + u, .16, cz + v), (cx + u, .6, cz + v), .014, DARK2, 4)
    K.dy = 0; keepoff[0].append(Point(p).buffer(R + .3))
def cafe_floor(p, R):
    for i in range(-14, 15):      # (small dark stars and rings on pale tiles)
        for j in range(-14, 15):
            x, z = p[0] + i * .34, p[1] + j * .34; m = math.hypot(i, j) * .34
            if m < 1.4 or m > R - .3 or (i + j) % 2: continue
            K.face(IN, [(x - .11, .165, z), (x, .165, z - .11), (x + .11, .165, z), (x, .165, z + .11)], (0, 1, 0), col=lin('#8b9096') if i % 2 else lin('#a98f74'))
    for a0, a1 in ((.35, 1.35), (1.75, 2.75), (3.5, 4.5), (4.9, 5.9)):      # (benches with tall backs)
        r_ = R - .12; n_ = 8; K.lathe('ctr_wood', p[0], p[1], [(r_, .16), (r_, 1.12)], n_, (.8, .62, .46), a0, a1); K.lathe('ctr_wood', p[0], p[1], [(r_ - .06, .62), (r_ - .06, 1.12)], n_, (.9, .72, .56), a0, a1, inside=True); K.lathe('ctr_wood', p[0], p[1], [(r_, 1.12), (r_ - .06, 1.12)], n_, (.9, .74, .6), a0, a1); K.lathe('ctr_wood', p[0], p[1], [(r_ - .06, .62), (r_ - .5, .62)], n_, (1, .82, .66), a0, a1); K.lathe('ctr_wood', p[0], p[1], [(r_ - .5, .16), (r_ - .5, .62)], n_, (.6, .46, .35), a0, a1, inside=True)
        for i in range(4): u, v = a0 + (a1 - a0) * i / 4, a0 + (a1 - a0) * (i + 1) / 4; q = [(p[0] + rr * math.cos(t), p[1] + rr * math.sin(t)) for rr, t in ((r_, u), (r_, v), (r_ - .5, v), (r_ - .5, u))]; solid(q, 1.15)
dl0 = v2(pp(850, 165), pp(1100, 250))
K.zone = 'GB2'
for k in (0, 1, 2): stairs(pp(1060, 260), v2(pp(1066, 272), (pp(1066, 272)[0] - (pp(1066, 272)[1] - pp(1054, 247)[1]), pp(1066, 272)[1] + (pp(1066, 272)[0] - pp(1054, 247)[0]))), k); stairs(pp(746, 159), (0, -1), k)
escalator(pp(1096, 284), pp(1080, 342), 1); escalator(pp(1057, 342), pp(1078, 276), 2); escalator(pp(1042, 318), pp(1012, 378), 0)
# the glass lift
lx, lz = pp(870.5, 249.5); [rail_gaps[k].append(Point(lx, lz + .9).buffer(.95)) for k in (1, 2, 3)]
K.dy = 0; K.zone = 'GB2'; K.lathe('ctr_glass', lx, lz, [(1.2, -4.85), (1.2, 12.9)], 16); solid([(lx + 1.25 * math.cos(t * math.pi / 5), lz + 1.25 * math.sin(t * math.pi / 5)) for t in range(10)], 14, -5)
for y in [.2] + [1.8 + 1.62 * i for i in range(-4, 7)]: K.lathe('ctr_metal', lx, lz, [(1.23, y), (1.26, y + .05), (1.23, y + .1)], 16, INOX)
for t in range(6): a = t * math.pi / 3 + .52; K.tube('ctr_metal', (lx + 1.22 * math.cos(a), -4.86, lz + 1.22 * math.sin(a)), (lx + 1.22 * math.cos(a), 13, lz + 1.22 * math.sin(a)), .045, INOX, 6)
for y in (5.12,): K.lathe('ctr_metal', lx, lz, [(.0001, y - .1), (1.1, y - .1), (1.1, y + .02), (.0001, y + .02)], 16, lin('#6d7174')); K.lathe('ctr_glass', lx, lz, [(1.08, y), (1.08, y + 2.2)], 16); K.lathe('ctr_metal', lx, lz, [(1.1, y + 2.2), (1.1, y + 2.4), (.4, y + 2.6), (.0001, y + 2.6)], 16, lin('#d9dcde')); K.lathe('ctr_lamp', lx, lz, [(.7, y + 2.19), (.0001, y + 2.19)], 12, (1, .96, .88))
for s in STO:
    y = s['y']
    for u in (-.36, .36): K.box('ctr_metal', (lx + u, y + 1.1, lz + 1.24), (1, 0), (.7, 2.15, .05), lin('#a9aeb2'))
    K.box('ctr_metal', (lx, y + 2.32, lz + 1.26), (1, 0), (1.7, .28, .12), DARK2); K.box('ctr_lamp', (lx, y + 2.32, lz + 1.325), (1, 0), (.3, .12, .01), lin('#ff8a3c'))

BANN = ('#2a2527', '#a3322d', '#2c3a4a', '#7a2f4a'); AXIS = [(138, 252), v2(pp(850, 165), pp(1100, 250))]
def dressing(k, s):
    """a floor's lights in the ceiling, the edge of its void (band, rail or planter) and the round columns along it"""
    O, V, UP = s['o'], s['v'], s['up']; y = s['y']; dy = y - GYF; walk = O.difference(V) if V is not None else O; cl_ = O.difference(UP); c, dl = AXIS; n = (dl[1], -dl[0]); K.dy = dy
    # the ceiling's lights: rows of flat panels, small spots by the shops
    in2 = cl_.buffer(-.45)
    for i in range(-50, 51):
        for j in range(-34, 35):
            p = along(c, dl, i * 1.8, n, j * 1.8)
            if in2.contains(Point(p)): K.lathe('ctr_lamp', p[0], p[1], [(.1, s['c'] - .006), (.0001, s['c'] - .008)], 8, (1, .93, .76)); K.lathe(IN, p[0], p[1], [(.16, s['c'] - .003), (.1, s['c'] - .02)], 10, lin('#fff3d6'))
    K.dy = 0      # (the edge is given by its real heights)
    # the void's edge: the pale band of the slab, a line of light under it, glass and a rail
    if V is not None:
        yc = STO[k - 1]['y'] - GYF + STO[k - 1]['c']; gaps = unary_union(rail_gaps[k]); fr_ = O.buffer(-.12)
        for q in polys(V):
            for ln in lm(LineString(orient(q, 1).exterior.coords)):
                r = Run(dens(list(ln.coords), 2.0)); r = r if q.contains(Point(r.at(r.L * .3)[0][0] + r.at(r.L * .3)[1][0] * .2, r.at(r.L * .3)[0][1] + r.at(r.L * .3)[1][1] * .2)) else Run(r.P[::-1])
                r.strip(IN, .03, yc - .06, .03, y + .06, col=BAND); r.strip(IN, .03, y + .06, -.1, y + .06, want=(0, 1, 0), col=BAND); r.strip(IN, .03, yc - .06, -.12, yc - .06, want=(0, -1, 0), col=g(BAND, .8)); r.strip('ctr_lamp', .04, yc + .1, .04, yc + .16, col=(1, .9, .72)); r.strip('ctr_metal', .045, y - .1, .045, y - .06, col=INOX)
                for pc in lm(LineString(r.P).intersection(fr_).difference(gaps)):
                    if pc.length < .3: continue
                    if s.get('par'):
                        x = Run(dens(list(pc.coords), 1.5)); solid_line(x.P, .16, y + 1.05, y - .2)
                        for a_ in ((.09, y, .16, y + .78), (.16, y + .78, -.22, y + .78), (-.22, y + .78, -.16, y)): x.strip(IN, *a_, want=(0, 1, 0) if a_[1] == a_[3] else None if a_[0] > 0 else (0, .01, 0), col=lin('#f0ede6'))
                        Run(x.P[::-1]).strip(IN, .16, y, .22, y + .78, col=lin('#e2dfd7')); x.strip(IN, .1, y + .785, -.14, y + .785, want=(0, 1, 0), col=lin('#3a2c20'))
                        for a, b in zip(x.P, x.P[1:]): K.tube('ctr_metal', P3(a, y + 1.02), P3(b, y + 1.02), .026, INOX, 6)
                        for a in x.P: K.box('ctr_metal', P3(a, y + .9), (1, 0), (.035, .24, .035), INOX, skip='y+ y-')
                        vines(x, y + .8, .17); t_ = 3.5
                        while t_ < x.L - 1.6:
                            (px, pz), e = x.at(t_); d_ = (e[1], -e[0])
                            if s.get('frames'):      # (black frames of lattice for the plants to climb)
                                for u in (-.75, .75): K.box(IN, (px + d_[0] * u, y + 1.5, pz + d_[1] * u), (1, 0), (.04, 1.5, .04), DARK2)
                                for j_ in range(6): K.box(IN, (px, y + .95 + j_ * .25, pz), d_, (1.5, .018, .018), DARK2)
                                for j_ in range(5): K.box(IN, (px + d_[0] * (-.5 + j_ * .25), y + 1.55, pz + d_[1] * (-.5 + j_ * .25)), (1, 0), (.018, 1.3, .018), DARK2)
                                for _ in range(26): u, h_ = rnd.uniform(-.7, .7), rnd.uniform(.8, 2.1); bigleaf((px + d_[0] * u, y + h_, pz + d_[1] * u), unit((e[0] * rnd.uniform(-1, 1) + d_[0] * rnd.uniform(-1, 1), .4, e[1] * rnd.uniform(-1, 1) + d_[1] * rnd.uniform(-1, 1))), rnd.uniform(.14, .26), lin(rnd.choice(('#4d7040', '#5f8349', '#3b5a31'))))
                            else: screen((px + e[0] * .17, y + .02, pz + e[1] * .17), e)
                            t_ += 6.4 if s.get('frames') else 13.0
                        continue
                    x = Run(list(pc.coords)); x = Run([x.at(x.L * i / max(1, round(x.L / 1.35)))[0] for i in range(max(1, round(x.L / 1.35)) + 1)]); x.strip('ctr_glass', -.03, y + .12, -.03, y + .98)
                    for a, b in zip(x.P, x.P[1:]): K.tube('ctr_metal', P3(a, y + 1.04), P3(b, y + 1.04), .032, INOX, 8)
                    for a in x.P: K.box('ctr_metal', P3(a, y + .52), (1, 0), (.045, 1.0, .045), INOX, skip='y+ y-')
                    solid_line(x.P, .12, y + 1.1, y - .2)
                    if s.get('vine'): vines(x, y + .1, .1, .5)
            if s.get('port') is not None:
                K.dy = dy; r3_ = Run(dens(list(orient(q.buffer(.32), 1).exterior.coords), 1.2)); r3_ = r3_ if q.contains(Point(r3_.at(5)[0][0] + r3_.at(5)[1][0] * .6, r3_.at(5)[0][1] + r3_.at(5)[1][1] * .6)) else Run(r3_.P[::-1])
                for pc in lm(LineString(r3_.P).intersection(s['port']).difference(unary_union([gaps.buffer(.5), UP.buffer(.05)])).intersection(O.buffer(-.4))):
                    if pc.length < 4: continue
                    x = Run(dens(list(pc.coords), 1.2)); portal(x, s['c']); m_ = max(1, round(x.L / 6.0))
                    for i in range(1, m_, 2):      # (a banner on every other pier)
                        (px, pz), e = x.at(x.L * i / m_)
                        if any(LineString(w_).distance(Point(px, pz)) < .85 for w_ in OUT['walk'] if len(w_) > 1): continue
                        K.box(IN, (px + e[0] * .5, 2.35, pz + e[1] * .5), (e[0], e[1]), (.66, 1.5, .03), lin(BANN[i // 2 % len(BANN)])); K.tube('ctr_metal', (px + e[0] * .1, 3.13, pz + e[1] * .1), (px + e[0] * .86, 3.13, pz + e[1] * .86), .015, INOX, 5)
                        for s2 in (-1, 1): SG.put(K, f's{(i * 5) % 18}', (px + e[0] * .5 + e[1] * s2 * .02, 2.55, pz + e[1] * .5 - e[0] * s2 * .02), (e[1] * s2, -e[0] * s2), .58)
                K.dy = 0
            if s.get('cols') and s.get('port') is None or s.get('cols') == 2:      # (round columns along the edge, warm under their lamps, a banner on some)
                r2_ = Run(dens(list(orient(q.buffer(.95), 1).exterior.coords), 1.0)); t = 2.0; kb = 0
                while t < r2_.L:
                    (x_, z_), e = r2_.at(t); t += 6.4; h_ = s['c']; K.dy = dy
                    if s.get('nocol') is not None and s['nocol'].contains(Point(x_, z_)) or not walk.buffer(-.5).contains(Point(x_, z_)) or UP.buffer(.42).contains(Point(x_, z_)) or unary_union(keepoff[k]).buffer(.7).contains(Point(x_, z_)): K.dy = 0; continue
                    cols = [lin('#cfc4b2'), lin('#ddd0b8'), lin('#f4e2bd'), lin('#fff0cb')]; ys = [0, .9, 2.4, 3.3, h_]
                    for q_ in range(4): K.lathe(IN, x_, z_, [(.36, ys[q_]), (.36, ys[q_ + 1])], 16, [cols[q_], cols[q_], cols[min(3, q_ + 1)], cols[min(3, q_ + 1)]])
                    K.lathe(IN, x_, z_, [(.4, 0), (.4, .14), (.36, .16)], 16, lin('#6b6258')); solid([(x_ + .37 * math.cos(a_ * math.pi / 4), z_ + .37 * math.sin(a_ * math.pi / 4)) for a_ in range(8)], h_); K.dy = 0; keepoff[k].append(Point(x_, z_).buffer(.82)); kb += 1
# ---- the floors
for k, s in enumerate(STO):
    O, V, UP = s['o'], s['v'], s['up']; K.zone = s['z']; K.dy = 0; y = s['y']; dy = y - GYF; walk = O.difference(V) if V is not None else O
    if k == 0: stripes(walk, y)
    else: flat(TILE, walk, y, True, CREAM)
    cl_ = O.difference(UP); flat('ctr_ceil', cl_, dy + s['c'], False, lin('#fbecd2'), 1 / 2.4)
    if k == 1:
        level(walk, y); gyadd_ = [gyadd(q, GYF) for q in polys(walk)]
        for q in polys(O): OUT['gal'].append(rnd2(q.simplify(.05).exterior.coords[:-1]))
    else:
        level(walk, y)
        for q in polys(O): OUT.setdefault('galU', []).append([y, rnd2(q.simplify(.05).exterior.coords[:-1])])
    # the walls: shops all along them, of the depth there is room for
    room = (ROOM if k == 1 else B.buffer(-.75)).difference(O.buffer(.02)); taken = [b for b in boxes] if k == 1 else []; K.dy = dy; inn = O.buffer(-.0)
    ends = unary_union([br1.buffer(1.3), br2.buffer(1.3)]).intersection(B.exterior.buffer(2.6)) if k > 1 else Point(0, 0) if k == 0 else unary_union([Point(g_['x'], g_['z']).buffer(1) for g_ in OUT['gates'] if g_['b'] == 'B'])
    ex = unary_union([ends] + ([GBp.exterior.buffer(.12)] if k == 1 else []) + boxes * (k == 1) + [NT.buffer(.1)])
    for q in polys(O):
        for ring in [orient(q, 1).exterior] + list(orient(q, 1).interiors):
            for ln in lm(LineString(ring.coords).difference(ex)):
                if k == 1 and not GBp.buffer(.2).contains(ln.interpolate(.5, True)): continue      # (the ways in from the gates go on outside, under the overhang: no walls there)
                r = Run(list(ln.coords))
                for x in parts(r, 6.6 if k else 5.6):
                    if x.L < .05: continue
                    D = 0; m_ = x.at(x.L / 2)[0]
                    if k == 3 and V3.buffer(.6).contains(Point(m_)):          # (the big white wall that curves over the void)
                        WLN.append((round(dy, 2), LineString(x.P))); x.strip(IN, 0, -1.2, 0, s['c'] + .2, col=lin('#eceae5')); solid_line(x.off(-.12), .25, s['c']); continue
                    if x.L > 2.6:
                        if x.L > 3.3: D, bk = fitdeep(x, room.buffer(.05), taken)
                        for t in (2.8, 2, 1.3) if not D else ():
                            bk = Polygon(x.P + x.off(-t)[::-1]).buffer(0)
                            if bk.difference(room).area < .12 * t and not bk.buffer(-.12).intersects(unary_union(taken) if taken else Point(0, 0)): D = t; break
                    if D >= 3.6 and x.L > 3.3: taken.append(bk); mallshop(x, D, min(3.7, s['c'] - .12), s['c'])
                    elif D: taken.append(bk); FR['yb'] = s['yb']; FR['in'] = IN; FR['room'] = room; FR['arch'] = k == 0; front(x, D, True, s['c']); FR.clear(); k or arch(x, s['c'])
                    else:
                        clad(x, s['c']); solid_line(x.off(-.12), .25, s['c'])
                        if x.L > 2.5: (px, pz), e = x.at(x.L / 2); SG.put(K, rnd.choice(('new', 'sale')), (px + e[0] * .06, 1.7, pz + e[1] * .06), e, 1.1, mat='ctr_signlit')
    # (the stairs' shaft in the north: plain walls)
    for ln in lm(LineString(orient(polys(O)[0], 1).exterior.coords).intersection(NT.buffer(.1)).difference(Point(pp(746, 172)).buffer(.1))):
        x = Run(list(ln.coords)); x.strip(IN, .02, 0, .02, 4.98 if k < 3 else s['c'], col=lin('#ddd5c6')); solid_line(x.off(-.12), .25, 4.9)
    dressing(k, s)
K.dy = 0; K.zone = 'GB3'; c, dl = AXIS; n = (dl[1], -dl[0])
# over the void: a pale sky of glass between white beams
sky = V3.difference(NV.buffer(.1)); flat('ctr_lamp', sky, 13.12, False, lin('#dcebf4')); yc = STO[3]['y'] - GYF + STO[3]['c']
for q in polys(sky):
    r = Run(dens(list(orient(q, 1).exterior.coords), 2.0)); r.strip(IN, .02, yc, .02, 13.12, col=BAND); Run(r.P[::-1]).strip(IN, .02, yc, .02, 13.12, col=BAND)
    for i in range(-30, 31):
        for dd, st in ((dl, 2.4), (n, 1.25)):
            m = (dd[1], -dd[0]); lnn = LineString([along(c, dd, -60, m, i * st), along(c, dd, 60, m, i * st)]).intersection(q)
            for z_ in lines(lnn): a, b = z_.coords[0], z_.coords[-1]; K.box(IN, ((a[0] + b[0]) / 2, 13.03 if st > 2 else 13.08, (a[1] + b[1]) / 2), dd, (math.dist(a, b), .18 if st > 2 else .08, .14 if st > 2 else .05), g(BAND, .95), skip='y+')
# ---- palms and pots on the ground floor, benches round them
def palm(p, h, k=0):
    K.zone = STO[k]['z']; K.dy = STO[k]['y'] - GYF; x, z = p; K.lathe(IN, x, z, [(.62, .14), (.75, .72), (.7, .74), (.66, .66), (.0001, .66)], 20, lin('#d8d2c6')); solid([(x + .75 * math.cos(t), z + .75 * math.sin(t)) for t in [i * math.pi / 4 for i in range(8)]], 1.0)
    for i in range(12): K.lathe(IN, x, z, [(.13 - .003 * i, .66 + (h - .66) * i / 12), (.15 - .003 * i, .66 + (h - .66) * (i + .8) / 12), (.13 - .003 * i, .66 + (h - .66) * (i + 1) / 12)], 9, g(lin('#8a6f50'), rnd.uniform(.8, 1.1)))
    for f in range(17):
        a = f * 2.4; el = .95 - f * .085; L = rnd.uniform(1.5, 2.0); P = []
        for i in range(15): t = i / 14; P.append((x + math.cos(a) * L * t * math.cos(el * .6), h + math.sin(el) * L * t - 1.15 * t * t, z + math.sin(a) * L * t * math.cos(el * .6)))
        for i in range(14):
            u, v = P[i], P[i + 1]; wd_ = .46 * math.sin(math.pi * (.14 + .82 * i / 14)); sd = (-math.sin(a), 0, math.cos(a)); cg = g(lin('#5d7f45'), rnd.uniform(.75, 1.25))
            for s_ in (-1, 1):
                for j in (0, .5): b0 = tuple(u[q] + (v[q] - u[q]) * j for q in range(3)); K.face(IN, [b0, tuple(b0[q] + (v[q] - u[q]) * .36 for q in range(3)), (b0[0] + sd[0] * s_ * wd_ + (v[0] - u[0]) * 2.4, b0[1] - wd_ * .5, b0[2] + sd[2] * s_ * wd_ + (v[2] - u[2]) * 2.4)], (0, 1, 0), col=[g(cg, .75), cg, g(cg, 1.2)])
for q, h_ in (((1000, 246), 6.6), ((850, 205), 5.6)): palm(pp(*q), h_)
palm(pp(1078, 262), 2.6, 1) if False else None; K.dy = 0
def bench(p, d, k=0):
    n = (d[1], -d[0]); K.zone = STO[k]['z']; K.dy = STO[k]['y'] - GYF
    for i in range(5): K.box('ctr_wood', P3(along(p, n, -.2 + i * .1), .58), d, (1.9, .04, .088), (1, .95, .88))
    for s_ in (-.7, .7): K.box('ctr_metal', P3(along(p, d, s_), .35), n, (.44, .42, .06), DARK2)
    solid([along(p, d, s_ * .95, n, t * .25) for s_, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .9); K.dy = 0; keepoff[k].append(Point(p).buffer(1.2))
for q, a, k in (((1030, 290), v2(pp(990, 285), pp(1005, 335)), 0), ((868, 232), dl, 0), ((985, 425), v2(pp(1000, 380), pp(975, 430)), 1), ((905, 178), dl, 1)): bench(pp(*q), a, k)
cafe(pp(925, 218), 4.3)
for q in ((1000, 246), (850, 205)): keepoff[0].append(Point(pp(*q)).buffer(1.1))
for q, k in (((845, 262), 1), ((1115, 330), 1), ((760, 195), 1), ((826, 180), 2), ((1112, 322), 2), ((878, 291), 2), ((1010, 224), 2), ((1108, 300), 3), ((826, 181), 3)):
    x, z = pp(*q); OUT['win'].append(['fPlant', round(x, 2), STO[k]['y'], round(z, 2), 1.0]); keepoff[k].append(Point(x, z).buffer(.6))

# ---- where people walk: points 2.4 m apart on each floor, joined to their neighbours; the ways up; places to look at a window
WN, WE, SP_ = [], [], []; idx = {}; keepoff[1] += [b.buffer(.75) for b in boxes] + [Point(g_['x'], g_['z']).buffer(4.8) for g_ in OUT['gates']]; [keepoff[k].append(Point(lx, lz).buffer(1.75)) for k in keepoff]; OUT['hullB'] = rnd2(B.buffer(.4).simplify(.1).exterior.coords[:-1])
for k, s in enumerate(STO):
    fl = (s['o'].difference(s['v']) if s['v'] is not None else s['o']).intersection(GBp.buffer(-.3) if k == 1 else B).buffer(-.75).difference(unary_union(keepoff[k])); x0, z0, x1, z1 = fl.bounds; nx, nz = int((x1 - x0) / 2.4) + 1, int((z1 - z0) / 2.4) + 1
    for i in range(nx):
        for j in range(nz):
            p = (x0 + i * 2.4, z0 + j * 2.4)
            if fl.contains(Point(p)): idx[(k, i, j)] = len(WN); WN.append([round(p[0], 2), s['y'], round(p[1], 2)])
    for (kk, i, j), a in list(idx.items()):
        if kk != k: continue
        for u, v in ((1, 0), (0, 1), (1, 1), (1, -1)):
            b = idx.get((k, i + u, j + v))
            if b is not None and fl.buffer(.1).contains(LineString([(WN[a][0], WN[a][2]), (WN[b][0], WN[b][2])])): WE.append([a, b])
def link(p, y): return min((i for i in range(len(WN)) if abs(WN[i][1] - y) < .5 and i < nbase), key=lambda i: math.dist((WN[i][0], WN[i][2]), p))
nbase = len(WN)
for a, b, k in ((pp(1096, 284), pp(1080, 342), 1), (pp(1057, 342), pp(1078, 276), 2), (pp(1042, 318), pp(1012, 378), 0)):
    d = v2(a, b); m = (d[1], -d[0]); L = math.dist(a, b)
    for o, way in ((-.72, 1), (.72, -1)):
        P = [along(a, d, t, m, o) for t in (-1.2, 1.5, L - 1.5, L + 1.2)]; ys = [STO[k]['y']] * 2 + [STO[k + 1]['y']] * 2; i0 = len(WN); WN += [[round(p[0], 2), y_, round(p[1], 2)] for p, y_ in zip(P, ys)]; WE += [[i0 + i, i0 + i + 1] for i in range(3)] + [[link(P[0], ys[0]), i0], [i0 + 3, link(P[3], ys[3])]]
OUT['walkB'] = dict(nodes=WN, edges=WE)

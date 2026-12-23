# what hangs on the walls and stands on the sidewalk round the Center (run by make_outside.py, in its names): drain
# pipes, air conditioners, cameras, cables, posters, the green bicycle lane, café tables, bus shelters, benches, planters, bins
OUT['seats'] = []; OUT['nopark'] = []; OUT['bike'] = []
DZN = lambda l: {'A': 'AS_det' if l in ('A_ds', 'A_c', 'A_kg') else 'AN_det', 'B': 'BE_det' if l in ('B_kg', 'B_c', 'B_pl') else 'BW_det'}[l[0]]
rnd = random.Random(21); ACW = lin('#d5d3cc'); RUST = lin('#7a5a44')
def at_(p, e, u, y, o): return (p[0] + e[1] * u + e[0] * o, y, p[1] - e[0] * u + e[1] * o)
def ac(p, e, y, small=False):
    """an outdoor unit on two brackets, its fan, its pipe going back in"""
    w, h, t = (.72, .52, .26) if small else (.86, .66, .32); d = (e[1], -e[0]); c = at_(p, e, 0, y, .1 + t / 2 + .06); tone = g(ACW, rnd.uniform(.72, 1.04))
    K.box('ctr_paint', c, d, (w, h, t), tone); f = lambda k, r, o: at_(p, e, -.1 + math.cos(k) * r, y + math.sin(k) * r, .16 + t + o)
    n = 14; K.face('ctr_paint', [f(2 * math.pi * k / n, h * .39, .004) for k in range(n)], (e[0], 0, e[1]), col=lin('#2b2d2e'))
    for r in (.14, .27, .39): 
        for k in range(n): K.face('ctr_paint', [f(2 * math.pi * k / n, h * r, .01), f(2 * math.pi * (k + 1) / n, h * r, .01), f(2 * math.pi * (k + 1) / n, h * r + .012, .01), f(2 * math.pi * k / n, h * r + .012, .01)], (e[0], 0, e[1]), col=tone)
    for u in (-w * .34, w * .34): K.box('ctr_metal', at_(p, e, u, y - h / 2 - .03, .26), e, (.5, .04, .04), g(GREY, .8)); K.box('ctr_metal', at_(p, e, u, y - h / 2 - .17, .03), d, (.04, .3, .03), g(GREY, .8))
    K.tube('ctr_paint', at_(p, e, w / 2 - .02, y - .1, .3), at_(p, e, w / 2 + .12, y - .2, .03), .025, g(WHITE, .75), 5); K.tube('ctr_paint', at_(p, e, w / 2 + .12, y - .2, .03), at_(p, e, w / 2 + .12, y - rnd.uniform(.6, 1.6), .03), .02, g(WHITE, .7), 5)
def pipe(p, e, y0, y1, r=.055, col=None):
    col = col or g(WHITE, .72); o = .06 + r; K.tube('ctr_paint', at_(p, e, 0, y0, o), at_(p, e, 0, y1, o), r, col, 7); y = y0 + .5
    while y < y1: K.tube('ctr_metal', at_(p, e, 0, y - .025, o), at_(p, e, 0, y + .025, o), r + .012, GREY, 7); K.box('ctr_metal', at_(p, e, 0, y, .03), e, (.08, .03, .03), GREY); y += 2.1
    K.box('ctr_paint', at_(p, e, 0, y1 + .1, o), (e[1], -e[0]), (.26, .2, .2), col); 
def cam(c, e, a=.5):
    """a camera on an arm: c its foot on the wall"""
    K.box('ctr_paint', (c[0] + e[0] * .02, c[1], c[2] + e[1] * .02), (e[1], -e[0]), (.12, .12, .04), WHITE); q = (c[0] + e[0] * .3, c[1] + .02, c[2] + e[1] * .3); K.tube('ctr_paint', c, q, .018, WHITE, 5)
    d = (e[0] * math.cos(a) - e[1] * math.sin(a), e[1] * math.cos(a) + e[0] * math.sin(a)); K.box('ctr_paint', (q[0], q[1] - .05, q[2]), d, (.27, .09, .1), WHITE, pitch=-.3); K.box('ctr_metal', (q[0] + d[0] * .137, q[1] - .09, q[2] + d[1] * .137), d, (.02, .07, .07), DARK, pitch=-.3)
for l, r in [x for ring in rings_of(U) for x in runs(ring, label)]:
    if l in ('BR1', 'BR2'): continue
    K.zone = DZN(l); s = 3.1; k = 0
    while s < r.L - 1.5 and l not in ('A_c', 'B_c'):
        p, e = r.at(s)
        if any(math.dist(p, (g_['x'], g_['z'])) < g_['L'] / 2 + 1.1 for g_ in OUT['gates']): s += 1.0; continue      # (not across an entrance)
        if l in PLAIN:                                          # the back walls: units, big ducts, the lot
            if k % 2: pipe(p, e, .3, 13)
            else: [ac(p, e, y) for y in (rnd.sample((3.0, 4.6, 7.9, 9.4, 11), 2))]
            if k % 5 == 2: K.box('ctr_metal', at_(p, e, 1.2, 8.8, .3), e, (.5, 8, .6), lin('#a7acae'))
        elif k % 4 == 1: pipe(p, e, BASE + .1, top(p) - .5)
        elif k % 4 == 3: ac(p, e, 8.05 + rnd.uniform(-.1, .1), rnd.random() < .5)
        s += 3.4 if l in PLAIN else 5.3; k += 1
    if l not in PLAIN and l not in ('A_c', 'B_c'):               # cables clipped along under the windows, sagging a little
        for y0 in (5.32, 5.24):
            q = [r.at(r.L * k / max(2, int(r.L / 1.5))) for k in range(max(2, int(r.L / 1.5)) + 1)]
            for i, ((a, ea), (b, eb)) in enumerate(zip(q, q[1:])): K.tube('ctr_metal', at_(a, ea, 0, y0 - .03 * (i % 2), .035), at_(b, eb, 0, y0 - .03 * ((i + 1) % 2), .035), .011, DARK, 3)
        for t in (.12, .55, .9): p, e = r.at(r.L * t); cam(at_(p, e, 0, 4.75 if l != 'B_pl' else 5.9, .02), e, rnd.choice((-.7, .7)))
# posters and stickers on the pillars by the street, as in the pictures
K.zone = 'AN_det'
s = 2
while s < cA.length - 6:
    p, d = by(cA, s, .55 * (1 if A.contains(Point(by(cA, 10, 1)[0])) else -1)); n = (d[1], -d[0]); n = n if not A.contains(Point(p[0] + n[0] * 1.2, p[1] + n[1] * 1.2)) else (-n[0], -n[1])
    for k in range(rnd.randint(2, 5)): h_ = rnd.uniform(.12, .34); K.box('ctr_paint', (p[0] + n[0] * .306 + d[0] * rnd.uniform(-.28, .28), rnd.uniform(1.0, 2.3), p[1] + n[1] * .306 + d[1] * rnd.uniform(-.28, .28)), d, (h_ * .72, h_, .006), rnd.choice((WHITE, lin('#d9c23c'), lin('#b9342c'), lin('#2f5f9a'), lin('#efe7d3'), DARK2)))
    s += 7.6

# ---- the sidewalk's own things
def frame_(chain, s):
    p, d = by(chain, s, 0); n = (d[1], -d[0]); bd = A if A.exterior.distance(Point(p)) < .1 else B; n = (-n[0], -n[1]) if bd.contains(Point(p[0] + n[0], p[1] + n[1])) else n; return p, d, n
def slab_solid(c, d, a, b, h): n = (d[1], -d[0]); solid([along(c, d, i * a / 2, n, j * b / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], h)
def shelter(p, d, n, o, L=4.0):
    """a bus shelter: a dark frame, glass back and one side, a flat roof, the bench, a lit poster panel; its open side to the road"""
    q = lambda u, y, v: (p[0] + d[0] * u + n[0] * (o + v), y, p[1] + d[1] * u + n[1] * (o + v)); D = 1.25
    for u in (-L / 2, -L / 6, L / 6, L / 2): K.box('ctr_metal', q(u, 1.3, 0), d, (.07, 2.3, .07), DARK2)
    for u in (-L / 2, L / 2): K.box('ctr_metal', q(u, 2.42, D / 2), n, (D, .07, .07), DARK2)
    K.box('ctr_metal', q(0, 2.5, D / 2 + .08), d, (L + .3, .1, D + .35), DARK2); K.box('ctr_lamp', q(0, 2.44, D / 2), d, (L * .8, .03, .1), (1, .96, .88))
    K.face('ctr_glass', [q(-L / 2, .4, 0), q(L / 2, .4, 0), q(L / 2, 2.3, 0), q(-L / 2, 2.3, 0)], (n[0], 0, n[1])); K.box('ctr_metal', q(0, .4, 0), d, (L, .05, .05), DARK2)
    K.box('ctr_paint', q(-.4, .6, .4), d, (2.3, .06, .36), WOOD); [K.box('ctr_metal', q(u, .37, .4), d, (.06, .44, .3), DARK2) for u in (-1.3, .5)]
    K.box('ctr_metal', q(L / 2, 1.35, D / 2), n, (1.15, 1.9, .16), DARK2); 
    for sg in (-1, 1): SG.put(K, 'new' if sg > 0 else 'sale', q(L / 2 + sg * .085, 1.4, D / 2), (d[0] * sg, d[1] * sg), 1.0, mat='ctr_signlit')
    K.tube('ctr_metal', q(-L / 2 - .7, .15, D - .1), q(-L / 2 - .7, 2.9, D - .1), .035, STEEL, 8); K.box('ctr_paint', q(-L / 2 - .7, 2.6, D - .1), n, (.42, .56, .03), lin('#e8b51d'))
    solid([along((p[0] + n[0] * o, p[1] + n[1] * o), d, u, n, v) for u, v in ((-L / 2, -.06), (L / 2, -.06), (L / 2, .06), (-L / 2, .06))], 2.4); solid([along((p[0] + n[0] * o, p[1] + n[1] * o), d, u, n, v) for u, v in ((L / 2 - .1, 0), (L / 2 + .1, 0), (L / 2 + .1, 1.2), (L / 2 - .1, 1.2))], 2.4)
def table(p, d, n, o):
    q = lambda u, y, v: (p[0] + d[0] * u + n[0] * (o + v), y, p[1] + d[1] * u + n[1] * (o + v)); c = q(0, 0, 0)
    K.lathe('ctr_metal', c[0], c[2], [(.2, .16), (.2, .18), (.03, .2), (.03, .86)], 10, DARK2); K.lathe('ctr_paint', c[0], c[2], [(.33, .86), (.33, .89), (.001, .89)], 16, lin('#d9d2c4'))
    for u, v, h in ((.1, .05, .1), (-.12, -.04, .08)): K.lathe('ctr_paint', q(u, 0, v)[0], q(u, 0, v)[2], [(.025, .89), (.035, .89 + h), (.001, .89 + h * .9)], 8, WHITE)
    for sg in (-1, 1):
        u = sg * .62; K.box('ctr_cloth', q(u, .62, 0), d, (.42, .035, .42), lin('#6e4a2c')); K.box('ctr_cloth', q(u + sg * .2, .88, 0), n, (.42, .3, .03), lin('#6e4a2c'))
        for a in (-.18, .18):
            for b in (-.18, .18): K.box('ctr_metal', q(u + a, .38, b), d, (.028, .47, .028), DARK2, skip='y+ y-')
            K.box('ctr_metal', q(u + sg * .2, .78, a), d, (.028, .5, .028), DARK2)
        s_ = q(u, 0, 0); OUT['seats'].append([round(s_[0], 2), round(s_[2], 2), round(math.atan2(-d[0] * sg, -d[1] * sg), 2)])
    slab_solid((c[0], c[2]), d, .5, .5, .9)
def bin_(p, d, n, o):
    c = along(p, d, 0, n, o); K.lathe('ctr_metal', c[0], c[1], [(.24, .15), (.27, .2), (.27, .92), (.3, .94), (.3, 1.02), (.2, 1.04), (.18, .98)], 16, lin('#2f3a33')); slab_solid(c, d, .5, .5, 1.0)
    for k in range(12): t = k * math.pi / 6; K.box('ctr_metal', (c[0] + math.cos(t) * .28, .56, c[1] + math.sin(t) * .28), (-math.sin(t), math.cos(t)), (.05, .7, .015), lin('#3d4a42'), skip='y+ y-')
diz = substring(A.exterior, sA[13], sA[24]); S0 = sA[13]; f_ = lambda s: frame_(diz, s - S0)
K.zone = 'AN_det'; p, d, n = cp('A', 62, 1.42); shelter(p, d, n, 0)
K.zone = 'BE_det'; p, d, n = cp('BK', 40, 1.42); shelter(p, d, n, 0, 3.6)
K.zone = 'AN_det'
for k in range(5): table(*f_(sA[17] + 3.0 + k * 2.3), -.08)
PLT = [f_(s) for s in (sA[17] + 1.2, sA[17] + 14.2)]
for s in (sA[17] + 15.6, sA[21] + 2, sA[13] + 33): bin_(*f_(s), 1.2)
K.zone = 'AS_det'; bin_(*f_(sA[23] + 12), 1.6)
# the green bicycle lane along the curb of building A, a dashed white line, the sign painted on it
# on the sidewalk of both sides, between what stands by the curb and where people walk: its near edge, by the way along the street
GRN = lin('#4c7a55'); K.zone = 'BIKE'; LW_ = 1.7; YL = GY + .012
LANES = {'A': [(20.6, .72), (166.2, .72)], 'B': [(12.6, 1.25), (156.2, 1.25)]}
def lo_(n, s): L = LANES[n]; k = next(k for k in range(len(L) - 1) if s <= L[k + 1][0] + 1e-6); (a, x), (b, y) = L[k], L[k + 1]; t = min(1, max(0, (s - a) / (b - a))); return x + (y - x) * t * t * (3 - 2 * t)
def lq(n, s, w): return cp(n, s, lo_(n, s) + w)[0]
for n in LANES:
    a, b = LANES[n][0][0], LANES[n][-1][0]; m = int((b - a) / 1.5)
    for w0, w1, c, y in ((0, LW_, GRN, 0), (0, .09, WHITE, .004), (LW_ - .09, LW_, WHITE, .004)):
        for k in range(m):
            s0, s1 = a + (b - a) * k / m, a + (b - a) * (k + 1) / m; K.face('ctr_lane', [P3(lq(n, s0, w0), YL + y), P3(lq(n, s0, w1), YL + y), P3(lq(n, s1, w1), YL + y), P3(lq(n, s1, w0), YL + y)], (0, 1, 0), col=g(c, rnd.uniform(.9, 1.08)) if w1 == LW_ and w0 == 0 else c)
    for k in range(int((b - a - 8) / 15)):       # (a bicycle in white: two wheels, the frame; an arrow after it)
        s = a + 6 + k * 15; c0_, e, _ = cp(n, s, lo_(n, s) + LW_ / 2); d = (-e[1], e[0]); q = lambda u, v: (c0_[0] + e[0] * u + d[0] * v, YL + .006, c0_[1] + e[1] * u + d[1] * v)
        for c0 in (-.42, .42):
            for i in range(14): t0, t1 = 2 * math.pi * i / 14, 2 * math.pi * (i + 1) / 14; K.face('ctr_lane', [q(c0 + math.cos(t0) * .3, math.sin(t0) * .3), q(c0 + math.cos(t1) * .3, math.sin(t1) * .3), q(c0 + math.cos(t1) * .24, math.sin(t1) * .24), q(c0 + math.cos(t0) * .24, math.sin(t0) * .24)], (0, 1, 0), col=WHITE)
        for (x0, z0), (x1, z1) in (((-.42, 0), (-.05, .05)), ((-.42, 0), (-.2, .5)), ((-.2, .5), (.25, .5)), ((-.05, .05), (.25, .5)), ((-.05, .05), (-.23, .6)), ((.42, 0), (.22, .68)), ((.22, .68), (.38, .7)), ((1.4, 0), (2.5, 0)), ((2.5, 0), (2.15, .25)), ((2.5, 0), (2.15, -.25))):
            l_ = math.hypot(x1 - x0, z1 - z0); px, py = -(z1 - z0) / l_ * .035, (x1 - x0) / l_ * .035; K.face('ctr_lane', [q(x0 + px, z0 + py), q(x1 + px, z1 + py), q(x1 - px, z1 - py), q(x0 - px, z0 - py)], (0, 1, 0), col=WHITE)
# what stands on the sidewalk: [kind, x, z, turn]; the plants, and by building B, between the curb and the cycle lane, bicycles,
# motorbikes and scooters in rows of three along the street (between the rows the game has its lamps and trees, 11 m apart: GAP0)
OUT['things'] = [['Planter', round(p[0] + n[0] * .35, 2), round(p[1] + n[1] * .35, 2), round(math.atan2(n[0], n[1]), 2)] for p, d, n in PLT]
GAP0 = 4.5
for i in range(14):
    s = GAP0 + 11 * i + 2.0
    while s < GAP0 + 11 * i + 9.4:
        t = rnd.choice(('Bike', 'Moto', 'Moto', 'Bike', 'Scooter')); l_ = {'Moto': 2.35, 'Bike': 2.1, 'Scooter': 1.5}[t]; c, d, n = cp('B', s + l_ / 2, .74)
        if 14 < s < 150 and not any(math.dist(c, (G['x'], G['z'])) < 9 for G in OUT['gates']): OUT['things'].append([t, round(c[0], 2), round(c[1], 2), round(math.atan2(d[0], d[1]) - math.pi / 2 + rnd.uniform(-.05, .05), 2)])
        s += l_ + rnd.choice((.1, .3, .9))
# spots for the guards, inside the rail of the gates that have one
OUT['guards'] = []
for G in OUT['gates']:
    if G['n'] in (3, 4, 5, 7): e = G['e']; d = (e[1], -e[0]); u = -G['w'] * 1.5; OUT['guards'].append([round(G['x'] + d[0] * u + e[0] * 1.0, 2), round(G['z'] + d[1] * u + e[1] * 1.0, 2), round(math.atan2(e[0], e[1]), 2)])

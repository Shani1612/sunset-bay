# building A's hall, the four floors of the Center's plans (-1, 1, 2, 3) round one long void, as in the user's photos 1, 2, 4 and 6 (run by make_outside.py after
# inside_b.py, with its functions). The shopfronts and the shops on both sides are dizengoff.glb's; strip_dz_in.py took the
# old floors, stairs and galleries from between them. s runs along the hall (0-84 m, north to south), t across it
HL = {k: [tuple(p) for p in v] for k, v in DZ['hall'].items()}; HW, VW, SL = 11.0, 6.5, 84.0
def pa(s, t):
    s = min(max(s, 0), SL - .001) / 3; i = int(s); f = s - i; (ka, ta), (kb, tb) = ((('h0', -HW), ('v0', -VW)) if t < -VW else (('v0', -VW), ('v1', VW)) if t < VW else (('v1', VW), ('h1', HW)))
    q = lambda k: tuple(HL[k][i][j] + (HL[k][i + 1][j] - HL[k][i][j]) * f for j in (0, 1)); a, b = q(ka), q(kb); m = (t - ta) / (tb - ta); return (a[0] + (b[0] - a[0]) * m, a[1] + (b[1] - a[1]) * m)
def qa(s0, s1, t0, t1):
    n = max(1, math.ceil((s1 - s0) / 1.5)); S = [s0 + (s1 - s0) * i / n for i in range(n + 1)]; return Polygon([pa(s, t0) for s in S] + [pa(s, t1) for s in S[::-1]]).buffer(0)
VO = qa(7, 77, -VW, VW); E1, E2, E3 = VW, VW - 3.6, VW - 1.8
BALC = Point(pa(66, -VW)).buffer(2.3)          # (a round balcony on every floor)
hole = lambda *Q: soft(VO.difference(unary_union([qa(*q) for q in Q] + [BALC]).buffer(.02)), .7)
CO = []          # (from the hall to the two bridges, on the floors they are on: the line, its half width)
for R_, s_ in ((R1, 7.6), (R2, 75.6)):
    c_ = sorted((q for q in zip(list(R_.simplify(.3).exterior.coords), list(R_.simplify(.3).exterior.coords)[1:]) if math.dist(*q) > 9), key=lambda q: Point((q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2).distance(Point(pa(s_, 0))))[0]
    m_ = ((c_[0][0] + c_[1][0]) / 2, (c_[0][1] + c_[1][1]) / 2); e_ = R_.centroid; CO.append((m_, pa(s_, -HW), v2(m_, (e_.x, e_.y)), math.dist(*c_)))
COP = unary_union([LineString([pa(s_, -HW + .4), h_, m_, along(m_, d_, .3)]).buffer(4, cap_style='flat', join_style='mitre') for (m_, h_, d_, w_), s_ in zip(CO, (7.6, 75.6))]); TKA = {}
DZ3 = json.load(open(os.path.join(CITY, 'tlv', 'dz_shops3.json.txt'))); OUT['ashop'] = 1; HA = qa(0, SL, -HW, HW); STO_B = STO
STO = [dict(z='HA0', o=qa(4, 80, -VW - .3, VW + .3), v=None, up=hole((35, 45, -9, 9)), y=GYF - 5, c=4.2, yb=2.75),
       dict(z='HA1', o=HA, v=hole((35, 45, -9, 9)), up=hole((56, 61, -9, 9), (18.6, 22.5, E2 - .2, 9)), y=.12, c=4.4, cols=2, port=qa(0, SL, 3, 9), nocol=qa(0, SL, 3, 11)),
       dict(z='HA2', o=HA, v=hole((56, 61, -9, 9), (18.6, 22.5, E2 - .2, 9)), up=hole((22, 27, -9, 9), (39.6, 43.5, -9, -E2 + .2)), y=5.12, c=4.4, cols=1, par=1),
       dict(z='HA3', o=HA, v=hole((22, 27, -9, 9), (39.6, 43.5, -9, -E2 + .2)), up=qa(0, SL, -VW, VW), y=10.12, c=4.4, cols=1, par=1, vine=1)]
AXIS = [pa(42, 0), v2(pa(20, 0), pa(64, 0))]; rail_gaps = {k: [] for k in range(1, 4)}; keepoff = {k: [] for k in range(4)}; WHT = lin('#efede8')
ax = lambda s, sg=1: v2(pa(s - sg * .5, 0), pa(s + sg * .5, 0))
YU = STO[0]['y'] + .9; YL = STO[0]['y']; ST0, ST1 = 30.0, 32.1; SOLID_ST = True          # (the lowest floor is on two levels: six black steps between them)
# ---- the ways up: turning stairs at both ends, escalators from the crossings
for k in range(3): K.zone = 'HA%d' % (k + 1); stairs(pa(7, 2.9), ax(7), k); STO[0]['y'] = YU; stairs(pa(77, -2.9), ax(77, -1), k); STO[0]['y'] = YL
ESC = [(pa(57.5, -1.6), pa(45, -1.6), 0), (pa(35, E3 - .1), pa(22.5, E3 - .1), 1), (pa(56, -E3 + .1), pa(43.5, -E3 + .1), 2)]
for a, b, k in ESC: K.zone = 'HA%d' % (k + 1); STO[0]['y'] = YU; escalator(a, b, k); STO[0]['y'] = YL
SOLID_ST = False
# ---- the floor below: arcs of red and black stone across the hall, a round café, a kiosk, the sunflower, a tree in blossom
def bands(poly, y):
    poly = poly.buffer(0)
    c = Point(along(pa(0, 0), ax(2), -26)); w_ = 1.7
    for i in range(16, 72):
        q = c.buffer((i + 1) * w_, quad_segs=64).difference(c.buffer(i * w_, quad_segs=64)).intersection(poly)
        if not q.is_empty: flat('ctr_gran', q, y, True, lin('#853c30') if i % 2 else lin('#434146'), 1 / 1.6)
def sunflower(p, h=3.1):
    K.zone = 'HA0'; K.dy = STO[0]['y'] - GYF; x, z = p; K.lathe(IN, x, z, [(1.55, .14), (1.55, .3), (1.45, .34), (.0001, .34)], 32, lin('#3f8a4d')); K.tube(IN, (x, .3, z), (x, h, z), .09, lin('#4d7a33'), 10); solid([(x + 1.5 * math.cos(t * math.pi / 5), z + 1.5 * math.sin(t * math.pi / 5)) for t in range(10)], 1.2); keepoff[0].append(Point(p).buffer(1.9))
    d = ax(60, -1); u = unit((-d[0] * .75, .66, -d[1] * .75)); X = unit((d[1], 0, -d[0])); Y = unit((u[1] * X[2] - u[2] * X[1], u[2] * X[0] - u[0] * X[2], u[0] * X[1] - u[1] * X[0])); C_ = (x, h, z)
    at = lambda r, a, o: tuple(C_[i] + X[i] * r * math.cos(a) + Y[i] * r * math.sin(a) + u[i] * o for i in range(3))
    for ring_, (n_, r1, o, cg) in enumerate(((18, 1.45, .02, '#f2b21c'), (18, 1.25, .1, '#ffcb2e'))):
        for i in range(n_):
            a = (i + ring_ * .5) * 2 * math.pi / n_; w = .15; cc = g(lin(cg), rnd.uniform(.88, 1.1)); P = [at(.45, a - w, o), at(r1 * .72, a - w, o + .1), at(r1, a, o - .04), at(r1 * .72, a + w, o + .1), at(.45, a + w, o)]
            for s_ in (1, -1): K.face(IN, P, tuple(v * s_ for v in u), col=[g(cc, .7), cc, cc, cc, g(cc, .7)])
    P = [(.56, .06), (.52, .2), (.34, .27), (.0001, .29)]
    for (r0, o0), (r1, o1) in zip(P, P[1:]):
        for i in range(20): a, b = i * math.pi / 10, (i + 1) * math.pi / 10; K.face(IN, [at(r0, a, o0), at(r0, b, o0), at(r1, b, o1), at(r1, a, o1)], u, col=lin('#6a3a1c') if r0 > .5 else lin('#8a5226') if r0 > .4 else lin('#4a2812'))
    for s_ in (-1, 1): q = (x + X[0] * s_ * .1, h * .45, z + X[2] * s_ * .1); K.face(IN, [q, (q[0] + X[0] * s_ * .4, h * .45 + .35, q[2] + X[2] * s_ * .4 + .15), (q[0] + X[0] * s_ * .85, h * .45 + .3, q[2] + X[2] * s_ * .85), (q[0] + X[0] * s_ * .4, h * .45 + .1, q[2] + X[2] * s_ * .4 - .15)], (0, 1, 0), col=lin('#4f8a38'))
    K.dy = 0
def blossom(p, h=3.4):
    K.zone = 'HA0'; K.dy = STO[0]['y'] - GYF; x, z = p; K.lathe(IN, x, z, [(.5, .14), (.62, .7), (.56, .72), (.52, .62), (.0001, .62)], 18, lin('#33302e')); solid([(x + .62 * math.cos(t * math.pi / 4), z + .62 * math.sin(t * math.pi / 4)) for t in range(8)], 1.0); keepoff[0].append(Point(p).buffer(1.1)); br_ = lin('#5a4232'); tips = []
    K.tube(IN, (x, .6, z), (x + .06, 1.7, z + .04), .07, br_, 8, r2=.055)
    for i in range(9):
        a = i * 2.4; r = rnd.uniform(.6, 1.15); m = (x + math.cos(a) * r * .5, rnd.uniform(2.1, 2.6), z + math.sin(a) * r * .5); e = (x + math.cos(a) * r, rnd.uniform(2.6, h), z + math.sin(a) * r); K.tube(IN, (x + .06, 1.65, z + .04), m, .04, br_, 6, r2=.025); K.tube(IN, m, e, .025, br_, 5, r2=.01); tips += [m, e, tuple((m[j] + e[j]) / 2 for j in range(3))]
    for t in tips:
        for _ in range(26):
            c = tuple(t[j] + rnd.gauss(0, .2) for j in range(3)); a = rnd.uniform(0, 6.28); sz = rnd.uniform(.05, .1); u_ = (math.cos(a) * sz, rnd.uniform(-.5, .5) * sz, math.sin(a) * sz); v_ = (-math.sin(a) * sz, sz * .6, math.cos(a) * sz); K.face(IN, [tuple(c[j] - u_[j] for j in range(3)), tuple(c[j] - v_[j] for j in range(3)), tuple(c[j] + u_[j] for j in range(3)), tuple(c[j] + v_[j] for j in range(3))], (0, 1, 0), col=g(lin('#f3c3cf'), rnd.uniform(.8, 1.1)))
    K.dy = 0
def kiosk(p, d):
    K.zone = 'HA0'; K.dy = STO[0]['y'] - GYF; n = (d[1], -d[0]); K.box('ctr_wood', P3(p, .66), d, (3.6, 1.04, 1.9), (.9, .84, .78)); K.box(IN, P3(p, 1.2), d, (3.75, .06, 2.05), lin('#26282a')); K.box('ctr_glass', P3(p, 1.45), d, (3.4, .44, 1.7), skip='y-'); K.box(IN, P3(p, 2.85), d, (3.8, .14, 2.1), WHT); K.box('ctr_lamp', P3(p, 2.775), d, (3.4, .01, 1.7), (1, .92, .76))
    for a in (-1.8, 1.8):
        for b in (-.95, .95): q = along(p, d, a, n, b); K.tube('ctr_metal', P3(q, .14), P3(q, 2.8), .035, INOX, 6)
    for i in range(14): q = along(p, d, -1.5 + i * .23, n, rnd.uniform(-.5, .5)); K.box(IN, P3(q, 1.3), d, (.17, .14, .22), g(lin(rnd.choice(('#d9a35b', '#b6573a', '#e8d6b0', '#7a9a4a', '#c94f6a'))), rnd.uniform(.8, 1.1)))
    solid([along(p, d, a, n, b) for a, b in ((-1.9, -1.05), (1.9, -1.05), (1.9, 1.05), (-1.9, 1.05))], 3); K.dy = 0; keepoff[0].append(Point(p).buffer(2.5))
blossom(pa(21, -1.2)); bench(pa(16.5, -4.4), ax(16), 0); bench(pa(25.5, 4.6), ax(25), 0); STO[0]['y'] = YU; sunflower(pa(66, 2.6)); cafe(pa(39, .6), 3.6); kiosk(pa(51, 3.2), ax(51)); bench(pa(62, -4.4), ax(62), 0); STO[0]['y'] = YL
# ---- the floors, their ceilings, the walls of the lowest one, the edges
galA = rnd2(HA.simplify(.05).exterior.coords[:-1]); OUT['hullA'] = galA; ROOMA = A.buffer(-.75)
for k, s in enumerate(STO):
    O, V, UP = s['o'], s['v'], s['up']; K.zone = s['z']; K.dy = 0; y = s['y']; dy = y - GYF; walk = O.difference(V) if V is not None else O
    if k: flat(TILE, walk, y, True, CREAM)
    cl_ = O.difference(UP); flat('ctr_ceil', cl_, dy + s['c'], False, lin('#fbecd2'), 1 / 2.4)
    if k: level(walk, y)
    if k == 0:
        room = ROOMA.difference(O.buffer(.02)); taken = []; T_ = VW + .3
        for y, c_, yb_, sa_, sb_ in ((YL, s['c'], 2.75, 4, ST0), (YU, s['c'] - .9, 2.45, ST1, 80)):
            F0 = qa(sa_, sb_, -T_, T_); bands(F0, y); level(F0, y); K.dy = y - GYF; cutl = unary_union([LineString([pa(q_, -T_), pa(q_, T_)]).buffer(.1) for q_ in (ST0, ST1)]); ends = unary_union([Point(pa(s_, 0)).buffer(5.5) for s_ in (4, 80)])
            for ln in lm(LineString(orient(F0, 1).exterior.coords).difference(cutl)):
                for pc, sh in [(q, 1) for q in lm(ln.difference(ends))] + [(q, 0) for q in lm(ln.intersection(ends))]:
                    r = Run(list(pc.coords)); n = max(1, round(r.L / 5.8))
                    for x in [r.sub(r.L * i / n, r.L * (i + 1) / n) for i in range(n)]:
                        if x.L < .05: continue
                        bk = Polygon(x.P + x.off(-3.4)[::-1]).buffer(0)
                        if sh and x.L > 2.6 and fitdeep(x, room, taken)[0] and x.L > 3.3: D, bk = fitdeep(x, room, taken); taken.append(bk); mallshop(x, D, min(3.4, c_ - .12), c_)
                        elif sh and x.L > 2.6 and not bk.buffer(-.12).intersects(unary_union(taken) if taken else Point(0, 0)): taken.append(bk); FR.update(yb=yb_, room=room, arch=True); FR['in'] = IN; front(x, 3.4, True, c_); FR.clear(); arch(x, c_, min(2.62, yb_ - .08))
                        else: clad(x, c_); solid_line(x.off(-.12), .25, c_)
            K.dy = 0
        # (the black steps between the two levels, a rail down their middle, plain walls beside them)
        N_ = 6; ds = (ST1 - ST0) / N_; BL = lin('#232326'); d_ = ax(31); m_ = (d_[1], -d_[0]); ramp(pa(ST0, 0), YL, pa(ST1, 0), YU, 2 * T_)
        for i in range(N_):
            a, b = pa(ST0 + i * ds, -T_), pa(ST0 + i * ds, T_); a2, b2 = pa(ST0 + (i + 1) * ds, -T_), pa(ST0 + (i + 1) * ds, T_); y0_, y1_ = YL + .15 * i, YL + .15 * (i + 1)
            K.face('ctr_gran', [P3(a, y0_), P3(b, y0_), P3(b, y1_), P3(a, y1_)], (-d_[0], 0, -d_[1]), col=g(BL, .7)); K.face('ctr_gran', [P3(a, y1_), P3(b, y1_), P3(b2, y1_), P3(a2, y1_)], (0, 1, 0), col=BL)
            a3, b3 = along(a, d_, .05), along(b, d_, .05); K.face(IN, [P3(a, y1_ + .004), P3(b, y1_ + .004), P3(b3, y1_ + .004), P3(a3, y1_ + .004)], (0, 1, 0), col=lin('#8d8d8c'))
        for t_ in (-3.2, 3.2):
            a, b = pa(ST0, t_), pa(ST1, t_); K.tube('ctr_metal', P3(a, YL + .95), P3(b, YU + .95), .028, INOX, 8); solid_line([a, b], .08, YU + 1, YL)
            for p_, y_ in ((a, YL), (b, YU)): K.tube('ctr_metal', P3(p_, y_), P3(p_, y_ + .95), .024, INOX, 6)
        K.dy = YL - GYF
        for sg in (-1, 1): r = Run([pa(ST0 - .05, sg * T_), pa(ST1 + .05, sg * T_)]); w_ = v2(pa(31, sg * T_), pa(31, 0)); r.strip(IN, 0, 0, 0, s['c'], want=(w_[0], 0, w_[1]), col=lin('#cfccc6')); solid_line(r.P, .25, s['c'])
        K.dy = 0; y = YL
    dressing(k, s)
    if k:      # (the shops along both sides, 7.3 m deep between the hall and the building's shell; three on the ground are dz_shops3.glb's own)
        K.zone = s['z']; K.dy = dy; gl = unary_union(GALA).buffer(.05) if k == 1 else COP if k in (2, 3) else Point(0, 0); taken = [Polygon(o['rect']).buffer(.12) for o in DZ3['shops']] if k == 1 else []
        for t_ in ((-HW, HW) if k < 4 else (-HW,)):
            W_ = LineString([pa(q_ * 1.5, t_) for q_ in range(57)]); c0 = pa(42, 0)
            def go(l, plain=False):
                x = Run(list(l.coords)); p, e = x.at(x.L / 2); x = x if e[0] * (c0[0] - p[0]) + e[1] * (c0[1] - p[1]) > 0 else Run(list(l.coords)[::-1]); return x
            free = qa(0, SL, *sorted((t_, t_ * 1.69))).buffer(.03).difference(gl)
            for ln in lm(W_.difference(gl).difference(unary_union([b.buffer(.25) for b in taken[:3]]) if k == 1 else Point(0, 0))):
                r = go(ln); n = max(1, round(r.L / 6))
                for x in [r.sub(r.L * i / n, r.L * (i + 1) / n) for i in range(n)]:
                    D, bk = fitdeep(x, free, taken, deep=(7.3, 6.6, 5.8, 5, 4.3, 3.6)) if x.L > 3.3 else (0, None)
                    if D: taken.append(bk); mallshop(x, D, 3.7, s['c'])
                    elif x.L > .05: clad(x, s['c']); solid_line(x.off(-.12), .25, s['c'])
            if k < 4 and t_ < 0 or k == 1:
                for ln in lm(W_.intersection(gl)): go(ln).strip(IN, 0, 3.5 if k == 1 else 3.9, 0, s['c'], col=CREAM)
        TKA[k] = taken
        for s_ in (.03, SL - .03):      # (the hall's two end walls)
            a_x = ax(1 if s_ < 1 else SL - 1); gl2 = unary_union([gl] + [Polygon([(px + a_x[0] * t, pz + a_x[1] * t) for px, pz in q.exterior.coords]) for q in polys(gl) for t in (-.6, -.3, .3, .6)]) if k == 1 else gl      # (the ways in from the gates end a little before this wall: opened all the same)
            for ln in lm(LineString([pa(s_, -HW), pa(s_, HW if k < 4 else VW)]).difference(gl2)):
                x = Run(list(ln.coords)); p, e = x.at(x.L / 2); c0 = pa(42, 0); x = x if e[0] * (c0[0] - p[0]) + e[1] * (c0[1] - p[1]) > 0 else Run(list(ln.coords)[::-1]); n = max(1, round(x.L / 5.5))
                for y_ in [x.sub(x.L * i / n, x.L * (i + 1) / n) for i in range(n)]: clad(y_, s['c'])
                solid_line(x.off(-.12), .25, s['c'])
            if k == 1:
                for ln in lm(LineString([pa(s_, -HW), pa(s_, HW)]).intersection(gl2)):
                    x = Run(list(ln.coords)); p, e = x.at(x.L / 2); (x if e[0] * (c0[0] - p[0]) + e[1] * (c0[1] - p[1]) > 0 else Run(x.P[::-1])).strip(IN, 0, 3.5, 0, s['c'], col=CREAM)
        K.dy = 0
_st = unary_union([qa(.2, SL - .2, *sorted((t, t * 1.66))) for t in (-HW, HW)]).buffer(.35).difference(unary_union([Polygon(o['rect']).buffer(.6) for o in DZ3['shops']])); shapely_prep(_st)
OUT['keep'] = [i for i in OUT['keep'] if DZ['h'][i] - DZ['y0'][i] > 8 or not _st.contains(Polygon(DZ['foot'][i]).centroid)]          # (the old partitions between A's shops)
# ---- the big white wall over the void on the top floor: tall windows with cut corners in a row, one large one at its south end
K.zone = 'HA4'; K.dy = 0; W0, W1 = 14.4, 21.4
wl = Run([pa(s_, VW) for s_ in [i * 1.5 for i in range(57)]]); wl = wl if (lambda q, e: (q[0] + e[0] - pa(42, 0)[0]) ** 2 + (q[1] + e[1] - pa(42, 0)[1]) ** 2 < (q[0] - pa(42, 0)[0]) ** 2 + (q[1] - pa(42, 0)[1]) ** 2)(*wl.at(42)) else Run(wl.P[::-1])
fwd = math.dist(wl.at(0)[0], pa(0, VW)) < 1; wl.strip(IN, .02, W0, .02, W1, col=WHT); solid_line(wl.off(-.1), .2, W1, W0)
def pane(s0, w, y0, h, cut):
    """a window with cut corners, seen from below: a deep pale frame, dark glass that shows a lit room"""
    q = lambda s, y, of: (lambda p, e: (p[0] + e[0] * of, y, p[1] + e[1] * of))(*wl.at(s)); OC = lambda m: [(s0 - w / 2 + cut, y0 + m), (s0 + w / 2 - cut, y0 + m), (s0 + w / 2 - m, y0 + cut), (s0 + w / 2 - m, y0 + h - cut), (s0 + w / 2 - cut, y0 + h - m), (s0 - w / 2 + cut, y0 + h - m), (s0 - w / 2 + m, y0 + h - cut), (s0 - w / 2 + m, y0 + cut)]
    e = wl.at(s0)[1]; a, b = OC(0), OC(.13); wa = (e[0], 0, e[1])
    for i in range(8): j = (i + 1) % 8; K.face(IN, [q(*a[i], .1), q(*a[j], .1), q(*b[j], .1), q(*b[i], .1)], wa, col=lin('#c9c6c0')); K.face(IN, [q(*a[i], .1), q(*a[j], .1), q(*a[j], .02), q(*a[i], .02)], (0, 1 if a[i][1] > y0 + h / 2 else -1, 0), col=lin('#dad7d1'))
    if w < 3:      # (a second octagon inside, joined to the frame by eight bars; a lit room and a poster behind some)
        lit_ = rnd.random() < .5; c0, c1 = (lin('#b9a98a'), lin('#d9caa6')) if lit_ else (lin('#58646c'), lin('#8796a0')); K.face(IN, [q(*v, .035) for v in b], wa, col=[c1 if v[1] > y0 + h / 2 else c0 for v in b]); z_ = OC(.42); z1 = OC(.47); fr = lin('#a7aaa8')
        cxy = (s0, y0 + h / 2); sh = lambda v, k_: (cxy[0] + (v[0] - cxy[0]) * k_, cxy[1] + (v[1] - cxy[1]) * k_); z_ = [sh(v, .66) for v in a]; z1 = [sh(v, .6) for v in a]
        for i in range(8):
            j = (i + 1) % 8; K.face(IN, [q(*z_[i], .06), q(*z_[j], .06), q(*z1[j], .06), q(*z1[i], .06)], wa, col=fr); v0, v1 = b[i], z_[i]; L_ = math.dist(v0, v1); nx, ny = -(v1[1] - v0[1]) / L_ * .03, (v1[0] - v0[0]) / L_ * .03
            K.face(IN, [q(v0[0] - nx, v0[1] - ny, .055), q(v0[0] + nx, v0[1] + ny, .055), q(v1[0] + nx, v1[1] + ny, .055), q(v1[0] - nx, v1[1] - ny, .055)], wa, col=fr)
        if rnd.random() < .35: cp = lin(rnd.choice(('#a88a80', '#b3a67c', '#8496a3', '#8f8798'))); K.face(IN, [q(*v, .05) for v in z1], wa, col=[g(cp, 1.15) if v[1] > y0 + h / 2 else g(cp, .75) for v in z1])
    else:      # (the wide one: a lit shop behind it, tall panes, posters on its glass)
        n_ = max(1, round(w / 1.6))
        for i in range(n_):
            u0, u1 = s0 - w / 2 + w * i / n_, s0 - w / 2 + w * (i + 1) / n_; P = Polygon(b).intersection(box(u0 + .03, y0, u1 - .03, y0 + h)); V_ = list(P.exterior.coords)[:-1]; K.face('ctr_lamp', [q(*v, .035) for v in V_], wa, col=[lin('#e6e9e6') if v[1] > y0 + h * .6 else lin('#b9b2a2') for v in V_])
            if i % 2: m = (u0 + u1) / 2; K.face(IN, [q(m - .55, y0 + .5, .05), q(m + .55, y0 + .5, .05), q(m + .55, y0 + 2.4, .05), q(m - .55, y0 + 2.4, .05)], wa, col=lin(('#b8433b', '#e9ddd0', '#d9a08a')[i // 2 % 3])); (px, pz), pe = wl.at(m); SG.put(K, f's{(i * 3) % 18}', (px + pe[0] * .06, y0 + 1.7, pz + pe[1] * .06), pe, .9, mat='ctr_signlit')
for i in range(13):
    s_ = 7 + i * 4.1; pane(s_ if fwd else wl.L - s_, 1.75, 16.7, 3.1, .5)
pane(69 if fwd else wl.L - 69, 14, 16.0, 3.9, 1.0)
# ---- the roof: pale glass, grey beams across every three metres, thin bars along, lamps that hang from them
G_ = lin('#8d9296'); flat('ctr_lamp', qa(0, SL, -VW, VW), 21.4, False, lin('#dcebf4'))
Run([pa(i * 1.5, -VW) for i in range(57)]).strip(IN, 0, W0, 0, 21.4, col=WHT, want=(pa(42, 0)[0] - pa(42, -VW)[0], 0, pa(42, 0)[1] - pa(42, -VW)[1])); solid_line([pa(i * 1.5, -VW - .1) for i in range(57)], .2, W1, W0)
for s_, sg in ((.03, 1), (SL - .03, -1)): d_ = ax(1 if sg > 0 else SL - 1); Run([pa(s_, -VW), pa(s_, VW)]).strip(IN, 0, W0, 0, 21.4, col=WHT, want=(d_[0] * sg, 0, d_[1] * sg))
for i in range(1, 28):
    a, b = pa(i * 3, -VW), pa(i * 3, VW); K.box(IN, ((a[0] + b[0]) / 2, 21.08, (a[1] + b[1]) / 2), v2(a, b), (math.dist(a, b), .62, .26), G_, skip='y+')
    if i % 3 == 0: q = pa(i * 3, 0); K.tube('ctr_metal', P3(q, 20.3), P3(q, 20.8), .02, G_, 5); K.lathe('ctr_metal', q[0], q[1], [(.3, 20.1), (.12, 20.3), (.0001, 20.32)], 14, INOX); K.lathe('ctr_lamp', q[0], q[1], [(.27, 20.11), (.0001, 20.1)], 12, (1, .95, .86))
for j in range(-4, 5):
    P = [pa(i * 6 if i < 14 else SL, j * 1.45) for i in range(15)]
    for a, b in zip(P, P[1:]): K.box(IN, ((a[0] + b[0]) / 2, 21.32, (a[1] + b[1]) / 2), v2(a, b), (math.dist(a, b), .1, .05), g(WHT, .9), skip='y+')
# ---- where people walk in it, joined to the path points in the shops and passages beside it
idx = {}; n0 = len(WN); OUT['join'] = []
for k, s in enumerate(STO):
    fl = (s['o'].difference(s['v']) if s['v'] is not None else s['o']).buffer(-.7).difference(unary_union(keepoff[k])); shapely_prep(fl)
    for i in range(37):
        for j in range(-4, 5):
            y_ = s['y'] if k else YL if 1.2 + i * 2.27 < 31 else YU; t = j * 2.25 if abs(j) < 4 else (8.7 if j > 0 else -8.7); p = pa(1.2 + i * 2.27, t)
            if k == 0 and ST0 - .4 < 1.2 + i * 2.27 < ST1 + .4: continue
            if fl.contains(Point(p)): idx[(k, i, j)] = len(WN); WN.append([round(p[0], 2), y_, round(p[1], 2)])
    for (kk, i, j), a in list(idx.items()):
        if kk != k: continue
        for u, v in ((1, 0), (0, 1), (1, 1), (1, -1)):
            b = idx.get((k, i + u, j + v))
            if b is not None and abs(WN[a][1] - WN[b][1]) < .1 and fl.buffer(.1).contains(LineString([(WN[a][0], WN[a][2]), (WN[b][0], WN[b][2])])): WE.append([a, b])
nA = len(WN); near = nearA = lambda p, y: min((i for i in range(n0, nA) if abs(WN[i][1] - y) < .3), key=lambda i: math.dist((WN[i][0], WN[i][2]), p))
for a, b, k in ESC:
    d = v2(a, b); m = (d[1], -d[0]); L = math.dist(a, b)
    for o in (-.72, .72): P = [along(a, d, t, m, o) for t in (-1.2, 1.5, L - 1.5, L + 1.2)]; ys = [STO[k]['y'] if k else YU] * 2 + [STO[k + 1]['y']] * 2; i0 = len(WN); WN += [[round(p[0], 2), y_, round(p[1], 2)] for p, y_ in zip(P, ys)]; WE += [[i0 + i, i0 + i + 1] for i in range(3)] + [[near(P[0], ys[0]), i0], [i0 + 3, near(P[3], ys[3])]]
for t_ in (-4.8, -1.6, 1.6, 4.8): i0 = len(WN); WN += [[*[round(v, 2) for v in (pa(s_, t_)[0], y_, pa(s_, t_)[1])]] for s_, y_ in ((ST0 - .3, YL), (ST1 + .3, YU))]; WE += [[i0, i0 + 1], [near((WN[i0][0], WN[i0][2]), YL), i0], [i0 + 1, near((WN[i0 + 1][0], WN[i0 + 1][2]), YU)]]
for c_ in DZ['walk']['cut']:
    q = DZ['walk']['nodes'][c_]
    if q[1] > 12: continue
    i = near((q[0], q[2]), q[1])
    if math.dist((WN[i][0], WN[i][2]), (q[0], q[2])) < 5.5: OUT['join'].append([i, c_])
print('hall A', nA - n0, 'points', len(OUT['join']), 'joined of', len(DZ['walk']['cut'])); STO_A = STO; STO = STO_B

# the ground floor of the Center's outside (run by make_outside.py, in its names)
def lm(q): return lines(q if q.geom_type == 'LineString' else linemerge(MultiLineString(lines(q))))
def gyadd(q, y):
    for t in constrained_delaunay_triangles(set_precision(q.simplify(.05), .01)).geoms: OUT['gy'].append([[[round(x, 2), round(z, 2)] for x, z in list(t.exterior.coords)[:3]], y])
WARM = lin('#ffe6c2'); CLOTH = [lin(c) for c in ('#1c1d21', '#e8e3d8', '#8a2f2b', '#2f4a63', '#b99b74', '#566b4a', '#c9c3b6', '#3a3a3d', '#a4552f', '#d8b45c')]
def trench(a, b, wd, zone, depth=2.9):
    """a car ramp from a (street level) down to b, wd wide: its hole's outline"""
    d = v2(a, b); n = (d[1], -d[0]); L = math.dist(a, b); h = wd / 2; q = lambda t, o, y: P3(along(a, d, t, n, o), y); K.zone = zone; y1 = GY - depth
    K.face('ctr_asph', [q(0, -h, GY), q(L, -h, y1), q(L, h, y1), q(0, h, GY)], (0, 1, 0))
    for s in (-1, 1): K.face('ctr_stone', [q(0, s * h, GY), q(L, s * h, y1), q(L, s * h, GY + .02)], (-n[0] * s, 0, -n[1] * s), col=(.8, .79, .77))
    K.face('ctr_stone', [q(L, -h, y1), q(L, h, y1), q(L, h, GY), q(L, -h, GY)], (-d[0], 0, -d[1]), col=(.5, .5, .5))
    K.face(FR.get('in', 'ctr_in'), [q(L - .05, -h + .3, y1), q(L - .05, h - .3, y1), q(L - .05, h - .3, GY - .45), q(L - .05, -h + .3, GY - .45)], (-d[0], 0, -d[1]), col=lin('#2a2422'))
    for k in range(int((wd - .6) / .16)): K.box('ctr_metal', q(L - .1, -h + .36 + k * .16, (y1 + GY - .45) / 2), n, (.05, depth - .45, .04), RED, skip='y+ y-')
    ring = [along(a, d, t, n, o) for t, o in ((0, -h), (L, -h), (L, h), (0, h))]; OUT['mask'].append([[round(v, 2) for v in p] for p in ring])
    # a kerb, a railing of square bars on three sides
    sides = [(ring[0], ring[1]), (ring[1], ring[2]), (ring[2], ring[3])]
    for p, r in sides:
        e = v2(p, r); m = math.dist(p, r); K.box('ctr_stone', P3(along(p, e, m / 2), GY + .11), e, (m + .24, .22, .24), g(W1, .9)); solid_line([p, r], .24, 1.25)
        for y in (.32, 1.12): K.box('ctr_metal', P3(along(p, e, m / 2), GY + y), e, (m, .05, .06), STEEL)
        for k in range(int(m / .15)): K.box('ctr_metal', P3(along(p, e, .08 + k * .15), GY + .72), e, (.035, .8, .035), STEEL, skip='y+ y-')
    # the barrier at its mouth, red and white, and the car park's sign
    for k in range(6): K.box('ctr_paint', q(-.25, -h + .35 + k * .5, GY + 1.0), n, (.5, .1, .06), RED if k % 2 else WHITE)
    K.box('ctr_paint', q(-.25, -h, GY + .55), n, (.32, 1.1, .3), WHITE); solid([along(a, d, t, n, o) for t, o in ((-.35, -h), (-.35, h), (-.15, h), (-.15, -h))], 1.2)
    K.box('ctr_metal', q(-.3, h + .2, GY + 1.4), n, (.07, 2.8, .07), DARK2); c = q(-.38, h + .2, GY + 2.55); SG.put(K, 'park', c, (-d[0], -d[1]), .7)
    return Polygon(ring)


# what stands in the windows (make_windows.py's displays, and figures the game makes of its people): [kind, x, y, z, turn], [x, y, z, turn, which]
OUT['win'] = []; OUT['dolls'] = []; ndoll = [0]
CAFE = (['cafe'], 'p p', 'fFold')
CLO, SHOE, BAG, GIFT, BOOK, SCENT, FOOD = (['cloA', 'cloB', 'cloA', 'bags'], 'DDfDD', 'fFold'), (['shoes'], 'fDf', 'fShoe'), (['bags'], 'fDf', 'fBag'), (['gift'], 'fpf', 'fFold'), (['books'], 'pfp', 'fFold'), (['perfume', 'perfume', 'gift'], 'fpD', 'fBag'), (['deli'], 'pfp', 'fFold')
THEME = {2: SHOE, 15: SHOE, 16: BAG, 8: BOOK, 9: GIFT, 5: GIFT, 13: GIFT, 17: SCENT, 6: CAFE, 11: CAFE, 12: FOOD}
def goods(run, D, y0, nm, i, B_, room):
    """a shop's displays side by side along the back of the room, and what stands in front of them behind the glass"""
    back, row, fr_ = THEME.get(int(nm[1:]) if nm[1:].isdigit() else 0, CLO); b = Run(B_); n = int((b.L - .1) / 2.03); gap = (b.L - n * 2.03) / 2
    for k in range(n):
        (x, z), e = b.at(gap + (k + .5) * 2.03); t = (e[1], -e[0])
        if Polygon([(x + t[0] * u + e[0] * w, z + t[1] * u + e[1] * w) for u, w in ((-.95, .04), (.95, .04), (.95, .44), (-.95, .44))]).difference(room).area > .02: continue
        OUT['win'].append([back[(k + i) % len(back)], round(x + e[0] * .02, 2), round(y0 + K.dy, 2), round(z + e[1] * .02, 2), round(math.atan2(e[0], e[1]), 3)])
    if b.L > 2.35 and n and gap > .32 and i % 2: (x, z), e = b.at(gap * .5); OUT['win'].append(['fPlant', round(x + e[0] * .3, 2), round(y0 + K.dy, 2), round(z + e[1] * .3, 2), i])
    f = Run(run.off(-(.72 if D > 2 else .42))); m = max(1, int(f.L / (1.25 if row.count('D') > 2 else 1.7)))
    for k in range(m):
        (x, z), e = f.at(f.L * (k + .5) / m + rnd.uniform(-.1, .1))
        if not room.buffer(-.22).contains(Point(x, z)): continue
        t = row[(k + i) % len(row)] if D > 2 else ('D' if 'D' in row else ' '); a = math.atan2(e[0], e[1])
        if t == 'D': OUT['dolls'].append([round(x, 2), round(y0 + K.dy, 2), round(z, 2), round(a + rnd.uniform(-.45, .45), 2), ndoll[0] * 3 % 8]); ndoll[0] += 1
        elif t in 'fp': OUT['win'].append([fr_ if t == 'f' else 'fPlant', round(x, 2), round(y0 + K.dy, 2), round(z, 2), round(a + rnd.uniform(-.12, .12), 2)])


nfr = [0]
def front(run, D=2.2, inside=False, y1=BASE, name=None):
    """a shop window along a wall: a low plinth, tall panes in dark posts, a dark board with the sign over it, and the lit room behind"""
    if 'WLN' in globals(): WLN.append((round(K.dy, 2), LineString(run.P)))
    i = nfr[0]; nfr[0] += 1; OUT.setdefault('closed', []).append([round(run.at(run.L / 2)[0][0], 1), round(K.dy + .14, 2), round(run.at(run.L / 2)[0][1], 1), round(run.L, 1), D, K.zone]); nm = name or f's{(i * 7 + 3) % len(SHOPN)}'; dark = i % 5 != 3; fr = DARK if dark else STEEL; yb = FR.get('yb', 3.35 if not inside else 2.95); yp = .3; n = max(1, round(run.L / 1.7)); r = run.cut([run.L * k / n for k in range(1, n)])
    so_ = .38 if FR.get('arch') else .1
    r.strip('ctr_paint', .03, 0, .03, yp, col=lin('#3b3936') if dark else lin('#a39a8c')); r.strip('ctr_paint', .03, yp, -.12, yp, want=(0, 1, 0), col=lin('#5b5854'))
    r.strip('ctr_glass', -.05, yp, -.05, yb); r.strip('ctr_metal', .08, yb, .08, y1, col=DARK if dark else lin('#e6e3dc')); r.strip('ctr_metal', .08, yb, -.1, yb, want=(0, -1, 0), col=DARK)
    if y1 < BASE and not inside: r.strip('ctr_metal', .08, y1, 0, y1, want=(0, 1, 0), col=DARK)
    for k in range(len(r.P)):
        if 0 < k < len(r.P) - 1 and r.E[k][0] * r.E[k - 1][0] + r.E[k][1] * r.E[k - 1][1] > .9999 and min(abs(r.S[k] - run.L * m / n) for m in range(n + 1)) > .02: continue
        p, e = r.P[k], r.E[min(k, len(r.E) - 1)]; K.box('ctr_metal', (p[0] - e[0] * .04, (yp + yb) / 2, p[1] - e[1] * .04), (e[1], -e[0]), (.07 if 0 < k < len(r.P) - 1 else .16, yb - yp, .1), fr, skip='y+ y-')
    # the room behind: floor, back, ends, ceiling, its lights
    if not inside:      # (as deep as there is room for)
        for q in (3.6, 3.0):
            if Polygon(r.off(-.3) + r.off(-q)[::-1]).buffer(0).difference(HOST).area < .05 and not Polygon(r.off(-.3) + r.off(-q)[::-1]).buffer(0).intersects(block): D = q; break
    B_ = r.off(-D); F_ = r.off(-.1); RM = FR.get('room') or ROOM
    if not inside or FR:      # (no corner of the room may come out of the building, or into an arcade, where the wall turns)
        def back(b, f): return next((q for q in ((f[0] + (b[0] - f[0]) * t, f[1] + (b[1] - f[1]) * t) for t in (1, .85, .7, .55, .4, .28)) if LineString([f, q]).difference(RM).length < .15), (f[0] + (b[0] - f[0]) * .15, f[1] + (b[1] - f[1]) * .15))
        B_ = [back(b, f) for b, f in zip(B_, F_)]
    room = Polygon(list(F_) + list(B_)[::-1]).buffer(0); tint = [lin(c) for c in ('#e9e1d2', '#d9cdb8', '#cfd3d2', '#e4d9cf', '#bfae98', '#ddd8d0')][i % 6]; tint = lin('#4a4540') if K.zone == 'AS_low' and A.exterior.project(Point(run.P[0])) > sA[24] - 8 else tint
    for k in range(len(B_) - 1):
        a, b, f1, f0 = B_[k], B_[k + 1], F_[k + 1], F_[k]; e = r.E[k]; lo, hi = g(tint, .62), g(tint, 1.0)
        K.face(FR.get('in', 'ctr_in'), [P3(a, yp), P3(b, yp), P3(b, yb), P3(a, yb)], (e[0], 0, e[1]), col=[lo, lo, hi, hi]); K.face('ctr_wood', [P3(a, yp), P3(b, yp), P3(f1, yp), P3(f0, yp)], (0, 1, 0), col=[(.62, .6, .58), (.62, .6, .58), (.95, .93, .9), (.95, .93, .9)]); K.face(FR.get('in', 'ctr_in'), [P3(a, yb), P3(b, yb), P3(f1, yb), P3(f0, yb)], (0, -1, 0), col=g(tint, .8))
        m = ((a[0] * .4 + b[0] * .4 + f1[0] * .1 + f0[0] * .1), (a[1] * .4 + b[1] * .4 + f1[1] * .1 + f0[1] * .1))
    for k, e in ((0, 1), (-1, -1)): d = v2(B_[0], B_[1]) if k == 0 else v2(B_[-1], B_[-2]); K.face(FR.get('in', 'ctr_in'), [P3(B_[k], yp), P3(F_[k], yp), P3(F_[k], yb), P3(B_[k], yb)], (d[0], 0, d[1]), col=g(tint, .7))
    goods(r, D, yp, nm, i, B_, room); q = Run(r.off(-min(1.0, D * .5))); m = max(1, round(q.L / 1.15))
    for k in range(m):      # (spots in the ceiling)
        (x, z), e = q.at(q.L * (k + .5) / m)
        if room.buffer(-.12).contains(Point(x, z)): K.box(FR.get('in', 'ctr_in'), (x, yb - .012, z), (e[1], -e[0]), (.17, .024, .17), (1, 1, 1), skip='y+')
    if not inside: spill(r, .75)
    if rnd.random() < .45 and r.L > 3: (x, z), e = r.at(r.L * rnd.choice((.2, .8))); SG.put(K, rnd.choice(('sale', 'new', 'p50')), (x - e[0] * .09, 1.55, z - e[1] * .09), e, .85)
    wd = min(4.6 if not inside else 3.4, r.L * .8); hh = wd * 92 / 500; top_ = min(y1, 4.3)
    if hh > (top_ - yb) * .86: wd *= (top_ - yb) * .86 / hh
    SG.put(K, nm, None, None, wd, bend=r, s=r.L / 2, off=so_, y=(yb + top_) / 2, mat='ctr_signlit'); solid_line(r.off(-.12), .3, 4.0)


def awning(run, col):
    for k in range(max(1, int(run.L / .3))):
        a, e = run.at(run.L * k / int(run.L / .3)); b, _ = run.at(run.L * (k + 1) / int(run.L / .3)); c = col if k % 2 else WHITE
        q = lambda p, o, y: (p[0] + e[0] * o, y, p[1] + e[1] * o); K.face('ctr_cloth', [q(a, .1, 3.5), q(b, .1, 3.5), q(b, 1.5, 2.95), q(a, 1.5, 2.95)], (e[0] * .4, 1, e[1] * .4), col=c); K.face('ctr_cloth', [q(a, 1.5, 2.95), q(b, 1.5, 2.95), q(b, 1.5, 2.72), q(a, 1.5, 2.72)], (e[0], 0, e[1]), col=c)


OUT['lit'] = []
def spill(run, w=1.0):
    """the light a lit window throws on the pavement by night (tlvLampField adds it): its middle, the way it faces, half its width, how strong"""
    n = max(1, round(run.L / 3.5))
    for k in range(n): (x, z), e = run.at(run.L * (k + .5) / n); OUT['lit'].append([round(x, 1), round(z, 1), round(e[0], 2), round(e[1], 2), round(run.L / n / 2, 1), w])


def split(ln, L=6.2):
    r = Run(ln); n = max(1, round(r.L / L)); return [r.sub(r.L * k / n, r.L * (k + 1) / n) for k in range(n)]


# ---- the mall's shops one walks into from the street, in B's fronts and in A's northern arcade
exec(open(os.path.join(HERE, 'mallshop.py')).read())
OUT['shops'] = []; boxes = []; SHS = []; galU = unary_union(GALA + [GB_]).buffer(.35)
def shops(run, lab, nmax=99):
    for q in [q for q in lines(LineString(run.P).difference(galU)) if q.length > 7.1]:
        r = Run(list(q.coords)); n = min(nmax, int((r.L - .3) / 7.0)); gap = (r.L - n * 7.0) / 2
        for k in range(n):
            x = r.sub(gap + k * 7.0 + .02, gap + k * 7.0 + 6.98); a, b = x.P[0], x.P[-1]; o = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); d = v2(a, b); f = (d[1], -d[0])
            if (f[0] * x.at(x.L / 2)[1][0] + f[1] * x.at(x.L / 2)[1][1]) > 0: f = (-f[0], -f[1])
            bx = rect(o, f, 8.7, -3.5, 3.5, back=.9)
            if bx.buffer(-.03).intersects(unary_union([galU] + boxes)) or not (GA if lab[0] == 'A' else GBp).buffer(1).contains(rect(o, f, 8.7, -3.4, 3.4)): continue
            boxes.append(bx); SHS.append((x, lab))
GL = []
for Q, only in ((GA, 'A'), (GBp, 'B')):
    for ring in rings_of(Q):
        for l, r in runs(ring, lambda p: label(p, only)): GL.append((l, r))
for l, r in GL:
    if l in ('B_dm', 'B_kg', 'B_dn'): shops(r, l)
    elif l == 'A_dn': shops(r, l, 3)
for x, l in SHS: K.zone = 'AN_low' if l[0] == 'A' else 'BE_low' if l == 'B_kg' else 'BW_low'; mallshop(x, 8.5, 3.9, BASE, True)
CORNER3 = Polygon([(72.7, 254.9), (75.6, 253.2), (76.95, 254.5), (76, 256.2), (74, 256.6), (72.7, 255.7)])      # (by gate 3 the building's own corner stands before the glass)
block = unary_union(GALA + [GB_] + boxes); HOST = unary_union([GA, GBp]).difference(core.buffer(.2)); ROOM = unary_union([GA, GBp]).difference(block.buffer(-.02))
for l, r in GL:
    if l in PLAIN: continue
    K.zone = {'A_nc': 'AN', 'A_dn': 'AN', 'A_dm': 'AM', 'A_ds': 'AS', 'A_c': 'AS', 'A_kg': 'AS', 'B_kg': 'BE', 'B_c': 'BS', 'B_pl': 'BS', 'B_dm': 'BW', 'B_dn': 'BW'}[l] + '_low'
    for q in lines(LineString(r.P).difference(block).difference(CORNER3)):
        if q.length < .05: continue
        if q.length < 2.3: x = Run(list(q.coords)); x.strip('ctr_stone', 0, 0, 0, BASE); solid_line(x.off(-.15)); continue
        for x in split(list(q.coords), 6.4):
            D, bk = fitdeep(x, HOST.difference(unary_union(GALA + [GB_])), boxes, deep=(6.2, 5.4, 4.6, 4.1, 3.6)) if x.L > 3.3 else (0, None)
            if D: boxes.append(bk); mallshop(x, D, 3.7, 4.02 if l in ('A_c', 'A_nc') else BASE, True); continue
            front(x, 2.2 if l != 'A_dm' else 2.4, y1=4.02 if l in ('A_c', 'A_nc') else BASE, name={'A_c': 'fashb'}.get(l) if False else None)
# ---- the passages behind the gates
def passage(Q, G_, zone, doors=()):
    K.zone = zone; Q = Q.intersection(G_)
    holes = [LineString([along(h[:2], h[2:4], -h[4] - .1), along(h[:2], h[2:4], h[4] + .1)]).buffer(1.0) for h in OUT['holes']] + [Point(99.2, 285.6).buffer(3.55), LineString(CORM).buffer(.15)]
    for q in polys(Q):
        if q.area < 4: continue
        flat('ctr_tile', q, .14, True); flat('ctr_in', q, 3.92, False, lin('#efe8dc')); OUT['gal'].append([[round(x, 2), round(z, 2)] for x, z in q.simplify(.05).exterior.coords[:-1]]); gyadd(q, .14)
        bd = LineString(orient(q, 1).exterior.coords); wl = bd.difference(G_.exterior.buffer(.12)).difference(unary_union(holes))
        for ln in lm(wl):
            # (each straight stretch by itself: windows where there is room behind it, else a plain wall)
            P = list(ln.coords); st = [[P[0]]]
            for i in range(1, len(P)):
                st[-1].append(P[i])
                if i < len(P) - 1:
                    u, v = v2(P[i - 1], P[i]), v2(P[i], P[i + 1])
                    if u[0] * v[0] + u[1] * v[1] < .85: st.append([P[i]])
            for S in st:
                for x in split(S, 5.6):
                    if x.L < .05: continue
                    m, e = x.at(x.L / 2); bk = Polygon([x.P[0], x.P[-1], (x.P[-1][0] - e[0] * 1.5, x.P[-1][1] - e[1] * 1.5), (x.P[0][0] - e[0] * 1.5, x.P[0][1] - e[1] * 1.5)])
                    if x.L > 3 and G_.buffer(-.2).contains(bk) and not bk.buffer(-.1).intersects(unary_union([block, core.buffer(-2) if zone[1] == 'A' else Point(0, 0)])):
                        D, bk = fitdeep(x, G_.buffer(-.2).difference(unary_union(GALA + [GB_])).difference(core.buffer(.1)), boxes) if x.L > 3.3 else (0, None)
                        if D: boxes.append(bk); mallshop(x, D, 3.7, 3.92)
                        else: front(x, 1.3, True, 3.92)
                    else:
                        x.strip('ctr_in', .05, 0, .05, .3, col=lin('#6b625a')); x.strip('ctr_in', .05, .3, .05, 3.92, col=lin('#e6dfd2')); solid_line(x.off(-.12), .25, 3.9)
                        if x.L > 2.5: (px, pz), e = x.at(x.L / 2); SG.put(K, rnd.choice(('new', 'sale')), (px + e[0] * .09, 1.75, pz + e[1] * .09), e, 1.2, mat='ctr_signlit')
        mrr = q.minimum_rotated_rectangle.exterior.coords; dl = max((v2(a, b) + (math.dist(a, b),) for a, b in zip(mrr, mrr[1:])), key=lambda t: t[2]); c = q.centroid.coords[0]; n = (dl[1], -dl[0])
        for i in range(-30, 31):
            for j in (-2, -1, 0, 1, 2):
                p = along(c, dl[:2], i * 3.0, n, j * 2.6)
                if q.buffer(-1.0).contains(Point(p)): K.box('ctr_lamp', P3(p, 3.9), dl[:2], (1.2, .05, .3), (1, .95, .85), skip='y+')
for Q, z in ((unary_union([G3, G1]), 'GA1'), (SW, 'GA5'), (GM, 'GAM')): passage(Q, GA, z)

# ---- the gates
BRONZE = lin('#2e2926'); GB_ = OPEN1 = OPEN1.intersection(GBp.buffer(.03))      # (B's halls end at their gates: their floor and ceiling went on over the sidewalk)
def gate(n, Q, G_, zone, inner):
    """an entrance, as wide as the opening it stands in: two piers and a deep dark frame with the gate's lit board, sliding doors between
    tall panes; inside a mat, slats of wood under the ceiling, the guard's desk, the guide to the floors, plants"""
    g0 = GP[n]; ed = min(lm(G_.exterior.intersection(Q.buffer(.05))), key=lambda t: t.distance(Point(g0)))
    a, b = ed.coords[0], ed.coords[-1]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); d = v2(a, b); e = (-d[1], d[0]); L = math.dist(a, b); chord = LineString([a, b])
    if (inner[-1][0] - m[0]) * e[0] + (inner[-1][1] - m[1]) * e[1] > 0: e = (-e[0], -e[1])
    d = (e[1], -e[0]); K.zone = zone; at = lambda u, y, o=0: (m[0] + d[0] * u + e[0] * o, y, m[1] + d[1] * u + e[1] * o); xz = lambda u, o: (at(u, 0, o)[0], at(u, 0, o)[2]); r = Run([xz(-L / 2, 0), xz(L / 2, 0)])
    if r.E[0][0] * e[0] + r.E[0][1] * e[1] < 0: r = Run(r.P[::-1])
    lw = min(1.6, L / 4.2); yh = 2.72; PW = .42; sq = lambda u, w_, o0, o1, h: solid([xz(u - w_ / 2, o0), xz(u + w_ / 2, o0), xz(u + w_ / 2, o1), xz(u - w_ / 2, o1)], h)
    for q in polys(Polygon(list(ed.coords)).buffer(0)) if len(ed.coords) > 2 and ed.length > L + .3 else []:      # (the doorway was a bay of the street: indoors now, up to the doors)
        flat('ctr_tile', q.buffer(.03), .147, True); flat('ctr_in', q.buffer(.03), 3.92, False, lin('#efe8dc')); OUT['gal'].insert(0, rnd2(q.buffer(.03).exterior.coords[:-1])); gyadd(q, .15)
    # the wall over the doors, the deep frame before it, its light
    r.strip('ctr_metal', .14, yh, .14, BASE, col=BRONZE); r.strip('ctr_metal', .14, yh, -.16, yh, want=(0, -1, 0), col=BRONZE); r.strip('ctr_inb', -.16, yh, -.16, 3.92, want=(-e[0], 0, -e[1]), col=lin('#e9e4da'))
    K.box('ctr_metal', at(0, 3.46, .3), d, (L, .98, .34), BRONZE); K.box('ctr_lamp', at(0, 2.965, .3), d, (L - 2 * PW - .2, .02, .07), (1, .9, .74), skip='y+'); K.box('ctr_metal', at(0, 2.99, .475), d, (L, .05, .03), lin('#b08d57'))
    SG.put(K, f'gb{n}', at(0, 3.46, .482), e, min(5.4, L - 1.0), mat='ctr_signlit'); SG.put(K, 'exit', at(0, 3.2, -.175), (-e[0], -e[1]), 1.9, mat='ctr_signlit')
    for s in (-1, 1):
        u = s * (L / 2 - PW / 2); K.box('ctr_metal', at(u, 1.55, .16), d, (PW, 2.86, .62), BRONZE, skip='y+'); K.box('ctr_wood', at(u, 1.6, .478), d, (PW - .12, 2.5, .02), (.95, .84, .7)); K.box('ctr_lamp', at(u - s * (PW / 2 - .02), 1.6, .485), d, (.02, 2.5, .02), (1, .88, .68)); sq(u, PW, -.15, .47, 4.2)
        # (the gate's number on a round plate that stands out from the pier, read from along the street)
        bu = s * (L / 2 - .1)
        if L > 5: K.box('ctr_metal', at(bu, 3.5, .75), d, (.05, .05, .6), DARK); [SG.put(K, f'g{n}', at(bu + t * .03, 3.42, 1.0), (d[0] * t, d[1] * t), .86, mat='ctr_signlit') for t in (-1, 1)]
        # panes beside the doors
        u0, u1 = lw, L / 2 - PW; w_ = u1 - u0; k_ = max(1, round(w_ / 1.45)); c = (u0 + u1) / 2 * s; sq(c, w_, -.06, .1, 3)
        K.face('ctr_glass', [at(c - w_ / 2, .15), at(c + w_ / 2, .15), at(c + w_ / 2, yh), at(c - w_ / 2, yh)], (e[0], 0, e[1])); K.box('ctr_metal', at(c, .22), d, (w_, .16, .1), BRONZE)
        for i in range(k_ + 1): K.box('ctr_metal', at(s * (u0 + w_ * i / k_), yh / 2 + .05), d, (.07, yh - .1, .12), BRONZE, skip='y+ y-')
        for y in (1.1, 1.22): K.box('ctr_paint', at(c, y, .006), d, (w_ - .1, .035, .004), WHITE)          # (the white lines that keep one from walking into the glass)
        K.zone = f'LEAF{n}{"L" if s < 0 else "R"}'; c = s * lw / 2
        K.face('ctr_glass', [at(c - lw / 2, .17, -.1), at(c + lw / 2, .17, -.1), at(c + lw / 2, yh, -.1), at(c - lw / 2, yh, -.1)], (e[0], 0, e[1]))
        for u in (c - lw / 2 + .03, c + lw / 2 - .03): K.box('ctr_metal', at(u, (yh + .15) / 2, -.1), d, (.06, yh - .15, .05), BRONZE)
        for y in (.2, yh - .05): K.box('ctr_metal', at(c, y, -.1), d, (lw, .09, .05), BRONZE)
        for y in (1.1, 1.22): K.box('ctr_metal', at(c, y, -.095), d, (lw - .14, .035, .004), WHITE)
        K.box('ctr_metal', at(s * .1, 1.1, -.04), d, (.03, .5, .04), lin('#b08d57')); K.zone = zone
    K.box('ctr_metal', at(0, yh + .06, .2), d, (.3, .09, .1), DARK2)          # (the sensor over the doors)
    for o, dp in ((1.15, 1.3), (-1.45, 2.3)): K.box('ctr_metal', at(0, .157, o), d, (2 * lw + .5, .012, dp + .1), lin('#8d8f91'), skip='y-'); K.box('ctr_cloth', at(0, .162, o), d, (2 * lw + .4, .014, dp), lin('#2c2b2a'), skip='y-')
    # inside: slats of wood and a line of small lamps
    inn = Q.buffer(-.08); fits = lambda u, o, h: inn.contains(Polygon([xz(u - h, o - h), xz(u + h, o - h), xz(u + h, o + h), xz(u - h, o + h)]))
    for k in range(9):
        o = -.45 - .36 * k; ln = lm(LineString([xz(-L / 2 - .1, o), xz(L / 2 + .1, o)]).intersection(inn))
        if ln: q = max(ln, key=lambda t: t.length); A_, B_ = q.coords[0], q.coords[-1]; K.box('ctr_wood', ((A_[0] + B_[0]) / 2, 3.79, (A_[1] + B_[1]) / 2), d, (q.length, .2, .055), (.92, .8, .64), skip='y+ x+ x-')
        if k % 3 == 1: [K.lathe('ctr_lamp', *xz(u, o + .18), [(.09, 3.9), (.0001, 3.895)], 10, (1, .93, .8)) for u in (-L * .3, 0, L * .3)]
    # two slim posts of the guard's gate, his desk, the guide to the floors, a plant in each corner
    for s in (-1, 1):
        if fits(s * (lw + .22), -1.5, .3): u = s * (lw + .22); K.box('ctr_paint', at(u, .93, -1.5), d, (.09, 1.56, .5), lin('#e3e1dc')); K.box('ctr_lamp', at(u - s * .047, 1.5, -1.5), d, (.006, .16, .3), (.55, .9, .6)); K.box('ctr_metal', at(u, .2, -1.5), d, (.13, .1, .56), DARK2); sq(u, .1, -1.75, -1.25, 1.7)
        q = xz(s * (L / 2 - .5), -.62)
        if inn.contains(Point(q).buffer(.25)) and L / 2 - .5 > lw + .3: OUT['win'].append(['fPlant', round(q[0], 2), .14, round(q[1], 2), round(n * 1.3 + s, 2)]); sq(s * (L / 2 - .5), .44, -.84, -.4, 1)
    # under the building: lines of light in the ceiling, leading in
    for o in (1.3, 2.6, 3.9, 5.2):
        t = Polygon([xz(-L * .36, o - .2), xz(L * .36, o - .2), xz(L * .36, o + .2), xz(-L * .36, o + .2)])
        if U.contains(t) and not G_.buffer(-.05).intersects(t) and n != 2: K.box('ctr_metal', at(0, BASE - .035, o), d, (L * .72, .07, .2), BRONZE, skip='y+'); K.box('ctr_lamp', at(0, BASE - .076, o), d, (L * .72 - .08, .012, .12), (1, .93, .8), skip='y+')
    u = (L / 2 - .55) * (1 if n == 6 else -1)
    if fits(u, -2.6, .45): K.box('ctr_wood', at(u, .66, -2.6), d, (.8, 1.0, .5), (.9, .78, .62)); K.box('ctr_metal', at(u, 1.18, -2.6), d, (.88, .04, .58), DARK); K.box('ctr_metal', at(u + .12, 1.4, -2.62), d, (.4, .27, .03), DARK2); K.box('ctr_metal', at(u + .12, 1.24, -2.62), d, (.06, .1, .06), DARK2); K.box('ctr_paint', at(u - .24, 1.22, -2.5), d, (.18, .04, .24), lin('#d8d3c8')); sq(u, .84, -2.87, -2.33, 1.3)
    u = (L / 2 - .5) * (-1 if n == 6 else 1)
    if fits(u, -2.6, .4): K.box('ctr_metal', at(u, 1.14, -2.6), d, (.84, 1.96, .12), BRONZE); [SG.put(K, 'guide', at(u, 1.2, -2.6 + t * .065), (e[0] * t, e[1] * t), .78, mat='ctr_signlit') for t in (-1, 1)]; sq(u, .84, -2.68, -2.52, 2.1)
    # (the shops' walls beside the way in stop short of its ceiling: closed up to it)
    if zone[1] == 'B':
        for ln in lm(LineString(polys(OPEN1)[0].exterior.coords).difference(chord.buffer(.12)).intersection(Point(m).buffer(9.5))):
            for p, q in zip(ln.coords, ln.coords[1:]):
                if math.dist(p, q) < .01: continue
                t = v2(p, q); k = (-t[1], t[0]); c_ = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); k = k if OPEN1.contains(Point(along(c_, k, .05))) else (-k[0], -k[1])
                P_, Q_ = along(p, k, -.03), along(q, k, -.03); K.face('ctr_inb', [(P_[0], 3.4, P_[1]), (Q_[0], 3.4, Q_[1]), (Q_[0], 3.93, Q_[1]), (P_[0], 3.93, P_[1])], (k[0], 0, k[1]), col=lin('#e9e4da'))
    spill(r, 1.25); OUT['gates'].append(dict(n=n, x=round(m[0], 2), z=round(m[1], 2), e=[round(e[0], 4), round(e[1], 4)], w=round(lw, 2), L=round(L, 2), out=[round(m[0] + e[0] * 3.2, 2), round(m[1] + e[1] * 3.2, 2)], b=zone[1]))
    OUT['walk'].append([[round(m[0] + e[0] * o, 2), round(m[1] + e[1] * o, 2)] for o in (3.2, 0, -3)] + [[round(p[0], 2), round(p[1], 2)] for p in inner])
GP = {1: (24.38, 214.46), 3: (71.45, 252.34), 5: (131.56, 318.77), 7: (146.33, 345.73), 2: (101.65, 234.2), 4: (149.66, 285.34), 6: (195.8, 255.05)}      # (about where each stands)
def slats(P, y1, sign=None):
    """a bare corner dressed: upright slats of wood on a dark board, a lit panel on it"""
    r = Run(P); r.strip('ctr_metal', .03, .1, .03, y1, col=BRONZE); r.strip('ctr_metal', .13, .1, .13, .28, col=DARK); n = int(r.L / .17); solid_line(r.off(.05), .2, y1)
    r.strip('ctr_metal', .14, y1 - .16, .14, y1, col=BRONZE); r.strip('ctr_metal', .03, y1 - .16, .14, y1 - .16, want=(0, -1, 0), col=BRONZE)
    for i in range(n): p, e = r.at(r.L * (i + .5) / n); K.box('ctr_wood', (p[0] + e[0] * .07, (y1 + .1) / 2, p[1] + e[1] * .07), (e[1], -e[0]), (.075, y1 - .4, .08), (.86, .72, .56), skip='y+ y-')
    if sign: p, e = r.at(r.L * .46); K.box('ctr_metal', (p[0] + e[0] * .12, 1.62, p[1] + e[1] * .12), (e[1], -e[0]), (1.06, 2.06, .1), BRONZE); SG.put(K, sign, (p[0] + e[0] * .175, 1.62, p[1] + e[1] * .175), e, .92, mat='ctr_signlit')
def outw(P, c): r = Run(P); p, e = r.at(r.L / 2); return P if (c[0] - p[0]) * e[0] + (c[1] - p[1]) * e[1] > 0 else P[::-1]
K.zone = 'AM_low'; slats(outw([(73.35, 254.3), (75.66, 252.95)], (73, 250)), BASE, 'guide'); slats(outw([(75.68, 253.0), (76.95, 254.42)], (79, 252)), BASE)
gate(1, G1, GA, 'GA1', [NW(6.3, 45), NW(6.3, 34), NW(6.3, 23), NW(6.3, 12), NW(6.3, 3)]); gate(3, G3, GA, 'GA1', [NW(24, 3), NW(18, 2.5)]); gate(5, SW, GA, 'GA5', [along((133.3, 317), d5, 9), along((133.3, 317), d5, 14.5)]); gate(7, SW, GA, 'GA7', [along((140.6, 338.9), d7, 1)])
Cc = Run(list(con.coords)); cm = lambda k: Cc.at(Cc.L * k)[0]
gate(2, OPEN1, GBp, 'GB1', [along(g2, d2, 12), (116, 230), (130, 230)]); gate(4, OPEN1, GBp, 'GB1', [(157, 274), (166, 262)]); gate(6, OPEN1, GBp, 'GB1', [(184, 253.2), (178, 251.4)])
# the way in through the clothes shop (the old "main" lobby): a board over it
K.zone = 'AM_low'; q = GM.intersection(GA); ed = max(lm(q.boundary.intersection(GA.exterior.buffer(.12))), key=lambda t: t.length); r = Run([ed.coords[0], ed.coords[-1]]); r = r if not GA.contains(Point(r.at(r.L / 2)[0][0] + r.E[0][0], r.at(r.L / 2)[0][1] + r.E[0][1])) else Run([ed.coords[-1], ed.coords[0]])
r.strip('ctr_metal', .08, 3.1, .08, BASE, col=DARK); r.strip('ctr_metal', .08, 3.1, -.1, 3.1, want=(0, -1, 0), col=DARK); SG.put(K, 's4', None, None, 4.6, bend=r, s=r.L / 2, off=.1, y=3.7, mat='ctr_signlit')

# ---- the car ramps, the pillars, the paving
def by(chain, s, o): p = chain.interpolate(s); a, b = chain.interpolate(max(0, s - .5)), chain.interpolate(min(chain.length, s + .5)); d = v2((a.x, a.y), (b.x, b.y)); return along((p.x, p.y), d, 0, (d[1], -d[0]), o), d
cA = substring(A.exterior, sA[13], sA[17]); inw = 1 if A.contains(Point(by(cA, 10, 1)[0])) else -1
T1 = trench(by(cA, 7, 2.6 * inw)[0], by(cA, 30, 2.6 * inw)[0], 3.3, 'AN_low')
cB = substring(B.exterior, sB[14], sB[21]); inw = 1 if B.contains(Point(by(cB, 6, 1)[0])) else -1
T2 = trench(by(cB, 2.5, 3.0 * inw)[0], by(cB, 17.5, 2.7 * inw)[0], 3.2, 'BS_low')
OUT['trench'] = [list(map(list, T1.exterior.coords[:4])), list(map(list, T2.exterior.coords[:4]))]
# (the plain sides' wall stands further out than the shops' line; one on that line too, so that no gap at a corner shows the hollow inside)
for l, r in GL:
    if l not in PLAIN: continue
    K.zone = l[0] + 'S_low'
    for q in lines(LineString(r.P).difference(unary_union([block] + [Point(g_['x'], g_['z']).buffer(3.6) for g_ in OUT['gates']] + [Polygon(t).buffer(1.5) for t in OUT['trench']]))):
        if q.length > .3: Run(list(q.coords)).strip('ctr_stone', 0, 0, 0, BASE)
def pillar(p, d, a, b, h, mat='ctr_stone', zone='AN_low', rot=False):
    K.zone = zone; K.box(mat, P3(p, h / 2), d, (a, h, b), (.95, .94, .92), skip='y+ y-'); n = (d[1], -d[0]); solid([along(p, d, s * a / 2, n, t * b / 2) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], h)
s = 2
while s < cA.length - 6: p, d = by(cA, s, .55 * (1 if A.contains(Point(by(cA, 10, 1)[0])) else -1)); pillar(p, d, .9, .6, BASE); s += 7.6
ic = 1 if B.contains(Point(by(cB, 6, 1)[0])) else -1
for s in (1.5, 9.5, cB.length - 3): p, d = by(cB, s, .7 * ic); pillar(p, d, .8, .8, BASE, zone='BS_low')
for (p, q), h, z in ((((76.9, 245.1), (102.0, 226.0)), BASE, 'BR1'), (((83.2, 255.4), (105.5, 237.4)), BASE, 'BR1'), (((121.4, 304.2), (141.9, 288.6)), YB2, 'BR2'), (((130.9, 314.4), (151.0, 298.5)), YB2, 'BR2')):
    d = v2(p, q); L = min(math.dist(p, q), R1.distance(Point(0, 0)) and 27); inn = R1.centroid if z == 'BR1' else R2.centroid; n = (d[1], -d[0]); n = n if (inn.x - p[0]) * n[0] + (inn.y - p[1]) * n[1] > 0 else (-n[0], -n[1])
    bl = LineString([p, q]); on = R1 if z == 'BR1' else R2; end = {'BR1': lambda t: t, 'BR2': lambda t: t}[z]
    for t in (2.0, (24.0 if z == 'BR1' else 24.3)):
        c = along(p, d, t, n, .95)
        if unary_union([A, B]).buffer(.4).contains(Point(c)): c = along(p, d, t - 2.2 if t > 5 else t + 1.2, n, .95)
        pillar(c, d, .85, 1.5, h, zone=z)
# the street's own curbs, from the game's roads (tools/tlv/center_road.py widened the sidewalks): each with the Center on its right
RD = [e for e in json.load(open(os.path.join(CITY, 'tlv', 'roads.json.txt')))['edges'] if e.get('ctr')]
def curb(a, b): e = next(e for e in RD if math.dist([v / 10 for v in e['p'][0]], a) < 3 and math.dist([v / 10 for v in e['p'][-1]], b) < 3); return LineString([(x / 10, z / 10) for x, z in e['p']]), max(1, e.get('lf', 0) + e.get('lb', 0)) * e['lw'] / 2
CURBS = {'A': curb((58, 190), (164, 332)), 'B': curb((168, 324), (69, 194)), 'BK': curb((209, 242), (168, 324)), 'AK': curb((164, 332), (117, 413))}
SPAN = {'A': (20.6, 166.2), 'B': (12.6, 156.2), 'BK': (4, 80.2), 'AK': (12.6, 62)}          # (clear of the crossings and their ramps)
def cl(n, o, a=None, b=None):
    """the line o metres in from curb n, from a to b along its street"""
    ln, h = CURBS[n]; a, b = a if a is not None else SPAN[n][0], b if b is not None else SPAN[n][1]; r = Run(list(ln.coords)); r = r.sub(a, b); s = 1 if r.E[0][0] * 0 == 0 else 1
    q = r.off(1.0); d = v2(r.P[0], r.P[1]); s = 1 if (q[0][0] - r.P[0][0]) * -d[1] + (q[0][1] - r.P[0][1]) * d[0] > 0 else -1; return r.off(s * (h + o))
def cp(n, s, o): ln, h = CURBS[n]; p = ln.interpolate(s); a, b = ln.interpolate(max(0, s - .6)), ln.interpolate(s + .6); d = v2((a.x, a.y), (b.x, b.y)); return along((p.x, p.y), d, 0, (-d[1], d[0]), h + o), d, (d[1], -d[0])      # (a place o in from curb n: the point, along the street, towards the road)
# one paving from the walls to the curb, the city's own paving stones, laid square to the street
solidU = unary_union([GA, GBp, T1, T2]); arc = U.difference(solidU).intersection(unary_union([A, B]).buffer(.05))
strip = unary_union([Polygon(cl(n, .22) + cl(n, 13)[::-1]).buffer(0) for n in CURBS]).intersection(unary_union([A, B]).buffer(9.5)).difference(unary_union([Polygon(cl(n, .22, 0, CURBS[n][0].length) + cl(n, -9, 0, CURBS[n][0].length)[::-1]).buffer(0) for n in CURBS]))
strip = unary_union([strip, U.intersection(unary_union([A, B]).buffer(1.2)).difference(unary_union([q for q in polys(br)]).buffer(-1.3)).difference(unary_union([A, B]))]).difference(unary_union([solidU, arc])).buffer(-.03).buffer(.03)
K.zone = 'PAVE'; flat('ctr_pave', arc, GY, True); WD = v2((100, 260), (147, 312))
for q in polys(strip):
    if q.area < .3: continue
    for t in constrained_delaunay_triangles(set_precision(q.simplify(.01), .001)).geoms: c = list(t.exterior.coords)[:3]; K.face('ctr_walk', [P3(p, GY + .006) for p in c], (0, 1, 0), uv=[((p[0] * -WD[1] + p[1] * WD[0]) / 6, (p[0] * WD[0] + p[1] * WD[1]) / 6) for p in c])
for q in polys(unary_union([arc, strip]).buffer(.02).buffer(-.02)):
    if q.area > 3: gyadd(q, GY)
# lights set in the ceilings one walks under
for q, y, z in ((darkS, BASE - .03, 'AN_low'), (sA_, BASE - .01, 'AS_low'), (sB_, BASE - .01, 'BS_low')):
    K.zone = z; x0, z0, x1, z1 = q.bounds; a = x0
    while a < x1:
        b = z0
        while b < z1:
            if q.contains(Point(a, b).buffer(.7)): K.lathe('ctr_lamp', a, b, [(.13, y), (.0001, y - .005)], 8, (1, .93, .82)); OUT['lamps'].append([round(a, 1), round(b, 1), y])
            b += 4.2
        a += 4.2

# ---- the old model's walls that stay (dz.json's "foot"): the inside's own; those of the old outside go, and thin walls close what they closed
DZ = json.load(open(os.path.join(CITY, 'tlv', 'dz.json.txt'))); keep = []; dl = substring(A.exterior, sA[13], sA[24]); SE = Run([(121, 319.4), (103, 336.6)])
for i, f in enumerate(DZ['foot']):
    if DZ['y0'][i] >= 1: keep.append(i); continue
    q = Polygon(f); c = q.centroid; p = (c.x, c.y); v = (p[0] - na[0]) * nn[0] + (p[1] - na[1]) * nn[1]; se = (p[0] - 121) * .69 + (p[1] - 319.4) * .724
    if not A.contains(c) or v > .6 or (se > 0 and q.area > 1.2 and p[0] > 104) or (dl.distance(c) < 4.7 and q.area > 3 and math.dist(p, (97, 287)) > 7): continue
    keep.append(i)
OUT['keep'] = keep; hu = unary_union([LineString([along(h[:2], h[2:4], -h[4]), along(h[:2], h[2:4], h[4])]).buffer(.8, cap_style='flat') for h in OUT['holes']])
for L in ([(41, 275), na, nb, (75.5, 253.4)], [(119.2, 321.2), CORM[0]], [(103.5, 336.2), CORM[1]], [(75.6, 253.4), (78.4, 257.7), (84.8, 267.4), (91.3, 276.8), (94.9, 281.2)], [(112.7, 302.8), (116.9, 307.3), (124.9, 316.2), (119.2, 321.2)]):
    for q in lines(LineString(L).difference(hu)): solid_line(list(q.coords), .25, 23)
print('kept', len(keep), 'of', len(DZ['foot']))

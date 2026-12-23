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
    K.face('ctr_in', [q(L - .05, -h + .3, y1), q(L - .05, h - .3, y1), q(L - .05, h - .3, GY - .45), q(L - .05, -h + .3, GY - .45)], (-d[0], 0, -d[1]), col=lin('#2a2422'))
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


def goods(run, D, y0=.6, seed=0):
    """what stands in a window: figures in clothes, shelves of things, tables, on the inner side of the wall"""
    s = .75; kind = seed % 4
    while s < run.L - .6:
        p, e = run.at(s); d = (e[1], -e[0]); o = -rnd.uniform(.5, max(.55, min(D - .5, 1.0))); c = (p[0] + e[0] * o, p[1] + e[1] * o); at = lambda u, y, v=0: (c[0] + d[0] * u + e[0] * v, y, c[1] + d[1] * u + e[1] * v)
        if kind in (0, 1) and rnd.random() < .75:      # a figure in clothes
            c1, c2 = rnd.choice(CLOTH), rnd.choice(CLOTH); sk = lin('#e3ddd2'); a = rnd.uniform(-.06, .06)
            for q in (-.085, .085): K.tube('ctr_in', at(q, y0), at(q, y0 + .82), .055, c2, 6, .085)
            K.lathe('ctr_in', c[0], c[1], [(.16, y0 + .78), (.17, y0 + .95), (.135, y0 + 1.1), (.18, y0 + 1.36), (.15, y0 + 1.45), (.05, y0 + 1.5), (.05, y0 + 1.56)], 9, c1)
            for q in (-1, 1): K.tube('ctr_in', at(.19 * q, y0 + 1.4), at((.24 + a) * q, y0 + .92, .06), .05, c1, 5, .035)
            K.lathe('ctr_in', c[0], c[1], [(.02, y0 + 1.53), (.075, y0 + 1.58), (.09, y0 + 1.67), (.07, y0 + 1.76), (.01, y0 + 1.8)], 8, sk); s += rnd.uniform(.75, 1.3)
        elif kind == 2 or rnd.random() < .5:            # a low table with things on it
            K.box('ctr_in', at(0, y0 + .25), d, (1.0, .5, .55), g(WOOD, 1.1), skip='y-')
            for k in range(5): h = rnd.uniform(.1, .32); K.box('ctr_in', at(-.4 + k * .2, y0 + .5 + h / 2, rnd.uniform(-.12, .12)), d, (.15, h, .14), g(rnd.choice(CLOTH), 1.3), skip='y-')
            s += rnd.uniform(1.2, 1.6)
        else:                                          # a stand of shelves
            for k in range(4):
                K.box('ctr_in', at(0, y0 + .3 + k * .42, -.2), d, (.95, .03, .32), WHITE)
                for m in range(6): h = rnd.uniform(.12, .3); K.box('ctr_in', at(-.39 + m * .155, y0 + .315 + k * .42 + h / 2, -.2), d, (.12, h, .16), g(rnd.choice(CLOTH), 1.2), skip='y-')
            for q in (-.48, .48): K.box('ctr_in', at(q, y0 + .85, -.2), d, (.03, 1.7, .32), WHITE)
            s += rnd.uniform(1.15, 1.6)


nfr = [0]
def front(run, D=2.2, inside=False, y1=BASE, name=None):
    """a shop window along a wall: a low plinth, tall panes in dark posts, a dark board with the sign over it, and the lit room behind"""
    i = nfr[0]; nfr[0] += 1; nm = name or f's{i % 18}'; dark = i % 5 != 3; fr = DARK if dark else STEEL; yb = 3.35 if not inside else 2.95; yp = .5; n = max(1, round(run.L / 1.7)); r = run.cut([run.L * k / n for k in range(1, n)])
    r.strip('ctr_paint', .03, 0, .03, yp, col=lin('#3b3936') if dark else lin('#a39a8c')); r.strip('ctr_paint', .03, yp, -.12, yp, want=(0, 1, 0), col=lin('#5b5854'))
    r.strip('ctr_glass', -.05, yp, -.05, yb); r.strip('ctr_metal', .08, yb, .08, y1, col=DARK if dark else lin('#e6e3dc')); r.strip('ctr_metal', .08, yb, -.1, yb, want=(0, -1, 0), col=DARK)
    if y1 < BASE and not inside: r.strip('ctr_metal', .08, y1, 0, y1, want=(0, 1, 0), col=DARK)
    for k in range(len(r.P)):
        if 0 < k < len(r.P) - 1 and r.E[k][0] * r.E[k - 1][0] + r.E[k][1] * r.E[k - 1][1] > .9999 and min(abs(r.S[k] - run.L * m / n) for m in range(n + 1)) > .02: continue
        p, e = r.P[k], r.E[min(k, len(r.E) - 1)]; K.box('ctr_metal', (p[0] - e[0] * .04, (yp + yb) / 2, p[1] - e[1] * .04), (e[1], -e[0]), (.07 if 0 < k < len(r.P) - 1 else .16, yb - yp, .1), fr, skip='y+ y-')
    # the room behind: floor, back, ends, ceiling, its lights
    B_ = r.off(-D); F_ = r.off(-.1); tint = [lin(c) for c in ('#e9e1d2', '#d9cdb8', '#cfd3d2', '#e4d9cf', '#bfae98', '#ddd8d0')][i % 6]; tint = lin('#4a4540') if K.zone == 'AS_low' and A.exterior.project(Point(run.P[0])) > sA[24] - 8 else tint
    for k in range(len(B_) - 1):
        a, b, f1, f0 = B_[k], B_[k + 1], F_[k + 1], F_[k]; e = r.E[k]; lo, hi = g(tint, .62), g(tint, 1.0)
        K.face('ctr_in', [P3(a, yp), P3(b, yp), P3(b, yb), P3(a, yb)], (e[0], 0, e[1]), col=[lo, lo, hi, hi]); K.face('ctr_in', [P3(a, yp), P3(b, yp), P3(f1, yp), P3(f0, yp)], (0, 1, 0), col=g(WOOD, 1.1)); K.face('ctr_in', [P3(a, yb), P3(b, yb), P3(f1, yb), P3(f0, yb)], (0, -1, 0), col=g(tint, .8))
        m = ((a[0] * .4 + b[0] * .4 + f1[0] * .1 + f0[0] * .1), (a[1] * .4 + b[1] * .4 + f1[1] * .1 + f0[1] * .1)); K.box('ctr_in', P3(m, yb - .03), v2(a, b), (math.dist(a, b) * .7, .04, .14), (1, 1, 1), skip='y+')
    for k, e in ((0, 1), (-1, -1)): d = v2(B_[0], B_[1]) if k == 0 else v2(B_[-1], B_[-2]); K.face('ctr_in', [P3(B_[k], yp), P3(F_[k], yp), P3(F_[k], yb), P3(B_[k], yb)], (d[0], 0, d[1]), col=g(tint, .7))
    goods(r, D, yp, i)
    if not inside: spill(r, .75)
    if rnd.random() < .45 and r.L > 3: (x, z), e = r.at(r.L * rnd.choice((.2, .8))); SG.put(K, rnd.choice(('sale', 'new', 'p50')), (x - e[0] * .09, 1.55, z - e[1] * .09), e, .85)
    wd = min(4.6 if not inside else 3.4, r.L * .8); hh = wd * 92 / 500; top_ = min(y1, 4.3)
    if hh > (top_ - yb) * .86: wd *= (top_ - yb) * .86 / hh
    SG.put(K, nm, None, None, wd, bend=r, s=r.L / 2, off=.1, y=(yb + top_) / 2, mat='ctr_signlit'); solid_line(r.off(-.12), .3, 4.0)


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


# ---- the real shops one walks into, in B's fronts and in A's northern arcade (types of make_street_shops.py)
TYPES = [101, 111, 104, 112, 109, 113, 102, 111, 110, 107, 106, 112, 103, 113, 108, 105, 111, 104]; NAMES = {101: ['פיצוציית הגשר', 'קיוסק הסנטר'], 102: ['בר מיצים הדר'], 103: ['פלאפל הצומת'], 104: ['מאפיית הגשר', 'לחם הסנטר'], 105: ['אופני הסנטר'], 106: ['פרחי הגשר'], 107: ['מספרת הסנטר'], 108: ['מינימרקט הסנטר'], 109: ['גלידת הסנטר'], 110: ['ספרי הסנטר'], 111: ['חוט לבן', 'קולקציית תמר', 'אריג העיר', 'בגדי הגשר'], 112: ['נעלי הסנטר', 'סוליה רכה', 'שרוך כפול'], 113: ['בית מרקחת הגשר', 'פארם הצומת']}
WID = {101: 6, 102: 6, 103: 6.5, 104: 6, 105: 6.5, 106: 6, 107: 6, 108: 6.5, 109: 6, 110: 6.5, 111: 6.5, 112: 6.5, 113: 6.5}; boxes = []; galU = unary_union(GALA + [GB_]).buffer(.35); used = {}
def shops(run, lab, nmax=99, ok=None):
    free = [q for q in lines(LineString(run.P).difference(galU)) if q.length > 7.1]
    for q in free:
        r = Run(list(q.coords)); n = min(nmax, int((r.L - .3) / 7.0)); gap = (r.L - n * 7.0) / 2
        for k in range(n):
            a, b = r.at(gap + k * 7.0 + .25)[0], r.at(gap + k * 7.0 + 6.75)[0]; o = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); d = v2(a, b); f = (d[1], -d[0]); t = TYPES[len(OUT['shops']) % len(TYPES)]
            bx = rect(o, f, 8.7, -WID[t] / 2 - .2, WID[t] / 2 + .2, back=.9)
            if bx.intersects(unary_union([galU] + boxes)) or not (GA if lab[0] == 'A' else GBp).buffer(1).contains(rect(o, f, 8.7, -3.4, 3.4)): continue
            boxes.append(bx); u = used[t] = used.get(t, -1) + 1; OUT['shops'].append(dict(id=900 + len(OUT['shops']), t=t, o=[round(v, 3) for v in o], f=[round(v, 5) for v in f], host='ctr', gap=.1, he=NAMES[t][u % len(NAMES[t])], c=len(OUT['shops']) * 3 % 16, st='דיזנגוף סנטר'))


GL = []
for Q, only in ((GA, 'A'), (GBp, 'B')):
    for ring in rings_of(Q):
        for l, r in runs(ring, lambda p: label(p, only)): GL.append((l, r))
for l, r in GL:
    if l in ('B_dm', 'B_kg', 'B_dn'): shops(r, l)
    elif l == 'A_dn': shops(r, l, 3)
block = unary_union(GALA + [GB_] + boxes)
for l, r in GL:
    if l in PLAIN: continue
    K.zone = {'A_nc': 'AN', 'A_dn': 'AN', 'A_dm': 'AM', 'A_ds': 'AS', 'A_c': 'AS', 'A_kg': 'AS', 'B_kg': 'BE', 'B_c': 'BS', 'B_pl': 'BS', 'B_dm': 'BW', 'B_dn': 'BW'}[l] + '_low'
    for q in lines(LineString(r.P).difference(block)):
        if q.length < 2.3: x = Run(list(q.coords)); x.strip('ctr_stone', 0, 0, 0, BASE); solid_line(x.off(-.15)); continue
        for x in split(list(q.coords), 6.4): front(x, 2.2 if l != 'A_dm' else 2.4, y1=4.02 if l in ('A_c', 'A_nc') else BASE, name={'A_c': 'fashb'}.get(l) if False else None)
# (over each of those shops, the board up to the wall above; between them the piers)
for s in OUT['shops']:
    o, f, t = s['o'], s['f'], s['t']; d = (-f[1], f[0]); e = (-f[0], -f[1]); K.zone = 'AN_low' if A.buffer(1).contains(Point(o)) else ('BE_low' if label(o, 'B') == 'B_kg' else 'BW_low'); a, b = along(o, (e[1], -e[0]), -WID[t] / 2 - .25), along(o, (e[1], -e[0]), WID[t] / 2 + .25); r = Run([a, b]); r.strip('ctr_paint', .02, 3.86, .02, BASE, col=SOFF); r.strip('ctr_paint', .02, 3.86, -.3, 3.86, want=(0, -1, 0), col=SOFF)

# ---- the passages behind the gates
def passage(Q, G_, zone, doors=()):
    K.zone = zone; Q = Q.intersection(G_)
    holes = [LineString([along(h[:2], h[2:4], -h[4] - .1), along(h[:2], h[2:4], h[4] + .1)]).buffer(1.0) for h in OUT['holes']] + [Point(99.2, 285.6).buffer(3.9)]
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
                    if x.L > 3 and G_.buffer(-.2).contains(bk) and not bk.buffer(-.1).intersects(unary_union([block, core.buffer(-2) if zone[1] == 'A' else Point(0, 0)])): front(x, 1.3, True, 3.92)
                    else:
                        x.strip('ctr_in', 0, 0, 0, .3, col=lin('#6b625a')); x.strip('ctr_in', 0, .3, 0, 3.92, col=lin('#e6dfd2')); solid_line(x.off(-.12), .25, 3.9)
                        if x.L > 2.5: (px, pz), e = x.at(x.L / 2); SG.put(K, rnd.choice(('new', 'sale')), (px + e[0] * .04, 1.75, pz + e[1] * .04), e, 1.2, mat='ctr_signlit')
        mrr = q.minimum_rotated_rectangle.exterior.coords; dl = max((v2(a, b) + (math.dist(a, b),) for a, b in zip(mrr, mrr[1:])), key=lambda t: t[2]); c = q.centroid.coords[0]; n = (dl[1], -dl[0])
        for i in range(-30, 31):
            for j in (-2, -1, 0, 1, 2):
                p = along(c, dl[:2], i * 3.0, n, j * 2.6)
                if q.buffer(-1.0).contains(Point(p)): K.box('ctr_lamp', P3(p, 3.9), dl[:2], (1.2, .05, .3), (1, .95, .85), skip='y+')
for Q, z in ((unary_union([G3, G1]), 'GA1'), (G5, 'GA5'), (G7, 'GA7'), (GM, 'GAM')): passage(Q, GA, z)
passage(GB_, GBp, 'GBB')
K.zone = 'GA7'; e0, e1 = (145.2, 334.97), (145.2, 339.76); r = Run([e0, e1]) if Run([e0, e1]).E[0][0] < 0 else Run([e1, e0]); r.strip('ctr_in', 0, 0, 0, 4.2, col=lin('#dcd3c4')); (x, z), e = r.at(r.L / 2); SG.put(K, 'new', (x + e[0] * .04, 1.9, z + e[1] * .04), e, 1.9, mat='ctr_signlit'); solid_line([e0, e1], .3, 4.5)

# ---- the gates
def gate(n, Q, G_, zone, inner):
    q = Q.intersection(G_); ed = max(lm(q.boundary.intersection(G_.exterior.buffer(.12))) or [None], key=lambda t: t.length)
    a, b = ed.coords[0], ed.coords[-1]; r = Run([a, b]); m, e = r.at(r.L / 2)
    if G_.contains(Point(m[0] + e[0] * .6, m[1] + e[1] * .6)): r = Run([b, a]); m, e = r.at(r.L / 2)
    K.zone = zone; d = (e[1], -e[0]); L = r.L; lw = min(1.25, L / 4.2); yh = 2.72; at = lambda u, y, o=0: (m[0] + d[0] * u + e[0] * o, y, m[1] + d[1] * u + e[1] * o)
    r.strip('ctr_metal', .14, yh, .14, BASE, col=lin('#c9ccce')); r.strip('ctr_metal', .14, yh, -.16, yh, want=(0, -1, 0), col=STEEL); r.strip('ctr_metal', -.16, yh, -.16, 3.92, want=(-e[0], 0, -e[1]), col=lin('#b9bcbe'))
    SG.put(K, f'g{n}', at(0, 3.52, .17), e, 1.12, mat='ctr_signlit')
    for u in (-L / 2 + .09, L / 2 - .09, -2 * lw - .05, 2 * lw + .05): K.box('ctr_metal', at(u, yh / 2 + .05), d, (.12, yh, .16), STEEL)
    for s in (-1, 1):
        u0, u1 = lw, L / 2 - .1; c = (u0 + u1) / 2 * s; w_ = u1 - u0
        K.face('ctr_glass', [at(c - w_ / 2, .15), at(c + w_ / 2, .15), at(c + w_ / 2, yh), at(c - w_ / 2, yh)], (e[0], 0, e[1])); K.box('ctr_metal', at(c, .2), d, (w_, .12, .08), STEEL); K.box('ctr_metal', at(c, 1.05), d, (w_, .05, .05), STEEL)
        solid([along(m, d, c - w_ / 2, e, .1), along(m, d, c + w_ / 2, e, .1), along(m, d, c + w_ / 2, e, -.1), along(m, d, c - w_ / 2, e, -.1)], 3)
        K.zone = f'LEAF{n}{"L" if s < 0 else "R"}'; c = s * lw / 2
        K.face('ctr_glass', [at(c - lw / 2, .17, -.1), at(c + lw / 2, .17, -.1), at(c + lw / 2, yh, -.1), at(c - lw / 2, yh, -.1)], (e[0], 0, e[1]))
        for u in (c - lw / 2 + .03, c + lw / 2 - .03): K.box('ctr_metal', at(u, (yh + .15) / 2, -.1), d, (.06, yh - .15, .05), STEEL)
        for y in (.2, yh - .05): K.box('ctr_metal', at(c, y, -.1), d, (lw, .09, .05), STEEL)
        K.box('ctr_metal', at(s * .1, 1.1, -.04), d, (.03, .5, .04), DARK); K.zone = zone
    K.box('ctr_metal', at(0, yh + .06, .22), d, (.3, .09, .12), DARK2)          # (the sensor over the doors)
    K.box('ctr_cloth', at(0, .165, 1.0), d, (2 * lw + .4, .02, 1.3), lin('#2c2b2a'), skip='y-')
    # the queue rail and the guard's stool by it
    for u in (-2 * lw - .1, -lw * .95):
        if n in (3, 4, 5, 7):
            for v in (.5, 2.0): K.tube('ctr_metal', at(u, .15, v), at(u, 1.1, v), .028, STEEL, 8)
            for y in (.45, .78, 1.1): K.tube('ctr_metal', at(u, y, .5), at(u, y, 2.0), .024, STEEL, 6)
            solid([along(m, d, u - .05, e, .45), along(m, d, u + .05, e, .45), along(m, d, u + .05, e, 2.05), along(m, d, u - .05, e, 2.05)], 1.1)
    spill(r, 1.25); OUT['gates'].append(dict(n=n, x=round(m[0], 2), z=round(m[1], 2), e=[round(e[0], 4), round(e[1], 4)], w=round(lw, 2), out=[round(m[0] + e[0] * 3.2, 2), round(m[1] + e[1] * 3.2, 2)], b=zone[1]))
    OUT['walk'].append([[round(m[0] + e[0] * o, 2), round(m[1] + e[1] * o, 2)] for o in (3.2, 0, -3)] + [[round(p[0], 2), round(p[1], 2)] for p in inner])
gate(1, G1, GA, 'GA1', [NW(6.3, 45), NW(6.3, 34), NW(6.3, 23), NW(6.3, 12), NW(6.3, 3)]); gate(3, G3, GA, 'GA1', [NW(24, 3), NW(18, 2.5)]); gate(5, G5, GA, 'GA5', [along((133.3, 317), d5, 9), along((133.3, 317), d5, 14.5)]); gate(7, G7, GA, 'GA7', [along((140.6, 338.9), d7, 1)])
Cc = Run(list(con.coords)); cm = lambda k: Cc.at(Cc.L * k)[0]
gate(2, G2, GBp, 'GBB', [along(g2, d2, 12), cm(.93), cm(.75), cm(.5)]); gate(4, G4, GBp, 'GBB', [along(g4, d4, 11), cm(.1), cm(.25), cm(.5)]); gate(6, G6, GBp, 'GBB', [along(g6, d6, 18), along(g6, d6, 32), along(g6, d6, 46)])
OUT['walk'][-1].append([round(v, 2) for v in cm(.5)])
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
def pillar(p, d, a, b, h, mat='ctr_stone', zone='AN_low', rot=False):
    K.zone = zone; K.box(mat, P3(p, h / 2), d, (a, h, b), (.95, .94, .92), skip='y+ y-'); n = (d[1], -d[0]); solid([along(p, d, s * a / 2, n, t * b / 2) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], h)
s = 2
while s < cA.length - 6: p, d = by(cA, s, .55 * (1 if A.contains(Point(by(cA, 10, 1)[0])) else -1)); pillar(p, d, .9, .6, BASE); s += 7.6
ic = 1 if B.contains(Point(by(cB, 6, 1)[0])) else -1
for s in (1.5, 9.5, cB.length - 3): p, d = by(cB, s, .7 * ic); pillar(p, d, .8, .8, BASE, zone='BS_low')
for (p, q), h, z in ((((76.9, 245.1), (102.0, 226.0)), BASE, 'BR1'), (((83.2, 255.4), (105.5, 237.4)), BASE, 'BR1'), (((121.4, 304.2), (141.9, 288.6)), 5.3, 'BR2'), (((130.9, 314.4), (151.0, 298.5)), 5.3, 'BR2')):
    d = v2(p, q); L = min(math.dist(p, q), R1.distance(Point(0, 0)) and 27); inn = R1.centroid if z == 'BR1' else R2.centroid; n = (d[1], -d[0]); n = n if (inn.x - p[0]) * n[0] + (inn.y - p[1]) * n[1] > 0 else (-n[0], -n[1])
    bl = LineString([p, q]); on = R1 if z == 'BR1' else R2; end = {'BR1': lambda t: t, 'BR2': lambda t: t}[z]
    for t in (2.0, (24.0 if z == 'BR1' else 24.3)):
        c = along(p, d, t, n, .95)
        if unary_union([A, B]).buffer(.4).contains(Point(c)): c = along(p, d, t - 2.2 if t > 5 else t + 1.2, n, .95)
        pillar(c, d, .85, 1.5, h, zone=z)
pave = U.difference(unary_union([GA, GBp, T1, T2])).intersection(unary_union([A, B]).buffer(1.2)).difference(unary_union([q for q in polys(br)]).buffer(-1.3))
K.zone = 'PAVE'; flat('ctr_pave', pave, GY, True)
for q in polys(U.difference(unary_union([GA, GBp])).intersection(unary_union([A, B]).buffer(1.2)).buffer(-.02).buffer(.02)):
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
for L in ([(41, 275), na, nb, (75.5, 253.4)], [(119.2, 321.2), (113.7, 326.7), (146.4, 335.3)], [(103.5, 336.2), (109, 331.1), (147, 340.2)], [(75.6, 253.4), (78.4, 257.7), (84.8, 267.4), (91.3, 276.8), (94.9, 281.2)], [(112.7, 302.8), (116.9, 307.3), (124.9, 316.2), (119.2, 321.2)]):
    for q in lines(LineString(L).difference(hu)): solid_line(list(q.coords), .25, 23)
print('kept', len(keep), 'of', len(DZ['foot']))

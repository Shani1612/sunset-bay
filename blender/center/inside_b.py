# building B's inside, three floors round their void (run by make_outside.py after street.py, in its names). Everything of an
# upper floor is made as on the ground one and lifted by K.dy
TILE = 'ctr_tile'; IN = 'ctr_inb'; CEIL = lin('#efe8dc'); BAND = lin('#e9e4da'); INOX = lin('#b9bdc0'); GLS = lin('#dfeff0')
STO = [dict(z='GB1', o=OPEN1, v=None, up=V2, y=GYF, c=3.92, yb=2.95), dict(z='GB2', o=OPEN2, v=V2, up=V3, y=5.12, c=3.78, yb=2.9), dict(z='GB3', o=OPEN3, v=V3, up=V3.difference(NV.buffer(.1)), y=10.12, c=3.02, yb=2.5)]
OUT['lv'] = []; OUT['ramps'] = []; rail_gaps = {1: [], 2: []}; keepoff = {0: [], 1: [], 2: []}
def rnd2(P): return [[round(x, 2), round(z, 2)] for x, z in P]
def clad(x, h):
    """a plain wall: a dark foot, tall boards of wood between thin dark joints, a pale band with a line of light over them"""
    n = max(1, round(x.L / 1.1)); q = x.cut([x.L * i / n for i in range(1, n)]); q.strip(IN, .03, 0, .03, .16, col=lin('#3a3632')); q.strip('ctr_wood', .02, .16, .02, h - .72, col=(.97, .93, .88)); q.strip(IN, .02, h - .66, .02, h, col=BAND); q.strip('ctr_lamp', .02, h - .72, .02, h - .66, col=(1, .88, .68))
    for i in range(1, n): (px, pz), e = x.at(x.L * i / n); K.box(IN, (px + e[0] * .02, (h - .56) / 2, pz + e[1] * .02), (e[1], -e[0]), (.025, h - .88, .02), lin('#2c2723'), skip='y+ y-')
def level(poly, y):
    for q in polys(poly):
        if q.area > .2: OUT['lv'].append(dict(y=round(y, 2), ring=rnd2(q.simplify(.03).exterior.coords[:-1]), holes=[rnd2(h.coords[:-1]) for h in q.simplify(.03).interiors if Polygon(h).area > .1]))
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
            u, v = P3(along(a, n, s * W_ / 2), ya), P3(along(b, n, s * W_ / 2), ya + N * rise); m = lambda q, h: (q[0], q[1] + h, q[2])
            K.face(IN, [m(u, -.28), m(v, -.28), m(v, .1), m(u, .1)], (n[0] * s, 0, n[1] * s), col=BAND); K.face(IN, [m(u, -.28), m(v, -.28), m(v, .1), m(u, .1)], (-n[0] * s, 0, -n[1] * s), col=g(BAND, .8))
            K.face('ctr_glass', [m(u, .14), m(v, .14), m(v, .95), m(u, .95)], (n[0] * s, 0, n[1] * s)); K.tube('ctr_metal', m(u, 1.0), m(v, 1.0), .028, INOX, 8)
            for i in range(5): t = i / 4; q = tuple(u[j] + (v[j] - u[j]) * t for j in range(3)); K.tube('ctr_metal', m(q, .05), m(q, 1.0), .02, INOX, 6)
            for i in range(3): A_, B__ = along((u[0], u[2]), d, sg * L * i / 3), along((u[0], u[2]), d, sg * L * (i + 1) / 3); ya_, yb_ = ya + N * rise * i / 3, ya + N * rise * (i + 1) / 3; solid_line([A_, B__], .1, yb_ + 1.0, ya_ - .3)
        K.face(IN, [P3(along(a, n, -W_ / 2), ya - .28), P3(along(b, n, -W_ / 2), ya + N * rise - .28), P3(along(b, n, W_ / 2), ya + N * rise - .28), P3(along(a, n, W_ / 2), ya - .28)], (0, -1, 0), col=g(CEIL, .8))
    c = along(p, d, L + .7); q = [along(c, d, s * .72, n, t * 1.56) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    K.box('ctr_tile', P3(c, ym - .03), n, (3.12, .06, 1.44), (.92, .9, .86)); K.box(IN, P3(c, ym - .17), n, (3.1, .22, 1.42), BAND); level(Polygon(q), ym); P = [q[0], q[1], q[2], q[3]]
    for a, b in zip(P, P[1:]):
        K.face('ctr_glass', [P3(a, ym + .1), P3(b, ym + .1), P3(b, ym + .95), P3(a, ym + .95)], (d[0], 0, d[1])); K.tube('ctr_metal', P3(a, ym + 1.0), P3(b, ym + 1.0), .028, INOX, 8); solid_line([a, b], .1, ym + 1.05, ym - .2)
        for q_ in (a, b): K.tube('ctr_metal', P3(q_, ym), P3(q_, ym + 1.0), .024, INOX, 6)
    foot = Polygon([along(p, d, s, n, t) for s, t in ((-.9, -1.7), (L + 1.6, -1.7), (L + 1.6, 1.7), (-.9, 1.7))]); keepoff[k].append(foot); keepoff[k + 1].append(foot); rail_gaps[k + 1].append(Polygon([along(p, d, s, n, t) for s, t in ((-1.2, -1.62), (.6, -1.62), (.6, 1.62), (-1.2, 1.62))]))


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
K.zone = 'GB2'
for k in (0, 1): stairs(pp(1060, 260), v2(pp(1066, 272), (pp(1066, 272)[0] - (pp(1066, 272)[1] - pp(1054, 247)[1]), pp(1066, 272)[1] + (pp(1066, 272)[0] - pp(1054, 247)[0]))), k); stairs(pp(746, 159), (0, -1), k)
escalator(pp(1096, 284), pp(1080, 342), 0); escalator(pp(1057, 342), pp(1078, 276), 1)
# the glass lift
lx, lz = pp(870.5, 249.5); rail_gaps[1].append(Point(lx, lz + .9).buffer(.95)); rail_gaps[2].append(Point(lx, lz + .9).buffer(.95))
K.dy = 0; K.zone = 'GB2'; K.lathe('ctr_glass', lx, lz, [(1.2, .15), (1.2, 12.9)], 16); solid([(lx + 1.25 * math.cos(t * math.pi / 5), lz + 1.25 * math.sin(t * math.pi / 5)) for t in range(10)], 14)
for y in [.2] + [1.8 + 1.62 * i for i in range(7)]: K.lathe('ctr_metal', lx, lz, [(1.23, y), (1.26, y + .05), (1.23, y + .1)], 16, INOX)
for t in range(6): a = t * math.pi / 3 + .52; K.tube('ctr_metal', (lx + 1.22 * math.cos(a), .14, lz + 1.22 * math.sin(a)), (lx + 1.22 * math.cos(a), 13, lz + 1.22 * math.sin(a)), .045, INOX, 6)
for y in (5.12,): K.lathe('ctr_metal', lx, lz, [(.0001, y - .1), (1.1, y - .1), (1.1, y + .02), (.0001, y + .02)], 16, lin('#6d7174')); K.lathe('ctr_glass', lx, lz, [(1.08, y), (1.08, y + 2.2)], 16); K.lathe('ctr_metal', lx, lz, [(1.1, y + 2.2), (1.1, y + 2.4), (.4, y + 2.6), (.0001, y + 2.6)], 16, lin('#d9dcde')); K.lathe('ctr_lamp', lx, lz, [(.7, y + 2.19), (.0001, y + 2.19)], 12, (1, .96, .88))
for s in STO:
    y = s['y']
    for u in (-.36, .36): K.box('ctr_metal', (lx + u, y + 1.1, lz + 1.24), (1, 0), (.7, 2.15, .05), lin('#a9aeb2'))
    K.box('ctr_metal', (lx, y + 2.32, lz + 1.26), (1, 0), (1.7, .28, .12), DARK2); K.box('ctr_lamp', (lx, y + 2.32, lz + 1.325), (1, 0), (.3, .12, .01), lin('#ff8a3c'))

# ---- the floors
for k, s in enumerate(STO):
    O, V, UP = s['o'], s['v'], s['up']; K.zone = s['z']; K.dy = 0; y = s['y']; dy = y - GYF; walk = O.difference(V) if V is not None else O
    flat(TILE, walk, y, True); cl_ = O.difference(UP); flat(IN, cl_, dy + s['c'], False, CEIL)
    if k == 0:
        for q in polys(O): gyadd(q, GYF); OUT['gal'].append(rnd2(q.simplify(.05).exterior.coords[:-1]))
    else:
        level(walk, y)
        for q in polys(O): OUT.setdefault('galU', []).append([y, rnd2(q.simplify(.05).exterior.coords[:-1])])
    # the walls: shops all along them, of the depth there is room for
    room = (ROOM if k == 0 else B.buffer(-.75)).difference(O.buffer(.02)); taken = [b for b in boxes] if k == 0 else []; K.dy = dy; inn = O.buffer(-.0)
    ends = unary_union([br1.buffer(1.3), br2.buffer(1.3)]).intersection(B.exterior.buffer(2.6)) if k else unary_union([Point(g_['x'], g_['z']).buffer(1) for g_ in OUT['gates'] if g_['b'] == 'B'])
    ex = unary_union([ends] + ([GBp.exterior.buffer(.12)] if k == 0 else [b.buffer(.02) for b in ()]) + boxes * (k == 0) + [NT.buffer(.1)])
    for q in polys(O):
        for ring in [orient(q, 1).exterior] + list(orient(q, 1).interiors):
            for ln in lm(LineString(ring.coords).difference(ex)):
                r = Run(list(ln.coords)); n = max(1, round(r.L / 6.6))
                for x in [r.sub(r.L * i / n, r.L * (i + 1) / n) for i in range(n)]:
                    if x.L < .05: continue
                    D = 0
                    if x.L > 2.6:
                        for t in (6.5, 5, 3.8, 2.8, 2, 1.3):
                            bk = Polygon(x.P + x.off(-t)[::-1]).buffer(0)
                            if bk.difference(room).area < .12 * t and not bk.buffer(-.12).intersects(unary_union(taken) if taken else Point(0, 0)): D = t; break
                    if D: taken.append(bk); FR['yb'] = s['yb']; FR['in'] = IN; FR['room'] = room; front(x, D, True, s['c']); FR.clear()
                    else:
                        clad(x, s['c']); solid_line(x.off(-.12), .25, s['c'])
                        if x.L > 2.5: (px, pz), e = x.at(x.L / 2); SG.put(K, rnd.choice(('new', 'sale')), (px + e[0] * .06, 1.7, pz + e[1] * .06), e, 1.1, mat='ctr_signlit')
    # (the stairs' shaft in the north: plain walls)
    for ln in lm(LineString(orient(polys(O)[0], 1).exterior.coords).intersection(NT.buffer(.1)).difference(Point(pp(746, 172)).buffer(.1))):
        x = Run(list(ln.coords)); x.strip(IN, .02, 0, .02, 4.98 if k < 2 else s['c'], col=lin('#ddd5c6')); solid_line(x.off(-.12), .25, 4.9)
    # the ceiling's lights: rows of flat panels, small spots by the shops
    c = (138, 252); dl = v2(pp(850, 165), pp(1100, 250)); n = (dl[1], -dl[0]); in1, in2 = cl_.buffer(-1.0), cl_.buffer(-.45)
    for i in range(-30, 31):
        for j in range(-20, 21):
            p = along(c, dl, i * 2.7, n, j * 2.4)
            if in1.contains(Point(p)): K.box('ctr_lamp', P3(p, s['c'] - .015), dl, (1.1, .04, .28), (1, .95, .86), skip='y+')
    for j in range(-16, 17):
        for z_ in lines(LineString([along(c, dl, -80, n, (j + .5) * 2.4), along(c, dl, 80, n, (j + .5) * 2.4)]).intersection(cl_.buffer(-.7))):
            a, b = z_.coords[0], z_.coords[-1]
            if z_.length > 1: K.box(IN, ((a[0] + b[0]) / 2, s['c'] - .004, (a[1] + b[1]) / 2), dl, (z_.length, .012, .055), lin('#8d867b'), skip='y+ x+ x-')
    for q in polys(cl_):
        for ring in [q.exterior] + list(q.interiors):
            for t in range(int(ring.length / 1.9)):
                p = ring.interpolate(t * 1.9)
                for w_ in [Run([ring.interpolate(max(0, t * 1.9 - .1)).coords[0], ring.interpolate(t * 1.9 + .1).coords[0]])]:
                    for sg in (-.6, .6):
                        e = w_.E[0] if w_.E else (0, 0); u = (p.x + e[0] * sg, p.y + e[1] * sg)
                        if in2.contains(Point(u)): K.lathe('ctr_lamp', u[0], u[1], [(.07, s['c'] - .004), (.0001, s['c'] - .006)], 6, (1, .93, .8))
    # the void's edge: the pale band of the slab, a line of light under it, glass and a rail
    if V is not None:
        yc = STO[k - 1]['y'] - GYF + STO[k - 1]['c']; K.dy = 0; gaps = unary_union(rail_gaps[k]); fr_ = O.buffer(-.12)
        for q in polys(V):
            for ln in lm(LineString(orient(q, 1).exterior.coords)):
                r = Run(dens(list(ln.coords), 2.0)); r = r if q.contains(Point(r.at(r.L * .3)[0][0] + r.at(r.L * .3)[1][0] * .2, r.at(r.L * .3)[0][1] + r.at(r.L * .3)[1][1] * .2)) else Run(r.P[::-1])
                r.strip(IN, .03, yc - .06, .03, y + .06, col=BAND); r.strip(IN, .03, y + .06, -.1, y + .06, want=(0, 1, 0), col=BAND); r.strip(IN, .03, yc - .06, -.12, yc - .06, want=(0, -1, 0), col=g(BAND, .8)); r.strip('ctr_lamp', .04, yc + .1, .04, yc + .16, col=(1, .9, .72)); r.strip('ctr_metal', .045, y - .1, .045, y - .06, col=INOX)
                for pc in lm(LineString(r.P).intersection(fr_).difference(gaps)):
                    if pc.length < .3: continue
                    x = Run(list(pc.coords)); x = Run([x.at(x.L * i / max(1, round(x.L / 1.35)))[0] for i in range(max(1, round(x.L / 1.35)) + 1)]); x.strip('ctr_glass', -.03, y + .12, -.03, y + .98)
                    for a, b in zip(x.P, x.P[1:]): K.tube('ctr_metal', P3(a, y + 1.04), P3(b, y + 1.04), .032, INOX, 8)
                    for a in x.P: K.box('ctr_metal', P3(a, y + .52), (1, 0), (.045, 1.0, .045), INOX, skip='y+ y-')
                    solid_line(x.P, .12, y + 1.1, y - .2)
K.dy = 0; K.zone = 'GB3'
# over the void: a pale sky of glass between white beams
sky = V3.difference(NV.buffer(.1)); flat('ctr_lamp', sky, 13.12, False, lin('#dcebf4')); yc = STO[2]['y'] - GYF + STO[2]['c']
for q in polys(sky):
    r = Run(dens(list(orient(q, 1).exterior.coords), 2.0)); r.strip(IN, .02, yc, .02, 13.12, col=BAND); Run(r.P[::-1]).strip(IN, .02, yc, .02, 13.12, col=BAND)
    for i in range(-30, 31):
        for dd, st in ((dl, 2.4), (n, 1.25)):
            m = (dd[1], -dd[0]); lnn = LineString([along(c, dd, -60, m, i * st), along(c, dd, 60, m, i * st)]).intersection(q)
            for z_ in lines(lnn): a, b = z_.coords[0], z_.coords[-1]; K.box(IN, ((a[0] + b[0]) / 2, 13.03 if st > 2 else 13.08, (a[1] + b[1]) / 2), dd, (math.dist(a, b), .18 if st > 2 else .08, .14 if st > 2 else .05), g(BAND, .95), skip='y+')
# ---- palms and pots on the ground floor, benches round them
def palm(p, h):
    K.zone = 'GB1'; x, z = p; K.lathe(IN, x, z, [(.62, .14), (.75, .72), (.7, .74), (.66, .66), (.0001, .66)], 20, lin('#d8d2c6')); solid([(x + .75 * math.cos(t), z + .75 * math.sin(t)) for t in [i * math.pi / 4 for i in range(8)]], 1.0)
    for i in range(12): K.lathe(IN, x, z, [(.13 - .003 * i, .66 + (h - .66) * i / 12), (.15 - .003 * i, .66 + (h - .66) * (i + .8) / 12), (.13 - .003 * i, .66 + (h - .66) * (i + 1) / 12)], 9, g(lin('#8a6f50'), rnd.uniform(.8, 1.1)))
    for f in range(17):
        a = f * 2.4; el = .95 - f * .085; L = rnd.uniform(1.5, 2.0); P = []
        for i in range(8): t = i / 7; P.append((x + math.cos(a) * L * t * math.cos(el * .6), h + math.sin(el) * L * t - 1.15 * t * t, z + math.sin(a) * L * t * math.cos(el * .6)))
        for i in range(7):
            u, v = P[i], P[i + 1]; wd_ = .5 * math.sin(math.pi * (.12 + .84 * i / 7)); sd = (-math.sin(a), 0, math.cos(a)); cg = g(lin('#4f7034'), rnd.uniform(.75, 1.25))
            for s_ in (-1, 1):
                for j in (0, .5): b0 = tuple(u[q] + (v[q] - u[q]) * j for q in range(3)); K.face(IN, [b0, tuple(b0[q] + (v[q] - u[q]) * .42 for q in range(3)), (b0[0] + sd[0] * s_ * wd_ + (v[0] - u[0]) * .8, b0[1] - wd_ * .45, b0[2] + sd[2] * s_ * wd_ + (v[2] - u[2]) * .8)], (0, 1, 0), col=[g(cg, .75), cg, g(cg, 1.2)])
for q in ((985, 232), (930, 222), (872, 214)): palm(pp(*q), 3.4 if q[0] != 930 else 4.2)
def bench(p, d):
    n = (d[1], -d[0]); K.zone = 'GB1'
    for i in range(5): K.box('ctr_wood', P3(along(p, n, -.2 + i * .1), .58), d, (1.9, .04, .088), (1, .95, .88))
    for s_ in (-.7, .7): K.box('ctr_metal', P3(along(p, d, s_), .35), n, (.44, .42, .06), DARK2)
    solid([along(p, d, s_ * .95, n, t * .25) for s_, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .9)
for q, a in (((957, 228), dl), ((900, 218), dl), ((1018, 300), v2(pp(990, 285), pp(1005, 335))), ((1000, 400), v2(pp(1000, 380), pp(975, 430)))): bench(pp(*q), a); keepoff[0].append(Point(pp(*q)).buffer(1.2))
for q in ((985, 232), (930, 222), (872, 214)): keepoff[0].append(Point(pp(*q)).buffer(1.1))
for q, k in (((845, 262), 0), ((940, 262), 0), ((1115, 330), 0), ((760, 195), 0), ((826, 180), 1), ((1112, 322), 1), ((878, 291), 1), ((1010, 224), 1), ((1108, 300), 2), ((826, 181), 2)):
    x, z = pp(*q); OUT['win'].append(['fPlant', round(x, 2), STO[k]['y'], round(z, 2), 1.0]); keepoff[k].append(Point(x, z).buffer(.6))

# ---- where people walk: points 2.4 m apart on each floor, joined to their neighbours; the ways up; places to look at a window
WN, WE, SP_ = [], [], []; idx = {}; keepoff[0] += [b.buffer(.75) for b in boxes] + [Point(g_['x'], g_['z']).buffer(3.4) for g_ in OUT['gates']]; [keepoff[k].append(Point(lx, lz).buffer(1.75)) for k in keepoff]; OUT['hullB'] = rnd2(B.buffer(.4).simplify(.1).exterior.coords[:-1])
for k, s in enumerate(STO):
    fl = (s['o'].difference(s['v']) if s['v'] is not None else s['o'].intersection(GBp.buffer(-.3))).buffer(-.75).difference(unary_union(keepoff[k])); x0, z0, x1, z1 = fl.bounds; nx, nz = int((x1 - x0) / 2.4) + 1, int((z1 - z0) / 2.4) + 1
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
for a, b, k in ((pp(1096, 284), pp(1080, 342), 0), (pp(1057, 342), pp(1078, 276), 1)):
    d = v2(a, b); m = (d[1], -d[0]); L = math.dist(a, b)
    for o, way in ((-.72, 1), (.72, -1)):
        P = [along(a, d, t, m, o) for t in (-1.2, 1.5, L - 1.5, L + 1.2)]; ys = [STO[k]['y']] * 2 + [STO[k + 1]['y']] * 2; i0 = len(WN); WN += [[round(p[0], 2), y_, round(p[1], 2)] for p, y_ in zip(P, ys)]; WE += [[i0 + i, i0 + i + 1] for i in range(3)] + [[link(P[0], ys[0]), i0], [i0 + 3, link(P[3], ys[3])]]
OUT['walkB'] = dict(nodes=WN, edges=WE)

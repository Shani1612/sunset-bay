# the mall's own shops one walks into (run by make_outside.py, in its names): an open front in a portal, a lit name over it, and a
# fitted room: displays along the walls (make_windows.py's), tables, a counter with a till, tracks of spots, fitting rooms.
# No awnings and nothing on the floor outside. Frame of a shop: u along its front, v into it; the game's stLocal is the same.
OUT['sh'] = []; OUT['rooms'] = []; OUT['lv'] = []; nsh = [0]; INOX = lin('#b9bdc0')
def rnd2(P): return [[round(x, 2), round(z, 2)] for x, z in P]
def level(poly, y):
    for q in polys(poly):
        if q.area > .2: OUT['lv'].append(dict(y=round(y, 2), ring=rnd2(q.simplify(.03).exterior.coords[:-1]), holes=[rnd2(h.coords[:-1]) for h in q.simplify(.03).interiors if Polygon(h).area > .1]))
from signs import SHOPS as SHOPN, TYPE as STYPE
PHONE, OPT, TOY = (['phones'], 'fpf', 'fPhone'), (['optics'], 'pfp', 'fJewel'), (['toys'], 'fpf', 'fToy')
BYT = dict(clothes=CLO, kids=(['kids', 'kids', 'toys'], 'fpf', 'fFold'), shoes=SHOE, bags=BAG, jewel=(['jewel'], 'pfp', 'fJewel'), sport=(['sport', 'shoes', 'sport'], 'fDf', 'fShoe'), beauty=(['beauty', 'beauty', 'perfume'], 'fpf', 'fBag'), kitchen=(['kitchen'], 'fpf', 'fKitchen'),
           perfume=(['perfume', 'beauty'], 'fpf', 'fBag'), optics=OPT, phones=PHONE, toys=TOY, books=BOOK, gifts=(['gift'], 'fpf', 'fKitchen'), deli=FOOD, cafe=(['deli'], 'pfp', 'fPlant'))
THEME.update({i: BYT[t] for i, t in enumerate(STYPE)})
KIND = dict(gifts='housewares')          # (the tills' names for what is sold, where they differ)
SEQ = [i for i in range(len(SHOPN)) if i not in (11,)]; SEQ = [SEQ[(k * 5) % len(SEQ)] for k in range(len(SEQ))]          # (no name again before all have had their turn; neighbours sell different things)
assert len(set(SEQ)) == len(SEQ)
# portal, fascia, walls, accent behind the counter, floor, ceiling (dark or pale), wood or not
LOOK = [dict(p='#1a1b1d', w='#efebe3', a='#2a2c2f', fl='ctr_wood', c='#26272a'), dict(p='#e9e4da', w='#f3efe7', a='#c9b59a', fl='ctr_terr', c='#f4f1ea'), dict(p='#8a6a4a', w='#ece4d6', a='#6d7a68', fl='ctr_wood', c='#f1ede4', wd=1),
        dict(p='#24364a', w='#f1efea', a='#24364a', fl='ctr_conc', c='#2b2d30'), dict(p='#cfc9bf', w='#e7e2d8', a='#a35d49', fl='ctr_terr', c='#f4f1ea'), dict(p='#101112', w='#dcd8cf', a='#8f7a5e', fl='ctr_conc', c='#1f2022', wd=1)]
def roomof(x, D):
    """a shop's room exactly as mallshop makes it, and how wide it is at the back (None where a bend spoils it)"""
    if x.L < 3: return None, 0
    a, b = x.P[0], x.P[-1]; W = math.dist(a, b); u = v2(a, b); o = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); m = x.at(x.L / 2)[1]; f = (u[1], -u[0]); f = f if f[0] * m[0] + f[1] * m[1] < 0 else (-f[0], -f[1])
    uv = lambda p: ((p[0] - o[0]) * u[0] + (p[1] - o[1]) * u[1], (p[0] - o[0]) * f[0] + (p[1] - o[1]) * f[1]); c0, c1 = uv(x.off(-D)[0]), uv(x.off(-D)[-1]); h = W / 2 - .06; ul, ur = max(-h, c0[0] + .08), min(h, c1[0] - .08); D_ = D - .12
    if max(LineString([a, b]).distance(Point(p)) for p in x.P) > .4: return None, 0
    if ur - ul < max(3.1, W * .6): return None, ur - ul
    q = lambda s, v: (o[0] + u[0] * s + f[0] * v, o[1] + u[1] * s + f[1] * v); P = Polygon(list(x.P) + [q(ur, D_), q(ul, D_)]); return (P, ur - ul) if P.is_valid and P.area > W * D_ * .7 else (None, ur - ul)
def mallshop(x, D, hc, y1, street=False, up=None):
    """x: the wall it opens in, D deep, the ceiling hc and the wall above up to y1 (from the floor's own 0)"""
    globals().get('WLN', []).append((round(K.dy, 2), LineString(x.P)))
    i = nsh[0]; nsh[0] += 1; ns = SEQ[i % len(SEQ)]; ty = STYPE[ns]; cafe = ty == 'cafe'; Z0 = K.zone; ZF = f'{Z0[:3]}'.replace('HA', 'HAS').replace('GB', 'GBS') + '_%d_%d' % (x.at(x.L / 2)[0][0] // 24, x.at(x.L / 2)[0][1] // 24) if Z0[:2] in ('HA', 'GB') else Z0; L_ = LOOK[(i * 5 + i // 6) % 6]; back, _, fr_ = THEME.get(ns, CLO); g0 = GYF; IN_ = 'ctr_inb'; C = {k: lin(v) for k, v in L_.items() if str(v).startswith('#')}
    a, b = x.P[0], x.P[-1]; W = math.dist(a, b); o = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); e = v2(a, b); e = (e[1], -e[0]); m_ = x.at(x.L / 2)[1]; e = e if e[0] * m_[0] + e[1] * m_[1] > 0 else (-e[0], -e[1]); f = (-e[0], -e[1]); U_ = (-f[1], f[0])
    pt = lambda u, v: (o[0] + U_[0] * u + f[0] * v, o[1] + U_[1] * u + f[1] * v); uv_ = lambda p: ((p[0] - o[0]) * U_[0] + (p[1] - o[1]) * U_[1], (p[0] - o[0]) * f[0] + (p[1] - o[1]) * f[1]); q3 = lambda u, v, y: P3(pt(u, v), y)
    h0 = W / 2 - .06; bk = sorted(uv_(p)[0] for p in (x.off(-D)[0], x.off(-D)[-1])); ul, ur = max(-h0, bk[0] + .08), min(h0, bk[1] - .08); D = D - .12; ed = lambda s, v: s * h0 + ((ur if s > 0 else ul) - s * h0) * v / D
    yb = min(2.95, hc - .5); hc = min(hc, 3.7); wall, acc, port, ceil = C['w'], C['a'], C['p'], C['c']; fl = L_['fl']; T = lambda c, k: g(c, k)
    # --- the front: portal, fascia with the name, the opening between two panes
    ow = min(2.9, W * .46) if W > 3.6 else min(1.7, W - 1.3); uo = (0, W * .16, -W * .16)[i % 3]; s_of = lambda u: min(range(0, 201), key=lambda k: abs(uv_(x.at(x.L * k / 200)[0])[0] - u)) / 200 * x.L; PM = 'ctr_wood' if L_.get('wd') else IN_; pc = (.86, .74, .62) if L_.get('wd') else port
    x.strip(PM, .1, yb, .1, y1, col=[pc] if False else pc); x.strip(IN_, .1, yb, -.32, yb, want=(0, -1, 0), col=T(port, .7)); x.strip(IN_, -.32, yb, -.32, hc, want=(f[0], 0, f[1]), col=T(wall, .8)); x.strip('ctr_lamp', .105, yb + .02, .105, yb + .045, col=(1, .9, .74))
    if street: x.strip(PM, .1, y1, -.05, y1, want=(0, 1, 0), col=pc)
    for s in (-1, 1):      # (the portal's legs)
        c = pt(s * (W / 2 - .15), -.1 + .21); K.box(PM, P3(c, yb / 2), U_, (.3, yb, .42), pc, skip='y+ y-'); K.box(IN_, P3(c, g0 + .06), U_, (.31, .12, .43), T(port, .5), skip='y-')
        solid([pt(s * W / 2, -.1), pt(s * (W / 2 - .3), -.1), pt(s * (W / 2 - .3), .32), pt(s * W / 2, .32)], y1)
    pans = []
    for u0, u1 in ((-W / 2 + .3, uo - ow / 2), (uo + ow / 2, W / 2 - .3)):
        if u1 - u0 < .35: continue
        s0, s1 = sorted((s_of(u0), s_of(u1))); r = x.sub(s0, s1); pans.append((u0, u1)); r.strip('ctr_glass', -.08, g0 + .09, -.08, yb); r.strip('ctr_metal', -.04, g0, -.04, g0 + .09, col=DARK if i % 3 else STEEL); r.strip('ctr_metal', -.04, g0 + .09, -.12, g0 + .09, want=(0, 1, 0), col=DARK if i % 3 else STEEL)
        n = max(1, round(r.L / 1.3))
        for k in range(n + 1): p, e_ = r.at(r.L * k / n); K.box('ctr_metal', (p[0] - e_[0] * .08, (g0 + yb) / 2, p[1] - e_[1] * .08), (e_[1], -e_[0]), (.035, yb - g0, .06), DARK if i % 3 else STEEL, skip='y+ y-')
        solid_line(r.off(-.08), .14, yb)
    K.face('ctr_metal', [q3(uo - ow / 2, -.1, g0 + .012), q3(uo + ow / 2, -.1, g0 + .012), q3(uo + ow / 2, .05, g0 + .012), q3(uo - ow / 2, .05, g0 + .012)], (0, 1, 0), col=lin('#8f8c86'))
    # --- the room
    F0 = [uv_(p) for p in x.P]; F0 = F0 if F0[0][0] < F0[-1][0] else F0[::-1]; ring = [q3(u, v, 0) for u, v in F0] + [q3(ur, D, 0), q3(ul, D, 0)]; Q = Polygon([(p[0], p[2]) for p in ring]).buffer(0)
    dy0 = K.dy; K.dy = 0; flat(fl, Q, dy0 + g0 + .004, True, (1, 1, 1)); flat(IN_, Q, dy0 + hc, False, ceil); K.dy = dy0
    def side(p, q, n_, col):      # (a wall: skirting, darker at its foot and its corners, washed with light above)
        L = math.dist(p, q); N = max(4, 2 * round(L / 1.25)); d = v2(p, q); ys = [g0 + .11, g0 + .7, 1.7, 2.6, hc]; ks = [.4, .49, .57, .6, .46]
        for k in range(N):
            A_, B_ = along(p, d, L * k / N), along(p, d, L * (k + 1) / N); ca, cb = (.8 if k == 0 else 1), (.8 if k == N - 1 else 1)
            for j in range(4): K.face(IN_, [P3(A_, ys[j]), P3(B_, ys[j]), P3(B_, ys[j + 1]), P3(A_, ys[j + 1])], (n_[0], 0, n_[1]), col=[T(col, ks[j_] * c_ * (1 + (0, .01, .04, .1, .05)[j_] * (1 if (k + t_) % 2 else -.6))) for j_, c_, t_ in ((j, ca, 0), (j, cb, 1), (j + 1, cb, 1), (j + 1, ca, 0))])      # (pools of light under the spots)
        K.face(IN_, [P3(along(p, n_, .015), g0), P3(along(q, n_, .015), g0), P3(along(q, n_, .015), g0 + .11), P3(along(p, n_, .015), g0 + .11)], (n_[0], 0, n_[1]), col=T(port, .8))
        solid_line([p, q], .16, hc)
    nl, nr = v2(pt(-h0, 0), pt(ul, D)), v2(pt(h0, 0), pt(ur, D)); inl = (nl[1], -nl[0]); inl = inl if inl[0] * U_[0] + inl[1] * U_[1] > 0 else (-inl[0], -inl[1]); inr = (nr[1], -nr[0]); inr = inr if inr[0] * U_[0] + inr[1] * U_[1] < 0 else (-inr[0], -inr[1])
    side(pt(-h0, .1), pt(ul, D), inl, wall); side(pt(h0, .1), pt(ur, D), inr, wall); side(pt(ul, D), pt(ur, D), e, wall)
    sol = []; win = lambda n, p, d, y=g0: OUT['win'].append([n, round(p[0], 2), round(y + K.dy, 2), round(p[1], 2), round(math.atan2(d[0], d[1]), 3)])
    def fits(R_, gap=0.0):      # (inside the room, clear of what stands, and one still walks from the door to the counter)
        p = Polygon(R_)
        if p.difference(Q.buffer(.06)).area > .03 or any(p.buffer(gap).intersection(q).area > .01 for q in map(Polygon, sol)): return False
        fr_e = Q.buffer(-.34).difference(unary_union([p] + [Polygon(q) for q in sol]).buffer(.37)); return any(g_.buffer(.05).contains(Point(pt(uo, .8))) and g_.distance(Point(pt(uc, vc - .75))) < .12 for g_ in polys(fr_e))
    rc = lambda u, v, a_, b_: [pt(u + s * a_ / 2, v + t * b_ / 2) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    def block_(u, v, a_, b_, h, d=U_, n_=f): R_ = [along(pt(u, v), d, s * a_ / 2, n_, t * b_ / 2) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; solid(R_, g0 + h); sol.append([[round(z, 2) for z in p] for p in R_])
    K.zone = ZF
    # --- the counter before the back wall, its panel with the name
    uc = (ul + 1.5 if i % 2 else ur - 1.5) if ur - ul > 4.4 else (ul + ur) / 2; vc = D - 1.42; bw = 1.75 if W > 4.2 else 1.3
    K.box('ctr_wood' if i % 2 else IN_, q3(uc, vc, g0 + .51), U_, (bw, .86, .56), (.95, .85, .74) if i % 2 else acc, skip='y+'); K.box(IN_, q3(uc, vc, g0 + .04), U_, (bw - .1, .08, .48), T(DARK, 1), skip='y+ y-'); K.box(IN_, q3(uc, vc, g0 + .98), U_, (bw + .08, .04, .64), lin('#f2efe8')); K.box('ctr_lamp', q3(uc, vc - .285, g0 + .93), U_, (bw - .06, .015, .01), (1, .9, .72))
    block_(uc, vc, bw + .08, .64, 1.0); pw = min(2.5, ur - ul - .3); pu = max(ul + pw / 2 + .06, min(ur - pw / 2 - .06, uc))
    if cafe: win('cafe', pt(pu, D - .02), e)
    elif i % 2: [K.box('ctr_wood', q3(pu - pw / 2 + (k + .5) * pw / 25, D - .04, 1.62), U_, (pw / 25 * .62, 2.9, .05), (.92, .8, .66), skip='y+ y-') for k in range(25)]
    K.box(IN_, q3(pu, D - .02, 1.62), U_, (pw, 2.9, .03), acc, skip='y+ y-'); c = pt(pu, D - .1); SG.put(K, f's{ns}', P3(c, 2.38), e, min(1.9, pw - .3), mat='ctr_signlit'); K.box('ctr_wood', q3(pu, D - .17, 1.45), U_, (pw - .3, .04, .28), (.95, .82, .68)); K.box('ctr_lamp', q3(pu, D - .17, 1.425), U_, (pw - .5, .01, .03), (1, .88, .68))
    for k in range(int((pw - .4) / .34)): w_ = rnd.uniform(.14, .24); K.box(IN_, q3(pu - pw / 2 + .4 + k * .34, D - .17, 1.47 + w_ / 2), U_, (w_, w_, .15), rnd.choice([lin(z) for z in ('#d9c6a5', '#f0ece2', '#2d2f33', '#b98a68', '#8c9a86')]), skip='y-')
    hp = hc - .62
    for k in (-1, 0, 1): c = pt(uc + k * .52, vc); K.tube(IN_, P3(c, hp + .14), P3(c, hc), .006, DARK, 4); K.lathe(IN_, c[0], c[1], [(.1, hp), (.085, hp + .06), (.03, hp + .13), (.0001, hp + .15)], 14, T(port, 1.0) if i % 2 else lin('#c9a45c')); K.lathe('ctr_lamp', c[0], c[1], [(.092, hp + .01), (.0001, hp + .005)], 12, (1, .93, .78))
    # --- displays along the walls, a tall mirror here and there, fitting rooms where clothes are sold
    fit = ty in ('clothes', 'kids', 'sport') and ur - ul > 4.6 and D > 5.5; far = -1 if uc > 0 else 1; k_ = 0
    for s, n_, d_ in ((-1, inl, nl), (1, inr, nr)):
        L = D - 1.35 - (1.75 if fit and s == far else .35 if s == far else 1.9 if abs(uc - s * h0) < 2.2 else .35); n = max(0, int(L / 2.03)); st_ = 1.2 + (L - n * 2.03) / 2
        for k in range(n):
            v = st_ + (k + .5) * 2.03; p = along(pt(s * h0, .1), d_, v); R_ = [along(p, d_, u * 1.0, n_, w) for u, w in ((-1, .02), (1, .02), (1, .47), (-1, .47))]
            if not fits(R_): continue
            win(back[(k_ + i) % len(back)], along(p, n_, .02), n_); solid(R_, g0 + 2.3); sol.append([[round(z, 2) for z in q] for q in R_]); k_ += 1
        if st_ > 1.45: p = along(pt(s * h0, .1), d_, st_ / 2 + .35, n_, .03); K.box('ctr_wood', P3(p, 1.25), d_, (.62, 2.0, .04), (.8, .66, .5)); K.face('ctr_glass', [P3(along(p, d_, u, n_, .025), y) for u, y in ((-.27, .3), (.27, .3), (.27, 2.2), (-.27, 2.2))], (n_[0], 0, n_[1])); K.face(IN_, [P3(along(p, d_, u, n_, .022), y) for u, y in ((-.27, .3), (.27, .3), (.27, 2.2), (-.27, 2.2))], (n_[0], 0, n_[1]), col=[lin('#8f8d88'), lin('#a3a19b'), lin('#d5d3cc'), lin('#c4c2bb')])
    ucab = ((ul + .08) + .98) if far < 0 else (ur - 1.06)
    if fit and fits(rc(ucab, D - .56, 1.96, 1.16)):
        cu = lin(('#5b2f33', '#3d4a45', '#b9a88f')[i % 3])
        for k in range(2):      # (two cabins with heavy curtains)
            u0 = (ul + .08 + k * .98) if far < 0 else (ur - .08 - k * .98); s = 1 if far < 0 else -1; vf = D - 1.12; K.box(IN_, q3(u0 + s * .96, D - .56, 1.25), f, (1.1, 2.24, .05), T(wall, .92)); K.tube('ctr_metal', q3(u0, vf, 2.3), q3(u0 + s * .96, vf, 2.3), .016, INOX, 8); ops = .36 if k else .06
            for j in range(16): t0, t1 = ops + (.94 - ops) * j / 16, ops + (.94 - ops) * (j + 1) / 16; w0, w1 = (.035 * (1 if j % 2 else -1), .035 * (-1 if j % 2 else 1)); K.face(IN_, [q3(u0 + s * t0, vf + w0, .24), q3(u0 + s * t1, vf + w1, .24), q3(u0 + s * t1, vf + w1, 2.29), q3(u0 + s * t0, vf + w0, 2.29)], (e[0], 0, e[1]), col=[T(cu, .55 if j % 2 else .85), T(cu, .85 if j % 2 else .55), T(cu, 1.2 if j % 2 else .8), T(cu, .8 if j % 2 else 1.2)])
        block_(ucab, D - .56, 1.96, 1.16, 2.3)
    # --- tables down the middle, figures and a banner behind the panes
    mid = lambda v: (ed(-1, v) + ed(1, v)) / 2
    for k, v in enumerate((2.75, 4.75)):
        if v > vc - 1.75 or ed(1, v) - ed(-1, v) < 4.0 or not cafe and not fits(rc(mid(v), v, 1.55 if fr_ == 'fPhone' else 1.35, .72), .55): continue
        if cafe:      # (round tables with two chairs each)
            for s in (-1, 1):
                if not fits(rc(mid(v) + s * 1.05, v + s * .15, .7, 1.5), .1): continue
                c = pt(mid(v) + s * 1.05, v + s * .15); K.lathe('ctr_metal', c[0], c[1], [(.21, g0), (.2, g0 + .02), (.03, g0 + .04), (.026, g0 + .71)], 14, DARK); K.lathe('ctr_wood', c[0], c[1], [(.33, g0 + .71), (.34, g0 + .725), (.33, g0 + .74), (.0001, g0 + .74)], 20, (.95, .84, .7)); block_(mid(v) + s * 1.05, v + s * .15, .6, .6, .74)
                for t in (-1, 1):
                    h_ = pt(mid(v) + s * 1.05, v + s * .15 + t * .56); K.lathe('ctr_wood', h_[0], h_[1], [(.0001, g0 + .43), (.18, g0 + .435), (.19, g0 + .455), (.18, g0 + .47), (.0001, g0 + .47)], 16, (.85, .7, .55)); K.box('ctr_wood', P3(along(h_, f, t * .2), g0 + .74), U_, (.36, .2, .025), (.85, .7, .55))
                    for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)): j_ = along(h_, U_, a_ * .13, f, b_ * .13); K.tube('ctr_metal', P3(along(h_, U_, a_ * .17, f, b_ * .17), g0), P3(j_, g0 + (.84 if b_ == t else .44)), .011, DARK, 6)
            continue
        c = pt(mid(v), v); win(fr_ if k == 0 else (fr_ if fr_ in ('fPhone', 'fFold', 'fKitchen') else 'fFold' if ty in ('clothes', 'kids', 'sport') else fr_), c, e); block_(mid(v), v, 1.55 if fr_ == 'fPhone' else 1.35, .72, .95)
    for k, (u0, u1) in enumerate(pans):
        if u1 - u0 < .8: continue
        c_ = (u0 + u1) / 2; K.box(IN_ if i % 2 else 'ctr_wood', q3(c_, .56, g0 + .08), U_, (u1 - u0 - .12, .16, .74), lin('#e9e5dc') if i % 2 else (1, .9, .78), skip='y-'); block_(c_, .56, u1 - u0 - .1, .8, 1.2)
        if ty == 'clothes' or ty in ('shoes', 'bags', 'sport') and k == 0:
            for t in ((.3, .72) if u1 - u0 > 1.5 else (.5,)): c = pt(u0 + (u1 - u0) * t, .55); OUT['dolls'].append([round(c[0], 2), round(g0 + .16 + K.dy, 2), round(c[1], 2), round(math.atan2(e[0], e[1]) + rnd.uniform(-.4, .4), 2), ndoll[0] * 3 % 8]); ndoll[0] += 1
        else: win(fr_, pt(c_, .56), e, g0 + .16)
    K.zone = Z0
    if i % 3 == 0 and pans: u0, u1 = pans[-1]; c = pt((u0 + u1) / 2, .02); SG.put(K, ('new', 'p50', 'sale')[i // 3 % 3], P3(c, 1.5), e, .7)
    K.zone = ZF
    # --- the ceiling: tracks of spots under a dark one, round lights set in a pale one
    vs = [1.2 + k * 1.25 for k in range(int((D - 1.5) / 1.25) + 1)]
    for s in (-.24, .24):
        u = W * s; K.box(IN_, q3(u, D / 2 + .2, hc - .05), f, (D - 1.2, .035, .035), DARK if i % 2 or sum(ceil) < .3 else lin('#d8d5cd'))
        for k, v in enumerate(vs):
            t = 1 if s > 0 else -1; p, q = pt(u, v), pt(u + t * .1, v); K.tube(IN_, P3(p, hc - .1), P3(q, hc - .27), .038, DARK if sum(ceil) < .3 else lin('#efece5'), 9); K.tube('ctr_lamp', P3(q, hc - .268), P3(pt(u + t * .102, v), hc - .274), .032, (1, .95, .84), 9, r2=.001)
    if sum(ceil) > .3:
        for v in vs[::2]: c = pt(mid(v), v + .3); K.box('ctr_lamp', P3(c, hc - .006), U_, (1.15, .012, .3), (1, .97, .9), skip='y+'); K.box(IN_, P3(c, hc - .008), U_, (1.23, .014, .38), lin('#fbf9f3'), skip='y+')
    K.zone = Z0; wd = min(4.2, x.L * .74); top_ = min(y1, 4.3); hh = wd * 92 / 500; wd = wd if hh < (top_ - yb) * .8 else wd * (top_ - yb) * .8 / hh; SG.put(K, f's{ns}', None, None, wd, bend=x, s=x.L / 2, off=.125, y=(yb + top_) / 2, mat='ctr_signlit')
    # --- for the game: the room, its till, the ways in, places to stand and look
    rg = [[round(p[0], 2), round(p[2], 2)] for p in ring]; y = round(g0 + K.dy, 2); r2 = lambda p: [round(p[0], 2), round(p[1], 2)]
    clear = Q.buffer(-.34).difference(unary_union([Polygon(q) for q in sol]).buffer(.36)); looks = []
    for s in (-1, 1):
        for v in (1.9, 3.3, 4.7):      # (before the displays, where there is room to stand)
            u = next((u for u in [s * (h0 - .5 - .1 * j) for j in range(1, 22)] if v < vc - .9 and clear.contains(Point(pt(u, v)))), None)
            if u is not None: looks.append([round(u, 2), v, s])
    OUT['sh'].append(dict(k=KIND.get(ty, ty), he=SHOPN[ns][0], o=[round(v, 3) for v in o], f=[round(v, 5) for v in f], W=round(W, 2), D=round(D, 2), y=y, h=round(hc - g0, 2), c=[round(uc, 2), round(vc - .03, 2)], u=round(uo, 2), r=rg, s=sol, st=int(street), b=looks))
    OUT['rooms'].append([y, round(hc - g0, 2), int(street), rg, 0]); level(Q, y); street and [gyadd(q_, y) for q_ in polys(Q)]
    if K.dy == 0 and not street: [gyadd(q_, y) for q_ in polys(Q)]
    if street: spill(x, .75)
    elif Z0[:2] == 'GB': OUT.setdefault('galU', []).append([y, rg])
    elif Z0[:2] == 'GA': OUT['gal'].append(rg)
    return Q
def parts(r, w):
    """a wall cut into fronts about w wide, at its corners first, so each is nearly straight"""
    l = LineString(r.P); C = [l.project(Point(p)) for p in l.simplify(.3).coords[1:-1]] if r.L > .1 else []; C = [0] + sorted(C) + [r.L]; out = []
    for a, b in zip(C, C[1:]):
        n = max(1, round((b - a) / w)); out += [r.sub(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]
    return out
def fitdeep(x, free, taken=None, least=3.6, deep=(8, 7, 6.2, 5.4, 4.6, 4.1, 3.6)):
    """how deep a shop there is room for behind the wall x (0: none), and its room"""
    al = unary_union(taken) if taken else Point(0, 0)
    for t in deep:
        P, _ = roomof(x, t)
        if t >= least and P is not None and P.difference(free).area < .12 * x.L and P.intersection(al).area < .05: return t, P.buffer(.04)
    return 0, None

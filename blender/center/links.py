# the two bridges over the street, walked through on the second and third floors as the Center's plans show: from A's hall a wide
# passage between shops, then the bridge, windows to the street on both sides, into building B's galleries (run by make_outside.py
# after inside_a.py, in its names). What stands on them is a guess: the plans only show that they are open
for b_, (m_, h_, d_, w_) in enumerate(CO):
    R_ = (R1, R2)[b_]; n_ = (d_[1], -d_[0]); L_ = max((p[0] - m_[0]) * d_[0] + (p[1] - m_[1]) * d_[1] for p in R_.exterior.coords); hw = w_ / 2 - .5
    deck0 = LineString([along(m_, d_, -1.2), along(m_, d_, L_ + 2.4)]).buffer(hw, cap_style='flat')
    for k, y, op in ((2, 5.12, OPEN2), (3, 10.12, OPEN3)):
        K.zone = f'HB{b_ + 1}'; K.dy = y - GYF; c = 3.9 if (b_, k) != (1, 3) else 2.95; cor = polys(COP.difference(HA)); cor = min(cor, key=lambda q: q.distance(Point(m_))); deck = deck0.difference(op).difference(B.buffer(-1.3)).difference(cor); al = unary_union([deck, cor]).buffer(.02).buffer(-.02)
        flat(TILE, al, GYF, True, CREAM); flat('ctr_ceil', al, c, False, lin('#fbecd2'), 1 / 2.4); level(al, y); OUT['rooms'] += [[y, c, 1, rnd2(q.exterior.coords[:-1]), 1] for q in polys(al)]
        # (the passage's walls: shops where there is room)
        free = A.buffer(-.9).difference(HA.buffer(.05)).difference(cor.buffer(.01)); taken = TKA[k]; ex = unary_union([HA.buffer(.1), deck0.buffer(.3)]); IA = pa(42, 0)
        for ln in lm(LineString(orient(cor, 1).exterior.coords).difference(ex)):
            r = Run(list(ln.coords)); p, e = r.at(r.L * .4); r = r if cor.contains(Point(along(p, e, .3))) else Run(r.P[::-1]); st = [[r.P[0]]]
            for i in range(1, len(r.P)):
                st[-1].append(r.P[i])
                if i < len(r.P) - 1 and sum(p * q for p, q in zip(v2(r.P[i - 1], r.P[i]), v2(r.P[i], r.P[i + 1]))) < .97: st.append([r.P[i]])
            for S_ in st:
                r = Run(S_); n = max(1, round(r.L / 6))
                for x in [r.sub(r.L * i / n, r.L * (i + 1) / n) for i in range(n)] if r.L > .05 else []:
                    D, bk = fitdeep(x, free, taken) if x.L > 3.3 else (0, None); K.zone = f'HA{k}'
                    if D: taken.append(bk); mallshop(x, D, min(3.7, c - .12), c)
                    else: clad(x, c); solid_line(x.off(-.12), .25, c)
                    K.zone = f'HB{b_ + 1}'
        # (the step in width between the passage and the bridge, and the bridge's own ends in B)
        for ln in lm(LineString(orient(deck, 1).exterior.coords).intersection(LineString([along(m_, d_, -1.2, n_, -20), along(m_, d_, -1.2, n_, 20)]).buffer(.3)).difference(cor.buffer(.05))):
            r = Run(list(ln.coords)); p, e = r.at(r.L / 2); r = r if deck.contains(Point(along(p, e, .5))) else Run(r.P[::-1])
            if r.L > .1: clad(r, c); solid_line(r.off(-.12), .25, c)
        # the long sides: a low wall with a wide wooden sill, tall panes in thin dark posts to the ceiling
        for s_ in (-1, 1):
            r = Run([along(m_, d_, -1.2, n_, s_ * hw), along(m_, d_, L_ + 1.2, n_, s_ * hw)]); p, e = r.at(3); r = r if deck0.contains(Point(along(p, e, .3))) else Run(r.P[::-1]); y0 = .2 if b_ and k == 2 else 0
            r.strip(IN, 0, y0, 0, .16, col=lin('#3a3632')); r.strip(IN, 0, .16, 0, .62, col=lin('#e4dfd6')); r.strip('ctr_wood', .12, .62, -.12, .62, want=(0, 1, 0), col=(.95, .85, .74)); r.strip('ctr_wood', .12, .57, .12, .62, col=(.8, .7, .6)); r.strip('ctr_glass', -.02, .62, -.02, c - .42); r.strip(IN, 0, c - .42, 0, c, col=lin('#e4dfd6')); r.strip('ctr_lamp', .02, c - .4, .02, c - .375, col=(1, .92, .78))
            n = round(r.L / 1.6)
            for i in range(n + 1): (px, pz), e = r.at(r.L * i / n); K.box('ctr_metal', (px, (.62 + c - .42) / 2, pz), (e[1], -e[0]), (.05 if i % 3 else .09, c - 1.04, .1), DARK, skip='y+ y-')
            r.strip('ctr_metal', .02, 2.35, .02, 2.39, col=DARK); solid_line(r.off(-.12), .25, c)
            for i in range(1, int(r.L / 4.4)):      # (by turns a long bench and a tall plant in a pot)
                (px, pz), e = r.at(i * 4.4); u = (e[1], -e[0])
                if i % 2: K.box('ctr_wood', P3(along((px, pz), e, .5), GYF + .43), u, (1.9, .06, .44), (.95, .84, .7)); [K.box('ctr_metal', P3(along((px, pz), e, .5, u, a_ * .75), GYF + .2), u, (.05, .4, .38), DARK, skip='y+ y-') for a_ in (-1, 1)]; solid([along((px, pz), e, .28 + .44 * b, u, a) for a, b in ((-.95, 0), (.95, 0), (.95, 1), (-.95, 1))], .6)
                else: q = along((px, pz), e, .5); OUT['win'].append(['fPlant', round(q[0], 2), y, round(q[1], 2), round(i * 1.3, 2)]); solid([along(q, e, .22 * a, u, .22 * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1)
        # round lights set in the ceiling, as in the galleries; the signs that hang where one comes in
        for i in range(-8, 40):
            for j in range(-4, 5):
                p = along(m_, d_, i * 1.8, n_, j * 1.8)
                if al.buffer(-.4).contains(Point(p)): K.lathe('ctr_lamp', p[0], p[1], [(.1, c - .006), (.0001, c - .008)], 8, (1, .93, .76)); K.lathe(IN, p[0], p[1], [(.16, c - .003), (.1, c - .02)], 10, lin('#fff3d6'))
        for t_, e, nm in ((-.2, (-d_[0], -d_[1]), 'toB'), (L_ + .2, d_, 'toA')):
            p = along(m_, d_, t_); u = (e[1], -e[0]); K.box(IN, P3(p, c - .62), u, (3.1, .5, .07), DARK); SG.put(K, nm, P3(along(p, e, .045), c - .62), e, 2.95, mat='ctr_signlit'); [K.tube('ctr_metal', P3(along(p, u, a_ * 1.2), c - .4), P3(along(p, u, a_ * 1.2), c), .012, DARK, 5) for a_ in (-1, 1)]
        # where people walk on it: three lines, joined to both sides' galleries
        prev = None; bn = lambda p: min((i for i in range(nbase) if abs(WN[i][1] - y) < .3), key=lambda i: math.dist((WN[i][0], WN[i][2]), p))
        for t_ in [None, -1.6] + [i * 3.0 + 1.4 for i in range(int((L_ + 1.4) / 3) + 1)]:
            row = []
            for o in (-1.7, 0, 1.7): p = along(h_, v2(h_, m_), 1.0, (v2(h_, m_)[1], -v2(h_, m_)[0]), o) if t_ is None else along(m_, d_, t_, n_, o); row.append(len(WN)); WN.append([round(p[0], 2), y, round(p[1], 2)])
            WE += [[row[0], row[1]], [row[1], row[2]]] + ([[a, b] for a, b in zip(prev, row)] if prev else [[nearA((WN[a][0], WN[a][2]), y), a] for a in row[1:2]]); prev = row
        WE.append([prev[1], bn((WN[prev[1]][0], WN[prev[1]][2]))]); K.dy = 0

# (the building's old outer walls stop one where the bridges come in: opened there on these two floors)
S_ = []
for r_, h_, y_ in OUT['solids']:
    q_ = Polygon(r_)
    if h_ > 15 and y_ < 5 and q_.intersects(COP.buffer(.4)):
        S_.append([r_, 5.0, y_]); S_.append([r_, h_, 15.0])
        for p_ in polys(q_.difference(COP.buffer(.4))):
            if p_.area > .03: S_.append([[[round(x, 2), round(z, 2)] for x, z in p_.exterior.coords[:-1]], 15.0, 5.0])
    else: S_.append([r_, h_, y_])
print('walls opened for the bridges', len(S_) - len(OUT['solids'])); OUT['solids'] = S_
n_ = len(OUT['keep']); OUT['keep'] = [i for i in OUT['keep'] if not (DZ['y0'][i] > 4 and DZ['h'][i] - DZ['y0'][i] < 8 and Polygon(DZ['foot'][i]).buffer(0).intersects(COP.buffer(-.3)))]; print('old partitions before the bridges gone', n_ - len(OUT['keep']))

# the towers and what stands on the roofs (run by make_outside.py, in its names)
def ringslab(mat, x, z, r0, r1, y0, y1, seg, col, a0=0, a1=2 * math.pi): K.lathe(mat, x, z, [(r0, y0), (r1, y0), (r1, y1), (r0, y1)], seg, col, a0, a1)
# A: the office tower, blue glass drums between bays with a white grid
K.zone = 'TWA'; cx, cz, R = 44.6, 249.4, 16.9; Y0, Y1 = ROOFY, 68.0; FL = 17; fh = (Y1 - Y0 - 2) / FL; BL = lin('#24598a')
K.lathe('ctr_paint', cx, cz, [(R - 1.5, Y0), (R - 1.5, Y0 + 2)], 40, GREY)
for s in range(3):
    a = s * 2 * math.pi / 3 + .35; half = math.radians(37)
    for f in range(FL):       # the blue drum
        y = Y0 + 2 + f * fh; n = 14
        for k in range(n):
            u, v = a - half + 2 * half * k / n, a - half + 2 * half * (k + 1) / n; q = [(cx + math.cos(t) * R, yy, cz + math.sin(t) * R) for t, yy in ((u, y), (v, y), (v, y + fh), (u, y + fh))]
            K.face('ctr_towlit' if rnd.random() < .22 else 'ctr_tow', q, (math.cos((u + v) / 2), 0, math.sin((u + v) / 2)), col=g(BL, rnd.uniform(.8, 1.15)), nrm=[(math.cos(t), 0, math.sin(t)) for t in (u, v, v, u)])
        ringslab('ctr_metal', cx, cz, R, R + .06, y - .05, y + .06, n, lin('#8fa3b4'), a - half, a + half)
    for k in range(15): t = a - half + 2 * half * k / 14; K.box('ctr_metal', (cx + math.cos(t) * (R + .02), (Y0 + 2 + Y1) / 2, cz + math.sin(t) * (R + .02)), (-math.sin(t), math.cos(t)), (.06, Y1 - Y0 - 2, .1), lin('#8fa3b4'), skip='y+ y-')
    b = a + math.pi / 3; e = (math.cos(b), math.sin(b)); d = (e[1], -e[0]); wd = 2 * R * math.sin(math.radians(23)) + .6; D = R * math.cos(math.radians(23)) + 1.0; at = lambda u, y, o=0: (cx + e[0] * (D + o) + d[0] * u, y, cz + e[1] * (D + o) + d[1] * u)      # the bay between two drums
    nb = 8; cw = wd / nb
    K.face('ctr_paint', [at(-wd / 2, Y0 + 2), at(wd / 2, Y0 + 2), at(wd / 2, Y1), at(-wd / 2, Y1)], (e[0], 0, e[1]), col=lin('#d6d9da'))
    for f in range(FL):
        for k in range(nb):
            u = -wd / 2 + (k + .5) * cw; y = Y0 + 2 + (f + .5) * fh; h, w_ = fh * .36, cw * .37; K.face('ctr_towlit' if rnd.random() < .25 else 'ctr_tow', [at(u - w_, y - h, .02), at(u + w_, y - h, .02), at(u + w_, y + h, .02), at(u - w_, y + h, .02)], (e[0], 0, e[1]), col=g(lin('#55626f'), rnd.uniform(.7, 1.2)))
        K.box('ctr_paint', at(0, Y0 + 2 + f * fh, .1), d, (wd, .5, .28), lin('#e3e4e3'), skip='z-')
    for k in range(nb + 1): K.box('ctr_paint', at(-wd / 2 + k * cw, (Y0 + 2 + Y1) / 2, .1), d, (.3, Y1 - Y0 - 2, .3), lin('#e3e4e3'), skip='z- y+ y-')
    for s_ in (-1, 1): u = s_ * wd / 2; K.face('ctr_paint', [at(u, Y0 + 2, .2), at(u, Y0 + 2, -4), at(u, Y1, -4), at(u, Y1, .2)], (d[0] * s_, 0, d[1] * s_), col=lin('#cdd0d1'))
K.lathe('ctr_metal', cx, cz, [(R + 1.4, Y1), (R + 1.4, Y1 + 1.2), (R - .4, Y1 + 1.2), (R - .4, Y1 + 3.4), (R - 1, Y1 + 3.4), (.01, Y1 + 3.4)], 48, lin('#8d99a3')); K.lathe('ctr_metal', cx, cz, [(R - 1, Y1), (R + 1.4, Y1)], 48, GREY)
for k in range(36): t = k * math.pi / 18; K.box('ctr_metal', (cx + math.cos(t) * (R - .35), Y1 + 2.3, cz + math.sin(t) * (R - .35)), (-math.sin(t), math.cos(t)), (.1, 2.2, .1), STEEL, skip='y-')
K.box('ctr_metal', (cx + 3, Y1 + 4.6, cz), (1, 0), (7, 2.4, 5), GREY)
# B: the round tower of flats on its struts, a ring of balconies round every floor
K.zone = 'TWB'; cx, cz, R = 135.4, 253.3, 17.8; Y1 = 91.0; ys = 23.0; FL = 22; fh = (Y1 - ys) / FL; CON_ = lin('#d9d2c2')
K.lathe('ctr_paint', cx, cz, [(9.5, ROOFY), (9.5, ys)], 32, g(CON_, .85))
for k in range(16):
    a = k * math.pi / 8
    for s in (-1, 1): t = a + s * math.pi / 16; K.tube('ctr_paint', (cx + math.cos(a) * 10.5, ROOFY, cz + math.sin(a) * 10.5), (cx + math.cos(t) * (R - .8), ys, cz + math.sin(t) * (R - .8)), .42, CON_, 7, .34)
K.lathe('ctr_paint', cx, cz, [(9.5, ys - .01), (R, ys), (R, ys + .7)], 64, CON_)
for f in range(FL):
    y = ys + f * fh; rot = 0
    ringslab('ctr_paint', cx, cz, R - 3.2, R, y, y + .22, 64, CON_)
    for k in range(32):       # the glass wall behind
        u, v = k * math.pi / 16, (k + 1) * math.pi / 16; r = R - 2.6; q = [(cx + math.cos(t) * r, yy, cz + math.sin(t) * r) for t, yy in ((u, y + .22), (v, y + .22), (v, y + fh), (u, y + fh))]; solidw = k % 4 == 3
        K.face('ctr_paint' if solidw else ('ctr_towlit' if rnd.random() < .33 else 'ctr_tow'), q, (math.cos((u + v) / 2), 0, math.sin((u + v) / 2)), col=g(CON_, .8) if solidw else g(lin(rnd.choice(('#4a545c', '#6b6c68', '#39434c', '#8a857a'))), rnd.uniform(.7, 1.1)), nrm=[(math.cos(t), 0, math.sin(t)) for t in (u, v, v, u)])
    for k in range(16):       # the balconies: a curved solid rail, bays with a gap between them
        a = (k + (.5 if f % 2 else 0)) * math.pi / 8; h = math.pi / 8 * .43; prof = [(R - .02, y + .1), (R + .28, y + .3), (R + .28, y + 1.15), (R + .14, y + 1.15), (R + .14, y + .22)]; K.lathe('ctr_paint', cx, cz, prof, 5, g(CON_, 1.06), a - h, a + h)
        for s in (-1, 1): t = a + s * h; c = (math.cos(t), math.sin(t)); K.face('ctr_paint', [(cx + c[0] * r, yy, cz + c[1] * r) for r, yy in ((R - .02, y + .1), (R + .28, y + .3), (R + .28, y + 1.15), (R + .14, y + 1.15), (R - .02, y + .22))], (-c[1] * s, 0, c[0] * s), col=CON_)
    for k in range(16): t = (k + .5) * math.pi / 8; K.box('ctr_paint', (cx + math.cos(t) * (R - 1.4), y + fh / 2, cz + math.sin(t) * (R - 1.4)), (math.cos(t), math.sin(t)), (2.6, fh, .2), g(CON_, .95), skip='y+ y- x-')
K.lathe('ctr_paint', cx, cz, [(R - 3, Y1), (R, Y1), (R, Y1 + 1.3), (R - .3, Y1 + 1.3), (R - .3, Y1 + .3), (.01, Y1 + .3)], 64, CON_); K.lathe('ctr_paint', cx, cz, [(8, Y1 + .3), (8, Y1 + 4), (.01, Y1 + 4)], 24, CON_)
for k in range(9): t = k * .7; K.box('ctr_metal', (cx + math.cos(t) * 12, Y1 + 1.0, cz + math.sin(t) * 12), (math.cos(t), math.sin(t)), (2.0, 1.4, 1.1), STEEL)
OUT['towers'] = [[44.6, 249.4, 16.9, 71.4], [135.4, 253.3, 17.8, 95]]

# ---- on the roofs: parking rows with cars, lamp posts, gate lobbies 10, 12, 14, 15, plant
def car(p, d, y, col):
    def B_(c, s, h0, h1, inset, m, co):
        (a, w) = s; n = (d[1], -d[0]); lo = [P3(along(p, d, c + u * a / 2, n, v * w / 2), y + h0) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; hi = [P3(along(p, d, c + u * (a / 2 - inset[0]), n, v * (w / 2 - inset[1])), y + h1) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        cc = (p[0] + d[0] * c, 0, p[1] + d[1] * c)
        for i in range(4): j = (i + 1) % 4; mm = [(lo[i][q] + lo[j][q]) / 2 - cc[q] for q in range(3)]; K.face(m, [lo[i], lo[j], hi[j], hi[i]], (mm[0], 0, mm[2]), col=co)
        K.face('ctr_metal', hi, (0, 1, 0), col=col)
    B_(0, (4.3, 1.76), .28, .82, (.06, .05), 'ctr_metal', col); B_(-.15, (2.6, 1.6), .82, 1.42, (.55, .18), 'ctr_tow', lin('#20262b'))
    n = (d[1], -d[0])
    for u in (-1.35, 1.35):
        for v in (-.8, .8): c = along(p, d, u, n, v); K.box('ctr_paint', P3(c, y + .3), d, (.6, .6, .2), DARK, skip='y-')
CARC = [lin(c) for c in ('#e9e9e7', '#c5c8ca', '#8d9296', '#34383d', '#17181a', '#7d1f1f', '#27456b', '#e9e9e7', '#b9b2a2')]
def lot(area, d, keep, zone, y=ROOFY, off=(0, 0)):
    n = (d[1], -d[0]); c = area.centroid.coords[0]; c = (c[0] + off[0], c[1] + off[1]); ar = area.buffer(-1.2).difference(keep)
    for row in range(-9, 10):
        base = row * 16.0
        for side in (-1, 1):
            for i in range(-40, 41):
                p = along(c, d, i * 2.5, n, base + side * 2.6); q = rect(p, d, 1.25, -2.5, 2.5, back=1.25)
                if not ar.contains(q): continue
                K.zone = 'CORE' if core.intersects(q) else zone; a, b = along(p, d, -1.25, n, -2.5), along(p, d, -1.25, n, 2.5); t = v2(a, b); K.face('ctr_paint', [P3(along(a, d, -.05), y + .015), P3(along(a, d, .05), y + .015), P3(along(b, d, .05), y + .015), P3(along(b, d, -.05), y + .015)], (0, 1, 0), col=WHITE)
                if rnd.random() < .5: car(along(p, n, rnd.uniform(-.25, .25)), n if rnd.random() < .5 else (-n[0], -n[1]), y, rnd.choice(CARC))
kA = unary_union([Point(44.6, 249.4).buffer(20), Point(150.6, 337.5).buffer(24)]); kB = unary_union([Point(135.4, 253.3).buffer(20), Point(164.5, 306.5).buffer(15)])
lot(RA, v2((92, 268.8), (121.4, 304.2)), kA, 'AN'); lot(RB, v2((184, 280), (170, 306)), kB, 'BN')
def lobby(p, d, n, zone):
    K.zone = zone; e = (d[1], -d[0]); K.box('ctr_stone', P3(p, ROOFY + 1.6), d, (6, 3.2, 4.5)); f = along(p, d, 0, e, 2.28); K.box('ctr_metal', P3(f, ROOFY + 1.25), d, (3.2, 2.5, .08), DARK2); K.face('ctr_winlit', [P3(along(f, d, s, e, .06), y) for s, y in ((-1.4, ROOFY + .1), (1.4, ROOFY + .1), (1.4, ROOFY + 2.35), (-1.4, ROOFY + 2.35))], (e[0], 0, e[1]), col=lin('#9aa6ae'))
for p, d, n, z in (((66, 262), w, 12, 'AN'), ((20, 262), w, 14, 'AN'), ((112, 330), w, 15, 'AN'), ((160, 262), v2((184, 280), (170, 306)), 10, 'BN')): lobby(p, d, n, 'CORE' if core.contains(Point(p)) else z)
for q, z in ((RA, 'AN'), (RB, 'BN')):
    x0, z0, x1, z1 = q.bounds; a = x0 + 9
    while a < x1:
        b = z0 + 9
        while b < z1:
            if q.buffer(-4).contains(Point(a, b)) and not unary_union([kA, kB]).contains(Point(a, b)): K.zone = 'CORE' if core.contains(Point(a, b)) else z; K.tube('ctr_metal', (a, ROOFY, b), (a, ROOFY + 6, b), .07, GREY, 6, .05); K.box('ctr_metal', (a, ROOFY + 6, b), w, (1.6, .1, .22), DARK2)
            b += 24
        a += 24

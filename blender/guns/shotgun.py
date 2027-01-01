"""A 12 gauge pump shotgun with a walnut stock, 980 mm long with a 470 mm barrel, made from a photograph of its right side: x is mm ahead of the
trigger and z mm over the bore (read off it at 1.297 px a mm), before the move to the fist."""
from kit import *
V = View(1400 / 978, 394, 103, 'right')
TZ = -29
X = lambda x: x + 74
Z = lambda z: z + 46
P = lambda L: [(X(p[0]), Z(p[1]), p[2] if len(p) > 2 else 0) for p in L]


def build():
    blue = material('g_blue', '#16171a', 0.27, 0.92, wear=0.6, bare='#8b8c8e', brush=0.14, edge=0.5)
    alu = material('g_black', '#1a1a1b', 0.5, 0.5, wear=0.6, bare='#808184', edge=0.5)
    bolt = material('g_bolt', '#8d8e90', 0.22, 1.0, wear=0.3, bare='#cfcfcf', brush=0.35, edge=0.3)
    wood = material('g_wood', '#7a431c', 0.24, 0.0, wear=0.35, bare='#b07a48', wood=('#74370f', '#9c5724', '#54270c'), edge=0.9, dust=0.35)
    rub = material('g_rubber', '#141414', 0.85, 0.0, wear=0.2, bare='#3a3a3a', grain=0.05, grain_s=0.9, edge=0.6); line = material('p_white', '#d9d9d2', 0.5, 0.0, edge=0.1)
    hull = material('g_hull', '#8e1410', 0.42, 0.0, edge=0.3); brass = material('p_brass', '#b0853e', 0.28, 1.0, wear=0.2, bare='#d8b46a', edge=0.2)
    # ---- the receiver: milled from a block, its top rounded, its tail sloping into the stock
    rc = bar([(-15.8, Z(-44), 1.2), (15.8, Z(-44), 1.2), (15.8, Z(13.5), 7.5), (-15.8, Z(13.5), 7.5)], X(-26), X(156), 0.7, 2, n=8)
    rc = cut(rc, [plate(P([(-40, -4, 0), (-26, -4, 5), (-14, 2, 300), (4, 8.5, 300), (30, 13.52, 0), (30, 40, 0), (-40, 40, 0)]), 50, 0.01)])
    rc = cut(rc, [plate(P([(75, 7, 7), (143, 7, 3), (143, -12, 3), (75, -12, 7)]), 16, 0.01, y=-14), box(X(58), X(144), -10.5, 10.5, Z(-50), Z(-25), 0.01), turn([(X(147), 10.3), (X(160), 10.3)], 0, Z(0), 32)])
    ring = turn([(X(154), 13.6), (X(158), 13.6), (X(159), 12.8)], 0, Z(0), 36); lp = put(join([rc, ring]), blue)
    lift = put(box(X(60), X(140), -9.6, 9.6, Z(-37), Z(-34), 0.8), bolt); D = [lift]
    for x, z, r in ((-9, -27, 2.9), (38, -27, 2.3)): D.append(put(turn([(-16.1, 0), (-16.1, r), (16.1, r), (16.1, 0)], 0, Z(z), 18, 'y', X(x)), blue))
    # ---- the trigger plate and its bow
    tp = plate(P([(-22, -40, 2), (76, -40, 2), (84, -46, 2), (52, -49, 300), (40, -51, 10), (-16, -51, 6)]), 19, 2, seg=2)
    bow = plate(P([(-19, -44, 2), (58, -44, 2), (46, -52, 300), (34, -66, 300), (22, -71.5, 300), (4, -71, 300), (-9, -65, 300), (-17, -54, 300)]), 11.5, 2.2, seg=3, holes=[P([(38, -50, 6), (35, -57, 300), (27, -65, 300), (18, -68, 300), (4, -67.5, 300), (-5, -62, 300), (-11, -54, 300), (-9, -50, 4)])])
    D.append(put(join([tp, bow]), alu)); D.append(put(turn([(-12.5, 0), (-12.5, 3.6), (12.5, 3.6), (12.5, 0)], 0, Z(-46), 20, 'y', X(46)), blue))
    tr = put(plate(P([(-4, -42, 0), (8, -42, 0), (3.5, -52, 300), (3, -58, 300), (7.5, -65, 1.2), (5, -66.5, 1.0), (-1, -60, 300), (-2, -52, 300)]), 7.4, 1.4, seg=3), blue); tr['pivot'] = (X(2), 0, Z(-40))
    # ---- the stock: an oval wrist, a grip, a straight comb down to the heel
    wr = plate(P([(-24, -5, 2), (-44, -11, 300), (-70, -20, 300), (-100, -28, 300), (-118, -28.5, 300), (-134, -27.5, 300), (-217, -36.5, 300), (-316, -46, 1), (-319, -152, 1), (-240, -121, 300), (-170, -94, 300), (-148, -87, 300), (-126, -84, 300), (-110, -90, 300), (-96, -95, 300), (-86, -94, 300), (-78, -76, 300), (-66, -60, 300), (-48, -50, 300), (-22, -44, 2)]), 35, 15.5, seg=7)
    bt = plate(P([(-150, -29.5, 300), (-217, -36.5, 300), (-316, -46, 1), (-319, -152, 1), (-240, -121, 300), (-175, -96, 300), (-145, -62, 300)]), 42, 17, seg=7); hd = plate(P([(-22, -5, 2), (-50, -13, 2), (-50, -51, 2), (-22, -44, 2)]), 31.4, 8, seg=5)
    st = put(mould([wr, bt, hd], 0.9, 10, 4600), wood)
    pd = plate(P([(-315, -45.5, 2), (-338, -47, 300), (-344, -56, 300), (-344, -100, 300), (-347, -161, 300), (-344, -166, 5), (-318, -154, 2)]), 42.5, 9, seg=5); pd = mould([pd], 0.8, 2, 1800); T = []
    for k in range(9):
        z = -62 - k * 10.2; q = -0.06 * k
        for Y in (-27, 27): T.append(plate(P([(-340 + q, z, 0), (-340 + q, z - 8, 0), (-333 + q, z - 4, 0)]), 20, 0.01, y=Y)); T.append(plate(P([(-331 + q, z - 1, 0), (-331 + q, z - 9, 0), (-338 + q, z - 5, 0)]), 20, 0.01, y=Y))
    pd = put(cut(pd, T), rub)
    cap = put(turn([(-1, 9), (1.2, 8.2)], 0, 0, 20, 'z', 0), alu) if False else None
    sw = put(turn([(-3, 4.2), (3, 4.2)], 0, Z(-139), 18, 'y', X(-280)), blue); D.append(sw)
    # ---- the barrel, its ring on the tube, the bead
    br = turn([(X(150), 12.8), (X(185), 12.4), (X(240), 11.2), (X(420), 10.5), (X(629), 10.4), (X(630), 9.9), (X(630), 9.2), (X(540), 9.2), (X(540), 0)], 0, Z(0), 36)
    lg = plate(P([(425, 2, 1), (433, 2, 1), (437, -10, 300), (438, -40, 1), (427, -40, 1)]), 9, 1.5, seg=2); lr = cut(turn([(X(426), 14.6), (X(437), 14.6)], 0, Z(TZ), 32), turn([(X(420), 12.8), (X(450), 12.8)], 0, Z(TZ), 32))
    bd = put(turn([(Z(9), 1.3), (Z(12), 1.3), (Z(12.6), 2.0), (Z(14.0), 2.2), (Z(15.4), 1.4), (Z(15.8), 0.2)], 0, 0, 14, 'z', X(620)), brass); barrel = put(join([br, lg, lr]), blue)
    tb = turn([(X(150), 12.6), (X(440), 12.6)], 0, Z(TZ), 32); cp = turn([(X(437), 14.4), (X(439), 15.6), (X(450), 15.6), (X(454), 13.5), (X(456), 7), (X(456), 0)], 0, Z(TZ), 36)
    T = []
    for k in range(18):
        t = box(X(440), X(450), -0.7, 0.7, 14.9, 17, 0.01); t.data.transform(Matrix.Translation((0, 0, Z(TZ))) @ Matrix.Rotation(2 * math.pi * k / 18, 4, 'X')); T.append(t)
    cp = cut(cp, T); tube = put(join([tb, cp]), blue)
    # ---- the forend, grooved along, with its bars into the receiver: what the hand pumps
    def sec(k):
        return [(-18 * k, Z(TZ) + 27, 5), (-24 * k, Z(TZ) + 12, 300), (-25.5 * k, Z(TZ) - 2, 300), (-21 * k, Z(TZ) - 15, 300), (-10 * k, Z(TZ) - 22 * k, 300), (10 * k, Z(TZ) - 22 * k, 300), (21 * k, Z(TZ) - 15, 300), (25.5 * k, Z(TZ) - 2, 300), (24 * k, Z(TZ) + 12, 300), (18 * k, Z(TZ) + 27, 5)]
    fo = mould([bar(sec(1.0), X(246), X(424), 4.5, 3), bar(sec(1.035), X(258), X(420), 6.0, 3)], 0.8, 5, 4200); T = [turn([(X(200), 13.2), (X(470), 13.2)], 0, Z(TZ), 32), turn([(X(200), 13.0), (X(470), 13.0)], 0, Z(0), 32), box(X(200), X(470), -11.5, 11.5, Z(-14), Z(8), 0.01)]
    prof = lambda q: [(y * q, Z(TZ) - 2 + (z - Z(TZ) + 2) * q, r) for y, z, r in sec(1.035)]
    for k in range(20):       # upright grooves round its sides
        u = 271 + k * 6.35; g = bar(prof(1.2), X(u) - 0.75, X(u) + 0.75, 0.01); g = cut(g, [bar(prof(0.945), X(u) - 3, X(u) + 3, 0.01), box(X(u) - 5, X(u) + 5, -60, 60, Z(-17), Z(60), 0.01), box(X(u) - 5, X(u) + 5, -60, 60, Z(-90), Z(-46), 0.01)]); T.append(g)
    fo = put(cut(fo, T), wood); ab = [put(box(X(70), X(250), s * 11.5, s * 14.2, Z(-23), Z(-10.5), 0.4), blue) for s in (-1, 1)]; nut = put(turn([(X(424), 13.4), (X(424), 17), (X(426), 17), (X(426), 13.4)], 0, Z(TZ), 30), blue); pump = join([fo, nut] + ab)
    bl = put(join([plate(P([(62, 10, 2), (146, 10, 2), (146, -12, 2), (62, -12, 2)]), 24, 6, seg=3), box(X(104), X(140), -12.9, -11, Z(-3), Z(2), 0.5)]), bolt)
    sh = join([put(turn([(-32, 9.0), (-31, 10.9), (-29.8, 10.9), (-29.6, 10.25), (-16, 10.2)], 0, 0, 22), brass), put(turn([(-16, 10.1), (30, 10.0), (32, 9.0), (31, 6.5), (30.5, 0)], 0, 0, 22), hull)]); sh.data.transform(Matrix.Translation((X(200), 0, Z(TZ)))); sh['pivot'] = (X(200), 0, Z(TZ))
    body = join([lp, st, pd, tube] + D); meta = dict(muzzle=(X(631), 0, Z(0)), eject=(X(98), -18, Z(1)), sight=(X(620), 0, Z(15)), grip=(0, 0, 0), slide=-86, magdir=(0, 0, -1), load=(X(100), 0, Z(-45)), hand2=(X(335), 0, Z(-42)), butt=(X(-345), 0, Z(-100)), cal='12')
    return [('body', body), ('barrel', barrel), ('sights', bd), ('bolt', bl), ('pump', pump), ('trigger', tr), ('mag', sh)], meta

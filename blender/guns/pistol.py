"""A 9 mm service pistol with a polymer frame: steel slide 186 mm long, made from a photograph of its left side (the muzzle to the left)."""
from kit import *
V = View(6.40, 1010, 470, 'left')
LEN = 1220 / 6.40


def build():
    X, Z, P = V.x, V.z, V.pts
    poly = material('p_poly', '#17181a', 0.56, 0.0, wear=0.35, bare='#4a4b4d', grain=0.035, grain_s=0.55, edge=0.5)
    grip = material('p_grip', '#17181a', 0.62, 0.0, wear=0.3, bare='#444547', pattern='stipple', pat=0.20, zone=((-24.5, -49, 25.5, 29), 0.40), edge=0.5)
    steel = material('p_steel', '#232427', 0.42, 0.9, wear=0.7, bare='#8f9092', brush=0.16, edge=0.35)
    bright = material('p_bright', '#5d5e60', 0.30, 1.0, wear=0.5, bare='#b5b5b5', brush=0.3, edge=0.25)
    white = material('p_white', '#d9d9d2', 0.5, 0.0, edge=0.1)
    # ---- the slide: a squared bar with its upper edges taken off
    zt, zb, x0, x1 = Z(64), Z(205), X(1247), X(57); w = 12.8
    sl = bar([(-w, zb, 0.3), (w, zb, 0.3), (w, zt - 3.0, 0.8), (w - 2.6, zt, 0.8), (-w + 2.6, zt, 0.8), (-w, zt - 3.0, 0.8)], x0, x1, 0.7, 2)
    T = [box(x0 + 4, x1 - 7, -9.4, 9.4, zb - 1, zb + 11.5)]                                   # the hollow the frame's rails run in
    T.append(turn([(x1 - 9, 7.2), (x1 + 1, 7.2)], 0, Z(133), 32)); T.append(turn([(x1 - 8, 2.9), (x1 + 1.3, 2.9)], 0, Z(133) - 9.1, 22))
    T.append(box(X(752), X(578), -20, 7.2, zt - 9.2, zt + 2, 0.01))                            # the ejection port: open to the right and the top
    for k in range(10):
        u = 980 + k * 21.6; a = X(u)
        for s in (-1, 1): T.append(box(a - 1.0, a + 1.0, s * (w - 0.75), s * (w + 2), zb + 1.2, zt - 2.4))
    T.append(turn([(x1 - 0.01, 0.01), (x1 - 0.005, 0.01)], 0, 0, 4)) if False else None
    sl = cut(sl, [t for t in T if t])
    T = [box(x1 - 5, x1 + 1, s * 12.0, s * 14, zb - 1, zt + 1) for s in ()]
    # the extractor and the rear plate's line
    ex = box(X(770), X(842), -w - 0.25, -w + 1, zt - 9.0, zt - 5.0, 0.3); bp = bar([(-9.2, zb + 1.5, 1), (9.2, zb + 1.5, 1), (9.2, zt - 4, 2), (-9.2, zt - 4, 2)], x0 - 0.35, x0 + 1, 0.3)
    sl = put(join([sl, ex, bp]), steel)
    fs = put(plate(P([(92, 64, 0), (104, 41, 3), (116, 41, 3), (126, 64, 0)]), 3.6, 0.3), steel)
    rs = plate(P([(1150, 76, 0), (1157, 41, 2), (1188, 41, 2), (1198, 60, 2), (1198, 76, 0)]), 22, 0.4); rs = put(cut(rs, box(X(1230), X(1130), -1.9, 1.9, zt + 1.2, zt + 9)), steel)
    d1 = put(turn([(X(91) - 1.2, 0.95), (X(91) - 0.5, 0.95)], 0, Z(50), 12), white) if False else None
    U = []
    for y in (-4.6, 4.6): U.append(turn([(X(1198) - 0.12, 0.95), (X(1198) + 0.5, 0.95)], y, Z(54), 14))
    U.append(plate(P([(110, 42.5, 0), (114, 42.5, 0), (123, 60, 0), (119, 60, 0)]), 1.7, 0.05)); dots = put(join(U), white)
    sights = join([fs, rs, dots])
    # ---- the barrel (its hood fills the port), and the rod under it
    zb_ = Z(133); br = turn([(X(842), 6.3), (X(746), 6.3), (X(746), 7.0), (X(70), 7.0), (X(44), 6.95), (X(41), 6.3), (X(41), 4.55), (X(41) - 32, 4.55), (X(41) - 32, 0)], 0, zb_, 40)
    hood = bar([(-6.9, zb_ - 4, 1), (6.9, zb_ - 4, 1), (6.9, zt - 2.6, 1.2), (4.5, zt - 0.25, 1), (-4.5, zt - 0.25, 1), (-6.9, zt - 2.6, 1.2)], X(751), X(579), 0.3); rod = turn([(X(560), 2.5), (x1 - 1.0, 2.5), (x1 - 0.7, 2.2), (x1 - 0.7, 1.2), (x1 - 3, 1.2), (x1 - 3, 0)], 0, zb_ - 9.1, 20)
    barrel = join([put(br, steel), put(hood, bright), put(rod, steel)])
    # ---- the frame: rail body, guard and grip flowing into one another
    up = plate(P([(60, 200, 4), (1243, 200, 4), (1262, 236, 10), (1254, 262, 14), (1195, 284, 30), (1120, 330, 0), (850, 330, 0), (495, 330, 0), (466, 303, 20), (330, 301, 0), (82, 294, 16), (66, 268, 16)]), 26.5, 3.6, seg=3)
    st = plate(P([(62, 201, 4), (386, 201, 2), (380, 250, 2), (388, 300, 2), (84, 292, 14), (67, 268, 14)]), 27.4, 3.9, seg=3)
    gu = plate(P([(470, 300, 10), (760, 300, 0), (860, 330, 0), (880, 420, 0), (848, 482, 24), (805, 482, 30), (720, 503, 20), (488, 495, 12), (484, 478, 8), (492, 440, 20), (502, 372, 20), (496, 330, 20)]), 13.5, 2.2,
               holes=[P([(533, 352, 30), (560, 318, 30), (600, 312, 20), (690, 322, 20), (772, 338, 20), (803, 385, 30), (797, 440, 50), (752, 466, 30), (565, 465, 40), (533, 436, 30)])], seg=3)
    gr = plate(P([(800, 250, 0), (1215, 250, 0), (1195, 282, 40), (1160, 335, 60), (1158, 400, 80), (1186, 482, 60), (1250, 595, 80), (1306, 690, 80), (1346, 782, 30), (1356, 800, 10), (1353, 862, 20), (1318, 885, 16), (998, 885, 12), (976, 842, 12), (976, 795, 20), (940, 690, 60), (880, 560, 60), (846, 482, 50), (815, 380, 40)]), 29.5, 8.0, seg=5)
    bd = plate(P([(975, 797, 8), (1352, 800, 8), (1352, 862, 16), (1318, 884, 14), (998, 884, 10), (976, 842, 8)]), 31.2, 7.0, seg=4)
    fr = mould([up, st, gu, gr, bd], 0.55, 4, 9000)
    lean = 0.40
    def along(u0, u1, v0, v1):       # a shape leaning with the grip: u at the bottom edge
        return [(X(u0), Z(v1), 0), (X(u1), Z(v1), 0), (X(u1) - (Z(v1) - Z(v0)) * lean, Z(v0), 0), (X(u0) - (Z(v1) - Z(v0)) * lean, Z(v0), 0)]
    fr = cut(fr, [plate(along(1254, 1030, 200, 900), 22.6, 0.01), box(x0 + 30, x1 - 4, -10.2, 10.2, Z(262), Z(190)), box(X(805), X(715), -4, 4, Z(345), Z(240)), box(X(842), X(800), -12, 4, Z(470), Z(470))] if False else
             [plate(along(1254, 1036, 560, 900), 22.6, 0.01), box(X(1160), x1 - 4, -10.2, 10.2, Z(250), Z(190)), box(X(790), X(722), -3.9, 3.9, Z(345), Z(240)), box(X(622), X(590), 9, 20, Z(275), Z(222))])
    frame = put(fr, grip)
    for p in frame.data.polygons: pass
    E_ = [put(plate(P([(865, 206, 4), (872, 200, 4), (922, 200, 6), (936, 222, 4), (934, 242, 4), (865, 240, 4)]), 3.2, 0.6, y=13.4), steel), put(plate(P([(845, 252, 8), (955, 244, 10), (955, 268, 8), (940, 274, 8), (848, 274, 6)]), 2.6, 1.0, y=13.0), poly),
          put(plate(P([(843, 414, 4), (884, 404, 4), (891, 452, 4), (858, 461, 4)]), 31.5, 0.7), poly), put(plate(P([(592, 226, 2), (604, 224, 2), (618, 272, 2), (606, 275, 2)]), 27.4, 0.5), steel)]
    for u, v, r in ((714, 271, 11), (1126, 380, 8.5), (800, 262, 9)): E_.append(put(turn([(-14.9 if v > 300 else -13.5, r / 6.4), (14.9 if v > 300 else 13.5, r / 6.4)], 0, Z(v), 16, 'y', X(u)), steel))
    for k in range(5): pass
    rail = [put(box(X(1236), X(1180), s * 9.3, s * 11, Z(206), Z(196), 0.2), bright) for s in (-1, 1)]
    frame = join([frame] + E_ + rail)
    # ---- the trigger, with its safety blade
    tr = plate(P([(724, 300, 0), (770, 300, 0), (776, 345, 20), (792, 385, 20), (790, 425, 20), (768, 458, 8), (752, 465, 4), (738, 458, 4), (734, 449, 4), (746, 428, 12), (756, 392, 30), (742, 346, 20)]), 7.4, 1.1, seg=2); bl = plate(P([(734, 345, 4), (746, 345, 4), (760, 390, 20), (752, 428, 10), (744, 428, 4), (752, 392, 20)]), 2.2, 0.4)
    trig = put(join([tr, bl]), poly); trig['pivot'] = (X(748), 0, Z(312))
    # ---- the magazine: its box leans with the grip, the plate under it, a round in its lips
    mg = plate(along(1250, 1034, 215, 890), 21.6, 2.0, seg=2); mg = put(mg, poly); pl = put(plate(P([(995, 886, 6), (1262, 888, 6), (1266, 905, 5), (1256, 911, 3), (1003, 909, 3)]), 27.5, 1.4, seg=2), poly)
    brass = material('p_brass', '#b0853e', 0.28, 1.0, wear=0.2, bare='#d8b46a', edge=0.2); cop = material('p_copper', '#9a5a3a', 0.3, 1.0, edge=0.2)
    sx, sz = X(985) + 0, Z(222); rd = [put(turn([(sx - 2, 4.9), (sx + 17, 4.8)], 0, sz + 4, 18), brass), put(turn([(sx + 17, 4.45), (sx + 21, 4.2), (sx + 25, 2.9), (sx + 27, 0.6)], 0, sz + 4, 18), cop)]
    mag = join([mg, pl] + rd)
    fin = [('body', frame), ('slide', sl), ('barrel', barrel), ('sights', sights), ('trigger', trig), ('mag', mag)]
    meta = dict(muzzle=(X(41), 0, zb_), eject=(X(665), -w, zt - 5), sight=(X(1198), 0, zt + 3.4), grip=(0, 0, 0), slide=-46, magdir=(-lean, 0, -1), hand2=(4, 0, -6), cal='9')
    return fin, meta

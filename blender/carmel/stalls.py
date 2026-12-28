"""The Carmel Market's stalls and street things, in pieces that go together: a stall is 2.4 m wide (x) and 2.3 m deep, its back at z 0 on the houses, the walkers at +z.
Materials (city/carmel/carmel.js): 0 rusty tin, 1 worn painted steel, 2 tarpaulin, 3 cardboard, 4 old wood, 5 peeling plaster, 6 concrete, 7 thin nylon, 8 cloth,
11 ice, 12 tarpaulin in the piece's own colour, 13 painted steel in its own colour, 14 plastic in its own colour, 15 wall tiles, -2 metal, -3 glass, -4 plastic."""
import math, random
import numpy as np
from seafront import kit
from seafront.kit import V, h01, unit
lin = lambda h: np.array(kit.lin(h))
TAU = math.tau
C = lambda h, m=-1: (lin(h), m)
sc = lambda k, s: (np.array(k[0]) * s, k[1])
GAL, STL, DRK, BLK = C('#9da2a4', -2), C('#6d7173', -2), C('#3a3d3f', 1), C('#1a1a1b', -4)
WOOD, WOODD, RUST = C('#a98458', 4), C('#6e5236', 4), C('#8a8078', 0)
OWN, OWNT, OWNP = C('#f0f0f0', 13), C('#f0f0f0', 12), C('#f0f0f0', 14)
WHT, GLS, LIT, CARD, NYL = C('#dcdad2', 1), C('#1c2426', -3), C('#fff2dc', -1), C('#a9835a', 3), C('#cfd8dc', 7)
ALL = {}
def piece(f): ALL[f.__name__.rstrip('_')] = f; return f
def tin(K, x0, x1, z0, y0, z1, y1, k=RUST, rib=.12, a=.018, nz=3, sag=0):      # (corrugated sheet, its ribs down the slope)
    n = max(4, int((x1 - x0) / rib * (1 if kit.LO else 4)))
    if kit.LO: K.sheet(lambda u, v: V(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v - sag * math.sin(math.pi * v), z0 + (z1 - z0) * v), 6, 3, k); return
    K.sheet(lambda u, v: V(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v + a * math.sin(u * (x1 - x0) / rib * TAU) - sag * math.sin(math.pi * v) + .012 * math.sin(u * 5 + v * 3), z0 + (z1 - z0) * v), n, nz, k, lambda u, v: .86 + .14 * math.sin(u * (x1 - x0) / rib * TAU))
# ---- the frame and the roofs
@piece
def frame(K, G):
    for z, y in ((.12, 3.18), (2.22, 2.80)): K.box(-1.225, -1.175, 0, y, z - .025, z + .025, C('#7c7468', 1), .005); K.box(-1.27, -1.13, 0, .012, z - .07, z + .07, STL, .002)
    K.beam((-1.2, 3.17, .0), (-1.2, 2.72, 2.75), .04, .06, C('#7c7468', 1)); K.beam((-1.2, 2.62, 1.2), (-1.2, 2.80, 2.22), .025, .025, C('#7c7468', 1))
    for z, y in ((.12, 3.14), (1.2, 2.96), (2.22, 2.77)): K.box(-1.2, 1.2, y - .02, y + .02, z - .02, z + .02, C('#7c7468', 1), .004)
    K.box(-1.2, 1.2, 2.33, 2.36, 2.24, 2.27, GAL, .003)
    for i in range(7): x = -1.05 + i * .35; K.tube([(x, 2.33, 2.255), (x, 2.27, 2.255), (x + .02, 2.25, 2.27), (x + .01, 2.27, 2.29)], .003, GAL, 4)
    K.tube([(-1.2, 2.90, 1.25), (-.4, 2.86, 1.27), (.5, 2.88, 1.24), (1.2, 2.90, 1.25)], .008, BLK, 4, .1)
    for x in (-.55, .6):       # (the long lamps every stall has)
        K.box(x - .60, x + .60, 2.72, 2.765, 1.55, 1.63, C('#d8d8d2', 1), .006); G.tube([(x - .56, 2.705, 1.59), (x + .56, 2.705, 1.59)], .014, LIT, 6); K.tube([(x - .4, 2.76, 1.59), (x - .4, 2.90, 1.59)], .003, STL, 3); K.tube([(x + .4, 2.76, 1.59), (x + .4, 2.90, 1.59)], .003, STL, 3)
@piece
def roofT(K, G): tin(K, -1.24, 1.24, -.05, 3.27, 2.95, 2.72); K.box(-1.24, 1.24, 2.66, 2.74, 2.92, 2.95, C('#8a8276', 1), .004)
@piece
def roofU(K, G):       # (the high one, rising to the middle of the street on a lattice girder)
    tin(K, -1.24, 1.24, -.05, 3.35, 3.7, 4.05); k = C('#5d5a55', 1)
    a, b = V(-1.2, 3.30, 0), V(-1.2, 4.0, 3.65); a1, b1 = a - V(0, .42, 0), b - V(0, .16, 0); K.beam(a, b, .04, .04, k); K.beam(a1, b1, .035, .035, k)
    for i in range(8): t, u = i / 8, (i + 1) / 8; p, q = (a + (b - a) * t, a1 + (b1 - a1) * u) if i % 2 == 0 else (a1 + (b1 - a1) * t, a + (b - a) * u); K.beam(p, q, .018, .018, k)
    for t in (.1, .45, .8): p = a + (b - a) * t; K.box(-1.2, 1.2, p[1] - .02, p[1] + .02, p[2] - .02, p[2] + .02, k, .004)
    K.box(-1.225, -1.175, 0, 3.5, 2.20, 2.25, k, .005); K.box(-1.225, -1.175, 0, 3.0, .10, .15, k, .005)
def awn(K, stripe):
    n = 12
    for i in range(n):
        x0, x1 = -1.22 + i * 2.44 / n, -1.22 + (i + 1) * 2.44 / n; k = OWNT if not stripe or i % 2 == 0 else C('#ddd8ca', 2); q = lambda v, x: V(x, 3.12 - .52 * v - .05 * math.sin(math.pi * v) + .008 * math.sin(x * 9), .02 + 2.72 * v)
        K.sheet(lambda u, v: q(v, x0 + (x1 - x0) * u), 2, 6, k, lambda u, v: .92 + .08 * math.sin(v * 9 + x0 * 5))
        K.sheet(lambda u, v: V(x0 + (x1 - x0) * u, 2.60 - v * (.17 + .05 * math.sin(math.pi * u)) + .008 * math.sin(x0 * 9), 2.74 + .02 * math.sin(x0 * 7 + u * 2) * v), 4, 2, k, lambda u, v: .96)
    K.tube([(-1.2, 2.605, 2.72), (1.2, 2.605, 2.72)], .013, GAL, 5)
    for x in (-1.15, 1.15): K.tube([(x, 2.35, .05), (x, 2.62, 2.70)], .011, GAL, 5)
@piece
def roofA(K, G): awn(K, False)
@piece
def roofS(K, G): awn(K, True)
@piece
def roofP(K, G):       # (a sheet thrown over and tied)
    e = lambda u, v: V(-1.26 + 2.52 * u, 3.24 - .46 * v - .16 * math.sin(math.pi * v) * math.sin(math.pi * u) + .035 * math.sin(u * 17 + v * 4) * v, -.05 + (2.85 + .12 * math.sin(u * 6)) * v)
    K.sheet(e, 14, 9, OWNT, lambda u, v: .90 + .12 * math.sin(u * 17 + v * 4)); K.sheet(lambda u, v: e(u, 1) + V(0, -.16 * v - .03 * math.sin(u * 21) * v, .03 * v), 14, 2, OWNT, lambda u, v: .85)
    for u in (0, .33, .66, 1): p = e(u, 1); K.tube([p, p + V(0, -.40, -.34)], .004, C('#d8d2c0', 8), 3)
@piece
def tarpX(K, G):       # (stretched over the middle: 1 m each way, set to size)
    e = lambda u, v: V(u - .5, -.11 * math.sin(math.pi * v) * (1 - .35 * (2 * u - 1) ** 2) + .012 * math.sin(u * 23 + v * 5), v - .5); K.sheet(e, 10, 12, OWNT, lambda u, v: .9 + .1 * math.sin(u * 23 + v * 5))
    for u in (0, 1):
        for v in (0, 1): p = e(u, v); K.tube([p, p * V(1.15, 1, 1.15) + V(0, .12, 0)], .004, C('#d8d2c0', 8), 3)
# ---- the counters
def legs(K, x, z0, z1, y, k=DRK):
    for sx in (-1, 1):
        for z in (z0, z1): K.box(sx * x - .02, sx * x + .02, 0, y, z - .02, z + .02, k, .004)
@piece
def tabF(K, G):        # (the greengrocer's: three sloping bays with white boards between; the goods' plane from (y 1.34, z .95) to (y .68, z 2.25))
    legs(K, 1.12, 1.0, 2.15, .66); Y = lambda v: 1.35 - .68 * v
    for d in (0, -.03): K.sheet(lambda u, v: V((u - .5) * 2.32, Y(v) + d, .93 + 1.34 * v), 2, 1, WOODD)
    for i in range(4): x = -1.16 + i * .773; K.beam((x, 1.39, .93), (x, .705, 2.28), .018, .12, C('#d9d5c9', 4), .004)
    K.box(-1.18, 1.18, .60, .79, 2.27, 2.295, C('#d9d5c9', 4), .004); K.box(-1.18, 1.18, 1.12, 1.45, .915, .935, C('#d9d5c9', 4), .004); K.box(-1.18, 1.18, 1.14, 1.17, .60, .92, WOODD, .004)
    for i in range(13): x = -1.18 + i * .1815; K.box(x + .004, x + .176, .06, .60, 2.262, 2.276, sc(WOOD, .7 + .5 * h01(i, 4)), .003)
@piece
def tabB(K, G):        # (the box that is locked at night: painted steel; its top y .88, z 1.05 to 2.25)
    K.box(-1.17, 1.17, .07, .86, 1.05, 2.22, OWN, .008); K.box(-1.19, 1.19, .855, .885, 1.03, 2.27, C('#8d8880', 1), .006); K.box(-1.15, 1.15, 0, .07, 1.09, 2.16, BLK, .002)
    for x in (-.585, .585):
        K.box(x - .55, x + .55, .13, .80, 2.218, 2.232, sc(OWN, .93), .006); K.tube([(x - .06, .60, 2.23), (x - .06, .60, 2.26), (x + .06, .60, 2.26), (x + .06, .60, 2.23)], .006, STL, 5, .01)
        for s in (-1, 1): K.tube([(x + s * .51, .20, 2.236), (x + s * .51, .30, 2.236)], .009, STL, 5)
@piece
def tabC(K, G):        # (a table under a cloth to the ground)
    K.sheet(lambda u, v: V((u - .5) * 2.34, .87 + .003 * math.sin(u * 30), 1.02 + 1.22 * v), 6, 4, OWNT); f = lambda u: .022 * math.sin(u * 46) + .012 * math.sin(u * 19)
    K.sheet(lambda u, v: V((u - .5) * 2.34, .87 - .80 * v, 2.24 + f(u) * v), 1 if kit.LO else 40, 3, OWNT, lambda u, v: .86 + 5 * f(u))
    for s in (-1, 1): K.sheet(lambda u, v: V(s * (1.17 + f(u) * v * .6), .87 - .80 * v, 1.02 + 1.22 * u), 12, 2, OWNT, lambda u, v: .84)
@piece
def step(K, G):        # (three wooden steps on a table: y .92 1.08 1.24)
    for i in range(3): z = 2.12 - i * .30; y = .885 + .16 * i; K.box(-1.12, 1.12, y + .02, y + .045, z - .15, z + .15, sc(WOOD, 1.1), .004); K.box(-1.12, 1.12, .885, y + .02, z + .125, z + .145, sc(WOOD, .85), .004)
@piece
def sacks(K, G):       # (two rows of open sacks, the mouths rolled: front y .52 z 1.95, back y .74 z 1.42; x every .46)
    K.box(-1.16, 1.16, .0, .26, 1.18, 1.68, WOODD, .006)
    for r, (y0, z, h) in enumerate(((0, 1.95, .50), (.26, 1.42, .46))):
        for i in range(5):
            x = -.92 + i * .46; k = sc(C('#b79c70', 8), .85 + .3 * h01(i, r)); L = [(.165, 0), (.20, .05), (.205, h * .5), (.195, h * .85), (.205, h - .02), (.222, h + .01), (.215, h + .035), (.190, h + .03), (.180, h - .02)]
            K.lathe(x + .02 * (h01(i, r, 2) - .5), z, L, k, 14, y0)
@piece
def tubs(K, G):        # (olives and pickles: two rows of white tubs on a steel table, y .93, z 1.45 and 1.95, x every .46)
    K.box(-1.17, 1.17, .74, .78, 1.12, 2.24, GAL, .004); legs(K, 1.12, 1.17, 2.18, .74, GAL); K.box(-1.14, 1.14, .22, .25, 1.16, 2.2, GAL, .003)
    for z in (1.42, 1.94):
        for i in range(5): K.lathe(-.92 + i * .46, z, [(.15, 0), (.17, .01), (.205, .17), (.214, .175), (.214, .19), (.200, .188), (.188, .14)], C('#d9d8d0', -4), 14, .78)
@piece
def vitr(K, G):        # (a chilled case: the floor of it y .86, z 1.25 to 2.12, a shelf at y 1.12, z 1.2 to 1.62)
    K.box(-1.17, 1.17, .10, .82, 1.05, 2.18, C('#c9cccb', -2), .012); K.box(-1.15, 1.15, 0, .10, 1.12, 2.12, BLK, .002); K.box(-1.17, 1.17, .30, .36, 2.18, 2.192, OWN, .004); K.box(-1.17, 1.17, .82, .85, 1.05, 2.20, C('#e4e4e0', -2), .004)
    for x in (-1.16, 1.16): K.flat([(x, .85, 1.08), (x, .85, 2.19), (x, 1.15, 2.13), (x, 1.36, 1.72), (x, 1.36, 1.08)], C('#c4d2d2', 16))
    K.sheet(lambda u, v: V((u - .5) * 2.32, .85 + .51 * v, 2.19 - .06 * v - .41 * v ** 2.2), 2, 5, C('#c4d2d2', 16)); K.box(-1.17, 1.17, 1.355, 1.385, 1.06, 1.74, C('#c9cccb', -2), .004); G.tube([(-1.10, 1.342, 1.66), (1.10, 1.342, 1.66)], .012, LIT, 5)
    K.box(-1.14, 1.14, 1.10, 1.106, 1.16, 1.58, C('#b8c6c8', -2), .001); K.box(-1.17, 1.17, .85, 1.36, 1.05, 1.062, C('#d9dcda', -2), .002)
@piece
def fishT(K, G):       # (the fishmonger's sloping steel tray, ice from (y .98, z 1.12) to (y .80, z 2.2))
    legs(K, 1.10, 1.15, 2.12, .78, GAL); K.sheet(lambda u, v: V((u - .5) * 2.30, .94 - .19 * v, 1.08 + 1.14 * v), 2, 2, GAL); r = lambda u, v: .035 + .02 * math.sin(u * 31 + v * 7) * math.sin(v * 19 + u * 5)
    K.sheet(lambda u, v: V((u - .5) * 2.24, .94 - .19 * v + r(u, v), 1.11 + 1.08 * v), 22, 12, C('#dfe8ec', 11), lambda u, v: .92 + 3 * (r(u, v) - .035))
    K.box(-1.17, 1.17, .66, .86, 2.21, 2.225, GAL, .003); K.box(-1.17, 1.17, .88, 1.08, 1.065, 1.08, GAL, .003)
    for x in (-1.165, 1.165): K.flat([(x, .84, 1.07), (x, .66, 2.22), (x, .86, 2.22), (x, 1.08, 1.07)], GAL)
    K.tube([(.9, .70, 1.6), (.9, .30, 1.7), (.7, .05, 2.0), (.7, .01, 2.5)], .016, C('#4d6e78', -4), 5, .1)
@piece
def rack(K, G):        # (the clothes' rails, hung under the roof: y 2.70 z 2.12 and y 2.92 z 1.35)
    for y, z in ((2.70, 2.12), (2.92, 1.35)):
        K.tube([(-1.2, y, z), (1.2, y, z)], .013, GAL, 6)
        for x in (-1.0, 0, 1.0): K.tube([(x, y, z), (x, y + .22, z)], .006, GAL, 4)
@piece
def grid(K, G):        # (a wire wall at the back, y .9 to 2.6)
    if kit.LO: return K.box(-1.15, 1.15, .88, 2.62, .098, .102, C('#8d9092', -2), .001)
    for i in range(16): x = -1.14 + i * .152; K.tube([(x, .88, .10), (x, 2.62, .10)], .0028, GAL, 3, caps=False)
    for i in range(12): y = .88 + i * .158; K.tube([(-1.14, y, .10), (1.14, y, .10)], .0028, GAL, 3, caps=False)
JAR = ['#b5502a', '#d9a02c', '#7f8a34', '#8a2a24', '#c8b48a', '#5a3a22', '#c87a34', '#4f6a30', '#e0d2b0', '#3a2a24']
BOX = ['#c23a2c', '#2f62a8', '#e0b03a', '#2f8a5a', '#e4e0d4', '#d86a2c', '#6a3f8c', '#1f3a52', '#c84a7a', '#8fb0c0']
def shelf(K, G, fill):
    for s in (-1.17, 0, 1.17): K.box(s - .012, s + .012, 0, 2.45, .05, .40, C('#8d8a80', 1), .002)
    for j in range(6):
        y = .32 + j * .40; K.box(-1.17, 1.17, y, y + .02, .05, .42, WOOD if fill == 'jar' else C('#bfbcb2', 1), .003)
        if j == 5: continue
        x = -1.13
        while x < 1.08:
            i = int(x * 100); r = h01(i, j, 7)
            if fill == 'jar': w = .105 + .04 * r; h = .15 + .12 * h01(i, j); k = lin(JAR[int(h01(i, j, 3) * 10)])
            if fill == 'jar' and kit.LO: K.box(x + w * .1, x + w * .9, y + .02, y + .02 + h * .95, .26, .34, (k, 9), .001)
            elif fill == 'jar': K.lathe(x + w / 2, .30, [(w * .44, 0), (w * .46, .01), (w * .46, h * .82), (w * .36, h * .9)], (k, 9), 8, y + .02); K.lathe(x + w / 2, .30, [(w * .40, h * .88), (w * .40, h), (.002, h + .002)], C('#c8a848' if r > .5 else '#b83a2c', -2), 8, y + .02)
            else: w = .10 + .13 * r; h = .13 + .20 * h01(i, j); k = lin(BOX[int(h01(i, j, 3) * 10)]); K.box(x, x + w, y + .02, y + .02 + h, .10 + .06 * h01(i, j, 5), .38, (k, 3), .004); K.box(x + w * .12, x + w * .88, y + .02 + h * .35, y + .02 + h * .75, .379, .3815, (lin(BOX[int(h01(i, j, 9) * 10)]), 3), .001) if not kit.LO else None
            x += w + .012 + (.12 if h01(i, j, 11) > .9 else 0)
@piece
def shelfJ(K, G): shelf(K, G, 'jar')
@piece
def shelfB(K, G): shelf(K, G, 'box')
# ---- small things on and round a stall
@piece
def scale(K, G):
    K.box(-.17, .17, .015, .085, -.15, .15, C('#cfd0cc', -4), .012); K.box(-.18, .18, .095, .108, -.13, .13, GAL, .004); K.box(-.02, .02, .08, .45, -.20, -.16, C('#cfd0cc', -4), .006); K.box(-.13, .13, .43, .55, -.21, -.15, C('#cfd0cc', -4), .012); K.box(-.10, .10, .46, .52, -.150, -.146, BLK, .001); G.box(-.085, .02, .47, .51, -.1465, -.1455, C('#ff3018'), .0005)
@piece
def till(K, G): K.box(-.19, .19, 0, .10, -.18, .18, C('#3a3d40', -4), .012); K.box(-.14, .10, .10, .20, -.12, .04, C('#54585c', -4), .02); K.box(-.15, .15, .22, .42, -.10, -.06, BLK, .01); K.tube([(0, .15, -.08), (0, .28, -.08)], .015, STL, 6); G.box(-.13, .13, .24, .40, -.0595, -.0585, C('#7fa8c8'), .001)
@piece
def bags(K, G):        # (a bunch of thin bags on a hook)
    for i in range(6 if not kit.LO else 3):
        a = i * 1.05; K.sheet(lambda u, v: V(math.cos(a) * .03 * v + (u - .5) * (.10 + .13 * v) * math.cos(a), -v * .42 - .03 * math.sin(u * 9 + i), math.sin(a) * .03 * v + (u - .5) * (.10 + .13 * v) * math.sin(a) + .02 * math.sin(v * 7 + u * 8)), 5, 5, (lin('#f0f0f0'), 17), lambda u, v: .8 + .2 * math.sin(u * 9 + v * 5))
@piece
def carry(K, G):       # (a full bag in the hand: origin at the grip)
    K.sheet(lambda u, v: V(math.cos(u * TAU) * (.02 + .115 * math.sin(min(1, v * 1.15) * 2.5) ** .8), -.04 - .36 * v, math.sin(u * TAU) * (.02 + .075 * math.sin(min(1, v * 1.15) * 2.5) ** .8) + .008 * math.sin(u * 40 + v * 9)), 10, 7, (lin('#f0f0f0'), 17), lambda u, v: .8 + .2 * math.sin(u * 40 + v * 9)); K.tube([(-.02, -.05, 0), (0, .01, 0), (.02, -.05, 0)], .006, (lin('#f0f0f0'), 17), 4)
@piece
def bulbs(K, G):       # (a wire over 2.4 m with four bulbs)
    f = lambda u: V((u - .5) * 2.4, -.13 * math.sin(math.pi * u), 0); K.tube([f(i / 8) for i in range(9)], .005, BLK, 4, caps=False)
    for i in range(4): p = f((i + .5) / 4); K.tube([p, p - V(0, .07, 0)], .016, BLK, 6); q = p - V(0, .118, 0); (G.lathe(q[0], q[2], [(.010, .05), (.018, .038), (.031, .008), (.028, -.018), (.012, -.032), (.001, -.034)][::-1], LIT, 8, q[1]))
@piece
def bulb1(K, G):       # (one hanging lamp with a tin shade: origin at the ceiling)
    K.tube([(0, 0, 0), (0, -.62, 0)], .004, BLK, 4); K.lathe(0, 0, [(.17, -.80), (.165, -.795), (.06, -.70), (.03, -.66), (.02, -.62)], OWN, 14); G.lathe(0, 0, [(.001, -.845), (.030, -.835), (.040, -.80), (.02, -.75)], LIT, 9)
@piece
def crateP(K, G):      # (the plastic field crate .60 x .40 x .30)
    k = OWNP; K.box(-.29, .29, 0, .015, -.19, .19, k, .002)
    for y, h in ((.0, .05), (.115, .035), (.19, .035), (.27, .035)):
        for s in (-1, 1): K.box(-.30, .30, y, y + h, s * .2 - .008, s * .2 + .008, k, .002); K.box(s * .3 - .008, s * .3 + .008, y, y + h, -.2, .2, k, .002)
    if kit.LO: return
    for i in range(7):
        for s in (-1, 1): x = -.3 + i * .1; K.box(x - .010, x + .010, 0, .30, s * .2 - .010, s * .2 + .010, k, .002)
    for i in range(5):
        for s in (-1, 1): z = -.2 + i * .1; K.box(s * .3 - .010, s * .3 + .010, 0, .30, z - .010, z + .010, k, .002)
@piece
def crateW(K, G):
    for s in (-1, 1):
        for j in range(3): K.box(-.27, .27, .01 + j * .085, .08 + j * .085, s * .18 - .005, s * .18 + .005, sc(WOOD, .9 + .3 * h01(j, s)), .002)
        for j in range(3): K.box(s * .27 - .007, s * .27 + .007, .01 + j * .085, .08 + j * .085, -.18, .18, sc(WOOD, .85 + .3 * h01(j, s, 2)), .002)
        for t in (-1, 1): K.box(s * .255 - .015, s * .255 + .015, 0, .27, t * .165 - .012, t * .165 + .012, WOODD, .002)
    for i in range(5): z = -.15 + i * .075; K.box(-.27, .27, 0, .009, z - .030, z + .030, sc(WOOD, .8), .001)
@piece
def carton(K, G): K.box(-.22, .22, 0, .26, -.16, .16, CARD, .004); K.box(-.222, .222, .2595, .2615, -.028, .028, C('#c4a478', -4), .0005); K.box(-.10, .10, .09, .17, .160, .1612, C('#5a7a3a', 3), .0005)
@piece
def cartonO(K, G):
    for s in (-1, 1): K.box(-.24, .24, 0, .18, s * .17 - .003, s * .17 + .003, CARD, .001); K.box(s * .24 - .003, s * .24 + .003, 0, .18, -.17, .17, CARD, .001); K.beam((0, .18, s * .17), (0, .13 + .03 * s, s * .32), .47, .005, sc(CARD, 1.1), .001); K.beam((s * .24, .18, 0), (s * .37, .22, 0), .33, .005, sc(CARD, 1.05), .001)
    K.box(-.24, .24, 0, .006, -.17, .17, sc(CARD, .8), .001)
@piece
def cartonF(K, G):
    K.sheet(lambda u, v: V((u - .5) * .95, .012 + .025 * abs(math.sin(u * 7 + v * 2)) * (abs(v - .5) * 2) ** 2, (v - .5) * .62), 10, 6, CARD, lambda u, v: .75 if abs((u * 4) % 1 - .5) > .46 else 1); K.sheet(lambda u, v: V(.12 + (u - .5) * .5, .034 + .03 * abs(math.sin(u * 5)) * v, .05 + (v - .5) * .42), 6, 4, sc(CARD, .9))
@piece
def trolley(K, G):     # (the shopping cart of the old: a cloth bag on two wheels)
    K.box(-.17, .17, .12, .66, -.12, .12, C('#f0f0f0', 18), .035); K.sheet(lambda u, v: V((u - .5) * .35, .665 + .03 * math.sin(math.pi * u) * math.sin(math.pi * v) + .008 * math.sin(u * 13), (v - .5) * .27), 6, 4, C('#d0d0d0', 18)); K.box(-.13, .13, .20, .40, .12, .145, C('#dcdcdc', 18), .012)
    for s in (-1, 1): K.tube([(s * .15, .06, -.14), (s * .15, .92, -.14), (s * .10, .98, -.17)], .009, GAL, 6, .04); K.lathe(0, 0, [(.001, -.016), (.075, -.014), (.085, 0), (.075, .014), (.001, .016)], BLK, 14) if 0 else None; K.ring((s * .20, .085, -.10), .073, .012, BLK, 'x', 16, 6); K.tube([(s * .19, .085, -.10), (s * .21, .085, -.10)], .035, C('#c8c8c4', -4), 8)
    K.tube([(-.10, .98, -.17), (.10, .98, -.17)], .013, BLK, 6); K.tube([(-.2, .085, -.10), (.2, .085, -.10)], .006, GAL, 4); K.box(-.10, .10, .0, .12, .06, .075, GAL, .003)
@piece
def cart(K, G):        # (the porter's flat barrow)
    for i in range(6): z = -.31 + i * .125; K.box(-.62, .62, .28, .305, z - .058, z + .058, sc(WOOD, .7 + .4 * h01(i, 9)), .004)
    for s in (-1, 1): K.box(-.62, .62, .24, .28, s * .33 - .02, s * .33 + .02, C('#7a3a2a', 1), .004); K.tube([(-.60, .30, s * .28), (-.72, .95, s * .25), (-.72, .98, 0)], .015, C('#7a3a2a', 1), 7, .06)
    for x in (-.42, .42):
        for s in (-1, 1): K.ring((x, .11, s * .27), .085, .026, BLK, 'z', 16, 7); K.tube([(x, .11, s * .25), (x, .11, s * .29)], .05, GAL, 8); K.beam((x, .11, s * .27), (x, .26, s * .27), .03, .02, STL)
@piece
def binG(K, G):        # (the big rubbish container on wheels)
    k = C('#2f5f42', -4); a = [(-.62, .20, -.45), (.62, .20, -.45), (.62, .20, .40), (-.62, .20, .40)]; b = [(-.68, 1.12, -.52), (.68, 1.12, -.52), (.68, 1.12, .48), (-.68, 1.12, .48)]
    for i in range(4): j = (i + 1) % 4; K.flat([a[i], a[j], b[j], b[i]], k)
    K.flat(a[::-1], sc(k, .6)); K.box(-.71, .71, 1.10, 1.15, .46, .51, k, .01); K.box(-.71, .71, 1.10, 1.15, -.55, -.50, k, .01)
    for s in (-1, 1): K.box(s * .69 - .025, s * .69 + .025, 1.10, 1.15, -.55, .51, k, .01); K.tube([(s * .72, 1.0, -.2), (s * .78, 1.0, -.2), (s * .78, 1.0, .2), (s * .72, 1.0, .2)], .014, GAL, 6, .03)
    K.sheet(lambda u, v: V((u - .5) * 1.42, 1.16 + .16 * math.sin(math.pi * v) ** .8, -.54 + 1.06 * v), 3, 10, sc(k, 1.12))
    for x in (-.52, .52):
        for z in (-.36, .32): K.ring((x, .095, z), .07, .024, BLK, 'z', 14, 6); K.box(x - .035, x + .035, .10, .22, z - .03, z + .03, STL, .004)
@piece
def hose(K, G): R = random.Random(5); K.tube([V(math.cos(i * .55) * (.26 + .03 * R.random()), .018 + .030 * (i / 11.4 // 1) * .9, math.sin(i * .55) * (.26 + .03 * R.random())) for i in range(40)] + [V(.6, .015, .3), V(1.1, .014, .1), V(1.5, .014, .4)], .013, C('#3f7a4a', -4), 6, caps=False)
@piece
def stool(K, G):       # (a plastic stool)
    K.lathe(0, 0, [(.13, .43), (.155, .435), (.16, .45), (.15, .46), (.002, .455)], OWNP, 14)
    for i in range(4): a = i * TAU / 4 + .785; K.beam((math.cos(a) * .19, 0, math.sin(a) * .19), (math.cos(a) * .125, .44, math.sin(a) * .125), .045, .02, OWNP, .004)
@piece
def table(K, G):       # (a small round table)
    K.lathe(0, 0, [(.001, .715), (.335, .715), (.35, .722), (.35, .738), (.34, .745), (.001, .745)], WOOD, 22); K.tube([(0, .02, 0), (0, .72, 0)], .026, BLK, 9); K.lathe(0, 0, [(.21, 0), (.215, .008), (.05, .03), (.03, .05)], BLK, 18)
@piece
def chair(K, G):       # (wood and steel, for the eateries)
    for i in range(4): K.box(-.19, .19, .445, .462, -.185 + i * .094, -.185 + i * .094 + .086, WOOD, .003)
    for s in (-1, 1): K.tube([(s * .19, 0, .20), (s * .18, .44, .17)], .011, OWN, 6); K.tube([(s * .19, 0, -.22), (s * .18, .44, -.18), (s * .175, .84, -.25)], .011, OWN, 6, .03); K.tube([(s * .18, .435, -.18), (s * .18, .435, .18)], .010, OWN, 5)
    for y in (.62, .74): K.box(-.175, .175, y, y + .065, -.245 - (y - .6) * .12, -.232 - (y - .6) * .12, WOOD, .003)
@piece
def cover(K, G):       # (a shut stall: the counter under a tied sheet)
    f = lambda u: .030 * math.sin(u * 33) + .02 * math.sin(u * 13 + 1); top = lambda u, v: 1.02 - .05 * v + .06 * math.sin(u * 9 + v * 4) * math.sin(v * 5 + 1)
    K.sheet(lambda u, v: V((u - .5) * 2.36, top(u, v), 1.0 + 1.24 * v), 14, 8, OWNT, lambda u, v: .9 + .3 * (top(u, v) - .98)); K.sheet(lambda u, v: V((u - .5) * (2.36 + .05 * v), top(u, 1) * (1 - v) + .12 * v + .02 * math.sin(u * 17) * v, 2.24 + (.03 + f(u)) * math.sin(v * 2.2)), 26, 5, OWNT, lambda u, v: .88 + 3 * f(u))
    for s in (-1, 1): K.sheet(lambda u, v: V(s * (1.18 + (.02 + f(u)) * math.sin(v * 2.2)), top((1 + s) / 2, u) * (1 - v) + .12 * v, 1.0 + 1.24 * u), 10, 4, OWNT, lambda u, v: .84)
    K.tube([(-1.24, .62, 1.0), (-1.24, .60, 2.30), (1.24, .64, 2.30), (1.24, .62, 1.0)], .006, C('#d8d2c0', 8), 4)
@piece
def juicer(K, G):      # (the press, the mixer, a steel jug)
    K.box(-.14, .14, 0, .30, -.16, .16, C('#c9cccb', -2), .02); K.tube([(0, .30, 0), (0, .62, 0)], .022, STL, 9); K.lathe(0, .06, [(.02, .36), (.075, .40), (.085, .43), (.07, .435), (.02, .41)], GAL, 14); K.tube([(0, .60, 0), (.05, .66, .10), (.10, .78, .30)], .012, STL, 7); K.lathe(.10, .30, [(.001, .75), (.022, .76), (.022, .80), (.001, .81)], BLK, 8); K.lathe(0, .06, [(.055, .50), (.06, .55), (.02, .58)], GAL, 12)
    K.box(.24, .42, 0, .16, -.10, .10, C('#2a2c2e', -4), .02); K.lathe(.33, 0, [(.055, .16), (.075, .38), (.078, .385)], C('#c4d2d2', 16), 12); K.lathe(.33, 0, [(.08, .385), (.07, .41), (.001, .415)], BLK, 12); K.lathe(-.32, .02, [(.06, 0), (.065, .01), (.065, .22), (.07, .23), (.055, .225), (.05, .1), (.001, .1)], GAL, 14)
@piece
def mhole(K, G):       # (the ringed iron cover in the asphalt)
    K.lathe(0, 0, [(.36, .0), (.36, .010), (.32, .012), (.001, .012)], C('#4a4643', 0), 28)
    if not kit.LO: [K.ring((0, .012, 0), r, .007, C('#5a5551', -2), 'y', 28, 5) for r in (.07, .13, .19, .25, .31)]
# ---- the houses' side
def shut(K, y0, k=OWN):      # (a roller shutter's slats, 2.6 m wide, from y0 up to 2.62)
    n = max(1, round((2.62 - y0) / .095)); h = (2.62 - y0) / n
    if kit.LO: return K.box(-1.3, 1.3, y0, 2.62, -.02, .0, k, .001)
    for i in range(n): y = y0 + i * h; K.sheet(lambda u, v: V(-1.3 + 2.6 * u, y + h * v, .012 * math.sin(math.pi * v) - .012), 1, 4, k, lambda u, v: .80 + .22 * math.sin(math.pi * v))
def reveal(K):
    for s in (-1, 1): K.box(s * 1.33 - .035, s * 1.33 + .035, 0, 2.70, -.05, .05, C('#8a857b', 1), .004)
    K.box(-1.40, 1.40, 2.62, 2.96, -.05, .20, C('#9a958a', 1), .008); K.box(-1.40, 1.40, 0, .05, -.05, .06, C('#8d877b', 6), .006)
@piece
def shutC(K, G): reveal(K); shut(K, .05); K.box(-1.28, 1.28, .05, .11, -.02, .025, STL, .003); K.box(-.05, .05, .13, .19, .0, .03, STL, .004)
@piece
def shutH(K, G): reveal(K); shut(K, 1.35); K.box(-1.28, 1.28, 1.32, 1.37, -.02, .025, STL, .003)
@piece
def shop(K, G):        # (an open shop's room behind the opening, 2.6 m deep: tiles to 1.6 m, plaster over; the shutter rolled up)
    reveal(K); T, P = C('#cfd2cc', 15), C('#c9c0aa', 5); d = -2.6
    for y0, y1, k in ((0, 1.6, T), (1.6, 2.95, P)):
        K.flat([(-1.3, y0, d), (1.3, y0, d), (1.3, y1, d), (-1.3, y1, d)], k); K.flat([(-1.3, y0, 0), (-1.3, y0, d), (-1.3, y1, d), (-1.3, y1, 0)], k); K.flat([(1.3, y0, d), (1.3, y0, 0), (1.3, y1, 0), (1.3, y1, d)], k)
    K.flat([(-1.3, .012, 0), (1.3, .012, 0), (1.3, .012, d), (-1.3, .012, d)], C('#8f897c', 15)); K.flat([(-1.3, 2.95, d), (1.3, 2.95, d), (1.3, 2.95, 0), (-1.3, 2.95, 0)], C('#b8b2a2', 5))
    for z in (-.7, -1.9): K.box(-.6, .6, 2.88, 2.94, z - .05, z + .05, WHT, .006); G.tube([(-.56, 2.865, z), (.56, 2.865, z)], .015, LIT, 6)
@piece
def rail(K, G):        # (the butcher's rail with hooks; y 2.05)
    K.tube([(-1.2, 2.1, 0), (1.2, 2.1, 0)], .014, GAL, 6); [K.tube([(x, 2.1, 0), (x, 2.02, 0), (x + .02, 1.99, .01), (x + .035, 2.02, 0)], .004, GAL, 4) for x in np.linspace(-1.05, 1.05, 8)]
    for i in range(5):
        x = -.9 + i * .45; K.lathe(x, 0, [(.02, 1.18), (.075, 1.24), (.10, 1.45), (.085, 1.70), (.045, 1.90), (.015, 2.0)], (lin(['#9c3a34', '#a8483e', '#d8b894'][i % 3]), 9), 9)
@piece
def acu(K, G):         # (an old air conditioner on brackets, its pipe down the wall)
    K.box(-.40, .40, 0, .56, .10, .40, C('#c4beae', 1), .02); K.ring((-.08, .28, .402), .20, .008, C('#8a867c', -4), 'z', 20, 5); [K.ring((-.08, .28, .403), r, .005, C('#8a867c', -4), 'z', 16, 4) for r in (.06, .11, .155)]; K.tube([(-.08, .28, .398), (-.08, .28, .402)], .195, BLK, 16)
    for s in (-1, 1): K.box(s * .3 - .02, s * .3 + .02, -.04, 0, 0, .40, STL, .003); K.beam((s * .3, -.30, .01), (s * .3, -.03, .36), .02, .02, STL)
    K.tube([(.36, .10, .12), (.52, .06, .04), (.54, -.6, .03), (.54, -2.2, .03)], .018, C('#bdb7a8', -4), 6, .08)
@piece
def wires(K, G):       # (a bundle of cables across the street: 1 m, set to length)
    for i in range(5): a = i * 1.3; K.tube([V(u - .5, -.055 * math.sin(math.pi * u) * (1 + .5 * h01(i, 1)) + .006 * math.sin(a), .012 * math.cos(a) * 3 + .02 * i * (u - .5)) for u in np.linspace(0, 1, 9)], .0045, BLK, 3, caps=False)
@piece
def meter(K, G):       # (the electricity boxes and conduits on a wall)
    K.box(-.22, .22, 0, .60, .0, .16, C('#a8a496', 1), .01); K.box(-.19, .19, .03, .57, .16, .168, C('#b4b0a2', 1), .004); K.box(.30, .62, .12, .52, 0, .12, C('#8f8b80', 1), .01)
    for x, h in ((-.12, 2.4), (.0, 1.9), (.42, 2.6)): K.tube([(x, .6, .05), (x, .6 + h, .05), (x + .5, .6 + h + .12, .05)], .014, C('#77746b', -4), 5, .08)
@piece
def board(K, G): K.box(-.5, .5, -.5, .5, -.03, 0, C('#8a867c', 1), .004)      # (the sign's box, set to size; its writing is the game's)
@piece
def litter(K, G):      # (outer leaves of lettuce and cabbage, stalks, a flattened box's corner, a squashed cup: about 1.4 m)
    R = random.Random(11); ks = [C('#5c6b3a', 10), C('#6f7a48', 10), C('#4b5530', 10), C('#7d7650', 10), C('#6a5a40', 3), C('#8a8478', 3)]
    for i in range(26 if not kit.LO else 8):
        q = R.uniform(0, TAU); r = .75 * R.random() ** .8; x, z = math.cos(q) * r, math.sin(q) * r; k = ks[int(R.random() ** 1.7 * 6)]; s = R.uniform(.025, .085); a = R.uniform(0, TAU); d = V(math.cos(a), 0, math.sin(a)); e = V(-d[2], 0, d[0]); p = V(x, .005, z); n = 7; P = [p + V(0, .008, 0)]
        for j in range(n): t = j * TAU / n; f = s * (1 + .35 * R.uniform(-1, 1)); P.append(p + d * (math.cos(t) * f * 1.35) + e * (math.sin(t) * f * .8) + V(0, R.uniform(0, .022), 0))
        K.smooth(P, [(0, 1 + (j + 1) % n, 1 + j) for j in range(n)], k)
@piece
def trays(K, G):       # (the spice seller's tubs, two rows of four: tops y .86 z 1.96 and y 1.02 z 1.45; x every .57)
    K.box(-1.17, 1.17, .50, .53, 1.18, 2.24, WOODD, .004); K.box(-1.17, 1.17, .53, .69, 1.18, 1.70, WOODD, .004); legs(K, 1.12, 1.22, 2.18, .5); K.box(-1.18, 1.18, .44, .62, 2.24, 2.265, WOOD, .004)
    for r, (y, z) in enumerate(((.53, 1.96), (.69, 1.45))):
        for i in range(4):
            x = -.855 + i * .57; k = C(['#d8d4c8', '#2f6a9a', '#d8d4c8', '#c8bfae'][(i + r) % 4], -4); a, b, d, e, h = .235, .265, .19, .215, .33
            for s in (-1, 1):
                q = [(x - a, y, z + s * d), (x + a, y, z + s * d), (x + b, y + h, z + s * e), (x - b, y + h, z + s * e)]; K.flat(q if s > 0 else q[::-1], k); q = [(x + s * a, y, z - d), (x + s * a, y, z + d), (x + s * b, y + h, z + e), (x + s * b, y + h, z - e)]; K.flat(q if s < 0 else q[::-1], k); K.box(x - b - .008, x + b + .008, y + h - .015, y + h + .006, z + s * e - .008, z + s * e + .008, k, .002); K.box(x + s * b - .008, x + s * b + .008, y + h - .015, y + h + .006, z - e, z + e, k, .002)
@piece
def parasol(K, G):     # (a big sunshade, eight panels, every other one white)
    K.tube([(0, 0, 0), (0, 2.75, 0)], .022, C('#b8b2a4', 1), 9); K.lathe(0, 0, [(.24, 0), (.24, .06), (.04, .10), (.03, .30)], C('#7f7a70', 6), 14); n = 8; p = lambda a, r: V(math.sin(a) * r * 1.35, 2.72 - .52 * r - .10 * r * r, math.cos(a) * r * 1.35)
    for i in range(n):
        a0, a1 = i * TAU / n, (i + 1) * TAU / n; k = OWNT if i % 2 else C('#e4e0d4', 2); K.sheet(lambda u, v: p(a0, max(.01, v)) * (1 - u) + p(a1, max(.01, v)) * u - V(0, .05 * math.sin(math.pi * u) * v, 0), 4, 5, k); K.sheet(lambda u, v: p(a0, 1) * (1 - u) + p(a1, 1) * u - V(0, .05 * math.sin(math.pi * u) + .15 * v, 0), 4, 1, k); K.tube([p(a0, .02) - V(0, .02, 0), p(a0, .98) - V(0, .015, 0)], .006, GAL, 4, caps=False); K.tube([V(0, 1.95, 0), p(a0, .5) - V(0, .02, 0)], .005, GAL, 4, caps=False)
@piece
def locker(K, G):      # (a shut stall: the tin box the counter becomes, its doors folded and locked, papers stuck to it; 2.3 x 1.42 x 1.1, front at z 2.25)
    z0, z1 = 1.12, 2.25; K.box(-1.15, 1.15, .06, 1.40, z0, z1 - .02, OWN, .012); K.box(-1.17, 1.17, 1.38, 1.425, z0 - .02, z1 + .01, OWN, .01); K.box(-1.13, 1.13, 0, .07, z0 + .03, z1 - .06, BLK, .003)
    if kit.LO: return
    for i in range(4):
        a = -1.13 + i * .567; K.box(a, a + .553, .09, .74, z1 - .022, z1 - .004, OWN, .004); K.box(a, a + .553, .755, 1.365, z1 - .022, z1 - .004, OWN, .004)
        for y in (.15, .66, .82, 1.28): K.box(a - .004, a + .05, y, y + .05, z1 - .006, z1 + .004, GAL, .002)
    for x in (-.57, .57): K.box(x - .17, x + .17, .70, .735, z1 - .004, z1 + .012, GAL, .003); K.box(x - .025, x + .025, .64, .705, z1, z1 + .022, C('#8a7a4a', -2), .004)
    R = random.Random(5)
    for i in range(9):
        x, y, w, h = R.uniform(-1.05, .9), R.uniform(.35, 1.1), R.uniform(.10, .2), R.uniform(.12, .26); K.flat([(x, y, z1 + .001 + i * .0006), (x + w, y + R.uniform(-.01, .01), z1 + .001 + i * .0006), (x + w, y + h, z1 + .001 + i * .0006), (x, y + h, z1 + .001 + i * .0006)], C(['#d9d4c6', '#c9b46a', '#cfd6d8', '#b8604a'][R.randrange(4)], 3))
@piece
def moped(K, G):       # (a delivery scooter of no make, a box behind; wheels on the ground, its front to +z, 1.85 m long)
    def wheel(z):
        n = 20
        for s in (-1, 1):
            K.smooth([V(s * (.055 if j else .035), .23 + math.cos(i * TAU / n) * r, z + math.sin(i * TAU / n) * r) for j, r in ((0, .235), (1, .205), (1, .150)) for i in range(n)], [((a * n + i), (a * n + (i + 1) % n), ((a + 1) * n + (i + 1) % n), ((a + 1) * n + i))[::s] for a in range(2) for i in range(n)], BLK)
            K.smooth([V(s * .03, .23 + math.cos(i * TAU / n) * r, z + math.sin(i * TAU / n) * r) for r in (.155, .02) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i)[::s] for i in range(n)], GAL)
        K.smooth([V(s * .035, .23 + math.cos(i * TAU / n) * .235, z + math.sin(i * TAU / n) * .235) for s in (-1, 1) for i in range(n)], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], BLK)
    wheel(-.60); wheel(.62)
    prof = [(-.78, .52, .14), (-.62, .74, .17), (-.30, .78, .17), (-.02, .70, .16), (.05, .40, .15)]     # (z, top, half width: the tail and the seat's body)
    P = [V(s * w, y, z) for z, t, w in prof for s, y in ((-1, .34), (-1, t), (1, t), (1, .34))]; K.smooth(P, [(i * 4 + a, i * 4 + b, i * 4 + 4 + b, i * 4 + 4 + a) for i in range(4) for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))] + [(3, 2, 1, 0), (16, 17, 18, 19)], OWN)
    K.box(-.16, .16, .77, .85, -.62, .02, BLK, .03); K.box(-.17, .17, .26, .33, .0, .42, BLK, .01)
    K.sheet(lambda u, v: V((u - .5) * (.40 - .10 * v), .30 + .62 * v, .44 + .02 * math.cos((u - .5) * 3) - .10 * v), 5, 4, OWN); K.box(-.13, .13, .84, .98, .30, .42, OWN, .03); K.box(-.07, .07, .86, .94, .41, .44, C('#e8e6da', 9), .02)
    for s in (-1, 1): K.tube([(s * .05, .90, .36), (s * .33, 1.00, .26)], .014, BLK, 7); K.tube([(s * .20, .96, .32), (s * .28, 1.22, .34)], .006, BLK, 5); K.obox((s * .29, 1.25, .34), (.11, .07, .015), C('#9aa4aa', -2)) if hasattr(K, 'obox') and False else K.box(s * .29 - .05, s * .29 + .05, 1.21, 1.28, .335, .35, BLK, .01); K.tube([(s * .06, .75, .40), (s * .07, .23, .62)], .018, GAL, 7)
    K.box(-.11, .11, .46, .50, .42, .86, OWN, .02); K.box(-.23, .23, .90, 1.32, -.98, -.52, C('#c8402a', 14), .03); K.box(-.18, .18, .84, .90, -.92, -.42, BLK, .005); K.box(-.05, .05, .62, .68, -.80, -.77, C('#8a1414', 9), .005); K.tube([(.13, .30, .0), (.16, .30, -.70)], .035, GAL, 8)

# ---- what makes a row of stalls one dark shed: a wall behind each, one long tin roof, awnings on arms that nearly meet over the walkers
@piece
def rowR(K, G):        # (the row's roof: from the houses to over the counter; each a little over the next)
    tin(K, -1.27, 1.27, -2.3, 3.72, 2.62, 3.08); k = C('#5a5148', 1)
    for z in (-1.6, -.2, 1.1, 2.5): y = 3.72 - (z + 2.3) / 4.92 * .64 - .05; K.box(-1.26, 1.26, y - .03, y + .02, z - .02, z + .02, k, .004)
    for x in (-1.2, 0): K.beam((x, 3.62, -2.2), (x, 2.99, 2.58), .035, .07, k)
def arms(K, G, stripe):
    n = 12; q = lambda v, x: V(x, 3.06 - .46 * v - .07 * math.sin(math.pi * v) + .010 * math.sin(x * 9), 2.30 + 1.62 * v)
    for i in range(n):
        x0, x1 = -1.25 + i * 2.5 / n, -1.25 + (i + 1) * 2.5 / n; k = OWNT if not stripe or i % 2 == 0 else C('#ddd8ca', 2)
        K.sheet(lambda u, v: q(v, x0 + (x1 - x0) * u), 2, 6, k, lambda u, v: .90 + .10 * math.sin(v * 9 + x0 * 5))
        K.sheet(lambda u, v: q(1, x0 + (x1 - x0) * u) + V(0, -v * (.15 + .07 * math.sin(math.pi * u)), .012 + .02 * math.sin(x0 * 7 + u * 2) * v), 4, 2, k, lambda u, v: .94)
    K.tube([(-1.25, 2.60, 3.92), (1.25, 2.60, 3.92)], .022, C('#c9c6bc', 1), 7); K.tube([(-1.25, 3.07, 2.30), (1.25, 3.07, 2.30)], .035, C('#c9c6bc', 1), 7)
    for s in (-1, 1): K.tube([(s * 1.05, 3.00, 2.32), (s * .55, 2.76, 3.05), (s * 1.0, 2.60, 3.88)], .017, C('#c9c6bc', 1), 6)
@piece
def awnX(K, G): arms(K, G, False)
@piece
def awnZ(K, G): arms(K, G, True)
@piece
def back(K, G):        # (the wall behind the seller: old painted sheets on battens, a shelf, a fuse box and its wires)
    for i in range(4): x = -1.225 + i * .6125; K.box(x, x + .608, 0, 3.05, .0 + .006 * (i % 2), .02 + .006 * (i % 2), sc(OWN, .75 + .3 * h01(i, 3)), .002)
    for y in (.5, 1.5, 2.5): K.box(-1.225, 1.225, y, y + .05, .026, .055, WOODD, .003)
    K.box(-1.2, 1.2, 2.05, 2.075, .03, .34, WOOD, .003); K.box(.80, 1.02, 1.55, 1.85, .05, .13, C('#a9a89f', -4), .008); K.tube([(.9, 1.85, .07), (.88, 2.4, .05), (.6, 2.75, .06), (-1.2, 2.82, .05)], .009, BLK, 5, .05)
@piece
def backT(K, G):       # (the same for fish, meat and cheese: tiles, a steel shelf, a long lamp over it)
    K.box(-1.225, 1.225, 0, 2.2, 0, .02, C('#dfe2dd', 15), .002); K.box(-1.225, 1.225, 2.2, 3.05, 0, .02, C('#b9b2a2', 5), .002); K.box(-1.15, 1.15, 1.55, 1.575, .02, .30, STL, .003); K.box(-1.15, 1.15, 1.95, 1.975, .02, .28, STL, .003)
    K.box(-.65, .65, 2.40, 2.46, .02, .10, C('#d8d8d2', 1), .006); G.tube([(-.6, 2.39, .08), (.6, 2.39, .08)], .016, LIT, 6)
def ball(K, x, y, z, r, k, n=7): K.lathe(x, z, [(.001, y - r), (r * .7, y - r * .7), (r, y), (r * .7, y + r * .7), (.001, y + r)], k, n)
@piece
def hangN(K, G):       # (a net of oranges on a string: its top at y 0)
    K.tube([(0, 0, 0), (0, -.20, 0)], .006, C('#d8452a', 7), 4); R = random.Random(3)
    for j in range(5):
        w = (.05, .085, .10, .09, .05)[j]; m = (3, 5, 6, 5, 3)[j]
        for i in range(m): a = i * TAU / m + j; ball(K, math.cos(a) * w, -.26 - j * .068, math.sin(a) * w, .040, sc(C('#e87a14', -4), .85 + .3 * R.random()))
    n = 10; f = lambda u, v: V(math.cos(u * TAU + v) * (.012 + .135 * math.sin(math.pi * min(1, v * 1.02)) ** .6), -.18 - .42 * v, math.sin(u * TAU + v) * (.012 + .135 * math.sin(math.pi * min(1, v * 1.02)) ** .6))
    for i in range(n):
        for s in (1, -1): K.tube([V(*(f(i / n, v / 5) * np.array([s, 1, 1]))) for v in range(6)], .0022, C('#d8452a', 7), 3, caps=False)
@piece
def hangB(K, G):       # (bunches of bananas on a pole's hooks: the hooks' top at y 0)
    R = random.Random(8)
    for q in range(3):
        x = -.34 + q * .34; K.tube([(x, 0, 0), (x, -.10, 0)], .004, STL, 4)
        for t in range(2):
            for i in range(7):
                a = i * TAU / 7 + t * .4; r = .10 + .02 * R.random(); y = -.10 - t * .10; k = sc(C('#e2b81e', -4), .85 + .25 * R.random()); c, s = math.cos(a), math.sin(a)
                K.tube([(x + c * .015, y, s * .015), (x + c * r * .8, y - .05, s * r * .8), (x + c * r, y - .13, s * r), (x + c * r * .82, y - .20, s * r * .82)], [.008, .017, .018, .007], k, 6)
@piece
def hangG(K, G):       # (braids of garlic and strings of dried peppers)
    for q in range(4):
        x = -.33 + q * .22; red = q % 2; k = C('#8a1a14' if red else '#ded5c0', -4); R0 = .034 if red else .050; n = 11 if red else 8; st = .55 / n; K.tube([(x, 0, 0), (x, -.62, 0)], .006, C('#a08a5a', 7), 4)
        for i in range(n):
            y = -.08 - i * st
            for a in range(3): t = a * TAU / 3 + i * 1.05; ball(K, x + math.cos(t) * R0 * .62, y - .012 * a, math.sin(t) * R0 * .62, R0 * .72, sc(k, .8 + .3 * h01(i, a, q)), 6)

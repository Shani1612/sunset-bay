"""The seafront's things, each a function that fills a Kit (and G, what glows at night). Origins, sizes and the way each faces are what
city/beach/beach.js places them by: -x is the sea, z runs along the shore. Sizes and looks from the photographs listed in BEACH_LOG.md."""
import math
import numpy as np
from . import kit
from .kit import Kit, lin, V, h01, rot, unit
C = lambda h, m: (lin(h), m)
WHT, CREAM, CON, CONL = C('#e6e2d8', 11), C('#e2d8bc', 12), C('#b5ada0', 3), C('#cbc4b6', 3)
STL, DRK, ALU, GAL = C('#5b6064', -1), C('#2b2e31', -1), C('#c3c7c9', -2), C('#9a9fa1', -2)
WOOD, WOODD, SLAT, HEX, HEXD = C('#a37c54', 4), C('#6d5238', 4), C('#4f4842', 4), C('#a08f74', 4), C('#75654f', 4)
BLK, RUB, GLS = C('#17181a', -4), C('#232425', -4), C('#0c1114', -3)
RED, BLU, YEL, TEAL, OFF = C('#b5382b', -1), C('#2a62a5', -1), C('#e0ac2c', -1), C('#23807c', -1), C('#e9e7e1', -1)
PW = C('#eceae4', -4)
sc = lambda k, f: (tuple(v * f for v in k[0]), k[1]); TAU = math.tau
lerp = lambda a, b, t: a + (b - a) * t

def bolt(K, x, y, z, r=.012, ax='y'):
    with K.at(x, y, z, rx=90 if ax == 'z' else 0, rz=90 if ax == 'x' else 0): K.lathe(0, 0, [(r, 0), (r, .008), (r * .6, .012), (0, .012)], GAL, 6)
def foot(K, x, z, r=.13, t=.014, k=GAL):        # (a post's flange and its bolts)
    K.lathe(x, z, [(r, 0), (r, t), (0, t)], k, 14)
    if not kit.LO:
        for i in range(4): bolt(K, x + math.sin(i * TAU / 4 + .8) * r * .76, t, z + math.cos(i * TAU / 4 + .8) * r * .76)

# ---- the timber umbrella: a steel post, six ribs with struts, lapped boards worn by the salt, a little cap
def hex(K, G):
    R = 2.95; K.lathe(0, 0, [(.34, -.1), (.34, .05), (.30, .09), (0, .09)], CON, 20); foot(K, 0, 0, .17, .105); K.tube([(0, .09, 0), (0, 2.72, 0)], [.075, .06], GAL, 14)
    y0 = lambda t: 3.02 - .40 * t; P = [(math.sin(i / 6 * TAU), math.cos(i / 6 * TAU)) for i in range(6)]
    for i, (s, c) in enumerate(P):
        K.beam((s * .05, y0(0) - .07, c * .05), (s * R, y0(1) - .055, c * R), .055, .10, HEXD); K.tube([(0, 2.12, 0), (s * 1.25, y0(1.25 / R) - .12, c * 1.25)], .021, GAL, 7)
        q = P[(i + 1) % 6]; a, b = V(s * R, 0, c * R), V(q[0] * R, 0, q[1] * R); out = unit(a + b); n = 7 if kit.LO else 17
        for t in (.36, .72): K.beam(a * t + V(0, y0(t) - .04, 0), b * t + V(0, y0(t) - .04, 0), .04, .05, HEXD)
        for j in range(n):                      # (each board lies on the one below it)
            u, v = (j + .02) / n, (j + 1.14) / n; m = (.80 + .42 * h01(i, j)) * (.9 if h01(j, i * 3) < .12 else 1); k = sc(HEX, m); e = .010 * (h01(i, j, 4) - .5); T = .017
            p = [a * v + V(0, y0(v) + T + e, 0), b * v + V(0, y0(v) + T - e, 0), b * u + V(0, y0(u) + .004, 0), a * u + V(0, y0(u) + .004, 0)]; K.flat(p, k)
            if not kit.LO: K.flat([p[0] - V(0, T, 0), p[1] - V(0, T, 0), p[1], p[0]], sc(k, .8)); K.flat([q_ - V(0, T, 0) for q_ in p[::-1]], sc(k, .62))
        K.beam(a * 1.012 + V(0, y0(1) - .05, 0), b * 1.012 + V(0, y0(1) - .05, 0), .022, .14, sc(HEXD, 1.1))
    K.lathe(0, 0, [(.24, 2.985), (.25, 3.0), (.05, 3.10), (0, 3.10)], GAL, 12)
# ---- the northern beaches' umbrella of coloured cloth: six gores sewn on six ribs, a hem, wind in the cloth
def hexc(cols):
    def f(K, G):
        R = 3.0; c = [C(h, 12) for h in cols]; K.lathe(0, 0, [(.34, -.1), (.34, .05), (.30, .09), (0, .09)], CON, 20); foot(K, 0, 0, .17, .105); K.tube([(0, .09, 0), (0, 3.36, 0)], [.07, .055], ALU, 14); K.lathe(0, 0, [(.10, 3.30), (.10, 3.38), (.03, 3.47), (0, 3.47)], ALU, 12)
        q = lambda i, t: V(math.sin(i / 6 * TAU) * R * t, 3.34 - .86 * t + .10 * t * t, math.cos(i / 6 * TAU) * R * t)
        for i in range(6):
            K.tube([q(i, t) - V(0, .025, 0) for t in np.linspace(.03, 1, 6)], .017, ALU, 6); K.tube([(0, 2.55, 0), q(i, .52) - V(0, .03, 0)], .012, ALU, 5)
            def s(u, v, i=i): t = .02 + .98 * v; sag = math.sin(math.pi * u); return lerp(q(i, t), q(i + 1, t), u) + V(0, -.16 * sag * t * t - .012 * math.sin(v * 17 + i * 2) * sag * t, 0) * (1 if v < 1 else 1) - unit(q(i, 1) + q(i + 1, 1)) * V(1, 0, 1) * .20 * sag * max(0, t - .6)
            K.sheet(s, 8, 9, c[i % len(c)], lambda u, v: .93 + .07 * math.sin(u * 25) * (v > .8) - .10 * (min(u, 1 - u) < .07))
            K.sheet(lambda u, v, s=s: s(u, 1) + V(0, -.17 * v * (1 + .10 * math.sin(u * 19 + i)), 0) + unit(s(u, 1) * V(1, 0, 1)) * .03 * math.sin(u * 23 + i) * v, 12, 2, sc(c[i % len(c)], .88))
    return f
# ---- a sun bed: an aluminium frame, a mesh sling, its back raised; a small one's towel and cushion
def lounger(K, z, k, tow=None):
    W = .30; fr = OFF
    for s in (-W, W): K.tube([(-.98, .335, z + s), (.30, .335, z + s), (.93, .80, z + s)], .017, fr, 8, .10); K.tube([(-.80, .33, z + s), (-.86, 0, z + s * 1.05)], .015, fr, 7); K.tube([(.18, .33, z + s), (.30, 0, z + s * 1.05)], .015, fr, 7); K.tube([(.30, 0, z + s * 1.05), (.60, .55, z + s)], .011, fr, 6)
    for x, y in ((-.98, .335), (.93, .80), (-.855, .03), (.292, .03)): K.tube([(x, y, z - W * 1.03), (x, y, z + W * 1.03)], .014, fr, 7)
    def b(u, v):
        x = lerp(-.96, .92, u); y = .335 if x < .24 else .335 + .47 * ((x - .24) / .69) ** 1.12
        return V(x, y + .012 - .035 * math.sin(math.pi * v) * (.6 + .4 * math.sin(u * 9)), z + (v - .5) * 2 * (W - .01))
    K.sheet(b, 14, 5, k, lambda u, v: 1 - .14 * (abs((u * 22) % 1 - .5) < .1))
    if not kit.LO: K.sheet(lambda u, v: b(.80 + .15 * u, .1 + .8 * v) + V(-.02, .030 + .035 * math.sin(math.pi * u) * math.sin(math.pi * v) ** .5, 0), 5, 6, sc(k, 1.18))
def parasol(K, k, x, z, R, y, n=8, k2=None):
    K.lathe(x, z, [(.23, 0), (.23, .06), (.06, .10), (.035, .30), (0, .30)], CONL, 16); K.tube([(x, .1, z), (x, y + .44, z)], .021, OFF, 10); K.lathe(x, z, [(.035, y + .42), (.03, y + .47), (0, y + .50)], OFF, 8)
    q = lambda i, t: V(x + math.sin(i / n * TAU) * R * t, y + .42 - .44 * t + .06 * t * t, z + math.cos(i / n * TAU) * R * t)
    for i in range(n):
        if not kit.LO: K.tube([q(i, .05) - V(0, .015, 0), q(i, .98) - V(0, .015, 0)], .006, ALU, 4); K.tube([(x, y - .12, z), q(i, .45) - V(0, .015, 0)], .005, ALU, 4)
        s = lambda u, v, i=i: lerp(q(i, v * .99 + .01), q(i + 1, v * .99 + .01), u) - V(0, .055 * math.sin(math.pi * u) * v * v, 0); kk = k2 if k2 and i % 2 else k
        K.sheet(s, 4, 5, kk, lambda u, v: .9 + .1 * math.sin(math.pi * u)); K.sheet(lambda u, v, s=s: s(u, 1) - V(0, (.13 - .035 * math.cos(u * TAU)) * v, 0), 6, 1, sc(kk, .9))
def bed(a, b, k):
    def f(K, G): lounger(K, -.5, C(a, 12)); lounger(K, .6, C(b, 12)); parasol(K, k, .5, .05, 1.28, 2.05)
    def night(K, G):        # (stacked, the umbrella tied)
        for z in (-.5, .6):
            for i in range(2):
                y = .06 + i * .17; kk = C(a if i else b, 12); K.box(-.95, .95, y + .06, y + .085, z - .29, z + .29, kk, .01)
                for s in (-.3, .3): K.tube([(-.97, y + .07, z + s), (.95, y + .07, z + s)], .016, OFF, 7)
                for x in (-.8, .3): K.tube([(x, y - .05, z - .3), (x, y + .07, z - .3), (x, y + .07, z + .3), (x, y - .05, z + .3)], .013, OFF, 6, .05)
        K.lathe(.5, .05, [(.23, 0), (.23, .06), (.06, .10), (.035, .30), (0, .30)], CONL, 16); K.tube([(.5, .1, .05), (.5, 2.5, .05)], .021, OFF, 10)
        K.sheet(lambda u, v: V(.5, 0, .05) + V(math.sin(u * TAU), 0, math.cos(u * TAU)) * ((.035 + .075 * v ** .7) * (1 + .22 * math.sin(u * TAU * 8)) * (.72 if abs(v - .62) < .05 else 1)) + V(0, 2.44 - 1.35 * v, 0), 40, 9, k)
    return f, night
# ---- the promenade's great shade: steel frame, round struts, a deck of dark slats, long benches
def pergola(K, G):
    W, y = 6.3, 4.1
    for x in (-2.1, 2.1):
        for z in (-2.6, 0, 2.6):
            K.box(x - .10, x + .10, 0, y, z - .10, z + .10, DRK, .012); K.box(x - .21, x + .21, 0, .022, z - .21, z + .21, STL, .004)
            for a in (-.15, .15):
                for b in (-.15, .15): bolt(K, x + a, .022, z + b, .016)
            K.beam((x, y - .75, z), (x + math.copysign(1.05, x), y + .02, z), .07, .07, DRK)
        K.box(x - .07, x + .07, y + .255, y + .28, -W + .2, W - .2, DRK, .004); K.box(x - .07, x + .07, y, y + .025, -W + .2, W - .2, DRK, .004); K.box(x - .009, x + .009, y + .02, y + .26, -W + .2, W - .2, DRK, .002)
    for i in range(8): z = -W + .45 + i * (2 * W - .9) / 7; K.box(-W + .1, W - .1, y + .18, y + .30, z - .035, z + .035, DRK, .006)
    n = 24 if kit.LO else 58
    for i in range(n): x = -W + .08 + i * (2 * W - .16) / (n - 1); K.box(x - .034, x + .034, y + .30, y + .405, -W + .01, W - .01, sc(SLAT, .75 + .5 * h01(i, 3)), .006)
    for s in (-1, 1): K.box(-W, W, y + .15, y + .42, s * W - .025, s * W + .025, DRK, .006); K.box(s * W - .025, s * W + .025, y + .15, y + .42, -W, W, DRK, .006)
    for z in (-1.3, 1.3):
        for i in range(6): K.box(-1.55, 1.55, .42, .462, z - .29 + i * .098, z - .29 + i * .098 + .086, sc(WOODD, .85 + .35 * h01(i, z)), .008)
        for x in (-1.15, 1.15): K.box(x - .11, x + .11, 0, .42, z - .24, z + .24, CON, .02)
# ---- a stretched sail on four masts
def sail(K, G):
    def e(u, v): a, b = 2 * u - 1, 2 * v - 1; return V(a * (3.6 - .55 * (1 - b * b) * .8), 3.1 + 1.5 * a * a - .95 * b * b + .4 * v + .018 * math.sin(u * 26) * (1 - a * a), b * (3.6 - .55 * (1 - a * a)))
    K.sheet(e, 20, 20, CREAM, lambda u, v: .94 - .10 * (abs((u * 5) % 1 - .5) > .47) + .05 * math.sin(v * 7)); r = np.linspace(0, 1, 13)
    for L in ([e(t, 0) for t in r], [e(t, 1) for t in r], [e(0, t) for t in r], [e(1, t) for t in r]): K.tube(L, .016, OFF, 5, caps=False)
    for u, v in ((0, 0), (1, 0), (0, 1), (1, 1)):
        p = e(u, v); a = p * V(1.12, 1, 1.12); b = V(p[0] * 1.17, 0, p[2] * 1.17); a[1] = p[1] + .30; K.tube([b, a], [.085, .06], GAL, 14); foot(K, b[0], b[2], .20, .02); q = a - V(0, .12, 0); K.tube([q, p], .007, GAL, 4); m = lerp(q, p, .5); K.tube([lerp(q, p, .35), lerp(q, p, .65)], .018, GAL, 6); K.flat([p, p + (e(abs(u - .06), v) - p), p + (e(u, abs(v - .06)) - p)], GAL)
        K.tube([a - V(0, .05, 0), V(p[0] * 1.42, 0, p[2] * 1.42)], .007, GAL, 4)
# ---- the lifeguards' house
def rboard(K, x, z, ry, k, k2):        # (a rescue board leaning on the wall: rocker, rails, a stringer, straps)
    with K.at(x, .02, z, ry=ry, rz=-8):
        w = lambda t: .295 * math.sin(math.pi * (.06 + .88 * t)) ** .62; L = 3.0; ro = lambda t: .16 * (2 * t - 1) ** 4; H = lambda t: .065 * (math.sin(math.pi * min(.97, max(.03, t)))) ** .35
        for sg in (1, -1): K.sheet(lambda u, v: V(ro(u) + sg * H(u) * math.sqrt(max(0, 1 - (2 * v - 1) ** 4)), u * L, (2 * v - 1) * w(u)), 22, 8, k, lambda u, v: 1)
        if not kit.LO:
            K.sheet(lambda u, v: V(ro(.1 + .8 * u) - H(.1 + .8 * u) - .003, (.1 + .8 * u) * L, (v - .5) * .05), 14, 1, k2)
            for t in (.35, .55):
                for s in (-1, 1): K.tube([(ro(t) - H(t) - .0, t * L, s * .20), (ro(t) - H(t) - .07, t * L + .10, s * .20), (ro(t) - H(t), t * L + .22, s * .20)], .012, BLK, 5, .05)
def mchair(K, x, y, z, ry, k=PW):      # (the white one-piece plastic chair)
    with K.at(x, y, z, ry=ry):
        for sx in (-1, 1):
            K.tube([(sx * .21, 0, -.24), (sx * .19, .42, -.20), (sx * .235, .64, -.20), (sx * .235, .66, .10), (sx * .215, .62, .20)], [.021, .02, .024, .024, .02], k, 7, .06); K.tube([(sx * .20, 0, .26), (sx * .18, .43, .18), (sx * .20, .86, .30)], [.02, .021, .018], k, 7, .06)
        K.sheet(lambda u, v: V((u - .5) * (.42 - .03 * v), .435 - .022 * math.sin(math.pi * u) * math.sin(math.pi * v) - .015 * v + .02 * (v < .02), lerp(-.23, .19, v)), 7, 7, k); K.sheet(lambda u, v: V((u - .5) * (.37 + .03 * math.sin(v * 3)), .43 + .46 * v - .05 * abs(2 * u - 1) ** 3 * (v > .9), .19 + .11 * v + .035 * (1 - (2 * u - 1) ** 2)), 9, 7, k, lambda u, v: .55 if abs((u * 6) % 1 - .5) < .10 and .12 < v < .86 else 1)
def buoy(K, x, y, z, ax='x', R=.33):
    n = 8 if kit.LO else 32; L = [V(0, math.cos(i / n * TAU) * R, math.sin(i / n * TAU) * R) for i in range(n)]
    with K.at(x, y, z, ry=0 if ax == 'x' else 90):
        for j in range(4):
            a, b = j * n // 4, (j + 1) * n // 4; w = max(1, n // 16); K.tube([L[i % n] for i in range(a, b + 1)], .062, C('#cf4a22', -4), 9, caps=False); K.tube([L[i % n] for i in range(a, a + w + 1)], .066, PW, 9, caps=False)
def flag(K, p, k, w=1.3, h=.85):
    K.sheet(lambda u, v: V(*p) + V(.10 * math.sin(u * 6.5 + v * 1.2) * u + .05 * math.sin(u * 13) * u, h * (1 - v) - .10 * u * u - .02 * math.sin(u * 9), u * w * .96), 14, 6, k)
def guard(K, G):
    b, f = 1.9, 2.02; X0, X1, Z = -1.9, 2.2, 2.0; s, t, r = f + .85, f + 1.95, f + 2.35
    K.box(-2.0, 2.2, 0, b, -2, 2, WHT, .02); K.box(-2.02, 2.22, 0, .22, -2.02, 2.02, C('#8d8a82', 3), .01); K.box(-2.012, 2.212, .95, 1.28, -2.012, 2.012, C('#2f5f9b', 11), .006)
    # (the store's steel door: frame, louvres, handle)
    K.box(-.47, .57, .02, 1.84, 1.99, 2.05, STL, .01); K.box(-.40, .50, .05, 1.77, 2.02, 2.075, C('#6f7a80', -1), .008)
    for i in range(8): K.box(-.22, .32, 1.12 + i * .05, 1.145 + i * .05, 2.07, 2.092, STL, .004)
    K.tube([(.40, .92, 2.07), (.40, .92, 2.13), (.28, .92, 2.13)], .011, ALU, 6, .02)
    # (the deck: planks on beams on galvanised legs with cross ties)
    for z in (-2.6, -.9, .9, 2.6): K.box(-3.5, 2.9, b - .10, f - .045, z - .05, z + .05, WOODD, .008)
    n = 22 if kit.LO else 44
    for i in range(n):
        x = -3.5 + i * 6.4 / n
        for z0, z1 in ([(-2.75, 2.75)] if x < -1.95 or x > 2.15 else [(-2.75, -1.98), (1.98, 2.75)]): K.box(x + .004, x + 6.4 / n - .004, f - .045, f, z0, z1, sc(WOOD, .72 + .4 * h01(i, 8)), .006)
    for x in (-3.3, 2.75):
        for z in (-2.55, 2.55): K.tube([(x, 0, z), (x, b - .08, z)], .06, GAL, 12); foot(K, x, z, .15)
    for z in (-2.55, 2.55): K.tube([(-3.3, .12, z), (-2.02, b - .12, z)], .018, GAL, 6)
    K.tube([(-3.3, .2, -2.55), (-3.3, b - .15, 2.55)], .016, GAL, 6); K.tube([(-3.3, b - .15, -2.55), (-3.3, .2, 2.55)], .016, GAL, 6)
    # (the cabin: boarded below the windows, posts, sills, sliding panes, the shutters swung up under the eaves)
    WB = C('#dcd6c9', 11); K.box(X0, X1, f, s, -Z, Z, WB, .012); K.box(X0, X1, t, r, -Z, Z, WB, .012)
    for y in np.arange(f + .12, s - .02, .12):
        for sx in (X0, X1): K.box(sx - .012, sx + .012, y - .004, y + .10, -Z + .03, Z - .03, sc(WB, .95 + .1 * h01(y, sx)), .005)
        for sz in (-Z, Z): K.box(X0 + .03, X1 - .03, y - .004, y + .10, sz - .012, sz + .012, sc(WB, .95 + .1 * h01(y, sz)), .005)
    for x in (X0 + .06, .15, X1 - .06):
        for z in (-Z + .06, Z - .06): K.box(x - .06, x + .06, s, t, z - .06, z + .06, OFF, .008)
    for z in (-.66, .66):
        for x in (X0 + .06, X1 - .06): K.box(x - .05, x + .05, s, t, z - .05, z + .05, OFF, .008)
    K.box(X0 + .10, X1 - .10, s, t, -Z + .10, Z - .10, GLS, 0); K.box(X0 - .07, X1 + .07, s - .05, s, -Z - .07, Z + .07, OFF, .01)
    for z in (-1.98, 1.98):
        for x0, x1 in ((X0 + .12, .09), (.21, X1 - .12)):
            m = (x0 + x1) / 2; zz = z * .955
            for x in (x0, m, x1): K.box(x - .018, x + .018, s, t, zz - .02, zz + .02, OFF, .004)
            for y in (s + .02, t - .02): K.box(x0, x1, y - .02, y + .02, zz - .02, zz + .02, OFF, .004)
    for x in (X0 + .09, X1 - .09):
        for z0 in (-1.88, -.61, .71):
            for z in (z0, z0 + .585, z0 + 1.17): K.box(x - .02, x + .02, s, t, z - .018, z + .018, OFF, .004)
            for y in (s + .02, t - .02): K.box(x - .02, x + .02, y - .02, y + .02, z0, z0 + 1.17, OFF, .004)
    # (the roof: hipped, clay tiles in rows, a fascia, boards under the eaves, a gutter)
    ex, ez, y1, y2, xa, xb = (-2.75, 3.05), 2.8, r, r + 1.18, -.85, 1.15; TI = C('#99492f', 3)
    q = [V(ex[0], y1, ez), V(ex[1], y1, ez), V(ex[1], y1, -ez), V(ex[0], y1, -ez)]; u, v = V(xa, y2, 0), V(xb, y2, 0); K.flat([p + V(0, .005, 0) for p in q[::-1]], WOODD)
    for a, bb, c, d in ((q[0], q[1], v, u), (q[2], q[3], u, v), (q[1], q[2], v, v), (q[3], q[0], u, u)):
        rows = 5 if kit.LO else 11; nn = unit(np.cross(bb - a, d - a)); al = unit(bb - a); W0 = np.linalg.norm(bb - a)
        for i in range(rows):
            lo, hi = i / rows, min(1, (i + 1.1) / rows); A, B, B2, A2 = lerp(a, d, lo), lerp(bb, c, lo), lerp(bb, c, hi), lerp(a, d, hi); w0, w1 = np.linalg.norm(B - A), np.linalg.norm(B2 - A2)
            if w0 < .05: continue
            m = max(1, round(w0 / (.9 if kit.LO else .23))); st = 6
            if kit.LO: K.flat([A + nn * .05, B + nn * .05, B2, A2], sc(TI, .82 + .3 * h01(i, W0))); continue
            for j in range(m):                  # (one tile: an S across its width, its lower edge up on the row below)
                P = []; col = sc(TI, .72 + .55 * h01(i, j, W0))
                for e, L0, L1, up in ((0, A, B, .050), (1, A2, B2, .012)):
                    for g in range(st + 1): p = (j + g / st) / m; P.append(lerp(L0, L1, p) + nn * (up + .034 * math.sin(g / st * TAU)))
                K.smooth(P, [(g, g + 1, g + 1 + st + 1, g + st + 1) for g in range(st)], col)
                if i == 0 or True: K.flat([P[0] - nn * .02, P[st] - nn * .02, P[st], P[st // 4]], sc(col, .5))
    for a, bb in ((u, v), (q[0], u), (q[3], u), (q[1], v), (q[2], v)):
        L = np.linalg.norm(bb - a); m = max(2, round(L / .36))
        for j in range(m): K.tube([lerp(a, bb, j / m) + V(0, .055, 0), lerp(a, bb, (j + 1.12) / m) + V(0, .035, 0)], [.085, .07], sc(TI, .8 + .4 * h01(j, L)), 9)
    for a, bb in ((q[0], q[1]), (q[1], q[2]), (q[2], q[3]), (q[3], q[0])): K.beam(a - V(0, .05, 0), bb - V(0, .05, 0), .03, .16, OFF)
    K.tube([(ex[0], y1 - .02, ez + .06), (ex[1], y1 - .02, ez + .06)], .05, OFF, 8); K.tube([(X1 + .05, y1 - .05, ez + .04), (X1 + .05, y1 - .30, Z + .05), (X1 + .05, .15, Z + .05)], .035, OFF, 9, .08)
    # (the balcony's rail, the stairs)
    L = [V(X0, f, -2.68), V(-3.42, f, -2.68), V(-3.42, f, 2.68), V(X0, f, 2.68)]
    K.tube([p + V(0, 1.0, 0) for p in L], .026, GAL, 10, .12); K.tube([p + V(0, .52, 0) for p in L], .014, GAL, 7, .08); K.tube([p + V(0, .12, 0) for p in L], .014, GAL, 7, .08)
    for p in [L[0], L[1], V(-3.42, f, -.9), V(-3.42, f, .9), L[2], L[3]]: K.tube([p, p + V(0, .99, 0)], .021, GAL, 8)
    for i in range(10): y = f * (i + 1) / 11; x = 5.35 - i * .262; K.box(x - .14, x + .14, y - .04, y, -.52, .52, sc(WOOD, .8 + .35 * h01(i, 2)), .008)
    for z in (-.56, .56):
        K.beam((5.55, -.05, z), (2.85, f - .02, z), .05, .20, STL); K.tube([(5.45, .06, z), (5.45, .98, z), (2.87, f + .98, z), (2.87, f, z)], .021, GAL, 8, .10)
        K.tube([(5.45, .55, z), (2.87, f + .5, z)], .012, GAL, 6); K.tube([(4.16, f / 2, z), (4.16, f / 2 + .98, z)], .018, GAL, 7)
    # (flags, loudspeakers, a floodlight, ring buoys, boards, chairs, a cooler)
    K.tube([(-3.25, b, 2.5), (-3.25, f + 5.25, 2.5)], [.032, .02], ALU, 10); K.lathe(-3.25, 2.5, [(.035, f + 5.25), (.035, f + 5.30), (0, f + 5.33)], ALU, 8); flag(K, (-3.25, f + 4.35, 2.5), C('#ece9e2', 12))
    for z in (-1.1, 1.1):
        with K.at(-2.85, r - .12, z, ry=-90): K.lathe(0, 0, [(0, 0)], GAL, 6) if 0 else None; K.tube([(0, 0, -.28), (0, 0, 0)], .07, STL, 10); K.tube([(0, 0, 0), (0, 0, .10), (0, 0, .22)], [.05, .09, .17], C('#c9ccc9', -4), 16, caps=False); K.tube([(0, 0, .03), (0, 0, .12)], [.035, .05], STL, 8)
    buoy(K, X0 - .085, f + .43, -1.35); buoy(K, .85, 1.45, Z + .09, 'z')
    rboard(K, 2.62, 1.3, 0, YEL, RED); rboard(K, 2.62, -1.42, 0, RED, OFF); mchair(K, -2.75, f, -.75, 80); mchair(K, -2.75, f, .55, 95); K.box(-2.35, -1.98, f, f + .36, 1.35, 1.85, C('#2f69a8', -4), .03); K.box(-2.37, -1.97, f + .36, f + .42, 1.33, 1.87, PW, .02)
    K.box(1.2, 1.95, 1.05, 1.60, -2.36, -2.03, OFF, .02); K.lathe(0, 0, [(0, 0)], OFF, 3) if 0 else None
    with K.at(1.48, 1.325, -2.365, rx=-90): K.lathe(0, 0, [(.21, 0), (.21, .012), (.19, .02), (.05, .02), (.04, .03), (0, .03)], STL, 20)
    G.box(-.1, .4, t + .10, t + .13, -.65, .65, C('#ffeec0', -4), 0)
def guard_shut(K, G):        # (its shutters, down at night: corrugated)
    f = 2.02; X0, X1, Z = -1.9, 2.2, 2.0; s, t = f + .85, f + 1.95; k = C('#aeb0ac', -1)
    for z in (-Z - .03, Z + .03): K.sheet(lambda u, v: V(lerp(X0 + .08, X1 - .08, u), lerp(s, t, v), z + .014 * math.sin(v * 70)), 1, 44, k)
    for x in (X0 - .03, X1 + .03): K.sheet(lambda u, v: V(x + .014 * math.sin(v * 70), lerp(s, t, v), lerp(-Z + .08, Z - .08, u)), 1, 44, k)
# ---- a restaurant's shade on the sand: posts, a frame, cloth over it, tables and chairs, bulbs
def food(K, G):
    W, y = 2.6, 2.75
    for x in (-W + .12, W - .12):
        for z in (-W + .12, W - .12):
            K.tube([(x, 0, z), (x, y - .04, z)], [.062, .052], WOODD, 9)
            for a, c in ((-1, 0), (0, -1)): K.tube([(x, y - .62, z), (x + a * math.copysign(.55, x), y - .06, z + c * math.copysign(.55, z))], .03, WOODD, 6)
    for s in (-1, 1): K.beam((-W - .1, y, s * (W - .12)), (W + .1, y, s * (W - .12)), .06, .13, WOOD); K.beam((s * (W - .12), y + .02, -W - .1), (s * (W - .12), y + .02, W + .1), .06, .13, WOOD)
    for i in range(5): x = -W + .3 + i * (2 * W - .6) / 4; K.beam((x, y + .10, -W - .15), (x, y + .10, W + .15), .045, .07, sc(WOOD, .9))
    K.sheet(lambda u, v: V((u - .5) * 2 * (W + .08), y + .15 - .13 * abs(math.sin(u * math.pi * 4)) ** .7 * (.6 + .4 * math.sin(math.pi * v)) + .012 * math.sin(v * 21 + u * 9), (v - .5) * 2 * (W + .12 + .03 * math.sin(u * 25))), 24, 10, CREAM, lambda u, v: .93 + .07 * math.sin(u * 50))
    for j, (x, z) in enumerate(((-1.25, -1.25), (1.25, -1.25), (-1.25, 1.25), (1.25, 1.25))):
        for i in range(6): K.box(x - .40, x + .40, .715, .742, z - .40 + i * .134, z - .40 + i * .134 + .126, sc(WOOD, .85 + .3 * h01(i, j)), .005)
        K.lathe(x, z, [(.27, 0), (.27, .015), (.05, .045), (.032, .08), (.032, .69), (.12, .70), (.12, .714), (0, .714)], DRK, 18)
        for s in (-1, 1): mchair(K, x + .03 * j, 0, z + s * .68, (0 if s > 0 else 180) + 14 * (h01(j, s) - .5))
        if not kit.LO:
            K.lathe(x + .12, z - .08, [(.028, .742), (.036, .86), (.034, .86), (.026, .75), (0, .75)], C('#cfd8d6', -2), 10); K.lathe(x - .16, z + .10, [(.035, .742), (.04, .75), (.04, .93), (.018, .99), (.018, 1.04), (0, 1.04)], C('#2d5c3e', -3), 10); K.lathe(x + .02, z + .2, [(.09, .742), (.13, .765), (.12, .765), (.08, .75), (0, .75)], PW, 14)
    for i in range(7):
        t = i / 6 * 2 - 1
        for a, c in ((1, 0), (0, 1)):
            X, Y, ZZ = t * W * .94 * a, y - .13 - .24 * (1 - t * t), t * W * .94 * c
            if i < 6: t2 = (i + 1) / 6 * 2 - 1; K.tube([(X, Y + .05, ZZ), (t2 * W * .94 * a, y - .08 - .24 * (1 - t2 * t2), t2 * W * .94 * c)], .005, BLK, 3, caps=False)
            K.lathe(X, ZZ, [(.014, Y), (.014, Y + .05), (0, Y + .05)], BLK, 6); G.lathe(X, ZZ, [(0, Y - .075), (.026, Y - .06), (.033, Y - .035), (.013, Y)], C('#ffd9a0', -4), 8)
def tent(col):
    def f(K, G):
        W, y = 1.45, 1.95; c = C(col, 12); hh = lambda u, v: y + .14 - .34 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2) + .012 * math.sin(u * 17 + v * 9)
        for x in (-W, W):
            for z in (-W, W): K.tube([(x * 1.04, 0, z * 1.04), (x, y + .13, z)], .014, ALU, 8); K.tube([(x, y + .08, z), (x * 1.75, 0, z * 1.75)], .0035, OFF, 3); K.lathe(x * 1.75, z * 1.75, [(.10, 0), (.12, .06), (.07, .13), (0, .15)], sc(c, .8), 8)
        K.sheet(lambda u, v: V((u - .5) * 2 * W * (1.04 - .10 * math.sin(math.pi * v)), hh(u, v), (v - .5) * 2 * W * (1.04 - .10 * math.sin(math.pi * u))), 16, 16, c, lambda u, v: .88 if min(u, v, 1 - u, 1 - v) < .05 else 1)
    return f
def bulbs(K, G):
    L = 9; K.tube([(0, -.6, -L / 2), (0, 3.72, -L / 2)], [.05, .035], DRK, 10); K.lathe(0, -L / 2, [(.05, 3.72), (.05, 3.76), (0, 3.78)], DRK, 8); f = lambda j: V(0, 3.65 - .55 * (1 - (j / 4.5 - 1) ** 2), (j / 9 - .5) * L)
    K.tube([f(j) for j in np.linspace(0, 9, 28)], .008, BLK, 4, caps=False)
    for i in range(18): p = f(i * .5 + .25); K.lathe(0, p[2], [(.016, p[1] - .07), (.016, p[1]), (0, p[1])], BLK, 6); G.lathe(0, p[2], [(0, p[1] - .155), (.026, p[1] - .14), (.034, p[1] - .11), (.014, p[1] - .07)], C('#ffd090', -4), 8)
# ---- the round concrete-white shade with its bench
def disc(K, G):
    y, R = 2.9, 1.72; foot(K, 0, 0, .19, .02); K.tube([(0, 0, 0), (0, y, 0)], [.07, .058], OFF, 14)
    K.lathe(0, 0, [(.06, y - .10), (.5, y - .035), (R - .03, y - .015), (R, y + .005), (R, y + .035), (R - .03, y + .05), (.4, y + .105), (0, y + .12)], OFF, 36)
    if not kit.LO:
        for i in range(8): a = i / 8 * TAU; K.beam((math.sin(a) * .07, y - .10, math.cos(a) * .07), (math.sin(a) * (R - .12), y - .03, math.cos(a) * (R - .12)), .012, .05, OFF)
    n = 12 if kit.LO else 30
    for i in range(n):
        a = i / n * TAU; w = .038 if not kit.LO else .10
        with K.at(0, 0, 0, ry=math.degrees(a)): K.box(-w, w, .43, .468, .52, .97, sc(WOOD, .8 + .35 * h01(i, 5)), .008)
    for r in (.62, .87): K.ring((0, .405, 0), r, .018, DRK, 'y', 28, 7)
    for i in range(4): s, c = math.sin(i * TAU / 4 + .4), math.cos(i * TAU / 4 + .4); K.tube([(s * .62, 0, c * .62), (s * .62, .405, c * .62)], .022, DRK, 8); K.tube([(s * .87, 0, c * .87), (s * .87, .405, c * .87)], .022, DRK, 8)
def bench(K, G):
    for z in (-.82, .82):
        K.tube([(-.26, 0, z), (-.29, .40, z), (.18, .385, z), (.30, .92, z)], .021, DRK, 8, .07); K.tube([(.24, 0, z), (.16, .39, z)], .021, DRK, 8); K.tube([(-.27, .40, z), (-.25, .64, z), (.23, .645, z)], .017, DRK, 8, .07)
        for x in (-.26, .24): K.box(x - .05, x + .05, 0, .01, z - .04, z + .04, DRK, .003)
    for i in range(6): K.box(-.31 + i * .083, -.31 + i * .083 + .070, .42 - .004 * i, .452 - .004 * i, -1.05, 1.05, sc(SLAT, .85 + .45 * h01(i, 1)), .008)
    for i in range(5):
        y = .505 + i * .085; x = .215 + i * .0195
        with K.at(x, y, 0, rz=-13): K.box(0, .026, 0, .071, -1.05, 1.05, sc(SLAT, .85 + .45 * h01(i, 6)), .008)
def binn(K, G):
    K.lathe(0, 0, [(.20, 0), (.20, .05), (.255, .07), (.262, .10), (.285, .86), (.295, .88), (.295, .91), (.27, .92), (.25, .985), (.17, 1.0), (.165, .97), (.165, .80), (0, .80)], STL, 28); n = 28
    if not kit.LO:
        for i in range(n):
            a = i / n * TAU
            with K.at(0, 0, 0, ry=math.degrees(a)): K.beam((0, .12, .268), (0, .84, .290), .040, .010, sc(SLAT, .9 + .5 * h01(i, 9)), .003, (0, 0, 1))
def shower(K, G):
    K.lathe(0, 0, [(1.0, -.05), (1.0, .045), (.97, .06), (.20, .035), (0, .035)], CON, 36); K.lathe(0, 0, [(.15, .036), (.15, .042), (0, .042)], GAL, 16); K.box(-.155, .155, .03, 2.12, -.155, .155, CONL, .03); K.box(-.175, .175, 2.12, 2.17, -.175, .175, C('#2a62a5', -1), .015); K.box(-.157, .157, 1.45, 1.60, -.157, .157, C('#2f7fae', -3), .004)
    for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        K.tube([(x * .15, 1.98, z * .15), (x * .46, 2.05, z * .46), (x * .52, 1.90, z * .52)], .013, ALU, 9, .10)
        with K.at(x * .52, 1.90, z * .52, rx=-14 * z, rz=14 * x): K.lathe(0, 0, [(0, -.055), (.055, -.055), (.058, -.045), (.02, -.01), (.016, .02)], ALU, 14)
        with K.at(x * .155, 1.10, z * .155, ry=90 * x if x else (0 if z > 0 else 180)): K.tube([(0, 0, 0), (0, 0, .02)], .045, ALU, 14); K.tube([(0, 0, .02), (0, 0, .055)], .026, ALU, 12)
def cabin(K, G):
    B = C('#2f6da6', -1)
    for x in (-.95, 0, .95):
        for z in (-.55, .55): K.box(x - .025, x + .025, 0, 2.08, z - .025, z + .025, GAL, .005)
        K.box(x - .012, x + .012, .30, 1.88, -.53, .53, B, .004)
    for z in (-.55, .55): K.box(-.98, .98, 2.03, 2.08, z - .025, z + .025, GAL, .005)
    n = 6 if kit.LO else 14
    for i in range(n):
        y = .30 + i * 1.58 / n; h = 1.58 / n - .012
        for a, b in ((-.92, -.03), (.03, .92)): K.box(a, b, y, y + h, .535, .56, OFF, .004); K.box(a + .03, b - .03, y, y + h, -.565, -.54, B if a < 0 else OFF, .004)
    for a in (-.92, .03): K.box(a + .08, a + .81, .42, .455, .22, .50, WOOD, .01); K.tube([(a + .72, 1.05, -.57), (a + .72, 1.05, -.62), (a + .72, 1.20, -.62), (a + .72, 1.20, -.57)], .008, ALU, 6, .02)
def tap(K, G):
    K.lathe(0, 0, [(.13, 0), (.13, .02), (.075, .05), (.065, .75), (.09, .86), (.19, .92), (.20, .95), (.185, .955), (.14, .915), (0, .905)], C('#3c6f8e', -1), 24); K.tube([(.15, .93, 0), (.15, 1.10, 0), (.02, 1.10, 0), (.0, 1.05, 0)], .012, ALU, 9, .05); K.lathe(.15, 0, [(.022, .94), (.022, .97), (0, .975)], ALU, 10); K.lathe(0, 0, [(.42, -.04), (.42, .012), (0, .012)], CON, 24)
# ---- the outdoor gym: posts with caps, bars, ladder, benches, on rubber
def gym(K, G):
    B = C('#2c5f97', -1); P = C('#54585c', -1); K.box(-4, 4, -.06, .025, -4, 4, C('#4a4644', -4), .02)
    def p(x, z, h): K.tube([(x, 0, z), (x, h, z)], .05, P, 14); K.lathe(x, z, [(.055, h), (.055, h + .02), (.02, h + .045), (0, h + .045)], BLK, 12); K.lathe(x, z, [(.10, .025), (.10, .04), (.055, .06)], P, 12)
    def bar(a, b, r, k): K.tube([a, b], r, k, 12); [K.lathe(q[0], q[2], [(.062, q[1] - .05), (.062, q[1] + .05)], k, 12) for q in (a, b)]
    for i, h in enumerate((2.1, 2.35, 2.6)):
        for z in (-3 + i * 1.5, -1.5 + i * 1.5): p(-3, z, h + .12)
        bar((-3, h, -3 + i * 1.5), (-3, h, -1.5 + i * 1.5), .017, ALU)
    for z in (-1, -.4): p(0, z, 1.28); p(1.8, z, 1.28); K.tube([(-.28, 1.30, z), (2.08, 1.30, z)], .021, B, 12)
    for x in (2, 3):
        for z in (-3, .6): p(x, z, 2.7)
        K.tube([(x, 2.6, -3), (x, 2.6, .6)], .032, B, 12)
    for i in range(9): K.tube([(2, 2.6, -2.8 + i * .4), (3, 2.6, -2.8 + i * .4)], .016, ALU, 9)
    K.beam((-1.05, .36, 2.45), (.62, .86, 2.45), .42, .045, B, .02); K.tube([(-.95, .02, 2.45), (-.95, .38, 2.45)], .04, P, 10); K.tube([(.5, .02, 2.45), (.5, .80, 2.45)], .04, P, 10); K.tube([(.62, 1.02, 2.2), (.62, 1.02, 2.7)], .03, BLK, 9); K.tube([(.55, .85, 2.45), (.62, 1.02, 2.45)], .02, P, 8)
    for z in (1.7, 3.2): p(2.6, z, 1.5)
    K.box(2.38, 2.82, .50, .55, 1.66, 3.24, B, .02); K.tube([(2.6, 1.2, 1.7), (2.6, 1.2, 3.2)], .017, ALU, 10)
# ---- bicycles
def bike(K, k, e=False):       # (its middle at the bottom bracket, its front to +z)
    r = .335; a, b = V(0, r, .59), V(0, r, -.46); bb, hd, hl, st = V(0, .29, 0), V(0, .83, .41), V(0, .70, .455), V(0, .78, -.20)
    for w in (a, b):
        K.ring(w, r - .024, .024, BLK, 'x', 30, 8); K.ring(w, r - .052, .011, ALU, 'x', 30, 5); K.tube([w - V(.045, 0, 0), w + V(.045, 0, 0)], .022, ALU, 9)
        if not kit.LO:
            for i in range(16): t = i / 16 * TAU; K.tube([w + V(.03 * (-1) ** i, 0, 0), w + V(0, math.cos(t) * (r - .05), math.sin(t) * (r - .05))], .0013, ALU, 3, caps=False)
            K.tube([w + V(0, math.cos(t) * (r + .022), math.sin(t) * (r + .022)) for t in np.linspace(-1.0 if w[2] < 0 else -.3, .9 if w[2] < 0 else .9, 8)], .012, k, 5)
    K.tube([hl, bb], .030 if e else .021, k, 10); K.tube([hd, st - V(0, .12, -.015)], .018, k, 10); K.tube([bb, st], .018, k, 10); K.tube([hl - V(0, .02, 0), hd + V(0, .05, -.02)], .023, k, 10)
    for s in (-1, 1):
        K.tube([bb, b + V(s * .055, 0, 0)], .010, k, 7); K.tube([st - V(0, .10, 0), b + V(s * .055, 0, 0)], .008, k, 7); K.tube([hl - V(s * -.03, .03, 0), a + V(s * .05, .10, -.05), a + V(s * .05, 0, 0)], .012, k, 8, .04)
        K.tube([(s * .02, .955, .33), (s * .13, 1.0, .335), (s * .30, .99, .22)], .011, ALU, 8, .06); K.tube([(s * .21, .993, .275), (s * .31, .988, .215)], .017, BLK, 8)
        t = 1 if s > 0 else -1; K.tube([bb + V(s * .05, 0, 0), bb + V(s * .065, -.15 * t, .07 * t)], .010, ALU, 7); K.box(s * .065 + (0 if s > 0 else -.09), s * .065 + (.09 if s > 0 else 0), .29 - .16 * t, .312 - .16 * t, .07 * t - .03, .07 * t + .03, BLK, .005)
    K.tube([hd + V(0, .05, -.02), (0, .955, .33)], .014, ALU, 8); K.tube([st, (0, .93, -.255)], .013, ALU, 8)
    K.sheet(lambda u, v: V((v - .5) * (.20 * (1 - u) ** .7 + .035), .955 + .03 * (1 - u) ** 3 - .05 * abs(2 * v - 1) ** 2, lerp(-.40, -.12, u)), 8, 6, BLK); K.ring((.045, .29, 0), .085, .006, STL, 'x', 20, 4)
    K.tube([(.045, .375, 0), (.045, r + .035, -.46)], .005, BLK, 4); K.tube([(.045, .205, 0), (.045, r - .035, -.46)], .005, BLK, 4)
    K.box(-.018, .018, .70, .745, -.56, -.52, RED, .006)
    if e: K.obox(lerp(hl, bb, .45) + V(0, .045, .02), rot('x', -42), (.036, .045, .18), BLK, .015); K.tube([b - V(.06, 0, 0), b + V(.05, 0, 0)], .075, DRK, 16)
def bikes(K, G):
    K.box(.02, .42, -.02, .035, -2.45, 2.45, STL, .01); K.box(.06, .36, 0, 1.42, -2.78, -2.46, TEAL, .03); K.box(.028, .062, .92, 1.24, -2.73, -2.51, BLK, .008); K.box(.024, .036, .98, 1.18, -2.70, -2.54, GLS, .002)
    for i in range(5):
        z = -1.8 + i * .95; K.box(.14, .27, .03, .74, z - .065, z + .065, DRK, .02); K.box(.10, .16, .50, .64, z - .045, z + .045, C('#2fae6a', -4), .01)
        if i in (1, 4): continue
        with K.at(-.70, .03, z, ry=90, rz=0):
            with K.at(0, 0, 0, rz=3): bike(K, TEAL)
            K.tube([(-.13, .93, .60), (.13, .93, .60), (.13, .80, .60), (-.13, .80, .60)], .006, STL, 4, 0, False, True); K.box(-.13, .13, .70, .71, .43, .72, STL, .003)
            for q in np.linspace(-.13, .13, 6): K.tube([(q, .70, .72), (q * 1.12, .93, .75)], .003, STL, 3); K.tube([(q, .70, .43), (q * 1.12, .93, .42)], .003, STL, 3)
# ---- what is ridden: the frame at rest; the wheels, the cranks and one pedal are pieces of their own, about their own axles, which the game turns
# (the same places are in city/beach/ride.js: RIDE)
def rideF(K, G):               # (an electric bicycle: fat small wheels, the battery in the down tube, wide bars; the bottom bracket at 0, .285, 0)
    k = C('#25282b', -1); r = .30; a, b, bb = V(0, r, .57), V(0, r, -.50), V(0, .285, 0); ht, hb = V(0, .84, .385), V(0, .66, .447); st, sd = V(0, .67, -.140), V(0, .805, -.185)
    ax = unit(ht - hb); K.tube([hb - ax * .02, ht + ax * .02], .027, k, 14); K.tube([hb - ax * .035, hb - ax * .018], .032, BLK, 12); K.tube([ht + ax * .018, ht + ax * .034], .031, BLK, 12)
    K.tube([hb + V(0, .03, -.01), V(0, .40, .17), bb], .034, k, 12, .05); K.obox(V(0, .515, .235), rot('x', -43), (.034, .036, .15), BLK, .014); K.obox(V(0, .553, .20), rot('x', -43), (.012, .004, .05), C('#3f8f5a', -4), .001)
    K.tube([ht - ax * .03, st - V(0, .05, .0)], .022, k, 12); K.tube([bb, st], .019, k, 12); K.tube([st, sd], .014, ALU, 10); K.tube([st - V(0, .012, 0), st + V(0, .010, 0)], .024, BLK, 10)
    for s in (-1, 1):
        K.tube([bb + V(s * .035, 0, -.02), V(s * .062, .30, -.30), b + V(s * .066, 0, 0)], .012, k, 8, .05); K.tube([st + V(s * .012, -.06, 0), b + V(s * .066, .02, .01)], .009, k, 8)
        K.tube([hb - ax * .05 + V(s * .058, -.01, .004), a + V(s * .058, .13, -.045)], .019, ALU, 10); K.tube([a + V(s * .058, .16, -.055), a + V(s * .058, .0, 0)], .023, k, 10)
        K.tube([(0, 1.005, .325), (s * .10, 1.040, .335), (s * .19, 1.052, .270), (s * .305, 1.045, .115)], .0125, BLK, 9, .05); K.tube([(s * .213, 1.050, .240), (s * .309, 1.045, .110)], .0175, RUB, 11)
        K.tube([(s * .19, 1.040, .292), (s * .235, 1.028, .285), (s * .300, 1.020, .200)], .005, ALU, 6, .02); K.tube([(s * .185, 1.045, .31), (s * .06, .95, .42), (0, .80, .435)], .0035, BLK, 5, .08)
        K.box(s * .058 - .010, s * .058 + .010, r - .018, r + .018, .552, .588, STL, .004); K.box(s * .066 - .010, s * .066 + .010, r - .018, r + .018, -.518, -.482, STL, .004)
    K.tube([hb - ax * .05 + V(-.06, -.012, .004), hb - ax * .05 + V(.06, -.012, .004)], .022, k, 9); K.tube([ht + ax * .03, (0, 1.005, .325)], .017, BLK, 11); K.box(-.032, .032, .985, 1.03, .30, .35, BLK, .008); K.obox(V(.0, 1.062, .325), rot('x', -28), (.036, .004, .022), GLS, .002)
    K.sheet(lambda u, v: V((v - .5) * (.25 * (1 - u) ** .8 + .042), .835 + .022 * (1 - u) ** 3 - .060 * abs(2 * v - 1) ** 2.4, lerp(-.335, -.055, u)), 14, 10, RUB); K.box(-.03, .03, .795, .818, -.26, -.13, BLK, .008)
    for q, z0, a0, a1 in ((b, 1, -1.45, 1.05), (a, 1, -.95, .75)): K.sheet(lambda u, v, q=q, a0=a0, a1=a1: q + V((v - .5) * .066, (r + .030 - .012 * abs(2 * v - 1) ** 2) * math.cos(lerp(a0, a1, u)), (r + .030 - .012 * abs(2 * v - 1) ** 2) * math.sin(lerp(a0, a1, u))), 6 if kit.LO else 16, 4, BLK)
    K.tube([(0, .628, -.52), (0, .640, -.36), st - V(0, .02, 0)], .007, BLK, 6); K.tube([bb - V(.045, 0, 0), bb + V(.045, 0, 0)], .032, ALU, 14); K.box(.050, .056, .388, .393, -.44, -.04, BLK, .001)
    for y0, y1 in ((.375, .352), (.195, .252)): K.tube([(.056, y0, 0), (.056, y1, -.50)], .0045, BLK, 4)
    K.tube([(-.06, .30, -.44), (-.10, .30, -.40), (-.12, .295, -.16)], .008, BLK, 6); K.box(-.022, .022, .625, .665, -.545, -.525, RED, .006); K.tube([(0, .735, .47), (0, .735, .515)], .030, BLK, 14); K.tube([(0, .735, .512), (0, .735, .518)], .026, PW, 14)
    for s in (-1, 1): K.tube([b + V(s * .070, .01, 0), b + V(s * .030, .285, -.15)], .0035, BLK, 5); K.tube([a + V(s * .070, .01, 0), a + V(s * .030, .30, .11)], .0035, BLK, 5)
def rideW(K, G):               # (a wheel: its axle at 0)
    r = .30; K.ring((0, 0, 0), r - .031, .031, RUB, 'x', 20 if kit.LO else 40, 6 if kit.LO else 12); K.ring((0, 0, 0), r - .068, .014, BLK, 'x', 20 if kit.LO else 40, 6); K.tube([(-.05, 0, 0), (.05, 0, 0)], .050, DRK, 16); K.ring((-.044, 0, 0), .078, .003, STL, 'x', 24, 4)
    n = 8 if kit.LO else 20
    for i in range(n): t = i / n * TAU; q = .35 * (-1) ** (i // 2); K.tube([V(.034 * (-1) ** i, math.cos(t + q) * .046, math.sin(t + q) * .046), V(0, math.cos(t) * (r - .062), math.sin(t) * (r - .062))], .0021, STL, 3 if kit.LO else 5, caps=False)
def rideC(K, G):               # (the cranks and the chain ring, about the bottom bracket: the left one, +x, forward)
    for s in (-1, 1): K.tube([(s * .062, 0, 0), (s * .072, 0, s * .08), (s * .078, 0, s * .155)], .0125, ALU, 9, .02); K.tube([(s * .050, 0, 0), (s * .078, 0, 0)], .019, ALU, 12); K.tube([(s * .070, 0, s * .155), (s * .086, 0, s * .155)], .015, ALU, 10)
    K.ring((.056, 0, 0), .090, .0055, STL, 'x', 32, 5)
    for i in range(5): t = i / 5 * TAU; K.tube([(.056, 0, 0), (.056, math.cos(t) * .088, math.sin(t) * .088)], .007, ALU, 6)
def rideP(K, G):               # (a pedal, level: its spindle at 0)
    K.tube([(-.052, 0, 0), (.052, 0, 0)], .008, STL, 8)
    for z in (-.040, .040): K.box(-.050, .050, -.011, .011, z - .008, z + .008, BLK, .004)
    for x in (-.046, 0, .046): K.box(x - .006, x + .006, -.011, .011, -.046, .046, BLK, .003)
    for z in (-.0485, .0485): K.box(-.028, .028, -.006, .006, z - .0015, z + .0015, PW, .001)
def scotF(K, G):               # (an electric scooter: a wide grippy deck, a leaning stem, bars with grips, brake and lamp; its wheels are scotW)
    W = C('#c9ccc8', -1); K.box(-.088, .088, .100, .158, -.36, .36, DRK, .020); K.box(-.078, .078, .158, .164, -.33, .32, RUB, .002)
    for i in range(0 if kit.LO else 15): K.box(-.070, .070, .163, .1665, -.31 + i * .043, -.297 + i * .043, BLK, .001)
    K.tube([(0, .130, .32), (0, .165, .43), (0, .30, .505)], .032, DRK, 12, .06); q0, q1 = V(0, .225, .530), V(0, 1.125, .380); K.tube([q0, V(0, .40, .501), q1], [.029, .027, .022], W, 14); K.tube([V(0, .40, .501), V(0, .45, .4927)], .034, BLK, 12)
    for s in (-1, 1):
        K.tube([(s * .050, .115, .565), (s * .050, .215, .535), (0, .245, .527)], .013, DRK, 9, .03); K.tube([(s * .050, .115, -.50), (s * .055, .135, -.38), (s * .050, .135, -.32)], .013, DRK, 9, .02)
        K.tube([(0, 1.135, .378), (s * .10, 1.150, .372), (s * .31, 1.140, .315)], .0135, BLK, 10, .05); K.tube([(s * .185, 1.147, .350), (s * .312, 1.140, .3145)], .0185, RUB, 12)
    K.tube([(.165, 1.136, .372), (.205, 1.126, .388), (.285, 1.120, .362)], .005, ALU, 6, .02); K.tube([(.16, 1.14, .37), (.05, 1.08, .43), (0, .95, .43)], .0035, BLK, 5, .08); K.tube([(-.150, 1.140, .345), (-.150, 1.122, .325)], .010, C('#d8a43a', -4), 8)
    K.box(-.036, .036, 1.128, 1.158, .352, .412, BLK, .010); K.box(-.026, .026, 1.1565, 1.159, .362, .402, GLS, .001); K.tube([(0, 1.02, .405), (0, 1.018, .440)], .026, BLK, 14); K.tube([(0, 1.0178, .437), (0, 1.0176, .443)], .022, PW, 14)
    for q, a0, a1 in ((V(0, .115, -.50), -1.25, 1.0), (V(0, .115, .565), -1.0, .7)): K.sheet(lambda u, v, q=q, a0=a0, a1=a1: q + V((v - .5) * .062, (.132 - .010 * abs(2 * v - 1) ** 2) * math.cos(lerp(a0, a1, u)), (.132 - .010 * abs(2 * v - 1) ** 2) * math.sin(lerp(a0, a1, u))), 6 if kit.LO else 14, 4, DRK)
    K.box(-.016, .016, .150, .172, -.638, -.624, RED, .004); K.tube([(-.085, .10, .02), (-.105, .06, -.02), (-.11, .055, -.12)], .007, BLK, 6)
def scotW(K, G):
    K.ring((0, 0, 0), .086, .029, RUB, 'x', 16 if kit.LO else 30, 6 if kit.LO else 10); K.tube([(-.024, 0, 0), (.024, 0, 0)], .066, DRK, 18); K.tube([(-.040, 0, 0), (.040, 0, 0)], .022, STL, 12)
    for s in (-1, 1):
        for i in range(5): t = i / 5 * TAU; K.box(s * .025 - .002, s * .025 + .002, math.cos(t) * .043 - .007, math.cos(t) * .043 + .007, math.sin(t) * .043 - .007, math.sin(t) * .043 + .007, ALU, .001)
# ---- the beach volleyball court: padded posts, a real net
def volley(K, G):
    N = C('#1d1f20', -4)
    for s in (-1, 1): z = s * 4.8; K.tube([(0, 0, z), (0, 2.55, z)], .05, GAL, 12); K.tube([(0, .05, z), (0, 1.9, z)], .095, C('#2a5ea0', 12), 12); K.tube([(0, 2.42, z), (0, 0, s * 6.4)], .006, OFF, 4)
    sag = lambda z: .05 * (1 - (z / 4.8) ** 2); zz = np.linspace(-4.75, 4.75, 13)
    for y in (2.43, 1.47): K.sheet(lambda u, v: V(.006 * math.sin(u * 40), y - sag(lerp(-4.7, 4.7, u)) + (v - .5) * .07, lerp(-4.7, 4.7, u)), 14, 1, C('#f0eee6', 12)); K.tube([(0, y + (.03 if y > 2 else -.03) - sag(z), z) for z in zz], .005, OFF, 4, caps=False)
    n = 24 if kit.LO else 62
    for i in range(n): z = -4.7 + i * 9.4 / (n - 1); K.beam((0, 1.47 - sag(z), z), (0, 2.43 - sag(z), z), .006, .006, N, 0)
    for j in range(1, 5 if kit.LO else 10): y = 1.47 + j * .96 / (5 if kit.LO else 10); K.tube([(0, y - sag(z), z) for z in zz], .0032, N, 3, caps=False)
    q = [(-8, -4), (8, -4), (8, 4), (-8, 4)]        # (the court's lines: a webbing lying on the sand, a little wavy)
    for a, b in zip(q, q[1:] + q[:1]):
        d = unit(V(b[0] - a[0], 0, b[1] - a[1])); w = V(d[2], 0, -d[0]); L = math.dist(a, b); K.sheet(lambda u, v: V(a[0], 0, a[1]) + d * L * u + w * ((v - .5) * .055 + .02 * math.sin(u * L * 1.7)) + V(0, .022 + .008 * math.sin(u * L * 2.9), 0), int(L * 1.5), 1, C('#2f63a8', 12))
# ---- a kiosk: a boarded box on a plinth, a counter, a striped awning, drinks behind the glass
def kiosk(K, G):
    K.box(-1.62, 1.62, 0, .14, -2.32, 2.32, CON, .015); K.box(-1.55, 1.58, .14, 2.8, -2.27, 2.27, WHT, .015); n = 12 if kit.LO else 32; T = C('#8a6a48', 4)
    for i in range(n):
        z = -2.29 + i * 4.58 / n; w = 4.58 / n - .012; m = .8 + .4 * h01(i, 4); K.box(-1.60, -1.55, .16, .96, z, z + w, sc(T, m), .006); K.box(1.58, 1.61, .16, 2.78, z, z + w, sc(T, m), .006); K.box(-1.60, -1.55, 2.40, 2.78, z, z + w, sc(T, m), .006)
    for i in range(n * 2 // 3):
        x = -1.58 + i * 3.18 / (n * 2 // 3); w = 3.18 / (n * 2 // 3) - .012; m = .8 + .4 * h01(i, 7)
        for z in (-2.30, 2.27): K.box(x, x + w, .16, 2.78, z, z + .03, sc(T, m), .006)
    K.box(-1.95, 1.85, 2.80, 2.86, -2.6, 2.6, WOODD, .01); K.box(-1.98, 1.88, 2.86, 2.97, -2.63, 2.63, DRK, .01); K.box(-2.02, -1.50, .96, 1.01, -1.95, 1.95, WOOD, .012); K.box(-1.57, -1.53, 1.01, 2.40, -1.9, 1.9, C('#15120f', -4), 0)
    for z in (-1.9, -.63, .63, 1.9): K.box(-1.62, -1.54, 1.01, 2.40, z - .03, z + .03, DRK, .006)
    if not kit.LO:
        for y in (1.42, 1.78): K.box(-1.60, -1.53, y, y + .02, -1.85, 1.85, WOODD, .004)
        for i in range(66):
            y = (1.01, 1.44, 1.80)[i % 3]; z = -1.75 + (i // 3) * .167; k = C(('#c5402e', '#2f7f4a', '#d9a032', '#2d5f9c', '#e8e4da', '#7a3f8a')[int(h01(i, 2) * 6)], -4); h = .12 + .14 * h01(i, 6); K.lathe(-1.61 if i % 3 else -1.72, z, [(.032, y), (.034, y + h * .7), (.014, y + h * .9), (.014, y + h), (0, y + h)], k, 8)
        K.box(-1.78, -1.55, 1.01, 1.30, .85, 1.35, ALU, .02); K.tube([(-1.76, 1.24, 1.0), (-1.84, 1.24, 1.0), (-1.84, 1.17, 1.0)], .01, ALU, 6, .02)
        for i in range(3): z = -1.2 + i * 1.2; K.lathe(-2.35, z, [(.20, 0), (.20, .015), (.03, .03), (.03, .70), (.16, .715), (.17, .75), (.15, .77), (0, .77)], DRK, 16)
    nn = 11; k2 = [C('#ece8dd', 12), C('#2b807c', 12)]
    for i in range(nn):
        z = -1.98 + i * 3.96 / nn; w = 3.96 / nn; q = lambda u, v, z=z: V(-1.60 - 1.15 * v, 2.62 - .42 * v - .03 * math.sin(math.pi * v), z + w * u); K.sheet(q, 2, 5, k2[i % 2]); K.sheet(lambda u, v, q=q: q(u, 1) - V(0, (.10 + .06 * math.sin(math.pi * u)) * v, 0), 6, 1, k2[i % 2])
    for z in (-1.98, 1.98): K.tube([(-1.60, 1.95, z), (-2.74, 2.19, z)], .014, ALU, 7)
    K.tube([(-2.75, 2.19, -1.98), (-2.75, 2.19, 1.98)], .016, ALU, 7); K.box(.4, 1.2, 2.97, 3.35, -.6, .4, C('#b9bcb8', -1), .02)
    G.box(-1.548, -1.525, 1.05, 2.36, -1.86, 1.86, C('#c8935a', -4), 0)
# ---- Clore's playground
def play(K, G):
    bl, yl, rd = C('#1f5fae', 12), C('#dba62c', -1), C('#bb3527', -1); W = 6.5; hh = lambda u, v: 4.6 - 1.5 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2) + (.9 if (u < .5) == (v < .5) else 0) * abs(2 * u - 1) * abs(2 * v - 1); S = lambda u, v: V((u - .5) * 2 * W * (1 - .16 * (1 - (2 * v - 1) ** 2)), hh(u, v), (v - .5) * 2 * W * (1 - .16 * (1 - (2 * u - 1) ** 2)))
    for u in (0, 1):
        for v in (0, 1): b = V((u - .5) * 2.16 * W, 0, (v - .5) * 2.16 * W); a = V((u - .5) * 2.05 * W, hh(u, v) + .1, (v - .5) * 2.05 * W); K.tube([b, a], [.10, .08], GAL, 14); foot(K, b[0], b[2], .24, .02); K.tube([a, S(u, v)], .012, GAL, 5)
    K.sheet(S, 26, 26, bl, lambda u, v: .92 + .08 * math.sin(u * 40) - .12 * (abs((v * 4) % 1 - .5) > .485)); K.box(-W, W, -.1, .03, -W, W, C('#8a6b52', -4), .02); K.box(-1.2, 5.6, .03, .036, -4, 5.8, C('#3f7f8c', -4), 0)
    for x in (-3.2, -1.8):
        for z in (-.7, .7): K.tube([(x, 0, z), (x, 2.62, z)], .05, rd, 12)
    for i in range(8): K.box(-3.25, -1.75, 1.25, 1.29, -.74 + i * .186, -.74 + i * .186 + .176, sc(WOODD, .9 + .3 * h01(i, 1)), .006)
    for s in (-1, 1): K.flat([(-3.4, 2.62, s * .95), (-1.6, 2.62, s * .95), (-1.6, 3.35, 0), (-3.4, 3.35, 0)], yl); K.box(-3.2, -1.8, 1.42, 2.05, s * .7 - .015, s * .7 + .015, yl, .01); K.tube([(-1.8, 1.34, s * .33), (-1.3, 1.42, s * .33), (.55, .42, s * .33), (1.0, .36, s * .33)], .032, yl, 9, .2)
    K.sheet(lambda u, v: (lambda x: V(x, .06 + (1.29 if x < -1.6 else max(.17, 1.29 - (x + 1.6) * .54 + .10 * (max(0, x - .35) ** 1.5))) + .16 * (2 * v - 1) ** 4 - .06, (v - .5) * .62))(lerp(-1.8, 1.05, u)), 20, 10, yl)
    for i in range(5): K.tube([(-3.42 - (4 - i) * .07, .25 + i * .24, -.33), (-3.42 - (4 - i) * .07, .25 + i * .24, .33)], .02, GAL, 8)
    for s in (-.35, .35): K.tube([(-3.75, 0, s), (-3.36, 1.3, s), (-3.26, 2.0, s)], .024, rd, 8, .1)
    for z in (2.4, 5.0):
        for s in (-1, 1): K.tube([(3 + s * .95, 0, z), (3, 2.36, z)], .045, C('#1f5fae', -1), 12)
    K.tube([(3, 2.33, 2.3), (3, 2.33, 5.1)], .05, C('#1f5fae', -1), 12)
    for z in (3.1, 4.3):
        for s in (-.22, .22): K.tube([(3, 2.30, z + s), (3.0, .52, z + s)], .009, GAL, 5)
        K.sheet(lambda u, v: V(3 + (u - .5) * .20, .50 + .05 * (2 * v - 1) ** 2, z + (v - .5) * .46), 3, 8, BLK); K.box(2.9, 3.1, .47, .50, z - .2, z + .2, BLK, .01)
    for x, z in ((2.6, -2.6), (4.2, -1.4)):
        K.tube([V(x + math.cos(t) * .07, .05 + t * .0115, z + math.sin(t) * .07) for t in np.linspace(0, 32, 60 if not kit.LO else 8)], .014, STL, 6)
        for s in (-1, 1): K.sheet(lambda u, v: V(x + s * .02, .42 + .52 * v * (.55 + .45 * math.sin(u * 5.2 + .4)), z + (u - .5) * .95), 14, 6, rd if x < 3 else yl)
        K.box(x - .13, x + .13, .52, .56, z - .18, z + .14, OFF, .02); K.tube([(x - .2, .84, z + .20), (x + .2, .84, z + .20)], .016, BLK, 8)
def cabl(K, G):
    g = C('#92989a', -1)
    for z in (-9, -3, 3, 9):
        K.tube([(0, 0, z), (0, 6.3, z)], .165, g, 22, caps=False); foot(K, 0, z, .30, .03)      # (cut at a slant, as on the real ones)
        n = 22; P = [(math.sin(i / n * TAU) * .165, 6.3 + .26 + .26 * math.cos(i / n * TAU), z + math.cos(i / n * TAU) * .165) for i in range(n)]; K.flat(P, C('#cfd2d2', -1)); lo = [(p[0], 6.3, p[2]) for p in P]; K.smooth(lo + P, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], g)
        for s in (-1, 1): K.tube([(.05, 6.0, z), (.05, 4.25, z + s * 2.7)], .010, GAL, 5); K.tube([(.05, 5.65, z + s * .54), (.05, 5.45, z + s * .85)], .02, GAL, 6)
    K.box(-.10, .10, 4.02, 4.24, -14, 14, g, .02)
    for z in (-6, 0, 6):
        for i in range(6): K.box(1.02 + i * .115, 1.02 + i * .115 + .10, .37, .455, z - 1.3, z + 1.3, sc(WOODD, .8 + .4 * h01(i, z)), .014)
        for s in (-1, 1): K.box(1.12, 1.58, 0, .37, z + s * .9 - .11, z + s * .9 + .11, CON, .02)
def lav(K, G):
    v, w, s = C('#8c78c4', 13), C('#b3a3dd', 13), C('#5c6c3f', 13)
    for i in range(6 if kit.LO else 14):
        a = i * 2.4; r = .08 + .30 * ((i * 7 % 15) / 15); h = .30 + .30 * ((i * 4 % 15) / 15); x, z = math.sin(a) * r, math.cos(a) * r; K.tube([(x * .25, 0, z * .25), (x * .7, h * .6, z * .7), (x, h, z)], .005, s, 4)
        for j in range(3 if kit.LO else 8): q = j * 2.4 + i; d = .015 + .055 * h01(i, j); c = V(x + math.sin(q) * d, h + .03 * h01(j, i), z + math.cos(q) * d); e = .024; K.flat([c + V(-e, 0, -e), c + V(e, .01, -e), c + V(e, 0, e), c + V(-e, .012, e)], v if (i + j) % 3 else w)
    for i in range(5 if kit.LO else 16):        # (its broad leaves, flat on the ground)
        a = i * 2.4 + .7; L = .16 + .14 * h01(i, 7); d = V(math.sin(a), 0, math.cos(a)); n = V(d[2], 0, -d[0]); K.sheet(lambda u, t: d * L * u + n * (t - .5) * .09 * math.sin(math.pi * min(1, .12 + .88 * u)) + V(0, .02 + .11 * math.sin(u * 2.4), 0), 4, 2, sc(C('#6f7f4c', 13), .8 + .4 * h01(i, 3)))
def rail(K, G):       # (3 m of the promenade's rail, z -1.5 to 1.5: leaning flat posts, five lines, a timber top)
    for z in (-1, 0, 1):
        P = [V(.0, 0, z), V(.10, .55, z), V(-.08, 1.03, z)]; L = [P[0] * (1 - t) ** 2 + 2 * V(.21, .55, z) * t * (1 - t) + P[2] * t * t for t in np.linspace(0, 1, 3 if kit.LO else 7)]
        for a, b in zip(L, L[1:]): K.beam(a, b + (b - a) * .06, .014, .075, DRK, .003, (1, 0, 0))
        K.box(-.09, .09, 0, .014, z - .06, z + .06, DRK, .003)
        if not kit.LO: bolt(K, -.06, .014, z + .035); bolt(K, .06, .014, z - .035)
    for j in range(5): t = .16 + j * .16; x = 2 * .21 * t * (1 - t) - .08 * t * t; y = 2 * .55 * t * (1 - t) + 1.03 * t * t; K.tube([(x, y, -1.5), (x, y, 1.5)], .008, GAL, 6, caps=False)
    K.box(-.145, -.015, 1.035, 1.085, -1.5, 1.5, WOOD, .016)
# ---- the tall fan palm (Washingtonia): a ringed trunk, old leaf stubs crossed under the crown, pleated leaves with hanging tips, a brown skirt
def palmW(K, G):
    h = 10.6; bx = lambda t: .5 * t * t; TR = C('#9a8b77', 14); n = 6 if kit.LO else 14; m = 5 if kit.LO else 34; P, N, Cc = [], [], []
    for i in range(m + 1):
        t = i / m; r = .155 + .17 * (1 - t) ** 6 + (.012 * (i % 2) if not kit.LO else 0) + .02 * math.sin(t * 23) * .4
        for j in range(n): a = j / n * TAU; P.append((bx(t) + math.sin(a) * r, t * h, math.cos(a) * r)); N.append((math.sin(a), 0, math.cos(a))); Cc.append(np.array(TR[0]) * (.86 + .22 * h01(i, 1)))
    K.add(P, N, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)], TR, Cc); cx = .5
    for i in range(0 if kit.LO else 120):       # (the stubs: split at the base, crossed)
        y = h - .15 - 2.5 * (i / 120) ** 1.1; a = i * 2.39996; o = V(cx * (y / h) ** 2, y, 0); d = V(math.sin(a), 0, math.cos(a)); w = V(d[2], 0, -d[0]); L = .20 + .14 * h01(i, 2)
        for s in (-1, 1): b = o + d * .14 + w * s * .075; e = o + d * (.20 + .09 * h01(i, 4)) + V(0, L, 0); K.smooth([b - w * .03, b + w * .03, e + w * .022, e - w * .022, b + d * .03, e + d * .02], [(0, 4, 5, 3), (4, 1, 2, 5), (3, 5, 2)], sc(C('#8d6f50', 4), .7 + .6 * h01(i, s)))
    LF, LD, SK = C('#7b8a50', 13), C('#5f7340', 13), C('#94805a', 13)
    def leaf(a, el, L, k, dr, q, seg):          # (the stalk, then a round fan of folded fingers, free from half way, their tips hanging)
        s, c = math.sin(a), math.cos(a); D = V(s * math.cos(el), math.sin(el), c * math.cos(el)); W = V(c, 0, -s); U = np.cross(D, W); U = U if U[1] > 0 else -U; o = V(cx * .98, h, 0); m = L * .50
        g0 = lambda t: o + D * m * t - V(0, .10 * t * t * math.cos(el), 0)
        if not kit.LO: K.tube([g0(0), g0(.5), g0(1)], [.024, .017, .012], sc(k, 1.05), 5, caps=False)
        b = g0(.97); A = 2.05; cup = .20
        for i in range(q):
            g = ((i + .5) / q * 2 - 1) * A; dg = A / q; R = L * .62 * (1 - .20 * (g / A) ** 2) * (.92 + .16 * h01(i, a * 7)); kk = sc(k, .82 + .36 * h01(i, a * 3))
            pt = lambda t, off, up: b + (D * math.cos(g + off) + W * math.sin(g + off)) * R * t + U * (cup * R * t * abs(math.sin(g)) * .6 + up) - V(0, dr * R * max(0, t - .45) ** 1.7 * (1.6 + h01(i, a) * .9), 0); w = .010
            T = [0, .30, .55, .8, 1][:seg + 1] if seg < 4 else [0, .30, .55, .8, 1]; T[-1] = 1; wd = lambda t: dg * (1.02 if t <= .55 else 1.02 * (1 - t) / .45 * .75 + .03); X = []
            for t in T: X += [pt(t, -wd(t), 0), pt(t, 0, .022 * (t > 0) * (1 - .6 * t)), pt(t, wd(t), 0)]
            K.smooth(X, [f for j in range(len(T) - 1) for f in ((j * 3, j * 3 + 1, j * 3 + 4, j * 3 + 3), (j * 3 + 1, j * 3 + 2, j * 3 + 5, j * 3 + 4))], kk)
    Nn = 15 if kit.LO else 38
    for i in range(Nn): e = 1.50 - 2.15 * ((i + .5) / Nn) ** 1.05; leaf(i * 2.39996 + .3 * h01(i, 1), e, 1.85 + .45 * h01(i, 2), sc((SK if e < -.38 else LF if i % 3 else LD), .85 + .32 * h01(i, 3)), .22 + .62 * (i / Nn), 6 if kit.LO else 19, 2 if kit.LO else 4)
    S = 12 if kit.LO else 46
    for i in range(S):                           # (the dead ones, folded down along the trunk)
        t = i / S; a = i * 2.39996 + 1; y = h - .05 - 1.75 * t; o = V(cx * (y / h) ** 2, y, 0); d = V(math.sin(a), 0, math.cos(a)); w = V(d[2], 0, -d[0]); L = 1.15 + .5 * h01(i, 5); sp = .55 - .22 * t; k = sc(SK, .55 + .6 * h01(i, 4))
        for j in range(3 if kit.LO else 9):
            u = (j + .5) / (3 if kit.LO else 9) * 2 - 1; q = 3 if kit.LO else 1; b = o + d * (.17 + .10) + V(0, .1, 0); e = lambda s, r: o + d * (.18 + sp * r * (1.1 - .25 * abs(u)) * (1 - .35 * r)) + w * (u + s * .13 * q) * .46 * r - V(0, L * r * (.82 + .3 * h01(i, j)), 0)
            K.smooth([b, e(-1, .55), e(1, .55), e(0, 1.08)], [(0, 1, 2), (1, 3, 2)], sc(k, .8 + .4 * h01(j, i)))
B = {k: bed(a, b, c) for k, a, b, c in (('bed0', '#b9643f', '#a6473a', C('#ece8de', 12)), ('bed1', '#3f6d9c', '#d9d2c2', C('#38679f', 12)), ('bed2', '#7a5aa0', '#d8cfc0', C('#6a4fa0', 12)))}
ALL = dict(hex=hex, hexc0=hexc(['#d8b02c', '#b8382c', '#2f6fa8']), hexc1=hexc(['#c9402f', '#e0bd45', '#3d8a55']), pergola=pergola, sail=sail, guard=guard, guard_shut=guard_shut, food=food, bulbs=bulbs, disc=disc, bench=bench, bin=binn, shower=shower,
    cabin=cabin, tap=tap, gym=gym, bikes=bikes, volley=volley, kiosk=kiosk, play=play, cabl=cabl, lav=lav, rail=rail, rideF=rideF, rideW=rideW, rideC=rideC, rideP=rideP, scotF=scotF, scotW=scotW, palmW=palmW,
    **{'tent%d' % i: tent(c) for i, c in enumerate(('#2467a8', '#c6cf3a', '#dd7a2c', '#6db4d6'))}, **{k: v[0] for k, v in B.items()}, **{k + 'n': v[1] for k, v in B.items()})

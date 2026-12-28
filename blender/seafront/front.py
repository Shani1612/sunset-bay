"""The sea front's fronts and boats: a flat's terrace (one bay of a storey, five kinds: city/beach/beach.js, terraces), the promenade's lamp and the
marina's boats. A bay: x along the front, z out of the wall, y 0 the slab's top; 3.2 m to a storey. The panes go in K.W, a mesh of their own:
mt 20 the rail's glass, 21 the doors'. A boat: its bow to +z, the water at y 0."""
import math
import numpy as np
from . import kit
from .kit import Kit, V, h01, unit
from .models import C, sc, TAU, ALU, DRK, GAL, BLK, OFF, WHT, CON, WOOD, SLAT, GLS, STL, RUB, bolt
FH = 3.2; FR = C('#2e3337', -1); FRW = C('#d9dad8', -1); TILE = C('#b9b1a4', 3)
RG, DG = C('#a9bdbb', 20), C('#1c2429', 21); PLA = [C(h, 11) for h in ('#e6e2d8', '#ddd6c8', '#d4cfc5', '#e4dfd2', '#efece4')]

def doors(K, w, fr):        # (the opening: sliding doors in their frame, a panel overlapping the next, a pull, the sill)
    x0, x1, y1 = -w / 2 + .28, w / 2 - .28, 2.74; z = .02
    K.W.flat([(x0, .05, z + .02), (x1, .05, z + .02), (x1, y1, z + .02), (x0, y1, z + .02)], DG)
    if kit.LO: K.box(x0, x1, y1 - .05, y1 + .05, 0, .10, fr); return
    K.box(x0 - .03, x1 + .03, y1, y1 + .07, -.02, .11, fr, .006); K.box(x0 - .03, x1 + .03, 0, .055, -.02, .13, fr, .006)
    for x in (x0, x1): K.box(x - .035, x + .035, .05, y1, -.02, .11, fr, .006)
    n = max(2, round((x1 - x0) / 1.35))
    for i in range(1, n):
        x = x0 + (x1 - x0) * i / n; d = .03 * (i % 2)
        for e in (-.028, .028): K.box(x + e - .026, x + e + .026, .05, y1, .03 + d * (e > 0), .075 + d * (e > 0), fr, .004)
    for y in (.085, y1 - .04): K.box(x0, x1, y - .03, y + .03, .03, .07, fr, .004)
    K.box(x0 + (x1 - x0) / n + .07, x0 + (x1 - x0) / n + .095, 1.0, 1.32, .08, .115, GAL, .004)
    K.box(x0 - .10, x1 + .10, y1 + .07, y1 + .16, -.02, .13, sc(PLA[2], .92), .01)          # (the box of the shutter)
def slab(K, x0, x1, d, k):
    K.box(x0, x1, -.20, 0, 0, d, k, .012)
    if kit.LO: return
    K.box(x0, x1, -.225, -.20, d - .07, d - .035, sc(k, .8), .004); K.flat([(x0 + .02, .004, .02), (x0 + .02, .004, d - .12), (x1 - .02, .004, d - .12), (x1 - .02, .004, .02)], TILE)
def rail(K, x0, x1, d, fr, ends=False):      # (panes held by clamps on steel posts, a round handrail)
    z = d - .055; y0, y1 = .09, 1.02
    K.W.flat([(x0 + .02, y0, z), (x1 - .02, y0, z), (x1 - .02, y1, z), (x0 + .02, y1, z)], RG)
    if kit.LO:
        K.box(x0, x1, 1.03, 1.07, z - .03, z + .03, fr)
        return
    n = max(1, round((x1 - x0) / 1.35))
    for i in range(n + 1):
        x = x0 + .04 + (x1 - x0 - .08) * i / n; K.box(x - .022, x + .022, -.02, 1.03, z - .045, z - .015, fr, .004); K.box(x - .05, x + .05, 0, .012, z - .07, z + .01, fr, .003)
        for y in (.25, .82): K.box(x - .045, x + .045, y - .025, y + .025, z - .02, z + .014, GAL, .004)
    K.tube([(x0, 1.05, z - .03), (x1, 1.05, z - .03)], .025, fr, 8, caps=ends)
    if ends:
        for x in (x0 + .03, x1 - .03):
            K.W.flat([(x, y0, .08), (x, y0, z), (x, y1, z), (x, y1, .08)], RG); K.tube([(x, 1.05, .04), (x, 1.05, z - .03)], .025, fr, 8)
def chair(K, x, z, a, k):
    with K.at(x, 0, z, ry=a):
        for u in (-.24, .24):
            for v in (-.22, .22): K.tube([(u, 0, v * 1.15), (u, .43, v)], .013, k, 6)
            K.tube([(u, .43, -.22), (u * 1.02, .66, -.24), (u * 1.02, .66, .20)], .013, k, 6, .05)
        K.box(-.25, .25, .42, .45, -.24, .24, k, .01); K.sheet(lambda u, v: (-.24 + .48 * u, .46 + .44 * v, .22 + .10 * v + .03 * math.sin(math.pi * u)), 5, 3, k)
def dress(K, w, d, s):          # (what stands on a terrace)
    if kit.LO: return
    k = [C('#e8e6df', -4), C('#3a3d40', -1), WOOD][s % 3]; x = -w / 2 + 1.25
    K.lathe(x, d * .48, [(.17, 0), (.17, .02), (.025, .04), (.025, .68), (.33, .69), (.33, .715), (0, .715)], k, 18); chair(K, x - .62, d * .48, 90, k); chair(K, x + .62, d * .48, -95, k)
    px = w / 2 - .55; K.lathe(px, d * .55, [(.13, 0), (.19, .34), (.21, .35), (.19, .33), (0, .31)], C('#a5583a', 3), 16)
    for i in range(26):
        a = i * 2.4; r = .10 + .22 * h01(i, s); h = .55 + .5 * h01(s, i); q = V(px, .31, d * .55); t = q + V(math.sin(a) * r, h, math.cos(a) * r); m = (q + t) / 2 + V(math.sin(a) * r * .1, .08, 0); o = V(math.cos(a), 0, -math.sin(a)) * .045
        g = sc(C('#4f6b2c', 13), .7 + .6 * h01(i, 5)); K.flat([q, m - o, t, m + o], g)
    K.box(w / 2 - 1.75, w / 2 - .95, .06, .62, .10, .40, OFF, .02);                     # (the air conditioner)
    with K.at(w / 2 - 1.42, .34, .405, rx=90): K.lathe(0, 0, [(.23, 0), (.23, .012), (0, .012)], sc(OFF, .35), 18)
    for i in range(5): K.ring((w / 2 - 1.42, .34, .42), .045 * (i + 1), .0035, GAL, 'z', 18, 4)
def fin(K, x, d, k): K.box(x - .07, x + .07, 0, FH - .20, 0, d - .14, k, .01)
def balc(st, s=0):
    w = {1: 3.6, 4: 4.4}.get(st, 5.4)
    def f(K, G):
        K.W = Kit(); k = PLA[st]; h = w / 2; fr = FRW if st in (1, 2) else FR; doors(K, w, fr)
        if st in (0, 3):
            d = 1.1 if st == 3 else 1.55; slab(K, -h, h, d, k); rail(K, -h, h, d, FR if st == 0 else GAL)
            if st == 3 or s: fin(K, -h, d, k)
        elif st == 2:
            d = 1.55; slab(K, -h, h, d, k); K.box(-h, h, 0, .98, d - .13, d, k, .012); K.box(-h, h, .98, 1.035, d - .16, d + .03, sc(k, .93), .012)
            if not kit.LO: K.tube([(-h, 1.12, d - .065), (h, 1.12, d - .065)], .02, GAL, 8, caps=False); [K.tube([(x, 1.03, d - .065), (x, 1.12, d - .065)], .012, GAL, 6) for x in np.linspace(-h + .3, h - .3, 4)]
            if s: fin(K, -h, d, k)
        else:
            d = 1.55; a = h * .82; slab(K, -a, a, d, k); rail(K, -a, a, d, fr, True)
        if s: dress(K, w, d, s + st)
        if not kit.LO: K.lathe(0, d * .5, [(0, FH - .27), (.10, FH - .265), (.11, FH - .23), (.11, FH - .20)], OFF, 14)
    return f
def balcD(K, G): K.W = Kit(); doors(K, 4.4, FR)

# ---- the promenade's lamp: a tapering steel pole, a slim arm, a flat head of LEDs 7.3 m up, 2.05 m out over the paving
def lampP(K, G):
    K.lathe(0, 0, [(.20, 0), (.20, .025), (.115, .03), (.115, .75), (.10, .80), (.085, .82)], DRK, 16); K.tube([(0, .8, 0), (0, 4.2, 0), (0, 7.35, 0)], [.085, .068, .050], DRK, 14)
    K.tube([(0, 7.0, 0), (0, 7.42, .25), (0, 7.45, 1.75)], [.042, .038, .030], DRK, 10, .22); K.box(-.13, .13, 7.40, 7.47, 1.62, 2.42, DRK, .018); K.box(-.05, .05, 7.47, 7.50, 1.75, 2.30, DRK, .01)
    if not kit.LO:
        for i in range(4): bolt(K, math.sin(i * TAU / 4 + .8) * .16, .025, math.cos(i * TAU / 4 + .8) * .16)
        K.box(-.05, .05, .32, .62, .108, .122, sc(DRK, .8), .006); K.tube([(0, 7.42, -.02), (0, 7.50, -.02)], .03, DRK, 8)
    G.flat([(-.105, 7.396, 1.66), (.105, 7.396, 1.66), (.105, 7.396, 2.38), (-.105, 7.396, 2.38)], C('#fff2dc', -1))

# ---- the marina's boats
GEL, NAV, TEAK, AF = C('#eceeed', -1), C('#101c36', -1), C('#9a7048', 4), C('#16233f', -4); WIN = C('#0a0e12', -3)
def hull(K, L, B, fb, up, tr, pw, top, chine=0):      # (sheets round the bow: the bottom, the boot top, the sides, the deck with its toe rail)
    z0 = -.46 * L; nu = 10 if kit.LO else 30
    def w(t): return B * math.sin(math.pi * min(1, tr + (1 - tr) * t)) ** pw if t < 1 else 0
    H = lambda t: fb + up * t * t; Z = lambda t: z0 + L * t
    K.H, K.wd, K.Z = H, w, Z
    for s in (-1, 1):
        def side(u, v, s=s):
            t = u; e = v ** .7; r = w(t) * (.86 + .14 * e) * (1 - (1 - v) * .10 * t); return (s * r, .16 + (H(t) - .16) * v, Z(t) + (.35 * v - .35) * t ** 6 * (1 - v) - .30 * (1 - v) * t ** 5)
        K.sheet(side, nu, 2 if kit.LO else 6, top)
        K.sheet(lambda u, v, s=s: (s * w(u) * (.80 + .06 * v) * (1 - .10 * u), .0 + .16 * v, Z(u) - .35 * u ** 6 - (.30 + .1 * (1 - v)) * u ** 5), nu, 1, NAV if top is not NAV else C('#a7352b', -1))
        K.sheet(lambda u, v, s=s: (s * w(u) * .80 * v * (1 - .10 * u), -.50 + .50 * v ** 2, Z(u) - .35 * u ** 6 - .4 * u ** 5), nu, 2, AF)
        if not kit.LO:
            P = [(s * (w(t) - .03), H(t) + .025, Z(t) - .02 * t) for t in np.linspace(0, .985, 22)]
            for a, b in zip(P, P[1:]): K.beam(a, b, .035, .05, TEAK if fb < 1 else GEL, .004)
    K.sheet(lambda u, v: ((2 * v - 1) * w(u), H(u) + .05 * (1 - (2 * v - 1) ** 2), Z(u)), nu, 2 if kit.LO else 6, GEL)
    K.flat([(-w(0) * .86, .1, z0), (w(0) * .86, .1, z0), (w(0), H(0), z0), (-w(0), H(0), z0)], top)
def loft(K, R, k, n=20, cap=True):        # (a house: rounded boxes (z0, z1, half width, y, corner) one over another)
    m = 12 if kit.LO else 28; P = []
    for z0, z1, w, y, r in R:
        for i in range(m):
            a = i / m * TAU + TAU / 8; c, s = math.cos(a), math.sin(a); e = 2 / r; f = lambda q: math.copysign(abs(q) ** e, q); P.append((w * f(c), y, (z0 + z1) / 2 + (z1 - z0) / 2 * f(s)))
    F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(len(R) - 1) for i in range(m)]; P = np.array(P); q = len(R) * m; F = [f for f in F]
    if cap: P = np.vstack([P, [0, R[-1][3] + .02, (R[-1][0] + R[-1][1]) / 2]]); F += [((len(R) - 1) * m + i, (len(R) - 1) * m + (i + 1) % m, q) for i in range(m)]
    c = P.mean(0); N = np.zeros_like(P)
    for f in F:
        n_ = np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]]); n_ = n_ if n_ @ (P[list(f)].mean(0) - c) > 0 else -n_
        for i in f: N[i] += n_
    K.add(P, N, F, k)
def fence(K, L, t0, t1, n, h=.60, inn=.08):      # (stanchions, two lifelines, the pulpit and the pushpit)
    for s in (-1, 1):
        Q = [V(s * max(.06, K.wd(t) - inn), K.H(t), K.Z(t) - .05) for t in np.linspace(t0, t1, n)]
        for q in Q: K.tube([q, q + V(0, h, 0)], .012, ALU, 6)
        for y in (h, h * .52):
            for a, b in zip(Q, Q[1:]): K.tube([a + V(0, y, 0), b + V(0, y, 0)], .005 if y < h or True else .012, GAL, 4, caps=False)
    a = [V(s * max(.06, K.wd(t1) - inn), K.H(t1) + h, K.Z(t1) - .05) for s in (-1, 1)]; tip = V(0, K.H(1) + h + .04, K.Z(1) - .10)
    K.tube([a[0], tip + V(-.16, 0, -.05), tip + V(.16, 0, -.05), a[1]], .014, ALU, 7, .10); [K.tube([tip + V(s * .16, 0, -.05), V(s * .08, K.H(.97), K.Z(.97))], .013, ALU, 6) for s in (-1, 1)]
def fenders(K, T):
    for t in T:
        for s in (-1, 1):
            x = s * (K.wd(t) + .10); y = K.H(t) - .55; K.lathe(x, K.Z(t), [(0, y - .28), (.07, y - .26), (.105, y - .18), (.105, y + .16), (.06, y + .25), (.02, y + .29)], C('#e4e6e6' if t < .5 else '#23365c', -4), 12); K.tube([(x, y + .28, K.Z(t)), (s * (K.wd(t) - .05), K.H(t) + .08, K.Z(t))], .008, BLK, 4)
def yacht(top, cov):
    def f(K, G):
        L = 11.2; hull(K, L, 1.66, .95, .32, .30, .75, top); z0 = -.46 * L; mz = z0 + 6.4; top_ = 13.6; D = 1.0
        loft(K, [(z0 + 3.5, z0 + 7.7, .98, D - .02, 5), (z0 + 3.55, z0 + 7.45, .94, D + .22, 5), (z0 + 3.62, z0 + 7.05, .86, D + .40, 4), (z0 + 3.8, z0 + 6.7, .70, D + .46, 4)], GEL)
        for s in (-1, 1):
            for a, b in ((3.95, 4.9), (5.05, 5.85), (6.0, 6.6)): K.sheet(lambda u, v, a=a, b=b, s=s: (s * (.985 - .05 * (v * .15 + .05) / .22 - (max(0, (a + (b - a) * u) - 6.0) ** 2) * .16), D + .06 + .15 * v, z0 + a + (b - a) * u), 4, 1, WIN)
        K.tube([(0, 1.35, mz), (0, 8, mz), (0, top_, mz)], [.085, .078, .055], ALU, 6 if kit.LO else 12); K.tube([(0, 2.25, mz), (0, 2.16, z0 + 1.9)], .055, ALU, 6)
        # (the sail flaked on the boom under its cover: fuller at the mast)
        K.sheet(lambda u, v: (math.sin(v * TAU) * (.17 - .09 * u) * (1 + .06 * math.sin(u * 40)), 2.42 - .10 * u + math.cos(v * TAU) * (.24 - .12 * u) + .015 * math.sin(u * 23), mz - .06 - 4.35 * u), 5 if kit.LO else 26, 6 if kit.LO else 12, cov)
        for y in (5.6, 9.6): K.tube([(-.88, y + .05, mz - .12), (0, y, mz), (.88, y + .05, mz - .12)], .022, ALU, 5)
        W = lambda p, q, r=.006: K.tube([p, q], .011 if kit.LO else r, GAL, 3 if kit.LO else 5, caps=False)
        bow = (0, K.H(1) + .05, K.Z(1) - .12); W((0, top_, mz), (0, 1.0, z0 + .08)); K.tube([bow, (0, top_ * .95, mz + .25)], [.055, .035], cov, 5 if kit.LO else 9)
        for s in (-1, 1): W((0, top_, mz), (s * .88, 9.65, mz - .12)); W((s * .88, 9.65, mz - .12), (s * .88, 5.65, mz - .12)); W((s * .88, 5.65, mz - .12), (s * 1.48, 1.08, mz - .15)); W((0, 5.6, mz), (s * 1.42, 1.08, mz + .35))
        # (the cockpit: a well, teak benches, the wheel, the winches, a sprayhood)
        K.box(-.52, .52, K.H(0) + .02, K.H(0) + .05, z0 + .55, z0 + 3.35, sc(TEAK, .55), .01)
        for s in (-1, 1): K.box(s * .56, s * 1.12, K.H(.1) + .02, K.H(.1) + .24, z0 + .75, z0 + 3.35, GEL, .03); K.box(s * .60, s * 1.02, K.H(.1) + .24, K.H(.1) + .262, z0 + .85, z0 + 3.25, TEAK, .006)
        K.sheet(lambda u, v: (math.sin((u - .5) * 2.7) * 1.02, D + .30 + math.cos((u - .5) * 2.7) * .72 * (1 - .75 * v ** 2) - .12, z0 + 3.1 + 1.25 * v), 5 if kit.LO else 14, 2 if kit.LO else 6, cov)
        if kit.LO: return
        K.lathe(0, z0 + 1.35, [(.10, 1.0), (.07, 1.75), (.10, 1.85), (0, 1.88)], GEL, 12); K.ring((0, 1.62, z0 + 1.22), .42, .013, ALU, 'z', 28, 6); [K.tube([(0, 1.62, z0 + 1.22), (math.sin(i * TAU / 6) * .42, 1.62 + math.cos(i * TAU / 6) * .42, z0 + 1.22)], .007, ALU, 4) for i in range(6)]
        for s in (-1, 1):
            for z in (1.2, 2.7): K.lathe(s * 1.18, z0 + z, [(.07, 1.0), (.055, 1.10), (.07, 1.17), (0, 1.19)], ALU, 12, .22)
            K.beam((s * .55, D + .47, z0 + 4.1), (s * .55, D + .47, z0 + 6.4), .035, .04, TEAK, .006)
        K.box(-.26, .26, D + .45, D + .50, z0 + 6.05, z0 + 6.0 + .28, C('#2a3640', -3), .02); K.box(-.28, .28, K.H(.78) + .03, K.H(.78) + .10, z0 + 8.4, z0 + 8.95, C('#3a4650', -3), .02)
        fence(K, L, .04, .93, 8); fenders(K, (.28, .52, .70)); K.tube([(-1.0, 1.0, z0 + .06), (-1.0, 1.62, z0 + .06), (1.0, 1.62, z0 + .06), (1.0, 1.0, z0 + .06)], .014, ALU, 7, .08); K.tube([(.9, 1.55, z0 + .05), (1.0, 2.5, z0 - .12)], .010, OFF, 5)
        for s in (-1, 1): K.tube([(s * .9, 1.0, z0 + .1), (s * 1.25, .72, z0 - .8), (s * 1.5, .55, z0 - 1.9)], .012, OFF, 5, .2)
    return f
def cruiser(K, G):
    L = 10.6; hull(K, L, 1.78, 1.05, .60, .30, .52, GEL); z0 = -.46 * L; D = 1.1
    loft(K, [(z0 + 2.4, z0 + 8.3, 1.32, D - .05, 5), (z0 + 2.45, z0 + 7.9, 1.29, D + .28, 5), (z0 + 2.55, z0 + 7.0, 1.20, D + .78, 5), (z0 + 2.6, z0 + 6.7, 1.12, D + .92, 5)], GEL)
    loft(K, [(z0 + 2.43, z0 + 7.84, 1.297, D + .33, 5), (z0 + 2.51, z0 + 7.10, 1.223, D + .74, 5)], WIN, cap=False)
    for z in (3.9, 5.0, 6.05):
        for s in (-1, 1): K.beam((s * 1.31, D + .32, z0 + z), (s * 1.225, D + .76, z0 + z - .06), .05, .02, GEL, .004)
    loft(K, [(z0 + 2.2, z0 + 6.5, 1.22, D + .90, 5), (z0 + 2.1, z0 + 6.45, 1.30, D + 1.02, 5), (z0 + 2.2, z0 + 6.2, 1.26, D + 1.40, 5)], GEL, cap=False); K.box(-1.18, 1.18, D + 1.0, D + 1.04, z0 + 2.4, z0 + 6.1, sc(TEAK, .9), .01)
    K.sheet(lambda u, v: (math.sin((u - .5) * 2.4) * 1.18, D + 1.40 + .42 * v, z0 + 5.3 + math.cos((u - .5) * 2.4) * .85 - .30 * v), 6 if kit.LO else 14, 2, C('#1b2a33', -3))
    for s in (-1, 1): K.tube([(s * 1.16, D + 1.35, z0 + 2.4), (s * 1.10, D + 2.35, z0 + 3.0), (s * 1.10, D + 2.42, z0 + 4.8)], .038, GEL, 5 if kit.LO else 9, .2); K.tube([(s * 1.16, D + 1.35, z0 + 5.0), (s * 1.10, D + 2.40, z0 + 4.4)], .028, GEL, 5 if kit.LO else 8)
    loft(K, [(z0 + 2.7, z0 + 5.2, 1.22, D + 2.40, 5), (z0 + 2.65, z0 + 5.25, 1.25, D + 2.45, 5), (z0 + 2.8, z0 + 5.05, 1.10, D + 2.51, 5)], GEL); K.box(-1.2, 1.2, .28, .34, z0 - .75, z0 + .05, TEAK, .015)
    if kit.LO: return
    K.box(-.95, .95, D + 1.04, D + 1.36, z0 + 2.45, z0 + 2.95, C('#d8cfbd', 12), .05); K.box(-.95, .95, D + 1.36, D + 1.72, z0 + 2.40, z0 + 2.55, C('#d8cfbd', 12), .05); K.box(.15, .75, D + 1.04, D + 1.55, z0 + 4.6, z0 + 5.0, GEL, .05); K.ring((.45, D + 1.62, z0 + 4.55), .17, .014, BLK, 'z', 20, 6)
    K.box(-1.2, 1.2, K.H(0) + .0, K.H(0) + .04, z0 + .25, z0 + 2.3, TEAK, .01); K.box(-1.0, 1.0, K.H(0) + .04, K.H(0) + .42, z0 + .25, z0 + .75, C('#d8cfbd', 12), .05); K.lathe(0, z0 + 3.6, [(.05, D + 2.5), (.04, D + 2.95), (.16, D + 2.97), (.17, D + 3.05), (.10, D + 3.12), (0, D + 3.13)], GEL, 16)
    K.box(-.55, .55, K.H(.82) + .04, K.H(.82) + .12, z0 + 8.5, z0 + 9.2, C('#cfc7b6', 12), .04); K.tube([(.9, D + 2.45, z0 + 2.9), (.95, D + 4.3, z0 + 2.5)], .010, OFF, 5); fence(K, L, .40, .94, 6, .62); fenders(K, (.22, .45, .66))
    for s in (-1, 1): K.tube([(s * 1.2, 1.1, z0 + .1), (s * 1.4, .75, z0 - .8), (s * 1.6, .55, z0 - 1.9)], .012, OFF, 5, .2)
# ---- a tuft of the lawns' coarse grass: bent blades round a foot, some dry
def tuft(K, G):
    n = 7 if kit.LO else 28
    for i in range(n):
        a = i * 2.39996; r = .30 * math.sqrt((i + .5) / n); x, z = math.sin(a) * r, math.cos(a) * r; b = a + 1.7 * (h01(i, 3) - .5); h = .055 + .055 * h01(i, 7); L = .02 + .045 * h01(i, 9); w = (.0045 + .003 * h01(i, 2)) * (2.2 if kit.LO else 1)
        o = V(math.cos(b), 0, -math.sin(b)) * w; f = V(math.sin(b), 0, math.cos(b)); p = V(x, -.01, z); m = p + f * L * .35 + V(0, h * .62, 0); t = p + f * L + V(0, h, 0)
        c = C('#9a9058' if h01(i, 5) < .10 else ['#66793a', '#768a43', '#566a30'][i % 3], 13); u = V(0, 1, 0) + f * .25; N = [u] * 5
        K.add([p - o, p + o, m + o * .8, m - o * .8, t], N, [(0, 1, 2, 3), (3, 2, 4)], c)
FRONT = dict(tuft=tuft, balc0=balc(0), balc0b=balc(0, 1), balc1=balc(1), balc2=balc(2), balc2b=balc(2, 2), balc3=balc(3), balc3b=balc(3, 1), balc4=balc(4), balcD=balcD, lampP=lampP, boat0=yacht(GEL, C('#c9c3b4', 12)), boat1=yacht(NAV, C('#16305e', 12)), boat2=cruiser)

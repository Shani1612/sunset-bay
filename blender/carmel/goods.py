"""The Carmel Market's goods, each one piece at its real size (metres), in the game's axes; blender/make_carmel.py makes them into the game's models and
bakes the heaps' pictures from the same pieces. RES 1 in the game, 3 for the pictures. Material numbers: 9 glossy skin, 10 dull, 8 cloth, 2 tarp (tinted),
13 painted steel (tinted), 14 plastic (tinted), 3 cardboard, 4 old wood, -2 metal, -3 glass, 11 ice, 7 thin nylon."""
import math, random
import numpy as np
from seafront.kit import V, h01, unit
from seafront import kit as _k
lin = lambda h: np.array(_k.lin(h))
RES = 1
TAU = math.tau
C = lambda h, m=9: (lin(h), m)
mix = lambda a, b, t: np.array(a) * (1 - t) + np.array(b) * t
def rev(K, prof, k, n=8, col=None, wob=0, at=(0, 0, 0), ax=None, bend=0, lobes=0, lob=0, sy=1):
    """Turned about y: prof (radius, height) from below; col(t, a) the colour along and round; lobes: ribs of depth lob; ax: the way y points; bend sideways."""
    n = n * (1 if RES == 1 else 3); p = np.array(prof, float); T = np.linspace(0, 1, len(p))
    if RES > 1:
        q = np.linspace(0, 1, len(p) * 3); 
        def cr(v):       # (a smooth curve through the points)
            o = []
            for t in q:
                x = t * (len(v) - 1); i = min(int(x), len(v) - 2); f = x - i; a, b, c, d = v[max(0, i - 1)], v[i], v[i + 1], v[min(len(v) - 1, i + 2)]
                o.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
            return np.array(o)
        p = np.stack([np.maximum(cr(p[:, 0]), 0), cr(p[:, 1])], 1); T = q
    y = unit(np.array(ax, float)) if ax is not None else V(0, 1, 0); x = unit(np.cross(y, V(0, 0, 1) if abs(y[2]) < .9 else V(1, 0, 0))); z = np.cross(x, y); P, Q = [], []; L = max(1e-6, p[-1, 1] - p[0, 1])
    for (r, h), t in zip(p, T):
        for j in range(n):
            a = j / n * TAU; rr = r * (1 + lob * (abs(math.sin(a * lobes / 2)) - .6) if lobes else 1) * (1 + wob * (h01(j, round(t * 9), 3) - .5)); b = bend * (4 * t * (1 - t))
            P.append(V(*at) + x * (math.cos(a) * rr + b) + z * math.sin(a) * rr * sy + y * h); Q.append(np.array(k[0]) * 1 if col is None else np.array(col(t, a / TAU)))
    m = len(p); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    for i, r in ((0, p[0][0]), (m - 1, p[-1][0])):       # (its ends closed)
        if r > .0015: F.append(tuple(range(i * n, i * n + n))[::1 if i else -1])
    K.smooth(P, F, k, Q)
ball = lambda r, h=None, m=5: [(r * math.sin(max(.05, i / (m - 1)) * math.pi * .985), (1 - math.cos(i / (m - 1) * math.pi)) * (h or r)) for i in range(m)]
def leaf(K, p, d, L, w, k, up=.4, curl=.3, n=3):      # (one leaf from p along d)
    d = unit(np.array(d, float)); s = unit(np.cross(d, V(0, 1, 0)) if abs(d[1]) < .95 else V(1, 0, 0)); u = np.cross(s, d); n = n * (1 if RES == 1 else 2); P = []; Cc = []
    for i in range(n + 1):
        t = i / n; c = V(*p) + d * L * t + u * (up * L * t - curl * L * t * t); q = w * math.sin(math.pi * min(.96, .12 + .86 * t)) ** .7
        P += [c - s * q + u * q * .25, c, c + s * q + u * q * .25]; Cc += [np.array(k[0]) * (.8 + .4 * t)] * 1 + [mix(k[0], (.35, .42, .18), .25)] + [np.array(k[0]) * (.9 + .3 * t)]
    K.smooth(P, [(i * 3 + a, i * 3 + a + 1, i * 3 + a + 4, i * 3 + a + 3) for i in range(n) for a in (0, 1)], k, Cc)
def stem(K, a, b, r, k, n=4): K.tube([a, b], [r, r * .7], k, n, caps=False)
G = {}      # name: (function, how it lies: radius across, height; tint spread)
def good(name, r, h, vary=.12, lay='any'):
    def d(f): G[name] = dict(f=f, r=r, h=h, vary=vary, lay=lay); return f
    return d
STEMG = C('#5c7a2e', 10)
def fruit(name, r, h, prof, c0, c1=None, vary=.12, lay='any', star=None, n=8, lobes=0, lob=0, wob=0, m=9, patch=None, sy=1):
    a = lin(c0); b = lin(c1 or c0)
    @good(name, r, h, vary, lay)
    def f(K):
        def col(t, q):
            v = mix(a, b, t)
            if patch: w = max(0, math.cos((q - .2) * TAU)) ** 1.5; v = mix(v, lin(patch), w * .8)
            return v
        rev(K, prof, (a, m), n, col, wob, lobes=lobes, lob=lob, sy=sy)
        top = prof[-1][1]
        if star:
            for i in range(5): q = i / 5 * TAU; leaf(K, (0, top - r * .06, 0), (math.cos(q), .15, math.sin(q)), r * star, r * .16, STEMG, .1, .3, 2)
            stem(K, (0, top - .002, 0), (.004, top + r * .3, .002), r * .07, STEMG)
s_ = lambda r, h, m=5, dip=0: ball(r, h, m)[:-1] + [(r * .12, 2 * h - dip * r)]
fruit('tomato', .036, .062, s_(.036, .031, 5, .25), '#c8230f', '#d5331a', .18, star=.75)
fruit('cherry', .015, .028, s_(.015, .015, 4), '#c91f12', None, .15, star=.7, n=6)
fruit('orange', .039, .076, s_(.039, .038, 5, .1), '#e8760f', '#f08a1c', .10)
fruit('clemen', .030, .050, s_(.030, .025, 5, .1), '#ec6f0c', '#f08418', .10, star=.5)
fruit('loquat', .019, .044, [(.004, 0), (.015, .006), (.019, .020), (.014, .036), (.004, .044)], '#eda02a', '#e8921c', .14, n=6)
fruit('lemon', .029, .085, [(.005, 0), (.013, .008), (.028, .028), (.029, .048), (.014, .073), (.004, .085)], '#e9c51c', '#f0d02a', .10)
fruit('grapef', .052, .096, s_(.052, .048), '#efb43a', '#f2bf52', .10)
fruit('appleR', .037, .066, [(.012, 0), (.030, .006), (.037, .036), (.031, .060), (.013, .066), (.003, .056)], '#9c1b1c', '#b52a22', .2, patch='#c8742c')
fruit('appleG', .037, .066, [(.012, 0), (.030, .006), (.037, .036), (.031, .060), (.013, .066), (.003, .056)], '#8fae34', '#a3bd44', .15)
fruit('peach', .035, .064, s_(.035, .032, 5, .2), '#e3863d', '#c9472e', .2, patch='#b4292c', m=10)
fruit('mango', .042, .11, [(.006, 0), (.030, .012), (.042, .045), (.036, .082), (.008, .11)], '#d9862a', '#6f8a34', .2, patch='#b83a24', sy=.8)
fruit('avocado', .034, .10, [(.006, 0), (.028, .010), (.034, .034), (.024, .066), (.013, .090), (.004, .10)], '#2f4a1c', '#3f5a22', .25, n=7, m=10)
fruit('pomegr', .045, .10, [(.010, 0), (.036, .008), (.045, .042), (.034, .074), (.012, .084), (.017, .10)], '#9e1f28', '#b8362c', .2)
fruit('potato', .036, .055, [(.008, 0), (.028, .007), (.036, .026), (.029, .046), (.007, .055)], '#b08a58', '#a37d4c', .22, wob=.22, m=10, sy=1.35)
fruit('onion', .035, .078, [(.007, 0), (.027, .006), (.035, .028), (.027, .050), (.008, .064), (.004, .078)], '#c0782f', '#d39a55', .18, lobes=8, lob=.05)
fruit('onionR', .035, .076, [(.007, 0), (.027, .006), (.035, .028), (.027, .050), (.008, .062), (.004, .076)], '#6e1f3c', '#8c3a58', .18)
fruit('garlic', .027, .062, [(.010, 0), (.026, .006), (.027, .022), (.013, .040), (.005, .062)], '#e3dccb', '#d9cfc0', .06, lobes=8, lob=.22, m=10)
fruit('beet', .036, .085, [(.003, 0), (.012, .018), (.033, .038), (.036, .056), (.016, .078), (.006, .085)], '#4a1526', '#5c2030', .2, m=10)
fruit('pepR', .037, .092, [(.010, 0), (.026, .004), (.031, .030), (.038, .066), (.030, .088), (.008, .084)], '#b81a12', None, .15, star=.4, lobes=4, lob=.28)
fruit('pepY', .037, .092, [(.010, 0), (.026, .004), (.031, .030), (.038, .066), (.030, .088), (.008, .084)], '#e6ab10', None, .12, star=.4, lobes=4, lob=.28)
fruit('pepG', .037, .092, [(.010, 0), (.026, .004), (.031, .030), (.038, .066), (.030, .088), (.008, .084)], '#2f5a1c', None, .2, star=.4, lobes=4, lob=.28)
fruit('eggplant', .040, .19, [(.012, 0), (.035, .012), (.040, .050), (.031, .105), (.020, .155), (.008, .172)], '#1e0f24', '#2a1430', .15, 'x', star=1.0)
fruit('cucum', .015, .13, [(.004, 0), (.013, .008), (.015, .050), (.0145, .095), (.011, .122), (.003, .13)], '#2d5a20', '#3f7030', .2, 'x', n=6, m=10)
fruit('zucch', .020, .16, [(.006, 0), (.018, .008), (.020, .060), (.016, .130), (.010, .152), (.009, .16)], '#7fa05a', '#8aa964', .15, 'x', n=6)
fruit('carrot', .017, .17, [(.002, 0), (.008, .040), (.014, .110), (.017, .155), (.007, .17)], '#df6a14', '#e4761e', .12, 'x', n=6, m=10)
fruit('melon', .068, .15, s_(.068, .075), '#d9b34e', '#cfa744', .12, m=10, lobes=10, lob=.04)
fruit('fig', .023, .050, [(.006, 0), (.020, .006), (.023, .020), (.010, .042), (.003, .050)], '#3a2036', '#5a4a3e', .2, n=6, m=10)
fruit('date', .012, .040, [(.004, 0), (.011, .006), (.012, .022), (.008, .036), (.003, .040)], '#4a230f', '#5f3216', .25, 'x', n=5)
@good('melonW', .12, .24, .15)
def f(K): a, b = lin('#1e3f18'), lin('#5f8a3c'); rev(K, s_(.12, .12, 7), (a, 9), 14, lambda t, q: mix(a, b, 1 if (q * 14) % 2 >= 1 else .1))
@good('strawb', .017, .036, .15)
def f(K):
    rev(K, [(.003, 0), (.010, .008), (.016, .022), (.015, .031), (.004, .035)], C('#c2161a'), 6, lambda t, q: mix(lin('#c2161a'), lin('#d0402c'), t * .6))
    for i in range(4): q = i / 4 * TAU; leaf(K, (0, .034, 0), (math.cos(q), .1, math.sin(q)), .014, .005, STEMG, .1, .4, 1)
@good('grapes', .055, .10, .15, 'x')
def f(K):
    R = random.Random(3)
    for i in range(26): t = i / 26; q = i * 2.4; r = .036 * math.sin(math.pi * min(.95, .15 + .8 * t)); rev(K, ball(.0148, None, 4), C('#5d1f3a'), 5, lambda *_: lin('#5a2440') * (np.ones(3) * (.8 + .5 * h01(i, 2))), at=(r * math.cos(q), t * .12 - .005, r * math.sin(q)))
    stem(K, (0, .12, 0), (.01, .17, 0), .003, C('#7a6a34', 10))
@good('grapesG', .055, .10, .12, 'x')
def f(K):
    for i in range(26): t = i / 26; q = i * 2.4; r = .036 * math.sin(math.pi * min(.95, .15 + .8 * t)); rev(K, ball(.0148, None, 4), C('#a5b34a'), 5, lambda *_: lin('#a5b34a') * (np.ones(3) * (.8 + .4 * h01(i, 2))), at=(r * math.cos(q), t * .12 - .005, r * math.sin(q)))
    stem(K, (0, .12, 0), (.01, .17, 0), .003, C('#7a6a34', 10))
@good('banana', .10, .07, .08)
def f(K):
    Y, B = lin('#e5bb26'), lin('#4a3a1c')
    for i in range(6):
        a = (i - 2.5) * .19; L = [V(math.sin(a) * (.02 + .10 * t), .055 - .07 * (t - .4) ** 2 * 3 + .012 * (i % 2), .10 - .19 * t) + V(math.sin(a) * .03, .0, 0) for t in np.linspace(0, 1, 5 * (1 if RES == 1 else 2))]
        K.tube(L, [.006] + [.0165] * (len(L) - 2) + [.005], (Y, 9), 5 * (1 if RES == 1 else 2), caps=False); K.tube([L[-1], L[-1] + (L[-1] - L[-2]) * .12], .0055, (B, 10), 4)
    K.tube([(0, .012, .10), (0, .02, .125)], .016, C('#8a7a30', 10), 6)
@good('pineap', .055, .30, .12)
def f(K):
    a, b = lin('#b0701e'), lin('#6e6a24'); rev(K, [(.030, 0), (.050, .02), (.056, .07), (.052, .13), (.030, .17)], (a, 10), 10, lambda t, q: mix(a, b, .5 + .5 * math.sin(q * TAU * 6 + t * 26)) * (.8 + .4 * h01(round(q * 12), round(t * 7))), .06)
    for i in range(12): q = i * 2.4; leaf(K, (0, .165, 0), (math.cos(q) * (.9 - i * .06), 1, math.sin(q) * (.9 - i * .06)), .09 + .05 * (i / 12), .010, C('#4d6e38', 10), .1, .5, 2)
def head(name, r, k, k2, n1, frill, h=.9, vary=.12, core=None):
    @good(name, r, r * 1.5, vary)
    def f(K):
        if core: rev(K, s_(r * .82, r * .72, 5), (lin(core), 10), 9, lambda t, q: mix(lin(core), lin(k), .3 * h01(round(q * 9), 5)), .10)
        for i in range(n1 * (1 if RES == 1 else 2)):
            q = i * 2.4; t = i / (n1 * (1 if RES == 1 else 2)); c = mix(lin(k), lin(k2), t); d = V(math.cos(q) * (1.1 - t), .35 + t * 1.5, math.sin(q) * (1.1 - t)); leaf(K, (math.cos(q) * r * .15, r * .1, math.sin(q) * r * .15), d, r * (1.25 - .25 * t) * h, r * (.62 - .2 * t), (c, 10), .35, .55 + frill, 3)
head('cabbage', .085, '#7f9c5c', '#a9bd84', 7, .1, .95, core='#a8bd86'); head('cabbR', .080, '#54304e', '#7a4a6c', 7, .1, .95, core='#6a3c5e')
head('lettuce', .085, '#5c8a2c', '#9dbb52', 16, .35, 1.15); head('lettR', .080, '#5f2a26', '#7f8a3c', 16, .4, 1.1)
@good('caulif', .085, .12, .05)
def f(K):
    for i in range(22 * (1 if RES == 1 else 2)):
        t = (i + .5) / (22 * (1 if RES == 1 else 2)); q = i * 2.4; e = math.acos(1 - t); rev(K, ball(.026 if RES == 1 else .02, None, 4), C('#e4dcc2', 10), 5, lambda a, b: mix(lin('#b9b08e'), lin('#ece5cf'), a), .15, at=(.055 * math.sin(e) * math.cos(q), .030 + .058 * math.cos(e), .055 * math.sin(e) * math.sin(q)))
    for i in range(7): q = i / 7 * TAU; leaf(K, (math.cos(q) * .03, .01, math.sin(q) * .03), (math.cos(q), .8, math.sin(q)), .12, .034, C('#6f9148', 10), .2, .5, 3)
@good('broc', .070, .12, .12)
def f(K):
    rev(K, [(.018, 0), (.020, .05), (.034, .07)], C('#7d9a56', 10), 7)
    for i in range(24 * (1 if RES == 1 else 2)): t = (i + .5) / (24 * (1 if RES == 1 else 2)); q = i * 2.4; e = math.acos(1 - t * .95); rev(K, ball(.021, None, 4), C('#2f5426', 10), 5, lambda a, b: mix(lin('#23431c'), lin('#4a6f38'), a), .3, at=(.048 * math.sin(e) * math.cos(q), .055 + .045 * math.cos(e), .048 * math.sin(e) * math.sin(q)))
def bunch(name, r, L, k, k2, n1, w, root=None, vary=.15):
    @good(name, r, r * 1.3, vary, 'z')
    def f(K):          # (a tied bunch lying down, its leaves toward +z)
        R = random.Random(name); m = n1 * (1 if RES == 1 else 3)
        for i in range(m):
            a = R.uniform(-1, 1); b = R.uniform(0, 1); z0 = L * R.uniform(.30, .62); p = V(a * r * .7, .006 + b * r * 1.1, z0); leaf(K, p, (a * .5, .25 * (b - .2), 1), L * R.uniform(.28, .42), w * R.uniform(.7, 1.2), (mix(lin(k), lin(k2), R.random()), 10), .1, .3, 2)
        for i in range(7): a = (i - 3) / 3; K.tube([(a * r * .22, .012 + .012 * (i % 2), 0), (a * r * .6, .02 + .012 * (i % 2), L * .55)], .0028, (lin(k2), 10), 4, caps=False)
        K.tube([(-r * .30, .014, L * .13), (0, .034, L * .13), (r * .30, .014, L * .13)], .0035, C('#c8402c', -4), 4)
        if root:
            for i in range(7): a = (i - 3) / 3; rev(K, ball(root[1], root[1] * 1.15, 4), C(root[0]), 6, None, at=(a * r * .55, root[1] * (i % 2) * 1.2, -root[1] * 1.5), ax=(0, 0, -1) if 0 else None)
bunch('parsley', .055, .26, '#2c5a1c', '#4f7f30', 22, .024); bunch('mint', .055, .26, '#2f6626', '#5c8f44', 20, .022); bunch('dill', .05, .28, '#3f6f34', '#6b9450', 26, .010); bunch('scall', .035, .36, '#4a7a34', '#8fae66', 12, .008, ('#e6e2d2', .009)); bunch('radish', .055, .26, '#3f6e2a', '#6f9444', 12, .032, ('#c22a48', .014)); bunch('chard', .07, .34, '#2f5a22', '#4f7a32', 12, .045)
@good('corn', .025, .19, .08, 'x')
def f(K): a, b = lin('#e6bb34'), lin('#8fae52'); rev(K, [(.012, 0), (.023, .02), (.024, .10), (.012, .17), (.003, .19)], (a, 9), 8, lambda t, q: a * (.85 + .25 * h01(round(q * 8), round(t * 20))) if t > .35 else mix(b, lin('#a8bd74'), h01(round(q * 8), 1)), .04)
@good('mushr', .022, .034, .06)
def f(K): rev(K, [(.008, 0), (.008, .012), (.021, .014), (.022, .021), (.014, .031), (.002, .034)], C('#dcd2c0', 10), 7)
# ---- the baker's
CR, CR2 = lin('#a8622a'), lin('#d9a662')
def loaf(name, L, r, h, top, side, vary=.1, seeds=None, cuts=0, braid=0):
    @good(name, L / 2, h, vary, 'flat')
    def f(K):
        t0, s0 = lin(top), lin(side)
        if braid:
            for s in range(3):
                n = 9 * (1 if RES == 1 else 2); P = [V((t - .5) * L, .30 * h + .42 * h * abs(math.sin(t * math.pi)) ** .4 + .16 * h * math.sin(t * 15.7 + s * 2.1), r * .52 * math.sin(t * 15.7 / 2 * 2 + s * 2.1 + 1.57)) for t in np.linspace(.02, .98, n)]
                K.tube(P, [r * .42 * (.35 + .65 * abs(math.sin(math.pi * (i + .6) / (n + .2))) ** .5) for i in range(n)], (t0 * (.9 + .12 * s), 9), 6 * (1 if RES == 1 else 2), caps=True)
        else:
            n = 10; P, Cc = [], []; w = 7
            for i in range(n + 1):
                for j in range(w + 1):
                    u, v = i / n * 2 - 1, j / w * 2 - 1; e = max(0, 1 - abs(u) ** 3.2) ** .42; y = h * e * max(0, 1 - abs(v) ** 2.6) ** .55; c = cuts and abs(((u * .5 + .5) * cuts + v * .18) % 1 - .5) < .10 and abs(v) < .6 and abs(u) < .85
                    P.append((u * L / 2, y * (.92 if c else 1), v * r * (.35 + .65 * e))); Cc.append(mix(mix(s0, t0, min(1, y / h * 1.2)), CR2 * 1.1, .8 if c else 0) * (.9 + .2 * h01(i, j)))
            K.smooth(P, [(i * (w + 1) + j, i * (w + 1) + j + 1, (i + 1) * (w + 1) + j + 1, (i + 1) * (w + 1) + j) for i in range(n) for j in range(w)], (t0, 10), Cc)
        if seeds:
            R = random.Random(1)
            for i in range(24 if RES == 1 else 160): x, z = R.uniform(-.42, .42) * L, R.uniform(-.5, .5) * r; y = h * (1 - abs(2 * x / L) ** 3.2) ** .42 * max(0, 1 - abs(z / r) ** 2.6) ** .55 * (.98 if not braid else 1.02); K.tube([(x - .0022, y, z), (x + .0022, y + .001, z)], .0014, C(seeds, 10), 3, caps=False)
loaf('challah', .30, .075, .10, '#8f4a1c', '#b5743a', .1, '#e8d8b0', braid=1); loaf('bread', .28, .075, .11, '#96592a', '#a8713c', .12, cuts=4); loaf('baguette', .52, .034, .055, '#b0702e', '#c08a48', .1, cuts=7); loaf('roll', .11, .045, .055, '#b57231', '#c99253', .12, '#ead9b4')
@good('pita', .080, .022, .08, 'flat')
def f(K): a, b = lin('#d9b888'), lin('#a8713a'); rev(K, [(.060, 0), (.080, .008), (.066, .020), (.03, .024), (.002, .023)], (a, 10), 12, lambda t, q: mix(a, b, .7 * (h01(round(q * 12), round(t * 5)) > .7)))
@good('borek', .055, .032, .12, 'flat')
def f(K):
    a, b = lin('#b8742c'), lin('#dba85c'); P = [(-.055, 0, -.035), (.055, 0, -.035), (0, 0, .055), (-.042, .026, -.024), (.042, .026, -.024), (0, .026, .038), (0, .034, 0)]
    K.smooth(P, [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 6), (4, 5, 6), (5, 3, 6)], (a, 9), [b, b, b, a, a, a, a * .85])
@good('rugel', .030, .030, .15, 'flat')
def f(K):
    a, b = lin('#7f4418'), lin('#2a130a')
    for i, r in enumerate((.010, .015, .010)): rev(K, [(r * .7, -.012), (r, -.008), (r, .008), (r * .7, .012)], (a, 9), 7, lambda t, q: mix(a, b, 1 if .3 < t < .55 else .1), at=((i - 1) * .017, .015, 0), ax=(1, 0, .15))
@good('bagel', .085, .028, .1, 'flat')
def f(K): K.ring((0, .014, 0), .065, .015, C('#a8642a'), 'y', 14 * (1 if RES == 1 else 2), 6); [K.tube([(math.sin(i * 2.4) * .065, .029, math.cos(i * 2.4) * .065), (math.sin(i * 2.4) * .065 + .003, .0295, math.cos(i * 2.4) * .065)], .0014, C('#ead9b0', 10), 3, caps=False) for i in range(16)]
@good('knafeh', .05, .03, .08, 'flat')
def f(K): K.box(-.045, .045, 0, .028, -.03, .03, C('#d8791c'), .006); K.box(-.012, .012, .028, .032, -.012, .012, C('#6f8f3c', 10), .001)
# ---- the fishmonger's and the butcher's
def fish(name, L, d, w, top, side, belly, stripe=None, vary=.1):
    @good(name, L / 2, w, vary, 'flat')
    def f(K):          # (on its side, the head to -x)
        a, s, b = lin(top), lin(side), lin(belly); n = 9 * (1 if RES == 1 else 2); m = 8 * (1 if RES == 1 else 2); P, Cc = [], []
        for i in range(n + 1):
            t = i / n; e = (math.sin(math.pi * min(1, t * .93 + .05) ** .72)) ** .8 * (1 - .15 * t) + .04; x = (t - .5) * L * .84
            for j in range(m): q = j / m * TAU; z = math.cos(q) * d / 2 * e; y = w / 2 + math.sin(q) * w / 2 * e; P.append((x, y, z)); c = mix(mix(s, a, max(0, math.cos(q)) ** .8), b, max(0, -math.cos(q)) ** .8); Cc.append((c if not stripe or int(t * 11) % 2 else c * .55) * (.88 if t < .2 else 1) * (.9 + .2 * h01(i, j)))
        K.smooth(P, [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)], (s, 9), Cc)
        x = L * .40; K.flat([(x - .01, w * .5, 0), (x + L * .11, w * .5, d * .42), (x + L * .07, w * .5, 0), (x + L * .11, w * .5, -d * .42)], (a, 9)); K.flat([(-L * .12, w * .5, d * .46), (L * .02, w * .5, d * .68), (L * .16, w * .5, d * .38)], (a * .9, 9))
        e = -L * .345; rev(K, ball(.0085, None, 4), C('#0b0b0c'), 6, at=(e, w * .80, d * .10)); K.ring((e, w * .90, d * .10), .009, .0018, C('#c9b46a'), 'y', 8, 3)
fish('bream', .30, .125, .042, '#5a6469', '#a9b0b2', '#d9d8d2'); fish('mullet', .24, .06, .036, '#a04a38', '#c8705a', '#e0b8a4'); fish('bass', .38, .09, .05, '#4f5a60', '#98a2a6', '#d6d6d0'); fish('sardin', .15, .030, .020, '#3a5468', '#a4b2ba', '#dcdedd')
@good('salmon', .12, .035, .08, 'flat')
def f(K):
    a, b = lin('#d9632c'), lin('#efa57a'); n = 12; P, Cc = [], []
    for i in range(n + 1):
        for j in range(6): t, v = i / n, j / 5; P.append(((t - .5) * .24, .034 * (1 - (2 * v - 1) ** 4 * .6), (v - .5) * .10)); Cc.append(b if (i + (abs(j - 2))) % 3 == 0 else a)
    K.smooth(P, [(i * 6 + j, i * 6 + j + 1, (i + 1) * 6 + j + 1, (i + 1) * 6 + j) for i in range(n) for j in range(5)], (a, 9), Cc)
@good('shrimp', .035, .02, .12)
def f(K):
    n = 8; L = [V(.024 * math.cos(t), .009, .024 * math.sin(t)) for t in np.linspace(-.6, 3.4, n)]; K.tube(L, [.003] + [.008 - i * .0007 for i in range(n - 1)], C('#d98a66'), 5, caps=False)
def slab(name, L, W, H, c, fat, m, vary=.1):
    @good(name, L / 2, H, vary, 'flat')
    def f(K):
        a, b = lin(c), lin(fat); n = 9; w = 7; P, Cc = [], []
        for i in range(n + 1):
            for j in range(w + 1):
                u, v = i / n * 2 - 1, j / w * 2 - 1; r = 1 + .14 * math.sin(3 * math.atan2(v, u) + m); e = max(abs(u), abs(v)); q = (1 - .5 * min(u * u, v * v) * 1.0) * r; P.append((u * L / 2 * q, H * (1 if e < .95 else .0), v * W / 2 * q)); Cc.append(b if e > .70 and v > -.4 or h01(i, j, m) > .86 else a * (.85 + .3 * h01(i, j)))
        K.smooth(P, [(i * (w + 1) + j, i * (w + 1) + j + 1, (i + 1) * (w + 1) + j + 1, (i + 1) * (w + 1) + j) for i in range(n) for j in range(w)], (a, 9), Cc)
slab('steak', .20, .13, .028, '#7d1a1a', '#d8c0a4', 1); slab('chops', .13, .09, .022, '#a8403a', '#e0ccb4', 2); slab('schnit', .15, .10, .012, '#d99a84', '#e4b8a0', 3)
@good('sausage', .10, .035, .12, 'flat')
def f(K):
    for i in range(3): K.tube([V((t - .5) * .17, .016 + .006 * (i % 2), (i - 1) * .032 + .02 * math.sin(t * 3 + i)) for t in np.linspace(0, 1, 6)], [.006, .0145, .015, .015, .0145, .006], C('#8a3220'), 6)
@good('chicken', .10, .12, .06, 'flat')
def f(K):
    a = C('#e0b890'); rev(K, [(.02, 0), (.055, .02), (.070, .06), (.058, .12), (.022, .16)], a, 10, None, .06, at=(-.08, .058, 0), ax=(1, 0, 0), sy=.85)
    for s in (-1, 1): rev(K, [(.034, 0), (.036, .03), (.020, .08), (.012, .11), (.014, .125)], a, 7, at=(.02, .055, s * .045), ax=(.8, .35, s * .15)); rev(K, [(.016, 0), (.018, .03), (.010, .07)], a, 5, at=(-.05, .07, s * .058), ax=(.9, -.1, s * .5))
@good('salami', .04, .30, .15, 'x')
def f(K): a = lin('#6a2420'); rev(K, [(.006, 0), (.030, .012), (.034, .05), (.034, .24), (.028, .285), (.006, .30)], (a, 10), 8, lambda t, q: mix(a, lin('#c8b8a4'), .5 * h01(round(q * 8), round(t * 18))))
@good('cheeseW', .12, .085, .08, 'flat')
def f(K): a = lin('#d9a83c'); rev(K, [(.105, 0), (.12, .010), (.122, .042), (.12, .075), (.108, .085), (.002, .086)], (a, 9), 16, lambda t, q: a * (.9 + .2 * h01(round(q * 16), round(t * 5))))
@good('feta', .07, .07, .04, 'flat')
def f(K): K.box(-.065, .065, 0, .065, -.045, .045, C('#ebe7da', 10), .008)
@good('halva', .13, .11, .15, 'flat')
def f(K):          # (a wheel with a slice cut out, its crumbly face)
    a, b = lin('#b98c58'), lin('#5a3018'); n = 14 * (1 if RES == 1 else 2); P, Cc = [(0, 0, 0), (0, .10, 0)], [a, a]
    for i in range(n + 1): q = .45 + i / n * (TAU - 1.0); P += [(math.cos(q) * .115, 0, math.sin(q) * .115), (math.cos(q) * .118, .05, math.sin(q) * .118), (math.cos(q) * .108, .10, math.sin(q) * .108), (math.cos(q) * .05, .108, math.sin(q) * .05)]; Cc += [a * .8, a, a * 1.1, mix(a, b, h01(i, 4))]
    F = []
    for i in range(n): j = 2 + i * 4; F += [(j, j + 1, j + 5, j + 4), (j + 1, j + 2, j + 6, j + 5), (j + 2, j + 3, j + 7, j + 6), (j + 3, 1, j + 7)]
    e = 2 + n * 4; F += [(0, 1, 5, 4), (0, 4, 3, 2), (0, 1, e + 3, e + 2), (0, e + 2, e + 1, e)]; K.smooth(P, F, (a, 10), Cc)
    for i in range(9): q = .7 + i / 9 * 5; r = .05 + .045 * h01(i, 2); K.box(math.cos(q) * r - .008, math.cos(q) * r + .008, .10, .112, math.sin(q) * r - .005, math.sin(q) * r + .005, (b if i % 3 else lin('#7f8f3c'), 10), .001)
# ---- cloth, shoes, hats, bags, household things
def tee(K, k, L=.62, W=.42, dress=0, sl=.16):     # (hung at y 0, down)
    n = 7 if RES == 1 else 12; R = lambda u, v: V((u - .5) * W * (1 + dress * v) , -.02 - v * L + (.02 * math.cos((u - .5) * 6) if v == 0 else 0), .018 * math.sin(u * 19 + v * 3) * (.3 + v) + .008 * math.sin(v * 9 + u * 5))
    K.sheet(R, n, n, k, lambda u, v: .82 + .22 * math.sin(u * 19 + v * 3 + 1.2))
    if sl:
        for s in (-1, 1): K.sheet(lambda u, v: V(s * (W / 2 + sl * u * .75), -.02 - sl * u * .9 - v * .17, .012 * math.sin(v * 6 + u * 3)), 3, 3, k, lambda u, v: .85 + .1 * v)
def hanger(K): K.tube([(-.19, -.045, 0), (0, .035, 0), (.19, -.045, 0), (-.19, -.045, 0)], .0045, C('#22252a', -4), 4); K.tube([(0, .035, 0), (0, .07, 0), (.015, .09, 0)], .002, C('#9a9ea2', -2), 4)
TX = C('#e8e8e8', 8)
@good('tshirt', .22, .7, .9, 'hang')
def f(K): hanger(K); tee(K, TX); tee(K, TX, .60) if 0 else None
@good('dressH', .24, 1.05, .9, 'hang')
def f(K): hanger(K); tee(K, TX, 1.0, .36, .55, 0)
@good('pants', .18, 1.0, .9, 'hang')
def f(K):
    hanger(K)
    for s in (-1, 1): K.sheet(lambda u, v: V(s * (.005 + .165 * u + .02 * v), -.04 - v * .92, .02 * math.sin(u * 7 + v * 2)), 3, 7, TX, lambda u, v: .85 + .15 * math.sin(u * 7 + v))
@good('foldC', .15, .035, .9, 'flat')
def f(K): K.box(-.145, .145, 0, .036, -.12, .12, TX, .014); K.box(-.142, .142, .016, .020, .115, .124, (lin('#8a8a8a'), 8), .001)
@good('socks', .05, .22, .9, 'hang')
def f(K):
    for s in (-1, 1): K.tube([(s * .018, 0, 0), (s * .020, -.13, 0), (s * .024, -.18, .012), (s * .03, -.20, .075)], [.026, .024, .027, .018], TX, 6)
    K.box(-.05, .05, -.035, .008, -.012, .034, C('#d8d2c2', 3), .002)
@good('hatS', .17, .12, .25, 'flat')
def f(K):
    a = lin('#d2ac68'); rev(K, [(.165, .012), (.172, .004), (.130, .006), (.090, .010), (.086, .055), (.080, .096), (.058, .108), (.002, .100)], (a, 10), 14, lambda t, q: lin('#26221e') if .42 < t < .55 else a * (.85 + .2 * h01(round(q * 14), round(t * 7))))
@good('cap', .10, .11, .9, 'flat')
def f(K): rev(K, [(.088, 0), (.092, .03), (.080, .075), (.045, .102), (.002, .108)], TX, 10); K.sheet(lambda u, v: V((u - .5) * .17 * (1 - .15 * v), .006 + .012 * math.sin(math.pi * u) - .012 * v, .078 * math.sin(math.pi * (.15 + .7 * u)) + .075 * v * math.sin(math.pi * (.12 + .76 * u)) ** .5), 6, 2, TX, lambda u, v: .9)
@good('bag', .17, .45, .9, 'hang')
def f(K):
    K.box(-.16, .16, -.46, -.18, -.045, .045, (lin('#e8e8e8'), 8), .02); K.box(-.165, .165, -.21, -.185, -.05, .05, (lin('#b8b8b8'), 8), .006); K.box(-.10, .10, -.42, -.28, .040, .058, (lin('#cfcfcf'), 8), .008)
    for z in (-.03, .03): K.tube([(-.10, -.19, z), (-.08, -.02, z * .5), (0, .02, 0), (.08, -.02, z * .5), (.10, -.19, z)], .008, (lin('#6a5038'), 8), 5, .04)
@good('shoes', .14, .10, .8, 'flat')
def f(K):
    for s in (-1, 1):
        with K.at(s * .055, 0, 0, ry=s * 4):
            K.box(-.042, .042, 0, .022, -.135, .135, C('#e2e0da', -4), .012); P, n = [], 8
            K.sheet(lambda u, v: V(math.cos(math.pi * (1 - v)) * (.040 - .006 * u), .02 + math.sin(math.pi * v) * (.075 - .045 * max(0, u - .35) / .65 * 1.1), -.125 + .25 * u), 7, 6, TX, lambda u, v: .75 if u < .3 and .3 < v < .7 else .95)
            for i in range(3): K.tube([(-.022, .075 - i * .011, .0 + i * .026), (.022, .075 - i * .011, .0 + i * .026)], .0032, C('#f0efe9', 8), 3)
@good('flip', .13, .03, .9, 'flat')
def f(K):
    for s in (-1, 1): K.box(s * .055 - .042, s * .055 + .042, 0, .02, -.13, .13, (lin('#d8d8d8'), 14), .010); K.tube([(s * .055 - .034, .018, -.02), (s * .055, .038, .06), (s * .055 + .034, .018, -.02)], .006, C('#22252a', -4), 5)
@good('scarf', .12, .8, .9, 'hang')
def f(K): K.sheet(lambda u, v: V((u - .5) * (.20 + .06 * v), -v * .80, .03 * math.sin(u * 14) * (.4 + .6 * v)), 8, 5, TX, lambda u, v: (.5 if int(v * 12) % 3 == 0 else 1) * (.85 + .15 * math.sin(u * 14)))
@good('pot', .13, .16, .3, 'flat')
def f(K):
    rev(K, [(.10, 0), (.125, .012), (.13, .05), (.13, .125), (.134, .128), (.128, .135), (.09, .155), (.002, .162)], C('#b4b8ba', -2), 16); rev(K, [(.016, .16), (.022, .175), (.016, .185), (.002, .187)], C('#1b1b1c', -4), 7)
    for s in (-1, 1): K.tube([(s * .125, .10, -.035), (s * .165, .105, -.03), (s * .165, .105, .03), (s * .125, .10, .035)], .007, C('#1b1b1c', -4), 5, .01)
@good('bowl', .12, .09, .9, 'flat')
def f(K): rev(K, [(.055, 0), (.060, .004), (.095, .045), (.12, .085), (.125, .088), (.115, .084), (.088, .042), (.05, .012), (.002, .010)], (lin('#e6e6e6'), 14), 14)
@good('bucket', .14, .28, .9, 'flat')
def f(K): rev(K, [(.10, 0), (.105, .01), (.135, .25), (.145, .255), (.145, .27), (.130, .268), (.10, .02), (.002, .018)], (lin('#e6e6e6'), 14), 14); K.tube([(-.14, .255, 0), (-.10, .33, .03), (0, .36, .04), (.10, .33, .03), (.14, .255, 0)], .003, C('#9a9ea2', -2), 4)
@good('broom', .14, 1.35, .9, 'hang')
def f(K): K.tube([(0, .1, 0), (0, -1.1, 0)], .011, C('#c08a48', 4), 6); K.box(-.13, .13, -1.16, -1.10, -.02, .02, (lin('#e6e6e6'), 14), .008); [K.box(-.13 + i * .029, -.13 + i * .029 + .025, -1.27 - .01 * (i % 2), -1.15, -.022, .022, (lin('#b8b8b8'), 14), .004) for i in range(9)]
@good('phonec', .04, .16, .9, 'hang')
def f(K): K.box(-.045, .045, -.20, 0, -.002, .002, C('#ece9e2', 3), .001); K.box(-.036, .036, -.185, -.035, .002, .012, (lin('#e6e6e6'), 14), .006); K.box(-.028, -.004, -.065, -.042, .012, .0145, C('#141416', -3), .003)
@good('sungl', .07, .04, .5, 'flat')
def f(K):
    for s in (-1, 1): rev(K, [(.002, 0), (.026, .001), (.027, .004), (.002, .005)], C('#17181b', -3), 9, at=(s * .032, .028, 0), ax=(0, .25, 1)); K.tube([(s * .058, .035, 0), (s * .064, .033, -.06), (s * .062, .012, -.10)], .003, C('#3a2416', -4), 4)
@good('toy', .08, .16, .9, 'flat')
def f(K):
    k = (lin('#e2e2e2'), 8)
    for p, r in (((0, .055, 0), .052), ((0, .125, .01), .040), ((-.030, .160, .01), .015), ((.030, .160, .01), .015), ((-.045, .025, .035), .022), ((.045, .025, .035), .022), ((-.05, .080, .02), .018), ((.05, .080, .02), .018)): rev(K, ball(r, None, 5), k, 7, at=(p[0], p[1] - r, p[2]))
@good('soap', .035, .03, .9, 'flat')
def f(K): K.box(-.036, .036, 0, .028, -.024, .024, (lin('#e0dccc'), 10), .009)
@good('ceram', .09, .035, .9, 'flat')
def f(K): a = lin('#d8d8d8'); rev(K, [(.04, 0), (.045, .004), (.088, .026), (.092, .030), (.080, .026), (.04, .010), (.002, .009)], (a, 9), 16, lambda t, q: mix(a, lin('#2a2a2e'), .8) if t > .55 and int(q * 16) % 2 else a)
@good('cup', .042, .14, .5, 'flat')
def f(K): rev(K, [(.028, 0), (.030, .004), (.040, .105), (.043, .108), (.040, .120), (.018, .132), (.002, .133)], (lin('#e2571a'), 9), 10, lambda t, q: lin('#e8e8e6') if t > .62 else lin('#e2d8c8') * .9 if t < .05 else lin('#ffffff')); K.tube([(.004, .13, 0), (.020, .19, 0)], .0035, C('#c8402c', -4), 5)
def flowers(name, cols, r=.09):
    @good(name, r, .42, .15, 'flat')
    def f(K):
        R = random.Random(name)
        for i in range(13 * (1 if RES == 1 else 2)):
            q = i * 2.4; t = math.sqrt(i / 26 * (1 if RES > 1 else 2)); p = V(math.cos(q) * r * t, .40 - .07 * t + R.uniform(-.02, .02), math.sin(q) * r * t); c = lin(cols[i % len(cols)])
            K.tube([(p[0] * .25, 0, p[2] * .25), p], .003, C('#4f7a34', 10), 3, caps=False)
            for j in range(6): a = j / 6 * TAU + i; leaf(K, p, (math.cos(a), .45, math.sin(a)), .026, .011, (c, 10), .2, .5, 1)
            rev(K, ball(.007, None, 3), C('#e0b030', 10), 5, at=p)
            if i % 2: leaf(K, p * V(.5, .5, .5), (math.cos(q), .8, math.sin(q)), .12, .018, C('#3f6e30', 10), .1, .4, 2)
flowers('flowA', ['#d8324a', '#e87a9a', '#f0ece2']); flowers('flowB', ['#e8b020', '#e07b24', '#f0e2a0']); flowers('flowC', ['#7a4aa8', '#b890d8', '#f0ece8'])
# ---- what is sold loose: only its picture on a mound (grain: name, the grain's shape, colours, size in metres)
GR = {}
def grain(n, sh, cols, s, m=10): GR[n] = (sh, [lin(c) for c in cols], s, m)
grain('paprika', 'pow', ['#a82410', '#b83418'], .0); grain('turmer', 'pow', ['#d98a08', '#e09a14'], .0); grain('cumin', 'pow', ['#7d5a2c', '#8a6636'], .0); grain('curry', 'pow', ['#c07c14', '#a86a18'], .0); grain('sumac', 'pow', ['#5c1420', '#6e2030'], .0); grain('zaatar', 'grn', ['#5c6a30', '#78823c', '#c8b88a'], .003); grain('cinnam', 'stk', ['#6a3818', '#83491f'], .07); grain('bpepper', 'rnd', ['#1f1a16', '#33291f'], .005)
grain('rosebud', 'rnd', ['#8c2f48', '#a84a60', '#5c5a34'], .012); grain('chili', 'pep', ['#8a1410', '#a82018'], .045); grain('salt', 'pow', ['#e0dcd4', '#e8e6e0'], .0)
grain('almond', 'nut', ['#8a4f22', '#9c6030'], .022); grain('cashew', 'kid', ['#d9b888', '#e2c699'], .026); grain('pistach', 'nut', ['#c8b084', '#d6c298', '#7f8f3c'], .018); grain('walnut', 'lmp', ['#a8763c', '#8c5c2a'], .030); grain('peanut', 'nut', ['#b07a48', '#c08c58'], .016); grain('sunfl', 'sed', ['#2a2622', '#cfc8b8', '#4a443c'], .014); grain('pumpk', 'sed', ['#d8d0b4', '#e2dcc4'], .018)
grain('raisin', 'lmp', ['#2f1a14', '#4a2c1c'], .013); grain('apric', 'dsk', ['#d9771c', '#e08a30', '#b85c14'], .034); grain('cranb', 'lmp', ['#7a1420', '#94202c'], .012); grain('prune', 'lmp', ['#1c1216', '#2c1a20'], .030); grain('dkiwi', 'dsk', ['#7f9c34', '#94ac44'], .034); grain('dmango', 'stk', ['#e08a1c', '#eba23a'], .07); grain('ginger', 'dsk', ['#d8b45c', '#e2c478'], .024)
grain('gummy', 'dsk', ['#d02a2a', '#e8a81c', '#3f9c3a', '#e2571a', '#c84a94'], .024, 9); grain('delight', 'cub', ['#d87a94', '#e8d8b8', '#a8c07a', '#e0a040'], .028); grain('choc', 'cub', ['#2a140c', '#4a2818', '#c8a070'], .024); grain('lico', 'stk', ['#c81c24', '#1a1416'], .08, 9)
grain('olivG', 'egg', ['#7a8234', '#8f9444', '#6a7028'], .024, 9); grain('olivB', 'egg', ['#1c1418', '#2c1c24'], .024, 9); grain('olivK', 'egg', ['#5a2a34', '#6e3c40', '#4a3a2c'], .026, 9); grain('pickle', 'cig', ['#6a7a2c', '#7f8c3c'], .070, 9); grain('pepper', 'pep', ['#a8b040', '#c8b830', '#b83420'], .060, 9)
grain('lentil', 'rnd', ['#c8642c', '#b85420'], .005); grain('chickp', 'rnd', ['#d2b078', '#dcc090'], .009); grain('beans', 'egg', ['#e0d8c4', '#5c1c1c'], .014); grain('rice', 'sed', ['#e6e0d0', '#efeadc'], .006); grain('mince', 'pow', ['#9c2c28', '#c06a5c'], .0, 9); grain('ice', 'cub', ['#dfe8ec', '#c8d6dc', '#f0f4f5'], .022, 11); grain('coffee', 'egg', ['#2c180c', '#3c2212'], .010)

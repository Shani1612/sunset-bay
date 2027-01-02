"""The field's vehicles and the bus shelter, made anew with the details one sees from a few metres: rounded edges, tyres on rims, cabs with doors, mirrors
and lamps, rails, hoses, hatches. Metres; x forward, y up. Used by make_airport_kit.py --new (city/assets/new/airport/kit.glb)."""
import math
import numpy as np
from mb import MB, hexc
pi = math.pi; TY = '#1b1c1e'; RIM = '#c3c7c9'; DK = '#25282b'; GAL = '#a8adb0'; GL = '#131a20'; RUB = '#151617'


def cb(b, a, c, col, r=.03, m='ap', at=(0, 0, 0), rot=0, low=.55):
    """A box with its edges cut (r), its lower edge a little darker, as dirt gathers there"""
    if min(abs(np.subtract(a, c))) < .07: b.box(tuple(np.minimum(a, c)), tuple(np.maximum(a, c)), col, m, rot, at); return      # (a thin one: its edge is not seen)
    a, c = np.minimum(a, c).astype(float), np.maximum(a, c).astype(float); r = min(r, *(c - a) * .45); C = hexc(col); cr, sr = math.cos(rot), math.sin(rot)
    def q(i, k): s = [a[j] if not i >> j & 1 else c[j] for j in range(3)]; s = [s[j] + (0 if j == k else r * (1 if not i >> j & 1 else -1)) for j in range(3)]; return (at[0] + s[0] * cr - s[2] * sr, at[1] + s[1], at[2] + s[0] * sr + s[2] * cr), (C * (low + (1 - low) * .6) if not i >> 1 & 1 else C)
    def f(V, n):
        P = np.array([v[0] for v in V]); k = np.cross(P[1] - P[0], P[2] - P[0]); w = np.array((n[0] * cr - n[2] * sr, n[1], n[0] * sr + n[2] * cr)); V = V if k @ w > 0 else V[::-1]; b.face([v[0] for v in V], np.array([v[1] for v in V]), m)
    for k in range(3):
        u, v = (k + 1) % 3, (k + 2) % 3
        for s in (0, 1): n = [0, 0, 0]; n[k] = 2 * s - 1; f([q(s << k | p << u | o << v, k) for p, o in ((0, 0), (1, 0), (1, 1), (0, 1))], n)
        for p in (0, 1):
            for o in (0, 1): n = [0, 0, 0]; n[u] = 2 * p - 1; n[v] = 2 * o - 1; i0 = p << u | o << v; i1 = i0 | 1 << k; f([q(i0, u), q(i1, u), q(i1, v), q(i0, v)], n)
    for i in range(8): f([q(i, 0), q(i, 1), q(i, 2)], [1 if i >> j & 1 else -1 for j in range(3)])


def wheel(b, x, z, r=.42, t=.26, s=1, seg=14):
    """One wheel, its outer face to s"""
    seg = 10 if r < .32 else seg; y = r; T = t / 2; Z = lambda v: (x, y, z + s * v); b.tube([Z(-T), Z(-T + .03), Z(T - .035), Z(T - .005), Z(T)], [r * .9, r, r, r * .93, r * .66], TY, seg, cap=False)
    b.tube([Z(T), Z(T - .012), Z(T - .07), Z(T - .05), Z(T - .045)], [r * .67, r * .6, r * .5, r * .3, r * .28], RIM, seg, 'ap_met', cap=False); b.tube([Z(T - .05), Z(T + .012), Z(T + .014)], [r * .24, r * .2, .005], '#8d9296', 8, 'ap_met'); b.tube([Z(-T + .001), Z(-T)], [r * .9, .01], RUB, seg, cap=False)
    for k in range(6): a = k * pi / 3; b.tube([(x + math.cos(a) * r * .4, y + math.sin(a) * r * .4, z + s * (T - .07)), (x + math.cos(a) * r * .4, y + math.sin(a) * r * .4, z + s * (T - .03))], .018, '#6c7175', 5, 'ap_met')
def axle(b, X, w, r=.42, t=.26, twin=()):
    for x in X:
        for s in (-1, 1): wheel(b, x, s * (w - t / 2 + .0), r, t, s)
        b.tube([(x, r, -w + t), (x, r, w - t)], .06, DK, 6, cap=False)
def arch(b, x, w, r, c=DK, d=.06):
    """A mudguard over a wheel, both sides"""
    for s in (-1, 1):
        P = [(x + math.cos(a) * r, r * .8 + math.sin(a) * r) for a in np.linspace(.12, pi - .12, 9)]
        for p, q in zip(P, P[1:]): V = [(p[0], p[1], s * (w - .34)), (q[0], q[1], s * (w - .34)), (q[0], q[1], s * (w + d)), (p[0], p[1], s * (w + d))]; b.face(V, c); b.face(V[::-1], c)
def lampq(b, x, y, z, w, h, c='#f6f1e2', m='ap_lit', s=1):
    """A lamp in its dark housing, facing s x"""
    cb(b, (x - .03 * s, y - h / 2 - .025, z - w / 2 - .025), (x + .012 * s, y + h / 2 + .025, z + w / 2 + .025), DK, .012); V = [(x + .016 * s, y - h / 2, z + w / 2), (x + .016 * s, y - h / 2, z - w / 2), (x + .016 * s, y + h / 2, z - w / 2), (x + .016 * s, y + h / 2, z + w / 2)]; b.face(V if s > 0 else V[::-1], c, m)
def line(b, P, s, c='#3a3d40', w=.014):
    """A seam on a side panel: points x, y; side z s"""
    for p, q in zip(P, P[1:]): b.box((min(p[0], q[0]) - w / 2, min(p[1], q[1]) - w / 2, s - .004), (max(p[0], q[0]) + w / 2, max(p[1], q[1]) + w / 2, s + .004), c)
def beacon(b, x, y, z): b.tube([(x, y, z), (x, y + .03, z)], .075, DK, 10); b.tube([(x, y + .03, z), (x, y + .13, z), (x, y + .16, z)], [.06, .055, .02], '#f09a1c', 10, 'ap_lit')
def rail(b, P, h, c=GAL, n=None, r=.022):
    """A hand rail along the points P, its posts and its middle bar"""
    P = [np.array(p, float) for p in P]; U = np.array((0, h, 0)); b.tube([p + U for p in P], r, c, 6, 'ap_met'); b.tube([p + U * .52 for p in P], r * .7, c, 5, 'ap_met', cap=False)
    for p, q in zip(P, P[1:]):
        k = max(1, round(np.linalg.norm(q - p) / 1.1)); [b.tube([p + (q - p) * i / k, p + (q - p) * i / k + U], r, c, 5, 'ap_met', cap=False) for i in range(k)]
    b.tube([P[-1], P[-1] + U], r, c, 5, 'ap_met', cap=False)


def cab(b, x0, x1, w, y0, y1, c, rake=.35, step=True):
    """A lorry's cab from x0 to x1 (the front), half width w: body, glass, doors, mirrors, grille, lamps"""
    k = y0 + (y1 - y0) * .5; tw = w - .07; f = x1; R = f - rake; cb(b, (x0, y0, -w), (f, k, w), c, .045)
    A = lambda q, z: (q[0], q[1], z); F0, F1, B0, B1 = (f - .02, k - .02), (R, y1), (x0, k - .02), (x0 + .03, y1)                 # (the tapered upper part)
    wm = w - .012; b.face([A(F0, wm), A(F0, -wm), A(F1, -tw), A(F1, tw)], c); b.face([A(B0, -wm), A(B0, wm), A(B1, tw), A(B1, -tw)], c)
    for s in (1, -1):
        V = [A(B0, s * wm), A(F0, s * wm), A(F1, s * tw), A(B1, s * tw)]; b.face(V if s > 0 else V[::-1], c); z = lambda t: s * (wm + (tw - wm) * t + .006); H = y1 - k; d0 = x0 + .28; yy = lambda t: k + H * t
        fx = lambda t: f - .02 - (rake - .02) * t; V = [(d0, yy(.1), z(.1)), (fx(.1) - .13, yy(.1), z(.1)), (fx(.84) - .13, yy(.84), z(.84)), (d0, yy(.84), z(.84))]; b.face(V if s > 0 else V[::-1], GL, 'ap_gl')
        line(b, [(d0 - .06, yy(.06)), (d0 - .06, y0 + .14), (f - .3, y0 + .14), (f - .22, k - .02)], s * (w + .001)); cb(b, (d0 + .02, k - .16, s * w - .01), (d0 + .18, k - .115, s * w + .025), DK, .01)
        b.tube([(f - .22, k + .1, s * w), (f - .02, k + .16, s * (w + .2)), (f - .02, k + .62, s * (w + .2)), (f - .3, k + .6, s * (w - .02))], .013, RUB, 5, cap=False); cb(b, (f - .05, k + .2, s * (w + .12)), (f + .02, k + .58, s * (w + .3)), RUB, .03)
        if step: cb(b, (x0 + .25, y0 - .16, s * (w - .2)), (f - .5, y0 - .1, s * (w + .02)), DK, .015)
        lampq(b, f, y0 + .24, s * (w - .24), .3, .17); cb(b, (f - .1, y0 + .16, s * (w - .07)), (f + .012, y0 + .32, s * (w + .006)), '#e8932a', .01)
    t0, t1 = .08, .86; n = .018; P = lambda t, z: (F0[0] + (F1[0] - F0[0]) * t + n, F0[1] + (F1[1] - F0[1]) * t + n * .5, z * (wm + (tw - wm) * t)); b.face([P(t0, .93), P(t0, -.93), P(t1, -.92), P(t1, .92)], GL, 'ap_gl')
    for z0, z1 in ((.55, .05), (-.1, -.6)): b.tube([np.array(P(t0 - .03, z0)) + (.02, 0, 0), np.array(P(t0 + .42, z1)) + (.02, 0, 0)], .008, RUB, 4)          # (the wipers)
    cb(b, (x0 + .01, y1 - .03, -tw - .01), (R + .03, y1 + .05, tw + .01), c, .035); [cb(b, (f - .01, y0 + .36 + i * .075, -w * .55), (f + .016, y0 + .4 + i * .075, w * .55), DK, .008) for i in range(4)]; cb(b, (f - .06, y0 - .1, -w - .01), (f + .09, y0 + .1, w + .01), '#3b3f43', .035); b.box((f + .09, y0 - .04, -.26), (f + .095, y0 + .06, .26), '#e7c52e')
    beacon(b, (x0 + R) / 2, y1 + .05, 0)


def carts():                                                                  # (a tow tractor and four luggage carts under canvas)
    b = MB(); c = '#e4e5e0'; cb(b, (-1.45, .34, -.72), (1.42, .86, .72), c, .05); cb(b, (.35, .84, -.62), (1.36, 1.02, .62), c, .06); cb(b, (1.38, .3, -.74), (1.52, .55, .74), DK, .03); [lampq(b, 1.43, .7, z, .16, .14) for z in (-.5, .5)]; [cb(b, (1.4, .62 + i * .06, -.3), (1.435, .65 + i * .06, .3), DK, .006) for i in range(4)]
    cb(b, (-.75, .86, -.55), (-.2, 1.08, .55), '#2b2d30', .05); cb(b, (-.86, 1.02, -.52), (-.72, 1.55, .52), '#2b2d30', .04); b.tube([(.42, 1.0, .3), (.12, 1.28, .3)], .02, DK, 6); [b.tube([(.1 + .0 * a, 1.28, .3), (.11, 1.3, .3)], [.19, .17], RUB, 12)for a in (0,)]
    for z in (-.66, .66): b.tube([(-1.0, .86, z), (-.95, 1.95, z)], .028, DK, 6); b.tube([(.5, .98, z), (.3, 1.95, z)], .028, DK, 6)
    cb(b, (-1.1, 1.93, -.74), (.42, 2.0, .74), c, .03); beacon(b, -.3, 2.0, 0); axle(b, (-.95, .92), .76, .34, .2); [arch(b, x, .72, .42, c, .05) for x in (-.95, .92)]; cb(b, (-1.62, .42, -.1), (-1.44, .6, .1), DK, .02)
    for i in range(4):
        x = -3.95 - i * 3.3; col = '#3f5f86' if i % 2 else '#4a6a90'; cb(b, (x - 1.3, .46, -.78), (x + 1.3, .58, .78), '#666c70', .02); axle(b, (x - .85, x + .85), .74, .25, .15); b.tube([(x + 1.28, .45, 0), (x + 2.05, .42, 0)], .035, DK, 6)
        [b.tube([(x + u, .58, z), (x + u, 1.72, z)], .022, GAL, 5, 'ap_met') for u in (-1.24, 0, 1.24) for z in (-.74, .74)]; [cb(b, (x - 1.25, .6 + k * .2, z - .012), (x + 1.25, .64 + k * .2, z + .012), GAL, .008, 'ap_met') for k in range(2) for z in (-.74, .74)]
        R = [(-.8, 1.66), (-.74, 1.78), (-.4, 1.9), (0, 1.94), (.4, 1.9), (.74, 1.78), (.8, 1.66)]
        for n in range(5):                                                   # (the canvas roof, sagging between its hoops)
            g = lambda u: x - 1.3 + 2.6 * u / 5; e = lambda u: -.035 if u % 1 else 0
            for p, q in zip(R, R[1:]):
                for u0, u1 in ((n, n + .5), (n + .5, n + 1)): V = [(g(u0), p[1] + e(u0), p[0]), (g(u1), p[1] + e(u1), p[0]), (g(u1), q[1] + e(u1), q[0]), (g(u0), q[1] + e(u0), q[0])]; b.face(V[::-1], col); b.face(V, col)
        for u in (-1.28, 1.28): b.face([(x + u, 1.66, -.8), (x + u, 1.78, -.74), (x + u, 1.9, -.4), (x + u, 1.94, 0), (x + u, 1.9, .4), (x + u, 1.78, .74), (x + u, 1.66, .8)], col); b.face([(x + u, 1.66, -.8), (x + u, 1.78, -.74), (x + u, 1.9, -.4), (x + u, 1.94, 0), (x + u, 1.9, .4), (x + u, 1.78, .74), (x + u, 1.66, .8)][::-1], col)
        if i < 3:                                                             # (cases and bags on it)
            X = x - 1.15
            for k, (l, h, cc) in enumerate(((.5, .62, '#20242b'), (.42, .5, '#8c2430'), (.55, .7, '#2c4a5e'), (.4, .44, '#7f8489'), (.34, .56, '#3a3026'))):
                z0 = (-.62, -.2, -.5, .0, -.35)[k]; cb(b, (X, .58, z0), (X + l * .8, .58 + h, z0 + .62), cc, .05); cb(b, (X + .04, .58 + h * .96, z0 + .25), (X + .2, .58 + h + .05, z0 + .38), RUB, .015); X += l * .8 + .05
    return b
def stairs():
    b = MB(); w = '#eceeec'; cab(b, 1.85, 3.5, 1.0, .5, 2.05, w, .3); cb(b, (-3.6, .5, -1), (1.9, .92, 1), w, .04); b.box((-3.55, .68, -1.006), (1.85, .78, 1.006), '#2f5f9e'); axle(b, (-2.5, 2.65), .98, .4, .26); [arch(b, x, .98, .5) for x in (-2.5, 2.65)]; n = 17; S = lambda k: (-3.25 + k * .29, .95 + k * .183)
    for k in range(n): x, y = S(k); cb(b, (x, y, -.74), (x + .33, y + .045, .74), '#9fa5a8', .012, 'ap_met'); b.box((x - .002, y + .01, -.74), (x + .02, y + .05, .74), '#e7c52e')
    for z in (-.79, .79):
        b.prism([(-3.35, .95), (-3.05, .9), (1.75, 3.9), (3.0, 3.9), (3.0, 4.08), (1.66, 4.08), (-3.35, 1.13)], z - .045, z + .045, w); Q = [(-3.2, 1.1, z), (1.65, 4.05, z), (2.95, 4.05, z)]; b.tube([(p[0], p[1] + 1, p[2]) for p in Q], .028, GAL, 6, 'ap_met'); b.tube([(p[0], p[1] + .55, p[2]) for p in Q], .018, GAL, 5, 'ap_met')
        for k in range(8): t = k / 6; p = (-3.2 + 4.85 * t, 1.1 + 2.95 * t) if k < 7 else (2.9, 4.05); b.tube([(p[0], p[1], z), (p[0], p[1] + 1, z)], .02, GAL, 5, 'ap_met', cap=False)
        V = [(-3.1, 1.25, z), (1.62, 4.12, z), (1.62, 4.95, z), (-3.1, 2.05, z)]; b.face(V, '#aebcc3', 'ap_gl'); b.face(V[::-1], '#aebcc3', 'ap_gl')        # (clear side panels)
        b.tube([(.9, .9, z * .82), (1.95, 3.85, z * .82)], [.085, .06], '#c9cdcf', 8, 'ap_met'); b.tube([(-.9, .9, z * .82), (-.1, 2.72, z * .82)], [.075, .05], '#c9cdcf', 8, 'ap_met'); [cb(b, (x - .1, .25, z * 1.22 - .07), (x + .1, .7, z * 1.22 + .07), '#e7c52e', .02) for x in (-1.2, .9)]
    cb(b, (1.6, 3.92, -.8), (3.0, 4.03, .8), '#9fa5a8', .02, 'ap_met'); cb(b, (3.0, 3.88, -.85), (3.12, 4.1, .85), RUB, .04); return b
def belt():
    b = MB(); c = '#e6e2d4'; cb(b, (-2.4, .36, -.92), (2.2, .86, .92), c, .05); axle(b, (-1.6, 1.5), .96, .36, .22); [arch(b, x, .9, .44, c) for x in (-1.6, 1.5)]; [lampq(b, 2.2, .66, z, .18, .14) for z in (-.68, .68)]; cb(b, (2.18, .32, -.94), (2.32, .5, .94), DK, .03)
    cb(b, (-.5, .86, .38), (0, 1.06, .86), '#2b2d30', .04); cb(b, (-.6, 1.02, .4), (-.48, 1.5, .84), '#2b2d30', .04); b.tube([(.5, .9, .6), (.26, 1.26, .6)], .02, DK, 6); b.tube([(.25, 1.26, .6), (.262, 1.28, .6)], [.18, .16], RUB, 12); b.tube([(-.75, .86, .86), (-.75, 2.1, .86), (.7, 2.1, .86), (.9, .9, .86)], .025, DK, 6); cb(b, (-.8, 2.08, .32), (.75, 2.13, .92), c, .02); [b.tube([(x, .86, .36), (x, 2.1, .36)], .02, DK, 5) for x in (-.75,)]
    O = np.array((-4.1, .72)); E = np.array((3.9, 2.9)); d = (E - O) / np.linalg.norm(E - O); n = np.array((-d[1], d[0])); L = np.linalg.norm(E - O); q = lambda s, t: tuple(O + d * s + n * t)
    for z in (-.52, .44): b.prism([q(0, 0), q(L, 0), q(L, .26), q(0, .26)], z, z + .08, '#d6b330'); 
    b.prism([q(.05, .17), q(L - .05, .17), q(L - .05, .21), q(.05, .21)], -.44, .44, '#1f2022'); [b.prism([q(s, .21), q(s + .03, .21), q(s + .03, .235), q(s, .235)], -.43, .43, '#3a3c3f') for s in np.arange(.3, L - .2, .55)]
    [b.tube([(*q(s, .12), -.44), (*q(s, .12), .44)], .1, '#8d9296', 10, 'ap_met') for s in (.06, L - .06)]; cb(b, (3.86, 2.78, -.56), (4.0, 3.02, .56), RUB, .05); P = [(*q(s, .26), -.5) for s in (.6, L - .9)]; b.tube([P[0], (P[0][0], P[0][1] + .55, -.5), (P[1][0], P[1][1] + .55, -.5), P[1]], .018, '#d6b330', 5)
    for z in (-.36, .36): b.tube([(.5, .84, z), (1.3, 2.18, z)], [.06, .045], '#c9cdcf', 8, 'ap_met'); b.tube([(-1.9, .84, z), (-1.7, 1.33, z)], .05, DK, 6)
    return b
def fuel():
    b = MB(); cab(b, 3.55, 5.35, 1.18, .72, 2.72, '#eef0ec', .28); cb(b, (-5.3, .74, -.5), (3.6, .98, .5), '#33363a', .02); axle(b, (-4.25, -3.05, 4.35), 1.2, .5, .32); [arch(b, x, 1.2, .6) for x in (-4.25, -3.05, 4.35)]; W = '#eceee9'; n = 20
    X = [(-5.25, 0), (-5.24, .7), (-5.18, .95), (-5.05, 1.02), (-2.3, 1.02), (-2.28, 1.04), (-2.22, 1.04), (-2.2, 1.02), (.5, 1.02), (.52, 1.04), (.58, 1.04), (.6, 1.02), (3.1, 1.02), (3.23, .95), (3.29, .7), (3.3, 0)]; rows = [[(x, 2.02 + math.sin(a) * r * .96, math.cos(a) * r * 1.13) for a in np.linspace(0, 2 * pi, n + 1)] for x, r in X]
    for p, q in zip(rows, rows[1:]):
        for k in range(n): t = math.sin((k + .5) / n * 2 * pi); C = hexc(W) * (1 if t > -.1 else 1 + .5 * (t + .1)); V = [p[k], q[k], q[k + 1], p[k + 1]]; V = [v for i, v in enumerate(V) if all(np.hypot(np.hypot(v[0] - u[0], v[1] - u[1]), v[2] - u[2]) > 1e-4 for u in V[:i])]; len(V) > 2 and b.face(V[::-1], C)
    cb(b, (-4.6, 2.98, -.42), (2.6, 3.03, .42), '#8f9599', .01, 'ap_met'); [b.tube([(x, 3.0, 0), (x, 3.12, 0), (x, 3.15, 0)], [.24, .24, .1], '#b9bec1', 12, 'ap_met') for x in (-3.6, -.8, 1.9)]; rail(b, [(-4.6, 3.03, .42), (2.6, 3.03, .42)], .5); rail(b, [(-4.6, 3.03, -.42), (2.6, 3.03, -.42)], .5)
    for s in (-1, 1): b.box((-5.0, 1.94, s * 1.146 - .012), (3.0, 2.1, s * 1.146 + .012), '#c43b28'); [b.tube([(-5.38, 1.0, s * .22), (-5.38, 3.1, s * .22)], .02, GAL, 5, 'ap_met')]; cb(b, (-2.1, .55, s * .72), (1.2, 1.12, s * 1.2), '#d9dcda', .03); [line(b, [(x, .6), (x, 1.07)], s * 1.2) for x in (-1.3, -.45, .4)]; [cb(b, (x, .8, s * 1.2 - .01), (x + .12, .84, s * 1.2 + .02), DK, .008) for x in (-1.5, -.65, .2, 1.0)]; lampq(b, -5.34, .92, s * .85, .34, .13, '#b31d16', 'ap_lit', -1)
    [b.tube([(-5.38, 1.05 + k * .29, -.22), (-5.38, 1.05 + k * .29, .22)], .014, GAL, 5, 'ap_met') for k in range(8)]; cb(b, (-5.36, .62, -1.15), (-5.22, .8, 1.15), '#c43b28', .02); b.tube([(1.75, .9, .8), (1.75, .9, 1.16)], .33, '#c43b28', 14); b.tube([(1.75, .9, .84), (1.75, .9, 1.12)], .3, RUB, 14); b.tube([(1.5, .8, 1.14), (1.4, .5, 1.17), (1.9, .46, 1.18), (2.3, .7, 1.16)], .035, RUB, 6)
    return b
def cater():
    b = MB(); cab(b, 2.55, 4.25, 1.14, .68, 2.45, '#eef0ec', .28); cb(b, (-4, .7, -.5), (2.6, .94, .5), '#33363a', .02); axle(b, (-3, 3.35), 1.14, .48, .3); [arch(b, x, 1.14, .58) for x in (-3, 3.35)]; cb(b, (-4, 1.02, -1.2), (2.3, 3.42, 1.2), '#f0f2f0', .05); z = 1.204
    for s in (-1, 1):
        b.box((-3.96, 2.55, s * z - .002), (2.26, 2.84, s * z + .002), '#2c74a8'); [b.box((x - .014, 1.06, s * z - .006), (x + .014, 3.38, s * z + .006), '#cdd1d1') for x in np.arange(-3.4, 2.1, .6)]; [b.tube([(x0, .98, s * .55), (x1, 1.02, s * .55)], .05, DK, 6) for x0, x1 in ((-3.3, 1.2),)]; b.bar((-3.2, .78, s * .62), (1.3, 1.0, s * .62), .1, '#7d8387'); cb(b, (-1.9, .28, s * .9), (-1.7, .95, s * 1.14), '#e7c52e', .02); cb(b, (1.4, .28, s * .9), (1.6, .95, s * 1.14), '#e7c52e', .02); lampq(b, -4.02, 1.14, s * .95, .26, .12, '#b31d16', 'ap_lit', -1)
    cb(b, (2.28, 1.1, -.95), (2.34, 3.2, .95), '#cdd1d1', .01); [b.box((2.338, 1.15 + k * .17, -.93), (2.344, 1.17 + k * .17, .93), '#9ca2a5') for k in range(12)]; cb(b, (2.3, 3.0, -1.1), (4.15, 3.08, 1.1), '#9fa5a8', .015, 'ap_met'); rail(b, [(2.35, 3.08, 1.05), (4.1, 3.08, 1.05)], 1); rail(b, [(2.35, 3.08, -1.05), (4.1, 3.08, -1.05)], 1); cb(b, (4.12, 2.95, -1.1), (4.24, 3.15, 1.1), RUB, .04)
    cb(b, (-4.06, 1.1, -1.05), (-4.0, 3.3, 1.05), '#cdd1d1', .01); [b.box((-4.064, 1.15 + k * .2, -1.03), (-4.058, 1.17 + k * .2, 1.03), '#9ca2a5') for k in range(11)]; return b
def push():                                                                  # (an aircraft tractor: a long low slab on big tyres)
    b = MB(); c = '#e3bf33'; cb(b, (-3.3, .42, -1.2), (3.3, 1.12, 1.2), c, .07); cb(b, (.9, 1.08, -1.05), (3.15, 1.26, 1.05), c, .06); [cb(b, (1.2 + k * .17, 1.25, -.7), (1.29 + k * .17, 1.275, .7), DK, .008) for k in range(10)]; axle(b, (-2.1, 2.1), 1.24, .56, .38)
    for s in (-1, 1):
        for x in (-2.1, 2.1): b.tube([(x, .6, s * 1.16), (x, .6, s * 1.215)], .68, DK, 16); wheel(b, x, s * 1.06, .56, .38, s)
        [b.prism([(-.95 + k * .32, .46), (-.79 + k * .32, .46), (-.6 + k * .32, .62), (-.76 + k * .32, .62)], s * 1.2 - .006, s * 1.2 + .006, '#1d1f21') for k in range(5)]; lampq(b, 3.3, .86, s * .9, .26, .16); lampq(b, -3.3, .86, s * .9, .26, .12, '#b31d16', 'ap_lit', -1); cb(b, (.95, .7, s * 1.2 - .01), (1.1, .74, s * 1.2 + .03), DK, .01)
    cb(b, (3.28, .4, -1.1), (3.42, .64, 1.1), DK, .03); cb(b, (-3.42, .4, -1.1), (-3.28, .64, 1.1), DK, .03); [cb(b, (e * 3.4 - .12, .5, -.14), (e * 3.4 + .12, .72, .14), '#5b6064', .03) for e in (-1, 1)]; cab(b, -3.0, -1.45, .78, 1.1, 2.3, c, .12, False); rail(b, [(-1.1, 1.12, 1.12), (.7, 1.12, 1.12)], .7, c); return b
def gpu():
    b = MB(); c = '#dcdfdd'; cb(b, (-1.45, .46, -.76), (1.45, 1.68, .76), c, .06); axle(b, (-.95, .95), .78, .29, .18)
    for s in (-1, 1): z = s * .76; line(b, [(-1.3, .6), (-1.3, 1.55), (-.05, 1.55), (-.05, .6), (-1.3, .6)], z); line(b, [(.05, .6), (.05, 1.55), (1.3, 1.55), (1.3, .6), (.05, .6)], z); [b.box((-1.18, .78 + k * .07, z - .008), (-.2, .81 + k * .07, z + .008), DK) for k in range(9)]; cb(b, (.14, 1.05, z - .012), (.3, 1.1, z + .02), DK, .008)
    b.face([(.5, 1.0, .768), (1.2, 1.0, .768), (1.2, 1.42, .768), (.5, 1.42, .768)], '#1d252b', 'ap_gl'); [b.tube([(.6 + k * .2, 1.3, .765), (.6 + k * .2, 1.3, .78)], .05, '#e8e8e4', 8) for k in range(3)]; b.tube([(-.9, 1.66, .2), (-.9, 1.95, .2), (-1.02, 2.02, .2)], .045, '#6b6f72', 8, 'ap_met'); b.tube([(1.4, .42, .3), (2.35, .38, 0), (1.4, .42, -.3)], .035, DK, 6); b.tube([(2.35, .38, 0), (2.5, .38, 0)], .06, DK, 8)
    for k in range(4): b.tube([(.1 + .28 * math.cos(a), 1.72 + k * .05, .28 * math.sin(a)) for a in np.linspace(0, 2 * pi, 15)], .035, RUB, 5, cap=False)
    beacon(b, 1.1, 1.68, -.5); return b
def abus():                                                                   # (an apron bus: 13.8 m, 3 m wide, low, glass all round, its doors on both sides)
    b = MB(); W = '#eef0ef'; B = '#2f6fa3'; cb(b, (-6.9, .24, -1.5), (6.9, 1.02, 1.5), B, .07); cb(b, (-6.88, 2.48, -1.49), (6.88, 2.92, 1.49), W, .09); b.box((-6.83, .98, -1.44), (6.83, 2.52, 1.44), GL, 'ap_gl'); D = (-3.1, .1, 3.3)
    for s in (-1, 1):
        z = s * 1.47; [cb(b, (x - .05, .98, z - .03), (x + .05, 2.52, z + .03), W if abs(x) > 6 else RUB, .012) for x in (-6.8, -5.3, -4.05, -2.15, -.85, 1.05, 2.35, 4.25, 5.6, 6.8)]; b.box((-6.84, 1.0, s * 1.504 - .004), (6.84, 1.05, s * 1.504 + .004), '#e9ebea')
        for d in D: cb(b, (d - .66, .3, s * 1.498 - .012), (d + .66, 2.5, s * 1.498 + .012), DK, .01); [b.box((d + u, .42, s * 1.514 - .003), (d + u + .55, 2.4, s * 1.514 + .003), '#1a242c', 'ap_gl') for u in (-.6, .05)]; b.box((d - .7, 2.52, s * 1.5 - .008), (d + .7, 2.56, s * 1.5 + .008), DK)
        for x in (-4.9, 4.95): b.tube([(x, .5, s * 1.42), (x, .5, s * 1.512)], .58, '#1f2224', 18); wheel(b, x, s * 1.4, .46, .28, s)
        lampq(b, 6.9, .68, s * 1.12, .34, .2); lampq(b, -6.9, .76, s * 1.2, .2, .34, '#b31d16', 'ap_lit', -1); b.tube([(6.7, 2.55, s * 1.48), (7.05, 2.5, s * 1.72), (7.05, 2.3, s * 1.72)], .018, RUB, 5); cb(b, (7.0, 1.85, s * 1.62), (7.07, 2.32, s * 1.84), RUB, .03)
    for e in (-1, 1): cb(b, (e * 6.86 - .03, .98, -1.42), (e * 6.86 + .03, 1.06, 1.42), W, .01); b.box((e * 6.87 - .012, 1.1, -1.34), (e * 6.87 + .012, 2.44, 1.34), GL, 'ap_gl'); cb(b, (e * 6.9 - .06, .22, -1.46), (e * 6.9 + .06, .46, 1.46), '#3b3f43', .03)
    b.box((6.895, 2.56, -.9), (6.9, 2.82, .9), '#15181a'); [b.box((6.9, 2.62, -.55 + k * .22), (6.904, 2.76, -.42 + k * .22), '#f2b53a', 'ap_lit') for k in range(6)]; cb(b, (-3.1, 2.9, -.85), (.9, 3.12, .85), '#dfe2e2', .06); [b.box((-2.9 + k * .22, 3.118, -.6), (-2.8 + k * .22, 3.126, .6), '#7f8589') for k in range(16)]; beacon(b, 5.8, 2.92, .9); return b
def shelter():                                                               # (a bus shelter: steel posts, a thin roof, glass in frames, a slatted bench, a lit panel, the stop's post)
    b = MB(); C = '#54595d'; GV = '#c6d4d8'
    for z in (-2, 0, 2): cb(b, (-.94, 0, z - .04), (-.86, 2.42, z + .04), C, .01, 'ap_met'); cb(b, (-1.0, 0, z - .1), (-.8, .03, z + .1), C, .008); b.prism([(-.9, 2.2), (-.84, 2.2), (.5, 2.4), (.5, 2.46), (-.9, 2.46)], z - .025, z + .025, C, 'ap_met')
    cb(b, (-1.08, 2.46, -2.35), (.7, 2.54, 2.35), '#d9dcdb', .03); cb(b, (.66, 2.4, -2.36), (.74, 2.56, 2.36), C, .02); b.box((-.5, 2.452, -1.7), (-.38, 2.46, 1.7), '#fff4dc', 'ap_lit')
    for z in (-1, 1):
        for y0, y1 in ((.28, 1.2), (1.24, 2.2)): V = [(-.9, y0, z + .92), (-.9, y0, z - .92), (-.9, y1, z - .92), (-.9, y1, z + .92)]; b.face(V, GV, 'ap_gl'); b.face(V[::-1], GV, 'ap_gl')
        [cb(b, (-.915, y - .02, z - .95), (-.885, y + .02, z + .95), C, .006, 'ap_met') for y in (.26, 1.22, 2.22)]
    for k in range(5): cb(b, (-.8 + k * .085, .44, -1.55), (-.735 + k * .085, .475, 1.15), '#9a7048', .01)
    for k in range(3): cb(b, (-.83, .58 + k * .11, -1.55), (-.8, .65 + k * .11, 1.15), '#9a7048', .008)
    [cb(b, (-.8, 0, z - .025), (-.42, .44, z + .025), C, .01, 'ap_met') for z in (-1.3, -.2, .9)]; cb(b, (-.9, .12, 2.02), (.36, 2.16, 2.16), C, .03); [b.box((-.8, .22, z0), (.26, 2.06, z1), '#f4f0e0', 'ap_lit') for z0, z1 in ((2.015, 2.02), (2.16, 2.166))]; [b.box((-.72, 1.9 - k * .17, 2.167), (.18 - (k % 3) * .2, 1.96 - k * .17, 2.17), '#4a7f8f' if k < 2 else '#8d979b') for k in range(9)]
    b.tube([(.5, 0, -2.75), (.5, 2.95, -2.75)], .032, C, 8, 'ap_met'); cb(b, (.47, 2.35, -3.02), (.53, 2.95, -2.48), '#e7c52e', .015); b.box((.53, 2.45, -2.95), (.534, 2.62, -2.55), '#1d1f21'); cb(b, (.47, 1.3, -2.9), (.53, 1.85, -2.6), '#f0f1ee', .01); cb(b, (.28, 0, -1.8), (.62, .85, -1.46), '#4f555a', .03); b.tube([(.45, .85, -1.63), (.45, .9, -1.63)], [.17, .13], RUB, 12); return b
ALL = dict(gse_carts=carts, gse_stairs=stairs, gse_belt=belt, gse_fuel=fuel, gse_cater=cater, gse_push=push, gse_gpu=gpu, gse_bus=abus, shelter=shelter)

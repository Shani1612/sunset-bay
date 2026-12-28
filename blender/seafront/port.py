"""The port's halls, at their real outlines and heights (OpenStreetMap, from the game's tiles) in the game's own metres; their looks from the
photographs: a low pitched roof of standing-seam metal, gables glazed in steel frames, glazed shop fronts with awnings, plaster over them."""
import glob, json, math, os
import numpy as np
from . import kit, models
from .kit import V, h01, unit, lin
C, sc, lerp = models.C, models.sc, models.lerp
IDS = 'w42561696 w1180806580 w1180806581 w316947754 w42561697 w42561698 w78047602'.split()
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../city/assets/tlv/')
def halls():
    o = {}
    for f in sorted(glob.glob(T + 't_*.txt')):
        for b in json.load(open(f))['buildings']:
            if b['id'] in IDS: o[b['id']] = ([(x / 10, z / 10) for x, z in b['o']], b['h'])
    return [o[i] for i in IDS if i in o]
def rect(P):             # (the least rectangle about the outline: centre, long axis, half sizes, how full)
    P = np.array(P); best = None; ar = abs(sum(P[k - 1][0] * P[k][1] - P[k][0] * P[k - 1][1] for k in range(len(P)))) / 2
    for k in range(len(P)):
        d = unit(P[k] - P[k - 1]); n = np.array([-d[1], d[0]]); a, b = P @ d, P @ n; A = np.ptp(a) * np.ptp(b)
        if best is None or A < best[0]: best = (A, d, n, a.min(), a.max(), b.min(), b.max())
    A, d, n, a0, a1, b0, b1 = best; c = d * (a0 + a1) / 2 + n * (b0 + b1) / 2; ha, hb = (a1 - a0) / 2, (b1 - b0) / 2
    return (c, d, n, ha, hb, ar / A) if ha >= hb else (c, n, d, hb, ha, ar / A)
PL, FR, RF, DG = C('#d5cfc2', 11), C('#2f3336', -1), C('#9ba1a3', -1), C('#565b5e', -1)
def port(K, G):
    Y = .15
    for i, (P, h) in enumerate(halls()):
        c, d, n, ha, hb, full = rect(P); gable = full > .92 and hb > 5; ring = P if not gable else [tuple(c + d * ha * s + n * hb * t) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if sum(ring[k - 1][0] * ring[k][1] - ring[k][0] * ring[k - 1][1] for k in range(len(ring))) < 0: ring = ring[::-1]
        eave = h - (1.6 if gable else .5); rise = min(3.2, hb * .24)
        for k in range(len(ring)):
            a, b = np.array(ring[k]), np.array(ring[(k + 1) % len(ring)]); L = np.linalg.norm(b - a); u = (b - a) / L; o = np.array([u[1], -u[0]]); end = gable and abs(u @ d) < .5
            p = lambda s, y, e=0: V(a[0] + u[0] * s + o[0] * e, Y + y, a[1] + u[1] * s + o[1] * e); quad = lambda s0, s1, y0, y1, e, kk, KK=K: KK.flat([p(s1, y0, e), p(s0, y0, e), p(s0, y1, e), p(s1, y1, e)], kk)
            bar = lambda s0, y0, s1, y1, w=.07, t=.07, e=.02, kk=FR: K.beam(p(s0, y0, e), p(s1, y1, e), w, t, kk, 0)
            top = lambda s: eave + (rise * (1 - abs(2 * s / L - 1)) if end else 0); quad(0, L, -.4, .35, .06, C('#8f8a80', 3)); K.beam(p(0, .35, .03), p(L, .35, .03), .08, .05, C('#a39d92', 3), .01)
            if end:                              # (the glazed gable: panes between steel posts, up to the roof's slope)
                m = max(4, round(L / 2.1)); 
                for j in range(m):
                    s0, s1 = j * L / m, (j + 1) * L / m; g = sc(C('#141b1e', -3), .7 + .9 * h01(i, j, k)); mid = [p(s1, .35), p(s0, .35), p(s0, top(s0)), p(s1, top(s1))]
                    if s0 < L / 2 - .01 < s1 - .02: mid.insert(3, p(L / 2, top(L / 2)))
                    K.flat(mid, g); lit = h01(i, j * 3, k)
                    if lit > .18: e = V(o[0], 0, o[1]) * .015; y1 = min(top(s0), top(s1)) - .12; G.flat([p(s1 - .06, .45) + e, p(s0 + .06, .45) + e, p(s0 + .06, y1) + e, p(s1 - .06, y1) + e], sc(C('#ffcf96', -4), .30 + .55 * lit))
                    bar(s0, .35, s0, top(s0), .09, .12)
                for y in (3.0, 5.2): bar(.05, y, L - .05, y) if y < eave else None
                bar(L, .35, L, top(L), .09, .12)
                for s0, s1 in ((0, L / 2), (L / 2, L)): K.beam(p(s0, top(s0) + .06, .12), p(s1, top(s1) + .06, .12), .30, .26, C('#e2ddd2', -1), .02)
                continue
            m = max(1, round(L / 4.6)); w = L / m; quad(0, L, 3.55, eave, 0, PL); K.beam(p(0, eave - .02, .10), p(L, eave - .02, .10), .22, .16, DG, .02)
            for j in range(m):                   # (a bay: a pier, a front of three panes with a door, a fanlight, an awning or a flat canopy)
                s0, s1 = j * w, (j + 1) * w; r = h01(i * 7 + k, j); K.obox((p(s0, 1.95, .02)), np.stack([V(u[0], 0, u[1]), V(0, 1, 0), V(o[0], 0, o[1])], 1), (.24, 1.6, .10), PL, .02); q0, q1 = s0 + .25, s1 - .25
                if r < .16: quad(q0, q1, .35, 3.55, -.05, PL); quad(q0 + .5, q1 - .5, .35, 2.7, -.02, DG); [bar(q0 + .5, y, q1 - .5, y, .02, .05, 0, DG) for y in np.arange(.5, 2.7, .16)]; continue
                quad(q0, q1, .35, 3.55, -.12, sc(C('#10171a', -3), .7 + 1.2 * h01(j, i, k)))
                if h01(j, k + 9) > .12: G.flat([p(q1, .45, -.10), p(q0, .45, -.10), p(q0, 3.45, -.10), p(q1, 3.45, -.10)], sc(C('#ffd6a4', -4), .30 + .7 * h01(j, i + 5)))
                for s in (q0, q0 + (q1 - q0) * .33, q0 + (q1 - q0) * .66, q1): bar(s, .35, s, 3.55, .06, .09, -.07)
                for y in (.40, 2.65, 3.50): bar(q0, y, q1, y, .06, .08, -.07)
                x = q0 + (q1 - q0) * .60; K.tube([p(x, 1.0, .0), p(x, 1.0, .05), p(x, 1.6, .05), p(x, 1.6, .0)], .014, models.ALU, 6, .02)
                if r < .55:
                    kk = C(('#3b4a45', '#6d3b32', '#d9d1bf', '#2f4257', '#8a7a5a')[int(h01(j, i, 3) * 5)], 12); K.sheet(lambda a_, v: p(lerp(q0 - .1, q1 + .1, a_), 3.35 - .75 * v - .04 * math.sin(math.pi * v), .05 + 1.7 * v), 6, 5, kk); K.sheet(lambda a_, v: p(lerp(q0 - .1, q1 + .1, a_), 2.60 - .22 * v, 1.75), 8, 1, sc(kk, .85))
                    for s in (q0 - .08, q1 + .08): K.tube([p(s, 2.2, .02), p(s, 2.60, 1.74)], .014, models.STL, 6)
                elif r < .8: K.obox(p((q0 + q1) / 2, 3.62, .75), np.stack([V(u[0], 0, u[1]), V(0, 1, 0), V(o[0], 0, o[1])], 1), ((q1 - q0) / 2 + .1, .05, .75), DG, .015); [K.tube([p(s, 4.4, .02), p(s, 3.66, 1.35)], .01, models.STL, 5) for s in (q0 + .1, q1 - .1)]
                if j % 2: K.tube([p(s0, eave - .15, .16), p(s0, .4, .16)], .05, C('#c9c5ba', -1), 9)
                quad(s0 + w * .2, s1 - w * .2, 4.15, eave - .55, .02, sc(C('#1a2226', -3), .8 + .6 * h01(j, 4))) if eave > 5.2 else None
        up = lambda s, t, y: V(c[0] + d[0] * s + n[0] * t, Y + y, c[1] + d[1] * s + n[1] * t)
        if gable:
            A = ha + .55; B_ = hb + .45; e0 = eave + .10 - .45 * rise / hb
            for sg in (-1, 1):
                N_ = max(2, round(2 * A / .55)); q = lambda s, v: up(s, sg * B_ * (1 - v), e0 + (rise + .45 * rise / hb) * v)
                for j in range(12): s0, s1 = lerp(-A, A, j / 12), lerp(-A, A, (j + 1) / 12); [K.flat([q(s0, v0), q(s1, v0), q(s1, v1), q(s0, v1)][::sg], sc(RF, .82 + .30 * h01(j, vi, i))) for vi, (v0, v1) in enumerate(((0, .5), (.5, 1)))]
                if not kit.LO:
                    for j in range(N_ + 1): s = lerp(-A, A, j / N_); K.beam(q(s, 0) + V(0, .02, 0), q(s, 1) + V(0, .02, 0), .03, .05, sc(RF, .9), 0)
                    for j in range(int(ha // 6)): s = -ha + 4 + j * 2 * (ha - 4) / max(1, int(ha // 6) - 1); K.flat([q(s - .6, .45) + V(0, .06, 0), q(s + .6, .45) + V(0, .06, 0), q(s + .6, .82) + V(0, .06, 0), q(s - .6, .82) + V(0, .06, 0)][::sg], C('#cfd9da', -3))
                K.tube([q(-A, 0), q(A, 0)], .09, DG, 8)
            K.beam(up(-A, 0, eave + .13 + rise), up(A, 0, eave + .13 + rise), .5, .07, sc(RF, .8), .01)
            for j in range(3): x = up(ha * (-.6 + .6 * j), 0, eave + rise); K.box(x[0] - .4, x[0] + .4, x[1], x[1] + 1.3, x[2] - .4, x[2] + .4, C('#8d8577', 3), .03); K.box(x[0] - .55, x[0] + .55, x[1] + 1.3, x[1] + 1.4, x[2] - .55, x[2] + .55, DG, .02)
        else:
            import shapely; from shapely.geometry import Polygon
            for t in shapely.constrained_delaunay_triangles(Polygon(ring)).geoms: K.flat([V(x, Y + eave + .05, z) for x, z in list(t.exterior.coords)[:3][::-1]], C('#b9b6ae', 3))
            for k in range(len(ring)): a, b = ring[k], ring[(k + 1) % len(ring)]; K.beam((a[0], Y + eave + .25, a[1]), (b[0], Y + eave + .25, b[1]), .22, .62, PL, .02)
            for j in range(4): x = up((h01(j, i) - .5) * ha, (h01(i, j) - .5) * hb * .8, eave); K.box(x[0] - .7, x[0] + .7, x[1], x[1] + 1.0, x[2] - .45, x[2] + .45, C('#c4c6c2', -1), .03)

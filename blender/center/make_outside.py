#!/usr/bin/env python3
"""Dizengoff Center from outside, as it is in 2024-2026: python3 blender/center/make_outside.py (needs shapely, pillow).

Writes city/assets/dzout.glb (the shell, the two towers, the bridges, the arcades, the shopfronts, the covered passages
behind the gates), city/assets/tex/ctrsigns.png (made-up names only) and city/assets/tlv/dzout.json.txt (walls to stop at,
ground to walk on, gates, street shops in the front, paths for people, holes in the old inside walls).
The outlines are OSM's; the heights and what stands where come from dated photos (CENTER_LOG.md). Game axes: x east,
y up, z south, metres. The inside of the mall (dizengoff.glb) stays as it is."""
import json, math, os, random, re, sys
from shapely import prepare as shapely_prep
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, MultiLineString, box
from shapely.ops import unary_union, linemerge, substring
from shapely import constrained_delaunay_triangles, set_precision
from shapely.geometry.polygon import orient
from meshkit import Kit, lin, unit
from signs import Signs

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..')); CITY = os.path.join(ROOT, 'city', 'assets')
src = open(os.path.join(HERE, '..', 'make_dizengoff.py')).read(); ns = {}; exec(src[src.index('A_RAW ='):src.index('HIDE =')], ns)
A, B, R1, R2 = (Polygon(ns[k]) for k in ('A_RAW', 'B_RAW', 'BR1', 'BR2'))
K = Kit(); SG = Signs(); SG.more(); SG.gates(); rnd = random.Random(7)
OUT = dict(note='made by blender/center/make_outside.py', solids=[], gy=[], gates=[], shops=[], walk=[], holes=[], lamps=[], gal=[], ramps=[], mask=[])
BASE, ROOFY, GY, GYF = 4.3, 13.2, 0.15, .14; YB2 = 4.72; FR = {}

# ---- colours
W1 = (1, 1, 1); STEEL = lin('#a9adb0'); DARK = lin('#17181a'); DARK2 = lin('#26282b'); WHITE = lin('#e9e6de'); SOFF = lin('#dcd8ce'); BROWN = lin('#7d5438'); GREY = lin('#8b8d8e')
MAROON = lin('#5d1420'); RED = lin('#b3231f'); WOOD = lin('#7a5334'); GREENS = [lin(c) for c in ('#3c5a24', '#4e6e2e', '#2f4a1e', '#5f7d3a', '#6d8443')]
def g(c, k): return tuple(min(1, x * k) for x in c)


# ---- plan helpers
def v2(a, b): d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1e-9; return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)
def along(p, d, t, n=None, o=0): return (p[0] + d[0] * t + (n[0] * o if n else 0), p[1] + d[1] * t + (n[1] * o if n else 0))
def P3(p, y): return (p[0], y, p[1])
def polys(q): return [q] if q.geom_type == 'Polygon' and not q.is_empty else [p for p in getattr(q, 'geoms', []) if p.geom_type == 'Polygon']
def lines(q): return [q] if q.geom_type == 'LineString' and not q.is_empty else [p for p in getattr(q, 'geoms', []) if p.geom_type == 'LineString']
def rect(p0, d, L, w0, w1, back=0): n = (d[1], -d[0]); return Polygon([along(p0, d, -back, n, w0), along(p0, d, L, n, w0), along(p0, d, L, n, w1), along(p0, d, -back, n, w1)])
def dens(P, step=1.6):
    Q = [P[0]]
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b); n = max(1, math.ceil(L / step)); Q += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    return Q
def solid(ring, h, y0=0.0): OUT['solids'].append([[[round(x, 2), round(z, 2)] for x, z in ring], round(h + K.dy, 2), round(y0 + K.dy, 2)])
def solid_line(P, t=0.3, h=4.3, y0=0.0):
    for a, b in zip(P, P[1:]):
        if math.dist(a, b) < 0.05: continue
        d = v2(a, b); n = (d[1], -d[0]); solid([along(a, d, -t / 2, n, t / 2), along(b, d, t / 2, n, t / 2), along(b, d, t / 2, n, -t / 2), along(a, d, -t / 2, n, -t / 2)], h, y0)
def flat(mat, poly, y, up, col=W1, uvk=1.0):
    for q in polys(poly):
        if q.area < 0.02: continue
        for t in constrained_delaunay_triangles(set_precision(q, 0.001)).geoms:
            c = list(t.exterior.coords)[:3]; K.face(mat, [P3(p, y(p) if callable(y) else y) for p in c], (0, 1 if up else -1, 0), uv=[(p[0] * uvk, -p[1] * uvk) for p in c], col=col)


class Run:
    """a wall seen from its right-hand side (walking along it, the building is to the left): points, lengths, normals"""
    def __init__(self, P):
        Q = [P[0]]
        for p in P[1:]:
            if math.dist(p, Q[-1]) > 0.01: Q.append(p)
        self.P = Q; self.S = [0.0]
        for a, b in zip(Q, Q[1:]): self.S.append(self.S[-1] + math.dist(a, b))
        self.L = self.S[-1]; self.E = [(lambda d: (-d[1], d[0]))(v2(a, b)) for a, b in zip(Q, Q[1:])]      # (z grows southward: the outside of a ring that shapely calls clockwise)
        self.N = []
        for i in range(len(Q)):
            e = [self.E[j] for j in (i - 1, i) if 0 <= j < len(self.E)]
            if len(e) == 2 and e[0][0] * e[1][0] + e[0][1] * e[1][1] < 0.8: pass
            x, z = sum(q[0] for q in e), sum(q[1] for q in e); l = math.hypot(x, z) or 1; k = max(0.5, (x * e[0][0] + z * e[0][1]) / l); self.N.append((x / l, z / l, 1 / k))

    def at(self, s):
        s = min(max(s, 0), self.L)
        for i in range(1, len(self.S)):
            if self.S[i] >= s - 1e-9:
                t = (s - self.S[i - 1]) / max(1e-9, self.S[i] - self.S[i - 1]); a, b = self.P[i - 1], self.P[i]; return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), self.E[i - 1]
        return self.P[-1], self.E[-1]

    def off(self, o): return [(p[0] + n[0] * n[2] * o, p[1] + n[1] * n[2] * o) for p, n in zip(self.P, self.N)]

    def cut(self, cuts, cells=()):
        """the same wall with points at the given lengths and none inside the cells"""
        S = {round(s, 4) for s in self.S} | {round(c, 4) for c in cuts if 0 < c < self.L}
        S = sorted(s for s in S if not any(a + 1e-3 < s < b - 1e-3 for a, b in cells)); return Run([self.at(s)[0] for s in S])

    def sub(self, a, b): return Run([self.at(a)[0]] + [p for p, s in zip(self.P, self.S) if a + 0.02 < s < b - 0.02] + [self.at(b)[0]])

    def strip(self, mat, o0, y0, o1, y1, col=W1, want=None, uvs=None, step=None):
        """the band between the wall set off by o0 at y0 and by o1 at y1 (y: number or function of the point)"""
        A0, A1 = self.off(o0), self.off(o1); f = lambda y, p: y(p) if callable(y) else y
        for i in range(len(A0) - 1):
            ya, yb, yc, yd = f(y0, self.P[i]), f(y0, self.P[i + 1]), f(y1, self.P[i + 1]), f(y1, self.P[i])
            if yc - yb < 0.005 and yd - ya < 0.005 and abs(o0 - o1) < 1e-6: continue
            e = self.E[i]; w = want or (e[0], 0, e[1]); n = None
            if want is None: n = [(self.N[j][0], 0, self.N[j][1]) if self.N[j][2] < 1.12 else (e[0], 0, e[1]) for j in (i, i + 1, i + 1, i)]
            q = [P3(A0[i], ya), P3(A0[i + 1], yb), P3(A1[i + 1], yc), P3(A1[i], yd)]; s0, s1 = self.S[i], self.S[i + 1]
            uv = [(s0, ya), (s1, yb), (s1, yc), (s0, yd)] if want is None else None
            K.face(mat, q, w, uv=uv, col=col(i) if callable(col) else col, nrm=n)


def stone(run, y0, y1, octs=(), col=W1):
    """the pale stone, y0..y1 (functions too); octs [(s, y)]: the eight-sided windows"""
    R = 0.95; cells = [(s - R - 0.15, s + R + 0.15) for s, _ in octs]; r = run.cut([c for ab in cells for c in ab], cells); f = lambda y, p: y(p) if callable(y) else y
    for i in range(len(r.P) - 1):
        a, b, m, e = r.P[i], r.P[i + 1], (r.S[i] + r.S[i + 1]) / 2, r.E[i]; w = (e[0], 0, e[1]); s0, s1 = r.S[i], r.S[i + 1]
        nn = [(r.N[j][0], 0, r.N[j][1]) if r.N[j][2] < 1.12 else w for j in (i, i + 1)]
        def q(ya, yb, yc, yd): K.face('ctr_stone', [P3(a, ya), P3(b, yb), P3(b, yc), P3(a, yd)], w, uv=[(s0, ya), (s1, yb), (s1, yc), (s0, yd)], col=col, nrm=[nn[0], nn[1], nn[1], nn[0]])
        o = [y for (s, y), (c0, c1) in zip(octs, cells) if c0 < m < c1]
        if not o: q(f(y0, a), f(y0, b), f(y1, b), f(y1, a)); continue
        yc = o[0]; H = R + 0.15; q(f(y0, a), f(y0, b), yc - H, yc - H); q(yc + H, yc + H, f(y1, b), f(y1, a))
        d = v2(a, b); L = s1 - s0; c = along(a, d, L / 2); pt = lambda u, v, o=0: (c[0] + d[0] * u + e[0] * o, yc + v, c[1] + d[1] * u + e[1] * o)
        k = math.tan(math.pi / 8) * R; O = [(R, -k), (R, k), (k, R), (-k, R), (-R, k), (-R, -k), (-k, -R), (k, -R)]; Sq = [(H, -k), (H, k), (k, H), (-k, H), (-H, k), (-H, -k), (-k, -H), (k, -H)]; C = {1: (H, H), 3: (-H, H), 5: (-H, -H), 7: (H, -H)}
        for j in range(8):
            m2 = (j + 1) % 8; pg = [O[j], Sq[j]] + ([C[j]] if j in C else []) + [Sq[m2], O[m2]]
            K.face('ctr_stone', [pt(*p) for p in pg], w, uv=[(s0 + L / 2 + p[0], yc + p[1]) for p in pg], col=col)
            K.face('ctr_paint', [pt(*O[j]), pt(*O[m2]), pt(*O[m2], -0.3), pt(*O[j], -0.3)], (-d[0] * (O[j][0] + O[m2][0]), -(O[j][1] + O[m2][1]), -d[1] * (O[j][0] + O[m2][0])), col=SOFF)
            a1, a2 = O[j], O[m2]; K.tube('ctr_paint', pt(a1[0] * .97, a1[1] * .97, -0.2), pt(a2[0] * .97, a2[1] * .97, -0.2), 0.05, WHITE, 4)
        K.face('ctr_win' if rnd.random() < .5 else 'ctr_winlit', [pt(*p, -0.26) for p in O], w, col=lin('#6f7c86'))
        for u in (-0.32, 0.32): K.box('ctr_paint', pt(u, 0, -0.2), d, (0.05, 2 * R * .97, 0.05), WHITE); K.box('ctr_paint', pt(0, u, -0.2), d, (2 * R * .97, 0.05, 0.05), WHITE)


def ribbon(run, y0, y1, frame=BROWN, pitch=1.25, rec=0.22, tone='#7b8791', lit=0.4, mid=None, sill=True, blind=0.35):
    """a band of windows set back in the wall: panes, posts, sill and head"""
    n = max(1, round(run.L / pitch)); r = run.cut([run.L * k / n for k in range(1, n)]); I = r.off(-rec)
    if sill: r.strip('ctr_stone', 0.05, y0, -rec, y0, want=(0, 1, 0)); r.strip('ctr_stone', 0, y1, -rec, y1, want=(0, -1, 0), col=g(W1, .7)); r.strip('ctr_paint', 0.05, y0 - .09, .05, y0, col=SOFF)
    for i in range(len(I) - 1):
        a, b, e = I[i], I[i + 1], r.E[i]; w = (e[0], 0, e[1]); t = g(lin(tone), rnd.uniform(.75, 1.2)); m = 'ctr_winlit' if rnd.random() < lit else 'ctr_win'; yb = y1
        nn = [(r.N[j][0], 0, r.N[j][1]) for j in (i, i + 1, i + 1, i)]
        if rnd.random() < blind: yb = y1 - (y1 - y0) * rnd.choice((.25, .4, .55, .8)); K.face(m, [P3(a, yb), P3(b, yb), P3(b, y1), P3(a, y1)], w, col=g(lin('#cfc8b8'), rnd.uniform(.7, 1)), nrm=nn)
        K.face(m, [P3(a, y0), P3(b, y0), P3(b, yb), P3(a, yb)], w, col=t, nrm=nn); d = v2(a, b)
        K.box('ctr_metal', P3((a[0] + e[0] * .05, a[1] + e[1] * .05), (y0 + y1) / 2), d, (.07, y1 - y0, .1), frame, skip='y+ y-')
        for y in [y0 + .04, y1 - .04] + ([y0 + (y1 - y0) * mid] if mid else []): K.box('ctr_metal', (( a[0] + b[0]) / 2 + e[0] * .04, y, (a[1] + b[1]) / 2 + e[1] * .04), d, (math.dist(a, b), .07, .08), frame, skip='x+ x- z-')


def coping(run, top, plants=False, roof=ROOFY):
    run.strip('ctr_paint', .06, lambda p: top(p) - .02, .06, lambda p: top(p) + .16, col=SOFF); run.strip('ctr_paint', .06, lambda p: top(p) + .16, -.38, lambda p: top(p) + .16, want=(0, 1, 0), col=g(SOFF, .92)); run.strip('ctr_paint', .06, lambda p: top(p) - .02, 0, lambda p: top(p) - .02, want=(0, -1, 0), col=g(SOFF, .5))
    # (inside the edge: the parapet, or where the wall climbs above the roof a slope down to it)
    A0 = run.off(-.38)
    for i in range(len(A0) - 1):
        a, b, e = A0[i], A0[i + 1], run.E[i]; ta, tb = top(run.P[i]) + .16, top(run.P[i + 1]) + .16; k = lambda t: max(0, (t - .16 - 14.5)) * 2.2
        K.face('ctr_stone', [P3(a, ta), P3(b, tb), P3((b[0] - e[0] * k(tb), b[1] - e[1] * k(tb)), roof), P3((a[0] - e[0] * k(ta), a[1] - e[1] * k(ta)), roof)], (-e[0], .2, -e[1]))
    if plants:
        s = 0
        while s < run.L:
            (x, z), e = run.at(s); y = top((x, z)) + .1; d = (e[1], -e[0]); hang = rnd.random() < .3
            for _ in range(5 if not hang else 8):
                u, o, h = rnd.uniform(-.25, .25), rnd.uniform(-.35, .16), rnd.uniform(0, .45) - (rnd.uniform(.1, .9) if hang else 0); o = .14 if h < -.05 else o; a = rnd.uniform(0, 6.28); sz = rnd.uniform(.1, .2); t = rnd.uniform(-.6, .9)
                c = (x + d[0] * u + e[0] * o, y + h, z + d[1] * u + e[1] * o); ux = (math.cos(a) * sz, t * sz * .5, math.sin(a) * sz); vx = (-math.sin(a) * sz * .55, sz * .7, math.cos(a) * sz * .55)
                K.face('ctr_leaf', [tuple(c[q] - ux[q] for q in range(3)), tuple(c[q] + vx[q] for q in range(3)), tuple(c[q] + ux[q] for q in range(3)), tuple(c[q] - vx[q] for q in range(3))], (e[0], 1, e[1]), col=g(rnd.choice(GREENS), rnd.uniform(.7, 1.25)))
            s += .26


# ================================================================ the plan
U0 = unary_union([A, B, R1, R2]).buffer(.06, join_style='mitre').buffer(-.06, join_style='mitre')
U = U0.buffer(3.6, quad_segs=5).buffer(-3.6, quad_segs=5).buffer(-1.4, quad_segs=5).buffer(1.4, quad_segs=5).simplify(.04)      # (the inner corners by the bridges are curves)
sA = [0]; [sA.append(sA[-1] + math.dist(a, b)) for a, b in zip(ns['A_RAW'], ns['A_RAW'][1:] + ns['A_RAW'][:1])]
sB = [0]; [sB.append(sB[-1] + math.dist(a, b)) for a, b in zip(ns['B_RAW'], ns['B_RAW'][1:] + ns['B_RAW'][:1])]
def label(p, only=None):
    q = Point(p); da, db = A.exterior.distance(q) if not A.contains(q) else 0, B.exterior.distance(q) if not B.contains(q) else 0
    if not only and da > 2.6 and db > 2.6: return 'BR1' if R1.distance(q) < R2.distance(q) else 'BR2'
    if (only or ('A' if da < db else 'B')) == 'A':
        s = A.exterior.project(q)
        for i, n in ((3, 'A_back'), (9.4, 'A_tch'), (13, 'A_nc'), (15.5, 'A_dn'), (22, 'A_dm'), (23.55, 'A_ds'), (26.2, 'A_c'), (27.75, 'A_kg'), (99, 'A_kg')):
            j = min(int(i), len(sA) - 1); v = sA[j] + (i - j) * (sA[min(j + 1, len(sA) - 1)] - sA[j])
            if s <= v: return n
    s = B.exterior.project(q)
    for i, n in ((5.2, 'B_tip'), (11, 'B_n'), (12.93, 'B_kg'), (18, 'B_c'), (22, 'B_pl'), (26.5, 'B_dm'), (30, 'B_dn'), (99, 'B_dn')):
        j = min(int(i), len(sB) - 1); v = sB[j] + (i - j) * (sB[min(j + 1, len(sB) - 1)] - sB[j])
        if s <= v: return n


def runs(ring, lab):
    """the ring cut where its label changes, as Runs with the building on their left in the game's plan"""
    P = list(ring.coords); P = dens(P, 1.5); L = [lab(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) for a, b in zip(P, P[1:])]; n = len(L); k0 = next((i for i in range(n) if L[i] != L[i - 1]), 0); out = []; i = 0
    while i < n:
        l = L[(k0 + i) % n]; Q = [P[(k0 + i) % n]]
        while i < n and L[(k0 + i) % n] == l: Q.append(P[(k0 + i + 1) % n if (k0 + i + 1) % n else 0]); i += 1
        out.append((l, Run(Q)))
    return out
def rings_of(poly): return [r for q in polys(poly) for r in ([orient(q, -1).exterior] + list(orient(q, -1).interiors))]


# the gates' passages and the holes they open in the old inside walls
na, nb = (50.3, 269.0), (69.3, 257.4); w = v2(na, nb); nn = (w[1], -w[0]); nn = nn if nn[1] < 0 else (-nn[0], -nn[1])       # (the inside's north wall, and northward from it)
NW = lambda t, v: (na[0] + w[0] * t + nn[0] * v, na[1] + w[1] * t + nn[1] * v)
G3 = Polygon([NW(10.6, .2), NW(40, .2), NW(40, 5.9), NW(10.6, 5.9)]).difference(Polygon([NW(21.9, -1), NW(42, -1), NW(42, .5), NW(21.9, .5)])); G1 = Polygon([NW(3.2, .2), NW(9.4, .2), NW(9.4, 75), NW(3.2, 75)])
d5 = v2((133.3, 317.0), (121.7, 328.8)); G5 = rect((133.3, 317.0), d5, 15.9, -2.9, 2.9, back=9).difference(Polygon([(113.7, 326.75), (146.4, 335.35), (146.4, 345), (113, 345)]))
d7 = v2((140.6, 338.9), (147.9, 347.6)); G7 = rect((140.6, 338.9), d7, 20, -2.5, 2.5, back=6).difference(Polygon([(109, 331.05), (147, 340.15), (147, 320), (109, 320)]))
dm = v2((99.2, 285.6), (104.3, 281.75)); GM = rect((99.2, 285.6), dm, 9, -3.6, 3.6, back=.1)
hole = lambda a, b, h=3.62: OUT['holes'].append([round((a[0] + b[0]) / 2, 2), round((a[1] + b[1]) / 2, 2), *[round(q, 4) for q in v2(a, b)], round(math.dist(a, b) / 2, 2), .9, h])
hole(NW(10.6, 0), NW(21.6, 0)); hole(NW(3.2, 0), NW(9.4, 0))
def onl(p, d, a, b):
    e = v2(a, b); den = d[0] * e[1] - d[1] * e[0]; t = ((a[0] - p[0]) * e[1] - (a[1] - p[1]) * e[0]) / den; return along(p, d, t)
n5 = (d5[1], -d5[0])
n7 = (d7[1], -d7[0])
Bf = substring(B.exterior, sB[21], sB[27]); con = Bf.parallel_offset(15.2, 'left' if B.contains(Point(Bf.parallel_offset(5, 'left').centroid)) else 'right')
CON = con.buffer(3.3, cap_style='flat'); g2 = (99.6, 235.8); d2 = v2(g2, (111.5, 226.5)); G2 = rect(g2, d2, 17.5, -3, 3, back=8)
g4 = (144.0, 291.0); d4 = v2(g4, (152.6, 282.4)); G4 = rect(g4, d4, 14.5, -3.2, 3.2, back=8);
exec(open(os.path.join(HERE, 'plan_b.py')).read())        # building B's floors, by the plan
# (the south wing: from the hall's end to gates 5 and 7, one passage with shops along it)
CORM = [(113.75, 326.65), (108.95, 331.15)]; COR = Polygon([CORM[0], (145.2, 334.98), (145.2, 339.76), CORM[1]]); SW = unary_union([G5, COR, G7]).buffer(.12, join_style=2).buffer(-.12, join_style=2)
GALA = [G3, G1, SW, GM]; GB_ = OPEN1
# the ground floor: set back under the wall above, more where one walks under it
dizA = substring(A.exterior, sA[13], sA[24]); arcN = substring(A.exterior, sA[13] + 2, sA[16] + 1.5).buffer(8.2, cap_style='flat')
arc5 = substring(A.exterior, sA[22] + 1.0, sA[23] + 6.0).buffer(4.2, cap_style='flat'); arcC = substring(A.exterior, sA[24] - 7, sA[27] - 5).buffer(1.7, cap_style='flat'); arcQ = substring(A.exterior, sA[10] + .5, sA[13] + 1).buffer(1.7, cap_style='flat')
plz = substring(B.exterior, sB[13] - 1.5, sB[21] + 2.2).buffer(8.0, cap_style='flat'); arc2 = unary_union([substring(B.exterior, sB[26] + .5, sB[29] - .5), substring(B.exterior, sB[21] + 1, sB[27])]).buffer(2.45, cap_style='flat')      # (all along Dizengoff St the shops stand 2 m in, under the floor above: a wide sidewalk)
GA = A.buffer(-.55).difference(unary_union([arcN, arc5, arcC, arcQ])).buffer(-1.2).buffer(2.2).buffer(-1.0).intersection(A.buffer(-.55)); GBp = B.buffer(-.55).difference(unary_union([plz, arc2])).buffer(-1.5).buffer(3.0).buffer(-1.5).intersection(B.buffer(-.55))
PLAIN = {'A_back', 'A_tch', 'B_n', 'B_tip'}


def top(p):
    q = Point(p); l = label(p)
    if l == 'BR1': return 15.3
    if l == 'BR2': return 14.0
    if l[0] == 'A': d = math.dist(p, (150.6, 337.5)); return 14.1 + 3.5 * math.exp(-(d / 23) ** 2)
    d = math.dist(p, (164.5, 306.5)); return 14.3 + 3.4 * max(0, min(1, (17 - d) / 6)) ** .5


# ================================================================ the walls above the street
def bridge(run, one):
    """a side of a bridge: beam, windows, a pale band with a sign, windows above (one: the north bridge). The windows show nothing of
    the inside; from within the bridge this whole face is not drawn (zone BF*), so that one looks out freely"""
    z = K.zone; K.zone = z.replace('BR', 'BF')
    if one:
        run.strip('ctr_paint', 0, BASE, 0, 5.8, col=SOFF); ribbon(run, 5.8, 7.9, lin('#dcd9d0'), 1.15, tone='#5f7180', lit=.55, mid=.3); stone(run, 7.9, 10.5); ribbon(run, 10.5, 14.4, lin('#c9ccd0'), 1.7, tone='#41525f', lit=.6, mid=.28, blind=.12); stone(run, 14.4, top)
        for k in range(int(run.L / .55)): (x, z_), e = run.at(.3 + k * .55); K.box('ctr_paint', (x - e[0] * .12, BASE - .16, z_ - e[1] * .12), (e[1], -e[0]), (.2, .34, .22), SOFF)
    else:
        run.strip('ctr_paint', 0, YB2, 0, 5.62, col=SOFF); run.strip('ctr_led', .12, 5.62, .12, 6.95); run.strip('ctr_metal', 0, 5.62, .12, 5.62, want=(0, -1, 0), col=DARK2); run.strip('ctr_metal', .12, 6.95, 0, 6.95, want=(0, 1, 0), col=DARK2)
        ribbon(run, 6.95, 8.7, DARK2, 1.5, tone='#39434c', lit=.6); run.strip('ctr_mesh', .1, 8.75, .1, 10.35); run.strip('ctr_paint', 0, 8.7, 0, 10.4, col=GREY); ribbon(run, 10.4, 13.1, lin('#d9dcdf'), 1.55, tone='#2a4663', lit=.55, mid=.3, blind=.1); stone(run, 13.1, top)
    coping(run, top, roof=top(run.P[0]) - .7)
    m = run.L / 2; (x, z), e = run.at(m); d = (e[1], -e[0])
    if one: SG.put(K, 'pharm', (x + e[0] * .1, 9.2, z + e[1] * .1), e, 7.0); [sign_h((x + d[0] * u + e[0] * .06, 4.95, z + d[1] * u + e[1] * .06), e, 'h42') for u in (-5, 5)]
    else: [sign_h((x + d[0] * u + e[0] * .05, YB2 - .36, z + d[1] * u + e[1] * .05), e, 'h42') for u in (-4.5, 4.5)]
    K.zone = z
def sign_h(c, e, n): SG.put(K, n, c, e, .62)


for l, r in [x for ring in rings_of(U) for x in runs(ring, label)]:
    K.zone = {'A_b': 'AW', 'A_t': 'AW', 'A_n': 'AN', 'A_d': 'AM', 'A_c': 'AS', 'A_k': 'AS', 'B_t': 'BN', 'B_n': 'BN', 'B_k': 'BE', 'B_c': 'BS', 'B_p': 'BS', 'B_d': 'BW', 'BR1': 'BR1', 'BR2': 'BR2'}[l[:3]] if l not in ('A_dn', 'A_ds') else {'A_dn': 'AN', 'A_ds': 'AS'}[l]
    if l in ('BR1', 'BR2'): bridge(r, l == 'BR1'); continue
    plant = l in ('B_dm', 'B_dn') or l == 'A_dn'
    if l in PLAIN:
        r2 = r
        for q in lines(LineString(r.P).difference(unary_union(GALA + [GB_]))):
            q = Run(list(q.coords)); q.strip('ctr_stone', 0, 0, 0, BASE); solid_line(q.off(-.15))
        if l in ('A_tch', 'B_tip'): stone(r, BASE, 5.4); ribbon(r, 5.4, 7.3); stone(r, 7.3, top)
        else: stone(r, BASE, top)
    elif l == 'A_nc': stone(r, 5.0, 8.2); r.strip('ctr_metal', .35, 4.0, .35, 5.0, col=DARK); r.strip('ctr_metal', .35, 5.0, 0, 5.0, want=(0, 1, 0), col=DARK); ribbon(r, 8.2, 11.6, lin('#c6c9cc'), 1.6, tone='#71808c', mid=.35); stone(r, 11.6, top)
    elif l == 'A_dn': stone(r, BASE, 5.4); ribbon(r, 5.4, 7.3); stone(r, 7.3, top, octs=[(s, 10.6) for s in (4, 7.2, 17, 20.2) if s < r.L - 5])
    elif l == 'A_dm': stone(r, BASE, 5.6); ribbon(r, 5.6, 7.3, DARK2, 1.35, tone='#46525c'); a = r.L; stone(r, 7.3, top, octs=[(s, 10.9) for s in (12, 15.2, 28, 31.2, 44, 47.2) if s < a - 8])
    elif l == 'A_ds': stone(r, BASE, 6.3); n = min(9, r.L * .5); ribbon(r.sub(0, n), 6.3, 7.5, DARK2, 1.1, tone='#39434c'); stone(r.sub(n, r.L), 6.3, 7.5); stone(r, 7.5, top)
    elif l == 'A_c':
        a, b = 1.2, r.L - 5.5; f = r.sub(a, b); stone(r.sub(0, a), BASE, 8.6); stone(r.sub(b, r.L), BASE, 8.6)
        f.strip('ctr_metal', .25, 4.0, .25, 5.0, col=DARK); f.strip('ctr_metal', .25, 5.0, 0, 5.0, want=(0, 1, 0), col=DARK); ribbon(f, 5.0, 8.3, DARK, 2.0, tone='#20262b', lit=.35, blind=0, sill=False, rec=.1); f.strip('ctr_metal', .1, 8.3, .1, 8.6, col=DARK2); f.strip('ctr_metal', .1, 8.6, 0, 8.6, want=(0, 1, 0), col=DARK2)
        stone(r, 8.6, 13.0); ribbon(f, 13.0, 13.75, DARK2, 1.0, tone='#39434c', lit=.2); stone(r.sub(0, a), 13.0, 13.75); stone(r.sub(b, r.L), 13.0, 13.75); stone(r, 13.75, top)
        # (the steel frame that carries the cinema's name)
        o1, o2 = f.off(1.55), f.off(.15); q = Run([f.at(s)[0] for s in [f.L * k / 14 for k in range(15)]]); a1, a0 = q.off(1.5), q.off(.1)
        for i in range(len(a1)):
            K.tube('ctr_metal', P3(a1[i], 9.0), P3(a0[i], 9.5), .035, GREY, 5); K.tube('ctr_metal', P3(a1[i], 9.0), P3(a0[i], 8.7), .035, GREY, 5)
            if i: K.tube('ctr_metal', P3(a1[i - 1], 9.0), P3(a1[i], 9.0), .06, GREY, 6); K.tube('ctr_metal', P3(a0[i - 1], 9.5), P3(a1[i], 9.0), .022, GREY, 4); K.tube('ctr_metal', P3(a0[i - 1], 8.72), P3(a0[i], 8.72), .04, GREY, 5)
        for n, u, wd in (('cin_en', .22, 6.2), ('cin_heart', .52, 2.5), ('cin_he', .81, 6.0)): (x, z), e = f.at(f.L * u); SG.put(K, n, (x + e[0] * 1.35, 10.35 if n != 'cin_heart' else 10.7, z + e[1] * 1.35), e, wd, bend=f, s=f.L * u, off=1.35)
        (x, z), e = f.at(f.L * .52); bd_ = f.sub(f.L * .52 - 4.9, f.L * .52 + 4.9); bd_.strip('ctr_paint', .3, 5.35, .3, 8.0, col=DARK); [bd_.strip('ctr_paint', *q, want=w, col=DARK) for q, w in (((.3, 8.0, 0, 8.0), (0, 1, 0)), ((.3, 5.35, 0, 5.35), (0, -1, 0)))]
        for q in (0, 1): (bx, bz), be = bd_.at(bd_.L * q); K.box('ctr_paint', (bx + be[0] * .15, 6.675, bz + be[1] * .15), be, (.3, 2.65, .04), DARK)
        SG.put(K, 'fash', (x, 6.7, z), e, 8.2, bend=f, s=f.L * .52, off=.34)
    elif l == 'A_kg': stone(r, BASE, 5.4); ribbon(r.sub(0, max(4, r.L * .55)), 5.4, 7.3); stone(r.sub(max(4, r.L * .55), r.L), 5.4, 7.3); stone(r, 7.3, top)
    elif l in ('B_c', 'B_pl'):
        r.strip('ctr_metal', .12, BASE, .12, 5.2, col=DARK2); r.strip('ctr_metal', .12, 5.2, 0, 5.2, want=(0, 1, 0), col=DARK2); r.strip('ctr_metal', .12, BASE, -.3, BASE, want=(0, -1, 0), col=DARK2)
        if l == 'B_c': ribbon(r, 5.2, 8.5, lin('#4a4f55'), 1.9, tone='#4a5057', lit=.7, blind=.2, sill=False, rec=.05); stone(r, 8.5, 15.0); ribbon(r, 15.0, 15.8, DARK2, 1.5, tone='#39434c', lit=.2); stone(r, 15.8, top); SG.put(K, 'pharmB', None, None, 11.5, bend=r, s=r.L * .42, off=.16, y=9.9)
        else: ribbon(r, 5.2, 7.3, DARK2, 1.5, tone='#39434c'); stone(r, 7.3, top)
    elif l == 'B_kg': stone(r, BASE, 5.4); ribbon(r, 5.4, 7.3); stone(r, 7.3, top, octs=[(s, 10.6) for k in range(int(r.L / 13)) for s in (6 + 13 * k, 9.2 + 13 * k) if s < r.L - 4])
    else: stone(r, BASE, 5.4); ribbon(r, 5.4, 7.3); stone(r, 7.3, top, octs=[(s, 10.6) for k in range(int(r.L / 13)) for s in (5 + 13 * k, 8.2 + 13 * k) if s < r.L - 4])
    coping(r, top, plant)
    # (floodlights on short arms along the edge, cameras)
    s = 5
    while s < r.L - 2 and l not in ('A_back', 'B_n'):
        (x, z), e = r.at(s); y = top((x, z)); K.tube('ctr_metal', (x, y + .1, z), (x + e[0] * .9, y + .75, z + e[1] * .9), .03, GREY, 5); K.box('ctr_metal', (x + e[0] * 1.0, y + .7, z + e[1] * 1.0), (e[1], -e[0]), (.42, .3, .16), DARK2); s += 9.5

# ---- soffits, roofs
K.zone = 'AN'; soff = U.difference(unary_union([GA, GBp]))
inA = A.buffer(1.5); inB = B.buffer(1.5); br = U.difference(unary_union([A, B]))
K.zone = 'AN'; darkS = arcN.intersection(soff).intersection(inA); flat('ctr_metal', darkS, BASE - .02, False, DARK2)
sA_ = soff.intersection(A).difference(arcN); sB_ = soff.intersection(B)
K.zone = 'AM'; flat('ctr_paint', sA_, BASE, False, SOFF); K.zone = 'BS'; flat('ctr_paint', sB_, BASE, False, SOFF)
for q in polys(br):
    one = q.distance(R1) < .1 and q.centroid.distance(R1) < q.centroid.distance(R2); K.zone = 'BR1' if one else 'BR2'; y = BASE if one else YB2
    flat('ctr_paint', q, y, False, lin('#4a443d')); flat('ctr_roof', q.buffer(-.3), top(q.centroid.coords[0]) - .7 if q.area > 100 else ROOFY, True)
    if not one: flat('ctr_paint', q.intersection(unary_union([A, B]).buffer(.4)), BASE, False, SOFF)
    if q.area < 100: continue
    c = q.centroid.coords[0]; d = v2((80, 250), (99, 235)) if one else v2((126, 309), (146, 294)); n = (d[1], -d[0])       # (the ribs of its underside)
    for k in range(-14, 15):
        for ln in lines(q.buffer(-.2).intersection(LineString([along(c, d, -30, n, k * .62), along(c, d, 30, n, k * .62)]))):
            a, b = ln.coords[0], ln.coords[-1]; K.box('ctr_paint', ((a[0] + b[0]) / 2, y - .09, (a[1] + b[1]) / 2), d, (math.dist(a, b), .2, .12), lin('#6b635a'), skip='y+ x+ x-')
if not math.isclose(BASE, YB2):      # (the step from the south bridge's underside down to the soffits by it)
    for q in polys(br):
        if q.centroid.distance(R2) < 5 and q.area > 100:
            for bd in (A, B):
                for ln in lines(q.boundary.intersection(bd.buffer(.05))): r = Run(list(ln.coords)); r.strip('ctr_paint', 0, BASE, 0, YB2, col=SOFF); Run(list(ln.coords)[::-1]).strip('ctr_paint', 0, BASE, 0, YB2, col=SOFF)
core = Polygon([(48, 268), (71, 254), (80, 258), (110, 296), (127, 317), (110, 341), (100, 340), (60, 300)])
RA, RB = U.intersection(A.buffer(4)).difference(br).buffer(-.36), U.intersection(B).buffer(-.36); K.zone = 'AN'
flat('ctr_roof', RA.difference(core), ROOFY, True); K.zone = 'CORE'; flat('ctr_roof', RA.intersection(core), ROOFY, True); K.zone = 'BN'; flat('ctr_roof', RB, ROOFY, True)

exec(open(os.path.join(HERE, 'street.py')).read())       # the ground floor: gates, shopfronts, passages, ramps, pillars
exec(open(os.path.join(HERE, 'inside_b.py')).read())     # building B's three floors
exec(open(os.path.join(HERE, 'inside_a.py')).read())     # building A's hall
exec(open(os.path.join(HERE, 'links.py')).read())        # the two bridges from inside, on two floors
exec(open(os.path.join(HERE, 'towers.py')).read())       # the two towers, what stands on the roofs
exec(open(os.path.join(HERE, 'details.py')).read())      # pipes, units, cameras, tables, shelters, the bicycle lane
if os.environ.get('CTR_AUDIT'): exec(open(os.path.join(HERE, 'audit.py')).read()); raise SystemExit      # (only looks for what is wrong)
OUTD = os.environ.get('CTR_OUT', CITY); [os.makedirs(os.path.join(OUTD, d), exist_ok=True) for d in ('tex', 'tlv')]          # (CTR_OUT: written elsewhere, to try)
SG.save(os.path.join(OUTD, 'tex', 'ctrsigns.png'))
exec(open(os.path.join(HERE, 'make_light.py')).read())   # the light inside, floor by floor
K.save(os.path.join(OUTD, 'dzout.glb'), {}); json.dump(OUT, open(os.path.join(OUTD, 'tlv', 'dzout.json.txt'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('closed windows', nfr[0], 'shops', nsh[0], 'triangles', K.tris(), 'meshes', len(K.g), {k: len(OUT[k]) for k in OUT if isinstance(OUT[k], list)}, os.path.getsize(os.path.join(OUTD, 'dzout.glb')) // 1024, 'KB')

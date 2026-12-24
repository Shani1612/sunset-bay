#!/usr/bin/env python3
"""The Azrieli Center and what is round it: tools/test/bvenv/bin/python -B blender/make_azrieli.py [--check]
Shapes from city/assets/tlv/az.json.txt (OpenStreetMap, by tools/tlv/azrieli.py) and photographs of 2024-2025 (AZRIELI_LOG.md).
Game metres (x east, y up, z south). Out: city/assets/azrieli.glb. Objects: AZF_* are drawn from everywhere, AZN_<i>_* near only
(cells of 300 m along the Ayalon). Materials only by name: the game makes them (azMat in city/index.html).
uv: metres, but on the towers' facades u counts the windows across and v is metres down from the top; color: a tint, on the facades
(rows of tall windows / 8, a seed, 0)."""
import bpy, json, math, os, subprocess, sys, random
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.ops import unary_union
import shapely
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); A = json.load(open(ROOT + '/city/assets/tlv/az.json.txt'))
YT = A['yt']; YU = A['yu']; W = (1, 1, 1); R = random.Random(7)
B = {}                                                            # (object, material) -> [pos, uv, color, normal]
class At:                                                         # the object being filled
    o = 'AZF_towers'
cell = lambda z: int((z + 1050) // 300)
def near(x, z): At.o = 'AZN_%d' % cell(z)
def poly(m, P, U, C=W, N=None):                                   # a flat face as given (counterclockwise from outside), fanned
    b = B.setdefault((At.o, m), [[], [], [], []])
    for i in range(1, len(P) - 1):
        for k in (0, i, i + 1): b[0].append(P[k]); b[1].append(U[k]); b[2].append(C[k] if isinstance(C, list) else C); b[3].append(N[k] if N else None)
def area(r): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, list(r[1:]) + [r[0]])) / 2
def pos(r): r = [tuple(p[:2]) for p in r]; return r if area(r) > 0 else r[::-1]
def quadw(m, a, b, y0, y1, u0, u1, v0, v1, C=W, N=None):          # a wall from a to b of a ring (area > 0), facing out
    f = lambda i: i if isinstance(i, tuple) else (i, i)
    (ya0, yb0), (ya1, yb1) = f(y0), f(y1)
    poly(m, [(b[0], yb0, b[1]), (a[0], ya0, a[1]), (a[0], ya1, a[1]), (b[0], yb1, b[1])], [(u1, v0), (u0, v0), (u0, v1), (u1, v1)], [C, C, C, C] if not isinstance(C, list) else [C[0], C[0], C[1], C[1]], [N[1], N[0], N[0], N[1]] if N else None)
def wall(m, ring, y0, y1, C=W, closed=True, inside=False, k=1.):
    r = pos(ring) if closed else [tuple(p[:2]) for p in ring]; r = r[::-1] if inside else r; s = 0
    for a, b in zip(r, r[1:] + [r[0]] if closed else r[1:]):
        l = math.dist(a, b)
        if l > .001: quadw(m, a, b, y0, y1, s * k, (s + l) * k, y0 * k, y1 * k, C); s += l
def cap(m, g, y, up=True, C=W, k=1.):
    if isinstance(g, (list, tuple)): g = Polygon(g).buffer(0)
    for q in ([g] if g.geom_type == 'Polygon' else list(g.geoms)):
        if q.geom_type != 'Polygon' or q.area < .01: continue
        for t in shapely.constrained_delaunay_triangles(q).geoms:
            r = pos(t.exterior.coords[:-1]); r = r[::-1] if up else r
            poly(m, [(x, y, z) for x, z in r], [(x * k, z * k) for x, z in r], C)
def slab(m, g, y0, y1, C=W, bottom=True, top=True, mt=None):
    if isinstance(g, (list, tuple)): g = Polygon(g).buffer(0)
    for q in ([g] if g.geom_type == 'Polygon' else list(g.geoms)):
        if q.geom_type != 'Polygon': continue
        wall(m, q.exterior.coords[:-1], y0, y1, C)
        for h in q.interiors: wall(m, h.coords[:-1], y0, y1, C, inside=True)
    if top: cap(mt or m, g, y1, True, C)
    if bottom: cap(m, g, y0, False, C)
def rect(cx, cz, w, d, a=0.):                                     # w along the direction a (from +x toward +z), d across
    c, s = math.cos(a), math.sin(a); return [(cx + c * x - s * z, cz + s * x + c * z) for x, z in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]
def bx(m, cx, cz, w, d, y0, y1, a=0., C=W, bottom=False): slab(m, rect(cx, cz, w, d, a), y0, y1, C, bottom)
def beam(m, p, q, t, C=W, t2=None):                               # a square bar between two points
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d)
    if L < 1e-6: return
    d /= L; u = np.cross(d, (0, 1, 0)); u = u / np.linalg.norm(u) if np.linalg.norm(u) > 1e-3 else np.array((1., 0, 0)); v = np.cross(u, d); t2 = t2 or t
    c = [u * a * t / 2 + v * b * t2 / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]; poly(m, [tuple(p + a), tuple(p + b), tuple(q + b), tuple(q + a)][::-1], [(0, 0), (t, 0), (t, L), (0, L)][::-1], C)
    poly(m, [tuple(p + c[i]) for i in (0, 1, 2, 3)], [(0, 0)] * 4, C); poly(m, [tuple(q + c[i]) for i in (3, 2, 1, 0)], [(0, 0)] * 4, C)
def lattice(m, p, q, w, t, C=W, step=None):                       # a square lattice mast or boom
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); d /= L; u = np.cross(d, (0, 1, 0)); u = u / np.linalg.norm(u) if np.linalg.norm(u) > .1 else np.array((1., 0, 0)); v = np.cross(u, d)
    c = [(u * a + v * b) * w / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; n = max(1, round(L / (step or w * 1.4)))
    for k in c: beam(m, p + k, q + k, t, C)
    for i in range(n):
        a, b = p + d * L * i / n, p + d * L * (i + 1) / n
        for j in range(4): beam(m, a + c[j if i % 2 else (j + 1) % 4], b + c[(j + 1) % 4 if i % 2 else j], t * .6, C)
circ = lambda x, z, r, n, a0=0.: [(x + r * math.cos(a0 + 2 * math.pi * i / n), z + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]
def scale(r, d): g = Polygon(r).buffer(d, join_style=2); return list(g.exterior.coords[:-1])
WHITE, STEEL, DARK, RED, YEL = (.86, .86, .84), (.42, .43, .45), (.05, .055, .06), (.62, .07, .04), (.80, .50, .04); lines = []; solids = []; walks = []
# ======== the three towers
def facade(m, ring, y0, H, seed, tall=3, w=1.73, one=False):      # (windows of w across: a whole number on each side; one: round, counted once)
    r = pos(ring); c = (tall / 8, seed, 0); u = 0; cx = sum(p[0] for p in r) / len(r); cz = sum(p[1] for p in r) / len(r)
    for a, b in zip(r, r[1:] + [r[0]]):
        l = math.dist(a, b)
        if l < .05: continue
        n = 1 if one else max(1, round(l / w)); N = None
        if one: N = [tuple(np.array((p[0] - cx, 0, p[1] - cz)) / math.dist(p, (cx, cz))) for p in (a, b)]
        quadw(m, a, b, y0, H, u, u + n, H - y0, 0, c, N); u += n
def tower(ring, H, seed, tall, one=False, lift=8.):
    facade('az_grid', ring, lift, H, seed, tall, one=one); g = Polygon(ring); inn = g.buffer(-.7, join_style=2)
    slab('az_panel', g.difference(inn), H - .02, H + .35, WHITE, False); wall('az_panel', inn.exterior.coords[:-1], H - 4.2, H + .3, WHITE, inside=True); cap('az_roof', inn, H - 4.2)
    lob = g.buffer(-2.2, join_style=2); wall('az_glass', lob.exterior.coords[:-1], 0, lift); cap('az_panel', g, lift, False, WHITE); solids.append([[list(p) for p in lob.exterior.coords[:-1]], H, 0])
    ln = g.exterior; n = round(ln.length / 5.2)
    for i in range(n): p = g.buffer(-.55).exterior.interpolate(i / n, normalized=True); q = circ(p.x, p.y, .45, 8); wall('az_panel', q, 0, lift, WHITE)
    c = g.centroid; k = 1 if one else .9; core = rect(c.x, c.y, 17 * k, 12 * k, .5 if not one else 0)
    slab('az_panel', core, H - 4.2, H + 1.6, (.62, .63, .64), False, mt='az_roof')
    for i in range(7): a = i * 2.4 + seed * 5; d = 9.5 + 2.4 * (i % 3); bx('az_paint', c.x + math.cos(a) * d * .8, c.y + math.sin(a) * d * .8, 2.6 + i % 2, 2, H - 4.2, H - 1.9, a, (.55, .56, .57))
    for i, h in enumerate((9, 6.5, 12)):                          # (thin aerials, a building maintenance arm)
        a = i * 2.1 + seed; x, z = c.x + math.cos(a) * 6, c.y + math.sin(a) * 5; beam('az_paint', (x, H + 1, z), (x, H + 1 + h, z), .16, WHITE)
        for j in range(3): beam('az_paint', (x - .7, H + h - j, z), (x + .7, H + h - j, z), .06, WHITE)
    beam('az_paint', (c.x - 5, H + 2.6, c.y + 5), (c.x + 6, H + 3.4, c.y + 9), .5, (.7, .7, .68)); bx('az_paint', c.x - 4, c.y + 5, 2.4, 2, H - 4, H + 2.9, 0, (.7, .7, .68))
F = {k: v[0] for k, v in A['feet'].items()}
ctr = Polygon(F['עזריאלי עגול']).centroid; TR = circ(ctr.x, ctr.y, 21.6, 78); tower(TR, 187, .13, 3, True)
tr = [(1628.6, 429), (1631, 431.4), (1677.6, 462.4), (1680.4, 461), (1680.4, 405.2), (1677.6, 403.6), (1628.8, 426.4)]; tower(tr, 169, .47, 4)
sq = [tuple(p) for p in F['עזריאלי מרובע']]; q4 = Polygon(sq).minimum_rotated_rectangle.exterior.coords[:-1]; tower(q4, 154, .81, 3)
# ======== the towers round it: their own outlines and heights (OSM), one of three kinds of front
At.o = 'AZF_round'
KIND = ['az_glassB', 'az_band', 'az_glassD', 'az_band', 'az_glassB']
def block(m, ring, y0, y1, seed, w=1.5):
    ring = list(Polygon(ring).buffer(0).simplify(.3).exterior.coords[:-1]); facade(m, ring, y0, y1, seed, 0, w); cap('az_roof', ring, y1 - .02); g = Polygon(ring); return g
for i, t in enumerate(A['tw']):
    o = t['o']; c = Polygon(o).centroid; big = Polygon(o).area; k = KIND[i % 5]
    if t['h'] > 250 or big > 1500: k = 'az_glassB' if i % 2 else 'az_glassD'
    if (t['h'] in (165, 153)): k = 'az_glassD'
    g = block(k, o, t['y'], t['h'], (i * .137) % 1, 1.5 if k != 'az_band' else 3.2); solids.append([[list(p) for p in o], t['h'], t['y']])
    inn = g.buffer(-3, join_style=2)
    if inn.area > 40 and t['y'] < 100: slab('az_panel', max(inn.geoms, key=lambda q: q.area) if inn.geom_type[0] == 'M' else inn, t['h'], t['h'] + 4.5, (.5, .51, .53), False)
# Azrieli Sarona: a base, a glass body whose sides lean and set back, in dark glass
At.o = 'AZF_sarona'; S = sorted(A['sar'], key=lambda t: t['y']); ps = {t['y']: t['o'] for t in S}
block('az_glassD', ps[0], 0, 22.2, .2, 1.6); solids.append([ps[0], 22.2, 0])
def skin(m, r0, r1, y0, y1, top, seed, n=96):                     # (between two outlines: lofted by angle)
    a, b = [Polygon(r).exterior for r in (pos(r0), pos(r1))]; c0, c1 = Polygon(r0).centroid, Polygon(r1).centroid
    def ray(ring, c, t): q = LineString([(c.x, c.y), (c.x + 200 * math.cos(t), c.y + 200 * math.sin(t))]).intersection(ring); return max(([q] if q.geom_type == 'Point' else list(q.geoms)), key=lambda p: Point(p.coords[0]).distance(c)).coords[0]
    P0 = [ray(a, c0, 2 * math.pi * i / n) for i in range(n)]; P1 = [ray(b, c1, 2 * math.pi * i / n) for i in range(n)]; u = 0; C = (0, seed, 0)
    for i in range(n):
        j = (i + 1) % n; l = math.dist(P0[i], P0[j]) / 1.6
        poly(m, [(P0[j][0], y0, P0[j][1]), (P0[i][0], y0, P0[i][1]), (P1[i][0], y1, P1[i][1]), (P1[j][0], y1, P1[j][1])], [(u + l, top - y0), (u, top - y0), (u, top - y1), (u + l, top - y1)], C); u += l
r1, r2, r3 = ps[22.2], ps[138.8], ps[231.3]; big = scale(r2, 1.4)
skin('az_glassD', r1, r1, 22.2, 46.3, 231, .3); skin('az_glassD', big, r2, 46.3, 138.8, 231, .3); cap('az_roof', r1, 46.3); cap('az_panel', big, 46.32, False)
mid = [((p[0] + q.x) / 2, (p[1] + q.y) / 2) for p in Polygon(r2).exterior.coords[:-1] for q in [Polygon(r3).exterior.interpolate(Polygon(r3).exterior.project(Point(p)))]]
skin('az_glassD', r2, r2, 138.8, 185, 231, .3); cap('az_roof', r2, 185); skin('az_glassD', Polygon(mid).convex_hull.exterior.coords[:-1], r3, 185, 231.3, 231.3, .3); cap('az_roof', r3, 231.3)
slab('az_panel', scale(r3, -3), 231.3, 235.8, (.35, .36, .38), False); solids.append([r2, 231, 22])
# ======== the tower in construction: the core at floor 88, the floors at 70, the fins to 45 (floors and fins: estimated)
At.o = 'AZF_spiral'; sc = Polygon(F['מגדל הספירלה']).centroid; X, Z = sc.x, sc.y; FL = 3.85; NF = 70; NC = 88
def fr(i): return 32.2 - 5.2 * min(1, i / 9) + (1.2 if i < 9 and i % 3 == 0 else 0)
def ring(i, d=0, n=48): r = fr(i) + d; return [(X + (r + (1.1 * math.sin(2 * a + i * .11))) * math.cos(a), Z + (r + (1.1 * math.sin(2 * a + i * .11))) * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))]
for i in range(1, NF + 1):
    y = i * FL; r = ring(i); wall('az_concRaw', r, y - .45, y, (1, .99, .95)); cap('az_concRaw', r, y - .45, False, (.52, .51, .5))
    if i == NF or i < 10: cap('az_concRaw', r, y, True, (.7, .69, .67))
    if i < NF:
        for k in range(18):
            a = 2 * math.pi * (k + .5) / 18; rr = min(fr(i), fr(i + 1)) - 1.6; q = circ(X + rr * math.cos(a), Z + rr * math.sin(a), .42, 5); wall('az_concRaw', q, y, y + FL - .32, (.62, .61, .6))
        if i % 2 == 0 and i > 45:                                  # (the edge rails of the open floors)
            for a, b in zip(r[::2], r[2::2] + r[:1]): beam('az_paint', (a[0], y + 1.05, a[1]), (b[0], y + 1.05, b[1]), .07, YEL)
for k in range(18): a = 2 * math.pi * (k + .5) / 18; q = circ(X + 30 * math.cos(a), Z + 30 * math.sin(a), .6, 8); wall('az_concRaw', q, 0, FL, (.62, .61, .6))
core = rect(X, Z, 27, 24, .25)
wall('az_core', core, 0, NC * FL, (1, .99, .96)); solids.append([[list(p) for p in core], 330, 0]); cap('az_concRaw', core, NC * FL)
for i, d in ((62, 1.8), (75, .9)): slab('az_concRaw', scale(core, d), i * FL - 9, i * FL, (.72, .71, .69), False)      # (thicker lower down)
wall('az_net', scale(core, 2.2), NC * FL - 5.5, NC * FL + 6.2); wall('az_net', scale(core, 1.9), NC * FL - 5.5, NC * FL + 6.2, inside=True); slab('az_paint', Polygon(scale(core, 2.4)).difference(Polygon(core)), NC * FL - 5.8, NC * FL - 5.4, DARK)
for d, y in ((1.3, 0), (1.3, 3)): slab('az_paint', Polygon(scale(core, 2.1)).difference(Polygon(scale(core, .2))), NC * FL + y, NC * FL + y + .2, STEEL)
r = ring(NF, 1.0); wall('az_scr', r, (NF - 2) * FL - .5, NF * FL + 3.6); wall('az_scr', ring(NF, .8), (NF - 2) * FL - .5, NF * FL + 3.6, inside=True)
def loft(m, i0, i1, d, C, a0=0, a1=48):                            # (the finished skin: floors i0 to i1, between two of the 48 parts round)
    for i in range(i0, i1):
        p, q = ring(i, d), ring(i + 1, d)
        for k in range(a0, a1):
            j = (k + 1) % 48; k %= 48; s = 2 * math.pi * fr(i) / 48 / 1.5; T = NC * FL
            poly(m, [(p[j][0], i * FL, p[j][1]), (p[k][0], i * FL, p[k][1]), (q[k][0], (i + 1) * FL, q[k][1]), (q[j][0], (i + 1) * FL, q[j][1])], [((k + 1) * 2, T - i * FL), (k * 2, T - i * FL), (k * 2, T - (i + 1) * FL), ((k + 1) * 2, T - (i + 1) * FL)], (0, .6, 0))
loft('az_glassB', 10, 38, .1, W); loft('az_glassB', 38, 45, .1, W, 20, 44)
for k in range(0, 48):                                             # (the white fins that turn round the tower)
    for i in range(10, 38, 2):
        p, q = ring(i, .55), ring(i + 2, .55); t0, t1 = k + (i - 10) * .22, k + (i - 8) * .22; f = lambda R_, t: tuple(np.array(R_[int(t) % 48]) * (1 - t % 1) + np.array(R_[(int(t) + 1) % 48]) * (t % 1)); a, b = f(p, t0), f(q, t1)
        beam('az_paint', (a[0], i * FL, a[1]), (b[0], (i + 2) * FL, b[1]), .28, (.9, .9, .88), .5)
hx, hz = X - fr(20) - 2.2, Z + 3                                    # (the hoist outside: its mast, two red cars, ties)
lattice('az_paint', (hx, 0, hz), (hx, NF * FL + 6, hz), 1.1, .12, RED, 3)
for y in (62, 171): bx('az_paint', hx - 1.4, hz, 1.6, 3.4, y, y + 2.9, 0, RED, True)
for i in range(3, NF, 6): beam('az_paint', (hx, i * FL, hz), (hx + 3, i * FL, hz), .12, STEEL)
def crane(x, z, y0, h, yaw, jib, lift, C=RED):                     # a luffing crane: its mast, slewing deck and cab, the jib up at an angle, the counterweight, ropes
    lattice('az_paint', (x, y0, z), (x, y0 + h, z), 2, .2, C, 2.6); c, s = math.cos(yaw), math.sin(yaw); T = y0 + h; at = lambda a, y: (x + c * a, T + y, z + s * a)
    bx('az_paint', x, z, 10, 2.4, T, T + .8, yaw, WHITE, True); bx('az_paint', x - c * 5, z - s * 5, 2.6, 2.4, T - 1.4, T + 2.2, yaw, (.3, .3, .3), True); bx('az_paint', x + c * 2.4 - s * 1.7, z + s * 2.4 + c * 1.7, 2, 1.4, T + .8, T + 2.9, yaw, WHITE)
    e = at(3 + jib * math.cos(lift), 1 + jib * math.sin(lift)); n = 7
    for i in range(n): p, q = [np.array(at(3, 1)) * (1 - k / n) + np.array(e) * (k / n) for k in (i, i + 1)]; lattice('az_paint', p, q, 1.5 - .1 * i, .15, C if i % 2 else WHITE, 2.4)
    top = at(-2, 9); beam('az_paint', at(1, .8), top, .3, C); beam('az_paint', at(-4.5, .8), top, .3, C); beam('az_paint', top, e, .09, DARK); beam('az_paint', top, at(-5, 1), .09, DARK); beam('az_paint', e, (e[0], max(y0 - 10, e[1] - 38), e[2]), .07, DARK); bx('az_paint', e[0], e[2], .8, .8, max(y0 - 10, e[1] - 39), max(y0 - 10, e[1] - 38), 0, YEL, True)
crane(X - 6, Z - 5, NC * FL - 6, 22, 2.5, 38, 1.05); crane(X + 7, Z + 5, NC * FL - 6, 28, -.6, 38, 1.2); crane(X + 25, Z + 27, 0, 74, .9, 34, .5, (.72, .36, .04)); crane(X - 30, Z - 24, 0, 46, 3.6, 30, .75, (.72, .36, .04))
# the open ground: earth with low shrubs, asphalt lots with their bays
rg_ = __import__('random').Random(9)
for k_, m_, C_ in (('earth', 'az_dirt', (.8, .78, .73)), ('lots', 'az_asph', W)):
    for P_ in A[k_]:
        q = Polygon(P_[0], P_[1:]).buffer(0)
        for zz in range(-1050, 1750, 300):
            pc = q.intersection(shapely.box(1100, zz, 2700, zz + 300))
            if pc.is_empty: continue
            near(0, zz + 5); cap(m_, pc, .035 if k_ == 'lots' else .03, True, C_)
            for g_ in (getattr(pc, 'geoms', [pc]) if k_ == 'earth' else []):
                if g_.geom_type != 'Polygon': continue
                x0, z0, x1, z1 = g_.bounds
                for _ in range(int(g_.area / 24)):
                    x, z = rg_.uniform(x0, x1), rg_.uniform(z0, z1)
                    if g_.buffer(-1).contains(Point(x, z)):
                        a = rg_.uniform(0, 3.14); l, h = rg_.uniform(.8, 1.7), rg_.uniform(.7, 1.5); c, s_ = math.cos(a) * l, math.sin(a) * l
                        for c, s_ in ((c, s_), (-s_, c)): poly('az_green', [(x - c, 0, z - s_), (x + c, 0, z + s_), (x + c, h, z + s_), (x - c, h, z - s_)], [(0, 0), (.6, 0), (.6, 1), (0, 1)], W)
for a, b, c, d in A['lines']:
    near(0, (b + d) / 2); v = np.array((c - a, d - b)); v /= np.linalg.norm(v); n = np.array((-v[1], v[0])) * .06; r_ = [(a + n[0], b + n[1]), (c + n[0], d + n[1]), (c - n[0], d - n[1]), (a - n[0], b - n[1])]; r_ = r_ if (Polygon(r_).exterior.is_ccw) else r_[::-1]
    poly('az_paint', [(x, .05, z) for x, z in r_[::-1]], [(0, 0)] * 4, (.8, .8, .78))
near(X, Z); yard = Polygon(circ(X, Z, 39, 40)).buffer(0)
for r_ in Polygon(A['trench'][0]).buffer(2).intersection(yard).geoms if False else []: pass
hoard = yard.difference(Polygon(A['trench'][0]).buffer(1.5)).difference(Polygon(F['מרכז עזריאלי']).buffer(6.5)); hoard = max(hoard.geoms, key=lambda g: g.area) if hoard.geom_type[0] == 'M' else hoard
wall('az_paint', hoard.exterior.coords[:-1], 0, 2.6, (.80, .82, .82)); wall('az_paint', hoard.exterior.coords[:-1], 0, 2.6, (.6, .62, .62), inside=True); solids.append([[list(p) for p in hoard.exterior.coords[:-1]], 2.6, 0]); cap('az_dirt', hoard, .03)
for i in range(9): a = i * .71; x, z = X + 35 * math.cos(a), Z + 35 * math.sin(a); (hoard.contains(Point(x, z)) and bx('az_paint', x, z, 6, 2.4, 0, 2.6 * (1 + i % 2), a + 1.57, [(.85, .85, .83), (.12, .25, .5), (.75, .4, .08)][i % 3]))
# ======== the mall
near(1660, 390); M_ = Polygon(F['מרכז עזריאלי']).buffer(0); T3 = [Polygon(TR), Polygon(tr), Polygon(q4)]; HM = 21.; GF = 5.6
body = M_.difference(unary_union([t.buffer(.6) for t in T3])); body = max(body.geoms, key=lambda g: g.area) if body.geom_type[0] == 'M' else body
gl = body.buffer(-1.6, join_style=2); gl = max(gl.geoms, key=lambda g: g.area) if gl.geom_type[0] == 'M' else gl
wall('az_shop', gl.exterior.coords[:-1], 0, GF); cap('az_panel', body, GF, False, (.8, .8, .78)); solids.append([[list(p) for p in gl.exterior.coords[:-1]], HM, 0])
corner = Polygon([(1590, 368), (1626, 366), (1632, 384), (1614, 412), (1598, 418), (1590, 400)]); north = Polygon([(1640, 200), (1720, 200), (1720, 262), (1640, 262)]); led = Polygon([(1590, 412), (1630, 412), (1634, 450), (1590, 450)])
r = pos(list(body.exterior.coords[:-1])); s = 0
for a, b in zip(r, r[1:] + [r[0]]):
    l = math.dist(a, b); m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    if l < .01: continue
    if corner.contains(m): pass
    elif north.contains(m):                                        # (the later wing: dark glass, a band of yellow panes, white panels in steps)
        quadw('az_win', a, b, GF, 8.6, s, s + l, GF, 8.6); quadw('az_yel', a, b, 8.6, 13.2, s, s + l, 8.6, 13.2); quadw('az_win', a, b, 13.2, 15, s, s + l, 13.2, 15); quadw('az_panel', a, b, 15, HM + 2, s, s + l, 15, HM + 2, (.95, .95, .94))
    else:
        quadw('az_panel', a, b, GF, 14, s, s + l, GF, 14, (.80, .80, .78)); quadw('az_win', a, b, 14, 15.2, s, s + l, 14, 15.2); quadw('az_panel', a, b, 15.2, HM + 1.1, s, s + l, 15.2, HM + 1.1, (.80, .80, .78))
    s += l
wall('az_panel', gl.exterior.coords[:-1], HM, HM + 1.05, (.7, .7, .69), inside=True); slab('az_panel', body.difference(gl), HM + 1.05, HM + 1.1, (.86, .86, .84), False)
n = round(body.exterior.length / 8)
for i in range(n):
    p = body.buffer(-.9).exterior.interpolate(i / n, normalized=True) if body.buffer(-.9).geom_type == 'Polygon' else None
    if p and body.exterior.distance(p) < 1.2: wall('az_panel', circ(p.x, p.y, .38, 8), 0, GF, (.85, .85, .83))
# (the roof: gravel, a garden along its edge, the white ring over the food hall, the glass dome, air plant)
ringc, dome = (1688, 289), (1686, 382); cap('az_roof', gl.difference(Point(dome).buffer(13.4)), HM)
g0 = gl.buffer(-.8); g1 = gl.buffer(-3.2)
for q in (g0.difference(g1).geoms if g0.difference(g1).geom_type[0] == 'M' else [g0.difference(g1)]): slab('az_paint', q, HM, HM + .75, (.55, .54, .52), False, mt='az_dirt')
hedge = gl.buffer(-2).exterior; n = int(hedge.length / 1.5)
for i in range(n):
    p = hedge.interpolate(i / n, normalized=True); k = .7 + .9 * R.random()
    if i % 9 < 7:
        for a in (R.random() * 3, R.random() * 3 + 1.5): c, s_ = math.cos(a) * 1.1, math.sin(a) * 1.1; [poly('az_green', P, [(0, 0), (1, 0), (1, 1), (0, 1)], (k * .55,) * 3) for P in ([(p.x - c, HM + .6, p.y - s_), (p.x + c, HM + .6, p.y + s_), (p.x + c, HM + .9 + k * 1.4, p.y + s_), (p.x - c, HM + .9 + k * 1.4, p.y - s_)],)]
def torus(m, c, r, y, rt, h, C, n=56, k=8, wob=0):
    P = lambda i, j: (c[0] + (r + rt * math.cos(2 * math.pi * j / k)) * math.cos(2 * math.pi * i / n), y + h * math.sin(2 * math.pi * j / k) + wob * math.sin(2 * math.pi * i / n + .6), c[1] + (r + rt * math.cos(2 * math.pi * j / k)) * math.sin(2 * math.pi * i / n))
    for i in range(n):
        for j in range(k): poly(m, [P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)], [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)], C, None)
torus('az_paint', ringc, 14.5, HM + 6.2, 4.2, .75, (.92, .92, .9), wob=.9); wall('az_win', circ(*ringc, 11.5, 40), HM, HM + 6)
for i in range(14): a = i / 14 * 6.283; beam('az_paint', (ringc[0] + 15 * math.cos(a), HM, ringc[1] + 15 * math.sin(a)), (ringc[0] + 15.6 * math.cos(a), HM + 6, ringc[1] + 15.6 * math.sin(a)), .4, WHITE)
for i in range(16):                                                 # (its wing: a white blade swept out to the south)
    a0, a1 = [1.2 + k * .06 for k in (i, i + 1)]; f = lambda a, r, y: (ringc[0] + r * math.cos(a), y, ringc[1] + r * math.sin(a)); o0, o1 = [18 + 9 * math.sin(math.pi * k / 16) for k in (i, i + 1)]
    P = [f(a0, 15, HM + 7), f(a1, 15, HM + 7), f(a1, o1, HM + 9.4), f(a0, o0, HM + 9.4)]; poly('az_paint', P[::-1], [(0, 0)] * 4, (.92, .92, .9)); poly('az_paint', [(p[0], p[1] - .3, p[2]) for p in P], [(0, 0)] * 4, (.8, .8, .79))
wall('az_panel', circ(*dome, 13.6, 48), HM - 1, HM + 1.4, WHITE); nd = 24
for j in range(7):
    t0, t1 = j / 7 * 1.35, (j + 1) / 7 * 1.35; y = lambda t: HM + 1.4 + 6.2 * math.sin(t); q = lambda t, i: (dome[0] + 13.6 * math.cos(t) * math.cos(2 * math.pi * i / nd), y(t), dome[1] + 13.6 * math.cos(t) * math.sin(2 * math.pi * i / nd))
    for i in range(nd): poly('az_glass', [q(t0, i + 1), q(t0, i), q(t1, i), q(t1, i + 1)], [(i + 1, j), (i, j), (i, j + 1), (i + 1, j + 1)]); beam('az_paint', q(t0, i), q(t1, i), .16, WHITE); beam('az_paint', q(t0, i), q(t0, i + 1), .13, WHITE)
cap('az_paint', circ(dome[0], dome[1], 13.6 * math.cos(1.35), nd), HM + 1.4 + 6.2 * math.sin(1.35), True, WHITE)
for x, z, w, d in ((1692, 262, 9, 5), (1701, 330, 8, 14), (1690, 412, 12, 5), (1640, 398, 8, 6), (1668, 392, 7, 7)):
    if gl.buffer(-3).contains(Polygon(rect(x, z, w, d))): bx('az_panel', x, z, w, d, HM, HM + 2.8, 0, (.6, .61, .62)); [bx('az_paint', x - w / 2 + 1.5 + i * 2.6, z, 1.7, 1.7, HM + 2.8, HM + 3.3, 0, (.25, .25, .26)) for i in range(int(w / 2.6))]
# (the corner of Begin and Kaplan: the tall glass box, and the curved screen over the main doors)
cg = corner.intersection(M_.buffer(.4)).difference(T3[0].buffer(.6)); cg = max(cg.geoms, key=lambda g: g.area) if cg.geom_type[0] == 'M' else cg; r = list(cg.exterior.coords[:-1])
wall('az_glass', r, GF, 25.5); cap('az_glass', r, 25.5); wall('az_glass', scale(r, -.5), GF, 25.4, inside=True); cap('az_panel', scale(r, -.1), HM + .02)
rr = pos(r); L_ = Polygon(rr).exterior
for i in range(round(L_.length / 2.6)): p = L_.interpolate(i * 2.6); beam('az_paint', (p.x, GF, p.y), (p.x, 25.6, p.y), .14, (.6, .62, .63))
for y in (GF, 9.5, 13.5, 17.5, 21.5, 25.5): [beam('az_paint', (a[0], y, a[1]), (b[0], y, b[1]), .16, (.6, .62, .63)) for a, b in zip(rr, rr[1:] + rr[:1])]
arc = [q for q in pos(F['מרכז עזריאלי']) if led.contains(Point(q))]; al = LineString(arc if len(arc) > 2 else [(1604, 416), (1629, 438)]); al = LineString([al.interpolate(i / 26, normalized=True) for i in range(27)]); al = al.simplify(0)
pp = [np.array(p) for p in al.coords]; cc = np.array([1625, 415]); out = lambda p, d: tuple(p + (p - cc) / np.linalg.norm(p - cc) * d); s = 0; tot = al.length; ccw = area([tuple(p) for p in pp] + [tuple(cc)]) > 0; pp = pp if ccw else pp[::-1]
for a, b in zip(pp, pp[1:]):
    l = math.dist(a, b); a1, b1 = out(a, 1.4), out(b, 1.4); u0, u1 = 1 - s / tot, 1 - (s + l) / tot; quadw('az_led', a1, b1, 8.4, 19.6, u0, u1, 0, 1); s += l
    for y0, y1, e in ((7.9, 8.4, 1.6), (19.6, 20.1, 1.6)): quadw('az_paint', out(a, e), out(b, e), y0, y1, 0, 1, 0, 1, (.12, .12, .13)); P = [(*out(a, e), 0), (*out(b, e), 0)]; poly('az_paint', [(b[0], y1, b[1]), (P[1][0], y1, P[1][1]), (P[0][0], y1, P[0][1]), (a[0], y1, a[1])][::1], [(0, 0)] * 4, (.2, .2, .2))
    cano = [out(a, -1), out(b, -1), out(b, 5.5), out(a, 5.5)]; slab('az_paint', cano, 4.7, 5.0, (.85, .85, .84))
for t in (.1, .3, .5, .7, .9): p = out(np.array(al.interpolate(t, normalized=True).coords[0]), 4.9); wall('az_paint', circ(*p, .14, 8), 0, 4.7, STEEL); lines.append(['post', *p, .2])
def door(p, n, w, name):                                            # an entrance: glass doors in a white portal, a canopy, a lit sign
    p, n = np.array(p, float), np.array(n, float) / np.linalg.norm(n); t = np.array((-n[1], n[0])); q = lambda a, d: tuple(p + t * a + n * d); a = math.atan2(t[1], t[0])
    for sg in (-1, 1): bx('az_paint', *q(sg * (w / 2 + .3), .2), .6, 1.6, 0, 4.9, a, WHITE)
    bx('az_paint', *q(0, .2), w + 1.2, 1.6, 4.2, 4.9, a, WHITE, True); bx('az_paint', *q(0, 2.4), w + 2.4, 3.6, 4.9, 5.2, a, WHITE, True)
    c = [q(w / 2, .95), q(-w / 2, .95)]; c = c if (c[1][0] - c[0][0]) * n[1] - (c[1][1] - c[0][1]) * n[0] < 0 else c[::-1]
    k = 'az_sign'; a_, b_ = [np.array(v) + n * 3.3 for v in c]; v0 = {'main': 0, 'park': 1, 'rail': 2}[name] / 4; quadw(k, tuple(a_), tuple(b_), 5.2, 6.5, 0, 1, 1 - v0 - .25, 1 - v0) if (b_[0] - a_[0]) * -n[1] + (b_[1] - a_[1]) * n[0] < 0 or True else None
    for i in range(int(w / 1.5)): x = -w / 2 + (i + .5) * 1.5; beam('az_paint', (*q(x, .5)[:1], 0, q(x, .5)[1]), (q(x, .5)[0], 4.2, q(x, .5)[1]), .1, STEEL)
door((1609.5, 389), (-1, -.15), 9, 'main'); door((1661, 322), (-1, 0), 7.5, 'main'); door((1684, 240), (0, -1), 9, 'main'); door((1711, 300), (1, 0), 7.5, 'rail'); door((1708, 418.5), (-.46, .89), 7.5, 'main')
for x, z, a in ((1713.5, 270, 0), (1650, 440, 0)):                   # (the car park's ramps: a dark mouth in the wall, stripes, a height bar)
    pass
w_ = F['wing']; slab('az_panel', w_, 0, 9.5, (.75, .75, .73), False, mt='az_roof'); ww_ = Polygon(w_).buffer(.04, join_style=2).exterior.coords[:-1]; wall('az_shop', ww_, .3, 4.2); wall('az_win', ww_, 5.6, 8.2); solids.append([w_, 9.5, 0])
# (the car park's way in, on the mall's east side by the ramp from the Ayalon)
bx('az_paint', 1713.2, 272, 4, 11, 0, 5, 0, (.62, .62, .6)); quadw('az_dark', (1715.25, 267.6), (1715.25, 276.4), 0, 3.6, 0, 8.8, 0, 3.6); quadw('az_sign', (1715.3, 267.6), (1715.3, 276.4), 3.7, 4.95, 0, 1, .5, .75)
# ======== the foot bridges
def deckway(p, q, y0, y1, w, C=(.6, .6, .59)):                       # (a walked deck: its slab, glass sides with a rail)
    p, q = np.array(p, float), np.array(q, float); d = (q - p) / np.linalg.norm(q - p); n = np.array((-d[1], d[0])); L = np.linalg.norm(q - p); walks.append([*p, *q, y0, y1, w / 2])
    e = [p + n * w / 2, q + n * w / 2, q - n * w / 2, p - n * w / 2]; ys = [y0, y1, y1, y0]; T = [(e[i][0], ys[i], e[i][1]) for i in range(4)]; U = [(0, 0), (0, L), (w, L), (w, 0)]
    poly('az_paint', T, U, C); poly('az_paint', [(a, b - .4, c) for a, b, c in T][::-1], U, (.5, .5, .5))
    for i, j in ((0, 1), (3, 2)):
        a, b = T[i], T[j]; f = lambda t, h: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + h, a[2] + (b[2] - a[2]) * t)
        F_ = [f(0, -.4), f(1, -.4), f(1, .1), f(0, .1)]; poly('az_paint', F_, U, WHITE); poly('az_paint', F_[::-1], U, WHITE); beam('az_paint', f(0, 1.12), f(1, 1.12), .08, STEEL); k = max(1, round(L / 2.4)); lines.append(['wall', a[0], a[2], b[0], b[2], min(y0, y1) - .5, max(y0, y1) + 2])
        for s in range(k + 1): beam('az_paint', f(s / k, 0), f(s / k, 1.1), .06, STEEL)
        for h in (.35, .65, .9): beam('az_paint', f(0, h), f(1, h), .025, STEEL)
def stairs(p, q, y0, y1, w):
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); d = (q - p) / L; a = math.atan2(d[1], d[0]); n = max(2, round(abs(y1 - y0) / .17)); walks.append([*p, *q, y0, y1, w / 2])
    for i in range(n): c = p + d * L * (i + .5) / n; y = y0 + (y1 - y0) * (i + (1 if y1 > y0 else 0)) / n; bx('az_paint', *c, L / n + .02, w, y - .35, y, a, (.55, .55, .54), True)
    m = np.array((-d[1], d[0]))
    for sg in (-1, 1): e0, e1 = p + m * sg * w / 2, q + m * sg * w / 2; beam('az_paint', (e0[0], y0 - .2, e0[1]), (e1[0], y1 - .2, e1[1]), .3, WHITE); beam('az_paint', (e0[0], y0 + 1.05, e0[1]), (e1[0], y1 + 1.05, e1[1]), .07, STEEL); lines.append(['wall', *e0, *e1, min(y0, y1) + .3, max(y0, y1) + 1.5]); [beam('az_paint', (*(e0 + (e1 - e0) * t)[:1], y0 + (y1 - y0) * t, (e0 + (e1 - e0) * t)[1]), ((e0 + (e1 - e0) * t)[0], y0 + (y1 - y0) * t + 1.05, (e0 + (e1 - e0) * t)[1]), .05, STEEL) for t in (0, .25, .5, .75, 1)]
YB = 6.4; near(1620, 280); p, q = np.array((1586., 262.)), np.array((1660., 303.5)); deckway(p, q, YB, YB, 4.2); d = (q - p) / np.linalg.norm(q - p); m = np.array((-d[1], d[0])); L = np.linalg.norm(q - p)
for sg in (-1, 1):                                                   # (the arch: two white lattice ribs leaning over it, with hangers)
    def rib(t, k): c = p + d * L * t + m * sg * (2.9 - .9 * math.sin(math.pi * t)); return (c[0], YB - .3 + (9.2 + k) * math.sin(math.pi * t), c[1])
    N_ = 22
    for i in range(N_):
        a, b = i / N_, (i + 1) / N_; beam('az_paint', rib(a, 0), rib(b, 0), .32, WHITE); beam('az_paint', rib(a, 1.5), rib(b, 1.5), .26, WHITE); beam('az_paint', rib(a, 0) if i % 2 else rib(a, 1.5), rib(b, 1.5) if i % 2 else rib(b, 0), .12, WHITE)
        if 0 < i: c = p + d * L * a + m * sg * 2.1; beam('az_paint', rib(a, 0), (c[0], YB, c[1]), .06, WHITE)
for i in range(3, 20): a = i / 22; u, v = [(p + d * L * a + m * sg * (2.9 - .9 * math.sin(math.pi * a))) for sg in (-1, 1)]; y = YB - .3 + 10.7 * math.sin(math.pi * a); beam('az_paint', (u[0], y, u[1]), (v[0], y, v[1]), .12, WHITE)
stairs((1586, 262), (1571.5, 254), YB, .1, 3); bx('az_conc', 1587, 262.6, 1.6, 4.4, 0, YB - .4, .5, (.8, .8, .78)); lines.append(['wall', 1586.2, 261, 1587.8, 264, 0, YB - .6]); bx('az_panel', 1591, 270, 3.4, 3.4, 0, YB + 4, .5, WHITE); solids.append([rect(1591, 270, 3.4, 3.4, .5), 10, 0])
near(1760, 440); st = np.array((1768., 446.)); deckway((1741, 414.5), st, YB, YB, 4.2); stairs((1768, 446), (1789.5, 468.5), YB, .02, 4)
P0, P1 = np.array((1741., 414.5)), st; d = (P1 - P0) / np.linalg.norm(P1 - P0); m = np.array((-d[1], d[0])); L = np.linalg.norm(P1 - P0)
for sg in (-1, 1):                                                   # (a truss each side, a light roof)
    f = lambda t, y: (*(P0 + d * L * t + m * sg * 2.25)[:1], y, (P0 + d * L * t + m * sg * 2.25)[1])
    beam('az_paint', f(0, YB + 3.2), f(1, YB + 3.2), .22, WHITE); beam('az_paint', f(0, YB - .2), f(1, YB - .2), .3, WHITE)
    for i in range(12): beam('az_paint', f(i / 12, YB + (3.2 if i % 2 else 0)), f((i + 1) / 12, YB + (0 if i % 2 else 3.2)), .15, WHITE)
e = [P0 + m * 2.6, P1 + m * 2.6, P1 - m * 2.6, P0 - m * 2.6]; slab('az_paint', [tuple(v) for v in e], YB + 3.3, YB + 3.45, WHITE); bx('az_conc', *(P0 + d * L * .97), 1, 3, YT, YB - .4, math.atan2(d[1], d[0]), (.8, .8, .78))
cyc = next(q['p'] for q in A['fb'] if q['c'] == 'path' and abs(q['p'][0][1] - 886) < 1)   # (the cycle and foot bridge by Yehudit's street)
near(1780, 886); ends = cyc
for a, b in zip(ends, ends[1:]): deckway(a, b, .06, .06, 4.4) if math.dist(a, b) > .5 else None
for a in ((1748, 888.7), (1779.5, 884.5), (1817, 883), (1843, 885)): bx('az_conc', *a, 1.2, 2.6, YT - 2, -.35, 0, (.75, .75, .73))
# ======== the Ayalon: the trench's floor, walls, river, rails, the decks over it
T = Polygon(A['trench'][0], A['trench'][1:]); rails = [g for q in A['rails'] for g in (lambda c: list(getattr(c, 'geoms', [c])))(LineString(q).intersection(sbox(1165, -950, 2700, 1720))) if g.length > 3]; RP = A['ramps']; lows = [(LineString([(x, z) for x, z, y in q['p']]), q) for q in RP]; deck = [Polygon(d) for d in A['deck']]; dk = unary_union(deck)
rz = unary_union([q.buffer(3.4) for q in rails]); road = unary_union([l.buffer(q['w'] / 2, cap_style=2) for l, q in lows if q['t'] < 2]); sh_ = unary_union([l.buffer(q['w'] / 2 + 2.6, cap_style=2) for l, q in lows if q['t'] == 0])
rv = unary_union([Polygon(r).buffer(0) for r in A['river']]).intersection(T.buffer(-1)).difference(sh_.buffer(.3)).difference(rz.buffer(.3)).buffer(-1.2).buffer(1.2); rest = T.difference(rv)
st_ = rv.buffer(-7).buffer(4).buffer(-1.5)      # (the river in the dry season, as in the photographs of 2024: a brown bed, a narrow stream on its middle)
parts_ = [('az_ballast', rest.intersection(rz), YT - .06), ('az_asph', rest.difference(rz).intersection(sh_), YT - .07), ('az_dirt', rest.difference(rz).difference(sh_), YT - .07), ('az_dirt', rv.difference(st_), YT - 2.6), ('az_water', st_, YT - 2.66)]
def cells(g):
    for i in range(10):
        z0 = -1050 + 300 * i; q = g.intersection(sbox(1100, z0, 2700, z0 + 300))
        if not q.is_empty: At.o = 'AZN_%d' % i; yield i, q
for m, g, y in parts_:
    for i, q in cells(g): cap(m, q, y)
for g in ([rv] if rv.geom_type == 'Polygon' else rv.geoms):
    for h_, R_ in enumerate([g.exterior] + list(g.interiors)):
        r = pos(R_.coords[:-1]); r = r if h_ else r[::-1]; s = 0
        for a, b in zip(r, r[1:] + [r[0]]):
            l = math.dist(a, b); near(0, a[1]); s = s % 40; quadw('az_conc', a, b, YT - 3, YT + .25, s, s + l, 0, 3.2, [(.42, .42, .38), (.8, .8, .77)]); quadw('az_conc', b, a, YT - .1, YT + .25, s, s + l, 0, .35, (.8, .8, .77)); s += l
def para(a, b, ya, yb, h, k=0, y0=None, tall=0):                     # (a parapet on a wall's top: 0.3 m thick; a steel fence on it)
    a, b = np.array(a), np.array(b); L = math.dist(a, b); d = (b - a) / max(L, 1e-6); n = np.array((d[1], -d[0])) * .15; o = [a + n, b + n, b - n, a - n]; at = lambda i, y: (o[i][0], y, o[i][1])
    ys = [ya, yb, yb, ya]; lo = [v - (.55 if h == 1.0 else .05) for v in ys] if y0 is None else [y0] * 4; C = (.84, .83, .80); U = [(k, 0), (k + L, 0), (k + L, h), (k, h)]
    for i, j in ((0, 1), (2, 3)): poly('az_conc', [at(j, lo[j]), at(i, lo[i]), at(i, ys[i] + h), at(j, ys[j] + h)], U, C)
    poly('az_conc', [at(i, ys[i] + h) for i in (3, 2, 1, 0)][::-1], [(k, 0), (k + L, 0), (k + L, .3), (k, .3)], C)
    if tall:
        for h_ in (.35, .8, tall): beam('az_paint', (a[0], ya + h + h_, a[1]), (b[0], yb + h + h_, b[1]), .05, STEEL)
        beam('az_paint', (a[0], ya + h, a[1]), (a[0], ya + h + tall, a[1]), .07, STEEL)
# (concrete barriers along the Ayalon's inner sides, towards the rails and the river)
for l, q in lows:
    if q['t'] != 0: continue
    s = 0
    for sd in (q['w'] / 2 + 1.0, -(q['w'] / 2 + 1.0)):
        c_ = l.offset_curve(sd).segmentize(12)
        for g_ in getattr(c_, 'geoms', [c_]):
            P_ = list(g_.coords)
            for a, b in zip(P_, P_[1:]):
                m_ = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); L = math.dist(a, b)
                if L < .3 or not T.buffer(-.6).contains(m_) or road.buffer(.5).distance(m_) < .05 or T.exterior.distance(m_) < 5 or min(rz.distance(m_), rv.distance(m_)) > 9: s += L; continue
                near(*a); para(a, b, YT - .05, YT - .05, .85, s % 40, y0=YT - .1); lines.append(['wall', *a, *b, YT - .5, YT + 1.1]); s += L
# (the wedge between two ramps near their head: closed by an island on their slope, in place of an open pit with walls)
rb_ = [(l.buffer(q['w'] / 2 + .05, cap_style=2), l, q) for l, q in lows if q['t'] in (0, 1, 3)]; WED = []; ry = lambda l, q, p: min(q['p'], key=lambda t: math.dist(t[:2], p))[2]
def ryi(l, q, p):                                                    # (the ramp's own height beside a point)
    s = l.project(Point(p)); c = q['p']; t = 0
    for a, b in zip(c, c[1:]):
        L = math.dist(a[:2], b[:2])
        if t + L >= s: return a[2] + (b[2] - a[2]) * (s - t) / max(L, 1e-6)
        t += L
    return c[-1][2]
all_ = unary_union([b for b, _, _ in rb_]); done_ = Polygon()
for i, (b1, l1, q1) in enumerate(rb_):
    for b2, l2, q2 in rb_[i + 1:]:
        if b1.distance(b2) > 9: continue
        g = b1.buffer(7).intersection(b2.buffer(7)).difference(all_).difference(dk).difference(done_).intersection(T)
        for h in getattr(g, 'geoms', [g]):
            if h.geom_type != 'Polygon' or h.area < .5 or h.area > 220: continue
            c = h.centroid; n1, n2 = l1.interpolate(l1.project(c)), l2.interpolate(l2.project(c)); v1, v2 = (n1.x - c.x, n1.y - c.y), (n2.x - c.x, n2.y - c.y); m_ = math.hypot(*v1) * math.hypot(*v2)
            if not m_ or (v1[0] * v2[0] + v1[1] * v2[1]) / m_ > -.45: continue      # (between them, not beside both)
            y1, y2 = ryi(l1, q1, (c.x, c.y)), ryi(l2, q2, (c.x, c.y))
            if abs(y1 - y2) < 1.3 and max(y1, y2) > -4.6: WED.append((h.buffer(.05), [(l1, q1), (l2, q2)])); done_ = done_.union(h.buffer(.05))
for h, nb in WED:
    lift = .15 if h.area > 12 else .005; near(0, h.centroid.y); h2 = shapely.segmentize(h.simplify(.05), 1.2)
    def yv(p):
        d = [(max(.05, l.distance(Point(p)) - q['w'] / 2), ryi(l, q, p)) for l, q in nb]; return min(lift, sum(y / a for a, y in d) / sum(1 / a for a, y in d) + lift)
    for t in shapely.constrained_delaunay_triangles(h2).geoms:
        r_ = pos(t.exterior.coords[:-1])[::-1]; poly('az_conc' if lift > .1 else 'az_asph', [(x, yv((x, z)), z) for x, z in r_], [(x, z) for x, z in r_], (.80, .79, .75))
    e_ = pos(h2.exterior.coords[:-1])
    for a, b in zip(e_, e_[1:] + e_[:1]): quadw('az_conc', a, b, (yv(a) - .5, yv(b) - .5), (yv(a), yv(b)), 0, math.dist(a, b), 0, .5, (.72, .71, .68))
WU = unary_union([h for h, _ in WED]).buffer(.45) if WED else Polygon(); print('wedges closed', len(WED), [(round(h.centroid.x), round(h.centroid.y), round(h.area)) for h, _ in WED])
S_ = {}
for ax, az, bx_, bz, ya, yb, kd in A['par']:
    if WU.contains(Point((ax + bx_) / 2, (az + bz) / 2)): continue
    bare = kd >= 100; kd %= 100; near(ax, az); under = 10 <= kd % 20 or False; mouth = kd >= 20; k = kd % 10; L = math.dist((ax, az), (bx_, bz)); s = S_.get(k, 0) % 60; S_[k] = s + L
    if k in (0, 1):
        g = T if k == 0 else None; fl = YT - .3 if k == 0 else YU - .3
        a, b = (ax, az), (bx_, bz)
        n = np.array((b[1] - a[1], a[0] - b[0])) / max(L, 1e-6) * .5; mid_ = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); ins = (T.contains(Point(mid_[0] + n[0], mid_[1] + n[1])) if k == 0 else any(Polygon(c).contains(Point(mid_[0] + n[0], mid_[1] + n[1])) for c in A['cut']))
        if not ins: a, b = b, a                                      # (the wall faces into the trench)
        quadw('az_conc', a, b, -.75 if mouth else fl, .02, s, s + L, 0 if not mouth else 5, -fl, [(.62, .61, .58), (.95, .94, .91)])
        if not bare and not under and not dk.buffer(.2).contains(Point(mid_)): para(a, b, 0, 0, .95, s, tall=1.0 if k == 0 else 0); lines.append(['wall', *a, *b, -1.5, 3])
        lines.append(['wall', *a, *b, YT - 3, -2.4]) if not mouth and not bare else None
    elif bare: pass
    elif k == 2: para((ax, az), (bx_, bz), 0, 0, 1.0, s, tall=.55); lines.append(['wall', ax, az, bx_, bz, -1.2, 3])
    else: para((ax, az), (bx_, bz), ya, yb, .85, s, y0=YT - .2); lines.append(['wall', ax, az, bx_, bz, min(ya, yb) - 1, max(ya, yb) + 2.5])
for l, q in lows:                                                    # (a concrete kerb strip along each low street)
    if q['t'] == 2: continue
    P = q['p']; s = 0
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; near(0, a[1]); d = np.array((b[0] - a[0], b[1] - a[1])); L = np.linalg.norm(d)
        if L < .01 or max(a[2], b[2]) > -.02 and q['t'] != 0: continue
        d /= L; n = np.array((-d[1], d[0]))
        for sg in (1, -1):
            i0, i1 = q['w'] / 2, q['w'] / 2 + (1.4 if q['t'] == 3 else .35 if q['t'] == 1 else .5); f = lambda c, o, y: (c[0] + n[0] * sg * o, c[2] + y, c[1] + n[1] * sg * o); y = .14
            m_ = f([(u + v) / 2 for u, v in zip(a, b)], i0 + .2, 0); mp = Point(m_[0], m_[2])
            if any(k_ is not q and l_.distance(mp) < k_['w'] / 2 + 2.6 and abs(min(k_['p'], key=lambda t: math.dist(t[:2], (mp.x, mp.y)))[2] - m_[1]) < .7 for l_, k_ in lows): continue      # (no kerb where a ramp joins, nor across the wedge between)
            
            if WU.contains(mp): continue
            F_ = [f(a, i0, y), f(b, i0, y), f(b, i1, y), f(a, i1, y)]; G_ = [f(a, i0, 0), f(b, i0, 0), f(b, i0, y), f(a, i0, y)]; U = [(s, 0), (s + L, 0), (s + L, .5), (s, .5)]
            poly('az_conc', F_ if sg > 0 else F_[::-1], U, (.75, .74, .71)); poly('az_conc', G_ if sg < 0 else G_[::-1], U, (.75, .74, .71))
        s = (s + L) % 60
for t in A['tn']:                                                    # (the underpass: its walls, ceiling with a strip of lights)
    l = LineString(t['p']); w = t['w'] / 2 + .9; near(0, t['p'][0][1]); g = l.buffer(w, cap_style=2); r = pos(g.exterior.coords[:-1]); d = np.array(l.coords[-1]) - np.array(l.coords[0]); d /= np.linalg.norm(d)
    for a, b in zip(r, r[1:] + [r[0]]):
        e = np.array(b) - np.array(a); L = np.linalg.norm(e)
        if L > .1 and abs(e @ d) / L > .7: quadw('az_conc', b, a, YU - .1, -.7, 0, L, 0, 5, [(.5, .5, .48), (.8, .8, .77)]); lines.append(['wall', *a, *b, YU - 1, -2])
    cap('az_conc', g, -.72, False, (.6, .6, .58)); cap('az_conc', g, YU - .06, True, (.5, .5, .5)); n = int(l.length / 5)
    for sg in (-1, 1):
        for i in range(n): c = l.interpolate((i + .5) * 5); v = np.array((-d[1], d[0])) * sg * (w - 1.2); bx('az_lamp', c.x + v[0], c.y + v[1], 2.4, .22, -.84, -.73, math.atan2(d[1], d[0]), W, True)
for l in rails:                                                      # (the tracks: sleepers in the ballast's picture, two rails)
    q = LineString([l.interpolate(i / max(1, round(l.length / 12)), normalized=True) for i in range(max(1, round(l.length / 12)) + 1)]); P = [np.array(p) for p in q.coords]; s = 0; nn = []
    for i in range(len(P)): d = P[min(i + 1, len(P) - 1)] - P[max(0, i - 1)]; d = d / np.linalg.norm(d); nn.append(np.array((-d[1], d[0])))
    for i in range(len(P) - 1):
        a, b, na, nb = P[i], P[i + 1], nn[i], nn[i + 1]; L = math.dist(a, b); near(0, a[1]); f = lambda p, n, o, y: (p[0] + n[0] * o, YT + y, p[1] + n[1] * o)
        poly('az_track', [f(a, na, -1.5, .04), f(b, nb, -1.5, .04), f(b, nb, 1.5, .04), f(a, na, 1.5, .04)][::-1], [(0, s), (0, s + L), (1, s + L), (1, s)][::-1])
        for o in (-.75, .75):
            for o0, y0, o1, y1 in ((o - .04, .04, o - .04, .22), (o - .04, .22, o + .04, .22), (o + .04, .22, o + .04, .04)): poly('az_paint', [f(a, na, o0, y0), f(b, nb, o0, y0), f(b, nb, o1, y1), f(a, na, o1, y1)][::-1], [(0, 0)] * 4, (.36, .30, .26) if o0 == o1 else (.62, .61, .6))
        s = (s + L) % 60
    for a, b in zip(P, P[1:]):                                       # (the wire over each)
        near(0, a[1]); beam('az_paint', (a[0], YT + 5.6, a[1]), (b[0], YT + 5.6, b[1]), .035, DARK)
for z in range(-920, 1710, 52):                                      # (the masts and beams that carry the wires)
    xs = [p.x for q in rails for p in ((lambda g: [g] if g.geom_type == 'Point' else list(getattr(g, 'geoms', [])))(q.intersection(LineString([(1165, z), (2600, z)])))) if p.geom_type == 'Point']
    if not xs: continue
    x0, x1 = min(xs) - 3.3, max(xs) + 3.3; near(0, z)
    if dk.buffer(3).intersects(LineString([(x0, z), (x1, z)])): continue
    for x in (x0, x1): lattice('az_paint', (x, YT - .1, z), (x, YT + 7.4, z), .34, .07, (.55, .56, .56), .9); bx('az_conc', x, z, 1, 1, YT - .1, YT + .4)
    lattice('az_paint', (x0, YT + 7, z), (x1, YT + 7, z), .5, .07, (.55, .56, .56), 1.1)
    for x in xs: beam('az_paint', (x, YT + 5.6, z), (x, YT + 6.8, z), .05, DARK)
for p in A['plat']: near(0, p[0][1]); slab('az_conc', p, YT - .1, YT + 1.05, (.8, .79, .77), False, mt='az_pave'); inn = Polygon(p).buffer(-.35); slab('az_paint', Polygon(p).buffer(-.3).difference(Polygon(p).buffer(-.7)), YT + 1.05, YT + 1.07, YEL, False)
for g in deck:                                                       # (the decks: a slab with deep edges, piers clear of the lanes, rails and river)
    c = g.centroid; near(c.x, c.y); slab('az_conc', g, -1.45, -.05, (.8, .79, .76))
    r = g.minimum_rotated_rectangle.exterior.coords; e = max(zip(r, r[1:]), key=lambda s: math.dist(*s)); a = math.atan2(e[1][1] - e[0][1], e[1][0] - e[0][0]); bad = unary_union([sh_.buffer(-1.6), unary_union([l.buffer(q['w'] / 2 + .9) for l, q in lows if q['t'] == 1]), unary_union([q.buffer(2.6) for q in rails])]); got = []
    for i in range(-30, 31):
        for j in range(-9, 10):
            x, z = c.x + math.cos(a) * i * 2 - math.sin(a) * j * 6, c.y + math.sin(a) * i * 2 + math.cos(a) * j * 6; p = Point(x, z)
            if g.buffer(-1.5).contains(p) and T.buffer(-2).contains(p) and not bad.contains(p) and all(math.dist(p.coords[0], q) > (11 if abs((q[2]) - j) < .1 else 5) for q in [(u, v, w) for u, v, w in got] for q in [q]) if False else (g.buffer(-1.5).contains(p) and T.buffer(-2).contains(p) and not bad.contains(p) and all(math.hypot(x - u, z - v) > (13 if w == j else 5) for u, v, w in got)):
                got.append((x, z, j)); bx('az_conc', x, z, 1.1, 2.4, YT - 3, -1.45, a, (.78, .77, .74)); solids.append([rect(x, z, 1.1, 2.4, a), -1, YT - 3])
# ---- the station: the two halls over the tracks, glass walls, a curved roof; the platforms' roofs below
for nme in ('station0', 'station1'):
    r = pos(F[nme]); g = Polygon(r); c = g.centroid; near(c.x, c.y); cap('az_pave', g, .015); z0, z1 = min(p[1] for p in r), max(p[1] for p in r); inn = g.buffer(-1.2, join_style=2); q = pos(inn.exterior.coords[:-1]); s = 0
    for a, b in zip(q, q[1:] + [q[0]]):
        l = math.dist(a, b); n_ = max(1, round(l / 3)); d = (np.array(b) - np.array(a)) / l
        side = abs(d[1]) > .7                                        # (open at both ends: people walk through)
        for i in range(n_ + 1): p = np.array(a) + d * l * i / n_; bx('az_paint', *p, .22, .22, 0, 4.6, 0, WHITE) if side or i in (0, n_) else None
        if side: quadw('az_glass', a, b, .3, 3.6, s, s + l, .3, 3.6); quadw('az_glass', b, a, .3, 3.6, s, s + l, .3, 3.6); quadw('az_paint', a, b, 0, .3, 0, 1, 0, 1, STEEL); lines.append(['wall', *a, *b, -1.4, 5])
        s += l
    N_ = 14                                                          # (the roof: an arch across, green glass between white ribs)
    lo = g.buffer(1.6, join_style=2); zs = np.linspace(z0 - 1.4, z1 + 1.4, 1 + round((z1 - z0) / 4)); row = []
    for z in zs:
        t = lo.intersection(LineString([(1700, z), (1900, z)])); 
        if t.is_empty: t = lo.intersection(LineString([(1700, z + (1 if z < c.y else -1) * 1.5), (1900, z + (1 if z < c.y else -1) * 1.5)]))
        x0, x1 = t.bounds[0], t.bounds[2]; row.append([(x0 + (x1 - x0) * i / N_, 4.5 + 2.6 * math.sin(math.pi * i / N_), z) for i in range(N_ + 1)])
    for i in range(len(row) - 1):
        for j in range(N_):
            P = [row[i][j], row[i + 1][j], row[i + 1][j + 1], row[i][j + 1]]; m = 'az_canopy' if 3 <= j <= 10 else 'az_paint'; poly(m, P, [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)], W if m == 'az_canopy' else WHITE); poly('az_paint', [(x, y - .12, z) for x, y, z in P][::-1], [(0, 0)] * 4, (.7, .72, .71)) if m == 'az_paint' else poly(m, P[::-1], [(0, 0)] * 4)
        for j in range(N_): beam('az_paint', row[i][j], row[i][j + 1], .16, WHITE)
    for i, x in enumerate((-4, 4)): bx('az_paint', c.x + x, c.y, 2.6, 1.1, 0, 1.25, 1.57, (.30, .33, .36))       # (the ticket gates' block, a board)
    bx('az_paint', c.x, c.y - 4, 5, .3, 2.7, 3.9, 0, DARK, True); quadw('az_sign', (c.x + 2.4, c.y - 3.84), (c.x - 2.4, c.y - 3.84), 2.8, 3.8, 0, 1, .25, .5) if False else None
    for s_ in (z0, z1): quadw('az_sign', (c.x + 5, s_ + (1.75 if s_ == z1 else -1.75)), (c.x - 5, s_ + (1.75 if s_ == z1 else -1.75)), 4.7, 6.3, 0, 1, .25, .5) if s_ == z1 else quadw('az_sign', (c.x - 5, s_ - 1.75), (c.x + 5, s_ - 1.75), 4.7, 6.3, 0, 1, .25, .5)
    for z in np.arange(z0 + 4, z1 - 2, 12): bx('az_conc', c.x, z, 1, 1.6, YT, -1.45, 0, (.78, .77, .74)) if not rz.buffer(-1).contains(Point(c.x, z)) else None
for p in A['plat']:                                                  # (the platforms' own roofs)
    g = Polygon(p); near(0, g.centroid.y); m = LineString([((min(q[0] for q in p if abs(q[1] - z) < 60) + max(q[0] for q in p if abs(q[1] - z) < 60)) / 2, z) for z in (g.bounds[1] + 6, g.bounds[3] - 6)]); n = int(m.length / 9)
    for i in range(n + 1):
        c = g.intersection(LineString([(1600, m.coords[0][1] + i * 9), (2000, m.coords[0][1] + i * 9)]))
        if c.is_empty or c.length < 2.4: continue
        x, z, w = c.centroid.x, c.centroid.y, min(5, c.length); bx('az_paint', x, z, .3, .3, YT + 1, YT + 4.6, 0, STEEL); bx('az_paint', x, z, w, 9.05, YT + 4.6, YT + 4.75, 0, WHITE, True); bx('az_lamp', x, z, .2, 5, YT + 4.5, YT + 4.6, 0, W, True)
        if i % 3 == 1: bx('az_paint', x, z + 3, .5, 2.2, YT + 1, YT + 1.5, 0, (.16, .3, .38))
# (blue road signs on frames over the lanes, before the bridges)
for x0, x1, z, v in ((1757, 1790, 690, 0), (1828, 1860, 330, 1), (1800, 1836, 268, 0), (1812, 1846, 760, 1)):
    near(0, z)
    for x in (x0, x1): beam('az_paint', (x, YT, z), (x, YT + 7.6, z), .4, STEEL)
    beam('az_paint', (x0, YT + 7.4, z), (x1, YT + 7.4, z), .45, STEEL); beam('az_paint', (x0, YT + 6.4, z), (x1, YT + 6.4, z), .3, STEEL)
    for i in (.32, .68): x = x0 + (x1 - x0) * i; f = 1 if v == 0 else -1; bx('az_paint', x, z, 7.4, .18, YT + 5.6, YT + 8.7, 0, (.5, .5, .5), True); quadw('az_road', (x + 3.6 * -f, z - .11 * f), (x + 3.6 * f, z - .11 * f), YT + 5.7, YT + 8.6, 0 if i < .5 else .5, .5 if i < .5 else 1, 0, 1)
# ======== out
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); objs = {}
    for (o, m), b in B.items(): objs.setdefault(o, []).append((m, b))
    for o, L in objs.items():
        P, U, C, N, I = [], [], [], [], []; me = bpy.data.meshes.new(o); cust = False
        for i, (m, b) in enumerate(L):
            mt = bpy.data.materials.get(m) or bpy.data.materials.new(m); me.materials.append(mt); P += b[0]; U += b[1]; C += b[2]; N += b[3]; I += [i] * (len(b[0]) // 3)
        P = np.array(P, np.float32); n = len(P); f = n // 3; me.vertices.add(n); me.vertices.foreach_set('co', np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1).ravel()); me.loops.add(n); me.loops.foreach_set('vertex_index', np.arange(n)); me.polygons.add(f); me.polygons.foreach_set('loop_start', np.arange(f) * 3); me.polygons.foreach_set('material_index', np.array(I, np.int32))
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array([(u, 1 - v) for u, v in U], np.float32).ravel()); ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.array([(*c, 1) for c in C], np.float32).ravel()); me.color_attributes.active_color = ca
        me.update(); fn = np.empty(f * 3, np.float32); me.polygons.foreach_get('normal', fn); fn = np.repeat(fn.reshape(-1, 3), 3, 0)
        for i, v in enumerate(N):
            if v is not None: fn[i] = (v[0], -v[2], v[1])
        me.validate(); me.normals_split_custom_set(fn.tolist()); ob = bpy.data.objects.new(o, me); bpy.context.scene.collection.objects.link(ob); print(o, f, len(L))
    bpy.ops.export_scene.gltf(filepath=ROOT + '/city/assets/azrieli.glb', export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_materials='EXPORT', export_animations=False)
rn = lambda v: round(float(v), 2)
json.dump(dict(lines=[[l[0]] + [rn(v) for v in l[1:]] for l in lines], solids=[[[[rn(a), rn(b)] for a, b in s[0]], rn(s[1]), rn(s[2])] for s in solids], walks=[[rn(v) for v in w] for w in walks]), open(ROOT + '/city/assets/tlv/azs.json.txt', 'w'), separators=(',', ':'))
print(len(lines), 'lines', len(solids), 'solids', sum(len(b[0]) // 3 for b in B.values()), 'triangles')
def pack():                                                         # (joined vertices, then Draco: npx @gltf-transform/cli)
    f = ROOT + '/city/assets/azrieli.glb'; t = f + '.t.glb'; g = ['npx', '-y', '@gltf-transform/cli']
    subprocess.run(g + ['weld', f, t], check=True, capture_output=True); subprocess.run(g + ['draco', t, f, '--quantize-position', '16', '--quantize-texcoord', '14', '--quantize-normal', '10'], check=True, capture_output=True); os.remove(t)
if '--check' not in sys.argv: build(); pack(); print(os.path.getsize(ROOT + '/city/assets/azrieli.glb'))

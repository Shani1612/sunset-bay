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
from shapely.strtree import STRtree
import shapely, shapely.affinity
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
# ======== the three towers (187, 169 and 154 m; the window's module counted in photographs of 10.3.2025 and 12.3.2026: 24 across a side of 37.5 m,
# two rows a floor of 3.85 m, three or four rows of tall windows at the top, a crown of 7.2 m; roofs by the municipality's picture of 2023)
MW = 1.5625; FH = 3.85; CROWN = 7.2; MU = json.load(open(ROOT + '/tools/tlv/azrieli_mun.json'))
def facade(m, ring, y0, H, seed, tall=3, w=MW, one=False):         # (windows of w across: a whole number on each side; one: round, counted once)
    r = pos(ring); c = (tall / 8, seed, 0); u = 0; cx = sum(p[0] for p in r) / len(r); cz = sum(p[1] for p in r) / len(r)
    for a, b in zip(r, r[1:] + [r[0]]):
        l = math.dist(a, b)
        if l < .05: continue
        n = 1 if one else max(1, round(l / w)); N = None
        if one: N = [tuple(np.array((p[0] - cx, 0, p[1] - cz)) / math.dist(p, (cx, cz))) for p in (a, b)]
        quadw(m, a, b, y0, H, u, u + n, H - y0, 0, c, N); u += n
CREAM = (.62, .54, .42); GREY = (.50, .51, .52); PLANT = (.40, .41, .42)
def fan(x, z, y, s=1.7, h=1.5, a=0):                               # (a cooler: a white box with its dark fan)
    bx('az_paint', x, z, s, s, y, y + h, a, (.72, .73, .73)); cap('az_paint', circ(x, z, s * .38, 8), y + h + .02, True, (.10, .11, .12))
def tower(ring, H, seed, tall, one=False, pad=None):
    n = math.floor((H - CROWN - tall * FH - .1) / (FH / 2)); lift = H - CROWN - tall * FH - n * FH / 2          # (whole rows down to the pavement: the towers stand on the ground beside the mall)
    facade('az_grid', ring, lift, H, seed, tall, one=one); g = Polygon(ring); wall('az_conc', ring, 0, lift, (.6, .59, .56))
    rim = g.buffer(-.9, join_style=2); walk = g.buffer(-3.4, join_style=2); D_ = 4.6                              # (the crown's back, a walk along it, the machines' pit)
    slab('az_panel', g.difference(rim), H - .02, H + .12, WHITE, False); wall('az_panel', rim.exterior.coords[:-1], H - 1.4, H + .1, WHITE, inside=True)
    cap('az_roof', rim.difference(walk), H - 1.4, True, CREAM); wall('az_panel', walk.exterior.coords[:-1], H - D_, H - 1.4, CREAM, inside=True); cap('az_roof', walk, H - D_, True, PLANT)
    solids.append([[list(p) for p in g.buffer(-.1, join_style=2).exterior.coords[:-1]], H, 0]); c = g.centroid
    if one:
        disc = circ(c.x, c.y, 12.4, 44); slab('az_roof', disc, H - D_, H - .5, (.80, .80, .80), False)
        for i in range(44): a = 2 * math.pi * i / 44; beam('az_paint', (c.x + 12.6 * math.cos(a), H - 1.3, c.y + 12.6 * math.sin(a)), (c.x + 18 * math.cos(a), H - 1.3, c.y + 18 * math.sin(a)), .16, WHITE)
        for i in range(30):
            a = 2 * math.pi * i / 30
            if i % 6 != 5: fan(c.x + 15.2 * math.cos(a), c.y + 15.2 * math.sin(a), H - D_, 2.1, 1.9, a)
    elif len(ring) == 3:
        q = g.buffer(-9.2, join_style=2); slab('az_roof', q, H - D_, H - .5, (.80, .80, .80), False); L_ = g.buffer(-6.3, join_style=2).exterior; k = round(L_.length / 2.7)
        for i in range(k): p = L_.interpolate(i / k, normalized=True); i % 9 < 7 and fan(p.x, p.y, H - D_, 2, 1.8)
    else:
        a0 = math.atan2(ring[1][1] - ring[0][1], ring[1][0] - ring[0][0]); q = rect(c.x, c.y, 19, 17, a0); slab('az_roof', q, H - D_, H - .3, (.50, .51, .52), False); ca, sa = math.cos(a0), math.sin(a0)
        for i in range(5):
            for j in range(4): u, v = -7.2 + i * 3.6, -5.8 + j * 3.8; fan(c.x + ca * u - sa * v, c.y + sa * u + ca * v, H - .3, 2.4, 1.7, a0)
        L_ = g.buffer(-5.6, join_style=2).exterior; k = round(L_.length / 2.7)
        for i in range(k): p = L_.interpolate(i / k, normalized=True); i % 8 < 6 and fan(p.x, p.y, H - D_, 2, 1.8, a0)
    if pad: cap('az_paint', circ(pad[0], pad[1], 3.6, 24), H - .47, True, (.86, .86, .85)); cap('az_paint', circ(pad[0], pad[1], 3.0, 24), H - .45, True, (.72, .72, .72)); [bx('az_paint', pad[0] + x, pad[1] + z, w, d, H - .45, H - .43, 0, (.86, .86, .85)) for x, z, w, d in ((-1, 0, .4, 2.8), (1, 0, .4, 2.8), (0, 0, 1.6, .4))]
def letters(a, b, y0, y1, row, C=W, out=.35, rows=16, m='az_name'):   # (words on a wall that goes a to b in a ring's order; the row of the sheet of names)
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / math.dist(a, b); n = np.array((d[1], -d[0])) * out; quadw(m, tuple(a + n), tuple(b + n), y0, y1, 1, 0, 1 - (row + 1) / rows, 1 - row / rows, C)
F = {k: v[0] for k, v in A['feet'].items()}
cx_, cz_, cr_ = MU['round']; TR = circ(cx_, cz_, cr_, 88); tower(TR, 187, .13, 3, True, (cx_, cz_))
tr = pos([tuple(max(MU['triangle'], key=lambda p: p[0] * k[0] + p[1] * k[1])) for k in ((0, -1), (1, 2), (-1, 0))]); tower(tr, 169, .47, 4, pad=tuple(np.mean(tr, 0)))
q4 = pos([(1695.7, 354.3), (1728.2, 335.4), (1747.1, 367.8), (1714.6, 386.7)]); tower(q4, 154, .81, 3)
def side(r, i): return np.array(r[i], float), np.array(r[(i + 1) % len(r)], float)
def oncrown(r, i, t0, t1, H, row, C, h=4.6, y=-1.0): a, b = side(r, i); letters(a + (b - a) * t0, a + (b - a) * t1, H + y - h, H + y, row, C)
for i in range(4):
    a, b = side(q4, i); n = (b - a) / math.dist(a, b)
    if n[0] < -.5 and n[1] > 0 or n[1] < -.5 and abs(n[0]) < .6 or n[1] > .5: oncrown(q4, i, .22, .82, 154, 0, (.72, .05, .04))
for i in range(3): oncrown(tr, i, .03, .27, 169, 1, WHITE, 3.6, -1.4); oncrown(tr, i, .74, .97, 169, 1, WHITE, 3.6, -1.4)
for a, b, t in ((*side(q4, 1), .33), (*side(q4, 3), .5)):              # (the square tower's own door: a white portal, dark glass)
    d = (b - a) / math.dist(a, b); n = np.array((d[1], -d[0])); p = a + (b - a) * t; an = math.atan2(d[1], d[0])
    bx('az_panel', *(p + n * .5), 11, 1.6, 0, 4.4, an, WHITE); f = lambda u, v: tuple(p + d * u + n * v); quadw('az_shop', f(-4.6, 1.34), f(4.6, 1.34), .1, 3.5, 0, 9.2, 0, 4.4); bx('az_panel', *(p + n * 2.4), 12, 4, 4.4, 4.75, an, WHITE, True)
# ======== the towers round it: their own outlines and heights (OSM), one of three kinds of front
At.o = 'AZF_round'
KIND = ['az_glassB', 'az_band', 'az_glassD', 'az_band', 'az_glassB']
def block(m, ring, y0, y1, seed, w=1.5):
    ring = list(Polygon(ring).buffer(0).simplify(.3).exterior.coords[:-1]); facade(m, ring, y0, y1, seed, 0, w); cap('az_roof', ring, y1 - .02); g = Polygon(ring); return g
def face(r, *d):                                                   # (the side of an outline that looks most toward d)
    r = pos(r); return max(zip(r, r[1:] + [r[0]]), key=lambda e: ((e[1][1] - e[0][1]) * d[0] - (e[1][0] - e[0][0]) * d[1]) / max(1, math.dist(*e)) * min(1, math.dist(*e) / 12))
def sign(r, d, t0, t1, y0, y1, row, C=W, out=.4): a, b = map(np.array, face(r, *d)); letters(a + (b - a) * t0, a + (b - a) * t1, y0, y1, row, C, out)
def blades(o, h, w=2.4, C=(.86, .85, .82)):                         # (white upright blades at the corners, standing a little over the roof)
    r = pos(o)
    for a, b in zip(r, r[1:] + [r[0]]):
        l = math.dist(a, b)
        if l < 7: continue
        a, b = np.array(a), np.array(b); d = (b - a) / l; an = math.atan2(d[1], d[0]); n = np.array((d[1], -d[0]))
        for u in (w / 2, l - w / 2): q = a + d * u + n * .25; bx('az_panel', *q, w, .9, 0, h + 4, an, C)
def shown(i, t):                                                   # (the towers in the user's four photographs of December 2026: shapes, heights and fronts measured there)
    o = pos(t['o']); g = Polygon(o); sd = (i * .137) % 1; hs = {9: 208, 7: 183, 8: 182, 5: 166, 6: 119, 35: 94}[i]; solids.append([[list(p) for p in o], hs, 0])
    if i == 9:                                                     # two glass boxes, the upper one pushed out over a dark slit
        block('az_glassD', o, 0, 131, sd); wall('az_paint', scale(o, -1.6), 131, 134, DARK); up = shapely.affinity.translate(g.buffer(.6, join_style=2), 2.4, .6); up = list(up.exterior.coords[:-1]); cap('az_paint', up, 134, False, DARK); block('az_blue', up, 134, hs, .31); wall('az_panel', scale(up, -1), hs - .1, hs + 1.6, (.3, .33, .36)); sign(up, (0, 1), .52, .90, 197.5, 204.5, 8, W); sign(up, (1, 0), .08, .62, 199, 204, 8, W); sign(up, (-1, 0), .3, .8, 198.5, 204.5, 8, W)
    elif i in (7, 8): block('tw_balc', o, 0, hs, sd, 6.4); blades(o, hs); slab('az_panel', g.buffer(-3, join_style=2), hs, hs + 5, (.8, .79, .76), False)
    elif i == 5:                                                   # dark glass; on its two eastern sides screens of close upright fins, in patches
        block('az_glassD', o, 0, hs, sd); rr = __import__('random').Random(5)
        for a, b in zip(o, o[1:] + [o[0]]):
            a, b = np.array(a), np.array(b); l = math.dist(a, b); d = (b - a) / l; n = np.array((d[1], -d[0])); sc_ = 0 if n[0] < -.3 and n[1] > -.5 else 1; y = 6; m = 4
            while y < hs - 8:
                h = rr.choice((11.4, 15.2, 19)); h = min(h, hs - 3 - y)
                for j in range(m):
                    if rr.random() < (.86 if sc_ else .10): q0, q1 = a + d * (l * j / m) + n * (.35 + .25 * rr.random()), a + d * (l * (j + 1) / m - .3) + n * .5; v = rr.choice((.62, .78, .92, 1.0)); quadw('az_screen', tuple(q0), tuple(q1), y, y + h - .4, 0, l / m / 3.2, 0, 1, (v, v, v * 1.02))
                y += h
        sign(o, (-.4, 1), .06, .55, hs - 8, hs - 3, 9, W); sign(o, (1, .5), .5, .94, hs - 7, hs - 3, 9, W)
    elif i == 6: block('tw_grey', o, 0, 84, sd, 2.2); up = list(shapely.affinity.translate(g.buffer(.3, join_style=2), 2.6, 1.4).exterior.coords[:-1]); cap('az_paint', up, 84.4, False, DARK); block('tw_grey', up, 84.4, hs, .4, 2.2); sign(up, (0, 1), .1, .6, hs - 7, hs - 3, 10, W)
    else: block('tw_fin', o, 0, hs, sd, 2.4); sign(o, (-1, 1), .1, .7, hs - 8, hs - 4, 11, W)
for i, t in enumerate(A['tw']):
    if i in (9, 7, 8, 5, 6, 35): shown(i, t); continue
    o = t['o']; c = Polygon(o).centroid; big = Polygon(o).area; k = KIND[i % 5]
    if t['h'] > 250 or big > 1500: k = 'az_glassB' if i % 2 else 'az_glassD'
    if (t['h'] in (165, 153)): k = 'az_glassD'
    if i == 34: k = 'az_blue'
    if i in (36, 37): k = 'tw_balc'
    if i in (34, 31, 32): wall('az_rim', scale(o, .25), t['h'] - 1.6, t['h'] + .5)          # (the lit edge of its roof)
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
# ======== the Spiral, in construction (photographs of 27.7.2026 and 26.9.2026, carried on at the pace of the year before to December 2026: the core at
# about 308 m, floors to 246, the skin of silver fins to about 195, its edge climbing round the tower as open steps; the lowest floors bare)
At.o = 'AZF_spiral'; sc = Polygon(F['מגדל הספירלה']).centroid; X, Z = sc.x, sc.y; FL = 3.85; NF = 64; NC = 80; NA = 72; SK0 = 8; SKT = 50
def step(i, k): t = (k / NA + .10) % 1; return i > 18 + 34 * t                    # (above the climbing edge the floors stand back)
def fr(i, k=0): return (30.5 + (1.6 if i % 2 else 0) - .22 * i if i < SK0 else 27.6) - (1.9 if step(i, k) else 0)
def ring(i, d=0): return [(X + (fr(i, k) + d) * math.cos(2 * math.pi * k / NA), Z + (fr(i, k) + d) * math.sin(2 * math.pi * k / NA)) for k in range(NA)]
def clad(i, k): return SK0 <= i < SKT - (6 if (k // 6) % 3 == 0 else 0) and not 34 <= k < 38          # (the hoist's strip on the west stays open)
for i in range(1, NF + 1):
    y = i * FL; r = ring(i); vis = i < SK0 + 1 or i >= SKT - 8
    if vis: wall('az_concRaw', r, y - .62, y, (1, 1, 1)); cap('az_paint', r, y - .62, False, (.25, .285, .34))       # (the slabs' undersides: grey in the shade, 10.3.2025)
    if i == NF or i < 9: cap('az_concRaw', r, y, True, (.7, .69, .67))
    elif not vis:                                                  # (only the strip by the hoist)
        for k in range(33, 38): a, b = r[k], r[k + 1]; quadw('az_concRaw', a, b, y - .42, y, 0, 2.4, 0, .42, (1, .99, .95))
    if i < NF and vis:
        for k in range(18):
            a = 2 * math.pi * (k + .5) / 18; rr = fr(i, round((k + .5) * 4)) - 1.7; q = circ(X + rr * math.cos(a), Z + rr * math.sin(a), .62, 8); wall('az_concRaw', q, y, y + FL - .5, (.95, .96, .98))
        if i >= SKT: [beam('az_paint', (a[0], y + 1.05, a[1]), (b[0], y + 1.05, b[1]), .07, YEL) for a, b in zip(r[::3], r[3::3] + r[:1])]
for k in range(18): a = 2 * math.pi * (k + .5) / 18; wall('az_concRaw', circ(X + 27.5 * math.cos(a), Z + 27.5 * math.sin(a), .75, 8), 0, FL, (.95, .96, .98))
for i in range(SK0, SKT):
    p, q = ring(i, .25), ring(i, .25)
    for k in range(NA):
        if not clad(i, k): continue
        j = (k + 1) % NA; rk = fr(i, k) + .25; P0 = (X + rk * math.cos(2 * math.pi * k / NA), Z + rk * math.sin(2 * math.pi * k / NA)); P1 = (X + rk * math.cos(2 * math.pi * (k + 1) / NA), Z + rk * math.sin(2 * math.pi * (k + 1) / NA)); T = NC * FL
        N_ = [(math.cos(2 * math.pi * e / NA), 0, math.sin(2 * math.pi * e / NA)) for e in (k, k + 1)]
        poly('az_fin', [(P1[0], i * FL, P1[1]), (P0[0], i * FL, P0[1]), (P0[0], (i + 1) * FL, P0[1]), (P1[0], (i + 1) * FL, P1[1])], [((k + 1) * 2, T - i * FL), (k * 2, T - i * FL), (k * 2, T - (i + 1) * FL), ((k + 1) * 2, T - (i + 1) * FL)], (0, .6, 0), [N_[1], N_[0], N_[0], N_[1]])
        if not step(i, k) and step(i + 1, k):                      # (the open step: a ledge with its slab's edge and rail)
            f = lambda r_, e, y: (X + r_ * math.cos(2 * math.pi * e / NA), y, Z + r_ * math.sin(2 * math.pi * e / NA)); y = (i + 1) * FL
            for r0, r1, y0, y1 in ((25.4, 29.4, y - .4, y), (25.4, 28.6, y + FL - .4, y + FL)):
                poly('az_concRaw', [f(r0, k, y1), f(r0, k + 1, y1), f(r1, k + 1, y1), f(r1, k, y1)], [(0, 0), (2, 0), (2, 3), (0, 3)], (.72, .70, .66)); poly('az_concRaw', [f(r0, k, y0), f(r0, k + 1, y0), f(r1, k + 1, y0), f(r1, k, y0)][::-1], [(0, 0), (2, 0), (2, 3), (0, 3)], (.45, .44, .42))
                poly('az_concRaw', [f(r1, k + 1, y0), f(r1, k, y0), f(r1, k, y1), f(r1, k + 1, y1)], [(2, 0), (0, 0), (0, .4), (2, .4)], (.9, .87, .82))
            beam('az_paint', f(29.3, k, y + 1.05), f(29.3, k + 1, y + 1.05), .07, YEL)
for k in range(NA): wall('az_rim', [ring(SKT - 1, .55)[k], ring(SKT - 1, .55)[(k + 1) % NA]][::-1], SKT * FL - 3.2, SKT * FL - .3, closed=False) if 6 < k < 34 or k > 40 else None      # (a white band round the skin's top, lit)
for k in range(14):                                                # (its name, thrown on the fins by night: a word round the south side)
    f = lambda e: (X + 28.6 * math.cos(e), Z + 28.6 * math.sin(e)); a0, a1 = [math.pi / 2 - .15 - .62 + 1.24 * j / 14 for j in (k, k + 1)]; a, b = f(a0), f(a1); (a, b) = (a, b) if (b[1] - a[1]) * math.cos(a0) - (b[0] - a[0]) * math.sin(a0) > 0 else (b, a); fl_ = a == f(a0); u0, u1 = 1 - k / 14, 1 - (k + 1) / 14
    quadw('az_name', a, b, 75, 91, u0 if fl_ else u1, u1 if fl_ else u0, 0, 1 / 16, W)
core = rect(X, Z, 27, 24, .25)
for x_, z_ in rect(X, Z, 27.6, 24.6, .25): beam('az_rim', (x_, NC * FL - 34, z_), (x_, NC * FL - 9, z_), .7)      # (the work lights up the core's corners)
wall('az_core', core, SKT * FL - 30, NC * FL, (1, .99, .96)); wall('az_core', core, 0, SK0 * FL + 4, (1, .99, .96)); solids.append([[list(p) for p in core], 308, 0]); cap('az_concRaw', core, NC * FL)
wall('az_net', scale(core, 2.2), NC * FL - 7, NC * FL + 5); wall('az_net', scale(core, 1.9), NC * FL - 7, NC * FL + 5, inside=True); slab('az_paint', Polygon(scale(core, 2.4)).difference(Polygon(core)), NC * FL - 7.3, NC * FL - 6.9, DARK)
for y in (0, 3): slab('az_paint', Polygon(scale(core, 2.1)).difference(Polygon(scale(core, .2))), NC * FL + y, NC * FL + y + .2, STEEL)
r = ring(NF, .9); wall('az_scr', r, (NF - 3) * FL - .5, NF * FL + 3.4); wall('az_scr', ring(NF, .7), (NF - 3) * FL - .5, NF * FL + 3.4, inside=True)
hx, hz = X - 28.8, Z + 1                                            # (the hoist outside: its mast, two orange cars, ties)
lattice('az_paint', (hx, 0, hz), (hx, NF * FL + 6, hz), 1.6, .14, (.70, .20, .06), 3)
for y in (62, 171): bx('az_paint', hx - 1.7, hz, 1.7, 3.6, y, y + 3, 0, (.72, .19, .05), True)
for i in range(3, NF, 6): beam('az_paint', (hx, i * FL, hz), (hx + 4, i * FL, hz), .14, STEEL)
def crane(x, z, y0, h, yaw, jib, lift, C=RED):                     # a luffing crane: its mast, slewing deck and cab, the jib up at an angle, the counterweight, ropes
    lattice('az_paint', (x, y0, z), (x, y0 + h, z), 2, .2, C, 2.6); c, s = math.cos(yaw), math.sin(yaw); T = y0 + h; at = lambda a, y: (x + c * a, T + y, z + s * a)
    bx('az_paint', x, z, 10, 2.4, T, T + .8, yaw, WHITE, True); bx('az_paint', x - c * 5, z - s * 5, 2.6, 2.4, T - 1.4, T + 2.2, yaw, (.3, .3, .3), True); bx('az_paint', x + c * 2.4 - s * 1.7, z + s * 2.4 + c * 1.7, 2, 1.4, T + .8, T + 2.9, yaw, WHITE)
    e = at(3 + jib * math.cos(lift), 1 + jib * math.sin(lift)); n = 7
    for i in range(n): p, q = [np.array(at(3, 1)) * (1 - k / n) + np.array(e) * (k / n) for k in (i, i + 1)]; lattice('az_paint', p, q, 1.5 - .1 * i, .15, C if i % 2 else WHITE, 2.4)
    top = at(-2, 9); beam('az_paint', at(1, .8), top, .3, C); beam('az_paint', at(-4.5, .8), top, .3, C); beam('az_paint', top, e, .09, DARK); beam('az_paint', top, at(-5, 1), .09, DARK); beam('az_paint', e, (e[0], max(y0 - 10, e[1] - 38), e[2]), .07, DARK); bx('az_paint', e[0], e[2], .8, .8, max(y0 - 10, e[1] - 39), max(y0 - 10, e[1] - 38), 0, YEL, True)
crane(X - 7, Z - 5, NC * FL - 6, 20, 2.5, 34, 1.1); crane(X + 8, Z + 5, NC * FL - 6, 26, -.6, 34, 1.2); crane(X + 22, Z + 31, 0, 52, .9, 30, .8, (.72, .36, .04))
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
wall('az_paint', hoard.exterior.coords[:-1], 0, 2.6, (.035, .036, .04)); wall('az_paint', hoard.exterior.coords[:-1], 0, 2.6, (.6, .62, .62), inside=True); solids.append([[list(p) for p in hoard.exterior.coords[:-1]], 2.6, 0]); cap('az_dirt', hoard, .03)
hr = pos(hoard.exterior.coords[:-1])                               # (the black fence with the tower's name, 10.3.2025)
for i in range(0, len(hr) - 2, 4):
    if 9 < math.dist(hr[i], hr[i + 2]) < 14: letters(hr[i], hr[i + 2], .55, 2.0, 7, (1, .82, .16) if i % 8 else W, .75)
for i in range(9): a = i * .71; x, z = X + 35 * math.cos(a), Z + 35 * math.sin(a); (hoard.contains(Point(x, z)) and bx('az_paint', x, z, 6, 2.4, 0, 2.6 * (1 + i % 2), a + 1.57, [(.85, .85, .83), (.12, .25, .5), (.75, .4, .08)][i % 3]))
# ======== the mall (outline: the municipality; heights and fronts: photographs of 2022-2026, see AZRIELI2_LOG.md; the roof: the municipality's picture of
# 2023, OR() undoes its lean). Pale panels in eight bands with dark joints, over an open ground floor on round columns; no two sides alike:
# the glass box and the round screen at Begin and Kaplan, the hollow front with the bicycles, shops along Begin, a drop-off under a white disc on the east
near(1660, 390); M_ = Polygon(MU['mall']).buffer(0); T3 = [Polygon(TR), Polygon(tr), Polygon(q4)]; U3 = unary_union(T3); HM = 19.6; GF = 4.6; BH = 1.95; TOP = GF + 8 * BH
OR = lambda x, z: (x, z + (480 - z) * .017); PXR = lambda i, j: OR(1545 + i * .14706, 200 + j * .14706); PXG = lambda i, j: (1545 + i * .14706, 200 + j * .14706)
gbox = [(1596.3, 435.9), (1604.8, 421.2), (1618.6, 429.1), (1610.1, 443.8)]; GB = Polygon(gbox); prism = [(1709.6, 290.5), (1722.1, 299.2), (1709.6, 306.4)]
body = M_.difference(unary_union([GB.buffer(.05, join_style=2), Polygon(prism).buffer(.02, join_style=2)])); body = max(body.geoms, key=lambda g: g.area) if body.geom_type[0] == 'M' else body
low = M_.union(U3.buffer(.05)).buffer(.02).buffer(-3.2, join_style=2).difference(U3).difference(GB); LOW = [g for g in getattr(low, 'geoms', [low]) if g.area > 12]; low = unary_union(LOW)
def nrm(a, b): d = (np.array(b, float) - np.array(a, float)); d /= np.linalg.norm(d); return np.array((d[1], -d[0]))
off = lambda p, n, d: (p[0] + n[0] * d, p[1] + n[1] * d)
def zone(x, z):                                                     # (which front this piece of the edge is)
    if z > 439 and x < 1618.5: return 'led'
    if x < 1611 and 405 < z < 424: return 'prow'
    if z > 444 and x < 1645: return 'south'
    if 386 < z < 408 and x < 1642: return 'flank'
    if x < 1664 and z < 350: return 'begin'
    if z < 251: return 'north'
    if x > 1713 and z < 345: return 'east'
    if x > 1716 and z > 390: return 'bowl'
    return 'gate'
C_ = (.93, .92, .885); r = pos(list(body.exterior.coords[:-1])); s = 0; EDGE = []
r = [p for i, p in enumerate(r) if math.dist(p, r[i - 1]) > .02]
for a, b in zip(r, r[1:] + [r[0]]):
    l = math.dist(a, b); m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); zz = zone(m.x, m.y)
    if l < .05 or U3.buffer(.5).contains(m) or sbox(1694, 340, 1718, 388).contains(m) or GB.buffer(.3).contains(m) or Polygon(prism).buffer(.3).contains(m): s += l; continue
    n = nrm(a, b); EDGE.append((a, b, zz)); y0 = 0 if zz == 'flank' else 6.2 if zz == 'led' else GF; k0 = 3 if zz == 'prow' else 0       # (at Begin the lowest panel is one tall plain sheet: 12.3.2026)
    if zz != 'led':
        for k in range(-3 if y0 == 0 else k0, 8):                    # (a band: it leans out a little at its foot; the joint under it is dark and deep)
            yb = GF if k0 and k == k0 else max(y0, GF + k * BH); yt = GF + (k + 1) * BH - .22
            if yt < .3: continue
            P = [(*off(b, n, .10),), (*off(a, n, .10),)]; quadw('az_clad', P[1], P[0], yb, yt, s, s + l, 0, yt - yb, C_); quadw('az_joint', a, b, yt, yt + .22, s, s + l, 0, .22); poly('az_paint', [(P[0][0], yt, P[0][1]), (P[1][0], yt, P[1][1]), (a[0], yt, a[1]), (b[0], yt, b[1])][::-1], [(0, 0)] * 4, (.5, .49, .46)); poly('az_paint', [(P[0][0], yb, P[0][1]), (P[1][0], yb, P[1][1]), (a[0], yb, a[1]), (b[0], yb, b[1])], [(0, 0)] * 4, (.3, .29, .27))
    quadw('az_glass', off(a, n, -.1), off(b, n, -.1), TOP, TOP + 1.15, s, s + l, 0, 1.1); quadw('az_glass', off(b, n, -.1), off(a, n, -.1), TOP, TOP + 1.15, s, s + l, 0, 1.1); beam('az_paint', (*off(a, n, -.1)[:1], TOP + 1.17, off(a, n, -.1)[1]), (off(b, n, -.1)[0], TOP + 1.17, off(b, n, -.1)[1]), .06, STEEL)
    quadw('az_panel', off(b, n, -.45), off(a, n, -.45), HM, TOP, 0, l, 0, .6, (.7, .69, .66)); poly('az_panel', [(b[0], TOP, b[1]), (a[0], TOP, a[1]), (*off(a, n, -.45)[:1], TOP, off(a, n, -.45)[1]), (off(b, n, -.45)[0], TOP, off(b, n, -.45)[1])], [(0, 0)] * 4, (.85, .84, .81))
    s += l
cap('az_soff', body, GF, False, (.52, .57, .66))
for q, q0 in [(q, g) for g in LOW for q in [g.exterior] + list(g.interiors)]:                     # (the ground floor behind the columns: shop fronts, dark glass, bare wall)
    rr = pos(q.coords[:-1]); rr = rr if q is q0.exterior else rr[::-1]; s = 0
    for a, b in zip(rr, rr[1:] + [rr[0]]):
        l = math.dist(a, b); m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if l < .05: continue
        if U3.distance(m) < .3: s += l; continue
        zz = zone(m.x, m.y); mt = 'az_conc' if zz == 'flank' or zz == 'south' and m.x > 1630 else 'az_shop'
        quadw(mt, a, b, 0, GF, s, s + l, 0, 5.6 if mt == 'az_shop' else GF, W if mt == 'az_shop' else (.7, .68, .64)); s += l
solids += [[[list(p) for p in g.exterior.coords[:-1]], HM, 0] for g in LOW]
ce = M_.union(U3).buffer(-.95).exterior; k = round(ce.length / 8.2)
for i in range(k):
    p = ce.interpolate(i / k, normalized=True)
    if M_.contains(p) and U3.distance(p) > 1.4 and GB.distance(p) > .6 and zone(p.x, p.y) not in ('flank',) and M_.exterior.distance(p) < 1.2: wall('az_panel', circ(p.x, p.y, .42, 12), 0, GF, (.88, .87, .84)); lines.append(['post', p.x, p.y, .45])
# (the glass box, 24.5 m, to the pavement; its frame; the prism of yellow glass on the east with its stair)
def glassbox(r, y1, st, C, m='az_glass', hs=3.5, inside=True):
    r = pos(r); wall(m, r, .1, y1); cap(m, r, y1); inside and wall(m, scale(r, -.35), .1, y1 - .1, inside=True); L_ = Polygon(r).exterior
    for i in range(round(L_.length / st)): p = L_.interpolate(i / round(L_.length / st), normalized=True); beam('az_paint', (p.x, 0, p.y), (p.x, y1 + .1, p.y), .13, C)
    y = .15
    while y < y1 + .2: [beam('az_paint', (a[0], y, a[1]), (b[0], y, b[1]), .13 if y < y1 - .5 else .24, C) for a, b in zip(r, r[1:] + r[:1])]; y += hs
FRM = (.60, .64, .64); glassbox(gbox, 24.5, 2.45, FRM); solids.append([[list(p) for p in gbox], 24.5, 0]); gin = scale(gbox, -2.6)
for y in (4.6, 9.4, 14.2, 19): slab('az_panel', scale(gbox, -.5), y - .35, y, (.72, .71, .68)); [bx('az_lamp', x, z, 2.2, .3, y - .42, y - .36, .5, W, True) for x, z in [(1603.5 + i * 3, 428 + i * 1.7 + j * 5) for i in range(3) for j in (0, 1)]] if y > 5 else 0
wall('az_shop', gin, 0, 4.2)
wall('az_yel', pos(scale(prism, -1.4)), 0, 21.6); glassbox(prism, 22, 2.6, FRM, inside=False); solids.append([[list(p) for p in prism], 22, 0])
# (the round screen on the corner: 26 m by 11.6, a dark back, the open hall under it)
arc = [np.array(a) for a, b, z in EDGE if z == 'led'] + [np.array([b for a, b, z in EDGE if z == 'led'][-1])]; al = LineString(arc); al = LineString([al.interpolate(i / 26, normalized=True) for i in range(27)]); pp = [np.array(p) for p in al.coords]; tot = al.length; s = 0; ns = [nrm(a, b) for a, b in zip(pp, pp[1:])]; ns = [ns[0]] + [(u + v) / np.linalg.norm(u + v) for u, v in zip(ns, ns[1:])] + [ns[-1]]
for i, (a, b) in enumerate(zip(pp, pp[1:])):
    l = math.dist(a, b); f = lambda p, k, d: off(p, ns[k], d); u0, u1 = 1 - s / tot, 1 - (s + l) / tot; quadw('az_led', f(a, i, .6), f(b, i + 1, .6), 5.0, 18.4, u0, u1, 0, 1); s += l
    for y0, y1 in ((4.6, 5.0), (18.4, 18.9)): quadw('az_paint', f(a, i, .7), f(b, i + 1, .7), y0, y1, 0, 1, 0, 1, (.20, .20, .21))
    for y, up in ((18.9, 1), (4.6, 0)): P = [(f(b, i + 1, .7)[0], y, f(b, i + 1, .7)[1]), (f(a, i, .7)[0], y, f(a, i, .7)[1]), (f(a, i, -1)[0], y, f(a, i, -1)[1]), (f(b, i + 1, -1)[0], y, f(b, i + 1, -1)[1])]; poly('az_paint', P if up else P[::-1], [(0, 0)] * 4, (.75, .74, .72))
    quadw('az_panel', a, b, 18.9, TOP, 0, l, 0, 1.3, (.8, .79, .76))
# (words on the walls: made-up names; the mall's own name and the station's are real place names)
def onwall(z, t0, t1, y0, y1, row, C=W, m='az_name', pick=None, rows=16):
    E = [(a, b) for a, b, k in EDGE if k == z and math.dist(a, b) > 4]; E = [e for e in E if not pick or pick(e)]; a, b = max(E, key=lambda e: math.dist(*e)); a, b = np.array(a), np.array(b); letters(a + (b - a) * t0, a + (b - a) * t1, y0, y1, row, C, .3, rows, m)
onwall('begin', .30, .50, 14.6, 17.6, 3, (.17, .18, .19)); onwall('begin', .54, .70, 11.0, 13.4, 4, (.62, .10, .06)); onwall('begin', .30, .42, 8.2, 10.2, 5, (.10, .25, .45)); onwall('begin', .73, .90, 8.4, 10.6, 6, (.10, .10, .11))
onwall('gate', .06, .40, 12.4, 15.8, 2, W); onwall('gate', .50, .80, 15.2, 18.4, 12, (.10, .22, .95)); onwall('gate', .56, .80, 10.6, 14.0, 13, W); onwall('gate', .83, .99, 10.8, 13.6, 14, (.95, .07, .05))
for z_ in ('gate', 'begin'):                                       # (the user's photographs: a row of globe lamps along the roof's edge)
    a, b = max([(a, b) for a, b, k in EDGE if k == z_], key=lambda e: math.dist(*e)); a, b = np.array(a), np.array(b); n_ = int(math.dist(a, b) / 6); w_ = (b - a) / math.dist(a, b); w_ = np.array((-w_[1], w_[0]))
    c_ = a + (b - a) * .5; w_ = w_ if M_.contains(Point(*(c_ + w_))) else -w_
    for i in range(n_): q = a + (b - a) * (i + .5) / n_ + w_ * .8; beam('az_paint', (q[0], HM, q[1]), (q[0], HM + 2.6, q[1]), .08, STEEL); wall('az_lamp', circ(q[0], q[1], .30, 8), HM + 2.6, HM + 3.1, W); cap('az_lamp', circ(q[0], q[1], .30, 8), HM + 3.1, True, W)
onwall('bowl', .1, .9, 6.6, 9.4, 2, (.95, .95, .94), pick=lambda e: e[0][0] > 1724 and min(e[0][1], e[1][1]) < 392.9)
def screen(a, b, y0, y1): letters(a, b, y0, y1, 0, W, .55, 1, 'az_led'); a, b = np.array(a, float), np.array(b, float); d = (b - a) / math.dist(a, b); n = np.array((d[1], -d[0])); an = math.atan2(d[1], d[0]); bx('az_paint', *((a + b) / 2 + n * .3), math.dist(a, b) + .5, .44, y0 - .25, y1 + .25, an, (.12, .12, .13), True)
e_ = [(a, b) for a, b, k in EDGE if k == 'east' and max(a[1], b[1]) < 296 and math.dist(a, b) > 20][0]; a, b = np.array(e_[0]), np.array(e_[1]); screen(a + (b - a) * .30, a + (b - a) * .80, 7.0, 18.6)
e_ = [(a, b) for a, b, k in EDGE if k == 'bowl' and 1744 < (a[0] + b[0]) / 2 < 1746.5 and math.dist(a, b) > 6]; e_ and screen(*[off(p, nrm(*e_[0]), .1) for p in e_[0]], 5.4, 18.2)
# (doors: glass leaves in a white frame, set in the ground floor)
def door(p, n, w, row=None):
    p, n = np.array(p, float), np.array(n, float) / np.linalg.norm(n); t = np.array((n[1], -n[0])); g_ = min(LOW, key=lambda g: g.distance(Point(p))).exterior; q = g_.interpolate(g_.project(Point(p))); p = np.array((q.x, q.y)); an = math.atan2(t[1], t[0]); f = lambda u, v: p + t * u + n * v
    bx('az_paint', *f(0, .25), w + .8, .5, 3.1, 4.3, an, WHITE, True); [bx('az_paint', *f(sg * (w / 2 + .2), .25), .4, .5, 0, 3.1, an, WHITE) for sg in (-1, 1)]; k = round(w / 1.25)
    for i in range(k + 1): e = f(-w / 2 + w * i / k, .3); beam('az_paint', (e[0], 0, e[1]), (e[0], 3.1, e[1]), .08, STEEL)
    a, b = (f(w / 2, .02), f(-w / 2, .02)); a, b = (a, b) if np.dot(nrm(a, b), n) > 0 else (b, a); quadw('az_shop', tuple(a + n * .08), tuple(b + n * .08), .05, 3.1, 0, w, 0, 5)
    if row is not None: quadw('az_sign', tuple(a + n * .52), tuple(b + n * .52), 3.2, 4.2, .5 + w / 14, .5 - w / 14, 1 - (row + 1) / 4, 1 - row / 4)
    bx('az_paint', *f(0, 1.6), w, 2.2, .012, .03, an, (.10, .10, .11))
for p, n, w, k in (((1612, 449), (-.8, .6), 10, 0), ((1611, 414), (-1, 0), 7.5, None), ((1665.7, 276), (-1, 0), 7.5, 0), ((1688, 248), (0, -1), 7.5, 0), ((1711.3, 322), (1, 0), 10, 0), ((1711.3, 268), (1, 0), 6, 1), ((1705, 424.5), (-.49, .87), 10, 0), ((1729, 427.5), (.7, .7), 6, 2)): door(p, n, w, k)
# (the roof: gardens, the white ring, shades, stars, the dome in its ring of triangles, the court, the bowl)
roof = body.difference(U3.buffer(.05)); dome = PXR(975, 1262); ringc = PXR(968, 452); bowl = PXR(1205, 1400); court = PXR(581, 1387); inn = roof.buffer(-.5)
terr = inn.intersection(Polygon([PXR(*p) for p in ((400, 1370), (700, 1260), (860, 1240), (880, 1440), (640, 1700), (480, 1790), (380, 1650))])); se = inn.intersection(sbox(1682, 386, 1760, 445)).difference(terr); nor = inn.difference(terr).difference(se); dm = Point(dome).buffer(19.4, 24)
beds = [Polygon([PXR(*p) for p in q]) for q in (((812, 345), (890, 345), (880, 400), (850, 470), (812, 470)), ((812, 480), (838, 480), (850, 560), (868, 600), (866, 780), (812, 740)), ((1000, 330), (1060, 330), (1120, 350), (1145, 460), (1090, 450), (1040, 370)), ((1100, 480), (1145, 480), (1145, 570), (1100, 600)), ((1090, 700), (1145, 700), (1145, 830), (1090, 800)), ((812, 800), (840, 800), (838, 890), (812, 890)))]
gbelt = Polygon([PXR(*p) for p in ((560, 1330), (650, 1285), (800, 1275), (850, 1310), (840, 1350), (720, 1370), (650, 1420), (640, 1330))]); bd = unary_union(beds + [gbelt.difference(Polygon(rect(*court, 17.6, 15.6, -.27)))]).intersection(inn).difference(dm.buffer(.5)).difference(U3.buffer(1))
cap('az_pave', nor.difference(bd).difference(dm), HM, True, (.98, .84, .70)); cap('az_pave', terr.difference(bd).difference(dm).difference(Polygon(rect(*court, 16, 14, -.27))), HM, True, (.95, .92, .85)); bw = Point(bowl).buffer(1, 24); bw = shapely.affinity.scale(bw, 17, 13.5); cap('az_lawn', se.difference(dm).difference(bw), HM); cap('az_lawn', inn.intersection(sbox(1674, 330, 1700, 372)).difference(dm).difference(bd), HM + .02)
RT = []; At_ = None
for g in getattr(bd, 'geoms', [bd]):
    if g.area < 3: continue
    slab('az_panel', g, HM, HM + .55, (.78, .72, .62), False, mt='az_dirt'); n = int(g.area / 2.1); x0, z0, x1, z1 = g.bounds
    for _ in range(n * 2):
        x, z = R.uniform(x0, x1), R.uniform(z0, z1)
        if not g.buffer(-.4).contains(Point(x, z)): continue
        a = R.random() * 3; k = .8 + R.random() * .9
        for e in (a, a + 1.57): c, s_ = math.cos(e) * k * .8, math.sin(e) * k * .8; poly('az_green', [(x - c, HM + .5, z - s_), (x + c, HM + .5, z + s_), (x + c, HM + .5 + k, z + s_), (x - c, HM + .5 + k, z - s_)], [(0, 0), (1, 0), (1, 1), (0, 1)], (.35 + .25 * k,) * 3)
        if R.random() < .16 and all(math.dist((x, z), t[:2]) > 3.6 for t in RT): RT.append([round(x, 1), round(z, 1), R.choice((0, 0, 2)), HM + .4, round(R.uniform(.38, .55), 2)])
hedge = [q for z in ('led', 'prow', 'south', 'flank') for a, b, k in EDGE if k == z for q in (a, b)]       # (greenery behind the glass rail, along the corner)
for a, b, k in EDGE:
    if k not in ('led', 'south', 'flank'): continue
    l = math.dist(a, b); n = nrm(a, b); d = (np.array(b) - np.array(a)) / l
    for i in range(max(1, round(l / .8))):
        p = off(np.array(a) + d * (i + .5) * .8, n, -1.5 - R.random() * .5); h = (2.1 if k == 'led' else 1.4) + R.random() * 1.4
        for e in (R.random() * 3, R.random() * 3 + 1.5): c, s_ = math.cos(e) * 1.1, math.sin(e) * 1.1; poly('az_green', [(p[0] - c, HM, p[1] - s_), (p[0] + c, HM, p[1] + s_), (p[0] + c, HM + h, p[1] + s_), (p[0] - c, HM + h, p[1] - s_)], [(0, 0), (1, 0), (1, 1), (0, 1)], (.5,) * 3)
        if R.random() < (.5 if k == 'led' else .18) and all(math.dist(p, t[:2]) > (2.2 if k == 'led' else 3) for t in RT): RT.append([round(p[0], 1), round(p[1], 1), 0, HM, round(R.uniform(.34, .46), 2)])
def torus(m, c, r, y, rt, h, C, n=56, k=8, wob=0):
    P = lambda i, j: (c[0] + (r + rt * math.cos(2 * math.pi * j / k)) * math.cos(2 * math.pi * i / n), y + h * math.sin(2 * math.pi * j / k) + wob * math.sin(2 * math.pi * i / n + .6), c[1] + (r + rt * math.cos(2 * math.pi * j / k)) * math.sin(2 * math.pi * i / n))
    for i in range(n):
        for j in range(k): poly(m, [P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)], [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)], C, None)
torus('az_paint', ringc, 13.7, HM + 5.2, 2.2, .55, (.90, .91, .92)); wall('az_win', circ(*ringc, 12.4, 40), HM, HM + 5.1); cap('az_roof', circ(*ringc, 12.4, 40), HM + 4.4, True, PLANT); wall('az_panel', circ(*ringc, 12.0, 40), HM + 4.4, HM + 5.4, WHITE, inside=True); bx('az_panel', ringc[0], ringc[1], 7, 11, HM + 4.4, HM + 6.6, 0, (.62, .55, .47))
for i in range(12): a = i / 12 * 6.283; beam('az_paint', (ringc[0] + 11.6 * math.cos(a), HM + 5.3, ringc[1] + 11.6 * math.sin(a)), (ringc[0] + 6 * math.cos(a), HM + 5.3, ringc[1] + 6 * math.sin(a)), .28, WHITE); beam('az_paint', (ringc[0] + 14.6 * math.cos(a), HM, ringc[1] + 14.6 * math.sin(a)), (ringc[0] + 14.6 * math.cos(a), HM + 4.8, ringc[1] + 14.6 * math.sin(a)), .2, WHITE)
[fan(ringc[0] + 6 + (i % 2) * 2.6, ringc[1] - 5 + i // 2 * 2.8, HM + 4.4, 2.2) for i in range(8)]
def sail(x0, z0, x1, z1, C, nx, nz):                                # (stretched cloth on thin poles, sagging between them)
    P = lambda i, j: (x0 + (x1 - x0) * i / nx, HM + 4.3 - .55 * math.sin(math.pi * (i / nx)) * .8 + .45 * abs(math.cos(math.pi * j / 2)), z0 + (z1 - z0) * j / nz)
    for i in range(nx):
        for j in range(nz): q = [P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)]; poly('az_paint', q, [(0, 0)] * 4, C); poly('az_paint', [(x, y - .05, z) for x, y, z in q][::-1], [(0, 0)] * 4, tuple(v * .8 for v in C))
    for j in range(0, nz + 1, 2):
        for i in (0, nx): p = P(i, j); beam('az_paint', (p[0], HM, p[2]), p, .1, WHITE)
(xa, za), (xb, zb), (xc, zc), (xd, zd) = PXR(872, 648), PXR(920, 1008), PXR(872, 575), PXR(1010, 646); sail(xa, za, xb, zb, (.80, .80, .80), 3, 12); sail(xc, zc, xd, zd, (.80, .80, .80), 6, 3); (xa, za), (xb, zb) = PXR(1012, 575), PXR(1085, 868); sail(xa, za, xb, zb, (.72, .63, .50), 4, 10)
for j in (705, 830, 955, 1080):                                     # (six-pointed glass stars over the hall, in a green ring)
    c = PXR(970, j); wall('az_panel', circ(*c, 5.6, 24), HM, HM + .7, (.5, .55, .42)); cap('az_lawn', circ(*c, 5.6, 24), HM + .7, True, (.7, .8, .6)); pts = [(c[0] + (4.7 if i % 2 == 0 else 2.7) * math.cos(i * math.pi / 6), c[1] + (4.7 if i % 2 == 0 else 2.7) * math.sin(i * math.pi / 6)) for i in range(12)]
    for a, b in zip(pts, pts[1:] + pts[:1]): poly('az_glass', [(b[0], HM + .8, b[1]), (a[0], HM + .8, a[1]), (c[0], HM + 2.1, c[1])], [(1, 0), (0, 0), (.5, 1)]); beam('az_paint', (a[0], HM + .8, a[1]), (c[0], HM + 2.1, c[1]), .1, WHITE); beam('az_paint', (a[0], HM + .8, a[1]), (b[0], HM + .8, b[1]), .14, WHITE)
slab('az_panel', Polygon(circ(*dome, 19.4, 64)).difference(Polygon(circ(*dome, 13.2, 48))).difference(U3.buffer(.05)), HM, HM + 1.5, (.88, .85, .78), False)
for i in range(22):                                                 # (the ring's white triangles over dark glass)
    a0, a1, a2 = [2 * math.pi * (i + k) / 22 for k in (.1, .5, .9)]; f = lambda r_, a, y: (dome[0] + r_ * math.cos(a), HM + y, dome[1] + r_ * math.sin(a))
    if U3.buffer(1).contains(Point(f(17, a1, 0)[0], f(17, a1, 0)[2])): continue
    poly('az_dark', [f(18.6, a0, 1.53), f(15, a1, 1.53), f(18.6, a2, 1.53)], [(0, 0)] * 3) if False else poly('az_paint', [f(18.6, a2, 1.54), f(15, a1, 1.54), f(18.6, a0, 1.54)][::-1], [(0, 0)] * 3, (.10, .11, .12))
nd = 32
for j in range(8):
    t0, t1 = j / 8 * 1.5, (j + 1) / 8 * 1.5; q = lambda t, i: (dome[0] + 13.2 * math.cos(t) * math.cos(2 * math.pi * i / nd), HM + 1.5 + 5.4 * math.sin(t), dome[1] + 13.2 * math.cos(t) * math.sin(2 * math.pi * i / nd))
    for i in range(nd): poly('az_dome', [q(t0, i + 1), q(t0, i), q(t1, i), q(t1, i + 1)], [(i + 1, j), (i, j), (i, j + 1), (i + 1, j + 1)]); beam('az_paint', q(t0, i), q(t0, i + 1), .1, (.62, .66, .68)); (j < 5 or i % 2 == 0) and beam('az_paint', q(t0, i), q(t1, i), .1, (.62, .66, .68))
cap('az_paint', circ(*dome, 1.1, 16), HM + 6.92, True, (.62, .66, .68))
q_ = rect(*court, 16, 14, -.27); ca, sa = math.cos(-.27), math.sin(-.27); cf = lambda u, v: (court[0] + ca * u - sa * v, court[1] + sa * u + ca * v)        # (the ball court)
cap('az_paint', q_, HM + .03, True, (.05, .22, .46)); cap('az_paint', [cf(*p) for p in ((-7.6, -2.4), (-2, -2.4), (-2, 2.4), (-7.6, 2.4))], HM + .05, True, (.60, .10, .08)); cap('az_paint', circ(*cf(5.4, 0), 2.6, 20), HM + .05, True, (.62, .20, .14))
for u0, v0, u1, v1 in ((-7.6, -6.6, 7.6, -6.6), (-7.6, 6.6, 7.6, 6.6), (-7.6, -6.6, -7.6, 6.6), (7.6, -6.6, 7.6, 6.6), (-2, -2.4, -2, 2.4)): a, b = cf(u0, v0), cf(u1, v1); beam('az_paint', (a[0], HM + .05, a[1]), (b[0], HM + .05, b[1]), .1, WHITE, .02)
for u, v in [(-8 + i * 2.67, sg * 7) for i in range(7) for sg in (-1, 1)] + [(sg * 8, -7 + i * 2.8) for i in range(1, 5) for sg in (-1, 1)]: a = cf(u, v); beam('az_paint', (a[0], HM, a[1]), (a[0], HM + 4, a[1]), .09, (.12, .13, .14))
for y in (1.2, 2.6, 4): [beam('az_paint', (a[0], HM + y, a[1]), (b[0], HM + y, b[1]), .06, (.12, .13, .14)) for a, b in zip(q_, q_[1:] + q_[:1])]
for u in (-7, 7): a = cf(u, 0); beam('az_paint', (a[0], HM, a[1]), (a[0], HM + 3.4, a[1]), .16, DARK); bx('az_paint', *a, .1, 1.8, HM + 2.8, HM + 3.9, -.27, WHITE, True)
for i in range(6):                                                  # (the open-air bowl: six curved steps down to a stage, a white shell round it)
    k0, k1 = 1 - i * .1, 1 - (i + 1) * .1; g = shapely.affinity.scale(Point(bowl).buffer(1, 24), 17 * k0, 13.5 * k0).difference(shapely.affinity.scale(Point(bowl).buffer(1, 24), 17 * k1, 13.5 * k1)); slab('az_panel', g.intersection(inn), HM, HM + 2.7 - i * .45, (.70, .68, .64) if i % 2 else (.78, .76, .72), False)
cap('az_paint', shapely.affinity.scale(Point(bowl).buffer(1, 24), 6.9, 5.5), HM + .1, True, (.42, .40, .38))
for t in np.linspace(.2, 2.6, 13): f = lambda t, k, y: (bowl[0] + 17 * k * math.cos(t + 2.6), HM + y, bowl[1] + 13.5 * k * math.sin(t + 2.6)); d = .2; poly('az_paint', [f(t, 1.0, 2.7), f(t + d, 1.0, 2.7), f(t + d, .84, 5.6), f(t, .84, 5.6)], [(0, 0)] * 4, (.80, .79, .77)); poly('az_paint', [f(t, 1.0, 2.7), f(t + d, 1.0, 2.7), f(t + d, .84, 5.6), f(t, .84, 5.6)][::-1], [(0, 0)] * 4, (.86, .85, .83))
c = PXR(478, 1400); cap('az_paint', circ(*c, 3.7, 24), HM + .03, True, (.40, .37, .34)); bx('az_paint', *c, 2.6, 2, HM, HM + 2.5, .3, (.55, .40, .24)); c = PXR(468, 1680); cap('az_paint', circ(*c, 4, 24), HM + .03, True, (.38, .36, .34)); c = PXR(548, 1692); bx('az_paint', *c, 5.6, 2.3, HM + .4, HM + 2.7, -.5, (.80, .56, .06), True)
for i in range(16):                                                 # (tables and seats about the terrace)
    x, z = PXR(500 + R.random() * 110, 1510 + R.random() * 190)
    if inn.buffer(-2.5).contains(Point(x, z)) and U3.distance(Point(x, z)) > 1.5: cap('az_paint', circ(x, z, .5, 10), HM + .74, True, [(.75, .5, .1), (.6, .6, .58), (.35, .25, .18)][i % 3]); beam('az_paint', (x, HM, z), (x, HM + .74, z), .1, DARK); [bx('az_paint', x + .85 * math.cos(e), z + .85 * math.sin(e), .42, .42, HM, HM + .45, e, [(.7, .45, .1), (.3, .32, .34)][i % 2]) for e in (0, 2.1, 4.2)]
# ---- on the ground round it, by the same picture (2023) and the photographs of the street
near(1660, 390)
def shelter(x, z, an, C=(.80, .81, .80)):                           # (a bus shelter: a roof on posts, glass behind, a bench, a lit panel)
    ca, sa = math.cos(an), math.sin(an); f = lambda u, v: (x + ca * u - sa * v, z + sa * u + ca * v); bx('az_paint', x, z, 6.2, 2, 2.55, 2.72, an, C, True)
    for u in (-2.8, 0, 2.8): p = f(u, .8); bx('az_paint', *p, .09, .09, 0, 2.55, an, STEEL)
    a, b = f(-2.9, .85), f(1.6, .85); quadw('az_glass', a, b, .25, 2.3, 0, 4, 0, 2); quadw('az_glass', b, a, .25, 2.3, 0, 4, 0, 2); bx('az_paint', *f(-.8, .45), 3, .42, .42, .5, an, (.34, .22, .13), True); [bx('az_paint', *f(u, .45), .08, .36, 0, .42, an, STEEL) for u in (-2, .4)]
    p = f(2.55, .1); bx('az_paint', *p, .16, 1.3, .3, 2.2, an, (.14, .15, .16), True); lines.append(['wall', *f(-2.9, .85), *f(2.9, .85), 0, 2.4])
SH = [(537, 800, 0), (460, 1015, 0), (407, 1148, 0), (367, 1275, 0), (687, 370, 0), (721, 290, 0)]
for i, j, _ in SH: x, z = PXG(i, j); shelter(x, z, math.atan2(-160, 62) + math.pi)
for i, j in ((675, 1815), (775, 1833)): x, z = PXG(i, j); shelter(x, z, .11 + math.pi, (.30, .48, .50))
for q in (((440, 1080), (482, 1080), (470, 1160), (440, 1255), (422, 1250)), ((690, 480), (715, 425), (748, 450), (735, 520), (705, 560), (685, 540)), ((590, 745), (610, 705), (645, 700), (630, 768), (590, 768))): g = Polygon([PXG(*p) for p in q]); cap('az_paint', g, .03, True, (.20, .24, .25)); [cap('az_paint', g.intersection(sbox(g.bounds[0], z, g.bounds[2], z + .09)), .04, True, (.50, .52, .52)) for z in np.arange(g.bounds[1], g.bounds[3], .8)]
def hedge_(P, h=1.5, fence=True):
    for a, b in zip(P, P[1:]):
        a, b = np.array(a), np.array(b); l = math.dist(a, b); d = (b - a) / l; lines.append(['wall', *a, *b, 0, 2])
        for i in range(max(1, round(l / .7))):
            p = a + d * (i + .5) * .7; k = h * (.85 + R.random() * .4)
            for e in (R.random() * 3, R.random() * 3 + 1.5): c, s_ = math.cos(e) * .9, math.sin(e) * .9; poly('az_green', [(p[0] - c, 0, p[1] - s_), (p[0] + c, 0, p[1] + s_), (p[0] + c, k, p[1] + s_), (p[0] - c, k, p[1] - s_)], [(0, 0), (1, 0), (1, 1), (0, 1)], (.55,) * 3)
        if fence:
            for i in range(round(l / 2.4) + 1): p = a + d * min(l, i * 2.4); beam('az_paint', (p[0], 0, p[1]), (p[0], 1.9, p[1]), .06, DARK)
            [beam('az_paint', (a[0], y, a[1]), (b[0], y, b[1]), .04, DARK) for y in (.2, 1.0, 1.85)]
hedge_([PXG(*p) for p in ((520, 1085), (490, 1130), (468, 1190), (462, 1250), (470, 1300), (488, 1340))], 1.7); hedge_([PXG(*p) for p in ((612, 1722), (618, 1748), (650, 1772), (720, 1790), (795, 1812), (808, 1775))], 1.3)
yard = Polygon([PXG(*p) for p in ((525, 1090), (495, 1130), (474, 1190), (468, 1250), (476, 1300), (492, 1335), (640, 1270), (560, 1200))]).difference(U3.buffer(.1)).difference(M_); cap('az_asph', yard, .035); yard2 = Polygon([PXG(*p) for p in ((650, 1690), (620, 1730), (655, 1765), (800, 1805), (840, 1790))]).difference(U3.buffer(.1)).difference(M_); cap('az_asph', yard2, .035)
for i in range(4):
    for j in range(5): x, z = PXG(530 + i * 18 - j * 0 + j * 8, 1228 - i * 6 + j * 17); yard.buffer(-.8).contains(Point(x, z)) and fan(x, z, .04, 2, 2.1, -.3)
GT = []                                                             # (the south-east square: round stone seats with a tree in each, the garden round the small pavilion)
for i, j, r_ in ((1115, 1612, 2.7), (1165, 1648, 2.7), (1278, 1588, 3), (1227, 1627, 2.5), (1275, 1660, 2.7), (1113, 1675, 2.7)):
    x, z = PXG(i, j); wall('az_panel', circ(x, z, r_, 24), 0, .48, (.72, .70, .66)); slab('az_panel', Polygon(circ(x, z, r_, 24)).difference(Polygon(circ(x, z, r_ - .55, 24))), .47, .48, (.80, .78, .74), False); cap('az_dirt', circ(x, z, r_ - .5, 20), .40); GT.append([round(x, 1), round(z, 1), 0, .4, .5]); solids.append([[list(p) for p in circ(x, z, r_, 8)], .48, 0])
x, z = PXG(1168, 1707); wall('az_panel', circ(x, z, 2.8, 24), 0, .6, WHITE); cap('az_paint', circ(x, z, 2.8, 24), .6, True, (.55, .60, .62))
x, z = PXG(1190, 1788); pv = shapely.affinity.scale(Point(x, z).buffer(1, 20), 7, 3.8); wall('az_glass', pv.exterior.coords[:-1], 0, 3); wall('az_shop', scale(pv.exterior.coords[:-1], -.5), 0, 3); slab('az_paint', shapely.affinity.scale(pv, 1.12, 1.18), 3, 3.35, WHITE); solids.append([[list(p) for p in pv.exterior.coords[:-1:3]], 3.3, 0])
for i, j, k in ((1175, 1860, .75), (1210, 1875, .6), (1280, 1850, .85), (1262, 1872, .7), (1245, 1770, .75), (1110, 1795, .5), (1122, 1822, .5)): x, z = PXG(i, j); GT.append([round(x, 1), round(z, 1), 0, 0, k])
hedge_([PXG(*p) for p in ((1090, 1800), (1100, 1770), (1140, 1768))], .9, False); hedge_([PXG(*p) for p in ((1150, 1840), (1165, 1880), (1210, 1900), (1290, 1885))], .8, False)
for i, j in ((548, 1770), (600, 1778), (650, 1786), (590, 1795), (712, 1822), (745, 1838), (822, 1845), (850, 1850), (880, 1856), (518, 870), (476, 960), (490, 942), (433, 1080), (428, 1112), (396, 1180), (385, 1210), (352, 1330), (349, 1355), (330, 1420), (1100, 1880), (1140, 1890), (1185, 1935)): x, z = PXG(i, j); GT.append([round(x, 1), round(z, 1), 2, 0, .33])
BIG = [[1868, 398, 0, -1.5, 2.1], [1872, 410, 0, -1.8, 2.5], [1866, 420, 0, -1.6, 2.2], [1870, 432, 0, -1.8, 2.5], [1865, 443, 0, -1.6, 2.1], [1869, 455, 0, -1.7, 2.3]]      # (the big trees on the Ayalon's east bank)
# (the crossing by HaShalom as it was read from the aerial picture: tools/tlv/survey; its own trees, lamps, lights and poles)
SVA = Polygon(json.load(open(ROOT + '/tools/tlv/survey/hashalom.json'))['area']); SVT = json.load(open(ROOT + '/tools/tlv/survey/things/hashalom.json')); SVB = SVA.buffer(12)
GT = [t for t in GT if not (t[2] == 0 and any(math.dist(t[:2], u[:2]) < 5 for u in SVT['tree']))] + [[x, z, k, 0, s] for x, z, k, s in SVT['tree']]
fc_ = {'z': (0., -1.), 'x': (.94, .34), '-x': (-.94, -.34), 'ne': (.6, -.8)}; A['sg'] = [[x, z, *fc_[k], 'x' if 'x' in k else 'z'] for x, z, k in SVT['signal']]; A['pm'] = SVT['palm']; A['sva'] = [[list(p) for p in SVA.exterior.coords[:-1]]]
rd_ = Polygon(json.load(open(ROOT + '/tools/tlv/survey/hashalom.json'))['road']).exterior; A['lp'] = [[x, z, round(math.atan2((q := rd_.interpolate(rd_.project(Point(x, z)))).x - x, q.y - z), 2)] for x, z, _ in SVT['lamp']]
A['ay'] = [[2598, 180, 640], [2804, -100, 240], [2890, -490, -90], [2902, -575, -140]]                        # (the northbound carriageway's left lane is the buses', between these z: the user's day photograph from the HaShalom bridge; the others: the municipality's aerial of 2026)
A['trees'] = [t for t in A['trees'] if not SVB.contains(Point(t[:2]))]
A['rt'] = RT + GT + BIG; A['trees'] = [t for t in A['trees'] if not (1555 < t[0] < 1775 and 205 < t[1] < 478)]       # (the trees of the roof and round the Center, each in its own place; none strewn there)
json.dump(A, open(ROOT + '/city/assets/tlv/az.json.txt', 'w'), ensure_ascii=False, separators=(',', ':'))
def bench(x, z, an): bx('az_paint', x, z, 1.9, .5, .40, .47, an, (.36, .22, .12), True); ca, sa = math.cos(an), math.sin(an); bx('az_paint', x - sa * .27, z + ca * .27, 1.9, .06, .55, .9, an, (.36, .22, .12), True); [bx('az_paint', x + ca * u, z + sa * u, .07, .5, 0, .42, an, DARK) for u in (-.75, .75)]
def bin_(x, z): bx('az_paint', x, z, .55, .45, 0, 1.05, .3, (.33, .20, .12)); bx('az_paint', x, z, .6, .5, 1.05, 1.12, .3, DARK, True)
for x, z, an in ((1597, 449, 2.3), (1601, 455.5, 2.4), (1592, 412, 1.9), (1595, 404, 1.9), (1611, 463, 2.9), (1703, 455, .3), (1696, 430, 2.6), (1700, 432.5, 2.6)): bench(x, z, an)
for x, z in ((1594, 446), (1593.5, 408), (1614, 464.5), (1699, 457), (1716, 330)): bin_(x, z)
x, z = 1598.5, 446.5; [beam('az_paint', (x + u, 0, z + v), (x + u, 2.4, z + v), .09, WHITE) for u in (-1.6, 1.6) for v in (-1.6, 1.6)]; [poly('az_paint', [(x + a[0] * 1.8, 2.4, z + a[1] * 1.8), (x + b[0] * 1.8, 2.4, z + b[1] * 1.8), (x, 3.3, z)][::k], [(0, 0)] * 3, (.88, .88, .87)) for k in (1, -1) for a, b in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), ((1, -1), (1, 1), (-1, 1), (-1, -1)))]       # (the white kiosk at the main doors)
for i in range(9): x, z = 1609.5 + .3 * i, 451 + i * .75; beam('az_paint', (x - .4, 0, z), (x - .4, .8, z), .05, STEEL); beam('az_paint', (x + .4, 0, z), (x + .4, .8, z), .05, STEEL); beam('az_paint', (x - .4, .8, z), (x + .4, .8, z), .05, STEEL)          # (stands for bicycles under the screen)
def ring_(cx, cz, s): b = __import__('base64').b64decode(s); v = np.frombuffer(b, '<i2').astype(int).reshape(-1, 2).cumsum(0); return [(cx + x / 100, cz + z / 100) for x, z in v]
KB = KB0 = json.load(open(ROOT + '/city/assets/tlv/azr.json.txt')); ZX_ = KB['zq']; KB = KB['kerb']; nb = 0
PV_ = STRtree(PVL := [g.buffer(-.12) for k in ('walk', 'isw', 'flush') for cx, cz, Q in KB0[k] for q in Q for g in [Polygon(ring_(cx, cz, q[0]), [ring_(cx, cz, h) for h in q[1:]]).buffer(0)] if 1640 < cx < 1860 and 420 < cz < 640])      # (what is paved there: nothing stands on the asphalt)
def HSC(p):                                                        # (and at the two ends of the crossings by the HaShalom junction, on the pavement's side of the kerb: the user's photographs)
    if not any(PVL[i].contains(p) for i in PV_.query(p)): return False
    for z in ZX_:
        if not (1700 < z[0] < 1760 and 485 < z[1] < 540): continue
        u = (p.x - z[0]) * z[2] + (p.y - z[1]) * z[3]; v = (p.x - z[0]) * -z[3] + (p.y - z[1]) * z[2]
        if abs(u) < z[6] / 2 + 3 and (z[5] + .1 < v < z[5] + 1.8 or z[4] - 1.8 < v < z[4] - .1): return True
    return False      # (steel bollards along the corner's kerb, 0.7 m in: 18.7.2023, 21.3.2025)
for k_, *c in KB:
    P_ = [(c[0] / 100, c[1] / 100)]
    for i in range(2, len(c) - 1, 2): P_.append((P_[-1][0] + c[i] / 100, P_[-1][1] + c[i + 1] / 100))
    if not any(1575 < x < 1650 and 415 < z < 480 or 1700 < x < 1790 and 485 < z < 560 for x, z in P_): continue
    l_ = LineString(P_)
    for sg in (1, -1):
        o_ = l_.offset_curve(.7 * sg)
        for g in getattr(o_, 'geoms', [o_]):
            for t in np.arange(.8, g.length - .8, 1.9):
                p = g.interpolate(t)
                if 1578 < p.x < 1645 and 418 < p.y < 478 and M_.distance(p) < l_.interpolate(l_.project(p)).distance(M_) and M_.distance(p) < 22 or HSC(p): wall('az_paint', circ(p.x, p.y, .08, 8), 0, .82, (.62, .63, .64)); wall('az_paint', circ(p.x, p.y, .085, 8), .62, .72, (.95, .74, .06)); cap('az_paint', circ(p.x, p.y, .08, 8), .82, True, (.7, .7, .7)); lines.append(['post', p.x, p.y, .1]); nb += 1
print('bollards', nb); drv = Polygon([PXG(*p) for p in ((1162, 350), (1222, 362), (1256, 640), (1330, 700), (1440, 655), (1520, 600), (1558, 565), (1588, 600), (1520, 740), (1480, 800), (1440, 828), (1395, 760), (1250, 748), (1168, 706))]).buffer(1).difference(M_.buffer(.4)).difference(Point(PXG(1497, 668)).buffer(1.4)); cap('az_asph', drv, .034)
isl_ = Polygon([PXG(*p) for p in ((1262, 715), (1300, 722), (1380, 750), (1330, 775), (1270, 760))]); slab('az_conc', isl_, 0, .16, (.8, .79, .76), False, mt='az_dirt')
# (the east side: the drop-off under a white disc hung on a mast, the car park's mouth)
x, z = PXG(1497, 668); wall('az_paint', circ(x, z, .35, 10), 0, 6.4, WHITE); n = 20; f = lambda a, r_, y: (x + r_ * math.cos(a), y, z + r_ * math.sin(a))
for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; poly('az_paint', [f(b, .4, 4.5), f(a, .4, 4.5), f(a, 5.4, 5.7), f(b, 5.4, 5.7)], [(0, 0)] * 4, (.86, .86, .85)); poly('az_paint', [f(b, .4, 5.4), f(a, .4, 5.4), f(a, 5.4, 5.85), f(b, 5.4, 5.85)][::-1], [(0, 0)] * 4, (.30, .42, .62)); poly('az_paint', [f(b, 5.4, 5.7), f(a, 5.4, 5.7), f(a, 5.4, 5.85), f(b, 5.4, 5.85)], [(0, 0)] * 4, WHITE)
for i in range(6): a = i * math.pi / 3; beam('az_paint', (x, 8.6, z), f(a, 4.6, 5.8), .12, WHITE)
beam('az_paint', (x, 6, z), (x, 8.7, z), .3, WHITE); lines.append(['post', x, z, .5])
quadw('az_dark', (1714.62, 282), (1714.62, 274), 0, 3.4, 0, 8, 0, 3.4); bx('az_paint', 1715.6, 278, 2.4, 9.4, 3.5, 4.5, 0, (.78, .77, .74), True); quadw('az_sign', (1716.85, 282), (1716.85, 274), 3.5, 4.5, 0, 1, .5, .75) if False else letters((1716.8, 274), (1716.8, 282), 3.5, 4.5, 1, W, .05, 4, 'az_sign')
w_ = F['wing']                                                      # (north of it, the building site's yard: white tents and sheds, as in the picture of 2023)
for x, z, w, d, a, C in ((1674, 219, 9, 7, .45, WHITE), (1684, 224, 8, 7, .05, (.50, .52, .54)), (1669, 231, 6, 8, .5, WHITE), (1677, 233, 4.5, 9, 0, (.80, .78, .72)), (1691, 235, 5, 8, 0, WHITE), (1698, 232, 4.5, 8, -.2, WHITE), (1692, 219, 14, 5, .15, (.75, .74, .71))):
    x, z = OR(x, z); r_ = rect(x, z, w, d, a); wall('az_paint', r_, 0, 2.7, C); [poly('az_paint', [(b[0], 2.7, b[1]), (a_[0], 2.7, a_[1]), (x, 4.1, z)], [(0, 0)] * 3, C) for a_, b in zip(pos(r_), pos(r_)[1:] + pos(r_)[:1])]; solids.append([[list(p) for p in r_], 3, 0])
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
YB = 6.4; near(1620, 280); p, q = np.array((1586., 262.)), np.array((1662.4, 305.)); deckway(p, q, YB, YB, 4.2, (.40, .41, .42)); d = (q - p) / np.linalg.norm(q - p); m = np.array((-d[1], d[0])); L = np.linalg.norm(q - p)
def rib(t, k=0): u = min(1, t / .80); c = p + d * L * .76 * t - m * (2.3 + 5.6 * math.sin(math.pi * t ** .8)); return (c[0], YB - .2 + (10.5 + k) * math.sin(math.pi * t ** .8), c[1])      # (one white arch leaning out to the north, highest near Begin's west side, a rung to the deck every 2 m: orthophoto of 2023)
N_ = 30
for i in range(N_):
    a, b = i / N_, (i + 1) / N_; beam('az_paint', rib(a), rib(b), .55, WHITE)
    if i: c = p + d * L * .76 * a + m * 2.2; beam('az_paint', rib(a), (c[0], YB - .15, c[1]), .13, WHITE)
wall('az_panel', circ(1658, 285.6, 1.7, 20), 0, YB + 4.2, WHITE); cap('az_paint', circ(1658, 285.6, 1.9, 20), YB + 4.2, True, WHITE); solids.append([rect(1658, 285.6, 3, 3), 10, 0]); deckway((1649.5, 297.2), (1656.2, 286.8), YB, YB, 2.2, (.40, .41, .42))      # (the lift, the small deck to it, a winding stair)
for i in range(38): a = i * .33 + 1; c0 = (1652.2 + 1.7 * math.cos(a), 283.4 + 1.7 * math.sin(a)); bx('az_paint', *c0, 1.6, .5, i * YB / 38, i * YB / 38 + .1, a, (.55, .55, .54), True); i % 2 or beam('az_paint', (1652.2 + 2.5 * math.cos(a), i * YB / 38, 283.4 + 2.5 * math.sin(a)), (1652.2 + 2.5 * math.cos(a), i * YB / 38 + 1, 283.4 + 2.5 * math.sin(a)), .05, STEEL)
wall('az_paint', circ(1652.2, 283.4, .18, 8), 0, YB + 1, WHITE)
stairs((1586, 262), (1571.5, 254), YB, .1, 3); bx('az_conc', 1587, 262.6, 1.6, 4.4, 0, YB - .4, .5, (.8, .8, .78)); lines.append(['wall', 1586.2, 261, 1587.8, 264, 0, YB - .6]); bx('az_panel', 1591, 270, 3.4, 3.4, 0, YB + 4, .5, WHITE); solids.append([rect(1591, 270, 3.4, 3.4, .5), 10, 0])
near(1760, 440); st = np.array((1768., 446.)); deckway((1741.6, 416.8), st, YB, YB, 4.2); stairs((1768, 446), (1789.5, 468.5), YB, .02, 4)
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
st_ = rv.buffer(-.05)      # (the river fills its channel from wall to wall: photographs of 30.11.2024 and 10.3.2025)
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
for r in json.load(open(ROOT + '/tools/tlv/az_gaps.json')):             # (the ramps' sides nothing closed: found in the game itself, tools/test/az_gaps.js)
    s = 0
    for a, b in zip(r, r[1:]):
        near(a[0], a[1])
        if a[3] < a[2]: para(a[:2], b[:2], a[2], b[2], .85, s % 60, y0=min(a[3], b[3]) - .1); lines.append(['wall', a[0], a[1], b[0], b[1], min(a[2], b[2]) - 1, max(a[2], b[2]) + 2.5])
        else: lines.append(['wall', a[0], a[1], b[0], b[1], min(a[2], b[2]) - .5, max(a[2], b[2]) + 2.5])
        s += math.dist(a[:2], b[:2])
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
RL_ = [(LineString([p[:2] for p in q['p']]), q) for q in RP]          # (an underpass's open ramps: concrete between the ways down and out to the walls, at their height)
for c_ in A['cut']:
    g = Polygon(c_).buffer(.15, join_style=2); L_ = [(l, q) for l, q in RL_ if l.intersects(g)]
    if not L_: continue
    def low_(x, z):
        l, q = min(L_, key=lambda v: v[0].distance(Point(x, z)) - v[1]['w'] / 2); s = l.project(Point(x, z)); P = q['p']; t = 0
        for a, b in zip(P, P[1:]):
            d = math.dist(a[:2], b[:2])
            if t + d >= s: return min(-.09, a[2] + (b[2] - a[2]) * (s - t) / max(d, 1e-6) - .07)
            t += d
        return min(-.09, P[-1][2] - .07)
    l0 = max(L_, key=lambda v: v[0].intersection(g).length)[0]; c0 = np.array(l0.coords[0]); d0 = np.array(l0.coords[-1]) - c0; d0 /= np.linalg.norm(d0); n0 = np.array((-d0[1], d0[0])); V_ = [((np.array(p) - c0) @ d0, (np.array(p) - c0) @ n0) for p in g.exterior.coords]
    for i in range(int(min(v[0] for v in V_) // 4), int(max(v[0] for v in V_) // 4) + 1):
        for j in range(int(min(v[1] for v in V_) // 1.6), int(max(v[1] for v in V_) // 1.6) + 1):
            h = Polygon([tuple(c0 + d0 * u * 4 + n0 * v * 1.6) for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]).intersection(g)
            for h in getattr(h, 'geoms', [h]):
                if h.geom_type != 'Polygon' or h.area < .02: continue
                near(0, h.centroid.y)
                for t in shapely.constrained_delaunay_triangles(h).geoms: r = pos(t.exterior.coords[:-1])[::-1]; poly('az_conc', [(x, low_(x, z), z) for x, z in r], [((np.array(p) - c0) @ n0 / 4, (np.array(p) - c0) @ d0 / 4) for p in r], (.66, .655, .63))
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
    lo = g.buffer(1.8, join_style=2); zs = np.linspace(z0 - 5, z1 + 5, 27); row = []
    for z in zs:
        zc = min(max(z, z0 + 2.5), z1 - 2.5); t = lo.intersection(LineString([(1700, zc), (1900, zc)])); row.append((t.bounds[0], t.bounds[2], z))
    if nme == 'station0':                                            # (the user's photographs: one arch along the tracks, 20 m up in its middle; ribbed grey metal over a deck of open steel, lit violet by night)
        yo = lambda i: 4.8 + 13.8 * max(0, math.sin(math.pi * i / (len(row) - 1))) ** .9; TH = 1.5; M_ = 6
        for i in range(len(row) - 1):
            (a0, a1, za), (b0, b1, zb) = row[i], row[i + 1]; ya, yb = yo(i), yo(i + 1)
            for k in range(3):
                e, f = k / 3, (k + 1) / 3; L_ = lambda p, q, t: p + (q - p) * t; za_, zb_, y_, w_ = L_(za, zb, e), L_(za, zb, f), L_(ya, yb, e), L_(ya, yb, f); v = .9 if k % 2 else .8
                poly('az_canopy', [(L_(a0, b0, e), y_, za_), (L_(a0, b0, f), w_, zb_), (L_(a1, b1, f), w_, zb_), (L_(a1, b1, e), y_, za_)], [(0, 0), (0, 1), (1, 1), (1, 0)], (v, v, v))
                for x0_, x1_, sg in ((L_(a0, b0, e), L_(a0, b0, f), -1), (L_(a1, b1, e), L_(a1, b1, f), 1)): P = [(x0_, y_ - TH, za_), (x1_, w_ - TH, zb_), (x1_, w_ + .15, zb_), (x0_, y_ + .15, za_)]; poly('az_paint', P if sg < 0 else P[::-1], [(0, 0)] * 4, (.40 * v, .41 * v, .40 * v))
            poly('az_vio', [(a0, ya - .15, za), (b0, yb - .15, zb), (b1, yb - .15, zb), (a1, ya - .15, za)][::-1], [(0, 0)] * 4, (.30, .29, .27))
            for j in range(M_ + 1): xa, xb = a0 + (a1 - a0) * j / M_, b0 + (b1 - b0) * j / M_; beam('az_vio', (xa, ya - TH, za), (xb, yb - TH, zb), .16, (.52, .50, .46)); beam('az_vio', (xa, ya - TH, za), (xb, yb - .2, zb), .1, (.52, .50, .46))
            beam('az_vio', (a0, ya - TH, za), (a1, ya - TH, za), .2, (.52, .50, .46))
            for j in range(M_): beam('az_vio', (a0 + (a1 - a0) * j / M_, ya - TH, za), (b0 + (b1 - b0) * (j + 1) / M_, yb - TH, zb), .09, (.5, .48, .44))
            if i in (3, 8, 13, 18, 23): [beam('az_vio', (x_, 0, za), (x_ + d_, ya - TH, za + e_), .4, (.6, .6, .58)) for x_ in (a0 + 1.4, a1 - 1.4) for d_, e_ in ((0, -2.4), (0, 2.4))]
        for x_ in (row[5][0] - 1.2, row[5][1] + 1.2):                # (the two white masts, 31 m, their stays)
            lattice('az_vio', (x_, 0, z0 + 9), (x_, 28, z0 + 9), 1.9, .2, (.88, .88, .87), 2.4); beam('az_vio', (x_, 28, z0 + 9), (x_, 31.5, z0 + 9), .12, WHITE)
            for i in (9, 13, 17): beam('az_paint', (x_, 27.5, z0 + 9), (x_, yo(i), row[i][2]), .06, (.7, .7, .7))
    else:                                                            # (the southern hall: a flat cream roof over a strip of windows, 6.10.2025)
        g_ = g.buffer(1.8, join_style=2); slab('az_panel', g_, 5.6, 6.7, (.88, .84, .74)); cap('az_roof', g_.buffer(-.1), 6.73, True, (.50, .53, .49))      # (from above: grey-green sheet, the municipality's picture of 2026)
        slab('az_paint', g.buffer(-1.0, join_style=2), 4.6, 5.6, (.75, .72, .64), False, False)
    for i, x in enumerate((-4, 4)): bx('az_paint', c.x + x, c.y, 2.6, 1.1, 0, 1.25, 1.57, (.30, .33, .36))       # (the ticket gates' block, a board)
    bx('az_paint', c.x, c.y - 4, 5, .3, 2.7, 3.9, 0, DARK, True); quadw('az_sign', (c.x + 2.4, c.y - 3.84), (c.x - 2.4, c.y - 3.84), 2.8, 3.8, 0, 1, .25, .5) if False else None
    for s_ in (z0, z1): quadw('az_sign', (c.x + 5, s_ + (1.75 if s_ == z1 else -1.75)), (c.x - 5, s_ + (1.75 if s_ == z1 else -1.75)), 4.7, 6.3, 0, 1, .25, .5) if s_ == z1 else quadw('az_sign', (c.x - 5, s_ - 1.75), (c.x + 5, s_ - 1.75), 4.7, 6.3, 0, 1, .25, .5)
    for z in np.arange(z0 + 4, z1 - 2, 12): bx('az_conc', c.x, z, 1, 1.6, YT, -1.45, 0, (.78, .77, .74)) if not rz.buffer(-1).contains(Point(c.x, z)) else None
# ---- by the HaShalom crossing: the shelters, poles, the mast and the cameras, each where the aerial picture has its foot
GRY_ = (.50, .52, .53); solid_ = lambda x, z, r=.3: lines.append(['post', round(x, 1), round(z, 1), r])
for s_ in SVT['shelter']:                                            # (a flat white roof on round white columns, thin steel posts behind: the user's photograph 2)
    a_, b_ = np.array(s_['a']), np.array(s_['b']); L = math.dist(a_, b_); d_ = (b_ - a_) / L; n_ = np.array((-d_[1], d_[0])); c_ = (a_ + b_) / 2; an = math.atan2(d_[1], d_[0]); near(*c_); h_ = s_['h']
    slab('az_panel', rect(*c_, L, s_['w'], an), h_, h_ + .42, W, True); slab('az_paint', rect(*c_, L + .16, s_['w'] + .16, an), h_ + .3, h_ + .46, (.82, .83, .83), True); slab('az_lamp', rect(*c_, L - 3, .18, an), h_ - .03, h_, W, True)
    for i in range(5):
        p = a_ + d_ * (1.6 + (L - 3.2) * i / 4); q = p + n_ * s_['w'] * .22; wall('az_paint', circ(*q, .2, 14), 0, h_, WHITE); solid_(*q)
        q = p - n_ * s_['w'] * .36; beam('az_paint', (q[0], 0, q[1]), (q[0], h_, q[1]), .09, STEEL); solid_(*q, .1)
    for i in (1, 3): p = a_ + d_ * (1.6 + (L - 3.2) * (i + .5) / 4) - n_ * s_['w'] * .1; bx('az_paint', *p, 2.6, .42, .4, .47, an, (.72, .73, .73), True); [bx('az_paint', *(p + d_ * u), .08, .38, 0, .4, an, STEEL) for u in (-1, 1)]; solid_(*p, .5)
def gpole(x, z, w, h, an=.3):                                        # (a square aluminium pole with two grooves up each face, a cap, a foot plate with its bolts: the user's photograph 2)
    c, s = math.cos(an), math.sin(an); bx('az_paint', x, z, w, w, 0, h, an, GRY_); bx('az_paint', x, z, w + .012, w + .012, h, h + .014, an, DARK, True); bx('az_paint', x, z, w + .16, w + .16, 0, .025, an, STEEL)
    for u, v in ((1, 1), (1, -1), (-1, 1), (-1, -1)): p_, q_ = u * (w / 2 + .045), v * (w / 2 + .045); bx('az_paint', x + p_ * c - q_ * s, z + p_ * s + q_ * c, .032, .032, .025, .065, an, DARK)
    for k in range(4):
        a = an + k * math.pi / 2; n_, t_ = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        for o in (-.19, .19): bx('az_paint', x + n_[0] * w / 2 + t_[0] * o * w, z + n_[1] * w / 2 + t_[1] * o * w, .006, w * .085, .03, h - .01, a, (.10, .10, .105))
for x, z, h_ in SVT['pole']: near(x, z); gpole(x, z, .2, h_); bx('az_paint', x + .2, z, .26, .24, 2.3, 2.95, .3, DARK, True); bx('az_paint', x, z, .3, .3, 0, .25, .3, DARK); solid_(x, z, .14)
x, z = SVT['camera']; near(x, z); gpole(x, z, .24, 8.6); beam('az_paint', (x, 8.45, z), (x + 1.4, 8.45, z + .4), .09, GRY_); solid_(x, z, .16)      # (the tall one with the cameras)
for u, v, y in ((1.4, .4, 8.1), (-.35, 0, 6.3), (.35, .1, 6.35), (-.3, .1, 3.9)): bx('az_paint', x + u, z + v, .3, .26, y, y + .22, .3, WHITE, True); wall('az_paint', circ(x + u, z + v, .11, 8), y - .14, y, DARK)
for y, w_ in ((4.9, .32), (3.1, .4)): bx('az_paint', x - .26, z, .24, w_, y, y + .55, .3, (.78, .79, .78), True)
x, z = SVT['mast']; near(x, z); wall('az_paint', circ(x, z, .2, 12), 0, 14, GRY_); solid_(x, z, .25)                      # (the lighting mast in the middle, a ring of floodlights)
for i in range(8): a = math.pi * i / 4; q = (x + 1.15 * math.cos(a), z + 1.15 * math.sin(a)); beam('az_paint', (x, 13.7, z), (q[0], 13.9, q[1]), .06, GRY_); bx('az_paint', *q, .55, .3, 13.85, 14.0, a, GRY_, True); bx('az_lamp', *q, .46, .22, 13.82, 13.86, a, W, True)
for x, z, u, v in SVT['noentry']:                                    # (no entry, on a post: a red disc with a white bar, on the side the wrong-way driver sees)
    near(x, z); beam('az_paint', (x, 0, z), (x, 2.75, z), .06, STEEL); solid_(x, z, .08); s = (-v, u); C_ = lambda r, o, k: [(x - u * o + s[0] * r * math.cos(a), 2.45 + r * math.sin(a), z - v * o + s[1] * r * math.cos(a)) for a in [2 * math.pi * i / 20 for i in range(20)]][::k]
    for k in (1, -1): poly('az_paint', C_(.31, .05, k), [(0, 0)] * 20, (.88, .88, .88)); poly('az_paint', C_(.29, .06, k), [(0, 0)] * 20, (.70, .04, .04)); poly('az_paint', [(x - u * .07 + s[0] * p, 2.45 + q, z - v * .07 + s[1] * p) for p, q in ((-.21, -.05), (.21, -.05), (.21, .05), (-.21, .05))][::k], [(0, 0)] * 4, (.9, .9, .9))
def board(x, z, w, y0, y1, an=0.):                                   # (an advertising board on posts, a picture of its own on both faces)
    near(x, z); d = np.array((math.cos(an), math.sin(an))); p = np.array((x, z)); bx('az_paint', x, z, w + .6, .6, y0 - .3, y1 + .3, an, (.16, .16, .17), True)
    for sg in (1, -1): letters(p + d * w / 2 * sg, p - d * w / 2 * sg, y0, y1, 0, W, .36, 1, 'az_led')
    for u_ in (-w * .3, w * .3): beam('az_paint', (x + d[0] * u_, 0, z + d[1] * u_), (x + d[0] * u_, y0, z + d[1] * u_), .6, STEEL)
board(1883, 400, 9.4, 9, 21, .2); board(1806, 178, 28, 13, 25.5, .1)
for p in A['plat']:                                                  # (the platforms' own roofs)
    g = Polygon(p); near(0, g.centroid.y); m = LineString([((min(q[0] for q in p if abs(q[1] - z) < 60) + max(q[0] for q in p if abs(q[1] - z) < 60)) / 2, z) for z in (g.bounds[1] + 6, g.bounds[3] - 6)]); n = int(m.length / 9)
    for i in range(n + 1):
        c = g.intersection(LineString([(1600, m.coords[0][1] + i * 9), (2000, m.coords[0][1] + i * 9)]))
        if c.is_empty or c.length < 2.4: continue
        x, z, w = c.centroid.x, c.centroid.y, min(5, c.length); bx('az_paint', x, z, .3, .3, YT + 1, YT + 4.6, 0, STEEL); bx('az_paint', x, z, w, 9.05, YT + 4.6, YT + 4.75, 0, (.60, .62, .60), True); bx('az_lamp', x, z, .2, 5, YT + 4.5, YT + 4.6, 0, W, True)
        if i % 3 == 1: bx('az_paint', x, z + 3, .5, 2.2, YT + 1, YT + 1.5, 0, (.16, .3, .38))
# (the works in the stream's channel north of HaShalom, December 2026: a floor of boards and steel over it, a wall of rusty bars waiting for concrete, white sacks, planks)
wk = __import__('random').Random(12); RUST = (.40, .20, .11); wz = lambda z: (lambda c: (c.bounds[0], c.bounds[2]) if not c.is_empty else None)(rv.intersection(LineString([(1780, z), (1900, z)])))
for z in np.arange(345, 519, 3.):
    a, b = wz(z), wz(z + 3)
    if not a or not b: continue
    near(0, z); y = YT - 1.9; v = wk.choice((.36, .42, .5)); poly('az_dirt', [(a[0], y, z), (b[0], y, z + 3), (b[1], y, z + 3), (a[1], y, z)], [(a[0], z), (b[0], z + 3), (b[1], z + 3), (a[1], z)], (v * .85, v * .72, v * .60))
    for k in range(4): u = wk.uniform(a[0] + 1, a[1] - 3); w = wk.uniform(2, 5); an = wk.choice((0, 0, 1.57, .2)); bx('az_paint', u + 1, z + wk.uniform(0, 3), w, wk.uniform(.15, .4), y, y + wk.uniform(.12, .4), an, wk.choice(((.46, .34, .20), (.52, .40, .25), RUST, (.30, .30, .31))))
    if wk.random() < .5:
        u = wk.uniform(a[0] + 1.5, a[1] - 3)
        for k in range(wk.randint(2, 5)): bx('az_paint', u + (k % 3) * 1.15, z + 1 + (k // 3) * 1.15, 1, 1, y, y + .9, wk.uniform(-.1, .1), (.82, .82, .79))
    p0, p1 = (a[1] - 1.1, z), (b[1] - 1.1, z + 3)
    for k in range(10): f = k / 10; x_, z_ = p0[0] + (p1[0] - p0[0]) * f, z + 3 * f; beam('az_paint', (x_, y, z_), (x_, YT + 1.7 + .25 * wk.random(), z_), .05, RUST)
    for h_ in np.arange(.3, 3.6, .55): beam('az_paint', (p0[0], y + h_, z), (p1[0], y + h_, z + 3), .05, RUST)
    quadw('az_paint', (p1[0] - .25, z + 3), (p0[0] - .25, z), y, YT + 1.2, 0, 1, 0, 1, (.22, .11, .06)); quadw('az_paint', (p0[0] - .2, z), (p1[0] - .2, z + 3), y, YT + 1.2, 0, 1, 0, 1, (.24, .12, .07))
near(1838, 512)                                                    # (the ways out by their numbers, on a post by the lanes)
beam('az_paint', (1833.3, YT, 500), (1833.3, YT + 4.4, 500), .14, STEEL); bx('az_paint', 1833.3, 500, 1.3, .1, YT + 2.4, YT + 4.4, 0, WHITE, True); letters((1833.9, 500), (1832.7, 500), YT + 2.45, YT + 4.35, 0, W, .07, 1, 'az_exit')
# (blue road signs on frames over the lanes, before the bridges)
for x0, x1, z, v in ((1757, 1790, 690, 0), (1840, 1872, 330, 1), (1800, 1836, 268, 0), (1812, 1846, 760, 1)):
    near(0, z)
    for x in (x0, x1): beam('az_paint', (x, YT, z), (x, YT + 7.6, z), .4, STEEL)
    beam('az_paint', (x0, YT + 7.4, z), (x1, YT + 7.4, z), .45, STEEL); beam('az_paint', (x0, YT + 6.4, z), (x1, YT + 6.4, z), .3, STEEL)
    for i in (.32, .68): x = x0 + (x1 - x0) * i; f = 1 if v == 0 else -1; bx('az_paint', x, z, 7.4, .18, YT + 5.6, YT + 8.7, 0, (.5, .5, .5), True); quadw('az_green_sign' if z == 330 else 'az_road', (x + 3.6 * -f, z - .11 * f), (x + 3.6 * f, z - .11 * f), YT + 5.7, YT + 8.6, 0 if i < .5 else .5, .5 if i < .5 else 1, 0, 1)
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
if '--check' not in sys.argv: build(); pack(); subprocess.run([sys.executable, ROOT + '/tools/split_glb.py', 'azrieli'], check=True)

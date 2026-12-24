#!/usr/bin/env python3
"""Tel Aviv's towers: tools/test/bvenv/bin/python -B blender/make_towers.py [--check]
Outlines, parts and heights from tools/tlv/raw-tw-model.json (tools/tlv/towers.py); fronts and crowns by kind, or by name from photographs
of 2022 on (TOWERS_LOG.md). Out: city/assets/towers.glb, one object per material, in the game's metres (x east, y up, z south), and
city/assets/tlv/towers.json.txt (solids, red lights). The fronts are the game's azFacade: u counts windows, v is metres down from the
top; color: (0, a seed, the frame's tone)."""
import bpy, json, math, os, subprocess, sys, zlib
import numpy as np, shapely
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely import affinity
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); T = json.load(open(ROOT + '/tools/tlv/raw-tw-model.json')); CUT = T['cut']; T = T['t']; W = (1, 1, 1)
B = {}; solids = []; red = []; ntri = 0
def poly(m, P, U, C=W, N=None):
    b = B.setdefault(m, [[], [], [], []])
    for i in range(1, len(P) - 1):
        for k in (0, i, i + 1): b[0].append(P[k]); b[1].append(U[k]); b[2].append(C); b[3].append(N[k] if N else None)
area = lambda r: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, list(r[1:]) + [r[0]])) / 2
def pos(r): r = [tuple(p[:2]) for p in r]; return r if area(r) > 0 else r[::-1]
polys = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > .3]
def wall(m, ring, y0, y1, C=W, inside=False, ring1=None):
    r = pos(ring); q = pos(ring1) if ring1 else r; s = 0; n = len(r)
    if inside: r = r[::-1]; q = q[::-1]
    for i in range(n):
        a, b, c, d = r[i], r[(i + 1) % n], q[(i + 1) % n], q[i]; l = math.dist(a, b)
        if l > .001: poly(m, [(b[0], y0, b[1]), (a[0], y0, a[1]), (d[0], y1, d[1]), (c[0], y1, c[1])], [(s + l, y0), (s, y0), (s, y1), (s + l, y1)], C); s += l
def cap(m, g, y, up=True, C=W):
    for q in polys(g):
        for t in shapely.constrained_delaunay_triangles(q).geoms:
            r = pos(t.exterior.coords[:-1]); r = r[::-1] if up else r; poly(m, [(x, y, z) for x, z in r], [(x, z) for x, z in r], C)
def slab(m, g, y0, y1, C=W, bottom=False, top=True, mt=None):
    for q in polys(g):
        wall(m, q.exterior.coords[:-1], y0, y1, C)
        for h in q.interiors: wall(m, h.coords[:-1], y0, y1, C, True)
    if top: cap(mt or m, g, y1, True, C)
    if bottom: cap(m, g, y0, False, C)
def rect(cx, cz, w, d, a=0.): c, s = math.cos(a), math.sin(a); return Polygon([(cx + c * x - s * z, cz + s * x + c * z) for x, z in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))])
def mast(x, z, y, h, t=.3):
    slab('tw_paint', rect(x, z, t, t), y, y + h, (.80, .79, .77))
WD = dict(az_glassB=1.5, az_glassD=1.6, az_band=3.2, tw_white=3.1, tw_balc=6.4, tw_sand=2.6, tw_grey=2.2, tw_silver=1.5, tw_fin=1.25)
GLASS = ('az_glassB', 'az_glassD', 'tw_silver')
def facade(m, ring, y0, y1, seed, tone, ring1=None, top=None):   # (whole windows on each straight side; a curve is one run with smooth normals; ring1: the outline at the top)
    r = pos(ring); n = len(r); q = pos(ring1) if ring1 else r; w = WD[m]; C = (0, seed, tone); top = top or y1
    d = [((r[(i + 1) % n][0] - r[i][0]), (r[(i + 1) % n][1] - r[i][1])) for i in range(n)]; L = [math.hypot(*v) or 1e-6 for v in d]; nr = [np.array((v[1] / l, 0, -v[0] / l)) for v, l in zip(d, L)]
    ben = [float(np.dot(nr[i - 1], nr[i])) for i in range(n)]; sm = [ben[i] > .86 and L[i] < 9 and L[i - 1] < 9 for i in range(n)]      # (at the corner i: a curve goes on through it)
    s0 = next((i for i in range(n) if not sm[i]), 0); u = 0; i = 0
    while i < n:
        j = i + 1
        while j < n and sm[(s0 + j) % n]: j += 1
        run = [(s0 + k) % n for k in range(i, j)]; tot = sum(L[k] for k in run); cnt = max(1, round(tot / w)); a_ = 0
        for k in run:
            e = (k + 1) % n; u0, u1 = u + a_ / tot * cnt, u + (a_ + L[k]) / tot * cnt; a_ += L[k]
            na = nr[k - 1] + nr[k] if sm[k] else nr[k]; nb = nr[k] + nr[e] if sm[e] else nr[k]; na = tuple(na / np.linalg.norm(na)); nb = tuple(nb / np.linalg.norm(nb))
            if L[k] > .02: poly(m, [(r[e][0], y0, r[e][1]), (r[k][0], y0, r[k][1]), (q[k][0], y1, q[k][1]), (q[e][0], y1, q[e][1])], [(u1, top - y0), (u0, top - y0), (u0, top - y1), (u1, top - y1)], C, [nb, na, na, nb])
        u += cnt; i = j
def bands(g, y0, y1, step, out, C):                              # (thin slabs that stand out of the front, every so many metres: balconies' edges, sun shades)
    ring = g.buffer(out, join_style=2, mitre_limit=2).simplify(.3); y = y0 + step
    while y < y1 - 1: slab('tw_band', ring, y - .16, y + .16, C, True); y += step
def body(k, g, y0, y1, seed, tone, g1=None, top=None):
    for q in polys(g):
        facade(k, q.exterior.coords[:-1], y0, y1, seed, tone, g1.exterior.coords[:-1] if g1 else None, top)
        for h in q.interiors:
            if Polygon(h).area > 12: wall('tw_paint', h.coords[:-1], y0, y1, (.5, .5, .5), True)
# ---- by name, from photographs and plans: the front, its tone (.5 as it is), the crown, slabs that stand out every so many storeys
NAMED = {}
def axis(g): q = g.minimum_rotated_rectangle.exterior.coords; e = max(((math.dist(a, b), a, b) for a, b in zip(q, q[1:])), key=lambda v: v[0]); return (e[2][0] - e[1][0]) / e[0], (e[2][1] - e[1][1]) / e[0]
def stack(g, h, cuts, off):                                      # (glass boxes one on another, each pushed aside)
    u = axis(g); o = []
    for i, (a, b) in enumerate(zip([0] + cuts, cuts + [1])): o.append((affinity.translate(g, u[0] * off[i][0] - u[1] * off[i][1], u[1] * off[i][0] + u[0] * off[i][1]), h * a, h * b - (.0 if b == 1 else .02), None))
    return o
def ogive(g, h, a, k, n=5):                                      # (drawn in toward the top, from the height a*h, to k of its width)
    c = g.centroid; f = lambda t: 1 - (1 - k) * t ** 1.8; at = lambda t: affinity.scale(g, f(t), f(t), origin=c); o = [(g, 0, h * a, None)]
    for i in range(n): o.append((at(i / n), h * (a + (1 - a) * i / n), h * (a + (1 - a) * (i + 1) / n), at((i + 1) / n)))
    return o
def flare(g, h, a, k, n=5):                                      # (wider at its foot)
    c = g.centroid; f = lambda t: 1 + (k - 1) * (1 - t) ** 2; at = lambda t: affinity.scale(g, f(t), f(t), origin=c); o = []
    for i in range(n): o.append((at(i / n), h * a * i / n, h * a * (i + 1) / n, at((i + 1) / n)))
    return o + [(g, h * a, h, None)]
def pair(g, h, h2):                                              # (a site drawn as one outline: two towers on their podium)
    u = axis(g); c = g.centroid; q = g.minimum_rotated_rectangle.exterior.coords; l = max(math.dist(a, b) for a, b in zip(q, q[1:])); a = math.atan2(u[1], u[0]); w = l * .37; o = [(g, 0, 14, None)]
    for sg, hh in ((-1, h), (1, h2)): o.append((g.buffer(-3).intersection(rect(c.x + u[0] * sg * l * .29, c.y + u[1] * sg * l * .29, w, 200, a)), 14, hh, None))
    return o
SHAPE = {'מגדל ONE': lambda g, h: stack(g, h, [.36, .70], [(0, 0), (2.4, 1.6), (-1.4, -1.0)]), 'מגדל הארבעה הדרומי': lambda g, h: stack(g, h, [.44, .78], [(0, 0), (1.8, 0), (-1.2, 0)]), 'מגדל הארבעה הצפוני': lambda g, h: stack(g, h, [.40, .82], [(0, 0), (-1.8, 0), (1.2, 0)]),
         "מגדל אקסצ'יינג' משרדים": lambda g, h: ogive(g, h, .70, .72), "מגדל אקסצ'יינג' מגורים": lambda g, h: ogive(g, h, .74, .76), 'מגדל אמות': lambda g, h: flare(g, h, .35, 1.3), 'מגדלי ארניה – לנדמרק': lambda g, h: pair(g, h, 162)}
def rule(names, **k):
    for n in names: NAMED[n] = k
rule(['מגדל משה אביב'], k='tw_silver', tone=.42, crown='lantern')
rule(['מגדלי ארניה – לנדמרק'], k='az_glassB', tone=.5, crown='screen')
rule(['מגדל היובל'], k='tw_fin', tone=.7, crown='screen')
rule(['מגדל נווה צדק'], k='tw_balc', tone=.62, crown='pergola', bands=1)
rule(['מגדל מאייר ברוטשילד'], k='tw_white', tone=.75, crown='screen', bands=1)
rule(['מגדל רוטשילד 1', 'רוטשילד 10', 'רוטשילד 30'], k='tw_balc', tone=.7, crown='pergola', bands=1)
rule(['רוטשילד 22'], k='az_glassB', tone=.5, crown='screen')
rule(['מגדל אפריקה ישראל', 'מגדל בנק דיסקונט'], k='tw_silver', tone=.45, crown='plant')
rule(['מגדל פלטינום', 'מגדל לוינשטיין'], k='tw_silver', tone=.4, crown='plant')
rule(['Yoo מערבי', 'Yoo מזרחי'], k='tw_white', tone=.8, crown='pergola')
rule(['מגדל W', 'W Prime', 'מגדל W בוטיק'], k='tw_balc', tone=.8, crown='lintel', bands=1)
rule(['מגדל רום', 'מגדל One', 'מגדל מנהטן', 'מגדל אביב בצמרת', 'בסר בצמרת', 'מגדל NAM'], k='tw_balc', tone=.66, crown='pergola', bands=1)
rule(['מגדל פארק בבלי 1', 'מגדל פארק בבלי 2', 'בבלי בראשית'], k='tw_balc', tone=.72, crown='screen', bands=1)
rule(["מגדל אקסצ'יינג' משרדים"], k='az_glassB', tone=.5, crown='screen')
rule(["מגדל אקסצ'יינג' מגורים"], k='tw_balc', tone=.6, crown='screen', bands=1)
rule(['מגדל ספיר', 'מגדל אמות אטריום', 'מגדל ONE', 'בית מנורה מבטחים'], k='az_glassD', tone=.5, crown='screen')
rule(['מגדל בני ברק סנטרל', 'מגדל נמרודי', 'LYFE A', 'LYFE B', "מגדל צ'מפיון מוטורס"], k='az_glassB', tone=.5, crown='screen')
rule(['מגדל הארבעה הדרומי', 'מגדל הארבעה הצפוני'], k='az_glassD', tone=.5, crown='screen')
rule(['מגדלי דה וינצ\'י'], k='tw_white', tone=.7, crown='screen', bands=1)
rule(['מגדלי TOU'], k='tw_white', tone=.55, crown='screen')
rule(['מגדל דיזנגוף'], k='tw_white', tone=.5, crown='plant')
rule(['מגדל גן העיר', 'מגדל העירייה'], k='tw_sand', tone=.6, crown='plant')
rule(['מגדל כיכר המדינה 1', 'מגדל כיכר המדינה 2', 'מגדל כיכר המדינה 3', 'דואו 1', 'דואו 2'], k='tw_balc', tone=.78, crown='pergola', bands=1)
rule(['מגדל אדגר 360॰'], k='tw_silver', tone=.5, crown='screen')
rule(["עתידים מגדל ויז'ן בניין 8"], k='az_glassB', tone=.5, crown='screen')
rule(['מגדל המוזיאון'], k='tw_silver', tone=.5, crown='plant')
rule(['מלון דיוויד קמפינסקי תל אביב'], k='tw_balc', tone=.7, crown='screen', bands=1)
rule(['מלון דייויד אינטרקונטיננטל'], k='tw_sand', tone=.72, crown='plant')
def kind(t, r):
    n = t['name']
    if n in NAMED: q = NAMED[n]; return q['k'], q['tone'], q['crown'], q.get('bands', 0)
    k = t['kind']; h = t['h']; lone = .38 + .4 * r(3); hot = 'מלון' in n
    if k in ('office', 'commercial', 'industrial') or 'office' in k: f = ['az_glassB', 'az_glassD', 'tw_silver', 'tw_fin', 'tw_grey', 'az_glassB'][int(r(1) * 6)]; return f, lone, ('screen', 'plant', 'screen')[int(r(2) * 3)], 0
    if hot or k == 'hotel': return ('tw_white', 'tw_sand', 'tw_balc')[int(r(1) * 3)], lone + .1, 'plant', 0
    f = ('tw_white', 'tw_balc', 'tw_balc', 'tw_sand', 'tw_white', 'az_band')[int(r(1) * 6)]
    return f, lone, ('pergola', 'plant', 'screen')[int(r(2) * 3)] if h > 60 else 'plant', 1 if f == 'tw_balc' and h > 70 else 0
def roof(g, y, top, crown, seed, k, big):
    c = g.representative_point() if not g.contains(g.centroid) else g.centroid; q = g.minimum_rotated_rectangle.exterior.coords; e = max(((math.dist(a, b), a, b) for a, b in zip(q, q[1:])), key=lambda v: v[0]); an = math.atan2(e[2][1] - e[1][1], e[2][0] - e[1][0])
    inn = g.buffer(-.4, join_style=2); PC = (.66, .66, .65) if k in GLASS else (.80, .79, .76)
    if inn.is_empty: cap('tw_roof', g, y); return y
    cap('tw_roof', inn, y - 1.1); slab('tw_paint', g.difference(inn), y - 1.1, y, PC, False)
    s = g.area ** .5; w, d = s * .5, s * .34; hh = 4.6 if big else 3; core = rect(c.x, c.y, w, d, an).intersection(g.buffer(-1.5)); y2 = y
    if core.is_empty or not big and g.area < 120: return y
    slab('tw_paint', core, y - 1.1, y + hh - 1.1, (.55, .55, .54), mt='tw_roof'); y2 = y + hh - 1.1
    if crown == 'screen' and big:                                # (the front goes on above the roof as an open screen)
        o = g.buffer(-.05); hs = 5.5
        for p in polys(o): facade(k, p.exterior.coords[:-1], y, y + hs, seed, .55); wall('tw_paint', p.buffer(-.35, join_style=2).exterior.coords[:-1] if not p.buffer(-.35).is_empty and p.buffer(-.35, join_style=2).geom_type == 'Polygon' else p.exterior.coords[:-1], y - .2, y + hs, (.42, .43, .44), True)
        rm = o.difference(o.buffer(-.4, join_style=2)); cap('tw_paint', rm, y + hs, True, PC); y2 = max(y2, y + hs)
    elif crown == 'lintel' and big:                              # (a heavy white frame round the top, on posts, a storey above the last)
        fr = g.buffer(.9, join_style=2).difference(g.buffer(-1.2, join_style=2)); slab('tw_paint', fr, y + 2.6, y + 7.4, (.86, .85, .82), True); y2 = max(y2, y + 7.4)
        for p in polys(g.buffer(-.5, join_style=2)):
            l = p.exterior; n = max(4, round(l.length / 6))
            for i in range(n): a = l.interpolate(i / n, normalized=True); slab('tw_paint', rect(a.x, a.y, .9, .9, an), y - 1, y + 2.6, (.84, .83, .80), top=False)
    elif crown == 'lantern' and big:                             # (a round drum with rings of light)
        rd = min(9, s * .32); o = Point(c.x, c.y).buffer(rd, 10); facade(k, o.exterior.coords[:-1], y - 1, y + 9, seed, .5); cap('tw_roof', o, y + 9); y2 = max(y2, y + 13)
        for i in range(4): slab('tw_glow', Point(c.x, c.y).buffer(rd + .5, 10).difference(Point(c.x, c.y).buffer(rd - .4, 10)), y + 9.4 + i, y + 9.7 + i, (.35, 1.0, .72), True)
    elif crown == 'pergola' and big:                             # (a frame of beams on posts round the roof's terrace)
        fr = g.buffer(-.3, join_style=2).difference(g.buffer(-1.3, join_style=2)); slab('tw_paint', fr, y + 4.2, y + 5, PC, True); y2 = max(y2, y + 5)
        for p in polys(g.buffer(-.8, join_style=2)):
            l = p.exterior; n = max(4, round(l.length / 7))
            for i in range(n): a = l.interpolate(i / n, normalized=True); slab('tw_paint', rect(a.x, a.y, .5, .5, an), y - 1, y + 4.2, PC, top=False)
    for i in range(4 if big else 2):
        a = an + i * 1.9 + seed * 6; x, z = c.x + math.cos(a) * s * .33, c.y + math.sin(a) * s * .3
        if inn.contains(Point(x, z).buffer(1.8)): slab('tw_paint', rect(x, z, 2.6, 1.8, an), y - 1.1, y + 1, (.6, .61, .62))
    return y2
for t in T:
    r = lambda i, t=t: zlib.crc32(f"{t['id']}{i}".encode()) / 2 ** 32
    k, tone, crown, bn = kind(t, r); seed = r(9) * .98 + .01; tone = min(.98, max(.05, tone)); bod = [(Polygon(o).buffer(0), y0, y1, None) for o, y0, y1 in t['b']]
    if t['name'] in SHAPE: m = max(bod, key=lambda b: (b[2], b[0].area)); bod = [b for b in bod if b[2] < .5 * m[2]] + SHAPE[t['name']](m[0], m[2])
    top = max(b[2] for b in bod)
    for i, (g, y0, y1, g1) in enumerate(bod):
        if g.is_empty: continue
        over = unary_union([q for q, a, b, _ in bod if a <= y1 + .5 and b > y1 + 1] or [Polygon()]); kk = k; big = y1 > .62 * top and y1 > 30
        if y0 < .5:                                              # (the ground floor: a glass lobby set back, under the first slab)
            lift = 7.6 if y1 > 60 else 5; lob = g.buffer(-.55, join_style=2)
            if lob.is_empty or y1 < lift + 4: lift = y0
            else:
                slab('tw_lobby', lob, 0, lift, W, top=False); cap('tw_paint', g, lift, False, (.75, .74, .72))
            if t['where'] == 'new' and -1300 < g.centroid.x < 2700: solids.append([[[round(x, 2), round(z, 2)] for x, z in q.exterior.coords[:-1]] for q in polys(g.simplify(.2))[:1]] + [y1, 0])
        else: lift = y0; cap('tw_paint', g, y0, False, (.6, .6, .6))
        body(kk, g, lift, y1, seed, tone, g1, top if t['name'] in SHAPE else None)
        if bn and y1 - lift > 20 and t['where'] == 'map': bands(g, lift, y1, 3.3, .55, (.86, .85, .82))
        g = g1 or g; vis = g.difference(over.buffer(.05))
        if vis.area > .12 * g.area: yt = [roof(v, y1, top, crown, seed, k, big and v.area > 130) for v in polys(vis) if v.area > 4]; t['yt'] = max([t.get('yt', 0)] + yt)
    g = max(bod, key=lambda b: (b[2], b[0].area))[0]; c = g.centroid if g.contains(g.centroid) else g.representative_point(); y = t.get('yt', top)
    if top > 78:
        n = 1 + (top > 110) + (top > 150)
        for i in range(n): a = r(20) * 6 + i * 2.2; mast(c.x + math.cos(a) * 2.5, c.y + math.sin(a) * 2, y - .2, 5 + 7 * r(30 + i), .22)
        e = g.minimum_rotated_rectangle.exterior.coords[:-1]
        for p in ((e[0], e[2]) if top > 100 else ()): red.append([round(c.x + (p[0] - c.x) * .8, 1), round(y + .6, 1), round(c.y + (p[1] - c.y) * .8, 1)])
        red.append([round(c.x, 1), round(y + 6, 1), round(c.y, 1)])
for t in json.load(open(ROOT + '/tools/tlv/towers.json')):         # (the lights of those other models draw)
    if t['where'] in ('azrieli', 'landmark') and t['h'] > 85: red += [[t['x'] + d, t['h'] + 5, t['z'] + d * .6] for d in (-8, 8)]
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for m, b in B.items():
        P = np.array(b[0], np.float32); n = len(P); f = n // 3; me = bpy.data.meshes.new('TW_' + m); me.materials.append(bpy.data.materials.new(m)); me.vertices.add(n); me.vertices.foreach_set('co', np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1).ravel())
        me.loops.add(n); me.loops.foreach_set('vertex_index', np.arange(n)); me.polygons.add(f); me.polygons.foreach_set('loop_start', np.arange(f) * 3); me.polygons.foreach_set('loop_total', np.full(f, 3)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array([(u, 1 - v) for u, v in b[1]], np.float32).ravel())
        ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.array([(*c, 1) for c in b[2]], np.float32).ravel()); me.color_attributes.active_color = ca
        me.update(); fn = np.empty(f * 3, np.float32); me.polygons.foreach_get('normal', fn); fn = np.repeat(fn.reshape(-1, 3), 3, 0)
        for i, v in enumerate(b[3]):
            if v is not None: fn[i] = (v[0], -v[2], v[1])
        me.normals_split_custom_set(fn.tolist()); ob = bpy.data.objects.new('TW_' + m, me); bpy.context.scene.collection.objects.link(ob); print(m, f)
    f = ROOT + '/city/assets/towers.glb'; t = f + '.t.glb'; g = ['npx', '-y', '@gltf-transform/cli']
    bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_materials='EXPORT', export_animations=False)
    subprocess.run(g + ['weld', f, t], check=True, capture_output=True); subprocess.run(g + ['draco', t, f, '--quantize-position', '20', '--quantize-texcoord', '14', '--quantize-normal', '10'], check=True, capture_output=True); os.remove(t); print(os.path.getsize(f))
print(len(T), 'towers', sum(len(b[0]) // 3 for b in B.values()), 'triangles', len(red), 'lights', len(solids), 'solids')
json.dump(dict(cut=CUT, solids=solids, red=red), open(ROOT + '/city/assets/tlv/towers.json.txt', 'w'), separators=(',', ':'))
if '--check' not in sys.argv: build()

"""Ben Gurion's buildings -> city/assets/airport/b_*.glb. Outlines, places and ground: OpenStreetMap by tools/tlv/airport/blds.py (raw-ap/blds.json), each
in the game's own metres; forms from photographs (the list in AIRPORT_LOG.md). Walls' pictures are baked here from modelled pieces (airport/tiles.py), the
shade in corners and under roofs is baked into the vertices. No airline's or company's sign or emblem: only the airport's own name.
tools/test/bvenv/bin/python -B blender/make_airport.py [--renders DIR] [--fast]"""
import bpy, json, math, os, pickle, random, sys
import numpy as np, shapely, shapely.ops
from shapely.geometry import LineString, Point, Polygon, box
from shapely import affinity
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/airport'); import mb; from mb import MB, hexc, image, export
from tiles import tiles
ROOT = HERE + '/..'; OUT = ROOT + '/city/assets/airport/'; RD = sys.argv[sys.argv.index('--renders') + 1] if '--renders' in sys.argv else None; FAST = '--fast' in sys.argv; pi = math.pi
BL = json.load(open(ROOT + '/tools/tlv/raw-ap/blds.json')); bpy.ops.wm.read_factory_settings(use_empty=True); 
def cached(S, n):                                                              # (kept between runs while tiles.py stays as it is)
    import hashlib, pickle, tempfile; f = os.path.join(tempfile.gettempdir(), 'ap_tiles_%d_%s.pkl' % (S, hashlib.md5(open(HERE + '/airport/tiles.py', 'rb').read()).hexdigest()[:8]))
    if not os.path.exists(f): pickle.dump(tiles(S, n), open(f, 'wb'))
    return pickle.load(open(f, 'rb'))
T = cached(256 if FAST else 512, 8 if FAST else 24); M = {}; SZ = {k: (t[0], t[1]) for k, t in T.items()}; CEN = (9300., 0., 8300.)
for k, (u, v, c, n, r) in T.items():
    m = bpy.data.materials.new('abt_' + k); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links; t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(k, c); vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    L.new(t.outputs[0], mx.inputs[6]); L.new(vc.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color']); tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = image(k + '_n', n, True); nm = nt.nodes.new('ShaderNodeNormalMap'); L.new(tn.outputs[0], nm.inputs[1]); L.new(nm.outputs[0], b.inputs['Normal'])
    tr = nt.nodes.new('ShaderNodeTexImage'); tr.image = image(k + '_r', r, True); sp = nt.nodes.new('ShaderNodeSeparateColor'); L.new(tr.outputs[0], sp.inputs[0]); L.new(sp.outputs[1], b.inputs['Roughness']); L.new(sp.outputs[2], b.inputs['Metallic']); M[k] = m
STUB = {}
for k in T: STUB[k] = bpy.data.materials.new('ab_' + k); STUB[k].use_nodes = True     # (each file only names its stuff; the pictures are once, in b_walls.glb)
M['plain'] = mb.mat('ab_plain', .6); M['met'] = mb.mat('ab_met', .38, .5); M['lit'] = mb.mat('ab_lit', .5); M['white'] = mb.mat('ab_white', .48); W3 = np.ones(3)
area2 = lambda r: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:] + r[:1]))
def ring(r): r = [tuple(p[:2]) for p in r]; r = r[:-1] if r[0] == r[-1] else r; return r if area2(r) > 0 else r[::-1]       # (the wall's outer face is then on its right hand seen from above)
polys = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > .2]
class B(MB):
    def quad(s, a, b, y0, y1, m, c=W3, u0=0., v0=None, cut=8., top=None):       # (a wall from a to b as one sees it from outside left to right is b..a; cut in pieces for the shade)
        L = math.dist(a, b); n = max(1, math.ceil(L / cut)); k = max(1, math.ceil((y1 - y0) / cut)); su, sv = SZ.get(m, (1, 1)); v0 = y0 if v0 is None else v0; W = (u0 + L) / su
        for i in range(n):
            p, q = [tuple(a[z] + (b[z] - a[z]) * t / n for z in (0, 1)) for t in (i, i + 1)]; U0, U1 = (u0 + L * i / n) / su, (u0 + L * (i + 1) / n) / su
            for j in range(k): h0, h1 = [y0 + (y1 - y0) * t / k for t in (j, j + 1)]; s.face([(q[0], h0, q[1]), (p[0], h0, p[1]), (p[0], h1, p[1]), (q[0], h1, q[1])], c, m, [(-U1, (h0 - v0) / sv), (-U0, (h0 - v0) / sv), (-U0, (h1 - v0) / sv), (-U1, (h1 - v0) / sv)])
    def wall(s, g, y0, y1, m, c=W3, v0=None, sel=None, fit=True):            # (round an outline; sel(a, b) picks a side's stuff or None)
        for q in polys(g):
            for r, ins in [(ring(q.exterior.coords), 0)] + [(ring(h.coords), 1) for h in q.interiors]:
                r = r[::-1] if ins else r
                for i in range(len(r)):
                    a, b = r[i], r[(i + 1) % len(r)]; mm = sel(a, b) if sel else m
                    if mm and math.dist(a, b) > .05: s.quad(a, b, y0, y1, mm, c, 0, v0)
    def flat(s, g, y, m, c=W3, up=True, cut=12., fn=None):                     # (a level or, with fn(x, z), a shaped surface)
        su, sv = SZ.get(m, (1, 1))
        for q in polys(g):
            x0, z0, x1, z1 = q.bounds; X = np.arange(x0, x1, cut); Z = np.arange(z0, z1, cut)
            for a in X:
                col = q.intersection(box(a, z0 - 1, a + cut, z1 + 1))
                for b in Z:
                    for p in polys(col.intersection(box(a, b, a + cut, b + cut))):
                        for t in shapely.constrained_delaunay_triangles(p).geoms:
                            r = ring(t.exterior.coords); r = r[::-1] if up else r; s.face([(u, y if fn is None else fn(u, v), v) for u, v in r], c, m, [(u / su, v / sv) for u, v in r])
    def slab(s, g, y0, y1, m, c=W3, mt=None, under=True): s.wall(g, y0, y1, m, c); s.flat(g, y1, mt or m, c); under and s.flat(g, y0, m, c * .8, False)
    def boxat(s, p, u, a, b, y0, y1, c, m='plain'):                           # (a box in a frame: origin p, direction u; a, b = (along, right) corners)
        n = (-u[1], u[0]); f = lambda t: (p[0] + u[0] * t[0] + n[0] * t[1], p[1] + u[1] * t[0] + n[1] * t[1]); r = [f(a), f((b[0], a[1])), f(b), f((a[0], b[1]))]; g = Polygon(r); s.slab(g, y0, y1, m, hexc(c) if isinstance(c, str) else c)
    def roofkit(s, g, y, rg, dens=900):                                      # (what lies on a flat roof: air plants, ducts, hatches)
        g = g.buffer(-3)
        for q in polys(g):
            u = edge(q)
            for _ in range(int(q.area // dens) + 1):
                x0, z0, x1, z1 = q.bounds; p = (rg.uniform(x0, x1), rg.uniform(z0, z1))
                if not q.contains(Point(p).buffer(3)): continue
                w, l, h = rg.choice(((1.1, 2.4, 1.6), (1.1, 3.2, 1.9), (.8, .8, 1.1))); s.boxat(p, u, (-l, -w), (l, w), y, y + h, '#c9cdcd'); s.boxat(p, u, (-l * .8, -w * .7), (l * .8, w * .7), y + h, y + h + .08, '#5d6468')
                if rg.random() < .5: s.boxat(p, u, (l, -.35), (l + rg.uniform(3, 7), .35), y + .3, y + .9, '#b9bebf')
def edge(q): c = np.array(q.minimum_rotated_rectangle.exterior.coords); e = np.diff(c, axis=0)[:2]; l = np.hypot(*e.T); k = l.argmax(); return tuple(e[k] / l[k])
def poly(b): return Polygon(b['o'], [h for h in b['holes']]).buffer(0)
def text3(s, size, m, name):                                                   # (raised letters)
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.size = size; cu.extrude = .12; cu.align_x = 'CENTER'; cu.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', check_existing=True); cu.resolution_u = 2; o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    V = np.array([v.co[:] for v in me.vertices]); F = [tuple(p.vertices) for p in me.polygons]; return V, F
def sign(b, s, size, p, u, y, c):                                              # (on a wall: p its middle's foot, u as one reads, left to right)
    V, F = text3(s, size, None, 't'); n = (-u[1], u[0])
    for f in F: b.face([(p[0] + u[0] * V[i, 0] + n[0] * V[i, 2], y + V[i, 1], p[1] + u[1] * V[i, 0] + n[1] * V[i, 2]) for i in f], c, 'lit')
byk = lambda k: [b for b in BL if b['k'] == k]
# ------------------------------------------------------------ terminal 3
def hall(s, b):                                                                # (the landside building: stone and silver panels, the glass front to the south-west under a long curved canopy, skylights)
    g = poly(b); g0 = b['g'] - .5; G = b['g']; H = G + b['h']; r = ring(b['o']); A, Z = np.array([9028.96, 8509.91]), np.array([9183.63, 8604.78]); u = (Z - A) / np.hypot(*(Z - A)); n = np.array([-u[1], u[0]]); Lf = np.hypot(*(Z - A)); front = lambda a, c: abs(np.dot(np.subtract(a, A), n)) < 3 and abs(np.dot(np.subtract(c, A), n)) < 3
    s.wall(g, g0, G + 5.4, 'stone', sel=lambda a, c: None if front(a, c) else 'stone'); s.wall(g, G + 5.4, H, 'panel', sel=lambda a, c: None if front(a, c) else 'panel')
    for a, c in zip(r, r[1:] + r[:1]):                                          # (stone portals with tall slits on the long sides, a band of windows between them)
        L = math.dist(a, c)
        if front(a, c) or L < 60: continue
        d = np.subtract(c, a) / L; o = np.array([d[1], -d[0]])
        for t in np.arange(18, L - 14, 36):
            p = np.array(a) + d * t; s.boxat(p, d, (-8, -1.1), (8, .2), g0, H + 1.6, W3, 'stone'); [s.boxat(p, d, (q, -1.16), (q + .7, -1.0), G + 1, H - 1.5, '#18242b', 'met') for q in np.arange(-6, 6, 1.9)]
            if t + 30 < L: q0, q1 = [np.array(a) + d * (t + w) + o * .08 for w in (9.5, 26.5)]; s.quad(tuple(q0), tuple(q1), G + 9.6, G + 13.8, 'cw')
    f0 = A + n * -2.5; f1 = Z + n * -2.5                                       # (the front stands back 2.5 m behind its columns)
    P = lambda t, o: tuple(A + u * t + n * o)
    s.quad(P(Lf, -2.5), P(0, -2.5), g0, G + 5.2, 'cw'); s.quad(P(Lf, -2.5), P(0, -2.5), G + 6.3, H - 1.2, 'cw', v0=G + 6.3); s.boxat(A, u, (0, -2.6), (Lf, .4), G + 5.2, G + 6.3, W3, 'panel'); s.boxat(A, u, (0, -3), (Lf, .2), H - 1.2, H + 1.2, W3, 'panel')
    for e in (0, Lf): s.boxat(A + u * e, u, (-.6, -2.6), (.6, .5), g0, H + 1.2, W3, 'stone')
    for t in np.arange(6, Lf, 12.05): s.tube([(*P(t, -.5)[:1], g0, P(t, -.5)[1]), (P(t, -.5)[0], H - 1.2, P(t, -.5)[1])], .42, '#d9d5c9', 14, 'plain', False)
    # the canopy over the kerb below and the deck above: a wing bent like a wave, on forked struts
    for y0, d0, d1, th in ((G + 6.1, .2, 9.5, .35), (H - .6, .2, 22, .7)):
        pr = [(t, math.sin(t * pi * .9) * (1.6 if d1 > 10 else .5)) for t in np.linspace(0, 1, 9)]; W = 18
        for i in range(W):
            t0, t1 = Lf * i / W, Lf * (i + 1) / W
            for (p0, h0), (p1, h1) in zip(pr, pr[1:]):
                a, c, e, f = P(t0, d0 + p0 * (d1 - d0)), P(t1, d0 + p0 * (d1 - d0)), P(t1, d0 + p1 * (d1 - d0)), P(t0, d0 + p1 * (d1 - d0)); y = lambda h: y0 + h; s.face([(a[0], y(h0) + th, a[1]), (f[0], y(h1) + th, f[1]), (e[0], y(h1) + th, e[1]), (c[0], y(h0) + th, c[1])], W3, 'seam', [(t0 / 4, p0 * 5), (t0 / 4, p1 * 5), (t1 / 4, p1 * 5), (t1 / 4, p0 * 5)]); s.face([(a[0], y(h0), a[1]), (c[0], y(h0), c[1]), (e[0], y(h1), e[1]), (f[0], y(h1), f[1])], W3 * .85, 'white')
            a, c = P(t0, d1), P(t1, d1); h = pr[-1][1]; s.face([(c[0], y0 + h, c[1]), (a[0], y0 + h, a[1]), (a[0], y0 + h + th, a[1]), (c[0], y0 + h + th, c[1])][::-1], '#e9ebea', 'white')
        for e in (0, Lf): q = [P(e, d0 + p * (d1 - d0)) for p, _ in pr]; [s.face([(a[0], y0 + h0, a[1]), (c[0], y0 + h1, c[1]), (c[0], y0 + h1 + th, c[1]), (a[0], y0 + h0 + th, a[1])][::(1 if e else -1)], '#e9ebea', 'white') for (a, (_, h0)), (c, (_, h1)) in zip(zip(q, pr), list(zip(q, pr))[1:])]
    for t in np.arange(6, Lf, 24.1): [s.tube([(P(t, 1)[0], H - 5.5, P(t, 1)[1]), (P(t + k, 13)[0], H + .6, P(t + k, 13)[1])], .16, '#cfd3d4', 8, 'met', False) for k in (-3, 3)]
    for t in np.arange(8, Lf - 4, 16): [s.boxat(A + u * t, u, (-2.2 + k * 2.3, -2.62), (-.1 + k * 2.3, -2.35), G, G + 2.7, '#101a20', 'met') for k in (0, 1)]; s.boxat(A + u * t, u, (-2.8, -2.7), (2.8, -1.7), G + 2.9, G + 3.15, '#dfe2e2', 'white')
    # the footbridges: from the upper hall over the lower road and the railway to the bus road and the car parks
    for t, (y, Q) in zip((Lf * .2, Lf * .5, Lf * .8), b['deck']):
        s.boxat(A + u * t, u, (-4, 0), (4, Q), y - .9, y, W3, 'conc'); [s.boxat(A + u * t, u, (e - .06, 0), (e + .06, Q), y + .12, y + 2.9, '#8fa9b3', 'met') for e in (-3.9, 3.9)]; s.boxat(A + u * t, u, (-4.4, -.5), (4.4, Q), y + 3.0, y + 3.3, '#e4e7e6', 'white'); [s.boxat(A + u * t, u, (e - .1, q - .1), (e + .1, q + .1), y, y + 3, '#dfe2e2', 'white') for e in (-3.85, 3.85) for q in range(1, int(Q), 5)]; [s.boxat(A + u * t, u, (e - .4, 15), (e + .4, 16), G - 1, y - .9, W3, 'conc') for e in (-2.5, 2.5)]
    s.flat(g.buffer(-.4), H, 'roof'); s.slab(g.difference(g.buffer(-.45)), H, H + 1.1, 'panel', under=False)
    for i in range(5):                                                         # (rows of raised skylights across the roof)
        for j in range(4): p = A + u * (22 + i * 34) - n * (26 + j * 26); s.boxat(p, u, (-12, -4.5), (12, 4.5), H, H + 2.2, W3, 'panel'); s.boxat(p, u, (-11.4, -4), (11.4, 4), H + 2.2, H + 2.35, '#31454f', 'met')
    s.roofkit(g, H, random.Random(4), 420); m = A + u * Lf / 2 + n * .5; sign(s, 'BEN GURION AIRPORT', 2.3, m + u * 30 + n * .1, -u if 0 else u, H - .9, '#f6f8f8'); sign(s, 'ןוירוג ןב הפועתה למנ', 2.3, m - u * 30 + n * .1, u, H - .9, '#f6f8f8')
DC = np.array([9316., 8193.])
def core(s, b):                                                                # (the rotunda with its ring, and the long connector to the hall)
    g = poly(b); G = b['g']; c = Point(*DC); rot = g.intersection(c.buffer(112)); con = g.difference(c.buffer(112)); H = G + 11; s.wall(g, G - .5, G + 4.6, 'stone'); s.wall(rot, G + 4.6, G + 10.2, 'cw', v0=G + 4.6); s.wall(rot, G + 10.2, H + 1, 'panel'); s.flat(rot, H, 'roof')
    s.wall(con, G + 4.6, G + 13, 'cw', v0=G + 4.6); s.wall(con, G + 13, G + 14.2, 'panel'); s.flat(con, G + 14, 'seam'); d = c.buffer(41, 48); s.wall(d, H, H + 2.4, 'panel'); s.flat(d, H + 2.4, 'roof')
    for k in range(40): a = k / 40 * 2 * pi; p = DC + np.array([math.cos(a), math.sin(a)]) * 52; (rot.contains(Point(p).buffer(3)) and k % 2 and s.boxat(p, (math.cos(a), math.sin(a)), (-3.5, -1.6), (3.5, 1.6), H, H + 1.9, '#c5caca'))
    s.roofkit(rot.difference(c.buffer(44)), H, random.Random(8), 300); s.roofkit(con, G + 14, random.Random(9), 700)
def dish(s, b):                                                                # (the white upturned dish over the duty free hall: a bowl on a ring of glass, seams running out to its rim)
    G = b['g']; at = (DC[0], 0, DC[1]); y = G + 13.4; n = 72
    for k in range(n): a, e = k / n * 2 * pi, (k + 1) / n * 2 * pi; p, q = [(DC[0] + 27 * math.cos(t), DC[1] + 27 * math.sin(t)) for t in (a, e)]; s.quad(p, q, y, y + 4.2, 'cw', v0=y, u0=27 * a)
    pr = [(26.5, y + 4.1), (29.5, y + 4.5), (33, y + 5.6), (36.5, y + 7.4), (39.5, y + 9.6), (41.6, y + 11.6), (41.9, y + 12.2), (41.2, y + 12.7)]
    s.lathe(pr, '#eceeec', n, 'white', at=at); s.lathe([(41.2, y + 12.7), (39, y + 12.3), (30, y + 11.2), (16, y + 10.6)], '#dfe1de', n, 'white', at=at); s.lathe([(16, y + 10.6), (16, y + 11.2), (0, y + 13.4)], '#3a525d', 36, 'met', at=at)
    for k in range(n // 2): a = k / (n // 2) * 2 * pi; P = [(DC[0] + r * math.cos(a), h - .05, DC[1] + r * math.sin(a)) for r, h in pr[:6]]; s.tube(P, .09, '#cdd1cf', 4, 'white', False)
def pier(s, b):                                                                # (a gates' pier: service floor below, glass above, a roof that arches up over the head and bows down to its end)
    g = poly(b); G = b['g']; c = np.array(g.centroid.coords[0]); ax = c - DC; ax /= np.hypot(*ax); tt = np.array(g.exterior.coords) @ ax; t0, t1 = tt.min(), tt.max(); core_ = g.buffer(-5.5).buffer(5.5, join_style='mitre'); nubs = g.difference(core_.buffer(.05)); nx = np.array([-ax[1], ax[0]]); mid = DC @ nx
    def top(x, z):
        t = ((x * ax[0] + z * ax[1]) - t0) / (t1 - t0); w = abs(x * nx[0] + z * nx[1] - c @ nx); k = min(1, max(0, (t - .45) / .3)); k = k * k * (3 - 2 * k); e = min(1, max(0, (t - .78) / .22)); return G + 10.6 + 5.2 * k - 4.2 * e * e - min(1, w / 42) ** 2 * 2.6 * k
    s.wall(core_, G - .5, G + 4.2, 'conc'); s.wall(core_, G + 4.2, G + 8.4, 'cw', v0=G + 4.2)
    for q in polys(core_):                                                     # (the wall between the glass and the roof, as high as the roof is there; every 15 m a door for the vehicles)
        r = ring(q.exterior.coords)
        for a, e in zip(r, r[1:] + r[:1]):
            L = math.dist(a, e); m = max(1, int(L // 5)); d = np.subtract(e, a) / max(L, .01)
            for i in range(m):
                p, w = np.array(a) + d * L * i / m, np.array(a) + d * L * (i + 1) / m; h0, h1 = top(*p) - .5, top(*w) - .5; hi = max(h0, h1) - G > 11.6; y0 = G + 8.4; s.face([(w[0], y0, w[1]), (p[0], y0, p[1]), (p[0], h0, p[1]), (w[0], h1, w[1])], W3, 'cw' if hi else 'panel', [(-(i + 1) * L / m / 6, .0), (-i * L / m / 6, .0), (-i * L / m / 6, (h0 - y0) / 4.2), (-(i + 1) * L / m / 6, (h1 - y0) / 4.2)])
            for t in np.arange(6, L - 4, 13): p = np.array(a) + d * t; s.boxat(p, d, (0, -.06), (4, .1), G, G + 3.5, '#6d767b' if int(t) % 2 else '#39434a', 'met'); s.boxat(p, d, (-.4, -1.6), (4.4, .1), G + 3.7, G + 3.85, '#c9cccb', 'white')
    R = core_.buffer(2.6, join_style='mitre', mitre_limit=1.5); s.flat(R, 0, 'seam', fn=top, cut=6.); s.flat(R, 0, 'white', W3 * .8, False, fn=lambda x, z: top(x, z) - .75, cut=12.)
    for q in polys(R):
        r = ring(shapely.segmentize(q, 6).exterior.coords)
        for a, e in zip(r, r[1:] + r[:1]): h0, h1 = top(*a), top(*e); s.face([(e[0], h1 - .8, e[1]), (a[0], h0 - .8, a[1]), (a[0], h0 + .12, a[1]), (e[0], h1 + .12, e[1])], '#dfddd3', 'white')
    s.wall(nubs, G + 3.6, G + 7.6, 'panel'); s.flat(nubs, G + 7.6, 'roof'); s.flat(nubs, G + 3.6, 'conc', W3 * .7, False)
    for q in polys(nubs): p = q.centroid; s.tube([(p.x, G - .4, p.y), (p.x, G + 3.6, p.y)], .5, '#b9b5ab', 10, 'plain', False)
    L = t1 - t0; [s.boxat(ax * (t0 + L * f) + nx * (c @ nx), ax, (-5, -1.4), (5, 1.4), G + 10.4, G + 12.3, '#c5caca') for f in (.12, .3) if core_.contains(Point(ax * (t0 + L * f) + nx * (c @ nx)).buffer(2))]
def tower(s, b):                                                              # (the new control tower, 102 m: a shaft drawn in at its waist and opening to a crown, upright ribs, a slit of windows that turns, two drums, the cab)
    G = b['g']; c = np.array(poly(b).centroid.coords[0]); n = 48; R = [(-.5, 10.1), (3, 10.0), (12, 9.2), (25, 8.0), (40, 7.25), (52, 7.2), (63, 7.7), (72, 8.6), (79, 9.6), (83, 10.3), (85, 10.5)]; y = np.linspace(-.5, 85, 30); r = np.interp(y, *zip(*R)); f = lambda a: 1 - .10 * max(0, math.cos(2 * a)) ** 2
    pt = lambda a, k, d=0: (c[0] + (r[k] * f(a) + d) * math.cos(a), G + y[k], c[1] + (r[k] * f(a) + d) * math.sin(a))
    for k in range(len(y) - 1):
        for i in range(n):
            a0, a1 = [2 * pi * q / n for q in (i, i + 1)]; V = [pt(a1, k), pt(a0, k), pt(a0, k + 1), pt(a1, k + 1)]; tw = (a0 - y[k] * .012 - 2.4) % (2 * pi); m = 'cw' if tw < .42 and y[k] > 5 else 'panel'; s.face(V, W3, m, [(-(i + 1) / 4, y[k] / 3), (-i / 4, y[k] / 3), (-i / 4, y[k + 1] / 3), (-(i + 1) / 4, y[k + 1] / 3)])
    for i in range(0, n, 2): a = 2 * pi * i / n; s.tube([pt(a, k, .05) for k in range(0, len(y), 2)], .11, '#d9dcdc', 4, 'met', False)
    at = (c[0], G, c[1]); s.lathe([(10.5 * .93, 85), (10.9, 85.4), (10.9, 86.3), (7.6, 86.3)], '#d5d8d7', n, 'white', at=at); s.lathe([(7.6, 86.3), (7.6, 90.2)], '#c9cdcd', 36, 'white', at=at); s.lathe([(7.64, 87.3), (7.64, 89.3)], '#1c2b33', 36, 'met', at=at)
    d = (-.5, .87); o = (c[0] + d[0] * 3.4, G, c[1] + d[1] * 3.4); s.lathe([(0, 90.2), (11.2, 90.2), (11.4, 90.5), (11.4, 91.1), (0, 91.1)], '#dfe2e1', 40, 'white', at=o); [s.tube([(o[0] + 11.1 * math.cos(a), G + 91.1, o[2] + 11.1 * math.sin(a)), (o[0] + 11.1 * math.cos(a), G + 92.2, o[2] + 11.1 * math.sin(a))], .04, '#b9bebf', 4, 'met', False) for a in np.linspace(0, 2 * pi, 30)[:-1]]; s.lathe([(11.13, 92.15), (11.13, 92.25)], '#b9bebf', 40, 'met', at=o)
    s.lathe([(6.9, 91.1), (6.9, 93)], '#cfd3d2', 32, 'white', at=at); s.lathe([(7.0, 93), (8.3, 96.9)], '#22343d', 24, 'met', at=at); [s.tube([(c[0] + 7.02 * math.cos(a), G + 93, c[1] + 7.02 * math.sin(a)), (c[0] + 8.33 * math.cos(a), G + 96.9, c[1] + 8.33 * math.sin(a))], .09, '#e1e4e3', 4, 'white', False) for a in np.linspace(0, 2 * pi, 25)[:-1]]
    s.lathe([(8.3, 96.9), (9.2, 97.1), (9.2, 97.7), (6, 98.3), (0, 98.5)], '#dfe2e1', 32, 'white', at=at); s.lathe([(2.2, 98.4), (2.2, 100.2), (0, 100.3)], '#c9cdcd', 16, 'white', at=at)
    for k, (a, h) in enumerate(((0, 5.5), (1, 3.4), (2.2, 4.2), (3.3, 3), (4.4, 5), (5.4, 2.8))): p = (c[0] + 4.6 * math.cos(a), c[1] + 4.6 * math.sin(a)); s.tube([(p[0], G + 98, p[1]), (p[0], G + 98 + h, p[1])], .06, '#e4532c' if k % 2 else '#e9e9e4', 5, 'plain')
    s.lathe([(0, 100.3), (1.1, 100.9), (1.2, 101.5), (.8, 102), (0, 102.2)], '#f0f0ec', 14, 'white', at=at); s.boxat(c, (.86, .5), (-16, -9), (-7, 9), G - .5, G + 6.5, W3, 'panel'); s.boxat(c, (.86, .5), (-15.5, -9.06), (-8, 9.06), G + 2.2, G + 5.2, W3, 'cw')
def oldtower(s, b):
    G = b['g']; g = poly(b); c = np.array(g.centroid.coords[0]); u = edge(g); q = lambda w: Polygon([c + np.array(u) * x * w + np.array((-u[1], u[0])) * z * w for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); s.wall(q(3.7), G - .5, G + 28, 'conc', W3 * 1.25); s.slab(q(4.6), G + 28, G + 31, 'conc', W3 * 1.25); s.wall(q(4.63), G + 29, G + 30.3, 'cw'); s.slab(q(5.4), G + 31, G + 31.3, 'white', W3 * .9)
    at = (c[0], G, c[1]); s.lathe([(4.3, 31.3), (4.3, 32.4)], '#e6e5dc', 8, 'white', at=at); s.lathe([(4.3, 32.4), (5.3, 35.6)], '#22343d', 8, 'met', at=at); s.lathe([(5.3, 35.6), (5.8, 35.7), (5.8, 36.3), (0, 36.6)], '#e6e5dc', 8, 'white', at=at); s.boxat(c, u, (-2, -2), (2, 2), G + 36.4, G + 38.4, '#b3422c'); [s.tube([(c[0] + x, G + 36.4, c[1] + z), (c[0] + x, G + 36.4 + h, c[1] + z)], .05, '#b3422c', 5, 'plain') for x, z, h in ((2.6, 2.6, 5), (-2.6, 2.6, 4), (2.6, -2.6, 3.4), (0, 0, 6))]
# (the car parks of many storeys, their raised walks and the barriers: make_parking.py)
def canopy(s, b):
    g = poly(b); G = b['g1']; h = 5 if b['h'] <= 5 or g.area < 3000 else 8; s.slab(g, G + h, G + h + .45, 'white', hexc('#d9dcdc'), mt='seam'); u = np.array(edge(g)); c = np.array(g.centroid.coords[0]); m = g.minimum_rotated_rectangle; L = max(LineString(m.exterior.coords[:2]).length, LineString(m.exterior.coords[1:3]).length); W = m.area / L; v = np.array((-u[1], u[0]))
    for i in range(-int(L // 2 // 11), int(L // 2 // 11) + 1):
        for j in ([0] if W < 9 else [-W / 2 + 2, W / 2 - 2]): p = c + u * i * 11 + v * j; g.contains(Point(p)) and s.tube([(p[0], G - .4, p[1]), (p[0], G + h, p[1])], .17, '#b9bebf', 8, 'met', False)
def gate(s, b):                                                                # (a checkpoint's roof: columns round its edge, wherever no lane runs, a deep fascia, lights under it)
    g = poly(b); G = b['g1']; h = 5; s.slab(g, G + h, G + h + .6, 'white', hexc('#d9dcdc'), mt='seam'); u = np.array(edge(g)); s.slab(g.buffer(.06).difference(g.buffer(-.25)), G + h - .12, G + h + .78, 'plain', hexc('#39566b'), mt='plain')
    A = []; x0, z0, x1, z1 = g.bounds
    for i in range(int(x0 // 500), int(x1 // 500) + 1):
        for j in range(int(z0 // 500), int(z1 // 500) + 1): f = f'{ROOT}/tools/tlv/raw-ap/cells/{i}_{j}.pkl'; A.append(pickle.load(open(f, 'rb'))['A'])
    A = shapely.union_all(A).buffer(.75); r = g.buffer(-.7).exterior; last = None; P = []
    for q in np.arange(0, r.length, .5):
        p = r.interpolate(q)
        if not A.contains(p) and all(p.distance(o) > 6.5 for o in P): P.append(p)
    for p in P:
        s.tube([(p.x, G - 1.2, p.y), (p.x, G + h, p.y)], .16, '#c3c8c9', 10, 'met', False); s.tube([(p.x, G - 1.2, p.y), (p.x, G + .95, p.y)], .2, '#e0b21c', 10, 'plain', False)
    c = np.array(g.centroid.coords[0]); v = np.array((-u[1], u[0]))
    for i in range(-4, 5):
        for j in (-1, 0, 1):
            t = c + u * i * 6 + v * j * 7
            if g.buffer(-1.2).contains(Point(t)): s.boxat(t, tuple(u), (-.75, -.16), (.75, .16), G + h - .07, G + h + .02, '#ffffff', 'lit')
def station(s, b):                                                             # (an island platform: stone edge with its yellow line, a seamed roof on columns with lights under it, benches, the name on boards, two glass heads of the stairs up to the hall)
    g = poly(b); y = b['g']; p = y + 1.06; s.slab(g, y - .6, p, 'stone', hexc('#bdb8ad'), mt='plain'); u = np.array(edge(g)); v = np.array((-u[1], u[0])); m = g.minimum_rotated_rectangle; c = np.array(m.centroid.coords[0]); q = np.array(m.exterior.coords); a = np.hypot(*(q[1] - q[0])), np.hypot(*(q[2] - q[1])); L, W = max(a), min(a); W = g.area / L
    for z0, z1, col, up in ((.7, .95, '#e3b51d', .006), (.0, .35, '#d9d6cd', .006)):
        r = g.buffer(-z0).difference(g.buffer(-z1)); s.flat(r, p + up, 'plain', col) if not r.is_empty else 0
    s.slab(g.buffer(-.6), p + 4.0, p + 4.25, 'white', hexc('#d7dbdb'), mt='seam')
    for i in range(-int(L / 2 // 12) + 1, int(L / 2 // 12)):
        w = c + u * i * 12; s.tube([(w[0], p, w[1]), (w[0], p + 4.0, w[1])], .2, '#c6cbcc', 10, 'met', False)
        for k in (-3, 3): t = w + u * k; g.contains(Point(t)) and s.boxat(t, tuple(u), (-1.1, -.24), (1.1, .24), p + .42, p + .5, '#7b5a3a')
        for k in (-W * .22, W * .22): t = w + v * k + u * 6; g.buffer(-.8).contains(Point(t)) and s.boxat(t, tuple(u), (-1.6, -.09), (1.6, .09), p + 3.9, p + 3.99, '#fff3d6', 'lit')
        if i % 7 == 0:
            for sg in (1, -1): t = w + u * 5; s.boxat(t, tuple(u), (-1.7, -.06), (1.7, .06), p + 2.5, p + 3.1, '#1d3f7c'); sign(s, 'BEN GURION AIRPORT', .26, tuple(t + v * sg * .08), tuple(u * (1 if sg < 0 else -1)), p + 2.7, '#f4f6f6')
    for k in (-L * .28, L * .22): t = c + u * k; s.boxat(t, tuple(u), (-4.5, -1.5), (4.5, 1.5), p, p + 2.5, '#24343c', 'met'); s.boxat(t, tuple(u), (-4.6, -1.6), (4.6, 1.6), p + 2.5, p + 2.7, '#c9cecf', 'met')
TINT = ['#ffffff', '#f4ead8', '#e8eef0', '#f2f0e6', '#dfe6e4']
def shed(s, b):                                                                # (a cargo or service hall: ribbed walls on a concrete foot, a row of shutters on its long sides, skylights, an office corner)
    g = poly(b); G = b['g']; H = b['g1'] + max(5.5 if b.get('out') else 8.5, min(b['h'], 15)); dh = min(5, H - b['g1'] - 1.2); rg = random.Random(b['id']); t = hexc(rg.choice(TINT)); s.wall(g, G - .6, G + 1.6, 'conc'); s.wall(g, G + 1.6, H, 'corr', t); s.flat(g.buffer(-.3), H - .5, 'seam' if g.area < 9000 else 'roof', t); s.slab(g.difference(g.buffer(-.3)), H - .9, H + .35, 'white', hexc('#c5cacb'), under=False); r = ring(b['o']); u = np.array(edge(g)); stripe = rg.choice(['#3f6f95', '#7a8489', '#4f7f6a', '#a4643c'])
    for a, e in zip(r, r[1:] + r[:1]):
        L = math.dist(a, e); d = np.subtract(e, a) / max(L, .01)
        if L < 14: continue
        s.boxat(a, d, (0, -.05), (L, .05), H - 1.9, H - 1.1, stripe)
        if abs(d @ u) > .9:
            for k in np.arange(4, L - 8, 9 if g.area > 5000 else 11): p = np.array(a) + d * k - np.array((-d[1], d[0])) * .07; s.quad(tuple(p), tuple(p + d * 5), b['g1'], b['g1'] + dh, 'door', v0=b['g1']); s.boxat(p, d, (-.3, -2.2), (5.3, 0), b['g1'] + dh + .1, b['g1'] + dh + .3, '#aab0b2', 'met')
        else: k0 = L * .1; p = np.array(a) - np.array((-d[1], d[0])) * .08; s.quad(tuple(p + d * k0), tuple(p + d * min(L - 2, k0 + 18)), G + 1.8, G + 6, 'cw', v0=G + 1.8)
    c = np.array(g.centroid.coords[0]); v = np.array((-u[1], u[0]))
    for i in range(-14, 15):
        for j in range(-8, 9): p = c + u * i * 13 + v * j * 11; (i + j) % 2 == 0 and g.buffer(-3).contains(Point(p).buffer(2.5)) and s.boxat(p, tuple(u), (-2.4, -.8), (2.4, .8), H - .5, H - .15, '#dfeaee', 'met')
    s.roofkit(g, H - .5, rg, 2600)
def onwall(s, p0, d, o_):                                                      # (pieces on a wall: along a0..a1, out from t0 to t, y0..y1; only the faces one can see)
    n = (-d[1] * o_, d[0] * o_); pt = lambda a, t, y: (p0[0] + d[0] * a + n[0] * t, y, p0[1] + d[1] * a + n[1] * t)
    def quad(v, c, m): v = v if o_ > 0 else v[::-1]; s.face(v, c, m, [(0, 0), (1, 0), (1, 1), (0, 1)])
    def bx(a0, a1, t, y0, y1, c, m='plain', t0=0):
        c = hexc(c); quad([pt(a0, t, y0), pt(a0, t, y1), pt(a1, t, y1), pt(a1, t, y0)][::-1], c, m)
        if t - t0 > .1:
            quad([pt(a0, t0, y0), pt(a0, t0, y1), pt(a0, t, y1), pt(a0, t, y0)][::-1], c, m); quad([pt(a1, t, y0), pt(a1, t, y1), pt(a1, t0, y1), pt(a1, t0, y0)][::-1], c, m); quad([pt(a0, t, y1), pt(a0, t0, y1), pt(a1, t0, y1), pt(a1, t, y1)][::-1], c, m)
            if y0 > 1.5 and t - t0 > .3: quad([pt(a0, t, y0), pt(a1, t, y0), pt(a1, t0, y0), pt(a0, t0, y0)][::-1], c * .8, m)
    return bx
def hangar(s, b):                                                              # (a great door of sliding leaves on one end, an arched roof)
    g = poly(b); G = b['g']; m = g.minimum_rotated_rectangle; C = np.array(m.exterior.coords)[:4]; e = C[1] - C[0]; f = C[3] - C[0]; (e, f, o) = (e, f, C[0]) if np.hypot(*e) >= np.hypot(*f) else (f, e, C[0]); L, W = np.hypot(*e), np.hypot(*f); u, v = e / L, f / W; h = b['g1'] + max(11, min(b['h'], 17)); rise = W * .09; N = 12; P = lambda a, t: tuple(o + u * a + v * t); arc = lambda t: h + rise * math.sin(pi * t / W)
    cc = u[0] * v[1] - u[1] * v[0] > 0
    for i in range(N):
        t0, t1 = W * i / N, W * (i + 1) / N; q = [P(0, t0), P(L, t0), P(L, t1), P(0, t1)]; y = [arc(t0), arc(t0), arc(t1), arc(t1)]; V = [(p[0], k, p[1]) for p, k in zip(q, y)]; s.face(V[::-1] if cc else V, W3, 'seam', ([(0, t0 / 4), (L / 4, t0 / 4), (L / 4, t1 / 4), (0, t1 / 4)])[::-1 if cc else 1])
        for a, k in ((0, 0), (L, 1)): p, r = P(a, t0), P(a, t1); V = [(p[0], h, p[1]), (r[0], h, r[1]), (r[0], arc(t1), r[1]), (p[0], arc(t0), p[1])]; s.face(V if bool(k) != cc else V[::-1], W3 * .95, 'corr', [(t0 / 3, 0), (t1 / 3, 0), (t1 / 3, .5), (t0 / 3, .5)])
    s.wall(Polygon([P(0, 0), P(L, 0), P(L, W), P(0, W)]), G - .6, h, 'corr')
    # (its other walls: a concrete foot, a frame every bay, a row of high windows, a colour's line, doors for people, pipes from the gutter)
    rg = random.Random(b['id']); col = rg.choice(['#3f6f95', '#7a848a', '#4b7a63', '#a5573c']); base = b['g1']
    for p0, d, ln, door in ((P(0, 0), u, L, 0), (P(0, 0), v, W, 1), (P(L, 0), v, W, 2)):
        nn = np.array((-d[1], d[0])); o_ = -1 if nn @ (np.array(P(L / 2, W / 2)) - np.array(p0)) > 0 else 1; bx = onwall(s, p0, d, o_)
        bx(0, ln, .06, G - .6, base + 1.1, '#9b9a95'); bx(0, ln, .05, h - 1.7, h - 1.0, col); n = max(2, round(ln / 7.5)); w = ln / n
        for k in range(n + 1): a = min(max(k * w, .2), ln - .2); bx(a - .16, a + .16, .24, base + 1.1, h - .1, '#b4bcbf', 'met')
        for k in range(n):
            if h - base > 9: bx(k * w + .7, k * w + w - .7, .09, h - 4.3, h - 2.5, '#22313a', 'met'); [bx(k * w + .7 + (w - 1.4) * q / 3 - .03, k * w + .7 + (w - 1.4) * q / 3 + .03, .13, h - 4.3, h - 2.5, '#c3c8c9') for q in range(4)]
            if k % 4 == 1: bx(k * w + 2, k * w + 3.1, .12, base, base + 2.2, '#4c585e'); bx(k * w + 1.7, k * w + 3.4, 1.0, base + 2.45, base + 2.55, '#aab0b2', 'met')
            if k % 4 == 3 and w > 6: bx(k * w + 1.2, k * w + 5.2, .1, base, base + 4.2, '#8d979c'); [bx(k * w + 1.2, k * w + 5.2, .14, base + q * .6, base + q * .6 + .05, '#6e787d') for q in range(1, 7)]
        if not door: bx(-.3, ln + .3, .38, h - .12, h + .1, '#aeb6b8', 'met')
    # (the great door: eight leaves on two rails, each a frame with cross-bars and a row of panes, a small door in one of them)
    d = u; p0 = P(0, W); nn = np.array((-d[1], d[0])); o_ = -1 if nn @ (np.array(P(L / 2, W / 2)) - np.array(p0)) > 0 else 1; bx = onwall(s, p0, d, o_)
    D0, D1, w = L * .05, L * .95, L * .9 / 8; H1 = h - 1.6; bx(D0 - .3, D1 + .3, .75, H1, H1 + .55, '#8d979c', 'met'); bx(D0 - .3, D1 + .3, .7, G - .4, base + .05, '#8b8a86'); bx(0, L, .05, H1 + .75, h - .1, col)
    for a0, a1 in ((0, D0 - .3), (D1 + .3, L)): bx(a0, a1, .06, G - .6, base + 1.1, '#9b9a95')
    for k in range(8):
        a = D0 + k * w; t = .5 if k % 2 else .25; c = '#aab5ba' if k % 2 else '#b9c2c5'; bx(a, a + w - .04, t, base + .05, H1, c, 'met'); e = t + .06; n = max(2, round((H1 - base) / 2.6))
        for q in (a, a + w - .26): bx(q, q + .22, e, base + .05, H1, '#8c979d', 'met', t)
        for q in range(n + 1): y = base + .05 + (H1 - base - .25) * q / n; bx(a + .22, a + w - .26, e, y, y + .16, '#8c979d', 'met', t)
        y = base + .05 + (H1 - base - .25) * (n - 2) / n + .35; m_ = max(2, round(w / 1.5)); ww = (w - .9) / m_
        for q in range(m_): bx(a + .45 + q * ww, a + .45 + q * ww + ww - .14, t + .03, y, y + 1.5, '#1f2f38', 'met', t)
        if k == 2: bx(a + w / 2 - .5, a + w / 2 + .5, t + .05, base + .08, base + 2.15, '#55636a', 'plain', t)
def punched(s, r, y0, n, wide):                                              # (rows of windows, each with its sill; a tall glass strip by the stairs)
    for a, e in zip(r, r[1:] + r[:1]):
        L = math.dist(a, e); d = np.subtract(e, a) / max(L, .01)
        if L < 4: continue
        st, w = (4.8, 1.75) if wide else (3.2, .8); m = int((L - 1.2) // st); k0 = m // 2 if L > 26 else -1
        for i in range(m):
            q = np.array(a) + d * (L / 2 + (i - (m - 1) / 2) * st)
            if i == k0: s.quad(tuple(q - d * 1.4 - np.array((-d[1], d[0])) * .08), tuple(q + d * 1.4 - np.array((-d[1], d[0])) * .08), y0 - .3, y0 + n * 3.6 - .5, 'cw', v0=y0); continue
            for f in range(n):
                y = y0 + 3.6 * f; s.quad(tuple(q - d * w - np.array((-d[1], d[0])) * .05), tuple(q + d * w - np.array((-d[1], d[0])) * .05), y + .95, y + 2.75, 'cw', v0=y); s.boxat(q, d, (-w - .1, -.16), (w + .1, .02), y + .84, y + .95, '#d9d4c6')
def corner(s, r, y, H):                                                        # (a stone tower at the longest front's end, a little proud of it)
    i = max(range(len(r)), key=lambda i: math.dist(r[i], r[(i + 1) % len(r)])); a, e = r[i], r[(i + 1) % len(r)]; d = np.subtract(e, a) / math.dist(a, e); n = np.array((-d[1], d[0])); P = [np.array(a) + d * x + n * z for x, z in ((-.3, -.6), (7.2, -.6), (7.2, 5), (-.3, 5))]; g = shapely.Polygon([tuple(p) for p in P]); g = shapely.geometry.polygon.orient(g, 1); s.wall(g, y, H, 'stone'); s.flat(g, H, 'white')
def office(s, b):                                                             # (floors of window bands, a stone foot, a glass entrance, plant on the roof)
    g = poly(b); G = b['g']; n = max(2, round(min(b['h'], 60 if b.get('out') else 24) / 3.6)) if not b['lv'] else min(int(b['lv']), 22); H = b['g1'] + n * 3.6; rg = random.Random(b['id']); t = hexc(rg.choice(TINT)); q_ = rg.random(); m = 'cw' if q_ < .2 else 'ribbon' if q_ < .5 else 'stone' if q_ < .78 else 'white'; s.wall(g, G - .6, b['g1'] + 3.6, 'stone'); s.wall(g, b['g1'] + 3.6, H, m, t if m != 'white' else hexc('#f4f3ee'), v0=b['g1'] + 3.6)
    if m in ('stone', 'white'): punched(s, ring(b['o']), b['g1'] + 3.6, n - 1, rg.random() < .5)      # (stone or plaster with windows of their own, as most of Airport City's houses)
    elif q_ < .1 or .2 <= q_ < .3: corner(s, ring(b['o']), b['g1'], H + 1.6)
    s.wall(g, H, H + 1.1, 'panel'); s.flat(g, H, 'roof'); s.flat(g.difference(g.buffer(-.3)), H + 1.1, 'white'); s.roofkit(g, H, rg, 260); r = ring(b['o']); L = [math.dist(a, e) for a, e in zip(r, r[1:] + r[:1])]
    for i in sorted(range(len(r)), key=lambda q: -L[q])[:2]:
        a, e = r[i], r[(i + 1) % len(r)]; d = np.subtract(e, a) / L[i]; p = np.array(a) - np.array((-d[1], d[0])) * .07; [s.quad(tuple(p + d * k), tuple(p + d * min(L[i], k + 3)), b['g1'] + .9, b['g1'] + 2.9, 'cw', v0=b['g1']) for k in np.arange(3, L[i] - 5, 5)]; q = np.array(a) + d * L[i] / 2; s.boxat(q, d, (-3.5, -3), (3.5, 0), b['g1'] + 3, b['g1'] + 3.3, '#dfe2e2', 'white'); s.boxat(q, d, (-3, -.14), (3, 0), b['g1'], b['g1'] + 2.9, '#14212a', 'met')
def flats(s, b):                                                              # (a block of flats: floors of plaster with windows, balconies with glass rails in columns, a lobby, heaters and tanks on the roof)
    g = poly(b); G = b['g']; Y = b['g1']; n = max(2, round(b['h'] / 3.1)) if not b['lv'] else int(b['lv']); H = Y + n * 3.1; rg = random.Random(b['id']); t = hexc(rg.choice(['#f4ecdc', '#efe6d2', '#f6f3ea', '#e9dcc0'])); r = ring(b['o']); s.wall(g, G - .6, Y + 3.1, 'stone'); s.wall(g, Y + 3.1, H, 'plain', hexc('#d8ccb4') * t); s.wall(g, H, H + 1, 'plain', hexc('#cfc3aa') * t); s.flat(g, H, 'roof'); s.flat(g.difference(g.buffer(-.25)), H + 1, 'white'); s.roofkit(g, H, rg, 120)
    for a, e in zip(r, r[1:] + r[:1]):
        L = math.dist(a, e); d = np.subtract(e, a) / max(L, .01)
        if L < 3: continue
        m = max(1, int(L // 3.4)); bal = {i for i in range(m) if L > 9 and i % 3 == 1}
        for i in range(m):
            q = np.array(a) + d * L * (i + .5) / m
            for f in range(n):
                y = Y + 3.1 * f
                if i in bal and f: s.boxat(q, d, (-1.55, -1.5), (1.55, 0), y - .12, y + .08, '#d9d3c4'); s.boxat(q, d, (-1.55, -1.5), (1.55, -1.44), y + .08, y + 1.1, '#8ea4ab', 'met'); s.boxat(q, d, (-1.1, -.04), (1.1, .02), y + .1, y + 2.35, '#1d2a31', 'met')
                else: s.boxat(q, d, (-.75, -.05), (.75, .02), y + .95, y + 2.3, '#1d2a31' if (i * 7 + f * 3 + len(r)) % 4 else '#b9b6ab', 'met'); s.boxat(q, d, (-.85, -.12), (.85, .02), y + .86, y + .95, '#e2ddd0'); (i + f * 2) % 5 == 0 and s.boxat(q, d, (1, -.4), (1.65, 0), y + .7, y + 1.25, '#d5d8d8')
def t1(s, b):                                                                 # (terminal 1, the old one: a long low house in several wings, the front's white ribs and its canopy, the apron side's halls)
    g = poly(b); G = b['g']; Y = b['g1']; H = Y + 11.5; s.wall(g, G - .6, Y + 4.2, 'stone'); s.wall(g, Y + 4.2, H, 'ribbon', hexc('#f6f4ee'), v0=Y + 4.2); s.wall(g, H, H + 1.2, 'panel'); s.flat(g, H, 'roof'); s.flat(g.difference(g.buffer(-.4)), H + 1.2, 'white'); s.roofkit(g, H, random.Random(2), 420); r = ring(b['o']); u = np.array(edge(g)); c = np.array(g.centroid.coords[0]); v = np.array((-u[1], u[0]))
    for a, e in zip(r, r[1:] + r[:1]):
        L = math.dist(a, e); d = np.subtract(e, a) / max(L, .01)
        if L < 24: continue
        p = np.array(a) - np.array((-d[1], d[0])) * .08; s.quad(tuple(p + d * 2), tuple(p + d * (L - 2)), Y, Y + 4.2, 'cw', v0=Y); s.boxat(a, d, (1, -6.5), (L - 1, .1), Y + 4.3, Y + 4.75, '#e4e7e6', 'white'); [s.tube([(*(a + d * k - np.array((-d[1], d[0])) * 5.8)[:1], Y - .3, (a + d * k - np.array((-d[1], d[0])) * 5.8)[1]), (*(a + d * k - np.array((-d[1], d[0])) * 5.8)[:1], Y + 4.3, (a + d * k - np.array((-d[1], d[0])) * 5.8)[1])], .16, '#dfe2e2', 8, 'white', False) for k in np.arange(3, L - 2, 8)]; [s.boxat(np.array(a) + d * k, d, (-.14, -.5), (.14, 0), Y + 4.8, H + .8, '#f1f2ef', 'white') for k in np.arange(3, L - 2, 3)]
    for t in (-110, -40, 30, 100):
        p = c + u * t; q = Point(p).buffer(16, 4).intersection(g); q.area > 300 and (s.wall(q, H, H + 4, 'cw', v0=H), s.slab(q.buffer(1.2), H + 4, H + 4.5, 'white', hexc('#dfe2e2'), mt='seam'))
FN = dict(station=station, hall=hall, core=core, dish=dish, pier=pier, tower=tower, oldtower=oldtower, garage=lambda s, b: 0, ramp=lambda s, b: 0, canopy=canopy, gate=gate, shed=shed, hangar=hangar, office=office, t1=t1, flats=flats)
def bake(o):                                                                  # (the sky's shade into the vertices)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 8 if FAST else 32; w = bpy.data.worlds.new('A'); sc.world = w; w.light_settings.distance = 9; me = o.data; col = me.color_attributes['Col']; base = np.zeros(len(me.loops) * 4, np.float32); col.data.foreach_get('color', base); ao = me.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = ao
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='AO'); a = np.zeros(len(me.loops) * 4, np.float32); ao.data.foreach_get('color', a); a = a.reshape(-1, 4); b = base.reshape(-1, 4); b[:, :3] *= (.35 + .65 * np.clip(a[:, :1] * 1.15, 0, 1)); col.data.foreach_set('color', b.ravel()); me.color_attributes.remove(ao); me.color_attributes.active_color = me.color_attributes['Col']
GR = dict(t3=['hall', 'core', 'dish', 'pier', 'tower', 'oldtower'])
def groups():
    G = {'t3': []}; 
    for b in BL:
        c = poly(b).centroid
        if b['k'] in GR['t3']: G['t3'].append(b); continue
        G.setdefault('%d_%d' % (c.x // 1000, c.y // 1000), []).append(b)
    return G
idx = {}
if 1:                                                                         # (the walls' pictures: a small plate of each)
    s = B(); [s.flat(box(i * 2, 0, i * 2 + 1, 1), 0, k) for i, k in enumerate(T)]; o = s.ob('b_walls', M, 35); export(OUT + 'b_walls.glb', [o]); bpy.data.objects.remove(o)
bpy.ops.mesh.primitive_plane_add(size=9000, location=(CEN[0], -CEN[2], 12)); gnd = bpy.context.object; only = [a[7:] for a in sys.argv if a.startswith('--only=')]
for name, L in groups().items():
    if only and name not in only: continue
    s = B(); c = np.mean([poly(b).centroid.coords[0] for b in L], 0).round() if name != 't3' else np.array((9300., 8300.)); gnd.location.z = min(b['g'] for b in L) - .3
    for b in L: FN[b['k']](s, b)
    for m, p in s.P.items(): p[0] = [(x - c[0], y, z - c[1]) for x, y, z in p[0]]
    gnd.location.x, gnd.location.y = 0, 0; o = s.ob('b_' + name, M, 35); bake(o); real = list(o.data.materials); [o.data.materials.__setitem__(i, STUB[m.name[4:]]) for i, m in enumerate(real) if m.name.startswith('abt_')]; export(OUT + 'b_' + name + '.glb', [o]); [o.data.materials.__setitem__(i, m) for i, m in enumerate(real)]; R = max(np.hypot(v.co.x, v.co.y) for v in o.data.vertices); idx[name] = [float(c[0]), float(c[1]), round(float(R))]
    print(name, len(L), 'houses', sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangles', os.path.getsize(OUT + 'b_' + name + '.glb') // 1024, 'KB', flush=True); o.location = (c[0], -c[1], 0)
if not only: json.dump(idx, open(OUT + 'blds.json.txt', 'w'))
def shots():
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1400, 760; sc.cycles.samples = 20; sc.view_settings.view_transform = 'AgX'; w = bpy.data.worlds.new('S'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .7, .95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9; sun = bpy.data.objects.new('S', bpy.data.lights.new('S', 'SUN')); sun.data.energy = 4; sun.rotation_euler = (.75, 0, -.5); sc.collection.objects.link(sun); cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); cam.data.clip_end = 9000; sc.collection.objects.link(cam); sc.camera = cam; gnd.location = (CEN[0], -CEN[2], 13.3); from mathutils import Vector as V; sc.render.image_settings.file_format = 'JPEG'
    for n, p, t, l in (('air', (9000, 330, 8900), (9290, 20, 8240), 30), ('front', (9010, 42, 8690), (9120, 28, 8540), 24), ('tower', (9000, 20, 8290), (9090, 52, 8400), 20), ('apron', (9560, 22, 7900), (9380, 24, 8110), 26), ('cargo', (11900, 120, 9500), (12060, 22, 9200), 26), ('t1', (11560, 70, 9390), (11430, 22, 9150), 26)):
        cam.location = (p[0], -p[2], p[1]); cam.data.lens = l; cam.rotation_euler = (V((t[0], -t[2], t[1])) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = RD + '/' + n + '.jpg'; bpy.ops.render.render(write_still=True)
if RD: shots()

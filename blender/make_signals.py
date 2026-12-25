"""The street's lights as they stand in Tel Aviv: tools/test/bvenv/bin/python blender/make_signals.py [--renders DIR]  ->  city/assets/signals.glb
Shapes from photographs: the player's own of the crossing of HaShalom and Begin (square grooved aluminium poles, heads hung on an arm with a
tie rod, turquoise walking man), and Wikimedia Commons' of Weizman Street (March 2024: round galvanised pole, black heads, deep tunnel visors),
Givatayim (January 2024: white rim round the back board, a head on an arm over the lane) and Petah Tikva (May 2024). Nothing of them is in the
game: the textures are made here (one atlas: colour, normal, roughness/metal; one of the lenses).
Nodes, +z toward the coming cars: Signal (a post, one head), SignalArm (a tall pole, an arm over the lanes toward -x, two heads), PedHead (a
pedestrians' head on its bracket and the push button, hung on either pole, +z toward who crosses), PedPole (its own post where no light's
is near), Lamp (the light 2.05 m out and 7.3 m up),
LampD (one each way). Lenses are meshes of their own by material: LensRed, LensAmber, LensGreen, PedRed, PedGreen; LampGlow lights at night."""
import bpy, math, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, '..', 'city', 'assets', 'signals.glb'); T = '/tmp/sgtex'; os.makedirs(T, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); rg = np.random.default_rng(7)
# ---- the textures. The atlas is four strips that repeat upward every 2 m: 0 a grooved pole's face, 1 galvanised steel, 2 black plastic, 3 small parts (cells)
N = 1024; S = N // 4
def noise(w, h, cx, cy, wrap=True):                # (smooth noise, repeating)
    g = rg.random((cy, cx)); y = np.arange(h) * cy / h; x = np.arange(w) * cx / w; y0, x0 = y.astype(int), x.astype(int); fy, fx = (y - y0)[:, None], (x - x0)[None]; fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = lambda i, j: g[np.ix_((y0 + i) % cy, (x0 + j) % cx)]; return (a(0, 0) * (1 - fx) + a(0, 1) * fx) * (1 - fy) + (a(1, 0) * (1 - fx) + a(1, 1) * fx) * fy
def spangle(w, h, n):                              # (zinc's crystals: each its own grey)
    p = rg.random((n, 2)) * (h, w); v = rg.random(n); yy, xx = np.mgrid[0:h, 0:w]; best = np.full((h, w), 1e9); o = np.zeros((h, w))
    for (py, px), c in zip(p, v):
        r = 46; iy, ix = np.arange(int(py) - r, int(py) + r) % h, np.arange(int(px) - r, int(px) + r) % w; dy = np.arange(-r, r)[:, None] - (py - int(py)); dx = np.arange(-r, r)[None] - (px - int(px)); d = dx * dx + dy * dy; q = np.ix_(iy, ix); m = d < best[q]; b = best[q]; b[m] = d[m]; best[q] = b; t = o[q]; t[m] = c; o[q] = t
    return o
col = np.zeros((N, N, 3)); hgt = np.zeros((N, N)); rough = np.zeros((N, N)); met = np.zeros((N, N))
def put(k, c, h, r, m, y=slice(None)): s = slice(k * S, k * S + S); col[y, s] = c; hgt[y, s] = h; rough[y, s] = r; met[y, s] = m
sp = spangle(S, N, 900); fine = noise(S, N, 64, 256); big = noise(S, N, 3, 7); run = noise(S, N, 48, 3)
g3 = lambda v, t=(1, 1, 1): np.stack([v * a for a in t], -1)
zinc = .50 + .10 * (sp - .5) + .05 * (fine - .5) + .07 * (big - .5) - .07 * np.clip(run - .62, 0, 1) * 2
put(1, g3(zinc, (1, 1.0, .985)), .15 * sp + .1 * fine, .46 + .16 * sp + .1 * big, .85)
x = (np.arange(S) + .5) / S; alu = .60 + .03 * (noise(S, N, 128, 4) - .5) + .06 * (big - .5) - .06 * np.clip(noise(S, N, 40, 3) - .6, 0, 1) * 2      # (drawn aluminium: fine lines up its length)
gr = np.zeros(S); lip = np.zeros(S)
for c_ in (.31, .69): gr += np.clip(1 - np.abs(x - c_) / .045, 0, 1) > 0; lip += np.exp(-((np.abs(x - c_) - .062) / .012) ** 2)
edge = np.clip(np.minimum(x, 1 - x) / .03, 0, 1); a_ = alu * (1 - .78 * gr[None]) * (1 + .12 * lip[None]) * (.86 + .14 * edge[None])
put(0, g3(a_, (1, .985, .955)), -2.2 * gr[None] + .5 * lip[None] + .04 * fine, .42 + .25 * gr[None] + .1 * big, .8 * (1 - gr[None]))
bl = .030 + .012 * fine + .05 * np.clip(big - .55, 0, 1) + .03 * np.clip(run - .6, 0, 1); put(2, g3(bl, (1, 1, 1.02)), .25 * noise(S, N, 128, 512), .52 + .25 * big + .1 * fine, 0)
def cell(i, c, r=.5, m=0, h=0): put(3, c, h, r, m, slice(i * 128, i * 128 + 128))      # (eight cells, from the top of the picture down)
dirt = noise(S, 128, 6, 5); f2 = noise(S, 128, 90, 60); w_ = .74 - .10 * np.clip(dirt - .5, 0, 1) - .03 * f2
cell(0, g3(w_, (1, .99, .95)), .4 + .2 * dirt)                                          # white: the back board's rim
yy, xx = np.mgrid[0:128, 0:S]; bx = .62 + .05 * (dirt - .5) - .02 * f2; ven = ((yy // 7) % 2 == 0) & (yy > 74) & (yy < 112) & (xx > 60) & (xx < S - 60); bx = np.where(ven, bx * .35, bx); rim = (np.minimum(yy, 127 - yy) < 4) | (np.minimum(xx, S - 1 - xx) < 5); bx = np.where(rim, bx * .72, bx)
cell(1, g3(bx, (1, .985, .93)), .45, 0, np.where(ven, -1.5, 0) + np.where(rim, -.8, 0))      # a control box: vents, a seam
yl = np.stack([.80 - .1 * dirt, .50 - .07 * dirt, .03 + 0 * dirt], -1); cc = (yy - 64) ** 2 + ((xx - 128) / 2 * 1.6) ** 2; hand = cc < 30 ** 2; ring = (cc < 37 ** 2) & ~hand; yl[ring] = (.03, .03, .03); yl[hand] = (.55, .56, .57); cell(2, yl, .42, 0, np.where(hand, .8, 0))      # the push button
dr = zinc[:128, :S] * .97; seam = (np.minimum(yy, 127 - yy) < 5) | (np.minimum(xx, S - 1 - xx) < 9); lock = ((yy - 30) ** 2 + ((xx - 128) / 2) ** 2 < 36) | ((yy - 98) ** 2 + ((xx - 128) / 2) ** 2 < 36); dr = np.where(seam | lock, .10, dr)
cell(3, g3(dr), .5, .7, np.where(seam | lock, -2, 0))                                   # the service door
fin = (xx // 10) % 2; cell(4, g3(.30 + .05 * fin + .04 * dirt), .5, .5, fin * 1.4)        # a lamp head's cooling fins
cell(5, g3(.43 + .05 * dirt), .45, .35)                                                  # its painted grey body
cell(6, g3(.20 + .1 * dirt + .06 * f2, (1, .9, .8)), .8, .4, f2)                          # bolts, weathered
cell(7, g3(.40 + .12 * dirt + .1 * f2, (1, .98, .94)), .9, 0, f2)                         # the concrete foot
gy = np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0); gx = np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1); n = np.stack([-gx * .9, gy * .9, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
def image(name, a, srgb, alpha=False):
    h, w = a.shape[:2]; p = np.ones((h, w, 4), np.float32); p[..., :3] = np.clip(a[..., :3], 0, 1)
    if srgb: p[..., :3] = np.where(p[..., :3] < .0031308, p[..., :3] * 12.92, 1.055 * p[..., :3] ** (1 / 2.4) - .055)
    i = bpy.data.images.new(name, w, h, alpha=False); i.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; i.pixels.foreach_set(p[::-1].ravel()); i.filepath_raw = '%s/%s.png' % (T, name); i.file_format = 'PNG'; i.save(); return i
IC = image('sg_col', col * 1.0, True); INM = image('sg_nrm', n * .5 + .5, False); IO = image('sg_orm', np.stack([np.ones_like(rough), rough, met], -1), False)
# the lenses: LEDs in a disc, a man standing, a man walking (drawn here), each 128 wide
L_ = np.zeros((256, 768)); yy, xx = np.mgrid[0:256, 0:256]; u, v = (xx - 127.5) / 128, (127.5 - yy) / 128; r_ = np.hypot(u, v); dots = .55 + .45 * (np.hypot((xx % 12) - 5.5, (yy % 12) - 5.5) < 4.4)
L_[:, :256] = np.where(r_ < .97, dots * (1.05 - .35 * r_ ** 2), .02)
def cap(p, q, w): d = np.array(q, float) - p; t = np.clip(((u - p[0]) * d[0] + (v - p[1]) * d[1]) / max(1e-9, d @ d), 0, 1); return np.hypot(u - p[0] - t * d[0], v - p[1] - t * d[1]) < w
stand = (np.hypot(u, v - .62) < .13) | cap((0, .34), (0, -.02), .17) | cap((-.21, .36), (-.23, -.04), .06) | cap((.21, .36), (.23, -.04), .06) | cap((-.09, 0), (-.09, -.70), .085) | cap((.09, 0), (.09, -.70), .085)
walk = (np.hypot(u + .04, v - .62) < .13) | cap((-.03, .34), (.02, .0), .15) | cap((-.10, .38), (-.36, .10), .06) | cap((-.36, .10), (-.46, -.02), .05) | cap((.06, .38), (.30, .14), .06) | cap((.30, .14), (.34, -.04), .05) | cap((-.02, -.02), (-.22, -.36), .09) | cap((-.22, -.36), (-.42, -.70), .075) | cap((.05, -.02), (.18, -.36), .09) | cap((.18, -.36), (.34, -.70), .075)
for k, m in ((1, stand), (2, walk)): L_[:, k * 256:k * 256 + 256] = np.where(m, dots, np.where(r_ < .97, .035, .02))
IL = image('sg_lens', g3(L_), True)
# ---- materials
def mat(name, base=None, rgb=(.8, .8, .8), rough_=.5, metal=0., emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough_; b.inputs['Metallic'].default_value = metal
    def tex(i): t = nt.nodes.new('ShaderNodeTexImage'); t.image = i; return t
    if base: nt.links.new(tex(base).outputs[0], b.inputs['Base Color'])
    if base is IC:
        s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex(IO).outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic']); k = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex(INM).outputs[0], k.inputs['Color']); nt.links.new(k.outputs[0], b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 1
    return m
MT = {'Sg': mat('SgAtlas', IC), 'LampGlow': mat('LampGlow', None, (.95, .93, .88), .35, 0, (1, .80, .55))}
for k_ in ('LensRed', 'LensAmber', 'LensGreen', 'PedRed', 'PedGreen'): MT[k_] = mat(k_, IL, rough_=.3)
# ---- building in the game's axes (x right, y up, z toward the cars)
class Mesh:
    def __init__(s): s.v = []; s.f = []; s.uv = []; s.m = []; s.sm = []
    def face(s, P, UV, m='Sg', smooth=False): i = len(s.v); s.v += P; s.f.append(tuple(range(i, i + len(P)))); s.uv.append(UV); s.m.append(m); s.sm.append(smooth)
    def make(s, name):
        me = bpy.data.meshes.new(name); me.from_pydata([(x, -z, y) for x, y, z in s.v], [], s.f); ms = sorted(set(s.m), key=lambda k: (k != 'Sg', k))
        for k in ms: me.materials.append(MT[k])
        me.polygons.foreach_set('material_index', [ms.index(k) for k in s.m]); me.polygons.foreach_set('use_smooth', s.sm); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', [c for q in s.uv for p in q for c in p])
        import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=[v for v in b.verts if all(f.smooth for f in v.link_faces)], dist=1e-5); b.to_mesh(me); b.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def V(k, a, b): return ((k + .03 + .94 * a) / 4, b / 2)          # (strip k, a across it, b metres up)
def cv(i, a, b): return ((3.02 + .96 * a) / 4, 1 - (i + .04 + .92 * (1 - b)) / 8)          # (cell i of the small parts)
def tr(o=(0, 0, 0), yaw=0, pitch=0):
    c, s, cp, sp_ = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    def f(p): x, y, z = p; y, z = y * cp - z * sp_, y * sp_ + z * cp; return (o[0] + x * c + z * s, o[1] + y, o[2] - x * s + z * c)
    return f
I = tr()
def box(M, x0, y0, z0, x1, y1, z1, k=2, T=I, cells=None, long=None):      # (k: the strip; cells {side: cell} for sides with a picture of their own)
    q = {'+z': ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), '-z': ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)), '+x': ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)), '-x': ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)), '+y': ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)), '-y': ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))}
    for n_, P in q.items():
        c = (cells or {}).get(n_, (cells or {}).get('*')); w = math.dist(P[0], P[1]); h = math.dist(P[1], P[2]); u = lambda a, b: cv(c, a, b) if c is not None else V(k, a * min(1, w / .5) if w > h or k != 0 else a, P[0][1] + b * h if h >= w else b * h)
        if c is None and w > h * 1.5: u = lambda a, b: V(k, b * (1 if k == 0 else min(1, h / .5)), a * w)          # (a lying bar: its length runs up the strip)
        M.face([T(p) for p in P], [u(0, 0), u(1, 0), u(1, 1), u(0, 1)])
def tube(M, P, R, n=12, k=1, T=I, caps=(0, 1)):      # (a pipe along the points P with radii R)
    s = 0; rings = []; pr = None
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; d = np.array(b, float) - a; d /= np.linalg.norm(d); e = pr if pr is not None else (np.array((1., 0, 0)) if abs(d[0]) < .9 else np.array((0., 0, 1))); e = e - d * (e @ d); e /= np.linalg.norm(e); pr = e; g = np.cross(d, e); s += math.dist(p, P[i - 1]) if i else 0
        rings.append(([tuple(np.array(p) + (e * math.cos(t) + g * math.sin(t)) * R[i]) for t in (2 * math.pi * j / n for j in range(n))], s))
    for (r0, s0), (r1, s1) in zip(rings, rings[1:]):
        for j in range(n):
            j1 = (j + 1) % n; M.face([T(r0[j]), T(r0[j1]), T(r1[j1]), T(r1[j])], [V(k, abs(1 - 2 * j / n), s0), V(k, abs(1 - 2 * (j + 1) / n), s0), V(k, abs(1 - 2 * (j + 1) / n), s1), V(k, abs(1 - 2 * j / n), s1)], smooth=True)
    for c in caps:
        r = rings[-1][0] if c else rings[0][0][::-1]; M.face([T(p) for p in r], [V(k, .5 + .3 * math.cos(2 * math.pi * j / n), .1 + .1 * math.sin(2 * math.pi * j / n)) for j in range(n)])
def lens(M, name, x, y, z, r, cell_, T): n = 24; M.face([T((x + r * math.cos(2 * math.pi * j / n), y + r * math.sin(2 * math.pi * j / n), z)) for j in range(n)], [((cell_ + .5 + .49 * math.cos(2 * math.pi * j / n)) / 3, .5 + .49 * math.sin(2 * math.pi * j / n)) for j in range(n)], m=name)
def visor(M, x, y, z, r, l, T):                    # (a tunnel, longer above, open below; seen from inside too)
    n = 14; a0, a1 = math.radians(-52), math.radians(232); A = [a0 + (a1 - a0) * i / n for i in range(n + 1)]; ln = lambda a: l * (.42 + .58 * max(0, math.sin(a)) ** .6)
    for a, b in zip(A, A[1:]):
        for ro, flip in ((r, 0), (r - .006, 1)):
            q = [(x + ro * math.cos(a), y + ro * math.sin(a), z), (x + ro * math.cos(b), y + ro * math.sin(b), z), (x + ro * math.cos(b), y + ro * math.sin(b), z + ln(b)), (x + ro * math.cos(a), y + ro * math.sin(a), z + ln(a))]; uv = [V(2, .1, 0), V(2, .3, 0), V(2, .3, .3), V(2, .1, .3)]
            M.face([T(p) for p in (q if not flip else q[::-1])], uv if not flip else uv[::-1], smooth=True)
def head(M, y, z, T=I, r=.105, names=(('LensRed', 0), ('LensAmber', 0), ('LensGreen', 0)), board=True):      # (a head whose lowest lens' middle is at y; z: its back)
    n = len(names); p = r * 2.95; w = r * 1.62; h0 = y - p * .52; dp = .15 if r < .13 else .17
    for i, (nm, c) in enumerate(names):
        cy = y + (n - 1 - i) * p; box(M, -w, cy - p * .49, z, w, cy + p * .49, z + dp, 2, T); box(M, -w * .93, cy + p * .47, z + .01, w * .93, cy + p * .53, z + dp - .012, 2, T)      # (each lens a box of its own, a seam between)
        tube(M, [(0, cy, z + dp), (0, cy, z + dp + .018)], [r * 1.16, r * 1.16], 20, 2, T, (1,)); lens(M, nm, 0, cy, z + dp + .021, r, c, T); visor(M, 0, cy, z + dp + .012, r * 1.19, r * 2.5, T)
        for s in (-1, 1): box(M, s * w - .012, cy + p * .3, z + .05, s * w + .012, cy + p * .38, z + .08, 2, T); box(M, s * w - .012, cy - p * .38, z + .05, s * w + .012, cy - p * .3, z + .08, 2, T)      # (the door's hinges and catches)
    if board:
        bw, b0, b1 = w + .10, h0 - .09, y + (n - 1) * p + p * .52 + .09; box(M, -bw, b0, z + .02, bw, b1, z + .034, 2, T)
        for q in ((-bw, b0, -bw + .022, b1), (bw - .022, b0, bw, b1), (-bw + .022, b0, bw - .022, b0 + .022), (-bw + .022, b1 - .022, bw - .022, b1)): box(M, q[0], q[1], z + .034, q[2], q[3], z + .037, 2, T, {'*': 0})      # (its white rim)
def foot(M, r, sq=False):
    box(M, -.19, -.30, -.19, .19, .012, .19, 2, I, {'*': 7}); box(M, -.15, .012, -.15, .15, .030, .15, 1)
    for a in (-1, 1):
        for b in (-1, 1): tube(M, [(a * .115, .03, b * .115), (a * .115, .075, b * .115)], [.014, .014], 6, 1); tube(M, [(a * .115, .03, b * .115), (a * .115, .052, b * .115)], [.024, .024], 6, 3) if 0 else box(M, a * .115 - .02, .03, b * .115 - .02, a * .115 + .02, .05, b * .115 + .02, 1, I, {'*': 6})
        for t, c in (((a * r, .03, 0), (a * .13, .03, 0)),): M.face([(a * r, .03, 0), (a * .14, .03, 0), (a * r, .15, 0)], [V(1, 0, 0), V(1, .3, 0), V(1, 0, .15)]); M.face([(a * r, .15, 0), (a * .14, .03, 0), (a * r, .03, 0)], [V(1, 0, .15), V(1, .3, 0), V(1, 0, 0)])
def clamp(M, y, r): tube(M, [(0, y - .022, 0), (0, y + .022, 0)], [r + .006, r + .006], 12, 1, I, (0, 1))
# a post with one head
M = Mesh(); R0 = .057; foot(M, R0); tube(M, [(0, .03, 0), (0, 3.52, 0)], [R0, R0], 14, 1, I, ()); tube(M, [(0, 3.52, 0), (0, 3.545, 0)], [R0 + .006, R0 * .7], 14, 2); head(M, 2.47, .10, I)
for y in (2.36, 3.22): clamp(M, y, R0); box(M, -.022, y - .02, .05, .022, y + .02, .115, 1)
box(M, -.045, .62, R0 - .004, .045, .92, R0 + .006, 1, I, {'+z': 3}); M.make('Signal')
# a tall grooved pole, the arm over the lanes with its tie rod, a head on it and one at the driver's height
M = Mesh(); w = .085; foot(M, w); H_ = 6.7; box(M, -w, .03, -w, w, H_, w, 0); box(M, -w - .004, H_, -w - .004, w + .004, H_ + .012, w + .004, 2)
A_ = 4.1; ya = 5.55; box(M, -A_, ya - .045, -.045, -w, ya + .045, .045, 0); box(M, -A_ - .006, ya - .05, -.05, -A_, ya + .05, .05, 2); box(M, -w - .03, ya - .11, -.10, -w, ya + .11, .10, 1)
tube(M, [(-w, 6.52, 0), (-A_ * .72, ya + .05, 0)], [.012, .012], 6, 1); box(M, -A_ * .72 - .03, ya + .045, -.02, -A_ * .72 + .03, ya + .08, .02, 1); box(M, -w - .03, 6.48, -.03, -w, 6.56, .03, 1)
TO = tr((-A_ + .28, 0, 0)); box(M, -.03, 4.72, .045, .03, 6.02, .085, 0, TO); head(M, 4.98, .085, TO, .145); head(M, 2.47, w + .05, I)
for y in (2.36, 3.22): box(M, -.03, y - .025, w - .005, .03, y + .025, w + .06, 1)
box(M, -w - .13, 3.62, -.11, -w, 4.06, .11, 2, I, {'*': 1}); box(M, -.055, .62, w - .002, .055, .98, w + .006, 1, I, {'+z': 3}); tube(M, [(-w - .06, 4.06, 0), (-w - .05, 4.5, 0), (-w - .02, 4.7, 0)], [.011] * 3, 6, 2); M.make('SignalArm')
M = Mesh(); foot(M, R0); tube(M, [(0, .03, 0), (0, 2.86, 0)], [R0, R0], 14, 1, I, ()); tube(M, [(0, 2.86, 0), (0, 2.885, 0)], [R0 + .006, R0 * .7], 14, 2); M.make('PedPole')
# the pedestrians' head: two lenses on a bracket, and the button box lower down (at the pole's side, +z)
M = Mesh(); head(M, 2.33, .13, I, .105, (('PedRed', 1), ('PedGreen', 2)), False)
for y in (2.25, 2.72): box(M, -.02, y - .02, .05, .02, y + .02, .14, 1)
box(M, -.05, 1.02, .055, .05, 1.24, .12, 2, I, {'+z': 2}); box(M, -.056, 1.235, .055, .056, 1.25, .135, 2); M.make('PedHead')
# the lamp posts: a tapered galvanised pole, a door, a bracket and a flat LED head
def lamp(name, sides):
    M = Mesh(); foot(M, .085); tube(M, [(0, .03, 0), (0, .9, 0), (0, 1.0, 0), (0, 4, 0), (0, 7.0, 0)], [.088, .088, .078, .062, .046], 14, 1, I, ()); tube(M, [(0, 7.0, 0), (0, 7.03, 0)], [.05, .03], 14, 1); box(M, -.055, .42, .080, .055, .84, .092, 1, I, {'+z': 3})
    tube(M, [(0, .96, 0), (0, 1.0, 0)], [.094, .094], 14, 1)
    for yaw in sides:
        T_ = tr((0, 0, 0), yaw); P = [(0, 6.72, .02), (0, 6.95, .10), (0, 7.12, .32), (0, 7.23, .70), (0, 7.29, 1.15), (0, 7.32, 1.72)]; tube(M, P, [.030, .030, .029, .027, .026, .026], 9, 1, T_); clampy = 6.74; box(M, -.05, 6.66, -.052, .05, 6.82, .055, 1, T_)
        b = [(-.10, 1.66), (-.155, 1.80), (-.155, 2.32), (-.11, 2.44), (.11, 2.44), (.155, 2.32), (.155, 1.80), (.10, 1.66)]; y0, y1 = 7.285, 7.36; n_ = len(b)
        for (xa, za), (xb, zb) in zip(b, b[1:] + b[:1]): M.face([T_(p) for p in ((xa, y0, za), (xa, y1, za), (xb, y1, zb), (xb, y0, zb))][::-1], [cv(5, 0, 0), cv(5, .3, 0), cv(5, .3, 1), cv(5, 0, 1)])
        top = [T_((x, y1, z)) for x, z in b]; M.face(top, [cv(5, (x + .16) / .32, (z - 1.6) / .9) for x, z in b]); M.face([T_((x, y0, z)) for x, z in b][::-1], [cv(5, (x + .16) / .32, (z - 1.6) / .9) for x, z in b][::-1])
        box(M, -.12, y1, 1.84, .12, y1 + .028, 2.22, 2, T_, {'*': 5, '+y': 4}); g = [(-.125, y0 - .003, 1.82), (.125, y0 - .003, 1.82), (.125, y0 - .003, 2.36), (-.125, y0 - .003, 2.36)]; M.face([T_(p) for p in g], [(0, 0), (1, 0), (1, 1), (0, 1)], m='LampGlow'); box(M, -.03, y1, 2.27, .03, y1 + .05, 2.33, 2, T_)
    o = M.make(name); o['arm'] = 2.05; o['height'] = 7.3
lamp('Lamp', (0,)); lamp('LampD', (0, math.pi))
for o in bpy.context.scene.objects: o.data.calc_loop_triangles(); print(o.name, len(o.data.loop_triangles))
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_extras=True, export_yup=True, export_image_format='JPEG', export_jpeg_quality=88, export_animations=False); print('KB', os.path.getsize(OUT) >> 10)
if '--renders' in sys.argv:
    R = sys.argv[sys.argv.index('--renders') + 1]; os.makedirs(R, exist_ok=True); sc = bpy.context.scene; X = {'PedPole': 1.2, 'Signal': 0, 'PedHead': 1.2, 'SignalArm': 6.2, 'Lamp': 8, 'LampD': 11}
    for n_, x in X.items(): bpy.data.objects[n_].location.x = x
    q = bpy.data.objects['PedHead'].copy(); q.location.x = X['SignalArm']; q.rotation_euler.z = -math.pi / 2; sc.collection.objects.link(q)
    for k_, c in (('LensGreen', (.05, 1, .62)), ('PedGreen', (.05, 1, .75)), ('LensRed', (.12, .01, .01)), ('LensAmber', (.1, .06, 0)), ('PedRed', (.12, .01, .01))): b = MT[k_].node_tree.nodes['Principled BSDF']; mx = MT[k_].node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; l = b.inputs['Base Color'].links[0].from_socket; MT[k_].node_tree.links.new(l, mx.inputs[6]); mx.inputs[7].default_value = (*c, 1); MT[k_].node_tree.links.new(mx.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.5
    W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.55, .68, .9, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .8; s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 3.5; s.rotation_euler = (.7, .3, .5); sc.collection.objects.link(s)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; from mathutils import Vector
    for nm, at, to, fv, res in (('all', (5, -14, 2.2), (5, 0, 3.7), 60, (1000, 640)), ('near', (-.9, -2.2, 2.6), (.35, 0, 2.75), 45, (800, 640)), ('arm', (1.2, -5, 3.2), (4, 0, 4.8), 50, (800, 640)), ('lamp', (9.2, -4.2, 5.9), (8, -1, 7.2), 40, (800, 640))):
        c.location = at; c.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); c.data.angle = math.radians(fv); sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = R + '/' + nm + '.png'; bpy.ops.render.render(write_still=True)

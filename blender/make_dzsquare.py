"""Dizengoff Square's things as they stand today -> city/assets/dzsq.glb: the fountain (Fountain: bare steel drums over a round pool
with a concrete rim), a date palm (Date, DateL), a cypress (Cypress, CypressL), a tall light mast (Mast), a timber lounger
(Lounger), a low garden chair (Chair). The slabs' picture -> city/assets/tex/dzslab_*.jpg; the ground, the water and the places
are the game's (tlvSquare in city/index.html).
Run: tools/test/bvenv/bin/python blender/make_dzsquare.py [--renders DIR]
Sizes and shapes: read off photographs of the square (2018 to 2024, Wikimedia Commons; none is in the game or the repo).
Bark and concrete: Poly Haven (CC0), in ~/.cache/sunset-bay/square; the fronds, sprays, steel and wood are drawn here."""
import bpy, math, os, sys, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, '..', 'city', 'assets'); C = os.path.expanduser('~/.cache/sunset-bay/square/')
W = C + 'made/'; os.makedirs(W, exist_ok=True); RD = sys.argv[sys.argv.index('--renders') + 1] if '--renders' in sys.argv else None
R = random.Random(5); N = np.random.default_rng(5); pi = math.pi


# ---------------------------------------------------------------- the pictures
def noise(s, cells, seed=0):
    """smooth noise that repeats, 0..1"""
    g = np.random.default_rng(seed).random((cells, cells)); g = np.pad(g, ((0, 1), (0, 1)), 'wrap'); t = np.arange(s) / s * cells; i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f)
    a = g[np.ix_(i, i)] * (1 - f)[None] + g[np.ix_(i, i + 1)] * f[None]; b = g[np.ix_(i + 1, i)] * (1 - f)[None] + g[np.ix_(i + 1, i + 1)] * f[None]
    return a * (1 - f)[:, None] + b * f[:, None]
def save(a, n, q=88): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(n, quality=q); return n
def normal(h, k):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * k; n = np.stack([-dx, -dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n * 127.5 + 127.5


def slabs():
    """the square's paving: big concrete slabs (6 m of it: four rows of 1.5 m, slabs 3 m long, half over half)"""
    S = 1024; im = np.asarray(Image.open(C + 'concrete_floor_worn_001_col.jpg').convert('RGB').resize((S, S))).astype(float); nn = np.asarray(Image.open(C + 'concrete_floor_worn_001_nor.jpg').convert('RGB').resize((S, S))).astype(float)
    L = im.mean(-1); L = L / L.mean(); out = np.zeros((S, S, 3)); h = np.zeros((S, S)); yy, xx = np.mgrid[0:S, 0:S]
    for r in range(4):
        for c in range(2):
            x0 = (c * S // 2 + (r % 2) * S // 4) % S; m = (yy // (S // 4) == r) & (((xx - x0) % S) < S // 2)
            t = 0.93 + 0.14 * R.random(); w = R.uniform(-3, 3); g = np.roll(np.roll(L, R.randrange(S), 0), R.randrange(S), 1)
            out[m] = (np.array([176 + w, 173, 166 - w]) * t)[None] * (0.45 + 0.55 * g[m])[:, None]
            u = (xx - x0) % S; v = yy % (S // 4); d = np.minimum(np.minimum(u, S // 2 - 1 - u), np.minimum(v, S // 4 - 1 - v)); e = np.clip(d / 1.5, 0, 1); h[m] = e[m]
    out *= (0.62 + 0.38 * h)[..., None]; out *= (0.93 + 0.14 * noise(S, 5, 3))[..., None]
    for k in range(70):                                  # (gum and drips, trodden dark)
        x, y, q = R.randrange(S), R.randrange(S), R.uniform(1, 3.2); dd = np.hypot((xx - x + S / 2) % S - S / 2, (yy - y + S / 2) % S - S / 2); out *= (1 - 0.3 * np.clip(1.4 - dd / q, 0, 1))[..., None]
    n = normal(h, 1.6); n[..., :2] += (nn[..., :2] - 128) * 0.7
    save(out, os.path.join(A, 'tex', 'dzslab_albedo.jpg'), 86); save(n, os.path.join(A, 'tex', 'dzslab_normal.jpg'), 84)


def steel():
    """stainless sheets, 60 cm each, with the water's pale streaks down them"""
    S = 512; x = np.arange(S); st = np.zeros(S)
    for f, a in ((23, .3), (61, .35), (140, .35)): st += a * np.interp(x, np.arange(0, S + S / f, S / f)[:f + 1], (lambda q: np.append(q, q[0]))(N.random(f)))
    v = np.linspace(0, 1, S)[:, None]; g = 166 + 30 * (st[None] - .5) + 16 * (noise(S, 6, 1) - .5) + 8 * (N.random((S, S)) - .5) - 20 * v ** 3
    lime = np.clip(noise(S, 9, 2) * st[None] * 2.2 - .85, 0, 1); a = np.stack([g * 1.03, g, g * .94], -1); a = a * (1 - .4 * lime[..., None]) + np.array([188, 186, 176]) * .4 * lime[..., None]
    p = x % 128; seam = np.where((p < 2) | (p > 126), .62, 1.0); rv = np.zeros((S, S)); a *= seam[None, :, None]
    return save(a, W + 'steel.jpg')


def concrete():
    S = 512; L = np.asarray(Image.open(C + 'concrete_floor_worn_001_col.jpg').convert('L').resize((S, S))).astype(float); L /= L.mean()
    return save(np.array([172, 168, 158])[None, None] * (.5 + .5 * L)[..., None] * (.9 + .2 * noise(S, 4, 7))[..., None], W + 'concrete.jpg')


def scan(name, k):
    """a Poly Haven scan's kind k ('col', 'nor'), turned so that the grain runs along u"""
    a = np.asarray(Image.open(C + name + '_' + k + '.jpg').convert('RGB').resize((512, 512), Image.LANCZOS)).astype(float); a = np.rot90(a).copy()
    if k == 'nor': a = np.stack([a[..., 1], 255 - a[..., 0], a[..., 2]], -1)      # (the slopes turn with it)
    return a


def wood():
    """outdoor hardwood boards: the scan's own grain and cracks, oiled brown, greyed in patches by sun and rain"""
    S = 512; L = scan('rough_wood', 'col').mean(-1); lo = np.asarray(Image.fromarray(L.astype(np.uint8)).filter(ImageFilter.GaussianBlur(40))).astype(float)
    L = np.clip(L / lo, .45, 1.4); L = L ** .6; g = np.clip(noise(S, 5, 21) * 1.0 - .2, 0, .5)[..., None]
    a = (np.array([124, 92, 66])[None, None] * (1 - g) + np.array([138, 126, 112])[None, None] * g) * L[..., None] * (.88 + .24 * noise(S, 3, 9))[..., None]
    save(scan('rough_wood', 'nor'), W + 'wood_n.jpg', 90); return save(a, W + 'wood.jpg', 90)


def paint():
    """painted boards, in white (tinted in the game): the grain under the coat, dust in it, chips down to grey wood"""
    S = 512; L = scan('rough_wood', 'col').mean(-1); lo = np.asarray(Image.fromarray(L.astype(np.uint8)).filter(ImageFilter.GaussianBlur(24))).astype(float); L = L / lo
    chip = np.clip((.60 - L) * 7, 0, 1) * (noise(S, 6, 33) > .45); a = np.array([226, 224, 218])[None, None] * np.clip(.80 + .20 * L, .6, 1.05)[..., None] * (.86 + .2 * noise(S, 4, 34))[..., None]
    a = a * (1 - .75 * chip[..., None]) + np.array([104, 92, 78]) * .75 * chip[..., None]; return save(a, W + 'paint.jpg', 90)


def concrete_bark():
    S = 256; a = np.zeros((S, S)); g = np.random.default_rng(3).random((S, 24)); u = np.linspace(0, 24, S, endpoint=False).astype(int)
    a = .7 + .3 * (.5 * g[:, u] + .5 * noise(S, 11, 5)) - .25 * (noise(S, 23, 8) > .72); return save(np.array([142, 122, 98])[None, None] * a[..., None], W + 'fbark.jpg')


def bark():
    im = Image.open(C + 'palm_tree_bark_col.jpg').convert('RGB').resize((512, 512)); n = Image.open(C + 'palm_tree_bark_nor.jpg').convert('RGB').resize((512, 512)); b = np.asarray(im).astype(float); L = b.mean(-1, keepdims=True); save(b * (.35 + .65 * (L / L.mean()) ** 1.5) * .82, W + 'bark.jpg'); n.save(W + 'bark_n.jpg', quality=88); return W + 'bark.jpg'


def bleed(im):
    """the leaf's colour carried out under the clear part, so that no dark edge shows from afar"""
    a = np.asarray(im).astype(float); al = a[..., 3:] / 255; c = a[..., :3] * al; w = al.copy(); mean = c.sum((0, 1)) / w.sum()
    def blur(x, r):
        for ax in (0, 1): q = np.cumsum(np.pad(x, [(r + 1, r) if k == ax else (0, 0) for k in range(3)], 'edge'), ax); L = x.shape[ax]; x = (np.take(q, range(2 * r + 1, 2 * r + 1 + L), ax) - np.take(q, range(L), ax)) / (2 * r + 1)
        return x
    for r in (2, 6, 18): cb, wb = blur(c, r), blur(w, r); k = (w < .02) & (wb > .001); c = np.where(k, cb / np.maximum(wb, 1e-4), c); w = np.where(k, 1, w)
    rgb = np.where(al > .5, a[..., :3], np.where(w > .02, c / np.maximum(w, .02), mean)); return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a[..., 3]]).astype(np.uint8), 'RGBA')


def frond():
    """a date palm's leaf, seen from above, stem at the bottom: 256 x 1024, stiff narrow leaflets, blue-green, some dry"""
    s = 3; w, h = 256 * s, 1024 * s; im = Image.new('RGBA', (w, h)); D = ImageDraw.Draw(im); cx = w / 2
    for sd in (-1, 1):
        for i in range(118):
            t = .10 + .9 * i / 117; y = h * (1 - t); L = w * .49 * (min(1, (t - .06) * 5) ** .6) * (1 - .62 * max(0, t - .45) / .55) * R.uniform(.88, 1.03); a = math.radians(44 - 22 * t + R.uniform(-5, 5)) if t < .97 else math.radians(80)
            x1 = cx + sd * L * math.cos(a) * 1.15; x1 = min(w - 2, max(2, x1)); y1 = max(2, y - L * math.sin(a) * 1.1); q = R.uniform(.72, 1.2); dry = R.random() < .035
            c = tuple(int(v * q) for v in ((158, 140, 92) if dry else (112, 128, 84))); nx, ny = (y1 - y), -(x1 - cx); l = math.hypot(nx, ny) or 1; wd = 4.6 * s / 2 * (1.05 - .3 * t); nx, ny = nx / l * wd, ny / l * wd; mx, my = cx * .55 + x1 * .45, y * .55 + y1 * .45
            D.polygon([(cx + nx * .5, y + ny * .5), (mx + nx, my + ny), (x1, y1), (mx - nx, my - ny), (cx - nx * .5, y - ny * .5)], fill=c + (255,)); D.line([(cx, y), (x1, y1)], fill=tuple(int(v * 1.18) for v in c) + (255,), width=s)
    D.polygon([(cx - 6 * s, h), (cx - 1.2 * s, h * .02), (cx + 1.2 * s, h * .02), (cx + 6 * s, h)], fill=(150, 146, 92, 255))
    im = im.resize((256, 1024), Image.LANCZOS); bleed(im).save(W + 'frond.png'); return W + 'frond.png'


def spray():
    """a cypress's sprays: a flame of fine scaly twigs, pointing up, 512 x 512"""
    s = 2; S = 512 * s; im = Image.new('RGBA', (S, S)); D = ImageDraw.Draw(im)
    def tw(x, y, a, L, lev, sh):
        n = max(3, int(L / (9 * s)))
        for i in range(n):
            x2, y2 = x + math.cos(a) * L / n, y - math.sin(a) * L / n; q = sh * R.uniform(.8, 1.2); D.line([(x, y), (x2, y2)], fill=(int(56 * q), int(74 * q), int(44 * q), 255), width=int((5 - lev) * s * .9)); x, y = x2, y2; a += R.uniform(-.12, .12) + (pi / 2 - a) * .06
            if lev < 3 and i > 0:
                for sd in (-1, 1): tw(x, y, a + sd * R.uniform(.35, .75), L * (.42 if lev else .3) * (1 - i / n * .55), lev + 1, sh * R.uniform(.85, 1.15))
    for k in range(9): tw(S * (.5 + (k - 4) * .062), S * .985, pi / 2 - (k - 4) * .085, S * (.92 - abs(k - 4) * .1), 0, R.uniform(.75, 1.15))
    im = im.resize((512, 512), Image.LANCZOS); bleed(im).save(W + 'spray.png'); return W + 'spray.png'


def leafy():
    """a small feathery tree's leaves: a twig with pinnate leaves both sides, small oval leaflets, 512 x 512"""
    s = 2; S = 512 * s; im = Image.new('RGBA', (S, S)); D = ImageDraw.Draw(im)
    def leaf(x, y, a, L):
        n = 9; q0 = R.uniform(.8, 1.18); D.line([(x, y), (x + math.cos(a) * L, y - math.sin(a) * L)], fill=(120, 132, 70, 255), width=2 * s)
        for i in range(n):
            t = (i + 1) / n; px, py = x + math.cos(a) * L * t, y - math.sin(a) * L * t
            for sd in ((-1, 1) if i < n - 1 else (0,)):
                b = a + sd * R.uniform(.95, 1.2); l = L * .25 * (1 - .35 * abs(t - .5)); w = l * .20; ca, sa = math.cos(b), -math.sin(b); q = q0 * R.uniform(.88, 1.12)
                D.polygon([(px + ca * l * u - sa * w * v, py + sa * l * u + ca * w * v) for u, v in ((.04, 0), (.3, .85), (.6, 1), (.88, .6), (1, 0), (.88, -.6), (.6, -1), (.3, -.85))], fill=(int(84 * q), int(116 * q), int(52 * q), 255))
    x, y = S * .5, S * .99; D.line([(x, y), (S * .5, S * .2)], fill=(116, 98, 70, 255), width=5 * s)
    for i in range(5):
        t = .10 + .74 * i / 4; yy = S * (1 - t)
        for sd in (-1, 1): leaf(S * .5, yy, pi / 2 - sd * R.uniform(.75, 1.15) * (1 - .35 * t), S * R.uniform(.40, .50) * (1 - .25 * t))
    leaf(S * .5, S * .28, pi / 2, S * .27)
    im = im.resize((512, 512), Image.LANCZOS); bleed(im).save(W + 'leafy.png'); return W + 'leafy.png'


# ---------------------------------------------------------------- the models
bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n, img=None, col=(1, 1, 1), rough=.8, metal=0, alpha=False, nor=None, emit=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; T = m.node_tree; b = T.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Base Color'].default_value = (*col, 1)
    if img:
        t = T.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); T.links.new(t.outputs[0], b.inputs['Base Color'])
        if alpha: r = T.nodes.new('ShaderNodeMath'); r.operation = 'GREATER_THAN'; r.inputs[1].default_value = .42; T.links.new(t.outputs[1], r.inputs[0]); T.links.new(r.outputs[0], b.inputs['Alpha'])
    if nor: t = T.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(nor); t.image.colorspace_settings.name = 'Non-Color'; q = T.nodes.new('ShaderNodeNormalMap'); q.inputs['Strength'].default_value = 2; T.links.new(t.outputs[0], q.inputs['Color']); T.links.new(q.outputs[0], b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 1
    m.use_backface_culling = not alpha; return m


class M:
    """a mesh being put together: faces with a picture's place for each corner"""
    def __init__(s): s.v, s.f, s.uv, s.m, s.mats, s.sm = [], [], [], [], [], []
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def face(s, P, U, m, sm=False): i = len(s.v); s.v += P; s.f.append(list(range(i, i + len(P)))); s.uv += U; s.m.append(s.mi(m)); s.sm.append(sm)
    def lathe(s, prof, m, segs=64, k=1.0, sm=True, uk=None):
        """prof: [(r, z)] from the bottom up, seen from outside; k: metres a picture"""
        L = [0]; [L.append(L[-1] + math.dist(a, b)) for a, b in zip(prof, prof[1:])]; rr = max(r for r, _ in prof); nu = max(1, round(2 * pi * rr / k))
        for (r0, z0), (r1, z1), l0, l1 in zip(prof, prof[1:], L, L[1:]):
            for i in range(segs):
                a, b = 2 * pi * i / segs, 2 * pi * (i + 1) / segs; P = [(r0 * math.cos(a), r0 * math.sin(a), z0), (r0 * math.cos(b), r0 * math.sin(b), z0), (r1 * math.cos(b), r1 * math.sin(b), z1), (r1 * math.cos(a), r1 * math.sin(a), z1)]
                U = [(i / segs * nu, l0 / k), ((i + 1) / segs * nu, l0 / k), ((i + 1) / segs * nu, l1 / k), (i / segs * nu, l1 / k)]
                if r0 < 1e-6: P, U = P[1:], U[1:]
                elif r1 < 1e-6: P, U = P[:3], U[:3]
                s.face(P, U, m, sm)
    def box(s, c, d, m, k=1.0, rot=None):
        x, y, z = (q / 2 for q in d); Q = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
        for f, (a, b) in (((0, 3, 2, 1), (0, 1)), ((4, 5, 6, 7), (0, 1)), ((0, 1, 5, 4), (0, 2)), ((2, 3, 7, 6), (0, 2)), ((1, 2, 6, 5), (1, 2)), ((3, 0, 4, 7), (1, 2))):
            P = [Q[i] for i in f]; U = [(p[a] / k + .5, p[b] / k + .13) for p in P]
            if rot: ca, sa = math.cos(rot), math.sin(rot); P = [(px, py * ca - pz * sa, py * sa + pz * ca) for px, py, pz in P]
            s.face([(p[0] + c[0], p[1] + c[1], p[2] + c[2]) for p in P], U, m)
    def done(s, name, weld=True):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(s.uv, np.float32).ravel())
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', s.sm); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        if weld:
            import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); b.to_mesh(me); b.free()
            me.set_sharp_from_angle(angle=math.radians(38))
        return o


ST, CO, DK, TI = mat('Steel', steel(), rough=.38, metal=.5), mat('Rim', concrete(), rough=.85), mat('Dark', col=(.02, .02, .022), rough=.7), mat('PoolTile', col=(.09, .42, .55), rough=.35)
WD, MT, GL = mat('Timber', wood(), rough=.72, nor=W + 'wood_n.jpg'), mat('MastMetal', col=(.58, .60, .60), rough=.45, metal=.5), mat('MastGlow', col=(.9, .88, .8), rough=.4, emit=(1, .86, .6))
BK, FR, SP = mat('DateBark', bark(), rough=.95, nor=W + 'bark_n.jpg'), mat('DateLeaf', frond(), rough=.7, alpha=True), mat('CypressLeaf', spray(), rough=.85, alpha=True)
LF, TB = mat('FeatherLeaf', leafy(), rough=.8, alpha=True), mat('FeatherBark', concrete_bark(), rough=.95)
CH, CI = mat('ChairPaint', paint(), rough=.62, nor=W + 'wood_n.jpg'), mat('CypressIn', col=(.018, .028, .012), rough=1)
slabs()


def fountain():
    """0 the plaza's ground; the pool 17.4 m across, water at 0.42; the drums 3.7 m above it"""
    m = M(); Ro = 8.75
    m.lathe([(Ro - .30, 0), (Ro - .30, .24)], DK, 96)                                                     # (the shadowed foot under the rim, behind its bars)
    m.lathe([(Ro - .30, .24), (Ro - .02, .25), (Ro, .30), (Ro, .58), (Ro - .05, .63), (Ro - .52, .61), (Ro - .57, .57), (Ro - .60, .06)], CO, 96, 2.0)
    for i in range(420): a = 2 * pi * i / 420; c, s = math.cos(a), math.sin(a); r = Ro - .16; w = .011; m.face([(r * c + s * w, r * s - c * w, 0), (r * c - s * w, r * s + c * w, 0), (r * c - s * w, r * s + c * w, .25), (r * c + s * w, r * s - c * w, .25)], [(0, 0), (1, 0), (1, 1), (0, 1)], MT)
    m.lathe([(Ro - .60, .06), (1.7, .03), (1.6, .10), (0, .10)], TI, 96)
    z = .42
    def drum(r, a, b, open_, cap=None):
        m.lathe([(r * .72, a + .10), (r - .04, a), (r, a + .02), (r, b - .02), (r - .03, b)], ST, 72, 2.4)
        if open_: m.lathe([(r - .03, b), (r - .07, b), (r - .07, b - .34), (0, b - .34)], ST, 72, 2.4)                    # (the trough inside, its struts)
        else: m.lathe([(r - .03, b), (r * .5, b + .03), (0, b + .03)], ST, 72, 2.4)
    m.lathe([(1.35, .05), (1.12, .30), (1.05, z + .75)], ST, 48, 2.4)
    drum(1.95, z + .62, z + 1.42, False); drum(2.92, z + 1.36, z + 2.52, True); drum(2.15, z + 2.1, z + 3.12, True); drum(1.05, z + 2.7, z + 3.62, True)
    for i in range(24): a = 2 * pi * i / 24; c, s = math.cos(a), math.sin(a); r0, r1, zz, w = 2.12, 2.86, z + 2.40, .02; m.face([(r0 * c + s * w, r0 * s - c * w, zz), (r1 * c + s * w, r1 * s - c * w, zz), (r1 * c - s * w, r1 * s + c * w, zz), (r0 * c - s * w, r0 * s + c * w, zz)], [(0, 0), (1, 0), (1, .1), (0, .1)], ST)
    for i in range(36):                                                                                   # (the nozzles: on the drum's edge, and in the pool)
        a = 2 * pi * (i + .5) / 36; m.box((2.72 * math.cos(a), 2.72 * math.sin(a), z + 2.42), (.05, .05, .34), MT)
    for i in range(12): a = 2 * pi * (i + .3) / 12; m.box((6.1 * math.cos(a), 6.1 * math.sin(a), .33), (.07, .07, .5), DK)
    return m.done('Fountain')


def date(far):
    """a date palm: 4.6 m of trunk in the old leaves' diamonds, fifty stiff fronds arching out of the top"""
    m = M(); H0 = 4.6; seg = 8 if far else 16
    if far: pr = [(.36, -.1), (.27, .5), (.25, H0 - .5), (.33, H0), (.1, H0 + .3)]
    else: pr = [(.42, -.1), (.36, .12), (.28, .5)] + [(.245 + .035 * (i % 2), .7 + i * .115 + .05 * (i % 2)) for i in range(31)] + [(.33, H0 - .15), (.36, H0), (.2, H0 + .3), (0, H0 + .4)]
    m.lathe(pr, BK, seg, 1.0)
    n = 40 if far else 54; g = 2.39996; rr = random.Random(9); ks = 3 if far else 7
    for i in range(n):
        t = (i + .5) / n; a = i * g + rr.uniform(-.1, .1); up = math.radians(78 - 92 * t ** .85 + rr.uniform(-5, 5)); L = rr.uniform(3.4, 4.0) * (.85 if t < .12 else 1); wd = .50 * (1.1 if far else 1); P = []; x, z, e = .12, H0 + .28 - .35 * t, up; tw = rr.uniform(-.35, .35)
        for k in range(ks + 1): P.append((x, z, e)); x += math.cos(e) * L / ks; z += math.sin(e) * L / ks; e -= math.radians((74 + 26 * t) / ks) * (.5 + k / ks)
        ca, sa = math.cos(a), math.sin(a)
        for k in range(ks):
            for sd in (-1, 1):
                Q = []
                for (px, pz, pe), o, vv in ((P[k], 0, k / ks), (P[k], 1, k / ks), (P[k + 1], 1, (k + 1) / ks), (P[k + 1], 0, (k + 1) / ks)):
                    y = sd * o * wd * math.cos(tw * sd * .5 + .42); lift = o * wd * .40; X = px - math.sin(pe) * lift; Z = pz + math.cos(pe) * lift; Q.append(((X * ca - y * sa, X * sa + y * ca, Z), (.5 + sd * o * .5, vv)))
                if sd > 0: Q = Q[::-1]
                m.face([q[0] for q in Q], [q[1] for q in Q], FR, True)
    return m.done('Date' + ('L' if far else ''))


def cypress(far):
    """a cypress: a narrow flame 7.4 m tall, its sprays all pointing up, a dark heart so that no sky shows through"""
    m = M(); HT = 7.4; rr = random.Random(4); f = lambda t: .40 * (min(1, t * 5 + .25) ** .7) * (1 - t ** 2.6) ** .8 + .015
    m.lathe([(.11, -.1), (.09, .5)], BK, 6 if far else 10, .8)
    m.lathe([(f(t) * .74, .28 + t * (HT - .5)) for t in (0, .08, .2, .4, .6, .78, .9, .98)] + [(0, HT - .3)], CI, 7 if far else 12)
    n = 70 if far else 560
    for i in range(n):
        t = (i + .5) / n; t = t ** .92 * .97; a = i * 2.39996 + rr.uniform(-.2, .2); r = f(t) * rr.uniform(.66, .84); z = .16 + t * (HT - .9); s = (.46 if not far else 1.0) * rr.uniform(.85, 1.2) * (1 - .35 * t); w = s * (.5 if not far else .6); ln = rr.uniform(.05, .2); ca, sa = math.cos(a), math.sin(a); yaw = rr.uniform(-.5, .5)
        tx, ty = -math.sin(a + yaw), math.cos(a + yaw); top = (r + s * math.sin(ln)) * (.92 if t > .8 else 1); b0 = (r * ca, r * sa, z); b1 = (top * ca, top * sa, z + s * math.cos(ln))
        m.face([(b0[0] - tx * w / 2, b0[1] - ty * w / 2, b0[2]), (b0[0] + tx * w / 2, b0[1] + ty * w / 2, b0[2]), (b1[0] + tx * w / 2, b1[1] + ty * w / 2, b1[2]), (b1[0] - tx * w / 2, b1[1] - ty * w / 2, b1[2])], [(0, 0), (1, 0), (1, 1), (0, 1)], SP, True)
    for k in range(3): a = k * pi / 3; c, s = math.cos(a) * .2, math.sin(a) * .2; m.face([(-c, -s, HT - 1.1), (c, s, HT - 1.1), (c, s, HT + .1), (-c, -s, HT + .1)], [(0, 0), (1, 0), (1, 1), (0, 1)], SP, True)
    return m.done('Cypress' + ('L' if far else ''), False)


def feather(far):
    """a young street tree, 5.6 m: a slim leaning trunk, forks, an open flat crown of feathery leaves with sky between them"""
    m = M(); rr = random.Random(12); tips = []
    def limb(p, d, L, r, lev):
        n = 3 if lev == 0 else 2; seg = (5 if far else 9) if lev == 0 else (3 if far else 5); ring = None
        for i in range(n + 1):
            u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u = u / np.linalg.norm(u); w = np.cross(d, u); q = r * (1 - .42 * i / n); cur = [tuple(p + (u * math.cos(2 * pi * k / seg) + w * math.sin(2 * pi * k / seg)) * q) for k in range(seg + 1)]
            if ring:
                for k in range(seg): m.face([ring[k], ring[k + 1], cur[k + 1], cur[k]][::-1], [(k / seg, i * .4), ((k + 1) / seg, i * .4), ((k + 1) / seg, (i + 1) * .4), (k / seg, (i + 1) * .4)][::-1], TB, True)
            ring = cur
            if i < n: p = p + d * L / n; d = d + np.array([rr.uniform(-.12, .12), rr.uniform(-.12, .12), .05]); d = d / np.linalg.norm(d)
            if lev >= 1 and i > 0: tips.append((p, d))
        if lev < 2:
            k = 5 if lev == 0 else 3; a0 = rr.random() * 6
            for j in range(k): a = a0 + j * 2 * pi / k + rr.uniform(-.3, .3); e = rr.uniform(.35, .8) if lev == 0 else rr.uniform(.15, .65); q = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); q = q + d * .35; limb(p, q / np.linalg.norm(q), L * (.72 if lev == 0 else .72), r * .5, lev + 1)
    limb(np.array([0, 0, -.05]), np.array([.07, .03, 1]) / 1.003, 2.55, .075, 0)
    c = np.mean([t[0] for t in tips], 0); k = 2 if far else 8; s0 = 1.25 if far else .82
    for p, d in tips:
        for j in range(k):
            a = rr.random() * 2 * pi; o = p - c; o = o / (np.linalg.norm(o) + 1e-6); e = np.array([math.cos(a), math.sin(a), rr.uniform(-.15, .75)]) + o * .8 + d * .3; e = e / np.linalg.norm(e); u = np.cross(e, (rr.uniform(-.5, .5), rr.uniform(-.5, .5), 1)); u = u / np.linalg.norm(u); L = s0 * rr.uniform(.8, 1.2); w = L * .5; b = p + np.array([rr.uniform(-.2, .2) for _ in range(3)]); t = b + e * L
            m.face([tuple(b - u * w), tuple(b + u * w), tuple(t + u * w), tuple(t - u * w)], [(0, 0), (1, 0), (1, 1), (0, 1)], LF, True)
    return m.done('Feather' + ('L' if far else ''), False)


def mast():
    m = M(); m.lathe([(.17, 0), (.17, .03), (.125, .05), (.12, 7.4)], MT, 14); m.lathe([(.11, 7.4), (.11, 8.35)], GL, 14); m.lathe([(.125, 8.35), (.125, 8.5), (0, 8.52)], MT, 14)
    for z in (7.62, 7.87, 8.12): m.lathe([(.118, z), (.118, z + .03)], MT, 14)
    return m.done('Mast')


def plate(m, O, t, mt, at=(0, 0, 0), ax=((1, 0, 0), (0, 1, 0)), r=.006, seg=2, k=.8, grain=0):
    """a board cut to the outline O (2D, anticlockwise), t thick (from the plane, along ax0 x ax1), its edges rounded by r;
    ax: the plane's two directions; grain: which of them the grain follows"""
    import bmesh
    from mathutils import Vector as V
    X, Y = V(ax[0]).normalized(), V(ax[1]).normalized(); Z = X.cross(Y); b = bmesh.new()
    lo = [b.verts.new((x, y, 0)) for x, y in O]; hi = [b.verts.new((x, y, t)) for x, y in O]; n = len(O)
    b.faces.new(lo[::-1]); b.faces.new(hi); [b.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i])) for i in range(n)]
    if r:
        E = [e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .7]
        bmesh.ops.bevel(b, geom=E, offset=r, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    ou, ov = R.random(), R.random(); b.normal_update()
    for f in b.faces:
        nx = f.normal; q = max(range(3), key=lambda i: abs(nx[i])); P, U = [], []
        for v in f.verts:
            c = v.co; g, w = (c.x, c.y) if grain == 0 else (c.y, c.x)
            u_, v_ = (g, w) if q == 2 else (g, c.z) if (q == 1) == (grain == 0) else (c.z * .3, w)
            P.append(tuple(V(at) + X * c.x + Y * c.y + Z * c.z)); U.append((u_ / k + ou, v_ / k + ov))
        s_ = m.face(P, U, mt, True)
    b.free()


def rect(w, h, x=0, y=0): return [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]


def screw(m, p, n, r=.008):
    """a flat bolt head lying on the face with normal n"""
    from mathutils import Vector as V
    n = V(n).normalized(); a = n.orthogonal().normalized(); b = n.cross(a); p = V(p); c = [p + (a * math.cos(i * pi / 3) + b * math.sin(i * pi / 3)) * r + n * .0025 for i in range(6)]
    m.face([tuple(q) for q in c], [(.5, .5)] * 6, MT)


def lounger():
    """a park bench: hardwood boards with rounded edges on a steel frame, over two cast concrete feet; 2.4 m"""
    m = M(); w, g = .096, .014; n = 7; y0 = -.365
    for k in range(n):       # the seat
        y = y0 + k * (w + g); plate(m, rect(2.4 + R.uniform(-.004, .004), w, 0, y + w / 2), .042, WD, (0, 0, .398 + R.uniform(0, .0015)), r=.007)
        for x in (-.95, .95): [screw(m, (x + d, y + w / 2 + e, .4412), (0, 0, 1)) for d, e in ((-.03, .022), (.03, -.022))]
    lean = math.radians(14); up = (0, math.sin(lean), math.cos(lean)); bk = (0, math.cos(lean), -math.sin(lean)); B0 = (0, .425, .47)
    for k in range(4):       # the back
        h = .01 + k * .114; at = tuple(B0[i] + up[i] * h for i in range(3)); plate(m, rect(2.4 + R.uniform(-.004, .004), w, 0, w / 2), .036, WD, at, ((1, 0, 0), up), r=.007)
        for x in (-.95, .95): [screw(m, tuple(at[i] + up[i] * (w / 2 + e) + (x if i == 0 else 0) - bk[i] * .001 - 0 for i in range(3)), tuple(-q for q in bk), .008) for e in (-.022, .022)]
    for x in (-.95, .95):
        for d in (-.045, .045):   # (the flat steel under the boards, turned up behind the back)
            plate(m, rect(.80, .035, .055, .38), .010, MT, (x + d - .005, 0, 0), ((0, 1, 0), (0, 0, 1)), r=.002, seg=1)
        at = tuple(B0[i] + (up[i] * -.09) - bk[i] * -.0 for i in range(3)); plate(m, rect(.07, .54, 0, .27), .010, MT, (x, at[1], at[2]), ((-1, 0, 0), up), r=.002, seg=1)
        # the concrete foot, wider at the top, with a recessed base
        plate(m, [(-.29, .03), (.29, .03), (.335, .362), (-.335, .362)], .15, CO, (x - .075, 0, 0), ((0, 1, 0), (0, 0, 1)), r=.012, k=1.0); plate(m, rect(.50, .05, 0, .02), .11, DK, (x - .055, 0, 0), ((0, 1, 0), (0, 0, 1)), r=0)
    return m.done('Lounger')


def chair():
    """a slatted garden chair with wide arms: a fanned back of rounded boards, a hollowed seat (painted; tinted in the game)"""
    m = M(); YZ = ((0, 1, 0), (0, 0, 1)); top = [(-.33, .355), (-.25, .365), (-.10, .325), (.05, .275), (.17, .225)]
    zt = lambda y: float(np.interp(y, [p[0] for p in top], [p[1] for p in top]))
    for x in (-.255, .225): plate(m, [(-.335, .235), (-.05, .205), (.18, .115), (.47, 0), (.60, 0), (.62, .035), (.17, .222), (.05, .272), (-.10, .322), (-.25, .362), (-.335, .345)], .030, CH, (x, 0, 0), YZ, r=.004, seg=1)
    for x in (-.290, .258): plate(m, rect(.095, .545, -.255, .2725), .032, CH, (x, 0, 0), YZ, r=.005, seg=1, grain=1)
    for sg in (-1, 1):       # the arms, broad in front; a bracket under each
        O = [(.215, -.36), (.375, -.36), (.392, -.34), (.392, -.12), (.365, .12), (.33, .40), (.27, .40), (.25, .10), (.205, -.10), (.20, -.345)]; O = O if sg > 0 else [(-x, y) for x, y in O[::-1]]
        plate(m, O, .026, CH, (0, 0, .545), r=.007, grain=1); plate(m, [(-.06, .36), (.02, .545), (-.06, .545)] if 0 else [(0, 0), (.075, .17), (0, .17)] if sg > 0 else [(0, 0), (0, .17), (-.075, .17)], .025, CH, (sg * .291, -.243, .374), ((1, 0, 0), (0, 0, 1)), r=0)
        for y in (-.275, -.235): screw(m, (sg * .30, y, .5712), (0, 0, 1), .007)
    ys = -.338
    for k in range(7):       # the seat's boards, following the hollow
        w = .066; ya, yb = ys + k * .0725, ys + k * .0725 + w; d = (0, w, zt(yb) - zt(ya)); plate(m, rect(.535, w, 0, w / 2), .020, CH, (0, ya, zt(ya) + .001), ((1, 0, 0), d), r=.005)
        for x in (-.24, .24): screw(m, (x, (ya + yb) / 2, (zt(ya) + zt(yb)) / 2 + .0225), (0, -d[2], d[1]), .006)
    lean = math.radians(27)
    for i in range(7):       # the back, a fan
        a = (i - 3) * math.radians(2.7); L = .80 - .022 * (i - 3) ** 2; w0, w1 = .056, .083; c, s = math.sin(a), math.cos(a)
        up = (c, math.sin(lean) * s, math.cos(lean) * s); sd = (s, -math.sin(lean) * c, -math.cos(lean) * c); r1 = w1 / 2
        O = [(-w0 / 2, 0), (w0 / 2, 0)] + [(r1 * math.cos(q), L - r1 * .8 + r1 * .8 * math.sin(q)) for q in np.linspace(0, pi, 7)]
        plate(m, [(-x, y) for x, y in O[::-1]], .018, CH, ((i - 3) * .064, .150, .200), (tuple(-q for q in sd), up), r=.005, grain=1)
        nb = (0, -math.cos(lean), math.sin(lean))
        for h in (.10, .40): screw(m, ((i - 3) * .064 + up[0] * h, .150 + up[1] * h + nb[1] * .001, .200 + up[2] * h + nb[2] * .001), nb, .006)
    for h, w in ((.10, .50), (.40, .60)): plate(m, rect(w, .06, 0, h), .024, CH, (0, .150 + .043 * math.cos(lean), .200 - .043 * math.sin(lean)), ((1, 0, 0), (0, math.sin(lean), math.cos(lean))), r=.004, seg=1)
    return m.done('Chair')


def shade(o):
    """the soft shadow in its joints and under it, kept in the vertices"""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; me = o.data; ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = ca
    H_ = [x for x in bpy.data.objects if x is not o]; [setattr(x, 'hide_render', True) for x in H_]
    g = M(); g.face([(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 0)] * 4, DK); go = g.done('shade_ground', False)
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    sc.world.light_settings.distance = .35; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); v = np.zeros(len(ca.data) * 4, np.float32); ca.data.foreach_get('color', v); v = v.reshape(-1, 4); v[:, :3] = .38 + .62 * np.clip(v[:, :3], 0, 1); v[:, 3] = 1; ca.data.foreach_set('color', v.ravel())
    bpy.data.objects.remove(go); [setattr(x, 'hide_render', False) for x in H_]
    for mt in me.materials: mt['vc'] = 1


O = [fountain(), date(False), date(True), cypress(False), cypress(True), feather(False), feather(True), mast(), lounger(), chair()]
for o in O[-2:]: shade(o)
for o in O: o.data.calc_loop_triangles(); print(o.name, len(o.data.loop_triangles), [round(v, 2) for v in o.dimensions])
out = os.path.join(A, 'dzsq.glb')
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_apply=True, export_yup=True, export_image_format='AUTO', export_image_quality=86, export_vertex_color='ACTIVE', export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_draco_position_quantization=14)
print(os.path.getsize(out) / 1e6, 'MB')
if RD:
    os.makedirs(RD, exist_ok=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 900, 560; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .68, .9, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
    su = bpy.data.lights.new('s', 'SUN'); su.energy = 4; su.angle = .01; so = bpy.data.objects.new('s', su); so.rotation_euler = (.7, .2, .6); sc.collection.objects.link(so); sc.view_settings.view_transform = 'AgX'
    g = M(); g.face([(-60, -60, -.01), (60, -60, -.01), (60, 60, -.01), (-60, 60, -.01)], [(0, 0), (1, 0), (1, 1), (0, 1)], mat('g', col=(.4, .39, .37))); g.done('g')
    for o, p in zip(O, ((0, 0), (12, -2), (18, 6), (11.2, -7), (15, 6), (7.4, -7.6), (3, -12), (9.4, -5), (3, -10.6), (5.6, -10.6))): o.location = (*p, 0)
    cd = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co
    from mathutils import Vector
    for n, p, t, l in (('wide', (-6, -21, 6), (4, 0, 2.2), 26), ('near', (4.6, -15, 1.7), (6.5, -6, 2.6), 28)): co.location = p; co.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = l; sc.render.filepath = os.path.join(RD, n + '.png'); bpy.ops.render.render(write_still=True)

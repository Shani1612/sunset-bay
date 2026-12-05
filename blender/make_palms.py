"""The city's date palms and street trees, as a game can draw them and as they look. The palms: a trunk covered in the diamond pattern of its
old leaf bases, a crown of fibrous 'boots' under the fronds, arching fronds of stiff leaflets in a V, and a skirt of
dry brown fronds hanging under them.

    python blender/make_palms.py -- city/assets/palms.glb

Writes Palm0, Palm1, Palm2 (8.5, 11 and 13.5 m) and their light versions Palm0L .. Palm2L (for distance), each
standing at the origin (glTF axes: y up), with three materials the game knows by name:
  PalmTrunk     the bark: colour and normal maps drawn here (tileable: the diamonds of the leaf bases, their fibre),
                the trunk unwrapped round it (u) and up it (v, in its own circumferences: square diamonds)
  PalmLeaf      the green fronds: a texture of leaflets on a transparent ground (the game cuts it at half alpha)
  PalmLeafDry   the dry fronds: the same, brown
Each frond is two strips in a V along its curved midrib (the leaflets rise from it on both sides), its leaflets
longest in the middle of the frond.
The street trees Tree0, Tree1 (6.5 and 8 m) and Tree0L, Tree1L: a trunk forking into limbs and twigs (TreeBark: grey
bark with shallow cracks, drawn here), and a rounded crown of leaf-cluster cards (Leaves: small broad leaves on a
transparent ground).
The riverside trees Willow, WillowL (11 m): a weeping willow, its trunk leaning, limbs arching up and out, and its
crown a curtain of hanging cards (WillowLeaves: long strands of narrow leaves on a transparent ground), and
Cottonwood, CottonwoodL (15 m): the street tree's form, taller and broader.
"""
import bpy, bmesh, os, sys, math, random
import numpy as np
from mathutils import Vector

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(A[0] if A else 'city/assets/palms.glb')
TEXN = 512


def log(*a):
    print('[palms]', *a, flush=True)


def to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return np.array([x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c])


def value_noise(n, cells, seed):
    """tileable value noise on an n x n grid with cells x cells lattice"""
    rng = np.random.default_rng(seed)
    g = rng.random((cells, cells))
    x = np.arange(n) / n * cells
    i0 = np.floor(x).astype(int); f = x - i0; f = f * f * (3 - 2 * f)
    i1 = (i0 + 1) % cells; i0 %= cells
    a = g[np.ix_(i0, i0)]; b = g[np.ix_(i0, i1)]; c = g[np.ix_(i1, i0)]; d = g[np.ix_(i1, i1)]
    fy, fx = f[:, None], f[None, :]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(n, seed, octaves=((4, 0.5), (8, 0.25), (16, 0.15), (32, 0.1))):
    return sum(w * value_noise(n, c, seed + k) for k, (c, w) in enumerate(octaves))


def image(name, rgba, alpha=False, colorspace='sRGB'):
    h, w = rgba.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=alpha)
    im.colorspace_settings.name = colorspace
    px = np.ones((h, w, 4), np.float32); px[..., :rgba.shape[2]] = rgba
    im.pixels.foreach_set(px[::-1].ravel())                      # (Blender's rows go up)
    im.pack()
    return im


# ---------------------------------------------------------------- the textures
def bark():
    """The trunk's tile: N diamonds round it and N up it (the tile is one circumference tall). Each diamond the stub of
    an old leaf base, bulging, its rim a fibrous groove; colour grey-brown, the fibre darker in the grooves."""
    n, N = TEXN, 9
    v, u = np.meshgrid(np.arange(n) / n, np.arange(n) / n, indexing='ij')
    a, b = (u * N + v * N) % 1.0, (u * N - v * N) % 1.0
    ea, eb = np.minimum(a, 1 - a), np.minimum(b, 1 - b)         # (distance to the two families of grooves)
    edge = np.minimum(ea, eb)
    bulge = np.clip(edge / 0.5, 0, 1) ** 0.6
    fib = fbm(n, 3, ((32, 0.5), (64, 0.3), (128, 0.2)))          # fibre
    streak = value_noise(n, 64, 9)[:, :] * 0.5 + value_noise(n, 16, 11) * 0.5
    # (each diamond a little different: its own bulge and shade, by a coarse noise over the tile)
    var = value_noise(n, N * 2, 21)
    h = bulge * (0.55 + 0.3 * var) + fib * 0.3 - (edge < 0.05) * 0.18
    base = srgb('#7d6e5c'); dark = srgb('#4a3d31'); light = srgb('#9a8b78')
    k = np.clip(0.5 + 0.3 * bulge + 0.35 * (fib - 0.5) + 0.25 * (streak - 0.5) + 0.2 * (var - 0.5), 0, 1)[..., None]
    col = dark * (1 - k) + base * k
    col = col * (1 - 0.15 * (bulge[..., None] > 0.85)) + light * 0.15 * (bulge[..., None] > 0.85)
    # the normal from the height (tileable differences)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * n / 2 / 120.0
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * n / 2 / 120.0
    nrm = np.stack([-gx, gy, np.ones_like(h)], -1); nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    return to_srgb(col), nrm * 0.5 + 0.5


def bleed(col, alpha):
    """the leaves' mean colour under the transparent ground (not black), so the filtered edge of the cut-out stays
    green and no dark rim shows round each leaf"""
    col = col.copy(); filled = alpha > 0.5
    if filled.any():
        col[~filled] = col[filled].mean(0)
    return col


def leaflets(seed, green):
    """A frond's half: u along the frond (0 at its base), v across (0 at the midrib, 1 at the leaflets' tips). The
    leaflets leave the midrib at about 35 degrees toward the tip, longest in the frond's middle; transparent between."""
    W, Hh = 1024, 256
    rng = np.random.default_rng(seed)
    v, u = np.meshgrid((np.arange(Hh) + 0.5) / Hh, (np.arange(W) + 0.5) / W, indexing='ij')
    alpha = np.zeros((Hh, W)); shade = np.zeros((Hh, W))
    nl = 70
    for i in range(nl):
        u0 = (i + rng.uniform(0.2, 0.8)) / nl
        prof = math.sin(math.pi * min(1.0, 0.08 + 0.95 * u0)) ** 0.7          # (shorter at the base and at the tip)
        L = prof * rng.uniform(0.85, 1.0)
        slope = 0.55 * rng.uniform(0.85, 1.15)                               # (du per dv: toward the tip)
        # a leaflet: from (u0, 0) to (u0 + slope * L * Hh/W, L); its width tapering, a little curve
        t = v / max(L, 1e-3)
        uc = u0 + slope * v * (Hh / W) * 1.0 + 0.004 * np.sin(t * 3.1)
        wdt = (0.0045 * (1 - t ** 1.5) + 0.0008) * (W / 1024)
        inside = (np.abs(u - uc) < wdt) & (t <= 1.0)
        alpha = np.maximum(alpha, inside * 1.0)
        shade = np.where(inside, 0.75 + 0.25 * np.cos((u - uc) / wdt * math.pi / 2) + rng.uniform(-0.08, 0.08), shade)
    # the midrib: a band along v = 0
    rib = v < 0.035
    alpha = np.maximum(alpha, rib * 1.0)
    if green:
        c0, c1 = srgb('#3f6a2a'), srgb('#7c9a4c')
    else:
        c0, c1 = srgb('#6e5636'), srgb('#b79a68')
    k = np.clip(shade * 0.7 + 0.3 * v, 0, 1)[..., None]
    col = c0 * (1 - k) + c1 * k
    col = np.where(rib[..., None], (c1 * 0.8 + srgb('#c8b878') * 0.2), col)
    return np.concatenate([to_srgb(bleed(col, alpha)), alpha[..., None]], -1)


def materials():
    # the bark
    col, nrm = bark()
    mt = bpy.data.materials.new('PalmTrunk'); mt.use_nodes = True
    nt = mt.node_tree; b = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = image('palm_bark', col)
    nt.links.new(ti.outputs['Color'], b.inputs['Base Color'])
    tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = image('palm_bark_n', nrm, colorspace='Non-Color')
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.9
    out = [mt]
    # the fronds: green, dry
    for name, green, seed in (('PalmLeaf', True, 5), ('PalmLeafDry', False, 6)):
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; b = nt.nodes['Principled BSDF']
        ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = image('palm_' + ('leaf' if green else 'dry'), leaflets(seed, green), alpha=True)
        nt.links.new(ti.outputs['Color'], b.inputs['Base Color'])
        nt.links.new(ti.outputs['Alpha'], b.inputs['Alpha'])
        b.inputs['Roughness'].default_value = 0.6 if green else 0.85
        out.append(m)
    return out


# ---------------------------------------------------------------- the palm
def palm(name, H, seed, detailed):
    rng = random.Random(seed)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    lean, la = rng.uniform(0.025, 0.07) * H, rng.uniform(0, 2 * math.pi)

    def axis(t):
        b = lean * t * t
        return Vector((b * math.cos(la), b * math.sin(la), H * t))

    def face(vs, uvs, mi, smooth=True):
        f = bm.faces.new(vs)
        for loop, c in zip(f.loops, uvs):
            loop[uv].uv = c
        f.material_index = mi; f.smooth = smooth
        return f

    # the trunk: wider at its foot, a slight swell; u round it, v up it in circumferences
    nr, seg = (60, 22) if detailed else (14, 8)
    R0 = 0.24 + 0.015 * H / 11
    circ = 2 * math.pi * R0
    rings = []
    for i in range(nr + 1):
        t = i / nr
        r = R0 * (1.25 - 0.25 * min(1.0, t * 6)) * (1 - 0.12 * t) * (1 + 0.04 * math.sin(t * 9 + seed))
        c = axis(t)
        rings.append([bm.verts.new(c + Vector((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), 0))) for k in range(seg)])
    for i in range(nr):
        v0, v1 = H * i / nr / circ, H * (i + 1) / nr / circ
        for k in range(seg):
            k1 = (k + 1) % seg
            face((rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]),
                 ((k / seg, v0), ((k + 1) / seg, v0), ((k + 1) / seg, v1), (k / seg, v1)), 0)
    top = axis(1.0)
    # the boots: old frond bases, fibrous, standing out under the crown (the bark's texture)
    nb = 18 if detailed else 8
    for j in range(nb):
        az = 2 * math.pi * j / nb + rng.uniform(-0.1, 0.1)
        d = Vector((math.cos(az), math.sin(az), 0)); side = Vector((-d.y, d.x, 0))
        base = Vector((top.x, top.y, top.z - rng.uniform(0.2, 0.9))) + d * R0 * 0.8
        tip = base + d * rng.uniform(0.25, 0.4) + Vector((0, 0, rng.uniform(0.35, 0.6)))
        w = 0.09
        face((bm.verts.new(base - side * w), bm.verts.new(base + side * w), bm.verts.new(tip + side * w * 0.6), bm.verts.new(tip - side * w * 0.6)),
             ((0, 0), (0.25, 0), (0.25, 0.5), (0, 0.5)), 0, smooth=False)
    # the fronds: green ones arching out (three tiers, the lower drooping more), a skirt of dry ones hanging
    nf = 30 if detailed else 14
    ndry = 9 if detailed else 4
    for i in range(nf + ndry):
        dry = i >= nf
        k, cnt = (i, nf) if not dry else (i - nf, ndry)
        az = 2 * math.pi * (k + rng.uniform(-0.3, 0.3)) / cnt + (0.3 if dry else 0.0)
        if dry:
            el0, droop = rng.uniform(-1.35, -1.0), rng.uniform(0.0, 0.3)
        else:
            tier = k % 3
            el0 = (0.95, 0.5, 0.1)[tier] + rng.uniform(-0.15, 0.15)
            droop = (0.9, 1.3, 1.6)[tier] * rng.uniform(0.85, 1.15)
        L = rng.uniform(3.6, 4.6) * (H / 11) ** 0.3 * (0.75 if dry else 1.0)
        npts = 10 if detailed else 5
        d_az, side = Vector((math.cos(az), math.sin(az), 0)), Vector((-math.sin(az), math.cos(az), 0))
        pts, p = [], top + Vector((0, 0, 0.15)) + d_az * 0.15
        for j in range(npts + 1):
            el = el0 - droop * (j / npts) ** 2
            pts.append(p.copy())
            p = p + (d_az * math.cos(el) + Vector((0, 0, math.sin(el)))) * (L / npts)
        wmax = (0.55 if not dry else 0.4) * (L / 4.2)
        for sg in (1, -1):
            # one side of the V: from the midrib outward and up (the leaflets' length its width); the texture's
            # v = 1 at the midrib (its first rows), 0 at the leaflets' tips
            edge = []
            for j in range(npts + 1):
                sfrac = j / npts
                w = wmax * math.sin(math.pi * min(1.0, 0.1 + sfrac * 0.95)) ** 0.6
                dirv = (side * sg * math.cos(0.6) + Vector((0, 0, 1)) * math.sin(0.6) * (0.4 if dry else 1.0)).normalized()
                edge.append((bm.verts.new(pts[j]), bm.verts.new(pts[j] + dirv * w), sfrac))
            for j in range(npts):
                a0, b0, s0 = edge[j]; a1, b1, s1 = edge[j + 1]
                face((a0, a1, b1, b0), ((s0, 1.0), (s1, 1.0), (s1, 0.0), (s0, 0.0)), 2 if dry else 1)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob['height'] = H
    return ob




# ---------------------------------------------------------------- the street trees (Tree0, Tree1)
def bark_tree():
    """a tree's grey-brown bark: shallow cracks running up it, lichen-light patches"""
    n = TEXN
    v, u = np.meshgrid(np.arange(n) / n, np.arange(n) / n, indexing='ij')
    cr = value_noise(n, 24, 31)                                  # (cracks: stretched along the trunk: x noise)
    cr = np.abs(np.sin((u * 18 + 0.6 * fbm(n, 33)) * math.pi))
    crack = np.clip((0.18 - cr) / 0.18, 0, 1)
    fib = fbm(n, 35)
    h = 0.6 - 0.5 * crack + 0.3 * (fib - 0.5)
    base, dark, light = srgb('#6f665c'), srgb('#3b342d'), srgb('#9a9286')
    k = np.clip(0.55 + 0.4 * (fib - 0.5) - 0.6 * crack, 0, 1)[..., None]
    col = dark * (1 - k) + base * k
    lic = (value_noise(n, 8, 37) > 0.7)[..., None] * 0.25
    col = col * (1 - lic) + light * lic
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * n / 2 / 120.0
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * n / 2 / 120.0
    nrm = np.stack([-gx, gy, np.ones_like(h)], -1); nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    return to_srgb(col), nrm * 0.5 + 0.5


def leaf_cluster(seed):
    """a cluster of small broad leaves (a ficus' or a plane's twig) on a transparent ground: each leaf an ellipse
    with its own shade, lighter toward the cluster's outside, a midrib line"""
    n = 512
    rng = np.random.default_rng(seed)
    yy, xx = np.meshgrid(np.arange(n) + 0.5, np.arange(n) + 0.5, indexing='ij')
    alpha = np.zeros((n, n)); col = np.zeros((n, n, 3))
    c0, c1, c2 = srgb('#24401c'), srgb('#4f7a2e'), srgb('#8aa856')
    for k in range(420):
        r = math.sqrt(rng.random()) * 0.46 * n; a = rng.uniform(0, 2 * math.pi)
        cx, cy = n / 2 + r * math.cos(a), n / 2 + r * math.sin(a)
        L, Wd = rng.uniform(16, 26), rng.uniform(7, 11)
        ang = a + rng.uniform(-0.9, 0.9)
        dx, dy = xx - cx, yy - cy
        p = (dx * math.cos(ang) + dy * math.sin(ang)) / L
        q = (-dx * math.sin(ang) + dy * math.cos(ang)) / Wd
        inside = p * p + q * q < 1.0
        if not inside.any():
            continue
        t = rng.random() * 0.6 + 0.4 * (r / (0.46 * n))                      # (lighter outside)
        shade = (c0 * (1 - t) + c1 * t) if t < 0.85 else (c1 * (1 - (t - 0.85) / 0.15) + c2 * ((t - 0.85) / 0.15))
        lit = 0.85 + 0.15 * (1 - np.abs(q))                                   # (rounded across the leaf)
        rib = np.abs(q) < 0.08
        leafcol = shade[None, None, :] * lit[..., None] * np.where(rib[..., None], 1.15, 1.0)
        col = np.where(inside[..., None], leafcol, col)
        alpha = np.maximum(alpha, inside * 1.0)
    return np.concatenate([to_srgb(bleed(col, alpha)), alpha[..., None]], -1)


def tree_materials():
    col, nrm = bark_tree()
    mt = bpy.data.materials.new('TreeBark'); mt.use_nodes = True
    nt = mt.node_tree; b = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = image('tree_bark', col)
    nt.links.new(ti.outputs['Color'], b.inputs['Base Color'])
    tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = image('tree_bark_n', nrm, colorspace='Non-Color')
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.9
    ml = bpy.data.materials.new('Leaves'); ml.use_nodes = True
    nt = ml.node_tree; b = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = image('tree_leaves', leaf_cluster(41), alpha=True)
    nt.links.new(ti.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(ti.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = 0.65
    return [mt, ml]


def tree(name, H, seed, detailed):
    """A broad street tree: a trunk forking into three or four limbs, each forking again, and a rounded crown of
    leaf clusters on their twigs (cards facing out, a little at random)"""
    rng = random.Random(seed)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    seg = 12 if detailed else 6

    def limb(a, b, r0, r1):
        d = (b - a).normalized(); q = d.to_track_quat('Z', 'Y')
        L = (b - a).length; circ = 2 * math.pi * r0
        ra = [bm.verts.new(a + q @ Vector((r0 * math.cos(2 * math.pi * k / seg), r0 * math.sin(2 * math.pi * k / seg), 0))) for k in range(seg)]
        rb = [bm.verts.new(b + q @ Vector((r1 * math.cos(2 * math.pi * k / seg), r1 * math.sin(2 * math.pi * k / seg), 0))) for k in range(seg)]
        for k in range(seg):
            k1 = (k + 1) % seg
            f = bm.faces.new((ra[k], ra[k1], rb[k1], rb[k])); f.material_index = 0; f.smooth = True
            for loop, c in zip(f.loops, ((k / seg, 0), ((k + 1) / seg, 0), ((k + 1) / seg, L / circ / 3), (k / seg, L / circ / 3))):
                loop[uv].uv = c
    trunk_h = 0.38 * H
    top = Vector((rng.uniform(-0.1, 0.1), rng.uniform(-0.1, 0.1), trunk_h))
    limb(Vector((0, 0, 0)), top, 0.2 * H / 7, 0.15 * H / 7)
    ends = []
    nl = rng.randint(3, 4)
    for i in range(nl):
        az = 2 * math.pi * i / nl + rng.uniform(-0.3, 0.3)
        out = Vector((math.cos(az), math.sin(az), 0))
        mid = top + out * 0.25 * H + Vector((0, 0, 0.22 * H))
        limb(top, mid, 0.1 * H / 7, 0.07 * H / 7)
        for j in range(2):
            az2 = az + rng.uniform(-0.7, 0.7)
            e = mid + Vector((math.cos(az2), math.sin(az2), 0)) * 0.15 * H + Vector((0, 0, rng.uniform(0.1, 0.25) * H))
            if detailed:
                limb(mid, e, 0.06 * H / 7, 0.03 * H / 7)
            ends.append(e)
    # the crown: leaf cards over an ellipsoid round the limbs' ends, denser outside, facing out
    c = Vector((0, 0, 0.66 * H)); rad = Vector((0.36 * H, 0.36 * H, 0.27 * H))
    ncard, size = (230, 0.85 * H / 6) if detailed else (60, 1.6 * H / 6)
    for i in range(ncard):
        while True:
            v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
            if 0.45 < v.length <= 1:
                break
        p = c + Vector((v.x * rad.x, v.y * rad.y, v.z * rad.z))
        nrm = (v.normalized() + Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(-0.2, 0.6)))).normalized()
        q = nrm.to_track_quat('Z', 'Y') @ __import__('mathutils').Quaternion((0, 0, 1), rng.uniform(0, 2 * math.pi))
        sz = size * rng.uniform(0.8, 1.25)
        vs = [bm.verts.new(p + q @ Vector((x * sz / 2, y * sz / 2, 0))) for (x, y) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f = bm.faces.new(vs); f.material_index = 1
        for loop, cc in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            loop[uv].uv = cc
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob['height'] = H
    return ob


def willow_strands(seed):
    """long hanging strands of narrow leaves on a transparent ground: each strand from the top down (row 0 is the
    image's top), swaying a little, its leaves in pairs pointing down and out, lighter toward its tip"""
    n = 512
    rng = np.random.default_rng(seed)
    yy, xx = np.meshgrid(np.arange(n) + 0.5, np.arange(n) + 0.5, indexing='ij')
    alpha = np.zeros((n, n)); col = np.zeros((n, n, 3))
    c0, c1, c2 = srgb('#2a4017'), srgb('#4f6a26'), srgb('#7f9444')
    for k in range(20):
        x0 = rng.uniform(12, n - 12); ln = rng.uniform(0.55, 1.0) * n; amp = rng.uniform(4, 12); ph = rng.uniform(0, 6.28)
        sx = lambda y: x0 + amp * math.sin(y / n * 3.0 + ph)
        for y in np.arange(rng.uniform(0, 14), ln, rng.uniform(7, 10)):
            t = y / n
            for sd in (-1, 1):
                ang = math.radians(rng.uniform(15, 35)) * sd
                L, Wd = rng.uniform(11, 17), rng.uniform(1.8, 2.8)
                cx, cy = sx(y) + sd * 1.5, y
                dx, dy = xx - cx, yy - cy
                ca, sa = math.cos(math.pi / 2 - ang), math.sin(math.pi / 2 - ang)
                p = (dx * ca + dy * sa) / L - 0.9
                q = (-dx * sa + dy * ca) / Wd
                inside = (p * p + q * q < 1.0)
                if not inside.any():
                    continue
                u = rng.random() * 0.5 + 0.5 * t
                shade = c0 * (1 - u) + c1 * u if u < 0.8 else c1 * (1 - (u - 0.8) / 0.2) + c2 * ((u - 0.8) / 0.2)
                lit = 0.85 + 0.15 * (1 - np.abs(q))
                col = np.where(inside[..., None], shade[None, None, :] * lit[..., None], col)
                alpha = np.maximum(alpha, inside * 1.0)
        stem = (np.abs(xx - np.vectorize(sx)(yy)) < 0.9) & (yy < ln)
        col = np.where(stem[..., None], srgb('#4b4a2a')[None, None, :], col); alpha = np.maximum(alpha, stem * 1.0)
    return np.concatenate([to_srgb(bleed(col, alpha)), alpha[..., None]], -1)


def willow_material():
    ml = bpy.data.materials.new('WillowLeaves'); ml.use_nodes = True
    nt = ml.node_tree; b = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = image('willow_leaves', willow_strands(53), alpha=True)
    nt.links.new(ti.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(ti.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = 0.6
    return ml


def willow(name, H, seed, detailed):
    """A weeping willow: a leaning trunk, four or five limbs arching up and out, and the crown a curtain of hanging
    strand cards round its outside (each facing out, from the crown's shoulder down to near the ground) with more
    cards across its top"""
    rng = random.Random(seed)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    seg = 10 if detailed else 6

    def limb(a, b, r0, r1):
        d = (b - a).normalized(); q = d.to_track_quat('Z', 'Y')
        L = (b - a).length; circ = 2 * math.pi * r0
        ra = [bm.verts.new(a + q @ Vector((r0 * math.cos(2 * math.pi * k / seg), r0 * math.sin(2 * math.pi * k / seg), 0))) for k in range(seg)]
        rb = [bm.verts.new(b + q @ Vector((r1 * math.cos(2 * math.pi * k / seg), r1 * math.sin(2 * math.pi * k / seg), 0))) for k in range(seg)]
        for k in range(seg):
            k1 = (k + 1) % seg
            f = bm.faces.new((ra[k], ra[k1], rb[k1], rb[k])); f.material_index = 0; f.smooth = True
            for loop, c in zip(f.loops, ((k / seg, 0), ((k + 1) / seg, 0), ((k + 1) / seg, L / circ / 3), (k / seg, L / circ / 3))):
                loop[uv].uv = c

    def card(top, out, w, h, tilt):
        """a card hanging from top, facing out (horizontal), tilted out at its foot by tilt radians"""
        o = Vector((out.x, out.y, 0)).normalized(); side = Vector((-o.y, o.x, 0))
        down = Vector((0, 0, -1)) * math.cos(tilt) + o * math.sin(tilt)
        vs = [bm.verts.new(top - side * w / 2), bm.verts.new(top + side * w / 2),
              bm.verts.new(top + side * w / 2 + down * h), bm.verts.new(top - side * w / 2 + down * h)]
        f = bm.faces.new(vs); f.material_index = 1
        for loop, c in zip(f.loops, ((0, 1), (1, 1), (1, 0), (0, 0))):
            loop[uv].uv = c

    lean = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)).normalized() * 0.08 * H
    top = Vector((0, 0, 0.3 * H)) + lean
    limb(Vector((0, 0, -0.1)), top, 0.07 * H / 2.5, 0.055 * H / 2.5)
    nl = rng.randint(4, 5)
    for i in range(nl):
        az = 2 * math.pi * i / nl + rng.uniform(-0.3, 0.3)
        out = Vector((math.cos(az), math.sin(az), 0))
        mid = top + out * 0.16 * H + Vector((0, 0, 0.28 * H))
        end = mid + out * 0.2 * H + Vector((0, 0, 0.16 * H))
        limb(top, mid, 0.03 * H / 2.5, 0.02 * H / 2.5)
        if detailed:
            limb(mid, end, 0.02 * H / 2.5, 0.008 * H / 2.5)
    c = Vector((0, 0, 0.66 * H)) + lean * 0.6; R, Rz = 0.42 * H, 0.26 * H
    nside, ntop = (80, 30) if detailed else (30, 12)
    for i in range(nside):
        az = 2 * math.pi * (i + rng.random() * 0.8) / nside; el = rng.uniform(0.15, 0.75)
        out = Vector((math.cos(az), math.sin(az), 0))
        p = c + out * R * math.cos(el) * rng.uniform(0.9, 1.05) + Vector((0, 0, Rz * math.sin(el)))
        h = min(p.z - 0.6, rng.uniform(0.45, 0.72) * H)
        card(p, out, rng.uniform(1.3, 2.0) * (1 if detailed else 1.6), h, rng.uniform(0.05, 0.22))
    for i in range(ntop):
        az = rng.uniform(0, 2 * math.pi); r = math.sqrt(rng.random()) * R * 0.85
        out = Vector((math.cos(az), math.sin(az), 0))
        p = c + out * r + Vector((0, 0, Rz * (1 - (r / R) ** 2) ** 0.5 + 0.3))
        card(p, out, rng.uniform(1.4, 2.2) * (1 if detailed else 1.6), rng.uniform(0.2, 0.32) * H, rng.uniform(0.5, 1.0))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob['height'] = H
    return ob


bpy.ops.wm.read_factory_settings(use_empty=True)
MATS = materials()
TMATS = tree_materials()
obs = []
for k, (H, seed) in enumerate(((8.5, 3), (11.0, 7), (13.5, 11))):
    for d in (True, False):
        ob = palm('Palm%d%s' % (k, '' if d else 'L'), H, seed, d)
        for m in MATS:
            ob.data.materials.append(m)
        obs.append(ob)
        log(ob.name, len(ob.data.polygons), 'faces')
for k, (H, seed) in enumerate(((6.5, 2), (8.0, 5))):
    for d in (True, False):
        ob = tree('Tree%d%s' % (k, '' if d else 'L'), H, seed, d)
        for m in TMATS:
            ob.data.materials.append(m)
        obs.append(ob)
        log(ob.name, len(ob.data.polygons), 'faces')
WMAT = willow_material()
for d in (True, False):
    ob = willow('Willow%s' % ('' if d else 'L'), 11.0, 13, d)
    ob.data.materials.append(TMATS[0]); ob.data.materials.append(WMAT)
    obs.append(ob)
    log(ob.name, len(ob.data.polygons), 'faces')
    ob = tree('Cottonwood%s' % ('' if d else 'L'), 15.0, 17, d)
    for m in TMATS:
        ob.data.materials.append(m)
    obs.append(ob)
    log(ob.name, len(ob.data.polygons), 'faces')
bpy.ops.object.select_all(action='DESELECT')
for ob in obs:
    ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_extras=True, export_yup=True,
                          export_apply=True, export_materials='EXPORT', export_image_format='AUTO')
log('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')

"""The country's ground, baked in Cycles as seamless tiles: the crops of a Midwest summer seen from above and close by.

    python blender/make_fields.py [--quick]          (Blender's bpy module)

Writes city/assets/tex/fields_albedo.jpg, fields_normal.jpg (an atlas of 4 x 2 tiles, each with a 16 px gutter
copied round from its own opposite edge, so the game can sample it with its own repeat) and fields.json (each tile's
place in the atlas and the metres it covers). The tiles:

  corn       10 rows at 76 cm (30 in): the canopy of long leaves arching over the rows, the dark rows between,
             a few tassels
  soy        10 rows of soybeans: round leaflets in clumps, the soil showing between the rows
  wheat      ripe wheat: golden heads in fine streaks along the drill rows (19 cm), wind-flattened patches
  plowed     tilled ground: furrows 76 cm apart, clods, last year's straw in it
  pasture    grazed grass: tussocks, clover, dry patches, the cattle's trodden earth
  hay        a cut hayfield: pale stubble, the raked windrows lying in it
  gravel     a gravel road's crushed limestone: stones of a few sizes, the fines between them
  dirt       a farmyard's packed earth: tyre marks, gravel pressed in, a little grass at its edges

All noise runs on a torus (4D) so each tile's edges meet; the rows are whole sine periods across it.
"""
import bpy, os, sys, math, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'city', 'assets', 'tex')
QUICK = '--quick' in sys.argv
T = 256 if QUICK else 512             # (a tile's pixels, its gutters included)
G = 16                                # (the gutter)

TILES = [  # name, metres across, rows across it (0: none)
    ('corn', 7.6, 10), ('soy', 7.6, 10), ('wheat', 3.8, 20), ('plowed', 7.6, 10),
    ('pasture', 5.0, 0), ('hay', 7.6, 4), ('gravel', 3.0, 0), ('dirt', 5.0, 0)]


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


class NT:
    """A node tree's little language: math on sockets, noise and voronoi on a torus (so the tile repeats)."""

    def __init__(self, mat, size):
        self.m = mat; self.N = mat.node_tree.nodes; self.L = mat.node_tree.links; self.size = size
        uv = self.node('ShaderNodeTexCoord').outputs['UV']
        sep = self.node('ShaderNodeSeparateXYZ'); self.L.new(uv, sep.inputs[0])
        self.u, self.v = sep.outputs[0], sep.outputs[1]
        au, av = self.op('MULTIPLY', self.u, 2 * math.pi), self.op('MULTIPLY', self.v, 2 * math.pi)
        self.cu, self.su, self.cv, self.sv = self.op('COSINE', au), self.op('SINE', au), self.op('COSINE', av), self.op('SINE', av)

    def node(self, t, **kw):
        n = self.N.new(t)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def op(self, o, a, b=None, clamp=False):
        n = self.node('ShaderNodeMath', operation=o, use_clamp=clamp)
        for i, x in enumerate((a, b)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                self.L.new(x, n.inputs[i])
        return n.outputs[0]

    def torus(self, sx=1.0, sy=1.0):
        R = self.size / (2 * math.pi)
        c = self.node('ShaderNodeCombineXYZ')
        self.L.new(self.op('MULTIPLY', self.cu, R * sx), c.inputs[0]); self.L.new(self.op('MULTIPLY', self.su, R * sx), c.inputs[1])
        self.L.new(self.op('MULTIPLY', self.cv, R * sy), c.inputs[2])
        return c.outputs[0], self.op('MULTIPLY', self.sv, R * sy)

    def noise(self, scale, detail=4, rough=0.55, sx=1.0, sy=1.0, seed=0.0):
        """smooth noise, 0..1, features about 1/scale metres (sx, sy: stretched across, along)"""
        vec, w = self.torus(sx, sy)
        n = self.node('ShaderNodeTexNoise', noise_dimensions='4D')
        n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = rough
        self.L.new(vec, n.inputs['Vector']); self.L.new(self.op('ADD', w, seed), n.inputs['W'])
        return n.outputs['Fac']

    def cells(self, scale, out='Distance', feature='F1', seed=0.0, sx=1.0, sy=1.0):
        vec, w = self.torus(sx, sy)
        n = self.node('ShaderNodeTexVoronoi', voronoi_dimensions='4D', feature=feature)
        n.inputs['Scale'].default_value = scale
        self.L.new(vec, n.inputs['Vector']); self.L.new(self.op('ADD', w, seed), n.inputs['W'])
        return n.outputs[out]

    def rows(self, n, sharp=1.0, phase=0.0):
        """0 in the middle of each of n rows across u, 1 between them (a soft profile)"""
        s = self.op('SINE', self.op('ADD', self.op('MULTIPLY', self.u, 2 * math.pi * n), phase))
        return self.op('POWER', self.op('MULTIPLY', self.op('ADD', s, 1.0), 0.5), sharp)

    def mix(self, fac, a, c):
        n = self.node('ShaderNodeMix', data_type='RGBA'); self.L.new(fac, n.inputs[0])
        for i, x in ((6, a), (7, c)):
            if isinstance(x, tuple):
                n.inputs[i].default_value = x + (1,)
            else:
                self.L.new(x, n.inputs[i])
        return n.outputs[2]

    def ramp(self, x, lo, hi):
        """x mapped from lo..hi to 0..1, clamped"""
        return self.op('MULTIPLY', self.op('SUBTRACT', x, lo), 1.0 / (hi - lo), clamp=True)


# ---- each tile: (its colour, its height 0..1)
def corn(t, nr):
    row = t.rows(nr, 3.0)                                   # (1 between the rows: shade, a glimpse of soil)
    leaf = t.noise(9.0, 5, 0.6, 1.0, 0.35, 1.0)              # (long leaves, mostly along the rows)
    leaf2 = t.noise(14.0, 4, 0.6, 0.45, 1.0, 4.0)            # (and some across them)
    blades = t.op('MAXIMUM', t.ramp(leaf, 0.36, 0.66), t.ramp(leaf2, 0.42, 0.7))
    cover = t.op('SUBTRACT', blades, t.op('MULTIPLY', t.ramp(row, 0.8, 1.0), 0.75))
    cover = t.op('MAXIMUM', cover, 0.0)
    patch = t.noise(0.35, 3, 0.5, seed=7.0)
    tassel = t.op('GREATER_THAN', t.noise(30.0, 2, 0.5, seed=13.0), 0.74)
    tassel = t.op('MULTIPLY', tassel, t.op('SUBTRACT', 1.0, row))
    base = t.mix(patch, srgb('#3a6223'), srgb('#4f7a2b'))
    lit = t.mix(t.ramp(leaf, 0.55, 0.9), base, srgb('#7aa046'))
    col = t.mix(t.ramp(cover, 0.0, 0.5), srgb('#1b2510'), lit)
    col = t.mix(t.op('MULTIPLY', t.ramp(row, 0.9, 1.0), t.op('SUBTRACT', 1.0, cover)), col, srgb('#4a3c2c'))
    col = t.mix(t.op('MULTIPLY', tassel, 0.8), col, srgb('#b8a36a'))
    h = t.op('ADD', t.op('MULTIPLY', cover, 0.8), t.op('MULTIPLY', leaf, 0.2))
    return col, h


def soy(t, nr):
    row = t.rows(nr, 1.0)
    lf = t.cells(16.0, 'Distance', seed=2.0)                # (leaflets: round, a few cm)
    lf = t.op('SUBTRACT', 1.0, t.ramp(lf, 0.0, 0.55))
    clump = t.noise(5.0, 4, 0.6, 1.0, 0.6, 3.0)
    cover = t.op('SUBTRACT', t.op('ADD', t.op('MULTIPLY', clump, 0.6), 0.55), t.op('MULTIPLY', t.ramp(row, 0.55, 0.95), 1.2))
    cover = t.ramp(cover, 0.05, 0.35)
    soil = t.mix(t.noise(20.0, 4, 0.6, seed=9.0), srgb('#5a4836'), srgb('#7a654c'))
    leaf = t.mix(lf, srgb('#3f6a24'), srgb('#6f9c3a'))
    leaf = t.mix(t.op('MULTIPLY', t.noise(0.4, 3, 0.5, seed=1.5), 0.5), leaf, srgb('#58872f'))
    col = t.mix(cover, soil, leaf)
    col = t.mix(t.op('MULTIPLY', t.op('SUBTRACT', 1.0, cover), t.op('MULTIPLY', t.ramp(row, 0.4, 0.7), 0.5)), col, srgb('#2f3a1c'))
    h = t.op('ADD', t.op('MULTIPLY', cover, t.op('ADD', 0.5, t.op('MULTIPLY', lf, 0.5))), 0.0)
    return col, h


def wheat(t, nr):
    row = t.rows(nr, 1.2)
    heads = t.noise(55.0, 5, 0.7, 1.0, 0.18, 2.0)             # (fine streaks along the rows)
    heads2 = t.noise(90.0, 3, 0.6, 1.0, 0.25, 5.0)
    wind = t.noise(0.5, 3, 0.5, seed=8.0)                    # (the wind's patches: a lighter sheen)
    lodged = t.ramp(t.noise(0.9, 4, 0.6, seed=11.0), 0.7, 0.8)   # (a flattened patch or two)
    col = t.mix(t.ramp(heads, 0.35, 0.75), srgb('#8d7038'), srgb('#d6b66a'))
    col = t.mix(t.op('MULTIPLY', t.ramp(heads2, 0.6, 0.85), 0.5), col, srgb('#ecd592'))
    col = t.mix(t.op('MULTIPLY', t.ramp(row, 0.8, 1.0), 0.35), col, srgb('#6b5428'))
    col = t.mix(t.op('MULTIPLY', wind, 0.35), col, srgb('#e2c98a'))
    col = t.mix(t.op('MULTIPLY', lodged, 0.55), col, srgb('#b79a58'))
    h = t.op('SUBTRACT', t.op('ADD', t.op('MULTIPLY', heads, 0.7), 0.3), t.op('MULTIPLY', row, 0.25))
    return col, h


def plowed(t, nr):
    fur = t.rows(nr, 1.0)                                    # (1 in the furrows' bottoms)
    clod = t.cells(18.0, 'Distance', seed=3.0)
    clod = t.op('SUBTRACT', 1.0, t.ramp(clod, 0.0, 0.5))
    fine = t.noise(60.0, 6, 0.7, seed=6.0)
    damp = t.noise(0.5, 3, 0.5, seed=12.0)
    straw = t.op('GREATER_THAN', t.noise(28.0, 3, 0.6, 1.0, 0.12, 14.0), 0.72)
    col = t.mix(t.ramp(damp, 0.3, 0.7), srgb('#6e5842'), srgb('#4a3829'))
    col = t.mix(t.op('MULTIPLY', t.op('SUBTRACT', 1.0, fur), t.op('MULTIPLY', clod, 0.6)), col, srgb('#8a7158'))   # (the ridges dry)
    col = t.mix(t.op('MULTIPLY', fur, 0.6), col, srgb('#33261b'))
    col = t.mix(t.op('MULTIPLY', fine, 0.2), col, srgb('#957c62'))
    col = t.mix(t.op('MULTIPLY', straw, 0.8), col, srgb('#b4a07a'))
    h = t.op('ADD', t.op('MULTIPLY', t.op('SUBTRACT', 1.0, fur), 0.6), t.op('MULTIPLY', clod, 0.3))
    h = t.op('ADD', h, t.op('MULTIPLY', fine, 0.1))
    return col, h


def pasture(t, nr):
    b1 = t.noise(70.0, 6, 0.7, 1.0, 4.0, 1.0)
    b2 = t.noise(70.0, 6, 0.7, 4.0, 1.0, 7.0)
    blades = t.op('POWER', t.op('MULTIPLY', t.op('MAXIMUM', b1, b2), 1.12, clamp=True), 2.0)
    tus = t.cells(3.0, 'Distance', seed=4.0)                 # (tussocks)
    tus = t.op('SUBTRACT', 1.0, t.ramp(tus, 0.0, 0.6))
    clover = t.ramp(t.noise(2.0, 3, 0.5, seed=11.0), 0.6, 0.68)
    dry = t.op('MULTIPLY', t.ramp(t.noise(0.8, 3, 0.5, seed=5.5), 0.63, 0.8), 0.6)
    earth = t.ramp(t.noise(1.1, 4, 0.6, seed=8.1), 0.74, 0.84)
    base = t.mix(t.noise(1.5, 3, 0.5, seed=2.0), srgb('#3c5a22'), srgb('#5e7d30'))
    base = t.mix(t.op('MULTIPLY', tus, 0.6), base, srgb('#4a6a28'))
    base = t.mix(t.op('MULTIPLY', clover, 0.7), base, srgb('#4b7232'))
    col = t.mix(blades, srgb('#2b4119'), base)
    col = t.mix(t.op('MULTIPLY', blades, 0.35), col, srgb('#93a552'))
    col = t.mix(dry, col, srgb('#a09460'))
    col = t.mix(earth, col, srgb('#6a5842'))
    h = t.op('ADD', t.op('MULTIPLY', blades, 0.6), t.op('MULTIPLY', tus, 0.4))
    h = t.op('MULTIPLY', h, t.op('SUBTRACT', 1.0, t.op('MULTIPLY', earth, 0.8)))
    return col, h


def hay(t, nr):
    win = t.op('SUBTRACT', 1.0, t.rows(nr, 6.0))             # (the windrows: narrow, 1 on their crest)
    stub = t.noise(80.0, 5, 0.7, 1.0, 0.3, 2.0)
    cut = t.op('GREATER_THAN', t.op('SINE', t.op('MULTIPLY', t.u, 2 * math.pi * nr * 2)), 0.0)   # (the mower's passes)
    straw = t.noise(40.0, 5, 0.7, 0.3, 1.0, 9.0)
    col = t.mix(cut, srgb('#8f9a4f'), srgb('#a7a861'))
    col = t.mix(t.op('MULTIPLY', stub, 0.5), col, srgb('#c3bd7c'))
    col = t.mix(t.op('MULTIPLY', t.ramp(t.noise(0.6, 3, 0.5, seed=3.0), 0.5, 0.8), 0.4), col, srgb('#6f8a3c'))
    wcol = t.mix(t.ramp(straw, 0.3, 0.7), srgb('#7d8040'), srgb('#c2b56f'))
    col = t.mix(t.ramp(win, 0.25, 0.6), col, wcol)
    h = t.op('ADD', t.op('MULTIPLY', win, 0.8), t.op('MULTIPLY', stub, 0.2))
    return col, h


def gravel(t, nr):
    c1 = t.cells(14.0, 'Color', seed=1.0)
    st1 = t.ramp(t.cells(14.0, 'Distance', 'DISTANCE_TO_EDGE', seed=1.0), 0.03, 0.12)   # (stones: away from the cells' edges)
    st2 = t.ramp(t.cells(35.0, 'Distance', 'DISTANCE_TO_EDGE', seed=5.0), 0.03, 0.1)
    sep = t.node('ShaderNodeSeparateColor'); t.L.new(c1, sep.inputs[0])
    tone = sep.outputs[0]
    fines = t.mix(t.noise(4.0, 4, 0.6, seed=7.0), srgb('#8f8676'), srgb('#a79e8c'))
    stone = t.mix(tone, srgb('#9c9586'), srgb('#d3cdbf'))
    col = t.mix(t.op('MULTIPLY', st1, 0.85), fines, stone)
    col = t.mix(t.op('MULTIPLY', t.ramp(st2, 0.4, 0.7), 0.6), col, srgb('#c2baa9'))
    col = t.mix(t.op('MULTIPLY', t.ramp(t.noise(0.7, 3, 0.5, seed=2.0), 0.55, 0.8), 0.4), col, srgb('#7c7262'))
    h = t.op('ADD', t.op('MULTIPLY', st1, 0.7), t.op('MULTIPLY', st2, 0.3))
    return col, h


def dirt(t, nr):
    fine = t.noise(40.0, 6, 0.7, seed=1.0)
    lumps = t.noise(5.0, 4, 0.6, seed=4.0)
    pebble = t.op('SUBTRACT', 1.0, t.ramp(t.cells(25.0, 'Distance', seed=6.0), 0.0, 0.25))
    tyre = t.op('MULTIPLY', t.ramp(t.op('SINE', t.op('MULTIPLY', t.u, 2 * math.pi * 3)), 0.85, 1.0), t.noise(12.0, 3, 0.5, 0.2, 1.0, 3.0))
    weed = t.ramp(t.noise(1.2, 3, 0.5, seed=9.0), 0.66, 0.75)
    col = t.mix(lumps, srgb('#6b5844'), srgb('#8b765d'))
    col = t.mix(t.op('MULTIPLY', fine, 0.3), col, srgb('#a08b70'))
    col = t.mix(t.op('MULTIPLY', pebble, 0.6), col, srgb('#b3aa98'))
    col = t.mix(t.op('MULTIPLY', tyre, 0.35), col, srgb('#544434'))
    col = t.mix(t.op('MULTIPLY', weed, 0.8), col, srgb('#56702f'))
    h = t.op('ADD', t.op('MULTIPLY', lumps, 0.5), t.op('ADD', t.op('MULTIPLY', fine, 0.2), t.op('MULTIPLY', pebble, 0.3)))
    return col, h


FN = {'corn': corn, 'soy': soy, 'wheat': wheat, 'plowed': plowed, 'pasture': pasture, 'hay': hay, 'gravel': gravel, 'dirt': dirt}


def bake_tile(name, size, nr, height_pass, px):
    sc = bpy.context.scene
    m = bpy.data.materials.new(name); m.use_nodes = True
    t = NT(m, size)
    col, h = FN[name](t, nr)
    b = t.N['Principled BSDF']
    if height_pass:
        c = t.node('ShaderNodeCombineXYZ')
        for i in range(3):
            t.L.new(h, c.inputs[i])
        t.L.new(c.outputs[0], b.inputs['Base Color'])
    else:
        t.L.new(col, b.inputs['Base Color'])
    me = bpy.data.meshes.new('t'); me.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name='UVMap')
    for lp, (a, c) in zip(me.uv_layers[0].data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp.uv = (a, c)
    me.materials.append(m)
    ob = bpy.data.objects.new('t', me); sc.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    img = bpy.data.images.new(name, px, px, alpha=False, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color' if height_pass else 'Linear Rec.709'
    tn = t.node('ShaderNodeTexImage'); tn.image = img; t.N.active = tn
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, margin=0, use_clear=True)
    bpy.data.objects.remove(ob)
    a = np.array(img.pixels[:], dtype=np.float32).reshape(px, px, 4)[:, :, :3]
    return a


def to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def save(arr, path, linear):
    h, w, _ = arr.shape
    img = bpy.data.images.new(os.path.basename(path), w, h, alpha=False)
    img.colorspace_settings.name = 'Non-Color'
    px = arr if linear else to_srgb(arr)
    img.pixels[:] = np.concatenate([px, np.ones((h, w, 1), np.float32)], -1).ravel()
    img.filepath_raw = path; img.file_format = 'JPEG'
    bpy.context.scene.render.image_settings.quality = 90
    img.save()


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4 if QUICK else 16
C = T - 2 * G                       # (a tile's own pixels)
A = np.zeros((2 * T, 4 * T, 3), np.float32); NM = np.zeros_like(A)
info = {'cols': 4, 'rows': 2, 'tile': T, 'gutter': G, 'tiles': {}}
for k, (name, size, nr) in enumerate(TILES):
    col = bake_tile(name, size, nr, False, C)
    hgt = bake_tile(name, size, nr, True, C)[:, :, 0]
    s = 5.0 * C / 512.0 / (size / 5.0)                          # (the relief's strength: about the same in metres)
    dx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * s
    dy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * s
    n = np.stack([-dx, -dy, np.ones_like(hgt)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    i, j = k % 4, k // 4
    # (rows of the image from the bottom: Blender's pixels start at the bottom-left)
    y0 = (1 - j) * T
    A[y0:y0 + T, i * T:(i + 1) * T] = np.pad(col, ((G, G), (G, G), (0, 0)), mode='wrap')
    NM[y0:y0 + T, i * T:(i + 1) * T] = np.pad(n * 0.5 + 0.5, ((G, G), (G, G), (0, 0)), mode='wrap')
    info['tiles'][name] = {'i': i, 'j': j, 'size': size, 'rows': nr, 'mean': [round(float(v), 4) for v in to_srgb(col.mean((0, 1)))]}
    print('[fields]', name, 'mean', info['tiles'][name]['mean'], flush=True)
save(A, os.path.join(OUT, 'fields_albedo.jpg'), False)
save(NM, os.path.join(OUT, 'fields_normal.jpg'), True)
json.dump(info, open(os.path.join(OUT, 'fields.json'), 'w'), indent=1)
print('[fields] atlas', A.shape, flush=True)

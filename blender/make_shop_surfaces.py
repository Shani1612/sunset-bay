"""The shops' walls, floors and ceilings: procedural surfaces in Blender, baked to seamless square tiles.

    python make_shop_surfaces.py [--quick] [--only=name,name]        (Blender's bpy module)

Writes city/assets/tex/shop_<name>_a.jpg (the albedo, sRGB) and shop_<name>_n.jpg (the tangent-space normal's x and
y in red and green, the roughness in blue), 1024 px, and shop_surfaces.json (each surface's size, its tiles, its
grout and its measured mean albedo and roughness).

Each surface is a node graph of Blender's noise and Voronoi textures giving three things: the albedo, the height (in
metres) and the roughness. Each is baked by Cycles through an emission pass into a float image, and the normals are
worked out from the height by numpy (wrapping round the edges).

- Tiled surfaces (floors, wall tiles, ceiling tiles): the texture holds n x n tiles, with grout lines and bevelled
  edges at the tiles' borders. Each tile's pattern is offset by its own random vector, so no two tiles in a texture
  are alike, and the grout hides where the patterns meet.
- Continuous surfaces (paint, gypsum board): the noise runs on a torus (4D noise), so the left and right, and the
  top and bottom edges meet seamlessly.

The albedos are kept physical (white paint about 0.78, polished terrazzo about 0.5), and the game lights them.

The surfaces (as Tel Aviv shops have them):
  floor_terrazzo   30 x 30 cm terrazzo ("balatot"): a beige cement with chips of 1-4 mm, polished, worn grout
  floor_porcelain  60 x 60 cm polished porcelain: a light stone, its cloud and faint veins, narrow light grout
  floor_quarry     20 x 20 cm matte anti-slip ceramic (food places), gritty, wider darker grout
  wall_paint       matte emulsion on plaster: roller stipple, trowel unevenness, a few hairline cracks
  wall_ceramic     20 x 20 cm glossy white wall tiles with cushioned edges and grout (food shops)
  ceiling_tile     60 x 60 cm mineral-fibre ceiling tiles: fissures and pinholes (the grid is the game's geometry)
  ceiling_gypsum   painted gypsum board: smooth, with taped joints every 1.2 m
"""
import os
import sys
import json
import math
import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, '..', 'city', 'assets', 'tex')
QUICK = '--quick' in sys.argv
ONLY = None
for a in sys.argv:
    if a.startswith('--only='):
        ONLY = set(a[7:].split(','))
RES = 256 if QUICK else 1024
SAMPLES = 2 if QUICK else 12


def lin(h):
    """'#rrggbb' -> linear RGB."""
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


# ---------------------------------------------------------------- a node graph
class G:
    """A material being built: math on sockets and numbers, Blender's textures, the UV square's u and v."""
    def __init__(self, name):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        self.m, self.N, self.L = m, m.node_tree.nodes, m.node_tree.links
        tc = self.N.new('ShaderNodeTexCoord')
        sep = self.N.new('ShaderNodeSeparateXYZ')
        self.L.new(tc.outputs['UV'], sep.inputs[0])
        self.u, self.v = sep.outputs[0], sep.outputs[1]

    def put(self, x, inp):
        if isinstance(x, (int, float)):
            inp.default_value = x if not hasattr(inp.default_value, '__len__') else [x] * len(inp.default_value)
        elif isinstance(x, tuple):
            inp.default_value = x + (1.0,) if len(x) == 3 and len(inp.default_value) == 4 else x
        else:
            self.L.new(x, inp)

    def op(self, o, a, b=None, c=None):
        n = self.N.new('ShaderNodeMath')
        n.operation = o
        for i, x in enumerate((a, b, c)):
            if x is not None:
                self.put(x, n.inputs[i])
        return n.outputs[0]

    def add(self, *xs):
        s = xs[0]
        for x in xs[1:]:
            s = self.op('ADD', s, x)
        return s

    def mul(self, a, b):
        return self.op('MULTIPLY', a, b)

    def vec(self, x, y, z):
        n = self.N.new('ShaderNodeCombineXYZ')
        for i, c in enumerate((x, y, z)):
            self.put(c, n.inputs[i])
        return n.outputs[0]

    def vadd(self, a, b):
        n = self.N.new('ShaderNodeVectorMath')
        n.operation = 'ADD'
        self.put(a, n.inputs[0])
        self.put(b, n.inputs[1])
        return n.outputs[0]

    def noise(self, vec, scale, detail=3.0, rough=0.5, distortion=0.0, w=None, kind='FBM'):
        n = self.N.new('ShaderNodeTexNoise')
        n.noise_dimensions = '4D' if w is not None else '3D'
        n.noise_type = kind
        self.put(vec, n.inputs['Vector'])
        if w is not None:
            self.put(w, n.inputs['W'])
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = rough
        n.inputs['Distortion'].default_value = distortion
        return n.outputs['Fac']

    def voronoi(self, vec, scale, feature='F1', rand=1.0, w=None):
        n = self.N.new('ShaderNodeTexVoronoi')
        n.voronoi_dimensions = '4D' if w is not None else '3D'
        n.feature = feature
        self.put(vec, n.inputs['Vector'])
        if w is not None:
            self.put(w, n.inputs['W'])
        n.inputs['Scale'].default_value = scale
        n.inputs['Randomness'].default_value = rand
        return n.outputs['Distance'], (n.outputs['Color'] if feature != 'DISTANCE_TO_EDGE' else None)

    def white(self, vec):
        n = self.N.new('ShaderNodeTexWhiteNoise')
        n.noise_dimensions = '3D'
        self.put(vec, n.inputs['Vector'])
        return n.outputs['Value'], n.outputs['Color']

    def rgb(self, col):
        n = self.N.new('ShaderNodeSeparateColor')
        self.put(col, n.inputs[0])
        return n.outputs[0], n.outputs[1], n.outputs[2]

    def ramp(self, fac, stops, const=False):
        n = self.N.new('ShaderNodeValToRGB')
        cr = n.color_ramp
        if const:
            cr.interpolation = 'CONSTANT'
        while len(cr.elements) < len(stops):
            cr.elements.new(0.5)
        for e, (p, c) in zip(cr.elements, stops):
            e.position = p
            e.color = (*lin(c), 1.0)
        self.put(fac, n.inputs['Fac'])
        return n.outputs['Color']

    def mix(self, fac, a, b, blend='MIX'):
        n = self.N.new('ShaderNodeMix')
        n.data_type = 'RGBA'
        n.blend_type = blend
        n.clamp_result = True
        self.put(fac, n.inputs[0])
        self.put(a if not isinstance(a, str) else lin(a), n.inputs[6])
        self.put(b if not isinstance(b, str) else lin(b), n.inputs[7])
        return n.outputs[2]

    def mapr(self, x, a, b, c=0.0, d=1.0, smooth=True):
        n = self.N.new('ShaderNodeMapRange')
        n.interpolation_type = 'SMOOTHSTEP' if smooth else 'LINEAR'
        n.clamp = True
        self.put(x, n.inputs['Value'])
        for k, val in (('From Min', a), ('From Max', b), ('To Min', c), ('To Max', d)):
            self.put(val, n.inputs[k])
        return n.outputs['Result']


def tiles(g, T, n):
    """n x n tiles over a T metre square: the distance (m) from a point to its tile's nearest edge, its tile's random
    value and colour, and a pattern position (m) offset by its tile's own random vector."""
    s = T / n
    su, sv = g.mul(g.u, n), g.mul(g.v, n)
    iu, iv = g.op('FLOOR', su), g.op('FLOOR', sv)
    fu, fv = g.op('SUBTRACT', su, iu), g.op('SUBTRACT', sv, iv)
    du = g.mul(g.op('MINIMUM', fu, g.op('SUBTRACT', 1.0, fu)), s)
    dv = g.mul(g.op('MINIMUM', fv, g.op('SUBTRACT', 1.0, fv)), s)
    d = g.op('MINIMUM', du, dv)
    tr, tc = g.white(g.vec(g.op('ADD', iu, 0.37), g.op('ADD', iv, 0.71), 0.13))
    r, gg, b = g.rgb(tc)
    P = g.vec(g.add(g.mul(fu, s), g.mul(r, 37.0)), g.add(g.mul(fv, s), g.mul(gg, 37.0)), g.mul(b, 37.0))
    return d, tr, P


def torus(g, T):
    """The UV square on a torus, in metres round: a 3D vector and W for 4D noise (seamless both ways)."""
    r = T / (2 * math.pi)
    au, av = g.mul(g.u, 2 * math.pi), g.mul(g.v, 2 * math.pi)
    X = g.vec(g.mul(g.op('COSINE', au), r), g.mul(g.op('SINE', au), r), g.mul(g.op('COSINE', av), r))
    return X, g.mul(g.op('SINE', av), r)


def grout(g, d, width, bevel):
    """The grout (1 in the joint) and the tile's height across its bevelled edge (0 at the joint, 1 on the face)."""
    gm = g.mapr(d, width / 2 - 0.0002, width / 2 + 0.0002, 1.0, 0.0)
    hb = g.mapr(d, width / 2, width / 2 + bevel, 0.0, 1.0)
    return gm, hb


# ---------------------------------------------------------------- the surfaces: (albedo, height in m, roughness)
def floor_terrazzo(g, S):
    d, tr, P = tiles(g, S['T'], S['n'])
    gm, hb = grout(g, d, S['grout'], S['bevel'])
    # the cement: a warm beige, clouded, each tile a shade of its own
    cem = g.ramp(g.noise(P, 5.0, 4.0, 0.55), [(0.3, '#cdc4b2'), (0.75, '#c2b8a5')])
    cem = g.mix(g.mul(tr, 0.5), cem, '#b9ae9a')
    col = cem
    # the chips: three sizes; each a stone picked by its cell, its outline roughened
    pal = [(0.0, '#8a6c52'), (0.18, '#7b7873'), (0.34, '#3f3c39'), (0.5, '#e6e1d6'), (0.64, '#b4915f'),
           (0.78, '#97604d'), (0.9, '#d7ccb6')]
    rough_edge = g.mul(g.op('SUBTRACT', g.noise(P, 900.0, 2.0, 0.5), 0.5), 0.25)
    for scale, thr in ((260.0, 0.3), (150.0, 0.27), (80.0, 0.2)):
        vd, vc = g.voronoi(P, scale)
        cr, cg, cb = g.rgb(vc)
        m = g.mapr(g.add(vd, rough_edge), thr - 0.03, thr, 1.0, 0.0)
        m = g.mul(m, g.op('GREATER_THAN', cb, 0.25))                 # (not every cell holds a chip)
        stone = g.ramp(cr, pal, const=True)
        stone = g.mix(g.mul(cg, 0.25), stone, '#5a544c')
        col = g.mix(m, col, stone)
    # wear: the edges' bevel holds dirt; the grout, grey and dirty
    edge = g.mapr(d, S['grout'] / 2, S['grout'] / 2 + 0.005, 1.0, 0.0)
    col = g.mix(g.mul(edge, 0.25), col, '#6e665b', 'MULTIPLY')
    gcol = g.ramp(g.noise(P, 40.0, 3.0), [(0.3, '#837b70'), (0.7, '#968e82')])
    col = g.mix(gm, col, gcol)
    h = g.add(g.mul(hb, 0.0018), g.mul(g.noise(P, 300.0, 2.0), 0.00002))
    rough = g.mix(gm, g.add(0.3, g.mul(g.noise(P, 3.0, 3.0), 0.16)), 0.92)
    return col, h, rough


def floor_porcelain(g, S):
    d, tr, P = tiles(g, S['T'], S['n'])
    gm, hb = grout(g, d, S['grout'], S['bevel'])
    cloud = g.ramp(g.noise(P, 2.2, 7.0, 0.62, 0.6), [(0.2, '#cfcdc8'), (0.5, '#c3c0ba'), (0.8, '#b6b2ab')])
    vein = g.noise(P, 1.1, 8.0, 0.55, 2.2, kind='RIDGED_MULTIFRACTAL')
    vm = g.mapr(vein, 0.65, 1.1, 0.0, 0.7)
    col = g.mix(vm, cloud, '#a9a49c')
    speck = g.mapr(g.noise(P, 380.0, 2.0), 0.35, 0.65, -0.04, 0.04, smooth=False)
    col = g.mix(0.5, col, g.vec(g.add(0.5, speck), g.add(0.5, speck), g.add(0.5, speck)), 'LINEAR_LIGHT')
    col = g.mix(g.mul(tr, 0.35), col, '#b5b1aa')
    col = g.mix(gm, col, '#a39e95')
    h = g.add(g.mul(hb, 0.0012), g.mul(g.noise(P, 4.0, 2.0), 0.00002))
    rough = g.mix(gm, g.add(0.1, g.mul(g.noise(P, 2.5, 4.0), 0.14)), 0.85)
    return col, h, rough


def floor_quarry(g, S):
    d, tr, P = tiles(g, S['T'], S['n'])
    gm, hb = grout(g, d, S['grout'], S['bevel'])
    base = g.ramp(g.noise(P, 8.0, 4.0), [(0.3, '#bcb4a9'), (0.7, '#aea599')])
    base = g.mix(g.mul(tr, 0.6), base, '#a1978a')
    grit = g.noise(P, 1100.0, 2.0, 0.6)
    col = g.mix(g.mapr(grit, 0.55, 0.75, 0.0, 0.5), base, '#7a7268')
    col = g.mix(g.mapr(grit, 0.25, 0.4, 0.4, 0.0), col, '#d6d0c6')
    edge = g.mapr(d, S['grout'] / 2, S['grout'] / 2 + 0.003, 1.0, 0.0)
    col = g.mix(g.mul(edge, 0.12), col, '#5c554c', 'MULTIPLY')
    gcol = g.ramp(g.noise(P, 30.0, 3.0), [(0.3, '#6a635a'), (0.7, '#7d756b')])
    col = g.mix(gm, col, gcol)
    h = g.add(g.mul(hb, 0.0022), g.mul(grit, 0.00018))
    rough = g.mix(gm, g.add(0.72, g.mul(grit, 0.1)), 0.95)
    return col, h, rough


def wall_paint(g, S):
    X, W = torus(g, S['T'])
    stipple = g.noise(X, 240.0, 3.0, 0.6, w=W)
    uneven = g.noise(X, 1.6, 3.0, 0.5, w=W)
    cd, _ = g.voronoi(X, 2.4, 'DISTANCE_TO_EDGE', w=W)
    keep = g.mapr(g.noise(X, 0.9, 2.0, w=W), 0.6, 0.68, 0.0, 1.0)
    crack = g.mul(g.mapr(g.add(cd, g.mul(g.noise(X, 60.0, 2.0, w=W), 0.01)), 0.0, 0.004, 1.0, 0.0), keep)
    col = g.ramp(g.noise(X, 3.0, 3.0, w=W), [(0.3, '#ecebe6'), (0.7, '#e4e2dc')])
    col = g.mix(g.mul(crack, 0.35), col, '#8e8a82')
    h = g.add(g.mul(stipple, 0.00022), g.mul(uneven, 0.0012), g.mul(crack, -0.00025))
    rough = g.add(0.86, g.mul(stipple, 0.08))
    return col, h, rough


def wall_ceramic(g, S):
    d, tr, P = tiles(g, S['T'], S['n'])
    gm, hb = grout(g, d, S['grout'], S['bevel'])
    col = g.ramp(g.noise(P, 6.0, 3.0), [(0.3, '#efeee9'), (0.7, '#e8e7e1')])
    col = g.mix(g.mul(tr, 0.35), col, '#dfddd6')
    col = g.mix(gm, col, '#b9b4aa')
    glaze = g.noise(P, 7.0, 2.0)
    h = g.add(g.mul(hb, 0.0025), g.mul(glaze, 0.0003))
    rough = g.mix(gm, g.add(0.06, g.mul(g.noise(P, 3.0, 3.0), 0.06)), 0.85)
    return col, h, rough


def ceiling_tile(g, S):
    d, tr, P = tiles(g, S['T'], S['n'])
    f = g.noise(P, 28.0, 4.0, 0.5, 3.0)
    line = g.mapr(g.op('ABSOLUTE', g.op('SUBTRACT', f, 0.5)), 0.0, 0.018, 1.0, 0.0)
    line = g.mul(line, g.mapr(g.noise(P, 9.0, 2.0), 0.45, 0.6, 0.0, 1.0))
    pd, _ = g.voronoi(P, 170.0)
    pin = g.mapr(pd, 0.07, 0.13, 1.0, 0.0)
    speck = g.noise(P, 420.0, 2.0, 0.6)
    pit = g.op('MAXIMUM', line, pin)
    col = g.ramp(g.noise(P, 4.0, 3.0), [(0.3, '#e6e4de'), (0.7, '#dedbd4')])
    col = g.mix(g.mul(pit, 0.55), col, '#6f6b64')
    col = g.mix(g.mul(tr, 0.3), col, '#d6d2c9')
    h = g.add(g.mul(speck, 0.00025), g.mul(pit, -0.0012))
    rough = g.add(0.92, g.mul(speck, 0.06))
    return col, h, rough


def ceiling_gypsum(g, S):
    X, W = torus(g, S['T'])
    uneven = g.noise(X, 1.4, 3.0, w=W)
    fine = g.noise(X, 160.0, 2.0, w=W)
    fu = g.op('FRACT', g.u)
    du = g.mul(g.op('MINIMUM', fu, g.op('SUBTRACT', 1.0, fu)), S['T'])
    tape = g.mapr(du, 0.0, 0.035, 1.0, 0.0)
    col = g.ramp(g.noise(X, 2.5, 3.0, w=W), [(0.3, '#edece8'), (0.7, '#e7e5e0')])
    col = g.mix(g.mul(tape, 0.25), col, '#dcd9d2')
    h = g.add(g.mul(uneven, 0.0006), g.mul(fine, 0.00006), g.mul(tape, 0.0004))
    rough = g.add(0.88, g.mul(fine, 0.06))
    return col, h, rough


# name: (the graph, texture size T (m), tiles across n, grout (m), bevel (m), bump scale for the normals)
SURF = {
    'floor_terrazzo': (floor_terrazzo, dict(T=0.6, n=2, grout=0.002, bevel=0.0025, k=1.0)),
    'floor_porcelain': (floor_porcelain, dict(T=1.2, n=2, grout=0.002, bevel=0.0009, k=1.0)),
    'floor_quarry': (floor_quarry, dict(T=0.8, n=4, grout=0.004, bevel=0.002, k=1.0)),
    'wall_paint': (wall_paint, dict(T=1.0, n=0, grout=0, bevel=0, k=1.6)),
    'wall_ceramic': (wall_ceramic, dict(T=0.6, n=3, grout=0.002, bevel=0.003, k=1.0)),
    'ceiling_tile': (ceiling_tile, dict(T=1.2, n=2, grout=0, bevel=0, k=1.2)),
    'ceiling_gypsum': (ceiling_gypsum, dict(T=1.2, n=0, grout=0, bevel=0, k=1.6)),
}


# ---------------------------------------------------------------- baking
def plane(T):
    me = bpy.data.meshes.new('Tile')
    me.from_pydata([(0, 0, 0), (T, 0, 0), (T, T, 0), (0, T, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='UVMap')
    for loop, (a, b) in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop.uv = (a, b)
    ob = bpy.data.objects.new('Tile', me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def bake_channel(g, ob, sock, name):
    """One channel through an emission into a float image: RES x RES x (r, g, b) as numpy (rows from v = 0)."""
    N, L = g.N, g.L
    em = N.new('ShaderNodeEmission')
    out = N.get('Material Output')
    for l in list(out.inputs['Surface'].links):
        L.remove(l)
    g.put(sock, em.inputs['Color'])
    em.inputs['Strength'].default_value = 1.0
    L.new(em.outputs[0], out.inputs['Surface'])
    img = bpy.data.images.new(name, RES, RES, alpha=False, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    tn = N.new('ShaderNodeTexImage')
    tn.image = img
    for n in N:
        n.select = False
    tn.select = True
    N.active = tn
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.bake(type='EMIT', margin=0, use_clear=True)
    a = np.empty(RES * RES * 4, np.float32)
    img.pixels.foreach_get(a)
    N.remove(tn)
    N.remove(em)
    return a.reshape(RES, RES, 4)[:, :, :3]


def save(arr, path, srgb):
    """An RES x RES x 3 array (0..1; linear when srgb) as a JPEG."""
    a = np.clip(arr, 0, 1)
    if srgb:
        a = np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - 0.055)
    img = bpy.data.images.new(os.path.basename(path), RES, RES, alpha=False)
    if not srgb:
        img.colorspace_settings.name = 'Non-Color'
    px = np.ones((RES, RES, 4), np.float32)
    px[:, :, :3] = a
    img.pixels.foreach_set(px.ravel())
    sc = bpy.context.scene
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 92
    img.filepath_raw = path
    img.file_format = 'JPEG'
    img.save()


def main():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES
    sc.render.bake.margin = 0
    report = {}
    for name, (fn, S) in SURF.items():
        if ONLY and name not in ONLY:
            continue
        g = G('Surf_' + name)
        col, h, rough = fn(g, S)
        ob = plane(S['T'])
        ob.data.materials.append(g.m)
        A = bake_channel(g, ob, col, name + '_A')
        H = bake_channel(g, ob, g.add(h, 0.01), name + '_H')[:, :, 0] - 0.01
        Rg = bake_channel(g, ob, rough, name + '_R')[:, :, 0]
        # the normals from the height (metres): wrapping round, one pixel = T / RES metres
        p = S['T'] / RES
        dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * p) * S['k']
        dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / (2 * p) * S['k']
        n = np.stack([-dx, -dy, np.ones_like(H)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        NR = np.stack([0.5 + 0.5 * n[:, :, 0], 0.5 + 0.5 * n[:, :, 1], np.clip(Rg, 0, 1)], -1)
        save(A, os.path.join(TEX, 'shop_%s_a.jpg' % name), True)
        save(NR, os.path.join(TEX, 'shop_%s_n.jpg' % name), False)
        lum = 0.2126 * A[:, :, 0] + 0.7152 * A[:, :, 1] + 0.0722 * A[:, :, 2]
        report[name] = dict(T=S['T'], n=S['n'], grout=S['grout'], albedo=round(float(lum.mean()), 3),
                            albedo_p5=round(float(np.percentile(lum, 5)), 3), albedo_p95=round(float(np.percentile(lum, 95)), 3),
                            rough=round(float(Rg.mean()), 3), slope_p95=round(float(np.percentile(np.hypot(dx, dy), 95)), 3))
        print('[surf] %-16s T %.2f m  albedo %.3f (5%% %.3f, 95%% %.3f)  rough %.2f  slope95 %.2f' % (
            name, S['T'], report[name]['albedo'], report[name]['albedo_p5'], report[name]['albedo_p95'], report[name]['rough'],
            report[name]['slope_p95']), flush=True)
        bpy.data.objects.remove(ob)
    if not ONLY:
        json.dump(report, open(os.path.join(TEX, 'shop_surfaces.json'), 'w'), indent=1)


main()

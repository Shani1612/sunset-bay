"""A mown city lawn, baked in Cycles as a seamless 4 x 4 m tile for the game's park.

    python blender/make_grass.py [--quick]          (Blender's bpy module)

Writes city/assets/tex/grass_albedo.jpg and grass_normal.jpg. The lawn: fine blades (stretched noise at a few
centimetres, in two directions as the mower leaves them), clumps of darker and lighter grass, clover patches, dry
yellowed spots and a little bare earth; the normal map from the blades' height. All noise runs on a torus (4D),
so the tile's edges meet.
"""
import bpy, os, sys, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'city', 'assets', 'tex')
QUICK = '--quick' in sys.argv
TILE = 4.0


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def build(height_pass):
    m = bpy.data.materials.new('Grass'); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']

    def node(t, **kw):
        n = N.new(t)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def math_(op, a, bb=None, clamp=False):
        n = node('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, x in enumerate((a, bb)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                L.new(x, n.inputs[i])
        return n.outputs[0]

    uv = node('ShaderNodeTexCoord').outputs['UV']
    sep = node('ShaderNodeSeparateXYZ'); L.new(uv, sep.inputs[0])
    u, v = sep.outputs[0], sep.outputs[1]
    R = TILE / (2 * math.pi)
    au, av = math_('MULTIPLY', u, 2 * math.pi), math_('MULTIPLY', v, 2 * math.pi)
    cu, su, cv, sv = math_('COSINE', au), math_('SINE', au), math_('COSINE', av), math_('SINE', av)

    def torus(sx=1.0, sy=1.0):
        # (a torus in 4D: x, y, z from u's circle and v's circle; w from v's other half; stretched by sx, sy)
        c = node('ShaderNodeCombineXYZ')
        L.new(math_('MULTIPLY', cu, R * sx), c.inputs[0]); L.new(math_('MULTIPLY', su, R * sx), c.inputs[1])
        L.new(math_('MULTIPLY', cv, R * sy), c.inputs[2])
        return c.outputs[0], math_('MULTIPLY', sv, R * sy)

    def noise(scale, detail, rough, sx=1.0, sy=1.0, seed=0.0):
        vec, w = torus(sx, sy)
        n = node('ShaderNodeTexNoise', noise_dimensions='4D')
        n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = rough
        L.new(vec, n.inputs['Vector']); L.new(math_('ADD', w, seed), n.inputs['W'])
        return n.outputs['Fac']

    def mix(fac, a, c):
        n = node('ShaderNodeMix', data_type='RGBA'); L.new(fac, n.inputs[0])
        for i, x in ((6, a), (7, c)):
            if isinstance(x, tuple):
                n.inputs[i].default_value = x + (1,)
            else:
                L.new(x, n.inputs[i])
        return n.outputs[2]

    # blades: fine noise stretched along one way, and the mower's stripes (alternate 1 m bands lie the other way)
    band = math_('GREATER_THAN', math_('SINE', math_('MULTIPLY', u, 2 * math.pi * 2)), 0.0)
    b1 = noise(60.0, 6, 0.7, 1.0, 6.0, 1.0)
    b2 = noise(60.0, 6, 0.7, 6.0, 1.0, 7.0)
    blades = math_('ADD', math_('MULTIPLY', b1, band), math_('MULTIPLY', b2, math_('SUBTRACT', 1.0, band)))
    blades = math_('POWER', math_('MULTIPLY', blades, 1.15, clamp=True), 2.2)
    clump = noise(3.0, 4, 0.55, seed=3.3)
    clover = math_('GREATER_THAN', noise(1.6, 3, 0.5, seed=11.0), 0.62)
    dry = math_('MULTIPLY', math_('SUBTRACT', noise(0.9, 3, 0.5, seed=5.5), 0.55), 4.0, clamp=True)
    earth = math_('MULTIPLY', math_('SUBTRACT', noise(1.3, 4, 0.6, seed=8.1), 0.66), 6.0, clamp=True)
    if height_pass:
        h = math_('ADD', math_('MULTIPLY', blades, 0.8), math_('MULTIPLY', clump, 0.2))
        h = math_('MULTIPLY', h, math_('SUBTRACT', 1.0, math_('MULTIPLY', earth, 0.8)))
        col = node('ShaderNodeCombineXYZ'); L.new(h, col.inputs[0]); L.new(h, col.inputs[1]); L.new(h, col.inputs[2])
        L.new(col.outputs[0], b.inputs['Base Color'])
        return m
    base = mix(clump, srgb('#3e5a22'), srgb('#5b7a2e'))
    base = mix(math_('MULTIPLY', clover, 0.7), base, srgb('#4c6e2c'))
    tips = mix(blades, srgb('#2c4318'), base)
    tips = mix(math_('MULTIPLY', blades, 0.35), tips, srgb('#8fa04a'))       # sunlit blade tips
    tips = mix(dry, tips, srgb('#9a8f55'))
    tips = mix(earth, tips, srgb('#6b5a43'))
    L.new(tips, b.inputs['Base Color'])
    return m


def bake(height_pass, w, h):
    sc = bpy.context.scene
    mat = build(height_pass)
    me = bpy.data.meshes.new('t'); me.from_pydata([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name='UVMap')
    for lp, (a, c) in zip(me.uv_layers[0].data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp.uv = (a, c)
    me.materials.append(mat)
    ob = bpy.data.objects.new('t', me); sc.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    img = bpy.data.images.new('grass', w, h, alpha=False, float_buffer=height_pass)
    if height_pass:
        img.colorspace_settings.name = 'Non-Color'
    tn = mat.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = img
    mat.node_tree.nodes.active = tn
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, margin=0, use_clear=True)
    bpy.data.objects.remove(ob)
    return img


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4 if QUICK else 16
S = 512 if QUICK else 1024
alb = bake(False, S, S)
alb.filepath_raw = os.path.join(OUT, 'grass_albedo.jpg'); alb.file_format = 'JPEG'; sc.render.image_settings.quality = 90
alb.save()
hi = bake(True, S, S)
H = np.array(hi.pixels[:], dtype=np.float32).reshape(S, S, 4)[:, :, 0]
k = 6.0                                                    # (the relief's strength)
dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * k
dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * k
n = np.stack([-dx, -dy, np.ones_like(H)], -1)
n /= np.linalg.norm(n, axis=-1, keepdims=True)
px = np.concatenate([n * 0.5 + 0.5, np.ones((S, S, 1), np.float32)], -1)
nimg = bpy.data.images.new('grass_n', S, S, alpha=False)
nimg.colorspace_settings.name = 'Non-Color'
nimg.pixels[:] = px.ravel()
nimg.filepath_raw = os.path.join(OUT, 'grass_normal.jpg'); nimg.file_format = 'JPEG'
nimg.save()
print('[grass] baked', S, flush=True)

"""Painted curbs, as Israeli streets mark them: red and white (no stopping), blue and white (paid parking), baked in
Cycles over the curb's concrete.

    python blender/make_curb_paint.py [--quick]          (Blender's bpy module)

Writes city/assets/tex/curb_red_albedo.jpg and curb_blue_albedo.jpg: a tile 2 m along the curb (u: one 1 m stripe of
colour, one of white) by the curb's section across (v: 0..0.62 the top, 25 cm, rounded into 0.62..1 the face, 15 cm).
The paint is brushed on by hand: its stripes' ends ragged, a little thinner where the brush ran out, chipped where
tyres and shoes rub (most on the top's road-side edge and the face), dirty along the gutter, faded by the sun; the
concrete shows through. The tile repeats seamlessly along u (the noise is drawn on a circle).
"""
import bpy, os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'city', 'assets', 'tex')
QUICK = '--quick' in sys.argv
COLS = {'red': (0.62, 0.035, 0.03), 'blue': (0.025, 0.12, 0.42)}     # linear: Israeli curb red, curb blue
WHITE = (0.80, 0.80, 0.76)


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def build(name, col):
    m = bpy.data.materials.new('Curb_' + name); m.use_nodes = True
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
    # (u on a circle, so every noise repeats along the curb; v straight across)
    ang = math_('MULTIPLY', u, 2 * math.pi)
    cx, sy = math_('COSINE', ang), math_('SINE', ang)

    def noise(scale, detail, rough, seed, vscale=1.0):
        R = 2.0 / (2 * math.pi)                                   # (the circle's radius: 2 m of curb round it)
        comb = node('ShaderNodeCombineXYZ')
        L.new(math_('MULTIPLY', cx, R), comb.inputs[0]); L.new(math_('MULTIPLY', sy, R), comb.inputs[1])
        L.new(math_('MULTIPLY', v, 0.4 * vscale), comb.inputs[2])
        n = node('ShaderNodeTexNoise', noise_dimensions='4D')
        n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = rough; n.inputs['W'].default_value = seed
        L.new(comb.outputs[0], n.inputs['Vector'])
        return n.outputs['Fac']

    # the concrete under the paint
    cn = noise(9.0, 8, 0.6, 1.3)
    conc = node('ShaderNodeMix', data_type='RGBA'); L.new(cn, conc.inputs[0])
    conc.inputs[6].default_value = srgb('#8e8a83') + (1,); conc.inputs[7].default_value = srgb('#b3aea5') + (1,)
    # the stripes: colour for x in [0,1) m, white for [1,2); the boundaries ragged (brush strokes)
    x = math_('ADD', math_('MULTIPLY', u, 2.0), math_('MULTIPLY', math_('SUBTRACT', noise(30.0, 4, 0.5, 7.1), 0.5), 0.05))
    is_col = math_('LESS_THAN', math_('MODULO', math_('ADD', x, 2.0), 2.0), 1.0)
    paint = node('ShaderNodeMix', data_type='RGBA'); L.new(is_col, paint.inputs[0])
    paint.inputs[6].default_value = WHITE + (1,); paint.inputs[7].default_value = col + (1,)
    # (the paint's own variation: brush thickness, sun fading)
    pv = noise(4.0, 3, 0.5, 2.2)
    fade = node('ShaderNodeMix', data_type='RGBA'); L.new(math_("MULTIPLY", pv, 0.2), fade.inputs[0])
    L.new(paint.outputs[2], fade.inputs[6]); fade.inputs[7].default_value = (0.75, 0.74, 0.72, 1)
    # where the paint is worn through: chips, more of them at the top's road edge (v ~ 0.62) and low on the face
    edge = math_('SUBTRACT', 1.0, math_('MINIMUM', math_('ABSOLUTE', math_('SUBTRACT', v, 0.62)), 0.25), )
    edge = math_('POWER', math_('DIVIDE', math_('SUBTRACT', edge, 0.75), 0.25), 3.0)              # 1 at the edge
    chips = noise(22.0, 10, 0.7, 4.4)
    wear = math_("ADD", math_("MULTIPLY", edge, 0.12), math_('MULTIPLY', math_('SUBTRACT', 1.0, pv), 0.12))
    keep = math_('GREATER_THAN', chips, math_('ADD', 0.30, wear))          # 1 where the paint is still there
    keep = math_('MULTIPLY', keep, math_('GREATER_THAN', noise(3.0, 2, 0.5, 9.9), 0.18))     # (a few bare patches)
    mixp = node('ShaderNodeMix', data_type='RGBA'); L.new(keep, mixp.inputs[0])
    L.new(conc.outputs[2], mixp.inputs[6]); L.new(fade.outputs[2], mixp.inputs[7])
    # dirt: the gutter's grime low on the face (v -> 1), and a general film
    low = math_('POWER', math_('MAXIMUM', math_('DIVIDE', math_('SUBTRACT', v, 0.75), 0.25), 0.0), 2.0)
    dirt = math_('ADD', math_('MULTIPLY', low, 0.55), math_('MULTIPLY', noise(6.0, 6, 0.6, 5.5), 0.18), clamp=True)
    out = node('ShaderNodeMix', data_type='RGBA'); L.new(dirt, out.inputs[0])
    L.new(mixp.outputs[2], out.inputs[6]); out.inputs[7].default_value = (0.09, 0.08, 0.07, 1)
    L.new(out.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.7
    return m


def bake(name, col):
    sc = bpy.context.scene
    mat = build(name, col)
    me = bpy.data.meshes.new('t'); me.from_pydata([(0, 0, 0), (2, 0, 0), (2, 1, 0), (0, 1, 0)], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name='UVMap')
    for lp, (a, c) in zip(me.uv_layers[0].data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        lp.uv = (a, c)
    me.materials.append(mat)
    ob = bpy.data.objects.new('t', me); sc.collection.objects.link(ob)
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    w, h = (512, 256) if QUICK else (1024, 512)
    img = bpy.data.images.new('curb_' + name, w, h, alpha=False)
    tn = mat.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = img
    mat.node_tree.nodes.active = tn
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, margin=0, use_clear=True)
    img.filepath_raw = os.path.join(OUT, 'curb_%s_albedo.jpg' % name); img.file_format = 'JPEG'
    sc.render.image_settings.quality = 88
    img.save()
    bpy.data.objects.remove(ob)
    print('[curb] baked', name, img.filepath_raw, flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 4 if QUICK else 16
for k, c in COLS.items():
    bake(k, c)

"""The airport's wall and roof pictures, baked in Blender from modelled pieces: each a tile of so many metres, in colour, normal and (occlusion, roughness).
tiles(S, samples) -> {name: (metres u, metres v, colour, normal, orm)}; arrays S x S x 3, top row first."""
import bpy, math, os, random, tempfile, numpy as np
from mb import MB, hexc
DEF = {}
def d(n, u, v): return lambda f: DEF.__setitem__(n, (u, v, f))
# in the tile's own plane: x right, y up, z out toward the eye (MB's axes), one tile from 0,0 to u,v; each part has a roughness
def bx(b, x0, y0, x1, y1, z0, z1, c, r): b.box((x0, y0, z0), (x1, y1, z1), c, 'r%02d' % int(r * 100))
@d('cw', 6, 4.2)                                                              # a curtain wall: glass in steel, 1.5 m bays, the floor's band
def _(b, rg):
    bx(b, 0, 0, 6, 4.2, -.3, -.2, '#0e1418', .9)
    for i in range(4): g = rg.uniform(.85, 1.1); bx(b, i * 1.5 + .04, .95, i * 1.5 + 1.46, 3.05, -.13, -.1, [tuple, '#1f3440', '#223a46', '#1b2f3a'][rg.randint(1, 3)], .06); bx(b, i * 1.5 + .04, 3.11, i * 1.5 + 1.46, 4.14, -.13, -.1, '#22363f', .06); bx(b, i * 1.5 + .04, .06, i * 1.5 + 1.46, .9, -.13, -.085, '#8d989d', .42)
    for i in range(5): bx(b, i * 1.5 - .035, 0, i * 1.5 + .035, 4.2, -.15, .05, '#c3c9cb', .4)
    for y in (0, .92, 3.08, 4.2): bx(b, 0, y - .035, 6, y + .035, -.15, .03, '#c3c9cb', .4)
@d('stone', 3, 3)                                                             # Jerusalem stone, sawn slabs 1 x 0.5
def _(b, rg):
    bx(b, 0, 0, 3, 3, -.1, -.03, '#8b8069', .95)
    for j in range(6):
        for i in range(-1, 4): x = i + (.5 if j % 2 else 0); c = np.array(hexc(['#d8c6a2', '#cfbb95', '#dccbab', '#c9b48c'][((i % 3) * 7 + j * 5) % 4])); s = '#%02x%02x%02x' % tuple(int(round(255 * (1.055 * v ** (1 / 2.4) - .055))) for v in c); bx(b, max(0, x + .006), j * .5 + .006, min(3, x + .994), j * .5 + .494, -.05, .004 * ((i % 3 + j * 2) % 3), s, .82)
@d('panel', 6, 3)                                                             # silver panels 1.5 x 0.75, deep joints
def _(b, rg):
    bx(b, 0, 0, 6, 3, -.1, -.04, '#5f666a', .8)
    for j in range(4):
        for i in range(4): bx(b, i * 1.5 + .012, j * .75 + .012, i * 1.5 + 1.488, j * .75 + .738, -.06, .002, ['#bfc4c6', '#babfc2', '#c4c8ca'][(i * 2 + j) % 3], .38)
@d('corr', 3, 3)                                                              # ribbed sheet, as the cargo halls'
def _(b, rg):
    for i in range(12): x = i * .25; b.prism([(x, 0), (x + .07, .035), (x + .16, .035), (x + .23, 0), (x + .25, 0), (x + .25, -.05), (x, -.05)], 0, 3, '#dcd9cf', 'r55')
    b.P = {m: [[(p[0], 3 - p[2] if False else p[2], p[1]) for p in q[0]], [f[::-1] for f in q[1]], q[2], q[3]] for m, q in b.P.items()}
@d('ribbon', 6, 3.6)                                                          # an office floor: plaster, a window band, sills
def _(b, rg):
    bx(b, 0, 0, 6, 1.0, -.3, 0, '#d9d2c2', .85); bx(b, 0, 2.55, 6, 3.6, -.3, 0, '#d9d2c2', .85); bx(b, 0, 1, 6, 2.55, -.35, -.22, '#1f2e36', .07); bx(b, 0, .95, 6, 1.03, -.3, .05, '#b9b2a3', .8)
    for i in range(5): bx(b, i * 1.5 - .05, 1, i * 1.5 + .05, 2.55, -.24, -.1, '#9aa0a2', .45)
    bx(b, 0, 2.48, 6, 2.55, -.24, -.1, '#9aa0a2', .45); bx(b, 0, 1.03, 6, 1.09, -.24, -.1, '#9aa0a2', .45)
@d('conc', 4, 4)                                                              # cast concrete: panels, tie holes
def _(b, rg):
    bx(b, 0, 0, 4, 4, -.1, -.02, '#7f7b73', .95)
    for j in range(2):
        for i in range(2): bx(b, i * 2 + .008, j * 2 + .008, i * 2 + 1.992, j * 2 + 1.992, -.06, .0, ['#b3aea4', '#aca79d'][(i + j) % 2], .88); [b.lathe([(.03, .002), (.0, .003)], '#6f6b64', 10, 'r95', at=(0, 0, 0)) for _ in ()]
    for x in (.5, 1.5, 2.5, 3.5):
        for y in (.5, 1.5, 2.5, 3.5): bx(b, x - .025, y - .025, x + .025, y + .025, -.01, .003, '#77736b', .95)
@d('roof', 6, 6)                                                              # a flat roof's light membrane in strips
def _(b, rg):
    for i in range(6): bx(b, i, 0, i + 1, 6, -.1, 0, ['#c9c7c0', '#c3c1ba', '#cdcbc4'][i * 5 % 3], .9); bx(b, i + .94, 0, i + 1, 6, 0, .012, '#b5b3ab', .9)
@d('seam', 4, 4)                                                              # a standing seam roof (the piers', the halls')
def _(b, rg):
    for i in range(8): bx(b, i * .5, 0, i * .5 + .5, 4, -.1, 0, ['#cbc7ba', '#c6c2b5'][i % 2], .42); bx(b, i * .5 + .48, 0, i * .5 + .5, 4, 0, .05, '#bdb9ac', .42)
@d('door', 5, 5)                                                              # a cargo door: a roller shutter in its frame
def _(b, rg):
    bx(b, 0, 0, 5, 5, -.2, 0, '#c9c6bb', .6); bx(b, .5, 0, 4.5, 4.4, -.1, .02, '#4d555a', .5)
    for j in range(22): bx(b, .6, j * .195 + .01, 4.4, j * .195 + .185, 0, .045, '#8f9aa0' if j % 11 else '#77828a', .5)
    bx(b, .1, 0, .4, 1.1, 0, .16, '#d9b122', .6); bx(b, 4.6, 0, 4.9, 1.1, 0, .16, '#d9b122', .6)
def tiles(S=512, samples=24):
    out = {}; sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.render.resolution_x = sc.render.resolution_y = S; sc.view_settings.view_transform = 'Raw'; sc.render.film_transparent = False; tmp = tempfile.mkdtemp(); sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; w = bpy.data.worlds.new('TW'); old = sc.world; sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0
    cam = bpy.data.objects.new('TC', bpy.data.cameras.new('TC')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam; sc.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'
    def em(kind, r):
        m = bpy.data.materials.new('e'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(e.outputs[0], o.inputs[0]); L = nt.links
        if kind == 'col': v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Col'; g = nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = 1 / 2.2; L.new(v.outputs[0], g.inputs[0]); L.new(g.outputs[0], e.inputs[0])
        elif kind == 'nor': g = nt.nodes.new('ShaderNodeNewGeometry'); a = nt.nodes.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = (.5, .5, .5); a.inputs[2].default_value = (.5, .5, .5); bv = nt.nodes.new('ShaderNodeBevel'); bv.inputs[0].default_value = .02; L.new(bv.outputs[0], a.inputs[0]); L.new(a.outputs[0], e.inputs[0])
        else: a = nt.nodes.new('ShaderNodeAmbientOcclusion'); a.inputs['Distance'].default_value = .5; a.samples = 8; c = nt.nodes.new('ShaderNodeCombineColor'); L.new(a.outputs['AO'], c.inputs[0]); c.inputs[1].default_value = r; c.inputs[2].default_value = 0; L.new(c.outputs[0], e.inputs[0])
        return m
    for n, (u, v, f) in DEF.items():
        b = MB(); f(b, random.Random(3)); ms = {m: em('col', 0) for m in b.P}; o = b.ob('tile', ms, None); R = [float(m.name.split('_')[0]) if 0 else 0 for m in o.data.materials]; names = [m for m in b.P if b.P[m][1]]
        reps = [o]                                                          # (its neighbours all round, so that shade and joints run on)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if i or j: q = bpy.data.objects.new('t', o.data); q.location = (i * u, 0, j * v); sc.collection.objects.link(q); reps.append(q)
        cam.location = (u / 2, -20, v / 2); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.ortho_scale = max(u, v); sc.render.pixel_aspect_x = u / v if u < v else 1; sc.render.pixel_aspect_y = 1; res = []
        sc.render.resolution_x = S; sc.render.resolution_y = max(8, round(S * v / u)) if v <= u else S
        for kind in ('col', 'nor', 'orm'):
            for i, m in enumerate(names): o.data.materials[i] = em(kind, int(m[1:]) / 100)
            p = tmp + '/' + n + kind + '.png'; sc.render.filepath = p; bpy.ops.render.render(write_still=True); from PIL import Image; res.append(np.asarray(Image.open(p).convert('RGB').resize((S, S), 1)).copy())
        N = res[1].astype(float) / 255 * 2 - 1; N = np.dstack([N[..., 0], N[..., 2], -N[..., 1]]); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; res[1] = ((N * .5 + .5) * 255).round().astype(np.uint8); out[n] = (u, v, *res)
        for q in reps: bpy.data.objects.remove(q)
    sc.world = old; bpy.data.objects.remove(cam); return out

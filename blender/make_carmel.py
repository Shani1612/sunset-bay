#!/usr/bin/env python3
"""The Carmel Market -> city/assets/carmel.glb and city/assets/carmel/goods_{d,n}.jpg: tools/test/bvenv/bin/python -B blender/make_carmel.py [--only a,b] [--renders DIR] [--heaps [names]] [--noglb]
The stalls (blender/carmel/stalls.py): an object by its name, `nameL` far away, `name_g` what glows. The goods (blender/carmel/goods.py): `g_name`, one piece.
The heaps: each good, thrown in a pile of its own finer pieces, seen from above and baked (its colour with the hollows' shade; its normal and height), a square that
repeats: the game lays it on what is too far to be seen as pieces, and between the pieces."""
import bpy, math, os, random, sys, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from seafront import kit
from carmel import goods, stalls
OUT = HERE + '/../city/assets/carmel.glb'; TEX = HERE + '/../city/assets/carmel'
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv and len(sys.argv) > sys.argv.index(k) + 1 and not sys.argv[sys.argv.index(k) + 1].startswith('--') else None
bpy.ops.wm.read_factory_settings(use_empty=True); g_ = lambda P: np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
g5 = [(math.sqrt(1 - ((i + .5) / 24)), (i + .5) / 24, i * 2.39996) for i in range(24)]
def shade(P, N, F, far, ground):
    T = BVHTree.FromPolygons([Vector(p) for p in P], F); o = np.ones(len(P)); seen = {}
    for i, (p, n) in enumerate(zip(P, N)):
        key = (*np.round(p, 3), *np.round(n, 1))
        if key in seen: o[i] = seen[key]; continue
        n = Vector(n); a = n.orthogonal().normalized(); b = n.cross(a); s = Vector(p) + n * far * .006; hit = 0
        for r, z, t in g5:
            d = a * (r * math.cos(t)) + b * (r * math.sin(t)) + n * z; q = T.ray_cast(s, d, far)[3]
            if q is not None: hit += 1 - .55 * q / far
            elif ground and d.y < -.05 and s.y < 1.2 and -s.y / d.y < far: hit += .30
        o[i] = seen[key] = 1 - .72 * hit / len(g5)
    return o
def make(name, K, ao=0, ground=True):
    P, N, Cc, M = (np.concatenate(x) for x in (K.P, K.N, K.C, K.M))
    if ao: Cc = Cc * shade(P, N, K.F, ao, ground)[:, None]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in g_(P)], [], K.F, shade_flat=False); me.update(); me.normals_split_custom_set_from_vertices([tuple(n) for n in g_(N)])
    a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([np.clip(Cc, 0, 1), np.ones((len(Cc), 1))], 1).ravel().astype('f')); m = me.attributes.new('_MT', 'FLOAT', 'POINT'); m.data.foreach_set('value', M.astype('f'))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); t0 = time.time()
def mat():
    m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; t.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .5; return m
# ---- the heaps' pictures: 256 a square; the square is SZ metres, thrown round its edges so that it repeats
SZ = .62; NPX = 256
def heap_names(): return [n for n, d in goods.G.items() if d['lay'] in ('any', 'x', 'z') and n not in ('melonW', 'pineap', 'banana', 'cabbage', 'cabbR', 'caulif', 'melon')] + list(goods.GR)
def grain_mesh(name):
    sh, cols, s, m = goods.GR[name]; K = kit.Kit(); k = (cols[0], m); r = goods.rev; B = goods.ball
    if sh == 'pow': return None, cols, s
    if sh in ('grn', 'rnd'): r(K, B(s, None, 5), k, 5)
    elif sh == 'egg': r(K, B(s * .5, s * .75, 6), k, 6)
    elif sh == 'nut': r(K, [(s * .05, 0), (s * .32, s * .15), (s * .36, s * .45), (s * .22, s * .85), (s * .02, s)], k, 6, sy=.7)
    elif sh == 'sed': r(K, [(s * .05, 0), (s * .25, s * .2), (s * .28, s * .45), (s * .05, s)], k, 5, sy=.4)
    elif sh == 'lmp': r(K, B(s * .5, None, 6), k, 7, wob=.6)
    elif sh == 'dsk': r(K, [(s * .1, 0), (s * .5, s * .06), (s * .5, s * .22), (s * .1, s * .3)], k, 8, wob=.12)
    elif sh == 'cub': K.box(-s / 2, s / 2, 0, s * .8, -s / 2, s / 2, k, s * .12)
    elif sh in ('stk', 'cig', 'pep'): w = {'stk': .10, 'cig': .17, 'pep': .11}[sh]; r(K, [(s * w * .2, 0), (s * w, s * .1), (s * w, s * .6), (s * w * (.2 if sh == 'pep' else .8), s)], k, 6, bend=s * .12)
    elif sh == 'kid': K.tube([(math.cos(t) * s * .35, 0, math.sin(t) * s * .35) for t in np.linspace(0, 3, 6)], [s * .10, s * .19, s * .2, s * .2, s * .17, s * .08], k, 7)
    return K, cols, s
def bake_heap(name, R):
    S = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
    sq = SZ; pw = None; vary = .12
    if name in goods.GR:
        K, cols, s = grain_mesh(name); vary = .10; sh = goods.GR[name][0]
        if K is None: pw = cols
        else: sq = min(SZ, max(.12, s * (6 if sh in ('stk', 'cig', 'pep') else 10))); r = s * .5; dn = {'stk': .36, 'cig': .42, 'pep': .36, 'sed': .44, 'nut': .62, 'dsk': .66, 'lmp': .9, 'kid': .62}.get(sh, 1.0) * s; lay = 'any'; protos = []; [protos.append(make('p%d' % i, K)) for i in range(1)]; ms = []
        if K is not None:
            for i, c in enumerate(cols):
                me = protos[0].data.copy(); me.color_attributes['Color'].data.foreach_set('color', np.tile([*np.clip(c, 0, 1), 1], (len(me.vertices), 1)).ravel().astype('f')); ms.append(me)
    else:
        d = goods.G[name]; goods.RES = 3; K = kit.Kit(); d['f'](K); goods.RES = 1; r = d['r']; lay = d['lay']; vary = d['vary']; ms = [make('p', K).data]; sq = min(SZ, max(.2, r * 13)) if name not in ('parsley', 'mint', 'dill', 'scall', 'radish', 'chard') else SZ
    if pw is not None: return pw, sq, None
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    M = bpy.data.materials['heap'] if 'heap' in bpy.data.materials else heap_mat()
    for me in ms: me.materials.clear(); me.materials.append(M)
    n = 0; lay2 = name in goods.G and d['lay'] == 'z'; st = dn if name in goods.GR else r * (1.72 if not lay2 else 1.1); hx = max(2, round(sq / st)); st = sq / hx; zs = st if not lay2 else sq / 2; hz = round(sq / zs)
    for L in range(3):
        for i in range(hx):
            for j in range(hz):
                x = (i + (.5 if (j + L) % 2 else 0) + R.uniform(-.22, .22)) * st; z = (j + L * .33 + R.uniform(-.2, .2)) * zs; y = (L - 2) * r * (1.25 if not lay2 else .8) + R.uniform(-.2, .2) * r; me = ms[R.randrange(len(ms))]
                e = (R.uniform(0, 6.3), R.uniform(0, 6.3), R.uniform(0, 6.3)) if lay == 'any' and name in goods.GR else (R.gauss(0, .55), R.gauss(0, .55), R.uniform(0, 6.3)) if lay == 'any' else (math.pi / 2 + R.gauss(0, .16), R.uniform(0, 6.3), R.gauss(1.57, .35)) if lay == 'x' else (R.gauss(0, .12), R.gauss(0, .2), R.gauss(0, .25))
                q = 1 + R.uniform(-1, 1) * vary * .5; t = 1 + R.uniform(-1, 1) * vary * 1.3; col = (t * (1 + R.uniform(-.06, .06)), t, t * (1 + R.uniform(-.06, .06)), 1)
                for a in (-1, 0, 1):
                    for b in (-1, 0, 1):
                        X, Z = x % sq + a * sq - sq / 2, z % sq + b * sq - sq / 2
                        if abs(X) > sq / 2 + r * 3 or abs(Z) > sq / 2 + (r * 3 if not lay2 else .4): continue
                        o = bpy.data.objects.new('h', me); o.location = (X, -Z, y); o.rotation_euler = e; o.scale = (q, q, q); o.color = col; S.collection.objects.link(o); n += 1
    bpy.ops.mesh.primitive_plane_add(size=sq * 3, location=(0, 0, -2.6 * r)); f = bpy.context.object; c = np.mean([np.mean(np.array([v.color[:3] for v in me.color_attributes['Color'].data]), 0) for me in ms], 0) * .30; a = f.data.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); [setattr(v, 'color', (*c, 1)) for v in a.data]; f.data.materials.append(M); f.color = (1, 1, 1, 1)
    return None, sq, r
def heap_mat():
    m = bpy.data.materials.new('heap'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; o = N('ShaderNodeOutputMaterial'); a = N('ShaderNodeVertexColor'); a.layer_name = 'Color'; oi = N('ShaderNodeObjectInfo'); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.clamp_result = False
    t.links.new(a.outputs[0], mx.inputs[6]); t.links.new(oi.outputs['Color'], mx.inputs[7]); d = N('ShaderNodeBsdfDiffuse'); t.links.new(mx.outputs[2], d.inputs[0]); t.links.new(d.outputs[0], o.inputs[0]); return m
def side_mat(r):
    m = bpy.data.materials.get('side') or bpy.data.materials.new('side'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; g = N('ShaderNodeNewGeometry'); a = N('ShaderNodeSeparateXYZ'); b = N('ShaderNodeSeparateXYZ'); c = N('ShaderNodeCombineXYZ'); e = N('ShaderNodeEmission'); o = N('ShaderNodeOutputMaterial'); t.links.new(g.outputs['Normal'], a.inputs[0]); t.links.new(g.outputs['Position'], b.inputs[0])
    for i, src, k, d in ((0, a.outputs[0], .5, .5), (1, a.outputs[1], .5, .5), (2, b.outputs[2], .25 / r, .75)): q = N('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = k; q.inputs[2].default_value = d; q.use_clamp = True; t.links.new(src, q.inputs[0]); t.links.new(q.outputs[0], c.inputs[i])
    t.links.new(c.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0]); return m
def set_render(px):
    S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = 20; S.cycles.use_denoising = False; S.cycles.max_bounces = 2; S.render.resolution_x = S.render.resolution_y = px; S.view_settings.view_transform = 'Raw'; S.render.image_settings.file_format = 'PNG'; S.render.film_transparent = False
    if 'w' not in bpy.data.worlds: bpy.data.worlds.new('w')
    S.world = bpy.data.worlds['w']; S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); S.world.node_tree.nodes['Background'].inputs[1].default_value = 1
def bake(names):
    import tempfile; from PIL import Image
    os.makedirs(TEX, exist_ok=True); set_render(NPX); S = bpy.context.scene; tmp = tempfile.mkdtemp(); D, Nn, info = [], [], {}
    for idx, name in enumerate(names):
        pw, sq, r = bake_heap(name, random.Random(name))
        if pw is not None:        # (a powder: fine clods)
            g = np.random.default_rng(idx); f = np.fft.fftfreq(NPX) * NPX; q = np.sqrt(f[:, None] ** 2 + f[None] ** 2) + 1; a = np.fft.ifft2(np.fft.fft2(g.normal(size=(NPX, NPX))) * q ** -1.0).real; a = (a - a.mean()) / a.std(); c = np.array(pw[0]) * (1 - .5) + np.array(pw[1]) * .5; col = c[None, None] * (1 + .10 * a[..., None] + .05 * g.normal(size=(NPX, NPX, 1)))
            gx, gy = np.roll(a, -1, 1) - np.roll(a, 1, 1), np.roll(a, -1, 0) - np.roll(a, 1, 0); nm = np.stack([-gx * .9, gy * .9], 2); h = .5 + a * .15; sq = .30
        else:
            cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = sq; cam.location = (0, 0, 2); S.collection.objects.link(cam); S.camera = cam; V0 = S.view_layers[0]; im = []
            for o in (None, side_mat(r)):       # (its colour under an open sky; then its normal and height, as plain light)
                V0.material_override = o; S.cycles.samples = 20 if o is None else 8; S.render.filepath = tmp + '/a.png'; bpy.ops.render.render(write_still=True); im.append(np.asarray(Image.open(tmp + '/a.png').convert('RGB'), float) / 255)
            V0.material_override = None; col = im[0]; nm = im[1][..., :2] * 2 - 1; h = im[1][..., 2]
        D.append(np.clip(col, 0, 1) ** (1 / 2.2)); Nn.append(np.concatenate([np.clip(.5 + nm * .5, 0, 1), np.clip(h, 0, 1)[..., None]], 2)); info[name] = [idx, round(sq, 3)]
        if idx % 10 == 0: print(name, idx, round(time.time() - t0), flush=True)
    im = lambda A: Image.fromarray((np.clip(np.concatenate(A), 0, 1) * 255 + .5).astype('uint8'))
    a = im(D); b = im(Nn); a.save(TEX + '/goods_d.jpg', quality=70, optimize=True, progressive=True); b.resize((128, 128 * len(names)), Image.LANCZOS).save(TEX + '/goods_n.jpg', quality=70, optimize=True, progressive=True, subsampling=2); import json; json.dump(dict(H=info, G={n: [d['r'], d['h'], d['lay'], d['vary']] for n, d in goods.G.items()}), open(TEX + '/goods.json.txt', 'w'), separators=(',', ':')); print('heaps', len(names), os.path.getsize(TEX + '/goods_d.jpg') // 1024, os.path.getsize(TEX + '/goods_n.jpg') // 1024, 'KB', round(time.time() - t0))
if '--info' in sys.argv:       # (the goods' sizes alone, the pictures as they are)
    import json; f = TEX + '/goods.json.txt'; J = json.load(open(f)); J = J if 'H' in J else dict(H=J); J['G'] = {n: [d['r'], d['h'], d['lay'], d['vary']] for n, d in goods.G.items()}; json.dump(J, open(f, 'w'), separators=(',', ':')); sys.exit()
if '--heaps' in sys.argv:
    w = arg('--heaps'); bake(w.split(',') if w else heap_names()); sys.exit()
# ---- the models
only = arg('--only'); names = only.split(',') if only else list(stalls.ALL) + ['g_' + n for n in goods.G]; out = []
for n in names:
    if n.startswith('g_'): K = kit.Kit(); d = goods.G[n[2:]]; d['f'](K); out.append(make(n, K, max(.05, d['r'] * .8), False)); continue
    for lo in (0, 1):
        kit.LO = bool(lo); K, G = kit.Kit(), kit.Kit(); stalls.ALL[n](K, G); o = make(n + 'L' * lo, K, .7, n not in ('shop', 'tarpX', 'bags', 'carry', 'bulb1', 'bulbs', 'wires', 'board', 'acu')); out.append(o); r = tris(o)
        if G.n and not lo: out.append(make(n + '_g', G))
        if '-v' in sys.argv: print(n + 'L' * lo, r, len(o.data.vertices), round(time.time() - t0, 1), flush=True)
    kit.LO = False
if arg('--renders'):
    RD = arg('--renders'); os.makedirs(RD, exist_ok=True); S = bpy.context.scene; set_render(64); S.cycles.samples = 16; S.cycles.use_denoising = True; S.render.image_settings.file_format = 'JPEG'; S.view_settings.view_transform = 'Standard'; S.world.node_tree.nodes['Background'].inputs[1].default_value = .55; m = mat(); L = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); L.data.energy = 3; L.rotation_euler = (.7, .15, -.6); S.collection.objects.link(L); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.type = 'ORTHO'
    show = [o for o in out if o.name[-1] != 'L' and not o.name.endswith('_g') or o.name in ('g_bag',)]; cols = 12 if len(show) > 40 else 6; X = Y = 0
    for i, o in enumerate(show):
        o.data.materials.clear(); o.data.materials.append(m); bb = np.array([v[:] for v in o.bound_box]); c = (bb.max(0) + bb.min(0)) / 2; s = .92 / max(bb.max(0) - bb.min(0)); o.scale = (s, s, s); o.location = tuple(np.array([i % cols, 0, -(i // cols)]) * 1.05 - c * s); o.rotation_euler = (0, 0, 0)
        p = o.location.copy(); o.rotation_euler = (.55, 0, .5); o.location = Vector((i % cols * 1.05, 0, -(i // cols) * 1.05)) - (o.rotation_euler.to_matrix() @ Vector(c * s))
    for o in bpy.data.objects:
        if o.type == 'MESH' and o not in show: o.hide_render = True
    rows = -(-len(show) // cols); cam.data.ortho_scale = max(cols, rows) * 1.05; cam.location = ((cols - 1) * .525, -20, -(rows - 1) * .525); cam.rotation_euler = (math.pi / 2, 0, 0); S.render.resolution_x = 1600; S.render.resolution_y = int(1600 * rows / cols) if cols >= rows else 1600; S.render.filepath = RD + '/' + (only or 'all')[:20] + '.jpg'; bpy.ops.render.render(write_still=True); print('render', round(time.time() - t0))
    for o in show: o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1); o.data.materials.clear()
if '--noglb' not in sys.argv:
    [o.select_set(o in out) for o in bpy.data.objects]; f = arg('--out') or OUT
    bpy.ops.export_scene.gltf(filepath=f, export_format='GLB', use_selection=True, export_materials='NONE', export_texcoords=False, export_normals=True, export_attributes=True, export_vertex_color='NAME', export_vertex_color_name='Color', export_yup=True)
    import subprocess; subprocess.run([sys.executable, HERE + '/../tools/test/glb_bytes.py', f, f], check=True); print('glb', len(out), sum(tris(o) for o in out), os.path.getsize(f) // 1024, 'KB', round(time.time() - t0))

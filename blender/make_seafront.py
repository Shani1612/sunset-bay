#!/usr/bin/env python3
"""The seafront's things -> city/assets/seafront.glb: tools/test/bvenv/bin/python -B blender/make_seafront.py [--rocks DIR] [--only a,b] [--renders DIR]
Each thing is an object by its name (blender/seafront/models.py), with `nameL` for far away and `name_g` for what glows. Per vertex: the colour
with the shade of its own hollows worked in (rays), and `_mt`, its material (seafront/kit.py); the game gives the photographed materials.
Rocks: scanned boulders (Poly Haven, CC0: namaqualand_boulder_03, _04, _05), thinned here; DIR holds their .gltf folders."""
import bpy, math, os, sys, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from seafront import front, kit, models, port
models.ALL['port'] = port.port; models.ALL.update(front.FRONT)
OUT = HERE + '/../city/assets/seafront.glb'
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
bpy.ops.wm.read_factory_settings(use_empty=True)
g_ = lambda P: np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)       # (the game's axes to Blender's)
g5 = [(math.sqrt(1 - ((i + .5) / 28)) , (i + .5) / 28, i * 2.39996) for i in range(28)]
def shade(P, N, F, far, ground=True):       # (how open the sky is over each corner: rays about its normal, and the ground below)
    T = BVHTree.FromPolygons([Vector(p) for p in P], F); o = np.ones(len(P)); seen = {}
    for i, (p, n) in enumerate(zip(P, N)):
        key = (*np.round(p, 3), *np.round(n, 1))
        if key in seen: o[i] = seen[key]; continue
        n = Vector(n); a = n.orthogonal().normalized(); b = n.cross(a); s = Vector(p) + n * .006; hit = 0
        for r, z, t in g5:
            d = a * (r * math.cos(t)) + b * (r * math.sin(t)) + n * z; q = T.ray_cast(s, d, far)[3]
            if q is not None: hit += 1 - .55 * q / far
            elif ground and d.y < -.05 and s.y < 1.2 and -s.y / d.y < far: hit += .30
        o[i] = seen[key] = 1 - .72 * hit / len(g5)
    return o
def make(name, K, ao=True):
    P, N, C, M = (np.concatenate(x) for x in (K.P, K.N, K.C, K.M)); C = C * (shade(P, N, K.F, 1.1 if name not in ('palmW',) else .7, name not in ('port', 'portL', 'tuft', 'tuftL'))[:, None] if ao else 1)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in g_(P)], [], K.F, shade_flat=False); me.update()
    if len(me.polygons) != len(K.F): print('!! faces', name)
    me.normals_split_custom_set_from_vertices([tuple(n) for n in g_(N)])
    a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([np.clip(C, 0, 1), np.ones((len(C), 1))], 1).ravel().astype('f'))
    m = me.attributes.new('_MT', 'FLOAT', 'POINT'); m.data.foreach_set('value', M.astype('f')); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
only = arg('--only'); names = only.split(',') if only else list(models.ALL); t0 = time.time(); out = []
for n in names:
    if n.startswith('rock'): continue
    for lo in (0, 1):
        kit.LO = bool(lo); K, G = kit.Kit(), kit.Kit(); models.ALL[n](K, G); o = make(n + 'L' * lo, K); out.append(o); r = tris(o)
        if G.n and not lo: out.append(make(n + '_g', G, False))
        if getattr(K, 'W', None) and K.W.n: out.append(make(n + 'L' * lo + '_w', K.W, False))
        print(n + 'L' * lo, r, len(o.data.vertices), round(time.time() - t0, 1), flush=True)
RK = arg('--rocks')
if RK:
    for i, n in enumerate(('namaqualand_boulder_03', 'namaqualand_boulder_04', 'namaqualand_boulder_05')):
        b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{RK}/{n}/{n}.gltf'); new = [o for o in bpy.data.objects if o not in b and o.type == 'MESH']; s = max(new, key=lambda o: len(o.data.vertices))
        for lo, cnt in ((0, 520), (1, 90)):
            d = s.copy(); d.data = s.data.copy(); bpy.context.scene.collection.objects.link(d); bpy.context.view_layer.objects.active = d; [x.select_set(x is d) for x in bpy.data.objects]
            w = d.modifiers.new('w', 'WELD'); w.merge_threshold = .002; m = d.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, cnt / tris(d)); bpy.ops.object.transform_apply(location=False)
            for x in ('w', 'd'): bpy.ops.object.modifier_apply(modifier=x)
            P = np.array([(v.co.x, v.co.z, -v.co.y) for v in d.data.vertices]); c = (P.max(0) + P.min(0)) / 2; P = (P - c) / ((P.max(0) - P.min(0)) / 2) * np.array([(1.12, .60, .82), (.98, .62, .88), (1.18, .52, .74)][i])
            K = kit.Kit(); K.smooth(P, [tuple(p.vertices) for p in d.data.polygons], (kit.lin('#a99c84'), 5)); o = make(f'rock{i}' + 'L' * lo, K); out.append(o); print(o.name, tris(o), flush=True); bpy.data.objects.remove(d)
        for o in new: bpy.data.objects.remove(o)
for o in bpy.data.objects: o.select_set(o in out)
if arg('--renders'):        # (a look at each: the colour and shade only, the photographs come in the game)
    RD = arg('--renders'); os.makedirs(RD, exist_ok=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 640, 480; S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.55, .70, .95, 1); S.view_settings.view_transform = 'AgX'
    m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; a = m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; m.node_tree.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6
    L = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); L.data.energy = 4; L.data.angle = .01; L.rotation_euler = (.7, .15, .9); S.collection.objects.link(L); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam
    bpy.ops.mesh.primitive_plane_add(size=80 if 'port' not in names else 9000); gr = bpy.context.object; gm = bpy.data.materials.new('g'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.55, .45, .30, 1); gr.data.materials.append(gm)
    for o in out:
        if o.name[-2:] in ('_g', '_w'): continue
        for q in out: q.hide_render = q.name not in (o.name, o.name + '_g', o.name + '_w')
        o.data.materials.clear(); o.data.materials.append(m); bb = np.array([v[:] for v in o.bound_box]); c = Vector((bb.max(0) + bb.min(0)) / 2); R = np.linalg.norm(bb.max(0) - bb.min(0)) / 2; d = Vector((-.80, -.52, .30 if R > 2 else .5)).normalized(); cam.location = c + d * R * (2.55 if R < 40 else 1.1); cam.location.z = max(.3, cam.location.z); cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 42
        S.render.filepath = f'{RD}/{o.name}.png'; bpy.ops.render.render(write_still=True); o.data.materials.clear()
    for o in (gr, L, cam): bpy.data.objects.remove(o)
if not only or arg('--out'):
    [o.select_set(o in out) for o in bpy.data.objects]
    bpy.ops.export_scene.gltf(filepath=arg('--out') or OUT, export_format='GLB', use_selection=True, export_materials='NONE', export_texcoords=False, export_normals=True, export_attributes=True, export_vertex_color='NAME', export_vertex_color_name='Color', export_yup=True)
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'test', 'glb_bytes.py'), arg('--out') or OUT, arg('--out') or OUT], check=True)
    print('glb', os.path.getsize(arg('--out') or OUT) // 1024, 'KB')

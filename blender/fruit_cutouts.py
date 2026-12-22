"""Pictures of the scanned fruit on a clear ground (for the juice stall's printed sign): ~/.cache/sunset-bay/fruit/cut_<name>.png"""
import bpy, os, sys, math
from mathutils import Matrix, Vector
D = os.path.join(os.path.expanduser('~'), '.cache', 'sunset-bay', 'fruit')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fruit_kit as K
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 0.97, 0.92, 1); bg.inputs[1].default_value = 0.75
sun = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.2; sun.data.angle = 0.3; sun.rotation_euler = (0.7, 0.35, 0)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.12
cam.location = (0, -5, 2.9); cam.rotation_euler = (math.radians(60), 0, 0)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 420; sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.color_mode = 'RGBA'
for k in ('orange', 'pomegranate', 'pineapple', 'mango2', 'melon', 'carrot', 'lemon', 'banana', 'kiwi', 'apple'):
    d, st, _, _, _ = K.SRC[k]; b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(D, d, 'scene.gltf'))
    new = [o for o in bpy.data.objects if o not in b]; o = [q for q in new if q.type == 'MESH' and (st is None or q.name.startswith(st))][0]
    for q in new: q.hide_render = q is not o
    m = o.matrix_world.copy(); o.parent = None; bb = [m @ Vector(c) for c in o.bound_box]; lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
    o.matrix_world = Matrix.Rotation({'banana': 0.0, 'mango2': 0.4}.get(k, 0.2), 4, 'Y') @ Matrix.Scale(1 / max(hi - lo), 4) @ Matrix.Translation(-(lo + hi) / 2) @ m
    sc.render.filepath = os.path.join(D, 'cut_%s.png' % k); bpy.ops.render.render(write_still=True)
    for q in new: bpy.data.objects.remove(q)

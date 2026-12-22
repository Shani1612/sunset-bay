"""The people's hands bent, for looking at the skin: hand_check.py OUT.png id... (player or an npc id): a row each of the
right hand's fingers straight, half bent, a fist, the index alone, from the back and from the palm."""
import bpy, sys, os, math
from mathutils import Matrix, Vector, Quaternion
A = sys.argv[1:]; A = A[A.index('--') + 1:] if '--' in A else A; out, ids = A[0], A[1:]
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'city', 'assets')
POSES = [(0, 0, 0, 0), (.5,) * 4, (1.05,) * 4, (.05, 1.05, 1.05, 1.05)]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 2
w = bpy.data.worlds.new('w'); sc.world = w; w.color = (.55, .55, .58); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.7, .72, .75, 1)
cell = 0
for row, id_ in enumerate(ids):
    f = os.path.join(R, 'player.glb' if id_ == 'player' else 'npc/%s.glb' % id_)
    for col, P in enumerate([(p, s) for s in (1, -1) for p in POSES]):
        pose, side = P; before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new = [o for o in bpy.data.objects if o not in before]
        arm = next(o for o in new if o.type == 'ARMATURE'); arm.animation_data_clear()
        for o in new:
            if o.type == 'MESH' and not o.name.startswith('LOD0'): bpy.data.objects.remove(o)
        for b in arm.pose.bones: b.matrix_basis = Matrix()
        for k, fn in enumerate(('index', 'middle', 'ring', 'pinky')):
            for j, m in (('01', .72), ('02', 1), ('03', .66)):
                b = arm.pose.bones[fn + j + '_R']; b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = Quaternion((1, 0, 0), pose[k] * m)
        if max(pose) > .5:
            for j, a in (('01', .5), ('02', .3), ('03', .2)): b = arm.pose.bones['thumb' + j + '_R']; b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = Quaternion((1, 0, 0), -a)
        bpy.context.view_layer.update(); pb = arm.pose.bones; W = arm.matrix_world
        h, m1, i1, p1 = [W @ pb[n].head for n in ('hand_R', 'middle01_R', 'index01_R', 'pinky01_R')]
        x = (m1 - h).normalized(); a = i1 - p1; a = (a - x * a.dot(x)).normalized(); n = a.cross(x) * side      # n: out of the back (or the palm)
        a2 = n.cross(x); B = Matrix((a2.to_4d(), x.to_4d(), n.to_4d(), (0, 0, 0, 1))); B.col[3] = (0, 0, 0, 1)
        B = Matrix((a2, x, n)).to_4x4(); C = Matrix.Translation((col * .24, -row * .26, 0)) @ B @ Matrix.Translation(-(h + x * .09))
        for o in new:
            try:
                if o.parent is None: o.matrix_world = C @ o.matrix_world
            except ReferenceError: pass
        # (only the hand kept: the rest cut off by a boolean-free mask on the weights)
        for o in list(new):
            try:
                if o.type != 'MESH': continue
            except ReferenceError: continue
            keep = {g.index for g in o.vertex_groups if g.name.endswith('_R') and g.name[:4] in ('inde', 'midd', 'ring', 'pink', 'thum', 'hand')}
            vg = o.vertex_groups.new(name='KEEP'); vg.add([v.index for v in o.data.vertices if sum(g.weight for g in v.groups if g.group in keep) > .5], 1, 'REPLACE')
            md = o.modifiers.new('m', 'MASK'); md.vertex_group = 'KEEP'
n = len(ids); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(.24 * 8, 0)
cam.location = (.24 * 3.5, -.26 * (n - 1) / 2, 3); L = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); L.data.energy = 3; L.rotation_euler = (.7, .5, 0); sc.collection.objects.link(L)
sc.render.resolution_x = 1920; sc.render.resolution_y = int(1920 * .26 * n / 1.92); sc.render.filepath = out; bpy.ops.render.render(write_still=True)

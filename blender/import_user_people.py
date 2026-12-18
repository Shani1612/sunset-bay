"""The user's own people (rigged GLBs with a Mixamo-style skeleton) as the game's people.

    tools/test/bvenv/bin/python blender/import_user_people.py -- IN.glb SOURCE.glb OUT.glb TRIS0 [info.json]

* the mesh is decimated into the game's levels of detail: LOD0_Body (TRIS0 triangles), LOD1_Body (a quarter of
  that) and LOD2_Crowd (about 1,200; the crowd's), at most 4 bones a vertex;
* its textures are made light: colour 1024 (JPEG), normal 512; the metal/roughness map is dropped;
* its bones get the game's names (pelvis, spine01.., upperarm_L, hand_L, thigh_L, head..);
* the SOURCE's clips (a game person's, or the player's) are retargeted onto it: each bone points where the
  source's bone points (its rest direction aligned first: the two rests differ, A-pose against T-pose), the hips
  move as the source's, scaled by the two hips' heights;
* info.json gets the game's numbers for the person (height, hips, the walk's and run's strides, the seat's),
  from the source's own, scaled.
"""
import bpy, sys, json, os, math
from mathutils import Matrix, Quaternion, Vector

a = sys.argv[sys.argv.index('--') + 1:]
IN, SRC, OUT, TRIS0 = a[0], a[1], a[2], int(a[3])
INFO = a[4] if len(a) > 4 else None

MAP = {'Hips': 'pelvis', 'Spine': 'spine01', 'Spine1': 'spine02', 'Spine2': 'spine03', 'Neck': 'neck', 'Head': 'head'}
for s, g in (('Left', 'L'), ('Right', 'R')):
    MAP.update({s + 'Shoulder': 'clavicle_' + g, s + 'Arm': 'upperarm_' + g, s + 'ForeArm': 'lowerarm_' + g,
                s + 'Hand': 'hand_' + g, s + 'UpLeg': 'thigh_' + g, s + 'Leg': 'calf_' + g, s + 'Foot': 'foot_' + g,
                s + 'ToeBase': 'toes_' + g})
    for f, gf in (('Thumb', 'thumb'), ('Index', 'index'), ('Middle', 'middle'), ('Ring', 'ring'), ('Pinky', 'pinky')):
        for i in (1, 2, 3):
            MAP[s + 'Hand' + f + str(i)] = '%s0%d_%s' % (gf, i, g)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def imp(p):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=p)
    return [o for o in bpy.data.objects if o not in before]


# ---- the source (the game's rig and clips)
src = imp(SRC)
S = next(o for o in src if o.type == 'ARMATURE')
src_actions = [x for x in bpy.data.actions]
for o in src:
    if o.type == 'MESH':
        bpy.data.objects.remove(o, do_unlink=True)

# ---- the user's person
usr = imp(IN)
U = next(o for o in usr if o.type == 'ARMATURE')
body = max((o for o in usr if o.type == 'MESH'), key=lambda o: len(o.data.polygons))
for o in usr:
    if o.type == 'MESH' and o is not body:
        bpy.data.objects.remove(o, do_unlink=True)
for x in list(bpy.data.actions):
    if x not in src_actions:
        bpy.data.actions.remove(x)
if U.animation_data:
    U.animation_data.action = None
U.data.pose_position = 'REST'
S.data.pose_position = 'POSE'

# rename the bones and the vertex groups
for b in U.data.bones:
    if b.name in MAP:
        b.name = MAP[b.name]   # (the vertex groups follow the bone's name)
missing = [n for n in MAP.values() if n not in U.data.bones]
if missing:
    raise SystemExit('missing bones: %s' % missing)

# a root bone at the feet, the pelvis under it
bpy.context.view_layer.objects.active = U
bpy.ops.object.mode_set(mode='EDIT')
eb = U.data.edit_bones
r = eb.new('root'); r.head = (0, 0, 0); r.tail = (0, 0.1, 0)
eb['pelvis'].parent = r
bpy.ops.object.mode_set(mode='OBJECT')

# ---- the textures: light
mat = body.active_material
mat.name = 'NPC_Own'
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
for inp in ('Metallic', 'Roughness'):
    for l in list(bsdf.inputs[inp].links):
        nt.links.remove(l)
bsdf.inputs['Metallic'].default_value = 0.0
bsdf.inputs['Roughness'].default_value = 0.8
for n in list(nt.nodes):
    if n.type == 'TEX_IMAGE' and not n.outputs[0].links:
        nt.nodes.remove(n)
for n in nt.nodes:
    if n.type == 'TEX_IMAGE' and n.image:
        normal = any(l.to_node.type == 'NORMAL_MAP' for l in n.outputs[0].links)
        s = 512 if normal else 1024
        if n.image.size[0] > s:
            n.image.scale(s, s)

# ---- the levels of detail (glTF splits the vertices at the UV seams: joined again first, or the islands' edges
# hold the decimation back)
import bmesh
bm = bmesh.new(); bm.from_mesh(body.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0001)
bm.to_mesh(body.data); bm.free()
# ---- the levels of detail
def lod(name, tris):
    o = body.copy(); o.data = body.data.copy(); sc.collection.objects.link(o); o.name = name
    n = len(o.data.polygons)
    if tris < n:
        m = o.modifiers.new('dec', 'DECIMATE'); m.ratio = tris / n; m.use_collapse_triangulate = True
        bpy.context.view_layer.objects.active = o
        o.modifiers.move(len(o.modifiers) - 1, 0)
        bpy.ops.object.modifier_apply(modifier='dec')
    # at most 4 bones a vertex
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.view_layer.objects:
        x.select_set(x is o)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
    o.data.name = name
    print(name, len(o.data.polygons))
    return o

L0 = lod('LOD0_Body', TRIS0)
L1 = lod('LOD1_Body', max(1500, TRIS0 // 4))
L2 = lod('LOD2_Crowd', 1200)
bpy.data.objects.remove(body, do_unlink=True)

# ---- the motion: each source clip onto the user's rig
def rest_w(A, n):
    return A.matrix_world @ A.data.bones[n].matrix_local

def dir_w(A, n):
    b = A.data.bones[n]
    return (A.matrix_world.to_3x3() @ (b.tail_local - b.head_local)).normalized()

names = list(MAP.values())
order = [b.name for b in U.data.bones if b.name in names]          # (parents before children)
# the per-bone correction: the source's rest direction turned onto the user's
C = {n: dir_w(S, n).rotation_difference(dir_w(U, n)) for n in names}
SR = {n: rest_w(S, n).to_quaternion() for n in names}
TR = {n: rest_w(U, n).to_quaternion() for n in names}
UWi = U.matrix_world.inverted().to_quaternion()
hipS = rest_w(S, 'pelvis').translation.z
hipU = rest_w(U, 'pelvis').translation.z
k = hipU / hipS
p0S = rest_w(S, 'pelvis').translation.copy()
p0U = rest_w(U, 'pelvis').translation.copy()

U.data.pose_position = 'POSE'
U.animation_data_create()
S.animation_data_create()
made = []
for t in list(S.animation_data.nla_tracks):
    S.animation_data.nla_tracks.remove(t)
if U.animation_data:
    for t in list(U.animation_data.nla_tracks):
        U.animation_data.nla_tracks.remove(t)
for act in src_actions:
    S.animation_data.action = act
    if getattr(act, 'slots', None) and len(act.slots):
        S.animation_data.action_slot = act.slots[0]
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    new = bpy.data.actions.new(act.name)
    U.animation_data.action = new
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        want = {}     # the armature-space rotation each bone wants
        for n in names:
            Sp = (S.matrix_world @ S.pose.bones[n].matrix).to_quaternion()
            q = Sp @ SR[n].inverted() @ C[n].inverted() @ TR[n]
            want[n] = UWi @ q
        for n in order:
            pb = U.pose.bones[n]; b = pb.bone
            Brest = b.matrix_local.to_quaternion()
            if b.parent and b.parent.name in want:
                Pp = want[b.parent.name]; Prest = b.parent.matrix_local.to_quaternion()
                base = Pp @ Prest.inverted() @ Brest
            else:
                base = Brest
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = base.inverted() @ want[n]
            pb.keyframe_insert('rotation_quaternion', frame=f)
            if n == 'pelvis':
                Sw = (S.matrix_world @ S.pose.bones['pelvis'].matrix).translation
                d = (Sw - p0S) * k
                d.z = (Sw.z - p0S.z) * k
                dl = U.matrix_world.inverted().to_3x3() @ d          # (armature space)
                pb.location = b.matrix_local.to_3x3().inverted() @ dl
                pb.keyframe_insert('location', frame=f)
    tr = U.animation_data.nla_tracks.new(); tr.name = act.name
    st = tr.strips.new(act.name, f0, new); st.name = act.name
    U.animation_data.action = None
    made.append((act.name, (f1 - f0) / sc.render.fps))
print('clips', made)

# ---- out
for x in bpy.context.view_layer.objects:
    x.select_set(x in (U, L0, L1, L2))
for o in (L0, L1, L2):
    o.parent = U
bpy.data.objects.remove(S, do_unlink=True)
bpy.ops.export_scene.gltf(filepath=OUT, use_selection=True, export_format='GLB', export_animations=True,
                          export_animation_mode='NLA_TRACKS', export_skins=True, export_morph=False,
                          export_image_format='JPEG', export_jpeg_quality=85, export_apply=True,
                          export_yup=True, export_force_sampling=True, export_optimize_animation_size=True)
print('wrote', OUT, os.path.getsize(OUT))

if INFO:
    import struct
    def src_info():
        p = os.path.join(os.path.dirname(SRC), 'npcs.json')
        if os.path.exists(p):
            d = json.load(open(p)); return d.get(os.path.basename(SRC)[:-4])
        return None
    s = src_info() or json.load(open(os.path.join(os.path.dirname(SRC), 'npc', 'npcs.json')))['m_ca01']
    h = max((U.matrix_world @ v.co).z for v in L0.data.vertices)
    sk = h / s['height']
    seat = dict(s['seat'])
    for key in ('sit_drop', 'lounge_drop', 'tread_neck'):
        seat[key] = round(seat[key] * sk, 4)
    out = {'hair': [0.05, 0.04, 0.03], 'height': round(h, 3), 'hip': round(s['hip'] * k, 3),
           'run': {'metres': s['run']['metres'] * k, 'seconds': s['run']['seconds']},
           'walk': {'metres': s['walk']['metres'] * k, 'seconds': s['walk']['seconds']},
           'seat': seat, 'sex': s['sex'], 'own': True}
    d = json.load(open(INFO)) if os.path.exists(INFO) else {}
    d[os.path.basename(OUT)[:-4]] = out
    json.dump(d, open(INFO, 'w'), indent=1)

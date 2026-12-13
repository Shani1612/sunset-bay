"""Renders of the till as the game shows it (the atlas colour x the baked light, nothing lit again): the counter
from the keeper's and the customer's side, close-ups of the keys, the printer and the screens, the drawer pulled
out with its notes and coins.

    python render_till.py KIT.glb OUTDIR        (Blender's bpy module; KIT.glb: make_shopkit.py's output)
"""
import bpy, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
src, out = sys.argv[-2], sys.argv[-1]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
atlas = bpy.data.images.load(os.path.join(HERE, '..', 'city', 'assets', 'tex', 'labels.jpg'))
LMAX, GAIN = 4.0, 1.2


def game_material(glass):
    m = bpy.data.materials.new('G')
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    if glass:
        b = nt.nodes.new('ShaderNodeBsdfTransparent')
        b.inputs[0].default_value = (0.45, 0.5, 0.52, 1)
        nt.links.new(b.outputs[0], o.inputs[0])
        return m
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = atlas
    t.interpolation = 'Closest'
    a = nt.nodes.new('ShaderNodeVertexColor')
    a.layer_name = 'Color'
    mul = nt.nodes.new('ShaderNodeMix')
    mul.data_type = 'RGBA'
    mul.blend_type = 'MULTIPLY'
    mul.inputs[0].default_value = 1.0
    ins = [s for s in mul.inputs if s.type == 'RGBA']
    nt.links.new(t.outputs[0], ins[0])
    nt.links.new(a.outputs[0], ins[1])
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs[1].default_value = LMAX * GAIN
    outs = [s for s in mul.outputs if s.type == 'RGBA']
    nt.links.new(outs[0], e.inputs[0])
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


GM, GG = game_material(False), game_material(True)
obs = {o.name: o for o in sc.objects if o.type == 'MESH'}
for o in obs.values():
    for i, ms in enumerate(o.data.materials):
        o.data.materials[i] = GG if ms and ms.name.startswith('KitGlass') else GM
    if o.data.color_attributes:
        for l in bpy.context.scene.objects:
            pass
        name = o.data.color_attributes[0].name
        for n in GM.node_tree.nodes:
            if n.type == 'VERTEX_COLOR':
                n.layer_name = name
    o.hide_render = True
# the scene: Blender axes again (the glTF import turns them back); the counter, its drawer out, the notes in it
show = [n for n in (os.environ['SHOW'].split(',') if os.environ.get('SHOW') else ('Counter', 'TillDrawer', 'TillCash_0', 'TillCash_1', 'TillCash_2', 'TillCash_3')) if n in obs]   # (env SHOW: other modules, views fix1, fix2)
for n in show:
    obs[n].hide_render = False
    obs[n].location = (0, 0, 0)
OPEN = float(os.environ.get('OPEN', '0.24'))
for n in ([] if os.environ.get('SHOW') else show[1:]):
    obs[n].location = (0, OPEN, 0)
sc.world = bpy.data.worlds.new('W')
sc.world.color = (0.55, 0.55, 0.57)
sc.render.engine = 'CYCLES'
sc.cycles.samples = 24
sc.cycles.use_denoising = False
sc.view_settings.view_transform = 'Standard'
W, H = int(os.environ.get('W', '960')), int(os.environ.get('H', '600'))
sc.render.resolution_x, sc.render.resolution_y = W, H
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam


def shot(name, eye, at, lens=35):
    cam.location = eye
    d = Vector(at) - Vector(eye)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    sc.render.filepath = os.path.join(out, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('shot', name, flush=True)


R = 0.28
for v in os.environ.get('VIEWS', 'keeper,customer,keys,printer,drawer,coins,side,screen,pole').split(','):
    if v == 'fix1':
        shot(v, (1.7, -1.7, 1.5), (0, 0, 0.45), 35)
    elif v == 'fix2':
        shot(v, (-0.95, -0.75, 0.85), (0.45, 0, 0.5), 30)
    elif v == 'keeper':
        shot(v, (R - 0.3, 1.25, 1.55), (R, 0.1, 1.1), 32)
    elif v == 'customer':
        shot(v, (R - 0.45, -1.2, 1.5), (R - 0.1, 0.0, 1.15), 30)
    elif v == 'keys':
        shot(v, (R - 0.05, 0.62, 1.42), (R, 0.17, 1.13), 40)
    elif v == 'printer':
        shot(v, (R + 0.42, 0.45, 1.38), (R + 0.11, -0.04, 1.17), 40)
    elif v == 'drawer':
        shot(v, (R - 0.12, 0.95, 1.42), (R, 0.42, 1.04), 40)
    elif v == 'coins':
        shot(v, (R + 0.05, 0.78, 1.22), (R, 0.47, 1.03), 50)
    elif v == 'side':
        shot(v, (R + 0.9, 0.35, 1.3), (R, 0.1, 1.15), 32)
    elif v == 'screen':
        shot(v, (R - 0.08, 0.7, 1.42), (R - 0.075, -0.01, 1.33), 45)
    elif v == 'top':
        shot(v, (R, 0.62, 1.55), (R, 0.5, 1.0), 40)
    elif v == 'pole':
        shot(v, (R + 0.25, -0.8, 1.55), (R + 0.115, -0.18, 1.47), 50)

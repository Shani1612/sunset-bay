"""Bake the clothes' Blender materials (dress_character.py: the T-shirt's knit, ribbed collar, seams and hem
stitches; the jeans' twill, seams, double stitching, pockets, yoke and wear) into textures for the game.

    python blender/bake_cloth.py -- characters/human_dressed.blend city/assets/tex [size]

Everyone's clothes share one UV layout (the MB-Lab body's, which the clothes are cut from and fitted by), so one
set serves the player and every person. Writes one atlas, the T-shirt on its left half and the jeans on its right
(each squeezed to half its width; export_player.py maps the people's clothes to it, the game the player's):
  cloth_detail.jpg   the colour's detail, neutral grey (the game multiplies it by each person's colours): the
                     fabric's light and dark, the stitches, the wear
  cloth_normal.jpg   the weave, the rib, seams, stitches and pocket edges (tangent space, OpenGL: +y up)
The top right corner is left plain (1, flat): the parts without a fabric (shoes, eyes) are mapped there.
For the game's distances the materials' finest details are made coarser and their relief stronger first.
"""
import bpy, os, sys, json
import numpy as np

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
BLEND = os.path.abspath(A[0] if A else 'characters/human_dressed.blend')
OUT = os.path.abspath(A[1] if len(A) > 1 else 'city/assets/tex')
SIZE = int(A[2]) if len(A) > 2 else 2048
os.makedirs(OUT, exist_ok=True)


def log(*a):
    print('[cloth]', *a, flush=True)


bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 6
sc.render.bake.margin = 24; sc.render.bake.margin_type = 'EXTEND'
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
arm.data.pose_position = 'REST'


def to_srgb(x):
    x = np.clip(x, 0.0, 1.0)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def save(name, px, colorspace):
    im = bpy.data.images.new(name, SIZE, SIZE, alpha=False)
    im.colorspace_settings.name = colorspace
    im.pixels.foreach_set(px.astype(np.float32).ravel())
    im.filepath_raw = os.path.join(OUT, name + '.jpg'); im.file_format = 'JPEG'
    sc.render.image_settings.quality = 92
    im.save()
    log('wrote', im.filepath_raw)


def bake(ob, kind):
    mat = ob.active_material
    nt = mat.node_tree
    im = bpy.data.images.new('%s_%s' % (ob.name, kind), SIZE, SIZE, alpha=False, float_buffer=True)
    im.colorspace_settings.name = 'Non-Color'
    node = nt.nodes.new('ShaderNodeTexImage'); node.image = im
    for n in nt.nodes:
        n.select = False
    node.select = True; nt.nodes.active = node
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    if kind == 'color':
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=True)
    else:
        bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', use_clear=True)
    px = np.empty(SIZE * SIZE * 4, np.float32); im.pixels.foreach_get(px)
    nt.nodes.remove(node)
    return px.reshape(SIZE, SIZE, 4)


def coarser(mat):
    """The knit, the twill and the lines a little coarser, the relief stronger: at a few metres a 0.7 mm knit
    and a 1 mm seam are lost in the texels."""
    for n in mat.node_tree.nodes:
        if n.type == 'BUMP':
            n.inputs['Strength'].default_value = min(1.0, n.inputs['Strength'].default_value * 2.6)
            n.inputs['Distance'].default_value *= 2.0
        elif n.type == 'MAP_RANGE' and n.inputs['From Max'].default_value < 0.003 and n.inputs['From Max'].default_value > 0:
            n.inputs['From Min'].default_value *= 1.8; n.inputs['From Max'].default_value *= 1.8
        elif n.type == 'TEX_NOISE' and n.inputs['Scale'].default_value >= 1000:
            n.inputs['Scale'].default_value *= 0.5
        elif n.type == 'TEX_WAVE' and n.inputs['Scale'].default_value >= 300:
            n.inputs['Scale'].default_value *= 0.7


report = {}
ATLAS_D = np.full((SIZE, SIZE), 0.9); ATLAS_N = np.zeros((SIZE, SIZE, 3)); ATLAS_N[...] = (0.5, 0.5, 1.0)
for half, (name, key) in enumerate((('TShirt', 'tee'), ('Jeans', 'jeans'))):
    ob = bpy.data.objects[name]
    for m in ob.modifiers:
        if m.type == 'SOLIDIFY':                  # (the two shells share the UVs: only the outer one is baked)
            m.show_render = m.show_viewport = False
    uv = ob.data.uv_layers.active
    log(name, 'uv', uv.name if uv else None, 'material', ob.active_material.name)
    coarser(ob.active_material)
    col = bake(ob, 'color')
    nrm = bake(ob, 'normal')
    # where the garment has no faces the bake leaves 0: only its texels count
    L = col[..., 0] * 0.2126 + col[..., 1] * 0.7152 + col[..., 2] * 0.0722
    used = L > 1e-5
    lo, hi = np.percentile(L[used], 2), np.percentile(L[used], 99.5)
    # the colour's detail, neutral: its light and dark around 0.9 (the denim's fading kept, compressed)
    mid = np.median(L[used])
    if key == 'tee':
        det = np.clip(0.9 * L / max(mid, 1e-6), 0.45, 1.0)
    else:
        det = np.clip(0.82 * (L / max(mid, 1e-6)) ** 0.35, 0.45, 1.0)
    det[~used] = 0.9
    n = nrm[..., :3].copy(); n[~used] = (0.5, 0.5, 1.0)
    # (into its half of the atlas: two texels across become one)
    h = slice(half * SIZE // 2, (half + 1) * SIZE // 2)
    ATLAS_D[:, h] = det.reshape(SIZE, SIZE // 2, 2).mean(2)
    nn = n.reshape(SIZE, SIZE // 2, 2, 3).mean(2) * 2 - 1
    nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-6)
    ATLAS_N[:, h] = nn * 0.5 + 0.5
    report[key] = dict(texels=int(used.sum()), lum=[round(float(lo), 4), round(float(mid), 4), round(float(hi), 4)],
                       detail_mean=round(float(det[used].mean()), 3))
    log(key, report[key])
# the plain corner (Blender's rows go up: the top right is the last rows' last columns)
ATLAS_D[-24:, -24:] = 1.0; ATLAS_N[-24:, -24:] = (0.5, 0.5, 1.0)
out = np.ones((SIZE, SIZE, 4)); out[..., 0] = out[..., 1] = out[..., 2] = to_srgb(ATLAS_D)
save('cloth_detail', out, 'sRGB')
out = np.ones((SIZE, SIZE, 4)); out[..., :3] = ATLAS_N
save('cloth_normal', out, 'Non-Color')
json.dump(report, open(os.path.join(OUT, 'cloth_report.json'), 'w'), indent=1)

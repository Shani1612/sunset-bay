"""Bake the clothes' Blender materials (dress_character.py: the T-shirt's knit, ribbed collar, seams and hem
stitches; the jeans' twill, slub, fading, seams, gold double stitching, pockets, yoke and wear) into textures for
the game, so that the game's clothes are Blender's.

    python blender/bake_cloth.py -- characters/human_dressed.blend city/assets/tex [size]

Everyone's clothes share one UV layout (the MB-Lab body's, which the clothes are cut from and fitted by), so one
set serves the player and every person. Writes one atlas, the T-shirt on its left half and the jeans on its right
(each squeezed to half its width; export_player.py maps the people's clothes to it, the game the player's):
  cloth_detail.jpg   the fabric's own light and dark, relative to its average and neutral grey: the texel is
                     K * (luminance / the garment's mean luminance), so the game multiplies it by 1/K and by each
                     person's colour (the player's: the garment's mean colour in Blender, in cloth_report.json).
                     The jeans' gold stitches keep their colour: a texel is mixed toward GOLD by the stitch's
                     cover m, and the game finds m again from the texel's chroma (the fabric's part is grey).
  cloth_normal.jpg   the denim's slub, seams, stitches, hems and pocket edges (tangent space, OpenGL: +y up)
The top right corner is left plain (K, flat): the parts without a fabric (shoes, eyes) are mapped there.

The materials are baked as they are (their relief as strong as in Blender), except the patterns finer than the
atlas' texels (the twill, the knit, the collar's rib, the stitches' dashes: see prefilter), baked as their means;
at twice the atlas' resolution, then averaged down (2 x 4 texels into one: the halves are squeezed). The colour
passes need no lighting: one sample each. (The jeans' legs below the body's ankle have their own strips:
hem_uv.py.)
"""
import bpy, os, sys, json, subprocess
import numpy as np

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
BLEND = os.path.abspath(A[0] if A else 'characters/human_dressed.blend')
OUT = os.path.abspath(A[1] if len(A) > 1 else 'city/assets/tex')
SIZE = int(A[2]) if len(A) > 2 else 2048
SS = 2                                 # the bake's texels per atlas texel, down the atlas (across: 2 * SS)
BAKE = SIZE * SS
K = 0.4                                # the detail's mean (headroom for the fabric's light parts: up to 1/K)
GOLD = np.array((0.52, 0.30, 0.07))    # dress_character.mat_jeans' thread (linear)
os.makedirs(OUT, exist_ok=True)


def log(*a):
    print('[cloth]', *a, flush=True)


bpy.ops.wm.open_mainfile(filepath=BLEND)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1
sc.render.bake.margin = 16 * SS * 2; sc.render.bake.margin_type = 'EXTEND'
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
arm.data.pose_position = 'REST'


def to_srgb(x):
    x = np.clip(x, 0.0, 1.0)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def save(name, rgb):
    """rgb: the texels' stored values (already encoded), Blender's rows (bottom up). An 8-bit PNG, then a JPEG
    without chroma subsampling (the stitches' colour is a texel wide)."""
    im = bpy.data.images.new(name, SIZE, SIZE, alpha=False)
    im.colorspace_settings.name = 'Non-Color'
    px = np.ones((SIZE, SIZE, 4), np.float32); px[..., :3] = rgb
    im.pixels.foreach_set(px.ravel())
    png = os.path.join(OUT, name + '.png')
    im.filepath_raw = png; im.file_format = 'PNG'
    im.save()
    jpg = os.path.join(OUT, name + '.jpg')
    subprocess.run(['convert', png, '-sampling-factor', '1x1', '-quality', '95', jpg], check=True)
    os.remove(png)
    log('wrote', jpg, os.path.getsize(jpg) // 1024, 'KB')


def find_gold_mix(nt):
    """mat_jeans: col = mix(stitch, col, gold)"""
    for n in nt.nodes:
        if n.type == 'MIX' and n.data_type == 'RGBA':
            b = next(x for x in n.inputs if x.identifier == 'B_Color')
            f = next(x for x in n.inputs if x.identifier == 'Factor_Float')
            if np.allclose(b.default_value[:3], GOLD, atol=1e-3) and f.is_linked:
                return n, f
    return None, None


def bake(ob, kind):
    mat = ob.active_material
    nt = mat.node_tree
    im = bpy.data.images.new('%s_%s' % (ob.name, kind), BAKE, BAKE, alpha=False, float_buffer=True)
    im.colorspace_settings.name = 'Non-Color'
    node = nt.nodes.new('ShaderNodeTexImage'); node.image = im
    for n in nt.nodes:
        n.select = False
    node.select = True; nt.nodes.active = node
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    surf = out.inputs['Surface'].links[0].from_socket
    gold, fac = find_gold_mix(nt)
    undo = []
    if kind == 'color' and gold is not None:
        # the fabric alone: the stitches are put back by their cover (the 'stitch' pass)
        src = fac.links[0].from_socket; nt.links.remove(fac.links[0]); fac.default_value = 0.0
        undo.append(lambda: nt.links.new(src, fac))
    if kind == 'stitch':
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
        nt.links.new(fac.links[0].from_socket, em.inputs['Color'])
        nt.links.new(em.outputs[0], out.inputs['Surface'])
        undo.append(lambda: (nt.links.new(surf, out.inputs['Surface']), nt.nodes.remove(em)))
    if kind == 'color':
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=True)
    elif kind == 'stitch':
        bpy.ops.object.bake(type='EMIT', use_clear=True)
    else:
        bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', use_clear=True)
    for u in undo:
        u()
    px = np.empty(BAKE * BAKE * 4, np.float32); im.pixels.foreach_get(px)
    nt.nodes.remove(node); bpy.data.images.remove(im)
    return px.reshape(BAKE, BAKE, 4)[..., :3]


def prefilter(mat):
    """Patterns finer than the atlas' texels (the twill's 2.3 mm bands, the knit's 0.7 mm noise, the collar rib's
    0.35 mm, the stitches' 3.4 mm dashes) can't be held by it: sampled they alias into moire. Each is baked as its
    mean, which is what it averages to at the atlas' resolution (the slub's streaks, 2.4 mm across and 3 cm
    long, and everything larger stay)."""
    nt = mat.node_tree
    done = []
    def const(sock, v, what):
        val = nt.nodes.new('ShaderNodeValue'); val.outputs[0].default_value = v
        for l in list(sock.links):
            nt.links.new(val.outputs[0], l.to_socket)
        done.append(what)
    for n in list(nt.nodes):
        if n.type == 'TEX_WAVE' and n.inputs['Scale'].default_value >= 300:
            const(n.outputs['Fac'], 0.5, 'wave %g' % n.inputs['Scale'].default_value)
        elif n.type == 'TEX_NOISE' and n.inputs['Scale'].default_value >= 1000:
            const(n.outputs['Fac'], 0.5, 'noise %g' % n.inputs['Scale'].default_value)
        elif n.type == 'MATH' and n.operation == 'SINE' and n.inputs[0].is_linked:
            src = n.inputs[0].links[0].from_node
            if src.type == 'MATH' and src.operation == 'DIVIDE' and not src.inputs[1].is_linked and src.inputs[1].default_value < 0.001:
                const(n.outputs[0], 0.0, 'sine /%g' % src.inputs[1].default_value)
        elif n.type == 'MATH' and n.operation == 'LESS_THAN' and n.inputs[0].is_linked and n.inputs[0].links[0].from_node.type == 'MATH' \
                and n.inputs[0].links[0].from_node.operation == 'FRACT' and not n.inputs[1].is_linked:
            const(n.outputs[0], n.inputs[1].default_value, 'dashes %g' % n.inputs[1].default_value)
    log(mat.name, 'baked as their means:', ', '.join(done))


def down(x, w):
    """(BAKE, BAKE, c) -> (SIZE, SIZE / 2, c): the mean of each SS x 2SS block, weighted by w (the baked texels)"""
    c = x.shape[2]
    xs = (x * w[..., None]).reshape(SIZE, SS, SIZE // 2, 2 * SS, c).sum((1, 3))
    ws = w.reshape(SIZE, SS, SIZE // 2, 2 * SS).sum((1, 3))
    return xs / np.maximum(ws, 1e-9)[..., None], ws / (2 * SS * SS)


report = dict(K=K, gold=GOLD.tolist(), bake=BAKE)
ATLAS_D = np.full((SIZE, SIZE, 3), K); ATLAS_N = np.zeros((SIZE, SIZE, 3)); ATLAS_N[...] = (0.5, 0.5, 1.0)
for half, (name, key) in enumerate((('TShirt', 'tee'), ('Jeans', 'jeans'))):
    ob = bpy.data.objects[name]
    for m in ob.modifiers:
        if m.type == 'SOLIDIFY':                  # (the two shells share the UVs: only the outer one is baked)
            m.show_render = m.show_viewport = False
    uv = ob.data.uv_layers.active
    log(name, 'uv', uv.name if uv else None, 'material', ob.active_material.name, 'bake', BAKE)
    prefilter(ob.active_material)
    col = bake(ob, 'color')
    used = col.max(2) > 1e-6                      # (where the garment has no faces the bake leaves 0)
    C, cover = down(col, used.astype(np.float64))
    has = cover > 0
    nrm = bake(ob, 'normal') * 2 - 1
    N, _ = down(nrm, used.astype(np.float64))
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-6)
    gold = find_gold_mix(ob.active_material.node_tree)[0] is not None
    if gold:
        st = bake(ob, 'stitch')[..., 0]
        Mst, _ = down(st[..., None], used.astype(np.float64)); Mst = np.clip(Mst[..., 0], 0, 1)
    L = C @ np.array([0.2126, 0.7152, 0.0722])
    wts = cover[has]
    M = float((L[has] * wts).sum() / wts.sum())
    Cmean = (C[has] * wts[:, None]).sum(0) / wts.sum()
    det = np.repeat((K * L / M)[..., None], 3, 2)
    clipped = float((det[has, 0] > 1).mean())
    det = np.clip(det, 0, 1)
    if gold:
        det = det * (1 - Mst[..., None]) + GOLD * Mst[..., None]
    det[~has] = K
    N[~has] = (0, 0, 1)
    h = slice(half * SIZE // 2, (half + 1) * SIZE // 2)
    ATLAS_D[:, h] = det; ATLAS_N[:, h] = N * 0.5 + 0.5
    report[key] = dict(texels=int(has.sum()), mean_lum=round(M, 5), mean_rgb=[round(float(v), 5) for v in Cmean],
                       lum_pct=[round(float(np.percentile(L[has], p)), 4) for p in (1, 50, 99)], clipped=round(clipped, 5),
                       stitch_texels=int((Mst > 0.05).sum()) if gold else 0)
    log(key, report[key])
# the plain corner (Blender's rows go up: the top right is the last rows' last columns)
ATLAS_D[-24:, -24:] = K; ATLAS_N[-24:, -24:] = (0.5, 0.5, 1.0)
save('cloth_detail', to_srgb(ATLAS_D))
save('cloth_normal', ATLAS_N)
json.dump(report, open(os.path.join(OUT, 'cloth_report.json'), 'w'), indent=1)

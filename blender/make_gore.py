"""The wounds' own models: where a limb came off, the end that stays on the body (NAME_stump) and the end of the piece (NAME_part). Each is a torn end a
unit across (the game stretches it to the limb, city/rob/gore.js): a ring of skin and yellow fat, bundles of muscle each pulled out or torn short, broken
bone with its marrow, a few strings of sinew, and a skirt that goes in under the skin, since the skin's edge is ragged.
One picture for all (colour, relief, gloss), reckoned here from the same heights as the mesh.  python blender/make_gore.py [--renders DIR]"""
import bpy, sys, os, math
import numpy as np
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'city', 'assets', 'gore'); os.makedirs(OUT, exist_ok=True)
S = 384; rs = np.random.RandomState(7)
# the kinds: bones (x, y, radius), how many bundles, how deep it is torn
KIND = {'one': ([(0.04, 0.05, 0.235)], 15, 7), 'two': ([(-0.34, 0.02, 0.185), (0.33, 0.10, 0.145)], 13, 11)}
NAMES = {'arm': ('one', 1.0), 'thigh': ('one', .95), 'fore': ('two', 1.0), 'calf': ('two', .9), 'wrist': ('two', .7), 'ankle': ('two', .75)}


def noise(u, v, f, seed):
    """value noise on a lattice, smooth"""
    r = np.random.RandomState(seed); G = r.rand(64, 64); x = (u * f) % 64; y = (v * f) % 64; i = np.floor(x).astype(int) % 64; j = np.floor(y).astype(int) % 64
    a = x - np.floor(x); b = y - np.floor(y); a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); k = (i + 1) % 64; l = (j + 1) % 64
    return (G[i, j] * (1 - a) + G[k, j] * a) * (1 - b) + (G[i, l] * (1 - a) + G[k, l] * a) * b


ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, t: a + (np.asarray(b) - a) * t[..., None]


def field(kind, x, y):
    """height, colour and roughness at a place on the torn end (x, y in -1..1)"""
    bones, n, seed = KIND[kind]; r = np.random.RandomState(seed); c = []
    while len(c) < n:
        p = r.rand(2) * 1.7 - .85
        if np.hypot(*p) < .84 and all(np.hypot(p[0] - q[0], p[1] - q[1]) > .30 for q in c) and all(np.hypot(p[0] - b[0], p[1] - b[1]) > b[2] + .06 for b in bones): c.append(p)
        elif r.rand() < .002: break
    wx = x + .16 * (noise(x + 3, y + 3, 3.1, seed + 1) - .5); wy = y + .16 * (noise(x + 3, y + 3, 3.1, seed + 2) - .5)
    d = np.stack([np.hypot(wx - p[0], wy - p[1]) for p in c]); o = np.argsort(d, 0); d1 = np.take_along_axis(d, o[:1], 0)[0]; d2 = np.take_along_axis(d, o[1:2], 0)[0]; k = o[0]
    gap = ss(0, .10, d2 - d1); H = r.rand(len(c)) * .42 - .16; T = r.rand(len(c)); f1 = noise(x + 2, y + 2, 26, seed + 3); f2 = noise(x + 2, y + 2, 60, seed + 4); f0 = noise(x + 2, y + 2, 5, seed + 5)
    R = np.hypot(x, y); h = H[k] * gap + .16 * gap * np.sqrt(np.clip(1 - (d1 / .34) ** 2, 0, 1)) + (f1 - .5) * .10 * gap + (f0 - .5) * .22 - .10 * (1 - gap) - .10 * R * R
    red = np.stack([.30 + .16 * T[k], .022 + .030 * T[k], .018 + .018 * T[k]], -1) * (.60 + .55 * f1 + .25 * f2)[..., None]
    col = mix(red, [.45, .30, .25], (1 - gap) * .32 * ss(.4, .8, f2)); col = mix(col, [.085, .004, .004], (1 - gap) * .75); col = mix(col, [.075, .003, .003], ss(.55, .8, f0) * .7); rough = .30 + .25 * f2
    fat = ss(.80 + .07 * f0, .86 + .05 * f0, R) * (1 - ss(.945, .965, R)); lump = .5 + .5 * np.sin(np.arctan2(y, x) * 19 + 9 * f0) * np.cos(R * 50)
    col = mix(col, [.56, .33, .12], fat * (.62 + .2 * lump)); col = mix(col, [.30, .03, .02], fat * ss(.45, .7, noise(x + 2, y + 2, 9, seed + 6)) * .8); h += fat * (.05 + .05 * lump)
    sk = ss(.95, .97, R); col = mix(col, [.34, .10, .07], sk * .7)
    for i, b in enumerate(bones):      # the bone's pit: the real bone is its own little tube
        q = np.hypot(x - b[0], y - b[1]) / b[2]; w = 1 - ss(1.0, 1.25, q); h = h * (1 - w) + w * (-.12); col = mix(col, [.16, .008, .007], w * .8); m = (1 - ss(.50, .62, q + .15 * (f1 - .5))); ring = (1 - ss(.92, 1.02, q)) * (1 - m)
        col = mix(col, np.array([.66, .52, .38]), ring * (.70 + .3 * f1)); col = mix(col, [.40, .02, .015], ring * ss(.5, .75, f0) * .55); col = mix(col, [.25, .020, .015], m * .95); rough = rough * (1 - ring) + .42 * ring
    return h, np.clip(col, 0, 1), np.clip(rough, .12, 1)


def picture():
    C = np.zeros((S, S * 2, 3)); N = np.zeros((S, S * 2, 3)); R = np.zeros((S, S * 2)); g = (np.arange(S) + .5) / S * 2 - 1; X, Y = np.meshgrid(g * 1.12, g * 1.12)
    for i, k in enumerate(KIND):
        h, c, r = field(k, X, Y); gx = np.gradient(h, axis=1) * S / 2.24; gy = np.gradient(h, axis=0) * S / 2.24; n = np.stack([-gx * .55, -gy * .55, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
        # (the strip at the foot: the bone's side, scratched and bloody)
        u = np.arange(S) / S; U, W = np.meshgrid(u, np.arange(26) / 26); b = np.array([.64, .50, .36]) * (.72 + .4 * noise(U + 1, W + 1, 30, 50))[..., None]; b = mix(b, [.30, .014, .010], ss(.35, .75, noise(U + 1, W + 1, 7, 51) + .55 * (1 - W))); c[:26] = b; n[:26] = [0, 0, 1]; r[:26] = .4
        C[:, i * S:(i + 1) * S] = c; N[:, i * S:(i + 1) * S] = n * .5 + .5; R[:, i * S:(i + 1) * S] = r
    def im(name, A, cs):
        m = bpy.data.images.new(name, S * 2, S, alpha=False); m.colorspace_settings.name = cs; B = np.ones((S, S * 2, 4), np.float32); B[..., :3] = A; m.pixels.foreach_set(B.ravel()); m.pack(); return m
    srgb = np.where(C < .0031308, C * 12.92, 1.055 * np.maximum(C, 1e-9) ** (1 / 2.4) - .055)
    return im('gore_c', srgb, 'sRGB'), im('gore_n', N, 'Non-Color'), im('gore_r', np.stack([np.ones_like(R), R, np.zeros_like(R)], -1), 'Non-Color')


def material():
    c, n, r = picture(); m = bpy.data.materials.new('gore_end'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']
    def tex(i): q = t.nodes.new('ShaderNodeTexImage'); q.image = i; return q
    t.links.new(tex(c).outputs[0], b.inputs['Base Color']); nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(tex(n).outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], b.inputs['Normal'])
    s = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(tex(r).outputs[0], s.inputs[0]); t.links.new(s.outputs[1], b.inputs['Roughness']); t.links.new(s.outputs[2], b.inputs['Metallic']); return m


def end(name, mat, part):
    kind, amp = NAMES[name]; bones = KIND[kind][0]; r = np.random.RandomState(sum(map(ord, name)) + part); V, F, UV = [], [], []; off = 0 if kind == 'one' else .5; A = 30; RG = [0, .16, .32, .48, .62, .75, .86, .95]
    def add(x, y, z, u=None, v=None): V.append((x, y, z)); UV.append((off + ((x / 1.12 + 1) / 4) if u is None else u, (y / 1.12 + 1) / 2 if v is None else v)); return len(V) - 1
    fl = -1 if part else 1      # (the piece's end faces back at the body: mirrored, and torn the other way: hollow where the stump stands out)
    def H(x, y): h, _, _ = field(kind, np.array([[x]]), np.array([[y]])); return float(h[0, 0]) * amp * (.85 if not part else -.55) * (1 if True else 0)
    rows = []
    for q in RG:
        if q == 0: rows.append([add(0, 0, H(0, 0))]); continue
        rows.append([add(q * math.cos(a), q * math.sin(a), H(q * math.cos(a), q * math.sin(a))) for a in np.arange(A) * 2 * math.pi / A])
    for q, z, t in ((.955, -.16, .90), (.93, -.42, .84), (.90, -.75, .78)):      # the skirt, muscle too
        rows.append([add(q * math.cos(a), q * math.sin(a), z + r.rand() * .04, off + ((t * math.cos(a + z) / 1.12 + 1) / 4), (t * math.sin(a + z) / 1.12 + 1) / 2) for a in np.arange(A) * 2 * math.pi / A])
    for a, b in zip(rows, rows[1:]):
        for i in range(A):
            j = (i + 1) % A
            F.append((a[0], b[i], b[j]) if len(a) == 1 else (a[i], b[i], b[j], a[j]))
    for bx, by, br in bones:      # a broken bone: its wall, the jagged rim, the marrow inside
        B = 14; top = (.34 if not part else .16) * amp; jag = [top * (1 + (.9 if not part else .6) * (r.rand() - .5)) + .10 * amp * math.cos(i * 2 * math.pi / B + br * 9) for i in range(B)]; ang = [i * 2 * math.pi / B for i in range(B)]
        o0 = [add(bx + br * 1.06 * math.cos(a), by + br * 1.06 * math.sin(a), -.32, off + .5 * i / B, .002) for i, a in enumerate(ang)]; o1 = [add(bx + br * math.cos(a), by + br * math.sin(a), jag[i], off + .5 * i / B, .046) for i, a in enumerate(ang)]
        i1 = [add(bx + br * .62 * math.cos(a), by + br * .62 * math.sin(a), jag[i] - .04) for i, a in enumerate(ang)]; m = add(bx, by, top * .45)
        for i in range(B):
            j = (i + 1) % B
            F += [(o0[i], o0[j], o1[j], o1[i]), (o1[i], o1[j], i1[j], i1[i]), (i1[i], i1[j], m)]
    for s in range(5 if not part else 4):      # strings of sinew and skin that hang from it
        a = r.rand() * 6.28; q = .45 + .42 * r.rand(); x, y = q * math.cos(a), q * math.sin(a); l = (.35 + .5 * r.rand()) * amp; w = .05 + .04 * r.rand(); tx, ty = -math.sin(a) * w, math.cos(a) * w; z = H(x, y) - .05; u0, v0 = off + (x / 1.12 + 1) / 4, (y / 1.12 + 1) / 2; P = []
        for k in range(4):
            t = k / 3; c = 1 - t * .85; ox = math.cos(a) * l * t * t * .7; oy = math.sin(a) * l * t * t * .7; zz = z + l * (t - .45 * t * t) + .02; P.append([add(x + ox + tx * c, y + oy + ty * c, zz, u0 + .03 * t, v0), add(x + ox - tx * c, y + oy - ty * c, zz, u0 + .03 * t, v0 + .04), add(x + ox + math.cos(a) * w * .6 * c, y + oy + math.sin(a) * w * .6 * c, zz - .03, u0 + .03 * t, v0 + .02)])
        for a_, b_ in zip(P, P[1:]):
            for i in range(3): j = (i + 1) % 3; F.append((a_[j], a_[i], b_[i], b_[j]))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); ul = me.uv_layers.new(name='UVMap')
    for l in me.loops: ul.data[l.index].uv = UV[l.vertex_index]
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat); o = bpy.data.objects.new(name + ('_part' if part else '_stump'), me); bpy.context.scene.collection.objects.link(o); return o


bpy.ops.wm.read_factory_settings(use_empty=True); mat = material(); OB = [end(n, mat, p) for n in NAMES for p in (0, 1)]
# (z is out of the wound in the game as well: no turning of the axes. The pictures as JPEG, small)
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'caps.glb'), export_format='GLB', export_yup=False, export_image_format='JPEG', export_jpeg_quality=74, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6, export_animations=False)
print('caps', os.path.getsize(os.path.join(OUT, 'caps.glb')) // 1024, 'KB', sum(len(o.data.vertices) for o in OB), 'vertices')
if '--renders' in sys.argv:
    from mathutils import Vector
    D = sys.argv[sys.argv.index('--renders') + 1]; sc = bpy.context.scene
    for i, o in enumerate(OB): o.location = ((i // 2) * 2.5, -(i % 2) * 2.6, 0)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .65, .7, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
    l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = 3; l.rotation_euler = (.7, .4, 0); sc.collection.objects.link(l)
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = 50; c.location = (6.2, -13, 14); c.rotation_euler = (Vector((6.2, -1.3, 0)) - c.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.render.resolution_x, sc.render.resolution_y = 1200, 560; sc.render.filepath = os.path.join(D, 'caps.png'); bpy.ops.render.render(write_still=True)

"""A small mesh builder for the airport's models: the game's metres (x, y up, z), a colour a vertex (sRGB in, linear out), one material a part."""
import bpy, math, numpy as np
def hexc(h):
    if not isinstance(h, str): return np.asarray(h)
    h = h.lstrip('#'); h = h if len(h) == 6 else ''.join(q * 2 for q in h); c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
class MB:
    def __init__(s): s.P = {}                                               # material -> [verts, faces, colours, uvs]
    def part(s, m): return s.P.setdefault(m, [[], [], [], []])
    def face(s, v, c, m='ap', uv=None):
        p = s.part(m); n = len(p[0]); p[0] += [tuple(map(float, q)) for q in v]; p[1].append(tuple(range(n, n + len(v)))); col = hexc(c) if isinstance(c, str) else np.asarray(c); p[2] += [col] * len(v) if col.ndim == 1 else list(col); p[3] += list(uv) if uv is not None else [(0, 0)] * len(v)
    def box(s, a, b, c, m='ap', rot=0, at=(0, 0, 0), ends=True, top=None, shade=.72):       # (from corner a to b, turned by rot about y, moved to at; its underside darker)
        x0, y0, z0 = a; x1, y1, z1 = b; C = hexc(c); T = hexc(top) if top else C; cr, sr = math.cos(rot), math.sin(rot); q = lambda x, y, z: (at[0] + x * cr - z * sr, at[1] + y, at[2] + x * sr + z * cr)
        V = [q(*v) for v in ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1))]
        for f, k in (((4, 7, 6, 5), T), ((0, 1, 2, 3), C * shade * .6), ((3, 2, 6, 7), C), ((1, 0, 4, 5), C * .95), ((2, 1, 5, 6), C * .97), ((0, 3, 7, 4), C * .97)): s.face([V[i] for i in f], k, m)
    def tube(s, P, R, c, n=8, m='ap', cap=True):                                # (through the points P, radii R)
        P = [np.array(p, float) for p in P]; R = R if hasattr(R, '__len__') else [R] * len(P); C = hexc(c) if isinstance(c, str) else c; rows = []; u = None
        for i, p in enumerate(P):
            d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d = d / (np.linalg.norm(d) + 1e-9)
            if u is None: u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))
            u = u - d * (u @ d); u /= np.linalg.norm(u); w = np.cross(d, u); rows.append([p + (u * math.cos(2 * math.pi * k / n) + w * math.sin(2 * math.pi * k / n)) * R[i] for k in range(n)])
        for a, b in zip(rows, rows[1:]):
            for k in range(n): s.face([a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]], C, m)
        if cap: s.face(rows[-1], C, m); s.face(rows[0][::-1], C, m)
    def bar(s, a, b, w, c, m='ap'):                                          # (a thin steel angle: two crossed flats)
        a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d) + 1e-9; u = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u)
        for q in (u, v): q = q * w / 2; s.face([a - q, b - q, b + q, a + q], c, m); s.face([a + q, b + q, b - q, a - q], c, m)
    def prism(s, prof, z0, z1, c, m='ap', at=(0, 0, 0), rot=0, side=None):      # (an outline in x, y pushed along z)
        cr, sr = math.cos(rot), math.sin(rot); q = lambda x, y, z: (at[0] + x * cr - z * sr, at[1] + y, at[2] + x * sr + z * cr); n = len(prof); A = sum(prof[i][0] * prof[(i + 1) % n][1] - prof[(i + 1) % n][0] * prof[i][1] for i in range(n)); prof = prof if A > 0 else prof[::-1]
        s.face([q(x, y, z1) for x, y in prof], side or c, m); s.face([q(x, y, z0) for x, y in prof[::-1]], side or c, m)
        for i in range(n): (x0, y0), (x1, y1) = prof[i], prof[(i + 1) % n]; s.face([q(x0, y0, z0), q(x1, y1, z0), q(x1, y1, z1), q(x0, y0, z1)], c, m)
    def lathe(s, prof, c, n=24, m='ap', at=(0, 0, 0), a0=0, a1=2 * math.pi, uv=None):       # (an outline in r, y turned about the y axis)
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            for k in range(n):
                a, b = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n; V = [(at[0] + r * math.cos(t), at[1] + y, at[2] + r * math.sin(t)) for r, y, t in ((r0, y0, b), (r0, y0, a), (r1, y1, a), (r1, y1, b))]; V = [v for i, v in enumerate(V) if all(np.hypot(np.hypot(v[0] - w[0], v[1] - w[1]), v[2] - w[2]) > 1e-4 for w in V[:i])]
                if len(V) > 2: s.face(V, c, m, None if uv is None else [(0, 0)] * len(V))
    def ob(s, name, mats, smooth=None, ao=0):
        ms = [m for m in s.P if s.P[m][1]]; V, F, C, U, I = [], [], [], [], []
        for i, m in enumerate(ms): v, f, c, u = s.P[m]; n = len(V); V += v; F += [tuple(a + n for a in q) for q in f]; C += c; U += u; I += [i] * len(f)
        me = bpy.data.meshes.new(name); me.from_pydata([(x, -z, y) for x, y, z in V], [], F); me.polygons.foreach_set('material_index', I); col = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); uv = me.uv_layers.new(name='UVMap'); lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv)
        col.data.foreach_set('color', np.c_[np.array(C)[lv], np.ones(len(lv))].astype(np.float32).ravel()); uv.data.foreach_set('uv', np.array(U, np.float32)[lv].ravel())
        for m in ms: me.materials.append(mats[m])
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001)
        if smooth: 
            for f in bm.faces: f.smooth = True
            for e in bm.edges:
                if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(smooth): e.smooth = False
        bm.to_mesh(me); bm.free(); return o
def mat(name, rough=.6, metal=0., alpha=None, tex=None, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'
    if tex is None: nt.links.new(vc.outputs[0], b.inputs['Base Color'])
    else:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = tex; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; nt.links.new(t.outputs[0], mx.inputs[6]); nt.links.new(vc.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
        if alpha: r = nt.nodes.new('ShaderNodeMath'); r.operation = 'GREATER_THAN'; r.inputs[1].default_value = .4; nt.links.new(t.outputs[1], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Alpha'])
    return m
def image(name, a, data=False):
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=a.shape[2] == 4); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; b = np.ones((h, w, 4), np.float32); b[..., :a.shape[2]] = a[::-1] / 255.; im.pixels.foreach_set(b.ravel()); im.pack(); return im
def export(path, obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_materials='EXPORT', export_image_format='WEBP', export_image_quality=86, export_normals=True, export_vertex_color='ACTIVE', export_all_vertex_colors=True)

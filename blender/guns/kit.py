"""The guns' kit: parts from side outlines read off photographs (in the photograph's own pixels, turned to millimetres), cut with real
booleans, polymer parts moulded into one skin, and procedural materials (brushed blued steel, polymer, wood, worn edges) baked to one set
of textures a gun. Axes while building: x to the muzzle, y to the shooter's left, z up, in millimetres, the origin in the fist."""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Matrix, Vector


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MAT.clear()
    bpy.context.scene.unit_settings.scale_length = 0.001


class View:
    """a photograph: pixels a millimetre, the pixel at the origin, and which way the muzzle points in it"""
    def __init__(s, S, px, py, muzzle): s.S, s.px, s.py, s.d = S, px, py, 1 if muzzle == 'right' else -1
    def x(s, u): return s.d * (u - s.px) / s.S
    def z(s, v): return (s.py - v) / s.S
    def pts(s, P): return [(s.x(p[0]), s.z(p[1]), (0 if len(p) < 3 else 300 if p[2] >= 30 else p[2] / s.S)) for p in P]
    def mm(s, d): return d / s.S


def rounded(P, n=5):
    """an outline with each corner (x, z, r) turned at its radius"""
    out = []; N = len(P)
    for i, (x, z, r) in enumerate(P):
        if r <= 0: out.append((x, z)); continue
        a = Vector((P[i - 1][0] - x, P[i - 1][1] - z)); b = Vector((P[(i + 1) % N][0] - x, P[(i + 1) % N][1] - z))
        la, lb = a.length, b.length
        if la < 1e-6 or lb < 1e-6: out.append((x, z)); continue
        a /= la; b /= lb; th = math.acos(max(-1, min(1, a.dot(b))))
        if th > 3.05 or th < 0.05: out.append((x, z)); continue
        t = min(r / math.tan(th / 2), la * 0.49, lb * 0.49); r = t * math.tan(th / 2)
        c = Vector((x, z)) + (a + b).normalized() * (r / math.sin(th / 2)); p0 = Vector((x, z)) + a * t; p1 = Vector((x, z)) + b * t
        a0 = math.atan2(p0.y - c.y, p0.x - c.x); a1 = math.atan2(p1.y - c.y, p1.x - c.x); d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n + 1): out.append((c.x + r * math.cos(a0 + d * k / n), c.y + r * math.sin(a0 + d * k / n)))
    return out


def _ob(name, me):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def _solid(loops, w, r, seg):
    """a flat outline (with holes) given a thickness w about zero, its rims rounded by r"""
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    r = min(r, w / 2 - 1e-3); cu.extrude = w / 2 - r; cu.bevel_depth = r; cu.bevel_resolution = seg; cu.offset = -r
    for L in loops:
        sp = cu.splines.new('POLY'); sp.points.add(len(L) - 1); sp.use_cyclic_u = True
        for p, q in zip(sp.points, L): p.co = (q[0], q[1], 0, 1)
    o = _ob('c', cu); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); return me


def plate(P, w, r=0.6, holes=(), y=0.0, seg=1, n=5):
    """a side outline [(x, z, corner radius)] w thick, its middle at y"""
    me = _solid([rounded(P, n)] + [rounded(h, n) for h in holes], w, r, seg)
    me.transform(Matrix(((1, 0, 0, 0), (0, 0, -1, y), (0, 1, 0, 0), (0, 0, 0, 1)))); return _ob('plate', me)


def bar(Q, x0, x1, r=0.4, seg=1, n=5):
    """a cross-section [(y, z, corner radius)] run from x0 to x1"""
    me = _solid([rounded(Q, n)], abs(x1 - x0), r, seg)
    me.transform(Matrix(((0, 0, 1, (x0 + x1) / 2), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); return _ob('bar', me)


def box(x0, x1, y0, y1, z0, z1, r=0.0):
    return plate([(x0, z0, 0), (x1, z0, 0), (x1, z1, 0), (x0, z1, 0)], abs(y1 - y0), max(r, 0.01), y=(y0 + y1) / 2)


def rect(x0, x1, z0, z1, r=0): return [(x0, z0, r), (x1, z0, r), (x1, z1, r), (x0, z1, r)]


def turn(L, y=0.0, z=0.0, n=32, axis='x', x=0.0):
    """a turned part: [(along, radius)...]; axis x about (y, z); axis y or z about the other two"""
    bm = bmesh.new(); R = []
    for a, r in L: R.append([bm.verts.new((a, max(r, 1e-4) * math.cos(t), max(r, 1e-4) * math.sin(t))) for t in [2 * math.pi * k / n for k in range(n)]])
    for a, b in zip(R, R[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free()
    M = {'x': Matrix.Translation((x, y, z)), 'y': Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'),
         'z': Matrix.Translation((x, y, z)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y')}[axis]
    me.transform(M); return _ob('turn', me)


def slot(x0, x1, z0, z1, y0, y1):
    """a cutter: a slot with round ends, along its longer way"""
    r = min(abs(x1 - x0), abs(z1 - z0)) / 2; return plate(rect(x0, x1, z0, z1, r * 0.999), abs(y1 - y0), 0.01, y=(y0 + y1) / 2)


def copy(o):
    c = o.copy(); c.data = o.data.copy(); bpy.context.scene.collection.objects.link(c); return c


def _apply(o, **kw):
    t = kw.pop('type'); m = o.modifiers.new('m', t)
    for k, v in kw.items(): setattr(m, k, v)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old); return o


def join(L, name='j'):
    bm = bmesh.new(); mats = []
    for o in L:
        ix = {}
        for i, m in enumerate(o.data.materials):
            if m not in mats: mats.append(m)
            ix[i] = mats.index(m)
        me = o.data.copy(); me.transform(o.matrix_basis)
        for p in me.polygons: p.material_index = ix.get(p.material_index, 0)
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    for o in L: bpy.data.objects.remove(o)
    return _ob(name, me)


def _vol(me):
    bm = bmesh.new(); bm.from_mesh(me); v = bm.calc_volume(signed=True); bm.free(); return v


def cut(o, tools):
    """the tools' shapes taken out of o (the cut faces keep o's material); a solver that loses the part, or does nothing, gives way to the next"""
    T = list(tools) if isinstance(tools, (list, tuple)) else [tools]
    for t in T:
        was = _vol(o.data); best = None
        for kw in (dict(solver='MANIFOLD'), dict(solver='EXACT'), dict(solver='EXACT', use_self=True), dict(solver='FLOAT')):
            c = copy(o); _apply(c, type='BOOLEAN', object=t, operation='DIFFERENCE', **kw); v = _vol(c.data)
            if len(c.data.polygons) and was * 0.15 < v < was * 0.99999: best = c; break
            bpy.data.objects.remove(c)
        if best is None: print('!! cut %d of %d took nothing' % (T.index(t), len(T)))
        else: o.data = best.data; bpy.data.objects.remove(best)
        bpy.data.objects.remove(t)
    return o


def mould(L, vox=0.45, smooth=4, tris=6000):
    """one moulded skin over the parts: joins that flow into each other, as plastic leaves the mould"""
    o = join(L) if len(L) > 1 else L[0]; _apply(o, type='REMESH', mode='VOXEL', voxel_size=vox, adaptivity=0.0)
    _apply(o, type='CORRECTIVE_SMOOTH', factor=0.5, iterations=smooth, use_only_smooth=True, rest_source='ORCO') if False else _apply(o, type='SMOOTH', factor=0.5, iterations=smooth)
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > tris: _apply(o, type='DECIMATE', ratio=tris / n)
    o['smooth'] = 1; return o


# ---------------------------------------------------------------- materials: each gives colour, roughness, metalness and a height
MAT = {}


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


def material(name, base, rough, metal, wear=0.0, bare='#8d8f92', brush=0.0, grain=0.0, grain_s=1.6, pattern=None, pat=0.0, zone=None, wood=None, dust=0.25, edge=0.55):
    """base colour, roughness, metalness; wear: how much the edges are rubbed to the bare stuff; brush: fine lines along the part;
    grain: a moulded plastic's skin (mm high, grain_s its size); pattern: 'check' or 'stipple' or 'knurl', pat its height, in the zone
    [(x0, z0, x1, z1), the slant in x a mm of z]; wood: two more colours"""
    if name in MAT: return MAT[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; N.clear(); K = nt.links.new
    def nd(t, **k):
        x = N.new('ShaderNode' + t)
        for a, v in k.items():
            if a[:2] == 'i_': x.inputs[int(a[2:]) if a[2:].isdigit() else a[2:]].default_value = v
            else: setattr(x, a, v)
        return x
    def ma(op, a, b=None, c=None, clamp=False):
        x = nd('Math', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: K(v, x.inputs[i])
        return x.outputs[0]
    def ramp(v, a, b):
        x = nd('MapRange', clamp=True, interpolation_type='SMOOTHSTEP'); K(v, x.inputs[0]); x.inputs[1].default_value = a; x.inputs[2].default_value = b; return x.outputs[0]
    def mix(f, a, b):
        x = nd('Mix', data_type='RGBA'); K(f, x.inputs[0])
        for i, v in ((6, a), (7, b)):
            if isinstance(v, tuple): x.inputs[i].default_value = v
            else: K(v, x.inputs[i])
        return x.outputs[2]
    co = nd('TexCoord').outputs['Object']; sep = nd('SeparateXYZ'); K(co, sep.inputs[0]); X, Y, Z = sep.outputs
    def noise(scale, sx=1, sy=1, sz=1, det=3, ro=0.55):
        mp = nd('Mapping'); mp.inputs['Scale'].default_value = (sx, sy, sz); K(co, mp.inputs[0]); n = nd('TexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det
        n.inputs['Roughness'].default_value = ro; K(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    big = noise(0.03); mid = noise(0.16); fine = noise(0.9, det=4)
    geo = nd('NewGeometry'); bev = nd('Bevel', samples=8); bev.inputs['Radius'].default_value = edge
    wide = nd('Bevel', samples=12); wide.inputs['Radius'].default_value = 1.3
    def conv(b):      # how far the rounded normal is from the face's own: only edges have it
        d = nd('VectorMath', operation='DOT_PRODUCT'); K(b.outputs[0], d.inputs[0]); K(geo.outputs['Normal'], d.inputs[1]); return ma('SUBTRACT', 1, d.outputs['Value'])
    ao = nd('AmbientOcclusion', samples=8, only_local=False); ao.inputs['Distance'].default_value = 3.0; aoi = nd('AmbientOcclusion', samples=8, inside=True); aoi.inputs['Distance'].default_value = 1.6
    ex = ma('MULTIPLY', ma('SUBTRACT', 1, aoi.outputs['AO']), 1.0)      # (0 on a flat, more at an outer edge)
    worn = ma('MULTIPLY', ramp(ma('ADD', conv(wide), ma('MULTIPLY', ma('SUBTRACT', mid, 0.5), 0.10)), 0.02, 0.15), ramp(ma('ADD', ma('MULTIPLY', fine, 0.5), ma('MULTIPLY', big, 0.9)), 0.60, 0.86))
    worn = ma('MULTIPLY', ma('MULTIPLY', worn, ramp(ao.outputs['AO'], 0.35, 0.7)), wear, clamp=True)
    c0 = lin(base); col = mix(ma('MULTIPLY', ramp(big, 0.35, 0.65), 0.35), c0, tuple(min(1, v * 1.5 + 0.004) for v in c0[:3]) + (1,))
    H = None; rgh = ma('ADD', rough, ma('MULTIPLY', ma('SUBTRACT', mid, 0.5), 0.16))
    if wood:
        w = nd('Mapping'); w.inputs['Scale'].default_value = (0.018, 0.26, 0.26); K(co, w.inputs[0]); wn = nd('TexNoise'); wn.inputs['Scale'].default_value = 1.0; wn.inputs['Detail'].default_value = 6; wn.inputs['Distortion'].default_value = 1.6
        K(w.outputs[0], wn.inputs['Vector']); g1 = wn.outputs[0]; rings = ma('ADD', 0.5, ma('MULTIPLY', ma('SINE', ma('MULTIPLY', g1, 46)), 0.5)); pores = noise(1.0, 0.05, 2.2, 2.2, det=2)
        col = mix(ramp(g1, 0.32, 0.7), lin(wood[0]), lin(wood[1])); col = mix(ma('MULTIPLY', rings, 0.22), col, lin(wood[2])); col = mix(ma('MULTIPLY', ramp(pores, 0.58, 0.78), 0.3), col, lin('#1c0d06')); H = ma('MULTIPLY', ramp(pores, 0.5, 0.75), -0.03)
    if brush:
        b = noise(1.0, 0.035, 7.0, 7.0, det=2, ro=0.7); col = mix(ma('MULTIPLY', ramp(b, 0.35, 0.75), brush), col, tuple(min(1, v * 2.3 + 0.01) for v in c0[:3]) + (1,)); rgh = ma('ADD', rgh, ma('MULTIPLY', ma('SUBTRACT', b, 0.5), 0.22 * brush + 0.06)); H = ma('MULTIPLY', b, 0.012)
    sc = ma('MULTIPLY', ramp(noise(1.0, 0.03, 0.9, 1.7, det=1), 0.70, 0.74), ramp(big, 0.5, 0.62))      # a few long scratches
    if wear: worn = ma('MAXIMUM', worn, ma('MULTIPLY', sc, 0.35 * wear))
    if grain:
        v = nd('TexVoronoi', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1 / grain_s; K(co, v.inputs['Vector']); h = ma('MULTIPLY', ma('SUBTRACT', 0.6, v.outputs[0]), grain); H = h if H is None else ma('ADD', H, h)
    if pattern:
        (x0, z0, x1, z1), sl = zone if zone else ((-1e4, -1e4, 1e4, 1e4), 0); xs = ma('SUBTRACT', X, ma('MULTIPLY', Z, sl)); inn = ma('MULTIPLY', ma('MULTIPLY', ramp(xs, x0 - 0.3, x0 + 0.3), ramp(xs, x1 + 0.3, x1 - 0.3)), ma('MULTIPLY', ramp(Z, z0 - 0.3, z0 + 0.3), ramp(Z, z1 + 0.3, z1 - 0.3)))
        if pattern == 'stipple':
            v = nd('TexVoronoi', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.25; K(co, v.inputs['Vector']); h = ramp(v.outputs[0], 0.62, 0.15)
        elif pattern == 'check':
            p = 1.25; f = lambda q: ma('ABSOLUTE', ma('SUBTRACT', ma('FRACT', ma('DIVIDE', q, p)), 0.5)); h = ma('MULTIPLY', ma('MULTIPLY', f(ma('ADD', X, ma('MULTIPLY', Z, 0.55))), f(ma('SUBTRACT', X, ma('MULTIPLY', Z, 0.55)))), 4)
        else:
            p = 1.1; an = ma('MULTIPLY', ma('ARCTAN2', Y, ma('SUBTRACT', Z, zone[2] if zone and len(zone) > 2 else 0)), 12); f = lambda q: ma('ABSOLUTE', ma('SUBTRACT', ma('FRACT', ma('DIVIDE', q, p)), 0.5)); h = ma('MULTIPLY', ma('MULTIPLY', f(ma('ADD', X, an)), f(ma('SUBTRACT', X, an))), 4)
        h = ma('MULTIPLY', ma('MULTIPLY', h, inn), pat); H = h if H is None else ma('ADD', H, h)
    col = mix(worn, col, lin(bare)); rgh = ma('SUBTRACT', rgh, ma('MULTIPLY', worn, 0.12), clamp=True); met = ma('ADD', metal, ma('MULTIPLY', worn, (1 - metal) * (0.0 if bare == 'x' or (metal < 0.3) else 1)), clamp=True)
    dirt = ma('MULTIPLY', ramp(ao.outputs['AO'], 0.75, 0.25), dust); col = mix(dirt, col, lin('#2a2520' if not wood else '#1a0e07')); rgh = ma('ADD', rgh, ma('MULTIPLY', dirt, 0.25), clamp=True)
    nor = bev.outputs[0]
    if H is not None:
        bu = nd('Bump'); bu.inputs['Strength'].default_value = 1.0; bu.inputs['Distance'].default_value = 1.0; K(H, bu.inputs['Height']); K(nor, bu.inputs['Normal']); nor = bu.outputs[0]
    b = nd('BsdfPrincipled'); b.name = 'P'; K(col, b.inputs['Base Color']); K(rgh, b.inputs['Roughness']); K(met, b.inputs['Metallic']); K(nor, b.inputs['Normal'])
    o = nd('OutputMaterial'); o.name = 'OUT'; K(b.outputs[0], o.inputs[0]); em = nd('Emission'); em.name = 'EM'
    m['src'] = [0]; SRC[name] = dict(color=col, rough=rgh, metal=met, ao=None); MAT[name] = m; return m


SRC = {}


def put(o, m):
    """the material on the whole part, and its faces smooth except over real edges"""
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0; p.use_smooth = True
    return o


def finish(o, name, tris=None):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.004); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.003)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.2), verts=bm.verts, edges=bm.edges, delimit={'MATERIAL'})
    bmesh.ops.triangulate(bm, faces=bm.faces)
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(3.2) < math.radians(38)
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free(); me.validate(); o.name = me.name = name; return o


def tri_count(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)


# ---------------------------------------------------------------- uv, bake
def unwrap(parts, size, weight):
    """every part's islands in one atlas, laid out on one joined copy so that none lies on another"""
    for o in parts:
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UVMap')
    cs = [copy(o) for o in parts]; n = [len(o.data.loops) for o in parts]; j = join(cs, 'atlas')
    if not j.data.uv_layers: j.data.uv_layers.new(name='UVMap')
    bpy.ops.object.select_all(action='DESELECT'); j.select_set(True); bpy.context.view_layer.objects.active = j
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.0, area_weight=0.3, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=4.0 / size, shape_method='AABB')
    bpy.ops.object.mode_set(mode='OBJECT'); uv = np.empty(len(j.data.loops) * 2, np.float32); j.data.uv_layers[0].data.foreach_get('uv', uv)
    sc = uv.reshape(-1, 2); print('uv', sc.min(0), sc.max(0), 'filled %.2f' % sum(abs(_area([sc[i] for i in p.loop_indices])) for p in j.data.polygons)); at = 0
    for o, k in zip(parts, n): o.data.uv_layers[0].data.foreach_set('uv', uv[at * 2:(at + k) * 2]); at += k; o.data.update()
    bpy.data.objects.remove(j)


def _area(q): return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))


def _fill(c, m):
    """the texels no island covers take the colour of those around (from coarser and coarser pictures), so that far away nothing dark seeps in"""
    L = [(c * m[..., None], m.astype(np.float32))]
    while L[-1][1].shape[0] > 1:
        a, w = L[-1]; h = lambda q: (q[0::2, 0::2] + q[1::2, 0::2] + q[0::2, 1::2] + q[1::2, 1::2]) / 4
        a = h(a); w = h(w); k = np.maximum(w, 1e-6); f = np.minimum(1, w * 4); L.append((a / k[..., None] * f[..., None], f))
    up = L[-1][0] / max(L[-1][1][0, 0], 1e-6)
    for a, w in L[-2::-1]:
        up = np.repeat(np.repeat(up, 2, 0), 2, 1); up = a + up * (1 - w[..., None])
    return up.astype(np.float32)


def bake(parts, name, size, samples=3, aux=None):
    """colour (with a little of the occlusion), occlusion-roughness-metalness, normal; then one material of the three"""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = False; sc.render.bake.margin = 3; sc.render.bake.margin_type = 'EXTEND'
    sc.world = sc.world or bpy.data.worlds.new('bw'); x = 0
    for o in parts:      # (apart, so that none darkens another: the game moves them)
        co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); xs = co[::3]; o.location.x = x - xs.min(); x += xs.max() - xs.min() + 60
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); got = {}
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; used = {m.name: m for o in parts for m in o.data.materials}
    for m in used.values():
        nt = m.node_tree; a = nt.nodes.new('ShaderNodeAmbientOcclusion'); a.samples = 12; a.inputs['Distance'].default_value = 9; SRC[m.name]['ao'] = a.outputs['AO']
    for ch in ('color', 'rough', 'metal', 'ao', 'normal'):
        im = bpy.data.images.new(name + ch, size, size, alpha=True, float_buffer=True); im.generated_color = (0, 0, 0, 0); im.colorspace_settings.name = 'Non-Color'
        for m in used.values():
            nt = m.node_tree; N = nt.nodes; t = N.get('TGT') or N.new('ShaderNodeTexImage'); t.name = 'TGT'; t.image = im
            for n in N: n.select = False
            t.select = True; N.active = t
            if ch == 'normal': nt.links.new(N['P'].outputs[0], N['OUT'].inputs[0])
            else: nt.links.new(SRC[m.name][ch], N['EM'].inputs[0]); nt.links.new(N['EM'].outputs[0], N['OUT'].inputs[0])
        if ch == 'normal': bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', use_clear=True)
        else: bpy.ops.object.bake(type='EMIT', use_clear=True)
        a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(size, size, 4); got[ch] = _fill(a[..., :3] * 1.0, a[..., 3] > 0.5)
    for o in parts: o.location.x = 0
    c = np.clip(got['color'] * (0.45 + 0.55 * got['ao']), 0, 1); c = np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)
    orm = np.stack([got['ao'][..., 0], np.clip(got['rough'][..., 0], 0.08, 1), got['metal'][..., 0]], -1); out = {}
    for ch, px, cs in (('color', c, 'sRGB'), ('orm', orm, 'Non-Color'), ('normal', got['normal'], 'Non-Color')):
        im = bpy.data.images.new(name + '_' + ch, size, size, alpha=False); im.colorspace_settings.name = cs; a = np.ones((size, size, 4), np.float32); a[..., :3] = px; im.pixels.foreach_set(a.ravel())
        if aux and ch == 'orm': im.scale(aux, aux)
        im.pack(); out[ch] = im
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; K = nt.links.new
    def tex(ch): t = nt.nodes.new('ShaderNodeTexImage'); t.image = out[ch]; return t.outputs[0]
    K(tex('color'), b.inputs['Base Color']); s = nt.nodes.new('ShaderNodeSeparateColor'); K(tex('orm'), s.inputs[0]); K(s.outputs[1], b.inputs['Roughness']); K(s.outputs[2], b.inputs['Metallic'])
    n = nt.nodes.new('ShaderNodeNormalMap'); K(tex('normal'), n.inputs['Color']); K(n.outputs[0], b.inputs['Normal'])
    for o in parts:
        o.data.materials.clear(); o.data.materials.append(m)
        for p in o.data.polygons: p.material_index = 0
    return m


def low(parts, name, tris):
    """the far version: everything in one mesh on the same texture"""
    o = join([copy(p) for p in parts], name); n = tri_count(o)
    if n > tris: _apply(o, type='DECIMATE', ratio=tris / n)
    for p in o.data.polygons: p.use_smooth = True
    o.data.validate(); o.name = o.data.name = name; return o


def export(objs, path):
    """in metres, each part about its own pivot (obj['pivot'], mm)"""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        pv = Vector(o.get('pivot', (0, 0, 0))); o.data.transform(Matrix.Scale(0.001, 4) @ Matrix.Translation(-pv)); o.location = pv * 0.001; o.select_set(True)
        for k in ('pivot', 'smooth'):
            if k in o: del o[k]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_extras=True, export_yup=True, export_materials='EXPORT', export_animations=False,
                              export_image_format='JPEG', export_jpeg_quality=90, export_draco_mesh_compression_enable=False, export_tangents=False)


# ---------------------------------------------------------------- pictures
def studio(ortho, W, H, cam, look, samples=24, exposure=0.0, bg=(1, 1, 1)):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.render.resolution_x = W; sc.render.resolution_y = H
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = exposure
    for o in [o for o in sc.objects if o.type in ('CAMERA', 'LIGHT')]: bpy.data.objects.remove(o)
    c = bpy.data.cameras.new('c'); c.clip_start = 1; c.clip_end = 20000; ob = bpy.data.objects.new('c', c); sc.collection.objects.link(ob); sc.camera = ob
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    else: c.lens = 70
    ob.location = cam; d = Vector(look) - Vector(cam); up = 'Y' if abs(d.normalized().z) < 0.95 else 'X'; ob.rotation_euler = d.to_track_quat('-Z', up).to_euler()
    w = bpy.data.worlds.get('W') or bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; N.clear(); L = w.node_tree.links.new
    lp = N.new('ShaderNodeLightPath'); a = N.new('ShaderNodeBackground'); a.inputs[0].default_value = (0.8, 0.84, 0.9, 1); a.inputs[1].default_value = 0.55
    b = N.new('ShaderNodeBackground'); b.inputs[0].default_value = bg + (1,); mx = N.new('ShaderNodeMixShader'); out = N.new('ShaderNodeOutputWorld')
    L(lp.outputs['Is Camera Ray'], mx.inputs[0]); L(a.outputs[0], mx.inputs[1]); L(b.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    for loc, size, e in (((200, -900, 900), 500, 9e6), ((-500, 900, 700), 500, 6e6), ((900, -300, 300), 260, 2.4e6)):
        l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = e; lo = bpy.data.objects.new('l', l); lo.location = loc; lo.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(lo)


def shot(path): bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)

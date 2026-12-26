"""A kit for the city's things (make_props.py, make_beach.py): shapes built with bmesh, procedural materials, and
everything baked into one shared texture set, so each thing is one draw call in the game.

  Build             a mesh being made: boxes (bevelled), cylinders and cones, lathed profiles, tubes swept along
                    a path with rounded bends, extruded profiles; each part with a material key (MATS)
  bake_and_export   UVs (smart projection, each object's islands packed into its own square of the atlas, sized
                    by its area), then Cycles bakes of the materials into one atlas: colour (with ambient
                    occlusion), roughness, metalness and normals; a single glTF material with them; the .glb

The materials are procedural node trees: paint (powder coat, enamel) with its fine orange peel and its edges worn
to a lighter, rougher shade where they stick out; galvanised and brushed steel; cast iron; wood (its grain along
the object's x); concrete (pores, aggregate); plastics; rubber; reflective sheeting; soil, leaves, bark; fabric.
Colours are linear RGB.
"""
import bpy, bmesh, math, os, json
import numpy as np
from mathutils import Vector, Matrix


def log(*a):
    print('[kit]', *a, flush=True)


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def RX(d):
    return Matrix.Rotation(math.radians(d), 3, 'X')


def RY(d):
    return Matrix.Rotation(math.radians(d), 3, 'Y')


def RZ(d):
    return Matrix.Rotation(math.radians(d), 3, 'Z')


# ---------------------------------------------------------------- shapes
class Build:
    """A mesh being made (Blender axes: x right, y back (the front faces -y), z up), parts with material keys."""
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.keys = []

    def _mi(self, key):
        if key not in self.keys:
            self.keys.append(key)
        return self.keys.index(key)

    def _set(self, faces, key, smooth=True):
        mi = self._mi(key)
        for f in faces:
            if f.is_valid:
                f.material_index = mi; f.smooth = smooth

    def _place(self, vs, at, rot):
        if rot is not None:
            bmesh.ops.rotate(self.bm, verts=vs, cent=(0, 0, 0), matrix=rot)
        bmesh.ops.translate(self.bm, verts=vs, vec=Vector(at))

    def box(self, size, key, at=(0, 0, 0), bevel=0.0, segs=2, rot=None):
        """A box of size (x, y, z), its bottom centre at `at` (before rot about that point: rot turns the box
        about its own bottom centre)."""
        before = set(self.bm.faces)
        vs = bmesh.ops.create_cube(self.bm, size=1.0)['verts']
        bmesh.ops.scale(self.bm, verts=vs, vec=size)
        bmesh.ops.translate(self.bm, verts=vs, vec=(0, 0, size[2] / 2))
        if bevel > 0:
            faces = {f for v in vs for f in v.link_faces}
            edges = list({e for f in faces for e in f.edges})
            bmesh.ops.bevel(self.bm, geom=edges + vs, offset=min(bevel, min(size) * 0.45), segments=segs,
                            affect='EDGES', profile=0.5)
        faces = [f for f in self.bm.faces if f not in before]
        vs = list({v for f in faces for v in f.verts})
        self._place(vs, at, rot)
        self._set(faces, key)
        return vs

    def cyl(self, r1, r2, h, key, at=(0, 0, 0), segs=24, rot=None, caps=True, bevel=0.0):
        """A cylinder or cone along z from `at` (r1 at the bottom, r2 at the top), rounded at its rims by bevel."""
        if bevel > 0 and caps:
            b = min(bevel, h * 0.45, r1 * 0.45, r2 * 0.45)
            prof = [(0, 0), (r1 - b, 0), (r1 - b * 0.3, b * 0.3), (r1, b), (r2, h - b), (r2 - b * 0.3, h - b * 0.3),
                    (r2 - b, h), (0, h)]
            return self.lathe(prof, key, segs, at, rot)
        before = set(self.bm.faces)
        vs = bmesh.ops.create_cone(self.bm, cap_ends=caps, cap_tris=False, segments=segs, radius1=r1, radius2=r2,
                                   depth=h)['verts']
        bmesh.ops.translate(self.bm, verts=vs, vec=(0, 0, h / 2))
        self._place(vs, at, rot)
        self._set([f for f in self.bm.faces if f not in before], key)
        return vs

    def lathe(self, prof, key, segs=32, at=(0, 0, 0), rot=None, smooth=True):
        """Revolve a profile [(r, z), ...] (r = 0 at an end closes it) about z."""
        before = set(self.bm.faces)
        rings = []
        for r, z in prof:
            if r < 1e-6:
                rings.append([self.bm.verts.new((0, 0, z))])
            else:
                rings.append([self.bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z))
                              for i in range(segs)])
        for A, B in zip(rings[:-1], rings[1:]):
            if len(A) == 1 and len(B) == 1:
                continue
            for i in range(segs):
                if len(A) == 1:
                    self.bm.faces.new((A[0], B[i], B[(i + 1) % segs]))
                elif len(B) == 1:
                    self.bm.faces.new((A[i], A[(i + 1) % segs], B[0]))
                else:
                    self.bm.faces.new((A[i], A[(i + 1) % segs], B[(i + 1) % segs], B[i]))
        faces = [f for f in self.bm.faces if f not in before]
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        vs = [v for r in rings for v in r]
        self._place(vs, at, rot)
        self._set(faces, key, smooth)
        return vs

    def tube(self, pts, radius, key, segs=12, closed=False, bend=0.05, caps=True):
        """A round tube along the polyline pts, its corners bent round (radius bend)."""
        P = [Vector(p) for p in pts]
        path = []
        n = len(P)
        for i in range(n):
            if (i == 0 or i == n - 1) and not closed:
                path.append(P[i]); continue
            a, b, c = P[i - 1], P[i], P[(i + 1) % n]
            d1, d2 = (b - a).normalized(), (c - b).normalized()
            r = min(bend, (b - a).length * 0.45, (c - b).length * 0.45)
            if d1.dot(d2) > 0.999:
                path.append(b); continue
            if r < 1e-6: path.append(b); continue      # (no bend: one ring, not six on top of each other)
            p0, p1 = b - d1 * r, b + d2 * r
            for k in range(6):
                t = k / 5
                path.append((p0 * (1 - t) + b * t) * (1 - t) + (b * (1 - t) + p1 * t) * t)
        if closed:
            path.append(path[0])
        rings = []
        up = Vector((0, 0, 1))
        for i, p in enumerate(path):
            d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            ref = up if abs(d.dot(up)) < 0.95 else Vector((1, 0, 0))
            u = d.cross(ref).normalized(); v = d.cross(u).normalized()
            rings.append([self.bm.verts.new(p + (u * math.cos(2 * math.pi * j / segs) + v * math.sin(2 * math.pi * j / segs)) * radius)
                          for j in range(segs)])
        before = set(self.bm.faces)
        for A, B in zip(rings[:-1], rings[1:]):
            for j in range(segs):
                self.bm.faces.new((A[j], A[(j + 1) % segs], B[(j + 1) % segs], B[j]))
        if caps and not closed:
            self.bm.faces.new(rings[0][::-1]); self.bm.faces.new(rings[-1])
        faces = [f for f in self.bm.faces if f not in before]
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        self._set(faces, key)

    def prism(self, poly, depth, key, axis='x', at=(0, 0, 0), rot=None, bevel=0.0):
        """A flat profile poly [(a, b), ...] (in the plane across axis) extruded depth along axis, centred."""
        before = set(self.bm.faces)
        if axis == 'x':
            mk = lambda a, b, t: (t, a, b)
        elif axis == 'y':
            mk = lambda a, b, t: (a, t, b)
        else:
            mk = lambda a, b, t: (a, b, t)
        A = [self.bm.verts.new(mk(a, b, -depth / 2)) for a, b in poly]
        B = [self.bm.verts.new(mk(a, b, depth / 2)) for a, b in poly]
        n = len(poly)
        self.bm.faces.new(A[::-1]); self.bm.faces.new(B)
        for i in range(n):
            self.bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
        faces = [f for f in self.bm.faces if f not in before]
        bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        if bevel > 0:
            edges = list({e for f in faces for e in f.edges})
            bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=2, affect='EDGES', profile=0.5)
            faces = [f for f in self.bm.faces if f not in before]
        vs = list({v for f in faces for v in f.verts})
        self._place(vs, at, rot)
        self._set(faces, key, smooth=False)
        return vs

    def ball(self, r, key, at, sub=3, scale=(1, 1, 1), noise=0.0, seed=0):
        """A sphere (a lumpy one with noise: a shrub's mass)."""
        before = set(self.bm.faces)
        vs = bmesh.ops.create_icosphere(self.bm, subdivisions=sub, radius=r)['verts']
        rng = np.random.default_rng(seed)
        if noise:
            ph = rng.uniform(0, 6.28, 6)
            for v in vs:
                d = v.co.normalized()
                k = (math.sin(d.x * 5 + ph[0]) * math.sin(d.y * 6 + ph[1]) * math.sin(d.z * 5 + ph[2])
                     + 0.5 * math.sin(d.x * 11 + ph[3]) * math.sin(d.y * 13 + ph[4]) * math.sin(d.z * 12 + ph[5]))
                v.co = d * r * (1 + noise * k)
        bmesh.ops.scale(self.bm, verts=vs, vec=scale)
        bmesh.ops.translate(self.bm, verts=vs, vec=Vector(at))
        self._set([f for f in self.bm.faces if f not in before], key)
        return vs

    def done(self, sharp=40.0):
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-6)
        me = bpy.data.meshes.new(self.name); self.bm.to_mesh(me); self.bm.free()
        try:
            me.set_sharp_from_angle(angle=math.radians(sharp))
        except Exception:
            pass
        ob = bpy.data.objects.new(self.name, me); bpy.context.scene.collection.objects.link(ob)
        for k in self.keys:
            me.materials.append(material(k))
        return ob


# ---------------------------------------------------------------- materials
class N:
    """A node tree being written."""
    def __init__(self, mat):
        self.nt = mat.node_tree; self.nt.nodes.clear()
        self.out = self.n('ShaderNodeOutputMaterial')
        self.bsdf = self.n('ShaderNodeBsdfPrincipled')
        self.nt.links.new(self.bsdf.outputs[0], self.out.inputs[0])
        self.co = self.n('ShaderNodeTexCoord').outputs['Object']

    def n(self, t, **kw):
        node = self.nt.nodes.new(t)
        for k, v in kw.items():
            setattr(node, k, v)
        return node

    def link(self, a, b):
        if isinstance(a, (int, float)):
            b.default_value = a
        elif isinstance(a, tuple):
            b.default_value = a if len(a) == 4 else a + (1.0,)
        else:
            self.nt.links.new(a, b)

    def math(self, op, a, b=0.0, clamp=False):
        m = self.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        self.link(a, m.inputs[0]); self.link(b, m.inputs[1])
        return m.outputs[0]

    def mix(self, f, a, b):
        m = self.n('ShaderNodeMix', data_type='RGBA')
        self.link(f, m.inputs[0]); self.link(a, m.inputs[6]); self.link(b, m.inputs[7])
        return m.outputs[2]

    def noise(self, scale, detail=4.0, rough=0.55, vec=None, dist=0.0):
        t = self.n('ShaderNodeTexNoise')
        self.link(vec if vec is not None else self.co, t.inputs['Vector'])
        t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail
        t.inputs['Roughness'].default_value = rough; t.inputs['Distortion'].default_value = dist
        return t.outputs['Fac']

    def voronoi(self, scale, vec=None, out='Distance', feature='F1'):
        t = self.n('ShaderNodeTexVoronoi', feature=feature)
        self.link(vec if vec is not None else self.co, t.inputs['Vector'])
        t.inputs['Scale'].default_value = scale
        return t.outputs[out]

    def wave(self, scale, vec=None, direction='X', distort=4.0, kind='RINGS'):
        t = self.n('ShaderNodeTexWave', wave_type=kind)
        if kind == 'RINGS':
            t.rings_direction = direction
        else:
            t.bands_direction = direction
        self.link(vec if vec is not None else self.co, t.inputs['Vector'])
        t.inputs['Scale'].default_value = scale; t.inputs['Distortion'].default_value = distort
        t.inputs['Detail'].default_value = 3.0
        return t.outputs['Fac']

    def scale_vec(self, s, vec=None):
        m = self.n('ShaderNodeVectorMath', operation='MULTIPLY')
        self.link(vec if vec is not None else self.co, m.inputs[0]); m.inputs[1].default_value = s
        return m.outputs[0]

    def ramp(self, f, lo, hi):
        """f mapped from [lo, hi] to [0, 1], clamped."""
        r = self.n('ShaderNodeMapRange', clamp=True)
        self.link(f, r.inputs['Value']); r.inputs['From Min'].default_value = lo; r.inputs['From Max'].default_value = hi
        return r.outputs['Result']

    def ao(self, dist, inside=False):
        a = self.n('ShaderNodeAmbientOcclusion', inside=inside, samples=6)
        a.inputs['Distance'].default_value = dist
        return a.outputs['AO']

    def bump(self, h, strength, dist=0.002):
        b = self.n('ShaderNodeBump'); self.link(h, b.inputs['Height'])
        b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist
        self.link(b.outputs['Normal'], self.bsdf.inputs['Normal'])

    def set(self, name, v):
        self.link(v, self.bsdf.inputs[name])


MATS = {}
# key: (colour hex, roughness, metal, kind); kinds add their own detail
SPEC = {
    'paint_green': ('#21503a', 0.48, 0.0, 'paint'), 'paint_dkgreen': ('#1b3a2b', 0.5, 0.0, 'paint'),
    'paint_black': ('#1b1c1e', 0.52, 0.0, 'paint'), 'paint_grey': ('#6a7078', 0.5, 0.0, 'paint'),
    'paint_red': ('#b51f1a', 0.36, 0.0, 'paint'), 'paint_blue': ('#1c4d93', 0.4, 0.0, 'paint'),
    'paint_white': ('#e9e8e3', 0.45, 0.0, 'paint'), 'paint_yellow': ('#e2b21e', 0.42, 0.0, 'paint'),
    'paint_orange': ('#e8631a', 0.45, 0.0, 'paint'),
    'galv': ('#a7adb2', 0.4, 0.85, 'galv'), 'steel': ('#c6cacd', 0.26, 1.0, 'brushed'),
    'alu': ('#b9bdc1', 0.36, 1.0, 'brushed'), 'iron': ('#2b2c2e', 0.62, 0.55, 'cast'),
    'chrome': ('#d8dadc', 0.12, 1.0, 'plain'),
    'wood': ('#8b5a33', 0.55, 0.0, 'wood'), 'wood_light': ('#b8875a', 0.6, 0.0, 'wood'),
    'wood_grey': ('#8f857a', 0.72, 0.0, 'wood'),
    'concrete': ('#b8b3a8', 0.92, 0.0, 'concrete'), 'concrete_dark': ('#8d8981', 0.92, 0.0, 'concrete'),
    'terrazzo': ('#d8d3c8', 0.5, 0.0, 'terrazzo'), 'marble': ('#e7e4dd', 0.28, 0.0, 'marble'),
    'plastic_orange': ('#ee5a13', 0.42, 0.0, 'plastic'), 'plastic_white': ('#efefea', 0.4, 0.0, 'plastic'),
    'plastic_red': ('#c51d18', 0.42, 0.0, 'plastic'), 'plastic_green': ('#2a6b3b', 0.45, 0.0, 'plastic'),
    'plastic_grey': ('#575c62', 0.5, 0.0, 'plastic'), 'plastic_blue': ('#2a5ca6', 0.42, 0.0, 'plastic'),
    'plastic_yellow': ('#e9c21c', 0.42, 0.0, 'plastic'), 'plastic_black': ('#1c1d1f', 0.5, 0.0, 'plastic'),
    'plastic_teal': ('#1d8a93', 0.42, 0.0, 'plastic'), 'plastic_dkgreen': ('#244a35', 0.5, 0.0, 'plastic'),
    'rubber': ('#131415', 0.85, 0.0, 'rubber'), 'reflect': ('#eceef0', 0.3, 0.45, 'reflect'),
    'reflect_red': ('#cf1f1a', 0.32, 0.35, 'reflect'),
    'soil': ('#3b2e23', 1.0, 0.0, 'soil'), 'leaf': ('#36612a', 0.7, 0.0, 'leaf'),
    'leaf_olive': ('#56693d', 0.7, 0.0, 'leaf'), 'bark': ('#5b4837', 0.9, 0.0, 'bark'),
    'glass_dark': ('#1b2125', 0.08, 0.0, 'plain'), 'paper': ('#d8d3c3', 0.9, 0.0, 'plain'),
    'rattan': ('#b98d57', 0.75, 0.0, 'weave'), 'rope': ('#d9cdb0', 0.9, 0.0, 'rope'),
    'canvas_white': ('#ecebe4', 0.85, 0.0, 'canvas'), 'canvas_blue': ('#2d6ab0', 0.85, 0.0, 'canvas'),
    'canvas_red': ('#c8322a', 0.85, 0.0, 'canvas'), 'canvas_yellow': ('#e9b92c', 0.85, 0.0, 'canvas'),
    'canvas_green': ('#2f8a5a', 0.85, 0.0, 'canvas'), 'canvas_stripe_blue': ('#2d6ab0', 0.85, 0.0, 'stripes'),
    'canvas_stripe_red': ('#c8322a', 0.85, 0.0, 'stripes'), 'canvas_stripe_orange': ('#e5772a', 0.85, 0.0, 'stripes'),
    'canvas_lines_blue': ('#2d6ab0', 0.85, 0.0, 'stripes_lin'),
    'hull_white': ('#f0f0ec', 0.3, 0.0, 'hull'), 'hull_blue': ('#1f4c85', 0.32, 0.0, 'hull'),
    'hull_red': ('#a8231d', 0.32, 0.0, 'hull'), 'teak': ('#9a6a3e', 0.6, 0.0, 'wood'),
    'antifoul': ('#5a1d16', 0.8, 0.0, 'plain'), 'rock': ('#8e8a82', 0.95, 0.0, 'rock'),
    'rock_dark': ('#5f5c57', 0.95, 0.0, 'rock'), 'sail': ('#f2f1ea', 0.8, 0.0, 'canvas'),
    'buoy_yellow': ('#f0c31c', 0.45, 0.0, 'plastic'), 'buoy_orange': ('#f05a14', 0.45, 0.0, 'plastic'),
    'water_dark': ('#0d2030', 0.2, 0.0, 'plain'), 'emit_warm': ('#fff1d6', 0.3, 0.0, 'plain'),
}


PHOTO_DIRS = [os.path.expanduser('~/.cache/sunset-bay/' + d) for d in ('street', 'dz_shops3', 'doors')]; _PH = {}


def photo(n):
    """a photographed texture (CC0) and its mean colour, linear"""
    if n not in _PH:
        p = next(q for q in (os.path.join(d, n + e) for d in PHOTO_DIRS for e in ('_col.jpg', '.jpg')) if os.path.exists(q)); im = bpy.data.images.load(p)
        a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4)[:, :3]; _PH[n] = (im, tuple(float(v) for v in (np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)).mean(0)))
    return _PH[n]


def material(key):
    if key in MATS:
        return MATS[key]
    hexc, rough, metal, kind = SPEC[key][:4]; opt = SPEC[key][4] if len(SPEC[key]) > 4 else {}
    mt = metal
    m = bpy.data.materials.new('kit_' + key); m.use_nodes = True
    S = N(m); base = srgb(hexc) + (1.0,)
    col, r, h = base, rough, None
    if kind == 'paint':
        peel = S.noise(900.0, 2.0)                                          # (orange peel)
        var = S.noise(6.0, 3.0)
        edge = S.ramp(S.ao(0.012, inside=True), 0.55, 0.85)                 # (1 in the flat, 0 on a sharp ridge)
        cav = S.ramp(S.ao(0.06), 0.5, 1.0)                                  # (0 in the corners)
        col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, edge), 0.55), base, tuple(c * 1.8 + 0.06 for c in base[:3]) + (1,))
        col = S.mix(S.math('MULTIPLY', var, 0.18), col, tuple(c * 0.8 for c in base[:3]) + (1,))
        col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, cav), 0.5), col, (0.05, 0.045, 0.04, 1))
        r = S.math('ADD', rough, S.math('MULTIPLY', S.math('SUBTRACT', 1.0, edge), 0.25))
        h = S.math('MULTIPLY', peel, 0.3)
        S.bump(h, 0.08, 0.001)
    elif kind == 'galv':
        sp = S.voronoi(28.0, out='Color')
        spn = S.n('ShaderNodeRGBToBW'); S.link(sp, spn.inputs[0])
        col = S.mix(S.math('MULTIPLY', spn.outputs[0], 0.35), base, (0.5, 0.52, 0.54, 1))
        cav = S.ramp(S.ao(0.05), 0.5, 1.0)
        col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, cav), 0.5), col, (0.18, 0.17, 0.15, 1))
        r = S.math('ADD', rough, S.math('MULTIPLY', spn.outputs[0], 0.2))
        S.bump(S.noise(300.0, 2.0), 0.05, 0.001)
    elif kind == 'brushed':
        st = S.noise(1.0, 3.0, vec=S.scale_vec((2.0, 2.0, 600.0)))
        col = S.mix(S.math('MULTIPLY', st, 0.25), base, tuple(c * 0.75 for c in base[:3]) + (1,))
        r = S.math('ADD', rough, S.math('MULTIPLY', st, 0.12))
        S.bump(st, 0.05, 0.001)
    elif kind == 'cast':
        n1 = S.noise(140.0, 4.0)
        col = S.mix(S.math('MULTIPLY', S.noise(8.0), 0.4), base, (0.06, 0.05, 0.045, 1))
        edge = S.ramp(S.ao(0.01, inside=True), 0.55, 0.85)
        col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, edge), 0.6), col, (0.25, 0.25, 0.26, 1))
        S.bump(n1, 0.25, 0.002)
    elif kind == 'wood':
        v = S.scale_vec((0.08, 1.0, 1.0))                                   # (the grain along x)
        rings = S.wave(14.0, vec=v, direction='X', distort=6.0)
        grain = S.noise(1.0, 6.0, vec=S.scale_vec((6.0, 220.0, 220.0)))
        col = S.mix(S.math('MULTIPLY', rings, 0.45), base, tuple(c * 0.62 for c in base[:3]) + (1,))
        col = S.mix(S.math('MULTIPLY', grain, 0.3), col, tuple(c * 1.25 for c in base[:3]) + (1,))
        cav = S.ramp(S.ao(0.05), 0.45, 1.0)
        col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, cav), 0.45), col, (0.04, 0.03, 0.02, 1))
        S.bump(S.math('ADD', S.math('MULTIPLY', grain, 0.6), S.math('MULTIPLY', rings, 0.3)), 0.25, 0.002)
    elif kind in ('concrete', 'terrazzo'):
        pores = S.ramp(S.voronoi(180.0), 0.0, 0.12)
        agg = S.voronoi(60.0, out='Color')
        aggb = S.n('ShaderNodeRGBToBW'); S.link(agg, aggb.inputs[0])
        col = S.mix(S.math('MULTIPLY', S.noise(5.0, 4.0), 0.35), base, tuple(c * 0.78 for c in base[:3]) + (1,))
        if kind == 'terrazzo':
            chips = S.math('GREATER_THAN', aggb.outputs[0], 0.72)
            col = S.mix(S.math('MULTIPLY', chips, 0.6), col, (0.25, 0.22, 0.2, 1))
        col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, pores), 0.35), col, (0.15, 0.14, 0.13, 1))
        cav = S.ramp(S.ao(0.08), 0.45, 1.0)
        col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, cav), 0.5), col, (0.08, 0.075, 0.07, 1))
        S.bump(S.math('ADD', S.math('MULTIPLY', pores, 0.5), S.math('MULTIPLY', S.noise(60.0, 4.0), 0.5)), 0.3, 0.003)
    elif kind == 'marble':
        vein = S.wave(3.0, distort=12.0, kind='BANDS')
        col = S.mix(S.math('MULTIPLY', S.ramp(vein, 0.7, 1.0), 0.5), base, (0.45, 0.44, 0.42, 1))
    elif kind == 'plastic':
        var = S.noise(4.0, 3.0)
        cav = S.ramp(S.ao(0.06), 0.45, 1.0)
        col = S.mix(S.math('MULTIPLY', var, 0.12), base, tuple(c * 0.85 for c in base[:3]) + (1,))
        col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, cav), 0.45), col, (0.05, 0.05, 0.05, 1))
        S.bump(S.noise(500.0, 2.0), 0.04, 0.001)
    elif kind == 'rubber':
        S.bump(S.noise(400.0, 3.0), 0.15, 0.001)
        col = S.mix(S.math('MULTIPLY', S.noise(10.0), 0.3), base, (0.05, 0.05, 0.05, 1))
    elif kind == 'reflect':
        hexg = S.ramp(S.voronoi(450.0), 0.0, 0.3)
        col = S.mix(S.math('MULTIPLY', hexg, 0.2), base, tuple(c * 0.8 for c in base[:3]) + (1,))
        S.bump(hexg, 0.1, 0.0005)
    elif kind == 'soil':
        col = S.mix(S.noise(30.0, 6.0), base, (0.09, 0.07, 0.05, 1))
        S.bump(S.noise(80.0, 6.0), 0.6, 0.004)
    elif kind == 'leaf':
        # leaves: small rounded cells, each its own shade, darker between them
        cells = S.voronoi(95.0, out='Color')
        cb = S.n('ShaderNodeRGBToBW'); S.link(cells, cb.inputs[0])
        d = S.ramp(S.voronoi(95.0), 0.0, 0.42)
        col = S.mix(cb.outputs[0], tuple(c * 0.65 for c in base[:3]) + (1,), tuple(min(1.0, c * 1.45) for c in base[:3]) + (1,))
        col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, d), 0.7), col, (0.01, 0.02, 0.008, 1))
        cav = S.ramp(S.ao(0.15), 0.3, 1.0)
        col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, cav), 0.75), col, (0.008, 0.015, 0.006, 1))
        S.bump(d, 0.8, 0.006)
    elif kind == 'bark':
        b = S.noise(1.0, 6.0, vec=S.scale_vec((60.0, 60.0, 8.0)), dist=2.0)
        col = S.mix(b, tuple(c * 0.6 for c in base[:3]) + (1,), base)
        S.bump(b, 0.8, 0.004)
    elif kind == 'weave':
        a = S.n('ShaderNodeTexWave', wave_type='BANDS', bands_direction='X'); S.link(S.co, a.inputs['Vector']); a.inputs['Scale'].default_value = 90.0
        b = S.n('ShaderNodeTexWave', wave_type='BANDS', bands_direction='Y'); S.link(S.co, b.inputs['Vector']); b.inputs['Scale'].default_value = 90.0
        w = S.math('MULTIPLY', a.outputs['Fac'], b.outputs['Fac'])
        col = S.mix(w, tuple(c * 0.6 for c in base[:3]) + (1,), base)
        S.bump(w, 0.6, 0.003)
    elif kind == 'rope':
        tw = S.wave(120.0, direction='Z', kind='BANDS', distort=0.5)
        col = S.mix(S.math('MULTIPLY', tw, 0.3), base, tuple(c * 0.7 for c in base[:3]) + (1,))
        S.bump(tw, 0.5, 0.002)
    elif kind in ('canvas', 'stripes', 'stripes_lin'):
        if kind == 'stripes':
            ang = S.n('ShaderNodeSeparateXYZ'); S.link(S.co, ang.inputs[0])
            # (stripes by the direction round the axis: the umbrella's panels alternate)
            at = S.math('ARCTAN2', ang.outputs[1], ang.outputs[0])
            st = S.math('GREATER_THAN', S.math('FRACT', S.math('MULTIPLY', at, 8.0 / (2 * math.pi))), 0.5)
            col = S.mix(st, base, (0.86, 0.86, 0.83, 1))
        elif kind == 'stripes_lin':
            # (straight stripes along y, 7 cm wide: a deck chair's canvas)
            xyz = S.n('ShaderNodeSeparateXYZ'); S.link(S.co, xyz.inputs[0])
            st = S.math('GREATER_THAN', S.math('FRACT', S.math('DIVIDE', xyz.outputs[0], 0.14)), 0.5)
            col = S.mix(st, base, (0.86, 0.86, 0.83, 1))
        w = S.noise(1.0, 2.0, vec=S.scale_vec((900.0, 900.0, 900.0)))
        col = S.mix(S.math('MULTIPLY', w, 0.12), col, tuple(c * 0.85 for c in (base[:3])) + (1,))
        S.bump(w, 0.15, 0.001)
    elif kind in ('hazard', 'checker'):
        # (hazard: black stripes at 45 degrees, 15 cm, on the yellow (a bumper's warning band); checker: 20 cm black
        # squares (the follow-me car's band))
        xyz = S.n('ShaderNodeSeparateXYZ'); S.link(S.co, xyz.inputs[0])
        if kind == 'hazard':
            t = S.math('ADD', S.math('ADD', xyz.outputs[0], xyz.outputs[1]), xyz.outputs[2])
            st = S.math('GREATER_THAN', S.math('FRACT', S.math('DIVIDE', t, 0.3)), 0.5)
        else:
            f = lambda o: S.math('FLOOR', S.math('DIVIDE', S.math('ADD', o, 0.013), 0.2))
            t = S.math('ADD', S.math('ADD', f(xyz.outputs[0]), f(xyz.outputs[1])), f(xyz.outputs[2]))
            st = S.math('GREATER_THAN', S.math('FRACT', S.math('MULTIPLY', t, 0.5)), 0.25)
        col = S.mix(st, base, (0.05, 0.05, 0.055, 1))
        var = S.noise(6.0, 3.0)
        col = S.mix(S.math('MULTIPLY', var, 0.12), col, (0.3, 0.3, 0.3, 1))
        S.bump(S.noise(900.0, 2.0), 0.08, 0.001)
    elif kind in ('worn', 'rusty'):
        # (a working vehicle's paint: as 'paint', then road grime toward the bottom (its edge ragged), rain streaks
        # down the sides, the edges chipped to dark primer; rougher where dirty)
        peel = S.noise(900.0, 2.0)
        var = S.noise(6.0, 3.0)
        edge = S.ramp(S.ao(0.012, inside=True), 0.55, 0.85)
        cav = S.ramp(S.ao(0.06), 0.5, 1.0)
        col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, edge), 0.55), base, tuple(c * 1.8 + 0.06 for c in base[:3]) + (1,))
        col = S.mix(S.math('MULTIPLY', var, 0.18), col, tuple(c * 0.8 for c in base[:3]) + (1,))
        col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, cav), 0.5), col, (0.05, 0.045, 0.04, 1))
        xyz = S.n('ShaderNodeSeparateXYZ'); S.link(S.co, xyz.inputs[0])
        zn = S.math('ADD', xyz.outputs[2], S.math('MULTIPLY', S.noise(3.5, 4.0), 0.45))
        dirt = S.math('MULTIPLY', S.math('SUBTRACT', 1.0, S.ramp(zn, 0.35, 1.25)), 0.62)
        streak = S.math('MULTIPLY', S.math('GREATER_THAN', S.noise(1.0, 3.0, vec=S.scale_vec((26.0, 26.0, 1.2))), 0.6), 0.22)
        dirt = S.math('ADD', dirt, streak, clamp=True)
        col = S.mix(dirt, col, (0.15, 0.125, 0.095, 1))
        chip = S.math('MULTIPLY', S.math('SUBTRACT', 1.0, edge), S.math('GREATER_THAN', S.noise(45.0, 3.0), 0.58))
        col = S.mix(chip, col, (0.11, 0.11, 0.115, 1))
        if kind == 'rusty':
            # (a street's old paint: flaked off in patches down to rust, more by the ground and on the edges, runs below)
            low = S.math('MULTIPLY', S.math('SUBTRACT', 1.0, S.ramp(xyz.outputs[2], 0.0, 0.7)), 0.13)
            pa = S.math('ADD', S.math('ADD', S.noise(7.0, 6.0, rough=0.7), low), S.math('MULTIPLY', S.math('SUBTRACT', 1.0, edge), 0.10))
            ru = S.ramp(pa, 0.635, 0.665); halo = S.ramp(pa, 0.58, 0.66)
            col = S.mix(S.math('MULTIPLY', halo, 0.45), col, (0.20, 0.10, 0.045, 1))
            col = S.mix(ru, col, S.mix(S.noise(40.0, 4.0), (0.10, 0.032, 0.012, 1), (0.30, 0.115, 0.035, 1)))
            dirt = S.math('ADD', dirt, ru, clamp=True)
        r = S.math('ADD', S.math('ADD', rough, S.math('MULTIPLY', S.math('SUBTRACT', 1.0, edge), 0.25)), S.math('MULTIPLY', dirt, 0.35))
        S.bump(S.math('ADD', S.math('MULTIPLY', peel, 0.3), S.math('MULTIPLY', dirt, 0.4)), 0.08, 0.001)
    elif kind == 'photo':
        # (a photographed surface, box-projected: opt tex (its file's name in PHOTO_DIR, without _col.jpg), size (m across),
        # mode 'tint' (its light and dark on the key's own colour) or 'raw' (its own colours, brought to the key's), k (how
        # much of it), bump, along ('x': the grain runs along x), rust, grime (0-1: by the ground, in streaks, in the corners))
        im, mean = photo(opt['tex']); q = S.n('ShaderNodeCombineXYZ'); x3 = S.n('ShaderNodeSeparateXYZ'); S.link(S.co, x3.inputs[0])
        for i, j in enumerate({'x': (1, 2, 0), 'y': (2, 0, 1)}.get(opt.get('along'), (0, 1, 2))): S.link(S.math('DIVIDE', x3.outputs[j], opt.get('size', 1.0)), q.inputs[i])
        def tex(im, k=1.0):
            t = S.n('ShaderNodeTexImage', projection='BOX', projection_blend=0.3); t.image = im
            v = q.outputs[0]
            if k != 1.0: sc_ = S.n('ShaderNodeVectorMath', operation='SCALE'); S.link(v, sc_.inputs[0]); sc_.inputs['Scale'].default_value = k; v = sc_.outputs[0]
            S.link(v, t.inputs['Vector']); return t.outputs['Color']
        def bw(c): b_ = S.n('ShaderNodeRGBToBW'); S.link(c, b_.inputs[0]); return b_.outputs[0]
        ph = tex(im); lum = bw(ph); ml = 0.2126 * mean[0] + 0.7152 * mean[1] + 0.0722 * mean[2]; K_ = opt.get('k', 1.0)
        rel = S.math('ADD', 1.0 - K_, S.math('MULTIPLY', S.math('DIVIDE', lum, ml), K_)) if opt.get('mode', 'tint') == 'tint' else None
        if rel is not None:
            v = S.n('ShaderNodeVectorMath', operation='SCALE'); v.inputs[0].default_value = base[:3]; S.link(rel, v.inputs['Scale']); col = v.outputs[0]
        else:
            v = S.n('ShaderNodeVectorMath', operation='MULTIPLY'); S.link(ph, v.inputs[0]); v.inputs[1].default_value = tuple(min(3.0, b_ / max(m_, 1e-3)) for b_, m_ in zip(base[:3], mean)); col = v.outputs[0]
        if opt.get('pat'):                                                  # (a coat's darker bands: a tabby)
            col = S.mix(S.math('MULTIPLY', S.ramp(S.wave(opt['pat'], distort=5.0, kind='BANDS'), 0.45, 0.7), 0.6), col, tuple(c * 0.35 for c in base[:3]) + (1,))
        edge = S.ramp(S.ao(0.012, inside=True), 0.55, 0.85); cav = S.ramp(S.ao(0.05), 0.45, 1.0)
        r = S.math('ADD', rough, S.math('MULTIPLY', S.math('SUBTRACT', S.math('DIVIDE', lum, ml), 1.0), -0.12), clamp=True)
        g_ = opt.get('grime', 0.4); ru_ = opt.get('rust', 0.0); z_ = x3.outputs[2]
        if ru_:
            ri, rm = photo('rusty_metal_02'); rc = tex(ri, opt.get('size', 1.0) / opt.get('rsize', 0.55)); sp = S.n('ShaderNodeSeparateColor'); S.link(rc, sp.inputs[0])
            sat = S.math('SUBTRACT', sp.outputs[0], sp.outputs[2]); low = S.math('SUBTRACT', 1.0, S.ramp(z_, 0.0, 0.75)); patch = S.ramp(S.noise(3.2, 3.0), 0.42, 0.66)
            f = S.math('ADD', S.math('ADD', sat, S.math('MULTIPLY', low, 0.16)), S.math('ADD', S.math('MULTIPLY', S.math('SUBTRACT', 1.0, edge), 0.22), S.math('MULTIPLY', patch, 0.16)))
            t0 = 0.78 - 0.42 * ru_; mk = S.ramp(f, t0, t0 + 0.05); halo = S.ramp(f, t0 - 0.16, t0 + 0.03)
            col = S.mix(S.math('MULTIPLY', halo, 0.38), col, (0.23, 0.115, 0.05, 1))
            dk = S.n('ShaderNodeVectorMath', operation='SCALE'); S.link(rc, dk.inputs[0]); dk.inputs['Scale'].default_value = 0.42; col = S.mix(mk, col, dk.outputs[0])
            r = S.mix(mk, r, 0.95) if False else S.math('ADD', r, S.math('MULTIPLY', mk, 0.4), clamp=True); mt = S.math('MULTIPLY', metal, S.math('SUBTRACT', 1.0, mk)); S.set('Metallic', mt)
            lum = S.math('SUBTRACT', lum, S.math('MULTIPLY', mk, 0.12))
        if g_:
            di, dm = photo('dirty_concrete'); dl = S.math('SUBTRACT', 1.0, S.ramp(bw(tex(di, opt.get('size', 1.0) / 1.3)), 0.12, 0.42))
            low = S.math('SUBTRACT', 1.0, S.ramp(S.math('ADD', z_, S.math('MULTIPLY', S.noise(4.0, 4.0), 0.4)), 0.22, 1.0))
            st = S.math('MULTIPLY', S.ramp(S.noise(1.0, 4.0, vec=S.scale_vec((22.0, 22.0, 1.1))), 0.55, 0.72), 0.35)
            d_ = S.math('MULTIPLY', S.math('ADD', S.math('ADD', S.math('MULTIPLY', dl, 0.55), S.math('MULTIPLY', low, 0.55)), S.math('ADD', st, S.math('MULTIPLY', S.math('SUBTRACT', 1.0, cav), 0.5))), g_, clamp=True)
            col = S.mix(d_, col, (0.085, 0.072, 0.056, 1)); r = S.math('ADD', r, S.math('MULTIPLY', d_, 0.3), clamp=True)
        S.bump(lum, opt.get('bump', 0.3), opt.get('depth', 0.004))
    elif kind == 'diamond':
        # (tread plate: raised lozenges 3.5 cm apart in a herringbone, on worn steel)
        xyz = S.n('ShaderNodeSeparateXYZ'); S.link(S.co, xyz.inputs[0])
        hor = S.math('ADD', xyz.outputs[0], xyz.outputs[1])
        u = S.math('DIVIDE', S.math('ADD', hor, xyz.outputs[2]), 0.035)
        v = S.math('DIVIDE', S.math('SUBTRACT', S.math('SUBTRACT', xyz.outputs[0], xyz.outputs[1]), xyz.outputs[2]), 0.035)
        tri = lambda q: S.math('SUBTRACT', 1.0, S.math('ABSOLUTE', S.math('SUBTRACT', S.math('MULTIPLY', S.math('FRACT', q), 2.0), 1.0)))
        alt = S.math('GREATER_THAN', S.math('FRACT', S.math('MULTIPLY', S.math('FLOOR', u), 0.5)), 0.25)
        lu = S.mix(alt, tri(S.math('MULTIPLY', v, 0.33)), tri(S.math('ADD', S.math('MULTIPLY', v, 0.33), 0.5)))
        bar = S.math('MULTIPLY', S.math('GREATER_THAN', tri(u), 0.55), S.math('GREATER_THAN', lu, 0.35))
        var = S.noise(8.0, 4.0)
        col = S.mix(S.math('MULTIPLY', bar, 0.35), base, tuple(min(1.0, c * 1.35) for c in base[:3]) + (1,))
        col = S.mix(S.math('MULTIPLY', var, 0.35), col, (0.2, 0.19, 0.17, 1))
        r = S.math('SUBTRACT', rough, S.math('MULTIPLY', bar, 0.2))
        S.bump(bar, 0.5, 0.002)
    elif kind == 'chevron':
        # (rear-end chevrons: red and white reflective stripes at 45 degrees, 10 cm)
        xyz = S.n('ShaderNodeSeparateXYZ'); S.link(S.co, xyz.inputs[0])
        t = S.math('ADD', S.math('ADD', xyz.outputs[0], xyz.outputs[1]), S.math('ABSOLUTE', xyz.outputs[2]))
        st = S.math('GREATER_THAN', S.math('FRACT', S.math('DIVIDE', t, 0.2)), 0.5)
        col = S.mix(st, base, (0.9, 0.9, 0.88, 1))
        col = S.mix(S.math('MULTIPLY', S.noise(6.0, 3.0), 0.1), col, (0.3, 0.3, 0.3, 1))
    elif kind == 'hull':
        cav = S.ramp(S.ao(0.08), 0.45, 1.0)
        col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, cav), 0.4), base, (0.08, 0.08, 0.08, 1))
    elif kind == 'rock':
        n1 = S.noise(3.0, 6.0, dist=1.5)
        col = S.mix(n1, tuple(c * 0.6 for c in base[:3]) + (1,), tuple(min(1.0, c * 1.25) for c in base[:3]) + (1,))
        lich = S.math('GREATER_THAN', S.noise(9.0, 4.0), 0.62)
        col = S.mix(S.math('MULTIPLY', lich, 0.35), col, (0.3, 0.29, 0.22, 1))
        cav = S.ramp(S.ao(0.25), 0.3, 1.0)
        col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, cav), 0.6), col, (0.04, 0.04, 0.035, 1))
        S.bump(S.math('ADD', n1, S.math('MULTIPLY', S.noise(40.0, 6.0), 0.4)), 0.9, 0.02)
    S.set('Base Color', col); S.set('Roughness', r); S.set('Metallic', metal)
    m['kit'] = dict(metal=metal)
    MATS[key] = m
    return m


# ---------------------------------------------------------------- uv, bake, export
def uv_pack(objects, size, margin_px=10):
    """Smart-project each object's UVs, then put its islands into its own square of the atlas (shelves, a square's
    side by the object's area, so the texel size is about the same on every thing)."""
    areas = []
    for ob in objects:
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.012, area_weight=0.0, correct_aspect=True,
                                 scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
        A = sum(p.area for p in ob.data.polygons)
        areas.append(max(A, 1e-6))
    # (a huge thing seen only from afar, a ship or a breakwater, gets no more than a small one's share)
    sides = np.clip(np.sqrt(np.array(areas)), 0.25, 3.5) * np.array([ob.get('texel', 1.0) for ob in objects])
    # fill the atlas: try scales until the shelves fit
    m = margin_px / size
    lo, hi = 0.0, 5.0; best = None
    for _ in range(40):
        s = (lo + hi) / 2
        x = y = row = 0.0; ok = True; spots = []
        for k in np.argsort(-sides):
            w = sides[k] * s
            if x + w > 1.0:
                x = 0.0; y += row + m; row = 0.0
            if y + w > 1.0 or w > 1.0:
                ok = False; break
            spots.append((k, x, y, w)); x += w + m; row = max(row, w)
        if ok:
            lo = s; best = spots
        else:
            hi = s
    for k, x, y, w in best:
        ob = objects[k]; uv = ob.data.uv_layers.active.data
        a = np.empty(len(uv) * 2); uv.foreach_get('uv', a); a = a.reshape(-1, 2)
        a0, a1 = a.min(0), a.max(0); span = max((a1 - a0).max(), 1e-6)
        a = (a - a0) / span * (w - m * 0.5) + np.array([x, y]) + m * 0.25
        uv.foreach_set('uv', a.ravel())
    assert best is not None, 'the atlas could not be packed'
    texel = 1.0 / (lo * size)          # metres per texel (on a unit-area-per-side scale)
    return texel


def _bake_pass(objects, img, kind):
    for ob in objects:
        for m in ob.data.materials:
            nt = m.node_tree
            node = nt.nodes.get('bake_target') or nt.nodes.new('ShaderNodeTexImage')
            node.name = 'bake_target'; node.image = img
            for n in nt.nodes:
                n.select = False
            node.select = True; nt.nodes.active = node
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    if kind == 'color':
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, use_clear=True)
    elif kind == 'rough':
        bpy.ops.object.bake(type='ROUGHNESS', use_clear=True)
    elif kind == 'normal':
        bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', use_clear=True)
    elif kind == 'ao':
        bpy.ops.object.bake(type='AO', use_clear=True)
    elif kind == 'metal':                         # (through the emission: metalness has no bake of its own)
        saved = []
        for ob in objects:
            for m in ob.data.materials:
                nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
                em = nt.nodes.new('ShaderNodeEmission'); v = m.get('kit', {}).get('metal', 0.0)
                em.inputs['Color'].default_value = (v, v, v, 1); em.inputs['Strength'].default_value = 1.0
                old = out.inputs[0].links[0].from_socket if out.inputs[0].links else None
                nt.links.new(em.outputs[0], out.inputs[0]); saved.append((nt, out, old, em))
        bpy.ops.object.bake(type='EMIT', use_clear=True)
        for nt, out, old, em in saved:
            if old is not None:
                nt.links.new(old, out.inputs[0])
            nt.nodes.remove(em)


def _pixels(img):
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)


def _to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def bake_and_export(objects, out_glb, size=2048, name='Props', samples=24, texdir=None, extras=None, aux=None):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.render.bake.margin = 6; sc.render.bake.margin_type = 'EXTEND'
    w = bpy.data.worlds.new('kitW'); sc.world = w
    texel = uv_pack(objects, size)
    log('atlas %d: about %.1f mm a texel' % (size, texel * 1000))
    imgs = {}
    # (the objects apart while baking, so that none shades another's occlusion: they all stand at the origin)
    home = [ob.location.copy() for ob in objects]
    x = 0.0
    for ob in objects:
        xs = [v.co.x for v in ob.data.vertices] or [0.0]
        ob.location.x = x - min(xs); x += max(xs) - min(xs) + 8.0
    bpy.context.view_layer.update()
    for kind in ('color', 'rough', 'metal', 'normal', 'ao'):
        im = bpy.data.images.new('%s_%s' % (name, kind), size, size, alpha=False, float_buffer=True)
        im.colorspace_settings.name = 'Non-Color'
        sc.cycles.samples = {'ao': samples, 'color': max(4, samples // 4)}.get(kind, 2)
        _bake_pass(objects, im, kind)
        imgs[kind] = _pixels(im)
        log('baked', kind)
    for ob, h in zip(objects, home):
        ob.location = h
    bpy.context.view_layer.update()
    col = imgs['color'][..., :3] * (0.35 + 0.65 * imgs['ao'][..., :1])           # (the occlusion into the colour)
    mr = np.ones((size, size, 4), np.float32)
    mr[..., 0] = imgs['ao'][..., 0]; mr[..., 1] = imgs['rough'][..., 0]; mr[..., 2] = imgs['metal'][..., 0]
    out_imgs = {}
    for kind, px, cs in (('color', col, 'sRGB'), ('mr', mr[..., :3], 'Non-Color'), ('normal', imgs['normal'][..., :3], 'Non-Color')):
        im = bpy.data.images.new('%s_%s_out' % (name, kind), size, size, alpha=False)
        im.colorspace_settings.name = cs
        a = np.ones((size, size, 4), np.float32); a[..., :3] = _to_srgb(px) if cs == 'sRGB' else px
        im.pixels.foreach_set(a.ravel())
        if aux and kind != 'color': im.scale(aux, aux)
        im.pack()
        out_imgs[kind] = im
        if texdir:
            os.makedirs(texdir, exist_ok=True)
            im.filepath_raw = os.path.join(texdir, '%s_%s.png' % (name, kind)); im.file_format = 'PNG'; im.save()
    # the one material
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexImage'); tc.image = out_imgs['color']
    nt.links.new(tc.outputs['Color'], b.inputs['Base Color'])
    tm = nt.nodes.new('ShaderNodeTexImage'); tm.image = out_imgs['mr']
    sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tm.outputs['Color'], sep.inputs['Color'])
    nt.links.new(sep.outputs['Green'], b.inputs['Roughness']); nt.links.new(sep.outputs['Blue'], b.inputs['Metallic'])
    tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = out_imgs['normal']
    nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    for ob in objects:
        ob.data.materials.clear(); ob.data.materials.append(m)
        for p in ob.data.polygons:
            p.material_index = 0
    report = {}
    for ob in objects:
        me = ob.data; me.calc_loop_triangles()
        co = np.array([v.co[:] for v in me.vertices]); lo_, hi_ = co.min(0), co.max(0)
        report[ob.name] = dict(triangles=len(me.loop_triangles), size=[round(float(v), 3) for v in hi_ - lo_],
                               **{k: v for k, v in ob.items() if k not in ('_RNA_UI',) and isinstance(v, (int, float, str))})
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objects:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=out_glb, export_format='GLB', use_selection=True, export_extras=True,
                              export_yup=True, export_apply=True, export_materials='EXPORT', export_animations=False,
                              export_image_format='JPEG', export_jpeg_quality=88, export_draco_mesh_compression_enable=False)
    if extras:
        report['_extras'] = extras
    json.dump(report, open(out_glb.replace('.glb', '_report.json'), 'w'), indent=1)
    log('wrote', out_glb, os.path.getsize(out_glb), 'bytes')
    return report

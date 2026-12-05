"""Helpers for card trees (blender/make_trees.py): textures painted with numpy (tileable noise, leaves stamped on a
transparent ground) and geometry built with bmesh (limbs as tapered rings, leaf cards with their normals turned out
from the crown's middle, so a crown of flat cards shades like one rounded mass of leaves).
"""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Quaternion


def to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def srgb(h):
    """'#rrggbb' -> linear rgb"""
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return np.array([x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c])


def value_noise(n, cells, seed):
    """tileable value noise on an n x n grid with a cells x cells lattice, 0..1"""
    rng = np.random.default_rng(seed)
    g = rng.random((cells, cells))
    x = np.arange(n) / n * cells
    i0 = np.floor(x).astype(int); f = x - i0; f = f * f * (3 - 2 * f)
    i1 = (i0 + 1) % cells; i0 %= cells
    a = g[np.ix_(i0, i0)]; b = g[np.ix_(i0, i1)]; c = g[np.ix_(i1, i0)]; d = g[np.ix_(i1, i1)]
    fy, fx = f[:, None], f[None, :]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(n, seed, octaves=((4, 0.5), (8, 0.25), (16, 0.15), (32, 0.1))):
    return sum(w * value_noise(n, c, seed + k) for k, (c, w) in enumerate(octaves))


def image(name, rgba, alpha=False, colorspace='sRGB'):
    h, w = rgba.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=alpha)
    im.colorspace_settings.name = colorspace
    px = np.ones((h, w, 4), np.float32); px[..., :rgba.shape[2]] = rgba
    im.pixels.foreach_set(px[::-1].ravel())                      # (Blender's rows go up)
    im.pack()
    return im


class Canvas:
    """a square RGBA canvas in linear colour; things are stamped into it (each only over its own bounding box)"""

    def __init__(self, n):
        self.n = n
        self.col = np.zeros((n, n, 3)); self.a = np.zeros((n, n))

    def _box(self, cx, cy, r):
        n = self.n
        x0, x1 = max(0, int(cx - r - 1)), min(n, int(cx + r + 2))
        y0, y1 = max(0, int(cy - r - 1)), min(n, int(cy + r + 2))
        if x0 >= x1 or y0 >= y1:
            return None
        yy, xx = np.meshgrid(np.arange(y0, y1) + 0.5, np.arange(x0, x1) + 0.5, indexing='ij')
        return x0, x1, y0, y1, xx, yy

    def leaf(self, cx, cy, L, W, ang, shade, tip=0.0, rib=True):
        """a leaf: an ellipse (half length L, half width W) along ang, pointed toward +L by tip (0..1), rounded
        across (lighter along its middle), a lighter midrib"""
        b = self._box(cx, cy, L)
        if b is None:
            return
        x0, x1, y0, y1, xx, yy = b
        dx, dy = xx - cx, yy - cy
        p = (dx * math.cos(ang) + dy * math.sin(ang)) / L
        q = (-dx * math.sin(ang) + dy * math.cos(ang)) / W
        q2 = q / np.maximum(0.05, 1 - tip * np.clip(p, 0, 1))      # (narrowing toward the tip)
        inside = p * p + q2 * q2 < 1.0
        if not inside.any():
            return
        lit = 0.82 + 0.18 * (1 - np.abs(np.clip(q2, -1, 1)))
        c = shade[None, None, :] * lit[..., None]
        if rib:
            c = np.where((np.abs(q2) < 0.1)[..., None], c * 1.12, c)
        sl = (slice(y0, y1), slice(x0, x1))
        self.col[sl] = np.where(inside[..., None], c, self.col[sl])
        self.a[sl] = np.maximum(self.a[sl], inside * 1.0)

    def line(self, ax, ay, bx, by, w, shade, w1=None):
        """a stroke from a to b, w wide at a (w1 at b)"""
        w1 = w if w1 is None else w1
        cx, cy = (ax + bx) / 2, (ay + by) / 2
        r = math.hypot(bx - ax, by - ay) / 2 + max(w, w1)
        b = self._box(cx, cy, r)
        if b is None:
            return
        x0, x1, y0, y1, xx, yy = b
        ex, ey = bx - ax, by - ay; L2 = max(1e-6, ex * ex + ey * ey)
        t = np.clip(((xx - ax) * ex + (yy - ay) * ey) / L2, 0, 1)
        d = np.hypot(xx - ax - ex * t, yy - ay - ey * t)
        inside = d < (w + (w1 - w) * t) / 2
        if not inside.any():
            return
        sl = (slice(y0, y1), slice(x0, x1))
        self.col[sl] = np.where(inside[..., None], shade[None, None, :], self.col[sl])
        self.a[sl] = np.maximum(self.a[sl], inside * 1.0)

    def disc(self, cx, cy, r, shade):
        b = self._box(cx, cy, r)
        if b is None:
            return
        x0, x1, y0, y1, xx, yy = b
        d = np.hypot(xx - cx, yy - cy) / r
        inside = d < 1
        sl = (slice(y0, y1), slice(x0, x1))
        c = shade[None, None, :] * (0.85 + 0.15 * (1 - d))[..., None]
        self.col[sl] = np.where(inside[..., None], c, self.col[sl])
        self.a[sl] = np.maximum(self.a[sl], inside * 1.0)

    def rgba(self):
        # (the leaves' colour bled out under the transparent ground, so filtering at the cut-out's edge stays green)
        col = self.col.copy(); a = self.a
        filled = a > 0.5
        if filled.any():
            mean = col[filled].mean(0)
            col[~filled] = mean
        return np.concatenate([to_srgb(col), a[..., None]], -1)


def mix(a, b, t):
    return a * (1 - t) + b * t


class Tree:
    """one tree's mesh: material 0 the bark, 1 the leaves"""

    def __init__(self, name, seg):
        self.name, self.seg = name, seg
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new('UVMap')
        self.leaf_faces = []          # (face, crown centre, crown radii)

    def limb(self, a, b, r0, r1, v0=0.0):
        """a tapered tube from a to b (radii r0 .. r1), the bark's texture round it once and up it in its own
        circumferences"""
        bm, seg, uv = self.bm, self.seg, self.uv
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized(); q = d.to_track_quat('Z', 'Y')
        L = (b - a).length; circ = 2 * math.pi * max(r0, 0.02)
        ra = [bm.verts.new(a + q @ Vector((r0 * math.cos(2 * math.pi * k / seg), r0 * math.sin(2 * math.pi * k / seg), 0))) for k in range(seg)]
        rb = [bm.verts.new(b + q @ Vector((r1 * math.cos(2 * math.pi * k / seg), r1 * math.sin(2 * math.pi * k / seg), 0))) for k in range(seg)]
        v1 = v0 + L / circ
        for k in range(seg):
            k1 = (k + 1) % seg
            f = bm.faces.new((ra[k], ra[k1], rb[k1], rb[k])); f.material_index = 0; f.smooth = True
            for loop, c in zip(f.loops, ((k / seg, v0), ((k + 1) / seg, v0), ((k + 1) / seg, v1), (k / seg, v1))):
                loop[uv].uv = c
        return v1

    def path(self, pts, r0, r1):
        """a limb along a polyline, tapering from r0 to r1"""
        n = len(pts) - 1; v = 0.0
        for i in range(n):
            v = self.limb(pts[i], pts[i + 1], r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n, v)

    def card(self, p, nrm, spin, w, h, centre, radii, hang=0.0):
        """a leaf card at p facing nrm, turned spin about it, w x h; hang moves its centre down by hang * h (cards
        hanging from a twig). Its normals are turned out from the crown's centre (see finish)."""
        q = Vector(nrm).normalized().to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), spin)
        p = Vector(p) - Vector((0, 0, hang * h))
        vs = [self.bm.verts.new(p + q @ Vector((x * w / 2, y * h / 2, 0))) for (x, y) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f = self.bm.faces.new(vs); f.material_index = 1; f.smooth = True
        for loop, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            loop[self.uv].uv = c
        self.leaf_faces.append((f, Vector(centre), Vector(radii)))

    def vcard(self, base, out, w, h, centre=None, radii=(1, 1, 1)):
        """an upright card standing on base, facing out (horizontal), w wide, h tall"""
        o = Vector((out[0], out[1], 0)).normalized(); side = Vector((-o.y, o.x, 0))
        base = Vector(base)
        vs = [self.bm.verts.new(base - side * w / 2), self.bm.verts.new(base + side * w / 2),
              self.bm.verts.new(base + side * w / 2 + Vector((0, 0, h))), self.bm.verts.new(base - side * w / 2 + Vector((0, 0, h)))]
        f = self.bm.faces.new(vs); f.material_index = 1; f.smooth = True
        for loop, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
            loop[self.uv].uv = c
        if centre is not None:
            self.leaf_faces.append((f, Vector(centre), Vector(radii)))
        return f

    def finish(self, mats, height, outward=0.85):
        """the mesh and its object: the leaf cards' normals turned out from their crown's centre (on the crown's
        ellipsoid: the normal of the ellipsoid through the vertex), mixed with the card's own by 1 - outward and a
        little up; the bark keeps its smooth normals"""
        bm = self.bm
        leaf = {}
        for f, c, r in self.leaf_faces:
            leaf[f] = (c, r)
        me = bpy.data.meshes.new(self.name)
        # (the loops' normals in bmesh's order, kept in a list by face, before to_mesh)
        per_face = []
        bm.normal_update()
        for f in bm.faces:
            if f in leaf:
                c, r = leaf[f]
                ns = []
                for lp in f.loops:
                    d = lp.vert.co - c
                    e = Vector((d.x / (r.x * r.x), d.y / (r.y * r.y), d.z / (r.z * r.z)))
                    if e.length < 1e-6:
                        e = Vector((0, 0, 1))
                    e.normalize()
                    fn = f.normal.copy()
                    if fn.dot(e) < 0:
                        fn = -fn
                    n = (e * outward + fn * (1 - outward) + Vector((0, 0, 0.06))).normalized()
                    ns.append(n)
                per_face.append(ns)
            else:
                per_face.append(None)
        bm.to_mesh(me); bm.free()
        loops = [None] * len(me.loops)
        for pi, poly in enumerate(me.polygons):
            ns = per_face[pi]
            for k, li in enumerate(poly.loop_indices):
                loops[li] = ns[k] if ns else None
        # (the bark's loops: the mesh's own smooth vertex normals)
        vn = [v.normal.copy() for v in me.vertices]
        for poly in me.polygons:
            for li in poly.loop_indices:
                if loops[li] is None:
                    loops[li] = vn[me.loops[li].vertex_index]
        me.normals_split_custom_set([tuple(n) for n in loops])
        ob = bpy.data.objects.new(self.name, me); bpy.context.scene.collection.objects.link(ob)
        for m in mats:
            me.materials.append(m)
        ob['height'] = height
        return ob


def material(name, tex, alpha=False, rough=0.7, nrm=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = image(name.lower(), tex, alpha=alpha)
    nt.links.new(ti.outputs['Color'], b.inputs['Base Color'])
    if alpha:
        nt.links.new(ti.outputs['Alpha'], b.inputs['Alpha'])
    if nrm is not None:
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = image(name.lower() + '_n', nrm, colorspace='Non-Color')
        nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = rough
    return m

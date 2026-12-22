"""Real fruit for the shops: scans (Poly Haven CC0; Sketchfab CC BY, credited in CREDITS.md) brought to their real sizes,
thinned to a few hundred triangles and given one shared texture atlas. FK(S) -> an object with .part(name, lod) (a Part with
its own UVs in the atlas) and .files (colour, normal, arm). The scans' folder: ~/.cache/sunset-bay/fruit."""
import bpy, os, math
import numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

DIR = os.path.join(os.path.expanduser('~'), '.cache', 'sunset-bay', 'fruit')
# name: (folder, object name's start or None, the longest side in m, triangles near / far, cell)
SRC = dict(orange=('pack', 'Mandarin', 0.080, 240, 110), pomegranate=('ph_food_pomegranate_01', None, 0.100, 420, 170), pineapple=('pineapple', None, 0.33, 1900, 900),
           mango=('pack', 'Mango', 0.120, 240, 120), mango2=('mango2', None, 0.120, 240, 120), melon=('melon', None, 0.27, 800, 340), carrot=('pack', 'Carrot', 0.200, 200, 90),
           lemon=('lemon', '01', 0.082, 220, 110), apple=('ph_food_apple_01', None, 0.080, 240, 110), banana=('ph_bananas', 'bananas_bunch', 0.225, 900, 520),
           kiwi=('ph_food_kiwi_01', None, 0.065, 160, 80), lime=('ph_food_lime_01', None, 0.060, 160, 80))
CELLS = list(SRC) + ['cut']
N = 4; CP = 512


class Kit:
    def __init__(self, S, tmp):
        self.S = S; self.lod = {}; self.cut = {}
        col = Image.new('RGB', (N * CP, N * CP), (120, 120, 120)); nor = Image.new('RGB', (N * CP // 2, N * CP // 2), (128, 128, 255))
        for i, k in enumerate(CELLS):
            x, y = (i % N) * CP, (i // N) * CP
            if k == 'cut': col.paste(self._cut_tex(), (x, y)); continue
            c, n = self._load(k)
            if k in ('orange', 'apple', 'banana', 'mango2', 'lemon', 'pomegranate', 'carrot'): c = ImageEnhance.Brightness(ImageEnhance.Color(c).enhance(1.15)).enhance(1.15)
            col.paste(c.resize((CP, CP), Image.LANCZOS), (x, y))
            if n is not None: nor.paste(n.resize((CP // 2, CP // 2), Image.LANCZOS), (x // 2, y // 2))
        f = [os.path.join(tmp, 'fruit_%s.jpg' % m) for m in ('col', 'nor', 'arm')]
        col.save(f[0], quality=88); nor.save(f[1], quality=86); arm = Image.new('RGB', (64, 64), (255, 118, 0)); arm.save(f[2]); self.files = tuple(f)
        for r in ('orange', 'pomegranate', 'lemon'): self._halve(r)

    def _img(self, m, sock):
        nt = m.node_tree; b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]; s = b.inputs[sock]
        todo = [l.from_node for l in s.links]
        while todo:
            n = todo.pop()
            if n.type == 'TEX_IMAGE' and n.image: return self._pil(n.image, sock == 'Base Color')
            for i in n.inputs: todo += [l.from_node for l in i.links]
        return None

    @staticmethod
    def _pil(im, colour):
        w, h = im.size
        if max(w, h) > 1024: im.scale(max(1, w * 1024 // max(w, h)), max(1, h * 1024 // max(w, h))); w, h = im.size
        a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, :3]
        return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

    def _load(self, k):
        d, start, size, t0, t1 = SRC[k]; before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(DIR, d, 'scene.gltf'))
        new = [o for o in bpy.data.objects if o not in before]; ob = [o for o in new if o.type == 'MESH' and (start is None or o.name.startswith(start))][0]
        m = ob.data.materials[0]; c, n = self._img(m, 'Base Color'), self._img(m, 'Normal')
        me = ob.data; me.transform(ob.matrix_world); ob.parent = None; ob.matrix_world = Matrix()
        tris = sum(len(p.vertices) - 2 for p in me.polygons); out = []
        for t in (t0, t1):
            o2 = ob.copy(); o2.data = me.copy(); bpy.context.scene.collection.objects.link(o2)
            w = o2.modifiers.new('w', 'WELD'); w.merge_threshold = 1e-5 * max(ob.dimensions)
            q = o2.modifiers.new('d', 'DECIMATE'); q.ratio = min(1, t / tris); q.use_collapse_triangulate = True
            dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(o2.evaluated_get(dg))
            V = np.array([v.co[:] for v in m2.vertices]); lo, hi = V.min(0), V.max(0); s = size / (hi - lo).max(); V = (V - (lo + hi) / 2) * s
            uv = m2.uv_layers.active.data; F = []; UV = []
            for p in m2.polygons:
                F.append(tuple(p.vertices)); UV.append([self._uv(k, *uv[l].uv) for l in p.loop_indices])
            out.append((V, F, UV)); bpy.data.objects.remove(o2)
        self.lod[k] = out
        for o in new: bpy.data.objects.remove(o)
        return c, n

    @staticmethod
    def _uv(k, u, v):
        i = CELLS.index(k); u -= math.floor(u) if not 0 <= u <= 1 else 0; v -= math.floor(v) if not 0 <= v <= 1 else 0; p = 0.004
        return ((i % N + p + u * (1 - 2 * p)) / N, 1 - (i // N + 1 - p - v * (1 - 2 * p)) / N)

    def size(self, k): V = self.lod[k][0][0]; return V.max(0) - V.min(0)

    def part(self, k, lod=0):
        if k.startswith('half_'): return self.cut[k[5:]]
        V, F, UV = self.lod[k][lod]; return self.S.Part([tuple(v) for v in V], list(F), [True] * len(F), UV)

    def _halve(self, k):
        """the lower half of a round fruit with its cut face (drawn): the cut faces up at z = 0"""
        V, F, UV = self.lod[k][0]; r = float(np.abs(V[:, :2]).max()) * 0.97; F2, U2 = [], []; V2 = [tuple(v) for v in np.where(V[:, 2:3] > 0, V * np.array([1, 1, 0]), V)]
        for f, u in zip(F, UV):
            if min(V[i][2] for i in f) < 0: F2.append(f); U2.append(u)
        b = len(V2); n = 20; V2 += [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0.0006) for i in range(n)]
        j = {'orange': 0, 'pomegranate': 1, 'lemon': 2}[k]; cx, cy = (j % 2 * 0.5 + 0.25), (0.75 - j // 2 * 0.5)
        F2.append(tuple(b + i for i in range(n))); U2.append([self._uv('cut', cx + 0.24 * math.cos(2 * math.pi * i / n), cy + 0.24 * math.sin(2 * math.pi * i / n)) for i in range(n)])
        self.cut[k] = self.S.Part(V2, F2, [True] * (len(F2) - 1) + [False], U2)

    @staticmethod
    def _cut_tex():
        """cut faces: an orange, a pomegranate, a lemon"""
        A = Image.new('RGB', (1024, 1024), (240, 200, 120)); d = ImageDraw.Draw(A); r = np.random.default_rng(4)
        for j, C in ((0, ((236, 128, 28), (252, 228, 180), (247, 152, 36), (228, 112, 14))), (2, ((238, 200, 44), (250, 242, 206), (244, 224, 118), (222, 190, 64)))):
            cx, cy = (j % 2) * 512 + 256, (j // 2) * 512 + 256; d.ellipse((cx - 256, cy - 256, cx + 256, cy + 256), fill=C[0]); d.ellipse((cx - 236, cy - 236, cx + 236, cy + 236), fill=C[1])
            for s in range(10):
                a0, a1 = 2 * math.pi * s / 10 + 0.045, 2 * math.pi * (s + 1) / 10 - 0.045
                P = [(cx + 22 * math.cos((a0 + a1) / 2), cy + 22 * math.sin((a0 + a1) / 2))] + [(cx + 214 * math.cos(a), cy + 214 * math.sin(a)) for a in np.linspace(a0, a1, 9)]; d.polygon(P, fill=C[2])
                for _ in range(46):
                    a = r.uniform(a0 + 0.04, a1 - 0.04); q0 = r.uniform(60, 150); q1 = min(206, q0 + r.uniform(25, 70)); c = C[3] if r.random() < 0.5 else tuple(min(255, int(v * 1.06) + 8) for v in C[2])
                    d.line((cx + q0 * math.cos(a), cy + q0 * math.sin(a), cx + q1 * math.cos(a), cy + q1 * math.sin(a)), fill=c, width=int(r.integers(2, 6)))
        cx, cy = 768, 256; d.ellipse((cx - 256, cy - 256, cx + 256, cy + 256), fill=(168, 36, 40)); d.ellipse((cx - 238, cy - 238, cx + 238, cy + 238), fill=(240, 212, 150))
        for s in range(6):
            am = 2 * math.pi * s / 6 + 0.3
            for _ in range(75):
                a = am + r.uniform(-0.42, 0.42); q = 222 * math.sqrt(r.uniform(0.05, 0.92)); x, y = cx + q * math.cos(a), cy + q * math.sin(a); w = r.uniform(10, 17); c = (int(r.uniform(130, 190)), int(r.uniform(8, 34)), int(r.uniform(24, 48)))
                d.ellipse((x - w, y - w * 0.8, x + w, y + w * 0.8), fill=c); d.ellipse((x - w * 0.5, y - w * 0.55, x - w * 0.1, y - w * 0.2), fill=(236, 120, 126))
        return A.filter(ImageFilter.GaussianBlur(1.2)).resize((CP, CP), Image.LANCZOS)


def pyramid(sb, F, M, w, dep, k, layers, key, rg, lod=1, squash=0.96, tip=None, holes=0):
    """fruit stacked in a pyramid on a tray w x dep (its middle at M, on z = 0): only what can be seen from in front and
    above is built. Each layer sits in the hollows of the one below; every fruit turned at random"""
    s = F.size(k); lie = {'pineapple': 1, 'carrot': 1}.get(k); dx, dy, dz = float(s[0]), float(s[1]), float(s[2])
    if k in ('mango', 'mango2', 'lemon', 'kiwi'): dx = dy = (dx + dy) / 2 * 0.98
    nx, ny = max(1, int(w / dx + 0.05)), max(1, int(dep / dy + 0.05)); n = 0
    for L in range(layers):
        a, b = nx - L, ny - L
        if a < 1 or b < 1: break
        for i in range(a):
            for j in range(b):
                if L < layers - 1 and nx - L - 1 >= 1 and ny - L - 1 >= 1 and 0 < i < a - 1 and 0 < j: continue                    # (hidden under the next layer; the back row too)
                x, y = (i - (a - 1) / 2) * dx, (j - (b - 1) / 2) * dy; z = dz / 2 * squash + L * dz * 0.74
                if holes and L == layers - 1 and rg.random() < holes: continue
                m = M @ self_rot(sb, x + rg.normal() * dx * 0.03, y + rg.normal() * dy * 0.03, z, k, rg)
                sb.add(key, F.part(k, lod), m, uv='own', bevel=False); n += 1
    return n


def self_rot(sb, x, y, z, k, rg):
    r = lambda a, ax: Matrix.Rotation(math.radians(a), 4, ax)
    if k in ('mango', 'mango2', 'lemon'): R = r(rg.uniform(0, 360), 'Z') @ r(rg.normal() * 14, 'X')
    elif k == 'banana': R = r(rg.uniform(-25, 25), 'Z')
    elif k in ('pomegranate', 'apple'): R = r(rg.uniform(0, 360), 'Z') @ r(rg.uniform(-55, 55), 'X')
    else: R = r(rg.uniform(0, 360), 'Z') @ r(rg.uniform(0, 180), 'X') @ r(rg.uniform(0, 360), 'Z')
    return Matrix.Translation((x, y, z)) @ R

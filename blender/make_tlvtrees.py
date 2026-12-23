"""Tel Aviv's street trees -> city/assets/tlvtrees.glb: Ficus (a street ficus: fused grey stems, roots spreading into the ground,
a dense dark crown), Jacaranda, Plane (a tipuana: a wide light crown); each also as a light far model (+ 'L').
Run: tools/test/bvenv/bin/python blender/make_tlvtrees.py [--renders DIR]
How: a crown is a cloud of points; the branches grow toward them (space colonization), their girth is the sum of what they carry;
trunk, roots and limbs are melted into one body (voxel remesh), so no joint shows; the bark's picture runs along each limb.
Leaves and barks: photographs (Poly Haven, CC0) in ~/.cache/sunset-bay/trees, put together here into twigs."""
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Quaternion, kdtree
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.expanduser('~/.cache/sunset-bay/')
OUT = os.path.join(HERE, '..', 'city', 'assets', 'tlvtrees.glb')
RD = sys.argv[sys.argv.index('--renders') + 1] if '--renders' in sys.argv else None
V = Vector


# ---------------------------------------------------------------- the leaves
def scan(tree, box):
    """a leaf cut out of a scanned sheet (box in 0..1 of the sheet), as RGBA"""
    d = np.load(C + f'trees/{tree}_leaves_diff.npy'); a = np.load(C + f'trees/{tree}_leaves_alpha.npy')[..., :1]
    im = Image.fromarray(np.concatenate([d, a], -1)); w, h = im.size
    im = im.crop([int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)]); return im


def tint(im, col, k):
    """the leaf's own light and dark on a colour (k: how much of its own colour stays)"""
    a = np.asarray(im).astype(float); L = a[..., :3].mean(-1, keepdims=True); m = L[a[..., 3] > 128].mean()
    a[..., :3] = np.clip((L / m) ** 1.25 * np.array(col) * (1 - k) + a[..., :3] * k * np.mean(col) / m, 0, 255); return Image.fromarray(a.astype(np.uint8))


def paste(dst, im, x, y, ang, L, shade=1.0):
    """im (its stalk at the bottom middle) with its stalk's end at x, y, pointing along ang (0 = up), L pixels long"""
    if not (0 <= x < dst.width and 0 <= y < dst.height): return
    s = L / im.height; im = im.resize((max(2, int(im.width * s)), max(2, int(L))), 1); R = int(math.hypot(*im.size)) + 2
    c = Image.new('RGBA', (2 * R, 2 * R)); c.paste(im, (R - im.width // 2, R - im.height)); c = c.rotate(-math.degrees(ang), 2)
    if shade != 1: a = np.asarray(c).astype(float); a[..., :3] = np.clip(a[..., :3] * shade, 0, 255); c = Image.fromarray(a.astype(np.uint8))
    dst.alpha_composite(c, (max(0, int(x) - R), max(0, int(y) - R)), (max(0, R - int(x)), max(0, R - int(y))))


def twigs(rg, S, n, twig):
    """a branched twig from the card's lower middle: [(x, y, direction)] all along it, drawn on the picture"""
    im = Image.new('RGBA', (S, S)); D = ImageDraw.Draw(im); P = []
    def grow(x, y, a, L, w, lev):
        m = 14
        for i in range(m):
            a += rg.uniform(-0.09, 0.09); x2 = x + math.sin(a) * L / m; y2 = y - math.cos(a) * L / m; q = max(1, w * (1 - i / m * 0.6)); D.line([x, y, x2, y2], fill=twig + (255,), width=int(q)); x, y = x2, y2
            if lev or i > 3: P.append((x, y, a))
            if lev < 2 and i > 1 and i % (2 if lev else 1) == 0: grow(x, y, a + (1 if (i // (2 if lev else 1)) % 2 else -1) * rg.uniform(0.55, 1.05), L * rg.uniform(0.34, 0.5) * (1 - 0.35 * i / m), w * 0.5, lev + 1)
    grow(S * 0.5, S * 0.97, rg.uniform(-0.1, 0.1), S * 0.66, S * 0.010, 0); return im, P


def sheet(fn, S=1024):
    """four twigs in one picture, 2 x 2; the colour carried on under the see-through part so no pale rim shows"""
    A = Image.new('RGBA', (S, S))
    for k in range(4): A.paste(fn(random.Random(50 + k), S, k).resize((S // 2, S // 2), 1), ((k % 2) * S // 2, (k // 2) * S // 2))
    a = np.asarray(A).astype(np.float32); al = a[..., 3:] / 255; num = a[..., :3] * al; den = al.copy(); fill = num.sum((0, 1)) / den.sum()
    for r in (2, 6, 16):
        b = np.stack([np.asarray(Image.fromarray(num[..., i]).filter(ImageFilter.BoxBlur(r))) if False else box(num[..., i], r) for i in range(3)], -1); w = box(den[..., 0], r)[..., None]
        num = np.where(den > 0.02, num, b); den = np.where(den > 0.02, den, w)
    rgb = np.where(den > 0.004, num / np.maximum(den, 0.004), fill); return np.concatenate([np.clip(rgb, 0, 255), a[..., 3:]], -1).astype(np.uint8)


def box(a, r):
    for ax in (0, 1):
        c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode='edge'), ax); n = 2 * r + 1
        a = (np.take(c, range(n, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - n), ax)) / n
    return a


ISL = [(0.01, 0.01, 0.15, 0.41), (0.16, 0.01, 0.34, 0.40), (0.51, 0.04, 0.65, 0.37), (0.68, 0.01, 0.82, 0.42), (0.01, 0.62, 0.18, 0.96), (0.20, 0.57, 0.36, 0.99), (0.42, 0.59, 0.57, 0.99)]


def ficus_leaves():
    L = [scan('island_tree_01', b) for b in ISL]; cols = [(62, 88, 38), (74, 102, 44), (50, 76, 34), (92, 120, 52), (118, 142, 62)]; T = [[tint(l, c, 0.25) for l in L] for c in cols]
    def f(rg, S, k):
        im, P = twigs(rg, S, 0, (104, 92, 74)); back = Image.new('RGBA', (S, S)); Q = [q for q in P if math.hypot(q[0] / S - 0.5, (q[1] / S - 0.5) * 0.95) < 0.44]; rg.shuffle(Q)
        for lay, dst, sh in ((0, back, 0.58), (1, im, 1.0)):
            for x, y, a in Q:
                for sd in (-1, 1):
                    if rg.random() < (0.62 if lay else 0.5): paste(dst, T[rg.choice((0, 0, 1, 1, 2, 2, 3, 3, 4) if lay else (0, 2))][rg.randrange(7)], x, y, a + sd * rg.uniform(0.35, 1.25), S * rg.uniform(0.052, 0.086), sh * rg.uniform(0.78, 1.14))
        back.alpha_composite(im); return back
    return sheet(f)


JAC = [(0.16, 0.02, 0.985, 0.48), (0.0, 0.32, 0.43, 0.70), (0.24, 0.58, 1.0, 0.995)]


def fronds():
    o = []
    for i, b in enumerate(JAC): im = scan('jacaranda_tree', b); o.append(im.rotate(-90 if i == 2 else 90, expand=True) if i == 2 else im.rotate(90, expand=True))
    return o


def jac_leaves():
    F = [tint(f, c, 0.45) for f in fronds() for c in ((92, 122, 56), (112, 140, 66), (78, 106, 48))]
    def f(rg, S, k):
        im, P = twigs(rg, S, 0, (112, 98, 80)); P = [q for q in P if math.hypot(q[0] / S - 0.5, q[1] / S - 0.5) < 0.36]; rg.shuffle(P); back = Image.new('RGBA', (S, S))
        for lay, dst, n in ((0, back, 26), (1, im, 34)):
            for x, y, a in P[lay * 26:lay * 26 + n]: paste(dst, F[rg.randrange(len(F))], x, y, a + rg.uniform(-1.3, 1.3), S * rg.uniform(0.15, 0.23), (0.62 if lay == 0 else 1.0) * rg.uniform(0.85, 1.15))
        if k in (0, 3):                       # (in bloom: clusters of lilac bells)
            D = ImageDraw.Draw(im)
            for x, y, a in P[60:60 + 17]:
                for j in range(46):
                    r = abs(rg.gauss(0, 1)) * S * 0.026; q = rg.uniform(0, 6.28); u, v = x + r * math.cos(q), y + r * 1.5 * math.sin(q); w = S * rg.uniform(0.0045, 0.008); b = rg.uniform(0.72, 1.16); D.ellipse([u - w, v - w * 1.5, u + w, v + w * 1.5], fill=(int(138 * b), int(116 * b), int(196 * b), 255))
        back.alpha_composite(im); return back
    return sheet(f)


def tipu_leaves():
    L = [tint(scan('island_tree_01', b), c, 0.3) for b in ISL[:2] + ISL[4:6] for c in ((106, 138, 54), (124, 154, 62), (90, 122, 48))]
    def frond(rg):
        S = 420; im = Image.new('RGBA', (S, S)); D = ImageDraw.Draw(im); D.line([S / 2, S, S / 2, 30], fill=(128, 142, 84, 255), width=4)
        for i in range(9):
            y = S - 60 - i * 38; l = 92 * math.sin(math.pi * (0.22 + 0.62 * i / 8)) + 24
            for sd in (-1, 1): paste(im, L[rg.randrange(len(L))], S / 2, y, sd * rg.uniform(1.0, 1.25), l, rg.uniform(0.86, 1.12))
        paste(im, L[0], S / 2, 44, 0, 44); return im
    def f(rg, S, k):
        im, P = twigs(rg, S, 0, (110, 98, 78)); P = [q for q in P if math.hypot(q[0] / S - 0.5, q[1] / S - 0.5) < 0.38]; rg.shuffle(P); F = [frond(rg) for _ in range(5)]; back = Image.new('RGBA', (S, S))
        for lay, dst, n in ((0, back, 30), (1, im, 38)):
            for x, y, a in P[lay * 30:lay * 30 + n]: paste(dst, F[rg.randrange(5)], x, y, a + rg.uniform(-1.3, 1.3), S * rg.uniform(0.14, 0.21), (0.62 if lay == 0 else 1.0) * rg.uniform(0.85, 1.15))
        back.alpha_composite(im); return back
    return sheet(f)


def bark(col, nor, tintc, sat, gain=1.0, S=512):
    a = np.asarray(Image.open(col).convert('RGB').resize((S, S), 1)).astype(float) if isinstance(col, str) else np.asarray(Image.fromarray(col).resize((S, S), 1)).astype(float)
    L = a.mean(-1, keepdims=True); hi = L.mean() * 1.32; a = np.where(L > hi, a * (hi + (L - hi) * 0.25) / L, a); L = a.mean(-1, keepdims=True); a = L + (a - L) * sat; m = a.mean((0, 1)); a = (a / m.mean()) ** gain * np.array(tintc); n = np.asarray(Image.open(nor).convert('RGB').resize((S, S), 1)); return np.clip(a, 0, 255).astype(np.uint8), n


def bimg(name, a, data=False):
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=a.shape[2] == 4); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    b = np.ones((h, w, 4), np.float32); b[..., :a.shape[2]] = a[::-1] / 255.0; im.pixels.foreach_set(b.ravel()); im.pack(); return im


def material(name, tex, nrm=None, alpha=False, rough=0.85):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bimg(name.lower(), tex)
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    nt.links.new(t.outputs[0], mx.inputs[6]); nt.links.new(vc.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    if alpha:
        r = nt.nodes.new('ShaderNodeMath'); r.operation = 'GREATER_THAN'; r.inputs[1].default_value = 0.4; nt.links.new(t.outputs[1], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Alpha'])
    if nrm is not None: tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = bimg(name.lower() + '_n', nrm, True); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tn.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = 0.25; return m


# ---------------------------------------------------------------- the skeleton
class Sk:
    def __init__(s): s.p, s.par, s.r = [], [], []
    def add(s, p, par, r=None): s.p.append(V(p)); s.par.append(par); s.r.append(r); return len(s.p) - 1
    def line(s, pts, par, r0, r1):
        """a limb given by hand: a smooth curve through pts, cut in short steps; its girth from r0 to r1"""
        P = [s.p[par]] + [V(q) for q in pts] if par is not None else [V(q) for q in pts]; out = []
        for i in range(len(P) - 1):
            a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]; n = max(2, int((c - b).length / 0.22))
            for j in range(0 if par is None and i == 0 else 1, n + 1): t = j / n; out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        for i, q in enumerate(out): par = s.add(q, par, r0 + (r1 - r0) * (i / max(1, len(out) - 1)))
        return par


def colonize(s, seeds, pts, step=0.32, kill=0.62, reach=3.4, rounds=60, rg=None):
    pts = list(pts); live = list(seeds)
    for _ in range(rounds):
        if not pts: break
        kd = kdtree.KDTree(len(live))
        for i, k in enumerate(live): kd.insert(s.p[k], i)
        kd.balance(); pull = {}
        for q in pts:
            co, i, d = kd.find(q)
            if d < reach: pull.setdefault(live[i], V((0, 0, 0))).__iadd__((q - co).normalized())
        if not pull: break
        new = []
        for k, d in pull.items():
            d = d.normalized() + V((rg.gauss(0, .13), rg.gauss(0, .13), rg.gauss(0, .1) + 0.06))
            if s.par[k] is not None: d += (s.p[k] - s.p[s.par[k]]).normalized() * 0.55
            q = s.p[k] + d.normalized() * step
            if all((q - s.p[m]).length > step * 0.45 for m in new): new.append(s.add(q, k))
        if not new: break
        live += new; pts = [q for q in pts if all((q - s.p[m]).length > kill for m in new)]


def girth(s, tip, base):
    n = [0] * len(s.p); kids = [[] for _ in s.p]
    for i, q in enumerate(s.par):
        if q is not None: kids[q].append(i)
    for i in reversed(range(len(s.p))): n[i] = sum(n[k] for k in kids[i]) or 1
    N = max(n)
    for i in range(len(s.p)):
        g = tip + (base - tip) * (n[i] / N) ** 0.55
        if s.r[i] is None: s.r[i] = min(g, (s.r[s.par[i]] or 9) * 0.94)
    return kids


def chains(s, kids):
    """the skeleton cut into limbs: at a fork the thickest goes on, the others start new ones (from the fork's own node)"""
    out = []; st = [(i, None) for i, q in enumerate(s.par) if q is None]
    while st:
        k, fr = st.pop(); c = ([fr] if fr is not None else []) + [k]
        while kids[k]: ks = sorted(kids[k], key=lambda j: -s.r[j]); st += [(j, k) for j in ks[1:]]; k = ks[0]; c.append(k)
        out.append(c)
    return out


# ---------------------------------------------------------------- the mesh
def tube(bm, P, R, seg, lob=None, cap=True):
    """a tube along P; returns nothing. lob(i, a) scales its radius (a fluted trunk)"""
    q = None; rows = []; n = len(P)
    for i in range(n):
        d = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized(); q = d.to_track_quat('Z', 'Y') if q is None else (q @ V((0, 0, 1))).rotation_difference(d) @ q
        rows.append([bm.verts.new(P[i] + q @ V((math.cos(2 * math.pi * k / seg), math.sin(2 * math.pi * k / seg), 0)) * R[i] * (lob(i, 2 * math.pi * k / seg) if lob else 1)) for k in range(seg)])
    for i in range(n - 1):
        for k in range(seg): bm.faces.new((rows[i][k], rows[i][(k + 1) % seg], rows[i + 1][(k + 1) % seg], rows[i + 1][k]))
    if cap: bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])


def frames(P):
    q = None; o = []
    for i in range(len(P)): d = (P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]).normalized(); q = d.to_track_quat('Z', 'Y') if q is None else (q @ V((0, 0, 1))).rotation_difference(d) @ q; o.append(q)
    return o


def tree(name, s, kids, extra, thick, cards, crown, mats, hi_tris, seg_thin, tile, lob=None, minr=0.0):
    """extra: more tubes melted into the body [(points, radii)]; cards: [(p, dir, size, cell)]"""
    CH = chains(s, kids); bm = bmesh.new(); body = []; thin = []
    for c in CH:
        k = len(c)
        for i, j in enumerate(c):
            if s.r[j] < thick: k = i; break
        if k >= 2: body.append(c[:k + (1 if k < len(c) else 0)])
        if k < len(c) and s.r[c[max(k, 1)]] > minr: thin.append(c[max(0, k - 1):])
    B = [([s.p[i] for i in c], [min(s.r[i], s.r[c[min(1, len(c) - 1)]]) for i in c]) for c in body]; ref = [b for b in B] + list(extra)
    for k, (P, R) in enumerate(ref):
        if k == 0 and lob: tube(bm, P, R, 26, lob)
        else: tube(bm, P, R, 12)
    me = bpy.data.meshes.new(name + 'B'); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name + 'B', me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob
    m = ob.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = 0.026; m = ob.modifiers.new('s', 'SMOOTH'); m.factor = 0.5; m.iterations = 7
    dg = bpy.context.evaluated_depsgraph_get(); n = len(ob.evaluated_get(dg).data.polygons) * 2; m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, hi_tris / n); m.use_collapse_triangulate = True
    me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); print(name, 'body', n, '->', len(me2.polygons), 'limbs', len(CH), 'thin', len(thin), 'cards', len(cards))
    out = bmesh.new(); out.from_mesh(me2); uv = out.loops.layers.uv.new('UVMap'); col = out.loops.layers.float_color.new('Col'); out.verts.ensure_lookup_table(); out.normal_update()
    # the bark's picture: along the nearest limb, a whole number of times round it
    N = []; 
    for ci, (P, R) in enumerate(ref):
        F = frames(P); L = 0; w = max(1, round(2 * math.pi * R[0] / tile)); ln = 2 * math.pi * R[0] / w
        for i in range(len(P)):
            if i: L += (P[i] - P[i - 1]).length
            N.append((P[i], R[i], F[i], L / max(ln, 0.18), w, ci))
    co = np.array([n[0] for n in N]); ra = np.array([n[1] for n in N])
    def where(p): d = np.linalg.norm(co - np.array(p), axis=1) - ra; return int(d.argmin())
    def uvat(p, k, a0=None):
        P, R, F, L, w, ci = N[k]; d = F.inverted() @ (V(p) - P); a = math.atan2(d.y, d.x)
        if a0 is not None:
            while a - a0 > math.pi: a -= 2 * math.pi
            while a - a0 < -math.pi: a += 2 * math.pi
        ln = tile; return a, L + d.z / tile, w
    cz, cr = crown
    def shade(p):
        e = math.sqrt(((p.x - cz[0]) / cr[0]) ** 2 + ((p.y - cz[1]) / cr[1]) ** 2 + ((p.z - cz[2]) / cr[2]) ** 2); return e
    def barkc(p): e = shade(p); g = min(1, max(0, (e - 0.25) / 0.95)); f = 0.50 + 0.50 * g; z = min(1, max(0, p.z / 0.35)); return f * (0.72 + 0.28 * z)
    for f in out.faces:
        f.smooth = True; f.material_index = 0; k = where(f.calc_center_median()); a0, _, _ = uvat(f.calc_center_median(), k)
        for lp in f.loops: a, v, w = uvat(lp.vert.co, k, a0); lp[uv].uv = (a / (2 * math.pi) * w, v); g = barkc(lp.vert.co); lp[col] = (g, g, g, 1)
    for c in thin:
        P = [s.p[i] for i in c]; R = [s.r[c[min(1, len(c) - 1)]]] + [s.r[i] for i in c[1:]]; keep = [i for i in range(len(P)) if i in (0, len(P) - 1) or i % (2 if seg_thin > 3 else 3) == 0]; P = [P[i] for i in keep]; R = [R[i] for i in keep]; F = frames(P); L = 0; rows = []
        for i in range(len(P)):
            if i: L += (P[i] - P[i - 1]).length
            rows.append(([out.verts.new(P[i] + F[i] @ V((math.cos(2 * math.pi * k / seg_thin), math.sin(2 * math.pi * k / seg_thin), 0)) * R[i]) for k in range(seg_thin)], L / tile))
        for i in range(len(P) - 1):
            for k in range(seg_thin):
                k1 = (k + 1) % seg_thin; f = out.faces.new((rows[i][0][k], rows[i][0][k1], rows[i + 1][0][k1], rows[i + 1][0][k])); f.smooth = True; f.material_index = 0
                for lp, (u, v) in zip(f.loops, ((k, rows[i][1]), (k + 1, rows[i][1]), (k + 1, rows[i + 1][1]), (k, rows[i + 1][1]))): lp[uv].uv = (u / seg_thin * 0.5, v); g = barkc(lp.vert.co); lp[col] = (g, g, g, 1)
    leaf = []
    for p, d, nr, size, cell in cards:
        up = d.normalized(); nr = (nr - up * nr.dot(up)).normalized(); sd = up.cross(nr); o = p - up * size * 0.12; vs = []
        # (a card bent once along its middle and drooping at its end: no flat sheet edge-on)
        for x, y in ((-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)): vs.append(out.verts.new(o + sd * x * size * 0.5 + up * y * size + nr * (-0.14 * size * abs(x) - 0.10 * size * y) + V((0, 0, -0.06 * size * y))))
        for q in ((0, 1, 4, 3), (1, 2, 5, 4)):
            f = out.faces.new([vs[i] for i in q]); f.material_index = 1; f.smooth = True; leaf.append((f, nr))
            for lp, i in zip(f.loops, q):
                x, y = (0, .5, 1, 0, .5, 1)[i], (0, 0, 0, 1, 1, 1)[i]; lp[uv].uv = ((cell % 2 + 0.004 + x * 0.992) / 2, 1 - (cell // 2 + 1 - (0.004 + y * 0.992)) / 2)
                P = lp.vert.co; e = shade(P); g = 0.34 + 0.66 * min(1, max(0, (e - 0.42) / 0.60)) ** 1.3; low = min(1, max(0, (P.z - (cz[2] - cr[2])) / (1.3 * cr[2]))); g *= 0.70 + 0.30 * low; lp[col] = (g, g, g, 1)
    out.normal_update(); me = bpy.data.meshes.new(name); lset = {f.index for f, _ in leaf}; out.faces.index_update(); lset = {f.index for f, _ in leaf}; out.to_mesh(me); out.free(); bpy.data.meshes.remove(me2)
    vn = [v.normal.copy() for v in me.vertices]; ns = [None] * len(me.loops)
    for f in me.polygons:
        for li in f.loop_indices:
            v = me.vertices[me.loops[li].vertex_index]
            if f.index in lset: p = v.co; e = V(((p.x - cz[0]) / cr[0] ** 2, (p.y - cz[1]) / cr[1] ** 2, (p.z - cz[2]) / cr[2] ** 2)).normalized(); fn = f.normal if f.normal.dot(e) > 0 else -f.normal; ns[li] = tuple((e * 0.72 + fn * 0.42 + V((0, 0, 0.08))).normalized())
            else: ns[li] = tuple(vn[me.loops[li].vertex_index])
    me.normals_split_custom_set(ns); me.color_attributes.active_color_index = 0
    for m in mats: me.materials.append(m)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob['height'] = round(max(v.co.z for v in me.vertices), 2); return ob


def cloud(rg, n, c, r, lo=-1.0, inner=0.0, lumps=()):
    """points in an ellipsoid (its bottom cut at lo), with lumps swelling it"""
    o = []
    while len(o) < n:
        d = V((rg.gauss(0, 1), rg.gauss(0, 1), rg.gauss(0, 1))).normalized(); t = rg.uniform(inner ** 3, 1) ** (1 / 3); k = 1 + sum(a * max(0, d.dot(V(q).normalized())) ** 4 for q, a in lumps)
        if d.z * t < lo: continue
        o.append(V((c[0] + d.x * t * r[0] * k, c[1] + d.y * t * r[1] * k, c[2] + d.z * t * r[2] * k)))
    return o


def leafcards(rg, s, kids, crown, n, size, cells, out_k, extra=(), hang=0.0):
    """twigs at the branches' ends and out on the crown's skin"""
    c, r = crown; tips = [i for i in range(len(s.p)) if not kids[i]]; P = [(s.p[i], (s.p[i] - s.p[s.par[i]]).normalized()) for i in tips] + [(q, None) for q in extra]; rg.shuffle(P); P = P[:n]; o = []
    for p, d in P:
        e = V(((p.x - c[0]) / r[0] ** 2, (p.y - c[1]) / r[1] ** 2, (p.z - c[2]) / r[2] ** 2)).normalized(); rnd = V((rg.gauss(0, 1), rg.gauss(0, 1), rg.gauss(0, 1))).normalized()
        dd = ((d or e) * 0.6 + e * out_k + rnd * 0.65 + V((0, 0, 0.12 - hang))).normalized(); nr = (e * 0.8 + rnd * 0.6 + V((0, 0, 0.35))).normalized(); o.append((p - dd * size * 0.35, dd, nr, size * rg.uniform(0.8, 1.2), rg.choice(cells)))
    return o


def ficus(d):
    rg = random.Random(12); s = Sk(); H0 = 2.0; crown = ((0.05, 0, 5.0), (3.5, 3.4, 2.55))
    top = s.line([(0, 0, -0.35), (0.03, 0.02, 0.6), (-0.02, 0.04, 1.3), (0.04, 0.0, H0)], None, 0.31, 0.29); seeds = []; ex = []
    for k in range(6):
        a = k * 2 * math.pi / 6 + rg.uniform(-0.3, 0.3); u, v = math.cos(a), math.sin(a); st = top - rg.randrange(0, 3); q = s.p[st]; w = rg.uniform(0.8, 1.15); z = rg.uniform(-0.15, 0.35); n0 = len(s.p)
        s.line([(q.x + 0.45 * u, q.y + 0.45 * v, H0 + 0.55), (q.x + 1.05 * w * u, q.y + 1.05 * w * v, H0 + 1.35 + z), (q.x + 1.7 * w * (u - 0.25 * v), q.y + 1.7 * w * (v + 0.25 * u), H0 + 2.3 + z)], st, rg.uniform(0.15, 0.19), 0.075); seeds += range(n0 + 3, len(s.p))
        # the stems it's grown of: down the trunk from each limb, spreading into a root
        b = a + rg.uniform(0.3, 0.9); P = [V((0.62 * u, 0.62 * v, H0 + 0.62)), V((0.30 * u, 0.30 * v, H0 - 0.1))] + [V((math.cos(a + (b - a) * t) * (0.235 + 0.03 * math.sin(5 * t + k)), math.sin(a + (b - a) * t) * (0.235 + 0.03 * math.sin(5 * t + k)), (H0 - 0.35) * (1 - t) + 0.35 * t)) for t in (0.15, 0.4, 0.65, 0.9)]
        L = rg.uniform(0.55, 1.0); g = b + rg.uniform(-0.3, 0.3); P += [V((0.34 * math.cos(b), 0.34 * math.sin(b), 0.14)), V((0.52 * math.cos(b), 0.52 * math.sin(b), 0.03)), V(((0.34 + L * 0.6) * math.cos(g), (0.34 + L * 0.6) * math.sin(g), -0.02)), V(((0.34 + L) * math.cos(g + 0.15), (0.34 + L) * math.sin(g + 0.15), -0.09))]
        ex.append(curve(P, [0.085, 0.10, 0.115, 0.11, 0.11, 0.12, 0.12, 0.095, 0.065, 0.03]))
    for k in range(9):       # (thinner air roots grown onto the trunk, and small roots between the big ones)
        a = rg.uniform(0, 6.28); t = rg.uniform(-0.6, 0.6); P = [V((0.33 * math.cos(a + t * f), 0.33 * math.sin(a + t * f), (H0 + 0.2) * (1 - f) + 0.1 * f)) for f in (0, .25, .5, .75, 1)]; P += [V((0.62 * math.cos(a + t), 0.62 * math.sin(a + t), -0.01)), V((0.95 * math.cos(a + t * 1.3), 0.95 * math.sin(a + t * 1.3), -0.07))]; r = rg.uniform(0.035, 0.055); ex.append(curve(P, [r] * 5 + [r * 0.9, 0.02]))
    colonize(s, seeds, cloud(rg, 520, (0.05, 0, 5.1), (3.05, 2.95, 2.15), lo=-0.62, inner=0.35), rg=rg); kids = girth(s, 0.013, 0.17)
    skin = cloud(rg, 620 if d else 90, (0.05, 0, 5.0), (3.1, 3.0, 2.2), lo=-0.68, inner=0.74, lumps=[((1, .3, .3), .10), ((-.6, .8, .2), .10), ((-.4, -1, .5), .08), ((0.2, 0, 1), .06)])
    cd = leafcards(rg, s, kids, crown, 680, 1.08, (0, 1, 2, 3), 0.55, skin) if d else leafcards(rg, s, [[1]] * len(s.p), crown, 90, 1.9, (0, 1, 2, 3), 0.4, skin)
    lob = lambda i, a: 1 + 0.10 * math.sin(3 * a + i * 0.13) + 0.05 * math.sin(7 * a - i * 0.2)
    return dict(s=s, kids=kids, extra=ex, thick=0.045 if d else 0.07, cards=cd, crown=crown, hi_tris=3000 if d else 260, seg_thin=5 if d else 3, tile=0.62, lob=lob, minr=0.014 if d else 0.2)


def curve(P, R, n=6):
    o, r = [], []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for j in range(n): t = j / n; o.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); r.append(R[i] + (R[i + 1] - R[i]) * t)
    return o + [P[-1]], r + [R[-1]]


def flare(rg, r, n, L):
    """a trunk's foot: short roots running out of it into the ground"""
    o = []
    for k in range(n):
        a = 2 * math.pi * (k + rg.uniform(-0.3, 0.3)) / n; l = L * rg.uniform(0.7, 1.3); g = a + rg.uniform(-0.4, 0.4); o.append(curve([V((r * 0.45 * math.cos(a), r * 0.45 * math.sin(a), 0.65)), V((r * 0.7 * math.cos(a), r * 0.7 * math.sin(a), 0.25)), V((r * 1.25 * math.cos(a), r * 1.25 * math.sin(a), 0.03)), V((l * math.cos(g), l * math.sin(g), -0.09))], [r * 0.5, r * 0.5, r * 0.36, 0.03]))
    return o


def spreading(d, seed, fork, r0, limbs, crown, npts, tips, cards_n, size, cells, out_k, hang, seedr, tile, lean=(0, 0), nc=None):
    """a tree on one trunk that forks into a few long limbs under a wide crown"""
    rg = random.Random(seed); s = Sk(); (cx, cy, cz), (rx, ry, rz) = crown; lx, ly = lean
    top = s.line([(0, 0, -0.35), (0.05 * lx, 0.1 * ly, 0.5), (0.5 * lx + 0.05, 0.5 * ly - 0.04, fork * 0.55), (lx, ly, fork)], None, r0, r0 * 0.76); seeds = []
    for k in range(limbs):
        a = 2 * math.pi * (k + rg.uniform(-0.22, 0.22)) / limbs + 0.5; u, v = math.cos(a), math.sin(a); st = top - (k % 3); w = rg.uniform(0.85, 1.12); n0 = len(s.p); q = s.p[st]; hh = cz - rz * 0.35 - fork; b = rg.uniform(-0.35, 0.35)
        s.line([(q.x + 0.35 * w * u, q.y + 0.35 * w * v, q.z + hh * 0.30), (q.x + rx * 0.27 * w * u, q.y + ry * 0.27 * w * v, q.z + hh * 0.68), (cx + rx * 0.5 * w * (u - b * v), cy + ry * 0.5 * w * (v + b * u), cz - rz * 0.3 + rg.uniform(-0.2, 0.3))], st, r0 * rg.uniform(0.48, 0.62), r0 * 0.22); seeds += range(n0 + 4, len(s.p))
    colonize(s, seeds, cloud(rg, npts, crown[0], (rx * 0.92, ry * 0.92, rz * 0.9), lo=-0.45, inner=0.3), rg=rg, kill=0.75, step=0.36); kids = girth(s, tips, r0 * 0.5)
    skin = cloud(rg, 400, crown[0], (rx * 0.93, ry * 0.93, rz * 0.92), lo=-0.5, inner=0.7, lumps=[((1, .5, .2), .12), ((-1, .3, .4), .10), ((0, -1, .1), .12)]); N = cards_n if d else (nc or 80)
    cd = leafcards(rg, s, kids if d else [[1]] * len(s.p), crown, N, size if d else size * 1.7, cells, out_k, skin[:cards_n * 3 // 4] if d else skin, hang)
    lob = lambda i, a: 1 + 0.06 * math.sin(3 * a + i * 0.1 + seed) + 0.035 * math.sin(5 * a - i * 0.17)
    return dict(s=s, kids=kids, extra=flare(rg, r0, 6, r0 * 2.6), thick=0.04 if d else 0.07, cards=cd, crown=crown, hi_tris=2400 if d else 240, seg_thin=5 if d else 3, tile=tile, lob=lob, minr=0.012 if d else 0.2)


SP = {'Ficus': (ficus, 'FicusBark', 'FicusLeaves'),
      'Jacaranda': (lambda d: spreading(d, 31, 2.7, 0.25, 4, ((0.3, 0.1, 6.5), (3.6, 3.5, 2.0)), 330, 0.011, 430, 1.25, (0, 1, 2, 3, 0, 3), 0.35, 0.05, 0, 0.5, (0.35, 0.12)), 'JacBark', 'JacarandaLeaves'),
      'Plane': (lambda d: spreading(d, 37, 3.4, 0.31, 4, ((0.1, 0, 7.6), (4.0, 3.9, 2.7)), 420, 0.012, 520, 1.4, (0, 1, 2, 3), 0.40, 0.12, 0, 0.6, (0.1, 0.05), 95), 'EucBark', 'PlaneLeaves')}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); M = {}; st = C + 'street/'; tr = C + 'trees/'
    for k, a in (('FicusLeaves', ficus_leaves()), ('JacarandaLeaves', jac_leaves()), ('PlaneLeaves', tipu_leaves())):
        print(k, 'covers %.2f' % (a[..., 3] > 110).mean()); M[k] = material(k, a, alpha=True, rough=0.62 if k == 'FicusLeaves' else 0.75); M[k].use_backface_culling = False
        if RD: b = Image.new('RGB', a.shape[:2], '#9ab'); im = Image.fromarray(a); b.paste(im, (0, 0), im); os.makedirs(RD, exist_ok=True); b.save(RD + '/' + k + '.jpg')
    for k, a in (('FicusBark', bark(tr + 'chinese_hackberry_bark_col.jpg', tr + 'chinese_hackberry_bark_nor.jpg', (150, 143, 131), 0.35, 1.15)), ('JacBark', bark(np.load(tr + 'jacaranda_tree_branches_diff.npy'), tr + 'bark_brown_02_nor.jpg', (126, 116, 103), 0.45)), ('EucBark', bark(tr + 'bark_brown_02_col.jpg', tr + 'bark_brown_02_nor.jpg', (118, 109, 97), 0.45))): M[k] = material(k, *a, rough=0.92)
    obs = []
    for n, (fn, b, l) in SP.items():
        for d in (True, False): obs.append(tree(n + ('' if d else 'L'), mats=[M[b], M[l]], **fn(d))); print(obs[-1].name, 'faces', len(obs[-1].data.polygons), 'size', [round(x, 2) for x in obs[-1].dimensions], 'top', obs[-1]['height'])
    for o in obs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_extras=True, export_yup=True, export_materials='EXPORT', export_image_format='WEBP', export_image_quality=86, export_normals=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
    print('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')
    if RD: render(obs)


def render(obs):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1900, 900; w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.62, 0.72, 0.86, 1)
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 4; sun.rotation_euler = (math.radians(45), 0, math.radians(35)); sc.collection.objects.link(sun); bpy.ops.mesh.primitive_plane_add(size=200); cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
    x = 0
    for o in obs: o.location = (x, 0 if o.name[-1] != 'L' else 22, 0); x += 9.5 if o.name[-1] == 'L' else 0
    def shot(n, c, t, lens): cam.location = c; cam.data.lens = lens; cam.rotation_euler = (V(t) - V(c)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = RD + '/' + n + '.jpg'; sc.render.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True)
    shot('trees', (9.5, -21, 2.2), (9.5, 0, 4.4), 24); sc.render.resolution_x = 950
    for i, n in enumerate(('f', 'j', 'p')): shot('trunk_' + n, (9.5 * i + 1.6, -4.4, 1.6), (9.5 * i, 0, 1.9), 26)


main()

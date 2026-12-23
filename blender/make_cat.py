"""The street cats: city/assets/cat.glb (tools/test/bvenv/bin/python blender/make_cat.py [--renders DIR]).

One cat (a body made of soft forms melted together, a skeleton of 26 bones), five coats of its own size in city/assets/tex/cat_<k>.jpg
(ginger, grey tabby, black, black and white, calico), and its moves, made here from where the paws stand (idle, walk, run, sit,
lie, lick, stretch, meow). The fur is shells: the skin again a little further out, FUR times; how far out a corner is, is in the
vertex colour's red, and the game throws away what isn't a hair (tlvCats in city/index.html). The faces go shell by shell, so a phone can draw fewer.
Axes: the cat looks to -y here (+z in the game), z up, metres."""
import bpy, bmesh, sys, os, math, numpy as np
from mathutils import Matrix, Vector, Quaternion
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); A = os.path.join(ROOT, 'city', 'assets')
REN = sys.argv[sys.argv.index('--renders') + 1] if '--renders' in sys.argv else None
FUR = 5; HAIR = 0.0075; FPS = 24; TEX = 512
COATS = ('ginger', 'tabby', 'black', 'tuxedo', 'calico')

# ------------------------------------------------ the skeleton: name: (parent, head, tail) in (x, forward, up)
B = {'hips': (None, (0, -.150, .212), (0, -.070, .218)), 'spine': ('hips', (0, -.070, .218), (0, .025, .214)), 'chest': ('spine', (0, .025, .214), (0, .118, .222)), 'neck': ('chest', (0, .118, .222), (0, .176, .272)), 'head': ('neck', (0, .176, .272), (0, .262, .272))}
for k, (a, b) in enumerate((((-.185, .222), (-.252, .212)), ((-.252, .212), (-.322, .186)), ((-.322, .186), (-.390, .170)), ((-.390, .170), (-.462, .178)))): B['tail%d' % (k + 1)] = ('hips' if k == 0 else 'tail%d' % k, (0,) + a, (0,) + b)
for s, x in (('L', 1), ('R', -1)):
    B['ear' + s] = ('head', (.026 * x, .186, .302), (.035 * x, .180, .340))
    P = [(.034 * x, .098, .196), (.040 * x, .062, .124), (.038 * x, .088, .040), (.038 * x, .118, .010)]
    for k, nm in enumerate(('fu', 'fl', 'fp')): B[nm + s] = ('chest' if k == 0 else ('fu', 'fl')[k - 1] + s, P[k], P[k + 1])
    P = [(.036 * x, -.148, .188), (.048 * x, -.086, .122), (.044 * x, -.176, .068), (.044 * x, -.152, .016), (.044 * x, -.108, .010)]
    for k, nm in enumerate(('hu', 'hl', 'hm', 'hp')): B[nm + s] = ('hips' if k == 0 else ('hu', 'hl', 'hm')[k - 1] + s, P[k], P[k + 1])
NAMES = list(B); W3 = lambda p: Vector((p[0], -p[1], p[2]))


# ------------------------------------------------ the body: soft forms (a field; what is inside it is cat)
def capsule(X, a, b, r0, r1, sx=1.0):
    a, b = np.array(a), np.array(b); d = b - a; L2 = (d ** 2).sum(); t = np.clip(((X - a) @ d) / L2, 0, 1); q = X - a - t[..., None] * d; q = q * np.array([1 / sx, 1, 1]); return np.sqrt((q ** 2).sum(-1)) - (r0 + (r1 - r0) * t)


def ell(X, c, r, rx=0.0):
    q = X - np.array(c); cs, sn = math.cos(rx), math.sin(rx); q = np.stack([q[..., 0], q[..., 1] * cs + q[..., 2] * sn, -q[..., 1] * sn + q[..., 2] * cs], -1); r = np.array(r); k = np.sqrt(((q / r) ** 2).sum(-1)); return (k - 1) * r.min() * 0.5 + (k - 1) * r.mean() * 0.5


def smin(a, b, k): h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)


def field(X):
    X = X.copy(); X[..., 0] = np.abs(X[..., 0]); f = ell(X, (0, .055, .196), (.050, .092, .062), .06)                    # (the ribs)
    f = smin(f, ell(X, (0, -.045, .194), (.045, .095, .052)), .03); f = smin(f, ell(X, (0, -.135, .196), (.050, .066, .058)), .03); f = smin(f, ell(X, (0, -.03, .170), (.036, .085, .036)), .03)
    f = smin(f, capsule(X, (0, .105, .212), (0, .178, .266), .046, .036), .03)                                              # (the neck)
    f = smin(f, ell(X, (.032, .092, .178), (.026, .040, .054), -.35), .02); f = smin(f, ell(X, (.036, -.130, .164), (.027, .052, .058), .5), .022)        # (shoulders, thighs)
    h = ell(X, (0, .190, .276), (.041, .043, .037)); h = smin(h, ell(X, (.024, .200, .262), (.020, .026, .022)), .014); h = smin(h, ell(X, (0, .222, .262), (.021, .024, .017)), .014); h = smin(h, ell(X, (.0095, .236, .256), (.0115, .012, .0095)), .007)
    h = smin(h, ell(X, (0, .232, .247), (.010, .012, .007)), .007); h = smin(h, ell(X, (0, .230, .272), (.0095, .017, .008), .35), .008); h = np.maximum(h, -ell(X, (.0203, .2275, .2820), (.0095, .0092, .0076)) - .0005)           # (the face, the eyes' hollows)
    f = smin(f, h, .016)
    for a, b, r0, r1, k in (((.036, .098, .190), (.040, .062, .124), .024, .0165, .016), ((.040, .062, .124), (.038, .088, .042), .0165, .0112, .008), ((.038, .088, .042), (.038, .098, .018), .0112, .0125, .008),
                            ((.036, -.140, .180), (.047, -.088, .124), .030, .0205, .018), ((.047, -.090, .124), (.044, -.174, .070), .0200, .0112, .010), ((.044, -.174, .070), (.044, -.152, .020), .0108, .0112, .006)):
        f = smin(f, capsule(X, a, b, r0, r1), k)
    for c in ((.038, .108, .0125), (.044, -.132, .0125)):       # (the paws: four toes each)
        f = smin(f, ell(X, c, (.0155, .024, .0125)), .006)
        for q in (-.0105, -.0036, .0036, .0105): f = smin(f, ell(X, (c[0] + q, c[1] + .017 - abs(q) * .45, .0092), (.0052, .0095, .0082)), .0025)
    T = [(-.170, .224, .017), (-.252, .212, .0135), (-.322, .186, .0125), (-.390, .170, .0115), (-.458, .178, .0085)]
    for (a, b) in zip(T[:-1], T[1:]): f = smin(f, capsule(X, (0, a[0], a[1]), (0, b[0], b[1]), a[2], b[2]), .008)
    tz = np.clip((X[..., 2] - .296) / .046, -.4, 1); cone = lambda dx, w, d, cy: (np.sqrt(((X[..., 0] - .0265 - dx - .009 * tz) / (w * (1 - tz) + .0012)) ** 2 + ((X[..., 1] - cy + .006 * tz) / (d * (1 - tz) + .0012)) ** 2) - 1) * (d * (1 - tz) + .0012)
    e = np.maximum(np.maximum(cone(0, .0190, .0085, .186), np.maximum(X[..., 2] - .3425, .290 - X[..., 2])), -cone(.001, .0135, .0085, .1945)); f = smin(f, e, .007)     # (the ears, hollow at the front)
    return f


def body(step=.0034):
    """marching the field by cubes cut in six tetrahedra, then thinned"""
    xs, ys, zs = np.arange(-.072, .0721, step), np.arange(-.482, .272, step), np.arange(-.006, .364, step); G = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1); F = np.concatenate([field(G[i:i + 8]) for i in range(0, len(xs), 8)])
    n = F.shape; idx = lambda i, j, k: (i * n[1] + j) * n[2] + k; I, J, K = np.meshgrid(*(np.arange(m - 1) for m in n), indexing='ij'); c = np.stack([idx(I + a, J + b, K + d) for a, b, d in ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))], -1).reshape(-1, 8)
    f = F.ravel(); g = G.reshape(-1, 3); s = f[c] < 0; c = c[s.any(1) & ~s.all(1)]; tris = []
    for t in ((0, 5, 1, 6), (0, 1, 2, 6), (0, 2, 3, 6), (0, 3, 7, 6), (0, 7, 4, 6), (0, 4, 5, 6)):
        T = c[:, t]; S = f[T] < 0; cnt = S.sum(1)
        for m in range(1, 15):
            ins = [q for q in range(4) if m >> q & 1]; out = [q for q in range(4) if q not in ins]; R = T[(S == np.array([q in ins for q in range(4)])).all(1)]
            if not len(R): continue
            e = lambda a, b: (R[:, a], R[:, b]); E = [[e(ins[0], o) for o in out]] if len(ins) == 1 else [[e(q, out[0]) for q in ins]] if len(ins) == 3 else [[e(ins[0], out[0]), e(ins[0], out[1]), e(ins[1], out[1])], [e(ins[0], out[0]), e(ins[1], out[1]), e(ins[1], out[0])]]
            for tr in E: tris.append(np.stack([np.stack([np.minimum(a, b), np.maximum(a, b)], -1) for a, b in tr], 1))
    Tn = np.concatenate(tris); ed, inv = np.unique(Tn.reshape(-1, 2), axis=0, return_inverse=True); a, b = ed.T; w = (f[a] / (f[a] - f[b]))[:, None]; V = g[a] * (1 - w) + g[b] * w; F3 = inv.reshape(-1, 3)
    P = V[F3]; nn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); gr = field(P.mean(1) + nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12) * .0012) - field(P.mean(1)); F3[gr < 0] = F3[gr < 0][:, ::-1]
    V = np.stack([V[:, 0], -V[:, 1], V[:, 2]], 1); F3 = F3[:, ::-1]; me = bpy.data.meshes.new('cat'); me.from_pydata(V.tolist(), [], F3.tolist()); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0006); bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if v.co.y > -.205], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('cat', me); bpy.context.scene.collection.objects.link(ob)
    vg = ob.vertex_groups.new(name='face'); vg.add([v.index for v in me.vertices if v.co.y > -.18 or v.co.z > .33], 1.0, 'REPLACE'); vg.add([v.index for v in me.vertices if v.co.y < -.18 or v.co.z < .028], .25, 'REPLACE')
    m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = 3600 / len(me.polygons); m.vertex_group = 'face'; m.vertex_group_factor = 1.0; bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='d'); ob.vertex_groups.clear(); return ob


def extras(ob):
    """the eyeballs, the whiskers, on the same mesh; part: 0 skin, 1 eyes, 2 whiskers"""
    bm = bmesh.new(); bm.from_mesh(ob.data); lay = bm.faces.layers.int.new('part')
    for x in (1, -1):
        r = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=.0091, matrix=Matrix.Translation((.0200 * x, -.2205, .2818))); [f.__setitem__(lay, 1) for f in {f for v in r['verts'] for f in v.link_faces}]
        for k in range(5):
            a = math.radians(-14 + 9 * k); p = Vector((.017 * x, -.238, .2555 + .0014 * (k - 2))); d = Vector((x * math.cos(a) * .92, -.18 + .10 * (k % 2), math.sin(a) * .8)).normalized(); n = Vector((0, .3, 1)).normalized() * .00032
            q = [bm.verts.new(p - n), bm.verts.new(p + n), bm.verts.new(p + d * .048 + Vector((0, .006, -.004)))]; [bm.faces.new(z).__setitem__(lay, 2) for z in (q, q[::-1])] if k < 0 else bm.faces.new(q).__setitem__(lay, 2)
    bm.to_mesh(ob.data); bm.free(); return ob


# ------------------------------------------------ weights: by the bones' lines, softened over the skin
def seg(P, a, b): a, b = np.array(a), np.array(b); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[:, None] * d, axis=1)


def weights(ob):
    me = ob.data; n = len(me.vertices); P = np.empty(n * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3) * [1, -1, 1]; D = np.stack([seg(P, B[b][1], B[b][2]) for b in NAMES], 1)
    for k, b in enumerate(NAMES):
        leg = b[:-1] in ('fu', 'fl', 'fp', 'hu', 'hl', 'hm', 'hp', 'ear')
        if leg: D[:, k] += np.where(P[:, 0] * (1 if b[-1] == 'L' else -1) < -.002, 1.0, 0)
        if b[:2] in ('fu', 'hu'): D[:, k] = D[:, k] * 1.25 + np.clip(P[:, 2] - .185, 0, 1) * 1.5                        # (the back above the legs is the back's)
        if b in ('hips', 'spine', 'chest'): D[:, k] = np.maximum(D[:, k] - .022, .002) + np.clip(.150 - P[:, 2], 0, 1) * 1.6 + np.where((np.abs(P[:, 0]) > .02) & (P[:, 2] < .13), .2, 0)
        if b == 'head': D[:, k] = np.where(P[:, 1] > .178, D[:, k] * .3, D[:, k])
        if b[:3] == 'ear': D[:, k] += np.where(P[:, 2] < .306, .2, -.0)
        if b[:4] == 'tail': D[:, k] += np.where((P[:, 1] > -.178) | (P[:, 2] < .15), .3, 0)
    W = 1 / (D + .004) ** 5; W /= W.sum(1, keepdims=True); E = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2)
    for _ in range(3): S = W.copy(); c = np.ones(n); np.add.at(S, E[:, 0], W[E[:, 1]]); np.add.at(S, E[:, 1], W[E[:, 0]]); np.add.at(c, E.ravel(), 1); W = S / c[:, None]
    pt = np.zeros(len(me.polygons), int); me.attributes['part'].data.foreach_get('value', pt)
    for p in me.polygons:
        if pt[p.index]:
            for v in p.vertices: W[v] = 0; W[v, NAMES.index('head')] = 1
    o = np.argsort(-W, 1)[:, 4:]; np.put_along_axis(W, o, 0, 1); W[W < .02] = 0; W /= W.sum(1, keepdims=True); return W


# ------------------------------------------------ the coats: a colour for every point of the skin
def vn(P, f, seed):
    """soft noise in space (f: how fine along each axis)"""
    q = P * np.array(f); i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); h = lambda a: (np.sin((a @ np.array([127.1, 311.7, 74.7])) + seed * 19.19) * 43758.5453) % 1.0; r = 0
    for c in np.ndindex(2, 2, 2): r = r + h(i + np.array(c)) * np.prod(np.where(np.array(c) == 1, t, 1 - t), -1)
    return r


hx = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)]); mx = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[..., None]; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def coat(k, P, part):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; S = P[:, 0]; one = np.ones(len(P)); leg = ss(.15, .11, z) * (y > -.25); head = ss(.150, .172, y); tail = ss(-.19, -.215, y)
    belly = ss(.158, .135, z) * (1 - tail) * (1 - ss(.02, .045, x) * .6); muz = np.exp(-(((x - .008) / .017) ** 2 + ((y - .238) / .017) ** 2 + ((z - .252) / .011) ** 2)) * 1.6; streak = vn(P, (260, 46, 200), 3) * .6 + vn(P, (620, 110, 480), 5) * .4; warp = vn(P, (22, 22, 22), 8) * 2 - 1
    w2 = vn(P, (60, 34, 60), 12) * 2 - 1; band = lambda f, w: ss(.5 - w, .5 + w, .5 + .5 * np.sin(f)); stripes = band(y * 215 + warp * 4.6 + w2 * 1.6 + z * 34, .34) * ss(.12, .42, vn(P, (30, 40, 34), 21)) * (1 - leg) * (1 - head) * (1 - tail) * ss(.128, .165, z); stripes = np.maximum(stripes, leg * band(z * 330 + warp * 1.6, .3) * .8 * (z > .03)); stripes = np.maximum(stripes, tail * band(y * 190, .3))
    spine = np.exp(-(x / .010) ** 2) * ss(.20, .222, z) * (1 - head); stripes = np.maximum(stripes, spine)
    face = head * ss(.283, .296, z) * band(S * 620, .3) * (y > .17); face = np.maximum(face, head * (x > .026) * band(z * 520 - y * 160, .3) * (z < .285) * .8); stripes = np.maximum(stripes, face); white = np.zeros(len(P))
    if k == 0: c = mx(mx(one[:, None] * hx('#d08a4a'), hx('#9c5524'), stripes * .85), hx('#efd3ad'), np.maximum(belly, muz) * .9); eye, nose = '#c79a2c', '#d98a80'
    elif k == 1: c = mx(mx(one[:, None] * hx('#8d8272'), hx('#352e27'), stripes * .80), hx('#c9beac'), np.maximum(belly * .7, muz)); eye, nose = '#9fae46', '#9c5e52'
    elif k == 2: c = mx(one[:, None] * hx('#1b1918'), hx('#3a322c'), streak * .5 + .2 * belly); eye, nose = '#d2b23a', '#242021'
    elif k == 3:
        c = one[:, None] * hx('#1e1c1c'); blaze = head * np.exp(-(x / (.0035 + .020 * ss(.285, .25, z))) ** 2 * 1.0) * (z < .300); chest = ss(.085, .12, y) * ss(.215, .19, z + warp * .008) * ss(.034, .022, x); sock = ss(.052, .042, z + warp * .008) * (y > 0) + ss(.10, .088, z + warp * .01) * (y < 0) * (y > -.24)
        white = np.maximum.reduce([blaze, muz, chest * (1 - head * .2), sock, belly * ss(.030, .018, x)]); eye, nose = '#a8b84c', '#d98f8c'
    else:
        a, b = vn(P, (13, 13, 13), 31) + warp * .05, vn(P, (12, 12, 12), 57) + warp * .05; c = mx(mx(one[:, None] * hx('#efe9e0'), hx('#cc7a34'), ss(.50, .53, a) * (1 - stripes * .0)), hx('#23201f'), ss(.55, .58, b)); white = np.maximum.reduce([belly, muz, ss(.07, .06, z), leg * .0]); eye, nose = '#b6a83c', '#df9a94'
    c = mx(c, hx('#f1ece4'), ss(.35, .62, white)); c = c * (.80 + .36 * streak)[:, None]; c = c * (.86 + .14 * ss(0, .05, z))[:, None]
    inner = np.exp(-(((x - .0325) / .0105) ** 4 + ((z - .312) / .017) ** 4)) * ss(.180, .186, y) * (z > .300); c = mx(c, hx('#c9948a') if k != 2 else hx('#5a4440'), inner * .85)
    c = mx(c, hx(nose), ss(1.0, .7, np.sqrt((x / .0062) ** 2 + ((z - .2635) / .0040) ** 2)) * (y > .2405)); c = mx(c, hx('#2a2020'), ss(.0011, .0004, x) * (z < .2605) * (z > .249) * (y > .238) * .8); c = mx(c, hx('#3a2624'), ss(.0010, .0004, np.abs(z - .2495 - x * .12)) * (x < .013) * (y > .232) * .8)
    rim = np.sqrt(((x - .0205) / .0122) ** 2 + ((z - .2825) / .0098) ** 2); c = mx(c, hx('#1c1614') if k != 0 else hx('#5a3520'), ss(1.06, .94, rim) * (y > .212) * (part == 0))
    c = mx(c, hx('#b8807a') if k != 2 else hx('#2a2424'), ss(.0045, .0025, z) * (y > -.2))                               # (the pads under the paws)
    ex, ez = x - .0214, z - .2826; r = np.sqrt(ex ** 2 + ez ** 2); e = mx(one[:, None] * hx(eye), hx(eye) * .45, ss(.0050, .0085, r)); e = mx(e, hx('#0a0a0a'), ss(1.1, .85, np.sqrt((ex / .0021) ** 2 + (ez / .0062) ** 2))); e = mx(e, np.array([1., 1, 1]), ss(.0014, .0008, np.sqrt((ex + .0020 * 1) ** 2 + (ez - .0030) ** 2)) * .9); e = mx(e, hx('#101010'), (y < .222) * 1.0)
    c = np.where((part == 1)[:, None], e, c); return np.clip(np.where((part == 2)[:, None], hx('#f4f1ea') if k != 2 else hx('#8a8580'), c), 0, 1)


def textures(ob):
    """UVs, then each coat drawn into a picture (every texel knows its place on the skin)"""
    bpy.context.view_layer.objects.active = ob; ob.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=.006); bpy.ops.object.mode_set(mode='OBJECT')
    me = ob.data; me.calc_loop_triangles(); uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); N = TEX; pos = np.zeros((N, N, 3)); prt = np.full((N, N), -1); pt = np.zeros(len(me.polygons), int); me.attributes['part'].data.foreach_get('value', pt)
    for t in me.loop_triangles:
        q = uv[list(t.loops)] * N - .5; P = np.array([me.vertices[v].co for v in t.vertices]); lo, hi = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0), np.minimum(np.ceil(q.max(0)).astype(int) + 2, N)
        if (hi <= lo).any(): continue
        Y, X = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]]; d = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
        if abs(d) < 1e-9: continue
        a = ((q[1, 1] - q[2, 1]) * (X - q[2, 0]) + (q[2, 0] - q[1, 0]) * (Y - q[2, 1])) / d; b = ((q[2, 1] - q[0, 1]) * (X - q[2, 0]) + (q[0, 0] - q[2, 0]) * (Y - q[2, 1])) / d; c = 1 - a - b; m = np.minimum(np.minimum(a, b), c) > -.35 / max(1, abs(d) ** .5 * .25); free = m & ((prt[lo[1]:hi[1], lo[0]:hi[0]] < 0) | (np.minimum(np.minimum(a, b), c) >= 0))
        w = np.clip(np.stack([a, b, c], -1), 0, 1); w /= w.sum(-1, keepdims=True); pos[lo[1]:hi[1], lo[0]:hi[0]][free] = (w @ P)[free]; prt[lo[1]:hi[1], lo[0]:hi[0]][free] = pt[t.polygon_index]
    imgs = []
    for k, nm in enumerate(COATS):
        m = prt >= 0; a = np.zeros((N, N, 4), np.float32); a[..., 3] = 1; a[m, :3] = coat(k, pos[m] * [1, -1, 1], prt[m]); g = m.copy()
        for _ in range(8):       # (spread past the islands' edges)
            for ax, s in ((0, 1), (0, -1), (1, 1), (1, -1)): r = np.roll(g, s, ax) & ~g; a[r] = np.roll(a, s, ax)[r]; g |= r
        im = bpy.data.images.new('cat_' + nm, N, N); im.pixels.foreach_set(a.ravel()); im.filepath_raw = os.path.join(A, 'tex', 'cat_%s.jpg' % nm); im.file_format = 'JPEG'; bpy.context.scene.render.image_settings.quality = 90; im.save(quality=90); imgs.append(im)
    return imgs


def shells(ob, W):
    """the skin FUR times more, each further out: vertex colour red = how far (0 the skin, 1 the tips), green = is there hair here"""
    me = ob.data; n = len(me.vertices); P = np.empty(n * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); Nn = np.array([v.normal for v in me.vertices]); pt = np.zeros(len(me.polygons), int); me.attributes['part'].data.foreach_get('value', pt); uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    y, z, x = -P[:, 1], P[:, 2], np.abs(P[:, 0]); L = np.ones(n); L *= 1 - .75 * ss(.205, .232, y); L *= 1 - .6 * ss(.05, .02, z); L *= 1 - .62 * ss(.302, .312, z); L *= np.clip(np.sqrt((y - .2275) ** 2 * (y > .2) + (x - .0205) ** 2 + (z - .2825) ** 2 + (y <= .2) * 1) / .016, .1, 1); L *= 1 + .5 * ss(-.2, -.23, y); L = np.where((y > .238) & (np.abs(z - .2635) < .006) & (x < .008), .05, L)
    down = np.array([0, .55, -.35]); lie = Nn * .82 + down * (1 - np.abs(Nn @ (down / np.linalg.norm(down))))[:, None] * .7            # (the hair lies back and down)
    F = [tuple(p.vertices) for p in me.polygons]; Lp = [list(p.loop_indices) for p in me.polygons]; VV, FF, UU, CC, WW = [P], list(F), [uv[q] for q in Lp], [np.zeros(n)], [W]
    for s in range(1, FUR + 1):
        t = s / FUR; VV.append(P + lie * (HAIR * t * L)[:, None]); CC.append(np.full(n, t)); WW.append(W)
        for f, q, p in zip(F, Lp, pt):
            if p == 0: FF.append(tuple(v + n * s for v in f)); UU.append(uv[q])
    V = np.concatenate(VV); C = np.concatenate(CC); W = np.concatenate(WW); m2 = bpy.data.meshes.new('Cat'); m2.from_pydata(V.tolist(), [], FF); ul = m2.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv', np.concatenate(UU).ravel()); ca = m2.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.stack([C, np.tile(L, FUR + 1), C * 0, C * 0 + 1], 1).ravel().astype(np.float32))
    m2.polygons.foreach_set('use_smooth', [True] * len(FF)); o2 = bpy.data.objects.new('Cat', m2); bpy.context.scene.collection.objects.link(o2)
    used = np.zeros(len(V), bool); used[np.concatenate([np.array(f) for f in FF])] = True
    for k, b in enumerate(NAMES):
        g = o2.vertex_groups.new(name=b)
        for v in np.nonzero(W[:, k] > 0)[0]: g.add([int(v)], float(W[v, k]), 'REPLACE')
    bm = bmesh.new(); bm.from_mesh(m2); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not used[v.index]], context='VERTS'); bm.to_mesh(m2); bm.free(); bpy.data.objects.remove(ob); return o2, len(F)


# ------------------------------------------------ the moves
Rx = lambda a: Matrix.Rotation(a, 3, 'X'); Ry = lambda a: Matrix.Rotation(a, 3, 'Y'); Rz = lambda a: Matrix.Rotation(a, 3, 'Z'); rad = math.radians


class Pose:
    """D[b]: how a bone is turned from its rest, in the world; a bone not told follows its parent. up(a): the nose up by a degrees"""
    def __init__(s): s.D = {}; s.at = Vector((0, 0, 0)); s.loc = {}

    def turn(s, b, up=0.0, side=0.0, roll=0.0, on=None):
        """turned from its parent (or from `on`)"""
        s.D[b] = (s.get(B[b][0]) if on is None else on) @ Rz(rad(side)) @ Rx(rad(-up)) @ Ry(rad(roll))

    def get(s, b): return Matrix.Identity(3) if b is None else s.D[b] if b in s.D else s.get(B[b][0])

    def head(s, b):
        p = B[b][0]
        if p is None: return W3(B[b][1]) + s.at
        return s.head(p) + s.get(p) @ (W3(B[b][1]) - W3(B[p][1])) + s.loc.get(b, Vector((0, 0, 0)))

    def world(s, b, D, v): s.D[b] = D

    def leg(s, side, front, foot, fold=0.0, toe=0.0):
        """the paw's joint (wrist or heel end) at `foot` (forward, up): two bones bent to reach it, in the leg's own plane; fold: how far the paw hangs back, degrees"""
        n = ('fu', 'fl', 'fp') if front else ('hu', 'hl', 'hm', 'hp'); n = [q + side for q in n]; H = s.head(n[0]); x = W3(B[n[0]][1]).x
        ankle = Vector((H.x, -foot[0], foot[1]))
        if front: J = ankle; k3 = None
        else:       # (the hind foot's long bone first: heel over the toes, leaning by its rest angle and `fold`)
            m = W3(B[n[2]][2]) - W3(B[n[2]][1]); d = Rx(rad(fold)) @ m; J = ankle - d; s.D[n[2]] = Rx(rad(fold))
        a, b_ = (W3(B[n[0]][2]) - W3(B[n[0]][1])), (W3(B[n[1]][2]) - W3(B[n[1]][1])); la, lb = a.length, b_.length; v = J - H; v.x = 0; L = max(abs(la - lb) + .002, min(v.length, la + lb - .0008)); ang = math.atan2(v.z, -v.y)
        ca = math.acos(max(-1, min(1, (la * la + L * L - lb * lb) / (2 * la * L)))); bend = -1 if front else 1; ta = ang + bend * ca; K = Vector((0, -math.cos(ta), math.sin(ta))) * la; e = Vector((0, -math.cos(ang), math.sin(ang))) * L - K; tb = math.atan2(e.z, -e.y)
        ra, rb = math.atan2(a.z, -a.y), math.atan2(b_.z, -b_.y); s.D[n[0]] = Rx(-(ta - ra)); s.D[n[1]] = Rx(-(tb - rb))
        s.D[n[-1]] = Rx(rad(toe + (fold if front else 0)))

    def key(s, arm, fr):
        for b in NAMES:
            R = REST[b]; p = B[b][0]; l = R.inverted() @ s.get(p).inverted() @ s.get(b) @ R; q = l.to_quaternion(); pb = arm.pose.bones[b]
            if pb.rotation_quaternion.dot(q) < 0: q.negate()
            pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=fr)
            if b[:2] == 'fu': pb.location = R.inverted() @ s.get(p).inverted() @ s.loc.get(b, Vector((0, 0, 0))); pb.keyframe_insert('location', frame=fr)
            if p is None: pb.location = R.inverted() @ s.at; pb.keyframe_insert('location', frame=fr)


TAU = 2 * math.pi; sn = lambda t: math.sin(TAU * t); cs = lambda t: math.cos(TAU * t); F_FOOT, H_FOOT = (.092, .040), (-.152, .016)


def stand(p, br=0.0, dz=0.0):
    for s in 'LR': p.leg(s, True, (F_FOOT[0], F_FOOT[1])); p.leg(s, False, (H_FOOT[0], H_FOOT[1]))


def tail(p, ups, sides=(0, 0, 0, 0)):
    for k in range(4): p.turn('tail%d' % (k + 1), -ups[k], sides[k])


def step(ph, duty, stride, lift):
    """a paw along its round: (from its place forward, up, how far through the air 0..1 or None)"""
    ph %= 1
    if ph < duty: return stride * (.5 - ph / duty), 0.0, None
    t = (ph - duty) / (1 - duty); e = t * t * (3 - 2 * t); return stride * (-.5 + e), lift * math.sin(math.pi * t) ** 1.1, t


def m_idle(t): p = Pose(); p.at = Vector((0, 0, .001 * sn(t * 2))); p.turn('chest', .8 * sn(t * 2)); p.turn('neck', 6 + 2 * sn(t), 10 * sn(t) * abs(sn(t))); p.turn('head', -4, 22 * sn(t) * abs(sn(t)), 3 * sn(t)); stand(p); tail(p, (22, 18, -10, -28), [9 * sn(t * 2 - .13 * k) for k in range(4)]); p.turn('earL', 0, 12 * max(0, sn(t * 3)) ** 6); return p


def m_walk(t):
    p = Pose(); p.at = Vector((.004 * sn(t), 0, .0035 * cs(2 * t + .1) - .003)); p.turn('hips', 1.5 * sn(2 * t), 4 * sn(t), 3.5 * sn(t)); p.turn('spine', -1.5 * sn(2 * t), -3 * sn(t)); p.turn('chest', 1.5 * sn(2 * t + .25), -4 * sn(t), -5 * sn(t + .1)); p.turn('neck', -10 + 2 * sn(2 * t), 3 * sn(t)); p.turn('head', 8 - 2 * sn(2 * t), 1.5 * sn(t))
    for s, h in (('L', 0.0), ('R', .5)):
        f, u, a = step(t + h + .75, .64, .215, .030); p.leg(s, True, (F_FOOT[0] + f + .004, F_FOOT[1] + u), 0 if a is None else 70 * math.sin(math.pi * min(1, a * 1.25)) ** 1.0 if a < .8 else 0); f, u, a = step(t + h, .64, .215, .026); p.leg(s, False, (H_FOOT[0] + f, H_FOOT[1] + u), (f / .215) * -22 + (0 if a is None else 24 * math.sin(math.pi * a)), 0 if a is None else 30 * math.sin(math.pi * a))
    tail(p, (30, 14, -12, -20), [8 * sn(t - .12 * k) for k in range(4)]); return p


def m_run(t):
    """a gallop: the hind paws nearly together, the back opens and closes"""
    p = Pose(); c = cs(t); p.at = Vector((0, 0, .020 * sn(t + .15) + .004)); p.turn('hips', -16 * c + 2); p.turn('spine', 13 * c); p.turn('chest', 15 * c - 3); p.turn('neck', -20 - 9 * c); p.turn('head', 18 - 6 * c)
    for s, h in (('L', 0.0), ('R', .07)):
        f, u, a = step(t + .52 + h * 1.5, .30, .30, .050); p.leg(s, True, (F_FOOT[0] + f * 1.05 + .01, F_FOOT[1] + max(0, u + .012 * sn(t + .15))), 0 if a is None else 85 * math.sin(math.pi * min(1, a * 1.2)) if a < .83 else 0); f, u, a = step(t + .06 + h, .30, .33, .055); p.leg(s, False, (H_FOOT[0] + f + .02, H_FOOT[1] + max(0, u + .010 * sn(t + .15))), -26 * f / .33 + (0 if a is None else 34 * math.sin(math.pi * a)), 0 if a is None else 35 * math.sin(math.pi * a))
    tail(p, (12 + 10 * c, 6, -6, -10), [4 * sn(t - .1 * k) for k in range(4)]); p.turn('earL', -25); p.turn('earR', -25); return p


def sit_(p, br=0.0):
    """(sitting the shoulder blades slide down and the front legs stand straight)"""
    p.at = Vector((0, -.010, -.096)); p.turn('hips', 46 + br); p.turn('spine', -7); p.turn('chest', -17 - br)
    for s in 'LR': p.loc['fu' + s] = Vector((0, .004, -.042)); h = p.head('hu' + s); p.leg(s, False, (-h.y + .085, .014), -62); h = p.head('fu' + s); p.leg(s, True, (-h.y - .002, .038))
    tail(p, (-46, -6, 2, 2), (38, 46, 48, 44))


def m_sit(t): p = Pose(); sit_(p, .8 * sn(t * 2)); p.turn('neck', -8, 14 * sn(t) * abs(sn(t))); p.turn('head', -22 + 3 * sn(t * 2), 30 * sn(t) * abs(sn(t)), 5 * sn(t)); p.turn('tail4', -4, 44 + 18 * sn(t * 3)); p.turn('earR', 0, -14 * max(0, sn(t * 3 + .4)) ** 6); return p


def m_lie(t):
    """lying on its belly, the front paws out before it"""
    p = Pose(); p.at = Vector((0, 0, -.114 + .0012 * sn(t * 2))); p.turn('hips', 2); p.turn('spine', 5 + .8 * sn(t * 2)); p.turn('chest', 6); p.turn('neck', -2, 10 * sn(t)); p.turn('head', -12 + 3 * sn(t), 18 * sn(t) * abs(sn(t)))
    for s in 'LR':
        h = p.head('hu' + s); p.leg(s, False, (-h.y + .040, .014), -64); h = p.head('fu' + s); p.leg(s, True, (-h.y + .075, .016), -58)
    tail(p, (-20, -4, 10, 6), (30, 40, 42, 40 + 14 * sn(t * 2))); return p


def m_lick(t):
    """sitting, washing: a paw up to the mouth, the head to it and over the ear"""
    p = Pose(); sit_(p); k = sn(t * 3) * .5 + .5; p.turn('neck', -30, -6); p.turn('head', -44 + 13 * k, -10, -12); h = p.head('fuL'); m = p.head('head') + p.get('head') @ Vector((.0, -.064, -.030)); p.leg('L', True, (-m.y - .004, m.z - .030 + .016 * k), -28 + 30 * k);
    for b in ('fuL', 'flL', 'fpL'): p.D[b] = Rz(rad(-24)) @ p.D[b]
    return p


def m_stretch(t):
    """front down, tail end up, then up again; once"""
    e = lambda a, b: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, (t - a) / (b - a)))); k = e(.05, .35) * (1 - e(.72, 1.0)); p = Pose(); p.at = Vector((0, .035 * k, .004 * k)); p.turn('hips', -24 * k); p.turn('spine', -8 * k); p.turn('chest', 6 * k); p.turn('neck', 26 * k); p.turn('head', 14 * k)
    for s in 'LR': p.leg(s, True, (F_FOOT[0] + .105 * k, F_FOOT[1] - .018 * k), -52 * k); p.leg(s, False, (H_FOOT[0] - .012 * k, H_FOOT[1]))
    tail(p, (22 + 36 * k, 18 + 18 * k, -10 + 6 * k, -28 - 10 * k)); return p


def m_meow(t): p = m_idle(0); k = math.sin(math.pi * min(1, t * 1.3)) ** 2 if t < .77 else 0; p.turn('neck', 6 + 14 * k); p.turn('head', -4 + 20 * k, 0, 6 * k); tail(p, (50, 24, 0, -20 + 20 * k)); return p


MOVES = {'idle': (m_idle, 5.0, 1), 'walk': (m_walk, .82, 1), 'run': (m_run, .42, 1), 'sit': (m_sit, 6.0, 1), 'lie': (m_lie, 6.0, 1), 'lick': (m_lick, 2.4, 1), 'stretch': (m_stretch, 3.2, 0), 'meow': (m_meow, 1.2, 0)}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); global REST; sc = bpy.context.scene; sc.render.fps = FPS; ob = extras(body()); nv = len(ob.data.vertices); W = weights(ob); imgs = textures(ob); ob, nskin = shells(ob, W)
    ad = bpy.data.armatures.new('CatRig'); arm = bpy.data.objects.new('CatRig', ad); sc.collection.objects.link(arm); bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    for b, (p, h, t) in B.items():
        e = ad.edit_bones.new(b); e.head, e.tail = W3(h), W3(t)
        if p: e.parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); REST = {b.name: b.matrix_local.to_3x3() for b in ad.bones}; ob.parent = arm; ob.modifiers.new('a', 'ARMATURE').object = arm
    m = bpy.data.materials.new('cat_fur'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value = .85; ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = imgs[1]; nt.links.new(ti.outputs[0], bs.inputs['Base Color']); ob.data.materials.append(m)
    for b in arm.pose.bones: b.rotation_mode = 'QUATERNION'
    arm.animation_data_create(); acts = {}
    for nm, (fn, dur, loop) in MOVES.items():
        a = bpy.data.actions.new(nm); arm.animation_data.action = a; n = max(8, round(dur * FPS)) if dur < 1 else round(dur * 12)
        for i in range(n + 1): fn((i / n) % 1 if loop else i / n).key(arm, i * dur * FPS / n)
        acts[nm] = a
    for nm, a in acts.items():           # (what touches the ground: the lowest point of the skin on the way)
        arm.animation_data.action = a; lo = []
        for q in range(5): sc.frame_set(int(q / 5 * MOVES[nm][1] * FPS)); dg = bpy.context.evaluated_depsgraph_get(); em = ob.evaluated_get(dg).data; z = np.empty(len(em.vertices) * 3); em.vertices.foreach_get('co', z); z = z.reshape(-1, 3)[:nv]; lo.append([round(float(z[k, 2].min()) * 100, 1) for k in ((z[:, 1] < -.02), (z[:, 1] >= -.02))])
        print('  ', nm, 'lowest, front and back (cm)', lo)
    print('cat: skin', nskin, 'faces, all', len(ob.data.polygons))
    if REN: views(ob, arm, acts, imgs, ti)
    arm.animation_data.action = None
    for nm, a in acts.items(): tr = arm.animation_data.nla_tracks.new(); tr.name = nm; tr.strips.new(nm, 0, a).name = nm
    for b in arm.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0)
    ob.data.materials[0].node_tree.nodes.remove(ti); ob['skin'] = nskin * 3; ob['fur'] = FUR; out = os.path.join(A, 'cat.glb')
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=False, export_yup=True, export_extras=True, export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_apply=False, export_optimize_animation_size=True); print('cat.glb', os.path.getsize(out) // 1024, 'KB')


def views(ob, arm, acts, imgs, ti):
    """(pictures: every move at two moments; the coats)"""
    sc = bpy.context.scene; os.makedirs(REN, exist_ok=True); sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 64; sc.render.resolution_x, sc.render.resolution_y = 480, 360; sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.6, .7, .85, 1)
    nt = ti.id_data; bs = nt.nodes['Principled BSDF']; at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'Col'; sp = nt.nodes.new('ShaderNodeSeparateColor'); tc = nt.nodes.new('ShaderNodeUVMap'); vo = nt.nodes.new('ShaderNodeTexWhiteNoise'); vo.noise_dimensions = '2D'; sc_ = nt.nodes.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'; sc_.inputs[3].default_value = 640; fl = nt.nodes.new('ShaderNodeVectorMath'); fl.operation = 'FLOOR'; gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'
    [nt.links.new(a, b) for a, b in ((at.outputs[0], sp.inputs[0]), (tc.outputs[0], sc_.inputs[0]), (sc_.outputs[0], fl.inputs[0]), (fl.outputs[0], vo.inputs[0]), (vo.outputs[0], gt.inputs[0]), (sp.outputs[0], gt.inputs[1]), (gt.outputs[0], bs.inputs['Alpha']))]
    bpy.ops.mesh.primitive_plane_add(size=6); g = bpy.data.materials.new('g'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.42, .40, .37, 1); bpy.context.object.data.materials.append(g)
    l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = 3.2; l.rotation_euler = (.7, .3, .6); sc.collection.objects.link(l); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50

    def shot(nm, eye, to): cam.location = eye; cam.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(REN, nm + '.png'); bpy.ops.render.render(write_still=True)
    only = sys.argv[sys.argv.index('--moves') + 1].split(',') if '--moves' in sys.argv else list(MOVES)
    for nm in only:
        arm.animation_data.action = acts[nm]; d = MOVES[nm][1] * FPS
        for q, t in enumerate((.02, .3, .55, .8) if nm in ('walk', 'run') else (.12, .5)): sc.frame_set(int(t * d), subframe=(t * d) % 1); shot('%s%d' % (nm, q), (.95, -.42, .42), (0, .06, .14))
    arm.animation_data.action = acts['sit']; sc.frame_set(0)
    for k, im in enumerate(imgs): ti.image = im; shot('coat%d' % k, (.42, -.85, .42), (0, -.03, .21))
    arm.animation_data.action = acts['idle']; sc.frame_set(0)
    for k in (0, 3): ti.image = imgs[k]; shot('face%d' % k, (.10, -.62, .33), (0, -.2, .27))
    ti.image = imgs[1]


main()

"""The car's building kit: shapes (lathe, extrusion, tube, spring, stamped sheet, cast solid), a registry of named
parts with parents, pivots and motion, and the glTF writer.

Axes while building: x forward, y to the car's left, z up, metres, the origin on the ground midway between the four
wheels. In the file (and the game): x left, y up, z forward."""
import numpy as np, json, struct, zlib
import mapbox_earcut as earcut
import surf
from surf import fair, smax, smin, sstep, outline, poly_sd

# ---------------------------------------------------------------- the car's main points
XF, XR, RW, YW = 1.325, -1.325, .316, .775          # axles, tyre radius, wheel plane
WHEELS = {'FL': (XF, YW), 'FR': (XF, -YW), 'RL': (XR, YW), 'RR': (XR, -YW)}


class Geo:
    """Triangles; n is None where the normals are to be worked out from the faces."""
    def __init__(s, v, t, n=None): s.p = [(np.asarray(v, float), np.asarray(t, int).reshape(-1, 3), n)]
    @staticmethod
    def of(p): r = Geo.__new__(Geo); r.p = p; return r
    def __add__(s, o): r = Geo.__new__(Geo); r.p = s.p + o.p; return r
    def _map(s, M, d=(0, 0, 0)):
        M = np.asarray(M, float); f = np.linalg.det(M) < 0; I = np.linalg.inv(M).T; r = Geo.__new__(Geo); r.p = []
        for v, t, n in s.p:
            if n is not None: n = n @ I.T; n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            r.p.append((v @ M.T + np.asarray(d, float), t[:, ::-1] if f else t, n))
        return r
    def at(s, x=0, y=0, z=0): return s._map(np.eye(3), (x, y, z))
    def rot(s, ax, deg, c=(0, 0, 0)):
        a = np.radians(deg); ca, sa = np.cos(a), np.sin(a)
        M = {'x': [[1, 0, 0], [0, ca, -sa], [0, sa, ca]], 'y': [[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]], 'z': [[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]}[ax]
        c = np.array(c, float); return s.at(*-c)._map(M, c)
    def scale(s, x, y=None, z=None): return s._map(np.diag([x, x if y is None else y, x if z is None else z]))
    def flip(s): return s._map(np.diag([1, -1, 1]))          # the other side of the car
    def aim(s, a, b):
        """From the z axis (z = 0 at a) to the line a -> b."""
        a, b = np.array(a, float), np.array(b, float); w = b - a; w /= np.linalg.norm(w)
        h = np.array([1., 0, 0]) if abs(w[0]) < .8 else np.array([0, 1., 0]); u = np.cross(h, w); u /= np.linalg.norm(u); return s._map(np.column_stack([u, np.cross(w, u), w]), a)
    def bounds(s): V = np.vstack([p[0] for p in s.p]); return V.min(0), V.max(0)
    def tris(s): return sum(len(p[1]) for p in s.p)


def join(gs):
    r = Geo.__new__(Geo); r.p = [q for g in gs for q in g.p]; return r


# ---------------------------------------------------------------- shapes
def lathe(prof, segs=48, axis='z', a0=0, a1=360):
    """(r, h) points turned about an axis; the outside is to the right of the direction of travel for h rising."""
    p = np.asarray(prof, float); full = a1 - a0 >= 360; m = len(p); a = np.radians(np.linspace(a0, a1, segs, endpoint=not full)); n = len(a)
    V = np.stack([p[:, 0] * np.cos(a)[:, None], p[:, 0] * np.sin(a)[:, None], np.broadcast_to(p[:, 1], (n, m))], -1).reshape(-1, 3)
    i, j = [q.ravel() for q in np.meshgrid(np.arange(n if full else n - 1), np.arange(m - 1), indexing='ij')]; k = (i + 1) % n
    t = np.vstack([np.column_stack([i * m + j, k * m + j, k * m + j + 1]), np.column_stack([i * m + j, k * m + j + 1, i * m + j + 1])])
    v0 = V[t]; ar = np.linalg.norm(np.cross(v0[:, 1] - v0[:, 0], v0[:, 2] - v0[:, 0]), axis=1); g = Geo(V, t[ar > 1e-12])
    return g if axis == 'z' else g.rot('x', -90) if axis == 'y' else g.rot('y', 90)


def cyl(r, h, bev=.0015, segs=32, axis='z', r2=None, hole=0):
    """A cylinder from 0 to h along the axis with bevelled rims (r2: its far end's radius; hole: bored through)."""
    r2 = r if r2 is None else r2; b = min(bev, h / 3, r / 2)
    pr = [(hole, 0), (r - b, 0), (r, b), (r2, h - b), (r2 - b, h), (hole, h)] + ([(hole, 0)] if hole else [])
    return lathe(pr, segs, axis)


def smooth_path(pts, n=12):
    """A curve through the points (centripetal enough for hoses)."""
    from scipy.interpolate import PchipInterpolator, CubicSpline
    P = np.asarray(pts, float); s = np.r_[0, np.cumsum(np.sqrt(np.linalg.norm(np.diff(P, axis=0), axis=1)))]
    u = np.linspace(0, s[-1], (len(P) - 1) * n + 1); return CubicSpline(s, P)(u)


def bend(pts, r, n=7):
    """A path of straight runs with rounded bends of radius r (bent pipes)."""
    P = np.asarray(pts, float); out = [P[0]]
    for a, b, c in zip(P[:-2], P[1:-1], P[2:]):
        da, dc = a - b, c - b; la, lc = np.linalg.norm(da), np.linalg.norm(dc); da /= la; dc /= lc
        half = np.arccos(np.clip(da @ dc, -1, 1)) / 2
        if half > 1.55: out.append(b); continue
        t = min(r / np.tan(half), .48 * la, .48 * lc); rr = t * np.tan(half); bis = (da + dc) / np.linalg.norm(da + dc); ctr = b + bis * rr / np.sin(half)
        u0 = b + da * t - ctr; u1 = b + dc * t - ctr; w = np.arccos(np.clip(u0 @ u1 / rr ** 2, -1, 1))
        for s in np.linspace(0, 1, n): out.append(ctr + (np.sin((1 - s) * w) * u0 + np.sin(s * w) * u1) / max(np.sin(w), 1e-9))
    out.append(P[-1]); return np.array(out)


def sweep(path, sec, closed=False, up=None, caps=True, scale=None, sec_closed=True):
    """A 2D section (a, b) drawn along a path, kept from twisting (b points along `up` when given)."""
    P = np.asarray(path, float); S = np.asarray(sec, float); n, m = len(P), len(S)
    T = np.empty_like(P); T[1:-1] = P[2:] - P[:-2]
    if closed: T[0] = P[1] - P[-1]; T[-1] = P[0] - P[-2]
    else: T[0] = P[1] - P[0]; T[-1] = P[-1] - P[-2]
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12)
    if up is not None:
        U = np.broadcast_to(np.asarray(up, float), P.shape); B = U - (U * T).sum(1, keepdims=True) * T; B /= np.linalg.norm(B, axis=1, keepdims=True)
    else:
        h = np.eye(3)[np.argmin(np.abs(T[0]))]; b = h - (h @ T[0]) * T[0]; b /= np.linalg.norm(b); B = [b]
        for i in range(1, n): b = b - (b @ T[i]) * T[i]; b = b / np.linalg.norm(b); B.append(b)
        B = np.array(B)
        if closed:                                          # share out the twist left at the seam
            A = np.cross(T, B); e = np.arctan2(B[-1] @ A[0], B[-1] @ B[0]); w = -e * np.linspace(0, 1, n)[:, None]; B = B * np.cos(w) + np.cross(T, B) * np.sin(w) * -1
    A = np.cross(B, T); k = np.ones(n) if scale is None else np.asarray(scale, float)
    V = (P[:, None] + (A[:, None] * S[None, :, :1] + B[:, None] * S[None, :, 1:]) * k[:, None, None]).reshape(-1, 3)
    i, j = [q.ravel() for q in np.meshgrid(np.arange(n if closed else n - 1), np.arange(m if sec_closed else m - 1), indexing='ij')]; i2, j2 = (i + 1) % n, (j + 1) % m
    F = [np.column_stack([i * m + j, i * m + j2, i2 * m + j2]), np.column_stack([i * m + j, i2 * m + j2, i2 * m + j])]
    if caps and not closed and sec_closed:
        c = tri2d([S]); F += [c[:, ::-1], c + (n - 1) * m]
    ar = .5 * np.sum(S[:, 0] * np.roll(S[:, 1], -1) - S[:, 1] * np.roll(S[:, 0], -1)); t = np.vstack(F)
    # (A, B, T is right handed or not: orient by the signed volume)
    c = V[t]; vol = np.einsum('ij,ij->i', c[:, 0], np.cross(c[:, 1], c[:, 2])).sum()
    if sec_closed and vol < 0: t = t[:, ::-1]
    return Geo(V, t)


def circle(r, n=12, ry=None):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); return np.column_stack([r * np.cos(a), (r if ry is None else ry) * np.sin(a)])


def rrect(w, h, r, n=4):
    """A rounded rectangle, counter-clockwise."""
    r = min(r, w / 2 - 1e-5, h / 2 - 1e-5); out = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        q = np.radians(np.linspace(a, a + 90, n)); out.append(np.column_stack([cx + r * np.cos(q), cy + r * np.sin(q)]))
    return np.vstack(out)


def tube(path, r, segs=12, closed=False, caps=True, scale=None): return sweep(path, circle(r, segs), closed, None, caps, scale)


def hose(pts, r, segs=14, n=10, ribs=0): 
    P = smooth_path(pts, n)
    if ribs:
        P = smooth_path(pts, max(n, int(ribs * 5 / (len(pts) - 1)))); k = np.linspace(0, ribs * 2 * np.pi, len(P)); return tube(P, r, segs, scale=1 + .09 * np.sign(np.cos(k)) * np.abs(np.cos(k)) ** .6)
    return tube(P, r, segs)


def helix(R, r, turns, h, segs=10, per=28, r_end=None):
    """A coil spring from z = 0 to h: the last three quarters of a turn at each end lie flat, as ground ends do."""
    n = int(turns * per) + 1; a = np.linspace(0, turns * 2 * np.pi, n); u = np.linspace(0, turns, n)
    z = np.interp(u, [0, .75, turns - .75, turns], [0, .012 / h * h * .5, h - r * 2 - .006, h - r * 2]); z = z + r
    q = R if r_end is None else np.interp(u, [0, .9, turns - .9, turns], [r_end, R, R, r_end]); return tube(np.column_stack([q * np.cos(a), q * np.sin(a), z]), r, segs)


def tri2d(rings):
    V = np.vstack(rings).astype(np.float64); ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
    t = earcut.triangulate_float64(V, ends).reshape(-1, 3).astype(int); c = V[t]
    e, g = c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]; f = e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0] < 0; t[f] = t[f][:, ::-1]; return t


def _off(p, d):
    """A closed ring moved inward by d (mitred)."""
    a = np.roll(p, 1, 0); b = np.roll(p, -1, 0); e0 = p - a; e1 = b - p
    n0 = np.column_stack([-e0[:, 1], e0[:, 0]]) / np.maximum(np.linalg.norm(e0, axis=1, keepdims=True), 1e-9); n1 = np.column_stack([-e1[:, 1], e1[:, 0]]) / np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-9)
    m = n0 + n1; m /= np.maximum((m * m).sum(1, keepdims=True), .5) / 2; return p + m * d


def ext(pts, h, bev=.002, holes=(), axis='z', steps=2):
    """A flat outline (counter-clockwise or not) drawn out to thickness h with rounded edges and holes."""
    area = lambda p: np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1))
    R = [np.asarray(pts, float)] + [np.asarray(q, float) for q in holes]; R = [r if (area(r) > 0) == (i == 0) else r[::-1] for i, r in enumerate(R)]
    b = min(bev, h / 2.01); lev = [(b * (1 - np.sin(a)), b * (1 - np.cos(a))) for a in np.linspace(0, np.pi / 2, steps + 1)] if b > 0 else [(0, 0)]
    # (inset, z): bottom cap edge .. bottom side .. top side .. top cap edge
    L = [(i, z) for i, z in lev] + [(i, h - z) for i, z in lev[::-1]]
    V, T, base = [], [], 0; N = sum(len(r) for r in R)
    for ins, z in L: V.append(np.vstack([np.column_stack([_off(r, ins), np.full(len(r), z)]) for r in R]))
    for l in range(len(L) - 1):
        o = 0
        for r in R:
            k = np.arange(len(r)); k2 = (k + 1) % len(r); a, c = l * N + o, (l + 1) * N + o; T += [np.column_stack([a + k, a + k2, c + k2]), np.column_stack([a + k, c + k2, c + k])]; o += len(r)
    c = tri2d([V[0][:, :2][sum(len(q) for q in R[:i]):sum(len(q) for q in R[:i + 1])] for i in range(len(R))]); T += [c[:, ::-1], c + (len(L) - 1) * N]
    g = Geo(np.vstack(V), np.vstack(T)); return g if axis == 'z' else g._map([[0, 0, 1], [1, 0, 0], [0, 1, 0]]) if axis == 'x' else g._map([[1, 0, 0], [0, 0, -1], [0, 1, 0]])
    # axis 'x': the outline is (y, z), drawn toward +x; axis 'y': the outline is (x, z), drawn toward -y


def box(sx, sy, sz, r=.004, c=(0, 0, 0)):
    """A block with rounded edges, centred at c."""
    return ext(rrect(sx, sy, max(r, .0005), 3), sz, r * .9).at(c[0], c[1], c[2] - sz / 2)


def solid(F, lo, hi, h, keep=.3, it=3):
    """A cast part: the zero surface of a distance function, thinned out where it is flat; exact normals."""
    v, t = surf.mesh(F, lo, hi, h, it); return thin(v, t, F, keep)


def thin(v, t, F=None, keep=.3, border=True):
    if keep < 1 and len(t) > 200:
        import pyfqmr
        s = pyfqmr.Simplify(); s.setMesh(v, t.astype(np.int32)); s.simplify_mesh(target_count=int(len(t) * keep), aggressiveness=4, preserve_border=border, verbose=False); v, t, _ = s.getMesh(); v = np.asarray(v, float); t = np.asarray(t, int)
    if F is None: return Geo(v, t)
    return Geo(v, t, surf.normals(F, v))


# distance functions of simple solids (points P: n x 3)
def dbox(P, c, half, r=.005):
    q = np.abs(P - np.array(c)) - np.array(half) + r; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
def dcap(P, a, b, r, r2=None):
    a, b = np.array(a, float), np.array(b, float); d = b - a; s = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - s[:, None] * d, axis=1) - (r if r2 is None else r + (r2 - r) * s)
def dcyl(P, a, b, r, e=.002):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d = d / L; q = P - a; h = q @ d; rad = np.linalg.norm(q - h[:, None] * d, axis=1); x, y = rad - r + e, np.maximum(-h, h - L) + e
    return np.hypot(np.maximum(x, 0), np.maximum(y, 0)) + np.minimum(np.maximum(x, y), 0) - e
def turn(P, ax, deg, c=(0, 0, 0)):
    """Points in the frame of a shape that is turned by deg about c."""
    a = np.radians(-deg); ca, sa = np.cos(a), np.sin(a); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[ax]; Q = P - np.array(c); R = Q.copy(); R[:, i] = Q[:, i] * ca - Q[:, j] * sa; R[:, j] = Q[:, i] * sa + Q[:, j] * ca; return R + np.array(c)


def sheet(f, x0, x1, y0, y1, step, holes=(), edge=None, t=.0015, keep=.35):
    """A stamped panel: height f(x, y) over a rectangle, with holes (each a function of x, y, negative inside) and an
    outer edge (positive outside). It has two sides and a rim."""
    xs = np.linspace(x0, x1, max(2, int(round((x1 - x0) / step)) + 1)); ys = np.linspace(y0, y1, max(2, int(round((y1 - y0) / step)) + 1)); X, Y = np.meshgrid(xs, ys, indexing='ij'); a, b = X.shape
    v = np.column_stack([X.ravel(), Y.ravel(), np.zeros(X.size)]); i, j = [q.ravel() for q in np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij')]; q = i * b + j
    T = np.vstack([np.column_stack([q, q + b, q + b + 1]), np.column_stack([q, q + b + 1, q + 1])]); tag = np.zeros(len(T), int)
    for h, sg in [(h, 1) for h in holes] + ([(edge, -1)] if edge else []):
        ph = h(v[:, 0], v[:, 1]) * sg; ph = np.where(np.abs(ph) < 1e-6, 1e-6, ph); v, T, tag, s = surf.split(v, T, tag, ph); T = T[s > 0]; tag = tag[s > 0]
    v[:, 2] = f(v[:, 0], v[:, 1]); v, T, _ = surf.compact(v, T)
    if keep < 1: g = thin(v, T, None, keep).p[0]; v, T = g[0], g[1]
    e = 5e-4; X, Y = v[:, 0], v[:, 1]; n = np.column_stack([-(f(X + e, Y) - f(X - e, Y)) / (2 * e), -(f(X, Y + e) - f(X, Y - e)) / (2 * e), np.ones(len(v))]); n /= np.linalg.norm(n, axis=1, keepdims=True)
    B = surf.boundary(T); k = len(v); rim = np.vstack([np.column_stack([B[:, 1], B[:, 0], B[:, 0] + k]), np.column_stack([B[:, 1], B[:, 0] + k, B[:, 1] + k])])
    return Geo(v, T, n) + Geo(v - n * t, T[:, ::-1], -n) + Geo(np.vstack([v, v - n * t]), rim)


def bolt(d=.008, h=.0055, washer=True, segs=6):
    """A flanged hexagon head at the origin, pointing up z."""
    r = d * .87; a = np.radians(np.arange(6) * 60); g = ext(np.column_stack([r * np.cos(a), r * np.sin(a)]), h, .0008, steps=1)
    return g.at(0, 0, .0012) + cyl(d * 1.15, .0016, .0005, 20) if washer else g


def clamp(r, w=.010, axis='z'):
    """A worm-drive hose clamp about the axis."""
    g = lathe([(r + .0002, -w / 2), (r + .0012, -w / 2), (r + .0012, w / 2), (r + .0002, w / 2)], 30) + box(.014, .010, w * 1.1, .002, (r + .005, 0, 0)) + cyl(.0035, .016, .0008, 10, 'y').at(r + .006, -.012, 0)
    return g if axis == 'z' else g.rot('y', 90) if axis == 'x' else g.rot('x', 90)


def text(s, size, depth=.0006):
    """Raised letters in the xy plane, centred (Blender's own font)."""
    import bpy
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth / 2; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 3
    o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles()
    v = np.array([q.co[:] for q in me.vertices]); t = np.array([q.vertices[:] for q in me.loop_triangles]); bpy.data.objects.remove(o); return Geo(v, t).at(0, 0, depth / 2)


# ---------------------------------------------------------------- the registry
class Car:
    def __init__(s): s.nodes = {}; s.order = []
    def group(s, name, parent='car', pivot=(0, 0, 0), sys=None, **x):
        """A node without a shape: a pivot that others hang on. pivot is in the car's own frame."""
        s.nodes[name] = dict(name=name, parent=parent, pivot=np.array(pivot, float), geo=[], sys=sys or name.split('/')[0], x=x); s.order.append(name)
    def add(s, name, geo, mat, parent='car', sys=None, out=None, pivot=None, **x):
        """A part. geo is in the car's own frame; out: which way it goes when the car is taken apart (metres);
        a second call with the same name adds another material to it."""
        if name in s.nodes: s.nodes[name]['geo'].append((mat, geo)); return
        s.nodes[name] = dict(name=name, parent=parent, pivot=None if pivot is None else np.array(pivot, float), geo=[(mat, geo)], sys=sys, x=x, out=out); s.order.append(name)
    def both(s, name, geo, mat, parent='car', sys=None, out=None, pivot=None, **x):
        """The left part and its mirror image; '#' in the names becomes L or R."""
        m = lambda q: None if q is None else (q[0], -q[1], q[2])
        for c, g, f in (('L', geo, lambda q: q), ('R', geo.flip(), m)): s.add(name.replace('#', c), g, mat.replace('#', c), parent.replace('#', c), sys, f(out), f(pivot), **{k: (v.replace('#', c) if isinstance(v, str) else f(v) if k in ('a', 'b') else v) for k, v in x.items()})


def crease_normals(v, t, deg=34):
    """Each corner's normal: the mean of the faces round the vertex that turn less than deg from its own face."""
    q = np.round(v * 2e5).astype(np.int64); _, inv = np.unique(q, axis=0, return_inverse=True); w = inv.ravel()[t]
    c = v[t]; fn = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); ar = np.linalg.norm(fn, axis=1); un = fn / np.maximum(ar, 1e-15)[:, None]
    e = [c[:, 1] - c[:, 0], c[:, 2] - c[:, 1], c[:, 0] - c[:, 2]]; e = [x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12) for x in e]
    ang = np.column_stack([np.arccos(np.clip(-(e[2] * e[0]).sum(1), -1, 1)), np.arccos(np.clip(-(e[0] * e[1]).sum(1), -1, 1)), np.arccos(np.clip(-(e[1] * e[2]).sum(1), -1, 1))]).ravel()
    ang = ang * np.repeat(ar > 1e-13, 3); cor = w.ravel(); face = np.repeat(np.arange(len(t)), 3); o = np.argsort(cor, kind='stable'); cs = cor[o]; st = np.r_[0, np.flatnonzero(np.diff(cs)) + 1]; cnt = np.diff(np.r_[st, len(cs)])
    N = np.zeros((len(cor), 3)); co = np.cos(np.radians(deg))
    for k in np.unique(cnt):
        g = st[cnt == k][:, None] + np.arange(k); idx = o[g]; F = un[face[idx]]; A = ang[idx]
        for b in range(0, len(idx), 20000):
            f, a, ii = F[b:b + 20000], A[b:b + 20000], idx[b:b + 20000]; d = np.einsum('aik,ajk->aij', f, f) >= co; n = np.einsum('aij,aj,ajk->aik', d, a, f); N[ii.ravel()] = n.reshape(-1, 3)
    l = np.linalg.norm(N, axis=1, keepdims=True); bad = l[:, 0] < 1e-9; N[bad] = un[face[bad]]; l[bad] = 1; return N / l


def corners(geo):
    """One geometry as (positions, normals, triangles) with shared vertices merged."""
    V, N, T, b = [], [], [], 0
    for v, t, n in geo.p:
        c = v[t]; ok = np.linalg.norm(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), axis=1) > 1e-11; t = t[ok]
        if not len(t): continue
        nn = crease_normals(v, t) if n is None else n[t.ravel()]; V.append(v[t.ravel()]); N.append(nn)
    V, N = np.vstack(V), np.vstack(N); k = np.column_stack([np.round(V * 1e5), np.round(N * 60)]).astype(np.int64); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    return V[i], N[i], inv.ravel().reshape(-1, 3)


AX = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float)      # building axes -> the file's
def G(p): return [round(float(q), 5) for q in AX @ np.asarray(p, float)]

"""Dizengoff Center (Tel Aviv) for Sunset Bay: the two long curved blocks on both sides of Dizengoff Street (A and B),
the two bridges between them, the white residential tower over A, and A's long curved atrium inside (four levels of
galleries under a translucent vault, the red stair core, escalators, kiosks), all standing exactly on their OSM
outlines in the game's world coordinates. An original model after the user's photos: no brands, no logos; the shop
signs are generic Hebrew words or abstract glyph blocks.

    tools/test/bvenv/bin/python blender/make_dizengoff.py [--renders DIR] [--nobake] [--views u01,u02] [--samples N]

Writes
  city/assets/dizengoff.glb           world coordinates (game x, y up, z), ~10 materials:
        dz_facade_Lit    the exterior trim sheet (stone panels, ribbon windows, portholes, bridge glazing, tower);
                         its emissive map lights the windows (the game turns 'Lit' up at night)
        dz_interior_Lit  the atrium's trim sheet (plaster, octagon frames, ceilings with downlights, red core)
        dz_shops_Lit     shopfronts (lit interiors, sign bands) and the signs (gate, P, clearances, floors)
        dz_floor         the atrium's red and dark-grey curved bands
        dz_paving        arcade pavers, ledges
        dz_roof          the roof parking decks
        dz_plants        vines and planters (alpha mask, double sided)
        dz_Glass         clear glass (railings, doors, balustrades), dz_SkylightGlass the atrium's vault
        DizengoffProps   the detailed pieces, baked into one atlas (propkit): stairs, escalators, kiosks, rails,
                         lamps, signs' boxes, roof cars
  city/assets/dizengoff_report.json   triangles and sizes
  city/assets/tlv/dz.json.txt         the OSM ways it replaces, the collision footprints, the entrance
  tools/tlv/dz_views.json             camera views matching the user's photos (game coordinates)

Blender axes: x east (game x), y north (minus game z), z up (game y).
"""
import bpy, bmesh, sys, os, math, json, tempfile, shutil
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import propkit as K
from propkit import Build, RX, RY, RZ
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
OUT = os.path.join(ROOT, 'city', 'assets')
RENDERS = os.path.abspath(ARGS[ARGS.index('--renders') + 1]) if '--renders' in ARGS else None
NOBAKE = '--nobake' in ARGS
ONLY = set(ARGS[ARGS.index('--views') + 1].split(',')) if '--views' in ARGS else None
SAMPLES = int(ARGS[ARGS.index('--samples') + 1]) if '--samples' in ARGS else 20
SIZE = 1024
QUICK = '--quick' in ARGS          # (a fast, small interior bake for iterating)
TMP = tempfile.mkdtemp(prefix='dz_')
rng = np.random.default_rng(11)

K.SPEC['paint_maroon'] = ('#6c1b24', 0.45, 0.0, 'paint')
K.SPEC['car_silver'] = ('#a9adb1', 0.35, 0.5, 'paint')
K.SPEC['car_white'] = ('#e4e4e0', 0.35, 0.1, 'paint')
K.SPEC['car_dark'] = ('#2b2f36', 0.35, 0.3, 'paint')
K.SPEC['car_blue'] = ('#2d4f7c', 0.35, 0.3, 'paint')
K.SPEC['car_red'] = ('#8e2a24', 0.35, 0.3, 'paint')


def log(*a):
    print('[dz]', *a, flush=True)


# ---------------------------------------------------------------- the outlines (OSM, game x, z)
A_RAW = [(135.7, 366.6), (114.9, 352.1), (26.9, 290.5), (-37.5, 276.3), (-30.9, 265.1), (-14.2, 242.1), (1.4, 227.2),
         (21.1, 215.4), (30.8, 210.4), (44.5, 205.6), (49.4, 204.2), (51.6, 204.3), (54.0, 205.1), (57.7, 210.5),
         (76.9, 245.1), (77.7, 246.5), (79.9, 250.4), (83.2, 255.4), (92.0, 268.8), (107.6, 289.4), (121.4, 304.2),
         (126.2, 309.4), (128.8, 312.4), (130.9, 314.4), (152.0, 335.1), (152.6, 338.0), (151.6, 340.8), (142.7, 354.9)]
B_RAW = [(83.7, 210.9), (80.8, 205.4), (80.5, 203.8), (81.7, 201.9), (83.6, 200.8), (86.0, 200.5), (101.3, 212.1),
         (122.8, 215.1), (149.0, 220.9), (168.6, 226.2), (186.2, 233.7), (202.4, 244.3), (197.5, 253.2), (170.1, 306.1),
         (167.9, 308.2), (165.6, 308.9), (162.4, 308.4), (159.7, 307.0), (151.0, 298.5), (146.0, 293.7), (144.5, 291.9),
         (141.9, 288.6), (130.6, 276.1), (124.7, 269.6), (119.3, 263.2), (102.6, 239.5), (99.2, 235.3), (97.5, 233.1),
         (95.4, 230.5), (90.8, 225.1)]
BR1 = [(76.9, 245.1), (77.7, 246.5), (79.9, 250.4), (83.2, 255.4), (86.7, 252.5), (89.2, 250.5), (95.8, 245.1),
       (98.9, 242.5), (102.6, 239.5), (99.2, 235.3), (97.5, 233.1), (95.4, 230.5), (92.8, 232.6), (89.4, 235.3),
       (82.8, 240.5), (80.5, 242.3)]
BR2 = [(121.4, 304.2), (126.2, 309.4), (128.8, 312.4), (130.9, 314.4), (137.0, 309.6), (142.7, 305.0), (151.0, 298.5),
       (146.0, 293.7), (144.5, 291.9), (141.9, 288.6), (135.6, 293.4), (133.4, 295.1), (127.4, 299.7)]
TW_RAW = [(30.8, 240.1), (34.5, 236.2), (39.3, 233.8), (44.6, 232.9), (50.0, 233.8), (54.7, 236.2), (58.5, 240.0),
          (60.9, 244.8), (61.6, 250.1), (60.5, 255.8), (57.5, 260.8), (53.1, 264.5), (47.6, 266.4), (41.7, 266.4),
          (36.3, 264.5), (31.8, 260.8), (28.8, 255.8), (27.7, 250.2), (28.4, 244.9)]
HIDE = ['w35198843', 'w35199086', 'w565009998', 'w565009999', 'w90843664']

LEV = [0.12, 5.12, 10.12, 15.12]          # (the atrium's floors)
TOP = 23.0                                # (the roofs: parking decks)
ARC_D, ARC_H = 4.0, 5.0                   # (the arcades: depth, ceiling)
HW, VW = 11.0, 6.5                        # (the atrium: half width to the shopfronts, to the void's edge)


# ---------------------------------------------------------------- 2d helpers (game x, z)
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def add(a, b): return (a[0] + b[0], a[1] + b[1])
def mul(a, k): return (a[0] * k, a[1] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1]
def ln(a): return math.hypot(a[0], a[1])
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def nrm(a):
    l = ln(a)
    return (a[0] / l, a[1] / l) if l > 1e-12 else (0.0, 0.0)


def area2(P):
    return sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P))) / 2


def outward_ring(P):
    """walls a->b of this ring face (-dz, dx): outward"""
    return list(P) if area2(P) < 0 else list(P)[::-1]


def onorm(a, b):
    d = nrm(sub(b, a)); return (-d[1], d[0])


def pip(p, P):
    x, z = p; c = False; n = len(P)
    for i in range(n):
        x1, z1 = P[i]; x2, z2 = P[(i + 1) % n]
        if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1:
            c = not c
    return c


def seg_dist(p, a, b):
    ab = sub(b, a); L2 = dot(ab, ab)
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, dot(sub(p, a), ab) / L2))
    return ln(sub(p, add(a, mul(ab, t))))


def ring_dist(p, P, closed=True):
    n = len(P); m = n if closed else n - 1
    return min(seg_dist(p, P[i], P[(i + 1) % n]) for i in range(m))


def cum(P, closed=False):
    s = [0.0]
    for i in range(1, len(P)):
        s.append(s[-1] + ln(sub(P[i], P[i - 1])))
    if closed:
        s.append(s[-1] + ln(sub(P[0], P[-1])))
    return s


def at_len(P, S, s):
    """the point at arclength s along the open polyline P (S its cum)"""
    s = max(0.0, min(S[-1], s))
    for i in range(1, len(P)):
        if S[i] >= s:
            t = (s - S[i - 1]) / max(1e-9, S[i] - S[i - 1]); return lerp(P[i - 1], P[i], t), i
    return P[-1], len(P) - 1


def resample(P, ds):
    S = cum(P); n = max(2, int(round(S[-1] / ds)) + 1)
    return [at_len(P, S, S[-1] * k / (n - 1))[0] for k in range(n)]


def insert_cuts(P, cuts):
    """the open polyline with points inserted at the arclengths in cuts"""
    S = cum(P); Q = [P[0]]
    cs = sorted(c for c in cuts if 0 < c < S[-1])
    for i in range(1, len(P)):
        for c in cs:
            if S[i - 1] < c < S[i] - 1e-6:
                Q.append(lerp(P[i - 1], P[i], (c - S[i - 1]) / (S[i] - S[i - 1])))
        Q.append(P[i])
    return Q


def chaikin(P, it=3):
    for _ in range(it):
        Q = [P[0]]
        for i in range(len(P) - 1):
            Q.append(lerp(P[i], P[i + 1], 0.25)); Q.append(lerp(P[i], P[i + 1], 0.75))
        Q.append(P[-1]); P = Q
    return P


def fillet(P, R, closed=True, keep=(), step=14.0):
    """round the corners (a quadratic curve through each corner, tangent length R*tan(turn/2))"""
    out = []; n = len(P)
    for i in range(n):
        b = P[i]
        if (not closed and (i == 0 or i == n - 1)) or i in keep:
            out.append(b); continue
        a, c = P[i - 1], P[(i + 1) % n]
        L1, L2 = ln(sub(b, a)), ln(sub(c, b))
        if L1 < 1e-6 or L2 < 1e-6:
            continue
        d1, d2 = nrm(sub(b, a)), nrm(sub(c, b))
        th = math.atan2(abs(d1[0] * d2[1] - d1[1] * d2[0]), dot(d1, d2))
        if th < math.radians(5):
            out.append(b); continue
        t = min(R * math.tan(th / 2), 0.45 * L1, 0.45 * L2)
        p0, p1 = sub(b, mul(d1, t)), add(b, mul(d2, t))
        m = max(2, int(math.ceil(math.degrees(th) / step)))
        for k in range(m + 1):
            u = k / m
            out.append(((1 - u) ** 2 * p0[0] + 2 * u * (1 - u) * b[0] + u * u * p1[0],
                        (1 - u) ** 2 * p0[1] + 2 * u * (1 - u) * b[1] + u * u * p1[1]))
    Q = [out[0]]
    for p in out[1:]:
        if ln(sub(p, Q[-1])) > 0.02:
            Q.append(p)
    if closed and ln(sub(Q[0], Q[-1])) < 0.02:
        Q.pop()
    return Q


def offset(P, d, closed, inward_of=None):
    """offset by d along each vertex's mitred normal (-dz, dx) side (outward for an outward ring); d<0 inward"""
    n = len(P); out = []
    for i in range(n):
        ns = []
        if closed or i > 0:
            ns.append(onorm(P[i - 1], P[i]))
        if closed or i < n - 1:
            ns.append(onorm(P[i], P[(i + 1) % n]))
        m = nrm((sum(v[0] for v in ns), sum(v[1] for v in ns)))
        c = max(0.55, dot(m, ns[0]))
        out.append(add(P[i], mul(m, d / c)))
    return out


# ---------------------------------------------------------------- noise and drawing (numpy, display sRGB values)
def C(h):
    h = h.lstrip('#'); return np.array([int(h[k:k + 2], 16) / 255 for k in (0, 2, 4)], np.float32)


def vnoise(H, W, cy, cx, seed):
    r = np.random.default_rng(seed).random((cy + 1, cx + 1)).astype(np.float32)
    r[:, -1] = r[:, 0]
    ys = (np.arange(H) + 0.5) / H * cy; xs = (np.arange(W) + 0.5) / W * cx
    y0 = np.minimum(np.floor(ys).astype(int), cy - 1); x0 = np.minimum(np.floor(xs).astype(int), cx - 1)
    fy = (ys - y0)[:, None]; fx = (xs - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = r[y0][:, x0]; b = r[y0][:, x0 + 1]; c = r[y0 + 1][:, x0]; d = r[y0 + 1][:, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def fbm(H, W, cy, cx, oct, seed):
    t = np.zeros((H, W), np.float32); a = 1.0; s = 0.0
    for o in range(oct):
        t += a * vnoise(H, W, max(1, cy * 2 ** o), max(1, cx * 2 ** o), seed + 17 * o); s += a; a *= 0.5
    return t / s


def oct_d(dx, dy):
    """the 'radius' of a regular octagon (its apothem) through the point"""
    return np.maximum(np.maximum(np.abs(dx), np.abs(dy)), (np.abs(dx) + np.abs(dy)) / math.sqrt(2))


FONT = None


def text_mask(s, w, h, visual=False):
    """a word as an anti-aliased mask (h, w), row 0 at the top; Hebrew reversed to visual order (no shaping
    needed: Hebrew letters don't join). DejaVu has the Hebrew glyphs"""
    global FONT
    if FONT is None:
        p = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
        FONT = bpy.data.fonts.load(p) if os.path.exists(p) else False
    if not FONT:
        m = np.zeros((h, w), np.float32)
        for k in range(len(s)):
            x0 = int(w * (0.08 + 0.84 * k / max(1, len(s)))); m[int(h * .2):int(h * .8), x0:x0 + max(2, int(w * .6 / max(1, len(s))))] = 1
        return m
    if not visual and any('\u0590' <= c <= '\u05ff' for c in s):
        s = s[::-1]
    cu = bpy.data.curves.new('txt', 'FONT'); cu.body = s; cu.font = FONT
    ob = bpy.data.objects.new('txt', cu); bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me = ev.to_mesh()
    me.calc_loop_triangles()
    co = np.array([v.co[:2] for v in me.vertices], np.float64)
    tris = [t.vertices[:] for t in me.loop_triangles]
    ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    S = 3; W2, H2 = w * S, h * S
    lo, hi = co.min(0), co.max(0); sz = np.maximum(hi - lo, 1e-6)
    k = min(W2 * 0.94 / sz[0], H2 * 0.84 / sz[1])
    P = (co - (lo + hi) / 2) * k + np.array([W2 / 2, H2 / 2])
    M = np.zeros((H2, W2), bool)
    for t in tris:
        a, b, c = P[t[0]], P[t[1]], P[t[2]]
        x0 = max(0, int(min(a[0], b[0], c[0]))); x1 = min(W2, int(max(a[0], b[0], c[0])) + 2)
        y0 = max(0, int(min(a[1], b[1], c[1]))); y1 = min(H2, int(max(a[1], b[1], c[1])) + 2)
        if x1 <= x0 or y1 <= y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        def e(p, q):
            return (q[0] - p[0]) * (Y - p[1]) - (q[1] - p[1]) * (X - p[0])
        e1, e2, e3 = e(a, b), e(b, c), e(c, a)
        M[y0:y1, x0:x1] |= ((e1 >= 0) & (e2 >= 0) & (e3 >= 0)) | ((e1 <= 0) & (e2 <= 0) & (e3 <= 0))
    m = M.reshape(h, S, w, S).mean((1, 3)).astype(np.float32)
    return m[::-1]


class Sheet:
    """a trim sheet: strips across the whole width (so u tiles), each a band of the given height in metres"""
    def __init__(self, W, H, period, strips):
        self.W, self.H, self.period = W, H, period
        tot = sum(h for _, h in strips)
        self.col = np.zeros((H, W, 3), np.float32); self.lit = np.zeros((H, W, 3), np.float32)
        self.rows = {}; self.v = {}; r = 0
        for k, (nm, h) in enumerate(strips):
            n = int(round(h / tot * H)) if k < len(strips) - 1 else H - r
            self.rows[nm] = (r, n, h); self.v[nm] = (1 - (r + n) / H, 1 - r / H, h); r += n

    def grid(self, nm):
        r, n, h = self.rows[nm]
        Y = np.repeat(((n - np.arange(n) - 0.5) / n * h)[:, None], self.W, 1).astype(np.float32)
        X = np.repeat(((np.arange(self.W) + 0.5) / self.W * self.period)[None, :], n, 0).astype(np.float32)
        return X, Y

    def put(self, nm, col, lit=None):
        r, n, h = self.rows[nm]; self.col[r:r + n] = np.clip(col, 0, 1)
        if lit is not None:
            self.lit[r:r + n] = np.clip(lit, 0, 1)

    def vr(self, nm, hb=None, stretch=True):
        v0, v1, h = self.v[nm]; e = 0.75 / self.H
        if stretch or hb is None:
            return v0 + e, v1 - e
        return v0 + e, v0 + e + (v1 - v0 - 2 * e) * min(1.0, hb / h)


def stone_panels(X, Y, seed, pw=1.5, ph=1.0, base='#d5c8ab'):
    """large beige stone cladding panels in a grid (photos: about 1.5 x 1 m), each its own shade, weathered streaks"""
    n, W = X.shape
    r = np.random.default_rng(seed)
    ix = np.floor(X / pw).astype(int); iy = np.floor(Y / ph).astype(int)
    shade = r.uniform(-0.045, 0.045, (64, 64)).astype(np.float32)
    c = C(base)[None, None] * (1 + shade[iy % 64, ix % 64][..., None])
    big = fbm(n, W, max(1, int(Y.max() / 2)), 4, 3, seed + 1)
    fine = vnoise(n, W, max(1, int(Y.max() * 14)), 7 * 14, seed + 2)
    st = fbm(n, W, 2, 70, 2, seed + 3)
    c *= (1 + 0.07 * (big - 0.5) + 0.05 * (fine - 0.5) - 0.12 * np.clip(st - 0.58, 0, 1) * 2.5)[..., None]
    j = ((X % pw) < 0.018) | ((Y % ph) < 0.018)
    c[j] *= 0.86
    return c


def concrete(X, Y, base, seed, k=0.08):
    n, W = X.shape
    big = fbm(n, W, max(1, int(Y.max())), 5, 3, seed)
    fine = vnoise(n, W, max(1, int(Y.max() * 14)), 7 * 14, seed + 1)
    return C(base)[None, None] * (1 + k * (big - 0.5) + 0.04 * (fine - 0.5))[..., None]


# ---------------------------------------------------------------- the trim sheets
def make_facade():
    S = Sheet(1024, 4096, 7.0, [('plain', 4.0), ('ribbon', 2.8), ('octa', 3.0), ('bridgewin', 2.8), ('fascia', 1.0),
                                ('towerglass', 2.8), ('towerwhite', 1.2), ('stone', 4.0), ('soffit', 3.0),
                                ('dark', 1.0), ('parapet', 1.2)])
    r = np.random.default_rng(3)
    X, Y = S.grid('plain'); S.put('plain', stone_panels(X, Y, 10))
    # ribbon windows (photos: just above the arcade; dark glass, grey frames, 1.4 m modules, a transom)
    X, Y = S.grid('ribbon'); c = stone_panels(X, Y, 20, ph=0.7); lit = np.zeros_like(c)
    lx = X % 1.4; k = np.floor(X / 1.4).astype(int)
    win = (lx > 0.07) & (lx < 1.33) & (Y > 0.32) & (Y < 2.5)
    tint = r.uniform(0.85, 1.15, 8)[k]
    g = (C('#262c31')[None, None] * (1 - (Y / 2.8))[..., None] + C('#6d7a84')[None, None] * (Y / 2.8)[..., None]) * tint[..., None]
    blind = (r.random(8) < 0.35)[k] & (Y > 1.55)
    g = np.where(blind[..., None], C('#a59a86')[None, None] * tint[..., None], g)
    fr = win & ((lx < 0.12) | (lx > 1.28) | (Y < 0.37) | (Y > 2.45) | (np.abs(Y - 2.0) < 0.03))
    c = np.where(win[..., None], g, c); c = np.where(fr[..., None], C('#9a9d9c'), c)
    c = np.where(((Y > 0.22) & (Y < 0.32) & (lx > 0.05) & (lx < 1.35))[..., None], c * 0.8, c)
    on = (r.random(8) < 0.55)[k]
    lit = np.where((win & ~fr & on)[..., None], C('#ffdca8') * 0.9, 0)
    S.put('ribbon', c, lit)
    # the porthole band: an octagon a module, white frame, a 3 x 3 grid
    X, Y = S.grid('octa'); c = stone_panels(X, Y, 30)
    dx, dy = X - 3.5, Y - 1.5; o = oct_d(dx, dy)
    inner = o < 0.78
    g = C('#2b3238')[None, None] * (1 + 0.6 * np.clip(dy, 0, 1))[..., None]
    frm = (o < 0.92) & ~inner
    grid = inner & ((np.abs(np.abs(dx) - 0.26) < 0.025) | (np.abs(np.abs(dy) - 0.26) < 0.025))
    c = np.where(inner[..., None], g, c); c = np.where((frm | grid)[..., None], C('#ebe7de'), c)
    c = np.where(((o >= 0.92) & (o < 0.97))[..., None], c * 0.82, c)
    lit = np.where((inner & ~grid)[..., None], C('#ffe3b5') * 0.85, 0)
    S.put('octa', c, lit)
    # the bridges' window band: bluish glass, white frames, 1.75 m modules
    X, Y = S.grid('bridgewin'); c = concrete(X, Y, '#d3c7ad', 40); lx = X % 1.75; k = np.floor(X / 1.75).astype(int)
    win = (lx > 0.06) & (lx < 1.69) & (Y > 0.22) & (Y < 2.58)
    t = r.uniform(0.85, 1.1, 4)[k]
    g = (C('#24405e')[None, None] * (1 - Y / 2.8)[..., None] + C('#5f8db7')[None, None] * (Y / 2.8)[..., None]) * t[..., None]
    fr = win & ((lx < 0.11) | (lx > 1.64) | (Y < 0.27) | (Y > 2.53) | (np.abs(lx - 0.875) < 0.025))
    c = np.where(win[..., None], g, c); c = np.where(fr[..., None], C('#dfe2e1'), c)
    lit = np.where((win & ~fr & (r.random(4) < 0.7)[k])[..., None], C('#f3f1e6') * 0.9, 0)
    S.put('bridgewin', c, lit)
    X, Y = S.grid('fascia'); c = concrete(X, Y, '#cdbf9f', 50)
    c[Y > 0.93] *= 1.06; c[Y < 0.06] *= 0.7
    S.put('fascia', c)
    # the tower: floor-to-ceiling glass in white frames, curtains; its white balcony bands
    X, Y = S.grid('towerglass'); lx = X % 1.4; k = np.floor(X / 1.4).astype(int)
    c = np.ones(X.shape + (3,), np.float32) * C('#ecebe6')
    win = (lx > 0.05) & (lx < 1.35) & (Y > 0.12) & (Y < 2.62)
    g = C('#46535c')[None, None] * (1 + 0.5 * (Y / 2.8))[..., None]
    cur = (r.random(5) < 0.5)[k]
    g = np.where((cur & (Y > 0.4))[..., None], C('#d9cdb4') * 0.85, g)
    c = np.where(win[..., None], g, c)
    lit = np.where((win & (r.random(5) < 0.4)[k])[..., None], C('#ffe0ad') * 0.85, 0)
    S.put('towerglass', c, lit)
    X, Y = S.grid('towerwhite'); c = concrete(X, Y, '#e9e7e1', 60, 0.05); c[Y < 0.1] *= 0.85; S.put('towerwhite', c)
    # stone cladding (the arcade's pillars): travertine blocks, grime at the bottom
    X, Y = S.grid('stone'); c = stone_panels(X, Y, 70, pw=0.875, ph=0.55, base='#d9cdb3')
    pits = vnoise(*X.shape, int(4 * 40), 7 * 40, 71) > 0.82; c[pits] *= 0.85
    c *= (1 - 0.25 * np.clip(0.8 - Y, 0, 1))[..., None]
    S.put('stone', c)
    # the bridges' undersides: brown slats along the bridge
    X, Y = S.grid('soffit'); sl = np.floor(Y / 0.15).astype(int)
    c = C('#5a4636')[None, None] * (1 + r.uniform(-0.12, 0.12, 64)[sl % 64])[..., None] * np.ones(X.shape + (1,))
    c = np.where(((Y % 0.15) < 0.018)[..., None], C('#2a211a'), c)
    c *= (1 + 0.1 * (vnoise(*X.shape, 3, 7 * 20, 80) - 0.5))[..., None]
    S.put('soffit', c)
    X, Y = S.grid('dark'); S.put('dark', np.ones(X.shape + (3,)) * C('#151617') * (1 + 0.3 * Y)[..., None])
    X, Y = S.grid('parapet'); c = concrete(X, Y, '#cfc3a6', 90); c[Y > 1.1] *= 1.08; S.put('parapet', c)
    return S


def make_interior():
    S = Sheet(1024, 4096, 6.0, [('plaster', 4.0), ('octframe', 4.0), ('fascia', 1.2), ('ceiling', 4.5), ('darkceil', 4.0),
                                ('red', 3.0), ('beam', 1.0), ('tiles', 4.5), ('white', 1.0), ('shopbase', 1.0),
                                ('grey', 2.0), ('fl_oak', 2.0), ('fl_dark', 2.0), ('fl_tile', 2.0), ('fl_conc', 2.0), ('fl_check', 2.0),
                                ('fl_terra', 2.0), ('sw_white', 3.3), ('sw_wood', 3.3), ('sw_dark', 3.3), ('sw_pastel', 3.3), ('sw_brick', 3.3),
                                ('sw_green', 3.3)])
    r = np.random.default_rng(5)
    X, Y = S.grid('plaster'); S.put('plaster', concrete(X, Y, '#ece5d8', 100, 0.05))
    X, Y = S.grid('octframe'); c = concrete(X, Y, '#ece5d8', 110, 0.05)
    dx, dy = X - 3.0, Y - 2.0; o = oct_d(dx, dy)
    ring = (o < 1.55) & (o > 0.98)
    ang = np.arctan2(dy, dx); seam = np.abs(((ang + math.pi / 8) % (math.pi / 4)) - math.pi / 8) < 0.02
    c = np.where(ring[..., None], C('#b8d0c3') * (1 + 0.15 * (dy / 1.6))[..., None], c)
    c = np.where((ring & seam)[..., None], C('#f4f1eb'), c)
    c = np.where((((o >= 1.55) & (o < 1.64)) | ((o <= 0.98) & (o > 0.9)))[..., None], C('#f6f3ee'), c)
    pic = o <= 0.9
    p = np.where((dx + dy * 0.4 > 0)[..., None], C('#d98b4a'), C('#3f6f8f'))
    p = np.where((np.hypot(dx + 0.2, dy - 0.15) < 0.35)[..., None], C('#f1d9a8'), p)
    c = np.where(pic[..., None], p, c)
    c = np.where(((o >= 1.64) & (o < 1.72))[..., None], c * 0.85, c)
    S.put('octframe', c)
    X, Y = S.grid('fascia'); c = concrete(X, Y, '#f2efe9', 120, 0.04)
    c[np.abs(Y - 0.3) < 0.02] *= 0.8; c[Y < 0.12] *= 0.75
    led = (Y > 0.03) & (Y < 0.09)                       # (the slab edge's light strip, photos)
    c[led] = C('#fff3dc'); S.put('fascia', c, np.where(led[..., None], C('#ffe9c4'), 0))
    X, Y = S.grid('ceiling'); c = concrete(X, Y, '#f1eee8', 130, 0.04)
    c[((X % 0.6) < 0.015) | ((Y % 0.6) < 0.015)] *= 0.85
    d = np.hypot((X % 1.8) - 0.9, (Y % 1.8) - 0.9)
    strip = (np.abs(Y - 2.7) < 0.07)                         # (a white light strip along the gallery, photos)
    c = np.where((d < 0.07)[..., None], C('#fffbef'), c); c = np.where(((d >= 0.07) & (d < 0.1))[..., None], c * 0.7, c)
    c = np.where(strip[..., None], C('#fffaf0'), c)
    lit = np.where((d < 0.075)[..., None], C('#fff2d8'), 0) + np.where((d < 0.35)[..., None], (C('#ffe6c0') * 0.08), 0)
    lit = np.where(strip[..., None], C('#fff4e0'), lit)
    S.put('ceiling', c, lit)
    X, Y = S.grid('darkceil'); c = concrete(X, Y, '#1e1d1d', 140, 0.15)
    c[((X % 1.0) < 0.01) | ((Y % 1.0) < 0.01)] *= 1.6
    d = np.hypot((X % 2.0) - 1.0, (Y % 2.0) - 1.0)
    strip = (np.abs(Y - 2.4) < 0.06)
    c = np.where((d < 0.07)[..., None], C('#fff6e4'), c); c = np.where(strip[..., None], C('#fffaf0'), c)
    lit = np.where((d < 0.075)[..., None], C('#fff0d4'), 0); lit = np.where(strip[..., None], C('#fff4e0'), lit)
    S.put('darkceil', c, lit)
    X, Y = S.grid('red'); c = C('#b3261e')[None, None] * (1 + 0.08 * (fbm(*X.shape, 4, 12, 2, 150) - 0.5) + 0.05 * (vnoise(*X.shape, 6, 120, 151) - 0.5))[..., None]
    S.put('red', c)
    X, Y = S.grid('beam'); c = concrete(X, Y, '#d5c9b1', 160, 0.04); c[Y < 0.08] *= 0.85; c[Y > 0.92] *= 0.9; S.put('beam', c)
    X, Y = S.grid('tiles'); ix, iy = np.floor(X / 0.6).astype(int), np.floor(Y / 0.6).astype(int)
    sh = r.uniform(-0.05, 0.05, (16, 16)).astype(np.float32)
    c = C('#e8dcc8')[None, None] * (1 + 0.6 * sh[iy % 16, ix % 16] + 0.05 * (fbm(*X.shape, 8, 30, 2, 170) - 0.5))[..., None]
    vein = np.abs(np.sin(X * 3.1 + 2.0 * fbm(*X.shape, 6, 24, 3, 171) * 6)) < 0.04
    c[vein] *= 0.93
    c[((X % 0.6) < 0.01) | ((Y % 0.6) < 0.01)] *= 0.85
    S.put('tiles', c)
    X, Y = S.grid('white'); S.put('white', concrete(X, Y, '#efede8', 180, 0.03))
    X, Y = S.grid('shopbase'); c = concrete(X, Y, '#2f3032', 190, 0.1); c[Y > 0.9] *= 1.4; S.put('shopbase', c)
    X, Y = S.grid('grey'); S.put('grey', concrete(X, Y, '#8e9091', 200, 0.06))
    # the shops' floors: oak planks, dark wood, white tiles, polished concrete, a black and white check, terracotta
    X, Y = S.grid('fl_oak'); pl = np.floor(Y / 0.18).astype(int); off = (pl * 1.37) % 1.8
    c = C('#b98d5e')[None, None] * (1 + r.uniform(-0.08, 0.08, 64)[pl % 64][..., None] + 0.06 * (vnoise(*X.shape, 60, 6, 210) - 0.5)[..., None])
    c[((Y % 0.18) < 0.006) | (((X + off) % 1.8) < 0.006)] *= 0.7; S.put('fl_oak', c)
    X, Y = S.grid('fl_dark'); pl = np.floor(X / 0.2).astype(int)
    c = C('#4a3326')[None, None] * (1 + r.uniform(-0.1, 0.1, 64)[pl % 64][..., None] + 0.1 * (vnoise(*X.shape, 4, 80, 211) - 0.5)[..., None])
    c[(X % 0.2) < 0.006] *= 0.6; S.put('fl_dark', c)
    X, Y = S.grid('fl_tile'); c = concrete(X, Y, '#e9e5dd', 212, 0.03); c[((X % 0.6) < 0.008) | ((Y % 0.6) < 0.008)] *= 0.82; S.put('fl_tile', c)
    X, Y = S.grid('fl_conc'); c = concrete(X, Y, '#9d9993', 213, 0.12); c[((X % 1.5) < 0.006) | ((Y % 1.5) < 0.006)] *= 0.75; S.put('fl_conc', c)
    X, Y = S.grid('fl_check'); ch = ((np.floor(X / 0.4) + np.floor(Y / 0.4)) % 2) > 0
    c = np.where(ch[..., None], C('#efece6'), C('#1d1d1e')) * (1 + 0.04 * (vnoise(*X.shape, 6, 18, 214) - 0.5))[..., None]; S.put('fl_check', c)
    X, Y = S.grid('fl_terra'); ix = np.floor(X / 0.3).astype(int); iy = np.floor(Y / 0.3).astype(int)
    c = C('#b0603e')[None, None] * (1 + r.uniform(-0.1, 0.1, (16, 16))[iy % 16, ix % 16][..., None]); c[((X % 0.3) < 0.008) | ((Y % 0.3) < 0.008)] = C('#d8cfc0'); S.put('fl_terra', c)
    # the shops' walls (3.3 m): white with a skirting, oak panels, dark, pastel with a dado, white brick, sage green
    for nm, base in (('sw_white', '#efebe4'), ('sw_dark', '#2c2c2e'), ('sw_pastel', '#efd9d3'), ('sw_green', '#b9c9b2')):
        X, Y = S.grid(nm); c = concrete(X, Y, base, 220 + len(nm), 0.04)
        c[Y < 0.1] = C('#d8d2c6') if nm != 'sw_dark' else C('#1a1a1a')
        if nm == 'sw_pastel':
            c[np.abs(Y - 1.0) < 0.02] *= 0.85
        S.put(nm, c)
    X, Y = S.grid('sw_wood'); pl = np.floor(X / 0.6).astype(int)
    c = C('#a87a4c')[None, None] * (1 + r.uniform(-0.08, 0.08, 64)[pl % 64][..., None] + 0.08 * (vnoise(*X.shape, 3, 200, 230) - 0.5)[..., None])
    c[(X % 0.6) < 0.008] *= 0.6; S.put('sw_wood', c)
    X, Y = S.grid('sw_brick'); row = np.floor(Y / 0.075).astype(int); bx = X + (row % 2) * 0.12
    c = C('#ece6dc')[None, None] * (1 + r.uniform(-0.05, 0.05, (64, 64))[row % 64, np.floor(bx / 0.24).astype(int) % 64][..., None])
    c[((Y % 0.075) < 0.008) | ((bx % 0.24) < 0.008)] = C('#c9c1b3'); S.put('sw_brick', c)
    return S


WORDS = ['אופנה', 'קפה', 'ספרים', 'נעליים', 'תכשיטים', 'בשמים', 'משקפיים', 'צעצועים', 'מתנות', 'שעונים', 'תיקים', 'ספורט']

# the 18 shop modules (6 m each; 6 rows of 3 in the sheet): kind, back wall, sign style, sign colours, made-up name,
# a small generic line under it. Original names only (no brands)
SHOPS = [
    ('clothes', '#d9d0c3', 'letters', '#ece6da', '#1b1b1b', 'גלים', 'GALIM'),
    ('home', '#cdb7ae', 'box', '#f2efe8', '#b0262a', 'הכל לבית', 'HAKOL LABAYIT'),
    ('cafe', '#9c7f5f', 'box', '#1f4b3c', '#f2e9d0', 'קפה שקד', 'CAFE SHAKED'),
    ('jewel', '#2d2b2b', 'neon', '#151515', '#e7c46a', 'זהב לבן', 'ZAHAV LAVAN'),
    ('shoes', '#cbc5bb', 'letters', '#ece6da', '#7a1f2b', 'צעדים', 'TSAADIM'),
    ('books', '#a98f6c', 'box', '#7a1f2b', '#f6f0e6', 'דף חדש', 'DAF HADASH'),
    ('optics', '#e9e6e0', 'letters', '#ece6da', '#2a2a2a', 'עין טובה', 'AYIN TOVA'),
    ('phones', '#d3cfc7', 'box', '#f2efe8', '#1d6fa5', 'נייד פלוס', 'NAYAD PLUS'),
    ('sweets', '#e8b9c4', 'box', '#f6e8ee', '#c2375f', 'ממתקי רימון', 'RIMON SWEETS'),
    ('cosmetics', '#f1ece6', 'neon', '#1a1a1a', '#f2f2f2', 'בושם וחן', 'BOSEM VAHEN'),
    ('toys', '#efc23a', 'box', '#2a5ca6', '#ffe15a', 'צעצועי נחל', 'NAHAL TOYS'),
    ('bags', '#cfd3d4', 'letters', '#ece6da', '#24405e', 'דרור', 'DROR BAGS'),
    ('watches', '#3a2c22', 'neon', '#121212', '#d9d2c2', 'שעון חול', 'SHAON HOL'),
    ('sport', '#2b2e33', 'box', '#151515', '#7fe0a0', 'צפון', 'TZAFON SPORT'),
    ('food', '#b65b2c', 'box', '#f3e3c3', '#9a2d1c', 'מטבח השוק', 'MITBAH HASHUK'),
    ('lamps', '#26272a', 'letters', '#ece6da', '#b57a1d', 'אור ובית', 'OR UVAYIT'),
    ('electronics', '#1f2428', 'neon', '#16202c', '#9ed0ff', 'עיר המסכים', 'IR HAMASACHIM'),
    ('gifts', '#c4b6a3', 'box', '#5b6b47', '#f4efdf', 'גינת מתנות', 'GINAT MATANOT'),
]
# (the shells inside: floor, walls, ceiling per type)
SHELL = {'clothes': ('fl_oak', 'sw_white', 'ceiling'), 'home': ('fl_tile', 'sw_pastel', 'ceiling'), 'cafe': ('fl_terra', 'sw_brick', 'ceiling'),
         'jewel': ('fl_dark', 'sw_dark', 'ceiling'), 'shoes': ('fl_conc', 'sw_white', 'ceiling'), 'books': ('fl_oak', 'sw_wood', 'ceiling'),
         'optics': ('fl_tile', 'sw_white', 'ceiling'), 'phones': ('fl_tile', 'sw_white', 'ceiling'), 'sweets': ('fl_check', 'sw_pastel', 'ceiling'),
         'cosmetics': ('fl_tile', 'sw_white', 'ceiling'), 'toys': ('fl_oak', 'sw_green', 'ceiling'), 'bags': ('fl_conc', 'sw_wood', 'ceiling'),
         'watches': ('fl_dark', 'sw_wood', 'ceiling'), 'sport': ('fl_conc', 'sw_dark', 'ceiling'), 'food': ('fl_check', 'sw_brick', 'ceiling'),
         'lamps': ('fl_dark', 'sw_dark', 'ceiling'), 'electronics': ('fl_conc', 'sw_dark', 'ceiling'), 'gifts': ('fl_oak', 'sw_green', 'ceiling')}
SHOP_H = 4.4          # (a module's height: display 0..3.3, the shutter box 3.3..3.6, the sign 3.6..4.4)
DISP_H = 3.3


def make_shops():
    """shopfronts, 6 m a shop, 3 shops a row (18 m wide), 6 rows: 18 different shops; signs on top with made-up
    Hebrew names; the decals (gate, parking, clearance, floor signs) and the ads (screens, the LED band, a banner,
    the ATM, the directory) in the two top strips"""
    S = Sheet(2048, 4096, 18.0, [('decals', 4.8), ('ads', 4.8)] + [('row%d' % k, SHOP_H) for k in range(6)])
    r = np.random.default_rng(9)
    cloth = [C(h) for h in ('#1d1d1f', '#e9e4da', '#8a6f55', '#3c5a7a', '#b23b3b', '#d8c3a0', '#5b6b47', '#c97b9a', '#6d6d72')]
    goods = [C(h) for h in ('#d94f3d', '#e8b83a', '#3a7dc4', '#47a06a', '#f2f2f2', '#8a5ab0', '#e07f2f', '#2b2b2b')]
    pastel = [C(h) for h in ('#f3d9e0', '#e9e1c8', '#d4e6ea', '#f2f2f2', '#e8c9a8', '#c9b3d9', '#b8d8c0')]
    for row in range(6):
        X, Y = S.grid('row%d' % row)
        col = np.zeros(X.shape + (3,), np.float32)
        for m in range(3):
            i = row * 3 + m
            kind, wallc, style, sbg, sfg, name, sub_ = SHOPS[i]
            sel = (X >= 6 * m) & (X < 6 * m + 6)
            x = X - 6 * m
            def W(mask, colr):
                nonlocal c
                c = np.where(mask[..., None], colr, c)
            c = np.ones(X.shape + (3,), np.float32) * C(wallc)
            c *= (1 + 0.05 * (vnoise(*X.shape, 3, 40, 1000 + i) - 0.5))[..., None]
            # the floor seen through the glass (lighter toward the front), the shop's ceiling with spots
            fl = Y < 0.5
            W(fl, (C('#d8cfbf') if i % 3 else C('#b9a88f')) * (0.78 + 0.45 * (Y / 0.5))[..., None])
            W(((Y > 2.95) & (Y < DISP_H)), C('#f3efe6') * 0.95)
            W(((Y > 2.95) & (Y < DISP_H)) & (np.hypot((x % 0.75) - 0.375, (Y - 3.12) * 2.2) < 0.07), C('#ffffff'))
            def man(x0, top, bot):
                W((np.hypot(x0 - x, (Y - 1.78) * 0.85) < 0.1), C('#eee7dc'))
                W((np.abs(x - x0) < 0.035) & (Y > 1.62) & (Y < 1.7), C('#eee7dc'))
                w_ = 0.13 + 0.05 * np.clip((Y - 1.05) / 0.6, 0, 1)
                W((np.abs(x - x0) < w_) & (Y > 1.05) & (Y < 1.66), top)
                W((np.abs(x - x0) < 0.14) & (np.abs(x - x0) > 0.012) & (Y > 0.42) & (Y < 1.08), bot)
                W((np.abs(x - x0) < 0.02) & (Y > 0.3) & (Y < 0.45), C('#9b9b9b'))
                W((np.abs(x - x0) < 0.16) & (Y > 0.28) & (Y < 0.31), C('#9b9b9b'))
            def rails(x0, x1, y0, y1, n):
                k = np.floor((x - x0) / 0.085).astype(int); kk = np.clip(k, 0, 199)
                hh = r.uniform(y0, y0 + 0.3, 200); cc = np.array(cloth)[r.integers(0, len(cloth), 200)] * 0.85
                hang = (x > x0) & (x < x1) & (Y < y1) & (Y > hh[kk]) & (((x - x0) % 0.085) < 0.072)
                W(hang, cc[kk])
                W((Y > y1 - 0.02) & (Y < y1 + 0.03) & (x > x0 - 0.1) & (x < x1 + 0.1), C('#9b9b9b'))
            def shelves(x0, x1, ys, w_, hmin, hmax, pal, mix=0.25):
                for y0 in ys:
                    W((Y > y0 - 0.03) & (Y < y0) & (x > x0) & (x < x1), C('#bfae92') if mix else C('#f4f4f2'))
                    k = np.floor((x - x0) / w_).astype(int); kk = np.clip(k, 0, 399)
                    hh = r.uniform(hmin, hmax, 400); cc = np.array(pal)[r.integers(0, len(pal), 400)]
                    cc = cc * (1 - mix) + C(wallc) * mix
                    W((x > x0) & (x < x1) & (Y > y0) & (Y < y0 + hh[kk]) & (((x - x0) % w_) < w_ * 0.86), cc[kk])
            def table(x0, x1, y1, top='#e9e4da'):
                W((x > x0) & (x < x1) & (Y > 0.4) & (Y < y1), C(top) * 0.85)
                W((x > x0) & (x < x1) & (Y > y1 - 0.04) & (Y < y1), C(top))
            if kind in ('clothes', 'clothes2'):
                rails(0.3, 3.4, 1.2, 2.0, 0); rails(3.9, 5.7, 1.0, 1.75, 0)
                table(2.2, 3.8, 0.85)
                for k in range(5):
                    W((x > 2.3 + 0.3 * k) & (x < 2.52 + 0.3 * k) & (Y > 0.85) & (Y < 0.98 + 0.04 * (k % 2)), cloth[(k * 3 + i) % 9])
                man(1.0, cloth[(i + 4) % 9], cloth[(i + 2) % 9]); man(4.9, cloth[(i + 1) % 9], C('#26282c'))
            elif kind == 'home':
                shelves(0.3, 5.7, [0.6 + 0.45 * k for k in range(5)], 0.22, 0.12, 0.34, goods)
                table(1.8, 4.2, 0.9)
            elif kind == 'cafe':
                W((Y < 1.05) & (x > 0.4) & (x < 3.8), C('#4b2f20'))
                W((Y > 1.0) & (Y < 1.08) & (x > 0.4) & (x < 3.8), C('#c9b9a0'))
                W((Y > 1.08) & (Y < 1.35) & (x > 0.6) & (x < 1.6), C('#b8b8b8'))
                for lx_ in (1.0, 2.2, 3.4):
                    W(np.hypot(x - lx_, Y - 2.45) < 0.13, C('#ffe3a0'))
                    W((np.abs(x - lx_) < 0.01) & (Y > 2.5) & (Y < 2.95), C('#2b2b2b'))
                mb = (x > 4.1) & (x < 5.8) & (Y > 1.8) & (Y < 2.8)
                W(mb, C('#222322')); W(mb & ((Y % 0.12) < 0.025) & (x > 4.2) & (x < 5.6), C('#d8d2c2'))
                for tx in (4.4, 5.4):
                    W((np.hypot(x - tx, (Y - 0.75) * 4) < 0.3), C('#6a4a32'))
                    W((np.abs(x - tx) < 0.025) & (Y > 0.35) & (Y < 0.75), C('#2b2b2b'))
            elif kind == 'jewel':
                W((Y < 1.0) & (x > 0.3) & (x < 5.7), C('#d7e2e6'))
                sp2 = (Y > 0.7) & (Y < 0.95) & (vnoise(*X.shape, 30, 900, 300 + i) > 0.8)
                W(sp2 & (x > 0.3) & (x < 5.7), C('#fff1b8'))
                W((Y > 1.6) & (Y < 2.6) & ((x % 1.2) > 0.2) & ((x % 1.2) < 1.0), C('#57483a'))
                W((Y > 1.9) & (Y < 2.3) & ((x % 1.2) > 0.4) & ((x % 1.2) < 0.8) & (vnoise(*X.shape, 20, 600, 310) > 0.6), C('#f4e2a0'))
            elif kind == 'shoes':
                shelves(0.3, 5.7, [0.6 + 0.4 * k for k in range(6)], 0.28, 0.08, 0.13,
                        [C('#2a2a2a'), C('#e8e4dc'), C('#7a5236'), C('#c23b3b'), C('#3a6ea5')])
                W((x > 2.0) & (x < 4.0) & (Y > 0.4) & (Y < 0.62), C('#3c3c3c'))
            elif kind == 'books':
                shelves(0.3, 5.7, [0.55 + 0.42 * k for k in range(6)], 0.05, 0.18, 0.3, goods, 0.3)
                table(1.5, 4.5, 0.85, '#8b5a33')
                for k in range(8):
                    W((x > 1.6 + 0.36 * k) & (x < 1.9 + 0.36 * k) & (Y > 0.85) & (Y < 0.93 + 0.03 * (k % 3)), goods[k % 8])
            elif kind == 'optics':
                for y0 in [0.7 + 0.3 * k for k in range(7)]:
                    W((Y > y0 - 0.015) & (Y < y0) & (x > 0.3) & (x < 5.7), C('#d0d0d0'))
                    g = (((x - 0.3) % 0.34) - 0.17); gy = Y - y0 - 0.08
                    W((x > 0.3) & (x < 5.7) & ((np.hypot(np.abs(g) - 0.065, gy * 1.4) < 0.05) & (np.hypot(np.abs(g) - 0.065, gy * 1.4) > 0.03)), C('#262626'))
                table(2.0, 4.0, 0.9, '#f4f4f2')
                W((x > 4.8) & (x < 5.6) & (Y > 1.0) & (Y < 2.6), C('#c9a27a'))       # (a poster)
            elif kind == 'phones':
                shelves(0.3, 1.8, [0.8 + 0.32 * k for k in range(6)], 0.12, 0.18, 0.22, goods, 0.1)
                shelves(4.2, 5.7, [0.8 + 0.32 * k for k in range(6)], 0.12, 0.18, 0.22, goods, 0.1)
                table(2.1, 3.9, 0.9, '#f4f4f2')
                for k in range(5):
                    W((x > 2.2 + 0.34 * k) & (x < 2.38 + 0.34 * k) & (Y > 0.9) & (Y < 1.12), C('#141414'))
                W((x > 2.2) & (x < 3.8) & (Y > 1.5) & (Y < 2.6), C('#2f6db0'))
                W((x > 2.75) & (x < 3.25) & (Y > 1.65) & (Y < 2.45), C('#e8e8e8'))
            elif kind == 'sweets':
                for y0 in [0.6 + 0.45 * k for k in range(5)]:
                    W((Y > y0 - 0.03) & (Y < y0) & (x > 0.3) & (x < 5.7), C('#f4f4f2'))
                    g = ((x - 0.3) % 0.3) - 0.15
                    k_ = np.floor((x - 0.3) / 0.3).astype(int) % 8
                    W((x > 0.3) & (x < 5.7) & (np.hypot(g, (Y - y0 - 0.14) * 1.1) < 0.12), np.array(goods)[k_] * 0.8 + 0.2)
            elif kind == 'cosmetics':
                W((x > 0.3) & (x < 5.7) & (Y > 0.5) & (Y < 2.8), C('#faf7f2'))
                shelves(0.4, 5.6, [0.65 + 0.38 * k for k in range(6)], 0.09, 0.12, 0.22, pastel, 0.05)
                table(2.0, 4.0, 0.95, '#f4f4f2')
            elif kind == 'toys':
                k = np.floor((x - 0.3) / 0.38).astype(int); kr = np.floor((Y - 0.55) / 0.42).astype(int)
                cc = np.array(goods)[(k * 7 + kr * 3 + 5) % 8]
                bx = (x > 0.3) & (x < 5.7) & (Y > 0.55) & (Y < 2.65) & (((x - 0.3) % 0.38) < 0.33) & (((Y - 0.55) % 0.42) < 0.36)
                W(bx, cc)
                W((np.hypot(x - 3.0, (Y - 0.8)) < 0.35), C('#c23b3b'))
            elif kind == 'bags':
                for k in range(9):
                    x0 = 0.4 + 0.6 * k; hh = 0.55 + 0.2 * (k % 3); cc = [C('#2a8f9a'), C('#e8b83a'), C('#6d6d72'), C('#c97b9a'), C('#1d1d1f')][k % 5]
                    W((x > x0) & (x < x0 + 0.46) & (Y > 0.45) & (Y < 0.45 + hh), cc)
                    W((x > x0 + 0.18) & (x < x0 + 0.28) & (Y > 0.45 + hh) & (Y < 0.55 + hh), C('#3a3a3a'))
                shelves(0.3, 5.7, [1.8, 2.3], 0.4, 0.25, 0.35, [C('#7a5236'), C('#1d1d1f'), C('#b23b3b')], 0.1)
            elif kind == 'watches':
                for y0 in (1.0, 1.5, 2.0):
                    W((Y > y0 - 0.02) & (Y < y0 + 0.3) & (x > 0.4) & (x < 5.6), C('#1b1b1b'))
                    g = ((x - 0.4) % 0.28) - 0.14
                    W((x > 0.4) & (x < 5.6) & (np.hypot(g, Y - y0 - 0.14) < 0.07), C('#e6dfcc'))
                W((Y < 0.95) & (x > 0.5) & (x < 5.5), C('#4a3a2c'))
                W((Y > 0.88) & (Y < 0.95) & (x > 0.5) & (x < 5.5), C('#e8e2d0'))
            elif kind == 'sport':
                rails(0.3, 2.4, 1.1, 1.9, 0)
                shelves(3.6, 5.7, [0.7 + 0.35 * k for k in range(6)], 0.3, 0.08, 0.14, [C('#f2f2f2'), C('#e8631a'), C('#1d1d1f'), C('#2a5ca6')], 0.05)
                W((x > 2.6) & (x < 3.4) & (Y > 0.9) & (Y < 2.7), C('#d24a2a'))
                man(3.0, C('#1f1f1f'), C('#3c5a7a'))
            elif kind == 'food':
                W((Y < 1.1) & (x > 0.3) & (x < 5.7), C('#c8c1b4'))
                W((Y > 1.05) & (Y < 1.12) & (x > 0.3) & (x < 5.7), C('#8a8a8a'))
                for k in range(3):
                    x0 = 0.6 + 1.7 * k
                    W((x > x0) & (x < x0 + 1.4) & (Y > 1.9) & (Y < 2.7), C('#1d1b19'))
                    W((x > x0 + 0.1) & (x < x0 + 1.3) & (Y > 2.2) & (Y < 2.6), [C('#d98b4a'), C('#c84a2a'), C('#e8c46a')][k])
                    W((x > x0 + 0.1) & (x < x0 + 1.3) & (Y > 1.95) & (Y < 2.15) & ((Y % 0.06) < 0.02), C('#e8e2d0'))
            elif kind == 'lamps':
                for k in range(14):
                    lx_ = 0.5 + 0.38 * k + r.uniform(-0.1, 0.1); ly = r.uniform(1.6, 2.6)
                    W((np.abs(x - lx_) < 0.008) & (Y > ly) & (Y < 2.95), C('#111111'))
                    W(np.hypot(x - lx_, (Y - ly) * 1.6) < 0.13, C('#ffd58a'))
                table(1.0, 5.0, 0.8, '#6b4a33')
            elif kind == 'electronics':
                for k in range(3):
                    for q in range(4):
                        x0 = 0.5 + 1.3 * q; y0 = 1.1 + 0.6 * k
                        W((x > x0) & (x < x0 + 1.15) & (Y > y0) & (Y < y0 + 0.5), C('#101214'))
                        W((x > x0 + 0.04) & (x < x0 + 1.11) & (Y > y0 + 0.04) & (Y < y0 + 0.46), [C('#3a7dc4'), C('#e07f2f'), C('#47a06a'), C('#8a5ab0')][(k + q) % 4])
                table(1.5, 4.5, 0.85, '#2b2b2b')
            elif kind == 'gifts':
                shelves(0.3, 5.7, [0.6 + 0.45 * k for k in range(5)], 0.2, 0.1, 0.3, goods + pastel, 0.15)
                table(2.0, 4.0, 0.9)
            # sale posters in some windows, a door (a slot of light), the glass's sheen; deeper toward the top
            if i % 4 == 1:
                W((x > 0.5) & (x < 1.3) & (Y > 1.2) & (Y < 2.2), C('#c4231e'))
            c = c * (0.8 + 0.3 * np.exp(-((Y - 1.4) / 1.6) ** 2))[..., None] * (0.9 + 0.12 * np.sin(np.pi * x / 6))[..., None]   # (bright: the game lights them at 0.4)
            c = c * 0.92 + 0.08 * C('#cfe0ea')[None, None] * (Y / 3.3)[..., None]
            c = c * 0.5                                                           # (seen through the glass)
            refl = np.clip(np.sin((x * 0.9 + Y * 0.6) * 2.1 + i) * 0.5 + 0.5, 0, 1) ** 6
            c = c + (C('#c9d6de') * 0.22)[None, None] * refl[..., None]
            c = np.where((Y < DISP_H)[..., None] & (np.hypot((x % 1.5) - 0.75, (Y - 2.85) * 3) < 0.09)[..., None], C('#fff1d6'), c)
            mul_ = ((x % 2.0) < 0.07) | (x > 5.93) | (Y < 0.14) | ((Y > 2.9) & (Y < 3.0))
            W(mul_ & (Y < DISP_H), C('#1c1d1f'))
            W((Y < 0.1), C('#2a2a2b'))
            # the shutter box (aluminium, a slot) and the sign band
            sh_ = (Y >= DISP_H) & (Y < 3.6)
            W(sh_, C('#e4e0d8') * (1 + 0.03 * np.sin(Y * 160))[..., None]); W(sh_ & (Y < 3.33), C('#9a9894'))
            sb = Y >= 3.6
            if style == 'box':
                W(sb, C('#ece6da'))
                W(sb & (x > 0.5) & (x < 5.5) & (Y > 3.7) & (Y < 4.3), C(sbg))
                W(sb & (x > 0.5) & (x < 5.5) & (((Y > 3.7) & (Y < 3.73)) | ((Y > 4.27) & (Y < 4.3))), C(sbg) * 0.7)
            else:
                W(sb, C('#f3efe7') * (1 + 0.03 * (vnoise(*X.shape, 4, 60, 400 + i) - 0.5))[..., None])
            W(sb & ((Y > 4.36) | (Y < 3.63)), C('#cfc8ba'))
            col = np.where(sel[..., None], c, col)
        # the names and the small lines, pasted into the sign bands (pixels)
        r0, n, h = S.rows['row%d' % row]
        pxm = S.W / 18.0; pym = n / SHOP_H
        def paste_px(x0m, ytopm, wm, hm, mk, fg):
            tx0 = int(x0m * pxm); ty0 = int((SHOP_H - ytopm) * pym)
            th, tw = mk.shape
            seg = col[ty0:ty0 + th, tx0:tx0 + tw]
            col[ty0:ty0 + th, tx0:tx0 + tw] = seg * (1 - mk[..., None]) + C(fg) * mk[..., None]
        for m in range(3):
            i = row * 3 + m
            kind, wallc, style, sbg, sfg, name, sub_ = SHOPS[i]
            if style != 'box' and sum(C(sfg)) > 1.6:
                sfg = sbg if sum(C(sbg)) < 1.2 else '#222222'
            if style == 'box':
                mk = text_mask(name, int(3.8 * pxm), int(0.3 * pym)); paste_px(6 * m + 1.1, 4.26, 3.8, 0.3, mk, sfg)
                mk = text_mask(sub_, int(2.6 * pxm), int(0.14 * pym), True); paste_px(6 * m + 1.7, 3.92, 2.6, 0.14, mk, sfg)
            else:
                mk = text_mask(name, int(4.4 * pxm), int(0.4 * pym)); paste_px(6 * m + 0.8, 4.32, 4.4, 0.4, mk, sfg)
                mk = text_mask(sub_, int(2.4 * pxm), int(0.15 * pym), True); paste_px(6 * m + 1.8, 3.88, 2.4, 0.15, mk, sfg)
            if i % 4 == 1:            # (the sale poster's sign)
                mk = text_mask('%50', int(0.7 * pxm), int(0.3 * pym), True); paste_px(6 * m + 0.55, 2.0, 0.7, 0.3, mk, '#ffffff')
                mk = text_mask('מבצע', int(0.7 * pxm), int(0.2 * pym)); paste_px(6 * m + 0.55, 1.6, 0.7, 0.2, mk, '#ffffff')
        S.put('row%d' % row, col, col)
    # decals (pixel boxes in the top strip; the uv rects recorded)
    DEC = {}
    def strip_painter(strip, bgc):
        r0, n, h = S.rows[strip]
        col = np.zeros((n, S.W, 3), np.float32) + C(bgc)
        def box(name, x0, y0, w, h_, fill):
            col[y0:y0 + h_, x0:x0 + w] = fill
            DEC[name] = ((x0 + 1) / S.W, 1 - (r0 + y0 + h_ - 1) / S.H, (x0 + w - 1) / S.W, 1 - (r0 + y0 + 1) / S.H)
            return col[y0:y0 + h_, x0:x0 + w]
        return col, box
    def paste(region, mk, fg, x0=0, y0=0):
        mk = mk[:max(0, region.shape[0] - y0), :max(0, region.shape[1] - x0)]
        h_, w_ = mk.shape
        region[y0:y0 + h_, x0:x0 + w_] = region[y0:y0 + h_, x0:x0 + w_] * (1 - mk[..., None]) + C(fg) * mk[..., None]
    col, box = strip_painter('decals', '#888888')
    def gate(name, num, bld, x0):
        g = box(name, x0, 10, 300, 300, C('#6c1b24'))
        paste(g, text_mask('שער', 140, 60), '#f5f1ea', 80, 30)
        paste(g, text_mask(num, 140, 130, True), '#f5f1ea', 80, 85)
        paste(g, text_mask(bld + ' ' + 'בניין'[::-1], 180, 55, True), '#f5f1ea', 60, 220)
    gate('gate5', '5', 'A', 10); gate('gate3', '3', 'B', 320)
    p = box('P', 630, 10, 300, 300, C('#1d4f9c'))
    p[8:16, 8:-8] = 1; p[-16:-8, 8:-8] = 1; p[8:-8, 8:16] = 1; p[8:-8, -16:-8] = 1
    paste(p, text_mask('P', 220, 230, True), '#ffffff', 40, 35)
    for nm, x0 in (('4.2', 940), ('5.3', 1250)):
        b = box('clr' + nm, x0, 10, 300, 140, C('#f4f4f0'))
        b[:6] = b[-6:] = 0.1; b[:, :6] = b[:, -6:] = 0.1
        paste(b, text_mask(nm, 240, 110, True), '#151515', 30, 15)
    for k in range(4):
        b = box('lvl%d' % k, 940 + 230 * k, 170, 220, 220, C('#6c1b24'))
        paste(b, text_mask('A' + str(k), 170, 150, True), '#f5f1ea', 25, 35)
    # the ATM's face and the bin's label (small, in the decal strip's spare corner)
    b = box('atm', 1870, 10, 160, 250, C('#2a3a4c'))
    b[20:110, 20:140] = C('#9fd0f0') * 0.9; b[30:50, 30:130] = C('#ffffff')
    b[130:220, 30:130] = C('#c9ccd0'); b[140:210:18, 30:130] = C('#5a5d60')
    paste(b, text_mask('כספומט', 120, 30), '#ffffff', 20, 222)
    # the main entrance's sign: Hebrew large, English under it, a door arrow (generic)
    b = box('entrance', 10, 400, 1000, 140, C('#6c1b24'))
    b[:5] = b[-5:] = C('#e9d9b0'); b[:, :5] = b[:, -5:] = C('#e9d9b0')
    paste(b, text_mask('כניסה', 430, 78), '#f5f1ea', 470, 10)
    paste(b, text_mask('ENTRANCE', 300, 34, True), '#e9d9b0', 535, 94)
    Yp, Xp = np.mgrid[0:140, 0:1000]
    b[(np.abs(Yp - 70) < 7) & (Xp > 120) & (Xp < 300)] = C('#f5f1ea')
    b[(Xp >= 300) & (Xp < 350) & (np.abs(Yp - 70) < (350 - Xp) * 0.9)] = C('#f5f1ea')
    b[(Xp >= 60) & (Xp < 72) & (Yp > 25) & (Yp < 115)] = C('#f5f1ea')
    S.put('decals', col, col)
    # the ads: the screens (landscape), the totems (portrait), the LED band, the banner, the directory map
    col, box = strip_painter('ads', '#101010')
    rr = np.random.default_rng(77)
    def ad(name, x0, y0, w, h_, bg0, bg1, word, fg, prod, k):
        b = box(name, x0, y0, w, h_, 0)
        yy, xx = np.mgrid[0:h_, 0:w] / np.array([max(1, h_ - 1), max(1, w - 1)])[:, None, None]
        b[:] = C(bg0)[None, None] * (1 - xx[..., None]) + C(bg1)[None, None] * xx[..., None]
        # a product: a phone, a bottle, a shoe, a cup, a figure (abstract shapes)
        cx, cy = (0.28 if w > h_ else 0.5) * w, (0.5 if w > h_ else 0.62) * h_
        Yp, Xp = np.mgrid[0:h_, 0:w]
        s_ = min(w, h_)
        if prod == 'phone':
            m_ = (np.abs(Xp - cx) < s_ * 0.16) & (np.abs(Yp - cy) < s_ * 0.32)
            b[m_] = C('#1c1c1e'); b[(np.abs(Xp - cx) < s_ * 0.13) & (np.abs(Yp - cy) < s_ * 0.28)] = C('#7fb7e6')
        elif prod == 'bottle':
            b[(np.abs(Xp - cx) < s_ * 0.12) & (Yp > cy - s_ * 0.15) & (Yp < cy + s_ * 0.3)] = C('#e9b04a')
            b[(np.abs(Xp - cx) < s_ * 0.05) & (Yp > cy - s_ * 0.3) & (Yp < cy - s_ * 0.15)] = C('#c9c9c9')
        elif prod == 'shoe':
            b[((Xp - cx) / (s_ * 0.3)) ** 2 + ((Yp - cy) / (s_ * 0.12)) ** 2 < 1] = C('#f2f2f2')
            b[(Yp > cy + s_ * 0.06) & (Yp < cy + s_ * 0.12) & (np.abs(Xp - cx) < s_ * 0.3)] = C('#e8631a')
        elif prod == 'cup':
            b[(np.abs(Xp - cx) < s_ * 0.14 - (Yp - cy) * 0.1) & (np.abs(Yp - cy) < s_ * 0.2)] = C('#f4efe6')
            b[(np.abs(Xp - cx) < s_ * 0.15) & (np.abs(Yp - cy + s_ * 0.2) < s_ * 0.03)] = C('#5b3a26')
        else:
            b[np.hypot(Xp - cx, Yp - (cy - s_ * 0.22)) < s_ * 0.1] = C('#e0b48f')
            b[(np.abs(Xp - cx) < s_ * 0.15) & (Yp > cy - s_ * 0.11) & (Yp < cy + s_ * 0.35)] = C(fg)
        if w > h_:
            paste(b, text_mask(word, int(w * 0.5), int(h_ * 0.3)), fg, int(w * 0.46), int(h_ * 0.2))
            paste(b, text_mask('קומה ' + str(k), int(w * 0.3), int(h_ * 0.14)), '#ffffff', int(w * 0.56), int(h_ * 0.62))
        else:
            paste(b, text_mask(word, int(w * 0.8), int(h_ * 0.14)), fg, int(w * 0.1), int(h_ * 0.08))
            paste(b, text_mask('קומה ' + str(k), int(w * 0.5), int(h_ * 0.07)), '#ffffff', int(w * 0.25), int(h_ * 0.25))
        b[:3] = b[-3:] = 0.05; b[:, :3] = b[:, -3:] = 0.05
        return b
    ads = [('ad0', '#e8e3d6', '#c9d6e6', 'חדש', '#1d4f9c', 'phone', 1), ('ad1', '#2b1d3f', '#7a2d5a', 'מבצע', '#ffd25a', 'bottle', 2),
           ('ad2', '#f2b33d', '#e2662a', 'קיץ', '#ffffff', 'shoe', 0), ('ad3', '#1f4b3c', '#3c7d5a', 'קפה', '#f2e9d0', 'cup', 2),
           ('ad4', '#0f2d52', '#2a6ab0', 'אופנה', '#ffffff', 'fig', 3), ('ad5', '#f4f1ea', '#e6d2c0', 'בשמים', '#7a1f2b', 'bottle', 1)]
    for k, (nm, a0, a1, wd, fg, pr, fl) in enumerate(ads):
        ad(nm, 10 + 250 * k, 10, 240, 135, a0, a1, wd, fg, pr, fl)
    for k, (nm, a0, a1, wd, fg, pr, fl) in enumerate([('tot0', '#1d4f9c', '#0f2d52', 'מבצע', '#ffffff', 'phone', 1),
                                                       ('tot1', '#f2b33d', '#c84a2a', 'חדש', '#ffffff', 'fig', 2)]):
        ad(nm, 1510 + 130 * k, 10, 120, 210, a0, a1, wd, fg, pr, fl)
    # the LED band round the balconies: three ads in a row, 8 m by 0.9 m
    b = box('led', 10, 160, 1260, 140, 0)
    for k in range(3):
        sub_b = b[:, k * 420:(k + 1) * 420]
        sub_b[:] = C(['#f4f4f0', '#141414', '#e8e3d6'][k])
        Yp, Xp = np.mgrid[0:140, 0:420]
        sub_b[(np.abs(Xp - 90) < 26) & (np.abs(Yp - 70) < 52)] = C('#1c1c1e')
        sub_b[(np.abs(Xp - 90) < 21) & (np.abs(Yp - 70) < 46)] = C(['#7fb7e6', '#e85a3a', '#5aa86a'][k])
        sub_b[(np.abs(Xp - 300) < 34) & (np.abs(Yp - 46) < 26)] = C('#e2542a')
        paste(sub_b, text_mask('חדש בקניון', 220, 34), '#ffffff' if k == 1 else '#202020', 190, 80)
        paste(sub_b, text_mask('A', 40, 40, True), '#ffffff', 280, 26)
    b[:3] = b[-3:] = 0.03
    # the banner (a freestanding display wall, 3 x 4.5 m)
    b = box('banner', 1290, 230, 210, 310, 0)
    Yp, Xp = np.mgrid[0:310, 0:210]
    b[:] = C('#1e4f9e') * (0.85 + 0.25 * (Yp / 310))[..., None]
    b[np.hypot(Xp - 70, Yp - 90) < 56] = C('#f4f4f0')
    b[np.hypot(Xp - 92, Yp - 110) < 18] = C('#d22f2a')
    b[(np.abs(Xp - 160) < 36) & (np.abs(Yp - 120) < 70)] = C('#e9ecef')
    b[(np.abs(Xp - 160) < 30) & (np.abs(Yp - 120) < 62)] = C('#9aa3ad')
    b[(Yp > 265)] = C('#eceae4')
    paste(b, text_mask('מחזירים', 110, 26), '#ffffff', 20, 160)
    paste(b, text_mask('ומחדשים', 110, 26), '#d22f2a', 20, 190)
    paste(b, text_mask('סלולר', 120, 34), '#1e4f9e', 60, 272)
    # the directory map (a totem's face): coloured plots, the atrium, a "you are here" dot, the title
    b = box('dir', 1510, 230, 120, 210, C('#f4f2ec'))
    pr_ = np.random.default_rng(31)
    for k in range(18):
        x0 = pr_.integers(8, 90); y0 = pr_.integers(50, 180); b[y0:y0 + 18, x0:x0 + 22] = np.array(goods)[k % 8] * 0.7 + 0.25
    b[60:190, 52:66] = C('#d8d2c4'); b[118:126, 54:64] = C('#d22f2a')
    b[:40] = C('#6c1b24'); paste(b[:40], text_mask('מפת המרכז', 100, 28), '#ffffff', 10, 6)
    # the screens' black bezels for the stairs' signs: plain
    S.put('ads', col, col)
    return S, DEC


def tex_floor():
    """the atrium's ground floor (photos u08, u16): bands along the aisle (so they curve with it) of burgundy
    terracotta, black and grey stone, cream dividers, a grey strip by the shops; big square slabs set diagonally in
    each band, grout, a polished mottle. u: 10 m along the aisle (tiles), v: the aisle's whole width (22 m)"""
    NX, NY = 1024, 2048
    X, Y = np.meshgrid((np.arange(NX) + 0.5) / NX * 10, (np.arange(NY) + 0.5) / NY * 2 * HW - HW)
    T = np.abs(Y)
    bands = [(0.0, 1.7, '#7d4536'), (1.7, 3.5, '#cbbca4'), (3.5, 5.6, '#7d4536'), (5.6, 7.4, '#3e3a38'),
             (7.4, 9.3, '#cbbca4'), (9.3, 99, '#c2b6a4')]
    c = np.zeros(X.shape + (3,), np.float32)
    for t0, t1, h in bands:
        c = np.where(((T >= t0) & (T < t1))[..., None], C(h), c)
    # the diagonal slabs (1.2 m): alternate a shade within each band; the grout on a 0.6 m grid
    dg = (np.floor((X + Y) / 1.2) + np.floor((X - Y) / 1.2)) % 2
    c = c * (1 + 0.07 * (dg - 0.5))[..., None]
    c = c * (1 + 0.1 * (fbm(NY, NX, 12, 6, 3, 500) - 0.5) + 0.06 * (vnoise(NY, NX, 400, 200, 501) - 0.5))[..., None]
    spk = vnoise(NY, NX, 900, 450, 502) > 0.86
    c[spk] *= 1.12
    gr = (((X + Y) / 0.6 * math.sqrt(0.5)) % (1 / math.sqrt(0.5)) < 0.03) | (((X - Y) / 0.6 * math.sqrt(0.5)) % (1 / math.sqrt(0.5)) < 0.03)
    c[gr] *= 0.72
    # the cream dividers between the bands, a tactile strip by the shops
    for t0, t1, h in bands[1:]:
        c = np.where((np.abs(T - t0) < 0.04)[..., None], C('#d9ccb5'), c)
    tac = (np.abs(T - 9.9) < 0.15)
    c = np.where(tac[..., None], C('#3a3a3a') * (1 + 0.5 * (((X % 0.05) < 0.025) & ((Y % 0.05) < 0.025)))[..., None], c)
    return c[::-1]


def tex_pavers(N=1024):
    """grey-brown concrete pavers, 0.5 x 0.4 m in staggered rows, 4 m tile"""
    X, Y = np.meshgrid((np.arange(N) + 0.5) / N * 4, (np.arange(N) + 0.5) / N * 4)
    row = np.floor(Y / 0.4).astype(int); xo = X + (row % 2) * 0.25
    ix = np.floor(xo / 0.5).astype(int) % 8
    sh = np.random.default_rng(600).uniform(-0.07, 0.07, (10, 8)).astype(np.float32)
    c = C('#6e6258')[None, None] * (1 + sh[row % 10, ix] + 0.08 * (fbm(N, N, 4, 4, 3, 601) - 0.5) + 0.06 * (vnoise(N, N, 160, 160, 602) - 0.5))[..., None]
    j = ((xo % 0.5) < 0.012) | ((Y % 0.4) < 0.012)
    c[j] *= 0.62
    return c


def tex_roof(N=1024):
    """the parking decks: grey asphalt, white bay lines (2.5 m bays), worn; 10 m tile"""
    X, Y = np.meshgrid((np.arange(N) + 0.5) / N * 10, (np.arange(N) + 0.5) / N * 10)
    c = C('#5d5e5f')[None, None] * (1 + 0.12 * (fbm(N, N, 5, 5, 4, 700) - 0.5) + 0.1 * (vnoise(N, N, 300, 300, 701) - 0.5))[..., None]
    ln_ = ((X % 2.5) < 0.06) & ((Y % 10) > 0.6) & ((Y % 10) < 5.2)
    ln_ |= (np.abs((Y % 10) - 5.2) < 0.05)
    wear = vnoise(N, N, 40, 40, 702) > 0.35
    c = np.where((ln_ & wear)[..., None], C('#d9d8d2'), c)
    return c


def tex_plants(N=1024):
    """foliage with an alpha mask: hanging vines (left half), a planter's bush (top right), big leaves (bottom right)"""
    col = np.zeros((N, N, 3), np.float32); al = np.zeros((N, N), np.float32)
    r = np.random.default_rng(800)
    greens = [C(h) for h in ('#2f5a26', '#3d6e2c', '#4f8034', '#26491f', '#5c8a3a', '#6f9a45')]
    def leaf(cx, cy, rx, ry, a, cc):
        x0, x1 = int(max(0, cx - rx - 2)), int(min(N, cx + rx + 3)); y0, y1 = int(max(0, cy - rx - 2)), int(min(N, cy + rx + 3))
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1]
        u = (xx - cx) * math.cos(a) + (yy - cy) * math.sin(a); v = -(xx - cx) * math.sin(a) + (yy - cy) * math.cos(a)
        d = (u / rx) ** 2 + (v / ry) ** 2
        m = d < 1
        sh = (0.7 + 0.45 * (1 - d) - 0.15 * (np.abs(v) < ry * 0.08))[..., None]
        col[y0:y1, x0:x1] = np.where(m[..., None], cc * sh, col[y0:y1, x0:x1]); al[y0:y1, x0:x1] = np.maximum(al[y0:y1, x0:x1], m)
    # vines: strands from the top (row 0) down, swaying
    for s in range(22):
        x0 = r.uniform(15, N / 2 - 15); L = r.uniform(0.45, 1.0) * N; ph = r.uniform(0, 6.28); amp = r.uniform(4, 18)
        for y in np.arange(0, L, 9):
            x = x0 + amp * math.sin(y / 70 + ph)
            col[int(y):int(y) + 9, int(x):int(x) + 2] = C('#3b4a22'); al[int(y):int(y) + 9, int(x):int(x) + 2] = 1
            for side in (-1, 1):
                if r.random() < 0.8:
                    leaf(x + side * r.uniform(3, 9), y + r.uniform(-3, 3), r.uniform(6, 11), r.uniform(4, 7), r.uniform(-1.2, 1.2), greens[r.integers(0, 6)])
    # bush (right half, top half of the image: rows 0..N/2)
    for k in range(1500):
        x = r.uniform(N / 2 + 10, N - 10); yb = N / 2 - 10; top = 60 + 90 * (0.5 + 0.5 * math.sin(x / 40))
        y = r.uniform(top, yb)
        leaf(x, y, r.uniform(8, 16), r.uniform(5, 9), r.uniform(0, 3.14), greens[r.integers(0, 6)] * r.uniform(0.8, 1.15))
    # big tropical leaves (right half, bottom half)
    for k in range(60):
        x = r.uniform(N / 2 + 40, N - 40); y = r.uniform(N / 2 + 60, N - 30)
        leaf(x, y, r.uniform(30, 55), r.uniform(16, 28), r.uniform(-2.5, -0.6), greens[r.integers(0, 6)])
    return col, al


def tex_sky(N=256):
    X, Y = np.meshgrid((np.arange(N) + 0.5) / N, (np.arange(N) + 0.5) / N)
    c = np.ones((N, N, 3), np.float32) * C('#f3eee2') * (1 + 0.04 * (vnoise(N, N, 6, 6, 900) - 0.5))[..., None]
    c[(X % (1 / 6)) < 0.012] *= 0.78
    return c


# ---------------------------------------------------------------- images and materials
def save_img(name, arr, srgb=True, alpha=None):
    h, w = arr.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=alpha is not None)
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    a = np.ones((h, w, 4), np.float32); a[..., :3] = np.clip(arr[::-1], 0, 1)
    if alpha is not None:
        a[..., 3] = np.clip(alpha[::-1], 0, 1)
    im.pixels.foreach_set(a.ravel()); im.update()
    ext = '.png' if alpha is not None else '.jpg'
    path = os.path.join(TMP, name + ext)
    im.filepath_raw = path; im.file_format = 'PNG' if alpha is not None else 'JPEG'
    im.save(filepath=path, quality=88)
    bpy.data.images.remove(im)
    im = bpy.data.images.load(path); im.name = name
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    return im


def tex_mat(name, img, rough=0.8, metal=0.0, emis=None, clip=False, double=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emis is not None:
        e = nt.nodes.new('ShaderNodeTexImage'); e.image = emis
        nt.links.new(e.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.0
    if clip:
        r = nt.nodes.new('ShaderNodeMath'); r.operation = 'ROUND'
        nt.links.new(t.outputs['Alpha'], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Alpha'])
        m.surface_render_method = 'DITHERED'
    m.use_backface_culling = not double
    return m


def glass_mat(name, colour, alpha, rough=0.05, img=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    if img is not None:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = tuple(colour) + (1,)
    b.inputs['Roughness'].default_value = rough; b.inputs['Alpha'].default_value = alpha
    m.surface_render_method = 'BLENDED'; m.use_backface_culling = False
    return m


MAT = {}
FAC = INT = SHP = None
DEC = {}


def make_materials():
    global FAC, INT, SHP, DEC
    FAC = make_facade(); INT = make_interior(); SHP, DEC = make_shops()
    MAT['fac'] = tex_mat('dz_facade_Lit', save_img('dz_facade', FAC.col), 0.85, emis=save_img('dz_facade_e', FAC.lit))
    MAT['int'] = tex_mat('dz_interior_Lit', save_img('dz_interior', INT.col), 0.55, emis=save_img('dz_interior_e', INT.lit))
    sh = save_img('dz_shops', SHP.col)
    MAT['shop'] = tex_mat('dz_shops_Lit', sh, 0.3, emis=sh)
    MAT['floor'] = tex_mat('dz_floor', save_img('dz_floor', tex_floor()), 0.22)
    MAT['pave'] = tex_mat('dz_paving', save_img('dz_paving', tex_pavers()), 0.9)
    MAT['roof'] = tex_mat('dz_roof', save_img('dz_roof', tex_roof()), 0.92)
    MAT['glass'] = glass_mat('dz_Glass', (0.45, 0.53, 0.56), 0.13)
    MAT['sky'] = tex_mat('dz_skylight', save_img('dz_skylight', tex_sky()), 0.6, emis=save_img('dz_skylight_e', tex_sky()))
    MAT['plantb'] = tex_mat('dz_plant_Bake', save_img('dz_plant_Bake', tex_leaves()), 0.7, double=True)
    MAT['shopin'] = tex_mat('dz_shopin_Bake', save_img('dz_shopin_Bake', tex_shopin()), 0.6)
    log('materials', len(MAT))


PERIOD = {'fac': 7.0, 'int': 6.0, 'shop': 18.0}
SHEET = {}


def VR(mat, strip, hb=None, stretch=True):
    return SHEET[mat].vr(strip, hb, stretch)


# ---------------------------------------------------------------- mesh building (game coordinates)
class MB:
    def __init__(self):
        self.G = {}

    def add(self, mat, pts, uvs, want=None):
        if want is not None:
            n = newell(pts)
            if n[0] * want[0] + n[1] * want[1] + n[2] * want[2] < 0:
                pts = pts[::-1]; uvs = uvs[::-1]
        if abs(sum(abs(v) for v in newell(pts))) < 1e-7:
            return
        V, F, U = self.G.setdefault(mat, ([], [], []))
        b = len(V); V.extend(pts); F.append(list(range(b, b + len(pts)))); U.extend(uvs)

    def build(self, prefix):
        obs = []
        for mat, (V, F, U) in self.G.items():
            me = bpy.data.meshes.new(prefix + mat)
            me.from_pydata([(x, -z, y) for x, y, z in V], [], F)
            uv = me.uv_layers.new(name='UVMap')
            uv.data.foreach_set('uv', np.array(U, np.float32).ravel())
            bm = bmesh.new(); bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)
            bm.to_mesh(me); bm.free()
            if mat not in ('plant', 'plantb', 'glass', 'sky'):
                me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
                try:
                    me.set_sharp_from_angle(angle=math.radians(32))
                except Exception:
                    pass
            me.materials.append(MAT[mat])
            ob = bpy.data.objects.new(prefix + mat, me); bpy.context.scene.collection.objects.link(ob)
            obs.append(ob)
        return obs


def newell(P):
    nx = ny = nz = 0.0
    for i in range(len(P)):
        x0, y0, z0 = P[i]; x1, y1, z1 = P[(i + 1) % len(P)]
        nx += (y0 - y1) * (z0 + z1); ny += (z0 - z1) * (x0 + x1); nz += (x0 - x1) * (y0 + y1)
    return (nx, ny, nz)


MX = MB()         # (the outside: lit by the game's sun)
MI = MB()         # (the inside: its light baked)
M = MX


def wall(a, b, y0, y1, mat, strip, s0, s1, want=None, stretch=True, uvoff=0.0):
    """a vertical quad a->b (game x,z) from y0 to y1; facing (-dz, dx) unless want is given"""
    if want is None:
        n = onorm(a, b); want = (n[0], 0.0, n[1])
    if mat in SHEET:
        P = PERIOD[mat]; u0, u1 = s0 / P + uvoff, s1 / P + uvoff
        v0, v1 = VR(mat, strip, y1 - y0, stretch)
    elif mat == 'pave':
        u0, u1, v0, v1 = s0 / 4, s1 / 4, y0 / 4, y1 / 4
    else:
        u0, u1, v0, v1 = s0 / 3, s1 / 3, y0 / 3, y1 / 3
    if dot(onorm(a, b), (want[0], want[2])) < 0:        # (seen from the other side: u runs the other way, no mirrored signs)
        u0, u1 = -u0, -u1
    M.add(mat, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])],
          [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], want)


def wall_run(P, closed, bands, s_start=0.0, pick=None):
    """walls along the polyline: bands [(y0, y1, mat, strip, stretch)], or pick(i, a, b, s_mid) -> bands"""
    n = len(P); m = n if closed else n - 1; s = s_start
    for i in range(m):
        a, b = P[i], P[(i + 1) % n]; L = ln(sub(b, a))
        if L < 1e-4:
            continue
        bb = pick(i, a, b, s + L / 2) if pick else bands
        for y0, y1, mat, strip, st in bb:
            wall(a, b, y0, y1, mat, strip, s, s + L, stretch=st)
        s += L
    return s


def cap(outer, holes, y, mat, up=True, uvfn=None):
    verts = list(outer) + [p for h in holes for p in h]
    loops = [[Vector((p[0], p[1], 0)) for p in outer]] + [[Vector((p[0], p[1], 0)) for p in h] for h in holes]
    tris = tessellate_polygon(loops)
    uvfn = uvfn or (lambda p: (p[0] / 4, -p[1] / 4))
    for t in tris:
        pts = [(verts[i][0], y, verts[i][1]) for i in t]
        M.add(mat, pts, [uvfn(verts[i]) for i in t], (0, 1 if up else -1, 0))


def band_between(P, Q, yP, yQ, mat, uvfn, want):
    """quads between two polylines of the same count (a strip of floor, ceiling or a sloped soffit)"""
    for i in range(len(P) - 1):
        pts = [(P[i][0], yP, P[i][1]), (P[i + 1][0], yP, P[i + 1][1]), (Q[i + 1][0], yQ, Q[i + 1][1]), (Q[i][0], yQ, Q[i][1])]
        uvs = [uvfn(i, 0), uvfn(i + 1, 0), uvfn(i + 1, 1), uvfn(i, 1)]
        M.add(mat, pts, uvs, want)


def decal(c, right, normal, w, h, name):
    """a sign quad (dz_shops_Lit, its rect in the decal strip) centred at c (x, y, z), facing normal (x, z)"""
    u0, v0, u1, v1 = DEC[name]
    nx, nz = normal; rx, rz = nz, -nx                   # (the viewer's right, facing the sign)
    x, y, z = c[0] + nx * 0.03, c[1], c[2] + nz * 0.03
    pts = [(x - rx * w / 2, y - h / 2, z - rz * w / 2), (x + rx * w / 2, y - h / 2, z + rz * w / 2),
           (x + rx * w / 2, y + h / 2, z + rz * w / 2), (x - rx * w / 2, y + h / 2, z - rz * w / 2)]
    M.add('shop', pts, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (nx, 0, nz))


def tex_leaves(N=256):
    """the plants' colours, lighting painted in (drawn unlit): three greens and a pot, each a leaf diamond with a
    light middle, darker edges and a midrib"""
    X, Y = np.meshgrid((np.arange(N) + 0.5) / N, (np.arange(N) + 0.5) / N)
    col = np.zeros((N, N, 3), np.float32)
    greens = [C('#355f28'), C('#244a1f'), C('#4f7a33'), C('#d8d2c6')]
    for q in range(4):
        x0, y0 = (q % 2) * 0.5, (q // 2) * 0.5
        lx, ly = (X - x0) / 0.5, (Y - y0) / 0.5
        sel = (lx >= 0) & (lx < 1) & (ly >= 0) & (ly < 1)
        if q == 3:
            c = greens[3][None, None] * (0.75 + 0.3 * ly)[..., None]            # (the pots: off-white, darker low down)
        else:
            d = np.abs(lx - 0.5) + np.abs(ly - 0.5)                         # (the diamond's 'radius')
            c = greens[q][None, None] * (1.1 - 0.7 * d)[..., None]
            c = np.where((np.abs(ly - 0.5) < 0.02)[..., None], c * 1.25, c)    # (the midrib)
            c = c * (0.85 + 0.3 * lx)[..., None]                                # (lighter toward the tip)
        col = np.where(sel[..., None], c, col)
    return col[::-1]


INST = {}                  # (type -> [[x, y, z, yaw, scale]]: the game's InstancedMesh)
VINES = {2.0: 'vine2', 4.0: 'vine4', 7.0: 'vine7'}


def inst(kind, x, y, z, d, s=1.0):
    a = math.atan2(-d[1], d[0])
    INST.setdefault(kind, []).append([round(x, 3), round(y, 3), round(z, 3), round(a, 4), round(s, 3)])


def card(p, d, y0, y1, w, region):
    """foliage (opaque 3D prototypes, instanced): a creeper hanging from y1, a planter's bush or a pot plant at y0"""
    if region == 'vine':
        L = y1 - y0
        k = min(VINES, key=lambda v: abs(math.log(L / v)))
        sc = min(1.3, max(0.75, L / k))
        n = 1 if w < 1.8 else 2
        for i in range(n):
            q = add(p, mul(d, (i - (n - 1) / 2) * 0.9))
            inst(VINES[k], q[0], y1, q[1], d, sc)
    elif region == 'bush':
        n = max(1, int(round(w / 1.4)))
        sc = min(1.1, max(0.75, (y1 - y0) / 0.8))
        for i in range(n):
            q = add(p, mul(d, (i - (n - 1) / 2) * 1.4))
            inst('bush', q[0], y0, q[1], d, sc)
    else:
        inst('leafy', p[0], y0, p[1], d, max(0.6, (y1 - y0) / 1.2))


def build_inst_protos():
    """the plant prototypes at the origin: creepers of three lengths (hanging down from y 0), a planter's bush
    (1.4 m long, 0.8 high) and a pot plant with broad leaves; opaque leaves (two triangles each), one material"""
    r = np.random.default_rng(1234)
    def leafq(B, c, u, w, l, wd, q):
        x0, y0 = (q % 2) * 0.5, (q // 2) * 0.5
        P = [tuple(c[i] - u[i] * l / 2 for i in range(3)), tuple(c[i] + w[i] * wd / 2 for i in range(3)),
             tuple(c[i] + u[i] * l / 2 for i in range(3)), tuple(c[i] - w[i] * wd / 2 for i in range(3))]
        U = [(x0 + 0.02, y0 + 0.25), (x0 + 0.25, y0 + 0.48), (x0 + 0.48, y0 + 0.25), (x0 + 0.25, y0 + 0.02)]
        B.add('plantb', P, U)
    def unit(v):
        n = math.sqrt(sum(a * a for a in v)) or 1.0; return tuple(a / n for a in v)
    def cross(a, b):
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    obs = []
    for Lv, name in ((2.0, 'vine2'), (4.0, 'vine4'), (7.0, 'vine7')):
        B = MB()
        for sidx in range(5):
            x0 = -0.6 + 1.2 * sidx / 4 + r.uniform(-0.1, 0.1); L = Lv * r.uniform(0.55, 1.0)
            ph = r.uniform(0, 6.28); amp = r.uniform(0.03, 0.12); zo = r.uniform(-0.05, 0.08)
            y = -0.05; k = 0
            while y > -L:
                x = x0 + amp * math.sin(-y / 0.6 + ph); z = zo + 0.04 * math.sin(-y / 0.9 + ph * 2)
                side = 1 if k % 2 else -1
                a = r.uniform(-0.6, 0.6)
                u = unit((side * math.cos(a) * 0.8, -0.55, math.sin(a) * 0.8 + 0.25))
                w = unit(cross(u, (0.0, 0.0, 1.0)) if abs(u[2]) < 0.9 else cross(u, (1.0, 0.0, 0.0)))
                sz = r.uniform(0.8, 1.2) * (1.0 if -y < L - 0.6 else 0.7)
                leafq(B, (x + side * 0.03, y, z), u, w, 0.1 * sz, 0.07 * sz, int(r.integers(0, 3)))
                y -= 0.075; k += 1
        obs += B.build('INSTB_'); obs[-1].name = 'INST_' + name; obs[-1].data.name = 'INST_' + name
    # the planter's bush: leaves in a half ellipsoid
    B = MB()
    for k in range(320):
        th = r.uniform(0, 2 * math.pi); ph = r.uniform(0, math.pi / 2)
        c = (0.7 * math.cos(th) * math.cos(ph), 0.05 + 0.75 * math.sin(ph) * r.uniform(0.6, 1.0), 0.3 * math.sin(th) * math.cos(ph))
        u = unit((r.uniform(-1, 1), r.uniform(0.1, 1.0), r.uniform(-1, 1))); w = unit(cross(u, (0.0, 1.0, 0.0)) if abs(u[1]) < 0.95 else cross(u, (1.0, 0.0, 0.0)))
        leafq(B, c, u, w, r.uniform(0.09, 0.14), r.uniform(0.055, 0.085), int(r.integers(0, 3)))
    obs += B.build('INSTB_'); obs[-1].name = 'INST_bush'; obs[-1].data.name = 'INST_bush'
    # the pot plant: an off-white pot, broad leaves arching out
    B = MB()
    n = 10
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for (ra, ya), (rb, yb) in (((0.3, 0.0), (0.34, 0.5)),):
            P = [(ra * math.cos(a0), ya, ra * math.sin(a0)), (ra * math.cos(a1), ya, ra * math.sin(a1)),
                 (rb * math.cos(a1), yb, rb * math.sin(a1)), (rb * math.cos(a0), yb, rb * math.sin(a0))]
            B.add('plantb', P, [(0.52, 0.52), (0.98, 0.52), (0.98, 0.98), (0.52, 0.98)], None)
    for k in range(14):
        a = 2 * math.pi * k / 14 + r.uniform(-0.2, 0.2); tilt = r.uniform(0.25, 0.9); L = r.uniform(0.55, 0.85)
        base = (0.05 * math.cos(a), 0.45, 0.05 * math.sin(a))
        dirv = unit((math.cos(a) * math.cos(tilt), math.sin(tilt), math.sin(a) * math.cos(tilt)))
        c = tuple(base[i] + dirv[i] * L * 0.55 for i in range(3))
        w = unit(cross(dirv, (0.0, 1.0, 0.0)))
        leafq(B, c, dirv, w, L, L * 0.42, int(r.integers(0, 3)))
    obs += B.build('INSTB_'); obs[-1].name = 'INST_leafy'; obs[-1].data.name = 'INST_leafy'
    return obs


# ---------------------------------------------------------------- the props (propkit, baked into one atlas)
def bw(x, y, z):
    return (x, -z, y)


def yaw(d):
    """Blender z-rotation turning local +x to the game direction d (x, z)"""
    return RZ(math.degrees(math.atan2(-d[1], d[0])))


class Props:
    def __init__(self, prefix='DZ_props_'):
        self.B = {}; self.prefix = prefix

    def get(self, k):
        if k not in self.B:
            self.B[k] = Build(self.prefix + k)
        return self.B[k]

    def box(self, k, c, d, size, key, bevel=0.0, pitch=0.0):
        """a box, bottom centre at c (game x, y, z), its local x along d (x, z)"""
        rot = yaw(d) @ RY(pitch) if pitch else yaw(d)
        self.get(k).box(size, key, at=bw(*c), bevel=bevel, rot=rot)

    def strut(self, k, p0, p1, w, key):
        a = Vector(bw(*p0)); b = Vector(bw(*p1)); dv = b - a
        rot = Vector((0, 0, 1)).rotation_difference(dv).to_matrix()
        self.get(k).box((w, w, dv.length), key, at=tuple(a), rot=rot)

    def tube(self, k, pts, r, key, segs=8):
        self.get(k).tube([bw(*p) for p in pts], r, key, segs=segs, bend=0.05)

    def cyl(self, k, c, r, h, key, axis=None, segs=16):
        """a disc/cylinder; axis None: upright; else facing the game direction axis (x, z)"""
        if axis is None:
            self.get(k).cyl(r, r, h, key, at=bw(*c), segs=segs)
        else:
            rot = yaw(axis) @ RY(90)
            self.get(k).cyl(r, r, h, key, at=bw(*c), rot=rot, segs=segs)

    def prism(self, k, poly, depth, key, c, d):
        """a profile poly [(a along d, b up)] extruded depth across, placed at c (game), along d"""
        self.get(k).prism(poly, depth, key, axis='y', at=bw(*c), rot=yaw(d))

    def done(self):
        return [b.done() for b in self.B.values()]


PRX = Props()     # (the outside's props: one PBR atlas)
PRI = Props('DZI_props_')     # (the inside's props: baked with the interior)
PR = PRX


def mode(inside):
    """build into the interior (baked) or the exterior (sun-lit) sets"""
    global M, PR
    M, PR = (MI, PRI) if inside else (MX, PRX)


# ---------------------------------------------------------------- buildings
class Bld:
    pass


def make_building(raw, chain_idx, name):
    """the outline filleted (rounded corners), its arcade chain set back ARC_D (pillars stay on the outline)"""
    o = Bld(); o.name = name
    idx = list(range(len(raw)))
    if area2(raw) > 0:
        raw = raw[::-1]; idx = idx[::-1]
    n = len(raw); inset = set(chain_idx)
    k0 = next(k for k in range(n) if idx[k] in inset and idx[k - 1] not in inset)
    k1 = k0
    while idx[(k1 + 1) % n] in inset:
        k1 = (k1 + 1) % n
    # rotate so the chain starts at 0
    raw = raw[k0:] + raw[:k0]; idx = idx[k0:] + idx[:k0]
    m = (k1 - k0) % n                              # (chain: raw[0..m])
    o.raw = raw; o.idx = idx
    chain = raw[:m + 1]
    # the outline: rounded corners but the chain's two ends kept sharp (the arcade's ends)
    O = fillet(raw, 3.5, closed=True, keep=(0, m))
    j1 = min(range(len(O)), key=lambda j: ln(sub(O[j], raw[m])))
    o.O = O; o.cout = O[:j1 + 1]; o.rest = O[j1:] + [O[0]]
    ci = offset(chain, -ARC_D, closed=False)
    o.cin = fillet(ci, 1.5, closed=False)
    o.G = [o.cout[0]] + o.cin + [o.cout[-1]] + O[j1 + 1:]    # (the ground floor: the arcade set in)
    return o


def facade_bands(kind, arcade):
    """the bands of the outer walls above the ground floor (photos: the ribbon band low, just over the arcade; a big
    wall of stone panels; A: a row of portholes high up, the planted ledge, set-back top; B: parapet, lamps)"""
    y = 4.4 if arcade else 5.0
    b = [(y, 6.0, 'fac', 'fascia', True), (6.0, 8.8, 'fac', 'ribbon', True)]
    if kind == 'A':
        b += [(8.8, 12.8, 'fac', 'plain', False), (12.8, 15.8, 'fac', 'octa', True), (15.8, 18.6, 'fac', 'plain', False),
              (18.6, 19.6, 'fac', 'fascia', True)]
    else:
        b += [(8.8, 12.8, 'fac', 'plain', False), (12.8, 16.8, 'fac', 'plain', False), (16.8, 20.8, 'fac', 'plain', False),
              (20.8, 21.8, 'fac', 'plain', False), (21.8, TOP, 'fac', 'parapet', True)]
    return b


def ground_band(s_mid, shopfront):
    if shopfront:
        return [(0.0, 0.12, 'fac', 'fascia', True), (0.12, 4.52, 'shop', 'row%d' % (int(s_mid / 18) % 6), True),
                (4.52, 5.0, 'int', 'shopbase', True)]
    return [(0.0, 5.0, 'fac', 'stone', False)]


def build_arcade(o, kind):
    # the arcade's floor (pavers at 0.12), its rounded concrete soffit edge and dark ceiling, the pillars
    N = max(8, int(cum(o.cout)[-1] / 1.5))
    P = resample(o.cout, cum(o.cout)[-1] / N); Q = resample(o.cin, cum(o.cin)[-1] / N)
    n = min(len(P), len(Q)); P, Q = P[:n], Q[:n]
    SP = cum(P)
    uvw = lambda i, j: (lerp(P[i], Q[i], j)[0] / 4, -lerp(P[i], Q[i], j)[1] / 4)
    band_between(P, Q, 0.12, 0.12, 'pave', uvw, (0, 1, 0))
    prof = [(0.0, 4.4), (0.04, 4.72), (0.13, 4.92), (0.3, 5.0)]
    for (f0, y0), (f1, y1) in zip(prof[:-1], prof[1:]):
        A_ = [lerp(P[i], Q[i], f0) for i in range(n)]; B_ = [lerp(P[i], Q[i], f1) for i in range(n)]
        va, vb = VR('fac', 'plain', 4.0)
        band_between(A_, B_, y0, y1, 'fac', lambda i, j: (SP[i] / 7, va + (vb - va) * (0.2 + 0.1 * (j + f0 * 10))), (0, -1, 0))
    A_ = [lerp(P[i], Q[i], 0.3) for i in range(n)]
    v0, v1 = VR('int', 'darkceil', 4.0, False)
    band_between(A_, Q, 5.0, 5.0, 'int', lambda i, j: (SP[i] / 6, v0 + (v1 - v0) * (0.3 + 0.7 * j) * ARC_D / 4), (0, -1, 0))
    # the curb face along the outline
    wall_run(o.cout, False, [(0.0, 0.12, 'fac', 'fascia', True)])
    # pillars on the outline, about every 7.5 m, stone clad
    L = cum(o.cout)[-1]; npil = max(1, int(round(L / 7.5)))
    o.pillars = []
    for k in range(npil + 1):
        s = L * k / npil
        p, i = at_len(o.cout, cum(o.cout), s)
        d = nrm(sub(o.cout[min(i, len(o.cout) - 1)], o.cout[max(i - 1, 0)]))
        nin = (d[1], -d[0])
        c = add(p, mul(nin, 0.5))
        q = [add(add(c, mul(d, sx * 0.45)), mul(nin, sz * 0.45)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        if area2(q) > 0:
            q = q[::-1]
        wall_run(q, True, [(0.0, 4.6, 'fac', 'stone', False)])
        o.pillars.append(q)


def build_exterior(o, kind):
    """the outer walls: the ground floor on G (shopfronts, the arcade's back wall), the upper bands on O"""
    # ground floor
    Gc = o.G; n = len(Gc); s = 0.0
    nin = len(o.cin)
    for i in range(n):
        a, b = Gc[i], Gc[(i + 1) % n]; L = ln(sub(b, a))
        if L < 1e-4:
            continue
        sm = s + L / 2
        on_cin = 1 <= i <= nin - 1 + 0                          # (segments between cin points: G[1..nin])
        is_cin = 1 <= i < nin
        skip = False
        for (s0, s1, kind_) in o.openings:
            if s0 <= sm <= s1:
                skip = kind_
        if skip == 'gate':
            pass
        elif skip == 'ramp':
            wall(a, b, 4.0, 5.0, 'fac', 'fascia', s, s + L)
        else:
            shopfront = is_cin or (int(sm / 18) % 3 != 2)
            for y0, y1, mat, strip, st in ground_band(sm, shopfront):
                if is_cin and y0 == 0.0:
                    continue
                wall(a, b, max(y0, 0.12) if is_cin else y0, y1, mat, strip, s, s + L, stretch=st)
        s += L
    # upper walls on the outline
    nc = len(o.cout)
    def pick(i, a, b, sm):
        return facade_bands(kind, i < nc - 1)
    wall_run(o.O, True, None, pick=pick)
    # the arcade's end walls above (between the outline and the set-in ground floor, under the soffit): none needed


def build_A_top(o):
    # A: the planted ledge at 19.6, the set-back top storey to the roof deck
    S = offset(o.O, -2.0, closed=True)
    o.S = S
    cap(o.O, [S], 19.6, 'pave', True)
    wall_run(S, True, [(19.6, TOP - 0.0, 'fac', 'plain', False)])
    # greenery spilling over the ledge (vines) and a planter's bushes along it
    L = cum(o.O, True)[-1]; Oc = o.O + [o.O[0]]; SO = cum(Oc)
    s = 1.0
    while s < L:
        p, i = at_len(Oc, SO, s); d = nrm(sub(Oc[i], Oc[i - 1])); out = (-d[1], d[0])
        w = rng.uniform(2.0, 3.2)
        card(add(p, mul(out, 0.12)), d, 19.75 - rng.uniform(1.6, 3.2), 19.75, w, 'vine')
        card(add(p, mul(out, -0.4)), d, 19.5, 19.5 + rng.uniform(0.7, 1.1), w * 1.1, 'bush')
        s += rng.uniform(2.2, 3.4)


def build_roof(o, holes):
    """the roof parking deck: asphalt with bays, a low parapet, light poles, simple cars (props)"""
    R = o.S if hasattr(o, 'S') else o.O
    cap(R, holes, TOP, 'roof', True, lambda p: (p[0] / 10, -p[1] / 10))
    I = offset(R, -0.25, closed=True)
    wall_run(R, True, [(TOP, TOP + 1.1, 'fac', 'parapet', True)])
    wall_run(I[::-1], True, [(TOP, TOP + 1.1, 'fac', 'parapet', True)])
    cap(R, [I], TOP + 1.1, 'fac', True, lambda p: (p[0] / 7, sum(VR('fac', 'fascia')) / 2))
    return R


def roof_cars_and_poles(R, holes, avoid, seed):
    r = np.random.default_rng(seed)
    keys = ['car_silver', 'car_white', 'car_dark', 'car_blue', 'car_red', 'car_white', 'car_silver']
    xs = [p[0] for p in R]; zs = [p[1] for p in R]
    cnt = 0
    for x in np.arange(min(xs) + 3, max(xs) - 3, 2.6):
        for z in np.arange(min(zs) + 3, max(zs) - 3, 5.6):
            p = (x + r.uniform(-0.2, 0.2), z)
            if not pip(p, R) or ring_dist(p, R) < 3.5 or any(pip(p, h) or ring_dist(p, h) < 3 for h in holes + avoid):
                continue
            if r.random() < 0.55:
                continue
            k = keys[r.integers(0, len(keys))]; d = (0.0, 1.0)
            PR.box('cars', (p[0], TOP, p[1]), d, (4.3, 1.8, 0.75), k)
            PR.box('cars', (p[0] + 0.0, TOP + 0.72, p[1] + 0.25), d, (2.3, 1.6, 0.58), k)
            PR.box('cars', (p[0], TOP + 0.78, p[1] + 0.25), d, (2.35, 1.5, 0.42), 'glass_dark')
            cnt += 1
    # light poles every ~25 m inside the parapet
    Rc = R + [R[0]]; SR = cum(Rc); s = 5.0
    while s < SR[-1]:
        p, i = at_len(Rc, SR, s); d = nrm(sub(Rc[i], Rc[i - 1])); nin = (d[1], -d[0])
        q = add(p, mul(nin, 1.2))
        PR.cyl('ext', (q[0], TOP, q[1]), 0.08, 7.0, 'paint_grey', segs=8)
        PR.box('ext', (q[0] + nin[0] * 0.5, TOP + 6.9, q[1] + nin[1] * 0.5), nin, (1.1, 0.25, 0.15), 'paint_grey')
        s += 25.0
    return cnt


def roof_pavilion(o, raw_i0, raw_i1):
    """the long pavilion with arched openings along an edge of B's roof deck (photos)"""
    a = o.raw[o.idx.index(raw_i0)]; b = o.raw[o.idx.index(raw_i1)]
    d = nrm(sub(b, a)); L = ln(sub(b, a)); nin = (d[1], -d[0])
    if not pip(add(lerp(a, b, 0.5), mul(nin, 5)), o.raw):
        nin = (-nin[0], -nin[1])
    p0 = add(add(a, mul(nin, 4.5)), mul(d, 6)); Lp = L - 12
    nb = int(Lp / 3.2)
    for k in range(nb + 1):
        c = add(p0, mul(d, k * Lp / nb))
        PR.box('ext', (c[0], TOP, c[1]), d, (0.45, 3.0, 2.9), 'concrete')
    for side in (-1, 1):
        c = add(add(p0, mul(d, Lp / 2)), mul(nin, side * 1.35))
        PR.box('ext', (c[0], TOP + 2.9, c[1]), d, (Lp + 0.5, 0.3, 0.7), 'concrete')
        for k in range(nb):
            cc = add(add(p0, mul(d, (k + 0.5) * Lp / nb)), mul(nin, side * 1.35))
            arch = [(-1.35, 0), (1.35, 0)] + [(1.35 * math.cos(math.pi * t / 8), 0.9 * math.sin(math.pi * t / 8)) for t in range(9)]
            arch = [(-1.35, 0.9), (1.35, 0.9)]
            PR.prism('ext', [(-1.35, 2.2), (1.35, 2.2), (1.35, 2.9), (-1.35, 2.9), (-1.0, 2.75), (0, 2.55), (1.0, 2.75)][:4], 0.25, 'concrete', (cc[0], TOP, cc[1]), d)
    c = add(p0, mul(d, Lp / 2))
    PR.box('ext', (c[0], TOP + 3.6, c[1]), d, (Lp + 1.0, 3.4, 0.25), 'concrete')


def build_bridge(ring, ymin, A, B):
    """a bridge over Dizengoff St: a beam with the clearance signs, two stacked window bands (photos: dark/blue
    glazing with a beige band between), a parapet; its walls only on its free (street) sides"""
    R = outward_ring(ring)
    n = len(R)
    def attached(a, b):
        m = lerp(a, b, 0.5)
        return ring_dist(m, A.raw) < 0.8 or ring_dist(m, B.raw) < 0.8
    att = [attached(R[i], R[(i + 1) % n]) for i in range(n)]
    # push the attached ends into the buildings (no seam at the rounded outlines)
    Rp = list(R)
    for i in range(n):
        if att[i]:
            nn = onorm(R[i], R[(i + 1) % n])
            Rp[i] = add(Rp[i], mul(nn, 0.9)); Rp[(i + 1) % n] = add(Rp[(i + 1) % n], mul(nn, 0.9))
    y = ymin
    bands = [(y, y + 1.0, 'fac', 'fascia', True), (y + 1.0, y + 2.8, 'fac', 'bridgewin', True),
             (y + 2.8, y + 4.0, 'fac', 'plain', False), (y + 4.0, y + 6.8, 'fac', 'bridgewin', True),
             (y + 6.8, y + 8.6, 'fac', 'plain', False), (y + 8.6, y + 9.2, 'fac', 'fascia', True)]
    s = 0.0; free = []
    for i in range(n):
        a, b = Rp[i], Rp[(i + 1) % n]; L = ln(sub(b, a))
        if not att[i]:
            for y0, y1, mat, strip, st in bands:
                wall(a, b, y0, y1, mat, strip, s, s + L, stretch=st)
            free.append((a, b))
        s += L
    # the soffit: brown slats; the top: the roof deck
    ax = max(((Rp[i], Rp[(i + 1) % n]) for i in range(n) if not att[i]), key=lambda e: ln(sub(e[1], e[0])))
    dd = nrm(sub(ax[1], ax[0]))
    v0, v1 = VR('fac', 'soffit')
    c0 = Rp[0]
    w = max(abs(dot(sub(p, c0), (-dd[1], dd[0]))) for p in Rp) + 0.1
    cap(Rp, [], y, 'fac', False, lambda p: (dot(sub(p, c0), dd) / 7, v0 + (v1 - v0) * min(1, abs(dot(sub(p, c0), (-dd[1], dd[0]))) / w)))
    cap(Rp, [], y + 9.2, 'roof', True, lambda p: (p[0] / 10, -p[1] / 10))
    # clearance signs, two a side; lamp posts on the top
    for a, b in free:
        L = ln(sub(a, b))
        if L < 8:
            continue
        d = nrm(sub(b, a)); nn = onorm(a, b)
        for f in (0.3, 0.7):
            p = lerp(a, b, f)
            decal((p[0], y + 0.5, p[1]), d, nn, 0.95, 0.45, 'clr%.1f' % ymin)
        for f in (0.25, 0.75):
            p = add(lerp(a, b, f), mul(nn, -0.6))
            PR.cyl('ext', (p[0], y + 9.2, p[1]), 0.07, 4.5, 'paint_grey', segs=8)
            PR.box('ext', (p[0], y + 13.6, p[1]), d, (0.9, 0.3, 0.18), 'paint_grey')
    return free


def lamp_arms(o, y, every):
    """lamp arms on short brackets along the top of the wall (photos: B's Dizengoff side)"""
    Cc = o.cout; S = cum(Cc); s = every / 2
    while s < S[-1]:
        p, i = at_len(Cc, S, s); d = nrm(sub(Cc[i], Cc[i - 1])); out = (-d[1], d[0])
        PR.box('ext', (p[0] + out[0] * 0.6, y, p[1] + out[1] * 0.6), out, (1.2, 0.12, 0.12), 'paint_grey')
        PR.box('ext', (p[0] + out[0] * 1.25, y - 0.12, p[1] + out[1] * 0.25 + out[1]), out, (0.5, 0.3, 0.14), 'paint_grey')
        s += every


# ---------------------------------------------------------------- the atrium (building A)
class Frame:
    """a curve with a normal: p(s, t) = C(s) + t N(s), sampled every metre"""
    def __init__(self, pts, away_from):
        self.P = resample(pts, 1.0); self.S = cum(self.P)
        T = []
        for i in range(len(self.P)):
            a = self.P[max(0, i - 2)]; b = self.P[min(len(self.P) - 1, i + 2)]; T.append(nrm(sub(b, a)))
        self.T = T
        Nn = [(t[1], -t[0]) for t in T]
        mid = len(self.P) // 2
        # (N points away from the street face)
        if ring_dist(add(self.P[mid], mul(Nn[mid], 10)), away_from, False) < ring_dist(add(self.P[mid], mul(Nn[mid], -10)), away_from, False):
            Nn = [(-v[0], -v[1]) for v in Nn]
        self.N = Nn

    def at(self, s):
        s = max(0.0, min(self.S[-1] - 1e-6, s)); i = int(s); f = s - i
        j = min(i + 1, len(self.P) - 1)
        C_ = lerp(self.P[i], self.P[j], f); N_ = nrm(lerp(self.N[i], self.N[j], f)); T_ = nrm(lerp(self.T[i], self.T[j], f))
        return C_, T_, N_

    def p(self, s, t):
        C_, T_, N_ = self.at(s); return add(C_, mul(N_, t))


def make_frame(A):
    chain_ids = list(range(13, 25))
    chain = [A_RAW[k] for k in chain_ids]                      # (NW to SE)
    off = []
    for sgn in (1, -1):
        Q = offset(chain, 24.0 * sgn, closed=False)
        if pip(Q[len(Q) // 2], A_RAW):
            off = Q
    cl = chaikin(off, 3)
    t0 = nrm(sub(cl[1], cl[0])); t1 = nrm(sub(cl[-1], cl[-2]))
    cl = [sub(cl[0], mul(t0, 150))] + cl + [add(cl[-1], mul(t1, 150))]
    return Frame(cl, chain)


FOOT_X = []           # (extra footprints in the atrium: the core, stairs, kiosks, columns: (poly, h))


def frect(F, s0, s1, t0, t1, h, y0=0.0):
    FOOT_X.append(([F.p(s0, t0), F.p(s1, t0), F.p(s1, t1), F.p(s0, t1)], h, y0))


LEVELS = []           # ((y, ring): the walkable slabs above the ground floor)
RAMPS = []            # (the stairs' and escalators' flights)


def obox(c, d, a, b):
    """the corners of a box footprint: centre c (x, z), its long axis along d, a along by b across"""
    n = (-d[1], d[0])
    return [add(add(c, mul(d, sa * a / 2)), mul(n, sb * b / 2)) for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


# ---------------------------------------------------------------- the shops inside (part B)
SHOPLIST = []           # (every enterable shop: its level, side, place, depth, type)
SPOTS = []              # ({x, y, z, yaw, kind}: where people stand, sit, serve)
SHOPIN_OBJS = []        # (the shops' fit-outs: SHOPIN_<n>)
SHOP_DEPTH = {}         # ((side, j) -> depth)
ENT = dict(sg=-1, slots=(6, 7), w=8.0, h=3.6)     # (the main entrance: on the street side (-), in place of two shops)
ENTRANCES = []
SLOT = [0]


def yaw_to(f):
    """the game's yaw for a person facing f (x, z): a model's front is +z, rotation.y = yaw"""
    return round(math.atan2(f[0], f[1]), 4)


def plan_shops(A, F):
    """the depth each shop can have (to the building's outside or the tower, 1.2 m short of it), up to 11 m; the
    types along each row a permutation of the 18 (never two alike side by side)"""
    tc = centroid(TW_RAW); tr = max(ln(sub(q, tc)) for q in TW_RAW)
    S0, S1 = F.S0, F.S1; n = int(round((S1 - S0) / 6))
    for sg in (-1, 1):
        for j in range(n):
            sm = S0 + 6 * j + 3; d = 0.0
            while d < 14 and all(pip(F.p(sm + ds, sg * (HW + d)), A.G) and ring_dist(F.p(sm + ds, sg * (HW + d)), A.G) > 1.2
                                 and ln(sub(F.p(sm + ds, sg * (HW + d)), tc)) > tr + 1.0 for ds in (-2.9, 0, 2.9)):
                d += 0.25
            SHOP_DEPTH[(sg, j)] = max(4.0, min(11.0, round(d - 0.6, 1)))
    log('shop depths', {k: v for k, v in SHOP_DEPTH.items()})
    for k, L_ in enumerate(LEV):
        for sg in (-1, 1):
            if k == 3 and sg > 0:
                continue
            order = list(np.random.default_rng(100 + k * 2 + (sg > 0)).permutation(18))
            for j in range(n):
                ti = int(order[j % 18])
                slot = SLOT[0]; SLOT[0] += 1          # (the numbers stay those of every slot: other files use them)
                if k == 0 and sg == ENT['sg'] and j in ENT['slots']:
                    continue                        # (the main entrance from Dizengoff St)
                SHOPLIST.append(dict(n=slot, k=k, L=L_, sg=sg, j=j, sa=S0 + 6 * j, sb=S0 + 6 * j + 6,
                                     D=SHOP_DEPTH[(sg, j)], ti=ti, type=SHOPS[ti][0]))


# --- the fit-outs' shared painted atlas: swatches (top, side with a height gradient, underside) and goods
SW = {}; GD = {}
SWATCH = [('white', '#eeebe5'), ('offwhite', '#e2dbcd'), ('oak', '#b98b5b'), ('darkwood', '#5b3f2b'), ('black', '#1d1d1f'),
          ('chrome', '#c4c8cb'), ('marble', '#e8e5df'), ('glasscase', '#b4ccd3'), ('red', '#b0302a'), ('yellow', '#e2b21e'),
          ('blue', '#2a5ca6'), ('green', '#3f7a4a'), ('pink', '#e7a9bc'), ('fabric', '#7a7470'), ('leather', '#6b4630'),
          ('mannequin', '#ece5d8'), ('screen', '#14181c'), ('lampshade', '#ffe2a8'), ('copper', '#b87333'), ('concrete', '#9a958c'),
          ('teal', '#1d8a93'), ('orange', '#e8631a'), ('beige', '#cdb79a'), ('purple', '#7a4a9a'), ('navy', '#24324a'),
          ('cream', '#f2e6cc'), ('steel', '#9ca2a8'), ('olive', '#6a7040')]
GOODS = ['books', 'shoes', 'boxes', 'cosmetics', 'jars', 'phones', 'hang', 'folded', 'glasses', 'watches', 'toys', 'menu',
         'jewel', 'tvs', 'bags', 'poster0', 'poster1', 'poster2', 'pastry', 'kitchen', 'homeware', 'gifts', 'sport', 'laptops',
         'mirror', 'bookstop', 'jewelwall', 'lamps']


def tex_shopin(N=2048):
    """the shops' fit-out atlas, lighting painted in (drawn unlit): 128 px swatches in the top quarter (a lighter top,
    a side darkening toward the floor, a dark underside); 256 x 384 px goods tiles (1.5 x 2.25 m) below"""
    img = np.zeros((N, N, 3), np.float32); r = np.random.default_rng(4321)
    def uvr(x0, y0, w, h):
        return ((x0 + 2) / N, 1 - (y0 + h - 2) / N, (x0 + w - 2) / N, 1 - (y0 + 2) / N)
    for i, (k, h) in enumerate(SWATCH):
        x0, y0 = (i % 16) * 128, (i // 16) * 128
        base = C(h); t = np.zeros((128, 128, 3), np.float32)
        yy = np.arange(128)[:, None] / 127.0
        t[:, :43] = base * 1.08
        t[:, 43:116] = base * (1.0 - 0.36 * yy)[..., None] * np.ones((1, 73, 1))
        t[:, 116:] = base * 0.5
        if k in ('oak', 'darkwood'):
            t *= (1 + 0.1 * (vnoise(128, 128, 4, 40, 3000 + i) - 0.5))[..., None]
        if k == 'marble':
            t *= (1 - 0.1 * (np.abs(vnoise(128, 128, 6, 6, 3100) - 0.5) < 0.03))[..., None]
        if k == 'screen':
            t[:, :43] = C('#4f86c6')[None, None] * (0.7 + 0.5 * yy)[..., None]
        if k == 'lampshade':
            t = np.ones_like(t) * C('#ffe9bf')
        img[y0:y0 + 128, x0:x0 + 128] = np.clip(t, 0, 1)
        SW[k] = dict(top=uvr(x0 + 4, y0, 34, 128), side=uvr(x0 + 47, y0, 66, 128), bot=uvr(x0 + 117, y0, 10, 128))
    pal = [C(h) for h in ('#d94f3d', '#e8b83a', '#3a7dc4', '#47a06a', '#f2f2f2', '#8a5ab0', '#e07f2f', '#2b2b2b', '#c97b9a', '#6d6d72')]
    for gi, g in enumerate(GOODS):
        x0, y0 = (gi % 8) * 256, 512 + (gi // 8) * 384
        H, Wd = 384, 256; pxm = Wd / 1.5
        Yp, Xp = np.mgrid[0:H, 0:Wd]; Ym = (H - Yp) / pxm; Xm = Xp / pxm         # (metres: y up from the bottom)
        t = np.ones((H, Wd, 3), np.float32) * C('#e9e3d8')
        def R_(x0_, x1_, y0_, y1_, col):
            nonlocal t
            t = np.where(((Xm >= x0_) & (Xm < x1_) & (Ym >= y0_) & (Ym < y1_))[..., None], col, t)
        def E_(cx, cy, rx, ry, col):
            nonlocal t
            t = np.where((((Xm - cx) / rx) ** 2 + ((Ym - cy) / ry) ** 2 < 1)[..., None], col, t)
        def shelves(ys, board='#cdb894', back='#e8e2d6'):
            nonlocal t
            t = np.ones_like(t) * C(back)
            t *= (0.78 + 0.22 * np.clip((Ym % 0.45) / 0.45, 0, 1))[..., None]          # (shadow under each shelf)
            for y in ys:
                R_(0, 1.5, y - 0.03, y, C(board))
        if g in ('books', 'bookstop'):
            shelves([0.1 + 0.42 * q for q in range(6)], '#9a6b42', '#5a4230')
            for q in range(5):
                xb = 0.02
                while xb < 1.48:
                    w = r.uniform(0.025, 0.05); hb = r.uniform(0.22, 0.34); col = pal[r.integers(0, 10)] * r.uniform(0.6, 0.95)
                    R_(xb, xb + w, 0.1 + 0.42 * q, 0.1 + 0.42 * q + hb, col); xb += w + 0.004
            if g == 'bookstop':
                t = np.ones_like(t) * C('#7a5236')
                for q in range(12):
                    cx, cy = r.uniform(0.15, 1.35), r.uniform(0.2, 2.05)
                    R_(cx - 0.12, cx + 0.12, cy - 0.16, cy + 0.16, pal[r.integers(0, 10)] * 0.85)
        elif g in ('shoes', 'sport'):
            shelves([0.15 + 0.36 * q for q in range(6)], '#e8e4dc', '#f2efe9' if g == 'shoes' else '#2c2e33')
            for q in range(6):
                for c_ in range(4):
                    cx = 0.2 + 0.37 * c_; cy = 0.15 + 0.36 * q + 0.06
                    col = [C('#2a2a2a'), C('#e8e4dc'), C('#7a5236'), C('#c23b3b'), C('#3a6ea5')][r.integers(0, 5)]
                    if g == 'sport' and q < 2:
                        E_(cx, cy + 0.06, 0.1, 0.1, pal[r.integers(0, 10)])
                    else:
                        E_(cx - 0.05, cy, 0.09, 0.045, col); E_(cx + 0.06, cy, 0.09, 0.045, col * 0.9)
        elif g in ('boxes', 'gifts', 'toys'):
            shelves([0.1 + 0.5 * q for q in range(5)], '#e8e4dc', '#f4f1ea' if g != 'toys' else '#f3d36a')
            for q in range(4):
                xb = 0.03
                while xb < 1.45:
                    w = r.uniform(0.15, 0.3); hb = r.uniform(0.2, 0.42); col = pal[r.integers(0, 10)]
                    R_(xb, xb + w, 0.1 + 0.5 * q, 0.1 + 0.5 * q + hb, col)
                    if g == 'gifts':
                        R_(xb + w / 2 - 0.015, xb + w / 2 + 0.015, 0.1 + 0.5 * q, 0.1 + 0.5 * q + hb, C('#f4e2a0'))
                    if g == 'toys' and r.random() < 0.3:
                        E_(xb + w / 2, 0.1 + 0.5 * q + hb + 0.06, 0.07, 0.07, C('#c98a5a'))
                    xb += w + 0.03
        elif g in ('cosmetics', 'jars', 'homeware'):
            shelves([0.15 + 0.4 * q for q in range(6)], '#f2f2f0', '#faf7f2' if g != 'homeware' else '#e9dfd0')
            for q in range(5):
                for c_ in range(9 if g == 'cosmetics' else 6):
                    cx = 0.1 + c_ * (1.3 / (8 if g == 'cosmetics' else 5)); cy = 0.15 + 0.4 * q
                    col = [C('#f3d9e0'), C('#e9e1c8'), C('#d4e6ea'), C('#e8c9a8'), C('#c9b3d9'), C('#e2b55a')][r.integers(0, 6)]
                    if g == 'cosmetics':
                        R_(cx - 0.04, cx + 0.04, cy, cy + r.uniform(0.12, 0.22), col); R_(cx - 0.015, cx + 0.015, cy, cy + 0.27, C('#d0b070'))
                    elif g == 'jars':
                        E_(cx, cy + 0.14, 0.1, 0.13, pal[r.integers(0, 10)] * 0.8 + 0.18); R_(cx - 0.07, cx + 0.07, cy + 0.26, cy + 0.3, C('#e8e8e8'))
                    else:
                        E_(cx, cy + 0.12, 0.08, 0.12, [C('#e8e4dc'), C('#7a9a8a'), C('#c8a070'), C('#2b2b2b')][r.integers(0, 4)])
        elif g == 'phones':
            t = np.ones_like(t) * C('#f4f4f2')
            for q in range(6):
                for c_ in range(5):
                    cx = 0.15 + 0.3 * c_; cy = 0.3 + 0.32 * q
                    R_(cx - 0.06, cx + 0.06, cy, cy + 0.2, C('#141414')); R_(cx - 0.05, cx + 0.05, cy + 0.01, cy + 0.19, pal[r.integers(0, 10)] * 0.6 + 0.2)
        elif g == 'hang':
            t = np.ones_like(t) * C('#e8e2d6')
            R_(0, 1.5, 2.12, 2.16, C('#9b9b9b'))
            xb = 0.02
            while xb < 1.4:                  # (garments face out: shoulders, a body, a hanger's hook)
                w = r.uniform(0.17, 0.26); hb = r.uniform(0.7, 1.1); col = pal[r.integers(0, 10)] * r.uniform(0.55, 0.9)
                R_(xb + w * 0.5 - 0.004, xb + w * 0.5 + 0.004, 2.0, 2.12, C('#777777'))
                sh_ = np.clip((2.0 - Ym) / 0.08, 0, 1) * 0.5 + 0.5           # (the shoulders slope in)
                t = np.where(((np.abs(Xm - (xb + w / 2)) < w / 2 * sh_) & (Ym < 2.0) & (Ym > 2.0 - hb))[..., None], col, t)
                R_(xb + w * 0.5 - 0.002, xb + w * 0.5 + 0.002, 2.0 - hb, 1.95, col * 0.8)
                xb += w + 0.03
        elif g == 'folded':
            t = np.ones_like(t) * C('#d9cfc0')
            for q in range(4):
                for c_ in range(3):
                    col = pal[r.integers(0, 10)] * 0.85
                    R_(0.08 + 0.48 * c_, 0.44 + 0.48 * c_, 0.1 + 0.55 * q, 0.55 + 0.55 * q, col)
                    for z in range(5):
                        R_(0.08 + 0.48 * c_, 0.44 + 0.48 * c_, 0.1 + 0.55 * q + 0.09 * z, 0.11 + 0.55 * q + 0.09 * z, col * 0.75)
        elif g == 'glasses':
            t = np.ones_like(t) * C('#f4f2ee')
            for q in range(8):
                R_(0, 1.5, 0.2 + 0.26 * q - 0.01, 0.2 + 0.26 * q, C('#cfcfcf'))
                for c_ in range(5):
                    cx = 0.15 + 0.3 * c_; cy = 0.2 + 0.26 * q + 0.07
                    for dx in (-0.05, 0.05):
                        E_(cx + dx, cy, 0.04, 0.03, C('#222222')); E_(cx + dx, cy, 0.028, 0.019, C('#e9eef0'))
        elif g in ('watches', 'jewelwall'):
            t = np.ones_like(t) * C('#2a2522')
            for q in range(5):
                R_(0.05, 1.45, 0.25 + 0.4 * q, 0.55 + 0.4 * q, C('#1a1715'))
                for c_ in range(6):
                    cx = 0.15 + 0.24 * c_; cy = 0.4 + 0.4 * q
                    if g == 'watches':
                        E_(cx, cy, 0.05, 0.05, C('#e6dfcc')); E_(cx, cy, 0.04, 0.04, C('#f4f0e6'))
                    else:
                        E_(cx, cy, 0.03, 0.03, C('#f4e2a0')); E_(cx + 0.06, cy - 0.05, 0.015, 0.015, C('#ffffff'))
        elif g == 'jewel':
            t = np.ones_like(t) * C('#2b2b33')
            for q in range(70):
                E_(r.uniform(0.05, 1.45), r.uniform(0.05, 2.2), 0.025, 0.025, [C('#f4e2a0'), C('#ffffff'), C('#e0e0e8')][r.integers(0, 3)])
        elif g == 'menu':
            t = np.ones_like(t) * C('#1d1b19')
            for q in range(3):
                R_(0.1, 1.4, 0.3 + 0.65 * q, 0.75 + 0.65 * q, [C('#d98b4a'), C('#c84a2a'), C('#e8c46a')][q])
                for z in range(3):
                    R_(0.15, 1.35, 0.33 + 0.65 * q + 0.12 * z, 0.35 + 0.65 * q + 0.12 * z, C('#f4efe6'))
        elif g == 'tvs':
            t = np.ones_like(t) * C('#24272b')
            for q in range(3):
                for c_ in range(2):
                    x_ = 0.08 + 0.72 * c_; y_ = 0.4 + 0.6 * q
                    R_(x_, x_ + 0.66, y_, y_ + 0.42, C('#0c0d0e'))
                    R_(x_ + 0.03, x_ + 0.63, y_ + 0.03, y_ + 0.39, pal[r.integers(0, 10)] * 0.7 + 0.15)
                    E_(x_ + 0.33, y_ + 0.21, 0.1, 0.1, C('#f2f2f2') * 0.9)
        elif g == 'bags':
            shelves([0.15 + 0.55 * q for q in range(4)], '#d8cfc2', '#efe9df')
            for q in range(3):
                for c_ in range(3):
                    cx = 0.25 + 0.5 * c_; cy = 0.15 + 0.55 * q
                    col = [C('#6b4630'), C('#1d1d1f'), C('#b0302a'), C('#cdb79a'), C('#24324a')][r.integers(0, 5)]
                    R_(cx - 0.16, cx + 0.16, cy, cy + 0.26, col); E_(cx, cy + 0.3, 0.09, 0.07, col * 0.8); E_(cx, cy + 0.3, 0.06, 0.045, C('#efe9df'))
        elif g.startswith('poster'):
            q = int(g[-1])
            bg = [C('#c9a27a'), C('#2a5ca6'), C('#c4231e')][q]
            t = np.ones_like(t) * bg * (0.8 + 0.3 * (Ym / 2.25))[..., None]
            if q == 0:                       # (a landscape: a sun over hills)
                E_(0.95, 1.55, 0.22, 0.22, C('#f6e7c4'))
                t = np.where((Ym < 0.75 + 0.25 * np.sin(Xm * 3.1 + 0.4))[..., None], C('#7d8f5a'), t)
                t = np.where((Ym < 0.45 + 0.15 * np.sin(Xm * 5.0 + 2.0))[..., None], C('#55693f'), t)
            elif q == 1:                     # (shapes: a ring and bands)
                E_(0.75, 1.4, 0.45, 0.45, C('#f2f2f2')); E_(0.75, 1.4, 0.3, 0.3, bg)
                for z in range(3):
                    R_(0.2, 1.3, 0.3 + 0.18 * z, 0.38 + 0.18 * z, [C('#e8b83a'), C('#f2f2f2'), C('#d94f3d')][z])
            else:
                t2 = text_mask('מבצע', 200, 80); t[150:230, 28:228] = t[150:230, 28:228] * (1 - t2[..., None]) + t2[..., None]
        elif g == 'pastry':
            t = np.ones_like(t) * C('#d6e2e6')
            for q in range(3):
                R_(0.05, 1.45, 0.3 + 0.5 * q, 0.32 + 0.5 * q, C('#f2f2f2'))
                for c_ in range(5):
                    E_(0.18 + 0.28 * c_, 0.42 + 0.5 * q, 0.1, 0.08, [C('#c98a5a'), C('#f2e6cc'), C('#7a3e2a'), C('#e7a9bc')][r.integers(0, 4)])
            R_(0, 1.5, 0, 0.25, C('#5b3f2b'))
        elif g == 'kitchen':
            t = np.ones_like(t) * C('#e9e5de')
            t = np.where((((Xm % 0.15) < 0.006) | ((Ym % 0.15) < 0.006))[..., None], C('#c9c3b8'), t)
            R_(0.1, 0.7, 1.0, 1.5, C('#b8bcc0')); R_(0.8, 1.4, 1.0, 1.7, C('#2b2b2b')); R_(0, 1.5, 0, 0.95, C('#9ca2a8'))
        elif g == 'laptops':
            t = np.ones_like(t) * C('#efece6')
            for q in range(4):
                for c_ in range(2):
                    cx = 0.38 + 0.74 * c_; cy = 0.3 + 0.55 * q
                    R_(cx - 0.18, cx + 0.18, cy - 0.12, cy + 0.12, C('#a9adb1')); R_(cx - 0.15, cx + 0.15, cy, cy + 0.1, C('#3a6ea5'))
        elif g == 'mirror':
            t = np.ones_like(t) * C('#cfd8dc') * (0.8 + 0.3 * (Ym / 2.25))[..., None]
            R_(0, 1.5, 0, 0.04, C('#2b2b2b'))
        elif g == 'lamps':
            t = np.ones_like(t) * C('#2a2a2c')
            for q in range(12):
                cx, cy = r.uniform(0.15, 1.35), r.uniform(0.6, 2.0)
                R_(cx - 0.004, cx + 0.004, cy, 2.25, C('#111111')); E_(cx, cy, 0.1, 0.08, C('#ffd58a'))
        t *= (1 + 0.04 * (vnoise(H, Wd, 8, 6, 3200 + gi) - 0.5))[..., None]
        img[y0:y0 + H, x0:x0 + Wd] = np.clip(t, 0, 1)
        GD[g] = uvr(x0, y0, Wd, H)
    return img


class SB:
    """a shop's fit-out, in the shop's frame: u across (the viewer's right looking in), v in from the glass, y up from
    its floor; boxes with the atlas's swatches or goods; collision footprints for what stands on the floor"""
    def __init__(self, shop, F):
        self.s = shop; self.M = MB(); sg = shop['sg']
        sm = (shop['sa'] + shop['sb']) / 2
        C_, T_, N_ = F.at(sm)
        self.f = (N_[0] * sg, N_[1] * sg)                       # (into the shop)
        self.r = (-self.f[1], self.f[0])                        # (the viewer's right, looking in)
        self.o = F.p(sm, sg * (HW + 0.3)); self.L = shop['L']

    def W(self, u, y, v):
        return (self.o[0] + self.r[0] * u + self.f[0] * v, self.L + y, self.o[1] + self.r[1] * u + self.f[1] * v)

    def box(self, u0, u1, v0, v1, y0, y1, key, goods=None, gface=(), foot=True, topgoods=None):
        P = lambda u, y, v: self.W(u, y, v)
        faces = {'+u': ((u1, v0), (u1, v1), self.r), '-u': ((u0, v1), (u0, v0), (-self.r[0], -self.r[1])),
                 '+v': ((u1, v1), (u0, v1), self.f), '-v': ((u0, v0), (u1, v0), (-self.f[0], -self.f[1]))}
        sw = SW[key]
        for nm, ((ua, va), (ub, vb), nw) in faces.items():
            A_ = P(ua, 0, va); B_ = P(ub, 0, vb)
            right = (nw[1], -nw[0])
            if (B_[0] - A_[0]) * right[0] + (B_[2] - A_[2]) * right[1] < 0:
                (ua, va), (ub, vb) = (ub, vb), (ua, va)
            Lh = math.hypot(ub - ua, vb - va)
            if Lh < 1e-4:
                continue
            want = (nw[0], 0, nw[1])
            if nm in gface and goods:
                g0, g1, g2, g3 = GD[goods]
                nseg = max(1, int(math.ceil(Lh / 1.5 - 0.15)))
                for q in range(nseg):
                    fa, fb = q / nseg, (q + 1) / nseg
                    pa = (ua + (ub - ua) * fa, va + (vb - va) * fa); pb = (ua + (ub - ua) * fb, va + (vb - va) * fb)
                    du = (g2 - g0) * min(1.0, Lh / nseg / 1.5)
                    self.M.add('shopin', [P(pa[0], y0, pa[1]), P(pb[0], y0, pb[1]), P(pb[0], y1, pb[1]), P(pa[0], y1, pa[1])],
                               [(g0, g1), (g0 + du, g1), (g0 + du, g3), (g0, g3)], want)
            else:
                s0, s1_, s2, s3 = sw['side']
                vy = lambda y: s1_ + (s3 - s1_) * min(1.0, max(0.0, y / 3.3))
                self.M.add('shopin', [P(ua, y0, va), P(ub, y0, vb), P(ub, y1, vb), P(ua, y1, va)],
                           [(s0, vy(y0)), (s2, vy(y0)), (s2, vy(y1)), (s0, vy(y1))], want)
        t0, t1, t2, t3 = GD[topgoods] if topgoods else sw['top']
        self.M.add('shopin', [P(u0, y1, v0), P(u1, y1, v0), P(u1, y1, v1), P(u0, y1, v1)], [(t0, t1), (t2, t1), (t2, t3), (t0, t3)], (0, 1, 0))
        if y0 > 0.05:
            b0, b1, b2, b3 = sw['bot']
            self.M.add('shopin', [P(u0, y0, v0), P(u1, y0, v0), P(u1, y0, v1), P(u0, y0, v1)], [(b0, b1), (b2, b1), (b2, b3), (b0, b3)], (0, -1, 0))
        if foot and y0 < 0.3 and (y1 - y0) > 0.3:
            FOOT_X.append(([(q[0], q[2]) for q in (P(u0, 0, v0), P(u1, 0, v0), P(u1, 0, v1), P(u0, 0, v1))], self.L + y1, self.L))

    def spot(self, u, y, v, face_u, face_v, kind):
        x, yy, z = self.W(u, y, v)
        f = (self.r[0] * face_u + self.f[0] * face_v, self.r[1] * face_u + self.f[1] * face_v)
        SPOTS.append(dict(x=round(x, 2), y=round(yy, 2), z=round(z, 2), yaw=yaw_to(f), kind=kind))


def fitout(sb, typ, D):
    """the furniture and goods of a shop of this type, laid out for its depth (5.5 m wide inside; the first metre
    by the glass and the door (u -1..1) kept clear)"""
    Wh = 2.7; dp = 0.45
    def wallL(v0, v1, goods, h=2.25, key='white'):
        sb.box(-Wh, -Wh + dp, v0, v1, 0, h, key, goods, ('+u',))
    def wallR(v0, v1, goods, h=2.25, key='white'):
        sb.box(Wh - dp, Wh, v0, v1, 0, h, key, goods, ('-u',))
    def wallB(u0, u1, goods, h=2.25, key='white'):
        sb.box(u0, u1, D - dp, D, 0, h, key, goods, ('-v',))
    def counter(u, v, w=1.8, key='white', top='marble'):
        sb.box(u - w / 2, u + w / 2, v, v + 0.6, 0, 0.95, key)
        sb.box(u - w / 2 - 0.03, u + w / 2 + 0.03, v - 0.03, v + 0.63, 0.95, 1.0, top, foot=False)
        sb.box(u - 0.2, u + 0.1, v + 0.15, v + 0.35, 1.0, 1.32, 'screen', foot=False)
        sb.spot(u, 0, v + 1.0, 0, -1, 'counter')
    def table(u, v, w, d, h, key, top=None):
        sb.box(u - w / 2, u + w / 2, v - d / 2, v + d / 2, 0, h, key, topgoods=top)
    def rail(u, v0, v1):
        sb.box(u - 0.03, u + 0.03, v0, v0 + 0.06, 0, 1.6, 'chrome', foot=False); sb.box(u - 0.03, u + 0.03, v1 - 0.06, v1, 0, 1.6, 'chrome', foot=False)
        sb.box(u - 0.02, u + 0.02, v0, v1, 1.56, 1.6, 'chrome', foot=False)
        sb.box(u - 0.25, u + 0.25, v0 + 0.08, v1 - 0.08, 0.45, 1.55, 'fabric', 'hang', ('+u', '-u'))
    def mannequin(u, v, top='red', bot='navy'):
        sb.box(u - 0.2, u + 0.2, v - 0.2, v + 0.2, 0, 0.03, 'chrome', foot=False)
        sb.box(u - 0.14, u + 0.14, v - 0.09, v + 0.09, 0.03, 0.9, bot)
        sb.box(u - 0.2, u + 0.2, v - 0.11, v + 0.11, 0.9, 1.5, top, foot=False)
        sb.box(u - 0.09, u + 0.09, v - 0.09, v + 0.09, 1.52, 1.76, 'mannequin', foot=False)
    def cafe_set(u, v, key='darkwood'):
        sb.box(u - 0.35, u + 0.35, v - 0.35, v + 0.35, 0.72, 0.76, 'marble' if key == 'darkwood' else 'white', foot=False)
        sb.box(u - 0.06, u + 0.06, v - 0.06, v + 0.06, 0, 0.72, 'black')
        for du in (-0.65, 0.65):
            sb.box(u + du - 0.21, u + du + 0.21, v - 0.21, v + 0.21, 0, 0.46, key)
            bu = u + du + (0.19 if du > 0 else -0.21)
            sb.box(bu, bu + 0.02 + 0.0, v - 0.21, v + 0.21, 0.46, 0.9, key, foot=False)
            sb.spot(u + du, 0.46, v, -du, 0, 'seat')
        FOOT_X.append(([(q[0], q[2]) for q in (sb.W(u - 0.9, 0, v - 0.4), sb.W(u + 0.9, 0, v - 0.4), sb.W(u + 0.9, 0, v + 0.4), sb.W(u - 0.9, 0, v + 0.4))], sb.L + 0.9, sb.L))
    v1 = D - 0.1
    if typ in ('clothes', 'sport'):
        wallL(1.0, v1 - dp, 'hang' if typ == 'clothes' else 'sport', key='oak' if typ == 'clothes' else 'black')
        wallR(1.0, v1 - 2.6, 'hang' if typ == 'clothes' else 'shoes', key='oak' if typ == 'clothes' else 'black')
        wallB(-Wh + dp, Wh - dp, 'poster0' if typ == 'clothes' else 'poster1', h=2.6)
        table(0, D * 0.45, 1.4, 0.9, 0.8, 'oak', 'folded')
        if D > 6:
            rail(-1.1, 2.0, min(D - 2.5, 4.5)); rail(1.3, 2.0, min(D - 2.8, 4.0))
        mannequin(-1.6, 0.7, 'red' if typ == 'clothes' else 'black', 'navy'); mannequin(1.6, 0.7, 'cream', 'leather')
        counter(1.6, D - 2.0)
    elif typ in ('shoes',):
        wallL(1.0, v1 - dp, 'shoes'); wallR(1.0, v1 - 2.6, 'shoes'); wallB(-Wh + dp, Wh - dp, 'shoes')
        table(0, D * 0.4, 1.6, 0.5, 0.42, 'fabric'); table(0, D * 0.4 + 1.6, 1.6, 0.5, 0.42, 'fabric') if D > 6 else None
        sb.box(-0.4, 0.4, D - dp - 0.05, D - dp, 0.2, 2.0, 'chrome', 'mirror', ('-v',), foot=False)
        counter(1.6, D - 2.0, key='black')
    elif typ in ('electronics', 'phones'):
        wallL(1.0, v1 - dp, 'tvs' if typ == 'electronics' else 'phones', key='black' if typ == 'electronics' else 'white')
        wallR(1.0, v1 - 2.6, 'boxes' if typ == 'electronics' else 'phones', key='black' if typ == 'electronics' else 'white')
        wallB(-Wh + dp, Wh - dp, 'tvs' if typ == 'electronics' else 'poster1', h=2.4)
        table(0, 2.2, 1.8, 0.9, 0.9, 'white', 'laptops')
        if D > 6.5:
            table(0, 4.2, 1.8, 0.9, 0.9, 'white', 'laptops')
        counter(1.6, D - 2.0)
    elif typ in ('cafe', 'food'):
        sb.box(-Wh + 0.3, Wh - 0.3, D - 1.6, D - 1.0, 0, 1.05, 'darkwood' if typ == 'cafe' else 'steel', 'pastry' if typ == 'cafe' else 'kitchen', ('-v',))
        sb.box(-Wh + 0.27, Wh - 0.27, D - 1.63, D - 0.97, 1.05, 1.1, 'marble', foot=False)
        wallB(-Wh + 0.3, Wh - 0.3, 'kitchen', h=1.4, key='steel')
        sb.box(-Wh + 0.4, Wh - 0.4, D - 0.08, D - 0.02, 1.7, 2.7, 'black', 'menu', ('-v',), foot=False)
        sb.box(-1.0, -0.4, D - 0.5, D - 0.1, 1.4, 1.9, 'steel', foot=False)
        sb.spot(0.8, 0, D - 0.6, 0, -1, 'counter')
        rows = max(1, int((D - 2.8) / 1.7))
        for q in range(rows):
            cafe_set(-0.9, 1.4 + 1.7 * q); cafe_set(1.6, 1.4 + 1.7 * q)
            sb.spot(-Wh + 0.35, 0.45, 1.4 + 1.7 * q, 1, 0, 'seat')
        v_end = max(1.5, D - 2.0)
        sb.box(-Wh, -Wh + 0.55, 0.6, v_end, 0, 0.45, 'fabric' if typ == 'cafe' else 'red')
        sb.box(-Wh, -Wh + 0.15, 0.6, v_end, 0.45, 1.05, 'fabric' if typ == 'cafe' else 'red', foot=False)
        for q in range(int((v_end - 0.6) / 1.6)):
            v = 0.9 + 1.6 * q
            sb.box(-Wh, -Wh + 0.04, v, v + 1.0, 1.45, 2.35, 'black', ['poster0', 'poster1', 'poster2'][q % 3], ('+u',), foot=False)
    elif typ == 'jewel' or typ == 'watches':
        wallL(1.0, v1 - dp, 'jewelwall' if typ == 'jewel' else 'watches', key='darkwood')
        wallR(1.0, v1 - 2.6, 'jewelwall' if typ == 'jewel' else 'watches', key='darkwood')
        for q, v in enumerate((2.0, 3.8)):
            if v + 0.5 < D - 1.5:
                table(0, v, 2.0, 0.7, 1.0, 'white', 'jewel')
        wallB(-Wh + dp, Wh - dp, 'poster0', h=2.4, key='darkwood')
        counter(1.6, D - 2.0, key='darkwood')
    elif typ == 'books':
        wallL(1.0, v1 - dp, 'books', h=2.4, key='oak'); wallR(1.0, v1 - 2.6, 'books', h=2.4, key='oak'); wallB(-Wh + dp, Wh - dp, 'books', h=2.4, key='oak')
        table(0, 2.2, 1.6, 1.0, 0.8, 'oak', 'bookstop')
        if D > 6.5:
            table(0, 4.2, 1.6, 1.0, 0.8, 'oak', 'bookstop')
        counter(1.6, D - 2.0, key='oak')
    elif typ in ('cosmetics', 'optics'):
        g = 'cosmetics' if typ == 'cosmetics' else 'glasses'
        wallL(1.0, v1 - dp, g); wallR(1.0, v1 - 2.6, g); wallB(-Wh + dp, Wh - dp, 'poster0' if typ == 'cosmetics' else 'mirror', h=2.4)
        sb.box(-0.9, 0.9, 2.0, 2.8, 0, 1.3, 'white', g, ('+u', '-u'))
        if D > 6.5:
            table(0, 4.4, 1.6, 0.8, 0.9, 'white', 'laptops' if typ == 'optics' else None)
        counter(1.6, D - 2.0)
    elif typ in ('toys', 'gifts', 'home', 'sweets', 'bags', 'lamps'):
        g = {'toys': 'toys', 'gifts': 'gifts', 'home': 'homeware', 'sweets': 'jars', 'bags': 'bags', 'lamps': 'homeware'}[typ]
        wallL(1.0, v1 - dp, g, key='oak' if typ in ('home', 'gifts') else 'white')
        wallR(1.0, v1 - 2.6, g, key='oak' if typ in ('home', 'gifts') else 'white')
        wallB(-Wh + dp, Wh - dp, g if typ != 'lamps' else 'lamps', h=2.4)
        if typ == 'bags':
            for q, (u, col) in enumerate(((-1.0, 'teal'), (-0.4, 'yellow'), (0.2, 'steel'), (0.8, 'pink'))):
                sb.box(u - 0.22, u + 0.22, 2.4, 2.65, 0, 0.62 + 0.1 * (q % 2), col)
        elif typ == 'sweets':
            for q in range(3):
                sb.box(-1.2 + 0.85 * q, -0.5 + 0.85 * q, 2.2, 2.9, 0, 0.8, 'white', topgoods='jewel' if False else None)
                sb.box(-1.15 + 0.85 * q, -0.55 + 0.85 * q, 2.25, 2.85, 0.8, 0.86, ['pink', 'yellow', 'red'][q], foot=False)
        else:
            table(0, 2.4, 1.6, 0.9, 0.8, 'oak' if typ != 'toys' else 'white', 'folded' if typ == 'gifts' else None)
        if typ == 'lamps':
            for q in range(6):
                u = -1.5 + 0.6 * q; v = 2.0 + (q % 3) * 1.2; yb = 2.1 + 0.3 * (q % 2)
                sb.box(u - 0.005, u + 0.005, v - 0.005, v + 0.005, yb + 0.25, 3.3, 'black', foot=False)
                sb.box(u - 0.18, u + 0.18, v - 0.18, v + 0.18, yb, yb + 0.25, 'lampshade', foot=False)
        counter(1.6, D - 2.0, key='oak' if typ in ('home', 'gifts') else 'white')


def shopfronts(F, t, L_, k, S0, S1):
    """a row of enterable shops on one side of one level (photos): the sign band (Hebrew and English) and the
    shutter box on the face; a glass vitrine 0.3 m in with a 2 m open door; the shop's own floor, walls and ceiling
    by its type (baked with the rest); its fit-out (SHOPIN_n, the shared atlas); pilasters between the shops, the
    ground floor's chamfered openings; collision for the walls and the furniture"""
    p = F.p; sg = 1 if t > 0 else -1
    tg = t + sg * 0.3
    for sh in [q for q in SHOPLIST if q['k'] == k and q['sg'] == sg]:
        j, ti, D = sh['j'], sh['ti'], sh['D']; row, m = ti // 3, ti % 3
        sa, sb_ = sh['sa'], sh['sb']; tb = sg * (HW + 0.3 + D)
        fl, wl, ce = SHELL[sh['type']]
        v0, v1 = VR('shop', 'row%d' % row)
        V = lambda Y: v0 + (v1 - v0) * Y / SHOP_H
        for q in range(4):
            a, b = sa + 1.5 * q, sa + 1.5 * (q + 1)
            C_, T_, N_ = F.at((a + b) / 2); want = (-N_[0] * sg, 0, -N_[1] * sg)
            ua, ub = (6 * m + 1.5 * q) / 18, (6 * m + 1.5 * (q + 1)) / 18
            if dot(onorm(p(a, t), p(b, t)), (want[0], want[2])) < 0:
                ua, ub = (6 * m + 6 - 1.5 * q) / 18, (6 * m + 6 - 1.5 * (q + 1)) / 18
            pa, pb = p(a, t), p(b, t)
            M.add('shop', [(pa[0], L_ + DISP_H, pa[1]), (pb[0], L_ + DISP_H, pb[1]), (pb[0], L_ + SHOP_H, pb[1]), (pa[0], L_ + SHOP_H, pa[1])],
                  [(ua, V(DISP_H)), (ub, V(DISP_H)), (ub, V(SHOP_H)), (ua, V(SHOP_H))], want)
        # the shell: the floor (2 m strips), the ceiling (in its strip's depth), the side and back walls
        a0, a1 = sa + 0.25, sb_ - 0.25
        vf0, vf1 = VR('int', fl)
        dd = abs(tb - t); nf = max(1, int(math.ceil(dd / 2.0)))
        for q in range(nf):
            ta, tb_ = t + (tb - t) * q / nf, t + (tb - t) * (q + 1) / nf
            for qa in range(4):
                sa_, sb2 = a0 + (a1 - a0) * qa / 4, a0 + (a1 - a0) * (qa + 1) / 4
                pts = [p(sa_, ta), p(sb2, ta), p(sb2, tb_), p(sa_, tb_)]
                vv = (vf0, vf0 + (vf1 - vf0) * min(1.0, abs(tb_ - ta) / 2.0))
                M.add('int', [(q_[0], L_ + 0.004, q_[1]) for q_ in pts], [(sa_ / 6, vv[0]), (sb2 / 6, vv[0]), (sb2 / 6, vv[1]), (sa_ / 6, vv[1])], (0, 1, 0))
        hc = 4.5 if ce == 'ceiling' else 4.0
        vc0, vc1 = VR('int', ce)
        nc = max(1, int(math.ceil(dd / hc)))
        for q in range(nc):
            ta, tb_ = t + (tb - t) * q / nc, t + (tb - t) * (q + 1) / nc
            pts = [p(a0, ta), p(a1, ta), p(a1, tb_), p(a0, tb_)]
            vv = (vc0, vc0 + (vc1 - vc0) * min(1.0, abs(tb_ - ta) / hc))
            M.add('int', [(q_[0], L_ + DISP_H, q_[1]) for q_ in pts], [(a0 / 6, vv[0]), (a1 / 6, vv[0]), (a1 / 6, vv[1]), (a0 / 6, vv[1])], (0, -1, 0))
        C_, T_, N_ = F.at((sa + sb_) / 2)
        for a_, dd_ in ((a0, 1), (a1, -1)):
            wall(p(a_, tg), p(a_, tb), L_, L_ + DISP_H, 'int', wl, 0, dd, want=(T_[0] * dd_, 0, T_[1] * dd_))
        wall(p(a0, tb), p(a1, tb), L_, L_ + DISP_H, 'int', wl, 0, a1 - a0, want=(-N_[0] * sg, 0, -N_[1] * sg))
        # the vitrine: glass either side of the door, a frame; the door's threshold
        fk = 'paint_black' if ti % 2 else 'alu'
        d_ = (T_[0], T_[1])
        for g0, g1 in ((0.25, 2.0), (4.0, 5.75)):
            pa, pb = p(sa + g0, tg), p(sa + g1, tg)
            M.add('glass', [(pa[0], L_ + 0.02, pa[1]), (pb[0], L_ + 0.02, pb[1]), (pb[0], L_ + DISP_H - 0.02, pb[1]), (pa[0], L_ + DISP_H - 0.02, pa[1])], [(0, 0), (1, 0), (1, 1), (0, 1)])
            c = p(sa + (g0 + g1) / 2, tg)
            PR.box('shopfr', (c[0], L_, c[1]), d_, (g1 - g0, 0.08, 0.1), fk)
            FOOT_X.append(([pa, pb, p(sa + g1, tg + sg * 0.1), p(sa + g0, tg + sg * 0.1)], L_ + DISP_H, L_))
        c = p(sa + 3, tg); PR.box('shopfr', (c[0], L_ + DISP_H - 0.12, c[1]), d_, (5.5, 0.08, 0.12), fk)
        for g in (2.0, 4.0):
            c = p(sa + g, tg); PR.box('shopfr', (c[0], L_, c[1]), d_, (0.07, 0.07, DISP_H), fk)
        # collision: the side walls (the pilasters' width), the back wall
        for a_ in (sa, sb_):
            FOOT_X.append(([p(a_ - 0.25, t), p(a_ + 0.25, t), p(a_ + 0.25, tb + sg * 0.3), p(a_ - 0.25, tb + sg * 0.3)], L_ + DISP_H, L_))
        FOOT_X.append(([p(sa, tb), p(sb_, tb), p(sb_, tb + sg * 0.4), p(sa, tb + sg * 0.4)], L_ + DISP_H, L_))
        # the fit-out
        sbx = SB(sh, F)
        fitout(sbx, sh['type'], D)
        o = sbx.M.build('SHOPB_')[0]; o.name = 'SHOPIN_%d' % sh['n']; o.data.name = o.name
        SHOPIN_OBJS.append(o)
        sh['door'] = [round(v, 2) for v in p((sa + sb_) / 2, tg)]
        sh['c'] = [round(v, 2) for v in p((sa + sb_) / 2, sg * (HW + 0.3 + D / 2))]
        sh['inside'] = [round(v, 2) for v in p((sa + sb_) / 2, sg * (HW + 1.3))]      # (just in past the door: clear)
        # where people look into the window: in front of each pane, facing the shop
        for g in (1.1, 4.9):
            q = p(sa + g, sg * (HW - 0.7))
            SPOTS.append(dict(x=round(q[0], 2), y=L_, z=round(q[1], 2), yaw=yaw_to((N_[0] * sg, N_[1] * sg)), kind='window'))
    # the pilasters between the shops (0.3 m deep now); the ground floor's chamfered openings
    pm = 'grey' if k == 0 else 'white'
    n = int(round((S1 - S0) / 6))
    for j in range(n + 1):
        s_ = S0 + 6 * j
        if k == 0 and sg == ENT['sg'] and j == ENT['slots'][1]:
            continue
        C_, T_, N_ = F.at(s_); want = (-N_[0] * sg, 0, -N_[1] * sg)
        a0, a1 = max(S0, s_ - 0.25), min(S1, s_ + 0.25)
        wall(p(a0, t), p(a1, t), L_, L_ + DISP_H, 'int', pm, 0, 0.5, want=want)
        for a_, dd in ((a0, -1), (a1, 1)):
            if S0 < a_ < S1:
                wall(p(a_, t), p(a_, tg), L_, L_ + DISP_H, 'int', pm, 0, 0.3, want=(T_[0] * dd, 0, T_[1] * dd))
        if k == 0:
            vg0, vg1 = VR('int', 'grey')
            for a_, dd in ((a1, 1), (a0, -1)):
                if not (S0 <= a_ + dd * 0.7 <= S1):
                    continue
                P3 = [p(a_, t), p(a_ + dd * 0.7, t), p(a_, t)]
                pts = [(P3[0][0], L_ + DISP_H, P3[0][1]), (P3[1][0], L_ + DISP_H, P3[1][1]), (P3[2][0], L_ + DISP_H - 0.7, P3[2][1])]
                M.add('int', pts, [(0, vg1), (0.12, vg1), (0, vg1 - 0.7 / 2 * (vg1 - vg0))], want)


def build_atrium(A, F):
    tc = centroid(TW_RAW); tr = max(ln(sub(p, tc)) for p in TW_RAW)
    best = (0, 0, -1); cur = None
    for s in range(0, int(F.S[-1])):
        ok = all(pip(F.p(s, t), A.G) and ring_dist(F.p(s, t), A.G) > 6.0 for t in (-HW, 0, HW))
        ok = ok and min(ln(sub(F.p(s, t), tc)) for t in (-HW, 0, HW)) > tr + 3.0
        if ok:
            cur = s if cur is None else cur
            if s - cur > best[2]:
                best = (cur, s, s - cur)
        else:
            cur = None
    S0, S1 = best[0], best[1]
    L = int((S1 - S0) / 6) * 6; S1 = S0 + L
    log('atrium from s %.0f to %.0f (%d m)' % (S0, S1, L))
    F.S0, F.S1 = S0, S1
    plan_shops(A, F)
    ss = [S0 + 3 * k for k in range(L // 3 + 1)]
    p = F.p
    def ring_band(t0, t1, y, mat, up, uv):
        for i in range(len(ss) - 1):
            a, b = ss[i], ss[i + 1]
            pts = [p(a, t0), p(b, t0), p(b, t1), p(a, t1)]
            M.add(mat, [(q[0], y, q[1]) for q in pts], [uv(a, t0), uv(b, t0), uv(b, t1), uv(a, t1)], (0, 1 if up else -1, 0))
    def side_wall(t, y0, y1, mat, strip, st=True, s_from=None, s_to=None):
        sgn = -1 if t > 0 else 1
        for i in range(len(ss) - 1):
            a, b = ss[i], ss[i + 1]
            if s_from is not None and (b <= s_from or a >= s_to):
                continue
            C_, T_, N_ = F.at((a + b) / 2)
            wall(p(a, t), p(b, t), y0, y1, mat, strip, a - S0, b - S0, want=(N_[0] * sgn, 0, N_[1] * sgn), stretch=st)
    # the ground floor: the banded stone floor
    ring_band(-HW, HW, LEV[0], 'floor', True, lambda s, t: ((s - S0) / 10, (t + HW) / (2 * HW)))
    # the shopfronts on every level, both sides; the + side's top level a white wall of octagon frames
    for k, L_ in enumerate(LEV):
        for t in (-HW, HW):
            if k == 3 and t > 0:
                side_wall(VW, L_ - 0.6, L_ + 3.4, 'int', 'octframe'); side_wall(VW, L_ + 3.4, TOP, 'int', 'plaster', False)
                continue
            shopfronts(F, t, L_, k, S0, S1)
            top = LEV[k + 1] - 0.6 if k < 3 else TOP
            if k < 3:
                side_wall(t, L_ + 4.4, top, 'int', 'fascia')
            else:
                side_wall(t, L_ + 4.4, TOP, 'int', 'plaster', False)
    # the galleries: slabs from the shopfronts to the void's edge, a fascia on the edge, ceilings with downlights
    vt0, vt1 = VR('int', 'tiles', 4.5, False); vc0, vc1 = VR('int', 'ceiling', 4.5, False)
    for k in (1, 2, 3):
        L_ = LEV[k]
        for sg in (-1, 1):
            t0, t1 = sg * VW, sg * HW
            if not (k == 3 and sg > 0):
                ring_band(t0, t1, L_, 'int', True, lambda s, t: ((s - S0) / 6, vt0 + (vt1 - vt0) * (abs(t) - VW) / 4.5))
            if True:          # (both sides white with downlights, photos u02, u04, u08)
                ring_band(t0, t1, L_ - 0.6, 'int', False, lambda s, t: ((s - S0) / 6, vc0 + (vc1 - vc0) * (abs(t) - VW) / 4.5))
            if k == 3 and sg > 0:
                continue
            for i in range(len(ss) - 1):
                a, b = ss[i], ss[i + 1]; C_, T_, N_ = F.at((a + b) / 2)
                wall(p(a, t0), p(b, t0), L_ - 0.6, L_, 'int', 'fascia', a - S0, b - S0, want=(-N_[0] * sg, 0, -N_[1] * sg))
    # the ends: the NW end a plain wall; the SE end with the corridor's opening on the ground floor
    for s_, sg in ((S0, 1), (S1, -1)):
        C_, T_, N_ = F.at(s_); want = (T_[0] * sg, 0, T_[1] * sg)
        if sg > 0:
            wall(p(s_, -HW), p(s_, HW), LEV[0], TOP, 'int', 'plaster', 0, 22, want=want, stretch=False)
        else:
            wall(p(s_, -HW), p(s_, -3.2), LEV[0], 5.0, 'shop', 'row1', 0, 7.8, want=want)
            wall(p(s_, 3.2), p(s_, HW), LEV[0], 5.0, 'shop', 'row2', 0, 7.8, want=want)
            wall(p(s_, -HW), p(s_, HW), 5.0, TOP, 'int', 'plaster', 0, 22, want=want, stretch=False)
    # the skylight: beige beams every 6 m, a translucent vault between them
    for i in range(0, len(ss), 2):
        s_ = ss[i]
        C_, T_, N_ = F.at(s_)
        for t in (-HW, HW):
            pass
        a0, a1 = s_ - 0.25, s_ + 0.25
        bq = [p(a0, -HW), p(a1, -HW), p(a1, VW), p(a0, VW)]
        M.add('int', [(q[0], 20.8, q[1]) for q in bq], [(0, VR('int', 'beam')[0]), (0.1, VR('int', 'beam')[0]), (3.6, VR('int', 'beam')[1]), (3.6, VR('int', 'beam')[1])], (0, -1, 0))
        for a_, sg in ((a0, -1), (a1, 1)):
            wall(p(a_, -HW), p(a_, VW), 20.8, 21.5, 'int', 'beam', 0, 22, want=(T_[0] * sg, 0, T_[1] * sg))
        if i + 2 < len(ss):
            b0, b1 = s_ + 0.25, ss[i + 2] - 0.25
            ys = []
            for k in range(9):
                u = k / 8; ys.append((b0 + (b1 - b0) * u, 21.5 + 1.45 * math.sin(math.pi * u)))
            for (sa, ya), (sb, yb) in zip(ys[:-1], ys[1:]):
                pts = [(p(sa, -HW)[0], ya, p(sa, -HW)[1]), (p(sa, VW)[0], ya, p(sa, VW)[1]), (p(sb, VW)[0], yb, p(sb, VW)[1]), (p(sb, -HW)[0], yb, p(sb, -HW)[1])]
                M.add('sky', pts, [(0, (sa - b0) / 3), (22 / 3, (sa - b0) / 3), (22 / 3, (sb - b0) / 3), (0, (sb - b0) / 3)], (0, -1, 0))
                vw0, vw1 = VR('fac', 'towerwhite')
                MX.add('fac', [(q[0], q[1] + 0.03, q[2]) for q in pts], [(0, vw0), (22 / 7, vw0), (22 / 7, vw1), (0, vw1)], (0, 1, 0))
    return ss


def centroid(P):
    a = cx = cy = 0.0
    for i in range(len(P)):
        x0, y0 = P[i - 1]; x1, y1 = P[i]; c = x0 * y1 - x1 * y0; a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
    a /= 2
    return (cx / (6 * a), cy / (6 * a))


def atrium_fit_out(A, F, ss):
    """the red stair core with the white stairs and landings, the escalators, the galleries' rails and planters
    with hanging vines, kiosks and benches"""
    S0, S1 = F.S0, F.S1; p = F.p; Lat = S1 - S0
    sc = S0 + round(Lat * 0.3)                   # (the red core)
    run = 8.66
    # --- the red core: t 1.5..6.5, s sc-2.5..sc+2.5, to the beams
    core = [p(sc - 2.5, 1.5), p(sc + 2.5, 1.5), p(sc + 2.5, VW), p(sc - 2.5, VW)]
    core = outward_ring(core)
    wall_run(core, True, [(LEV[0], 20.8, 'int', 'red', False)])
    cap(core, [], 20.8, 'int', False)
    skip = {(-1, k): [] for k in range(4)}; skip.update({(1, k): [] for k in range(4)})
    for k in range(4):
        skip[(1, k)].append((sc - 2.6, sc + 2.6))
        skip[(1, k)].append((sc + 47.0 - 2.3, sc + 47.0 + 2.3))     # (the round balconies, atrium_details)
    # --- landings at L1..L3 from the - gallery to the core; flights from s sc+2.5+run (Lk) up to sc+2.5 (Lk+1)
    def slab(s0, s1, t0, t1, y, th=0.5, rails=()):
        q = [p(s0, t0), p(s1, t0), p(s1, t1), p(s0, t1)]
        vw0, vw1 = VR('int', 'white')
        M.add('int', [(v[0], y, v[1]) for v in q], [(0, vw0), (1, vw0), (1, vw1), (0, vw1)], (0, 1, 0))
        M.add('int', [(v[0], y - th, v[1]) for v in q], [(0, vw0), (1, vw0), (1, vw1), (0, vw1)], (0, -1, 0))
        qo = outward_ring(q)
        wall_run(qo, True, [(y - th, y, 'int', 'white', True)])
        LEVELS.append((y, q))
        for a, b in rails:
            dd = nrm(sub(b, a)); nn_ = (-dd[1] * 0.07, dd[0] * 0.07)
            FOOT_X.append(([add(a, nn_), add(b, nn_), sub(b, nn_), sub(a, nn_)], y + 1.1, y))
            M.add('glass', [(a[0], y, a[1]), (b[0], y, b[1]), (b[0], y + 1.05, b[1]), (a[0], y + 1.05, a[1])], [(0, 0), (1, 0), (1, 1), (0, 1)])
            PR.tube('rails', [(a[0], y + 1.08, a[1]), (b[0], y + 1.08, b[1])], 0.025, 'reflect', segs=6)
    for k in (1, 2, 3):
        y = LEV[k]
        slab(sc - 2.5, sc + 2.5, -VW, 1.5, y, rails=[(p(sc - 2.5, -VW), p(sc - 2.5, 1.5)), (p(sc + 2.5, -1.4), p(sc + 2.5, 1.5)), (p(sc + 2.5, -VW), p(sc + 2.5, -4.6))])
        skip[(-1, k)].append((sc - 2.6, sc + 2.6))
    for k in range(3):
        y0 = LEV[k]; top = sc + 2.5; base = top + run
        C_, T_, N_ = F.at(top)
        tl = p(top, -3.0)
        d = (T_[0], T_[1])                     # (+s: down the flight)
        nst = 28; rise = 5.0 / nst; tr = run / nst
        for j in range(nst):
            q = add(tl, mul(d, (j + 0.5) * tr))
            ytop = y0 + 5.0 - (j + 1) * rise
            PR.box('stairs', (q[0], ytop - 0.05, q[1]), d, (tr + 0.02, 2.9, 0.05 + rise), 'paint_white')
        ang = math.degrees(math.atan2(5.0, run))
        # the white side walls (solid balustrades) and the soffit
        for side in (-1, 1):
            for lat in (side * 1.5,):
                c = add(tl, mul((N_[0], N_[1]), lat))
                PR.prism('stairs', [(0, 5.0 + 1.0), (0, 5.0 - 0.6), (run, -0.6), (run, 1.0)], 0.14, 'paint_white', (c[0], y0, c[1]), d)
                hr = [(c[0], y0 + 5.0 + 1.05, c[1]), (c[0] + d[0] * run, y0 + 1.05, c[1] + d[1] * run)]
                PR.tube('stairs', hr, 0.03, 'steel', segs=6)
        PR.prism('stairs', [(0, 5.0 - 0.05), (0, 5.0 - 0.45), (run, -0.45), (run, -0.05)], 2.9, 'paint_white', (tl[0], y0, tl[1]), d)
        bq = p(base, -3.0)
        RAMPS.append(dict(a=[round(bq[0], 2), y0, round(bq[1], 2)], b=[round(tl[0], 2), y0 + 5.0, round(tl[1], 2)], w=2.9))
        for lat in (-1.5, 1.5):
            frect(F, top, base, -3.0 + lat - 0.09, -3.0 + lat + 0.09, y0 + 6.0, y0)
        frect(F, top, top + 0.25, -4.5, -1.5, y0 + 4.0, y0)          # (under the flight's top: closed)
        if k >= 1:
            slab(base, base + 1.8, -VW, -1.4, y0, rails=[(p(base + 1.8, -VW), p(base + 1.8, -1.4)), (p(base, -1.4), p(base + 1.8, -1.4))])
            skip[(-1, k)].append((base - 0.1, base + 1.9))
    # --- escalators: pairs from L0 to L1, L1 to L2, L2 to L3, each with a landing to the + gallery
    se = sc + 2.5 + run + 6.0
    lanes = (2.2, 3.7)
    for k in range(2):
        if se + run + 2.0 > S1 - 3:
            break
        y0 = LEV[k]
        C_, T_, N_ = F.at(se); d = (T_[0], T_[1])
        for lt in lanes:
            b0 = p(se, lt)
            prof = [(-1.2, 0), (0, 0), (run, 5.0), (run + 1.2, 5.0), (run + 1.2, 4.1), (run - 0.4, 4.1), (-0.25, -0.9), (-1.2, -0.9)]
            PR.prism('esc', [(a, b) for a, b in prof], 1.25, 'alu', (b0[0], y0, b0[1]), d)
            PR.prism('esc', [(-1.2, 0.03), (0, 0.03), (run, 5.03), (run + 1.2, 5.03), (run + 1.2, 5.0), (run, 4.97), (0, -0.03), (-1.2, 0.0)], 1.0, 'plastic_black', (b0[0], y0, b0[1]), d)
            for lat in (-0.6, 0.6):
                c = add(b0, mul((N_[0], N_[1]), lat))
                PR.tube('esc', [(c[0] - d[0] * 1.0, y0 + 0.95, c[1] - d[1] * 1.0), (c[0], y0 + 0.95, c[1]),
                                (c[0] + d[0] * run, y0 + 5.95, c[1] + d[1] * run), (c[0] + d[0] * (run + 1.0), y0 + 5.95, c[1] + d[1] * (run + 1.0))], 0.045, 'rubber', segs=6)
                g = [(c[0], y0 + 0.05, c[1]), (c[0] + d[0] * run, y0 + 5.05, c[1] + d[1] * run),
                     (c[0] + d[0] * run, y0 + 5.9, c[1] + d[1] * run), (c[0], y0 + 0.9, c[1])]
                M.add('glass', g, [(0, 0), (1, 0), (1, 1), (0, 1)])
        for lt in lanes:
            a_, b_ = p(se, lt), p(se + run, lt)
            RAMPS.append(dict(a=[round(a_[0], 2), y0, round(a_[1], 2)], b=[round(b_[0], 2), y0 + 5.0, round(b_[1], 2)], w=1.0))
        for t0_, t1_ in ((1.5, 1.65), (2.85, 3.05), (4.25, 4.4)):
            frect(F, se - 1.0, se + run + 0.25, t0_, t1_, y0 + 6.0, y0)
        frect(F, se + run, se + run + 0.25, 1.5, 4.4, y0 + 4.0, y0)
        LEVELS.append((LEV[k + 1], [p(se + run - 0.1, 1.5), p(se + run + 0.4, 1.5), p(se + run + 0.4, 4.4), p(se + run - 0.1, 4.4)]))
        slab(se + run + 0.3, se + run + 2.3, 1.2, VW, LEV[k + 1], rails=[(p(se + run + 0.3, 1.2), p(se + run + 2.3, 1.2)), (p(se + run + 2.3, 1.2), p(se + run + 2.3, VW))])
        skip[(1, k + 1)].append((se + run + 0.2, se + run + 2.4))
        se = se + run + 2.3
    # --- the galleries' edges: glass rails with a steel top rail, planters with vines hanging over the edge
    for k in (1, 2, 3):
        y = LEV[k]
        for sg in (-1, 1):
            if k == 3 and sg > 0:
                continue
            sk = skip[(sg, k)]
            for i in range(len(ss) - 1):
                a, b = ss[i], ss[i + 1]
                if any(a < s1_ and b > s0_ for s0_, s1_ in sk):
                    continue
                pa, pb = p(a, sg * (VW + 0.65)), p(b, sg * (VW + 0.65))
                frect(F, a, b, sg * (VW - 0.05), sg * (VW + 0.72), y + 1.1, y)
                M.add('glass', [(pa[0], y, pa[1]), (pb[0], y, pb[1]), (pb[0], y + 1.05, pb[1]), (pa[0], y + 1.05, pa[1])], [(0, 0), (1, 0), (1, 1), (0, 1)])
                PR.tube('rails', [(pa[0], y + 1.08, pa[1]), (pb[0], y + 1.08, pb[1])], 0.03, 'reflect', segs=6)
                PR.box('rails', (pa[0], y, pa[1]), sub(pb, pa), (0.06, 0.06, 1.08), 'reflect')
                # a planter on the edge, in front of the glass
                q = [p(a + 0.2, sg * VW), p(b - 0.2, sg * VW), p(b - 0.2, sg * (VW + 0.6)), p(a + 0.2, sg * (VW + 0.6))]
                q = outward_ring(q)
                wall_run(q, True, [(y, y + 0.5, 'int', 'white', True)])
                cap(q, [], y + 0.5, 'pave', True)
                C_, T_, N_ = F.at((a + b) / 2)
                if rng.random() < 0.85:
                    card(p((a + b) / 2, sg * (VW + 0.3)), (T_[0], T_[1]), y + 0.4, y + 0.4 + rng.uniform(0.6, 1.0), 2.8, 'bush')
                if rng.random() < 0.7:
                    card(p((a + b) / 2 + rng.uniform(-0.5, 0.5), sg * (VW - 0.06)), (T_[0], T_[1]), y - rng.uniform(1.8, 3.6), y + 0.45, rng.uniform(1.6, 2.6), 'vine')
                # the floor sign on the fascia, now and then
                if i % 9 == 4:
                    pc = p((a + b) / 2, sg * (VW - 0.02))
                    PR.cyl('ext', (pc[0], y - 0.3, pc[1]), 0.24, 0.03, 'paint_maroon', axis=(-N_[0] * sg, -N_[1] * sg))
                    decal((pc[0] - N_[0] * sg * 0.02, y - 0.3, pc[1] - N_[1] * sg * 0.02), (T_[0] * -sg, T_[1] * -sg), (-N_[0] * sg, -N_[1] * sg), 0.3, 0.3, 'lvl%d' % k)
    # --- a phone-accessory kiosk at the SE end (the others in atrium_details)
    for f, t in ((0.92, -1.0),):
        s_ = S0 + Lat * f
        c = p(s_, t); C_, T_, N_ = F.at(s_); d = (T_[0], T_[1])
        PR.box('kiosk', (c[0], LEV[0], c[1]), d, (3.2, 1.8, 1.0), 'paint_white', bevel=0.05)
        PR.box('kiosk', (c[0], LEV[0] + 1.0, c[1]), d, (3.3, 1.9, 0.06), 'glass_dark')
        PR.box('kiosk', (c[0], LEV[0] + 1.06, c[1]), d, (3.0, 1.6, 0.4), 'glass_dark')
        PR.box('kiosk', (c[0], LEV[0] + 2.4, c[1]), d, (3.3, 1.9, 0.12), 'paint_white')
        for sx in (-1.5, 1.5):
            q = add(c, mul(d, sx))
            PR.box('kiosk', (q[0], LEV[0] + 1.0, q[1]), d, (0.06, 0.06, 1.4), 'steel')
        FOOT_X.append((obox(c, d, 3.4, 2.0), 2.5))
    F.sc = sc
    return sc


def atrium_details(A, F, ss):
    """photo details: the gallery columns, the white kiosk under a black truss with spotlights, the round balconies
    wrapped in LED screens, a glass lift, kiosks (jewellery, a sweets cart), picnic tables, benches, bins, ATMs, a
    directory, screens under the galleries, a banner wall, an egg chair, pendant lamps, globe lamps, the upper
    wall's niches, long vines; footprints for what stands on the ground floor"""
    S0, S1 = F.S0, F.S1; p = F.p; sc = F.sc; run = 8.66; Y0 = LEV[0]
    def fr(s_):
        C_, T_, N_ = F.at(s_); return (T_[0], T_[1]), (N_[0], N_[1])
    def sqcol(s_, t, w, y0, y1, strip, h_foot=None):
        q = outward_ring([p(s_ - w / 2, t - w / 2), p(s_ + w / 2, t - w / 2), p(s_ + w / 2, t + w / 2), p(s_ - w / 2, t + w / 2)])
        wall_run(q, True, [(y0, y1, 'int', strip, False)])
        if h_foot:
            FOOT_X.append((q, h_foot))
    # --- the core, the lowest flight, the first escalator: solid on the ground floor
    frect(F, sc - 2.5, sc + 2.5, 1.5, VW, 21.0)
    # --- columns on the void's edge (photos: square, grey low down, white up the galleries), every 12 m
    for s_ in np.arange(S0 + 6, S1 - 3, 12.0):
        for sg in (-1, 1):
            if sg > 0 and abs(s_ - sc) < 4:
                continue
            if sg < 0 and abs(s_ - sc) < 4:
                continue
            t = sg * (VW + 0.35)
            sqcol(s_, t, 0.7, Y0, LEV[1] - 0.6, 'grey', 5.0)
            top = 20.8 if sg < 0 else LEV[3] - 0.6
            sqcol(s_, t, 0.7, LEV[1], top, 'white')
            sqcol(s_, t, 0.7, LEV[2], LEV[2], 'white')
            if rng.random() < 0.6:
                d, nn = fr(s_)
                c = p(s_, t - sg * 0.37)
                card(c, d, LEV[1] + 0.5, LEV[3] + 1.0, 0.9, 'vine')
    # --- the white kiosk under the black truss (photo u02), its white pylon; spotlights under the truss
    ks, kt = sc - 7.0, 2.4
    d, nn = fr(ks)
    c = p(ks, kt)
    PR.box('kiosk', (c[0], Y0, c[1]), d, (3.4, 1.8, 1.05), 'paint_white', bevel=0.03)
    q = p(ks - 1.2, kt + 0.2); PR.box('kiosk', (q[0], Y0, q[1]), d, (1.0, 1.4, 2.1), 'paint_white', bevel=0.03)
    q = p(ks + 0.6, kt - 0.3); PR.box('kiosk', (q[0], Y0 + 1.05, q[1]), d, (1.6, 1.0, 0.45), 'paint_white', bevel=0.02)
    PR.box('kiosk', (q[0], Y0 + 1.5, q[1]), d, (1.6, 1.0, 0.03), 'plastic_black')
    q = p(ks + 2.4, kt - 1.3); PR.cyl('kiosk', (q[0], Y0, q[1]), 0.2, 0.75, 'plastic_black', segs=10)
    frect(F, ks - 1.8, ks + 1.8, kt - 1.0, kt + 1.0, 2.1)
    ps, pt = sc - 11.0, 2.6
    sqcol(ps, pt, 0.8, Y0, 4.5, 'white', 4.5)
    cap([p(ps - 0.4, pt - 0.4), p(ps + 0.4, pt - 0.4), p(ps + 0.4, pt + 0.4), p(ps - 0.4, pt + 0.4)], [], 4.5, 'int', True)
    # the truss: two chords top and bottom on each face, diagonals, from the pylon to the core's face
    a_s, b_s, ty0, ty1 = ps + 0.4, sc - 2.5, 3.7, 4.2
    for tt in (pt - 0.2, pt + 0.2):
        for yy in (ty0, ty1):
            PR.strut('truss', (p(a_s, tt)[0], yy, p(a_s, tt)[1]), (p(b_s, tt)[0], yy, p(b_s, tt)[1]), 0.05, 'paint_black')
        nseg = int((b_s - a_s) / 0.5)
        for k in range(nseg):
            s0_ = a_s + (b_s - a_s) * k / nseg; s1_ = a_s + (b_s - a_s) * (k + 1) / nseg
            ya, yb = (ty0, ty1) if k % 2 == 0 else (ty1, ty0)
            PR.strut('truss', (p(s0_, tt)[0], ya, p(s0_, tt)[1]), (p(s1_, tt)[0], yb, p(s1_, tt)[1]), 0.03, 'paint_black')
    for k in range(int((b_s - a_s) / 1.0) + 1):
        s_ = a_s + k * 1.0
        PR.strut('truss', (p(s_, pt - 0.2)[0], ty0, p(s_, pt - 0.2)[1]), (p(s_, pt + 0.2)[0], ty0, p(s_, pt + 0.2)[1]), 0.03, 'paint_black')
        if k % 2 == 1:
            q = p(s_, pt)
            PR.cyl('truss', (q[0], ty0 - 0.35, q[1]), 0.012, 0.35, 'paint_black', segs=4)
            PR.cyl('truss', (q[0], ty0 - 0.55, q[1]), 0.08, 0.22, 'paint_white' if k % 4 == 1 else 'paint_black', segs=10)
            PR.cyl('truss', (q[0], ty0 - 0.56, q[1]), 0.06, 0.01, 'emit_warm', segs=10)
            LIGHT_PTS.append((q[0], ty0 - 0.65, q[1], 40.0))
    # --- round balconies wrapped in LED screens on a white column (photo u04), on the + side between the core and the escalators
    bs, bt, R = sc + 47.0, VW - 1.3, 2.4
    for y0_, y1_ in ((Y0, 20.8),):
        PR.cyl('balc', (p(bs, bt)[0], y0_, p(bs, bt)[1]), 0.45, y1_ - y0_, 'paint_white', segs=16)
    FOOT_X.append(([p(bs + 0.45 * math.cos(a), bt + 0.45 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], 21.0))
    amin = math.pi - math.asin((VW - bt) / R); amax = 2 * math.pi + math.asin((VW - bt) / R)
    angs = np.linspace(amin, amax, 22)
    arc = [p(bs + R * math.cos(a), bt + R * math.sin(a)) for a in angs]
    cen = p(bs, bt)
    u0, v0, u1, v1 = DEC['led']
    for k in (1, 2, 3):
        L_ = LEV[k]
        poly = outward_ring(arc)
        cap(poly, [], L_ + 0.01, 'int', True, uvfn=lambda q: (q[0] / 6, VR('int', 'tiles')[0] + 0.01))
        vc0, vc1 = VR('int', 'ceiling')
        cap(poly, [], L_ - 1.0, 'int', False, uvfn=lambda q: (q[0] / 4.5, vc0 + (q[1] % 4.5) / 4.5 * (vc1 - vc0) * 0.98))
        for i in range(len(arc) - 1):
            a, b = arc[i], arc[i + 1]
            mid = lerp(a, b, 0.5); o = nrm(sub(mid, cen)); want = (o[0], 0, o[1])
            ua, ub = u0 + (u1 - u0) * i / (len(arc) - 1), u0 + (u1 - u0) * (i + 1) / (len(arc) - 1)
            # (the viewer's right runs along +angle or -angle: keep the text unmirrored)
            if dot(onorm(a, b), o) < 0:
                ua, ub = u1 - (ua - u0), u1 - (ub - u0)
            M.add('shop', [(a[0], L_ - 0.95, a[1]), (b[0], L_ - 0.95, b[1]), (b[0], L_ - 0.12, b[1]), (a[0], L_ - 0.12, a[1])],
                  [(ua, v0), (ub, v0), (ub, v1), (ua, v1)], want)
            wall(a, b, L_ - 0.12, L_ + 0.01, 'int', 'white', 0, 0.3, want=want)
            wall(a, b, L_ - 1.0, L_ - 0.95, 'int', 'white', 0, 0.3, want=want)
            M.add('glass', [(a[0], L_, a[1]), (b[0], L_, b[1]), (b[0], L_ + 1.05, b[1]), (a[0], L_ + 1.05, a[1])], [(0, 0), (1, 0), (1, 1), (0, 1)])
            FOOT_X.append(([add(a, mul(o, -0.08)), add(b, mul(o, -0.08)), add(b, mul(o, 0.08)), add(a, mul(o, 0.08))], L_ + 1.1, L_))
        LEVELS.append((L_, poly))
        PR.tube('rails', [(q[0], L_ + 1.08, q[1]) for q in arc], 0.03, 'reflect', segs=6)
        # the level disc on the rail (photo: a maroon "A" disc)
        q = arc[len(arc) // 2]; o = nrm(sub(q, cen))
        PR.cyl('ext', (q[0] + o[0] * 0.03, L_ + 0.6, q[1] + o[1] * 0.03), 0.2, 0.03, 'paint_maroon', axis=o)
        decal((q[0] + o[0] * 0.05, L_ + 0.6, q[1] + o[1] * 0.05), (-o[1], o[0]), o, 0.26, 0.26, 'lvl%d' % k)
    # --- a glass lift on the - side near the NW end: a steel frame, glass walls, a white cab
    ls, lt, lw = S1 - 9.0, -(VW - 1.4), 2.2
    d, nn = fr(ls)
    corners = [p(ls - lw / 2, lt - lw / 2), p(ls + lw / 2, lt - lw / 2), p(ls + lw / 2, lt + lw / 2), p(ls - lw / 2, lt + lw / 2)]
    top = LEV[3] + 3.2
    for c in corners:
        PR.box('lift', (c[0], Y0, c[1]), d, (0.12, 0.12, top - Y0), 'steel')
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        M.add('glass', [(a[0], Y0, a[1]), (b[0], Y0, b[1]), (b[0], top, b[1]), (a[0], top, a[1])], [(0, 0), (1, 0), (1, 1), (0, 1)])
        for yy in LEV[1:] + [top - 0.15]:
            PR.strut('lift', (a[0], yy, a[1]), (b[0], yy, b[1]), 0.1, 'steel')
    cl = p(ls, lt)
    PR.box('lift', (cl[0], LEV[1] + 0.3, cl[1]), d, (1.7, 1.7, 2.3), 'paint_white')
    PR.box('lift', (cl[0], top - 0.15, cl[1]), d, (lw + 0.2, lw + 0.2, 0.3), 'steel')
    for k in (1, 2, 3):
        q = p(ls, lt - lw / 2 - 0.45)
        PR.box('lift', (q[0], LEV[k] - 0.3, q[1]), d, (1.4, 0.9, 0.3), 'paint_white')
    FOOT_X.append((outward_ring(corners), 20.0))
    # --- the jewellery kiosk (photos u04, u16): white counters round a white tower, glass cases on top
    js, jt = sc + 21.0, -0.7
    d, nn = fr(js); c = p(js, jt)
    for sx, sy, w_, dp in ((-1.35, 0, 1.3, 2.4), (1.35, 0, 1.3, 2.4), (0, -0.85, 1.4, 0.7), (0, 0.85, 1.4, 0.7)):
        q = add(c, add(mul(d, sx), mul(nn, sy)))
        PR.box('kiosk', (q[0], Y0, q[1]), d, (w_, dp, 0.9), 'paint_white', bevel=0.03)
        PR.box('kiosk', (q[0], Y0 + 0.9, q[1]), d, (w_ - 0.06, dp - 0.06, 0.02), 'paper')
        ga = obox(q, d, w_ - 0.06, dp - 0.06)
        for i in range(4):
            a, b = ga[i], ga[(i + 1) % 4]
            M.add('glass', [(a[0], Y0 + 0.92, a[1]), (b[0], Y0 + 0.92, b[1]), (b[0], Y0 + 1.25, b[1]), (a[0], Y0 + 1.25, a[1])], [(0, 0), (1, 0), (1, 1), (0, 1)])
        M.add('glass', [(v[0], Y0 + 1.25, v[1]) for v in ga], [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 1, 0))
    PR.box('kiosk', (c[0], Y0, c[1]), d, (0.9, 0.9, 2.4), 'paint_white', bevel=0.02)
    PR.box('kiosk', (c[0], Y0 + 2.4, c[1]), d, (1.2, 1.2, 0.35), 'wood_light', bevel=0.02)
    FOOT_X.append((obox(c, d, 4.1, 2.5), 2.4))
    # --- the sweets cart (photo u16): a white three-wheeled cart, jars on top, a little canopy
    cs, ct = sc + 12.8, 3.0
    d, nn = fr(cs); c = p(cs, ct)
    PR.box('cart', (c[0], Y0 + 0.3, c[1]), d, (1.9, 1.0, 0.75), 'plastic_white', bevel=0.08)
    PR.box('cart', (c[0], Y0 + 1.05, c[1]), d, (1.95, 1.05, 0.05), 'plastic_red')
    for sx, sy in ((-0.7, -0.52), (-0.7, 0.52), (0.85, 0)):
        q = add(c, add(mul(d, sx), mul(nn, sy)))
        PR.cyl('cart', (q[0], Y0 + 0.28, q[1]), 0.28, 0.1, 'rubber', axis=nn, segs=12)
    for k in range(6):
        q = add(c, add(mul(d, -0.65 + 0.26 * k), mul(nn, 0.15 * (k % 2))))
        PR.get('cart').ball(0.12, ['plastic_red', 'plastic_yellow', 'plastic_teal', 'plastic_orange'][k % 4], at=bw(q[0], Y0 + 1.22, q[1]), sub=1)
    for sx in (-0.9, 0.9):
        for sy in (-0.45, 0.45):
            q = add(c, add(mul(d, sx), mul(nn, sy)))
            PR.box('cart', (q[0], Y0 + 1.05, q[1]), d, (0.04, 0.04, 1.0), 'steel')
    PR.box('cart', (c[0], Y0 + 2.05, c[1]), d, (2.0, 1.1, 0.08), 'canvas_stripe_red')
    FOOT_X.append((obox(c, d, 2.2, 1.2), 2.1))
    # --- picnic tables (photo u16): wooden tables with their benches
    for s_, t_ in ((sc + 14.0, -0.6), (sc + 16.6, -0.6), (sc - 18.0, 1.6), (sc + 46.5, -1.0)):
        d, nn = fr(s_); c = p(s_, t_)
        PR.box('bench', (c[0], Y0 + 0.72, c[1]), nn, (1.8, 0.85, 0.06), 'wood', bevel=0.01)
        for sy in (-0.75, 0.75):
            q = add(c, mul(d, sy)); PR.box('bench', (q[0], Y0 + 0.43, q[1]), nn, (1.8, 0.3, 0.05), 'wood', bevel=0.01)
        for sx in (-0.7, 0.7):
            q = add(c, mul(nn, sx)); PR.box('bench', (q[0], Y0, q[1]), nn, (0.06, 1.7, 0.72), 'iron')
        FOOT_X.append((obox(c, nn, 1.9, 1.9), 0.8))
        for sy in (-0.75, 0.75):
            for sx in (-0.45, 0.45):
                q = add(add(c, mul(d, sy)), mul(nn, sx)); f_ = mul(d, -1 if sy > 0 else 1)
                SPOTS.append(dict(x=round(q[0], 2), y=round(Y0 + 0.45, 2), z=round(q[1], 2), yaw=yaw_to(f_), kind='seat'))
    # --- benches by the shopfronts, bins, ATMs, the directory totems
    for s_, t_ in ((sc - 20.0, -HW + 1.2), (sc + 30.0, -HW + 1.2), (sc + 40.0, HW - 1.2), (sc - 14.0, HW - 1.2)):
        d, nn = fr(s_); c = p(s_, t_)
        PR.box('bench', (c[0], Y0 + 0.4, c[1]), d, (2.0, 0.55, 0.07), 'wood', bevel=0.01)
        for sx in (-0.8, 0.8):
            q = add(c, mul(d, sx)); PR.box('bench', (q[0], Y0, q[1]), d, (0.08, 0.5, 0.4), 'steel')
        FOOT_X.append((obox(c, d, 2.1, 0.6), 0.5))
        for sx in (-0.5, 0.5):
            q = add(c, mul(d, sx)); f_ = mul(nn, 1 if t_ < 0 else -1)
            SPOTS.append(dict(x=round(q[0], 2), y=round(Y0 + 0.45, 2), z=round(q[1], 2), yaw=yaw_to(f_), kind='seat'))
    for s_, t_ in ((sc + 18.5, -1.9), (sc - 12.5, -3.5), (sc + 35.0, 0.6), (sc + 50.0, -3.0)):
        c = p(s_, t_)
        PR.cyl('bench', (c[0], Y0, c[1]), 0.22, 0.85, 'plastic_black', segs=12)
        PR.cyl('bench', (c[0], Y0 + 0.85, c[1]), 0.24, 0.05, 'steel', segs=12)
    for k, s_ in enumerate((sc - 16.6, sc - 15.6)):
        d, nn = fr(s_); t_ = HW - 0.45; c = p(s_ + 2.6, t_)
        PR.box('kiosk', (c[0], Y0, c[1]), d, (0.85, 0.7, 1.9), 'paint_grey', bevel=0.02)
        o = (-nn[0], -nn[1])
        decal((c[0] + o[0] * 0.36, Y0 + 1.3, c[1] + o[1] * 0.36), (-o[1], o[0]) if False else (o[1] * -1, o[0]) , o, 0.5, 0.78, 'atm')
        FOOT_X.append((obox(c, d, 0.9, 0.75), 1.9))
    for s_, t_, nm in ((sc - 14.5, 4.6, 'dir'), (sc + 10.0, -2.2, 'tot0'), (sc + 27.0, -1.0, 'tot1')):
        d, nn = fr(s_); c = p(s_, t_)
        PR.box('kiosk', (c[0], Y0, c[1]), d, (0.9, 0.3, 2.0), 'paint_black', bevel=0.01)
        for o in (nn, (-nn[0], -nn[1])):
            decal((c[0] + o[0] * 0.13, Y0 + 1.08, c[1] + o[1] * 0.13), (o[1], -o[0]), o, 0.78, 1.65, nm)
        FOOT_X.append((obox(c, d, 1.0, 0.4), 2.0))
    # --- the banner wall (photo u08: a big printed display box) and an egg chair on a stand
    bs_, bt_ = sc + 42.0, -0.5
    d, nn = fr(bs_); c = p(bs_, bt_)
    PR.box('kiosk', (c[0], Y0, c[1]), d, (3.2, 0.8, 4.6), 'paint_white')
    for o in (nn, (-nn[0], -nn[1])):
        decal((c[0] + o[0] * 0.38, Y0 + 2.3, c[1] + o[1] * 0.38), (o[1], -o[0]), o, 3.1, 4.5, 'banner')
    FOOT_X.append((obox(c, d, 3.3, 0.9), 4.6))
    es, et = sc + 38.0, 1.0
    c = p(es, et); d, nn = fr(es)
    PR.get('chair').ball(0.6, 'rattan', at=bw(c[0], Y0 + 1.15, c[1]), sub=2, scale=(1.0, 1.0, 1.35))
    PR.box('chair', (c[0], Y0, c[1]), d, (1.2, 1.2, 0.05), 'paint_blue')
    base = add(c, mul(d, -0.9))
    PR.tube('chair', [(base[0], Y0, base[1]), (base[0], Y0 + 1.6, base[1]), (base[0] * 0.7 + c[0] * 0.3, Y0 + 2.35, base[1] * 0.7 + c[1] * 0.3), (c[0], Y0 + 2.2, c[1])], 0.04, 'paint_blue', segs=6)
    FOOT_X.append((obox(c, d, 1.9, 1.3), 2.3))
    pbx = p(sc + 36.0, HW - 0.5)
    PR.cyl('chair', (pbx[0], Y0, pbx[1]), 0.24, 1.0, 'plastic_red', segs=12)
    PR.get('chair').ball(0.24, 'plastic_red', at=bw(pbx[0], Y0 + 1.0, pbx[1]), sub=1, scale=(1, 1, 0.6))
    # --- screens hung under the galleries' edges (photos u03, u06), both sides
    for k, s_, sg, nm in ((1, sc + 31.0, 1, 'ad0'), (1, sc - 15.0, 1, 'ad1'), (2, sc + 34.0, -1, 'ad2'), (2, sc - 9.0, -1, 'ad3'),
                          (2, sc + 53.0, 1, 'ad4'), (1, sc + 46.0, -1, 'ad5'), (3, sc + 30.0, -1, 'ad1'), (1, sc - 4.5 + 30, -1, 'ad3')):
        d, nn = fr(s_)
        o = (-nn[0] * sg, -nn[1] * sg)
        c = p(s_, sg * (VW - 0.08))
        PR.box('screens', (c[0], LEV[k] - 0.6 - 1.25, c[1]), d, (2.15, 0.08, 1.25), 'plastic_black')
        decal((c[0] + o[0] * 0.02, LEV[k] - 0.6 - 0.625, c[1] + o[1] * 0.02), (o[1] * -1, o[0]), o, 2.0, 1.12, nm)
    # --- pendant lamps from the skylight's beams (photos u05, u07), globe lamps on the galleries (photo u02)
    for i in range(1, len(ss) - 1, 4):
        for t_ in (-4.0, 2.0):
            c = p(ss[i] - 0.0, t_)
            PR.cyl('lamps', (c[0], 17.6, c[1]), 0.008, 3.2, 'paint_black', segs=4)
            PR.cyl('lamps', (c[0], 17.3, c[1]), 0.28, 0.32, 'paint_grey', segs=12)
            PR.cyl('lamps', (c[0], 17.29, c[1]), 0.2, 0.02, 'emit_warm', segs=12)
            LIGHT_PTS.append((c[0], 17.15, c[1], 120.0))
    for k in (1, 2):
        for s_ in np.arange(S0 + 9, S1 - 4, 18.0):
            if abs(s_ - sc) < 4:
                continue
            c = p(s_, -(VW + 0.3))
            PR.cyl('lamps', (c[0], LEV[k] + 0.5, c[1]), 0.04, 2.6, 'iron', segs=6)
            for sx in (-0.25, 0.25):
                d, nn = fr(s_); q = add(c, mul(d, sx))
                PR.get('lamps').ball(0.13, 'emit_warm', at=bw(q[0], LEV[k] + 3.2, q[1]), sub=1)
            PR.box('lamps', (c[0], LEV[k] + 3.0, c[1]), fr(s_)[0], (0.6, 0.04, 0.04), 'iron')
    # --- banners hung from the skylight's beams down the middle of the atrium (both faces printed)
    for k, i in enumerate(range(3, len(ss) - 2, 6)):
        s_ = ss[i]; d, nn = fr(s_); c = p(s_, -1.0)
        PR.strut('lamps', (c[0] + d[0] * -0.7, 20.8, c[1] + d[1] * -0.7), (c[0] + d[0] * -0.7, 15.9, c[1] + d[1] * -0.7), 0.01, 'steel')
        PR.strut('lamps', (c[0] + d[0] * 0.7, 20.8, c[1] + d[1] * 0.7), (c[0] + d[0] * 0.7, 15.9, c[1] + d[1] * 0.7), 0.01, 'steel')
        PR.box('lamps', (c[0], 15.85, c[1]), d, (1.6, 0.05, 0.05), 'steel')
        for o in (nn, (-nn[0], -nn[1])):
            decal((c[0] + o[0] * 0.0, 14.5, c[1] + o[1] * 0.0), (o[1], -o[0]), o, 1.5, 2.6, ['tot0', 'tot1'][(k + (o is nn)) % 2])
    # --- the upper wall's niches (photos u02, u05, u07): angled white boxes out of the + wall, vines hanging from them
    for s_ in np.arange(S0 + 9, S1 - 4, 12.0):
        q = outward_ring([p(s_ - 1.1, VW), p(s_ + 1.1, VW), p(s_ + 0.75, VW - 0.85), p(s_ - 0.75, VW - 0.85)])
        wall_run(q, True, [(18.6, 20.4, 'int', 'white', False)])
        cap(q, [], 20.4, 'int', True); cap(q, [], 18.6, 'int', False)
        d, nn = fr(s_)
        card(p(s_, VW - 0.5), d, 18.6 - rng.uniform(2.0, 3.5), 18.9, 1.3, 'vine')
        card(p(s_, VW - 0.4), d, 18.7, 19.4, 1.4, 'bush')
    # --- long vines from the top galleries' planters (photo u08)
    for s_ in np.arange(S0 + 4, S1 - 3, 7.0):
        for sg in (-1, 1):
            k = 3 if sg < 0 else 2
            if abs(s_ - sc) < 4 or rng.random() < 0.4:
                continue
            d, nn = fr(s_)
            card(p(s_ + rng.uniform(-1, 1), sg * (VW - 0.1)), d, LEV[k] - rng.uniform(5.0, 8.5), LEV[k] + 0.45, rng.uniform(1.2, 2.0), 'vine')


def build_entrance(A, F):
    """the main entrance from Dizengoff St (photos: the street side's doors): a passage 8 m wide and 3.6 m high
    through two shop slots on the street side of the ground floor, from the atrium to the arcade; glass doors standing
    open (sliding leaves stacked behind the fixed panes), the sidewalk's pavers carried in, a lintel with a lit sign
    (Hebrew and English) on both faces, a canopy over the sidewalk with the sign on its edge"""
    p = F.p; sg = ENT['sg']; sE = F.S0 + 6 * ENT['slots'][1]; hw = ENT['w'] / 2; H = ENT['h']; Y0 = LEV[0]
    def t_out(s_):
        t = HW
        while pip(p(s_, sg * t), A.G) and t < HW + 30:
            t += 0.05
        return t
    ss_ = [sE - hw + k for k in range(int(ENT['w']) + 1)]
    to = {s_: t_out(s_) for s_ in ss_}
    E0, E1 = p(sE - hw, sg * to[ss_[0]]), p(sE + hw, sg * to[ss_[-1]])
    Ec = lerp(E0, E1, 0.5); length = max(to.values()) - HW
    # the opening in the ground floor's outer wall (cut points in the arcade's inner line)
    Sc = cum(A.cin)
    def arc_at(q):
        return min(np.arange(0, Sc[-1], 0.05), key=lambda a: ln(sub(at_len(A.cin, Sc, a)[0], q)))
    ga, gb = sorted((arc_at(E0), arc_at(E1)))
    rest = A.G[len(A.cin) + 1:]
    A.cin = insert_cuts(A.cin, [ga, gb]); A.G = [A.G[0]] + A.cin + rest
    e0 = ln(sub(A.cin[0], A.G[0]))
    A.openings.append((e0 + ga, e0 + gb, 'gate'))
    # outward: from the opening to the arcade's outer line
    Co = cum(A.cout)
    CO = min((at_len(A.cout, Co, a)[0] for a in np.arange(0, Co[-1], 0.1)), key=lambda q: ln(sub(q, Ec)))
    out = nrm(sub(CO, Ec)); d = nrm(sub(E1, E0)); C_, T_, N_ = F.at(sE)
    into = (N_[0] * -sg, N_[1] * -sg)                 # (toward the atrium)
    mode(True)
    # the floor (the sidewalk's pavers, carried in), the ceiling, the side walls
    vc0, vc1 = VR('int', 'ceiling', 4.5, False)
    for a, b in zip(ss_[:-1], ss_[1:]):
        q = [p(a, sg * HW), p(b, sg * HW), p(b, sg * (to[b] + 0.05)), p(a, sg * (to[a] + 0.05))]
        M.add('pave', [(v[0], Y0, v[1]) for v in q], [(v[0] / 4, -v[1] / 4) for v in q], (0, 1, 0))
        M.add('int', [(v[0], H, v[1]) for v in q], [(0, vc0), (1, vc0), (1, vc0 + (vc1 - vc0) * 0.9), (0, vc0 + (vc1 - vc0) * 0.9)], (0, -1, 0))
    for s_, dd in ((sE - hw, 1), (sE + hw, -1)):
        wall(p(s_, sg * HW), p(s_, sg * to[s_]), Y0, H, 'int', 'white', 0, length, want=(T_[0] * dd, 0, T_[1] * dd))
        FOOT_X.append(([p(s_ - 0.25 * dd, sg * (HW - 0.02)), p(s_, sg * (HW - 0.02)), p(s_, sg * (to[s_] + 0.3)), p(s_ - 0.25 * dd, sg * (to[s_] + 0.3))], TOP, 0.0))
    # the atrium's face: the lintel with the sign, the two short walls left of the slots
    want_in = (into[0], 0, into[1])
    wall(p(sE - hw, sg * HW), p(sE + hw, sg * HW), H, SHOP_H, 'int', 'white', 0, ENT['w'], want=want_in)
    for a, b in ((sE - 6 + 0.25, sE - hw), (sE + hw, sE + 6 - 0.25)):
        wall(p(a, sg * (HW + 0.02)), p(b, sg * (HW + 0.02)), Y0, SHOP_H, 'int', 'grey', 0, b - a, want=want_in)
    c = p(sE, sg * HW)
    decal((c[0], (H + SHOP_H) / 2, c[1]), d, into, 4.6, 0.64, 'entrance')
    # the doors, standing open: fixed panes at the ends, the sliding leaves stacked behind them; a header, mullions
    D0, D1 = add(E0, mul(into, 0.45)), add(E1, mul(into, 0.45))
    for a, b, off in ((D0, add(D0, mul(d, 1.3)), 0.0), (sub(D1, mul(d, 1.3)), D1, 0.0),
                      (add(D0, mul(d, 0.05)), add(D0, mul(d, 1.45)), 0.14), (sub(D1, mul(d, 1.45)), sub(D1, mul(d, 0.05)), 0.14)):
        a2, b2 = add(a, mul(into, off)), add(b, mul(into, off))
        M.add('glass', [(a2[0], Y0 + 0.02, a2[1]), (b2[0], Y0 + 0.02, b2[1]), (b2[0], 2.9, b2[1]), (a2[0], 2.9, a2[1])], [(0, 0), (1, 0), (1, 1), (0, 1)])
        for q in (a2, b2):
            PR.box('shopfr', (q[0], Y0, q[1]), d, (0.06, 0.06, 2.9), 'alu')
        FOOT_X.append(([a, b, add(b, mul(into, 0.25)), add(a, mul(into, 0.25))], H, 0.0))
    M.add('glass', [(D0[0], 2.9, D0[1]), (D1[0], 2.9, D1[1]), (D1[0], H - 0.02, D1[1]), (D0[0], H - 0.02, D0[1])], [(0, 0), (1, 0), (1, 1), (0, 1)])
    Dc = lerp(D0, D1, 0.5)
    PR.box('shopfr', (Dc[0], 2.88, Dc[1]), d, (ENT['w'], 0.16, 0.12), 'alu')
    PR.box('shopfr', (Dc[0], Y0, Dc[1]), d, (ENT['w'] - 2.8, 0.2, 0.012), 'steel')        # (the threshold, flush)
    mode(False)
    # the street's face: the lintel over the opening with the sign; the canopy over the sidewalk, its sign on the edge
    want_out = (out[0], 0, out[1])
    wall(E0, E1, H, ARC_H, 'fac', 'fascia', 0, ENT['w'], want=want_out)
    decal((Ec[0], (H + ARC_H) / 2 - 0.05, Ec[1]), d, out, 4.6, 0.64, 'entrance')
    dist = ln(sub(CO, Ec))
    K0 = add(CO, mul(out, 0.05)); Kc = add(CO, mul(out, 1.3)); Kf = add(CO, mul(out, 2.55))
    PR.box('ext', (Kc[0], 4.55, Kc[1]), d, (ENT['w'] + 1.4, 2.5, 0.16), 'paint_white')
    PR.box('ext', (Kf[0], 4.3, Kf[1]), d, (ENT['w'] + 1.4, 0.1, 0.48), 'paint_maroon')
    decal((Kf[0] + out[0] * 0.03, 4.54, Kf[1] + out[1] * 0.03), d, out, 3.4, 0.47, 'entrance')
    for sx in (-1, 1):
        a = add(K0, mul(d, sx * (hw + 0.2))); b = add(Kf, mul(d, sx * (hw + 0.2)))
        PR.strut('ext', (a[0], 6.6, a[1]), (b[0], 4.7, b[1]), 0.04, 'steel')
    # the data: the door, the sidewalk outside, the atrium inside; the walkable passage and apron (for the graph)
    F.ent = dict(s=sE, sg=sg, len=length, Ec=Ec, out=out, d=d)
    o_pt = add(CO, mul(out, 2.0)); i_pt = p(sE, sg * (HW - 1.5))
    ENTRANCES.append(dict(name='main', x=round(Dc[0], 2), z=round(Dc[1], 2), yaw=yaw_to(out),
                          out=[round(o_pt[0], 2), round(o_pt[1], 2)], **{'in': [round(i_pt[0], 2), round(i_pt[1], 2)]}))
    F.ent_rings = [[p(s_, sg * (HW - 0.1)) for s_ in ss_] + [p(s_, sg * (to[s_] + 0.1)) for s_ in ss_[::-1]],
                   [add(E0, mul(d, -1.0)), add(E1, mul(d, 1.0)), add(add(E1, mul(d, 1.0)), mul(out, dist + 3.0)), add(add(E0, mul(d, -1.0)), mul(out, dist + 3.0))]]
    F.ent_nodes = [i_pt, p(sE, sg * (HW + 1.2)), p(sE, sg * (HW + length / 2)), add(Dc, mul(into, 0.9)), add(Ec, mul(out, 1.2)),
                   add(Ec, mul(out, dist - 0.4)), o_pt]
    log('entrance', dict(s=sE, len=round(length, 2), door=[round(Dc[0], 2), round(Dc[1], 2)], out=ENTRANCES[-1]['out']))
    # gate 5's corridor (second entrance): its floor and the apron outside for the graph
    PL, PR_ = add(A.gc, mul(A.gd, -3.0)), add(A.gc, mul(A.gd, 3.0))
    Qm = F.p(F.S1, 0.0); go = A.gout
    F.ent_rings.append(list(A.corr))
    q0, q1, q2, q3 = A.corr                       # (the corridor carried out past the gate's rounded corner, for the collision)
    A.corr_ext = [add(q0, mul(go, 3.0)), add(q1, mul(go, 3.0)), q2, q3]
    F.ent_rings.append([add(PL, mul(A.gd, -1.0)), add(PR_, mul(A.gd, 1.0)), add(add(PR_, mul(A.gd, 1.0)), mul(go, 4.5)), add(add(PL, mul(A.gd, -1.0)), mul(go, 4.5))])
    n_ = max(2, int(ln(sub(A.gc, Qm)) / 3.0))
    F.ent_nodes += [lerp(Qm, A.gc, k / n_) for k in range(n_ + 1)] + [add(A.gc, mul(go, 1.2)), A.gate_out]
    gi = F.p(F.S1 - 1.5, 0.0)
    ENTRANCES.append(dict(name='gate5', x=round(A.gc[0], 2), z=round(A.gc[1], 2), yaw=yaw_to(go),
                          out=[round(A.gate_out[0], 2), round(A.gate_out[1], 2)], **{'in': [round(gi[0], 2), round(gi[1], 2)]}))


def corridor_and_gate(A, F):
    """the entrance corridor from gate 5 (A's east corner, photos) through to the atrium's SE end"""
    S1 = F.S1
    target = offset([A_RAW[24], A_RAW[25], A_RAW[26]], -ARC_D, closed=False)[1]
    Sc = cum(A.cin)
    sg = min(((s, ln(sub(at_len(A.cin, Sc, s)[0], target))) for s in np.arange(0, Sc[-1], 0.25)), key=lambda x: x[1])[0]
    sg = min(max(sg, 4.0), Sc[-1] - 4.0)
    PL = at_len(A.cin, Sc, sg - 3.0)[0]; PR_ = at_len(A.cin, Sc, sg + 3.0)[0]
    QL, QR = F.p(S1, -3.2), F.p(S1, 3.2)
    def cross(a, b, c, d):
        def o(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0
    if cross(PL, QL, PR_, QR):
        QL, QR = QR, QL
    # the corridor's walls (shopfronts), floor and ceiling (inside: baked)
    mode(True)
    for a, b, other in ((PL, QL, PR_), (PR_, QR, PL)):
        n_ = onorm(a, b); m = lerp(a, b, 0.5)
        if dot(n_, sub(other, m)) < 0:
            n_ = (-n_[0], -n_[1])
        L = ln(sub(b, a))
        wall(a, b, LEV[0], 4.52, 'shop', 'row0', 0, L, want=(n_[0], 0, n_[1]))
        wall(a, b, 4.52, 5.0, 'int', 'fascia', 0, L, want=(n_[0], 0, n_[1]))
    q = [PL, PR_, QR, QL]
    cap(q, [], LEV[0], 'floor', True, lambda v: (v[0] / 10, -v[1] / 10))
    v0, v1 = VR('int', 'ceiling', 4.5, False)
    cap(q, [], 5.0, 'int', False, lambda v: (v[0] / 6, v0 + (v1 - v0) * ((v[1] % 4.5) / 4.5) * 0 + (v1 - v0) * 0.5))
    mode(False)
    A.gate = (sg - 3.0, sg + 3.0); A.corr = q; F.corr_c = centroid(outward_ring(q))
    # the doors: fixed glass at the sides, a transom, the white panel with the round gate sign
    d = nrm(sub(PR_, PL)); out = (-d[1], d[0])
    if dot(out, sub(lerp(PL, PR_, 0.5), lerp(QL, QR, 0.5))) < 0:
        out = (-out[0], -out[1])
    for a, b in ((PL, add(PL, mul(d, 1.2))), (sub(PR_, mul(d, 1.2)), PR_)):
        M.add('glass', [(a[0], LEV[0], a[1]), (b[0], LEV[0], b[1]), (b[0], 3.2, b[1]), (a[0], 3.2, a[1])], [(0, 0), (1, 0), (1, 1), (0, 1)])
    M.add('glass', [(PL[0], 3.2, PL[1]), (PR_[0], 3.2, PR_[1]), (PR_[0], 3.45, PR_[1]), (PL[0], 3.45, PL[1])], [(0, 0), (1, 0), (1, 1), (0, 1)])
    wall(PL, PR_, 3.45, 5.0, 'int', 'fascia', 0, 6, want=(out[0], 0, out[1]))
    gc = lerp(PL, PR_, 0.5); gp = add(gc, mul(out, 0.02))
    PR.cyl('ext', (gp[0], 4.2, gp[1]), 0.62, 0.04, 'paint_maroon', axis=out, segs=32)
    decal((gp[0] + out[0] * 0.02, 4.2, gp[1] + out[1] * 0.02), (-d[0], -d[1]) if False else d, out, 0.82, 0.82, 'gate5')
    for side in (-1, 1):
        base = add(gc, mul(d, side * 3.4))
        pts = [(base[0], 1.0, base[1]), (base[0] + out[0] * 3.2, 1.0, base[1] + out[1] * 3.2)]
        PR.tube('ext', pts, 0.035, 'steel', segs=8)
        PR.tube('ext', [(pts[0][0], 0.55, pts[0][2]), (pts[1][0], 0.55, pts[1][2])], 0.03, 'steel', segs=8)
        for f in (0.0, 0.5, 1.0):
            c = lerp(base, add(base, mul(out, 3.2)), f)
            PR.cyl('ext', (c[0], 0.12, c[1]), 0.035, 0.9, 'steel', segs=8)
    A.gate_out = add(gc, mul(out, 3.0)); A.gc = gc; A.gout = out; A.gd = d
    return A.gate_out


def ramp_portal(o, near, sign_side=1):
    """a parking entrance: a dark portal into the ground floor, a ramp rising inside, a blue P sign over it"""
    Oc = o.rest; S = cum(Oc)
    s_r = min(((s, ln(sub(at_len(Oc, S, s)[0], near))) for s in np.arange(4, S[-1] - 4, 0.5)), key=lambda x: x[1])[0]
    # the opening's arclength on G: G = [cout0] + cin + [cout-1] + rest[1:-1]; rest starts at cout[-1]
    Lg = cum([o.G[0]] + o.cin + [o.cout[-1]])[-1]
    o.openings.append((Lg + s_r - 3.5, Lg + s_r + 3.5, 'ramp'))
    a = at_len(Oc, S, s_r - 3.5)[0]; b = at_len(Oc, S, s_r + 3.5)[0]
    d = nrm(sub(b, a)); out = (-d[1], d[0]); nin = (d[1], -d[0])
    a2, b2 = add(a, mul(nin, 5.0)), add(b, mul(nin, 5.0))
    wall(a2, a, 0.0, 4.0, 'fac', 'plain', 0, 5, want=(d[0], 0, d[1]), stretch=False)
    wall(b, b2, 0.0, 4.0, 'fac', 'plain', 0, 5, want=(-d[0], 0, -d[1]), stretch=False)
    wall(a2, b2, 0.0, 4.0, 'fac', 'dark', 0, 7, want=(out[0], 0, out[1]))
    cap([a, b, b2, a2], [], 4.0, 'fac', False, lambda v: (v[0] / 7, sum(VR('fac', 'dark')) / 2))
    M.add('pave', [(a[0], 0.02, a[1]), (b[0], 0.02, b[1]), (b2[0], 1.2, b2[1]), (a2[0], 1.2, a2[1])],
          [(0, 0), (1.75, 0), (1.75, 1.25), (0, 1.25)], (0, 1, 0))
    c = lerp(a, b, 0.5); sp = add(c, mul(out, 0.08))
    PR.box('ext', (sp[0], 4.15, sp[1]), d, (1.1, 0.12, 1.1), 'paint_blue', bevel=0.02)
    decal((sp[0] + out[0] * 0.04, 4.7, sp[1] + out[1] * 0.04), d, out, 0.95, 0.95, 'P')
    q = add(add(a, mul(nin, 1.0)), mul(d, 0.4))
    PR.box('ext', (q[0], 0.0, q[1]), d, (0.3, 0.3, 1.1), 'paint_yellow')
    PR.box('ext', (q[0] + d[0] * 3.0, 0.95, q[1] + d[1] * 3.0), d, (5.8, 0.08, 0.08), 'paint_red')
    return c


def build_tower():
    """the residential tower over A: struts from the roof deck, then 16 floors of rounded white balcony bands that
    wobble floor to floor (photos), floor-to-ceiling glass behind them"""
    T = outward_ring(TW_RAW)
    T = resample(T + [T[0]], 2.6)[:-1]
    c = centroid(TW_RAW)
    core = [add(c, mul(sub(p, c), 0.38)) for p in T]
    wall_run(core, True, [(TOP, 27.0, 'fac', 'plain', False)])
    for k in range(10):
        a = 2 * math.pi * k / 10
        p0 = add(c, (math.cos(a) * 7.0, math.sin(a) * 7.0)); p1 = add(c, (math.cos(a + 0.35) * 14.5, math.sin(a + 0.35) * 14.5))
        PR.strut('tower', (p0[0], TOP, p0[1]), (p1[0], 27.0, p1[1]), 0.7, 'paint_white')
        p2 = add(c, (math.cos(a - 0.35) * 14.5, math.sin(a - 0.35) * 14.5))
        PR.strut('tower', (p0[0], TOP, p0[1]), (p2[0], 27.0, p2[1]), 0.7, 'paint_white')
    nf = 16; fh = (70.0 - 27.0) / nf
    Gl = offset(T, -1.2, closed=True)
    for f in range(nf):
        y = 27.0 + f * fh
        ph = f * 1.7
        def sec(p):
            return int((math.atan2(p[1] - c[1], p[0] - c[0]) + math.pi) / (2 * math.pi) * 14) % 14
        def off(p, k_):
            return add(p, mul(nrm(sub(p, c)), 0.35 + 1.8 * ((k_ + f) % 2)))
        Ob = []
        for i_ in range(len(T)):
            p_, q_ = T[i_], T[(i_ + 1) % len(T)]
            Ob.append(off(p_, sec(p_)))
            if sec(p_) != sec(q_):
                m_ = lerp(p_, q_, 0.5); Ob.append(off(m_, sec(p_))); Ob.append(off(m_, sec(q_)))
        Ib = offset(Ob, -0.15, closed=True)
        vw0, vw1 = VR('fac', 'towerwhite')
        wall_run(Ob, True, [(y - 0.35, y + 1.0, 'fac', 'towerwhite', True)])
        wall_run(Ib[::-1], True, [(y, y + 1.0, 'fac', 'towerwhite', True)])
        cap(Ob, [Ib], y + 1.0, 'fac', True, lambda v: (v[0] / 7, (vw0 + vw1) / 2))
        cap(Ob, [Gl], y - 0.35, 'fac', False, lambda v: (v[0] / 7, (vw0 + vw1) / 2))
        cap(Ib, [Gl], y, 'pave', True)
        wall_run(Gl, True, [(y, y + fh - 0.35, 'fac', 'towerglass', True)])
    yt = 27.0 + nf * fh
    cap(Gl, [], yt - 0.35, 'fac', True, lambda v: (v[0] / 7, sum(VR('fac', 'towerwhite')) / 2))
    wall_run(Gl, True, [(yt - 0.35, yt + 0.8, 'fac', 'towerwhite', True)])
    top = [add(c, mul(sub(p, c), 0.45)) for p in T]
    wall_run(top, True, [(yt - 0.35, yt + 3.5, 'fac', 'plain', False)])
    cap(top, [], yt + 3.5, 'roof', True, lambda v: (v[0] / 10, -v[1] / 10))
    return T


# ---------------------------------------------------------------- collision footprints
def clip_half(P, a, n):
    out = []; m = len(P)
    for i in range(m):
        p, q = P[i], P[(i + 1) % m]
        dp, dq = dot(sub(p, a), n), dot(sub(q, a), n)
        if dp >= 0:
            out.append(p)
        if (dp >= 0) != (dq >= 0):
            out.append(lerp(p, q, dp / (dp - dq)))
    return out


def clip_convex(P, Q):
    Q = outward_ring(Q)
    for i in range(len(Q)):
        a, b = Q[i], Q[(i + 1) % len(Q)]; d = nrm(sub(b, a))
        P = clip_half(P, a, (d[1], -d[0]))
        if len(P) < 3:
            return []
    return P


def subtract_convex(P, H):
    H = outward_ring(H); pieces = []; rest = P
    for i in range(len(H)):
        a, b = H[i], H[(i + 1) % len(H)]; d = nrm(sub(b, a))
        o = clip_half(rest, a, (-d[1], d[0]))
        if len(o) >= 3 and abs(area2(o)) > 0.3:
            pieces.append(o)
        rest = clip_half(rest, a, (d[1], -d[0]))
        if len(rest) < 3:
            break
    return pieces


def footprints(A, Bb, F):
    """collision boxes (poly, top y, base y): the buildings' solid cells, full height from the ground, except round the
    atrium where the shops are hollow: there the cells start behind each shop's back wall, and the shops' walls,
    vitrines and furniture, the rails and the flights' sides have their own (from their floor)"""
    foot = []
    T = outward_ring(TW_RAW)
    def emit(P, h, y0=0.0):
        P = [p for k, p in enumerate(P) if ln(sub(p, P[k - 1])) > 0.03]
        if len(P) >= 3 and abs(area2(P)) > 0.02:
            foot.append(([[round(p[0], 2), round(p[1], 2)] for p in P], round(h, 2), round(y0, 2)))
    def cell(s0, s1, t0, t1, h=None, y0=0.0):
        c = [F.p(s0, t0), F.p(s1, t0), F.p(s1, t1), F.p(s0, t1)]
        P = clip_convex(A.G, c)
        if len(P) < 3 or abs(area2(P)) < 0.5:
            return
        for q in subtract_convex(P, getattr(A, 'corr_ext', A.corr)):
            emit(q, h if h is not None else (70 if pip(centroid(q), T) else TOP), y0)
    # A: cells in the atrium's frame, 6 m along by 7 m across; the atrium's band left out; the corridor cut out
    s_lo = F.S0 - 6 * int((F.S0 - 0) / 6)
    tb = sorted(set([-HW - 7 * k for k in range(0, 12)] + [HW + 7 * k for k in range(0, 18)]))
    for s0 in np.arange(s_lo, F.S[-1] - 6, 6.0):
        s1 = s0 + 6.0
        if F.S0 - 1e-6 <= s0 and s1 <= F.S1 + 1e-6:
            j = int(round((s0 - F.S0) / 6))
            for sg in (-1, 1):
                te = HW + 0.3 + SHOP_DEPTH[(sg, j)] + 0.4
                ts = [te + 7 * k for k in range(0, 18)]
                if sg == ENT['sg'] and j in ENT['slots'] and hasattr(F, 'ent'):
                    # (the entrance: solid either side of the passage, over it from its ceiling)
                    sE = F.ent['s']; hw = ENT['w'] / 2
                    ts2 = [HW + 7 * k for k in range(0, 18)]
                    for a_s, b_s, y0_ in ((s0, max(s0, sE - hw), 0.0), (max(s0, sE - hw), min(s1, sE + hw), ENT['h']), (min(s1, sE + hw), s1, 0.0)):
                        if b_s - a_s > 0.05:
                            for a, b in zip(ts2[:-1], ts2[1:]):        # (the ground floor's storey)
                                cell(a_s, b_s, sg * a, sg * b, LEV[1] - 0.1, y0_)
                            for a, b in zip(ts[:-1], ts[1:]):          # (behind the shops above)
                                cell(a_s, b_s, sg * a, sg * b, None, LEV[1] - 0.6)
                    continue
                for a, b in zip(ts[:-1], ts[1:]):
                    cell(s0, s1, sg * a, sg * b)
                if sg > 0:                       # (no shops on the + side's top level: solid behind the octagon wall)
                    cell(s0, s1, VW, te, TOP, LEV[3] - 0.3)
            continue
        for t0, t1 in list(zip(tb[:-1], tb[1:])):
            if t0 == -HW and t1 == HW and F.S0 - 1e-6 <= s0 and s1 <= F.S1 + 1e-6:
                continue
            cell(s0, s1, t0, t1)
    # B: a rotated grid along Dizengoff St
    d = nrm(sub(B_RAW[25], B_RAW[13])); nn = (-d[1], d[0]); c0 = B_RAW[13]
    for i in range(-2, 30):
        for j in range(-12, 12):
            c = [add(c0, add(mul(d, 6 * i), mul(nn, 6 * j))), add(c0, add(mul(d, 6 * (i + 1)), mul(nn, 6 * j))),
                 add(c0, add(mul(d, 6 * (i + 1)), mul(nn, 6 * (j + 1)))), add(c0, add(mul(d, 6 * i), mul(nn, 6 * (j + 1))))]
            P = clip_convex(Bb.G, c)
            if len(P) >= 3:
                emit(P, TOP)
    for o in (A, Bb):
        for q in o.pillars:
            emit(q, 5.0)
    for e in FOOT_X:
        q, h = e[0], e[1]; y0 = e[2] if len(e) > 2 else 0.0
        emit(outward_ring(q), h, 0.0 if y0 < LEV[0] + 0.05 else y0)
    return foot


def walk_data(A, F, foot):
    """the walkable slabs (levels), the people's graph (walk) and the shops' list: nodes on a grid on the ground
    floor and along each gallery, at each landing, at the flights' ends, at every shop's door and inside it; edges
    between near nodes on one floor where the way is clear (no footprint that blocks there, over a floor), and up
    and down each flight"""
    p = F.p; S0, S1 = F.S0, F.S1; sc = F.sc
    lev = []                                      # ((y, ring)): everything walkable, the ground floor too
    sl = list(np.arange(S0 + 0.3, S1 - 0.29, 3.0)) + [S1 - 0.3]
    band = lambda t0, t1: [p(s_, t0) for s_ in sl] + [p(s_, t1) for s_ in sl[::-1]]     # (the frame curves: sampled)
    lev.append((LEV[0], band(-HW, HW)))
    for k in (1, 2, 3):
        for sg in (-1, 1):
            if k == 3 and sg > 0:
                continue
            lev.append((LEV[k], band(sg * VW, sg * HW)))
    for sh in SHOPLIST:
        sg = sh['sg']
        lev.append((sh['L'], [p(sh['sa'] + 0.25, sg * (HW - 0.05)), p(sh['sb'] - 0.25, sg * (HW - 0.05)),
                             p(sh['sb'] - 0.25, sg * (HW + 0.3 + sh['D'])), p(sh['sa'] + 0.25, sg * (HW + 0.3 + sh['D']))]))
    lev += [(y, list(r)) for y, r in LEVELS]
    lev += [(LEV[0], list(r)) for r in getattr(F, 'ent_rings', [])]
    FP = [(np.array(f[0]), f[1], f[2]) for f in foot]
    bb = np.array([(q[:, 0].min(), q[:, 1].min(), q[:, 0].max(), q[:, 1].max()) for q, _, _ in FP])
    LB = [(y, r, (min(v[0] for v in r), min(v[1] for v in r), max(v[0] for v in r), max(v[1] for v in r))) for y, r in lev]
    def blocked(x, z, y, pad=0.25):
        sel = np.where((bb[:, 0] - pad <= x) & (bb[:, 2] + pad >= x) & (bb[:, 1] - pad <= z) & (bb[:, 3] + pad >= z))[0]
        for i in sel:
            q, h, y0 = FP[i]
            if y0 <= y + 0.5 and h > y + 0.3:
                P = [tuple(v) for v in q]
                if pip((x, z), P) or ring_dist((x, z), P) < pad:
                    return True
        return False
    def floor(x, z, y):
        return any(abs(yy - y) < 0.05 and b[0] <= x <= b[2] and b[1] <= z <= b[3] and pip((x, z), r) for yy, r, b in LB)
    def ok(x, z, y):
        return floor(x, z, y) and not blocked(x, z, y)
    nodes = []; kind = []; edges = set()
    def node(q, y, k_='n', force=False):
        if not force and not ok(q[0], q[1], y):
            return -1
        nodes.append([round(q[0], 2), round(y, 2), round(q[1], 2)]); kind.append(k_); return len(nodes) - 1
    def clear(i, j):
        a, b = nodes[i], nodes[j]; L = math.hypot(b[0] - a[0], b[2] - a[2]); n = max(2, int(L / 0.3))
        return all(ok(a[0] + (b[0] - a[0]) * u / n, a[2] + (b[2] - a[2]) * u / n, a[1]) for u in range(1, n))
    # the ground floor: a grid; the galleries: two lines a side
    for s_ in np.arange(S0 + 1.5, S1 - 1.0, 3.0):
        for t_ in (-9.0, -6.0, -3.0, 0.0, 3.0, 6.0, 9.0):
            node(p(s_, t_), LEV[0])
        for k in (1, 2, 3):
            for sg in (-1, 1):
                if k == 3 and sg > 0:
                    continue
                for t_ in (VW + 1.6, VW + 3.3):
                    node(p(s_, sg * t_), LEV[k])
    # the entrances: the main entrance's passage, gate 5's corridor, out to the sidewalk
    for q in getattr(F, 'ent_nodes', []):
        node(q, LEV[0], 'ent', force=True)
    # the landings, the balconies
    for y, r in LEVELS:
        c = centroid(outward_ring(r))
        node(c, y, 'landing')
        i = min(range(len(F.P)), key=lambda i: ln(sub(F.P[i], c)))
        t_c = dot(sub(c, F.P[i]), F.N[i]); sgn = 1 if t_c > 0 else -1
        for t_ in (VW + 0.2, VW + 1.6):                  # (where it meets the gallery)
            node(p(F.S[i], sgn * t_), y, 'landing')
    # the shops: door, just inside, by the counter
    for sh in SHOPLIST:
        sg = sh['sg']; sm = (sh['sa'] + sh['sb']) / 2; D = sh['D']
        dn = node(p(sm, sg * (HW + 0.3)), sh['L'], 'door', force=True)
        a = node(p(sm, sg * (HW + 1.3)), sh['L'], 'shop')
        b = node(p(sm + 0.6 * sg * 0, sg * (HW + 0.3 + D - 2.7)), sh['L'], 'shop') if D > 5 else -1
        if a >= 0:
            edges.add((dn, a))
            if b >= 0 and clear(a, b):
                edges.add((a, b))
        sh['door_node'] = dn
    # the flights' ends
    base_n = len(nodes)
    for r_ in RAMPS:
        a, b = r_['a'], r_['b']
        dx, dz = b[0] - a[0], b[2] - a[2]; L = math.hypot(dx, dz); ux, uz = dx / L, dz / L
        i = node((a[0] - ux * 0.7, a[2] - uz * 0.7), a[1], 'ramp', force=True)
        j = node((b[0] + ux * 0.7, b[2] + uz * 0.7), b[1], 'ramp', force=True)
        edges.add((i, j))
    # near nodes on one floor joined where the way is clear
    N = len(nodes); P_ = np.array(nodes)
    for i in range(N):
        for j in range(i + 1, N):
            if abs(P_[i, 1] - P_[j, 1]) > 0.05:
                continue
            dd = math.hypot(P_[i, 0] - P_[j, 0], P_[i, 2] - P_[j, 2])
            lim = 4.4 if (kind[i] in ('n',) and kind[j] in ('n',)) else (5.0 if 'ent' in (kind[i], kind[j]) else 7.5)
            if kind[i] == 'shop' or kind[j] == 'shop':
                continue
            if dd <= lim and clear(i, j):
                edges.add((i, j))
    # drop the nodes nobody reaches (islands smaller than 3)
    adj = {i: set() for i in range(N)}
    for i, j in edges:
        adj[i].add(j); adj[j].add(i)
    seen = {}; comp = 0
    for i in range(N):
        if i in seen:
            continue
        st = [i]; seen[i] = comp
        while st:
            u = st.pop()
            for v in adj[u]:
                if v not in seen:
                    seen[v] = comp; st.append(v)
        comp += 1
    sizes = {}
    for i, c in seen.items():
        sizes[c] = sizes.get(c, 0) + 1
    big = max(sizes, key=sizes.get)
    if '--walkdbg' in ARGS:          # (a plan of the graph for checking: --walkdbg FILE.json)
        for c in sorted(sizes, key=lambda c: -sizes[c])[:12]:
            mem = [i for i in seen if seen[i] == c]
            log('comp', sizes[c], sorted({nodes[i][1] for i in mem}), {k_: sum(1 for i in mem if kind[i] == k_) for k_ in set(kind[i] for i in mem)})
        json.dump(dict(nodes=nodes, kind=kind, edges=sorted(edges), foot=foot, lev=[(y, [list(v) for v in r]) for y, r in lev]), open(ARGS[ARGS.index('--walkdbg') + 1], 'w'))
    keep = [i for i in range(N) if seen[i] == big]
    remap = {i: k for k, i in enumerate(keep)}
    walk = {'nodes': [nodes[i] for i in keep], 'edges': sorted([remap[i], remap[j]] if remap[i] < remap[j] else [remap[j], remap[i]]
                                                                 for i, j in edges if i in remap and j in remap)}
    log('walk: %d nodes (%d dropped), %d edges, %d parts' % (len(keep), N - len(keep), len(walk['edges']), comp))
    lost = [sh['n'] for sh in SHOPLIST if sh['door_node'] not in remap]
    if lost:
        log('shops off the walk graph', lost)
    spots = [s_ for s_ in SPOTS if s_['kind'] == 'seat' or not blocked(s_['x'], s_['z'], s_['y'], 0.15)]
    log('spots %d of %d' % (len(spots), len(SPOTS)), {k: sum(1 for q in spots if q['kind'] == k) for k in ('window', 'seat', 'counter')})
    levels = [{'y': round(y, 2), 'ring': [[round(v[0], 2), round(v[1], 2)] for v in outward_ring(r)], 'holes': []} for y, r in lev if y > LEV[0] + 0.5]
    shops = [dict(n=sh['n'], type=sh['type'], name_he=SHOPS[sh['ti']][5], name_en=SHOPS[sh['ti']][6],
                  x=sh['c'][0], z=sh['c'][1], y=round(sh['L'], 2), level=sh['k'], depth=sh['D'], door=sh['door'], inside=sh['inside'])
             for sh in SHOPLIST]
    return levels, walk, spots, shops


# ---------------------------------------------------------------- the interior's light, baked
WARM = (1.0, 0.74, 0.47)        # (about 3000 K)
DAY = (1.0, 0.9, 0.76)          # (the skylight: warm daylight through the frosted vault)


def gauss1d(sig):
    r = max(1, int(3 * sig)); x = np.arange(-r, r + 1); k = np.exp(-x * x / (2 * sig * sig)); return k / k.sum()


def blur(a, sig):
    """separable Gaussian along both axes (edges clamped); a (H, W) or (H, W, C)"""
    k = gauss1d(sig); r = len(k) // 2
    for ax in (0, 1):
        pad = [(0, 0)] * a.ndim; pad[ax] = (r, r)
        p = np.pad(a, pad, mode='edge'); out = np.zeros_like(a)
        for i, w in enumerate(k):
            sl = [slice(None)] * a.ndim; sl[ax] = slice(i, i + a.shape[ax]); out += w * p[tuple(sl)]
        a = out
    return a


def masked_blur(a, m, sig):
    """normalised convolution: blur only among the baked texels (m), so islands don't take in the empty margin"""
    num = blur(a * m[..., None], sig); den = blur(m.astype(np.float32), sig)[..., None]
    return num / np.maximum(den, 1e-4)


def upsample(a, H, W):
    """bilinear resize of (h, w, C) to (H, W, C)"""
    h, w = a.shape[:2]
    ys = (np.arange(H) + 0.5) * h / H - 0.5; xs = (np.arange(W) + 0.5) * w / W - 0.5
    y0 = np.clip(np.floor(ys).astype(int), 0, h - 1); y1 = np.clip(y0 + 1, 0, h - 1); fy = np.clip(ys - y0, 0, 1)[:, None, None]
    x0 = np.clip(np.floor(xs).astype(int), 0, w - 1); x1 = np.clip(x0 + 1, 0, w - 1); fx = np.clip(xs - x0, 0, 1)[None, :, None]
    a0 = a[y0]; a1 = a[y1]
    return (a0[:, x0] * (1 - fx) + a0[:, x1] * fx) * (1 - fy) + (a1[:, x0] * (1 - fx) + a1[:, x1] * fx) * fy


def img_np(im):
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(h, w, 4)[::-1]


def new_float_img(name, size):
    im = bpy.data.images.new(name, size, size, alpha=True, float_buffer=True)
    im.colorspace_settings.name = 'Non-Color'; im.generated_color = (0, 0, 0, 0)
    return im


def separate(ob, pred, name):
    """move the faces where pred(face) (bmesh face, Blender coords) into a new object"""
    me2 = ob.data.copy(); ob2 = bpy.data.objects.new(name, me2); bpy.context.scene.collection.objects.link(ob2)
    for o, keep in ((ob, False), (ob2, True)):
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if pred(f) != keep], context='FACES')
        bm.to_mesh(o.data); bm.free()
    return ob2


def join(obs, name):
    obs = [o for o in obs if o is not None and len(o.data.polygons)]
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1:
        bpy.ops.object.join()
    ob = obs[0]; ob.name = name; ob.data.name = name
    return ob


def lightmap_uv(ob):
    """a second, unique UV layer 'bake' (the trim sheets' UVs tile): smart projection, islands at one scale, packed"""
    me = ob.data
    if 'UVMap' not in me.uv_layers:
        me.uv_layers.new(name='UVMap')
    me.uv_layers['UVMap'].active_render = True
    uv = me.uv_layers.new(name='bake'); me.uv_layers.active = uv
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin=0.004)
    bpy.ops.object.mode_set(mode='OBJECT')


def light_rig(F, ss):
    """the lights of the bake (Blender objects, removed afterwards): the skylight, the galleries' light strips, a
    light in every shop shining out onto the floor, the truss's spots and the pendants, a dim warm world"""
    p = F.p; S0, S1 = F.S0, F.S1; out = []
    def area(name, pos, rotz, sx, sy, energy, col, tilt=None):
        L = bpy.data.lights.new(name, 'AREA'); L.shape = 'RECTANGLE'; L.size = sx; L.size_y = sy; L.energy = energy; L.color = col
        o = bpy.data.objects.new(name, L); o.location = Vector(bw(*pos))
        o.rotation_euler = (0, 0, rotz) if tilt is None else tilt
        bpy.context.scene.collection.objects.link(o); out.append(o)
    def tang(s_):
        C_, T_, N_ = F.at(s_); return math.atan2(-T_[1], T_[0]), T_, N_
    # the skylight: one panel a bay, just under the vault, facing down
    for i in range(0, len(ss) - 2, 2):
        sm = (ss[i] + ss[i + 2]) / 2; rz, T_, N_ = tang(sm); c = p(sm, (-HW + VW) / 2)
        area('BK_sky', (c[0], 20.6, c[1]), rz, 5.6, HW + VW, 2600 * LIGHT_K['sky'], DAY)
    # the galleries' ceilings: a strip a 6 m bay a side, mid-depth (photos: white strips)
    for k in range(3):
        y = LEV[k + 1] - 0.62
        for i in range(0, len(ss) - 2, 2):
            sm = (ss[i] + ss[i + 2]) / 2; rz, T_, N_ = tang(sm)
            for sg in (-1, 1):
                c = p(sm, sg * (VW + 2.3))
                area('BK_strip', (c[0], y, c[1]), rz, 5.6, 0.3, 260 * LIGHT_K['strip'], WARM)
    # the shops: a panel over each display, shining out (the spill on the floor in front)
    for k, L_ in enumerate(LEV):
        for sg in (-1, 1):
            if k == 3 and sg > 0:
                continue
            for j in range(int(round((S1 - S0) / 6))):
                if k == 0 and sg == ENT['sg'] and j in ENT['slots']:
                    continue
                sm = S0 + 6 * j + 3; rz, T_, N_ = tang(sm)
                c = p(sm, sg * (HW + 0.45))
                o_ = (-N_[0] * sg, -N_[1] * sg)                       # (out of the shop, into the atrium)
                # (the light's -z along o_: rotate x by 90 then about z)
                yaw_ = math.atan2(-o_[1], o_[0])
                area('BK_shop', (c[0], L_ + 1.8, c[1]), 0, 5.4, 2.6, 900 * LIGHT_K['shop'], WARM,
                     tilt=(math.radians(90), 0, math.atan2(-o_[0], -o_[1])))
    # inside the shops: a ceiling panel each, facing down
    for sh in SHOPLIST:
        sm = (sh['sa'] + sh['sb']) / 2; rz, T_, N_ = tang(sm); D = sh['D']
        c = p(sm, sh['sg'] * (HW + 0.3 + D / 2))
        area('BK_shopin', (c[0], sh['L'] + DISP_H - 0.08, c[1]), rz, 4.8, D - 0.8, 45.0 * 4.8 * (D - 0.8) * LIGHT_K['shopin'], WARM)
    # the main entrance's passage
    if hasattr(F, 'ent'):
        e = F.ent; rz, T_, N_ = tang(e['s'])
        c = p(e['s'], e['sg'] * (HW + e['len'] / 2))
        area('BK_ent', (c[0], ENT['h'] - 0.08, c[1]), rz, ENT['w'] - 1.0, e['len'] - 1.0, 45.0 * (ENT['w'] - 1) * (e['len'] - 1), WARM)
    # the corridor to gate 5
    if hasattr(F, 'corr_c'):
        area('BK_corr', (F.corr_c[0], 4.9, F.corr_c[1]), 0, 4.0, 12.0, 900 * LIGHT_K['strip'], WARM)
    # point lights: the truss's spots, the pendants under the skylight
    for (x, y, z, e) in LIGHT_PTS:
        L = bpy.data.lights.new('BK_pt', 'POINT'); L.energy = e; L.color = WARM; L.shadow_soft_size = 0.1
        o = bpy.data.objects.new('BK_pt', L); o.location = Vector(bw(x, y, z)); bpy.context.scene.collection.objects.link(o); out.append(o)
    return out


LIGHT_K = {'sky': 0.7, 'strip': 1.0, 'shop': 0.9, 'shopin': 1.0}
LIGHT_PTS = []


def bake_interior(int_objs, F, ss):
    """the inside's light baked into its colours: three families (the floors; the walls, ceilings, shopfronts and
    props; the upper walls and the skylight), each a unique lightmap UV and one atlas. Albedo and emission at full
    size, the light (diffuse direct + indirect) and AO at half size, denoised, then colour = albedo x light + glow,
    tone-mapped. Returns {family: object}"""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 0; sc.cycles.transparent_max_bounces = 8
    w = bpy.data.worlds.new('BK_world'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.35, 0.3, 0.25, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.15
    w.light_settings.distance = 1.2
    # the lit materials glow in the bake (the shopfronts' displays and signs, the downlights and strips, the vault)
    for mn, st in (('dz_shops_Lit', 1.0), ('dz_interior_Lit', 3.0), ('dz_skylight', 2.5), ('kit_emit_warm', 0.0)):
        m = bpy.data.materials.get(mn)
        if m and m.use_nodes:
            b = m.node_tree.nodes.get('Principled BSDF')
            if b:
                if mn == 'kit_emit_warm':
                    b.inputs['Emission Color'].default_value = (1.0, 0.85, 0.6, 1); st = 6.0
                b.inputs['Emission Strength'].default_value = st
    ob = join(int_objs, 'BK_all')
    for p_ in ob.data.polygons:
        p_.use_smooth = True
    def is_floor(f):
        c = f.calc_center_median(); n = f.normal
        return n.z > 0.9 and any(abs(c.z - L) < 0.04 for L in LEV)
    def is_upper(f):
        return f.calc_center_median().z > LEV[3] + 3.45
    from mathutils.kdtree import KDTree
    kd = KDTree(len(F.P))
    for i, q in enumerate(F.P):
        kd.insert((q[0], q[1], 0.0), i)
    kd.balance()
    def is_shop(f):                 # (inside a shop: behind the vitrines' line)
        c = f.calc_center_median(); _, i, _ = kd.find((c.x, -c.y, 0.0))
        t = (c.x - F.P[i][0]) * F.N[i][0] + (-c.y - F.P[i][1]) * F.N[i][1]
        return abs(t) > HW + 0.31 and F.S0 - 0.5 <= F.S[i] <= F.S1 + 0.5 and c.z < LEV[3] + 3.4
    fam = {'shop': separate(ob, is_shop, 'BK_shop'), 'floor': separate(ob, is_floor, 'BK_floor'), 'upper': separate(ob, is_upper, 'BK_upper')}
    fam['int'] = ob; ob.name = 'BK_int'
    sizes = {'floor': 4096, 'int': 4096, 'upper': 2048, 'shop': 4096}
    if QUICK:
        sizes = {'floor': 1024, 'int': 2048, 'upper': 1024, 'shop': 2048}
    samples = 16 if QUICK else 96
    rig = light_rig(F, ss)
    res = {}
    for name, o in fam.items():
        area_ = sum(p_.area for p_ in o.data.polygons)
        N = sizes[name]; n = N // 2
        log('bake %s: %d faces, %.0f m2, %d px (%.1f cm a texel)' % (name, len(o.data.polygons), area_, N, 100 * math.sqrt(area_ * 1.35) / N))
        lightmap_uv(o)
        ims = {'alb': new_float_img('BK_alb', N), 'emit': new_float_img('BK_emit', N), 'light': new_float_img('BK_light', n), 'ao': new_float_img('BK_ao', n)}
        nodes = []
        for slot in o.material_slots:
            m = slot.material
            if not m.use_nodes:
                continue
            t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.name = 'BK_target'
            uvn = m.node_tree.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'bake'; m.node_tree.links.new(uvn.outputs[0], t.inputs[0])
            m.node_tree.nodes.active = t; nodes.append((m, t, uvn))
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        for key, typ, filt, smp, margin in (('alb', 'DIFFUSE', {'COLOR'}, 4, 8), ('emit', 'EMIT', set(), 4, 8),
                                            ('light', 'DIFFUSE', {'DIRECT', 'INDIRECT'}, samples, 6), ('ao', 'AO', set(), max(8, samples // 3), 6)):
            for m, t, uvn in nodes:
                t.image = ims[key]; m.node_tree.nodes.active = t
            sc.cycles.samples = smp
            kw = dict(type=typ, margin=margin, use_clear=True, target='IMAGE_TEXTURES')
            if filt:
                kw['pass_filter'] = filt
            bpy.ops.object.bake(**kw)
        for m, t, uvn in nodes:
            m.node_tree.nodes.remove(t); m.node_tree.nodes.remove(uvn)
        alb = img_np(ims['alb']); emit = img_np(ims['emit'])[..., :3]; li = img_np(ims['light']); ao = img_np(ims['ao'])
        mask = li[..., 3] > 0.5
        if mask.sum() < 100:
            mask = li[..., :3].sum(-1) > 1e-6
        lt = masked_blur(li[..., :3], mask, 1.2 if not QUICK else 1.6)
        fill = masked_blur(li[..., :3], mask, 6.0)
        lt = np.where(mask[..., None], lt, fill)
        aoc = masked_blur(ao[..., :1], mask, 1.0); aoc = np.where(mask[..., None], aoc, 1.0)
        res[name] = dict(ob=o, alb=alb, emit=emit, lt=upsample(lt, N, N), ao=upsample(aoc, N, N), N=N)
        for im in ims.values():
            bpy.data.images.remove(im)
    for o in rig:
        bpy.data.objects.remove(o)
    # one exposure for all: the floors' light (median) to a mid grey
    fl = res['floor']; m = fl['alb'][..., 3] > 0.5
    if m.sum() < 100:
        m = fl['alb'][..., :3].sum(-1) > 1e-6
    lum = (fl['lt'][..., 0] * 0.3 + fl['lt'][..., 1] * 0.55 + fl['lt'][..., 2] * 0.15)[m]
    E = 0.62 / max(1e-6, float(np.percentile(lum, 55)))
    log('bake exposure', E)
    out = {}
    for name, r_ in res.items():
        a = r_['alb'][..., :3]
        x = a * r_['lt'] * E * (0.55 + 0.45 * r_['ao']) + r_['emit'] * 0.9
        x = x * (1 + x / 4.0) / (1 + x)                           # (a soft shoulder: Reinhard, white at 2)
        x = np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.power(np.clip(x, 0.0031308, None), 1 / 2.4) - 0.055)
        img = save_img('dz_%s_Bake' % name, np.clip(x, 0, 1))
        mat = bpy.data.materials.new('dz_%s_Bake' % name); mat.use_nodes = True; nt = mat.node_tree
        b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
        nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.5
        mat.use_backface_culling = True
        o = r_['ob']; me = o.data
        me.uv_layers.remove(me.uv_layers['UVMap']); me.uv_layers['bake'].name = 'UVMap'
        me.materials.clear(); me.materials.append(mat)
        out[name] = o
    return out


def emission_swap(on):
    """the baked materials drawn unlit (as the game does) for renders; off puts the Principled back for export"""
    for m in bpy.data.materials:
        if m.name.endswith('_Bake') and m.use_nodes:
            nt = m.node_tree; out_ = nt.nodes['Material Output']
            if on:
                t = [n_ for n_ in nt.nodes if n_.type == 'TEX_IMAGE'][0]
                e = nt.nodes.new('ShaderNodeEmission'); e.name = 'R_emit'; nt.links.new(t.outputs['Color'], e.inputs['Color'])
                nt.links.new(e.outputs[0], out_.inputs['Surface'])
            else:
                e = nt.nodes.get('R_emit')
                if e:
                    nt.nodes.remove(e)
                nt.links.new(nt.nodes['Principled BSDF'].outputs[0], out_.inputs['Surface'])


def make_shopfar(F, keep):
    """the shops seen from far: each shop's inside rendered (baked colours, unlit) square through its vitrine
    into a tile of one atlas; a quad SHOPFAR_n at the vitrine shows it. keep: the objects seen in these renders"""
    sc = bpy.context.scene; tw, th, cols = 256, 146, 8
    hidden = [o for o in sc.objects if o not in keep and not o.hide_render]
    for o in hidden:
        o.hide_render = True
    emission_swap(True)
    w = bpy.data.worlds.new('SF_world'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0
    sc.render.resolution_x, sc.render.resolution_y = tw, th; sc.render.resolution_percentage = 100
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0.0; sc.view_settings.look = 'None'
    cam = bpy.data.objects.new('SF_cam', bpy.data.cameras.new('SF_cam')); sc.collection.objects.link(cam); sc.camera = cam
    dcam = 7.0
    cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24.0
    cam.data.lens = 12.0 / (DISP_H / 2 / dcam); cam.data.clip_start = dcam - 0.03; cam.data.clip_end = 40
    atlas = np.zeros((2048, 2048, 3), np.float32)
    hw = DISP_H / 2 * tw / th
    B = MB(); quads = []
    for sh in SHOPLIST:
        n = sh['n']; sg = sh['sg']; sm = (sh['sa'] + sh['sb']) / 2; L_ = sh['L']
        C_, T_, N_ = F.at(sm); f = (N_[0] * sg, N_[1] * sg)
        q = F.p(sm, sg * (HW + 0.33))
        pos = (q[0] - f[0] * dcam, L_ + DISP_H / 2, q[1] - f[1] * dcam)
        cam.location = Vector(bw(*pos))
        cam.rotation_euler = (Vector(bw(q[0], L_ + DISP_H / 2, q[1])) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        path = os.path.join(TMP, 'sf_%d.png' % n); sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(path); a = np.array(im.pixels[:], np.float32).reshape(th, tw, 4)[::-1, :, :3]
        bpy.data.images.remove(im)
        cx, cy = (n % cols) * tw, (n // cols) * th
        atlas[cy:cy + th, cx:cx + tw] = a
        # the quad: the shop's width (5.5 m) of the tile's 2 hw, its full height
        u0 = (cx + tw * (0.5 - 2.75 / (2 * hw))) / 2048; u1 = (cx + tw * (0.5 + 2.75 / (2 * hw))) / 2048
        v1 = 1 - cy / 2048; v0 = 1 - (cy + th) / 2048
        pa, pb = F.p(sh['sa'] + 0.25, sg * (HW + 0.35)), F.p(sh['sb'] - 0.25, sg * (HW + 0.35))
        r_ = (-f[1], f[0])
        if (pb[0] - pa[0]) * r_[0] + (pb[1] - pa[1]) * r_[1] < 0:        # (pa on the viewer's left)
            pa, pb = pb, pa
        quads.append((n, [(pa[0], L_ + 0.01, pa[1]), (pb[0], L_ + 0.01, pb[1]), (pb[0], L_ + DISP_H - 0.01, pb[1]), (pa[0], L_ + DISP_H - 0.01, pa[1])],
                      [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (-f[0], 0, -f[1])))
    sc.render.use_persistent_data = False
    bpy.data.objects.remove(cam)
    emission_swap(False)
    for o in hidden:
        o.hide_render = False
    MAT['shopfar'] = tex_mat('dz_shopfar_Bake', save_img('dz_shopfar_Bake', np.clip(atlas, 0, 1)), 0.6)
    obs = []
    for n, pts, uvs, want in quads:
        b = MB(); b.add('shopfar', pts, uvs, want)
        o = b.build('SFB_')[0]; o.name = 'SHOPFAR_%d' % n; o.data.name = o.name
        obs.append(o)
    log('shop far quads', len(obs))
    if RENDERS:
        os.makedirs(RENDERS, exist_ok=True)
        for nm in ('dz_shopfar_Bake', 'dz_shopin_Bake'):
            shutil.copy(os.path.join(TMP, nm + '.jpg'), os.path.join(RENDERS, nm + '.jpg'))
    return obs


def zone_split(ob, part, F, out):
    """cut a baked (or glass) object into zones by face centre: the building (A), the level, 28 m along the atrium;
    named DZ_<part>_A<level>_<k>"""
    from mathutils.kdtree import KDTree
    kd = KDTree(len(F.P))
    for i, q in enumerate(F.P):
        kd.insert((q[0], q[1], 0.0), i)
    kd.balance()
    def key(f):
        c = f.calc_center_median(); y = c.z
        down = f.normal.z < -0.5
        lv = 0
        for k in (1, 2, 3):
            if y >= LEV[k] + (0.05 if down else -0.05):
                lv = k
        _, i, _ = kd.find((c.x, -c.y, 0.0))
        ch = int(min(3, max(0, (F.S[i] - F.S0) // 28)))
        return (lv, ch)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    keys = sorted({key(f) for f in bm.faces}); bm.free()
    for kk in keys:
        o2 = separate(ob, lambda f, kk=kk: key(f) == kk, 'DZ_%s_A%d_%d' % (part, kk[0], kk[1]))
        o2.data.name = o2.name
        out.append(o2)
    bpy.data.objects.remove(ob)


# ---------------------------------------------------------------- views and renders
EXT_VIEWS = [
    ('u01', (129.5, 1.6, 271.9), (90.0, 7.5, 244.0), 56),
    ('u12', (131.0, 1.6, 275.0), (90.0, 8.0, 246.0), 60),
    ('u11', (155.9, 1.6, 300.5), (135.0, 4.5, 280.0), 58),
    ('u14', (134.95, 1.6, 320.5), (153.0, 2.8, 339.0), 60),
    ('u15', (146.5, 1.6, 331.0), (152.5, 2.6, 340.5), 62),
    ('u10', (161.5, 1.6, 305.0), (140.0, 4.5, 285.0), 58),
    ('u13', (160.0, 1.6, 304.5), (138.0, 6.5, 284.0), 56),
    ('u09', (75.0, 1.6, 214.0), (84.0, 3.0, 204.0), 60),
]


def interior_views(F):
    p = F.p; sc = F.sc; S0, S1 = F.S0, F.S1
    def V(name, s, t, y, s2, t2, y2, fov=62):
        a = p(s, t); b = p(s2, t2)
        return (name, (round(a[0], 2), y, round(a[1], 2)), (round(b[0], 2), y2, round(b[1], 2)), fov)
    return [
        V('u02', sc - 16, -8.0, 1.6, sc + 2, 1.0, 5.5),
        V('u03', sc + 18, -8.6, LEV[1] + 1.6, sc - 6, -1.0, LEV[1] + 2.0),
        V('u04', sc + 58, 7.2, LEV[2] + 1.6, sc + 34, 3.0, LEV[2] + 1.0),
        V('u05', sc + 26, -7.0, LEV[2] + 1.6, sc + 40, 3.0, 24.0),
        V('u06', sc + 14, 8.4, LEV[2] + 1.6, sc - 2, -1.0, LEV[2] - 1.5),
        V('u07', sc + 6, -6.2, LEV[3] + 1.6, S1 - 6, 6.0, LEV[3] + 0.5),
        V('u08', sc + 56, 2.5, 1.6, sc + 28, 7.0, 3.5),
        V('u16', sc + 14, -7.0, LEV[2] + 1.7, sc + 15, 1.0, 0.0, 66),
    ] + shop_views(F)


def shop_views(F):
    """inside three shops (a cafe or food on the ground floor, clothes/books/shoes on level 1, any on level 2), from
    beside the door looking in; and one from the gallery into a shop's door"""
    out = []
    for nm, k, want in (('in1', 0, ('cafe', 'food')), ('in2', 1, ('clothes', 'books', 'shoes', 'sport')), ('in3', 2, ('electronics', 'jewel', 'toys', 'cosmetics'))):
        c = [sh for sh in SHOPLIST if sh['k'] == k and sh['type'] in want] or [sh for sh in SHOPLIST if sh['k'] == k]
        c.sort(key=lambda sh: -sh['D']); sh = c[0]
        sg = sh['sg']; sm = (sh['sa'] + sh['sb']) / 2; D = sh['D']; L_ = sh['L']
        a = F.p(sm - 0.6, sg * (HW - 0.1)); b = F.p(sm + 1.3, sg * (HW + 0.3 + D - 0.3))
        out.append((nm, (round(a[0], 2), L_ + 1.6, round(a[1], 2)), (round(b[0], 2), L_ + 1.0, round(b[1], 2)), 74))
    sh = [sh for sh in SHOPLIST if sh['k'] == 1][5]
    sg = sh['sg']; sm = (sh['sa'] + sh['sb']) / 2
    a = F.p(sm - 5.0, sg * (VW + 1.4)); b = F.p(sm + 1.0, sg * (HW + 3.0))
    out.append(('in4', (round(a[0], 2), sh['L'] + 1.6, round(a[1], 2)), (round(b[0], 2), sh['L'] + 1.4, round(b[1], 2)), 66))
    if hasattr(F, 'ent'):          # (the main entrance seen from the atrium; gate 5's corridor from the atrium's end)
        e = F.ent
        a = F.p(e['s'] - 7.0, -1.5 * e['sg']); b = F.p(e['s'], e['sg'] * (HW + 4.0))
        out.append(('ent1', (round(a[0], 2), 1.6, round(a[1], 2)), (round(b[0], 2), 2.0, round(b[1], 2)), 64))
        a = F.p(F.S1 - 2.5, 2.0); b = F.corr_c
        out.append(('ent3', (round(a[0], 2), 1.6, round(a[1], 2)), (round(b[0], 2), 1.8, round(b[1], 2)), 64))
    return out


def setup_render(night=False):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 12
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    sc.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new('R_world'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.65, 0.88, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    sun = bpy.data.objects.new('R_sun', bpy.data.lights.new('R_sun', 'SUN')); sun.data.energy = 4.0
    sun.data.angle = math.radians(1.0)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-120)); sc.collection.objects.link(sun)
    g = bpy.data.meshes.new('R_ground'); g.from_pydata([(-400, -800, -0.01), (700, -800, -0.01), (700, 200, -0.01), (-400, 200, -0.01)], [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new('R_asphalt'); gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.09, 0.09, 0.09, 1)
    g.materials.append(gm); go = bpy.data.objects.new('R_ground', g); sc.collection.objects.link(go)
    for m in bpy.data.materials:
        if m.name.startswith('dz_') and m.use_nodes and 'Lit' in m.name:
            b = m.node_tree.nodes['Principled BSDF']
            b.inputs['Emission Strength'].default_value = {'dz_facade_Lit': 0.0, 'dz_interior_Lit': 1.2, 'dz_shops_Lit': 0.7}.get(m.name, 1.0)


def atrium_lights(F):
    sc = bpy.context.scene
    for s in np.arange(F.S0 + 5, F.S1, 12):
        p = F.p(s, 0)
        L = bpy.data.lights.new('R_al', 'AREA'); L.energy = 2200; L.color = (1.0, 0.86, 0.68); L.shape = 'RECTANGLE'; L.size = 10; L.size_y = 5
        o = bpy.data.objects.new('R_al', L); o.location = bw(p[0], 19.5, p[1]); sc.collection.objects.link(o)
        for t in (-8.8, 8.8):
            for k in (0, 1, 2):
                q = F.p(s, t)
                L = bpy.data.lights.new('R_gl', 'AREA'); L.energy = 200; L.color = (1.0, 0.82, 0.6); L.size = 4
                o = bpy.data.objects.new('R_gl', L); o.location = bw(q[0], LEV[k + 1] - 0.7, q[1]); sc.collection.objects.link(o)


def render_view(name, pos, tgt, fov, exposure=0.0):
    sc = bpy.context.scene
    cam = bpy.data.objects.new('R_cam', bpy.data.cameras.new('R_cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24.0
    cam.data.lens = 12.0 / math.tan(math.radians(fov) / 2); cam.data.clip_start = 0.1; cam.data.clip_end = 3000
    cam.location = Vector(bw(*pos))
    cam.rotation_euler = (Vector(bw(*tgt)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.view_settings.exposure = exposure
    sc.render.filepath = os.path.join(RENDERS, name + '.png'); sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    log('rendered', name)


def tris(o):
    o.data.calc_loop_triangles(); return len(o.data.loop_triangles)


# ---------------------------------------------------------------- main
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    make_materials()
    SHEET.update({'fac': FAC, 'int': INT, 'shop': SHP})
    A = make_building(A_RAW, list(range(12, 28)) + [0, 1], 'A')
    Bb = make_building(B_RAW, list(range(13, 30)) + [0, 1], 'B')
    A.openings = []; Bb.openings = []
    F = make_frame(A)
    mode(True)
    ss = build_atrium(A, F)
    mode(False)
    gate = corridor_and_gate(A, F)
    # the gate's opening on A's ground ring: G = [cout0] + cin + ...; cin's arclength starts after the end wall
    e0 = ln(sub(A.cin[0], A.G[0]))
    A.openings.append((e0 + A.gate[0], e0 + A.gate[1], 'gate'))
    build_entrance(A, F)
    e = F.ent; pos = add(add(e['Ec'], mul(e['out'], 4.0 + ARC_D + 3.0)), mul(e['d'], 5.0))
    EXT_VIEWS.append(('ent2', (round(pos[0], 2), 1.6, round(pos[1], 2)), (round(e['Ec'][0], 2), 2.6, round(e['Ec'][1], 2)), 62))
    ramp_portal(A, lerp(A_RAW[5], A_RAW[6], 0.5))
    ramp_portal(Bb, lerp(B_RAW[12], B_RAW[11], 0.3))
    for o, k in ((A, 'A'), (Bb, 'B')):
        build_arcade(o, k)
        build_exterior(o, k)
    build_A_top(A)
    hole = [F.p(s, -HW) for s in ss] + [F.p(s, VW) for s in ss[::-1]]
    RA = build_roof(A, [hole])
    RB = build_roof(Bb, [])
    T = build_tower()
    nc = roof_cars_and_poles(RA, [hole], [outward_ring(TW_RAW)], 1) + roof_cars_and_poles(RB, [], [], 2)
    roof_pavilion(Bb, 11, 12) if False else roof_pavilion(Bb, 12, 13)
    lamp_arms(Bb, 21.2, 9.0)
    lamp_arms(A, 18.2, 12.0)
    build_bridge(BR1, 4.2, A, Bb); build_bridge(BR2, 5.3, A, Bb)
    mode(True)
    sc_ = atrium_fit_out(A, F, ss)
    atrium_details(A, F, ss)
    mode(False)
    # gate 3 (B's south tip, photos: a round sign by the rounded corner shop)
    Sc = cum(Bb.cin); p3, i3 = at_len(Bb.cin, Sc, 10.0); d3 = nrm(sub(Bb.cin[i3], Bb.cin[i3 - 1])); o3 = (-d3[1], d3[0])
    PR.cyl('ext', (p3[0] + o3[0] * 0.02, 3.9, p3[1] + o3[1] * 0.02), 0.5, 0.04, 'paint_maroon', axis=o3, segs=32)
    decal((p3[0] + o3[0] * 0.06, 3.9, p3[1] + o3[1] * 0.06), d3, o3, 0.66, 0.66, 'gate3')
    log('roof cars', nc)
    # u15: in front of gate 5, the rounded corner beside it (photos)
    for side in (1,):
        pos = add(add(A.gc, mul(A.gout, 9.5)), mul(A.gd, -3.5 * side)); tg = add(add(A.gc, mul(A.gd, 1.5 * side)), mul(A.gout, 1.0))
        EXT_VIEWS[[v[0] for v in EXT_VIEWS].index('u15')] = ('u15', (round(pos[0], 2), 1.6, round(pos[1], 2)), (round(tg[0], 2), 2.6, round(tg[1], 2)), 62)
    log('gate', A.gc, A.gout, A.gd)
    objs = MX.build('DZ_')
    iobjs = MI.build('DZI_')
    iprops = PRI.done()
    protos = build_inst_protos()
    props = [b for b in PRX.done()]
    for p in props:
        p['texel'] = 1.0
    alltris = sum(tris(o) for o in objs + props + iobjs + iprops + protos + SHOPIN_OBJS)
    log('shop fit-outs', len(SHOPIN_OBJS), sum(tris(o) for o in SHOPIN_OBJS))
    log('triangles', alltris, {o.name: tris(o) for o in objs + props + iobjs + iprops + protos})
    log('instances', {k: len(v) for k, v in INST.items()})
    # the footprints, the views
    foot = footprints(A, Bb, F)
    levels, walk, spots, shops = walk_data(A, F, foot)
    dz = {'attribution': '© OpenStreetMap contributors (ODbL)', 'hide': HIDE, 'foot': [f[0] for f in foot],
          'h': [f[1] for f in foot], 'y0': [f[2] for f in foot], 'gate': [round(gate[0], 2), round(gate[1], 2)],
          'atrium': [round(F.p((F.S0 + F.S1) / 2, -2.0)[0], 2), LEV[0], round(F.p((F.S0 + F.S1) / 2, -2.0)[1], 2)], 'inst': INST,
          'levels': levels, 'ramps': RAMPS, 'shops': shops, 'walk': walk, 'spots': spots,
          'entrances': ENTRANCES}
    os.makedirs(os.path.join(OUT, 'tlv'), exist_ok=True)
    json.dump(dz, open(os.path.join(OUT, 'tlv', 'dz.json.txt'), 'w'), separators=(',', ':'))
    log('footprints', len(foot))
    views = [{'name': n, 'photo': n + '.png', 'pos': list(p), 'target': list(t), 'fov': f} for n, p, t, f in EXT_VIEWS + interior_views(F)]
    json.dump(views, open(os.path.join(ROOT, 'tools', 'tlv', 'dz_views.json'), 'w'), indent=1)
    json.dump({'atrium': [F.S0, F.S1], 'core': F.sc, 'frame': [[round(v, 2) for v in F.p(s, 0)] for s in range(int(F.S0), int(F.S1) + 1, 3)]},
              open(os.path.join(TMP, 'frame.json'), 'w'))
    if not NOBAKE:
        K.bake_and_export(props, os.path.join(TMP, 'props.glb'), size=SIZE, name='DizengoffProps', samples=24)
        mat = bpy.data.materials['DizengoffProps']
        for n_ in mat.node_tree.nodes:
            if n_.type == 'TEX_IMAGE' and n_.image is not None:
                im = n_.image; cs = im.colorspace_settings.name
                path = os.path.join(TMP, im.name + '.jpg'); im.filepath_raw = path; im.file_format = 'JPEG'
                im.save(filepath=path, quality=88)
                ni = bpy.data.images.load(path); ni.colorspace_settings.name = cs; n_.image = ni
        # the props share the one baked material: join them into one mesh (one draw call)
        bpy.ops.object.select_all(action='DESELECT')
        for o in props:
            o.select_set(True)
        bpy.context.view_layer.objects.active = props[0]
        bpy.ops.object.join()
        props = [props[0]]; props[0].name = 'DZ_props'; props[0].data.name = 'DZ_props'
        # the inside: its light baked, cut into zones; its glass in zones too
        gl = [o for o in iobjs if o.name == 'DZI_glass']
        # the signs, LED screens and posters: not baked (kept sharp), drawn unlit from their own sheet
        sg_ = [o for o in iobjs if o.name == 'DZI_shop']
        fam = bake_interior([o for o in iobjs if o.name not in ('DZI_glass', 'DZI_shop')] + iprops, F, ss)
        for o in sg_:
            m = bpy.data.materials.new('dz_signs_Bake'); m.use_nodes = True; nt = m.node_tree
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images['dz_shops']
            nt.links.new(t.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color']); m.use_backface_culling = True
            o.data.materials.clear(); o.data.materials.append(m); o.name = 'DZ_signs'; o.data.name = 'DZ_signs'
        zones = []
        for nm_, o in fam.items():
            zone_split(o, nm_, F, zones)
        far = make_shopfar(F, [o for o in zones] + SHOPIN_OBJS + sg_)
        for o in gl:
            zone_split(o, 'glass', F, zones)
        iobjs = zones; iprops = []
        zones += SHOPIN_OBJS + far + sg_
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs + props + zones + protos:
            o.select_set(True)
        path = os.path.join(OUT, 'dizengoff.glb')
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_extras=True, export_yup=True,
                                  export_apply=True, export_materials='EXPORT', export_animations=False,
                                  export_image_format='AUTO', export_draco_mesh_compression_enable=False)
        allo = objs + props + zones + protos
        rep = {o.name: dict(triangles=tris(o), material=o.data.materials[0].name) for o in allo}
        rep['_total'] = dict(triangles=sum(tris(o) for o in allo), materials=len({o.data.materials[0].name for o in allo}), meshes=len(allo),
                             bytes=os.path.getsize(path), footprints=len(foot))
        json.dump(rep, open(os.path.join(OUT, 'dizengoff_report.json'), 'w'), indent=1)
        log('wrote', path, os.path.getsize(path))
    if RENDERS:
        os.makedirs(RENDERS, exist_ok=True)
        setup_render()
        for kind, L in INST.items():
            pr_ = bpy.data.objects.get('INST_' + kind)
            if pr_ is None:
                continue
            for x, y, z, a, sc_i in L:
                o = bpy.data.objects.new('R_inst', pr_.data); o.location = Vector(bw(x, y, z))
                o.rotation_euler = (0, 0, a); o.scale = (sc_i, sc_i, sc_i); bpy.context.scene.collection.objects.link(o)
        if NOBAKE:
            atrium_lights(F)
        else:
            emission_swap(True)            # (the baked materials drawn unlit, as the game does)
            for o in bpy.data.objects:
                if o.name.startswith('SHOPFAR_'):
                    o.hide_render = True     # (the near view: the fit-outs, as in the game within 35 m)
        for n, p, t, f in EXT_VIEWS + interior_views(F):
            if ONLY and n not in ONLY:
                continue
            ext_ = n in dict((v[0], 1) for v in EXT_VIEWS)
            bpy.context.scene.view_settings.view_transform = 'AgX' if (ext_ or NOBAKE) else 'Standard'
            render_view(n, p, t, f, exposure=0.0 if (ext_ or not NOBAKE) else 0.1)
        bpy.context.scene.view_settings.view_transform = 'AgX'
        if not ONLY or 'aerial' in ONLY:
            render_view('aerial_0', (300.0, 190.0, 470.0), (85.0, 5.0, 280.0), 40)
            render_view('aerial_1', (-60.0, 170.0, 110.0), (95.0, 5.0, 270.0), 42)
            render_view('aerial_top', (85.0, 520.0, 286.0), (85.0, 0.0, 285.0), 40)
    shutil.rmtree(TMP, ignore_errors=True)


main()

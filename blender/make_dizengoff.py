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
SIZE = 2048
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
                                ('grey', 2.0)])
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
    c[np.abs(Y - 0.3) < 0.02] *= 0.8; c[Y < 0.05] *= 0.75; S.put('fascia', c)
    X, Y = S.grid('ceiling'); c = concrete(X, Y, '#e6d8bd', 130, 0.05)
    c[((X % 0.6) < 0.015) | ((Y % 0.6) < 0.015)] *= 0.85
    d = np.hypot((X % 1.8) - 0.9, (Y % 1.8) - 0.9)
    c = np.where((d < 0.07)[..., None], C('#fffbef'), c); c = np.where(((d >= 0.07) & (d < 0.1))[..., None], c * 0.7, c)
    lit = np.where((d < 0.075)[..., None], C('#fff2d8'), 0) + np.where((d < 0.35)[..., None], (C('#ffe6c0') * 0.08), 0)
    S.put('ceiling', c, lit)
    X, Y = S.grid('darkceil'); c = concrete(X, Y, '#1e1d1d', 140, 0.15)
    c[((X % 1.0) < 0.01) | ((Y % 1.0) < 0.01)] *= 1.6
    d = np.hypot((X % 2.0) - 1.0, (Y % 2.0) - 1.0)
    c = np.where((d < 0.07)[..., None], C('#fff6e4'), c)
    lit = np.where((d < 0.075)[..., None], C('#fff0d4'), 0)
    S.put('darkceil', c, lit)
    X, Y = S.grid('red'); c = C('#b3261e')[None, None] * (1 + 0.08 * (fbm(*X.shape, 4, 12, 2, 150) - 0.5) + 0.05 * (vnoise(*X.shape, 6, 120, 151) - 0.5))[..., None]
    S.put('red', c)
    X, Y = S.grid('beam'); c = concrete(X, Y, '#d5c9b1', 160, 0.04); c[Y < 0.08] *= 0.85; c[Y > 0.92] *= 0.9; S.put('beam', c)
    X, Y = S.grid('tiles'); ix, iy = np.floor(X / 0.6).astype(int), np.floor(Y / 0.6).astype(int)
    sh = r.uniform(-0.05, 0.05, (16, 16)).astype(np.float32)
    c = C('#dcc9a8')[None, None] * (1 + sh[iy % 16, ix % 16] + 0.06 * (fbm(*X.shape, 8, 30, 2, 170) - 0.5))[..., None]
    c[((X % 0.6) < 0.01) | ((Y % 0.6) < 0.01)] *= 0.85
    S.put('tiles', c)
    X, Y = S.grid('white'); S.put('white', concrete(X, Y, '#efede8', 180, 0.03))
    X, Y = S.grid('shopbase'); c = concrete(X, Y, '#2f3032', 190, 0.1); c[Y > 0.9] *= 1.4; S.put('shopbase', c)
    X, Y = S.grid('grey'); S.put('grey', concrete(X, Y, '#8e9091', 200, 0.06))
    return S


WORDS = ['אופנה', 'קפה', 'ספרים', 'נעליים', 'תכשיטים', 'בשמים', 'משקפיים', 'צעצועים', 'מתנות', 'שעונים', 'תיקים', 'ספורט']


def make_shops():
    """shopfronts, 6 m a shop, 3 shops a row (18 m tiles along the wall), 3 rows; signs on top (generic words or
    abstract glyph marks); the decals (gate, parking, clearance, floor signs) in the top strip"""
    S = Sheet(2048, 2048, 18.0, [('decals', 4.8), ('row0', 4.4), ('row1', 4.4), ('row2', 4.4)])
    r = np.random.default_rng(9)
    kinds = ['clothes', 'shelves', 'cafe', 'jewel', 'shoes', 'books', 'clothes', 'phones', 'shelves']
    walls = ['#d6cdbf', '#cdb7ae', '#b99f7f', '#2d2b2b', '#cbc5bb', '#a98f6c', '#bcc7cd', '#d3cfc7', '#c4b6a3']
    signs = [('#151515', '#f4f4f4'), ('#f2efe8', '#b0262a'), ('#1f4b3c', '#f2e9d0'), ('#151515', '#e7c46a'),
             ('#f4f4f4', '#202020'), ('#7a1f2b', '#f6f0e6'), ('#24324a', '#f2f2f2'), ('#f2efe8', '#1d6fa5'),
             ('#151515', '#7fe0a0')]
    cloth = [C(h) for h in ('#1d1d1f', '#e9e4da', '#8a6f55', '#3c5a7a', '#b23b3b', '#d8c3a0', '#5b6b47', '#c97b9a', '#6d6d72')]
    goods = [C(h) for h in ('#d94f3d', '#e8b83a', '#3a7dc4', '#47a06a', '#f2f2f2', '#8a5ab0', '#e07f2f', '#2b2b2b')]
    rowsall = []
    for row in range(3):
        X, Y = S.grid('row%d' % row)
        col = np.zeros(X.shape + (3,), np.float32)
        for m in range(3):
            i = row * 3 + m; kind = kinds[i]
            sel = (X >= 6 * m) & (X < 6 * m + 6)
            x = X - 6 * m
            c = np.ones(X.shape + (3,), np.float32) * C(walls[i])
            c *= (1 - 0.25 * np.clip((Y - 2.2) / 1.2, 0, 1) * 0)[..., None]
            fl = Y < 0.55
            c = np.where(fl[..., None], C('#cfc6b8') * (0.8 + 0.4 * (Y / 0.55))[..., None], c)
            ceil = (Y > 3.0) & (Y < 3.45)
            c = np.where(ceil[..., None], C('#f3efe6'), c)
            sp = ceil & (np.hypot((x % 0.75) - 0.375, (Y - 3.2) * 2.0) < 0.06)
            c = np.where(sp[..., None], C('#ffffff'), c)
            if kind == 'clothes':
                k = np.floor((x - 0.3) / 0.085).astype(int)
                hang = (x > 0.3) & (x < 5.7) & (Y > 1.15) & (Y < 2.0) & (((x - 0.3) % 0.085) < 0.072)
                hh = r.uniform(1.15, 1.45, 80)
                hang &= Y > hh[np.clip(k, 0, 79)]
                cc = np.array(cloth)[r.integers(0, len(cloth), 80)] * 0.85
                c = np.where(hang[..., None], cc[np.clip(k, 0, 79)], c)
                c = np.where(((Y > 1.98) & (Y < 2.03) & (x > 0.2) & (x < 5.8))[..., None], C('#9b9b9b'), c)
                man = (np.hypot(x - 4.9, (Y - 1.9) * 0.6) < 0.16) | ((np.abs(x - 4.9) < 0.18) & (Y > 0.6) & (Y < 1.75))
                c = np.where(man[..., None], C('#efe9df'), c)
            elif kind in ('shelves', 'books', 'shoes', 'phones'):
                for s_ in range(5):
                    y0 = 0.55 + 0.42 * s_
                    c = np.where(((Y > y0 - 0.03) & (Y < y0) & (x > 0.3) & (x < 5.7))[..., None], C('#bfae92'), c)
                    w_ = {'books': 0.05, 'shoes': 0.28, 'phones': 0.18}.get(kind, 0.16)
                    k = np.floor((x - 0.3) / w_).astype(int); kk = np.clip(k, 0, 199)
                    hh = r.uniform(0.12, 0.34, 200) if kind != 'shoes' else r.uniform(0.08, 0.13, 200)
                    cc = np.array(goods)[r.integers(0, len(goods), 200)]
                    if kind == 'shoes':
                        cc = np.array([C('#2a2a2a'), C('#e8e4dc'), C('#7a5236'), C('#c23b3b')])[r.integers(0, 4, 200)]
                    cc = cc * 0.6 + C(walls[i]) * 0.25
                    it = (x > 0.3) & (x < 5.7) & (Y > y0) & (Y < y0 + hh[kk]) & (((x - 0.3) % w_) < w_ * 0.92)
                    c = np.where(it[..., None], cc[kk], c)
            elif kind == 'cafe':
                c = np.where(((Y < 1.05) & (x > 0.4) & (x < 4.4))[..., None], C('#5b3a26'), c)
                c = np.where(((Y > 1.0) & (Y < 1.08) & (x > 0.4) & (x < 4.4))[..., None], C('#c9b9a0'), c)
                for lx_ in (1.0, 2.2, 3.4):
                    c = np.where((np.hypot(x - lx_, Y - 2.55) < 0.13)[..., None], C('#ffe3a0'), c)
                    c = np.where(((np.abs(x - lx_) < 0.01) & (Y > 2.6) & (Y < 3.0))[..., None], C('#2b2b2b'), c)
                mb = (x > 4.6) & (x < 5.8) & (Y > 1.9) & (Y < 2.8)
                c = np.where(mb[..., None], C('#222322'), c)
                c = np.where((mb & ((Y % 0.12) < 0.025) & (x > 4.7) & (x < 5.6))[..., None], C('#d8d2c2'), c)
            elif kind == 'jewel':
                c = np.where(((Y < 1.0) & (x > 0.3) & (x < 5.7))[..., None], C('#d7e2e6'), c)
                sp2 = (Y > 0.7) & (Y < 0.95) & (vnoise(*X.shape, 30, 900, 300 + i) > 0.8)
                c = np.where((sp2 & (x > 0.3) & (x < 5.7))[..., None], C('#fff1b8'), c)
                c = np.where(((Y > 1.6) & (Y < 2.6) & (((x % 1.2) > 0.2) & ((x % 1.2) < 1.0)))[..., None], C('#57483a'), c)
            # glass and frames (a darker, deeper look: the interior falls off toward the top and the sides)
            c = c * (0.62 + 0.3 * np.exp(-((Y - 1.4) / 1.6) ** 2))[..., None] * (0.85 + 0.15 * np.sin(np.pi * x / 6))[..., None]
            c = c * 0.9 + 0.1 * C('#cfe0ea')[None, None] * (Y / 3.6)[..., None]
            fr = (Y < 0.12) | ((Y > 3.45) & (Y < 3.6)) | (np.abs(x - 0.03) < 0.035) | (np.abs(x - 5.97) < 0.035) | (np.abs(x - 2.0) < 0.025) | (np.abs(x - 4.0) < 0.025)
            c = np.where(fr[..., None], C('#2a2b2d'), c)
            # the sign band
            bg, fg = signs[i]
            sb = Y >= 3.6
            c = np.where(sb[..., None], C(bg) * (1 + 0.03 * (vnoise(*X.shape, 4, 60, 400 + i) - 0.5))[..., None], c)
            c = np.where((sb & ((Y > 4.36) | (Y < 3.63)))[..., None], C(bg) * 0.7, c)
            col = np.where(sel[..., None], c, col)
        # the words, pasted into the sign bands (pixels)
        r0, n, h = S.rows['row%d' % row]
        pxm = S.W / 18.0
        for m in range(3):
            i = row * 3 + m; bg, fg = signs[i]
            tx0 = int((6 * m + 0.9) * pxm); tw = int(4.2 * pxm)
            ty0 = int((4.4 - 4.3) / 4.4 * n); th = int(0.6 / 4.4 * n)
            if i in (2, 6):        # (two abstract marks: a ring and a stack of bars)
                yy, xx = np.mgrid[0:th, 0:tw]
                mk = (np.abs(np.hypot(xx - th * 0.6, yy - th / 2) - th * 0.35) < th * 0.09)
                mk |= ((xx > th * 1.3) & (xx < tw * 0.9) & ((yy // max(1, th // 5)) % 2 == 0) & (yy > th * 0.15) & (yy < th * 0.85))
                mk = mk.astype(np.float32)
            else:
                mk = text_mask(WORDS[i], tw, th)
            seg = col[ty0:ty0 + th, tx0:tx0 + tw]
            col[ty0:ty0 + th, tx0:tx0 + tw] = seg * (1 - mk[..., None]) + C(fg) * mk[..., None]
        rowsall.append(col)
        S.put('row%d' % row, col, col)
    # decals (pixel boxes in the top strip; the uv rects recorded)
    r0, n, h = S.rows['decals']
    col = np.zeros((n, S.W, 3), np.float32) + C('#888888'); DEC = {}
    def box(name, x0, y0, w, h_, fill):
        col[y0:y0 + h_, x0:x0 + w] = fill
        DEC[name] = ((x0 + 1) / S.W, 1 - (r0 + y0 + h_ - 1) / S.H, (x0 + w - 1) / S.W, 1 - (r0 + y0 + 1) / S.H)
        return col[y0:y0 + h_, x0:x0 + w]
    def paste(region, mk, fg, x0=0, y0=0):
        h_, w_ = mk.shape
        region[y0:y0 + h_, x0:x0 + w_] = region[y0:y0 + h_, x0:x0 + w_] * (1 - mk[..., None]) + C(fg) * mk[..., None]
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
    S.put('decals', col, col)
    return S, DEC


def tex_floor(N=1024):
    """the atrium's floor: wide bands of red and dark grey stone across it (they curve with the atrium), 10 m tile"""
    X, Y = np.meshgrid((np.arange(N) + 0.5) / N * 10, (np.arange(N) + 0.5) / N * 10)
    f = ((2 * X + Y) / 10) % 1
    red = f < 0.5
    c = np.where(red[..., None], C('#8c3b2d'), C('#2d2e30'))
    c = c * (1 + 0.08 * (fbm(N, N, 6, 6, 3, 500) - 0.5) + 0.04 * (vnoise(N, N, 200, 200, 501) - 0.5))[..., None]
    g = (((-X + 2 * Y) / 10 * 8) % 1)
    c = np.where((g < 0.012)[..., None], c * 0.78, c)
    c = np.where((((f % 0.5) < 0.006) | ((f % 0.5) > 0.494))[..., None], C('#b9b2a6'), c)
    return c[::-1]


def tex_pavers(N=1024):
    """grey-brown concrete pavers, 0.5 x 0.4 m in staggered rows, 4 m tile"""
    X, Y = np.meshgrid((np.arange(N) + 0.5) / N * 4, (np.arange(N) + 0.5) / N * 4)
    row = np.floor(Y / 0.4).astype(int); xo = X + (row % 2) * 0.25
    ix = np.floor(xo / 0.5).astype(int) % 8
    sh = np.random.default_rng(600).uniform(-0.07, 0.07, (10, 8)).astype(np.float32)
    c = C('#8c7f71')[None, None] * (1 + sh[row % 10, ix] + 0.08 * (fbm(N, N, 4, 4, 3, 601) - 0.5) + 0.06 * (vnoise(N, N, 160, 160, 602) - 0.5))[..., None]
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
    pc, pa = tex_plants()
    MAT['plant'] = tex_mat('dz_plants', save_img('dz_plants', pc, alpha=pa), 0.75, clip=True, double=True)
    MAT['glass'] = glass_mat('dz_Glass', (0.72, 0.82, 0.85), 0.22)
    MAT['sky'] = glass_mat('dz_SkylightGlass', None, 0.6, 0.4, img=save_img('dz_skylight', tex_sky()))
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
            if mat not in ('plant', 'glass', 'sky'):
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


M = MB()          # (everything but the baked pieces)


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


def card(p, d, y0, y1, w, region):
    """a foliage card at p (x, z), its plane along d (x, z) unit, both sides seen"""
    ur = {'vine': (0.01, 0.0, 0.49, 1.0), 'bush': (0.51, 0.5, 0.99, 1.0), 'leaf': (0.51, 0.0, 0.99, 0.5)}[region]
    a = sub(p, mul(d, w / 2)); b = add(p, mul(d, w / 2))
    if region == 'vine':      # (the strand tops are at the image's top row: v 1 at y1)
        uvs = [(ur[0], ur[1] + 0.02), (ur[2], ur[1] + 0.02), (ur[2], ur[3]), (ur[0], ur[3])]
    else:
        uvs = [(ur[0], ur[1]), (ur[2], ur[1]), (ur[2], ur[3] - 0.01), (ur[0], ur[3] - 0.01)]
    M.add('plant', [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], uvs)


# ---------------------------------------------------------------- the props (propkit, baked into one atlas)
def bw(x, y, z):
    return (x, -z, y)


def yaw(d):
    """Blender z-rotation turning local +x to the game direction d (x, z)"""
    return RZ(math.degrees(math.atan2(-d[1], d[0])))


class Props:
    def __init__(self):
        self.B = {}

    def get(self, k):
        if k not in self.B:
            self.B[k] = Build('DZ_props_' + k)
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


PR = Props()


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
        return [(0.0, 0.12, 'fac', 'fascia', True), (0.12, 4.52, 'shop', 'row%d' % (int(s_mid / 18) % 3), True),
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
    ring_band(-HW, HW, LEV[0], 'floor', True, lambda s, t: ((s - S0) / 10, t / 10))
    # the shopfronts on every level, both sides; the + side's top level a white wall of octagon frames
    for k, L_ in enumerate(LEV):
        for t in (-HW, HW):
            if k == 3 and t > 0:
                side_wall(VW, L_ - 0.6, L_ + 3.4, 'int', 'octframe'); side_wall(VW, L_ + 3.4, TOP, 'int', 'plaster', False)
                continue
            side_wall(t, L_, L_ + 4.4, 'shop', 'row%d' % ((k + (t > 0)) % 3))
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
            if sg > 0:
                vd0, vd1 = VR('int', 'darkceil', 4.0, False)
                ring_band(t0, t1, L_ - 0.6, 'int', False, lambda s, t: ((s - S0) / 6, vd0 + (vd1 - vd0) * (abs(t) - VW) / 4.5))
            else:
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
    # --- landings at L1..L3 from the - gallery to the core; flights from s sc+2.5+run (Lk) up to sc+2.5 (Lk+1)
    def slab(s0, s1, t0, t1, y, th=0.5, rails=()):
        q = [p(s0, t0), p(s1, t0), p(s1, t1), p(s0, t1)]
        vw0, vw1 = VR('int', 'white')
        M.add('int', [(v[0], y, v[1]) for v in q], [(0, vw0), (1, vw0), (1, vw1), (0, vw1)], (0, 1, 0))
        M.add('int', [(v[0], y - th, v[1]) for v in q], [(0, vw0), (1, vw0), (1, vw1), (0, vw1)], (0, -1, 0))
        qo = outward_ring(q)
        wall_run(qo, True, [(y - th, y, 'int', 'white', True)])
        for a, b in rails:
            M.add('glass', [(a[0], y, a[1]), (b[0], y, b[1]), (b[0], y + 1.05, b[1]), (a[0], y + 1.05, a[1])], [(0, 0), (1, 0), (1, 1), (0, 1)])
            PR.tube('rails', [(a[0], y + 1.08, a[1]), (b[0], y + 1.08, b[1])], 0.025, 'steel', segs=6)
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
                M.add('glass', [(pa[0], y, pa[1]), (pb[0], y, pb[1]), (pb[0], y + 1.05, pb[1]), (pa[0], y + 1.05, pa[1])], [(0, 0), (1, 0), (1, 1), (0, 1)])
                PR.tube('rails', [(pa[0], y + 1.08, pa[1]), (pb[0], y + 1.08, pb[1])], 0.03, 'steel', segs=6)
                PR.box('rails', (pa[0], y, pa[1]), sub(pb, pa), (0.06, 0.06, 1.08), 'steel')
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
    # --- kiosks and benches on the ground floor
    for f, t in ((0.1, -1.5), (0.55, 0.0), (0.92, -1.0)):
        s_ = S0 + Lat * f
        if abs(s_ - sc) < 6 or (sc + 2 < s_ < sc + 14):
            s_ += 8
        c = p(s_, t); C_, T_, N_ = F.at(s_); d = (T_[0], T_[1])
        PR.box('kiosk', (c[0], LEV[0], c[1]), d, (3.2, 1.8, 1.0), 'paint_white', bevel=0.05)
        PR.box('kiosk', (c[0], LEV[0] + 1.0, c[1]), d, (3.3, 1.9, 0.06), 'glass_dark')
        PR.box('kiosk', (c[0], LEV[0] + 1.06, c[1]), d, (3.0, 1.6, 0.4), 'glass_dark')
        PR.box('kiosk', (c[0], LEV[0] + 2.4, c[1]), d, (3.3, 1.9, 0.12), 'paint_white')
        for sx in (-1.5, 1.5):
            q = add(c, mul(d, sx))
            PR.box('kiosk', (q[0], LEV[0] + 1.0, q[1]), d, (0.06, 0.06, 1.4), 'steel')
    for f in (0.2, 0.42, 0.7, 0.82):
        s_ = S0 + Lat * f; c = p(s_, 2.5 if f < 0.5 else -3.5); C_, T_, N_ = F.at(s_); d = (T_[0], T_[1])
        PR.box('kiosk', (c[0], LEV[0], c[1]), d, (1.8, 0.7, 0.42), 'wood', bevel=0.03)
        q = p(s_ + 2.5, 2.5 if f < 0.5 else -3.5)
        PR.box('kiosk', (q[0], LEV[0], q[1]), d, (1.2, 1.2, 0.5), 'paint_white', bevel=0.03)
        card(q, d, LEV[0] + 0.45, LEV[0] + 1.6, 1.3, 'leaf')
        card(q, (N_[0], N_[1]), LEV[0] + 0.45, LEV[0] + 1.6, 1.3, 'leaf')
    F.sc = sc
    return sc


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
    # the corridor's walls (shopfronts), floor and ceiling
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
    A.gate = (sg - 3.0, sg + 3.0); A.corr = q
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
    foot = []
    T = outward_ring(TW_RAW)
    def emit(P, h):
        P = [p for k, p in enumerate(P) if ln(sub(p, P[k - 1])) > 0.05]
        if len(P) >= 3 and abs(area2(P)) > 0.5:
            foot.append(([[round(p[0], 2), round(p[1], 2)] for p in P], h))
    # A: cells in the atrium's frame, 6 m along by 7 m across; the atrium's band left out; the corridor cut out
    s_lo = F.S0 - 6 * int((F.S0 - 0) / 6)
    tb = sorted(set([-HW - 7 * k for k in range(0, 12)] + [HW + 7 * k for k in range(0, 18)]))
    for s0 in np.arange(s_lo, F.S[-1] - 6, 6.0):
        s1 = s0 + 6.0
        for t0, t1 in list(zip(tb[:-1], tb[1:])):
            if t0 == -HW and t1 == HW and F.S0 - 1e-6 <= s0 and s1 <= F.S1 + 1e-6:
                continue
            cell = [F.p(s0, t0), F.p(s1, t0), F.p(s1, t1), F.p(s0, t1)]
            P = clip_convex(A.G, cell)
            if len(P) < 3 or abs(area2(P)) < 0.5:
                continue
            for q in subtract_convex(P, A.corr):
                h = 70 if pip(centroid(q), T) else TOP
                emit(q, h)
    # B: a rotated grid along Dizengoff St
    d = nrm(sub(B_RAW[25], B_RAW[13])); nn = (-d[1], d[0]); c0 = B_RAW[13]
    for i in range(-2, 30):
        for j in range(-12, 12):
            cell = [add(c0, add(mul(d, 6 * i), mul(nn, 6 * j))), add(c0, add(mul(d, 6 * (i + 1)), mul(nn, 6 * j))),
                    add(c0, add(mul(d, 6 * (i + 1)), mul(nn, 6 * (j + 1)))), add(c0, add(mul(d, 6 * i), mul(nn, 6 * (j + 1))))]
            P = clip_convex(Bb.G, cell)
            if len(P) >= 3:
                emit(P, TOP)
    for o in (A, Bb):
        for q in o.pillars:
            emit(q, 5.0)
    return foot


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
        V('u04', sc - 14, -8.4, LEV[2] + 1.6, sc, 3.0, LEV[2] + 1.0),
        V('u05', sc + 26, -8.4, LEV[2] + 1.6, sc + 36, 2.0, 22.5),
        V('u06', sc + 14, 8.4, LEV[2] + 1.6, sc - 2, -1.0, LEV[2] - 1.5),
        V('u07', S0 + 6, -8.6, LEV[3] + 1.6, S1 - 20, 2.0, LEV[3] - 1.0),
        V('u08', sc + 30, 3.0, 1.6, sc + 10, -10.0, 3.5),
        V('u16', sc + 14, -8.2, LEV[2] + 1.6, sc + 15, 2.0, 0.2, 66),
    ]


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
    ss = build_atrium(A, F)
    gate = corridor_and_gate(A, F)
    # the gate's opening on A's ground ring: G = [cout0] + cin + ...; cin's arclength starts after the end wall
    e0 = ln(sub(A.cin[0], A.G[0]))
    A.openings.append((e0 + A.gate[0], e0 + A.gate[1], 'gate'))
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
    sc_ = atrium_fit_out(A, F, ss)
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
    objs = M.build('DZ_')
    props = [b for b in PR.done()]
    for p in props:
        p['texel'] = 1.0
    alltris = sum(tris(o) for o in objs + props)
    log('triangles', alltris, {o.name: tris(o) for o in objs + props})
    # the footprints, the views
    foot = footprints(A, Bb, F)
    dz = {'attribution': '© OpenStreetMap contributors (ODbL)', 'hide': HIDE, 'foot': [f[0] for f in foot],
          'h': [f[1] for f in foot], 'gate': [round(gate[0], 2), round(gate[1], 2)]}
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
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs + props:
            o.select_set(True)
        path = os.path.join(OUT, 'dizengoff.glb')
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_extras=True, export_yup=True,
                                  export_apply=True, export_materials='EXPORT', export_animations=False,
                                  export_image_format='AUTO', export_draco_mesh_compression_enable=False)
        rep = {o.name: dict(triangles=tris(o), material=o.data.materials[0].name) for o in objs + props}
        rep['_total'] = dict(triangles=alltris, materials=len({o.data.materials[0].name for o in objs + props}),
                             bytes=os.path.getsize(path), footprints=len(foot))
        json.dump(rep, open(os.path.join(OUT, 'dizengoff_report.json'), 'w'), indent=1)
        log('wrote', path, os.path.getsize(path))
    if RENDERS:
        os.makedirs(RENDERS, exist_ok=True)
        setup_render(); atrium_lights(F)
        for n, p, t, f in EXT_VIEWS + interior_views(F):
            if ONLY and n not in ONLY:
                continue
            render_view(n, p, t, f, exposure=0.0 if n in dict((v[0], 1) for v in EXT_VIEWS) else 0.1)
        if not ONLY or 'aerial' in ONLY:
            render_view('aerial_0', (300.0, 190.0, 470.0), (85.0, 5.0, 280.0), 40)
            render_view('aerial_1', (-60.0, 170.0, 110.0), (95.0, 5.0, 270.0), 42)
            render_view('aerial_top', (85.0, 520.0, 286.0), (85.0, 0.0, 285.0), 40)
    shutil.rmtree(TMP, ignore_errors=True)


main()

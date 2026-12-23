"""Three detailed shop interiors for Dizengoff Center (Tel Aviv, `?city=tlv`): a cafe (n=14), a clothes shop (n=19)
and a phone shop (n=20) on the atrium's ground floor, built over the simple fit-outs of make_dizengoff.py (whose
shells they sit 2-3 cm inside). Invented names only, no brands.

    tools/test/bvenv/bin/python blender/make_dz_shops3.py [--renders DIR] [--quick] [--nobake] [--only 14,19]
                                                          [--samples N] [--rsamples N]

Writes
  city/assets/dz_shops3.glb            world coordinates (game x, y up, z): root DZ_SHOPS3 > S3_14, S3_19, S3_20
  city/assets/dz3/lm_<n>.jpg           each shop's lightmap (UV1 'UVMap_LM'): clamp(irradiance / 2), sRGB, q90
  city/assets/tlv/dz_shops3.json.txt   rects, doors, collision solids and walls, spots, the lightmapped materials
  city/assets/dz_shops3_report.json    triangles and sizes

Textures: CC0 from Poly Haven and ambientCG (CREDITS.md), downloaded into a cache (SB_TEXCACHE, default
~/.cache/sunset-bay/dz_shops3) the first time; generated ones (the small-items atlas, the garments' atlas, the
screens, the menu board) are drawn here.

Coordinates: each shop is modelled in its own frame (u across, the viewer's right looking in; v in from the glass;
z up from the old floor y=0.12), then placed. Blender axes: x = game x, y = -game z, z = game y.
"""
import bpy, bmesh, sys, os, math, json, time, zipfile, io, urllib.request, tempfile, shutil
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
OUT = os.path.join(ROOT, 'city', 'assets')
def arg(k, d=None):
    return ARGS[ARGS.index(k) + 1] if k in ARGS else d
RENDERS = os.path.abspath(arg('--renders')) if arg('--renders') else None
QUICK = '--quick' in ARGS
NOBAKE = '--nobake' in ARGS
ONLY = [int(x) for x in arg('--only', '14,19,20').split(',')]
LM_SIZE = int(arg('--lm', 512 if QUICK else 2048))
LM_SAMPLES = int(arg('--samples', 32 if QUICK else 64))
R_SAMPLES = int(arg('--rsamples', 48 if QUICK else 160))
CACHE = os.environ.get('SB_TEXCACHE', os.path.join(os.path.expanduser('~'), '.cache', 'sunset-bay', 'dz_shops3'))
TMP = tempfile.mkdtemp(prefix='dz3_')
UA = {'User-Agent': 'LandmarkRefFetcher/1.0 (offline 3D modelling reference)'}
T0 = time.time()


def log(*a):
    print('[dz3 %5.0fs]' % (time.time() - T0), *a, flush=True)


# ================================================================ the atrium's frame (from make_dizengoff.py)
# The shops of make_dizengoff.py stand on a curve: p(s, t) = C(s) + t N(s), C an offset of building A's atrium
# side. These are the same numbers and the same steps (A_RAW's chain 13..24, offset 24 m, Chaikin x3, ends extended
# 150 m, resampled every metre), so the old shells are matched exactly.
A_RAW = [(135.7, 366.6), (114.9, 352.1), (26.9, 290.5), (-37.5, 276.3), (-30.9, 265.1), (-14.2, 242.1), (1.4, 227.2),
         (21.1, 215.4), (30.8, 210.4), (44.5, 205.6), (49.4, 204.2), (51.6, 204.3), (54.0, 205.1), (57.7, 210.5),
         (76.9, 245.1), (77.7, 246.5), (79.9, 250.4), (83.2, 255.4), (92.0, 268.8), (107.6, 289.4), (121.4, 304.2),
         (126.2, 309.4), (128.8, 312.4), (130.9, 314.4), (152.0, 335.1), (152.6, 338.0), (151.6, 340.8), (142.7, 354.9)]
HW = 11.0                 # (the shopfronts' face: t = 11; the old vitrine at t = 11.3; a shop 11 m deep behind it)
DISP_H = 3.3              # (the old shop's ceiling above its floor; the sign band from 3.3 to 4.4)
SHOP_H = 4.4
LEV0 = 0.12


def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def add(a, b): return (a[0] + b[0], a[1] + b[1])
def mul(a, k): return (a[0] * k, a[1] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1]
def ln(a): return math.hypot(a[0], a[1])
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def nrm(a):
    l = ln(a); return (a[0] / l, a[1] / l) if l > 1e-12 else (0.0, 0.0)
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


def cum(P):
    s = [0.0]
    for i in range(1, len(P)):
        s.append(s[-1] + ln(sub(P[i], P[i - 1])))
    return s


def at_len(P, S, s):
    s = max(0.0, min(S[-1], s))
    for i in range(1, len(P)):
        if S[i] >= s:
            t = (s - S[i - 1]) / max(1e-9, S[i] - S[i - 1]); return lerp(P[i - 1], P[i], t), i
    return P[-1], len(P) - 1


def resample(P, ds):
    S = cum(P); n = max(2, int(round(S[-1] / ds)) + 1)
    return [at_len(P, S, S[-1] * k / (n - 1))[0] for k in range(n)]


def chaikin(P, it=3):
    for _ in range(it):
        Q = [P[0]]
        for i in range(len(P) - 1):
            Q.append(lerp(P[i], P[i + 1], 0.25)); Q.append(lerp(P[i], P[i + 1], 0.75))
        Q.append(P[-1]); P = Q
    return P


def offset(P, d):
    n = len(P); out = []
    for i in range(n):
        ns = []
        if i > 0:
            ns.append(onorm(P[i - 1], P[i]))
        if i < n - 1:
            ns.append(onorm(P[i], P[i + 1]))
        m = nrm((sum(v[0] for v in ns), sum(v[1] for v in ns)))
        c = max(0.55, dot(m, ns[0]))
        out.append(add(P[i], mul(m, d / c)))
    return out


class Frame:
    def __init__(self, pts, away_from):
        self.P = resample(pts, 1.0); self.S = cum(self.P)
        T = []
        for i in range(len(self.P)):
            a = self.P[max(0, i - 2)]; b = self.P[min(len(self.P) - 1, i + 2)]; T.append(nrm(sub(b, a)))
        self.T = T
        Nn = [(t[1], -t[0]) for t in T]
        mid = len(self.P) // 2
        if ring_dist(add(self.P[mid], mul(Nn[mid], 10)), away_from, False) < ring_dist(add(self.P[mid], mul(Nn[mid], -10)), away_from, False):
            Nn = [(-v[0], -v[1]) for v in Nn]
        self.N = Nn

    def at(self, s):
        s = max(0.0, min(self.S[-1] - 1e-6, s)); i = int(s); f = s - i
        j = min(i + 1, len(self.P) - 1)
        return lerp(self.P[i], self.P[j], f), nrm(lerp(self.T[i], self.T[j], f)), nrm(lerp(self.N[i], self.N[j], f))

    def p(self, s, t):
        C_, T_, N_ = self.at(s); return add(C_, mul(N_, t))


def make_frame():
    chain = [A_RAW[k] for k in range(13, 25)]
    off = []
    for sgn in (1, -1):
        Q = offset(chain, 24.0 * sgn)
        if pip(Q[len(Q) // 2], A_RAW):
            off = Q
    cl = chaikin(off, 3)
    t0 = nrm(sub(cl[1], cl[0])); t1 = nrm(sub(cl[-1], cl[-2]))
    cl = [sub(cl[0], mul(t0, 150))] + cl + [add(cl[-1], mul(t1, 150))]
    return Frame(cl, chain)


FR = make_frame()

# the three shops: s at the shop's middle (make_dizengoff.py: S0 + 6 j + 3), on the + side; the records of dz.json
SHOPDEF = {
    14: dict(sm=200.0, kind='cafe', he='קפה שקד', en='CAFE SHAKED', door=(51.82, 271.94)),
    19: dict(sm=230.0, kind='clothes', he='גלים', en='GALIM', door=(69.26, 297.22)),
    20: dict(sm=236.0, kind='phones', he='נייד פלוס', en='NAYAD PLUS', door=(72.96, 302.12)),
}
TG = HW + 0.3               # (the old vitrine's line)
DEPTH = 11.0
INSET = 0.025               # (the new shell inside the old one)
FZ = 0.024                  # (the new floor: local z (above y = 0.12); the old one at 0.004)
CZ = DISP_H - INSET         # (the new ceiling, local z)
DOOR_W = 2.6                # (the entrance, centred on the old 2 m door)


class Place:
    """a shop's frame: local (u, v, z) <-> game (x, y, z) <-> Blender"""
    def __init__(self, n):
        d = SHOPDEF[n]; self.n = n; self.d = d; sm = d['sm']; self.sm = sm
        C_, T_, N_ = FR.at(sm)
        self.f = N_; self.r = (-N_[1], N_[0])
        self.o = FR.p(sm, TG)
        err = ln(sub(self.o, d['door']))
        assert err < 0.02, ('frame mismatch', n, err)
        sa, sb = sm - 3, sm + 3; a0, a1 = sa + 0.25, sb - 0.25
        self.old = [self.uv(FR.p(a0, TG)), self.uv(FR.p(a1, TG)), self.uv(FR.p(a1, TG + DEPTH)), self.uv(FR.p(a0, TG + DEPTH))]
        # (the sign band: the old one on t = 11 in four 1.5 m quads from sa to sb)
        self.band = [self.uv(FR.p(sa + 1.5 * k, HW)) for k in range(5)]
        if self.old[0][0] > self.old[1][0]:        # (order: front-left, front-right, back-right, back-left)
            o_ = self.old; self.old = [o_[1], o_[0], o_[3], o_[2]]
        self.room = inset_quad(self.old, INSET)
        # Blender matrix: local x=u, y=v, z -> Blender (gx, -gz, gy)
        r, f, o = self.r, self.f, self.o
        self.M = Matrix(((r[0], f[0], 0, o[0]), (-r[1], -f[1], 0, -o[1]), (0, 0, 1, LEV0), (0, 0, 0, 1)))

    def uv(self, q):
        d = sub(q, self.o); return (dot(d, self.r), dot(d, self.f))

    def xz(self, u, v):
        return (self.o[0] + self.r[0] * u + self.f[0] * v, self.o[1] + self.r[1] * u + self.f[1] * v)

    def halfw(self, v):
        """the room's half widths (left, right) at depth v (the new shell)"""
        R = self.room
        def side(a, b):
            t = (v - a[1]) / (b[1] - a[1]); return a[0] + (b[0] - a[0]) * t
        return (side(R[0], R[3]), side(R[1], R[2]))


def inset_quad(Q, d):
    """move each edge of the convex quad Q (u, v) inward by d"""
    n = len(Q); area = sum(Q[i - 1][0] * Q[i][1] - Q[i][0] * Q[i - 1][1] for i in range(n))
    lines = []
    for i in range(n):
        a, b = Q[i], Q[(i + 1) % n]; t = nrm(sub(b, a)); nn = (-t[1], t[0]) if area > 0 else (t[1], -t[0])
        lines.append((add(a, mul(nn, d)), t))
    out = []
    for i in range(n):
        (p1, t1), (p2, t2) = lines[i - 1], lines[i]
        den = t1[0] * t2[1] - t1[1] * t2[0]
        s = ((p2[0] - p1[0]) * t2[1] - (p2[1] - p1[1]) * t2[0]) / den
        out.append(add(p1, mul(t1, s)))
    return out


# ================================================================ textures (CC0 downloads, generated atlases)
# key: (source, id, resolution, the texture's real size in metres)
TEXSRC = {
    'herring': ('ph', 'herringbone_parquet', '2k', 3.4),
    'oak': ('ph', 'oak_veneer_01', '1k', 1.83),
    'marble': ('ph', 'marble_01', '2k', 1.5),
    'velvet': ('ph', 'velour_velvet', '1k', 0.28),
    'linen': ('ph', 'rough_linen', '1k', 0.27),
    'leather': ('ph', 'brown_leather', '1k', 0.4),
    'subway': ('ph', 'long_white_tiles', '1k', 1.27),
    'laminate': ('ph', 'laminate_floor_02', '1k', 1.7),
    'plaster': ('ph', 'plastered_wall', '1k', 2.0),
    'jersey': ('ph', 'cotton_jersey', '1k', 0.26),
    'denim': ('ph', 'denim_fabric', '1k', 0.1),
    'metal': ('gen', 'brushed', '1k', 0.5),        # (drawn here: ambientCG's download host is not reachable)
}
TEXSIZE = {k: v[3] for k, v in TEXSRC.items()}
RSCALE = {'herring': 2.2, 'tiles': 1.25, 'laminate': 1.3}       # (the floors less mirror-like than the scans: a used floor)
JPGQ = 82


def http(u):
    for k in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180).read()
        except Exception as e:
            log('retry', u, e); time.sleep(5 + 10 * k)
    raise RuntimeError('download failed: ' + u)


def img_load(path, colour):
    im = bpy.data.images.load(path, check_existing=False)
    im.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
    return im


def img_pixels(im):
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)


def img_save(arr, path, colour, quality=JPGQ, topdown=False):
    """arr (h, w, 3|4) floats, the file's own values (sRGB for colour); saved as a JPEG. Blender's rows run from
    the bottom up (as img_pixels returns them); topdown: the array is drawn from the top row down (flip it)"""
    if topdown:
        arr = arr[::-1]
    h, w = arr.shape[:2]
    im = bpy.data.images.new(os.path.basename(path), w, h, alpha=False, float_buffer=False)
    im.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
    a = np.ones((h, w, 4), np.float32); a[..., :3] = np.clip(arr[..., :3], 0, 1)
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw = path; im.file_format = 'JPEG'
    im.save(filepath=path, quality=quality)
    bpy.data.images.remove(im)


def fetch_textures():
    """each set as three files in the cache: <key>_col.jpg, <key>_nor.jpg (OpenGL), <key>_arm.jpg (G roughness,
    B metal); re-encoded at JPGQ (Poly Haven's arm map as it is; ambientCG's roughness and metalness packed)"""
    os.makedirs(CACHE, exist_ok=True)
    for key, (src, aid, res, _) in TEXSRC.items():
        outs = [os.path.join(CACHE, '%s_%s.jpg' % (key, m)) for m in ('col', 'nor', 'arm')]
        if all(os.path.exists(p) for p in outs):
            continue
        if src == 'gen':
            brushed_metal(outs); continue
        log('fetch', key, aid, res)
        raw = os.path.join(CACHE, 'raw_' + key); os.makedirs(raw, exist_ok=True)
        if src == 'ph':
            f = json.loads(http('https://api.polyhaven.com/files/' + aid))
            files = {}
            for m, mk in (('col', 'Diffuse'), ('nor', 'nor_gl'), ('arm', 'arm')):
                u = f[mk][res]['jpg']['url']; p = os.path.join(raw, m + '.jpg')
                open(p, 'wb').write(http(u)); files[m] = p
            for m, p_out in zip(('col', 'nor', 'arm'), outs):
                im = img_load(files[m], m == 'col'); a = img_pixels(im); bpy.data.images.remove(im)
                if m == 'arm' and key in RSCALE:
                    a = a.copy(); a[..., 1] = np.clip(a[..., 1] * RSCALE[key], 0, 1)
                img_save(a, p_out, m == 'col')
        else:
            z = zipfile.ZipFile(io.BytesIO(http('https://ambientcg.com/get?file=%s_%s-JPG.zip' % (aid, res))))
            got = {}
            for nm in z.namelist():
                for m, suf in (('col', '_Color.jpg'), ('nor', '_NormalGL.jpg'), ('rough', '_Roughness.jpg'), ('metal', '_Metalness.jpg')):
                    if nm.endswith(suf):
                        p = os.path.join(raw, m + '.jpg'); open(p, 'wb').write(z.read(nm)); got[m] = p
            ims = {m: img_pixels(img_load(p, m == 'col')) for m, p in got.items()}
            img_save(ims['col'], outs[0], True); img_save(ims['nor'], outs[1], False)
            arm = np.ones_like(ims['rough']); arm[..., 1] = ims['rough'][..., 0]
            arm[..., 2] = ims['metal'][..., 0] if 'metal' in ims else 0.0
            img_save(arm, outs[2], False)


def brushed_metal(outs, N=1024):
    """brushed steel: fine streaks along u (long thin noise), a few scratches; metal 1"""
    r = np.random.default_rng(31)
    a = np.zeros((N, N), np.float32)
    for k, (cy, cx, w) in enumerate(((N // 2, 4, 0.5), (N // 4, 2, 0.3), (N, 8, 0.2))):
        a += w * (vnoise(N, N, cy, cx, 50 + k) - 0.5)
    a += 0.15 * (r.random((N, 1)).astype(np.float32) - 0.5)
    for _ in range(40):          # (scratches)
        y = int(r.integers(0, N)); x0 = int(r.integers(0, N)); L = int(r.integers(30, 200)); sl = r.normal() * 0.15
        xs = np.arange(x0, x0 + L) % N; ys = (y + (np.arange(L) * sl).astype(int)) % N
        a[ys, xs] += 0.4
    col = np.zeros((N, N, 3), np.float32) + (0.78 + 0.06 * a)[..., None]
    arm = np.zeros((N, N, 3), np.float32); arm[..., 0] = 1; arm[..., 1] = np.clip(0.32 + 0.12 * a, 0.12, 0.6); arm[..., 2] = 1
    img_save(col, outs[0], True); img_save(height_to_normal(a * 0.6, 1.0), outs[1], False); img_save(arm, outs[2], False)


def fetch_model(aid):
    """a Poly Haven model's 1k glTF into the cache"""
    d = os.path.join(CACHE, 'model_' + aid)
    g = os.path.join(d, aid + '_1k.gltf')
    if os.path.exists(g):
        return g
    log('fetch model', aid)
    f = json.loads(http('https://api.polyhaven.com/files/' + aid))['gltf']['1k']['gltf']
    os.makedirs(d, exist_ok=True)
    open(g, 'wb').write(http(f['url']))
    for k, v in f['include'].items():
        p = os.path.join(d, k); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(http(v['url']))
    return g


def vnoise(H, W, cy, cx, seed):
    r = np.random.default_rng(seed).random((cy + 1, cx + 1)).astype(np.float32)
    r[:, -1] = r[:, 0]; r[-1, :] = r[0, :]
    ys = (np.arange(H) + 0.5) / H * cy; xs = (np.arange(W) + 0.5) / W * cx
    y0 = np.minimum(np.floor(ys).astype(int), cy - 1); x0 = np.minimum(np.floor(xs).astype(int), cx - 1)
    fy = (ys - y0)[:, None]; fx = (xs - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = r[y0][:, x0]; b = r[y0][:, x0 + 1]; c = r[y0 + 1][:, x0]; d = r[y0 + 1][:, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[k:k + 2], 16) / 255 for k in (0, 2, 4)], np.float32)


def lin(c):
    c = np.asarray(c, np.float32); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


# --- the small-items atlas: 8 x 8 cells of 128 px; colour (sRGB), roughness, metal, a pattern
ITEMS = [
    ('ceramic', '#f1efe9', 0.12, 0), ('ceramic_dark', '#2e2c2a', 0.18, 0), ('coffee', '#2a170c', 0.25, 0), ('crema', '#b07a44', 0.4, 0),
    ('dough', '#c7863f', 0.6, 0), ('dough_dark', '#8a4c1f', 0.55, 0), ('choc', '#3b2014', 0.4, 0), ('cream', '#f2e8d6', 0.55, 0),
    ('berry', '#9a1a2c', 0.35, 0), ('lemon', '#e6c24a', 0.45, 0), ('kraft', '#a88356', 0.85, 0), ('paper', '#ebe9e3', 0.85, 0),
    ('leaf', '#3f6b2c', 0.45, 0), ('leaf_dark', '#2a4b21', 0.5, 0), ('soil', '#33261b', 1.0, 0), ('terracotta', '#a95c38', 0.75, 0),
    ('pot_white', '#e9e7e1', 0.45, 0), ('pot_black', '#232323', 0.5, 0), ('chrome', '#e0e0e0', 0.12, 1), ('steel', '#b4b4b4', 0.35, 1),
    ('brass', '#c9a063', 0.3, 1), ('plastic_black', '#161616', 0.4, 0), ('plastic_white', '#f0f0ee', 0.35, 0), ('plastic_grey', '#7b7e82', 0.4, 0),
    ('rubber', '#1b1b1b', 0.9, 0), ('mannequin', '#eeeae4', 0.3, 0), ('phone_black', '#202022', 0.25, 0.6), ('phone_silver', '#d6d7da', 0.3, 0.9),
    ('phone_blue', '#43627d', 0.3, 0.6), ('phone_gold', '#e2c6a3', 0.3, 0.9), ('phone_green', '#5f7b66', 0.3, 0.5), ('screen_off', '#08090b', 0.06, 0),
    ('pack0', '#d84b3a', 0.5, 0), ('pack1', '#2f6db0', 0.5, 0), ('pack2', '#f2f2f2', 0.5, 0), ('pack3', '#222222', 0.45, 0),
    ('pack4', '#43a36a', 0.5, 0), ('pack5', '#f0b43c', 0.5, 0), ('pack6', '#8a56b8', 0.5, 0), ('pack7', '#1ea3b5', 0.5, 0),
    ('print0', '#d9c7a8', 0.7, 0), ('print1', '#9db3a8', 0.7, 0), ('print2', '#e0b49a', 0.7, 0), ('bag0', '#a88356', 0.85, 0),
    ('bag1', '#2b2b2b', 0.8, 0), ('bag2', '#efe9dc', 0.85, 0), ('beans', '#3a2414', 0.5, 0), ('felt', '#141414', 0.95, 0),
    ('glass_dark', '#4a5a5c', 0.1, 0), ('milk', '#f6f4ee', 0.3, 0), ('wood_dark', '#4a3324', 0.5, 0), ('cork', '#b08960', 0.8, 0),
    ('tag', '#f3f1ea', 0.8, 0), ('hanger', '#2b2b2b', 0.45, 0), ('powder_white', '#efefeb', 0.55, 0), ('powder_black', '#1e1e1e', 0.55, 0),
    ('bulb', '#fff4dc', 0.2, 0), ('menu_back', '#1d1d1b', 0.7, 0), ('strawberry', '#c8283a', 0.35, 0), ('pistachio', '#9bb56a', 0.5, 0),
    ('sugar', '#f4f1ea', 0.9, 0), ('napkin', '#f1eee6', 0.9, 0), ('box_white', '#f4f4f2', 0.5, 0), ('box_black', '#1c1c1c', 0.45, 0),
]
CELL = {k: i for i, (k, *_r) in enumerate(ITEMS)}
NCELL = 8


def cell_rect(name, pad=4):
    i = CELL[name]; cx, cy = i % NCELL, i // NCELL; s = 1.0 / NCELL; p = pad / 1024
    return (cx * s + p, 1 - (cy + 1) * s + p, (cx + 1) * s - p, 1 - cy * s - p)


def glyph_bars(img, x0, y0, w, h, col, seed, rows=1):
    """made-up writing: rows of short bars"""
    r = np.random.default_rng(seed)
    for k in range(rows):
        y = y0 + k * h // rows; x = x0
        while x < x0 + w:
            gw = int(r.integers(3, 9)); hh = max(2, h // rows - 3)
            img[y:y + hh, x:min(x0 + w, x + gw)] = col; x += gw + int(r.integers(1, 3))
            if r.random() < 0.2:
                x += 6


def make_items_tex():
    N = 1024; c = NCELL; s = N // c
    col = np.zeros((N, N, 3), np.float32); arm = np.ones((N, N, 3), np.float32); arm[..., 2] = 0
    hgt = np.zeros((N, N), np.float32)
    for i, (k, hx, ro, me) in enumerate(ITEMS):
        cx, cy = i % c, i // c; y0, x0 = cy * s, cx * s
        base = hexc(hx); n1 = vnoise(s, s, 8, 8, i) - 0.5; n2 = vnoise(s, s, 32, 32, 100 + i) - 0.5
        tile = base[None, None] * (1 + 0.06 * n1[..., None] + 0.04 * n2[..., None])
        hh = n2 * 0.3
        if k.startswith('pack'):          # (a blister card: a lighter panel, a window, made-up writing, a hang hole)
            tile[:] = base; tile[10:40, 10:118] = np.clip(base * 1.25 + 0.1, 0, 1)
            glyph_bars(tile, 16, 16, 90, 18, hexc('#ffffff') if k != 'pack2' else hexc('#222222'), i, 2)
            tile[48:118, 22:106] = hexc('#dfe6ea'); tile[56:110, 30:98] = hexc('#3c3f44') * (0.8 + 0.3 * (i % 3))
            tile[4:9, 56:72] = hexc('#bbbbbb')
        elif k.startswith('print'):       # (abstract art: soft shapes)
            Y, X = np.mgrid[0:s, 0:s] / s
            for q in range(3):
                r_ = np.random.default_rng(i * 7 + q); cc = hexc(['#c0563a', '#2f5d6a', '#e3b04b', '#5a7d4c', '#1f2d3d'][int(r_.integers(0, 5))])
                m = ((X - r_.random()) ** 2 + (Y - r_.random()) ** 2) < (0.08 + 0.12 * r_.random())
                tile[m] = cc
            tile[:6] = tile[-6:] = tile[:, :6] = tile[:, -6:] = hexc('#f4f1ea')
        elif k.startswith('bag'):         # (coffee bags: a label)
            tile[40:96, 20:108] = hexc('#f3efe6') if k != 'bag2' else hexc('#5a3a26')
            glyph_bars(tile, 28, 52, 72, 30, hexc('#3a2a20') if k != 'bag2' else hexc('#f3efe6'), i, 2)
        elif k == 'beans':
            v = np.random.default_rng(5).random((s, s)) ; tile *= (0.7 + 0.5 * (vnoise(s, s, 40, 40, 77) > 0.5))[..., None]
        elif k in ('leaf', 'leaf_dark'):  # (a midrib and veins along the cell's v)
            Y, X = np.mgrid[0:s, 0:s] / s
            vein = np.exp(-((X - 0.5) / 0.012) ** 2) + 0.5 * np.exp(-(((X - 0.5) - 0.6 * (Y % 0.18 - 0.09)) / 0.01) ** 2) * (np.abs(X - 0.5) > 0.02)
            tile = tile * (1 + 0.25 * np.clip(vein, 0, 1))[..., None]; hh = hh - 0.6 * np.clip(vein, 0, 1)
        elif k == 'menu_back':
            pass
        col[y0:y0 + s, x0:x0 + s] = np.clip(tile, 0, 1)
        arm[y0:y0 + s, x0:x0 + s, 1] = np.clip(ro * (1 + 0.15 * n1), 0.03, 1); arm[y0:y0 + s, x0:x0 + s, 2] = me
        hgt[y0:y0 + s, x0:x0 + s] = hh
    return col, arm, height_to_normal(hgt, 2.0)


def height_to_normal(h, k):
    gy, gx = np.gradient(h)
    n = np.stack([-gx * k, gy * k, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


# ================================================================ geometry: parts in a shop's frame
def newell(P):
    nx = ny = nz = 0.0
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        nx += (a[1] - b[1]) * (a[2] + b[2]); ny += (a[2] - b[2]) * (a[0] + b[0]); nz += (a[0] - b[0]) * (a[1] + b[1])
    l = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return (nx / l, ny / l, nz / l)


class Part:
    """a mesh piece in its own coordinates: verts, faces (index tuples), per-face smooth flags"""
    def __init__(self, V=None, F=None, S=None, UV=None):
        self.V = V or []; self.F = F or []; self.S = S or []; self.UV = UV    # (UV: per face, a list of (u, v))

    def quad(self, a, b, c, d, smooth=False):
        self.F.append((a, b, c, d)); self.S.append(smooth)


def p_box(sx, sy, sz, bottom=True, top=True):
    x, y = sx / 2, sy / 2
    V = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, sz), (x, -y, sz), (x, y, sz), (-x, y, sz)]
    F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    if top:
        F.append((4, 5, 6, 7))
    if bottom:
        F.append((3, 2, 1, 0))
    return Part(V, F, [False] * len(F))


def p_bm(bm, smooth=True):
    V = [tuple(v.co) for v in bm.verts]; idx = {v: i for i, v in enumerate(bm.verts)}
    F = [tuple(idx[v] for v in f.verts) for f in bm.faces]; S = [smooth if f.smooth or smooth else False for f in bm.faces]
    bm.free(); return Part(V, F, S)


def p_rbox(sx, sy, sz, r, segs=3, bottom=True):
    """a rounded box (cushions): bottom centre at 0"""
    bm = bmesh.new(); vs = bmesh.ops.create_cube(bm, size=1.0)['verts']
    bmesh.ops.scale(bm, verts=vs, vec=(sx, sy, sz)); bmesh.ops.translate(bm, verts=vs, vec=(0, 0, sz / 2))
    bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=min(r, min(sx, sy, sz) * 0.49), segments=segs,
                    affect='EDGES', profile=0.5)
    if not bottom:
        for f in [f for f in bm.faces if f.normal.z < -0.99 and all(v.co.z < 1e-4 for v in f.verts)]:
            bm.faces.remove(f)
    for f in bm.faces:
        f.smooth = True
    return p_bm(bm)


def p_cyl(r, h, segs=16, r2=None, top=True, bottom=True, smooth=True):
    r2 = r if r2 is None else r2
    V = []; F = []; S = []
    for k in range(segs):
        a = 2 * math.pi * k / segs; V.append((r * math.cos(a), r * math.sin(a), 0))
    for k in range(segs):
        a = 2 * math.pi * k / segs; V.append((r2 * math.cos(a), r2 * math.sin(a), h))
    for k in range(segs):
        k2 = (k + 1) % segs; F.append((k, k2, segs + k2, segs + k)); S.append(smooth)
    if top and r2 > 0:
        F.append(tuple(segs + k for k in range(segs))); S.append(False)
    if bottom and r > 0:
        F.append(tuple(range(segs))[::-1]); S.append(False)
    return Part(V, F, S)


def p_lathe(prof, segs=24, smooth=True, close=True):
    """prof [(r, z)] from the bottom up; r=0 points become poles"""
    V = []; F = []; S = []; rings = []
    for (r, z) in prof:
        if r <= 1e-6:
            rings.append([len(V)]); V.append((0, 0, z))
        else:
            ring = []
            for k in range(segs):
                a = 2 * math.pi * k / segs; ring.append(len(V)); V.append((r * math.cos(a), r * math.sin(a), z))
            rings.append(ring)
    for A, B in zip(rings[:-1], rings[1:]):
        for k in range(segs):
            k2 = (k + 1) % segs
            if len(A) == 1 and len(B) > 1:
                F.append((A[0], B[k2], B[k]))
            elif len(B) == 1 and len(A) > 1:
                F.append((A[k], A[k2], B[0]))
            elif len(A) > 1:
                F.append((A[k], A[k2], B[k2], B[k]))
            else:
                continue
            S.append(smooth)
    return Part(V, F, S)


def frames_along(P):
    """parallel-transport frames along a 3D polyline"""
    T = []
    for i in range(len(P)):
        a = Vector(P[max(0, i - 1)]); b = Vector(P[min(len(P) - 1, i + 1)]); T.append((b - a).normalized())
    up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    n = T[0].cross(up).normalized(); out = []
    for i, t in enumerate(T):
        if i > 0:
            n = (n - t * n.dot(t)).normalized()
        out.append((t, n, t.cross(n)))
    return out


def p_tube(P, r, segs=8, caps=True, smooth=True):
    V = []; F = []; S = []
    fr = frames_along(P)
    for p, (t, n, b) in zip(P, fr):
        for k in range(segs):
            a = 2 * math.pi * k / segs; V.append(tuple(Vector(p) + (n * math.cos(a) + b * math.sin(a)) * r))
    for i in range(len(P) - 1):
        for k in range(segs):
            k2 = (k + 1) % segs; F.append((i * segs + k, i * segs + k2, (i + 1) * segs + k2, (i + 1) * segs + k)); S.append(smooth)
    if caps:
        F.append(tuple(range(segs))[::-1]); S.append(False)
        L = (len(P) - 1) * segs; F.append(tuple(L + k for k in range(segs))); S.append(False)
    return Part(V, F, S)


def round_path(P, r, steps=4):
    """a polyline with its corners rounded (radius r)"""
    if len(P) < 3:
        return P
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = Vector(P[i - 1]), Vector(P[i]), Vector(P[i + 1])
        d1 = (b - a); d2 = (c - b); L1, L2 = d1.length, d2.length; d1.normalize(); d2.normalize()
        rr = min(r, L1 * 0.45, L2 * 0.45)
        p0 = b - d1 * rr; p1 = b + d2 * rr
        for k in range(steps + 1):
            t = k / steps; out.append(tuple(p0 * (1 - t) ** 2 + b * 2 * t * (1 - t) + p1 * t * t))
    out.append(P[-1]); return out


def p_prism(poly, depth, axis='z', smooth=False):
    """a flat 2D polygon (x, y) extruded by depth along +z (then turned so z -> axis)"""
    n = len(poly); V = [(x, y, 0) for x, y in poly] + [(x, y, depth) for x, y in poly]
    F = []; S = []
    area = sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(n))
    order = list(range(n)) if area > 0 else list(range(n))[::-1]
    for i in range(n):
        a, b = order[i], order[(i + 1) % n]; F.append((a, b, n + b, n + a)); S.append(smooth)
    tris = tessellate_polygon([[Vector((x, y, 0)) for x, y in poly]])
    for t in tris:
        t = tuple(t); a_, b_, c_ = (poly[i] for i in t)
        tt = t if (b_[0] - a_[0]) * (c_[1] - a_[1]) - (b_[1] - a_[1]) * (c_[0] - a_[0]) > 0 else t[::-1]
        F.append(tuple(n + i for i in tt)); S.append(False)
        F.append(tuple(i for i in tt[::-1])); S.append(False)
    P = Part(V, F, S)
    if axis == 'x':
        P.V = [(z, x, y) for x, y, z in P.V]
    elif axis == 'y':
        P.V = [(x, z, y) for x, y, z in P.V]; P.F = [f[::-1] for f in P.F]
    return P


def p_grid(fn, ns, nt, smooth=True, closed_s=False):
    """a surface (s, t in 0..1) -> (x, y, z); UV = (s, t)"""
    V = []; UVp = []
    ms = ns if closed_s else ns + 1
    for j in range(nt + 1):
        for i in range(ms):
            V.append(tuple(fn(i / ns, j / nt))); UVp.append((i / ns, j / nt))
    F = []; S = []; UV = []
    for j in range(nt):
        for i in range(ns):
            i2 = (i + 1) % ms if closed_s else i + 1
            F.append((j * ms + i, j * ms + i2, (j + 1) * ms + i2, (j + 1) * ms + i)); S.append(smooth)
            UV.append([((i) / ns, j / nt), ((i + 1) / ns, j / nt), ((i + 1) / ns, (j + 1) / nt), (i / ns, (j + 1) / nt)])
    P = Part(V, F, S); P.UV = UV; return P


def p_ell(rx, ry, rz, nu=12, nv=8, z0=0.0):
    """an ellipsoid, centre (0, 0, z0 + rz)"""
    prof = [(0, -rz)] + [(math.sin(math.pi * k / nv), -math.cos(math.pi * k / nv) * rz) for k in range(1, nv)] + [(0, rz)]
    P = p_lathe([(r, z) for r, z in prof], nu)
    P.V = [(x * rx, y * ry, z + rz + z0) for x, y, z in P.V]
    return P


def text_part(txt, size, font, extrude=0.01, align='CENTER'):
    """a text mesh (Hebrew given in visual order): x right, y up -> returned with z up, the face toward -y"""
    cu = bpy.data.curves.new('txt', 'FONT'); cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.body = txt; cu.size = size; cu.extrude = extrude; cu.align_x = align; cu.align_y = 'BOTTOM'
    cu.fill_mode = 'BOTH'; cu.resolution_u = 3
    ob = bpy.data.objects.new('txt', cu); bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get(); me = ob.evaluated_get(dg).to_mesh()
    V = [(v.co.x, -v.co.z, v.co.y) for v in me.vertices]
    F = [tuple(p.vertices)[::-1] for p in me.polygons]
    P = Part(V, [f[::-1] for f in F], [False] * len(F))
    ob.evaluated_get(dg).to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    return P


def M_at(x=0, y=0, z=0, rz=0.0, rx=0.0, ry=0.0, s=1.0):
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ \
        Matrix.Rotation(math.radians(rx), 4, 'X')
    if not isinstance(s, (tuple, list)):
        s = (s, s, s)
    return m @ Matrix.Diagonal((s[0], s[1], s[2], 1.0))


class Acc:
    def __init__(self):
        self.V = []; self.F = []; self.S = []; self.UV = []


def tri_uv(P, scale, grain=None):
    """box-projected UVs in the part's own coordinates (metres / scale); grain: the axis the texture's u follows"""
    out = []
    for f in P.F:
        pts = [P.V[i] for i in f]; n = newell(pts); ax = max(range(3), key=lambda k: abs(n[k]))
        pair = [k for k in range(3) if k != ax]
        if ax != 2:
            pair = [k for k in pair if k != 2] + [2]          # (on walls, v goes up)
        if grain is not None and grain in pair and pair[0] != grain:
            pair = pair[::-1]
        out.append([(p[pair[0]] / scale, p[pair[1]] / scale) for p in pts])
    return out


def fit_uv(UV, rect):
    us = [u for f in UV for u, v in f]; vs = [v for f in UV for u, v in f]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs); du = max(1e-6, u1 - u0); dv = max(1e-6, v1 - v0)
    a, b, c, d = rect
    return [[(a + (u - u0) / du * (c - a), b + (v - v0) / dv * (d - b)) for u, v in f] for f in UV]


class ShopBuild:
    """the meshes of one shop: per material key and bevel flag, an accumulator; footprints, spots, lights"""
    def __init__(self, n):
        self.n = n; self.P = Place(n); self.acc = {}; self.solids = []; self.walls = []; self.spots = []; self.lights = []
        self.mats = {}

    def add(self, mat, P, M=None, uv=None, bevel=True, grain=None, cell=None, scale=None):
        """mat: a material key of this shop; uv: 'tri' (scale m per tile, the texture's real size by default),
        'cell' (the items atlas cell), 'own' (P.UV), or a fixed rect"""
        if cell is not None:
            UV = fit_uv(tri_uv(P, 1.0, grain), cell_rect(cell))
        elif P.UV is not None and uv in (None, 'own'):
            UV = P.UV
        else:
            sc = scale if scale else TEXSIZE.get(MATDEF[self.n][mat][0], 1.0) if mat in MATDEF[self.n] else 1.0
            UV = tri_uv(P, sc, grain)
        a = self.acc.setdefault((mat, bevel), Acc())
        M = M or Matrix.Identity(4); base = len(a.V)
        a.V += [tuple(M @ Vector(v)) for v in P.V]
        for f, s, u in zip(P.F, P.S, UV):
            a.F.append(tuple(base + i for i in f)); a.S.append(s); a.UV.append(u)

    # -- collision and people
    def solid(self, pts_uv, h, what, y0=0.0):
        self.solids.append(dict(ring=[list(map(lambda q: round(q, 3), self.P.xz(u, v))) for u, v in pts_uv],
                                y0=round(LEV0 + y0, 3), h=round(h, 3), what=what))

    def solid_rect(self, u0, u1, v0, v1, h, what, y0=0.0):
        self.solid([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], h, what, y0)

    def solid_disc(self, u, v, r, h, what, n=8):
        self.solid([(u + r * math.cos(2 * math.pi * k / n), v + r * math.sin(2 * math.pi * k / n)) for k in range(n)], h, what)

    def spot(self, u, v, face_u, face_v, kind, z=0.0):
        x, zz = self.P.xz(u, v)
        f = (self.P.r[0] * face_u + self.P.f[0] * face_v, self.P.r[1] * face_u + self.P.f[1] * face_v)
        self.spots.append(dict(x=round(x, 2), z=round(zz, 2), y=round(LEV0 + z, 2), yaw=round(math.atan2(f[0], f[1]), 4), kind=kind))

    # -- lights (Blender lights in the shop's frame; used by the bake and the previews, not exported)
    def light(self, kind, at, power, size=0.05, rot=(0, 0, 0), temp=3000, spot=None, shape=None, size_y=None):
        self.lights.append(dict(kind=kind, at=at, power=power, size=size, rot=rot, temp=temp, spot=spot, shape=shape, size_y=size_y))


# ================================================================ materials
# key -> (texture set or None, base colour factor (sRGB hex), normal strength, flags)
#   flags: 'lm' takes the lightmap, 'glass', 'lit' (emissive), 'double' (double sided)
MATDEF = {14: {}, 19: {}, 20: {}}


def mdef(shop, key, tex, colour='#ffffff', nstr=1.0, lm=True, glass=False, lit=None, double=False, rough=None, metal=None, alpha=1.0):
    MATDEF[shop][key] = (tex, dict(colour=colour, nstr=nstr, lm=lm and not glass and not lit, glass=glass, lit=lit, double=double or glass,
                             rough=rough, metal=metal, alpha=alpha))


IMGS = {}


def image(path, colour):
    k = (path, colour)
    if k not in IMGS:
        im = bpy.data.images.load(path, check_existing=False); im.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
        IMGS[k] = im
    return IMGS[k]


def plain_tex(name, rough, metal, colour='#ffffff'):
    """tiny generated maps for untextured materials (so every material has the three maps)"""
    p = os.path.join(TMP, 'plain_%s.jpg' % name)
    if not os.path.exists(p):
        c = np.zeros((8, 8, 3), np.float32) + hexc(colour); img_save(c, p + '.col.jpg', True)
        a = np.zeros((8, 8, 3), np.float32); a[..., 0] = 1; a[..., 1] = rough; a[..., 2] = metal; img_save(a, p + '.arm.jpg', False, 95)
        nn = np.zeros((8, 8, 3), np.float32) + np.array([0.5, 0.5, 1.0]); img_save(nn, p + '.nor.jpg', False, 95)
        open(p, 'w').write('x')
    return p + '.col.jpg', p + '.nor.jpg', p + '.arm.jpg'


def tex_files(tex):
    if tex in TEXSRC:
        return [os.path.join(CACHE, '%s_%s.jpg' % (tex, m)) for m in ('col', 'nor', 'arm')]
    return GEN[tex]


GEN = {}       # (generated texture sets: key -> (col, nor, arm) paths)


def build_material(shop, key):
    tex, o = MATDEF[shop][key]
    name = 's3_%d_%s' % (shop, key)
    if o['glass']:
        name = 's3_%d_%sGlass' % (shop, key)
    if o['lit']:
        name = 's3_%d_%sLit' % (shop, key)
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    for nd in list(N):
        if nd.type != 'OUTPUT_MATERIAL':
            N.remove(nd)
    out = [nd for nd in N if nd.type == 'OUTPUT_MATERIAL'][0]
    bsdf = N.new('ShaderNodeBsdfPrincipled'); L.new(bsdf.outputs[0], out.inputs[0])
    uvn = N.new('ShaderNodeUVMap'); uvn.uv_map = 'UVMap'
    if tex is None:
        rr = o['rough'] if o['rough'] is not None else 0.5; mm = o['metal'] or 0.0
        files = plain_tex(key + '_%d' % shop, rr, mm)
    else:
        files = tex_files(tex)
    col = N.new('ShaderNodeTexImage'); col.image = image(files[0], True); L.new(uvn.outputs[0], col.inputs[0])
    c = lin(hexc(o['colour']))
    if o['colour'].lower() != '#ffffff':
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = 1.0
        L.new(col.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = (c[0], c[1], c[2], 1)
        L.new(mix.outputs[2], bsdf.inputs['Base Color'])
    else:
        L.new(col.outputs[0], bsdf.inputs['Base Color'])
    nor = N.new('ShaderNodeTexImage'); nor.image = image(files[1], False); L.new(uvn.outputs[0], nor.inputs[0])
    nm = N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = o['nstr']; nm.uv_map = 'UVMap'
    L.new(nor.outputs[0], nm.inputs[1]); L.new(nm.outputs[0], bsdf.inputs['Normal'])
    arm = N.new('ShaderNodeTexImage'); arm.image = image(files[2], False); L.new(uvn.outputs[0], arm.inputs[0])
    sep = N.new('ShaderNodeSeparateColor'); L.new(arm.outputs[0], sep.inputs[0])
    L.new(sep.outputs[1], bsdf.inputs['Roughness']); L.new(sep.outputs[2], bsdf.inputs['Metallic'])
    if o['glass']:
        bsdf.inputs['Roughness'].default_value = 0.05
        for lk in list(L):
            if lk.to_socket == bsdf.inputs['Roughness'] or lk.to_socket == bsdf.inputs['Metallic']:
                L.remove(lk)
        bsdf.inputs['Metallic'].default_value = 0.0
        bsdf.inputs['Alpha'].default_value = o['alpha']
        m.surface_render_method = 'BLENDED'
    if o['lit']:
        lc = o['lit']
        if isinstance(lc, str) and lc.startswith('#'):
            e = lin(hexc(lc)); bsdf.inputs['Emission Color'].default_value = (e[0], e[1], e[2], 1)
        else:
            L.new(col.outputs[0], bsdf.inputs['Emission Color'])
        bsdf.inputs['Emission Strength'].default_value = 1.0
    m.use_backface_culling = not o['double']
    m['lm'] = bool(o['lm']); m['lit'] = bool(o['lit']); m['glass'] = bool(o['glass'])
    return m


# ================================================================ the shell, the shopfront, the sign
FONT_B = '/usr/share/fonts/truetype/freefont/FreeSansBold.ttf'
FONT_R = '/usr/share/fonts/truetype/freefont/FreeSans.ttf'
for _f in (FONT_B, FONT_R):
    if not os.path.exists(_f):
        FONT_B = FONT_R = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


def heb(s):
    """Hebrew in visual order (Blender lays text out left to right); numbers stay as they read"""
    import re
    return re.sub(r'\d[\d/.,:%]*\d%?|\d%', lambda m: m.group(0)[::-1], s[::-1].translate(str.maketrans('()', ')('))) if s else s


def quad(a, b, c, d, uvs=None):
    P = Part([a, b, c, d], [(0, 1, 2, 3)], [False]); P.UV = [list(uvs)] if uvs else None; return P


def front_v(sb, u):
    R = sb.P.room; a, b = R[0], R[1]
    return a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0])


def shell(sb, floor, wall, ceil, skirting='oak', wall_l=None, wall_r=None, wall_b=None):
    """floor, three walls, ceiling (one quad each, facing in), a skirting; the room R = [fl, fr, br, bl]"""
    R = sb.P.room; fl, fr, br, bl = R
    z0, z1 = FZ, CZ
    sb.add(floor, quad((fl[0], fl[1], z0), (fr[0], fr[1], z0), (br[0], br[1], z0), (bl[0], bl[1], z0)), grain=1)
    sb.add(ceil, quad((fl[0], fl[1], z1), (bl[0], bl[1], z1), (br[0], br[1], z1), (fr[0], fr[1], z1)))
    for (a, b), m in (((fl, bl), wall_l or wall), ((br, fr), wall_r or wall), ((bl, br), wall_b or wall)):
        sb.add(m, quad((a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)))
    # skirting: 8 cm, 1.4 cm proud (a thin box along each wall)
    for a, b in ((fl, bl), (bl, br), (br, fr)):
        d = Vector((b[0] - a[0], b[1] - a[1], 0)); L = d.length; ang = math.degrees(math.atan2(d.y, d.x))
        m = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z0))
        nrm_in = Vector((d.y, -d.x, 0)).normalized() * 0.007
        if skirting:
            sb.add(skirting, p_box(L - 0.02, 0.014, 0.08, bottom=False), M_at(*(m + nrm_in), rz=ang), grain=0)
    # walls for the game's collision (0.12 thick, behind the faces)
    for a, b in ((fl, bl), (bl, br), (br, fr)):
        d = nrm(sub(b, a)); o = (d[1], -d[0])        # (outward)
        ring = [a, b, add(b, mul(o, 0.12)), add(a, mul(o, 0.12))]
        sb.walls.append(dict(ring=[[round(c, 3) for c in sb.P.xz(*q)] for q in ring], y0=LEV0, h=round(DISP_H, 3)))


def shopfront(sb, frame='black'):
    """glass either side of a DOOR_W opening, aluminium profiles (5 x 8 cm), a header over the door with glass
    above it, a steel threshold; the glass in its own material (both sides)"""
    R = sb.P.room; uL, uR = R[0][0], R[1][0]; hd = DOOR_W / 2; zH = 2.55
    fv = lambda u: front_v(sb, u)
    def post(u, z0, z1, w=0.05):
        sb.add(frame, p_box(w, 0.08, z1 - z0), M_at(u, fv(u) + 0.04, z0))
    def rail(ua, ub, z, h=0.06):
        L = ub - ua; um = (ua + ub) / 2
        ang = math.degrees(math.atan2(fv(ub) - fv(ua), L))
        sb.add(frame, p_box(L, 0.08, h), M_at(um, fv(um) + 0.04, z, rz=ang), grain=0)
    gv = lambda u: fv(u) + 0.04
    for ua, ub in ((uL + 0.03, -hd - 0.03), (hd + 0.03, uR - 0.03)):
        sb.add('front', quad((ua, gv(ua), FZ + 0.1), (ub, gv(ub), FZ + 0.1), (ub, gv(ub), CZ - 0.05), (ua, gv(ua), CZ - 0.05)), uv='tri', scale=1.0)
        rail(ua, ub, FZ, 0.1)
        # (a vertical mullion half way, as real panes are not 2 m wide in one piece)
        post((ua + ub) / 2, FZ, CZ, 0.04)
    sb.add('front', quad((-hd, gv(-hd), zH + 0.12), (hd, gv(hd), zH + 0.12), (hd, gv(hd), CZ - 0.05), (-hd, gv(-hd), CZ - 0.05)), uv='tri', scale=1.0)
    for u in (uL + 0.025, uR - 0.025, -hd - 0.025, hd + 0.025):
        post(u, FZ, CZ)
    rail(-hd, hd, zH, 0.12); rail(uL, uR, CZ - 0.06, 0.06)
    sb.add('steel', p_box(DOOR_W, 0.16, 0.006, bottom=False), M_at(0, fv(0) + 0.02, FZ - 0.004), grain=0)
    # collision: the glass either side of the door
    for ua, ub in ((uL, -hd), (hd, uR)):
        ring = [(ua, fv(ua)), (ub, fv(ub)), (ub, fv(ub) + 0.1), (ua, fv(ua) + 0.1)]
        sb.walls.append(dict(ring=[[round(c, 3) for c in sb.P.xz(*q)] for q in ring], y0=LEV0, h=round(DISP_H, 3)))
    sb.door = (sb.P.xz(-hd, fv(-hd)), sb.P.xz(hd, fv(hd)))


def sign(sb, board, letters, he, en, he_h=0.30, en_h=0.12):
    """the lit sign over the shopfront: a board following the old band's four segments, its face 3 cm in front of
    the old sign (y 3.58..4.44 over the old 3.6..4.4), raised letters (Hebrew over English) 2 cm proud"""
    B = sb.P.band; z0, z1 = SHOP_H - 0.82 - 0.04, SHOP_H + 0.04
    for a, b in zip(B[:-1], B[1:]):
        d = Vector((b[0] - a[0], b[1] - a[1], 0)); L = d.length; ang = math.degrees(math.atan2(d.y, d.x))
        n_out = Vector((d.y, -d.x, 0)).normalized()
        if n_out.y > 0:
            n_out = -n_out
        m = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z0)) + n_out * 0.017
        sb.add(board, p_box(L, 0.026, z1 - z0), M_at(*m, rz=ang), grain=0)
    mid = Vector(((B[0][0] + B[4][0]) / 2, (B[0][1] + B[4][1]) / 2, 0))
    d = Vector((B[4][0] - B[0][0], B[4][1] - B[0][1], 0))
    if d.x < 0:          # (the band runs with s, which here is toward -u: read the letters left to right from outside)
        d = -d
    ang = math.degrees(math.atan2(d.y, d.x))
    vfront = min(q[1] for q in B) - 0.03
    t1 = text_part(heb(he), he_h, FONT_B, 0.01)
    t2 = text_part(en, en_h, FONT_B, 0.008)
    sb.add(letters, t1, M_at(mid.x, vfront - 0.012, z0 + 0.36, rz=ang), uv='tri', scale=1.0, bevel=False)
    sb.add(letters, t2, M_at(mid.x, vfront - 0.010, z0 + 0.14, rz=ang), uv='tri', scale=1.0, bevel=False)


# ================================================================ shared furniture and fittings
def downlight(sb, u, v, power=60.0, cz=None, trim='items'):
    cz = CZ if cz is None else cz
    sb.add(trim, p_cyl(0.065, 0.012, 20, bottom=True, top=False), M_at(u, v, cz - 0.012), cell='powder_white')
    sb.add('lamp', p_cyl(0.05, 0.002, 16, top=False), M_at(u, v, cz - 0.0135), uv='tri', scale=1.0, bevel=False)
    sb.light('SPOT', (u, v, cz - 0.03), power, size=0.04, spot=(math.radians(100), 0.6))


def led_strip(sb, a, b, power_per_m=15.0, w=0.012, facing=(0, 0, -1), mat='lamp'):
    """a lit strip from a to b (local points), the light an area facing `facing`"""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; ang = math.degrees(math.atan2(d.y, d.x))
    m = (a + b) / 2
    f = Vector(facing)
    if abs(f.z) > 0.5:
        sb.add(mat, p_box(L, w, 0.004), M_at(m.x, m.y, m.z - (0.004 if f.z < 0 else 0), rz=ang), uv='tri', scale=1.0, bevel=False)
        rot = (0, 0, math.radians(ang)) if f.z < 0 else (math.pi, 0, math.radians(ang))
    else:
        sb.add(mat, p_box(L, 0.004, w), M_at(m.x, m.y, m.z - w / 2, rz=ang), uv='tri', scale=1.0, bevel=False)
        yaw = math.atan2(f.y, f.x)
        rot = (math.pi / 2, 0, yaw + math.pi / 2)
    sb.light('AREA', tuple(m + f * 0.01), power_per_m * L, size=L, size_y=0.03, rot=rot, shape='RECTANGLE')


def pendant(sb, u, v, zb=1.62, shade='black', power=14.0, kind='dome'):
    """a pendant: canopy, cord, a metal shade, a lit diffuser and bulb"""
    sb.add('items', p_cyl(0.05, 0.025, 16, bottom=True, top=False), M_at(u, v, CZ - 0.025), cell='powder_black')
    sb.add('items', p_cyl(0.003, CZ - 0.025 - (zb + 0.24), 6, top=False, bottom=False), M_at(u, v, zb + 0.24), cell='plastic_black', bevel=False)
    if kind == 'dome':
        prof = [(0.012, 0.24), (0.03, 0.235), (0.07, 0.21), (0.12, 0.15), (0.15, 0.07), (0.165, 0.0), (0.16, 0.0), (0.145, 0.065),
                (0.115, 0.14), (0.065, 0.2), (0.028, 0.226), (0.012, 0.23)]
    else:          # (a cone)
        prof = [(0.015, 0.28), (0.035, 0.275), (0.13, 0.03), (0.135, 0.0), (0.13, 0.0), (0.125, 0.03), (0.03, 0.265), (0.015, 0.27)]
    sb.add(shade, p_lathe(prof[::-1], 24), M_at(u, v, zb), uv='tri', scale=0.5, bevel=False)
    sb.add('lamp', p_ell(0.035, 0.035, 0.045, 12, 8), M_at(u, v, zb + 0.05), uv='tri', scale=1.0, bevel=False)
    sb.add('lamp', p_cyl(0.15 if kind == 'dome' else 0.12, 0.002, 24, top=False), M_at(u, v, zb + 0.012), uv='tri', scale=1.0, bevel=False)
    sb.light('POINT', (u, v, zb + 0.07), power, size=0.05)


def leaf_part(L, W, fold=0.35, droop=0.3, nt=4, ns=2):
    """a broad leaf along +x: an ellipse-ish outline folded along the midrib, curving down; UV across x the cell"""
    def fn(s, t):
        x = t * L; w = W * 0.5 * math.sin(math.pi * min(1.0, t ** 0.75)) * (1 - 0.15 * t)
        y = (s - 0.5) * 2 * w; z = -abs(s - 0.5) * 2 * w * fold * 0.5 - droop * L * t * t
        return (x, y, z)
    P = p_grid(fn, ns, nt)
    P.UV = [[(t, s) for s, t in f] for f in P.UV]      # (the vein runs along the cell's v: leaf length)
    P.UV = [[(s, t) for t, s in f] for f in P.UV]
    return P


def plant(sb, u, v, h=1.5, seed=1, pot='pot_white', pot_r=0.2, pot_h=0.38):
    """a broad-leaf potted plant (a rubber-plant kind): a tapered pot, soil, three stems with leaves"""
    r = np.random.default_rng(seed)
    prof = [(0.0, 0.0), (pot_r * 0.78, 0.0), (pot_r * 0.8, 0.01), (pot_r, pot_h - 0.01), (pot_r, pot_h), (pot_r - 0.012, pot_h),
            (pot_r * 0.97 - 0.012, pot_h - 0.04)]
    sb.add('items', p_lathe(prof, 20), M_at(u, v, FZ), cell=pot, bevel=False)
    sb.add('items', p_cyl(pot_r * 0.95 - 0.012, 0.004, 20, bottom=False), M_at(u, v, FZ + pot_h - 0.045), cell='soil', bevel=False)
    sb.solid_disc(u, v, pot_r + 0.03, h, 'plant')
    ncs = 3
    for k in range(ncs):
        a0 = 2 * math.pi * k / ncs + r.random(); lean = 0.08 + 0.1 * r.random(); top = h * (0.75 + 0.25 * r.random())
        P = []
        for q in range(6):
            t = q / 5; P.append((u + math.cos(a0) * lean * t * t, v + math.sin(a0) * lean * t * t, FZ + pot_h - 0.04 + (top - pot_h) * t))
        sb.add('items', p_tube(P, 0.009, 6), cell='wood_dark', bevel=False)
        nl = int(5 + 3 * r.random())
        for j in range(nl):
            t = 0.25 + 0.75 * j / (nl - 1)
            i = min(4, int(t * 5)); f = t * 5 - i
            pa, pb = Vector(P[i]), Vector(P[i + 1]); p = pa.lerp(pb, f)
            yaw = r.random() * 360; L = 0.2 + 0.12 * (1 - t) + 0.05 * r.random()
            leaf = leaf_part(L, L * 0.55, droop=0.25 + 0.2 * r.random())
            pitch = -25 - 30 * r.random() + 40 * t
            sb.add('leaves', leaf, M_at(*p, rz=yaw, ry=-pitch), cell='leaf' if r.random() < 0.6 else 'leaf_dark', bevel=False)
        # (a top leaf pointing up)
        leaf = leaf_part(0.16, 0.08, droop=0.0); sb.add('leaves', leaf, M_at(*P[-1], rz=r.random() * 360, ry=-70), cell='leaf', bevel=False)


def chair(sb, u, v, face, seat='leather', frame='black', back='oak'):
    """a bistro chair: four splayed tube legs, stretchers, an upholstered seat, a bent plywood back on two posts;
    face: the way the sitter looks (u, v)"""
    yaw = math.degrees(math.atan2(face[0], -face[1]))
    M0 = M_at(u, v, FZ, rz=yaw)
    zs = 0.44
    legs = [(-0.18, -0.17), (0.18, -0.17), (0.18, 0.17), (-0.18, 0.17)]
    for i, (x, y) in enumerate(legs):
        bx, by = x * 1.16, y * 1.16
        if i >= 2:      # (the back legs run up as the back posts)
            P = [(bx, by + 0.02, 0.0), (x, y, zs - 0.03), (x, y + 0.03, 0.62), (x * 0.98, y + 0.06, 0.84)]
            sb.add(frame, p_tube(round_path(P, 0.06, 3), 0.011, 8), M0, uv='tri', scale=0.5, bevel=False)
        else:
            sb.add(frame, p_tube([(bx, by, 0.0), (x, y, zs - 0.03)], 0.011, 8), M0, uv='tri', scale=0.5, bevel=False)
        sb.add('items', p_cyl(0.012, 0.006, 8, top=True, bottom=False), M0 @ M_at(bx, by + (0.02 if i >= 2 else 0), 0), cell='rubber', bevel=False)
    for (a, b) in ((0, 1), (1, 2), (2, 3), (3, 0)):
        pa = Vector(legs[a]) * 1.08; pb = Vector(legs[b]) * 1.08
        sb.add(frame, p_tube([(pa.x, pa.y, 0.2), (pb.x, pb.y, 0.2)], 0.007, 6, caps=False), M0, uv='tri', scale=0.5, bevel=False)
    sb.add(frame, p_box(0.42, 0.40, 0.025), M0 @ M_at(0, 0, zs - 0.035))
    sb.add(seat, p_rbox(0.44, 0.42, 0.055, 0.022, 2, bottom=False), M0 @ M_at(0, -0.005, zs - 0.012), bevel=False)
    def bandp(s, t, off):
        a = (s - 0.5) * 1.1; R = 0.45 + off
        return (math.sin(a) * R, 0.2 - 0.45 + math.cos(a) * R + 0.02 * t, 0.66 + t * 0.17)
    V = []; F = []; S = []
    for j, t in enumerate((0.0, 1.0)):
        for off in (0.0, 0.014):
            for k in range(11):
                V.append(bandp(k / 10, t, off))
    # index: ring(t, off) = (j*2 + o) * 11 + k
    I = lambda j, o, k: (j * 2 + o) * 11 + k
    for k in range(10):
        F += [(I(0, 0, k), I(0, 0, k + 1), I(1, 0, k + 1), I(1, 0, k)),          # (front, toward the sitter: inner)
              (I(0, 1, k + 1), I(0, 1, k), I(1, 1, k), I(1, 1, k + 1)),          # (back)
              (I(1, 0, k), I(1, 0, k + 1), I(1, 1, k + 1), I(1, 1, k)),          # (top)
              (I(0, 1, k), I(0, 1, k + 1), I(0, 0, k + 1), I(0, 0, k))]          # (bottom)
    F += [(I(0, 0, 0), I(1, 0, 0), I(1, 1, 0), I(0, 1, 0)), (I(0, 1, 10), I(1, 1, 10), I(1, 0, 10), I(0, 0, 10))]
    Pb = Part(V, F, [True] * (len(F) - 2) + [False, False])
    sb.add(back, Pb, M0, grain=0, bevel=False)
    c = math.cos(math.radians(yaw)); s_ = math.sin(math.radians(yaw))
    sb.solid([(u + x * c - y * s_, v + x * s_ + y * c) for x, y in ((-0.22, -0.22), (0.22, -0.22), (0.22, 0.24), (-0.22, 0.24))], 0.85, 'chair')
    sb.spot(u, v, face[0], face[1], 'seat')


def pedestal_table(sb, u, v, w=0.62, d=0.62, top='marble', base='black', h=0.75, rot=0.0, round_=False):
    """a cafe table on a central column: a 3 cm top (square or round) on a frame, a cast base"""
    M0 = M_at(u, v, FZ, rz=rot)
    if round_:
        sb.add(top, p_cyl(w / 2, 0.03, 40), M0 @ M_at(0, 0, h - 0.03), bevel=True)
    else:
        sb.add(top, p_box(w, d, 0.03), M0 @ M_at(0, 0, h - 0.03))
    sb.add(base, p_box(w * 0.55, d * 0.55, 0.02), M0 @ M_at(0, 0, h - 0.052))
    sb.add(base, p_cyl(0.032, h - 0.11, 16), M0 @ M_at(0, 0, 0.06), uv='tri', scale=0.5)
    prof = [(0.0, 0.0), (0.22, 0.0), (0.222, 0.008), (0.2, 0.02), (0.08, 0.045), (0.045, 0.06), (0.0, 0.065)]
    sb.add(base, p_lathe(prof, 20), M0, uv='tri', scale=0.5, bevel=False)
    if round_:
        sb.solid_disc(u, v, w / 2, h, 'table', 12)
    else:
        c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        sb.solid([(u + x * c - y * s_, v + x * s_ + y * c) for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))], h, 'table')


def cup(sb, u, v, z, saucer=True, cell='ceramic', s=1.0, upside=False):
    if upside:          # (upside down: no inside, a plain shell)
        prof = [(0.0, 0.0), (0.024, 0.0), (0.036, 0.05), (0.038, 0.062), (0.0, 0.062)]
        sb.add('items', p_lathe(prof, 12), M_at(u, v, z + 0.062 * s, rx=180, s=s), cell=cell, bevel=False)
        return
    zc = z + (0.006 if saucer else 0)
    prof = [(0.0, 0.0), (0.024, 0.0), (0.036, 0.05), (0.038, 0.062), (0.034, 0.062), (0.03, 0.048)]
    sb.add('items', p_lathe(prof, 12), M_at(u, v, zc, s=s), cell=cell, bevel=False)
    sb.add('items', p_cyl(0.031, 0.001, 10, bottom=False), M_at(u, v, zc + 0.047 * s, s=s), cell='coffee', bevel=False)
    sb.add('items', p_tube([(0.034, 0, 0.045), (0.05, 0, 0.042), (0.052, 0, 0.022), (0.03, 0, 0.018)], 0.004, 5, caps=False), M_at(u, v, zc, s=s), cell=cell, bevel=False)
    if saucer:
        sp = [(0.0, 0.0), (0.045, 0.0), (0.068, 0.008), (0.062, 0.009), (0.0, 0.005)]
        sb.add('items', p_lathe(sp, 14), M_at(u, v, z), cell=cell, bevel=False)


def takeaway_stack(sb, u, v, z, n=8):
    prof = [(0.0, 0.0), (0.03, 0.0), (0.043, 0.11 + 0.012 * n), (0.046, 0.115 + 0.012 * n), (0.0, 0.115 + 0.012 * n)]
    sb.add('items', p_lathe(prof, 16), M_at(u, v, z), cell='kraft', bevel=False)


def frame_print(sb, u, v, z, w, h, yaw, cell):
    """a framed print on a wall (its face toward -y in its own frame, turned by yaw degrees)"""
    M = M_at(u, v, z, rz=yaw)
    sb.add('oakdark', p_box(w, 0.025, h), M, grain=0)
    sb.add('items', quad((-w / 2 + 0.03, -0.0005, 0.03), (w / 2 - 0.03, -0.0005, 0.03), (w / 2 - 0.03, -0.0005, h - 0.03),
                         (-w / 2 + 0.03, -0.0005, h - 0.03)), M_at(u, v, z, rz=yaw) @ M_at(0, -0.0125, 0), cell=cell, bevel=False)


def WM(sb, wall, s, off=0.0):
    """a wall's frame at s (v on the side walls, u on the back wall): x to the right as you face the wall, y into
    the wall, z up; the origin on the wall's face (off: moved out into the room)"""
    R = sb.P.room; fl, fr, br, bl = R
    if wall == 'L':
        a, b = fl, bl; t = (s - a[1]) / (b[1] - a[1])
    elif wall == 'R':
        a, b = br, fr; t = (s - a[1]) / (b[1] - a[1])
    else:
        a, b = bl, br; t = (s - a[0]) / (b[0] - a[0])
    p = lerp(a, b, t); d = nrm(sub(b, a))
    x = d
    y = (-x[1], x[0])        # (x right, y forward (into the wall), z up: y = z cross x)
    M = Matrix(((x[0], y[0], 0, p[0] - y[0] * off), (x[1], y[1], 0, p[1] - y[1] * off), (0, 0, 1, 0), (0, 0, 0, 1)))
    return M


def wall_u(sb, side, v):
    l, r = sb.P.halfw(v); return l if side == 'L' else r


def render_text_tex(items, W, H, bg, path):
    """a texture of text drawn by Cycles: items (text, x 0..1, y 0..1 (baseline, from the bottom), size (fraction of
    H), colour hex, align); Hebrew given in visual order; returns the path of a JPEG"""
    sc0 = bpy.context.window.scene if bpy.context.window else bpy.context.scene
    S = bpy.data.scenes.new('txt'); S.render.engine = 'CYCLES'; S.cycles.samples = 16; S.cycles.device = 'CPU'
    S.render.resolution_x = W; S.render.resolution_y = H; S.view_settings.view_transform = 'Standard'
    S.view_settings.look = 'None'; S.render.film_transparent = False
    w = bpy.data.worlds.new('txtw'); w.use_nodes = True; c = lin(hexc(bg))
    w.node_tree.nodes['Background'].inputs[0].default_value = (c[0], c[1], c[2], 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    S.world = w
    cam = bpy.data.objects.new('tc', bpy.data.cameras.new('tc')); S.collection.objects.link(cam); S.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = W / H; cam.location = (W / H / 2, 0.5, 5)
    for txt, x, y, size, col, align in items:
        cu = bpy.data.curves.new('t', 'FONT'); cu.font = bpy.data.fonts.load(FONT_B if size > 0.06 else FONT_R, check_existing=True)
        cu.body = txt; cu.size = size; cu.align_x = align
        ob = bpy.data.objects.new('t', cu); S.collection.objects.link(ob); ob.location = (x * W / H, y, 0)
        m = bpy.data.materials.new('tm'); m.use_nodes = True; nt = m.node_tree
        for nd in list(nt.nodes):
            if nd.type != 'OUTPUT_MATERIAL':
                nt.nodes.remove(nd)
        e = nt.nodes.new('ShaderNodeEmission'); cc = lin(hexc(col)); e.inputs[0].default_value = (cc[0], cc[1], cc[2], 1)
        nt.links.new(e.outputs[0], [nd for nd in nt.nodes if nd.type == 'OUTPUT_MATERIAL'][0].inputs[0])
        cu.materials.append(m)
    S.render.filepath = os.path.join(TMP, 'txt.png'); S.render.image_settings.file_format = 'PNG'
    with bpy.context.temp_override(scene=S):
        bpy.ops.render.render(write_still=True, scene=S.name)
    im = bpy.data.images.load(S.render.filepath); a = img_pixels(im)[::-1][::-1]
    out = os.path.join(TMP, os.path.basename(path)); img_save(a[..., :3], out, True, 90)
    bpy.data.images.remove(im); bpy.data.scenes.remove(S)
    return out


# ================================================================ the cafe (n = 14)
def cafe_mats():
    n = 14
    mdef(n, 'floor', 'herring', '#e8dccb', 1.0)
    mdef(n, 'oak', 'oak', '#ffffff', 0.8)
    mdef(n, 'oakdark', 'oak', '#8a6446', 0.8)
    mdef(n, 'slats', 'oak', '#fffaf4', 0.8)
    mdef(n, 'marble', 'marble', '#ffffff', 0.6)
    mdef(n, 'plaster', 'plaster', '#f1e9dc', 0.35)
    mdef(n, 'ceiling', 'plaster', '#2a2622', 0.3)
    mdef(n, 'tiles', 'subway', '#f4efe6', 1.0)
    mdef(n, 'velvet', 'velvet', '#3f8f5a', 1.0)
    mdef(n, 'leather', 'leather', '#d7a77a', 0.8)
    mdef(n, 'metal', 'metal', '#ffffff', 0.6)
    mdef(n, 'black', 'metal', '#2a2a2a', 0.4)
    mdef(n, 'brass', 'metal', '#d4ad6e', 0.4)
    mdef(n, 'steel', 'metal', '#c8c8c8', 0.4)
    mdef(n, 'items', 'items', '#ffffff', 0.5)
    mdef(n, 'leaves', 'items', '#ffffff', 0.6, double=True)
    mdef(n, 'croissant', 'croissant', '#ffffff', 1.0)
    mdef(n, 'front', None, '#d9e6e8', glass=True, alpha=0.16)
    mdef(n, 'case', None, '#e6f0f0', glass=True, alpha=0.12)
    mdef(n, 'lamp', None, '#ffe6bf', lit='#ffe2b8')
    mdef(n, 'letters', None, '#fff2dc', lit='#fff0d8')
    mdef(n, 'menu', 'menu', '#ffffff', lit='tex')
    mdef(n, 'screen', 'screens', '#ffffff', lit='tex')
    mdef(n, 'board', None, '#24352b', lm=False, rough=0.45, metal=0.3)


def croissant_part():
    """Poly Haven's croissant (CC0), decimated to about 450 triangles, its own UVs"""
    g = fetch_model('croissant')
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=g)
    ob = [o for o in bpy.data.objects if o not in before and o.type == 'MESH'][0]
    mod = ob.modifiers.new('d', 'DECIMATE'); mod.ratio = 0.13
    dg = bpy.context.evaluated_depsgraph_get(); me = ob.evaluated_get(dg).to_mesh()
    mw = ob.matrix_world
    V = [tuple(mw @ v.co) for v in me.vertices]
    uvl = me.uv_layers[0].data
    F = []; UV = []
    for p in me.polygons:
        F.append(tuple(p.vertices)); UV.append([tuple(uvl[li].uv) for li in p.loop_indices])
    ob.evaluated_get(dg).to_mesh_clear()
    # (its textures into the generated set, re-encoded)
    d = os.path.dirname(g)
    if 'croissant' not in GEN:
        outs = []
        for m, nm, colour in (('col', 'croissant_diff_1k.jpg', True), ('nor', 'croissant_nor_gl_1k.jpg', False), ('arm', 'croissant_arm_1k.jpg', False)):
            im = img_load(os.path.join(d, 'textures', nm), colour); a = img_pixels(im); bpy.data.images.remove(im)
            a = a[::2, ::2]        # (512 px is plenty for a 20 cm pastry)
            p = os.path.join(TMP, 'croissant_%s.jpg' % m); img_save(a, p, colour); outs.append(p)
        GEN['croissant'] = outs
    for o in [o for o in bpy.data.objects if o not in before]:
        bpy.data.objects.remove(o)
    # (centre it, bottom on 0, long axis along x)
    xs = [v[0] for v in V]; ys = [v[1] for v in V]; zs = [v[2] for v in V]
    cx, cy, z0 = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)
    P = Part([(x - cx, y - cy, z - z0) for x, y, z in V], F, [True] * len(F)); P.UV = UV
    log('croissant tris', sum(len(f) - 2 for f in F))
    return P


def menu_texture():
    if 'menu' in GEN:
        return
    he = [('אספרסו', '9'), ('אמריקנו', '11'), ('הפוך', '13'), ('קפוצ\'ינו', '13'), ('לאטה', '14'), ('תה נענע', '10'),
          ('קרואסון חמאה', '12'), ('עוגת גבינה', '22'), ('טוסט', '29'), ('סלט עונה', '42')]
    items = [(heb('תפריט'), 0.5, 0.86, 0.1, '#f4e3c3', 'CENTER'), ('MENU', 0.5, 0.79, 0.045, '#d9c3a0', 'CENTER')]
    for i, (nm, pr) in enumerate(he):
        col_, row = (0 if i < 5 else 1), i % 5
        xr = 0.47 if col_ == 0 else 0.95
        y = 0.64 - row * 0.12
        items.append((heb(nm), xr, y, 0.062, '#f3ede2', 'RIGHT'))
        items.append((pr, xr - 0.4, y, 0.062, '#e6b866', 'LEFT'))
    items.append((heb('קפה קלוי במקום · חלב צמחי ללא תוספת'), 0.5, 0.04, 0.04, '#bfae92', 'CENTER'))
    p = render_text_tex(items, 1536, 512, '#23211d', 'menu.jpg')
    a = img_pixels(img_load(p, True))
    # (a slate texture: faint chalk smudges)
    n_ = vnoise(a.shape[0], a.shape[1], 6, 18, 9)[..., None]
    a[..., :3] = a[..., :3] * (0.95 + 0.1 * n_)
    img_save(a[..., :3], p, True, 90)
    arm = np.zeros((8, 8, 3), np.float32) + np.array([1, 0.7, 0]); img_save(arm, p + '.arm.jpg', False)
    nn = np.zeros((8, 8, 3), np.float32) + np.array([0.5, 0.5, 1.0]); img_save(nn, p + '.nor.jpg', False)
    GEN['menu'] = (p, p + '.nor.jpg', p + '.arm.jpg')


def espresso_machine(sb, M):
    """a two-group espresso machine (front toward -y), on its counter"""
    for x in (-0.33, 0.33):
        for y in (-0.2, 0.2):
            sb.add('items', p_cyl(0.02, 0.05, 10), M @ M_at(x, y, 0), cell='rubber', bevel=False)
    sb.add('metal', p_box(0.74, 0.5, 0.34), M @ M_at(0, 0.02, 0.05), grain=0)
    sb.add('black', p_box(0.76, 0.52, 0.025), M @ M_at(0, 0.02, 0.39), grain=0)
    sb.add('steel', p_box(0.72, 0.48, 0.012), M @ M_at(0, 0.02, 0.415), grain=0)
    rail = [(-0.36, -0.22, 0.44), (0.36, -0.22, 0.44), (0.36, 0.25, 0.44), (-0.36, 0.25, 0.44), (-0.36, -0.22, 0.44)]
    sb.add('items', p_tube(round_path(rail, 0.04, 3), 0.005, 6), M, cell='chrome', bevel=False)
    for x in (-0.36, 0.36):
        for y in (-0.22, 0.25):
            sb.add('items', p_cyl(0.006, 0.03, 6), M @ M_at(x, y, 0.415), cell='chrome', bevel=False)
    # the front's overhang with the group heads, the control panel, gauges
    sb.add('metal', p_box(0.74, 0.1, 0.13), M @ M_at(0, -0.27, 0.26), grain=0)
    sb.add('items', p_box(0.5, 0.006, 0.07), M @ M_at(0, -0.323, 0.29), cell='plastic_black')
    for x in (-0.12, 0.12):
        sb.add('items', p_cyl(0.028, 0.012, 16), M @ M_at(x, -0.318, 0.325, rx=90), cell='ceramic', bevel=False)
        sb.add('items', p_cyl(0.032, 0.006, 16, top=False), M @ M_at(x, -0.312, 0.325, rx=90), cell='chrome', bevel=False)
    for x in (-0.2, 0.2):
        sb.add('items', p_cyl(0.045, 0.05, 16), M @ M_at(x, -0.28, 0.21), cell='chrome', bevel=False)
        sb.add('items', p_cyl(0.042, 0.03, 16), M @ M_at(x, -0.28, 0.18), cell='steel', bevel=False)
        sb.add('items', p_tube([(x, -0.32, 0.19), (x, -0.47, 0.17)], 0.012, 8), M, cell='plastic_black', bevel=False)
        sb.add('items', p_cyl(0.009, 0.015, 8), M @ M_at(x, -0.28, 0.165), cell='steel', bevel=False)
    for x in (-0.33, 0.33):
        sb.add('items', p_tube(round_path([(x, -0.3, 0.3), (x * 1.08, -0.34, 0.25), (x * 1.1, -0.38, 0.12)], 0.04, 3), 0.005, 6), M, cell='chrome', bevel=False)
        sb.add('items', p_cyl(0.012, 0.04, 8), M @ M_at(x, -0.3, 0.29), cell='plastic_black', bevel=False)
    # the drip tray (a grille of slots)
    sb.add('steel', p_box(0.7, 0.2, 0.035), M @ M_at(0, -0.35, 0.05), grain=0)
    for k in range(9):
        sb.add('items', p_box(0.66, 0.006, 0.002, bottom=False), M @ M_at(0, -0.43 + k * 0.019, 0.085), cell='plastic_black', bevel=False)


def grinder(sb, M):
    sb.add('black', p_box(0.2, 0.26, 0.16), M @ M_at(0, 0, 0), grain=0)
    sb.add('black', p_cyl(0.075, 0.2, 20), M @ M_at(0, 0.03, 0.16), uv='tri', scale=0.5)
    sb.add('steel', p_cyl(0.08, 0.02, 20), M @ M_at(0, 0.03, 0.36), uv='tri', scale=0.5)
    hop = [(0.03, 0.0), (0.04, 0.02), (0.085, 0.17), (0.09, 0.19), (0.0, 0.19)]
    sb.add('items', p_lathe([(0.0, 0.0)] + [(r * 0.94, z * 0.75) for r, z in hop[:-1]] + [(0.0, 0.19 * 0.75)], 20), M @ M_at(0, 0.03, 0.38), cell='beans', bevel=False)
    sb.add('case', p_lathe(hop, 20), M @ M_at(0, 0.03, 0.38), uv='tri', scale=1.0, bevel=False)
    sb.add('black', p_cyl(0.092, 0.025, 20), M @ M_at(0, 0.03, 0.57), uv='tri', scale=0.5)
    sb.add('steel', p_box(0.05, 0.08, 0.03), M @ M_at(0, -0.12, 0.2), grain=0)
    sb.add('steel', p_box(0.12, 0.03, 0.012), M @ M_at(0, -0.12, 0.09), grain=0)
    sb.add('items', p_box(0.16, 0.12, 0.015), M @ M_at(0, -0.06, 0.0), cell='plastic_black')


def pastry(sb, kind, x, y, z, r_, CR):
    """small baked things on a tray: kind in croissant, bun, muffin, cake, tart, cookie"""
    rot = r_.random() * 360
    if kind == 'croissant':
        sb.add('croissant', CR, M_at(x, y, z, rz=rot, s=0.9 + 0.15 * r_.random()), bevel=False)
    elif kind == 'bun':
        sb.add('items', p_ell(0.05, 0.05, 0.028, 12, 6), M_at(x, y, z), cell='dough', bevel=False)
        sb.add('items', p_ell(0.025, 0.04, 0.006, 8, 4), M_at(x, y, z + 0.048, rz=rot), cell='choc', bevel=False)
    elif kind == 'muffin':
        sb.add('items', p_cyl(0.032, 0.045, 14, r2=0.04), M_at(x, y, z), cell='kraft', bevel=False)
        sb.add('items', p_ell(0.048, 0.048, 0.03, 14, 6), M_at(x, y, z + 0.035), cell='dough_dark', bevel=False)
    elif kind == 'cake':
        sb.add('items', p_cyl(0.11, 0.07, 28), M_at(x, y, z), cell='cream', uv='tri', bevel=False)
        sb.add('items', p_cyl(0.105, 0.012, 28), M_at(x, y, z + 0.07), cell='berry', bevel=False)
        for k in range(8):
            a = 2 * math.pi * k / 8
            sb.add('items', p_ell(0.014, 0.014, 0.012, 8, 4), M_at(x + 0.08 * math.cos(a), y + 0.08 * math.sin(a), z + 0.08), cell='strawberry', bevel=False)
    elif kind == 'tart':
        sb.add('items', p_cyl(0.07, 0.022, 20, r2=0.075), M_at(x, y, z), cell='dough', bevel=False)
        sb.add('items', p_cyl(0.064, 0.004, 20), M_at(x, y, z + 0.02), cell='lemon' if r_.random() < 0.5 else 'pistachio', bevel=False)
    elif kind == 'cookie':
        sb.add('items', p_cyl(0.045, 0.012, 14), M_at(x, y, z, ry=8), cell='dough', bevel=False)


def vitrine(sb, u0, u1, v0, v1, z0, CR):
    """a pastry case on the counter: a steel base, a curved front glass toward +u, flat top, the barista's side
    open with sliding glass, two tiers, a light strip under the top"""
    zt = z0 + 0.42; W = u1 - u0; L = v1 - v0; vm = (v0 + v1) / 2
    sb.add('steel', p_box(W, L, 0.04), M_at((u0 + u1) / 2, vm, z0), grain=1)
    sb.add('black', p_box(W, L, 0.015), M_at((u0 + u1) / 2, vm, zt), grain=1)
    # the curved front: from (u1, z0+0.04) up and back to (u1-0.25, zt)
    def fn(s, t):
        a = t * math.pi / 2; return (u1 - 0.25 + 0.25 * math.cos(a), v0 + 0.02 + s * (L - 0.04), z0 + 0.04 + (zt - z0 - 0.04) * math.sin(a))
    G = p_grid(fn, 1, 8)
    G.F = [f[::-1] for f in G.F]; G.UV = [u[::-1] for u in G.UV]
    sb.add('case', G, bevel=False)
    # the ends (glass) and posts
    prof = [(u1 - 0.25 + 0.25 * math.cos(k * math.pi / 16), z0 + 0.04 + (zt - z0 - 0.04) * math.sin(k * math.pi / 16)) for k in range(9)] + [(u0, zt), (u0, z0 + 0.04)]
    for vv in (v0 + 0.01, v1 - 0.01):
        E = p_prism([(a, b) for a, b in prof], 0.006, axis='y')
        sb.add('case', E, M_at(0, vv - 0.003, 0), uv='tri', scale=1.0, bevel=False)
    for vv in (v0 + 0.01, v1 - 0.01):
        sb.add('steel', p_box(0.02, 0.02, zt - z0 - 0.04), M_at(u0 + 0.01, vv, z0 + 0.04))
    # the tiers: the base tray and a glass shelf; the barista's sliding doors
    sb.add('steel', p_box(W - 0.06, L - 0.04, 0.01), M_at((u0 + u1) / 2 - 0.02, vm, z0 + 0.04), grain=1)
    sb.add('case', p_box(W - 0.28, L - 0.04, 0.008), M_at(u0 + (W - 0.28) / 2 + 0.02, vm, z0 + 0.22), uv='tri', scale=1.0, bevel=False)
    for k, (va, vb) in enumerate(((v0 + 0.02, vm + 0.01), (vm - 0.01, v1 - 0.02))):
        sb.add('case', p_box(0.006, vb - va, zt - z0 - 0.06), M_at(u0 + 0.01 + 0.012 * k, (va + vb) / 2, z0 + 0.05), uv='tri', scale=1.0, bevel=False)
    led_strip(sb, (u1 - 0.3, v0 + 0.05, zt - 0.002), (u1 - 0.3, v1 - 0.05, zt - 0.002), 14.0)
    r_ = np.random.default_rng(14)
    # bottom tier: croissants and buns on trays; top: cakes and tarts
    for k in range(5):
        vv = v0 + 0.14 + k * (L - 0.28) / 4
        pastry(sb, 'croissant', (u0 + u1) / 2 + 0.06, vv, z0 + 0.05, r_, CR)
        pastry(sb, 'bun' if k % 2 else 'muffin', u0 + 0.12, vv, z0 + 0.05, r_, CR)
    for k, kind in enumerate(('cake', 'tart', 'tart', 'cake')):
        pastry(sb, kind, u0 + 0.16 + (0.06 if kind == 'tart' else 0), v0 + 0.17 + k * (L - 0.34) / 3, z0 + 0.228, r_, CR)


def counter(sb, u0, u1, v0, v1, h=1.02, top='marble'):
    """a counter: a fluted oak front toward +u, oak ends, a black toe kick, a marble top with a 3 cm lip; the
    LED strip under the lip"""
    L = v1 - v0; vm = (v0 + v1) / 2; W = u1 - u0
    sb.add('black', p_box(W - 0.08, L - 0.04, 0.1, bottom=False), M_at((u0 + u1) / 2 - 0.04, vm, FZ))
    sb.add('oakdark', p_box(W - 0.02, L, h - 0.04 - 0.1), M_at((u0 + u1) / 2 - 0.01, vm, FZ + 0.1), grain=2)
    # the flutes: a ribbed surface on the front (half-round ribs, 5 cm)
    nrib = int(L / 0.05); ns = nrib * 4
    def fn(s, t):
        x = s * L; ph = (x / 0.05) % 1.0
        return (u1 - 0.012 + 0.012 * math.sin(math.pi * ph), v0 + x, FZ + 0.1 + t * (h - 0.16))
    G = p_grid(fn, ns, 1)
    G.UV = [[(v_ * (h - 0.16) / 1.83, u_ * L / 1.83) for u_, v_ in f] for f in G.UV]
    sb.add('oak', G, bevel=False)
    sb.add(top, p_box(W + 0.04, L + 0.04, 0.04), M_at((u0 + u1) / 2 + 0.02, vm, FZ + h - 0.04), grain=1)
    led_strip(sb, (u1 - 0.01, v0 + 0.04, FZ + h - 0.045), (u1 - 0.01, v1 - 0.04, FZ + h - 0.045), 10.0)
    sb.solid_rect(u0, u1 + 0.04, v0 - 0.02, v1 + 0.02, h, 'counter')


def booth(sb, v0, v1, seat='velvet'):
    """a banquette along the right wall: an oak base, seat cushions, a channel-tufted back, an oak cap; the wall
    above with framed prints"""
    L = v1 - v0; vm = (v0 + v1) / 2
    M = WM(sb, 'R', vm)
    sb.add('black', p_box(L, 0.5, 0.08, bottom=False), M @ M_at(0, -0.3, FZ))
    sb.add('oakdark', p_box(L, 0.56, 0.32), M @ M_at(0, -0.3, FZ + 0.08), grain=0)
    nsec = 4; sl = L / nsec
    for k in range(nsec):
        x = -L / 2 + sl * (k + 0.5)
        sb.add(seat, p_rbox(sl - 0.012, 0.52, 0.1, 0.035, 3, bottom=False), M @ M_at(x, -0.31, FZ + 0.4), bevel=False)
    nch = int(round(L / 0.21)); cw = L / nch
    for k in range(nch):
        x = -L / 2 + cw * (k + 0.5)
        sb.add(seat, p_rbox(cw - 0.006, 0.1, 0.6, 0.04, 2), M @ M_at(x, -0.07, FZ + 0.5, rx=-7), bevel=False)
    sb.add('oak', p_box(L, 0.14, 0.035), M @ M_at(0, -0.07, FZ + 1.11), grain=0)
    sb.add('black', p_box(L, 0.04, 0.6), M @ M_at(0, -0.02, FZ + 0.5))
    lu = wall_u(sb, 'R', vm)
    sb.solid([(lu - 0.6, v0), (lu, v0), (lu, v1), (lu - 0.6, v1)], 0.5, 'bench')


def back_bar(sb, v0, v1):
    """the back bar on the left wall: oak cupboards, a marble top, subway tiles, two oak shelves with cups and jars,
    LED strips under the shelves"""
    L = v1 - v0; vm = (v0 + v1) / 2
    M = WM(sb, 'L', vm)
    sb.add('black', p_box(L, 0.5, 0.1, bottom=False), M @ M_at(0, -0.27, FZ))
    sb.add('oakdark', p_box(L, 0.55, 0.78), M @ M_at(0, -0.3, FZ + 0.1), grain=2)
    nd = int(round(L / 0.6)); dw = L / nd
    for k in range(nd):        # (door fronts with a groove between and a bar handle)
        x = -L / 2 + dw * (k + 0.5)
        sb.add('oak', p_box(dw - 0.008, 0.02, 0.74), M @ M_at(x, -0.585, FZ + 0.12), grain=2)
        sb.add('items', p_tube([(x + dw / 2 - 0.06, -0.62, FZ + 0.55), (x + dw / 2 - 0.06, -0.62, FZ + 0.79)], 0.006, 6), M, cell='brass', bevel=False)
    sb.add('marble', p_box(L, 0.6, 0.03), M @ M_at(0, -0.3, FZ + 0.88), grain=0)
    sb.add('tiles', quad((-L / 2, -0.006, FZ + 0.91), (L / 2, -0.006, FZ + 0.91), (L / 2, -0.006, FZ + 2.0), (-L / 2, -0.006, FZ + 2.0)), M, uv='tri', scale=1.27)
    for z in (1.3, 1.68):
        sb.add('oak', p_box(L - 0.4, 0.26, 0.035), M @ M_at(0, -0.135, FZ + z), grain=0)
        for x in (-L / 2 + 0.5, 0, L / 2 - 0.5):
            sb.add('black', p_box(0.02, 0.22, 0.04), M @ M_at(x, -0.12, FZ + z - 0.04))
        led_strip(sb, Vector(M @ Vector((-L / 2 + 0.25, -0.22, FZ + z - 0.002))), Vector(M @ Vector((L / 2 - 0.25, -0.22, FZ + z - 0.002))), 12.0)
    r_ = np.random.default_rng(3)
    for k in range(14):            # (cups upside down on the lower shelf, glasses and jars on the upper)
        x = -L / 2 + 0.3 + k * (L - 0.6) / 13
        Mx = M @ M_at(x, -0.12, FZ + 1.335)
        cup(sb, Mx.translation.x, Mx.translation.y, Mx.translation.z, saucer=False, upside=True, cell='ceramic' if k % 3 else 'ceramic_dark')
    for k in range(7):
        x = -L / 2 + 0.35 + k * (L - 0.7) / 6
        Mx = M @ M_at(x, -0.13, FZ + 1.715)
        jar = [(0.0, 0.0), (0.055, 0.0), (0.058, 0.01), (0.058, 0.17), (0.04, 0.19), (0.0, 0.19)]
        sb.add('items', p_lathe(jar, 12), Mx, cell='beans' if k % 2 else 'kraft', bevel=False)
        sb.add('items', p_cyl(0.042, 0.03, 16), Mx @ M_at(0, 0, 0.19), cell='cork', bevel=False)
    # (things on the back bar's top: a milk fridge's door is the cupboard; a water boiler, jugs)
    Mx = M @ M_at(-L / 2 + 0.5, -0.3, FZ + 0.91)
    sb.add('steel', p_cyl(0.13, 0.42, 24), Mx, uv='tri', scale=0.5)
    sb.add('items', p_cyl(0.01, 0.06, 8), Mx @ M_at(0, -0.13, 0.08, rx=90), cell='plastic_black', bevel=False)
    for k in range(3):
        Mx = M @ M_at(L / 2 - 0.4 - k * 0.14, -0.3, FZ + 0.91)
        jug = [(0.0, 0.0), (0.04, 0.0), (0.045, 0.06), (0.035, 0.11), (0.038, 0.12), (0.0, 0.12)]
        sb.add('items', p_lathe(jug, 16), Mx, cell='steel', bevel=False)
    lu = wall_u(sb, 'L', vm)
    sb.solid([(lu, v0), (lu + 0.6, v0), (lu + 0.6, v1), (lu, v1)], 0.9, 'counter')


def cafe(sb):
    n = 14; P = sb.P
    menu_texture(); CR = croissant_part(); gen_screens()
    shell(sb, 'floor', 'plaster', 'ceiling', skirting='oakdark')
    shopfront(sb, 'black')
    sign(sb, 'board', 'letters', SHOPDEF[n]['he'], SHOPDEF[n]['en'])
    # the slatted oak ceiling (slats 7 cm, 4 cm deep, 10.5 cm apart, running in from the glass) on black felt
    R = P.room; uL = max(R[0][0], R[3][0]) + 0.05; uR = min(R[1][0], R[2][0]) - 0.05
    v0 = max(R[0][1], R[1][1]) + 0.12; v1 = min(R[2][1], R[3][1]) - 0.05
    ns = int((uR - uL) / 0.105)
    for k in range(ns + 1):
        u = uL + (uR - uL) * k / ns
        sb.add('slats', p_box(0.07, v1 - v0, 0.04, top=False), M_at(u, (v0 + v1) / 2, CZ - 0.04), grain=1)
    # the counter (fluted oak, marble top) with the pastry vitrine at the front end; the barista behind it
    cu0, cu1 = -1.48, -0.88
    counter(sb, cu0, cu1, 3.1, 8.5)
    vitrine(sb, cu0, cu1 + 0.02, 3.12, 4.42, FZ + 1.02, CR)
    Mm = M_at(-1.2, 6.0, FZ + 1.02, rz=-90)
    espresso_machine(sb, Mm)
    for k in range(6):
        for j in range(2):
            p = Mm @ Vector((-0.27 + k * 0.108, -0.06 + j * 0.14, 0.427))
            cup(sb, p.x, p.y, p.z, saucer=False, upside=True)
    grinder(sb, M_at(-1.23, 6.75, FZ + 1.02, rz=-90))
    grinder(sb, M_at(-1.23, 7.05, FZ + 1.02, rz=-90))
    takeaway_stack(sb, -1.33, 5.35, FZ + 1.02, 10); takeaway_stack(sb, -1.33, 5.24, FZ + 1.02, 8)
    for k in range(3):
        cup(sb, -0.98, 5.0 + k * 0.17, FZ + 1.02)
    # the till: a tablet on a stand facing the customer, a card reader
    Mt = M_at(-1.03, 7.7, FZ + 1.02, rz=90)
    sb.add('steel', p_cyl(0.06, 0.008, 20), Mt, uv='tri', scale=0.5)
    sb.add('steel', p_cyl(0.012, 0.16, 8), Mt @ M_at(0, 0, 0.008), uv='tri', scale=0.5)
    sb.add('items', p_box(0.26, 0.012, 0.18), Mt @ M_at(0, 0.0, 0.14, rx=-20), cell='plastic_black')
    q = quad((-0.12, -0.0065, 0.01), (0.12, -0.0065, 0.01), (0.12, -0.0065, 0.17), (-0.12, -0.0065, 0.17)); a, b, c, d = scr_rect('mon')
    q.UV = [[(a, b), (c, b), (c, d), (a, d)]]; sb.add('screen', q, Mt @ M_at(0, 0, 0.14, rx=-20), bevel=False)
    sb.add('items', p_box(0.08, 0.15, 0.04), M_at(-1.0, 8.1, FZ + 1.02, rz=10), cell='plastic_grey')
    # a sugar and napkin caddy on the counter's customer side
    sb.add('items', p_box(0.12, 0.2, 0.09), M_at(-0.98, 4.7, FZ + 1.02), cell='wood_dark')
    sb.add('items', p_box(0.1, 0.08, 0.1), M_at(-0.98, 4.66, FZ + 1.04), cell='napkin', bevel=False)
    # the back bar and the menu over it
    back_bar(sb, 4.3, 8.5)
    Mw = WM(sb, 'L', 6.4)
    sb.add('oakdark', p_box(2.9, 0.035, 0.98), Mw @ M_at(0, -0.018, FZ + 2.06), grain=0)
    sb.add('menu', quad((-1.42, -0.0362, FZ + 2.1), (1.42, -0.0362, FZ + 2.1), (1.42, -0.0362, FZ + 3.0), (-1.42, -0.0362, FZ + 3.0),
                        [(0, 0), (1, 0), (1, 1), (0, 1)]), Mw, bevel=False)
    # retail shelf by the window: coffee bags on two oak shelves (left wall)
    Mw = WM(sb, 'L', 1.9)
    for z in (1.05, 1.45):
        sb.add('oak', p_box(1.5, 0.28, 0.03), Mw @ M_at(0, -0.14, FZ + z), grain=0)
        for x in (-0.6, 0.6):
            sb.add('black', p_box(0.02, 0.24, 0.05), Mw @ M_at(x, -0.12, FZ + z - 0.05))
        for k in range(6):
            Mb = Mw @ M_at(-0.6 + k * 0.24, -0.13, FZ + z + 0.03, rz=(k * 7) % 11 - 5)
            sb.add('items', loft([(0.0, 0.065, 0.04, 0, 0), (0.17, 0.068, 0.035, 0, 0), (0.21, 0.066, 0.012, 0, 0), (0.22, 0.066, 0.004, 0, 0)], 10), Mb, cell='bag%d' % (k % 3), bevel=False)
            sb.add('items', p_box(0.13, 0.008, 0.025), Mb @ M_at(0, 0, 0.215), cell='bag%d' % (k % 3), bevel=False)
    lu = wall_u(sb, 'L', 1.9); sb.solid([(lu, 1.15), (lu + 0.3, 1.15), (lu + 0.3, 2.65), (lu, 2.65)], 1.6, 'shelf')
    # the booth along the right wall, its tables and chairs
    booth(sb, 1.6, 9.4)
    tv = [2.55, 4.5, 6.45, 8.4]
    for k, v in enumerate(tv):
        ur = wall_u(sb, 'R', v)
        tu = ur - 0.6 - 0.36
        pedestal_table(sb, tu, v, 0.62, 0.62)
        chair(sb, tu - 0.62, v, (1, 0))
        sb.spot(ur - 0.32, v, -1, 0, 'seat')
        pendant(sb, tu + 0.1, v, 1.55, 'brass' if k % 2 else 'black', 45.0)
        cup(sb, tu - 0.12, v - 0.1, FZ + 0.75); cup(sb, tu + 0.15, v + 0.12, FZ + 0.75)
        if k % 2 == 0:
            pastry(sb, 'croissant', tu, v + 0.05, FZ + 0.755, np.random.default_rng(k), CR)
        Mw = WM(sb, 'R', v)
        frame_print(sb, *(Mw @ Vector((0, -0.0125, FZ + 1.45))).to_tuple(), 0.62, 0.8, math.degrees(math.atan2(Mw[1][0], Mw[0][0])), 'print%d' % (k % 3))
    # the back: a table for two, plants in the corners
    pedestal_table(sb, 0.65, 10.05, 0.62, 0.62)
    chair(sb, 0.05, 10.05, (1, 0)); chair(sb, 1.25, 10.05, (-1, 0))
    pendant(sb, 0.65, 10.05, 1.55, 'black', 45.0, 'cone')
    cup(sb, 0.5, 9.95, FZ + 0.75); cup(sb, 0.8, 10.15, FZ + 0.75)
    plant(sb, R[3][0] + 0.38, R[3][1] - 0.4, 1.7, 2, 'terracotta', 0.22, 0.42)
    plant(sb, R[2][0] - 0.4, R[2][1] - 0.4, 1.45, 5, 'pot_white')
    plant(sb, R[0][0] + 0.36, 0.55, 1.6, 7, 'pot_black', 0.2, 0.4)
    plant(sb, R[1][0] - 0.34, 0.5, 1.2, 9, 'terracotta', 0.17, 0.34)
    # a shelf on the back wall with jars and a small plant
    Mw = WM(sb, 'B', -1.0)
    sb.add('oak', p_box(1.6, 0.25, 0.035), Mw @ M_at(0, -0.125, FZ + 1.55), grain=0)
    for k in range(4):
        q = Mw @ Vector((-0.6 + 0.4 * k, -0.12, FZ + 1.585))
        sb.add('items', p_lathe([(0, 0), (0.06, 0), (0.06, 0.16 + 0.04 * (k % 2)), (0, 0.16 + 0.04 * (k % 2))], 16), M_at(*q), cell='bag%d' % (k % 3), bevel=False)
    # light: downlights in the aisle and over the counter, the pendants (above)
    for v in (1.4, 3.3, 5.2, 7.1, 9.0):
        downlight(sb, 0.15, v, 70.0, cz=CZ - 0.04)
    for v in (4.0, 5.4, 6.8, 8.2):
        downlight(sb, -1.9, v, 60.0, cz=CZ - 0.04)
    # wall washers: over the booth's prints and the coffee shelf
    for v in (2.55, 4.5, 6.45, 8.4):
        downlight(sb, wall_u(sb, 'R', v) - 0.35, v, 45.0, cz=CZ - 0.04)
    for v in (1.9, 9.6):
        downlight(sb, wall_u(sb, 'L', v) + 0.4, v, 45.0, cz=CZ - 0.04)
    # people: the barista behind the counter, customers at the vitrine and the counter
    sb.spot(-1.92, 6.3, 1, 0, 'counter'); sb.spot(-0.45, 3.8, -1, 0, 'browse'); sb.spot(-0.5, 7.6, -1, 0, 'browse')
    sb.wm_check = True


# ================================================================ the clothes shop (n = 19)
# the garments' atlas: 4 x 4 cells of 256 px, each a fabric (Poly Haven's jersey, linen, denim) dyed and patterned
GARM = [('tee_white', 'jersey', '#eeece6', None), ('tee_black', 'jersey', '#2a2a2c', None), ('melange', 'jersey', '#9a9a98', None),
        ('navy', 'jersey', '#27324a', None), ('breton', 'jersey', '#f0ede4', 'stripes'), ('red', 'jersey', '#a8322c', None),
        ('olive', 'linen', '#6f7248', None), ('linen_beige', 'linen', '#d8c6a6', None), ('shirt_blue', 'linen', '#a9c1da', None),
        ('denim_light', 'denim', '#8fa6c4', None), ('denim_dark', 'denim', '#3d4f6e', None), ('flannel', 'linen', '#8c3a32', 'check'),
        ('mustard', 'jersey', '#c99a33', None), ('pink', 'jersey', '#e3aab2', None), ('cream_knit', 'linen', '#ece2cc', None),
        ('dress_black', 'linen', '#1f1f22', None)]
GCELL = {k: i for i, (k, *_r) in enumerate(GARM)}


def garm_rect(k, pad=3):
    i = GCELL[k]; cx, cy = i % 4, i // 4; p = pad / 1024
    return (cx / 4 + p, 1 - (cy + 1) / 4 + p, (cx + 1) / 4 - p, 1 - cy / 4 - p)


def gen_garments():
    if 'garm' in GEN:
        return
    N = 1024; s = 256
    src = {}
    for f in ('jersey', 'linen', 'denim'):
        ims = []
        for m, c in (('col', True), ('nor', False), ('arm', False)):
            a = img_pixels(img_load(os.path.join(CACHE, '%s_%s.jpg' % (f, m)), c))[..., :3]
            h_, w_ = a.shape[0] // 128, a.shape[1] // 128
            a = a[:h_ * 128, :w_ * 128].reshape(128, h_, 128, w_, 3).mean((1, 3))      # (-> 128 px: a tile is ~0.13 m in the cell)
            ims.append(a)
        src[f] = ims
    col = np.zeros((N, N, 3), np.float32); nor = np.zeros((N, N, 3), np.float32); arm = np.zeros((N, N, 3), np.float32)
    for i, (k, fab, hx, pat) in enumerate(GARM):
        cx, cy = i % 4, i // 4; y0, x0 = cy * s, cx * s
        c, nn, aa = [np.tile(a, (2, 2, 1)) for a in src[fab]]
        lum = c.mean(-1, keepdims=True); lum = lum / max(1e-3, float(lum.mean()))
        tint = hexc(hx)[None, None] * (0.85 + 0.15 * lum)
        if pat == 'stripes':
            Y = np.arange(s)[:, None, None]; tint = np.where((Y // 9) % 2 == 0, tint, hexc('#24304a')[None, None] * lum)
        if pat == 'check':
            Y = np.arange(s)[:, None, None]; X = np.arange(s)[None, :, None]
            m = (((Y // 22) % 2) + ((X // 22) % 2)).astype(np.float32)
            tint = tint * (0.55 + 0.35 * m) + hexc('#1d2430')[None, None] * 0.12 * (m == 0)
        col[y0:y0 + s, x0:x0 + s] = np.clip(tint, 0, 1)
        nor[y0:y0 + s, x0:x0 + s] = 0.5 + (nn - 0.5) * 0.6
        arm[y0:y0 + s, x0:x0 + s] = aa; arm[y0:y0 + s, x0:x0 + s, 2] = 0
    ps = []
    for nm, a, c in (('col', col, True), ('nor', nor, False), ('arm', arm, False)):
        p = os.path.join(TMP, 'garm_%s.jpg' % nm); img_save(a, p, c, 85, topdown=True); ps.append(p)
    GEN['garm'] = ps


def loft(sections, nu=12, cap_top=True, cap_bot=True):
    """a closed loft through elliptical sections [(z, rx, ry, cx, cy)], bottom to top (z may be any axis value)"""
    V = []; F = []; S = []
    for (z, rx, ry, cx, cy) in sections:
        for k in range(nu):
            a = 2 * math.pi * k / nu; V.append((cx + rx * math.cos(a), cy + ry * math.sin(a), z))
    n = len(sections)
    for j in range(n - 1):
        for k in range(nu):
            k2 = (k + 1) % nu; F.append((j * nu + k, j * nu + k2, (j + 1) * nu + k2, (j + 1) * nu + k)); S.append(True)
    if cap_bot:
        F.append(tuple(range(nu))[::-1]); S.append(False)
    if cap_top:
        F.append(tuple((n - 1) * nu + k for k in range(nu))); S.append(False)
    return Part(V, F, S)


def limb(P, radii, nu=8):
    """a tube along a 3D path with a radius per point (arms, legs), closed at both ends"""
    fr = frames_along(P); V = []; F = []; S = []
    for p, r, (t, n_, b) in zip(P, radii, fr):
        for k in range(nu):
            a = 2 * math.pi * k / nu; V.append(tuple(Vector(p) + (n_ * math.cos(a) + b * math.sin(a)) * r))
    for i in range(len(P) - 1):
        for k in range(nu):
            k2 = (k + 1) % nu; F.append((i * nu + k, i * nu + k2, (i + 1) * nu + k2, (i + 1) * nu + k)); S.append(True)
    F.append(tuple(range(nu))[::-1]); S.append(True); F.append(tuple((len(P) - 1) * nu + k for k in range(nu))); S.append(True)
    return Part(V, F, S)


def garment(kind, seed):
    """a garment hanging on a hanger (its hook at the origin; the garment's width along y, thin along x, down -z):
    a flattened closed tube whose width follows the garment's outline and whose surface carries vertical folds"""
    r = np.random.default_rng(seed)
    if kind == 'shirt':
        L, outline = 0.72, [(0.0, 0.07), (0.05, 0.2), (0.12, 0.25), (0.45, 0.25), (0.55, 0.23), (1.0, 0.24)]
        th = 0.035
    elif kind == 'tee':
        L, outline = 0.66, [(0.0, 0.07), (0.04, 0.18), (0.08, 0.27), (0.22, 0.27), (0.25, 0.22), (1.0, 0.23)]
        th = 0.025
    elif kind == 'dress':
        L, outline = 1.05, [(0.0, 0.06), (0.05, 0.16), (0.3, 0.17), (0.42, 0.15), (1.0, 0.3)]
        th = 0.03
    elif kind == 'jacket':
        L, outline = 0.75, [(0.0, 0.08), (0.04, 0.23), (0.1, 0.27), (1.0, 0.26)]
        th = 0.07
    else:          # trousers folded over the hanger's bar
        L, outline = 0.55, [(0.0, 0.2), (1.0, 0.18)]
        th = 0.04
    def half(t):
        for (a, wa), (b, wb) in zip(outline[:-1], outline[1:]):
            if a <= t <= b:
                f = (t - a) / max(1e-6, b - a); return wa + (wb - wa) * (0.5 - 0.5 * math.cos(math.pi * f))
        return outline[-1][1]
    nf = int(r.integers(3, 6)); ph = r.random() * 6
    L *= 0.9 + 0.2 * r.random()
    top = 0.075 if kind != 'trousers' else 0.03
    def fn(s, t):
        a = 2 * math.pi * s; w = half(t) * (1 + 0.04 * t * math.sin(ph + 3 * a)); fold = math.sin(a * nf + ph) * 0.012 * (0.3 + t)
        y = w * math.cos(a); x = (th / 2 + 0.006 * t) * math.sin(a) + fold * abs(math.cos(a)) * 0.6 + 0.02 * t * t * math.sin(ph)
        z = -top - t * L - 0.012 * math.sin(a * 2 + ph) * t
        return (x, y, z)
    nu, nt = 8, 6
    G = p_grid(fn, nu, nt, closed_s=True)
    # (close the hem and the shoulders' top: fans)
    Vn = len(G.V)
    G.V.append((0.0, 0.0, -top - L)); G.V.append((0.0, 0.0, -top))
    for k in range(nu):
        k2 = (k + 1) % nu
        G.F.append((nt * nu + k, nt * nu + k2, Vn)); G.S.append(True); G.UV.append([(1.0, 1.0), (0.9, 1.0), (0.95, 0.99)])
        G.F.append((k2, k, Vn + 1)); G.S.append(True); G.UV.append([(0.0, 0.0), (0.1, 0.0), (0.05, 0.01)])
    return G


def hanger_part():
    P = p_tube([(0, 0, -0.06), (0, 0, 0.03), (0, 0.025, 0.05), (0, 0.04, 0.035)], 0.003, 4, caps=False)
    Q = p_tube([(0, -0.2, -0.085), (0, 0, -0.06), (0, 0.2, -0.085)], 0.006, 4)
    return P, Q


def hang_row(sb, M, x0, x1, kinds, seed, cells):
    """garments side by side on a rail along x (the rail at the frame's origin height)"""
    r = np.random.default_rng(abs(int(seed))); n = len(kinds); P, Q = hanger_part()
    for i, kd in enumerate(kinds):
        x = x0 + (x1 - x0) * (i + 0.5) / n + r.normal() * 0.01
        Mi = M @ M_at(x, 0, 0, rz=90 + r.normal() * 4)
        G = garment(kd, seed * 100 + i)
        G.UV = [[(garm_rect(cells[i % len(cells)])[0] + uu * (garm_rect(cells[i % len(cells)])[2] - garm_rect(cells[i % len(cells)])[0]),
                  garm_rect(cells[i % len(cells)])[3] - vv * (garm_rect(cells[i % len(cells)])[3] - garm_rect(cells[i % len(cells)])[1])) for uu, vv in f] for f in G.UV]
        sb.add('garm', G, Mi @ M_at(0, 0, 0, rz=-90), bevel=False)
        sb.add('items', P, Mi @ M_at(0, 0, 0, rz=-90), cell='chrome', bevel=False)
        sb.add('items', Q, Mi @ M_at(0, 0, 0, rz=-90), cell='hanger' if i % 3 else 'wood_dark', bevel=False)


def rail_stand(sb, u, v0, v1, kinds, cells, seed, z=1.42):
    """a free-standing rail along v: two T feet with castors, uprights, the bar; garments on it"""
    for vv in (v0, v1):
        sb.add('chrome', p_tube([(u - 0.26, vv, FZ + 0.06), (u + 0.26, vv, FZ + 0.06)], 0.014, 10), uv='tri', scale=0.5, bevel=False)
        sb.add('chrome', p_tube([(u, vv, FZ + 0.06), (u, vv, FZ + z + 0.02)], 0.014, 10), uv='tri', scale=0.5, bevel=False)
        for du in (-0.24, 0.24):
            sb.add('items', p_cyl(0.025, 0.012, 10), M_at(u + du, vv, FZ + 0.035, rx=90) @ M_at(0, 0, -0.006), cell='rubber', bevel=False)
            sb.add('items', p_box(0.03, 0.03, 0.02), M_at(u + du, vv, FZ + 0.04), cell='chrome')
        sb.solid_rect(u - 0.28, u + 0.28, vv - 0.05, vv + 0.05, z, 'rail stand')
    sb.add('chrome', p_tube([(u, v0, FZ + z), (u, v1, FZ + z)], 0.013, 10), uv='tri', scale=0.5, bevel=False)
    hang_row(sb, M_at(u, 0, FZ + z, rz=90), v0 + 0.06, v1 - 0.06, kinds, seed, cells)
    # (the clothes are walked beside; a narrow 'clothes' solid only down the rail's line so people don't walk through)
    sb.solid_rect(u - 0.05, u + 0.05, v0, v1, z, 'rail')


def mannequin(sb, u, v, face, top='breton', bottom='denim_dark', pose=0, female=False):
    """a dressed display figure: a white glossy body (an egg head, neck, arms, hands), the clothes on the torso and
    legs from the garments' atlas, a steel rod to a round plinth of glass-like grey"""
    yaw = math.degrees(math.atan2(face[0], -face[1]))
    M0 = M_at(u, v, FZ, rz=yaw)
    sb.add('chrome', p_cyl(0.28, 0.02, 32), M0, uv='tri', scale=0.5)
    sb.add('chrome', p_cyl(0.012, 0.45, 8), M0 @ M_at(0.09, 0.0, 0.02), uv='tri', scale=0.5, bevel=False)
    sx = 0.92 if female else 1.0
    def gu(P, cell):
        P.UV = fit_uv(tri_uv(P, 1.0), garm_rect(cell)); return P
    # legs (trousers): hip to ankle; shoes as small ellipsoids
    for side, (dx, swing) in enumerate(((0.09, 3 + pose * 6), (-0.09, -3))):
        a = math.radians(swing)
        P = [(dx * sx, 0.0, 0.98), (dx * sx * 1.02, 0.01 + math.sin(a) * 0.25, 0.55), (dx * sx * 1.03, 0.02 + math.sin(a) * 0.48, 0.1)]
        sb.add('garm', gu(limb(P, [0.085 * sx, 0.06, 0.045], 10), bottom), M0, bevel=False)
        sb.add('items', p_ell(0.045, 0.11, 0.04, 10, 6), M0 @ M_at(dx * sx * 1.03, 0.05 + math.sin(a) * 0.48, 0.04), cell='plastic_black' if side else 'plastic_black', bevel=False)
        sb.add('items', p_cyl(0.035, 0.08, 8), M0 @ M_at(dx * sx * 1.03, 0.02 + math.sin(a) * 0.48, 0.06), cell='mannequin', bevel=False)
    # torso (the top): hips, waist, chest, shoulders
    T = [(0.92, 0.17 * sx, 0.11, 0, 0), (1.0, 0.175 * sx, 0.115, 0, 0), (1.12, 0.145 * sx, 0.1, 0, 0), (1.25, 0.15 * sx, 0.11, 0, 0.005),
         (1.36, 0.165 * sx, 0.12 if female else 0.115, 0, 0.0), (1.45, 0.18 * sx, 0.1, 0, -0.005), (1.5, 0.16 * sx, 0.085, 0, -0.005),
         (1.53, 0.07, 0.06, 0, 0)]
    sb.add('garm', gu(loft(T, 14), top), M0, bevel=False)
    sb.add('items', loft([(1.52, 0.05, 0.05, 0, 0.0), (1.6, 0.045, 0.045, 0, 0.0), (1.63, 0.048, 0.05, 0, 0.005)], 10), M0, cell='mannequin', bevel=False)
    sb.add('items', p_ell(0.075, 0.09, 0.115, 14, 10), M0 @ M_at(0, -0.005, 1.6, rx=-6), cell='mannequin', bevel=False)
    # arms: sleeves (top) to the elbow, then white forearms and simple mitten hands
    for side in (1, -1):
        sh = (0.19 * sx * side, 0.0, 1.45)
        el = (0.24 * sx * side, 0.03 if side > 0 else -0.02, 1.17)
        wr = (0.25 * sx * side + (0.03 * side if pose else 0), 0.08 if side > 0 else 0.0, 0.93)
        sb.add('garm', gu(limb([sh, el], [0.055, 0.045], 8), top), M0, bevel=False)
        sb.add('items', limb([el, wr], [0.04, 0.03], 8), M0, cell='mannequin', bevel=False)
        sb.add('items', p_ell(0.022, 0.04, 0.07, 8, 6), M0 @ M_at(wr[0], wr[1], wr[2] - 0.13), cell='mannequin', bevel=False)
    sb.solid_disc(u, v, 0.3, 1.8, 'mannequin', 10)


def folded_stack(sb, M, n, cells, seed, w=0.3, d=0.26):
    r = np.random.default_rng(abs(int(seed))); z = 0.0
    for k in range(n):
        h = 0.035 + 0.01 * r.random(); c = cells[int(r.integers(0, len(cells)))]
        P = p_rbox(w + r.normal() * 0.006, d + r.normal() * 0.005, h, 0.014, 1)
        P.UV = fit_uv(tri_uv(P, 1.0), garm_rect(c))
        sb.add('garm', P, M @ M_at(r.normal() * 0.008, r.normal() * 0.008, z, rz=r.normal() * 2.5), bevel=False)
        z += h


def track_light(sb, u, v0, v1, heads, aim):
    """a ceiling track along v with spot heads aimed at points (u, v, z) in `aim`"""
    sb.add('black', p_box(0.035, v1 - v0, 0.035), M_at(u, (v0 + v1) / 2, CZ - 0.035), grain=1)
    for (v, tgt) in zip(heads, aim):
        base = Vector((u, v, CZ - 0.04)); t = Vector(tgt)
        d = (t - base).normalized()
        sb.add('black', p_cyl(0.012, 0.06, 8), M_at(u, v, CZ - 0.095), uv='tri', scale=0.5, bevel=False)
        pos = base + Vector((0, 0, -0.07))
        rot = d.to_track_quat('-Z', 'Y').to_matrix().to_4x4()
        sb.add('black', p_cyl(0.035, 0.14, 14, r2=0.04), Matrix.Translation(pos) @ rot @ M_at(0, 0, -0.07), uv='tri', scale=0.5, bevel=False)
        sb.add('lamp', p_cyl(0.03, 0.002, 12, top=False), Matrix.Translation(pos) @ rot @ M_at(0, 0, -0.072), uv='tri', scale=1.0, bevel=False)
        eul = rot.to_euler()
        sb.light('SPOT', tuple(pos - d * 0.08), 140.0, size=0.03, spot=(math.radians(45), 0.6), rot=(eul.x, eul.y, eul.z))


def clothes_mats():
    n = 19
    mdef(n, 'floor', 'laminate', '#f2ece4', 0.8)
    mdef(n, 'oak', 'oak', '#f4e9dc', 0.7)
    mdef(n, 'plaster', 'plaster', '#f3f1ed', 0.3)
    mdef(n, 'wallpanel', 'plaster', '#c9b8a6', 0.3)
    mdef(n, 'ceiling', 'plaster', '#f4f3f0', 0.2)
    mdef(n, 'chrome', 'metal', '#ffffff', 0.4)
    mdef(n, 'black', 'metal', '#2a2a2a', 0.4)
    mdef(n, 'garm', 'garm', '#ffffff', 1.0)
    mdef(n, 'curtain', 'linen', '#b9a58f', 1.0, double=True)
    mdef(n, 'items', 'items', '#ffffff', 0.5)
    mdef(n, 'leaves', 'items', '#ffffff', 0.6, double=True)
    mdef(n, 'marble', 'marble', '#ffffff', 0.6)
    mdef(n, 'mirror', None, '#ffffff', 1.0, lm=False, rough=0.03, metal=1.0)
    mdef(n, 'front', None, '#d9e6e8', glass=True, alpha=0.16)
    mdef(n, 'lamp', None, '#fff1dc', lit='#ffeed8')
    mdef(n, 'letters', None, '#ffffff', lit='#fff6ea')
    mdef(n, 'board', None, '#e9e4dc', lm=False, rough=0.4, metal=0.0)
    mdef(n, 'steel', 'metal', '#c8c8c8', 0.4)
    mdef(n, 'screen', 'screens', '#ffffff', lit='tex')


def clothes(sb):
    n = 19; P = sb.P; R = P.room
    gen_garments(); gen_screens()
    shell(sb, 'floor', 'plaster', 'ceiling', skirting='oak')
    shopfront(sb, 'black')
    sign(sb, 'board', 'letters', SHOPDEF[n]['he'], SHOPDEF[n]['en'], 0.34, 0.12)
    TOPS = ['tee_white', 'tee_black', 'melange', 'navy', 'breton', 'red', 'olive', 'mustard', 'pink', 'cream_knit']
    SHIRTS = ['linen_beige', 'shirt_blue', 'flannel', 'tee_white', 'olive']
    # the left wall: a long wall rail with brackets, garments, a shelf over it with folded stacks and boxes
    v0, v1 = 1.7, 8.0; vm = (v0 + v1) / 2; L = v1 - v0
    M = WM(sb, 'L', vm)
    sb.add('wallpanel', quad((-L / 2 - 0.1, -0.004, FZ + 0.08), (L / 2 + 0.1, -0.004, FZ + 0.08), (L / 2 + 0.1, -0.004, CZ - 0.6), (-L / 2 - 0.1, -0.004, CZ - 0.6)), M, uv='tri', scale=2.0)
    sb.add('chrome', p_tube([(-L / 2, -0.32, FZ + 1.62), (L / 2, -0.32, FZ + 1.62)], 0.013, 10), M, uv='tri', scale=0.5, bevel=False)
    for x in np.linspace(-L / 2 + 0.05, L / 2 - 0.05, 6):
        sb.add('chrome', p_tube([(x, -0.005, FZ + 1.62), (x, -0.32, FZ + 1.62)], 0.012, 8), M, uv='tri', scale=0.5, bevel=False)
        sb.add('chrome', p_box(0.04, 0.012, 0.12), M @ M_at(x, -0.006, FZ + 1.56))
    kinds = []
    for k in range(int(L / 0.09)):
        kinds.append(['shirt', 'tee', 'shirt', 'jacket', 'dress', 'tee'][(k // 5) % 6])
    hang_row(sb, M @ M_at(0, -0.32, FZ + 1.62), -L / 2 + 0.05, L / 2 - 0.05, kinds, 7, TOPS + SHIRTS)
    sb.add('oak', p_box(L, 0.36, 0.03), M @ M_at(0, -0.18, FZ + 2.05), grain=0)
    for x in np.linspace(-L / 2 + 0.3, L / 2 - 0.3, 8):
        folded_stack(sb, M @ M_at(x, -0.17, FZ + 2.08), 5, TOPS, int(x * 100) + 3)
    led_strip(sb, Vector(M @ Vector((-L / 2, -0.33, FZ + 2.048))), Vector(M @ Vector((L / 2, -0.33, FZ + 2.048))), 14.0)
    lu = wall_u(sb, 'L', vm)
    sb.solid([(lu, v0), (lu + 0.6, v0), (lu + 0.6, v1), (lu, v1)], 2.1, 'wall rail')
    # free-standing rails left of the main aisle
    rail_stand(sb, -0.98, 3.2, 5.4, ['shirt', 'shirt', 'tee', 'jacket'] * 7, SHIRTS, 11)
    rail_stand(sb, -0.98, 6.0, 7.5, ['dress', 'trousers', 'dress', 'trousers'] * 5, ['dress_black', 'denim_dark', 'red', 'denim_light', 'linen_beige'], 13)
    # the right wall: an oak shelving unit (4 columns x 5 shelves) with folded stacks
    v0, v1 = 1.75, 5.35; vm = (v0 + v1) / 2; L = v1 - v0
    M = WM(sb, 'R', vm)
    sb.add('oak', p_box(L, 0.42, 0.03), M @ M_at(0, -0.21, FZ + 2.25), grain=0)
    sb.add('oak', quad((-L / 2, -0.01, FZ), (L / 2, -0.01, FZ), (L / 2, -0.01, FZ + 2.25), (-L / 2, -0.01, FZ + 2.25)), M, grain=2)
    for k in range(5):
        x = -L / 2 + L * k / 4
        sb.add('oak', p_box(0.03, 0.42, 2.25), M @ M_at(x + (0.015 if k == 0 else -0.015 if k == 4 else 0), -0.21, FZ), grain=2)
    for j, z in enumerate((0.0, 0.1, 0.55, 1.0, 1.45, 1.9)):
        sb.add('oak', p_box(L, 0.42, 0.025 if j else 0.1), M @ M_at(0, -0.21, FZ + z), grain=0)
        if j == 0 or j == 5:
            continue
        for k in range(4):
            x = -L / 2 + L * (k + 0.5) / 4
            folded_stack(sb, M @ M_at(x, -0.2, FZ + z + 0.025), 4 + (k + j) % 4, TOPS + ['denim_dark', 'denim_light'], j * 31 + k * 7, w=0.42, d=0.3)
    lu = wall_u(sb, 'R', vm)
    sb.solid([(lu - 0.45, v0), (lu, v0), (lu, v1), (lu - 0.45, v1)], 2.25, 'shelves')
    # a tall mirror on the right wall, an oak frame
    Mw = WM(sb, 'R', 6.3)
    sb.add('oak', p_box(0.9, 0.03, 2.0), Mw @ M_at(0, -0.015, FZ + 0.15), grain=2)
    sb.add('mirror', quad((-0.41, -0.0305, FZ + 0.19), (0.41, -0.0305, FZ + 0.19), (0.41, -0.0305, FZ + 2.11), (-0.41, -0.0305, FZ + 2.11)), Mw, uv='tri', bevel=False)
    # a display table with folded stacks (an oak top on black steel legs)
    tu, tv = 1.48, 7.0
    sb.add('oak', p_box(0.7, 1.4, 0.04), M_at(tu, tv, FZ + 0.76), grain=1)
    for du in (-0.3, 0.3):
        for dv in (-0.65, 0.65):
            sb.add('black', p_box(0.04, 0.04, 0.76), M_at(tu + du, tv + dv, FZ))
    sb.add('black', p_box(0.6, 1.3, 0.03), M_at(tu, tv, FZ + 0.25))
    for k in range(3):
        for q in (-1, 1):
            folded_stack(sb, M_at(tu + q * 0.16, tv - 0.42 + k * 0.42, FZ + 0.8), 4 + (k + q) % 3, TOPS, 90 + k * 3 + q, w=0.28, d=0.24)
    for k in range(4):
        folded_stack(sb, M_at(tu - 0.16 + 0.32 * (k % 2), tv - 0.4 + 0.8 * (k // 2), FZ + 0.28), 3, ['denim_dark', 'denim_light'], 70 + k, w=0.28, d=0.24)
    sb.solid_rect(tu - 0.35, tu + 0.35, tv - 0.7, tv + 0.7, 0.8, 'table')
    # the window: two dressed mannequins facing out
    mannequin(sb, R[0][0] + 0.75, 0.72, (0.25, -1), 'breton', 'denim_dark', 0, False)
    mannequin(sb, R[1][0] - 0.75, 0.75, (-0.2, -1), 'dress_black', 'dress_black', 1, True)
    # the till counter (back left): oak front, white marble top, a screen and a card reader; bags on the wall behind
    cu0, cu1, cv0, cv1 = -2.15, -1.0, 8.9, 9.5
    sb.add('black', p_box(cu1 - cu0 - 0.06, cv1 - cv0 - 0.06, 0.08, bottom=False), M_at((cu0 + cu1) / 2, (cv0 + cv1) / 2, FZ))
    sb.add('oak', p_box(cu1 - cu0, cv1 - cv0, 0.9), M_at((cu0 + cu1) / 2, (cv0 + cv1) / 2, FZ + 0.08), grain=0)
    for k in range(int((cu1 - cu0) / 0.08)):
        sb.add('oak', p_box(0.05, 0.015, 0.86), M_at(cu0 + 0.06 + k * 0.08, cv0 - 0.007, FZ + 0.1), grain=2)
    sb.add('marble', p_box(cu1 - cu0 + 0.05, cv1 - cv0 + 0.05, 0.03), M_at((cu0 + cu1) / 2, (cv0 + cv1) / 2, FZ + 0.98), grain=0)
    Mt = M_at(-1.45, 9.25, FZ + 1.01, rz=180)
    sb.add('items', p_cyl(0.07, 0.01, 16), Mt, cell='powder_white')
    sb.add('items', p_cyl(0.012, 0.18, 8), Mt @ M_at(0, 0, 0.01), cell='powder_white', bevel=False)
    sb.add('items', p_box(0.36, 0.025, 0.24), Mt @ M_at(0, 0.0, 0.18, rx=-12), cell='plastic_black')
    q = quad((-0.17, -0.0135, 0.01), (0.17, -0.0135, 0.01), (0.17, -0.0135, 0.23), (-0.17, -0.0135, 0.23)); a, b, c, d = scr_rect('mon')
    q.UV = [[(a, b), (c, b), (c, d), (a, d)]]; sb.add('screen', q, Mt @ M_at(0, 0, 0.18, rx=-12), bevel=False)
    sb.add('items', p_box(0.08, 0.15, 0.04), M_at(-1.85, 9.15, FZ + 1.01, rz=-15), cell='plastic_grey')
    for k in range(3):
        sb.add('items', p_rbox(0.25, 0.1, 0.3, 0.01, 1), M_at(-1.95 + k * 0.05, 9.35, FZ + 1.01, rz=10 * k), cell=['bag2', 'bag1', 'kraft'][k], bevel=False)
    sb.solid_rect(cu0, cu1, cv0 - 0.02, cv1, 1.0, 'counter')
    sb.spot(-1.55, 10.1, 0, -1, 'counter')
    Mw = WM(sb, 'B', -1.4)
    sb.add('oak', p_box(1.4, 0.3, 0.03), Mw @ M_at(0, -0.15, FZ + 1.6), grain=0)
    for k in range(5):
        sb.add('items', p_box(0.24, 0.12, 0.2), Mw @ M_at(-0.56 + k * 0.28, -0.12, FZ + 1.63), cell=['box_white', 'box_black'][k % 2])
    # the fitting rooms (back right): oak panel partitions, curtains on rails, a mirror and a stool in each
    fu0 = 0.55; fur = wall_u(sb, 'R', 10.3); fv0 = R[2][1] - 1.4; bw = (fur - fu0) / 2
    for k in range(3):
        u = fu0 + bw * k
        if k == 2:
            continue
        sb.add('oak', p_box(0.04, R[2][1] - fv0 - 0.01, 2.2), M_at(u + (0.02 if k == 0 else 0), (fv0 + R[2][1]) / 2, FZ + 0.08), grain=2)
        sb.add('black', p_box(0.03, R[2][1] - fv0 - 0.05, 0.08, bottom=False), M_at(u + (0.02 if k == 0 else 0), (fv0 + R[2][1]) / 2, FZ))
        sb.walls.append(dict(ring=[[round(c, 3) for c in P.xz(*q)] for q in ((u - 0.03, fv0), (u + 0.04, fv0), (u + 0.04, R[2][1]), (u - 0.03, R[2][1]))], y0=LEV0, h=2.3))
    sb.add('chrome', p_tube([(fu0, fv0, FZ + 2.2), (fur, fv0, FZ + 2.2)], 0.012, 8), uv='tri', scale=0.5, bevel=False)
    for k in range(2):
        ua = fu0 + bw * k + 0.04; ub = fu0 + bw * (k + 1) - 0.02
        open_ = 0.35 if k == 0 else 0.75         # (how much of the opening the curtain covers)
        cw = (ub - ua) * open_; npl = int(cw / 0.045) + 3
        def fn(s, t, ua=ua, cw=cw, npl=npl):
            return (ua + s * cw, fv0 + 0.035 * math.sin(s * npl * math.pi) * (0.6 + 0.4 * t), FZ + 2.17 - t * 2.1)
        G = p_grid(fn, npl * 3, 4)
        G.UV = [[(uu * cw / 0.27 * 1.6, vv * 2.1 / 0.27) for uu, vv in f] for f in G.UV]
        sb.add('curtain', G, bevel=False)
        for q in range(npl):
            sb.add('items', p_cyl(0.016, 0.006, 8), M_at(ua + q * cw / max(1, npl - 1), fv0, FZ + 2.2, rx=90), cell='chrome', bevel=False)
        cu = (ua + ub) / 2
        Mw = WM(sb, 'B', cu)
        sb.add('oak', p_box(0.55, 0.025, 1.6), Mw @ M_at(0, -0.013, FZ + 0.35), grain=2)
        sb.add('mirror', quad((-0.25, -0.026, FZ + 0.38), (0.25, -0.026, FZ + 0.38), (0.25, -0.026, FZ + 1.92), (-0.25, -0.026, FZ + 1.92)), Mw, uv='tri', bevel=False)
        sb.add('oak', p_cyl(0.17, 0.035, 20), M_at(ub - 0.25, fv0 + 0.95, FZ + 0.43), uv='tri')
        sb.add('black', p_cyl(0.02, 0.43, 8), M_at(ub - 0.25, fv0 + 0.95, FZ), uv='tri', scale=0.5)
        sb.add('black', p_cyl(0.16, 0.012, 20), M_at(ub - 0.25, fv0 + 0.95, FZ), uv='tri', scale=0.5)
        sb.add('items', p_tube([(ua + 0.04, R[2][1] - 0.4, FZ + 1.75), (ua + 0.1, R[2][1] - 0.4, FZ + 1.75), (ua + 0.12, R[2][1] - 0.4, FZ + 1.8)], 0.006, 6), cell='chrome', bevel=False)
        downlight(sb, cu, fv0 + 0.7, 40.0)
    # the shop's lights: two tracks of spots aimed at the walls' goods, downlights down the aisle
    track_light(sb, -1.55, 1.2, 8.4, [1.8, 3.2, 4.6, 6.0, 7.4], [(-2.6, 2.4, 1.2), (-2.6, 3.8, 1.2), (-1.0, 4.4, 1.0), (-2.6, 6.5, 1.2), (-1.0, 6.8, 1.0)])
    track_light(sb, 1.35, 1.2, 8.4, [1.8, 3.2, 4.6, 6.0, 7.6], [(2.6, 2.4, 1.3), (2.6, 3.8, 1.3), (2.6, 4.9, 1.3), (2.4, 6.3, 1.2), (1.5, 7.0, 0.8)])
    for v in (1.3, 3.6, 5.9, 8.1):
        downlight(sb, 0.0, v, 90.0)
    # a cove of light along both side walls (a lit reveal in the ceiling's edge): it lights the ceiling and walls
    for side in ('L', 'R'):
        for v0_, v1_ in ((0.6, 10.6),):
            a = (wall_u(sb, side, v0_) + (0.12 if side == 'L' else -0.12), v0_, CZ - 0.12)
            b = (wall_u(sb, side, v1_) + (0.12 if side == 'L' else -0.12), v1_, CZ - 0.12)
            sb.add('ceiling', p_box(0.2, v1_ - v0_, 0.02), M_at((a[0] + b[0]) / 2, (v0_ + v1_) / 2, CZ - 0.14, rz=math.degrees(math.atan2(v1_ - v0_, b[0] - a[0])) - 90))
            led_strip(sb, a, b, 25.0, facing=(0, 0, 1))
    track_light(sb, 0.0, 0.25, 1.05, [0.45, 0.85], [(R[0][0] + 0.75, 0.7, 1.3), (R[1][0] - 0.75, 0.7, 1.3)])
    plant(sb, -0.3, R[2][1] - 0.35, 1.3, 21, 'pot_white', 0.18, 0.36)
    sb.spot(-1.75, 4.3, -1, 0, 'browse'); sb.spot(-0.25, 4.3, -1, 0, 'browse'); sb.spot(1.95, 3.4, 1, 0, 'browse')
    sb.spot(0.6, 7.0, 1, 0, 'browse'); sb.spot(2.4, 6.0, 1, 0, 'browse')


# ================================================================ the phone shop (n = 20)
# the screens' atlas (emissive), pixel rects (x, y, w, h) from the top left of a 1024 x 1024 image
SCR = {}
for _k in range(8):
    SCR['phone%d' % _k] = (_k * 128 + 4, 4, 120, 248)
for _k in range(4):
    SCR['tab%d' % _k] = (_k * 256 + 4, 260, 248, 184)
SCR['ad0'] = (0, 448, 512, 288); SCR['ad1'] = (512, 448, 512, 288)
SCR['mon'] = (0, 736, 256, 160); SCR['panel'] = (256, 736, 768, 288); SCR['watch'] = (0, 896, 128, 128)


def scr_rect(k):
    x, y, w, h = SCR[k]; N = 1024.0
    return (x / N, 1 - (y + h) / N, (x + w) / N, 1 - y / N)


def rrect_mask(h, w, r):
    Y, X = np.mgrid[0:h, 0:w] + 0.5
    dx = np.maximum(0, np.maximum(r - X, X - (w - r))); dy = np.maximum(0, np.maximum(r - Y, Y - (h - r)))
    return np.clip(r - np.sqrt(dx * dx + dy * dy) + 0.5, 0, 1)


def gen_screens():
    if 'screens' in GEN:
        return
    N = 1024; img = np.zeros((N, N, 3), np.float32) + 0.02
    pal = [('#1b2a6b', '#d15a7c'), ('#0f4c5c', '#e3b23c'), ('#2d1b4e', '#38a3a5'), ('#3a0ca3', '#f72585'), ('#14213d', '#fca311'),
           ('#264653', '#e9c46a'), ('#5f0f40', '#fb8b24'), ('#1d3557', '#a8dadc')]
    icons = ['#f94144', '#f3722c', '#f9c74f', '#90be6d', '#43aa8b', '#577590', '#4d908e', '#f8961e', '#277da1', '#ffffff', '#c77dff', '#ff99c8']
    r = np.random.default_rng(8)
    def wallpaper(h, w, a, b, seed):
        Y, X = np.mgrid[0:h, 0:w] / max(h, w)
        t = np.clip(0.6 * Y / (h / max(h, w)) + 0.4 * X, 0, 1)[..., None]
        out = hexc(a)[None, None] * (1 - t) + hexc(b)[None, None] * t
        rr = np.random.default_rng(seed)
        for q in range(3):
            cx, cy, rad = rr.random() * w, rr.random() * h, (0.2 + 0.3 * rr.random()) * max(h, w)
            m = np.exp(-(((np.arange(w)[None] - cx) ** 2 + (np.arange(h)[:, None] - cy) ** 2) / rad ** 2))[..., None]
            out = out * (1 - 0.35 * m) + hexc(b)[None, None] * 0.35 * m
        return out
    def put(k, arr):
        x, y, w, h = SCR[k]; img[y:y + h, x:x + w] = arr
    for k in range(8):
        x, y, w, h = SCR['phone%d' % k]; a, b = pal[k]
        im = wallpaper(h, w, a, b, k)
        im[4:10, 8:30] = 0.95; im[4:10, w - 30:w - 8] = 0.9             # (status bar)
        im[26:44, 16:80] = 0.97                                          # (a clock)
        isz = 20; gap = (w - 4 * isz) // 5
        for j in range(5 if k % 2 else 4):
            for i in range(4):
                c = hexc(icons[(i + j * 4 + k) % len(icons)]); xx = gap + i * (isz + gap); yy = 70 + j * (isz + 14)
                m = rrect_mask(isz, isz, 5)[..., None]; im[yy:yy + isz, xx:xx + isz] = im[yy:yy + isz, xx:xx + isz] * (1 - m) + c * m
        dock = rrect_mask(34, w - 12, 10)[..., None]; im[h - 44:h - 10, 6:w - 6] = im[h - 44:h - 10, 6:w - 6] * (1 - 0.4 * dock) + 0.4 * dock * 0.9
        for i in range(4):
            xx = gap + i * (isz + gap); c = hexc(icons[(i * 3 + k) % len(icons)]); m = rrect_mask(isz, isz, 5)[..., None]
            im[h - 37:h - 37 + isz, xx:xx + isz] = im[h - 37:h - 37 + isz, xx:xx + isz] * (1 - m) + c * m
        im *= rrect_mask(h, w, 14)[..., None]
        put('phone%d' % k, im)
    for k in range(4):
        x, y, w, h = SCR['tab%d' % k]; a, b = pal[(k * 2 + 1) % 8]
        im = wallpaper(h, w, a, b, 20 + k)
        isz = 22
        for j in range(4):
            for i in range(7):
                c = hexc(icons[(i + j * 7 + k) % len(icons)]); xx = 16 + i * 32; yy = 24 + j * 34
                m = rrect_mask(isz, isz, 6)[..., None]; im[yy:yy + isz, xx:xx + isz] = im[yy:yy + isz, xx:xx + isz] * (1 - m) + c * m
        im *= rrect_mask(h, w, 10)[..., None]
        put('tab%d' % k, im)
    for k, (a, b) in enumerate((('#0b132b', '#3a86ff'), ('#22092c', '#f05941'))):
        x, y, w, h = SCR['ad%d' % k]
        im = wallpaper(h, w, a, b, 40 + k) * 0.8
        for q, (px, ang) in enumerate(((300, 0), (380, 0))):        # (two phones, an invented product, lit screens)
            pw, ph = 70, 150; py = 70 + q * 20; px = px + q * 40
            m = rrect_mask(ph, pw, 12)[..., None]
            body = np.zeros((ph, pw, 3), np.float32) + hexc('#d8d8dc') * 0.6
            inner = wallpaper(ph - 8, pw - 8, pal[k * 3 + q][0], pal[k * 3 + q][1], 60 + q)
            body[4:-4, 4:-4] = inner
            im[py:py + ph, px:px + pw] = im[py:py + ph, px:px + pw] * (1 - m) + body * m
        glyph_bars(im, 40, 80, 200, 26, hexc('#ffffff'), 3 + k, 1)
        glyph_bars(im, 40, 125, 160, 12, hexc('#c9d6ff'), 5 + k, 2)
        im[190:222, 40:140] = hexc('#ffd166'); glyph_bars(im, 52, 198, 76, 16, hexc('#1b1b1b'), 9, 1)
        put('ad%d' % k, im)
    x, y, w, h = SCR['mon']; im = np.zeros((h, w, 3), np.float32) + hexc('#f2f4f7')
    im[:22] = hexc('#2b59c3'); glyph_bars(im, 10, 6, 120, 10, hexc('#ffffff'), 1)
    for j in range(6):
        glyph_bars(im, 12, 34 + j * 20, 150, 9, hexc('#404650'), 30 + j); im[34 + j * 20:43 + j * 20, 200:240] = hexc('#cfd6e0')
    put('mon', im)
    x, y, w, h = SCR['panel']; im = wallpaper(h, w, '#0b1d33', '#1f6f8b', 77)
    Y, X = np.mgrid[0:h, 0:w]
    for q in range(3):     # (an abstract wave mark, not a logo of anything real)
        yy = h / 2 + 40 * np.sin(X / 90.0 + q * 0.9) - 30 + q * 22
        m = np.exp(-((Y - yy) / 5.0) ** 2)[..., None] * (X < 300)[..., None]
        im = im * (1 - m) + hexc(['#5bc0eb', '#9bc53d', '#fde74c'][q]) * m
    glyph_bars(im, 340, 110, 360, 40, hexc('#ffffff'), 12, 1); glyph_bars(im, 340, 170, 300, 16, hexc('#a9d6e5'), 13, 1)
    put('panel', im)
    x, y, w, h = SCR['watch']; im = wallpaper(h, w, '#101010', '#3a86ff', 90) * 0.6; put('watch', im)
    ps = []
    for nm, a, c in (('col', img, True),):
        p = os.path.join(TMP, 'screens_col.jpg'); img_save(a, p, True, 88, topdown=True); ps.append(p)
    nn = np.zeros((8, 8, 3), np.float32) + np.array([0.5, 0.5, 1.0]); pn = os.path.join(TMP, 'screens_nor.jpg'); img_save(nn, pn, False)
    am = np.zeros((8, 8, 3), np.float32) + np.array([1, 0.08, 0]); pa = os.path.join(TMP, 'screens_arm.jpg'); img_save(am, pa, False)
    GEN['screens'] = (ps[0], pn, pa)


def phone(sb, M, k, lying=True, tablet=False, body='phone_black'):
    """a phone (7.2 x 15.2 x 0.8 cm) or a tablet (17.5 x 25 x 0.7 cm) lying face up: rounded body, a lit screen, a
    camera bump on the back"""
    w, l, t, r = (0.175, 0.25, 0.007, 0.012) if tablet else (0.072, 0.152, 0.008, 0.009)
    sb.add('items', p_rbox(w, l, t, min(r, t * 0.49), 2), M, cell=body, bevel=False)
    sc = 'tab%d' % (k % 4) if tablet else 'phone%d' % (k % 8)
    bz = 0.004 if tablet else 0.0025
    q = quad((-w / 2 + bz, -l / 2 + bz, t + 0.0004), (w / 2 - bz, -l / 2 + bz, t + 0.0004), (w / 2 - bz, l / 2 - bz, t + 0.0004), (-w / 2 + bz, l / 2 - bz, t + 0.0004))
    a, b, c, d = scr_rect(sc)
    if tablet:      # (the tablet lies landscape: the image across the long side)
        q.UV = [[(a, d), (a, b), (c, b), (c, d)]]
    else:
        q.UV = [[(a, b), (c, b), (c, d), (a, d)]]
    sb.add('screen', q, M, bevel=False)


def phone_stand(sb, M, k, body):
    """a small clear-acrylic stand holding a phone at 70 degrees (on the wall ledge)"""
    sb.add('items', p_box(0.08, 0.07, 0.008), M, cell='plastic_white')
    sb.add('items', p_box(0.06, 0.008, 0.09), M @ M_at(0, 0.02, 0.008, rx=-20), cell='plastic_white')
    phone(sb, M @ M_at(0, 0.0, 0.012, rx=70) @ M_at(0, 0.076, 0), k, body=body)


def display_table(sb, u, v, L=2.0, W=0.95, seed=0):
    """a phone table: an oak top with a white Corian-like edge band on a white plinth; phones in two rows with
    tethers, tablets at the ends"""
    h = 0.9; M0 = M_at(u, v, FZ)
    sb.add('white', p_box(W - 0.2, L - 0.2, 0.08, bottom=False), M0 @ M_at(0, 0, 0))
    sb.add('white', p_box(W - 0.12, L - 0.12, h - 0.12), M0 @ M_at(0, 0, 0.08))
    sb.add('white', p_box(W, L, 0.04), M0 @ M_at(0, 0, h - 0.04))
    sb.add('oak', p_box(W - 0.06, L - 0.06, 0.006, bottom=False), M0 @ M_at(0, 0, h), grain=1)  # (a light oak inlay)
    led_strip(sb, (u - W / 2 + 0.03, v - L / 2 + 0.1, FZ + h - 0.041), (u - W / 2 + 0.03, v + L / 2 - 0.1, FZ + h - 0.041), 4.0)
    r_ = np.random.default_rng(seed); bodies = ['phone_black', 'phone_silver', 'phone_blue', 'phone_gold', 'phone_green']
    for row, du in enumerate((-0.2, 0.2)):
        for k in range(5):
            dv = -0.6 + k * 0.3
            ph = M0 @ M_at(du, dv, h + 0.006, rz=90 if row == 0 else -90) @ M_at(0, 0, 0, rz=0)
            sb.add('items', p_box(0.05, 0.03, 0.004), M0 @ M_at(du, dv, h + 0.006), cell='plastic_white')
            phone(sb, ph @ M_at(0, 0, 0.004, rx=-6), k + row * 5 + seed, body=bodies[(k + row) % 5])
            P = [(du + (0.09 if row else -0.09) * 0.0, dv, h + 0.006), (du * 1.5, dv + 0.02, h + 0.004), (du * 1.6, dv + 0.04, h + 0.0)]
            sb.add('items', p_tube([(u + du * 1.0 + (0.0), v + dv, FZ + h + 0.008), (u + du * 1.45, v + dv + 0.03, FZ + h + 0.004)], 0.0025, 4, caps=False), cell='plastic_grey', bevel=False)
    for k, dv in enumerate((-0.45, 0.45)):         # (two watches on small white pillars, in the middle row)
        sb.add('white', p_cyl(0.035, 0.12, 16), M0 @ M_at(0, dv, h), uv='tri', scale=0.5)
        Mw_ = M0 @ M_at(0, dv, h + 0.12)
        sb.add('items', p_rbox(0.04, 0.046, 0.012, 0.005, 2, bottom=False), Mw_, cell='phone_black', bevel=False)
        q = quad((-0.017, -0.02, 0.0125), (0.017, -0.02, 0.0125), (0.017, 0.02, 0.0125), (-0.017, 0.02, 0.0125)); a, b, c, d = scr_rect('watch')
        q.UV = [[(a, b), (c, b), (c, d), (a, d)]]; sb.add('screen', q, Mw_, bevel=False)
        sb.add('items', p_tube([(0, -0.13, -0.03), (0, -0.06, 0.0), (0, 0.06, 0.0), (0, 0.13, -0.03)], 0.011, 6), Mw_ @ M_at(0, 0, 0.005), cell='rubber' if k else 'pack4', bevel=False)
    for dv in (-L / 2 + 0.22, L / 2 - 0.22):
        sb.add('items', p_box(0.12, 0.05, 0.006), M0 @ M_at(0, dv, h + 0.006), cell='plastic_white')
        phone(sb, M0 @ M_at(0, dv, h + 0.012, rx=-8 if dv < 0 else 8), int(r_.integers(0, 4)), tablet=True, body='phone_silver')
    sb.solid_rect(u - W / 2, u + W / 2, v - L / 2, v + L / 2, h, 'table')
    sb.spot(u + W / 2 + 0.35, v, -1, 0, 'browse'); sb.spot(u - W / 2 - 0.35, v - 0.4, 1, 0, 'browse')


def wall_screen(sb, M, w, h, key, z0):
    """a big thin screen on a wall (frame: the wall's): a black bezel, the lit picture"""
    sb.add('items', p_box(w + 0.03, 0.04, h + 0.03), M @ M_at(0, -0.02, z0 - 0.015), cell='plastic_black')
    q = quad((-w / 2, -0.0405, z0), (w / 2, -0.0405, z0), (w / 2, -0.0405, z0 + h), (-w / 2, -0.0405, z0 + h))
    a, b, c, d = scr_rect(key); q.UV = [[(a, b), (c, b), (c, d), (a, d)]]
    sb.add('screen', q, M, bevel=False)


def blister(sb, M, cellname, w=0.1, h=0.17):
    """a packaged accessory hanging from a hook: a printed card with a clear bubble"""
    sb.add('items', p_box(w, 0.004, h), M @ M_at(0, 0, -h), cell=cellname, bevel=False)
    sb.add('items', p_rbox(w * 0.7, 0.025, h * 0.55, 0.008, 1, bottom=False), M @ M_at(0, -0.014, -h * 0.85, rx=0), cell='glass_dark', bevel=False)


def stool(sb, u, v, h=0.68, seat='leather'):
    M0 = M_at(u, v, FZ)
    sb.add('black', p_cyl(0.2, 0.012, 24), M0, uv='tri', scale=0.5)
    sb.add('steel', p_cyl(0.025, h - 0.06, 12), M0 @ M_at(0, 0, 0.012), uv='tri', scale=0.5)
    sb.add('steel', p_tube([(0.16 * math.cos(a), 0.16 * math.sin(a), 0.3) for a in np.linspace(0, 2 * math.pi, 17)], 0.008, 6, caps=False), M0, uv='tri', scale=0.5, bevel=False)
    for a in (0, 2.1, 4.2):
        sb.add('steel', p_tube([(0, 0, 0.3), (0.16 * math.cos(a), 0.16 * math.sin(a), 0.3)], 0.006, 6, caps=False), M0, uv='tri', scale=0.5, bevel=False)
    sb.add('black', p_cyl(0.12, 0.03, 16), M0 @ M_at(0, 0, h - 0.07), uv='tri', scale=0.5)
    sb.add(seat, p_lathe([(0, 0), (0.17, 0), (0.18, 0.02), (0.175, 0.05), (0.15, 0.065), (0, 0.068)], 20), M0 @ M_at(0, 0, h - 0.04), bevel=False)
    sb.solid_disc(u, v, 0.2, h, 'stool', 10)
    sb.spot(u, v, 0, 1, 'seat')


def phones_mats():
    n = 20
    mdef(n, 'floor', 'marble', '#f4f3f1', 0.5)
    mdef(n, 'oak', 'oak', '#fffbf6', 0.7)
    mdef(n, 'plaster', 'plaster', '#f4f4f2', 0.25)
    mdef(n, 'ceiling', 'plaster', '#f6f6f4', 0.2)
    mdef(n, 'white', 'plaster', '#f7f7f5', 0.05)
    mdef(n, 'slat', 'plaster', '#e9e9e6', 0.05)
    mdef(n, 'steel', 'metal', '#d0d0d0', 0.4)
    mdef(n, 'black', 'metal', '#262626', 0.4)
    mdef(n, 'leather', 'leather', '#4a4f55', 0.8)
    mdef(n, 'items', 'items', '#ffffff', 0.5)
    mdef(n, 'leaves', 'items', '#ffffff', 0.6, double=True)
    mdef(n, 'front', None, '#d9e6e8', glass=True, alpha=0.16)
    mdef(n, 'screen', 'screens', '#ffffff', lit='tex')
    mdef(n, 'lamp', None, '#ffffff', lit='#fff3e4')
    mdef(n, 'letters', None, '#ffffff', lit='#eaf6ff')
    mdef(n, 'board', None, '#1d2a3c', lm=False, rough=0.35, metal=0.4)


def phones(sb):
    n = 20; P = sb.P; R = P.room
    gen_screens()
    shell(sb, 'floor', 'plaster', 'ceiling', skirting='white')
    shopfront(sb, 'steel')
    sign(sb, 'board', 'letters', SHOPDEF[n]['he'], SHOPDEF[n]['en'], 0.3, 0.12)
    # the accessories wall (left): a white slatwall with chrome hooks and packs, two shelves of boxed earphones
    v0, v1 = 1.5, 8.7; vm = (v0 + v1) / 2; L = v1 - v0
    M = WM(sb, 'L', vm)
    sb.add('slat', p_box(L, 0.025, 2.3, bottom=False), M @ M_at(0, -0.0125, FZ + 0.12))
    for k in range(23):           # (the slatwall's grooves: dark strips)
        z = FZ + 0.25 + k * 0.095
        sb.add('items', quad((-L / 2, -0.0252, z), (L / 2, -0.0252, z), (L / 2, -0.0252, z + 0.012), (-L / 2, -0.0252, z + 0.012)), M, cell='plastic_grey', bevel=False)
    cells = ['pack%d' % k for k in range(8)]
    r_ = np.random.default_rng(20)
    nc = int(L / 0.22)
    for i in range(nc):
        x = -L / 2 + 0.15 + i * (L - 0.3) / (nc - 1)
        if abs(x - 0.0) < 0.5:
            continue          # (a gap for the shelves in the middle)
        for j, z in enumerate((0.75, 1.15, 1.55, 1.95)):
            sb.add('items', p_tube([(x, -0.026, FZ + z), (x, -0.2, FZ + z + 0.02)], 0.003, 4, caps=False), M, cell='chrome', bevel=False)
            for q in range(2 if (i + j) % 3 else 3):
                blister(sb, M @ M_at(x, -0.05 - q * 0.03, FZ + z + 0.01), cells[int(r_.integers(0, 8))])
    for z in (0.9, 1.35, 1.8):
        sb.add('white', p_box(0.95, 0.3, 0.025), M @ M_at(0, -0.15, FZ + z))
        for k in range(4):
            sb.add('items', p_box(0.16, 0.16, 0.2), M @ M_at(-0.33 + k * 0.22, -0.13, FZ + z + 0.025), cell=['box_white', 'box_black'][(k + int(z * 10)) % 2])
        led_strip(sb, Vector(M @ Vector((-0.45, -0.28, FZ + z - 0.002))), Vector(M @ Vector((0.45, -0.28, FZ + z - 0.002))), 10.0)
    lu = wall_u(sb, 'L', vm)
    sb.solid([(lu, v0), (lu + 0.3, v0), (lu + 0.3, v1), (lu, v1)], 2.4, 'accessories wall')
    # the display tables
    display_table(sb, -1.1, 3.3, 2.0, 0.95, 0)
    display_table(sb, -1.1, 6.3, 2.0, 0.95, 3)
    # the right wall: two big screens over a white ledge with phones on stands
    v0, v1 = 1.8, 8.4; vm = (v0 + v1) / 2; L = v1 - v0
    M = WM(sb, 'R', vm)
    sb.add('white', p_box(L, 0.32, 0.04), M @ M_at(0, -0.16, FZ + 0.98))
    sb.add('white', p_box(L, 0.04, 0.2), M @ M_at(0, -0.02, FZ + 0.8))
    led_strip(sb, Vector(M @ Vector((-L / 2, -0.3, FZ + 0.978))), Vector(M @ Vector((L / 2, -0.3, FZ + 0.978))), 6.0)
    bodies = ['phone_black', 'phone_silver', 'phone_blue', 'phone_gold', 'phone_green']
    for k in range(14):
        x = -L / 2 + 0.25 + k * (L - 0.5) / 13
        phone_stand(sb, M @ M_at(x, -0.17, FZ + 1.02), k, bodies[k % 5])
    wall_screen(sb, M @ M_at(-1.6, 0, 0), 1.6, 0.9, 'ad0', FZ + 1.45)
    wall_screen(sb, M @ M_at(1.6, 0, 0), 1.6, 0.9, 'ad1', FZ + 1.45)
    lu = wall_u(sb, 'R', vm)
    sb.solid([(lu - 0.32, v0), (lu, v0), (lu, v1), (lu - 0.32, v1)], 1.0, 'ledge')
    # the service counter (back): white, an oak top, a monitor and a card reader; three stools; the lit panel behind
    cu0, cu1, cv0, cv1 = -1.7, 1.1, 9.15, 9.75
    sb.add('black', p_box(cu1 - cu0 - 0.08, cv1 - cv0 - 0.08, 0.08, bottom=False), M_at((cu0 + cu1) / 2, (cv0 + cv1) / 2, FZ))
    sb.add('white', p_box(cu1 - cu0, cv1 - cv0, 0.97), M_at((cu0 + cu1) / 2, (cv0 + cv1) / 2, FZ + 0.08))
    sb.add('oak', p_box(cu1 - cu0 + 0.06, cv1 - cv0 + 0.1, 0.04), M_at((cu0 + cu1) / 2, (cv0 + cv1) / 2 - 0.03, FZ + 1.05), grain=0)
    led_strip(sb, (cu0 + 0.05, cv0 - 0.07, FZ + 1.048), (cu1 - 0.05, cv0 - 0.07, FZ + 1.048), 8.0)
    for k, cu in enumerate((-1.0, 0.25)):
        Mt = M_at(cu, cv1 - 0.15, FZ + 1.09, rz=180)
        sb.add('steel', p_box(0.2, 0.15, 0.008), Mt)
        sb.add('steel', p_box(0.04, 0.02, 0.3), Mt @ M_at(0, 0.03, 0.008))
        sb.add('items', p_box(0.5, 0.025, 0.31), Mt @ M_at(0, 0.0, 0.18), cell='plastic_black')
        q = quad((-0.235, -0.0128, 0.012), (0.235, -0.0128, 0.012), (0.235, -0.0128, 0.295), (-0.235, -0.0128, 0.295))
        a, b, c, d = scr_rect('mon'); q.UV = [[(a, b), (c, b), (c, d), (a, d)]]
        sb.add('screen', q, Mt @ M_at(0, 0, 0.18), bevel=False)
        sb.add('items', p_box(0.08, 0.15, 0.04), M_at(cu + 0.45, cv0 + 0.15, FZ + 1.09, rz=-15), cell='plastic_grey')
    phone(sb, M_at(-0.4, cv0 + 0.12, FZ + 1.09, rz=12), 2, body='phone_silver')
    sb.solid_rect(cu0, cu1, cv0 - 0.08, cv1, 1.09, 'counter')
    sb.spot(-1.0, 10.25, 0, -1, 'counter'); sb.spot(0.25, 10.25, 0, -1, 'counter')
    for cu in (-1.2, -0.3, 0.6):
        stool(sb, cu, cv0 - 0.5)
    Mw = WM(sb, 'B', -0.3)
    q = quad((-1.5, -0.006, FZ + 1.3), (1.5, -0.006, FZ + 1.3), (1.5, -0.006, FZ + 2.43), (-1.5, -0.006, FZ + 2.43))
    a, b, c, d = scr_rect('panel'); q.UV = [[(a, b), (c, b), (c, d), (a, d)]]
    sb.add('items', p_box(3.06, 0.005, 1.19), Mw @ M_at(0, -0.002, FZ + 1.27), cell='plastic_black')
    sb.add('screen', q, Mw @ M_at(0, -0.002, 0), bevel=False)
    # a plant by the counter; a phone shop's ceiling: three recessed light lines and downlights
    plant(sb, R[2][0] - 0.45, R[2][1] - 0.45, 1.5, 31, 'pot_white', 0.2, 0.42)
    for u in (-1.1, 0.25, 1.6):
        led_strip(sb, (u, 0.9, CZ - 0.002), (u, 8.9, CZ - 0.002), 20.0, w=0.06)
        sb.add('items', p_box(0.08, 8.04, 0.004, bottom=False), M_at(u, 4.9, CZ - 0.006), cell='plastic_grey', bevel=False)
    for u in (-0.9, 0.7):
        downlight(sb, u, 9.5, 50.0)
    sb.spot(1.9, 3.2, 1, 0, 'browse'); sb.spot(1.9, 6.4, 1, 0, 'browse'); sb.spot(-2.1, 2.5, -1, 0, 'browse')


# ================================================================ meshes, lights, cameras
def gen_items():
    if 'items' in GEN:
        return
    col, arm, nor = make_items_tex()
    ps = []
    for nm, a, c in (('col', col, True), ('nor', nor, False), ('arm', arm, False)):
        p = os.path.join(TMP, 'items_%s.jpg' % nm); img_save(a, p, c, 88, topdown=True); ps.append(p)
    GEN['items'] = ps


def mesh_from_acc(name, a, mats):
    me = bpy.data.meshes.new(name)
    me.from_pydata(a.V, [], a.F)
    uvl = me.uv_layers.new(name='UVMap')
    flat = [c for f in a.UV for uv in f for c in uv]
    uvl.uv.foreach_set('vector', flat)
    me.polygons.foreach_set('use_smooth', a.S)
    for m in mats:
        me.materials.append(m)
    me.validate(clean_customdata=False)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def apply_bevel(ob, width=0.003):
    mod = ob.modifiers.new('bevel', 'BEVEL'); mod.width = width; mod.segments = 1; mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(40); mod.harden_normals = True; mod.use_clamp_overlap = True
    mod.miter_outer = 'MITER_ARC'
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob], selected_editable_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier=mod.name)


def join(obs, name):
    obs = [o for o in obs if o]
    if not obs:
        return None
    if len(obs) > 1:
        with bpy.context.temp_override(object=obs[0], active_object=obs[0], selected_objects=obs, selected_editable_objects=obs):
            bpy.ops.object.join()
    ob = obs[0]; ob.name = name; ob.data.name = name
    return ob


def uv_cov(me, tag):
    uv = me.uv_layers['UVMap_LM']; a = np.empty(len(me.loops) * 2, np.float32); uv.uv.foreach_get('vector', a); a = a.reshape(-1, 2)
    st = np.array([p.loop_start for p in me.polygons]); tot = np.array([p.loop_total for p in me.polygons])
    ar = 0.0; zero = 0
    for s0, n0 in zip(st, tot):
        q = a[s0:s0 + n0]; x = 0.5 * abs(float(np.dot(q[:, 0], np.roll(q[:, 1], -1)) - np.dot(q[:, 1], np.roll(q[:, 0], -1))))
        ar += x; zero += x < 1e-12
    log('  UV1', tag, a.min(0), a.max(0), 'coverage %.3f, zero-area faces %d of %d' % (ar, zero, len(st)))


def lm_uvs(ob, size):
    me = ob.data; uv = me.uv_layers.new(name='UVMap_LM'); me.uv_layers.active = uv
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.view_layer.objects:
        o.select_set(o == ob)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    for mm, im_ in (('ADD', 0.003),):
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), margin_method=mm, island_margin=im_, area_weight=0.0,
                                 scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    uv = me.uv_layers['UVMap_LM']; a = np.empty(len(me.loops) * 2, np.float32); uv.uv.foreach_get('vector', a); a = a.reshape(-1, 2)
    ar = 0.0
    for p_ in me.polygons:
        q = a[p_.loop_start:p_.loop_start + p_.loop_total]
        ar += 0.5 * abs(float(np.dot(q[:, 0], np.roll(q[:, 1], -1)) - np.dot(q[:, 1], np.roll(q[:, 0], -1))))
    import hashlib
    log('  UV1 bounds', a.min(0), a.max(0), 'coverage %.3f' % ar, 'hash', hashlib.md5(np.round(a, 5).tobytes()).hexdigest()[:12])
    me.uv_layers.active = me.uv_layers['UVMap']
    me.uv_layers['UVMap'].active_render = True


def build_shop_objects(sb, root):
    """the accumulators -> objects (bevelled where asked), joined: S3_<n>_room (lightmapped, multi-material),
    S3_<n>_glass, S3_<n>_lit, S3_<n>_misc; parented to the group S3_<n>; world coordinates"""
    n = sb.n; M = sb.P.M
    mats = {k: build_material(n, k) for k in {k for k, b in sb.acc}}
    sb.mats = mats
    groups = {'room': [], 'glass': [], 'lit': [], 'misc': []}
    for (k, bev), a in sb.acc.items():
        a.V = [tuple(M @ Vector(v)) for v in a.V]
        ob = mesh_from_acc('S3_%d_%s%s' % (n, k, '_b' if bev else ''), a, [mats[k]])
        if bev:
            apply_bevel(ob)
        log('    %-10s %s %6d' % (k, 'b' if bev else ' ', tris(ob)))
        o = MATDEF[n][k][1]
        g = 'glass' if o['glass'] else 'lit' if o['lit'] else 'room' if o['lm'] else 'misc'
        groups[g].append(ob)
    grp = bpy.data.objects.new('S3_%d' % n, None); bpy.context.scene.collection.objects.link(grp); grp.parent = root
    out = {}
    for g, obs in groups.items():
        ob = join(obs, 'S3_%d_%s' % (n, g))
        if ob:
            ob.parent = grp; out[g] = ob
    if 'room' in out:
        lm_uvs(out['room'], LM_SIZE)
    # (every exported mesh gets the second UV set, so the game sees one layout; zero where unused)
    for g in ('glass', 'lit', 'misc'):
        if g in out:
            out[g].data.uv_layers.new(name='UVMap_LM'); out[g].data.uv_layers['UVMap'].active_render = True
    sb.objs = out
    for k, mm in mats.items():
        log('  mat', mm.name)
    return out


WARM = (1.0, 0.74, 0.47)        # (the light colour make_dizengoff.py bakes the atrium with: about 3000 K, so the shops match)


def make_lights(sb):
    M = sb.P.M; R3 = M.to_3x3()
    out = []
    for L in sb.lights:
        ld = bpy.data.lights.new('L', L['kind'])
        ld.energy = L['power']
        ld.color = WARM if L['temp'] <= 3200 else (1.0, 0.86, 0.7)
        if L['kind'] in ('POINT', 'SPOT'):
            ld.shadow_soft_size = L['size']
        if L['kind'] == 'SPOT':
            ld.spot_size, ld.spot_blend = L['spot']
        if L['kind'] == 'AREA':
            ld.shape = L['shape'] or 'RECTANGLE'; ld.size = L['size']; ld.size_y = L['size_y'] or L['size']
        ob = bpy.data.objects.new('L_%d' % sb.n, ld); bpy.context.scene.collection.objects.link(ob)
        ob.location = M @ Vector(L['at'])
        rl = Euler_to_mat(L['rot'])
        ob.matrix_world = Matrix.Translation(M @ Vector(L['at'])) @ (R3 @ rl).to_4x4()
        out.append(ob)
    # the atrium outside: a soft warm area light in front of the glass, facing in
    ld = bpy.data.lights.new('atr', 'AREA'); ld.shape = 'RECTANGLE'; ld.size = 6.0; ld.size_y = 3.0; ld.energy = 900
    ld.color = (1.0, 0.86, 0.7)
    ob = bpy.data.objects.new('L_atr_%d' % sb.n, ld); bpy.context.scene.collection.objects.link(ob); ob.visible_camera = False
    rl = Matrix.Rotation(math.radians(-90), 3, 'X')      # (area lights shine along -z; turn it to shine along +y)
    ob.matrix_world = Matrix.Translation(M @ Vector((0, -3.5, 2.0))) @ (R3 @ rl).to_4x4()
    out.append(ob)
    return out


def Euler_to_mat(r):
    from mathutils import Euler
    return Euler(r, 'XYZ').to_matrix()


def setup_render(samples, w=1280, h=720):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.cycles.use_denoising = False; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 4; sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 8
    sc.cycles.sample_clamp_indirect = 1.5; sc.cycles.sample_clamp_direct = 12.0; sc.cycles.blur_glossy = 2.0
    sc.cycles.use_adaptive_sampling = True; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0.0
    try:
        sc.view_settings.use_white_balance = False
    except Exception:
        pass
    if sc.world is None:
        sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True; bg = sc.world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.20, 0.17, 0.13, 1); bg.inputs[1].default_value = 0.35


def camera(sb, eye, look, lens=17.0):
    M = sb.P.M
    cam = bpy.context.scene.camera
    if cam is None:
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(cam)
        bpy.context.scene.camera = cam
    cam.data.lens = lens; cam.data.sensor_width = 36; cam.data.clip_start = 0.05
    e = M @ Vector(eye); t = M @ Vector(look)
    cam.location = e; cam.rotation_euler = (t - e).to_track_quat('-Z', 'Y').to_euler()


VIEWS = {
    'door': ((0.0, 0.25, 1.6 + FZ), (0.0, 6.0, 1.3)),
    'back': ((-0.45, 10.45, 1.6 + FZ), (0.0, 1.0, 1.2)),
    'q': ((-1.85, 0.9, 1.6 + FZ), (1.6, 7.5, 1.0)),
    'front': ((0.6, -5.5, 1.6 + FZ), (0.0, 0.0, 2.6)),
}
if '--views' in ARGS:
    VIEWS = {k: v for k, v in VIEWS.items() if k in arg('--views').split(',')}


def backdrop(sb):
    """(previews only) the atrium seen through the glass: a far warm-grey wall and a floor"""
    m = bpy.data.materials.new('backdrop'); m.use_nodes = True; nt = m.node_tree
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (0.95, 0.62, 0.36, 1); e.inputs[1].default_value = 0.7
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs[0])
    for pts in (((-12, -9, 0), (12, -9, 0), (12, -9, 9), (-12, -9, 9)), ((-12, -9, 0.01), (12, -9, 0.01), (12, -0.35, 0.01), (-12, -0.35, 0.01))):
        me = bpy.data.meshes.new('bd'); me.from_pydata([tuple(sb.P.M @ Vector(q)) for q in pts], [], [(0, 1, 2, 3)]); me.materials.append(m)
        ob = bpy.data.objects.new('BACKDROP', me); bpy.context.scene.collection.objects.link(ob)


EMIS_PREVIEW = 1.0


def render_views(sb, outdir, tag=''):
    os.makedirs(outdir, exist_ok=True)
    lit = [m for m in sb.mats.values() if m.get('lit')]
    for m in lit:
        m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = EMIS_PREVIEW
    for nm, (e, t) in VIEWS.items():
        camera(sb, e, t)
        p = os.path.join(outdir, '%d_%s%s.png' % (sb.n, nm, tag))
        bpy.context.scene.render.filepath = p; bpy.context.scene.render.image_settings.file_format = 'PNG'
        t0 = time.time(); bpy.ops.render.render(write_still=True); log('render', p, '%.0fs' % (time.time() - t0))
        im = bpy.data.images.load(p); a = img_pixels(im)[..., :3].copy(); bpy.data.images.remove(im)
        a = denoise(a, np.ones(a.shape[:2], bool), 1)
        im = bpy.data.images.new('r', a.shape[1], a.shape[0]); b = np.ones(a.shape[:2] + (4,), np.float32); b[..., :3] = a
        im.pixels.foreach_set(b.ravel()); im.filepath_raw = p; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
    for m in lit:
        m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.0


# ================================================================ the lightmap bake
def bake_lightmap(sb, path):
    ob = sb.objs.get('room')
    if ob is None:
        return
    sc = bpy.context.scene; sc.cycles.samples = LM_SAMPLES; sc.cycles.use_adaptive_sampling = False
    img = bpy.data.images.new('lm_%d' % sb.n, LM_SIZE, LM_SIZE, alpha=True, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    nodes = []
    for m in ob.data.materials:
        nd = m.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = img; nd.name = 'LMBAKE'
        m.node_tree.nodes.active = nd; nodes.append((m, nd))
    me = ob.data; me.uv_layers.active = me.uv_layers['UVMap_LM']
    for o in bpy.context.view_layer.objects:
        o.select_set(o == ob)
    bpy.context.view_layer.objects.active = ob
    t0 = time.time()
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=8 if LM_SIZE >= 2048 else 2,
                        margin_type='EXTEND', use_clear=True, target='IMAGE_TEXTURES')
    log('bake', sb.n, '%.0fs' % (time.time() - t0))
    me.uv_layers.active = me.uv_layers['UVMap']
    a = img_pixels(img).copy()
    rgb = a[..., :3]; cov = a[..., 3] > 0.5
    if 'fruit' in ob:                            # (fruit packed in one another have faces no light reaches: none goes near black)
        cols, N = ob['fruit']; c_ = LM_SIZE / cols
        for k in range(N):
            y0, x0 = int(k // cols * c_), int(k % cols * c_); y1, x1 = int((k // cols + 1) * c_), int((k % cols + 1) * c_); q = rgb[y0:y1, x0:x1]; m = cov[y0:y1, x0:x1]
            if m.any():
                l = q.max(-1); f = 0.42 * float(np.percentile(l[m], 88)); g = np.maximum(l, 1e-4); up = np.where(l < f, f / g, 1.0)[..., None]; t_ = q[m].mean(0); q[:] = np.where(l[..., None] < f * 0.2, t_ / max(1e-4, t_.max()) * f, q * up)
    if 'gkband' in ob:                           # (goods deep in a shelf: none near black, none burnt out)
        q = rgb[:int(ob['gkband'] * LM_SIZE)]; m = cov[:len(q)]; l = np.maximum(q.max(-1), 1e-4); md = float(np.median(l[m])); hi = max(md, 0.62); t = np.clip(0.46 * hi + 0.62 * l, 0, 1.75 * hi); q *= (t / l)[..., None]; q[~m] = q[m].mean(0)
    dn = oidn(rgb, cov); rgb = dn if dn is not None else denoise(rgb, cov)
    v = np.clip(rgb / 2.0, 0, 1)
    v = np.where(v <= 0.0031308, v * 12.92, 1.055 * np.power(v, 1 / 2.4) - 0.055)
    img_save(v, path, False, 90)          # (the values are already sRGB-encoded: save them as they are)
    for m, nd in nodes:
        m.node_tree.nodes.remove(nd)
    log('lightmap', path, 'mean irradiance %.3f, >2: %.4f' % (float(rgb[cov].mean()), float((rgb[cov] > 2).mean())))
    sb.lm_img = (img, rgb)


def oidn(rgb, cov):
    """the lightmap cleaned by Open Image Denoise (Blender's own copy of the library, its HDR filter), the empty texels first filled from
    their neighbours; None when that fails"""
    try:
        a = rgb.copy(); c = cov.copy()
        for _ in range(10):                      # (spread each island a few texels, so its edge isn't mixed with black)
            if c.all(): break
            acc = np.zeros_like(a); w = np.zeros(c.shape, np.float32)
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                k = np.roll(c, (dy, dx), (0, 1)); acc += np.roll(a, (dy, dx), (0, 1)) * k[..., None]; w += k
            n = (~c) & (w > 0); a[n] = acc[n] / w[n][:, None]; c |= n
        import ctypes as ct
        H, W = c.shape; L = ct.CDLL(next(q for q in (os.path.join(d, 'bpy', 'lib', 'libOpenImageDenoise.so.2') for d in sys.path) if os.path.exists(q))); V = ct.c_void_p; Z = ct.c_size_t
        for f, r, q in (('oidnNewDevice', V, [ct.c_int]), ('oidnCommitDevice', None, [V]), ('oidnNewBuffer', V, [V, Z]), ('oidnWriteBuffer', None, [V, Z, Z, V]), ('oidnReadBuffer', None, [V, Z, Z, V]),
                        ('oidnNewFilter', V, [V, ct.c_char_p]), ('oidnSetFilterImage', None, [V, ct.c_char_p, V, ct.c_int, Z, Z, Z, Z, Z]), ('oidnSetFilterBool', None, [V, ct.c_char_p, ct.c_bool]), ('oidnCommitFilter', None, [V]), ('oidnExecuteFilter', None, [V]),
                        ('oidnGetDeviceError', ct.c_int, [V, ct.POINTER(ct.c_char_p)])):
            getattr(L, f).restype = r; getattr(L, f).argtypes = q
        a = np.ascontiguousarray(a, np.float32); out = np.empty_like(a); dv = L.oidnNewDevice(1); L.oidnCommitDevice(dv); n = a.nbytes; bi, bo = L.oidnNewBuffer(dv, n), L.oidnNewBuffer(dv, n)
        L.oidnWriteBuffer(bi, 0, n, a.ctypes.data); fl = L.oidnNewFilter(dv, b'RT'); L.oidnSetFilterBool(fl, b'hdr', True)
        L.oidnSetFilterImage(fl, b'color', bi, 3, W, H, 0, 0, 0); L.oidnSetFilterImage(fl, b'output', bo, 3, W, H, 0, 0, 0); L.oidnCommitFilter(fl); L.oidnExecuteFilter(fl)
        er = ct.c_char_p(); code = L.oidnGetDeviceError(dv, ct.byref(er))
        if code: raise RuntimeError(er.value)
        L.oidnReadBuffer(bo, 0, n, out.ctypes.data)
        e = float(np.abs(out[cov] - rgb[cov]).mean() / max(1e-6, rgb[cov].mean())); log('oidn: mean change %.3f, mean %.3f -> %.3f' % (e, rgb[cov].mean(), out[cov].mean()))
        return out if 1e-5 < e < 1.0 and abs(out[cov].mean() / rgb[cov].mean() - 1) < 0.1 else None
    except Exception as ex:
        log('oidn failed:', ex); return None


def denoise(rgb, cov, it=2):
    """an edge-keeping blur inside the baked texels: neighbours (5 x 5) weighted by their likeness in luminance"""
    out = rgb.copy(); lum = rgb.mean(-1)
    for _ in range(it):
        acc = np.zeros_like(out); wsum = np.zeros(out.shape[:2], np.float32); l0 = out.mean(-1)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                sh = np.roll(np.roll(out, dy, 0), dx, 1); c = np.roll(np.roll(cov, dy, 0), dx, 1)
                ls = sh.mean(-1)
                w = np.exp(-(dx * dx + dy * dy) / 4.5) * np.exp(-((ls - l0) / (0.15 * l0 + 0.02)) ** 2) * c
                acc += sh * w[..., None]; wsum += w
        out = np.where(cov[..., None], acc / np.maximum(wsum, 1e-6)[..., None], out)
    return out


def back_check(shops, outdir):
    """(a check) every single-sided material shows red where its back faces the camera: what three.js would cull"""
    for m in bpy.data.materials:
        if not m.use_nodes or not m.use_backface_culling or m.name.startswith(('backdrop', 'tm')):
            continue
        nt = m.node_tree; out = nt.nodes.get('Material Output')
        if out is None or not out.inputs[0].links:
            continue
        src = out.inputs[0].links[0].from_socket
        g = nt.nodes.new('ShaderNodeNewGeometry'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, 0, 1)
        e.inputs[1].default_value = 3.0
        mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(g.outputs['Backfacing'], mx.inputs[0])
        nt.links.new(src, mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    sc = bpy.context.scene; sc.cycles.samples = 16; sc.render.resolution_x = 640; sc.render.resolution_y = 360
    global VIEWS
    VIEWS = {k: v for k, v in VIEWS.items() if k in ('door', 'q', 'front', 'back')}
    for sb in shops:
        render_views(sb, outdir, '_bf')


def lm_preview(shops, outdir):
    """render the game's look: unlit albedo x (lightmap x 2) on the lightmapped materials, the lit ones glowing,
    no lights: a check of the baked lightmaps and of UV1"""
    sc = bpy.context.scene; saved = []
    for o in bpy.data.objects:
        if o.type == 'LIGHT':
            saved.append((o, o.hide_render)); o.hide_render = True
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.0
    sc.cycles.samples = 24; sc.cycles.max_bounces = 0
    vt = sc.view_settings.view_transform; sc.view_settings.view_transform = 'Standard'
    for sb in shops:
        ob = sb.objs.get('room'); lmimg = bpy.data.images.load(os.path.join(OUT, 'dz3', 'lm_%d.jpg' % sb.n))
        lmimg.colorspace_settings.name = 'sRGB'
        orig = list(ob.data.materials)
        for i, m in enumerate(orig):
            m2 = m.copy(); nt = m2.node_tree; N = nt.nodes; L = nt.links
            bsdf = N['Principled BSDF']; src = bsdf.inputs['Base Color'].links[0].from_socket
            uvn = N.new('ShaderNodeUVMap'); uvn.uv_map = 'UVMap_LM'
            t = N.new('ShaderNodeTexImage'); t.image = lmimg; L.new(uvn.outputs[0], t.inputs[0])
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
            L.new(src, mx.inputs[6]); L.new(t.outputs[0], mx.inputs[7])
            em = N.new('ShaderNodeEmission'); L.new(mx.outputs[2], em.inputs[0]); em.inputs[1].default_value = 2.0
            L.new(em.outputs[0], N['Material Output'].inputs[0])
            ob.data.materials[i] = m2
        render_views(sb, outdir, '_lm')
        for i, m in enumerate(orig):
            ob.data.materials[i] = m
    for o, h in saved:
        o.hide_render = h
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.35; sc.view_settings.view_transform = vt


# ================================================================ export
def export(root, path):
    obs = [root] + list(root.children_recursive)
    for o in bpy.context.view_layer.objects:
        o.select_set(o in obs)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
                              export_texcoords=True, export_normals=True, export_materials='EXPORT', export_image_format='AUTO',
                              export_lights=False, export_cameras=False, export_extras=False, export_draco_mesh_compression_enable=False,
                              export_tangents=False, export_animations=False, export_skins=False, export_morph=False)
    log('glb', path, '%.2f MB' % (os.path.getsize(path) / 1e6))


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def shop_record(sb):
    P = sb.P; n = sb.n
    rect = [[round(c, 3) for c in P.xz(*q)] for q in P.room]
    lm_mats = [m.name for k, m in sorted(sb.mats.items()) if MATDEF[n][k][1]['lm']]
    return dict(n=n, kind=SHOPDEF[n]['kind'], name_he=SHOPDEF[n]['he'], name_en=SHOPDEF[n]['en'],
                lm='assets/dz3/lm_%d.jpg' % n, mats=lm_mats,
                rect=rect, door=dict(a=[round(c, 3) for c in sb.door[0]], b=[round(c, 3) for c in sb.door[1]]),
                inside=[round(c, 3) for c in P.xz(0.0, 1.0)], y=LEV0, h=round(CZ, 3),
                solids=sb.solids, walls=sb.walls, spots=sb.spots)


FITOUT = {14: (cafe_mats, cafe), 19: (clothes_mats, clothes), 20: (phones_mats, phones)}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fetch_textures(); gen_items()
    root = bpy.data.objects.new('DZ_SHOPS3', None); bpy.context.scene.collection.objects.link(root)
    shops = []
    for n in ONLY:
        if n not in FITOUT:
            continue
        log('shop', n)
        sb = ShopBuild(n); FITOUT[n][0](); FITOUT[n][1](sb)
        build_shop_objects(sb, root); sb.lightobs = make_lights(sb)
        shops.append(sb)
        log('  tris', {g: tris(o) for g, o in sb.objs.items()})
    setup_render(R_SAMPLES)
    if '--backcheck' in ARGS:
        back_check(shops, RENDERS); return
    if RENDERS:
        for sb in shops:
            backdrop(sb)
        for sb in shops:
            render_views(sb, RENDERS)
        for o in [o for o in bpy.data.objects if o.name.startswith('BACKDROP')]:
            bpy.data.objects.remove(o)
    os.makedirs(os.path.join(OUT, 'dz3'), exist_ok=True)
    if not NOBAKE:
        for sb in shops:
            bake_lightmap(sb, os.path.join(OUT, 'dz3', 'lm_%d.jpg' % sb.n))
    if RENDERS and '--lmpreview' in ARGS:          # (with --nobake: the lightmaps already in city/assets/dz3)
        for sb in shops:
            backdrop(sb)
        lm_preview(shops, RENDERS)
        for o in [o for o in bpy.data.objects if o.name.startswith('BACKDROP')]:
            bpy.data.objects.remove(o)
    if '--lmonly' in ARGS:
        return
    export(root, os.path.join(OUT, 'dz_shops3.glb'))
    rec = dict(note='Three detailed shops for Dizengoff Center (blender/make_dz_shops3.py). Hide SHOPIN_n of the same n.',
               shops=[shop_record(sb) for sb in shops])
    open(os.path.join(OUT, 'tlv', 'dz_shops3.json.txt'), 'w').write(json.dumps(rec, ensure_ascii=False, separators=(',', ':')))
    rep = {}
    for sb in shops:
        rep['S3_%d' % sb.n] = {g: dict(tris=tris(o), size=[round(x, 2) for x in o.dimensions]) for g, o in sb.objs.items()}
        rep['S3_%d' % sb.n]['total_tris'] = sum(tris(o) for o in sb.objs.values())
    rep['total_tris'] = sum(v['total_tris'] for v in rep.values() if isinstance(v, dict))
    rep['glb_mb'] = round(os.path.getsize(os.path.join(OUT, 'dz_shops3.glb')) / 1e6, 2)
    json.dump(rep, open(os.path.join(OUT, 'dz_shops3_report.json'), 'w'), indent=1)
    log('report', json.dumps(rep))
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == '__main__':
    main()

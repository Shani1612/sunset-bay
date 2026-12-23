#!/usr/bin/env python3
"""Six street shops on Dizengoff Street, Tel Aviv, by the method of make_dz_shops3.py: CC0 textures (Poly Haven), a
Cycles lightmap per shop, PBR materials with their own normal and roughness maps, collision outlines from the
furniture's real shapes, and spots for the people (the seller, the queue, the seats).

Each shop sits in the ground floor of a real OSM building: its glass front on the building's street wall, a sign
board (and an awning) over it, a direct entrance from the sidewalk, things out on the sidewalk in front.
  1 (101) a kiosk          2 (102) a juice bar      3 (103) falafel and shawarma
  4 (104) a bakery         5 (105) bikes and e-scooters   6 (106) a florist
and four more in other parts of the city: 107 a barber, 108 a grocery, 109 ice cream, 110 second-hand books

  tools/test/bvenv/bin/python blender/make_street_shops.py [--only 101,102] [--nobake] [--quick] [--renders DIR]
Out: city/assets/st/st_<n>.glb, city/assets/st/lm_<n>.jpg, city/assets/tlv/street_shops.json.txt
The helpers (textures, parts, materials, the bake) are make_dz_shops3.py's, imported."""
import os, sys, math, json, time, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image
import bpy
from mathutils import Vector, Matrix
import make_dz_shops3 as S
from make_dz_shops3 import (log, sub, add, mul, dot, nrm, lerp, pip, Part, p_box, p_rbox, p_cyl, p_lathe, p_tube, round_path,
                            p_prism, p_grid, p_ell, text_part, M_at, Acc, tri_uv, fit_uv, ShopBuild, mdef, quad, heb, WM, wall_u,
                            loft, limb, leaf_part, plant, chair, downlight, led_strip, pendant, cup, takeaway_stack, frame_print,
                            vnoise, hexc, lin, height_to_normal, img_save, img_pixels, img_load, glyph_bars, render_text_tex,
                            mesh_from_acc, apply_bevel, join, lm_uvs, tris, Euler_to_mat, denoise, export, MATDEF, TEXSRC, GEN)

ARGS = S.ARGS
arg = S.arg
OUT = os.path.join(S.ROOT, 'city', 'assets', 'st')
RENDERS = S.RENDERS
NOBAKE = S.NOBAKE
ONLY = [int(x) for x in arg('--only', '101,102,103,104,105,106,107,108,109,110,111,112,113,114,115,116,117,118').split(',')]
FONTS = os.path.join(os.path.expanduser('~'), '.cache', 'sunset-bay', 'fonts')
F_HAND = os.path.join(FONTS, 'amatic.ttf')        # (Amatic SC: a hand-lettered face with Hebrew; OFL)
F_SIGN = os.path.join(FONTS, 'rubik.ttf')         # (Rubik Bold; OFL)
F_DISP = os.path.join(FONTS, 'secular.ttf')       # (Secular One; OFL)
for _f in (F_HAND, F_SIGN, F_DISP):
    if not os.path.exists(_f):
        log('missing font', _f, '(fetch it from fonts.gstatic.com into', FONTS, ')'); F_HAND = F_SIGN = F_DISP = S.FONT_B

FZ, CZ = S.FZ, S.CZ
S.LEV0 = LEV0 = 0.15          # (the sidewalk's height in the game: the shops' floors meet it with no step)
V0 = 0.14                     # (the room's front, behind the building's wall line (v = 0); the glass at V0 + 0.04)

# the sites: the street wall's point o (game x, z), f into the building, the room W wide and D deep; host: the OSM way
SITES = {
    107: dict(kind='barber', he='מספרת הסלסול', o=(-226.1, 897.55), f=(0.2676, -0.9635), W=6.0, D=8.0, host='w149963790', side=4.84),
    108: dict(kind='grocery', he='המכולת בפינה', o=(-196.4, -725.75), f=(-0.9241, -0.3820), W=6.5, D=8.0, host='w149218278', side=4.77),
    109: dict(kind='icecream', he='גלידת הגל', o=(-864.4, 542.3), f=(0.9500, 0.3122), W=6.0, D=7.5, host='w149751519', side=7.63),
    110: dict(kind='books', he='ספרים יד שנייה', o=(-632.5, 511.0), f=(0.3569, -0.9342), W=6.5, D=8.0, host='w149745451', side=6.11),
    101: dict(kind='kiosk', he='פיצוציית הכוכב', o=(36.65, 59.35), f=(0.9691, -0.2466), W=6.0, D=7.0, host='w149273934', side=4.05),
    102: dict(kind='juice', he='בר מיצים נענע', o=(32.55, 37.2), f=(0.9765, -0.2154), W=6.0, D=7.0, host='w495912832', side=5.55),
    103: dict(kind='falafel', he='פלאפל שמש', o=(36.9, 150.89), f=(-0.9434, 0.3316), W=6.5, D=8.0, host='w149523875', side=4.55),
    104: dict(kind='bakery', he='מאפיית הבוקר', o=(43.1, 80.05), f=(0.9366, -0.3503), W=6.0, D=8.0, host='w149273913', side=5.55),
    105: dict(kind='bikes', he='גלגלים', o=(41.52, 164.04), f=(-0.9434, 0.3316), W=6.5, D=8.0, host='w149523875', side=3.55),
    106: dict(kind='flowers', he='פרחי השקמה', o=(26.05, 116.5), f=(-0.9064, 0.4223), W=6.0, D=7.0, host='w1132220454', side=5.55),
}
import street_shops_18
FRAME, WARM, GAIN = {}, {}, {}
street_shops_18.sites(SITES, FRAME, WARM, GAIN)      # (111-118: patterns the game copies, with no shop of their own in the street)
for _n in SITES:
    MATDEF[_n] = {}
S.SHOPDEF.update({n: dict(kind=d['kind'], he=d['he'], en='') for n, d in SITES.items()})


class StreetPlace:
    """a shop's frame on a street wall: local (u, v, z) <-> game (x, y, z) <-> Blender; u to the right as one faces
    into the shop, v into it (0 on the building's wall line), z up from the sidewalk"""
    def __init__(self, n):
        d = SITES[n]; self.n = n; self.d = d
        f = nrm(d['f']); self.f = f; self.r = (-f[1], f[0]); self.o = d['o']
        W, D = d['W'], d['D']; self.W, self.D = W, D
        self.room = [(-W / 2, V0), (W / 2, V0), (W / 2, D), (-W / 2, D)]
        self.band = None
        r, o = self.r, self.o
        self.M = Matrix(((r[0], f[0], 0, o[0]), (-r[1], -f[1], 0, -o[1]), (0, 0, 1, LEV0), (0, 0, 0, 1)))

    def uv(self, q):
        d = sub(q, self.o); return (dot(d, self.r), dot(d, self.f))

    def xz(self, u, v):
        return (self.o[0] + self.r[0] * u + self.f[0] * v, self.o[1] + self.r[1] * u + self.f[1] * v)

    def halfw(self, v):
        return (-self.W / 2, self.W / 2)


S.Place = StreetPlace


# ================================================================ textures: Poly Haven sets (CC0), and made ones
TEXSRC.update({
    'terrazzo': ('ph', 'terrazzo_tiles', '1k', 1.0),
    'stucco': ('ph', 'white_stucco', '1k', 2.0),
    'plaster2': ('ph', 'painted_plaster_wall', '1k', 2.0),
    'roughpl': ('ph', 'white_rough_plaster', '1k', 2.0),
    'sqtiles': ('ph', 'square_tiles_02', '1k', 1.0),
    'wtiles': ('ph', 'square_tiled_wall', '1k', 1.0),
    'antiskid': ('ph', 'anti_skid_tiles', '1k', 1.8),
    'terracotta': ('ph', 'terracotta_floor_tiles', '1k', 2.0),
    'brick': ('ph', 'brick_wall_02', '1k', 2.0),
    'plywood': ('ph', 'plywood', '1k', 1.2),
    'woodt': ('ph', 'wood_table_worn', '1k', 1.5),
    'concfl': ('ph', 'concrete_floor_worn_001', '1k', 2.0),
    'stonet': ('ph', 'stone_tiles_02', '1k', 2.0),
    'shutter': ('ph', 'painted_metal_shutter', '1k', 1.5),
    'facade': ('ph', 'concrete_tile_facade', '1k', 2.0),
    'pavers': ('ph', 'concrete_tiles', '1k', 1.85),
    'mplate': ('ph', 'metal_plate', '1k', 1.0),
})
S.TEXSIZE.update({k: v[3] for k, v in TEXSRC.items()})


def stripes_tex(key, cols, w_px=96, N=1024, base='linen'):
    """an awning's canvas: Poly Haven's rough linen dyed in stripes (cols, sRGB hex), the weave kept"""
    if key in GEN:
        return
    col_l = img_pixels(img_load(os.path.join(S.CACHE, '%s_col.jpg' % base), True))[..., :3]
    h, w = col_l.shape[:2]; lum = col_l.mean(-1, keepdims=True); lum = lum / max(1e-3, float(lum.mean()))
    xs = (np.arange(w) // w_px) % len(cols)
    C = np.stack([hexc(cols[i]) for i in xs])[None, :, :]
    out = np.clip(C * (0.82 + 0.18 * lum), 0, 1)
    p = os.path.join(S.TMP, '%s_col.jpg' % key); img_save(out, p, True, 88)
    GEN[key] = (p, os.path.join(S.CACHE, '%s_nor.jpg' % base), os.path.join(S.CACHE, '%s_arm.jpg' % base))


def gen_pegboard():
    """a pegboard: hardboard brown, holes every 25 mm (one 256 px tile = 0.4 m)"""
    if 'pegboard' in GEN:
        return
    N = 512; y, x = np.mgrid[0:N, 0:N]; s = N / 16
    d = np.hypot((x % s) - s / 2, (y % s) - s / 2); hole = d < s * 0.16
    col = np.zeros((N, N, 3), np.float32) + hexc('#c49a6c') * (0.94 + 0.08 * vnoise(N, N, 24, 24, 3)[..., None])
    col[hole] = hexc('#2a1d12')
    arm = np.ones((N, N, 3), np.float32); arm[..., 1] = 0.7; arm[..., 2] = 0
    ps = [os.path.join(S.TMP, 'peg_%s.jpg' % m) for m in ('col', 'nor', 'arm')]
    img_save(col, ps[0], True); img_save(height_to_normal(-hole.astype(np.float32) * 2, 1.0), ps[1], False); img_save(arm, ps[2], False)
    GEN['pegboard'] = tuple(ps)


def gen_cement(key, pal, kind=0, size=0.8, seed=1):
    """painted cement tiles (20 cm), as in Tel Aviv's old flats and shops: a motif in four colours that joins across tiles,
    worn and faded, chipped edges, thin dark joints. 4 x 4 tiles a texture (0.8 m)"""
    if key in GEN:
        return
    from PIL import Image
    N = 1024; T = N // 4; rg = np.random.default_rng(seed); y, x = np.mgrid[0:T, 0:T] / (T - 1) * 2 - 1; ax, ay = np.abs(x), np.abs(y); r = np.hypot(x, y); a = np.arctan2(y, x); q = np.hypot(1 - ax, 1 - ay)
    C = [hexc(c) for c in pal]; t = np.zeros((T, T, 3), np.float32) + C[0]
    def put(m, c): t[m] = C[c]
    if kind == 0:        # an eight-petalled flower, quarter circles in the corners
        put(q < 0.62, 1); put(q < 0.50, 0); put(q < 0.40, 2); put(q < 0.16, 3); put(r < 0.66 * (0.62 + 0.38 * np.abs(np.cos(4 * a))), 3); put(r < 0.56 * (0.58 + 0.42 * np.abs(np.cos(4 * a))), 1); put(r < 0.20, 2); put(r < 0.09, 0)
    elif kind == 1:      # a star of lozenges and a band round the tile
        put(np.maximum(ax, ay) > 0.84, 1); put(ax + ay < 0.80, 2); put(np.maximum(ax, ay) < 0.42, 1); put(ax + ay < 0.42, 3); put((ax + ay > 1.42) & (np.maximum(ax, ay) < 0.84), 3)
    elif kind == 2:      # interlaced circles
        put(np.abs(q - 1.0) < 0.10, 1); put(np.abs(r - 0.62) < 0.05, 2); put(q < 0.30, 3); put(r < 0.30, 2); put(r < 0.17 * (1 + 0.5 * np.cos(4 * a)), 0)
    else:                # plain tiles in two colours, set as a chequerboard
        pass
    col = np.zeros((N, N, 3), np.float32); hgt = np.zeros((N, N), np.float32); ro = np.zeros((N, N), np.float32)
    for i in range(4):
        for j in range(4):
            b = t if kind < 3 else np.zeros((T, T, 3), np.float32) + C[(i + j) % 2]
            k = np.rot90(b, int(rg.integers(0, 4))) if kind < 3 else b
            col[i * T:(i + 1) * T, j * T:(j + 1) * T] = k * (0.93 + 0.12 * rg.random()); ro[i * T:(i + 1) * T, j * T:(j + 1) * T] = 0.03 * rg.random()
    Y, X = np.mgrid[0:N, 0:N]; e = np.minimum(np.minimum(X % T, T - 1 - X % T), np.minimum(Y % T, T - 1 - Y % T)); n1 = vnoise(N, N, 9, 9, seed); n2 = vnoise(N, N, 70, 70, seed + 1); n3 = vnoise(N, N, 260, 260, seed + 2)
    wear = np.clip((n1 * 0.7 + n2 * 0.5 - 0.62) * 2.2, 0, 1)[..., None]; g = col.mean(-1, keepdims=True); col = col * (1 - 0.45 * wear) + (g * 0.5 + 0.38) * 0.45 * wear
    col *= (0.92 + 0.10 * n3 + 0.05 * n2)[..., None]; j_ = np.clip((2.6 + 2.2 * (n2 > 0.72) - e) / 1.6, 0, 1)[..., None]; col = col * (1 - j_) + np.array([0.27, 0.25, 0.22]) * j_
    arm = np.ones((N, N, 3), np.float32); arm[..., 1] = np.clip(0.40 + ro + 0.22 * n1 + 0.10 * n3 + 0.3 * j_[..., 0], 0, 1); arm[..., 2] = 0
    ps = [os.path.join(S.TMP, key + '_%s.jpg' % m) for m in ('col', 'nor', 'arm')]; img_save(np.clip(col, 0, 1), ps[0], True, 88); img_save(height_to_normal(-j_[..., 0] * 1.5 + n3 * 0.15, 1.0), ps[1], False); img_save(arm, ps[2], False)
    GEN[key] = tuple(ps); S.TEXSIZE[key] = size


# ================================================================ the small-items atlas: 16 x 16 cells of 128 px
# (make_dz_shops3's items, then the street shops' own: fruit, food, packets, flowers, crates, tags)
NEW_ITEMS = [
    # fruit and vegetables
    ('orange', '#f08a1c', 0.45, 0), ('mandarin', '#f59a2a', 0.45, 0), ('grapefruit', '#f0a060', 0.45, 0), ('apple_red', '#a81e28', 0.3, 0),
    ('apple_green', '#94c03e', 0.3, 0), ('pomegranate', '#93192a', 0.35, 0), ('banana', '#ecd04a', 0.5, 0), ('mango', '#efae3a', 0.35, 0),
    ('kiwi', '#7a5a32', 0.9, 0), ('carrot', '#e8731e', 0.5, 0), ('beet', '#5e1230', 0.55, 0), ('pineapple', '#b98a2e', 0.6, 0),
    ('melon', '#d8d38a', 0.5, 0), ('watermelon', '#3c7a2e', 0.35, 0), ('grape_green', '#a8c25a', 0.3, 0), ('grape_red', '#5a2140', 0.3, 0),
    ('lime', '#5f9e2f', 0.4, 0), ('ginger', '#c9a26a', 0.8, 0), ('mint', '#3f8a3a', 0.6, 0), ('celery', '#9cc36a', 0.5, 0),
    ('avocado', '#3d4f22', 0.6, 0), ('tomato', '#d23a2a', 0.3, 0), ('cucumber', '#4f7f32', 0.4, 0), ('onion', '#e2cfe0', 0.5, 0),
    ('cabbage_red', '#7a2a5a', 0.5, 0), ('cabbage', '#c8d890', 0.5, 0), ('pickle', '#8a9a3a', 0.4, 0), ('parsley', '#2f7a2a', 0.7, 0),
    ('eggplant', '#3a2238', 0.25, 0), ('juice_orange', '#f39a1e', 0.15, 0), ('juice_green', '#7fb53a', 0.15, 0), ('juice_red', '#b01e3a', 0.15, 0),
    ('juice_carrot', '#f07a20', 0.15, 0),
    # falafel and shawarma
    ('pita', '#e2c08a', 0.8, 0), ('pita_dark', '#c79a5e', 0.8, 0), ('falafel', '#5a3416', 0.85, 0), ('shawarma', '#9a5a2a', 0.5, 0),
    ('tahini', '#e6d8b4', 0.35, 0), ('hummus', '#d8bf88', 0.4, 0), ('fries', '#e8c05a', 0.6, 0), ('amba', '#e0a020', 0.3, 0),
    ('schug', '#4a6a1e', 0.5, 0), ('oil', '#a87a1e', 0.08, 0), ('stainless', '#cfd2d4', 0.25, 1),
    # bakery
    ('bureka', '#d9a24e', 0.55, 0), ('bureka_seed', '#d09848', 0.6, 0), ('rugelach', '#a8642e', 0.5, 0), ('challah', '#a8561e', 0.25, 0),
    ('bread', '#b8803e', 0.7, 0), ('bread_dark', '#6e4220', 0.75, 0), ('flour', '#ede6d8', 0.95, 0), ('cake_choc', '#3a2014', 0.4, 0),
    ('cheesecake', '#f0e2c0', 0.6, 0), ('cookie', '#c89050', 0.7, 0), ('tray', '#2a2a2a', 0.4, 0.6), ('parchment', '#efe5cf', 0.9, 0),
    ('sack', '#d8c8a8', 0.95, 0),
    # kiosk
    ('snack0', '#e63946', 0.3, 0.5), ('snack1', '#1d70b7', 0.3, 0.5), ('snack2', '#f4b400', 0.3, 0.5), ('snack3', '#2a9d8f', 0.3, 0.5),
    ('snack4', '#8e44ad', 0.3, 0.5), ('snack5', '#ff7f11', 0.3, 0.5), ('snack6', '#151515', 0.3, 0.5), ('snack7', '#27ae60', 0.3, 0.5),
    ('can0', '#d62828', 0.25, 0.8), ('can1', '#1d4ed8', 0.25, 0.8), ('can2', '#f5f5f5', 0.25, 0.8), ('can3', '#16a34a', 0.25, 0.8),
    ('can4', '#facc15', 0.25, 0.8), ('can5', '#111111', 0.25, 0.8), ('can6', '#f97316', 0.25, 0.8), ('can7', '#7c3aed', 0.25, 0.8),
    ('bottle_water', '#cfe8f2', 0.08, 0), ('bottle_cola', '#3a1a10', 0.1, 0), ('bottle_orange', '#f59a1e', 0.1, 0), ('bottle_green', '#2f7d3a', 0.1, 0),
    ('candy0', '#ff5ca8', 0.3, 0), ('candy1', '#ffd23f', 0.3, 0), ('candy2', '#3ec1d3', 0.3, 0), ('candy3', '#ff8c42', 0.3, 0),
    ('news0', '#e8e4da', 0.9, 0), ('news1', '#e4e0d4', 0.9, 0), ('lighter', '#e23b3b', 0.3, 0),
    # bikes
    ('tire', '#1c1c1c', 0.85, 0), ('chain', '#555555', 0.4, 0.9), ('frame_red', '#c0272d', 0.3, 0.3), ('frame_teal', '#1f8a8a', 0.3, 0.3),
    ('frame_yellow', '#f2c230', 0.3, 0.3), ('frame_black', '#1a1a1a', 0.35, 0.3), ('frame_white', '#eeeeee', 0.3, 0.2), ('frame_blue', '#2456a8', 0.3, 0.3),
    ('saddle', '#222222', 0.6, 0), ('grip', '#303030', 0.8, 0), ('tool_red', '#b8282a', 0.4, 0), ('tool_blue', '#2a5ab8', 0.4, 0),
    ('cardboard', '#b8915e', 0.9, 0), ('alu', '#c4c8cc', 0.3, 1),
    # flowers and plants
    ('petal_red', '#c81d3a', 0.5, 0), ('petal_pink', '#f08aa8', 0.5, 0), ('petal_white', '#f4f1ea', 0.5, 0), ('petal_yellow', '#f5c518', 0.5, 0),
    ('petal_purple', '#7a3aa8', 0.5, 0), ('petal_orange', '#f07a2a', 0.5, 0), ('petal_blue', '#3a6ad8', 0.5, 0), ('sunflower_c', '#4a2a10', 0.8, 0),
    ('stem', '#4f7a2e', 0.5, 0), ('foliage', '#2e5a26', 0.5, 0), ('eucalyptus', '#7a9a8a', 0.6, 0), ('zinc', '#a8adb0', 0.4, 0.8),
    ('ribbon', '#c8102e', 0.3, 0), ('pot_green', '#3a5a3a', 0.5, 0), ('fern', '#3e7a32', 0.5, 0), ('succulent', '#7a9a6a', 0.5, 0),
    ('cactus', '#4a7a4a', 0.5, 0), ('wrap_pink', '#f6c9d6', 0.6, 0),
    # crates, baskets, signs
    ('crate_wood', '#b8915e', 0.8, 0), ('crate_red', '#c0302a', 0.45, 0), ('crate_green', '#2e7a3a', 0.45, 0), ('crate_blue', '#2a5aa8', 0.45, 0),
    ('crate_yellow', '#e8b81e', 0.45, 0), ('basket', '#a87a40', 0.8, 0), ('jute', '#a8875a', 0.95, 0), ('tagw', '#f6f4ee', 0.8, 0),
    ('tagy', '#ffe14a', 0.8, 0), ('chalk', '#1e2a22', 0.95, 0), ('plastic_red', '#c62828', 0.4, 0), ('chair_white', '#f2f2f0', 0.4, 0),
    ('plastic_green', '#2e7d32', 0.4, 0), ('foil', '#d8d8d8', 0.25, 1), ('neon_back', '#101012', 0.5, 0),
]
SNACK = ['#e63946', '#1d70b7', '#f4b400', '#2a9d8f', '#8e44ad', '#ff7f11', '#151515', '#27ae60']


GOODS1 = ('lotto', 'scratch', 'sackf', 'ticketroll', 'calendar', 'licence', 'kosher', 'exitsign')


def make_items_tex2():
    """the atlas (2048 px, 16 x 16 cells of 128): plain colours with a little noise, and patterns by name"""
    N = 2048; c = 16; s = N // c
    col = np.zeros((N, N, 3), np.float32); arm = np.ones((N, N, 3), np.float32); arm[..., 2] = 0
    hgt = np.zeros((N, N), np.float32)
    Y, X = np.mgrid[0:s, 0:s] / s
    for i, (k, hx, ro, me) in enumerate(S.ITEMS):
        cx, cy = i % c, i // c; y0, x0 = cy * s, cx * s
        base = hexc(hx); n1 = vnoise(s, s, 8, 8, i) - 0.5; n2 = vnoise(s, s, 32, 32, 100 + i) - 0.5
        tile = base[None, None] * (1 + 0.06 * n1[..., None] + 0.04 * n2[..., None])
        hh = n2 * 0.3; rr = np.random.default_rng(i)
        light = np.clip(base * 1.3 + 0.12, 0, 1)
        if k.startswith('pack'):
            tile[:] = base; tile[10:40, 10:118] = light
            glyph_bars(tile, 16, 16, 90, 18, hexc('#ffffff') if k != 'pack2' else hexc('#222222'), i, 2)
            tile[48:118, 22:106] = hexc('#dfe6ea'); tile[56:110, 30:98] = hexc('#3c3f44') * (0.8 + 0.3 * (i % 3))
        elif k.startswith('print'):
            for q in range(3):
                r_ = np.random.default_rng(i * 7 + q); cc = hexc(['#c0563a', '#2f5d6a', '#e3b04b', '#5a7d4c', '#1f2d3d'][int(r_.integers(0, 5))])
                tile[((X - r_.random()) ** 2 + (Y - r_.random()) ** 2) < (0.08 + 0.12 * r_.random())] = cc
            tile[:6] = tile[-6:] = tile[:, :6] = tile[:, -6:] = hexc('#f4f1ea')
        elif k.startswith('bag') and len(k) == 4:
            tile[40:96, 20:108] = hexc('#f3efe6') if k != 'bag2' else hexc('#5a3a26')
            glyph_bars(tile, 28, 52, 72, 30, hexc('#3a2a20') if k != 'bag2' else hexc('#f3efe6'), i, 2)
        elif k in ('leaf', 'leaf_dark', 'fern', 'foliage', 'eucalyptus'):
            vein = np.exp(-((X - 0.5) / 0.012) ** 2) + 0.5 * np.exp(-(((X - 0.5) - 0.6 * (Y % 0.18 - 0.09)) / 0.01) ** 2) * (np.abs(X - 0.5) > 0.02)
            tile = tile * (1 + 0.25 * np.clip(vein, 0, 1))[..., None]; hh = hh - 0.6 * np.clip(vein, 0, 1)
        elif k.startswith('snack'):        # (a foil packet: a band, made-up writing, a picture window, a burst)
            tile[:] = base * (1 + 0.1 * n1[..., None]); tile[14:44, 8:120] = light
            glyph_bars(tile, 14, 20, 100, 18, hexc('#ffffff') if k != 'snack2' else hexc('#202020'), i, 2)
            cxp, cyp = 64, 86; m = (X * s - cxp) ** 2 + (Y * s - cyp) ** 2 < 26 ** 2
            tile[m] = hexc(['#f0c060', '#d07a30', '#f2e2a0', '#8a4a20'][i % 4])
            tile[100:118, 84:120] = hexc('#ffe14a'); hh = hh + 0.4 * vnoise(s, s, 6, 3, i)
        elif k.startswith('can'):          # (a can's wrap: two bands and writing)
            tile[:] = base; tile[30:44] = light; tile[84:96] = 1 - base * 0.6
            glyph_bars(tile, 10, 52, 108, 22, hexc('#ffffff') if k not in ('can2', 'can4') else hexc('#1a1a1a'), i, 1)
        elif k.startswith('tag'):          # (a price tag: a hand-written number in red or black)
            tile[:] = base; glyph_bars(tile, 18, 40, 92, 50, hexc('#c01818') if k == 'tagw' else hexc('#202020'), i, 1)
        elif k.startswith('news'):
            tile[:] = base; tile[8:30, 8:120] = hexc('#1a1a1a') * 0.9 + base * 0.1
            for r0 in range(36, 120, 10):
                glyph_bars(tile, 8, r0, 112, 6, hexc('#4a4a4a'), i * 13 + r0, 1)
            tile[40:80, 70:118] = hexc('#8a9aa8')
        elif k == 'crate_wood':            # (slats: dark gaps every 25 px, the grain along u)
            tile = tile * (0.9 + 0.2 * vnoise(s, s, 64, 4, 9)[..., None]); tile[(np.arange(s) % 32 < 3)] *= 0.35
        elif k in ('basket', 'jute'):      # (a weave)
            w = (np.sin(X * 60) * np.sin(Y * 60)); tile = tile * (0.85 + 0.25 * w[..., None]); hh = hh + 0.5 * w
        elif k == 'shawarma':              # (layers of meat, darker crusts, a few charred streaks)
            ly = np.sin(Y * 90 + 2 * vnoise(s, s, 6, 6, 4)) * 0.5 + 0.5
            tile = base[None, None] * (0.6 + 0.7 * ly[..., None]); tile = tile * (0.8 + 0.3 * vnoise(s, s, 40, 8, 5)[..., None])
            tile[vnoise(s, s, 30, 6, 8) > 0.78] *= 0.45; hh = hh + 0.8 * ly
        elif k in ('bureka', 'bureka_seed', 'croissant'):     # (flaky layers, browner at the edges, sesame)
            fl = vnoise(s, s, 50, 6, 11); tile = tile * (0.75 + 0.45 * fl[..., None]); hh = hh + fl
            if k == 'bureka_seed':
                for _ in range(90):
                    yy, xx = rr.integers(2, s - 4, 2); tile[yy:yy + 3, xx:xx + 2] = hexc('#f4e8c8')
        elif k == 'rugelach':              # (a chocolate swirl)
            sw = (np.sin((X + Y) * 26) > 0.35); tile[sw] = hexc('#3a1e10'); hh = hh + 0.5 * sw
        elif k == 'challah':
            tile = tile * (0.8 + 0.35 * vnoise(s, s, 6, 6, 12)[..., None])
        elif k in ('falafel', 'kiwi'):     # (a rough crumb)
            g = vnoise(s, s, 60, 60, 13); tile = tile * (0.7 + 0.6 * g[..., None]); hh = hh + 1.5 * g
        elif k in ('orange', 'mandarin', 'grapefruit', 'lime'):     # (the peel's pores)
            g = vnoise(s, s, 90, 90, 14); tile = tile * (0.93 + 0.12 * g[..., None]); hh = hh - 0.8 * (g > 0.7)
        elif k == 'watermelon':
            st = np.sin(X * 40 + 3 * vnoise(s, s, 4, 4, 15)) > 0.2; tile[st] = hexc('#1f4a1a')
        elif k == 'pineapple':
            d = (np.abs(((X + Y) * 10) % 1 - 0.5) < 0.06) | (np.abs(((X - Y) * 10) % 1 - 0.5) < 0.06); tile[d] *= 0.45; hh = hh - 0.6 * d
        elif k == 'tire':
            tr = (np.abs((Y * 24) % 1 - 0.5) < 0.18) & (np.abs(X - 0.5) < 0.3); tile[tr] *= 0.5; hh = hh - 0.8 * tr
        elif k == 'chalk':
            tile = tile * (1 + 0.25 * vnoise(s, s, 10, 10, 16)[..., None])
        col[y0:y0 + s, x0:x0 + s] = np.clip(tile, 0, 1)
        arm[y0:y0 + s, x0:x0 + s, 1] = np.clip(ro * (1 + 0.15 * n1), 0.03, 1); arm[y0:y0 + s, x0:x0 + s, 2] = me
        hgt[y0:y0 + s, x0:x0 + s] = hh
    # (the colour at 256 px a cell: the printed goods are drawn at that size, the rest is enlarged)
    big = np.asarray(Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).resize((N * 2, N * 2), Image.BICUBIC)).copy()
    for i, (k, hx, ro, me) in enumerate(S.ITEMS):
        im = goods.draw(k, hx) if k[-1:].isdigit() or k in GOODS1 else None
        if im is not None:
            y0, x0 = i // c * 256, i % c * 256; big[y0:y0 + 256, x0:x0 + 256] = np.asarray(im.convert('RGB'))
    return big.astype(np.float32) / 255, arm, height_to_normal(hgt, 2.0)


import goods
goods.PATH.update(h=F_HAND, b=F_SIGN, d=F_DISP)
NEW_ITEMS += goods.CELLS
S.ITEMS = list(S.ITEMS) + [it for it in NEW_ITEMS if it[0] not in {k for k, *_r in S.ITEMS}]
S.CELL = {k: i for i, (k, *_r) in enumerate(S.ITEMS)}
S.NCELL = 16
S.make_items_tex = make_items_tex2
assert len(S.ITEMS) <= 256, len(S.ITEMS)


# ================================================================ the frame: glass front, header, sign, awning
def st_shell(sb, floor, wall, ceil, skirting=None, wall_f=None, **kw):
    S.shell(sb, floor, wall, ceil, skirting=skirting, **kw)
    # (the header inside, over the glass: from the glass top to the ceiling)
    W = sb.P.W
    sb.add(wall_f or wall, quad((W / 2, V0, GT), (-W / 2, V0, GT), (-W / 2, V0, CZ), (W / 2, V0, CZ)))


GT = 2.62          # (the glass's top, local z; the sign board above it on the street side)


def st_front(sb, door_u, door_w, frame='frame', open_span=None, ledge='marble', glass='front'):
    """the glass front at v = V0 + 0.04: panes with mullions (at most 1.5 m apart), a doorway (door_u, door_w) with a
    transom, a steel threshold; open_span (u0, u1): a serving counter open to the sidewalk (a knee wall 1.0 high with a
    deep ledge, a rolled-up shutter's box over it) instead of glass. Collision: the panes and the knee wall"""
    W = sb.P.W; uL, uR = -W / 2, W / 2; gv = V0 + 0.04; d0, d1 = door_u - door_w / 2, door_u + door_w / 2
    zH = 2.25
    def post(u, z0, z1, w=0.05):
        sb.add(frame, p_box(w, 0.08, z1 - z0), M_at(u, gv, z0))
    def rail(ua, ub, z, h=0.06):
        sb.add(frame, p_box(ub - ua, 0.08, h), M_at((ua + ub) / 2, gv, z), grain=0)
    def wall(ua, ub, h):
        ring = [(ua, gv - 0.05), (ub, gv - 0.05), (ub, gv + 0.06), (ua, gv + 0.06)]
        sb.walls.append(dict(ring=[[round(c, 3) for c in sb.P.xz(*q)] for q in ring], y0=LEV0, h=round(h, 3)))
    segs = []
    for a, b in ((uL, d0), (d1, uR)):
        if b - a < 0.05:
            continue
        osp = next((q for q in (open_span if isinstance(open_span, list) else [open_span] if open_span else []) if q[0] < b and q[1] > a), None)
        if osp:
            o0, o1 = max(a, osp[0]), min(b, osp[1])
            if o0 - a > 0.05:
                segs.append((a, o0, 'g'))
            segs.append((o0, o1, 'o'))
            if b - o1 > 0.05:
                segs.append((o1, b, 'g'))
        else:
            segs.append((a, b, 'g'))
    for a, b, kind in segs:
        if kind == 'g':
            sb.add(glass, quad((a, gv, FZ + 0.1), (b, gv, FZ + 0.1), (b, gv, GT), (a, gv, GT)), uv='tri', scale=1.0)
            rail(a, b, FZ, 0.1)
            n = max(1, int(math.ceil((b - a) / 1.5)))
            for k in range(1, n):
                post(a + (b - a) * k / n, FZ, GT, 0.04)
            wall(a, b, CZ)
        else:            # (the open counter: a tiled knee wall, a stone ledge 0.45 deep standing out, the shutter box)
            sb.add('kneewall', p_box(b - a, 0.2, 0.98), M_at((a + b) / 2, gv - 0.02, FZ), grain=0)
            sb.add(ledge, p_box(b - a + 0.04, 0.5, 0.04), M_at((a + b) / 2, gv - 0.08, FZ + 0.98), grain=0)
            wall(a, b, 1.05)
    for u in sorted(set([uL + 0.025, uR - 0.025] + [x for a, b, _ in segs for x in (a, b)])):
        post(u, FZ, GT)
    sb.add(glass, quad((d0, gv, zH + 0.08), (d1, gv, zH + 0.08), (d1, gv, GT), (d0, gv, GT)), uv='tri', scale=1.0)
    rail(d0, d1, zH, 0.08); rail(uL, uR, GT - 0.06, 0.06)
    sb.add('steel', p_box(door_w, 0.16, 0.006, bottom=False), M_at(door_u, gv, FZ - 0.004), grain=0)
    sb.door = (sb.P.xz(d0, gv), sb.P.xz(d1, gv)); sb.door_u = door_u; sb.door_w = door_w


def st_facade(sb, sign_bg, sign_fg, font=None, neon=None, awning=None, awn_proj=1.25, extra_text=None):
    """outside: two stone-clad jambs (they hide the cut in the building's wall), the threshold slab over the strip of
    sidewalk to the wall, the sign board over the glass (raised letters), an optional awning on steel arms"""
    W = sb.P.W; P = sb.P
    for s_ in (-1, 1):
        sb.add('jamb_out', p_box(0.24, V0 + 0.18, CZ + 0.55), M_at(s_ * (W / 2 + 0.1), (V0 + 0.18) / 2 - 0.12, -0.15), grain=2)
    # (the step up to the shop: cast concrete, a stone nosing along its edge)
    sb.add('slab_out', p_box(W + 0.40, V0 + 1.06, 0.15 + FZ - 0.010), M_at(0, (V0 - 1.0) / 2 + 0.07, -0.15), grain=0)
    sb.add('nose_out', S.p_rbox(W + 0.46, 0.27, 0.035, 0.012, 2), M_at(0, -0.90, FZ - 0.006 - 0.035), grain=0, bevel=False)
    z0, z1 = GT, CZ + 0.5
    sb.add('board_out', p_box(W + 0.44, 0.1, z1 - z0), M_at(0, -0.05, z0), grain=0)
    sb.add('board_trim_out', p_box(W + 0.5, 0.14, 0.05), M_at(0, -0.06, z1 - 0.01), grain=0)
    sb.add('board_trim_out', p_box(W + 0.5, 0.14, 0.04), M_at(0, -0.06, z0 - 0.02), grain=0)
    he = SITES[sb.n]['he']; f = font or F_SIGN
    t = text_part(heb(he), 0.62, f, 0.035)
    xs = [v[0] for v in t.V]; wt = max(xs) - min(xs)
    sc = min(1.0, (W - 0.6) / max(0.1, wt))
    sb.add('letters', t, M_at(0, -0.102, z0 + (z1 - z0 - 0.62 * sc) / 2 + 0.03, s=sc), uv='tri', scale=1.0, bevel=False)
    if extra_text:
        for txt, x, size in extra_text:
            tp = text_part(txt, size, F_SIGN, 0.01)
            sb.add('letters', tp, M_at(x, -0.102, z0 + 0.06), uv='tri', scale=1.0, bevel=False)
    if awning:
        stripes_tex('awn_%d' % sb.n, awning)
        mdef(sb.n, 'awning_out', 'awn_%d' % sb.n, '#ffffff', 0.6, lm=False, double=True)
        zt, zb = z0 - 0.02, z0 - 0.02 - 0.45; L = awn_proj
        u0, u1 = -W / 2 + 0.05, W / 2 - 0.05
        def fn(s, t):
            return (u0 + (u1 - u0) * s, -0.1 - L * t, zt - (zt - zb) * (t ** 1.2))
        G = p_grid(fn, 1, 4, smooth=True)
        G.UV = [[(u * (u1 - u0) / 1.0, v * L) for u, v in f] for f in G.UV]
        sb.add('awning_out', G, uv='own', bevel=False)
        val = quad((u0, -0.1 - L, zb), (u1, -0.1 - L, zb), (u1, -0.1 - L, zb - 0.24), (u0, -0.1 - L, zb - 0.24),
                   [(0, 0.24), ((u1 - u0), 0.24), ((u1 - u0), 0), (0, 0)])
        sb.add('awning_out', val, uv='own', bevel=False)
        for u in (u0 + 0.05, 0.0, u1 - 0.05):
            sb.add('steel_out', p_tube([(u, -0.1, zt - 0.6), (u, -0.1 - L * 0.98, zb + 0.02)], 0.012, 6), uv='tri', scale=0.5, bevel=False)
    if neon:
        for txt, x, z, size, colkey in neon:
            tp = text_part(heb(txt) if any('\u0590' <= ch <= '\u05ff' for ch in txt) else txt, size, F_DISP, 0.012)
            sb.add(colkey, tp, M_at(x, V0 + 0.12, z), uv='tri', scale=1.0, bevel=False)
            xs = [v[0] for v in tp.V]
            sb.add('items', p_box(max(xs) - min(xs) + 0.12, 0.01, size * 1.35), M_at(x + (max(xs) + min(xs)) / 2, V0 + 0.14, z - size * 0.18), cell='neon_back', bevel=False)


# the shop fronts' frames: anodised aluminium, powder-coated colours, painted wood (the same in make_doors.py)
FRAME.update({101: '#b9bdc2', 102: '#3d6b52', 103: '#e4e0d6', 104: '#4a6b62', 105: '#4a4d52', 106: '#7f9aa8', 107: '#4a4d52', 108: '#b9bdc2', 109: '#e4e0d6', 110: '#4a6b62'})


def common_mats(n, wall_tex='stucco', wall_col='#f3eee6', floor=('terrazzo', '#ffffff'), ceil_col='#f4f1ec', board='#1c1c1c',
                letters='#ffffff', front_tint='#dbe7ea'):
    mdef(n, 'floor', floor[0], floor[1], 1.0)
    mdef(n, 'wall', wall_tex, wall_col, 0.5)
    mdef(n, 'ceiling', 'plaster', ceil_col, 0.3)
    mdef(n, 'black', 'metal', '#2a2a2a', 0.4)
    mdef(n, 'steel', 'metal', '#c8c8c8', 0.4)
    mdef(n, 'frame', 'metal', FRAME.get(n, '#2a2a2a'), 0.3)      # (the shop front's own frame; the door leaves match: make_doors.py)
    mdef(n, 'brass', 'metal', '#d4ad6e', 0.4)
    mdef(n, 'items', 'items', '#ffffff', 0.5)
    mdef(n, 'leaves', 'items', '#ffffff', 0.6, double=True)
    mdef(n, 'front', None, front_tint, glass=True, alpha=0.14)
    mdef(n, 'case', None, '#e6f0f0', glass=True, alpha=0.12)
    mdef(n, 'lamp', None, '#fff2dc', lit='#fff0d8')
    mdef(n, 'letters', None, letters, lit=letters)
    mdef(n, 'kneewall', 'wtiles', '#ffffff', 0.8)
    mdef(n, 'shutter', 'shutter', '#9aa0a4', 0.6)
    mdef(n, 'marble', 'marble', '#ffffff', 0.6)
    # (outside: lit by the game's sun and sky, not by the lightmap)
    mdef(n, 'jamb_out', 'facade', '#e9e2d4', 0.8, lm=False)
    mdef(n, 'slab_out', 'concfl', '#d9d5cc', 0.8, lm=False)
    mdef(n, 'nose_out', 'terrazzo', '#cfc9bd', 0.6, lm=False)
    mdef(n, 'board_out', 'metal', board, 0.3, lm=False)
    mdef(n, 'board_trim_out', 'metal', '#d8d8d8', 0.3, lm=False)
    mdef(n, 'steel_out', 'metal', '#b8b8b8', 0.4, lm=False)
    mdef(n, 'items_out', 'items', '#ffffff', 0.5, lm=False)
    mdef(n, 'leaves_out', 'items', '#ffffff', 0.6, lm=False, double=True)
    mdef(n, 'wood_out', 'woodt', '#ffffff', 0.7, lm=False)


# ================================================================ shared furniture
def box_parts(sb, key, u0, u1, v0, v1, z0, z1, grain=0, **kw):
    sb.add(key, p_box(u1 - u0, v1 - v0, z1 - z0), M_at((u0 + u1) / 2, (v0 + v1) / 2, z0), grain=grain, **kw)


def wall_shelves(sb, wall, s0, s1, depth, levels, key='steel', upright='black', z_top=None, cb=None, solid_h=None):
    """a shelf run on a wall from s0 to s1 (along it), depth deep, shelves at the heights `levels` (local z above the
    floor); uprights every 0.9 m; cb(M, x, z, L, depth): fills a shelf (M the wall's frame)"""
    L = abs(s1 - s0); sm = (s0 + s1) / 2; M = WM(sb, wall, sm)
    for z in levels:
        sb.add(key, p_box(L, depth, 0.025), M @ M_at(0, -depth / 2, FZ + z), grain=0)
        if cb:
            cb(M, -L / 2, FZ + z + 0.025, L, depth)
    n = max(1, int(L / 0.9))
    zt = (z_top if z_top is not None else max(levels) + 0.3)
    for k in range(n + 1):
        x = -L / 2 + L * k / n
        sb.add(upright, p_box(0.03, 0.03, zt), M @ M_at(min(L / 2 - 0.015, max(-L / 2 + 0.015, x)), -0.02, FZ))
    # (collision: the run's footprint)
    pts = [M @ Vector((x, y, 0)) for x, y in ((-L / 2, 0), (L / 2, 0), (L / 2, -depth - 0.02), (-L / 2, -depth - 0.02))]
    sb.solid([(p.x, p.y) for p in pts], solid_h or zt, 'shelf')
    return M


def solid_box(sb, M, x0, x1, y0, y1, h, what):
    pts = [M @ Vector((x, y, 0)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    sb.solid([(p.x, p.y) for p in pts], h, what)


def crate(sb, M, w, d, h, cell, wood=False, key='items'):
    """an open crate (bottom centre at M): four walls with hand holes, a floor"""
    t = 0.012 if not wood else 0.016
    for (x, y, sx, sy) in ((0, -d / 2 + t / 2, w, t), (0, d / 2 - t / 2, w, t), (-w / 2 + t / 2, 0, t, d - 2 * t), (w / 2 - t / 2, 0, t, d - 2 * t)):
        if wood:
            for k in range(3):
                sb.add(key, p_box(sx, sy, h * 0.26), M @ M_at(x, y, k * h * 0.37), cell=cell)
        else:
            sb.add(key, p_box(sx, sy, h), M @ M_at(x, y, 0), cell=cell)
    sb.add(key, p_box(w - 2 * t, d - 2 * t, 0.01), M @ M_at(0, 0, 0.005), cell=cell)
    if wood:
        for x in (-w / 2 + 0.02, w / 2 - 0.02):
            for y in (-d / 2 + 0.02, d / 2 - 0.02):
                sb.add(key, p_box(0.03, 0.03, h), M @ M_at(x, y, 0), cell=cell)


def fruit_pile(sb, M, w, d, z, r, cells, seed, layers=2, mound=True, key='items', squash=1.0, nu=6, nv=4):
    """round fruit heaped in a box w x d (its floor at z, M's frame): a packed grid, jittered, a mound on top"""
    rg = np.random.default_rng(seed); out = 0
    nx = max(1, int(w / (2 * r))); ny = max(1, int(d / (2 * r)))
    for L in range(layers):
        for i in range(nx):
            for j in range(ny):
                x = -w / 2 + r + 2 * r * i + (L % 2) * r * 0.9 + (w - 2 * r * nx) / 2
                y = -d / 2 + r + 2 * r * j + (L % 2) * r * 0.9 + (d - 2 * r * ny) / 2
                if abs(x) > w / 2 - r * 0.8 or abs(y) > d / 2 - r * 0.8:
                    continue
                zz = z + L * r * 1.55
                if mound and L == layers - 1:
                    zz += r * 0.9 * (1 - (2 * x / w) ** 2) * (1 - (2 * y / d) ** 2)
                rr = r * (0.9 + 0.2 * rg.random())
                sb.add(key, p_ell(rr, rr, rr * squash, nu, nv), M @ M_at(x + rg.normal() * r * 0.08, y + rg.normal() * r * 0.08, zz,
                                                                      rz=rg.random() * 360, rx=rg.normal() * 15),
                       cell=cells[int(rg.integers(0, len(cells)))], bevel=False)
                out += 1
    return out


def price_tag(sb, M, x, y, z, cell='tagw', w=0.12, h=0.08, rz=0.0, key='items', tilt=-20):
    sb.add(key, p_box(w, 0.003, h), M @ M_at(x, y, z, rz=rz, rx=tilt), cell=cell, bevel=False)
    sb.add(key, p_cyl(0.002, 0.08, 4), M @ M_at(x, y + 0.002, z - 0.08), cell='plastic_black', bevel=False)


class SignAtlas:
    """a shop's hand-written signs in one texture (one draw call for all of them); its picture written by save()"""
    SIZE = 2048

    def __init__(self, n):
        from PIL import Image
        self.n = n; self.im = Image.new('RGB', (self.SIZE, self.SIZE), (230, 224, 208)); self.rows = []; self.used = 0

    def cell(self, w, h):
        """a place of w x h metres: 1000 px a metre for the small cards, fewer for the big boards"""
        k = min(640.0, 430.0 / max(w, h)); W, H = max(48, int(w * k)), max(32, int(h * k))
        best = None                                  # (rows: the lowest one the sign fits in, else a new row)
        for q in self.rows:
            if q[1] >= H and q[2] + W + 4 <= self.SIZE and (best is None or q[1] < best[1]):
                best = q
        if (best is None or best[1] > 1.35 * H + 8) and self.used + H + 4 <= self.SIZE:
            best = [self.used, H, 0]; self.rows.append(best); self.used += H + 4
        if best is None:
            raise RuntimeError('sign atlas full')
        r = (best[2], best[0], W, H); best[2] += W + 4; return r

    def uv(self, r):
        x, y, w, h = r; N = self.SIZE; e = 0.5
        return [((x + e) / N, 1 - (y + h - e) / N), ((x + w - e) / N, 1 - (y + h - e) / N), ((x + w - e) / N, 1 - (y + e) / N), ((x + e) / N, 1 - (y + e) / N)]

    def save(self, path):
        self.im.save(path, quality=88)


def draw_sign(im, r, lines, bg, fg, font, seed=0):
    """hand lettering: chalk on a dark board (smudges, a grain) or a marker on card (a little crooked)"""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    x0, y0, W, H = r; rg = np.random.default_rng(seed + W * 7 + H); b = S.hexc(bg); dark = sum(b) < 1.1
    ss = 2; a = np.zeros((H, W, 3), np.float32) + np.array(b)
    nz = lambda c, k: np.asarray(Image.fromarray((rg.random((max(2, H // c), max(2, W // c))) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32)[..., None] / 255 * k
    a = a + nz(40, 0.10) + nz(3, 0.05) - 0.06 if dark else a * (0.90 + nz(30, 0.12) + nz(2, 0.05))
    L = Image.new('L', (W * ss, H * ss), 0); d = ImageDraw.Draw(L); k = len(lines); tot = sum((l[1] if isinstance(l, tuple) else 0.28) for l in lines)
    y = 0.05
    for i, l in enumerate(lines):
        t, z = l if isinstance(l, tuple) else (l, 0.28)
        hh = 0.9 * z / tot; px = int(hh * H * ss * (1.0 if font == F_HAND else 0.8))
        for _ in range(12):
            f = ImageFont.truetype(font, max(8, px)); bb = d.textbbox((0, 0), t, font=f, anchor='lt'); w_ = bb[2] - bb[0]
            if w_ <= W * ss * 0.9: break
            px = int(px * 0.92)
        T = Image.new('L', L.size, 0); td = ImageDraw.Draw(T)
        td.text((W * ss / 2 + rg.normal() * W * 0.012 * ss, (y + hh / 2) * H * ss), t, font=f, fill=255, anchor='mm', stroke_width=int(px / 34) if font == F_HAND else 0)
        T = T.rotate(rg.normal() * 1.1, center=(W * ss / 2, (y + hh / 2) * H * ss), resample=Image.BICUBIC); L = Image.fromarray(np.maximum(np.asarray(L), np.asarray(T))); d = ImageDraw.Draw(L); y += hh
    m = np.asarray(L.resize((W, H), Image.LANCZOS), np.float32)[..., None] / 255
    if dark:
        m = m * np.clip(0.62 + nz(2, 0.6), 0, 1); sm = np.asarray(L.resize((W, H)).filter(ImageFilter.GaussianBlur(max(2, H / 40))), np.float32)[..., None] / 255; a = a + sm * 0.05
    a = a * (1 - m) + np.array(S.hexc(fg)) * m
    im.paste(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)), (x0, y0))


def hand_sign(sb, M, x, y, z, w, h, lines, bg='#c8a46a', fg='#1a1a1a', key='signs', rz=0.0, tilt=0.0, font=None, name=None, back=True):
    """a hand-lettered sign: card or chalkboard, w x h m, in the shop's own atlas (material 'signs' or 'signs_out')"""
    if not hasattr(sb, 'sig'):
        sb.sig = SignAtlas(sb.n); sb.nsig = 0
    sb.nsig += 1; r = sb.sig.cell(w, h); draw_sign(sb.sig.im, r, lines, bg, fg, font or F_HAND, sb.nsig)
    q = quad((-w / 2, -0.004, 0), (w / 2, -0.004, 0), (w / 2, -0.004, h), (-w / 2, -0.004, h), sb.sig.uv(r))
    out = key.endswith('_out')
    sb.add('signs_out' if out else 'signs', q, M @ M_at(x, y, z, rz=rz, rx=tilt), bevel=False)
    if back:
        sb.add('items_out' if out else 'items', p_box(w + 0.02, 0.008, h + 0.02), M @ M_at(x, y, z, rz=rz, rx=tilt) @ M_at(0, 0.007, -0.01),
               cell='cardboard' if bg != '#1e2a22' else 'wood_dark', bevel=False)


def sign_finish(sb):
    if not hasattr(sb, 'sig'):
        return
    p = os.path.join(S.TMP, 'signs_%d.jpg' % sb.n); sb.sig.save(p)
    log('  signs', sb.nsig, 'atlas rows used', sb.sig.used)
    GEN['signs_%d' % sb.n] = (p, os.path.join(S.CACHE, 'plaster_nor.jpg'), os.path.join(S.CACHE, 'plaster_arm.jpg'))
    mdef(sb.n, 'signs', 'signs_%d' % sb.n, '#ffffff', 0.12); mdef(sb.n, 'signs_out', 'signs_%d' % sb.n, '#ffffff', 0.12, lm=False)


def plastic_chair(sb, u, v, face, cell='chair_white', key='items_out', spot=True):
    """a stacking plastic garden chair: a moulded seat and back, four splayed legs, arms"""
    yaw = math.degrees(math.atan2(face[0], -face[1])); M0 = M_at(u, v, FZ, rz=yaw)
    for x, y in ((-0.2, -0.2), (0.2, -0.2), (0.2, 0.18), (-0.2, 0.18)):
        sb.add(key, p_tube([(x * 1.12, y * 1.12, 0), (x, y, 0.42)], 0.018, 6), M0, cell=cell, bevel=False)
    sb.add(key, p_rbox(0.46, 0.44, 0.035, 0.012, 1), M0 @ M_at(0, 0, 0.42), cell=cell, bevel=False)
    def fn(s, t):
        a = (s - 0.5) * 1.6; return (math.sin(a) * 0.32, 0.22 - 0.32 + math.cos(a) * 0.32 + 0.06 * t, 0.45 + t * 0.42)
    G = p_grid(fn, 8, 2); G.UV = None
    sb.add(key, G, M0, cell=cell, bevel=False)
    G2 = p_grid(lambda s, t: (fn(s, t)[0], fn(s, t)[1] + 0.012, fn(s, t)[2]), 8, 2); G2.F = [f[::-1] for f in G2.F]; G2.UV = None
    sb.add(key, G2, M0, cell=cell, bevel=False)
    for sx in (-1, 1):
        sb.add(key, p_tube([(sx * 0.24, 0.2, 0.62), (sx * 0.25, -0.12, 0.62), (sx * 0.23, -0.2, 0.42)], 0.016, 6), M0, cell=cell, bevel=False)
    c = math.cos(math.radians(yaw)); s_ = math.sin(math.radians(yaw))
    sb.solid([(u + x * c - y * s_, v + x * s_ + y * c) for x, y in ((-0.25, -0.25), (0.25, -0.25), (0.25, 0.25), (-0.25, 0.25))], 0.85, 'chair')
    if spot:
        sb.spot(u, v, face[0], face[1], 'seat')


def small_table(sb, u, v, r=0.3, h=0.72, top='items_out', cell='chair_white', round_=True):
    it = 'items_out' if v < 0 else 'items'
    if top.startswith('items'):
        sb.add(top, p_cyl(r, 0.03, 20) if round_ else p_box(2 * r, 2 * r, 0.03), M_at(u, v, FZ + h - 0.03), cell=cell, bevel=False)
    else:
        sb.add(top, p_cyl(r, 0.03, 20) if round_ else p_box(2 * r, 2 * r, 0.03), M_at(u, v, FZ + h - 0.03), grain=0)
    sb.add(it, p_cyl(0.03, h - 0.03, 8), M_at(u, v, FZ), cell='steel', bevel=False)
    sb.add(it, p_cyl(0.22, 0.02, 12), M_at(u, v, FZ), cell='steel', bevel=False)
    sb.solid_disc(u, v, r, h, 'table', 10)


def fridge(sb, wall, s, ndoors, cb, h=2.05, depth=0.72, body='white', sign=None):
    """an upright drinks fridge (ndoors x 0.68 m) against a wall: the carcass, a lit back, shelves filled by cb(M, x0,
    L, z, depth), glass doors with black frames and handles, a lit header (with optional neon text)"""
    L = 0.68 * ndoors; M = WM(sb, wall, s)
    sb.add(body, p_box(L + 0.06, depth, 0.12), M @ M_at(0, -depth / 2, FZ))
    for x in (-L / 2 - 0.015, L / 2 + 0.015):
        sb.add(body, p_box(0.03, depth, h), M @ M_at(x, -depth / 2, FZ))
    sb.add(body, p_box(L + 0.06, depth, 0.22), M @ M_at(0, -depth / 2, FZ + h - 0.22))
    sb.add('glow', quad((-L / 2, -0.03, FZ + 0.12), (L / 2, -0.03, FZ + 0.12), (L / 2, -0.03, FZ + h - 0.22), (-L / 2, -0.03, FZ + h - 0.22)), M, uv='tri', scale=1.0, bevel=False)
    for k in range(5):
        z = FZ + 0.16 + k * (h - 0.5) / 4.6
        sb.add('steel', p_box(L, depth - 0.12, 0.012), M @ M_at(0, -depth / 2 + 0.02, z), grain=0)
        cb(M, -L / 2, L, z + 0.012, depth - 0.14)
    for d_ in range(ndoors):
        x = -L / 2 + 0.34 + 0.68 * d_
        for xx in (x - 0.33, x + 0.33):
            sb.add('black', p_box(0.035, 0.04, h - 0.34), M @ M_at(xx, -depth + 0.02, FZ + 0.12))
        sb.add('black', p_box(0.68, 0.04, 0.04), M @ M_at(x, -depth + 0.02, FZ + 0.12))
        sb.add('black', p_box(0.68, 0.04, 0.04), M @ M_at(x, -depth + 0.02, FZ + h - 0.26))
        sb.add('case', quad((x - 0.31, -depth, FZ + 0.16), (x + 0.31, -depth, FZ + 0.16), (x + 0.31, -depth, FZ + h - 0.26), (x - 0.31, -depth, FZ + h - 0.26)), M, uv='tri', scale=1.0, bevel=False)
        sb.add('steel', p_box(0.025, 0.03, 0.6), M @ M_at(x + 0.26, -depth - 0.03, FZ + 0.8))
    sb.add('glowsign', quad((-L / 2, -depth - 0.002, FZ + h - 0.2), (L / 2, -depth - 0.002, FZ + h - 0.2), (L / 2, -depth - 0.002, FZ + h - 0.03), (-L / 2, -depth - 0.002, FZ + h - 0.03)), M, uv='tri', scale=1.0, bevel=False)
    if sign:
        tp = text_part(heb(sign), 0.11, F_DISP, 0.006); sb.add('letters', tp, M @ M_at(0, -depth - 0.012, FZ + h - 0.175), uv='tri', scale=1.0, bevel=False)
    solid_box(sb, M, -L / 2 - 0.03, L / 2 + 0.03, 0, -depth - 0.04, h, 'fridge')
    # (the light inside: an area facing out of the back)
    p = M @ Vector((0, -0.08, FZ + h / 2))
    sb.light('AREA', tuple(p), 40.0 * ndoors, size=L, size_y=h - 0.4, rot=wall_rot(sb, wall), temp=5000, shape='RECTANGLE')
    return M


def face_rot(d):
    """the Euler (shop frame) that turns a light's -z (the way area and spot lights shine) to the direction d"""
    return tuple((-Vector(d)).normalized().to_track_quat('Z', 'Y').to_euler())


def wall_rot(sb, wall):
    """an area light's rotation (shop frame) to face out of `wall` into the room"""
    return face_rot({'L': (1, 0, 0), 'R': (-1, 0, 0)}.get(wall, (0, -1, 0)))


def tube_light(sb, u, v0, v1, power=30.0, temp=4000, along='v'):
    """a surface-mounted fluorescent batten (white body, an opal diffuser lit)"""
    L = abs(v1 - v0); m = (v0 + v1) / 2
    if along == 'v':
        sb.add('items', p_box(0.09, L, 0.05), M_at(u, m, CZ - 0.05), cell='plastic_white')
        sb.add('lamp', p_box(0.06, L - 0.04, 0.004), M_at(u, m, CZ - 0.054), uv='tri', scale=1.0, bevel=False)
        sb.light('AREA', (u, m, CZ - 0.07), power * L, size=0.06, size_y=L, temp=temp, shape='RECTANGLE')
    else:
        sb.add('items', p_box(L, 0.09, 0.05), M_at(m, u, CZ - 0.05), cell='plastic_white')
        sb.add('lamp', p_box(L - 0.04, 0.06, 0.004), M_at(m, u, CZ - 0.054), uv='tri', scale=1.0, bevel=False)
        sb.light('AREA', (m, u, CZ - 0.07), power * L, size=L, size_y=0.06, temp=temp, shape='RECTANGLE')


def counter_box(sb, u0, u1, v0, v1, h=1.0, body='wood', top='marble', front_tex=None, kick='black'):
    sb.add(kick, p_box(u1 - u0 - 0.06, v1 - v0 - 0.06, 0.1, bottom=False), M_at((u0 + u1) / 2, (v0 + v1) / 2, FZ))
    sb.add(body, p_box(u1 - u0, v1 - v0, h - 0.14), M_at((u0 + u1) / 2, (v0 + v1) / 2, FZ + 0.1), grain=0)
    sb.add(top, p_box(u1 - u0 + 0.04, v1 - v0 + 0.04, 0.04), M_at((u0 + u1) / 2, (v0 + v1) / 2, FZ + h - 0.04), grain=0)
    sb.solid_rect(u0 - 0.02, u1 + 0.02, v0 - 0.02, v1 + 0.02, h, 'counter')


def till(sb, u, v, yaw):
    """a till: a screen on a stand toward the customer, a cash drawer, a card reader"""
    M = M_at(u, v, 0, rz=yaw)
    sb.add('items', p_box(0.36, 0.38, 0.1), M @ M_at(0, 0, FZ + 1.0), cell='plastic_black')
    sb.add('items', p_cyl(0.015, 0.18, 8), M @ M_at(0, 0.05, FZ + 1.1), cell='plastic_grey', bevel=False)
    sb.add('items', p_box(0.3, 0.02, 0.2), M @ M_at(0, 0.05, FZ + 1.25, rx=15), cell='plastic_black')
    sb.add('screen', quad((-0.13, 0.039, 0.02), (0.13, 0.039, 0.02), (0.13, 0.039, 0.18), (-0.13, 0.039, 0.18), [(0, 0), (1, 0), (1, 1), (0, 1)]),
           M @ M_at(0, 0.05, FZ + 1.25, rx=15) @ M_at(0, -0.06, 0, rz=180), bevel=False)
    sb.add('items', p_box(0.08, 0.15, 0.04), M @ M_at(0.28, -0.05, FZ + 1.0, rz=10), cell='plastic_grey')


# ================================================================ the lights, the previews' street, the build
TEMP_COL = {2700: (1.0, 0.68, 0.40), 3000: S.WARM, 3300: (1.0, 0.78, 0.56), 3600: (1.0, 0.82, 0.64), 4000: (1.0, 0.86, 0.72), 5000: (0.92, 0.95, 1.0)}


def fruit_lm_uvs(ob):
    """lightmap places for a room with hundreds of fruit: each fruit is one little round patch (its surface unrolled about
    straight up), all of them in a band along the map's bottom; the rest of the room is unwrapped as usual above it"""
    me = ob.data; n = len(me.polygons); mi = np.empty(n, np.int32); me.polygons.foreach_get('material_index', mi)
    isf = np.isin(mi, [i for i, m in enumerate(me.materials) if m and m.name.endswith('_fruit')])
    ls = np.empty(n, np.int32); lt = np.empty(n, np.int32); me.polygons.foreach_get('loop_start', ls); me.polygons.foreach_get('loop_total', lt)
    lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    par = np.arange(len(co))
    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    F = np.nonzero(isf)[0]
    for f in F:                                                  # (each connected piece is one fruit)
        a = find(lv[ls[f]])
        for q in range(1, lt[f]):
            par[find(lv[ls[f] + q])] = a
    root = {}; lab = {}
    for f in F:
        r_ = find(lv[ls[f]]); lab[f] = root.setdefault(r_, len(root))
    N = len(root); cols = 72; rows = -(-N // cols); cell = 1.0 / cols; band = rows * cell
    vs = [set() for _ in range(N)]
    for f, k in lab.items():
        vs[k].update(int(x) for x in lv[ls[f]:ls[f] + lt[f]])
    c = np.array([(co[list(q)].max(0) + co[list(q)].min(0)) / 2 for q in vs]); e = np.array([np.maximum((co[list(q)].max(0) - co[list(q)].min(0)) / 2, 1e-4) for q in vs])
    for i, p in enumerate(me.polygons):
        p.hide = bool(isf[i])
    lm_uvs(ob, S.LM_SIZE)                                        # (hidden faces are left out of the unwrap)
    uv = me.uv_layers['UVMap_LM']; a = np.empty(len(me.loops) * 2, np.float32); uv.uv.foreach_get('vector', a); a = a.reshape(-1, 2); a[:, 1] = band + a[:, 1] * (1 - band)
    for f, k in lab.items():
        L = slice(ls[f], ls[f] + lt[f]); d = (co[lv[L]] - c[k]) / e[k]; d /= np.maximum(1e-6, np.linalg.norm(d, axis=1, keepdims=True))
        th = np.arccos(np.clip(d[:, 2], -1, 1)) / math.pi; h = np.maximum(1e-6, np.hypot(d[:, 0], d[:, 1])); r_ = 0.46 * np.power(th, 0.85)
        a[L, 0] = (k % cols + 0.5 + r_ * d[:, 0] / h) * cell; a[L, 1] = (k // cols + 0.5 + r_ * d[:, 1] / h) * cell
        t_ = float(th.mean()); m = d.mean(0); az = np.arctan2(d[:, 1], d[:, 0]); az = np.abs((az - math.atan2(m[1], m[0]) + math.pi) % (2 * math.pi) - math.pi)
        if th.max() > 0.62 and (t_ > 0.8 or az.max() > 0.9):      # (a face round the underside: its patch would lie across the whole place, so it takes one spot of the rim)
            q = 0.46 * min(0.93, t_) ** 0.85; hm = max(1e-6, math.hypot(m[0], m[1])); a[L, 0] = (k % cols + 0.5 + q * m[0] / hm) * cell; a[L, 1] = (k // cols + 0.5 + q * m[1] / hm) * cell
    uv.uv.foreach_set('vector', a.ravel())
    for p in me.polygons:
        p.hide = False
    ob['fruit'] = [cols, N]
    log('  fruit in the lightmap:', N, 'band %.3f' % band)


WARM.update({101: 3600, 102: 3000, 103: 3300, 104: 2700, 105: 4000, 106: 3300, 107: 3600, 108: 3400, 109: 3400, 110: 2700})      # (every shop its own light)
GAIN.update({102: 2.8, 104: 2.6, 105: 1.2, 106: 3.4, 107: 1.6, 108: 1.4, 109: 1.6, 110: 2.4})      # (these two came out dim: more light from their own lamps)


def st_lights(sb):
    M = sb.P.M; R3 = M.to_3x3(); out = []
    for L in sb.lights:
        ld = bpy.data.lights.new('L', L['kind']); ld.energy = L['power'] * GAIN.get(sb.n, 1.0)
        ld.color = TEMP_COL[min(TEMP_COL, key=lambda t: abs(t - (WARM.get(sb.n, L['temp']) if L['temp'] < 4800 else L['temp'])))]
        if L['kind'] in ('POINT', 'SPOT'):
            ld.shadow_soft_size = L['size']
        if L['kind'] == 'SPOT':
            ld.spot_size, ld.spot_blend = L['spot']
        if L['kind'] == 'AREA':
            ld.shape = L['shape'] or 'RECTANGLE'; ld.size = L['size']; ld.size_y = L['size_y'] or L['size']
        ob = bpy.data.objects.new('L_%d' % sb.n, ld); bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = Matrix.Translation(M @ Vector(L['at'])) @ (R3 @ Euler_to_mat(L['rot'])).to_4x4()
        out.append(ob)
    # the daylight: the street's sky in front of the glass (an area light facing in) and the sun, low over the street
    ld = bpy.data.lights.new('sky', 'AREA'); ld.shape = 'RECTANGLE'; ld.size = sb.P.W + 3; ld.size_y = 3.2; ld.energy = 1400
    ld.color = (0.86, 0.92, 1.0)
    ob = bpy.data.objects.new('L_sky_%d' % sb.n, ld); bpy.context.scene.collection.objects.link(ob); ob.visible_camera = False
    ob.matrix_world = Matrix.Translation(M @ Vector((0, -3.0, 1.8))) @ (R3 @ Euler_to_mat(face_rot((0, 1, -0.15)))).to_4x4()
    out.append(ob)
    ld = bpy.data.lights.new('sun', 'SUN'); ld.energy = 2.3; ld.angle = math.radians(1.5); ld.color = (1.0, 0.95, 0.86)
    ob = bpy.data.objects.new('L_sun_%d' % sb.n, ld); bpy.context.scene.collection.objects.link(ob)
    d = (R3 @ Vector((0.45, 0.55, -0.7))).normalized()          # (the sun's rays, in the shop's frame: in, down, a little across)
    ob.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler()
    out.append(ob)
    return out


def st_world():
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True; bg = sc.world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (0.52, 0.62, 0.78, 1); bg.inputs[1].default_value = 0.55


def street_backdrop(sb):
    """(previews only) the building's wall around the shop, the sidewalk, the road, the far side of the street"""
    W = sb.P.W; side = SITES[sb.n]['side']
    def mat(nm, col, emis=False, rough=0.8):
        m = bpy.data.materials.new(nm); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        c = lin(hexc(col)); b.inputs['Base Color'].default_value = (c[0], c[1], c[2], 1); b.inputs['Roughness'].default_value = rough
        if emis:
            b.inputs['Emission Color'].default_value = (c[0], c[1], c[2], 1); b.inputs['Emission Strength'].default_value = 0.6
        return m
    mf, ms, mr, mx = mat('bd_wall', '#b9ae9a'), mat('bd_walk', '#b9b4aa'), mat('bd_road', '#3a3a3c'), mat('bd_far', '#c9c0b0', True)
    hw = W / 2 + 0.22; zt = CZ + 0.5
    polys = [(mf, ((-14, 0, -0.15), (-hw, 0, -0.15), (-hw, 0, 14), (-14, 0, 14))), (mf, ((hw, 0, -0.15), (14, 0, -0.15), (14, 0, 14), (hw, 0, 14))),
             (mf, ((-hw, 0, zt), (hw, 0, zt), (hw, 0, 14), (-hw, 0, 14))),
             (ms, ((-14, -side, 0), (14, -side, 0), (14, 0, 0), (-14, 0, 0))),
             (mr, ((-14, -side - 11, -0.15), (14, -side - 11, -0.15), (14, -side, -0.15), (-14, -side, -0.15))),
             (mx, ((-14, -side - 15, 0), (14, -side - 15, 0), (14, -side - 15, 14), (-14, -side - 15, 14)))]
    for m, pts in polys:
        me = bpy.data.meshes.new('bd'); me.from_pydata([tuple(sb.P.M @ Vector(q)) for q in pts], [], [(0, 1, 2, 3)]); me.materials.append(m)
        ob = bpy.data.objects.new('BACKDROP', me); bpy.context.scene.collection.objects.link(ob)
        if m is mf:
            me.polygons[0].normal  # (facing out to the street: wound so)
    # (a curb)
    me = bpy.data.meshes.new('bd'); pts = ((-14, -side, -0.15), (14, -side, -0.15), (14, -side, 0), (-14, -side, 0))
    me.from_pydata([tuple(sb.P.M @ Vector(q)) for q in pts], [], [(0, 1, 2, 3)]); me.materials.append(ms)
    ob = bpy.data.objects.new('BACKDROP', me); bpy.context.scene.collection.objects.link(ob)


def views(sb):
    W, D = sb.P.W, sb.P.D; du = getattr(sb, 'door_u', 0.0)
    return {
        'door': ((du * 0.6, V0 + 0.35, 1.6 + FZ), (-du * 0.3, D - 1.2, 1.2)),
        'back': getattr(sb, 'view_back', None) or ((-W / 2 + 0.75, D - 0.55, 1.6 + FZ), (W / 2 - 1.2, 0.3, 1.1)),
        'street': ((W / 2 + 1.6, -min(4.2, SITES[sb.n]['side'] - 0.4), 1.6), (-0.4, 1.2, 1.55)),
    }


def build_objects(sb, root):
    """the accumulators -> objects: ST_<n>_room (lightmapped), _glass, _lit, _out (lit by the game), _spin (the
    shawarma's spit, its origin on its axis); world coordinates"""
    n = sb.n; M = sb.P.M; sign_finish(sb)
    mats = {k: S.build_material(n, k) for k in {k for k, b in sb.acc}}
    sb.mats = mats
    groups = {'room': [], 'glass': [], 'lit': [], 'out': [], 'spin': []}
    for (k, bev), a in sb.acc.items():
        a.V = [tuple(M @ Vector(v)) for v in a.V]
        ob = mesh_from_acc('ST_%d_%s%s' % (n, k, '_b' if bev else ''), a, [mats[k]])
        if bev:
            apply_bevel(ob)
        o = MATDEF[n][k][1]
        g = k if k.startswith('swv') else 'spin' if k.startswith('spin') else 'glass' if o['glass'] else 'lit' if o['lit'] else 'room' if o['lm'] else 'out'
        groups.setdefault(g, []).append(ob)
    grp = bpy.data.objects.new('ST_%d' % n, None); bpy.context.scene.collection.objects.link(grp); grp.parent = root
    out = {}
    for g, obs in groups.items():
        ob = join(obs, 'ST_%d_%s' % (n, g))
        if ob:
            ob.parent = grp; out[g] = ob
    if 'spin' in out and getattr(sb, 'spin_axis', None):
        p = M @ Vector(sb.spin_axis); ob = out['spin']
        ob.data.transform(Matrix.Translation(-p)); ob.location = p
    for k, at in getattr(sb, 'swv', {}).items():                 # (what turns on its own post: its origin on it)
        p = M @ Vector(at); ob = out[k]; ob.data.transform(Matrix.Translation(-p)); ob.location = p
    if 'room' in out:
        street_shops_new.gk_lm_uvs(out['room'], sb, lm_uvs) if getattr(sb, 'runs', None) else fruit_lm_uvs(out['room']) if any(m and m.name.endswith('_fruit') for m in out['room'].data.materials) else lm_uvs(out['room'], S.LM_SIZE)
    for g in [g for g in out if g != 'room']:
        if g in out:
            out[g].data.uv_layers.new(name='UVMap_LM'); out[g].data.uv_layers['UVMap'].active_render = True
    sb.objs = out
    log('  objects', {g: tris(o) for g, o in out.items()})
    return out


def notch_ring(sb):
    """the host building's outline with the shop cut out of it (so the player can walk in): four points on its street
    wall where the shop's sides meet it; returned for the game (game x, z)"""
    import glob
    hid = SITES[sb.n]['host']; R = None
    for f in glob.glob(os.path.join(S.ROOT, 'city', 'assets', 'tlv', 't_*.json.txt')):
        for b in json.load(open(f))['buildings']:
            if b['id'] == hid:
                R = [(x / 10, z / 10) for x, z in b['o']]; break
        if R:
            break
    return R


APRON = {108: 3.2, 109: 6.1, 110: 4.6}     # (paving laid over the garden from the shop's step to the sidewalk: how far out)


def apron_tex():
    """pale concrete slabs 40 cm square, worn: stains, chipped joints, gum"""
    if 'apron' in GEN: return
    from PIL import Image, ImageDraw, ImageFilter
    N = 1024; r = np.random.default_rng(77); k = N // 5; a = np.zeros((N, N), np.float32); h = np.ones((N, N), np.float32)
    for i in range(5):
        for j in range(5): a[i * k:(i + 1) * k, j * k:(j + 1) * k] = r.normal(0, 7)
    nz = sum(np.asarray(Image.fromarray(r.normal(0, 1, (N // f, N // f)).astype(np.float32)).resize((N, N), Image.BICUBIC)) * w for f, w in ((1, 3.5), (8, 4.0), (64, 7.0)))
    a = 172 + a + nz; m = Image.new('L', (N, N), 0); d = ImageDraw.Draw(m)
    for i in range(6):
        d.line((0, i * k, N, i * k), fill=255, width=5); d.line((i * k, 0, i * k, N), fill=255, width=5)
    j_ = np.asarray(m.filter(ImageFilter.GaussianBlur(1.4)), np.float32) / 255; g = Image.new('L', (N, N), 0); d = ImageDraw.Draw(g)
    for _ in range(46): x, y, q = r.uniform(0, N), r.uniform(0, N), r.uniform(3, 7); d.ellipse((x - q, y - q * 0.8, x + q, y + q * 0.8), fill=int(r.uniform(60, 150)))
    g = np.asarray(g.filter(ImageFilter.GaussianBlur(1)), np.float32) / 255; a = a * (1 - 0.42 * j_) * (1 - 0.5 * g); c = np.clip(np.stack([a * 1.02, a * 0.985, a * 0.92], -1), 0, 255).astype(np.uint8)
    h = 1 - j_ + 0.012 * nz; gy, gx = np.gradient(h); n_ = np.stack([-gx * 2.2, gy * 2.2, np.ones_like(h)], -1); n_ /= np.linalg.norm(n_, axis=-1, keepdims=True); arm = np.stack([255 - 90 * j_, 205 + 6 * nz, 0 * h], -1)
    out = []
    for t, q in (('col', c), ('nor', (n_ * 0.5 + 0.5) * 255), ('arm', arm)): p = os.path.join(S.TMP, 'apron_%s.jpg' % t); Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)).save(p, quality=86); out.append(p)
    GEN['apron'] = tuple(out); S.TEXSIZE['apron'] = 2.0


def apron(sb):
    L = APRON[sb.n]; w = sb.P.W / 2 + 0.9; apron_tex(); mdef(sb.n, 'apron_out', 'apron', '#ffffff', 0.7, lm=False); sb.add('apron_out', p_box(2 * w, L - 0.96, 0.2), M_at(0, -(L + 0.96) / 2, -0.168), bevel=False, grain=0)
    if sb.n != 108: sb.add('apron_out', p_box(sb.P.W + 0.44, 0.93, 0.02), M_at(0, -0.525, 0.0085), bevel=False, grain=0)   # (over the lawn's level, on the step)


def shop_record(sb):
    P = sb.P; n = sb.n; d = SITES[n]
    rect = [[round(c, 3) for c in P.xz(*q)] for q in P.room]
    lm_mats = [m.name for k, m in sorted(sb.mats.items()) if MATDEF[n][k][1]['lm']]
    W, D = P.W, P.D; e = 0.12
    cut = [[round(c, 3) for c in P.xz(*q)] for q in ((-W / 2 - e - 0.22, 0.0), (-W / 2 - e - 0.22, D + e), (W / 2 + e + 0.22, D + e), (W / 2 + e + 0.22, 0.0))]
    return dict(**(dict(proto=True) if d.get('proto') else {}), n=n, kind=d['kind'], name_he=d['he'], glb='assets/st/st_%d.glb' % n, lm='assets/st/lm_%d.jpg' % n, mats=lm_mats,
                o=list(d['o']), f=[round(c, 5) for c in P.f], W=W, D=D, host=d['host'], cut=cut,
                apron=APRON.get(n), rect=rect, door=dict(a=[round(c, 3) for c in sb.door[0]], b=[round(c, 3) for c in sb.door[1]]),
                inside=[round(c, 3) for c in P.xz(sb.door_u, 1.4)], outside=[round(c, 3) for c in P.xz(sb.door_u, -1.6)],
                y=LEV0, h=round(CZ, 3), spin=[round(c, 3) for c in P.xz(*sb.spin_axis[:2])] + [round(sb.spin_axis[2] + LEV0, 3)] if getattr(sb, 'spin_axis', None) else None,
                solids=sb.solids, walls=sb.walls, spots=sb.spots, front=[[round(c, 3) for c in P.xz(-W / 2 - 0.25, -1.3)], [round(c, 3) for c in P.xz(W / 2 + 0.25, -1.3)]])


# ================================================================ the six fit-outs (below)
FITOUT = {}

from street_shops_fit import register          # (the fit-outs live in their own file: blender/street_shops_fit.py)
import street_shops_r2
register(sys.modules[__name__])
import share_tex, street_juice
street_juice.register(sys.modules[__name__])      # (the juice stall: blender/street_juice.py)
street_shops_r2.register(sys.modules[__name__])   # (round 2: blender/street_shops_r2.py)
import street_shops_new
street_shops_new.register(sys.modules[__name__])   # (107-110: blender/street_shops_new.py)
street_shops_18.register(sys.modules[__name__])    # (111-118: blender/street_shops_18.py)
import street_detail
street_shops_18.detail(street_detail)
street_detail.register(sys.modules[__name__])     # (the used look, more things outside and in: blender/street_detail.py)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.fetch_textures(); S.gen_items(); gen_pegboard()
    os.makedirs(OUT, exist_ok=True)
    recs = []
    rec_path = os.path.join(S.ROOT, 'city', 'assets', 'tlv', 'street_shops.json.txt')
    old = {}
    if os.path.exists(rec_path):
        old = {r['n']: r for r in json.load(open(rec_path)).get('shops', [])}
    for n in ONLY:
        if n not in FITOUT:
            continue
        log('shop', n, SITES[n]['kind'])
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        root = bpy.data.objects.new('STREET_%d' % n, None); bpy.context.scene.collection.objects.link(root)
        sb = ShopBuild(n); FITOUT[n][0](); FITOUT[n][1](sb)
        build_objects(sb, root); sb.lightobs = st_lights(sb)
        S.setup_render(S.R_SAMPLES, 960, 540); st_world()
        if RENDERS:
            street_backdrop(sb); S.VIEWS = views(sb)
            S.render_views(sb, RENDERS, arg('--tag', ''))
            for o in [o for o in bpy.data.objects if o.name.startswith('BACKDROP')]:
                bpy.data.objects.remove(o)
        if not NOBAKE:
            S.bake_lightmap(sb, os.path.join(OUT, 'lm_%d.jpg' % n))
        if '--noexport' not in ARGS:
            for o in sb.lightobs:
                bpy.data.objects.remove(o)
            export(root, os.path.join(OUT, 'st_%d.glb' % n)); share_tex.share(os.path.join(OUT, 'st_%d.glb' % n)); share_tex.slim(os.path.join(OUT, 'st_%d.glb' % n))
        old[n] = shop_record(sb)
        log('  tris', {g: tris(o) for g, o in sb.objs.items()}, 'total', sum(tris(o) for o in sb.objs.values()))
    if '--noexport' in ARGS:
        return
    rec = dict(note='The street shops (blender/make_street_shops.py). Each in the ground floor of its '
                    'host building: cut = the part of the host outline the game takes out of its collision.',
               shops=[old[k] for k in sorted(old)])
    open(rec_path, 'w').write(json.dumps(rec, ensure_ascii=False, separators=(',', ':')))
    shutil.rmtree(S.TMP, ignore_errors=True)


if __name__ == '__main__':
    main()

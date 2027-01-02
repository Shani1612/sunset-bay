"""Tel Aviv's street things, for the game's real streets (tlvStreet in city/index.html): what the photos of Dizengoff,
Rothschild, Allenby, Nahalat Binyamin, Ben Yehuda, Ibn Gabirol and HaYarkon show on their pavements. Made with
blender/propkit.py (shapes, worn and rusty paints, one baked texture set), exported to city/assets/tlvstreet.glb; the game draws
each as one instanced mesh. All original designs, no brands.

    python blender/make_tlvstreet.py [--size 2048] [--renders DIR] [--only a,b]

Origin on the ground at the middle, the front toward -y (the game's +z), z up.
"""
import bpy, sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import propkit as K
from propkit import Build, RX, RY, RZ
from mathutils import Vector

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'city', 'assets', 'new')
SIZE = int(A[A.index('--size') + 1]) if '--size' in A else 2048
RENDERS = os.path.abspath(A[A.index('--renders') + 1]) if '--renders' in A else None
ONLY = A[A.index('--only') + 1].split(',') if '--only' in A else None
rg = np.random.default_rng(5)

K.SPEC.update({
    'st_grey': ('#8a9094', 0.55, 0.2, 'rusty'), 'st_green': ('#1f6b45', 0.55, 0.0, 'rusty'), 'st_dkgreen': ('#1d3f30', 0.6, 0.0, 'rusty'),
    'st_beige': ('#cbc3ae', 0.6, 0.0, 'rusty'), 'st_black': ('#232527', 0.6, 0.0, 'rusty'), 'st_orange': ('#d9541e', 0.5, 0.0, 'rusty'),
    'st_blue': ('#2c5f9c', 0.55, 0.0, 'rusty'), 'st_white': ('#e2e0d8', 0.55, 0.0, 'rusty'), 'st_red': ('#a8281f', 0.5, 0.0, 'rusty'), 'st_yellow': ('#dcae24', 0.55, 0.0, 'rusty'),
    'bin_green': ('#1f7a48', 0.6, 0.0, 'worn'), 'bin_orange': ('#e8641e', 0.55, 0.0, 'worn'), 'bin_grey': ('#5c6166', 0.6, 0.0, 'worn'), 'moto_red': ('#7d1d22', 0.35, 0.0, 'worn'),
    'moto_white': ('#e6e6e2', 0.35, 0.0, 'worn'), 'bike_teal': ('#2b8a86', 0.45, 0.0, 'worn'), 'bike_black': ('#26282b', 0.45, 0.0, 'worn'), 'bike_red': ('#a02a26', 0.45, 0.0, 'worn'),
    'scoot': ('#30b27a', 0.5, 0.0, 'worn'), 'pole_wood': ('#6f5a45', 0.9, 0.0, 'wood'), 'globe': ('#f3efe2', 0.35, 0.0, 'plain'), 'tyre': ('#17181a', 0.9, 0.0, 'rubber'), 'seat': ('#1f1d1c', 0.7, 0.0, 'plastic'),
    'fur_ginger': ('#b9743a', 0.95, 0.0, 'canvas'), 'fur_grey': ('#6d655b', 0.95, 0.0, 'canvas'), 'fur_white': ('#ddd5c8', 0.95, 0.0, 'canvas'), 'carton': ('#b08a5c', 0.9, 0.0, 'wood'),
    'bag_black': ('#1b1c1f', 0.35, 0.0, 'plastic'), 'crate_a': ('#2f7d4f', 0.6, 0.0, 'worn'), 'crate_b': ('#2f5fa8', 0.6, 0.0, 'worn'), 'crate_c': ('#b8352c', 0.6, 0.0, 'worn'),
    'roll_a': ('#c9382f', 0.9, 0.0, 'canvas'), 'roll_b': ('#e9e4d8', 0.9, 0.0, 'canvas'), 'roll_c': ('#2b3f7a', 0.9, 0.0, 'canvas'), 'roll_d': ('#e0b23a', 0.9, 0.0, 'canvas'), 'roll_e': ('#3b8a6a', 0.9, 0.0, 'canvas'),
    'roll_f': ('#d97fa0', 0.9, 0.0, 'stripes'), 'roll_g': ('#26282c', 0.9, 0.0, 'stripes'), 'root': ('#94897a', 0.95, 0.0, 'bark'), 'screen_dark': ('#20282c', 0.12, 0.0, 'plain'),
    'plate_y': ('#e6bd1f', 0.5, 0.0, 'worn'), 'light_red': ('#8f1510', 0.2, 0.0, 'plain'), 'light_clear': ('#dfe6e8', 0.12, 0.0, 'plain'), 'umb': ('#e8e2d2', 0.9, 0.0, 'canvas'), 'umb_g': ('#2d6b4c', 0.9, 0.0, 'canvas'),
})


# ---- every surface from a photograph (Poly Haven's CC0 scans, and those the shops already use): what each paint, plastic, wood or
# cloth looks like close up, with real rust, dirt and wear on it
def P(keys, tex, size, **o):
    for k in keys.split(): v = K.SPEC[k]; K.SPEC[k] = (v[0], v[1], v[2], 'photo', dict(tex=tex, size=size, **o))
P('st_grey st_green st_dkgreen st_black st_blue st_red st_yellow', 'green_metal_rust', 0.9, k=0.9, rust=0.62, grime=0.45, bump=0.25)
P('st_beige st_white', 'green_metal_rust', 0.9, k=0.7, rust=0.58, grime=0.5, bump=0.25)
P('st_orange', 'rusty_painted_metal', 1.5, k=0.85, rust=0.5, grime=0.5, bump=0.35)
P('bin_green bin_orange bin_grey', 'dirty_concrete', 1.1, k=0.35, grime=0.75, bump=0.08)
P('moto_red moto_white bike_teal bike_black bike_red scoot', 'green_metal_rust', 0.7, k=0.35, rust=0.30, grime=0.5, bump=0.06)
P('pole_wood', 'rough_wood', 0.8, mode='raw', grime=0.35, bump=0.9, depth=0.01); P('wood_grey', 'rough_wood', 0.6, mode='raw', along='x', grime=0.3, bump=0.8, depth=0.006); P('wood', 'weathered_planks', 0.9, k=0.9, along='x', grime=0.35, bump=0.5)
P('concrete concrete_dark', 'dirty_concrete', 1.0, mode='raw', grime=0.35, bump=0.5); P('carton', 'linen', 0.25, k=0.25, grime=0.35, bump=0.1); P('crate_a crate_b crate_c', 'dirty_concrete', 0.8, k=0.35, grime=0.55, bump=0.08)
P('tyre rubber', 'dirty_concrete', 0.5, k=0.5, grime=0.35, bump=0.25); P('seat', 'leather', 0.35, k=0.7, grime=0.2, bump=0.4); P('globe', 'dirty_concrete', 0.8, k=0.12, grime=0.3, bump=0.0); P('light_clear', 'dirty_concrete', 1.2, k=0.15, grime=0.3, bump=0.0)
P('roll_a roll_e', 'floral_jacquard', 0.35, k=0.95, grime=0.08, bump=0.4); P('roll_c roll_g', 'denim', 0.30, k=0.9, grime=0.08, bump=0.4); P('roll_b roll_d', 'linen', 0.30, k=0.9, grime=0.1, bump=0.5); K.SPEC['roll_f'] = ('#7b8f84', 0.9, 0.0, 'canvas'); P('roll_f', 'gingham_check', 0.42, mode='raw', grime=0.06, bump=0.2)
P('umb umb_g', 'linen', 0.40, k=0.7, grime=0.4, bump=0.3); P('fur_ginger fur_grey', 'curly_teddy_natural', 0.16, k=1.0, grime=0.1, bump=0.9, depth=0.004, pat=9.0); P('fur_white', 'curly_teddy_natural', 0.16, k=1.0, grime=0.12, bump=0.9, depth=0.004)
P('root', 'japanese_camphor_bark', 0.7, mode='raw', grime=0.3, bump=0.9, depth=0.008); P('soil', 'brown_mud_leaves_01', 1.1, mode='raw', grime=0.2, bump=0.9, depth=0.01); P('marble', 'marble', 0.7, k=0.8, grime=0.1, bump=0.0)
P('galv steel alu', 'metal', 0.5, k=0.7, rust=0.22, grime=0.35, bump=0.15); P('paper', 'linen', 0.5, k=0.3, grime=0.3, bump=0.1); P('bag_black', 'dirty_concrete', 0.4, k=0.4, grime=0.12, bump=0.35, depth=0.012); P('rattan', 'linen', 0.12, k=1.0, grime=0.3, bump=0.9)
K.SPEC.update({'mpaint': ('#e8e8e5', 0.24, 0.0, 'worn'), 'st_dkgrey2': ('#5b5f64', 0.4, 0.0, 'plastic'), 'mplast': ('#26282a', 0.62, 0.0, 'plastic'), 'mtyre': ('#1b1b1c', 0.92, 0.0, 'rubber'), 'malloy': ('#9b9ea2', 0.38, 0.30, 'brushed'), 'blink': ('#e0822a', 0.18, 0.0, 'plain'), 'smoke': ('#3a444b', 0.10, 0.0, 'plain')})
P('mpaint', 'green_metal_rust', 0.55, k=0.22, rust=0.10, grime=0.42, bump=0.04); P('mplast', 'leather', 0.30, k=0.45, grime=0.50, bump=0.18); P('mtyre', 'dirty_concrete', 0.35, k=0.7, grime=0.65, bump=0.35); P('malloy', 'metal', 0.35, k=0.8, rust=0.16, grime=0.45, bump=0.12); P('blink smoke', 'dirty_concrete', 0.6, k=0.12, grime=0.25, bump=0.0)
K.SPEC.update({'bsteel': ('#aeb3b8', 0.32, 0.25, 'plastic'), 'bdark': ('#3a3d41', 0.45, 0.2, 'plastic'), 'mscreen': ('#2b3238', 0.10, 0.0, 'plain'), 'mlamp': ('#0f1113', 0.16, 0.0, 'plain'), 'scoot_c': ('#2aa56f', 0.38, 0.0, 'plastic')})      # (bright parts that aren't mirrors: a mirror had only the dark road to show)
P('plate_y', 'dirty_concrete', 0.5, k=0.2, grime=0.35, bump=0.05)


def bollard():
    b = Build('Bollard'); b.cyl(0.075, 0.075, 0.74, 'st_grey', segs=16, bevel=0.018); b.cyl(0.11, 0.105, 0.02, 'st_grey', segs=16)
    b.cyl(0.077, 0.077, 0.05, 'reflect', at=(0, 0, 0.60), segs=16, caps=False); return b.done()


def rail_low():
    """the boulevard's low rail between the lawn and the road: two stubs and a beam, 2 m"""
    b = Build('RailLow')
    for x in (-0.85, 0.85): b.box((0.09, 0.09, 0.42), 'st_dkgreen', at=(x, 0, 0), bevel=0.008)
    b.box((2.0, 0.11, 0.09), 'wood_grey', at=(0, 0, 0.40), bevel=0.014); return b.done()


def fence():
    """a crossing's guard rail, 2 m"""
    b = Build('Fence')
    for x in (-0.98, 0, 0.98): b.cyl(0.027, 0.027, 1.0, 'st_grey', at=(x, 0, 0), segs=10); b.cyl(0.055, 0.05, 0.012, 'st_grey', at=(x, 0, 0), segs=10)
    for z in (0.18, 0.60, 1.0): b.tube([(-1.0, 0, z), (1.0, 0, z)], 0.024, 'st_grey', segs=8)
    return b.done()


def pole_wood():
    """a wooden power pole 8.6 m: a cross arm with insulators, a street-lamp's arm, a fuse box, a cable down its side"""
    b = Build('PoleWood'); b.cyl(0.15, 0.10, 8.6, 'pole_wood', segs=14); b.cyl(0.101, 0.101, 0.04, 'galv', at=(0, 0, 8.58), segs=12)
    for z in (7.95, 7.25):
        b.box((1.7 if z > 7.5 else 1.2, 0.09, 0.11), 'pole_wood', at=(0, -0.13, z), bevel=0.01)
        for x in ((-0.75, -0.35, 0.35, 0.75) if z > 7.5 else (-0.5, 0.5)): b.lathe([(0, 0.0), (0.012, 0.0), (0.012, 0.05), (0.045, 0.06), (0.03, 0.09), (0.045, 0.10), (0.025, 0.14), (0, 0.145)], 'porcelain_g', 10, at=(x, -0.13, z + 0.11))
        b.tube([(-0.5, -0.12, z + 0.02), (0, -0.09, z - 0.45)], 0.012, 'galv', segs=6); b.tube([(0.5, -0.12, z + 0.02), (0, -0.09, z - 0.45)], 0.012, 'galv', segs=6)
    b.box((0.32, 0.18, 0.44), 'st_grey', at=(0.02, -0.23, 3.1), bevel=0.012); b.tube([(0.10, -0.15, 3.5), (0.11, -0.12, 7.9)], 0.016, 'rubber', segs=6); b.tube([(-0.06, -0.15, 0.0), (-0.06, -0.155, 3.1)], 0.028, 'galv', segs=8)
    for z in (1.2, 2.4, 4.6, 6.0): b.cyl(0.151, 0.150, 0.03, 'galv', at=(0, 0, z), segs=14, caps=False)
    return b.done()


def lamp_globe():
    """the old twin-globe lamp of the squares, 4.3 m"""
    b = Build('LampGlobe'); b.lathe([(0, 0), (0.17, 0), (0.17, 0.05), (0.11, 0.12), (0.085, 0.5), (0.065, 0.55), (0.055, 3.6), (0.07, 3.62), (0.07, 3.72), (0.03, 3.8), (0, 3.95)], 'st_grey', 16)
    for s in (-1, 1): b.tube([(0, 0, 3.62), (s * 0.30, 0, 3.55), (s * 0.55, 0, 3.72), (s * 0.55, 0, 3.86)], 0.028, 'st_grey', segs=8, bend=0.15); b.cyl(0.07, 0.10, 0.07, 'st_grey', at=(s * 0.55, 0, 3.84), segs=12); b.ball(0.21, 'globe', (s * 0.55, 0, 4.09), sub=3)
    return b.done()


def _tub(b, rows, key, ox=0.0, oy=0.0, M=None, seg=5):
    """a body of rounded-corner sections (half width, half depth, z, corner), smooth, its floor shut"""
    V = []
    for w, d, z, r in rows:
        V.append([b.bm.verts.new((sx * (w - r) + r * math.cos(a), sy * (d - r) + r * math.sin(a), z)) for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))) for a in (math.pi / 2 * (q + k / (seg - 1)) for k in range(seg))])
    F = [b.bm.faces.new((A[i], A[(i + 1) % len(A)], B[(i + 1) % len(A)], B[i])) for A, B in zip(V, V[1:]) for i in range(len(A))] + [b.bm.faces.new(V[0][::-1]), b.bm.faces.new(V[-1])]; b._set(F, key)
    b._place([v for r in V for v in r], (ox, oy, 0), M)


def _bin(b, x, y, s, key, rz=0.0, open_=0):
    """a 360 litre wheelie bin: a tapering tub with its corners round, a folded rim, a domed lid on a hinge, a bar to pull it by, an axle"""
    M = RZ(rz); at = lambda p: tuple(Vector((x, y, 0)) + M @ Vector(p)); w, d, h = 0.31 * s, 0.37 * s, 0.95 * s
    _tub(b, [(w * 0.74, d * 0.66, 0.07, 0.05), (w * 0.80, d * 0.72, 0.10, 0.06), (w * 0.90, d * 0.86, h * 0.72, 0.06), (w * 0.95, d * 0.92, h * 0.80, 0.06), (w * 0.97, d * 0.95, h, 0.06)], key, x, y, M)
    _tub(b, [(w * 1.0, d * 0.98, h - 0.045, 0.07), (w * 1.04, d * 1.02, h - 0.04, 0.07), (w * 1.04, d * 1.02, h, 0.07)], key, x, y, M)
    vs = set(b.bm.verts); _tub(b, [(w * 1.03, d * 1.03, 0, 0.07), (w * 1.05, d * 1.06, 0.02, 0.07), (w * 1.02, d * 1.02, 0.045, 0.08), (w * 0.88, d * 0.84, 0.072, 0.10), (w * 0.5, d * 0.45, 0.085, 0.10)], key); vs = [v for v in b.bm.verts if v not in vs]
    b._place(vs, (0, -d, 0), None); b._place(vs, at((0, d, h + 0.006)), M @ RX(-13 if open_ else 0))
    b.tube([at((-w * 0.8, d * 0.96, h - 0.03)), at((-w * 0.8, d * 1.24, h + 0.01)), at((w * 0.8, d * 1.24, h + 0.01)), at((w * 0.8, d * 0.96, h - 0.03))], 0.015, key, segs=7)
    for sx in (-1, 1): b.cyl(0.02, 0.02, 0.1, key, at=at((sx * w * 0.45 - 0.05, d * 1.05, h + 0.015)), rot=M @ RY(90), segs=8); b.cyl(0.10 * s, 0.10 * s, 0.045, 'tyre', at=at((sx * w * 0.93 - 0.022, d * 0.72, 0.10 * s)), rot=M @ RY(90), segs=18, bevel=0.012); b.cyl(0.055 * s, 0.055 * s, 0.052, 'bin_grey', at=at((sx * w * 0.93 - 0.026, d * 0.72, 0.10 * s)), rot=M @ RY(90), segs=12)
    b.cyl(0.012, 0.012, w * 1.8, 'galv', at=at((-w * 0.9, d * 0.72, 0.10 * s)), rot=M @ RY(90), segs=6)
    for k in (-1, 0, 1): b.box((0.012, 0.012, h * 0.5), key, at=at((k * w * 0.42, -d * 0.775, h * 0.17)), rot=M @ RX(5.2), bevel=0.004)
    b.box((w * 0.5, 0.006, 0.07), 'st_white', at=at((0, -d * 0.925, h * 0.79)), rot=M @ RX(4))


def bin_pair():
    """two household wheelie bins, one's lid not shut, a carton beside them"""
    b = Build('BinPair'); _bin(b, -0.38, 0, 1.0, 'bin_green', 3); _bin(b, 0.36, 0.03, 1.0, 'bin_green', -5, 1); b.box((0.34, 0.24, 0.30), 'carton', at=(0.95, -0.05, 0), rot=RZ(18), bevel=0.004); return b.done()


def bin_big():
    """the street's 1100 litre container: a green tub with ribs pressed in it, a folded rim, a round grey lid on hinges with its pulls, the lifting pins, four castors"""
    b = Build('BinBig'); _tub(b, [(0.50, 0.30, 0.19, 0.06), (0.54, 0.34, 0.205, 0.07), (0.60, 0.43, 0.78, 0.08), (0.635, 0.475, 0.90, 0.08), (0.645, 0.49, 1.10, 0.08)], 'bin_green')
    _tub(b, [(0.655, 0.50, 1.055, 0.09), (0.695, 0.54, 1.06, 0.09), (0.695, 0.54, 1.10, 0.09), (0.66, 0.50, 1.115, 0.09)], 'bin_green')
    P = [(0.50 * math.cos(math.pi * k / 12), 1.125 + 0.245 * math.sin(math.pi * k / 12) ** 0.8) for k in range(13)]      # the lid: a low barrel, its ends shut, two pressed bands over it
    b.prism(P, 1.28, 'bin_grey', axis='x', bevel=0.012); b.prism([(0.525, 1.10), (0.525, 1.14), (-0.525, 1.14), (-0.525, 1.10)], 1.34, 'bin_grey', axis='x', bevel=0.012)
    for x in (-0.36, 0.0, 0.36): b.prism([(0.512 * math.cos(math.pi * k / 12), 1.13 + 0.252 * math.sin(math.pi * k / 12) ** 0.8) for k in range(13)], 0.06, 'bin_grey', axis='x', at=(x, 0, 0))
    for x in (-0.45, 0.45): b.tube([(x - 0.09, -0.51, 1.14), (x - 0.07, -0.56, 1.16), (x + 0.07, -0.56, 1.16), (x + 0.09, -0.51, 1.14)], 0.012, 'bin_grey', segs=6); b.cyl(0.022, 0.022, 0.16, 'galv', at=(x - 0.08, 0.53, 1.14), rot=RY(90), segs=8)
    for x in (-0.5, 0.5):
        for y in (-0.27, 0.27): a = 20 if y < 0 else -35; M = RZ(a); q = lambda p: tuple(Vector((x * 0.86, y, 0)) + M @ Vector(p)); b.cyl(0.095, 0.095, 0.045, 'tyre', at=q((-0.0225, 0.03, 0.095)), rot=M @ RY(90), segs=18, bevel=0.012); b.cyl(0.05, 0.05, 0.05, 'galv', at=q((-0.025, 0.03, 0.095)), rot=M @ RY(90), segs=10); [b.box((0.006, 0.05, 0.13), 'galv', at=q((sx * 0.032, 0.015, 0.075)), rot=M) for sx in (-1, 1)]; b.box((0.12, 0.12, 0.012), 'galv', at=q((0, 0, 0.195)), rot=M)
    for sx in (-1, 1): b.cyl(0.026, 0.026, 0.07, 'galv', at=(sx * 0.66 - (0 if sx > 0 else 0.07), 0, 1.0), rot=RY(90), segs=10); b.box((0.02, 0.16, 0.16), 'bin_green', at=(sx * 0.645, 0, 0.92), bevel=0.01)
    for x in (-0.44, -0.22, 0.0, 0.22, 0.44):      # the pressed ribs, front and back
        for sy in (-1, 1): b.box((0.05, 0.022, 0.56), 'bin_green', at=(x, sy * 0.385, 0.22), rot=RX(sy * -8.8), bevel=0.01)
    for x in (-0.53, 0.53): b.box((0.10, 0.006, 0.10), 'st_white', at=(x, -0.487, 0.94), rot=RX(4)); b.box((0.10, 0.008, 0.045), 'st_red', at=(x, -0.487, 0.967), rot=RX(4))
    b.cyl(0.03, 0.03, 0.03, 'st_black', at=(0.3, -0.33, 0.25), rot=RX(90), segs=10)      # the plug
    return b.done()


def bin_orange():
    """a packaging cage bin: an orange steel frame, wire mesh sides, a slotted lid, a sack inside with bottles showing"""
    b = Build('BinOrange')
    for x in (-0.36, 0.36):
        for y in (-0.26, 0.26): b.box((0.045, 0.045, 1.25), 'bin_orange', at=(x, y, 0), bevel=0.006)
    b.box((0.82, 0.62, 0.035), 'bin_orange', at=(0, 0, 1.25), bevel=0.012); b.box((0.70, 0.50, 0.03), 'bin_orange', at=(0, 0, 0.08)); b.prism([(-0.31, 1.285), (0.31, 1.285), (0.2, 1.33), (-0.2, 1.33)], 0.78, 'bin_orange', axis='x', bevel=0.006)
    for z in (0.08, 0.5, 0.98):
        for y in (-0.262, 0.262): b.box((0.70, 0.02, 0.03), 'bin_orange', at=(0, y, z))
        for x in (-0.362, 0.362): b.box((0.02, 0.50, 0.03), 'bin_orange', at=(x, 0, z))
    for y in (-0.262, 0.262):
        for k in range(13): b.box((0.007, 0.007, 0.9), 'bin_orange', at=(-0.33 + k * 0.055, y, 0.09))
    for x in (-0.362, 0.362):
        for k in range(9): b.box((0.007, 0.007, 0.9), 'bin_orange', at=(x, -0.22 + k * 0.055, 0.09))
    _tub(b, [(0.30, 0.21, 0.11, 0.09), (0.33, 0.235, 0.3, 0.1), (0.32, 0.23, 0.7, 0.1), (0.335, 0.24, 0.97, 0.08), (0.35, 0.25, 1.0, 0.06), (0.30, 0.20, 0.985, 0.08)], 'light_clear')
    for k in range(16): a = k * 2.4; r = 0.06 + 0.13 * (k % 4) / 3; M = RZ(k * 47) @ RX(70 + k * 9 % 40); b.cyl(0.033, 0.033, 0.15, ('crate_a', 'light_clear', 'crate_b', 'light_clear')[k % 4], at=(r * 1.4 * math.cos(a), r * math.sin(a), 0.98 + 0.02 * (k % 3)), rot=M, segs=8, bevel=0.012)
    b.box((0.34, 0.006, 0.24), 'st_white', at=(0, -0.275, 0.66), bevel=0.0); b.box((0.30, 0.008, 0.06), 'crate_a', at=(0, -0.275, 0.80)); return b.done()


def cabinet():
    """the pavement's electricity and phone cabinets, two together on a concrete plinth"""
    b = Build('Cabinet'); b.box((1.62, 0.46, 0.14), 'concrete_dark', at=(0, 0, 0), bevel=0.01)
    for x, w, h, k in ((-0.38, 0.80, 1.25, 'st_beige'), (0.44, 0.66, 1.02, 'st_grey')):
        b.box((w, 0.38, h), k, at=(x, 0, 0.14), bevel=0.012); b.prism([(-0.23, 0), (0.22, 0), (0.22, 0.05), (-0.23, 0.025)], w + 0.05, k, axis='x', at=(x, 0, 0.14 + h)); b.box((0.006, 0.012, h - 0.12), 'st_black', at=(x, -0.187, 0.20))
        for q in range(4): b.box((w * 0.30, 0.012, 0.012), 'st_black', at=(x - w * 0.24, -0.188, 0.14 + h - 0.16 - q * 0.03))
        b.box((0.03, 0.03, 0.12), 'steel', at=(x + 0.05, -0.20, 0.14 + h * 0.52), bevel=0.006)
    return b.done()


def _wheel(b, c, R, M, t=0.02, seg=30, spokes=9, rim='bsteel'):
    P = lambda a, r, y=0.0: tuple(Vector(c) + M @ Vector((r * math.cos(a), y, r * math.sin(a))))
    _ring(b, c, R - t, t, 'tyre', M, seg, 8); _ring(b, c, R - t * 2.1, 0.010, rim, M, 24, 6)
    for k in range(spokes * 2): a = math.pi * k / spokes; b.tube([P(a + (0.5 if k % 2 else -0.5), 0.02, 0.025 if k % 4 < 2 else -0.025), P(a, R - t * 2.1)], 0.0016, 'bsteel', segs=3, caps=False)
    b.cyl(0.020, 0.020, 0.09, 'bsteel', at=tuple(Vector(c) + M @ Vector((0, 0.045, 0))), rot=M @ RX(90), segs=10)


def _ring(b, c, R, r, key, M, seg=30, segs=8, flat=1.0):
    """a tyre or a rim: a ring about the wheel's axle (M's y)"""
    V = [[b.bm.verts.new(tuple(Vector(c) + M @ Vector(((R + r * math.cos(q)) * math.cos(a), r * flat * math.sin(q), (R + r * math.cos(q)) * math.sin(a))))) for q in [2 * math.pi * j / segs for j in range(segs)]] for a in [2 * math.pi * k / seg for k in range(seg)]]
    b._set([b.bm.faces.new((V[k][j], V[k][(j + 1) % segs], V[(k + 1) % seg][(j + 1) % segs], V[(k + 1) % seg][j])) for k in range(seg) for j in range(segs)], key, True)


def _guard(b, c, R, M, a0, a1, key, w=0.024):
    """a wheel's mudguard, a curved strip from a0 to a1 degrees"""
    n = 9; r = []
    for k in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * k / n); r.append([b.bm.verts.new(tuple(Vector(c) + M @ Vector((q * math.cos(a), y, q * math.sin(a))))) for y, q in ((-w, R + 0.004), (-w * 0.6, R + 0.014), (0, R + 0.018), (w * 0.6, R + 0.014), (w, R + 0.004))])
    F = [(r[j][i], r[j + 1][i], r[j + 1][i + 1], r[j][i + 1]) for j in range(n) for i in range(4)]; b._set([b.bm.faces.new(f) for f in F], key, True)
    b._set([b.bm.faces.new([b.bm.verts.new(v.co - (v.co - Vector(c)).normalized() * 0.002) for v in f[::-1]]) for f in F], key, True)


def _bike(b, at, rz, frame, lean=0.0, basket=False):
    M = RZ(rz) @ RX(lean); T = lambda *p: tuple(Vector(at) + M @ Vector(p)); R = 0.335; wb = 0.52; bk = 'bdark'
    for x in (-wb, wb): _wheel(b, T(x, 0, R), R, M)
    bb, st, ht, hb = (-0.05, 0, 0.29), (-0.19, 0, 0.80), (0.37, 0, 0.88), (0.415, 0, 0.72)
    for p, q, r in ((bb, st, 0.017), (st, ht, 0.016), (bb, hb, 0.021), ((-0.09, 0.02, 0.30), (-wb, 0.055, R), 0.010), ((-0.09, -0.02, 0.30), (-wb, -0.055, R), 0.010), ((-0.185, 0.015, 0.78), (-wb, 0.055, R), 0.009), ((-0.185, -0.015, 0.78), (-wb, -0.055, R), 0.009), (hb, ht, 0.022)): b.tube([T(*p), T(*q)], r, frame, segs=8)
    for y in (-0.05, 0.05): b.tube([T(0.418, y * 0.7, 0.715), T(0.455, y, 0.58), T(wb, y, R)], 0.012, frame, segs=6, bend=0.05)
    b.box((0.05, 0.10, 0.03), frame, at=T(0.418, 0, 0.695), rot=M, bevel=0.01)
    if basket: _guard(b, T(-wb, 0, R), R, M, 60, 200, frame); _guard(b, T(wb, 0, R), R, M, 20, 140, frame)
    # the stem, the bars with their grips and brake levers, a bell, the cables
    b.tube([T(*ht), T(0.352, 0, 0.98)], 0.013, 'bsteel', segs=8); b.tube([T(0.352, 0, 0.97), T(0.40, 0, 1.0)], 0.014, 'bdark', segs=8)
    b.tube([T(0.22, -0.29, 1.05), T(0.36, -0.13, 1.04), T(0.40, -0.03, 1.0), T(0.40, 0.03, 1.0), T(0.36, 0.13, 1.04), T(0.22, 0.29, 1.05)], 0.011, 'bsteel', segs=8, bend=0.05)
    for s in (-1, 1):
        b.tube([T(0.265, s * 0.245, 1.05), T(0.185, s * 0.33, 1.05)], 0.016, 'tyre', segs=8); b.tube([T(0.315, s * 0.20, 1.035), T(0.285, s * 0.30, 1.02)], 0.005, 'bsteel', segs=4); b.tube([T(0.33, s * 0.18, 1.04), T(0.45, s * 0.07, 1.03), T(0.43, s * 0.02, 0.86)], 0.0035, bk, segs=4, bend=0.06)
    b.ball(0.018, 'bsteel', T(0.375, 0.10, 1.055), sub=1); b.ball(0.026, 'bdark', T(0.47, 0, 0.90), sub=1, scale=(0.8, 1, 1)); b.ball(0.017, 'light_red', T(-0.225, 0, 0.80), sub=1)
    # the saddle: wide behind, a nose in front, its springs
    b.tube([T(*st), T(-0.215, 0, 0.90)], 0.013, 'bsteel', segs=8); secs = [(-0.35, 0.045, 0.012), (-0.33, 0.078, 0.022), (-0.26, 0.082, 0.027), (-0.18, 0.050, 0.024), (-0.09, 0.022, 0.018), (-0.06, 0.012, 0.010)]; rows = []
    for x, w, h in secs: rows.append([b.bm.verts.new(T(x, w * math.cos(2 * math.pi * k / 12), 0.925 + h * math.sin(2 * math.pi * k / 12) + (0.014 if x < -0.3 else 0))) for k in range(12)])
    F = [b.bm.faces.new((rows[j][i], rows[j][(i + 1) % 12], rows[j + 1][(i + 1) % 12], rows[j + 1][i])) for j in range(5) for i in range(12)] + [b.bm.faces.new(rows[0][::-1]), b.bm.faces.new(rows[-1])]
    import bmesh as _bm
    _bm.ops.recalc_face_normals(b.bm, faces=F); b._set(F, 'seat', True)
    for s in (-1, 1): b.tube([T(-0.31, s * 0.045, 0.915), T(-0.29, s * 0.04, 0.885), T(-0.215, 0, 0.885)], 0.005, 'bsteel', segs=4)
    # the chainring, the cranks, the pedals, the chain in its guard, the stand
    b.cyl(0.088, 0.088, 0.006, 'bdark', at=T(-0.05, 0.052, 0.29), rot=M @ RX(90), segs=22); b.cyl(0.036, 0.036, 0.012, 'bdark', at=T(-wb, 0.050, R), rot=M @ RX(90), segs=14); b.cyl(0.022, 0.022, 0.10, 'bdark', at=T(-0.05, 0.05, 0.29), rot=M @ RX(90), segs=10)
    for s in (-1, 1): b.tube([T(-0.05, s * 0.062, 0.29), T(-0.05 + s * 0.115, s * 0.075, 0.29 + s * 0.12)], 0.009, 'bsteel', segs=6); b.box((0.09, 0.075, 0.022), 'tyre', at=T(-0.05 + s * 0.115, s * 0.125, 0.279 + s * 0.12), rot=M, bevel=0.006)
    for z0, z1 in ((0.375, R + 0.036), (0.205, R - 0.036)): b.tube([T(-0.05, 0.052, z0), T(-wb, 0.052, z1)], 0.0055, bk, segs=4, caps=False)
    if basket: b.box((0.40, 0.012, 0.055), frame, at=T(-0.24, 0.066, 0.375), rot=M, bevel=0.005); b.tube([T(-0.36, 0.05, 0.32), T(-0.32, 0.17, 0.03), T(-0.36, 0.19, 0.02)], 0.008, 'bdark', segs=6, bend=0.03)
    if basket:
        X = lambda u, z: (0.44 + 0.28 * u, 0.13 + 0.035 * (z - 0.86) / 0.2)
        for z in (0.86, 0.93, 1.0, 1.07): x0, w = 0.44, 0.125 + 0.20 * (z - 0.86); x1 = 0.68 + 0.25 * (z - 0.86); b.tube([T(x0, -w, z), T(x1, -w, z), T(x1, w, z), T(x0, w, z)], 0.0055 if z > 1.05 else 0.003, bk, segs=4, closed=True, bend=0.02)
        for u in range(5): x = 0.44 + 0.24 * u / 4; e = 0.0525 * u / 4; b.tube([T(x, -0.125, 0.86), T(x + e, -0.167, 1.07)], 0.003, bk, segs=3, caps=False); b.tube([T(x, 0.125, 0.86), T(x + e, 0.167, 1.07)], 0.003, bk, segs=3, caps=False); b.tube([T(x, -0.125, 0.86), T(x, 0.125, 0.86)], 0.003, bk, segs=3, caps=False)
        for u in range(1, 5): y = -0.125 + 0.05 * u; b.tube([T(0.68, y, 0.86), T(0.7325, y * 1.33, 1.07)], 0.003, bk, segs=3, caps=False); b.tube([T(0.44, y, 0.86), T(0.44, y * 1.33, 1.07)], 0.003, bk, segs=3, caps=False)


def rack():
    """a bicycle rack: three hoops, two bikes locked to them (one's old, without its saddle right)"""
    b = Build('Rack')
    for x in (-0.75, 0, 0.75): b.tube([(x, -0.36, 0), (x, -0.36, 0.78), (x, 0.36, 0.78), (x, 0.36, 0)], 0.026, 'st_grey', segs=8, bend=0.16)
    _bike(b, (-0.65, 0.02, 0), 86, 'bike_teal', 5, True); _bike(b, (0.12, -0.05, 0), -94, 'bike_black', -6); return b.done()


def rack_share():
    """a dock of the city's hire bikes: a rail with posts and three green bikes"""
    b = Build('RackShare'); b.box((3.0, 0.30, 0.05), 'st_grey', at=(0, 0.62, 0), bevel=0.01)
    for x in (-1.1, -0.37, 0.37, 1.1): b.box((0.14, 0.20, 0.82), 'st_grey', at=(x, 0.62, 0.04), bevel=0.03); b.box((0.10, 0.012, 0.05), 'bike_teal', at=(x, 0.515, 0.70))
    for x in (-1.1, -0.37, 1.1): _bike(b, (x, -0.06, 0), 90, 'scoot', 0, True)
    return b.done()


def bike():
    b = Build('Bike'); _bike(b, (0, 0, 0), 0, 'bike_red', 11, True); return b.done()


def scooter():
    """an electric kick scooter on its stand: a grippy deck with rounded sides, mudguards over both wheels, a lit stem with its clamp, bars with a dash, a brake lever and a bell"""
    b = Build('Scooter'); M = RX(9); T = lambda *p: tuple(M @ Vector(p)); I = Vector((0, 0, 0)); c = 'scoot_c'; bk = 'mplast'
    def L(secs, key, seg=16, p=3.4):      # (a shell along x, leaning with the rest)
        rows = []; e = 2 / p
        for x, y0, z0, hw, hh in secs: rows.append([b.bm.verts.new(T(x, y0 + hw * math.copysign(abs(math.cos(a)) ** e, math.cos(a)), z0 + hh * math.copysign(abs(math.sin(a)) ** e, math.sin(a)))) for a in [2 * math.pi * k / seg for k in range(seg)]])
        F = [b.bm.faces.new((rows[j][i], rows[j][(i + 1) % seg], rows[j + 1][(i + 1) % seg], rows[j + 1][i])) for j in range(len(rows) - 1) for i in range(seg)] + [b.bm.faces.new(rows[0][::-1]), b.bm.faces.new(rows[-1])]
        import bmesh as _bm
        _bm.ops.recalc_face_normals(b.bm, faces=F); b._set(F, key, True)
    L([(-0.40, 0, 0.135, 0.045, 0.025), (-0.33, 0, 0.125, 0.078, 0.036), (-0.26, 0, 0.115, 0.086, 0.040), (0.20, 0, 0.115, 0.086, 0.040), (0.27, 0, 0.125, 0.070, 0.040), (0.33, 0, 0.165, 0.045, 0.040)], bk, 18, 4)
    b.box((0.50, 0.145, 0.004), 'mtyre', at=T(-0.03, 0, 0.154), rot=M, bevel=0.001)
    for k in range(8): b.box((0.012, 0.125, 0.003), bk, at=T(-0.24 + k * 0.06, 0, 0.1575), rot=M)
    for s in (-1, 1): b.box((0.46, 0.004, 0.022), c, at=T(-0.03, s * 0.0865, 0.105), rot=M)
    for x in (-0.455, 0.455):
        P = lambda a, r, y=0.0: T(x + r * math.cos(a), y, 0.115 + r * math.sin(a))
        _ring(b, T(x, 0, 0.115), 0.092, 0.023, 'tyre', M, 26, 10); b.cyl(0.074, 0.074, 0.030, 'bdark', at=T(x, 0.015, 0.115), rot=M @ RX(90), segs=20, bevel=0.004); b.cyl(0.040 if x > 0 else 0.022, 0.030, 0.052, 'bsteel', at=T(x, 0.026, 0.115), rot=M @ RX(90), segs=16, bevel=0.004)
        for k in range(5): a = 1.2566 * k; b.cyl(0.010, 0.010, 0.034, 'mlamp', at=P(a, 0.055, 0.017), rot=M @ RX(90), segs=8)
        _guard(b, T(x, 0, 0.115), 0.118, M, *((50, 175) if x < 0 else (15, 140)), bk, 0.032)
        for y in (-0.036, 0.036): b.tube([T(x, y, 0.115), T(x + (0.10 if x < 0 else -0.075), y, 0.165 if x < 0 else 0.25)], 0.010, bk if x < 0 else c, segs=6)
    b.box((0.03, 0.045, 0.022), 'light_red', at=T(-0.575, 0, 0.135), rot=M, bevel=0.005)
    # the neck, the stem with a strip of light, the clamp, the bars
    b.tube([T(0.30, 0, 0.165), T(0.365, 0, 0.235), T(0.375, 0, 0.27)], 0.026, bk, segs=12, bend=0.04); b.cyl(0.034, 0.034, 0.10, bk, at=T(0.378, 0, 0.235), rot=M @ RY(-7), segs=14, bevel=0.008); b.cyl(0.027, 0.025, 0.76, c, at=T(0.367, 0, 0.32), rot=M @ RY(-7), segs=14); b.cyl(0.033, 0.033, 0.055, bk, at=T(0.357, 0, 0.42), rot=M @ RY(-7), segs=14, bevel=0.006)
    b.box((0.022, 0.018, 0.075), 'bsteel', at=T(0.392, 0.012, 0.405), rot=M @ RY(-7), bevel=0.005); b.box((0.005, 0.012, 0.42), 'light_clear', at=T(0.376, 0, 0.55), rot=M @ RY(-7), bevel=0.001); b.ball(0.026, 'light_clear', T(0.305, 0, 1.0), sub=2, scale=(0.7, 1, 0.8))
    b.box((0.085, 0.075, 0.04), bk, at=T(0.268, 0, 1.065), rot=M @ RY(-7), bevel=0.014); b.box((0.055, 0.05, 0.004), 'screen_dark', at=T(0.258, 0, 1.105), rot=M @ RY(-14)); b.tube([T(0.262, -0.24, 1.085), T(0.262, 0.24, 1.085)], 0.0125, bk, segs=8)
    for s in (-1, 1): b.tube([T(0.262, s * 0.135, 1.085), T(0.262, s * 0.25, 1.085)], 0.0185, 'tyre', segs=10); b.cyl(0.021, 0.021, 0.008, bk, at=T(0.262, s * 0.250 + 0.004, 1.085), rot=M @ RX(90), segs=10)
    b.tube([T(0.285, 0.10, 1.08), T(0.305, 0.13, 1.07), T(0.30, 0.215, 1.065)], 0.006, 'bsteel', segs=5, bend=0.02); b.ball(0.017, 'bsteel', T(0.265, -0.105, 1.112), sub=1)
    b.tube([T(0.29, 0.09, 1.08), T(0.36, 0.05, 1.04), T(0.345, 0.03, 0.62), T(0.40, 0.035, 0.24)], 0.0045, bk, segs=5, bend=0.06); b.tube([T(-0.12, 0.07, 0.095), (-0.16, 0.18, 0.004)], 0.008, 'bsteel', segs=6); b.box((0.05, 0.03, 0.006), bk, at=(-0.16, 0.185, 0.0)); return b.done()


def loft(b, secs, key, seg=22, p=2.6, ax='x', caps=True):
    """a sculpted shell through sections across x (or z): (place, y, other axis' centre, half width, half height[, squareness])"""
    rows = []
    for s_ in secs:
        t, y0, c, hw, hh = s_[:5]; e = 2 / (s_[5] if len(s_) > 5 else p); row = []
        for k in range(seg):
            a = 2 * math.pi * k / seg; u, v = math.cos(a), math.sin(a); y = y0 + hw * math.copysign(abs(u) ** e, u); w = c + hh * math.copysign(abs(v) ** e, v)
            row.append(b.bm.verts.new((t, y, w) if ax == 'x' else (w, y, t)))
        rows.append(row)
    F = [b.bm.faces.new((rows[j][i], rows[j][(i + 1) % seg], rows[j + 1][(i + 1) % seg], rows[j + 1][i])) for j in range(len(rows) - 1) for i in range(seg)]
    if caps: F += [b.bm.faces.new(rows[0][::-1]), b.bm.faces.new(rows[-1])]
    import bmesh as _bm
    _bm.ops.recalc_face_normals(b.bm, faces=F); b._set(F, key, True)


def spin(b, prof, c, key, seg=30):
    """a wheel's part turned round the y axis: prof [(radius, y)] closed"""
    R = [[b.bm.verts.new((c[0] + r * math.cos(2 * math.pi * k / seg), c[1] + y, c[2] + r * math.sin(2 * math.pi * k / seg))) for r, y in prof] for k in range(seg)]; n = len(prof)
    F = [b.bm.faces.new((R[k][i], R[k][(i + 1) % n], R[(k + 1) % seg][(i + 1) % n], R[(k + 1) % seg][i])) for k in range(seg) for i in range(n)]
    import bmesh as _bm
    _bm.ops.recalc_face_normals(b.bm, faces=F); b._set(F, key, True)


def moto():
    """a big city scooter on its stand, one of the thousands parked on the pavements: a sculpted fairing, a two-level leather seat,
    black plastic below, cast wheels with brake discs, an exhaust with its heat shield, mirrors, a smoked screen, a top case"""
    b = Build('Moto'); c = 'mpaint'; bl = 'mplast'; Y = 0.0
    for x, w in ((-0.62, 0.066), (0.70, 0.058)):
        r = 0.262; spin(b, [(r - 0.075, -w * 0.8), (r - 0.03, -w), (r - 0.008, -w * 0.72), (r - 0.001, -w * 0.36), (r - 0.007, -w * 0.30), (r - 0.007, -w * 0.22), (r, -w * 0.16), (r, w * 0.16), (r - 0.007, w * 0.22), (r - 0.007, w * 0.30), (r - 0.001, w * 0.36), (r - 0.008, w * 0.72), (r - 0.03, w), (r - 0.075, w * 0.8)], (x, 0, r), 'mtyre', 32)
        spin(b, [(r - 0.074, -w * 0.82), (r - 0.066, -w * 0.82), (r - 0.066, w * 0.82), (r - 0.074, w * 0.82), (r - 0.092, w * 0.35), (r - 0.092, -w * 0.35)], (x, 0, r), 'malloy', 28); b.cyl(0.045, 0.045, w * 1.7, 'malloy', at=(x, w * 0.85, r), rot=RX(90), segs=12, bevel=0.006)
        for k in range(5): a = 2 * math.pi * k / 5 + 0.3; b.box((0.15, 0.026, 0.034), 'malloy', at=(x + 0.105 * math.cos(a), 0, r + 0.105 * math.sin(a) - 0.0), rot=RY(-math.degrees(a)), bevel=0.006)
        spin(b, [(0.115, -w - 0.006), (0.115, -w - 0.011), (0.062, -w - 0.011), (0.062, -w - 0.006)], (x, 0, r), 'bsteel', 26); b.box((0.05, 0.035, 0.085), 'st_black', at=(x - 0.10, -w - 0.01, r + 0.02), rot=RY(20), bevel=0.008)
    # the front: its mudguard over the wheel, the fork, the shield with the lamps in it
    n = 11; A = [math.radians(18 + 140 * k / (n - 1)) for k in range(n)]; rows = []
    for a in A: rows.append([b.bm.verts.new((0.70 + q * math.cos(a), y, 0.262 + q * math.sin(a))) for y, q in ((-0.082, 0.262), (-0.078, 0.292), (-0.045, 0.314), (0, 0.320), (0.045, 0.314), (0.078, 0.292), (0.082, 0.262))])
    b._set([b.bm.faces.new((rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i], rows[j][i])) for j in range(n - 1) for i in range(6)], c, True); b._set([b.bm.faces.new([b.bm.verts.new(v.co + Vector((0.70 - v.co.x, 0, 0.262 - v.co.z)) * 0.02) for v in (rows[j][i], rows[j + 1][i], rows[j + 1][i + 1], rows[j][i + 1])]) for j in range(n - 1) for i in range(6)], bl, True)
    for q in (-1, 1): b.tube([(0.70, q * 0.088, 0.262), (0.52, q * 0.088, 0.70)], 0.019, 'bsteel', segs=9)
    loft(b, [(0.36, 0, 0.385, 0.13, 0.05), (0.44, 0, 0.42, 0.185, 0.075), (0.56, 0, 0.455, 0.215, 0.095), (0.68, 0, 0.475, 0.225, 0.115), (0.80, 0, 0.475, 0.215, 0.125), (0.90, 0, 0.455, 0.19, 0.115), (0.99, 0, 0.425, 0.15, 0.085), (1.05, 0, 0.40, 0.10, 0.05)], c, 26, 2.8, 'z')
    loft(b, [(0.30, 0, 0.335, 0.20, 0.035), (0.42, 0, 0.325, 0.235, 0.045), (0.62, 0, 0.345, 0.245, 0.05), (0.84, 0, 0.355, 0.235, 0.05), (0.96, 0, 0.36, 0.20, 0.045)], bl, 20, 3.4, 'z')
    loft(b, [(0.52, 0, 0.785, 0.150, 0.058), (0.590, 0, 0.785, 0.146, 0.054), (0.606, 0, 0.785, 0.128, 0.046), (0.611, 0, 0.785, 0.110, 0.040)], 'mlamp', 28, 3.0)      # (one lamp across the front: two lenses and a strip of daylight behind one dark cover)
    for q in (-1, 1):
        b.cyl(0.030, 0.034, 0.012, 'light_clear', at=(0.607, q * 0.062, 0.785), rot=RZ(q * 5) @ RY(86), segs=18, bevel=0.003)
        b.tube([(0.612, 0, 0.832), (0.611, q * 0.07, 0.836), (0.594, q * 0.135, 0.822)], 0.0045, 'light_clear', segs=5, bend=0.02); loft(b, [(0.53, q * 0.185, 0.835, 0.030, 0.014), (0.562, q * 0.170, 0.845, 0.034, 0.015)], 'blink', 10, 2.3)
        b.box((0.20, 0.012, 0.018), bl, at=(0.47, q * 0.222, 0.62), rot=RY(-60), bevel=0.004)
    b.prism([(0.585, 0.56), (0.600, 0.56), (0.600, 0.66), (0.590, 0.68), (0.578, 0.66)], 0.20, bl, axis='y', bevel=0.004)
    Y_ = [-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1]      # (the screen: curved round, its top an arc, its edge rubbed white by the years)
    S = [[b.bm.verts.new((0.515 - 0.17 * t - 0.055 * y * y, y * (0.165 - 0.035 * t) * (1 - 0.32 * max(0, t - 0.7) / 0.3 * abs(y) ** 3), 0.97 + 0.31 * t * (1 - 0.16 * t * y * y))) for y in Y_] for t in (0, 0.2, 0.4, 0.6, 0.8, 0.92, 1)]
    F = [(S[j][i], S[j][i + 1], S[j + 1][i + 1], S[j + 1][i]) for j in range(6) for i in range(8)]; b._set([b.bm.faces.new(f) for f in F], 'mscreen', True); b._set([b.bm.faces.new([b.bm.verts.new(v.co - Vector((0.005, 0, 0))) for v in f[::-1]]) for f in F], 'mscreen', True)
    b.tube([tuple(v.co - Vector((0.002, 0, 0))) for v in [r[0] for r in S] + S[-1][1:-1] + [r[-1] for r in S[::-1]]], 0.0035, 'st_dkgrey2', segs=5, bend=0.0)
    for q in (-1, 1): b.ball(0.009, 'bsteel', (0.497, q * 0.10, 1.0), sub=1)
    # (the fairing's panel joints and the dark stripe along its sides and the tail's)
    for q in (-1, 1): b.tube([(0.556, q * 0.05, 0.93), (0.592, q * 0.055, 0.83), (0.606, q * 0.04, 0.72)], 0.0035, bl, segs=4); b.tube([(-0.30, q * 0.178, 0.60), (-0.52, q * 0.193, 0.655), (-0.76, q * 0.176, 0.70), (-0.95, q * 0.125, 0.745)], 0.008, 'st_dkgrey2', segs=5, bend=0.02); b.tube([(-0.28, q * 0.168, 0.52), (-0.50, q * 0.188, 0.56), (-0.76, q * 0.168, 0.635)], 0.0035, bl, segs=4, bend=0.02)
    # the bars, the dials, the mirrors
    loft(b, [(0.27, 0, 1.035, 0.09, 0.028), (0.33, 0, 1.055, 0.13, 0.042), (0.42, 0, 1.055, 0.12, 0.042), (0.47, 0, 1.03, 0.08, 0.025)], bl, 16, 2.6); b.box((0.075, 0.15, 0.012), 'screen_dark', at=(0.325, 0, 1.094), rot=RY(-14), bevel=0.004)
    for q in (-1, 1):
        b.tube([(0.36, q * 0.10, 1.05), (0.34, q * 0.24, 1.065), (0.29, q * 0.375, 1.055)], 0.013, 'bsteel', segs=8); b.tube([(0.325, q * 0.255, 1.063), (0.288, q * 0.38, 1.055)], 0.019, 'mtyre', segs=10); b.box((0.05, 0.05, 0.045), bl, at=(0.345, q * 0.215, 1.04), bevel=0.01); b.tube([(0.385, q * 0.215, 1.06), (0.375, q * 0.35, 1.045)], 0.006, 'bsteel', segs=6)
        b.tube([(0.36, q * 0.20, 1.08), (0.40, q * 0.27, 1.20), (0.40, q * 0.32, 1.255)], 0.007, 'st_black', segs=6); loft(b, [(0.385, q * 0.335, 1.29, 0.062, 0.038), (0.41, q * 0.335, 1.29, 0.060, 0.036), (0.43, q * 0.33, 1.288, 0.035, 0.02)], bl, 14, 2.6); b.box((0.004, 0.106, 0.060), 'screen_dark', at=(0.383, q * 0.335, 1.26), bevel=0.0)
    # the tunnel and the boards for the feet, the rear body, the seat
    loft(b, [(-0.30, 0, 0.40, 0.115, 0.13), (-0.10, 0, 0.375, 0.10, 0.115), (0.12, 0, 0.36, 0.095, 0.105), (0.32, 0, 0.38, 0.11, 0.13)], c, 18, 3.0); loft(b, [(-0.26, 0, 0.255, 0.20, 0.035), (-0.16, 0, 0.25, 0.235, 0.032), (0.18, 0, 0.255, 0.235, 0.032), (0.36, 0, 0.31, 0.20, 0.05)], bl, 20, 4.0)
    for q in (-1, 1): b.box((0.34, 0.10, 0.008), 'mtyre', at=(0.02, q * 0.165, 0.285), bevel=0.002)
    loft(b, [(-0.20, 0, 0.54, 0.125, 0.13), (-0.32, 0, 0.555, 0.175, 0.145), (-0.52, 0, 0.60, 0.19, 0.125), (-0.74, 0, 0.665, 0.175, 0.10), (-0.92, 0, 0.72, 0.135, 0.072), (-1.03, 0, 0.75, 0.085, 0.04)], c, 26, 2.7); loft(b, [(-0.24, 0, 0.42, 0.13, 0.07), (-0.44, 0, 0.45, 0.165, 0.07), (-0.68, 0, 0.545, 0.15, 0.055), (-0.86, 0, 0.625, 0.11, 0.035)], bl, 18, 3.0)
    loft(b, [(-0.13, 0, 0.705, 0.075, 0.022), (-0.20, 0, 0.725, 0.125, 0.045), (-0.34, 0, 0.735, 0.165, 0.052), (-0.48, 0, 0.748, 0.172, 0.055), (-0.54, 0, 0.785, 0.165, 0.062), (-0.60, 0, 0.805, 0.160, 0.058), (-0.78, 0, 0.822, 0.140, 0.050), (-0.90, 0, 0.822, 0.095, 0.028)], 'seat', 24, 3.0)
    for q in (-1, 1): b.tube([(-0.62, q * 0.172, 0.765), (-0.80, q * 0.178, 0.80), (-1.00, q * 0.13, 0.835), (-1.06, 0, 0.84)], 0.012, 'bsteel', segs=8, bend=0.05); b.box((0.16, 0.010, 0.016), 'bsteel', at=(-0.62, q * 0.193, 0.60), rot=RY(16), bevel=0.003)
    loft(b, [(-1.055, 0, 0.745, 0.082, 0.030), (-1.03, 0, 0.745, 0.100, 0.038)], 'light_red', 16, 2.8); 
    for q in (-1, 1): loft(b, [(-1.025, q * 0.125, 0.735, 0.022, 0.016), (-0.985, q * 0.135, 0.735, 0.026, 0.02)], 'blink', 10, 2.3)
    b.prism([(-0.90, 0.63), (-0.86, 0.63), (-1.00, 0.36), (-1.04, 0.36)], 0.17, bl, axis='y', bevel=0.006); b.box((0.008, 0.185, 0.155), 'plate_y', at=(-1.028, 0, 0.375), rot=RY(27)); 
    SEG = {0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abfgcd'}; ca, sa = math.cos(math.radians(27)), math.sin(math.radians(27))
    def bar(y, h, w, t):      # (a stroke of a digit, on the plate's own face)
        o = Vector((-1.028 - 0.0052 * ca + h * sa, y, 0.375 + 0.0052 * sa + h * ca)); U = Vector((sa, 0, ca)); Y = Vector((0, 1, 0)); f = b.bm.faces.new([b.bm.verts.new(o + Y * a * w / 2 + U * c_ * t / 2) for a, c_ in ((1, -1), (-1, -1), (-1, 1), (1, 1))]); f.normal_update()
        if f.normal.x > 0: f.normal_flip()
        b._set([f], 'mtyre', False)
    for row, (h0, D) in enumerate(((0.086, (6, 1, 4)), (0.022, (2, 7, 5, 8)))):      # (its number, two rows)
        n = len(D); w, h, t = 0.022, 0.044, 0.0065
        for i_, d in enumerate(D):
            y = -((i_ - (n - 1) / 2) * 0.038)
            for c_ in SEG[d]:
                if c_ in 'agd': bar(y, h0 + {'a': h, 'g': h / 2, 'd': 0}[c_], w, t)
                else: bar(y - (w / 2 if c_ in 'bc' else -w / 2), h0 + (0.75 * h if c_ in 'bf' else 0.25 * h), t, h / 2 + t)
    # the engine's case on the left, the exhaust on the right, the shock absorbers, the stand
    loft(b, [(-0.72, 0.155, 0.27, 0.030, 0.075), (-0.64, 0.155, 0.28, 0.040, 0.100), (-0.40, 0.16, 0.30, 0.040, 0.085), (-0.24, 0.155, 0.31, 0.036, 0.090), (-0.18, 0.15, 0.31, 0.022, 0.060)], 'malloy', 18, 3.2); b.cyl(0.055, 0.055, 0.02, bl, at=(-0.27, 0.215, 0.31), rot=RX(90), segs=16, bevel=0.005); b.box((0.30, 0.06, 0.10), bl, at=(-0.60, 0.15, 0.39), bevel=0.02)
    b.tube([(-0.12, -0.10, 0.27), (-0.26, -0.15, 0.22), (-0.42, -0.165, 0.25)], 0.020, 'bsteel', segs=8, bend=0.05); loft(b, [(-0.40, -0.175, 0.255, 0.034, 0.040), (-0.46, -0.178, 0.268, 0.050, 0.062), (-0.80, -0.185, 0.345, 0.052, 0.066), (-0.86, -0.185, 0.358, 0.036, 0.046)], 'st_black', 18, 2.5); b.prism([(-0.48, 0.255), (-0.78, 0.325), (-0.79, 0.395), (-0.49, 0.325)], 0.008, 'bsteel', axis='y', at=(0, -0.240, 0), bevel=0.002); b.cyl(0.018, 0.018, 0.03, 'mtyre', at=(-0.855, -0.185, 0.358), rot=RY(-90), segs=10)
    for q in (-1, 1):
        b.tube([(-0.66, q * 0.115, 0.30), (-0.60, q * 0.125, 0.56)], 0.013, 'bsteel', segs=7)
        for k in range(7): t = k / 6; b.cyl(0.028, 0.028, 0.012, bl, at=(-0.655 + 0.05 * t, q * (0.116 + 0.008 * t), 0.34 + 0.17 * t), rot=RY(13), segs=10)
    b.tube([(-0.10, 0.12, 0.23), (-0.16, 0.24, 0.012), (-0.22, 0.25, 0.012)], 0.012, 'st_black', segs=7, bend=0.03)
    # the top case on its rack
    loft(b, [(0.865, 0, -0.93, 0.165, 0.135), (0.885, 0, -0.93, 0.195, 0.165), (0.985, 0, -0.935, 0.215, 0.185)], bl, 24, 3.6, 'z'); loft(b, [(0.988, 0, -0.935, 0.219, 0.189), (1.05, 0, -0.93, 0.215, 0.182), (1.125, 0, -0.92, 0.185, 0.150), (1.155, 0, -0.915, 0.12, 0.095)], c, 24, 3.4, 'z'); b.box((0.012, 0.26, 0.035), 'light_red', at=(-1.122, 0, 1.0), bevel=0.004); b.box((0.02, 0.06, 0.03), 'bsteel', at=(-1.118, 0, 0.955), bevel=0.004)
    return b.done()


def kiosk():
    """a little street kiosk: an orange-brown steel booth, a hatch with a counter and its flap up, a fridge, papers on a rack"""
    b = Build('Kiosk'); w, d, h = 2.5, 1.9, 2.45; b.box((w + 0.2, d + 0.2, 0.12), 'concrete_dark', at=(0, 0, 0), bevel=0.01)
    b.box((w, 0.07, h), 'st_orange', at=(0, d / 2, 0.12)); b.box((0.07, d, h), 'st_orange', at=(-w / 2, 0, 0.12)); b.box((0.07, d, h), 'st_orange', at=(w / 2, 0, 0.12)); b.box((w, 0.07, 0.98), 'st_orange', at=(0, -d / 2, 0.12)); b.box((w, 0.07, 0.42), 'st_orange', at=(0, -d / 2, 2.15))
    for x in (-1.0, -0.5, 0, 0.5, 1.0): b.box((0.05, 0.03, 0.9), 'st_orange', at=(x, -d / 2 - 0.045, 0.15), bevel=0.006)
    b.box((w + 0.5, d + 0.5, 0.12), 'st_white', at=(0, 0, h + 0.12), bevel=0.03); b.box((w - 0.4, 0.10, 0.52), 'st_white', at=(0, -d / 2 - 0.12, h + 0.24), bevel=0.02)
    b.box((w - 0.16, 0.46, 0.05), 'wood', at=(0, -d / 2 - 0.10, 1.10), bevel=0.008); b.box((w - 0.1, 0.92, 0.035), 'st_orange', at=(0, -d / 2 - 0.42, 2.14), rot=RX(10), bevel=0.006)
    b.box((w - 0.15, d - 0.2, 0.02), 'screen_dark', at=(0, 0, 2.2)); b.box((w - 0.2, 0.30, 0.03), 'wood_grey', at=(0, d / 2 - 0.2, 1.45)); b.box((w - 0.2, 0.30, 0.03), 'wood_grey', at=(0, d / 2 - 0.2, 1.80))
    for z in (1.48, 1.83):
        for k in range(15): b.box((0.10, 0.12, rg.uniform(0.16, 0.26)), ('roll_a', 'roll_b', 'roll_d', 'roll_e', 'roll_c')[int(rg.integers(5))], at=(-1.05 + k * 0.15, d / 2 - 0.2, z), bevel=0.01)
    for k in range(7): b.box((0.16, 0.14, 0.12), ('roll_d', 'roll_a', 'roll_f', 'roll_e')[k % 4], at=(-1.0 + k * 0.33, -d / 2 - 0.02, 1.15), bevel=0.008)
    b.box((0.62, 0.55, 1.75), 'moto_white', at=(w / 2 + 0.42, -0.45, 0), bevel=0.02); b.box((0.52, 0.02, 1.45), 'screen_dark', at=(w / 2 + 0.42, -0.735, 0.2))
    for q in range(4):
        for k in range(5): b.cyl(0.036, 0.036, 0.17, ('roll_a', 'roll_e', 'roll_d', 'roll_c')[q], at=(w / 2 + 0.22 + k * 0.10, -0.755, 0.28 + q * 0.33), segs=8, bevel=0.008)
    for q in range(5): b.box((0.85, 0.02, 0.24), 'roll_b' if q % 2 else 'paper', at=(-w / 2 - 0.05, -0.30, 0.35 + q * 0.30), rot=RZ(90) @ RX(12))
    return b.done()


def _canopy(b, x, y, R, z0, z1, key, ribs=8, sub=5):
    """an umbrella's cloth: pulled tight on its ribs, hanging a little between them, a valance cut in waves"""
    n = ribs * sub; V = []; sag = lambda i: math.sin(math.pi * (i % sub) / sub)
    for t in (0.04, 0.3, 0.55, 0.8, 1.0): V.append([b.bm.verts.new((x + R * t * (1 - 0.085 * sag(i) * t) * math.cos(6.28319 * i / n), y + R * t * (1 - 0.085 * sag(i) * t) * math.sin(6.28319 * i / n), z1 + (z0 - z1) * t ** 1.25 - 0.05 * sag(i) * t * (1.25 - t))) for i in range(n)])
    for dz, o in ((-0.10, 1.0), (-0.155, 1.008)): V.append([b.bm.verts.new((x + R * o * (1 - 0.085 * sag(i)) * math.cos(6.28319 * i / n), y + R * o * (1 - 0.085 * sag(i)) * math.sin(6.28319 * i / n), z0 + dz - 0.0125 * sag(i) - (0.03 * abs(math.sin(math.pi * 2 * i / sub)) if dz < -0.12 else 0))) for i in range(n)])
    b._set([b.bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for A, B in zip(V, V[1:]) for i in range(n)] + [b.bm.faces.new(V[0])], key)
    b.lathe([(0.05, 0), (0.06, 0.03), (0.02, 0.07), (0, 0.09)], 'wood', 10, at=(x, y, z1 - 0.01))
    for k in range(ribs): a = 6.28319 * k / ribs; c, q = math.cos(a), math.sin(a); b.tube([(x + 0.03 * c, y + 0.03 * q, z1 - 0.03), (x + R * 0.99 * c, y + R * 0.99 * q, z0 - 0.012)], 0.007, 'wood', segs=4)


def cafe():
    """a café table on the pavement: a round table, two chairs, a sun umbrella, cups and a sugar jar"""
    b = Build('Cafe'); b.cyl(0.36, 0.36, 0.03, 'marble', at=(0, 0, 0.72), segs=26, bevel=0.008); b.cyl(0.03, 0.03, 0.70, 'st_black', at=(0, 0, 0.02), segs=10); b.cyl(0.22, 0.20, 0.03, 'st_black', segs=20)
    for s in (-1, 1):
        X = lambda x, y, z: (s * (0.62 + x), y, z)
        b.box((0.42, 0.42, 0.03), 'rattan', at=X(0.10, 0, 0.45), bevel=0.012); b.tube([X(0.30, -0.19, 0.46), X(0.36, -0.19, 0.88), X(0.36, 0.19, 0.88), X(0.30, 0.19, 0.46)], 0.014, 'wood', segs=6, bend=0.10); b.box((0.02, 0.32, 0.22), 'rattan', at=X(0.345, 0, 0.62), rot=RY(s * 8))
        for x in (-0.08, 0.28):
            for y in (-0.18, 0.18): b.tube([X(x, y, 0.45), X(x * 1.12, y * 1.08, 0)], 0.013, 'wood', segs=6)
        b.cyl(0.03, 0.036, 0.07, 'st_white', at=(s * 0.17, -0.07, 0.75), segs=12); b.cyl(0.06, 0.06, 0.008, 'st_white', at=(s * 0.17, -0.07, 0.75), segs=14)
    b.cyl(0.035, 0.03, 0.12, 'light_clear', at=(0.02, 0.16, 0.75), segs=10)
    b.cyl(0.24, 0.22, 0.09, 'concrete', at=(0.05, 0.60, 0), segs=18); b.cyl(0.022, 0.022, 2.5, 'wood', at=(0.05, 0.60, 0.05), segs=8); _canopy(b, 0.05, 0.60, 1.32, 2.28, 2.70, 'umb')
    for k in range(8): a = math.pi * k / 4; b.tube([(0.05, 0.60, 2.2), (0.05 + 0.78 * math.cos(a), 0.60 + 0.78 * math.sin(a), 2.42)], 0.006, 'st_black', segs=4)
    return b.done()


def hoard():
    """a building site's hoarding, one panel 2.4 x 2.3 m of ribbed sheet with its posts and concrete foot"""
    b = Build('Hoard'); n = 24; P = []
    for k in range(n + 1): P.append((-1.2 + 2.4 * k / n, 0.018 if k % 2 else -0.018))
    b.prism(P + [(x, y + 0.012) for x, y in reversed(P)], 2.2, 'st_white', axis='z', at=(0, 0, 1.18))
    for x in (-1.18, 1.18): b.box((0.06, 0.06, 2.36), 'st_grey', at=(x, 0.06, 0))
    for z in (0.35, 2.0): b.box((2.4, 0.04, 0.06), 'st_grey', at=(0, 0.05, z))
    b.box((0.70, 0.36, 0.30), 'concrete_dark', at=(-1.0, 0.24, 0), bevel=0.02); b.box((2.4, 0.03, 0.10), 'st_yellow', at=(0, -0.02, 0.03)); return b.done()


def _cat(b, at, rz, fur, lie):
    M = RZ(rz); T = lambda *p: tuple(Vector(at) + M @ Vector(p)); w = 'fur_white'
    def ell(p, r, k):
        vs = b.ball(1.0, k, (0, 0, 0), sub=2, scale=r); b._place(vs, T(*p), M)
    if lie:
        ell((0, 0, 0.09), (0.20, 0.10, 0.09), fur); ell((-0.12, 0.01, 0.09), (0.11, 0.10, 0.085), fur); ell((0.20, -0.02, 0.12), (0.075, 0.065, 0.06), fur); h = (0.20, -0.02, 0.12)
        b.tube([T(-0.20, 0.04, 0.05), T(-0.24, -0.08, 0.03), T(-0.10, -0.14, 0.03), T(0.02, -0.13, 0.03)], 0.019, fur, segs=7, bend=0.05); ell((0.16, -0.09, 0.03), (0.07, 0.025, 0.022), w); ell((0.14, 0.07, 0.03), (0.07, 0.025, 0.022), w)
    else:
        ell((-0.03, 0, 0.12), (0.12, 0.085, 0.12), fur); ell((0.03, 0, 0.21), (0.075, 0.068, 0.12), fur); ell((0.075, 0, 0.19), (0.045, 0.05, 0.09), w); ell((0.07, 0, 0.345), (0.065, 0.06, 0.055), fur); h = (0.07, 0, 0.345)
        for s in (-1, 1): b.tube([T(0.08, s * 0.035, 0.18), T(0.095, s * 0.035, 0.01)], 0.017, w, segs=7); ell((0.11, s * 0.035, 0.014), (0.03, 0.019, 0.014), w); ell((-0.02, s * 0.08, 0.07), (0.075, 0.035, 0.065), fur)
        b.tube([T(-0.12, 0.02, 0.04), T(-0.18, 0.10, 0.025), T(-0.06, 0.15, 0.025), T(0.04, 0.12, 0.025)], 0.016, fur, segs=7, bend=0.05)
    ell((h[0] + 0.055, h[1], h[2] - 0.015), (0.027, 0.028, 0.020), w)
    for s in (-1, 1): b.cyl(0.024, 0.002, 0.045, fur, at=T(h[0] - 0.005, h[1] + s * 0.034, h[2] + 0.04), segs=4, rot=M @ RX(-s * 14)); ell((h[0] + 0.052, h[1] + s * 0.026, h[2] + 0.008), (0.008, 0.008, 0.009), 'st_black')


def cat_sit(): b = Build('CatSit'); _cat(b, (0, 0, 0), -90, 'fur_grey', False); return b.done()
def cat_lie(): b = Build('CatLie'); _cat(b, (0, 0, 0), -90, 'fur_ginger', True); return b.done()


def crates():
    """crates and cartons a shop left by the wall"""
    b = Build('Crates')
    def cr(x, y, z, rz, k):
        M = RZ(rz); T = lambda *p: tuple(Vector((x, y, z)) + M @ Vector(p)); b.box((0.56, 0.38, 0.015), k, at=T(0, 0, 0), rot=M)
        for sx in (-1, 1): b.box((0.015, 0.38, 0.06), k, at=T(sx * 0.275, 0, 0.21), rot=M); b.box((0.015, 0.38, 0.13), k, at=T(sx * 0.275, 0, 0.0), rot=M)
        for sy in (-1, 1):
            for z0 in (0.0, 0.10, 0.20): b.box((0.56, 0.015, 0.065), k, at=T(0, sy * 0.185, z0), rot=M)
            for sx in (-0.27, 0, 0.27): b.box((0.03, 0.016, 0.27), k, at=T(sx, sy * 0.186, 0), rot=M)
    for k, (z, rz, c) in enumerate(((0, 2, 'crate_a'), (0.28, -4, 'crate_b'), (0.56, 3, 'crate_a'), (0.84, -9, 'crate_c'))): cr(-0.35, 0, z, rz, c)
    cr(0.36, 0.02, 0, 12, 'crate_b'); b.box((0.44, 0.34, 0.32), 'carton', at=(0.36, 0.0, 0.28), rot=RZ(-7), bevel=0.004); b.box((0.30, 0.24, 0.20), 'carton', at=(0.32, 0.02, 0.60), rot=RZ(24), bevel=0.004); b.box((0.66, 0.05, 0.86), 'carton', at=(0.95, 0.12, 0), rot=RX(-12), bevel=0.003); return b.done()


def bags():
    """rubbish bags tied at the neck, creased and slumped, and flattened cartons put out for the night"""
    b = Build('Bags')
    for x, y, r, s in ((-0.32, 0, 0.30, 1), (0.22, 0.06, 0.34, 2), (-0.05, -0.30, 0.24, 3), (-0.36, -0.36, 0.2, 4)):
        ph = [rg.uniform(0, 6.28) for _ in range(6)]; n, m = 34, 15; V = []; lean = (rg.uniform(-0.12, 0.12), rg.uniform(-0.12, 0.12))
        for j in range(m + 1):
            t = j / m; z = r * 1.62 * t; R = r * (0.80 + 0.5 * t - 0.25 * t * t if t < 0.42 else 1.0 * math.cos((t - 0.42) / 0.58 * 1.43) ** 0.75); R = r * max(0.10, min(1.05, R / r)) if t < 0.97 else r * 0.11
            row = []
            for i in range(n):
                a = 6.28319 * i / n; fold = (abs(math.sin(a * 5 + ph[0] + t * 1.2)) - 0.5) * 0.10 * t ** 1.5 + (abs(math.sin(a * 9 + ph[1])) - 0.5) * 0.10 * t ** 3; lump = 0.07 * math.sin(a * 2 + ph[2] + t * 4) * math.sin(t * 5 + ph[3]) + 0.05 * math.sin(a * 4 + ph[4] - t * 7) * (1 - t)
                q = R * (1 + (fold + lump) * 1.15); row.append(b.bm.verts.new((x + q * math.cos(a) + lean[0] * z, y + q * math.sin(a) * 0.95 + lean[1] * z, z)))
            V.append(row)
        for h, k in ((0.035, 0.22), (0.07, 0.30), (0.10, 0.34)):      # the gathered top above the knot
            V.append([b.bm.verts.new((x + lean[0] * r * 1.7 + r * k * (1 + 0.45 * math.sin(i * 2.9 + ph[5])) * math.cos(6.28319 * i / n), y + lean[1] * r * 1.7 + r * k * 0.7 * (1 + 0.45 * math.sin(i * 2.9 + ph[5])) * math.sin(6.28319 * i / n), r * 1.62 + h * r / 0.3)) for i in range(n)])
        b._set([b.bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i])) for A, B in zip(V, V[1:]) for i in range(n)], 'bag_black')
    for x, y, w, d, z, a in ((0.78, 0.0, 0.75, 0.5, 0, 20), (0.74, 0.03, 0.6, 0.42, 0.014, -8), (0.84, -0.04, 0.5, 0.36, 0.028, 41)): M = RZ(a); b.box((w, d, 0.007), 'carton', at=(x, y, z), rot=M); b.box((w, 0.16, 0.005), 'carton', at=tuple(Vector((x, y, z)) + M @ Vector((0, d / 2 + 0.07, 0.006))), rot=M @ RX(9)); b.box((w, 0.045, 0.002), 'wood_grey', at=(x, y, z + 0.0075), rot=M)
    return b.done()


def ad_pillar():
    """a round advertising column, 3 m, a green cap (its posters are the game's decals)"""
    b = Build('AdPillar'); b.cyl(0.64, 0.62, 0.30, 'st_dkgreen', segs=28, bevel=0.02); b.cyl(0.56, 0.56, 2.15, 'paper', at=(0, 0, 0.30), segs=32, caps=False); b.lathe([(0.56, 2.42), (0.70, 2.46), (0.70, 2.56), (0.60, 2.62), (0.40, 2.84), (0.12, 2.96), (0.05, 3.0), (0.06, 3.08), (0, 3.14)], 'st_dkgreen', 28); return b.done()


def bus_stop():
    """a bus shelter 3.8 m: round steel posts on plates, rails that hold the glass (BusStop_g), an arched roof with a gutter and a light, a bench of steel slats, a lit poster case"""
    b = Build('BusStop'); w, d = 3.8, 1.35; Y = d / 2 - 0.1
    for x in (-w / 2 + 0.08, -0.62, 0.62, w / 2 - 0.08): b.cyl(0.038, 0.038, 2.42, 'st_black', at=(x, Y, 0), segs=12); b.box((0.17, 0.17, 0.014), 'st_black', at=(x, Y, 0), bevel=0.004); [b.cyl(0.011, 0.011, 0.024, 'galv', at=(x + sx * 0.06, Y + sy * 0.06, 0), segs=6) for sx in (-1, 1) for sy in (-1, 1)]; b.tube([(x, Y, 2.30), (x, Y - 0.25, 2.46), (x, -d / 2 - 0.02, 2.50)], 0.026, 'st_black', segs=8, bend=0.2)
    P = [(Y + 0.16, 2.47), (0.3, 2.535), (-0.1, 2.56), (-0.45, 2.55), (-d / 2 - 0.1, 2.50)]; b.prism(P + [(y, z + 0.035) for y, z in reversed(P)], w, 'st_grey', axis='x')
    b.box((w + 0.02, 0.05, 0.08), 'st_black', at=(0, -d / 2 - 0.11, 2.475), bevel=0.01); b.box((w + 0.02, 0.07, 0.07), 'st_black', at=(0, Y + 0.18, 2.44), bevel=0.01); b.box((1.5, 0.10, 0.03), 'globe', at=(-0.4, 0.0, 2.505))
    for z in (0.36, 2.26): b.box((w - 0.16, 0.035, 0.045), 'st_black', at=(0, Y, z))
    b.box((0.16, 1.24, 1.95), 'st_black', at=(w / 2 - 0.10, -0.02, 0.32), bevel=0.02); b.box((0.10, 0.9, 0.32), 'st_black', at=(w / 2 - 0.10, -0.02, 0))
    for s in (-1, 1): b.box((0.01, 1.08, 1.74), 'globe', at=(w / 2 - 0.10 + s * 0.083, -0.02, 0.42))
    for k in range(6): b.box((2.2, 0.045, 0.022), 'galv', at=(-0.55, 0.06 + k * 0.062, 0.46 + (0.012 if k in (0, 5) else 0)), bevel=0.005)
    for x in (-1.45, -0.55, 0.35): b.tube([(x, 0.38, 0), (x, 0.38, 0.43), (x, 0.05, 0.44)], 0.022, 'st_black', segs=8, bend=0.05); b.box((0.12, 0.12, 0.01), 'st_black', at=(x, 0.38, 0))
    for x in (-1.0, -0.1): b.tube([(x, 0.06, 0.47), (x, 0.06, 0.64), (x, 0.36, 0.64), (x, 0.36, 0.47)], 0.012, 'galv', segs=6, bend=0.05)
    b.box((0.58, 0.02, 0.82), 'st_black', at=(-1.25, Y - 0.05, 1.12), bevel=0.006); b.box((0.52, 0.006, 0.76), 'paper', at=(-1.25, Y - 0.063, 1.15))      # the timetable's case
    for q in range(9): b.box((0.44, 0.003, 0.012 if q % 3 else 0.03), 'st_blue' if q % 3 == 0 else 'mplast', at=(-1.25, Y - 0.068, 1.86 - q * 0.078))
    return b.done()


def bus_glass():
    """the shelter's panes (the game gives them glass)"""
    b = Build('BusStop_g')
    for x in (-1.215, 0.0, 1.215): b.box((1.12, 0.010, 1.84), 'light_clear', at=(x, 0.575, 0.41))
    return b.done()


def stop_post():
    b = Build('StopPost'); b.cyl(0.035, 0.035, 2.9, 'st_grey', segs=10); b.box((0.46, 0.03, 0.62), 'st_yellow', at=(0, -0.045, 2.2), bevel=0.006); b.box((0.34, 0.03, 0.46), 'st_white', at=(0, -0.045, 1.35), bevel=0.004); return b.done()


def planter():
    """a big round concrete planter with a straggling shrub"""
    b = Build('Planter'); b.lathe([(0, 0), (0.44, 0), (0.56, 0.10), (0.62, 0.52), (0.62, 0.58), (0.55, 0.58), (0.52, 0.50), (0, 0.50)], 'concrete', 26); b.cyl(0.52, 0.52, 0.02, 'soil', at=(0, 0, 0.49), segs=22)
    for k in range(120):
        a, e = rg.uniform(0, 6.28), rg.uniform(0.25, 1.45); L = rg.uniform(0.35, 0.75); p = Vector((0.18 * math.cos(a), 0.18 * math.sin(a), 0.52)); q = p + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * L; s = rg.uniform(0.05, 0.10); u = Vector((-math.sin(a), math.cos(a), 0)) * s; m = (p * 0.35 + q * 0.65) + Vector((0, 0, 0.05))
        vs = [b.bm.verts.new(v) for v in (p, m + u, q, m - u)]; b._set([b.bm.faces.new((vs[0], vs[1], vs[2])), b.bm.faces.new((vs[0], vs[2], vs[3]))], 'leaf' if k % 3 else 'leaf_olive', False)
    return b.done()


def rolls():
    """the fabric shops' street stand: rolls of cloth leaning in a timber frame and lying on trestles"""
    b = Build('Rolls'); keys = ['roll_a', 'roll_b', 'roll_c', 'roll_d', 'roll_e', 'roll_f', 'roll_g']
    for x in (-0.95, 0.95): b.box((0.05, 0.05, 1.15), 'wood', at=(x, 0.28, 0)); b.box((0.05, 0.60, 0.05), 'wood', at=(x, 0, 0.0))
    b.box((1.95, 0.05, 0.06), 'wood', at=(0, 0.28, 1.08)); b.box((1.95, 0.05, 0.10), 'wood', at=(0, -0.28, 0.0))
    for k in range(12): r = rg.uniform(0.055, 0.085); h = rg.uniform(1.35, 1.65); k2 = keys[int(rg.integers(7))]; b.cyl(r, r, h, k2, at=(-0.86 + k * 0.155, -0.16 + rg.uniform(-0.04, 0.04), 0.04), rot=RX(-14 + rg.normal() * 2) @ RY(rg.normal() * 3), segs=12); 
    for k in range(5): r = 0.075; b.cyl(r, r, 1.5, keys[(k * 3) % 7], at=(1.22 + (k % 3) * 0.16 + (0.08 if k > 2 else 0), -0.75, 0.10 + (0.14 if k > 2 else 0)), rot=RX(-90), segs=12)
    return b.done()


def roots():
    """a ficus's roots out of the pavement round its foot: ridges running out and into the ground, lifted soil between"""
    b = Build('Roots'); n = 11; ang = [2 * math.pi * (k + rg.uniform(-0.3, 0.3)) / n for k in range(n)]
    for a in ang:
        L = rg.uniform(0.55, 1.15); w = rg.normal() * 0.45; f = rg.uniform(4, 8); r0 = rg.uniform(0.05, 0.085); pts = []; m = 13
        for i in range(m + 1): t = i / m; q = a + w * t * t + 0.07 * math.sin(t * f + a * 3); r = 0.13 + L * t; pts.append(Vector((r * math.cos(q), r * math.sin(q), 0.21 * (1 - t) ** 3 + 0.012 * math.sin(t * 11 + a) - r0 * 0.55 * t - 0.012)))
        for i in range(m): t = i / m; p, q = pts[i], pts[i + 1]; d = q - p; b.cyl(r0 * (1 - 0.75 * t), r0 * (1 - 0.75 * (t + 1 / m)), d.length * 1.12, 'root', at=tuple(p), rot=d.to_track_quat('Z', 'Y').to_matrix(), segs=7, caps=i == m - 1)
    return b.done()


def barrier():
    """a road works' plastic barrier, red and white"""
    b = Build('Barrier')
    for x, k in ((-0.52, 'st_red'), (0.52, 'moto_white')): b.prism([(-0.22, 0), (0.22, 0), (0.20, 0.14), (0.08, 0.24), (0.06, 0.78), (-0.06, 0.78), (-0.08, 0.24), (-0.20, 0.14)], 1.0, k, axis='x', at=(x, 0, 0), bevel=0.02)
    return b.done()


def street_post():
    """a street-name post at a corner: two blue plates at right angles (their words are the game's)"""
    b = Build('StreetPost'); b.cyl(0.032, 0.032, 2.75, 'st_grey', segs=10); b.box((0.90, 0.02, 0.24), 'st_blue', at=(0.42, 0, 2.42), bevel=0.004); b.box((0.02, 0.90, 0.24), 'st_blue', at=(0, 0.42, 2.14), bevel=0.004); return b.done()


def ficus_trunk():
    """an old ficus's trunk, to stand over the tree model's plain one (radius 0.34, to 2.5 m): fluted, twisting, spreading into the
    ground, with strands of air roots grown into it and a few hanging free"""
    b = Build('FicusTrunk'); n, m = 34, 20; rows = []; ph = rg.uniform(0, 6.28, 6)
    for j in range(m + 1):
        t = j / m; z = -0.05 + 2.62 * t; row = []
        for i in range(n):
            a = 2 * math.pi * i / n; q = a + 0.55 * t
            lob = 0.5 * abs(math.sin(2.5 * q + ph[0])) + 0.32 * abs(math.sin(4 * q - 0.8 * t + ph[1])) + 0.18 * math.sin(9 * q + ph[2] + 3 * t)
            r = 0.355 + 0.02 * math.sin(3 * z + ph[3]) + (0.085 * lob) * (1 - 0.35 * t) + 0.20 * (1 - t) ** 7 * (0.55 + lob)
            q = max(0, (t - 0.62) / 0.38); q = q * q * (3 - 2 * q); r = r * (1 - q) + 0.325 * q
            row.append(b.bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rows.append(row)
    b._set([b.bm.faces.new((rows[j][i], rows[j][(i + 1) % n], rows[j + 1][(i + 1) % n], rows[j + 1][i])) for j in range(m) for i in range(n)], 'root', True)
    for k in range(9):
        a0 = rg.uniform(0, 6.28); R0 = 0.40; tw = rg.normal() * 0.7; pts = []
        for i in range(8): t = i / 7; a = a0 + tw * t; r = R0 + 0.05 * (1 - t) ** 3 + 0.02 * math.sin(5 * t + k); pts.append((r * math.cos(a), r * math.sin(a), 0.0 + 2.45 * t))
        b.tube(pts, rg.uniform(0.012, 0.03), 'root', segs=5, bend=0.0)
    for k in range(4): a = rg.uniform(0, 6.28); r = rg.uniform(0.50, 0.75); z = rg.uniform(1.2, 1.8); b.tube([(0.36 * math.cos(a), 0.36 * math.sin(a), 2.56), (r * math.cos(a), r * math.sin(a), 2.5), (r * 1.02 * math.cos(a + 0.05), r * 1.02 * math.sin(a + 0.05), z)], 0.007, 'root', segs=4, bend=0.08)
    return b.done()


def ad_panel():
    """a street advertising panel on a foot, its two faces lit (their pictures are the game's decals)"""
    b = Build('AdPanel'); b.box((0.80, 0.30, 0.10), 'concrete_dark', bevel=0.01); b.box((0.50, 0.12, 0.35), 'st_black', at=(0, 0, 0.08)); b.box((1.36, 0.20, 2.02), 'st_grey', at=(0, 0, 0.42), bevel=0.03)
    for s in (-1, 1): b.box((1.20, 0.008, 1.82), 'globe', at=(0, s * 0.102, 0.52))
    b.box((1.40, 0.26, 0.07), 'st_grey', at=(0, 0, 2.43), bevel=0.02); return b.done()


def bench():
    """a street bench: cast black sides, worn timber slats"""
    b = Build('BenchS')
    for x in (-0.78, 0.78):
        b.tube([(x, 0.30, 0.0), (x, 0.22, 0.42), (x, 0.36, 0.88)], 0.022, 'st_black', segs=7, bend=0.06); b.tube([(x, -0.24, 0.0), (x, -0.20, 0.42), (x, 0.22, 0.42)], 0.022, 'st_black', segs=7, bend=0.06)
        b.tube([(x, -0.20, 0.40), (x, -0.22, 0.64), (x, 0.28, 0.66)], 0.017, 'st_black', segs=6, bend=0.07)
    for k in range(5): b.box((1.72, 0.075, 0.035), 'wood', at=(0, -0.19 + k * 0.092, 0.435), bevel=0.007)
    for k in range(3): b.box((1.72, 0.032, 0.085), 'wood', at=(0, 0.235 + k * 0.038, 0.54 + k * 0.115), rot=RX(-17), bevel=0.007)
    return b.done()


K.SPEC['porcelain_g'] = ('#6b4a34', 0.25, 0.0, 'plain')
BIG = {'FicusTrunk', 'AdPanel', 'PoleWood', 'LampGlobe', 'Kiosk', 'Cafe', 'Hoard', 'AdPillar', 'BusStop', 'BusStop_g', 'StopPost'}
PIECES = [bollard, rail_low, fence, pole_wood, lamp_globe, bin_pair, bin_big, bin_orange, cabinet, rack, rack_share, bike, scooter, moto, kiosk, cafe, hoard, crates, bags, ad_pillar, bus_stop, bus_glass, stop_post, planter, rolls, barrier, ad_panel, bench]
TEXEL = {'BusStop_g': 0.05, 'Bags': 1.0, 'FicusTrunk': 0.9, 'PoleWood': 0.45, 'BusStop': 0.45, 'Kiosk': 0.6, 'Hoard': 0.6, 'CatSit': 1.3, 'CatLie': 1.3, 'Roots': 0.8, 'AdPillar': 0.55, 'Cafe': 0.7, 'RackShare': 0.42, 'Rack': 0.5, 'Bike': 0.6, 'Rolls': 0.8, 'BinBig': 0.8, 'Planter': 0.8, 'Cabinet': 1.2, 'Moto': 1.35}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); obs = []
    for fn in PIECES:
        if ONLY and fn.__name__ not in ONLY: continue
        ob = fn(); ob['texel'] = TEXEL.get(ob.name, 1.0); obs.append(ob)
    tot = 0; import gc
    for n, part in (('tlvstreet', [o for o in obs if o.name not in BIG]), ('tlvstreet2', [o for o in obs if o.name in BIG])):   # (two texture sets: the small things, the big ones)
        if not part: continue
        for o in obs: o.hide_render = o not in part
        out = os.path.abspath(os.path.join(RENDERS if ONLY and RENDERS else OUT, n + '.glb')); rep = K.bake_and_export(part, out, size=SIZE, name='Tlv' + n[3:].title(), samples=16, aux=SIZE // 2)
        for m, r in rep.items():
            if isinstance(r, dict): K.log(m, r.get('triangles'), r.get('size')); tot += r.get('triangles', 0)
    for o in obs: o.hide_render = False
    K.log('total triangles', tot)
    if not RENDERS: return
    os.makedirs(RENDERS, exist_ok=True); sc = bpy.context.scene; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1800, 1000; x = y = 0.0; row = 0
    for ob in sorted(obs, key=lambda o: o.dimensions.z):
        w = max(ob.dimensions.x, 0.5)
        if x + w > 15: x = 0; y += row + 1.1; row = 0
        ob.location = (x + w / 2, y, 0); ob.rotation_euler = (0, 0, math.radians(-24)); x += w + 0.7; row = max(row, ob.dimensions.y)
    bpy.ops.mesh.primitive_plane_add(size=80); w = sc.world; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.80, 0.88, 1)
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.2; sun.rotation_euler = (math.radians(48), 0, math.radians(-35)); sc.collection.objects.link(sun); sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (7.5, -11, 9.5); cam.data.lens = 30; cam.rotation_euler = (Vector((7.5, y * 0.45, 0.6)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    if len(obs) == 1: d = max(obs[0].dimensions); o = obs[0].location; cam.location = (o.x + d * 0.75, o.y - d * 1.15, d * 0.75); cam.rotation_euler = (Vector((o.x, o.y, obs[0].dimensions.z * 0.45)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(RENDERS, 'tlvstreet.jpg'); sc.render.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True)


if __name__ == '__main__': main()

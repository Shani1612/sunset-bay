#!/usr/bin/env python3
"""What stands in Dizengoff Center's shop windows: tools/test/bvenv/bin/python blender/center/make_windows.py [--renders DIR]
Wall displays 2 m wide (clothes, shoes, handbags, gifts, books, perfumes, a deli, phones, toys, glasses, jewellery, sport, cosmetics, kitchen, children) and low ones for
the front of the window, from the parts of the street's shops (make_street_shops.py). Lit by Cycles in a small room, the light kept in
the vertices' colours. Writes city/assets/ctrware.glb (each with a light far version, _lo) and city/assets/tex/ctrware.jpg.
The figures in the windows are not here: the game makes them of its people's bodies and clothes (ctrDolls)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
RD = sys.argv[sys.argv.index('--renders') + 1] if '--renders' in sys.argv else None; sys.argv = sys.argv[:1]
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from PIL import Image
import make_street_shops as M, make_dz_shops3 as S, street_shops_18 as E, shop_goods18 as G, shop_goods as SG0
if not hasattr(E, 'S'): E.register(M)
from meshkit import Kit
Part, M_at, p_box, p_rbox, p_cyl, p_tube, p_lathe, p_ell = S.Part, S.M_at, S.p_box, S.p_rbox, S.p_cyl, S.p_tube, S.p_lathe, S.p_ell
OUT = os.path.join(HERE, '..', '..', 'city', 'assets'); rg = np.random.default_rng(5)

# ---- one picture for all: clothes' cloth, plain things, and the shoes, boxes and handbags
S.gen_garments(); A = Image.new('RGB', (2048, 2048)); A.paste(Image.open(S.GEN['garm'][0]).convert('RGB').resize((1024, 1024)), (0, 0))
it = np.clip(S.make_items_tex()[0], 0, 1); IT = Image.fromarray((it * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS); A.paste(IT, (1024, 0))
oak = Image.open(os.path.join(S.CACHE, 'oak_col.jpg')).convert('RGB').resize((358, 358), Image.LANCZOS)
sh = G.shoe_sheet(); im = sh.im.crop((0, 0, 2048, 1024)); hb = G.clothes_sheet(); RC = {k: (a, (b - .5), c, (d - .5)) for k, (a, b, c, d) in sh.at.items() if k[:2] in ('sh', 'bx')}
x0, y0 = int(sh.at['ad0'][0] * 2048), int((1 - sh.at['ad0'][3]) * 2048)
for i in range(4):
    a, b, c, d = hb.at[f'hb{i}']; q = hb.im.crop((int(a * 2048), int((1 - d) * 2048), int(c * 2048), int((1 - b) * 2048))).resize((304, 174)); px, py = x0 + (i % 2) * 308, y0 + (i // 2) * 178; im.paste(q, (px, py)); RC[f'hb{i}'] = ((px + 2) / 2048, 1 - (py + 172) / 2048 - .5, (px + 302) / 2048, 1 - (py + 2) / 2048 - .5)
x1, y1 = int(sh.at['ad1'][0] * 2048), int((1 - sh.at['ad1'][3]) * 2048)
for i, (n, kk) in enumerate((('oak', (1.12, 1.0, .86)), ('walnut', (.52, .42, .35)))):
    im.paste(Image.fromarray(np.clip(np.asarray(oak.crop((0, 0, 304, 358)), np.float32) * np.array(kk), 0, 255).astype(np.uint8)), (x1 + i * 308, y1)); RC[n] = ((x1 + i * 308 + 3) / 2048, 1 - (y1 + 354) / 2048 - .5, (x1 + i * 308 + 300) / 2048, 1 - (y1 + 4) / 2048 - .5)
A.paste(im, (0, 1024)); A.save(os.path.join(OUT, 'tex', 'ctrware.jpg'), quality=86)
OAK, WAL, PALE = 'oak', 'walnut', 'paper'


class Kitlet:
    """gathers parts with their place in the picture"""
    def __init__(self): self.V = []; self.F = []; self.U = []; self.SM = []; self.solids = []
    def add(self, key, P, Mx=None, uv=None, bevel=True, grain=None, cell=None, scale=None):
        if cell is None and key in ('chrome', 'steel'): cell = 'chrome'
        if cell is None and key == 'black': cell = 'plastic_black'
        if cell in RC: UV = S.fit_uv(S.tri_uv(P, 1.0, 2), RC[cell])
        elif cell is not None: a, b, c, d = S.cell_rect(cell); UV = S.fit_uv(S.tri_uv(P, 1.0, grain), (.5 + a / 2, .5 + b / 2, .5 + c / 2, .5 + d / 2))
        elif key == 'garm': UV = [[(u / 2, .5 + v / 2) for u, v in f] for f in P.UV]
        else: UV = P.UV
        Mx = Mx or Matrix.Identity(4); b0 = len(self.V); self.V += [tuple(Mx @ Vector(v)) for v in P.V]
        for f, s, u in zip(P.F, P.S, UV): self.F.append(tuple(b0 + i for i in f)); self.SM.append(s); self.U.append(list(u))
    def solid_disc(self, *a, **k): pass
    solid_rect = solid = solid_disc


def bx(k, cell, w, d, h, x=0, y=0, z=0, rz=0, r=0): k.add('i', p_rbox(w, d, h, r, 1) if r else p_box(w, d, h), M_at(x, y, z, rz=rz), cell=cell)
def pic(k, key, w, d, h, Mx): x, y = w / 2, d / 2; R = RC[key]; a, b, c, e = R; ed = (a + (c - a) * .02, b + (e - b) * .3, a + (c - a) * .05, b + (e - b) * .5); V = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x * .92, -y * .7, h), (x * .92, -y * .7, h), (x * .92, y * .7, h), (-x * .92, y * .7, h)]; q = lambda r: [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]; k.add('p', Part(V, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], [False] * 5, [q(R), q(ed), q(R), q(ed), q(ed)]), Mx)
E.SH = type('o', (), dict(at=RC))
def shoe(k, i, Mx, pair=False):
    P, kd, zo, hl = E.shoe(i)
    for q in ((0,) if not pair else (-1, 1)):
        X = Mx @ M_at(.02 * q, .058 * q, 0, rz=q * 2); k.add('p', P, X)
        if kd == 2: k.add('i', p_cyl(.0045, .074, 6, r2=.011), X @ M_at(.128, 0, 0), cell='plastic_black')
        k.add('i', p_ell(.052 if kd != 2 else .075, .021 if kd != 3 else .03, .0035, 8, 3), X @ M_at(.075 if kd != 2 else .055, 0, zo + hl * (.42 if kd == 2 else 0), ry=-6 if kd == 2 else 0), cell='plastic_black' if kd != 1 else 'wood_dark')
def bag(k, i, x, y, z, rz=0, s=1.0):
    X = M_at(x, y, z, rz=rz, s=s); pic(k, f'hb{i % 4}', .32, .13, .22, X); c = ('wood_dark', 'plastic_black', 'berry', 'kraft')[i % 4]
    for o in (-.035, .035): k.add('i', p_tube([(-.1, o, .2), (-.085, o, .29), (-.045, o, .345), (.045, o, .345), (.085, o, .29), (.1, o, .2)], .0065, 6), X, cell=c)
def pot(k, prof, x, y, z, cell, seg=14, s=1.0): k.add('i', p_lathe([(r * s, h * s) for r, h in prof], seg), M_at(x, y, z), cell=cell)
VASE = [[(0, 0), (.05, 0), (.085, .06), (.09, .12), (.05, .2), (.032, .24), (.045, .27), (.036, .265)], [(0, 0), (.06, 0), (.065, .1), (.06, .26), (.052, .26)], [(0, 0), (.035, 0), (.075, .05), (.08, .09), (.07, .13), (.06, .13)], [(0, 0), (.045, 0), (.05, .02), (.03, .1), (.06, .2), (.07, .3), (.06, .3)]]
TONES = ['ceramic', 'terracotta', 'print1', 'pot_black', 'lemon', 'phone_green', 'cream', 'print2', 'phone_blue', 'glass_dark']
def light(k, x0, x1, y, z): k.lit.append((x0, x1, y, z)); bx(k, 'bulb', x1 - x0, .02, .008, (x0 + x1) / 2, y, z)
def panel(k, cell, h=2.55, w=2.0, split=1): [bx(k, cell, w / split - .008 * (split > 1), .03, h, -w / 2 + w / split * (i + .5), -.015, 0) for i in range(split)]
def shelves(k, cell, zs, d, n=2, h=2.4, w=1.96, lit=True):
    for i in range(n + 1): bx(k, cell, .028, d, h, -w / 2 + w * i / n * (1 if 0 < i < n else 1) + (.014 if i == 0 else -.014 if i == n else 0), -.03 - d / 2, 0)
    for z in zs: bx(k, cell, w - .03, d - .01, .028, 0, -.03 - d / 2, z - .028)
    bx(k, cell, w, d, .04, 0, -.03 - d / 2, h)
    if lit: [light(k, -w / 2 + .06, w / 2 - .06, -d + .03, z - .038) for z in list(zs[1:]) + [h]]
def new(): k = Kitlet(); k.lit = []; return k
TOPS = ['tee_white', 'melange', 'navy', 'breton', 'olive', 'cream_knit', 'pink', 'mustard', 'tee_black', 'red']; SOFT = ['linen_beige', 'shirt_blue', 'tee_white', 'olive', 'flannel', 'cream_knit', 'navy']

def cloA():
    k = new(); panel(k, OAK, split=4)
    k.add('chrome', p_tube([(-.95, -.3, 1.72), (.95, -.3, 1.72)], .013, 10)); [k.add('chrome', p_tube([(x, -.03, 1.72), (x, -.3, 1.72)], .011, 8)) for x in (-.93, 0, .93)]
    kd = ['shirt'] * 5 + ['jacket'] * 4 + ['tee'] * 4 + ['dress'] * 5 + ['shirt'] * 4; cc = [SOFT[(q // 2) % 7] for q in range(22)]; S.hang_row(k, M_at(0, -.3, 1.72), -.9, .9, kd, 7, cc)
    bx(k, OAK, 1.96, .4, .035, 0, -.23, 1.98); light(k, -.9, .9, -.38, 1.97)
    [S.folded_stack(k, M_at(-.78 + .31 * q, -.22, 2.015), 3 + q % 3, TOPS, q + 3, w=.26, d=.3) if q % 3 != 2 else bag(k, q, -.78 + .31 * q, -.22, 2.015) for q in range(6)]
    bx(k, OAK, 1.96, .42, .1, 0, -.24, 0); [shoe(k, (q * 5) % 14, M_at(-.78 + .31 * q, -.25, .1, rz=90), True) for q in range(6)]; return k
def cloB():
    k = new(); panel(k, PALE); shelves(k, OAK, (.12, .5, .88, 1.26), .4, 3, 1.62)
    for j, z in enumerate((.12, .5, .88, 1.26)): [S.folded_stack(k, M_at(-.82 + .328 * q, -.23, z), 4 + (q + j) % 3, ['denim_dark', 'denim_light'] if j < 2 else TOPS, j * 31 + q, w=.27, d=.32) for q in range(6)]
    k.add('chrome', p_tube([(-.95, -.28, 2.42), (.95, -.28, 2.42)], .013, 10)); [k.add('chrome', p_tube([(x, -.03, 2.42), (x, -.28, 2.42)], .011, 8)) for x in (-.93, .93)]
    S.hang_row(k, M_at(0, -.28, 2.42), -.9, .9, ['tee', 'tee', 'shirt'] * 6, 9, [TOPS[(q // 3) % 9] for q in range(18)]); return k
def shoes():
    k = new(); panel(k, WAL, split=2); zs = (.62, .92, 1.22, 1.52, 1.82, 2.12); shelves(k, OAK, zs, .3, 2, 2.44)
    for j, z in enumerate(zs): [shoe(k, ((q // 2) * 3 + j * 5) % 14, M_at(-.84 + .24 * q, -.19, z, rz=-58 + rg.normal() * 4)) for q in range(8)]
    for q in range(6): [pic(k, f'bx{int(rg.integers(0, 8))}', .29, .26, .112, M_at(-.79 + .316 * q, -.19 + rg.normal() * .006, .01 + j * .115)) for j in range(5)]
    return k
def bags():
    k = new(); panel(k, PALE, split=2); zs = (.3, .82, 1.34, 1.86); shelves(k, WAL, zs, .36, 2, 2.4)
    for j, z in enumerate(zs): [bag(k, q + j, -.72 + .48 * q, -.22, z, rg.normal() * 6, 1.0 + .22 * ((q + j) % 2)) for q in range(4)]
    return k
def gift():
    k = new(); panel(k, OAK); zs = (.12, .55, .98, 1.41, 1.84); shelves(k, PALE, zs, .36, 3, 2.3)
    for j, z in enumerate(zs):
        for q in range(9):
            x = -.84 + .21 * q; t = int(rg.integers(0, 6)); c = TONES[int(rg.integers(0, 10))]
            if t < 4: pot(k, VASE[t], x, -.21 + rg.normal() * .03, z, c, s=.75 + .4 * rg.random())
            elif t == 4: w = .15; bx(k, 'wood_dark', w + .02, .014, .22, x, -.16, z); bx(k, f'print{q % 3}', w, .006, .2, x, -.171, z + .01)
            else: [pot(k, [(0, 0), (.032, 0), (.032, .1), (0, .1)], x + o, -.2 + p, z, c, 10, h) for o, p, h in ((-.03, 0, 1.4), (.045, -.03, .9))]
    return k
def books():
    k = new(); panel(k, WAL); zs = (.1, .47, .84, 1.21, 1.58, 1.95); shelves(k, WAL, zs, .27, 3, 2.32, lit=False); light(k, -.9, .9, -.32, 2.31)
    B = ['pack0', 'pack1', 'print0', 'paper', 'phone_blue', 'terracotta', 'phone_green', 'cream', 'plastic_black', 'berry', 'lemon', 'kraft', 'pistachio', 'glass_dark']
    for z in zs:
        x = -.93
        while x < .9:
            if min(abs(x - a) for a in (-.327, .327)) < .035: x += .04; continue
            if rg.random() < .07: bx(k, B[int(rg.integers(0, 14))], .15, .02, .22, x + .08, -.2, z); x += .18; continue
            w, h = .016 + .03 * rg.random(), .19 + .09 * rg.random(); bx(k, B[int(rg.integers(2, 14))], w, .16, h, x + w / 2, -.17 + rg.normal() * .006, z); x += w + .0015
    return k
def perfume():
    k = new(); panel(k, 'box_black'); zs = (.8, 1.1, 1.4, 1.7, 2.0); shelves(k, 'powder_white', zs, .24, 2, 2.3); bx(k, 'powder_white', 1.96, .3, .72, 0, -.18, 0)
    for j, z in enumerate(zs):
        for q in range(16):
            x = -.88 + .1175 * q; c = ['phone_gold', 'glass_dark', 'berry', 'pack7', 'lemon', 'print2', 'phone_blue', 'ceramic'][(q // 3 + j * 2) % 8]
            if abs(x) < .04: continue
            if (q // 3) % 2: bx(k, c, .062, .034, .085, x, -.15, z, r=.006); bx(k, 'brass' if j % 2 else 'plastic_black', .026, .026, .035, x, -.15, z + .085)
            else: pot(k, [(0, 0), (.028, 0), (.03, .01), (.03, .085), (.012, .1), (.014, .1), (.014, .135), (0, .135)], x, -.15, z, c, 12)
            if q % 3 == 1: bx(k, ['box_white', 'box_black', 'pack6'][j % 3], .07, .04, .13, x + .03, -.08, z)
    return k
def deli():
    k = new(); panel(k, OAK, split=4); zs = (.5, .86, 1.22, 1.58, 1.94); shelves(k, WAL, zs, .32, 2, 2.3)
    for j, z in enumerate(zs):
        for q in range(12):
            x = -.87 + .158 * q; c = ['strawberry', 'pistachio', 'lemon', 'cream', 'beet', 'kraft', 'orange', 'kiwi'][(q // 2 + j * 3) % 8]
            if abs(x) < .05: continue
            if j % 2: [pot(k, [(0, 0), (.05, 0), (.052, .01), (.052, .11), (.044, .125)], x, y, z, c, 12) or pot(k, [(0, .124), (.047, .124), (.047, .145), (0, .145)], x, y, z, 'brass', 12) for y in (-.12, -.25)]
            else: [pot(k, [(0, 0), (.036, 0), (.037, .16), (.014, .21), (.013, .27), (.016, .27), (.016, .29), (0, .29)], x, y, z, 'glass_dark' if q % 4 < 2 else 'leaf_dark', 10) for y in (-.12, -.23)]; pot(k, [(.0375, .04), (.0378, .04), (.0378, .12), (.0375, .12)], x, -.23, z, 'paper', 10)
    for q in range(3): bx(k, 'kraft', .56, .34, .1, -.62 + .62 * q, -.22, .3); [k.add('i', p_ell(.075, .05, .045, 10, 6), M_at(-.62 + .62 * q + .13 * (i % 4 - 1.5), -.14 - .13 * (i // 4), .42, rz=rg.normal() * 20), cell='dough_dark') for i in range(8)]; bx(k, WAL, 1.96, .4, .3, 0, -.23, 0); return k
def cafe():
    k = new(); panel(k, 'ceramic'); bx(k, 'menu_back', 1.3, .03, .62, -.28, -.045, 1.78); [bx(k, 'ceramic', w, .004, .022, -.86 + w / 2 + c * .62, -.062, 2.28 - .062 * r) for c in range(2) for r in range(7) for w in (.24 + .2 * rg.random(),)]
    for z in (1.3, 1.52): bx(k, WAL, 1.96 if z < 1.5 else .56, .24, .03, 0 if z < 1.5 else .7, -.15, z)
    for q in range(11):
        x = -.88 + .165 * q; pot(k, [(0, 0), (.024, 0), (.04, .05), (.042, .075), (.036, .075), (.03, .01)], x, -.17, 1.33, 'ceramic' if q % 3 else 'terracotta', 14); pot(k, [(0, 0), (.024, 0), (.04, .05), (.042, .075), (.036, .075), (.03, .01)], x, -.17, 1.39, 'ceramic' if q % 3 else 'terracotta', 14)
    [pot(k, [(0, 0), (.05, 0), (.052, .15), (.03, .17), (.03, .19), (0, .19)], .52 + .125 * q, -.15, 1.55, ('coffee', 'choc', 'dough')[q % 3], 12) for q in range(4)]
    bx(k, OAK, 1.98, .42, .86, 0, -.24, 0); bx(k, 'marble' if 'marble' in S.CELL else 'ceramic', 2.0, .46, .04, 0, -.25, .86); light(k, -.9, .9, -.3, 1.26)
    for q, c in enumerate(('strawberry', 'pistachio', 'choc', 'lemon', 'cream', 'berry', 'crema')):        # (tubs of ice cream, heaped)
        x = -.84 + .185 * q; bx(k, 'steel', .165, .3, .08, x, -.3, .9); k.add('i', p_ell(.074, .135, .055, 14, 8), M_at(x, -.3, .975), cell=c); [k.add('i', p_ell(.05, .06, .035, 10, 6), M_at(x + o * .02, -.3 + o * .07, 1.0), cell=c) for o in (-1, 0, 1)]
    pot(k, [(0, 0), (.09, 0), (.03, .02), (.025, .1), (.15, .115), (.15, .125), (0, .125)], .68, -.27, .9, 'ceramic', 20); [k.add('i', p_ell(.055, .032, .028, 10, 6), M_at(.68 + .085 * math.cos(a), -.27 + .085 * math.sin(a), 1.05, rz=a * 57), cell=('dough', 'dough_dark')[i % 2]) for i, a in enumerate(np.arange(6) * 1.047)]; k.add('i', p_ell(.055, .032, .028, 10, 6), M_at(.68, -.27, 1.075), cell='dough')
    return k
def step(k, tops):
    for w, d, h, x, y in tops: bx(k, 'powder_white', w, d, h, x, y, 0, r=.006)
def fShoe():
    k = new(); step(k, [(.42, .42, .3, -.42, 0), (.38, .38, .55, .02, .05), (.42, .42, .18, .45, 0)]); shoe(k, 2, M_at(-.42, 0, .3, rz=20), True); shoe(k, 8, M_at(.02, .05, .55, rz=-15), True); shoe(k, 5, M_at(.42, .06, .18, rz=10), True); shoe(k, 0, M_at(-.1, -.3, 0, rz=8), True); return k
def fFold():
    k = new(); bx(k, OAK, 1.15, .55, .04, 0, 0, .56); [bx(k, 'plastic_black', .035, .035, .56, x, y, 0) for x in (-.53, .53) for y in (-.23, .23)]; bx(k, OAK, 1.05, .45, .025, 0, 0, .16)
    for q in range(3): S.folded_stack(k, M_at(-.38 + .37 * q, .02, .6, rz=rg.normal() * 4), 4 - q % 2, TOPS, 90 + q, w=.29, d=.33); S.folded_stack(k, M_at(-.36 + .36 * q, 0, .185), 4, ['denim_dark', 'denim_light', 'linen_beige'], 60 + q, w=.29, d=.33)
    shoe(k, 4, M_at(.02, -.22, .6 + .15, rz=5)) if 0 else None; return k
def fBag():
    k = new(); step(k, [(.44, .4, .5, -.4, .04), (.44, .4, .28, .08, -.02), (.4, .4, .72, .5, .06)]); bag(k, 0, -.4, .04, .5, 8, 1.25); bag(k, 2, .08, -.02, .28, -6, 1.15); bag(k, 1, .5, .06, .72, 5, 1.1); return k
def fPlant():
    k = new(); S.FZ, z = 0.0, S.FZ; S.plant(k, 0, 0, 1.45, 4, pot='pot_white', pot_r=.19, pot_h=.36); S.FZ = z; return k
TINT = ['phone_blue', 'berry', 'lemon', 'phone_green', 'terracotta', 'pistachio', 'cream', 'print1', 'plastic_black', 'phone_gold']
def phone(k, Mx, c, on=0): k.add('i', p_rbox(.074, .152, .0085, .004, 2), Mx, cell=c); k.add('i', p_box(.068, .145, .0006), Mx @ M_at(0, 0, .0086), cell=('glass_dark', 'print0', 'print1', 'print2', 'phone_blue')[on]); k.add('i', p_rbox(.026, .028, .002, .001, 1), Mx @ M_at(-.018, .054, -.002), cell='plastic_black')
def phones():
    k = new(); panel(k, 'powder_white', split=2); bx(k, 'box_black', 1.9, .012, 1.42, 0, -.036, .86); bx(k, OAK, 1.96, .42, .8, 0, -.24, 0); bx(k, 'powder_white', 1.98, .45, .035, 0, -.245, .8)
    for j in range(5):        # (cases in their packs, hung on hooks)
        for q in range(15):
            x, z = -.86 + .123 * q, 1.02 + .265 * j; c = TINT[(q // 3 + j * 3) % 10]; bx(k, 'paper' if (q // 3 + j) % 2 else 'box_black', .098, .006, .215, x, -.075, z); k.add('i', p_rbox(.076, .15, .011, .006, 2), M_at(x, -.082, z + .1, rx=90), cell=c); bx(k, 'plastic_black', .024, .004, .026, x - .018, -.096, z + .135); k.add('i', p_cyl(.0022, .07, 5), M_at(x, -.042, z + .205, rx=90), cell='steel')
    for q in range(8): X = M_at(-.84 + .24 * q, -.27, .9, rx=62); phone(k, X, TINT[(q * 3) % 10], q % 5); k.add('i', p_box(.03, .1, .006), M_at(-.84 + .24 * q, -.23, .845, rx=62), cell='steel')
    for q in range(5): [k.add('i', p_tube([(.075 * math.cos(a), 0, .075 * math.sin(a)) for a in np.linspace(.1, 3.04, 12)], .007, 6), M_at(-.72 + .36 * q, -.13, 2.42), cell='plastic_black' if q % 2 else 'cream')] and [k.add('i', p_cyl(.033, .028, 12), M_at(-.72 + .36 * q + s_ * .072, -.13 - .0, 2.42, ry=90), cell='plastic_black' if q % 2 else 'cream') for s_ in (-1, 1)]
    light(k, -.9, .9, -.4, 2.5); return k
def bear(k, x, y, z, s, c, rz=0):
    M_ = lambda a, b, c_: M_at(x, y, z, rz=rz, s=s) @ M_at(a, b, c_)
    for r, p in (((.085, .075, .1), (0, 0, .1)), ((.075, .07, .07), (0, -.005, .245)), ((.03, .016, .03), (-.058, 0, .305)), ((.03, .016, .03), (.058, 0, .305)), ((.032, .07, .034), (-.06, -.075, .035)), ((.032, .07, .034), (.06, -.075, .035)), ((.028, .035, .06), (-.09, -.03, .14)), ((.028, .035, .06), (.09, -.03, .14))): k.add('i', p_ell(*r, 11, 6), M_(*p), cell=c)
    k.add('i', p_ell(.033, .026, .026, 10, 6), M_(0, -.068, .232), cell='cream'); k.add('i', p_ell(.011, .007, .008, 8, 5), M_(0, -.093, .243), cell='plastic_black'); [k.add('i', p_ell(.008, .005, .008, 8, 5), M_(o, -.066, .266), cell='plastic_black') for o in (-.028, .028)]; k.add('i', p_ell(.05, .012, .055, 10, 6), M_(0, -.068, .1), cell='cream')
def toys():
    k = new(); panel(k, 'lemon'); zs = (.12, .6, 1.08, 1.56, 2.02); shelves(k, 'powder_white', zs, .4, 2, 2.44)
    for j, z in enumerate(zs):
        for h in (0, 1):
            x0 = -.93 + h * .97; t = (j * 2 + h) % 5
            if t == 0: [bear(k, x0 + .13 + .22 * q, -.22, z, .98 + .1 * (q % 2), ('terracotta', 'cream', 'kraft', 'wood_dark')[(q + j) % 4], rg.normal() * 9) for q in range(4)]
            elif t == 1: [k.add('i', p_ell(.085, .085, .085, 13, 8), M_at(x0 + .12 + .185 * q, -.24, z + .085), cell=TINT[(q * 2 + j) % 9]) for q in range(5)]; [bx(k, f'pack{q % 8}', .2, .12, .26, x0 + .14 + .24 * q, -.1, z) for q in range(4)]
            elif t == 2:
                for q in range(5):      # (cars)
                    x = x0 + .12 + .185 * q; c = TINT[(q * 3 + 1) % 9]; bx(k, c, .15, .075, .035, x, -.24, z + .02, r=.012); bx(k, 'glass_dark', .08, .064, .03, x - .008, -.24, z + .053, r=.01); [k.add('i', p_cyl(.018, .012, 12), M_at(x + a, -.24 + b, z + .018, rx=90), cell='plastic_black') for a in (-.045, .045) for b in (-.032, .044)]; bx(k, f'pack{(q + 3) % 8}', .16, .12, .22, x, -.11, z)
            elif t == 3: [bx(k, f'pack{int(rg.integers(0, 8))}', .27, .3, .07 + .02 * ((q + i) % 3), x0 + .16 + .295 * q, -.22, z + .1 * i) for q in range(3) for i in range(3)]
            else:
                for q in range(4):        # (wooden blocks, a ring tower)
                    x = x0 + .13 + .22 * q
                    if q % 2: [k.add('i', p_lathe([(.02, 0), (.07 - .01 * i, 0), (.075 - .01 * i, .018), (.07 - .01 * i, .036), (.02, .036)], 16), M_at(x, -.22, z + .036 * i), cell=('berry', 'terracotta', 'lemon', 'phone_green', 'phone_blue')[i]) for i in range(5)]
                    else: [bx(k, TINT[(a + b * 2 + q) % 7], .056, .056, .056, x + (a - (3 - b) / 2 + .5) * .06, -.22, z + b * .057, rg.normal() * 5) for b in range(3) for a in range(3 - b)]
    return k
def glasses(k, Mx, c, sun):
    for s_ in (-1, 1): k.add('i', p_tube([(s_ * .034 + .025 * math.cos(a) * (1.12 if abs(math.cos(a)) > .5 else 1), 0, .021 * math.sin(a)) for a in np.linspace(0, 6.283, 11)], .0026, 3), Mx, cell=c); sun and k.add('i', p_cyl(.024, .001, 12), Mx @ M_at(s_ * .034, .0005, 0, rx=90), cell='glass_dark'); k.add('i', p_tube([(s_ * .063, 0, .008), (s_ * .067, .06, .008), (s_ * .066, .125, -.012)], .002, 3), Mx, cell=c)
    k.add('i', p_tube([(-.01, 0, .004), (0, -.003, .008), (.01, 0, .004)], .0024, 5), Mx, cell=c)
def optics():
    k = new(); panel(k, 'powder_white', split=2); bx(k, WAL, 1.96, .4, .78, 0, -.23, 0); zs = (.98, 1.18, 1.38, 1.58, 1.78, 1.98, 2.18)
    for x0 in (-.66, 0, .66): bx(k, 'ceramic', .58, .012, 1.5, x0, -.036, .9); [bx(k, 'glass_dark' if 0 else 'ceramic', .56, .13, .008, x0, -.1, z - .035) for z in zs]
    for x in (-.985, -.33, .33, .985): bx(k, WAL, .03, .18, 2.3, x, -.12, .2)
    for j, z in enumerate(zs): [glasses(k, M_at(x0 + .185 * o, -.115, z, rz=0), ('plastic_black', 'wood_dark', 'brass', 'steel', 'berry')[(j + o + int(x0 * 3)) % 5], (j + int(x0 > .3)) % 2) for x0 in (-.66, 0, .66) for o in (-1, 0, 1)]
    for q in range(6):        # (watches on cushions)
        x = -.8 + .32 * q; k.add('i', p_ell(.045, .035, .035, 12, 8), M_at(x, -.28, .82), cell='cream'); k.add('i', p_cyl(.021, .009, 16), M_at(x, -.31, .836, rx=62), cell='brass' if q % 2 else 'steel'); bx(k, 'plastic_black' if q % 2 else 'wood_dark', .018, .075, .004, x, -.285, .852)
    light(k, -.92, .92, -.22, 2.44); bx(k, WAL, 1.98, .3, .06, 0, -.17, 2.45); return k
def fPhone():
    k = new(); bx(k, OAK, 1.5, .72, .06, 0, 0, .84, r=.01); [bx(k, 'powder_white', .07, .6, .84, x, 0, 0) for x in (-.62, .62)]
    for q in range(8): X = M_at(-.6 + .4 * (q % 4), -.2 if q < 4 else .2, .97, rx=60 if q < 4 else -60, rz=0); phone(k, X if q < 4 else M_at(-.6 + .4 * (q % 4), .2, .97, rz=180) @ M_at(0, 0, 0, rx=60), TINT[(q * 3 + 2) % 10], q % 5); k.add('i', p_cyl(.012, .07, 8, r2=.03), M_at(-.6 + .4 * (q % 4), -.18 if q < 4 else .18, .9), cell='steel')
    return k
def fToy():
    k = new(); step(k, [(.5, .5, .4, -.4, 0), (.5, .5, .22, .15, 0), (.42, .42, .58, .62, .05)]); bear(k, -.4, 0, .4, 1.5, 'kraft', 8); bear(k, .12, 0, .22, 1.2, 'cream', -10); [k.add('i', p_ell(.11, .11, .11, 18, 12), M_at(.62, .05, .69), cell='berry')]; return k
def ring_(k, r, t, Mx, cell, n=14): k.add('i', p_tube([(r * math.cos(a), r * math.sin(a), 0) for a in np.linspace(0, 6.283, n + 1)], t, 5), Mx, cell=cell)
def bust(k, x, y, z, c, m, s=1.0):      # (a neck stand with its necklace)
    k.add('i', p_lathe([(0, 0), (.075 * s, 0), (.08 * s, .015 * s), (.085 * s, .1 * s), (.05 * s, .16 * s), (.03 * s, .19 * s), (.03 * s, .24 * s), (.022 * s, .25 * s), (0, .252 * s)], 14), M_at(x, y, z), cell=c)
    k.add('i', p_tube([(.062 * s * math.sin(a), -.03 * s - .056 * s * max(0, math.cos(a)), .172 * s - .062 * s * (.5 + .5 * math.cos(a))) for a in np.linspace(-1.9, 1.9, 13)], .0028, 4), M_at(x, y, z), cell=m); k.add('i', p_ell(.009, .006, .012, 8, 5), M_at(x, y - .092 * s, z + .098 * s), cell='phone_blue' if m == 'steel' else 'berry')
def jewel():
    k = new(); panel(k, 'box_black', split=2); bx(k, WAL, 1.96, .42, .78, 0, -.24, 0)
    for j, z in enumerate((1.0, 1.42, 1.84)):
        for q in range(3):      # (lit niches, a stand of each kind in them)
            x = -.64 + .64 * q; bx(k, 'powder_white', .56, .01, .36, x, -.034, z); [bx(k, 'brass', w, .2, h, x + a, -.13, z + b) for w, h, a, b in ((.59, .014, 0, -.014), (.59, .014, 0, .36), (.014, .36, -.29, 0), (.014, .36, .29, 0))]; light(k, x - .24, x + .24, -.12, z + .352); m = ('brass', 'steel')[(j + q) % 2]; t = (j + q) % 3
            if t == 0: [bust(k, x + o, -.13, z, 'box_black' if q % 2 else 'cream', m, s_) for o, s_ in ((-.14, 1.0), (.1, 1.25))]
            elif t == 1:
                for o in (-.17, 0, .17): bx(k, 'cream', .14, .11, .03, x + o, -.14, z); [ring_(k, .011, .0026, M_at(x + o + a, -.14 + b, z + .037, rx=78), m) or k.add('i', p_ell(.0055, .0055, .005, 6, 4), M_at(x + o + a, -.14 + b, z + .05), cell=('ceramic', 'phone_blue', 'berry')[(q + j) % 3]) for a in (-.045, 0, .045) for b in (-.03, .03)]
            else: k.add('i', p_cyl(.022, .4, 14), M_at(x - .2, -.13, z + .13, ry=90), cell='cream'); [ring_(k, .034, .004 + .0025 * (i % 2), M_at(x - .16 + .08 * i, -.13, z + .13, ry=90), ('brass', 'steel')[i % 2]) for i in range(5)]; [bx(k, 'cream', .02, .04, .12, x + a, -.13, z) for a in (-.21, .21)]
    for q in range(5): x = -.76 + .38 * q; k.add('i', p_ell(.055, .045, .035, 12, 8), M_at(x, -.27, .8), cell='cream'); k.add('i', p_cyl(.022, .009, 18), M_at(x, -.305, .822, rx=62), cell='brass' if q % 2 else 'steel'); k.add('i', p_cyl(.0185, .0015, 18), M_at(x, -.313, .826, rx=62), cell='ceramic'); bx(k, 'plastic_black' if q % 2 else 'wood_dark', .018, .1, .004, x, -.275, .838)
    bx(k, 'brass', 1.98, .22, .03, 0, -.13, 2.42); return k
def ball(k, x, y, z, r, c, c2=None):
    k.add('i', p_ell(r, r, r, 14, 9), M_at(x, y, z + r), cell=c)
    if c2: [ring_(k, r * 1.002, r * .03, M_at(x, y, z + r, rx=a, ry=b), c2, 18) for a, b in ((90, 0), (0, 90), (0, 0))]
def sport():
    k = new(); panel(k, 'plastic_black', split=4); [bx(k, 'steel', 1.94, .012, .012, 0, -.036, z) for z in np.arange(.75, 2.5, .15)]; zs = (.06, .42); shelves(k, 'plastic_black', zs, .38, 2, .74, lit=False)
    for q in range(8): x = -.84 + .24 * q; ball(k, x, -.22, .42, .11 if q % 4 != 3 else .1, ('terracotta', 'ceramic', 'lemon', 'phone_blue')[q % 4], ('plastic_black', 'plastic_black', 'phone_blue', None)[q % 4])
    for q in range(5):      # (dumb-bells)
        x = -.78 + .39 * q; r = .05 + .008 * q; k.add('i', p_cyl(.014, .2, 10), M_at(x, -.1, .06 + r, rx=90), cell='steel'); [k.add('i', p_cyl(r, .055, 6), M_at(x, y, .06 + r, rx=90), cell='plastic_black') for y in (-.1, -.255)]
    k.add('chrome', p_tube([(-.95, -.3, 1.62), (.1, -.3, 1.62)], .012, 8)); [k.add('chrome', p_tube([(x, -.03, 1.62), (x, -.3, 1.62)], .01, 6)) for x in (-.93, .08)]
    S.hang_row(k, M_at(-.42, -.3, 1.62), -.48, .48, ['tee', 'tee', 'shirt'] * 4, 9, ['red', 'navy', 'tee_white', 'mustard'] * 3)
    for q in range(3):      # (rackets)
        x = .32 + .27 * q; X = M_at(x, -.06, 1.62, rx=0); c = ('berry', 'phone_blue', 'phone_green')[q]; k.add('i', p_tube([(.1 * math.cos(a), 0, .13 * math.sin(a) + .02) for a in np.linspace(0, 6.283, 17)], .009, 6), X, cell=c); k.add('i', p_tube([(-.03, 0, -.1), (0, 0, -.19), (.03, 0, -.1)], .007, 5), X, cell=c); k.add('i', p_cyl(.015, .19, 8), X @ M_at(0, 0, -.38), cell='plastic_black'); [k.add('i', p_box(.0016, .0016, .24 * math.sqrt(1 - (i / 5.4) ** 2)), X @ M_at(.0185 * i, 0, .02 - .12 * math.sqrt(1 - (i / 5.4) ** 2)), cell='ceramic') for i in range(-5, 6)]; [k.add('i', p_box(.19 * math.sqrt(1 - (i / 6.6) ** 2), .0016, .0016), X @ M_at(0, 0, .02 + .02 * i), cell='ceramic') for i in range(-6, 7)]
    for q in range(4): x = .24 + .2 * q; k.add('i', p_cyl(.055, .6, 14), M_at(x, -.11, .82), cell=('phone_green', 'berry', 'phone_blue', 'print2')[q]); k.add('i', p_cyl(.03, .002, 12), M_at(x, -.11, 1.421), cell='plastic_black')
    bx(k, 'plastic_black', 1.96, .32, .03, 0, -.18, 1.98); [shoe(k, (q * 3 + 1) % 14, M_at(-.82 + .235 * q, -.2, 2.01, rz=-60)) for q in range(8)]; light(k, -.9, .9, -.34, 2.5); bx(k, 'plastic_black', 1.96, .36, .04, 0, -.2, 2.5); return k
def beauty():
    k = new(); panel(k, 'pink' if 0 else 'cream', split=2); zs = (.12, .5, .88, 1.18, 1.48, 1.78, 2.08); shelves(k, 'powder_white', zs, .3, 2, 2.4)
    for j, z in enumerate(zs):
        for q in range(15 if j > 1 else 10):
            n_ = 15 if j > 1 else 10; x = -.88 + 1.76 * q / (n_ - 1); t = (q // 3 + j) % 5; c = ['cream', 'pack6', 'phone_green', 'berry', 'ceramic', 'pack7', 'lemon', 'phone_gold'][(q // 3 + j * 3) % 8]
            if abs(x) < .04: continue
            if t == 0: pot(k, [(0, 0), (.026, 0), (.027, .005), (.027, .12), (.01, .135), (.01, .15), (0, .15)], x, -.17, z, c, 12); bx(k, 'plastic_black', .012, .045, .01, x, -.18, z + .15)
            elif t == 1: pot(k, [(0, 0), (.036, 0), (.037, .035), (0, .035)], x, -.17, z, c, 14); pot(k, [(0, .035), (.038, .035), (.038, .055), (0, .055)], x, -.17, z, 'phone_gold', 14)
            elif t == 2: k.add('i', p_cyl(.022, .11, 12, r2=.026), M_at(x, -.17, z + .03), cell=c); k.add('i', p_cyl(.018, .03, 12), M_at(x, -.17, z), cell='ceramic')
            elif t == 3: [k.add('i', p_cyl(.009, .045, 8), M_at(x + a, -.2 + b, z), cell='plastic_black') or k.add('i', p_cyl(.0065, .022, 8), M_at(x + a, -.2 + b, z + .045), cell=('berry', 'terracotta', 'pack6')[i % 3]) for i, (a, b) in enumerate(((-.03, 0), (0, 0), (.03, 0), (-.03, .05), (0, .05), (.03, .05)))]
            else: bx(k, c, .07, .045, .13 + .03 * (q % 2), x, -.17, z)
    return k
def panp(k, x, y, z, r, c, Mx=None): X = Mx or M_at(x, y, z); k.add('i', p_lathe([(0, 0), (r * .84, 0), (r, .04), (r * .97, .042), (r * .82, .006), (0, .006)], 20), X, cell=c); k.add('i', p_box(.022, .19, .014), X @ M_at(0, -r - .085, .03), cell='plastic_black')
def kitchen():
    k = new(); panel(k, OAK, split=4); zs = (.1, .48, .86, 1.24); shelves(k, WAL, zs, .4, 2, 1.62)
    for q in range(6):      # (casseroles)
        x = -.8 + .32 * q; c = ('berry', 'phone_blue', 'cream', 'plastic_black', 'phone_green', 'terracotta')[q]; r = .11 + .012 * (q % 3)
        for z, s_ in ((.1, 1.0), (.48, .88)): rr = r * s_; pot(k, [(0, 0), (rr * .92, 0), (rr, .02), (rr, .13), (0, .13)], x, -.24, z, c, 18); pot(k, [(rr * 1.03, .13), (rr * 1.03, .142), (rr * .5, .168), (0, .172)], x, -.24, z, c, 18); k.add('i', p_ell(.02, .02, .014, 8, 5), M_at(x, -.24, z + .18), cell='brass'); [bx(k, c, .035, .05, .014, x + a * (rr + .012), -.24, z + .1) for a in (-1, 1)]
    for q in range(7):      # (stacked plates, cups, bowls)
        x = -.82 + .27 * q + (.02 if q > 3 else 0); c = TONES[(q * 3) % 10]; [pot(k, [(0, 0), (.06, 0), (.115, .012), (.115, .016), (.06, .005), (0, .005)], x, -.23, .86 + .009 * i, c, 20) for i in range(7)]
        for a, b in ((-.055, -.17), (.055, -.17), (-.055, -.3), (.055, -.3)): pot(k, [(0, 0), (.032, 0), (.038, .012), (.04, .09), (.036, .09), (.034, .012), (0, .01)], x + a, b, 1.24, TONES[(q * 3 + int(a > 0)) % 10], 14); k.add('i', p_tube([(.038, 0, .02), (.066, 0, .03), (.066, 0, .065), (.039, 0, .075)], .0055, 5), M_at(x + a, b, 1.24, rz=-90), cell=TONES[(q * 3 + int(a > 0)) % 10])
    bx(k, 'steel', 1.86, .012, .03, 0, -.05, 2.36)
    for q in range(6): x = -.78 + .312 * q; r = .1 + .02 * (q % 3); panp(k, 0, 0, 0, r, ('plastic_black', 'steel', 'terracotta')[q % 3], M_at(x, -.045, 2.14, rx=90) @ M_at(0, 0, 0, rz=180)) if 0 else panp(k, 0, 0, 0, r, ('plastic_black', 'steel', 'terracotta')[q % 3], M_at(x, -.045, 2.33 - .2 - r, rx=90, rz=0) @ M_at(0, 0, 0, rz=180))
    light(k, -.9, .9, -.3, 2.47); bx(k, OAK, 1.96, .34, .04, 0, -.19, 2.48); return k
def kids():
    k = new(); panel(k, 'pistachio', split=2); k.add('chrome', p_tube([(-.95, -.28, 1.2), (.95, -.28, 1.2)], .012, 8)); k.add('chrome', p_tube([(-.95, -.28, 1.95), (.95, -.28, 1.95)], .012, 8)); [k.add('chrome', p_tube([(x, -.03, z), (x, -.28, z)], .01, 6)) for x in (-.93, 0, .93) for z in (1.2, 1.95)]
    n0 = len(k.V); cc = ['pink', 'mustard', 'breton', 'red', 'shirt_blue', 'cream_knit', 'olive']
    for z, sd in ((1.2, 5), (1.95, 11)): S.hang_row(k, M_at(0, -.28, z, s=.62), -1.42, 1.42, ['tee', 'dress', 'shirt', 'tee', 'jacket', 'dress'] * 4, sd, [cc[(q // 2 + sd) % 7] for q in range(24)])
    bx(k, 'powder_white', 1.96, .42, .42, 0, -.24, 0); [bear(k, -.7 + 1.4 * q, -.24, .42, .9, ('kraft', 'cream')[q], (12, -12)[q]) for q in (0, 1)]; [S.folded_stack(k, M_at(-.36 + .24 * q, -.24, .42), 4, ['pink', 'shirt_blue', 'mustard', 'breton'], 40 + q, w=.2, d=.24) for q in range(4)]
    bx(k, 'powder_white', 1.96, .36, .035, 0, -.2, 2.1); [bx(k, f'pack{q}', .2, .16, .16, -.8 + .4 * q, -.2, 2.135) for q in range(5)]; [ball(k, -.6 + .4 * q, -.2, 2.135, .07, TINT[q * 2]) for q in range(4)]; light(k, -.9, .9, -.35, 2.095); return k
def fJewel():
    k = new(); step(k, [(.36, .36, .9, -.42, 0), (.36, .36, .7, .02, 0), (.36, .36, 1.02, .46, 0)]); bust(k, -.42, 0, .9, 'box_black', 'brass', 1.3); bust(k, .46, 0, 1.02, 'cream', 'steel', 1.3); bx(k, 'cream', .22, .18, .04, .02, 0, .7); [ring_(k, .013, .003, M_at(.02 + a, b, .748, rx=78), 'brass') for a in (-.07, 0, .07) for b in (-.045, .045)]; return k
def fKitchen():
    k = new(); bx(k, OAK, 1.3, .7, .05, 0, 0, .78, r=.008); [bx(k, OAK, .06, .06, .78, x, y, 0) for x in (-.58, .58) for y in (-.28, .28)]; bx(k, 'linen' if 0 else 'cream', .4, .72, .004, 0, 0, .83)
    for q, x in enumerate((-.42, .42)): [pot(k, [(0, 0), (.07, 0), (.135, .014), (.135, .018), (.07, .006), (0, .006)], x, 0, .83 + .01 * i, ('ceramic', 'terracotta')[i % 2], 22) for i in range(4)]; pot(k, [(0, 0), (.035, 0), (.075, .05), (.071, .05), (.033, .006), (0, .006)], x, 0, .87, ('phone_blue', 'cream')[q], 18)
    pot(k, VASE[0], 0, .1, .834, 'pot_black', 18, 1.1); [k.add('i', p_tube([(0, 0, .2), (.03 * a, .02 * b, .36), (.09 * a, .05 * b, .5)], .003, 4), M_at(0, .1, .83), cell='leaf_dark') or k.add('i', p_ell(.03, .03, .045, 8, 6), M_at(.09 * a, .1 + .05 * b, 1.33), cell='lemon') for a, b in ((-1, .3), (.2, -1), (1, .6), (.4, 1))]; pot(k, [(0, 0), (.032, 0), (.028, .14), (.02, .2), (.024, .24), (0, .24)], .16, -.15, .834, 'phone_green', 14); return k
SETS = dict(cloA=cloA, cloB=cloB, shoes=shoes, bags=bags, gift=gift, books=books, perfume=perfume, deli=deli, cafe=cafe, fShoe=fShoe, fFold=fFold, fBag=fBag, fPlant=fPlant, phones=phones, toys=toys, optics=optics, fPhone=fPhone, fToy=fToy, jewel=jewel, sport=sport, beauty=beauty, kitchen=kitchen, kids=kids, fJewel=fJewel, fKitchen=fKitchen)

bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = False
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (1, .95, .88, 1); W.node_tree.nodes['Background'].inputs[1].default_value = .32
tx = bpy.data.images.load(os.path.join(OUT, 'tex', 'ctrware.jpg')); mt = bpy.data.materials.new('ware'); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = tx; nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .7
def area(n, p, sx, sy, w, rot=(0, 0, 0), col=(1, .84, .64)):
    L = bpy.data.lights.new(n, 'AREA'); L.shape = 'RECTANGLE'; L.size, L.size_y, L.energy, L.color = sx, sy, w, col; o = bpy.data.objects.new(n, L); o.location = p; o.rotation_euler = rot; sc.collection.objects.link(o); return o
wm = bpy.data.materials.new('room'); wm.use_nodes = True; wm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.62, .55, .46, 1)
me = bpy.data.meshes.new('room'); me.from_pydata([(-1.6, .0, 0), (1.6, .0, 0), (1.6, -2.3, 0), (-1.6, -2.3, 0), (-1.6, .0, 2.9), (1.6, .0, 2.9), (1.6, -2.3, 2.9), (-1.6, -2.3, 2.9)], [], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4)]); me.materials.append(wm); room = bpy.data.objects.new('room', me); sc.collection.objects.link(room)
for x in (-.75, .75): area('sp', (x, -1.5, 2.82), .25, .25, 26, (math.radians(-28), 0, 0))
area('top', (0, -1.0, 2.86), 2.4, .5, 16)
K = Kit(); tot = {}
for name, fn in SETS.items():
    if os.environ.get('ONLY') and name not in os.environ['ONLY'].split(','): continue
    k = fn(); front = name[0] == 'f' and name[1].isupper(); me = bpy.data.meshes.new(name); me.from_pydata(k.V, [], k.F); uv = me.uv_layers.new(name='UVMap'); li = 0
    for p, u, s in zip(me.polygons, k.U, k.SM):
        p.use_smooth = bool(s)
        for a in u: uv.data[li].uv = a; li += 1
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(3):
        L = [e for e in bm.edges if e.calc_length() > (.34 if not front else .2)]
        if not L: break
        bmesh.ops.subdivide_edges(bm, edges=L, cuts=1, use_grid_fill=False); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(me); bm.free(); me.materials.append(mt); ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.location = (0, -1.15, 0) if front else (0, 0, 0)
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = ca; ls = [area('l', (0, y, z - .004), x1 - x0, .02, 5.5, (0, 0, 0)) for x0, x1, y, z in k.lit]
    for o in bpy.data.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob; sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS')
    if RD:
        cam = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
        if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
        cam.location = (.5, -4.3, 1.5); cam.rotation_euler = (math.radians(86), 0, math.radians(6)); cam.data.lens = 48; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 480, 480; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = os.path.join(RD, name + '.png'); sc.cycles.samples = 24; bpy.ops.render.render(write_still=True); sc.cycles.samples = 48
    def put(ob_, nm, soft):
        m = ob_.data; m.calc_loop_triangles(); n = len(m.loops); C = np.empty(n * 4, np.float32); m.color_attributes['Col'].data.foreach_get('color', C); C = C.reshape(-1, 4)[:, :3]; vi = np.empty(n, np.int32); m.loops.foreach_get('vertex_index', vi)
        no = np.empty(n * 3, np.float32); m.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3); V = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', V); V = V.reshape(-1, 3); U = np.empty(n * 2, np.float32); m.uv_layers[0].data.foreach_get('uv', U); U = U.reshape(-1, 2)
        if soft:      # (the bake's grain: corners at one place that face one way share their light)
            key = np.concatenate([np.round(V[vi], 3), np.round(no, 1)], 1); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1); s = np.zeros((inv.max() + 1, 3)); np.add.at(s, inv, C); cnt = np.bincount(inv)[:, None]; C = (s / cnt)[inv]
        C = 1 - np.exp(-C * np.clip(.62 / C.mean(), 1, 1.8) * 1.25)
        for q, L_ in enumerate(m.loops): m.color_attributes['Col'].data[q].color = (*C[q], 1)
        T = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('loops', T); K.zone = nm; B = K.buf('ctr_ware'); P = V[vi]
        B['p'] = [(float(a), float(c), float(-b)) for a, b, c in P]; B['n'] = [(float(a), float(c), float(-b)) for a, b, c in no]; B['uv'] = [tuple(map(float, u)) for u in U]; B['c'] = [tuple(map(float, c)) for c in np.clip(C, 0, 1)]; B['i'] = T.tolist(); return len(T) // 3, float(C.mean())
    a = put(ob, name, True); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, 900 / a[0]); dg = bpy.context.evaluated_depsgraph_get(); lo = bpy.data.objects.new(name + '_lo', bpy.data.meshes.new_from_object(ob.evaluated_get(dg))); b_ = put(lo, name + '_lo', False); print(name, a, b_, flush=True)
    for o in ls + [ob]: bpy.data.objects.remove(o)
if os.environ.get('ONLY'): raise SystemExit
K.save(os.path.join(OUT, 'ctrware.glb'), {}); print(os.path.getsize(os.path.join(OUT, 'ctrware.glb')) // 1024, 'KB')

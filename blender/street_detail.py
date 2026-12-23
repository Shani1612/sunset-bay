"""The street shops' second skin (night of real shops, tasks 3 and 4): what a used Tel Aviv shop has on it and in it.
Outside: air conditioners with their drain, cables and a meter box, lamps over the sign, dirt on the jambs and the board,
planters, a bin, cartons, a broom. Inside: a common layer (fire extinguisher, indoor unit, fan, licence, clutter on the
counter) and at least eight things of its own for every shop. Frame as in street_shops_fit.py: u right, v in, z up."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def register(M):
    g = globals()
    for k in dir(M):
        if not k.startswith('__') and k not in g:
            g[k] = getattr(M, k)
    import street_shops_fit, street_shops_r2, street_juice
    for mod in (street_shops_fit, street_shops_r2, street_juice):
        for k in ('snack_bag', 'can', 'bottle', 'bar_stool', 'zinc_bucket', 'flower_bunch', 'big_leaf_plant', 'pastry_piece', 'wheel', 'poster', 'aframe', 'cup_stack', 'flip_faces', 'bike', 'scooter', 'plastic_chair', 'small_table'):
            if hasattr(mod, k):
                g[k] = getattr(mod, k)
    for n, (fm, fb) in list(M.FITOUT.items()):
        M.FITOUT[n] = (_mats(n, fm), _build(n, fb))


def _mats(n, fm):
    def f():
        fm(); jamb_tex(n); board_tex(); mdef(n, 'ac_out', 'metal', '#e8e8e4', 0.5, lm=False)
        mdef(n, 'jambd_out', 'jambd_%d' % n, '#ffffff', 0.7, lm=False)
        c = MATDEF[n]['board_out'][1]['colour']; mdef(n, 'board_out', 'boardd', c, 0.35, lm=False)
        mdef(n, 'lamp_out', None, '#ffdca8', lit='#ffc98a', lm=False)
        style(n)
    return f


def _build(n, fb):
    def f(sb):
        fb(sb); front_kit(sb, n); inside_kit(sb, n); INSIDE.get(n, lambda sb: None)(sb); MORE.get(n, lambda sb: None)(sb); dado(sb, n); uplight(sb)
    return f


# (task 4: every shop its own floor, wall paint, dado and light)
FLOOR = {101: ('cem101', ['#d9d2c2', '#4d6470', '#a9b4b2', '#7a3b30'], 1), 103: ('cem103', ['#e9dcc0', '#a8412f', '#e9dcc0', '#a8412f'], 3), 104: ('cem104', ['#e3d3b4', '#7a4a34', '#c98f4a', '#3f4f46'], 2),
         105: ('cem105', ['#b9bab4', '#8f9594', '#b9bab4', '#8f9594'], 3), 106: ('cem106', ['#efe6d8', '#6f8f76', '#c98a86', '#46574c'], 0),
         107: ('cem107', ['#e9e4d8', '#2b2b2d', '#e9e4d8', '#2b2b2d'], 3), 108: ('cem108', ['#e9e1d2', '#ddd1bd', '#e9e1d2', '#ddd1bd'], 3), 109: ('cem109', ['#f6eadf', '#e59aac', '#93cfc0', '#fbf6ee'], 1), 110: ('cem110', ['#dcc7a0', '#6a3a2c', '#8a7a4a', '#3a4238'], 2)}
WALL = {101: ('stucco', '#f0e8d6'), 104: ('stucco', '#f1dfc0'), 105: ('plaster2', '#eceae2'), 106: ('stucco', '#f6ece2'), 107: ('stucco', '#ece2cf'), 108: ('plaster2', '#efeadd'), 109: ('stucco', '#fdf1ea'), 110: ('plaster2', '#eadfc8')}
DADO = {101: ('#7d9aa6', 1.25), 104: ('#7f9a80', 1.15), 105: ('#5d82a0', 1.30), 106: ('#e3bdb4', 1.20), 107: ('#7c2f2c', 1.05), 109: ('#9fdccc', 1.05)}


def style(n):
    if n in FLOOR:
        k, c, kind = FLOOR[n]
        if kind is None: mdef(n, 'floor', k, c, 1.0)
        else: gen_cement(k, c, kind, seed=n); mdef(n, 'floor', k, '#ffffff', 1.0)
    if n in WALL: mdef(n, 'wall', WALL[n][0], WALL[n][1], 0.5)
    if n in DADO: mdef(n, 'dado', 'plaster2', DADO[n][0], 0.35)
    mdef(n, 'ctile', 'subway', '#5fa79c', 0.8)


def uplight(sb):
    """the light the white ceiling gets from the whole room (the lamps themselves shine only down)"""
    W, D = sb.P.W, sb.P.D; sb.light('AREA', (0, D / 2, CZ - 0.55), 1.1 * W * D, size=W - 0.6, size_y=D - 0.6, rot=(math.pi, 0, 0), temp=4000, shape='RECTANGLE')


def dado(sb, n):
    """the lower part of the walls in oil paint, as in the old shops, with a thin darker line over it"""
    if n not in DADO: return
    W, D = sb.P.W, sb.P.D; h = DADO[n][1]
    for wall, L, s in (('L', D - V0 - 0.08, (D + V0) / 2 + 0.04), ('R', D - V0 - 0.08, (D + V0) / 2 + 0.04), ('B', W, 0)):
        if (n, wall) in ((105, 'L'), (104, 'B'), (107, 'L'), (109, 'B')): continue            # (bare brick)
        M = WM(sb, wall, s); sb.add('dado', quad((-L / 2, -0.004, FZ), (L / 2, -0.004, FZ), (L / 2, -0.004, FZ + h), (-L / 2, -0.004, FZ + h)), M, bevel=False); box(sb, 'items', L, 0.006, 0.02, M @ M_at(0, -0.005, FZ + h), 'plastic_grey' if n != 106 else 'plastic_green')


# ================================================================ dirty textures
def _load(key, size):
    im = Image.open(os.path.join(S.CACHE, key + '_col.jpg')).convert('RGB'); W, H = size; t = im.resize((W, W)); o = Image.new('RGB', (W, H)); [o.paste(t, (0, y)) for y in range(0, H, W)]; return np.asarray(o, np.float32) / 255


def streaks(H, W, seed, n=40, reach=0.5):
    """rain marks: thin dark lines that start at the top and fade on their way down"""
    rg = np.random.default_rng(seed); a = np.zeros((H, W), np.float32)
    for _ in range(n):
        x = int(rg.integers(0, W)); L = int(H * reach * (0.15 + 0.85 * rg.random() ** 2)); w = int(rg.integers(1, max(2, W // 40))); k = 0.15 + 0.5 * rg.random()
        t = np.linspace(1, 0, L) ** 0.7 * k
        a[:L, x:x + w] = np.maximum(a[:L, x:x + w], t[:, None])
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(W / 180)), np.float32) / 255


def jamb_tex(n):
    """the shop front's side piers, 0.30 x 3.9 m of plaster: rain marks from the top, splashes and scuffs at the foot, peeled
    paint, a scrap of a poster, stickers and a marker tag"""
    k = 'jambd_%d' % n
    if k in GEN:
        return
    W, H = 256, 2048; rg = np.random.default_rng(n * 7); c = np.array(hexc(JAMB[n])); a = 0.62 * c + 0.38 * c * (_load('plaster', (W, H)) / 0.8); y = np.linspace(0, 1, H)[:, None]
    n1 = vnoise(H, W, 40, 5, n); n2 = vnoise(H, W, 220, 28, n + 1); st = streaks(H, W, n, 34, 0.7)
    a *= (0.90 + 0.14 * n1)[..., None]; grey = np.array([0.33, 0.30, 0.26])
    d = np.clip(st * 0.8 + 0.5 * np.clip((y - 0.86) / 0.14, 0, 1) ** 1.5 * (0.6 + 0.7 * n2) + 0.16 * np.clip(n1 - 0.55, 0, 1) * 2, 0, 0.85)[..., None]; a = a * (1 - d) + grey * d
    peel = ((n1 * 0.6 + n2 * 0.55) > 0.86 - 0.10 * np.clip((y - 0.6) * 2.5, 0, 1)); edge = np.asarray(Image.fromarray((peel * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
    a[edge & ~peel] *= 0.72; a[peel] = np.array([0.66, 0.63, 0.57]) * (0.85 + 0.3 * n2[peel][:, None])
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
    for q in range(3):                                  # (scraps of posters, torn; stickers)
        x, yy = int(rg.integers(10, 120)), int(H * (0.52 + 0.12 * q + 0.04 * rg.random())); w, h = int(rg.integers(60, 120)), int(rg.integers(60, 130)); col = [(226, 220, 204), (240, 210, 70), (230, 120, 110), (150, 190, 210)][int(rg.integers(0, 4))]
        P = [(x + w * t, yy + rg.normal() * 5) for t in np.linspace(0, 1, 7)] + [(x + w + rg.normal() * 4, yy + h * t) for t in np.linspace(0.2, 1, 4)] + [(x + w * (1 - t), yy + h + rg.normal() * 9) for t in np.linspace(0, 1, 7)]
        dr.polygon(P, fill=col); [dr.rectangle((x + 10, yy + 14 + 12 * r, x + w - 14 - 20 * rg.random(), yy + 18 + 12 * r), fill=tuple(int(v * 0.45) for v in col)) for r in range(int(h / 16))]
    P = [(128 + 80 * math.sin(t * 2.3 + n) * (0.5 + t / 12), H * 0.70 + 60 * math.sin(t * 3.1 + 1) + t * 6) for t in np.linspace(0, 8, 60)]; dr.line(P, fill=[(30, 30, 34), (160, 24, 40), (24, 60, 140)][n % 3], width=7, joint='curve')
    p = [os.path.join(S.TMP, k + '_%s.jpg' % m) for m in ('col', 'nor', 'arm')]; im.save(p[0], quality=86)
    img_save(height_to_normal(-1.0 * peel + n2 * 0.4, 1.2), p[1], False); ar = np.ones((H // 2, W // 2, 3), np.float32); ar[..., 1] = 0.88; ar[..., 2] = 0; img_save(ar, p[2], False)
    GEN[k] = tuple(p)


JAMB = {101: '#d9d4c8', 102: '#5f8f74', 103: '#e2b64a', 104: '#b98560', 105: '#5f7f8a', 106: '#c99aa2', 107: '#8fb0b8', 108: '#d8a862', 109: '#e8a8b0', 110: '#7a8a6a'}


def board_tex():
    """a painted metal sign board, 2 x 2 m: dust under its top edge, rain marks, small rust round the screws; tinted by the shop"""
    if 'boardd' in GEN:
        return
    N = 1024; n1 = vnoise(N, N, 6, 6, 5); n2 = vnoise(N, N, 60, 60, 6); st = streaks(N, N, 9, 70, 0.8); a = np.ones((N, N, 3), np.float32) * (0.90 + 0.08 * n1 + 0.04 * n2)[..., None]; d = np.clip(st * 0.42, 0, 0.5)[..., None]; a = a * (1 - d) + np.array([0.50, 0.46, 0.40]) * d
    for x in (60, 560):
        for y in (40, 540, 980):
            q = np.exp(-(((np.arange(N)[None] - x) / 9.0) ** 2 + ((np.arange(N)[:, None] - y) / 9.0) ** 2))[..., None]; a = a * (1 - q * 0.8) + np.array([0.42, 0.22, 0.10]) * q * 0.8
    ar = np.ones((N, N, 3), np.float32); ar[..., 1] = np.clip(0.42 + 0.25 * n1 + 0.5 * st, 0, 1); ar[..., 2] = 0
    p = [os.path.join(S.TMP, 'boardd_%s.jpg' % m) for m in ('col', 'nor', 'arm')]; img_save(np.clip(a, 0, 1), p[0], True, 86); img_save(height_to_normal(n1 * 0.5, 0.8), p[1], False); img_save(ar, p[2], False); GEN['boardd'] = tuple(p); S.TEXSIZE['boardd'] = 2.0


# ================================================================ small things
def tube(sb, key, P, r, cell, M=None, seg=6):
    sb.add(key, p_tube(P, r, seg), M, cell=cell, bevel=False)


def box(sb, key, w, d, h, M, cell):
    sb.add(key, p_box(w, d, h), M, cell=cell, bevel=False)


def pic(sb, key, w, h, M, cell, t=0.006):
    """a flat printed thing standing up, its picture to the front (-y)"""
    sb.add(key, p_box(w, t, h), M, cell=cell, bevel=False)


def ac_unit(sb, x, z, side, v=-0.30):
    """an outdoor unit on brackets: the round grille over the fan, louvres on its side, taped pipes into the wall and a drain hose"""
    M = M_at(x, v, z); K = 'items_out'
    sb.add('ac_out', S.p_rbox(0.80, 0.29, 0.56, 0.02, 2), M, grain=0, bevel=False)
    box(sb, K, 0.81, 0.30, 0.015, M @ M_at(0, 0, 0.555), 'plastic_grey')
    sb.add(K, p_cyl(0.225, 0.006, 26), M @ M_at(-0.12, -0.146, 0.28, rx=90), cell='plastic_black', bevel=False)
    for q in range(5):
        r = 0.045 + q * 0.043; tube(sb, K, [(r * math.cos(a), 0, r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 19)], 0.0035, 'plastic_white', M @ M_at(-0.12, -0.158, 0.28), 4)
    for q in range(8):
        a = q * math.pi / 4; tube(sb, K, [(0.03 * math.cos(a), 0, 0.03 * math.sin(a)), (0.22 * math.cos(a), 0, 0.22 * math.sin(a))], 0.003, 'plastic_white', M @ M_at(-0.12, -0.158, 0.28), 4)
    for q in range(3):
        a = q * 2.09; sb.add(K, quad((0.03 * math.cos(a), 0, 0.03 * math.sin(a)), (0.19 * math.cos(a), 0, 0.19 * math.sin(a)), (0.19 * math.cos(a + 0.8), 0.02, 0.19 * math.sin(a + 0.8)), (0.03 * math.cos(a + 0.8), 0.01, 0.03 * math.sin(a + 0.8))), M @ M_at(-0.12, -0.153, 0.28), cell='plastic_grey', bevel=False)
    for q in range(7):
        box(sb, K, 0.19, 0.006, 0.010, M @ M_at(0.26, -0.148, 0.12 + q * 0.05), 'plastic_grey')
    for xx in (-0.30, 0.30):
        box(sb, K, 0.03, 0.36, 0.03, M @ M_at(xx, 0.02, -0.03), 'rust'); tube(sb, K, [(xx, 0.18, -0.30), (xx, -0.12, -0.03)], 0.012, 'rust', M)
    s = 1 if side > 0 else -1
    tube(sb, K, round_path([(0.38, 0.05, 0.14), (0.46, 0.08, 0.14), (0.46, 0.20, 0.30), (0.46, 0.30, 0.30)], 0.05), 0.022, 'plastic_white', M)
    return s


def planter(sb, u, v, w=0.9, seed=0, kind='trough'):
    """a concrete trough with herbs and a trailing plant, or an old oil tin with a geranium"""
    rg = np.random.default_rng(seed); K = 'items_out'; z0 = FZ
    if kind == 'trough':
        sb.add(K, S.p_rbox(w, 0.27, 0.32, 0.02, 1), M_at(u, v, z0), cell='concrete', bevel=False); box(sb, K, w - 0.06, 0.21, 0.01, M_at(u, v, z0 + 0.312), 'soil'); n = int(w * 60); h0 = 0.32
        spots = [(u + (rg.random() - 0.5) * (w - 0.1), v + (rg.random() - 0.5) * 0.18) for _ in range(n)]
    else:
        sb.add(K, p_cyl(0.13, 0.30, 18), M_at(u, v, z0), cell='tin3' if seed % 2 else 'tin1', bevel=False); sb.add(K, p_cyl(0.122, 0.01, 14), M_at(u, v, z0 + 0.285), cell='soil', bevel=False); spots = [(u + rg.normal() * 0.05, v + rg.normal() * 0.05) for _ in range(34)]; h0 = 0.29; w = 0.3
    for i, (x, y) in enumerate(spots):
        L = 0.13 + 0.12 * rg.random(); sb.add('leaves_out', leaf_part(L, L * 0.42, droop=0.5, nt=2, ns=2), M_at(x, y, z0 + h0 + 0.10 * rg.random(), rz=rg.uniform(0, 360), rx=rg.uniform(-10, 55)), cell='foliage' if i % 3 else 'leaf', bevel=False)
        if kind != 'trough' and i % 4 == 0:
            for q in range(5): sb.add(K, p_ell(0.018, 0.018, 0.013, 6, 3), M_at(x + rg.normal() * 0.03, y + rg.normal() * 0.03, z0 + h0 + 0.24 + 0.03 * rg.random()), cell='petal_red' if seed % 2 else 'petal_pink', bevel=False)
    sb.solid_rect(u - w / 2, u + w / 2, v - 0.15, v + 0.15, 0.6, 'planter')


def round_path(P, r):
    return S.round_path(P, r)


def carton(sb, key, M, w, d, h, rg, open_=False, fill=None):
    """a corrugated box with tape and a printed mark; open: flaps out, something in it"""
    if not open_:
        box(sb, key, w, d, h, M, 'cardboard'); box(sb, key, w + 0.002, 0.05, h * 0.25, M @ M_at(0, 0, h * 0.752), 'kraft'); box(sb, key, 0.05 if w > d else w + 0.002, d + 0.002, 0.002, M @ M_at(0, 0, h), 'kraft'); return
    for x, y, a, b in ((0, -d / 2, w, 0.006), (0, d / 2, w, 0.006), (-w / 2, 0, 0.006, d), (w / 2, 0, 0.006, d)): box(sb, key, a, b, h, M @ M_at(x, y, 0), 'cardboard')
    box(sb, key, w, d, h * 0.55, M, 'cardboard')
    for s_, rz, L, q in ((-1, 0, w, d), (1, 180, w, d), (-1, 90, d, w), (1, -90, d, w)):
        Mf = M @ M_at(0, 0, h, rz=rz) @ M_at(0, -q / 2, 0, rx=-120 - 20 * rg.random()); box(sb, key, L, 0.005, q * 0.45, Mf, 'cardboard')
    if fill:
        for x in np.arange(-w / 2 + 0.07, w / 2 - 0.05, 0.11):
            for y in np.arange(-d / 2 + 0.07, d / 2 - 0.05, 0.11): fill(M @ M_at(x, y, h * 0.55, rz=rg.normal() * 8))


def broom(sb, M, key='items', c='plastic_red'):
    """a broom leaning on the wall, a dustpan and a mop bucket beside it"""
    tube(sb, key, [(0, -0.22, 0.10), (0, -0.02, 1.35)], 0.011, 'crate_wood', M); box(sb, key, 0.30, 0.06, 0.05, M @ M_at(0, -0.23, 0.08), c); box(sb, key, 0.28, 0.05, 0.08, M @ M_at(0, -0.24, 0.0), 'jute')
    sb.add(key, p_lathe([(0, 0), (0.12, 0), (0.15, 0.27), (0.16, 0.28), (0.14, 0.27), (0.11, 0.02)], 16), M @ M_at(0.36, -0.22, 0), cell='crate_blue', bevel=False)
    tube(sb, key, [(0.36 + 0.15 * math.cos(a), -0.22, 0.27 + 0.10 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], 0.004, 'chrome', M); tube(sb, key, [(0.36, -0.24, 0.12), (0.42, -0.02, 1.25)], 0.011, 'plastic_grey', M)


def extinguisher(sb, M):
    sb.add('items', p_lathe([(0, 0), (0.075, 0), (0.08, 0.02), (0.08, 0.40), (0.06, 0.46), (0.025, 0.48), (0.025, 0.52), (0, 0.52)], 16), M @ M_at(0, -0.10, 0.75), cell='plastic_red', bevel=False); box(sb, 'items', 0.03, 0.13, 0.03, M @ M_at(0, -0.12, 1.27), 'plastic_black')
    tube(sb, 'items', [(0.02, -0.14, 1.27), (0.10, -0.15, 1.20), (0.10, -0.12, 0.92)], 0.010, 'plastic_black', M); box(sb, 'items', 0.09, 0.006, 0.13, M @ M_at(0, -0.180, 0.92), 'ticketroll'); pic(sb, 'items', 0.16, 0.12, M @ M_at(0, -0.004, 1.46), 'plastic_red')


def split_ac(sb, M):
    """the indoor unit: rounded, a louvre, a yellowed line under it"""
    sb.add('items', S.p_rbox(0.86, 0.21, 0.28, 0.035, 2), M @ M_at(0, -0.105, 0), cell='plastic_white', bevel=False); box(sb, 'items', 0.74, 0.05, 0.012, M @ M_at(0, -0.17, 0.0, rx=25), 'plastic_grey'); box(sb, 'items', 0.05, 0.004, 0.02, M @ M_at(0.32, -0.212, 0.08), 'juice_green')
    tube(sb, 'items', [(-0.42, -0.05, 0.06), (-0.50, -0.03, 0.06), (-0.50, -0.03, 0.55)], 0.022, 'plastic_white', M)


def wall_fan(sb, M):
    box(sb, 'items', 0.10, 0.04, 0.16, M, 'plastic_grey'); tube(sb, 'items', [(0, -0.02, 0.10), (0, -0.16, 0.16)], 0.016, 'plastic_grey', M); F = M @ M_at(0, -0.24, 0.12, rx=-18)
    for r in (0.06, 0.12, 0.17, 0.205): tube(sb, 'items', [(r * math.cos(a), -0.02 if r > 0.2 else -0.05, r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)], 0.0035 if r < 0.2 else 0.007, 'plastic_white', F, 4)
    for q in range(16): a = q * math.pi / 8; tube(sb, 'items', [(0.03 * math.cos(a), -0.06, 0.03 * math.sin(a)), (0.205 * math.cos(a), -0.02, 0.205 * math.sin(a))], 0.002, 'plastic_white', F, 4)
    sb.add('items', p_cyl(0.05, 0.12, 14), F @ M_at(0, 0.07, 0, rx=90), cell='plastic_grey', bevel=False)
    for q in range(4): a = q * 1.57; sb.add('items', quad((0.03 * math.cos(a), -0.02, 0.03 * math.sin(a)), (0.18 * math.cos(a - 0.3), -0.03, 0.18 * math.sin(a - 0.3)), (0.18 * math.cos(a + 0.4), 0.0, 0.18 * math.sin(a + 0.4)), (0.05 * math.cos(a + 0.8), 0.0, 0.05 * math.sin(a + 0.8))), F, cell='plastic_grey', bevel=False)


def coffee_glass(sb, M):
    sb.add('items', p_lathe([(0, 0), (0.026, 0), (0.034, 0.085), (0.032, 0.085), (0.0, 0.07)], 14), M, cell='coffee', bevel=False); sb.add('items', p_cyl(0.055, 0.008, 16), M @ M_at(0, 0, -0.001), cell='ceramic', bevel=False)


def clutter(sb, M, rg, w=0.5):
    """what lies on every counter: a glass of black coffee, pens in a mug, a pad, a phone on its charger, keys, a calculator"""
    coffee_glass(sb, M @ M_at(-w * 0.42, 0.05, 0.004)); sb.add('items', p_lathe([(0, 0), (0.036, 0), (0.038, 0.09), (0.034, 0.09), (0.03, 0.01)], 14), M @ M_at(-w * 0.15, 0.10, 0), cell='ceramic', bevel=False)
    for q in range(5): a = q * 1.3; tube(sb, 'items', [(-w * 0.15 + 0.01 * math.cos(a), 0.10 + 0.01 * math.sin(a), 0.02), (-w * 0.15 + 0.035 * math.cos(a), 0.10 + 0.035 * math.sin(a), 0.16)], 0.004, ('plastic_red', 'crate_blue', 'plastic_black', 'crate_yellow', 'plastic_green')[q], M, 5)
    box(sb, 'items', 0.15, 0.21, 0.012, M @ M_at(w * 0.12, 0.02, 0, rz=rg.normal() * 14), 'ticketroll'); box(sb, 'items', 0.072, 0.15, 0.008, M @ M_at(w * 0.40, -0.02, 0, rz=rg.normal() * 25), 'phone_black'); box(sb, 'items', 0.09, 0.14, 0.02, M @ M_at(w * 0.42, 0.14, 0, rz=rg.normal() * 12), 'plastic_grey')


def crate_of(sb, M, c, put_, n=(3, 2), w=0.5, d=0.36, h=0.27, key='items'):
    crate(sb, M, w, d, h, c, key=key)
    for i in range(n[0]):
        for j in range(n[1]): put_(M @ M_at(-w / 2 + (i + 0.5) * w / n[0], -d / 2 + (j + 0.5) * d / n[1], 0.03))


def spinner(sb, u, v, cells, rg, h=1.65, z0=0.62, rows=4, pw=0.10, ph=0.15):
    """a turning wire stand of cards or packets"""
    M = M_at(u, v, FZ); sb.add('items', p_cyl(0.20, 0.02, 20), M, cell='plastic_black', bevel=False); tube(sb, 'items', [(0, 0, 0), (0, 0, h)], 0.014, 'chrome', M)
    for r in range(rows):
        z = z0 + r * (h - z0) / rows
        for q in range(8):
            Mq = M @ M_at(0, 0, z, rz=q * 45); pic(sb, 'items', pw, ph, Mq @ M_at(0, -0.17, 0, rx=-8), cells[int(rg.integers(0, len(cells)))]); tube(sb, 'items', [(-pw / 2, -0.19, 0.0), (pw / 2, -0.19, 0.0), (pw / 2, -0.165, 0.0), (0, 0, 0.02)], 0.002, 'chrome', Mq, 4)
    sb.solid_disc(u, v, 0.24, h, 'spinner')


# ================================================================ outside, every shop
CFG = {   # ac: at u (over the sign) · meter/cables on which jamb · planters, tins, bin, cartons, broom (u, v) · sign lamps
    101: dict(ac=[-2.1, -1.15], jamb=-1, planters=[], tins=[(3.02, -0.62, 1)], cartons=[(-3.05, -1.05)], lamps=3, bin=(0.72, -0.40), broom=None),
    102: dict(ac=[], jamb=1, planters=[], tins=[], cartons=[], lamps=3, bin=None, broom=None),
    103: dict(ac=[-1.2, 1.9], jamb=1, planters=[], tins=[(1.28, -0.35, 2)], cartons=[], lamps=3, bin=(3.02, -0.45), broom=None),
    104: dict(ac=[1.6], jamb=1, planters=[(2.72, -0.95, 0.7)], tins=[(-2.82, -0.40, 1)], cartons=[], lamps=3, bin=(-2.72, -0.95), broom=None),
    105: dict(ac=[-1.8, 1.5], jamb=-1, planters=[], tins=[], cartons=[(-2.75, -1.05)], lamps=3, bin=None, broom=None),
    106: dict(ac=[-1.9], jamb=-1, planters=[], tins=[(-2.95, -0.40, 3)], cartons=[], lamps=3, bin=None, broom=None),
    107: dict(ac=[1.7], jamb=1, planters=[], tins=[(2.78, -0.42, 2)], cartons=[], lamps=3, bin=(2.72, -0.95), broom=None),
    108: dict(ac=[-2.2, 1.6], jamb=1, planters=[], tins=[], cartons=[(-3.05, -0.50)], lamps=3, bin=(3.10, -0.50), broom=None),
    109: dict(ac=[-1.6], jamb=-1, planters=[(-0.55, -0.42, 0.8)], tins=[], cartons=[], lamps=3, bin=(-2.78, -0.45), broom=None),
    110: dict(ac=[1.9], jamb=-1, planters=[], tins=[(-3.0, -0.45, 1), (-2.95, -0.85, 2)], cartons=[(3.0, -1.12)], lamps=3, bin=None, broom=None)}


def front_kit(sb, n):
    W = sb.P.W; c = CFG.get(n)
    if not c:
        return
    rg = np.random.default_rng(n * 31); K = 'items_out'; zt = CZ + 0.5
    # the piers' faces, dirty
    for s_ in (-1, 1):
        x0, x1 = s_ * (W / 2 + 0.1) - 0.121, s_ * (W / 2 + 0.1) + 0.121; z0, z1 = -0.15, CZ + 0.40; vf, vb = -0.1215 - 0.0, V0 + 0.0
        uv = lambda a, b: [(a, 0), (b, 0), (b, 1), (a, 1)]
        vf = (V0 + 0.18) / 2 - 0.12 - (V0 + 0.18) / 2 - 0.002
        a, b = (0.02, 0.62) if s_ < 0 else (0.36, 0.96)
        sb.add('jambd_out', quad((x0, vf, z0), (x1, vf, z0), (x1, vf, z1), (x0, vf, z1), uv(a, b)), bevel=False)
        xo, xi = (x0, x1) if s_ < 0 else (x1, x0)
        if s_ < 0:
            sb.add('jambd_out', quad((xo, 0.0, z0), (xo, vf, z0), (xo, vf, z1), (xo, 0.0, z1), uv(0.6, 0.9)), bevel=False); sb.add('jambd_out', quad((xi, vf, z0), (xi, V0, z0), (xi, V0, z1), (xi, vf, z1), uv(0.1, 0.5)), bevel=False)
        else:
            sb.add('jambd_out', quad((xo, vf, z0), (xo, 0.0, z0), (xo, 0.0, z1), (xo, vf, z1), uv(0.1, 0.4)), bevel=False); sb.add('jambd_out', quad((xi, V0, z0), (xi, vf, z0), (xi, vf, z1), (xi, V0, z1), uv(0.5, 0.9)), bevel=False)
    j = c['jamb']; xj = j * (W / 2 + 0.1)
    # air conditioners, their drain down the pier to the pavement
    for k, x in enumerate(c['ac']):
        ac_unit(sb, x, CZ + 0.70 + 0.03 * k, j)
    if c['ac']:
        x = c['ac'][0]; tube(sb, K, round_path([(x + 0.3, -0.25, CZ + 0.70), (x + 0.3, -0.16, CZ + 0.58), (xj + j * 0.05, -0.16, CZ + 0.56), (xj + j * 0.05, -0.16, 0.10), (xj + j * 0.05, -0.30, -0.02)], 0.06), 0.014, 'plastic_grey')
    # cables: a bundle along the board's top, sagging between its clips, down to the meter box; an old conduit
    for q in range(3):
        P = []
        for t in np.linspace(0, 1, 25): P.append((-W / 2 - 0.15 + (W + 0.3) * t, -0.07 - 0.012 * q, zt + 0.075 + 0.018 * q - 0.035 * abs(math.sin(t * math.pi * 4 + q * 0.3)) + 0.008 * rg.normal()))
        tube(sb, K, P, 0.0075 if q else 0.011, 'plastic_black' if q != 1 else 'plastic_grey', None, 5)
    tube(sb, K, round_path([(xj, -0.15, zt + 0.08), (xj - j * 0.02, -0.15, zt - 0.2), (xj - j * 0.02, -0.15, 1.95)], 0.05), 0.012, 'plastic_grey')
    box(sb, K, 0.19, 0.11, 0.30, M_at(xj, -0.18, 1.66), 'plastic_grey'); box(sb, K, 0.11, 0.004, 0.09, M_at(xj, -0.237, 1.80), 'glass_dark'); box(sb, K, 0.02, 0.01, 0.05, M_at(xj + 0.07, -0.24, 1.74), 'plastic_black')
    tube(sb, K, [(xj - 0.05, -0.15, 1.66), (xj - 0.05, -0.15, 0.55), (xj - 0.02, -0.13, 0.50)], 0.010, 'plastic_black')
    box(sb, K, 0.16, 0.005, 0.10, M_at(-xj, -0.128, 1.88), 'crate_blue'); box(sb, K, 0.05, 0.006, 0.06, M_at(-xj, -0.130, 1.90), 'plastic_white')             # (the house number's plate)
    # a camera under the board, lamps on arms over it
    sb.add(K, p_cyl(0.028, 0.13, 12), M_at(-xj * 0.93, -0.22, GT - 0.09, rx=100), cell='plastic_white', bevel=False); box(sb, K, 0.05, 0.08, 0.04, M_at(-xj * 0.93, -0.12, GT - 0.09), 'plastic_white')
    L = c['lamps']
    for k in range(L):
        x = -W / 2 + W * (k + 0.5) / L; tube(sb, 'steel_out' if False else K, round_path([(x, -0.06, zt + 0.02), (x, -0.06, zt + 0.22), (x, -0.42, zt + 0.22), (x, -0.42, zt + 0.12)], 0.08), 0.010, 'plastic_black')
        sb.add(K, p_lathe([(0.012, 0.13), (0.03, 0.12), (0.10, 0.02), (0.105, 0.0), (0.095, 0.0), (0.028, 0.10)], 18), M_at(x, -0.42, zt + 0.0, rx=-18), cell='plastic_black' if n not in (104, 106) else 'pot_green', bevel=False); sb.add('lamp_out', p_ell(0.035, 0.035, 0.03, 10, 6, 0), M_at(x, -0.415, zt + 0.01), uv='tri', scale=1.0, bevel=False)
    for u, v, w in c['planters']: planter(sb, u, v, w, n)
    for u, v, sd in c['tins']: planter(sb, u, v, 0.3, sd, 'tin')
    if c['bin']:
        u, v = c['bin']; sb.add(K, p_lathe([(0, 0), (0.15, 0), (0.17, 0.48), (0.18, 0.50), (0.18, 0.54), (0.16, 0.54), (0.15, 0.40), (0, 0.38)], 20), M_at(u, v, FZ), cell='plastic_green' if n % 2 else 'plastic_grey', bevel=False)
        for q in range(7): sb.add(K, p_ell(0.05, 0.04, 0.035, 7, 4), M_at(u + rg.normal() * 0.06, v + rg.normal() * 0.06, FZ + 0.40 + 0.03 * rg.random(), rz=rg.uniform(0, 180)), cell=['napkin', 'can0', 'kraft', 'snack2', 'foil', 'can3', 'paper'][q], bevel=False)
        sb.solid_disc(u, v, 0.19, 0.55, 'bin')
    for u, v in c['cartons']:
        z = 0.0 if v < -0.95 else FZ; carton(sb, K, M_at(u, v, z, rz=8), 0.42, 0.32, 0.30, rg); carton(sb, K, M_at(u + 0.02, v, z + 0.30, rz=-6), 0.38, 0.30, 0.24, rg, True)
        for q in range(5): box(sb, K, 0.62, 0.006, 0.46, M_at(u + 0.30, v + 0.05 + q * 0.012, z + 0.0, rx=-7 - q, rz=4), 'cardboard')
        sb.solid_rect(u - 0.26, u + 0.62, v - 0.22, v + 0.22, 0.6, 'cartons')
    # a rubber mat at the door
    if n != 102:
        sb.add(K, S.p_rbox(min(1.1, sb.door_w - 0.1), 0.50, 0.012, 0.004, 1), M_at(sb.door_u, -0.45, FZ + 0.001), cell='rubber', bevel=False)


# ================================================================ inside, every shop
IN = {    # indoor unit (wall, s, z) · extinguisher · fan · frames (wall, s, z) · broom · clutter on the counter (u, v, z)
    101: dict(ac=('B', 1.9, 2.75), ext=('R', 5.35), fan=('R', 6.2, 2.45), frames=('B', 2.05, 1.75), broom=('R', 6.45), clutter=(-1.72, 5.42)),
    102: dict(ac=('B', 2.1, 2.75), ext=('B', -1.35), fan=('L', 1.6, 2.35), frames=('L', 5.2, 1.75), broom=('L', 5.35), clutter=None),
    103: dict(ac=('R', 6.2, 2.75), ext=('R', 6.6), fan=('L', 2.4, 2.35), frames=('R', 5.9, 1.75), broom=None, clutter=None),
    104: dict(ac=('L', 4.6, 2.75), ext=('L', 3.75), fan=('L', 5.4, 2.25), frames=('L', 6.4, 1.65), broom=('L', 6.4), clutter=(-2.62, 4.35)),
    105: dict(ac=('R', 2.2, 2.75), ext=('R', 0.75), fan=('B', 1.55, 2.25), frames=('B', 2.35, 1.65), broom=('B', 2.5), clutter=(-0.62, None)),
    106: dict(ac=('R', 4.6, 2.75), ext=('R', 0.75), fan=('L', 0.75, 2.35), frames=('R', 4.75, 1.65), broom=('R', 6.5), clutter=None),
    107: dict(ac=('R', 2.75, 2.70), ext=('R', 1.55), fan=('L', 6.95, 2.35), frames=('B', -0.35, 1.75), broom=('L', 7.35), clutter=(1.15, 6.55)),
    108: dict(ac=('B', 2.55, 2.75), ext=('R', 1.85), fan=('B', -2.1, 2.35), frames=('B', -1.75, 1.75), broom=('L', 7.55), clutter=(1.05, 6.55)),
    109: dict(ac=('R', 4.9, 2.75), ext=('L', 3.75), fan=('L', 5.2, 2.35), frames=('L', 5.95, 1.7), broom=('L', 6.35), clutter=(-2.30, 4.38)),
    110: dict(ac=('R', 1.35, 2.78), ext=('R', 0.62), fan=('B', 2.75, 2.45), frames=('B', 2.3, 1.7), broom=('B', 2.85), clutter=(0.85, 6.42))}


def inside_kit(sb, n):
    c = IN.get(n); W, D = sb.P.W, sb.P.D
    if not c:
        return
    rg = np.random.default_rng(n * 17); Mw = lambda q: WM(sb, q[0], q[1])
    split_ac(sb, Mw(c['ac']) @ M_at(0, 0, c['ac'][2])); extinguisher(sb, Mw(c['ext'])); wall_fan(sb, Mw(c['fan']) @ M_at(0, 0, c['fan'][2]))
    F = Mw(c['frames'])
    for k, (cell, x, z, w, h) in enumerate((('licence', -0.17, 0, 0.22, 0.30), ('kosher' if n in (101, 102, 103, 104, 108, 109) else 'calendar', 0.12, 0.03, 0.22, 0.30), ('calendar', -0.05, -0.36, 0.24, 0.30))):
        if k == 2 and n not in (101, 102, 103, 104, 108, 109): continue
        pic(sb, 'items', w + 0.03, h + 0.03, F @ M_at(x, -0.006, c['frames'][2] + z - 0.015, ry=rg.normal() * 1.2), 'plastic_black' if k < 2 else 'cardboard', 0.012); pic(sb, 'items', w, h, F @ M_at(x, -0.0145, c['frames'][2] + z, ry=0), cell, 0.004)
    if c['broom']: broom(sb, Mw(c['broom']) @ M_at(0, 0, FZ), c=['plastic_red', 'crate_green', 'crate_blue'][n % 3])
    if c['clutter']:
        u, v = c['clutter']; clutter(sb, M_at(u, v if v is not None else D - 1.12, FZ + 1.0, rz=180), rg)
    # by the door: the light switches, a socket with a plug, a mezuzah on the right post, an exit sign over the way out
    du, dw = getattr(sb, 'door_u', 0), getattr(sb, 'door_w', 1.4)
    if n != 102:
        tube(sb, 'items', [(du + dw / 2 + 0.004, V0 + 0.10, FZ + 1.45), (du + dw / 2 + 0.016, V0 + 0.10, FZ + 1.57)], 0.009, 'chrome', None, 6)
    box(sb, 'items', 0.34, 0.03, 0.15, M_at(du, V0 + 0.03, GT + 0.10, rz=180), 'exitsign')
    s = 'R' if du < 1 else 'L'; Ms = WM(sb, s, 0.35)
    for k in range(3): box(sb, 'items', 0.075, 0.010, 0.075, Ms @ M_at(-0.05 + k * 0.08, -0.005, 1.22), 'plastic_white'); box(sb, 'items', 0.03, 0.006, 0.045, Ms @ M_at(-0.05 + k * 0.08, -0.012, 1.235), 'ceramic')
    # a camera in the corner, cable trunking along the wall
    sb.add('items', p_ell(0.055, 0.055, 0.05, 12, 6), M_at(-W / 2 + 0.25, D - 0.25, CZ - 0.05, rx=180), cell='plastic_black', bevel=False); box(sb, 'items', 0.02, D - 0.6, 0.02, M_at(-W / 2 + 0.012, D / 2, CZ - 0.12), 'plastic_white')


# ================================================================ inside, each shop's own
def i101(sb):
    """the kiosk: cigarettes behind the counter, papers, lottery, a coffee corner, lollipops, bread, ice, postcards"""
    W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(1101); Mb = WM(sb, 'B', -0.6)
    # the counter's top: a scratch-ticket dispenser, papers, gum, lollipops on a stand, lighters
    C = M_at(0, 5.30, FZ + 1.0)
    for k in range(4): pic(sb, 'items', 0.11, 0.17, C @ M_at(-1.05 + k * 0.115, -0.10, 0.02 + 0.02 * (k % 2), rx=-12), 'scratch' if k % 2 else 'lotto')
    box(sb, 'items', 0.50, 0.16, 0.02, C @ M_at(-0.88, -0.04, 0), 'plastic_black')
    for k in range(9): box(sb, 'items', 0.29, 0.38, 0.007, C @ M_at(-1.98, 0.02, k * 0.007, rz=rg.normal() * 3), 'news%d' % (k % 4))
    sb.add('items', p_cyl(0.07, 0.10, 16), C @ M_at(0.82, -0.10, 0), cell='juice_red', bevel=False)
    for q in range(16):
        a = q * 2.4; r = 0.055 * math.sqrt((q + 0.5) / 16); x, y = 0.82 + r * math.cos(a), -0.10 + r * math.sin(a); tube(sb, 'items', [(x, y, 0.08), (x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a), 0.20)], 0.002, 'plastic_white', C, 4); sb.add('items', p_ell(0.016, 0.016, 0.016, 8, 5), C @ M_at(x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a), 0.205), cell='candy%d' % (q % 4), bevel=False)
    # a coffee corner on the back cabinet, cups; a radio
    m = Mb @ M_at(-1.35, -0.28, FZ + 0.93); sb.add('items', S.p_rbox(0.34, 0.36, 0.40, 0.03, 2), m, cell='plastic_black', bevel=False); box(sb, 'items', 0.28, 0.02, 0.10, m @ M_at(0, -0.185, 0.27), 'chrome'); box(sb, 'items', 0.26, 0.10, 0.02, m @ M_at(0, -0.21, 0.02), 'chrome'); tube(sb, 'items', [(0, -0.20, 0.24), (0, -0.22, 0.17)], 0.015, 'chrome', m); coffee_glass(sb, m @ M_at(0, -0.21, 0.042))
    for k in range(3): cup_like(sb, m @ M_at(0.27 + k * 0.09, -0.05, 0), 9 + 4 * k)
    # a yellow lottery stand by the counter, a postcard spinner at the glass, sacks of charcoal, bread in crates, water
    L = M_at(2.45, 5.95, FZ, rz=-90); box(sb, 'items', 0.62, 0.30, 1.02, L, 'crate_yellow'); box(sb, 'items', 0.66, 0.36, 0.03, L @ M_at(0, 0, 1.02, rx=6), 'plastic_white'); pic(sb, 'items', 0.62, 0.62, L @ M_at(0, 0.14, 1.12), 'lotto', 0.02); [pic(sb, 'items', 0.13, 0.17, L @ M_at(-0.2 + 0.2 * k, 0.05, 1.05, rx=-20), 'ticketroll') for k in range(3)]; sb.solid_rect(2.25, 2.70, 5.62, 6.28, 1.7, 'lotto')
    spinner(sb, 0.62, 0.72, ['mag4', 'mag1', 'print0', 'print1', 'print2', 'calendar'], rg)
    for k in range(3): crate_of(sb, M_at(-0.65, 4.35 - 0.0, FZ + k * 0.20, rz=rg.normal() * 3), 'crate_blue', lambda M: sb.add('items', p_rbox(0.24, 0.11, 0.10, 0.035, 2), M, cell='bread', bevel=False), (2, 3), 0.56, 0.38, 0.19)
    sb.solid_rect(-0.95, -0.35, 4.14, 4.56, 0.65, 'bread')
    # hooks of batteries, lighters and chargers on the gondola's end, magazines over the papers
    for r in range(4):
        for k in range(4): pic(sb, 'items', 0.10, 0.15, M_at(-0.86 + k * 0.14, 1.52, FZ + 0.42 + r * 0.27), 'pack%d' % ((r * 4 + k) % 8), 0.02); tube(sb, 'items', [(-0.86 + k * 0.14, 1.55, FZ + 0.585 + r * 0.27), (-0.86 + k * 0.14, 1.45, FZ + 0.585 + r * 0.27)], 0.002, 'chrome', None, 4)
    Mr = WM(sb, 'R', 1.45)
    for k in range(4): pic(sb, 'items', 0.19, 0.25, Mr @ M_at(-0.3 + k * 0.2, -0.05, FZ + 1.45, rx=-10), 'mag%d' % k)
    for k in range(3): snack_strip(sb, M_at(-0.30 + 0.0, 2.0 + k * 0.7, FZ + 0.5), rg)


def cup_like(sb, M, n):
    for k in range(n): sb.add('items', p_cyl(0.030, 0.009, 12, 0.036), M @ M_at(0, 0, k * 0.009), cell='plastic_white' if k % 2 else 'ceramic', bevel=False)


def snack_strip(sb, M, rg):
    """a hanging strip of small packets clipped to a shelf's edge"""
    for k in range(5): pic(sb, 'items', 0.09, 0.12, M @ M_at(0.03, 0, 0.55 - k * 0.13, rz=90, rx=rg.normal() * 4), 'candy%d' % int(rg.integers(0, 4)), 0.012)


def i103(sb):
    """the falafel place: pickles in big jars, chickpea sacks, oil cans, pitas, knives, ladles, napkins, an extractor hood"""
    W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(1103)
    # over the fryer and the grill: a steel hood with its duct
    pr = p_prism([(0, 0), (0.95, 0), (0.95, 0.10), (0.35, 0.42), (0, 0.42)], 2.15, 'x') if False else None
    for x0, x1 in ((-3.2, -0.80),):
        sb.add('stainless', p_box(x1 - x0, 0.92, 0.12), M_at((x0 + x1) / 2, D - 0.47, FZ + 2.12), grain=0); sb.add('stainless', p_box(x1 - x0 - 0.3, 0.55, 0.34), M_at((x0 + x1) / 2, D - 0.30, FZ + 2.24), grain=0); sb.add('stainless', p_cyl(0.17, 0.75, 18), M_at(-2.6, D - 0.30, FZ + 2.55), bevel=False)
        for k in range(5): sb.add('black', p_box(0.40, 0.30, 0.01), M_at(x0 + 0.3 + k * 0.46, D - 0.45, FZ + 2.112), bevel=False)
    # the ledge at the right: napkin boxes, sauce bottles, salt, a tray left behind with a pita
    for k, v in enumerate((2.2, 3.3, 4.4, 5.5)):
        L = M_at(W / 2 - 0.18, v + 0.42, FZ + 1.12); box(sb, 'items', 0.12, 0.10, 0.13, L, 'chrome'); box(sb, 'items', 0.08, 0.104, 0.09, L @ M_at(0, 0, 0.02), 'napkin')
        for q, c in enumerate(('tahini', 'amba', 'plastic_red')): sb.add('items', p_lathe([(0, 0), (0.026, 0), (0.028, 0.12), (0.012, 0.15), (0.006, 0.19), (0, 0.19)], 12), L @ M_at(-0.02 + 0.01 * q, 0.13 + q * 0.065, 0), cell=c, bevel=False)
    T = M_at(W / 2 - 0.19, 3.28, FZ + 1.122, rz=84); box(sb, 'items', 0.30, 0.22, 0.012, T, 'plastic_red'); sb.add('items', p_ell(0.07, 0.05, 0.03, 12, 5), T @ M_at(-0.04, 0, 0.012), cell='pita', bevel=False); box(sb, 'items', 0.10, 0.12, 0.004, T @ M_at(0.09, 0.02, 0.012, rz=20), 'napkin'); can(sb, T, 0.10, -0.06, 0.012, 'can0')
    # big glass jars of pickles, peppers and olives on the return counter's back and a shelf behind the seller
    Mk = WM(sb, 'L', 4.4)
    for z in (1.55, 1.95):
        sb.add('stainless', p_box(2.6, 0.26, 0.02), Mk @ M_at(0, -0.13, FZ + z), grain=0)
    for k in range(9):
        x = -1.15 + k * 0.28; c = ['pickle', 'tomato', 'onion', 'eggplant', 'pickle', 'cabbage_red', 'schug', 'carrot', 'pickle'][k]; J = Mk @ M_at(x, -0.13, FZ + 1.57)
        sb.add('items', p_cyl(0.085, 0.19, 16), J @ M_at(0, 0, 0.006), cell=c, bevel=False); sb.add('case', p_lathe([(0, 0), (0.098, 0), (0.10, 0.22), (0.08, 0.26), (0, 0.26)], 16), J, uv='tri', scale=1.0, bevel=False); sb.add('items', p_cyl(0.082, 0.02, 16), J @ M_at(0, 0, 0.255), cell='plastic_red', bevel=False)
    for k in range(11): sb.add('items', p_cyl(0.052, 0.115, 14), Mk @ M_at(-1.2 + k * 0.125, -0.13, FZ + 1.972), cell='tin%d' % (k % 4), bevel=False); sb.add('items', p_cyl(0.052, 0.115, 14), Mk @ M_at(-1.2 + k * 0.125, -0.13, FZ + 2.09), cell='tin%d' % ((k + 1) % 4), bevel=False) if k % 4 else None
    for k in range(6): box(sb, 'items', 0.13, 0.13, 0.27, Mk @ M_at(0.35 + k * 0.15, -0.13, FZ + 1.972), 'foil' if k % 2 else 'groc9')
    # knives on a magnet strip, ladles on hooks
    H = WM(sb, 'L', 2.4); box(sb, 'items', 0.75, 0.02, 0.04, H @ M_at(0, -0.01, FZ + 1.62), 'plastic_black')
    for k in range(6): h = 0.16 + 0.03 * (k % 3); box(sb, 'items', 0.035, 0.004, h, H @ M_at(-0.3 + k * 0.11, -0.024, FZ + 1.62 - h * 0.7), 'chrome'); box(sb, 'items', 0.026, 0.016, 0.10, H @ M_at(-0.3 + k * 0.11, -0.024, FZ + 1.62 + h * 0.3), 'plastic_black' if k % 2 else 'wood_dark')
    for k in range(4): x = 0.55 + k * 0.11; tube(sb, 'items', [(x, -0.03, FZ + 1.66), (x, -0.03, FZ + 1.36)], 0.005, 'chrome', H, 5); sb.add('items', p_ell(0.045, 0.045, 0.03, 12, 5), H @ M_at(x, -0.05, FZ + 1.33), cell='chrome', bevel=False)
    # stock on the floor by the fridge: chickpea sacks, oil cans, a crate of cabbages, bags of pitas on the counter
    for k in range(4): sb.add('items', S.p_rbox(0.52, 0.34, 0.15, 0.05, 2), M_at(0.35, D - 0.32, FZ + k * 0.14, rz=rg.normal() * 5), cell='sack', bevel=False); pic(sb, 'items', 0.26, 0.10, M_at(0.35, D - 0.50, FZ + 0.02 + k * 0.14), 'tin2')
    sb.solid_rect(0.06, 0.64, D - 0.52, D, 0.6, 'sacks')
    for k in range(4): sb.add('items', S.p_rbox(0.22, 0.17, 0.30, 0.025, 1), M_at(1.0 + (k % 2) * 0.25, D - 0.16 - (k // 2) * 0.2, FZ), cell='oil' if k % 2 else 'crate_yellow', bevel=False); sb.add('items', p_cyl(0.022, 0.03, 10), M_at(1.0 + (k % 2) * 0.25, D - 0.16 - (k // 2) * 0.2, FZ + 0.30), cell='plastic_red', bevel=False)
    sb.solid_rect(0.86, 1.40, D - 0.50, D, 0.35, 'oil')
    crate_of(sb, M_at(-3.0, 0.75, FZ, rz=90), 'crate_green', lambda M: sb.add('items', p_ell(0.085, 0.085, 0.075, 12, 7), M, cell='cabbage', bevel=False), (3, 2)); crate_of(sb, M_at(-3.0, 0.75, FZ + 0.28, rz=92), 'crate_red', lambda M: sb.add('items', p_ell(0.045, 0.045, 0.04, 9, 6), M @ M_at(0, 0, 0.17), cell='tomato', bevel=False), (5, 4)); sb.solid_rect(-3.22, -2.78, 0.45, 1.05, 0.6, 'crates')
    for k in range(3): sb.add('items', S.p_rbox(0.24, 0.24, 0.13, 0.05, 2), M_at(-0.50, 6.06, FZ + 1.0 + k * 0.0) @ M_at(0, 0.0, k * 0.12, rz=k * 20), cell='pita', bevel=False) if False else None
    # a bin for trays by the way out
    B = M_at(W / 2 - 0.28, 0.72 + 5.75, FZ); box(sb, 'items', 0.42, 0.42, 0.92, B, 'wood_dark'); box(sb, 'items', 0.24, 0.01, 0.16, B @ M_at(-0.0, -0.212, 0.66), 'plastic_black'); [box(sb, 'items', 0.32, 0.24, 0.012, B @ M_at(rg.normal() * 0.01, 0, 0.92 + k * 0.014, rz=rg.normal() * 5), 'plastic_red') for k in range(6)]; sb.solid_rect(W / 2 - 0.5, W / 2 - 0.06, 6.26, 6.68, 1.0, 'bin')
    can_tower(sb, M_at(2.45, D - 0.45, FZ + 2.05) if False else M_at(1.62 + 0.0, D - 0.16, FZ), rg)


def can_tower(sb, M, rg, n=5):
    for r in range(n):
        for k in range(n - r): can(sb, M, (k - (n - r - 1) / 2) * 0.07, 0, r * 0.122, 'can%d' % (r % 3))


def i104(sb):
    """the bakery: paper bags, stacked trays, baguettes in baskets, cakes under glass, jam and honey, scales, a rolling pin"""
    W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(1104); V = M_at(0, 3.98, FZ + 1.335)
    for k, x in enumerate((0.05, 0.75, 1.45)):          # (cakes under glass bells on the case's top)
        sb.add('items', p_lathe([(0, 0), (0.07, 0), (0.015, 0.02), (0.015, 0.08), (0.14, 0.095), (0.14, 0.105), (0, 0.105)], 22), V @ M_at(x, 0, 0), cell='ceramic', bevel=False)
        sb.add('items', p_cyl(0.105, 0.075, 22), V @ M_at(x, 0, 0.105), cell=['cake_choc', 'cheesecake', 'bread'][k], bevel=False); [sb.add('items', p_ell(0.013, 0.013, 0.012, 7, 4), V @ M_at(x + 0.08 * math.cos(q * 0.7), 0.08 * math.sin(q * 0.7), 0.184), cell=['strawberry', 'berry', 'sugar'][k], bevel=False) for q in range(9)]
        sb.add('case', p_lathe([(0.128, 0.106), (0.13, 0.20), (0.09, 0.27), (0.0, 0.295)], 20), V, uv='tri', scale=1.0, bevel=False) if False else sb.add('case', p_lathe([(0.128, 0.106), (0.13, 0.20), (0.09, 0.27), (0.0, 0.295)], 20), V @ M_at(x, 0, 0), uv='tri', scale=1.0, bevel=False); sb.add('items', p_ell(0.014, 0.014, 0.014, 8, 5), V @ M_at(x, 0, 0.30), cell='chrome', bevel=False)
    for k in range(3):                                   # (paper bags standing in a box, a roll of string)
        for q in range(9): pic(sb, 'items', 0.16 + 0.03 * k, 0.26 + 0.04 * k, V @ M_at(2.02 + k * 0.22, -0.08 + q * 0.012, 0, rx=-4), 'bag0' if k != 1 else 'paper', 0.004)
    sb.add('items', p_cyl(0.05, 0.09, 14), V @ M_at(1.86, 0.05, 0), cell='jute', bevel=False)
    # scales on the till counter; a rolling pin and dough on the board behind; trays
    s = M_at(-2.05, 4.42, FZ + 1.03); sb.add('items', S.p_rbox(0.28, 0.24, 0.08, 0.02, 1), s, cell='plastic_white', bevel=False); sb.add('items', p_cyl(0.13, 0.012, 20), s @ M_at(0, 0, 0.09), cell='chrome', bevel=False); box(sb, 'items', 0.14, 0.02, 0.05, s @ M_at(0, 0.12, 0.05, rx=15), 'screen_off')
    # tall baskets of baguettes and round loaves by the door side, a crate of rolls
    for k, (u, v) in enumerate(((-0.62, 3.05), (2.72, 2.62), (2.72, 3.08))):
        sb.add('items', p_lathe([(0, 0), (0.15, 0), (0.19, 0.42), (0.20, 0.44), (0.17, 0.43), (0.14, 0.03)], 18), M_at(u, v, FZ), cell='basket', bevel=False)
        for q in range(9): a = q * 2.4; r = 0.10 * math.sqrt(q / 9); sb.add('items', p_lathe([(0, 0), (0.022, 0.02), (0.031, 0.10), (0.031, 0.46), (0.02, 0.54), (0, 0.56)], 9), M_at(u + r * math.cos(a), v + r * math.sin(a), FZ + 0.12, rx=-9 * math.sin(a), ry=9 * math.cos(a)), cell='bread' if q % 3 else 'challah', bevel=False)
        sb.solid_disc(u, v, 0.21, 0.9, 'basket')
    # a big mixer beside the oven, flour with its name on the sack, a stack of black trays, an apron on a hook
    m = M_at(-1.85, D - 0.55, FZ); sb.add('items', S.p_rbox(0.44, 0.52, 0.35, 0.05, 2), m, cell='powder_white', bevel=False); sb.add('items', S.p_rbox(0.24, 0.20, 0.72, 0.04, 2), m @ M_at(0, 0.18, 0.35), cell='powder_white', bevel=False); sb.add('items', S.p_rbox(0.26, 0.56, 0.24, 0.06, 2), m @ M_at(0, 0, 0.98), cell='powder_white', bevel=False); sb.add('items', p_lathe([(0, 0), (0.12, 0.01), (0.19, 0.14), (0.20, 0.34), (0.21, 0.35), (0.18, 0.33), (0, 0.28)], 20), m @ M_at(0, -0.10, 0.42), cell='chrome', bevel=False); tube(sb, 'items', [(0, -0.10, 0.98), (0, -0.10, 0.62)], 0.03, 'chrome', m); sb.solid_rect(-2.12, -1.6, D - 0.85, D - 0.2, 1.25, 'mixer')
    for k in range(3): sb.add('items', S.p_rbox(0.46, 0.30, 0.15, 0.05, 2), M_at(-W / 2 + 0.36, D - 1.05, FZ + k * 0.15, rz=90 + rg.normal() * 6), cell='sackf', bevel=False)
    sb.solid_rect(-W / 2 + 0.15, -W / 2 + 0.58, D - 1.32, D - 0.78, 0.5, 'sacks')
    A = WM(sb, 'L', 5.55 + 0.35); tube(sb, 'items', [(0, -0.01, 1.72), (0, -0.07, 1.72), (0, -0.08, 1.75)], 0.006, 'chrome', A); sb.add('leaves', p_grid(lambda s_, t: ((s_ - 0.5) * (0.12 + 0.34 * min(1, t * 2)), -0.05 - 0.025 * math.sin(s_ * 9) * t, 1.72 - 0.85 * t), 8, 8), A, cell='flour', bevel=False)
    T = M_at(-0.62, D - 1.22, FZ)
    # a table of loaves in front of the case, price cards on the glass, jam and honey on the shelf's top
    for k in range(10): sb.add('items', p_cyl(0.036, 0.085, 14), WM(sb, 'L', 2.1) @ M_at(-1.05 + k * 0.10, -0.15, FZ + 2.12), cell='jar%d' % (k // 4), bevel=False); sb.add('items', p_cyl(0.037, 0.014, 14), WM(sb, 'L', 2.1) @ M_at(-1.05 + k * 0.10, -0.15, FZ + 2.205), cell='foil', bevel=False)
    for k in range(5): box(sb, 'items', 0.36, 0.24, 0.05, WM(sb, 'L', 2.1) @ M_at(0.45, -0.15, FZ + 2.12 + k * 0.05, rz=rg.normal() * 4), 'box_white')
    for k, (t, x) in enumerate((('בורקס 9', 0.0), ('רוגלך 35', 1.0), ('חלה 14', 2.1))): hand_sign(sb, M_at(x, 3.41, FZ + 1.0), 0, -0.015, 0, 0.20, 0.10, [(t, 0.4)], bg='#fbf3dc', fg='#4a2e1a')


def helmet(sb, M, c):
    """a bicycle helmet: a long shell with vents, a rim, straps"""
    E = p_ell(0.135, 0.105, 0.105, 18, 8, 0); E.V = [(x * (1.0 + 0.10 * (x > 0) * x / 0.135), y, z * (1 - 0.15 * (x / 0.135) ** 2)) for x, y, z in E.V]; sb.add('items', E, M @ M_at(0, 0, 0.02), cell=c, bevel=False)
    for q in (-0.05, 0.0, 0.05): tube(sb, 'items', [(0.115 * math.cos(a), q * (0.6 + 0.4 * math.sin(a)), 0.024 + 0.106 * math.sin(a) * (1 - (q / 0.105) ** 2 * 0.55)) for a in np.linspace(0.35, 2.75, 9)], 0.008, 'plastic_black', M, 5)
    tube(sb, 'items', [(0.132 * math.cos(a), 0.103 * math.sin(a), 0.022) for a in np.linspace(0, 2 * math.pi, 21)], 0.007, 'plastic_black', M, 5)


def floor_pump(sb, u, v, c, rz=0):
    M = M_at(u, v, FZ, rz=rz); box(sb, 'items', 0.22, 0.07, 0.02, M, 'plastic_black'); sb.add('items', p_cyl(0.020, 0.50, 14), M @ M_at(0, 0, 0.02), cell=c, bevel=False); tube(sb, 'items', [(0, 0, 0.5), (0, 0, 0.66)], 0.006, 'chrome', M); tube(sb, 'items', [(-0.13, 0, 0.67), (0.13, 0, 0.67)], 0.014, 'grip', M); sb.add('items', p_cyl(0.035, 0.03, 16), M @ M_at(0, -0.035, 0.10, rx=90), cell='ceramic', bevel=False)
    tube(sb, 'items', [(0.02, 0, 0.05), (0.12, 0.02, 0.12), (0.16, 0.0, 0.35), (0.08, 0, 0.55), (0.03, 0, 0.50)], 0.006, 'rubber', M)


def i105(sb):
    """the bike shop: real helmets, pumps, tubes in their boxes, locks, bottles, lights, wheels on the ceiling, a compressor"""
    W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(1105); cols = ['frame_red', 'frame_teal', 'frame_yellow', 'frame_black', 'frame_white', 'frame_blue']; Mh = WM(sb, 'R', 1.7)
    for r, z in enumerate((1.1, 1.6)):
        for k in range(4): helmet(sb, Mh @ M_at(-0.5 + k * 0.33, -0.16, FZ + z + 0.025, rz=70 + rg.normal() * 14), cols[(k + r * 3) % 6])
    sb.add('wood', p_box(1.4, 0.30, 0.025), Mh @ M_at(0, -0.15, FZ + 0.60), grain=0); sb.add('wood', p_box(1.4, 0.30, 0.025), Mh @ M_at(0, -0.15, FZ + 2.05), grain=0); sb.add('wood', p_box(1.4, 0.30, 0.025), Mh @ M_at(0, -0.15, FZ + 0.12), grain=0)
    for k in range(9):
        for q in range(2 + (k % 3 == 0)): box(sb, 'items', 0.085, 0.10, 0.085, Mh @ M_at(-0.62 + k * 0.10, -0.12, FZ + 0.625 + q * 0.087, rz=rg.normal() * 5), 'tubebox%d' % (k // 3))
    for k in range(5): c = cols[k]; sb.add('items', p_lathe([(0, 0), (0.035, 0), (0.036, 0.08), (0.031, 0.10), (0.036, 0.12), (0.036, 0.17), (0.02, 0.19), (0.014, 0.21), (0, 0.21)], 14), Mh @ M_at(0.32 + k * 0.08, -0.12 - 0.05 * (k % 2), FZ + 0.625), cell=c, bevel=False)
    for k in range(6): carton(sb, 'items', Mh @ M_at(-0.5 + k * 0.21, -0.15, FZ + 2.075), 0.19, 0.24, 0.15 + 0.08 * (k % 2), rg)
    for k in range(4): box(sb, 'items', 0.28, 0.24, 0.12, Mh @ M_at(-0.5 + k * 0.32, -0.15, FZ + 0.145), ['cardboard', 'crate_blue', 'box_black', 'cardboard'][k])
    floor_pump(sb, 2.45, 2.72, 'frame_yellow', 80); floor_pump(sb, 2.62, 3.0, 'frame_blue', 40)
    # U-locks, chains, bells and lights on hooks under the pegboard's end; wheels hanging from the ceiling
    Mr = WM(sb, 'R', 4.8)
    for k in range(4):
        x = -1.35 + k * 0.17; tube(sb, 'items', round_path([(x - 0.05, -0.05, FZ + 2.02), (x - 0.05, -0.05, FZ + 2.24), (x + 0.05, -0.05, FZ + 2.24), (x + 0.05, -0.05, FZ + 2.02)], 0.045), 0.008, 'plastic_black', Mr); tube(sb, 'items', [(x - 0.065, -0.05, FZ + 2.01), (x + 0.065, -0.05, FZ + 2.01)], 0.014, cols[k], Mr)
    for k in range(5): x = 0.2 + k * 0.2; pic(sb, 'items', 0.09, 0.15, Mr @ M_at(x, -0.035, FZ + 2.05), 'pack%d' % (k + 1), 0.03)
    for k, (u, v) in enumerate(((-0.5, 3.6), (0.15, 3.7), (0.8, 3.5), (-0.3, 5.2), (0.4, 5.3))): wheel(sb, M_at(u, v, CZ - 0.80, rz=70 + 15 * k), 0, 0.0, 0.33); tube(sb, 'items', [(u, v, CZ), (u, v, CZ - 0.47)], 0.004, 'chrome', None, 4)
    # the bench: an open tool box, a truing stand with a wheel, oil, rags, a radio; a red compressor under it
    T = Mr @ M_at(0.55, -0.36, FZ + 0.92); box(sb, 'items', 0.42, 0.20, 0.13, T, 'tool_red'); box(sb, 'items', 0.42, 0.02, 0.16, T @ M_at(0, 0.10, 0.12, rx=-15), 'tool_red'); [tube(sb, 'items', [(-0.17 + q * 0.05, -0.05, 0.12), (-0.14 + q * 0.05, 0.05, 0.17)], 0.007, ['chrome', 'tool_blue', 'crate_yellow'][q % 3], T, 5) for q in range(7)]
    for k, c in enumerate(('crate_yellow', 'plastic_red', 'tool_blue')): sb.add('items', p_lathe([(0, 0), (0.026, 0), (0.026, 0.14), (0.010, 0.16), (0.004, 0.20), (0, 0.20)], 12), Mr @ M_at(0.95 + k * 0.07, -0.14, FZ + 0.92), cell=c, bevel=False)
    sb.add('items', p_grid(lambda s_, t: ((s_ - 0.5) * 0.26, (t - 0.5) * 0.2, 0.012 + 0.018 * math.sin(s_ * 11 + t * 5) * math.sin(t * 9)), 8, 8), Mr @ M_at(0.12, -0.42, FZ + 0.925), cell='petal_blue', bevel=False)
    C = Mr @ M_at(-0.75, -0.30, FZ + 0.27); sb.add('items', p_cyl(0.13, 0.50, 18), C @ M_at(-0.25, 0, 0.15, ry=90), cell='tool_red', bevel=False); box(sb, 'items', 0.22, 0.14, 0.12, C @ M_at(0, 0, 0.27), 'plastic_black'); tube(sb, 'items', [(0.25, 0, 0.15), (0.36, -0.12, 0.10), (0.30, -0.25, 0.02), (0.10, -0.28, 0.02), (0.0, -0.2, 0.02)], 0.009, 'crate_yellow', C)
    # boxes of new bikes against the back wall, a basket of bells and lights on the counter
    for k in range(3): box(sb, 'items', 0.95, 0.16, 0.78, M_at(-2.35, D - 0.14 - k * 0.18, FZ, rx=-3), 'cardboard'); pic(sb, 'items', 0.22, 0.22, M_at(-2.35, D - 0.14 - k * 0.18 - 0.088, FZ + 0.30, rx=-3), 'tubebox1', 0.003)
    sb.solid_rect(-2.86, -1.86, D - 0.65, D, 0.8, 'boxes')
    B = M_at(0.05 + 0.0, D - 1.02, FZ + 1.0); sb.add('items', p_lathe([(0, 0), (0.10, 0), (0.13, 0.07), (0.12, 0.07), (0.09, 0.01)], 14), B, cell='basket', bevel=False); [sb.add('items', p_ell(0.022, 0.022, 0.018, 9, 5), B @ M_at(0.06 * math.cos(q * 1.1), 0.06 * math.sin(q * 1.1), 0.04 + 0.02 * (q % 2)), cell=['chrome', 'frame_red', 'brass', 'frame_yellow'][q % 4], bevel=False) for q in range(9)]


def i106(sb):
    """the florist: watering cans, ribbons on a rail, vases, seeds on a stand, bags of soil, wrapped bunches, petals on the floor"""
    W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(1106)
    # ribbons on a rail over the table, scissors, a spray bottle, cards; petals and leaves fallen on the floor
    R = M_at(1.35, 5.06, FZ + 0.93); [tube(sb, 'items', [(x, 0, 0), (x, 0, 0.42)], 0.008, 'chrome', R) for x in (-0.6, 0.6)]; tube(sb, 'items', [(-0.62, 0, 0.42), (0.62, 0, 0.42)], 0.008, 'chrome', R)
    for k in range(11):
        c = ['ribbon', 'petal_pink', 'petal_white', 'petal_yellow', 'petal_purple', 'leaf', 'petal_blue', 'petal_orange'][k % 8]; x = -0.52 + k * 0.104; sb.add('items', p_cyl(0.05, 0.05, 16), R @ M_at(x - 0.025, 0, 0.42, ry=90), cell=c, bevel=False); box(sb, 'items', 0.035, 0.002, 0.10 + 0.10 * rg.random(), R @ M_at(x, -0.05, 0.22), c)
    s = M_at(1.95, 4.75, FZ + 0.932, rz=30); [tube(sb, 'items', [(0, 0, 0.004), (0.10, q * 0.012, 0.004)], 0.004, 'chrome', s, 4) for q in (-1, 1)]; [tube(sb, 'items', [(-0.03 + 0.02 * math.cos(a), q * 0.022 + 0.016 * math.sin(a), 0.005) for a in np.linspace(0, 6.28, 11)], 0.004, 'plastic_red', s, 4) for q in (-1, 1)]
    sb.add('items', p_lathe([(0, 0), (0.04, 0), (0.042, 0.13), (0.016, 0.17), (0.016, 0.20), (0, 0.20)], 14), M_at(0.62, 4.52, FZ + 0.93), cell='bottle_green', bevel=False); box(sb, 'items', 0.03, 0.09, 0.03, M_at(0.62, 4.50, FZ + 1.13), 'plastic_white')
    for q in range(90):
        a = rg.random(); u, v = (0.3 + 2.2 * rg.random(), 4.0 + 1.6 * rg.random()) if q < 55 else (-2.0 + 0.6 * rg.random(), 1.2 + 4.2 * rg.random())
        sb.add('leaves', leaf_part(0.035 + 0.05 * a, 0.02 + 0.015 * a, droop=0.3, nt=2, ns=2), M_at(u, v, FZ + 0.006, rz=rg.uniform(0, 360), rx=90 + rg.normal() * 9), cell=['petal_red', 'leaf', 'petal_pink', 'leaf', 'petal_white', 'foliage'][q % 6], bevel=False)
    # vases of glass and glaze on a shelf over the pots, watering cans, bags of soil by the wall
    Mr = WM(sb, 'R', 2.25)
    for k in range(8):
        x = -0.95 + k * 0.27; h = 0.18 + 0.14 * rg.random(); r = 0.05 + 0.03 * rg.random(); c = ['pot_white', 'petal_blue', 'terracotta', 'pot_green', 'ceramic', 'crate_yellow', 'pot_black', 'petal_pink'][k]
        sb.add('items', p_lathe([(0, 0), (r * 0.7, 0), (r, h * 0.35), (r * 0.75, h * 0.7), (r * 0.45, h * 0.88), (r * 0.62, h), (r * 0.5, h), (r * 0.3, h * 0.86)], 18), Mr @ M_at(x, -0.15, FZ + 2.12), cell=c, bevel=False)
    for k, (u, v, c) in enumerate(((2.62, 6.35, 'zinc'), (2.35, 6.55, 'plastic_green'))):
        m = M_at(u, v, FZ, rz=140 + 60 * k); sb.add('items', p_lathe([(0, 0), (0.10, 0), (0.105, 0.20), (0.07, 0.25), (0.06, 0.25), (0.09, 0.19), (0.0, 0.12)], 18), m, cell=c, bevel=False); tube(sb, 'items', [(0.09, 0, 0.05), (0.22, 0, 0.18), (0.30, 0, 0.30)], 0.014, c, m); sb.add('items', p_cyl(0.02, 0.03, 12, 0.045), m @ M_at(0.30, 0, 0.30, ry=45), cell=c, bevel=False); tube(sb, 'items', [(0.05, 0, 0.25), (0.0, 0, 0.36), (-0.10, 0, 0.32), (-0.13, 0, 0.18), (-0.10, 0, 0.08)], 0.008, c, m)
    for k in range(5): sb.add('items', S.p_rbox(0.52, 0.34, 0.13, 0.045, 2), M_at(W / 2 - 0.36, 4.75 + 0.0, FZ + k * 0.12, rz=90 + rg.normal() * 6), cell='soil' if k % 2 else 'plastic_green', bevel=False); pic(sb, 'items', 0.24, 0.10, M_at(W / 2 - 0.545, 4.75, FZ + 0.01 + k * 0.12, rz=-90), 'seed0', 0.004)
    sb.solid_rect(W / 2 - 0.56, W / 2, 4.46, 5.04, 0.65, 'soil')
    spinner(sb, 0.10, 0.85, ['seed0', 'seed1', 'seed2'], rg, 1.5, 0.55, 4, 0.09, 0.13)
    # wrapped bunches standing in a tin tub at the middle, a crate of small pots
    for k, (u, v, c) in enumerate(((0.0, 6.05 - 2.9, 'wrap_pink'), (0.24, 3.28, 'kraft'), (0.03, 3.45, 'paper'))):
        zinc_bucket(sb, M_at(0, 0, 0), u, v, FZ, 0.12, 0.26); sb.add('items', p_lathe([(0.03, 0.0), (0.13, 0.30), (0.125, 0.30), (0.02, 0.02)], 12), M_at(u, v, FZ + 0.16), cell=c, bevel=False); flower_bunch(sb, M_at(0, 0, 0), u, v, FZ + 0.24, 10, [['petal_red', 'petal_white'], ['petal_yellow', 'petal_orange'], ['petal_purple', 'petal_pink']][k], 0.28, 0.11, 40 + k, ['rose', 'tulip', 'carn'][k])
    sb.solid_rect(-0.16, 0.40, 2.98, 3.60, 0.8, 'tubs')
    crate_of(sb, M_at(2.5, 6.0 - 0.25, FZ, rz=90), 'crate_wood', lambda M: (sb.add('items', p_lathe([(0, 0), (0.045, 0), (0.058, 0.10), (0.052, 0.10), (0.04, 0.02)], 12), M, cell='terracotta', bevel=False), sb.add('items', p_ell(0.05, 0.05, 0.06, 9, 5), M @ M_at(0, 0, 0.09), cell='succulent', bevel=False)), (4, 3), 0.5, 0.36, 0.13) if False else None


INSIDE = {101: i101, 103: i103, 104: i104, 105: i105, 106: i106}


# ================================================================ round 2: the middle of the rooms, the fronts of the counters, the walls
def m101(sb):
    rg = np.random.default_rng(2101)
    for i in range(2):
        for r in range(3 - i):                       # (six-packs of water in their film, by the window)
            M = M_at(-0.78 + i * 0.32, 0.80, FZ + r * 0.33, rz=rg.normal() * 3)
            for a in range(2):
                for b in range(3): bottle(sb, M, -0.05 + a * 0.095, -0.095 + b * 0.095, 0, 'water') if False else sb.add('items', p_lathe([(0, 0), (0.042, 0), (0.044, 0.2), (0.016, 0.29), (0.016, 0.315), (0, 0.315)], 9), M @ M_at(-0.05 + a * 0.095, -0.095 + b * 0.095, 0), cell='plastic_white' if (a + b + r) % 5 == 0 else 'glass_dark' if False else 'crate_blue', bevel=False)
            sb.add('case', p_rbox(0.21, 0.31, 0.24, 0.03, 1), M, uv='tri', scale=1.0, bevel=False)
    sb.solid_rect(-0.92, -0.32, 0.62, 0.98, 1.0, 'water')
    for k, (z, c) in enumerate(((1.25, 'print0'), (0.75, 'mag2'), (1.62, 'lotto'))): pic(sb, 'items', 0.42 - 0.08 * k, 0.40, M_at(sb.P.W / 2 - 0.36 + 0.02 * k, 2.655, FZ + z, ry=rg.normal() * 3), c, 0.004)
    poster(sb, 'l', 6.3, 2.0, 0.5, 0.36, [('אין הקפות', 0.6)], '#ffffff', '#c81d25')
    poster(sb, 'b', 0.75, 2.62, 0.55, 0.22, [('עיתונים וכרטיסים', 0.5)], '#ffe14a', '#1a1a1a')


def m103(sb):
    rg = np.random.default_rng(2103); W = sb.P.W
    q = [(-1.640, 5.80), (-1.640, 1.0)]              # (the counter's front in glazed tiles, pictures of the food and prices on it)
    sb.add('ctile', quad((-1.640, 1.0, FZ + 0.12), (-1.640, 5.72, FZ + 0.12), (-1.640, 5.72, FZ + 0.86), (-1.640, 1.0, FZ + 0.86)), bevel=False)
    for k, (t, p_) in enumerate((('פלאפל', '18'), ('חצי מנה', '12'), ('סביח', '24'), ('חומוס', '28'))): hand_sign(sb, M_at(-1.632, 1.55 + k * 1.1, FZ + 0.46, rz=90), 0, 0, 0, 0.62, 0.36, [(t, 0.5), (p_ + ' ש"ח', 0.4)], bg=['#ffd23f', '#f7f1e1', '#e4572e', '#f7f1e1'][k], fg=['#b3201e', '#1a1a1a', '#ffffff', '#1a1a1a'][k])
    # a long table in the middle with stools, sauces, a finished meal
    sb.add('wood', p_box(0.62, 1.75, 0.04), M_at(0.75, 3.2, FZ + 0.90), grain=1)
    for v in (2.5, 3.9): sb.add('black', p_box(0.50, 0.05, 0.90), M_at(0.75, v, FZ), grain=0)
    sb.solid_rect(0.44, 1.06, 2.32, 4.08, 0.95, 'table')
    for u, v in ((0.12, 2.75), (0.10, 3.70), (1.36, 2.65), (1.42, 3.55)): bar_stool(sb, u, v, 0.68)
    for v in (2.8, 3.65):
        L = M_at(0.75, v, FZ + 0.94, rz=20); box(sb, 'items', 0.12, 0.10, 0.13, L, 'chrome'); box(sb, 'items', 0.08, 0.104, 0.09, L @ M_at(0, 0, 0.02), 'napkin')
        for k, c in enumerate(('tahini', 'plastic_red', 'amba')): sb.add('items', p_lathe([(0, 0), (0.026, 0), (0.028, 0.12), (0.012, 0.15), (0.006, 0.19), (0, 0.19)], 12), L @ M_at(0.02 * k, 0.12 + k * 0.065, 0), cell=c, bevel=False)
    T = M_at(0.62, 3.25, FZ + 0.942, rz=80); box(sb, 'items', 0.32, 0.24, 0.012, T, 'plastic_red'); box(sb, 'items', 0.14, 0.12, 0.01, T @ M_at(0.05, 0, 0.012, rz=20), 'napkin'); sb.add('items', p_ell(0.06, 0.045, 0.03, 12, 5), T @ M_at(-0.07, 0.02, 0.012), cell='pita', bevel=False); can(sb, T, 0.12, -0.07, 0.012, 'can1')
    for v, z, w, h, lines, bg, fg in ((1.2, 2.25, 0.5, 0.36, [('צ'+"'"+'יפס 14', 0.6)], '#e4572e', '#fff8e0'), (3.55, 2.35, 0.7, 0.42, [('סלטים חופשי', 0.5), ('למי שבפיתה', 0.35)], '#fff4c2', '#1f6b3a'), (5.55, 2.35, 0.5, 0.36, [('לימונדה 8', 0.5)], '#ffe14a', '#1a1a1a')): poster(sb, 'r', v, z, w, h, lines, bg, fg)


def m104(sb):
    rg = np.random.default_rng(2104); W, D = sb.P.W, sb.P.D
    # an old table with the morning's loaves in baskets, by the window
    T = M_at(0.55, 1.28, FZ); sb.add('wood', p_box(0.95, 0.52, 0.04), T @ M_at(0, 0, 0.72), grain=0); [sb.add('wood', p_box(0.05, 0.05, 0.72), T @ M_at(x, y, 0), grain=2) for x in (-0.42, 0.42) for y in (-0.2, 0.2)]; box(sb, 'items', 0.80, 0.53, 0.006, T @ M_at(0, 0, 0.76), 'flour'); sb.solid_rect(0.06, 1.04, 1.0, 1.56, 0.95, 'loaves')
    for k, (x, c, n_) in enumerate(((-0.24, 'challah', 5), (0.24, 'bread', 6))):
        B = T @ M_at(x, 0, 0.765); sb.add('items', p_lathe([(0, 0), (0.16, 0), (0.21, 0.09), (0.22, 0.10), (0.19, 0.09), (0.15, 0.015)], 20), B, cell='basket', bevel=False)
        for q in range(n_): a = q * 2.1; sb.add('items', S.p_rbox(0.24, 0.12, 0.10, 0.045, 3), B @ M_at(0.07 * math.cos(a), 0.07 * math.sin(a), 0.04 + 0.05 * (q // 3), rz=rg.uniform(0, 180), rx=rg.normal() * 8), cell=c, bevel=False)
    hand_sign(sb, M_at(0.55, 1.01, FZ + 0.50), 0, -0.02, 0, 0.44, 0.18, [('לחם מחמצת 26', 0.45)], bg='#fbf3dc', fg='#4a2e1a')
    # the case's front in cream tiles; prices and notes on the walls, a shelf of tins and rolling pins
    mdef(104, 'ctile', 'subway', '#e9dcc0', 0.8); sb.add('ctile', quad((-0.88, 3.392, FZ + 0.10), (W / 2 - 0.02, 3.392, FZ + 0.10), (W / 2 - 0.02, 3.392, FZ + 0.80), (-0.88, 3.392, FZ + 0.80)), bevel=False)
    poster(sb, 'r', 3.35, 2.05, 0.42, 0.55, [('עוגות', 0.32), ('יום הולדת', 0.26), ('בהזמנה', 0.26)], '#f8e7c8', '#6e2f1a'); poster(sb, 'r', 1.15, 2.05, 0.4, 0.3, [('קפה ומאפה 19', 0.45)], '#7a3b2a', '#f8e7c8')
    R = WM(sb, 'R', 5.2); sb.add('wood', p_box(1.5, 0.22, 0.03), R @ M_at(0, -0.11, FZ + 2.25), grain=0)
    for k in range(7): x = -0.65 + k * 0.21; sb.add('items', p_cyl(0.05 + 0.02 * (k % 3), 0.14 + 0.05 * (k % 2), 16), R @ M_at(x, -0.11, FZ + 2.28), cell=['zinc', 'tin1', 'copper' if False else 'brass', 'ceramic', 'tin2', 'zinc', 'jar1'][k], bevel=False)


def m105(sb):
    rg = np.random.default_rng(2105); D = sb.P.D
    for k, v in enumerate((4.15, 4.72, 5.25)): bike(sb, M_at(-1.38 + 0.05 * k, v, FZ, rz=(4, -3, 5)[k]), ['frame_red', 'frame_blue', 'frame_yellow'][k], ['city', 'road', 'step'][k]); pic(sb, 'items', 0.10, 0.13, M_at(-1.1, v - 0.03, FZ + 0.62, ry=8), 'tagw' if k % 2 else 'crate_yellow', 0.003)
    sb.solid_rect(-2.25, -0.50, 4.0, 5.42, 1.0, 'row')
    for k in range(5): carton(sb, 'items', M_at(-1.40 + 0.02 * (k % 2), D - 0.30, FZ + k * 0.22, rz=rg.normal() * 5), 0.48, 0.36, 0.22, rg)
    sb.solid_rect(-1.68, -1.12, D - 0.52, D, 1.2, 'cartons')
    poster(sb, 'b', -1.75, 2.75, 0.7, 0.42, [('טיפול 10,000 ק"מ', 0.42), ('120 ש"ח', 0.42)], '#ffd23f', '#1a1a1a'); poster(sb, 'r', 6.9, 1.8, 0.45, 0.6, [('קורקינט', 0.3), ('חשמלי', 0.3), ('תיקון ביום', 0.24)], '#e4572e', '#ffffff'); poster(sb, 'b', 1.9, 2.5, 0.5, 0.3, [('נעילה? שאל אותנו', 0.4)], '#f4f4f0', '#1f4e79')


def m106(sb):
    rg = np.random.default_rng(2106); cs = [['petal_red'], ['petal_white', 'petal_pink'], ['petal_yellow'], ['petal_purple'], ['petal_orange', 'petal_yellow'], ['petal_pink'], ['petal_blue', 'petal_white']]
    # a round two-step stand full of buckets in the middle, pots on the floor round it
    for r, z in ((0.42, 0.22), (0.24, 0.50)): sb.add('wood', p_cyl(r, 0.03, 24), M_at(0.02, 1.85, FZ + z - 0.03), grain=0); [sb.add('wood', p_box(0.04, 0.04, z - 0.03), M_at(0.02 + (r - 0.06) * math.cos(a), 1.85 + (r - 0.06) * math.sin(a), FZ), grain=2) for a in (0.7, 2.3, 3.9, 5.5)]
    for k in range(9):
        a = k * 2 * math.pi / 6; rr, z = (0.31, 0.22) if k < 6 else (0.12, 0.50); a = a if k < 6 else (k - 6) * 2.09; u, v = 0.02 + rr * math.cos(a), 1.85 + rr * math.sin(a); I = M_at(0, 0, 0)
        zinc_bucket(sb, I, u, v, FZ + z, 0.085, 0.18); flower_bunch(sb, I, u, v, FZ + z + 0.12, 8, cs[k % 7], 0.26, 0.09, 200 + k, ['rose', 'carn', 'tulip'][k % 3])
    sb.solid_disc(0.02, 1.85, 0.45, 1.1, 'stand')
    for k, (u, v) in enumerate(((-2.55, 5.95), (-2.2, 6.3), (2.62, 3.75), (2.55, 4.15))): sb.add('items', p_lathe([(0, 0), (0.11, 0), (0.15, 0.26), (0.16, 0.27), (0.14, 0.25)], 18), M_at(u, v, FZ), cell=['terracotta', 'pot_white', 'pot_green', 'terracotta'][k], bevel=False); [sb.add('leaves', leaf_part(0.5 + 0.35 * rg.random(), 0.08, droop=0.45, nt=5, ns=2), M_at(u, v, FZ + 0.22, rz=q * 30 + rg.normal() * 8, rx=rg.uniform(4, 34)), cell='leaf' if q % 2 else 'foliage', bevel=False) for q in range(13)]; sb.solid_disc(u, v, 0.17, 0.8, 'pot')
    poster(sb, 'l', 3.3, 2.45, 0.8, 0.4, [('זר לשבת 49', 0.5)], '#f6d6d2', '#7a2f45'); poster(sb, 'r', 4.7, 2.3, 0.5, 0.36, [('עציץ שני בחצי', 0.45)], '#fff4c2', '#2f6f4a')


MORE = {101: m101, 103: m103, 104: m104, 105: m105, 106: m106}

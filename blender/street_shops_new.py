"""Four more street shops, each in another part of the city (fit-outs for make_street_shops.py): 107 a barber on Shenkin,
108 a grocery on Ben Yehuda, 109 an ice cream parlour on the promenade, 110 a second-hand bookshop on Allenby. Frame as in
street_shops_fit.py: u right, v into the shop, z up. The printed goods are shop_goods.py's; the barber's chairs and the old
armchair are Poly Haven models (CC0)."""
import math, os
import numpy as np
from mathutils import Matrix, Vector


def register(M):
    g = globals()
    for k in dir(M):
        if not k.startswith('__') and k not in g: g[k] = getattr(M, k)
    import street_shops_fit as ft, street_shops_r2 as r2, street_juice as jc, shop_goods, goods
    for mod, ks in ((ft, ('can', 'bottle', 'snack_bag', 'menu_board', 'fill_fridge', 'bar_stool', 'hanging_plant', 'big_leaf_plant')), (r2, ('aframe', 'poster')), (jc, ('step_stand', 'cup_stack', 'gen_turf', 'card'))):
        for k in ks: g[k] = getattr(mod, k)
    g['jc'] = jc; g['SG'] = shop_goods; g['M_'] = M
    M.FITOUT.update({107: (barber_mats, barber), 108: (grocery_mats, grocery), 109: (ice_mats, ice), 110: (books_mats, books)})


# ================================================================ goods: their own picture, their own places in the lightmap
def sheet(n, fn):
    global SH
    SH = fn(); SH.save(S.TMP, 'gk_%d' % n, GEN); mdef(n, 'gk', 'gk_%d' % n, '#ffffff', 0.1); mdef(n, 'gk_out', 'gk_%d' % n, '#ffffff', 0.1, lm=False)


def run(sb, M, w, h, d=0.35):
    """a stretch of goods w wide, h high, d deep (M: its middle at the back, below; the front to -y): lit as one piece"""
    if not hasattr(sb, 'runs'): sb.runs = []; sb.gkf = []
    sb.runs.append((M.copy(), w, h, d)); return len(sb.runs) - 1


def gput(sb, r, P, M):
    if r is None: sb.add('gk_out', P, M, uv='own', bevel=False); return
    sb.add('gk', P, M, uv='own', bevel=False); sb.gkf += [r] * len(P.F)


def gk_lm_uvs(ob, sb, base):
    """the room's lightmap: each run of goods laid out as seen from its front in a band below, the rest unwrapped above it"""
    me = ob.data; mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi)
    isg = np.isin(mi, [i for i, m in enumerate(me.materials) if m and m.name.endswith('_gk')]); F = np.nonzero(isg)[0]; assert len(F) == len(sb.gkf), (len(F), len(sb.gkf))
    K = 0.5; size = [(w + 0.02, h + K * d + 0.02) for _, w, h, d in sb.runs]; ppm = 1 / 15.0
    while True:                                        # (rows, the highest first)
        x = y = rh = 0; at = {}
        for i in sorted(range(len(size)), key=lambda i: -size[i][1]):
            w, h = size[i][0] * ppm, size[i][1] * ppm
            if x + w > 1: x = 0; y += rh + 0.002; rh = 0
            at[i] = (x, y); x += w + 0.002; rh = max(rh, h)
        band = y + rh + 0.004
        if band < 0.36: break
        ppm *= 0.94
    for i, p in enumerate(me.polygons): p.hide = bool(isg[i])
    base(ob, S.LM_SIZE)
    uv = me.uv_layers['UVMap_LM']; a = np.empty(len(me.loops) * 2, np.float32); uv.uv.foreach_get('vector', a); a = a.reshape(-1, 2); a[:, 1] = band + a[:, 1] * (1 - band)
    inv = [(sb.P.M @ r[0]).inverted() for r in sb.runs]
    for f, r in zip(F, sb.gkf):
        p = me.polygons[int(f)]; _, w, h, d = sb.runs[r]; x0, y0 = at[r]
        for li in p.loop_indices:
            q = inv[r] @ me.vertices[me.loops[li].vertex_index].co; s = min(1, max(0, q.x / w + 0.5)) * w; t = min(h + K * d, max(0, q.z + K * (q.y + d)))
            a[li] = (x0 + (s + 0.01) * ppm, y0 + (t + 0.01) * ppm)
    uv.uv.foreach_set('vector', a.ravel())
    for p in me.polygons: p.hide = False
    ob['gkband'] = band
    log('  goods in the lightmap:', len(F), 'faces', len(sb.runs), 'runs, band %.3f, %.0f px a metre' % (band, ppm * S.LM_SIZE))


def R4(r, rot=0):
    u0, v0, u1, v1 = r; q = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]; return q[rot:] + q[:rot]


def edge(r, k=0.08):
    u0, v0, u1, v1 = r; return (u0, v0, u0 + (u1 - u0) * k, v1)


def gbox(w, d, h, front, top=None, side=None, back=None, rot=0):
    """a box with a picture on its front (-y); top, sides: another place in the picture, or the front's edge"""
    x, y = w / 2, d / 2; V = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, h), (x, -y, h), (x, y, h), (-x, y, h)]; s = side or edge(front)
    F = [(0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7), (4, 5, 6, 7)]; U = [R4(front, rot), R4(s), R4(s), R4(top or s)]
    if back: F.append((2, 3, 7, 6)); U.append(R4(back))
    return Part(V, F, [False] * len(F), U)


def ground(prof, r, seg=10, cap=None):
    """a turned thing with its label seen from the front; prof [(radius, z, label's v 0..1)]"""
    V, F, U, Sm = [], [], [], []; u0, v0, u1, v1 = r
    for (R, z, t) in prof:
        for k in range(seg): a = 2 * math.pi * (k + 0.5) / seg; V.append((R * math.cos(a), R * math.sin(a), z))
    Rm = max(p[0] for p in prof); uv = lambda i: (u0 + (u1 - u0) * (0.5 + 0.49 * V[i][0] / Rm), v0 + (v1 - v0) * prof[i // seg][2])
    for j in range(len(prof) - 1):
        for k in range(seg): f = (j * seg + k, j * seg + (k + 1) % seg, (j + 1) * seg + (k + 1) % seg, (j + 1) * seg + k); F.append(f); U.append([uv(i) for i in f]); Sm.append(True)
    f = tuple((len(prof) - 1) * seg + k for k in range(seg)); F.append(f); U.append([uv(i) for i in f]); Sm.append(False); return Part(V, F, Sm, U)


def goods_part(kind, key, w, h, d):
    r = SH.at[key]
    if kind == 'box': return gbox(w, d, h, r)
    if kind == 'bot': return ground([(w * 0.46, 0, 0.0), (w * 0.5, 0.01, 0.02), (w * 0.5, h * 0.62, 0.97), (w * 0.30, h * 0.76, 0.99), (w * 0.17, h * 0.84, 0.02), (w * 0.17, h, 0.05)], r)
    if kind == 'can': return ground([(w * 0.5, 0, 0), (w * 0.5, h, 1.0)], r)
    if kind == 'pump': return ground([(w * 0.5, 0, 0), (w * 0.5, h * 0.70, 0.98), (w * 0.22, h * 0.76, 0.02), (w * 0.2, h * 0.9, 0.05), (w * 0.10, h * 0.92, 0.05), (w * 0.10, h, 0.05)], r)
    x, y = w / 2, d / 2                                    # (a pouch: full in the middle, flat at the top and the bottom)
    V = []; zs = ((0, 0.25), (0.18, 0.9), (0.5, 1.0), (0.8, 0.75), (1, 0.06)); xs = (-1, -0.5, 0.5, 1); F, U = [], []; u0, v0, u1, v1 = r
    for z, t in zs:
        for q in xs: V.append((x * q, -y * t * (1 if abs(q) < 0.9 else 0.35), h * z))
    for j in range(4):
        for k in range(3):
            f = (j * 4 + k, j * 4 + k + 1, j * 4 + k + 5, j * 4 + k + 4); F.append(f); U.append([(u0 + (u1 - u0) * (0.5 + V[i][0] / w), v0 + (v1 - v0) * V[i][2] / h) for i in f])
    return Part(V, F, [True] * len(F), U)


def fill(sb, r, M, x0, x1, z, depth, clear, prods, rg, rows=2, gap=0.07, face=(2, 4)):
    """a shelf filled as a shopkeeper fills it: a few of a kind side by side, two deep, here and there one missing or askew"""
    x = x0 + 0.015
    while x < x1 - 0.06:
        kd, key, w, h, d = prods[int(rg.integers(0, len(prods)))]; h = min(h, clear - 0.02); n = int(rg.integers(face[0], face[1] + 1)); tall = h < clear * 0.46
        for i in range(n):
            if x + w > x1 - 0.01: return
            for j in range(rows):
                if rg.random() < gap: continue
                y = -depth + 0.02 + d / 2 + j * (d + 0.006) + rg.random() * 0.012
                if y + d / 2 > 0: break
                for t in range(2 if tall and kd in ('box', 'can') and j == 0 else 1): gput(sb, r, goods_part(kd, key, w, h, d), M @ M_at(x + w / 2, y, z + t * (h + 0.001), rz=rg.normal() * 3))
            x += w + 0.004
        x += 0.008


def model(aid, key, px=512):
    """a Poly Haven model (CC0) as one part with its own UVs, its foot at 0, and its textures as the set `key`"""
    from PIL import Image
    g = S.fetch_model(aid); before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=g); V, F, U = [], [], []
    for o in [o for o in bpy.data.objects if o not in before]:
        if o.type == 'MESH':
            me = o.data; b = len(V); V += [tuple(o.matrix_world @ v.co) for v in me.vertices]; uv = me.uv_layers[0].data
            for p in me.polygons: F.append(tuple(b + i for i in p.vertices)); U.append([tuple(uv[li].uv) for li in p.loop_indices])
    for o in [o for o in bpy.data.objects if o not in before]: bpy.data.objects.remove(o)
    if key not in GEN:
        d = os.path.join(os.path.dirname(g), 'textures'); out = []
        for m, t in (('col', '_diff_'), ('nor', '_nor_gl_'), ('arm', '_arm_')):
            f = [q for q in os.listdir(d) if t in q][0]; p = os.path.join(S.TMP, '%s_%s.jpg' % (key, m)); Image.open(os.path.join(d, f)).convert('RGB').resize((px, px), Image.LANCZOS).save(p, quality=88); out.append(p)
        GEN[key] = tuple(out)
    c = [(min(v[k] for v in V) + max(v[k] for v in V)) / 2 for k in (0, 1)]; z0 = min(v[2] for v in V); hi = max(v[2] for v in V) - z0
    log('  model', aid, 'faces', len(F), 'size', [round(max(v[k] for v in V) - min(v[k] for v in V), 2) for k in range(3)])
    return Part([(x - c[0], y - c[1], z - z0) for x, y, z in V], F, [True] * len(F), U), hi


def bx(sb, key, w, d, h, M, cell=None, **kw):
    sb.add(key, p_box(w, d, h), M, **(dict(cell=cell, bevel=False) if cell else dict(grain=0)), **kw)


def tb(sb, key, P, r, cell, M=None, seg=6): sb.add(key, p_tube(P, r, seg), M, cell=cell, bevel=False)


# ================================================================ 107: the barber (Shenkin)
def barber_mats():
    n = 107; common_mats(n, wall_tex='stucco', wall_col='#efe6d6', board='#1c2c48', letters='#f3e3bd'); sheet(n, SG.barber_sheet)
    mdef(n, 'panel', 'laminate', '#6a4228', 0.5); mdef(n, 'wood', 'oak', '#a4683c', 0.6); mdef(n, 'mirror', None, '#dfe8ea', rough=0.03, metal=1.0); mdef(n, 'leather', 'leather', '#5a2a1e', 0.8)
    mdef(n, 'globe', None, '#fff0d0', lit='#ffe6b8'); mdef(n, 'screen', None, '#bfe0ff', lit='#bfe0ff'); mdef(n, 'glowsign', None, '#ff5a4a', lit='#ff4a3a'); mdef(n, 'porcelain', None, '#f2f0ea', rough=0.18)
    mdef(n, 'spin_pole', 'gk_107', '#ffffff', 0.1, lm=False)
    global CHAIR
    CHAIR, _ = model('BarberShopChair_01', 'barberchair', 512)
    for k in ('A', 'B', 'C'): mdef(n, 'swv' + k, 'barberchair', '#ffffff', 1.0, lm=False)


def hp(sb, r, M, rg, n, w=0.8, key=None):
    """hair products standing about: n of them over w metres"""
    for i in range(n):
        kd = ('pump', 'can', 'bot', 'can')[int(rg.integers(0, 4))]; h = {'pump': 0.19, 'can': 0.055, 'bot': 0.21}[kd] * rg.uniform(0.85, 1.1); q = {'pump': 0.062, 'can': 0.075, 'bot': 0.055}[kd]
        gput(sb, r, goods_part(kd, 'hp%d' % rg.integers(0, 14), q, h, q), M @ M_at(-w / 2 + w * (i + 0.5) / n + rg.normal() * 0.008, -0.06 - 0.09 * rg.random(), 0, rz=rg.normal() * 14))


def hairdryer(sb, M):
    sb.add('items', p_lathe([(0, 0), (0.030, 0), (0.042, 0.05), (0.040, 0.13), (0.026, 0.19), (0.026, 0.22)], 14), M @ M_at(0, 0, 0, rx=90), cell='plastic_black', bevel=False)
    tb(sb, 'items', [(0, -0.07, -0.02), (0, -0.05, -0.15)], 0.016, 'plastic_black', M, 8); tb(sb, 'items', [(0, -0.05, -0.15), (0.03, -0.02, -0.32), (0.07, 0.0, -0.20), (0.10, 0.02, -0.42)], 0.004, 'rubber', M, 5)


def barber(sb):
    n = 107; W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(107)
    st_shell(sb, 'floor', 'wall', 'ceiling'); st_front(sb, 1.7, 1.4); st_facade(sb, '', '', font=F_DISP, neon=[('מספרה', -1.2, 2.02, 0.26, 'glowsign')])
    # three places along the left wall: dark panelling, a big mirror with globe lamps, a marble shelf full of bottles, a drawer
    Ml = WM(sb, 'L', 3.55); L = 5.7; sb.add('panel', quad((-L / 2, -0.02, FZ), (L / 2, -0.02, FZ), (L / 2, -0.02, FZ + 2.45), (-L / 2, -0.02, FZ + 2.45)), Ml, bevel=False, grain=2); bx(sb, 'wood', L, 0.05, 0.05, Ml @ M_at(0, -0.025, FZ + 2.45))
    for x in np.arange(-L / 2, L / 2 + 0.1, 0.95): bx(sb, 'wood', 0.02, 0.012, 2.45, Ml @ M_at(x, -0.024, FZ))
    for i, v in enumerate((1.65, 3.55, 5.45)):
        M = WM(sb, 'L', v); r = run(sb, M @ M_at(0, 0, FZ + 0.88), 1.5, 0.3, 0.36)
        sb.add('mirror', quad((-0.52, -0.052, FZ + 0.98), (0.52, -0.052, FZ + 0.98), (0.52, -0.052, FZ + 2.12), (-0.52, -0.052, FZ + 2.12)), M, bevel=False)
        for x, z, w, h in ((0, 0.94, 1.12, 0.04), (0, 2.12, 1.12, 0.04), (-0.54, 0.98, 0.04, 1.14), (0.54, 0.98, 0.04, 1.14)): bx(sb, 'brass', w, 0.06, h, M @ M_at(x, -0.03, FZ + z))
        for s_ in (-1, 1):
            for k in range(4): p = M @ M_at(s_ * 0.66, -0.07, FZ + 1.12 + k * 0.30); sb.add('items', p_cyl(0.032, 0.03, 12), p @ M_at(0, 0.05, 0, rx=90), cell='brass', bevel=False); sb.add('globe', p_ell(0.045, 0.045, 0.045, 12, 8), p, uv='tri', scale=1.0, bevel=False)
        q = M @ Vector((0, -0.16, FZ + 1.6)); sb.light('AREA', tuple(q), 34.0, size=1.2, size_y=0.9, rot=wall_rot(sb, 'L'), temp=3000, shape='RECTANGLE')
        bx(sb, 'marble', 1.5, 0.36, 0.035, M @ M_at(0, -0.18, FZ + 0.845)); bx(sb, 'wood', 0.52, 0.30, 0.42, M @ M_at(0.42, -0.17, FZ + 0.42))
        for k in range(3): bx(sb, 'brass', 0.10, 0.02, 0.012, M @ M_at(0.42, -0.33, FZ + 0.50 + k * 0.13)); bx(sb, 'black', 0.50, 0.004, 0.006, M @ M_at(0.42, -0.322, FZ + 0.555 + k * 0.13))
        tb(sb, 'items', [(-0.6, -0.30, FZ + 0.84), (-0.6, -0.03, FZ + 0.56)], 0.012, 'brass', M)
        T = M @ M_at(0, 0, FZ + 0.88); hp(sb, r, T @ M_at(-0.42, 0, 0), rg, 9, 0.60); hp(sb, r, T @ M_at(-0.40, -0.11, 0), rg, 6, 0.50); hp(sb, r, T @ M_at(0.52, 0, 0), rg, 6, 0.38); bx(sb, 'wood', 0.34, 0.15, 0.022, M @ M_at(-0.95, -0.075, FZ + 1.35)); hp(sb, run(sb, M @ M_at(-0.95, 0, FZ + 1.37), 0.36, 0.3, 0.16), M @ M_at(-0.95, 0, FZ + 1.372), rg, 5, 0.32)
        # combs in blue water, a brush, clippers, scissors, a box of tissues, a towel, a phone
        sb.add('case', p_cyl(0.04, 0.17, 14), T @ M_at(0.02, -0.20, 0), uv='tri', scale=1.0, bevel=False); sb.add('items', p_cyl(0.036, 0.11, 14), T @ M_at(0.02, -0.20, 0.003), cell='petal_blue', bevel=False)
        for k in range(4): bx(sb, 'items', 0.022, 0.003, 0.17, T @ M_at(0.005 + 0.012 * k, -0.20, 0.03, ry=rg.normal() * 8, rx=rg.normal() * 6), ('plastic_black', 'plastic_red', 'plastic_white', 'plastic_black')[k])
        sb.add('items', S.p_rbox(0.05, 0.16, 0.042, 0.015, 2), T @ M_at(0.20, -0.26, 0, rz=rg.uniform(-40, 40)), cell=('plastic_black', 'plastic_red', 'chrome')[i], bevel=False)
        sb.add('items', S.p_rbox(0.23, 0.12, 0.07, 0.012, 1), T @ M_at(-0.20, -0.28, 0, rz=rg.normal() * 8), cell='crate_blue', bevel=False); sb.add('items', p_ell(0.05, 0.02, 0.03, 8, 4), T @ M_at(-0.20, -0.28, 0.07), cell='napkin', bevel=False)
        tb(sb, 'items', [(0.30, -0.30, 0.004), (0.39, -0.24, 0.004)], 0.004, 'chrome', T, 5); tb(sb, 'items', [(0.30, -0.25, 0.004), (0.40, -0.28, 0.004)], 0.004, 'chrome', T, 5)
        sb.add('items', p_lathe([(0, 0), (0.022, 0), (0.016, 0.05), (0.024, 0.07), (0.030, 0.12), (0, 0.125)], 10), T @ M_at(-0.60, -0.26, 0), cell='wood_dark', bevel=False)
        hairdryer(sb, M @ M_at(0.70, -0.05, FZ + 0.80)); tb(sb, 'items', [(-0.70, -0.02, FZ + 1.05), (-0.70, -0.09, FZ + 1.05)], 0.008, 'chrome', M)
        tw = run(sb, M @ M_at(-0.70, 0, FZ + 0.6), 0.3, 0.5, 0.1); gput(sb, tw, gbox(0.20, 0.03, 0.42, SH.at['towel']), M @ M_at(-0.70, -0.06, FZ + 0.62))
        solid_box(sb, M, -0.75, 0.75, 0, -0.40, 0.92, 'station')
        # the chair, facing its mirror (each about its own post: the game turns them)
        k = 'ABC'[i]; u = -W / 2 + 1.28; sb.swv = getattr(sb, 'swv', {}); sb.swv['swv' + k] = (u, v, FZ); sb.add('swv' + k, CHAIR, M_at(u, v, FZ, rz=-90 + (0, 28, -14)[i]), uv='own', bevel=False); sb.solid_disc(u, v, 0.42, 1.0, 'chair', 10)
        for q in range(16): a = rg.uniform(0, 6.28); R = rg.uniform(0.35, 0.75); sb.add('items', p_ell(0.03 * rg.uniform(0.5, 1.4), 0.012, 0.004, 6, 3), M_at(u + R * math.cos(a), v + R * math.sin(a), FZ + 0.001, rz=rg.uniform(0, 180)), cell=('wood_dark', 'rubber', 'crate_wood')[int(rg.integers(0, 3))], bevel=False)
    # (round 2: a trolley of tools by each of two chairs, a low table of papers in the middle)
    for u, v, a in ((-W / 2 + 2.22, 2.55, 12), (-W / 2 + 2.10, 4.62, -20)):
        X = M_at(u, v, FZ, rz=a)
        for x in (-0.17, 0.17):
            for y in (-0.13, 0.13): tb(sb, 'items', [(x, y, 0.05), (x, y, 0.86)], 0.009, 'chrome', X); sb.add('items', p_ell(0.025, 0.025, 0.025, 8, 5), X @ M_at(x, y, 0.028), cell='rubber', bevel=False)
        for z in (0.16, 0.50, 0.80): bx(sb, 'black', 0.38, 0.30, 0.02, X @ M_at(0, 0, z)); bx(sb, 'items', 0.38, 0.012, 0.05, X @ M_at(0, -0.15, z), 'plastic_black'); bx(sb, 'items', 0.38, 0.012, 0.05, X @ M_at(0, 0.15, z), 'plastic_black')
        for z, m in ((0.52, 4), (0.82, 5)): hp(sb, run(sb, X @ M_at(0, 0.15, z), 0.36, 0.3, 0.3), X @ M_at(0, 0.10, z), rg, m, 0.32)
        hairdryer(sb, X @ M_at(0.02, -0.04, 0.86, rz=70)); sb.add('items', p_ell(0.09, 0.07, 0.03, 10, 5), X @ M_at(0.0, 0.0, 0.19), cell='napkin', bevel=False); sb.solid_disc(u, v, 0.24, 0.9, 'trolley', 8)
    small_table(sb, W / 2 - 1.30, 1.75, 0.30, 0.42, top='wood', cell='wood_dark')
    for k in range(8): bx(sb, 'items', 0.20, 0.27, 0.006, M_at(W / 2 - 1.30 + rg.normal() * 0.05, 1.75 + rg.normal() * 0.05, FZ + 0.42 + k * 0.006, rz=rg.uniform(-80, 80)), 'mag%d' % (k % 5))
    # the basin for washing hair, at the back: a cabinet, a porcelain bowl with a dip for the neck, a tap with a hose, a reclined seat
    B = M_at(-1.75, D - 0.36, FZ); bx(sb, 'black', 0.60, 0.50, 0.78, B); sb.add('porcelain', p_lathe([(0.0, 0.70), (0.16, 0.72), (0.25, 0.80), (0.29, 0.92), (0.31, 0.93), (0.32, 0.91), (0.28, 0.78), (0.18, 0.68), (0, 0.67)], 26), B @ M_at(0, -0.04, 0), uv='tri', scale=1.0, bevel=False)
    tb(sb, 'items', S.round_path([(0.10, 0.20, 0.78), (0.10, 0.20, 1.08), (0.10, 0.02, 1.08), (0.10, 0.02, 1.02)], 0.05), 0.012, 'chrome', B, 8); tb(sb, 'items', [(-0.12, 0.20, 0.9), (-0.16, 0.10, 1.05), (-0.10, -0.04, 1.02)], 0.009, 'chrome', B); sb.add('items', p_cyl(0.022, 0.06, 12), B @ M_at(-0.10, -0.04, 0.98, rx=30), cell='chrome', bevel=False)
    C = M_at(-1.75, D - 1.18, FZ); sb.add('leather', S.p_rbox(0.56, 0.56, 0.13, 0.05, 3), C @ M_at(0, -0.10, 0.40), bevel=False, grain=0); sb.add('leather', S.p_rbox(0.54, 0.13, 0.62, 0.05, 3), C @ M_at(0, 0.20, 0.46, rx=-24), bevel=False, grain=0); bx(sb, 'black', 0.46, 0.5, 0.36, C @ M_at(0, -0.05, 0.04))
    for s_ in (-1, 1): sb.add('leather', S.p_rbox(0.08, 0.46, 0.07, 0.03, 2), C @ M_at(s_ * 0.31, 0.0, 0.62), bevel=False, grain=0); tb(sb, 'items', [(s_ * 0.31, -0.10, 0.10), (s_ * 0.31, -0.10, 0.62)], 0.015, 'chrome', C)
    sb.solid_rect(-2.12, -1.38, D - 1.62, D, 0.95, 'basin')
    Mb = WM(sb, 'B', -1.75); wt = quad((-1.1, -0.006, FZ), (1.0, -0.006, FZ), (1.0, -0.006, FZ + 1.6), (-1.1, -0.006, FZ + 1.6)); sb.add('ctile', wt, Mb, bevel=False); bx(sb, 'wood', 1.3, 0.24, 0.03, Mb @ M_at(0, -0.12, FZ + 1.70)); r = run(sb, Mb @ M_at(0, 0, FZ + 1.73), 1.3, 0.3, 0.26); hp(sb, r, Mb @ M_at(-0.30, 0, FZ + 1.73), rg, 7, 0.62)
    for q in range(5): gput(sb, r, gbox(0.34, 0.20, 0.045, SH.at['towel']), Mb @ M_at(0.36, -0.12, FZ + 1.732 + q * 0.046, rz=rg.normal() * 3))
    # the counter with the till, a jar of combs, cards
    counter_box(sb, 0.85, 2.45, 6.2, 6.78, 1.0, body='panel', top='marble'); r = run(sb, M_at(1.65, 6.78, FZ + 1.0), 1.6, 0.3, 0.55); hp(sb, r, M_at(2.22, 6.62, FZ + 1.0), rg, 3, 0.24)
    for k in range(9): bx(sb, 'items', 0.09, 0.055, 0.0015, M_at(1.12, 6.36, FZ + 1.0 + k * 0.0015, rz=rg.normal() * 6), 'tagw')
    Mbr = WM(sb, 'B', 1.75); r = None
    for k, z in enumerate((1.15, 1.52, 1.89)): bx(sb, 'wood', 1.7, 0.22, 0.03, Mbr @ M_at(0, -0.11, FZ + z)); r = run(sb, Mbr @ M_at(0, 0, FZ + z + 0.03), 1.7, 0.3, 0.24); fill(sb, r, Mbr, -0.84, 0.84, FZ + z + 0.03, 0.21, 0.34, HP, rg, 2)
    # the right wall: a padded bench for those who wait, haircuts in frames, the price list, a rack of products, papers on a table
    Mr = WM(sb, 'R', 2.75)
    for x in (-0.62, 0.0, 0.62): sb.add('leather', S.p_rbox(0.60, 0.50, 0.12, 0.05, 3), Mr @ M_at(x, -0.29, FZ + 0.36), bevel=False, grain=0); sb.add('leather', S.p_rbox(0.60, 0.10, 0.44, 0.04, 3), Mr @ M_at(x, -0.07, FZ + 0.50, rx=-5), bevel=False, grain=0)
    for x in (-0.85, 0.85):
        for y in (-0.10, -0.48): tb(sb, 'items', [(x, y, FZ), (x, y, FZ + 0.38)], 0.014, 'chrome', Mr)
    solid_box(sb, Mr, -0.94, 0.94, 0, -0.55, 0.9, 'bench')
    for x in (-0.6, 0.6): p = Mr @ Vector((x, -0.33, 0)); sb.spot(p.x, p.y, -1, 0, 'seat')
    r = run(sb, Mr @ M_at(0, 0, FZ + 1.2), 3.4, 1.0, 0.06)
    for k in range(6): x = -0.82 + (k % 3) * 0.44; z = 1.26 + (k // 3) * 0.52; bx(sb, 'wood', 0.36, 0.02, 0.45, Mr @ M_at(x, -0.012, FZ + z, ry=rg.normal() * 0.8)); gput(sb, r, gbox(0.32, 0.006, 0.40, SH.at['head%d' % (k * 2 % 12)]), Mr @ M_at(x, -0.026, FZ + z + 0.02))
    gput(sb, r, gbox(0.66, 0.02, 0.88, SH.at['prices']), Mr @ M_at(0.82, -0.02, FZ + 1.28)); bx(sb, 'brass', 0.70, 0.014, 0.92, Mr @ M_at(0.82, -0.008, FZ + 1.26))
    small_table(sb, W / 2 - 0.42, 3.98, 0.24, 0.45, top='items', cell='wood_dark')
    for k in range(5): bx(sb, 'items', 0.20, 0.27, 0.006, M_at(W / 2 - 0.42 + rg.normal() * 0.02, 3.98, FZ + 0.45 + k * 0.006, rz=rg.uniform(-30, 30)), 'mag%d' % k)
    def shelf(M, x0, z, L_, dep): fill(sb, run(sb, M @ M_at(0, 0, z), L_, 0.33, dep), M, x0, x0 + L_, z, dep, 0.33, HP, rg, 2)
    wall_shelves(sb, 'R', 4.42, 5.95, 0.26, [0.30, 0.68, 1.06, 1.44, 1.82], 'wood', 'black', z_top=2.15, cb=shelf); sb.spot(2.05, 5.2, 1, 0, 'browse')
    big_leaf_plant(sb, W / 2 - 0.36, 7.6, 1.5, seed=5)
    mdef(107, 'cape', None, '#e8743a', rough=0.45, double=True); mdef(107, 'cape2', None, '#2a2c33', rough=0.45, double=True)
    for k in range(3): X = WM(sb, 'R', 3.84 + k * 0.17) @ M_at(0, -0.05, FZ + 0.92); sb.add('cape2' if k == 1 else 'cape', p_grid(lambda s, t, k=k: ((s - 0.5) * (0.10 + 0.20 * (1 - t) ** 0.6), -0.035 * math.sin(s * 15 + k) * (1.1 - t) - 0.02, 0.86 * t), 14, 6), X, uv='own', bevel=False); tb(sb, 'items', [(0, 0.05, 0.88), (0, -0.05, 0.88), (0, -0.05, 0.92)], 0.007, 'brass', X)
    # a radio, a coat on its hook, a wall clock
    p = Mbr @ M_at(-0.60, -0.12, FZ + 2.26); bx(sb, 'wood', 0.95, 0.24, 0.03, Mbr @ M_at(-0.35, -0.12, FZ + 2.23)); sb.add('items', S.p_rbox(0.34, 0.14, 0.18, 0.02, 2), p, cell='wood_dark', bevel=False); sb.add('items', p_cyl(0.055, 0.008, 16), p @ M_at(-0.08, -0.071, 0.09, rx=90), cell='basket', bevel=False)
    ck = WM(sb, 'B', 0.35) @ M_at(0, -0.02, FZ + 2.25); sb.add('items', p_cyl(0.16, 0.035, 26), ck @ M_at(0, 0, 0, rx=90), cell='brass', bevel=False); sb.add('items', p_cyl(0.145, 0.003, 26), ck @ M_at(0, -0.035, 0, rx=90), cell='ceramic', bevel=False); bx(sb, 'items', 0.008, 0.002, 0.11, ck @ M_at(0, -0.040, 0, ry=40), 'plastic_black'); bx(sb, 'items', 0.012, 0.002, 0.075, ck @ M_at(0, -0.040, 0, ry=-70), 'plastic_black')
    for v in (1.3, 3.1, 4.9, 6.7): pendant(sb, 0.55, v, 2.35, 'black', 30.0, 'dome'); downlight(sb, -1.2, v, 34.0, cz=CZ - 0.04)
    # outside: the turning pole on the pier, a bench, a chalk board
    px, pv, pz = -W / 2 - 0.10, -0.32, 1.52; sb.spin_axis = (px, pv, pz); u0, v0, u1, v1 = SH.at['pole']; seg = 24; H = 0.62; P = Part([], [], [], [])
    for z in (0, H):
        for k in range(seg + 1): a = 2 * math.pi * k / seg; P.V.append((0.072 * math.cos(a), 0.072 * math.sin(a), z))
    for k in range(seg): P.F.append((k, k + 1, seg + 2 + k, seg + 1 + k)); P.S.append(True); a, b = u0 + (u1 - u0) * k / seg, u0 + (u1 - u0) * (k + 1) / seg; P.UV.append([(a, v0), (b, v0), (b, v1), (a, v1)])
    sb.add('spin_pole', P, M_at(px, pv, pz), uv='own', bevel=False); K = 'items_out'; sb.add('case', p_cyl(0.088, H, 20), M_at(px, pv, pz), uv='tri', scale=1.0, bevel=False)
    for z, s_ in ((pz, -1), (pz + H, 1)): sb.add(K, p_lathe([(0, 0.13), (0.035, 0.125), (0.05, 0.10), (0.085, 0.07), (0.098, 0.03), (0.098, 0)] if s_ > 0 else [(0, -0.15), (0.03, -0.14), (0.05, -0.09), (0.09, -0.06), (0.098, -0.02), (0.098, 0.0)], 22), M_at(px, pv, z), cell='chrome', bevel=False); tb(sb, K, [(px, pv, z + s_ * 0.05), (px, -0.10, z + s_ * 0.05)], 0.016, 'chrome')
    aframe(sb, 0.35, -1.15, [('תספורת', 0.42), 'גבר · ילד · זקן', 'בלי תור!'], rz=-8); wood_bench(sb, -1.55, -0.55, 1.5)


HP = [('pump', 'hp0', 0.062, 0.21, 0.062), ('pump', 'hp1', 0.062, 0.21, 0.062), ('can', 'hp2', 0.08, 0.05, 0.08), ('bot', 'hp3', 0.06, 0.19, 0.06), ('bot', 'hp4', 0.045, 0.13, 0.045), ('pump', 'hp5', 0.05, 0.24, 0.05), ('can', 'hp6', 0.055, 0.15, 0.055), ('bot', 'hp7', 0.065, 0.17, 0.065), ('can', 'hp8', 0.06, 0.16, 0.06), ('can', 'hp9', 0.085, 0.05, 0.085), ('box', 'hp10', 0.09, 0.12, 0.05), ('bot', 'hp11', 0.04, 0.12, 0.04), ('can', 'hp12', 0.08, 0.045, 0.08), ('bot', 'hp13', 0.06, 0.2, 0.06)]


def wood_bench(sb, u, v, L=1.4, key='wood_out', leg='black_out', cell=None):
    """a slatted bench on two steel frames, its back to the shop"""
    M = M_at(u, v, FZ)
    for k in range(3): bx(sb, key, L, 0.105, 0.03, M @ M_at(0, -0.13 + k * 0.125, 0.43), cell)
    for k in range(2): bx(sb, key, L, 0.025, 0.11, M @ M_at(0, 0.215 + k * 0.03, 0.58 + k * 0.16, rx=-10), cell)
    for x in (-L / 2 + 0.16, L / 2 - 0.16): tb(sb, 'items_out', [(x, -0.18, 0), (x, -0.16, 0.42), (x, 0.17, 0.42), (x, 0.26, 0.88)], 0.016, 'plastic_black', M); tb(sb, 'items_out', [(x, 0.24, 0), (x, 0.17, 0.42)], 0.016, 'plastic_black', M)
    sb.solid_rect(u - L / 2, u + L / 2, v - 0.2, v + 0.27, 0.9, 'bench')
    for x in (-L * 0.25, L * 0.25): sb.spot(u + x, v - 0.02, 0, -1, 'seat')


# ================================================================ 108: the grocery (Ben Yehuda)
def grocery_mats():
    n = 108; common_mats(n, wall_tex='plaster2', wall_col='#eee9dc', board='#1d5a9c', letters='#ffffff'); sheet(n, SG.grocery_sheet); gen_turf()
    mdef(n, 'white', None, '#f1efe9', rough=0.4); mdef(n, 'wood', 'plywood', '#d2a874', 0.7); mdef(n, 'wood_out', 'plywood', '#c99a62', 0.7, lm=False); mdef(n, 'turf_out', 'turf', '#ffffff', 1.0, lm=False); mdef(n, 'cream', None, '#efece2', rough=0.5); mdef(n, 'stainless', 'metal', '#dfe2e4', 0.4); mdef(n, 'glow', None, '#f2f9ff', lit='#f2f9ff'); mdef(n, 'glowsign', None, '#1f8ad0', lit='#3aa0f0'); mdef(n, 'screen', None, '#bfe0ff', lit='#bfe0ff')
    import fruit_kit
    jc.FK = fruit_kit.Kit(S, S.TMP); GEN['fruit'] = jc.FK.files; mdef(n, 'fruit_out', 'fruit', '#ffffff', 0.8, lm=False)


def G_(kd, i, w, h, d): return (kd, 'g%d' % i, w, h, d)
DRY = [G_('box', 0, .19, .29, .07), G_('bag', 1, .16, .24, .07), G_('bag', 2, .16, .22, .08), G_('bag', 3, .14, .20, .07), G_('box', 4, .13, .20, .06), G_('box', 5, .11, .17, .08), G_('box', 6, .11, .17, .08), G_('can', 7, .08, .18, .08), G_('bag', 8, .09, .15, .06), G_('box', 9, .14, .09, .08), G_('box', 26, .13, .18, .05), G_('bag', 27, .15, .12, .06), G_('bag', 35, .18, .25, .08)]
SWEET = [G_('bag', 10, .18, .20, .07), G_('box', 11, .20, .10, .07), G_('bag', 12, .20, .26, .09), G_('bag', 13, .14, .24, .08), G_('box', 14, .09, .18, .02)] + [('bag', 'sn%d' % i, .18, .25, .08) for i in range(8)]
WET = [G_('bot', 16, .07, .22, .07), G_('can', 17, .08, .15, .08), G_('can', 18, .09, .12, .09), G_('bot', 19, .09, .29, .09), G_('bot', 20, .075, .28, .075), G_('can', 15, .085, .13, .085), G_('can', 33, .075, .12, .075), G_('can', 34, .075, .12, .075), G_('can', 32, .10, .19, .10)]
TIN = [G_('can', 28, .075, .11, .075), G_('can', 29, .075, .11, .075), G_('can', 30, .065, .09, .065), G_('can', 31, .085, .045, .085), G_('can', 32, .085, .12, .085)]
CLEAN = [G_('bot', 21, .08, .24, .06), G_('box', 22, .20, .27, .09), G_('bot', 23, .12, .30, .09), G_('bag', 24, .24, .24, .12), G_('bag', 25, .18, .11, .06)]
COLD = [('box', 'd0', .09, .23, .09), ('box', 'd1', .09, .23, .09), ('bot', 'd2', .08, .22, .08), ('can', 'd3', .07, .09, .07), ('can', 'd4', .075, .08, .075), ('can', 'd5', .10, .075, .10), ('can', 'd6', .07, .10, .07), ('box', 'd7', .15, .12, .03), ('box', 'd8', .13, .07, .09), ('box', 'd9', .11, .05, .07), ('can', 'd10', .075, .08, .075)]
WINE = [('bot', 'w%d' % i, .078, .31, .078) for i in range(4)]


def gondola(sb, u, v0, v1, sets, rg, h=1.72, dep=0.33):
    """a double-sided run of steel shelves with price rails, its ends hung with offers"""
    L = v1 - v0; m = (v0 + v1) / 2; bx(sb, 'cream', 0.04, L, h, M_at(u, m, FZ))
    for s_, rz in ((-1, -90), (1, 90)):
        M = M_at(u + s_ * 0.02, m, 0, rz=rz); bx(sb, 'cream', L, dep, 0.12, M @ M_at(0, -dep / 2, FZ))
        for k, z in enumerate((0.12, 0.50, 0.86, 1.22)):
            if k: bx(sb, 'cream', L, dep - 0.02, 0.018, M @ M_at(0, -dep / 2 + 0.01, FZ + z - 0.018))
            r = run(sb, M @ M_at(0, 0, FZ + z), L, 0.36, dep); fill(sb, r, M, -L / 2 + 0.01, L / 2 - 0.01, FZ + z, dep - 0.02, 0.34, sets[(k + (0 if s_ < 0 else 2)) % len(sets)], rg)
            for q in range(int(L / 0.6)): gput(sb, r, gbox(0.58, 0.004, 0.035, SH.at['rail']), M @ M_at(-L / 2 + 0.32 + q * 0.6, -dep - 0.004, FZ + z - 0.034, rx=-8))
    sb.solid_rect(u - dep - 0.02, u + dep + 0.02, v0, v1, h, 'gondola')


def grocery(sb):
    M_.apron(sb)
    n = 108; W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(108)
    st_shell(sb, 'floor', 'wall', 'ceiling'); st_front(sb, 2.25, 1.4); st_facade(sb, '', '', font=F_SIGN, awning=['#1d5a9c', '#f4f1e8'], awn_proj=1.35, extra_text=[(heb('חלב · לחם · ירקות'), 0, 0.21)])
    # the left wall, shelves right up to the ceiling
    dep = 0.36
    for b in range(7):
        v = 0.98 + b * 0.92; M = WM(sb, 'L', v)
        for x in (-0.455, 0.455): bx(sb, 'cream', 0.025, dep, 2.98, M @ M_at(x, -dep / 2, FZ))
        for k, z in enumerate((0.10, 0.50, 0.88, 1.24, 1.60, 1.96, 2.32, 2.66)):
            bx(sb, 'cream', 0.90, dep, 0.018, M @ M_at(0, -dep / 2, FZ + z - 0.018)); r = run(sb, M @ M_at(0, 0, FZ + z), 0.9, 0.36, dep); st = (CLEAN, CLEAN, DRY, WET, DRY, WET, TIN)[b] if k < 3 else (CLEAN, DRY, DRY, WET, SWEET, WET, WINE)[(b + k) % 7]
            fill(sb, r, M, -0.44, 0.44, FZ + z, dep - 0.01, 0.33 if k < 7 else 0.36, st, rg, face=(2, 3)); gput(sb, r, gbox(0.88, 0.004, 0.035, SH.at['rail']), M @ M_at(0, -dep - 0.003, FZ + z - 0.034, rx=-8))
    solid_box(sb, WM(sb, 'L', 3.74), -3.24, 3.24, 0, -dep - 0.01, 2.9, 'shelf')
    gondola(sb, -1.25, 1.75, 4.45, [SWEET, DRY, TIN, SWEET], rg); gondola(sb, 0.55, 1.75, 4.45, [DRY, WET, SWEET, CLEAN], rg)
    # the dairy cabinet on the right wall: open in front, five lit shelves
    M = WM(sb, 'R', 3.45); L = 2.6; d = 0.66
    bx(sb, 'cream', L + 0.10, d + 0.04, 0.34, M @ M_at(0, -d / 2 - 0.02, FZ)); bx(sb, 'cream', L + 0.10, d - 0.06, 0.24, M @ M_at(0, -d / 2 + 0.03, FZ + 1.86)); bx(sb, 'cream', L, 0.05, 1.6, M @ M_at(0, -0.03, FZ + 0.30))
    for x in (-L / 2 - 0.03, L / 2 + 0.03): bx(sb, 'cream', 0.05, d, 2.1, M @ M_at(x, -d / 2, FZ))
    sb.add('glowsign', quad((-L / 2, -d + 0.058, FZ + 1.89), (L / 2, -d + 0.058, FZ + 1.89), (L / 2, -d + 0.058, FZ + 2.07), (-L / 2, -d + 0.058, FZ + 2.07)), M, uv='tri', scale=1.0, bevel=False); sb.add('letters', text_part(heb('חלב וגבינות'), 0.17, F_DISP, 0.006), M @ M_at(0, -d + 0.05, FZ + 1.90), uv='tri', scale=1.0, bevel=False)
    for k, z in enumerate((0.35, 0.72, 1.02, 1.30, 1.58)):
        q = d - 0.05 - 0.07 * k; r = run(sb, M @ M_at(0, 0, FZ + z), L, 0.30, q); bx(sb, 'steel', L, q - 0.05, 0.012, M @ M_at(0, -q / 2 - 0.02, FZ + z - 0.012)) if k else None
        fill(sb, r, M @ M_at(0, 0, 0), -L / 2 + 0.01, L / 2 - 0.01, FZ + z, q, 0.27 if k else 0.34, COLD[:3] if k == 0 else COLD[3:], rg, rows=3, face=(3, 6))
        for x in range(4): gput(sb, r, gbox(0.62, 0.004, 0.035, SH.at['rail']), M @ M_at(-L / 2 + 0.33 + x * 0.65, -q - 0.004, FZ + z - 0.034, rx=-8))
    p = M @ Vector((0, -0.42, FZ + 1.84)); sb.light('AREA', tuple(p), 60.0, size=L - 0.2, size_y=0.2, rot=wall_or_down(), temp=5000, shape='RECTANGLE'); solid_box(sb, M, -L / 2 - 0.06, L / 2 + 0.06, 0, -d - 0.04, 2.1, 'dairy')
    jc_fr = np.random.default_rng(8); fridge(sb, 'R', 5.72, 2, fill_fridge(sb, jc_fr), body='white', sign='שתייה קרה')
    # the counter: sweets in front, cigarettes behind it up to the shelf of wine, everything that stands on a grocer's counter
    c0, c1, f = -1.15, 1.55, 6.2; counter_box(sb, c0, c1, f, f + 0.6, 1.0, body='wood', top='white')
    for k, z in enumerate((0.20, 0.50)):
        M = M_at(-0.35, f, 0); bx(sb, 'cream', 1.4, 0.20, 0.014, M @ M_at(0, -0.10, FZ + z)); r = run(sb, M @ M_at(0, 0, FZ + z + 0.014), 1.4, 0.24, 0.2); fill(sb, r, M, -0.69, 0.69, FZ + z + 0.014, 0.19, 0.26, SWEET[:5] + SWEET[5:], rg, 1, 0.05, (1, 2))
    sb.solid_rect(-1.06, 0.36, f - 0.22, f, 0.8, 'sweets'); Mb = WM(sb, 'B', 0.2)
    bx(sb, 'black', 2.7, 0.02, 1.52, Mb @ M_at(0, -0.01, FZ + 1.05))
    for k in range(6):
        z = 1.08 + k * 0.17; bx(sb, 'black', 2.7, 0.10, 0.012, Mb @ M_at(0, -0.06, FZ + z - 0.012)); r = run(sb, Mb @ M_at(0, 0, FZ + z), 2.7, 0.15, 0.12)
        for q in range(42):
            if rg.random() > 0.05: gput(sb, r, gbox(0.056, 0.024, 0.088, SH.at['cig%d' % ((q // 5 + k) % 6)]), Mb @ M_at(-1.31 + q * 0.0638, -0.08 + rg.normal() * 0.003, FZ + z, rx=-4))
    bx(sb, 'wood', 2.7, 0.24, 0.025, Mb @ M_at(0, -0.12, FZ + 2.12)); r = run(sb, Mb @ M_at(0, 0, FZ + 2.145), 2.7, 0.36, 0.24); fill(sb, r, Mb, -1.34, 1.34, FZ + 2.145, 0.23, 0.36, WINE, rg, 2, 0.05, (3, 6)); bx(sb, 'cream', 2.7, 0.40, 0.90, Mb @ M_at(0, -0.20, FZ)); solid_box(sb, Mb, -1.35, 1.35, 0, -0.40, 0.95, 'back')
    r = run(sb, M_at(0.2, f + 0.6, FZ + 1.0), 2.7, 0.35, 0.6)
    for k in range(3): crate_flat(sb, M_at(-0.95 + 0.0, f + 0.32, FZ + 1.0 + k * 0.075, rz=rg.normal() * 3))                      # (eggs in trays)
    for k in range(5): gput(sb, r, goods_part('box', 'g14', .09, .015, .18), M_at(-0.52 + k * 0.004, f + 0.18, FZ + 1.0 + k * 0.016, rz=rg.normal() * 8))
    sb.add('case', p_lathe([(0, 0), (0.08, 0), (0.085, 0.2), (0.06, 0.24), (0.06, 0.25), (0, 0.25)], 14), M_at(1.32, f + 0.16, FZ + 1.0), uv='tri', scale=1.0, bevel=False); [sb.add('items', p_ell(0.013, 0.013, 0.011, 6, 4), M_at(1.32 + rg.normal() * 0.03, f + 0.16 + rg.normal() * 0.03, FZ + 1.01 + 0.15 * rg.random()), cell='candy%d' % (k % 4), bevel=False) for k in range(46)]
    for k in range(3): sb.add('items', S.p_rbox(0.27, 0.12, 0.12, 0.05, 2), M_at(-0.62 + k * 0.15, f + 0.42, FZ + 1.0, rz=84 + rg.normal() * 6), cell='bread' if k else 'bread_dark', bevel=False)
    for k in range(6): bx(sb, 'items', 0.15, 0.21, 0.0012, M_at(1.20 + rg.normal() * 0.05, f + 0.42 + rg.normal() * 0.03, FZ + 1.0 + k * 0.0012, rz=rg.normal() * 22), 'tagw')
    for u, v, m in ((0.02, f + 0.14, 4), (0.24, f + 0.16, 3), (-0.80, f + 0.12, 3), (1.42, f + 0.30, 3)):          # (round 2: clear tubs of cookies in towers)
        for q in range(m):
            X = M_at(u + rg.normal() * 0.006, v, FZ + 1.0 + q * 0.082, rz=rg.uniform(0, 360)); sb.add('case', p_cyl(0.085, 0.074, 16), X, uv='tri', scale=1.0, bevel=False); sb.add('items', p_cyl(0.088, 0.007, 16), X @ M_at(0, 0, 0.074), cell='plastic_white', bevel=False)
            for b in range(9): a = b * 2.4; sb.add('items', p_ell(0.026, 0.017, 0.013, 7, 4), X @ M_at(0.048 * math.cos(a), 0.048 * math.sin(a), 0.014 + 0.022 * (b % 3), rz=rg.uniform(0, 180)), cell=('bread', 'bread_dark', 'wood_dark')[(b + q) % 3], bevel=False)
    for k in range(7): bx(sb, 'items', 0.15, 0.21, 0.0012, M_at(0.52 + rg.normal() * 0.05, f + 0.20 + rg.normal() * 0.03, FZ + 1.0 + k * 0.0013, rz=rg.uniform(-35, 35)), 'tagw')
    for k in range(3): tb(sb, 'items', [(0.50 + k * 0.03, f + 0.10, FZ + 1.014), (0.60 + k * 0.02, f + 0.20 + 0.02 * k, FZ + 1.014)], 0.004, ('petal_blue', 'plastic_black', 'plastic_red')[k], None, 5)
    for c in range(2):                                           # (strips of crisps hung at the counter's end)
        X = M_at(c1 + 0.03, f + 0.16 + c * 0.27, FZ + 0.22, rz=90); r = run(sb, X @ M_at(0, 0, 0), 0.24, 0.86, 0.12)
        for q in range(4): gput(sb, r, goods_part('bag', 'sn%d' % ((q + c * 3) % 8), .17, .21, .06), X @ M_at(0, -0.035, q * 0.2, rx=5))
    for c in range(4):                                           # (water by the sixes inside the door)
        X = M_at(2.95 - 0.0, 0.62 + 0.0, FZ + c * 0.33)
        for q in range(6): bottle(sb, X @ M_at(-0.09 + (q % 3) * 0.09, -0.045 + 0.09 * (q // 3), 0), 0, 0, 0, 'bottle_water', 0.32, 0.043)
    # bread in crates by the counter's end, water in sixes, sacks, a ladder, boxes on the shelves' tops
    for k in range(4): X = M_at(-2.35, 7.62, FZ + k * 0.22, rz=rg.normal() * 3); crate(sb, X, 0.62, 0.42, 0.20, 'crate_blue'); [sb.add('items', S.p_rbox(0.25, 0.11, 0.11, 0.04, 2), X @ M_at(-0.15 + 0.29 * (q % 2), -0.12 + 0.12 * (q // 2), 0.06), cell='bread' if q % 3 else 'bread_dark', bevel=False) for q in range(6)]
    sb.solid_rect(-2.70, -2.0, 7.38, D, 0.95, 'bread')
    for k in range(5):
        X = M_at(2.86, 7.0 + (k % 2) * 0.32, FZ + (k // 2) * 0.33, rz=90 + rg.normal() * 3)
        for q in range(6): bottle(sb, X @ M_at(-0.09 + (q % 3) * 0.09, -0.045 + 0.09 * (q // 3), 0), 0, 0, 0, 'bottle_water', 0.32, 0.043)
    sb.solid_rect(2.62, 3.12, 6.80, 7.55, 1.0, 'water')
    for k, (x, w) in enumerate(((-1.25, 0.5), (0.55, 0.46))): S_carton(sb, M_at(x, 2.2 + k * 1.4, FZ + 1.72), w, 0.36, 0.26, rg); S_carton(sb, M_at(x + 0.02, 3.3 - k * 1.1, FZ + 1.72, rz=8), 0.40, 0.30, 0.30, rg)
    X = M_at(-1.60, 7.72, FZ); [tb(sb, 'items', [(s_ * 0.19, -0.30, 0), (s_ * 0.17, 0.10, 2.3)], 0.016, 'alu', X) for s_ in (-1, 1)]; [tb(sb, 'items', [(-0.185, -0.30 + 0.0522 * k, 0.3 * k), (0.185, -0.30 + 0.0522 * k, 0.3 * k)], 0.012, 'alu', X) for k in range(1, 8)]
    sb.spot(-2.15, 2.6, -1, 0, 'browse'); sb.spot(-2.15, 4.0, -1, 0, 'browse'); sb.spot(-0.35, 3.0, 1, 0, 'browse'); sb.spot(2.05, 3.6, 1, 0, 'browse')
    for u in (-2.1, -0.35, 1.6): tube_light(sb, u, 0.8, D - 0.6, 20.0, 4000)
    poster(sb, 'b', 2.5, 1.9, 0.5, 0.36, [('אין הקפה!', 0.4), 'הקפה מתחילה מחר'], bg='#ffe14a')
    # outside: slanted shelves of fruit under the awning, onions, potatoes and tomatoes in crates, a case of water, a sale on card
    step_stand(sb, M_at(-1.05, -0.56, FZ), 2.7, [['orange', 'apple', 'lemon', 'pomegranate', 'kiwi'], ['carrot', 'mango', 'banana', 'orange', 'lime']], 0.36, 0.42, 0.20, rg, out=True, layers=2, tilt=16); sb.solid_rect(-2.42, 0.32, -0.94, -0.18, 1.0, 'fruit stand')
    for k, (c, cell, rr, sq) in enumerate((('crate_green', 'tomato', 0.036, 0.85), ('crate_blue', 'onion', 0.040, 0.9), ('crate_red', 'cucumber', 0.0, 1), ('crate_green', 'eggplant', 0.045, 1.1), ('crate_yellow', 'cabbage', 0.085, 0.9))):
        X = M_at(-2.15 + k * 0.56, -1.20, 0.0 + 0.14, rz=rg.normal() * 3, rx=8); crate(sb, X, 0.52, 0.36, 0.22, c, key='items_out'); crate(sb, M_at(-2.15 + k * 0.56, -1.20, -0.02), 0.50, 0.34, 0.16, 'crate_wood', key='items_out')
        if cell == 'cucumber': [sb.add('items_out', S.p_ell(0.075, 0.016, 0.016, 8, 5), X @ M_at(rg.uniform(-0.15, 0.15), rg.uniform(-0.12, 0.12), 0.17 + 0.05 * rg.random(), rz=rg.normal() * 14), cell='cucumber', bevel=False) for q in range(34)]
        else: fruit_pile(sb, X, 0.48, 0.32, 0.12 if rr < 0.08 else 0.08, rr, [cell], 7 + k, 3 if rr < 0.08 else 2, key='items_out', squash=sq, nu=7, nv=5)
        card(sb, X, 0, -0.19, 0.12, ('5.90', '3.90', '4.90', '6.90', '7.50')[k], jc.NEON[k % 4], out=True, sub='לק"ג')
    sb.solid_rect(-2.45, 0.38, -1.40, -0.98, 0.5, 'crates')


def wall_or_down(): return (0.0, 0.0, 0.0)


def crate_flat(sb, M):
    sb.add('items', S.p_rbox(0.29, 0.29, 0.035, 0.01, 1), M, cell='cardboard', bevel=False)
    for i in range(5):
        for j in range(5): sb.add('items', p_ell(0.021, 0.021, 0.027, 7, 5), M @ M_at(-0.108 + i * 0.054, -0.108 + j * 0.054, 0.048), cell='bread' if (i * 3 + j) % 4 else 'cheesecake', bevel=False)


def S_carton(sb, M, w, d, h, rg):
    bx(sb, 'items', w, d, h, M, 'cardboard'); bx(sb, 'items', w + 0.002, 0.05, 0.06, M @ M_at(0, 0, h - 0.058), 'kraft'); bx(sb, 'items', w + 0.002, 0.05, 0.002, M @ M_at(0, 0, h), 'kraft')


# ================================================================ 109: the ice cream parlour (the promenade)
def ice_mats():
    n = 109; common_mats(n, wall_tex='stucco', wall_col='#fdf2ec', board='#f0a3b8', letters='#a51d4c'); sheet(n, SG.ice_sheet)
    mdef(n, 'mint', 'subway', '#8fd6c4', 0.7); mdef(n, 'wood', 'oak', '#d6b083', 0.6); mdef(n, 'pinkp', None, '#ea8fa8', rough=0.42); mdef(n, 'white', None, '#f7f4ee', rough=0.35); mdef(n, 'stainless', 'metal', '#dfe2e4', 0.4); mdef(n, 'glow', None, '#fff6ea', lit='#fff2e0'); mdef(n, 'glowsign', None, '#ff6a9a', lit='#ff5a90'); mdef(n, 'screen', None, '#bfe0ff', lit='#bfe0ff'); mdef(n, 'bulb', None, '#ffc070', lit='#ffb050')


def gelato_tub(sb, r, M, i, rg, w=0.30, d=0.42):
    """a steel pan heaped with ice cream: ridges the scoop left, a dip where it was served from, a flag with its name"""
    for x, y, a, b in ((0, -d / 2, w, 0.008), (0, d / 2, w, 0.008), (-w / 2, 0, 0.008, d), (w / 2, 0, 0.008, d)): bx(sb, 'stainless', a, b, 0.05, M @ M_at(x, y, -0.04))
    ph = rg.random() * 6; k = rg.uniform(2.2, 3.4); dx, dy = rg.uniform(-0.3, 0.3), rg.uniform(-0.5, -0.1); u0, v0, u1, v1 = SH.at['ice%d' % i]; full = rg.uniform(0.115, 0.175)
    def fn(s, t):
        X, Y = 2 * s - 1, 2 * t - 1; e = max(0.0, (1 - abs(X) ** 4) * (1 - abs(Y) ** 4)); z = full * e ** 0.8 + 0.028 * e * math.sin(k * 3.1 * Y + 1.5 * math.sin(2.2 * X + ph) + ph) + 0.014 * e * math.sin(9 * X + 5 * Y + ph) - 0.075 * math.exp(-((X - dx) ** 2 + (Y - dy) ** 2) / 0.10) * e
        return (X * (w / 2 - 0.006), Y * (d / 2 - 0.006), z - 0.012)
    G = p_grid(fn, 16, 20, smooth=True); G.UV = [[(u0 + (u1 - u0) * (0.5 + G.V[q][0] / w * 0.98), v0 + (v1 - v0) * (0.5 + G.V[q][1] / d * 0.98)) for q in f] for f in G.F]; gput(sb, r, G, M)
    gput(sb, r, gbox(0.15, 0.003, 0.068, SH.at['fl%d' % i]), M @ M_at(0.0, d / 2 - 0.03, full + 0.045, rx=-12, rz=rg.normal() * 4)); tb(sb, 'items', [(0, d / 2 - 0.03, 0.02), (0, d / 2 - 0.028, full + 0.05)], 0.002, 'chrome', M, 4)
    if i % 3 == 0: tb(sb, 'items', [(dx * w / 2, dy * d / 2, 0.03), (dx * w / 2 + 0.05, dy * d / 2 + 0.14, 0.15)], 0.009, 'plastic_black' if i % 2 else 'chrome', M)


def cone_part(r=0.027, h=0.115): return ground([(0.004, 0, 0), (r, h * 0.94, 0.93), (r * 1.06, h, 1.0)], SH.at['waffle'], 10)


def scoop(sb, r, M, i, R):
    G = p_ell(R, R, R * 0.92, 12, 8); u0, v0, u1, v1 = SH.at['ice%d' % i]; G.V = [(x * (1 + 0.05 * math.sin(9 * z / R + 7 * x / R)), y * (1 + 0.05 * math.sin(8 * z / R)), z) for x, y, z in G.V]; G.UV = [[(u0 + (u1 - u0) * (0.5 + 0.48 * G.V[q][0] / R / 1.06), v0 + (v1 - v0) * (0.5 + 0.48 * G.V[q][2] / R / 1.06)) for q in f] for f in G.F]; gput(sb, r, G, M)


def ice(sb):
    M_.apron(sb)
    n = 109; W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(109)
    st_shell(sb, 'floor', 'wall', 'ceiling', wall_b='mint'); st_front(sb, -1.8, 1.4); st_facade(sb, '', '', font=F_DISP, awning=['#ea8fa8', '#fdf6ea', '#8fd6c4', '#fdf6ea'], awn_proj=1.45)
    # the glass case across the shop: twelve flavours in two rows of six, tilted to the people, lamps under its hood
    u0, u1, v0, v1 = -0.85, W / 2 - 0.05, 3.2, 4.2; um = (u0 + u1) / 2; L = u1 - u0
    sb.add('pinkp', S.p_rbox(L, v1 - v0 - 0.06, 0.80, 0.05, 3), M_at(um, (v0 + v1) / 2 + 0.03, FZ + 0.08), bevel=False); bx(sb, 'black', L - 0.08, v1 - v0 - 0.12, 0.08, M_at(um, (v0 + v1) / 2 + 0.03, FZ))
    for k in range(13): sb.add('white', p_box(0.035, 0.014, 0.66), M_at(u0 + 0.16 + k * (L - 0.32) / 12, v0 + 0.055, FZ + 0.14))
    bx(sb, 'white', L + 0.02, 0.10, 0.03, M_at(um, v0 + 0.06, FZ + 0.88)); bx(sb, 'stainless', L, 0.98, 0.02, M_at(um, 3.68, FZ + 0.90, rx=9)); r = run(sb, M_at(um, v1, FZ + 0.84), L, 0.42, 1.0); w = (L - 0.10) / 6
    for i in range(12): gelato_tub(sb, r, M_at(u0 + 0.05 + w * (i % 6 + 0.5), 3.47 + 0.46 * (i // 6), FZ + 0.915 + 0.073 * (i // 6), rx=9), [2, 0, 4, 3, 1, 9, 5, 7, 8, 10, 6, 11][i], rg, w - 0.03, 0.42)
    def fn(s, t): a = t * math.pi / 2; return (u0 + 0.01 + (L - 0.02) * s, v0 + 0.03 + 0.50 * (1 - math.cos(a)), FZ + 0.91 + 0.50 * math.sin(a))
    sb.add('case', p_grid(fn, 1, 7), uv='own', bevel=False); bx(sb, 'case', L - 0.02, 0.36, 0.008, M_at(um, v0 + 0.71, FZ + 1.405)); bx(sb, 'white', L, 0.05, 0.03, M_at(um, v0 + 0.90, FZ + 1.395)); led_strip(sb, (u0 + 0.05, v0 + 0.55, FZ + 1.385), (u1 - 0.05, v0 + 0.55, FZ + 1.385), 16.0, mat='lamp')
    for x in (u0 + 0.01, u1 - 0.01):
        P = [(x, v0 + 0.03, FZ + 0.90)] + [fn((x - u0) / L, t / 7) for t in range(8)] + [(x, v0 + 0.90, FZ + 1.40), (x, v0 + 0.90, FZ + 0.90)]; tb(sb, 'items', [(x, p[1], p[2]) for p in P[1:9]], 0.010, 'chrome'); bx(sb, 'white', 0.02, 0.03, 0.50, M_at(x, v0 + 0.90, FZ + 0.90))
    sb.solid_rect(u0 - 0.02, u1, v0 - 0.02, v1 + 0.02, 1.4, 'vitrine')
    # the till's counter: towers of cones and cups, jars of toppings
    counter_box(sb, -W / 2 + 0.05, -0.90, 4.0, 4.6, 1.0, body='white', top='marble'); r = run(sb, M_at(-1.92, 4.6, FZ + 1.0), 2.05, 0.6, 0.6)
    for k in range(3):
        X = M_at(-2.72 + k * 0.135, 4.40, FZ + 1.0); sb.add('case', p_cyl(0.055, 0.42, 12), X, uv='tri', scale=1.0, bevel=False)
        for q in range(12): gput(sb, r, cone_part(0.034, 0.12), X @ M_at(0, 0, 0.145 + q * 0.024, rx=180))
    for k in range(4):
        X = M_at(-2.80 + k * 0.115, 4.12, FZ + 1.0); sb.add('case', p_lathe([(0, 0), (0.045, 0), (0.05, 0.12), (0.04, 0.14), (0, 0.15)], 12), X, uv='tri', scale=1.0, bevel=False); [sb.add('items', p_ell(0.007, 0.007, 0.006, 5, 3), X @ M_at(rg.normal() * 0.017, rg.normal() * 0.017, 0.01 + 0.09 * rg.random()), cell=(['candy%d' % (q % 4)], ['choc'], ['pistachio'], ['petal_white'])[k][0], bevel=False) for q in range(34)]
    for k in range(3):
        for q in range(9 - 2 * k): gput(sb, r, ground([(0.032, 0, 0), (0.045, 0.055, 0.95), (0.047, 0.058, 1)], SH.at['cup%d' % k], 12), M_at(-1.02 - 0.0, 4.14 + k * 0.12, FZ + 1.0 + q * 0.016))
    # behind: a counter with the milkshake mixers, a sink, a waffle iron; shelves of cups, syrups and boxes of cones; the menu
    Mb = WM(sb, 'B', 0.5); bx(sb, 'white', 4.6, 0.58, 0.88, Mb @ M_at(0, -0.29, FZ)); bx(sb, 'marble', 4.64, 0.62, 0.035, Mb @ M_at(0, -0.31, FZ + 0.88)); solid_box(sb, Mb, -2.3, 2.3, 0, -0.62, 0.95, 'back'); T = Mb @ M_at(0, 0, FZ + 0.915)
    for k in range(8): bx(sb, 'steel', 0.16, 0.02, 0.012, Mb @ M_at(-2.0 + k * 0.57, -0.592, FZ + 0.74)); bx(sb, 'black', 0.006, 0.004, 0.80, Mb @ M_at(-1.715 + k * 0.57, -0.582, FZ + 0.06))
    for k in range(2): X = T @ M_at(-1.95 + k * 0.32, -0.30, 0); sb.add('items', S.p_rbox(0.17, 0.20, 0.03, 0.01, 1), X, cell='chrome', bevel=False); bx(sb, 'items', 0.07, 0.07, 0.42, X @ M_at(0, 0.06, 0), ('candy2', 'wrap_pink')[k]); sb.add('items', S.p_rbox(0.11, 0.19, 0.10, 0.03, 2), X @ M_at(0, -0.01, 0.40), cell=('candy2', 'wrap_pink')[k], bevel=False); sb.add('items', p_lathe([(0, 0), (0.040, 0), (0.052, 0.17), (0.049, 0.17), (0.037, 0.01)], 14), X @ M_at(0, -0.045, 0.035), cell='chrome', bevel=False); tb(sb, 'items', [(0, -0.045, 0.40), (0, -0.045, 0.10)], 0.005, 'chrome', X)
    X = T @ M_at(-1.15, -0.30, 0); sb.add('items', p_cyl(0.14, 0.09, 22), X, cell='plastic_black', bevel=False); sb.add('items', p_cyl(0.14, 0.04, 22), X @ M_at(0, 0.10, 0.12, rx=-58), cell='chrome', bevel=False); r = run(sb, X @ M_at(0, 0.2, 0), 0.6, 0.2, 0.5); gput(sb, r, ground([(0.11, 0.09, 0), (0.11, 0.10, 1)], SH.at['waffle'], 16), X); [gput(sb, r, ground([(0.10, 0, 0.1), (0.10, 0.014, 0.95)], SH.at['waffle'], 14), X @ M_at(0.30, 0, q * 0.015, rz=rg.uniform(0, 90))) for q in range(6)]
    bx(sb, 'steel', 0.52, 0.40, 0.006, T @ M_at(0.10, -0.31, 0)); bx(sb, 'black', 0.42, 0.30, 0.004, T @ M_at(0.10, -0.31, 0.004)); tb(sb, 'items', S.round_path([(0.10, -0.08, 0), (0.10, -0.08, 0.30), (0.10, -0.28, 0.30), (0.10, -0.28, 0.22)], 0.05), 0.012, 'chrome', T, 8)
    r = run(sb, T @ M_at(1.3, 0, 0), 1.9, 0.32, 0.4)
    for k in range(5): bottle(sb, T, 0.62 + k * 0.085, -0.20 + 0.04 * (k % 2), 0, ('choc', 'juice_red', 'crate_yellow', 'crema', 'juice_green')[k], 0.24, 0.032, cap='plastic_white')
    for k in range(4): gput(sb, r, gbox(0.26, 0.20, 0.17, SH.at['cup%d' % (k % 3)]), T @ M_at(1.32 + (k % 2) * 0.29, -0.22, 0.175 * (k // 2), rz=rg.normal() * 4))
    sb.add('items', S.p_rbox(0.24, 0.32, 0.36, 0.03, 2), T @ M_at(2.02, -0.28, 0), cell='chrome', bevel=False); bx(sb, 'items', 0.18, 0.01, 0.10, T @ M_at(2.02, -0.443, 0.22), 'plastic_black')
    for z in (1.52, 1.90):
        bx(sb, 'wood', 1.5, 0.24, 0.03, Mb @ M_at(-1.50, -0.12, FZ + z)); r = run(sb, Mb @ M_at(-1.5, 0, FZ + z + 0.03), 1.5, 0.3, 0.24)
        for k in range(9):
            for q in range(int(rg.integers(3, 11))): gput(sb, r, ground([(0.034, 0, 0), (0.048, 0.06, 0.95), (0.050, 0.063, 1)], SH.at['cup%d' % ((k + int(z * 10)) % 3)], 12), Mb @ M_at(-2.16 + k * 0.165, -0.12, FZ + z + 0.03 + q * 0.017))
    r = run(sb, Mb @ M_at(0.85, 0, FZ + 1.42), 2.0, 1.3, 0.05); bx(sb, 'white', 2.02, 0.03, 1.28, Mb @ M_at(0.85, -0.016, FZ + 1.41)); gput(sb, r, gbox(1.94, 0.01, 1.20, SH.at['menu']), Mb @ M_at(0.85, -0.036, FZ + 1.45))
    # the left wall: a painted picture of the beach, a neon cone; two small tables by the window; bunting across the room
    Ml = WM(sb, 'L', 2.45); r = run(sb, Ml @ M_at(0, 0, FZ + 1.2), 2.0, 1.3, 0.04); gput(sb, r, gbox(1.9, 0.02, 1.24, SH.at['mural']), Ml @ M_at(0, -0.012, FZ + 1.22)); bx(sb, 'white', 1.98, 0.012, 1.32, Ml @ M_at(0, -0.006, FZ + 1.18))
    X = WM(sb, 'R', 1.75) @ M_at(0, -0.04, FZ + 1.45); tb(sb, 'glowsign', [(-0.20, 0, 0.42), (0, 0, 0), (0.20, 0, 0.42)], 0.011, None, X); tb(sb, 'glowsign', [(0.24 * math.cos(a), 0, 0.46 + 0.24 * math.sin(a)) for a in np.linspace(-0.15, math.pi + 0.15, 17)] , 0.011, None, X); tb(sb, 'lamp', [(-0.24, 0, 0.42), (-0.12, 0, 0.38), (0, 0, 0.42), (0.12, 0, 0.38), (0.24, 0, 0.42)], 0.010, None, X); p = X @ Vector((0, -0.15, 0.4)); sb.light('POINT', tuple(p), 9.0, size=0.12, temp=2700)
    for k, (u, v) in enumerate(((0.75, 1.15), (2.25, 1.15))):
        small_table(sb, u, v, 0.30, 0.74, top='marble', cell='steel'); chair(sb, u - 0.52, v, (1, 0), seat='pinkp', frame='black', back='pinkp') if k == 0 else None; chair(sb, u + 0.50, v + 0.05, (-1, 0), seat='pinkp', frame='black', back='pinkp'); r = run(sb, M_at(u, v + 0.3, FZ + 0.74), 0.6, 0.2, 0.6); gput(sb, r, ground([(0.032, 0, 0), (0.045, 0.055, 0.95), (0.047, 0.058, 1)], SH.at['cup%d' % k], 12), M_at(u + 0.05, v, FZ + 0.74)); scoop(sb, r, M_at(u + 0.05, v, FZ + 0.80), 2 + k * 2, 0.036); bx(sb, 'items', 0.09, 0.09, 0.09, M_at(u - 0.12, v + 0.08, FZ + 0.74), 'napkin')
    for k, v in enumerate((1.6, 2.9)):
        P = [(-W / 2 + 0.05 + (W - 0.1) * t, v, CZ - 0.12 - 0.35 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 17)]; tb(sb, 'items', P, 0.003, 'plastic_white', None, 4)
        for q in range(16): a, b = P[q], P[q + 1]; sb.add('leaves', quad((a[0] + 0.03, v, a[2]), (b[0] - 0.03, v, b[2]), ((a[0] + b[0]) / 2 + 0.002, v, a[2] - 0.20), ((a[0] + b[0]) / 2 - 0.002, v, a[2] - 0.20)), cell=('wrap_pink', 'candy2', 'tagy', 'petal_white')[(q + k) % 4], bevel=False)
    sb.add('items', S.p_rbox(0.44, 0.44, 0.02, 0.01, 1), M_at(-2.55, 1.05, FZ), cell='plastic_grey', bevel=False); sb.add('pinkp', p_lathe([(0, 0), (0.17, 0), (0.19, 0.62), (0.20, 0.66), (0.16, 0.70), (0.10, 0.70), (0.09, 0.60), (0, 0.55)], 20), M_at(-2.6, 0.75, FZ), uv='tri', scale=1.0, bevel=False); sb.solid_disc(-2.6, 0.75, 0.21, 0.7, 'bin')
    sb.spot(0.3, 2.75, 0, 1, 'browse'); sb.spot(1.6, 2.75, 0, 1, 'browse'); sb.spot(-1.45, 3.5, 0, 1, 'queue')
    for u in (-0.2, 1.0, 2.2): pendant(sb, u, 3.75, 2.15, 'pinkp', 34.0, 'dome')
    for v in (1.2, 2.5, 5.2, 6.6): downlight(sb, -1.4, v, 44.0, cz=CZ - 0.04); downlight(sb, 1.4, v, 40.0, cz=CZ - 0.04)
    # outside: a cone as tall as a child, a bench in three colours, a small table, a board
    X = M_at(2.62, -0.62, FZ); sb.add('items_out', p_cyl(0.26, 0.06, 24), X, cell='concrete', bevel=False); C = ground([(0.05, 0.06, 0), (0.24, 0.84, 0.97), (0.26, 0.86, 1)], SH.at['waffle'], 24); gput(sb, None, C, X)
    for i, (x, y, z, R) in enumerate(((-0.11, 0.02, 0.98, 0.19), (0.12, 0.0, 0.99, 0.19), (0.0, 0.0, 1.22, 0.20))): scoop(sb, None, X @ M_at(x, y, z), (2, 3, 0)[i], R)
    sb.add('items_out', p_ell(0.05, 0.05, 0.05, 12, 8), X @ M_at(0, 0, 1.44), cell='plastic_red', bevel=False); sb.solid_disc(2.62, -0.62, 0.30, 1.4, 'cone')
    wood_bench(sb, 0.55, -0.42, 1.7, 'items_out', cell='wrap_pink'); aframe(sb, -0.70, -1.35, [('גלידה', 0.42), 'שנים עשר טעמים', 'כדור ב-16'], rz=6, bg='#fdf3e6', fg='#c2406a')


# ================================================================ 110: second-hand books (Allenby)
def books_mats():
    n = 110; common_mats(n, wall_tex='plaster2', wall_col='#ebe3d0', board='#23424a', letters='#f0d79a', ceil_col='#efe6d4'); sheet(n, SG.books_sheet)
    mdef(n, 'wood', 'woodt', '#b98a5c', 0.8); mdef(n, 'wood_out', 'woodt', '#c49a6a', 0.8, lm=False); mdef(n, 'shade', 'linen', '#f2c46a', 0.6, lit='#ffb84a'); mdef(n, 'rug', 'linen', '#8a3a30', 1.0); mdef(n, 'screen', None, '#bfe0ff', lit='#bfe0ff'); mdef(n, 'glowsign', None, '#ffc060', lit='#ffb040')
    global ARMC
    ARMC, _ = model('ArmChair_01', 'oldarmchair', 512); mdef(n, 'armch', 'oldarmchair', '#d9b48a', 1.0)


def book_up(sb, r, M, x, z, w, h, d, rg, depth, lean=0.0):
    f = SH.at['sp%d' % rg.integers(0, 128)]; gput(sb, r, gbox(w, d, h, f, top=SH.at['pages']), M @ M_at(x + w / 2, -depth + 0.012 + d / 2 + 0.018 * rg.random(), z, ry=lean))


def book_flat(sb, r, M, rg, w=None, d=None, h=None, out=False):
    """a book lying down, its spine to the front; returns its thickness"""
    w = w or rg.uniform(0.19, 0.27); d = d or w * rg.uniform(0.66, 0.78); h = h or rg.uniform(0.014, 0.045); f = SH.at['sp%d' % rg.integers(0, 128)]
    gput(sb, None if out else r, gbox(w, d, h, f, top=SH.at['cv%d' % rg.integers(0, 24)], side=SH.at['pages'], back=SH.at['pages'], rot=1), M); return h


def book_pile(sb, r, M, n, rg, out=False):
    z = 0.0
    for k in range(n): z += book_flat(sb, r, M @ M_at(rg.normal() * 0.012, rg.normal() * 0.012, z, rz=rg.normal() * 9 + (180 if rg.random() < 0.3 else 0)), rg, out=out)
    return z


def bookcase(sb, wall, s, L, rg, levels=(0.08, 0.42, 0.76, 1.09, 1.41, 1.73, 2.05, 2.37), dep=0.25, top=2.72, tilt=0.6):
    """an old case that has settled: its boards sag and slope, books upright, leaning and laid across"""
    M = WM(sb, wall, s) @ M_at(0, 0, 0, ry=rg.normal() * 0.35)
    for x in (-L / 2, L / 2): bx(sb, 'wood', 0.028, dep, top, M @ M_at(x, -dep / 2 - 0.005, FZ, ry=rg.normal() * 0.5))
    sb.add('wood', quad((-L / 2, -0.006, FZ), (L / 2, -0.006, FZ), (L / 2, -0.006, FZ + top), (-L / 2, -0.006, FZ + top)), M, bevel=False, grain=2); bx(sb, 'wood', L + 0.05, dep + 0.02, 0.026, M @ M_at(0, -dep / 2 - 0.005, FZ + top))
    for k, z in enumerate(levels):
        sl = math.tan(math.radians(rg.normal() * tilt)); sag = rg.uniform(0.004, 0.018); zz = lambda x: FZ + z + sl * x - sag * (1 - (2 * x / L) ** 2); q = L / 4
        for j in range(4): xa = -L / 2 + q * j; za, zb = zz(xa), zz(xa + q); bx(sb, 'wood', q + 0.002, dep, 0.022, M @ M_at(xa + q / 2, -dep / 2 - 0.005, (za + zb) / 2 - 0.022, ry=-math.degrees(math.atan2(zb - za, q))))
        clear = (levels[k + 1] if k + 1 < len(levels) else top) - z - 0.035; r = run(sb, M @ M_at(0, 0, FZ + z - 0.03), L, clear + 0.05, dep); x = -L / 2 + 0.02; lim = L / 2 - 0.02
        while x < lim - 0.02:
            t = rg.random()
            if t < 0.05 and x < lim - 0.3:                       # (a few laid across)
                h = 0
                while h < clear * rg.uniform(0.4, 0.85): h += book_flat(sb, r, M @ M_at(x + 0.125, -dep / 2 - 0.02, zz(x + 0.12) + 0.004 + h, rz=rg.normal() * 5), rg, w=rg.uniform(0.2, 0.24), d=0.165)
                x += 0.26; continue
            if t < 0.085: x += rg.uniform(0.02, 0.07); h = min(clear, rg.uniform(0.20, 0.25)); book_up(sb, r, M, x, zz(x) + 0.006, 0.026, h, 0.15, rg, dep, lean=rg.uniform(8, 15) * -1); x += 0.075; continue
            m = int(rg.integers(3, 12)); H = rg.uniform(0.175, min(0.29, clear)); wd = rg.uniform(0.016, 0.046)
            for _ in range(m):
                w = max(0.012, wd * rg.uniform(0.7, 1.35))
                if x + w > lim: break
                book_up(sb, r, M, x, zz(x + w / 2) + 0.001, w - 0.001, min(clear, H * rg.uniform(0.93, 1.05)), rg.uniform(0.12, 0.19), rg, dep, lean=rg.normal() * 0.7); x += w
            else: continue
            break
    for q in range(int(L / 0.3)):                                # (more on its top, up to the ceiling)
        if rg.random() < 0.75: r = run(sb, M @ M_at(-L / 2 + 0.17 + q * 0.3, 0, FZ + top + 0.026), 0.3, 0.3, dep); book_pile(sb, r, M @ M_at(-L / 2 + 0.17 + q * 0.3, -dep / 2 - 0.01, FZ + top + 0.026), int(rg.integers(3, 9)), rg)
    solid_box(sb, M, -L / 2, L / 2, 0, -dep - 0.01, top, 'bookcase')


def books(sb):
    M_.apron(sb)
    n = 110; W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(110)
    st_shell(sb, 'floor', 'wall', 'ceiling'); st_front(sb, -2.05, 1.4); st_facade(sb, '', '', font=F_DISP, extra_text=[(heb('קונים · מוכרים · מחליפים'), 0, 0.21)])
    for k in range(6): bookcase(sb, 'L', 1.62 + k * 1.10, 1.08, rg)
    for k in range(4): bookcase(sb, 'R', 3.55 + k * 1.10, 1.08, rg)
    for wl, ss, T in (('L', 1.62, ('רומנים', 'מתח', 'שירה', 'היסטוריה', 'פילוסופיה', 'מדע בדיוני')), ('R', 3.55, ('ילדים', 'בישול', 'אמנות', 'מסעות')), ('B', -1.75, ('יהדות', 'מחזות', 'לועזית'))):   # (what is where: cards pinned to the cases)
        for k, t in enumerate(T): hand_sign(sb, WM(sb, wl, ss + k * 1.10 + rg.normal() * 0.12), 0, -0.275, FZ + 2.655, 0.34, 0.11, [(t, 0.8)], bg=('#f4ecd2', '#ffe97a', '#fffaf0')[k % 3])
    for k in range(3): bookcase(sb, 'B', -1.75 + k * 1.12, 1.10, rg)
    # the reading corner by the window: the old armchair, a standard lamp with a yellow shade, a rug, a side table with tea
    sb.add('rug', p_box(1.7, 1.5, 0.010), M_at(2.15, 1.45, FZ), bevel=False); [bx(sb, 'items', 0.02, 1.5, 0.011, M_at(2.15 + s_ * 0.74, 1.45, FZ), 'crema') for s_ in (-1, 1)]
    X = M_at(2.42, 1.78, FZ + 0.01, rz=-42); sb.add('armch', ARMC, X, uv='own', bevel=False); sb.solid_disc(2.42, 1.78, 0.46, 0.9, 'armchair', 10)
    lu, lv = 2.92, 0.72; sb.add('items', p_lathe([(0, 0), (0.15, 0), (0.15, 0.02), (0.03, 0.05), (0.014, 0.08), (0.014, 1.38), (0, 1.38)], 18), M_at(lu, lv, FZ), cell='brass', bevel=False); sb.add('shade', p_lathe([(0.235, 1.30), (0.150, 1.62)], 26), M_at(lu, lv, FZ), uv='tri', scale=0.5, bevel=False); sb.add('globe' if False else 'lamp', p_ell(0.045, 0.045, 0.055, 12, 8), M_at(lu, lv, FZ + 1.43), uv='tri', scale=1.0, bevel=False)
    sb.light('POINT', (lu, lv, FZ + 1.20), 34.0, size=0.12, temp=2700); sb.light('POINT', (lu, lv, FZ + 1.75), 22.0, size=0.12, temp=2700); sb.solid_disc(lu, lv, 0.16, 1.6, 'lamp')
    small_table(sb, 1.58, 1.02, 0.22, 0.52, top='wood', cell='wood_dark'); cup(sb, 1.62, 0.95, FZ + 0.52); r = run(sb, M_at(1.58, 1.25, FZ + 0.52), 0.45, 0.2, 0.45); book_pile(sb, r, M_at(1.52, 1.08, FZ + 0.52), 3, rg)
    # the big table in the middle, heaped; crates of records; piles on the floor along the cases
    tu, tv = -0.10, 3.35; bx(sb, 'wood', 1.05, 1.9, 0.04, M_at(tu, tv, FZ + 0.70))
    for x in (-0.44, 0.44):
        for y in (-0.86, 0.86): bx(sb, 'wood', 0.06, 0.06, 0.70, M_at(tu + x, tv + y, FZ))
    bx(sb, 'wood', 0.95, 1.8, 0.025, M_at(tu, tv, FZ + 0.18)); sb.solid_rect(tu - 0.53, tu + 0.53, tv - 0.96, tv + 0.96, 0.9, 'table')
    for i in range(4):
        for j in range(6):
            p = M_at(tu - 0.39 + i * 0.26, tv - 0.76 + j * 0.305, FZ + 0.74, rz=(0, 90, 180, -90)[(i + j) % 4] if i in (0, 3) else rg.normal() * 6); r = run(sb, M_at(tu - 0.39 + i * 0.26, tv - 0.61 + j * 0.305, FZ + 0.74), 0.28, 0.4, 0.32); book_pile(sb, r, p, int(rg.integers(1, 5)) + int(rg.random() < 0.3) * 6, rg)
    for i in range(3): r = run(sb, M_at(tu - 0.3 + i * 0.3, tv, FZ + 0.205), 0.3, 0.4, 0.4); book_pile(sb, r, M_at(tu - 0.3 + i * 0.3, tv - 0.55, FZ + 0.205), int(rg.integers(5, 12)), rg)
    for u, v, m in ((-2.68, 2.72, 7), (-2.66, 3.06, 12), (-2.70, 5.86, 6), (-2.66, 6.20, 14), (2.70, 5.24, 12), (0.74, 2.62, 9), (0.78, 2.98, 5), (-0.92, 2.70, 6), (-1.30, 7.38, 11), (1.72, 6.12, 10), (-0.86, 6.20, 12), (2.40, 4.62, 6), (-2.40, 1.70, 5), (-2.72, 1.62, 13), (-2.70, 1.98, 9), (-2.70, 4.55, 16), (-2.72, 4.92, 10), (2.72, 4.55, 14), (2.70, 4.88, 8), (2.72, 3.28, 11), (0.72, 4.50, 0), (-0.95, 7.42, 15), (-0.62, 7.45, 9), (1.55, 7.45, 12)):
        if m: r = run(sb, M_at(u, v + 0.16, FZ), 0.34, 0.6, 0.34); h = book_pile(sb, r, M_at(u, v, FZ, rz=(90 if u < 0 else -90) if abs(u) > 2 else 0), m, rg); sb.solid_rect(u - 0.14, u + 0.14, v - 0.14, v + 0.14, h, 'pile')
    X = M_at(1.25, 4.05, FZ, rz=4); crate(sb, X, 0.62, 0.40, 0.30, 'crate_wood', wood=True); r = run(sb, X @ M_at(0, 0.2, 0), 0.7, 0.4, 0.4)
    for k in range(17): gput(sb, r, gbox(0.31, 0.006, 0.31, SH.at['lp%d' % (k % 4)]), X @ M_at(rg.normal() * 0.006, -0.15 + k * 0.018, 0.02, rx=-6 - rg.random() * 5))
    sb.solid_rect(0.92, 1.58, 3.84, 4.27, 0.4, 'records')
    # the desk with the till: a green-shaded reading lamp, a bell, a stack to price, a globe
    counter_box(sb, -0.55, 1.35, 6.05, 6.65, 1.0, body='wood', top='wood'); r = run(sb, M_at(0.4, 6.65, FZ + 1.0), 1.9, 0.4, 0.6); book_pile(sb, r, M_at(-0.36, 6.40, FZ + 1.0), 7, rg); book_pile(sb, r, M_at(1.12, 6.48, FZ + 1.0), 4, rg); gput(sb, r, gbox(0.17, 0.02, 0.24, SH.at['cv5']), M_at(0.92, 6.12, FZ + 1.0, rx=-14))
    for u, v, m in ((-0.10, 6.42, 5), (-0.38, 6.16, 3), (1.12, 6.24, 0)): book_pile(sb, run(sb, M_at(u, v + 0.2, FZ + 1.0), 0.3, 0.4, 0.4), M_at(u, v, FZ + 1.0, rz=rg.normal() * 12), m, rg)
    for k in range(9): bx(sb, 'items', 0.15, 0.21, 0.0012, M_at(0.10 + rg.normal() * 0.05, 6.16 + rg.normal() * 0.02, FZ + 1.0 + k * 0.0013, rz=rg.uniform(-30, 30)), 'tagw')
    X = M_at(1.20, 6.18, FZ + 1.0); sb.add('items', p_lathe([(0, 0), (0.07, 0), (0.07, 0.012), (0.01, 0.03), (0.01, 0.30), (0, 0.30)], 14), X, cell='brass', bevel=False); sb.add('items', p_lathe([(0.10, 0.24), (0.095, 0.29), (0.04, 0.34), (0.01, 0.345)], 18), X, cell='pot_green', bevel=False); sb.add('lamp', p_ell(0.03, 0.03, 0.03, 10, 6), X @ M_at(0, 0, 0.26), uv='tri', scale=1.0, bevel=False); sb.light('SPOT', (1.20, 6.18, FZ + 1.24), 22.0, size=0.04, temp=2700, spot=(2.2, 0.6))
    # a ladder on the right cases, the map, a globe on top, plants in the window with books shown in it
    X = M_at(W / 2 - 0.42, 6.15, FZ, rz=-90); [bx(sb, 'wood', 0.05, 0.03, 2.42, X @ M_at(s_ * 0.20, -0.18, 0, rx=-9.5)) for s_ in (-1, 1)]; [bx(sb, 'wood', 0.40, 0.09, 0.025, X @ M_at(0, -0.18 + 0.0503 * k, 0.3 * k)) for k in range(1, 8)]; sb.solid_rect(W / 2 - 0.68, W / 2 - 0.25, 5.92, 6.38, 2.2, 'ladder')
    Mr = WM(sb, 'R', 2.30); r = run(sb, Mr @ M_at(0, 0, FZ + 1.35), 1.2, 0.9, 0.04); gput(sb, r, gbox(1.06, 0.006, 0.76, SH.at['map']), Mr @ M_at(0, -0.01, FZ + 1.42)); [tb(sb, 'items', [(-0.56, -0.012, FZ + z), (0.56, -0.012, FZ + z)], 0.014, 'wood_dark', Mr) for z in (1.42, 2.18)]
    bx(sb, 'wood', 3.0, 0.34, 0.05, M_at(0.25, 0.42, FZ + 0.42)); [bx(sb, 'wood', 0.04, 0.30, 0.42, M_at(x, 0.42, FZ)) for x in (-1.15, 0.25, 1.65)]; sb.solid_rect(-1.27, 1.77, 0.22, 0.60, 0.6, 'window shelf'); r = run(sb, M_at(0.25, 0.60, FZ + 0.47), 3.0, 0.4, 0.4)
    for k in range(9): x = -1.08 + k * 0.33; (gput(sb, r, gbox(0.17, 0.022, 0.24, SH.at['pages'], back=SH.at['cv%d' % (k * 2 + 3)]), M_at(x, 0.40, FZ + 0.47, rx=14)) if k % 3 != 2 else book_pile(sb, r, M_at(x, 0.42, FZ + 0.47), 5, rg)); gput(sb, r, gbox(0.17, 0.022, 0.24, SH.at['cv%d' % (k * 2 + 3)]), M_at(x, 0.35, FZ + 0.47, rx=-14)) if k % 3 != 2 else None
    X = M_at(-1.72, 5.10, FZ); sb.add('items', p_cyl(0.13, 0.03, 18), M_at(0.10, 7.62, FZ + 2.75), cell='wood_dark', bevel=False); sb.add('items', p_ell(0.14, 0.14, 0.14, 18, 12), M_at(0.10, 7.62, FZ + 2.95), cell='petal_blue', bevel=False)
    sb.spot(-2.25, 2.6, -1, 0, 'browse'); sb.spot(-2.25, 5.6, -1, 0, 'browse'); sb.spot(-0.95, 3.4, 1, 0, 'browse'); sb.spot(2.35, 5.2, 1, 0, 'browse')
    for u, v in ((-1.5, 1.6), (0.2, 2.8), (0.2, 4.4), (-1.5, 4.0), (1.9, 3.6), (0.4, 6.3), (-1.6, 6.4)): pendant(sb, u, v, 2.42, 'black', 26.0, 'cone')
    # outside: trestles with boxes of books on sale, a chair with a pile, a board
    for k, (u, L) in enumerate(((0.55, 1.5), (2.12, 1.3))):
        X = M_at(u, -0.50, FZ); bx(sb, 'wood_out', L, 0.62, 0.03, X @ M_at(0, 0, 0.62))
        for x in (-L / 2 + 0.18, L / 2 - 0.18):
            for s_ in (-1, 1): sb.add('wood_out', p_box(0.045, 0.03, 0.66), X @ M_at(x, s_ * 0.24, 0, rx=s_ * 9), bevel=False)
        for q in range(3 if k == 0 else 2):
            B = X @ M_at(-L / 2 + 0.26 + q * 0.49, 0, 0.65, rz=rg.normal() * 2); crate(sb, B, 0.46, 0.52, 0.17, 'crate_wood' if (q + k) % 2 else 'cardboard', key='items_out')
            for row in range(2):
                x = -0.205
                while x < 0.19: w = rg.uniform(0.016, 0.042); gput(sb, None, gbox(w - 0.001, 0.15, rg.uniform(0.19, 0.25), SH.at['sp%d' % rg.integers(0, 128)], top=SH.at['pages']), B @ M_at(x + w / 2, -0.13 + row * 0.25, 0.012 + row * 0.03, rx=-10 - 3 * rg.random())); x += w
        sb.solid_rect(u - L / 2, u + L / 2, -0.83, -0.17, 0.95, 'sale'); hand_sign(sb, X, 0, -0.335, 0.40, 0.62, 0.21, [('הכול ב-10 ש״ח', 0.4)], bg='#f2d64a', key='signs_out')
    aframe(sb, -0.95, -1.05, [('ספרים', 0.42), 'יד שנייה · תקליטים', 'שלושה ב-25'], rz=9)

"""Eight more types of street shop (fit-outs for make_street_shops.py), made to stand in many places under many names: 111 clothes,
112 shoes, 113 pharmacy, 114 cafe, 115 toys, 116 phones, 117 glasses and jewellery, 118 housewares. None has a shop of its own in
the street: each is a pattern (proto in street_shops.json.txt) that the game copies (city_shops.json.txt). Frame as in
street_shops_fit.py: u right, v into the shop, z up. The printed goods are shop_goods18.py's; clothes, phones, the espresso machine
and the cakes are the mall shops' (make_dz_shops3.py)."""
import math, os
import numpy as np
from mathutils import Matrix, Vector

SPEC = {   # n: kind, name on the pattern, board, letters, frame, light, gain, W
    111: ('clothes', 'קולב', '#2a2a2d', '#f4efe2', '#2f3236', 3400, 1.7, 6.5), 112: ('shoes', 'סוליה', '#5a3a28', '#f4e6c8', '#4a4d52', 3600, 1.7, 6.5), 113: ('pharmacy', 'מרקחת הצמח', '#f5f7f5', '#1f8a4a', '#e4e6e4', 5000, 1.5, 6.5), 114: ('cafe', 'קפה ברוש', '#20352c', '#f6f1df', '#2f3236', 2700, 2.2, 6.5),
    115: ('toys', 'ארגז הצעצועים', '#f2c230', '#c8242c', '#e4e0d6', 4000, 2.0, 6.5), 116: ('phones', 'קליטה', '#16213a', '#7fd3e6', '#b9bdc2', 5000, 1.5, 6.0), 117: ('optics', 'עדשה', '#1f4e5a', '#f4efe2', '#b08a48', 3600, 1.8, 6.0), 118: ('housewares', 'סיר ומכסה', '#c8553d', '#fff6e6', '#b9bdc2', 4000, 1.6, 6.5)}


def sites(SITES, FRAME, WARM, GAIN):
    for n, (k, he, b, l, fr, w, g, W) in SPEC.items(): SITES[n] = dict(kind=k, he=he, o=(0.0, 0.0), f=(0.0, 1.0), W=W, D=8.0, host=None, side=5.0, proto=True); FRAME[n] = fr; WARM[n] = w; GAIN[n] = g


def register(M):
    g = globals()
    import street_shops_new as N, shop_goods18
    for mod in (M, N):
        for k in dir(mod):
            if not k.startswith('__') and k not in ('register', 'M_') and k not in g: g[k] = getattr(mod, k)
    g['N'] = N; g['SG'] = shop_goods18; g['M_'] = M
    M.FITOUT.update({111: (clothes_mats, clothes), 112: (shoe_mats, shoes), 113: (pharm_mats, pharmacy), 114: (cafe_mats, cafe), 115: (toy_mats, toys), 116: (phone_mats, phones), 117: (optic_mats, optics), 118: (house_mats, housewares)})


def detail(D):
    """what street_detail.py needs to know of these shops: the used look, the air conditioners, the things on the walls"""
    D.FLOOR.update({111: ('laminate', '#e6d6c0', None), 112: ('cem112', ['#d8d2c6', '#6a5a4a', '#d8d2c6', '#6a5a4a'], 3), 113: ('terrazzo', '#f1f4f1', None), 114: ('cem114', ['#e6dcc8', '#2f4a40', '#b8744a', '#2a2a2a'], 2), 115: ('laminate', '#f0dcb4', None), 116: ('stonet', '#eceef0', None), 117: ('herring', '#d8b896', None), 118: ('cem118', ['#e4e0d6', '#c8c2b4', '#e4e0d6', '#c8c2b4'], 3)})
    D.WALL.update({111: ('plaster2', '#efe9df'), 112: ('stucco', '#e8dfd0'), 113: ('plaster2', '#f4f7f5'), 114: ('stucco', '#e9dcc6'), 115: ('plaster2', '#f6eed6'), 116: ('plaster2', '#eef1f3'), 117: ('plaster2', '#f1ebe0'), 118: ('plaster2', '#eeeae0')})
    D.DADO.update({114: ('#3f5f52', 1.15), 118: ('#9ab0a8', 1.10)})
    D.JAMB.update({111: '#8a8478', 112: '#b89a78', 113: '#cfd8d2', 114: '#5a6a5e', 115: '#e2b64a', 116: '#8f9aa6', 117: '#7f9aa0', 118: '#c99a80'})
    c = lambda ac, j, **k: dict(dict(ac=ac, jamb=j, planters=[], tins=[], cartons=[], lamps=3, bin=None, broom=None), **k)
    D.CFG.update({111: c([-1.7], 1), 112: c([1.8], -1, tins=[(-3.0, -0.45, 1)]), 113: c([-2.0, -1.0], 1, bin=(3.02, -0.5)), 114: c([1.6], -1), 115: c([-1.9], -1), 116: c([1.7, 0.7], 1, cartons=[(-2.7, -1.05)]), 117: c([-1.4], 1, tins=[(2.75, -0.45, 2)]), 118: c([2.0], -1)})
    i = lambda ac, ext, fan, fr, broom=None, cl=None: dict(ac=ac, ext=ext, fan=fan, frames=fr, broom=broom, clutter=cl)
    D.IN.update({111: i(('B', 1.5, 2.75), ('R', 0.75), ('B', 2.7, 2.45), ('B', 0.4, 1.95), None, (1.2, 6.42)), 112: i(('B', -2.3, 2.75), ('R', 0.75), ('R', 6.9, 2.4), ('R', 6.9, 1.75), None, (-0.9, 6.42)), 113: i(('B', 2.6, 2.75), ('L', 0.75), ('R', 7.3, 2.4), ('R', 7.3, 1.75), None, (1.5, 6.42)),
                 114: i(('R', 7.2, 2.75), ('B', 0.4), ('B', -1.4, 2.5), ('B', 1.0, 1.75), ('B', 0.05), None), 115: i(('B', -2.5, 2.75), ('R', 0.75), ('B', 2.7, 2.45), ('B', 2.5, 1.75), None, (1.2, 6.42)), 116: i(('B', 2.2, 2.75), ('L', 0.75), ('R', 7.2, 2.4), ('R', 7.2, 1.7), None, None),
                 117: i(('B', -2.2, 2.75), ('R', 0.75), ('L', 7.2, 2.4), ('L', 7.0, 1.7), None, None), 118: i(('B', 2.5, 2.75), ('L', 0.72), ('R', 7.4, 2.4), ('R', 7.3, 1.75), None, (1.2, 6.42))})


# ================================================================ shared
def sheet(n, fn):
    """the shop's goods picture; half as high when half is enough"""
    S_ = fn(); used = S_.y + S_.h
    if used <= 1024: S_.im = S_.im.crop((0, 0, 2048, 1024)); S_.at = {k: (a, (b - 0.5) * 2, c, (d - 0.5) * 2) for k, (a, b, c, d) in S_.at.items()}
    N.SH = S_; globals()['SH'] = S_; S_.save(S.TMP, 'gk_%d' % n, GEN); mdef(n, 'gk', 'gk_%d' % n, '#ffffff', 0.1); mdef(n, 'gk_out', 'gk_%d' % n, '#ffffff', 0.1, lm=False)


def base(n, **k):
    _, he, b, l, *_r = SPEC[n]; common_mats(n, board=b, letters=l, **k)
    mdef(n, 'wood', 'oak', '#c89c6a', 0.6); mdef(n, 'white', None, '#f4f4f1', rough=0.4); mdef(n, 'chrome', 'metal', '#ffffff', 0.4); mdef(n, 'mirror', None, '#dfe8ea', rough=0.03, metal=1.0, lm=False); mdef(n, 'glowsign', None, '#fff6ea', lit='#fff2e0'); mdef(n, 'black_out', 'metal', '#2a2a2a', 0.4, lm=False); mdef(n, 'oak', 'oak', '#efe0cc', 0.7)


def open_(sb, door_u, door_w, awning=None, **k): st_shell(sb, 'floor', 'wall', 'ceiling'); st_front(sb, door_u, door_w); st_facade(sb, '', '', font=k.pop('font', F_DISP), awning=awning, **k)


def pic_(sb, key, w, h, M, d=0.012, r=None, frame=None):
    """a printed picture on a wall or a stand (M: its foot's middle, the front to -y)"""
    if frame: bx(sb, frame, w + 0.05, d + 0.008, h + 0.05, M @ M_at(0, -(d + 0.008) / 2, -0.025))
    gput(sb, run(sb, M, w, h, 0.05) if r is None else r, gbox(w, d, h, SH.at[key]), M @ M_at(0, -d / 2 - (0.009 if frame else 0), 0))


def skin(P, key, k=1.0):
    P.UV = fit_uv(tri_uv(P, k), SH.at[key]); return P


def counter_(sb, c0, c1, body='wood', top='white', f=6.2, d=0.6, slats=True):
    counter_box(sb, c0, c1, f, f + d, 1.0, body=body, top=top)
    if slats: [bx(sb, body, 0.035, 0.014, 0.80, M_at(u, f - 0.007, FZ + 0.12)) for u in np.arange(c0 + 0.06, c1 - 0.03, 0.10)]


def shelf_wall(sb, wall, s, L, zs, dep, key='white', back=None, h=None, div=1.2, lit=True, lip=None):
    """shelves along a wall: a back panel, uprights, boards at zs, a strip of light under each of the upper ones. Returns its frame"""
    M = WM(sb, wall, s); h = h or zs[-1] + 0.42
    if back: sb.add(back, quad((-L / 2, -0.030, FZ), (L / 2, -0.030, FZ), (L / 2, -0.030, FZ + h), (-L / 2, -0.030, FZ + h)), M, bevel=False)
    n = max(1, round(L / div))
    for k in range(n + 1): bx(sb, key, 0.026, dep, h, M @ M_at(-L / 2 + L * k / n, -dep / 2, FZ))
    for z in zs: bx(sb, key, L, dep, 0.024, M @ M_at(0, -dep / 2, FZ + z - 0.024))
    if lip: [bx(sb, lip, L, 0.012, 0.045, M @ M_at(0, -dep - 0.004, FZ + z - 0.034)) for z in zs]
    bx(sb, key, L + 0.03, dep + 0.02, 0.05, M @ M_at(0, -dep / 2, FZ + h))
    if lit:
        for z in zs[1:]: a, b = M @ Vector((-L / 2 + 0.05, -dep + 0.05, FZ + z - 0.026)), M @ Vector((L / 2 - 0.05, -dep + 0.05, FZ + z - 0.026)); led_strip(sb, a, b, 7.0)
    solid_box(sb, M, -L / 2, L / 2, 0, -dep - 0.02, h, 'shelves'); return M


def rail_tags(sb, r, M, L, z, dep):
    for q in range(int(L / 0.6)): gput(sb, r, gbox(0.58, 0.004, 0.035, SH.at['rail']), M @ M_at(-L / 2 + 0.32 + q * 0.6, -dep - 0.008, FZ + z - 0.036, rx=-8))


def spots_(sb, heads, tgt=1.2, p=95.0):
    """black spotlights on the ceiling: (u, v, aim u, aim v)"""
    for u, v, au, av in heads:
        b = Vector((u, v, CZ - 0.05)); d = (Vector((au, av, tgt)) - b).normalized(); R = d.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); q = b + Vector((0, 0, -0.08)); sb.add('items', p_cyl(0.05, 0.02, 12), M_at(u, v, CZ - 0.02), cell='plastic_black', bevel=False); sb.add('items', p_cyl(0.012, 0.08, 6), M_at(u, v, CZ - 0.09), cell='plastic_black', bevel=False)
        sb.add('items', p_cyl(0.036, 0.13, 12, r2=0.044), Matrix.Translation(q) @ R @ M_at(0, 0, -0.07), cell='plastic_black', bevel=False); sb.add('lamp', p_cyl(0.032, 0.002, 12, top=False), Matrix.Translation(q) @ R @ M_at(0, 0, -0.072), uv='tri', scale=1.0, bevel=False); e = R.to_euler(); sb.light('SPOT', tuple(q + d * 0.08), p, size=0.03, spot=(math.radians(62), 0.6), rot=(e.x, e.y, e.z))


def shop_bags(sb, M, n=4, cell='kraft'):
    for k in range(n): bx(sb, 'items', 0.24, 0.10, 0.30, M @ M_at(0.02 * k, 0.055 * k, 0, rz=3 * (k % 3) - 3), cell); tb(sb, 'items', [(-0.05, -0.05, 0.30), (-0.04, -0.05, 0.38), (0.04, -0.05, 0.38), (0.05, -0.05, 0.30)], 0.003, 'jute', M @ M_at(0.02 * k, 0.055 * k, 0), 4)


# ================================================================ 111: clothes
def clothes_mats():
    n = 111; base(n); sheet(n, SG.clothes_sheet); S.gen_garments(); mdef(n, 'garm', 'garm', '#ffffff', 1.0); mdef(n, 'curtain', 'linen', '#9a6a5a', 1.0, double=True); mdef(n, 'wood', 'oak', '#e2c49c', 0.6)


TOPS = ['tee_white', 'tee_black', 'melange', 'navy', 'breton', 'red', 'olive', 'mustard', 'pink', 'cream_knit']; SHIRTS = ['linen_beige', 'shirt_blue', 'flannel', 'tee_white', 'olive']


def clothes(sb):
    n = 111; W, D = sb.P.W, sb.P.D; sb.view_back = ((1.2, D - 1.0, 1.7), (-0.8, 0.3, 1.0)); rg = np.random.default_rng(n); open_(sb, 0.0, 1.6, awning=['#2a2a2d', '#e9e2d2'], awn_proj=1.1)
    # the windows: a low wooden stage either side, dressed figures on it, a picture behind
    for s_ in (-1, 1):
        bx(sb, 'wood', 2.1, 0.85, 0.14, M_at(s_ * 2.12, 0.72, FZ)); sb.solid_rect(s_ * 2.12 - 1.05, s_ * 2.12 + 1.05, 0.2, 1.15, 0.9, 'window')
    for (u, v, f, t, b, p, fem) in ((-2.72, 0.66, (0.2, -1), 'breton', 'denim_dark', 0, True), (-1.72, 0.78, (0.1, -1), 'olive', 'denim_dark', 1, False), (1.72, 0.76, (-0.2, -1), 'red', 'dress_black', 1, True), (2.74, 0.66, (0.1, -1), 'navy', 'denim_light', 0, False)):
        q = len(sb.solids); S.mannequin(sb, u, v, f, t, b, p, fem); del sb.solids[q:]
    # the left wall: hanging in two rows, shelves of folded things over them
    v0, v1 = 1.55, 5.75; vm = (v0 + v1) / 2; L = v1 - v0; M = WM(sb, 'L', vm); sb.add('wood', quad((-L / 2, -0.006, FZ + 0.08), (L / 2, -0.006, FZ + 0.08), (L / 2, -0.006, FZ + 2.72), (-L / 2, -0.006, FZ + 2.72)), M, bevel=False, grain=0)
    for z, kinds, cells, sd in ((2.02, ['shirt', 'shirt', 'jacket', 'tee', 'tee'], SHIRTS + TOPS[:4], 7), (1.02, ['tee', 'tee', 'trousers', 'trousers', 'shirt'], TOPS, 9)):
        sb.add('chrome', p_tube([(-L / 2, -0.33, FZ + z), (L / 2, -0.33, FZ + z)], 0.013, 8), M, uv='tri', scale=0.5, bevel=False); k = int(L / 0.075); S.hang_row(sb, M @ M_at(0, -0.33, FZ + z), -L / 2 + 0.05, L / 2 - 0.05, [kinds[(q // 6) % 5] for q in range(k)], sd, [cells[(q // 3) % len(cells)] for q in range(k)])
        for x in np.linspace(-L / 2 + 0.03, L / 2 - 0.03, 5): sb.add('chrome', p_tube([(x, 0, FZ + z), (x, -0.33, FZ + z)], 0.011, 6), M, uv='tri', scale=0.5, bevel=False)
    bx(sb, 'wood', L, 0.38, 0.03, M @ M_at(0, -0.19, FZ + 2.22)); led_strip(sb, M @ Vector((-L / 2 + .05, -0.34, FZ + 2.217)), M @ Vector((L / 2 - .05, -0.34, FZ + 2.217)), 14.0)
    for k, x in enumerate(np.linspace(-L / 2 + 0.22, L / 2 - 0.22, 10)): S.folded_stack(sb, M @ M_at(x, -0.18, FZ + 2.25), 4 + k % 3, TOPS, k + 3) if k % 5 != 3 else shop_bags(sb, M @ M_at(x - 0.05, -0.2, FZ + 2.25), 2)
    solid_box(sb, M, -L / 2, L / 2, 0, -0.60, 2.2, 'wall rail')
    # the right wall: oak pigeonholes of folded jeans and shirts, handbags over them, then the mirror
    M = shelf_wall(sb, 'R', 3.0, 2.9, (0.14, 0.52, 0.90, 1.28, 1.66), 0.42, key='wood', back='wood', h=2.04, div=0.72)
    for j, z in enumerate((0.14, 0.52, 0.90, 1.28, 1.66)):
        for k in range(8): S.folded_stack(sb, M @ M_at(-1.27 + 0.363 * k, -0.22, FZ + z), 4 + (k * 3 + j) % 4, ['denim_dark', 'denim_light', 'denim_dark'] if j < 2 else TOPS, j * 31 + k * 7, w=0.29, d=0.32)
    r = run(sb, M @ M_at(0, 0, FZ + 2.09), 2.9, 0.5, 0.4)
    for k in range(6): X = M @ M_at(-1.2 + 0.48 * k, -0.2, FZ + 2.09, rz=rg.normal() * 5); gput(sb, r, gbox(0.30, 0.11, 0.21, SH.at['hb%d' % (k % 4)]), X); tb(sb, 'items', [(-0.10, 0, 0.21), (-0.07, 0, 0.34), (0.07, 0, 0.34), (0.10, 0, 0.21)], 0.007, ('wood_dark', 'plastic_black', 'plastic_red', 'kraft')[k % 4], X, 6)
    M = WM(sb, 'R', 5.1); bx(sb, 'wood', 0.86, 0.04, 2.0, M @ M_at(0, -0.02, FZ + 0.15)); sb.add('mirror', quad((-0.38, -0.042, FZ + 0.2), (0.38, -0.042, FZ + 0.2), (0.38, -0.042, FZ + 2.1), (-0.38, -0.042, FZ + 2.1)), M, uv='tri', bevel=False)
    # the middle: a rail on wheels, a table of jumpers and jeans, a stand of hats
    S.rail_stand(sb, -1.05, 2.3, 4.0, ['dress', 'dress', 'shirt', 'jacket'] * 6, ['dress_black', 'red', 'linen_beige', 'olive', 'navy', 'pink'], 13, z=1.45); S.rail_stand(sb, -1.05, 4.4, 5.6, ['trousers'] * 16, ['denim_dark', 'denim_light', 'linen_beige', 'olive'], 15, z=1.25)
    tu, tv = 0.95, 3.1; bx(sb, 'wood', 0.95, 1.7, 0.05, M_at(tu, tv, FZ + 0.74)); bx(sb, 'wood', 0.85, 1.6, 0.03, M_at(tu, tv, FZ + 0.28)); [bx(sb, 'black', 0.05, 0.05, 0.74, M_at(tu + a, tv + b, FZ)) for a in (-0.42, 0.42) for b in (-0.8, 0.8)]; sb.solid_rect(tu - 0.48, tu + 0.48, tv - 0.86, tv + 0.86, 0.8, 'table')
    for k in range(4):
        for q in (-1, 0, 1): S.folded_stack(sb, M_at(tu + q * 0.30, tv - 0.62 + k * 0.41, FZ + 0.79, rz=rg.normal() * 3), 2 + (k + q * 2) % 4, TOPS, 90 + k * 3 + q, w=0.26, d=0.30)
        S.folded_stack(sb, M_at(tu - 0.2 + 0.4 * (k % 2), tv - 0.4 + 0.8 * (k // 2), FZ + 0.31), 5, ['denim_dark', 'denim_light'], 70 + k, w=0.34, d=0.3)
    pic_(sb, 'two', 0.30, 0.19, M_at(tu, tv - 0.86, FZ + 0.80))
    # the counter, a wall of pictures behind it, the fitting rooms at the back on the left
    counter_(sb, -0.55, 1.75, body='wood', top='marble'); shop_bags(sb, M_at(1.45, 6.44, FZ + 1.0), 3); S.folded_stack(sb, M_at(-0.30, 6.5, FZ + 1.0), 3, TOPS, 5); X = M_at(-0.28, 6.36, FZ + 1.0)
    Mb = WM(sb, 'B', 1.55); [pic_(sb, 'look%d' % k, 0.62, 0.92, Mb @ M_at(-0.85 + 0.85 * k, 0, FZ + 1.25), frame='black') for k in range(3)]; bx(sb, 'wood', 2.7, 0.34, 0.86, Mb @ M_at(0.05, -0.17, FZ)); solid_box(sb, Mb, -1.3, 1.4, 0, -0.34, 0.9, 'back')
    [S.folded_stack(sb, Mb @ M_at(-1.0 + 0.4 * k, -0.17, FZ + 0.86), 2 + k % 3, SHIRTS, 50 + k) for k in range(6)]
    u0, u1, vf = -W / 2, -0.95, 6.55; bw = (u1 - u0) / 2
    for k in (1, 2):
        u = u0 + bw * k; bx(sb, 'wood', 0.04, D - vf, 2.25, M_at(u, (vf + D) / 2, FZ)); sb.walls.append(dict(ring=[[round(c, 3) for c in sb.P.xz(*q)] for q in ((u - 0.03, vf), (u + 0.03, vf), (u + 0.03, D), (u - 0.03, D))], y0=LEV0, h=2.3))
    sb.add('chrome', p_tube([(u0, vf, FZ + 2.18), (u1, vf, FZ + 2.18)], 0.012, 8), uv='tri', scale=0.5, bevel=False)
    for k in range(2):
        ua, cw = u0 + bw * k + 0.05, (bw - 0.08) * (0.92 if k else 0.42); npl = int(cw / 0.05) + 3
        G = p_grid(lambda s, t: (ua + s * cw, vf + 0.035 * math.sin(s * npl * math.pi) * (0.6 + 0.4 * t), FZ + 2.15 - t * 2.05), npl * 3, 3); G.UV = [[(a * cw * 6, b * 7.5) for a, b in f] for f in G.UV]; sb.add('curtain', G, bevel=False)
        cu = u0 + bw * (k + 0.5); Mw = WM(sb, 'B', cu); sb.add('mirror', quad((-0.27, -0.02, FZ + 0.25), (0.27, -0.02, FZ + 0.25), (0.27, -0.02, FZ + 1.95), (-0.27, -0.02, FZ + 1.95)), Mw, uv='tri', bevel=False); bx(sb, 'wood', 0.60, 0.018, 1.76, Mw @ M_at(0, -0.009, FZ + 0.22)); sb.add('items', p_cyl(0.16, 0.05, 16), M_at(cu + 0.22, 7.35, FZ + 0.42), cell='wrap_pink', bevel=False); sb.add('items', p_cyl(0.03, 0.42, 8), M_at(cu + 0.22, 7.35, FZ), cell='chrome', bevel=False); downlight(sb, cu, 7.3, 45.0)
    q = SPEC and WM(sb, 'L', 6.15); pic_(sb, 'size', 0.42, 0.16, q @ M_at(0, 0, FZ + 1.6)); pic_(sb, 'sale', 0.5, 0.31, WM(sb, 'R', 6.05) @ M_at(0, 0, FZ + 1.5))
    M = M_at(2.6, 5.75, FZ); sb.add('chrome', p_cyl(0.2, 0.015, 20), M, uv='tri', scale=0.5); tb(sb, 'items', [(0, 0, 0), (0, 0, 1.75)], 0.014, 'chrome', M)              # (hats)
    for k in range(9): a = k * 2.2; z = 0.65 + 0.12 * k; tb(sb, 'items', [(0, 0, z), (0.17 * math.cos(a), 0.17 * math.sin(a), z + 0.05)], 0.005, 'chrome', M, 4); X = M @ M_at(0.2 * math.cos(a), 0.2 * math.sin(a), z + 0.05, rx=12 * math.sin(a), ry=-12 * math.cos(a)); sb.add('items', p_lathe([(0.17, 0), (0.17, 0.006), (0.09, 0.012), (0.08, 0.09), (0.05, 0.105), (0, 0.105)], 14), X, cell=('basket', 'plastic_black', 'jute')[k % 3], bevel=False)
    sb.solid_disc(2.6, 5.75, 0.3, 1.75, 'hats')
    spots_(sb, [(-1.6, v, -2.9, v) for v in (2.0, 3.3, 4.6, 5.6)] + [(1.7, v, 3.0, v) for v in (2.0, 3.1, 4.2, 5.2)] + [(u, 1.5, u * 1.05, 0.7) for u in (-2.2, 2.2)] + [(0.95, 1.9, 0.95, 3.0), (0.5, 5.4, 0.6, 6.4)]); [downlight(sb, 0.0, v, 60.0) for v in (1.4, 3.4, 5.4)]
    sb.spot(-1.95, 3.0, -1, 0, 'browse'); sb.spot(-0.25, 4.6, -1, 0, 'browse'); sb.spot(2.1, 3.0, 1, 0, 'browse'); sb.spot(0.95, 4.3, 0, -1, 'browse')
    r_out = M_at(-2.0, -1.12, 0.0); [tb(sb, 'items_out', P, 0.014, 'chrome', r_out, 8) for P in ([(-0.55, 0, 0.06), (-0.55, 0, 1.4), (0.55, 0, 1.4), (0.55, 0, 0.06)], [(-0.55, -0.24, 0.05), (-0.55, 0.24, 0.05)], [(0.55, -0.24, 0.05), (0.55, 0.24, 0.05)])]; aframe(sb, 1.75, -1.15, [('סוף עונה', 0.34), 'הכול בחצי', 'מחיר!'], rz=-8, bg='#f4f1e8', fg='#c81d25')
    mdef(n, 'garm_out', 'garm', '#ffffff', 1.0, lm=False); A = sb.acc; mark = {k: (len(v[0]) if isinstance(v, (tuple, list)) else None) for k, v in A.items()}
    hang_out(sb, r_out @ M_at(0, 0, 1.4), -0.5, 0.5, ['tee', 'shirt'] * 6, 21, TOPS); sb.solid_rect(-2.6, -1.4, -1.4, -0.86, 1.45, 'rail')


def hang_out(sb, M, x0, x1, kinds, seed, cells):
    """hang_row for a rail on the sidewalk: its garments and hangers lit by the game"""
    add = sb.add; sb.add = lambda mat, *a, **k: add(mat + '_out' if mat in ('garm', 'items') else mat, *a, **k); S.hang_row(sb, M, x0, x1, kinds, seed, cells); sb.add = add


# ================================================================ 112: shoes
def shoe_mats():
    n = 112; base(n); sheet(n, SG.shoe_sheet); mdef(n, 'leather', 'leather', '#7a4a34', 0.8); mdef(n, 'wood', 'oak', '#d6b083', 0.6); mdef(n, 'panel', 'laminate', '#6a4a34', 0.5)


def shoe(i):
    """a shoe, 28 cm long, its toe to the left, its design drawn on its sides"""
    k = SG.SHOE[i][3]; u0, v0, u1, v1 = SH.at['sh%d' % i]; H = 0.23 if k == 3 else 0.125; L = 0.285; hl = 0.075 if k == 2 else 0
    top = {0: [(0, .035), (.12, .058), (.35, .075), (.55, .105), (.62, .115), (.80, .100), (.94, .118), (1, .105)], 1: [(0, .030), (.12, .050), (.35, .068), (.52, .092), (.62, .086), (.80, .076), (.94, .096), (1, .085)], 2: [(0, .022), (.12, .036), (.28, .048), (.38, .046), (.60, .052), (.80, .070), (.94, .088), (1, .080)], 3: [(0, .040), (.12, .066), (.35, .092), (.50, .130), (.56, .225), (.80, .228), (.95, .228), (1, .215)]}[k]
    wd = [(0, .018), (.10, .036), (.32, .048), (.55, .038), (.75, .034), (.92, .034), (1, .022)]; f = lambda T, x: float(np.interp(x, [q[0] for q in T], [q[1] for q in T])); bot = lambda x: hl * max(0.0, (x - 0.32) / 0.68) ** 1.3
    xs = [0, .05, .16, .34, .52, .60, .80, .94, 1]; ts = (0, 0.28, 0.62, 0.86, 1.0); V, F, U = [], [], []
    for x in xs:
        z0, z1, w = bot(x), bot(x) + f(top, x), f(wd, x)
        ring = [(-w * (1.06, 1.0, 0.92, 0.66, 0.0)[j] if j < 4 else 0.0, z0 + (z1 - z0) * t) for j, t in enumerate(ts)]; ring = ring + [(-a, b) for a, b in ring[:4][::-1]]; V += [((x - 0.5) * L, a, b) for a, b in ring]
    m = 9; uv = lambda q: (u0 + (u1 - u0) * (V[q][0] / L + 0.5), v0 + (v1 - v0) * min(1, (V[q][2] - bot(V[q][0] / L + 0.5)) / H))
    for a in range(len(xs) - 1):
        for b in range(m - 1): q = (a * m + b, a * m + b + 1, (a + 1) * m + b + 1, (a + 1) * m + b); F.append(q[::-1]); U.append([uv(i_) for i_ in q[::-1]])
    for e in (0, len(xs) - 1): q = tuple(e * m + b for b in range(m)); q = q if e == 0 else q[::-1]; F.append(q); U.append([uv(i_) for i_ in q])
    return Part(V, F, [True] * len(F), U), k, (0.105 if k == 0 else 0.080 if k == 1 else 0.058 if k == 2 else 0.2285), hl


def put_shoe(sb, r, M, i, pair=False):
    P, k, zo, hl = shoe(i)
    for q in ((0,) if not pair else (-1, 1)):
        X = M @ M_at(0.02 * q, 0.058 * q, 0, rz=q * 2); gput(sb, r, P, X)
        if k == 2: sb.add('items', p_cyl(0.0045, 0.074, 6, r2=0.011), X @ M_at(0.128, 0, 0), cell='plastic_black', bevel=False)
        o = p_ell(0.052 if k != 2 else 0.075, 0.021 if k != 3 else 0.030, 0.0035, 10, 3); sb.add('items', o, X @ M_at(0.075 if k != 2 else 0.055, 0, zo + hl * (0.42 if k == 2 else 0), ry=-6 if k == 2 else 0), cell='plastic_black' if k != 1 else 'wood_dark', bevel=False)


def shoes(sb):
    n = 112; W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(n); open_(sb, 1.9, 1.5, awning=['#8a5a3a', '#efe3cc'], awn_proj=1.15)
    # the window: steps of boxes with shoes on them, a picture hung behind
    r = run(sb, M_at(-1.0, 1.0, FZ), 4.2, 1.0, 0.9)
    for j, (v, z) in enumerate(((0.42, 0.16), (0.66, 0.34), (0.90, 0.52))):
        bx(sb, 'wood', 4.0, 0.25, z, M_at(-1.05, v, FZ))
        for k in range(12): put_shoe(sb, r, M_at(-2.88 + 0.335 * k, v, FZ + z, rz=(k % 3 - 1) * 9 + rg.normal() * 5), (k * 5 + j * 4) % 14, pair=(k + j) % 4 == 0); pic_(sb, 'bx1', 0.05, 0.028, M_at(-2.72 + 0.335 * k, v - 0.10, FZ + z), 0.004, r) if k % 2 else None
    for j, z in enumerate((0.98, 1.30, 1.62, 1.94)):      # (glass shelves full of shoes up to the top, as in the old shops of Allenby and Dizengoff)
        sb.add('case', p_box(2.05, 0.26, 0.010), M_at(-2.05, 0.46, FZ + z - 0.010), uv='tri', scale=1.0, bevel=False); [tb(sb, 'items', [(x, 0.46, FZ + z - 0.01), (x, 0.46, FZ + z + 0.32)], 0.006, 'chrome', None, 5) for x in (-3.05, -2.05, -1.05)]
        [put_shoe(sb, r, M_at(-2.92 + 0.215 * k, 0.46, FZ + z, rz=-58 + rg.normal() * 6), (k * 3 + j * 5) % 14) for k in range(9)]
    sb.solid_rect(-3.1, 0.98, 0.2, 1.06, 0.6, 'window')
    for x, k in ((0.05, 'ad1'),): X = M_at(x, 1.12, FZ + 1.35); pic_(sb, k, 1.5, 0.87, X, frame='white'); [tb(sb, 'items', [(q, 0, 0.87), (q, 0, CZ - FZ - 1.35)], 0.002, 'chrome', X, 4) for q in (-0.7, 0.7)]
    # both walls: sloping shelves of single shoes over cupboards of boxes
    for wall, s, L, sd in (('L', 3.75, 4.5, 1), ('R', 3.7, 4.3, 2)):
        zs = (0.98, 1.26, 1.54, 1.82, 2.10); M = shelf_wall(sb, wall, s, L, zs, 0.30, key='wood', back='panel', h=2.42, div=1.1, lip=None); r = run(sb, M @ M_at(0, 0, FZ + 0.9), L, 1.6, 0.34); r2 = run(sb, M @ M_at(0, 0, FZ), L, 0.9, 0.36)
        for j, z in enumerate(zs):
            for k in range(int(L / 0.245)):
                if rg.random() > 0.05: put_shoe(sb, r, M @ M_at(-L / 2 + 0.17 + 0.245 * k, -0.15, FZ + z, rz=-52 + rg.normal() * 4), ((k // 2) * 3 + j * 5 + sd) % 14)
                if k % 2 == 0: bx(sb, 'items', 0.05, 0.003, 0.032, M @ M_at(-L / 2 + 0.2 + 0.245 * k, -0.303, FZ + z - 0.03), 'tagw')
        for k in range(int(L / 0.345)):
            for j in range(7): c = int(rg.integers(0, 8)); gput(sb, r2, gbox(0.32, 0.30, 0.115, SH.at['bx%d' % c]), M @ M_at(-L / 2 + 0.185 + k * 0.345, -0.16 + rg.normal() * 0.006, FZ + 0.02 + j * 0.118, rz=rg.normal() * 1.0))
    # the benches to try on, their mirrors, a table of trainers, socks on a stand
    for v in (2.75, 4.55): bx(sb, 'black', 0.42, 1.2, 0.05, M_at(-1.0, v, FZ + 0.10)); bx(sb, 'wood', 0.5, 1.3, 0.22, M_at(-1.0, v, FZ + 0.15)); sb.add('leather', S.p_rbox(0.54, 1.34, 0.12, 0.04, 2), M_at(-1.0, v, FZ + 0.37), bevel=False); sb.solid_rect(-1.27, -0.73, v - 0.67, v + 0.67, 0.5, 'bench'); sb.spot(-0.98, v - 0.25, 1, 0, 'seat')
    r = run(sb, M_at(-0.98, 3.0, FZ + 0.49), 0.5, 0.3, 0.6); [put_shoe(sb, r, M_at(-1.0, 2.95, FZ + 0.49, rz=70), 3, True)]; gput(sb, r, gbox(0.32, 0.20, 0.115, SH.at['bx4']), M_at(-1.0, 3.22, FZ + 0.49, rz=80)); r = run(sb, M_at(-0.3, 4.6, FZ), 0.6, 0.3, 0.6); put_shoe(sb, r, M_at(-0.45, 4.35, FZ, rz=12), 0, True)
    for v in (3.65,): X = M_at(-1.0, v, FZ, rz=0); bx(sb, 'wood', 0.44, 0.10, 0.46, X @ M_at(0, 0, 0, rx=0)); [sb.add('mirror', quad((-0.19, y, 0.04), (0.19, y, 0.04), (0.19, y * 0.8, 0.43), (-0.19, y * 0.8, 0.43)) if y < 0 else quad((0.19, y, 0.04), (-0.19, y, 0.04), (-0.19, y * 0.8, 0.43), (0.19, y * 0.8, 0.43)), X, uv='tri', bevel=False) for y in (-0.055, 0.055)]; sb.solid_rect(-1.24, -0.76, v - 0.08, v + 0.08, 0.5, 'mirror')
    tu, tv = 0.95, 3.6; r = run(sb, M_at(tu, tv + 0.5, FZ + 0.4), 0.9, 0.7, 1.4)
    for h, a, b in ((0.42, 0.95, 1.8), (0.66, 0.60, 1.2), (0.90, 0.32, 0.65)): bx(sb, 'white', a, b, h, M_at(tu, tv, FZ))
    for k in range(5): [put_shoe(sb, r, M_at(tu + s_ * 0.38, tv - 0.76 + 0.38 * k, FZ + 0.42, rz=90 * s_ + rg.normal() * 8), (k * 3 + (s_ > 0) * 5) % 14) for s_ in (-1, 1)]
    for k in range(3): [put_shoe(sb, r, M_at(tu + s_ * 0.22, tv - 0.42 + 0.42 * k, FZ + 0.66, rz=90 * s_ + 12), (12, 13, 2, 0, 3, 1)[k * 2 + (s_ > 0)]) for s_ in (-1, 1)]
    put_shoe(sb, r, M_at(tu, tv, FZ + 0.90, rz=20), 2, True); sb.solid_rect(tu - 0.5, tu + 0.5, tv - 0.92, tv + 0.92, 0.95, 'table')
    X = M_at(-2.55, 6.62, FZ); tb(sb, 'items', [(0, 0, 0), (0, 0, 1.6)], 0.016, 'chrome', X); sb.add('items', p_cyl(0.22, 0.02, 16), X, cell='plastic_black', bevel=False)
    for j in range(4):
        for k in range(8): a = k * 0.785; Y = X @ M_at(0, 0, 0.42 + j * 0.31, rz=math.degrees(a)); tb(sb, 'items', [(0, 0, 0.24), (0, -0.20, 0.25)], 0.003, 'chrome', Y, 4); [bx(sb, 'items', 0.07, 0.016, 0.20, Y @ M_at(0, -0.10 - 0.035 * q, 0.03), ('petal_blue', 'plastic_white', 'plastic_black', 'petal_red', 'plastic_grey', 'mint')[(k + j) % 6]) for q in range(3)]
    sb.solid_disc(-2.55, 6.62, 0.3, 1.6, 'socks')
    # the counter; boxes to the ceiling behind it, a ladder on them, polish and laces on the counter
    counter_(sb, -1.45, 1.35, body='wood', top='white'); Mb = WM(sb, 'B', 0.35); L = 4.4; r = run(sb, Mb @ M_at(0, 0, FZ), L, 2.8, 0.36)
    for z in (0.02, 0.62, 1.22, 1.82, 2.42): bx(sb, 'wood', L, 0.36, 0.025, Mb @ M_at(0, -0.18, FZ + z - 0.012))
    for k in range(5): bx(sb, 'wood', 0.025, 0.36, 2.85, Mb @ M_at(-L / 2 + L * k / 4, -0.18, FZ))
    for j, z in enumerate((0.035, 0.635, 1.235, 1.835, 2.435)):
        for k in range(12):
            for q in range(int(rg.integers(3, 5)) if j < 4 else 2): gput(sb, r, gbox(0.32, 0.30, 0.115, SH.at['bx%d' % rg.integers(0, 8)]), Mb @ M_at(-L / 2 + 0.2 + k * 0.363, -0.17, FZ + z + q * 0.118, rz=rg.normal() * 1.2))
    solid_box(sb, Mb, -L / 2, L / 2, 0, -0.38, 2.8, 'boxes'); X = Mb @ M_at(1.55, -0.62, FZ); [tb(sb, 'items', [(s_ * 0.2, -0.10, 0), (s_ * 0.18, 0.22, 2.3)], 0.016, 'alu', X) for s_ in (-1, 1)]; [tb(sb, 'items', [(-0.195, -0.10 + 0.0417 * k, 0.3 * k), (0.195, -0.10 + 0.0417 * k, 0.3 * k)], 0.012, 'alu', X) for k in range(1, 8)]
    for k in range(9): sb.add('items', p_cyl(0.034, 0.024, 14), M_at(-1.2 + 0.075 * (k % 5), 6.33 + 0.08 * (k // 5), FZ + 1.0), cell=('can5', 'choc', 'can2', 'tool_red')[k % 4], bevel=False)
    for k in range(5): bx(sb, 'items', 0.05, 0.03, 0.12, M_at(-1.25 + 0.07 * k, 6.62, FZ + 1.0), ('plastic_black', 'wood_dark', 'plastic_white', 'plastic_red', 'crate_blue')[k])
    pic_(sb, 'sale', 0.34, 0.21, M_at(1.12, 6.30, FZ + 1.0)); pic_(sb, 'ruler', 0.12, 0.36, M_at(-0.35, 6.19, FZ + 0.4)); M = WM(sb, 'R', 6.35); bx(sb, 'wood', 0.60, 0.04, 1.75, M @ M_at(0, -0.02, FZ + 0.2)); sb.add('mirror', quad((-0.26, -0.042, FZ + 0.24), (0.26, -0.042, FZ + 0.24), (0.26, -0.042, FZ + 1.9), (-0.26, -0.042, FZ + 1.9)), M, uv='tri', bevel=False)
    spots_(sb, [(-1.7, v, -3.0, v) for v in (2.0, 3.2, 4.4, 5.6)] + [(1.7, v, 3.0, v) for v in (2.2, 3.4, 4.6)] + [(u, 1.5, u, 0.6) for u in (-2.4, -0.9, 0.4)] + [(0.0, 3.2, 0.9, 3.6), (0.0, 5.4, 0.0, 6.4)]); [downlight(sb, 0.0, v, 60.0) for v in (1.6, 3.8, 5.6)]
    sb.spot(-2.2, 3.7, -1, 0, 'browse'); sb.spot(2.15, 2.9, 1, 0, 'browse'); sb.spot(2.15, 4.6, 1, 0, 'browse'); sb.spot(0.1, 3.6, 1, 0, 'browse')
    bx(sb, 'wood_out', 2.3, 0.26, 0.05, M_at(0.0, -0.18, 0.22)); [bx(sb, 'wood_out', 0.05, 0.22, 0.22, M_at(x, -0.18, 0.0)) for x in (-1.1, 0.0, 1.1)]; sb.solid_rect(-1.15, 1.12, -0.32, -0.05, 0.4, 'bench of shoes')
    [gput(sb, None, shoe((k * 5 + 2) % 14)[0], M_at(-1.02 + 0.185 * k, -0.18, 0.27, rz=-62 + rg.normal() * 7)) for k in range(12)]
    # outside: a table of bargains in boxes
    for x in (-0.62, 0.62): [bx(sb, 'wood_out', 0.05, 0.05, 0.70, M_at(-1.7 + x, -1.12 + y, 0)) for y in (-0.22, 0.22)]
    bx(sb, 'wood_out', 1.4, 0.56, 0.03, M_at(-1.7, -1.12, 0.70))
    for k in range(4): X = M_at(-2.2 + 0.335 * k, -1.12, 0.73, rz=90 + rg.normal() * 3); gput(sb, None, gbox(0.44, 0.31, 0.10, SH.at['bx%d' % (k * 2 % 8)]), X); [gput(sb, None, shoe((k * 3 + q) % 7)[0], X @ M_at(-0.10 + 0.2 * (q % 2), -0.07 + 0.13 * (q // 2), 0.10, rx=rg.normal() * 14, rz=rg.normal() * 20)) for q in range(4)]
    jc.card(sb, M_at(-1.7, -1.42, 0), 0, 0, 0.50, '49.90', '#ffe14a', w=0.4, h=0.2, out=True, sub='כל זוג'); sb.solid_rect(-2.42, -0.98, -1.42, -0.84, 0.8, 'bargains')


# ================================================================ 113: a pharmacy
def pharm_mats():
    n = 113; base(n); sheet(n, SG.pharm_sheet); mdef(n, 'green', None, '#2a9a5a', rough=0.4); mdef(n, 'wood', 'oak', '#e8d4b4', 0.6); mdef(n, 'cross_out', None, '#2fe07a', lit='#2fe07a', lm=False); mdef(n, 'screen', None, '#dff2ff', lit='#cfe8ff')


MEDS = [('box', 'm%d' % i, *s) for i, s in enumerate([(.11, .07, .05), (.07, .15, .06), (.06, .11, .06), (.07, .12, .07), (.07, .12, .07), (.08, .13, .08), (.07, .14, .07), (.09, .06, .06), (.10, .06, .04), (.05, .13, .05), (.07, .11, .07), (.11, .07, .03), (.09, .09, .05), (.14, .05, .05), (.06, .16, .05), (.08, .17, .08)])]
CAREG = [('pump', 'c0', .07, .19, .07), ('bot', 'c1', .07, .22, .07), ('bot', 'c2', .07, .22, .07), ('bot', 'c3', .06, .18, .06), ('pump', 'c4', .06, .19, .06), ('pump', 'c5', .08, .23, .08), ('can', 'c6', .05, .16, .05), ('box', 'c7', .19, .05, .05), ('bot', 'c8', .08, .20, .07), ('can', 'c9', .07, .06, .07), ('can', 'c12', .12, .16, .12), ('box', 'c13', .06, .12, .06), ('can', 'c14', .03, .08, .03), ('can', 'c15', .09, .07, .09)]


def pharmacy(sb):
    n = 113; W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(n); open_(sb, 0.0, 1.7, font=F_SIGN, extra_text=None)
    zs = (0.12, 0.46, 0.80, 1.12, 1.44, 1.76)
    for wall, s, heads, sets in (('L', 3.55, (2, 3, 0), [CAREG[:4], CAREG[4:8], CAREG[2:7], CAREG[8:14]]), ('R', 3.55, (1, 4, 5), [CAREG[10:12] + MEDS[1:2], MEDS[2:8], MEDS[8:16], CAREG[3:5] + MEDS[14:15]])):
        L = 4.5; M = shelf_wall(sb, wall, s, L, zs, 0.36, key='white', back='white', h=2.14, div=1.5)
        for b in range(3):
            x = -1.5 + 1.5 * b; r = run(sb, M @ M_at(x, 0, FZ), 1.5, 2.2, 0.38)
            for k, z in enumerate(zs): fill(sb, r, M, x - 0.72, x + 0.72, FZ + z, 0.33, 0.32, sets[(b + (k // 2)) % 4] if k else (([('box', 'c10', .26, .28, .16), ('box', 'c11', .20, .10, .10)]) if heads[b] == 1 else sets[(b + 1) % 4]), rg, rows=2, face=(2, 5)); rail_tags(sb, r, M @ M_at(x, 0, 0), 1.4, z, 0.36)
            bx(sb, 'white', 1.48, 0.10, 0.30, M @ M_at(x, -0.31, FZ + 2.19)); gput(sb, r, gbox(1.42, 0.006, 0.21, SH.at['hd%d' % heads[b]]), M @ M_at(x, -0.364, FZ + 2.235))
    # low shelves in the middle, the ends full of sun cream and toothbrushes
    for u in (-0.95, 0.95):
        L = 2.5; bx(sb, 'white', 0.05, L, 1.32, M_at(u, 3.55, FZ)); bx(sb, 'green', 0.10, L + 0.04, 0.03, M_at(u, 3.55, FZ + 1.32))
        for s_, rz in ((-1, -90), (1, 90)):
            M = M_at(u + s_ * 0.02, 3.55, 0, rz=rz); r = run(sb, M @ M_at(0, 0, FZ), L, 1.35, 0.3); bx(sb, 'white', L, 0.30, 0.12, M @ M_at(0, -0.15, FZ))
            for k, z in enumerate((0.12, 0.44, 0.74, 1.04)): bx(sb, 'white', L, 0.29, 0.016, M @ M_at(0, -0.145, FZ + z - 0.016)); fill(sb, r, M, -L / 2 + 0.01, L / 2 - 0.01, FZ + z, 0.28, 0.28, (CAREG[4:9], MEDS[2:9], CAREG[:4], MEDS[8:14])[(k + (s_ > 0) + (u > 0) * 2) % 4], rg, rows=2); rail_tags(sb, r, M, L, z, 0.29)
        sb.solid_rect(u - 0.33, u + 0.33, 2.28, 4.82, 1.35, 'gondola')
        r = run(sb, M_at(u, 2.27, FZ), 0.66, 1.4, 0.24); [(bx(sb, 'white', 0.62, 0.22, 0.016, M_at(u, 2.16, FZ + z - 0.016)), fill(sb, r, M_at(u, 2.27, 0), -0.3, 0.3, FZ + z, 0.21, 0.28, CAREG[3:5] if u < 0 else [CAREG[7], CAREG[8]], rg, rows=1, gap=0.02)) for z in (0.14, 0.46, 0.78, 1.08)]
    # the counter: white with a green band and a cross, a low wall of glass on it; behind it drawers, then medicines to the ceiling
    c0, c1 = -2.05, 1.95; counter_(sb, c0, c1, body='white', top='wood', slats=False); bx(sb, 'green', c1 - c0 + 0.005, 0.01, 0.10, M_at((c0 + c1) / 2, 6.196, FZ + 0.72))
    for w, h, z in ((0.36, 0.12, 0), (0.12, 0.12, 0.12), (0.12, 0.12, -0.12)): bx(sb, 'green', w, 0.02, h, M_at(-0.05, 6.19, FZ + 0.34 + z))
    for u in (-1.35, 1.05): sb.add('case', p_box(0.75, 0.01, 0.34), M_at(u, 6.26, FZ + 1.0), uv='tri', scale=1.0, bevel=False); r = run(sb, M_at(u, 6.5, FZ + 1.0), 0.8, 0.3, 0.3); fill(sb, r, M_at(u, 6.52, 0), -0.36, 0.36, FZ + 1.0, 0.24, 0.3, [MEDS[8], MEDS[9], CAREG[9], CAREG[12]], rg, rows=2, gap=0.12)
    Mb = WM(sb, 'B', 0); L = 5.2; bx(sb, 'white', L, 0.42, 0.92, Mb @ M_at(0, -0.21, FZ)); r = run(sb, Mb @ M_at(0, 0, FZ), L, 0.94, 0.44); r2 = run(sb, Mb @ M_at(0, 0, FZ + 0.94), L, 1.9, 0.3)
    for j in range(5): [gput(sb, r, gbox(0.262, 0.012, 0.16, SH.at['drawer']), Mb @ M_at(-L / 2 + 0.145 + 0.273 * k, -0.427, FZ + 0.03 + 0.175 * j)) for k in range(19)]
    for z in (1.10, 1.38, 1.66, 1.94, 2.22, 2.50): bx(sb, 'white', L, 0.28, 0.016, Mb @ M_at(0, -0.14, FZ + z - 0.016)); fill(sb, r2, Mb, -L / 2 + 0.02, L / 2 - 0.02, FZ + z, 0.27, 0.27, MEDS, rg, rows=1, gap=0.05, face=(3, 6))
    for k in range(6): bx(sb, 'white', 0.024, 0.28, 1.95, Mb @ M_at(-L / 2 + L * k / 5, -0.14, FZ + 0.92))
    solid_box(sb, Mb, -L / 2, L / 2, 0, -0.44, 2.6, 'drawers')
    # the number on a screen over the counter, the blood pressure corner, scales by the door, a stand of sun cream
    X = M_at(-1.2, 6.35, CZ - 0.62); bx(sb, 'items', 0.78, 0.05, 0.54, X, 'plastic_black'); q = quad((-0.36, -0.027, 0.02), (0.36, -0.027, 0.02), (0.36, -0.027, 0.52), (-0.36, -0.027, 0.52)); pic_(sb, 'queue', 0.72, 0.50, X @ M_at(0, -0.026, 0.02), 0.004); [tb(sb, 'items', [(q, 0, 0.54), (q, 0, 0.62)], 0.012, 'plastic_black', X) for q in (-0.2, 0.2)]
    M = WM(sb, 'L', 6.35); pic_(sb, 'bp', 0.42, 0.60, M @ M_at(0, 0, FZ + 1.35), frame='white'); M = WM(sb, 'R', 6.35); pic_(sb, 'sun', 0.42, 0.60, M @ M_at(0, 0, FZ + 1.35), frame='white')
    X = M_at(-2.75, 1.0, FZ); sb.add('white', S.p_rbox(0.40, 0.46, 0.08, 0.02, 2), X, bevel=False); sb.add('items', p_cyl(0.14, 0.006, 20), X @ M_at(0, -0.02, 0.08), cell='rubber', bevel=False); bx(sb, 'white', 0.10, 0.06, 1.35, X @ M_at(0, 0.18, 0.06)); sb.add('items', S.p_rbox(0.26, 0.06, 0.22, 0.02, 2), X @ M_at(0, 0.15, 1.35, rx=-14), cell='plastic_white', bevel=False); sb.add('screen', quad((-0.08, -0.034, 0.06), (0.08, -0.034, 0.06), (0.08, -0.034, 0.16), (-0.08, -0.034, 0.16)), X @ M_at(0, 0.15, 1.35, rx=-14), bevel=False); sb.solid_rect(-2.97, -2.53, 0.75, 1.25, 1.5, 'scales')
    X = M_at(2.2, 0.62, FZ); r = run(sb, X @ M_at(0, 0.18, 0), 1.4, 1.6, 0.4)                         # (the window: steps of creams, a board)
    for j, (y, z) in enumerate(((-0.14, 0.45), (0.06, 0.70), (0.24, 0.95))): bx(sb, 'white', 1.6, 0.20, z, X @ M_at(0, y, 0)); fill(sb, r, X @ M_at(0, y + 0.09, 0), -0.75, 0.75, z, 0.18, 0.3, (CAREG[3:5], [CAREG[0], CAREG[5]], CAREG[1:3])[j], rg, rows=1, gap=0.0, face=(4, 7))
    sb.solid_rect(1.4, 3.0, 0.35, 0.98, 1.0, 'window'); X = M_at(-1.85, 0.75, FZ); r = run(sb, X, 1.2, 1.2, 0.4); [gput(sb, r, goods_part('box', 'c10', .30, .32, .20), X @ M_at(-0.42 + 0.32 * k + 0.16 * j, 0, 0.02 + 0.325 * j, rz=rg.normal() * 3)) for j in range(3) for k in range(3 - j)]; sb.solid_rect(-2.45, -1.25, 0.55, 0.95, 1.0, 'nappies')
    for u in (-2.0, 0.0, 2.0):
        for v in (1.6, 3.5, 5.4): bx(sb, 'white', 0.62, 0.62, 0.02, M_at(u, v, CZ - 0.02)); sb.add('lamp', quad((-0.28, 0.28, -0.022), (0.28, 0.28, -0.022), (0.28, -0.28, -0.022), (-0.28, -0.28, -0.022)), M_at(u, v, CZ), bevel=False); sb.light('AREA', (u, v, CZ - 0.04), 62.0, size=0.55, size_y=0.55, temp=5000, shape='RECTANGLE')
    downlight(sb, -1.2, 7.2, 60.0); downlight(sb, 1.2, 7.2, 60.0)
    sb.spot(-2.2, 3.4, -1, 0, 'browse'); sb.spot(2.2, 2.6, 1, 0, 'browse'); sb.spot(2.2, 4.4, 1, 0, 'browse'); sb.spot(0.0, 3.4, -1, 0, 'browse')
    for x, k in ((-2.75, 'sun'), (2.75, 'bp')): pic_(sb, k, 0.62, 0.88, M_at(x, V0 + 0.10, FZ + 1.25, rz=0), 0.006)      # (posters on the glass)
    # outside: the green cross on its arm, both ways, lit; a bench; a rack of sandals
    x = -W / 2 - 0.02; bx(sb, 'black_out', 0.05, 0.74, 0.05, M_at(x, -0.40, 3.05 - 0.14))
    for (a, b) in ((0.60, 0.20), (0.20, 0.60)): bx(sb, 'black_out', 0.10, a, b, M_at(x, -0.62, 2.78 - b / 2 + 0.02)); [sb.add('cross_out', p_box(0.004, a - 0.05, b - 0.05), M_at(x + s_ * 0.052, -0.62, 2.78 - b / 2 + 0.045), uv='tri', scale=1.0, bevel=False) for s_ in (-1, 1)]
    N.wood_bench(sb, 2.1, -0.62, 1.3); aframe(sb, -2.35, -1.18, [('בדיקת לחץ', 0.26), ('דם חינם', 0.30), 'היכנסו!'], rz=8, bg='#f4f8f5', fg='#1f8a4a')


# ================================================================ 114: a cafe
def cafe_mats():
    n = 114; base(n); sheet(n, SG.cafe_sheet); S.croissant_part(); S.menu_texture(); S.gen_screens()
    for k, t, c, z in (('oakdark', 'oak', '#8a6446', 0.8), ('oak', 'oak', '#e8cfae', 0.8), ('tiles', 'subway', '#2f5f50', 1.0), ('velvet', 'velvet', '#b8643a', 1.0), ('leather', 'leather', '#c89468', 0.8), ('metal', 'metal', '#ffffff', 0.6), ('croissant', 'croissant', '#ffffff', 1.0), ('slats', 'oak', '#d8b488', 0.8)): mdef(n, k, t, c, z)
    mdef(n, 'screen', 'screens', '#ffffff', lit='tex')


def bistro(sb, u, v, face, key='items_out', cell='wood_dark'):
    """a folding bistro chair: a steel frame, slats of wood"""
    M = M_at(u, v, FZ if v > -0.95 else 0.0, rz=math.degrees(math.atan2(face[0], -face[1])))
    for x in (-0.19, 0.19): tb(sb, key, [(x, -0.19, 0), (x, 0.16, 0.45), (x, 0.21, 0.88)], 0.010, 'plastic_black', M, 6); tb(sb, key, [(x, 0.20, 0), (x, -0.17, 0.45)], 0.010, 'plastic_black', M, 6)
    for k in range(5): bx(sb, key, 0.40, 0.062, 0.014, M @ M_at(0, -0.16 + 0.075 * k, 0.45), cell)
    for k in range(3): bx(sb, key, 0.40, 0.014, 0.06, M @ M_at(0, 0.175 + 0.012 * k, 0.62 + 0.085 * k, rx=-6), cell)


def cafe(sb):
    n = 114; W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(n); CR = S.croissant_part(); open_(sb, 0.55, 1.6, awning=['#20352c', '#e9e2cf'], awn_proj=1.5)
    # the counter along the left, the cakes at its front end, the machine, the grinders; cups and jars on the wall behind
    u0, u1, v0, v1 = -1.62, -1.02, 2.2, 7.2; S.counter(sb, u0, u1, v0, v1); S.vitrine(sb, u0, u1 + 0.02, v0 + 0.02, v0 + 1.42, FZ + 1.02, CR); Mm = M_at(-1.34, 4.45, FZ + 1.02, rz=-90); S.espresso_machine(sb, Mm)
    for k in range(6):
        for j in range(2): p = Mm @ Vector((-0.27 + k * 0.108, -0.06 + j * 0.14, 0.427)); cup(sb, p.x, p.y, p.z, saucer=False, upside=True)
    for v in (5.15, 5.42): S.grinder(sb, M_at(-1.36, v, FZ + 1.02, rz=-90))
    for v, h in ((5.72, 10), (5.83, 8), (5.94, 9)): takeaway_stack(sb, -1.45, v, FZ + 1.02, h)
    r = run(sb, M_at(-1.12, 5.6, FZ + 1.02, rz=90), 0.7, 0.3, 0.2); [gput(sb, r, goods_part('bag', 'bag%d' % k, .11, .19, .06), M_at(-1.13, 5.30 + 0.14 * k, FZ + 1.02, rz=90)) for k in range(4)]
    for k in range(3): cup(sb, -1.16, 3.72 + 0.17 * k, FZ + 1.02)
    S.back_bar(sb, 2.2, 7.2); Mw = WM(sb, 'L', 4.5); pic_(sb, 'menu', 1.55, 1.10, Mw @ M_at(0.9, -0.03, FZ + 1.98 - 0.02 + 0.02), frame='oakdark'); [S.pic if False else pic_(sb, 'pic%d' % k, 0.42, 0.55, Mw @ M_at(-0.55 - 0.55 * k, 0, FZ + 2.12), frame='black') for k in range(3)]
    # tables: a banquette on the right with three tables, a long table with stools in the window, two at the back
    S.booth(sb, 1.75, 6.95, seat='leather')
    for k, v in enumerate((2.45, 3.75, 5.05, 6.35)):
        tu = W / 2 - 1.0; S.pedestal_table(sb, tu, v, 0.62, 0.62); chair(sb, tu - 0.62, v, (1, 0)); sb.spot(W / 2 - 0.32, v, -1, 0, 'seat'); pendant(sb, tu + 0.05, v, 1.6, 'brass' if k % 2 else 'black', 42.0); cup(sb, tu - 0.12, v - 0.1, FZ + 0.75)
        if k % 2: S.pastry(sb, 'croissant', tu + 0.1, v + 0.12, FZ + 0.755, np.random.default_rng(k), CR); cup(sb, tu + 0.15, v - 0.05, FZ + 0.75)
        bx(sb, 'items', 0.07, 0.04, 0.10, M_at(tu, v + 0.24, FZ + 0.75), 'napkin'); pic_(sb, 'pic%d' % (k % 3), 0.5, 0.66, WM(sb, 'R', v) @ M_at(0, 0, FZ + 1.32), frame='oakdark')
    bx(sb, 'oak', 2.7, 0.40, 0.05, M_at(-1.78, 0.62, FZ + 1.0)); [bx(sb, 'black', 0.05, 0.05, 1.0, M_at(u, 0.75, FZ)) for u in (-3.0, -0.55)]; sb.solid_rect(-3.13, -0.43, 0.42, 0.82, 1.05, 'bar')
    for u in (-2.65, -1.8, -0.95): S.stool(sb, u, 1.16, 0.72); cup(sb, u + 0.1, 0.62, FZ + 1.05) if u != -1.8 else None
    S.pedestal_table(sb, 0.75, 7.35, 0.62, 0.62); chair(sb, 0.13, 7.35, (1, 0)); chair(sb, 1.37, 7.35, (-1, 0)); cup(sb, 0.65, 7.25, FZ + 0.75); pendant(sb, 0.75, 7.35, 1.6, 'black', 42.0)
    big_leaf_plant(sb, 2.85, 7.55, 1.5, 4, 'terracotta'); [hanging_plant(sb, u, v, 0.8, k) for k, (u, v) in enumerate(((-2.7, 0.55), (-0.9, 0.55), (2.3, 0.6)))]; plant(sb, 2.75, 0.75, 1.3, 9, 'terracotta', 0.17, 0.34)
    for k in range(5): bx(sb, 'oak', 0.07, D - 0.7, 0.05, M_at(-0.35 + k * 0.4, D / 2 + 0.1, CZ - 0.05))
    for v in (2.6, 3.9, 5.2, 6.5): downlight(sb, -2.1, v, 60.0)
    for v in (1.6, 3.4, 5.2, 7.0): downlight(sb, 0.05, v, 58.0)
    spots_(sb, [(0.5, v, -1.1, v) for v in (2.9, 4.5, 6.2)], 1.0, 80.0); sb.spot(-0.45, 2.9, -1, 0, 'browse'); sb.spot(-0.45, 4.6, -1, 0, 'browse')
    # outside: two little tables under the awning, the board
    for u in (-2.1, 2.45): small_table(sb, u, -0.52, 0.30, 0.72, 'items_out', 'marble_white' if 'marble_white' in S.CELL else 'chair_white'); [bistro(sb, u + s_ * 0.60, -0.52, (-s_, 0)) for s_ in (-1, 1)]; cup_out(sb, u + 0.08, -0.55, FZ + 0.72); sb.solid_rect(u - 0.85, u + 0.85, -0.8, -0.24, 0.75, 'table')
    aframe(sb, -0.85, -1.22, [('קפה', 0.36), 'ומאפה 22 ש"ח', 'עד 11:00'], rz=6)


def cup_out(sb, u, v, z):
    add = sb.add; sb.add = lambda mat, *a, **k: add('items_out' if mat == 'items' else mat, *a, **k); cup(sb, u, v, z); sb.add = add


# ================================================================ 115: toys
def toy_mats():
    n = 115; base(n); sheet(n, SG.toy_sheet)
    for k, c in (('red', '#d8382c'), ('blue', '#2a6ac8'), ('yellow', '#f2c230'), ('green', '#3aa05a')): mdef(n, k, None, c, rough=0.45); mdef(n, k + '_out', None, c, rough=0.45, lm=False)
    global DUCK
    DUCK, _ = model('rubber_duck_toy', 'duck', 512); mdef(n, 'duck', 'duck', '#ffffff', 1.0)


def bear(sb, r, M, f, s=1.0, sit=True):
    """a plush animal sitting: a body, a head with a muzzle, ears, arms and legs"""
    k = 'fur%d' % f; e = lambda a, b, c, X, K=k: gput(sb, r, skin(p_ell(a * s, b * s, c * s, 10, 6), K, 1.2), M @ X)
    e(.095, .08, .12, M_at(0, 0, .0)); e(.085, .078, .078, M_at(0, -.01 * s, .20 * s)); e(.036, .034, .028, M_at(0, -.080 * s, .20 * s), 'fur%d' % (4 if f != 4 else 1))
    for q in (-1, 1): e(.032, .016, .034, M_at(q * .062 * s, 0, .285 * s)); e(.034, .034, .085, M_at(q * .10 * s, -.03 * s, .06 * s, ry=q * 28, rx=20)); e(.040, .085, .040, M_at(q * .062 * s, -.09 * s, .0)); [sb.add('items', p_ell(.009 * s, .007 * s, .009 * s, 6, 4), M @ M_at(q * .030 * s, -.080 * s, .262 * s), cell='plastic_black', bevel=False)]
    sb.add('items', p_ell(.012 * s, .009 * s, .009 * s, 6, 4), M @ M_at(0, -.112 * s, .235 * s), cell='plastic_black', bevel=False)


def ball(sb, r, M, k, R=0.11):
    u0, v0, u1, v1 = SH.at['ball%d' % k]; P = p_grid(lambda s, t: (R * math.cos(2 * math.pi * s) * math.sin(math.pi * t), R * math.sin(2 * math.pi * s) * math.sin(math.pi * t), R - R * math.cos(math.pi * t)), 12, 7); P.UV = [[(u0 + (u1 - u0) * a, v0 + (v1 - v0) * b) for a, b in f] for f in P.UV]; gput(sb, r, P, M)


def trike(sb, u, v, rz, a='red', b='yellow', out=False):
    o = '_out' if out else ''; it = 'items' + o; M = M_at(u, v, 0 if out else FZ, rz=rz)
    for x, y, R in ((0, -.30, .13), (-.17, .24, .09), (.17, .24, .09)): sb.add(it, p_cyl(R, .04, 16), M @ M_at(x + .02, y, R, ry=-90), cell='rubber', bevel=False); sb.add(b + o, p_cyl(R * .62, .046, 12), M @ M_at(x + .023, y, R, ry=-90), uv='tri', scale=1.0, bevel=False)
    for P, R in (([(0, -.27, .34), (0, -.02, .20), (0, .24, .12)], .022), ([(0, -.30, .13), (0, -.25, .52)], .018), ([(-.17, .24, .09), (.17, .24, .09)], .014)): sb.add(a + o, p_tube(P, R, 8), M, uv='tri', scale=1.0, bevel=False)
    tb(sb, it, [(-.17, -.20, .55), (0, -.25, .53), (.17, -.20, .55)], .012, 'chrome', M, 8); [tb(sb, it, [(s_ * .12, -.215, .545), (s_ * .19, -.195, .553)], .018, 'plastic_red', M, 8) for s_ in (-1, 1)]; sb.add(b + o, S.p_rbox(.22, .24, .05, .02, 2), M @ M_at(0, .13, .24), uv='tri', scale=1.0, bevel=False)


def toys(sb):
    n = 115; W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(n); open_(sb, 0.0, 1.6, awning=['#2a6ac8', '#f4f0e4'], awn_proj=1.2)
    T = [('box', 't%d' % i, *s) for i, s in enumerate([(.30, .20, .13), (.28, .18, .14), (.26, .20, .05), (.32, .24, .06), (.24, .22, .16), (.34, .26, .10), (.18, .30, .10), (.18, .32, .10), (.22, .30, .13), (.30, .26, .16), (.27, .27, .05), (.20, .20, .05), (.28, .20, .06), (.26, .22, .06), (.24, .16, .08), (.28, .18, .04), (.26, .30, .15), (.36, .22, .12)])]
    G = {'games': [T[i] for i in (2, 3, 10, 11, 12, 13)], 'cars': [T[i] for i in (0, 1, 17, 9)], 'dolls': [T[6], T[7]], 'make': [T[i] for i in (4, 5, 14, 15)], 'bots': [T[8], T[9], T[16]]}
    zs = (0.12, 0.50, 0.88, 1.26, 1.64)
    for wall, s, sets, heads, cols in (('L', 3.6, ('cars', 'bots', 'make'), (2, 2, 3), ('blue', 'blue', 'red')), ('R', 3.6, ('games', 'games', 'dolls'), (0, 0, 1), ('yellow', 'yellow', 'red'))):
        L = 4.5; M = shelf_wall(sb, wall, s, L, zs, 0.40, key='white', back='white', h=2.06, div=1.5, lip=cols[0])
        for b in range(3):
            x = -1.5 + 1.5 * b; r = run(sb, M @ M_at(x, 0, FZ), 1.5, 2.6, 0.42)
            for k, z in enumerate(zs):
                if (b * 2 + k + (wall == 'R')) % 7 == 3: [bear(sb, r, M @ M_at(x - 0.54 + 0.27 * q, -0.17, FZ + z + 0.085, rz=rg.normal() * 14), int(rg.integers(0, 6)), 0.95) for q in range(5)]
                elif k == 0 and b != 1: [ball(sb, r, M @ M_at(x - 0.58 + 0.235 * q, -0.2, FZ + z), int(rg.integers(0, 4)), 0.105) for q in range(6)]
                else: fill(sb, r, M, x - 0.72, x + 0.72, FZ + z, 0.37, 0.36, G[sets[b]], rg, rows=2, gap=0.05, face=(1, 3))
            gput(sb, r, gbox(1.40, 0.02, 0.24, SH.at['hd%d' % heads[b]]), M @ M_at(x, -0.41, FZ + 2.11)); [bear(sb, r, M @ M_at(x + q * 0.42, -0.20, FZ + 2.20, rz=rg.normal() * 12), (b * 2 + q) % 6, 1.35) for q in (-1, 0, 1) if (b + q) % 3 != 2]
    # the middle: a low table with a wooden railway, a tub of balls, a basket of plush, a play house of blocks
    tu, tv = -0.75, 3.1; sb.add('green', S.p_rbox(1.0, 1.7, 0.06, 0.02, 2), M_at(tu, tv, FZ + 0.42), uv='tri', scale=1.0, bevel=False); [bx(sb, 'wood', 0.08, 0.08, 0.42, M_at(tu + a, tv + b, FZ)) for a in (-0.42, 0.42) for b in (-0.76, 0.76)]; sb.solid_rect(tu - 0.5, tu + 0.5, tv - 0.86, tv + 0.86, 0.5, 'table')
    for R in (0.0, 0.05): P = [(tu + (0.34 + R - 0.025) * math.cos(a), tv + (0.66 + R - 0.025) * math.sin(a), FZ + 0.486) for a in np.linspace(0, 2 * math.pi, 29)]; tb(sb, 'items', P, 0.007, 'wood_dark')
    for k in range(26): a = k * 2 * math.pi / 26; bx(sb, 'items', 0.09, 0.022, 0.006, M_at(tu + 0.34 * math.cos(a), tv + 0.66 * math.sin(a), FZ + 0.48, rz=math.degrees(math.atan2(0.66 * math.sin(a) / 0.66, 0.34 * math.cos(a) / 0.34))), 'crate_wood')
    for k, c in enumerate(('red', 'blue', 'yellow', 'green')):
        a = 2.75 + k * 0.24; X = M_at(tu + 0.34 * math.cos(a), tv + 0.66 * math.sin(a), FZ + 0.495, rz=math.degrees(math.atan2(0.66 * math.cos(a), -0.34 * math.sin(a))) - 90); bx(sb, c, 0.065, 0.12, 0.05, X @ M_at(0, 0, 0.012)); [sb.add('items', p_cyl(0.016, 0.075, 10), X @ M_at(-0.0375 + 0.0, y, 0.016, ry=90), cell='plastic_black', bevel=False) for y in (-0.04, 0.04)]
        if k == 0: sb.add('items', p_cyl(0.014, 0.035, 8), X @ M_at(0, -0.035, 0.062), cell='plastic_black', bevel=False); bx(sb, 'yellow', 0.065, 0.045, 0.045, X @ M_at(0, 0.035, 0.062))
    r = run(sb, M_at(tu, tv + 0.3, FZ + 0.48), 0.9, 0.5, 0.9)
    for k in range(17): gput(sb, r, skin(p_box(0.055, 0.055, 0.055), 'block', 18.0) if False else gbox(0.055, 0.055, 0.055, SH.at['block'], SH.at['block'], SH.at['block']), M_at(tu - 0.09 + 0.058 * (k % 4), tv - 0.12 + 0.06 * ((k // 4) % 3), FZ + 0.48 + 0.056 * (k // 8), rz=rg.normal() * 6))
    [sb.add('duck', DUCK, M_at(tu - 0.05 + 0.13 * k, tv + 0.28, FZ + 0.48, rz=-30, s=0.7), uv='own', bevel=False) for k in (1,)]
    cu, cv = 0.95, 2.75; X = M_at(cu, cv, FZ); [tb(sb, 'items', [(0.40 * math.cos(a), 0.40 * math.sin(a), 0), (0.40 * math.cos(a), 0.40 * math.sin(a), 0.95)], 0.010, 'chrome', X, 6) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]; [tb(sb, 'items', [(0.40 * math.cos(a), 0.40 * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, 17)], 0.008, 'chrome', X, 5) for z in (0.02, 0.32, 0.64, 0.95)]
    r = run(sb, X @ M_at(0, 0.4, 0), 0.8, 1.1, 0.8)
    for j in range(5):
        for k in range(6 if j < 4 else 4): a = k * 1.05 + j * 0.5; R = 0.25 if k < 6 else 0; M = X @ M_at(R * math.cos(a), R * math.sin(a), 0.03 + 0.19 * j, rz=rg.uniform(0, 360), rx=rg.uniform(0, 90) * 0); ball(sb, r, M, (j + k) % 4, 0.112)
    sb.solid_disc(cu, cv, 0.45, 1.0, 'balls')
    X = M_at(0.95, 4.45, FZ); sb.add('items', p_lathe([(0, 0), (0.36, 0), (0.46, 0.42), (0.44, 0.42), (0.35, 0.02)], 18), X, cell='basket', bevel=False); r = run(sb, X @ M_at(0, 0.4, 0.2), 0.95, 0.8, 0.8)
    for k in range(11): a = k * 2.4; R = 0.27 * math.sqrt(k / 11); bear(sb, r, X @ M_at(R * math.cos(a), R * math.sin(a), 0.36 + 0.10 * (1 - R / 0.3) + 0.04 * (k % 3), rz=rg.uniform(-60, 60), rx=rg.normal() * 16), k % 6, 0.95)
    sb.solid_disc(0.95, 4.45, 0.46, 0.8, 'plush'); trike(sb, -0.75, 4.75, 25); sb.solid_rect(-1.05, -0.45, 4.4, 5.1, 0.55, 'trike')
    # the counter with little things in jars, the painted wall behind, kites and balloons under the ceiling
    counter_(sb, -0.95, 1.75, body='white', top='yellow', slats=False); [bx(sb, ('red', 'blue', 'green', 'yellow')[k % 4], 0.30, 0.012, 0.70, M_at(-0.76 + 0.335 * k, 6.193, FZ + 0.18)) for k in range(8)]
    Mb = WM(sb, 'B', 0.1); pic_(sb, 'mural', 2.6, 1.56, Mb @ M_at(0.35, 0, FZ + 1.22)); bx(sb, 'white', 4.4, 0.36, 0.90, Mb @ M_at(0, -0.18, FZ)); r = run(sb, Mb @ M_at(0, 0, FZ + 0.9), 4.4, 0.45, 0.36); fill(sb, r, Mb, -2.18, 2.18, FZ + 0.90, 0.35, 0.36, T, rg, 1, 0.12, (1, 2)); solid_box(sb, Mb, -2.2, 2.2, 0, -0.38, 1.0, 'back')
    for k in range(4): X = M_at(-0.72 + 0.19 * k, 6.36, FZ + 1.0); sb.add('case', p_lathe([(0, 0), (0.075, 0), (0.08, 0.17), (0.06, 0.2), (0, 0.2)], 12), X, uv='tri', scale=1.0, bevel=False); [sb.add('items', p_ell(0.015, 0.015, 0.013, 6, 4), X @ M_at((0.016 + 0.040 * (q % 2)) * math.cos(q * 1.05), (0.016 + 0.040 * (q % 2)) * math.sin(q * 1.05), 0.014 + 0.021 * (q // 6)), cell='candy%d' % ((k + q) % 4), bevel=False) for q in range(36)]
    for k, (u, v, c) in enumerate(((-1.7, 2.2, 'red'), (0.4, 1.9, 'yellow'), (1.9, 3.4, 'blue'), (-0.2, 4.1, 'green'), (-1.9, 4.9, 'yellow'))):
        X = M_at(u, v, CZ - 0.45, rz=40 * k, rx=62); [sb.add(c if q % 2 == 0 else ('blue', 'red', 'yellow', 'yellow', 'red')[k], p_prism(P, 0.004), X, uv='tri', scale=1.0, bevel=False) for q, P in enumerate(([(0, 0), (0.30, 0.10), (0, 0.42)], [(0, 0), (0, 0.42), (-0.30, 0.10)], [(0, -0.42), (0.30, 0.10), (0, 0)], [(0, -0.42), (0, 0), (-0.30, 0.10)]))]; tb(sb, 'items', [(u, v, CZ), (u, v, CZ - 0.42)], 0.002, 'plastic_white', None, 4); tb(sb, 'items', [(0, -0.42, 0), (0.06, -0.60, 0), (-0.05, -0.78, 0), (0.04, -0.95, 0)], 0.004, 'plastic_red', X, 4)
    for k in range(7): a = k * 0.9; u, v = 2.15 + 0.16 * math.cos(a), 6.25 + 0.16 * math.sin(a); z = 2.15 + 0.15 * (k % 3); sb.add(('red', 'yellow', 'blue', 'green')[k % 4], p_ell(0.115, 0.115, 0.14, 12, 8), M_at(u, v, z), uv='tri', scale=1.0, bevel=False); tb(sb, 'items', [(u, v, z), (2.15 + (u - 2.15) * 0.4, 6.25 + (v - 6.25) * 0.4, 1.6), (2.15, 6.25, FZ + 1.02)], 0.002, 'plastic_white', None, 4)
    sb.add('red', p_cyl(0.06, 0.08, 10), M_at(2.15, 6.25, FZ), uv='tri', scale=1.0); tb(sb, 'items', [(2.15, 6.25, FZ), (2.15, 6.25, FZ + 1.02)], 0.01, 'plastic_white')
    # the windows: big plush, towers of boxes, a scooter; outside: buckets, spades, inflatable rings, a trike
    r = run(sb, M_at(-2.0, 0.95, FZ), 2.2, 1.6, 0.7); bx(sb, 'white', 2.2, 0.72, 0.30, M_at(-2.05, 0.66, FZ)); bear(sb, r, M_at(-2.55, 0.72, FZ + 0.52, rz=12), 0, 2.4); bear(sb, r, M_at(-1.35, 0.66, FZ + 0.42, rz=-14), 4, 1.5); [gput(sb, r, goods_part(*T[i]), M_at(-1.95 + 0.02 * q, 0.68, FZ + 0.30 + z, rz=6 * q - 6)) for q, (i, z) in enumerate(((5, 0), (17, 0.262), (9, 0.484), (0, 0.746)))]
    r = run(sb, M_at(2.0, 0.95, FZ), 2.2, 1.6, 0.7); bx(sb, 'white', 2.2, 0.72, 0.30, M_at(2.05, 0.66, FZ)); bear(sb, r, M_at(1.5, 0.68, FZ + 0.44, rz=10), 3, 1.7); [gput(sb, r, goods_part(*T[i]), M_at(2.02 + 0.33 * (q % 3), 0.70, FZ + 0.30 + 0.31 * (q // 3), rz=rg.normal() * 6)) for q, i in enumerate((8, 7, 16, 6, 8))]; [ball(sb, r, M_at(2.75, 0.52, FZ + 0.30), 1, 0.14)]
    for s_ in (-1, 1): sb.solid_rect(s_ * 2.05 - 1.1, s_ * 2.05 + 1.1, 0.25, 1.05, 1.0, 'window')
    [bx(sb, c, 0.98, 0.004, 0.26, M_at(x, V0 + 0.095, FZ + 0.03)) for x, c in ((-2.68, 'red'), (-1.56, 'blue'), (1.56, 'green'), (2.68, 'yellow'))]      # (coloured foil along the foot of the windows)
    spots_(sb, [(-1.6, v, -3.0, v) for v in (2.1, 3.6, 5.1)] + [(1.6, v, 3.0, v) for v in (2.1, 3.6, 5.1)] + [(-2.0, 1.5, -2.0, 0.6), (2.0, 1.5, 2.0, 0.6)]); [tube_light(sb, u, 1.2, 6.6, 15.0, 4000) for u in (-1.0, 1.0)]
    sb.spot(-2.0, 2.9, -1, 0, 'browse'); sb.spot(2.0, 3.6, 1, 0, 'browse'); sb.spot(-1.75, 4.5, -1, 0, 'browse'); sb.spot(0.1, 3.4, 1, 0, 'browse')
    for k in range(5): X = M_at(-2.6 + 0.30 * k, -1.12, 0.0, rz=rg.normal() * 10); [sb.add(('red', 'blue', 'yellow', 'green')[(k + q) % 4] + '_out', p_lathe([(0, 0), (0.085, 0), (0.115, 0.19), (0.108, 0.19), (0.08, 0.01)], 14), X @ M_at(0, 0, 0.055 * q), uv='tri', scale=1.0, bevel=False) for q in range(4)]; tb(sb, 'items_out', [(0.04, 0, 0.20), (0.05, -0.02, 0.50)], 0.012, 'plastic_yellow' if 'plastic_yellow' in S.CELL else 'crate_yellow', X, 6)
    sb.solid_rect(-2.75, -1.25, -1.28, -0.96, 0.5, 'buckets'); trike(sb, 2.35, -1.2, 200, 'blue', 'red', out=True); sb.solid_rect(2.05, 2.65, -1.6, -0.85, 0.5, 'trike'); X = M_at(-2.95, -0.24, 1.55)
    for k in range(3): P = p_grid(lambda s, t: ((0.24 + 0.07 * math.cos(2 * math.pi * t)) * math.cos(2 * math.pi * s), 0.07 * math.sin(2 * math.pi * t), (0.24 + 0.07 * math.cos(2 * math.pi * t)) * math.sin(2 * math.pi * s)), 18, 8, smooth=True); sb.add(('red', 'blue', 'yellow')[k] + '_out', P, M_at(2.88, -0.30 - 0.13 * k, 1.55 - 0.05 * k), uv='tri', scale=1.0, bevel=False)
    tb(sb, 'items_out', [(2.88, -0.02, 1.80), (2.88, -0.75, 1.82)], 0.010, 'chrome')


# ================================================================ 116: phones and screens
def phone_mats():
    n = 116; base(n); sheet(n, SG.phone_sheet); S.gen_screens(); mdef(n, 'screen', 'screens', '#ffffff', lit='tex'); mdef(n, 'slat', 'plaster', '#dfe3e6', 0.05); mdef(n, 'neon', None, '#5ad0ff', lit='#4ac8ff'); mdef(n, 'leather', 'leather', '#3a3f45', 0.8)


def phones(sb):
    n = 116; W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(n); open_(sb, 1.5, 1.5, font=F_SIGN, neon=[('תיקונים במקום', -1.35, 2.0, 0.26, 'neon')])
    # the left wall: a slatted panel of cases and packets on hooks
    L = 4.6; M = WM(sb, 'L', 3.7); bx(sb, 'slat', L, 0.03, 2.35, M @ M_at(0, -0.015, FZ + 0.20)); [bx(sb, 'items', L, 0.003, 0.010, M @ M_at(0, -0.031, FZ + 0.30 + 0.10 * k), 'plastic_grey') for k in range(22)]
    for b in range(3):
        x0 = -1.52 + 1.52 * b; r = run(sb, M @ M_at(x0, 0, FZ), 1.5, 2.6, 0.2)
        for j, z in enumerate((0.42, 0.74, 1.06, 1.38, 1.70, 2.02)):
            for k in range(11 if b < 2 else 8):
                x = x0 - 0.68 + (0.136 if b < 2 else 0.195) * k; c = b < 2; tb(sb, 'items', [(x, -0.03, FZ + z + 0.21), (x, -0.17, FZ + z + 0.225)], 0.0025, 'chrome', M, 4)
                for q in range(2): gput(sb, r, gbox(0.088, 0.013, 0.17, SH.at['case%d' % ((k + j * 5 + b * 3) % 12)]) if c else gbox(0.13, 0.03, 0.20, SH.at['ac%d' % ((k + j) % 8)]), M @ M_at(x, -0.07 - 0.05 * q, FZ + z + 0.02 - 0.0))
    solid_box(sb, M, -L / 2, L / 2, 0, -0.2, 2.5, 'accessories'); a, b = M @ Vector((-L / 2, -0.3, FZ + 2.62)), M @ Vector((L / 2, -0.3, FZ + 2.62)); bx(sb, 'white', L, 0.34, 0.06, M @ M_at(0, -0.17, FZ + 2.62)); led_strip(sb, a, b, 24.0)
    # the right wall: phones on a lit ledge, screens over it; the tables in the middle
    L = 3.9; vm = 4.0; M = WM(sb, 'R', vm); bx(sb, 'white', L, 0.34, 0.86, M @ M_at(0, -0.17, FZ)); bx(sb, 'wood', L + 0.02, 0.36, 0.03, M @ M_at(0, -0.18, FZ + 0.86)); solid_box(sb, M, -L / 2, L / 2, 0, -0.54, 0.95, 'ledge'); B = ['phone_black', 'phone_silver', 'phone_blue', 'phone_gold', 'phone_green']
    for k in range(14): S.phone_stand(sb, M @ M_at(-L / 2 + 0.2 + k * (L - 0.4) / 13, -0.19, FZ + 0.89), k, B[k % 5]); bx(sb, 'items', 0.05, 0.03, 0.03, M @ M_at(-L / 2 + 0.2 + k * (L - 0.4) / 13, -0.31, FZ + 0.89, rx=-30), 'tagw')
    for x, w, h, k in ((-1.3, 1.22, 0.69, 'ad0'), (0.05, 1.22, 0.69, 'ad1'), (1.32, 1.0, 0.58, 'panel')): S.wall_screen(sb, M @ M_at(x, 0, 0), w, h, k, FZ + 1.45)
    S.display_table(sb, -0.55, 3.0, 1.9, 0.95, 0)
    # by the window: tablets and speakers on a stepped stand; a stand of offers
    r = run(sb, M_at(-1.5, 0.9, FZ), 2.2, 1.2, 0.6); [bx(sb, 'white', 2.3, 0.26, z, M_at(-1.55, v, FZ)) for v, z in ((0.40, 0.55), (0.66, 0.78))]
    for k in range(6): S.phone(sb, M_at(-2.45 + 0.36 * k, 0.40, FZ + 0.55, rx=68) @ M_at(0, 0.09, 0), k, tablet=k % 3 == 1, body=B[k % 5]); gput(sb, r, goods_part('box', 'ac%d' % ((k * 3 + 2) % 8), .15, .20, .08), M_at(-2.45 + 0.36 * k, 0.68, FZ + 0.78, rz=rg.normal() * 6))
    sb.solid_rect(-2.72, -0.38, 0.25, 0.82, 0.9, 'window')
    X = M_at(2.62, 0.85, FZ); tb(sb, 'items', [(0, 0, 0), (0, 0, 1.75)], 0.014, 'chrome', X); sb.add('items', p_cyl(0.20, 0.02, 16), X, cell='plastic_black', bevel=False); r = run(sb, X @ M_at(0, 0.3, 0.3), 0.6, 1.5, 0.6)      # (a turning stand of cases by the door)
    for j in range(5):
        for k in range(8): Y = X @ M_at(0, 0, 0.42 + 0.265 * j, rz=45 * k + 12 * j); tb(sb, 'items', [(0, 0, 0.20), (0, -0.21, 0.21)], 0.0025, 'chrome', Y, 4); [gput(sb, r, gbox(0.088, 0.013, 0.17, SH.at['case%d' % ((k * 5 + j * 3 + q) % 12)]), Y @ M_at(0, -0.13 - 0.05 * q, 0.02)) for q in range(2)]
    sb.solid_disc(2.62, 0.85, 0.28, 1.75, 'cases'); r = run(sb, M_at(-1.5, 0.5, FZ + 1.2), 2.4, 0.8, 0.3)
    for k, x in enumerate((-2.45, -0.55)): pic_(sb, 'ad%d' % k, 0.72, 0.50, M_at(x, V0 + 0.10, FZ + 1.62), 0.006)
    r = run(sb, M @ M_at(0, 0, FZ + 0.03), L, 0.8, 0.5)                                 # (what waits under the ledge and on the table's end: speakers, boxes)
    for k in range(9): gput(sb, r, goods_part('box', 'ac%d' % (k % 8), .20 + .03 * (k % 3), .24 + .04 * (k % 2), .14), M @ M_at(-L / 2 + 0.25 + 0.42 * k, -0.45, FZ, rz=rg.normal() * 5))
    # the repair counter: a blue mat, tools, a microscope, open phones; parts in drawers behind, the price board
    counter_(sb, -2.1, 1.2, body='white', top='wood', slats=False); bx(sb, 'neon', 3.28, 0.012, 0.03, M_at(-0.45, 6.194, FZ + 0.90)); r = run(sb, M_at(-1.4, 6.5, FZ + 1.0), 1.0, 0.4, 0.5); gput(sb, r, gbox(0.02, 0.02, 0.02, SH.at['mat']), M_at(-1.4, 6.4, FZ + 0.97)); P = quad((-0.35, -0.2, 0), (0.35, -0.2, 0), (0.35, 0.2, 0), (-0.35, 0.2, 0)); P.UV = [R4(SH.at['mat'])]; gput(sb, r, P, M_at(-1.42, 6.5, FZ + 1.003))
    for k in range(4): X = M_at(-1.62 + 0.13 * k, 6.44 + 0.05 * (k % 2), FZ + 1.004, rz=12 * k - 20); S.phone(sb, X, k, body=B[k]) if k % 2 else (sb.add('items', S.p_rbox(0.072, 0.15, 0.006, 0.004, 1), X, cell='phone_black', bevel=False), bx(sb, 'items', 0.045, 0.07, 0.003, X @ M_at(0, 0.02, 0.006), 'steel'), bx(sb, 'items', 0.05, 0.025, 0.003, X @ M_at(0, -0.045, 0.006), 'chalk'))
    for k in range(6): tb(sb, 'items', [(-1.14 + 0.02 * k, 6.36, FZ + 1.008), (-1.13 + 0.022 * k, 6.46, FZ + 1.008)], 0.004, ('tool_red', 'tool_blue', 'crate_yellow')[k % 3]); tb(sb, 'items', [(-1.13 + 0.022 * k, 6.46, FZ + 1.008), (-1.127 + 0.022 * k, 6.53, FZ + 1.008)], 0.0018, 'chrome', None, 4)
    X = M_at(-1.78, 6.62, FZ + 1.0); sb.add('items', S.p_rbox(0.18, 0.20, 0.02, 0.006, 1), X, cell='plastic_white', bevel=False); tb(sb, 'items', [(0, 0.07, 0.02), (0, 0.07, 0.36)], 0.012, 'chrome', X); sb.add('items', p_cyl(0.035, 0.13, 12), X @ M_at(0, 0, 0.20), cell='plastic_white', bevel=False); [sb.add('items', p_cyl(0.014, 0.07, 10), X @ M_at(s_ * 0.03, 0.03, 0.33, rx=-35), cell='plastic_black', bevel=False) for s_ in (-1, 1)]
    r = run(sb, M_at(0.85, 6.5, FZ + 1.0), 0.6, 0.3, 0.3); [gput(sb, r, gbox(0.088, 0.013, 0.17, SH.at['case%d' % (k * 2)]), M_at(0.70 + 0.10 * k, 6.40, FZ + 1.0, rx=-14)) for k in range(5)]
    Mb = WM(sb, 'B', -0.45); L = 3.5; bx(sb, 'white', L, 0.36, 1.0, Mb @ M_at(0, -0.18, FZ)); solid_box(sb, Mb, -L / 2, L / 2, 0, -0.38, 1.0, 'back')
    for j in range(5):
        for k in range(16): bx(sb, 'items', 0.205, 0.10, 0.10, Mb @ M_at(-L / 2 + 0.12 + 0.2165 * k, -0.055, FZ + 1.06 + 0.112 * j), ('crate_blue', 'plastic_grey', 'crate_blue', 'crate_yellow')[(j + k // 4) % 4]); bx(sb, 'items', 0.07, 0.002, 0.03, Mb @ M_at(-L / 2 + 0.12 + 0.2165 * k, -0.106, FZ + 1.09 + 0.112 * j), 'tagw')
    for k in range(3): pic_(sb, 'ad%d' % k, 1.0, 0.68, Mb @ M_at(-1.15 + 1.15 * k, 0, FZ + 1.82), frame='black')
    for u in (-1.75, -1.1): S.stool(sb, u, 5.72, 0.66)
    X = M_at(2.45, 6.6, FZ); r = run(sb, X @ M_at(0, 0.3, 0), 0.8, 1.6, 0.4); [gput(sb, r, goods_part('box', 'ac%d' % ((k + j) % 8), .19, .26, .12), X @ M_at(-0.2 + 0.2 * k, 0, 0.02 + 0.265 * j, rz=rg.normal() * 3)) for j in range(4) for k in range(3 - (j > 2))]; sb.solid_rect(2.1, 2.8, 6.45, 6.75, 1.1, 'boxes')
    for u in (-1.6, 0.0, 1.6): led_strip(sb, (u, 0.9, CZ - 0.012), (u, 7.1, CZ - 0.012), 26.0, w=0.06); bx(sb, 'items', 0.09, 6.24, 0.004, M_at(u, 4.0, CZ - 0.006), 'plastic_grey')
    sb.spot(-2.2, 2.8, -1, 0, 'browse'); sb.spot(-2.2, 4.4, -1, 0, 'browse'); sb.spot(2.0, 3.2, 1, 0, 'browse'); sb.spot(2.0, 4.8, 1, 0, 'browse'); aframe(sb, -1.9, -1.18, [('מסך שבור?', 0.30), 'מתקנים', 'בחצי שעה'], rz=-7, bg='#ffe14a', fg='#1a1a1a')


# ================================================================ 117: glasses and jewellery
def optic_mats():
    n = 117; base(n); sheet(n, SG.optic_sheet); mdef(n, 'wood', 'oak', '#c79a6c', 0.6); mdef(n, 'panel', 'laminate', '#24505a', 0.5); mdef(n, 'glowwall', None, '#fff8ee', lit='#c4baa8'); mdef(n, 'gold', 'metal', '#e8bc62', 0.3); mdef(n, 'silver', 'metal', '#f2f2f4', 0.3); mdef(n, 'lens', None, '#2a2a30', glass=True, alpha=0.72); mdef(n, 'leather', 'leather', '#3f6a68', 0.8)


def glasses(sb, M, c, kind, sun):
    """a pair of glasses, 14 cm wide: two rims, a bridge, the arms back; the lenses dark or clear"""
    a, b, p = ((.026, .021, 2.0), (.027, .019, 3.6), (.028, .022, 2.6))[kind]; T = np.linspace(0, 2 * math.pi, 11); se = lambda t: (a * math.copysign(abs(math.cos(t)) ** (2 / p), math.cos(t)), b * math.copysign(abs(math.sin(t)) ** (2 / p), math.sin(t)))
    for s_ in (-1, 1):
        P = [(s_ * 0.033 + se(t)[0], 0, se(t)[1]) for t in T]; tb(sb, 'items', P, 0.0024 if kind != 1 else 0.0034, c, M, 4); tb(sb, 'items', [(s_ * (0.033 + a), 0, 0.008), (s_ * 0.068, 0.008, 0.009), (s_ * 0.069, 0.10, 0.006), (s_ * 0.067, 0.135, -0.018)], 0.002, c, M, 4)
        if sun: sb.add('items', Part([(s_ * 0.033 + se(t)[0] * .97, 0, se(t)[1] * .97) for t in T[:-1]], [tuple(range(10))], [False], None), M, cell='screen_off', bevel=False)
    tb(sb, 'items', [(-0.009, 0, 0.007), (0, -0.002, 0.011), (0.009, 0, 0.007)], 0.0022, c, M, 4)


def bust(sb, r, M, k, h=0.26):
    """a velvet neck with a necklace on it"""
    gput(sb, r, skin(loft([(0, .050, .040, 0, 0), (h * .30, .088, .038, 0, 0), (h * .52, .092, .034, 0, 0.002), (h * .66, .050, .031, 0, 0.006), (h * .76, .034, .029, 0, 0.009), (h, .032, .028, 0, 0.011)], 12), 'vel%d' % (k % 4), 1.0), M); c = ('gold', 'silver')[k % 2]
    P = [(0.062 * math.sin(a) * (1 if True else 1), -0.036 - 0.010 * math.cos(a), h * 0.70 - 0.085 * (1 + math.cos(a)) / 2) for a in np.linspace(-2.3, 2.3, 13)]; sb.add(c, p_tube(P, 0.0022, 4), M, uv='tri', scale=1.0, bevel=False)
    [sb.add(c, p_ell(0.0062, 0.005, 0.0062, 6, 4), M @ M_at(P[q][0], P[q][1] - 0.003, P[q][2]), uv='tri', scale=1.0, bevel=False) for q in (range(2, 11) if k % 3 == 0 else (6,))]; sb.add('items', p_ell(0.009, 0.005, 0.012, 8, 5), M @ M_at(0, P[6][1] - 0.005, P[6][2] - 0.012), cell=('petal_blue', 'petal_red', 'mint', 'plastic_white')[k % 4], bevel=False)


def optics(sb):
    n = 117; W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(n); open_(sb, 0.0, 1.5, awning=None); C = ('plastic_black', 'wood_dark', 'brass', 'plastic_black', 'chrome', 'amba', 'petal_blue', 'plastic_red')
    # the left wall: glasses on lit shelves in dark wood, mirrors between; sunglasses at the front
    for b, v in enumerate((1.75, 3.05, 4.35)):
        M = WM(sb, 'L', v); L = 1.2; bx(sb, 'wood', L, 0.05, 2.5, M @ M_at(0, -0.025, FZ + 0.1)); [bx(sb, 'wood', 0.05, 0.20, 2.5, M @ M_at(s_ * (L / 2 - 0.025), -0.10, FZ + 0.1)) for s_ in (-1, 1)]; bx(sb, 'wood', L, 0.36, 0.72, M @ M_at(0, -0.18, FZ)); sb.add('glowwall', quad((-L / 2 + 0.05, -0.052, FZ + 0.76), (L / 2 - 0.05, -0.052, FZ + 0.76), (L / 2 - 0.05, -0.052, FZ + 2.35), (-L / 2 + 0.05, -0.052, FZ + 2.35)), M, bevel=False); p = M @ Vector((0, -0.3, FZ + 1.6)); sb.light('AREA', tuple(p), 30.0, size=1.0, size_y=1.5, rot=(math.pi / 2, 0, math.pi / 2 + math.atan2((M.to_3x3() @ Vector((0, -1, 0))).y, (M.to_3x3() @ Vector((0, -1, 0))).x)), shape='RECTANGLE')
        for j, z in enumerate((0.86, 1.06, 1.26, 1.46, 1.66, 1.86, 2.06, 2.26)): sb.add('case', p_box(L - 0.12, 0.14, 0.008), M @ M_at(0, -0.125, FZ + z - 0.034), uv='tri', scale=1.0, bevel=False); [glasses(sb, M @ M_at(-0.46 + 0.153 * k, -0.17, FZ + z, rz=rg.normal() * 3), C[(k + j * 3 + b) % 8], (j + k) % 3, b == 0 or (k + j) % 7 == 0) for k in range(7) if rg.random() > 0.04]
        solid_box(sb, M, -L / 2, L / 2, 0, -0.38, 2.6, 'glasses')
        for k in range(3): bx(sb, 'wood', 0.36, 0.012, 0.54, M @ M_at(-0.39 + 0.39 * k, -0.366, FZ + 0.09)); sb.add('gold', p_ell(0.012, 0.012, 0.012, 8, 5), M @ M_at(-0.39 + 0.39 * k, -0.38, FZ + 0.55), uv='tri', scale=1.0, bevel=False)
    # the right wall: jewellery behind glass, lit from over it: necklaces on velvet, rings in trays, watches on cushions
    for b, v in enumerate((1.9, 3.4, 4.9)):
        M = WM(sb, 'R', v); L = 1.36; bx(sb, 'wood', L, 0.40, 0.86, M @ M_at(0, -0.20, FZ)); bx(sb, 'wood', L, 0.40, 0.32, M @ M_at(0, -0.20, FZ + 2.18)); [bx(sb, 'wood', 0.04, 0.40, 1.32, M @ M_at(s_ * (L / 2 - 0.02), -0.20, FZ + 0.86)) for s_ in (-1, 1)]; sb.add('items', quad((-L / 2, -0.01, FZ + 0.86), (L / 2, -0.01, FZ + 0.86), (L / 2, -0.01, FZ + 2.18), (-L / 2, -0.01, FZ + 2.18)), M, cell='cream', bevel=False); sb.add('front', quad((-L / 2 + 0.04, -0.395, FZ + 0.86), (L / 2 - 0.04, -0.395, FZ + 0.86), (L / 2 - 0.04, -0.395, FZ + 2.18), (-L / 2 + 0.04, -0.395, FZ + 2.18)), M, uv='tri', scale=1.0, bevel=False)
        r = run(sb, M @ M_at(0, 0, FZ + 0.86), L, 1.35, 0.38); led_strip(sb, M @ Vector((-L / 2 + 0.06, -0.33, FZ + 2.178)), M @ Vector((L / 2 - 0.06, -0.33, FZ + 2.178)), 26.0); solid_box(sb, M, -L / 2, L / 2, 0, -0.42, 2.5, 'jewels')
        for j, z in enumerate((0.86, 1.32, 1.76)):
            if j: sb.add('case', p_box(L - 0.09, 0.32, 0.008), M @ M_at(0, -0.18, FZ + z - 0.008), uv='tri', scale=1.0, bevel=False); led_strip(sb, M @ Vector((-L / 2 + 0.06, -0.33, FZ + z - 0.010)), M @ Vector((L / 2 - 0.06, -0.33, FZ + z - 0.010)), 14.0)
            if (j + b) % 3 == 0: [bust(sb, r, M @ M_at(-0.50 + 0.25 * k, -0.17 - 0.05 * (k % 2), FZ + z, rz=rg.normal() * 8), k + b + j, 0.24 + 0.05 * (k % 2)) for k in range(5)]
            elif (j + b) % 3 == 1:
                for k in range(3):
                    X = M @ M_at(-0.42 + 0.42 * k, -0.20, FZ + z + 0.05, rx=16); gput(sb, r, skin(S.p_rbox(0.36, 0.24, 0.03, 0.01, 1), 'vel%d' % ((k + b) % 4)), X)
                    for q in range(18): Y = X @ M_at(-0.14 + 0.056 * (q % 6), -0.07 + 0.07 * (q // 6), 0.036); sb.add(('gold', 'silver')[(q + k) % 2], p_tube([(0.010 * math.cos(t), 0, 0.010 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)], 0.0017, 4, caps=False), Y, uv='tri', scale=1.0, bevel=False); sb.add('items', p_ell(0.0045, 0.0045, 0.004, 6, 4), Y @ M_at(0, 0, 0.0105), cell=('plastic_white', 'petal_blue', 'petal_red', 'mint')[(q * 3 + k) % 4], bevel=False)
            else:
                for k in range(8):
                    X = M @ M_at(-0.54 + 0.154 * k, -0.19, FZ + z + 0.002, rx=28); gput(sb, r, skin(S.p_rbox(0.075, 0.09, 0.05, 0.02, 2), 'vel%d' % (3 if k % 2 else 2)), X); sb.add(('gold', 'silver')[k % 2], p_cyl(0.020, 0.009, 16), X @ M_at(0, 0, 0.052), uv='tri', scale=1.0, bevel=False); P = p_cyl(0.017, 0.001, 14); u0, v0, u1, v1 = SH.at['dial%d' % (k % 3)]; P.UV = [[(u0 + (u1 - u0) * (0.5 + P.V[i][0] / 0.036), v0 + (v1 - v0) * (0.5 + P.V[i][1] / 0.036)) for i in f] for f in P.F]; gput(sb, r, P, X @ M_at(0, 0, 0.061)); [bx(sb, 'items', 0.018, 0.035, 0.005, X @ M_at(0, s_ * 0.036, 0.048, rx=-s_ * 24), ('wood_dark', 'plastic_black', 'chrome')[k % 3]) for s_ in (-1, 1)]
    # the middle: a glass counter of rings and frames; a table with a mirror, two chairs to be fitted at
    X = M_at(0.0, 3.0, FZ); a, b = 0.62, 1.5; bx(sb, 'wood', a, b, 0.62, X); [bx(sb, 'gold', 0.02, 0.02, 0.34, X @ M_at(p * (a / 2 - 0.01), q * (b / 2 - 0.01), 0.62)) for p in (-1, 1) for q in (-1, 1)]; sb.add('case', p_box(a - 0.01, b - 0.01, 0.33, bottom=False), X @ M_at(0, 0, 0.62), uv='tri', scale=1.0, bevel=False); bx(sb, 'gold', a, b, 0.012, X @ M_at(0, 0, 0.615)); r = run(sb, X @ M_at(0, 0.7, 0.62), a, 0.4, 1.4); sb.solid_rect(-0.33, 0.33, 2.22, 3.78, 0.98, 'glass table')
    P = S.p_rbox(a - 0.06, b - 0.06, 0.02, 0.005, 1); gput(sb, r, skin(P, 'vel0'), X @ M_at(0, 0, 0.627)); [bust(sb, r, X @ M_at(0, -0.52 + 0.52 * k, 0.647, rz=90 * (k - 1) + 90), k + 1, 0.22) for k in range(3)]; [glasses(sb, X @ M_at(s_ * 0.17, -0.55 + 0.22 * k, 0.665, rz=s_ * 90), C[(k * 3 + (s_ > 0)) % 8], k % 3, k % 2 == 0) for k in range(6) for s_ in (-1, 1)]
    S.pedestal_table(sb, -0.35, 4.95, 0.8, 0.6, top='marble'); [chair(sb, -0.35 + s_ * 0.72, 4.95, (-s_, 0), seat='leather') for s_ in (-1, 1)]; Y = M_at(-0.35, 5.08, FZ + 0.75); sb.add('gold', p_cyl(0.07, 0.012, 16), Y, uv='tri', scale=1.0); tb(sb, 'items', [(0, 0, 0), (0, 0, 0.16)], 0.007, 'brass', Y); sb.add('gold', p_cyl(0.125, 0.012, 24), Y @ M_at(0, 0.006, 0.28, rx=90), uv='tri', scale=1.0, bevel=False); sb.add('mirror', p_cyl(0.112, 0.002, 24), Y @ M_at(0, -0.006, 0.28, rx=90), uv='tri', scale=1.0, bevel=False); [glasses(sb, M_at(-0.52 + 0.2 * k, 4.82, FZ + 0.772, rz=20 * k), C[k * 2], k, False) for k in range(3)]
    # the counter; behind it the letters to read, the pictures, boxes of cases; the machine that measures the eyes
    counter_(sb, -0.85, 1.75, body='wood', top='marble'); Mb = WM(sb, 'B', 0.0); bx(sb, 'panel', 3.9, 0.006, 2.3, Mb @ M_at(0.2, -0.003, FZ + 0.1)); [bx(sb, 'wood', 0.035, 0.022, 2.3, Mb @ M_at(x, -0.011, FZ + 0.1)) for x in np.arange(-1.74, 2.16, 0.13)]; pic_(sb, 'chart', 0.60, 0.89, Mb @ M_at(-1.05, -0.024, FZ + 1.25), frame='white'); [pic_(sb, 'look%d' % k, 0.78, 0.78, Mb @ M_at(-0.05 + 0.95 * k, -0.024, FZ + 1.32), frame='gold') for k in range(2)]; bx(sb, 'wood', 3.0, 0.34, 0.90, Mb @ M_at(0.45, -0.17, FZ)); solid_box(sb, Mb, -1.05, 1.95, 0, -0.36, 1.0, 'back')
    for k in range(13): sb.add('items', S.p_rbox(0.16, 0.065, 0.045, 0.02, 2), Mb @ M_at(-0.85 + 0.2 * (k % 7) + 0.1 * (k // 7), -0.18, FZ + 0.90 + 0.046 * (k // 7), rz=rg.normal() * 4), cell=('plastic_black', 'wood_dark', 'crate_blue', 'plastic_red')[k % 4], bevel=False)
    for k in range(3): bx(sb, 'items', 0.09, 0.09, 0.05, M_at(-0.62 + 0.11 * k, 6.36, FZ + 1.0, rz=8 * k), ('petal_blue', 'crate_red', 'box_white')[k]);
    X = M_at(-2.35, 6.35, FZ); sb.add('items', p_cyl(0.24, 0.03, 18), X, cell='plastic_grey', bevel=False); sb.add('items', p_cyl(0.05, 0.72, 12), X, cell='plastic_white', bevel=False); bx(sb, 'items', 0.62, 0.42, 0.04, X @ M_at(0, 0, 0.72), 'plastic_white'); sb.add('items', S.p_rbox(0.24, 0.26, 0.26, 0.05, 2), X @ M_at(0, 0.05, 0.84), cell='plastic_white', bevel=False); sb.add('items', p_cyl(0.04, 0.05, 12), X @ M_at(0, -0.08, 0.98, rx=90), cell='screen_off', bevel=False); tb(sb, 'items', [(-0.12, -0.22, 0.76), (-0.12, -0.22, 1.22), (0.12, -0.22, 1.22), (0.12, -0.22, 0.76)], 0.010, 'chrome', X); bx(sb, 'items', 0.10, 0.05, 0.03, X @ M_at(0, -0.22, 0.90), 'plastic_black'); sb.solid_rect(-2.68, -2.02, 6.10, 6.60, 1.2, 'machine'); S.stool(sb, -2.35, 5.65, 0.55)
    # the windows: velvet steps of jewels and glasses, a picture either side
    for s_ in (-1, 1):
        X = M_at(s_ * 1.95, 0.62, FZ); r = run(sb, X @ M_at(0, 0.3, 0.5), 1.9, 0.9, 0.7); bx(sb, 'wood', 1.9, 0.72, 0.62, X); sb.solid_rect(s_ * 1.95 - 0.95, s_ * 1.95 + 0.95, 0.25, 1.0, 1.0, 'window')
        for j, (y, z) in enumerate(((-0.22, 0.62), (0.0, 0.72), (0.22, 0.82))): gput(sb, r, skin(p_box(1.86, 0.22, z - 0.60), 'vel%d' % (2 if s_ < 0 else 0)), X @ M_at(0, y, 0.615)); [(glasses(sb, X @ M_at(-0.78 + 0.223 * k, y - 0.05, z + 0.045, rz=rg.normal() * 8), C[(k * 3 + j) % 8], (k + j) % 3, True) if s_ < 0 else (bust(sb, r, X @ M_at(-0.78 + 0.223 * k, y, z + 0.015), k + j, 0.17 + 0.04 * j) if (k + j) % 2 == 0 else None)) for k in range(8)]
        pic_(sb, 'look%d' % (s_ > 0) if s_ < 0 else 'ad1', 0.70, 0.70 if s_ < 0 else 0.43, X @ M_at(0, 0.36, 1.18), frame='white')
    pic_(sb, 'ad0', 0.9, 0.55, WM(sb, 'L', 6.05) @ M_at(0, 0, FZ + 1.45), frame='wood')
    spots_(sb, [(-1.0, v, -2.7, v) for v in (1.8, 3.1, 4.4)] + [(-1.95, 1.5, -1.95, 0.6), (1.95, 1.5, 1.95, 0.6), (0.0, 2.2, 0.0, 3.0), (0.6, 5.2, 0.5, 6.4)], 1.1, 70.0); [downlight(sb, u, v, 55.0) for u, v in ((0.8, 1.7), (0.8, 3.4), (0.8, 5.1), (-1.2, 5.6), (0.0, 7.2), (-1.8, 7.2))]
    pendant(sb, -0.35, 4.95, 1.75, 'brass', 40.0); sb.spot(-1.6, 2.4, -1, 0, 'browse'); sb.spot(1.6, 2.7, 1, 0, 'browse'); sb.spot(1.6, 4.3, 1, 0, 'browse'); sb.spot(-1.6, 3.9, -1, 0, 'browse')


# ================================================================ 118: housewares
def house_mats():
    n = 118; base(n); sheet(n, SG.house_sheet); mdef(n, 'wood', 'oak', '#c8a070', 0.6); mdef(n, 'stainless', 'metal', '#dfe2e4', 0.4)
    global POT, WICK, BOWL
    POT, _ = model('pot_enamel_01', 'potenam', 512); WICK, _ = model('wicker_basket_01', 'wicker', 512); BOWL, _ = model('wooden_bowl_01', 'wbowl', 512)
    for k in ('potenam', 'wicker', 'wbowl'): mdef(n, k, k, '#ffffff', 1.0)


def pot(sb, M, R=0.12, h=0.12, cell=None, lid=True):
    a = (lambda P, X: sb.add('items', P, M @ X, cell=cell, bevel=False)) if cell else (lambda P, X: sb.add('stainless', P, M @ X, uv='tri', scale=0.5, bevel=False)); a(p_lathe([(0, 0), (R * .96, 0), (R, 0.01), (R, h), (R * 1.03, h + .004), (R * .97, h + .002), (R * .96, 0.01)], 18), M_at())
    if lid: a(p_lathe([(R * 1.02, h + .004), (R * .7, h + .022), (0.012, h + .032), (0, h + .032)], 18), M_at()); sb.add('items', p_ell(0.017, 0.017, 0.012, 8, 5), M @ M_at(0, 0, h + 0.046), cell='plastic_black', bevel=False)
    for s_ in (-1, 1): tb(sb, 'items', [(s_ * R, -0.035, h * .72), (s_ * (R + .035), -0.025, h * .76), (s_ * (R + .035), 0.025, h * .76), (s_ * R, 0.035, h * .72)], 0.006, 'plastic_black', M, 5)


def pan(sb, M, R=0.13, cell='plastic_black'):
    """a pan hanging by its handle's end (M: the hook; it hangs down, its inside to -y)"""
    X = M @ M_at(0, 0, -0.22 - R, rx=90); sb.add('items', p_lathe([(0, 0), (R * .82, 0), (R, .045), (R * .97, .045), (R * .80, .006), (0, .006)], 18), X, cell=cell, bevel=False); tb(sb, 'items', [(0, -0.03, -0.22), (0, -0.012, 0.0)], 0.011, 'wood_dark', M, 6)


def stackpile(sb, r, M, k, n, R=0.13):
    """plates in a pile: their edges, the pattern on the top one"""
    for q in range(n): sb.add('items', p_lathe([(0, 0), (R * .6, 0), (R, .014), (R, .018), (R * .6, .005), (0, .005)], 18), M @ M_at(0, 0, 0.009 * q), cell=('ceramic', 'ceramic', 'cream', 'mint', 'terracotta', 'ceramic')[k], bevel=False)
    P = p_lathe([(R * .99, .0185), (R * .6, .0055), (0, .0055)], 18); u0, v0, u1, v1 = SH.at['pl%d' % k]; P.UV = [[(u0 + (u1 - u0) * (0.5 + P.V[i][0] / R * .48), v0 + (v1 - v0) * (0.5 + P.V[i][1] / R * .48)) for i in f] for f in P.F]; gput(sb, r, P, M @ M_at(0, 0, 0.009 * (n - 1) + 0.0006))


def broom_(sb, M, c, key='items_out', mop=False):
    tb(sb, key, [(0, 0, 0.12), (0, 0, 1.32)], 0.012, c, M, 6); bx(sb, key, 0.26 if not mop else 0.12, 0.05, 0.05, M @ M_at(0, 0, 0.08), c); [bx(sb, key, 0.034, 0.045, 0.09, M @ M_at(-0.115 + 0.033 * q, 0, 0, ry=(q - 3.5) * 1.5), 'plastic_white' if mop else 'basket') for q in range(8)] if not mop else sb.add(key, p_ell(0.09, 0.09, 0.10, 10, 6), M @ M_at(0, 0, 0.06), cell='plastic_white', bevel=False)


def housewares(sb):
    n = 118; W, D = sb.P.W, sb.P.D; rg = np.random.default_rng(n); open_(sb, 1.75, 1.6, awning=['#c8553d', '#f4ecd8'], awn_proj=1.3, extra_text=None); col = ('crate_red', 'crate_blue', 'crate_green', 'crate_yellow', 'plastic_white', 'plastic_grey')
    H = [('box', 'h%d' % i, *s) for i, s in enumerate([(.30, .26, .30), (.32, .10, .30), (.22, .26, .20), (.30, .22, .20), (.26, .14, .18), (.32, .20, .26), (.20, .32, .20), (.26, .16, .26), (.28, .18, .22), (.34, .36, .16), (.09, .13, .09), (.32, .10, .24)])]
    # the left wall: pots, plates, glasses, boxes, on open shelves to the ceiling
    zs = (0.10, 0.48, 0.86, 1.20, 1.54, 1.90, 2.28); L = 4.9; M = shelf_wall(sb, 'L', 3.7, L, zs, 0.40, key='white', back='white', h=2.66, div=0.98)
    for b in range(5):
        x = -1.96 + 0.98 * b; r = run(sb, M @ M_at(x, 0, FZ), 0.97, 2.8, 0.42)
        for k, z in enumerate(zs):
            q = (b * 2 + k * 3) % 7; Z = FZ + z; rail_tags(sb, r, M @ M_at(x, 0, 0), 0.62, z, 0.40)
            if k in (0, 6) or q == 6: fill(sb, r, M, x - 0.46, x + 0.46, Z, 0.38, 0.36, H[:9] + H[11:], rg, rows=1, gap=0.04, face=(1, 2))
            elif q == 0: [pot(sb, M @ M_at(x - 0.32 + 0.31 * i, -0.2, Z, rz=rg.normal() * 8), 0.10 + 0.012 * i, 0.09 + 0.02 * i) for i in range(3)]
            elif q == 1: [stackpile(sb, r, M @ M_at(x - 0.32 + 0.30 * i, -0.2, Z), (b + i + k) % 6, 7 + (i * 3) % 5) for i in range(3)]
            elif q == 2:
                for i in range(18): X = M @ M_at(x - 0.40 + 0.09 * (i % 9) + 0.02, -0.12 - 0.10 * (i // 9), Z); sb.add('case', p_lathe([(0, 0), (0.028, 0), (0.036, 0.12), (0.033, 0.12), (0.026, 0.008), (0, 0.008)], 10), X, uv='tri', scale=1.0, bevel=False)
            elif q == 3: [(sb.add('items', p_lathe([(0, 0), (0.05, 0), (0.10, 0.075), (0.095, 0.075), (0.045, 0.008), (0, 0.008)], 16), M @ M_at(x - 0.33 + 0.22 * (i % 4), -0.2, Z + 0.018 * (i // 4)), cell=('mint', 'terracotta', 'cream', 'petal_blue')[i % 4], bevel=False)) for i in range(20)]
            elif q == 4: [sb.add('items', p_lathe([(0, 0), (0.036, 0), (0.040, 0.09), (0.036, 0.09), (0.032, 0.008), (0, 0.008)], 12), M @ M_at(x - 0.40 + 0.115 * (i % 8), -0.13 - 0.13 * (i // 8), Z), cell=('ceramic', 'petal_blue', 'terracotta', 'mint', 'ceramic_dark')[(i % 8 + k) % 5], bevel=False) for i in range(16)]
            else: [sb.add('items', S.p_rbox(0.20, 0.28, 0.075, 0.012, 1), M @ M_at(x - 0.34 + 0.225 * (i % 4), -0.2, Z + 0.078 * (i // 4)), cell=(('glass_dark', 'crate_blue', 'glass_dark', 'crate_red')[(i % 4 + k) % 4] if i < 8 else 'plastic_white'), bevel=False) for i in range(12)]
    # the right wall: pans on hooks over a run of big pots; the boards, sieves and ladles beside them
    M = WM(sb, 'R', 4.1); L = 3.7; bx(sb, 'wood', L, 0.02, 1.35, M @ M_at(0, -0.01, FZ + 1.10)); bx(sb, 'white', L, 0.44, 0.03, M @ M_at(0, -0.22, FZ + 0.80)); bx(sb, 'white', L, 0.44, 0.03, M @ M_at(0, -0.22, FZ + 0.36)); [bx(sb, 'white', 0.03, 0.44, 0.83, M @ M_at(-L / 2 + L * k / 4, -0.22, FZ)) for k in range(5)]; solid_box(sb, M, -L / 2, L / 2, 0, -0.46, 1.0, 'pots')
    for z in (2.35, 1.72): tb(sb, 'items', [(-L / 2 + 0.05, -0.06, FZ + z), (L / 2 - 0.05, -0.06, FZ + z)], 0.008, 'chrome', M, 6)
    for k in range(10): pan(sb, M @ M_at(-1.65 + 0.30 * k, -0.075, FZ + 2.34), 0.09 + 0.014 * (k % 4), ('plastic_black', 'tool_red', 'steel', 'plastic_black', 'can5')[k % 5])
    for k in range(17):
        X = M @ M_at(-1.72 + 0.165 * k, -0.07, FZ + 1.71); h = 0.26 + 0.05 * (k % 3); tb(sb, 'items', [(0, 0, 0), (0, 0, -h)], 0.0055, ('steel', 'wood_dark', 'plastic_red')[k % 3], X, 5); kk = k % 5
        sb.add('items', p_ell(0.036, 0.018, 0.045, 8, 5) if kk < 2 else p_box(0.07, 0.006, 0.09) if kk == 2 else p_ell(0.05, 0.012, 0.05, 8, 5) if kk == 3 else p_cyl(0.028, 0.10, 8), X @ M_at(0, 0, -h - 0.05 if kk != 4 else -h - 0.1), cell=('steel', 'wood_dark', 'plastic_red')[k % 3], bevel=False)
    for k in range(3): sb.add('items', S.p_rbox(0.22, 0.02, 0.34, 0.01, 1), M @ M_at(1.42 + 0.0 * k, -0.05 - 0.025 * k, FZ + 1.92, ry=2 * k), cell=('crate_wood', 'wood_dark', 'crate_wood')[k], bevel=False)
    r = run(sb, M @ M_at(0, 0, FZ), L, 1.3, 0.46); [(pot(sb, M @ M_at(-1.6 + 0.42 * k, -0.23, FZ + 0.83), 0.13 + 0.02 * (k % 3), 0.13 + 0.03 * (k % 3), None if k % 3 else ('tool_red', 'petal_blue', 'crate_green')[k // 3]) if k != 4 else sb.add('potenam', POT, M @ M_at(0.08, -0.23, FZ + 0.83), uv='own', bevel=False)) for k in range(9)]; [fill(sb, r, M, -L / 2 + 0.03 + 0.92 * k, -L / 2 + 0.9 + 0.92 * k, FZ + z, 0.42, 0.34, H[:4] + H[5:8], rg, 1, 0.05, (1, 2)) for k in range(4) for z in (0.02, 0.39)]
    # the middle: baskets full of things for ten, a table of towels, stacks of baskets and basins
    for i, (u, v) in enumerate(((-0.95, 2.2), (-0.95, 3.2))):
        bx(sb, 'white', 0.95, 0.86, 0.50, M_at(u, v, FZ)); [bx(sb, 'white', a, b, 0.24, M_at(u + x, v + y, FZ + 0.50)) for x, y, a, b in ((0, -0.42, 0.95, 0.025), (0, 0.42, 0.95, 0.025), (-0.465, 0, 0.025, 0.86), (0.465, 0, 0.025, 0.86))]; sb.solid_rect(u - 0.48, u + 0.48, v - 0.44, v + 0.44, 0.75, 'bin')
        for k in range(46): sb.add('items', (S.p_rbox(0.10, 0.07, 0.03, 0.01, 1), p_cyl(0.035, 0.06, 10), p_ell(0.05, 0.035, 0.022, 8, 5), p_box(0.17, 0.022, 0.012))[k % 4], M_at(u + rg.uniform(-0.38, 0.38), v + rg.uniform(-0.34, 0.34), FZ + 0.60 + 0.08 * rg.random(), rz=rg.uniform(0, 180), rx=rg.normal() * 18), cell=('petal_yellow', 'crate_blue', 'petal_pink', 'crate_red', 'mint', 'steel', 'plastic_white', 'crate_green')[int(rg.integers(0, 8))], bevel=False)
    X = M_at(-0.95, 2.72, FZ + 0.75); tb(sb, 'items', [(0, 0, -0.75), (0, 0, 0.62)], 0.010, 'chrome', X); pic_(sb, 'ten', 0.62, 0.385, X @ M_at(0, 0, 0.50))
    tu, tv = 0.75, 3.0; bx(sb, 'wood', 0.95, 1.9, 0.04, M_at(tu, tv, FZ + 0.72)); [bx(sb, 'wood', 0.06, 0.06, 0.72, M_at(tu + a, tv + b, FZ)) for a in (-0.42, 0.42) for b in (-0.88, 0.88)]; r = run(sb, M_at(tu, tv + 0.9, FZ + 0.5), 0.95, 0.7, 1.8); sb.solid_rect(tu - 0.48, tu + 0.48, tv - 0.96, tv + 0.96, 0.78, 'table')
    for k in range(8):
        for q in range(5 + k % 3): gput(sb, r, skin(S.p_rbox(0.36, 0.26, 0.042, 0.016, 1), 'tw%d' % ((k + q // 2) % 4), 1.0), M_at(tu - 0.23 + 0.46 * (k % 2), tv - 0.72 + 0.30 * (k // 2), FZ + 0.76 + 0.043 * q, rz=rg.normal() * 2.5))
    sb.add('wbowl', BOWL, M_at(tu - 0.22, tv + 0.62, FZ + 0.76), uv='own', bevel=False); [stackpile(sb, r, M_at(tu + 0.24, tv + 0.60, FZ + 0.76), 3, 9, 0.14)]; [sb.add('wicker', WICK, M_at(tu - 0.18 + 0.36 * k, tv - 0.3 + 0.7 * k, FZ), uv='own', bevel=False) for k in range(2)]
    for k, (u, v) in enumerate(((-1.1, 4.6), (-0.45, 4.75), (0.35, 4.75))): [sb.add('items', p_lathe([(0, 0), (0.19, 0), (0.26, 0.20), (0.275, 0.20), (0.27, 0.21), (0.25, 0.205), (0.18, 0.01)], 18), M_at(u, v, FZ + 0.045 * q), cell=col[(k + q // 3) % 6], bevel=False) for q in range(9)]; sb.solid_disc(u, v, 0.28, 0.6, 'basins')
    # the counter; behind it kettles and little machines in boxes; lamps and a clock
    counter_(sb, -0.95, 1.6, body='wood', top='white'); Mb = WM(sb, 'B', 0.0); L = 4.3
    for z in (0.10, 0.52, 0.94, 1.36, 1.78, 2.20): bx(sb, 'white', L, 0.36, 0.022, Mb @ M_at(-0.2, -0.18, FZ + z - 0.022))
    for k in range(5): bx(sb, 'white', 0.025, 0.36, 2.6, Mb @ M_at(-0.2 - L / 2 + L * k / 4, -0.18, FZ))
    r = run(sb, Mb @ M_at(-0.2, 0, FZ), L, 2.7, 0.38); [fill(sb, r, Mb, -0.2 - L / 2 + 0.03 + L / 4 * k, -0.2 - L / 2 + L / 4 * (k + 1) - 0.03, FZ + z, 0.35, 0.40, ([H[2], H[3], H[6]], [H[10]], [H[5], H[4]], [H[9], H[7]])[(k + j) % 4], rg, 1 if (k + j) % 4 != 1 else 3, 0.04, (2, 3) if (k + j) % 4 != 1 else (4, 8)) for k in range(4) for j, z in enumerate((0.10, 0.52, 0.94, 1.36, 1.78, 2.20))]; solid_box(sb, Mb, -0.2 - L / 2, -0.2 + L / 2, 0, -0.38, 2.6, 'back')
    for k in range(3): sb.add('items', p_cyl(0.05, 0.13, 12), M_at(-0.72 + 0.14 * k, 6.34, FZ + 1.0), cell=('crate_yellow', 'steel', 'crate_red')[k], bevel=False); [tb(sb, 'items', [(-0.72 + 0.14 * k, 6.34, FZ + 1.02), (-0.72 + 0.14 * k + rg.normal() * 0.03, 6.34 + rg.normal() * 0.03, FZ + 1.22)], 0.004, ('wood_dark', 'steel', 'plastic_red')[q % 3], None, 5) for q in range(6)]
    for u in (-1.6, 0.2, 2.0): tube_light(sb, u, 0.9, 7.2, 17.0, 4000)
    # the window: a set table's worth; ladders and an ironing board by the door
    r = run(sb, M_at(-1.2, 0.95, FZ), 3.4, 1.2, 0.8)
    for y, z in ((0.42, 0.42), (0.74, 0.72)): bx(sb, 'wood', 3.6, 0.32, z, M_at(-1.3, y, FZ))
    for k in range(6): X = M_at(-2.85 + 0.6 * k, 0.42, FZ + 0.42); (pot(sb, X, 0.12, 0.11, ('tool_red', None, 'petal_blue')[k % 3]) if k % 2 else stackpile(sb, r, X, k % 6, 5)); X = M_at(-2.85 + 0.6 * k, 0.74, FZ + 0.72); gput(sb, r, goods_part(*H[(k * 5) % 9]), X)
    sb.solid_rect(-3.1, 0.5, 0.25, 0.92, 1.0, 'window'); X = WM(sb, 'R', 1.6); [bx(sb, 'items', 0.40, 0.03, 1.5 - 0.1 * k, X @ M_at(-0.15 + 0.1 * k, -0.10 - 0.05 * k, FZ, rx=-3), ('petal_blue', 'plastic_white', 'plastic_grey')[k]) for k in range(3)]; solid_box(sb, X, -0.45, 0.35, 0, -0.32, 1.5, 'boards')
    sb.spot(-2.2, 3.0, -1, 0, 'browse'); sb.spot(-2.2, 4.8, -1, 0, 'browse'); sb.spot(2.15, 3.6, 1, 0, 'browse'); sb.spot(-0.1, 3.0, 1, 0, 'browse')
    # outside: brooms and mops in a tub, piles of basins and buckets, a rack to dry clothes on, chairs
    X = M_at(-2.75, -1.12, 0.0); sb.add('items_out', p_lathe([(0, 0), (0.17, 0), (0.21, 0.42), (0.20, 0.42), (0.16, 0.02)], 16), X, cell='plastic_grey', bevel=False); [broom_(sb, X @ M_at(0.10 * math.cos(k * 0.9), 0.10 * math.sin(k * 0.9), 0.05, rx=6 * math.sin(k * 0.9), ry=6 * math.cos(k * 0.9)) @ M_at(0, 0, 1.44, rx=180), col[k % 5], mop=k % 3 == 2) for k in range(7)]
    for k, (u, R) in enumerate(((-2.15, 0.24), (-1.58, 0.27), (-1.02, 0.22))): [sb.add('items_out', p_lathe([(0, 0), (R * .74, 0), (R, .22), (R * 1.05, .22), (R * 1.03, .23), (R * .96, .225), (R * .7, .01)], 18), M_at(u, -1.12, 0.055 * q), cell=col[(k * 2 + q // 2) % 6], bevel=False) for q in range(8 - k)]
    sb.solid_rect(-3.0, -0.75, -1.4, -0.86, 0.8, 'basins'); X = M_at(0.15, -1.16, 0.0); [tb(sb, 'items_out', [(s_ * 0.42, -0.20, 0), (s_ * 0.42, 0.16, 0.95)], 0.010, 'plastic_white', X, 6) for s_ in (-1, 1)]; [tb(sb, 'items_out', [(s_ * 0.42, 0.20, 0), (s_ * 0.42, -0.16, 0.95)], 0.010, 'plastic_white', X, 6) for s_ in (-1, 1)]; [tb(sb, 'items_out', [(-0.42, -0.16 + 0.053 * q, 0.95), (0.42, -0.16 + 0.053 * q, 0.95)], 0.004, 'plastic_white', X, 4) for q in range(7)]; sb.solid_rect(-0.3, 0.6, -1.4, -0.94, 0.95, 'rack')
    for k in range(6): X = M_at(3.0 - 0.30 * 0 - 0.02, -0.30 - 0.0 * k, 1.35 + 0.16 * k); sb.add('items_out', p_lathe([(0, 0), (0.09, 0), (0.13, 0.12), (0.125, 0.12), (0.085, 0.01)], 14), M_at(2.95, -0.45, 2.35 - 0.19 * k), cell=col[k % 5], bevel=False)
    tb(sb, 'items_out', [(2.95, -0.45, 2.60), (2.95, -0.45, 1.35)], 0.004, 'jute')

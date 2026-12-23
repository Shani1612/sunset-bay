"""The six street shops' fit-outs (for make_street_shops.py, whose helpers they use). Local frame: u to the right as one
faces into the shop, v into it (the glass at about 0.18, the back wall at D), z up from the floor (FZ above the
sidewalk). Outside the glass (v < 0) is the sidewalk: what stands there uses the *_out materials (the game lights it)."""
import math
import numpy as np


def register(M):
    g = globals()
    for k in dir(M):
        if not k.startswith('__') and k not in g:
            g[k] = getattr(M, k)
    M.FITOUT.update({101: (kiosk_mats, kiosk), 102: (juice_mats, juice), 103: (falafel_mats, falafel),
                     104: (bakery_mats, bakery), 105: (bikes_mats, bikes), 106: (flowers_mats, flowers)})


# ================================================================ small things
def snack_bag(sb, M, x, y, z, cell, w=0.17, h=0.25, d=0.06, lean=0.0, key='items'):
    """a pillow-shaped crisp packet standing (crimped top and bottom seams)"""
    P = loft([(0.0, w / 2, 0.006, 0, 0), (h * 0.5, w / 2 * 0.97, d / 2, 0, 0), (h, w / 2, 0.006, 0, 0)], 6)
    sb.add(key, P, M @ M_at(x, y, z, rx=lean), cell=cell, bevel=False)


def can(sb, M, x, y, z, cell, key='items', r=0.033, h=0.122):
    sb.add(key, p_cyl(r, h, 8, bottom=False), M @ M_at(x, y, z), cell=cell, bevel=False)


def bottle(sb, M, x, y, z, cell, h=0.3, r=0.04, key='items', cap='plastic_white'):
    prof = [(0, 0), (r, 0), (r, h * 0.55), (r * 0.9, h * 0.68), (r * 0.42, h * 0.86), (r * 0.36, h * 0.94), (0, h * 0.94)]
    sb.add(key, p_lathe(prof, 6), M @ M_at(x, y, z), cell=cell, bevel=False)
    sb.add(key, p_cyl(r * 0.4, h * 0.06, 6, bottom=False), M @ M_at(x, y, z + h * 0.94), cell=cap, bevel=False)
    sb.add(key, p_cyl(r * 1.003, h * 0.22, 6, top=False, bottom=False), M @ M_at(x, y, z + h * 0.22), cell='tagw', bevel=False)


def bar_stool(sb, u, v, h=0.75, seat='wood', key='black'):
    sb.add(key, p_cyl(0.2, 0.012, 16), M_at(u, v, FZ))
    sb.add(key, p_cyl(0.025, h - 0.05, 8), M_at(u, v, FZ + 0.012))
    sb.add(key, p_tube([(u + 0.16 * math.cos(a), v + 0.16 * math.sin(a), FZ + 0.28) for a in np.linspace(0, 2 * math.pi, 13)], 0.008, 5, caps=False), bevel=False)
    sb.add(seat, p_cyl(0.18, 0.045, 18), M_at(u, v, FZ + h - 0.045), grain=0)
    sb.solid_disc(u, v, 0.21, h, 'stool', 8)


def zinc_bucket(sb, M, x, y, z, r=0.15, h=0.3, key='items', cell='zinc'):
    prof = [(0, 0), (r * 0.78, 0), (r, h), (r - 0.006, h), (r * 0.78 - 0.006, 0.01)]
    sb.add(key, p_lathe(prof, 14), M @ M_at(x, y, z), cell=cell, bevel=False)
    sb.add(key, p_cyl(r * 0.96, 0.004, 14, bottom=False), M @ M_at(x, y, z + h * 0.7), cell='glass_dark', bevel=False)


FLOWER = {'rose': (0.035, 0.03), 'tulip': (0.028, 0.045), 'daisy': (0.045, 0.012), 'sun': (0.11, 0.025), 'carn': (0.032, 0.028)}


def flower_bunch(sb, M, x, y, z, n, cells, h, spread, seed, kind='rose', key='items', leaves='leaves', greens=0.4):
    """n stems from (x, y, z) fanning out to heads at about h; each head a small ellipsoid (a rose, a tulip, a
    carnation) or a flat disc with a dark centre (daisy, sunflower); some leaves on the stems"""
    rg = np.random.default_rng(seed); r, t = FLOWER[kind]
    for k in range(n):
        a = rg.random() * 2 * math.pi; rr = spread * math.sqrt(rg.random())
        top = Vector((x + math.cos(a) * rr, y + math.sin(a) * rr, z + h * (0.85 + 0.3 * rg.random())))
        base = Vector((x + math.cos(a) * rr * 0.15, y + math.sin(a) * rr * 0.15, z))
        mid = base.lerp(top, 0.5) + Vector((0, 0, 0.02))
        sb.add(key, p_tube([tuple(base), tuple(mid), tuple(top)], 0.004, 4, caps=False), M, cell='stem', bevel=False)
        c = cells[int(rg.integers(0, len(cells)))]
        if kind in ('daisy', 'sun'):
            sb.add(key, p_cyl(r, t, 8, r2=r * 0.85), M @ M_at(*top, rx=rg.normal() * 20, ry=rg.normal() * 20), cell=c, bevel=False)
            sb.add(key, p_ell(r * 0.38, r * 0.38, t * 0.5, 6, 2), M @ M_at(top.x, top.y, top.z + t * 0.6), cell='sunflower_c' if kind == 'sun' else 'petal_yellow', bevel=False)
        else:
            sb.add(key, p_ell(r, r, t, 6, 3), M @ M_at(*top, rz=rg.random() * 360), cell=c, bevel=False)
        if rg.random() < greens:
            p = base.lerp(top, 0.55 + 0.2 * rg.random())
            sb.add(leaves, leaf_part(0.09, 0.035, droop=0.3), M @ M_at(*p, rz=math.degrees(a) + 40, ry=-20), cell='foliage', bevel=False)


def hanging_plant(sb, u, v, drop=0.9, seed=0, key='items', leaves='leaves'):
    """a pot on three cords from the ceiling, a trailing plant spilling down"""
    rg = np.random.default_rng(seed); zp = CZ - drop
    for k in range(3):
        a = 2 * math.pi * k / 3
        sb.add(key, p_tube([(u, v, CZ), (u + 0.12 * math.cos(a), v + 0.12 * math.sin(a), zp + 0.16)], 0.003, 4, caps=False), cell='jute', bevel=False)
    sb.add(key, p_lathe([(0, 0), (0.08, 0), (0.13, 0.16), (0.125, 0.16), (0.075, 0.01)], 12), M_at(u, v, zp), cell='terracotta', bevel=False)
    for k in range(7):
        a = rg.random() * 2 * math.pi; L = 0.25 + 0.45 * rg.random()
        P = [(u + math.cos(a) * 0.1 * (1 + t * 1.2), v + math.sin(a) * 0.1 * (1 + t * 1.2), zp + 0.16 - L * t * t + 0.05 * (1 - t)) for t in np.linspace(0, 1, 5)]
        sb.add(key, p_tube(P, 0.003, 3, caps=False), cell='stem', bevel=False)
        for j in range(5):
            p = P[min(4, j + 1)]
            sb.add(leaves, leaf_part(0.07, 0.05, droop=0.2), M_at(*p, rz=rg.random() * 360, ry=-40 + 30 * rg.random()), cell='leaf', bevel=False)


def big_leaf_plant(sb, u, v, h=1.4, seed=3, pot='pot_black', key='items', leaves='leaves', solid=True):
    """a monstera-like plant: big split leaves on long stalks from a wide pot"""
    rg = np.random.default_rng(seed)
    sb.add(key, p_lathe([(0, 0), (0.2, 0), (0.24, 0.42), (0.23, 0.42), (0.19, 0.02)], 18), M_at(u, v, FZ), cell=pot, bevel=False)
    sb.add(key, p_cyl(0.22, 0.004, 18, bottom=False), M_at(u, v, FZ + 0.38), cell='soil', bevel=False)
    for k in range(9):
        a = rg.random() * 2 * math.pi; L = h * (0.55 + 0.45 * rg.random()); lean = 0.25 + 0.35 * rg.random()
        tip = (u + math.cos(a) * lean, v + math.sin(a) * lean, FZ + 0.4 + L * 0.75)
        sb.add(key, p_tube([(u, v, FZ + 0.38), (u + math.cos(a) * lean * 0.4, v + math.sin(a) * lean * 0.4, FZ + 0.4 + L * 0.5), tip], 0.008, 5, caps=False), cell='stem', bevel=False)
        sb.add(leaves, leaf_part(0.42, 0.34, droop=0.25, nt=5, ns=4), M_at(*tip, rz=math.degrees(a), ry=10 + 20 * rg.random()), cell='leaf_dark' if k % 2 else 'leaf', bevel=False)
    if solid:
        sb.solid_disc(u, v, 0.27, h, 'plant')


def menu_board(sb, M, x, y, z, w, h, lines, bg='#151515', fg='#f6efe0', key='signs', font=None):
    hand_sign(sb, M, x, y, z, w, h, lines, bg=bg, fg=fg, key=key, font=font or F_SIGN)


# ================================================================ 101: the kiosk (פיצוצייה)
def kiosk_mats():
    n = 101
    common_mats(n, wall_tex='stucco', wall_col='#f1ede4', floor=('terrazzo', '#f2eee6'), board='#c8102e', letters='#fff7e6')
    mdef(n, 'shelfw', 'metal', '#ececec', 0.3)
    mdef(n, 'white', 'metal', '#efefef', 0.2)
    mdef(n, 'white_out', 'metal', '#efefef', 0.2, lm=False)
    mdef(n, 'wood', 'plywood', '#ffffff', 0.6)
    mdef(n, 'redlam', 'metal', '#b5121b', 0.2)
    mdef(n, 'glow', None, '#f2f9ff', lit='#f2f9ff')
    mdef(n, 'glowsign', None, '#1d4ed8', lit='#2a5cff')
    mdef(n, 'screen', None, '#bfe0ff', lit='#bfe0ff')
    mdef(n, 'neon_pink', None, '#ff3fa4', lit='#ff3fa4')
    mdef(n, 'neon_blue', None, '#38d6ff', lit='#38d6ff')
    mdef(n, 'neon_yel', None, '#ffd23a', lit='#ffd23a')
    mdef(n, 'case_out', None, '#e6f0f0', glass=True, alpha=0.15)


def fill_snacks(sb, rg, kinds=('bag', 'bag', 'can', 'box')):
    def cb(Mw, x0, z, L, depth):
        k = kinds[int(rg.integers(0, len(kinds)))]
        x = x0 + 0.06
        if k == 'bag':
            c = 'snack%d' % rg.integers(0, 8); w = 0.15 + 0.05 * rg.random(); h = 0.22 + 0.08 * rg.random()
            while x < x0 + L - w:
                if rg.random() < 0.12:
                    c = 'snack%d' % rg.integers(0, 8)
                for row in range(2):
                    snack_bag(sb, Mw, x + w / 2, -0.07 - row * 0.13, z, c, w, h, 0.055, lean=-6 - 8 * rg.random())
                x += w + 0.015
        elif k == 'can':
            c = 'can%d' % rg.integers(0, 8)
            while x < x0 + L - 0.07:
                if rg.random() < 0.1:
                    c = 'can%d' % rg.integers(0, 8)
                for row in range(3):
                    can(sb, Mw, x + 0.035, -0.06 - row * 0.09, z, c)
                x += 0.072
        else:
            while x < x0 + L - 0.14:
                c = 'candy%d' % rg.integers(0, 4); w = 0.12 + 0.06 * rg.random(); hh = 0.14 + 0.1 * rg.random()
                sb.add('items', p_box(w, 0.26, hh), Mw @ M_at(x + w / 2, -0.17, z), cell=c)
                x += w + 0.02
        # (the shelf's price strip)
        sb.add('items', p_box(L, 0.004, 0.035), Mw @ M_at(0, -depth - 0.003 + 0.0, z - 0.04), cell='tagw', bevel=False)
    return cb


def fill_fridge(sb, rg):
    def cb(Mw, x0, L, z, depth):
        k = int(rg.integers(0, 3)); x = x0 + 0.05
        while x < x0 + L - 0.07:
            if k == 0:
                c = 'can%d' % rg.integers(0, 8)
                for row in range(4):
                    can(sb, Mw, x + 0.034, -0.08 - row * 0.09 - 0.1, z, c)
                x += 0.071
            else:
                c = ['bottle_water', 'bottle_cola', 'bottle_orange', 'bottle_green'][int(rg.integers(0, 4))]
                for row in range(3):
                    bottle(sb, Mw, x + 0.042, -0.1 - row * 0.11 - 0.1, z, c, h=0.3 if k == 1 else 0.24, r=0.04 if k == 1 else 0.035,
                           cap='plastic_red' if c == 'bottle_cola' else 'plastic_white')
                x += 0.088
    return cb


def kiosk(sb):
    n = 101; P = sb.P; W, D = P.W, P.D; rg = np.random.default_rng(101)
    st_shell(sb, 'floor', 'wall', 'ceiling')
    st_front(sb, 1.75, 1.4)
    st_facade(sb, '#c8102e', '#fff7e6', font=F_DISP, awning=['#c8102e', '#c8102e', '#f4ead8'], awn_proj=1.0,
              neon=[('פתוח', -2.0, 1.85, 0.26, 'neon_pink'), ('24/7', -0.6, 1.95, 0.22, 'neon_blue')])
    # left wall: snacks floor to ceiling
    levels = [0.1, 0.46, 0.82, 1.18, 1.54, 1.9, 2.26, 2.62]
    wall_shelves(sb, 'L', 0.45, D - 0.45, 0.4, levels, 'shelfw', 'black', z_top=3.0, cb=fill_snacks(sb, rg))
    # right wall: three glowing drinks fridges, a newspaper stand nearer the glass
    fridge(sb, 'R', 3.7, 3, fill_fridge(sb, rg), body='white', sign='שתייה קרה')
    Mr = WM(sb, 'R', 1.45)
    for k, z in enumerate((0.35, 0.75, 1.15)):
        sb.add('shelfw', p_box(0.8, 0.34, 0.02), Mr @ M_at(0, -0.17, FZ + z, rx=-12), grain=0)
        for j in range(4):
            sb.add('items', p_box(0.19, 0.01, 0.28), Mr @ M_at(-0.3 + j * 0.2, -0.2, FZ + z + 0.02, rx=-22), cell='news%d' % ((j + k) % 4), bevel=False)
    sb.add('black', p_box(0.82, 0.03, 1.4), Mr @ M_at(0, -0.015, FZ))
    solid_box(sb, Mr, -0.42, 0.42, 0, -0.38, 1.4, 'rack')
    # the centre: a double-sided gondola of crisps
    gu0, gu1, gv0, gv1 = -0.95, -0.35, 1.55, 3.75
    box_parts(sb, 'shelfw', gu0, gu1, gv0, gv1, FZ, FZ + 0.12)
    box_parts(sb, 'shelfw', (gu0 + gu1) / 2 - 0.02, (gu0 + gu1) / 2 + 0.02, gv0, gv1, FZ, FZ + 1.6)
    for side in (-1, 1):
        Mg = M_at((gu0 + gu1) / 2, (gv0 + gv1) / 2, 0, rz=90 if side > 0 else -90)
        for z in (0.12, 0.5, 0.88, 1.26):
            sb.add('shelfw', p_box(gv1 - gv0, 0.28, 0.02), Mg @ M_at(0, 0.14 - 0.28, FZ + z), grain=0)
            fill_snacks(sb, rg, ('bag', 'bag', 'box'))(Mg @ M_at(0, 0.28 - 0.28, 0), -(gv1 - gv0) / 2, FZ + z + 0.02, gv1 - gv0, 0.28)
    sb.solid_rect(gu0 - 0.02, gu1 + 0.02, gv0 - 0.02, gv1 + 0.02, 1.6, 'gondola')
    # the counter at the back, the seller behind it; candy racks on its front, the till, gum, a tip jar
    cu0, cu1, cv0, cv1 = -2.15, 0.95, 5.05, 5.65
    counter_box(sb, cu0, cu1, cv0, cv1, 1.0, body='redlam', top='marble')
    for k in range(3):
        Mf = M_at(-0.6, cv0 - 0.12 - k * 0.0, FZ + 0.25 + k * 0.24)
        sb.add('shelfw', p_box(2.4, 0.2, 0.015), Mf, grain=0)
        x = -1.15
        while x < 1.15:
            c = 'candy%d' % rg.integers(0, 4); w = 0.09 + 0.05 * rg.random()
            sb.add('items', p_box(w, 0.14, 0.12 + 0.05 * rg.random()), Mf @ M_at(x + w / 2, 0, 0.015), cell=c)
            x += w + 0.012
    sb.solid_rect(cu0 - 0.25, cu1 + 0.25, cv0 - 0.24, cv0, 0.95, 'candy')
    till(sb, 0.35, 5.35, 180)
    for k in range(4):
        sb.add('items', p_box(0.18, 0.12, 0.08), M_at(-1.6 + k * 0.22, 5.2, FZ + 1.0, rz=rg.normal() * 6), cell='candy%d' % k)
        for j in range(5):
            sb.add('items', p_ell(0.012, 0.012, 0.012, 6, 3), M_at(-1.6 + k * 0.22 + rg.normal() * 0.04, 5.2 + rg.normal() * 0.03, FZ + 1.08), cell='candy%d' % ((k + j) % 4), bevel=False)
    sb.add('case', p_lathe([(0, 0), (0.07, 0), (0.07, 0.16), (0.05, 0.18), (0, 0.18)], 12), M_at(-0.4, 5.25, FZ + 1.0), uv='tri', scale=1.0, bevel=False)
    sb.add('items', p_box(0.3, 0.18, 0.22), M_at(-0.95, 5.45, FZ + 1.0), cell='lighter')
    # behind the seller: cabinets and shelves of chargers, batteries, sweets in jars
    Mb = WM(sb, 'B', -0.6)
    sb.add('redlam', p_box(3.6, 0.5, 0.9), Mb @ M_at(0, -0.25, FZ), grain=0)
    sb.add('marble', p_box(3.62, 0.52, 0.03), Mb @ M_at(0, -0.26, FZ + 0.9), grain=0)
    for z in (1.35, 1.75, 2.15, 2.55):
        sb.add('shelfw', p_box(3.6, 0.3, 0.02), Mb @ M_at(0, -0.15, FZ + z), grain=0)
        x = -1.72; run = 0                        # (cigarettes in their plain packs, two high; dry goods on the top shelf)
        while x < 1.70:
            if z < 2.5:
                if run <= 0: c = 'cig%d' % rg.integers(0, 6); run = int(rg.integers(3, 7))
                for j in range(3 if z > 2 else 2):
                    if rg.random() < 0.94: sb.add('items', p_box(0.056, 0.024, 0.088), Mb @ M_at(x + 0.029, -0.262, FZ + z + 0.021 + j * 0.089, rz=rg.normal() * 1.5), cell=c, bevel=False)
                x += 0.060; run -= 1
            else:
                w = 0.13 + 0.05 * rg.random(); sb.add('items', p_box(w, 0.10, 0.20 + 0.06 * rg.random()), Mb @ M_at(x + w / 2, -0.17, FZ + z + 0.021, rz=rg.normal() * 4), cell='groc%d' % rg.integers(0, 10), bevel=False); x += w + 0.02
        sb.add('items', p_box(3.5, 0.004, 0.04), Mb @ M_at(0, -0.303, FZ + z - 0.018), cell='tagw', bevel=False)
    for k in range(5):
        sb.add('case', p_lathe([(0, 0), (0.06, 0), (0.06, 0.2), (0.05, 0.22), (0, 0.22)], 10), Mb @ M_at(-1.4 + k * 0.6, -0.25, FZ + 0.93), uv='tri', scale=1.0, bevel=False)
        sb.add('items', p_cyl(0.055, 0.12, 10), Mb @ M_at(-1.4 + k * 0.6, -0.25, FZ + 0.94), cell='candy%d' % (k % 4), bevel=False)
    solid_box(sb, Mb, -1.8, 1.8, 0, -0.52, 2.8, 'backbar')
    # lights: fluorescent battens (4000 K), a downlight over the counter
    tube_light(sb, -1.75, 0.8, D - 0.6, 26.0, 4000)
    tube_light(sb, 0.95, 0.8, D - 0.6, 26.0, 4000)
    downlight(sb, -0.6, 5.35, 50.0, cz=CZ - 0.05)
    # outside: an ice-cream chest, crates of bottles, two plastic chairs where the owner sits
    Mo = M_at(-1.55, -0.55, 0)
    sb.add('white_out', p_rbox(1.15, 0.62, 0.82, 0.03, 2), Mo @ M_at(0, 0, -0.15 + 0.15), bevel=False)
    sb.add('case_out', quad((-0.55, -0.29, 0.83), (0.55, -0.29, 0.83), (0.55, 0.29, 0.83), (-0.55, 0.29, 0.83)), Mo, uv='tri', scale=1.0, bevel=False)
    for j in range(8):
        sb.add('items_out', p_box(0.14, 0.09, 0.06), Mo @ M_at(-0.45 + j * 0.13, rg.normal() * 0.1, 0.72), cell='candy%d' % (j % 4))
    solid_box(sb, Mo, -0.6, 0.6, -0.33, 0.33, 0.85, 'freezer')
    for k in range(3):
        Mc = M_at(-0.4, -0.45, k * 0.27)
        crate(sb, Mc, 0.42, 0.32, 0.26, ['crate_yellow', 'crate_blue', 'crate_red'][k], key='items_out')
        for i in range(4):
            for j in range(3):
                bottle(sb, Mc, -0.15 + i * 0.1, -0.1 + j * 0.1, 0.01, 'bottle_green' if k == 1 else 'bottle_cola', 0.24, 0.032, key='items_out')
    sb.solid([(-0.62, -0.62), (-0.18, -0.62), (-0.18, -0.28), (-0.62, -0.28)], 0.85, 'crates')
    plastic_chair(sb, -2.65, -0.5, (0.3, -1))
    plastic_chair(sb, 2.75, -0.55, (-0.3, -1))
    # people: the seller, the queue, where they look
    sb.spot(-0.6, 6.25, 0, -1, 'counter')
    for k, (u, v) in enumerate(((0.15, 4.55), (0.55, 3.85), (0.85, 3.15))):
        sb.spot(u, v, -0.2 if k == 0 else 0, 1, 'queue')
    sb.spot(1.75, 3.6, 1, 0, 'browse'); sb.spot(-2.05, 2.4, -1, 0, 'browse'); sb.spot(-2.05, 4.3, -1, 0, 'browse'); sb.spot(0.05, 2.6, -1, 0, 'browse')


# ================================================================ 102: the juice bar (דוכן מיצים)
def juice_mats():
    n = 102
    common_mats(n, wall_tex='plaster2', wall_col='#f6cf7e', floor=('sqtiles', '#eef2e6'), board='#1f7a4a', letters='#fff3c4')
    MATDEF[n]['kneewall'] = (MATDEF[n]['kneewall'][0], dict(MATDEF[n]['kneewall'][1], colour='#4fb07a'))
    mdef(n, 'wtiles', 'wtiles', '#ffffff', 0.8)
    mdef(n, 'wood', 'woodt', '#ffffff', 0.7)
    mdef(n, 'wood_out', 'woodt', '#ffffff', 0.7, lm=False)
    mdef(n, 'glow', None, '#f2f9ff', lit='#f2f9ff')
    mdef(n, 'glowsign', None, '#26a65b', lit='#3ccf72')
    mdef(n, 'juice', None, '#f39a1e', glass=True, alpha=0.75)
    mdef(n, 'screen', None, '#bfe0ff', lit='#bfe0ff')


def crate_stand(sb, u0, u1, v0, v1, tiers, fruit, rg, key='items', wood='wood', out=False, tags=None):
    """a stepped stand of tilted crates of fruit: tiers rows from the front (low) to the back (high)"""
    L = u1 - u0; dep = (v1 - v0) / tiers
    for t in range(tiers):
        z = 0.25 + t * 0.3; vm = v0 + dep * (t + 0.5)
        sb.add(wood, p_box(L, dep, 0.03), M_at((u0 + u1) / 2, vm, FZ + z - 0.03), grain=0)
        for x in (u0 + 0.03, u1 - 0.03):
            sb.add(wood, p_box(0.04, 0.04, z), M_at(x, v0 + dep * (t + 1) - 0.03, FZ))
        nc = max(1, int(L / 0.52))
        for c in range(nc):
            cu = u0 + L * (c + 0.5) / nc; Mc = M_at(cu, vm, FZ + z, rx=-10)
            fr = fruit[(t * nc + c) % len(fruit)]
            crate(sb, Mc, L / nc - 0.04, dep - 0.04, 0.14, 'crate_wood' if (c + t) % 3 else 'crate_green', wood=(c + t) % 3 != 0, key=key)
            r = {'banana': 0.05, 'pineapple': 0.07, 'melon': 0.08, 'watermelon': 0.1, 'grape_green': 0.03, 'grape_red': 0.03, 'carrot': 0.025,
                 'lime': 0.028, 'mint': 0.04, 'ginger': 0.03, 'kiwi': 0.032}.get(fr, 0.042)
            fruit_pile(sb, Mc, L / nc - 0.07, dep - 0.07, 0.01, r, [fr], int(rg.integers(0, 1e6)), layers=2 if r < 0.06 else 1, key=key)
            if tags:
                tx = tags[(t * nc + c) % len(tags)]
                if tx:
                    hand_sign(sb, Mc, 0, -(dep - 0.04) / 2 - 0.01, 0.16, 0.16, 0.1, [tx], bg='#f4efe2', fg='#1a1a1a', key='signs_out' if out else 'signs', tilt=-15)
    sb.solid_rect(u0, u1, v0, v1, 0.25 + tiers * 0.3, 'stand')


def citrus_press(sb, u, v, yaw):
    """a juicer (an automatic citrus press): a steel body, a clear hopper of oranges on top, a spout, a cup"""
    M = M_at(u, v, FZ + 1.0, rz=yaw)
    sb.add('steel', p_rbox(0.42, 0.36, 0.55, 0.03, 2), M, bevel=False)
    sb.add('case', p_cyl(0.16, 0.3, 14, r2=0.2), M @ M_at(0, -0.02, 0.55), uv='tri', scale=1.0, bevel=False)
    fruit_pile(sb, M @ M_at(0, -0.02, 0.56), 0.28, 0.28, 0.0, 0.04, ['orange'], 7, layers=3)
    sb.add('steel', p_cyl(0.02, 0.1, 8), M @ M_at(0, -0.2, 0.18, rx=90), bevel=False)
    sb.add('case', p_lathe([(0, 0), (0.035, 0), (0.042, 0.11), (0, 0.11)], 10), M @ M_at(0, -0.24, 0.0), uv='tri', scale=1.0, bevel=False)
    sb.add('items', p_cyl(0.037, 0.08, 10), M @ M_at(0, -0.24, 0.005), cell='juice_orange', bevel=False)
    sb.add('items', p_box(0.36, 0.06, 0.12), M @ M_at(0, 0.21, 0.02), cell='peel' if 'peel' in S.CELL else 'orange')


def blender_jug(sb, u, v, cell):
    sb.add('items', p_box(0.16, 0.18, 0.18), M_at(u, v, FZ + 1.0), cell='plastic_black')
    sb.add('case', p_lathe([(0, 0), (0.06, 0), (0.075, 0.22), (0, 0.22)], 10), M_at(u, v, FZ + 1.18), uv='tri', scale=1.0, bevel=False)
    sb.add('items', p_cyl(0.06, 0.12, 10, r2=0.068), M_at(u, v, FZ + 1.185), cell=cell, bevel=False)
    sb.add('items', p_cyl(0.078, 0.03, 10), M_at(u, v, FZ + 1.4), cell='plastic_black', bevel=False)


def banana_bunch(sb, M, x, y, z, seed, key='items'):
    rg = np.random.default_rng(seed)
    sb.add(key, p_tube([(x, y, z), (x, y, z - 0.08)], 0.012, 5), M, cell='stem', bevel=False)
    for k in range(7):
        a = 2 * math.pi * k / 7 + rg.random() * 0.3
        P = [(x + math.cos(a) * 0.03 * t * 4, y + math.sin(a) * 0.03 * t * 4, z - 0.08 - 0.14 * t + 0.1 * t * t) for t in np.linspace(0, 1, 5)]
        P = [(px + math.cos(a) * 0.06 * t, py + math.sin(a) * 0.06 * t, pz) for (px, py, pz), t in zip(P, np.linspace(0, 1, 5))]
        sb.add(key, limb(P, [0.01, 0.017, 0.018, 0.016, 0.008], 6), M, cell='banana', bevel=False)


def juice(sb):
    n = 102; P = sb.P; W, D = P.W, P.D; rg = np.random.default_rng(102)
    st_shell(sb, 'floor', 'wall', 'ceiling', wall_b='wtiles')
    st_front(sb, 1.65, 1.3, open_span=(-2.95, -0.55), ledge='wood')
    st_facade(sb, '#1f7a4a', '#fff3c4', font=F_DISP, awning=['#1f7a4a', '#f4f1e4'], awn_proj=1.35)
    # the work counter behind the open counter: the press, blenders, jugs, cups, cut fruit
    counter_box(sb, -2.95, -0.55, 0.5, 1.1, 1.0, body='wtiles', top='wood')
    citrus_press(sb, -2.3, 0.8, 180)
    blender_jug(sb, -1.55, 0.78, 'juice_green'); blender_jug(sb, -1.25, 0.78, 'juice_red')
    for k, c in enumerate(('juice_orange', 'juice_carrot', 'juice_green')):
        sb.add('case', p_lathe([(0, 0), (0.07, 0), (0.07, 0.24), (0.05, 0.27), (0, 0.27)], 12), M_at(-0.95 + k * 0.0, 0.62 + k * 0.17, FZ + 1.0), uv='tri', scale=1.0, bevel=False)
        sb.add('items', p_cyl(0.066, 0.2, 12), M_at(-0.95, 0.62 + k * 0.17, FZ + 1.005), cell=c, bevel=False)
    takeaway_stack(sb, -1.85, 0.62, FZ + 1.0, 12); takeaway_stack(sb, -1.75, 0.62, FZ + 1.0, 9)
    sb.add('wood', p_box(0.36, 0.24, 0.025), M_at(-2.7, 0.95, FZ + 1.0), grain=0)
    for k in range(5):
        sb.add('items', p_ell(0.04, 0.04, 0.025, 8, 3), M_at(-2.8 + k * 0.05, 0.95, FZ + 1.025), cell='orange', bevel=False)
    crate(sb, M_at(-2.62, 1.45, FZ, rz=8), 0.5, 0.36, 0.28, 'crate_green')
    fruit_pile(sb, M_at(-2.62, 1.45, FZ, rz=8), 0.44, 0.3, 0.02, 0.042, ['orange'], 11, 3)
    sb.solid_rect(-2.9, -2.34, 1.25, 1.66, 0.4, 'crate')
    # the chalk menu over the open counter (left wall, high), prices hand written
    Ml = WM(sb, 'L', 1.6)
    menu_board(sb, Ml, 0, -0.02, FZ + 1.75, 1.9, 1.2, [('מיצים טבעיים', 0.34), 'תפוזים 12', 'גזר תפוז ג׳ינג׳ר 16', 'רימונים 22', 'לימונענע 14', 'שייק בננה תמר 20'],
               bg='#1e2a22', fg='#f4f1e8', font=F_HAND)
    # the right wall: a stepped stand of fruit crates the whole way back; prices on cards
    crate_stand(sb, W / 2 - 1.0, W / 2 - 0.05, 1.3, 5.9, 1, ['orange', 'pomegranate', 'apple_red', 'mango', 'grapefruit', 'lime', 'apple_green', 'kiwi'], rg) if False else None
    Mr = M_at(W / 2 - 0.55, 3.6, 0, rz=90)
    for t in range(3):
        z = 0.3 + t * 0.32; vv = 0.3 - t * 0.28
        sb.add('wood', p_box(4.4, 0.3, 0.03), Mr @ M_at(0, vv, FZ + z - 0.03), grain=0)
        for c in range(8):
            Mc = Mr @ M_at(-1.925 + c * 0.55, vv, FZ + z, rx=-12)
            fr = ['orange', 'pomegranate', 'apple_red', 'mango', 'grapefruit', 'lime', 'apple_green', 'kiwi', 'carrot', 'beet', 'avocado', 'mandarin'][(t * 8 + c) % 12]
            crate(sb, Mc, 0.5, 0.28, 0.13, 'crate_wood', wood=True)
            fruit_pile(sb, Mc, 0.45, 0.24, 0.01, 0.038 if fr not in ('carrot', 'beet') else 0.03, [fr], t * 31 + c, 2)
            if (t * 8 + c) % 3 == 0:
                price = ['5.90', '9.90', '7.90', '12.90', '6.90', '14.90'][(t + c) % 6]
                hand_sign(sb, Mc, 0, -0.15, 0.15, 0.15, 0.09, [price], bg='#f6f1e4', fg='#b01818', tilt=-20)
    for k in range(3):
        sb.add('wood', p_box(0.05, 0.9, 0.05), Mr @ M_at(-2.2 + k * 2.2, 0.0, FZ))
    sb.solid_rect(W / 2 - 1.0, W / 2, 1.35, 5.85, 1.3, 'stand')
    # the back wall: bananas and net bags hanging from a rail; a juice fridge on the left
    Mb = WM(sb, 'B', 0.9)
    sb.add('steel', p_tube([(-1.2, -0.25, FZ + 2.4), (1.2, -0.25, FZ + 2.4)], 0.015, 6), Mb, bevel=False)
    for k in range(5):
        banana_bunch(sb, Mb, -1.0 + k * 0.5, -0.25, FZ + 2.38, 50 + k)
    for k in range(3):
        sb.add('items', p_ell(0.13, 0.1, 0.18, 10, 6), Mb @ M_at(-0.75 + k * 0.5, -0.12, FZ + 1.6), cell='orange', bevel=False)
    def fj(Mw, x0, L, z, depth):
        x = x0 + 0.05
        while x < x0 + L - 0.08:
            c = ['bottle_orange', 'bottle_green', 'juice_red', 'juice_carrot'][int(rg.integers(0, 4))]
            for row in range(3):
                bottle(sb, Mw, x + 0.04, -0.12 - row * 0.11 - 0.1, z, c, 0.26, 0.038, cap='plastic_green')
            x += 0.085
    fridge(sb, 'L', 4.2, 2, fj, body='wood', sign='סחוט טרי')
    # baskets of fruit hanging from the ceiling, a mint and ginger crate by the counter
    for k, (u, v) in enumerate(((-1.6, 2.3), (0.2, 2.6), (-0.6, 4.5))):
        for j in range(3):
            a = 2 * math.pi * j / 3
            sb.add('items', p_tube([(u, v, CZ), (u + 0.18 * math.cos(a), v + 0.18 * math.sin(a), CZ - 0.6)], 0.003, 4, caps=False), cell='jute', bevel=False)
        sb.add('items', p_lathe([(0, 0), (0.15, 0.02), (0.22, 0.14), (0.215, 0.14), (0.145, 0.03)], 14), M_at(u, v, CZ - 0.75), cell='basket', bevel=False)
        fruit_pile(sb, M_at(u, v, CZ - 0.73), 0.3, 0.3, 0.0, 0.04, [['lemon', 'apple_green', 'mandarin'][k]], 70 + k, 2)
    # light: warm pendants over the counter, a batten down the shop
    for u in (-2.3, -1.2):
        pendant(sb, u, 0.85, 2.2, 'black', 40.0)
    tube_light(sb, 0.0, 1.6, D - 0.6, 22.0, 4000)
    downlight(sb, 2.1, 2.4, 50.0, cz=CZ - 0.04); downlight(sb, 2.1, 4.6, 50.0, cz=CZ - 0.04)
    # outside: a stand of crates in front of the glass, hand-written prices, bananas under the awning, a stool
    Mo = M_at(0.22, -0.48, 0)
    for k, fr in enumerate(['orange', 'pomegranate', 'grapefruit']):
        Mc = Mo @ M_at(-0.5 + k * 0.5, 0, 0.45, rx=-8)
        crate(sb, Mc, 0.46, 0.4, 0.15, 'crate_wood', wood=True, key='items_out')
        fruit_pile(sb, Mc, 0.4, 0.34, 0.01, 0.042, [fr], 200 + k, 2, key='items_out')
        hand_sign(sb, Mc, 0, -0.21, 0.16, 0.18, 0.11, [['3 ק״ג 10', '2 ב-15', '4.90'][k]], bg='#f4efe2', fg='#1a1a1a', key='signs_out', tilt=-15)
    sb.add('wood_out', p_box(1.6, 0.5, 0.04), Mo @ M_at(0, 0, 0.41), grain=0)
    for x in (-0.75, 0.75):
        for y in (-0.2, 0.2):
            sb.add('wood_out', p_box(0.04, 0.04, 0.41), Mo @ M_at(x, y, 0))
    sb.solid([(-0.6, -0.75), (1.04, -0.75), (1.04, -0.2), (-0.6, -0.2)], 0.9, 'stand')
    for k in range(3):
        banana_bunch(sb, M_at(0, 0, 0), -2.6 + k * 0.6, -1.15, 2.12, 90 + k, key='items_out')
    bar_stool(sb, -2.45, -0.6, 0.75, seat='wood_out', key='steel_out')
    sb.spot(-2.45, -0.6, 0, 1, 'seat')
    # people: the seller behind the open counter, the queue on the sidewalk, browsing inside
    sb.spot(-1.75, 1.55, 0, -1, 'counter')
    for k, (u, v) in enumerate(((-1.5, -0.75), (-1.35, -1.45), (-1.15, -2.1))):
        sb.spot(u, v, 0, 1, 'queue')
    sb.spot(1.7, 2.5, 1, 0, 'browse'); sb.spot(1.7, 4.4, 1, 0, 'browse'); sb.spot(-1.9, 4.2, -1, 0, 'browse')


# ================================================================ 103: falafel and shawarma
def falafel_mats():
    n = 103
    common_mats(n, wall_tex='subway', wall_col='#f6f4ee', floor=('antiskid', '#c9c2b6'), board='#f2b705', letters='#1a1a1a')
    MATDEF[n]['letters'] = (None, dict(MATDEF[n]['letters'][1], colour='#1a1a1a', lit='#2a1a0a'))
    mdef(n, 'stainless', 'metal', '#dfe2e4', 0.4)
    mdef(n, 'wood', 'plywood', '#e8d8c0', 0.6)
    mdef(n, 'glow', None, '#f2f9ff', lit='#f2f9ff')
    mdef(n, 'glowsign', None, '#d62828', lit='#ff3a3a')
    mdef(n, 'heater', None, '#ff7a2a', lit='#ff6a1a')
    mdef(n, 'spin_meat', 'items', '#ffffff', 0.8, lm=False)
    mdef(n, 'screen', None, '#bfe0ff', lit='#bfe0ff')


def gastro_pans(sb, u0, u1, v0, v1, z, cells, rg):
    """a row of steel pans set into a counter, each heaped with a salad (a mound of little bits)"""
    n = len(cells); L = v1 - v0
    for k, c in enumerate(cells):
        vm = v0 + L * (k + 0.5) / n; w = L / n - 0.02
        sb.add('stainless', p_box(u1 - u0, w, 0.012), M_at((u0 + u1) / 2, vm, z), grain=0)
        sb.add('items', p_ell((u1 - u0) / 2 - 0.02, w / 2 - 0.015, 0.03, 10, 4), M_at((u0 + u1) / 2, vm, z - 0.012), cell=c, bevel=False)
        for j in range(6):
            sb.add('items', p_ell(0.015, 0.015, 0.01, 6, 3), M_at((u0 + u1) / 2 + rg.normal() * 0.05, vm + rg.normal() * w * 0.2, z + 0.03), cell=c, bevel=False)


def falafel(sb):
    n = 103; P = sb.P; W, D = P.W, P.D; rg = np.random.default_rng(103)
    st_shell(sb, 'floor', 'wall', 'ceiling')
    st_front(sb, 2.25, 1.4)
    st_facade(sb, '#f2b705', '#1a1a1a', font=F_DISP, awning=['#d62828', '#f6f2e6'], awn_proj=1.4)
    # the stainless counter down the left side and its return across the back: salads under a glass guard
    cu0, cu1 = -2.35, -1.65; cv0, cv1 = 1.0, 5.8
    sb.add('black', p_box(cu1 - cu0 - 0.06, cv1 - cv0, 0.1, bottom=False), M_at((cu0 + cu1) / 2, (cv0 + cv1) / 2, FZ))
    sb.add('stainless', p_box(cu1 - cu0, cv1 - cv0, 0.86), M_at((cu0 + cu1) / 2, (cv0 + cv1) / 2, FZ + 0.1), grain=1)
    sb.add('stainless', p_box(cu1 - cu0 + 0.04, cv1 - cv0 + 0.04, 0.04), M_at((cu0 + cu1) / 2, (cv0 + cv1) / 2, FZ + 0.96), grain=1)
    gastro_pans(sb, cu0 + 0.08, cu1 - 0.1, 1.2, 4.4, FZ + 1.0, ['tomato', 'cucumber', 'cabbage_red', 'cabbage', 'pickle', 'onion', 'parsley', 'eggplant',
                                                                 'hummus', 'tahini', 'amba', 'schug', 'fries'], rg)
    G = quad((cu1 - 0.02, 1.15, FZ + 1.22), (cu1 - 0.02, 4.45, FZ + 1.22), (cu1 - 0.25, 4.45, FZ + 1.42), (cu1 - 0.25, 1.15, FZ + 1.42))
    sb.add('case', G, uv='tri', scale=1.0, bevel=False)
    for v in (1.15, 2.8, 4.45):
        sb.add('stainless', p_box(0.02, 0.02, 0.42), M_at(cu1 - 0.03, v, FZ + 1.0))
    for k in range(14):
        sb.add('items', p_cyl(0.085, 0.012, 14), M_at((cu0 + cu1) / 2, 4.95, FZ + 1.0 + k * 0.012), cell='pita' if k % 3 else 'pita_dark', bevel=False)
    sb.add('items', p_box(0.4, 0.3, 0.06), M_at((cu0 + cu1) / 2, 5.4, FZ + 1.0), cell='tray')
    for k in range(18):
        sb.add('items', p_ell(0.02, 0.02, 0.018, 7, 4), M_at((cu0 + cu1) / 2 + rg.normal() * 0.09, 5.4 + rg.normal() * 0.07, FZ + 1.06), cell='falafel', bevel=False)
    sb.solid_rect(cu0 - 0.02, cu1 + 0.02, cv0 - 0.02, cv1, 1.0, 'counter')
    ru0, ru1, rv0, rv1 = -1.65, -0.35, 5.8, 6.4
    counter_box(sb, ru0, ru1, rv0, rv1, 1.0, body='stainless', top='stainless')
    till(sb, -0.85, 6.1, 180)
    for k in range(3):
        bottle(sb, M_at(0, 0, 0), -1.45 + k * 0.1, 6.05, FZ + 1.0, ['tahini', 'amba', 'schug'][k], 0.2, 0.03, cap='plastic_red')
    # the shawarma on its spit, turning in front of the glowing heater; the fryer in the corner
    su, sv = -1.25, 7.35
    sb.spin_axis = (su, sv, FZ + 0.95)
    sb.add('stainless', p_box(0.7, 0.55, 0.95), M_at(su, sv + 0.1, FZ), grain=0)
    sb.add('stainless', p_box(0.55, 0.12, 1.15), M_at(su, D - 0.08, FZ + 0.95), grain=0)
    sb.add('heater', quad((su - 0.24, D - 0.141, FZ + 1.05), (su + 0.24, D - 0.141, FZ + 1.05), (su + 0.24, D - 0.141, FZ + 2.0), (su - 0.24, D - 0.141, FZ + 2.0)),
           uv='tri', scale=1.0, bevel=False)
    for k in range(4):
        sb.add('stainless', p_box(0.5, 0.01, 0.012), M_at(su, D - 0.146, FZ + 1.15 + k * 0.25), grain=0)
    sb.light('AREA', (su, D - 0.2, FZ + 1.5), 90.0, size=0.48, size_y=0.9, rot=face_rot((0, -1, 0)), temp=2700, shape='RECTANGLE')
    prof = [(0.012, 0.0), (0.09, 0.02), (0.15, 0.12), (0.19, 0.4), (0.2, 0.62), (0.18, 0.8), (0.12, 0.86), (0.012, 0.88)]
    meat = p_lathe(prof, 18)
    meat.V = [(x * (1 + 0.06 * math.sin(7 * math.atan2(y, x) + z * 20)), y * (1 + 0.06 * math.sin(7 * math.atan2(y, x) + z * 20)), z) for x, y, z in meat.V]
    sb.add('spin_meat', meat, M_at(su, sv, FZ + 1.0), cell='shawarma', bevel=False)
    sb.add('spin_meat', p_cyl(0.012, 1.1, 8), M_at(su, sv, FZ + 0.95), cell='steel', bevel=False)
    sb.add('stainless', p_cyl(0.13, 0.02, 16), M_at(su, sv, FZ + 0.95), bevel=False)
    sb.solid_rect(su - 0.36, su + 0.36, sv - 0.25, D, 2.1, 'grill')
    fu, fv = -2.75, 7.4
    sb.add('stainless', p_box(0.7, 0.6, 0.9), M_at(fu, fv, FZ), grain=0)
    sb.add('items', p_box(0.5, 0.4, 0.004), M_at(fu, fv, FZ + 0.86), cell='oil', bevel=False)
    for k in (-0.12, 0.12):
        sb.add('steel', p_box(0.2, 0.3, 0.12), M_at(fu + k, fv, FZ + 0.82), bevel=False)
        sb.add('black', p_box(0.03, 0.3, 0.02), M_at(fu + k, fv - 0.3, FZ + 0.95, rx=20))
    sb.solid_rect(fu - 0.36, fu + 0.36, fv - 0.31, D, 1.0, 'fryer')
    Mk = WM(sb, 'L', 6.3)
    sb.add('stainless', p_box(1.0, 0.3, 0.025), Mk @ M_at(0, -0.15, FZ + 1.6), grain=0)
    for k in range(5):
        sb.add('items', p_box(0.16, 0.12, 0.2), Mk @ M_at(-0.4 + k * 0.2, -0.15, FZ + 1.625), cell=['crate_red', 'tagw', 'kraft', 'napkin', 'foil'][k])
    # the menu over the kitchen (printed: black board, white letters)
    Mb = WM(sb, 'B', -1.6)
    menu_board(sb, Mb, 0, -0.02, FZ + 2.15, 2.6, 0.95, [('פלאפל ושווארמה', 0.3), 'פלאפל בפיתה 18 · בלאפה 24', 'שווארמה בפיתה 36 · בלאפה 42',
                                                     'צ׳יפס 12 · סלט ירקות 15'], bg='#141414', fg='#ffcf3a', font=F_SIGN)
    # the customers' side: a ledge along the right wall with stools, a drinks fridge at the back
    Mr = WM(sb, 'R', 3.8)
    sb.add('wood', p_box(4.2, 0.36, 0.04), Mr @ M_at(0, -0.18, FZ + 1.08), grain=0)
    for x in (-1.9, 0, 1.9):
        sb.add('black', p_box(0.03, 0.3, 0.03), Mr @ M_at(x, -0.15, FZ + 1.0))
    for k, v in enumerate((2.2, 3.3, 4.4, 5.5)):
        bar_stool(sb, W / 2 - 0.62, v, 0.76)
        sb.spot(W / 2 - 0.62, v, 1, 0, 'seat')
    solid_box(sb, Mr, -2.1, 2.1, 0, -0.38, 1.12, 'ledge')
    Mm = WM(sb, 'R', 1.2)
    menu_board(sb, Mm, 0, -0.02, FZ + 1.5, 0.9, 0.9, [('מבצע', 0.4), 'מנה + שתייה', '29'], bg='#f2b705', fg='#1a1a1a', font=F_DISP)
    fridge(sb, 'B', 2.45, 1, fill_fridge(sb, rg), body='black', sign='קר')
    # lights: two battens (4000 K), a warm spot on the spit
    tube_light(sb, -0.9, 0.8, D - 0.7, 28.0, 4000); tube_light(sb, 1.4, 0.8, D - 0.7, 24.0, 4000)
    downlight(sb, su, sv - 0.6, 55.0, cz=CZ - 0.05)
    # outside: two tables and plastic chairs on the sidewalk
    for k, tu in enumerate((-2.25, -0.45)):
        small_table(sb, tu, -0.95, 0.3, 0.72)
        plastic_chair(sb, tu, -0.38, (0, -1), cell='chair_white')
        plastic_chair(sb, tu, -1.52, (0, 1), cell='chair_white' if k else 'plastic_red')
        sb.add('items_out', p_cyl(0.025, 0.12, 8), M_at(tu + 0.1, -0.95, FZ + 0.72), cell='napkin', bevel=False)
    # people: the falafel man behind the counter, the shawarma man by the spit, the queue along the counter
    sb.spot(-2.85, 3.0, 1, 0, 'counter'); sb.spot(-1.05, 6.85, 0, -1, 'counter')
    for k, v in enumerate((4.2, 3.4, 2.6, 1.8)):
        sb.spot(-1.2, v, -1, 0.2 if k == 0 else 0, 'queue')
    sb.spot(1.9, 6.6, 0, 1, 'browse')


# ================================================================ 104: the bakery (מאפייה)
def bakery_mats():
    n = 104
    common_mats(n, wall_tex='roughpl', wall_col='#efe3cf', floor=('terracotta', '#ffffff'), board='#6a3a1e', letters='#f6e7c8', ceil_col='#efe8dc')
    mdef(n, 'brick', 'brick', '#e8d8c8', 0.8)
    mdef(n, 'wood', 'woodt', '#ffffff', 0.7)
    mdef(n, 'wood_out', 'woodt', '#ffffff', 0.7, lm=False)
    mdef(n, 'cream', 'metal', '#efe6d6', 0.2)
    mdef(n, 'ovenglow', None, '#ff8a3a', lit='#ff7a2a')
    mdef(n, 'screen', None, '#bfe0ff', lit='#bfe0ff')


def pastry_piece(sb, M, x, y, z, kind, rg, key='items'):
    if kind == 'bureka_tri':
        P = p_prism([(-0.05, -0.04), (0.05, -0.04), (0, 0.045)], 0.03)
        sb.add(key, P, M @ M_at(x, y, z, rz=rg.random() * 40 - 20), cell='bureka_seed' if rg.random() < 0.5 else 'bureka', bevel=False)
    elif kind == 'bureka_rect':
        sb.add(key, p_rbox(0.1, 0.06, 0.035, 0.012, 1), M @ M_at(x, y, z, rz=rg.random() * 20 - 10), cell='bureka', bevel=False)
    elif kind == 'rugelach':
        P = p_tube([(0.03 * math.cos(a), 0.03 * math.sin(a), 0) for a in np.linspace(0.3, 2.8, 6)], 0.014, 6)
        sb.add(key, P, M @ M_at(x, y, z + 0.014, rz=rg.random() * 360), cell='rugelach', bevel=False)
    elif kind == 'challah':
        for k in range(3):
            ph = 2 * math.pi * k / 3
            pts = [(t, 0.025 * math.sin(t * 22 + ph), 0.035 + 0.012 * math.cos(t * 22 + ph)) for t in np.linspace(-0.16, 0.16, 9)]
            r = [0.02 + 0.015 * math.cos(t * 9.8) for t in np.linspace(-0.16, 0.16, 9)]
            sb.add(key, limb(pts, r, 6), M @ M_at(x, y, z, rz=rg.random() * 10 - 5), cell='challah', bevel=False)
    elif kind == 'loaf':
        sb.add(key, p_ell(0.14, 0.07, 0.06, 10, 5), M @ M_at(x, y, z, rz=rg.random() * 10 - 5), cell='bread' if rg.random() < 0.6 else 'bread_dark', bevel=False)
    elif kind == 'roll':
        sb.add(key, p_ell(0.045, 0.045, 0.035, 8, 4), M @ M_at(x, y, z), cell='bread', bevel=False)
    elif kind == 'cake':
        sb.add(key, p_cyl(0.11, 0.08, 16), M @ M_at(x, y, z), cell='cake_choc' if rg.random() < 0.5 else 'cheesecake', bevel=False)
    elif kind == 'cookie':
        sb.add(key, p_cyl(0.035, 0.012, 10), M @ M_at(x, y, z), cell='cookie', bevel=False)


def tray_of(sb, M, x, y, z, w, d, kind, rg, step=0.11, key='items'):
    sb.add(key, p_box(w, d, 0.012), M @ M_at(x, y, z), cell='tray')
    sb.add(key, p_box(w - 0.02, d - 0.02, 0.002), M @ M_at(x, y, z + 0.012), cell='parchment', bevel=False)
    nx, ny = max(1, int(w / step)), max(1, int(d / step))
    for i in range(nx):
        for j in range(ny):
            pastry_piece(sb, M, x - w / 2 + w * (i + 0.5) / nx, y - d / 2 + d * (j + 0.5) / ny, z + 0.014, kind, rg, key)


def bakery(sb):
    n = 104; P = sb.P; W, D = P.W, P.D; rg = np.random.default_rng(104)
    st_shell(sb, 'floor', 'wall', 'ceiling', wall_b='brick')
    st_front(sb, -1.8, 1.4)
    st_facade(sb, '#4a2e1a', '#f6e7c8', font=F_DISP, awning=['#6e4226', '#efe2c8'], awn_proj=1.2)
    # the vitrine: a curved glass case across the shop, three tiers of pastries, lit inside
    u0, u1, v0, v1 = -0.9, W / 2 - 0.05, 3.4, 4.2
    sb.add('wood', p_box(u1 - u0, v1 - v0, 0.85), M_at((u0 + u1) / 2, (v0 + v1) / 2, FZ), grain=0)
    sb.add('cream', p_box(u1 - u0 + 0.02, 0.03, 0.8), M_at((u0 + u1) / 2, v0 - 0.01, FZ + 0.02))
    sb.add('marble', p_box(u1 - u0 + 0.04, v1 - v0 + 0.04, 0.03), M_at((u0 + u1) / 2, (v0 + v1) / 2, FZ + 0.85), grain=0)
    def fn(s, t):
        a = t * math.pi / 2; return (u0 + (u1 - u0) * s, v0 + 0.02 + 0.55 * (1 - math.cos(a)), FZ + 0.88 + 0.45 * math.sin(a))
    sb.add('case', p_grid(fn, 1, 6), uv='own', bevel=False)
    sb.add('case', quad((u0, v0 + 0.57, FZ + 1.33), (u1, v0 + 0.57, FZ + 1.33), (u1, v1, FZ + 1.33), (u0, v1, FZ + 1.33)), uv='tri', scale=1.0, bevel=False)
    kinds = [['bureka_tri', 'bureka_rect', 'cookie', 'bureka_tri', 'roll'], ['rugelach', 'cake', 'rugelach', 'bureka_rect'], ['challah', 'loaf', 'challah']]
    for t, (zz, vv) in enumerate(((0.9, 3.75), (1.08, 3.95), (1.24, 4.08))):
        sb.add('steel', p_box(u1 - u0 - 0.06, 0.3 if t < 2 else 0.2, 0.01), M_at((u0 + u1) / 2, vv, FZ + zz - 0.01), grain=0)
        ks = kinds[t]; nt = len(ks); L = u1 - u0 - 0.1
        for k, kd in enumerate(ks):
            tray_of(sb, M_at(0, 0, 0), u0 + 0.05 + L * (k + 0.5) / nt, vv, FZ + zz, L / nt - 0.04, 0.26 if t < 2 else 0.18, kd, rg,
                    step={'cake': 0.24, 'challah': 0.34, 'loaf': 0.3}.get(kd, 0.11))
    led_strip(sb, (u0 + 0.05, v0 + 0.55, FZ + 1.3), (u1 - 0.05, v0 + 0.55, FZ + 1.3), 12.0, mat='lamp')
    sb.solid_rect(u0 - 0.02, u1, v0 - 0.03, v1 + 0.02, 1.35, 'vitrine')
    # the till counter on the left, paper bags, a basket of rolls
    counter_box(sb, -W / 2 + 0.05, -0.95, 4.0, 4.6, 1.0, body='wood', top='marble')
    till(sb, -1.45, 4.3, 180)
    sb.add('items', p_lathe([(0, 0), (0.15, 0.02), (0.2, 0.12), (0.195, 0.12), (0.145, 0.03)], 14), M_at(-2.35, 4.3, FZ + 1.0), cell='basket', bevel=False)
    for k in range(8):
        pastry_piece(sb, M_at(0, 0, 0), -2.35 + rg.normal() * 0.07, 4.3 + rg.normal() * 0.07, FZ + 1.04 + 0.02 * (k % 3), 'roll', rg)
    for k in range(6):
        sb.add('items', p_box(0.16, 0.1, 0.005), M_at(-1.0 - 0.0, 4.45, FZ + 1.0 + k * 0.005, rz=rg.normal() * 5), cell='kraft', bevel=False)
    # the oven on the back wall: three decks behind steel doors with lit windows, a brick surround
    ou = 0.0; Mb = WM(sb, 'B', ou)
    sb.add('brick', p_box(2.6, 0.9, 2.3), Mb @ M_at(0, -0.45, FZ), grain=0)
    sb.add('steel', p_box(2.0, 0.06, 1.7), Mb @ M_at(0, -0.93, FZ + 0.25), grain=0)
    for k in range(3):
        z = FZ + 0.4 + k * 0.52
        sb.add('black', p_box(1.8, 0.03, 0.4), Mb @ M_at(0, -0.97, z))
        sb.add('ovenglow', quad((-0.7, -0.986, z + 0.08), (0.7, -0.986, z + 0.08), (0.7, -0.986, z + 0.32), (-0.7, -0.986, z + 0.32)), Mb, uv='tri', scale=1.0, bevel=False)
        sb.add('steel', p_tube([(-0.6, -1.03, z + 0.36), (0.6, -1.03, z + 0.36)], 0.012, 6), Mb, bevel=False)
        p = Mb @ Vector((0, -1.05, z + 0.2))
        sb.light('AREA', tuple(p), 30.0, size=1.4, size_y=0.24, rot=face_rot((0, -1, 0)), temp=2700, shape='RECTANGLE')
    sb.add('wood', p_box(0.08, 0.03, 1.9), Mb @ M_at(1.2, -0.95, FZ + 0.4, ry=8))
    sb.add('wood', p_box(0.32, 0.02, 0.4), Mb @ M_at(1.27, -0.95, FZ + 0.02, ry=8))
    solid_box(sb, Mb, -1.3, 1.3, 0, -1.0, 2.3, 'oven')
    # the right wall behind the seller: a slanted bread rack (challahs, loaves), a trolley of trays at the back
    Mr = WM(sb, 'R', 5.4)
    for k, z in enumerate((0.55, 0.95, 1.35, 1.75)):
        sb.add('wood', p_box(1.6, 0.42, 0.025), Mr @ M_at(0, -0.21, FZ + z, rx=10), grain=0)
        for j in range(5):
            pastry_piece(sb, Mr, -0.64 + j * 0.32, -0.2, FZ + z + 0.03, 'challah' if k % 2 == 0 else 'loaf', rg)
    for x in (-0.8, 0.8):
        sb.add('wood', p_box(0.04, 0.42, 2.0), Mr @ M_at(x, -0.21, FZ))
    solid_box(sb, Mr, -0.82, 0.82, 0, -0.46, 2.0, 'rack')
    tu, tv = W / 2 - 0.35, D - 0.75
    for x in (-0.22, 0.22):
        for y in (-0.3, 0.3):
            sb.add('steel', p_box(0.025, 0.025, 1.7), M_at(tu + x, tv + y, FZ + 0.05))
    for k in range(9):
        tray_of(sb, M_at(0, 0, 0), tu, tv, FZ + 0.15 + k * 0.17, 0.42, 0.62, ['loaf', 'roll', 'bureka_rect'][k % 3], rg, step=0.15 if k % 3 == 1 else 0.3)
    sb.solid_rect(tu - 0.25, tu + 0.25, tv - 0.33, tv + 0.33, 1.8, 'trolley')
    # flour sacks in the back left corner
    for k in range(4):
        sb.add('items', p_rbox(0.45, 0.3, 0.16, 0.05, 2), M_at(-W / 2 + 0.4, D - 0.5, FZ + k * 0.16, rz=rg.normal() * 8), cell='sack', bevel=False)
    sb.solid_rect(-W / 2 + 0.1, -W / 2 + 0.7, D - 0.7, D - 0.3, 0.7, 'sacks')
    # the left wall at the front: cookie bags and jars on wooden shelves
    def jars(Mw, x0, z, L, depth):
        x = x0 + 0.08
        while x < x0 + L - 0.12:
            if rg.random() < 0.5:
                sb.add('case', p_lathe([(0, 0), (0.06, 0), (0.06, 0.18), (0.045, 0.2), (0, 0.2)], 10), Mw @ M_at(x + 0.06, -0.13, z), uv='tri', scale=1.0, bevel=False)
                sb.add('items', p_cyl(0.055, 0.12, 10), Mw @ M_at(x + 0.06, -0.13, z + 0.005), cell='cookie', bevel=False)
                x += 0.15
            else:
                sb.add('items', loft([(0.0, 0.06, 0.04, 0, 0), (0.18, 0.065, 0.035, 0, 0), (0.22, 0.06, 0.01, 0, 0)], 8), Mw @ M_at(x + 0.07, -0.13, z), cell='kraft', bevel=False)
                x += 0.16
    wall_shelves(sb, 'L', 0.9, 3.3, 0.3, [0.5, 0.95, 1.4, 1.85], 'wood', 'black', z_top=2.1, cb=jars)
    # a small table and two chairs by the window
    small_table(sb, 1.9, 1.5, 0.32, 0.74, top='wood', cell='crate_wood')
    chair(sb, 1.9, 0.92, (0, 1), seat='wood', frame='black', back='wood')
    chair(sb, 1.9, 2.08, (0, -1), seat='wood', frame='black', back='wood')
    # light: warm pendants over the vitrine, downlights
    for u in (-0.2, 1.0, 2.2):
        pendant(sb, u, 3.85, 2.05, 'black', 40.0, 'cone')
    for v in (1.2, 2.6, 5.4, 6.6):
        downlight(sb, -1.0, v, 55.0, cz=CZ - 0.04)
    downlight(sb, 1.5, 6.0, 45.0, cz=CZ - 0.04)
    # outside: a bench, an A-frame chalk sign, a basket of bread on a little stand
    Mo = M_at(1.7, -0.42, 0)
    sb.add('wood_out', p_box(1.3, 0.36, 0.04), Mo @ M_at(0, 0, 0.42), grain=0)
    for x in (-0.55, 0.55):
        sb.add('wood_out', p_box(0.05, 0.32, 0.42), Mo @ M_at(x, 0, 0))
    sb.solid([(1.0, -0.62), (2.4, -0.62), (2.4, -0.22), (1.0, -0.22)], 0.45, 'bench')
    sb.spot(1.4, -0.42, 0, -1, 'seat'); sb.spot(2.0, -0.42, 0, -1, 'seat')
    Ma = M_at(0.3, -0.8, 0, rz=12)
    for s_ in (-1, 1):
        sb.add('wood_out', p_box(0.6, 0.03, 0.95), Ma @ M_at(0, s_ * 0.12, 0, rx=s_ * 8))
    hand_sign(sb, Ma, 0, -0.16, 0.22, 0.5, 0.62, [('בורקס', 0.36), 'חם מהתנור!', 'חלות לשבת'], bg='#1e2a22', fg='#f4f1e8', key='signs_out', tilt=8)
    sb.solid([(-0.05, -1.0), (0.65, -1.0), (0.65, -0.6), (-0.05, -0.6)], 0.95, 'aframe')
    # people
    sb.spot(1.0, 4.75, 0, -1, 'counter'); sb.spot(-1.9, 5.0, 0, -1, 'counter')
    for k, (u, v) in enumerate(((0.4, 2.95), (-0.2, 2.4), (-0.7, 1.8))):
        sb.spot(u, v, 0.3 if k else 0, 1, 'queue')
    sb.spot(-2.25, 2.1, -1, 0, 'browse'); sb.spot(2.2, 2.95, 0, 1, 'browse')


# ================================================================ 105: bikes and e-scooters
def bikes_mats():
    n = 105
    common_mats(n, wall_tex='plaster2', wall_col='#f1f1ed', floor=('concfl', '#b8bdc2'), board='#1f4a73', letters='#ffd98a')
    mdef(n, 'brick', 'brick', '#d8c8b8', 0.8)
    mdef(n, 'peg', 'pegboard', '#ffffff', 0.6)
    mdef(n, 'wood', 'plywood', '#ffffff', 0.6)
    mdef(n, 'screen', None, '#bfe0ff', lit='#bfe0ff')


def wheel(sb, M, x, z, R=0.34, key='items', spokes=12, tire_r=0.022):
    circ = [(x + R * math.cos(a), 0, z + R * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)]
    sb.add(key, p_tube(circ, tire_r, 6, caps=False), M, cell='tire', bevel=False)
    rim = [(x + (R - 0.03) * math.cos(a), 0, z + (R - 0.03) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)]
    sb.add(key, p_tube(rim, 0.008, 4, caps=False), M, cell='alu', bevel=False)
    for k in range(spokes):
        a = 2 * math.pi * k / spokes
        sb.add(key, p_tube([(x, 0.02 * (1 if k % 2 else -1), z), (x + (R - 0.035) * math.cos(a), 0, z + (R - 0.035) * math.sin(a))], 0.0015, 3, caps=False), M, cell='steel', bevel=False)
    sb.add(key, p_cyl(0.022, 0.08, 8), M @ M_at(x, -0.04, z, rx=-90), cell='alu', bevel=False)


def bike(sb, M, frame, kind='city', key='items'):
    """a bicycle along +x (front), wheels on the ground at x = -0.52 and 0.52, z up, y across"""
    R = 0.34 if kind != 'fold' else 0.25
    wb = 0.52
    wheel(sb, M, -wb, R, R, key); wheel(sb, M, wb, R, R, key)
    bb = (-0.05, 0, 0.3); st = (-0.18, 0, 0.82); ht = (0.38, 0, 0.88); htb = (0.42, 0, 0.72)
    tubes = [(bb, st, 0.017), (st, ht, 0.016) if kind != 'step' else ((-0.12, 0, 0.6), htb, 0.02), (bb, htb, 0.022), (bb, (-wb, 0, R), 0.011),
             (st, (-wb, 0, R), 0.01), (htb, ht, 0.02)]
    for a, b, r in tubes:
        for side in ((0,) if r > 0.012 else (-0.035, 0.035)):
            sb.add(key, p_tube([(a[0], side, a[2]), (b[0], side, b[2])], r, 6), M, cell=frame, bevel=False)
    for side in (-0.04, 0.04):
        sb.add(key, p_tube([(htb[0], side * 0.5, htb[2]), (wb, side, R)], 0.012, 6), M, cell='alu' if kind == 'road' else frame, bevel=False)
    sb.add(key, p_tube([ht, (ht[0] - 0.02, 0, ht[2] + 0.14), (ht[0] - 0.06, 0, ht[2] + 0.16)], 0.013, 6), M, cell='alu', bevel=False)
    sb.add(key, p_tube([(ht[0] - 0.08, -0.3, ht[2] + 0.18), (ht[0] - 0.06, 0, ht[2] + 0.16), (ht[0] - 0.08, 0.3, ht[2] + 0.18)], 0.011, 6), M, cell='alu', bevel=False)
    for s_ in (-1, 1):
        sb.add(key, p_cyl(0.016, 0.1, 6), M @ M_at(ht[0] - 0.08, s_ * 0.3 - (0.1 if s_ > 0 else 0), ht[2] + 0.18, rx=-90), cell='grip', bevel=False)
    sb.add(key, p_tube([st, (st[0] - 0.03, 0, st[2] + 0.12)], 0.013, 6), M, cell='alu', bevel=False)
    sb.add(key, p_ell(0.13, 0.07, 0.03, 8, 3), M @ M_at(st[0] - 0.04, 0, st[2] + 0.12), cell='saddle', bevel=False)
    sb.add(key, p_cyl(0.09, 0.006, 16), M @ M_at(bb[0], 0.04, bb[2], rx=-90), cell='chain', bevel=False)
    for s_ in (-1, 1):
        sb.add(key, p_box(0.02, 0.012, 0.17), M @ M_at(bb[0], s_ * 0.07, bb[2] - 0.085 * s_, ry=0), cell='alu')
        sb.add(key, p_box(0.09, 0.05, 0.015), M @ M_at(bb[0], s_ * 0.11, bb[2] - 0.17 * s_), cell='plastic_black')
    sb.add(key, p_tube([(bb[0], 0.045, bb[2] + 0.09), (-wb, 0.045, R + 0.03)], 0.004, 3, caps=False), M, cell='chain', bevel=False)
    sb.add(key, p_tube([(bb[0], 0.045, bb[2] - 0.09), (-wb, 0.045, R - 0.03)], 0.004, 3, caps=False), M, cell='chain', bevel=False)
    if kind == 'ebike':
        sb.add(key, p_rbox(0.36, 0.08, 0.09, 0.02, 1), M @ M_at(0.18, 0, 0.47, ry=-35), cell='frame_black', bevel=False)
        sb.add(key, p_cyl(0.07, 0.07, 12), M @ M_at(-wb, -0.035, R, rx=-90), cell='frame_black', bevel=False)
    if kind in ('city', 'step', 'ebike'):
        for x0 in (-wb, wb):
            arc = [(x0 + (R + 0.05) * math.cos(a), 0, R + (R + 0.05) * math.sin(a)) for a in np.linspace(0.2, 2.6, 9)] if x0 < 0 else \
                [(x0 + (R + 0.05) * math.cos(a), 0, R + (R + 0.05) * math.sin(a)) for a in np.linspace(0.5, 2.9, 9)]
            sb.add(key, p_tube(arc, 0.024, 4, caps=False), M, cell=frame, bevel=False)
        sb.add(key, p_box(0.3, 0.16, 0.012), M @ M_at(-wb + 0.05, 0, R + 0.4), cell='alu')


def scooter(sb, M, cell='frame_black', key='items'):
    """an electric kick scooter along +x: a deck, small wheels, a stem with a bar"""
    sb.add(key, p_rbox(0.6, 0.16, 0.05, 0.02, 1), M @ M_at(-0.05, 0, 0.09), cell=cell, bevel=False)
    sb.add(key, p_box(0.52, 0.13, 0.004), M @ M_at(-0.06, 0, 0.14), cell='rubber', bevel=False)
    for x in (-0.42, 0.42):
        sb.add(key, p_cyl(0.11, 0.05, 14), M @ M_at(x, 0.025, 0.11, rx=90), cell='tire', bevel=False)
        sb.add(key, p_cyl(0.06, 0.054, 10), M @ M_at(x, 0.027, 0.11, rx=90), cell='alu', bevel=False)
    sb.add(key, p_tube([(0.42, 0, 0.11), (0.3, 0, 0.18), (0.36, 0, 1.05)], 0.022, 8), M, cell=cell, bevel=False)
    sb.add(key, p_tube([(0.36, -0.24, 1.05), (0.36, 0.24, 1.05)], 0.016, 6), M, cell='alu', bevel=False)
    for s_ in (-1, 1):
        sb.add(key, p_cyl(0.019, 0.11, 6), M @ M_at(0.36, s_ * 0.24 - (0.11 if s_ > 0 else 0), 1.05, rx=-90), cell='grip', bevel=False)
    sb.add(key, p_box(0.1, 0.06, 0.03), M @ M_at(0.36, 0, 1.06), cell='screen_off')


def bikes(sb):
    n = 105; P = sb.P; W, D = P.W, P.D; rg = np.random.default_rng(105)
    st_shell(sb, 'floor', 'wall', 'ceiling', wall_l='brick')
    st_front(sb, 0.0, 1.8)
    st_facade(sb, '#1f4a73', '#ffd98a', font=F_SIGN, awning=['#1f4a73', '#1f4a73', '#e9e2d0'], awn_proj=1.1)
    cols = ['frame_red', 'frame_teal', 'frame_yellow', 'frame_black', 'frame_white', 'frame_blue']
    # the left wall: five bikes hung by the front wheel; three e-scooters standing below
    for k in range(5):
        v = 1.05 + k * 1.15
        Mh = M_at(-W / 2 + 0.03, v, FZ + 3.12 - 0.86, rz=180, ry=-90)
        bike(sb, Mh, cols[k % 6], ['road', 'city', 'step', 'road', 'city'][k])
        sb.add('steel', p_tube([(-W / 2, v, FZ + 3.15), (-W / 2 + 0.4, v, FZ + 3.15), (-W / 2 + 0.4, v, FZ + 3.05)], 0.007, 5), bevel=False)
    sb.solid([(-W / 2, 0.6), (-W / 2 + 1.1, 0.6), (-W / 2 + 1.1, 6.4), (-W / 2, 6.4)], 3.2, 'bikes', y0=1.35)
    for k in range(3):
        v = 1.6 + k * 1.5
        scooter(sb, M_at(-W / 2 + 0.3, v, FZ, rz=90 + rg.normal() * 4), ['frame_black', 'frame_white', 'frame_teal'][k])
    sb.solid([(-W / 2, 1.0), (-W / 2 + 0.55, 1.0), (-W / 2 + 0.55, 5.6), (-W / 2, 5.6)], 1.15, 'scooters')
    # the right wall: a workbench under a pegboard of tools, parts bins; the repair stand with a bike in it
    Mr = WM(sb, 'R', 4.8)
    sb.add('wood', p_box(3.2, 0.65, 0.04), Mr @ M_at(0, -0.325, FZ + 0.88), grain=0)
    for x in (-1.55, 0, 1.55):
        sb.add('black', p_box(0.04, 0.6, 0.88), Mr @ M_at(x, -0.3, FZ))
    sb.add('wood', p_box(3.1, 0.55, 0.02), Mr @ M_at(0, -0.3, FZ + 0.25), grain=0)
    sb.add('peg', quad((-1.6, -0.012, FZ + 1.0), (1.6, -0.012, FZ + 1.0), (1.6, -0.012, FZ + 2.4), (-1.6, -0.012, FZ + 2.4)), Mr, uv='tri', scale=0.4, bevel=False)
    for k in range(26):
        x = -1.45 + (k % 13) * 0.235; z = FZ + 1.3 + (k // 13) * 0.55
        c = ['tool_red', 'tool_blue', 'steel', 'plastic_black'][k % 4]
        if k % 3 == 0:
            sb.add('items', p_box(0.025, 0.012, 0.22), Mr @ M_at(x, -0.03, z - 0.12, ry=rg.normal() * 6), cell='steel')
            sb.add('items', p_box(0.04, 0.012, 0.04), Mr @ M_at(x, -0.03, z + 0.1), cell='steel')
        elif k % 3 == 1:
            sb.add('items', p_cyl(0.012, 0.1, 6), Mr @ M_at(x, -0.03, z - 0.02), cell=c, bevel=False)
            sb.add('items', p_cyl(0.003, 0.12, 4), Mr @ M_at(x, -0.03, z - 0.14), cell='steel', bevel=False)
        else:
            sb.add('items', p_box(0.05, 0.012, 0.18), Mr @ M_at(x, -0.03, z - 0.1, ry=12), cell=c)
            sb.add('items', p_box(0.05, 0.012, 0.18), Mr @ M_at(x + 0.02, -0.03, z - 0.1, ry=-12), cell=c)
    for k in range(8):
        sb.add('items', p_box(0.14, 0.22, 0.1), Mr @ M_at(-1.2 + k * 0.17, -0.5, FZ + 0.92), cell=['crate_blue', 'crate_red', 'crate_yellow'][k % 3])
    sb.add('items', p_box(0.12, 0.2, 0.14), Mr @ M_at(1.3, -0.45, FZ + 0.92), cell='tool_blue')
    sb.add('steel', p_box(0.14, 0.08, 0.08), Mr @ M_at(1.3, -0.45, FZ + 1.06))
    solid_box(sb, Mr, -1.6, 1.6, 0, -0.67, 0.95, 'bench')
    su, sv = 1.55, 4.4
    sb.add('black', p_cyl(0.25, 0.02, 14), M_at(su, sv, FZ))
    sb.add('black', p_cyl(0.025, 1.15, 8), M_at(su, sv, FZ))
    sb.add('black', p_box(0.12, 0.08, 0.12), M_at(su, sv, FZ + 1.12))
    bike(sb, M_at(su - 0.05, sv - 0.25, FZ + 0.72, rz=90, ry=0), 'frame_teal', 'city')
    sb.solid_rect(su - 0.45, su + 0.45, sv - 1.0, sv + 0.6, 1.6, 'stand')
    # the back wall: tyres hanging on pegs, a stack on the floor; the counter with the till
    Mb = WM(sb, 'B', -1.4)
    for k in range(12):
        x = -1.5 + (k % 6) * 0.55; z = FZ + 1.6 + (k // 6) * 0.75
        sb.add('steel', p_cyl(0.01, 0.15, 6), Mb @ M_at(x, 0.0, z + 0.2, rx=90), bevel=False)
        circ = [(x + 0.3 * math.cos(a), -0.06, z + 0.3 * math.sin(a) - 0.1) for a in np.linspace(0, 2 * math.pi, 21)]
        sb.add('items', p_tube(circ, 0.022, 6, caps=False), Mb, cell='tire', bevel=False)
    for k in range(5):
        sb.add('items', p_tube([(-0.0 + 0.31 * math.cos(a), -0.4 + 0.31 * math.sin(a), FZ + 0.025 + k * 0.05) for a in np.linspace(0, 2 * math.pi, 21)], 0.024, 6, caps=False),
               Mb @ M_at(-0.8, 0, 0), cell='tire', bevel=False)
    solid_box(sb, Mb, -1.15, -0.45, -0.05, -0.75, 0.3, 'tyres')
    counter_box(sb, -0.9, 1.1, D - 1.45, D - 0.85, 1.0, body='wood', top='wood')
    till(sb, 0.6, D - 1.15, 180)
    for k in range(4):
        sb.add('items', p_box(0.18, 0.1, 0.12), M_at(-0.6 + k * 0.2, D - 1.2, FZ + 1.0), cell='cardboard')
    # the front: two e-bikes on show, helmets on a shelf on the right wall
    bike(sb, M_at(-0.9, 2.3, FZ, rz=70), 'frame_black', 'ebike')
    bike(sb, M_at(1.15, 2.0, FZ, rz=110), 'frame_white', 'ebike')
    sb.solid([(-1.35, 1.6), (-0.45, 1.6), (-0.45, 3.0), (-1.35, 3.0)], 1.1, 'bike')
    sb.solid([(0.7, 1.35), (1.6, 1.35), (1.6, 2.65), (0.7, 2.65)], 1.1, 'bike')
    Mh = WM(sb, 'R', 1.7)
    for z in (1.1, 1.6):
        sb.add('wood', p_box(1.4, 0.32, 0.025), Mh @ M_at(0, -0.16, FZ + z), grain=0)
    solid_box(sb, Mh, -0.72, 0.72, 0, -0.34, 1.9, 'shelf')
    # light: battens (4000 K), a spot on the stand
    tube_light(sb, -1.3, 0.8, D - 0.8, 26.0, 4000); tube_light(sb, 1.1, 0.8, D - 0.8, 26.0, 4000)
    downlight(sb, su, sv, 55.0, cz=CZ - 0.05)
    # outside: two scooters and a bike in a stand by the glass
    scooter(sb, M_at(1.62, -0.42, FZ, rz=0), 'frame_teal', key='items_out')
    scooter(sb, M_at(2.62, -0.45, FZ, rz=176), 'frame_black', key='items_out')
    bike(sb, M_at(-2.0, -0.42, FZ, rz=0), 'frame_red', 'city', key='items_out')
    sb.add('steel_out', p_tube([(-2.42, -0.42, FZ), (-2.42, -0.42, FZ + 0.45), (-2.42, -0.42, FZ)], 0.02, 6), bevel=False)
    sb.solid([(-2.9, -0.7), (-1.1, -0.7), (-1.1, -0.15), (-2.9, -0.15)], 1.1, 'bikes')
    sb.solid([(1.1, -0.6), (3.1, -0.6), (3.1, -0.25), (1.1, -0.25)], 1.1, 'scooter')
    # people
    sb.spot(0.1, D - 0.5, 0, -1, 'counter'); sb.spot(su, sv + 0.85, 0, -1, 'counter')
    for k, (u, v) in enumerate(((0.1, D - 2.05), (0.0, D - 2.8))):
        sb.spot(u, v, 0, 1, 'queue')
    sb.spot(-1.9, 3.0, -1, 0, 'browse'); sb.spot(-0.2, 2.3, -1, 0.2, 'browse'); sb.spot(2.2, 1.7, 1, 0, 'browse')


# ================================================================ 106: the florist (חנות פרחים)
def flowers_mats():
    n = 106
    common_mats(n, wall_tex='roughpl', wall_col='#eef0e6', floor=('stonet', '#d8d2c6'), board='#8a3f58', letters='#f8e6d8')
    mdef(n, 'wood', 'woodt', '#ffffff', 0.7)
    mdef(n, 'wood_out', 'woodt', '#ffffff', 0.7, lm=False)
    mdef(n, 'white', 'metal', '#f2f2f2', 0.2)
    mdef(n, 'glow', None, '#f2f9ff', lit='#f6fbff')
    mdef(n, 'glowsign', None, '#2f6f4a', lit='#45a06a')
    mdef(n, 'screen', None, '#bfe0ff', lit='#bfe0ff')


PET = ['petal_red', 'petal_pink', 'petal_white', 'petal_yellow', 'petal_purple', 'petal_orange', 'petal_blue']


def bucket_of(sb, M, x, y, z, rg, key='items', leaves='leaves', r=0.14, h=0.3):
    zinc_bucket(sb, M, x, y, z, r, h, key=key, cell='zinc' if rg.random() < 0.7 else 'bucket_black' if 'bucket_black' in S.CELL else 'plastic_black')
    kind = ['rose', 'tulip', 'daisy', 'sun', 'carn', 'rose'][int(rg.integers(0, 6))]
    c = PET[int(rg.integers(0, len(PET)))]
    cells = ['petal_yellow'] if kind == 'sun' else [c] if rg.random() < 0.7 else [c, PET[int(rg.integers(0, len(PET)))]]
    flower_bunch(sb, M, x, y, z + h * 0.7, 14 if kind != 'sun' else 7, cells, 0.35 + 0.2 * rg.random(), r * 1.1, int(rg.integers(0, 1e6)), kind, key, leaves)


def flowers(sb):
    n = 106; P = sb.P; W, D = P.W, P.D; rg = np.random.default_rng(106)
    st_shell(sb, 'floor', 'wall', 'ceiling')
    st_front(sb, 1.8, 1.4)
    st_facade(sb, '#2f4f3a', '#f3ead2', font=F_DISP, awning=['#a85a70', '#f3e8dc'], awn_proj=1.3)
    # the flower fridge on the back wall: buckets on two levels behind glass doors
    def fb(Mw, x0, L, z, depth):
        if z > FZ + 1.2:
            return
        x = x0 + 0.17
        while x < x0 + L - 0.15:
            bucket_of(sb, Mw, x, -0.32, z, rg, r=0.12, h=0.26)
            x += 0.3
    fridge(sb, 'B', -1.15, 3, fb, h=2.1, depth=0.8, body='white', sign='פרחים טריים')
    # the left wall: a stepped wooden stand of zinc buckets, flowers of every colour
    for t in range(3):
        z = t * 0.34; du = 0.9 - t * 0.3
        sb.add('wood', p_box(0.3, 4.4, 0.03), M_at(-W / 2 + du - 0.15 + 0.05, 3.3, FZ + z + 0.3), grain=1)
        for k in range(12):
            if (k + t) % 5 == 4:
                continue
            bucket_of(sb, M_at(0, 0, 0), -W / 2 + du - 0.1 + 0.05, 1.3 + k * 0.36, FZ + z + 0.33, rg)
    for v in (1.1, 3.3, 5.5):
        sb.add('wood', p_box(0.9, 0.05, 0.05), M_at(-W / 2 + 0.5, v, FZ + 0.3))
    sb.solid([(-W / 2, 1.05), (-W / 2 + 0.95, 1.05), (-W / 2 + 0.95, 5.55), (-W / 2, 5.55)], 1.3, 'stand')
    # the right wall: shelves of potted succulents and cacti, big plants on the floor
    def pots(Mw, x0, z, L, depth):
        x = x0 + 0.12
        while x < x0 + L - 0.1:
            r = 0.05 + 0.03 * rg.random()
            sb.add('items', p_lathe([(0, 0), (r * 0.8, 0), (r, r * 1.6), (r * 0.95, r * 1.6), (r * 0.75, 0.01)], 10), Mw @ M_at(x, -0.15, z),
                   cell=['terracotta', 'pot_white', 'pot_green', 'pot_black'][int(rg.integers(0, 4))], bevel=False)
            if rg.random() < 0.5:
                sb.add('items', p_ell(r * 0.8, r * 0.8, r * 0.7, 8, 4), Mw @ M_at(x, -0.15, z + r * 1.5), cell='succulent', bevel=False)
            else:
                sb.add('items', p_ell(r * 0.5, r * 0.5, r * 2.0, 8, 4), Mw @ M_at(x, -0.15, z + r * 1.4), cell='cactus', bevel=False)
            x += 2 * r + 0.05
    wall_shelves(sb, 'R', 1.15, 3.35, 0.3, [0.45, 0.9, 1.35, 1.8], 'wood', 'black', z_top=2.1, cb=pots)
    big_leaf_plant(sb, W / 2 - 0.45, 3.85, 1.5, 5)
    plant(sb, W / 2 - 0.4, 5.7, 1.8, 6, 'terracotta', 0.24, 0.45)
    big_leaf_plant(sb, -W / 2 + 0.45, D - 0.45, 1.3, 7, 'terracotta')
    plant(sb, 0.85, D - 0.45, 1.6, 8, 'pot_white', 0.22, 0.42)
    # the work table: kraft and pink paper on rolls, ribbons, a bouquet being wrapped, loose stems
    tu0, tu1, tv0, tv1 = 0.4, 2.3, 4.35, 5.1
    sb.add('wood', p_box(tu1 - tu0, tv1 - tv0, 0.05), M_at((tu0 + tu1) / 2, (tv0 + tv1) / 2, FZ + 0.88), grain=0)
    for x in (tu0 + 0.05, tu1 - 0.05):
        for y in (tv0 + 0.05, tv1 - 0.05):
            sb.add('black', p_box(0.04, 0.04, 0.88), M_at(x, y, FZ))
    for k, c in enumerate(('kraft', 'wrap_pink')):
        sb.add('items', p_cyl(0.05, 0.9, 12), M_at(tu0 + 0.05, tv1 - 0.12 - k * 0.12, FZ + 0.98, ry=90), cell=c, bevel=False)
    for k in range(4):
        sb.add('items', p_cyl(0.035, 0.03, 12), M_at(tu1 - 0.15 - k * 0.09, tv0 + 0.1, FZ + 0.93), cell=['ribbon', 'petal_pink', 'petal_white', 'petal_yellow'][k], bevel=False)
    sb.add('items', p_box(0.5, 0.4, 0.002), M_at(1.35, 4.7, FZ + 0.931, rz=15), cell='kraft', bevel=False)
    flower_bunch(sb, M_at(1.35, 4.7, FZ + 0.95, ry=80), 0, 0, 0, 12, ['petal_red', 'petal_white'], 0.35, 0.08, 11, 'rose')
    for k in range(6):
        sb.add('items', p_tube([(0.8 + k * 0.05, 4.5, FZ + 0.94), (0.85 + k * 0.05, 4.95, FZ + 0.94)], 0.004, 4), cell='stem', bevel=False)
    sb.solid_rect(tu0 - 0.02, tu1 + 0.02, tv0 - 0.02, tv1 + 0.02, 0.95, 'table')
    till(sb, 2.05, 5.75, 180) if False else None
    # green everywhere: plants hung from the ceiling
    for k, (u, v) in enumerate(((-1.6, 1.0), (-0.3, 2.0), (1.0, 1.0), (-1.2, 3.4), (0.5, 3.2), (2.2, 3.6), (-0.4, 5.0))):
        hanging_plant(sb, u, v, 0.5 + 0.15 * (k % 3), seed=20 + k)
    # light: warm downlights and a strip over the table
    for v in (1.2, 2.6, 4.0):
        downlight(sb, -1.6, v, 50.0, cz=CZ - 0.04); downlight(sb, 0.6, v, 50.0, cz=CZ - 0.04)
    pendant(sb, 1.35, 4.72, 1.95, 'brass', 45.0, 'cone')
    downlight(sb, -1.15, D - 1.3, 45.0, cz=CZ - 0.04)
    # outside: a stepped stand of buckets in front of the glass, potted trees by the door, more pots
    Mo = M_at(-1.3, -0.62, 0)
    for t in range(2):
        sb.add('wood_out', p_box(2.6, 0.32, 0.03), Mo @ M_at(0, (0.16 if t else -0.16), 0.28 + t * 0.3), grain=0)
        for k in range(6):
            bucket_of(sb, Mo, -1.1 + k * 0.44 + 0.1 * t, (0.16 if t else -0.16), 0.31 + t * 0.3, rg, key='items_out', leaves='leaves_out')
    for x in (-1.25, 0, 1.25):
        sb.add('wood_out', p_box(0.05, 0.65, 0.6), Mo @ M_at(x, 0, 0))
    sb.solid([(-2.65, -1.0), (0.05, -1.0), (0.05, -0.25), (-2.65, -0.25)], 1.2, 'stand')
    for u in (0.75, 2.85):
        sb.add('items_out', p_lathe([(0, 0), (0.2, 0), (0.24, 0.45), (0.23, 0.45), (0.19, 0.02)], 16), M_at(u, -0.35, FZ), cell='terracotta', bevel=False)
        sb.add('items_out', p_tube([(u, -0.35, FZ + 0.4), (u + 0.03, -0.35, FZ + 1.2)], 0.025, 6), cell='wood_dark', bevel=False)
        # the crown: a clipped ball of leaves lying like scales on two shells, each a little lifted
        for k in range(420):
            d_ = Vector((rg.normal(), rg.normal(), rg.normal())).normalized(); r_ = (0.30 if k < 280 else 0.23) + 0.03 * rg.random()
            nn = (d_ + 0.45 * Vector((rg.normal(), rg.normal(), rg.normal()))).normalized(); t_ = nn.cross(Vector((rg.normal(), rg.normal(), rg.normal()))).normalized(); q_ = nn.cross(t_)
            Mk = Matrix(((t_.x, q_.x, nn.x, u + d_.x * r_), (t_.y, q_.y, nn.y, -0.35 + d_.y * r_), (t_.z, q_.z, nn.z, FZ + 1.42 + d_.z * r_), (0, 0, 0, 1)))
            sb.add('leaves_out', leaf_part(0.085 + 0.03 * rg.random(), 0.05, droop=0.25, nt=2, ns=2), Mk, cell='foliage' if k % 3 else 'leaf_dark', bevel=False)
        sb.solid_disc(u, -0.35, 0.27, 1.5, 'tree')
    # people
    sb.spot(1.35, 5.65, 0, -1, 'counter')
    for k, (u, v) in enumerate(((1.35, 3.75), (1.0, 3.05))):
        sb.spot(u, v, 0, 1, 'queue')
    sb.spot(-1.75, 2.2, -1, 0, 'browse'); sb.spot(-1.75, 4.1, -1, 0, 'browse'); sb.spot(2.2, 2.2, 1, 0, 'browse'); sb.spot(-0.9, D - 1.4, 0, 1, 'browse')

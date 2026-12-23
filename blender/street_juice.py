"""The juice stall (102), built after photographs of real stands in Tel Aviv: a brick front with a thick timber counter open
to the sidewalk, red nets of oranges hung under it, trays of pomegranates, pyramids of fruit on slanted shelves lined with
artificial grass, bananas and pineapples on hooks, a big press, stacks of cups, chalk menus, neon price cards. The fruit are
scans (fruit_kit.py). Local frame as in street_shops_fit.py: u right, v into the shop, z up."""
import math
import numpy as np
from mathutils import Matrix, Vector

NEON = ['#ff7a1a', '#7be03a', '#ffe22e', '#ff5fa8']


def register(M):
    g = globals()
    for k in dir(M):
        if not k.startswith('__') and k not in g:
            g[k] = getattr(M, k)
    import street_shops_fit as ft, street_shops_r2 as r2
    g.update(blender_jug=ft.blender_jug, bottle=ft.bottle, aframe=r2.aframe, poster=r2.poster)
    M.FITOUT[102] = (juice_mats, juice)


def gen_turf():
    """artificial grass: short bright blades every way (0.25 m a tile)"""
    if 'turf' in GEN:
        return
    from PIL import Image, ImageDraw
    N = 512; r = np.random.default_rng(3); A = Image.new('RGB', (N, N), (18, 62, 22)); H = Image.new('L', (N, N), 20); d, h = ImageDraw.Draw(A), ImageDraw.Draw(H)
    for k in range(9000):
        x, y = r.uniform(0, N, 2); a = r.uniform(0, 6.28); L = r.uniform(8, 20); c = r.uniform(0.6, 1.25); z = int(60 + 180 * k / 9000)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if -30 < x + ox < N + 30 and -30 < y + oy < N + 30:
                    q = (x + ox, y + oy, x + ox + L * math.cos(a), y + oy + L * math.sin(a))
                    d.line(q, fill=(int(40 * c), int(128 * c), int(44 * c)), width=2); h.line(q, fill=z, width=2)
    ps = [os.path.join(S.TMP, 'turf_%s.jpg' % m) for m in ('col', 'nor', 'arm')]; A.save(ps[0], quality=86)
    img_save(height_to_normal(np.asarray(H, np.float32)[::-1] / 255 * 2, 1.5), ps[1], False); Image.new('RGB', (64, 64), (255, 205, 0)).save(ps[2]); GEN['turf'] = tuple(ps); S.TEXSIZE['turf'] = 0.25


def juice_mats():
    n = 102
    common_mats(n, wall_tex='stucco', wall_col='#fff0cf', floor=('cem_juice', '#ffffff'), board='#1d6b3f', letters='#fff3c4')
    gen_cement('cem_juice', ['#efe6d0', '#2f7a5a', '#d99a3a', '#1f4f48'], 0, seed=102)
    gen_turf()
    mdef(n, 'kneewall', 'brick', '#c98468', 0.55)
    mdef(n, 'wtiles', 'wtiles', '#ffffff', 0.8)
    mdef(n, 'wood', 'plywood', '#e2a866', 0.7)
    mdef(n, 'wood_out', 'plywood', '#e2a866', 0.7, lm=False)
    mdef(n, 'turf', 'turf', '#ffffff', 1.0)
    mdef(n, 'turf_out', 'turf', '#ffffff', 1.0, lm=False)
    mdef(n, 'glow', None, '#f2f9ff', lit='#f2f9ff')
    mdef(n, 'glowsign', None, '#e8641b', lit='#ff8a2a')
    mdef(n, 'cup', None, '#f4f8fa', glass=True, alpha=0.5)
    mdef(n, 'dado', 'subway', '#fbfaf4', 0.6)
    mdef(n, 'bulb', None, '#ffc070', lit='#ffb050')
    mdef(n, 'press', None, '#e9e7e1', rough=0.35, metal=0.0)
    mdef(n, 'screen', None, '#bfe0ff', lit='#bfe0ff')
    import fruit_kit
    global FK
    FK = fruit_kit.Kit(S, S.TMP); GEN['fruit'] = FK.files
    mdef(n, 'fruit', 'fruit', '#ffffff', 0.8); mdef(n, 'fruit_out', 'fruit', '#ffffff', 0.8, lm=False)


# ---------------------------------------------------------------- pieces
def put(sb, key, k, M, lod=1):
    sb.add(key, FK.part(k, lod), M, uv='own', bevel=False)


def along_y(k):
    a = int(np.argmax(FK.size(k))); return Matrix.Rotation(math.pi / 2, 4, 'Z') if a == 0 else Matrix.Rotation(math.pi / 2, 4, 'X') if a == 2 else Matrix()


def heap(sb, M, w, d, k, rg, key, layers=3, lod=1):
    """a bay w x d (its floor's middle at M; the front is -y) filled with fruit k, the way that fruit is really laid out"""
    import fruit_kit
    s = [float(x) for x in FK.size(k)] if k != 'watermelon' else [0.27] * 3
    if k == 'carrot':
        R = along_y(k); t = min(s) * 0.95; n = int(w / t)
        for L in range(layers + 1):
            for i in range(n - L):
                put(sb, key, k, M @ M_at((i - (n - L - 1) / 2) * t, rg.normal() * 0.012, t / 2 + L * t * 0.8, rz=rg.normal() * 5 + 180 * (rg.random() < 0.5)) @ R, lod)
    elif k == 'banana':
        n = max(1, int(w / 0.17))
        for L in range(2):
            for i in range(n - L):
                put(sb, key, k, M @ M_at((i - (n - L - 1) / 2) * 0.17, 0.02 + rg.normal() * 0.01, 0.045 + L * 0.075, rz=rg.normal() * 8, rx=-78 + rg.normal() * 6), lod)
    elif k == 'pineapple':
        n = max(1, int(w / 0.135)); m = max(1, int(d / 0.14))
        for j in range(m):
            for i in range(n - (j % 2)):
                put(sb, key, k, M @ M_at((i - (n - (j % 2) - 1) / 2) * 0.135, (j - (m - 1) / 2) * 0.13, s[2] / 2, rz=rg.uniform(0, 360), rx=rg.normal() * 3), lod)
    elif k == 'watermelon':
        h = float(FK.size('melon')[2]); n = max(1, int(w / 0.28))
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.28
            if i % 2 == 0:             # (a cut half, its red face to the street)
                put(sb, key, 'melon', M @ M_at(x, 0.0, 0.12, rz=rg.normal() * 8, rx=62), lod)
            else:
                Mw = M @ M_at(x, 0.0, 0.125, rz=rg.uniform(0, 90), rx=70); put(sb, key, 'melon', Mw @ M_at(0, 0, -h / 2 + 0.004), lod); put(sb, key, 'melon', Mw @ M_at(0, 0, h / 2 - 0.004, rx=180), lod)
    else:
        fruit_kit.pyramid(sb, FK, M, w, d, k, layers, key, rg, lod)


def card(sb, M, x, y, z, txt, col, w=0.19, h=0.135, tilt=0, out=False, sub=None, rz=0):
    hand_sign(sb, M, x, y, z, w, h, [(txt, 0.5)] + ([(sub, 0.24)] if sub else []), bg=col, fg='#141414', key='signs_out' if out else 'signs', tilt=tilt, rz=rz, back=False)


def step_stand(sb, M, L, rows, td, z0, dz, rg, out=False, layers=3, tilt=15, prices=None):
    """slanted shelves lined with turf, stepping up to the back; rows: the fruit of each shelf, front to back, one bay each.
    M: the middle of the stand's floor, the front toward -y"""
    o = '_out' if out else ''; D = td * len(rows); wd, tf, it, fr = 'wood' + o, 'turf' + o, 'items' + o, 'fruit' + o
    sb.add(tf, p_box(L, 0.012, z0 - 0.02), M @ M_at(0, -D / 2 + 0.03, 0.0), bevel=False)
    for x in (-L / 2 + 0.02, L / 2 - 0.02):
        for t in range(len(rows)):
            sb.add(wd, p_box(0.035, td, z0 + t * dz + 0.02), M @ M_at(x, -D / 2 + (t + 0.5) * td, 0))
    for t, row in enumerate(rows):
        Mt = M @ M_at(0, -D / 2 + (t + 0.5) * td, z0 + t * dz, rx=tilt); n = len(row); bw = L / n
        sb.add(wd, p_box(L, td + 0.03, 0.022), Mt @ M_at(0, 0, -0.028), grain=0)
        sb.add(tf, p_box(L - 0.03, td, 0.008), Mt @ M_at(0, 0, -0.006), bevel=False)
        sb.add(wd, p_box(L, 0.018, 0.085), Mt @ M_at(0, -td / 2 - 0.006, -0.03), grain=0)
        for c, k in enumerate(row):
            xc = -L / 2 + (c + 0.5) * bw
            if c:
                sb.add(wd, p_box(0.012, td - 0.02, 0.07), Mt @ M_at(xc - bw / 2, 0, 0), grain=1)
            heap(sb, Mt @ M_at(xc, 0.0, 0.002), bw - 0.03, td - 0.03, k, rg, fr, layers)
            p = (prices or PRICE).get(k)
            if p:
                card(sb, Mt, xc + rg.normal() * 0.03, -td / 2 - 0.022, -0.035, p, NEON[int(rg.integers(0, 4))], tilt=-tilt - 4, out=out, sub='לק"ג' if k not in ('pineapple', 'watermelon') else 'ליחידה', rz=rg.normal() * 3)


PRICE = dict(orange='5.90', pomegranate='9.90', mango='14.90', mango2='16.90', banana='6.90', apple='8.90', kiwi='15.90', lemon='7.90', carrot='4.90', pineapple='22', watermelon='25', lime='19.90')


def net_bag(sb, M, key_f, key_i, n_layers, rg, k='orange', cell='crate_red'):
    """a red net of fruit hanging from a hook at M (its top): the fruit packed in threes, the net drawn tight round them"""
    s = float(FK.size(k)[0]); dz = s * 0.80; h = n_layers * dz; r = s * 0.60; zb = -0.17 - h
    for L in range(n_layers):
        m = 3 if 0 < L < n_layers - 1 else 2 if L else 1
        for j in range(m):
            a = 2 * math.pi * j / m + L * 1.05
            put(sb, key_f, k, M @ M_at(math.cos(a) * r * (m > 1), math.sin(a) * r * (m > 1), zb + dz * (L + 0.5)) @ M_at(0, 0, 0, rz=rg.uniform(0, 360), rx=rg.uniform(0, 180)))
    R = r + s / 2 + 0.003
    def prof(t):            # (the net's radius up the bag: the knot, the bulge, the neck pulled to the hook)
        return R * min(1.0, math.sqrt(max(0.0, t) / 0.14)) if t < 0.62 else R * (1 - ((t - 0.62) / 0.38)) ** 1.5 + 0.006
    z0 = zb - 0.012; H = -z0
    for q in range(8):
        for sg in (-1, 1):
            P = [(prof(t) * math.cos(q / 8 * 6.283 + sg * t * 3.4), prof(t) * math.sin(q / 8 * 6.283 + sg * t * 3.4), z0 + H * t) for t in np.linspace(0.0, 1, 12)]
            sb.add(key_i, p_tube(P, 0.0016, 3, caps=False), M, cell=cell, bevel=False)
    sb.add(key_i, p_tube([(0, 0, z0), (0.004, 0, z0 - 0.035)], 0.007, 5), M, cell=cell, bevel=False)
    sb.add(key_i, p_tube([(0, 0, 0.0), (0, 0.012, 0.018), (0, 0.03, 0.012)], 0.003, 5), M, cell='chrome', bevel=False)


def cup_stack(sb, u, v, z, n, r=0.045, dome=False):
    """clear plastic cups one in another: every rim shows"""
    prof = [(0, 0), (r * 0.72, 0), (r, 0.1)]
    for k in range(n):
        prof += [(r + 0.0025, 0.1 + k * 0.011), (r + 0.0025, 0.104 + k * 0.011), (r - 0.001, 0.106 + k * 0.011)]
    if dome:
        t = 0.1 + n * 0.011; prof += [(r * 0.95, t + 0.02), (r * 0.6, t + 0.042), (0.008, t + 0.05)]
    sb.add('items', p_lathe(prof, 12), M_at(u, v, z), cell='plastic_white', bevel=False)


def jug(sb, M, cell, fill=0.75, h=0.24, r=0.07):
    sb.add('cup', p_lathe([(0, 0), (r * 0.85, 0), (r, h), (r + 0.004, h + 0.004)], 14), M, uv='tri', scale=1.0, bevel=False)
    sb.add('items', p_cyl(r * 0.83, h * fill, 14, r2=r * 0.95), M @ M_at(0, 0, 0.004), cell=cell, bevel=False)
    sb.add('items', p_tube([(r, 0, h * 0.9), (r + 0.05, 0, h * 0.85), (r + 0.05, 0, h * 0.35), (r * 0.92, 0, h * 0.28)], 0.007, 6), M, cell='plastic_white', bevel=False)


def big_press(sb, M, rg):
    """a big automatic citrus press facing -y: steel, a wire chute of oranges winding down to the window where two orange
    drums crush the halves, a tap over a jug, the peel sliding out at the sides"""
    sb.add('press', p_rbox(0.56, 0.42, 0.72, 0.04, 2), M, bevel=False)
    sb.add('press', p_rbox(0.60, 0.46, 0.05, 0.02, 2), M @ M_at(0, 0, 0.72), bevel=False)
    sb.add('black', p_box(0.42, 0.012, 0.34), M @ M_at(0, -0.212, 0.31))
    for x, z, c in ((-0.09, 0.55, 'crate_yellow'), (0.09, 0.55, 'crate_yellow'), (-0.09, 0.40, 'plastic_black'), (0.09, 0.40, 'plastic_black')):
        sb.add('items', p_cyl(0.066, 0.05, 18), M @ M_at(x, -0.215, z, rx=90), cell=c, bevel=False)
        sb.add('items', p_cyl(0.014, 0.012, 8), M @ M_at(x, -0.265, z, rx=90), cell='chrome', bevel=False)
    for x, z in ((-0.02, 0.48), (0.15, 0.475), (-0.16, 0.47)):
        put(sb, 'fruit', 'half_orange', M @ M_at(x, -0.24, z, rx=80, rz=rg.normal() * 15), 0)
    sb.add('case', p_box(0.44, 0.09, 0.36), M @ M_at(0, -0.262, 0.30), uv='tri', scale=1.0, bevel=False)
    sb.add('steel', p_box(0.46, 0.2, 0.02), M @ M_at(0, -0.29, 0.02), grain=0)
    sb.add('items', p_cyl(0.018, 0.07, 10), M @ M_at(0, -0.30, 0.235), cell='chrome', bevel=False)
    jug(sb, M @ M_at(0, -0.31, 0.04, rz=30), 'juice_orange', 0.6, 0.19, 0.06)
    for s_ in (-1, 1):
        sb.add('steel', p_box(0.12, 0.2, 0.012), M @ M_at(s_ * 0.32, -0.05, 0.27, ry=s_ * 38), grain=0)
        sb.add('items', p_rbox(0.16, 0.3, 0.24, 0.02, 2), M @ M_at(s_ * 0.38, -0.04, 0), cell='plastic_black', bevel=False)
        for k in range(4):
            put(sb, 'fruit', 'half_orange', M @ M_at(s_ * 0.38 + rg.normal() * 0.02, -0.12 + k * 0.055, 0.235 + 0.01 * (k % 2), rx=180 * (k % 2) + rg.normal() * 25, ry=rg.normal() * 25))
    # the wire chute: a hopper of rods on top, oranges in it
    Mh = M @ M_at(0, 0.02, 0.77)
    for z, a in ((0.0, 0.18), (0.13, 0.23), (0.26, 0.28)):
        sb.add('items', p_tube([(a * math.cos(q), 0.75 * a * math.sin(q), z) for q in np.linspace(0, 2 * math.pi, 25)], 0.0045, 5, caps=False), Mh, cell='chrome', bevel=False)
    for q in np.linspace(0, 2 * math.pi, 18, endpoint=False):
        sb.add('items', p_tube([(0.18 * math.cos(q), 0.135 * math.sin(q), 0), (0.28 * math.cos(q), 0.21 * math.sin(q), 0.26)], 0.003, 4, caps=False), Mh, cell='chrome', bevel=False)
    for L, (n, a) in enumerate(((6, 0.11), (8, 0.15), (9, 0.18), (7, 0.13), (3, 0.05))):
        for j in range(n):
            q = 2 * math.pi * j / n + L
            put(sb, 'fruit', 'orange', Mh @ M_at(a * math.cos(q), 0.72 * a * math.sin(q), 0.045 + L * 0.066) @ M_at(0, 0, 0, rz=rg.uniform(0, 360), rx=rg.uniform(0, 180)))


def hung_rail(sb, M, x0, x1, z, items, rg, key_i='items', key_f='fruit'):
    """a rail with hooks: bunches of bananas and pineapples hanging by their crowns or a string"""
    sb.add(key_i, p_tube([(x0, 0, z), (x1, 0, z)], 0.012, 8), M, cell='chrome', bevel=False); n = len(items)
    for i, k in enumerate(items):
        x = x0 + (x1 - x0) * (i + 0.5) / n; L = 0.07 + 0.05 * rg.random(); h = float(FK.size(k)[2])
        sb.add(key_i, p_tube([(x, 0, z + 0.012), (x, 0.004, z - L)], 0.0022, 4, caps=False), M, cell='jute', bevel=False)
        put(sb, key_f, k, M @ M_at(x, 0, z - L - h / 2 + 0.012, rz=rg.uniform(0, 360), rx=rg.normal() * 3), 0)


def bulbs(sb, pts, n):
    """festoon lights: a black cable sagging between the points, a warm bulb every so often"""
    for a, b in zip(pts, pts[1:]):
        f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - 0.13 * 4 * t * (1 - t))
        sb.add('items_out', p_tube([f(t) for t in np.linspace(0, 1, 13)], 0.005, 5, caps=False), cell='plastic_black', bevel=False)
        for i in range(n):
            x, y, z = f((i + 0.5) / n)
            sb.add('items_out', p_cyl(0.014, 0.04, 8), M_at(x, y, z - 0.045), cell='plastic_black', bevel=False)
            sb.add('bulb', p_lathe([(0, -0.055), (0.018, -0.045), (0.023, -0.025), (0.02, 0.0), (0.011, 0.012), (0, 0.012)], 10), M_at(x, y, z - 0.055), uv='tri', scale=1.0, bevel=False)


def tilted_tray(sb, M, w, d, k, rg, key_f='fruit', key_i='items', tilt=52, layers=2):
    """a wooden tray stood up toward the street, its fruit in rows (as pomegranates are shown)"""
    Mt = M @ M_at(0, 0, d / 2 * math.sin(math.radians(tilt)) + 0.02, rx=tilt)
    crate(sb, Mt, w, d, 0.10, 'crate_wood', wood=True, key=key_i); s = float(FK.size(k)[0]) * 0.97; nx, ny = int((w - 0.03) / s), int((d - 0.03) / s)
    for j in range(ny):
        for i in range(nx - (j % 2)):
            put(sb, key_f, k, Mt @ M_at((i - (nx - (j % 2) - 1) / 2) * s, (j - (ny - 1) / 2) * s * 0.93, 0.075) @ M_at(0, 0, 0, rz=rg.uniform(0, 360), rx=rg.normal() * 28))
    sb.add(key_i, p_box(w * 0.8, 0.02, d * 0.8), M @ M_at(0, 0.5 * d * math.cos(math.radians(tilt)) + 0.02, 0, rx=-6), cell='crate_wood', bevel=False)


# ---------------------------------------------------------------- the stall
def juice(sb):
    P = sb.P; W, D = P.W, P.D; rg = np.random.default_rng(1020); I = Matrix(); zc = FZ + 1.02
    st_shell(sb, 'floor', 'wall', 'ceiling')
    st_front(sb, 1.65, 1.3, open_span=(-2.95, -0.55), ledge='wood')
    st_facade(sb, '#1d6b3f', '#fff3c4', font=F_DISP, awning=['#e4572e', '#f7f1e1', '#f3a712', '#f7f1e1', '#3a9d5d', '#f7f1e1'], awn_proj=1.45)
    sb.view_front = getattr(sb, 'view_front', None)
    # --- the counter to the street: a thick timber edge on the brick front
    sb.add('wood_out', p_box(2.52, 0.07, 0.17), M_at(-1.75, -0.145, FZ + 0.865), grain=0)
    # what stands on it: a tray of pomegranates, pineapples and nets on the left; cups and straws right of the till
    tilted_tray(sb, M_at(-2.66, 0.02, zc, rz=-8), 0.46, 0.36, 'pomegranate', rg, 'fruit', 'items')
    for x, y, k in ((-2.36, -0.02, 'pomegranate'), (-2.31, 0.10, 'pomegranate'), (-2.27, 0.0, 'pomegranate')):
        put(sb, 'fruit', k, M_at(x, y, zc + 0.045, rz=rg.uniform(0, 360), rx=rg.normal() * 20), 0)
    put(sb, 'fruit', 'half_pomegranate', M_at(-2.36, -0.11, zc + 0.045, rx=35, rz=10), 0)
    put(sb, 'fruit', 'banana', M_at(-1.90, 0.02, zc + 0.05, rz=40, rx=80), 0)
    for x in (-2.12, -1.97):
        put(sb, 'fruit', 'pineapple', M_at(x, 0.14, zc + 0.165, rz=rg.uniform(0, 360)), 0)
    for k, (x, y, n) in enumerate(((-0.84, 0.13, 16), (-0.72, 0.16, 11), (-0.83, 0.25, 9), (-0.70, 0.27, 18))):
        cup_stack(sb, x, y, zc, n, dome=k == 1)
    for k in range(16):          # (paper straws in a tin)
        a = rg.uniform(0, 6.28); q = 0.022 * math.sqrt(rg.random())
        sb.add('items', p_tube([(-0.68 + q * math.cos(a), 0.03 + q * math.sin(a), zc + 0.01), (-0.68 + 2.2 * q * math.cos(a), 0.03 + 2.2 * q * math.sin(a), zc + 0.21)], 0.003, 4), cell=['crate_red', 'crate_green', 'plastic_white', 'crate_yellow'][k % 4], bevel=False)
    sb.add('items', p_cyl(0.036, 0.11, 14), M_at(-0.68, 0.03, zc), cell='chrome', bevel=False)
    # --- the nets under the counter, crates and sacks on the sidewalk (clear of the place where people order)
    for u, L in ((-2.86, 5), (-2.60, 4), (-2.34, 5), (-2.08, 3), (-0.86, 4), (-0.62, 5)):
        net_bag(sb, M_at(u, -0.215, FZ + 0.93), 'fruit_out', 'items_out', L, rg, 'orange' if u != -2.08 else 'lemon', 'crate_red' if u != -2.08 else 'crate_yellow')
    for k, (u, v, z, c, rz) in enumerate(((-2.52, -0.50, 0.0, 'crate_green', 4), (-1.94, -0.54, 0.0, 'crate_blue', -7))):
        Mc = M_at(u, v, FZ + z, rz=rz); crate(sb, Mc, 0.52, 0.36, 0.27, c, key='items_out')
        sb.add('items_out', p_box(0.48, 0.32, 0.01), Mc @ M_at(0, 0, 0.16), cell='cardboard', bevel=False)
        heap(sb, Mc @ M_at(0, 0, 0.17), 0.48, 0.33, 'orange' if k == 0 else 'carrot', rg, 'fruit_out', 3)
        sb.solid_rect(u - 0.28, u + 0.28, v - 0.2, v + 0.2, 0.45, 'crate')
    # --- the display by the door: shelves of pyramids in front of the glass
    step_stand(sb, M_at(0.20, -0.56, FZ), 1.42, [['watermelon'], ['orange', 'mango2'], ['pomegranate', 'apple', 'banana']], 0.27, 0.26, 0.235, rg, out=True)
    sb.solid_rect(-0.54, 0.94, -1.0, -0.12, 1.15, 'stand')
    # neon cards on a string over the display
    for k, (u, a, b) in enumerate(((-0.35, '3 ק"ג', '10 ש"ח'), (0.05, 'רימון', 'מתוק!'), (0.45, 'מנגו', '16.90'), (0.82, 'בננה', '6.90'))):
        card(sb, I, u, -0.24, FZ + 1.66 + 0.02 * (k % 2), a, NEON[k], w=0.27, h=0.36, out=True, sub=b, rz=rg.normal() * 4)
        sb.add('items_out', p_tube([(u, -0.235, FZ + 2.02), (u, -0.235, GT - 0.02)], 0.0016, 3, caps=False), cell='jute', bevel=False)
    # --- bananas, pineapples and nets hang over the counter's outer edge, under the awning
    hung_rail(sb, M_at(0, -0.38, 0), -2.92, -1.98, FZ + 2.16, ['banana', 'pineapple', 'banana', 'banana'], rg, 'items_out', 'fruit_out')
    hung_rail(sb, M_at(0, -0.38, 0), -0.90, -0.50, FZ + 2.16, ['banana', 'banana'], rg, 'items_out', 'fruit_out')
    bulbs(sb, [(-W / 2 + 0.06, -1.02, 2.30), (-1.0, -1.02, 2.30), (1.0, -1.02, 2.30), (W / 2 - 0.06, -1.02, 2.30)], 6)
    # --- the work counter: the press, blenders, a board with cut fruit (the till's place stays clear: u -1.81..-1.02)
    counter_box(sb, -2.95, -0.55, 0.5, 1.1, 1.0, body='wtiles', top='steel')
    big_press(sb, M_at(-2.42, 0.86, FZ + 1.0), rg)
    for u, c in ((-0.88, 'juice_red'), (-0.68, 'juice_green')):
        blender_jug(sb, u, 0.94, c)
    sb.add('wood', p_box(0.30, 0.20, 0.022), M_at(-0.78, 0.66, FZ + 1.0, rz=6), grain=0)
    for k, (h, x, y) in enumerate((('orange', -0.88, 0.62), ('orange', -0.79, 0.70), ('lemon', -0.71, 0.62), ('pomegranate', -0.68, 0.71))):
        put(sb, 'fruit', 'half_' + h, M_at(x, y, FZ + 1.022 + 0.038, rz=rg.uniform(0, 360)), 0)
    # --- behind the seller: a tiled wall with the menu, a back counter with jugs, shelves of fruit
    sb.add('wtiles', p_box(2.45, 0.1, CZ - FZ), M_at(-W / 2 + 1.225, 2.80, FZ), bevel=False)
    sb.solid_rect(-W / 2, -W / 2 + 2.45, 2.75, 2.85, CZ, 'wall')
    counter_box(sb, -W / 2 + 0.02, -W / 2 + 2.40, 2.25, 2.74, 0.92, body='wood', top='marble')
    B = M_at(-W / 2 + 1.225, 2.745, FZ)                      # (the tiled wall's face, looking to the street)
    hand_sign(sb, B, -0.02, -0.02, 1.60, 1.36, 1.00, [('מיצים סחוטים במקום', 0.30), ('תפוזים 12  ·  גזר 14', 0.22), ('רימונים 22  ·  תפוח 15', 0.22), ('גזר תפוז ג\'ינג\'ר 16', 0.22), ('לימונענע גרוסה 14', 0.22), ('קטן / גדול +4', 0.18)], bg='#16241d', fg='#f6f1e2')
    hand_sign(sb, B, 0.96, -0.02, 1.64, 0.52, 0.92, [('שייקים', 0.32), ('בננה תמר 20', 0.22), ('מנגו 22', 0.22), ('אננס קוקוס 24', 0.22), ('תות 22', 0.22)], bg='#16241d', fg='#ffd98a')
    for x0, x1, z in ((-1.17, 0.45, 1.56), (0.48, 1.12, 1.60)):          # (the boards' frames)
        pass
    sb.add('wood', p_box(2.36, 0.24, 0.03), B @ M_at(0, -0.13, 1.30), grain=0)
    for x in (-1.0, 0.0, 1.0):
        sb.add('black', p_box(0.02, 0.2, 0.02), B @ M_at(x, -0.1, 1.28))
    for i, k in enumerate(['pineapple', 'mango2', 'pomegranate', 'pineapple', 'kiwi', 'lemon', 'apple', 'pineapple']):
        Mb = B @ M_at(-1.06 + i * 0.30, -0.13, 1.332)
        if k == 'pineapple':
            put(sb, 'fruit', k, Mb @ M_at(0, 0, 0.165, rz=rg.uniform(0, 360)))
        else:
            sb.add('items', p_lathe([(0, 0), (0.07, 0), (0.115, 0.07), (0.11, 0.07), (0.065, 0.008)], 16), Mb, cell='plastic_white', bevel=False)
            for q in range(5):
                a = q * 1.6; put(sb, 'fruit', k, Mb @ M_at(0.05 * math.cos(a) * (q < 4), 0.05 * math.sin(a) * (q < 4), 0.055 + (0.055 if q == 4 else 0)) @ M_at(0, 0, 0, rz=rg.uniform(0, 360), rx=rg.normal() * 30))
    Bc = M_at(-W / 2 + 1.225, 2.50, FZ + 0.92)
    for i, c in enumerate(('juice_orange', 'juice_carrot', 'juice_red', 'juice_green')):
        jug(sb, Bc @ M_at(-1.0 + i * 0.19, 0.04, 0, rz=rg.uniform(-60, 60)), c, 0.55 + 0.3 * rg.random())
    sb.add('steel', p_rbox(0.44, 0.36, 0.02, 0.01, 1), Bc @ M_at(-0.02, 0, 0.0), bevel=False)              # (a sink's rim, its tap)
    sb.add('black', p_box(0.36, 0.28, 0.004), Bc @ M_at(-0.02, 0, 0.02), bevel=False)
    sb.add('items', p_tube([(-0.02, 0.16, 0.0), (-0.02, 0.16, 0.24), (-0.02, 0.10, 0.29), (-0.02, 0.02, 0.27)], 0.011, 8), Bc, cell='chrome', bevel=False)
    crate(sb, Bc @ M_at(0.50, 0.0, 0.0, rz=5), 0.46, 0.34, 0.13, 'crate_wood', wood=True); heap(sb, Bc @ M_at(0.50, 0.0, 0.03, rz=5), 0.40, 0.29, 'carrot', rg, 'fruit', 3)
    cup_stack(sb, -W / 2 + 2.10, 2.42, FZ + 0.92, 22); cup_stack(sb, -W / 2 + 2.22, 2.46, FZ + 0.92, 14); cup_stack(sb, -W / 2 + 2.12, 2.58, FZ + 0.92, 8, dome=True)
    # --- the right wall: slanted shelves the length of the shop
    R1 = ['orange', 'orange', 'pomegranate', 'watermelon', 'carrot', 'orange', 'lemon', 'watermelon']
    R2 = ['apple', 'mango2', 'pomegranate', 'orange', 'kiwi', 'mango', 'banana', 'apple']
    R3 = ['pineapple', 'pineapple', 'banana', 'lime', 'pineapple', 'pomegranate', 'pineapple', 'banana']
    step_stand(sb, M_at(W / 2 - 0.47, 3.6, FZ, rz=-90), 4.4, [R1, R2, R3], 0.29, 0.38, 0.30, rg)
    sb.solid_rect(W / 2 - 0.95, W / 2, 1.38, 5.82, 1.3, 'stand')
    hung_rail(sb, M_at(W / 2 - 0.30, 3.6, 0, rz=90), -2.1, 2.1, FZ + 2.35, ['banana', 'banana', 'pineapple', 'banana', 'banana', 'pineapple', 'banana', 'banana', 'banana'], rg)
    # --- the back: a glass fridge of bottled juice, stock in crates, a table of cartons
    def fj(Mw, x0, L, z, depth):
        for j, x in enumerate(np.arange(x0 + 0.06, x0 + L - 0.05, 0.082)):
            c = ['bottle_orange', 'juice_carrot', 'juice_red', 'bottle_green'][int((j // 4 + round(z * 3)) % 4)]
            for row in range(3 if rg.random() < 0.85 else 2):
                bottle(sb, Mw, x + rg.normal() * 0.004, -0.60 + row * 0.10, z, c, 0.235, 0.036, cap='plastic_green' if j // 4 % 2 else 'plastic_white')
    fridge(sb, 'B', 0.75, 3, fj, body='steel', sign='סחוט טרי')
    for k, (u, v, z, c, f) in enumerate(((-2.65, 6.6, 0, 'crate_green', 0), (-2.65, 6.6, 0.28, 'crate_green', 0), (-2.65, 6.6, 0.56, 'crate_red', 'orange'), (-2.05, 6.62, 0, 'crate_blue', 0), (-2.05, 6.62, 0.28, 'crate_yellow', 'lemon'),
                                         (-2.66, 6.05, 0, 'crate_red', 0), (-2.66, 6.05, 0.28, 'crate_green', 'apple'))):
        Mc = M_at(u, v, FZ + z, rz=rg.normal() * 4); crate(sb, Mc, 0.54, 0.38, 0.27, c)
        if f:
            heap(sb, Mc @ M_at(0, 0, 0.13), 0.48, 0.33, f, rg, 'fruit', 3); sb.add('items', p_box(0.5, 0.34, 0.01), Mc @ M_at(0, 0, 0.12), cell='cardboard', bevel=False)
    sb.solid([(-W / 2, 5.8), (-1.74, 5.8), (-1.74, D), (-W / 2, D)], 0.85, 'crates')
    for k in range(5):
        sb.add('items', p_box(0.42 - 0.03 * (k % 2), 0.32, 0.24), M_at(-2.72, 3.3 + (k % 3) * 0.44, FZ + (k // 3) * 0.24, rz=90 + rg.normal() * 5), cell='cardboard')
    sb.solid_rect(-W / 2, -2.45, 3.05, 4.45, 0.5, 'cartons')
    # --- light: warm pendants over the counter, warm battens inside, a cool tube under the awning
    for u in (-2.35, -0.85):
        pendant(sb, u, 0.62, 2.25, 'brass', 42.0)
    tube_light(sb, -1.75, 0.9, 2.5, 26.0, 3000); tube_light(sb, 0.6, 1.0, D - 0.9, 24.0, 3000)
    downlight(sb, 1.9, 2.4, 60.0, cz=CZ - 0.04); downlight(sb, 1.9, 3.6, 60.0, cz=CZ - 0.04); downlight(sb, 1.9, 4.8, 60.0, cz=CZ - 0.04)
    # --- white tiles up to a man's height round the room, an island of stock in the middle, sacks of carrots, a table fan
    for a, b, wl in ((0.02, D - 0.02, 1),):
        sb.add('dado', p_box(0.014, b - a, 1.75), M_at(W / 2 - 0.008, (a + b) / 2, FZ), bevel=False)
        sb.add('dado', p_box(0.014, D - 2.9, 1.75), M_at(-W / 2 + 0.008, (D + 2.86) / 2, FZ), bevel=False)
    sb.add('dado', p_box(W - 0.04, 0.014, 1.75), M_at(0, D - 0.008, FZ), bevel=False)
    for k, (x, y, c, f) in enumerate(((-0.52, 3.62, 'crate_green', 'orange'), (0.04, 3.62, 'crate_wood', 'melon'), (-0.52, 4.04, 'crate_red', 'lemon'), (0.04, 4.04, 'crate_yellow', 'pomegranate'))):
        for q in range(2):
            crate(sb, M_at(x, y, FZ + q * 0.28, rz=rg.normal() * 2), 0.54, 0.38, 0.27, c if q else ['crate_blue', 'crate_green', 'crate_wood', 'crate_red'][k], wood=(c == 'crate_wood' and q == 1))
        sb.add('items', p_box(0.5, 0.34, 0.01), M_at(x, y, FZ + 0.41), cell='cardboard', bevel=False)
        heap(sb, M_at(x, y, FZ + 0.42), 0.48, 0.33, f, rg, 'fruit', 3)
        card(sb, I, x + 0.1, y - 0.20 if y < 3.8 else y + 0.2, FZ + 0.74, ['3 ב-10', '8.90', '5.90', '12.90'][k], NEON[k], w=0.18, h=0.13)
    sb.solid_rect(-0.82, 0.34, 3.40, 4.26, 0.75, 'island')
    # (a steel bin with a black bag by the jamb)
    sb.add('steel_out', p_cyl(0.17, 0.58, 22), M_at(-3.04, -0.40, FZ), bevel=False)
    sb.add('items_out', p_lathe([(0.176, 0.44), (0.182, 0.50), (0.178, 0.585), (0.15, 0.60), (0.10, 0.54), (0, 0.50)], 22), M_at(-3.04, -0.40, FZ), cell='plastic_black', bevel=False)
    sb.solid_disc(-3.04, -0.40, 0.2, 0.6, 'bin')
    # --- signs: the sign board's painted fruit, cards inside, an A-frame, the opening hours
    picture(sb, M_at(0, -0.104, 0), -W / 2 + 0.78, GT + 0.07, 1.42, 0.98, ['orange', 'pineapple', 'pomegranate', 'lemon', 'mango2'], 5)
    picture(sb, M_at(0, -0.104, 0), W / 2 - 0.78, GT + 0.07, 1.42, 0.98, ['banana', 'melon', 'apple', 'orange', 'kiwi', 'carrot'], 9)
    aframe(sb, 2.55, -1.2, [('מיץ סחוט', 0.34), 'טרי', 'כוס 12 ש"ח'], rz=-8, bg='#16241d')
    poster(sb, 'l', 4.9, 2.25, 0.55, 0.40, ['בלי סוכר', ('הכל טבעי!', 0.34)], bg='#ffe22e', fg='#141414')
    poster(sb, 'b', -0.75, 2.05, 0.42, 0.55, [('שקית', 0.3), ('תפוזים', 0.3), '3 ק"ג 10'], bg='#ff7a1a', fg='#141414')
    poster(sb, 'r', 2.4, 2.75, 0.62, 0.40, [('פירות טריים', 0.36), ('כל בוקר', 0.34)], bg='#1d6b3f', fg='#fff3c4')
    poster(sb, 'r', 4.7, 2.75, 0.62, 0.40, [('אבטיח', 0.36), ('על הסכין!', 0.34)], bg='#e4372e', fg='#fff3c4')
    # --- a swing bin, a radio on the shelf
    sb.add('items', p_lathe([(0, 0), (0.17, 0), (0.20, 0.52), (0.205, 0.54), (0.16, 0.62), (0.03, 0.64), (0, 0.64)], 20), M_at(0.0, 0.52, FZ), cell='plastic_grey', bevel=False)
    sb.solid_disc(0.0, 0.52, 0.22, 0.6, 'bin')
    sb.add('items', p_rbox(0.26, 0.09, 0.16, 0.012, 1), B @ M_at(0.95, -0.13, 1.332), cell='plastic_black', bevel=False)
    for x_ in (0.88, 1.02):
        sb.add('items', p_cyl(0.045, 0.006, 16), B @ M_at(x_, -0.176, 1.41, rx=90), cell='chrome', bevel=False)
    # --- by the other jamb: stacked crates with oranges on top
    for k in range(2):
        crate(sb, M_at(2.68, -0.38, FZ + k * 0.28, rz=(-3, 5)[k]), 0.52, 0.36, 0.27, ('crate_red', 'crate_green')[k], key='items_out')
    sb.add('items_out', p_box(0.48, 0.32, 0.01), M_at(2.68, -0.38, FZ + 0.40, rz=5), cell='cardboard', bevel=False)
    heap(sb, M_at(2.68, -0.38, FZ + 0.41, rz=5), 0.47, 0.33, 'orange', rg, 'fruit_out', 3)
    sb.solid_rect(2.4, 2.96, -0.6, -0.18, 0.75, 'crates')
    # --- people: the seller behind the counter, the queue on the sidewalk, shoppers inside
    sb.spot(-1.75, 1.55, 0, -1, 'counter')
    for k, (u, v) in enumerate(((-1.5, -0.75), (-1.35, -1.45), (-1.15, -2.1))):
        sb.spot(u, v, 0, 1, 'queue')
    sb.spot(1.65, 2.5, 1, 0, 'browse'); sb.spot(1.65, 4.4, 1, 0, 'browse'); sb.spot(0.6, 5.75, 0, 1, 'browse')


def flip_faces(P):
    P.F = [f[::-1] for f in P.F]
    if P.UV: P.UV = [u[::-1] for u in P.UV]
    return P


def picture(sb, M, x, z, w, h, fruit, seed):
    """fruit printed on the sign board: pictures of the scans on the board's green, in the signs' atlas"""
    from PIL import Image
    import fruit_kit
    if not hasattr(sb, 'sig'):
        sb.sig = SignAtlas(sb.n); sb.nsig = 0
    r = sb.sig.cell(w, h); X, Y, PW, PH = r; rg = np.random.default_rng(seed); im = Image.new('RGB', (PW, PH), (29, 107, 63))
    for i, k in enumerate(fruit * 2):
        a = Image.open(os.path.join(fruit_kit.DIR, 'cut_%s.png' % k)).convert('RGBA'); s = int(PH * {'pineapple': 0.95, 'banana': 0.8, 'melon': 0.7, 'carrot': 0.8, 'kiwi': 0.42, 'lemon': 0.42}.get(k, 0.55))
        a = a.resize((s, s), Image.LANCZOS).rotate(rg.uniform(-25, 25), Image.BICUBIC); n = len(fruit)
        px = int(PW * ((i % n) + 0.5) / n - s / 2 + rg.normal() * 8); py = int(PH * (0.42 if i < n else 0.86) - s / 2); im.paste(a, (px, py), a)
    sb.sig.im.paste(im, (X, Y)); sb.add('signs_out', quad((-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h), sb.sig.uv(r)), M @ M_at(x, 0, z), bevel=False)

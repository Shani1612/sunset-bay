"""Round 2 for the six street shops: what the first renders showed missing. More life on the walls and on the sidewalk
(hand-written posters, an A-frame board, an air conditioner over the sign, a card on the door, a wall clock), calmer
walls, a lighter sun. Wrapped around the fit-outs in street_shops_fit.py (same local frame: u right, v in, z up)."""
import math
import numpy as np


def register(M):
    g = globals()
    for k in dir(M):
        if not k.startswith('__') and k not in g:
            g[k] = getattr(M, k)
    for n, (fm, fb) in list(M.FITOUT.items()):
        M.FITOUT[n] = (_wrap_m(n, fm), _wrap_b(n, fb))


def _wrap_m(n, fm):
    def f():
        fm()
        mdef(n, 'ac_out', 'metal', '#e8e8e4', 0.5, lm=False)
        if n in WALLFIX:
            tex, col = WALLFIX[n]
            mdef(n, 'wall', tex, col, 0.5)
    return f


def _wrap_b(n, fb):
    def f(sb):
        fb(sb)
        common_extras(sb)
        EXTRA[n](sb)
    return f


# (the walls that came out too blotchy or too heavy in round 1)
WALLFIX = {102: ('plaster2', '#fbeccb'), 104: ('plaster2', '#f1e4cc'), 106: ('plaster2', '#e4ecd8')}


def aframe(sb, u, v, lines, rz=10, bg='#1e2a22', fg='#f4f1e8'):
    Ma = M_at(u, v, 0, rz=rz)
    for s_ in (-1, 1):
        sb.add('wood_out', p_box(0.6, 0.03, 0.95), Ma @ M_at(0, s_ * 0.12, 0, rx=s_ * 8))
    hand_sign(sb, Ma, 0, -0.16, 0.22, 0.5, 0.62, lines, bg=bg, fg=fg, key='signs_out', tilt=8)
    sb.solid([(u - 0.35, v - 0.2), (u + 0.35, v - 0.2), (u + 0.35, v + 0.2), (u - 0.35, v + 0.2)], 0.95, 'aframe')


def poster(sb, wall, s, z, w, h, lines, bg='#fff4c2', fg='#c81d25', font=None):
    """a sheet taped to a wall (wall: 'l', 'r', 'b'; s: v on a side wall, u on the back)"""
    W, D = sb.P.W, sb.P.D
    if wall == 'l':
        M = M_at(-W / 2 + 0.012, s, 0, rz=90)
    elif wall == 'r':
        M = M_at(W / 2 - 0.012, s, 0, rz=-90)
    else:
        M = M_at(s, D - 0.012, 0, rz=180)
    hand_sign(sb, M, 0, 0, z - h * 0.2, w * 1.4, h * 1.4, lines, bg=bg, fg=fg, font=font)


def common_extras(sb):
    W = sb.P.W; du = getattr(sb, 'door_u', 0.0)
    # an air conditioner's outdoor unit over the sign, a pipe down the jamb: Tel Aviv's facades all have them
    x = (W / 2 - 0.55) if du < 0 else (-W / 2 + 0.55)
    z = CZ + 0.62
    sb.add('ac_out', p_box(0.8, 0.3, 0.55), M_at(x, -0.2, z), grain=0)
    sb.add('items_out', p_cyl(0.19, 0.012, 20), M_at(x - 0.1, -0.352, z + 0.275, rx=90), cell='plastic_black', bevel=False)
    for k in range(6):
        sb.add('steel_out', p_box(0.36, 0.006, 0.012), M_at(x - 0.1, -0.36, z + 0.13 + k * 0.058), bevel=False)
    for xx in (x - 0.3, x + 0.3):
        sb.add('steel_out', p_box(0.03, 0.35, 0.03), M_at(xx, -0.18, z - 0.03), bevel=False)
    sb.add('items_out', p_tube([(x + 0.32, -0.12, z), (x + 0.32, -0.12, z - 0.35), (W / 2 * (1 if x > 0 else -1) + (0.02 if x > 0 else -0.02), -0.12, z - 0.5)], 0.016, 6),
           cell='plastic_white', bevel=False)
    # a card on the door's glass
    hand_sign(sb, M_at(du, V0 - 0.002, 0), 0, 0, 1.45, 0.26, 0.17, [('פתוח', 0.5)], bg='#f7f3e8', fg='#c81d25', key='signs_out', font=F_DISP)
    # a wall clock over the back wall
    D = sb.P.D
    sb.add('items', p_cyl(0.16, 0.035, 24), M_at(sb.P.W / 2 - 0.9, D - 0.02, 2.35, rx=90), cell='plastic_white', bevel=False)
    sb.add('items', p_box(0.012, 0.004, 0.11), M_at(sb.P.W / 2 - 0.9, D - 0.058, 2.35 - 0.0, ry=35), cell='plastic_black', bevel=False)
    sb.add('items', p_box(0.01, 0.004, 0.14), M_at(sb.P.W / 2 - 0.9, D - 0.06, 2.35, ry=-110), cell='plastic_black', bevel=False)


def x101(sb):
    W, D = sb.P.W, sb.P.D
    poster(sb, 'b', -1.6, 1.75, 0.6, 0.42, [('מבצע!', 0.4), '2 ב-10'], bg='#ffe14d', fg='#c81d25')
    poster(sb, 'b', 1.4, 2.25, 0.5, 0.35, [('קפה', 0.4), 'ב-5 ש"ח'], bg='#ffffff', fg='#1b1b1b')
    poster(sb, 'r', 0.9, 2.45, 0.42, 0.3, ['סיגריות', 'מגיל 18'], bg='#ffffff', fg='#1b1b1b', font=F_SIGN)
    aframe(sb, -2.2, -1.1, [('קפה ומאפה', 0.32), '12 ש"ח', 'פתוח 24/7'], rz=-8)
    # six-packs of water on the sidewalk, one on another
    for k in range(3):
        sb.add('items_out', p_box(0.38, 0.26, 0.33), M_at(-0.95, -0.45, k * 0.33, rz=k * 7), cell='snack3', grain=0)
    sb.solid([(-1.2, -0.65), (-0.7, -0.65), (-0.7, -0.25), (-1.2, -0.25)], 1.0, 'water')


def x102(sb):
    poster(sb, 'b', 0.0, 2.15, 0.9, 0.55, [('תפוזים 12', 0.34), 'גזר 14', 'רימונים 20'], bg='#2b2b2b', fg='#f6efe0')
    poster(sb, 'l', 2.0, 2.2, 0.5, 0.36, [('שייק', 0.4), 'בננה-תמר'], bg='#ffd23f', fg='#1f7a4a')
    poster(sb, 'r', 1.0, 2.3, 0.5, 0.35, ['הכל טבעי!', ('בלי סוכר', 0.24)], bg='#ffffff', fg='#e85d04')
    aframe(sb, 1.85, -1.2, [('מיץ סחוט', 0.34), 'טרי', 'כוס 12 ש"ח'], rz=6, bg='#244c35')
    # oranges in a crate on a stack of crates by the jamb
    for k in range(2):
        crate(sb, M_at(2.7, -0.4, k * 0.3), 0.55, 0.38, 0.29, 'crate_green', key='items_out')
    fruit_pile(sb, M_at(2.7, -0.4, 0.0), 0.5, 0.33, 0.6, 0.04, ['orange', 'orange', 'lemon'], seed=7, key='items_out')
    sb.solid([(2.4, -0.62), (3.0, -0.62), (3.0, -0.18), (2.4, -0.18)], 0.75, 'crates')


def x103(sb):
    W, D = sb.P.W, sb.P.D
    sb.view_back = ((W / 2 - 0.7, D - 0.7, 1.62), (-W / 2 + 1.0, 0.4, 1.1))
    poster(sb, 'r', 2.4, 2.05, 0.95, 0.6, [('פלאפל 15', 0.32), 'שווארמה 32', 'צ\'יפס 10'], bg='#f2b705', fg='#1a1a1a', font=F_SIGN)
    poster(sb, 'r', 4.6, 2.2, 0.5, 0.36, [('עמבה', 0.4), 'חריף?'], bg='#ffffff', fg='#d62828')
    poster(sb, 'b', 1.6, 2.15, 0.46, 0.33, [('כשר', 0.42)], bg='#ffffff', fg='#1f4e8c', font=F_SIGN)
    aframe(sb, 1.9, -1.35, [('פלאפל', 0.36), 'בפיתה 15', 'שווארמה 32'], rz=-6, bg='#b51c1c', fg='#fff6d0')
    # napkins and a sauce bottle on each outside table
    for u in (-2.15, -0.9):
        for dx, c in ((0.08, 'tagw'), (-0.06, 'plastic_red')):
            if c == 'tagw':
                sb.add('items_out', p_box(0.1, 0.06, 0.08), M_at(u + dx, -0.7, FZ + 0.72), cell='tagw', bevel=False)
            else:
                sb.add('items_out', p_cyl(0.025, 0.16, 8), M_at(u + dx, -0.7, FZ + 0.72), cell='plastic_red', bevel=False)


def x104(sb):
    poster(sb, 'r', 2.3, 2.1, 0.55, 0.4, [('רוגלך', 0.38), '35 לקילו'], bg='#f6e7c8', fg='#4a2e1a')
    poster(sb, 'l', 5.8, 2.3, 0.5, 0.36, [('הזמנות', 0.36), 'לאירועים'], bg='#ffffff', fg='#6e4226')
    # a little table out front with a basket of pretzels (bagele)
    Mt = M_at(-2.45, -0.55, 0)
    sb.add('wood_out', p_box(0.6, 0.4, 0.03), Mt @ M_at(0, 0, 0.8), grain=0)
    for x in (-0.26, 0.26):
        for y in (-0.16, 0.16):
            sb.add('steel_out', p_box(0.03, 0.03, 0.8), Mt @ M_at(x, y, 0))
    sb.add('items_out', p_lathe([(0, 0), (0.2, 0), (0.24, 0.12), (0.23, 0.12), (0.19, 0.01)], 16), Mt @ M_at(0, 0, 0.83), cell='basket', bevel=False)
    rg = np.random.default_rng(11)
    for k in range(7):
        a = k / 7 * 2 * math.pi
        sb.add('items_out', p_tube([(0.1 * math.cos(a + t), 0.1 * math.sin(a + t), 0.0) for t in np.linspace(0, 6.0, 14)], 0.022, 6),
               Mt @ M_at(0.06 * math.cos(a), 0.06 * math.sin(a), 0.9 + 0.02 * k, rz=rg.random() * 360, rx=rg.normal() * 15), cell='challah', bevel=False)
    sb.solid([(-2.8, -0.8), (-2.1, -0.8), (-2.1, -0.3), (-2.8, -0.3)], 0.9, 'table')


def x105(sb):
    poster(sb, 'r', 1.4, 2.25, 0.65, 0.42, [('תיקון פנצ\'ר', 0.32), '30 ש"ח'], bg='#ffffff', fg='#141414', font=F_SIGN)
    poster(sb, 'b', -0.2, 2.5, 0.5, 0.34, [('השכרה', 0.4), 'ליום / לשבוע'], bg='#3fd0c0', fg='#141414')
    aframe(sb, 2.3, -1.25, [('תיקונים', 0.34), 'במקום', 'אופניים וקורקינטים'], rz=-10, bg='#141414', fg='#3fd0c0')
    # two tyres hung on the jamb
    for k, z in enumerate((2.05, 1.45)):
        sb.add('items_out', p_tube([(0.3 * math.cos(a), 0.0, 0.3 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)], 0.03, 6, caps=False),
               M_at(sb.P.W / 2 - 0.2, -0.25, z, rz=0), cell='tire', bevel=False)


def x106(sb):
    W, D = sb.P.W, sb.P.D
    sb.view_back = ((W / 2 - 0.75, D - 0.6, 1.62), (-W / 2 + 1.2, 0.3, 1.1))
    poster(sb, 'r', 1.2, 2.2, 0.55, 0.38, [('זר', 0.4), 'מ-40 ש"ח'], bg='#ffffff', fg='#2f6f4a')
    poster(sb, 'b', -1.9, 2.35, 0.5, 0.34, [('משלוחים', 0.36), 'בכל העיר'], bg='#f6d6e3', fg='#7a1f45')
    aframe(sb, -2.4, -1.15, [('פרחים', 0.38), 'לשבת', 'זר 40 ש"ח'], rz=8, bg='#2f4f3a')


EXTRA = {101: x101, 102: x102, 103: x103, 104: x104, 105: x105, 106: x106}

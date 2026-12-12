"""The country's trees and bushes as card trees (limbs of tapered rings, crowns of leaf cards cut out by their
texture's alpha, the cards' normals turned out from the crown's middle so a crown shades as one mass), each in a near
and a light far version (...L), for the game's LOD sets. Original designs; the textures painted here.

    python blender/make_trees.py [--renders DIR]        (Blender's bpy module)

Writes city/assets/trees.glb:
  Eucalyptus 19 m  a river red gum: a pale mottled trunk forking high, an open crown of separate hanging clumps
  Pine       12 m  an Aleppo pine: a leaning trunk, upswept limbs, a flat umbrella crown of needle tufts in layers
  Cypress    10 m  an Italian cypress: a slim flame of scale foliage
  Olive       6 m  a twisted trunk, a round silvery crown
  Shrub     1.6 m  a rounded evergreen bush
  Oleander  2.4 m  a taller bush, flowering pink and white
Materials (the game knows them by name): EucBark, PineBark (the bark; colour and normal maps), and the leaves'
EucLeaves, PineNeedles, CypressLeaves, OliveLeaves, ShrubLeaves, OleanderLeaves (colour with alpha).
"""
import bpy, os, sys, math, random
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import treekit as TK
from treekit import srgb, mix, Canvas, value_noise, fbm, to_srgb

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', 'city', 'assets', 'trees.glb'))
RENDERS = os.path.abspath(A[A.index('--renders') + 1]) if '--renders' in A else None
N = 512


def log(*a):
    print('[trees]', *a, flush=True)


def lum(c):
    return float(0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])


# ---------------------------------------------------------------- the leaves' textures
def pal(rng, cols, t=None):
    """a colour between the palette's stops (t: 0..1, at random if not given)"""
    t = rng.random() if t is None else t
    k = min(len(cols) - 2, int(t * (len(cols) - 1)))
    f = t * (len(cols) - 1) - k
    return mix(srgb(cols[k]), srgb(cols[k + 1]), f) * rng.uniform(0.9, 1.08)


def euc_leaves():
    """five twigs hanging from the card's top, each with narrow sickle leaves hanging from it, grey-green"""
    rng = np.random.default_rng(11); C = Canvas(N)
    cols = ['#3f4f33', '#55664a', '#6a7a58', '#7f8b68']
    for k in range(14):
        x0 = N * (0.06 + 0.88 * k / 13) + rng.uniform(-15, 15); y = rng.uniform(4, 60); x = x0
        L = rng.uniform(0.6, 0.92) * N
        while y < L:
            nx, ny = x + rng.uniform(-10, 10), y + rng.uniform(16, 24)
            C.line(x, y, nx, ny, 2.6 * (1 - y / N) + 0.8, srgb('#6b5a46'))
            for sd in (-1, 1):
                for j in range(2):
                    ang = math.pi / 2 + sd * rng.uniform(0.2, 0.9)
                    Ll = rng.uniform(26, 38)
                    cx, cy = nx + math.cos(ang) * Ll * 0.9, ny + math.sin(ang) * Ll * 0.9
                    C.leaf(cx, cy, Ll, rng.uniform(4.5, 6.5), ang, pal(rng, cols, 0.25 + 0.75 * rng.random() * (0.6 + 0.4 * y / N)), tip=0.75)
            x, y = nx, ny
    return C.rgba()


def pine_needles():
    """tufts of needles radiating from their twigs' tips, seen from above and the side"""
    rng = np.random.default_rng(13); C = Canvas(N)
    cols = ['#34512a', '#466a32', '#5f8040', '#7d9a4f']
    cen = []
    for k in range(22):
        while True:
            a = rng.uniform(0, 2 * math.pi); r = math.sqrt(rng.random()) * 0.36 * N
            p = (N / 2 + r * math.cos(a), N / 2 + r * math.sin(a))
            if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 52 for q in cen) or rng.random() < 0.02:
                break
        cen.append(p)
    for (cx, cy) in cen:
        C.line(N / 2, N / 2, cx, cy, 3.0, srgb('#5a4030'), 1.6)
    for (cx, cy) in cen:
        for k in range(150):
            a = rng.uniform(0, 2 * math.pi); L = rng.uniform(30, 62)
            c = pal(rng, cols, min(1.0, 0.3 + 0.7 * rng.random()))
            C.line(cx, cy, cx + math.cos(a) * L, cy + math.sin(a) * L, 3.0, c, 1.3)
    return C.rgba()


def cypress_leaves():
    """a spray of scale foliage filling an oval with a ragged edge: many short flat sprigs"""
    rng = np.random.default_rng(17); C = Canvas(N)
    cols = ['#2c4524', '#3d5a2e', '#4f6e38', '#668645']
    edge = value_noise(64, 8, 5)
    for k in range(3200):
        a = rng.uniform(0, 2 * math.pi); r = math.sqrt(rng.random())
        ex = 0.47 * (0.6 + 0.4 * edge[int((a / (2 * math.pi)) * 63), 7]) * (0.75 + 0.25 * abs(math.sin(a * 3.5 + 0.7)))
        cx, cy = N / 2 + r * ex * N * math.cos(a), N / 2 + r * ex * N * math.sin(a)
        t = min(1.0, 0.2 + 0.8 * rng.random() * (0.5 + 0.5 * r))
        C.leaf(cx, cy, rng.uniform(7, 11), rng.uniform(2.6, 3.8), a + rng.uniform(-0.7, 0.7) + math.pi / 2 * (k % 2), pal(rng, cols, t), tip=0.4, rib=False)
    return C.rgba()


def broad_leaves(seed, cols, n, Lr, Wr, tip, flowers=None):
    """a cluster of leaves on a transparent ground (lighter outside); flowers: (count, colours) as five-petal heads"""
    rng = np.random.default_rng(seed); C = Canvas(N)
    for k in range(n):
        r = math.sqrt(rng.random()) * 0.45 * N; a = rng.uniform(0, 2 * math.pi)
        cx, cy = N / 2 + r * math.cos(a), N / 2 + r * math.sin(a)
        t = min(1.0, rng.random() * 0.6 + 0.4 * r / (0.45 * N))
        C.leaf(cx, cy, rng.uniform(*Lr), rng.uniform(*Wr), a + rng.uniform(-0.9, 0.9), pal(rng, cols, t), tip=tip)
    if flowers:
        cnt, fc = flowers
        for k in range(cnt):
            r = math.sqrt(rng.random()) * 0.38 * N; a = rng.uniform(0, 2 * math.pi)
            cx, cy = N / 2 + r * math.cos(a), N / 2 + r * math.sin(a)
            for j in range(rng.integers(4, 8)):
                fx, fy = cx + rng.uniform(-16, 16), cy + rng.uniform(-16, 16); c = srgb(fc[rng.integers(len(fc))]) * rng.uniform(0.9, 1.05)
                for p in range(5):
                    pa = p * 2 * math.pi / 5 + rng.uniform(0, 0.3)
                    C.leaf(fx + math.cos(pa) * 5, fy + math.sin(pa) * 5, 5.5, 3.8, pa, c, rib=False)
                C.disc(fx, fy, 2.0, srgb('#f3e7b0'))
    return C.rgba()


def olive_leaves():
    """twigs with narrow leaves, dark grey-green above and silver below (both show)"""
    rng = np.random.default_rng(19); C = Canvas(N)
    top, under = ['#46532f', '#5a6844', '#6b7752'], ['#8a907a', '#9da28c', '#adb19c']
    for k in range(28):
        a0 = rng.uniform(0, 2 * math.pi); r0 = rng.uniform(10, 130); x, y = N / 2 + math.cos(a0) * r0, N / 2 + math.sin(a0) * r0
        a = a0
        for s in range(9):
            a += rng.uniform(-0.35, 0.35); nx, ny = x + math.cos(a) * 22, y + math.sin(a) * 22
            if math.hypot(nx - N / 2, ny - N / 2) > 0.46 * N:
                break
            C.line(x, y, nx, ny, 1.8, srgb('#6a6252'))
            for sd in (-1, 1, -1, 1):
                la = a + sd * rng.uniform(0.4, 1.0); L = rng.uniform(16, 23)
                C.leaf(nx + math.cos(la) * L * 0.9 - math.cos(a) * rng.uniform(0, 10), ny + math.sin(la) * L * 0.9 - math.sin(a) * rng.uniform(0, 10), L, rng.uniform(3.6, 4.8), la,
                       pal(rng, under if rng.random() < 0.4 else top), tip=0.6)
            x, y = nx, ny
    return C.rgba()


# ---------------------------------------------------------------- the barks (tileable: round and up the limb)
def normal_from(h, k):
    n = h.shape[0]
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * n / 2 / k
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * n / 2 / k
    nrm = np.stack([-gx, gy, np.ones_like(h)], -1); nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    return nrm * 0.5 + 0.5


def euc_bark():
    """a gum's smooth bark: cream, its old bark peeling off in grey and tan patches, faint streaks up it"""
    n = N
    p1 = value_noise(n, 6, 41) * 0.6 + value_noise(n, 12, 42) * 0.4
    p2 = value_noise(n, 9, 43) * 0.6 + value_noise(n, 18, 44) * 0.4
    v, u = np.meshgrid(np.arange(n) / n, np.arange(n) / n, indexing='ij')
    streak = 0.5 + 0.5 * np.sin(u * 2 * math.pi * 14 + 3 * fbm(n, 45))
    col = np.ones((n, n, 3)) * srgb('#d6cfbd')
    grey = np.clip((p1 - 0.56) / 0.1, 0, 1)[..., None] * 0.7; tan = np.clip((p2 - 0.62) / 0.1, 0, 1)[..., None] * 0.6
    col = mix(col, srgb('#b3aea2'), grey); col = mix(col, srgb('#bfa57e'), tan)
    col = col * (0.92 + 0.08 * streak)[..., None] * (0.94 + 0.12 * fbm(n, 46))[..., None]
    h = 0.5 + 0.25 * (p1 > 0.6) + 0.15 * (p2 > 0.64) + 0.05 * streak
    return to_srgb(col), normal_from(h, 90.0)


def pine_bark(c0='#6e4430', c1='#8d5c40', c2='#2b1e16'):
    """an old pine's bark: red-brown plates between dark furrows running up it (or the colours given)"""
    n = N
    v, u = np.meshgrid(np.arange(n) / n, np.arange(n) / n, indexing='ij')
    cr = np.abs(np.sin((u * 10 + 0.5 * fbm(n, 51)) * math.pi))
    hc = np.abs(np.sin((v * 5 + u * 3 + 0.9 * fbm(n, 52)) * math.pi))
    furrow = np.clip((0.2 - np.minimum(cr, hc * 4.0 + 0.08)) / 0.2, 0, 1)
    f = fbm(n, 53)
    col = mix(srgb(c0), srgb(c1), f[..., None])
    col = mix(col, srgb(c2), furrow[..., None] * 0.9)
    h = 0.7 - 0.6 * furrow + 0.2 * (f - 0.5)
    return to_srgb(col), normal_from(h, 70.0)


# ---------------------------------------------------------------- the forms
def shell_point(rng, lo=0.45):
    while True:
        v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        if lo < v.length <= 1:
            return v


HI = True
DENSE = 2.2      # (the near versions: this many times the cards, each 0.7 the size: a full crown, no single card shows)


def crown(T, rng, c, r, n, size, up=0.0, hang=0.0, lo=0.45, flat=False):
    """n cards over the shell of the ellipsoid (centre c, radii r), facing out (and up by up)"""
    c, r = Vector(c), Vector(r)
    if HI:
        n, size = int(n * DENSE), size * 0.7
    for i in range(n):
        v = shell_point(rng, lo)
        p = c + Vector((v.x * r.x, v.y * r.y, v.z * r.z))
        nrm = (v.normalized() + Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(-0.2, 0.6) + up)))
        if flat:
            nrm = Vector((nrm.x * 0.35, nrm.y * 0.35, 1.0))
        w, h = size * rng.uniform(0.8, 1.2), size * rng.uniform(0.8, 1.2)
        p.z = max(p.z, 0.5 * math.hypot(w, h) * 0.85 - 0.15 + hang * h)      # (no card into the ground)
        T.card(p, nrm.normalized(), rng.uniform(0, 2 * math.pi), w, h, c, r, hang)


def eucalyptus(name, d):
    rng = random.Random(3); T = TK.Tree(name, 10 if d else 5)
    T.path([(0, 0, -0.25), (0.12, 0.05, 3.0), (0.3, 0.12, 6.0), (0.42, 0.1, 8.2)], 0.5, 0.36)
    fork = Vector((0.42, 0.1, 8.2))
    clumps = [(3.6, 1.2, 14.0, 2.7), (-2.8, 2.0, 14.8, 2.8), (0.8, -3.2, 15.8, 2.6), (-0.9, 0.5, 17.2, 2.5),
              (1.9, 2.6, 12.4, 2.1), (-2.6, -1.6, 12.8, 2.2), (2.9, -1.6, 13.4, 2.0)]
    for i, (x, y, z, r) in enumerate(clumps):
        mid = fork.lerp(Vector((x, y, z - r * 0.4)), 0.5) + Vector((0, 0, 1.0))
        T.path([fork, mid, Vector((x, y, z - r * 0.5))], 0.24 if i < 4 else 0.16, 0.07)
        crown(T, rng, (x, y, z), (r, r, r * 0.72), 30 if d else 8, (2.1 if d else 3.5) * r / 2.6, hang=0.35, lo=0.35)
    return T, 19.0


def pine(name, d):
    rng = random.Random(5); T = TK.Tree(name, 9 if d else 5)
    top = Vector((1.7, 0.5, 8.6))
    T.path([(0, 0, -0.25), (0.45, 0.15, 3.0), (1.1, 0.35, 6.0), top], 0.36, 0.2)
    pads = [(1.9, 0.6, 10.4, 3.0), (-0.9, -0.9, 9.7, 2.5), (3.7, -1.4, 9.9, 2.3), (0.3, 2.3, 9.9, 2.3), (2.3, 2.1, 10.9, 2.0)]
    for i, (x, y, z, r) in enumerate(pads):
        mid = top.lerp(Vector((x, y, z)), 0.55) + Vector((0, 0, 0.5))
        T.path([Vector((1.2, 0.36, 6.4)) if i in (1, 3) else top, mid, Vector((x, y, z - 0.6))], 0.17, 0.06)
        crown(T, rng, (x, y, z), (r, r, 0.85), 26 if d else 7, 1.9 if d else 3.1, flat=True, lo=0.2)
        for k in range(8 if d else 3):          # (the pad's rim: upright tufts, for its side view)
            a = rng.uniform(0, 2 * math.pi); o = Vector((math.cos(a), math.sin(a), 0))
            T.vcard(Vector((x, y, z - 0.75)) + o * r * rng.uniform(0.6, 0.9), o, 1.8 if d else 2.8, 1.5 if d else 1.9, (x, y, z), (r, r, 0.85))
    return T, 12.0


def cypress(name, d):
    rng = random.Random(7); T = TK.Tree(name, 8 if d else 5)
    T.limb((0, 0, -0.25), (0, 0, 1.4), 0.2, 0.16)
    H = 10.0
    def rad(z):
        t = (z - 0.5) / (H - 0.5)
        return 1.15 * min(1.0, (t / 0.22)) ** 0.5 * (1 - t) ** 0.85 + 0.05
    n = 300 if d else 34; size = 1.0 if d else 2.3
    for i in range(n):
        z0 = 0.4 + size * 0.7; z = z0 + (H - 0.6 - z0) * (i + rng.random()) / n
        a = rng.uniform(0, 2 * math.pi); r = rad(z) * rng.uniform(0.55, 0.95)
        o = Vector((math.cos(a), math.sin(a), 0))
        p = Vector((0, 0, z)) + o * r
        nrm = o + Vector((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(-0.1, 0.5)))
        s = size * min(1.0, 0.45 + rad(z))
        T.card(p, nrm.normalized(), rng.uniform(0, 2 * math.pi), s * 0.8, s * 1.25, (0, 0, z), (1, 1, 6))
    for k in range(3):                               # (the column's silhouette: three upright cards round its axis)
        a = k * math.pi / 3 + 0.3; o = Vector((math.cos(a), math.sin(a), 0))
        T.vcard((0, 0, 0.6), o, 2.3, H - 0.55, (0, 0, 5.0), (1, 1, 6))
    return T, H


def olive(name, d):
    rng = random.Random(9); T = TK.Tree(name, 9 if d else 5)
    T.path([(0, 0, -0.2), (0.25, -0.1, 0.9), (-0.1, 0.2, 1.8), (0.15, 0.0, 2.4)], 0.32, 0.22)
    top = Vector((0.15, 0, 2.4))
    for a in (0.3, 2.4, 4.4):
        e = top + Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, 1.6))
        T.path([top, top.lerp(e, 0.5) + Vector((0, 0, 0.2)), e], 0.14, 0.05)
    crown(T, rng, (0.1, 0, 4.1), (2.6, 2.6, 1.75), 120 if d else 30, 1.25 if d else 2.2)
    return T, 6.0


# ---- (v44) the city's street trees
def ficus(name, d):
    """a street ficus: a short smooth grey trunk, five limbs spreading from it, a dense round dark crown"""
    rng = random.Random(41); T = TK.Tree(name, 10 if d else 5)
    top = Vector((0.08, 0.04, 2.3))
    T.path([(0, 0, -0.25), (0.05, 0.0, 1.2), top], 0.34, 0.25)
    for k in range(5):
        a = k * 2 * math.pi / 5 + rng.uniform(-0.3, 0.3)
        e = top + Vector((math.cos(a) * 1.9, math.sin(a) * 1.9, 2.0 + rng.uniform(-0.3, 0.4)))
        T.path([top, top.lerp(e, 0.5) + Vector((0, 0, 0.35)), e], 0.15, 0.06)
    crown(T, rng, (0.05, 0, 5.0), (3.2, 3.2, 2.2), 150 if d else 34, 1.3 if d else 2.4, lo=0.4)
    return T, 7.6


def jacaranda(name, d):
    """a jacaranda: a leaning trunk forking low into three limbs, an open umbrella of clumps of fine leaves and
    lilac flowers"""
    rng = random.Random(43); T = TK.Tree(name, 9 if d else 5)
    fork = Vector((0.35, 0.1, 2.6))
    T.path([(0, 0, -0.25), (0.15, 0.05, 1.3), fork], 0.3, 0.22)
    clumps = [(2.5, 0.6, 6.4, 2.0), (-2.2, 1.3, 6.7, 2.1), (0.4, -2.5, 6.8, 1.9), (0.2, 0.5, 7.4, 2.0), (-1.3, -1.6, 6.2, 1.6)]
    for i, (x, y, z, r) in enumerate(clumps):
        mid = fork.lerp(Vector((x, y, z - r * 0.5)), 0.5) + Vector((0, 0, 0.6))
        T.path([fork, mid, Vector((x, y, z - r * 0.5))], 0.15 if i < 3 else 0.11, 0.05)
        crown(T, rng, (x, y, z), (r, r, r * 0.62), 40 if d else 9, (1.2 if d else 2.2) * r / 2.0, lo=0.35)
    return T, 8.6


def plane(name, d):
    """a plane tree: a tall straight trunk, its bark flaking in patches, limbs rising steeply, a big oval crown of
    large broad leaves"""
    rng = random.Random(47); T = TK.Tree(name, 10 if d else 5)
    top = Vector((0.1, 0, 4.2))
    T.path([(0, 0, -0.25), (0.05, 0.0, 2.0), top], 0.36, 0.26)
    for k in range(4):
        a = k * 2 * math.pi / 4 + 0.4
        e = top + Vector((math.cos(a) * 1.8, math.sin(a) * 1.8, 3.0))
        T.path([top, top.lerp(e, 0.5) + Vector((0, 0, 0.4)), e], 0.17, 0.07)
    crown(T, rng, (0.1, 0, 7.6), (3.4, 3.4, 3.0), 170 if d else 38, 1.6 if d else 2.7, lo=0.4)
    return T, 11.0


def bush(name, d, seed, c, r, n, size, H, stems):
    rng = random.Random(seed); T = TK.Tree(name, 6 if d else 4)
    for k in range(stems):
        a = k * 2 * math.pi / stems
        T.limb((0, 0, -0.1), (math.cos(a) * r[0] * 0.4, math.sin(a) * r[1] * 0.4, c[2]), 0.04, 0.02)
    crown(T, rng, c, r, n, size, lo=0.3)
    return T, H


def shrub(name, d):
    return bush(name, d, 21, (0, 0, 0.72), (1.0, 1.0, 0.78), 44 if d else 12, 0.85 if d else 1.3, 1.6, 3)


def oleander(name, d):
    return bush(name, d, 23, (0, 0, 1.25), (1.05, 1.05, 1.08), 52 if d else 15, 1.0 if d else 1.55, 2.4, 4)


SPECIES = [('Eucalyptus', eucalyptus, 'EucBark', 'EucLeaves'), ('Pine', pine, 'PineBark', 'PineNeedles'),
           ('Cypress', cypress, 'PineBark', 'CypressLeaves'), ('Olive', olive, 'OliveBark', 'OliveLeaves'),
           ('Shrub', shrub, 'PineBark', 'ShrubLeaves'), ('Oleander', oleander, 'PineBark', 'OleanderLeaves'),
           ('Ficus', ficus, 'FicusBark', 'FicusLeaves'), ('Jacaranda', jacaranda, 'JacBark', 'JacarandaLeaves'),
           ('Plane', plane, 'EucBark', 'PlaneLeaves')]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    leaves = {
        'EucLeaves': euc_leaves(), 'PineNeedles': pine_needles(), 'CypressLeaves': cypress_leaves(), 'OliveLeaves': olive_leaves(),
        'ShrubLeaves': broad_leaves(31, ['#2f4c26', '#46682f', '#5f823c', '#7a9a50'], 560, (11, 16), (5.5, 8), 0.3),
        'OleanderLeaves': broad_leaves(37, ['#2a4523', '#3b5a2e', '#4e6e3a', '#62804a'], 380, (24, 34), (4, 6), 0.65,
                                       flowers=(9, ['#e27aa9', '#ef9cc0', '#d65f95', '#f6f0ec'])),
        'FicusLeaves': broad_leaves(41, ['#1d3817', '#2b4d21', '#3c672b', '#56813a'], 700, (10, 15), (5, 7.5), 0.5),
        'JacarandaLeaves': broad_leaves(43, ['#3a5a28', '#4f7334', '#6a8c45', '#86a35a'], 1200, (7, 11), (2.8, 4.4), 0.6,
                                        flowers=(30, ['#8a6fd1', '#9d84de', '#7a5fc4', '#b49ce6'])),
        'PlaneLeaves': broad_leaves(47, ['#3d5e26', '#55782f', '#6f9140', '#8aa955'], 230, (30, 42), (18, 25), 0.35),
    }
    mats = {}
    for k, tex in leaves.items():
        cov = float((tex[..., 3] > 0.5).mean())
        sel = tex[..., 3] > 0.5
        lin = np.where(tex[..., :3] <= 0.04045, tex[..., :3] / 12.92, ((tex[..., :3] + 0.055) / 1.055) ** 2.4)
        L = lum(lin[sel].mean(0))
        log(k, 'alpha coverage %.2f' % cov, 'mean luminance %.3f' % L)
        assert 0.3 <= cov <= 0.8, (k, 'coverage', cov)
        assert L > 0.045, (k, 'too dark', L)
        mats[k] = TK.material(k, tex, alpha=True, rough=0.88)
    for k, fn in (('EucBark', euc_bark), ('PineBark', pine_bark), ('OliveBark', lambda: pine_bark('#6b675e', '#8a857a', '#34312b')),
                  ('FicusBark', lambda: pine_bark('#7d776d', '#9a948a', '#4d4842')), ('JacBark', lambda: pine_bark('#5a4d43', '#776759', '#2d2520'))):
        col, nrm = fn()
        mats[k] = TK.material(k, col, rough=0.85, nrm=nrm)
    obs = []
    for nm, fn, bark, leaf in SPECIES:
        for d in (True, False):
            global HI
            HI = d
            T, H = fn(nm + ('' if d else 'L'), d)
            ob = T.finish([mats[bark], mats[leaf]], H)
            zs = [v.co.z for v in ob.data.vertices]
            top, bot = max(zs), min(zs)
            log(ob.name, 'faces', len(ob.data.polygons), 'height %.2f' % top, 'dims', tuple(round(x, 2) for x in ob.dimensions))
            assert bot > -0.4, (ob.name, 'below the ground', bot)
            assert abs(top - H) / H < (0.08 if d else 0.12), (ob.name, 'height', top, H)
            assert len(ob.data.polygons) <= (3000 if d else 420), (ob.name, 'faces', len(ob.data.polygons))
            ob['height'] = round(top, 2)
            obs.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs:
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', use_selection=True, export_extras=True, export_yup=True,
                              export_apply=True, export_materials='EXPORT', export_image_format='AUTO', export_normals=True)
    log('wrote', OUT, os.path.getsize(OUT) // 1024, 'KB')
    if RENDERS:
        render(obs)


def render(obs):
    os.makedirs(RENDERS, exist_ok=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32
    sc.render.resolution_x, sc.render.resolution_y = 2200, 900
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.62, 0.72, 0.86, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 4.0
    sun.rotation_euler = (math.radians(45), 0, math.radians(35)); sc.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=200); g = bpy.context.active_object
    gm = bpy.data.materials.new('G'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.13, 0.2, 0.07, 1)
    g.data.materials.append(gm)
    cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
    for tag, want in (('hi', lambda o: not o.name.endswith('L')), ('lo', lambda o: o.name.endswith('L'))):
        x = 0.0; sel = [o for o in obs if want(o)]
        for o in obs:
            o.hide_render = o not in sel
        for o in sel:
            wd = max(o.dimensions.x, 2.0); o.location = (x + wd / 2, 0, 0); x += wd + 2.0
        for o in sel:
            o.location.x -= x / 2
        cz = 7.0; cam.location = (0, -x * 0.95, cz + 3); cam.data.lens = 38
        cam.rotation_euler = (Vector((0, 0, cz)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RENDERS, 'Trees_%s.jpg' % tag); sc.render.image_settings.file_format = 'JPEG'
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()

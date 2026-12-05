"""The farm country's things, for the game: made with blender/propkit.py, baked to one texture set, exported to
city/assets/farm.glb.

    python blender/make_farm.py [--size 2048] [--renders DIR]

Every model stands on its origin, its front toward -y (the game's +z), metres. Original designs after the farms of
the American Midwest:

  Farmhouse    a two-storey farmhouse, 12 x 9 m: lap siding (white), a steep gable roof of dark shingles, a porch
               across its front (posts, a rail, steps), double-hung windows with dark shutters, a chimney
  Ranch        a one-storey house with an attached garage, 20 x 9 m: pale yellow siding, a low gable roof, a
               picture window, a stoop
  Barn         a gambrel barn, 14 x 24 m, 13 m to its ridge: red board-and-batten walls, white trim, the big doors
               in the gable end with their white X-braces, a hay door and hood above, a cupola on the ridge
  Silo         a concrete stave silo, 6 m across, 18 m: its hoops, a steel dome, the chute and its ladder
  GrainBin     a galvanised grain bin, 10 m across: corrugated wall 6 m, a cone roof with its cap, a ladder
  MachineShed  a steel machine shed, 18 x 30 m: ribbed walls, a low roof, a big sliding door, a walk door
  Windmill     a water-pumping windmill: a steel lattice tower 10 m, the wheel of 18 blades, the tail vane
  PowerPole    a wooden pole 10 m with a crossarm and three insulators (the game strings the wires)
  FencePost    a timber post for a wire fence (the game strings the wire); BoardFence: 3 white boards, 2.4 m
  Mailbox      a mailbox on its post
  HayBale      a round bale of hay, 1.5 m
  Oak, Spruce  a broad deciduous tree, 14 m, and an evergreen for the windbreaks, 11 m
  Cow          a black beef cow (grazing)
"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import propkit as K
from propkit import Build, RX, RY, RZ

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'city', 'assets')
SIZE = int(A[A.index('--size') + 1]) if '--size' in A else 2048
RENDERS = os.path.abspath(A[A.index('--renders') + 1]) if '--renders' in A else None

K.SPEC.update({
    'siding_white': ('#ecebe5', 0.6, 0.0, 'paint'), 'siding_yellow': ('#e3d6a6', 0.6, 0.0, 'paint'),
    'shingle': ('#3d3b3a', 0.9, 0.0, 'concrete'), 'shingle_brown': ('#5a4a3c', 0.9, 0.0, 'concrete'),
    'barn_red': ('#8e2a20', 0.72, 0.0, 'paint'), 'trim_white': ('#efeee8', 0.5, 0.0, 'paint'),
    'shutter': ('#22302b', 0.5, 0.0, 'paint'), 'steel_roof': ('#9aa0a4', 0.42, 0.7, 'galv'),
    'shed_blue': ('#5d7286', 0.5, 0.3, 'galv'), 'stave': ('#c4bdb0', 0.92, 0.0, 'concrete'),
    'straw': ('#c4aa6c', 0.95, 0.0, 'rope'), 'hide_black': ('#1d1a18', 0.8, 0.0, 'plain'),
    'leaf_dark': ('#243f22', 0.75, 0.0, 'leaf'), 'post_wood': ('#6b5a47', 0.85, 0.0, 'wood'),
    'brick': ('#8a4b3a', 0.9, 0.0, 'concrete'), 'bin_galv': ('#b9bec1', 0.42, 0.45, 'galv'),
    'tractor_green': ('#2f6b2a', 0.45, 0.0, 'paint'), 'tractor_yellow': ('#e2b51e', 0.45, 0.0, 'paint'),
    'tire': ('#1c1c1c', 0.85, 0.0, 'rubber'),
    'mill_galv': ('#9a9fa3', 0.5, 0.4, 'galv'),
})


def lap_wall(b, L, H, key, at, axis, t=0.12, out=1):
    """A wall of lap siding, L long, H tall: its profile a saw of 20 cm boards (each sloping out at its foot)"""
    prof, n = [], max(1, int(H / 0.2))
    for i in range(n):
        z0 = i * H / n
        prof += [(out * (t / 2 + 0.025), z0), (out * t / 2, z0 + H / n - 0.01)]
    prof += [(out * t / 2, H), (-out * t / 2, H), (-out * t / 2, 0)]
    if out < 0:
        prof = prof[::-1]
    # (the prism's profile in the plane across its axis: (a, b) = (across, up))
    b.prism(prof, L, key, axis=axis, at=at)


def roof_slabs(b, W, D, h0, rise, key, over=0.45, along='y', cx=0.0, cy=0.0, t=0.16):
    """A gable roof as two slabs from the eaves (at h0, over past the walls) to the ridge (h0 + rise)"""
    for s in (-1, 1):
        e = (s * (W / 2 + over), h0 - over * rise / (W / 2))       # (the eave, a little lower: the slope carried out)
        r = (0.0, h0 + rise)
        mx, mz = (e[0] + r[0]) / 2, (e[1] + r[1]) / 2
        L = math.hypot(e[0] - r[0], e[1] - r[1]) + 0.05
        ang = math.degrees(math.atan((r[1] - e[1]) / (r[0] - e[0])))   # (the slab's slope, in -90..90)
        if along == 'y':
            b.box((L, D + 2 * over, t), key, at=(cx + mx, cy, mz - t / 2), rot=RY(-ang))
        else:
            b.box((D + 2 * over, L, t), key, at=(cx, cy + mx, mz - t / 2), rot=RX(ang))


def _unused_gable_end(b, W, h0, rise, y, key, thick=0.12, cx=0.0):
    """The triangle of wall under a gable, at y"""
    b.prism([(-W / 2, h0), (W / 2, h0), (0, h0 + rise)], thick, key, axis='y', at=(cx, y, 0))


def window(b, at, w, h, face='-y', shutters=True, key_frame='trim_white'):
    """A double-hung window on a wall's face (at: its sill's centre on the wall's outer face): glass, its frame
    and sash bar, shutters either side"""
    x, y, z = at
    sg = 1 if face[0] == '+' else -1
    if face[1] == 'y':
        P = lambda u, o: (x + u, y + sg * (o + 0.03), z)
        S = lambda a, d, c: (a, d, c)
    else:
        P = lambda u, o: (x + sg * (o + 0.03), y + u, z)
        S = lambda a, d, c: (d, a, c)
    def put(size, key, u, o, dz):
        p = P(u, o)
        b.box(S(*size), key, at=(p[0], p[1], p[2] + dz))
    put((w + 0.16, 0.06, h + 0.16), key_frame, 0, 0.03, -0.08)
    put((w, 0.03, h), 'glass_dark', 0, 0.065, 0)
    put((w, 0.05, 0.05), key_frame, 0, 0.08, h / 2 - 0.025)
    put((0.04, 0.04, h), key_frame, 0, 0.085, 0)
    if shutters:
        for s_ in (-1, 1):
            put((w * 0.45, 0.05, h + 0.1), 'shutter', s_ * (w / 2 + w * 0.26), 0.04, -0.05)


def farmhouse():
    b = Build('Farmhouse')
    W, D, H = 12.0, 9.0, 5.6                     # (two storeys under the eaves)
    b.box((W + 0.3, D + 0.3, 0.6), 'concrete_dark', at=(0, 0, 0))                     # the foundation
    lap_wall(b, W, H, 'siding_white', (0, -D / 2, 0.6), 'x', out=-1)
    lap_wall(b, W, H, 'siding_white', (0, D / 2, 0.6), 'x')
    lap_wall(b, D, H, 'siding_white', (-W / 2, 0, 0.6), 'y', out=-1)
    lap_wall(b, D, H, 'siding_white', (W / 2, 0, 0.6), 'y')
    for x in (-W / 2, W / 2):                                                           # corner boards
        for y in (-D / 2, D / 2):
            b.box((0.2, 0.2, H), 'trim_white', at=(x, y, 0.6))
    rise = 3.3                                                                          # (the ridge along x, ~36 deg)
    for x in (-W / 2, W / 2):                                                           # the gable triangles
        b.prism([(-D / 2, H + 0.6), (D / 2, H + 0.6), (0, H + 0.6 + rise)], 0.12, 'siding_white', axis='x', at=(x, 0, 0))
    roof_slabs(b, D, W, H + 0.6, rise, 'shingle', along='x')
    b.box((W + 1.0, 0.3, 0.25), 'trim_white', at=(0, -D / 2 - 0.45, H + 0.35))         # (fascia boards)
    b.box((W + 1.0, 0.3, 0.25), 'trim_white', at=(0, D / 2 + 0.45, H + 0.35))
    b.box((1.0, 0.8, 3.2), 'brick', at=(W / 2 - 1.6, 1.2, H + 1.6))                     # the chimney
    b.box((1.15, 0.95, 0.15), 'concrete_dark', at=(W / 2 - 1.6, 1.2, H + 4.8))
    # the porch: across the front, 2.4 m deep
    b.box((W + 0.4, 2.6, 0.5), 'concrete_dark', at=(0, -D / 2 - 1.3, 0))
    b.box((W + 0.4, 2.6, 0.08), 'wood_grey', at=(0, -D / 2 - 1.3, 0.5))
    for x in (-W / 2, -W / 4, W / 4, W / 2):
        b.box((0.2, 0.2, 2.6), 'trim_white', at=(x, -D / 2 - 2.45, 0.58))
    b.box((W + 0.6, 2.9, 0.2), 'trim_white', at=(0, -D / 2 - 1.35, 3.15))
    b.box((W + 0.9, 3.2, 0.12), 'shingle', at=(0, -D / 2 - 1.5, 3.35), rot=RX(-8))
    for x0, x1 in ((-W / 2, -1.0), (1.0, W / 2)):                                       # its rail (the steps in the middle)
        b.box((x1 - x0, 0.08, 0.08), 'trim_white', at=((x0 + x1) / 2, -D / 2 - 2.45, 1.45))
        b.box((x1 - x0, 0.06, 0.06), 'trim_white', at=((x0 + x1) / 2, -D / 2 - 2.45, 0.68))
        n = int((x1 - x0) / 0.14)
        for k in range(n):
            b.box((0.04, 0.04, 0.8), 'trim_white', at=(x0 + (k + 0.5) * (x1 - x0) / n, -D / 2 - 2.45, 0.66))
    for k in range(3):                                                                  # steps
        b.box((2.0, 0.32, 0.17 * (3 - k)), 'concrete_dark', at=(0, -D / 2 - 2.76 - k * 0.3, 0))
    # the front door, windows (both storeys), a swing
    b.box((1.1, 0.08, 2.2), 'trim_white', at=(0, -D / 2 - 0.04, 0.6))
    b.box((0.92, 0.06, 2.08), 'shutter', at=(0, -D / 2 - 0.08, 0.62))
    for x in (-3.6, 3.6):
        window(b, (x, -D / 2 - 0.06, 1.5), 1.0, 1.6)
    for x in (-3.6, 0.0, 3.6):
        window(b, (x, -D / 2 - 0.06, 4.1), 0.95, 1.45)
    for y in (-2.0, 2.0):
        for z in (1.5, 4.1):
            window(b, (-W / 2 - 0.06, y, z), 0.95, 1.5, face='-x')
            window(b, (W / 2 + 0.06, y, z), 0.95, 1.5, face='+x')
    for x in (-3.0, 3.0):
        window(b, (x, D / 2 + 0.06, 1.5), 0.95, 1.5, face='+y', shutters=False)
    b.box((1.6, 0.5, 0.06), 'wood_light', at=(-4.4, -D / 2 - 0.6, 0.95))                  # (the porch swing)
    b.box((1.6, 0.06, 0.45), 'wood_light', at=(-4.4, -D / 2 - 0.37, 1.0))
    return b.done()


def ranch():
    b = Build('Ranch')
    W, D, H = 14.0, 9.0, 2.8
    b.box((W + 6.6, D + 0.3, 0.4), 'concrete_dark', at=(3.0, 0, 0))
    lap_wall(b, W, H, 'siding_yellow', (0, -D / 2, 0.4), 'x', out=-1)
    lap_wall(b, W + 6.0, H, 'siding_yellow', (3.0, D / 2, 0.4), 'x')
    lap_wall(b, D, H, 'siding_yellow', (-W / 2, 0, 0.4), 'y', out=-1)
    lap_wall(b, D, H, 'siding_yellow', (W / 2 + 6.0, 0, 0.4), 'y')
    # the garage (its door facing front)
    lap_wall(b, 6.0, H, 'siding_yellow', (W / 2 + 3.0, -D / 2, 0.4), 'x', out=-1)
    b.box((5.0, 0.1, 2.3), 'trim_white', at=(W / 2 + 3.0, -D / 2 - 0.09, 0.4))
    for k in range(5):
        b.box((4.9, 0.04, 0.02), 'paint_grey', at=(W / 2 + 3.0, -D / 2 - 0.15, 0.85 + k * 0.42))
    for x in (-W / 2, W / 2 + 6.0):
        b.prism([(-D / 2, H + 0.4), (D / 2, H + 0.4), (0, H + 0.4 + 1.9)], 0.12, 'siding_yellow', axis='x', at=(x, 0, 0))
    roof_slabs(b, D, W + 6.0, H + 0.4, 1.9, 'shingle_brown', along='x', cx=3.0, over=0.55)
    b.box((W + 7.1, 0.25, 0.22), 'trim_white', at=(3.0, -D / 2 - 0.55, H + 0.2))
    window(b, (-3.8, -D / 2 - 0.06, 1.1), 2.6, 1.5, shutters=False)                      # the picture window
    window(b, (2.0, -D / 2 - 0.06, 1.3), 1.0, 1.2)
    window(b, (5.2, -D / 2 - 0.06, 1.3), 1.0, 1.2)
    b.box((1.0, 0.06, 2.1), 'paint_red', at=(-0.6, -D / 2 - 0.05, 0.4))                    # the door
    b.box((2.2, 1.4, 0.3), 'concrete', at=(-0.6, -D / 2 - 0.7, 0))
    for y in (-2.0, 2.0):
        window(b, (-W / 2 - 0.06, y, 1.2), 1.0, 1.2, face='-x')
    return b.done()


def barn():
    b = Build('Barn')
    W, D, H = 14.0, 24.0, 5.0                     # (the ridge along y: the gable end, its doors, at -y)
    b.box((W + 0.3, D + 0.3, 0.4), 'concrete_dark', at=(0, 0, 0))
    for x in (-W / 2, W / 2):
        b.box((0.2, D, H), 'barn_red', at=(x, 0, 0.4))
        for k in range(int(D / 0.6)):                                                    # battens
            b.box((0.06, 0.08, H), 'barn_red', at=(x + (0.12 if x > 0 else -0.12), -D / 2 + (k + 0.5) * 0.6, 0.4))
    # the gambrel: lower slopes steep, upper slopes shallow (profile across x, at each end and as the roof)
    prof = [(-W / 2, H + 0.4), (-W / 2 + 2.2, H + 0.4 + 4.0), (0, H + 0.4 + 6.0), (W / 2 - 2.2, H + 0.4 + 4.0), (W / 2, H + 0.4)]
    for y in (-D / 2, D / 2):
        b.box((W, 0.2, H), 'barn_red', at=(0, y, 0.4))
        b.prism(prof, 0.2, 'barn_red', axis='y', at=(0, y, 0))
    # the roof: four slabs along y
    pts = [(-W / 2 - 0.5, H + 0.4 - 0.4), (-W / 2 + 2.2, H + 0.4 + 4.0), (0, H + 0.4 + 6.0), (W / 2 - 2.2, H + 0.4 + 4.0), (W / 2 + 0.5, H + 0.4 - 0.4)]
    for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0) + 0.08
        ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
        b.box((L, D + 0.8, 0.15), 'steel_roof', at=((x0 + x1) / 2, 0, (z0 + z1) / 2 - 0.075), rot=RY(-ang))
    # white trim: corners, the gambrel's edge at the front, the doors
    for x in (-W / 2, W / 2):
        for y in (-D / 2, D / 2):
            b.box((0.28, 0.28, H), 'trim_white', at=(x, y, 0.4))
    for (x0, z0), (x1, z1) in zip(prof[:-1], prof[1:]):
        L = math.hypot(x1 - x0, z1 - z0) + 0.1
        ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
        b.box((L, 0.1, 0.25), 'trim_white', at=((x0 + x1) / 2, -D / 2 - 0.12, (z0 + z1) / 2 - 0.12), rot=RY(-ang))
    y = -D / 2 - 0.12
    for x in (-2.2, 2.2):                                                               # the two big doors
        b.box((4.2, 0.1, 4.0), 'barn_red', at=(x, y, 0.4))
        for (a, c) in ((-2.1, 2.1), (2.1, -2.1)):                                       # (their X)
            L = math.hypot(4.2, 4.0)
            b.box((L - 0.2, 0.06, 0.18), 'trim_white', at=(x, y - 0.06, 2.3), rot=RY(math.degrees(math.atan2(4.0, 4.2)) * (1 if a < 0 else -1)))
        for xx in (x - 2.05, x + 2.05):
            b.box((0.16, 0.06, 4.0), 'trim_white', at=(xx, y - 0.06, 0.4))
        b.box((4.2, 0.06, 0.16), 'trim_white', at=(x, y - 0.06, 4.24))
        b.box((4.2, 0.06, 0.16), 'trim_white', at=(x, y - 0.06, 0.4))
    b.box((9.2, 0.18, 0.18), 'iron', at=(0, y - 0.1, 4.5))                              # the doors' track
    b.box((2.4, 0.08, 2.0), 'barn_red', at=(0, y, 7.2))                                 # the hay door, its hood
    for xx in (-1.2, 1.2):
        b.box((0.14, 0.06, 2.0), 'trim_white', at=(xx, y - 0.05, 7.2))
    b.box((2.6, 0.06, 0.14), 'trim_white', at=(0, y - 0.05, 9.2))
    b.box((2.8, 1.4, 0.12), 'steel_roof', at=(0, y - 0.6, 10.0), rot=RX(-25))
    for x in (-4.6, 4.6):                                                               # small windows
        b.box((1.0, 0.08, 1.0), 'trim_white', at=(x, y, 2.6))
        b.box((0.8, 0.06, 0.8), 'glass_dark', at=(x, y - 0.04, 2.7))
    # the cupola on the ridge
    zr = H + 0.4 + 6.0
    b.box((1.6, 1.6, 1.4), 'trim_white', at=(0, 0, zr - 0.3))
    for s in (-1, 1):
        b.box((1.25, 2.0, 0.08), 'steel_roof', at=(s * 0.5, 0, zr + 1.35), rot=RY(-s * 32))
    b.cyl(0.03, 0.03, 1.6, 'iron', at=(0, 0, zr + 1.6), segs=6)
    b.box((0.7, 0.03, 0.25), 'iron', at=(0.15, 0, zr + 2.7))
    # windows along the sides
    for k in range(4):
        for x in (-W / 2 - 0.15, W / 2 + 0.15):
            b.box((0.08, 1.0, 0.8), 'trim_white', at=(x, -7.5 + k * 5, 2.8))
    return b.done()


def silo():
    b = Build('Silo')
    R, H = 3.0, 18.0
    b.cyl(R + 0.3, R + 0.3, 0.4, 'concrete_dark', at=(0, 0, 0), segs=32)
    b.cyl(R, R, H, 'stave', at=(0, 0, 0.4), segs=32, caps=False)
    for k in range(1, 18):                                                              # hoops
        b.cyl(R + 0.03, R + 0.03, 0.05, 'iron', at=(0, 0, 0.4 + k * H / 18), segs=32, caps=False)
    prof = [(R + 0.12, 0)] + [((R + 0.12) * math.cos(a), (R + 0.12) * math.sin(a) * 0.55) for a in [i * math.pi / 2 / 8 for i in range(1, 9)]]
    b.lathe(prof, 'steel_roof', segs=32, at=(0, 0, H + 0.4))
    b.box((0.9, 0.7, H), 'steel_roof', at=(0, -R - 0.3, 0.4))                          # the chute
    for k in range(int(H / 0.4)):                                                       # its ladder
        b.box((0.6, 0.05, 0.05), 'iron', at=(0, -R - 0.68, 0.6 + k * 0.4))
    return b.done()


def grain_bin():
    b = Build('GrainBin')
    R, H = 5.0, 6.0
    b.cyl(R + 0.4, R + 0.4, 0.3, 'concrete', at=(0, 0, 0), segs=40)
    prof = [(R, 0.3)]
    n = int(H / 0.08)
    for i in range(1, n + 1):                                                           # the corrugations (7.6 cm)
        prof.append((R + 0.035 * (1 + math.sin(i * math.pi / 2)) / 2, 0.3 + i * H / n))
    prof.append((R + 0.05, H + 0.3))
    b.lathe(prof, 'bin_galv', segs=48, at=(0, 0, 0))
    roof = [(R + 0.25, H + 0.15), (R * 0.15, H + 0.3 + 3.0), (0.6, H + 0.3 + 3.05)]
    b.lathe(roof + [(0.0, H + 0.3 + 3.05)], 'bin_galv', segs=48, at=(0, 0, 0), smooth=False)
    b.cyl(0.65, 0.5, 0.45, 'bin_galv', at=(0, 0, H + 3.3), segs=16)
    for k in range(16):                                                                 # the roof's ribs
        a = k * 2 * math.pi / 16
        b.tube([(math.cos(a) * (R + 0.2), math.sin(a) * (R + 0.2), H + 0.2), (math.cos(a) * 0.8, math.sin(a) * 0.8, H + 3.25)], 0.04, 'bin_galv', segs=4)
    for s in (-0.25, 0.25):                                                             # the ladder up its side
        b.box((0.05, 0.05, H), 'bin_galv', at=(s, -R - 0.25, 0.3))
    for k in range(int(H / 0.35)):
        b.box((0.5, 0.04, 0.04), 'bin_galv', at=(0, -R - 0.25, 0.5 + k * 0.35))
    b.box((1.0, 0.1, 0.8), 'bin_galv', at=(1.5, -R - 0.05, 0.4))                            # the door
    return b.done()


def machine_shed():
    b = Build('MachineShed')
    W, D, H = 18.0, 30.0, 5.5                    # (the door in the long side, toward -y)
    b.box((D + 0.3, W + 0.3, 0.2), 'concrete', at=(0, 0, 0))
    for y in (-W / 2, W / 2):
        b.box((D, 0.12, H), 'shed_blue', at=(0, y, 0.2))
        for k in range(int(D / 0.3)):                                                    # ribs
            b.box((0.05, 0.05, H), 'shed_blue', at=(-D / 2 + (k + 0.5) * 0.3, y + (-0.08 if y < 0 else 0.08), 0.2))
    for x in (-D / 2, D / 2):
        b.box((0.12, W, H), 'shed_blue', at=(x, 0, 0.2))
        b.prism([(-W / 2, H + 0.2), (W / 2, H + 0.2), (0, H + 0.2 + 2.2)], 0.12, 'shed_blue', axis='x', at=(x, 0, 0))
    roof_slabs(b, W, D, H + 0.2, 2.2, 'steel_roof', along='x', over=0.35, t=0.1)
    b.box((10.0, 0.1, 4.6), 'galv', at=(-4.0, -W / 2 - 0.12, 0.2))                       # the big sliding door
    for k in range(9):
        b.box((10.0, 0.04, 0.04), 'galv', at=(-4.0, -W / 2 - 0.19, 0.6 + k * 0.5))
    b.box((10.4, 0.2, 0.25), 'trim_white', at=(-4.0, -W / 2 - 0.2, 4.85))
    b.box((1.0, 0.08, 2.1), 'trim_white', at=(6.0, -W / 2 - 0.1, 0.2))                   # the walk door
    for x in (-D / 2 - 0.08, D / 2 + 0.08):                                             # corner trim
        for y in (-W / 2 - 0.08, W / 2 + 0.08):
            b.box((0.18, 0.18, H), 'trim_white', at=(x, y, 0.2))
    return b.done()


def windmill():
    b = Build('Windmill')
    Ht = 10.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.tube([(sx * 1.6, sy * 1.6, 0), (sx * 0.35, sy * 0.35, Ht)], 0.05, 'mill_galv', segs=6)
            b.box((0.4, 0.4, 0.3), 'concrete', at=(sx * 1.6, sy * 1.6, 0))
    for k in range(1, 7):                                                               # girts and braces
        z = k * Ht / 7; r = 1.6 - (1.6 - 0.35) * z / Ht
        for a, c in (((-r, -r), (r, -r)), ((r, -r), (r, r)), ((r, r), (-r, r)), ((-r, r), (-r, -r))):
            b.tube([(a[0], a[1], z), (c[0], c[1], z)], 0.025, 'mill_galv', segs=4)
    b.box((0.9, 0.9, 0.06), 'mill_galv', at=(0, 0, Ht - 0.6))                                # the platform
    b.cyl(0.18, 0.18, 0.7, 'iron', at=(0, 0, Ht), segs=10)                              # the head
    hz = Ht + 0.95
    b.cyl(0.15, 0.15, 0.6, 'iron', at=(0, -0.35, hz), rot=RX(90), segs=10)
    for k in range(18):                                                                 # the wheel: 18 curved blades
        a = math.radians(k * 20)
        for r0, r1 in ((0.45, 1.6),):
            cx, cz = math.cos(a), math.sin(a)
            b.box((r1 - r0, 0.02, 0.28), 'mill_galv', at=(cx * (r0 + r1) / 2, -0.75, hz + cz * (r0 + r1) / 2 - 0.14), rot=RY(-math.degrees(a)) @ RX(12))
    for r in (0.45, 1.0, 1.6):
        b.tube([(r * math.cos(math.radians(t)), -0.75, hz + r * math.sin(math.radians(t))) for t in range(0, 361, 20)], 0.025, 'mill_galv', segs=4, closed=True)
    b.tube([(0, 0.0, hz), (0, 2.6, hz + 0.1)], 0.04, 'mill_galv', segs=6)                     # the tail and its vane
    b.box((0.04, 1.6, 1.0), 'mill_galv', at=(0, 2.4, hz - 0.4))
    return b.done()


def power_pole():
    b = Build('PowerPole')
    b.cyl(0.16, 0.12, 10.5, 'post_wood', at=(0, 0, -0.1), segs=10)
    b.box((2.4, 0.11, 0.11), 'post_wood', at=(0, 0, 9.4))
    for x in (-1.05, 1.05):
        b.tube([(x * 0.4, 0, 9.0), (x * 0.95, 0, 9.42)], 0.025, 'iron', segs=4)        # braces
    for x in (-1.0, 0.0, 1.0):
        b.cyl(0.06, 0.05, 0.22, 'plastic_white', at=(x, 0, 9.51 if x else 10.4), segs=8)
    b.cyl(0.25, 0.25, 0.7, 'galv', at=(0.32, 0, 7.6), segs=10)                         # a transformer can
    return b.done()


def fence_post():
    b = Build('FencePost')
    b.cyl(0.07, 0.065, 1.45, 'post_wood', at=(0, 0, -0.1), segs=7)
    return b.done()


def board_fence():
    b = Build('BoardFence')                      # (2.4 m along x: a post at x = -1.2, three boards)
    b.box((0.12, 0.12, 1.35), 'trim_white', at=(-1.2, 0, -0.1))
    for z in (0.35, 0.7, 1.05):
        b.box((2.4, 0.03, 0.15), 'trim_white', at=(0, -0.075, z))
    return b.done()


def mailbox():
    b = Build('Mailbox')
    b.box((0.1, 0.1, 1.05), 'post_wood', at=(0, 0, -0.05))
    b.box((0.22, 0.5, 0.18), 'paint_black', at=(0, 0, 1.0))
    b.cyl(0.11, 0.11, 0.5, 'paint_black', at=(0, 0.25, 1.18), rot=RX(90), segs=12)
    b.box((0.03, 0.08, 0.2), 'paint_red', at=(0.12, 0.05, 1.12))
    return b.done()


def hay_bale():
    b = Build('HayBale')
    b.cyl(0.75, 0.75, 1.5, 'straw', at=(-0.75, 0, 0.75), rot=RY(90), segs=20, bevel=0.12)
    return b.done()


def oak():
    b = Build('Oak')
    b.cyl(0.45, 0.32, 4.0, 'bark', at=(0, 0, -0.2), segs=10)
    for (dx, dy, a) in ((1, 0, 35), (-0.7, 0.7, 40), (-0.3, -1, 38)):
        b.tube([(0, 0, 3.4), (dx * 2.2, dy * 2.2, 6.0), (dx * 3.2, dy * 3.2, 7.5)], 0.18, 'bark', segs=6)
    blobs = [(0, 0, 9.0, 4.2), (2.8, 0.5, 7.6, 3.0), (-2.5, 1.6, 7.8, 3.1), (-0.8, -2.6, 7.7, 3.0), (1.2, 2.4, 9.8, 2.8),
             (-1.4, -0.6, 11.0, 2.6), (1.8, -1.6, 9.6, 2.6)]
    for i, (x, y, z, r) in enumerate(blobs):
        b.ball(r, 'leaf' if i % 3 else 'leaf_olive', at=(x, y, z), sub=3, scale=(1, 1, 0.82), noise=0.22, seed=i + 3)
    return b.done()


def spruce():
    b = Build('Spruce')
    b.cyl(0.25, 0.08, 10.5, 'bark', at=(0, 0, -0.2), segs=8)
    for k in range(7):
        z0 = 1.2 + k * 1.35; r = 3.0 * (1 - k / 7.5) + 0.3
        b.cyl(r, 0.15, 2.4, 'leaf_dark', at=(0, 0, z0), segs=12)
    return b.done()


def cow():
    b = Build('Cow')                              # (facing -y; grazing, its head down)
    b.ball(0.62, 'hide_black', at=(0, 0, 1.12), sub=2, scale=(0.95, 1.85, 1.0))
    b.ball(0.5, 'hide_black', at=(0, -0.75, 1.15), sub=2, scale=(1.0, 0.9, 1.05))       # (the shoulders)
    b.ball(0.48, 'hide_black', at=(0, 0.8, 1.1), sub=2, scale=(1.0, 0.9, 1.0))          # (the hips)
    b.tube([(0, -1.0, 1.25), (0, -1.35, 0.85), (0, -1.5, 0.45)], 0.24, 'hide_black', segs=8)   # the neck, down
    b.ball(0.22, 'hide_black', at=(0, -1.6, 0.35), sub=2, scale=(0.85, 1.6, 0.9))      # the head
    for s in (-1, 1):
        b.ball(0.07, 'hide_black', at=(s * 0.2, -1.5, 0.52), sub=1, scale=(1.6, 0.6, 0.8))   # ears
    for x in (-0.3, 0.3):
        for y in (-0.75, 0.8):
            b.tube([(x, y, 0.95), (x, y + 0.02, 0.45), (x, y, 0.0)], 0.085, 'hide_black', segs=6)
    b.tube([(0, 1.2, 1.25), (0, 1.32, 0.8), (0, 1.3, 0.45)], 0.03, 'hide_black', segs=4)  # the tail
    return b.done()


def tractor():
    b = Build('FarmTractor')                     # (facing -y: the hood forward; 5.2 m long)
    def wheel(x, y, r, w):
        b.cyl(r, r, w, 'tire', at=(x - w / 2, y, r), rot=RY(90), segs=24, bevel=0.08)
        for k in range(14):                                                             # lugs
            a = k * 2 * math.pi / 14
            b.box((w * 0.9, 0.12, 0.06), 'tire', at=(x, y + math.cos(a) * r, r + math.sin(a) * r - 0.03), rot=RX(math.degrees(a) + 90))
        b.cyl(r * 0.55, r * 0.55, 0.06, 'tractor_yellow', at=(x + (w / 2 if x > 0 else -w / 2) - 0.03 * (1 if x > 0 else -1), y, r), rot=RY(90 if x > 0 else -90), segs=20)
    for s_ in (-1, 1):
        wheel(s_ * 1.0, 1.1, 0.85, 0.55)                                               # the big rear wheels
        wheel(s_ * 0.85, -1.8, 0.48, 0.32)
        b.box((0.62, 1.4, 0.08), 'tractor_green', at=(s_ * 1.0, 1.1, 1.75))              # fenders
    b.box((0.9, 2.6, 0.75), 'tractor_green', at=(0, -1.35, 0.95), bevel=0.1)              # the hood
    b.box((0.94, 0.12, 0.6), 'iron', at=(0, -2.68, 1.0))                                  # the grille
    b.box((1.2, 1.6, 0.5), 'iron', at=(0, 0.3, 0.7))                                      # the transmission
    b.cyl(0.07, 0.07, 1.4, 'iron', at=(0.3, -0.9, 1.7), segs=8)                           # the exhaust
    # the cab: posts, roof, glass
    for x in (-0.75, 0.75):
        for y in (0.3, 1.8):
            b.box((0.08, 0.08, 1.6), 'paint_black', at=(x, y, 1.2))
    b.box((1.7, 1.8, 0.12), 'tractor_green', at=(0, 1.05, 2.8))
    b.box((1.5, 0.04, 1.4), 'glass_dark', at=(0, 0.3, 1.3))
    b.box((1.5, 0.04, 1.4), 'glass_dark', at=(0, 1.8, 1.3))
    for x in (-0.75, 0.75):
        b.box((0.04, 1.45, 1.4), 'glass_dark', at=(x, 1.05, 1.3))
    b.box((0.5, 0.5, 0.7), 'paint_black', at=(0, 1.15, 1.2))                             # the seat
    b.box((0.06, 0.06, 0.6), 'paint_black', at=(0, 0.6, 1.3), rot=RX(-30))               # the wheel's column
    b.box((1.6, 0.3, 0.3), 'iron', at=(0, 2.0, 0.55))                                     # the hitch
    return b.done()


ALL = [farmhouse, ranch, barn, silo, grain_bin, machine_shed, windmill, power_pole, fence_post, board_fence, mailbox,
       hay_bale, oak, spruce, cow, tractor]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = [fn() for fn in ALL]
    for ob in obs:
        co = [v.co.z for v in ob.data.vertices]
        assert min(co) > -0.25, (ob.name, 'below the ground', min(co))
        K.log(ob.name, 'dims', tuple(round(d, 2) for d in ob.dimensions), 'verts', len(ob.data.vertices))
    out = os.path.abspath(os.path.join(OUT, 'farm.glb'))
    report = K.bake_and_export(obs, out, size=SIZE, name='Farm', samples=24)
    for n, r in report.items():
        K.log(n, r)
    if RENDERS:
        from mathutils import Vector
        os.makedirs(RENDERS, exist_ok=True)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24
        sc.render.resolution_x, sc.render.resolution_y = 2000, 800
        x = 0.0
        for ob in obs:
            w = max(ob.dimensions.x, 0.8)
            ob.location.x = x + w / 2; x += w + 3.0
        for ob in obs:
            ob.location.x -= x / 2
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(sun)
        cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
        for i, (lo, hi) in enumerate(((0, 6), (6, len(obs)))):
            xs = [obs[k].location.x for k in range(lo, hi)]
            cx = (min(xs) + max(xs)) / 2; span = max(xs) - min(xs) + 20
            for k, ob in enumerate(obs):
                ob.hide_render = not (lo <= k < hi)
            cam.location = (cx, -span * 0.85, span * 0.32); cam.data.lens = 32
            cam.rotation_euler = (Vector((cx, 0, 4)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(RENDERS, 'Farm%d.jpg' % i); sc.render.image_settings.file_format = 'JPEG'
            bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()

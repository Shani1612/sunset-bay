"""The beach and the sea, for the game: made here with blender/propkit.py (shapes, materials, one baked texture set),
exported to city/assets/beach.glb.

    python blender/make_beach.py -- city/assets/beach.glb [--renders DIR] [--size 2048]

  Lounger     a sun lounger: teak slats on a white frame, its back raised 43 degrees about a hinge 0.45 m behind
              its middle, its bed 0.35 m up (the people's Lounge animation is fitted to these), legs into the sand
  Umbrella0-2 a beach umbrella: a wooden pole, eight ribs, striped panels, a scalloped valance, its top 2.45 m
  DeckChair   a folding deck chair: a wooden frame and a striped canvas sling
  Lifeguard   a lifeguard's tower: a hut on steel legs, windows on three sides, a ramp, a flag pole
  Shower      a beach shower: a steel post, a head and a foot tap, a drain grate
  Buoy        a swimming area's float: a yellow ball on its rope's eye
  Marker      a red and white navigation buoy (a can on a float)
  Sailboat    a small yacht (7.5 m): hull, deck, cabin, mast and boom, mainsail and jib
  Motorboat   a 6 m open boat: hull, console with a windscreen, an outboard engine
  JetSki      a personal watercraft (3 m)
  Kayak       a sit-on-top kayak (3.6 m) and its paddle
  Breakwater  a 24 m length of rock breakwater (big rough rocks, heaped)
  Ship        a cargo ship for the horizon (120 m, few details)

The game's axes: x right, y up, z forward; a boat's bow is forward (+z), the lounger's back is behind (-z).
"""
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import propkit as K
from propkit import Build, RX, RY, RZ
from mathutils import Vector

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(A[0] if A and not A[0].startswith('--') else 'city/assets/beach.glb')
RENDERS = os.path.abspath(A[A.index('--renders') + 1]) if '--renders' in A else None
SIZE = int(A[A.index('--size') + 1]) if '--size' in A else 2048
BACK = 43.0                        # the lounger's back, degrees (city/index.html LOUNGER_BACK)


def lounger():
    """(Blender axes: the game's forward +z is -y here: the back rises toward +y)"""
    b = Build('Lounger')
    L, W, top = 1.85, 0.62, 0.35
    hinge_y = 0.45
    for sx in (-1, 1):                                                               # the side rails
        b.box((0.04, L - 0.04, 0.07), 'paint_white', at=(sx * (W / 2 - 0.02), 0, top - 0.085), bevel=0.012)
    for y in (-L / 2 + 0.06, hinge_y - 0.04, L / 2 - 0.06):                          # cross rails
        b.box((W - 0.06, 0.035, 0.04), 'paint_white', at=(0, y, top - 0.075), bevel=0.01)
    n = 15                                                                           # the bed's slats (feet .. hinge)
    for k in range(n):
        y = -L / 2 + 0.05 + k * (hinge_y + L / 2 - 0.08) / (n - 1)
        b.box((W - 0.03, 0.06, 0.024), 'teak', at=(0, y, top - 0.024), bevel=0.006)
    # the back: its frame and slats, raised about the hinge
    rot = RX(BACK)
    def back_part(size, at_local, key):
        vs = b.box(size, key, at=(0, 0, 0), bevel=0.006)
        import bmesh
        for v in vs:
            p = Vector(v.co) + Vector(at_local)
            v.co = rot @ p + Vector((0, hinge_y, top))
    for k in range(9):
        back_part((W - 0.03, 0.06, 0.024), (0, 0.04 + k * 0.072, -0.024), 'teak')
    for sx in (-1, 1):
        back_part((0.035, 0.68, 0.05), (sx * (W / 2 - 0.02), 0.34, -0.07), 'paint_white')
    # (the strut under the back: from the frame to its top)
    b.tube([(0, hinge_y + 0.32, top - 0.06), (0, hinge_y + 0.2, top + 0.2)], 0.012, 'steel', segs=8)
    for sx in (-1, 1):                                                               # the legs, down into the sand
        for y in (-L / 2 + 0.1, L / 2 - 0.1):
            b.box((0.045, 0.045, 0.36), 'paint_white', at=(sx * (W / 2 - 0.05), y, -0.08), bevel=0.01)
    ob = b.done()
    ob['top'], ob['back'], ob['hinge'] = top, BACK, hinge_y
    return ob


def umbrella(i, key):
    b = Build('Umbrella%d' % i)
    b.cyl(0.022, 0.022, 2.35, 'wood_light', at=(0, 0, -0.3), segs=12)               # the pole (into the sand)
    b.cyl(0.03, 0.03, 0.08, 'steel', at=(0, 0, 1.2), segs=12)                        # its joint
    R, z0, h = 1.45, 2.05, 0.42
    # the canopy: eight panels between the ribs, each sagging a little between them
    seg = 64
    prof_rings = []
    import bmesh
    bm = b.bm; before = set(bm.faces)
    rows = 8
    verts = []
    for j in range(rows + 1):
        t = j / rows; row = []
        for i2 in range(seg):
            a = 2 * math.pi * i2 / seg
            sag = 1.0 - 0.06 * t * abs(math.sin(a * 4))                              # (between the ribs)
            r = R * t * sag
            z = z0 + h * (1 - t) ** 1.15
            row.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        verts.append(row)
    for j in range(rows):
        for i2 in range(seg):
            A_, B_ = verts[j], verts[j + 1]
            if j == 0:
                continue
            bm.faces.new((A_[i2], A_[(i2 + 1) % seg], B_[(i2 + 1) % seg], B_[i2]))
    top_c = bm.verts.new((0, 0, z0 + h))
    for i2 in range(seg):
        bm.faces.new((top_c, verts[1][(i2 + 1) % seg], verts[1][i2]))
    faces = [f for f in bm.faces if f not in before]
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    b._set(faces, key)
    # the valance: a scalloped strip hanging from the rim
    before = set(bm.faces)
    top_row = [bm.verts.new((R * 0.995 * math.cos(2 * math.pi * k / seg), R * 0.995 * math.sin(2 * math.pi * k / seg), z0 - 0.005)) for k in range(seg)]
    bot_row = []
    for k in range(seg):
        a = 2 * math.pi * k / seg
        drop = 0.12 + 0.05 * abs(math.cos(a * 8 * 2))
        bot_row.append(bm.verts.new((R * 0.995 * math.cos(a), R * 0.995 * math.sin(a), z0 - drop)))
    for k in range(seg):
        bm.faces.new((top_row[k], top_row[(k + 1) % seg], bot_row[(k + 1) % seg], bot_row[k]))
    b._set([f for f in bm.faces if f not in before], key)
    for k in range(8):                                                               # the ribs and the stretchers
        a = 2 * math.pi * (k + 0.5) / 8
        pts = [(0.03 * math.cos(a), 0.03 * math.sin(a), z0 + h - 0.02)]
        for t in (0.5, 1.0):
            pts.append((R * t * 0.985 * math.cos(a), R * t * 0.985 * math.sin(a), z0 + h * (1 - t) ** 1.15 - 0.012))
        b.tube(pts, 0.007, 'steel', segs=6, bend=0.2)
        b.tube([(0.03 * math.cos(a), 0.03 * math.sin(a), 1.5), (R * 0.5 * math.cos(a), R * 0.5 * math.sin(a), z0 + h * 0.5 ** 1.15 - 0.03)],
               0.005, 'steel', segs=6)
    b.lathe([(0.0, z0 + h - 0.01), (0.03, z0 + h + 0.01), (0.03, z0 + h + 0.05), (0.018, z0 + h + 0.1), (0.0, z0 + h + 0.12)], 'wood_light', segs=12)
    ob = b.done(sharp=70)
    return ob


def deck_chair(key):
    b = Build('DeckChair')
    for sx in (-1, 1):
        b.tube([(sx * 0.28, -0.42, 0.0), (sx * 0.28, 0.3, 0.88)], 0.018, 'wood_light', segs=8)       # the long legs
        b.tube([(sx * 0.25, 0.34, 0.0), (sx * 0.25, -0.18, 0.5)], 0.016, 'wood_light', segs=8)        # the back legs
        b.tube([(sx * 0.28, -0.5, 0.42), (sx * 0.28, 0.05, 0.5)], 0.016, 'wood_light', segs=8)        # the arms
    for y, z in ((-0.42, 0.0), (0.3, 0.88), (0.34, 0.0), (-0.18, 0.5)):
        b.tube([(-0.28, y, z), (0.28, y, z)], 0.014, 'wood_light', segs=8)
    # the sling: canvas hanging between the front bar and the top bar
    import bmesh
    bm = b.bm; before = set(bm.faces); rows = []
    for j in range(9):
        t = j / 8
        y = -0.42 + (0.3 + 0.42) * t; z = 0.38 + (0.88 - 0.38) * t ** 1.4 - 0.16 * math.sin(math.pi * t)
        rows.append([bm.verts.new((x, y, z)) for x in (-0.26, -0.13, 0.0, 0.13, 0.26)])
    for A_, B_ in zip(rows[:-1], rows[1:]):
        for i in range(4):
            bm.faces.new((A_[i], A_[i + 1], B_[i + 1], B_[i]))
    b._set([f for f in bm.faces if f not in before], key)
    ob = b.done(sharp=70)
    return ob


def lifeguard():
    b = Build('Lifeguard')
    W, D, H0 = 3.0, 2.6, 2.4
    for sx in (-1, 1):                                                               # the legs and braces
        for sy in (-1, 1):
            b.cyl(0.07, 0.07, H0 + 0.6, 'galv', at=(sx * (W / 2 - 0.15), sy * (D / 2 - 0.15), -0.6), segs=12)
        b.tube([(sx * (W / 2 - 0.15), -(D / 2 - 0.15), 0.3), (sx * (W / 2 - 0.15), D / 2 - 0.15, H0 - 0.2)], 0.035, 'galv', segs=8)
    b.box((W + 0.6, D + 0.4, 0.15), 'wood_grey', at=(0, -0.2, H0), bevel=0.02)       # the deck (a porch in front)
    for sx in (-1, 1):
        b.box((0.06, D, 1.9), 'paint_white', at=(sx * (W / 2 - 0.03), 0.2, H0 + 0.15), bevel=0.01)
    b.box((W, 0.06, 1.9), 'paint_white', at=(0, D / 2 + 0.17, H0 + 0.15), bevel=0.01)
    b.box((W, 0.06, 0.9), 'paint_white', at=(0, -D / 2 + 0.23, H0 + 0.15), bevel=0.01)   # front wall under the window
    b.box((W - 0.1, 0.05, 0.75), 'glass_dark', at=(0, -D / 2 + 0.23, H0 + 1.05), bevel=0.005)   # the windows
    for sx in (-1, 1):
        b.box((0.05, D - 0.6, 0.6), 'glass_dark', at=(sx * (W / 2 - 0.03), 0.2, H0 + 1.1), bevel=0.005)
    b.box((W + 0.5, D + 0.6, 0.12), 'paint_red', at=(0, 0.1, H0 + 2.05), bevel=0.03)    # the roof
    b.box((W + 0.3, D + 0.4, 0.12), 'paint_white', at=(0, 0.1, H0 + 2.17), bevel=0.03)
    # the porch's rail
    b.tube([(-W / 2 - 0.25, -D / 2 - 0.35, H0 + 0.15), (-W / 2 - 0.25, -D / 2 - 0.35, H0 + 1.1), (W / 2 + 0.25, -D / 2 - 0.35, H0 + 1.1),
            (W / 2 + 0.25, -D / 2 - 0.35, H0 + 0.15)], 0.025, 'paint_white', segs=8, bend=0.05)
    # the ramp
    b.box((1.0, 3.6, 0.08), 'wood_grey', at=(W / 2 + 0.9, 1.0, 0.0), rot=RX(-34), bevel=0.01)
    b.cyl(0.03, 0.03, 4.2, 'paint_white', at=(-W / 2 - 0.2, -D / 2 - 0.3, H0 + 0.15), segs=8)   # the flag pole
    b.box((0.02, 0.6, 0.4), 'canvas_red', at=(-W / 2 - 0.2, -D / 2, H0 + 3.85))
    ob = b.done()
    ob['r'] = 2.2
    return ob


def shower():
    b = Build('Shower')
    b.box((0.9, 0.9, 0.06), 'concrete', at=(0, 0, -0.02), bevel=0.01)
    b.box((0.5, 0.5, 0.02), 'steel', at=(0, 0, 0.04), bevel=0.004)                  # the grate
    b.cyl(0.05, 0.05, 2.35, 'steel', at=(0, 0.25, 0.04), segs=16)
    b.tube([(0, 0.25, 2.35), (0, 0.25, 2.45), (0, 0.05, 2.45)], 0.025, 'steel', segs=10, bend=0.08)
    b.cyl(0.08, 0.06, 0.04, 'steel', at=(0, 0.02, 2.4), segs=16)
    b.cyl(0.02, 0.02, 0.12, 'steel', at=(0, 0.25, 0.5), segs=8, rot=RX(90))
    b.box((0.06, 0.05, 0.08), 'steel', at=(0, 0.13, 1.1), bevel=0.01)              # the push button
    ob = b.done()
    ob['r'] = 0.45
    return ob


def buoy():
    b = Build('Buoy')
    b.ball(0.25, 'buoy_yellow', at=(0, 0, 0.0), sub=3)
    b.tube([(0, 0, 0.24), (0, 0, 0.3)], 0.03, 'steel', segs=6)
    b.tube([(0.04 * math.cos(a), 0, 0.33 + 0.04 * math.sin(a)) for a in [2 * math.pi * k / 10 for k in range(10)]], 0.008, 'steel', segs=5, closed=True, bend=0.0)
    return b.done()


def marker():
    b = Build('Marker')
    b.cyl(0.55, 0.5, 0.45, 'buoy_orange', at=(0, 0, -0.25), segs=24, bevel=0.06)
    b.cyl(0.2, 0.2, 1.5, 'plastic_red', at=(0, 0, 0.2), segs=20, bevel=0.03)
    b.cyl(0.205, 0.205, 0.3, 'plastic_white', at=(0, 0, 0.8), segs=20)
    b.cyl(0.12, 0.0, 0.3, 'plastic_red', at=(0, 0, 1.7), segs=20)
    return b.done()


def hull(b, L, B, H, key, deck_key, keel=0.0, sheer=0.15):
    """A hull lofted from stations: its bow at +y (the game's +z after export is -y: turned at the end)."""
    import bmesh
    bm = b.bm; before = set(bm.faces)
    st = 14; ring = 12
    rows = []
    for i in range(st + 1):
        t = i / st                                     # 0 stern, 1 bow
        y = -L / 2 + L * t
        half = B / 2 * (math.sin(math.pi * min(1.0, 0.25 + t * 0.85)) ** 0.6 if t > 0.55 else 1.0) * (0.86 + 0.14 * math.sin(math.pi * t * 0.9))
        if t > 0.97:
            half *= 0.25
        depth = H * (1.0 - 0.45 * max(0.0, t - 0.6) / 0.4) + keel * math.sin(math.pi * t)
        top = H * 0.0 + sheer * (2 * t - 1) ** 2 + 0.0
        row = []
        for k in range(ring + 1):
            a = math.pi * k / ring                     # 0 starboard deck edge .. pi port deck edge
            x = half * math.cos(a)
            z = top - depth * math.sin(a) ** 0.8
            row.append(bm.verts.new((x, y, z)))
        rows.append(row)
    for A_, B_ in zip(rows[:-1], rows[1:]):
        for k in range(ring):
            bm.faces.new((A_[k], A_[k + 1], B_[k + 1], B_[k]))
    hull_faces = [f for f in bm.faces if f not in before]
    before = set(bm.faces)
    for A_, B_ in zip(rows[:-1], rows[1:]):                                         # the deck
        bm.faces.new((A_[0], B_[0], B_[ring], A_[ring]))
    bm.faces.new([rows[0][k] for k in range(ring + 1)])                              # the transom
    deck = [f for f in bm.faces if f not in before]
    bmesh.ops.recalc_face_normals(bm, faces=hull_faces + deck)
    b._set(hull_faces, key); b._set(deck, deck_key, smooth=False)


def turned(ob):
    """(Blender's -y is the game's +z: the boats were built with their bows to +y)"""
    import bmesh
    me = ob.data
    for v in me.vertices:
        v.co.y = -v.co.y; v.co.x = -v.co.x
    return ob


def sailboat():
    b = Build('Sailboat')
    hull(b, 7.5, 2.5, 0.75, 'hull_white', 'teak', keel=0.25, sheer=0.12)
    b.box((2.2, 2.6, 0.45), 'hull_white', at=(0, -0.4, 0.05), bevel=0.08)            # the cabin
    b.box((1.6, 0.05, 0.18), 'glass_dark', at=(0, 0.9, 0.22), bevel=0.02)
    b.box((0.3, 1.2, 1.1), 'antifoul', at=(0, -0.2, -1.6), bevel=0.05)               # the keel
    b.cyl(0.07, 0.05, 9.5, 'alu', at=(0, 0.8, 0.0), segs=12)                         # the mast
    b.cyl(0.05, 0.05, 3.2, 'alu', at=(0, 0.8, 1.1), segs=10, rot=RX(-90))            # the boom (aft)
    import bmesh
    bm = b.bm
    before = set(bm.faces)                                                           # the mainsail (a little full)
    pts = [[bm.verts.new((0.12 * math.sin(math.pi * u) * (1 - v), 0.8 - 3.1 * u * (1 - v * 0.95), 1.15 + 8.1 * v)) for u in (0.0, 0.25, 0.5, 0.75, 1.0)]
           for v in (0.0, 0.25, 0.5, 0.75, 0.98)]
    for A_, B_ in zip(pts[:-1], pts[1:]):
        for i in range(4):
            bm.faces.new((A_[i], A_[i + 1], B_[i + 1], B_[i]))
    b._set([f for f in bm.faces if f not in before], 'sail')
    before = set(bm.faces)                                                           # the jib
    jib = [bm.verts.new(p) for p in ((0, 3.6, 0.6), (0, 0.85, 8.6), (0.15, 1.3, 0.7))]
    bm.faces.new(jib)
    b._set([f for f in bm.faces if f not in before], 'sail')
    b.tube([(0, 3.65, 0.55), (0, 0.8, 9.45), (0, -3.7, 0.5)], 0.008, 'steel', segs=5, bend=0.01)   # the stays
    b.tube([(-1.15, -3.0, 0.4), (-1.2, 1.5, 0.35), (-0.4, 3.3, 0.45)], 0.015, 'steel', segs=6, bend=0.3)   # the rails
    b.tube([(1.15, -3.0, 0.4), (1.2, 1.5, 0.35), (0.4, 3.3, 0.45)], 0.015, 'steel', segs=6, bend=0.3)
    ob = turned(b.done(sharp=50))
    ob['len'] = 7.5
    return ob


def loft(b, secs, key, seg=24, p=2.6):
    """a sculpted shell through sections along y: (y, middle x, middle z, half width, half height[, squareness])"""
    import bmesh
    rows = []
    for q in secs:
        y, x0, z0, hw, hh = q[:5]; e = 2 / (q[5] if len(q) > 5 else p); row = []
        for k in range(seg):
            a = 2 * math.pi * k / seg; u, v = math.cos(a), math.sin(a)
            row.append(b.bm.verts.new((x0 + hw * math.copysign(abs(u) ** e, u), y, z0 + hh * math.copysign(abs(v) ** e, v))))
        rows.append(row)
    F = [b.bm.faces.new((rows[j][i], rows[j][(i + 1) % seg], rows[j + 1][(i + 1) % seg], rows[j + 1][i])) for j in range(len(rows) - 1) for i in range(seg)]
    F += [b.bm.faces.new(rows[0][::-1]), b.bm.faces.new(rows[-1])]
    bmesh.ops.recalc_face_normals(b.bm, faces=F); b._set(F, key, True)


def shell(b, st, key):
    """an open skin through rows of points"""
    import bmesh
    R = [[b.bm.verts.new(p) for p in r] for r in st]; F = [b.bm.faces.new((A_[k], A_[k + 1], B_[k + 1], B_[k])) for A_, B_ in zip(R[:-1], R[1:]) for k in range(len(A_) - 1)]
    bmesh.ops.recalc_face_normals(b.bm, faces=F); b._set(F, key, True); return R


def motorboat():
    """a 6 m open boat: a coaming round the cockpit with a rubbing strake, a moulded console with a framed screen, a cushioned bench, a bow rail, an outboard"""
    b = Build('Motorboat'); L, B = 6.0, 2.2
    def edge(t): return (B / 2 * (1 - max(0, (t - 0.38) / 0.62) ** 2.3) + 0.14 * min(1, max(0, t - 0.8) / 0.2)) * (0.90 + 0.10 * min(1, t * 3)), -L / 2 + L * t, 0.24 * max(0, t - 0.25) ** 1.5
    T_ = [k / 28 for k in range(29)]; E = [edge(t) for t in T_]; rows = []; dk = []
    for t, (x, y, z) in zip(T_, E):                                                  # the V hull with its chine, a bow that rakes up; the floor
        up = max(0, (t - 0.5) / 0.5) ** 2; kz = -0.74 + (0.70 + z) * up; h = [(x, z), (x * 0.96, z - 0.24 * (1 - 0.7 * up)), (x * 0.86, z - 0.46 * (1 - 0.8 * up)), (x * 0.45, z * 0.4 + kz * 0.6 - 0.12 * (1 - up)), (0, kz)]; rows.append([(u, y, q) for u, q in h] + [(-u, y, q) for u, q in h[-2::-1]]); dk.append([(-x + 0.05, y, z * 0.9), (0, y, z * 0.9), (x - 0.05, y, z * 0.9)])
    shell(b, rows, 'hull_blue'); shell(b, dk, 'plastic_white'); b.bm.faces.new([b.bm.verts.new(p) for p in rows[0]]).material_index = b._mi('hull_blue')
    for s in (-1, 1):                                                                # the sides: outside, a rounded top, inside
        shell(b, [[(s * x, y, z - 0.02), (s * (x + 0.03), y, z + 0.16), (s * (x + 0.02), y, z + 0.30), (s * (x - 0.02), y, z + 0.335), (s * (x - 0.08), y, z + 0.335), (s * (x - 0.12), y, z + 0.30), (s * (x - 0.13), y, z - 0.02)] for x, y, z in E], 'plastic_white')
        b.tube([(s * (x + 0.035), y, z + 0.15) for x, y, z in E], 0.028, 'rubber', segs=8, bend=0); b.tube([(s * (x - 0.05), y, z + 0.34 + 0.24 * min(1, k / 3)) for k, (x, y, z) in enumerate(E[17:27])], 0.014, 'chrome', segs=8, bend=0)
        for k in (20, 23): x, y, z = E[k]; b.tube([(s * (x - 0.05), y, z + 0.33), (s * (x - 0.05), y, z + 0.58)], 0.011, 'chrome', segs=6)
        for k in (2, 15): x, y, z = E[k]; b.tube([(s * (x - 0.05), y - 0.09, z + 0.375), (s * (x - 0.05), y + 0.09, z + 0.375)], 0.012, 'chrome', segs=6); b.box((0.03, 0.05, 0.04), 'chrome', at=(s * (x - 0.05), y, z + 0.335), bevel=0.006)
    x, y, z = E[26]; b.tube([(-(x - 0.05), y, z + 0.58), (-0.16, y + 0.42, z + 0.60), (0.16, y + 0.42, z + 0.60), (x - 0.05, y, z + 0.58)], 0.014, 'chrome', segs=8, bend=0.10); b.tube([(0, y + 0.42, z + 0.60), (0, y + 0.34, z + 0.33)], 0.011, 'chrome', segs=6)
    q = [E[k] for k in range(23, 29)]; shell(b, [[(-u + 0.06, v, w + 0.325), (0, v, w + 0.345), (u - 0.06, v, w + 0.325)] for u, v, w in q], 'plastic_white'); u, v, w = q[0]; shell(b, [[(-u + 0.12, v, w), (u - 0.12, v, w)], [(-u + 0.06, v, w + 0.325), (u - 0.06, v, w + 0.325)]], 'plastic_white')      # the foredeck
    u, v, w = E[-1]; shell(b, [[(-u - 0.03, v + 0.005, w - 0.03), (-u - 0.03, v + 0.005, w + 0.16), (-u + 0.04, v + 0.005, w + 0.33)], [(0, v + 0.09, w - 0.02), (0, v + 0.11, w + 0.16), (0, v + 0.05, w + 0.34)], [(u + 0.03, v + 0.005, w - 0.03), (u + 0.03, v + 0.005, w + 0.16), (u - 0.04, v + 0.005, w + 0.33)]], 'plastic_white')
    b.box((1.86, 0.10, 0.36), 'plastic_white', at=(0, -L / 2 + 0.06, -0.03), bevel=0.03)
    for k in range(9): b.box((0.17, 3.3, 0.016), 'teak', at=(-0.72 + 0.18 * k, -0.95, 0.012), bevel=0.004)       # the cockpit's floor
    loft(b, [(-0.02, 0, 0.42, 0.36, 0.40), (0.10, 0, 0.45, 0.42, 0.45), (0.42, 0, 0.44, 0.42, 0.44), (0.60, 0, 0.36, 0.36, 0.36)], 'plastic_white', 26, 5)      # the console
    b.box((0.66, 0.02, 0.24), 'plastic_black', at=(0, 0.03, 0.66), bevel=0.008, rot=RX(28)); b.box((0.24, 0.012, 0.15), 'glass_dark', at=(0.13, 0.015, 0.70), rot=RX(28))
    shell(b, [[(0.44 * math.sin(a), 0.36 + 0.20 * math.cos(a) - 0.12 * t, 0.86 + 0.36 * t) for a in [math.radians(-80 + 16 * k) for k in range(11)]] for t in (0, 0.5, 1)], 'glass_dark')
    b.tube([(0.44 * math.sin(a), 0.24 + 0.20 * math.cos(a), 1.225) for a in [math.radians(-80 + 16 * k) for k in range(11)]], 0.013, 'chrome', segs=8, bend=0)
    w = [(-0.17 + 0.17 * math.cos(q), -0.08 + 0.05 * math.sin(q), 0.72 + 0.16 * math.sin(q)) for q in [2 * math.pi * k / 20 for k in range(20)]]; b.tube(w, 0.014, 'rubber', segs=8, closed=True, bend=0)
    for q in (90, 210, 330): a = math.radians(q); b.tube([(-0.17, -0.06, 0.72), (-0.17 + 0.165 * math.cos(a), -0.08 + 0.05 * math.sin(a), 0.72 + 0.158 * math.sin(a))], 0.009, 'chrome', segs=6)
    b.tube([(0.30, 0.0, 0.74), (0.31, -0.07, 0.84)], 0.014, 'plastic_black', segs=8)
    for y0, w_ in ((-1.55, 1.5), (-0.62, 0.62)):                                              # the bench and the helm's seat
        b.box((w_, 0.52, 0.34), 'plastic_white', at=(0, y0, 0.0), bevel=0.05); loft(b, [(y0 - 0.27, 0, 0.40, w_ / 2 - 0.05, 0.05), (y0 - 0.22, 0, 0.41, w_ / 2, 0.075), (y0 + 0.24, 0, 0.41, w_ / 2, 0.075), (y0 + 0.29, 0, 0.40, w_ / 2 - 0.05, 0.05)], 'hull_white', 22, 4.5)
        loft(b, [(y0 - 0.36, 0, 0.66, w_ / 2 - 0.05, 0.17), (y0 - 0.33, 0, 0.66, w_ / 2, 0.20), (y0 - 0.27, 0, 0.66, w_ / 2, 0.20), (y0 - 0.24, 0, 0.66, w_ / 2 - 0.05, 0.17)], 'hull_white', 22, 5)
    y = -3.12                                                                          # the outboard: its cowl, a light band, the leg, the fin and the propeller
    loft(b, [(y - 0.34, 0, 0.50, 0.12, 0.13), (y - 0.28, 0, 0.51, 0.18, 0.21), (y, 0, 0.53, 0.205, 0.245), (y + 0.22, 0, 0.53, 0.17, 0.22), (y + 0.30, 0, 0.52, 0.10, 0.14)], 'plastic_black', 24, 3.0)
    for s in (-1, 1): b.box((0.006, 0.34, 0.035), 'plastic_white', at=(s * 0.203, y - 0.02, 0.50), bevel=0.002)
    loft(b, [(y - 0.20, 0, 0.0, 0.06, 0.40), (y, 0, 0.0, 0.085, 0.46), (y + 0.15, 0, 0.0, 0.05, 0.40)], 'plastic_grey', 16, 3.0); loft(b, [(y - 0.24, 0, -0.62, 0.012, 0.22), (y - 0.05, 0, -0.60, 0.035, 0.34), (y + 0.12, 0, -0.55, 0.012, 0.28)], 'plastic_grey', 12, 2.4)
    loft(b, [(y - 0.36, 0, -0.78, 0.03, 0.03), (y - 0.15, 0, -0.78, 0.065, 0.065), (y + 0.14, 0, -0.78, 0.055, 0.055), (y + 0.24, 0, -0.78, 0.012, 0.012)], 'plastic_grey', 14, 2.0); b.box((0.26, 0.38, 0.014), 'plastic_grey', at=(0, y - 0.05, -0.46), bevel=0.004)
    for q in (0, 120, 240): b.box((0.10, 0.012, 0.16), 'steel', at=(0.10 * math.sin(math.radians(q)), y - 0.31, -0.78 + 0.10 * math.cos(math.radians(q)) - 0.08), bevel=0.004, rot=RY(q) @ RZ(24))
    ob = turned(b.done(sharp=50)); ob['len'] = 6.0; return ob


def jetski():
    """a sit-on watercraft, 3 m: a V hull with chines, a rubber strake, a sculpted bonnet, a stepped seat, foot wells with mats, bars with a dash and mirrors, a jet at the stern
    (the rider's seat at 0.3 m and the bars at 0.45, 0.50 as the game's rider sits)"""
    b = Build('JetSki'); n = 26; E = []
    for k in range(n + 1):
        t = k / n; w = 0.555 * (1 - max(0, (t - 0.45) / 0.55) ** 2.3) + 0.02; z = 0.02 + 0.17 * max(0, (t - 0.4) / 0.6) ** 1.6; E.append((w * (0.93 + 0.07 * min(1, t * 5)), -1.46 + 2.96 * t, z, t))
    rows = []
    for w, y, z, t in E:                                                              # (deck's edge, chine, strake, keel and back up the other side)
        up = max(0, (t - 0.55) / 0.45) ** 2; kz = -0.44 + 0.50 * up; kz = min(kz, z - 0.05); h = [(w, z), (w * 0.97, z - 0.10 * (1 - 0.8 * up)), (w * 0.84, z - 0.20 * (1 - 0.8 * up)), (w * 0.46, (kz + z) * 0.5 - 0.10 * (1 - up)), (0, kz)]; rows.append([(x, y, q) for x, q in h] + [(-x, y, q) for x, q in h[-2::-1]])
    shell(b, rows, 'plastic_black'); b.bm.faces.new([b.bm.verts.new(p) for p in rows[0]]).material_index = b._mi('plastic_black')
    b.tube([(w + 0.008, y, z) for w, y, z, t in E] + [(-w - 0.008, y, z) for w, y, z, t in E[::-1]], 0.026, 'rubber', segs=8, bend=0)
    deck = []
    for w, y, z, t in E:                                                              # the deck: side rails, foot wells, the middle raised toward the bow
        g = min(1, max(0, (0.60 - t) / 0.08)) * min(1, max(0, (t - 0.08) / 0.05)); m = z + 0.10 + 0.05 * math.sin(math.pi * t); f = m * (1 - g) + (z + 0.015) * g; r = [(w, z), (w * 0.95, z + 0.085), (w * 0.86, z + 0.115), (w * 0.78, z + 0.10 * (1 - g) + 0.03 * g + 0.01), (w * 0.52, f), (w * 0.38, m), (0, m + 0.03)]; deck.append([(x, y, q) for x, q in r] + [(-x, y, q) for x, q in r[-2::-1]])
    shell(b, deck, 'plastic_teal'); b.bm.faces.new([b.bm.verts.new(p) for p in deck[0]]).material_index = b._mi('plastic_teal'); w, y, z, t = E[-1]; shell(b, [[(-w, y, z - 0.05), (-w, y, z), (-w * 0.8, y, z + 0.11)], [(0, y + 0.03, z - 0.05), (0, y + 0.03, z), (0, y, z + 0.12)], [(w, y, z - 0.05), (w, y, z), (w * 0.8, y, z + 0.11)]], 'plastic_teal')
    for s in (-1, 1): b.box((0.13, 1.25, 0.012), 'rubber', at=(s * 0.355, -0.42, 0.045), bevel=0.004)
    b.box((0.80, 0.26, 0.014), 'rubber', at=(0, -1.31, 0.135), bevel=0.004)
    loft(b, [(-1.18, 0, 0.12, 0.13, 0.08), (-1.05, 0, 0.13, 0.19, 0.12), (-0.40, 0, 0.13, 0.20, 0.12), (0.20, 0, 0.13, 0.19, 0.12), (0.42, 0, 0.16, 0.17, 0.12)], 'plastic_teal', 24, 3.2)
    loft(b, [(-1.16, 0, 0.27, 0.10, 0.05), (-1.08, 0, 0.29, 0.155, 0.085), (-0.70, 0, 0.29, 0.175, 0.085), (-0.52, 0, 0.27, 0.175, 0.08), (-0.44, 0, 0.235, 0.17, 0.075), (0.02, 0, 0.225, 0.155, 0.075), (0.22, 0, 0.245, 0.12, 0.07), (0.30, 0, 0.26, 0.07, 0.05)], 'plastic_black', 24, 3.0)      # the seat, two levels
    for y0 in (-0.92, -0.74, -0.30, -0.12): b.tube([(-0.165, y0, 0.27), (-0.10, y0 + 0.02, 0.365 if y0 < -0.5 else 0.292), (0.10, y0 + 0.02, 0.365 if y0 < -0.5 else 0.292), (0.165, y0, 0.27)], 0.005, 'plastic_grey', segs=5, bend=0.03)
    loft(b, [(0.26, 0, 0.27, 0.13, 0.10), (0.38, 0, 0.30, 0.20, 0.14), (0.62, 0, 0.29, 0.25, 0.15), (0.90, 0, 0.25, 0.235, 0.12), (1.14, 0, 0.22, 0.17, 0.075), (1.30, 0, 0.21, 0.08, 0.03)], 'plastic_teal', 26, 2.8)       # the bonnet
    loft(b, [(0.50, 0, 0.425, 0.10, 0.02), (0.60, 0, 0.43, 0.15, 0.03), (0.86, 0, 0.375, 0.13, 0.03), (1.02, 0, 0.32, 0.07, 0.015)], 'plastic_black', 18, 2.6)
    for s in (-1, 1):
        loft(b, [(0.55, s * 0.235, 0.27, 0.02, 0.05), (0.70, s * 0.245, 0.27, 0.022, 0.045), (1.00, s * 0.205, 0.235, 0.018, 0.02)], 'plastic_white', 12, 2.4); b.tube([(s * 0.52, -1.2, 0.07), (s * 0.545, -0.3, 0.075), (s * 0.52, 0.5, 0.12), (s * 0.36, 1.05, 0.19)], 0.010, 'plastic_white', segs=6, bend=0.05)
        b.tube([(s * 0.20, 0.60, 0.42), (s * 0.29, 0.55, 0.50)], 0.012, 'plastic_black', segs=6); loft(b, [(0.52, s * 0.31, 0.52, 0.065, 0.035), (0.56, s * 0.31, 0.52, 0.07, 0.04), (0.60, s * 0.31, 0.518, 0.04, 0.02)], 'plastic_black', 14, 2.6); b.box((0.11, 0.004, 0.055), 'glass_dark', at=(s * 0.31, 0.517, 0.493))
        b.tube([(s * 0.23, 0.44, 0.505), (s * 0.35, 0.42, 0.50)], 0.021, 'rubber', segs=10); b.tube([(s * 0.21, 0.49, 0.505), (s * 0.32, 0.485, 0.50)], 0.007, 'steel', segs=6)
    loft(b, [(0.36, 0, 0.43, 0.07, 0.05), (0.42, 0, 0.47, 0.10, 0.06), (0.52, 0, 0.47, 0.10, 0.055), (0.58, 0, 0.44, 0.06, 0.03)], 'plastic_black', 18, 2.8); b.tube([(-0.35, 0.42, 0.50), (-0.12, 0.45, 0.51), (0.12, 0.45, 0.51), (0.35, 0.42, 0.50)], 0.014, 'steel', segs=8, bend=0.05); b.box((0.13, 0.07, 0.008), 'glass_dark', at=(0, 0.45, 0.533), rot=RX(18), bevel=0.003)
    b.tube([(-0.12, -1.17, 0.24), (-0.10, -1.27, 0.27), (0.10, -1.27, 0.27), (0.12, -1.17, 0.24)], 0.014, 'steel', segs=8, bend=0.04); b.cyl(0.10, 0.085, 0.16, 'plastic_grey', at=(0, -1.44, -0.24), segs=18, rot=RX(90)); b.cyl(0.07, 0.07, 0.03, 'rubber', at=(0, -1.585, -0.24), segs=16, rot=RX(90))
    for s in (-1, 1): b.box((0.16, 0.05, 0.03), 'plastic_black', at=(s * 0.45, -1.47, -0.16), bevel=0.008); b.tube([(s * 0.12, -1.47, 0.02), (s * 0.12, -1.50, 0.02), (s * 0.12, -1.50, -0.05), (s * 0.12, -1.47, -0.05)], 0.008, 'steel', segs=6)
    ob = turned(b.done(sharp=50)); ob['len'] = 3.0; return ob


def kayak():
    b = Build('Kayak')
    hull(b, 3.6, 0.75, 0.3, 'plastic_yellow', 'plastic_yellow', keel=0.0, sheer=0.12)
    b.box((0.45, 0.55, 0.06), 'plastic_black', at=(0, -0.2, -0.08), bevel=0.05)      # the seat well
    b.tube([(-1.05, 0.2, 0.18), (1.05, 0.2, 0.18)], 0.015, 'alu', segs=6)            # the paddle across it
    for sx in (-1, 1):
        b.box((0.18, 0.04, 0.42), 'plastic_black', at=(sx * 1.1, 0.2, 0.08), bevel=0.02, rot=RY(90))
    ob = turned(b.done(sharp=50))
    ob['len'] = 3.6
    return ob


def breakwater():
    b = Build('Breakwater')
    R = random.Random(11)
    L = 24.0
    for k in range(64):
        x = R.uniform(-L / 2, L / 2); y = R.uniform(-2.6, 2.6)
        r = R.uniform(0.9, 1.6)
        z = 1.2 - (abs(y) / 2.6) ** 2 * 1.6 + R.uniform(-0.3, 0.2)
        b.ball(r, 'rock' if k % 3 else 'rock_dark', at=(x, y, z - 0.5), sub=1,
               scale=(R.uniform(0.9, 1.4), R.uniform(0.8, 1.2), R.uniform(0.6, 0.9)), noise=0.25, seed=k)
    ob = b.done(sharp=35)
    ob['len'] = L
    return ob


def ship():
    b = Build('Ship')
    hull(b, 120.0, 20.0, 8.0, 'hull_red', 'paint_grey', keel=1.0, sheer=1.5)
    b.box((18.0, 12.0, 12.0), 'paint_white', at=(0, -46.0, 0.0), bevel=0.4)          # the bridge at the stern
    b.box((3.0, 3.0, 8.0), 'paint_black', at=(0, -50.0, 11.0), bevel=0.3)
    R = random.Random(3)
    cols = ['paint_blue', 'paint_red', 'paint_green', 'paint_orange', 'paint_grey', 'paint_white']
    for i in range(7):                                                               # the containers
        for j in range(6):
            for k in range(2 + R.randrange(2)):
                b.box((2.4, 12.0, 2.5), cols[R.randrange(len(cols))], at=(-7.5 + j * 3.0, -30.0 + i * 13.0, k * 2.6), bevel=0.05)
    ob = turned(b.done(sharp=40))
    ob['len'] = 120.0
    return ob


def craft(obs, sc):
    """Pictures of the boat and the jet ski, alone"""
    cam = sc.camera
    for name, d in (('JetSki', 3.6), ('Motorboat', 7.6)):
        for o in obs: o.hide_render = o.name != name
        for i, (x, y, z) in enumerate(((0.75, -0.75, 0.42), (-0.8, 0.75, 0.5))):
            cam.location = (x * d, y * d, z * d); cam.data.lens = 38; cam.rotation_euler = (Vector((0, 0, 0.15)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); [setattr(g, 'location', (0, 0, -0.9)) for g in sc.objects if g.name == 'g']
            sc.render.filepath = os.path.join(RENDERS, '%s_%d.jpg' % (name.lower(), i)); sc.render.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True)
    for o in obs: o.hide_render = False
    for g in sc.objects:
        if g.name == 'g': g.location = (0, 0, 0)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = [lounger(), umbrella(0, 'canvas_stripe_blue'), umbrella(1, 'canvas_stripe_red'), umbrella(2, 'canvas_stripe_orange'),
           deck_chair('canvas_lines_blue'), lifeguard(), shower(), buoy(), marker(), sailboat(), motorboat(), jetski(),
           kayak(), breakwater(), ship()]
    report = K.bake_and_export(obs, OUT, size=SIZE, name='Beach', samples=20)
    for n, r in report.items():
        K.log(n, r)
    if RENDERS:
        os.makedirs(RENDERS, exist_ok=True)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = True
        sc.render.resolution_x, sc.render.resolution_y = 1600, 700
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.8, 0.86, 1)
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(sun)
        import bmesh
        bmg = bmesh.new(); bmesh.ops.create_grid(bmg, x_segments=1, y_segments=1, size=60)
        gm = bpy.data.meshes.new('g'); bmg.to_mesh(gm); g = bpy.data.objects.new('g', gm); sc.collection.objects.link(g)
        gmat = bpy.data.materials.new('G'); gmat.use_nodes = True
        gmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.75, 0.66, 0.5, 1); g.data.materials.append(gmat)
        cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
        craft(obs, sc)
        small = [o for o in obs if o.name in ('Lounger', 'Umbrella0', 'Umbrella1', 'Umbrella2', 'DeckChair', 'Shower', 'Buoy', 'Marker')]
        x = 0.0
        for o in small:
            o.location = (x, 0, 0); x += max(o.dimensions.x, 0.8) + 0.8
        for o in small:
            o.location.x -= x / 2
        for o in obs:
            if o not in small:
                o.hide_render = True
        cam.location = (0, -10.5, 3.0); cam.data.lens = 26
        cam.rotation_euler = (Vector((0, 0, 1.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RENDERS, 'beach_small.jpg'); sc.render.image_settings.file_format = 'JPEG'
        bpy.ops.render.render(write_still=True)
        big = [o for o in obs if o.name in ('Lifeguard', 'Sailboat', 'Motorboat', 'JetSki', 'Kayak', 'Breakwater')]
        for o in obs:
            o.hide_render = o not in big
        x = 0.0
        for o in big:
            o.location = (x, 0, 0); x += max(o.dimensions.x, 2.0) + 3.0
        for o in big:
            o.location.x -= x / 2
        cam.location = (0, -40.0, 9.0); cam.data.lens = 30
        cam.rotation_euler = (Vector((0, 0, 3.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RENDERS, 'beach_big.jpg')
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__": main()

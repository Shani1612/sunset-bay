"""Tel Aviv's facade kit, for the game's real (OpenStreetMap) buildings: made here with blender/propkit.py (shapes,
materials, one baked texture set), exported to city/assets/tlvkit.glb. The game dresses the buildings with these
pieces (instanced: one draw call a piece). All original designs, after the city's ordinary blocks.

    python blender/make_tlvkit.py [--size 2048] [--renders DIR]

Each piece stands on the wall: its origin on the wall's face (y = 0) at the bottom middle, x along the wall, the
piece out toward -y (the game's +z, out of the wall), z up. A piece's plaster parts are a separate object named
<piece>_p, baked near white: the game tints them with the building's own colour.

  Win          a window's dressing for an opening 1.2 x 1.4 m (origin: the sill's top, middle): a frame with depth,
               a stone sill with its drip, the roller shutter's box above (_p: the box and a thin surround)
  Louvre_p     a louvred side shutter, one leaf 0.5 x 1.4 m (tinted by the game: green, wood, grey, cream)
  AC           a split air conditioner 0.8 x 0.55 m on brackets: a grille, the fan behind, its pipes and drain
  Laundry      a laundry rack under a window: two arms, five lines, clothes pegged on them
  Drain        a drainpipe 3 m with its brackets and a shoe at the foot
  Cornice_p    1 m of a moulded cornice (the game stretches it along the wall)
  BalcRail     a balcony 3 x 1 m: a slab (_p) with a drip edge, an iron railing, pot plants
  BalcBauhaus  a rounded Bauhaus balcony 3 x 1.2 m: a slab and a solid parapet (_p), a thin steel rail on top, plants
  BalcClosed   a closed-in balcony 3 x 0.9 x 2.6 m: a parapet (_p), aluminium sliding windows, blinds behind
  BalcSmall    a French balcony 1.6 x 0.45 m: a small slab (_p) and a curved railing
  ShopFront    a shop's front 2.4 x 3.0 m: an aluminium frame, a door with a pull handle, the shutter's box, a
               threshold, a sign frame
  AwnA/B/C     an awning 2.4 m wide, 1.4 m out: striped canvas on folding arms, a valance (three colourways)
  Entrance     a block's entrance 1.6 m: a concrete canopy (_p), a steel door frame, a pull bar, steps, a lit
               house-number box, an intercom
  ColRound_p   a round pilotis column 0.38 m, 3 m tall (the game scales it to the floor)
  ColSq_p      a square one
  Heater       a solar water heater: a 150 l tank on a stand, a tilted collector, pipes
  Tank         a plastic water tank 1000 l
  Condenser    an AC condenser 0.9 x 0.7 m: a fan grille in front, feet
  Antenna      a TV antenna on a 3 m mast with stays
  Dish         a satellite dish 0.8 m on its arm
  Pergola      a roof pergola 3 x 3 m, 2.4 m tall: posts, beams, slats
  StairDoor    the roof door of a stair house: a steel door in its frame, a little canopy
"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import propkit as K
from propkit import Build, RX, RY, RZ
from mathutils import Vector

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'city', 'assets')
SIZE = int(A[A.index('--size') + 1]) if '--size' in A else 2048
RENDERS = os.path.abspath(A[A.index('--renders') + 1]) if '--renders' in A else None

K.SPEC.update({
    'plaster_tint': ('#f3f1ec', 0.88, 0.0, 'concrete'), 'stone_sill': ('#d2cab9', 0.7, 0.0, 'concrete'),
    'frame_white': ('#ecebe6', 0.42, 0.0, 'paint'), 'terracotta': ('#b4623c', 0.85, 0.0, 'concrete'),
    'glass_shop': ('#3d5560', 0.08, 0.0, 'plain'), 'blind': ('#dcd6c8', 0.8, 0.0, 'plain'),
    'cloth_a': ('#c8463a', 0.9, 0.0, 'canvas'), 'cloth_b': ('#3c6fb0', 0.9, 0.0, 'canvas'),
    'cloth_c': ('#ecebe4', 0.9, 0.0, 'canvas'), 'cloth_d': ('#e2b43a', 0.9, 0.0, 'canvas'),
    'canvas_stripe_green': ('#2f8a5a', 0.85, 0.0, 'stripes'), 'tank_black': ('#26282a', 0.6, 0.0, 'plastic'),
    'tank_beige': ('#d9cfb4', 0.55, 0.0, 'plastic'), 'collector': ('#1a2430', 0.15, 0.3, 'plain'),
    'number_plate': ('#f4f1e6', 0.3, 0.0, 'plain'), 'number_blue': ('#1e4a8c', 0.4, 0.0, 'paint'),
})


def rail_x(b, x0, x1, y, z0, h, key='iron', step=0.11, bar=0.018):
    """an iron railing along x at depth y: balusters every step, a top rail and a bottom rail"""
    n = max(1, int(round((x1 - x0) / step)))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        b.box((bar, bar, h - 0.04), key, at=(x, y, z0))
    b.box((x1 - x0 + 0.04, 0.045, 0.035), key, at=((x0 + x1) / 2, y, z0 + h - 0.04), bevel=0.01)
    b.box((x1 - x0, 0.025, 0.025), key, at=((x0 + x1) / 2, y, z0 + 0.08))


def rail_y(b, x, y0, y1, z0, h, key='iron', step=0.11, bar=0.018):
    n = max(1, int(round(abs(y1 - y0) / step)))
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        b.box((bar, bar, h - 0.04), key, at=(x, y, z0))
    b.box((0.045, abs(y1 - y0) + 0.04, 0.035), key, at=(x, (y0 + y1) / 2, z0 + h - 0.04), bevel=0.01)
    b.box((0.025, abs(y1 - y0), 0.025), key, at=(x, (y0 + y1) / 2, z0 + 0.08))


def plant(b, x, y, z, s=1.0, seed=0):
    b.cyl(0.13 * s, 0.17 * s, 0.26 * s, 'terracotta', at=(x, y, z), segs=10)
    b.cyl(0.15 * s, 0.15 * s, 0.01, 'soil', at=(x, y, z + 0.25 * s), segs=10, caps=True)
    b.ball(0.24 * s, 'leaf', at=(x, y, z + 0.45 * s), sub=1, scale=(1, 1, 0.9), noise=0.25, seed=seed)


# ---------------------------------------------------------------- windows and walls
def win():
    b = Build('Win'); p = Build('Win_p')
    W, H = 1.2, 1.4
    b.box((W + 0.16, 0.1, 0.05), 'stone_sill', at=(0, -0.04, -0.05), bevel=0.008)          # the sill, out 9 cm
    b.box((W + 0.16, 0.012, 0.012), 'stone_sill', at=(0, -0.085, -0.062))                  # its drip
    t = 0.05
    for x in (-W / 2 + t / 2, W / 2 - t / 2):                                              # the frame
        b.box((t, 0.06, H), 'frame_white', at=(x, -0.01, 0))
    b.box((W, 0.06, t), 'frame_white', at=(0, -0.01, H - t))
    b.box((W, 0.07, t), 'frame_white', at=(0, -0.01, 0))
    b.box((0.03, 0.05, H - 2 * t), 'frame_white', at=(0, -0.005, t))                        # the sashes meet
    for x in (-W / 2 - 0.035, W / 2 + 0.035):                                              # the shutter's guide rails
        b.box((0.03, 0.05, H), 'alu', at=(x, -0.02, 0))
    p.box((W + 0.14, 0.17, 0.22), 'plaster_tint', at=(0, -0.085, H), bevel=0.015)         # the shutter's box
    p.box((W + 0.3, 0.025, 0.06), 'plaster_tint', at=(0, -0.012, H + 0.22))                 # a thin surround
    for x in (-W / 2 - 0.12, W / 2 + 0.12):
        p.box((0.06, 0.025, H + 0.22), 'plaster_tint', at=(x, -0.012, 0))
    return [b.done(), p.done()]


def louvre():
    p = Build('Louvre_p')
    W, H = 0.5, 1.4
    for x in (-W / 2 + 0.025, W / 2 - 0.025):
        p.box((0.05, 0.04, H), 'frame_white', at=(x, -0.02, 0))
    for z in (0, H - 0.05, H * 0.48):
        p.box((W, 0.04, 0.05), 'frame_white', at=(0, -0.02, z))
    n = 22
    for i in range(n):
        z = 0.06 + (H - 0.12) * (i + 0.5) / n
        if abs(z - H * 0.5) < 0.04:
            continue
        p.box((W - 0.1, 0.05, 0.012), 'frame_white', at=(0, -0.025, z - 0.02), rot=RX(-35))
    p.cyl(0.008, 0.008, 0.03, 'iron', at=(W / 2 - 0.08, -0.05, H * 0.5), segs=6)
    return [p.done()]


def ac():
    b = Build('AC')
    b.box((0.8, 0.28, 0.55), 'plastic_white', at=(0, -0.17, 0.05), bevel=0.03)
    for i in range(9):                                                                     # the grille bars
        b.box((0.012, 0.02, 0.44), 'plastic_white', at=(0.06 + i * 0.033, -0.315, 0.1))
    b.cyl(0.19, 0.19, 0.012, 'plastic_grey', at=(0.19, -0.305, 0.325), rot=RX(90), segs=20)
    b.cyl(0.04, 0.04, 0.03, 'plastic_grey', at=(0.19, -0.32, 0.325), rot=RX(90), segs=10)
    for k in range(3):                                                                     # the fan's blades
        a = k * 120
        b.box((0.16, 0.008, 0.05), 'plastic_grey', at=(0.19, -0.3, 0.3), rot=RY(a))
    for x in (-0.3, 0.3):                                                                  # the brackets
        b.box((0.03, 0.34, 0.03), 'galv', at=(x, -0.17, 0.02))
        b.box((0.03, 0.03, 0.3), 'galv', at=(x, -0.015, -0.25))
        b.box((0.025, 0.42, 0.025), 'galv', at=(x, -0.16, -0.2), rot=RX(38))
    b.box((0.08, 0.03, 0.06), 'plastic_white', at=(-0.42, -0.1, 0.12))                     # the valves' cover
    b.tube([(-0.43, -0.08, 0.15), (-0.43, -0.02, 0.15), (-0.43, -0.02, 0.9)], 0.018, 'plastic_white', segs=8)
    b.tube([(-0.38, -0.08, 0.05), (-0.38, -0.08, -0.15), (-0.2, -0.08, -0.3)], 0.008, 'plastic_grey', segs=6)
    return [b.done()]


def laundry():
    b = Build('Laundry')
    for x in (-0.65, 0.65):
        b.box((0.03, 0.55, 0.03), 'galv', at=(x, -0.28, 0.0))
        b.box((0.025, 0.03, 0.25), 'galv', at=(x, -0.02, -0.25))
        b.box((0.02, 0.5, 0.02), 'galv', at=(x, -0.25, -0.18), rot=RX(25))
    for i in range(5):
        b.box((1.3, 0.006, 0.006), 'plastic_white', at=(0, -0.08 - i * 0.11, 0.03))
    cl = [('cloth_a', 0.3, 0.45), ('cloth_c', 0.45, 0.5), ('cloth_b', 0.25, 0.55), ('cloth_d', 0.3, 0.32),
          ('cloth_c', 0.22, 0.4), ('cloth_a', 0.35, 0.3)]
    x = -0.55
    for i, (k, w, h) in enumerate(cl):
        y = -0.08 - (i % 5) * 0.11
        b.box((w, 0.008, h), k, at=(x + w / 2, y, 0.03 - h))
        x += w * 0.55 + 0.03
        if x > 0.5:
            x = -0.5
    return [b.done()]


def drain():
    b = Build('Drain')
    b.cyl(0.05, 0.05, 3.0, 'galv', at=(0, -0.08, 0.15), segs=10)
    for z in (0.6, 1.6, 2.6):
        b.box((0.13, 0.08, 0.03), 'galv', at=(0, -0.04, z))
    b.tube([(0, -0.08, 0.2), (0, -0.08, 0.08), (0, -0.2, 0.02)], 0.05, 'galv', segs=10, bend=0.08)
    return [b.done()]


def cornice():
    p = Build('Cornice_p')
    prof = [(0, 0), (-0.06, 0), (-0.06, 0.05), (-0.14, 0.09), (-0.16, 0.16), (-0.24, 0.2), (-0.26, 0.28), (0, 0.3)]
    p.prism(prof, 1.0, 'plaster_tint', axis='x', at=(0, 0, 0))
    return [p.done()]


# ---------------------------------------------------------------- balconies
def balc_rail():
    b = Build('BalcRail'); p = Build('BalcRail_p')
    W, D = 3.0, 1.0
    p.box((W, D, 0.16), 'plaster_tint', at=(0, -D / 2, -0.16), bevel=0.02)
    p.box((W + 0.04, 0.03, 0.03), 'plaster_tint', at=(0, -D + 0.04, -0.19))                 # the drip edge
    rail_x(b, -W / 2 + 0.04, W / 2 - 0.04, -D + 0.04, 0, 1.05)
    rail_y(b, -W / 2 + 0.04, -D + 0.04, -0.05, 0, 1.05)
    rail_y(b, W / 2 - 0.04, -D + 0.04, -0.05, 0, 1.05)
    plant(b, -1.15, -0.7, 0, 1.0, 1); plant(b, 1.1, -0.25, 0, 0.8, 2)
    b.box((0.5, 0.45, 0.42), 'plastic_white', at=(0.3, -0.35, 0))                         # a plastic chair, folded
    return [b.done(), p.done()]


def balc_bauhaus():
    b = Build('BalcBauhaus'); p = Build('BalcBauhaus_p')
    W, D, R = 3.0, 1.2, 0.55
    def outline(inset):
        pts = [(-W / 2 + inset, 0)]
        for cx, a0, a1 in ((-W / 2 + R, 180, 270), (W / 2 - R, 270, 360)):
            for k in range(7):
                a = math.radians(a0 + (a1 - a0) * k / 6)
                pts.append((cx + (R - inset) * math.cos(a), -D + R + (R - inset) * math.sin(a)))
        pts.append((W / 2 - inset, 0))
        return pts
    o = outline(0)
    p.prism(o, 0.16, 'plaster_tint', axis='z', at=(0, 0, -0.08))
    i = outline(0.1)
    # the parapet: a wall 0.1 m thick along the outline, 1.0 m high (side faces from the two outlines)
    bm = p.bm; before = set(bm.faces)
    def ring(pts, z):
        return [bm.verts.new((x, y, z)) for x, y in pts]
    for zz in ((0.0, 1.0),):
        Ao, Bo, Ai, Bi = ring(o, zz[0]), ring(o, zz[1]), ring(i, zz[0]), ring(i, zz[1])
        for k in range(len(o) - 1):
            bm.faces.new((Ao[k], Ao[k + 1], Bo[k + 1], Bo[k]))
            bm.faces.new((Ai[k + 1], Ai[k], Bi[k], Bi[k + 1]))
            bm.faces.new((Bo[k], Bo[k + 1], Bi[k + 1], Bi[k]))
        bm.faces.new((Ao[0], Bo[0], Bi[0], Ai[0])); bm.faces.new((Ai[-1], Bi[-1], Bo[-1], Ao[-1]))
    import bmesh
    nf = [f for f in bm.faces if f not in before]
    bmesh.ops.recalc_face_normals(bm, faces=nf); p._set(nf, 'plaster_tint')
    p.box((W + 0.06, 0.03, 0.04), 'plaster_tint', at=(0, -D - 0.005, -0.12))
    top = [(x * 0.985, y * 0.985 - 0.005, 1.08) for x, y in outline(0.05)]
    b.tube(top, 0.02, 'steel', segs=8, bend=0.02)
    for x, y, z in top[1:-1:2]:
        b.box((0.015, 0.015, 0.08), 'steel', at=(x, y, 1.0))
    plant(b, -0.9, -0.55, 0, 0.9, 3); plant(b, 0.0, -0.75, 0, 0.7, 4)
    return [b.done(), p.done()]


def balc_closed():
    b = Build('BalcClosed'); p = Build('BalcClosed_p')
    W, D, H = 3.0, 0.9, 2.6
    p.box((W, D, 0.16), 'plaster_tint', at=(0, -D / 2, -0.16))
    p.box((W, 0.1, 1.0), 'plaster_tint', at=(0, -D + 0.05, 0))
    for x in (-W / 2 + 0.05, W / 2 - 0.05):
        p.box((0.1, D, 1.0), 'plaster_tint', at=(x, -D / 2, 0))
    p.box((W, D, 0.14), 'plaster_tint', at=(0, -D / 2, H - 0.14))
    for x in (-W / 2 + 0.05, W / 2 - 0.05):
        p.box((0.1, 0.1, H - 1.14), 'plaster_tint', at=(x, -D + 0.05, 1.0))
    n = 4                                                                                 # the sliding panes
    for k in range(n + 1):
        x = -W / 2 + 0.1 + (W - 0.2) * k / n
        b.box((0.045, 0.07, H - 1.14), 'alu', at=(x, -D + 0.07 + (k % 2) * 0.03, 1.0))
    for z in (1.0, H - 0.18):
        b.box((W - 0.2, 0.1, 0.04), 'alu', at=(0, -D + 0.08, z))
    b.box((W - 0.25, 0.01, H - 1.2), 'glass_shop', at=(0, -D + 0.09, 1.02))
    for k in range(18):                                                                    # the blinds behind
        b.box((W - 0.3, 0.035, 0.008), 'blind', at=(0, -D + 0.2, 1.6 + k * 0.045), rot=RX(30))
    return [b.done(), p.done()]


def balc_small():
    b = Build('BalcSmall'); p = Build('BalcSmall_p')
    W, D = 1.6, 0.45
    p.box((W, D, 0.12), 'plaster_tint', at=(0, -D / 2, -0.12), bevel=0.015)
    pts = [(-W / 2 + 0.03, -0.02), (-W / 2 + 0.05, -D + 0.06), (0, -D - 0.02), (W / 2 - 0.05, -D + 0.06), (W / 2 - 0.03, -0.02)]
    for z in (0.08, 0.95, 0.55):
        b.tube([(x, y, z) for x, y in pts], 0.012, 'iron', segs=6, bend=0.25, caps=True)
    for k in range(15):
        t = k / 14; x = -W / 2 + 0.06 + (W - 0.12) * t
        y = -0.05 - (D - 0.05) * (1 - (2 * t - 1) ** 2) * 0.95
        b.box((0.014, 0.014, 0.9), 'iron', at=(x, y, 0.05))
    for k in range(6):                                                                     # scrolls
        x = -0.55 + k * 0.22
        b.tube([(x, -D + 0.02, 0.6), (x + 0.06, -D + 0.01, 0.7), (x, -D + 0.02, 0.8), (x - 0.05, -D + 0.02, 0.72)], 0.008, 'iron', segs=5, bend=0.04)
    return [b.done(), p.done()]


# ---------------------------------------------------------------- the ground floor
def shop_front():
    b = Build('ShopFront')
    W, H = 2.4, 3.0
    for x in (-W / 2 + 0.04, W / 2 - 0.04, -0.25, 0.65):
        b.box((0.07, 0.1, 2.4), 'alu', at=(x, -0.03, 0))
    b.box((W, 0.1, 0.08), 'alu', at=(0, -0.03, 2.1))                                      # the transom: the door 2.1 m
    b.box((W, 0.12, 0.05), 'alu', at=(0, -0.04, 0))
    b.box((W + 0.1, 0.25, 0.04), 'terrazzo', at=(0, -0.1, -0.03))                         # the threshold
    b.box((0.03, 0.03, 0.75), 'steel', at=(0.53, -0.1, 0.75), bevel=0.01)                  # the door's pull handle
    for z in (0.75, 1.47):
        b.box((0.03, 0.06, 0.03), 'steel', at=(0.53, -0.07, z))
    b.box((0.85, 0.01, 0.1), 'alu', at=(0.2, -0.085, 0.05))                               # the door's kick plate
    b.box((W, 0.32, 0.3), 'galv', at=(0, -0.16, 2.42), bevel=0.02)                         # the shutter's box
    for k in range(5):
        b.box((W - 0.05, 0.01, 0.012), 'galv', at=(0, -0.325, 2.46 + k * 0.05))
    for x in (-W / 2 + 0.01, W / 2 - 0.01):                                               # the guides
        b.box((0.04, 0.06, 2.42), 'galv', at=(x, -0.05, 0))
    b.box((W, 0.06, 0.05), 'alu', at=(0, -0.03, 2.75))                                    # the sign's frame
    b.box((W, 0.06, 0.05), 'alu', at=(0, -0.03, 2.95))
    b.box((0.18, 0.12, 0.08), 'plastic_grey', at=(-1.0, -0.1, 2.78))                       # a camera
    return [b.done()]


def awning(name, key):
    b = Build(name)
    W, D, H = 2.4, 1.4, 2.5
    prof = [(0, 0.0), (-D, -0.45), (-D, -0.48), (0, -0.03)]
    b.prism(prof, W, key, axis='x', at=(0, 0, H))
    b.box((W, 0.01, 0.22), 'canvas_white', at=(0, -D - 0.005, H - 0.68))                   # the valance
    for k in range(10):                                                                    # scallops
        b.box((0.2, 0.01, 0.06), 'canvas_white', at=(-W / 2 + 0.12 + k * 0.24, -D - 0.005, H - 0.74))
    b.box((W + 0.06, 0.1, 0.1), 'alu', at=(0, -0.05, H - 0.05))
    b.cyl(0.03, 0.03, W, 'alu', at=(-W / 2, -D + 0.02, H - 0.48), rot=RY(90), segs=8)
    for x in (-W / 2 + 0.1, W / 2 - 0.1):
        b.box((0.035, D * 1.05, 0.03), 'alu', at=(x, -D / 2, H - 0.26), rot=RX(-18))
    return [b.done()]


def entrance():
    b = Build('Entrance'); p = Build('Entrance_p')
    W = 1.6
    p.box((W + 0.8, 1.2, 0.14), 'plaster_tint', at=(0, -0.6, 2.95), bevel=0.02)           # the canopy
    p.box((W + 0.84, 0.04, 0.03), 'plaster_tint', at=(0, -1.18, 2.92))
    b.box((W + 0.4, 0.45, 0.16), 'terrazzo', at=(0, -0.22, 0))                             # two steps
    b.box((W + 0.4, 0.25, 0.16), 'terrazzo', at=(0, -0.12, 0.16))
    for x in (-W / 2, W / 2, -0.1):                                                       # the door's frame
        b.box((0.06, 0.1, 2.6), 'iron', at=(x, -0.03, 0.32))
    b.box((W + 0.06, 0.1, 0.07), 'iron', at=(0, -0.03, 2.85))
    b.box((W, 0.1, 0.05), 'iron', at=(0, -0.03, 2.42))                                     # the door's head: 2.1 m over the step
    for x in (-W / 2 + 0.03, -0.1, W / 2 - 0.03):
        pass
    b.box((0.025, 0.025, 1.2), 'steel', at=(0.05, -0.1, 0.8))                              # the pull bar
    b.box((0.3, 0.06, 0.22), 'number_blue', at=(W / 2 + 0.35, -0.03, 2.25), bevel=0.01)   # the house number box
    b.box((0.24, 0.02, 0.14), 'number_plate', at=(W / 2 + 0.35, -0.065, 2.29))
    b.box((0.12, 0.03, 0.22), 'alu', at=(W / 2 + 0.25, -0.02, 1.25))                       # the intercom
    for k in range(4):
        b.box((0.08, 0.012, 0.02), 'plastic_black', at=(W / 2 + 0.25, -0.036, 1.32 + k * 0.03))
    b.box((0.12, 0.12, 0.08), 'emit_warm', at=(0, -0.6, 2.87))                             # the lamp
    return [b.done(), p.done()]


def col_round():
    p = Build('ColRound_p')
    p.cyl(0.19, 0.19, 3.0, 'plaster_tint', at=(0, -0.21, 0), segs=16)
    p.cyl(0.23, 0.23, 0.08, 'plaster_tint', at=(0, -0.21, 0), segs=16)
    return [p.done()]


def col_sq():
    p = Build('ColSq_p')
    p.box((0.36, 0.36, 3.0), 'plaster_tint', at=(0, -0.2, 0), bevel=0.02)
    return [p.done()]


# ---------------------------------------------------------------- roofs
def heater():
    b = Build('Heater')
    # two collectors tilted 35 degrees to the south (the front), the tank lying across the top at the back
    for dx in (-0.52, 0.52):
        b.box((1.0, 1.9, 0.07), 'alu', at=(dx, -1.0, 0.6), rot=RX(35))
        b.box((0.94, 1.84, 0.01), 'collector', at=(dx, -1.0, 0.665), rot=RX(35))
    for x in (-0.95, 0.95, -0.05):
        b.box((0.04, 0.04, 0.12), 'galv', at=(x, -1.75, 0.0))                              # the front feet
        b.box((0.04, 0.04, 1.15), 'galv', at=(x, -0.25, 0.0))                              # the back legs
        b.box((0.035, 1.55, 0.035), 'galv', at=(x, -1.0, 0.02))                            # the base rails
    b.box((2.0, 0.05, 0.05), 'galv', at=(0, -0.25, 1.1))
    b.cyl(0.27, 0.27, 1.6, 'tank_beige', at=(-0.8, -0.1, 1.42), rot=RY(90), segs=16, bevel=0.06)
    for x in (-0.6, 0.6):
        b.box((0.06, 0.4, 0.2), 'galv', at=(x, -0.1, 1.12))
    b.tube([(-0.7, -0.3, 1.3), (-0.7, -0.45, 1.05)], 0.015, 'galv', segs=6)
    b.tube([(0.8, -0.1, 1.42), (1.05, -0.1, 1.42), (1.05, -0.1, 0.05)], 0.018, 'galv', segs=6)
    b.box((0.25, 0.15, 0.2), 'plastic_grey', at=(0.95, -0.1, 1.6))                         # the electric element's box
    return [b.done()]


def tank():
    b = Build('Tank')
    b.cyl(0.55, 0.55, 1.2, 'tank_black', at=(0, -0.6, 0.0), segs=20, bevel=0.08)
    for z in (0.3, 0.6, 0.9):
        b.cyl(0.56, 0.56, 0.04, 'tank_black', at=(0, -0.6, z), segs=20, caps=False)
    b.cyl(0.2, 0.2, 0.08, 'tank_black', at=(0, -0.6, 1.2), segs=12)
    b.tube([(0.5, -0.6, 0.15), (0.75, -0.6, 0.15), (0.75, -0.6, 0.0)], 0.025, 'plastic_grey', segs=6)
    return [b.done()]


def condenser():
    b = Build('Condenser')
    b.box((0.88, 0.32, 0.66), 'plastic_white', at=(0, -0.16, 0.1), bevel=0.02)
    b.cyl(0.24, 0.24, 0.012, 'plastic_grey', at=(-0.12, -0.325, 0.43), rot=RX(90), segs=20)
    for k in range(7):
        b.box((0.5, 0.012, 0.012), 'plastic_black', at=(-0.12, -0.335, 0.22 + k * 0.07))
    for k in range(6):
        b.box((0.012, 0.012, 0.5), 'plastic_black', at=(-0.36 + k * 0.096, -0.336, 0.18))
    for x in (-0.38, 0.38):
        b.box((0.06, 0.4, 0.1), 'rubber', at=(x, -0.16, 0.0))
    b.box((0.15, 0.03, 0.2), 'plastic_white', at=(0.36, -0.33, 0.25))
    return [b.done()]


def antenna():
    b = Build('Antenna')
    b.box((0.25, 0.25, 0.03), 'galv', at=(0, -0.3, 0))
    b.cyl(0.025, 0.02, 3.0, 'galv', at=(0, -0.3, 0), segs=8)
    for z, w in ((2.85, 1.0), (2.55, 0.8), (2.3, 0.6)):
        b.box((0.025, 1.1, 0.025), 'galv', at=(0, -0.3, z), rot=None)
        for k in range(7):
            b.box((w * (1 - k * 0.07), 0.012, 0.012), 'galv', at=(0, -0.3 - 0.5 + k * 0.16, z + 0.02))
    for a in (0, 120, 240):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        b.tube([(0, -0.3, 1.8), (d.x * 1.0, -0.3 + d.y * 1.0, 0.02)], 0.004, 'galv', segs=4)
    return [b.done()]


def dish():
    b = Build('Dish')
    b.box((0.3, 0.3, 0.03), 'galv', at=(0, -0.3, 0))
    b.cyl(0.025, 0.025, 1.0, 'galv', at=(0, -0.3, 0), segs=8)
    prof = [(0.0, 0.0), (0.15, 0.01), (0.3, 0.04), (0.4, 0.08), (0.4, 0.09), (0.3, 0.05), (0.15, 0.02), (0.0, 0.012)]
    b.lathe(prof, 'paint_white', segs=20, at=(0, -0.38, 1.12), rot=RX(-65))
    b.tube([(0, -0.35, 1.0), (0, -0.7, 1.15), (0, -0.82, 1.2)], 0.01, 'galv', segs=5)
    b.box((0.06, 0.08, 0.06), 'plastic_grey', at=(0, -0.84, 1.17))
    return [b.done()]


def pergola():
    b = Build('Pergola')
    S, H = 3.0, 2.4
    for x in (-S / 2 + 0.06, S / 2 - 0.06):
        for y in (-0.06, -S + 0.06):
            b.box((0.1, 0.1, H), 'wood', at=(x, y, 0))
            b.box((0.2, 0.2, 0.04), 'galv', at=(x, y, 0))
    for y in (-0.06, -S + 0.06):
        b.box((S + 0.3, 0.08, 0.18), 'wood', at=(0, y, H))
    for k in range(11):
        b.box((0.05, S + 0.3, 0.12), 'wood_light', at=(-S / 2 + 0.05 + k * (S - 0.1) / 10, -S / 2, H + 0.18))
    for x, y in ((-0.6, -1.2), (0.7, -2.0)):
        b.box((0.55, 0.55, 0.45), 'plastic_white', at=(x, y, 0))
    plant(b, -S / 2 + 0.3, -S + 0.3, 0, 1.3, 7)
    return [b.done()]


def stair_door():
    b = Build('StairDoor')
    b.box((1.0, 0.08, 2.2), 'iron', at=(0, -0.03, 0))
    b.box((0.86, 0.02, 2.04), 'paint_grey', at=(0, -0.075, 0.04))
    for z in (0.5, 1.0, 1.5):
        b.box((0.8, 0.012, 0.02), 'paint_grey', at=(0, -0.088, z))
    b.box((0.03, 0.06, 0.12), 'steel', at=(0.34, -0.1, 1.0))
    b.box((1.3, 0.6, 0.08), 'concrete', at=(0, -0.3, 2.3))
    b.box((1.2, 0.5, 0.1), 'concrete', at=(0, -0.35, 0))
    return [b.done()]


PIECES = [win, louvre, ac, laundry, drain, cornice, balc_rail, balc_bauhaus, balc_closed, balc_small, shop_front,
          lambda: awning('AwnA', 'canvas_red'), lambda: awning('AwnB', 'canvas_blue'),
          lambda: awning('AwnC', 'canvas_green'), entrance, col_round, col_sq, heater, tank, condenser,
          antenna, dish, pergola, stair_door]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = []
    for fn in PIECES:
        obs += fn()
    out = os.path.abspath(os.path.join(OUT, 'tlvkit.glb'))
    report = K.bake_and_export(obs, out, size=SIZE, name='TlvKit', samples=24)
    tot = 0
    for n, r in report.items():
        K.log(n, r); tot += r.get('triangles', 0) if isinstance(r, dict) else 0
    K.log('total triangles', tot)
    if RENDERS:
        os.makedirs(RENDERS, exist_ok=True)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32
        sc.render.resolution_x, sc.render.resolution_y = 1800, 900
        groups = {}
        for ob in obs:
            groups.setdefault(ob.name.replace('_p', ''), []).append(ob)
        x = 0.0; rowx = []
        for name, gs in groups.items():
            w = max(max(o.dimensions.x for o in gs), 0.8)
            for o in gs:
                o.location.x = x + w / 2
                if o.name.endswith('_p'):
                    m = o.data.materials[0]
            x += w + 0.6
        for ob in obs:
            ob.location.x -= x / 2
        # a tint like the game's on the plaster parts (a sandy yellow), so the render shows them coloured
        tint = bpy.data.materials.new('tint'); tint.use_nodes = True
        bs = tint.node_tree.nodes['Principled BSDF']
        img = obs[0].data.materials[0].node_tree.nodes['Image Texture'].image
        tn = tint.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = img
        mx = tint.node_tree.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        mx.inputs[2].default_value = (0.86, 0.68, 0.33, 1)
        tint.node_tree.links.new(tn.outputs['Color'], mx.inputs[1]); tint.node_tree.links.new(mx.outputs[0], bs.inputs['Base Color'])
        for ob in obs:
            if ob.name.endswith('_p'):
                ob.data.materials[0] = tint
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(sun)
        sc.view_settings.view_transform = 'Standard'
        half = len(groups) // 2
        for part, sel in (('a', list(groups.values())[:half]), ('b', list(groups.values())[half:])):
            xs = [o.location.x for gs in sel for o in gs]
            cx = (min(xs) + max(xs)) / 2; span = max(xs) - min(xs) + 3
            for gs in groups.values():
                for o in gs:
                    o.hide_render = not any(o in s for s in sel)
            cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
            cam.location = (cx, -span * 0.85, span * 0.3); cam.data.lens = 35
            cam.rotation_euler = (Vector((cx, 0, 1.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(RENDERS, 'tlvkit_%s.jpg' % part); sc.render.image_settings.file_format = 'JPEG'
            bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(cam)


main()

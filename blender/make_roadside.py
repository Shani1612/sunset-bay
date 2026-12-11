"""The highway's roadside attractions, for the game: made here with blender/propkit.py (shapes, materials, a baked
texture set), exported to city/assets/roadside.glb (the small things) and city/assets/roadside_big.glb (the
buildings, the sculpture, the screens' frames: big things, on an atlas of their own). All original designs.

    python blender/make_roadside.py [--size 2048] [--renders DIR]

Each is modelled along x, its front toward -y (the game's +z), standing on z = 0 at its origin:

  ---- roadside.glb
  Cone         a traffic cone, 0.75 m: a black square foot, two reflective white bands
  WorkBarrier  a water-filled plastic road-works barrier, 2 m: red, white top band, fork slots, interlocking lugs
  ArrowBoard   a road-works arrow trailer: a two-wheel chassis, a mast, a black board 2.4 x 1.3 m (its face at
               y = -0.58, centre z = 2.55: the game lights the lamps on it)
  Excavator    a tracked excavator, 9.5 m long with its arm out: tracks, a turntable, a cab, a boom, a stick, a bucket
  Roller       a tandem road roller, 4.6 m: two drums, the frame between, a seat under a canopy
  SiteTrailer  a site office cabin, 6 x 2.4 m: windows, a door, steps, a sign panel, a water tank
  WorkLight    a light tower trailer: a mast to 6.5 m, four lamp heads (their faces lit by the game at night)
  SpeedCamera  a speed camera on a 4 m pole: a striped foot, a grey housing toward -y, its flash
  Binoculars   a coin-operated viewer on a post
  TruckFuel    a truck fuel island, 8 m: a long curb, two tall dispensers with hose booms, bollards, a bin
  ---- roadside_big.glb
  Diner        a roadside diner, 24 x 11 m: a streamlined stainless body with rounded ends, a red band, a window
               band, an entrance vestibule (toward -y), a sign frame on the roof (the board's face toward -y at
               y = -0.3 is the game's: its centre (0, 7.6), 11 x 2.2 m), rooftop units, a step and a ramp
  Sculpture    a giant stacked-arc sculpture, about 25 m: five painted steel arcs, tilted, on a stone plinth
  LookoutDeck  a timber viewing deck, 14 x 8 m on posts (its floor at z = 1.2): rails, steps, a shade pergola,
               an info board
  LedBillboard a big LED billboard on one column: the screen's frame 12 x 4.5 m, both faces (y = -/+0.45; the
               game puts the screens on them, their centre at z = 12.25, 11.4 x 4.0 m), a catwalk
  Fountain     a round fountain, 11 m across: a stone basin (the water's surface at z = 0.55 is the game's), three
               tiers on a column
  GatewayWall  a welcome wall, 22 m: a stone wall on a plinth with a coping (the game's letters on its front at
               y = -0.62, from z = 0.6 to 2.4), two pillars with lamps, planters at its ends
  StripMall    a row of five shops, 60 x 16 m: glass fronts, coloured awnings, a sign band (the game's signs at
               y = -8.05, z 3.9..5.1), a colonnade, rooftop units
  DriveThru    a fast-food restaurant with a drive-through, 18 x 12 m: a tower, a window and its canopy on the +x
               side, a menu board, an outdoor terrace
  Showroom     a car showroom, 30 x 18 m: a tall glass front, a portal frame (the game's sign on it), a steel roof
"""
import bpy, sys, os, math, random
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
    'concrete_new': ('#b9b5ac', 0.9, 0.0, 'concrete'), 'stone_base': ('#8a8378', 0.8, 0.0, 'concrete'),
    'stone_warm': ('#c9b79a', 0.85, 0.0, 'concrete'), 'plaster_white': ('#e8e5de', 0.85, 0.0, 'concrete'),
    'glass_shop': ('#4f6873', 0.08, 0.0, 'plain'), 'mach_yellow': ('#e7a91c', 0.42, 0.0, 'paint'),
    'diner_steel': ('#c9ced2', 0.3, 0.9, 'brushed'), 'diner_red': ('#b4232a', 0.35, 0.0, 'paint'),
    'diner_cream': ('#efe3c4', 0.5, 0.0, 'paint'), 'sculpt_red': ('#c8442a', 0.5, 0.1, 'paint'),
    'sculpt_blue': ('#245f9e', 0.5, 0.1, 'paint'), 'sculpt_white': ('#ecebe6', 0.5, 0.1, 'paint'),
    'deck_wood': ('#9a6f48', 0.7, 0.0, 'wood'), 'awning_a': ('#2f7f6f', 0.85, 0.0, 'canvas'),
    'awning_b': ('#c9622d', 0.85, 0.0, 'canvas'), 'awning_c': ('#3b5ea8', 0.85, 0.0, 'canvas'),
    'clad_dark': ('#3b4148', 0.5, 0.3, 'galv'), 'clad_terra': ('#b5643d', 0.7, 0.0, 'concrete'),
    'board_black': ('#141516', 0.6, 0.0, 'plain'), 'water_blue': ('#2f6f8a', 0.2, 0.0, 'plain'),
    'brand_teal': ('#0f7d74', 0.4, 0.0, 'paint'), 'brand_lime': ('#a3c93a', 0.4, 0.0, 'paint'),
    'emit_warm': ('#fff1d6', 0.3, 0.0, 'plain'),
})


# ================================================================ roadside.glb
def cone():
    b = Build('Cone')
    b.box((0.42, 0.42, 0.04), 'rubber', at=(0, 0, 0), bevel=0.015)
    b.cyl(0.15, 0.03, 0.71, 'plastic_orange', at=(0, 0, 0.04), segs=14)
    for z0, z1 in ((0.38, 0.5), (0.2, 0.3)):
        r0 = 0.15 - (z0 - 0.04) / 0.71 * 0.12 + 0.004; r1 = 0.15 - (z1 - 0.04) / 0.71 * 0.12 + 0.004
        b.cyl(r0, r1, z1 - z0, 'reflect', at=(0, 0, z0), segs=14, caps=False)
    return b.done()


def work_barrier():
    b = Build('WorkBarrier')
    prof = [(-0.3, 0.0), (0.3, 0.0), (0.3, 0.12), (0.2, 0.25), (0.13, 0.9), (0.1, 0.98), (-0.1, 0.98), (-0.13, 0.9),
            (-0.2, 0.25), (-0.3, 0.12)]
    b.prism(prof, 1.9, 'plastic_red', axis='x', at=(0, 0, 0))
    b.box((1.92, 0.21, 0.22), 'plastic_white', at=(0, 0, 0.72))                      # the white top band
    for x in (-0.45, 0.45):                                                          # fork slots
        b.box((0.32, 0.62, 0.09), 'plastic_black', at=(x, 0, 0.04))
    b.box((0.12, 0.24, 0.3), 'plastic_red', at=(0.98, 0, 0.55))                      # the lugs that interlock
    b.box((0.12, 0.24, 0.3), 'plastic_red', at=(-0.98, 0, 0.2))
    b.cyl(0.06, 0.06, 0.03, 'plastic_black', at=(0, 0, 0.98), segs=10)               # the fill cap
    for x in (-0.6, 0.6):
        b.box((0.2, 0.012, 0.08), 'reflect', at=(x, -0.2, 0.55))
    return b.done()


def arrow_board():
    b = Build('ArrowBoard')
    b.box((2.4, 1.2, 0.12), 'mach_yellow', at=(0, 0.3, 0.55), bevel=0.02)            # the chassis
    b.box((1.6, 0.08, 0.08), 'mach_yellow', at=(-1.9, 0.3, 0.58))                     # the drawbar
    b.cyl(0.06, 0.06, 0.55, 'iron', at=(-2.6, 0.3, 0.05), segs=8)                     # its jack
    for y in (-0.3, 0.9):
        b.cyl(0.33, 0.33, 0.2, 'rubber', at=(0, y, 0.33), rot=RX(90), segs=18)
        b.cyl(0.18, 0.18, 0.21, 'galv', at=(0, y, 0.33), rot=RX(90), segs=12)
    b.box((2.0, 1.0, 0.7), 'mach_yellow', at=(0.1, 0.3, 0.67), bevel=0.03)            # the battery box
    b.box((0.9, 0.6, 0.04), 'board_black', at=(0.3, 0.3, 1.37), rot=RY(-20))          # a solar panel
    b.box((0.14, 0.14, 1.8), 'mach_yellow', at=(0, -0.1, 1.37))                       # the mast
    b.box((2.4, 0.12, 1.3), 'board_black', at=(0, -0.5, 1.9))                         # the board
    b.box((2.5, 0.08, 0.06), 'mach_yellow', at=(0, -0.48, 3.2))
    b.box((2.5, 0.08, 0.06), 'mach_yellow', at=(0, -0.48, 1.84))
    for x in (-1.24, 1.24):
        b.box((0.06, 0.08, 1.42), 'mach_yellow', at=(x, -0.48, 1.84))
    for y in (-0.5, 1.1):
        b.box((0.3, 0.02, 0.06), 'reflect_red', at=(1.15, y if y > 0 else -0.01, 0.6))
    return b.done()


def excavator():
    b = Build('Excavator')
    for y in (-1.15, 1.15):                                                          # the tracks
        b.box((4.2, 0.6, 0.85), 'iron', at=(0, y, 0.0), bevel=0.25, segs=3)
        b.box((3.4, 0.62, 0.12), 'rubber', at=(0, y, 0.0))
        for x in (-1.5, -0.75, 0, 0.75, 1.5):
            b.cyl(0.14, 0.14, 0.64, 'iron', at=(x, y - 0.32, 0.25), rot=RX(-90), segs=10)
    b.box((2.6, 1.8, 0.35), 'iron', at=(0, 0, 0.55))
    b.cyl(0.9, 0.9, 0.2, 'iron', at=(0, 0, 0.9), segs=24)                             # the turntable
    b.box((3.4, 2.5, 1.0), 'mach_yellow', at=(0.35, 0, 1.1), bevel=0.08)              # the house
    b.box((1.2, 2.5, 1.1), 'mach_yellow', at=(1.55, 0, 1.1), bevel=0.25, segs=3)      # the counterweight
    b.box((0.9, 0.9, 1.5), 'mach_yellow', at=(-0.85, -0.75, 2.1), bevel=0.06)         # the cab
    b.box((0.92, 0.02, 1.2), 'glass_dark', at=(-0.85, -1.205, 2.25))
    b.box((0.02, 0.8, 1.1), 'glass_dark', at=(-1.305, -0.75, 2.3))
    b.box((0.94, 0.94, 0.06), 'iron', at=(-0.85, -0.75, 3.6))
    b.cyl(0.07, 0.07, 0.8, 'iron', at=(0.9, 0.7, 2.1), segs=8)                         # the exhaust
    def beam(p0, p1, w, h, key):
        """a box from p0 to p1 (x, z) in the xz plane, w wide (y), h deep, centred on the line"""
        (x0, z0), (x1, z1) = p0, p1
        L = math.hypot(x1 - x0, z1 - z0); a = math.atan2(z1 - z0, x1 - x0)
        mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
        b.box((L, w, h), key, at=(mx + h / 2 * math.sin(a), 0.15, mz - h / 2 * math.cos(a)), rot=RY(-math.degrees(a)))
    J0, J1, J2, J3 = (-0.6, 1.6), (-2.7, 4.3), (-4.9, 4.1), (-5.5, 1.3)
    beam(J0, J1, 0.5, 0.6, 'mach_yellow')                                             # the boom, bent
    beam(J1, J2, 0.5, 0.55, 'mach_yellow')
    beam(J2, J3, 0.4, 0.42, 'mach_yellow')                                            # the stick
    for p in (J1, J2):
        b.cyl(0.32, 0.32, 0.56, 'mach_yellow', at=(p[0], 0.15 - 0.28, p[1]), rot=RX(-90), segs=14)
    b.tube([(-0.9, 0.15, 1.35), (-2.0, 0.15, 3.0)], 0.1, 'steel', segs=8)               # the rams
    b.prism([(-0.5, 0.0), (0.45, 0.0), (0.45, 0.25), (0.25, 0.9), (-0.5, 0.9)], 1.0, 'iron', axis='y', at=(-5.75, 0.15, 0.4))
    for x in (-6.2, -6.0, -5.8):
        b.box((0.08, 0.1, 0.18), 'steel', at=(x, 0.15 + (x + 6.0) * 2, 0.2))
    return b.done()


def roller():
    b = Build('Roller')
    for x in (-1.6, 1.6):
        b.cyl(0.6, 0.6, 1.7, 'steel', at=(x, 0.85, 0.6), rot=RX(90), segs=24)
        b.box((1.5, 0.06, 1.0), 'mach_yellow', at=(x, -0.92, 0.6))
        b.box((1.5, 0.06, 1.0), 'mach_yellow', at=(x, 0.92, 0.6))
        b.box((1.5, 1.9, 0.08), 'mach_yellow', at=(x, 0, 1.25))
    b.box((1.8, 1.4, 1.1), 'mach_yellow', at=(0, 0, 0.6), bevel=0.06)
    b.box((0.7, 0.6, 0.12), 'plastic_black', at=(0.2, 0, 1.75))                       # the seat
    b.box((0.08, 0.5, 0.5), 'plastic_black', at=(0.55, 0, 1.85))
    b.cyl(0.03, 0.03, 0.6, 'iron', at=(-0.35, 0, 1.7), segs=6)
    b.cyl(0.18, 0.18, 0.03, 'plastic_black', at=(-0.35, 0, 2.3), segs=14)
    for (x, y) in ((-0.8, -0.65), (0.8, -0.65), (-0.8, 0.65), (0.8, 0.65)):           # the canopy
        b.box((0.06, 0.06, 1.35), 'iron', at=(x, y, 1.7))
    b.box((1.8, 1.5, 0.08), 'mach_yellow', at=(0, 0, 3.05), bevel=0.02)
    b.cyl(0.08, 0.08, 0.12, 'buoy_orange', at=(0, 0, 3.13), segs=10)                  # the beacon
    return b.done()


def site_trailer():
    b = Build('SiteTrailer')
    L, W, H = 6.0, 2.4, 2.6
    b.box((L, W, 0.3), 'iron', at=(0, 0, 0))                                         # the skid
    b.box((L, W, H), 'plaster_white', at=(0, 0, 0.3))
    for x in (-L / 2, L / 2):
        b.box((0.1, W + 0.04, H + 0.04), 'paint_blue', at=(x, 0, 0.28))
    b.box((L + 0.1, W + 0.1, 0.12), 'paint_blue', at=(0, 0, H + 0.3))
    for k in range(13):
        b.box((0.03, 0.02, H - 0.1), 'galv', at=(-L / 2 + 0.4 + k * 0.43, -W / 2 - 0.01, 0.35))
    for x in (-1.8, 1.6):
        b.box((1.2, 0.04, 0.9), 'alu', at=(x, -W / 2 - 0.02, 1.4))
        b.box((1.1, 0.05, 0.8), 'glass_dark', at=(x, -W / 2 - 0.03, 1.45))
    b.box((0.9, 0.05, 2.0), 'paint_grey', at=(0, -W / 2 - 0.03, 0.35))               # the door
    b.box((1.2, 0.8, 0.3), 'galv', at=(0, -W / 2 - 0.4, 0.0))                       # steps
    b.box((1.2, 0.4, 0.15), 'galv', at=(0, -W / 2 - 0.2, 0.3))
    b.box((1.6, 0.04, 0.5), 'paint_yellow', at=(-1.8, -W / 2 - 0.05, 2.35))           # its sign panel
    b.cyl(0.45, 0.45, 1.0, 'plastic_white', at=(L / 2 + 0.6, 0.5, 0.0), segs=16)      # a water tank
    b.box((0.7, 0.5, 0.5), 'galv', at=(1.4, W / 2 - 0.2, H + 0.42))                   # an AC unit
    return b.done()


def work_light():
    b = Build('WorkLight')
    b.box((1.6, 1.1, 0.9), 'mach_yellow', at=(0, 0, 0.45), bevel=0.05)
    for y in (-0.62, 0.62):
        b.cyl(0.3, 0.3, 0.18, 'rubber', at=(0, y, 0.3), rot=RX(90), segs=16)
    b.box((1.2, 0.08, 0.08), 'mach_yellow', at=(-1.3, 0, 0.55))
    for a in (0, 90, 180, 270):                                                      # outriggers
        r = math.radians(a)
        b.box((1.0, 0.08, 0.08), 'mach_yellow', at=(math.cos(r) * 0.8, math.sin(r) * 0.8, 0.45), rot=RZ(a))
        b.cyl(0.1, 0.1, 0.45, 'iron', at=(math.cos(r) * 1.25, math.sin(r) * 1.25, 0.0), segs=8)
    b.cyl(0.09, 0.06, 5.2, 'galv', at=(0, 0, 1.35), segs=10)
    b.box((1.8, 0.1, 0.1), 'galv', at=(0, 0, 6.3))
    for x in (-0.68, -0.23, 0.23, 0.68):
        b.box((0.4, 0.14, 0.32), 'paint_grey', at=(x, -0.08, 6.4), rot=RX(-15))
        b.box((0.34, 0.02, 0.26), 'emit_warm', at=(x, -0.17, 6.42), rot=RX(-15))
    return b.done()


def speed_camera():
    b = Build('SpeedCamera')
    b.box((0.6, 0.6, 0.2), 'concrete_new', at=(0, 0, 0))
    for k in range(6):
        b.cyl(0.11, 0.11, 0.25, 'paint_yellow' if k % 2 == 0 else 'paint_black', at=(0, 0, 0.2 + k * 0.25), segs=12)
    b.cyl(0.1, 0.08, 2.4, 'paint_grey', at=(0, 0, 1.7), segs=12)
    b.box((0.6, 0.7, 0.75), 'paint_grey', at=(0, -0.05, 4.0), bevel=0.04)
    b.box((0.64, 0.74, 0.06), 'paint_yellow', at=(0, -0.05, 4.75))
    b.cyl(0.11, 0.11, 0.06, 'glass_dark', at=(-0.12, -0.38, 4.45), rot=RX(90), segs=14)
    b.box((0.16, 0.04, 0.2), 'plastic_white', at=(0.15, -0.41, 4.3))
    b.box((0.5, 0.02, 0.12), 'reflect', at=(0, -0.41, 4.08))
    return b.done()


def binoculars():
    b = Build('Binoculars')
    b.cyl(0.25, 0.25, 0.08, 'iron', at=(0, 0, 0), segs=16)
    b.cyl(0.07, 0.06, 1.1, 'paint_green', at=(0, 0, 0.08), segs=12)
    b.box((0.26, 0.2, 0.22), 'paint_green', at=(0, 0, 1.12), bevel=0.04)
    for x in (-0.09, 0.09):
        b.cyl(0.075, 0.09, 0.38, 'paint_green', at=(x, 0.1, 1.38), rot=RX(90), segs=14)
        b.cyl(0.06, 0.06, 0.02, 'glass_dark', at=(x, -0.29, 1.38), rot=RX(90), segs=12)
        b.cyl(0.04, 0.04, 0.08, 'rubber', at=(x, 0.18, 1.38), rot=RX(90), segs=10)
    b.box((0.1, 0.06, 0.12), 'steel', at=(0.17, 0, 1.15))
    return b.done()


def truck_fuel():
    b = Build('TruckFuel')
    b.box((8.0, 1.5, 0.2), 'concrete_new', at=(0, 0, 0), bevel=0.04)
    b.box((8.05, 1.55, 0.06), 'paint_yellow', at=(0, 0, 0.0))
    for x in (-2.0, 2.0):
        b.box((0.9, 0.6, 2.4), 'plastic_white', at=(x, 0, 0.2), bevel=0.04)
        b.box((0.92, 0.62, 0.3), 'brand_teal', at=(x, 0, 2.6))
        b.box((0.7, 0.02, 0.4), 'glass_dark', at=(x, -0.31, 1.6))
        b.box((0.7, 0.02, 0.4), 'glass_dark', at=(x, 0.31, 1.6))
        for s in (-1, 1):
            b.box((0.18, 0.08, 0.3), 'plastic_black', at=(x + 0.3 * s, -0.33, 1.0))
            b.tube([(x + 0.3 * s, -0.36, 1.05), (x + 0.32 * s, -0.5, 0.6), (x + 0.4 * s, -0.42, 0.3)], 0.025, 'rubber', segs=6, bend=0.15)
        b.cyl(0.04, 0.04, 1.6, 'galv', at=(x + 0.35, 0, 2.9), segs=8)                 # the hose boom
        b.box((0.08, 1.6, 0.08), 'galv', at=(x + 0.35, -0.4, 4.5))
    for x in (-3.8, 3.8):
        b.cyl(0.14, 0.14, 1.1, 'paint_yellow', at=(x, 0, 0.2), segs=12)
    b.cyl(0.25, 0.22, 0.9, 'plastic_grey', at=(0, 0.35, 0.2), segs=14)
    b.box((0.5, 0.3, 0.9), 'paint_red', at=(0, -0.45, 0.2))                         # a fire box
    return b.done()


# ================================================================ roadside_big.glb
def diner():
    b = Build('Diner')
    L, W, H = 20.0, 9.0, 4.2
    b.box((L + 6, W + 3, 0.35), 'concrete_new', at=(0, 0, 0), bevel=0.03)             # the plinth
    b.box((L, W, H), 'diner_steel', at=(0, 0, 0.35))
    for s in (-1, 1):                                                                 # rounded ends
        b.cyl(W / 2, W / 2, H, 'diner_steel', at=(s * L / 2, 0, 0.35), segs=32)
        b.cyl(W / 2 + 0.03, W / 2 + 0.03, 0.5, 'diner_red', at=(s * L / 2, 0, 0.6), segs=32, caps=False)
        b.cyl(W / 2 + 0.02, W / 2 + 0.02, 1.2, 'glass_shop', at=(s * L / 2, 0, 1.6), segs=32, caps=False)
        b.cyl(W / 2 + 0.06, W / 2 + 0.06, 0.18, 'diner_red', at=(s * L / 2, 0, 3.0), segs=32, caps=False)
    for s in (-1, 1):                                                                 # the long sides
        y = s * (W / 2 + 0.02)
        b.box((L, 0.06, 0.5), 'diner_red', at=(0, y, 0.6))
        b.box((L, 0.04, 1.2), 'glass_shop', at=(0, y, 1.6))
        b.box((L, 0.1, 0.18), 'diner_red', at=(0, y + s * 0.02, 3.0))
        for k in range(11):
            x = -L / 2 + 0.6 + k * (L - 1.2) / 10
            b.box((0.1, 0.1, 1.25), 'diner_steel', at=(x, y + s * 0.02, 1.57))
        for k in range(30):                                                           # the ribs above
            b.box((0.05, 0.06, 0.8), 'steel', at=(-L / 2 + 0.3 + k * (L - 0.6) / 29, y + s * 0.03, 3.25))
    b.box((L + 0.4, W + 0.6, 0.3), 'diner_cream', at=(0, 0, H + 0.35), bevel=0.1)      # the roof's lip
    for s in (-1, 1):
        b.cyl(W / 2 + 0.3, W / 2 + 0.3, 0.3, 'diner_cream', at=(s * L / 2, 0, H + 0.35), segs=32)
    for x in (-5.0, 0.0, 5.0):
        b.box((1.8, 1.4, 0.8), 'galv', at=(x, 2.2, H + 0.65), bevel=0.04)
    # the vestibule toward -y, a step and a ramp
    b.box((3.6, 2.2, 3.4), 'diner_cream', at=(-3.0, -W / 2 - 1.0, 0.35), bevel=0.05)
    b.box((2.0, 0.06, 2.4), 'glass_shop', at=(-3.0, -W / 2 - 2.12, 0.35))
    b.box((0.08, 0.08, 2.4), 'steel', at=(-3.0, -W / 2 - 2.14, 0.35))
    b.box((3.8, 2.4, 0.2), 'diner_red', at=(-3.0, -W / 2 - 1.0, 3.75))
    b.box((3.0, 1.6, 0.2), 'concrete_new', at=(-3.0, -W / 2 - 2.9, 0.0))
    b.prism([(0, 0.0), (4.0, 0.0), (0, 0.35)], 1.5, 'concrete_new', axis='y', at=(-0.9, -W / 2 - 2.5, 0.0))
    # the roof sign's frame (the board: the game's)
    for x in (-4.5, 4.5):
        b.box((0.25, 0.25, 3.0), 'paint_red', at=(x, 0.0, H + 0.65))
    b.box((11.4, 0.5, 2.6), 'paint_red', at=(0, 0.0, H + 2.3), bevel=0.05)
    b.box((11.0, 0.05, 2.2), 'board_black', at=(0, -0.27, H + 2.5))
    # the back: a kitchen block, bins, a gas cage
    b.box((6.0, 3.0, 3.6), 'plaster_white', at=(5.0, W / 2 + 1.5, 0.35))
    b.box((1.8, 1.0, 1.3), 'plastic_green', at=(9.5, W / 2 + 0.9, 0.35))
    b.box((0.8, 0.8, 0.4), 'galv', at=(5.0, W / 2 + 1.5, 3.95))
    for x in (-9.0, 9.0):                                                             # planters by the front
        b.box((2.2, 0.8, 0.5), 'stone_base', at=(x, -W / 2 - 0.8, 0.35))
        for k in range(3):
            b.ball(0.35, 'leaf', at=(x - 0.7 + k * 0.7, -W / 2 - 0.8, 1.05), sub=2, noise=0.1, seed=k + abs(int(x)))
    return b.done()


def sculpture():
    b = Build('Sculpture')
    b.box((26.0, 12.0, 0.8), 'stone_warm', at=(0, 0, 0), bevel=0.06)
    b.box((26.4, 12.4, 0.12), 'stone_base', at=(0, 0, 0))
    # every arc is a tall half-ellipse whose two feet stand on the plinth top (z 0.8); they interlock by yaw
    arcs = [((0, 0, 0.8), 11.0, 1.2, 0, 1.75, 'sculpt_red'), ((0.8, 0.3, 0.8), 9.6, 1.0, 24, 1.95, 'sculpt_white'),
            ((-0.8, -0.3, 0.8), 8.6, 1.05, -26, 2.15, 'sculpt_blue'), ((0.3, 0.6, 0.8), 6.8, 0.9, 45, 2.4, 'sculpt_red'),
            ((-0.3, -0.5, 0.8), 5.4, 0.8, -58, 2.9, 'sculpt_white')]
    for (cx, cy, cz), R, r, yaw, zs, key in arcs:
        pts = []
        n = 14
        tilt = math.radians(10)
        for k in range(n + 1):
            a = math.pi * k / n
            x, z = math.cos(a) * R, math.sin(a) * R * zs
            y = math.sin(a) * R * math.sin(tilt) * 0.5
            yr = math.radians(yaw)
            X = x * math.cos(yr) - y * math.sin(yr); Y = x * math.sin(yr) + y * math.cos(yr)
            pts.append((cx + X, cy + Y, cz + z))
        # (stand the arc's feet on what's below)
        b.tube(pts, r, key, segs=12, bend=0.01)
        for p in (pts[0], pts[-1]):
            b.cyl(r * 1.3, r * 1.3, 0.3, 'iron', at=(p[0], p[1], max(0.8, p[2] - 0.3)), segs=14)
    b.box((2.2, 0.08, 0.9), 'stone_base', at=(0, -6.25, 0.0))
    b.box((1.6, 0.03, 0.5), 'steel', at=(0, -6.3, 0.2))
    return b.done()


def lookout_deck():
    b = Build('LookoutDeck')
    L, W, Z = 14.0, 8.0, 1.2
    for x in (-6.5, -3.25, 0, 3.25, 6.5):
        for y in (-3.6, 0, 3.6):
            b.box((0.22, 0.22, Z), 'deck_wood', at=(x, y, 0))
    b.box((L, W, 0.12), 'deck_wood', at=(0, 0, Z - 0.12))
    for k in range(int(L / 0.16)):
        b.box((0.02, W, 0.005), 'wood_grey', at=(-L / 2 + 0.16 * k, 0, Z))
    for s in (-1, 1):                                                                 # rails (open toward -y: the view)
        b.box((L, 0.08, 0.08), 'wood_light', at=(0, s * W / 2, Z + 1.0))
        b.box((L, 0.04, 0.04), 'steel', at=(0, s * W / 2, Z + 0.5))
        for k in range(15):
            b.box((0.1, 0.1, 1.0), 'deck_wood', at=(-L / 2 + k * L / 14, s * W / 2, Z))
    for s in (-1, 1):
        b.box((0.08, W, 0.08), 'wood_light', at=(s * L / 2, 0, Z + 1.0))
        for k in range(1, 6):
            b.box((0.1, 0.1, 1.0), 'deck_wood', at=(s * L / 2, -W / 2 + k * W / 6, Z))
    for k in range(6):                                                                # steps at +x, toward +y
        b.box((1.6, 0.35, 0.2), 'deck_wood', at=(L / 2 - 1.2, W / 2 + 0.2 + k * 0.35, Z - 0.2 - k * 0.2))
    for x in (-5.5, -1.0):                                                            # the pergola
        for y in (1.5, 3.4):
            b.box((0.18, 0.18, 2.6), 'deck_wood', at=(x, y, Z))
    for k in range(14):
        b.box((0.08, 2.6, 0.18), 'wood_light', at=(-6.0 + k * 0.4, 2.45, Z + 2.6))
    b.box((5.0, 0.15, 0.2), 'deck_wood', at=(-3.25, 1.5, Z + 2.45))
    b.box((5.0, 0.15, 0.2), 'deck_wood', at=(-3.25, 3.4, Z + 2.45))
    for x in (-4.6, -2.0):                                                            # benches under it
        b.box((1.8, 0.45, 0.06), 'wood_light', at=(x, 2.9, Z + 0.42))
        b.box((0.08, 0.4, 0.42), 'iron', at=(x - 0.8, 2.9, Z))
        b.box((0.08, 0.4, 0.42), 'iron', at=(x + 0.8, 2.9, Z))
    b.box((1.6, 0.08, 1.0), 'paint_green', at=(3.0, -W / 2 + 0.3, Z + 0.5))            # the info board
    b.box((1.4, 0.02, 0.8), 'paper', at=(3.0, -W / 2 + 0.25, Z + 0.6))
    for x in (2.3, 3.7):
        b.box((0.08, 0.08, 1.5), 'paint_green', at=(x, -W / 2 + 0.3, Z))
    return b.done()


def led_billboard():
    b = Build('LedBillboard')
    b.box((2.4, 2.4, 0.4), 'concrete_new', at=(0, 0, 0))
    b.cyl(0.6, 0.5, 10.0, 'paint_grey', at=(0, 0, 0.4), segs=20)
    b.box((2.0, 1.2, 0.5), 'paint_grey', at=(0, 0, 9.8))
    b.box((12.0, 0.8, 4.5), 'clad_dark', at=(0, 0, 10.0), bevel=0.05)                 # the frame
    for s in (-1, 1):
        b.box((11.6, 0.04, 4.1), 'board_black', at=(0, s * 0.41, 10.2))
    b.box((12.0, 1.0, 0.06), 'galv', at=(0, -0.9, 9.9))                              # a catwalk
    for k in range(13):
        b.box((0.03, 0.03, 0.9), 'galv', at=(-6.0 + k, -1.38, 9.96))
    b.box((12.0, 0.03, 0.03), 'galv', at=(0, -1.38, 10.86))
    b.box((0.6, 0.4, 0.8), 'paint_grey', at=(4.5, 0.65, 9.95))                        # the controller box
    return b.done()


def fountain():
    b = Build('Fountain')
    b.lathe([(0.0, 0.0), (5.5, 0.0), (5.5, 0.7), (5.0, 0.75), (4.9, 0.3), (0.0, 0.3)], 'stone_warm', segs=48)
    b.lathe([(0.0, 0.29), (4.95, 0.29), (4.95, 0.3), (0.0, 0.3)], 'water_blue', segs=48)
    b.lathe([(0.0, 0.3), (0.55, 0.3), (0.45, 1.2), (0.35, 2.3), (0.3, 3.5), (0.0, 3.5)], 'stone_warm', segs=24)
    for z, r in ((1.2, 2.2), (2.3, 1.4), (3.3, 0.8)):
        b.lathe([(0.0, z), (r, z + 0.05), (r + 0.1, z + 0.3), (r - 0.12, z + 0.32), (0.0, z + 0.2)], 'stone_warm', segs=32)
    b.lathe([(0.0, 3.5), (0.2, 3.5), (0.12, 3.9), (0.0, 4.0)], 'stone_warm', segs=16)
    for k in range(8):                                                                # a low hedge ring round it
        a = 2 * math.pi * k / 8
        b.ball(0.5, 'leaf', at=(math.cos(a) * 6.3, math.sin(a) * 6.3, 0.55), sub=2, noise=0.12, seed=k, scale=(1.3, 1.3, 0.9))
    return b.done()


def gateway_wall():
    b = Build('GatewayWall')
    L = 22.0
    b.box((L + 1.0, 2.2, 0.35), 'stone_base', at=(0, 0.2, 0))
    b.box((L, 1.0, 2.6), 'stone_warm', at=(0, 0, 0.35))
    for k in range(9):
        b.box((L + 0.02, 1.02, 0.02), 'stone_base', at=(0, 0, 0.6 + k * 0.28))         # coursing
    b.box((L + 0.3, 1.3, 0.18), 'concrete_new', at=(0, 0, 2.95), bevel=0.03)
    for s in (-1, 1):
        b.box((1.6, 1.6, 3.8), 'stone_base', at=(s * (L / 2 + 0.8), 0, 0.0), bevel=0.04)
        b.box((1.8, 1.8, 0.2), 'concrete_new', at=(s * (L / 2 + 0.8), 0, 3.8))
        b.cyl(0.35, 0.25, 0.6, 'paint_black', at=(s * (L / 2 + 0.8), 0, 4.0), segs=12)
        b.ball(0.3, 'emit_warm', at=(s * (L / 2 + 0.8), 0, 4.8), sub=2)
        b.box((3.0, 1.6, 0.6), 'stone_base', at=(s * (L / 2 + 3.4), 0.3, 0.0))
        for k in range(4):
            b.ball(0.4, 'leaf', at=(s * (L / 2 + 2.3 + k * 0.7), 0.3, 0.9), sub=2, noise=0.12, seed=k * 3 + s + 1)
    for k in range(10):                                                               # flowers along its foot
        key = ('paint_red', 'paint_yellow', 'paint_white')[k % 3]
        b.ball(0.32, 'leaf', at=(-L / 2 + 1.1 + k * 2.2, -0.95, 0.5), sub=2, noise=0.1, seed=40 + k, scale=(1.4, 1, 0.8))
        b.ball(0.12, key, at=(-L / 2 + 1.1 + k * 2.2, -1.1, 0.78), sub=1)
    return b.done()


def store_front(b, x0, x1, D, key_aw, door=0.0):
    """one shop's front between x0 and x1 at y = -D/2 (the glass, the mullions, a door, the awning)"""
    y = -D / 2
    b.box((x1 - x0 - 0.3, 0.06, 2.8), 'glass_shop', at=((x0 + x1) / 2, y - 0.01, 0.45))
    for k in range(5):
        x = x0 + 0.15 + k * (x1 - x0 - 0.3) / 4
        b.box((0.09, 0.12, 2.85), 'alu', at=(x, y - 0.04, 0.42))
    b.box((x1 - x0 - 0.3, 0.12, 0.1), 'alu', at=((x0 + x1) / 2, y - 0.04, 3.25))
    xd = (x0 + x1) / 2 + door
    b.box((1.8, 0.14, 2.4), 'alu', at=(xd, y - 0.05, 0.42))
    b.box((1.6, 0.15, 2.25), 'glass_dark', at=(xd, y - 0.06, 0.45))
    b.prism([(0, 0), (1.8, -0.5), (1.8, -0.62), (0, -0.12)], x1 - x0 - 0.6, key_aw, axis='x', at=((x0 + x1) / 2, y - 0.08, 3.55))


def strip_mall():
    b = Build('StripMall')
    L, D, H = 60.0, 16.0, 5.4
    b.box((L, D, 0.15), 'concrete_new', at=(0, 0, 0))
    b.box((L, D - 3.0, H), 'plaster_white', at=(0, 1.5, 0))
    b.box((L, 3.0, 0.42), 'concrete_new', at=(0, -D / 2 + 1.5, 0))                   # the colonnade's walk
    for k in range(13):
        b.box((0.4, 0.4, H - 0.4), 'stone_warm', at=(-L / 2 + 0.2 + k * (L - 0.4) / 12, -D / 2 + 0.25, 0.4))
    b.box((L + 0.4, 3.4, 0.4), 'plaster_white', at=(0, -D / 2 + 1.5, H - 0.4))
    b.box((L + 0.42, 0.12, 1.4), 'clad_dark', at=(0, -D / 2 - 0.06, H - 1.6))        # the sign band
    keys = ['awning_a', 'awning_b', 'awning_c', 'awning_b', 'awning_a']
    for k in range(5):
        x0 = -L / 2 + k * L / 5; x1 = x0 + L / 5
        y = -D / 2 + 3.0
        b.box((x1 - x0 - 0.3, 0.06, 2.8), 'glass_shop', at=((x0 + x1) / 2, y - 0.01, 0.45))
        for j in range(5):
            b.box((0.09, 0.12, 2.85), 'alu', at=(x0 + 0.15 + j * (x1 - x0 - 0.3) / 4, y - 0.04, 0.42))
        b.box((1.8, 0.14, 2.4), 'alu', at=((x0 + x1) / 2, y - 0.05, 0.42))
        b.box((1.6, 0.15, 2.25), 'glass_dark', at=((x0 + x1) / 2, y - 0.06, 0.45))
        b.box((x1 - x0 - 0.2, 0.1, 0.6), keys[k], at=((x0 + x1) / 2, -D / 2 - 0.08, H - 2.2))
        b.box((0.2, D - 3.0, 0.4), 'stone_warm', at=(x0, 1.5, H))
    b.box((L, 0.3, 0.8), 'plaster_white', at=(0, D / 2 - 0.15, H))                   # parapets
    b.box((L, 0.3, 0.8), 'plaster_white', at=(0, -D / 2 + 3.15, H))
    for x in (-22.0, -8.0, 7.0, 21.0):
        b.box((2.2, 1.6, 1.1), 'galv', at=(x, 4.0, H), bevel=0.04)
    for x in (-25.0, 0.0, 25.0):                                                      # service doors at the back
        b.box((1.2, 0.06, 2.2), 'paint_grey', at=(x, D / 2 + 0.02, 0.15))
        b.box((1.2, 0.8, 1.3), 'plastic_green', at=(x + 2.2, D / 2 + 0.6, 0.0))
    return b.done()


def drive_thru():
    b = Build('DriveThru')
    L, D, H = 18.0, 12.0, 4.4
    b.box((L + 8, D + 6, 0.15), 'concrete_new', at=(-2.0, -1.0, 0))
    b.box((L, D, H), 'clad_terra', at=(0, 0, 0.15))
    b.box((L, 0.08, 2.6), 'glass_shop', at=(0, -D / 2 - 0.02, 0.5))
    for k in range(7):
        b.box((0.1, 0.12, 2.7), 'alu', at=(-L / 2 + 0.2 + k * (L - 0.4) / 6, -D / 2 - 0.05, 0.45))
    b.box((L + 0.6, 1.8, 0.25), 'plaster_white', at=(0, -D / 2 - 0.6, 3.3))           # a canopy over the front
    b.box((L + 0.4, D + 0.4, 0.6), 'plaster_white', at=(0, 0, H + 0.15))
    b.box((4.0, 4.0, 3.6), 'paint_yellow', at=(-6.0, -2.0, H + 0.15))                  # the tower
    b.box((4.2, 4.2, 0.3), 'plaster_white', at=(-6.0, -2.0, H + 3.75))
    b.box((3.6, 0.05, 2.0), 'board_black', at=(-6.0, -4.03, H + 1.0))
    # the drive-through window at +x, its canopy, the menu board along the lane
    b.box((0.08, 1.8, 1.2), 'glass_shop', at=(L / 2 + 0.02, 2.0, 1.1))
    b.box((2.4, 4.0, 0.25), 'paint_yellow', at=(L / 2 + 1.2, 2.0, 3.3))
    b.box((0.12, 0.12, 3.15), 'galv', at=(L / 2 + 2.3, 0.2, 0.15))
    b.box((0.12, 0.12, 3.15), 'galv', at=(L / 2 + 2.3, 3.8, 0.15))
    b.box((0.3, 2.4, 2.0), 'clad_dark', at=(L / 2 + 4.0, -5.0, 0.15))
    b.box((0.04, 2.2, 1.4), 'board_black', at=(L / 2 + 3.83, -5.0, 0.6))
    b.box((0.3, 0.3, 1.3), 'paint_yellow', at=(L / 2 + 4.0, -3.0, 0.15))               # the speaker post
    for x in (-6.0, -2.0, 2.0, 6.0):                                                  # the terrace
        b.cyl(0.45, 0.45, 0.05, 'plastic_white', at=(x, -D / 2 - 3.0, 0.9), segs=16)
        b.cyl(0.05, 0.05, 0.75, 'iron', at=(x, -D / 2 - 3.0, 0.15), segs=8)
        for s in (-1, 1):
            b.box((0.42, 0.42, 0.05), 'plastic_red', at=(x + s * 0.7, -D / 2 - 3.0, 0.6))
            b.box((0.42, 0.05, 0.45), 'plastic_red', at=(x + s * 0.7, -D / 2 - 3.2 + 0.4 * (s > 0), 0.65))
            b.cyl(0.03, 0.03, 0.45, 'iron', at=(x + s * 0.7, -D / 2 - 3.0, 0.15), segs=6)
    b.box((1.0, 0.8, 1.2), 'plastic_green', at=(-L / 2 - 1.5, D / 2 - 1.0, 0.15))
    return b.done()


def showroom():
    b = Build('Showroom')
    L, D, H = 30.0, 18.0, 7.0
    b.box((L, D, 0.2), 'concrete_new', at=(0, 0, 0))
    b.box((L, 0.3, H), 'clad_dark', at=(0, D / 2 - 0.15, 0))
    for s in (-1, 1):
        b.box((0.3, D, H), 'clad_dark', at=(s * (L / 2 - 0.15), 0, 0))
        b.box((0.04, D - 4, 4.0), 'glass_shop', at=(s * (L / 2 + 0.01), -1.0, 1.0))
    b.box((L - 0.6, 0.06, H - 0.8), 'glass_shop', at=(0, -D / 2 + 0.05, 0.2))
    for k in range(11):
        b.box((0.12, 0.2, H - 0.6), 'alu', at=(-L / 2 + 0.3 + k * (L - 0.6) / 10, -D / 2, 0.2))
    b.box((L - 0.6, 0.2, 0.15), 'alu', at=(0, -D / 2, 3.4))
    b.box((L + 1.0, D + 1.0, 0.5), 'paint_white', at=(0, 0, H))                        # the roof's slab
    b.box((6.0, 1.2, H + 3.0), 'paint_white', at=(-9.0, -D / 2 - 0.4, 0))               # the portal (the sign: game)
    b.box((4.0, 0.05, 2.0), 'board_black', at=(-9.0, -D / 2 - 1.02, H + 0.4))
    b.box((3.2, 0.05, 3.6), 'glass_dark', at=(-9.0, -D / 2 - 1.02, 0.2))
    for k in range(3):                                                                # display plinths inside
        b.cyl(2.4, 2.4, 0.15, 'terrazzo', at=(-4.0 + k * 7.0, -1.0, 0.2), segs=28)
    for x in (-8.0, 8.0):
        b.box((1.2, 1.0, 0.9), 'galv', at=(x, 4.0, H + 0.5))
    return b.done()


SMALL = [cone, work_barrier, arrow_board, excavator, roller, site_trailer, work_light, speed_camera, binoculars, truck_fuel]
BIG = [diner, sculpture, lookout_deck, led_billboard, fountain, gateway_wall, strip_mall, drive_thru, showroom]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    only = A[A.index('--only') + 1] if '--only' in A else None
    for name, fns in (('Roadside', SMALL), ('RoadsideBig', BIG)):
        if only and only != name:
            continue
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob)
        obs = [fn() for fn in fns]
        for ob in obs:
            co = [v.co.z for v in ob.data.vertices]
            assert min(co) > -0.006, (ob.name, 'below the ground', min(co))
        out = os.path.abspath(os.path.join(OUT, 'roadside.glb' if name == 'Roadside' else 'roadside_big.glb'))
        report = K.bake_and_export(obs, out, size=SIZE, name=name, samples=24)
        for n, r in report.items():
            K.log(n, r)
        if RENDERS:
            os.makedirs(RENDERS, exist_ok=True)
            sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24
            sc.render.resolution_x, sc.render.resolution_y = 1800, 800
            x = 0.0
            for ob in obs:
                w = max(ob.dimensions.x, 0.8)
                ob.location.x = x + w / 2; x += w + 1.0
            for ob in obs:
                ob.location.x -= x / 2
            w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
            w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
            sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
            sun.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(sun)
            cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
            cam.location = (0, -x * 0.75, x * 0.18); cam.data.lens = 30
            cam.rotation_euler = (Vector((0, 0, 1.5)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(RENDERS, name + '.jpg'); sc.render.image_settings.file_format = 'JPEG'
            bpy.ops.render.render(write_still=True)
            for o in (sun, cam):
                bpy.data.objects.remove(o)


main()

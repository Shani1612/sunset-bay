"""The airport, for the game: made here with blender/propkit.py (shapes, materials, a baked texture set), exported
to city/assets/airport.glb (the small things) and city/assets/airport_big.glb (the buildings). All original designs.

    python blender/make_airport.py [--size 2048] [--renders DIR] [--only Airport|AirportBig]

Each is modelled along x, its front toward -y (the game's +z), standing on z = 0 at its origin:

  ---- airport.glb
  EdgeLight    a runway edge light: a frangible stem, a lens head (its top lit by the game)
  TaxiLight    a taxiway edge light: the same, a blue lens
  Papi         a PAPI unit: four lamp boxes on legs in a row along x, facing -y
  Windsock     a windsock on a 6 m mast: a hoop, an orange and white striped sock out along +x
  TaxiSign     a taxiway sign, 2.4 x 0.9 m on two legs: black face toward -y (the game's lettering at y = -0.16)
  GateHouse    a guard booth at the gate, 3 x 2.4 m: windows, a flat roof, a barrier arm along +x
  BagTug       a baggage tug, 3 m: a low body, a cab frame, a tow hitch toward +x
  BagCart      a baggage cart, 3.2 m: a covered bed on four wheels, a drawbar toward -x
  FuelTruck    an aircraft fuel truck, 10 m: a cab toward -x, a tank, hose reels
  StairsTruck  a passenger stairs truck, 8 m: a small cab toward -x, the stairs rising toward +x to 3.2 m
  ---- airport_big.glb
  Terminal     the terminal, 280 x 46 m: a glass front toward -y (the apron), a wave roof, a landside entrance
               canopy toward +y (the station), four gates (at x = 100, 40, -20, -80) with a jet bridge each from a rotunda
               at (x - 9, -28.5) to its cab at (x - 3.25, -42.4), its floor 3.0 m up (a jet's door, its nose at y -37)
  Tower        the control tower, 44 m: a tapered shaft, a glazed cab, a base building
  Hangar       a hangar, 50 x 40 m: an arched roof, sliding doors toward -y (half open: a dark inside)
  FuelFarm     the fuel farm, 48 x 40 m: three tanks in a bund wall, pipes, a pump house, a loading bay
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
    'glass_term': ('#4c6672', 0.06, 0.2, 'plain'), 'clad_silver': ('#c3c7cc', 0.35, 0.7, 'brushed'),
    'roof_white': ('#e9e8e3', 0.6, 0.0, 'paint'), 'tower_conc': ('#d6d2c8', 0.85, 0.0, 'concrete'),
    'hangar_clad': ('#a7afb6', 0.5, 0.4, 'galv'), 'dark_inside': ('#1d2023', 0.9, 0.0, 'plain'),
    'emit_blue': ('#5b8cff', 0.3, 0.0, 'plain'), 'sock_orange': ('#f2641a', 0.8, 0.0, 'canvas'),
    'gse_yellow': ('#e3ad1f', 0.45, 0.0, 'paint'), 'gse_white': ('#e6e6e2', 0.45, 0.0, 'paint'),
    'tank_white': ('#dedcd6', 0.5, 0.2, 'paint'), 'bridge_grey': ('#9ea4a8', 0.45, 0.4, 'galv'),
    'sign_black': ('#121314', 0.6, 0.0, 'plain'), 'floor_grey': ('#6d6f70', 0.8, 0.0, 'concrete'),
})


# ================================================================ airport.glb
def edge_light(name='EdgeLight', lens='emit_warm'):
    b = Build(name)
    b.cyl(0.09, 0.09, 0.05, 'concrete', at=(0, 0, 0), segs=10)
    b.cyl(0.035, 0.035, 0.32, 'paint_yellow', at=(0, 0, 0.05), segs=8)
    b.cyl(0.07, 0.06, 0.06, 'steel', at=(0, 0, 0.37), segs=10)
    b.cyl(0.06, 0.05, 0.08, lens, at=(0, 0, 0.43), segs=10)
    return b.done()


def papi():
    b = Build('Papi')
    for k in range(4):
        x = -4.5 + k * 3.0
        for s in (-0.5, 0.5):
            b.cyl(0.05, 0.05, 0.6, 'steel', at=(x + s, 0.2, 0.0), segs=6)
        b.box((1.3, 0.9, 0.55), 'paint_white', at=(x, 0.2, 0.6), bevel=0.03)
        for s in (-0.3, 0.3):
            b.cyl(0.16, 0.16, 0.05, 'emit_warm', at=(x + s, -0.27, 0.88), segs=12, rot=RX(90))
    return b.done()


def windsock():
    b = Build('Windsock')
    b.cyl(0.5, 0.5, 0.15, 'concrete', at=(0, 0, 0), segs=12)
    b.cyl(0.06, 0.05, 6.0, 'paint_white', at=(0, 0, 0.15), segs=8)
    for k in range(6):                                                               # red and white bands
        b.cyl(0.065, 0.065, 0.5, 'paint_red' if k % 2 == 0 else 'paint_white', at=(0, 0, 0.2 + k * 1.0), segs=8, caps=False)
    b.cyl(0.42, 0.42, 0.06, 'steel', at=(0.1, 0, 5.85), segs=16, rot=RY(90))
    for k in range(5):                                                               # the sock: tapering stripes
        r0, r1 = 0.42 - k * 0.055, 0.42 - (k + 1) * 0.055
        b.cyl(r0, r1, 0.75, 'sock_orange' if k % 2 == 0 else 'paint_white', at=(0.15 + k * 0.75, 0, 5.88), segs=12, rot=RY(90), caps=k == 4)
    return b.done()


def taxi_sign():
    b = Build('TaxiSign')
    for x in (-0.9, 0.9):
        b.cyl(0.04, 0.04, 0.35, 'steel', at=(x, 0, 0), segs=6)
    b.box((2.4, 0.3, 0.9), 'paint_yellow', at=(0, 0, 0.35), bevel=0.02)
    b.box((2.3, 0.02, 0.8), 'sign_black', at=(0, -0.15, 0.4))
    return b.done()


def gate_house():
    b = Build('GateHouse')
    b.box((3.4, 2.8, 0.2), 'concrete', at=(0, 0, 0))
    b.box((3.0, 2.4, 2.6), 'roof_white', at=(0, 0, 0.2))
    for s in (-1, 1):
        b.box((2.4, 0.04, 1.1), 'glass_term', at=(0, s * 1.22, 1.2))
    b.box((0.04, 1.8, 1.1), 'glass_term', at=(1.52, 0, 1.2))
    b.box((0.04, 0.9, 2.0), 'paint_grey', at=(-1.52, 0.5, 0.2))
    b.box((3.6, 3.0, 0.2), 'paint_blue', at=(0, 0, 2.8), bevel=0.03)
    b.box((0.4, 0.4, 1.0), 'paint_grey', at=(2.2, -1.0, 0))                          # the barrier's post, its arm
    b.box((5.5, 0.08, 0.1), 'reflect_red', at=(5.2, -1.0, 0.85))
    for k in range(6):
        b.box((0.45, 0.085, 0.105), 'paint_white', at=(2.9 + k * 0.9, -1.0, 0.85))
    return b.done()


def wheel(b, x, y, r=0.35, w=0.25):
    b.cyl(r, r, w, 'rubber', at=(x, y - w / 2, r), segs=14, rot=RX(-90))


def bag_tug():
    b = Build('BagTug')
    b.box((2.8, 1.4, 0.6), 'gse_yellow', at=(0, 0, 0.3), bevel=0.06)
    b.box((1.0, 1.3, 0.5), 'paint_black', at=(-0.6, 0, 0.9))                       # the seat block
    for x in (-1.1, 0.1):
        for y in (-0.6, 0.6):
            b.box((0.06, 0.06, 1.2), 'paint_black', at=(x, y, 0.9))
    b.box((1.35, 1.35, 0.06), 'gse_yellow', at=(-0.5, 0, 2.1))
    b.box((0.3, 0.2, 0.2), 'steel', at=(1.5, 0, 0.35))
    for x in (-0.9, 0.9):
        for y in (-0.72, 0.72):
            wheel(b, x, y, 0.28, 0.2)
    return b.done()


def bag_cart():
    b = Build('BagCart')
    b.box((3.0, 1.5, 0.12), 'paint_grey', at=(0, 0, 0.45))
    for x in (-1.45, 1.45):
        for y in (-0.72, 0.72):
            b.box((0.06, 0.06, 1.5), 'steel', at=(x, y, 0.57))
    b.box((3.1, 1.6, 0.06), 'canvas_blue', at=(0, 0, 2.07))
    b.box((3.0, 0.03, 0.9), 'canvas_blue', at=(0, 0.75, 1.1))
    for k, c in enumerate(('plastic_red', 'paint_black', 'plastic_blue', 'paint_dkgreen')):
        b.box((0.6, 0.45, 0.4), c, at=(-1.0 + k * 0.65, -0.2 + (k % 2) * 0.35, 0.57), bevel=0.05)
    b.box((0.9, 0.08, 0.08), 'steel', at=(-1.95, 0, 0.4))
    for x in (-1.0, 1.0):
        for y in (-0.6, 0.6):
            wheel(b, x, y, 0.2, 0.14)
    return b.done()


def fuel_truck():
    b = Build('FuelTruck')
    b.box((9.6, 2.4, 0.4), 'paint_black', at=(0.2, 0, 0.6))
    b.box((2.2, 2.4, 2.2), 'gse_white', at=(-3.8, 0, 1.0), bevel=0.08)                 # the cab
    b.box((0.05, 2.0, 0.9), 'glass_term', at=(-4.92, 0, 2.0))
    b.cyl(1.15, 1.15, 6.4, 'tank_white', at=(-1.6, 0, 2.15), segs=24, rot=RY(90))
    b.box((6.4, 0.06, 0.25), 'paint_red', at=(1.6, -1.16, 2.0))
    b.box((6.6, 0.8, 0.08), 'galv', at=(1.6, 0, 3.3))
    for x in (4.3, 4.9):
        b.cyl(0.45, 0.45, 0.4, 'paint_grey', at=(x, -0.9, 1.5), segs=14, rot=RX(90))
    for x in (-3.8, 1.2, 3.6):
        for y in (-1.05, 1.05):
            wheel(b, x, y, 0.5, 0.35)
    return b.done()


def stairs_truck():
    b = Build('StairsTruck')
    b.box((7.6, 2.3, 0.4), 'paint_grey', at=(0.2, 0, 0.5))
    b.box((1.8, 2.2, 1.7), 'gse_white', at=(-3.0, 0, 0.9), bevel=0.06)
    b.box((0.05, 1.9, 0.7), 'glass_term', at=(-3.92, 0, 1.75))
    n = 14
    for k in range(n):                                                               # the steps, up toward +x
        x = -1.6 + k * 0.38
        b.box((0.38, 1.4, 0.06), 'galv', at=(x, 0, 0.9 + k * (2.3 / n)))
    b.box((1.6, 1.6, 0.08), 'galv', at=(4.1, 0, 3.2))
    for y in (-0.75, 0.75):
        b.tube([(-1.6, y, 1.9), (3.6, y, 4.2), (4.9, y, 4.25)], 0.035, 'steel', segs=6)
        b.box((0.06, 0.06, 1.0), 'steel', at=(4.85, y, 3.28))
        for k in range(4):
            b.box((0.06, 0.06, 1.0), 'steel', at=(-1.4 + k * 1.5, y, 1.0 + k * 0.66))
    b.box((6.2, 0.05, 0.9), 'gse_white', at=(1.1, -0.78, 1.0))
    for x in (-3.0, 2.6):
        for y in (-1.0, 1.0):
            wheel(b, x, y, 0.42, 0.3)
    return b.done()


# ================================================================ airport_big.glb
def terminal():
    b = Build('Terminal')
    L, W, H = 280.0, 46.0, 12.0
    b.box((L + 4, W + 4, 0.4), 'concrete', at=(0, 0, 0))
    b.box((L, W - 6, H), 'tower_conc', at=(0, 3, 0.4))                                 # the hall's back
    b.box((L, 0.1, H - 1.2), 'glass_term', at=(0, -W / 2 + 0.05, 0.4))                # the glass front
    for k in range(57):                                                              # its mullions
        b.box((0.18, 0.3, H - 1.2), 'clad_silver', at=(-L / 2 + k * L / 56, -W / 2, 0.4))
    for z in (4.6, 8.4):
        b.box((L, 0.32, 0.22), 'clad_silver', at=(0, -W / 2, z))
    b.box((L, 3.0, 0.3), 'floor_grey', at=(0, -W / 2 + 1.5, 0.4))                     # (the floor behind the glass)
    # the wave roof: a ribbed shell over it, overhanging the front
    prof = []
    for i in range(13):
        t = i / 12.0
        prof.append((-W / 2 - 3.5 + t * (W + 5), H + 0.4 + 2.6 * math.sin(math.pi * t)))
    poly = prof + [(p[0], p[1] - 0.7) for p in reversed(prof)]
    b.prism([(x, z) for x, z in poly], L + 6, 'roof_white', axis='x', at=(0, 0, 0))
    for k in range(29):
        b.box((0.3, W + 5, 0.25), 'clad_silver', at=(-L / 2 - 3 + k * (L + 6) / 28, 1.5 - 2.5, H + 0.0))
    # the landside: a long canopy toward +y (the station), doors, a sign band (the game's)
    b.box((120.0, 10.0, 0.5), 'roof_white', at=(0, W / 2 + 5, 6.0), bevel=0.05)
    for x in range(-55, 60, 15):
        b.cyl(0.25, 0.25, 6.0, 'clad_silver', at=(x, W / 2 + 9, 0.4), segs=10)
    for x in range(-50, 55, 20):
        b.box((6.0, 0.12, 3.2), 'glass_term', at=(x, W / 2 + 0.1, 0.4))
    b.box((60.0, 0.3, 2.4), 'paint_blue', at=(0, W / 2 + 0.2, 7.0))
    # four gates: a pier stub on the front, a rotunda, the bridge to the cab
    for xs in (100.0, 40.0, -20.0, -80.0):
        xr, xc = xs - 9.0, xs - 3.25                                                  # (the rotunda; the cab, by the door)
        b.box((8.0, 4.0, 6.0), 'clad_silver', at=(xr, -W / 2 - 2.0, 0.4))
        b.cyl(1.6, 1.6, 3.0, 'bridge_grey', at=(xr, -W / 2 - 5.5, 0.4), segs=16)      # the rotunda's column
        b.cyl(2.2, 2.2, 3.4, 'clad_silver', at=(xr, -W / 2 - 5.5, 2.6), segs=20)
        p0, p1 = Vector((xr, -W / 2 - 5.5)), Vector((xc, -40.7))
        d = p1 - p0; Ln = d.length; ang = math.degrees(math.atan2(d.y, d.x))
        mid = (p0 + p1) / 2
        b.box((Ln, 2.8, 2.9), 'bridge_grey', at=(mid.x, mid.y, 2.75), rot=RZ(ang))
        for k in range(1, 4):
            q = p0 + d * (k / 4.0)
            b.box((0.12, 3.0, 0.15), 'clad_silver', at=(q.x, q.y, 5.6), rot=RZ(ang))
        b.box((2.6, 3.4, 3.2), 'clad_silver', at=(xc, -42.4, 2.6))                     # the cab
        b.box((0.3, 2.4, 0.3), 'rubber', at=(xc + 1.32, -42.4, 3.0))                   # (its bumper, toward the plane)
        q = p1 - d * (1.5 / Ln)
        b.cyl(0.25, 0.25, 2.75, 'steel', at=(q.x, q.y, 0.0), segs=8)                   # its leg, wheels
        b.box((1.6, 0.6, 0.6), 'paint_black', at=(q.x, q.y, 0.0))
    # rooftop plant
    for x in (-110, -45, 15, 75, 120):
        b.box((8.0, 5.0, 2.0), 'galv', at=(x, 10.0, H + 2.4), bevel=0.05)
    return b.done()


def tower():
    b = Build('Tower')
    b.box((16.0, 12.0, 0.3), 'concrete', at=(0, 0, 0))
    b.box((14.0, 10.0, 6.0), 'tower_conc', at=(0, 0, 0.3))
    b.box((14.0, 0.08, 2.4), 'glass_term', at=(0, -5.02, 2.0))
    b.box((15.0, 11.0, 0.4), 'roof_white', at=(0, 0, 6.3))
    b.cyl(3.0, 2.2, 32.0, 'tower_conc', at=(0, 0, 6.7), segs=20)
    for z in range(10, 38, 4):
        b.box((0.4, 0.06, 2.6), 'glass_term', at=(0, -2.75 + (z - 10) * 0.018, z))
    b.cyl(2.6, 5.2, 2.5, 'roof_white', at=(0, 0, 38.7), segs=8)                        # the cab's base, flaring out
    b.cyl(5.4, 6.0, 3.4, 'glass_term', at=(0, 0, 41.2), segs=8)                       # the glass, leaning out
    for k in range(8):
        a = math.radians(22.5 + k * 45)
        b.box((0.2, 0.2, 3.4), 'clad_silver', at=(math.cos(a) * 5.7, math.sin(a) * 5.7, 41.2))
    b.cyl(6.4, 6.4, 0.6, 'roof_white', at=(0, 0, 44.6), segs=8)
    b.cyl(0.08, 0.08, 4.0, 'steel', at=(2.0, 1.0, 45.2), segs=6)
    b.ball(0.5, 'paint_white', at=(-2.0, -1.0, 45.7), sub=2)
    return b.done()


def hangar():
    b = Build('Hangar')
    L, D, H = 50.0, 40.0, 12.0
    b.box((L + 2, D + 2, 0.3), 'concrete', at=(0, 0, 0))
    for s in (-1, 1):
        b.box((0.4, D, H), 'hangar_clad', at=(s * (L / 2 - 0.2), 0, 0.3))
    b.box((L, 0.4, H), 'hangar_clad', at=(0, D / 2 - 0.2, 0.3))
    # the arched roof: a shallow vault along y
    prof = [(-L / 2 - 0.6 + i * (L + 1.2) / 16, H + 0.3 + 4.5 * math.sin(math.pi * i / 16)) for i in range(17)]
    poly = prof + [(p[0], p[1] - 0.5) for p in reversed(prof)]
    b.prism(poly, D + 1.0, 'hangar_clad', axis='y', at=(0, 0, 0))
    b.prism([(-L / 2 + 0.2, H + 0.3)] + prof[1:-1] + [(L / 2 - 0.2, H + 0.3)], 0.3, 'hangar_clad', axis='y', at=(0, -D / 2 + 0.15, 0))
    # the doors: four leaves, the middle two slid aside (a dark inside behind)
    b.box((L - 1.0, 0.2, H - 0.3), 'dark_inside', at=(0, -D / 2 + 3.0, 0.3))
    b.box((L - 1.0, D - 4.0, 0.05), 'floor_grey', at=(0, 1.0, 0.31))
    for x, y in ((-18.5, -D / 2 + 0.3), (-6.5, -D / 2 - 0.3), (6.5, -D / 2 - 0.3), (18.5, -D / 2 + 0.3)):
        if abs(x) < 10:
            x = x * 1.9
        b.box((12.0, 0.25, H - 0.3), 'hangar_clad', at=(x, y, 0.3))
        for k in range(5):
            b.box((12.0, 0.3, 0.12), 'clad_silver', at=(x, y, 1.5 + k * 2.2))
    b.box((L, 0.5, 0.8), 'paint_blue', at=(0, -D / 2 + 0.2, H - 0.5))
    b.box((4.0, 0.12, 2.6), 'paint_grey', at=(L / 2 - 4, D / 2 + 0.05, 0.3))           # a back door
    return b.done()


def fuel_farm():
    b = Build('FuelFarm')
    W, D = 48.0, 40.0
    b.box((W, D, 0.25), 'concrete', at=(0, 0, 0))
    for s in (-1, 1):                                                                 # the bund wall
        b.box((W, 0.4, 1.2), 'concrete', at=(0, s * (D / 2 - 0.2), 0.25))
        b.box((0.4, D, 1.2), 'concrete', at=(s * (W / 2 - 0.2), 0, 0.25))
    for k, x in enumerate((-14.0, 0.0, 14.0)):                                         # three tanks
        b.cyl(5.8, 5.8, 10.0, 'tank_white', at=(x, 4.0, 0.25), segs=32)
        b.cyl(5.9, 5.9, 0.25, 'paint_red', at=(x, 4.0, 8.0), segs=32, caps=False)
        b.lathe([(5.9, 0), (4.0, 0.9), (0.4, 1.3), (0.0, 1.3)], 'tank_white', segs=32, at=(x, 4.0, 10.25))
        for a in range(0, 360, 30):
            r = math.radians(a)
        b.tube([(x + 5.8, 4.0, 1.0), (x + 6.6, 4.0, 1.0), (x + 6.6, -10.0, 1.0)], 0.18, 'galv', segs=8)
        for z in range(1, 10, 2):                                                      # the ladder up its side
            b.box((0.5, 0.05, 0.05), 'steel', at=(x - 3.0, 4.0 - 5.82, 0.25 + z))
    b.tube([(-15.0, -10.0, 1.0), (16.0, -10.0, 1.0)], 0.22, 'galv', segs=8)
    b.box((8.0, 5.0, 3.5), 'roof_white', at=(-16.0, -15.0, 0.25))                     # the pump house
    b.box((2.0, 0.08, 2.2), 'paint_grey', at=(-16.0, -17.54, 0.25))
    for x in (10.0, 16.0):                                                             # the loading bay
        b.box((0.4, 0.4, 3.5), 'paint_yellow', at=(x, -15.0, 0.25))
    b.box((7.0, 3.0, 0.25), 'galv', at=(13.0, -15.0, 3.75))
    return b.done()


SMALL = [edge_light, lambda: edge_light('TaxiLight', 'emit_blue'), papi, windsock, taxi_sign, gate_house,
         bag_tug, bag_cart, fuel_truck, stairs_truck]
BIG = [terminal, tower, hangar, fuel_farm]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    only = A[A.index('--only') + 1] if '--only' in A else None
    for name, fns in (('Airport', SMALL), ('AirportBig', BIG)):
        if only and only != name:
            continue
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob)
        obs = [fn() for fn in fns]
        for ob in obs:
            co = [v.co.z for v in ob.data.vertices]
            assert min(co) > -0.006, (ob.name, 'below the ground', min(co))
        out = os.path.abspath(os.path.join(OUT, 'airport.glb' if name == 'Airport' else 'airport_big.glb'))
        report = K.bake_and_export(obs, out, size=SIZE, name=name, samples=24)
        for n, r in report.items():
            K.log(n, r)
        if RENDERS:
            os.makedirs(RENDERS, exist_ok=True)
            sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24
            sc.render.resolution_x, sc.render.resolution_y = 1200, 600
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
            cam.location = (0, -x * 0.6, x * 0.22); cam.data.lens = 30
            cam.rotation_euler = (Vector((0, 0, 1.5)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(RENDERS, name + '.jpg'); sc.render.image_settings.file_format = 'JPEG'
            bpy.ops.render.render(write_still=True)
            for o in (sun, cam):
                bpy.data.objects.remove(o)


main()

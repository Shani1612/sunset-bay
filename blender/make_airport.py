"""The airport, for the game: made here with blender/propkit.py (shapes, materials, a baked texture set), exported
to city/assets/airport.glb (the small things) and city/assets/airport_big.glb (the buildings). All original designs.

    python blender/make_airport.py [--size 2048] [--renders DIR] [--only Airport|AirportBig|AirportGse]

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
  FireStation  the fire station, 44 x 22 m: four bays toward -y, an office wing at +x, the watch room on top
  CargoShed    the cargo terminal, 60 x 36 m: dock doors toward -y (airside), truck docks toward +y
  ---- airport_gse.glb (v36)
  PushTug, BeltLoader, CateringTruck, GPU, ULDDolly, FollowMe, FireTruck, ApronBus, Cone: the apron's vehicles,
               each along x with its cab (or drawbar) toward -x; the tug's cradle, the belt's top, the catering
               platform toward +x
  FloodMast, ApproachBar, Localizer, GlideSlope, Radar, RadarHead (turns about z), HoldSign, BlastFence,
  ThreshLight, EndLight, InsetLight, Totem: the field's lights, aids and signs, facing -y
"""
import bpy, bmesh, sys, os, math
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


# ================================================================ airport_gse.glb (v36: the apron's life, the field's aids)
K.SPEC.update({
    'emit_green': ('#7dff9a', 0.3, 0.0, 'plain'), 'emit_red': ('#ff4a3a', 0.3, 0.0, 'plain'),
    'emit_amber': ('#ffb21e', 0.3, 0.0, 'plain'), 'arff_lime': ('#c9d82a', 0.4, 0.0, 'paint'),
    'gse_grey': ('#4a4f55', 0.5, 0.0, 'paint'), 'belt_rubber': ('#1a1b1c', 0.9, 0.0, 'rubber'),
    'uld_alu': ('#b7bcc0', 0.4, 0.3, 'brushed'), 'bus_white': ('#eeeeea', 0.35, 0.0, 'paint'),
    'check_black': ('#151617', 0.5, 0.0, 'plain'),
})


def flat_text(b, txt, size, at, key, width=None, face=-1):
    """Lettering standing in the x-z plane at `at` (its centre), facing -y (face -1) or +y (face 1); squeezed to
    width if it is wider."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    sq = min(1.0, width / (max(xs) - min(xs))) if width and xs else 1.0
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2                     # (centred on its own box)
    t = bmesh.new(); t.from_mesh(me)
    for v in t.verts:
        u, w = (v.co.x - cx) * sq, v.co.y - cy
        v.co = (at[0] - face * u, at[1], at[2] + w) if face > 0 else (at[0] + u, at[1], at[2] + w)
    if face > 0:
        bmesh.ops.reverse_faces(t, faces=t.faces[:])
    t.to_mesh(me); t.free()
    n0 = len(b.bm.faces); b.bm.from_mesh(me); b.bm.faces.ensure_lookup_table()
    mi = b._mi(key)
    for f in b.bm.faces[n0:]:
        f.material_index = mi; f.smooth = False
    bpy.data.meshes.remove(me)


def beacon(b, x, y, z, key='emit_amber'):
    b.cyl(0.13, 0.13, 0.06, 'paint_black', at=(x, y, z), segs=10)
    b.cyl(0.11, 0.09, 0.16, key, at=(x, y, z + 0.06), segs=10)


def cab(b, x0, x1, w, z0, h, key, glass='glass_term', front=-1):
    """A box cab from x0 to x1 (its front at x0 when front is -1), glazed at the front and the sides' tops."""
    b.box((x1 - x0, w, h), key, at=((x0 + x1) / 2, 0, z0), bevel=0.06)
    xf = x0 if front < 0 else x1
    b.box((0.05, w - 0.3, h * 0.42), glass, at=(xf + front * 0.02, 0, z0 + h * 0.5))
    for s in (-1, 1):
        b.box((x1 - x0 - 0.4, 0.05, h * 0.38), glass, at=((x0 + x1) / 2, s * (w / 2 + 0.02), z0 + h * 0.52))


def push_tug():
    """A towbarless pushback tug, 7.2 m: a low wide body, the nose-wheel cradle at +x (toward the plane), a cab at
    the -x end's left."""
    b = Build('PushTug')
    b.box((7.2, 3.0, 0.9), 'gse_yellow', at=(0, 0, 0.35), bevel=0.08)
    b.box((7.3, 3.1, 0.18), 'paint_black', at=(0, 0, 0.3))                          # (the bumper's rub strip)
    b.box((2.6, 1.6, 0.25), 'gse_grey', at=(2.4, 0, 1.25))                            # the cradle's deck, its arms
    for s in (-1, 1):
        b.box((2.8, 0.25, 0.55), 'gse_grey', at=(2.4, s * 0.95, 1.25))
    b.box((0.4, 1.6, 0.45), 'paint_black', at=(3.55, 0, 1.25))
    cab(b, -3.4, -1.6, 1.4, 1.25, 1.5, 'gse_yellow')
    b.box((1.9, 1.5, 0.08), 'paint_black', at=(-2.5, 0.0, 2.75))
    b.box((1.2, 1.2, 0.35), 'gse_grey', at=(-0.6, 0.6, 1.25))                         # (the engine's hood)
    beacon(b, -2.5, 0.0, 2.83)
    for x in (-2.2, 2.2):
        for s in (-1, 1):
            b.cyl(0.55, 0.55, 0.45, 'rubber', at=(x, s * 1.35, 0.55), segs=16, rot=RX(90))
    for s in (-1, 1):
        b.box((0.06, 0.4, 0.12), 'emit_warm', at=(-3.61, s * 1.1, 0.8))
    return b.done()


def belt_loader():
    """A belt loader, 8 m: a low chassis, the belt rising toward +x from 0.6 m to 3.2 m; the driver's seat beside."""
    b = Build('BeltLoader')
    b.box((6.6, 1.9, 0.55), 'gse_white', at=(-0.4, 0, 0.3), bevel=0.05)
    a = math.atan2(2.6, 7.2)
    L = math.hypot(2.6, 7.2)
    zb = lambda x: 1.8 + (x - 0.2) * math.tan(a)                                      # (the belt's underside at x)
    for s in (-1, 1):                                                                 # the belt's side beams, rails
        b.box((L, 0.12, 0.3), 'gse_yellow', at=(0.2, 0.3 + s * 0.55, 1.8), rot=RY(-math.degrees(a)))
        b.box((0.06, 0.06, 0.6), 'steel', at=(2.6, 0.3 + s * 0.55, zb(2.6) + 0.3))
        b.box((0.06, 0.06, 0.6), 'steel', at=(0.6, 0.3 + s * 0.55, zb(0.6) + 0.3))
        b.tube([(0.6, 0.3 + s * 0.55, zb(0.6) + 0.9), (3.6, 0.3 + s * 0.55, zb(3.6) + 0.9)], 0.03, 'steel', segs=5)
    b.box((L, 1.0, 0.1), 'belt_rubber', at=(0.2, 0.3, 1.85), rot=RY(-math.degrees(a)))
    for x in (-0.5, 2.0):                                                             # its legs (the lift)
        b.box((0.16, 1.0, zb(x) - 0.9), 'gse_grey', at=(x, 0.3, 0.85))
    b.box((0.7, 0.6, 0.45), 'paint_black', at=(-2.2, -0.6, 0.85))                     # the seat, the wheel
    b.box((0.12, 0.6, 0.7), 'paint_black', at=(-2.55, -0.6, 1.3))
    b.cyl(0.18, 0.18, 0.05, 'paint_black', at=(-1.7, -0.6, 1.45), segs=10, rot=RY(-30))
    for x in (-2.6, 1.6):
        for s in (-1, 1):
            b.cyl(0.33, 0.33, 0.25, 'rubber', at=(x, s * 0.95, 0.33), segs=14, rot=RX(90))
    beacon(b, -3.4, 0.6, 0.85)
    return b.done()


def catering_truck():
    """A catering hi-lift truck, 9.4 m: a cab at -x, the box on a scissor, its platform toward +x."""
    b = Build('CateringTruck')
    b.box((9.0, 2.2, 0.45), 'paint_black', at=(0, 0, 0.55))
    cab(b, -4.5, -2.6, 2.3, 0.9, 2.0, 'gse_white')
    b.box((6.6, 2.5, 2.6), 'bus_white', at=(0.95, 0, 2.2), bevel=0.06)                # the box
    b.box((6.6, 0.04, 0.35), 'paint_blue', at=(0.95, -1.27, 2.5))
    b.box((6.6, 0.04, 0.35), 'paint_blue', at=(0.95, 1.27, 2.5))
    b.box((0.05, 1.4, 2.0), 'paint_grey', at=(4.27, 0, 2.4))                           # its door, the platform, rails
    b.box((1.2, 2.4, 0.12), 'galv', at=(4.85, 0, 2.2))
    for s in (-1, 1):
        b.box((1.2, 0.05, 0.05), 'paint_yellow', at=(4.85, s * 1.18, 3.2))
        for x in (4.3, 5.4):
            b.box((0.05, 0.05, 1.0), 'paint_yellow', at=(x, s * 1.18, 2.3))
    for s in (-1, 1):                                                                 # the scissor
        b.box((5.0, 0.12, 0.14), 'gse_grey', at=(0.95, s * 0.9, 1.4), rot=RY(-8))
        b.box((5.0, 0.12, 0.14), 'gse_grey', at=(0.95, s * 0.9, 1.4), rot=RY(8))
    for x in (-3.4, 2.8):
        for s in (-1, 1):
            b.cyl(0.45, 0.45, 0.3, 'rubber', at=(x, s * 1.05, 0.45), segs=14, rot=RX(90))
    beacon(b, -3.5, 0, 2.9)
    return b.done()


def gpu():
    """A ground power unit, 3.2 m: an engine box on a trailer, the cable coiled on top, a drawbar toward -x."""
    b = Build('GPU')
    b.box((3.0, 1.6, 0.25), 'paint_black', at=(0, 0, 0.45))
    b.box((2.7, 1.5, 1.2), 'gse_yellow', at=(0.1, 0, 0.7), bevel=0.06)
    for k in range(6):
        b.box((0.08, 0.02, 0.7), 'gse_grey', at=(-0.6 + k * 0.2, -0.76, 0.9))
    b.cyl(0.45, 0.45, 0.15, 'belt_rubber', at=(0.6, 0, 1.9), segs=16)
    b.cyl(0.25, 0.25, 0.16, 'paint_black', at=(0.6, 0, 1.9), segs=12)
    b.box((1.0, 0.08, 0.08), 'steel', at=(-1.9, 0, 0.45))
    for x in (-0.9, 0.9):
        for s in (-1, 1):
            b.cyl(0.3, 0.3, 0.2, 'rubber', at=(x, s * 0.8, 0.3), segs=12, rot=RX(90))
    return b.done()


def uld_dolly():
    """A container dolly, 3.4 m, with an LD3 container (1.56 x 1.53 m, the base flaring to the contour)."""
    b = Build('ULDDolly')
    b.box((3.1, 1.9, 0.14), 'gse_grey', at=(0, 0, 0.45))
    for s in (-1, 1):
        b.box((3.1, 0.06, 0.25), 'paint_yellow', at=(0, s * 0.95, 0.59))
    b.box((0.9, 0.08, 0.08), 'steel', at=(-2.0, 0, 0.42))
    b.prism([(p[0], p[1]) for p in [(-0.78, 0.0), (0.78, 0.0), (0.78, 1.63), (-1.2, 1.63), (-1.2, 0.55), (-0.78, 0.0)]],
            1.53, 'uld_alu', axis='x', at=(0, 0.2, 0.6))
    for k in range(4):
        b.box((1.55, 0.02, 0.04), 'paint_grey', at=(0, -0.59, 0.85 + k * 0.38))
    b.box((1.3, 0.02, 0.9), 'canvas_red', at=(0, -0.6, 0.75))                        # (the door's curtain)
    for x in (-1.1, 1.1):
        for s in (-1, 1):
            b.cyl(0.22, 0.22, 0.14, 'rubber', at=(x, s * 0.8, 0.22), segs=12, rot=RX(90))
    return b.done()


def follow_me():
    """The follow-me car, 4.7 m: a yellow estate, a checked roof sign lettered FOLLOW ME both ways, a light bar."""
    b = Build('FollowMe')
    b.box((4.6, 1.85, 0.75), 'gse_yellow', at=(0, 0, 0.35), bevel=0.12)
    b.box((2.9, 1.7, 0.62), 'gse_yellow', at=(0.35, 0, 1.08), bevel=0.1)
    b.box((0.05, 1.5, 0.45), 'glass_dark', at=(-1.12, 0, 1.15), rot=RY(-25))
    for s in (-1, 1):
        b.box((2.6, 0.04, 0.42), 'glass_dark', at=(0.45, s * 0.86, 1.15))
    for x in (-1.45, 1.45):
        for s in (-1, 1):
            b.cyl(0.34, 0.34, 0.24, 'rubber', at=(x, s * 0.84, 0.34), segs=14, rot=RX(90))
    b.box((1.6, 0.3, 0.6), 'paint_white', at=(0.35, 0, 1.75))                         # the sign: checks, letters
    for k in range(8):
        for r in range(2):
            if (k + r) % 2 == 0:
                for s in (-1, 1):
                    b.box((0.2, 0.01, 0.12), 'check_black', at=(-0.35 + k * 0.2, s * 0.155, 2.21 + r * 0.12))
    for s in (-1, 1):
        flat_text(b, 'FOLLOW ME', 0.34, (0.35, s * 0.156, 1.95), 'check_black', width=1.45, face=s)
    b.box((1.2, 0.25, 0.1), 'emit_amber', at=(0.35, 0, 2.35))
    for s in (-1, 1):
        b.box((0.06, 0.35, 0.1), 'emit_warm', at=(-2.31, s * 0.62, 0.8))
    return b.done()


def fire_truck():
    """An airport crash tender, 12 m, three axles: a wide cab at -x with a big windscreen, a lime body with lockers,
    a roof turret and a bumper turret, light bars."""
    b = Build('FireTruck')
    b.box((11.8, 3.0, 0.6), 'paint_black', at=(0, 0, 0.7))
    b.box((2.6, 3.0, 2.3), 'arff_lime', at=(-4.6, 0, 1.2), bevel=0.15)               # the cab
    b.box((0.06, 2.6, 1.0), 'glass_term', at=(-5.92, 0, 2.2), rot=RY(-8))
    for s in (-1, 1):
        b.box((1.6, 0.05, 0.9), 'glass_term', at=(-4.6, s * 1.52, 2.2))
    b.box((8.8, 3.0, 2.6), 'arff_lime', at=(1.5, 0, 1.2), bevel=0.12)               # the body: lockers, a stripe
    for s in (-1, 1):
        for k in range(4):
            b.box((1.8, 0.04, 1.5), 'clad_silver', at=(-1.9 + k * 2.1, s * 1.51, 1.6))
        b.box((8.8, 0.05, 0.25), 'paint_red', at=(1.5, s * 1.52, 1.3))
        b.box((2.6, 0.05, 0.25), 'paint_red', at=(-4.6, s * 1.52, 1.3))
    b.cyl(0.35, 0.35, 0.45, 'clad_silver', at=(-3.2, 0, 3.5), segs=12)              # the roof turret
    b.cyl(0.12, 0.09, 2.2, 'clad_silver', at=(-3.2, 0, 3.85), segs=10, rot=RY(-80))
    b.cyl(0.1, 0.08, 1.0, 'clad_silver', at=(-6.0, 0, 0.9), segs=8, rot=RY(-80))      # the bumper turret
    b.box((1.6, 0.35, 0.14), 'emit_red', at=(-4.7, 0, 3.5))
    for s in (-1, 1):
        b.box((0.06, 0.35, 0.15), 'emit_warm', at=(-5.92, s * 1.1, 1.0))
        b.box((9.5, 0.06, 0.06), 'steel', at=(1.5, s * 1.3, 3.9))
    for x in (-4.3, 1.8, 3.9):
        for s in (-1, 1):
            b.cyl(0.62, 0.62, 0.5, 'rubber', at=(x, s * 1.28, 0.62), segs=16, rot=RX(90))
            b.cyl(0.32, 0.32, 0.52, 'paint_white', at=(x, s * 1.28, 0.62), segs=12, rot=RX(90))
    return b.done()


def flood_mast():
    """An apron floodlight mast, 25 m: a tapered pole on a plinth, a head frame of six lamps facing -y, down."""
    b = Build('FloodMast')
    b.cyl(0.9, 0.9, 0.6, 'concrete', at=(0, 0, 0), segs=12)
    b.cyl(0.42, 0.2, 24.0, 'galv', at=(0, 0, 0.6), segs=12)
    b.box((4.4, 0.3, 0.2), 'galv', at=(0, 0, 24.3))
    b.box((4.4, 0.3, 0.2), 'galv', at=(0, 0, 25.6))
    for k in range(3):
        for r in range(2):
            x = -1.5 + k * 1.5
            b.box((1.1, 0.45, 0.6), 'paint_grey', at=(x, -0.3, 24.55 + r * 0.7), rot=RX(-25))
            b.box((0.95, 0.04, 0.45), 'emit_warm', at=(x, -0.56, 24.6 + r * 0.7), rot=RX(-25))
    for k in range(12):
        b.box((0.4, 0.05, 0.05), 'steel', at=(0, 0.25, 2.0 + k * 1.8))               # the ladder's rungs
    return b.done()


def approach_bar():
    """An approach light barrette, 4 m: five lamps on a cross arm, a frangible post (scaled to height in the game:
    the post 1 m, the lamps at its top)."""
    b = Build('ApproachBar')
    b.box((0.5, 0.5, 0.15), 'concrete', at=(0, 0, 0))
    b.cyl(0.07, 0.07, 0.85, 'paint_white', at=(0, 0, 0.15), segs=8)
    b.box((4.2, 0.1, 0.1), 'galv', at=(0, 0, 0.95))
    for k in range(5):
        x = -1.6 + k * 0.8
        b.cyl(0.11, 0.11, 0.16, 'steel', at=(x, 0, 1.0), segs=10, rot=RX(90))
        b.cyl(0.1, 0.1, 0.02, 'emit_warm', at=(x, -0.09, 1.0), segs=10, rot=RX(90))
    return b.done()


def localizer():
    """The ILS localizer array, 28 m wide: 14 log-periodic antennas on a ground frame, facing -y; a shelter."""
    b = Build('Localizer')
    b.box((29.0, 1.0, 0.2), 'concrete', at=(0, 0, 0))
    b.box((28.6, 0.14, 0.14), 'galv', at=(0, 0, 2.1))
    b.box((28.6, 0.1, 0.1), 'galv', at=(0, 0, 0.5))
    for k in range(14):
        x = -13.0 + k * 2.0
        b.cyl(0.05, 0.05, 2.5, 'galv', at=(x, 0, 0.2), segs=6)
        for j in range(6):
            w = 1.5 - j * 0.2
            b.box((0.04, 0.04, w), 'alu', at=(x, -0.15 - j * 0.25, 2.25 - w / 2))
        b.box((0.06, 1.5, 0.06), 'alu', at=(x, -0.75, 2.25))
    b.box((3.2, 2.4, 2.6), 'paint_white', at=(0, 6.0, 0))
    b.box((3.4, 2.6, 0.15), 'paint_red', at=(0, 6.0, 2.6))
    b.box((0.9, 0.05, 2.0), 'paint_grey', at=(0.8, 4.78, 0))
    return b.done()


def glide_slope():
    """The ILS glide-slope mast, 15 m: a lattice of a pole, three antenna boxes facing -y; a shelter."""
    b = Build('GlideSlope')
    b.box((1.6, 1.6, 0.3), 'concrete', at=(0, 0, 0))
    b.cyl(0.25, 0.18, 15.0, 'paint_red', at=(0, 0, 0.3), segs=10)
    for k in range(7):
        b.cyl(0.26, 0.26, 1.0, 'paint_white', at=(0, 0, 1.3 + k * 2.0), segs=10, caps=False)
    for z in (4.0, 8.0, 12.0):
        b.box((1.6, 0.5, 0.9), 'paint_grey', at=(0, -0.45, z))
        b.box((1.5, 0.05, 0.8), 'plastic_white', at=(0, -0.72, z + 0.05))
    b.box((3.0, 2.4, 2.6), 'paint_white', at=(3.5, 1.5, 0))
    b.box((3.2, 2.6, 0.15), 'paint_red', at=(3.5, 1.5, 2.6))
    return b.done()


def radar():
    """The surveillance radar's tower, 18 m: a lattice of four legs and girts, a platform, the turning gear; the
    head (RadarHead) turns about z at (0, 0, 19.3)."""
    b = Build('Radar')
    b.box((7.0, 7.0, 0.3), 'concrete', at=(0, 0, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.tube([(sx * 2.8, sy * 2.8, 0.3), (sx * 1.6, sy * 1.6, 17.6)], 0.12, 'galv', segs=6)
    for k in range(6):
        z = 2.5 + k * 2.6
        r = 2.8 - (z - 0.3) * (1.2 / 17.3)
        for (a, c) in (((-r, -r), (r, -r)), ((r, -r), (r, r)), ((r, r), (-r, r)), ((-r, r), (-r, -r))):
            b.tube([(a[0], a[1], z), (c[0], c[1], z)], 0.06, 'galv', segs=5)
    b.box((4.4, 4.4, 0.3), 'galv', at=(0, 0, 17.6))
    for s in (-1, 1):
        b.box((4.4, 0.05, 1.0), 'steel', at=(0, s * 2.2, 17.9))
        b.box((0.05, 4.4, 1.0), 'steel', at=(s * 2.2, 0, 17.9))
    b.box((2.6, 2.0, 1.2), 'paint_white', at=(0, 0, 17.9))
    b.cyl(0.4, 0.4, 0.3, 'paint_grey', at=(0, 0, 19.0), segs=12)
    b.box((3.4, 3.0, 2.6), 'paint_white', at=(4.0, 3.0, 0.3))
    return b.done()


def radar_head():
    """The radar's antenna: a curved reflector 6.5 m wide on a boom, the feed horn before it; turns about z."""
    b = Build('RadarHead')
    b.cyl(0.35, 0.35, 0.5, 'paint_grey', at=(0, 0, 0), segs=12)
    n, m = 12, 5
    vs = []
    for i in range(n + 1):
        row = []
        for j in range(m + 1):
            u = -3.25 + 6.5 * i / n
            w = 0.4 + 2.2 * j / m
            y = 0.45 + 0.05 * u * u + 0.18 * (w - 1.2) ** 2
            row.append(b.bm.verts.new((u, y, w)))
        vs.append(row)
    mi = b._mi('paint_white')
    for i in range(n):
        for j in range(m):
            f = b.bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1])); f.material_index = mi; f.smooth = True
    b.box((0.2, 1.8, 0.2), 'galv', at=(0, -0.4, 0.45))
    b.box((0.5, 0.4, 0.5), 'paint_grey', at=(0, -1.3, 0.55))
    for s in (-1, 1):
        b.tube([(0, -1.3, 0.9), (s * 2.5, 0.65, 2.0)], 0.04, 'galv', segs=5)
    return b.done()


def hold_sign():
    """A runway holding-position sign, 2.6 x 0.9 m: white lettering on red (the runway's ends), both faces."""
    b = Build('HoldSign')
    for x in (-1.0, 1.0):
        b.cyl(0.04, 0.04, 0.35, 'steel', at=(x, 0, 0), segs=6)
    b.box((2.6, 0.3, 0.9), 'paint_black', at=(0, 0, 0.35), bevel=0.02)
    for s in (-1, 1):
        b.box((2.5, 0.02, 0.8), 'paint_red', at=(0, s * 0.15, 0.4))
        flat_text(b, '18-36', 0.62, (0, s * 0.162, 0.8), 'paint_white', width=1.9, face=s)
    return b.done()


def blast_fence():
    """A jet blast fence, 20 m: angled louvres on a steel frame, 4 m high, deflecting up toward +y."""
    b = Build('BlastFence')
    b.box((20.4, 2.6, 0.3), 'concrete', at=(0, 0.6, 0))
    for k in range(6):
        x = -10.0 + k * 4.0
        b.box((0.25, 0.25, 4.0), 'galv', at=(x, 1.4, 0.3))
        b.tube([(x, 1.3, 3.9), (x, -0.4, 0.32)], 0.1, 'galv', segs=6)
    for r in range(7):
        b.box((20.2, 0.9, 0.06), 'galv', at=(0, 0.95 - r * 0.0, 0.6 + r * 0.55), rot=RX(-38))
    return b.done()


def apron_bus():
    """An apron bus, 13.5 m, 3 m wide: low floor, glazed all round, three wide doors on each side; white, a blue
    band."""
    b = Build('ApronBus')
    b.box((13.5, 3.0, 2.6), 'bus_white', at=(0, 0, 0.3), bevel=0.15)
    b.box((13.5, 3.02, 0.35), 'paint_blue', at=(0, 0, 0.55))
    for s in (-1, 1):
        b.box((12.6, 0.04, 1.25), 'glass_term', at=(0, s * 1.51, 1.3))
        for x in (-4.5, 0.0, 4.5):
            b.box((1.8, 0.05, 2.1), 'glass_dark', at=(x, s * 1.52, 0.4))
            b.box((0.06, 0.06, 2.1), 'clad_silver', at=(x, s * 1.54, 0.4))
    for x in (-6.76, 6.76):
        b.box((0.04, 2.6, 1.3), 'glass_term', at=(x, 0, 1.25))
    b.box((10.0, 2.0, 0.3), 'paint_grey', at=(0, 0, 2.9))
    for x in (-5.0, 5.0):
        for s in (-1, 1):
            b.cyl(0.48, 0.48, 0.3, 'rubber', at=(x, s * 1.3, 0.48), segs=14, rot=RX(90))
    for s in (-1, 1):
        b.box((0.06, 0.3, 0.15), 'emit_warm', at=(-6.77, s * 1.1, 0.75))
    return b.done()


def cone():
    b = Build('Cone')
    b.box((0.42, 0.42, 0.04), 'plastic_black', at=(0, 0, 0))
    b.cyl(0.16, 0.035, 0.72, 'plastic_orange', at=(0, 0, 0.04), segs=10)
    b.cyl(0.115, 0.085, 0.14, 'reflect', at=(0, 0, 0.3), segs=10, caps=False)
    return b.done()


def thresh_light(name, key):
    b = Build(name)
    b.cyl(0.12, 0.12, 0.05, 'concrete', at=(0, 0, 0), segs=10)
    b.cyl(0.04, 0.04, 0.28, 'paint_yellow', at=(0, 0, 0.05), segs=8)
    b.cyl(0.11, 0.1, 0.12, 'steel', at=(0, 0, 0.33), segs=10)
    b.cyl(0.1, 0.08, 0.06, key, at=(0, 0, 0.45), segs=10)
    return b.done()


def inset_light():
    b = Build('InsetLight')
    b.cyl(0.2, 0.18, 0.04, 'steel', at=(0, 0, 0), segs=12)
    b.box((0.16, 0.06, 0.03), 'emit_green', at=(0, -0.05, 0.02))
    b.box((0.16, 0.06, 0.03), 'emit_green', at=(0, 0.05, 0.02))
    return b.done()


def car_park_sign():
    """A landside direction totem, 4.5 m."""
    b = Build('Totem')
    b.box((1.4, 0.4, 0.3), 'concrete', at=(0, 0, 0))
    b.box((1.2, 0.3, 4.2), 'paint_blue', at=(0, 0, 0.3), bevel=0.05)
    for s in (-1, 1):
        for k, t in enumerate(('P', 'BUS', 'TAXI')):
            b.box((0.95, 0.02, 0.8), 'paint_white', at=(0, s * 0.155, 3.2 - k * 1.05))
            flat_text(b, t, 0.55, (0, s * 0.166, 3.6 - k * 1.05), 'paint_blue', width=0.85, face=s)
    return b.done()


# ================================================================ airport_big.glb, v36
def fire_station():
    """The airport fire station, 44 x 22 m: four drive-through bays with doors toward -y (the airside), a
    two-storey office wing at +x, the watch room's glazed box on top."""
    b = Build('FireStation')
    b.box((46.0, 24.0, 0.3), 'concrete', at=(0, 0, 0))
    b.box((30.0, 20.0, 8.0), 'tower_conc', at=(-6.0, 0, 0.3))
    for k in range(4):
        x = -17.0 + k * 7.4
        b.box((5.6, 0.25, 5.6), 'clad_silver', at=(x, -10.05, 0.3))
        for r in range(8):
            b.box((5.4, 0.3, 0.06), 'paint_grey', at=(x, -10.08, 0.8 + r * 0.65))
        b.box((5.4, 0.04, 0.8), 'glass_term', at=(x, -10.2, 3.6))
        b.box((0.5, 0.4, 5.9), 'paint_red', at=(x - 3.05, -10.0, 0.3))
    b.box((30.0, 0.4, 1.2), 'paint_red', at=(-6.0, -10.1, 6.6))
    b.box((14.0, 20.0, 7.0), 'roof_white', at=(16.0, 0, 0.3))
    for z in (1.6, 4.8):
        b.box((12.0, 0.06, 1.4), 'glass_term', at=(16.0, -10.03, z))
    b.box((8.0, 8.0, 4.0), 'glass_term', at=(16.0, -2.0, 7.3))
    b.box((8.6, 8.6, 0.4), 'roof_white', at=(16.0, -2.0, 11.3))
    for x in (12.0, 20.0):
        b.box((0.25, 8.0, 4.0), 'clad_silver', at=(x, -2.0, 7.3))
    b.cyl(0.08, 0.08, 6.0, 'steel', at=(18.0, 0.0, 11.7), segs=6)
    b.box((30.0, 20.4, 0.4), 'roof_white', at=(-6.0, 0, 8.3))
    b.box((3.0, 3.0, 12.0), 'tower_conc', at=(-22.5, 8.0, 0.3))                      # the hose-drying tower
    return b.done()


def cargo_shed():
    """The cargo terminal, 60 x 36 m, 12 m high: dock doors on the airside (-y), truck docks on the landside (+y),
    a canopy, a sign band."""
    b = Build('CargoShed')
    L, D, H = 60.0, 36.0, 12.0
    b.box((L + 2, D + 8, 0.3), 'concrete', at=(0, 0, 0))
    b.box((L, D, H), 'hangar_clad', at=(0, 0, 0.3))
    for k in range(13):
        b.box((0.25, D + 0.1, H - 0.2), 'clad_silver', at=(-L / 2 + k * L / 12, 0, 0.3))
    b.box((L, D, 0.5), 'roof_white', at=(0, 0, H + 0.3))
    for k in range(6):
        x = -25.0 + k * 10.0
        b.box((6.0, 0.2, 5.0), 'paint_grey', at=(x, -D / 2 - 0.05, 0.3))
        for r in range(7):
            b.box((5.8, 0.25, 0.06), 'galv', at=(x, -D / 2 - 0.1, 0.8 + r * 0.6))
    b.box((L, 4.0, 0.35), 'roof_white', at=(0, -D / 2 - 2.0, 6.0))
    for k in range(8):
        x = -26.0 + k * 7.4
        b.box((3.2, 0.2, 3.4), 'paint_grey', at=(x, D / 2 + 0.05, 1.3))
        b.box((3.6, 1.0, 1.3), 'rubber', at=(x, D / 2 + 0.5, 0.3))
    b.box((40.0, 0.3, 1.8), 'paint_red', at=(0, -D / 2 - 0.1, H - 2.5))
    b.box((8.0, 6.0, 3.0), 'roof_white', at=(L / 2 - 6.0, 0, H + 0.8))
    return b.done()


SMALL2 = [push_tug, belt_loader, catering_truck, gpu, uld_dolly, follow_me, fire_truck, flood_mast, approach_bar,
          localizer, glide_slope, radar, radar_head, hold_sign, blast_fence, apron_bus, cone,
          lambda: thresh_light('ThreshLight', 'emit_green'), lambda: thresh_light('EndLight', 'emit_red'), inset_light,
          car_park_sign]


SMALL = [edge_light, lambda: edge_light('TaxiLight', 'emit_blue'), papi, windsock, taxi_sign, gate_house,
         bag_tug, bag_cart, fuel_truck, stairs_truck]
BIG = [terminal, tower, hangar, fuel_farm, fire_station, cargo_shed]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    only = A[A.index('--only') + 1] if '--only' in A else None
    for name, fns in (('Airport', SMALL), ('AirportBig', BIG), ('AirportGse', SMALL2)):
        if only and only != name:
            continue
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob)
        obs = [fn() for fn in fns]
        for ob in obs:
            co = [v.co.z for v in ob.data.vertices]
            assert min(co) > -0.006, (ob.name, 'below the ground', min(co))
        out = os.path.abspath(os.path.join(OUT, {'Airport': 'airport.glb', 'AirportBig': 'airport_big.glb', 'AirportGse': 'airport_gse.glb'}[name]))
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

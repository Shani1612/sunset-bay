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
  PushTug, BagTug, BagCart, ULDDolly, GPU, BeltLoader, CateringTruck (+ CateringBox, CateringScissor: lifted by
               the game), FuelTruck, StairsTruck, FollowMe, FireTruck, ApronBus, Cone: the apron's vehicles (v37: after
               real ones' proportions), each along x, the tug's cradle, the belt's top, the catering and stairs
               platforms toward +x; their wheels not in the mesh but in the extras ('wheels': [[x, y, r], ...]):
  GseWheel     the one wheel (r 0.5 m, about its axle along y at the origin), drawn and turned there by the game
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
        # (v39: the bridge itself, its tunnels and cab, are models of their own (BridgeOuter, BridgeInner,
        # BridgeCab), moved by the game: out to the door once a plane stops, back before it is pushed)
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


def hangar(name='Hangar', open_=False):
    b = Build(name)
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
    if not open_:
        b.box((L - 1.0, 0.2, H - 0.3), 'dark_inside', at=(0, -D / 2 + 3.0, 0.3))
        b.box((L - 1.0, D - 4.0, 0.05), 'floor_grey', at=(0, 1.0, 0.31))
    else:
        hangar_inside(b, L, D, H)
    for x, y in ((-18.5, -D / 2 + 0.3), (-6.5, -D / 2 - 0.3), (6.5, -D / 2 - 0.3), (18.5, -D / 2 + 0.3)):
        if abs(x) < 10:
            x = x * 1.9 if not open_ else math.copysign(19.0, x)       # (open: all four leaves stacked at the ends)
        b.box((12.0, 0.25, H - 0.3), 'hangar_clad', at=(x, y, 0.3))
        for k in range(5):
            b.box((12.0, 0.3, 0.12), 'clad_silver', at=(x, y, 1.5 + k * 2.2))
    b.box((L, 0.5, 0.8), 'paint_blue', at=(0, -D / 2 + 0.2, H - 0.5))
    b.box((4.0, 0.12, 2.6), 'paint_grey', at=(L / 2 - 4, D / 2 + 0.05, 0.3))           # a back door
    return b.done()


def hangar_inside(b, L, D, H):
    """(v39) The maintenance hangar's inside, open to the apron: an epoxy floor with its yellow lines and a parking
    T, the back wall's lining, lamp rows under the vault, tool chests and a workbench, parts racks, an engine on its
    stand, a scaffold tower and a mobile step (the jet parked inside is the game's)."""
    b.box((L - 1.0, D - 1.0, 0.05), 'floor_epoxy', at=(0, 0, 0.31))
    for x in (-10.5, 10.5):
        b.box((0.15, D - 6.0, 0.012), 'paint_yellow', at=(x, 1.5, 0.36))
    b.box((0.25, 26.0, 0.012), 'paint_yellow', at=(0, -4.0, 0.36))
    b.box((4.0, 0.25, 0.012), 'paint_yellow', at=(0, 9.0, 0.36))
    for x in (-L / 2 + 0.45, L / 2 - 0.45):
        b.box((0.1, D - 1.0, 3.0), 'paint_grey', at=(x, 0, 0.3))
    b.box((L - 1.0, 0.1, 3.0), 'paint_grey', at=(0, D / 2 - 0.45, 0.3))
    for x in (-15.0, -5.0, 5.0, 15.0):                                                # the lamp rows
        for y in (-12.0, -2.0, 8.0, 16.0):
            b.box((1.4, 0.5, 0.12), 'emit_warm', at=(x, y, H + 2.6 + 1.5 * math.cos(x / 25 * math.pi / 2)))
            b.box((1.5, 0.6, 0.08), 'galv', at=(x, y, H + 2.72 + 1.5 * math.cos(x / 25 * math.pi / 2)))
    for k in range(5):                                                                # tool chests along the back
        x = -20.0 + k * 1.6
        b.box((1.4, 0.7, 1.05), 'paint_red', at=(x, D / 2 - 1.0, 0.33), bevel=0.03)
        for z in (0.55, 0.75, 0.95, 1.15):
            b.box((1.3, 0.02, 0.03), 'steel', at=(x, D / 2 - 1.36, 0.33 + z - 0.3))
    b.box((3.0, 0.9, 0.08), 'wood_bench', at=(-10.0, D / 2 - 1.0, 1.25))                  # the workbench, a vice
    for s in (-1, 1):
        b.box((0.08, 0.8, 0.92), 'galv', at=(-10.0 + s * 1.4, D / 2 - 1.0, 0.33))
    b.box((0.2, 0.15, 0.18), 'paint_blue', at=(-11.0, D / 2 - 1.2, 1.33))
    for x in (8.0, 12.0, 16.0, 20.0):                                                 # the parts racks
        for z in (0.35, 1.35, 2.35, 3.2):
            b.box((3.6, 1.0, 0.05), 'galv', at=(x, D / 2 - 1.2, z))
        for s in (-1, 1):
            b.box((0.06, 1.0, 3.3), 'paint_blue', at=(x + s * 1.8, D / 2 - 1.2, 0.3))
        for z in (0.4, 1.4, 2.4):
            b.box((1.0, 0.8, 0.6), 'cardboard', at=(x - 1.0, D / 2 - 1.2, z))
            b.box((0.8, 0.7, 0.45), 'cardboard', at=(x + 0.9, D / 2 - 1.2, z))
    # an engine on its transport stand (a turbofan, its fan seen)
    ex, ey = 16.0, 6.0
    b.box((3.0, 1.6, 0.12), 'paint_yellow', at=(ex, ey, 0.55))
    for s in (-1, 1):
        for t in (-1, 1):
            b.cyl(0.12, 0.12, 0.1, 'rubber', at=(ex + s * 1.3, ey + t * 0.7, 0.33), segs=10)
        b.box((0.12, 0.12, 0.7), 'paint_yellow', at=(ex + s * 0.9, ey, 0.67))
    b.cyl(0.62, 0.55, 2.6, 'clad_silver', at=(ex - 1.3, ey, 1.75), segs=20, rot=RY(90))
    b.cyl(0.6, 0.6, 0.05, 'paint_black', at=(ex - 1.32, ey, 1.75), segs=20, rot=RY(90))
    b.cyl(0.15, 0.05, 0.3, 'steel', at=(ex - 1.35, ey, 1.75), segs=10, rot=RY(-90))
    # a scaffold tower (by the jet's tail engine) and a mobile step (by its door)
    sx, sy = -3.8, 8.0
    for s in (-1, 1):
        for t in (-1, 1):
            b.cyl(0.04, 0.04, 3.2, 'galv', at=(sx + s * 0.9, sy + t * 1.4, 0.33), segs=6)
            b.cyl(0.09, 0.09, 0.08, 'rubber', at=(sx + s * 0.9, sy + t * 1.4, 0.33), segs=8)
    b.box((2.0, 3.0, 0.08), 'tread_plate', at=(sx, sy, 2.6))
    for z in (1.2, 3.5):
        b.box((2.0, 0.05, 0.05), 'paint_yellow', at=(sx, sy - 1.45, z))
        b.box((2.0, 0.05, 0.05), 'paint_yellow', at=(sx, sy + 1.45, z))
    b.box((0.05, 3.0, 0.05), 'paint_yellow', at=(sx - 0.95, sy, 3.5))
    for k in range(6):
        b.box((0.6, 0.25, 0.04), 'galv', at=(sx + 1.3, sy - 1.0 + k * 0.4, 0.75 + k * 0.38))
    b.box((1.2, 2.0, 0.06), 'paint_yellow', at=(9.0, -6.5, 1.1))
    for k in range(4):
        b.box((1.0, 0.3, 0.05), 'tread_plate', at=(9.0, -7.9 + k * 0.32, 0.38 + k * 0.24))
    for s in (-1, 1):
        b.tube([(9.0 + s * 0.6, -8.1, 1.3), (9.0 + s * 0.6, -6.9, 2.1)], 0.025, 'paint_yellow', segs=5)
        b.cyl(0.03, 0.03, 0.8, 'galv', at=(9.0 + s * 0.55, -6.5, 0.33), segs=6)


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


BEACONS = []            # (the vehicle being made: its beacons' lenses (x, y, z of the middle, amber 0 / red 1))


def beacon(b, x, y, z, key='emit_amber'):
    BEACONS.append([round(x, 3), round(y, 3), round(z + 0.14, 3), 1 if key == 'emit_red' else 0])
    b.cyl(0.13, 0.13, 0.06, 'paint_black', at=(x, y, z), segs=10)
    b.cyl(0.11, 0.09, 0.16, key, at=(x, y, z + 0.06), segs=10)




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


# ================================================================ the apron's vehicles (v37)
# Proportions after real ground equipment (towbarless tugs ~8 m, belt loaders 7.5-8 m x 2.1 m, hi-lift catering
# trucks with a 2.44 m insulated body on a scissor, 6x6 crash tenders 11-11.5 m x 3 m, wide low-floor apron buses);
# shapes and liveries our own. Each is modelled along x; its wheels are not in the mesh: their places are in the
# extras ('wheels': [[x, y, r], ...], the axle along y), the game draws the one wheel (GseWheel, r 0.5, scaled by r / 0.5)
# there and turns it as the vehicle goes. 'reach': the +x end's working point (the belt's top, the platform's edge).
import json

K.SPEC.update({
    'gse_hazard': ('#e7b21c', 0.45, 0.0, 'hazard'), 'gse_check': ('#e8bb1c', 0.45, 0.0, 'checker'),
    'rim_grey': ('#a4a9ae', 0.4, 0.3, 'paint'), 'shutter': ('#b9bec3', 0.38, 0.6, 'galv'),
    'cab_white': ('#ecebe6', 0.35, 0.0, 'paint'), 'paint_orange2': ('#e8641a', 0.4, 0.0, 'paint'),
})
WR = 0.5                                         # (the wheel model's radius)
# (v39) the vehicles' paints worn: grime toward the bottom, rain streaks, chipped edges (propkit's 'worn'); tread
# plate for steps and decks; red and white chevrons on the back ends
for _k in ('gse_yellow', 'gse_white', 'gse_grey', 'paint_yellow', 'paint_red', 'bus_white', 'tank_white', 'cab_white',
           'arff_lime', 'paint_orange2', 'paint_blue'):
    K.SPEC[_k + '_w'] = K.SPEC[_k][:3] + ('worn',)
K.SPEC.update({'tread_plate': ('#9aa0a5', 0.42, 0.7, 'diamond'), 'chevron_red': ('#c8281f', 0.4, 0.0, 'chevron'),
               'reflect_amber': ('#ffa31a', 0.3, 0.0, 'plain'), 'ext_red': ('#c21f1a', 0.35, 0.0, 'paint'),
               'decal_white': ('#f2f2ee', 0.5, 0.0, 'plain'), 'decal_black': ('#17181a', 0.5, 0.0, 'plain')})


class Veh:
    """A vehicle being made: its mesh, and its wheels' places (taken out of the mesh)."""
    def __init__(self, name):
        self.b = Build(name); self.wheels = []; self.extra = {}
        BEACONS.clear()

    def wheel(self, x, y, r):
        self.wheels.append([round(x, 3), round(y, 3), round(r, 3)])

    def done(self):
        ob = self.b.done()
        ob['wheels'] = json.dumps(self.wheels)
        if BEACONS:
            ob['beacons'] = json.dumps(BEACONS)
            BEACONS.clear()
        for k, v in self.extra.items():
            ob[k] = v
        return ob


def arch_prof(x0, x1, z0, wheels, top, gap=0.06, n=10):
    """A side outline (x, z): the bottom at z0 from x0 to x1, cut round each wheel (x, r) by an arch of r + gap about
    its axle; then the polyline top (from x1 back to x0)."""
    pts = [(x0, z0)]
    for xw, r in sorted(wheels):
        R = r + gap
        al = math.asin(max(-1.0, min(1.0, (z0 - r) / R)))
        for k in range(n + 1):
            t = (math.pi - al) - (math.pi - 2 * al) * k / n
            pts.append((xw + R * math.cos(t), r + R * math.sin(t)))
    pts.append((x1, z0))
    return pts + list(top)


def slabs(b, key, x0, x1, z0, top, W, ws, wheels):
    """A body W wide from x0 to x1, its bottom at z0, its top the polyline `top`: its sides (ws deep, where the
    wheels are) cut round the wheels by arches, the middle between them whole."""
    b.prism(arch_prof(x0, x1, z0, [], top), W - 2 * ws, key, axis='y', at=(0, 0, 0))
    for s in (-1, 1):
        b.prism(arch_prof(x0, x1, z0, wheels, top), ws, key, axis='y', at=(0, s * (W / 2 - ws / 2), 0))


def fender(b, key, xw, r, y, w, R=None, th=0.05, a0=8, a1=172, n=10):
    """A mudguard over the wheel at (xw, y) (axle height r): a band round it, R out, from a0 to a1 degrees."""
    R = R or r + 0.09
    out = [(xw + R * math.cos(math.radians(a0 + (a1 - a0) * k / n)), r + R * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
           for k in range(n + 1)]
    inn = [(xw + (R - th) * (x - xw) / R, r + (R - th) * (z - r) / R) for x, z in out[::-1]]
    b.prism(out + inn, w, key, axis='y', at=(0, y, 0))


def lamp(b, x, y, z, key, w=0.3, h=0.14, face=-1):
    """A lamp on an end face (at x; face -1: the -x end)."""
    b.box((0.03, w, h), key, at=(x + face * 0.012, y, z))


def mirror(b, x, y, z, s):
    b.tube([(x, s * (abs(y) - 0.05), z), (x - 0.05, s * (abs(y) + 0.22), z + 0.05)], 0.02, 'paint_black', segs=5)
    b.box((0.06, 0.16, 0.32), 'paint_black', at=(x - 0.06, s * (abs(y) + 0.26), z - 0.12), bevel=0.02)


def truck_cab(b, key, x0, x1, W, z0, zt, wheel, front=-1, slope=0.12):
    """A flat-fronted cab over its axle, from x0 to x1 (its face at the front end), z0 up to zt: arches round the
    wheel (x, r); a deep windscreen, door windows, a grille, headlamps, a bumper, mirrors."""
    xf, xb = (x0, x1) if front < 0 else (x1, x0)
    top = [(x1, zt), (x0 + slope, zt), (x0, zt - 0.18)] if front < 0 else [(x1, zt - 0.18), (x1 - slope, zt), (x0, zt)]
    slabs(b, key, x0, x1, z0, top, W, 0.42, [wheel])
    zw = zt - 0.25
    hz = (zt - z0) * 0.36
    b.box((0.03, W - 0.3, hz), 'glass_term', at=(xf + front * 0.012, 0, zw - hz))                 # the windscreen
    for s in (-1, 1):
        b.box((abs(x1 - x0) * 0.42, 0.03, hz * 0.85), 'glass_term', at=(xf - front * abs(x1 - x0) * 0.3, s * (W / 2 + 0.012), zw - hz * 0.95))
        mirror(b, xf - front * 0.1, s * W / 2, zw - 0.1, s)
        lamp(b, xf, s * (W / 2 - 0.3), z0 + 0.42, 'emit_warm', face=front)
    b.box((0.03, W * 0.55, 0.38), 'gse_grey', at=(xf + front * 0.012, 0, z0 + 0.32))              # the grille
    b.box((0.2, W + 0.04, 0.3), 'paint_black', at=(xf + front * 0.09, 0, max(0.32, z0 - 0.08)), bevel=0.03)


# ---------------------------------------------------------------- (v39) the vehicles' small things
def fleet(b, txt, x, yside, z, size=0.2, key='decal_black', width=None, sides=(-1, 1)):
    """The fleet number on the sides (made up: the airport's own ground handling)."""
    for s in sides:
        flat_text(b, txt, size, (x, s * (yside + 0.013), z), key, width=width, face=s)


def chevrons(b, x, y, w, z0, h, face):
    """A red and white chevron panel on an end face (at x; face -1: the -x end)."""
    b.box((0.02, w, h), 'chevron_red', at=(x + face * 0.012, y, z0))


def step(b, x, y, z, w=0.42, d=0.22):
    """A tread-plate step hung off a side (y: its middle), its two hangers."""
    b.box((w, d, 0.035), 'tread_plate', at=(x, y, z))
    for dx in (-w / 2 + 0.02, w / 2 - 0.02):
        b.box((0.02, d, 0.16), 'paint_black', at=(x + dx, y, z + 0.035))


def handle(b, x, y, z0, z1):
    """A grab handle standing off a side."""
    b.tube([(x, y, z0), (x, y, z1)], 0.017, 'steel', segs=6)
    for z in (z0, z1):
        b.box((0.03, 0.05, 0.03), 'steel', at=(x, y - math.copysign(0.03, y), z - 0.015))


def exhaust(b, x, y, z0, z1):
    """An upright exhaust stack, its rain cap."""
    b.cyl(0.055, 0.055, z1 - z0, 'steel', at=(x, y, z0), segs=10)
    b.cyl(0.07, 0.065, 0.07, 'paint_black', at=(x, y, z1 - 0.07), segs=10)
    b.box((0.12, 0.012, 0.05), 'paint_black', at=(x + 0.04, y, z1), rot=RY(-25))


def extinguisher(b, x, y, z):
    """A fire extinguisher in its bracket."""
    b.cyl(0.075, 0.075, 0.4, 'ext_red', at=(x, y, z), segs=10)
    b.cyl(0.03, 0.03, 0.07, 'paint_black', at=(x, y, z + 0.4), segs=6)
    b.tube([(x, y, z + 0.47), (x + 0.1, y, z + 0.44)], 0.012, 'paint_black', segs=4)
    for zz in (z + 0.1, z + 0.3):
        b.cyl(0.082, 0.082, 0.025, 'paint_black', at=(x, y, zz), segs=10)


def chocks(b, x, y, z):
    """Two wheel chocks hung on a side."""
    for dx in (-0.13, 0.13):
        b.prism([(x + dx - 0.11, z), (x + dx + 0.11, z), (x + dx + 0.11, z + 0.03), (x + dx - 0.06, z + 0.16), (x + dx - 0.11, z + 0.16)],
                0.16, 'paint_yellow_w', axis='y', at=(0, y, 0))
    b.box((0.4, 0.03, 0.03), 'steel', at=(x, y, z + 0.17))


def wipers(b, x, W, z, face):
    """Two wipers parked at the windscreen's foot (at x; face -1: a -x windscreen)."""
    for yy in (-W * 0.22, W * 0.2):
        b.box((0.02, 0.55, 0.02), 'paint_black', at=(x + face * 0.03, yy, z), rot=RX(12))


def reflectors(b, xs, y, z):
    """Amber side reflectors."""
    for x in xs:
        for s in (-1, 1):
            b.box((0.1, 0.012, 0.05), 'reflect_amber', at=(x, s * (y + 0.007), z))


def plate(b, x, y, z, face):
    """A number plate on an end face (blank yellow: the airside registration is on the sides)."""
    b.box((0.012, 0.5, 0.12), 'decal_white', at=(x + face * 0.012, y, z))
    b.box((0.014, 0.46, 0.012), 'decal_black', at=(x + face * 0.013, y, z + 0.054))


def hazmat(b, x, yside, z):
    """The fuel's orange hazard plate (30 over 1863: a made-up airport's jet fuel as the rules number it) both sides."""
    for s in (-1, 1):
        y = s * (yside + 0.012)
        b.box((0.42, 0.012, 0.32), 'paint_orange2_w', at=(x, y, z))
        b.box((0.4, 0.014, 0.012), 'decal_black', at=(x, y, z + 0.154))
        flat_text(b, '30', 0.1, (x, s * (yside + 0.02), z + 0.24), 'decal_black', face=s)
        flat_text(b, '1863', 0.1, (x, s * (yside + 0.02), z + 0.08), 'decal_black', face=s)


# ---------------------------------------------------------------- the wheel (each vehicle's, drawn by the game)
def gse_wheel():
    """The one wheel, r 0.5 m, 0.36 m wide, about its axle along y at the origin: a treaded tyre, a dished rim with
    four holes and a hub on both faces (it is drawn either way round). About 600 triangles: many are drawn."""
    b = Build('GseWheel')
    r, hw = WR, 0.18
    prof = [(r * 0.6, -hw + 0.012), (r * 0.88, -hw), (r, -hw + 0.06), (r, hw - 0.06), (r * 0.88, hw), (r * 0.6, hw - 0.012)]
    b.lathe(prof, 'rubber', segs=20, rot=RX(90))
    for k in range(16):                                                               # the tread's blocks
        a = 2 * math.pi * (k + 0.5) / 16
        b.box((0.085, 2 * hw * 0.8, 0.013), 'rubber', at=(math.cos(a) * (r - 0.006), 0, math.sin(a) * (r - 0.006)),
              rot=RY(90 - math.degrees(a)))
    for s in (-1, 1):
        rim = [(r * 0.6, s * (hw - 0.012)), (r * 0.5, s * (hw - 0.06)), (r * 0.26, s * (hw - 0.06)), (r * 0.18, s * (hw - 0.02)),
               (0, s * (hw - 0.01))]
        b.lathe(rim, 'rim_grey', segs=14, rot=RX(90))
        for k in range(4):                                                             # (its holes: the turning seen)
            a = 2 * math.pi * k / 4 + (math.pi / 4 if s > 0 else 0)
            b.box((0.075, 0.012, 0.06), 'paint_black', at=(math.cos(a) * r * 0.38, -s * (hw - 0.064), math.sin(a) * r * 0.38 - 0.03))
    ob = b.done()
    ob['axle'] = 1
    return ob


# ---------------------------------------------------------------- (v39) the jet bridges' moving parts
# Each along its own +x (from the terminal's rotunda toward the plane), its origin on the ground: the outer tunnel
# from the rotunda (its origin at the rotunda's middle), the inner one back from the joint by the cab (its origin
# there; it slides inside the outer), the cab (its origin at its middle; +x: its face, toward the plane's door).
def bridge_outer():
    b = Build('BridgeOuter')
    b.box((9.4, 2.8, 2.9), 'bridge_grey', at=(6.5, 0, 2.75))
    for x in (2.2, 4.6, 7.0, 9.4, 11.1):
        b.box((0.16, 3.0, 3.1), 'clad_silver', at=(x, 0, 2.65))
    for s in (-1, 1):
        b.box((8.8, 0.03, 0.85), 'glass_term', at=(6.6, s * 1.41, 4.1))
    b.box((9.0, 0.7, 0.18), 'galv', at=(6.5, 0, 5.65))                                   # (the cable tray on top)
    return b.done()


def bridge_inner():
    b = Build('BridgeInner')
    b.box((9.0, 2.5, 2.6), 'bridge_grey', at=(-4.5, 0, 2.9))
    for x in (-8.6, -5.8, -3.0, -0.2):
        b.box((0.12, 2.6, 2.7), 'clad_silver', at=(x, 0, 2.85))
    for s in (-1, 1):
        b.box((8.4, 0.03, 0.8), 'glass_term', at=(-4.4, s * 1.26, 4.1))
    # the drive unit under the joint: two columns, the beam, the bogie, its wheels
    for s in (-1, 1):
        b.cyl(0.16, 0.16, 2.95, 'steel', at=(-0.9, s * 0.7, 0.0), segs=10)
        b.cyl(0.24, 0.24, 1.4, 'gse_grey', at=(-0.9, s * 0.7, 1.5), segs=10)
        b.cyl(0.36, 0.36, 0.3, 'rubber', at=(-0.9, s * 0.95 - 0.15, 0.36), segs=14, rot=RX(-90))
    b.box((0.7, 1.9, 0.35), 'gse_grey', at=(-0.9, 0, 0.36))
    b.box((0.5, 1.6, 0.22), 'gse_hazard', at=(-0.9, 0, 0.72))
    b.box((0.8, 1.8, 0.25), 'galv', at=(-0.9, 0, 2.75))
    return b.done()


def bridge_cab():
    b = Build('BridgeCab')
    b.box((2.6, 3.4, 3.2), 'clad_silver', at=(0, 0, 2.6), bevel=0.05)
    b.box((0.45, 3.0, 2.7), 'rubber', at=(1.52, 0, 2.75))                                # the canopy's bellows
    for k in range(4):
        b.box((0.06, 3.1, 2.8), 'paint_black', at=(1.34 + k * 0.12, 0, 2.7))
    b.box((0.16, 2.4, 0.25), 'rubber', at=(1.82, 0, 2.92))                               # (the bumper at the sill)
    for s in (-1, 1):
        b.box((1.5, 0.03, 0.9), 'glass_term', at=(-0.2, s * 1.712, 4.1))
    b.box((0.03, 1.8, 0.9), 'glass_term', at=(1.312, 0, 4.6))
    b.box((0.8, 0.5, 0.3), 'paint_black', at=(-0.6, 1.0, 5.8))                            # (its control box, a lamp)
    b.box((0.25, 0.25, 0.12), 'emit_warm', at=(1.2, 0, 5.7))
    return b.done()


# ---------------------------------------------------------------- (v39) the marshaller
# A ground marshaller in a hi-vis vest and ear defenders, 1.78 m, facing +x; the arms are their own models (from the
# shoulder, hanging down -z), raised and waved by the game, an orange wand in each hand.
K.SPEC.update({'hivis': ('#ff7a12', 0.6, 0.0, 'canvas'), 'hivis_band': ('#d8dadb', 0.3, 0.3, 'plain'),
               'work_navy': ('#1e2a3b', 0.85, 0.0, 'canvas'), 'skin_tan': ('#b98563', 0.6, 0.0, 'plain'),
               'wand': ('#ff6a00', 0.3, 0.0, 'plain')})


def marshaller():
    b = Build('Marshaller')
    for s in (-1, 1):
        b.box((0.16, 0.15, 0.82), 'work_navy', at=(0, s * 0.1, 0.08), bevel=0.04)            # the legs
        b.box((0.28, 0.13, 0.09), 'paint_black', at=(0.04, s * 0.1, 0.0), bevel=0.03)        # (boots)
    b.box((0.26, 0.4, 0.62), 'hivis', at=(0, 0, 0.88), bevel=0.08)                           # the vest, its bands
    for z in (1.0, 1.25):
        b.box((0.27, 0.41, 0.05), 'hivis_band', at=(0, 0, z), bevel=0.02)
    b.cyl(0.055, 0.055, 0.08, 'skin_tan', at=(0, 0, 1.5), segs=8)
    b.ball(0.11, 'skin_tan', at=(0, 0, 1.66), sub=2, scale=(1.0, 0.9, 1.1))                 # the head
    b.ball(0.115, 'work_navy', at=(-0.01, 0, 1.71), sub=2, scale=(1.0, 0.95, 0.6))           # (a cap)
    for s in (-1, 1):
        b.cyl(0.05, 0.05, 0.035, 'paint_red', at=(0, s * 0.125, 1.66), segs=10, rot=RX(-90 * s))   # ear defenders
    b.tube([(0, -0.125, 1.68), (0, 0, 1.79), (0, 0.125, 1.68)], 0.012, 'paint_black', segs=5)
    return b.done()


def marshaller_arm():
    """An arm from the shoulder (the origin), down -z: the sleeve, the hand, the wand (lit orange) along it."""
    b = Build('MarshallerArm')
    b.cyl(0.05, 0.045, 0.56, 'hivis', at=(0, 0, -0.56), segs=8)
    b.ball(0.045, 'skin_tan', at=(0, 0, -0.6), sub=1)
    b.cyl(0.022, 0.03, 0.45, 'wand', at=(0, 0, -1.08), segs=8)
    b.cyl(0.03, 0.03, 0.06, 'paint_black', at=(0, 0, -0.66), segs=8)
    ob = b.done()
    ob['axle'] = 1
    return ob


# ---------------------------------------------------------------- (v39) the helicopter and its pad
# A light tour helicopter, nose +x, its skids on the ground (z 0), the rotor mast over the origin: an orange and
# white cabin pod with a wrap-round canopy, the engine fairing, a tapered boom, a swept fin, the stabilizer, skids
# on cross tubes. The main rotor (two blades, its hub at z 2.98) and the tail rotor (on the fin's right, about y) are
# their own models, turned by the game.
K.SPEC.update({'heli_orange': ('#e2611d', 0.35, 0.15, 'plain'), 'heli_white': ('#eceeef', 0.35, 0.15, 'plain'),
               'heli_blade': ('#26292c', 0.5, 0.3, 'plain'), 'floor_epoxy': ('#7c8589', 0.35, 0.0, 'concrete'),
               'wood_bench': ('#8d6a45', 0.7, 0.0, 'plain'), 'cardboard': ('#b08a5a', 0.9, 0.0, 'plain')})
HELI_HUB = (0.0, 0.0, 2.98)
HELI_TAIL = (-6.05, -0.22, 2.35)


def heli():
    b = Build('Heli')
    b.ball(1.0, 'heli_white', at=(0.35, 0, 1.5), sub=3, scale=(1.75, 0.82, 0.86))          # the cabin pod
    b.ball(1.0, 'heli_orange', at=(0.2, 0, 1.36), sub=3, scale=(1.85, 0.84, 0.74))         # (its lower half orange)
    b.ball(1.0, 'glass_dark', at=(1.02, 0, 1.62), sub=3, scale=(1.16, 0.79, 0.8))          # the canopy
    b.box((0.05, 1.66, 1.1), 'heli_white', at=(0.55, 0, 1.05))                            # (the door frames)
    for s in (-1, 1):
        b.box((0.9, 0.02, 0.75), 'glass_dark', at=(-0.35, s * 0.8, 1.45))                 # the rear windows
        b.box((0.03, 0.02, 0.55), 'steel', at=(0.0, s * 0.83, 1.5))                       # (door handles' strip)
    b.ball(1.0, 'heli_white', at=(-0.55, 0, 2.18), sub=2, scale=(1.35, 0.58, 0.42))         # the engine fairing
    b.box((0.5, 0.06, 0.22), 'paint_black', at=(-1.25, 0, 2.2))                           # (its exhaust)
    for s in (-1, 1):
        b.box((0.45, 0.02, 0.18), 'paint_black', at=(-0.4, s * 0.57, 2.25))               # (the intakes)
    b.cyl(0.1, 0.08, 0.5, 'steel', at=(0, 0, 2.5), segs=10)                                # the mast
    b.cyl(0.3, 0.15, 4.9, 'heli_orange', at=(-1.25, 0, 1.75), segs=14, rot=RY(-90))         # the tail boom
    b.box((3.2, 0.02, 0.12), 'heli_white', at=(-3.0, 0.22, 1.82))
    b.box((3.2, 0.02, 0.12), 'heli_white', at=(-3.0, -0.22, 1.82))
    b.prism([(-5.55, 1.85), (-6.2, 1.85), (-6.55, 3.15), (-6.1, 3.15)], 0.1, 'heli_orange', axis='y')     # the fin
    b.prism([(-5.7, 1.75), (-6.1, 1.75), (-6.4, 1.2), (-6.1, 1.2)], 0.08, 'heli_orange', axis='y')         # (its lower)
    b.box((0.55, 2.0, 0.06), 'heli_white', at=(-4.9, 0, 1.86))                               # the stabilizer
    for s in (-1, 1):
        b.box((0.4, 0.05, 0.35), 'heli_orange', at=(-4.9, s * 1.0, 1.78))                   # (its endplates)
    b.cyl(0.07, 0.07, 0.2, 'steel', at=HELI_TAIL[:1] + (HELI_TAIL[1] + 0.12, HELI_TAIL[2]), segs=8, rot=RX(90))
    for s in (-1, 1):                                                                       # the skids
        b.tube([(-1.45, s * 1.05, 0.06), (1.45, s * 1.05, 0.06), (1.85, s * 1.05, 0.3)], 0.05, 'steel', segs=8, bend=0.25)
        for x in (-0.75, 0.85):
            b.tube([(x, s * 1.05, 0.06), (x, s * 0.95, 0.5), (x, s * 0.5, 0.82)], 0.045, 'steel', segs=8, bend=0.2)
        b.box((0.35, 0.18, 0.04), 'paint_black', at=(0.6, s * 0.86, 0.62))                 # (a step)
    b.cyl(0.07, 0.07, 0.08, 'emit_red', at=(-0.4, 0, 0.6), segs=8)                           # the belly's beacon
    b.ball(0.06, 'emit_red', at=(-6.4, 0, 3.18), sub=1)                                     # (the fin's)
    b.ball(0.05, 'emit_red', at=(-4.9, 1.04, 1.95), sub=1); b.ball(0.05, 'emit_green', at=(-4.9, -1.04, 1.95), sub=1)
    flat_text(b, 'SUNSET BAY HELI TOURS', 0.17, (-3.0, -0.3, 1.82), 'paint_black', width=2.6, face=-1)
    flat_text(b, 'SUNSET BAY HELI TOURS', 0.17, (-3.0, 0.3, 1.82), 'paint_black', width=2.6, face=1)
    flat_text(b, 'SB-HTA', 0.2, (-0.4, -0.86, 1.15), 'paint_black', width=0.9, face=-1)
    flat_text(b, 'SB-HTA', 0.2, (-0.4, 0.86, 1.15), 'paint_black', width=0.9, face=1)
    return b.done()


def heli_rotor():
    """The main rotor about its hub (the origin): two blades, 10.4 m, their tips white; the hub, its links."""
    b = Build('HeliRotor')
    b.cyl(0.22, 0.18, 0.2, 'steel', at=(0, 0, -0.1), segs=12)
    b.cyl(0.08, 0.02, 0.18, 'steel', at=(0, 0, 0.1), segs=8)
    for s in (-1, 1):
        b.box((4.6, 0.3, 0.04), 'heli_blade', at=(s * 2.75, 0, -0.02))
        b.box((0.4, 0.3, 0.042), 'heli_white', at=(s * 5.0, 0, -0.021))
        b.box((0.6, 0.16, 0.08), 'steel', at=(s * 0.4, 0, -0.04))
    ob = b.done()
    ob['axle'] = 1
    return ob


def heli_tail_rotor():
    """The tail rotor about its hub (the origin), turning about y: two blades, 1.5 m."""
    b = Build('HeliTail')
    b.cyl(0.08, 0.08, 0.1, 'steel', at=(0, -0.05, 0), segs=8, rot=RX(-90))
    b.box((0.13, 0.025, 1.5), 'heli_blade', at=(0, 0, -0.75))
    for s in (-1, 1):
        b.box((0.13, 0.027, 0.15), 'heli_white', at=(0, 0, s * 0.68 - 0.075))
    ob = b.done()
    ob['axle'] = 1
    return ob


def helipad():
    """A helipad, 24 m square on the grass: a concrete deck, its touchdown circle and the H in white, a yellow
    aiming ring, green edge lights, a small windsock on its corner."""
    b = Build('Helipad')
    b.box((24.0, 24.0, 0.25), 'concrete', at=(0, 0, 0))
    b.lathe([(6.4, 0.0), (6.9, 0.0), (6.9, 0.012), (6.4, 0.012), (6.4, 0.0)], 'paint_white', segs=48, at=(0, 0, 0.25), smooth=False)
    b.lathe([(4.3, 0.0), (4.6, 0.0), (4.6, 0.012), (4.3, 0.012), (4.3, 0.0)], 'paint_yellow', segs=48, at=(0, 0, 0.25), smooth=False)
    for s in (-1, 1):
        b.box((0.6, 3.6, 0.012), 'paint_white', at=(s * 1.0, 0, 0.25))
    b.box((1.4, 0.6, 0.012), 'paint_white', at=(0, 0, 0.25))
    for k in range(16):
        a = k * math.pi / 8
        b.cyl(0.09, 0.07, 0.18, 'emit_green', at=(math.cos(a) * 11.5, math.sin(a) * 11.5, 0.25), segs=8)
    b.box((11.6, 0.3, 0.012), 'paint_white', at=(0, -11.6, 0.25))
    b.box((11.6, 0.3, 0.012), 'paint_white', at=(0, 11.6, 0.25))
    b.cyl(0.04, 0.035, 3.0, 'paint_white', at=(11.0, 11.0, 0.25), segs=8)
    b.cyl(0.22, 0.08, 1.3, 'sock_orange', at=(11.1, 11.0, 3.05), segs=10, rot=RY(90))
    return b.done()


# ---------------------------------------------------------------- the vehicles
def push_tug():
    """A towbarless pushback tug, 8 x 3.8 m, 1.25 m high (2.5 at the cab): a low body, open toward +x in a U where the
    nose wheel is gripped (a push pad, clamp arms, a floor plate); the cab at the -x end's left; hazard stripes on the
    ends; four wheels of r 0.55 in arches."""
    v = Veh('PushTug'); b = v.b
    W, x0, x1, z0, z1, r, ws = 3.8, -4.0, 4.0, 0.3, 1.25, 0.55, 0.5
    xr, xf, yw, xm = -2.55, 2.55, 1.64, 0.6
    top_r, top_f = [(xm, z1), (x0 + 0.1, z1), (x0, z1 - 0.12)], [(x1, z1 - 0.15), (x1 - 0.12, z1), (xm, z1)]
    b.prism(arch_prof(x0, xm, z0, [], top_r), W - 2 * ws, 'gse_yellow_w', axis='y')
    for s in (-1, 1):
        b.prism(arch_prof(x0, xm, z0, [(xr, r)], top_r), ws, 'gse_yellow_w', axis='y', at=(0, s * (W / 2 - ws / 2), 0))
        b.prism(arch_prof(xm, x1, z0, [(xf, r)], top_f), ws, 'gse_yellow_w', axis='y', at=(0, s * (W / 2 - ws / 2), 0))
        b.prism(arch_prof(xm, x1, z0, [], top_f), W / 2 - ws - 0.85, 'gse_yellow_w', axis='y', at=(0, s * (0.85 + (W / 2 - ws - 0.85) / 2), 0))
        b.box((0.03, W / 2 - 0.85 - 0.1, 0.55), 'gse_hazard', at=(x1 + 0.012, s * (0.85 + (W / 2 - 0.85) / 2), 0.42))
        b.box((x1 - x0 - 0.3, 0.07, 0.09), 'paint_black', at=(0, s * (W / 2 + 0.03), z1 - 0.06))   # (the top edge's rubbing strip)
        lamp(b, x1, s * 1.62, 1.02, 'emit_warm', w=0.22, h=0.1, face=1)
        lamp(b, x0, s * 1.62, 1.0, 'emit_red', w=0.22, h=0.1)
        b.box((2.3, 0.2, 0.32), 'gse_grey_w', at=(2.25, s * 0.74, 0.34))                              # the clamp arms
        b.cyl(0.065, 0.065, 1.6, 'steel', at=(1.0, s * 0.62, 0.78), segs=8, rot=RY(90))           # (their rams)
        b.cyl(0.1, 0.1, 0.8, 'gse_grey_w', at=(1.0, s * 0.62, 0.78), segs=8, rot=RY(90))
        b.box((3.2, 0.92, 0.02), 'paint_black', at=(2.3, s * 1.39, z1))                             # (the arms' tread plate)
        v.wheel(xr, s * yw, r); v.wheel(xf, s * yw, r)
    b.box((x1 - xm - 0.1, 1.7, 0.1), 'gse_grey_w', at=((xm + x1) / 2, 0, 0.12))                         # the cradle's floor
    b.box((0.35, 1.5, 0.62), 'rubber', at=(xm + 0.17, 0, 0.24), bevel=0.04)                          # the push pad
    b.box((0.3, W + 0.1, 0.36), 'paint_black', at=(x0 - 0.1, 0, 0.36), bevel=0.04)                   # the back bumper
    b.box((0.03, W - 0.5, 0.36), 'gse_hazard', at=(x0 - 0.012, 0, 0.74))
    b.box((1.9, 1.9, 0.2), 'gse_yellow_w', at=(-0.45, 0.45, z1), bevel=0.05)                           # the engine's cover
    for k in range(7):
        b.box((0.06, 1.7, 0.02), 'paint_black', at=(-1.2 + k * 0.25, 0.45, z1 + 0.2))
    cx0, cx1, cy0, cy1 = -3.8, -1.7, -1.86, -0.42                                                   # the cab
    cxm, cym, cl, cw = (cx0 + cx1) / 2, (cy0 + cy1) / 2, cx1 - cx0, cy1 - cy0
    b.box((cl, cw, 0.32), 'gse_yellow_w', at=(cxm, cym, z1), bevel=0.04)
    b.box((cl - 0.05, cw - 0.05, 0.8), 'glass_term', at=(cxm, cym, z1 + 0.32))
    for px in (cx0 + 0.05, cx1 - 0.05):
        for py in (cy0 + 0.05, cy1 - 0.05):
            b.box((0.09, 0.09, 0.8), 'gse_yellow_w', at=(px, py, z1 + 0.32))
    b.box((cl + 0.14, cw + 0.14, 0.12), 'gse_yellow_w', at=(cxm, cym, z1 + 1.12), bevel=0.04)
    beacon(b, cxm, cym, z1 + 1.24)
    b.tube([(cx1 + 0.12, cy0 + 0.1, z1), (cx1 + 0.12, cy0 + 0.1, z1 + 0.9), (cx1 + 0.12, cy0 + 0.6, z1 + 0.9)], 0.025, 'steel', segs=6)
    v.extra['reach'] = x1
    fleet(b, 'PT 02', 0.25, W / 2, 0.85, size=0.24, width=1.3)
    fleet(b, 'SUNSET GROUND', 0.25, W / 2, 0.66, size=0.09, width=1.3)
    step(b, -1.55, -2.02, 0.72); handle(b, -1.78, -1.93, 1.4, 2.2)
    exhaust(b, -1.6, -0.3, 1.25, 2.75)
    extinguisher(b, -3.55, 1.45, 1.25); chocks(b, -3.0, 1.95, 0.75)
    reflectors(b, (-3.7, 3.7), W / 2, 0.95)
    return v.done()


def bag_tug():
    """A baggage tractor, 3.1 m: a short bonnet toward -x (grille, lamps, a bumper), an open cab under a roof on four
    posts (a windscreen, the seat, the wheel), a ballast box and the hitch at +x; wheels of r 0.3 in arches."""
    v = Veh('BagTug'); b = v.b
    W, r, ws, yw = 1.42, 0.3, 0.3, 0.56
    wh = [(-0.95, r), (0.9, r)]
    slabs(b, 'gse_yellow_w', -1.55, 1.55, 0.22, [(1.55, 0.82), (-0.55, 0.82), (-0.62, 1.02), (-1.48, 0.98), (-1.55, 0.78)], W, ws, wh)
    for s in (-1, 1):
        for x, _ in wh:
            v.wheel(x, s * yw, r)
        lamp(b, -1.55, s * 0.5, 0.82, 'emit_warm', w=0.2, h=0.1)
        lamp(b, 1.55, s * 0.55, 0.62, 'emit_red', w=0.14, h=0.1, face=1)
        for x in (-0.58, 1.02):
            b.box((0.06, 0.06, 1.13), 'paint_black', at=(x, s * 0.64, 0.82))
    b.box((0.03, 0.8, 0.3), 'paint_black', at=(-1.562, 0, 0.42))
    b.box((0.14, W + 0.06, 0.18), 'paint_black', at=(-1.6, 0, 0.26), bevel=0.03)
    b.box((0.03, 1.22, 0.92), 'glass_term', at=(-0.58, 0, 1.02))
    b.box((1.86, 1.48, 0.07), 'gse_yellow_w', at=(0.22, 0, 1.95), bevel=0.03)
    b.box((0.3, 1.2, 0.26), 'paint_black', at=(-0.42, 0, 0.82))                                        # the dash
    b.tube([(-0.32, 0, 1.0), (-0.12, 0, 1.3)], 0.025, 'paint_black', segs=6)
    b.cyl(0.17, 0.17, 0.035, 'paint_black', at=(-0.1, 0, 1.3), segs=12, rot=RY(-55))
    b.box((0.48, 0.56, 0.13), 'paint_black', at=(0.35, 0, 0.82), bevel=0.04)                           # the seat
    b.box((0.1, 0.56, 0.5), 'paint_black', at=(0.62, 0, 0.92), bevel=0.04)
    b.box((0.5, 1.36, 0.42), 'gse_yellow_w', at=(1.24, 0, 0.82), bevel=0.04)                              # the ballast
    b.box((0.02, 1.2, 0.2), 'gse_hazard', at=(1.5, 0, 0.92))
    b.box((0.22, 0.2, 0.12), 'steel', at=(1.64, 0, 0.32))
    b.cyl(0.03, 0.03, 0.26, 'steel', at=(1.7, 0, 0.26), segs=8)
    beacon(b, 0.7, 0, 2.02)
    fleet(b, 'BT 31', -0.05, W / 2, 0.6, size=0.15, width=0.7)
    step(b, 0.3, -0.84, 0.38, w=0.36, d=0.18)
    exhaust(b, -1.3, 0.5, 0.95, 1.7)
    extinguisher(b, 0.88, -0.48, 0.82)
    reflectors(b, (-1.45, 1.45), W / 2, 0.5)
    return v.done()


def bag_cart():
    """A covered baggage cart, 3.2 m (a drawbar toward -x): a frame on r 0.2 wheels, a steel floor, posts, a roof, a
    canvas curtain down on the left and rolled up on the right, bags inside."""
    v = Veh('BagCart'); b = v.b
    b.box((3.2, 1.52, 0.1), 'gse_grey_w', at=(0, 0, 0.42))
    b.box((3.14, 1.46, 0.02), 'steel', at=(0, 0, 0.52))
    for x in (-1.56, 0.0, 1.56):
        for s in (-1, 1):
            b.box((0.06, 0.06, 1.5), 'gse_grey_w', at=(x, s * 0.73, 0.54))
    for s in (-1, 1):
        b.box((3.14, 0.04, 0.06), 'gse_grey_w', at=(0, s * 0.73, 1.1))
    b.box((3.3, 1.64, 0.07), 'plastic_grey', at=(0, 0, 2.03), bevel=0.03)
    b.box((0.03, 1.44, 1.48), 'gse_grey_w', at=(-1.57, 0, 0.54))
    b.box((3.12, 0.02, 1.42), 'canvas_blue', at=(0, -0.755, 0.6))                                  # (the curtain, down)
    b.cyl(0.085, 0.085, 3.1, 'canvas_blue', at=(-1.55, 0.74, 1.93), segs=10, rot=RY(90))            # (and rolled up)
    for k, (c, x, y, z, sx, sy, sz) in enumerate([
            ('plastic_red', -1.05, -0.25, 0.54, 0.75, 0.48, 0.28), ('paint_black', -1.0, 0.3, 0.54, 0.7, 0.45, 0.26),
            ('plastic_blue', -0.2, -0.3, 0.54, 0.55, 0.38, 0.72), ('plastic_teal', -0.15, 0.25, 0.54, 0.65, 0.42, 0.26),
            ('plastic_grey', 0.65, -0.2, 0.54, 0.8, 0.5, 0.3), ('canvas_green', 0.6, 0.35, 0.54, 0.6, 0.35, 0.45),
            ('plastic_orange', -1.0, -0.1, 0.82, 0.6, 0.4, 0.24), ('paint_black', 0.7, -0.15, 0.84, 0.55, 0.42, 0.62),
            ('plastic_red', 1.25, 0.3, 0.54, 0.5, 0.36, 0.55)]):
        b.box((sx, sy, sz), c, at=(x, y, z), bevel=0.04)
    for s in (-1, 1):
        b.tube([(-1.6, s * 0.45, 0.42), (-2.5, 0, 0.42)], 0.03, 'gse_grey_w', segs=6)
        lamp(b, 1.6, s * 0.6, 0.45, 'reflect_red', w=0.1, h=0.08, face=1)
        for x in (-1.1, 1.1):
            v.wheel(x, s * 0.62, 0.2)
    b.cyl(0.07, 0.07, 0.05, 'gse_grey_w', at=(-2.58, 0, 0.4), segs=10)
    b.box((0.12, 0.12, 0.1), 'steel', at=(1.66, 0, 0.36))
    chevrons(b, 1.6, 0, 1.3, 0.17, 0.22, 1)
    fleet(b, 'C 118', 0.9, 0.755, 1.62, size=0.2, key='decal_white', sides=(-1,))
    reflectors(b, (-1.5, 1.5), 0.76, 0.47)
    return v.done()


def uld_dolly():
    """A container dolly, 3.4 m (a drawbar toward -x): a roller deck, side guides, yellow end stops, with an LD3
    container: 1.56 m base, 2.01 m across the top (its contour over the left side), 1.63 high, 1.53 deep; the door's
    curtain on its +x face."""
    v = Veh('ULDDolly'); b = v.b
    b.box((3.3, 1.9, 0.12), 'gse_grey_w', at=(0, 0, 0.44))
    for y in (-0.6, -0.2, 0.2, 0.6):
        b.box((3.16, 0.12, 0.04), 'galv', at=(0, y, 0.56))
    for s in (-1, 1):
        b.box((3.3, 0.06, 0.14), 'paint_yellow_w', at=(0, s * 0.95, 0.56))
        for x in (-1.6, 1.6):
            b.box((0.06, 0.4, 0.26), 'gse_hazard', at=(x, s * 0.62, 0.56))
        b.tube([(-1.65, s * 0.5, 0.44), (-2.55, 0, 0.44)], 0.03, 'gse_grey_w', segs=6)
        lamp(b, 1.65, s * 0.85, 0.46, 'reflect_red', w=0.1, h=0.08, face=1)
        for x in (-1.15, 1.15):
            v.wheel(x, s * 0.7, 0.2)
    b.cyl(0.07, 0.07, 0.05, 'gse_grey_w', at=(-2.62, 0, 0.42), segs=10)
    yo, zb = 0.17, 0.6
    poly = [(-0.78, 0.0), (0.78, 0.0), (0.78, 1.63), (-1.2, 1.63), (-1.2, 0.55)]
    b.prism([(y + yo, z + zb) for y, z in poly], 1.53, 'uld_alu', axis='x')
    for x in (-0.77, 0.77):                                                                       # (its edges' frame)
        b.prism([(y + yo, z + zb) for y, z in [(-0.78, 0.0), (0.78, 0.0), (0.78, 0.06), (-0.76, 0.06)]], 0.03, 'steel', axis='x', at=(x, 0, 0))
        b.box((0.03, 2.0, 0.06), 'steel', at=(x, yo - 0.21, zb + 1.58))
        b.box((0.03, 0.06, 1.63), 'steel', at=(x, yo + 0.76, zb))
    b.box((0.02, 1.38, 1.3), 'canvas_red', at=(0.775, yo + 0.04, zb + 0.18))
    for k in range(3):
        b.box((0.025, 1.4, 0.05), 'paint_black', at=(0.786, yo + 0.04, zb + 0.4 + k * 0.42))
    flat_text(b, 'AKE 20417 SB', 0.12, (0.0, yo + 0.785, zb + 1.42), 'paint_black', width=1.3, face=1)
    chevrons(b, 1.65, 0, 1.4, 0.18, 0.24, 1)
    reflectors(b, (-1.5, 1.5), 0.96, 0.5)
    return v.done()


def gpu():
    """A ground power unit on a trailer, 3.2 m (a drawbar toward -x): the engine's housing with louvres and a control
    door, the cable coiled on top, the plug's lead hanging, an exhaust; wheels under mudguards."""
    v = Veh('GPU'); b = v.b
    b.box((3.0, 1.3, 0.12), 'paint_black', at=(0, 0, 0.48))
    b.box((2.8, 1.5, 1.22), 'gse_yellow_w', at=(0.1, 0, 0.6), bevel=0.08)
    for s in (-1, 1):
        b.box((1.05, 0.01, 0.72), 'gse_grey_w', at=(0.8, s * 0.752, 0.86))
        for k in range(7):
            b.box((1.05, 0.03, 0.03), 'gse_yellow_w', at=(0.8, s * 0.76, 0.9 + k * 0.1))
        b.tube([(-1.5, s * 0.4, 0.5), (-2.5, 0, 0.45)], 0.035, 'paint_black', segs=6)
        fender(b, 'paint_black', -0.8, 0.3, s * 0.88, 0.28)
        fender(b, 'paint_black', 0.9, 0.3, s * 0.88, 0.28)
        v.wheel(-0.8, s * 0.88, 0.3); v.wheel(0.9, s * 0.88, 0.3)
    b.box((0.7, 0.012, 0.8), 'gse_grey_w', at=(-0.7, -0.752, 0.8))                                       # the control door
    b.box((0.3, 0.014, 0.16), 'glass_dark', at=(-0.7, -0.756, 1.3))
    b.cyl(0.04, 0.04, 0.03, 'plastic_red', at=(-0.5, -0.76, 1.05), segs=8, rot=RX(90))
    b.box((0.02, 1.3, 0.24), 'gse_hazard', at=(1.51, 0, 0.66))
    b.cyl(0.05, 0.05, 0.42, 'steel', at=(1.15, 0.45, 1.8), segs=8)
    b.lathe([(0.28, 0.0), (0.46, 0.0), (0.46, 0.16), (0.28, 0.16), (0.28, 0.0)], 'belt_rubber', segs=18, at=(-0.2, 0.0, 1.82))
    b.tube([(-0.2, -0.46, 1.9), (-0.2, -0.8, 1.6), (-0.1, -0.82, 0.9)], 0.03, 'belt_rubber', segs=6)
    b.box((0.16, 0.1, 0.12), 'paint_black', at=(-0.1, -0.83, 0.78))
    b.cyl(0.07, 0.07, 0.05, 'paint_black', at=(-2.56, 0, 0.42), segs=10)
    fleet(b, 'GPU 12', 0.8, 0.75, 1.64, size=0.15, width=1.0)
    extinguisher(b, -1.45, 0.4, 0.6)
    chevrons(b, 1.5, 0, 1.2, 0.95, 0.3, 1)
    reflectors(b, (-1.2, 1.4), 0.75, 0.7)
    return v.done()


def belt_loader():
    """A belt loader, 7.9 m x 2 m: a low chassis, the boom (two side channels, the belt with cleats, end rollers,
    guide rails) rising toward +x from 0.85 m to 2.55 m on a ram and a rear pivot; the driver's seat and wheel on the
    left beside it, the engine's hood behind; hazard stripes on the ends."""
    v = Veh('BeltLoader'); b = v.b
    W, r, ws, yw = 2.0, 0.3, 0.3, 0.85
    wh = [(-2.7, r), (2.5, r)]
    slabs(b, 'gse_white_w', -3.9, 3.7, 0.25, [(3.7, 0.72), (3.6, 0.78), (-3.8, 0.78), (-3.9, 0.7)], W, ws, wh)
    for s in (-1, 1):
        for x, _ in wh:
            v.wheel(x, s * yw, r)
        lamp(b, 3.7, s * 0.78, 0.48, 'emit_warm', w=0.18, h=0.1, face=1)
        lamp(b, -3.9, s * 0.78, 0.48, 'emit_red', w=0.18, h=0.1)
    b.box((0.03, 1.4, 0.26), 'gse_hazard', at=(3.712, 0, 0.32))
    b.box((0.03, 1.4, 0.26), 'gse_hazard', at=(-3.912, 0, 0.32))
    S = Vector((-3.55, 0.0, 0.9)); E = Vector((3.95, 0.0, 2.55))
    d = (E - S); L = d.length; d.normalize(); a = math.degrees(math.atan2(d.z, d.x)); nz = Vector((-d.z, 0, d.x))
    yc = 0.25
    zb = lambda x: S.z + (x - S.x) * d.z / d.x                                                       # (the boom's bottom at x)
    mid = (S + E) / 2
    for s in (-1, 1):
        b.box((L, 0.1, 0.34), 'gse_yellow_w', at=(mid.x, yc + s * 0.5, mid.z), rot=RY(-a))             # the side channels
        b.tube([tuple(S + d * L * 0.3 + nz * 0.78 + Vector((0, yc + s * 0.47, 0))), tuple(E - d * 0.15 + nz * 0.78 + Vector((0, yc + s * 0.47, 0)))],
               0.025, 'galv', segs=6)                                                               # the guide rails
        for t in (0.3, 0.55, 0.8, 0.98):
            p = S + d * L * t + Vector((0, yc + s * 0.47, 0))
            b.tube([tuple(p + nz * 0.3), tuple(p + nz * 0.78)], 0.02, 'galv', segs=5)
    q = mid + nz * 0.2
    b.box((L - 0.1, 0.82, 0.05), 'belt_rubber', at=(q.x, yc, q.z), rot=RY(-a))            # the belt, its cleats
    # (its cleats: the game's, running up the belt while it loads: the belt's line (the cleats' feet) in 'belt')
    p0, p1 = S + nz * 0.25 + d * 0.25, E + nz * 0.25 - d * 0.25
    v.extra['belt'] = json.dumps([round(c, 3) for c in (p0.x, yc, p0.z, p1.x, yc, p1.z)])
    for p in (S + nz * 0.17 + d * 0.06, E + nz * 0.17 - d * 0.06):                                    # the end rollers
        b.cyl(0.11, 0.11, 0.92, 'steel', at=(p.x, yc - 0.46, p.z), segs=10, rot=RX(-90))
    b.box((0.12, 1.06, 0.2), 'rubber', at=(E.x + 0.05, yc, E.z - 0.02), rot=RY(-a))                 # the top's bumper
    for s in (-1, 1):                                                                                  # the ram, the pivot
        b.tube([(1.8, yc + s * 0.28, 0.78), (2.6, yc + s * 0.28, zb(2.6) - 0.02)], 0.09, 'gse_grey_w', segs=8)
        b.tube([(2.15, yc + s * 0.28, 0.78 + (zb(2.6) - 0.8) * 0.4), (2.6, yc + s * 0.28, zb(2.6) - 0.02)], 0.05, 'steel', segs=8)
        b.box((0.3, 0.1, zb(-3.25) - 0.78), 'gse_grey_w', at=(-3.25, yc + s * 0.4, 0.78))
    b.box((1.25, 0.62, 0.48), 'gse_white_w', at=(-3.15, -0.64, 0.78), bevel=0.05)                    # the engine's hood
    for k in range(5):
        b.box((0.9, 0.012, 0.03), 'paint_black', at=(-3.15, -0.956, 0.9 + k * 0.07))
    beacon(b, -3.5, -0.64, 1.26)
    b.box((0.5, 0.5, 0.12), 'paint_black', at=(-1.0, -0.66, 0.78), bevel=0.04)                     # the seat, the wheel
    b.box((0.1, 0.5, 0.5), 'paint_black', at=(-1.27, -0.66, 0.86), bevel=0.04)
    b.box((0.3, 0.4, 0.45), 'gse_white_w', at=(-0.35, -0.66, 0.78), bevel=0.04)
    b.tube([(-0.35, -0.66, 1.2), (-0.55, -0.66, 1.42)], 0.025, 'paint_black', segs=6)
    b.cyl(0.17, 0.17, 0.035, 'paint_black', at=(-0.58, -0.66, 1.43), segs=12, rot=RY(55))
    v.extra['reach'] = round(E.x, 3)
    fleet(b, 'BL 07', -0.2, W / 2, 0.42, size=0.2, width=1.0)
    step(b, -1.0, -1.1, 0.4, w=0.4, d=0.2); handle(b, -1.42, -0.96, 0.82, 1.6)
    extinguisher(b, -2.3, -0.75, 0.78); chocks(b, -1.6, 1.08, 0.35)
    reflectors(b, (-3.7, 3.5), W / 2, 0.6)
    return v.done()


CAT_Z = 1.3              # (the catering truck's subframe's top: its scissor's foot; the box sits 0.15 + the lift above)


def catering_truck():
    """A hi-lift catering truck, 9.4 m: a cab-over cab at -x, a subframe behind; its box (CateringBox) and scissor
    (CateringScissor) are models of their own, lifted by the game: the box's floor from 1.55 m to the door's sill."""
    v = Veh('CateringTruck'); b = v.b
    truck_cab(b, 'cab_white_w', -4.72, -2.9, 2.3, 0.55, 2.95, (-3.7, 0.5))
    b.box((7.4, 0.9, 0.3), 'paint_black', at=(0.6, 0, 0.62))                                         # the chassis
    b.box((6.9, 2.24, 0.28), 'gse_grey_w', at=(0.65, 0, 1.02))                                         # the subframe
    for s in (-1, 1):
        fender(b, 'paint_black', 2.6, 0.5, s * 0.96, 0.42)
        v.wheel(-3.7, s * 0.96, 0.5); v.wheel(2.6, s * 0.96, 0.5)
        lamp(b, 4.1, s * 0.9, 0.95, 'emit_red', w=0.2, h=0.12, face=1)
        b.box((0.25, 0.25, 0.75), 'gse_grey_w', at=(3.85, s * 0.98, 0.3))                               # (the jacks)
        b.box((0.32, 0.32, 0.06), 'paint_black', at=(3.85, s * 0.98, 0.25))
        b.box((6.9, 0.012, 0.2), 'gse_hazard', at=(0.65, s * 1.126, 1.06))
    b.box((0.03, 2.2, 0.26), 'gse_hazard', at=(4.112, 0, 1.03))
    beacon(b, -3.7, 0, 2.95)
    v.extra['reach'] = 4.95
    v.extra['lift_z'] = CAT_Z
    fleet(b, 'CT 14', -3.55, 1.15, 1.38, size=0.2, width=0.9)
    for s in (-1, 1):
        step(b, -4.45, s * 1.26, 0.42, w=0.34); step(b, -4.45, s * 1.26, 0.82, w=0.34)
        handle(b, -4.66, s * 1.18, 1.05, 2.2)
    wipers(b, -4.72, 2.3, 1.9, -1)
    exhaust(b, -2.75, 0.95, 1.3, 3.25)
    extinguisher(b, -2.5, -1.18, 0.62)
    chevrons(b, 4.3, 0, 2.0, 0.62, 0.3, 1)
    plate(b, -4.72, 0, 0.62, -1)
    reflectors(b, (-1.0, 1.5, 3.8), 1.12, 0.9)
    return v.done()


def catering_box():
    """The catering truck's box (its bottom at z = 0, along the truck's x): 6.5 x 2.44 x 2.44 m, insulated, a livery
    band, a door at +x onto the platform; the platform (1 m, its floor level with the box's) with folding rails and
    a rubber bumper at its edge."""
    b = Build('CateringBox')
    b.box((6.5, 2.44, 2.44), 'bus_white_w', at=(0.65, 0, 0), bevel=0.05)
    for s in (-1, 1):
        b.box((6.3, 0.012, 0.32), 'paint_blue_w', at=(0.65, s * 1.222, 1.35))
        b.box((6.3, 0.012, 0.08), 'paint_orange2_w', at=(0.65, s * 1.222, 1.2))
        for x in (-2.58, 3.88):
            b.box((0.05, 0.05, 2.44), 'clad_silver', at=(x, s * 1.205, 0))
        b.box((1.0, 0.04, 0.05), 'paint_yellow_w', at=(4.4, s * 1.18, 1.05))
        b.box((1.0, 0.04, 0.05), 'paint_yellow_w', at=(4.4, s * 1.18, 0.6))
        for x in (3.95, 4.85):
            b.box((0.05, 0.05, 1.0), 'paint_yellow_w', at=(x, s * 1.18, 0.1))
    b.box((0.02, 1.2, 2.05), 'clad_silver', at=(3.91, 0, 0.12))                                       # the door
    b.box((1.0, 2.44, 0.1), 'galv', at=(4.4, 0, 0.0))
    b.box((0.1, 2.2, 0.14), 'rubber', at=(4.95, 0, -0.02))
    b.box((0.01, 1.7, 0.2), 'gse_hazard', at=(-2.606, 0, 0.12))
    ob = b.done()
    ob['axle'] = 1
    return ob


def catering_scissor():
    """The scissor under the box, 1 m tall (the game stretches it to the lift): crossed arms each side, pins."""
    b = Build('CateringScissor')
    for s in (-1, 1):
        y = s * 0.95
        b.tube([(-2.2, y, 0.05), (3.4, y, 0.95)], 0.07, 'gse_grey_w', segs=8)
        b.tube([(-2.2, y, 0.95), (3.4, y, 0.05)], 0.07, 'gse_grey_w', segs=8)
        b.cyl(0.09, 0.09, 0.2, 'steel', at=(0.6, y - 0.1, 0.5), segs=10, rot=RX(-90))
    for x in (-2.2, 3.4):
        b.cyl(0.05, 0.05, 1.9, 'steel', at=(x, -0.95, 0.05), segs=8, rot=RX(-90))
        b.cyl(0.05, 0.05, 1.9, 'steel', at=(x, -0.95, 0.95), segs=8, rot=RX(-90))
    ob = b.done()
    ob['axle'] = 1
    return ob


def fuel_truck():
    """An aircraft refueller, 10.6 m: a cab-over cab at -x, a rounded tank (2.4 x 1.84 m) with a walkway, its rails,
    manholes and a ladder; the hose reel on the rear cabinet; a tandem behind under mudguards."""
    v = Veh('FuelTruck'); b = v.b
    truck_cab(b, 'cab_white_w', -5.3, -3.55, 2.4, 0.55, 2.9, (-4.4, 0.5))
    b.box((8.6, 0.9, 0.3), 'paint_black', at=(0.9, 0, 0.62))
    b.box((7.4, 1.6, 0.18), 'gse_grey_w', at=(0.4, 0, 0.92))
    b.box((7.3, 2.4, 1.84), 'tank_white_w', at=(0.25, 0, 1.12), bevel=0.45, segs=4)
    for s in (-1, 1):
        b.box((7.0, 0.012, 0.16), 'paint_red_w', at=(0.25, s * 1.206, 1.62))
        flat_text(b, 'JET A-1', 0.32, (0.25, s * 1.207, 2.15), 'paint_black', width=2.0, face=s)
        b.tube([(-2.9, s * 0.38, 2.96), (-2.9, s * 0.38, 3.5), (3.4, s * 0.38, 3.5), (3.4, s * 0.38, 2.96)], 0.025, 'paint_yellow_w', segs=6)
        fender(b, 'paint_black', 2.3, 0.5, s * 1.0, 0.42, a0=90, a1=170)
        fender(b, 'paint_black', 3.45, 0.5, s * 1.0, 0.42, a0=10, a1=90)
        b.box((1.15, 0.42, 0.05), 'paint_black', at=(2.875, s * 1.0, 1.04))
        for x in (-4.4, 2.3, 3.45):
            v.wheel(x, s * 1.0, 0.5)
        b.box((4.9, 0.05, 0.06), 'paint_yellow_w', at=(-0.85, s * 1.12, 0.62))                          # (the side guard)
        lamp(b, 5.3, s * 1.0, 0.85, 'emit_red', w=0.2, h=0.12, face=1)
    b.box((6.2, 0.62, 0.04), 'galv', at=(0.25, 0, 2.95))
    for x in (-2.0, 0.3, 2.6):
        b.cyl(0.26, 0.26, 0.06, 'steel', at=(x, 0, 2.93), segs=14)
    b.box((1.38, 2.4, 1.95), 'tank_white_w', at=(4.6, 0, 0.95), bevel=0.04)                            # the rear cabinet
    for s in (-1, 1):
        b.box((1.1, 0.012, 1.6), 'shutter', at=(4.6, s * 1.205, 1.1))
    b.box((0.012, 2.1, 1.6), 'shutter', at=(5.296, 0, 1.1))
    b.cyl(0.36, 0.36, 1.7, 'belt_rubber', at=(4.6, -0.85, 3.25), segs=16, rot=RX(-90))
    for y in (-0.88, 0.85):
        b.cyl(0.44, 0.44, 0.03, 'steel', at=(4.6, y, 3.25), segs=16, rot=RX(-90))
    for y in (-0.95, 0.95):
        b.box((0.08, 0.08, 0.45), 'gse_grey_w', at=(4.6, y, 2.88))
    b.tube([(5.32, 0.7, 0.9), (5.32, 0.7, 2.95)], 0.025, 'steel', segs=5)
    b.tube([(5.32, 0.35, 0.9), (5.32, 0.35, 2.95)], 0.025, 'steel', segs=5)
    for k in range(6):
        b.tube([(5.32, 0.35, 1.0 + k * 0.32), (5.32, 0.7, 1.0 + k * 0.32)], 0.018, 'steel', segs=5)
    b.box((0.16, 2.4, 0.22), 'gse_hazard', at=(5.36, 0, 0.42))
    beacon(b, -4.4, 0, 2.9)
    fleet(b, 'FT 05', -4.05, 1.2, 1.4, size=0.2, width=0.9)
    for s in (-1, 1):
        step(b, -5.1, s * 1.31, 0.42, w=0.3); step(b, -5.1, s * 1.31, 0.82, w=0.3)
        handle(b, -5.25, s * 1.22, 1.05, 2.2)
    wipers(b, -5.3, 2.4, 1.86, -1)
    exhaust(b, -3.47, -1.0, 1.1, 3.3)
    extinguisher(b, -3.15, 1.22, 0.66)
    hazmat(b, 3.2, 1.2, 1.25)
    plate(b, -5.3, 0, 0.62, -1); plate(b, 5.3, 0, 0.62, 1)
    reflectors(b, (-2.5, 0.0, 1.6), 1.2, 1.2)
    return v.done()


def stairs_truck():
    """A self-propelled passenger stairs, 6.9 m: a low cab at +x under the top platform (2.13 m: a narrow-body's
    door), the stairs rising toward it from 0.4 m at -x, side panels, handrails, a canopy over the platform, a rubber
    bumper at its edge."""
    v = Veh('StairsTruck'); b = v.b
    zp, xp0, xp1 = 2.13, 1.35, 3.45
    truck_cab(b, 'gse_white_w', 1.75, 3.3, 2.2, 0.5, 1.88, (2.55, 0.42), front=1, slope=0.1)
    b.box((3.8, 0.9, 0.24), 'paint_black', at=(1.3, 0, 0.45))
    x0, z0, n = -2.05, 0.42, 10
    run, rise = (xp0 - x0) / n, (zp - z0) / n
    for k in range(n):
        b.box((run + 0.02, 1.36, 0.045), 'galv', at=(x0 + run * (k + 0.5), 0, z0 + rise * k - 0.045 + 0.0))
        b.box((0.02, 1.36, rise), 'gse_grey_w', at=(x0 + run * k, 0, z0 + rise * k - rise))
    for s in (-1, 1):
        b.prism([(x0 - 0.1, z0 - 0.2), (xp0, zp - 0.4), (xp0, zp + 0.08), (x0 - 0.1, z0 + 0.25)], 0.05, 'gse_white_w', axis='y', at=(0, s * 0.71, 0))
        b.tube([(x0 + 0.05, s * 0.73, z0 + 0.95), (xp0, s * 0.73, zp + 1.0), (xp1 - 0.05, s * 0.73, zp + 1.0)], 0.03, 'steel', segs=6)
        for t in (0.0, 0.33, 0.66, 1.0):
            x = x0 + 0.05 + (xp0 - x0 - 0.05) * t
            zz = z0 + (zp - z0) * t
            b.tube([(x, s * 0.73, zz), (x, s * 0.73, zz + 1.0)], 0.022, 'steel', segs=5)
        for x in (xp0 + 0.05, xp1 - 0.05):
            b.box((0.07, 0.07, 1.95), 'gse_white_w', at=(x, s * 0.75, zp))                          # (the canopy's posts)
        b.box((xp1 - xp0, 0.03, 0.75), 'gse_white_w', at=((xp0 + xp1) / 2, s * 0.75, zp + 0.25))
        fender(b, 'paint_black', -0.7, 0.42, s * 0.85, 0.32)
        v.wheel(-0.7, s * 0.85, 0.42); v.wheel(2.55, s * 0.82, 0.42)
        lamp(b, x0 - 0.12, s * 0.55, 0.35, 'emit_red', w=0.14, h=0.1)
    b.box((xp1 - xp0, 1.56, 0.1), 'galv', at=((xp0 + xp1) / 2, 0, zp - 0.1))                            # the platform
    b.box((xp1 - xp0 + 0.3, 1.8, 0.08), 'gse_white_w', at=((xp0 + xp1) / 2 + 0.05, 0, zp + 1.95), bevel=0.03)
    b.box((0.12, 1.5, 0.16), 'rubber', at=(xp1 + 0.06, 0, zp - 0.12))
    b.box((0.2, 1.4, 0.5), 'gse_grey_w', at=(0.6, 0, 0.74))                                          # (the stairs' prop)
    beacon(b, (xp0 + xp1) / 2, 0, zp + 2.03)
    v.extra['reach'] = xp1 + 0.12
    fleet(b, 'ST 03', 2.45, 1.1, 1.0, size=0.13, width=0.6)
    fleet(b, 'ST 03', -0.4, 0.735, 0.5, size=0.16, width=0.7)
    extinguisher(b, 3.3, 0.62, zp)
    chevrons(b, -2.15, 0, 1.2, 0.2, 0.2, -1)
    reflectors(b, (-1.5, 0.5), 0.74, 0.45)
    return v.done()


def follow_me():
    """The follow-me car, 4.8 m: an estate's shape (a bonnet, a raked windscreen, glass round the cabin, pillars),
    a checked band along both sides, a roof sign lettered FOLLOW ME both ways with checks round it, a light bar."""
    v = Veh('FollowMe'); b = v.b
    W, r, ws, yw = 1.86, 0.36, 0.3, 0.78
    wh = [(-1.5, r), (1.45, r)]
    slabs(b, 'gse_yellow_w', -2.4, 2.4, 0.3, [(2.4, 0.55), (2.38, 1.06), (-1.0, 1.08), (-2.25, 0.98), (-2.4, 0.78), (-2.42, 0.5)], W, ws, wh)
    b.prism([(-1.0, 1.08), (2.3, 1.06), (2.24, 1.7), (-0.06, 1.74)], W - 0.16, 'glass_dark', axis='y')
    b.box((2.36, W - 0.2, 0.07), 'gse_yellow_w', at=(1.1, 0, 1.7), bevel=0.03)
    for s in (-1, 1):
        y = s * (W / 2 - 0.1)
        b.prism([(-1.02, 1.08), (-0.9, 1.08), (0.0, 1.72), (-0.1, 1.72)], 0.06, 'gse_yellow_w', axis='y', at=(0, y, 0))
        b.box((0.12, 0.06, 0.64), 'gse_yellow_w', at=(0.95, y, 1.07))
        b.box((0.14, 0.06, 0.64), 'gse_yellow_w', at=(2.24, y, 1.06))
        b.box((3.5, 0.012, 0.19), 'gse_check', at=(0.55, s * (W / 2 + 0.006), 0.82))
        for x, _ in wh:
            v.wheel(x, s * yw, r)
        lamp(b, -2.42, s * 0.62, 0.72, 'emit_warm', w=0.3, h=0.12)
        lamp(b, 2.4, s * 0.72, 0.82, 'emit_red', w=0.2, h=0.18, face=1)
        mirror(b, -0.85, s * W / 2, 1.1, s)
    b.box((0.03, 0.9, 0.18), 'paint_black', at=(-2.43, 0, 0.55))
    b.box((0.16, W + 0.04, 0.22), 'paint_black', at=(-2.45, 0, 0.3), bevel=0.03)
    b.box((0.16, W + 0.04, 0.22), 'paint_black', at=(2.45, 0, 0.3), bevel=0.03)
    b.box((1.6, 0.3, 0.56), 'paint_white', at=(0.4, 0, 1.77))                                         # the roof sign
    for s in (-1, 1):
        b.box((1.6, 0.01, 0.12), 'gse_check', at=(0.4, s * 0.155, 2.21))
        flat_text(b, 'FOLLOW ME', 0.3, (0.4, s * 0.156, 1.98), 'check_black', width=1.45, face=s)
    b.box((1.2, 0.26, 0.1), 'emit_amber', at=(0.4, 0, 2.33))
    fleet(b, 'FM 1', 1.7, W / 2, 0.58, size=0.13, width=0.5)
    plate(b, -2.53, 0, 0.42, -1); plate(b, 2.53, 0, 0.42, 1)
    wipers(b, -1.0, 1.4, 1.12, -1)
    return v.done()


def fire_truck():
    """An airport crash tender 6x6, 11.5 x 3 m, 3.6 m to the turret: a wide cab at -x with a deep raked windscreen, a
    roof turret on it and a bumper turret; the body with roller shutters between the arches, a ladder at the back,
    walkway and beacons on the roof; lime, a red band, hazard stripes at the back."""
    v = Veh('FireTruck'); b = v.b
    W, r, ws, yw = 3.0, 0.62, 0.5, 1.24
    xc0, xc1 = -5.75, -2.95
    wf = (-3.95, r)
    wb = [(1.7, r), (3.55, r)]
    a, c = (-5.62, 2.0), (-4.9, 3.15)
    slabs(b, 'arff_lime_w', xc0, xc1, 0.55, [(xc1, 3.15), c, a, (xc0, 1.7)], W, ws, [wf])
    slabs(b, 'arff_lime_w', xc1, 5.75, 0.6, [(5.75, 2.9), (5.62, 3.0), (xc1, 3.0)], W, ws, wb)
    dx, dz = c[0] - a[0], c[1] - a[1]; ll = math.hypot(dx, dz); ux, uz = dx / ll, dz / ll; nx, nz = -uz, ux
    p0 = (a[0] + ux * 0.1, a[1] + uz * 0.1); p1 = (c[0] - ux * 0.12, c[1] - uz * 0.12)
    b.prism([(p0[0] + nx * 0.005, p0[1] + nz * 0.005), (p1[0] + nx * 0.005, p1[1] + nz * 0.005),
             (p1[0] + nx * 0.03, p1[1] + nz * 0.03), (p0[0] + nx * 0.03, p0[1] + nz * 0.03)], W - 0.24, 'glass_term', axis='y')
    for s in (-1, 1):
        b.box((1.35, 0.02, 0.85), 'glass_term', at=(-3.95, s * 1.505, 2.1))
        for x0, x1 in ((-2.75, -0.35), (-0.25, 1.0), (1.1, 2.3), (2.4, 3.55), (3.65, 4.6), (4.7, 5.55)):
            b.box((x1 - x0, 0.02, 1.48), 'shutter', at=((x0 + x1) / 2, s * 1.505, 1.36))
        b.box((8.6, 0.02, 0.12), 'paint_red_w', at=(1.4, s * 1.506, 2.86))
        b.box((2.6, 0.02, 0.12), 'paint_red_w', at=(-4.35, s * 1.506, 1.85))
        flat_text(b, 'RESCUE 1', 0.24, (-4.1, s * 1.512, 1.52), 'paint_red_w', width=1.4, face=s)
        mirror(b, -5.35, s * W / 2, 2.3, s)
        lamp(b, -5.75, s * 1.1, 1.05, 'emit_warm', w=0.3, h=0.16)
        lamp(b, 5.75, s * 1.2, 0.9, 'emit_red', w=0.2, h=0.16, face=1)
        beacon(b, 5.55, s * 1.25, 3.0, 'emit_red')
        v.wheel(wf[0], s * yw, r)
        for x, _ in wb:
            v.wheel(x, s * yw, r)
    b.box((0.02, 1.5, 0.42), 'gse_grey_w', at=(-5.762, 0, 1.08))
    b.box((0.28, W + 0.06, 0.42), 'paint_black', at=(-5.85, 0, 0.5), bevel=0.04)
    b.box((0.02, 2.7, 0.5), 'gse_hazard', at=(5.762, 0, 0.72))
    b.box((0.3, 2.5, 0.14), 'emit_red', at=(-3.2, 0, 3.15))                                          # the light bar
    b.cyl(0.36, 0.32, 0.3, 'clad_silver', at=(-4.25, 0, 3.12), segs=14)                               # the roof turret
    b.cyl(0.11, 0.07, 1.7, 'clad_silver', at=(-4.25, 0, 3.55), segs=10, rot=RY(-80))
    b.cyl(0.14, 0.14, 0.3, 'clad_silver', at=(-4.25, 0, 3.3), segs=10)
    b.cyl(0.12, 0.12, 0.3, 'clad_silver', at=(-5.95, 0, 0.72), segs=10)                               # the bumper turret
    b.cyl(0.08, 0.05, 0.75, 'clad_silver', at=(-5.98, 0, 0.98), segs=8, rot=RY(-82))
    b.box((7.6, 1.1, 0.04), 'galv', at=(1.4, 0, 3.0))
    for x in (0.4, 2.6):
        b.cyl(0.35, 0.35, 0.5, 'paint_red_w', at=(x, -0.9, 3.0 + 0.35), segs=14, rot=RX(-90))
    for y in (-0.35, 0.35):
        b.tube([(5.78, y, 0.6), (5.78, y, 3.3)], 0.025, 'steel', segs=5)
    for k in range(8):
        b.tube([(5.78, -0.35, 0.8 + k * 0.32), (5.78, 0.35, 0.8 + k * 0.32)], 0.018, 'steel', segs=5)
    fleet(b, 'ARFF 1', 0.3, 1.5, 0.82, size=0.18, width=1.0)
    for s in (-1, 1):
        step(b, -5.2, s * 1.62, 0.5, w=0.42); step(b, -5.2, s * 1.62, 0.95, w=0.42)
        handle(b, -4.78, s * 1.53, 1.25, 2.45)
        chevrons(b, 5.75, s * 1.0, 0.85, 2.15, 0.6, 1)
    exhaust(b, -2.8, -1.32, 2.6, 3.6)
    plate(b, -5.99, 0.9, 0.55, -1)
    reflectors(b, (-1.5, 2.95, 5.3), 1.5, 0.95)
    return v.done()


def apron_bus():
    """An apron bus, 13 x 3 m, a low floor (0.3 m): glass all round from 1 m to 2.55 m (and the doors' to the floor),
    three double doors each side, a raked front, air-conditioning pods on the roof; white, a blue band."""
    v = Veh('ApronBus'); b = v.b
    W, r, ws, yw = 3.0, 0.45, 0.4, 1.3
    wh = [(-4.9, r), (4.9, r)]
    slabs(b, 'bus_white_w', -6.5, 6.5, 0.25, [(6.5, 1.0), (-6.5, 1.0)], W, ws, wh)
    b.box((12.9, W - 0.04, 1.57), 'glass_term', at=(0, 0, 0.98))
    b.box((13.0, W, 0.4), 'bus_white_w', at=(0, 0, 2.55), bevel=0.14)
    b.box((13.02, W + 0.02, 0.1), 'paint_blue_w', at=(0, 0, 2.52))
    doors = (-2.6, 0.2, 3.0)
    px = [-6.42, -5.1, -3.5] + [x + d for x in doors for d in (-0.86, 0.86)] + [4.0, 5.2, 6.42]
    for x in px:
        b.box((0.12, W, 1.57), 'bus_white_w', at=(x, 0, 0.98))
    for s in (-1, 1):
        for xd in doors:
            for d in (-0.38, 0.38):
                b.box((0.72, 0.03, 2.2), 'glass_dark', at=(xd + d, s * 1.508, 0.32))
            for d in (-0.76, 0.0, 0.76):
                b.box((0.05, 0.045, 2.22), 'clad_silver', at=(xd + d, s * 1.51, 0.31))
            b.box((1.58, 0.045, 0.06), 'clad_silver', at=(xd, s * 1.51, 2.5))
        for x, _ in wh:
            v.wheel(x, s * yw, r)
        lamp(b, -6.5, s * 1.15, 0.6, 'emit_warm', w=0.35, h=0.14)
        lamp(b, 6.5, s * 1.15, 0.6, 'emit_red', w=0.3, h=0.16, face=1)
        mirror(b, -6.35, s * W / 2, 2.1, s)
    for x in (-6.5, 6.5):
        b.box((0.16, W + 0.04, 0.26), 'paint_black', at=(x + (0.07 if x > 0 else -0.07), 0, 0.22), bevel=0.04)
        b.box((0.012, 1.3, 0.16), 'emit_amber', at=(x + (0.006 if x > 0 else -0.006), 0, 2.33))
    for x in (-2.6, 2.6):
        b.box((2.2, 1.7, 0.26), 'bus_white_w', at=(x, 0, 2.95), bevel=0.08)
    fleet(b, 'SB 04', -3.95, W / 2, 0.55, size=0.22, width=0.8)
    fleet(b, 'SB 04', 4.1, W / 2, 1.75, size=0.25, key='decal_black', width=0.8)
    wipers(b, -6.5, 2.6, 1.1, -1)
    plate(b, -6.59, 0, 0.42, -1); plate(b, 6.59, 0, 0.42, 1)
    reflectors(b, (-5.8, -1.0, 1.6, 5.8), W / 2, 0.45)
    return v.done()


# (v39) the vehicles alone in the GSE atlas (their lettering and plates legible); the field's things with the lights
SMALL2 = [gse_wheel, push_tug, bag_tug, bag_cart, uld_dolly, gpu, belt_loader, catering_truck, catering_box, catering_scissor,
          fuel_truck, stairs_truck, follow_me, fire_truck, apron_bus, cone]


SMALL = [edge_light, lambda: edge_light('TaxiLight', 'emit_blue'), papi, windsock, taxi_sign, gate_house,
         flood_mast, approach_bar, localizer, glide_slope, radar, radar_head, hold_sign, blast_fence,
         lambda: thresh_light('ThreshLight', 'emit_green'), lambda: thresh_light('EndLight', 'emit_red'), inset_light,
         car_park_sign, bridge_outer, bridge_inner, bridge_cab, marshaller, marshaller_arm, heli, heli_rotor,
         heli_tail_rotor, helipad]
BIG = [terminal, tower, hangar, lambda: hangar('HangarOpen', True), fuel_farm, fire_station, cargo_shed]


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
            if ob.get('axle'):
                continue                                    # (the wheel about its axle; the lifted parts)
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

"""The highway's things, for the game: made here with blender/propkit.py (shapes, materials, a baked texture set),
exported to city/assets/roads.glb (the small things) and city/assets/roads_big.glb (the bridge's parts, the sign
gantry, the filling station's canopy: big things, on an atlas of their own so their texels stay fine).

    python blender/make_roads.py [--size 2048] [--renders DIR]

Each is modelled along x (a run of them is laid along a road by turning x to the road's way), its front toward -y
(the game's +z), standing on z = 0 at its origin, unless said otherwise:

  Barrier    a precast concrete median barrier, the F-shape, 4 m (0.81 m tall, 0.61 m at the foot): lifting slots,
             a drain slot at the foot, the joint's chamfers, a reflector on top
  GuardRail  a steel W-beam guard rail, 4 m: two galvanised C-posts, spacer blocks, the beam's bolts
  NoiseWall  a highway noise wall, 4 m: a concrete plinth, ribbed absorptive steel panels to 4.5 m, H-posts
  HwLight    a median lighting column, 12 m: base plate and bolts, a tapered galvanised pole, two arms, LED heads
  WallSeg    a precast retaining wall panel of the bridge's approach fill, 4 m by 1 m (the game stretches it to the
             fill's height): a formliner pattern of vertical flutes, a coping on top
  SpeedBump  a rubber speed bump across a lane, 3.6 m: modules alternately yellow and black, end caps
  FuelPump   a filling station island: a concrete curb island, a dispenser (four nozzles, displays), bollards
  PriceSign  a filling station's price pylon, 7 m: a white post with the brand's teal top, three panels of LED digits
  Kiosk      the station's shop, 12 x 8 m: a glass front with a door, a canopy on posts, timber sides, an ice chest
  EVCharger  a car charger, 1.6 x 0.9 m: a post with screens both sides, plugs and cables, two bollards
  AirPost, VacuumPost, PropaneCage, BikeRack, CafeSet, FlagPoles, FlowerBed   the filling station's yard
  CarWash    (roads_big) a drive-through car wash, 14 x 7 m, open along x, its brushes inside
  ---- roads_big.glb
  DeckSeg    10 m of the overpass deck, its top (the road) at z = 0, 16 m wide (y -8..8): the slab, a box girder
             under it with sloping webs, an F-shape parapet and a steel rail along each edge, drip grooves
  Pier       an overpass pier, its cap's top at z = 5.8 (where the girder bears): a rounded column, a hammerhead
             cap 13 m across, bearings
  Gantry     a sign gantry over one carriageway (posts at x = 0 and x = 19.5): lattice posts on footings, a box
             truss at 6.6-8.2 m, a catwalk, the sign boards' frame (the game hangs the boards on its front)
  Canopy     the filling station's canopy, 24 x 14 m, 5.4 m clear: four columns, a fascia with a red band, light
             panels under it
  GasMart    a service plaza's shop, 22 x 15 m: a glass front's frame (its panes are the game's) with an open sliding door's frame in the middle (toward
             -y), a fascia with a red band (the game puts its sign on it), a canopy over the walk in front, rooftop
             units; an ice chest, a propane cage, bins and bollards out front (the shop's room: the game's)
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
    'concrete_new': ('#b9b5ac', 0.9, 0.0, 'concrete'), 'concrete_bridge': ('#a9a59d', 0.92, 0.0, 'concrete'),
    'panel_grey': ('#7d8286', 0.55, 0.3, 'galv'), 'sign_green': ('#0f6a3c', 0.45, 0.0, 'paint'),
    'plaster_white': ('#e8e5de', 0.85, 0.0, 'concrete'), 'stone_base': ('#8a8378', 0.8, 0.0, 'concrete'),
    'brand_teal': ('#0f7d74', 0.4, 0.0, 'paint'), 'brand_lime': ('#a3c93a', 0.4, 0.0, 'paint'),
    'digit_led': ('#ffd25a', 0.3, 0.0, 'plain'), 'wood_clad': ('#8a6142', 0.75, 0.0, 'wood'),
    'glass_shop': ('#5b7480', 0.08, 0.0, 'plain'), 'soffit_white': ('#f2f1ec', 0.6, 0.0, 'plain'),
    'brush_blue': ('#2f6fc0', 0.8, 0.0, 'plastic'), 'brush_red': ('#c8402c', 0.8, 0.0, 'plastic'),
    'tile_floor': ('#8f948f', 0.7, 0.0, 'concrete'), 'gas_blue': ('#3f74b5', 0.4, 0.2, 'paint'),
    'mesh_cage': ('#9da3a7', 0.45, 0.8, 'galv'), 'canvas_teal': ('#16857b', 0.85, 0.0, 'canvas'),
    'canvas_cream': ('#efe6cf', 0.85, 0.0, 'canvas'), 'flower_red': ('#c8323a', 0.7, 0.0, 'leaf'),
    'flower_yel': ('#e8bf2a', 0.7, 0.0, 'leaf'), 'flower_pur': ('#8a4bb0', 0.7, 0.0, 'leaf'),
    'flag_white': ('#f2f2ee', 0.8, 0.0, 'canvas'), 'flag_teal': ('#0f7d74', 0.8, 0.0, 'canvas'),
    'flag_lime': ('#a3c93a', 0.8, 0.0, 'canvas'),
})

SEG = {0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg'}


def digit(b, d, x, y, z, h, key='digit_led', t=0.012):
    """a seven-segment digit d, h tall, its foot's middle at (x, z), on a face at y"""
    w = h * 0.52; th = h * 0.12
    P = {'a': (0, h, w, th), 'g': (0, h / 2, w, th), 'd': (0, 0, w, th),
         'f': (-w / 2, h * 0.75, th, h / 2), 'b': (w / 2, h * 0.75, th, h / 2), 'e': (-w / 2, h * 0.25, th, h / 2), 'c': (w / 2, h * 0.25, th, h / 2)}
    for sgm in SEG[d]:
        dx, dz, sx, sz = P[sgm]
        b.box((sx, t, sz), key, at=(x + dx, y, z + dz - sz / 2))


def f_shape(L, key='concrete_new'):
    """The F-shape profile (y, z) extruded along x over L."""
    prof = [(-0.305, 0.0), (0.305, 0.0), (0.305, 0.075), (0.205, 0.33), (0.075, 0.81), (-0.075, 0.81), (-0.205, 0.33),
            (-0.305, 0.075)]
    return prof


def barrier():
    b = Build('Barrier')
    L = 3.98
    b.prism(f_shape(L), L, 'concrete_new', axis='x', at=(0, 0, 0), bevel=0.012)
    for x in (-1.2, 1.2):                                                       # lifting slots (dark recesses)
        b.box((0.3, 0.62, 0.06), 'concrete_dark', at=(x, 0, 0.5))
    b.box((0.5, 0.63, 0.05), 'concrete_dark', at=(0, 0, 0.0))                   # the drain slot at the foot
    b.box((0.08, 0.05, 0.06), 'reflect', at=(0, 0, 0.81))                       # a reflector on top
    b.box((0.06, 0.02, 0.05), 'reflect_red', at=(0.3, -0.06, 0.78), rot=RX(-14))
    return b.done()


def wbeam_profile():
    """The W-beam's section (y, z) as a thin closed outline, 3 mm steel, 0.31 m tall, 0.083 m deep."""
    c = [(0.0, -0.155), (-0.083, -0.105), (-0.083, -0.055), (0.0, 0.0), (-0.083, 0.055), (-0.083, 0.105), (0.0, 0.155)]
    t = 0.004
    outer = c
    inner = [(y + t, z) for (y, z) in c[::-1]]
    return outer + inner


def guard_rail():
    b = Build('GuardRail')
    for x in (-1.0, 1.0):                                                       # posts
        b.box((0.1, 0.15, 1.1), 'galv', at=(x, 0.17, -0.0))
        b.box((0.15, 0.15, 0.36), 'galv', at=(x, 0.03, 0.42))                   # the spacer block
    prof = [(y - 0.08, z + 0.6) for (y, z) in wbeam_profile()]
    b.prism(prof, 4.04, 'galv', axis='x', at=(0, 0, 0))
    for x in (-1.0, 1.0):                                                       # the beam's bolts
        for z in (0.55, 0.65):
            b.cyl(0.013, 0.013, 0.02, 'steel', at=(x, -0.165, z), rot=RX(90), segs=8)
    return b.done()


def noise_wall():
    b = Build('NoiseWall')
    b.box((4.0, 0.3, 0.6), 'concrete_new', at=(0, 0, 0), bevel=0.01)             # plinth
    for x in (-2.0, ):                                                          # one H-post a panel (the next is next door)
        b.box((0.2, 0.2, 4.6), 'galv', at=(x, 0, 0))
        b.box((0.26, 0.04, 4.6), 'galv', at=(x, -0.1, 0)); b.box((0.26, 0.04, 4.6), 'galv', at=(x, 0.1, 0))
    for k in range(4):                                                          # four absorptive panels, ribbed
        z0 = 0.6 + k * 0.97
        b.box((3.8, 0.12, 0.95), 'panel_grey', at=(0, 0, z0))
        for r in range(6):
            b.box((3.8, 0.02, 0.05), 'galv', at=(0, -0.07, z0 + 0.1 + r * 0.15))
    b.box((4.0, 0.16, 0.06), 'galv', at=(0, 0, 4.5))                            # cap
    return b.done()


def hw_light():
    b = Build('HwLight')
    b.box((0.5, 0.5, 0.04), 'galv', at=(0, 0, 0))
    for (x, y) in ((-0.18, -0.18), (0.18, -0.18), (-0.18, 0.18), (0.18, 0.18)):
        b.cyl(0.018, 0.018, 0.08, 'steel', at=(x, y, 0.0), segs=6)
    b.cyl(0.11, 0.06, 12.0, 'galv', at=(0, 0, 0.04), segs=16, caps=True)
    for s in (-1, 1):                                                           # two arms, rising a little
        pts = [(0, 0, 11.4), (0, s * 1.2, 11.6), (0, s * 2.4, 11.75)]
        b.tube(pts, 0.04, 'galv', segs=8, bend=0.3)
        b.box((0.32, 0.62, 0.09), 'paint_grey', at=(0, s * 2.55, 11.68), bevel=0.02)
        b.box((0.26, 0.5, 0.02), 'plastic_white', at=(0, s * 2.55, 11.665))
    return b.done()


def wall_seg():
    b = Build('WallSeg')
    b.box((4.0, 0.3, 1.0), 'concrete_bridge', at=(0, 0, 0))
    for k in range(10):                                                         # the formliner's flutes
        x = -1.8 + k * 0.4
        b.box((0.08, 0.02, 0.96), 'concrete_dark', at=(x, -0.16, 0.0))
    b.box((0.03, 0.31, 1.0), 'concrete_dark', at=(-1.99, 0, 0))                 # the joint
    return b.done()


def speed_bump():
    b = Build('SpeedBump')
    prof = [(-0.45, 0.0), (0.45, 0.0), (0.3, 0.035), (0.12, 0.055), (-0.12, 0.055), (-0.3, 0.035)]
    for k in range(7):
        x = -1.8 + 0.5 * k + 0.25
        b.prism(prof, 0.49, 'paint_yellow' if k % 2 == 0 else 'rubber', axis='x', at=(x, 0, 0), bevel=0.006)
    for x in (-1.85, 1.85):                                                     # end caps
        b.prism([(y * 0.9, z * 0.9) for (y, z) in prof], 0.1, 'rubber', axis='x', at=(x, 0, 0))
    return b.done()


def fuel_pump():
    b = Build('FuelPump')
    b.box((4.2, 1.3, 0.18), 'concrete_new', at=(0, 0, 0), bevel=0.04)             # the island
    b.box((1.1, 0.55, 0.12), 'paint_grey', at=(0, 0, 0.18))
    b.box((1.0, 0.5, 1.75), 'plastic_white', at=(0, 0, 0.3), bevel=0.03)          # the dispenser
    b.box((1.02, 0.52, 0.35), 'brand_teal', at=(0, 0, 1.75), bevel=0.02)          # its head
    b.box((1.04, 0.54, 0.06), 'brand_lime', at=(0, 0, 1.72))
    b.box((0.9, 0.4, 0.5), 'soffit_white', at=(0, 0, 2.1), bevel=0.03)            # (the pump number's lit box)
    for s in (-1, 1):
        digit(b, 3 if s < 0 else 4, 0, s * 0.205, 2.18, 0.32, key='brand_teal')
        b.box((0.24, 0.02, 0.18), 'glass_dark', at=(0.32, s * 0.26, 1.0))          # (the card reader, its keypad)
        b.box((0.16, 0.022, 0.1), 'alu', at=(0.32, s * 0.262, 0.85))
    for s in (-1, 1):
        y = s * 0.26
        b.box((0.5, 0.02, 0.32), 'glass_dark', at=(0, y, 1.3))                    # displays
        b.box((0.62, 0.02, 0.12), 'brand_teal', at=(0, y, 0.5))
        for k, dg in enumerate((5, 8)):
            digit(b, dg, -0.12 + k * 0.14, y + s * 0.012, 1.38, 0.12)
        for k, x in enumerate((-0.35, -0.12, 0.12, 0.35)):                        # nozzles in their holsters, hoses
            b.box((0.08, 0.06, 0.16), ('paint_green', 'paint_yellow', 'paint_black', 'paint_blue')[k], at=(x, y + s * 0.03, 0.95))
            b.tube([(x, y + s * 0.05, 1.0), (x, y + s * 0.18, 1.2), (x * 1.3, y + s * 0.2, 1.75)], 0.018, 'rubber', segs=6, bend=0.12)
    for x in (-1.9, 1.9):                                                       # bollards at the island's ends
        b.cyl(0.08, 0.08, 1.0, 'paint_yellow', at=(x, 0, 0.18), segs=12)
        b.cyl(0.081, 0.081, 0.12, 'paint_black', at=(x, 0, 0.75), segs=12, caps=False)
    return b.done()


def price_sign():
    b = Build('PriceSign')
    b.box((0.8, 0.8, 0.4), 'concrete_new', at=(0, 0, 0))
    b.box((2.2, 0.5, 6.6), 'plastic_white', at=(0, 0, 0.4), bevel=0.04)
    b.box((2.24, 0.54, 1.4), 'brand_teal', at=(0, 0, 5.6), bevel=0.03)
    b.box((2.26, 0.56, 0.16), 'brand_lime', at=(0, 0, 5.5))
    prices = ((7, 4, 2), (7, 8, 9), (8, 1, 5))                                     # (the litre's price: x.xx shekels)
    for k in range(3):                                                          # price panels, both faces
        z = 1.2 + k * 1.3
        for s in (-1, 1):
            b.box((1.8, 0.03, 1.0), 'glass_dark', at=(0, s * 0.26, z))
            b.box((0.5, 0.02, 0.85), ('paint_green', 'paint_yellow', 'paint_blue')[k], at=(-0.6, s * 0.275, z + 0.07))
            for j, dg in enumerate(prices[k]):
                digit(b, dg, -0.05 + j * 0.36 + (0.06 if j else 0), s * 0.283, z + 0.2, 0.6)
            b.box((0.07, 0.012, 0.07), 'digit_led', at=(0.17, s * 0.283, z + 0.17))      # (the decimal point)
    return b.done()


def kiosk():
    b = Build('Kiosk')
    W, D, H = 12.0, 8.0, 3.8
    b.box((W, D, 0.25), 'concrete_new', at=(0, 0, 0))                             # slab
    b.box((W, 0.25, H), 'plastic_white', at=(0, D / 2 - 0.12, 0.25))             # back wall
    for x in (-W / 2 + 0.12, W / 2 - 0.12):                                     # side walls
        b.box((0.25, D, H), 'plastic_white', at=(x, 0, 0.25))
    b.box((W, 0.3, 0.9), 'plastic_white', at=(0, -D / 2 + 0.15, 0.25 + H - 0.9))  # over the glass
    for k in range(6):                                                          # glass front, mullions
        x = -W / 2 + 0.25 + k * (W - 0.5) / 6
        b.box(((W - 0.5) / 6 - 0.08, 0.04, H - 0.9), 'glass_dark', at=(x + (W - 0.5) / 12, -D / 2 + 0.2, 0.25))
        b.box((0.08, 0.1, H - 0.9), 'alu', at=(x, -D / 2 + 0.2, 0.25))
    b.box((W, D, 0.3), 'paint_grey', at=(0, 0, 0.25 + H))                         # roof
    b.box((W + 0.3, D + 0.3, 0.6), 'plastic_white', at=(0, 0, 0.25 + H + 0.1))    # parapet band
    b.box((W + 0.32, 0.05, 0.3), 'brand_teal', at=(0, -D / 2 - 0.15, H + 0.5))  # the brand band
    b.box((W + 0.33, 0.05, 0.07), 'brand_lime', at=(0, -D / 2 - 0.16, H + 0.45))
    b.box((W, 2.0, 0.18), 'soffit_white', at=(0, -D / 2 - 1.0, 3.2))              # canopy over the front
    for x in (-W / 2 + 0.3, W / 2 - 0.3):
        b.box((0.12, 0.12, 2.95), 'alu', at=(x, -D / 2 - 1.85, 0.25))            # its posts
    for x in (-W / 2 + 0.02, W / 2 - 0.02):                                     # timber cladding at the sides
        b.box((0.06, D - 0.6, 2.4), 'wood_clad', at=(x, 0.3, 0.6))
    b.box((W - 0.6, 0.06, 2.4), 'wood_clad', at=(0, D / 2 + 0.02, 0.6))
    for k in range(2):
        b.box((1.1, 0.05, 1.0), 'glass_shop', at=(-2.5 + k * 5, D / 2 + 0.05, 1.5))  # back windows
    b.box((1.0, 0.7, 0.9), 'plastic_white', at=(W / 2 - 1.3, -D / 2 - 0.5, 0.25), bevel=0.03)  # ice chest
    b.box((1.02, 0.72, 0.12), 'brand_teal', at=(W / 2 - 1.3, -D / 2 - 0.5, 1.15))
    for x in (-3.0, 2.5):
        b.box((1.0, 0.7, 0.6), 'galv', at=(x, 1.0, H + 0.55))                    # AC units
    b.box((1.4, 0.05, 2.3), 'alu', at=(-3.4, -D / 2 + 0.17, 0.25))              # the door's frame
    return b.done()


def ev_charger():
    b = Build('EVCharger')
    b.box((1.6, 0.9, 0.15), 'concrete_new', at=(0, 0, 0), bevel=0.03)              # the plinth
    b.box((0.55, 0.32, 1.65), 'plastic_white', at=(0, 0, 0.15), bevel=0.04)         # the post
    b.box((0.57, 0.34, 0.3), 'brand_teal', at=(0, 0, 1.55), bevel=0.03)
    b.box((0.58, 0.35, 0.05), 'brand_lime', at=(0, 0, 1.5))
    for s in (-1, 1):
        y = s * 0.165
        b.box((0.36, 0.015, 0.26), 'glass_dark', at=(0, y, 1.12))                  # the screen
        b.box((0.3, 0.012, 0.04), 'digit_led', at=(0, y + s * 0.006, 1.3))
        b.box((0.12, 0.06, 0.16), 'paint_black', at=(0.16, y + s * 0.03, 0.8))     # the plug in its holster
        b.tube([(0.16, y + s * 0.06, 0.8), (0.28, y + s * 0.2, 0.45), (0.2, y + s * 0.12, 0.2),
                (0.0, y + s * 0.05, 0.35)], 0.02, 'rubber', segs=6, bend=0.15)
    for x in (-0.7, 0.7):                                                       # bollards
        b.cyl(0.07, 0.07, 0.9, 'paint_yellow', at=(x, 0, 0.15), segs=12)
        b.cyl(0.071, 0.071, 0.1, 'paint_black', at=(x, 0, 0.7), segs=12, caps=False)
    return b.done()


def car_wash():
    """A drive-through car wash, 14 x 7 m, open at both ends (along x): a steel frame clad in teal and white panels,
    the gantry's two big brushes (one blue, one red) inside, a tiled floor with a drain, the brand's band, a pay
    terminal at the way in."""
    b = Build('CarWash')
    L, W, H = 14.0, 7.0, 4.6
    b.box((L, W, 0.1), 'tile_floor', at=(0, 0, 0))
    b.box((L - 1.0, 0.3, 0.02), 'iron', at=(0, 0, 0.1))                           # the drain's grating
    for sy in (-1, 1):
        b.box((L, 0.2, H), 'plaster_white', at=(0, sy * (W / 2 - 0.1), 0.1))
        b.box((L + 0.1, 0.22, 0.6), 'brand_teal', at=(0, sy * (W / 2 - 0.1), H - 0.6))
        b.box((L + 0.12, 0.23, 0.1), 'brand_lime', at=(0, sy * (W / 2 - 0.1), H - 0.75))
        for k in range(4):                                                         # windows high up
            b.box((1.8, 0.05, 0.6), 'glass_shop', at=(-4.5 + k * 3.0, sy * (W / 2 + 0.01), 2.6))
        for x in (-1, 1):
            b.box((0.3, 0.3, H), 'brand_teal', at=(x * (L / 2 - 0.15), sy * (W / 2 - 0.15), 0.1))
    b.box((L + 0.4, W + 0.4, 0.35), 'plaster_white', at=(0, 0, H + 0.1))          # the roof
    b.box((L + 0.42, W + 0.42, 0.08), 'brand_teal', at=(0, 0, H + 0.4))
    b.box((0.4, W - 0.6, 0.4), 'galv', at=(1.0, 0, 3.4))                          # the gantry and its brushes
    for sy in (-1, 1):
        b.box((0.3, 0.3, 3.3), 'galv', at=(1.0, sy * (W / 2 - 0.6), 0.1))
        b.cyl(0.55, 0.55, 2.4, 'brush_blue' if sy < 0 else 'brush_red', at=(1.0, sy * 1.7, 0.6), segs=16)
    b.cyl(0.5, 0.5, W - 2.2, 'brush_blue', at=(1.0, 0, 2.8), rot=RX(90), segs=16)
    b.box((0.5, 0.4, 1.4), 'plastic_white', at=(-L / 2 - 1.4, -W / 2 + 0.6, 0.0), bevel=0.03)   # the pay terminal
    b.box((0.4, 0.05, 0.3), 'glass_dark', at=(-L / 2 - 1.4, -W / 2 + 0.38, 1.0))
    b.box((0.52, 0.42, 0.2), 'brand_teal', at=(-L / 2 - 1.4, -W / 2 + 0.6, 1.4))
    return b.done()


def air_post():
    """The air and water post: a teal pillar with a gauge, two hoses on reels, a small concrete island."""
    b = Build('AirPost')
    b.box((1.4, 0.8, 0.15), 'concrete_new', at=(0, 0, 0), bevel=0.03)
    b.box((0.45, 0.35, 1.5), 'brand_teal', at=(0, 0, 0.15), bevel=0.03)
    b.box((0.47, 0.37, 0.08), 'brand_lime', at=(0, 0, 1.3))
    for sx in (-1, 1):
        b.cyl(0.13, 0.13, 0.06, 'paint_black', at=(sx * 0.255, 0, 1.0), rot=RY(90), segs=14)    # the reels
        b.tube([(sx * 0.28, 0, 0.9), (sx * 0.45, -0.1, 0.5), (sx * 0.35, -0.25, 0.3)], 0.015, 'rubber', segs=5, bend=0.12)
    b.cyl(0.07, 0.07, 0.02, 'plastic_white', at=(0, -0.18, 1.1), rot=RX(90), segs=14)              # the gauge
    for x in (-0.6, 0.6):
        b.cyl(0.07, 0.07, 0.8, 'paint_yellow', at=(x, 0, 0.15), segs=10)
    return b.done()


def vacuum_post():
    """A coin vacuum post: a round drum on a pillar, its hose hanging from a boom."""
    b = Build('VacuumPost')
    b.box((0.9, 0.9, 0.12), 'concrete_new', at=(0, 0, 0))
    b.cyl(0.32, 0.32, 0.9, 'brand_teal', at=(0, 0, 0.12), segs=18)
    b.cyl(0.33, 0.33, 0.08, 'brand_lime', at=(0, 0, 0.95), segs=18)
    b.cyl(0.07, 0.07, 1.6, 'galv', at=(0, 0, 1.03), segs=10)
    b.box((1.2, 0.08, 0.08), 'galv', at=(0.5, 0, 2.55))
    b.tube([(1.05, 0, 2.5), (1.15, 0, 1.6), (0.6, 0, 1.2), (0.35, -0.1, 1.05)], 0.035, 'rubber', segs=6, bend=0.15)
    b.box((0.2, 0.02, 0.3), 'glass_dark', at=(0, -0.33, 0.55))
    return b.done()


def propane_cage():
    """The gas-cylinder cage beside a shop: a galvanised mesh cage, its door, twelve blue cylinders in two rows."""
    b = Build('PropaneCage')
    b.box((2.2, 0.9, 0.08), 'concrete_new', at=(0, 0, 0))
    for k in range(6):
        for j in range(2):
            b.cyl(0.15, 0.15, 0.55, 'gas_blue', at=(-0.85 + k * 0.34, -0.18 + j * 0.36, 0.08), segs=12)
            b.cyl(0.05, 0.05, 0.08, 'galv', at=(-0.85 + k * 0.34, -0.18 + j * 0.36, 0.63), segs=8)
    for x in (-1.05, 1.05):
        for y in (-0.42, 0.42):
            b.box((0.04, 0.04, 1.4), 'galv', at=(x, y, 0.08))
    b.box((2.14, 0.84, 0.03), 'galv', at=(0, 0, 1.48))
    for y in (-0.43, 0.43):
        for z in (0.12, 0.75, 1.42):
            b.box((2.1, 0.03, 0.03), 'galv', at=(0, y, z))
        for k in range(13):
            b.box((0.018, 0.018, 1.32), 'mesh_cage', at=(-0.96 + k * 0.16, y, 0.12))
    for x in (-1.06, 1.06):
        for z in (0.12, 0.75, 1.42):
            b.box((0.03, 0.84, 0.03), 'galv', at=(x, 0, z))
        for k in range(5):
            b.box((0.018, 0.018, 1.32), 'mesh_cage', at=(x, -0.32 + k * 0.16, 0.12))
    b.box((0.7, 0.02, 0.25), 'gas_blue', at=(0, -0.45, 1.15))
    return b.done()


def bike_rack():
    """A row of five steel hoops for bicycles."""
    b = Build('BikeRack')
    for k in range(5):
        x = -1.6 + k * 0.8
        b.tube([(x, -0.3, 0), (x, -0.3, 0.6), (x, -0.2, 0.75), (x, 0.2, 0.75), (x, 0.3, 0.6), (x, 0.3, 0)], 0.025, 'galv', segs=6, bend=0.08)
    return b.done()


def cafe_set():
    """A café table on the terrace: a round table, four chairs, a parasol in the brand's teal."""
    b = Build('CafeSet')
    b.cyl(0.35, 0.35, 0.03, 'wood_clad', at=(0, 0, 0.72), segs=18)
    b.cyl(0.03, 0.03, 0.72, 'iron', at=(0, 0, 0), segs=8)
    b.cyl(0.25, 0.25, 0.02, 'iron', at=(0, 0, 0), segs=12)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        x, y = math.cos(a) * 0.62, math.sin(a) * 0.62
        b.box((0.42, 0.42, 0.03), 'wood_clad', at=(x, y, 0.44), rot=RZ(math.degrees(a)))
        for dx in (-0.18, 0.18):
            for dy in (-0.18, 0.18):
                b.box((0.025, 0.025, 0.44), 'iron', at=(x + dx, y + dy, 0))
        bx, by = math.cos(a) * 0.82, math.sin(a) * 0.82
        b.box((0.42, 0.03, 0.4), 'wood_clad', at=(bx, by, 0.5), rot=RZ(math.degrees(a) + 90))
    b.cyl(0.025, 0.025, 2.4, 'alu', at=(0, 0, 0.75), segs=8)
    b.cyl(1.4, 0.05, 0.45, 'canvas_teal', at=(0, 0, 2.6), segs=8)
    b.cyl(1.42, 1.42, 0.08, 'canvas_teal', at=(0, 0, 2.55), segs=8, caps=False)
    return b.done()


def flag_poles():
    """Three flagpoles in a row, 9 m, each with a plain flag (white, teal, lime: the brand's, no emblem)."""
    b = Build('FlagPoles')
    b.box((5.0, 1.0, 0.2), 'concrete_new', at=(0, 0, 0), bevel=0.03)
    for k, key in enumerate(('flag_white', 'flag_teal', 'flag_lime')):
        x = -1.8 + k * 1.8
        b.cyl(0.06, 0.04, 9.0, 'alu', at=(x, 0, 0.2), segs=10)
        b.ball(0.07, 'alu', at=(x, 0, 9.25))
        pts = [(x + 0.04, 0, 8.9), (x + 0.45, 0.1, 8.9), (x + 0.9, -0.04, 8.9), (x + 1.35, 0.08, 8.9)]
        for j in range(len(pts) - 1):
            (x0, y0, z0), (x1, y1, z1) = pts[j], pts[j + 1]
            b.prism([(0, 0), (x1 - x0, 0), (x1 - x0, -1.1), (0, -1.1)], 0.02, key, axis='y', at=(x0, (y0 + y1) / 2, z0))
    return b.done()


def flower_bed():
    """A raised flower bed, 4 x 1.5 m: a timber-faced kerb, earth, three bands of flowers and low shrubs."""
    b = Build('FlowerBed')
    b.box((4.0, 1.5, 0.45), 'wood_clad', at=(0, 0, 0))
    b.box((3.8, 1.3, 0.05), 'soil', at=(0, 0, 0.42))
    import random
    R = random.Random(7)
    for k in range(34):
        x, y = R.uniform(-1.75, 1.75), R.uniform(-0.55, 0.55)
        key = ('flower_red', 'flower_yel', 'flower_pur')[int((x + 2) / 1.34) % 3]
        b.ball(R.uniform(0.09, 0.15), key, at=(x, y, 0.55), scale=(1, 1, 0.7), sub=1)
    for x in (-1.6, 0, 1.6):
        b.ball(0.3, 'leaf', at=(x, 0.3, 0.68), scale=(1, 1, 0.8), sub=2, noise=0.05, seed=int(x * 10) + 20)
    return b.done()


def deck_seg():
    b = Build('DeckSeg')
    L = 10.0
    b.box((L, 16.0, 0.3), 'concrete_bridge', at=(0, 0, -0.3))                    # the slab (the road is the game's)
    girder = [(-5.6, -0.3), (5.6, -0.3), (4.4, -1.65), (-4.4, -1.65)]
    b.prism(girder, L, 'concrete_bridge', axis='x', at=(0, 0, 0))
    for s in (-1, 1):
        b.box((L, 0.04, 0.03), 'concrete_dark', at=(0, s * 7.3, -0.33))          # drip grooves
        prof = [(y + s * 7.65, z) for (y, z) in f_shape(L)]
        prof = [(s * 0.0 + y, z) for (y, z) in prof]
        b.prism(prof, L, 'concrete_bridge', axis='x', at=(0, 0, 0))              # parapet
        b.box((L, 0.06, 0.06), 'galv', at=(0, s * 7.65, 1.05))                   # rail
        for k in range(5):
            b.box((0.06, 0.06, 0.25), 'galv', at=(-L / 2 + 1 + k * 2, s * 7.65, 0.81))
    return b.done()


def pier():
    b = Build('Pier')
    b.lathe([(0.0, 0.0), (1.0, 0.0), (1.0, 4.6), (0.0, 4.6)], 'concrete_bridge', segs=24)    # column
    b.box((1.2, 2.4, 4.6), 'concrete_bridge', at=(0, 0, 0))
    cap = [(-6.5, 4.9), (6.5, 4.9), (6.5, 5.8), (-6.5, 5.8), ]
    b.prism([(-6.5, 5.3), (-1.2, 4.6), (1.2, 4.6), (6.5, 5.3), (6.5, 5.8), (-6.5, 5.8)], 2.0, 'concrete_bridge', axis='x')
    for y in (-3.6, 3.6):
        b.box((0.6, 0.6, 0.12), 'rubber', at=(0, y, 5.8))
    return b.done()


def gantry():
    b = Build('Gantry')
    S = 19.5
    for x in (0.0, S):
        b.box((1.0, 1.0, 0.5), 'concrete_new', at=(x, 0, 0))
        for (dx, dy) in ((-0.3, -0.3), (0.3, -0.3), (-0.3, 0.3), (0.3, 0.3)):   # a four-chord lattice post
            b.cyl(0.07, 0.07, 8.3, 'galv', at=(x + dx, dy, 0.5), segs=10)
        for k in range(9):
            z = 0.9 + k * 0.85
            b.tube([(x - 0.3, -0.3, z), (x + 0.3, -0.3, z + 0.42), (x - 0.3, -0.3, z + 0.84)], 0.03, 'galv', segs=6, bend=0.01)
            b.tube([(x - 0.3, 0.3, z), (x + 0.3, 0.3, z + 0.42), (x - 0.3, 0.3, z + 0.84)], 0.03, 'galv', segs=6, bend=0.01)
    for (y, z) in ((-0.5, 6.6), (0.5, 6.6), (-0.5, 8.2), (0.5, 8.2)):           # the box truss's chords
        b.tube([(-0.5, y, z), (S + 0.5, y, z)], 0.09, 'galv', segs=10)
    n = 16
    for k in range(n):                                                          # its diagonals
        x0, x1 = S * k / n, S * (k + 1) / n
        for y in (-0.5, 0.5):
            b.tube([(x0, y, 6.6), (x1, y, 8.2)], 0.035, 'galv', segs=6)
        b.tube([(x0, -0.5, 6.6), (x0, 0.5, 6.6)], 0.03, 'galv', segs=6)
        b.tube([(x0, -0.5, 8.2), (x0, 0.5, 8.2)], 0.03, 'galv', segs=6)
    b.box((S, 0.8, 0.04), 'galv', at=(S / 2, 1.0, 6.55))                         # the catwalk behind
    b.box((S, 0.04, 0.9), 'galv', at=(S / 2, 1.42, 6.6))
    for x in (3.0, 9.75, 16.5):                                                 # the boards' frames (boards: the game)
        b.box((0.12, 0.12, 2.9), 'galv', at=(x - 2.6, -0.65, 5.75))
        b.box((0.12, 0.12, 2.9), 'galv', at=(x + 2.6, -0.65, 5.75))
    return b.done()


def canopy():
    b = Build('Canopy')
    W, D, H = 24.0, 14.0, 5.4
    for x in (-7.0, 7.0):
        for y in (-3.5, 3.5):
            b.box((0.6, 0.6, H), 'plastic_white', at=(x, y, 0), bevel=0.05)
            b.box((0.72, 0.72, 1.1), 'stone_base', at=(x, y, 0), bevel=0.02)
            b.box((0.62, 0.62, 0.25), 'brand_teal', at=(x, y, H - 0.5))
    b.box((W, D, 0.4), 'paint_grey', at=(0, 0, H))
    b.box((W, D, 0.04), 'soffit_white', at=(0, 0, H - 0.04))                     # the soffit
    for x in (-9, -3, 3, 9):
        for y in (-4.5, 0, 4.5):
            b.box((1.6, 0.6, 0.03), 'emit_warm', at=(x, y, H - 0.06))           # light panels
    for s in (-1, 1):                                                           # fascia, a red band in it
        b.box((W + 0.2, 0.15, 1.2), 'plastic_white', at=(0, s * (D / 2 + 0.05), H - 0.2))
        b.box((W + 0.22, 0.16, 0.42), 'brand_teal', at=(0, s * (D / 2 + 0.05), H + 0.15))
        b.box((W + 0.22, 0.165, 0.1), 'brand_lime', at=(0, s * (D / 2 + 0.05), H + 0.62))
        b.box((W + 0.2, 0.14, 0.05), 'emit_warm', at=(0, s * (D / 2 + 0.06), H - 0.22))   # (a lit strip along its foot)
    for s in (-1, 1):
        b.box((0.15, D + 0.2, 1.2), 'plastic_white', at=(s * (W / 2 + 0.05), 0, H - 0.2))
        b.box((0.16, D + 0.22, 0.42), 'brand_teal', at=(s * (W / 2 + 0.05), 0, H + 0.15))
        b.box((0.165, D + 0.22, 0.1), 'brand_lime', at=(s * (W / 2 + 0.05), 0, H + 0.62))
    return b.done()


def gas_mart():
    """The service plaza's shop: 22 x 15 m, its front (glass, the door's opening in the middle) toward -y at
    y = -7.5, a walk in front of it; the room inside is the game's (its floor at z = 0.15)."""
    b = Build('GasMart')
    W, D, H = 22.0, 15.0, 4.6
    b.box((W, D, 0.14), 'concrete_new', at=(0, 0, 0))                              # the slab (the shop's floor: 0.15)
    b.box((W + 1.0, 3.2, 0.15), 'concrete_new', at=(0, -D / 2 - 1.6, 0), bevel=0.03)   # the walk in front
    b.box((W, 0.3, H), 'plaster_white', at=(0, D / 2 - 0.15, 0))                   # back wall
    for x in (-W / 2 + 0.15, W / 2 - 0.15):                                        # side walls
        b.box((0.3, D, H), 'plaster_white', at=(x, 0, 0))
    # (the sides and the back: a timber-clad band, windows, a service door and its lamp, wall lamps)
    for sx in (-1, 1):
        X = sx * (W / 2 + 0.01)
        b.box((0.03, D - 1.0, 1.1), 'wood_clad', at=(X, 0, 0.15))
        for k in range(13):
            b.box((0.035, 0.03, 1.1), 'iron', at=(X, -D / 2 + 1.0 + k * (D - 2.0) / 12, 0.15))
        for y in (-3.5, 1.5):
            b.box((0.04, 2.6, 1.3), 'alu', at=(X, y, 1.55))
            b.box((0.05, 2.4, 1.1), 'glass_shop', at=(X, y, 1.65))
        b.box((0.06, 0.2, 0.2), 'paint_black', at=(X, 5.0, 3.0))
        b.box((0.07, 0.16, 0.05), 'emit_warm', at=(X, 5.0, 2.98))
    b.box((W - 1.0, 0.03, 1.1), 'wood_clad', at=(0, D / 2 + 0.01, 0.15))
    b.box((1.1, 0.06, 2.2), 'paint_grey', at=(6.0, D / 2 + 0.02, 0.15))
    b.box((0.25, 0.08, 0.15), 'emit_warm', at=(6.0, D / 2 + 0.03, 2.6))
    for x in (-6.0, 0.0):
        b.box((2.4, 0.04, 1.0), 'alu', at=(x, D / 2 + 0.02, 1.7))
        b.box((2.2, 0.05, 0.8), 'glass_shop', at=(x, D / 2 + 0.03, 1.8))
    b.box((W, 0.3, 0.45), 'stone_base', at=(0, -D / 2 + 0.15, 0))                  # the front's riser
    for x in (-W / 2, W / 2):                                                      # its corner piers
        b.box((0.9, 0.5, H), 'stone_base', at=(x - 0.45 * (1 if x > 0 else -1), -D / 2 + 0.25, 0))
    n = 8                                                                          # the glass front, mullions
    x0, x1 = -W / 2 + 0.9, W / 2 - 0.9
    for k in range(n + 1):
        x = x0 + k * (x1 - x0) / n
        if abs(x) > 1.05:
            b.box((0.09, 0.14, 2.85), 'alu', at=(x, -D / 2 + 0.2, 0.45))
    # (the panes themselves are the game's: clear glass, the shop's room seen through it)
    for x in (-1.05, 1.05):                                                        # the door's frame (sliding: open)
        b.box((0.12, 0.2, 2.6), 'alu', at=(x, -D / 2 + 0.2, 0.15))
    b.box((2.22, 0.2, 0.14), 'alu', at=(0, -D / 2 + 0.2, 2.75))
    b.box((2.2, 0.05, 0.12), 'alu', at=(0, -D / 2 + 0.06, 2.9))                    # the door's track box
    b.box((W, 0.3, 0.12), 'alu', at=(0, -D / 2 + 0.2, 3.3))                        # transom
    b.box((W + 0.4, 0.5, H - 3.42 + 0.5), 'plaster_white', at=(0, -D / 2 + 0.05, 3.42))   # fascia over the glass
    b.box((W + 0.42, 0.52, 0.32), 'brand_teal', at=(0, -D / 2 + 0.05, 3.55))        # its band (the sign: the game's)
    b.box((W + 0.44, 0.54, 0.08), 'brand_lime', at=(0, -D / 2 + 0.05, 3.48))
    b.box((W + 0.6, 3.0, 0.22), 'plaster_white', at=(0, -D / 2 - 1.3, 3.2))        # the canopy over the walk
    for x in (-6.0, 6.0):
        b.box((0.9, 0.04, 0.05), 'emit_warm', at=(x, -D / 2 - 1.3, 3.17))
    b.box((W, D, 0.3), 'paint_grey', at=(0, 0, H))                                 # roof
    b.box((W + 0.2, 0.2, 0.6), 'plaster_white', at=(0, D / 2 - 0.1, H))           # parapets
    for x in (-W / 2 - 0.1, W / 2 + 0.1):
        b.box((0.2, D, 0.6), 'plaster_white', at=(x, 0, H))
    for (x, y) in ((-5.0, 2.0), (2.0, 3.5), (6.5, 1.0)):                          # rooftop units
        b.box((2.0, 1.4, 1.1), 'galv', at=(x, y, H + 0.3), bevel=0.04)
        b.box((1.6, 0.05, 0.7), 'iron', at=(x, y - 0.72, H + 0.5))
    # out front: an ice chest, a propane cage, bins, bollards
    b.box((1.6, 0.8, 1.1), 'plastic_white', at=(-7.5, -D / 2 - 0.9, 0.15), bevel=0.05)
    b.box((1.62, 0.82, 0.25), 'paint_blue', at=(-7.5, -D / 2 - 0.9, 1.0))
    b.box((1.2, 0.8, 1.6), 'galv', at=(7.6, -D / 2 - 0.9, 0.15))
    for k in range(4):
        b.cyl(0.15, 0.15, 0.7, 'paint_white', at=(7.3 + (k % 2) * 0.55, -D / 2 - 0.75 - (k // 2) * 0.35, 0.2), segs=12)
    for x in (-4.0, 4.0):
        b.cyl(0.28, 0.25, 0.95, 'plastic_grey', at=(x, -D / 2 - 0.55, 0.15), segs=16)
    for x in (-10.0, -5.5, 5.5, 10.0):
        b.cyl(0.11, 0.11, 1.0, 'paint_yellow', at=(x, -D / 2 - 3.0, 0.15), segs=12)
    return b.done()


SMALL = [barrier, guard_rail, noise_wall, hw_light, wall_seg, speed_bump, fuel_pump, price_sign, kiosk, ev_charger, air_post,
         vacuum_post, propane_cage, bike_rack, cafe_set, flag_poles, flower_bed]
BIG = [deck_seg, pier, gantry, canopy, gas_mart, car_wash]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name, fns in (('Roads', SMALL), ('RoadsBig', BIG)):
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob)
        obs = [fn() for fn in fns]
        for ob in obs:
            co = [v.co.z for v in ob.data.vertices]
            if ob.name != 'DeckSeg':
                assert min(co) > -0.006, (ob.name, 'below the ground', min(co))
        out = os.path.abspath(os.path.join(OUT, 'roads.glb' if name == 'Roads' else 'roads_big.glb'))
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

"""The highway's heavy traffic, for the game: made with blender/propkit.py, exported to city/assets/trucks.glb.

    python blender/make_trucks.py [--size 2048] [--renders DIR]

Original designs (no makers' names or marks), North-American style: a long-nose tractor pulls a 53-foot trailer
(the game turns the trailer about its kingpin, so the rig bends through the curves). Every model stands on
z = 0, its front toward -y (the game's +z), its origin where it turns:

  Tractor_A/B/C  a conventional sleeper tractor (red, white, dark blue): a long hood with a chrome grille, a
                 cab and a raised-roof sleeper, fairings, chrome fuel tanks, twin exhaust stacks, mirrors, a
                 steer axle and a drive tandem; its origin the tandem's centre, the fifth wheel 0.3 m ahead of it
  Trailer_A      a 53' dry van, white, side skirts, landing gear, a rear tandem, the swing doors' hinges and bars;
                 its origin the kingpin (1.0 m behind the trailer's front)
  Trailer_B      the same with a grey and blue band along its sides
  Trailer_R      a refrigerated van: a reefer unit on its front
  Tanker         a stainless fuel tank trailer: a round-ended barrel on a frame, a walkway, hose trays
  BoxTruck       a 26-foot straight truck: a cab-over-axle cab and an aluminium box; its origin the rear axle
  Coach          an intercity coach, 13.7 m: a raked windscreen, side windows, luggage bays; its origin the drive
                 axle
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
    'cab_red': ('#9f1712', 0.28, 0.0, 'paint'), 'cab_white': ('#ecebe7', 0.3, 0.0, 'paint'),
    'cab_blue': ('#1a2f57', 0.28, 0.0, 'paint'), 'van_white': ('#e6e5e0', 0.5, 0.0, 'paint'),
    'van_band': ('#2b4f86', 0.45, 0.0, 'paint'), 'van_grey': ('#8b9096', 0.45, 0.0, 'paint'),
    'tank_steel': ('#d4d7d9', 0.3, 0.8, 'brushed'), 'tyre': ('#18191b', 0.88, 0.0, 'rubber'),
    'rim': ('#b8bcbf', 0.3, 1.0, 'brushed'), 'glass_cab': ('#1d262c', 0.06, 0.0, 'plain'),
    'lamp': ('#f2efe2', 0.1, 0.0, 'plain'), 'lamp_amber': ('#e69520', 0.2, 0.0, 'plain'),
    'lamp_red': ('#a8140f', 0.2, 0.0, 'plain'), 'coach_body': ('#e9e9e6', 0.3, 0.0, 'paint'),
    'coach_band': ('#3a7b86', 0.35, 0.0, 'paint'), 'chassis': ('#202224', 0.6, 0.2, 'paint'),
    'box_alu': ('#d5d8da', 0.45, 0.6, 'galv'),
})


def wheel(b, x, y, r=0.52, w=0.3, dual=False):
    """A wheel at (x, y), turning about x: tyre, rim, hub (a dual pair: two tyres side by side)."""
    s = 1 if x > 0 else -1
    offs = [0.0, -s * (w + 0.02)] if dual else [0.0]
    for o in offs:
        b.cyl(r, r, w, 'tyre', at=(x + o - w / 2, y, r), rot=RY(90), segs=20, bevel=0.06)
    b.cyl(r * 0.62, r * 0.62, 0.02, 'rim', at=(x + s * w / 2, y, r), rot=RY(90), segs=16)
    b.cyl(r * 0.2, r * 0.14, 0.12, 'rim', at=(x + s * w / 2, y, r), rot=RY(90 * s), segs=10)


def axle_set(b, y, dual, track=0.98, r=0.52):
    for x in (-track, track):
        wheel(b, x, y, r, dual=dual)
    b.cyl(0.08, 0.08, 2 * track, 'chassis', at=(-track, y, r), rot=RY(90), segs=8)


def tractor(name, paint):
    b = Build(name)
    # the frame rails, 1.9 m from the steer axle's front to the tail
    for x in (-0.45, 0.45):
        b.box((0.12, 8.4, 0.3), 'chassis', at=(x, -2.6, 0.75))
    axle_set(b, -5.25, False, 1.02)                                                # steer axle
    axle_set(b, -0.66, True, 0.86); axle_set(b, 0.66, True, 0.86)                  # drive tandem
    b.box((2.3, 2.6, 0.1), 'chassis', at=(0, 0.0, 1.06))                           # the deck behind the cab
    b.cyl(0.85, 0.85, 0.18, 'chassis', at=(0, -0.3, 1.12), segs=24)                # fifth wheel
    for x in (-1.18, 1.18):                                                        # mud flaps, quarter fenders
        b.box((0.5, 0.03, 0.7), 'rubber', at=(x, 1.35, 0.25))
        b.box((0.55, 1.1, 0.06), 'chrome', at=(x, 0.0, 1.12))
    # the hood: a long nose, rounded, sloping down to the grille
    prof = [(-1.02, 0.95), (1.02, 0.95), (1.05, 1.75), (0.95, 2.15), (0.6, 2.3), (-0.6, 2.3), (-0.95, 2.15), (-1.05, 1.75)]
    vs = b.prism(prof, 2.35, paint, axis='y', at=(0, -6.15, 0), bevel=0.05)
    for v in vs:                                                                   # (the nose drops toward the front)
        if v.co.y < -6.5 and v.co.z > 1.6:
            v.co.z -= (-6.5 - v.co.y) * 0.22
    b.box((1.5, 0.08, 1.15), 'chrome', at=(0, -7.36, 0.95), bevel=0.02)            # grille
    for k in range(9):
        b.box((1.36, 0.02, 0.03), 'chassis', at=(0, -7.41, 1.02 + k * 0.12))
    b.box((2.5, 0.35, 0.42), 'chrome', at=(0, -7.42, 0.5), bevel=0.06)            # bumper
    for x in (-0.95, 0.95):
        b.box((0.42, 0.06, 0.2), 'lamp', at=(x, -7.33, 1.15))                     # headlamps
        b.box((0.18, 0.05, 0.12), 'lamp_amber', at=(x * 1.08, -7.3, 1.4))
        b.box((0.55, 2.1, 0.08), paint, at=(x * 1.18, -6.2, 1.2), bevel=0.03)     # front fenders
    # the cab
    b.box((2.44, 1.85, 2.45), paint, at=(0, -4.05, 0.95), bevel=0.08)
    b.box((2.2, 0.06, 0.85), 'glass_cab', at=(0, -4.97, 2.3), rot=RX(-14))         # windscreen
    for x in (-1.22, 1.22):
        b.box((0.04, 1.0, 0.7), 'glass_cab', at=(x, -4.25, 2.35))                 # side windows
        b.box((0.04, 0.85, 1.25), 'chassis', at=(x * 1.005, -3.6, 1.0))           # door seam
        b.cyl(0.03, 0.03, 0.9, 'chrome', at=(x * 1.04, -4.3, 1.1), segs=8)          # grab handles
        b.box((0.08, 0.25, 0.55), 'chrome', at=(x * 1.12, -5.0, 2.2))             # mirrors
        b.cyl(0.015, 0.015, 0.45, 'chrome', at=(x * 1.08, -5.0, 1.9), rot=RX(10), segs=6)
        b.box((0.5, 0.6, 0.06), 'chrome', at=(x * 0.95, -4.4, 0.62))              # steps
    b.box((2.36, 0.4, 0.06), 'lamp_amber', at=(0, -4.75, 3.42))                    # cab marker lamps strip
    # the sleeper and its roof fairing
    b.box((2.44, 2.0, 2.85), paint, at=(0, -2.15, 0.95), bevel=0.08)
    prof = [(-3.15, 3.38), (-1.15, 3.38), (-1.15, 3.95), (-2.5, 3.95)]
    b.prism([(y, z) for (y, z) in prof], 2.4, paint, axis='x', at=(0, 0, 0))
    for x in (-1.22, 1.22):
        b.box((0.06, 1.5, 2.3), paint, at=(x * 1.02, -0.85, 1.15))                # side extenders
        b.box((0.04, 0.4, 0.3), 'glass_cab', at=(x * 1.005, -2.0, 2.6))           # bunk window
    # fuel tanks, battery box, exhaust stacks, air cleaners
    for x in (-1.0, 1.0):
        b.cyl(0.33, 0.33, 1.4, 'chrome', at=(x, -2.45, 0.75), rot=RX(90), segs=20)
        b.cyl(0.09, 0.09, 3.0, 'chrome', at=(x * 1.12, -1.05, 1.4), segs=12)       # exhaust stacks
        b.cyl(0.11, 0.11, 0.9, 'chassis', at=(x * 1.12, -1.05, 1.7), segs=12)      # heat shields
        b.cyl(0.24, 0.24, 0.8, 'chrome', at=(x * 1.2, -5.6, 1.7), segs=16)         # air cleaners
    return b.done()


def trailer_van(name, band=None, reefer=False):
    b = Build(name)
    L, W, H = 16.15, 2.6, 4.1
    y0, y1 = -1.0, -1.0 + L
    b.box((W, L, H - 1.25), 'van_white', at=(0, y0 + L / 2, 1.25), bevel=0.04)
    for k in range(33):                                                            # the side posts / rivet lines
        y = y0 + 0.3 + k * (L - 0.6) / 32
        for x in (-W / 2, W / 2):
            b.box((0.02, 0.05, H - 1.35), 'box_alu', at=(x * 1.003, y, 1.3))
    for x in (-W / 2, W / 2):
        b.box((0.03, L, 0.12), 'box_alu', at=(x * 1.004, y0 + L / 2, 1.25))       # bottom rail
        b.box((0.03, L, 0.1), 'box_alu', at=(x * 1.004, y0 + L / 2, H - 0.1))      # top rail
        b.box((0.03, 8.0, 0.75), 'van_grey', at=(x * 0.96, y0 + 7.0, 0.45))        # side skirts
        if band:
            b.box((0.025, L - 0.4, 0.55), band, at=(x * 1.006, y0 + L / 2, 2.1))
            b.box((0.025, L - 0.4, 0.12), 'van_grey', at=(x * 1.006, y0 + L / 2, 1.85))
        for y in (y0 + 0.2, y0 + 5.0, y0 + 10.0, y1 - 0.2):                        # marker lamps
            b.box((0.03, 0.1, 0.06), 'lamp_amber' if y < y1 - 1 else 'lamp_red', at=(x * 1.006, y, 1.4))
    for x in (-0.55, 0.55):
        b.box((0.12, L - 0.5, 0.3), 'chassis', at=(x, y0 + L / 2, 0.95))           # sub frame
    for y in (12.5, 13.75):
        axle_set(b, y, True, 0.86)
    for x in (-0.9, 0.9):                                                          # landing gear
        b.box((0.14, 0.14, 1.1), 'chassis', at=(x, 2.5, 0.15))
        b.box((0.28, 0.28, 0.05), 'chassis', at=(x, 2.5, 0.12))
    # the rear: swing doors (hinges, locking bars), a bumper, lamps
    yb = y1 + 0.005
    b.box((W - 0.1, 0.02, H - 1.4), 'van_white', at=(0, yb, 1.3))
    b.box((0.03, 0.03, H - 1.4), 'box_alu', at=(0, yb + 0.012, 1.3))
    for x in (-0.95, -0.4, 0.4, 0.95):
        b.cyl(0.02, 0.02, H - 1.5, 'galv', at=(x, yb + 0.04, 1.35), segs=6)
    for x in (-1.25, 1.25):
        for z in (1.6, 2.5, 3.4):
            b.box((0.12, 0.04, 0.08), 'galv', at=(x, yb + 0.02, z))
        b.box((0.22, 0.03, 0.12), 'lamp_red', at=(x * 0.85, yb + 0.02, 1.05))
    b.box((2.3, 0.15, 0.15), 'chassis', at=(0, y1 - 0.4, 0.5))                       # under-ride guard
    for x in (-0.7, 0.7):
        b.box((0.08, 0.08, 0.5), 'chassis', at=(x, y1 - 0.4, 0.6))
    b.box((2.4, 0.02, 0.1), 'reflect_red', at=(0, yb + 0.02, 1.25))
    if reefer:
        b.box((2.1, 0.55, 1.7), 'van_grey', at=(0, y0 - 0.27, 2.0), bevel=0.06)
        b.box((1.6, 0.03, 1.1), 'chassis', at=(0, y0 - 0.56, 2.3))
        for k in range(8):
            b.box((1.5, 0.02, 0.03), 'box_alu', at=(0, y0 - 0.58, 2.35 + k * 0.13))
    return b.done()


def tanker():
    b = Build('Tanker')
    L = 13.0
    y0 = -1.0
    b.lathe([(0, 0), (0.7, 0.05), (1.02, 0.35), (1.08, 0.7), (1.08, L - 0.7), (1.02, L - 0.35), (0.7, L - 0.05), (0, L)],
            'tank_steel', segs=28, rot=RX(-90), at=(0, y0, 2.05))
    for k in range(5):                                                             # rings between compartments
        b.cyl(1.1, 1.1, 0.06, 'tank_steel', at=(0, y0 + 2.2 + k * 2.2, 2.05), rot=RX(-90), segs=28, caps=False)
    for x in (-0.5, 0.5):
        b.box((0.14, L, 0.25), 'chassis', at=(x, y0 + L / 2, 0.85))
    b.box((0.6, L - 2, 0.06), 'galv', at=(0, y0 + L / 2, 3.15))                       # walkway
    for k in range(4):
        b.cyl(0.25, 0.25, 0.12, 'tank_steel', at=(0, y0 + 2.5 + k * 2.6, 3.1), segs=16)   # manholes
    for x in (-1.0, 1.0):
        b.box((0.3, 3.5, 0.25), 'tank_steel', at=(x, y0 + 6.5, 0.95))              # hose trays
        b.box((0.03, 9.0, 0.06), 'lamp_amber', at=(x * 1.09, y0 + 6.0, 1.3))
    for y in (y0 + 10.4, y0 + 11.65):
        axle_set(b, y, True, 0.86)
    for x in (-0.9, 0.9):
        b.box((0.14, 0.14, 1.1), 'chassis', at=(x, 2.0, 0.15))
    b.box((2.3, 0.15, 0.15), 'chassis', at=(0, y0 + L - 0.2, 0.5))
    for x in (-0.8, 0.8):
        b.box((0.22, 0.04, 0.12), 'lamp_red', at=(x, y0 + L + 0.02, 1.0))
    return b.done()


def box_truck():
    b = Build('BoxTruck')
    for x in (-0.45, 0.45):
        b.box((0.12, 8.6, 0.28), 'chassis', at=(x, -2.0, 0.7))
    axle_set(b, -5.4, False, 1.0, 0.5)
    axle_set(b, 0.0, True, 0.84, 0.5)
    # the cab: a short nose
    b.box((2.4, 1.0, 1.0), 'cab_white', at=(0, -6.5, 0.75), bevel=0.08)
    b.box((2.4, 2.0, 2.0), 'cab_white', at=(0, -5.1, 0.75), bevel=0.1)
    b.box((2.15, 0.06, 0.8), 'glass_cab', at=(0, -6.08, 1.85), rot=RX(-18))
    b.box((1.2, 0.05, 0.45), 'chrome', at=(0, -7.02, 0.8))
    b.box((2.45, 0.25, 0.35), 'chassis', at=(0, -7.05, 0.45))
    for x in (-0.9, 0.9):
        b.box((0.36, 0.06, 0.18), 'lamp', at=(x, -7.02, 1.2))
        b.box((0.04, 1.0, 0.6), 'glass_cab', at=(x * 1.34, -5.2, 2.0))
        b.box((0.06, 0.2, 0.45), 'chassis', at=(x * 1.38, -5.95, 2.0))
    # the box (alloy panels, a roll-up rear door)
    b.box((2.55, 7.9, 2.9), 'box_alu', at=(0, -0.05, 1.15), bevel=0.03)
    for k in range(16):
        for x in (-1.276, 1.276):
            b.box((0.02, 0.05, 2.8), 'galv', at=(x, -3.9 + k * 0.52, 1.2))
    for k in range(10):
        b.box((2.4, 0.02, 0.03), 'galv', at=(0, 3.91, 1.3 + k * 0.28))
    for x in (-1.1, 1.1):
        b.box((0.2, 0.03, 0.12), 'lamp_red', at=(x, 3.92, 1.0))
    b.box((2.4, 0.2, 0.15), 'chassis', at=(0, 3.7, 0.55))
    return b.done()


def coach():
    b = Build('Coach')
    L, W, H = 13.7, 2.55, 3.6
    y0 = -8.6                                                                      # the front, from the drive axle
    b.box((W, L, H - 0.35), 'coach_body', at=(0, y0 + L / 2, 0.35), bevel=0.15, segs=3)
    for x in (-W / 2, W / 2):
        b.box((0.03, L - 3.2, 1.05), 'glass_cab', at=(x * 1.004, y0 + L / 2 + 0.4, 2.15))       # side windows
        for k in range(8):
            b.box((0.035, 0.12, 1.05), 'chassis', at=(x * 1.005, y0 + 2.2 + k * 1.33, 2.15))
        b.box((0.03, L - 1.0, 0.35), 'coach_band', at=(x * 1.006, y0 + L / 2, 1.7))
        for k in range(4):                                                         # luggage bay doors
            b.box((0.03, 1.9, 0.9), 'van_grey', at=(x * 1.004, y0 + 3.0 + k * 2.1, 0.55))
        if x > 0:
            b.box((0.035, 0.9, 2.1), 'glass_cab', at=(x * 1.005, y0 + 1.2, 0.5))                  # door
    b.box((W - 0.2, 0.06, 1.6), 'glass_cab', at=(0, y0 + 0.02, 1.65), rot=RX(-8))  # windscreen
    b.box((W - 0.1, 0.05, 0.4), 'chassis', at=(0, y0 - 0.01, 0.4))                 # bumper
    for x in (-0.95, 0.95):
        b.box((0.4, 0.04, 0.16), 'lamp', at=(x, y0 - 0.02, 0.9))
        b.box((0.3, 0.04, 0.2), 'lamp_red', at=(x, y0 + L + 0.02, 1.0))
        b.box((0.06, 0.3, 0.5), 'chassis', at=(x * 1.45, y0 + 0.1, 2.3))           # mirrors
    b.box((W - 0.3, 0.04, 1.2), 'chassis', at=(0, y0 + L + 0.01, 2.0))             # rear window / engine grille
    for y in (y0 + 2.35, 0.0, 1.35):
        axle_set(b, y, y > -1, 0.9, 0.5)
    return b.done()


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = [tractor('Tractor_A', 'cab_red'), tractor('Tractor_B', 'cab_white'), tractor('Tractor_C', 'cab_blue'),
           trailer_van('Trailer_A'), trailer_van('Trailer_B', band='van_band'), trailer_van('Trailer_R', reefer=True),
           tanker(), box_truck(), coach()]
    for ob in obs:
        co = [v.co.z for v in ob.data.vertices]
        assert min(co) > -0.006, (ob.name, 'below the ground', min(co))
        K.log(ob.name, 'dims', tuple(round(d, 2) for d in ob.dimensions), 'verts', len(ob.data.vertices))
    out = os.path.abspath(os.path.join(OUT, 'trucks.glb'))
    report = K.bake_and_export(obs, out, size=SIZE, name='Trucks', samples=24)
    for n, r in report.items():
        K.log(n, r)
    if RENDERS:
        os.makedirs(RENDERS, exist_ok=True)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24
        sc.render.resolution_x, sc.render.resolution_y = 1800, 900
        x = 0.0
        for ob in obs:
            ob.rotation_euler.z = math.radians(-60)
            ob.location.x = x; x += 6.5
        for ob in obs:
            ob.location.x -= x / 2
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(sun)
        cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
        cam.location = (0, -x * 0.95, x * 0.25); cam.data.lens = 34
        cam.rotation_euler = (Vector((0, 0, 1.5)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RENDERS, 'Trucks.jpg'); sc.render.image_settings.file_format = 'JPEG'
        bpy.ops.render.render(write_still=True)
        # a close look at a rig: the red tractor coupled to the plain trailer, from its front quarter
        for ob in obs:
            ob.hide_render = ob.name not in ('Tractor_A', 'Trailer_B')
            ob.rotation_euler.z = 0; ob.location = (0, 0, 0)
        bpy.data.objects['Trailer_B'].location = (0, -0.3, 0)
        cam.location = (-9.0, -16.0, 3.2); cam.data.lens = 32
        cam.rotation_euler = (Vector((0, -2.5, 1.8)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RENDERS, 'Rig.jpg')
        bpy.ops.render.render(write_still=True)


main()

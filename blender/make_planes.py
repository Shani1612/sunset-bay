"""The planes, for the game: made here with blender/propkit.py, exported to city/assets/planes.glb. Original designs,
in a made-up airline's livery (white, a blue tail with an orange sun, a blue cheat line).

    python blender/make_planes.py [--size 2048] [--renders DIR]

Each is modelled with its nose toward -y (the game's +z), its wheels standing on z = 0, x across (+x: the plane's
left), its origin under the main wheels' middle:

  Jet          a twin-jet narrow-body, 38 m long, 35 m span: a low swept wing, two engines under it, a fin and a
               tailplane; its front left door (x = +1.95, y = DOOR_Y, sill z = 3.0: the jet bridge's floor)
  Turboprop    a twin turboprop, 27 m, 27 m span: a high straight wing, a T-tail; its propellers are the game's
               (TurboProp, at the nacelles' fronts: x = -/+4.3, y = -5.85, z = 3.1)
  TurboProp    a four-bladed propeller, 3.9 m across, its disc in x-z, turning about y
  LightPlane   a four-seat high-wing light plane, 8.4 m, 11 m span: a cabin with seats, an instrument panel and two
               yokes, fixed tricycle wheels, struts; its propeller is the game's (LightProp, at x 0, y = -4.15, z 1.3)
  LightProp    a two-bladed propeller, 1.9 m across, with a spinner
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
    'liv_white': ('#f1f2f2', 0.35, 0.0, 'paint'), 'liv_blue': ('#1d4f8f', 0.35, 0.0, 'paint'),
    'liv_orange': ('#f08a24', 0.35, 0.0, 'paint'), 'belly_grey': ('#b8bcc0', 0.4, 0.2, 'paint'),
    'win_dark': ('#20272c', 0.1, 0.0, 'plain'), 'nacelle': ('#d8dadc', 0.3, 0.5, 'brushed'),
    'fan_dark': ('#2a2d30', 0.4, 0.6, 'brushed'), 'gear_grey': ('#8f969c', 0.4, 0.7, 'brushed'),
    'cabin_grey': ('#4b4f53', 0.8, 0.0, 'plain'), 'seat_blue': ('#2a3f66', 0.9, 0.0, 'canvas'),
    'panel_black': ('#151617', 0.7, 0.0, 'plain'), 'gauge_white': ('#dfe3e6', 0.3, 0.0, 'plain'),
    'prop_black': ('#1b1c1d', 0.5, 0.2, 'paint'), 'glass_canopy': ('#5d7480', 0.05, 0.0, 'plain'),
    'liv_red': ('#c0352b', 0.35, 0.0, 'paint'),
})

DOOR_Y = -13.6


def fuselage(b, prof, zc, key='liv_white', segs=28, y0=None):
    """A body of revolution along y from y0 (the nose) toward +y; prof: (r, distance from the nose)."""
    b.lathe(prof, key, segs=segs, at=(0, y0, zc), rot=RX(-90))


def wing(b, root_x, tip_x, root_le, root_te, tip_le, tip_te, z, t, key, dih=0.0, side=1):
    """A wing panel's planform (x across, y along), t thick, at height z; side +1 toward +x, -1 toward -x."""
    poly = [(side * root_x, root_le), (side * tip_x, tip_le), (side * tip_x, tip_te), (side * root_x, root_te)]
    if side < 0:
        poly = poly[::-1]
    b.prism(poly, t, key, axis='z', at=(0, 0, z), rot=RY(-side * dih) if dih else None)


def wheel(b, x, y, r, w, key='rubber'):
    b.cyl(r, r, w, key, at=(x - w / 2, y, r), segs=16, rot=RY(90))
    b.cyl(r * 0.55, r * 0.55, w + 0.02, 'gear_grey', at=(x - w / 2 - 0.01, y, r), segs=12, rot=RY(90))


def jet():
    b = Build('Jet')
    L, R, zc, y0 = 38.0, 1.95, 3.15, -19.0
    prof = [(0.0, 0.0), (0.55, 0.25), (1.05, 0.8), (1.45, 1.6), (1.72, 2.6), (1.9, 3.8), (R, 5.4), (R, 27.0), (1.85, 29.5),
            (1.55, 32.0), (1.1, 34.5), (0.6, 36.6), (0.2, 37.8), (0.0, 38.0)]
    fuselage(b, prof, zc, y0=y0)
    b.box((2.6, 21.0, 0.9), 'belly_grey', at=(0, 0.5, zc - R + 0.05))                  # the belly, the wing box
    for s in (-1, 1):                                                                 # the cheat line, the windows
        b.box((0.06, 29.0, 0.32), 'liv_blue', at=(s * (R - 0.01), 1.2, zc - 0.35))
        for k in range(40):
            y = -12.2 + k * 0.62
            if abs(y - DOOR_Y) < 0.8 or abs(y - 0.6) < 0.5 or abs(y - 14.0) < 0.8:
                continue
            b.box((0.06, 0.26, 0.36), 'win_dark', at=(s * (R - 0.005), y, zc + 0.3))
        for y in (DOOR_Y, 14.0):                                                        # doors
            b.box((0.07, 0.95, 1.85), 'belly_grey', at=(s * (R - 0.02), y, zc - 0.17))
            b.box((0.075, 0.85, 1.75), 'liv_white', at=(s * (R - 0.015), y, zc - 0.12))
    for s in (-1, 1):                                                                 # the flight deck's windows
        b.box((0.9, 0.5, 0.42), 'win_dark', at=(s * 0.55, -17.15, zc + 0.75), rot=RX(-28))
        b.box((0.05, 0.7, 0.4), 'win_dark', at=(s * 1.36, -16.55, zc + 0.7))
    # the wings: swept, a little dihedral; the engines under them on pylons
    for s in (-1, 1):
        wing(b, 1.6, 17.5, -3.2, 3.6, 4.4, 5.9, zc - 1.2, 0.38, 'liv_white', dih=5.0, side=s)
        b.box((0.3, 1.4, 1.5), 'liv_blue', at=(s * 17.55, 5.2, zc - 1.2 + 15.9 * math.tan(math.radians(5.0)) - 0.1))  # winglet
        ex = s * 5.8
        b.cyl(0.95, 0.85, 4.6, 'nacelle', at=(ex, -6.9, zc - 2.1), segs=20, rot=RX(-90))
        b.cyl(0.8, 0.8, 0.05, 'fan_dark', at=(ex, -6.82, zc - 2.1), segs=20, rot=RX(-90))
        b.cyl(0.32, 0.05, 0.6, 'nacelle', at=(ex, -2.3, zc - 2.1), segs=12, rot=RX(-90))
        b.box((0.3, 3.6, 0.9), 'nacelle', at=(ex, -3.4, zc - 1.65))
    # the fin, the tailplane
    b.prism([(13.2, zc + 1.2), (19.2, zc + 1.2), (19.6, zc + 7.6), (17.4, zc + 7.6)], 0.32, 'liv_blue', axis='x', at=(0, 0, 0))
    b.cyl(1.05, 1.05, 0.36, 'liv_orange', at=(-0.18, 16.6, zc + 4.4), segs=24, rot=RY(90))   # the sun on it
    for s in (-1, 1):
        wing(b, 0.4, 6.4, 14.4, 18.6, 17.6, 19.2, zc + 0.75, 0.22, 'liv_white', dih=4.0, side=s)
    # the gear: the nose leg, the two main legs with twin wheels
    b.cyl(0.11, 0.11, zc - R - 0.38, 'gear_grey', at=(0, -15.0, 0.38), segs=8)
    for x in (-0.22, 0.22):
        wheel(b, x, -15.0, 0.38, 0.22)
    for s in (-1, 1):
        b.cyl(0.16, 0.16, zc - 1.2 - 0.6, 'gear_grey', at=(s * 3.0, 0.0, 0.6), segs=8)
        for dx in (-0.32, 0.32):
            wheel(b, s * 3.0 + dx, 0.0, 0.6, 0.3)
    return b.done()


def turboprop():
    b = Build('Turboprop')
    R, zc, y0 = 1.35, 2.2, -13.0
    prof = [(0.0, 0.0), (0.5, 0.3), (0.95, 0.9), (1.2, 1.8), (R, 3.2), (R, 18.5), (1.2, 21.0), (0.85, 23.5), (0.45, 25.6),
            (0.0, 27.0)]
    fuselage(b, prof, zc, y0=y0)
    b.box((1.8, 14.0, 0.5), 'belly_grey', at=(0, 0.0, zc - R + 0.05))
    for s in (-1, 1):
        b.box((0.06, 20.0, 0.26), 'liv_blue', at=(s * (R - 0.01), 0.0, zc - 0.3))
        for k in range(16):
            y = -8.0 + k * 0.85
            b.box((0.06, 0.3, 0.38), 'win_dark', at=(s * (R - 0.005), y, zc + 0.25))
        b.box((0.07, 0.8, 1.6), 'belly_grey', at=(s * (R - 0.02), 7.0, zc - 0.6))
        b.box((0.7, 0.45, 0.4), 'win_dark', at=(s * 0.42, -11.7, zc + 0.55), rot=RX(-30))
    b.box((2.2, 4.4, 1.0), 'belly_grey', at=(0, 0.0, zc - R - 0.45))                     # the gear pods' fairing
    wz = zc + R - 0.1
    for s in (-1, 1):
        wing(b, 0.8, 13.5, -1.4, 1.4, -0.6, 0.6, wz, 0.4, 'liv_white', dih=1.5, side=s)
        nx = s * 4.3                                                                   # the nacelles
        b.cyl(0.5, 0.62, 2.0, 'liv_white', at=(nx, -5.8, wz - 0.35), segs=16, rot=RX(-90))
        b.cyl(0.62, 0.35, 3.6, 'liv_white', at=(nx, -3.8, wz - 0.35), segs=16, rot=RX(-90))
        b.cyl(0.12, 0.12, wz - 0.95 - 0.45, 'gear_grey', at=(nx, -1.6, 0.45), segs=8)
        for dx in (-0.2, 0.2):
            wheel(b, nx + dx, -1.6, 0.45, 0.22)
    b.prism([(9.5, zc + 0.9), (14.0, zc + 0.9), (14.3, zc + 5.6), (12.4, zc + 5.6)], 0.3, 'liv_blue', axis='x', at=(0, 0, 0))
    b.cyl(0.8, 0.8, 0.34, 'liv_orange', at=(-0.17, 12.4, zc + 3.4), segs=24, rot=RY(90))
    for s in (-1, 1):                                                                 # the T-tail's tailplane
        wing(b, 0.0, 4.8, 12.2, 14.2, 13.4, 14.5, zc + 5.6, 0.2, 'liv_white', side=s)
    b.cyl(0.09, 0.09, zc - R - 0.3, 'gear_grey', at=(0, -10.6, 0.3), segs=8)
    for x in (-0.16, 0.16):
        wheel(b, x, -10.6, 0.3, 0.16)
    return b.done()


def turbo_prop_rotor():
    b = Build('TurboProp')
    b.cyl(0.32, 0.05, 0.75, 'liv_white', at=(0, 0, 0), segs=14, rot=RX(90))          # the spinner (toward -y)
    for k in range(4):
        a = k * 90 + 20
        b.box((0.24, 0.06, 1.95), 'prop_black', at=(0, 0, 0), rot=RY(a))
    return b.done()


def light_plane():
    b = Build('LightPlane')
    zc = 1.3
    # the cowling and cabin: a short body of revolution in front, a boxy cabin, a tapering tail boom
    b.lathe([(0.0, 0.0), (0.3, 0.1), (0.5, 0.35), (0.58, 0.8), (0.6, 1.4)], 'liv_white', segs=20, at=(0, -4.1, zc), rot=RX(-90))
    b.box((1.2, 2.6, 1.25), 'liv_white', at=(0, -1.5, zc - 0.55), bevel=0.12)        # the cabin's lower half
    b.box((1.14, 1.9, 0.7), 'glass_canopy', at=(0, -1.3, zc + 0.7), bevel=0.08)      # the cabin's windows
    b.box((1.16, 0.3, 0.7), 'liv_white', at=(0, -0.35, zc + 0.7))                     # (the door post)
    b.prism([(-0.2, zc - 0.55), (4.0, zc + 0.05), (4.0, zc + 0.35), (-0.2, zc + 0.7)], 1.15, 'liv_white', axis='x', at=(0, 0, 0))
    b.prism([(-0.2, zc - 0.55), (4.0, zc + 0.05), (4.0, zc + 0.35), (-0.2, zc + 0.7)], 0.5, 'liv_white', axis='x', at=(0, 0, 0))
    for s in (-1, 1):                                                                 # the stripe
        b.box((0.03, 3.8, 0.12), 'liv_red', at=(s * 0.59, -1.0, zc + 0.02))
    # inside: the floor, two rows of seats, the panel, two yokes
    b.box((1.0, 2.4, 0.05), 'cabin_grey', at=(0, -1.4, zc - 0.5))
    for y in (-1.1, -0.2):
        for x in (-0.27, 0.27):
            b.box((0.42, 0.45, 0.12), 'seat_blue', at=(x, y, zc - 0.25))
            b.box((0.42, 0.1, 0.6), 'seat_blue', at=(x, y + 0.25, zc - 0.13))
    b.box((1.05, 0.12, 0.35), 'panel_black', at=(0, -2.15, zc + 0.12))
    for k in range(6):
        b.cyl(0.055, 0.055, 0.02, 'gauge_white', at=(-0.4 + k * 0.16, -2.09, zc + 0.3), segs=10, rot=RX(-90))
    for x in (-0.27, 0.27):
        b.cyl(0.02, 0.02, 0.35, 'steel', at=(x, -2.09, zc + 0.15), segs=6, rot=RX(-90))
        b.box((0.3, 0.04, 0.06), 'panel_black', at=(x, -1.75, zc + 0.15))
    # the wing on top of the cabin, its struts; the tail
    for s in (-1, 1):
        wing(b, 0.0, 5.5, -2.1, -0.55, -1.95, -0.65, zc + 1.48, 0.14, 'liv_white', dih=1.5, side=s)
        b.tube([(s * 0.55, -1.2, zc - 0.45), (s * 3.0, -1.4, zc + 1.42)], 0.035, 'liv_white', segs=6)
        b.box((0.12, 0.8, 0.06), 'liv_red', at=(s * 5.45, -1.3, zc + 1.55))
    b.prism([(3.1, zc + 0.3), (4.2, zc + 0.3), (4.25, zc + 1.6), (3.7, zc + 1.6)], 0.08, 'liv_red', axis='x', at=(0, 0, 0))
    for s in (-1, 1):
        wing(b, 0.0, 1.7, 3.4, 4.15, 3.7, 4.15, zc + 0.3, 0.06, 'liv_white', side=s)
    # the wheels: the nose leg, two sprung main legs
    b.cyl(0.035, 0.035, zc - 0.55 - 0.2, 'gear_grey', at=(0, -3.2, 0.2), segs=6)
    wheel(b, 0.0, -3.2, 0.2, 0.1)
    for s in (-1, 1):
        b.tube([(s * 0.5, -0.6, zc - 0.6), (s * 1.2, -0.6, 0.25)], 0.03, 'gear_grey', segs=6)
        wheel(b, s * 1.25, -0.6, 0.25, 0.12)
    return b.done()


def light_prop():
    b = Build('LightProp')
    b.cyl(0.17, 0.02, 0.35, 'liv_red', at=(0, 0, 0), segs=14, rot=RX(90))
    b.box((0.12, 0.04, 0.95), 'prop_black', at=(0, 0, 0))
    b.box((0.12, 0.04, 0.95), 'prop_black', at=(0, 0, -0.95))
    return b.done()


MODELS = [jet, turboprop, turbo_prop_rotor, light_plane, light_prop]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = [fn() for fn in MODELS]
    for ob in obs:
        co = [v.co.z for v in ob.data.vertices]
        if ob.name not in ('TurboProp', 'LightProp'):
            assert min(co) > -0.006, (ob.name, 'below the ground', min(co))
    out = os.path.abspath(os.path.join(OUT, 'planes.glb'))
    report = K.bake_and_export(obs, out, size=SIZE, name='Planes', samples=24)
    for n, r in report.items():
        K.log(n, r)
    if RENDERS:
        os.makedirs(RENDERS, exist_ok=True)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24
        sc.render.resolution_x, sc.render.resolution_y = 1400, 700
        x = 0.0
        for ob in obs:
            w = max(ob.dimensions.x, 0.8)
            ob.location.x = x + w / 2; x += w + 2.0
        for ob in obs:
            ob.location.x -= x / 2
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(sun)
        cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
        cam.location = (-x * 0.25, -x * 0.55, x * 0.3); cam.data.lens = 30
        cam.rotation_euler = (Vector((0, 0, 2.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RENDERS, 'Planes.jpg'); sc.render.image_settings.file_format = 'JPEG'
        bpy.ops.render.render(write_still=True)


main()

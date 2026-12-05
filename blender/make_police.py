"""The police's things, for the game: made with blender/propkit.py, baked to one texture set, exported to
city/assets/police.glb.

    python blender/make_police.py [--size 2048] [--renders DIR]

Every model stands on its origin, its front toward -y (the game's +z), metres. Original designs, no real emblem:

  PoliceStation  a three-storey station, 44 x 20 m, 11.6 m to its parapet: white plaster with ribbon windows, a
                 blue band at the second floor's sill, a glazed entrance bay under a canopy, a blue lantern by the
                 door, a radio mast on the roof. The game writes the sign on the parapet's board at local
                 y = -10.13, x -8.6..8.6, z 9.75..11.05 (SIGN below)
  FlagPole       a 9 m pole on a stone base, a plain blue flag
  Fence          one 10 m run of steel palisade, 2.2 m (the game repeats it round the car park), x -5..5
  Gate           the car park's barrier: a guard booth and the arm (down, across x 0..5.6)
  Lightbar       a patrol car's roof bar, 1.24 x 0.32 m, its base on the origin (the lenses in their own object)
  LightbarLens   the bar's lenses: x < 0 red, x > 0 blue (the game gives them a flashing material by x)
  PushBar        a push bar for the patrol car's nose, 0.95 m wide, its back face on the origin's x-z plane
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

W, D, FL, NF = 44.0, 20.0, 3.6, 3          # the station: width, depth, floor height, floors
H = FL * NF + 0.8                          # to the top of the parapet
SIGN = dict(y=-D / 2 - 0.13, x0=-8.6, x1=8.6, z0=9.75, z1=11.05)

K.SPEC.update({
    'plaster_w': ('#eeebe4', 0.85, 0.0, 'concrete'), 'police_blue': ('#1f4f9a', 0.45, 0.0, 'paint'),
    'glass_dark': ('#1a2630', 0.08, 0.3, 'plain'), 'alu': ('#a9adb1', 0.35, 0.8, 'galv'),
    'concrete_p': ('#b7b3aa', 0.9, 0.0, 'concrete'), 'steel_grey': ('#8d9296', 0.45, 0.6, 'galv'),
    'steel_dark': ('#3b3f44', 0.5, 0.5, 'galv'), 'board_white': ('#f4f4f0', 0.6, 0.0, 'plain'),
    'stone': ('#cdbb98', 0.9, 0.0, 'concrete'), 'flag_blue': ('#3a6fc4', 0.8, 0.0, 'plain'),
    'lantern': ('#2f6fd6', 0.2, 0.0, 'plain'), 'rubber': ('#18191a', 0.8, 0.0, 'plain'),
    'black_plastic': ('#141516', 0.45, 0.0, 'plain'), 'chrome': ('#c9ccd0', 0.15, 1.0, 'plain'),
    'lens_red': ('#d0242a', 0.15, 0.0, 'plain'), 'lens_blue': ('#2347d8', 0.15, 0.0, 'plain'),
    'red_white': ('#d23a32', 0.5, 0.0, 'plain'), 'asphalt_d': ('#4a4b4d', 0.9, 0.0, 'concrete'),
})


def station():
    b = Build('PoliceStation')
    b.box((W + 2.0, D + 2.0, 0.3), 'concrete_p', at=(0, 0, 0))                          # the plinth
    # the mass, with the entrance bay (x -7..7) recessed 1.4 m on the ground floor
    b.box((W, D, H), 'plaster_w', at=(0, 0, 0.3))
    # ribbon windows on every floor, all four sides (the front's ground floor: not in the entrance bay)
    for f in range(NF):
        z = 0.3 + f * FL + 0.95; h = 1.75
        for side in (-1, 1):
            for x0, x1 in ((-W / 2 + 1.4, -8.0), (8.0, W / 2 - 1.4)) if (f == 0 and side < 0) else ((-W / 2 + 1.4, W / 2 - 1.4),):
                b.box((x1 - x0, 0.12, h), 'glass_dark', at=((x0 + x1) / 2, side * (D / 2 + 0.01), z))
                n = max(1, int((x1 - x0) / 1.8))
                for k in range(n + 1):                                                         # the mullions
                    b.box((0.08, 0.18, h), 'alu', at=(x0 + (x1 - x0) * k / n, side * (D / 2 + 0.03), z))
                b.box((x1 - x0 + 0.2, 0.35, 0.08), 'alu', at=((x0 + x1) / 2, side * (D / 2 + 0.12), z - 0.08))   # sill
        for side in (-1, 1):
            b.box((0.12, D - 2.8, h), 'glass_dark', at=(side * (W / 2 + 0.01), 0, z))
            n = int((D - 2.8) / 1.8)
            for k in range(n + 1):
                b.box((0.18, 0.08, h), 'alu', at=(side * (W / 2 + 0.03), -(D - 2.8) / 2 + (D - 2.8) * k / n, z))
    # the blue band round the building at the second floor's sill, and a blue fin by the entrance
    b.box((W + 0.3, D + 0.3, 0.55), 'police_blue', at=(0, 0, 0.3 + FL - 0.35))
    b.box((1.2, 0.6, H - 0.5), 'police_blue', at=(-10.4, -D / 2 - 0.2, 0.3))
    # the entrance bay: glazing (doors in it) and a canopy on two posts
    b.box((14.0, 0.14, 3.1), 'glass_dark', at=(0, -D / 2 - 0.02, 0.3))
    for x in (-7.0, -2.4, -0.9, 0.9, 2.4, 7.0):
        b.box((0.12, 0.22, 3.1), 'alu', at=(x, -D / 2 - 0.06, 0.3))
    b.box((14.0, 0.22, 0.12), 'alu', at=(0, -D / 2 - 0.06, 2.55))
    b.box((16.0, 4.0, 0.32), 'plaster_w', at=(0, -D / 2 - 2.0, 3.45))                      # the canopy slab
    b.box((16.0, 0.05, 0.36), 'police_blue', at=(0, -D / 2 - 4.02, 3.43))                  # its fascia
    for x in (-7.2, 7.2):
        b.cyl(0.14, 0.14, 3.15, 'steel_grey', at=(x, -D / 2 - 3.6, 0.3), segs=12)
    # steps and a ramp up to the entrance
    for k in range(2):
        b.box((10.0, 1.2 - k * 0.4, 0.15), 'concrete_p', at=(0, -D / 2 - 1.6 - 0.6 + k * 0.2, 0.0 + k * 0.15))
    b.prism([(-D / 2 - 1.0, 0.3), (-D / 2 - 7.0, 0.0), (-D / 2 - 1.0, 0.0)], 1.6, 'concrete_p', axis='x', at=(9.0, 0, 0))
    # the blue lantern by the door: a post with a square lamp
    b.cyl(0.07, 0.07, 2.6, 'steel_dark', at=(-4.4, -D / 2 - 3.9, 0.3), segs=10)
    b.box((0.45, 0.45, 0.6), 'lantern', at=(-4.4, -D / 2 - 3.9, 2.9), bevel=0.04)
    b.box((0.55, 0.55, 0.08), 'steel_dark', at=(-4.4, -D / 2 - 3.9, 3.5))
    # the sign's board on the parapet (the game writes on it), and the coping
    b.box((SIGN['x1'] - SIGN['x0'] + 0.4, 0.12, SIGN['z1'] - SIGN['z0'] + 0.3), 'board_white', at=(0, -D / 2 - 0.06, SIGN['z0'] - 0.15))
    b.box((W + 0.4, D + 0.4, 0.15), 'alu', at=(0, 0, 0.3 + H - 0.05))
    # the roof: plant, a stair head, the radio mast with its dishes
    for x, y in ((-12, 3), (-6, 3), (10, -2), (14, 4)):
        b.box((2.6, 1.6, 1.3), 'steel_grey', at=(x, y, 0.3 + H))
    b.box((5.0, 4.0, 2.8), 'plaster_w', at=(4, 5, 0.3 + H))
    mx, my, mz = 16.0, 6.0, 0.3 + H
    for k in range(3):                                                                    # a three-legged lattice mast
        a = k * 2 * math.pi / 3
        b.tube([(mx + 0.55 * math.cos(a), my + 0.55 * math.sin(a), mz), (mx + 0.2 * math.cos(a), my + 0.2 * math.sin(a), mz + 12.0)],
               0.05, 'steel_grey', segs=6)
    for z in range(1, 12, 2):
        r = 0.55 - 0.35 * z / 12
        pts = [(mx + r * math.cos(k * 2 * math.pi / 3), my + r * math.sin(k * 2 * math.pi / 3), mz + z) for k in range(3)]
        b.tube(pts + [pts[0]], 0.025, 'steel_grey', segs=4, bend=0.01)
    for z, a in ((8.5, 200), (10.5, 300)):
        b.cyl(0.45, 0.1, 0.25, 'board_white', at=(mx + 0.5 * math.cos(math.radians(a)), my + 0.5 * math.sin(math.radians(a)), mz + z),
              rot=RY(90) @ RZ(a), segs=16)
    b.cyl(0.03, 0.03, 2.5, 'steel_grey', at=(mx, my, mz + 12.0), segs=6)
    return b.done()


def flagpole():
    b = Build('FlagPole')
    b.box((1.0, 1.0, 0.45), 'stone', at=(0, 0, 0), bevel=0.03)
    b.cyl(0.07, 0.045, 9.0, 'alu', at=(0, 0, 0.45), segs=12)
    b.ball(0.09, 'alu', at=(0, 0, 9.5), sub=2)
    # the flag: a plain blue cloth, 2.4 x 1.6 m, with a little sag in it
    b.box((2.4, 0.02, 1.6), 'flag_blue', at=(1.25, 0, 7.6), segs=1)
    return b.done()


def fence():
    b = Build('Fence')
    for x in (-5.0, 0.0, 5.0):
        b.box((0.1, 0.1, 2.3), 'steel_dark', at=(x, 0, 0))
    for z in (0.25, 2.0):
        b.box((10.0, 0.05, 0.06), 'steel_dark', at=(0, 0.06, z))
    for k in range(50):
        x = -4.9 + k * 0.2
        b.box((0.03, 0.03, 2.2), 'steel_dark', at=(x, 0.1, 0.05))
        b.prism([(-0.05, 2.25), (0.05, 2.25), (0.0, 2.35)], 0.03, 'steel_dark', axis='y', at=(x, 0.1, 0))
    return b.done()


def gate():
    b = Build('Gate')
    b.box((1.6, 1.6, 0.15), 'concrete_p', at=(-1.4, 0, 0))                                 # the guard booth
    b.box((1.4, 1.4, 2.4), 'plaster_w', at=(-1.4, 0, 0.15))
    for side in (-1, 1):
        b.box((1.0, 0.06, 1.0), 'glass_dark', at=(-1.4, side * 0.71, 1.2))
    b.box((0.06, 1.0, 1.0), 'glass_dark', at=(-0.69, 0, 1.2))
    b.box((1.7, 1.7, 0.18), 'police_blue', at=(-1.4, 0, 2.55))
    b.box((0.35, 0.35, 1.0), 'steel_grey', at=(0.0, 0, 0))                                  # the arm's post
    for k in range(7):                                                                    # the arm: red and white
        b.box((0.8, 0.08, 0.09), 'red_white' if k % 2 == 0 else 'board_white', at=(0.4 + k * 0.8, 0, 0.88))
    b.box((0.12, 0.2, 0.9), 'steel_grey', at=(5.65, 0, 0))                                 # its rest
    return b.done()


def lightbar():
    b = Build('Lightbar')
    for x in (-0.48, 0.48):                                                                # the feet on the roof
        b.box((0.08, 0.26, 0.05), 'rubber', at=(x, 0, 0.0))
    b.box((1.24, 0.32, 0.045), 'black_plastic', at=(0, 0, 0.045), bevel=0.012)
    b.box((0.16, 0.30, 0.1), 'chrome', at=(0, 0, 0.088), bevel=0.01)                     # the middle: the speaker
    b.box((1.24, 0.30, 0.025), 'black_plastic', at=(0, 0, 0.19), bevel=0.008)            # the top cap
    return b.done()


def lightbar_lens():
    b = Build('LightbarLens')
    for side, key in ((-1, 'lens_red'), (1, 'lens_blue')):
        b.box((0.52, 0.30, 0.1), key, at=(side * 0.35, 0, 0.088), bevel=0.02)
    return b.done()


def pushbar():
    b = Build('PushBar')
    for x in (-0.36, 0.36):
        b.box((0.08, 0.16, 0.5), 'black_plastic', at=(x, -0.08, 0.0), bevel=0.015)
        b.box((0.06, 0.12, 0.06), 'black_plastic', at=(x, 0.0, 0.3))
    for z in (0.08, 0.36):
        b.box((0.95, 0.08, 0.07), 'black_plastic', at=(0, -0.14, z), bevel=0.02)
    b.box((0.7, 0.03, 0.18), 'rubber', at=(0, -0.19, 0.16))
    return b.done()


ALL = [station, flagpole, fence, gate, lightbar, lightbar_lens, pushbar]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = [fn() for fn in ALL]
    for ob in obs:
        co = [v.co.z for v in ob.data.vertices]
        assert min(co) > -0.05, (ob.name, 'below its origin', min(co))
        K.log(ob.name, 'dims', tuple(round(d, 2) for d in ob.dimensions), 'verts', len(ob.data.vertices), 'faces', len(ob.data.polygons))
    st = obs[0]
    assert abs(st.dimensions.x - (W + 2.0)) < 0.5 and abs(st.dimensions.z - (0.3 + H + 14.5)) < 1.0, ('station size', st.dimensions)
    lb, ln = obs[4], obs[5]
    assert lb.dimensions.x < 1.3 and lb.dimensions.z < 0.25 and ln.dimensions.x < 1.3, 'lightbar too big'
    assert len(obs[0].data.polygons) < 20000, 'station too heavy'
    out = os.path.abspath(os.path.join(OUT, 'police.glb'))
    report = K.bake_and_export(obs, out, size=SIZE, name='Police', samples=32, extras=dict(SIGN=SIGN, W=W, D=D, H=H))
    for n, r in report.items():
        K.log(n, r)
    if RENDERS:
        from mathutils import Vector
        os.makedirs(RENDERS, exist_ok=True)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24
        sc.render.resolution_x, sc.render.resolution_y = 1600, 900
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(sun)
        cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
        # one shot of the station with its yard things before it, one of the car's parts
        obs[1].location = (-18, -16, 0); obs[2].location = (8, -18, 0); obs[3].location = (-4, -20, 0)
        for k, o in enumerate(obs):
            o.hide_render = k > 3
        cam.location = (-38, -62, 18); cam.data.lens = 32
        cam.rotation_euler = (Vector((0, -4, 6)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RENDERS, 'Police0.jpg'); sc.render.image_settings.file_format = 'JPEG'
        bpy.ops.render.render(write_still=True)
        for k, o in enumerate(obs):
            o.hide_render = k < 4; o.location = (0, 0, 0)
        obs[6].location = (0, -0.9, 0)
        cam.location = (-2.2, -3.2, 1.6); cam.data.lens = 50
        cam.rotation_euler = (Vector((0, -0.3, 0.15)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RENDERS, 'Police1.jpg')
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()

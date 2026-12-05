"""More of the country's things, for the game: made with blender/propkit.py, baked to one texture set, exported to
city/assets/country.glb.

    python blender/make_country.py [--size 2048] [--renders DIR]

Every model stands on its origin, its front toward -y (the game's +z), metres. Original designs:

  (the country's trees and bushes are card trees: blender/make_trees.py, trees.glb)
  Pavilion     a picnic shelter, 8 x 6 m: four timber posts, a hipped roof of green steel, two picnic tables
  Restroom     a small block, 7 x 4.5 m: plastered walls, two doors, a flat roof with a fascia, a drinking fountain
  Billboard    a roadside billboard: two steel columns, a catwalk, the 12 x 4 m board (its face plain: the game puts
               the picture on it at local y = -0.36, x -6..6, z 6..10)
  WelcomeSign  a low wall of dressed stone, 10 m, a planter before it (the game writes the name on its face at
               local y = -0.33, x -4.4..4.4, z 0.35..1.45)
  TurbineTower a wind turbine's tower and its nacelle (the hub's centre at HUB = (0, -6.3, 85.7), its axis along y)
  TurbineRotor the turbine's rotor: the hub and three blades of 42 m, about its origin, turning about y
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

K.SPEC.update({
    'bark_pale': ('#c9c0b0', 0.8, 0.0, 'bark'), 'leaf_euc': ('#5e7056', 0.75, 0.0, 'leaf'),
    'leaf_euc2': ('#6f7d5e', 0.75, 0.0, 'leaf'), 'leaf_cyp': ('#263b24', 0.8, 0.0, 'leaf'),
    'leaf_pine': ('#3b5530', 0.8, 0.0, 'leaf'), 'leaf_shrub': ('#3a5a2c', 0.75, 0.0, 'leaf'),
    'leaf_ole': ('#3f5c35', 0.75, 0.0, 'leaf'), 'flower_pink': ('#d9709e', 0.7, 0.0, 'plain'),
    'flower_white': ('#efe9e4', 0.7, 0.0, 'plain'), 'timber': ('#7a5c40', 0.8, 0.0, 'wood'),
    'roof_green': ('#3d6650', 0.45, 0.5, 'galv'), 'plaster': ('#e6dfcf', 0.9, 0.0, 'concrete'),
    'door_blue': ('#2f5d86', 0.5, 0.0, 'paint'), 'steel_grey': ('#8d9296', 0.45, 0.6, 'galv'),
    'board_white': ('#f2f2ee', 0.6, 0.0, 'plain'), 'stone': ('#cdbb98', 0.9, 0.0, 'concrete'),
    'stone_cap': ('#b9a782', 0.85, 0.0, 'concrete'), 'turbine': ('#f1f2f0', 0.35, 0.0, 'plain'),
    'turbine_red': ('#b8322a', 0.4, 0.0, 'plain'), 'soil_bed': ('#4a3a2c', 1.0, 0.0, 'soil'),
    'concrete_p': ('#b7b3aa', 0.9, 0.0, 'concrete'),
})


def pavilion():
    b = Build('Pavilion')
    b.box((8.4, 8.4, 0.15), 'concrete_p', at=(0, 0, 0))
    for x in (-3.3, 3.3):
        for y in (-3.3, 3.3):
            b.box((0.24, 0.24, 2.85), 'timber', at=(x, y, 0.15))
    for y in (-3.3, 3.3):
        b.box((6.84, 0.18, 0.3), 'timber', at=(0, y, 2.75))
    for x in (-3.3, 3.3):
        b.box((0.18, 6.84, 0.3), 'timber', at=(x, 0, 2.75))
    # the hipped roof: a square frustum, its eaves out 1 m past the posts, up to a small flat top
    z0, H = 3.05, 1.6
    b.lathe([(0.0, z0 - 0.02), (6.25, z0 - 0.02), (6.25, z0 + 0.1), (0.9, z0 + H), (0.0, z0 + H)], 'roof_green', segs=4, rot=RZ(45), smooth=False)
    # two picnic tables
    for x in (-1.7, 1.7):
        b.box((0.9, 2.2, 0.06), 'timber', at=(x, 0, 0.78))
        for xx in (-0.75, 0.75):
            b.box((0.3, 2.2, 0.05), 'timber', at=(x + xx, 0, 0.46))
        for y in (-0.8, 0.8):
            b.box((1.9, 0.08, 0.08), 'steel_grey', at=(x, y, 0.4))
            b.box((0.08, 0.08, 0.63), 'steel_grey', at=(x, y, 0.15))
    return b.done()


def restroom():
    b = Build('Restroom')
    W, D, H = 7.0, 4.5, 3.0
    b.box((W, D, 0.2), 'concrete_p', at=(0, 0, 0.1))
    b.box((W - 0.2, D - 0.2, H), 'plaster', at=(0, 0, 0.2 + H / 2))
    b.box((W + 0.6, D + 0.6, 0.35), 'steel_grey', at=(0, 0, 0.2 + H + 0.17))
    for x in (-1.6, 1.6):
        b.box((1.0, 0.08, 2.1), 'door_blue', at=(x, -D / 2 + 0.06, 1.25))
        b.box((0.5, 0.04, 0.5), 'board_white', at=(x, -D / 2 + 0.02, 2.65))
    for x in (-3.0, 3.0):
        b.box((0.6, 0.06, 0.4), 'steel_grey', at=(x * 0.75, -D / 2 + 0.04, 2.6))
    b.cyl(0.18, 0.18, 1.0, 'steel_grey', at=(0, -D / 2 - 0.5, 0.5), segs=12)            # the drinking fountain
    b.box((0.45, 0.35, 0.12), 'steel_grey', at=(0, -D / 2 - 0.5, 1.02))
    return b.done()


def billboard():
    b = Build('Billboard')
    for x in (-3.2, 3.2):
        b.cyl(0.32, 0.28, 6.3, 'steel_grey', at=(x, 0.2, 0), segs=14)
        b.box((1.0, 1.0, 0.3), 'concrete_p', at=(x, 0.2, 0.05))
    b.box((12.6, 0.4, 4.5), 'steel_grey', at=(0, 0.0, 8.0))                               # the frame behind the face
    b.box((12.2, 0.06, 4.1), 'board_white', at=(0, -0.24, 8.0))                           # the face
    b.box((12.4, 1.1, 0.08), 'steel_grey', at=(0, -0.8, 5.7))                             # the catwalk
    for x in (-6.0, -2.0, 2.0, 6.0):
        b.box((0.06, 0.06, 1.0), 'steel_grey', at=(x, -1.3, 6.2))
        b.box((0.06, 0.6, 0.06), 'steel_grey', at=(x, -1.0, 5.6))
    b.box((12.4, 0.05, 0.05), 'steel_grey', at=(0, -1.3, 6.7))
    for x in (-4.5, 0, 4.5):                                                               # lamps over the face
        b.box((0.06, 1.2, 0.06), 'steel_grey', at=(x, -0.8, 10.25))
        b.box((0.5, 0.25, 0.14), 'steel_grey', at=(x, -1.35, 10.25))
    return b.done()


def welcome_sign():
    b = Build('WelcomeSign')
    b.box((10.0, 0.6, 1.6), 'stone', at=(0, 0, 0.8), bevel=0.04)
    b.box((10.3, 0.75, 0.16), 'stone_cap', at=(0, 0, 1.68), bevel=0.03)
    for x in (-5.15, 5.15):
        b.box((0.9, 0.9, 2.1), 'stone', at=(x, 0, 1.05), bevel=0.04)
        b.box((1.05, 1.05, 0.16), 'stone_cap', at=(x, 0, 2.18), bevel=0.03)
    b.box((10.6, 1.6, 0.36), 'stone_cap', at=(0, -1.1, 0.18), bevel=0.03)                 # the planter's wall
    b.box((10.2, 1.2, 0.08), 'soil_bed', at=(0, -1.1, 0.34))
    import random
    rnd = random.Random(3)
    for k in range(22):
        x = -4.8 + k * 0.46; y = -1.1 + rnd.uniform(-0.3, 0.3)
        b.ball(0.26, 'leaf_shrub', at=(x, y, 0.55), sub=1, scale=(1, 1, 0.8), noise=0.2, seed=k)
        b.ball(0.08, 'flower_pink' if k % 3 else 'flower_white', at=(x + 0.1, y - 0.15, 0.74), sub=1)
    return b.done()


HUB = (0.0, -6.3, 85.7)


def turbine_tower():
    b = Build('TurbineTower')
    prof = [(0.0, 0.0), (2.4, 0.0), (2.2, 20.0), (1.75, 60.0), (1.45, 84.3), (0.0, 84.3)]
    b.lathe(prof, 'turbine', segs=24)
    b.box((5.0, 5.0, 0.6), 'concrete_p', at=(0, 0, -0.3))
    b.box((0.9, 0.12, 2.0), 'steel_grey', at=(0, -2.33, 0.3))                             # the door
    # the nacelle, from behind the tower to the hub's flange; the flange out to the rotor at HUB
    b.box((3.3, 9.0, 3.4), 'turbine', at=(0, 1.2, 84.0), bevel=0.4)
    b.cyl(1.4, 1.2, 3.1, 'turbine', at=(0, -3.2, HUB[2]), rot=RX(90), segs=20)
    b.cyl(0.28, 0.28, 0.25, 'turbine_red', at=(0, 4.8, 87.35), segs=10)                   # the aviation light
    return b.done()


def turbine_rotor():
    b = Build('TurbineRotor')                     # (about HUB: the nose toward -y, the blades in the plane y = 0.2)
    b.lathe([(0.0, -3.2), (0.6, -3.0), (1.6, -1.6), (2.0, 0.0), (2.0, 1.0), (0.0, 1.0)], 'turbine', segs=20, rot=RX(-90))
    for k in range(3):
        a = k * 2 * math.pi / 3
        n = 8
        for i in range(n):
            r0 = 1.8 + 40.0 * i / n; r1 = 1.8 + 40.0 * (i + 1) / n
            c0 = 3.4 - 2.8 * (i / n) ** 0.8; c1 = 3.4 - 2.8 * ((i + 1) / n) ** 0.8
            th = 25.0 * (1 - i / n)
            key = 'turbine_red' if i == n - 1 else 'turbine'
            b.box(((c0 + c1) / 2, 0.36 * (1 - 0.6 * i / n), r1 - r0 + 0.04), key, at=(math.sin(a) * r0, 0.2, math.cos(a) * r0),
                  rot=RY(math.degrees(a)) @ RZ(th), bevel=0.05)
    return b.done()


ALL = [pavilion, restroom, billboard, welcome_sign, turbine_tower, turbine_rotor]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = [fn() for fn in ALL]
    for ob in obs:
        co = [v.co.z for v in ob.data.vertices]
        if ob.name != 'TurbineRotor':
            assert min(co) > -0.35, (ob.name, 'below the ground', min(co))
        K.log(ob.name, 'dims', tuple(round(d, 2) for d in ob.dimensions), 'verts', len(ob.data.vertices), 'faces', len(ob.data.polygons))
    # (the blades clear the tower: the blade plane, 0.2 + 0.25 behind the hub, against the tower's widest radius
    # where the blades pass (1.75 m at 60 m and below their tips' 44 m), with a metre to spare)
    assert -(HUB[1] + 0.2) - 0.25 > 1.75 + 1.0, 'the blades hit the tower'
    out = os.path.abspath(os.path.join(OUT, 'country.glb'))
    report = K.bake_and_export(obs, out, size=SIZE, name='Country', samples=32)
    for n, r in report.items():
        K.log(n, r)
    if RENDERS:
        from mathutils import Vector
        os.makedirs(RENDERS, exist_ok=True)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24
        sc.render.resolution_x, sc.render.resolution_y = 2000, 800
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(sun)
        cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
        groups = [(0, 4), (4, 6)]
        for gi, (lo, hi) in enumerate(groups):
            x = 0.0
            for k in range(lo, hi):
                ob = obs[k]; wdt = max(ob.dimensions.x, 2.0)
                ob.location.x = x + wdt / 2; x += wdt + 3.0
            for k in range(lo, hi):
                obs[k].location.x -= x / 2
            if gi == 1:
                obs[4].location = (0, 0, 0); obs[5].location = HUB
            for k, ob in enumerate(obs):
                ob.hide_render = not (lo <= k < hi)
            hmax = max(obs[k].dimensions.z for k in range(lo, hi))
            span = max(x, hmax * 1.4)
            cz = hmax * 0.5
            cam.location = (0, -span * 0.95, cz + span * 0.12); cam.data.lens = 35
            cam.rotation_euler = (Vector((0, 0, cz)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(RENDERS, 'Country%d.jpg' % gi); sc.render.image_settings.file_format = 'JPEG'
            bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()

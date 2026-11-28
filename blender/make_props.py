"""The things on the sidewalks, for the game: made here with blender/propkit.py (shapes, materials, one baked
texture set for all of them), exported to city/assets/props.glb.

    python blender/make_props.py -- city/assets/props.glb [--renders DIR] [--size 2048]

  StreetBin  a municipal litter bin: green steel slats round a liner, a domed hood with its slot, an ash plate   0.95 m
  Cone       a traffic cone: a rubber base, two reflective collars                                                0.50 m
  CafeTable  a bistro table: a marble top in an aluminium band, a cast foot with four toes                        0.74 m
  CafeChair  a bistro chair: an aluminium frame, a woven seat (0.45 m) and back                                    0.86 m
  Planter    a concrete planter with a lip, soil and box shrubs                                                    0.95 m
  Recycle    a bottle recycling cage: a green frame, wire sides, the bottles inside                                1.25 m
  MailBox    a red post box on its pole: a rounded top, the slot under a hood, a door                              1.35 m
  Dumpster   a 1100 l wheeled container: tapered body, lid, handles, four castors                                  1.30 m
  Barrier    a steel pedestrian barrier (road works): a galvanised frame, bars, flat feet, a red and white plate   1.10 m
  SignPost   a street sign: a galvanised pole, two blue blades (the game writes the names on them)                  2.80 m
  Hydrant    a fire hydrant: flange and bolts, barrel, bonnet and nut, two outlets with caps                       0.78 m
  Bollard    a steel bollard: a domed top, a reflective band                                                       0.90 m
  Bench      a park bench: hardwood slats on cast-iron frames with armrests (seat at 0.46 m)                       0.86 m
  Railing    a pedestrian guard rail by a crossing: posts, rails and bars                                          1.00 m

Each stands on the ground at its origin (the game's axes: x right, y up, z forward). Its node's extras tell the
game how it moves when hit: its collision radius and height, its mass, how it goes (fly: it tumbles free; tip: it
falls over about its foot, as a pole does; break: the hydrant).
"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import propkit as K
from propkit import Build, RX, RY, RZ
from mathutils import Vector

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(A[0] if A and not A[0].startswith('--') else 'city/assets/props.glb')
RENDERS = os.path.abspath(A[A.index('--renders') + 1]) if '--renders' in A else None
SIZE = int(A[A.index('--size') + 1]) if '--size' in A else 2048


def ring_pts(r, z, n=24, cx=0.0, cy=0.0):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n)]


def street_bin():
    b = Build('StreetBin')
    b.cyl(0.15, 0.14, 0.022, 'iron', segs=24, bevel=0.006)                          # the foot plate
    for i in range(6):                                                               # its bolts
        a = 2 * math.pi * i / 6
        b.cyl(0.011, 0.011, 0.012, 'steel', at=(0.115 * math.cos(a), 0.115 * math.sin(a), 0.02), segs=6)
    b.cyl(0.055, 0.05, 0.14, 'paint_dkgreen', at=(0, 0, 0.02), segs=16, caps=False)  # the stem
    b.cyl(0.222, 0.225, 0.02, 'paint_green', at=(0, 0, 0.158), segs=32, bevel=0.006)  # the drum's floor
    b.cyl(0.204, 0.204, 0.6, 'plastic_black', at=(0, 0, 0.175), segs=24, caps=False)  # the liner behind the slats
    n = 22
    for k in range(n):                                                               # the slats
        a = 2 * math.pi * (k + 0.5) / n
        b.box((0.046, 0.013, 0.585), 'paint_green', at=(0.22 * math.cos(a), 0.22 * math.sin(a), 0.172), bevel=0.004,
              rot=RZ(math.degrees(a) + 90))
    for z in (0.21, 0.72):                                                           # the hoops
        b.tube(ring_pts(0.232, z, 32), 0.011, 'paint_green', segs=8, closed=True, bend=0.0)
    b.cyl(0.236, 0.236, 0.035, 'paint_green', at=(0, 0, 0.752), segs=40, bevel=0.008)  # the hood's rim
    # the hood: a low dome, its slot in front
    prof = [(0.238, 0.787), (0.232, 0.80), (0.215, 0.83), (0.18, 0.865), (0.12, 0.89), (0.06, 0.9), (0.0, 0.902)]
    b.lathe(prof, 'paint_green', segs=40)
    b.box((0.22, 0.07, 0.075), 'plastic_black', at=(0, -0.2, 0.778), bevel=0.02, rot=RX(-14))
    b.box((0.24, 0.02, 0.012), 'paint_green', at=(0, -0.235, 0.852), bevel=0.004, rot=RX(-14))   # (the slot's brow)
    b.cyl(0.075, 0.07, 0.012, 'steel', at=(0, 0.02, 0.9), segs=24, bevel=0.003)       # the ash plate
    b.box((0.11, 0.005, 0.07), 'paint_white', at=(0, -0.236, 0.42), bevel=0.002)      # the plate with its number
    ob = b.done()
    ob['r'], ob['h'], ob['mass'], ob['how'] = 0.26, 0.95, 15, 'fly'
    return ob


def cone():
    b = Build('Cone')
    b.box((0.38, 0.38, 0.028), 'rubber', bevel=0.03, segs=3)
    prof = [(0.16, 0.026), (0.152, 0.04), (0.128, 0.13), (0.112, 0.19), (0.095, 0.26), (0.08, 0.33), (0.06, 0.41),
            (0.042, 0.47), (0.03, 0.497), (0.0, 0.5)]
    b.lathe(prof, 'plastic_orange', segs=32)
    for z0, z1 in ((0.16, 0.225), (0.3, 0.345)):                                     # the reflective collars
        r0 = 0.152 - (z0 - 0.04) * (0.152 - 0.03) / 0.457 + 0.002; r1 = 0.152 - (z1 - 0.04) * (0.152 - 0.03) / 0.457 + 0.002
        b.lathe([(r0, z0), (r1, z1)], 'reflect', segs=32)
    ob = b.done()
    ob['r'], ob['h'], ob['mass'], ob['how'] = 0.19, 0.5, 3, 'fly'
    return ob


def cafe_table():
    b = Build('CafeTable')
    for i in range(4):                                                               # the foot's four toes
        a = math.radians(45 + 90 * i)
        b.prism([(0.0, 0.0), (0.26, 0.0), (0.27, 0.012), (0.26, 0.03), (0.0, 0.05)], 0.05, 'alu', axis='y',
                rot=RZ(math.degrees(a)), at=(0, 0, 0))
        b.cyl(0.022, 0.024, 0.012, 'rubber', at=(0.26 * math.cos(a), 0.26 * math.sin(a), -0.004), segs=12)
    b.cyl(0.05, 0.03, 0.12, 'alu', at=(0, 0, 0.04), segs=24, bevel=0.004)
    b.cyl(0.026, 0.026, 0.54, 'alu', at=(0, 0, 0.15), segs=20)
    b.cyl(0.1, 0.05, 0.03, 'alu', at=(0, 0, 0.67), segs=24, bevel=0.004)
    b.cyl(0.315, 0.315, 0.03, 'marble', at=(0, 0, 0.7), segs=48, bevel=0.006)
    b.lathe([(0.317, 0.698), (0.322, 0.702), (0.322, 0.732), (0.317, 0.736)], 'alu', segs=48)    # the edge band
    ob = b.done()
    ob['r'], ob['h'], ob['mass'], ob['how'] = 0.33, 0.74, 14, 'fly'
    return ob


def cafe_chair():
    b = Build('CafeChair')
    tr = 0.0115
    for sx in (-1, 1):                                                               # the legs, splayed a little
        b.tube([(sx * 0.215, -0.205, 0.0), (sx * 0.2, -0.19, 0.42)], tr, 'alu', segs=10)
        b.tube([(sx * 0.215, 0.235, 0.0), (sx * 0.195, 0.2, 0.42), (sx * 0.185, 0.235, 0.86)], tr, 'alu', segs=10, bend=0.06)
    b.tube([(-0.2, -0.19, 0.42), (0.2, -0.19, 0.42), (0.195, 0.2, 0.42), (-0.195, 0.2, 0.42)], tr, 'alu', segs=10,
           closed=True, bend=0.05)                                                   # the seat's frame
    b.tube([(-0.2, -0.19, 0.17), (-0.2, 0.2, 0.17)], 0.008, 'alu', segs=8)          # stretchers
    b.tube([(0.2, -0.19, 0.17), (0.2, 0.2, 0.17)], 0.008, 'alu', segs=8)
    b.box((0.39, 0.39, 0.028), 'rattan', at=(0, 0.005, 0.422), bevel=0.012)         # the woven seat (its top at 0.45)
    # the back: a curved woven band between the back legs, and its top rail
    pts = [(-0.185, 0.235, 0.86), (-0.09, 0.255, 0.865), (0.0, 0.26, 0.866), (0.09, 0.255, 0.865), (0.185, 0.235, 0.86)]
    b.tube(pts, tr, 'alu', segs=10, bend=0.02)
    for k in range(4):
        z = 0.6 + k * 0.06
        b.box((0.36, 0.012, 0.045), 'rattan', at=(0, 0.233 + (z - 0.6) * 0.06, z), bevel=0.004, rot=RX(-6))
    ob = b.done()
    ob['r'], ob['h'], ob['mass'], ob['how'], ob['seat'] = 0.25, 0.86, 4, 'fly', 0.45
    return ob


def planter():
    b = Build('Planter')
    b.box((1.0, 0.5, 0.44), 'concrete', bevel=0.02)                                  # the body
    b.box((1.04, 0.54, 0.06), 'concrete', at=(0, 0, 0.44), bevel=0.018)             # the lip
    b.box((0.92, 0.42, 0.03), 'soil', at=(0, 0, 0.465))
    for i, (x, y, r, sc) in enumerate(((-0.28, 0.0, 0.25, 1.0), (0.04, 0.02, 0.29, 1.08), (0.31, -0.02, 0.23, 0.95))):
        b.ball(r, 'leaf', at=(x, y, 0.5 + r * 0.72), sub=3, scale=(1.0, 0.95, 0.82 * sc), noise=0.12, seed=i)
    ob = b.done(sharp=60)
    ob['r'], ob['h'], ob['mass'], ob['how'] = 0.55, 0.95, 160, 'fly'
    return ob


def recycle():
    b = Build('Recycle')
    W, D, H = 0.8, 0.55, 1.25
    # the frame: corner posts and rails (square tube), painted green
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box((0.035, 0.035, H), 'paint_green', at=(sx * (W / 2 - 0.0175), sy * (D / 2 - 0.0175), 0), bevel=0.004)
    for z in (0.02, 0.62, H - 0.035):
        for sy in (-1, 1):
            b.box((W, 0.03, 0.035), 'paint_green', at=(0, sy * (D / 2 - 0.0175), z), bevel=0.004)
        for sx in (-1, 1):
            b.box((0.03, D, 0.035), 'paint_green', at=(sx * (W / 2 - 0.0175), 0, z), bevel=0.004)
    b.box((W, D, 0.02), 'paint_green', at=(0, 0, H - 0.02), bevel=0.004)            # the roof
    # the wire mesh: vertical wires on all sides, with the round opening in front
    for x in [(-W / 2 + 0.05) + i * 0.0583 for i in range(13)]:
        for sy in (-1, 1):
            if sy < 0 and abs(x) < 0.13:
                b.tube([(x, sy * (D / 2 - 0.012), 0.05), (x, sy * (D / 2 - 0.012), 0.86)], 0.0035, 'galv', segs=5)
            else:
                b.tube([(x, sy * (D / 2 - 0.012), 0.05), (x, sy * (D / 2 - 0.012), H - 0.04)], 0.0035, 'galv', segs=5)
    for y in [(-D / 2 + 0.05) + i * 0.0563 for i in range(9)]:
        for sx in (-1, 1):
            b.tube([(sx * (W / 2 - 0.012), y, 0.05), (sx * (W / 2 - 0.012), y, H - 0.04)], 0.0035, 'galv', segs=5)
    for z in [0.05 + i * 0.12 for i in range(10)]:
        for sy in (-1, 1):
            if sy < 0 and 0.86 < z < 1.18:
                for x0, x1 in ((-W / 2 + 0.02, -0.15), (0.15, W / 2 - 0.02)):
                    b.tube([(x0, sy * (D / 2 - 0.01), z), (x1, sy * (D / 2 - 0.01), z)], 0.0035, 'galv', segs=5)
            else:
                b.tube([(-W / 2 + 0.02, sy * (D / 2 - 0.01), z), (W / 2 - 0.02, sy * (D / 2 - 0.01), z)], 0.0035, 'galv', segs=5)
        for sx in (-1, 1):
            b.tube([(sx * (W / 2 - 0.01), -D / 2 + 0.02, z), (sx * (W / 2 - 0.01), D / 2 - 0.02, z)], 0.0035, 'galv', segs=5)
    # the opening's ring, upright on the front
    b.tube([(0.14 * math.cos(2 * math.pi * i / 24), -D / 2 - 0.006, 1.02 + 0.14 * math.sin(2 * math.pi * i / 24)) for i in range(24)],
           0.012, 'paint_green', segs=8, closed=True, bend=0.0)
    # the bottles, heaped inside
    import random
    R = random.Random(7)
    cols = ['plastic_teal', 'plastic_white', 'plastic_green', 'plastic_blue', 'plastic_white']
    for i in range(26):
        x, y = R.uniform(-W / 2 + 0.1, W / 2 - 0.1), R.uniform(-D / 2 + 0.1, D / 2 - 0.1)
        z = 0.08 + (i // 9) * 0.1 + R.uniform(0, 0.05)
        prof = [(0.0, 0.0), (0.04, 0.0), (0.042, 0.02), (0.042, 0.18), (0.03, 0.23), (0.014, 0.26), (0.014, 0.29), (0.0, 0.29)]
        b.lathe(prof, cols[i % len(cols)], segs=10, at=(x, y, z + 0.042),
                rot=RZ(R.uniform(0, 360)) @ RY(90 + R.uniform(-25, 25)))
    ob = b.done()
    ob['r'], ob['h'], ob['mass'], ob['how'], ob['box'] = 0.45, 1.25, 45, 'fly', [0.4, 0.28]
    return ob


def mail_box():
    b = Build('MailBox')
    b.cyl(0.11, 0.1, 0.02, 'iron', segs=24, bevel=0.005)
    b.cyl(0.042, 0.042, 0.84, 'paint_grey', at=(0, 0, 0.02), segs=16)
    b.box((0.12, 0.1, 0.06), 'paint_grey', at=(0, 0, 0.8), bevel=0.01)               # the bracket
    b.box((0.44, 0.31, 0.44), 'paint_red', at=(0, 0, 0.84), bevel=0.03)              # the box
    b.prism([(-0.155, 0.0), (0.155, 0.0), (0.12, 0.08), (0.0, 0.11), (-0.12, 0.08)], 0.44, 'paint_red', axis='x',
            at=(0, 0, 1.27), bevel=0.01)                                             # its rounded top
    b.box((0.4, 0.012, 0.36), 'paint_red', at=(0, -0.158, 0.88), bevel=0.006)        # the door
    b.box((0.26, 0.03, 0.03), 'plastic_black', at=(0, -0.16, 1.2), bevel=0.006)      # the slot
    b.box((0.3, 0.06, 0.012), 'paint_red', at=(0, -0.18, 1.235), bevel=0.004, rot=RX(12))   # its hood
    b.cyl(0.012, 0.012, 0.02, 'steel', at=(0.15, -0.165, 0.95), segs=12, rot=RX(90))  # the lock
    b.box((0.2, 0.004, 0.12), 'paint_white', at=(0, -0.166, 1.02), bevel=0.003)      # the plate (collection times)
    b.box((0.16, 0.004, 0.035), 'paint_yellow', at=(0, -0.166, 1.15), bevel=0.002)
    ob = b.done()
    ob['r'], ob['h'], ob['mass'], ob['how'] = 0.25, 1.38, 22, 'tip'
    return ob


def dumpster():
    b = Build('Dumpster')
    vs = b.box((1.26, 0.98, 1.0), 'plastic_dkgreen', at=(0, 0, 0.17), bevel=0.04, segs=3)
    for v in vs:                                                                     # (tapered: wider at the top)
        k = (v.co.z - 0.17) / 1.0
        v.co.x *= 1.0 + 0.05 * k; v.co.y *= 1.0 + 0.07 * k
    b.box((1.4, 1.1, 0.07), 'plastic_dkgreen', at=(0, 0.005, 1.17), bevel=0.025)    # the lid
    b.box((1.3, 0.06, 0.05), 'plastic_dkgreen', at=(0, 0.55, 1.13), bevel=0.015)   # its hinge bar
    for x in (-0.42, 0.42):                                                          # the lid's handles
        b.tube([(x - 0.1, -0.56, 1.2), (x - 0.1, -0.6, 1.2), (x + 0.1, -0.6, 1.2), (x + 0.1, -0.56, 1.2)], 0.012, 'plastic_black', segs=8, bend=0.02)
    b.tube([(-0.55, -0.53, 1.02), (-0.55, -0.6, 1.02), (0.55, -0.6, 1.02), (0.55, -0.53, 1.02)], 0.016, 'galv', segs=10, bend=0.04)  # the push bar
    for sx in (-1, 1):                                                               # the lifting trunnions
        b.cyl(0.035, 0.035, 0.06, 'galv', at=(sx * 0.66, 0, 0.88), segs=16, rot=RY(90 * sx))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 0.5, sy * 0.36
            b.box((0.1, 0.1, 0.02), 'galv', at=(x, y, 0.15), bevel=0.004)             # the castor's plate
            b.box((0.016, 0.07, 0.07), 'galv', at=(x - 0.03, y, 0.08), bevel=0.003)
            b.box((0.016, 0.07, 0.07), 'galv', at=(x + 0.03, y, 0.08), bevel=0.003)
            b.cyl(0.075, 0.075, 0.045, 'rubber', at=(x - 0.0225, y, 0.075), segs=20, rot=RY(90), bevel=0.01)
    b.box((0.34, 0.006, 0.18), 'paint_white', at=(0, -0.53, 0.62), bevel=0.003, rot=RX(-4))   # the council's plate
    ob = b.done()
    ob['r'], ob['h'], ob['mass'], ob['how'], ob['box'] = 0.95, 1.3, 240, 'fly', [0.72, 0.56]
    return ob


def barrier():
    b = Build('Barrier')
    W, H0, H1 = 1.32, 0.12, 1.08
    b.tube([(-W / 2, 0, H0), (-W / 2, 0, H1), (W / 2, 0, H1), (W / 2, 0, H0), (-W / 2, 0, H0)], 0.019, 'galv', segs=12, bend=0.04)
    n = 13
    for i in range(n):
        x = -W / 2 + (i + 1) * W / (n + 1)
        b.tube([(x, 0, H0), (x, 0, H1)], 0.008, 'galv', segs=8)
    for sx in (-1, 1):                                                               # the feet: flat bars, the legs into them
        x = sx * (W / 2 + 0.02)
        b.box((0.05, 0.62, 0.008), 'galv', at=(x, 0, 0.0), bevel=0.003)
        b.tube([(sx * W / 2, 0, H0), (x, 0, 0.008)], 0.016, 'galv', segs=10)
        for sy in (-1, 1):
            b.box((0.06, 0.06, 0.012), 'rubber', at=(x, sy * 0.28, -0.003), bevel=0.004)
    b.box((0.5, 0.01, 0.14), 'reflect', at=(0, -0.022, 0.86), bevel=0.003)          # the plate: red and white
    for k in range(4):
        b.box((0.07, 0.012, 0.15), 'reflect_red', at=(-0.19 + k * 0.125, -0.022, 0.855), bevel=0.002, rot=RY(35))
    ob = b.done()
    ob['r'], ob['h'], ob['mass'], ob['how'], ob['box'] = 0.7, 1.1, 14, 'fly', [0.7, 0.3]
    return ob


def sign_post():
    b = Build('SignPost')
    b.cyl(0.07, 0.065, 0.02, 'iron', segs=20, bevel=0.005)
    b.cyl(0.035, 0.035, 2.78, 'galv', at=(0, 0, 0.02), segs=20)
    b.lathe([(0.037, 2.8), (0.037, 2.81), (0.03, 2.83), (0.015, 2.845), (0.0, 2.85)], 'galv', segs=20)
    # the blades (the game writes the street names on their faces: 2.37..2.51 high, 0.06..0.70 along)
    for z, along_y in ((2.45, False), (2.2, True)):
        if along_y:
            b.box((0.025, 0.7, 0.2), 'paint_blue', at=(0, 0.38, z - 0.1), bevel=0.006)
            for zz in (z - 0.093, z + 0.087):
                b.box((0.027, 0.68, 0.006), 'paint_white', at=(0, 0.38, zz), bevel=0.001)
            b.box((0.08, 0.06, 0.05), 'steel', at=(0, 0.02, z - 0.025), bevel=0.008)   # the clamp
        else:
            b.box((0.7, 0.025, 0.2), 'paint_blue', at=(0.38, 0, z - 0.1), bevel=0.006)
            for zz in (z - 0.093, z + 0.087):
                b.box((0.68, 0.027, 0.006), 'paint_white', at=(0.38, 0, zz), bevel=0.001)
            b.box((0.06, 0.08, 0.05), 'steel', at=(0.02, 0, z - 0.025), bevel=0.008)
    ob = b.done()
    ob['r'], ob['h'], ob['mass'], ob['how'] = 0.15, 2.85, 12, 'tip'
    return ob


def hydrant():
    b = Build('Hydrant')
    prof = [(0.0, 0.0), (0.145, 0.0), (0.145, 0.035), (0.11, 0.045), (0.1, 0.06), (0.1, 0.5), (0.118, 0.51),
            (0.122, 0.55), (0.11, 0.565), (0.095, 0.6), (0.07, 0.64), (0.045, 0.66), (0.0, 0.665)]
    b.lathe(prof, 'paint_red', segs=36)
    for i in range(8):                                                               # the flange's bolts
        a = 2 * math.pi * (i + 0.5) / 8
        b.cyl(0.012, 0.012, 0.018, 'steel', at=(0.128 * math.cos(a), 0.128 * math.sin(a), 0.035), segs=6)
    b.prism([(0.03 * math.cos(2 * math.pi * i / 5), 0.03 * math.sin(2 * math.pi * i / 5)) for i in range(5)], 0.045,
            'paint_red', axis='z', at=(0, 0, 0.685), bevel=0.003)                    # the operating nut
    for sx in (-1, 1):                                                               # the outlets and their caps
        b.cyl(0.048, 0.044, 0.09, 'paint_red', at=(sx * 0.09, 0, 0.4), segs=24, rot=RY(90 * sx), caps=False)
        b.cyl(0.058, 0.058, 0.04, 'paint_yellow', at=(sx * 0.175, 0, 0.4), segs=24, rot=RY(90 * sx), bevel=0.006)
        b.prism([(0.022 * math.cos(2 * math.pi * i / 5), 0.022 * math.sin(2 * math.pi * i / 5)) for i in range(5)], 0.02,
                'paint_yellow', axis='x', at=(sx * 0.222, 0, 0.4))
    b.cyl(0.124, 0.124, 0.018, 'paint_yellow', at=(0, 0, 0.53), segs=36, bevel=0.004)   # a yellow band
    ob = b.done()
    ob['r'], ob['h'], ob['mass'], ob['how'] = 0.2, 0.72, 90, 'break'
    return ob


def bollard():
    b = Build('Bollard')
    b.cyl(0.095, 0.095, 0.015, 'iron', segs=24, bevel=0.004)
    prof = [(0.07, 0.0), (0.07, 0.8), (0.066, 0.83), (0.05, 0.865), (0.025, 0.88), (0.0, 0.884)]
    b.lathe(prof, 'paint_black', segs=28)
    b.lathe([(0.0715, 0.68), (0.0715, 0.74)], 'reflect', segs=28)
    b.lathe([(0.072, 0.1), (0.072, 0.12)], 'steel', segs=28)
    ob = b.done()
    ob['r'], ob['h'], ob['mass'], ob['how'] = 0.08, 0.88, 40, 'tip'
    return ob


def bench():
    b = Build('Bench')
    # the frames: cast iron, a curved side with the armrest
    parts = [[(0.0, 0.0), (0.07, 0.0), (0.09, 0.42), (0.03, 0.42)],                    # the front leg
             [(0.44, 0.0), (0.51, 0.0), (0.51, 0.42), (0.6, 0.9), (0.54, 0.91), (0.45, 0.44)],   # the back leg and back
             [(0.0, 0.38), (0.52, 0.38), (0.52, 0.42), (0.0, 0.42)],                  # the seat's rail
             [(0.04, 0.42), (0.08, 0.42), (0.08, 0.62), (0.04, 0.62)],                # the armrest's post
             [(-0.03, 0.62), (0.16, 0.62), (0.16, 0.66), (-0.03, 0.66)]]              # the armrest
    for x in (-0.76, 0.76):
        for poly in parts:
            b.prism(poly, 0.05, 'iron', axis='x', at=(x, 0.0, 0.0), bevel=0.006)
    # the seat: five slats; the back: three, leaning back
    for k in range(5):
        y = 0.03 + k * 0.088
        b.box((1.8, 0.075, 0.035), 'wood', at=(0, y + 0.0375, 0.425), bevel=0.008)
    for k in range(3):
        z = 0.56 + k * 0.115
        y = 0.47 + (z - 0.47) * 0.22
        b.box((1.8, 0.03, 0.085), 'wood', at=(0, y, z), bevel=0.008, rot=RX(-12))
    for x in (-0.6, 0.0, 0.6):                                                       # bolts' heads on the slats
        for k in range(5):
            b.cyl(0.008, 0.008, 0.004, 'steel', at=(x, 0.0675 + k * 0.088, 0.46), segs=8)
    ob = b.done(sharp=35)
    ob['r'], ob['h'], ob['mass'], ob['how'], ob['seat'] = 0.95, 0.92, 45, 'fly', 0.46
    return ob


def railing():
    b = Build('Railing')
    W = 2.0
    for x in (-W / 2, W / 2):
        b.cyl(0.032, 0.032, 1.0, 'paint_dkgreen', at=(x, 0, 0), segs=16)
        b.lathe([(0.034, 1.0), (0.034, 1.01), (0.025, 1.03), (0.0, 1.04)], 'paint_dkgreen', segs=16, at=(x, 0, 0))
        b.cyl(0.06, 0.06, 0.02, 'iron', at=(x, 0, 0), segs=16, bevel=0.004)
    for z in (0.15, 0.95):
        b.tube([(-W / 2, 0, z), (W / 2, 0, z)], 0.022, 'paint_dkgreen', segs=12)
    for i in range(15):
        x = -W / 2 + (i + 1) * W / 16
        b.tube([(x, 0, 0.15), (x, 0, 0.95)], 0.009, 'paint_dkgreen', segs=8)
    ob = b.done()
    ob['r'], ob['h'], ob['mass'], ob['how'], ob['box'] = 1.0, 1.04, 30, 'tip', [1.0, 0.05]
    return ob


THINGS = [street_bin, cone, cafe_table, cafe_chair, planter, recycle, mail_box, dumpster, barrier, sign_post,
          hydrant, bollard, bench, railing]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = [fn() for fn in THINGS]
    for ob in obs:
        co = [v.co.z for v in ob.data.vertices]
        assert min(co) > -0.006, (ob.name, 'below the ground', min(co))
    report = K.bake_and_export(obs, OUT, size=SIZE, name='Props', samples=24)
    for n, r in report.items():
        K.log(n, r)
    if RENDERS:                                                 # a line-up in the studio
        os.makedirs(RENDERS, exist_ok=True)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = True
        sc.render.resolution_x, sc.render.resolution_y = 1800, 700
        x = 0.0
        for ob in obs:
            w = max(ob.dimensions.x, 0.6)
            ob.location.x = x + w / 2; x += w + 0.35
        for ob in obs:
            ob.location.x -= x / 2
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.82, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(sun)
        import bmesh
        bmg = bmesh.new(); bmesh.ops.create_grid(bmg, x_segments=1, y_segments=1, size=30)
        gm = bpy.data.meshes.new('g'); bmg.to_mesh(gm); g = bpy.data.objects.new('g', gm); sc.collection.objects.link(g)
        gmat = bpy.data.materials.new('G'); gmat.use_nodes = True
        gmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.45, 0.45, 0.44, 1); g.data.materials.append(gmat)
        cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
        cam.location = (0, -9.5, 2.4); cam.data.lens = 24
        cam.rotation_euler = (Vector((0, 0, 0.8)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RENDERS, 'props.jpg'); sc.render.image_settings.file_format = 'JPEG'
        bpy.ops.render.render(write_still=True)
        for ob in obs:                                          # close-ups, three at a time
            pass


main()

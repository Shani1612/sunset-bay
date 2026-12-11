"""The highway's heavy traffic, for the game: made with blender/propkit.py, exported to city/assets/trucks.glb.

    python blender/make_trucks.py [--size 2048] [--renders DIR]

Original designs (no makers' names or marks), North-American style. Every model stands on z = 0, its front toward
-y (the game's +z), its origin where it turns:

  Tractor_A/B/C  a long-nose sleeper tractor (red, white, dark blue), each with its own accent stripe: a rounded
                 hood sloping to a chrome grille, flared front fenders over the steer wheels, headlamps in the
                 fenders, a wrapped chrome bumper; a cab with a raked two-piece windscreen, doors, west-coast
                 mirrors, a sun visor and marker lamps; a mid-roof sleeper with its roof fairing and side
                 extenders; chrome fuel tanks on straps, steps, a tool box, air cleaners, twin exhaust stacks with
                 heat shields, air horns; quarter fenders and mud flaps over the drive tandem, the fifth wheel,
                 the air lines. Its origin the tandem's centre, the fifth wheel 0.3 m ahead of it.
  Trailer_A      a 53' dry van, white: composite side panels between logistic posts, rails, aerodynamic side
                 skirts, a sliding rear tandem on air bags, landing gear with its crank, crossmembers under the
                 floor, the rear frame with two swing doors (locking bars, handles, hinges), lamps, an under-ride
                 bumper, red-and-white reflective tape. Its origin the kingpin (1.0 m behind the trailer's front)
  Trailer_B      the same with a blue band and grey pinstripes along its sides
  Trailer_R      a refrigerated van: a reefer unit on its front, its fuel tank under the floor
  Tanker         a stainless fuel tanker: an elliptical barrel with stiffening rings, manholes inside rollover
                 rails, a catwalk, hose tubes, the valve cabinet, a rear ladder, fenders over the tandem
  BoxTruck       a 26-foot cab-over straight truck: a rounded cab over the front axle, a big windscreen, an
                 aluminium box with rub rails and a roll-up door. Its origin the rear axle
  Coach          an intercity coach, 13.7 m, three axles: a rounded front with a raked windscreen and a sign, a
                 band of tinted side windows, wheel arches, luggage bays, bug-eye mirrors, the air-conditioning
                 on its roof. Its origin the drive axle

Wheels are lathed: tyres with rounded shoulders, dished rims, hubs and lug nuts (duals on the drive axles). (v37)
They are models of their own (TkWheel, TkWheelC with a chrome rim, TkDual a pair), each about its axle along x at
the origin, the outer face toward +x; the models' extras list their wheels: 'wheels': [[model, x, y, r], ...].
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

# (vehicle paint: clean and glossy (the kit's 'paint' darkens edges and corners, which blotches big panels); the
# metals brighter and less mirror-like, since the game's sky reflection is plain)
K.SPEC.update({'chrome': ('#d3d6d8', 0.14, 0.55, 'plain'), 'galv': ('#b2b7bb', 0.38, 0.4, 'plain')})
K.SPEC.update({
    'cab_red': ('#9f1712', 0.22, 0.0, 'plain'), 'cab_white': ('#ecebe7', 0.25, 0.0, 'plain'),
    'cab_blue': ('#1a2f57', 0.22, 0.0, 'plain'), 'acc_silver': ('#a9adb2', 0.3, 0.5, 'plain'),
    'acc_black': ('#141516', 0.3, 0.0, 'plain'), 'acc_gold': ('#c49a3c', 0.3, 0.4, 'plain'),
    'van_white': ('#e6e5e0', 0.5, 0.0, 'plain'), 'van_band': ('#2b4f86', 0.45, 0.0, 'plain'),
    'van_grey': ('#8b9096', 0.45, 0.0, 'plain'), 'skirt': ('#d9dad6', 0.55, 0.0, 'plastic'),
    'tank_steel': ('#cdd1d4', 0.22, 0.35, 'plain'), 'tyre': ('#1a1b1d', 0.9, 0.0, 'rubber'),
    'rim': ('#c4c8cb', 0.28, 0.5, 'plain'), 'glass_cab': ('#1b242a', 0.05, 0.0, 'plain'),
    'lamp': ('#f4f2ea', 0.08, 0.0, 'plain'), 'lamp_amber': ('#ea9a22', 0.15, 0.0, 'plain'),
    'lamp_red': ('#b3150f', 0.15, 0.0, 'plain'), 'coach_body': ('#ebebe8', 0.25, 0.0, 'plain'),
    'coach_band': ('#2f7b88', 0.3, 0.0, 'plain'), 'coach_band2': ('#1f3d68', 0.3, 0.0, 'plain'),
    'chassis': ('#1e2022', 0.6, 0.2, 'plain'), 'grille_dark': ('#0e0f10', 0.5, 0.3, 'plain'),
    'box_alu': ('#dfe1e2', 0.4, 0.25, 'plain'), 'sign_amber': ('#f0a428', 0.3, 0.0, 'plain'),
})


# ---------------------------------------------------------------- shapes
def rrect(w, h, rb, rt, wt=None, z0=0.0, n=3):
    """A cross-section (x, z): bottom width w, top width wt, height h from z0, its corners rounded (rb, rt).
    Always 4 (n + 1) points, counter-clockwise, so sections of one loft match."""
    wt = w if wt is None else wt
    rb, rt = max(rb, 0.004), max(rt, 0.004)
    cs = [(w / 2 - rb, z0 + rb, rb, -90), (wt / 2 - rt, z0 + h - rt, rt, 0),
          (-wt / 2 + rt, z0 + h - rt, rt, 90), (-w / 2 + rb, z0 + rb, rb, 180)]
    pts = []
    for x, z, r, a0 in cs:
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((x + r * math.cos(a), z + r * math.sin(a)))
    return pts


def loft(b, key, rings, caps=(True, True), smooth=True):
    """Skin rings of 3-D points (each the same count) into a surface, closing its ends."""
    bm = b.bm
    before = set(bm.faces)
    R = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(R[0])
    for P, Q in zip(R[:-1], R[1:]):
        for i in range(n):
            bm.faces.new((P[i], P[(i + 1) % n], Q[(i + 1) % n], Q[i]))
    if caps[0]:
        bm.faces.new(R[0][::-1])
    if caps[1]:
        bm.faces.new(R[-1])
    faces = [f for f in bm.faces if f not in before]
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    b._set(faces, key, smooth)
    return R


def sec_y(y, pts, dx=0.0):
    """A cross-section (x, z) placed across y."""
    return [(x + dx, y, z) for x, z in pts]


def arc(b, key, yc, zc, R, x0, x1, a0, a1, th=0.03, n=10):
    """A curved fender: a band between x0 and x1 bent round the axis (y = yc, z = zc) at radius R, from angle a0
    to a1 (0 at the front, 90 on top, 180 at the back)."""
    rings = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        c, s = -math.cos(a), math.sin(a)
        rings.append([(x0, yc + c * R, zc + s * R), (x1, yc + c * R, zc + s * R),
                      (x1, yc + c * (R + th), zc + s * (R + th)), (x0, yc + c * (R + th), zc + s * (R + th))])
    loft(b, key, rings)


# (v37) the wheels are not in the models' meshes: the game draws them, turning. Each model's extras list them
# ('wheels': [[model, x, y, r], ...], x the wheel's (a dual pair's) middle); the wheel models (TkWheel, TkWheelC: a
# chrome rim; TkDual: a pair), r 0.52, about their axle along x at the origin, their outer face toward +x (the game
# turns the left ones round)
WH = []
TW = {('rim', False): 'TkWheel', ('chrome', False): 'TkWheelC', ('rim', True): 'TkDual'}
WR, WW = 0.52, 0.3


def wheel(b, x, y, r=0.52, w=0.3, dual=False, rim='rim', hub='chrome', nuts=10):
    """A wheel's (or a dual pair's) place at (x, y): kept for the game."""
    s = 1 if x > 0 else -1
    WH.append([TW[(rim, dual)], round(x - s * (w + 0.035) / 2 if dual else x, 4), round(y, 4), round(r, 4)])


def wheel_model(name, rim='rim', hub='chrome', dual=False, nuts=10):
    """A wheel (dual: a pair) about its axle along x at the origin: lathed tyre(s), a dished rim, a hub, lug nuts on
    the outer face (+x)."""
    b = Build(name)
    r, w = WR, WW
    rot = RY(90)                                           # (the lathe's z toward the outside)
    hw = w / 2
    offs = [(w + 0.035) / 2, -(w + 0.035) / 2] if dual else [0.0]
    for o in offs:
        prof = [(r * 0.62, -hw), (r * 0.88, -hw - 0.006), (r * 0.965, -hw + 0.022), (r, -hw + 0.065),
                (r, hw - 0.065), (r * 0.965, hw - 0.022), (r * 0.88, hw + 0.006), (r * 0.62, hw)]
        b.lathe(prof, 'tyre', segs=22, at=(o, 0, 0), rot=rot)
    xo = offs[0] + hw - 0.004                               # (the outer tyre's outer face)
    prof = [(r * 0.64, 0.0), (r * 0.6, -0.025), (r * 0.42, -0.06), (r * 0.31, -0.065), (r * 0.27, -0.03),
            (r * 0.2, -0.02), (r * 0.15, 0.03 if hub else -0.02), (0, 0.05 if hub else -0.02)]
    b.lathe(prof[:5], rim, segs=22, at=(xo, 0, 0), rot=rot)
    b.lathe(prof[4:], hub or rim, segs=16, at=(xo, 0, 0), rot=rot)
    if dual:                                                # (the inner tyre's rim, seen between them)
        b.lathe(prof[:4], rim, segs=22, at=(offs[1] + hw - 0.004, 0, 0), rot=rot)
    for k in range(nuts):
        a = 2 * math.pi * k / nuts
        b.cyl(0.017, 0.015, 0.035, 'chrome', at=(xo - 0.058, math.cos(a) * r * 0.36, math.sin(a) * r * 0.36),
              rot=rot, segs=6)
    ob = b.done()
    ob['axle'] = 1
    return ob


def axle(b, y, dual, track=0.98, r=0.52, rim='rim', hub='chrome'):
    for x in (-track, track):
        wheel(b, x, y, r, dual=dual, rim=rim, hub=hub)
    b.cyl(0.07, 0.07, 2 * track, 'chassis', at=(-track, y, r), rot=RY(90), segs=8)


def tube(b, key, pts, r, segs=10, bend=0.08):
    b.tube(pts, r, key, segs=segs, bend=bend)


# ---------------------------------------------------------------- the tractor
SY = -6.0                                                  # (its steer axle)
ROOF = [(-4.85, 2.15), (-4.8, 2.2), (-4.38, 3.08), (-4.25, 3.18), (-3.95, 3.36), (-3.6, 3.62), (-3.25, 3.85),
        (-2.85, 3.97), (-2.4, 4.0), (-1.95, 4.0)]
CAB_W, CAB_K = 2.44, 0.07                                  # (its width at the sill, the sides leaning in)


def cab_x(z):
    return CAB_W / 2 - CAB_K * (z - 0.95)


def tractor(name, paint, accent):
    b = Build(name)
    # the frame: two rails and crossmembers
    for x in (-0.47, 0.47):
        b.box((0.1, 8.9, 0.28), 'chassis', at=(x, -2.75, 0.7))
    for y in (-6.9, -4.8, -2.9, -1.5, 0.0, 1.45):
        b.box((0.84, 0.12, 0.2), 'chassis', at=(0, y, 0.74))
    axle(b, SY, False, 1.03, rim='chrome', hub='chrome')
    for y in (-0.68, 0.68):
        axle(b, y, True, 0.84)
    # the bumper: chrome, wrapped round the corners
    rings = []
    for i in range(13):
        x = -1.27 + 2.54 * i / 12
        yo = 0.17 * (x / 1.27) ** 2
        rings.append([(x, -7.4 + yo + a, 0.42 + z) for a, z in rrect(0.32, 0.44, 0.07, 0.07, n=2)])
    loft(b, 'chrome', rings)
    b.box((1.7, 0.25, 0.12), 'chassis', at=(0, -7.35, 0.32))                         # (its valance)
    # the hood: a rounded nose sloping down to the grille
    rings = [sec_y(-7.37, rrect(1.5, 0.86, 0.03, 0.2, 1.4, 1.0))]
    for i in range(9):
        t = i / 8
        y = -7.3 + t * 2.45
        w = 1.64 + 0.34 * (3 * t * t - 2 * t ** 3)
        top = 1.9 + 0.25 * t
        rings.append(sec_y(y, rrect(w, top - 0.95, 0.03, 0.27, w * 0.93, 0.95)))
    loft(b, paint, rings)
    for s in (-1, 1):                                                                 # (louvres on its sides)
        for k in range(4):
            b.box((0.02, 0.5, 0.035), 'grille_dark', at=(s * 0.985, -5.45, 1.45 + k * 0.09))
    # the grille: a chrome surround, dark mesh, bars
    b.box((1.36, 0.06, 0.92), 'chrome', at=(0, -7.42, 0.97), bevel=0.035)
    b.box((1.2, 0.03, 0.8), 'grille_dark', at=(0, -7.46, 1.03))
    for k in range(8):
        b.box((1.18, 0.03, 0.025), 'chrome', at=(0, -7.48, 1.07 + k * 0.1))
    for x in (-0.3, 0.0, 0.3):
        b.box((0.025, 0.03, 0.8), 'chrome', at=(x, -7.48, 1.03))
    # the front fenders, flared over the steer wheels, the headlamps in their fronts
    for s in (-1, 1):
        rings = []
        for i in range(15):
            y = -7.15 + 2.3 * i / 14
            d = y - SY
            zt = 1.42 - 0.42 * (d / 1.15) ** 2 if d < 0 else 1.42 - 0.55 * (d / 1.15) ** 2
            rings.append(sec_y(y, rrect(0.52, 0.32, 0.02, 0.15, 0.48, zt - 0.32), s * 1.06))
        loft(b, paint, rings)
        arc(b, 'grille_dark', SY, 0.52, 0.6, s * 0.8, s * 1.3, 15, 150, th=0.02)       # (the wheel well's liner)
        b.box((0.46, 0.09, 0.24), 'chrome', at=(s * 1.03, -7.13, 1.0), bevel=0.03)
        b.box((0.4, 0.02, 0.17), 'lamp', at=(s * 1.03, -7.18, 1.035))
        b.box((0.12, 0.02, 0.1), 'lamp_amber', at=(s * 1.29, -7.0, 1.08))
        # an air cleaner on the cowl, a hood mirror
        b.cyl(0.21, 0.21, 0.9, 'chrome', at=(s * 1.17, -5.05, 1.0), segs=20, bevel=0.04)
        b.box((0.05, 0.05, 0.5), 'chassis', at=(s * 1.0, -5.05, 1.2))
        tube(b, 'chassis', [(s * 0.95, -6.8, 1.35), (s * 1.3, -6.85, 1.55), (s * 1.3, -6.85, 1.75)], 0.012, 6, 0.04)
        b.box((0.05, 0.13, 0.16), 'chrome', at=(s * 1.31, -6.85, 1.72), bevel=0.02)
    # the cab and sleeper: one body under a roof that rises over the windscreen to the sleeper's height
    rings = []
    for y, top in ROOF:
        h = top - 0.95
        rings.append(sec_y(y, rrect(CAB_W, h, 0.04, 0.24, CAB_W - 2 * CAB_K * h, 0.95)))
    loft(b, paint, rings)
    # the accent stripe along it
    for s in (-1, 1):
        b.prism([(-4.82, 1.52), (-1.97, 1.52), (-1.97, 1.68), (-4.82, 1.68)], 0.03, accent, axis='x',
                at=(s * cab_x(1.6), 0, 0))
    # the windscreen: two panes in a rubber frame, raked back
    ws = math.atan2(0.42, 0.88)
    b.box((2.06, 0.02, 0.96), 'rubber', at=(0, -4.81, 2.19), rot=RX(-math.degrees(ws)))
    for x in (-0.52, 0.52):
        b.box((0.98, 0.02, 0.86), 'glass_cab', at=(x, -4.826, 2.24), rot=RX(-math.degrees(ws)))
    b.box((2.08, 0.4, 0.05), 'grille_dark', at=(0, -4.52, 3.06), rot=RX(12))         # sun visor
    for k in range(5):
        b.box((0.11, 0.06, 0.06), 'lamp_amber', at=(-0.5 + k * 0.25, -4.62, 3.08))
    for s in (-1, 1):
        x = cab_x(2.65)
        # the door window (its front edge following the windscreen), the door's seams, its handle
        b.prism([(-4.6, 2.3), (-3.35, 2.3), (-3.35, 3.0), (-4.27, 3.0)], 0.05, 'glass_cab', axis='x', at=(s * x, 0, 0))
        b.prism([(-4.63, 2.26), (-3.31, 2.26), (-3.31, 3.04), (-4.29, 3.04)], 0.035, 'rubber', axis='x',
                at=(s * (x - 0.012), 0, 0))
        for y in (-4.5, -3.25):
            b.prism([(y, 1.0), (y + 0.018, 1.0), (y + 0.018, 2.28), (y, 2.28)], 0.04, 'grille_dark', axis='x',
                    at=(s * cab_x(1.6), 0, 0))
        b.box((0.035, 0.22, 0.05), 'chrome', at=(s * cab_x(2.0), -3.45, 2.0))
        tube(b, 'chrome', [(s * (cab_x(1.5) + 0.05), -4.58, 1.3), (s * (cab_x(1.5) + 0.06), -4.58, 2.4)], 0.018, 8)
        # the bunk window, a luggage door on the sleeper
        b.prism([(-2.75, 2.65), (-2.3, 2.65), (-2.3, 2.95), (-2.75, 2.95)], 0.05, 'glass_cab', axis='x',
                at=(s * cab_x(2.8), 0, 0))
        b.prism([(-2.9, 1.08), (-2.15, 1.08), (-2.15, 1.45), (-2.9, 1.45)], 0.035, 'grille_dark', axis='x',
                at=(s * (cab_x(1.25) - 0.008), 0, 0))
        b.prism([(-2.88, 1.1), (-2.17, 1.1), (-2.17, 1.43), (-2.88, 1.43)], 0.04, paint, axis='x',
                at=(s * cab_x(1.25), 0, 0))
        # the side extender closing the gap to the trailer
        b.prism([(-2.0, 1.05), (-1.6, 1.15), (-1.6, 3.75), (-2.0, 3.92)], 0.04, paint, axis='x',
                at=(s * (cab_x(2.4) - 0.01), 0, 0))
        # a west-coast mirror on its arms
        mx = s * 1.48
        tube(b, 'chrome', [(s * 1.18, -4.55, 2.35), (mx, -4.72, 2.4), (mx, -4.72, 2.55)], 0.016, 6, 0.05)
        tube(b, 'chrome', [(s * 1.14, -4.5, 3.0), (mx, -4.72, 3.02), (mx, -4.72, 2.95)], 0.016, 6, 0.05)
        b.box((0.09, 0.2, 0.46), 'chrome', at=(mx, -4.74, 2.5), bevel=0.03)
        b.box((0.07, 0.01, 0.4), 'glass_cab', at=(mx, -4.64, 2.53))
        # the steps, the fuel tank on its straps, the tool box
        for z in (0.45, 0.82):
            b.box((0.42, 0.5, 0.05), 'chrome', at=(s * 1.02, -4.42, z))
        b.box((0.05, 0.52, 0.5), 'chassis', at=(s * 0.82, -4.42, 0.42))
        b.cyl(0.32, 0.32, 1.75, 'chrome', at=(s * 1.03, -2.35, 0.78), rot=RX(90), segs=22, bevel=0.05)
        for y in (-2.65, -3.75):
            b.cyl(0.335, 0.335, 0.05, 'chassis', at=(s * 1.03, y, 0.78), rot=RX(90), segs=22, caps=False)
        b.cyl(0.06, 0.06, 0.05, 'chrome', at=(s * 1.03, -3.2, 1.08), segs=10)
        b.box((0.5, 0.65, 0.48), 'chrome', at=(s * 0.98, -1.8, 0.5), bevel=0.02)
        b.box((0.4, 0.52, 0.02), 'galv', at=(s * 0.98, -1.8, 0.985))
        # the exhaust stack with its heat shield, an air horn on the roof
        tube(b, 'chrome', [(s * 0.99, -1.86, 1.0), (s * 0.99, -1.86, 4.25), (s * 0.99, -1.76, 4.45)], 0.085, 14, 0.1)
        b.cyl(0.105, 0.105, 1.1, 'grille_dark', at=(s * 0.99, -1.86, 1.7), segs=14)
        b.cyl(0.025, 0.075, 0.55, 'chrome', at=(s * 0.42, -2.55, 4.06), rot=RX(90), segs=12)
        # quarter fenders over the drive tandem, the mud flaps
        for yc in (-0.68, 0.68):
            arc(b, 'chrome', yc, 0.52, 0.62, s * 0.64, s * 1.36, 30, 105, th=0.025, n=8)
        b.box((0.62, 0.02, 0.7), 'rubber', at=(s * 1.02, 1.42, 0.22))
        b.box((0.62, 0.03, 0.08), 'chrome', at=(s * 1.02, 1.42, 0.2))
        b.box((0.06, 0.06, 0.3), 'chassis', at=(s * 0.72, 1.42, 0.85))
        b.box((0.2, 0.05, 0.1), 'lamp_red', at=(s * 0.62, 1.53, 0.78))
    # the deck behind the cab, the fifth wheel, the air lines
    b.box((1.9, 2.5, 0.04), 'galv', at=(0, 0.1, 0.98))
    b.box((1.45, 1.25, 0.14), 'chassis', at=(0, -0.3, 1.02), bevel=0.03)
    b.box((0.12, 0.6, 0.02), 'grille_dark', at=(0, 0.05, 1.16))
    tube(b, 'lamp_red', [(0.25, -1.93, 1.62), (0.3, -1.72, 1.58), (0.3, -1.64, 1.38), (0.35, -1.78, 1.2)], 0.016, 6, 0.08)
    tube(b, 'van_band', [(0.42, -1.93, 1.6), (0.47, -1.74, 1.56), (0.47, -1.66, 1.36), (0.52, -1.8, 1.2)], 0.016, 6, 0.08)
    b.box((1.0, 0.05, 0.05), 'chassis', at=(0.2, -1.97, 1.62))
    return b.done()


# ---------------------------------------------------------------- the 53' vans
def van_rear(b, y1, W, H, zf, body):
    """The rear frame, two swing doors with their bars, handles and hinges, lamps, the under-ride bumper."""
    yb = y1 + 0.004
    for x in (-W / 2 + 0.06, W / 2 - 0.06):
        b.box((0.12, 0.1, H - zf), 'galv', at=(x, y1 - 0.03, zf))                     # corner posts
    b.box((W, 0.1, 0.24), 'galv', at=(0, y1 - 0.03, H - 0.24))                         # header
    b.box((W, 0.12, 0.16), 'galv', at=(0, y1 - 0.03, zf - 0.05))                       # sill
    b.box((W - 0.24, 0.02, H - zf - 0.28), body, at=(0, yb, zf + 0.04))
    b.box((0.025, 0.025, H - zf - 0.28), 'rubber', at=(0, yb + 0.012, zf + 0.04))
    for x in (-0.98, -0.42, 0.42, 0.98):
        b.cyl(0.022, 0.022, H - zf - 0.32, 'galv', at=(x, yb + 0.045, zf + 0.06), segs=8)
        for z in (zf + 0.04, H - 0.28):
            b.box((0.1, 0.06, 0.06), 'galv', at=(x, yb + 0.03, z))
        b.box((0.05, 0.05, 0.32), 'galv', at=(x + (0.1 if abs(x) < 0.5 else -0.1) * (1 if x > 0 else -1), yb + 0.07,
                                                 zf + 0.6), rot=RY(90))
    for x in (-W / 2 + 0.17, W / 2 - 0.17):
        for z in (zf + 0.3, zf + 1.2, zf + 2.1, H - 0.55):
            b.box((0.16, 0.04, 0.09), 'galv', at=(x, yb + 0.02, z))
    for x in (-0.2, 0.0, 0.2):
        b.box((0.07, 0.03, 0.05), 'lamp_red', at=(x, yb + 0.05, H - 0.17))
    for s in (-1, 1):                                                                  # (stop, tail, turn: outward)
        for k, key in enumerate(('lamp_amber', 'lamp_red', 'lamp_red')):
            b.cyl(0.055, 0.055, 0.03, key, at=(s * (0.8 + k * 0.14), yb + 0.01, zf - 0.17), rot=RX(-90), segs=12)
    # the under-ride bumper: a tube on two posts, its red-and-white tape
    b.box((2.3, 0.12, 0.12), 'galv', at=(0, y1 - 0.28, 0.48))
    for k in range(8):
        b.box((0.28, 0.01, 0.06), 'reflect_red' if k % 2 == 0 else 'reflect', at=(-0.98 + k * 0.28, y1 - 0.215, 0.51))
    for x in (-0.65, 0.65):
        b.box((0.08, 0.08, 0.72), 'galv', at=(x, y1 - 0.28, 0.55))
    for k in range(9):
        b.box((0.26, 0.01, 0.05), 'reflect_red' if k % 2 == 0 else 'reflect', at=(-1.1 + k * 0.275, yb + 0.02, zf + 0.12))


def tandem(b, y_a, y_b, ymin, rim='rim'):
    """A sliding tandem: the slider's rails, two axles on air bags, mud flaps behind."""
    for x in (-0.55, 0.55):
        b.box((0.12, y_b - y_a + 1.6, 0.26), 'chassis', at=(x, (y_a + y_b) / 2, 0.92))
        for y in (y_a, y_b):
            b.cyl(0.13, 0.13, 0.26, 'rubber', at=(x, y + 0.42, 0.62), segs=12)
            b.box((0.12, 0.7, 0.08), 'chassis', at=(x, y + 0.1, 0.52))
    for y in (y_a, y_b):
        axle(b, y, True, 0.86, rim=rim, hub='chrome')
    for s in (-1, 1):
        b.box((0.62, 0.02, 0.72), 'rubber', at=(s * 1.0, y_b + 0.68, 0.24))
        b.box((0.62, 0.025, 0.1), 'reflect', at=(s * 1.0, y_b + 0.69, 0.3))
        b.box((0.05, 0.05, 0.36), 'chassis', at=(s * 0.7, y_b + 0.68, 0.94))


def landing_gear(b, y):
    for s in (-1, 1):
        b.box((0.14, 0.14, 0.85), 'chassis', at=(s * 0.9, y, 0.42))
        b.box((0.11, 0.11, 0.25), 'chassis', at=(s * 0.9, y, 0.22))
        b.box((0.3, 0.3, 0.04), 'chassis', at=(s * 0.9, y, 0.2))
        tube(b, 'chassis', [(s * 0.9, y + 0.05, 0.6), (s * 0.4, y + 0.9, 1.15)], 0.025, 6)
    b.cyl(0.03, 0.03, 1.8, 'chassis', at=(-0.9, y, 0.75), rot=RY(90), segs=6)
    tube(b, 'galv', [(-0.98, y, 0.95), (-1.18, y, 0.95), (-1.18, y + 0.25, 0.95), (-1.18, y + 0.25, 0.7)], 0.015, 6, 0.04)


def trailer_van(name, band=None, reefer=False):
    b = Build(name)
    L, W, H, zf = 16.15, 2.6, 4.1, 1.25
    y0 = -1.0
    y1 = y0 + L
    b.box((W, L, H - zf), 'van_white', at=(0, y0 + L / 2, zf), bevel=0.05, segs=2)
    # the sides: logistic posts between the panels, the rails, the bands
    n = 34
    for s in (-1, 1):
        for k in range(n):
            y = y0 + 0.35 + k * (L - 0.7) / (n - 1)
            b.box((0.018, 0.07, H - zf - 0.32), 'box_alu', at=(s * (W / 2 + 0.004), y, zf + 0.16))
        b.box((0.035, L - 0.1, 0.17), 'box_alu', at=(s * (W / 2 + 0.008), y0 + L / 2, zf - 0.02))
        b.box((0.035, L - 0.1, 0.12), 'box_alu', at=(s * (W / 2 + 0.008), y0 + L / 2, H - 0.14))
        for k in range(int((L - 0.6) / 0.3)):                                           # reflective tape
            b.box((0.01, 0.28, 0.05), 'reflect_red' if k % 2 == 0 else 'reflect',
                  at=(s * (W / 2 + 0.03), y0 + 0.45 + k * 0.3, zf + 0.04))
        if band:
            b.box((0.02, L - 0.7, 0.5), band, at=(s * (W / 2 + 0.015), y0 + L / 2, 2.15))
            for z in (1.98, 2.75):
                b.box((0.02, L - 0.7, 0.06), 'van_grey', at=(s * (W / 2 + 0.015), y0 + L / 2, z))
        for y in (y0 + 0.25, y0 + 5.0, y0 + 10.0):
            b.box((0.04, 0.12, 0.06), 'lamp_amber', at=(s * (W / 2 + 0.03), y, zf + 0.12))
        b.box((0.04, 0.12, 0.06), 'lamp_red', at=(s * (W / 2 + 0.03), y1 - 0.25, zf + 0.12))
        # the aerodynamic skirt on its brackets
        rings = [sec_y(y, [(s * 1.22, 0.38), (s * 1.24, 0.38), (s * 1.24, 1.18), (s * 1.22, 1.18)])
                 for y in (y0 + 3.6, y0 + 3.9, y0 + 11.0, y0 + 11.6)]
        rings[0] = [(s * 1.06, y0 + 3.6, 0.7), (s * 1.08, y0 + 3.6, 0.7), (s * 1.08, y0 + 3.6, 1.18), (s * 1.06, y0 + 3.6, 1.18)]
        loft(b, 'skirt', rings, smooth=False)
        for y in (y0 + 5.5, y0 + 8.0, y0 + 10.5):
            tube(b, 'chassis', [(s * 1.2, y, 0.55), (s * 0.6, y, 1.2)], 0.02, 6)
    # under the floor: crossmembers, the sub frame
    for k in range(26):                                                                 # (clear of the fifth wheel)
        b.box((W - 0.3, 0.07, 0.12), 'chassis', at=(0, 2.4 + k * (y1 - 3.0) / 25, zf - 0.13))
    for x in (-0.55, 0.55):
        b.box((0.12, y1 - 6.0, 0.22), 'chassis', at=(x, 2.6 + (y1 - 6.0) / 2, zf - 0.35))
    b.box((1.2, 1.2, 0.05), 'chassis', at=(0, 0.0, zf - 0.05))                          # (the kingpin's plate)
    b.cyl(0.05, 0.05, 0.12, 'galv', at=(0, 0, zf - 0.17), segs=10)
    tandem(b, y1 - 2.65, y1 - 1.4, y0)
    landing_gear(b, y0 + 3.3)
    van_rear(b, y1, W, H, zf, 'van_white')
    # the front: corner caps, the gladhands, top lamps
    for s in (-1, 1):
        b.box((0.08, 0.08, H - zf - 0.06), 'box_alu', at=(s * (W / 2 - 0.02), y0 - 0.0, zf + 0.03))
        b.box((0.06, 0.04, 0.05), 'lamp_amber', at=(s * (W / 2 - 0.12), y0 - 0.02, H - 0.12))
    b.box((W - 0.1, 0.05, 0.1), 'box_alu', at=(0, y0 - 0.0, H - 0.15))
    b.cyl(0.05, 0.05, 0.06, 'lamp_red', at=(0.35, y0 - 0.0, 1.55), rot=RX(90), segs=10)
    b.cyl(0.05, 0.05, 0.06, 'van_band', at=(0.55, y0 - 0.0, 1.55), rot=RX(90), segs=10)
    b.cyl(0.06, 0.06, 0.08, 'chassis', at=(0.0, y0 - 0.0, 1.6), rot=RX(90), segs=10)
    if reefer:
        # the reefer unit: a rounded housing, its grilles and panel; its fuel tank under the floor
        b.box((1.98, 0.3, 1.9), 'van_white', at=(0, y0 - 0.14, 1.75), bevel=0.12, segs=3)
        b.box((1.62, 0.03, 0.75), 'grille_dark', at=(0, y0 - 0.3, 2.65), bevel=0.02)
        for k in range(10):
            b.box((1.56, 0.02, 0.025), 'van_grey', at=(0, y0 - 0.315, 2.69 + k * 0.07))
        b.box((1.62, 0.03, 0.55), 'van_grey', at=(0, y0 - 0.3, 1.95), bevel=0.02)
        b.box((0.3, 0.02, 0.18), 'glass_cab', at=(0.6, y0 - 0.32, 2.1))
        b.box((0.55, 1.1, 0.5), 'box_alu', at=(-0.8, y0 + 6.0, zf - 0.62), bevel=0.06)
    return b.done()


# ---------------------------------------------------------------- the tanker
def tanker():
    b = Build('Tanker')
    L = 12.6
    y0, zc, sx, sz = -0.9, 2.14, 1.1, 0.88
    def barrel(R, ya, yb, key, ends=True):
        if ends:
            prof = [(0, 0), (0.55 * R, 0.03), (0.85 * R, 0.12), (0.98 * R, 0.28), (R, 0.45), (R, yb - ya - 0.45),
                    (0.98 * R, yb - ya - 0.28), (0.85 * R, yb - ya - 0.12), (0.55 * R, yb - ya - 0.03), (0, yb - ya)]
        else:
            prof = [(R * 0.985, 0), (R, 0.01), (R, yb - ya - 0.01), (R * 0.985, yb - ya)]
        vs = b.lathe(prof, key, segs=36, rot=RX(-90), at=(0, ya, zc))
        for v in vs:
            v.co.x *= sx
            v.co.z = zc + (v.co.z - zc) * sz
    barrel(1.0, y0, y0 + L, 'tank_steel')
    for k in range(6):
        barrel(1.025, y0 + 1.7 + k * 1.85, y0 + 1.78 + k * 1.85, 'tank_steel', ends=False)
    top = zc + sz
    # the catwalk, manholes inside the rollover rails
    b.box((0.5, L - 2.4, 0.04), 'galv', at=(0, y0 + L / 2, top - 0.01))
    for k in range(4):
        y = y0 + 2.4 + k * 2.6
        b.cyl(0.26, 0.24, 0.1, 'tank_steel', at=(0, y, top - 0.03), segs=18)
        b.lathe([(0.24, 0), (0.2, 0.06), (0.1, 0.1), (0, 0.11)], 'tank_steel', segs=18, at=(0, y, top + 0.07))
        b.cyl(0.035, 0.035, 0.18, 'galv', at=(0.3, y, top), segs=8)
    for s in (-1, 1):
        tube(b, 'galv', [(s * 0.42, y0 + 1.0, top + 0.18), (s * 0.42, y0 + L - 1.0, top + 0.18)], 0.03, 8)
        for k in range(9):
            b.box((0.05, 0.05, 0.2), 'galv', at=(s * 0.42, y0 + 1.1 + k * (L - 2.2) / 8, top - 0.03))
        # hose tubes, the side lamps
        b.cyl(0.08, 0.08, 4.0, 'galv', at=(s * 1.0, y0 + 3.2, 1.05), rot=RX(-90), segs=12)
        for y in (y0 + 0.8, y0 + 4.0, y0 + 7.0):
            b.box((0.04, 0.12, 0.06), 'lamp_amber', at=(s * 1.12, y, 1.25))
        b.box((0.04, 0.12, 0.06), 'lamp_red', at=(s * 1.12, y0 + L - 0.6, 1.25))
        # the fender over the tandem
        arc(b, 'tank_steel', y0 + L - 1.85, 0.52, 0.66, s * 0.62, s * 1.32, 10, 170, th=0.02, n=14)
    # under the barrel: the sub frame, valves, the cabinet
    b.box((1.3, 2.4, 0.1), 'chassis', at=(0, 0.3, 1.21))                                # (the upper coupler)
    for x in (-0.5, 0.5):
        b.box((0.14, 3.0, 0.3), 'chassis', at=(x, y0 + 8.4, 1.0))
    for k in range(3):                                                                  # (behind the fifth wheel)
        y = y0 + 4.3 + k * 2.0
        b.box((0.3, 0.3, 0.25), 'chassis', at=(0, y, 1.0))
        tube(b, 'galv', [(0, y, 1.05), (-0.7, y, 1.0)], 0.04, 8)
    b.box((0.4, 3.0, 0.55), 'tank_steel', at=(-0.85, y0 + 6.2, 0.62), bevel=0.04)
    for k in range(4):
        b.box((0.02, 0.6, 0.45), 'grille_dark', at=(-1.055, y0 + 4.95 + k * 0.72, 0.67))
    tandem(b, y0 + L - 2.45, y0 + L - 1.25, y0)
    landing_gear(b, y0 + 2.9)
    # the rear: a ladder, the bumper, lamps, a plain red diamond plate
    ye = y0 + L
    for x in (-0.22, 0.22):
        tube(b, 'galv', [(x, ye - 0.35, 1.1), (x, ye + 0.08, 1.5), (x, ye + 0.08, 2.6), (x, ye - 0.3, 3.0)], 0.022, 6, 0.1)
    for k in range(6):
        b.cyl(0.015, 0.015, 0.44, 'galv', at=(-0.22, ye + 0.08, 1.6 + k * 0.18), rot=RY(90), segs=6)
    b.box((2.3, 0.14, 0.14), 'galv', at=(0, ye + 0.05, 0.48))
    for x in (-0.65, 0.65):
        b.box((0.08, 0.08, 0.6), 'galv', at=(x, ye + 0.05, 0.6))
    b.box((2.2, 0.08, 0.3), 'chassis', at=(0, ye + 0.0, 0.95))
    for x in (-0.95, 0.95):
        for k in range(3):
            b.cyl(0.055, 0.055, 0.03, 'lamp_red' if k < 2 else 'lamp_amber',
                  at=(x - (k - 1) * 0.13 * (1 if x > 0 else -1), ye + 0.05, 1.1), rot=RX(-90), segs=12)
    for k in range(9):
        b.box((0.24, 0.01, 0.05), 'reflect_red' if k % 2 == 0 else 'reflect', at=(-1.0 + k * 0.25, ye + 0.125, 0.52))
    b.box((0.3, 0.02, 0.3), 'reflect_red', at=(0.62, ye + 0.05, 1.5), rot=RY(45))
    return b.done()


# ---------------------------------------------------------------- the straight truck
def box_truck():
    b = Build('BoxTruck')
    FY = -5.4
    for x in (-0.45, 0.45):
        b.box((0.1, 10.2, 0.26), 'chassis', at=(x, -1.45, 0.68))
    axle(b, FY, False, 1.0, 0.5, rim='rim', hub='chrome')
    axle(b, 0.0, True, 0.84, 0.5)
    # the cab: rounded, over the front axle; the windscreen across its face
    rings = []
    for y, top, w, bot in ((-7.06, 2.92, 2.2, 1.24), (-7.0, 3.0, 2.34, 1.18), (-6.88, 3.05, 2.4, 1.15),
                           (-5.3, 3.05, 2.4, 1.15), (-5.12, 3.0, 2.36, 1.15)):
        rings.append(sec_y(y, rrect(w, top - bot, 0.05, 0.26, w - 0.1, bot)))
    loft(b, 'cab_white', rings)
    b.box((2.18, 0.02, 0.92), 'rubber', at=(0, -7.06, 1.95))
    for x in (-0.53, 0.53):
        b.box((1.0, 0.02, 0.84), 'glass_cab', at=(x, -7.075, 1.99))
    b.box((2.3, 0.15, 0.05), 'grille_dark', at=(0, -7.02, 2.94))
    for s in (-1, 1):
        b.prism([(-6.75, 1.9), (-5.75, 1.9), (-5.75, 2.75), (-6.75, 2.75)], 0.04, 'glass_cab', axis='x', at=(s * 1.19, 0, 0))
        for y in (-6.85, -5.6):
            b.prism([(y, 1.2), (y + 0.018, 1.2), (y + 0.018, 2.85), (y, 2.85)], 0.04, 'grille_dark', axis='x', at=(s * 1.2, 0, 0))
        b.box((0.03, 0.2, 0.05), 'chrome', at=(s * 1.215, -5.8, 1.7))
        tube(b, 'chrome', [(s * 1.18, -6.9, 2.0), (s * 1.42, -7.05, 2.1), (s * 1.42, -7.05, 2.2)], 0.015, 6, 0.05)
        b.box((0.08, 0.18, 0.42), 'chassis', at=(s * 1.44, -7.05, 1.95), bevel=0.03)
        b.box((0.06, 0.01, 0.36), 'glass_cab', at=(s * 1.44, -6.96, 1.98))
        arc(b, 'grille_dark', FY, 0.5, 0.58, s * 0.78, s * 1.22, 0, 180, th=0.02, n=12)
        b.box((0.4, 0.45, 0.05), 'chrome', at=(s * 1.0, -6.4, 0.55))
        b.box((0.06, 0.42, 0.62), 'grille_dark', at=(s * 0.8, -6.4, 0.5))
        b.box((0.12, 0.05, 0.1), 'lamp_amber', at=(s * 1.12, -7.1, 1.05))
    # the front below the cab: grille, lamps, bumper
    b.box((2.3, 0.45, 0.62), 'cab_white', at=(0, -6.9, 0.6), bevel=0.06)
    b.box((1.2, 0.03, 0.42), 'grille_dark', at=(0, -7.13, 0.7))
    for k in range(5):
        b.box((1.16, 0.03, 0.02), 'chrome', at=(0, -7.145, 0.74 + k * 0.08))
    for s in (-1, 1):
        b.box((0.34, 0.03, 0.16), 'lamp', at=(s * 0.85, -7.13, 0.85))
    b.box((2.45, 0.28, 0.3), 'chassis', at=(0, -7.12, 0.3), bevel=0.04)
    # behind the cab: the fuel tank, battery box, exhaust
    b.cyl(0.27, 0.27, 1.05, 'box_alu', at=(1.0, -3.4, 0.68), rot=RX(90), segs=18, bevel=0.04)
    b.box((0.5, 0.6, 0.45), 'chassis', at=(-0.95, -4.0, 0.42))
    tube(b, 'chrome', [(-1.1, -5.0, 0.9), (-1.1, -5.0, 3.35)], 0.06, 10)
    # the box: alloy panels between posts, rub rails, corner castings; a roll-up door
    y0, y1, zb, zt, W = -4.95, 3.92, 1.1, 4.05, 2.55
    b.box((W, y1 - y0, zt - zb), 'box_alu', at=(0, (y0 + y1) / 2, zb), bevel=0.035)
    for s in (-1, 1):
        for k in range(18):
            b.box((0.015, 0.05, zt - zb - 0.2), 'galv', at=(s * (W / 2 + 0.004), y0 + 0.2 + k * (y1 - y0 - 0.4) / 17, zb + 0.1))
        for z in (zb + 0.02, zb + 1.0, zt - 0.12):
            b.box((0.035, y1 - y0 - 0.05, 0.1), 'galv', at=(s * (W / 2 + 0.01), (y0 + y1) / 2, z))
        for k in range(int((y1 - y0 - 0.4) / 0.3)):
            b.box((0.01, 0.28, 0.05), 'reflect_red' if k % 2 == 0 else 'reflect', at=(s * (W / 2 + 0.03), y0 + 0.3 + k * 0.3, zb + 0.24))
        for y in (y0 + 0.15, y1 - 0.15):
            b.box((0.04, 0.1, 0.06), 'lamp_amber' if y < 0 else 'lamp_red', at=(s * (W / 2 + 0.03), y, zt - 0.2))
        b.box((0.62, 0.02, 0.65), 'rubber', at=(s * 0.98, 0.7, 0.24))
        arc(b, 'galv', 0.0, 0.5, 0.6, s * 0.62, s * 1.3, 15, 165, th=0.02, n=12)
    for k in range(10):
        b.box((W - 0.25, 0.03, 0.27), 'box_alu', at=(0, y1 + 0.01, zb + 0.08 + k * 0.28), bevel=0.01)
        b.box((W - 0.25, 0.035, 0.012), 'grille_dark', at=(0, y1 + 0.012, zb + 0.08 + k * 0.28))
    b.box((0.25, 0.06, 0.05), 'galv', at=(0, y1 + 0.04, zb + 0.15))
    for x in (-1.12, 1.12):
        b.box((0.12, 0.08, zt - zb), 'galv', at=(x, y1 - 0.02, zb))
        b.box((0.2, 0.04, 0.12), 'lamp_red', at=(x * 0.82, y1 + 0.03, 0.85))
    for x in (-0.2, 0.0, 0.2):
        b.box((0.07, 0.03, 0.05), 'lamp_red', at=(x, y1 + 0.03, zt - 0.1))
    b.box((2.3, 0.12, 0.12), 'galv', at=(0, y1 - 0.1, 0.48))
    for x in (-0.6, 0.6):
        b.box((0.08, 0.08, 0.55), 'galv', at=(x, y1 - 0.1, 0.55))
    return b.done()


# ---------------------------------------------------------------- the coach
def coach():
    b = Build('Coach')
    L, W, H = 13.7, 2.55, 3.6
    y0 = -8.6                                                                        # (the front, from the drive axle)
    ye = y0 + L
    FY, TY = y0 + 2.35, 1.35
    zl = 1.22                                                                        # (the lower body's top)
    # the upper body: rounded at the front and the back
    rings = []
    for y, w, top in ((y0 - 0.02, 2.36, 3.34), (y0 + 0.06, 2.47, 3.46), (y0 + 0.25, 2.54, 3.56), (y0 + 0.6, W, H),
                      (ye - 0.5, W, H), (ye - 0.15, 2.53, 3.56), (ye, 2.44, 3.46)):
        rings.append(sec_y(y, rrect(w, top - zl + 0.02, 0.02, 0.38, w - 0.04, zl - 0.02, n=4)))
    loft(b, 'coach_body', rings)
    # the lower body: its sides cut by the wheel arches
    R, zc = 0.64, 0.5
    poly = [(y0 + 0.1, 0.32)]
    def arch(ya, yb):
        for i in range(9):
            a = math.pi - math.pi / 2 * i / 8
            poly.append((ya + R + R * math.cos(a), zc + R * math.sin(a)))
        poly.append((yb - R, zc + R))
        for i in range(9):
            a = math.pi / 2 - math.pi / 2 * i / 8
            poly.append((yb - R + R * math.cos(a), zc + R * math.sin(a)))
    arch(FY - R, FY + R)
    arch(-R - 0.02, TY + R + 0.02)
    poly += [(ye - 0.1, 0.32), (ye - 0.1, zl), (y0 + 0.1, zl)]
    b.prism(poly, W, 'coach_body', axis='x')
    for ya, yb in ((FY - R, FY + R), (-R, TY + R)):
        b.box((1.1, yb - ya, zc + R - 0.35), 'chassis', at=(0, (ya + yb) / 2, 0.35))
        for s in (-1, 1):
            b.box((0.4, yb - ya, 0.03), 'grille_dark', at=(s * 0.95, (ya + yb) / 2, zc + R - 0.04))
    b.box((W - 0.05, 0.3, 0.95), 'coach_body', at=(0, y0 + 0.12, 0.32), bevel=0.12, segs=3)
    b.box((W - 0.05, 0.3, 0.95), 'coach_body', at=(0, ye - 0.12, 0.32), bevel=0.12, segs=3)
    # the windscreen, its sign above, the lamps and bumper
    b.box((2.22, 0.03, 1.62), 'rubber', at=(0, y0 - 0.005, 1.45), rot=RX(-6))
    b.box((2.14, 0.03, 1.52), 'glass_cab', at=(0, y0 - 0.02, 1.5), rot=RX(-6))
    b.box((1.6, 0.02, 0.2), 'glass_cab', at=(0, y0 + 0.13, 3.13), rot=RX(-30))
    b.box((1.2, 0.02, 0.09), 'sign_amber', at=(0, y0 + 0.115, 3.18), rot=RX(-30))
    b.box((2.4, 0.08, 0.28), 'chassis', at=(0, y0 - 0.04, 0.34), bevel=0.04)
    for s in (-1, 1):
        for k in range(2):
            b.box((0.2, 0.03, 0.13), 'lamp', at=(s * (0.82 + k * 0.24), y0 - 0.03, 0.82))
        b.box((0.12, 0.03, 0.08), 'lamp_amber', at=(s * 1.15, y0 + 0.0, 0.84))
        # bug-eye mirrors
        tube(b, 'chassis', [(s * 1.1, y0 + 0.1, 3.3), (s * 1.28, y0 - 0.25, 3.25), (s * 1.3, y0 - 0.42, 2.9)], 0.02, 6, 0.12)
        b.box((0.24, 0.1, 0.36), 'chassis', at=(s * 1.3, y0 - 0.45, 2.55), bevel=0.04)
        b.box((0.2, 0.01, 0.3), 'glass_cab', at=(s * 1.3, y0 - 0.39, 2.58))
    b.box((1.0, 0.02, 0.3), 'grille_dark', at=(0, y0 - 0.0, 0.62))
    # the sides: tinted windows behind pillars, the band, the luggage bays, a door (on the right: -x)
    for s in (-1, 1):
        x = s * (W / 2 + 0.002)
        b.prism([(y0 + 1.25, 1.95), (ye - 0.9, 1.95), (ye - 0.9, 3.08), (y0 + 1.45, 3.08)], 0.03, 'glass_cab', axis='x', at=(x, 0, 0))
        for k in range(9):
            y = y0 + 2.4 + k * 1.3
            b.prism([(y, 1.95), (y + 0.08, 1.95), (y + 0.08, 3.08), (y, 3.08)], 0.034, 'grille_dark', axis='x', at=(x, 0, 0))
        b.prism([(y0 + 0.5, 1.6), (ye - 0.3, 1.6), (ye - 0.3, 1.84), (y0 + 0.5, 1.84)], 0.032, 'coach_band', axis='x', at=(x, 0, 0))
        b.prism([(ye - 3.5, 1.6), (ye - 0.3, 1.6), (ye - 0.3, 3.2), (ye - 1.4, 3.2)], 0.034, 'coach_band2', axis='x', at=(x * 1.0005, 0, 0))
        b.prism([(ye - 4.8, 1.6), (ye - 3.7, 1.6), (ye - 2.1, 3.2), (ye - 2.6, 3.2)], 0.034, 'coach_band', axis='x', at=(x * 1.0005, 0, 0))
        for ya, yb in ((FY + 0.85, FY + 2.55), (FY + 2.65, FY + 4.35), (FY + 4.45, -0.8)):
            for y in (ya, yb):
                b.prism([(y, 0.42), (y + 0.02, 0.42), (y + 0.02, 1.4), (y, 1.4)], 0.034, 'grille_dark', axis='x', at=(x, 0, 0))
            b.prism([(ya, 1.4), (yb + 0.02, 1.4), (yb + 0.02, 1.42), (ya, 1.42)], 0.034, 'grille_dark', axis='x', at=(x, 0, 0))
            b.box((0.03, 0.18, 0.04), 'chrome', at=(x, (ya + yb) / 2, 0.55))
        for y in (y0 + 0.6, FY + 1.5, -1.5, ye - 0.6):
            b.box((0.04, 0.1, 0.06), 'lamp_amber' if y < ye - 1 else 'lamp_red', at=(x, y, 0.42))
    xd = -(W / 2 + 0.003)
    b.prism([(y0 + 0.35, 0.45), (y0 + 1.25, 0.45), (y0 + 1.25, 3.08), (y0 + 0.35, 3.08)], 0.035, 'glass_cab', axis='x', at=(xd, 0, 0))
    b.prism([(y0 + 0.78, 0.45), (y0 + 0.82, 0.45), (y0 + 0.82, 3.08), (y0 + 0.78, 3.08)], 0.04, 'grille_dark', axis='x', at=(xd, 0, 0))
    b.prism([(y0 + 0.35, 2.0), (y0 + 1.15, 2.0), (y0 + 1.15, 3.05), (y0 + 0.35, 3.05)], 0.034, 'glass_cab', axis='x', at=(-xd, 0, 0))
    # the back: the engine's grille, lamps
    b.box((W - 0.5, 0.03, 0.9), 'grille_dark', at=(0, ye + 0.0, 0.55))
    for k in range(8):
        b.box((W - 0.55, 0.03, 0.03), 'van_grey', at=(0, ye + 0.012, 0.6 + k * 0.1))
    for s in (-1, 1):
        for k, key in enumerate(('lamp_red', 'lamp_red', 'lamp_amber', 'lamp')):
            b.box((0.18, 0.03, 0.13), key, at=(s * 1.08, ye + 0.0, 1.75 - k * 0.17))
    b.box((1.8, 0.02, 0.35), 'glass_cab', at=(0, ye - 0.06, 2.9), rot=RX(30))
    b.box((2.4, 0.1, 0.25), 'chassis', at=(0, ye + 0.04, 0.32), bevel=0.04)
    # the roof: the air-conditioning, hatches
    b.box((1.7, 3.4, 0.24), 'coach_body', at=(0, 2.6, H - 0.02), bevel=0.1, segs=3)
    for k in range(6):
        b.box((1.3, 0.25, 0.02), 'grille_dark', at=(0, 1.3 + k * 0.52, H + 0.215))
    for y in (y0 + 3.5, -2.0):
        b.box((0.7, 0.7, 0.05), 'van_grey', at=(0, y, H - 0.02), bevel=0.02)
    # the wheels: the front, the drive duals, the tag axle
    axle(b, FY, False, 1.0, rim='rim', hub='chrome')
    axle(b, 0.0, True, 0.84, rim='rim', hub='chrome')
    axle(b, TY, False, 1.0, rim='rim', hub='chrome')
    return b.done()


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import json
    obs = []
    for fn in (lambda: tractor('Tractor_A', 'cab_red', 'acc_silver'), lambda: tractor('Tractor_B', 'cab_white', 'cab_blue'),
               lambda: tractor('Tractor_C', 'cab_blue', 'acc_gold'),
               lambda: trailer_van('Trailer_A'), lambda: trailer_van('Trailer_B', band='van_band'),
               lambda: trailer_van('Trailer_R', reefer=True), tanker, box_truck, coach):
        WH.clear()
        ob = fn()
        ob['wheels'] = json.dumps(WH)
        obs.append(ob)
    for ob in obs:
        co = [v.co.z for v in ob.data.vertices]
        assert min(co) > -0.006, (ob.name, 'below the ground', min(co))
        ys = [v.co.y for v in ob.data.vertices]
        xs = [v.co.x for v in ob.data.vertices]
        ob['front'] = round(-min(ys), 3); ob['back'] = round(max(ys), 3); ob['half_w'] = round(max(-min(xs), max(xs)), 3)
        K.log(ob.name, 'dims', tuple(round(d, 2) for d in ob.dimensions), 'verts', len(ob.data.vertices),
              'front', ob['front'], 'back', ob['back'])
    # (the coupled rigs' clearances: the trailer's nose and reefer against the tractor's back, kingpin 0.3 ahead)
    tr = bpy.data.objects['Tractor_A']
    for n in ('Trailer_A', 'Trailer_R', 'Tanker'):
        tv = [(v.co.x, v.co.y - 0.3, v.co.z) for v in bpy.data.objects[n].data.vertices if v.co.z > 1.18]
        nose = min(y for x, y, z in tv)
        fr = [(x, z) for x, y, z in tv if y < nose + 0.2]
        x0, x1 = min(x for x, z in fr), max(x for x, z in fr)
        z0, z1 = min(z for x, z in fr), max(z for x, z in fr)
        back = max(v.co.y for v in tr.data.vertices if -3.0 < v.co.y < -1.0 and x0 - 0.06 < v.co.x < x1 + 0.06
                   and z0 - 0.05 < v.co.z < z1 + 0.05)
        K.log(n, 'gap to the tractor', round(nose - back, 3))
        under = max(v.co.z for v in tr.data.vertices if v.co.y > -1.2 and abs(v.co.x) < 1.3)   # (under its body)
        floor = min(v.co.z for v in bpy.data.objects[n].data.vertices if v.co.y - 0.3 < 1.45 and abs(v.co.x) < 1.3
                    and not (abs(v.co.x) < 0.06 and abs(v.co.y) < 0.06))
        K.log(n, 'under the trailer: the tractor up to', round(under, 3), 'its floor at', round(floor, 3))
        assert under < floor - 0.02, (n, 'the tractor pokes into the trailer', under, floor)
        assert nose - back > 0.12, (n, 'hits the tractor', nose, back)
    obs += [wheel_model('TkWheel'), wheel_model('TkWheelC', rim='chrome'), wheel_model('TkDual', dual=True)]
    out = os.path.abspath(os.path.join(OUT, 'trucks.glb'))
    report = K.bake_and_export(obs, out, size=SIZE, name='Trucks', samples=96)
    for n, r in report.items():
        K.log(n, r)
    if RENDERS:
        os.makedirs(RENDERS, exist_ok=True)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32
        sc.render.resolution_x, sc.render.resolution_y = 1800, 900
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(sun)
        cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
        sc.render.image_settings.file_format = 'JPEG'
        def shot(fn, names, loc, look, lens=35):
            for ob in obs:
                ob.hide_render = ob.name not in names
            cam.location = loc; cam.data.lens = lens
            cam.rotation_euler = (Vector(look) - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(RENDERS, fn)
            bpy.ops.render.render(write_still=True)
        for ob in obs:
            ob.location = (0, 0, 0); ob.rotation_euler = (0, 0, 0)
        for n in ('Trailer_A', 'Trailer_B', 'Trailer_R', 'Tanker'):
            bpy.data.objects[n].location = (0, -0.3, 0)
        tr.location = (0, 0, 0)
        shot('Rig_front.jpg', ('Tractor_A', 'Trailer_B'), (-7.5, -15.0, 3.0), (0, -3.5, 1.8))
        shot('Rig_side.jpg', ('Tractor_A', 'Trailer_B'), (-24.0, 3.0, 3.5), (0, 3.5, 1.8), 30)
        shot('Rig_back.jpg', ('Tractor_A', 'Trailer_B'), (7.0, 26.0, 3.5), (0, 12.0, 1.8))
        bpy.data.objects['Tractor_B'].location = (0, 0, 0)
        shot('Tractor_B.jpg', ('Tractor_B',), (6.5, -12.0, 2.6), (0, -3.5, 1.8))
        bpy.data.objects['Tractor_C'].location = (0, 0, 0)
        shot('Reefer.jpg', ('Tractor_C', 'Trailer_R'), (-6.0, -14.0, 4.0), (0, -1.5, 2.0))
        shot('Tanker.jpg', ('Tractor_C', 'Tanker'), (-14.0, 16.0, 4.5), (0, 5.0, 1.5))
        shot('BoxTruck.jpg', ('BoxTruck',), (-8.0, -12.0, 3.0), (0, -2.0, 1.8))
        shot('BoxTruck_back.jpg', ('BoxTruck',), (6.0, 11.0, 3.0), (0, 1.0, 1.8))
        shot('Coach.jpg', ('Coach',), (-9.0, -15.0, 3.2), (0, -3.0, 1.8))
        shot('Coach_back.jpg', ('Coach',), (8.0, 14.0, 3.2), (0, 0.0, 1.8))


main()

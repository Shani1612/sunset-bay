"""Tel Aviv's city buses for the game's traffic, after photographs of 2019-2026: 'bus', the dark blue electric one (black glazing
from the belt to the roof's edge, tall white battery and air-conditioning housings, a light blue cable along the skirt with a plug and a
battery), and 'busw', the white and blue diesel one (a low housing, the engine's grille at the back). No operator's or maker's names or marks:
only plain words (what the bus is, where it goes). Both are built for the cars' pipeline (blender/make_cars.py) and exported to city/assets/bus.glb.

    tools/test/bvenv/bin/python blender/make_bus.py [--renders DIR] [--quick]

  bus     12.00 x 2.55 x 3.10 m, wheelbase 6.00 (front axle 2.70 m behind the nose), 275/80 R22.5 tyres

The body is a loft of plan outlines (a rectangle with rounded corners: the windscreen raked, the sides leaning in a
little above the waist, the roof's edges rounded) at fixed heights; its columns are the window pillars, the doors'
edges, the lamps' edges and the wheel arches (cut round), its rows the livery's and the windows' lines, so every face
is one part (paint, the teal band, glass, black frames, lamps). Coplanar faces of one part are then merged.

Inside: the low floor, the wheel housings, wall linings and the ceiling, seat rows, yellow grab poles and rails, the
driver's raised platform, dashboard, column and seat. Outside: three double doors on the right (glazed leaves),
the driver's own door on the left (the game's door: hinged at its front edge, opening outward), destination displays
front and back (made-up glyph blocks, lit with the daytime lights), lamps, bumpers, plates, ram's-horn mirrors, the
roof's air-conditioning pod and hatches.

Like the cars (blender/make_cars.py): Blender axes x forward, y the bus's left, z up, the origin on the ground at
mid-length; the game's objects bus_body (with the extras), bus_door (its origin the hinge), bus_wheel (the left one,
about its axle), bus_steer (its origin the hub), bus_lod1, bus_lod2; the materials Paint, Glass, Trim (an 8x8 atlas,
one texel per part), Lamps (an 8x1 strip, one texel per lamp function) and Plate.
"""
import bpy, bmesh, math, os, sys, json, random
import numpy as np
from mathutils import Vector, Matrix

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = os.path.abspath(os.path.join(HERE, '..', 'city', 'assets'))
RENDERS = os.path.abspath(A[A.index('--renders') + 1]) if '--renders' in A else None
QUICK = '--quick' in A


def log(*a):
    print('[bus]', *a, flush=True)


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


# ---------------------------------------------------------------- the bus's measures
LENGTH, WIDTH, HW0 = 12.0, 2.55, 1.275
TYRE = (275, 80, 22.5)
R = (TYRE[2] * 25.4 / 2 + TYRE[0] * TYRE[1] / 100) / 1000       # 0.5058
RIM_R = TYRE[2] * 25.4 / 2000
TRACK = 2.15                                                     # (wheel centres; the tyre's outer face 1.21 from the middle)
XF_AX = LENGTH / 2 - 2.70                                        # 3.30
XR_AX = XF_AX - 6.00                                             # -2.70
AXLES = (XF_AX, XR_AX)
ARCH_R = 0.60                                                    # the arch: vertical sides up to the axle, a half circle
WELL_Y = 0.62                                                    # the well's inner wall (the tyre at full lock: 0.68)
Z_BOT, Z_FLOOR = 0.30, 0.36
STEER = 0.58
SPEC = dict(vmax=22, mass=12000, cog_h=1.05, drive='rwd', power_kw=230, torque_nm=1250,
            gears=[3.49, 1.86, 1.41, 1.00, 0.75, 0.65], final_drive=6.2, bump=0.06, droop=0.08)
DOOR_OPEN = math.radians(65)
# the driver: the hip joint (as the cars' seat), the steering wheel where the cars' is from it (the player's pose)
H = Vector((4.25, 0.72, 1.04))
WHEEL_C = H + Vector((0.25, 0.0, 0.515))
WHEEL_N = Vector((-math.cos(math.radians(15)), 0.0, math.sin(math.radians(15))))
WHEEL_RAD = 0.205
DRV_FLOOR = H.z - 0.262
# doors (x ranges): three double doors on the right, the driver's on the left
DOORS_R = [(4.60, 5.74), (-0.30, 0.90), (-4.65, -3.45)]
DDOOR = (4.00, 4.85)
HINGE = Vector((DDOOR[1], HW0, 0.0))
# window panes (pillar to pillar; True: an opening top light)
PANES_L = [(4.85, 5.80, False), (4.00, 4.85, False), (2.70, 4.00, True), (1.35, 2.70, False), (0.00, 1.35, True),
           (-1.35, 0.00, False), (-2.70, -1.35, True), (-3.90, -2.70, False), (-4.75, -3.90, True)]
PANES_R = [(3.30, 4.60, True), (1.95, 3.30, False), (0.90, 1.95, True), (-2.00, -0.30, False), (-3.45, -2.00, True),
           (-5.80, -4.65, False)]
ENGINE_X = -4.75                                                 # the left-rear engine tower (no window)

# ---------------------------------------------------------------- materials (the cars' names, the bus's own cells)
DMATS = ['Paint', 'Glass', 'Trim', 'GlossBlack', 'Chrome', 'Lens', 'Reflector', 'DRL', 'Tail', 'Brake', 'IndL', 'IndR',
         'Reverse', 'Plate', 'Rubber', 'Interior', 'Seat', 'Dash', 'Screen', 'Carpet', 'Headliner', 'Well', 'Rim', 'DarkMetal',
         'Caliper', 'Rim2', 'MirrorGlass', 'Grille', 'Band', 'Band2', 'Pole', 'Sign', 'Cyan', 'White', 'Red', 'Fold']
MI = {n: i for i, n in enumerate(DMATS)}
ATLAS = ['Trim', 'GlossBlack', 'Chrome', 'Rubber', 'Interior', 'Seat', 'Dash', 'Screen', 'Carpet', 'Headliner', 'Well', 'Rim',
         'DarkMetal', 'Caliper', 'Rim2', 'MirrorGlass', 'Grille', 'Band', 'Band2', 'Pole', 'Cyan', 'White', 'Red', 'Fold']
LAMP_CELLS = ['DRL', 'Tail', 'Brake', 'IndL', 'IndR', 'Reverse', 'Sign', 'Reflector']
GAME_MATS = ['Paint', 'Glass', 'Trim', 'Lamps', 'Plate']
LOOK = {   # name: (colour, roughness, metallic)
    'Paint': ('#ecebe6', 0.3, 0.0), 'Glass': ('#0d1316', 0.05, 0.0), 'Trim': ('#26282b', 0.6, 0.0),
    'GlossBlack': ('#08090a', 0.15, 0.0), 'Chrome': ('#c9ccd0', 0.2, 1.0), 'Rubber': ('#141415', 0.9, 0.0),
    'Interior': ('#a9acaf', 0.6, 0.0), 'Seat': ('#24345c', 0.9, 0.0), 'Dash': ('#232528', 0.6, 0.0),
    'Screen': ('#050607', 0.25, 0.0), 'Carpet': ('#4b4f55', 0.9, 0.0), 'Headliner': ('#d6d5d0', 0.8, 0.0),
    'Well': ('#0f1012', 0.9, 0.0), 'Rim': ('#b9bdc1', 0.35, 0.7), 'DarkMetal': ('#3a3c40', 0.45, 0.7),
    'Caliper': ('#2a2b2e', 0.5, 0.3), 'Rim2': ('#2b2d31', 0.3, 0.6), 'MirrorGlass': ('#a9b3bd', 0.05, 1.0),
    'Grille': ('#0b0c0d', 0.45, 0.0), 'Band': ('#1c3f86', 0.3, 0.0), 'Band2': ('#3b4046', 0.45, 0.0),
    'Pole': ('#e1b32a', 0.3, 0.2), 'Plate': ('#f2c200', 0.4, 0.0),
    'DRL': ('#f4f7ff', 0.1, 0.0), 'Tail': ('#6e0806', 0.08, 0.0), 'Brake': ('#a3120c', 0.08, 0.0),
    'IndL': ('#d8771b', 0.1, 0.0), 'IndR': ('#d8771b', 0.1, 0.0), 'Reverse': ('#e3e6ea', 0.05, 0.2),
    'Sign': ('#d9821c', 0.3, 0.0), 'Cyan': ('#3aa9dc', 0.35, 0.0), 'White': ('#e4e6e6', 0.4, 0.0), 'Red': ('#a8201a', 0.4, 0.0), 'Fold': ('#85898c', 0.85, 0.0), 'Reflector': ('#aeb6c0', 0.12, 1.0),
}


LIV = 'e'                                                        # (the bus being built: 'e' the electric one, 'w' the white one)
PRE = {'e': 'bus', 'w': 'busw', 'a': 'busa', 'b': 'busb'}              # ('a' and 'b': the 18 m electric one's front and back halves)
CUT_A, JOINT_A, CUT_B, JOINT_B = -3.75, XR_AX - 1.70, 0.95, 1.60      # (where each half ends, and the middle of the folding part between them)
skirt = lambda: 'Paint' if LIV != 'w' else 'Band'


def game_mat(name):
    if name in ('Paint', 'Glass', 'Plate'):
        return GAME_MATS.index(name)
    return 3 if name in LAMP_CELLS else 2


def cell_uv(name):
    if name in LAMP_CELLS:
        return ((LAMP_CELLS.index(name) + 0.5) / 8, 0.5)
    i = ATLAS.index(name) if name in ATLAS else 0
    return (((i % 8) + 0.5) / 8, ((i // 8) + 0.5) / 8)


_GM = []


def game_materials():
    if _GM:
        return _GM

    def img(name, w, h, cells, value, colorspace):
        im = bpy.data.images.new(name, w, h, alpha=True)
        px = np.ones((h, w, 4), np.float32)
        cw, ch = w // 8, max(1, h // 8)
        for i, n in enumerate(cells):
            r, c = i // 8, i % 8
            px[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw, :] = value(n)
        im.colorspace_settings.name = colorspace
        im.pixels = px.ravel().tolist()
        im.update(); im.pack()
        return im

    def hexv(h):
        h = h.lstrip('#')
        return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] + [1.0]
    col = img('bus_trim_color', 64, 64, ATLAS, lambda n: hexv(LOOK[n][0]), 'sRGB')
    mr = img('bus_trim_mr', 64, 64, ATLAS, lambda n: [1.0, LOOK[n][1], LOOK[n][2], 1.0], 'Non-Color')
    lamp = img('bus_lamps', 8, 1, LAMP_CELLS, lambda n: hexv(LOOK[n][0]), 'sRGB')
    for n in GAME_MATS:
        m = bpy.data.materials.new(n); m.use_nodes = True
        nt = m.node_tree; b = nt.nodes['Principled BSDF']
        if n == 'Paint':
            b.inputs['Base Color'].default_value = srgb(LOOK['Paint'][0]) + (1,); b.inputs['Metallic'].default_value = 0.1
            b.inputs['Roughness'].default_value = 0.3
        elif n == 'Glass':
            b.inputs['Base Color'].default_value = srgb('#0d1316') + (1,); b.inputs['Alpha'].default_value = 0.55
            b.inputs['Roughness'].default_value = 0.05
            m.surface_render_method = 'BLENDED'
        elif n == 'Plate':
            b.inputs['Base Color'].default_value = srgb('#f2c200') + (1,); b.inputs['Roughness'].default_value = 0.4
        else:
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = col if n == 'Trim' else lamp; t.interpolation = 'Closest'
            nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
            if n == 'Trim':
                t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = mr; t2.interpolation = 'Closest'
                sep = nt.nodes.new('ShaderNodeSeparateColor')
                nt.links.new(t2.outputs['Color'], sep.inputs['Color'])
                nt.links.new(sep.outputs['Green'], b.inputs['Roughness']); nt.links.new(sep.outputs['Blue'], b.inputs['Metallic'])
            else:
                b.inputs['Roughness'].default_value = 0.15; b.inputs['Metallic'].default_value = 0.0
        _GM.append(m)
    return _GM


# ---------------------------------------------------------------- mesh helpers (bmesh; face material = DMATS index)
def face(bm, pts, mat, want=None):
    vs = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(vs); f.material_index = MI[mat]
    if want is not None:
        f.normal_update()
        if f.normal.dot(Vector(want)) < 0:
            f.normal_flip()
    return f


def box(bm, lo, hi, mat, skip=()):
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    P = lambda i, j, k: (x1 if i else x0, y1 if j else y0, z1 if k else z0)
    sides = {'-x': ([P(0, 0, 0), P(0, 0, 1), P(0, 1, 1), P(0, 1, 0)], (-1, 0, 0)),
             '+x': ([P(1, 0, 0), P(1, 1, 0), P(1, 1, 1), P(1, 0, 1)], (1, 0, 0)),
             '-y': ([P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)], (0, -1, 0)),
             '+y': ([P(0, 1, 0), P(0, 1, 1), P(1, 1, 1), P(1, 1, 0)], (0, 1, 0)),
             '-z': ([P(0, 0, 0), P(0, 1, 0), P(1, 1, 0), P(1, 0, 0)], (0, 0, -1)),
             '+z': ([P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)], (0, 0, 1))}
    for k, (pts, n) in sides.items():
        if k not in skip:
            face(bm, pts, mat if not isinstance(mat, dict) else mat.get(k, mat['*']), n)


def frame_of(n):
    n = Vector(n).normalized()
    a = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    u = n.cross(a).normalized(); v = n.cross(u)
    return u, v


def cyl(bm, p0, p1, r, segs, mat, caps=True):
    p0, p1 = Vector(p0), Vector(p1)
    u, v = frame_of(p1 - p0)
    ring = lambda c: [c + r * (math.cos(2 * math.pi * k / segs) * u + math.sin(2 * math.pi * k / segs) * v) for k in range(segs)]
    a, b = ring(p0), ring(p1)
    for k in range(segs):
        k1 = (k + 1) % segs
        mid = (a[k] + a[k1] + b[k] + b[k1]) / 4
        face(bm, [a[k], a[k1], b[k1], b[k]], mat, mid - (p0 + p1) / 2 - ((mid - p0).dot((p1 - p0).normalized())) * (p1 - p0).normalized())
    if caps:
        face(bm, a, mat, p0 - p1); face(bm, b, mat, p1 - p0)


def tube(bm, pts, r, segs, mat):
    for a, b in zip(pts[:-1], pts[1:]):
        cyl(bm, a, b, r, segs, mat, caps=False)
    for p in pts[1:-1]:                           # (knuckles at the bends)
        cyl(bm, Vector(p) - Vector((0, 0, r)), Vector(p) + Vector((0, 0, r)), r * 1.05, segs, mat)


def ring_loft(bm, rings, mat, cap_top=True, cap_bot=False):
    """Rings of (x, y, z) points (the same count, counter-clockwise from above) joined bottom to top."""
    c = Vector((sum(p[0] for p in rings[0]) / len(rings[0]), sum(p[1] for p in rings[0]) / len(rings[0]), 0))
    for a, b in zip(rings[:-1], rings[1:]):
        n = len(a)
        for k in range(n):
            k1 = (k + 1) % n
            mid = (Vector(a[k]) + Vector(a[k1]) + Vector(b[k]) + Vector(b[k1])) / 4
            face(bm, [a[k], a[k1], b[k1], b[k]], mat if isinstance(mat, str) else mat(mid), Vector((mid.x - c.x, mid.y - c.y, 0)))
    if cap_top:
        face(bm, rings[-1], mat if isinstance(mat, str) else mat(Vector(rings[-1][0])), (0, 0, 1))
    if cap_bot:
        face(bm, rings[0], mat if isinstance(mat, str) else mat(Vector(rings[0][0])), (0, 0, -1))


def rrect(x0, x1, y0, y1, ch, z):
    """A rectangle with chamfered corners (8 points, counter-clockwise from above)."""
    return [(x1, y0 + ch, z), (x1, y1 - ch, z), (x1 - ch, y1, z), (x0 + ch, y1, z), (x0, y1 - ch, z), (x0, y0 + ch, z),
            (x0 + ch, y0, z), (x1 - ch, y0, z)]


def append(dst, src, matrix=Matrix(), mirror_y=False):
    """src (a bmesh) copied into dst, transformed (and mirrored in y: the faces turned)."""
    tmp = src.copy()
    if mirror_y:
        bmesh.ops.transform(tmp, matrix=Matrix.Scale(-1, 4, (0, 1, 0)), verts=tmp.verts)
        bmesh.ops.reverse_faces(tmp, faces=tmp.faces)
    bmesh.ops.transform(tmp, matrix=matrix, verts=tmp.verts)
    me = bpy.data.meshes.new('tmp'); tmp.to_mesh(me); tmp.free()
    dst.from_mesh(me); bpy.data.meshes.remove(me)


# ---------------------------------------------------------------- the body's shell
Z_RB, Z_TOP = 2.78, 2.90
SH_SIDE, SH_FRONT, SH_REAR = 0.14, 0.05, 0.06
XSE, XSR, RY = 5.80, -5.80, 0.20


def roof_k(z):
    if z <= Z_RB:
        return 0.0
    s = min(1.0, (z - Z_RB) / (Z_TOP - Z_RB))
    return 1 - math.sqrt(max(0.0, 1 - s * s))


def hw_at(z):
    if z <= 1.13:
        w = HW0
    elif z <= 2.45:
        w = HW0 - 0.03 * (z - 1.13) / 1.32
    else:
        w = HW0 - 0.03 - 0.01 * min(1.0, (z - 2.45) / 0.33)
    return w - roof_k(z) * SH_SIDE


def xf_at(z):
    if z <= 1.0:
        x = LENGTH / 2
    elif z <= 2.45:
        x = LENGTH / 2 - 0.09 * (z - 1.0) / 1.45
    else:
        x = LENGTH / 2 - 0.09 - 0.02 * min(1.0, (z - 2.45) / 0.33)
    return x - roof_k(z) * SH_FRONT


def xr_at(z):
    return -LENGTH / 2 + roof_k(z) * SH_REAR


def spt(st, z):
    k, v = st
    hw = hw_at(z)
    if k == 'L':
        return Vector((v, hw, z))
    if k == 'R':
        return Vector((v, -hw, z))
    if k == 'F':
        return Vector((xf_at(z), v * (hw - RY), z))
    if k == 'B':
        return Vector((xr_at(z), v * (hw - RY), z))
    front, sy = k[0] == 'F', (1 if k[1] == 'L' else -1)
    rx = (xf_at(z) - XSE) if front else (XSR - xr_at(z))
    x = XSE + rx * math.cos(v) if front else XSR - rx * math.cos(v)
    return Vector((x, sy * (hw - RY + RY * math.sin(v)), z))


def arch_top(x):
    """The arch's top at x (or None outside the arches)."""
    for xa in AXLES:
        d = x - xa
        if abs(d) <= ARCH_R + 1e-9:
            return R + math.sqrt(max(0.0, ARCH_R * ARCH_R - d * d))
    return None


def stations(lvl):
    nc = (4, 2, 1)[lvl]; na = (16, 6, 3)[lvl]
    th = [math.pi / 2 * i / nc for i in range(nc + 1)]
    fy = [0.0, 0.40, 0.72, 0.95] if lvl < 2 else [0.0, 0.72, 0.95]
    by = [0.0, 0.55, 0.60, 0.80] if lvl < 2 else [0.0, 0.55, 0.80]
    span = HW0 - RY

    def fr(ys):
        v = sorted({0.0} | {s * y / span for y in ys for s in (1, -1)} | {-1.0, 1.0})
        return v

    def side(sgn):
        cuts = {XSE, XSR, DDOOR[0], DDOOR[1]}
        for (a, b) in DOORS_R:
            if sgn < 0:
                xm = (a + b) / 2
                cuts |= {a, b} if lvl == 2 else {a, a + 0.05, xm - 0.025, xm + 0.025, b - 0.05, b}
        if lvl < 2:
            for (a, b, _) in (PANES_L if sgn > 0 else PANES_R):
                cuts |= {a, b, a + 0.045, b - 0.045}
            if sgn > 0:
                cuts |= {ENGINE_X} | ({-4.9, -5.6} if lvl == 0 else set())
        for xa in AXLES:
            for i in range(na + 1):
                cuts.add(round(xa + ARCH_R * math.cos(math.pi * i / na), 6))
            for z in (rows(lvl) if lvl < 2 else ()):       # (where the rows cross the arch: no notches)
                if R < z < R + ARCH_R:
                    d = math.sqrt(ARCH_R ** 2 - (z - R) ** 2)
                    cuts |= {xa - d, xa + d}
        cuts = sorted({round(c, 6) for c in cuts if XSR - 1e-9 <= c <= XSE + 1e-9})
        return cuts
    F = [('F', v) for v in fr(fy)][:-1]
    FL = [('FL', t) for t in th][:-1]
    L = [('L', x) for x in reversed(side(1))][:-1]
    BL = [('BL', t) for t in reversed(th)][:-1]
    B = [('B', v) for v in reversed(fr(by))][:-1]
    BR = [('BR', t) for t in th][:-1]
    Rr = [('R', x) for x in side(-1)][:-1]
    FR = [('FR', t) for t in reversed(th)][:-1]
    return F + FL + L + BL + B + BR + Rr + FR


def rows(lvl):
    if lvl == 2:
        return [0.30, 0.56, 0.76, 0.95, 1.13, 1.60, 2.45, 2.66, Z_RB, Z_TOP]
    base = [0.30, 0.42, 0.50, 0.56, 0.62, 0.72, 0.76, 0.88, 0.95, 1.00, 1.13, 1.20, 1.60, 1.90, 2.38, 2.45, 2.50, 2.66, Z_RB]
    if lvl == 0:
        base += [2.02, 2.07]
    nr = (4, 2, 1)[lvl]
    base += [Z_RB + (Z_TOP - Z_RB) * math.sin(math.pi / 2 * i / nr) for i in range(1, nr + 1)]
    return sorted(set(round(z, 6) for z in base))


def in_door_r(x):
    for (a, b) in DOORS_R:
        if a < x < b:
            return (a, b)
    return None


def cls_door(a, b, x, z, lvl):
    if z < 0.50:
        return 'Rubber'
    if lvl == 2:
        return 'GlossBlack'
    xm = (a + b) / 2
    if x < a + 0.05 or x > b - 0.05 or abs(x - xm) < 0.025:
        return 'GlossBlack'
    if z < 1.13 or 1.20 < z < 2.38:
        return 'Glass'
    return 'GlossBlack'


def cls_side(sgn, x, z, lvl):
    if sgn < 0:
        d = in_door_r(x)
        if d and z < 2.45:
            return cls_door(d[0], d[1], x, z, lvl)
    if z < 0.76:
        return skirt()
    if z < 1.13:
        return 'Paint'
    if z < 2.45:
        if lvl == 2:
            return 'GlossBlack'
        if sgn > 0 and x < ENGINE_X and LIV == 'w':
            return 'Grille' if (lvl == 0 and -5.6 < x < -4.9 and 1.20 < z < 1.90) else 'Paint'
        for (a, b, hop) in (PANES_L if sgn > 0 else PANES_R):
            if a < x < b:
                if a + 0.045 < x < b - 0.045 and 1.20 < z < 2.38:
                    return 'GlossBlack' if (hop and lvl == 0 and 2.02 < z < 2.07) else 'Glass'
                return 'GlossBlack'
        return 'GlossBlack'
    return 'GlossBlack' if z < 2.66 else 'Paint'


def cls_front(y, z, lvl):
    ay = abs(y)
    if lvl < 2 and ay > 0.72 and 0.50 < z < 0.76:
        return 'GlossBlack'                        # (the lamps' black housing: the lamps themselves in lamps())
    if z < 0.56:
        return ('IndL' if y > 0 else 'IndR') if ay > 0.72 and lvl == 2 and z > 0.50 else skirt()
    if z < 0.72:
        return 'DRL' if ay > 0.72 else skirt() if z < 0.62 else 'Paint'
    if z < (0.95 if lvl < 2 or LIV == 'w' else 0.88):
        return 'Paint'
    if z < 1.00:
        return 'GlossBlack' if LIV == 'w' else 'Paint'
    if z < 2.38:
        return 'Glass' if (ay < 0.95 and lvl < 2) else 'GlossBlack'
    if z < 2.50:
        return 'GlossBlack'
    if z < Z_RB:
        return 'Screen' if ay < 0.95 else 'GlossBlack'
    return 'Paint'


def cls_rear(y, z, lvl):
    ay = abs(y)
    if lvl < 2 and ay > 0.80 and 0.50 < z < 1.13:
        return 'GlossBlack'
    if z < 0.50:
        return skirt()
    if ay > 0.80:
        if lvl == 2 and z < 1.13:
            return 'Reverse' if z < 0.62 else ('IndL' if y > 0 else 'IndR') if z < 0.76 else 'Brake' if z < 0.95 else 'Tail'
        return 'Paint' if z < 1.60 or z > 2.66 else 'GlossBlack'
    if z < 0.62:
        return skirt()
    if z < (0.95 if lvl < 2 else 1.00) and LIV == 'w':
        return 'Grille' if ay < 0.60 else 'Paint'
    if z < 1.60:
        return 'Paint'
    if 1.90 < z < 2.38 and lvl < 2:
        return 'Glass'
    if 2.50 < z < Z_RB and ay < 0.55:
        return 'Screen'
    return 'GlossBlack' if z < Z_RB else 'Paint'


def cls_corner(k, z, lvl=2):
    sy = 1 if k[1] == 'L' else -1
    if z < 0.62:
        return skirt()
    if k[0] == 'F':
        return 'Paint' if z < 1.13 or z >= Z_RB else 'GlossBlack'
    if lvl == 2 and z < 1.13:
        return ('IndL' if sy > 0 else 'IndR') if z < 0.76 else 'Tail'
    return 'Paint'


def classify(st, mid, z, lvl):
    k = st[0]
    if k in ('L', 'R'):
        return cls_side(1 if k == 'L' else -1, mid.x, z, lvl)
    if k == 'F':
        return cls_front(mid.y, z, lvl)
    if k == 'B':
        return cls_rear(mid.y, z, lvl)
    return cls_corner(k, z, lvl)


def merge(bm, faces):
    """Coplanar faces of one part merged (then the whole mesh is triangulated)."""
    vs = list({v for f in faces for v in f.verts}); es = list({e for f in faces for e in f.edges})
    bmesh.ops.remove_doubles(bm, verts=vs, dist=1e-5)
    vs = [v for v in vs if v.is_valid]; es = [e for e in es if e.is_valid]
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), use_dissolve_boundaries=False, verts=vs, edges=es,
                             delimit={'MATERIAL'})


def shell(lvl, door_bm=None):
    """The body's outer skin (and its underside and roof); with door_bm, the driver's door's faces go there."""
    bm = bmesh.new()
    S = stations(lvl); Z = rows(lvl); n = len(S)
    cache = {}

    def V(target, i, z):
        key = (id(target), i, round(z, 6))
        if key not in cache:
            cache[key] = target.verts.new(spt(S[i], z))
        return cache[key]
    dfaces = []
    for i in range(n):
        i1 = (i + 1) % n
        st, st1 = S[i], S[i1]
        side = st[0] in ('L', 'R') and st1[0] == st[0]
        for zk, zk1 in zip(Z[:-1], Z[1:]):
            zm = (zk + zk1) / 2
            if side:
                b0 = arch_top(st[1]); b1 = arch_top(st1[1])
                if b0 is not None and b1 is not None and zk < R + ARCH_R:
                    if (st[1] - st1[1]) ** 2 > 0 and abs((st[1] + st1[1]) / 2 - min(AXLES, key=lambda a: abs(a - st[1]))) < ARCH_R:
                        lo0 = min(max(b0, zk), zk1); lo1 = min(max(b1, zk), zk1)
                        if lo0 >= zk1 - 1e-7 and lo1 >= zk1 - 1e-7:
                            continue
                        mid = (spt(st, (lo0 + zk1) / 2) + spt(st1, (lo1 + zk1) / 2)) / 2
                        mat = classify(st, mid, (max(lo0, lo1) + zk1) / 2, lvl)
                        vv = [V(bm, i, lo0), V(bm, i1, lo1), V(bm, i1, zk1), V(bm, i, zk1)]
                        vv = [v for j, v in enumerate(vv) if v not in vv[:j]]
                        if len(vv) >= 3:
                            f = bm.faces.new(vv); f.material_index = MI[mat]
                        continue
            mid = (spt(st, zm) + spt(st1, zm)) / 2
            mat = classify(st, mid, zm, lvl)
            tgt = bm
            if door_bm is not None and st[0] == 'L' and DDOOR[0] - 1e-6 <= mid.x <= DDOOR[1] + 1e-6 and 0.42 <= zm <= 2.45:
                tgt = door_bm
            f = tgt.faces.new([V(tgt, i, zk), V(tgt, i1, zk), V(tgt, i1, zk1), V(tgt, i, zk1)]); f.material_index = MI[mat]
            if tgt is door_bm:
                dfaces.append(f)
    # the roof's top: one face over the last ring
    top = [V(bm, i, Z[-1]) for i in range(n)]
    f = bm.faces.new(top); f.material_index = MI['Paint']
    # (outward: away from the bus's middle line)
    for f in bm.faces:
        f.normal_update()
        c = f.calc_center_median()
        if f.normal.dot(Vector((c.x * 0.15, c.y, c.z - 1.5))) < 0:
            f.normal_flip()
    merge(bm, list(bm.faces))
    if door_bm is not None and dfaces:
        for f in dfaces:
            f.normal_update()
            if f.normal.y < 0:
                f.normal_flip()
        merge(door_bm, dfaces)
    # the underside: the bottom ring, round the wheel wells
    pts = []
    for i in range(n):
        st = S[i]; p = spt(st, Z_BOT)
        if st[0] in ('L', 'R'):
            sg = 1 if st[0] == 'L' else -1
            inside = any(abs(p.x - xa) < ARCH_R - 1e-6 for xa in AXLES)
            if inside:
                continue
            edge = next((xa for xa in AXLES if abs(abs(p.x - xa) - ARCH_R) < 1e-6), None)
            if edge is not None:
                going = -1 if sg > 0 else 1                 # (along the left side x decreases, along the right it grows)
                entering = (p.x - edge) * going < 0
                if entering:
                    pts += [p, Vector((p.x, sg * WELL_Y, Z_BOT))]
                else:
                    pts += [Vector((p.x, sg * WELL_Y, Z_BOT)), p]
                continue
            if abs(abs(p.x) - XSE) > 1e-6:
                continue                                   # (the sides' straight runs: no points between)
        pts.append(p)
    if lvl < 2:
        face(bm, pts, 'Well', (0, 0, -1))
    # the wells: the arch's tunnel and the inner wall
    for xa in AXLES:
        path = [(xa + ARCH_R, Z_BOT)] + [(xa + ARCH_R * math.cos(math.pi * i / (16, 6, 3)[lvl]),
                                         R + ARCH_R * math.sin(math.pi * i / (16, 6, 3)[lvl])) for i in range((16, 6, 3)[lvl] + 1)] + [(xa - ARCH_R, Z_BOT)]
        for sg in (1, -1):
            for (x0, z0), (x1, z1) in zip(path[:-1], path[1:]):
                mz = (z0 + z1) / 2; mx = (x0 + x1) / 2
                face(bm, [(x0, sg * HW0, z0), (x1, sg * HW0, z1), (x1, sg * WELL_Y, z1), (x0, sg * WELL_Y, z0)], 'Well',
                     (xa - mx, 0, R - mz))
            if lvl < 2:
                face(bm, [(x, sg * WELL_Y, z) for (x, z) in path], 'Well', (0, sg, 0))
    return bm


# ---------------------------------------------------------------- details
GLYPH_RNG = random.Random(4127)


def glyph_cells():
    """A made-up glyph: a 3x5 grid of lit cells (no real letters), its rows' runs."""
    while True:
        g = [[GLYPH_RNG.random() < 0.55 for c in range(3)] for r in range(5)]
        if 6 <= sum(map(sum, g)) <= 11 and all(any(r) for r in (g[0], g[4])):
            break
    runs = []
    for r, row in enumerate(g):
        c = 0
        while c < 3:
            if row[c]:
                c0 = c
                while c < 3 and row[c]:
                    c += 1
                runs.append((r, c0, c))
            else:
                c += 1
    return runs


GLYPHS = [glyph_cells() for _ in range(16)]


def sign(bm, front, lvl):
    """The destination display's lit blocks: a route number (three glyphs) and made-up words."""
    num, to = {'e': ('18', 'כיכר דיזנגוף'), 'w': ('25', 'שדרות רוטשילד')}.get(LIV, ('4', 'רחוב אלנבי'))
    if front:
        text(bm, num, 'F', -0.66, 2.50, 0.21, 'Sign', lvl); text(bm, to, 'F', 0.18, 2.51, 0.17, 'Sign', lvl, fit=1.12)
    else:
        text(bm, num, 'B', 0.0, 2.52, 0.20, 'Sign', lvl)
    if front and lvl == 0:
        text(bm, num, 'R', 4.42, 2.50, 0.13, 'Sign', lvl)


_TXT = {}


def on_skin(side, u, z, off=0.006):
    """A point of the body's skin: side L, R, F or B; u along it, to the viewer's right."""
    if side in 'LR':
        s_ = 1 if side == 'L' else -1
        return Vector((-s_ * u, s_ * (hw_at(z) + off), z))
    s_ = 1 if side == 'F' else -1
    return Vector(((xf_at(z) + off) if s_ > 0 else (xr_at(z) - off), s_ * u, z))


OUT = {'L': (0, 1, 0), 'R': (0, -1, 0), 'F': (1, 0, 0), 'B': (-1, 0, 0)}


def text(bm, t, side, at, z0, h, mat, lvl=0, fit=None, off=0.006):
    """Words on the skin, middle at `at` (x on the sides, y on the ends), h the letters' height."""
    key = (t, lvl)
    if key not in _TXT:
        c = bpy.data.curves.new('t', 'FONT'); c.body = t[::-1] if any('א' <= q <= 'ת' for q in t) else t
        c.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', check_existing=True); c.resolution_u = 2 if lvl == 0 else 1
        o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
        P = [v.co.copy() for v in me.vertices]; x0, x1 = min(p.x for p in P), max(p.x for p in P); y1 = max(p.y for p in P)
        _TXT[key] = ([((p.x - (x0 + x1) / 2) / y1, p.y / y1) for p in P], [tuple(q.vertices) for q in me.loop_triangles], (x1 - x0) / y1)
        o.to_mesh_clear(); bpy.data.objects.remove(o)
    P, T, w = _TXT[key]; kx = min(h, fit / w) if fit else h; c0 = -at if side == 'L' else at if side in 'RF' else -at
    vs = [bm.verts.new(on_skin(side, c0 + x * kx, z0 + y * h, off)) for x, y in P]
    for q in T:
        f = bm.faces.new([vs[i] for i in q]); f.material_index = MI[mat]; f.normal_update()
        if f.normal.dot(Vector(OUT[side])) < 0:
            f.normal_flip()


def patch(bm, side, pts, mat, off=0.005):
    face(bm, [on_skin(side, u, z, off) for u, z in pts], mat, OUT[side])


def livery(bm, lvl):
    """What is stuck on the paint: the light blue cable, plug and battery, the words, the round signs by the doors, the warning stripes behind."""
    if LIV != 'w':
        clear = lambda a, b, sd: not any(a < xa + ARCH_R + 0.05 and b > xa - ARCH_R - 0.05 for xa in AXLES) and not (sd == 'R' and any(a < q + 0.02 and b > p - 0.02 for p, q in DOORS_R))
        for sd, sg, x1 in (('L', -1, 1.86), ('R', 1, 4.52)):
            stops = sorted({-5.45, x1} | {xa + k * (ARCH_R + 0.05) for xa in AXLES for k in (1, -1)} | ({v for p, q in DOORS_R for v in (p - 0.02, q + 0.02)} if sd == 'R' else set()))
            for a, b in zip(stops[:-1], stops[1:]):
                if b <= x1 and clear(a + 0.01, b - 0.01, sd):
                    patch(bm, sd, [(sg * a, 0.79), (sg * b, 0.79), (sg * b, 0.87), (sg * a, 0.87)], 'Cyan')
        px, u = 1.82, -1.82                                    # (the plug, on the left behind the front wheel: the cable goes up to it)
        Q = lambda *P, off=0.007: patch(bm, 'L', [(u + a, z) for a, z in P], 'Cyan', off)
        Q((-0.04, 0.87), (0.04, 0.87), (0.04, 1.32), (-0.04, 1.32))
        Q((-0.04, 1.32), (0.04, 1.32), (0.13, 1.46), (0.13, 1.68), (0.17, 1.68), (0.17, 1.74), (-0.17, 1.74), (-0.17, 1.68), (-0.13, 1.68), (-0.13, 1.46))
        for s_ in (1, -1):
            Q((s_ * 0.045, 1.74), (s_ * 0.095, 1.74), (s_ * 0.095, 1.98), (s_ * 0.045, 1.98))
            if lvl == 0:
                for dx, dz, k in ((0.30, 1.93, 1.0), (0.31, 1.42, 1.0), (0.29, 1.66, 0.45)):
                    Q(*[(s_ * (dx + a * k), dz + b * k) for a, b in ((0.05, 0.15), (-0.05, -0.01), (0.0, -0.01), (-0.05, -0.15), (0.06, 0.03), (0.01, 0.03))])
        for sd, ux in (('L', 5.62), ('R', -5.62)):             # (the battery at the back)
            for a, b, c, d in ((-0.09, 0.09, 0.62, 1.04), (-0.045, 0.045, 1.04, 1.075)):
                patch(bm, sd, [(ux + a, c), (ux + b, c), (ux + b, d), (ux + a, d)], 'Cyan')
            if lvl == 0:
                for k in range(4):
                    patch(bm, sd, [(ux - 0.06, 0.66 + k * 0.095), (ux + 0.06, 0.66 + k * 0.095), (ux + 0.06, 0.72 + k * 0.095), (ux - 0.06, 0.72 + k * 0.095)], 'Band', 0.009)
        text(bm, 'אוטובוס חשמלי', 'L', -0.70, 0.945, 0.115, 'White', lvl); text(bm, 'אוטובוס חשמלי', 'R', -1.30, 0.945, 0.105, 'White', lvl)
        text(bm, 'אוטובוס חשמלי', 'B', 0.0, 1.36, 0.125, 'White', lvl)
        # in front: the dark panel between the lamps, wider above, its light rim, the words on it
        patch(bm, 'F', [(-0.40, 0.555), (0.40, 0.555), (0.70, 0.93), (-0.70, 0.93)], 'Chrome', 0.004); patch(bm, 'F', [(-0.393, 0.565), (0.393, 0.565), (0.685, 0.920), (-0.685, 0.920)], 'GlossBlack', 0.008)
        text(bm, 'אוטובוס חשמלי', 'F', 0.10, 0.79, 0.085, 'White', lvl, off=0.013)
        for s_ in (1, -1):                                     # (the lamps' black corners run in toward the middle)
            patch(bm, 'F', [(s_ * 0.52, 0.505), (s_ * 0.73, 0.505), (s_ * 0.73, 0.755)], 'GlossBlack', 0.006)
    if lvl == 0:
        for sd, at in (('R', 4.52), ('L', 5.45), ('F', -1.0)):
            for k in range(3 if sd == 'R' else 1 if sd == 'L' else 0):                                       # (round blue signs by the front door: a wheelchair, a pram, on foot, as plain shapes)
                c0, zc = (at if sd == 'R' else -at), 1.03 - k * 0.0; c0 += (-0.02 - k * 0.0) if sd == 'R' else 0; zc = 1.045 if k == 0 else 0.98
                if k:
                    continue
                patch(bm, sd, [(c0 + 0.065 * math.cos(a * math.pi / 8), zc + 0.065 * math.sin(a * math.pi / 8)) for a in range(16)], 'Cyan')
                patch(bm, sd, [(c0 - 0.012 + 0.03 * math.cos(a * math.pi / 5), zc - 0.018 + 0.03 * math.sin(a * math.pi / 5)) for a in range(10)], 'White', 0.008)
                patch(bm, sd, [(c0 - 0.022, zc - 0.01), (c0 - 0.004, zc - 0.01), (c0 - 0.004, zc + 0.045), (c0 - 0.022, zc + 0.045)], 'White', 0.009)
        num = {'e': '2417', 'w': '1086'}.get(LIV, '3052')
        text(bm, num, 'L', 5.15, 0.96, 0.07, 'White' if LIV != 'w' else 'Band', 1); text(bm, num, 'F', -0.43 if LIV != 'w' else 0.62, 0.81 if LIV != 'w' else 0.955, 0.05 if LIV != 'w' else 0.035, 'White', 1, off=0.013)
    # behind: the red and yellow warning stripes over the bumper
    for s_ in (1, -1):
        n = 6 if lvl < 2 else 0
        for k in range(n):
            a = 0.24 + k * 0.09; q = [(a, 0.515), (a + 0.09, 0.515), (a + 0.13, 0.605), (a + 0.04, 0.605)]
            patch(bm, 'B', [(s_ * u, z) for u, z in q], 'Red' if k % 2 else 'Pole')


def mirrors(bm, lvl):
    for s in (1, -1):
        p = [(5.84, s * 1.02, 2.74), (6.10, s * 1.24, 2.78), (6.30, s * 1.38, 2.64), (6.32, s * 1.42, 2.42)]
        if lvl == 0:
            tube(bm, p, 0.022, 6, 'GlossBlack')
        else:
            for a, b in zip(p[:-1], p[1:]):
                cyl(bm, a, b, 0.025, 4, 'GlossBlack', caps=False)
        box(bm, (6.28, s * 1.42 - 0.12, 1.98), (6.36, s * 1.42 + 0.12, 2.42), {'*': 'GlossBlack', '-x': 'MirrorGlass'})


def pod(bm, x0, x1, w, z1, f, b, mat='White', bulge=0.0):
    """A housing on the roof: its nose sloping up over f metres, its back over b, the edges rounded."""
    z0 = Z_TOP - 0.02; h = z1 - z0
    ring_loft(bm, [rrect(x0 + b * t, x1 - f * t, -w + i, w - i, 0.10, z0 + h * k) for t, i, k in ((0, 0, 0), (0.55, 0.02, 0.62), (0.80, 0.07, 0.88), (1.0, 0.17, 1.0))], mat)


def ac_pod(bm, lvl):
    if LIV != 'w':                                              # (the batteries under one tall white housing, the air conditioning behind it)
        if LIV == 'b':
            pod(bm, -2.70, 0.85, 1.00, 3.30, 0.45, 0.35); pod(bm, -5.45, -2.80, 0.96, 3.14, 0.20, 0.30)
            return
        pod(bm, -1.25, 4.05, 1.02, 3.36, 0.95, 0.35); pod(bm, -3.70, -1.35, 0.96, 3.16, 0.20, 0.30); pod(bm, -5.35, -4.05, 0.90, 3.10, 0.20, 0.30)
        if lvl == 0 and LIV == 'e':
            for x in (2.35, 0.55):                              # (the joints of the housing, its louvres, the fans)
                for s in (1, -1):
                    box(bm, (x - 0.006, min(s * 0.98, s * 1.012), 2.93), (x + 0.006, max(s * 0.98, s * 1.012), 3.20), 'Rubber')
            for xc in (-2.05, -3.05):
                cyl(bm, (xc, 0, 3.158), (xc, 0, 3.168), 0.30, 16, 'Grille', caps=True)
            box(bm, (-5.05, -0.5, 3.098), (-4.4, 0.5, 3.106), 'Grille')
    else:
        pod(bm, -0.40, 3.70, 0.98, 3.12, 1.05, 0.70, 'White')
        if lvl == 0:
            for k in range(4):                                  # (the slots in its side)
                for s in (1, -1):
                    x = 2.35 - k * 0.27
                    face(bm, [(x, s * 0.99, 2.955), (x - 0.21, s * 0.99, 2.955), (x - 0.23, s * 0.972, 3.03), (x - 0.02, s * 0.972, 3.03)], 'Grille', (0, s, 0.2))
            for xc in (-2.2, -4.2):                             # roof hatches
                ring_loft(bm, [rrect(xc - 0.35, xc + 0.35, -0.35, 0.35, 0.05, Z_TOP - 0.01), rrect(xc - 0.33, xc + 0.33, -0.33, 0.33, 0.05, Z_TOP + 0.045)], 'White')


def bumpers(bm, lvl):
    box(bm, (LENGTH / 2 - 0.02, -1.16, 0.30), (LENGTH / 2 + 0.05, 1.16, 0.50), skirt())
    box(bm, (-LENGTH / 2 - 0.05, -1.16, 0.30), (-LENGTH / 2 + 0.02, 1.16, 0.50), skirt())
    face(bm, [(LENGTH / 2 + 0.054, -0.26, 0.34), (LENGTH / 2 + 0.054, 0.26, 0.34), (LENGTH / 2 + 0.054, 0.26, 0.46),
              (LENGTH / 2 + 0.054, -0.26, 0.46)], 'Plate', (1, 0, 0))
    face(bm, [(-LENGTH / 2 - 0.054, -0.26, 0.34), (-LENGTH / 2 - 0.054, 0.26, 0.34), (-LENGTH / 2 - 0.054, 0.26, 0.46),
              (-LENGTH / 2 - 0.054, -0.26, 0.46)], 'Plate', (-1, 0, 0))
    if lvl == 0:
        for yc in (0.45, -0.25):                         # the wipers, parked at the windscreen's foot
            a = Vector((xf_at(1.04) + 0.02, yc, 1.04)); b = Vector((xf_at(1.10) + 0.02, yc - 0.62, 1.10))
            cyl(bm, a, b, 0.012, 4, 'GlossBlack', caps=False)
        # door rubbers' handles (emergency release boxes) and step lights skipped; the tow eyes
        for s in (1, -1):
            box(bm, (LENGTH / 2 + 0.05, s * 0.55 - 0.05, 0.36), (LENGTH / 2 + 0.07, s * 0.55 + 0.05, 0.44), 'DarkMetal')


def cup(bm, x, y, z, r, sg, dome, lvl, bowl='Reflector', inner=0.55, out=0.022):
    """A round lamp on the front (sg 1) or the back (-1): a chrome rim standing out of the housing, the bowl sloping in, a domed lens."""
    n = 20 if lvl == 0 else 8
    P = lambda rr, d, k: (x + sg * d, y + rr * math.cos(2 * math.pi * k / n), z + rr * math.sin(2 * math.pi * k / n))
    prof = [(r * 1.09, 0.0, 'Chrome'), (r * 1.09, out, 'Chrome'), (r, out + 0.002, bowl), (r * inner, 0.006, dome), (r * inner * 0.94, 0.016, dome),
            (r * inner * 0.62, 0.025, dome)] if lvl == 0 else [(r, 0.006, dome)]
    for (r0, d0, m), (r1, d1, _) in zip(prof[:-1], prof[1:]):
        for k in range(n):
            c = Vector((0, math.cos(2 * math.pi * (k + .5) / n), math.sin(2 * math.pi * (k + .5) / n)))
            want = c if abs(r1 - r0) < 1e-6 else Vector((sg, 0, 0)) + c * ((d0 - d1) / (r1 - r0) if r1 != r0 else 0) * 1.0
            face(bm, [P(r0, d0, k), P(r0, d0, k + 1), P(r1, d1, k + 1), P(r1, d1, k)], m, want if m != 'Chrome' or abs(r1 - r0) < 1e-6 else (sg, 0, 0))
    r1, d1, m = prof[-1]
    face(bm, [P(r1, d1, k) for k in range(n)], m, (sg, 0, 0))


def bars(bm, x, sg, y0, y1, z0, z1, w, d, mat):
    """A raised frame round a housing on the front or the back."""
    a, b = sorted((x - sg * 0.004, x + sg * d))
    for (ya, yb, za, zb) in ((y0, y1, z0, z0 + w), (y0, y1, z1 - w, z1), (y0, y0 + w, z0 + w, z1 - w), (y1 - w, y1, z0 + w, z1 - w)):
        box(bm, (a, ya, za), (b, yb, zb), mat)


def lamps(bm, lvl):
    """The lamps, as real buses have them: in front two round ones a side with the day light's strip over them and the indicator under;
    behind, a black column of four round ones (tail, brake, indicator, reverse) and a reflector."""
    xf, xr = LENGTH / 2, -LENGTH / 2
    for s in (1, -1):
        ind = 'IndL' if s > 0 else 'IndR'
        Y = lambda a, b: tuple(sorted((s * a, s * b)))
        y0, y1 = Y(0.725, 1.07)
        for yc, r in ((0.985, 0.070), (0.815, 0.062)):
            cup(bm, xf, s * yc, 0.632, r, 1, 'DRL', lvl)
        q0, q1 = Y(0.745, 1.05)
        box(bm, (xf - 0.004, q0, 0.722), (xf + 0.018, q1, 0.740), 'DRL')
        q0, q1 = Y(0.745, 1.05)
        box(bm, (xf - 0.004, q0, 0.518), (xf + 0.016, q1, 0.545), ind)
        y0r, y1r = Y(0.815, 1.065)
        for zc, m in ((1.045, 'Tail'), (0.905, 'Brake'), (0.765, ind), (0.628, 'Reverse')):
            cup(bm, xr, s * 0.94, zc, 0.056, -1, m, lvl, bowl=m, inner=0.72)
        if lvl == 0:
            bars(bm, xf, 1, y0, y1, 0.503, 0.757, 0.010, 0.026, 'GlossBlack')
            bars(bm, xr, -1, y0r, y1r, 0.545, 1.125, 0.012, 0.026, 'GlossBlack')
            q0, q1 = Y(0.85, 1.03); box(bm, (xr - 0.056, q0, 0.39), (xr - 0.048, q1, 0.43), 'Tail')       # (the reflector in the bumper)
            if LIV == 'w':
                cup(bm, xf + 0.05, s * 0.93, 0.40, 0.045, 1, 'Reflector', 0)                               # (a fog lamp in the bumper)
            else:
                for k in range(5):                                                                         # (the day lights: a row of five)
                    q0, q1 = Y(0.66 + k * 0.075, 0.70 + k * 0.075); box(bm, (xf + 0.045, q0, 0.395), (xf + 0.058, q1, 0.435), 'DRL')
    if lvl == 0:
        box(bm, (xr - 0.012, -0.22, 2.462), (xr + 0.004, 0.22, 2.490), 'Brake')                            # (the high brake light)


def seams(bm):
    """What makes sheet metal read as panels: the flaps' and skirts' dark joints, the engine door's louvres, lips round the arches, marker lamps."""
    w, d = 0.005, 0.0022
    xf, xr = LENGTH / 2, -LENGTH / 2

    def vline(x, sg, z0, z1):
        y = hw_at(z0); a, b = sorted((sg * (y - 0.002), sg * (y + d))); box(bm, (x - w, a, z0), (x + w, b, z1), 'Rubber', skip=('-y' if sg > 0 else '+y', '-z', '+z'))

    def hline(x0, x1, sg, z):
        y = hw_at(z); a, b = sorted((sg * (y - 0.002), sg * (y + d))); box(bm, (x0, a, z - w), (x1, b, z + w), 'Rubber', skip=('-y' if sg > 0 else '+y', '-x', '+x'))
    clear = lambda x: all(abs(x - xa) > ARCH_R + 0.08 for xa in AXLES)
    for sg in (1, -1):
        doors = DOORS_R if sg < 0 else [DDOOR]
        xs = [x for x in (4.40, 2.45, 1.30, 0.15, -1.00, -1.95, -3.42, -4.55, -5.55) if clear(x) and not any(a - 0.05 < x < b + 0.05 for a, b in doors)]
        for x in xs:
            vline(x, sg, 0.43, 0.93)
        # (between the joints: the flaps' lower edge)
        for a, b in zip(xs[1:], xs[:-1]):
            if b - a < 1.6 and clear((a + b) / 2) and not any(a < (p + q) / 2 < b for p, q in doors):
                hline(a, b, sg, 0.905)
                y = hw_at(0.8); lo, hi = sorted((sg * (y - 0.002), sg * (y + 0.010))); xm = (a + b) / 2
                box(bm, (xm - 0.045, lo, 0.850), (xm + 0.045, hi, 0.872), 'DarkMetal')                      # (its catch)
        for x in (5.0 if sg < 0 else 5.35, 2.1, 0.9 if sg < 0 else 0.5, -1.4, -4.9):                        # (the amber marker lamps)
            if any(a < x < b for a, b in doors):
                continue
            y = hw_at(0.5); lo, hi = sorted((sg * (y - 0.002), sg * (y + 0.012)))
            box(bm, (x - 0.05, lo, 0.50), (x + 0.05, hi, 0.535), 'Pole')
        for xa in AXLES:                                                                                    # (a rubber lip round each arch)
            pts = [(xa + ARCH_R, Z_BOT)] + [(xa + ARCH_R * math.cos(math.pi * i / 16), R + ARCH_R * math.sin(math.pi * i / 16)) for i in range(17)] + [(xa - ARCH_R, Z_BOT)]
            for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
                o = lambda x, z: (xa + (x - xa) * 1.045, R + (z - R) * 1.045 if z > R else z)
                (X0, Z0), (X1, Z1) = o(x0, z0), o(x1, z1); y = lambda z: sg * (hw_at(z) + 0.014)
                face(bm, [(x0, y(z0), z0), (x1, y(z1), z1), (X1, y(Z1), Z1), (X0, y(Z0), Z0)], 'Rubber', (0, sg, 0))
                mx, mz = (X0 + X1) / 2 - xa, max(0.0, (Z0 + Z1) / 2 - R)
                face(bm, [(X0, y(Z0), Z0), (X1, y(Z1), Z1), (X1, sg * (hw_at(Z1) - 0.01), Z1), (X0, sg * (hw_at(Z0) - 0.01), Z0)], 'Rubber', (mx, 0, mz + 1e-6))
    # behind: the engine door (its outline, hinges, catch) and its louvres
    z0, z1, yy = 0.56, 1.86, 0.76
    for (ya, yb, za, zb) in ((-yy, yy, z0 - w, z0 + w), (-yy, yy, z1 - w, z1 + w), (-yy - w, -yy + w, z0, z1), (yy - w, yy + w, z0, z1)):
        box(bm, (xr - d, ya, za), (xr + 0.002, yb, zb), 'Rubber', skip=('+x',))
    for yc in (-0.5, 0.5):
        box(bm, (xr - 0.014, yc - 0.06, z1 - 0.012), (xr + 0.002, yc + 0.06, z1 + 0.03), 'DarkMetal')
    box(bm, (xr - 0.012, -0.09, 1.20), (xr + 0.002, 0.09, 1.235), 'GlossBlack')
    for k in range(7 if LIV == 'w' else 0):               # (louvres: slats leaning out and down)
        z = 0.640 + k * 0.045
        face(bm, [(xr + 0.0, -0.59, z + 0.032), (xr + 0.0, 0.59, z + 0.032), (xr - 0.020, 0.59, z), (xr - 0.020, -0.59, z)], 'Band2', (-1, 0, 0.6))
        face(bm, [(xr - 0.020, -0.59, z), (xr - 0.020, 0.59, z), (xr - 0.001, 0.59, z - 0.004), (xr - 0.001, -0.59, z - 0.004)], 'Grille', (0, 0, -1))
    # in front: the grille's slats, the joint of the front panel
    for k in range(0):
        z = 0.578 + k * 0.038
        box(bm, (xf - 0.002, -0.385, z), (xf + 0.014, 0.385, z + 0.014), 'Trim')
    if LIV == 'w':
        box(bm, (xf - 0.002, -1.05, 0.62 - w), (xf + d, 1.05, 0.62 + w), 'Rubber', skip=('-x',))
    for sg in ((1, -1) if LIV != 'w' else (1,)):               # (the grilles in the skirt by the back wheel)
        for x0, x1 in ((-4.45, -3.85), (-5.30, -4.75)) if sg > 0 else ((-5.30, -4.80),):
            for k in range(6):
                y = hw_at(0.5); lo, hi = sorted((sg * (y - 0.002), sg * (y + 0.004))); box(bm, (x0, lo, 0.52 + k * 0.035), (x1, hi, 0.54 + k * 0.035), 'Grille')


def interior(bm, lvl):
    """The cabin: floor, linings, ceiling, wheel housings, seats, poles; the driver's place."""
    yi = HW0 - 0.04
    x0, x1 = -LENGTH / 2 + 0.15, LENGTH / 2 - 0.15
    # the floor (round the wells)
    face(bm, [(x0, -WELL_Y + 0.02, Z_FLOOR), (x1, -WELL_Y + 0.02, Z_FLOOR), (x1, WELL_Y - 0.02, Z_FLOOR), (x0, WELL_Y - 0.02, Z_FLOOR)], 'Carpet', (0, 0, 1))
    cuts = [x0] + [c for xa in sorted(AXLES) for c in (xa - ARCH_R - 0.03, xa + ARCH_R + 0.03)] + [x1]
    for s in (1, -1):
        for a, b in zip(cuts[0::2], cuts[1::2]):
            face(bm, [(a, s * (WELL_Y - 0.02), Z_FLOOR), (b, s * (WELL_Y - 0.02), Z_FLOOR), (b, s * yi, Z_FLOOR), (a, s * yi, Z_FLOOR)], 'Carpet', (0, 0, 1))
        # the wheel housings
        for xa in AXLES:
            box(bm, (xa - ARCH_R - 0.03, min(s * (WELL_Y - 0.02), s * yi), Z_FLOOR - 0.001),
                (xa + ARCH_R + 0.03, max(s * (WELL_Y - 0.02), s * yi), R + ARCH_R + 0.04), 'Interior',
                skip=('-z', '+y' if s > 0 else '-y'))          # (open toward the arch: the tunnel is its outside)
    # wall linings below the windows (not over the doors), the headers above them, the ceiling
    for s in (1, -1):
        gaps = (DOORS_R if s < 0 else [DDOOR]) + [(xa - ARCH_R - 0.03, xa + ARCH_R + 0.03) for xa in AXLES]
        xs = [x0]
        for a, b in sorted(gaps):
            xs += [a, b]
        xs.append(x1)
        for a, b in zip(xs[0::2], xs[1::2]):
            face(bm, [(a, s * yi, Z_FLOOR), (b, s * yi, Z_FLOOR), (b, s * yi, 1.13), (a, s * yi, 1.13)], 'Interior', (0, -s, 0))
        face(bm, [(x0, s * (hw_at(2.45) - 0.03), 2.45), (x1, s * (hw_at(2.45) - 0.03), 2.45), (x1, s * 1.14, 2.62), (x0, s * 1.14, 2.62)],
             'Interior', (0, -s, -0.3))
    face(bm, [(x0, -1.14, 2.62), (x1, -1.14, 2.62), (x1, 1.14, 2.62), (x0, 1.14, 2.62)], 'Headliner', (0, 0, -1))
    # the back wall (round the rear window), the front header
    face(bm, [(x0, -yi, Z_FLOOR), (x0, yi, Z_FLOOR), (x0, yi, 1.90), (x0, -yi, 1.90)], 'Interior', (1, 0, 0))
    face(bm, [(x0, -1.14, 2.38), (x0, 1.14, 2.38), (x0, 1.14, 2.62), (x0, -1.14, 2.62)], 'Interior', (1, 0, 0))
    for s in (1, -1):
        face(bm, [(x0, s * 0.80, 1.90), (x0, s * yi, 1.90), (x0, s * 1.14, 2.38), (x0, s * 0.80, 2.38)], 'Interior', (1, 0, 0))
    xh = xf_at(2.45) - 0.08
    face(bm, [(xh, -1.14, 2.45), (xh, 1.14, 2.45), (xh, 1.14, 2.62), (xh, -1.14, 2.62)], 'Interior', (-1, 0, 0))
    # the rear platform and bench
    box(bm, (x0, -yi, Z_FLOOR), (-5.05, yi, 0.62), 'Interior', skip=('-z',))
    seats = [(s, x) for x in (2.30, 1.50, -1.10, -1.85, -3.85, -4.60) for s in (1, -1) if not (s < 0 and -4.70 < x < -3.40)]
    for s, x in seats:
        seat(bm, x, s, Z_FLOOR, lvl)
    seat(bm, -5.40, 0, 0.62, lvl, bench=True)
    if lvl == 0:
        # grab poles (at the seats' aisle ends, the doors) and the ceiling's rails
        for s, x in seats:
            cyl(bm, (x + 0.28, s * 0.30, Z_FLOOR), (x + 0.28, s * 0.30, 2.62), 0.018, 6, 'Pole', caps=False)
        for (a, b) in DOORS_R:
            for xp in (a - 0.08, b + 0.08):
                if xp < 4.75:
                    cyl(bm, (xp, -1.05, Z_FLOOR), (xp, -1.05, 2.62), 0.018, 6, 'Pole', caps=False)
            cyl(bm, ((a + b) / 2, -0.85, Z_FLOOR), ((a + b) / 2, -0.85, 2.62), 0.018, 6, 'Pole', caps=False)
        for s in (1, -1):
            cyl(bm, (-5.2, s * 0.42, 2.42), (3.9, s * 0.42, 2.42), 0.016, 6, 'Pole', caps=False)
            for x in (-5.2, -1.6, 1.0, 3.9):
                cyl(bm, (x, s * 0.42, 2.42), (x, s * 0.42, 2.62), 0.012, 4, 'Pole', caps=False)
        # the wheelchair place: a folding bench and a rail on the left, opposite the middle door
        box(bm, (-0.55, 1.12, 0.95), (0.55, 1.20, 1.00), 'Pole')
    driver(bm, lvl)


def seat(bm, x, s, zf, lvl, bench=False):
    if bench:
        y0, y1 = -1.15, 1.15
    else:
        y0, y1 = sorted((s * 0.30, s * 1.16))
    if lvl == 2:
        return
    box(bm, (x - 0.22, y0, zf + 0.40), (x + 0.22, y1, zf + 0.48), 'Seat')
    if lvl == 0:
        # the back: leaning back a little (a sheared box), the frame under the cushion
        b0, b1, t0, t1 = x - 0.27, x - 0.19, x - 0.33, x - 0.25
        zb, zt = zf + 0.46, zf + 1.08
        pts = lambda xa, xb, y: [(xa, y, zb), (xb, y, zb), (xb + (t1 - b1), y, zt), (xa + (t0 - b0), y, zt)]
        A_, B_ = pts(b0, b1, y0), pts(b0, b1, y1)
        for k in range(4):
            k1 = (k + 1) % 4
            mid = (Vector(A_[k]) + Vector(A_[k1])) / 2
            face(bm, [A_[k], A_[k1], B_[k1], B_[k]], 'Seat', (Vector(A_[k]) + Vector(A_[k1])) / 2 - Vector((x - 0.27, y0, (zb + zt) / 2)))
        face(bm, A_, 'Seat', (0, -1, 0)); face(bm, B_, 'Seat', (0, 1, 0))
        box(bm, (x - 0.04, (y0 + y1) / 2 - 0.25, zf), (x + 0.04, (y0 + y1) / 2 + 0.25, zf + 0.40), 'DarkMetal', skip=('-z', '+z'))
    else:
        box(bm, (x - 0.27, y0, zf + 0.48), (x - 0.19, y1, zf + 1.05), 'Seat')


def driver(bm, lvl):
    yi = HW0 - 0.04
    xdash = xf_at(1.0) - 0.06
    box(bm, (3.95, 0.12, Z_FLOOR), (5.35, yi, DRV_FLOOR), 'Interior', skip=('-z',))              # the platform
    if lvl < 2:
        box(bm, (5.35, 0.12, Z_FLOOR), (xdash, yi, 1.02), {'*': 'Dash'})                       # the dash's foot
        box(bm, (4.80, 0.12, DRV_FLOOR), (5.35, 0.42, 1.02), 'Dash', skip=('-z',))              # (round the footwell)
        box(bm, (4.80, 1.00, DRV_FLOOR), (5.35, yi, 1.02), 'Dash', skip=('-z',))
        box(bm, (4.80, 0.12, 0.96), (5.35, yi, 1.05), 'Dash')                                    # the dash's top
        box(bm, (4.70, 0.52, 1.05), (4.95, 0.92, 1.30), 'Dash')                                  # the instruments' hood
        box(bm, (H.x - 0.24, H.y - 0.25, DRV_FLOOR + 0.12), (H.x + 0.24, H.y + 0.25, H.z - 0.07), 'Seat')    # the seat
        box(bm, (H.x - 0.36, H.y - 0.25, H.z - 0.07), (H.x - 0.26, H.y + 0.25, H.z + 0.68), 'Seat')
        box(bm, (3.95, 0.10, DRV_FLOOR), (4.60, 0.14, 1.55), 'Interior')                         # the cab's partition
    if lvl == 0:
        # the column from the hub into the dash
        cyl(bm, WHEEL_C - WHEEL_N * 0.03, WHEEL_C - WHEEL_N * 0.42, 0.035, 8, 'Dash')
        box(bm, (H.x - 0.05, H.y - 0.05, DRV_FLOOR), (H.x + 0.05, H.y + 0.05, DRV_FLOOR + 0.12), 'DarkMetal', skip=('-z', '+z'))
        # the ticket machine by the front door
        box(bm, (4.55, -0.05, 1.05), (4.80, 0.12, 1.40), 'Screen')


def steering_bm():
    bm = bmesh.new()
    n = WHEEL_N.normalized(); u = Vector((0, 1, 0)); v = n.cross(u).normalized()
    c = WHEEL_C; r, t = WHEEL_RAD, 0.016
    seg, ts = 24, 6
    pts = [[c + (r + t * math.cos(2 * math.pi * j / ts)) * (math.cos(2 * math.pi * i / seg) * u + math.sin(2 * math.pi * i / seg) * v)
            + t * math.sin(2 * math.pi * j / ts) * n for j in range(ts)] for i in range(seg)]
    for i in range(seg):
        for j in range(ts):
            i1, j1 = (i + 1) % seg, (j + 1) % ts
            ctr = c + r * (math.cos(2 * math.pi * (i + 0.5) / seg) * u + math.sin(2 * math.pi * (i + 0.5) / seg) * v)
            q = [pts[i][j], pts[i1][j], pts[i1][j1], pts[i][j1]]
            face(bm, q, 'Rubber', sum((Vector(p) for p in q), Vector()) / 4 - ctr)
    for a in (0.0, math.pi, -math.pi / 2):
        d = math.cos(a) * u + math.sin(a) * v
        p0 = c + d * 0.05; p1 = c + d * (r - 0.01)
        cyl(bm, p0, p1, 0.012, 4, 'DarkMetal', caps=False)
    cyl(bm, c - n * 0.03, c + n * 0.015, 0.055, 12, 'Dash')
    return bm


# ---------------------------------------------------------------- the wheel
def revolve(bm, prof, segs, mat, outward=True):
    rings = []
    for k in range(segs):
        th = 2 * math.pi * k / segs
        rings.append([bm.verts.new((r * math.sin(th), y, r * math.cos(th))) for (r, y) in prof])
    for k in range(segs):
        a, b = rings[k], rings[(k + 1) % segs]
        for j in range(len(prof) - 1):
            f = bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
            f.material_index = MI[mat(j) if callable(mat) else mat]
    return rings


def wheel_bm(lvl):
    """The left wheel about its axle (y toward the outside): a 275/80 R22.5 tyre, a steel disc rim, the hub and nuts."""
    bm = bmesh.new()
    W = TYRE[0] / 1000; hw = W / 2; rr = RIM_R
    segs = (36, 10, 8)[lvl]
    side = [(rr + 0.006, hw * 0.82), (rr + 0.06, hw * 0.98), (rr + 0.13, hw * 1.02), (R - 0.04, hw * 0.98), (R - 0.012, hw * 0.88)]
    tread = [(R, hw * 0.74), (R, hw * 0.40), (R - 0.008, hw * 0.36), (R - 0.008, hw * 0.24), (R, hw * 0.20), (R, 0.0)]
    half = side + tread
    prof = half + [(r, -y) for (r, y) in reversed(half[:-1])]
    if lvl == 1:
        prof = [side[0], side[2], (R, hw * 0.7), (R, -hw * 0.7), (side[2][0], -side[2][1]), (side[0][0], -side[0][1])]
    if lvl == 2:
        prof = [(rr, hw * 0.9), (R, hw * 0.7), (R, -hw * 0.7), (rr, -hw * 0.9)]
    revolve(bm, prof, segs, 'Rubber')
    # the rim: lip, the disc dished in, its raised centre, the hub (the face toward +y)
    rim = [(rr + 0.010, hw * 0.80), (rr - 0.006, hw * 0.80), (rr - 0.020, hw * 0.55), (0.22, hw * 0.45), (0.17, hw * 0.52),
           (0.125, hw * 0.52)]
    if lvl:
        rim = [rim[0], rim[3], rim[5]]
    if lvl < 2:
        revolve(bm, rim, segs, 'Rim')
    if lvl == 2:
        face(bm, [(rr * math.sin(2 * math.pi * k / segs), hw * 0.9, rr * math.cos(2 * math.pi * k / segs)) for k in range(segs)], 'Rim', (0, 1, 0))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return bm
    if lvl:
        f = face(bm, [(0.125 * math.sin(2 * math.pi * k / segs), hw * 0.52, 0.125 * math.cos(2 * math.pi * k / segs)) for k in range(segs)], 'DarkMetal', (0, 1, 0))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return bm
    hub = [(0.125, hw * 0.52), (0.105, hw * 0.60), (0.075, hw * 0.66), (0.0, hw * 0.68)]
    revolve(bm, hub, max(12, segs // 2) if lvl == 0 else 10, 'DarkMetal')
    if lvl == 0:
        for k in range(10):                       # ten nuts round the hub
            a = 2 * math.pi * k / 10
            cyl(bm, (0.145 * math.sin(a), hw * 0.52 - 0.01, 0.145 * math.cos(a)), (0.145 * math.sin(a), hw * 0.52 + 0.03, 0.145 * math.cos(a)),
                0.014, 6, 'Chrome')
        for k in range(8):                        # hand holes in the disc (dark patches)
            a = 2 * math.pi * (k + 0.5) / 8; rc_ = 0.195
            pts = []
            for j in range(6):
                b = 2 * math.pi * j / 6
                x = rc_ * math.sin(a) + 0.022 * math.cos(b); z = rc_ * math.cos(a) + 0.022 * math.sin(b)
                pts.append((x, hw * 0.49 + 0.004, z))
            face(bm, pts, 'Well', (0, 1, 0))
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index == MI['Rubber']])
    return bm


def lod_wheels(bm, lvl):
    w = wheel_bm(lvl)
    for x in AXLES:
        for s in (1, -1):
            append(bm, w, Matrix.Translation((x, s * TRACK / 2, R)), mirror_y=s < 0)
    w.free()


# ---------------------------------------------------------------- the game's objects
def sharpen(bm, deg=35):
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) != 2:
            e.smooth = False
            continue
        e.smooth = e.calc_face_angle(math.pi) < math.radians(deg)


def to_object(bm, name, offset=Vector()):
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-9], context='FACES')
    sharpen(bm)
    bmesh.ops.translate(bm, verts=bm.verts, vec=-offset)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    part = [DMATS[p.material_index] for p in me.polygons]
    uvl = me.uv_layers.new(name='UVMap')
    uv = np.zeros((len(me.loops), 2), np.float32)
    for p, n_ in zip(me.polygons, part):
        uv[p.loop_start:p.loop_start + p.loop_total] = cell_uv(n_)
    uvl.data.foreach_set('uv', uv.ravel())
    for m in game_materials():
        me.materials.append(m)
    me.polygons.foreach_set('material_index', [game_mat(n_) for n_ in part])
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    assert ob.name == name, ob.name
    return ob


def halve(bm, lvl):
    """The 18 m bus: each half is the 12 m one cut across, and the grey folding part's own half put on the cut (the back half's with a round
    drum at the joint, so that no gap opens on a bend)."""
    if LIV not in 'ab':
        return
    x = CUT_A if LIV == 'a' else CUT_B; sg = 1 if LIV == 'a' else -1
    bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=(x, 0, 0), plane_no=(1, 0, 0), clear_inner=sg > 0, clear_outer=sg < 0)
    if bm.verts and lvl is not None:
        j = JOINT_A if LIV == 'a' else JOINT_B; n = (8, 4, 1)[lvl]
        def ring(px, i):
            w, z0, z1, c = 1.225 - i, 0.42 + i, 2.84 - i, 0.16
            return [(px, w, z0 + c), (px, w, z1 - c), (px, w - c, z1), (px, -w + c, z1), (px, -w, z1 - c), (px, -w, z0 + c), (px, -w + c, z0), (px, w - c, z0)]
        R_ = [ring(x + (j - x) * k / (2 * n), 0.055 if k % 2 else 0.0) for k in range(2 * n + 1)]
        for a, b in zip(R_[:-1], R_[1:]):
            for k in range(8):
                k1 = (k + 1) % 8; m = sum((Vector(q) for q in (a[k], a[k1], b[k], b[k1])), Vector()) / 4
                face(bm, [a[k], a[k1], b[k1], b[k]], 'Fold', (0, m.y, m.z - 1.63))
        if LIV == 'b':
            m = (48, 24, 12)[lvl]; P = [(j + (1.16 - (0.05 if k % 2 and lvl < 2 else 0)) * math.cos(2 * math.pi * k / m), (1.16 - (0.05 if k % 2 and lvl < 2 else 0)) * math.sin(2 * math.pi * k / m)) for k in range(m)]
            for k in range(m):
                (ax, ay), (bx, by) = P[k], P[(k + 1) % m]; face(bm, [(ax, ay, 0.46), (bx, by, 0.46), (bx, by, 2.80), (ax, ay, 2.80)], 'Fold', ((ax + bx) / 2 - j, (ay + by) / 2, 0))
            face(bm, [(a, b, 2.80) for a, b in P], 'Fold', (0, 0, 1))


ALL_DOORS, ALL_PANES = list(DOORS_R), list(PANES_R)


def build(liv):
    global LIV, AXLES, DOORS_R, PANES_R
    LIV = liv; N_ = PRE[liv]
    AXLES = (XR_AX,) if liv == 'b' else (XF_AX, XR_AX)
    DOORS_R = ALL_DOORS[:2] if liv == 'a' else ALL_DOORS; PANES_R = ALL_PANES + ([(-4.75, -3.45, False)] if liv == 'a' else [])
    # the near model
    door_bm = bmesh.new()
    body = shell(0, door_bm)
    sign(body, True, 0); sign(body, False, 0)
    mirrors(body, 0); ac_pod(body, 0); bumpers(body, 0); lamps(body, 0); seams(body); interior(body, 0); livery(body, 0)
    # the driver's door: its inside (a lining below the window), its edges
    yi = HW0 - 0.04
    x0, x1 = DDOOR
    face(door_bm, [(x0, yi, 0.42), (x1, yi, 0.42), (x1, yi, 1.13), (x0, yi, 1.13)], 'Interior', (0, -1, 0))
    for (p, q) in (((x0, 0.42), (x1, 0.42)), ((x1, 0.42), (x1, 2.45)), ((x1, 2.45), (x0, 2.45)), ((x0, 2.45), (x0, 0.42))):
        face(door_bm, [(p[0], hw_at(p[1]), p[1]), (q[0], hw_at(q[1]), q[1]), (q[0], yi, q[1]), (p[0], yi, p[1])], 'GlossBlack')
    for f in door_bm.faces:
        if f.material_index == MI['GlossBlack'] and abs(f.normal.y) < 0.5:
            c = f.calc_center_median(); f.normal_update()
            if f.normal.dot(Vector((c.x - (x0 + x1) / 2, 0, c.z - 1.4))) < 0:
                f.normal_flip()
    if liv == 'b':
        door_bm.clear(); box(door_bm, (-4.0, -0.02, 0.6), (-3.98, 0.0, 0.62), 'Interior')          # (no driver's door on it: a crumb inside)
    halve(body, 0)
    objs = {}
    objs['body'] = to_object(body, N_ + '_body')
    objs['door'] = to_object(door_bm, N_ + '_door', offset=HINGE)
    objs['wheel'] = to_object(wheel_bm(0), N_ + '_wheel')
    objs['steer'] = to_object(steering_bm(), N_ + '_steer', offset=WHEEL_C)
    # the far models: lod1 (lighter shell and cabin, the four wheels), lod2 (no cabin, the glass dark)
    b1 = shell(1)
    sign(b1, True, 1); sign(b1, False, 1); mirrors(b1, 1); ac_pod(b1, 1); bumpers(b1, 1); lamps(b1, 1); interior(b1, 1); livery(b1, 1)
    halve(b1, 1); lod_wheels(b1, 1)
    objs['lod1'] = to_object(b1, N_ + '_lod1')
    b2 = shell(2)
    for s in (1, -1):
        box(b2, (6.28, s * 1.42 - 0.10, 2.0), (6.36, s * 1.42 + 0.10, 2.40), 'GlossBlack')
    ac_pod(b2, 2); livery(b2, 2)
    face(b2, [(LENGTH / 2 + 0.004, -0.26, 0.34), (LENGTH / 2 + 0.004, 0.26, 0.34), (LENGTH / 2 + 0.004, 0.26, 0.46),
              (LENGTH / 2 + 0.004, -0.26, 0.46)], 'Plate', (1, 0, 0))
    face(b2, [(-LENGTH / 2 - 0.004, -0.26, 0.34), (-LENGTH / 2 - 0.004, 0.26, 0.34), (-LENGTH / 2 - 0.004, 0.26, 0.46),
              (-LENGTH / 2 - 0.004, -0.26, 0.46)], 'Plate', (-1, 0, 0))
    halve(b2, 2); lod_wheels(b2, 2)
    objs['lod2'] = to_object(b2, N_ + '_lod2')
    b = objs['body']
    n = WHEEL_N.normalized()
    b['steer_c'] = [round(WHEEL_C.y, 4), round(WHEEL_C.z, 4), round(WHEEL_C.x, 4)]
    b['steer_n'] = [round(n.y, 4), round(n.z, 4), round(n.x, 4)]
    if liv in 'ab':                                            # (the joint, and the part of the 12 m each half fills: its middle and length)
        b['hitch'] = JOINT_A if liv == 'a' else JOINT_B; lo, hi = (JOINT_A, LENGTH / 2) if liv == 'a' else (-LENGTH / 2, JOINT_B); b['mid'] = (lo + hi) / 2; b['part'] = hi - lo
    b['wheels_front'] = round(XF_AX if liv != 'b' else XR_AX, 4); b['wheels_rear'] = round(XR_AX, 4)
    b['track'] = round(TRACK / 2, 4); b['wheel_r'] = round(R, 4)
    b['half_width'] = HW0; b['length'] = LENGTH
    b['seat'] = [round(H.y, 4), round(H.z, 4), round(H.x, 4)]
    b['door_hinge'] = [round(HINGE.y, 4), 0.0, round(HINGE.x, 4)]
    b['door_open'] = round(DOOR_OPEN, 4)
    for k, v in SPEC.items():
        b[k] = v
    return objs


def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_extras=True,
                              export_apply=False, export_yup=True, export_materials='EXPORT', export_normals=True,
                              export_texcoords=True, export_draco_mesh_compression_enable=False, export_animations=False,
                              export_skins=False, export_morph=False, export_cameras=False, export_lights=False)


def checks(objs):
    out = {}
    for k, o in objs.items():
        me = o.data; me.calc_loop_triangles()
        co = np.array([v.co[:] for v in me.vertices])
        lo, hi = co.min(0), co.max(0)
        out[o.name] = dict(triangles=len(me.loop_triangles), size=[round(float(v), 3) for v in hi - lo],
                           min=[round(float(v), 3) for v in lo], max=[round(float(v), 3) for v in hi],
                           materials=sorted({GAME_MATS[p.material_index] for p in me.polygons}))
    fails = []
    # the tyre at full lock and full bump inside the front arch and clear of the well's inner wall
    w = np.array([v.co[:] for v in objs['wheel'].data.vertices])
    for sg in (1, -1):
        for a in (-STEER, 0.0, STEER):
            ca, sa = math.cos(a), math.sin(a)
            x = w[:, 0] * ca - w[:, 1] * sa; y = w[:, 0] * sa + w[:, 1] * ca
            y = TRACK / 2 + y; z = w[:, 2] + R + SPEC['bump']
            x = x + XF_AX
            if y.min() < WELL_Y + 0.01:
                fails.append('tyre into the well wall at lock %.2f: y %.3f' % (a, y.min()))
            d = np.hypot(x - XF_AX, np.maximum(z - R, 0))
            outside = (y > HW0 - 0.02) & (d > ARCH_R)
            if outside.any():
                fails.append('tyre outside the arch at lock %.2f' % a)
    if w[:, 1].max() + TRACK / 2 > HW0:
        fails.append('tyre beyond the body: %.3f' % (w[:, 1].max() + TRACK / 2))
    for k, lim in ((objs['lod1'].name, 5200), (objs['lod2'].name, 1500)):
        if out[k]['triangles'] > lim:
            fails.append('%s: %d triangles (%d)' % (k, out[k]['triangles'], lim))
    near = sum(out[k]['triangles'] for k in (objs['body'].name, objs['door'].name, objs['wheel'].name))
    if near > 20000:
        fails.append('near model %d triangles' % near)
    out['near_triangles'] = near
    out['fails'] = fails
    out['ok'] = not fails
    return out


# ---------------------------------------------------------------- studio renders
def studio():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = 16 if QUICK else 48; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = (800, 450) if QUICK else (1280, 720)
    sc.render.image_settings.file_format = 'JPEG'
    w = bpy.data.worlds.new('Sky'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    sky = nt.nodes.new('ShaderNodeTexSky')
    try:
        sky.sky_type = 'MULTIPLE_SCATTERING'
    except Exception:
        sky.sky_type = 'NISHITA'
    sky.sun_elevation = math.radians(35); sky.sun_rotation = math.radians(140)
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 0.22
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = -0.35
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(sky.outputs['Color'], bg.inputs['Color']); nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5; sun.data.angle = math.radians(1.5)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-40)); sc.collection.objects.link(sun)
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=80)
    me = bpy.data.meshes.new('ground'); bm.to_mesh(me); bm.free()
    g = bpy.data.objects.new('ground', me); sc.collection.objects.link(g)
    m = bpy.data.materials.new('Ground'); m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = srgb('#6d6e70') + (1,)
    g.data.materials.append(m)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    return cam


def shoot(cam, name, loc, target, lens=50):
    sc = bpy.context.scene
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(RENDERS, name + '.jpg')
    bpy.ops.render.render(write_still=True)


def renders(objs):
    os.makedirs(RENDERS, exist_ok=True)
    sc = bpy.context.scene
    cam = studio()
    objs['door'].location = HINGE
    objs['steer'].location = WHEEL_C
    ws = [objs['wheel']]
    for i, (x, s) in enumerate(((XF_AX, 1), (XR_AX, 1), (XF_AX, -1), (XR_AX, -1))):
        o = objs['wheel'] if i == 0 else objs['wheel'].copy()
        if i:
            sc.collection.objects.link(o); ws.append(o)
        o.location = (x, s * TRACK / 2, R); o.scale = (1, s, 1)
    for k in ('lod1', 'lod2'):
        objs[k].hide_render = True
    views = os.environ.get('BUS_VIEWS', 'front34,side').split(',')
    V = {'front34': ((15.5, -11.0, 3.6), (0.8, 0, 1.35), 35), 'side': ((0, -27.0, 1.7), (0, 0, 1.45), 45),
         'rear34': ((-15.0, 11.0, 3.6), (-0.8, 0, 1.35), 35), 'front': ((14, 0, 2.2), (6, 0, 2.3), 50),
         'inside': ((5.6, -0.9, 2.0), (-3.0, 0.3, 1.1), 22), 'wheel': ((4.6, -3.2, 0.9), (3.3, -1.0, 0.6), 40)}
    for n in views:
        if n == 'door':
            objs['door'].rotation_euler = (0, 0, -DOOR_OPEN)
            shoot(cam, 'bus_door', (7.5, 5.5, 2.4), (4.3, 1.0, 1.2), 35)
            objs['door'].rotation_euler = (0, 0, 0)
            continue
        if n == 'lods':
            for o in list(objs.values()) + ws:
                o.hide_render = True
            objs['lod1'].hide_render = False; objs['lod1'].location.y = 3.2
            objs['lod2'].hide_render = False; objs['lod2'].location.y = -3.2
            shoot(cam, 'bus_lods', (15.5, -14.0, 4.5), (0, 0, 1.3), 30)
            continue
        eye, tgt, lens = V[n]
        shoot(cam, 'bus_' + n, eye, tgt, lens)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    both = {}; out = {}
    for liv in ('e', 'w', 'a', 'b'):
        objs = both[liv] = build(liv)
        rep = checks(objs)
        log(json.dumps({k: v for k, v in rep.items() if isinstance(v, dict)}, indent=None))
        log(liv, 'near', rep['near_triangles'], 'FAILS' if rep['fails'] else 'ok', rep['fails'])
        rep['extras'] = {k: objs['body'][k] if not hasattr(objs['body'][k], 'to_list') else objs['body'][k].to_list() for k in objs['body'].keys()}
        out[PRE[liv]] = rep
    path = os.path.join(OUTDIR, 'bus.glb')
    export([o for v in both.values() for o in v.values()], path)
    json.dump(out, open(os.path.join(OUTDIR, 'bus_report.json'), 'w'), indent=1, ensure_ascii=False)
    log('wrote', path, '%.0f KB' % (os.path.getsize(path) / 1e3))
    if RENDERS:
        liv = os.environ.get('BUS_LIV', 'e')
        for k, v in both.items():
            for o in v.values():
                o.hide_render = k != liv
        game_materials()[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = srgb('#1d3f8e' if liv != 'w' else '#e6e7e6') + (1,)
        if liv == 'a':                                         # (the whole 18 m bus on a bend, by its middle models)
            for o in both['a'].values():
                o.hide_render = True
            for k in 'ab':
                both[k]['body'].hide_render = False
            cam = studio(); t = math.radians(-28); o = both['b']['body']; o.rotation_euler = (0, 0, t); o.location = Vector((JOINT_A, 0, 0)) - Vector((math.cos(t), math.sin(t), 0)) * JOINT_B
            os.makedirs(RENDERS, exist_ok=True)
            shoot(cam, 'bus_bend1', (13.0, -17.0, 5.5), (-3.5, 0, 1.2), 32); shoot(cam, 'bus_bend2', (-3.0, 20.0, 5.5), (-3.5, 0, 1.2), 32)
            return
        renders(both[liv])


if not os.environ.get('BUS_NOMAIN'):
    main()

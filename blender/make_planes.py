"""The planes, for the game: made here with blender/propkit.py, exported to city/assets/planes.glb (the airliners) and
city/assets/planes2.glb (the smaller ones). Original designs after the proportions of real types (a narrow-body twin,
a wide-body twin, a rear-engined regional jet, a business jet, a high-wing turboprop, a four-seat trainer), in made-up
liveries: Sunset Bay (white, a blue tail with an orange sun, a blue cheat line), Alderwind (white, green), Northcove
Cargo (white over grey, a red tail) and a private jet's grey and gold.

    python blender/make_planes.py [--set big|small] [--size 2048] [--renders DIR]

Each is modelled with its nose toward -y (the game's +z), its wheels standing on z = 0, x across (+x: the plane's
left), its origin under the main wheels' middle. The bodies are lofted from sections (a drooped nose, an upswept tail
cone), the wings, fins and tailplanes from airfoil sections (taper, thickness, sweep, dihedral, a crank, blended
winglets), the turbofans are lathed (a rounded intake lip, the fan, the fan and core nozzles); windows, doors and the
flight deck's panes lie on the skin.

  Jet          a narrow-body twin, 37.6 m, 35.8 m span; its front left door (x = +1.98, y = DOOR_Y, sill z = 2.1)
  Widebody     a wide-body twin, 63 m, 60 m span, four-wheel bogies
  Freighter    the narrow-body as a freighter: no windows, a main-deck cargo door
  RegionalJet  a rear-engined regional jet with a T-tail, 32 m, 25 m span
  BizJet       a business jet, rear engines, a T-tail, 20 m, 19 m span
  Turboprop    a high-wing twin turboprop with a T-tail, 27 m, 27 m span (its propellers: TurboProp, see PROPS)
  TurboProp    a six-bladed propeller, 3.9 m across, its disc in x-z, turning about y
  LightPlane   a four-seat high-wing trainer, 8.3 m, 11 m span, its cabin furnished (its propeller: LightProp)
  LightProp    a two-bladed propeller, 1.9 m across, with a spinner
"""
import bpy, bmesh, sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import propkit as K
from propkit import Build, RX, RY, RZ
from mathutils import Vector, Matrix

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'city', 'assets')
SIZE = int(A[A.index('--size') + 1]) if '--size' in A else 2048
SET = A[A.index('--set') + 1] if '--set' in A else 'big'
RENDERS = os.path.abspath(A[A.index('--renders') + 1]) if '--renders' in A else None

K.SPEC.update({
    'liv_white': ('#f1f2f2', 0.35, 0.0, 'paint'), 'liv_red': ('#c0352b', 0.35, 0.0, 'paint'),
    'win_dark': ('#1c2329', 0.08, 0.0, 'plain'), 'nacelle': ('#e4e6e8', 0.32, 0.0, 'paint'),
    'nacelle_blue': ('#1d4f8f', 0.35, 0.0, 'paint'), 'nacelle_green': ('#2e7d4f', 0.35, 0.0, 'paint'),
    'nacelle_grey': ('#5b6168', 0.4, 0.0, 'paint'), 'nacelle_char': ('#3a3d42', 0.4, 0.0, 'paint'),
    'fan_dark': ('#2a2d30', 0.45, 0.0, 'plain'), 'fan_blade': ('#8d9399', 0.35, 0.0, 'plain'),
    'gear_grey': ('#9aa0a6', 0.45, 0.0, 'paint'), 'gear_white': ('#d9dcdf', 0.45, 0.0, 'paint'),
    'cabin_grey': ('#4b4f53', 0.8, 0.0, 'plain'), 'seat_blue': ('#2a3f66', 0.9, 0.0, 'canvas'),
    'panel_black': ('#151617', 0.7, 0.0, 'plain'), 'gauge_white': ('#dfe3e6', 0.3, 0.0, 'plain'),
    'prop_black': ('#1b1c1d', 0.5, 0.0, 'paint'), 'glass_canopy': ('#4f6672', 0.05, 0.0, 'plain'),
    'seam': ('#3a3f44', 0.6, 0.0, 'plain'), 'nav_green': ('#1f9d4a', 0.2, 0.0, 'plain'),
    'lamp': ('#f4f1e6', 0.1, 0.0, 'plain'), 'title_blue': ('#1d4f8f', 0.3, 0.0, 'plain'),
    'title_green': ('#2e7d4f', 0.3, 0.0, 'plain'), 'title_red': ('#b8312a', 0.3, 0.0, 'plain'),
    'title_grey': ('#3a3d42', 0.3, 0.0, 'plain'), 'lip': ('#d5d8db', 0.25, 0.0, 'plain'),
    'reg_black': ('#1a1c1e', 0.4, 0.0, 'plain'), 'hot': ('#5a5550', 0.6, 0.0, 'plain'),
    'rubber': ('#1d1e20', 0.85, 0.0, 'plain'), 'hub': ('#b9bec3', 0.4, 0.0, 'plain'), 'tyre_groove': ('#08090a', 0.9, 0.0, 'plain'),
    'tip_yellow': ('#e8c22a', 0.4, 0.0, 'paint'), 'spinner_white': ('#eceef0', 0.3, 0.0, 'paint'),
})

BLUE, ORANGE, GREEN, LIME, RED, GREY, CHAR, GOLD = ('#1d4f8f', '#f08a24', '#2e7d4f', '#9cc63b', '#b8312a', '#5b6168',
                                                    '#3a3d42', '#c49a45')


# ---------------------------------------------------------------- materials
def skin(key, hexc, rough, zc=0.0, second='ang', p1=1.6, p2=1.5, bands=(), discs=(), ylim=None, rad=1.8, wlines=()):
    """Aircraft paint over riveted skin panels: faint joint lines across y every p1 and along the other way every p2
    (by the angle round the body's axis at height zc, or by x for a wing, or by z for a fin), rows of rivets between,
    a little grime streaked along the airflow. bands: (z0, z1, y0, y1, '#rrggbb') stripes of livery; discs: (y, z, r,
    '#rrggbb') round marks seen from the side (a fin's emblem); wlines: (a, b, x0, x1) a wing's control surfaces' and
    slats' seams, y = a + b |x| for x0 < |x| < x1."""
    m = bpy.data.materials.new('kit_' + key); m.use_nodes = True
    S = K.N(m); base = K.srgb(hexc) + (1.0,)
    xyz = S.n('ShaderNodeSeparateXYZ'); S.link(S.co, xyz.inputs[0]); X, Y, Z = xyz.outputs[0], xyz.outputs[1], xyz.outputs[2]
    AX = S.math('ABSOLUTE', X)

    def joint(v, period, w):
        f = S.math('FRACT', S.math('DIVIDE', v, period))
        d = S.math('MULTIPLY', S.math('MINIMUM', f, S.math('SUBTRACT', 1.0, f)), period)
        return S.math('SUBTRACT', 1.0, S.ramp(d, w * 0.35, w))

    def inside(v, a, b, e=0.01):
        return S.math('MULTIPLY', S.ramp(v, a - e, a + e), S.math('SUBTRACT', 1.0, S.ramp(v, b - e, b + e)))

    col = base
    for z0, z1, y0, y1, hx in bands:
        f = S.math('MULTIPLY', inside(Z, z0, z1), inside(Y, y0, y1, 0.05))
        col = S.mix(f, col, K.srgb(hx) + (1.0,))
    for yc, zc_, r, hx in discs:
        d = S.math('SQRT', S.math('ADD', S.math('POWER', S.math('SUBTRACT', Y, yc), 2.0), S.math('POWER', S.math('SUBTRACT', Z, zc_), 2.0)))
        col = S.mix(S.math('SUBTRACT', 1.0, S.ramp(d, r - 0.012, r + 0.012)), col, K.srgb(hx) + (1.0,))
    if second == 'ang':
        v2 = S.math('MULTIPLY', S.math('ARCTAN2', S.math('SUBTRACT', Z, zc), AX), rad)
    else:
        v2 = X if second == 'x' else Z
    j = S.math('MAXIMUM', joint(Y, p1, 0.022), joint(v2, p2, 0.02))
    rv = S.math('MULTIPLY', joint(Y, p1 / 3.0, 0.012), 0.35)
    if ylim:
        ins = inside(Y, ylim[0], ylim[1], 0.05)
        j = S.math('MULTIPLY', j, ins); rv = S.math('MULTIPLY', rv, ins)
    jj = S.math('MAXIMUM', j, rv)
    for a, bb, x0, x1 in wlines:                               # (the seams of flaps, ailerons, spoilers, slats: darker)
        yl = S.math('ADD', a, S.math('MULTIPLY', AX, bb))
        d = S.math('ABSOLUTE', S.math('SUBTRACT', Y, yl))
        ln = S.math('MULTIPLY', S.math('SUBTRACT', 1.0, S.ramp(d, 0.012, 0.03)), inside(AX, x0, x1, 0.02))
        jj = S.math('MAXIMUM', jj, S.math('MULTIPLY', ln, 1.6))
    grime = S.noise(1.0, 3.0, vec=S.scale_vec((5.0, 0.35, 5.0)))
    col = S.mix(S.math('MULTIPLY', S.ramp(grime, 0.45, 0.75), 0.1), col, (0.35, 0.34, 0.32, 1))
    col = S.mix(S.math('MINIMUM', S.math('MULTIPLY', jj, 0.17), 0.6), col, (0.16, 0.17, 0.18, 1))
    cav = S.ramp(S.ao(0.06), 0.5, 1.0)
    col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, cav), 0.4), col, (0.05, 0.045, 0.04, 1))
    S.set('Base Color', col); S.set('Roughness', S.math('ADD', rough, S.math('MULTIPLY', jj, 0.2))); S.set('Metallic', 0.0)
    S.bump(S.math('SUBTRACT', 1.0, S.math('MINIMUM', jj, 1.0)), 0.35, 0.003)
    m['kit'] = dict(metal=0.0)
    K.MATS[key] = m


# ---------------------------------------------------------------- lofting
def loft(b, rings, key, cap0=True, cap1=True, smooth=True):
    """Skin a list of rings (each a closed list of points, all the same count; a one-point ring closes an end)."""
    bm = b.bm
    before = set(bm.faces)
    V = [[bm.verts.new(p) for p in r] for r in rings]
    for P, Q in zip(V[:-1], V[1:]):
        if len(P) == 1 and len(Q) == 1:
            continue
        if len(P) == 1:
            for i in range(len(Q)):
                bm.faces.new((P[0], Q[i], Q[(i + 1) % len(Q)]))
        elif len(Q) == 1:
            for i in range(len(P)):
                bm.faces.new((P[i], P[(i + 1) % len(P)], Q[0]))
        else:
            n = len(P)
            for i in range(n):
                bm.faces.new((P[i], P[(i + 1) % n], Q[(i + 1) % n], Q[i]))
    if cap0 and len(V[0]) > 2:
        bm.faces.new(V[0])
    if cap1 and len(V[-1]) > 2:
        bm.faces.new(V[-1][::-1])
    faces = [f for f in bm.faces if f not in before]
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    b._set(faces, key, smooth)
    return faces


def ell(u, b=2.0):
    """A quarter of a super-ellipse: 0 at u = 0 rising to 1 at u = 1, flat there; b = 2 a round end, nearer 1 a more
    tapered (pointed) one."""
    u = min(max(u, 0.0), 1.0)
    return max(0.0, 1.0 - (1.0 - u) ** 2) ** (1.0 / b)


def spow(v, p):
    return math.copysign(abs(v) ** p, v)


class Body:
    """A fuselage along y from its nose at y0: R half its width, hh half its height round zc. The nose: the width
    rounds in over Lw, the top over Lt (longer: the windscreen's slope), the bottom over Lb; its tip at zc + tip * hh.
    The tail cone over the last Lc: the belly sweeps up to the tail's end (centred at zc + ttip * hh, rapu round). ex:
    the sections' squareness (2 an ellipse)."""
    def __init__(s, y0, L, R, hh, zc, Lw, Lb, Lt, tip, Lc, ttip, rapu, n=40, ex=2.0, tpow=1.8, bpow=1.25, nb=(2.0, 2.0, 2.0)):
        s.__dict__.update(y0=y0, L=L, R=R, hh=hh, zc=zc, Lw=Lw, Lb=Lb, Lt=Lt, tip=tip, Lc=Lc, ttip=ttip, rapu=rapu, n=n,
                          ex=ex, tpow=tpow, bpow=bpow, nb=nb)

    def sec(s, y):
        d = y - s.y0
        ztop, zbot = s.zc + s.hh, s.zc - s.hh
        w, zt, zb = s.R, ztop, zbot
        if d < max(s.Lw, s.Lb, s.Lt):
            tz = s.zc + s.tip * s.hh
            bw, bt, bb = s.nb
            w = s.R * ell(d / s.Lw, bw); zt = tz + (ztop - tz) * ell(d / s.Lt, bt); zb = tz - (tz - zbot) * ell(d / s.Lb, bb)
        c0 = s.L - s.Lc
        if d > c0:
            u = min((d - c0) / s.Lc, 1.0); te = s.zc + s.ttip * s.hh
            zt = zt - (zt - (te + s.rapu)) * u ** s.tpow
            zb = zb + ((te - s.rapu) - zb) * u ** s.bpow
            w = w - (w - s.rapu) * u ** 1.4
        return w, zt, zb

    def pt(s, y, phi, off=0.0):
        """The skin's point at y, the angle phi round the section (0: the +x side, 90: the top), off outward."""
        w, zt, zb = s.sec(y)
        zm, hl = (zt + zb) / 2, (zt - zb) / 2
        p = 2.0 / s.ex
        return (spow(math.cos(phi), p) * (w + off), y, zm + spow(math.sin(phi), p) * (hl + off))

    def phi_at(s, y, z):
        w, zt, zb = s.sec(y)
        zm, hl = (zt + zb) / 2, max((zt - zb) / 2, 1e-4)
        v = max(-1.0, min(1.0, (z - zm) / hl))
        return math.asin(spow(v, s.ex / 2.0))

    def x_at(s, y, z, side, off=0.0):
        return side * s.pt(y, s.phi_at(y, z), off)[0]

    def build(s, b, key, stations=None):
        if stations is None:
            Ln = max(s.Lw, s.Lb, s.Lt)
            st = [Ln * (k / 22) ** 1.7 for k in range(1, 23)]
            c0 = s.L - s.Lc
            st += [Ln + (c0 - Ln) * k / 8 for k in range(1, 9)]
            st += [c0 + s.Lc * k / 16 for k in range(1, 17)]
            stations = st
        rings = [[(0.0, s.y0, s.zc + s.tip * s.hh)]]
        for d in stations:
            y = s.y0 + d
            rings.append([s.pt(y, 2 * math.pi * k / s.n) for k in range(s.n)])
        loft(b, rings, key)


def decal(b, body, side, yc, zc, w, h, key, p=4.0, off=0.012, n=16):
    """A flat mark lying on the body's skin round (yc, zc): w along y, h up, rounded (p: 2 an ellipse, more squarer)."""
    rim = []
    for k in range(n):
        a = 2 * math.pi * k / n
        y = yc + w / 2 * spow(math.cos(a), 2 / p)
        z = zc + h / 2 * spow(math.sin(a), 2 / p)
        x, _, zz = body.pt(y, body.phi_at(y, z), off)
        rim.append((side * x, y, zz))
    cx, _, cz = body.pt(yc, body.phi_at(yc, zc), off)
    outward(body, loft(b, [[(side * cx, yc, cz)], rim], key, cap0=False, cap1=False, smooth=False))


def pane(b, body, side, corners, key, off=0.02, n=6):
    """A quad lying on the skin, its corners (y, angle in degrees round the section), cut n by n to follow it."""
    (y0, a0), (y1, a1), (y2, a2), (y3, a3) = corners
    bm = b.bm; before = set(bm.faces)
    G = []
    for i in range(n + 1):
        u = i / n; row = []
        for j in range(n + 1):
            v = j / n
            y = (1 - u) * ((1 - v) * y0 + v * y3) + u * ((1 - v) * y1 + v * y2)
            a = (1 - u) * ((1 - v) * a0 + v * a3) + u * ((1 - v) * a1 + v * a2)
            x, _, z = body.pt(y, math.radians(a), off)
            row.append(bm.verts.new((side * x, y, z)))
        G.append(row)
    for i in range(n):
        for j in range(n):
            bm.faces.new((G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]))
    faces = [f for f in bm.faces if f not in before]
    outward(body, faces)
    b._set(faces, key, smooth=False)


def outward(body, faces):
    """Turn the faces lying on the body's skin outward."""
    for f in faces:
        f.normal_update()
        c = f.calc_center_median()
        w, zt, zb = body.sec(c.y)
        if f.normal.x * c.x + f.normal.z * (c.z - (zt + zb) / 2) < 0:
            f.normal_flip()


def outline(b, body, side, y, z, w, h, key='seam', rad=0.016, corner=0.16):
    """A door's outline, a rounded rectangle w (along y) by h (in z) round (y, z), lying on the skin."""
    pts = []
    for cy, cz, a0 in ((y + w / 2 - corner, z + h / 2 - corner, 0), (y - w / 2 + corner, z + h / 2 - corner, 90),
                       (y - w / 2 + corner, z - h / 2 + corner, 180), (y + w / 2 - corner, z - h / 2 + corner, 270)):
        for k in range(4):
            a = math.radians(a0 + k * 30)
            yy, zz = cy + corner * math.cos(a), cz + corner * math.sin(a)
            x, _, z2 = body.pt(yy, body.phi_at(yy, zz), 0.008)
            pts.append((side * x, yy, z2))
    b.tube(pts, rad, key, segs=4, closed=True, caps=False)


def text(b, txt, s, yc, zt, size, key, xfun):
    """Lettering on a side (s: +1 the +x side), centred at (yc, zt), size high, read nose-first on either side;
    xfun(y, z): where the skin is."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)
    t = bmesh.new(); t.from_mesh(me)
    bmesh.ops.triangulate(t, faces=t.faces[:])                    # (cut long faces, so they follow a curved skin)
    for _ in range(3):
        long = [e for e in t.edges if e.calc_length() > 0.12]
        if long:
            bmesh.ops.subdivide_edges(t, edges=long, cuts=1, use_grid_fill=False)
            bmesh.ops.triangulate(t, faces=[f for f in t.faces if len(f.verts) > 3])
    for v in t.verts:
        u, w = v.co.x, v.co.y
        y, z = yc + s * u, zt + w                        # (read left to right from either side)
        v.co = (xfun(y, z), y, z)
    t.to_mesh(me); t.free()
    n0 = len(b.bm.faces); b.bm.from_mesh(me); b.bm.faces.ensure_lookup_table()
    mi = b._mi(key)
    for f in b.bm.faces[n0:]:
        f.material_index = mi; f.smooth = False
    bpy.data.meshes.remove(me)


# ---------------------------------------------------------------- wings, fins
def foil(n=9, m=0.02):
    """A closed airfoil (chord 0..1, thickness per unit of thickness ratio): [(x, camber, half-thickness), ...] from the
    trailing edge over the top to the leading edge and back under."""
    xs = [0.5 * (1 - math.cos(math.pi * k / n)) for k in range(n + 1)]
    yt = lambda x: 5 * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4)
    yc = lambda x: m * 4 * x * (1 - x)
    up = [(x, yc(x), yt(x)) for x in reversed(xs)]
    lo = [(x, yc(x), -yt(x)) for x in xs[1:-1]]
    return up + lo


def surface(b, secs, key, m=0.02, nf=9, cap0=True, cap1=True):
    """A lifting surface lofted through sections (P: the leading edge's point, c: the chord (along +y), t: the thickness
    ratio, nv: the thickness's direction (the upper side's))."""
    F = foil(nf, m)
    rings = []
    for P, c, t, nv in secs:
        rings.append([(P[0] + c * (cy * nv[0] + t * h * nv[0]), P[1] + c * x, P[2] + c * (cy * nv[2] + t * h * nv[2]))
                      for x, cy, h in F])
    loft(b, rings, key, cap0, cap1)


class Wing:
    """A wing's plan (for the +x side): stations (x, y of the leading edge, chord, thickness ratio), dihedral (deg) from
    z0 at x = 0; an optional blended winglet (radius, height, its chord at the top, how far its leading edge sweeps
    back) or a raked tip."""
    def __init__(s, st, z0, dih, winglet=None, m=0.02):
        s.st, s.z0, s.dih, s.winglet, s.m = st, z0, dih, winglet, m

    def z(s, x):
        return s.z0 + abs(x) * math.tan(math.radians(s.dih))

    def at(s, x):
        x = abs(x)
        for (x0, y0, c0, t0), (x1, y1, c1, t1) in zip(s.st, s.st[1:]):
            if x0 <= x <= x1:
                f = (x - x0) / max(x1 - x0, 1e-6)
                return y0 + (y1 - y0) * f, c0 + (c1 - c0) * f, t0 + (t1 - t0) * f
        x0, y0, c0, t0 = s.st[-1]
        return y0, c0, t0

    def tip(s):
        """The outermost point (x, y, z) of the wing's tip: where its light goes."""
        x, y, c, t = s.st[-1]
        if s.winglet:
            r, h, ct, sw = s.winglet
            return (x + r, y + sw + ct * 0.4, s.z(x) + r + h)
        return (x, y + c * 0.3, s.z(x))

    def build(s, b, key, side):
        secs = []
        for x, y, c, t in s.st:
            secs.append(((side * x, y, s.z(x)), c, t, (0, 0, 1)))
        if s.winglet:
            r, h, ct, sw = s.winglet
            x, y, c, t = s.st[-1]; z = s.z(x)
            for k in range(1, 7):
                a = math.radians(k * 15)
                f = k / 6
                cc = c + (c * 0.85 - c) * f
                secs.append(((side * (x + r * math.sin(a)), y + sw * 0.15 * f, z + r * (1 - math.cos(a))), cc, t,
                             (-side * math.sin(a), 0, math.cos(a))))
            c1 = c * 0.85
            for k in range(1, 4):
                f = k / 3
                secs.append(((side * (x + r), y + sw * 0.15 + sw * 0.85 * f, z + r + h * f), c1 + (ct - c1) * f, t,
                             (-side, 0, 0)))
        surface(b, secs, key, m=s.m)


def fin(b, st, key, x=0.0):
    """A fin: stations (z, y of the leading edge, chord, thickness ratio), from its root up."""
    surface(b, [((x, y, z), c, t, (1, 0, 0)) for z, y, c, t in st], key, m=0.0)


def tailplane(b, st, z0, dih, key, side):
    surface(b, [((side * x, y, z0 + x * math.tan(math.radians(dih))), c, t, (0, 0, 1)) for x, y, c, t in st], key, m=0.0)


# ---------------------------------------------------------------- engines, gear
def turbofan(b, x, yf, z, R, L, key='nacelle', blades=18):
    """A turbofan pod from its intake's lip at yf, back along +y: the lip, the fan cowl, the fan nozzle; the fan and its
    spinner inside; the core's cowl and the plug out of the back."""
    at = (x, yf, z)
    lip = [(R * 0.78, 0.5), (R * 0.8, 0.18), (R * 0.84, 0.05), (R * 0.9, 0.0), (R * 0.96, 0.04), (R * 0.99, 0.14)]
    b.lathe(lip, 'lip', segs=32, at=at, rot=RX(-90))
    cowl = [(R * 0.99, 0.14), (R, 0.4), (R * 0.995, L * 0.42), (R * 0.96, L * 0.62), (R * 0.86, L * 0.82), (R * 0.8, L * 0.86)]
    b.lathe(cowl, key, segs=32, at=at, rot=RX(-90))
    b.lathe([(R * 0.8, L * 0.86), (R * 0.74, L * 0.8)], 'fan_dark', segs=32, at=at, rot=RX(-90))   # (the nozzle's lip in)
    b.cyl(R * 0.78, R * 0.78, 0.03, 'fan_dark', at=(x, yf + 0.5 + 0.03, z), segs=32, rot=RX(90))    # (the fan's case)
    for k in range(blades):
        b.box((R * 0.1, 0.03, R * 0.7), 'fan_blade', at=(x, yf + 0.52, z), rot=RY(k * 360 / blades + 5) @ RZ(22))
    b.lathe([(0.0, 0.0), (R * 0.12, R * 0.12), (R * 0.22, R * 0.32), (R * 0.25, R * 0.42)], 'spinner_white', segs=16,
            at=(x, yf + 0.55 - R * 0.42, z), rot=RX(-90))
    core = [(R * 0.62, -0.1), (R * 0.6, 0.2), (R * 0.5, L * 0.26), (R * 0.46, L * 0.3)]
    b.lathe(core, 'gear_grey', segs=24, at=(x, yf + L * 0.86, z), rot=RX(-90))
    b.lathe([(R * 0.46, L * 0.3), (R * 0.43, L * 0.3 + 0.02)], 'hot', segs=24, at=(x, yf + L * 0.86, z), rot=RX(-90))
    b.lathe([(R * 0.3, -0.2), (R * 0.32, L * 0.25), (R * 0.15, L * 0.42), (0.0, L * 0.47)], 'hot', segs=16,
            at=(x, yf + L * 0.86, z), rot=RX(-90))
    for k in range(2):                                                  # (the fan cowl's and the reverser's seams)
        d = (0.42, 0.62)[k] * L
        r = (R * 0.998, R * 0.962)[k] + 0.006
        b.cyl(r, r, 0.02, 'seam', at=(x, yf + d, z), segs=32, rot=RX(-90), caps=False)


def pylon(b, x, poly, t, key):
    """A pylon: its side's outline [(y, z), ...], t thick, at x."""
    b.prism(poly, t, key, axis='x', at=(x, 0, 0), bevel=min(0.05, t * 0.3))


def wheel(b, x, y, r, w, key='rubber'):
    b.cyl(r, r, w, key, at=(x - w / 2, y, r), segs=20, rot=RY(90), bevel=r * 0.25)
    for sx in (-1, 1):
        b.cyl(r * 0.55, r * 0.5, 0.02, 'hub', at=(x + sx * (w / 2), y, r), segs=12, rot=RY(90 * sx))


def leg(b, x, y, top, r_wheel, w, track, axles=(0.0,), key='gear_grey', wl=None):
    """A landing gear's leg standing at (x, y) up to top: an oleo (the shiny inner tube below), wheels on each axle (y
    offsets), track apart in pairs, a bogie beam when more than one axle. With wl, the wheels are not made: their
    (x, y, z, r, w) go in wl (they are the game's own PlaneWheel instances, turning)."""
    zr = r_wheel
    b.cyl(w * 0.18 + 0.05, w * 0.18 + 0.05, top - zr - 0.35, key, at=(x, y, zr + 0.35), segs=10)
    b.cyl(w * 0.12 + 0.03, w * 0.12 + 0.03, 0.45, 'hub', at=(x, y, zr), segs=10)
    if len(axles) > 1:
        b.box((0.22, abs(axles[-1] - axles[0]) + 0.3, 0.2), key, at=(x, y + (axles[0] + axles[-1]) / 2, zr - 0.1))
    for a in axles:
        b.cyl(0.07, 0.07, track + w, key, at=(x - (track + w) / 2, y + a, zr), segs=8, rot=RY(90))
        for dx in ((-track / 2, track / 2) if track > 0 else (0.0,)):
            if wl is None:
                wheel(b, x + dx, y + a, r_wheel, w)
            else:
                wl.append((x + dx, y + a, r_wheel, r_wheel, w))
    b.tube([(x, y + 0.05, zr + 0.6), (x, y + 0.55, zr + 0.95), (x, y + 0.05, zr + 1.3)], 0.035, key, segs=5)   # (the torque link)


# ---------------------------------------------------------------- the retracting gear
# Each leg is its own object (NAME + NoseGear / MainGearL / MainGearR), its hinge at its origin; its wheels are the
# shared PlaneWheel (r 0.5, 0.36 wide, its axle along x). The airframe's extra 'gear' (JSON, game axes) lists each unit:
# [name, hinge x, y, z, fold axis x, y, z, fold angle (rad), [[wheel x, y, z from the hinge, r, w], ...]]
UNITS = []          # (the units' objects: exported with the set)
WR_P, WW_P = 0.5, 0.36


def unit(name, hinge, axis, ang, make, out):
    """A gear unit: make(b, wl) builds it in the airframe's own place; moved so its hinge is the origin."""
    b = Build(name)
    wl = []
    make(b, wl)
    ob = b.done()
    h = Vector(hinge)
    ob.data.transform(Matrix.Translation(-h))
    ob['gearunit'] = 1
    UNITS.append(ob)
    g = lambda v: (v[0], v[2], -v[1])                                  # (Blender to the game's axes)
    W = [[round(c, 4) for c in g((x - h.x, y - h.y, z - h.z))] + [round(r, 4), round(w, 4)] for x, y, z, r, w in wl]
    out.append([name] + [round(c, 4) for c in g(hinge)] + [round(c, 4) for c in g(axis)] + [round(ang, 4), W])


def plane_wheel():
    """The airliners' wheel: a tyre with its shoulders rounded, two grooves, the hubs both sides."""
    b = Build('PlaneWheel')
    r, w = WR_P, WW_P
    b.cyl(r, r, w, 'rubber', at=(-w / 2, 0, 0), segs=20, rot=RY(90), bevel=r * 0.25)
    for dx in (-0.06, 0.06):
        b.cyl(r + 0.002, r + 0.002, 0.012, 'tyre_groove', at=(dx - 0.006, 0, 0), segs=20, rot=RY(90), caps=False)
    for sx in (-1, 1):
        b.cyl(r * 0.58, r * 0.52, 0.02, 'hub', at=(sx * (w / 2), 0, 0), segs=12, rot=RY(90 * sx))
        for k in range(6):
            a = k * math.pi / 3
            b.cyl(0.025, 0.025, 0.012, 'gear_grey', at=(sx * (w / 2 + 0.018), r * 0.33 * math.cos(a), r * 0.33 * math.sin(a)),
                  segs=6, rot=RY(90 * sx))
    ob = b.done()
    ob['gearunit'] = 1
    return ob


def light(b, key, at, r=0.07):
    b.ball(r, key, at, sub=1, scale=(1, 1.6, 0.8))


# ---------------------------------------------------------------- the airliners
def airliner(name, P):
    """A jet airliner by its spec P (see JET and the others)."""
    b = Build(name)
    B = P['body']; zc = B.zc
    s = P['skin']
    skin('skin_' + name, '#f1f2f2', 0.33, zc=zc, rad=B.R, ylim=(B.y0 + 1.0, B.y0 + B.L - 0.6), p1=P.get('p1', 1.6),
         bands=s['bands'])
    skin('wing_' + name, '#d7dadd', 0.38, second='x', p1=0.9, p2=1.4, wlines=P['wlines'])
    skin('fin_' + name, s['fin'], 0.33, second='z', p1=1.2, p2=1.0, discs=s.get('discs', ()), bands=s.get('fin_bands', ()))
    skin('tp_' + name, '#d7dadd', 0.38, second='x', p1=0.8, p2=1.2)
    B.build(b, 'skin_' + name)
    # the belly fairing round the wing box
    fy, fl, fw, fh = P['fairing']
    b.ball(1.0, 'skin_' + name, at=(0, fy, zc - B.hh * 0.62), sub=3, scale=(fw, fl, fh))
    # windows, doors, the flight deck
    for side in (-1, 1):
        if P.get('windows'):
            y0, dy, cnt, wz, ww, wh, skip = P['windows']
            for k in range(cnt):
                y = y0 + k * dy
                if any(abs(y - q) < dy * 0.75 for q in skip):
                    continue
                decal(b, B, side, y, wz, ww, wh, 'win_dark', p=P.get('wp', 3.0))
        for y, z, w, h in P['doors']:
            outline(b, B, side, y, z, w, h)
            if P.get('windows'):
                decal(b, B, side, y, z + h * 0.22, 0.2, 0.28, 'win_dark', p=3.0)
        for y, z, w, h, sd in P.get('cargo', ()):
            if sd == side:
                outline(b, B, side, y, z, w, h, corner=0.12)
        for c in P['deck']:
            pane(b, B, side, c, 'win_dark')
        if P.get('title'):
            txt, ty, tz, tsz, tkey = P['title']
            text(b, txt, side, ty, tz, tsz, tkey, lambda y, z, sd=side: B.x_at(y, z, sd, 0.016))
        rg, ry, rz, rs = P['reg']
        text(b, rg, side, ry, rz, rs, 'reg_black', lambda y, z, sd=side: B.x_at(y, z, sd, 0.016))
    for c in P.get('deck_front', ()):
        pane(b, B, 1, c, 'win_dark')
        pane(b, B, -1, c, 'win_dark')
    # the wings, their lights; the flap tracks' fairings
    W = P['wing']
    for side in (-1, 1):
        W.build(b, 'wing_' + name, side)
        tx, ty, tz = W.tip()
        light(b, 'liv_red' if side > 0 else 'nav_green', (side * (tx + 0.02), ty - 0.1, tz - (0.0 if W.winglet else 0.0)), 0.06)
        for xr in P.get('canoes', ()):
            y, c, t = W.at(xr)
            b.ball(1.0, 'wing_' + name, at=(side * xr, y + c * 0.82, W.z(xr) - c * t * 0.35), sub=2,
                   scale=(0.16, c * 0.38, 0.2))
    # the engines
    for side in (-1, 1):
        for E in P['engines']:
            ex, yf, ez, R, L = E['at']
            turbofan(b, side * ex, yf, ez, R, L, key=E.get('key', 'nacelle'))
            pylon(b, side * ex, E['pylon'], E.get('pt', 0.36), E.get('pkey', 'gear_white'))
    # the fin, its fillet, the tailplanes
    fin(b, P['fin'], 'fin_' + name)
    if P.get('fillet'):
        b.prism(P['fillet'], 0.12, 'fin_' + name, axis='x')
    for side in (-1, 1):
        st, z0, dih = P['tp']
        tailplane(b, st, z0, dih, 'tp_' + name, side)
    # the lights, the antennas
    for y, z in P['beacons']:
        light(b, 'liv_red', (0, y, z), 0.09)
    ty = B.y0 + B.L
    light(b, 'lamp', (0, ty - 0.05, B.zc + B.ttip * B.hh), 0.06)
    b.lathe([(B.rapu * 0.85, 0.0), (B.rapu * 0.7, 0.12)], 'hot', segs=16, at=(0, ty - 0.1, B.zc + B.ttip * B.hh), rot=RX(-90))
    for y in P['antennas']:
        z = B.sec(y)[1]
        b.prism([(y - 0.2, z - 0.05), (y + 0.15, z - 0.05), (y + 0.2, z + 0.3), (y + 0.05, z + 0.3)], 0.03, 'liv_white', axis='x')
    # the gear: its own units (the nose leg folds forward, the main legs inboard), see unit()
    G = []
    ny, nz, nr, nw, ntr = P['nose_gear']

    def nose(g, wl):
        leg(g, 0, ny, nz, nr, nw, ntr, wl=wl)
        for sx in (-1, 1):                                             # (its doors, open)
            g.box((0.04, nr * 3.6, nr * 1.7), 'skin_' + name, at=(sx * (nr * 0.85 + 0.05), ny - nr, nz - nr * 1.75))
        light(g, 'lamp', (0, ny - 0.2, nz - 0.5), 0.07)
    unit(name + 'NoseGear', (0.0, ny, nz), (1, 0, 0), -math.pi / 2, nose, G)
    mx, mz, mr, mw, mtr, ax = P['main_gear']
    for side in (-1, 1):
        def main(g, wl, side=side):
            leg(g, side * mx, 0.0, mz, mr, mw, mtr, axles=ax, wl=wl)
            g.tube([(side * mx, 0.0, mr + 1.0), (side * (mx - 1.2), 0.5, mz)], 0.06, 'gear_grey', segs=6)
            g.box((0.05, 1.6, mz - mr - 0.4), 'wing_' + name, at=(side * (mx + mtr / 2 + mw * 0.6 + 0.05), 0.0, mr + 0.5))
        unit(name + ('MainGearL' if side > 0 else 'MainGearR'), (side * mx, 0.0, mz), (0, 1, 0), side * math.pi / 2, main, G)
    ob = b.done()
    ob['gear'] = json.dumps(G)
    return ob


def jet_spec(name='Jet'):
    zc, R, hh, y0, L = 3.15, 1.98, 2.06, -19.0, 37.6
    B = Body(y0, L, R, hh, zc, Lw=4.6, Lb=3.6, Lt=6.4, tip=-0.22, Lc=12.0, ttip=0.5, rapu=0.26, nb=(1.55, 1.3, 1.5))
    W = Wing([(0.5, -4.7, 7.3, 0.15), (6.2, -1.75, 4.45, 0.125), (16.9, 3.75, 1.55, 0.105)], zc - 1.35, 5.0,
             winglet=(0.45, 2.0, 0.7, 1.3))
    tp_z = B.sec(14.6)
    tz = (tp_z[1] + tp_z[2]) / 2
    return dict(body=B, wing=W, fairing=(-0.6, 8.6, 1.75, 0.95),
                skin=dict(bands=[(zc - 0.5, zc - 0.18, y0 + 6.2, y0 + 34.0, BLUE), (zc - 0.62, zc - 0.54, y0 + 6.6, y0 + 33.0, ORANGE),
                                 (-1.0, zc - 1.3, y0 + 1.5, y0 + 36.0, '#c3c7cb')],
                          fin='#1d4f8f', discs=[(15.4, zc + 5.6, 1.15, ORANGE)],
                          fin_bands=[(zc + 3.95 - k * 0.42, zc + 4.15 - k * 0.42, 13.5 + k * 0.3, 17.6, ORANGE) for k in range(3)]),
                windows=(-12.6, 0.635, 42, zc + 0.32, 0.23, 0.33, (-13.6, 0.6, 14.4)), wp=3.0,
                doors=[(-13.6, zc - 0.1, 0.82, 1.85), (14.4, zc - 0.1, 0.76, 1.85), (0.0, zc + 0.05, 0.5, 1.0)],
                cargo=[(-8.8, zc - 1.15, 1.25, 1.0, -1), (7.0, zc - 1.15, 1.25, 1.0, -1)],
                deck=deck(B, 1.0),
                title=('SUNSET BAY', -5.5, zc + 0.98, 0.6, 'title_blue'), reg=('Q-SBAY', 11.6, zc + 0.98, 0.34),
                wlines=[(0.8, 0.39, 1.9, 6.2), (2.0, 0.51, 6.2, 16.9), (-4.25, 0.515, 2.2, 16.6), (1.35, 0.51, 6.2, 12.8),
                        (-0.6, 0.0, 1.9, 6.1)],
                canoes=(4.2, 8.6, 12.4),
                engines=[dict(at=(5.75, -6.55, zc - 1.62, 0.98, 4.4),
                              pylon=[(-5.0, zc - 0.75), (-1.2, zc - 0.85), (1.2, zc - 0.95), (-0.2, zc - 0.7), (-4.4, zc - 0.62)])],
                fin=[(zc + hh - 0.4, 10.9, 6.9, 0.11), (zc + hh + 2.0, 12.8, 5.2, 0.105), (zc + hh + 6.0, 15.9, 2.4, 0.1)],
                fillet=[(9.2, zc + hh - 0.15), (11.4, zc + hh - 0.15), (11.6, zc + hh + 0.9)],
                tp=([(0.3, 13.2, 3.9, 0.1), (6.2, 16.7, 1.4, 0.09)], tz, 6.0),
                beacons=[(1.8, zc + hh + 0.02), (3.0, zc - hh - 0.05)], antennas=(-8.0, 5.0),
                nose_gear=(-12.6, zc - hh + 0.35, 0.37, 0.2, 0.42), main_gear=(3.8, zc - 1.3, 0.57, 0.32, 0.86, (0.0,)),
                p1=1.6)


def widebody_spec():
    zc, R, hh, y0, L = 4.55, 2.9, 3.0, -33.0, 63.0
    B = Body(y0, L, R, hh, zc, Lw=6.7, Lb=5.3, Lt=9.4, tip=-0.22, Lc=19.0, ttip=0.48, rapu=0.4, n=48, nb=(1.55, 1.3, 1.5))
    W = Wing([(0.8, -9.6, 12.0, 0.15), (10.5, -3.4, 7.1, 0.12), (28.6, 8.7, 2.6, 0.1), (30.2, 11.6, 0.9, 0.09)],
             zc - 1.95, 6.0, winglet=None)
    tp = B.sec(25.0)
    return dict(body=B, wing=W, fairing=(-1.8, 14.5, 2.6, 1.35),
                skin=dict(bands=[(zc - 0.7, zc - 0.25, y0 + 9.0, y0 + 56.0, BLUE), (zc - 0.85, zc - 0.76, y0 + 9.6, y0 + 55.0, ORANGE),
                                 (-1.0, zc - 1.9, y0 + 2.5, y0 + 60.0, '#c3c7cb')],
                          fin='#1d4f8f', discs=[(25.6, zc + 8.6, 1.9, ORANGE)],
                          fin_bands=[(zc + 5.9 - k * 0.7, zc + 6.25 - k * 0.7, 22.4 + k * 0.5, 29.5, ORANGE) for k in range(3)]),
                windows=(-25.0, 0.82, 64, zc + 0.5, 0.29, 0.44, (-23.4, -6.5, 11.6, 25.0)), wp=3.0,
                doors=[(-23.4, zc - 0.05, 1.07, 1.95), (-6.5, zc - 0.05, 1.07, 1.95), (11.6, zc - 0.05, 1.07, 1.95), (25.0, zc - 0.05, 1.07, 1.95)],
                cargo=[(-16.0, zc - 1.95, 2.7, 1.7, -1), (12.0, zc - 1.95, 2.7, 1.7, -1)],
                deck=deck(B, R / 1.98),
                title=('SUNSET BAY', -10.0, zc + 1.45, 1.0, 'title_blue'), reg=('Q-SBWB', 20.0, zc + 1.4, 0.5),
                wlines=[(1.9, 0.40, 2.9, 10.5), (4.1, 0.665, 10.5, 28.0), (-8.9, 0.64, 3.2, 28.0), (2.7, 0.62, 10.5, 20.0)],
                canoes=(6.0, 12.5, 17.5, 22.5),
                engines=[dict(at=(9.8, -10.4, zc - 2.25, 1.72, 7.0),
                              pylon=[(-8.8, zc - 0.95), (-2.8, zc - 1.15), (1.6, zc - 1.35), (-1.0, zc - 0.85), (-7.6, zc - 0.82)],
                              pt=0.5)],
                fin=[(zc + hh - 0.6, 18.5, 11.2, 0.11), (zc + hh + 3.0, 21.9, 8.4, 0.105), (zc + hh + 9.4, 27.6, 3.9, 0.1)],
                fillet=[(15.4, zc + hh - 0.25), (18.8, zc + hh - 0.25), (19.1, zc + hh + 1.3)],
                tp=([(0.4, 21.6, 6.6, 0.1), (10.2, 27.9, 2.3, 0.09)], (tp[1] + tp[2]) / 2, 6.5),
                beacons=[(0.0, zc + hh + 0.02), (3.0, zc - hh - 0.05)], antennas=(-15.0, 6.0, 12.0),
                nose_gear=(-27.5, zc - hh + 0.45, 0.6, 0.32, 0.72),
                main_gear=(4.9, zc - 1.95, 0.66, 0.4, 1.35, (-0.75, 0.75)), p1=1.7)


def freighter_spec():
    P = jet_spec()
    zc, y0 = P['body'].zc, P['body'].y0
    P['skin'] = dict(bands=[(-1.0, zc - 0.35, y0 + 1.2, y0 + 36.5, GREY), (zc - 0.3, zc - 0.2, y0 + 5.5, y0 + 34.0, RED)],
                     fin=RED, discs=[(15.8, zc + 5.2, 1.0, '#f1f2f2'), (15.8, zc + 5.2, 0.72, RED), (15.8, zc + 5.2, 0.32, '#f1f2f2')])
    P['windows'] = None
    P['doors'] = [(-13.6, zc - 0.1, 0.82, 1.85)]
    P['cargo'] = [(-8.8, zc + 0.15, 3.6, 2.15, 1), (-8.8, zc - 1.15, 1.25, 1.0, -1), (7.0, zc - 1.15, 1.25, 1.0, -1),
                  (12.0, zc - 1.15, 1.25, 1.0, 1)]
    P['title'] = ('NORTHCOVE CARGO', -1.0, zc + 0.95, 0.55, 'title_red')
    P['reg'] = ('Q-NCFR', 11.0, zc + 0.35, 0.34)
    P['engines'][0]['key'] = 'nacelle_grey'
    return P


def regional_spec():
    zc, R, hh, y0, L = 2.05, 1.36, 1.4, -18.0, 32.0
    B = Body(y0, L, R, hh, zc, Lw=3.3, Lb=2.6, Lt=4.6, tip=-0.22, Lc=9.0, ttip=0.45, rapu=0.22, n=36, nb=(1.5, 1.28, 1.45))
    W = Wing([(0.4, -3.2, 5.0, 0.14), (4.2, -1.2, 3.2, 0.12), (11.6, 2.6, 1.25, 0.1)], zc - 0.95, 3.5,
             winglet=(0.3, 1.25, 0.55, 0.9))
    ex = R + 1.05
    return dict(body=B, wing=W, fairing=(-0.6, 5.6, 1.2, 0.6),
                skin=dict(bands=[(-1.0, zc - 0.45, y0 + 1.2, y0 + 31.4, GREEN), (zc - 0.42, zc - 0.34, y0 + 3.8, y0 + 30.0, LIME)],
                          fin=GREEN, fin_bands=[(zc + 2.9 + k * 0.5, zc + 3.18 + k * 0.5, 10.6 + k * 0.55, 12.6 + k * 0.75, LIME) for k in range(4)]),
                windows=(-12.4, 0.81, 28, zc + 0.26, 0.24, 0.34, (-13.6, 8.6)), wp=3.0,
                doors=[(-13.6, zc - 0.25, 0.8, 1.7), (8.6, zc - 0.25, 0.7, 1.5)],
                cargo=[(-9.8, zc - 0.85, 0.9, 0.75, -1), (6.6, zc - 0.85, 0.9, 0.75, -1)],
                deck=deck(B, R / 1.98 * 1.05),
                title=('ALDERWIND', -4.0, zc + 0.72, 0.48, 'title_green'), reg=('Q-AWRJ', 5.0, zc - 0.62, 0.26),
                wlines=[(0.7, 0.42, 1.4, 4.2), (1.4, 0.55, 4.2, 11.4), (-2.95, 0.53, 1.6, 11.3)],
                canoes=(3.2, 6.6),
                engines=[dict(at=(ex, 6.4, zc + 0.62, 0.72, 3.6), key='nacelle',
                              pylon=None)],
                pylons=[(ex, 7.6, 2.2, zc + 0.62)],
                fin=[(zc + hh - 0.35, 9.4, 5.2, 0.12), (zc + hh + 1.5, 10.9, 4.0, 0.12), (zc + hh + 3.6, 12.9, 2.8, 0.12)],
                fillet=[(7.6, zc + hh - 0.1), (9.6, zc + hh - 0.1), (9.8, zc + hh + 0.6)],
                tp=([(0.0, 12.6, 2.7, 0.1), (4.2, 14.7, 1.25, 0.09)], zc + hh + 3.6, -2.0),
                beacons=[(0.5, zc + hh + 0.02), (1.5, zc - hh - 0.05)], antennas=(-6.0, 3.0),
                nose_gear=(-13.9, zc - hh + 0.3, 0.32, 0.17, 0.32), main_gear=(2.15, zc - 0.95, 0.47, 0.24, 0.6, (0.0,)),
                p1=1.3)


def bizjet_spec():
    zc, R, hh, y0, L = 1.6, 0.98, 1.0, -11.2, 20.2
    B = Body(y0, L, R, hh, zc, Lw=2.7, Lb=2.0, Lt=3.9, tip=-0.2, Lc=6.4, ttip=0.4, rapu=0.16, n=32, nb=(1.4, 1.2, 1.4))
    W = Wing([(0.3, -2.3, 3.6, 0.13), (3.0, -0.75, 2.3, 0.12), (8.6, 2.45, 0.95, 0.1)], zc - 0.68, 3.0,
             winglet=(0.22, 1.05, 0.45, 0.85))
    ex = R + 0.78
    return dict(body=B, wing=W, fairing=(-0.4, 3.6, 0.85, 0.45),
                skin=dict(bands=[(-1.0, zc - 0.55, y0 + 1.0, y0 + 19.8, '#d5d8dc'), (zc - 0.5, zc - 0.36, y0 + 1.6, y0 + 17.0, CHAR),
                                 (zc - 0.33, zc - 0.28, y0 + 2.2, y0 + 16.4, GOLD)],
                          fin=CHAR, fin_bands=[(zc + 1.6, zc + 1.72, 5.0, 10.0, GOLD)]),
                windows=(-5.6, 0.95, 7, zc + 0.12, 0.34, 0.46, ()), wp=2.0,
                doors=[(-7.6, zc - 0.05, 0.8, 1.35)],
                cargo=[(4.0, zc - 0.25, 0.6, 0.6, -1)],
                deck=deck(B, R / 1.98 * 1.2),
                title=None, reg=('Q-PRVT', 2.9, zc + 0.1, 0.36),
                wlines=[(0.5, 0.45, 1.0, 3.0), (1.1, 0.57, 3.0, 8.4), (-2.05, 0.57, 1.2, 8.3)],
                canoes=(),
                engines=[dict(at=(ex, 2.9, zc + 0.48, 0.52, 3.0), key='nacelle', pylon=None)],
                pylons=[(ex, 4.0, 1.6, zc + 0.48)],
                fin=[(zc + hh - 0.25, 5.4, 3.7, 0.12), (zc + hh + 1.2, 6.6, 2.9, 0.12), (zc + hh + 2.7, 8.2, 1.9, 0.12)],
                fillet=[(4.0, zc + hh - 0.08), (5.6, zc + hh - 0.08), (5.8, zc + hh + 0.45)],
                tp=([(0.0, 8.0, 1.95, 0.1), (3.5, 9.7, 0.9, 0.09)], zc + hh + 2.7, -2.0),
                beacons=[(0.0, zc + hh + 0.02), (0.6, zc - hh - 0.04)], antennas=(-3.0,),
                nose_gear=(-7.4, zc - hh + 0.22, 0.24, 0.13, 0.0), main_gear=(1.5, zc - 0.68, 0.36, 0.2, 0.0, (0.0,)),
                p1=1.1)


def build_rear(name, P):
    """An airliner with its engines on the rear fuselage (the regional jet, the business jet): built with no engines,
    then its pods on short stub pylons out of the body's sides joined to it."""
    engines = P['engines']
    ob = airliner(name, dict(P, engines=[]))
    b = Build(name + '_pods')
    for side in (-1, 1):
        for E in engines:
            ex, yf, ez, R, L = E['at']
            turbofan(b, side * ex, yf, ez, R, L, key=E.get('key', 'nacelle'))
        for ex, py, pl, pz in P['pylons']:
            surface(b, [((side * 0.2, py, pz), pl, 0.16, (0, 0, 1)), ((side * (ex - 0.4), py + 0.25, pz), pl * 0.85, 0.14, (0, 0, 1))],
                    'skin_' + name, m=0.0)
    pods = b.done()
    return join(ob, pods)


def join(ob, other):
    """Merge other into ob (its materials by name)."""
    bpy.ops.object.select_all(action='DESELECT')
    other.select_set(True); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.join()
    # (the same material twice after the join: merge the slots)
    me = ob.data
    names = [m.name for m in me.materials]
    first = {}
    remap = {}
    for i, n in enumerate(names):
        if n in first:
            remap[i] = first[n]
        else:
            first[n] = i
    if remap:
        for p in me.polygons:
            if p.material_index in remap:
                p.material_index = remap[p.material_index]
        for i in sorted(remap, reverse=True):
            me.materials.pop(index=i)
            for p in me.polygons:
                if p.material_index > i:
                    p.material_index -= 1
    return ob


DOOR_Y = -13.6


def deck(B, k, z0=0.3):
    """An airliner's flight deck glass (its +x side), after the narrow-body's (1.98 m radius; k scales the lengths):
    the windscreen's pane up to the middle post, the sliding side window, the small one behind; corners (distance from
    the nose, height as a fraction of the body's half height over its axis) or (distance, 'p', angle round the
    section) for the edge by the post. z0: the glass's lower edge."""
    def q(pts):
        out = []
        for c in pts:
            y = B.y0 + c[0] * k
            out.append((y, c[2]) if c[1] == 'p' else (y, math.degrees(B.phi_at(y, B.zc + c[1] * B.hh))))
        return out
    return [q([(2.05, z0 + 0.08), (2.95, z0), (3.05, 'p', 87.6), (2.3, 'p', 87.6)]),
            q([(3.03, z0), (3.98, z0 - 0.02), (3.98, z0 + 0.4), (3.08, z0 + 0.48)]),
            q([(4.06, z0 - 0.02), (4.68, z0 - 0.02), (4.6, z0 + 0.28), (4.06, z0 + 0.37)])]


def jet():
    return airliner('Jet', jet_spec())


def widebody():
    return airliner('Widebody', widebody_spec())


def freighter():
    return airliner('Freighter', freighter_spec())


def regional():
    return build_rear('RegionalJet', regional_spec())


def bizjet():
    return build_rear('BizJet', bizjet_spec())


# ---------------------------------------------------------------- the turboprop
TP_NAC = (4.1, -4.55, None)       # the nacelles' x, their noses' y (the propellers' hubs are just ahead), z set below
PROPS = {}


def turboprop():
    b = Build('Turboprop')
    zc, R, hh, y0, L = 2.2, 1.35, 1.38, -13.0, 27.2
    B = Body(y0, L, R, hh, zc, Lw=3.0, Lb=2.3, Lt=4.2, tip=-0.22, Lc=10.0, ttip=0.55, rapu=0.18, n=36, bpow=1.1, nb=(1.6, 1.35, 1.5))
    skin('skin_tp', '#f1f2f2', 0.33, zc=zc, rad=R, p1=1.3, ylim=(y0 + 0.9, y0 + 26.8),
         bands=[(-1.0, zc - 0.6, y0 + 1.0, y0 + 26.6, GREEN), (zc - 0.56, zc - 0.48, y0 + 3.0, y0 + 24.0, LIME)])
    skin('wing_tp', '#e4e6e8', 0.38, second='x', p1=0.8, p2=1.2, wlines=[(0.75, 0.0, 1.0, 13.2), (-0.95, 0.03, 1.0, 13.2)])
    skin('fin_tp', GREEN, 0.33, second='z', p1=1.0, p2=0.9, bands=[(zc + 2.6 + k * 0.5, zc + 2.88 + k * 0.5, 9.4 + k * 0.6, 11.2 + k * 0.75, LIME) for k in range(4)])
    skin('tp_tp', '#e4e6e8', 0.38, second='x', p1=0.8, p2=1.0)
    B.build(b, 'skin_tp')
    # the sponsons (the main gear's housings) and the wing's root fairing on top
    for side in (-1, 1):
        b.ball(1.0, 'skin_tp', at=(side * 1.05, 0.0, zc - hh + 0.42), sub=3, scale=(0.75, 2.9, 0.55))
    wz = zc + hh + 0.12
    b.ball(1.0, 'skin_tp', at=(0, -0.2, zc + hh - 0.25), sub=3, scale=(1.0, 3.6, 0.6))
    for side in (-1, 1):
        for k in range(17):
            y = -7.6 + k * 0.84
            if abs(y - (-8.6 if side > 0 else 8.4)) < 0.6:
                continue
            decal(b, B, side, y, zc + 0.25, 0.26, 0.36, 'win_dark', p=2.6)
        outline(b, B, side, -8.6 if side > 0 else 8.4, zc - 0.25, 0.75, 1.6)
        outline(b, B, side, -8.6 if side < 0 else 9.6, zc - 0.5, 0.9, 1.0, corner=0.12)
        for c in deck(B, R / 1.98 * 1.1):
            pane(b, B, side, c, 'win_dark')
        text(b, 'ALDERWIND', side, -4.0, zc + 0.86, 0.42, 'title_green', lambda y, z, sd=side: B.x_at(y, z, sd, 0.016))
        text(b, 'Q-AWTP', side, 7.4, zc - 0.32, 0.26, 'reg_black', lambda y, z, sd=side: B.x_at(y, z, sd, 0.016))
    light(b, 'liv_red', (0, 3.0, zc + hh + 0.6), 0.08)
    light(b, 'liv_red', (0, 2.0, zc - hh - 0.04), 0.08)
    # the wing: straight, a little taper, across the top
    W = Wing([(0.0, -1.35, 2.6, 0.17), (4.8, -1.35, 2.6, 0.16), (13.5, -0.85, 1.45, 0.12)], wz, 1.5, m=0.03)
    for side in (-1, 1):
        W.build(b, 'wing_tp', side)
        tx, ty, tz = W.tip()
        light(b, 'liv_red' if side > 0 else 'nav_green', (side * (tx + 0.04), -0.8, tz), 0.06)
    # the nacelles: long, under the wing, the exhaust out of the side
    nx, ny = TP_NAC[0], TP_NAC[1]
    nz = wz - 0.5
    for side in (-1, 1):
        x = side * nx
        b.lathe([(0.0, 0.0), (0.2, 0.06), (0.42, 0.35), (0.56, 0.9), (0.62, 1.8), (0.62, 4.2), (0.52, 6.2), (0.3, 7.6), (0.0, 8.0)],
                'liv_white', segs=24, at=(x, ny, nz), rot=RX(-90))
        b.box((0.42, 0.5, 0.3), 'fan_dark', at=(x, ny + 0.75, nz - 0.68), bevel=0.08)            # (the intake, under)
        b.lathe([(0.17, 0.0), (0.17, 0.6)], 'hot', segs=12, at=(x + side * 0.55, ny + 2.6, nz + 0.1), rot=RX(-90) @ RY(-side * 10))
        PROPS.setdefault('TurboProp', []).append((x, ny - 0.02, nz))
    # the T-tail with its long dorsal fillet
    fin(b, [(zc + 0.8, 7.6, 5.4, 0.13), (zc + hh + 0.4, 9.0, 4.4, 0.13), (zc + hh + 4.2, 12.3, 2.2, 0.13)], 'fin_tp')
    b.prism([(4.5, zc + hh - 0.1), (8.0, zc + hh - 0.1), (8.6, zc + hh + 1.1)], 0.14, 'fin_tp', axis='x')
    for side in (-1, 1):
        tailplane(b, [(0.0, 11.8, 2.3, 0.11), (3.9, 13.3, 1.2, 0.1)], zc + hh + 4.2, 0.0, 'tp_tp', side)
    light(b, 'lamp', (0, y0 + L - 0.05, B.zc + B.ttip * hh), 0.05)
    # the gear: the main wheels under the sponsons, the nose leg
    G = []
    for side in (-1, 1):
        unit('Turboprop' + ('MainGearL' if side > 0 else 'MainGearR'), (side * 1.45, 0.2, zc - hh + 0.4), (1, 0, 0), -math.pi / 2,
             lambda g, wl, side=side: leg(g, side * 1.45, 0.2, zc - hh + 0.4, 0.45, 0.24, 0.5, wl=wl), G)
    unit('TurbopropNoseGear', (0.0, -10.6, zc - hh + 0.25), (1, 0, 0), -math.pi / 2,
         lambda g, wl: leg(g, 0, -10.6, zc - hh + 0.25, 0.3, 0.16, 0.34, wl=wl), G)
    ob = b.done()
    ob['gear'] = json.dumps(G)
    return ob


def blade(b, key, R0, R1, c0, c1, t, twist0, twist1, a, sweep=0.0, n=7, tipkey=None):
    """A propeller's blade from R0 to R1 out along its angle a (deg, in the x-z disc), chord c0..c1, twisted."""
    secs = []
    for k in range(n + 1):
        f = k / n
        r = R0 + (R1 - R0) * f
        c = c0 + (c1 - c0) * math.sin(math.pi * min(f * 1.4, 1.0) / 2) if f < 0.7 else c1 + (c0 * 0.9 - c1) * (1 - f) / 0.3
        tw = math.radians(twist0 + (twist1 - twist0) * f)
        sw = sweep * f * f
        secs.append((r, c, tw, sw))
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    F = foil(6, 0.03)
    rings = []
    for r, c, tw, sw in secs:
        ring = []
        for x, cy, h in F:
            u = (x - 0.35) * c                 # along the chord (in the disc's plane, across the blade)
            v = (cy + t * h) * c                # (thickness, along the axis)
            # the chord turned by the twist: from across the disc toward the axis
            ut, vt = u * math.cos(tw) - v * math.sin(tw), u * math.sin(tw) + v * math.cos(tw)
            # (the blade's radial direction (ca, sa) in x-z; across it in the disc: (-sa, ca))
            px = r * ca + (ut + sw) * -sa
            pz = r * sa + (ut + sw) * ca
            ring.append((px, -vt, pz))
        rings.append(ring)
    loft(b, rings, key)


def turbo_prop_rotor():
    b = Build('TurboProp')
    b.lathe([(0.0, 0.0), (0.12, 0.08), (0.24, 0.25), (0.31, 0.5), (0.33, 0.78)], 'spinner_white', segs=20,
            at=(0, -0.62, 0), rot=RX(-90))
    for k in range(6):
        blade(b, 'prop_black', 0.22, 1.95, 0.22, 0.16, 0.1, 48, 18, k * 60 + 15, sweep=0.12)
    return b.done()


# ---------------------------------------------------------------- the light plane
def light_plane():
    b = Build('LightPlane')
    zc = 1.3
    skin('skin_lp', '#f3f4f4', 0.33, zc=zc, rad=0.6, p1=0.9, p2=0.6,
         bands=[(zc - 0.12, zc + 0.02, -3.0, 3.6, RED), (zc - 0.22, zc - 0.17, -2.4, 3.2, BLUE)])
    skin('wing_lp', '#eef0f1', 0.38, second='x', p1=0.6, p2=0.9, wlines=[(-1.02, 0.0, 0.6, 5.2), (-2.08, 0.0, 0.5, 5.3)],
         bands=())
    skin('fin_lp', '#f3f4f4', 0.33, second='z', p1=0.5, p2=0.5,
         bands=[(zc + 0.95, zc + 1.05, 2.0, 5.0, RED), (zc + 1.12, zc + 1.18, 2.0, 5.0, BLUE)])
    # the body: the cowling round at the front, a boxy cabin, the tail cone tapering and rising to the fin
    B = Body(-4.15, 8.2, 0.53, 0.5, zc, Lw=0.4, Lb=0.55, Lt=0.9, tip=-0.08, Lc=5.6, ttip=0.25, rapu=0.07, n=28, ex=2.6,
             tpow=1.2, bpow=0.9)
    sec0 = B.sec

    def sec(y, sec0=sec0):                                     # (the cabin taller than the cowling, its roof flat)
        w, zt, zb = sec0(y)
        lift = 0.56 * max(0.0, min(1.0, (y + 3.0) / 0.9)) * max(0.0, min(1.0, (0.9 - y) / 1.8))
        return w, zt + lift, zb
    B.sec = sec
    B.build(b, 'skin_lp', stations=[0.02, 0.06, 0.12, 0.2, 0.32, 0.48, 0.66, 0.85, 1.05, 1.3, 1.6, 1.95, 2.35, 2.8, 3.3,
                                    3.8, 4.3, 4.8, 5.3, 5.8, 6.3, 6.8, 7.3, 7.75, 8.2])
    # the windows: the windscreen, the doors', the rear ones
    for side in (-1, 1):
        pane(b, B, side, [(-2.55, 34), (-1.55, 24), (-1.55, 66), (-2.25, 72)], 'glass_canopy', off=0.01)
        pane(b, B, side, [(-1.5, 14), (-0.55, 14), (-0.55, 62), (-1.5, 66)], 'glass_canopy', off=0.01)
        pane(b, B, side, [(-0.45, 16), (0.45, 24), (0.35, 56), (-0.45, 60)], 'glass_canopy', off=0.01)
        outline(b, B, side, -1.0, zc + 0.15, 1.05, 1.15, rad=0.01, corner=0.1)
        b.box((0.02, 0.07, 0.04), 'seam', at=(side * (B.x_at(-0.55, zc - 0.05, 1) + 0.01), -0.55, zc - 0.05))
        text(b, 'Q-SBLP', side, 1.9, zc + 0.12, 0.28, 'reg_black', lambda y, z, sd=side: B.x_at(y, z, sd, 0.012))
    pane(b, B, 1, [(-2.65, 66), (-2.15, 74), (-2.1, 90), (-2.6, 90)], 'glass_canopy', off=0.01)
    pane(b, B, -1, [(-2.65, 66), (-2.15, 74), (-2.1, 90), (-2.6, 90)], 'glass_canopy', off=0.01)
    # inside: the floor, two rows of seats, the panel, two yokes
    b.box((0.92, 2.4, 0.05), 'cabin_grey', at=(0, -1.3, zc - 0.46))
    for y in (-1.1, -0.2):
        for x in (-0.25, 0.25):
            b.box((0.4, 0.45, 0.12), 'seat_blue', at=(x, y, zc - 0.25), bevel=0.03)
            b.box((0.4, 0.1, 0.6), 'seat_blue', at=(x, y + 0.25, zc - 0.13), bevel=0.03)
    b.box((1.0, 0.12, 0.35), 'panel_black', at=(0, -2.15, zc + 0.12))
    for k in range(6):
        b.cyl(0.055, 0.055, 0.02, 'gauge_white', at=(-0.4 + k * 0.16, -2.09, zc + 0.3), segs=10, rot=RX(-90))
    for x in (-0.25, 0.25):
        b.cyl(0.02, 0.02, 0.35, 'gear_grey', at=(x, -2.09, zc + 0.15), segs=6, rot=RX(-90))
        b.box((0.3, 0.04, 0.06), 'panel_black', at=(x, -1.75, zc + 0.15))
    # the wing on top of the cabin (a little taper outboard), its struts, the fin, the tailplane
    wzz = zc + 0.5 + 0.56 + 0.04
    W = Wing([(0.0, -2.15, 1.6, 0.15), (2.6, -2.15, 1.6, 0.15), (5.5, -2.0, 1.15, 0.12)], wzz, 1.5, m=0.04)
    skin('tp_lp', '#eef0f1', 0.38, second='x', p1=0.5, p2=0.6)
    for s in (-1, 1):
        W.build(b, 'wing_lp', s)
        b.tube([(s * 0.52, -1.3, zc - 0.42), (s * 2.9, -1.6, wzz - 0.06)], 0.035, 'gear_white', segs=6)
        tx, ty, tz = W.tip()
        light(b, 'liv_red' if s > 0 else 'nav_green', (s * (tx + 0.02), -1.95, tz), 0.04)
    fin(b, [(zc + 0.2, 2.9, 1.3, 0.1), (zc + 0.55, 3.15, 1.05, 0.1), (zc + 1.55, 3.85, 0.55, 0.1)], 'fin_lp')
    b.prism([(1.8, zc + 0.36), (3.0, zc + 0.36), (3.05, zc + 0.6)], 0.07, 'fin_lp', axis='x')
    for s in (-1, 1):
        tailplane(b, [(0.0, 3.35, 0.85, 0.09), (1.7, 3.5, 0.6, 0.08)], zc + 0.22, 0.0, 'tp_lp', s)
    light(b, 'liv_red', (0, 4.1, zc + 1.58), 0.035)
    # the wheels in their fairings: the nose leg, two sprung main legs
    b.cyl(0.035, 0.035, zc - 0.62 - 0.2, 'gear_grey', at=(0, -3.2, 0.2), segs=6)
    wheel(b, 0.0, -3.2, 0.2, 0.1)
    b.ball(1.0, 'liv_white', at=(0, -3.18, 0.24), sub=2, scale=(0.09, 0.36, 0.18))
    for s in (-1, 1):
        b.tube([(s * 0.45, -0.6, zc - 0.6), (s * 1.2, -0.6, 0.25)], 0.03, 'gear_white', segs=6)
        wheel(b, s * 1.25, -0.6, 0.25, 0.12)
        b.ball(1.0, 'liv_white', at=(s * 1.25, -0.6, 0.3), sub=2, scale=(0.1, 0.44, 0.22))
    PROPS['LightProp'] = [(0.0, -4.2, zc - 0.05)]
    return b.done()


def light_prop():
    b = Build('LightProp')
    b.lathe([(0.0, 0.0), (0.08, 0.05), (0.15, 0.17), (0.17, 0.3)], 'liv_red', segs=16, at=(0, -0.3, 0), rot=RX(-90))
    for k in range(2):
        blade(b, 'prop_black', 0.12, 0.95, 0.15, 0.09, 0.12, 40, 14, k * 180 + 90)
    return b.done()


SETS = {'big': (('Jet', jet), ('Widebody', widebody), ('Freighter', freighter)),
        'small': (('RegionalJet', regional), ('BizJet', bizjet), ('Turboprop', turboprop), ('TurboProp', turbo_prop_rotor),
                  ('LightPlane', light_plane), ('LightProp', light_prop))}
FILES = {'big': ('planes.glb', 'Planes'), 'small': ('planes2.glb', 'Planes2')}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    only = A[A.index('--only') + 1].split(',') if '--only' in A else None
    obs = [fn() for n, fn in SETS[SET] if not only or n in only]
    if SET == 'big':
        obs.append(plane_wheel())
    obs += UNITS
    for ob in obs:
        co = [v.co.z for v in ob.data.vertices]
        if ob.name not in ('TurboProp', 'LightProp') and not ob.get('gearunit'):
            assert min(co) > -0.006, (ob.name, "below the ground", min(co), [tuple(round(c, 2) for c in v.co) for v in ob.data.vertices if v.co.z < -0.006][:6])
    K.log('props', json.dumps({k: [[round(c, 3) for c in p] for p in v] for k, v in PROPS.items()}))
    fn, nm = FILES[SET]
    out = os.path.abspath(os.path.join(OUT, fn))
    if '--nobake' not in A:
        report = K.bake_and_export(obs, out, size=SIZE, name=nm, samples=24)
        for n, r in report.items():
            K.log(n, r)
    else:
        for ob in obs:
            K.log(ob.name, len(ob.data.polygons), [round(v, 2) for v in ob.dimensions])
    if RENDERS:
        os.makedirs(RENDERS, exist_ok=True)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24
        sc.render.resolution_x, sc.render.resolution_y = 1600, 800
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(sun)
        cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
        sc.render.image_settings.file_format = 'JPEG'
        for ob in obs:
            ob.hide_render = True
        NOSE = '--nose' in A
        for ob in obs:
            ob.hide_render = False
            if NOSE:                                           # (close-ups of the nose: side, three-quarter, front)
                ys = min(v.co.y for v in ob.data.vertices)
                zs = ob.dimensions.z * 0.3
                for k, (az, el, dd) in enumerate(((0, 4, 1.0), (-40, 10, 1.0), (-90, 6, 1.0), (-60, 30, 0.9))):
                    a, e = math.radians(az), math.radians(el)
                    dist = max(6.0, ob.dimensions.z * 1.6) * dd
                    tgt = Vector((0, ys + dist * 0.35, zs))
                    cam.location = tgt + Vector((dist * math.cos(e) * math.cos(a), dist * math.cos(e) * math.sin(a), dist * math.sin(e)))
                    cam.data.lens = 35
                    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
                    sc.render.filepath = os.path.join(RENDERS, 'nose_%s_%d.jpg' % (ob.name, k))
                    bpy.ops.render.render(write_still=True)
                ob.hide_render = True
                continue
            d = max(ob.dimensions.x, ob.dimensions.y)
            for k, (az, el) in enumerate(((-35, 12), (215, 18), (-90, 2))):
                a, e = math.radians(az), math.radians(el)
                dist = d * (1.3 if k < 2 else 1.1)
                cam.location = (dist * math.cos(e) * math.cos(a), dist * math.cos(e) * math.sin(a), dist * math.sin(e) + ob.dimensions.z * 0.4)
                cam.data.lens = 40
                cam.rotation_euler = (Vector((0, 0, ob.dimensions.z * 0.35)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
                sc.render.filepath = os.path.join(RENDERS, '%s_%d.jpg' % (ob.name, k))
                bpy.ops.render.render(write_still=True)
            ob.hide_render = True


main()

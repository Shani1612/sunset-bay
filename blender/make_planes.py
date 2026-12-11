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
    'liv_white': ('#f1f2f2', 0.35, 0.0, 'paint'), 'liv_blue': ('#1d4f8f', 0.35, 0.0, 'paint'),
    'liv_orange': ('#f08a24', 0.35, 0.0, 'paint'), 'belly_grey': ('#b8bcc0', 0.4, 0.2, 'paint'),
    'win_dark': ('#20272c', 0.1, 0.0, 'plain'), 'nacelle': ('#d8dadc', 0.3, 0.5, 'brushed'),
    'fan_dark': ('#2a2d30', 0.4, 0.6, 'brushed'), 'gear_grey': ('#8f969c', 0.4, 0.7, 'brushed'),
    'cabin_grey': ('#4b4f53', 0.8, 0.0, 'plain'), 'seat_blue': ('#2a3f66', 0.9, 0.0, 'canvas'),
    'panel_black': ('#151617', 0.7, 0.0, 'plain'), 'gauge_white': ('#dfe3e6', 0.3, 0.0, 'plain'),
    'prop_black': ('#1b1c1d', 0.5, 0.2, 'paint'), 'glass_canopy': ('#5d7480', 0.05, 0.0, 'plain'),
    'liv_red': ('#c0352b', 0.35, 0.0, 'paint'), 'seam': ('#3a3f44', 0.6, 0.0, 'plain'),
    'nav_green': ('#1f9d4a', 0.2, 0.0, 'plain'), 'lamp': ('#f4f1e6', 0.1, 0.0, 'plain'),
    'title_blue': ('#1d4f8f', 0.3, 0.0, 'plain'), 'lip': ('#d5d8db', 0.25, 0.2, 'brushed'), 'reg_black': ('#1a1c1e', 0.4, 0.0, 'plain'),
})


def skin(key, hexc, rough, zc=0.0, second='ang', p1=1.6, p2=1.5, bands=(), ylim=None):
    """Aircraft paint over riveted skin panels: faint joint lines across y every p1 and along the other way every p2 (by
    the angle round the body's axis at height zc, or by x for a wing, or by z for a fin), a lighter row of rivets
    between, a little grime streaked along the airflow; bands: (z0, z1, y0, y1, '#rrggbb') stripes of livery."""
    m = bpy.data.materials.new('kit_' + key); m.use_nodes = True
    S = K.N(m); base = K.srgb(hexc) + (1.0,)
    xyz = S.n('ShaderNodeSeparateXYZ'); S.link(S.co, xyz.inputs[0]); X, Y, Z = xyz.outputs[0], xyz.outputs[1], xyz.outputs[2]

    def joint(v, period, w):
        f = S.math('FRACT', S.math('DIVIDE', v, period))
        d = S.math('MULTIPLY', S.math('MINIMUM', f, S.math('SUBTRACT', 1.0, f)), period)
        return S.math('SUBTRACT', 1.0, S.ramp(d, w * 0.35, w))

    col = base
    for z0, z1, y0, y1, hx in bands:
        f = S.math('MULTIPLY', S.ramp(Z, z0 - 0.01, z0 + 0.01), S.math('SUBTRACT', 1.0, S.ramp(Z, z1 - 0.01, z1 + 0.01)))
        f = S.math('MULTIPLY', f, S.math('MULTIPLY', S.ramp(Y, y0 - 0.05, y0 + 0.05), S.math('SUBTRACT', 1.0, S.ramp(Y, y1 - 0.05, y1 + 0.05))))
        col = S.mix(f, col, K.srgb(hx) + (1.0,))
    if second == 'ang':
        # (radians to about metres round a body of ~1.8 m radius)
        v2 = S.math('MULTIPLY', S.math('ARCTAN2', S.math('SUBTRACT', Z, zc), S.math('ABSOLUTE', X)), 1.8)
    else:
        v2 = X if second == 'x' else Z
    j = S.math('MAXIMUM', joint(Y, p1, 0.022), joint(v2, p2, 0.02))
    rv = S.math('MULTIPLY', joint(Y, p1 / 3.0, 0.012), 0.35)
    if ylim:
        inside = S.math('MULTIPLY', S.ramp(Y, ylim[0], ylim[0] + 0.1), S.math('SUBTRACT', 1.0, S.ramp(Y, ylim[1] - 0.1, ylim[1])))
        j = S.math('MULTIPLY', j, inside); rv = S.math('MULTIPLY', rv, inside)
    jj = S.math('MAXIMUM', j, rv)
    grime = S.noise(1.0, 3.0, vec=S.scale_vec((5.0, 0.35, 5.0)))
    col = S.mix(S.math('MULTIPLY', S.ramp(grime, 0.45, 0.75), 0.12), col, (0.35, 0.34, 0.32, 1))
    col = S.mix(S.math('MULTIPLY', jj, 0.42), col, (0.16, 0.17, 0.18, 1))
    cav = S.ramp(S.ao(0.06), 0.5, 1.0)
    col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, cav), 0.4), col, (0.05, 0.045, 0.04, 1))
    S.set('Base Color', col); S.set('Roughness', S.math('ADD', rough, S.math('MULTIPLY', jj, 0.25))); S.set('Metallic', 0.0)
    S.bump(S.math('SUBTRACT', 1.0, jj), 0.35, 0.003)
    m['kit'] = dict(metal=0.0)
    K.MATS[key] = m


def body_r(prof, y0):
    """The body's radius at y (by the lathe's profile)."""
    def r(y):
        d = y - y0
        for (r0, d0), (r1, d1) in zip(prof, prof[1:]):
            if d0 <= d <= d1:
                return r0 + (r1 - r0) * (d - d0) / max(d1 - d0, 1e-6)
        return 0.0
    return r


def on_body(r, zc, s, y, z, off=0.012):
    """A point on the body's skin (s: +1 the +x side), lifted off by off."""
    rr = r(y) * math.cos(math.pi / 28)                 # (the lathe's flats lie a little inside its radius)
    return (s * (math.sqrt(max(rr * rr - (z - zc) ** 2, 0.0)) + off), y, z)


def outline(b, r, zc, s, y, z, w, h, key='seam', rad=0.018, corner=0.18):
    """A door's outline, a rounded rectangle w (along y) by h (in z) round (y, z), lying on the skin."""
    pts = []
    for cy, cz, a0 in ((y + w / 2 - corner, z + h / 2 - corner, 0), (y - w / 2 + corner, z + h / 2 - corner, 90),
                       (y - w / 2 + corner, z - h / 2 + corner, 180), (y + w / 2 - corner, z - h / 2 + corner, 270)):
        for k in range(4):
            a = math.radians(a0 + k * 30)
            pts.append(on_body(r, zc, s, cy + corner * math.cos(a), cz + corner * math.sin(a)))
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
    r = body_r(prof, y0)
    # white over a grey belly, a blue cheat line with an orange pinstripe under it (painted, not boxes)
    skin('skin_jet', '#f1f2f2', 0.35, zc=zc, ylim=(y0 + 1.2, y0 + 36.0),
         bands=[(zc - 0.52, zc - 0.2, y0 + 4.6, y0 + 33.0, '#1d4f8f'), (zc - 0.64, zc - 0.56, y0 + 5.0, y0 + 32.0, '#f08a24'),
                (-1.0, zc - 1.25, y0 + 1.5, y0 + 35.0, '#b8bcc0')])
    skin('wing_jet', '#e8eaeb', 0.38, second='x', p1=0.9, p2=1.3)
    skin('fin_jet', '#1d4f8f', 0.35, second='z', p1=1.2, p2=1.0)
    fuselage(b, prof, zc, key='skin_jet', y0=y0)
    b.box((2.6, 21.0, 0.9), 'belly_grey', at=(0, 0.5, zc - R + 0.05), bevel=0.25)       # the belly, the wing box
    for s in (-1, 1):                                                                 # the windows, rounded
        for k in range(40):
            y = -12.2 + k * 0.62
            if abs(y - DOOR_Y) < 0.8 or abs(y - 0.6) < 0.5 or abs(y - 14.0) < 0.8:
                continue
            b.box((0.06, 0.25, 0.36), 'win_dark', at=on_body(r, zc, s, y, zc + 0.3, off=0.0), bevel=0.07)
        for y in (DOOR_Y, 14.0):                                                        # the doors: outlines, a window
            outline(b, r, zc, s, y, zc - 0.12, 0.86, 1.86)
            b.box((0.06, 0.2, 0.28), 'win_dark', at=on_body(r, zc, s, y, zc + 0.35, off=0.0), bevel=0.06)
            b.box((0.04, 0.16, 0.05), 'seam', at=on_body(r, zc, s, y + 0.3 * s, zc - 0.1, off=0.01))
        outline(b, r, zc, s, 0.6, zc + 0.05, 0.5, 1.0, rad=0.014, corner=0.12)          # the overwing exits
        if s < 0:                                                                     # cargo doors, on the right
            for y in (-9.0, 7.5):
                outline(b, r, zc, s, y, zc - 1.05, 1.3, 1.0, corner=0.12)
        # the flight deck: two panes in front, two at the side, their posts
        for k, (y, w) in enumerate(((-16.95, 0.42), (-16.4, 0.5))):
            p = on_body(r, zc, s, y, zc + 0.72, off=0.0)
            b.box((0.07, w, 0.38), 'win_dark', at=p, bevel=0.04, rot=RZ(s * (12 - k * 6)))
        lamp = on_body(r, zc, s, -15.6, zc - 0.25, off=0.0)
        b.box((0.03, 0.12, 0.06), 'seam', at=lamp)                                    # (a static port)
        text(b, 'SUNSET BAY', s, -6.0, zc + 0.95, 0.62, 'title_blue', lambda y, z, s=s: on_body(r, zc, s, y, z, off=0.02)[0])
        text(b, 'Q-SBAY', s, 11.4, zc + 0.35, 0.36, 'reg_black', lambda y, z, s=s: on_body(r, zc, s, y, z, off=0.02)[0])
    for s in (-1, 1):
        b.box((0.9, 0.5, 0.42), 'win_dark', at=(s * 0.55, -17.15, zc + 0.75), rot=RX(-28), bevel=0.05)
    b.box((0.08, 0.46, 0.5), 'liv_white', at=(0, -17.12, zc + 0.78), rot=RX(-28))       # (the middle post)
    # the lights, the antennas: a red beacon on top and under, a white strobe at the tail, blade antennas
    b.cyl(0.09, 0.07, 0.12, 'liv_red', at=(0, 1.5, zc + R - 0.02), segs=10)
    b.cyl(0.07, 0.09, 0.12, 'liv_red', at=(0, 3.0, zc - R - 0.47), segs=10)
    b.cyl(0.08, 0.05, 0.12, 'lamp', at=(0, 18.92, zc + 0.68), segs=8, rot=RX(-90))
    for y, h in ((-8.0, 0.3), (5.0, 0.22)):
        b.prism([(y - 0.18, zc + R - 0.02), (y + 0.12, zc + R - 0.02), (y + 0.16, zc + R + h), (y + 0.02, zc + R + h)], 0.03,
                'liv_white', axis='x', at=(0, 0, 0))
    b.box((0.2, 0.07, 0.1), 'lamp', at=(0, -15.14, 1.55))                              # (the taxi light, the nose gear's)
    # the wings: swept, a little dihedral; flap-track fairings under; nav lights; the engines on pylons
    for s in (-1, 1):
        wing(b, 1.6, 17.5, -3.2, 3.6, 4.4, 5.9, zc - 1.2, 0.38, 'wing_jet', dih=5.0, side=s)
        tz = zc - 1.2 + 15.9 * math.tan(math.radians(5.0)) - 0.1
        b.box((0.3, 1.4, 1.5), 'fin_jet', at=(s * 17.55, 5.2, tz))                       # winglet
        b.box((0.12, 0.2, 0.12), 'liv_red' if s > 0 else 'nav_green', at=(s * 17.62, 4.5, tz - 0.62))
        for xr in (3.6, 8.8, 12.6):                                                    # (the flap tracks' canoes)
            f = (xr - 1.6) / 15.9
            te = 3.6 + (5.9 - 3.6) * f
            zw = zc - 1.2 + xr * math.tan(math.radians(5.0))
            b.box((0.28, 2.2 - f * 0.8, 0.36), 'wing_jet', at=(s * xr, te - 0.3, zw - 0.3), bevel=0.1)
        ex = s * 5.8
        b.cyl(0.95, 0.85, 4.6, 'nacelle', at=(ex, -6.9, zc - 2.1), segs=24, rot=RX(-90), caps=False)
        b.cyl(0.98, 0.95, 0.2, 'lip', at=(ex, -7.0, zc - 2.1), segs=24, rot=RX(-90), caps=False)   # the intake's lip
        b.cyl(0.86, 0.86, 0.2, 'lip', at=(ex, -7.0, zc - 2.1), segs=24, rot=RX(-90), caps=False)   # (its inner face)
        b.cyl(0.8, 0.8, 0.05, 'fan_dark', at=(ex, -6.75, zc - 2.1), segs=24, rot=RX(-90))
        for k in range(18):                                                            # the fan's blades, the spinner
            b.box((0.1, 0.04, 0.77), 'gear_grey', at=(ex, -6.8, zc - 2.1), rot=RY(k * 20 + 5) @ RZ(18))
        b.cyl(0.03, 0.3, 0.5, 'fan_dark', at=(ex, -7.15, zc - 2.1), segs=16, rot=RX(-90))
        b.cyl(0.85, 0.85, 0.02, 'fan_dark', at=(ex, -2.31, zc - 2.1), segs=24, rot=RX(-90))   # the fan nozzle's dark ring
        b.cyl(0.62, 0.48, 0.75, 'gear_grey', at=(ex, -2.3, zc - 2.1), segs=20, rot=RX(-90))   # the core's cowl
        b.cyl(0.47, 0.44, 0.1, 'fan_dark', at=(ex, -1.56, zc - 2.1), segs=20, rot=RX(-90))    # the hot nozzle
        b.cyl(0.32, 0.04, 0.7, 'fan_dark', at=(ex, -1.47, zc - 2.1), segs=12, rot=RX(-90))    # the plug
        b.box((0.3, 3.6, 0.9), 'nacelle', at=(ex, -3.4, zc - 1.65))
        for k in range(2):                                                             # the thrust reverser's seams
            yk = -4.6 + k * 1.2; rk = 0.95 - 0.1 * (yk + 6.9) / 4.6 + 0.006
            b.cyl(rk, rk, 0.02, 'seam', at=(ex, yk, zc - 2.1), segs=24, rot=RX(-90), caps=False)
    # the fin, the tailplane
    b.prism([(13.2, zc + 1.2), (19.2, zc + 1.2), (19.6, zc + 7.6), (17.4, zc + 7.6)], 0.32, 'fin_jet', axis='x', at=(0, 0, 0))
    b.cyl(1.05, 1.05, 0.36, 'liv_orange', at=(-0.18, 16.6, zc + 4.4), segs=32, rot=RY(90))   # the sun on it
    for k in range(3):                                                                # (its rays: three bars)
        b.box((0.37, 2.6 - k * 0.5, 0.12), 'liv_orange', at=(0, 16.9 + k * 0.1, zc + 2.95 - k * 0.32))
    for s in (-1, 1):
        wing(b, 0.4, 6.4, 14.4, 18.6, 17.6, 19.2, zc + 0.75, 0.22, 'wing_jet', dih=4.0, side=s)
    # the gear: the nose leg, the two main legs with twin wheels
    b.cyl(0.11, 0.11, zc - R - 0.38, 'gear_grey', at=(0, -15.0, 0.38), segs=8)
    for x in (-0.22, 0.22):
        wheel(b, x, -15.0, 0.38, 0.22)
    for s in (-1, 1):
        b.cyl(0.16, 0.16, zc - 1.2 - 0.6, 'gear_grey', at=(s * 3.0, 0.0, 0.6), segs=8)
        b.tube([(s * 3.0, 0.0, 1.5), (s * 2.0, 0.4, zc - 1.25)], 0.06, 'gear_grey', segs=6)
        for dx in (-0.32, 0.32):
            wheel(b, s * 3.0 + dx, 0.0, 0.6, 0.3)
    return b.done()


def turboprop():
    b = Build('Turboprop')
    R, zc, y0 = 1.35, 2.2, -13.0
    prof = [(0.0, 0.0), (0.5, 0.3), (0.95, 0.9), (1.2, 1.8), (R, 3.2), (R, 18.5), (1.2, 21.0), (0.85, 23.5), (0.45, 25.6),
            (0.0, 27.0)]
    r = body_r(prof, y0)
    skin('skin_tp', '#f1f2f2', 0.35, zc=zc, p1=1.3, p2=1.2, ylim=(y0 + 0.9, y0 + 25.5),
         bands=[(zc - 0.42, zc - 0.18, y0 + 2.6, y0 + 23.0, '#1d4f8f'), (zc - 0.52, zc - 0.46, y0 + 3.0, y0 + 22.0, '#f08a24'),
                (-1.0, zc - 0.9, y0 + 1.0, y0 + 25.0, '#b8bcc0')])
    skin('wing_tp', '#e8eaeb', 0.38, second='x', p1=0.8, p2=1.2)
    skin('fin_tp', '#1d4f8f', 0.35, second='z', p1=1.0, p2=0.9)
    fuselage(b, prof, zc, key='skin_tp', y0=y0)
    b.box((1.8, 14.0, 0.5), 'belly_grey', at=(0, 0.0, zc - R + 0.05), bevel=0.15)
    for s in (-1, 1):
        for k in range(16):
            y = -8.0 + k * 0.85
            b.box((0.05, 0.28, 0.36), 'win_dark', at=on_body(r, zc, s, y, zc + 0.25, off=0.0), bevel=0.07)
        outline(b, r, zc, s, 7.0 if s > 0 else -9.3, zc - 0.35, 0.78, 1.65, rad=0.015, corner=0.15)
        b.box((0.7, 0.45, 0.4), 'win_dark', at=(s * 0.42, -11.7, zc + 0.55), rot=RX(-30), bevel=0.05)
        p = on_body(r, zc, s, -11.25, zc + 0.5, off=0.0)
        b.box((0.06, 0.45, 0.32), 'win_dark', at=p, bevel=0.04, rot=RZ(s * 10))
        text(b, 'SUNSET BAY', s, -7.4, zc + 0.86, 0.4, 'title_blue', lambda y, z, s=s: on_body(r, zc, s, y, z, off=0.02)[0])
        text(b, 'Q-SBTP', s, 8.6, zc + 0.3, 0.3, 'reg_black', lambda y, z, s=s: on_body(r, zc, s, y, z, off=0.02)[0])
    b.box((2.2, 4.4, 1.0), 'belly_grey', at=(0, 0.0, zc - R - 0.45), bevel=0.2)          # the gear pods' fairing
    b.cyl(0.07, 0.06, 0.1, 'liv_red', at=(0, 2.0, zc + R - 0.02), segs=8)
    wz = zc + R - 0.1
    for s in (-1, 1):
        wing(b, 0.8, 13.5, -1.4, 1.4, -0.6, 0.6, wz, 0.4, 'wing_tp', dih=1.5, side=s)
        b.box((0.1, 0.18, 0.1), 'liv_red' if s > 0 else 'nav_green', at=(s * 13.55, -0.55, wz + 12.7 * math.tan(math.radians(1.5))))
        nx = s * 4.3                                                                   # the nacelles
        b.cyl(0.5, 0.62, 2.0, 'liv_white', at=(nx, -5.8, wz - 0.35), segs=16, rot=RX(-90))
        b.cyl(0.62, 0.35, 3.6, 'liv_white', at=(nx, -3.8, wz - 0.35), segs=16, rot=RX(-90))
        b.box((0.3, 0.35, 0.22), 'fan_dark', at=(nx, -5.5, wz - 0.88), bevel=0.06)      # (the intake under the spinner)
        b.cyl(0.13, 0.13, 0.5, 'fan_dark', at=(nx + s * 0.5, -3.5, wz - 0.25), segs=10, rot=RX(-90))  # (the exhaust)
        b.cyl(0.12, 0.12, wz - 0.95 - 0.45, 'gear_grey', at=(nx, -1.6, 0.45), segs=8)
        for dx in (-0.2, 0.2):
            wheel(b, nx + dx, -1.6, 0.45, 0.22)
    b.prism([(9.5, zc + 0.9), (14.0, zc + 0.9), (14.3, zc + 5.6), (12.4, zc + 5.6)], 0.3, 'fin_tp', axis='x', at=(0, 0, 0))
    b.cyl(0.8, 0.8, 0.34, 'liv_orange', at=(-0.17, 12.4, zc + 3.4), segs=32, rot=RY(90))
    for s in (-1, 1):                                                                 # the T-tail's tailplane
        wing(b, 0.0, 4.8, 12.2, 14.2, 13.4, 14.5, zc + 5.6, 0.2, 'wing_tp', side=s)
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
    skin('skin_lp', '#f1f2f2', 0.35, zc=zc, p1=0.9, p2=0.6)
    skin('wing_lp', '#eceeef', 0.38, second='x', p1=0.6, p2=0.9)
    # the cowling and cabin: a short body of revolution in front, a boxy cabin, a tapering tail boom
    b.lathe([(0.0, 0.0), (0.3, 0.1), (0.5, 0.35), (0.58, 0.8), (0.6, 1.4)], 'liv_white', segs=20, at=(0, -4.1, zc), rot=RX(-90))
    b.box((1.2, 2.6, 1.25), 'skin_lp', at=(0, -1.5, zc - 0.55), bevel=0.12)        # the cabin's lower half
    b.box((1.14, 1.9, 0.7), 'glass_canopy', at=(0, -1.3, zc + 0.7), bevel=0.08)      # the cabin's windows
    b.box((1.16, 0.3, 0.7), 'liv_white', at=(0, -0.35, zc + 0.7))                     # (the door post)
    b.prism([(-0.2, zc - 0.55), (4.0, zc + 0.05), (4.0, zc + 0.35), (-0.2, zc + 0.7)], 1.15, 'skin_lp', axis='x', at=(0, 0, 0))
    b.prism([(-0.2, zc - 0.55), (4.0, zc + 0.05), (4.0, zc + 0.35), (-0.2, zc + 0.7)], 0.5, 'liv_white', axis='x', at=(0, 0, 0))
    for s in (-1, 1):                                                                 # the stripe
        b.box((0.03, 3.8, 0.12), 'liv_red', at=(s * 0.59, -1.0, zc + 0.02))
        text(b, 'Q-SBLP', s, 1.75, zc + 0.12, 0.3, 'reg_black', lambda y, z, s=s: s * (0.575 - 0.0 + 0.012))
        b.box((0.02, 0.06, 0.05), 'seam', at=(s * 0.61, -0.75, zc - 0.05))                # (the door's handle)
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
        wing(b, 0.0, 5.5, -2.1, -0.55, -1.95, -0.65, zc + 1.48, 0.14, 'wing_lp', dih=1.5, side=s)
        b.tube([(s * 0.55, -1.2, zc - 0.45), (s * 3.0, -1.4, zc + 1.42)], 0.035, 'liv_white', segs=6)
        b.box((0.12, 0.8, 0.06), 'liv_red', at=(s * 5.45, -1.3, zc + 1.55))
        b.box((0.06, 0.12, 0.07), 'liv_red' if s > 0 else 'nav_green', at=(s * 5.53, -1.92, zc + 1.55))
    b.prism([(3.1, zc + 0.3), (4.2, zc + 0.3), (4.25, zc + 1.6), (3.7, zc + 1.6)], 0.08, 'liv_red', axis='x', at=(0, 0, 0))
    for s in (-1, 1):
        wing(b, 0.0, 1.7, 3.4, 4.15, 3.7, 4.15, zc + 0.3, 0.06, 'wing_lp', side=s)
    b.cyl(0.04, 0.03, 0.08, 'liv_red', at=(0, 4.15, zc + 1.6), segs=8)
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
            assert min(co) > -0.006, (ob.name, "below the ground", min(co), [tuple(round(c, 2) for c in v.co) for v in ob.data.vertices if v.co.z < -0.006][:6])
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

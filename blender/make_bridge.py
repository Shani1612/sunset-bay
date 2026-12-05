"""The river crossing's bridges, for the game: made with blender/propkit.py, exported to city/assets/bridge.glb.

    python blender/make_bridge.py [--size 2048] [--renders DIR]

The highway crosses the river valley on a cable-stayed bridge: two inverted-Y concrete pylons, a 41 m wide
deck hung from fans of stay cables (the cables themselves are drawn by the game, from the pylons' anchor points
to the deck's), and approach spans on twin-column piers. A county road crosses the river on an old steel truss.
Each is modelled along x (laid along a road by turning x to the road's way), its front toward -y:

  CsDeck     10 m of the cable-stayed deck, its top (the road: the game's) at z = 0, 41 m wide (y -20.5..20.5):
             a concrete slab on two concrete edge girders (2.2 m deep), steel cross girders between them,
             an F-shape parapet and a steel rail inside each anchor zone, a stay anchor on each edge at x = 0,
             drip grooves, drain pipes
  Pylon      an inverted-Y pylon, standing on its pile cap's top at z = 0 (the cap goes 4 m down): two raking
             legs from y = +-27 meet at z = 64, a single anchorage head to z = 86 (the stays' anchor plates on
             both its faces, an aviation light on top); the deck's cross beam between the legs, its top at
             z = 12.8 (the deck's top 15 m over the cap)
  ViaCol     an approach pier's column, 10 m tall (the game stretches it), a rounded rectangle 2.4 x 3.2 m
  ViaCap     an approach pier's cap beam, 38 m across, hanging from z = -2.2 (under the deck's edge girders)
             to -4.4, bearings on its top
  Abut       the bridge's end: an abutment wall 41 m wide, its top at z = -2.2, 8 m down, wing walls
  Truss      a 45 m Pratt through-truss span for a two-lane road (deck 8 m, its top at z = 0): riveted
             chords, verticals, diagonals, portal bracing with a clearance plate, a guard rail along each side
  TrussPier  a river pier for the truss, its top at z = -0.6, 14 m down: a cutwater at each end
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
    'concrete_bridge': ('#aaa69e', 0.92, 0.0, 'concrete'), 'concrete_pylon': ('#bdb9b1', 0.9, 0.0, 'concrete'),
    'steel_bridge': ('#5d6a73', 0.5, 0.0, 'paint'), 'truss_green': ('#4d6b58', 0.55, 0.0, 'paint'),
    'stay_white': ('#ecebe6', 0.35, 0.0, 'plastic'),
})


def hexa(b, c, key):
    """A six-faced solid from 8 corners: the bottom four (round), then the top four (the same order)."""
    vs = [b.bm.verts.new(p) for p in c]
    before = set(b.bm.faces)
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        b.bm.faces.new([vs[i] for i in f])
    faces = [f for f in b.bm.faces if f not in before]
    bmesh.ops.recalc_face_normals(b.bm, faces=faces)
    b._set(faces, key, smooth=False)


def rect(cx, cy, z, sx, sy):
    return [(cx - sx / 2, cy - sy / 2, z), (cx + sx / 2, cy - sy / 2, z), (cx + sx / 2, cy + sy / 2, z), (cx - sx / 2, cy + sy / 2, z)]


def f_shape():
    return [(-0.305, 0.0), (0.305, 0.0), (0.305, 0.075), (0.205, 0.33), (0.075, 0.81), (-0.075, 0.81), (-0.205, 0.33),
            (-0.305, 0.075)]


def cs_deck():
    b = Build('CsDeck')
    L = 10.0
    b.box((L, 41.0, 0.35), 'concrete_bridge', at=(0, 0, -0.35))                    # the slab
    for s in (-1, 1):
        # edge girder: a trapezoid, its outer face sloping in toward the bottom
        prof = [(s * 17.6, -0.35), (s * 20.5, -0.35), (s * 20.5, -0.9), (s * 19.6, -2.2), (s * 17.6, -2.2)]
        b.prism(prof, L, 'concrete_bridge', axis='x', at=(0, 0, 0))
        b.box((L, 0.05, 0.04), 'concrete_dark', at=(0, s * 20.2, -0.95))            # drip groove
        prof = [(y + s * 18.6, z) for (y, z) in f_shape()]                         # parapet
        b.prism(prof, L, 'concrete_bridge', axis='x', at=(0, 0, 0))
        b.box((L, 0.07, 0.07), 'galv', at=(0, s * 18.6, 1.05))                     # its rail
        for k in range(5):
            b.box((0.07, 0.07, 0.26), 'galv', at=(-L / 2 + 1 + k * 2, s * 18.6, 0.8))
        # the stay's anchor: a steel box on the edge, its guide pipe rising toward the pylon
        b.box((0.9, 0.8, 0.6), 'steel_bridge', at=(0, s * 19.9, 0.0), bevel=0.04)
        b.cyl(0.2, 0.2, 1.1, 'steel_bridge', at=(0, s * 19.9, 0.55), segs=14, rot=RY(0))
        b.box((L, 0.5, 0.12), 'galv', at=(0, s * 19.6, 0.0))                       # the maintenance walk's grating
        for x in (-3.0, 3.0):                                                      # drain pipes down the girder's inside
            b.cyl(0.09, 0.09, 1.7, 'paint_grey', at=(x, s * 17.4, -2.1), segs=10)
    for x in (-L / 3, 0.0, L / 3):                                                 # cross girders (I-beams)
        b.box((0.36, 35.2, 0.05), 'steel_bridge', at=(x, 0, -1.95))
        b.box((0.36, 35.2, 0.05), 'steel_bridge', at=(x, 0, -0.42))
        b.box((0.03, 35.2, 1.5), 'steel_bridge', at=(x, 0, -1.92))
    for y in (-10.5, -3.5, 3.5, 10.5):                                             # longitudinal stringers
        b.box((L, 0.3, 0.9), 'steel_bridge', at=(0, y, -1.3))
    return b.done()


def pylon():
    b = Build('Pylon')
    # the pile cap (below the ground) and a plinth
    b.box((16.0, 62.0, 4.0), 'concrete_dark', at=(0, 0, -4.0))
    for s in (-1, 1):
        b.box((8.0, 8.0, 1.5), 'concrete_pylon', at=(0, s * 27.0, 0.0), bevel=0.15)
        # a raking leg: from (y = 27, 4.4 x 3.4 m) at the foot to (y = 2.4, 3.2 x 2.4 m) where they meet
        c = rect(0, s * 27.0, 1.5, 4.4, 3.4) + rect(0, s * 2.4, 64.0, 3.2, 2.4)
        if s < 0:
            c = c[:4][::-1] + c[4:][::-1]
        hexa(b, c, 'concrete_pylon')
        # the deck's cross beam's haunch on the leg
        y = 27.0 - (27.0 - 2.4) * (12.8 - 1.5) / (64.0 - 1.5)
        b.box((4.6, 2.0, 2.6), 'concrete_pylon', at=(0, s * (y - 1.8), 10.0))
    b.box((4.0, 2 * 23.0, 2.8), 'concrete_pylon', at=(0, 0, 10.0), bevel=0.12)   # the deck's cross beam (top 12.8)
    for y in (-18.6, -10.0, 10.0, 18.6):                                           # bearings
        b.box((1.2, 1.2, 0.2), 'rubber', at=(0, y, 12.8))
    # the anchorage head
    b.box((6.0, 4.8, 22.0), 'concrete_pylon', at=(0, 0, 62.0), bevel=0.2)
    b.box((6.4, 5.2, 0.6), 'concrete_pylon', at=(0, 0, 84.0), bevel=0.1)
    b.box((2.4, 2.4, 1.4), 'concrete_pylon', at=(0, 0, 84.6))
    b.cyl(0.25, 0.25, 0.6, 'plastic_red', at=(0, 0, 86.0), segs=12)               # aviation light
    for k in range(12):                                                            # the stays' anchor plates, both faces
        z = 66.0 + k * 1.55
        for s in (-1, 1):
            b.box((0.1, 1.4, 0.9), 'steel_bridge', at=(s * 3.04, 0, z))
    # lightning conductor, maintenance ladder cage on one leg's inner face
    b.box((0.08, 0.08, 64.0), 'galv', at=(2.3, 0, 22.0))
    return b.done()


def via_col():
    b = Build('ViaCol')
    b.box((2.4, 3.2, 10.0), 'concrete_bridge', at=(0, 0, 0), bevel=0.45, segs=3)
    for k in range(5):                                                             # formwork lifts' joints
        b.box((2.42, 3.22, 0.03), 'concrete_dark', at=(0, 0, 1.0 + k * 2.0))
    return b.done()


def via_cap():
    b = Build('ViaCap')
    prof = [(-19.0, -2.2), (19.0, -2.2), (19.0, -3.2), (14.0, -4.4), (-14.0, -4.4), (-19.0, -3.2)]
    b.prism(prof, 2.6, 'concrete_bridge', axis='y', at=(0, 0, 0))
    # (the prism's profile is in the x-z plane: turn it so the cap runs across the road, along y)
    vs = [v for v in b.bm.verts]
    bmesh.ops.rotate(b.bm, verts=vs, cent=(0, 0, 0), matrix=RZ(90))
    for y in (-18.6, -10.5, -3.5, 3.5, 10.5, 18.6):
        b.box((0.8, 0.8, 0.12), 'rubber', at=(0, y, -2.32))
    return b.done()


def abutment():
    b = Build('Abut')
    b.box((4.0, 41.0, 8.0), 'concrete_bridge', at=(1.0, 0, -10.2))
    b.box((1.2, 41.0, 2.2), 'concrete_bridge', at=(-1.4, 0, -2.2))              # the back wall up to the deck
    for s in (-1, 1):                                                              # wing walls, back into the fill
        b.box((12.0, 0.8, 10.4), 'concrete_bridge', at=(7.0, s * 20.1, -10.2))
    for y in (-18.6, -10.5, -3.5, 3.5, 10.5, 18.6):
        b.box((0.8, 0.8, 0.12), 'rubber', at=(-0.3, y, -2.32))
    return b.done()


def truss():
    b = Build('Truss')
    L, H, n = 45.0, 6.0, 9
    b.box((L, 8.0, 0.25), 'concrete_bridge', at=(0, 0, -0.25))                     # the deck
    for y in (-2.6, 0.0, 2.6):
        b.box((L, 0.25, 0.6), 'truss_green', at=(0, y, -0.85))                     # stringers
    for k in range(n + 1):
        b.box((0.3, 9.8, 0.7), 'truss_green', at=(-L / 2 + k * L / n, 0, -0.95))   # floor beams
    for s in (-1, 1):
        y = s * 4.6
        b.box((L + 0.4, 0.5, 0.7), 'truss_green', at=(0, y, -0.95))               # bottom chord
        top = [(-L / 2 + L / n, H), (L / 2 - L / n, H)]
        b.box((L - 2 * L / n, 0.55, 0.6), 'truss_green', at=(0, y, H - 0.3))      # top chord
        for k in range(1, n):                                                      # verticals
            x = -L / 2 + k * L / n
            b.box((0.32, 0.4, H - 0.4), 'truss_green', at=(x, y, -0.25))
        for e in (-1, 1):                                                          # end posts (raking)
            x0, x1 = e * L / 2, e * (L / 2 - L / n)
            b.tube([(x0, y, -0.3), (x1, y, H - 0.15)], 0.24, 'truss_green', segs=8)
        for k in range(1, n - 1):                                                  # diagonals (Pratt: toward mid-span, down)
            xa = -L / 2 + k * L / n; xb = xa + L / n
            if xa + L / (2 * n) < 0:
                b.tube([(xa, y, H - 0.3), (xb, y, 0.05)], 0.1, 'truss_green', segs=6)
            else:
                b.tube([(xb, y, H - 0.3), (xa, y, 0.05)], 0.1, 'truss_green', segs=6)
        for k in range(n * 3):                                                     # rivet lines on the bottom chord
            b.box((0.05, 0.02, 0.05), 'truss_green', at=(-L / 2 + 0.6 + k * (L - 1.2) / (n * 3), y - s * 0.26, -0.7))
        b.box((L, 0.1, 0.35), 'galv', at=(0, s * 3.85, 0.45))                     # guard rail inside the truss
        for k in range(12):
            b.box((0.1, 0.1, 0.8), 'galv', at=(-L / 2 + 2 + k * (L - 4) / 11, s * 3.9, 0.0))
    for k in range(1, n):                                                          # top lateral bracing
        x = -L / 2 + k * L / n
        b.box((0.25, 9.2, 0.3), 'truss_green', at=(x, 0, H - 0.3))
    for e in (-1, 1):                                                              # portals
        x = e * (L / 2 - L / n)
        b.box((0.4, 9.2, 1.0), 'truss_green', at=(x, 0, H - 1.3))
        b.box((0.06, 2.6, 0.6), 'paint_yellow', at=(x - e * 0.25, 0, H - 1.1))     # the clearance plate
    return b.done()


def truss_pier():
    b = Build('TrussPier')
    b.box((3.0, 9.0, 14.0), 'concrete_bridge', at=(0, 0, -14.6), bevel=0.1)
    for s in (-1, 1):                                                              # cutwaters (round noses)
        b.cyl(1.5, 1.5, 14.0, 'concrete_bridge', at=(0, s * 4.5, -14.6), segs=20)
    b.box((3.6, 11.0, 0.7), 'concrete_bridge', at=(0, 0, -1.3), bevel=0.05)
    b.box((3.0, 9.0, 0.6), 'concrete_dark', at=(0, 0, -9.0))                       # a waterline stain band
    return b.done()


ALL = [cs_deck, pylon, via_col, via_cap, abutment, truss, truss_pier]
BELOW = {'CsDeck', 'Pylon', 'ViaCap', 'Abut', 'TrussPier', 'Truss'}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = [fn() for fn in ALL]
    for ob in obs:
        co = [v.co.z for v in ob.data.vertices]
        if ob.name not in BELOW:
            assert min(co) > -0.006, (ob.name, 'below the ground', min(co))
        K.log(ob.name, 'dims', tuple(round(d, 2) for d in ob.dimensions), 'verts', len(ob.data.vertices))
    out = os.path.abspath(os.path.join(OUT, 'bridge.glb'))
    report = K.bake_and_export(obs, out, size=SIZE, name='Bridge', samples=24)
    for n, r in report.items():
        K.log(n, r)
    if RENDERS:
        os.makedirs(RENDERS, exist_ok=True)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24
        sc.render.resolution_x, sc.render.resolution_y = 1800, 900
        x = 0.0
        for ob in obs:
            w = max(ob.dimensions.x, 0.8)
            ob.location.x = x + w / 2; x += w + 4.0
        for ob in obs:
            ob.location.x -= x / 2
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(sun)
        cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
        cam.location = (0, -x * 0.9, x * 0.3); cam.data.lens = 30
        cam.rotation_euler = (Vector((0, 0, 20)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RENDERS, 'Bridge.jpg'); sc.render.image_settings.file_format = 'JPEG'
        bpy.ops.render.render(write_still=True)


main()

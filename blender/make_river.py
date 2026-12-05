"""The river's things, for the game: made with blender/propkit.py, baked to one texture set, exported to
city/assets/river.glb.

    python blender/make_river.py [--size 2048] [--renders DIR]

Every model stands on its origin, its front toward -y (the game's +z), metres. Original designs:

  Footbridge   a suspension footbridge for walkers, 116 m: a deck of grey timber planks 2.2 m wide on steel
               stringers, two green steel portal towers 100 m apart (their tops arched), the two main cables hung
               between them and stayed back to concrete anchors, a hanger every 2.5 m, rails of steel tube with
               five wires. The origin: the deck's top at its middle (the towers' feet and the abutments go 4 m under).
  Dock         a fishing dock, 3 x 12 m out along -y: grey planks on round posts (down 2.5 m into the water), a
               ladder at its end, cleats, a bench. The origin: the deck's top where it meets the bank.
  Rowboat      a wooden rowboat, 4.1 m: a white hull, varnished inside, three thwarts, a pair of oars
  Canoe        an open canoe, 5 m, dark green, its seats and a paddle
  Duck         a mallard drake swimming (its waterline at the origin)
  Rock0..2     river stones and a boulder
  Driftwood    a bleached log with a broken branch and a root plate
  PicnicTable  a timber picnic table with its benches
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
    'tower_green': ('#2e4b3b', 0.45, 0.35, 'paint'), 'plank_grey': ('#8a8175', 0.8, 0.0, 'wood'),
    'driftwood': ('#a99d8c', 0.85, 0.0, 'wood'), 'varnish': ('#a8763f', 0.35, 0.0, 'wood'),
    'canoe_green': ('#2f5236', 0.35, 0.0, 'hull'), 'duck_green': ('#1f4a32', 0.35, 0.0, 'plain'),
    'duck_grey': ('#a7a39b', 0.8, 0.0, 'plain'), 'duck_brown': ('#5a3a26', 0.75, 0.0, 'plain'),
    'duck_white': ('#e8e6df', 0.7, 0.0, 'plain'), 'beak_yellow': ('#d9b02a', 0.5, 0.0, 'plain'),
    'cable': ('#3a3c3e', 0.4, 0.8, 'brushed'), 'mesh_wire': ('#6d7275', 0.5, 0.7, 'galv'),
})


def footbridge():
    b = Build('Footbridge')
    L, W, TX, TH = 116.0, 2.2, 50.0, 9.0                     # (deck length, width; towers at +-TX, their tops)
    # the deck: planks across (in 6 m runs, their joints showing), two stringers and the cross beams under
    for k in range(int(L / 6)):
        x0 = -L / 2 + k * 6
        b.box((5.96, W, 0.08), 'plank_grey', at=(x0 + 3, 0, -0.08))
    for y in (-0.9, 0.9):
        b.box((L, 0.18, 0.36), 'tower_green', at=(0, y, -0.44))
    for x in range(-56, 57, 4):
        b.box((0.14, W + 0.3, 0.16), 'tower_green', at=(x, 0, -0.26))
    # the abutments (concrete, into the bank) and the approach slabs
    for s in (-1, 1):
        b.box((3.0, W + 1.4, 4.0), 'concrete', at=(s * (L / 2 - 1.5), 0, -4.1))
    # the towers: two legs each side of the deck, an arched beam over, a cross brace under the deck
    for s in (-1, 1):
        x = s * TX
        for y in (-1.55, 1.55):
            b.box((0.34, 0.34, TH + 4.0), 'tower_green', at=(x, y, -4.0))
            b.box((0.7, 0.7, 0.3), 'concrete', at=(x, y, -4.0))
        arc = [(x, 1.55 * math.cos(math.pi * t / 8), TH - 0.2 + 0.55 * math.sin(math.pi * t / 8)) for t in range(9)]
        b.tube(arc, 0.17, 'tower_green', segs=8, bend=0.0)
        b.tube([(x, -1.55, TH - 1.4), (x, 1.55, TH - 1.4)], 0.1, 'tower_green', segs=8)
        b.tube([(x, -1.55, -1.0), (x, 1.55, -1.0)], 0.12, 'tower_green', segs=8)
        for y in (-1.55, 1.55):                                  # the saddles on top
            b.box((0.55, 0.3, 0.22), 'iron', at=(x, y, TH))
    # the main cables: a parabola between the towers' saddles, sagging to 1.25 m over the deck; the back stays
    sag = lambda x: 1.25 + (TH + 0.1 - 1.25) * (x / TX) ** 2
    for y in (-1.45, 1.45):
        pts = [(x, y, sag(x)) for x in [(-TX + 2.5 * k) for k in range(int(2 * TX / 2.5) + 1)]]
        b.tube(pts, 0.05, 'cable', segs=6, bend=0.0)
        for s in (-1, 1):
            b.tube([(s * TX, y, TH + 0.1), (s * (L / 2 - 0.4), y * 1.05, -0.2)], 0.05, 'cable', segs=6)
        for x in [(-TX + 2.5 * k) for k in range(1, int(2 * TX / 2.5))]:         # the hangers
            b.tube([(x, y, sag(x)), (x, y * 0.96, 0.0)], 0.014, 'cable', segs=4)
    # the rails: posts every 2.5 m, a top rail, five wires
    for y in (-1.05, 1.05):
        for x in [(-L / 2 + 1 + 2.5 * k) for k in range(int((L - 2) / 2.5) + 1)]:
            b.box((0.06, 0.06, 1.12), 'tower_green', at=(x, y, 0.0))
        b.tube([(-L / 2 + 1, y, 1.12), (L / 2 - 1, y, 1.12)], 0.035, 'tower_green', segs=8)
        for z in (0.12, 0.3, 0.48, 0.66, 0.84):
            b.tube([(-L / 2 + 1, y, z), (L / 2 - 1, y, z)], 0.01, 'mesh_wire', segs=4)
    return b.done()


def dock():
    b = Build('Dock')                               # (out along -y from the bank: 3 x 12 m)
    for k in range(24):
        y = -0.25 - k * 0.5
        b.box((3.0, 0.46, 0.06), 'plank_grey', at=(0, y, -0.06))
    for x in (-1.3, 1.3):
        b.box((0.16, 12.0, 0.22), 'wood_grey', at=(x, -6.0, -0.3))
        for y in (-0.3, -4.0, -8.0, -11.8):
            b.cyl(0.13, 0.12, 3.1, 'wood_grey', at=(x * 1.02, y, -2.8), segs=10)
    for y in (-4.0, -8.0, -11.8):
        b.box((2.9, 0.12, 0.18), 'wood_grey', at=(0, y, -0.32))
    for (x, y) in ((-1.4, -3.0), (1.4, -7.0), (-1.4, -11.5)):     # cleats
        b.box((0.08, 0.3, 0.06), 'iron', at=(x, y, 0.0))
    for s in (-0.25, 0.25):                                       # the ladder at its end
        b.box((0.06, 0.06, 2.0), 'galv', at=(s, -12.05, -1.6), rot=RX(-8))
    for z in (-1.4, -1.0, -0.6, -0.2):
        b.tube([(-0.25, -12.08 + 0.12 * z, z), (0.25, -12.08 + 0.12 * z, z)], 0.02, 'galv', segs=6)
    for s in (-0.25, 0.25):
        b.tube([(s, -12.05, 0.0), (s, -12.0, 0.9), (s, -11.6, 0.9), (s, -11.5, 0.0)], 0.025, 'galv', segs=6)
    # a bench toward its end
    b.box((1.6, 0.4, 0.05), 'wood', at=(0.6, -9.0, 0.42))
    for x in (-0.1, 1.3):
        b.box((0.06, 0.36, 0.42), 'wood', at=(x, -9.0, 0.0))
    return b.done()


def hull(b, L, W, D, outer, inner, sheer_up=0.18, n=22, m=10, at=(0, 0, 0), t=0.03):
    """A boat's open hull along y (its bow toward -y): each section a half-ellipse, the beam and the depth easing to
    nothing at the stem and the stern (sharper toward the bow); outside, inside and the gunwale between."""
    bm = b.bm
    def sec(i, off):
        v = i / n; y = -L / 2 + L * v
        e = (1 - abs(2 * v - 1) ** 2.2) ** 0.55
        w = max(0.004, W / 2 * e - off); d = max(0.004, D * (0.35 + 0.65 * e) - off)
        top = at[2] + D + sheer_up * (2 * v - 1) ** 2
        return [Vector((at[0] + w * math.cos(math.pi * j / m), at[1] + y, top - d * math.sin(math.pi * j / m) - (off * 0.6 if j not in (0, m) else 0)))
                for j in range(m + 1)]
    O = [[bm.verts.new(p) for p in sec(i, 0)] for i in range(n + 1)]
    I = [[bm.verts.new(p) for p in sec(i, t)] for i in range(n + 1)]
    fo, fi, fg = [], [], []
    for i in range(n):
        for j in range(m):
            fo.append(bm.faces.new((O[i][j], O[i + 1][j], O[i + 1][j + 1], O[i][j + 1])))
            fi.append(bm.faces.new((I[i][j], I[i][j + 1], I[i + 1][j + 1], I[i + 1][j])))
        for j in (0, m):
            fg.append(bm.faces.new((O[i][j], I[i][j], I[i + 1][j], O[i + 1][j])))
    bmesh.ops.recalc_face_normals(bm, faces=fo)
    b._set(fo, outer); b._set(fi, inner); b._set(fg, inner, smooth=False)


def rowboat():
    b = Build('Rowboat')
    hull(b, 4.1, 1.45, 0.55, 'hull_white', 'varnish', sheer_up=0.16)
    for y, w in ((-1.0, 1.0), (0.1, 1.3), (1.2, 1.1)):                 # the thwarts
        b.box((w, 0.24, 0.04), 'varnish', at=(0, y, 0.38))
    for s in (-1, 1):                                                     # the oars, shipped along the sides
        b.tube([(s * 0.5, -1.6, 0.48), (s * 0.55, 1.2, 0.5)], 0.025, 'varnish', segs=6)
        b.box((0.03, 0.55, 0.14), 'varnish', at=(s * 0.56, 1.35, 0.44))
        b.box((0.06, 0.06, 0.12), 'iron', at=(s * 0.7, 0.2, 0.55))         # the rowlocks
    return b.done()


def canoe():
    b = Build('Canoe')
    hull(b, 5.0, 0.9, 0.36, 'canoe_green', 'wood_light', sheer_up=0.2)
    for y in (-1.6, 0.0, 1.6):
        b.box((0.7 if y else 0.86, 0.12 if y else 0.08, 0.03), 'wood_light', at=(0, y, 0.3 if y else 0.33))
    b.tube([(0.2, -1.0, 0.12), (0.15, 0.6, 0.14)], 0.016, 'wood_light', segs=6)
    b.box((0.18, 0.45, 0.02), 'wood_light', at=(0.15, 0.85, 0.13))
    return b.done()


def duck():
    b = Build('Duck')                               # (facing -y, the waterline at z = 0)
    b.ball(0.15, 'duck_grey', at=(0, 0.02, 0.06), sub=2, scale=(0.85, 1.55, 0.62))
    b.ball(0.1, 'duck_brown', at=(0, -0.16, 0.1), sub=2, scale=(0.95, 0.8, 0.85))     # the breast
    b.ball(0.07, 'duck_white', at=(0, -0.2, 0.17), sub=1, scale=(1.0, 0.6, 0.35))      # the collar
    b.ball(0.072, 'duck_green', at=(0, -0.24, 0.27), sub=2, scale=(0.8, 1.05, 0.95))
    b.ball(0.03, 'beak_yellow', at=(0, -0.31, 0.25), sub=1, scale=(0.8, 1.6, 0.45))
    b.ball(0.06, 'paint_black', at=(0, 0.23, 0.11), sub=1, scale=(0.7, 0.9, 0.6))       # the tail
    for s in (-1, 1):
        b.ball(0.06, 'duck_brown', at=(s * 0.09, 0.05, 0.12), sub=1, scale=(0.5, 1.7, 0.6))   # the wings folded
    return b.done()


def rock(name, seed, r, sc):
    b = Build(name)
    b.ball(r, 'rock' if seed % 2 else 'rock_dark', at=(0, 0, r * sc[2] * 0.55), sub=3, scale=sc, noise=0.28, seed=seed)
    return b.done()


def driftwood():
    b = Build('Driftwood')
    b.tube([(-3.2, 0, 0.28), (-1.0, 0.15, 0.3), (1.2, -0.1, 0.27), (3.0, 0.2, 0.22)], 0.27, 'driftwood', segs=10, bend=0.6)
    b.tube([(0.6, 0.0, 0.35), (1.3, -0.9, 0.7), (1.6, -1.7, 1.0)], 0.08, 'driftwood', segs=6, bend=0.3)
    b.tube([(-1.6, 0.1, 0.4), (-2.0, 0.8, 0.55)], 0.06, 'driftwood', segs=6)
    for k in range(7):                                         # the root plate: roots splayed from its end
        a = k / 7 * 2 * math.pi
        b.tube([(-3.2, 0, 0.3), (-3.5, 0.6 * math.cos(a), 0.3 + 0.6 * math.sin(a)), (-3.6, 1.0 * math.cos(a), max(0.04, 0.3 + 1.0 * math.sin(a)))],
               0.06, 'driftwood', segs=5, bend=0.2)
    return b.done()


def picnic_table():
    b = Build('PicnicTable')
    b.box((1.9, 0.8, 0.05), 'wood', at=(0, 0, 0.74))
    for s in (-1, 1):
        b.box((1.9, 0.3, 0.045), 'wood', at=(0, s * 0.72, 0.44))
        for x in (-0.75, 0.75):
            b.box((0.07, 0.07, 1.0), 'wood', at=(x, s * 0.35, -0.02), rot=RX(s * 32))
    for x in (-0.75, 0.75):
        b.box((0.07, 1.75, 0.07), 'wood', at=(x, 0, 0.37))
    return b.done()


ALL = [footbridge, dock, rowboat, canoe, duck, lambda: rock('Rock0', 3, 0.5, (1.2, 0.9, 0.7)),
       lambda: rock('Rock1', 8, 0.35, (1.0, 1.3, 0.6)), lambda: rock('Rock2', 5, 1.2, (1.3, 1.0, 0.75)), driftwood, picnic_table]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = [fn() for fn in ALL]
    for ob in obs:
        K.log(ob.name, 'dims', tuple(round(d, 2) for d in ob.dimensions), 'verts', len(ob.data.vertices))
    out = os.path.abspath(os.path.join(OUT, 'river.glb'))
    report = K.bake_and_export(obs, out, size=SIZE, name='River', samples=24)
    for n, r in report.items():
        K.log(n, r)
    if RENDERS:
        from mathutils import Vector as V
        os.makedirs(RENDERS, exist_ok=True)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24
        sc.render.resolution_x, sc.render.resolution_y = 1800, 900
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(sun)
        cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
        shots = [([0], (40, -70, 22), (0, 0, 2), 30), ([0], (-46, -6, 3), (-30, 0, 2), 28),
                 ([1, 2, 3], None, None, 0), ([4, 5, 6, 7, 8, 9], None, None, 0)]
        for i, (sel, loc, tgt, lens) in enumerate(shots):
            for k, ob in enumerate(obs):
                ob.hide_render = k not in sel
            if loc is None:
                x = 0.0
                for k in sel:
                    wd = max(obs[k].dimensions.x, 0.8); obs[k].location = (x + wd / 2, 0, 0); x += wd + 1.5
                for k in sel:
                    obs[k].location.x -= x / 2
                span = x + 2
                loc = (0, -span * 0.9, span * 0.4); tgt = (0, 0, 0.5); lens = 35
            cam.location = loc; cam.data.lens = lens
            cam.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(RENDERS, 'River%d.jpg' % i); sc.render.image_settings.file_format = 'JPEG'
            bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()

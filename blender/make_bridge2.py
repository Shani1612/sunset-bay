"""Highway 6's two bridges, for the game: made with blender/propkit.py, baked to one texture set, exported to
city/assets/bridges2.glb.

    python blender/make_bridge2.py [--size 2048] [--renders DIR]

Original designs. Every model's x runs along the road, y across it, z up; the origin is the top of the deck on its
centre line (the game lays them along the alignment). The roadway between the parapets is 27.2 m (2 + 2 lanes,
shoulders, the median barrier the game adds).

  TiedArch      a network tied-arch over the other highway, 124 m between bearings: two white steel box ribs
                rising 24 m, leaning 9 degrees in toward each other, joined over the road by struts and K braces;
                a network of inclined hangers crossing each other; box tie girders along the deck's edges (the
                parapets' feet), floor beams under a concrete slab, a steel railing; a pale LED line along each rib
  ArchAbut      its abutment: a concrete seat and wing walls, 12 m down from the deck (the game buries its foot)
  ArchSpan      one 84 m span of an open-spandrel concrete deck arch: two arch ribs (springing 14.5 m under the deck,
                the crown 1.9 m under it), spandrel columns every 7 m with their cap beams, the deck slab with its
                cornices, a balustrade of turned balusters on a plinth, lamp posts every 21 m
  ArchPier      a stone-faced pier for it, 1 m tall from its top (the springing) down: the game scales it to the
                ground. Cutwaters up- and downstream, a dressed cap.
  DeckAbut      the arch bridge's end: a stone-faced abutment with wing walls, 12 m down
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
    'steel_white': ('#eceae4', 0.38, 0.25, 'paint'), 'led': ('#f4f7ff', 0.2, 0.0, 'plain'),
    'deck_conc': ('#a9a49a', 0.9, 0.0, 'concrete'), 'arch_conc': ('#cdc6b8', 0.88, 0.0, 'concrete'),
    'stone_face': ('#a39279', 0.95, 0.0, 'rock'), 'stone_cap': ('#c2b8a5', 0.9, 0.0, 'concrete'),
    'rail_grey': ('#7d8388', 0.4, 0.7, 'galv'), 'cable_white': ('#dedcd6', 0.35, 0.5, 'brushed'),
    'lamp_dark': ('#2c3236', 0.5, 0.4, 'paint'),
})
HALF = 13.6                     # (the deck's half width to the parapets' faces)


def tied_arch():
    b = Build('TiedArch')
    L, RISE, Y0, LEAN = 124.0, 24.0, HALF + 0.9, math.radians(9)
    h = L / 2
    rib_z = lambda x: RISE * (1 - (x / h) ** 2)
    rib_y = lambda x: Y0 - rib_z(x) * math.tan(LEAN)
    xs = [-h + L * k / 40 for k in range(41)]
    for s in (-1, 1):
        pts = [(x, s * rib_y(x), 0.6 + rib_z(x)) for x in xs]
        b.tube(pts, 0.95, 'steel_white', segs=4, bend=0.0)                       # the rib (a square box)
        b.tube([(x, s * (rib_y(x) - 0.15), 0.6 + rib_z(x) + 0.92) for x in xs[2:-2]], 0.07, 'led', segs=6, bend=0.0)
        # the tie girder along the deck's edge and its foot blocks at the bearings
        b.box((L + 2, 1.3, 2.4), 'steel_white', at=(0, s * Y0, -1.8))
        for x in (-h, h):
            b.box((3.0, 2.4, 2.6), 'steel_white', at=(x, s * Y0, -1.9))
        # the hangers: a network, each inclined 25 degrees one way or the other, from the tie up to the rib
        for k in range(1, 20):
            x0 = -h + k * L / 20
            for d in (-1, 1):
                for x1 in [x0 + d * 14.0]:
                    if abs(x1) > h - 3:
                        continue
                    b.tube([(x0, s * Y0, 0.5), (x1, s * rib_y(x1), 0.6 + rib_z(x1) - 0.8)], 0.045, 'cable_white', segs=5)
    # struts and K braces between the ribs over the road (where they clear it by 7 m and more)
    sx = [x for x in xs if rib_z(x) > 12.0]
    for i, x in enumerate(sx[::3]):
        z = 0.6 + rib_z(x)
        b.tube([(x, -rib_y(x), z), (x, rib_y(x), z)], 0.35, 'steel_white', segs=8)
    sx3 = sx[::3]
    for xa, xb in zip(sx3[:-1], sx3[1:]):
        xm = (xa + xb) / 2
        for s in (-1, 1):
            b.tube([(xa, s * rib_y(xa), 0.6 + rib_z(xa)), (xm, 0, 0.6 + rib_z(xm) + 0.2), (xb, -s * rib_y(xb), 0.6 + rib_z(xb))], 0.2, 'steel_white', segs=6, bend=0.0)
    # the deck: the slab, the floor beams under it, the railings
    b.box((L + 2, 2 * Y0 - 1.2, 0.3), 'deck_conc', at=(0, 0, -0.3))
    for k in range(-12, 13):
        b.box((0.5, 2 * Y0, 1.2), 'steel_white', at=(k * 5.0, 0, -1.5))
    for s in (-1, 1):
        b.box((L + 2, 0.5, 0.9), 'deck_conc', at=(0, s * (HALF + 0.05), 0.0))              # the kerb wall
        for k in range(0, 63):
            b.box((0.08, 0.08, 1.15), 'rail_grey', at=(-h + k * 2.0, s * (HALF + 0.15), 0.9))
        for z in (1.4, 1.95):
            b.tube([(-h - 1, s * (HALF + 0.15), z), (h + 1, s * (HALF + 0.15), z)], 0.05, 'rail_grey', segs=6)
    return b.done()


def arch_abut():
    b = Build('ArchAbut')
    W = 2 * (HALF + 1.6)
    b.box((6.0, W, 12.0), 'deck_conc', at=(3.0, 0, -12.2))                    # (behind the bearings: +x)
    b.box((1.2, W, 1.2), 'deck_conc', at=(0.6, 0, -1.2))                      # the ballast wall
    for s in (-1, 1):
        b.prism([(0, -12.2), (14, -12.2), (14, 0.0), (0, 0.0)], 0.6, 'deck_conc', axis='y', at=(0, s * (W / 2 - 0.3), 0))
        b.box((14, 0.6, 1.0), 'deck_conc', at=(7, s * (W / 2 - 0.3), 0.0))     # the wing walls' coping
    return b.done()


SPAN, SPRING, CROWN = 84.0, 14.5, 1.9


def arch_z(x):
    """the arch ribs' top (a parabola from the springing up to the crown), x from the span's middle"""
    hh = SPAN / 2
    return -SPRING + (SPRING - CROWN) * (1 - (x / hh) ** 2)


def arch_span():
    b = Build('ArchSpan')
    hh = SPAN / 2
    xs = [-hh + SPAN * k / 28 for k in range(29)]
    for y in (-7.5, 7.5):
        # the rib: deeper at its feet (2.6 m) than at its crown (1.6 m), 2.4 m wide
        for xa, xb in zip(xs[:-1], xs[1:]):
            xm = (xa + xb) / 2; d = 1.6 + 1.0 * (xm / hh) ** 2
            ang = math.degrees(math.atan2(arch_z(xb) - arch_z(xa), xb - xa))
            b.box((math.hypot(xb - xa, arch_z(xb) - arch_z(xa)) + 0.05, 2.4, d), 'arch_conc',
                  at=(xm, y, (arch_z(xa) + arch_z(xb)) / 2 - d), rot=RY(-ang))
        # the spandrel columns, from the rib up to the deck's cap beam
        for k in range(-5, 6):
            x = k * 7.0
            top, foot = -1.25, arch_z(x)
            if top - foot < 0.8:
                continue
            b.box((0.9, 1.4, top - foot), 'arch_conc', at=(x, y, foot))
    for k in range(-6, 7):                                                     # the cap beams across
        x = k * 7.0
        b.box((1.0, 17.0, 0.8), 'arch_conc', at=(x, 0, -1.25))
    for x in (-hh, hh):                                                         # the skewbacks on the piers
        b.box((3.0, 18.0, 2.4), 'arch_conc', at=(x, 0, -SPRING - 1.0))
    # the deck: its slab, the stringers under it, the cornices, the balustrade, lamp posts
    b.box((SPAN, 2 * HALF + 1.2, 0.45), 'deck_conc', at=(0, 0, -0.45))
    for y in (-11.0, -3.6, 3.6, 11.0):
        b.box((SPAN, 0.8, 0.85), 'arch_conc', at=(0, y, -1.2))
    for s in (-1, 1):
        b.box((SPAN, 0.9, 0.55), 'arch_conc', at=(0, s * (HALF + 0.5), -0.75))      # the cornice
        b.box((SPAN, 0.6, 0.25), 'stone_cap', at=(0, s * (HALF + 0.3), 0.0))       # the plinth
        b.box((SPAN, 0.55, 0.16), 'stone_cap', at=(0, s * (HALF + 0.3), 0.95))     # the handrail
        for k in range(int(SPAN / 0.42)):
            x = -hh + 0.21 + k * 0.42
            if any(abs(x - p) < 1.0 for p in (-31.5, -10.5, 10.5, 31.5)):
                continue
            b.lathe([(0.07, 0.0), (0.1, 0.12), (0.06, 0.3), (0.12, 0.5), (0.06, 0.68), (0.09, 0.7)], 'stone_cap', segs=6,
                    at=(x, s * (HALF + 0.3), 0.25))
        for x in (-31.5, -10.5, 10.5, 31.5):
            b.box((0.9, 0.8, 1.25), 'stone_cap', at=(x, s * (HALF + 0.3), 0.0))     # the pedestals
            b.cyl(0.1, 0.07, 6.2, 'lamp_dark', at=(x, s * (HALF + 0.3), 1.25), segs=10)
            b.tube([(x, s * (HALF + 0.3), 7.2), (x, s * (HALF - 0.6), 7.7)], 0.05, 'lamp_dark', segs=6)
            b.cyl(0.24, 0.16, 0.5, 'lamp_dark', at=(x, s * (HALF - 0.75), 7.25), segs=10)
            b.cyl(0.18, 0.18, 0.12, 'led', at=(x, s * (HALF - 0.75), 7.2), segs=10)
    return b.done()


def arch_pier():
    b = Build('ArchPier')                     # (1 m tall from its top down: scaled to the ground in the game)
    b.box((4.2, 19.0, 1.0), 'stone_face', at=(0, 0, -1.0))
    for s in (-1, 1):                                                           # the cutwaters
        b.prism([(-2.1, 0), (2.1, 0), (0, 3.2)], 1.0, 'stone_face', axis='z', at=(0, s * 9.5, -0.5),
                rot=None if s > 0 else RZ(180))
    return b.done()


def deck_abut():
    b = Build('DeckAbut')
    W = 2 * (HALF + 1.4)
    b.box((5.0, W, 12.0), 'stone_face', at=(2.5, 0, -12.45))
    b.box((5.4, W + 0.4, 0.5), 'stone_cap', at=(2.5, 0, -0.95))
    for s in (-1, 1):
        b.prism([(0, -12.45), (12, -12.45), (12, -0.45), (0, -0.45)], 0.9, 'stone_face', axis='y', at=(0, s * (W / 2 + 0.45), 0))
        b.box((12, 1.1, 0.5), 'stone_cap', at=(6, s * (W / 2 + 0.45), -0.45))
    return b.done()


ALL = [tied_arch, arch_abut, arch_span, arch_pier, deck_abut]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = [fn() for fn in ALL]
    for ob in obs:
        K.log(ob.name, 'dims', tuple(round(d, 2) for d in ob.dimensions), 'verts', len(ob.data.vertices))
    out = os.path.abspath(os.path.join(OUT, 'bridges2.glb'))
    report = K.bake_and_export(obs, out, size=SIZE, name='Bridges2', samples=24)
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
        obs[1].location = (62, 0, 0); obs[3].location = (300 - 42, 0, -14.5); obs[3].scale = (1, 1, 6)
        obs[2].location = (300, 0, 0); obs[4].location = (300 + 42, 0, 0)
        shots = [((60, -110, 30), (0, 0, 8), 30), ((-30, -9, 2.5), (40, 4, 6), 22), ((330, -120, 5), (300, 0, -6), 35),
                 ((300, -4, 1.7), (340, 2, 1), 28)]
        for i, (loc, tgt, lens) in enumerate(shots):
            cam.location = loc; cam.data.lens = lens
            cam.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(RENDERS, 'Br2_%d.jpg' % i); sc.render.image_settings.file_format = 'JPEG'
            bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()

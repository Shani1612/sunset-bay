"""The shops' tills (city/assets/tills.glb): one for each of the nine shops one walks into in Tel Aviv, and the things a
seller handles. Run: tools/test/bvenv/bin/python blender/make_tills.py

Each till is made in the game's axes about its place on the counter top: x to the seller's right, y up, z towards the
seller. Parts (the game moves them): T<n>_body, _keys, _drawer (slides +z), _screen (uv 0..1 over the seller's screen;
the card machine's own little screen at the texture's corner), _rcpt (the paper, scaled in y from its slot), _prop
(a thing on the counter the seller tidies). H_card, H_note, H_phone, H_cloth, H_slip: held in a hand (length along
+x, out past the fingertips; y off the palm). One material: its texture, colour swatches and the keys' legends, is
drawn by the game (tillAtlas). Extras on T<n>_body: the points the hands go to."""
import bpy, bmesh, math, os, json
from mathutils import Matrix, Vector

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'city', 'assets', 'tills.glb')
SW = ['black', 'dark', 'grey', 'lgrey', 'white', 'cream', 'steel', 'brass', 'red', 'orange', 'yellow', 'green', 'blue', 'sky', 'pink', 'wood',
      'mint', 'lemon', 'coral', 'kraft', 'paper', 'note', 'coin', 'copper', 'ledg', 'navy', 'purple', 'glass', 'skin', 'teal', 'olive', 'rubber']


def suv(c):
    i = SW.index(c); return ((i % 16 + 0.5) / 16, 1 - (i // 16 + 0.5) / 16)          # (Blender's v up)


def luv(i):
    """a key legend's cell: 64 px, 8 a row, from y = 64 of the 512 px texture"""
    x, y = (i % 8) * 64, 64 + (i // 8) * 64
    return x / 512, 1 - (y + 64) / 512, (x + 64) / 512, 1 - y / 512


class P:
    """a part: boxes, cylinders and quads in the game's axes, each with a swatch"""
    def __init__(self): self.bm = bmesh.new(); self.uv = self.bm.loops.layers.uv.new('UVMap')

    def _add(self, b, M, c, smooth=False):
        lay = b.loops.layers.uv.get('UVMap') or b.loops.layers.uv.new('UVMap'); u = suv(c)
        for f in b.faces:
            f.smooth = smooth
            for l in f.loops: l[lay].uv = u
        b.transform(M); me = bpy.data.meshes.new('t'); b.to_mesh(me); b.free(); self.bm.from_mesh(me); bpy.data.meshes.remove(me)

    def box(self, x0, x1, y0, y1, z0, z1, c, r=0.0, M=Matrix(), seg=2):
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1.0)
        b.transform(Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
        if r: bmesh.ops.bevel(b, geom=list(b.edges), offset=r, segments=seg, affect='EDGES', profile=0.5)
        self._add(b, M, c, bool(r))

    def cyl(self, x, y, z, r, h, c, n=16, r2=None, M=Matrix(), axis='y'):
        b = bmesh.new(); bmesh.ops.create_cone(b, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
        A = Matrix.Rotation(-math.pi / 2, 4, 'X') if axis == 'y' else Matrix.Rotation(math.pi / 2, 4, 'Y') if axis == 'x' else Matrix()
        b.transform(Matrix.Translation((x, y + (h / 2 if axis == 'y' else 0), z)) @ A)
        for f in b.faces: f.smooth = len(f.verts) == 4
        lay = b.loops.layers.uv.new('UVMap')
        for f in b.faces:
            for l in f.loops: l[lay].uv = suv(c)
        b.transform(M); me = bpy.data.meshes.new('t'); b.to_mesh(me); b.free(); self.bm.from_mesh(me); bpy.data.meshes.remove(me)

    def quad(self, a, b, c, d, uv):
        """corners: lower left, lower right, upper right, upper left as seen; uv (u0, v0, u1, v1)"""
        v = [self.bm.verts.new(p) for p in (a, b, c, d)]; f = self.bm.faces.new(v); u0, v0, u1, v1 = uv
        for l, t in zip(f.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))): l[self.uv].uv = t

    def done(self, name, mat, extras=None):
        self.bm.transform(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))      # (game -> Blender)
        me = bpy.data.meshes.new(name); self.bm.to_mesh(me); self.bm.free(); me.materials.append(mat)
        o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
        for k, v in (extras or {}).items(): o[k] = v
        return o


# body, trim, accent, the keys' colours, the screen's half width and height, the thing on the counter
V = {
    101: dict(body='black', trim='red', acc='yellow', cols=('sky', 'coral', 'lemon'), sw=0.15, sh=0.21, prop='lighters', old=1),
    102: dict(body='white', trim='orange', acc='green', cols=('lemon', 'orange', 'mint'), sw=0.15, sh=0.21, prop='straws'),
    103: dict(body='steel', trim='dark', acc='red', cols=('lemon', 'coral', 'white'), sw=0.16, sh=0.22, prop='napkins'),
    104: dict(body='cream', trim='brass', acc='wood', cols=('cream', 'kraft', 'coral'), sw=0.15, sh=0.21, prop='bell'),
    105: dict(body='dark', trim='green', acc='green', cols=('sky', 'lgrey', 'mint'), sw=0.17, sh=0.23, prop='pens'),
    106: dict(body='white', trim='pink', acc='pink', cols=('pink', 'mint', 'lemon'), sw=0.15, sh=0.21, prop='flower'),
    107: dict(body='dark', trim='brass', acc='red', cols=('cream', 'coral', 'lgrey'), sw=0.15, sh=0.21, prop='pens'),
    108: dict(body='white', trim='blue', acc='yellow', cols=('sky', 'lemon', 'coral'), sw=0.16, sh=0.22, prop='lighters', old=1),
    109: dict(body='white', trim='pink', acc='mint', cols=('pink', 'mint', 'lemon'), sw=0.15, sh=0.21, prop='straws'),
    110: dict(body='cream', trim='brass', acc='wood', cols=('kraft', 'cream', 'lgrey'), sw=0.15, sh=0.21, prop='bell', old=1),
    111: dict(body='white', trim='brass', acc='wood', cols=('cream', 'pink', 'lgrey'), sw=0.16, sh=0.22, prop='pens'),
    112: dict(body='dark', trim='copper', acc='wood', cols=('kraft', 'cream', 'lgrey'), sw=0.15, sh=0.21, prop='bell'),
    113: dict(body='white', trim='green', acc='green', cols=('mint', 'sky', 'white'), sw=0.17, sh=0.23, prop='pens'),
    114: dict(body='dark', trim='copper', acc='green', cols=('kraft', 'cream', 'mint'), sw=0.16, sh=0.22, prop='tips'),
    115: dict(body='white', trim='red', acc='yellow', cols=('lemon', 'coral', 'sky'), sw=0.15, sh=0.21, prop='flower'),
    116: dict(body='black', trim='blue', acc='sky', cols=('sky', 'lgrey', 'white'), sw=0.18, sh=0.24, prop='pens'),
    117: dict(body='cream', trim='brass', acc='brass', cols=('cream', 'lgrey', 'sky'), sw=0.15, sh=0.21, prop='flower'),
    118: dict(body='steel', trim='dark', acc='red', cols=('lemon', 'coral', 'white'), sw=0.16, sh=0.22, prop='pens'),
    14: dict(body='dark', trim='copper', acc='wood', cols=('kraft', 'cream', 'mint'), sw=0.16, sh=0.22, prop='tips'),
    19: dict(body='white', trim='brass', acc='brass', cols=('cream', 'pink', 'lgrey'), sw=0.17, sh=0.23, prop='pens'),
    20: dict(body='black', trim='blue', acc='sky', cols=('sky', 'lgrey', 'white'), sw=0.19, sh=0.25, prop='pens'),
}
NC, NR, PX, PZ = 11, 4, 0.0305, 0.033
KB = Matrix.Translation((0, 0.108, 0.105)) @ Matrix.Rotation(math.radians(9), 4, 'X')      # (sloped to the seller)
OPEN = 0.19


def prop(k):
    p = P()
    if k == 'lighters':
        p.box(-.05, .05, 0, .03, -.03, .03, 'red', .003)
        for i in range(5):
            for j in range(2):
                x, z = -.036 + i * .018, -.013 + j * .026; p.box(x - .006, x + .006, .02, .07, z - .004, z + .004, ['yellow', 'green', 'blue', 'orange', 'pink'][(i + j) % 5], .002, seg=1)
                p.box(x - .005, x + .005, .07, .079, z - .004, z + .004, 'steel')
    elif k in ('straws', 'pens'):
        p.cyl(0, 0, 0, .034, .09, 'glass' if k == 'straws' else 'dark', 18, .038)
        for i in range(9 if k == 'straws' else 5):
            a = i * 2.4; r = .02; M = Matrix.Translation((r * math.cos(a), .05, r * math.sin(a))) @ Matrix.Rotation(.16 * math.cos(a), 4, 'Z').inverted() @ Matrix.Rotation(.16 * math.sin(a), 4, 'X')
            p.cyl(0, 0, 0, .0035, .13 if k == 'straws' else .10, ['red', 'green', 'orange', 'blue', 'dark'][i % 5], 7, M=M)
    elif k == 'napkins':
        p.box(-.06, .06, 0, .1, -.035, .035, 'steel', .006); p.box(-.045, .045, .02, .08, .034, .037, 'dark'); p.box(-.04, .04, .03, .075, .036, .045, 'paper', .003)
    elif k == 'bell':
        p.cyl(0, 0, 0, .045, .008, 'wood', 24); p.cyl(0, .008, 0, .04, .014, 'brass', 24, .038); p.cyl(0, .022, 0, .038, .02, 'brass', 24, .012); p.cyl(0, .042, 0, .006, .012, 'brass', 12)
    elif k == 'flower':
        p.cyl(0, 0, 0, .03, .1, 'glass', 18, .036); p.cyl(0, .02, 0, .003, .15, 'green', 7)
        for i in range(7):
            a = i * math.pi * 2 / 7; p.cyl(.018 * math.cos(a), .165, .018 * math.sin(a), .012, .008, 'pink', 9, .015)
        p.cyl(0, .168, 0, .009, .01, 'yellow', 10)
    else:   # a tip jar
        p.cyl(0, 0, 0, .04, .1, 'glass', 20, .044)
        for i in range(8): p.cyl(.02 * math.cos(i * 2.2), .1 + .002 * (i % 3), .02 * math.sin(i * 2.2), .011, .003, 'coin', 12)
        p.box(-.03, .03, .03, .06, .042, .0445, 'kraft')
    return p


def till(n, v, mat, scr):
    B, T, A = v['body'], v['trim'], v['acc']; p = P(); sw, sh = v['sw'], v['sh']
    # the drawer's housing (open to the seller) on rubber feet
    for x in (-.17, .17):
        for z in (-.17, .15): p.cyl(x, 0, z, .012, .008, 'rubber', 12)
    p.box(-.2, .2, .008, .016, -.2, .19, B); p.box(-.2, .2, .086, .1, -.2, .194, B, .004)
    p.box(-.2, -.19, .012, .092, -.2, .19, B); p.box(.19, .2, .012, .092, -.2, .19, B); p.box(-.2, .2, .012, .092, -.2, -.19, B)
    p.box(-.2, .2, .0995, .1015, .19, .1945, T)
    p.box(-.205, .205, .046, .052, -.206, -.2, T)                                   # (a stripe on the customer's side)
    # the keyboard's console
    p.box(-.176, .176, -.03, .012, -.077, .077, 'dark' if B != 'dark' else 'black', .006, KB)
    p.box(-.1695, .1695, .0118, .0128, -.0675, .0675, 'black', 0, KB)
    # the screen on its stand, leaning back; a small display for the customer behind it
    R = Matrix.Translation((0, .165, -.075)) @ Matrix.Rotation(math.radians(-17), 4, 'X')
    p.box(-.07, .07, .1, .108, -.16, -.05, 'steel', .003); p.cyl(0, .1, -.11, .017, .12, 'steel', 16)
    p.box(-sw - .012, sw + .012, -.012, sh + .012, -.022, 0, B if B not in ('white', 'cream') else 'white', .006, R)
    p.box(-sw - .003, sw + .003, -.003, sh + .003, -.002, .0008, 'black', 0, R)
    p.box(-.075, .075, .06, .16, -.034, -.02, 'dark', .005, R)
    p.box(-.006, .006, sh + .003, sh + .009, 0, .001, A, 0, R)
    s = P(); a, b = -sw, sw
    s.quad(*[(R @ Vector(q))[:] for q in ((a, 0, .0012), (b, 0, .0012), (b, sh, .0012), (a, sh, .0012))], (0, 0, 1, .8))
    s.quad(*[(R @ Vector(q))[:] for q in ((.066, .075, -.0345), (-.066, .075, -.0345), (-.066, .145, -.0345), (.066, .145, -.0345))], (0, .8, .6, 1))
    # the receipt printer, at the seller's right
    p.box(.215, .355, 0, .075, -.17, .02, B, .008); p.box(.219, .351, .07, .118, -.166, -.012, 'dark', .012)
    p.box(.219, .351, .07, .102, -.008, .016, 'dark', .005); p.box(.236, .334, .1, .108, -.0125, -.0095, 'steel'); p.box(.225, .232, .1, .1035, .002, .009, 'ledg')
    r = P()
    for (z0, y0, y1) in ((-.0085, 0, 1),):
        r.quad((.248, y0, z0), (.322, y0, z0), (.322, y1, z0 + .02), (.248, y1, z0 + .02), (*luv(48)[:2], luv(48)[2], luv(48)[3]))
        r.quad((.322, y0, z0 - .0004), (.248, y0, z0 - .0004), (.248, y1, z0 + .0196), (.322, y1, z0 + .0196), (*suv('paper'), *suv('paper')))
    # the card machine, at the seller's left, turned a little to the customer
    C = Matrix.Translation((-.285, 0, -.075)) @ Matrix.Rotation(math.radians(14), 4, 'Y') @ Matrix.Rotation(math.radians(9), 4, 'X')
    p.box(-.044, .044, 0, .03, -.085, .085, 'dark', .009, C); p.box(-.036, .036, .0285, .0315, -.078, -.01, 'black', .001, C, 1)
    p.box(-.03, .03, .012, .02, -.09, -.08, T, 0, C)
    s.quad(*[(C @ Vector(q))[:] for q in ((.031, .0322, -.073), (-.031, .0322, -.073), (-.031, .0322, -.015), (.031, .0322, -.015))][::1], (.62, .82, .98, .98))
    for i in range(3):
        for j in range(4):
            x, z = -.021 + i * .021, .006 + j * .0165; p.box(x - .0075, x + .0075, .029, .0335, z - .0055, z + .0055, ('red', 'yellow', 'green')[2 - i] if j == 3 else 'lgrey', .0015, C, 1)
    # cables, down behind
    for x in (.05, .28): p.cyl(x, .012, -.215, .004, .06, 'black', 8, axis='z')
    k = P(); pts = []; idx = []
    for r_ in range(NR):
        for c in range(NC):
            i = r_ * NC + c; x, z = (c - (NC - 1) / 2) * PX, (r_ - (NR - 1) / 2) * PZ
            num = 7 <= c <= 9
            col = 'white' if num else ('red', 'orange', 'blue', 'green')[r_] if c == 10 else v['cols'][(c // 2) % 3]
            if c == 6: col = 'grey'
            n0 = len(k.bm.verts); k.box(x - .0132, x + .0132, .0128, .0225, z - .0142, z + .0142, col, .0022, KB, 1)
            k.quad(*[(KB @ Vector(q))[:] for q in ((x - .0108, .0227, z + .0118), (x + .0108, .0227, z + .0118), (x + .0108, .0227, z - .0118), (x - .0108, .0227, z - .0118))], luv(i))
            pts.append([round(q, 4) for q in (KB @ Vector((x, .0227, z)))]); idx.append(n0)
    # the drawer: its front, tray, five note bays and the coins
    d = P(); zf = .19
    d.box(-.198, .198, .014, .084, zf, zf + .014, B, .004); d.box(-.05, .05, .058, .066, zf + .013, zf + .02, T, .003); d.cyl(0, .034, zf + .014, .009, .006, 'steel', 14, axis='z')
    d.box(-.186, .186, .018, .022, -.12, zf, 'dark')
    for x in (-.186, -.112, -.038, .036, .11, .184): d.box(x - .0015, x + .0015, .022, .066, -.12, zf, 'dark')
    for z in (-.12, .1, zf - .002): d.box(-.186, .186, .022, .062 if z != .1 else .05, z - .0015, z + .0015, 'dark')
    for i in range(5):
        x = -.149 + i * .074; h = .012 + .006 * ((i * 7) % 4)
        d.box(x - .032, x + .032, .022, .022 + h, -.05, .095, ('note', 'mint', 'coral', 'sky', 'kraft')[i], .001, seg=1)
        for j in range(5): d.cyl(x - .014 + .014 * (j % 3), .024 + .003 * j, .13 + .018 * (j % 2), .0115, .003, 'coin' if i % 2 else 'copper', 12)
    ex = dict(json=json.dumps(dict(keys=pts, open=OPEN, scr=[round(q, 4) for q in (R @ Vector((0, sh * .5, .001)))], slot=[.285, .108, -.01], card=[-.285, .05, -.09])))
    p.done('T%d_body' % n, mat, ex); k.done('T%d_keys' % n, mat); d.done('T%d_drawer' % n, mat); s.done('T%d_screen' % n, scr)
    r.done('T%d_rcpt' % n, mat); prop(v['prop']).done('T%d_prop' % n, mat)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = bpy.data.materials.new('Till'); scr = bpy.data.materials.new('TillScreen')
    for n, v in V.items(): till(n, v, mat, scr)
    c = P(); c.box(.01, .095, -.0008, .0008, -.027, .027, 'navy', .0005, seg=1); c.box(.03, .04, .0008, .0011, -.02, -.008, 'brass'); c.box(.075, .084, .0008, .001, -.027, .027, 'sky'); c.done('H_card', mat)
    c = P(); c.box(-.02, .115, -.0006, .0006, -.034, .034, 'note'); c.box(.03, .065, .0006, .0009, -.017, .017, 'mint'); c.box(-.014, .109, .0006, .0008, .026, .029, 'teal'); c.box(-.014, .109, .0006, .0008, -.029, -.026, 'teal'); c.done('H_note', mat)
    c = P(); c.box(-.045, .105, 0, .009, -.036, .036, 'black', .004); c.box(-.04, .1, .009, .0096, -.0325, .0325, 'sky'); c.box(.03, .09, .0096, .0099, -.026, .026, 'white'); c.box(-.03, .02, .0096, .0099, -.026, .02, 'pink'); c.done('H_phone', mat)
    c = P(); c.box(-.09, .09, -.01, .004, -.06, .06, 'sky', .005); c.box(-.05, .06, .0035, .012, -.05, .02, 'white', .004); c.done('H_cloth', mat)
    c = P(); u = luv(48); c.quad((0, 0, -.037), (0, 0, .037), (.11, .012, .037), (.11, .012, -.037), u); c.quad((0, -.0004, .037), (0, -.0004, -.037), (.11, .0116, -.037), (.11, .0116, .037), (*suv('paper'), *suv('paper'))); c.done('H_slip', mat)
    c = P()
    for i in range(3): c.cyl(.03 + .016 * i, -.001 + .0015 * i, .008 * (i % 2), .0115, .003, 'coin' if i % 2 else 'copper', 12)
    c.done('H_coins', mat)
    bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=True, export_extras=True, export_draco_mesh_compression_enable=False)
    print('tills', os.path.getsize(OUT) // 1024, 'KB', sum(len(o.data.polygons) for o in bpy.data.objects), 'faces')


main()

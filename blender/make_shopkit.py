"""The shops' fixtures for the game's walk-in shops: shelving, fridges, freezers, counters, produce stands, bread
racks, service counters and the cooks' equipment, clothes rails, shoe walls, barbers' chairs, washers, flower
stands, tables and chairs, menu boards, the ceilings' lights and the rest, modelled here and lit by Cycles.

    python make_shopkit.py [--quick] [--only=Name,Name] [--out=path.glb] [--report]   (Blender's bpy module; after shop_labels.js)
    (--only: those modules and the first, the light's unit, to --out; splice them into the kit with splice_kit.py)

Reads city/assets/tex/labels.json (the atlas of shop_labels.js: the products' packaging, price strips, menus,
posters, and swatches of the fixtures' colours and surfaces) and writes city/assets/shopkit.glb.

Each fixture is one mesh whose faces are UV-mapped into the atlas (labels.jpg) and whose light is baked: each one is
set in a lit reference shop (6 x 6 m, 3.1 m high: white walls, a tiled floor, ceiling light panels, the street's
daylight through the window), against its back wall or in its middle, between copies of itself, with stand-in goods
on its shelves, and Cycles bakes the light falling on each corner of each face (diffuse, direct and indirect,
without the surface's own colour) into the vertex colours: the game shows atlas colour x light. The light is in
units of the light on a shelf's front at eye height in the reference shop (1.0), stored / LIGHT_MAX.

The goods are not in the meshes: the game fills each fixture's slots (node extras 'slots': the space for goods, a
box in the fixture's axes, and what goes there) with products of its own, and lights them by the slot's light
probes, also baked here among the stand-in goods: the light on faces turned to the front across the slot's front
(a grid across x and up z), and on faces turned up under the shelf above (a grid across x and in y).

Axes (Blender): x across the fixture, its front facing -y, z up. A wall fixture's back is at y = 0 (it stands in
front of the wall, at y < 0); a free-standing one is centred on the origin. In glTF: x, y up, its front facing +z.
Extras: w, d, h (size), anchor ('wall', 'free', 'ceiling', 'wallhigh'), slots, and the parts' sizes the game needs.
Materials: 'Kit' (the atlas, the vertex colours) and 'KitGlass' (fridge doors, display cases: drawn see-through).
"""
import bpy, bmesh, math, os, sys, json, random, time
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'city', 'assets')
J = json.load(open(os.path.join(ASSETS, 'tex', 'labels.json')))
AW, AH = J['size']
QUICK = '--quick' in sys.argv
ONLY = None
for a in sys.argv:
    if a.startswith('--only='):
        ONLY = set(a[7:].split(','))
LIGHT_MAX = 4.0
# the goods in a slot, by the slot's kind: [the gap at the front (m), the depth, the height (fractions of the slot's)]
FILL = {'*': [0.01, 0.8, 0.8], 'crate': [0.0, 1.0, 0.55], 'freezer': [0.0, 1.0, 0.55], 'stack': [0.0, 1.0, 0.95],
        'top': [0.0, 0.0, 0.0], 'menu': [0.0, 0.0, 0.0], 'tray': [0.0, 1.0, 0.6], 'hang': [0.0, 1.0, 1.0], 'hangr': [0.0, 1.0, 1.0],
        'fold': [0.0, 1.0, 0.5], 'shoes': [0.02, 0.8, 0.5], 'case': [0.0, 1.0, 0.4], 'peg': [0.0, 0.9, 0.9], 'flowers': [0.0, 1.0, 0.9]}
ROOM = dict(w=6.0, d=6.0, h=3.1)
REPORT = {'modules': {}, 'checks': []}


def log(*a):
    print('[kit]', *a, flush=True)


# ---------------------------------------------------------------- the atlas
def R(name):
    """A design's rectangle in UV (u0, v0, u1, v1; v up)."""
    x, y, w, h = J['items'][name]
    return (x / AW, 1 - (y + h) / AH, (x + w) / AW, 1 - y / AH)


class Surf:
    """Where a face's corners fall in the atlas: uv(u, v, Lu, Lv, uc, vc) with u, v in 0..1 across the face (Lu, Lv
    its size in metres; uc, vc the middle of the quad being made, for tiling)."""
    def __init__(self, f):
        self.f = f

    def uv(self, *a):
        return self.f(*a)


def SW(name):
    """A flat colour (the middle of its swatch)."""
    u0, v0, u1, v1 = R('sw:' + name)
    c = ((u0 + u1) / 2, (v0 + v1) / 2)
    return Surf(lambda *a: c)


def TX(name, tile=None, inset=0.03):
    """A surface swatch (wood, steel, tiles...): stretched over the face, or repeated every `tile` metres (the face's
    grid is cut at the tiles' edges, see Kit.grid)."""
    u0, v0, u1, v1 = R('tx:' + name)

    def f(u, v, Lu, Lv, uc, vc):
        if tile:
            iu, iv = math.floor(uc * Lu / tile), math.floor(vc * Lv / tile)
            u, v = (u * Lu - iu * tile) / tile, (v * Lv - iv * tile) / tile
        return (u0 + (u1 - u0) * (inset + (1 - 2 * inset) * u), v0 + (v1 - v0) * (inset + (1 - 2 * inset) * v))
    s = Surf(f)
    s.tile = tile
    return s


def LB(name, a=0.0, b=1.0, c=0.0, d=1.0):
    """A design, or the part of it from u = a to b, v = c to d."""
    u0, v0, u1, v1 = R(name)
    return Surf(lambda u, v, *r: (u0 + (u1 - u0) * (a + (b - a) * u), v0 + (v1 - v0) * (c + (d - c) * v)))


def pick(kind, rnd):
    return rnd.choice(J['kinds'][kind])


# ---------------------------------------------------------------- a fixture's mesh
class Kit:
    """A fixture being made: faces in bmesh with UVs, glass faces (material 1), glowing faces (their light set, not
    baked: lit signs, light panels, fridge lights), and slots for the goods."""
    def __init__(self, name, anchor, w, d, h, **extras):
        self.name, self.anchor = name, anchor
        self.bm = bmesh.new()
        self.uvl = self.bm.loops.layers.uv.new('UVMap')
        self.glow = self.bm.faces.layers.float.new('glow')     # (> 0: a lit face, its light; < 0: a face whose light is fixed at -glow)
        self.slots = []
        self.extras = dict(w=w, d=d, h=h, anchor=anchor, **extras)
        self.stand_ins = []       # (box) stand-in goods for the bake

    def grid(self, O, U, V, surf, res=None, glass=False, glow=0.0, smooth=False):
        """A flat rectangle from corner O along U and V (vectors), its normal U x V, cut into a grid of quads no
        bigger than res (for the baked light), and at the tiles' edges of a tiled surface."""
        O, U, V = Vector(O), Vector(U), Vector(V)
        Lu, Lv = U.length, V.length
        if Lu < 1e-6 or Lv < 1e-6:
            return
        cu, cv = [0.0, 1.0], [0.0, 1.0]
        if res:
            nu, nv = max(1, math.ceil(Lu / res - 1e-6)), max(1, math.ceil(Lv / res - 1e-6))
            cu, cv = [i / nu for i in range(nu + 1)], [j / nv for j in range(nv + 1)]
        tile = getattr(surf, 'tile', None)
        if tile:
            cu = sorted(set([round(c, 6) for c in cu] + [round(k * tile / Lu, 6) for k in range(1, int(Lu / tile) + 1) if k * tile < Lu - 1e-4]))
            cv = sorted(set([round(c, 6) for c in cv] + [round(k * tile / Lv, 6) for k in range(1, int(Lv / tile) + 1) if k * tile < Lv - 1e-4]))
        vs = [[self.bm.verts.new(O + U * a + V * b) for b in cv] for a in cu]
        for i in range(len(cu) - 1):
            for j in range(len(cv) - 1):
                f = self.bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
                uc, vc = (cu[i] + cu[i + 1]) / 2, (cv[j] + cv[j + 1]) / 2
                for l, (a, b) in zip(f.loops, ((cu[i], cv[j]), (cu[i + 1], cv[j]), (cu[i + 1], cv[j + 1]), (cu[i], cv[j + 1]))):
                    l[self.uvl].uv = surf.uv(a, b, Lu, Lv, uc, vc)
                f.material_index = 1 if glass else 0
                f[self.glow] = glow
                f.smooth = smooth

    def box(self, a, b, surf, res=None, skip=(), glass=False, glow=0.0, faces=None):
        """An axis-aligned box from corner a to b; surf for all faces, or faces={'-y': surf, ...} per face."""
        (x0, y0, z0), (x1, y1, z1) = [min(p, q) for p, q in zip(a, b)], [max(p, q) for p, q in zip(a, b)]
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        F = {'-y': ((x0, y0, z0), (dx, 0, 0), (0, 0, dz)), '+y': ((x1, y1, z0), (-dx, 0, 0), (0, 0, dz)),
             '-x': ((x0, y1, z0), (0, -dy, 0), (0, 0, dz)), '+x': ((x1, y0, z0), (0, dy, 0), (0, 0, dz)),
             '+z': ((x0, y0, z1), (dx, 0, 0), (0, dy, 0)), '-z': ((x0, y1, z0), (dx, 0, 0), (0, -dy, 0))}
        for k, (O, U, V) in F.items():
            if k in skip:
                continue
            s = (faces or {}).get(k, surf)
            if s is None:
                continue
            g = glow.get(k, 0.0) if isinstance(glow, dict) else glow
            self.grid(O, U, V, s, res, glass, g)

    def quad(self, p0, p1, p3, surf, res=None, glass=False, glow=0.0):
        """A rectangle with corners p0 (its bottom left), p1 (bottom right), p3 (top left)."""
        p0 = Vector(p0)
        self.grid(p0, Vector(p1) - p0, Vector(p3) - p0, surf, res, glass, glow)

    def face(self, pts, surf, glass=False, glow=0.0):
        """A flat polygon (its corners in order; its normal by the right hand), the surface over its bounds."""
        P = [Vector(p) for p in pts]
        f = self.bm.faces.new([self.bm.verts.new(p) for p in P])
        U = (P[1] - P[0]).normalized()
        n = (P[1] - P[0]).cross(P[2] - P[0]).normalized()
        V = n.cross(U)
        us, vs = [(p - P[0]).dot(U) for p in P], [(p - P[0]).dot(V) for p in P]
        u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
        for l, a, b in zip(f.loops, us, vs):
            l[self.uvl].uv = surf.uv((a - u0) / max(u1 - u0, 1e-6), (b - v0) / max(v1 - v0, 1e-6), u1 - u0, v1 - v0, 0.5, 0.5)
        f.material_index = 1 if glass else 0
        f[self.glow] = glow
        f.smooth = False

    def ring(self, c, r0, r1, surf, n=16, plane='y'):
        """A flat ring (a door's rim) facing -y (plane 'y') or +z (plane 'z') about c."""
        c = Vector(c)
        for i in range(n):
            t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            if plane == 'y':
                q = [c + Vector((r * math.cos(t), 0, r * math.sin(t))) for r, t in ((r0, t0), (r1, t0), (r1, t1), (r0, t1))]
            else:
                q = [c + Vector((r * math.cos(t), r * math.sin(t), 0)) for r, t in ((r0, t0), (r0, t1), (r1, t1), (r1, t0))]
            self.face(q if plane == 'y' else q[::-1], surf)

    def disc(self, c, r, surf, n=16, plane='y', glow=0.0):
        """A flat disc facing -y (plane 'y') or +z."""
        c = Vector(c)
        pts = [c + (Vector((r * math.cos(2 * math.pi * i / n), 0, r * math.sin(2 * math.pi * i / n))) if plane == 'y' else
                    Vector((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), 0))) for i in range(n)]
        self.face(pts, surf, glow=glow)

    def lathe(self, prof, surf, segs=16, at=(0, 0, 0), cap_surf=None, axis='z', smooth=True, sx=1.0, sy=1.0):
        """Revolve a profile [(r, z), ...] about z (or y, x), u round, v along the profile (by length); the ends
        closed when r = 0 there."""
        at = Vector(at)
        L = [0.0]
        for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
            L.append(L[-1] + math.hypot(r1 - r0, z1 - z0))
        tot = L[-1] or 1.0

        rot = None if axis == 'z' else (Matrix.Rotation(-math.pi / 2, 3, 'X') if axis == 'y' else Matrix.Rotation(math.pi / 2, 3, 'Y'))

        def P(r, z, i):
            t = 2 * math.pi * i / segs
            p = Vector((r * math.cos(t) * sx, r * math.sin(t) * sy, z))
            return at + (rot @ p if rot else p)
        # (the profile from the bottom up: the faces turn outwards; r = 0 at an end: a single vertex there)
        rings = [[self.bm.verts.new(P(r, z, 0))] if r < 1e-7 else [self.bm.verts.new(P(r, z, i)) for i in range(segs)] for r, z in prof]
        for k in range(len(prof) - 1):
            A, B = rings[k], rings[k + 1]
            for i in range(segs):
                i1 = (i + 1) % segs
                if len(A) == 1 and len(B) == 1:
                    continue
                if len(A) == 1:
                    vs, uvs = (A[0], B[i1], B[i]), ((i / segs, L[k] / tot), ((i + 1) / segs, L[k + 1] / tot), (i / segs, L[k + 1] / tot))
                elif len(B) == 1:
                    vs, uvs = (A[i], A[i1], B[0]), ((i / segs, L[k] / tot), ((i + 1) / segs, L[k] / tot), ((i + 0.5) / segs, L[k + 1] / tot))
                else:
                    vs = (A[i], A[i1], B[i1], B[i])
                    uvs = ((i / segs, L[k] / tot), ((i + 1) / segs, L[k] / tot), ((i + 1) / segs, L[k + 1] / tot), (i / segs, L[k + 1] / tot))
                f = self.bm.faces.new(vs)
                for l, (a, b) in zip(f.loops, uvs):
                    l[self.uvl].uv = (cap_surf if cap_surf and (len(A) == 1 or len(B) == 1) else surf).uv(a, b, 1, 1, a, b)
                f.smooth = smooth and len(A) > 1 and len(B) > 1
                f[self.glow] = 0.0

    def cyl(self, c, r, z0, z1, side, cap=None, segs=16, axis='z', smooth=True):
        """A closed cylinder (cap faces flat)."""
        self.lathe([(0, z0), (r, z0), (r, z1), (0, z1)], side, segs, c, cap_surf=cap or side, axis=axis, smooth=smooth)

    def slot(self, kind, a, b, front='-y', **kw):
        """Space for goods: kind, the box from a to b (fixture axes), the side they face, and how the goods fill it
        ('fill': the gap at the front, the depth and the height they take, as fractions of the slot's; the game's
        products keep to it, and the bake's stand-in goods are that box, so the baked shadows fit the goods)."""
        s = dict(k=kind, b=[round(v, 4) for v in list(a) + list(b)], f=front, fill=list(FILL.get(kind, FILL['*'])), **kw)
        self.slots.append(s)
        return s

    def stand_in(self, a, b):
        self.stand_ins.append((a, b))


# ---------------------------------------------------------------- the surfaces of the fixtures
S = {k: SW(k) for k in ('pink', 'purple', 'skin', 'cape', 'towel', 'water', 'copper', 'leaf', 'stem', 'tileg', 'mint', 'sky',
                         'khaki', 'jean', 'mustard', 'lilac', 'coral', 'olive', 'meat', 'crust', 'lemon', 'orangef', 'white', 'offwhite', 'grey', 'midgrey', 'dark', 'black', 'chrome', 'steel', 'red', 'blue', 'green', 'yellow',
                         'orange', 'fridgein', 'lightpanel', 'screen', 'gold', 'silver', 'rubber', 'cream', 'beige', 'brown', 'woodlight',
                         'wooddark', 'mirror', 'marble', 'tilew', 'teal', 'glassdark', 'navy', 'maroon', 'terra', 'concrete', 'soil')}
T = {k: TX(k) for k in ('wood', 'wooddk', 'brushed', 'floor', 'terrazzo', 'mosaic', 'crate', 'pegboard', 'slatwall', 'fabric',
                         'stripes', 'checks', 'denim', 'menuboard')}
GLASS = SW('glassdark')


def price_strip(K, x0, x1, y, z, h, rnd, n=None):
    """A shelf's price channel: price labels along it, the strip between them (y: its front)."""
    K.box((x0, y, z), (x1, y + 0.02, z + h), S['offwhite'], skip=('+y',))
    n = n or max(1, int((x1 - x0) / 0.24))
    for i in range(n):
        cx = x0 + (x1 - x0) * (i + 0.5) / n + rnd.uniform(-0.03, 0.03)
        w = 0.075
        K.quad((cx - w / 2, y - 0.001, z + 0.004), (cx + w / 2, y - 0.001, z + 0.004), (cx - w / 2, y - 0.001, z + h - 0.004), LB(pick('price', rnd)))


# ---------------------------------------------------------------- fixtures
def shelf_wall(name, w=1.0, d=0.45, h=2.1, levels=(0.14, 0.52, 0.9, 1.28, 1.66), body='white', seed=1, goods='dry'):
    """A wall shelving bay: back panel, uprights (half a post at each side: bays side by side share their posts),
    a plinth with its kick plate, shelves with price channels, a top cap."""
    rnd = random.Random(seed)
    K = Kit(name, 'wall', w, d, h, goods=goods, row=True)
    hw = w / 2
    body_s = S[body]
    K.box((-hw, -0.03, 0.0), (hw, 0.0, h), body_s, res=0.1, skip=('+y', '-x', '+x'))                # back panel
    for sx in (-1, 1):                                                                              # uprights
        x0 = sx * hw - (0.0125 if sx > 0 else -0.0125)
        K.box((min(x0, sx * hw), -d + 0.02, 0.0), (max(x0, sx * hw), -0.03, h), S['grey'], res=0.15)
    K.box((-hw, -d + 0.01, 0.0), (hw, -0.03, levels[0] - 0.02), S['dark'], res=0.1, skip=('-z', '+y', '-x', '+x'))  # plinth, kick plate
    for i, z in enumerate(levels):                                                                  # shelves
        top = levels[i + 1] if i + 1 < len(levels) else h - 0.12
        K.box((-hw + 0.0125, -d + 0.03, z - 0.022), (hw - 0.0125, -0.03, z), body_s, res=0.1)
        price_strip(K, -hw + 0.0125, hw - 0.0125, -d + 0.005, z - 0.04, 0.042, rnd)
        K.slot('shelf', (-hw + 0.015, -d + 0.035, z), (hw - 0.015, -0.035, top - 0.025), goods=goods, n=i)
    K.box((-hw, -0.3, h - 0.025), (hw, 0.0, h), body_s, res=0.1, skip=('-x', '+x'))                 # top cap
    return K


def gondola(name, w=1.0, d=0.9, h=1.45, levels=(0.14, 0.5, 0.86, 1.22), seed=2, goods=('dry', 'snack')):
    """A double-sided aisle shelving section (the middle of the shop): a centre panel, shelves both sides."""
    rnd = random.Random(seed)
    K = Kit(name, 'free', w, d, h, goods=list(goods), row=True)
    hw, hd = w / 2, d / 2
    K.box((-hw, -0.025, 0), (hw, 0.025, h - 0.02), S['white'], res=0.1, skip=('-x', '+x', '+z'))
    for sx in (-1, 1):
        K.box((sx * hw - (0.0125 if sx > 0 else -0.0125), -hd + 0.02, 0), (sx * hw, hd - 0.02, h), S['grey'], res=0.15)
    for side, g in ((-1, goods[0]), (1, goods[1])):
        y0, y1 = (-hd + 0.01, -0.025) if side < 0 else (0.025, hd - 0.01)
        K.box((-hw, y0, 0), (hw, y1, levels[0] - 0.02), S['dark'], res=0.1, skip=('-z', '-x', '+x'))
        for i, z in enumerate(levels):
            top = levels[i + 1] if i + 1 < len(levels) else h + 0.25
            a, b = (-hd + 0.03, -0.025) if side < 0 else (0.025, hd - 0.03)
            K.box((-hw + 0.0125, a, z - 0.022), (hw - 0.0125, b, z), S['white'], res=0.1)
            if side < 0:
                price_strip(K, -hw + 0.0125, hw - 0.0125, -hd + 0.005, z - 0.04, 0.042, rnd)
                K.slot('shelf', (-hw + 0.015, -hd + 0.035, z), (hw - 0.015, -0.03, top - 0.025), goods=g, n=i)
            else:                                                       # (the back side's price channel faces +y)
                K.box((-hw + 0.0125, hd - 0.025, z - 0.04), (hw - 0.0125, hd - 0.005, z + 0.002), S['offwhite'], skip=('-y',))
                n = 4
                for k in range(n):
                    cx = -hw + w * (k + 0.5) / n
                    K.quad((cx + 0.0375, hd - 0.004, z - 0.036), (cx - 0.0375, hd - 0.004, z - 0.036), (cx + 0.0375, hd - 0.004, z - 0.002), LB(pick('price', rnd)))
                K.slot('shelf', (-hw + 0.015, 0.03, z), (hw - 0.015, hd - 0.035, top - 0.025), front='+y', goods=g, n=i)
    K.box((-hw + 0.0125, -0.06, h - 0.02), (hw - 0.0125, 0.06, h), S['grey'], skip=('-x', '+x'))
    return K


def gondola_end(name, w=0.9, d=0.45, h=1.45, levels=(0.14, 0.5, 0.86), seed=3, goods='snack'):
    """An aisle's end cap: shelves facing out of the aisle's end (a wall bay, smaller, standing free)."""
    K = shelf_wall(name, w, d, h, levels, seed=seed, goods=goods)
    K.anchor = K.extras['anchor'] = 'end'
    K.extras['row'] = False
    return K


def fridge(name, w=0.75, d=0.72, h=2.05, body='black', seed=4, goods='drinks'):
    """A glass-door drinks fridge: its cabinet, the lit inside (white liner, wire shelves, LED strips at the door's
    sides), the glass door in its frame with a handle, a lit header with a brand on it."""
    rnd = random.Random(seed)
    K = Kit(name, 'wall', w, d, h, goods=goods)
    hw = w / 2
    bs = S[body]
    K.box((-hw, -d, 0.0), (hw, 0.0, 0.12), S['black'], skip=('+y', '-z', '+z'))                    # base, its grille
    K.box((-hw, -d + 0.04, 0.12), (-hw + 0.04, 0.0, h - 0.22), bs, res=0.2, skip=('+y', '+x', '-z', '+z'))   # sides
    K.box((hw - 0.04, -d + 0.04, 0.12), (hw, 0.0, h - 0.22), bs, res=0.2, skip=('+y', '-x', '-z', '+z'))
    K.box((-hw, -d + 0.01, h - 0.22), (hw, 0.0, h), bs, skip=('+y', '-z'), faces={'-y': LB(pick('can', rnd), 0.5, 1.0, 0.1, 0.9)}, glow={'-y': 2.2})  # lit header
    # its back (seen where it stands free, its back to a shop's kitchen; baked against the wall it would be black:
    # its light fixed, a room's middle's)
    K.box((-hw, -0.012, 0.0), (hw, 0.0, h), S['midgrey'], skip=('-x', '+x', '-y', '-z', '+z'), glow=-0.5)
    ix0, ix1, iy0, iz0, iz1 = -hw + 0.04, hw - 0.04, -d + 0.07, 0.12, h - 0.22
    K.box((ix0, -0.06, iz0), (ix1, -0.04, iz1), S['fridgein'], res=0.08, skip=('+y',))              # liner: back
    K.grid((ix0, iy0, iz0), (0, -0.04 - iy0, 0), (0, 0, iz1 - iz0), S['fridgein'], res=0.08)        # left liner (faces +x)
    K.grid((ix1, -0.04, iz0), (0, iy0 + 0.04, 0), (0, 0, iz1 - iz0), S['fridgein'], res=0.08)       # right liner (faces -x)
    K.grid((ix0, -0.04, iz1), (ix1 - ix0, 0, 0), (0, iy0 + 0.04, 0), S['fridgein'], res=0.08)       # ceiling (faces -z)
    K.grid((ix0, iy0, iz0), (ix1 - ix0, 0, 0), (0, -0.04 - iy0, 0), S['fridgein'], res=0.08)        # floor (faces +z)
    for sx in (-1, 1):                                                                              # LED strips
        x = sx * (hw - 0.045)
        K.box((x - 0.006, iy0, iz0 + 0.05), (x + 0.006, iy0 + 0.012, iz1 - 0.05), S['lightpanel'], glow=3.5)
    levels = [0.14, 0.5, 0.86, 1.22, 1.55]
    for i, z in enumerate(levels):
        top = levels[i + 1] if i + 1 < len(levels) else iz1
        if i > 0:
            K.box((ix0, iy0 + 0.02, z - 0.012), (ix1, -0.06, z), S['steel'], res=0.12)           # wire shelf (a grey plate)
            K.box((ix0, iy0 + 0.01, z - 0.012), (ix1, iy0 + 0.03, z + 0.03), S['white'])            # its price rail
        K.slot('fridge', (ix0 + 0.01, iy0 + 0.04, z), (ix1 - 0.01, -0.065, top - 0.02), goods=goods, n=i)
    # the door: frame round the glass, the glass, a handle
    fy = -d
    K.box((-hw, fy - 0.03, 0.12), (hw, fy + 0.04, 0.16), bs, skip=('+y',))
    K.box((-hw, fy - 0.03, h - 0.26), (hw, fy + 0.04, h - 0.22), bs, skip=('+y',))
    K.box((-hw, fy - 0.03, 0.16), (-hw + 0.05, fy + 0.04, h - 0.26), bs, skip=('+y',))
    K.box((hw - 0.05, fy - 0.03, 0.16), (hw, fy + 0.04, h - 0.26), bs, skip=('+y',))
    K.quad((-hw + 0.05, fy, 0.16), (hw - 0.05, fy, 0.16), (-hw + 0.05, fy, h - 0.26), GLASS, glass=True)
    K.box((hw - 0.1, fy - 0.07, 0.75), (hw - 0.075, fy - 0.03, 1.45), S['chrome'])                 # handle
    for z in (0.78, 1.42):
        K.box((hw - 0.095, fy - 0.05, z - 0.012), (hw - 0.08, fy - 0.03, z + 0.012), S['chrome'])
    K.extras['door'] = [round(-hw, 3), round(hw, 3), round(fy, 3)]
    return K


def freezer(name, w=1.2, d=0.72, h=0.86, seed=5):
    """An ice cream chest freezer: white cabinet with a printed front, a rim, sliding glass lids over a basket of
    ice cream boxes and bars."""
    rnd = random.Random(seed)
    K = Kit(name, 'free', w, d, h, goods='ice')
    hw, hd = w / 2, d / 2
    K.box((-hw, -hd, 0.06), (hw, hd, h - 0.06), S['white'], res=0.15, skip=('+z',),
          faces={'-y': LB(pick('ice', rnd), 0.05, 0.95, 0.1, 0.9)})
    K.box((-hw + 0.03, -hd + 0.03, 0.0), (hw - 0.03, hd - 0.03, 0.06), S['black'], skip=('-z',))    # plinth
    for (a, b) in (((-hw, -hd), (hw, -hd + 0.06)), ((-hw, hd - 0.06), (hw, hd)), ((-hw, -hd + 0.06), (-hw + 0.06, hd - 0.06)),
                   ((hw - 0.06, -hd + 0.06), (hw, hd - 0.06))):
        K.box((a[0], a[1], h - 0.06), (b[0], b[1], h), S['grey'], skip=('-z',), res=0.2)              # the rim round the opening
    ih = 0.32
    z0 = h - ih
    K.grid((-hw + 0.06, -hd + 0.06, z0), (w - 0.12, 0, 0), (0, d - 0.12, 0), S['fridgein'], res=0.1)   # basket floor (faces up)
    K.grid((hw - 0.06, -hd + 0.06, z0), (-(w - 0.12), 0, 0), (0, 0, ih - 0.06), S['fridgein'], res=0.1)   # inner walls, facing in
    K.grid((-hw + 0.06, hd - 0.06, z0), (w - 0.12, 0, 0), (0, 0, ih - 0.06), S['fridgein'], res=0.1)
    K.grid((-hw + 0.06, -hd + 0.06, z0), (0, d - 0.12, 0), (0, 0, ih - 0.06), S['fridgein'], res=0.1)
    K.grid((hw - 0.06, hd - 0.06, z0), (0, -(d - 0.12), 0), (0, 0, ih - 0.06), S['fridgein'], res=0.1)
    K.quad((-hw + 0.06, -hd + 0.06, h + 0.005), (0.0, -hd + 0.06, h + 0.005), (-hw + 0.06, hd - 0.06, h + 0.005), GLASS, glass=True)
    K.quad((0.0, -hd + 0.06, h + 0.02), (hw - 0.06, -hd + 0.06, h + 0.02), (0.0, hd - 0.06, h + 0.02), GLASS, glass=True)
    K.slot('freezer', (-hw + 0.07, -hd + 0.07, h - ih + 0.005), (hw - 0.07, hd - 0.07, h - 0.08), front='+z', goods='ice')
    return K


def counter(name, w=1.6, d=0.62, h=1.0, seed=6, front='woodlight', racks=True):
    """The checkout counter: a front panel (laminate), a top, the register (its drawer, keys, a screen turned to the
    shopkeeper and a small one to the customer), a card terminal, a tray of sweets and gum at the front."""
    rnd = random.Random(seed)
    K = Kit(name, 'free', w, d, h, keeper=[0.0, 0.55])
    hw, hd = w / 2, d / 2
    K.box((-hw, -hd, 0.0), (hw, hd - 0.05, h - 0.04), S[front] if front in S else T['wood'], res=0.15, skip=('-z',),
          faces={'-y': T['wood'] if front == 'woodlight' else S[front]})
    K.box((-hw - 0.03, -hd - 0.04, h - 0.04), (hw + 0.03, hd, h), S['beige'], res=0.2)              # top
    K.box((-hw + 0.002, -hd - 0.005, 0.0), (hw - 0.002, -hd + 0.02, 0.1), S['dark'], skip=('-z', '+y', '-x', '+x'))   # kick
    # the register: drawer box, a keyboard, a screen on a stand turned to the shopkeeper (+y)
    rx = 0.25
    K.box((rx - 0.2, 0.0, h), (rx + 0.2, 0.38, h + 0.1), S['black'])
    K.box((rx - 0.17, 0.14, h + 0.1), (rx + 0.17, 0.32, h + 0.13), S['dark'])
    K.box((rx - 0.03, 0.05, h + 0.1), (rx + 0.03, 0.09, h + 0.3), S['black'])
    K.box((rx - 0.17, 0.02, h + 0.26), (rx + 0.17, 0.05, h + 0.48), S['black'], faces={'+y': S['screen']}, glow={'+y': 1.6})
    K.box((rx - 0.08, -0.02, h + 0.2), (rx + 0.08, 0.02, h + 0.3), S['black'], faces={'-y': S['screen']}, glow={'-y': 1.2})
    # card terminal
    K.box((-0.1, -0.12, h), (0.0, 0.08, h + 0.04), S['dark'])
    K.box((-0.09, -0.11, h + 0.04), (-0.01, 0.07, h + 0.05), S['black'], faces={'+z': S['screen']}, glow={'+z': 0.8})
    # a tiered tray of sweets at the front edge
    for k in range(3 if racks else 0):
        z0 = h + k * 0.06
        K.box((-hw + 0.05, -hd + 0.02 + k * 0.07, z0), (-0.25, -hd + 0.09 + k * 0.07, z0 + 0.06), S['white'])
        K.slot('rack', (-hw + 0.06, -hd + 0.02 + k * 0.07, z0 + 0.06), (-0.26, -hd + 0.09 + k * 0.07, z0 + 0.06 + 0.12), goods='sweets', n=k)
    K.slot('top', (0.42, -hd + 0.05, h), (hw - 0.02, hd - 0.05, h + 0.25), goods='countertop')
    return K


def produce(name, w=1.3, d=0.85, h=0.95, seed=7):
    """A greengrocer's stand: three tiers of wooden crates sloping to the front, full of fruit and vegetables,
    with price cards on sticks."""
    rnd = random.Random(seed)
    K = Kit(name, 'free', w, d, h)
    hw, hd = w / 2, d / 2
    # the stand: a stepped frame
    for k in range(3):
        y0 = -hd + k * d / 3
        z = 0.25 + k * 0.25
        K.box((-hw, y0, 0), (hw, y0 + d / 3, z - 0.02), T['wooddk'], res=0.2, skip=('-z',))
        n = 3
        for i in range(n):
            x0 = -hw + w * i / n + 0.01
            x1 = -hw + w * (i + 1) / n - 0.01
            cy0, cy1 = y0 + 0.01, y0 + d / 3 - 0.01
            ch = 0.13
            K.box((x0, cy0, z - 0.02), (x1, cy1, z), T['crate'])                                    # crate bottom
            for (a, b) in (((x0, cy0), (x1, cy0 + 0.012)), ((x0, cy1 - 0.012), (x1, cy1)), ((x0, cy0 + 0.012), (x0 + 0.012, cy1 - 0.012)),
                           ((x1 - 0.012, cy0 + 0.012), (x1, cy1 - 0.012))):
                K.box((a[0], a[1], z), (b[0], b[1], z + ch), T['crate'])                              # crate sides
            K.slot('crate', (x0 + 0.015, cy0 + 0.015, z), (x1 - 0.015, cy1 - 0.015, z + ch + 0.06), front='+z', n=k * n + i)
            # a price card on a stick
            px = x0 + 0.05
            K.box((px - 0.003, cy0 - 0.004, z + 0.02), (px + 0.003, cy0 + 0.002, z + ch + 0.12), S['woodlight'])
            K.quad((px - 0.05, cy0 - 0.006, z + ch + 0.1), (px + 0.05, cy0 - 0.006, z + ch + 0.1), (px - 0.05, cy0 - 0.006, z + ch + 0.142), LB(pick('price', rnd)))
    return K


def bread_rack(name, w=0.8, d=0.45, h=1.65, seed=8):
    """A bakery's wire rack: four sloping shelves of bread, and pitas in bags."""
    K = Kit(name, 'wall', w, d, h)
    hw = w / 2
    for sx in (-1, 1):
        for y in (-d + 0.03, -0.03):
            K.box((sx * hw - 0.015, y - 0.015, 0), (sx * hw + 0.015, y + 0.015, h), S['chrome'])
    for i, z in enumerate((0.2, 0.55, 0.9, 1.25)):
        K.box((-hw, -d + 0.03, z - 0.012), (hw, -0.03, z), S['chrome'], res=0.15)
        K.box((-hw, -d + 0.015, z), (hw, -d + 0.03, z + 0.05), S['chrome'])
        K.slot('bread', (-hw + 0.02, -d + 0.04, z), (hw - 0.02, -0.04, z + 0.3), n=i)
    return K


def water_stack(name, w=0.8, d=0.6, seed=9):
    """Packs of bottled water stacked on a low base."""
    K = Kit(name, 'free', w, d, 0.85)
    K.box((-w / 2, -d / 2, 0), (w / 2, d / 2, 0.1), T['wood'], skip=('-z',))
    K.slot('stack', (-w / 2 + 0.01, -d / 2 + 0.01, 0.1), (w / 2 - 0.01, d / 2 - 0.01, 0.85), front='-y')
    return K


def light_panel(name, w=0.6, d=0.6):
    """A ceiling light panel (its face down, glowing) in its frame. Its origin at the ceiling."""
    K = Kit(name, 'ceiling', w, d, 0.04)
    K.box((-w / 2, -d / 2, -0.04), (w / 2, d / 2, 0.0), S['white'], skip=('+z',), faces={'-z': S['lightpanel']}, glow={'-z': 3.8})
    return K


def ac_unit(name):
    """A split air conditioner high on a wall: its body, the louvre, a pipe cover going up."""
    K = Kit(name, 'wallhigh', 0.9, 0.22, 0.3)
    K.box((-0.45, -0.22, 0.0), (0.45, 0.0, 0.3), S['white'], skip=('+y',), res=0.15)
    K.box((-0.4, -0.225, 0.03), (0.4, -0.2, 0.08), S['grey'])
    K.box((0.47, -0.06, 0.1), (0.53, 0.0, 0.6), S['white'], skip=('+y',))
    return K


def cctv(name):
    """A security camera on a bracket, high in a corner."""
    K = Kit(name, 'wallhigh', 0.12, 0.3, 0.15)
    K.box((-0.04, -0.02, 0.05), (0.04, 0.0, 0.15), S['white'], skip=('+y',))
    K.box((-0.012, -0.12, 0.09), (0.012, -0.02, 0.11), S['white'])
    K.box((-0.045, -0.3, 0.05), (0.045, -0.1, 0.13), S['white'], faces={'-y': S['black']})
    return K


def extinguisher(name):
    """A fire extinguisher on the wall."""
    K = Kit(name, 'wall', 0.2, 0.18, 0.75)
    K.cyl((0, -0.09, 0.2), 0.075, 0.0, 0.42, S['red'], segs=12)
    K.box((-0.02, -0.1, 0.62), (0.02, -0.07, 0.7), S['black'])
    K.box((-0.04, -0.02, 0.35), (0.04, 0.0, 0.5), S['dark'], skip=('+y',))
    return K


# ---------------------------------------------------------------- food: the display counter, the kitchen behind it
def serve_counter(name, w=1.8, d=0.9, front='steel', goods='salads'):
    """A glass display counter (salads and falafel, pastries, cakes, ice cream, sushi): its cabinet, a lit deck of
    trays under a sloping glass front and a glass top, the server's worktop behind."""
    K = Kit(name, 'free', w, d, 1.3, goods=goods, keeper=[0.0, 0.75])
    hw, hd = w / 2, d / 2
    dz, gz = 0.86, 1.26                                     # the deck, the glass's top
    yf, yt, yb = -hd + 0.03, -hd + 0.3, hd - 0.32           # the glass's foot, the top's front edge, the case's back
    fr = T['wood'] if front == 'wood' else S[front]
    K.box((-hw, yf, 0.1), (hw, yb, dz), S['steel'], res=0.2, skip=('-z', '+y'), faces={'-y': fr, '+z': S['white']})   # cabinet, deck
    K.box((-hw + 0.03, yf + 0.03, 0.0), (hw - 0.03, yb - 0.03, 0.1), S['dark'], skip=('-z', '+z'))                      # plinth
    K.quad((-hw + 0.015, yf, dz), (hw - 0.015, yf, dz), (-hw + 0.015, yt, gz), GLASS, glass=True)                       # sloping front
    K.quad((-hw + 0.015, yt, gz), (hw - 0.015, yt, gz), (-hw + 0.015, yb, gz), GLASS, glass=True)                       # top
    K.face([(-hw, yb, dz), (-hw, yf, dz), (-hw, yt, gz), (-hw, yb, gz)], GLASS, glass=True)                              # ends
    K.face([(hw, yf, dz), (hw, yb, dz), (hw, yb, gz), (hw, yt, gz)], GLASS, glass=True)
    for (a, b) in (((-hw, yt - 0.012, gz - 0.012), (hw, yt + 0.012, gz + 0.004)), ((-hw, yb - 0.012, gz - 0.012), (hw, yb + 0.012, gz + 0.004)),
                   ((-hw, yf - 0.012, dz - 0.02), (hw, yf + 0.012, dz + 0.012))):
        K.box(a, b, S['chrome'])                                                                                          # rails
    for sx in (-1, 1):
        K.box((sx * hw - 0.008, yb - 0.01, dz), (sx * hw + 0.008, yb + 0.01, gz), S['chrome'])                           # posts
    K.box((-hw + 0.05, yb - 0.05, gz - 0.035), (hw - 0.05, yb - 0.012, gz - 0.012), S['lightpanel'], glow=3.0)           # the case's light
    # the server's side: a worktop a little lower, its cupboard
    K.box((-hw, yb, 0.0), (hw, hd, 0.82), S['steel'], res=0.2, skip=('-z', '-y'))
    K.box((-hw, yb - 0.005, 0.82), (hw, hd, 0.85), T['brushed'], res=0.25, skip=('-y',))
    K.slot('tray', (-hw + 0.05, yf + 0.06, dz), (hw - 0.05, yb - 0.04, dz + 0.14), front='+z', goods=goods)
    return K


def back_counter(name, w=2.0, d=0.65, goods='deli', shelf=True):
    """The kitchen's worktop against the back wall: steel cupboards with doors, a brushed top, a tiled splashback,
    a shelf of stock above (the machines stand on the top: fixtures of their own)."""
    K = Kit(name, 'wall', w, d, 2.0, goods=goods, row=True)
    hw, h = w / 2, 0.9
    K.box((-hw, -d + 0.03, 0.1), (hw, 0.0, h - 0.04), S['steel'], res=0.2, skip=('+y', '+z'))
    K.box((-hw + 0.02, -d + 0.06, 0.0), (hw - 0.02, -0.02, 0.1), S['dark'], skip=('-z', '+y', '+z'))
    n = max(1, round(w / 0.5))
    for i in range(n):
        x0 = -hw + w * i / n
        if i:
            K.box((x0 - 0.003, -d + 0.026, 0.13), (x0 + 0.003, -d + 0.03, h - 0.07), S['dark'], skip=('+y',))
        K.box((x0 + w / n - 0.06, -d + 0.0, 0.62), (x0 + w / n - 0.045, -d + 0.03, 0.78), S['chrome'], skip=('+y',))
    K.box((-hw, -d, h - 0.04), (hw, 0.0, h), T['brushed'], res=0.25, skip=('+y',))
    K.quad((-hw, -0.004, h), (hw, -0.004, h), (-hw, -0.004, 1.55), S['tilew'], res=0.25)                                 # splashback
    if shelf:
        K.box((-hw, -0.3, 1.6), (hw, 0.0, 1.625), S['steel'], skip=('+y',))
        for sx in (-1, 1):
            K.box((sx * (hw - 0.08) - 0.01, -0.28, 1.45), (sx * (hw - 0.08) + 0.01, -0.0, 1.6), S['steel'], skip=('+y',))
        K.slot('shelf', (-hw + 0.03, -0.28, 1.625), (hw - 0.03, -0.02, 1.95), goods=goods)
    return K


def fryer(name):
    """A falafel fryer on the worktop: a steel cabinet, two wells of golden oil, the baskets' handles, knobs."""
    K = Kit(name, 'top', 0.6, 0.55, 0.45)
    K.box((-0.3, -0.55, 0.0), (0.3, -0.0, 0.3), S['steel'], res=0.15, skip=('-z', '+y', '+z'))
    K.box((-0.3, -0.12, 0.3), (0.3, 0.0, 0.45), S['steel'], skip=('-z', '+y'))                                        # back riser
    for x0, x1 in ((-0.3, -0.27), (-0.015, 0.015), (0.27, 0.3)):
        K.box((x0, -0.55, 0.28), (x1, -0.12, 0.31), S['chrome'], skip=('-z',))
    K.box((-0.3, -0.55, 0.28), (0.3, -0.5, 0.31), S['chrome'], skip=('-z',))
    for cx in (-0.14, 0.14):
        K.grid((cx - 0.125, -0.5, 0.275), (0.25, 0, 0), (0, 0.38, 0), S['mustard'])                                       # the oil
        K.box((cx - 0.11, -0.48, 0.27), (cx + 0.11, -0.16, 0.29), S['midgrey'])                                            # a basket
        K.box((cx - 0.01, -0.62, 0.31), (cx + 0.01, -0.48, 0.33), S['black'])                                              # its handle
        K.cyl((cx, -0.55, 0.18), 0.02, -0.02, 0.0, S['black'], segs=8, axis='y')
    return K


def spit(name):
    """A shawarma spit: the drip tray, the glowing burner panel behind, the turning skewer with its cone of meat."""
    K = Kit(name, 'top', 0.6, 0.6, 1.0)
    K.box((-0.3, -0.6, 0.0), (0.3, -0.05, 0.07), S['steel'], skip=('-z',))
    K.box((-0.28, -0.14, 0.0), (0.28, -0.0, 0.98), S['steel'], res=0.2, skip=('+y', '-y'))
    K.box((-0.28, -0.141, 0.0), (0.28, -0.14, 0.98), S['steel'], skip=('+y',), faces={'-y': S['orange']}, glow={'-y': 2.0})
    K.box((-0.3, -0.16, 0.98), (0.3, -0.0, 1.02), S['steel'], skip=('+y',))
    K.cyl((0, -0.36, 0.07), 0.012, 0.0, 0.95, S['chrome'], segs=8)
    K.lathe([(0, 0.0), (0.11, 0.0), (0.15, 0.2), (0.18, 0.5), (0.17, 0.66), (0.08, 0.7), (0, 0.71)], S['meat'], segs=18, at=(0, -0.36, 0.12))
    K.cyl((0, -0.36, 0.84), 0.06, 0.0, 0.02, S['chrome'], segs=12)
    return K


def espresso(name):
    """An espresso machine (red and steel) with two group heads and their handles, cups warming on top; a grinder."""
    K = Kit(name, 'top', 0.95, 0.55, 0.62)
    K.box((-0.45, -0.5, 0.0), (0.18, -0.04, 0.42), S['steel'], res=0.15, skip=('-z', '+y'), faces={'-y': S['red']})
    K.box((-0.43, -0.6, 0.0), (0.16, -0.5, 0.03), S['dark'], skip=('-z', '+y'))                                        # drip tray
    for cx in (-0.28, -0.0):
        K.cyl((cx, -0.5, 0.22), 0.045, -0.06, 0.0, S['chrome'], segs=10, axis='y')
        K.box((cx - 0.035, -0.59, 0.19), (cx + 0.035, -0.5, 0.22), S['chrome'])
        K.box((cx - 0.012, -0.75, 0.195), (cx + 0.012, -0.59, 0.215), S['black'])
    for i in range(8):                                                                                                  # cups
        K.cyl((-0.4 + 0.075 * (i % 4) + 0.03 * (i // 4), -0.4 + 0.12 * (i // 4), 0.42), 0.032, 0.0, 0.06, S['white'], segs=10)
    K.box((0.24, -0.4, 0.0), (0.42, -0.1, 0.36), S['black'], skip=('-z',))                                              # grinder
    K.lathe([(0.03, 0.0), (0.09, 0.18), (0.0, 0.18)], S['brown'], segs=12, at=(0.33, -0.25, 0.36))
    return K


def juicer(name):
    """A citrus press and a crate of oranges by it."""
    K = Kit(name, 'top', 0.75, 0.45, 0.5)
    K.box((0.05, -0.4, 0.0), (0.33, -0.1, 0.32), S['chrome'], res=0.1, skip=('-z',))
    K.lathe([(0.0, 0.0), (0.1, 0.0), (0.1, 0.08), (0.03, 0.12), (0.0, 0.13)], S['white'], segs=12, at=(0.19, -0.25, 0.32))
    K.box((0.15, -0.46, 0.05), (0.23, -0.4, 0.12), S['white'])
    K.box((-0.36, -0.42, 0.0), (0.0, -0.06, 0.02), T['crate'], skip=('-z',))
    for (a, b) in (((-0.36, -0.42), (0.0, -0.41)), ((-0.36, -0.07), (0.0, -0.06)), ((-0.36, -0.41), (-0.35, -0.07)), ((-0.01, -0.41), (0.0, -0.07))):
        K.box((a[0], a[1], 0.02), (b[0], b[1], 0.1), T['crate'])
    K.slot('crate', (-0.35, -0.41, 0.02), (-0.01, -0.07, 0.16), front='+z', goods='oranges')
    return K


def pots(name):
    """Two steel pots with lids (hummus, ful) and a ladle."""
    K = Kit(name, 'top', 0.8, 0.5, 0.45)
    for x, r, h in ((-0.19, 0.17, 0.3), (0.2, 0.15, 0.26)):
        K.lathe([(0, 0), (r * 0.95, 0), (r, 0.02), (r, h), (r * 1.04, h), (r * 0.9, h + 0.03), (0.03, h + 0.05), (0.03, h + 0.08), (0, h + 0.08)],
                S['steel'], segs=18, at=(x, -0.25, 0.0))
    K.box((0.36, -0.3, 0.0), (0.38, -0.28, 0.32), S['chrome'])
    return K


def pizza_oven(name):
    """A two-deck pizza oven on its stand: the decks' doors with lit windows, handles, a hood; pizza boxes under."""
    K = Kit(name, 'wall', 1.3, 0.95, 1.6)
    for x in (-0.6, 0.56):
        for y in (-0.9, -0.1):
            K.box((x, y, 0.0), (x + 0.04, y + 0.04, 0.6), S['steel'])
    K.box((-0.62, -0.92, 0.12), (0.62, -0.06, 0.15), S['steel'])
    for k in range(2):
        z0 = 0.6 + k * 0.42
        K.box((-0.65, -0.95, z0), (0.65, -0.02, z0 + 0.4), S['steel'], res=0.2, skip=('+y',), faces={'-y': T['brushed']})
        K.box((-0.42, -0.952, z0 + 0.12), (0.42, -0.95, z0 + 0.3), S['dark'], faces={'-y': S['orange']}, glow={'-y': 1.6})
        K.box((-0.42, -1.0, z0 + 0.33), (0.42, -0.98, z0 + 0.355), S['chrome'])
        for x in (-0.38, 0.38):
            K.box((x - 0.01, -0.99, z0 + 0.33), (x + 0.01, -0.95, z0 + 0.35), S['chrome'])
    K.box((-0.65, -0.95, 1.44), (0.65, -0.02, 1.6), S['dark'], skip=('+y',))
    for i in range(6):
        K.box((-0.4, -0.75, 0.15 + i * 0.045), (0.0, -0.35, 0.19 + i * 0.045), S['white'] if i % 2 else S['offwhite'])
    return K


def menu_board(name, w=1.8, h=0.75):
    """A lit menu board high on the wall: its light box (the menu itself: the game's, by the shop)."""
    K = Kit(name, 'wallhigh', w, 0.06, h)
    K.box((-w / 2, -0.05, 0.0), (w / 2, 0.0, h), S['black'], skip=('+y',))
    K.slot('menu', (-w / 2 + 0.025, -0.0515, 0.025), (w / 2 - 0.025, -0.05, h - 0.025), goods='menu')
    return K


def poster(name, w=0.5, h=0.7):
    """A framed poster on the wall (its design: the game's)."""
    K = Kit(name, 'wall', w, 0.03, h + 1.1)
    K.box((-w / 2, -0.02, 1.1), (w / 2, 0.0, 1.1 + h), S['black'], skip=('+y',))
    K.slot('menu', (-w / 2 + 0.02, -0.0215, 1.12), (w / 2 - 0.02, -0.02, 1.08 + h), goods='poster')
    return K


def chair(K, cx, cy, face, seat, frame, h=0.46):
    """A chair at (cx, cy), its sitter facing +x (face 1) or -x (-1): four legs, a seat, a back."""
    sw, sd = 0.42, 0.42
    for dx in (-1, 1):
        for dy in (-1, 1):
            x, y = cx + dx * (sd / 2 - 0.03), cy + dy * (sw / 2 - 0.03)
            K.box((x - 0.012, y - 0.012, 0.0), (x + 0.012, y + 0.012, h), frame)
    K.box((cx - sd / 2, cy - sw / 2, h), (cx + sd / 2, cy + sw / 2, h + 0.035), seat)
    bx = cx - face * (sd / 2 - 0.02)
    for dy in (-1, 1):
        K.box((bx - 0.012, cy + dy * (sw / 2 - 0.03) - 0.012, h + 0.035), (bx + 0.012, cy + dy * (sw / 2 - 0.03) + 0.012, h + 0.42), frame)
    K.box((bx - 0.015, cy - sw / 2 + 0.02, h + 0.24), (bx + 0.015, cy + sw / 2 - 0.02, h + 0.4), seat)


def table_set(name, plastic=False):
    """A café table with two chairs at its sides: a round marble top on a black pedestal and bistro chairs, or a
    square white plastic table and chairs (falafel, hummus)."""
    K = Kit(name, 'free', 1.5, 0.75, 0.9)
    if plastic:
        K.box((-0.35, -0.35, 0.7), (0.35, 0.35, 0.73), S['white'])
        for dx in (-1, 1):
            for dy in (-1, 1):
                K.box((dx * 0.3 - 0.02, dy * 0.3 - 0.02, 0.0), (dx * 0.3 + 0.02, dy * 0.3 + 0.02, 0.7), S['white'])
        for sx in (-1, 1):
            chair(K, sx * 0.55, 0.0, -sx, S['white'], S['white'])
    else:
        K.cyl((0, 0, 0.7), 0.36, 0.0, 0.03, S['marble'], segs=24)
        K.lathe([(0, 0), (0.22, 0), (0.2, 0.025), (0.035, 0.045), (0.035, 0.7), (0, 0.7)], S['black'], segs=16)
        for sx in (-1, 1):
            chair(K, sx * 0.55, 0.0, -sx, T['wood'], S['black'])
    return K


def ledge(name, w=1.4):
    """A narrow eating ledge on the wall with two bar stools."""
    K = Kit(name, 'wall', w, 0.75, 1.1, row=True)
    K.box((-w / 2, -0.32, 1.02), (w / 2, 0.0, 1.06), T['wood'], res=0.25, skip=('+y',))
    for sx in (-1, 1):
        K.box((sx * (w / 2 - 0.15) - 0.015, -0.25, 0.9), (sx * (w / 2 - 0.15) + 0.015, 0.0, 1.02), S['black'], skip=('+y',))
        x = sx * w / 4
        K.cyl((x, -0.55, 0.0), 0.2, 0.0, 0.02, S['chrome'], segs=16)
        K.cyl((x, -0.55, 0.02), 0.025, 0.0, 0.7, S['chrome'], segs=8)
        K.cyl((x, -0.55, 0.3), 0.15, 0.0, 0.015, S['chrome'], segs=16)
        K.cyl((x, -0.55, 0.72), 0.18, 0.0, 0.06, S['black'], segs=16)
    return K


# ---------------------------------------------------------------- clothes, shoes
def rail_wall(name, w=1.2, d=0.6, h=2.4):
    """A clothes wall: slatwall, a hanging rail on brackets, a shelf of folded stock over it."""
    K = Kit(name, 'wall', w, d, h, row=True)
    hw = w / 2
    K.box((-hw, -0.03, 0.0), (hw, 0.0, h), T['slatwall'], res=0.2, skip=('+y', '-x', '+x'))
    K.box((-hw, -0.06, 0.0), (hw, -0.03, 0.1), S['white'], skip=('-z', '+y', '-x', '+x'))
    for sx in (-1, 1):
        K.box((sx * (hw - 0.06) - 0.01, -0.45, 1.58), (sx * (hw - 0.06) + 0.01, -0.03, 1.62), S['chrome'], skip=('+y',))
    K.box((-hw + 0.02, -0.43, 1.59), (hw - 0.02, -0.41, 1.61), S['chrome'])
    K.box((-hw + 0.02, -0.38, 1.92), (hw - 0.02, -0.03, 1.945), S['white'], skip=('+y',))
    K.slot('fold', (-hw + 0.04, -0.36, 1.945), (hw - 0.04, -0.05, 2.25), front='+z', goods='fold')
    K.slot('hang', (-hw + 0.04, -0.63, 0.62), (hw - 0.04, -0.19, 1.6), goods='hang')
    return K


def round_rack(name):
    """A round clothes rack: a cross foot, a pole, a ring rail (the garments round it: the game's)."""
    K = Kit(name, 'free', 1.25, 1.25, 1.45)
    K.box((-0.03, -0.03, 0.0), (0.03, 0.03, 0.03), S['chrome'], skip=('-z',))
    for a in range(4):
        t = math.pi / 4 + a * math.pi / 2
        c, s_ = math.cos(t), math.sin(t)
        K.face([(c * 0.02 - s_ * 0.015, s_ * 0.02 + c * 0.015, 0.03), (c * 0.02 + s_ * 0.015, s_ * 0.02 - c * 0.015, 0.03),
                (c * 0.35 + s_ * 0.015, s_ * 0.35 - c * 0.015, 0.03), (c * 0.35 - s_ * 0.015, s_ * 0.35 + c * 0.015, 0.03)], S['chrome'])
    K.cyl((0, 0, 0.0), 0.02, 0.0, 1.36, S['chrome'], segs=8)
    K.lathe([(0.44, 0.0), (0.46, 0.0), (0.46, 0.02), (0.44, 0.02), (0.44, 0.0)], S['chrome'], segs=28, at=(0, 0, 1.34), smooth=False)
    for a in range(4):
        t = a * math.pi / 2
        c, s_ = math.cos(t), math.sin(t)
        K.box((min(0, c * 0.44) - 0.008 * abs(s_), min(0, s_ * 0.44) - 0.008 * abs(c), 1.345), (max(0, c * 0.44) + 0.008 * abs(s_), max(0, s_ * 0.44) + 0.008 * abs(c), 1.36), S['chrome'])
    K.slot('hangr', (-0.5, -0.5, 0.55), (0.5, 0.5, 1.34), front='+z', goods='hang')
    return K


def fold_table(name, w=1.4, d=0.8, h=0.78):
    """A wooden table of folded clothes (or books)."""
    K = Kit(name, 'free', w, d, h)
    K.box((-w / 2, -d / 2, h - 0.04), (w / 2, d / 2, h), T['wood'], res=0.25)
    for dx in (-1, 1):
        for dy in (-1, 1):
            x, y = dx * (w / 2 - 0.06), dy * (d / 2 - 0.06)
            K.box((x - 0.03, y - 0.03, 0.0), (x + 0.03, y + 0.03, h - 0.04), T['wooddk'], skip=('+z',))
    K.box((-w / 2 + 0.06, -d / 2 + 0.06, 0.16), (w / 2 - 0.06, d / 2 - 0.06, 0.18), T['wooddk'], res=0.3)
    K.slot('fold', (-w / 2 + 0.05, -d / 2 + 0.05, h), (w / 2 - 0.05, d / 2 - 0.05, h + 0.3), front='+z', goods='fold')
    return K


def mannequin(name, shirt='coral', pants='jean'):
    """A dressed mannequin on a stand: trousers, a shirt with sleeves, a faceless head."""
    K = Kit(name, 'free', 0.55, 0.4, 1.83)
    K.cyl((0, 0.08, 0.0), 0.16, 0.0, 0.015, S['chrome'], segs=18)
    K.cyl((0, 0.08, 0.015), 0.012, 0.0, 0.6, S['chrome'], segs=6)
    for sx in (-1, 1):
        K.box((sx * 0.09 - 0.045, -0.12, 0.0), (sx * 0.09 + 0.045, 0.05, 0.07), S['black'])
        K.lathe([(0.0, 0.0), (0.055, 0.0), (0.07, 0.4), (0.085, 0.8), (0.0, 0.83)], S[pants], segs=12, at=(sx * 0.09, -0.02, 0.07), sy=0.95)
    K.lathe([(0.0, 0.0), (0.17, 0.0), (0.165, 0.12), (0.15, 0.3), (0.17, 0.45), (0.19, 0.55), (0.15, 0.61), (0.06, 0.64), (0.0, 0.64)],
            S[shirt], segs=16, at=(0, 0, 0.86), sy=0.62)
    for sx in (-1, 1):
        K.lathe([(0.0, 0.0), (0.05, 0.0), (0.05, 0.3), (0.0, 0.3)], S[shirt], segs=10, at=(sx * 0.205, 0, 1.2))
        K.lathe([(0.0, 0.0), (0.03, 0.02), (0.036, 0.3), (0.0, 0.3)], S['offwhite'], segs=10, at=(sx * 0.215, 0, 0.9))
    K.cyl((0, 0, 1.5), 0.045, 0.0, 0.08, S['offwhite'], segs=10)
    K.lathe([(0, 0), (0.06, 0.01), (0.085, 0.06), (0.09, 0.12), (0.075, 0.19), (0.04, 0.225), (0, 0.23)], S['offwhite'], segs=14, at=(0, 0, 1.58))
    return K


def mirror(name, w=0.6, h=1.8):
    """A tall mirror on the wall (drawn as the lit room it shows: its light set, not baked)."""
    K = Kit(name, 'wall', w, 0.05, h + 0.2)
    K.box((-w / 2, -0.04, 0.1), (w / 2, 0.0, h + 0.1), S['wooddark'], skip=('+y',))
    K.quad((-w / 2 + 0.04, -0.0405, 0.14), (w / 2 - 0.04, -0.0405, 0.14), (-w / 2 + 0.04, -0.0405, h + 0.06), S['mirror'], glow=0.72)
    return K


def fitting_room(name, w=1.1, d=1.1, h=2.2):
    """A fitting room in a corner: two wooden sides, a fascia, a rail, the curtain drawn half open; a mirror and a
    stool inside."""
    K = Kit(name, 'wall', w, d, h)
    hw = w / 2
    for sx in (-1, 1):
        K.box((sx * hw - (0.03 if sx > 0 else 0), -d, 0.03), (sx * hw + (0.03 if sx < 0 else 0), 0.0, h), T['wood'], res=0.3, skip=('+y',))
    K.box((-hw + 0.03, -d, h - 0.16), (hw - 0.03, -d + 0.03, h), T['wood'], skip=('-x', '+x'))
    K.box((-hw + 0.03, -d + 0.05, h - 0.18), (hw - 0.03, -d + 0.07, h - 0.165), S['chrome'])
    n, x0, x1 = 9, -hw + 0.04, 0.05                                     # the curtain, in folds
    for i in range(n):
        xa, xb = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        ya, yb = -d + 0.06 + (0.035 if i % 2 else 0.0), -d + 0.06 + (0.0 if i % 2 else 0.035)
        K.quad((xa, ya, 0.06), (xb, yb, 0.06), (xa, ya, h - 0.18), S['maroon'])
        K.quad((xb, yb, 0.06), (xa, ya, 0.06), (xb, yb, h - 0.18), S['maroon'])
    K.quad((-0.25, -0.005, 0.4), (0.25, -0.005, 0.4), (-0.25, -0.005, 1.9), S['mirror'], glow=0.7)
    K.box((0.15, -0.45, 0.0), (0.45, -0.15, 0.45), T['wooddk'])
    return K


def shoe_wall(name, w=1.2, d=0.32, h=2.2):
    """A shoe wall: slatwall, a white plinth, six shelves with a lip (a pair or two on each: the game's)."""
    K = Kit(name, 'wall', w, d, h, row=True)
    hw = w / 2
    K.box((-hw, -0.03, 0.0), (hw, 0.0, h), T['slatwall'], res=0.2, skip=('+y', '-x', '+x'))
    K.box((-hw, -d, 0.0), (hw, -0.03, 0.25), S['white'], res=0.2, skip=('-z', '+y', '-x', '+x'))
    for i, z in enumerate((0.25, 0.55, 0.85, 1.15, 1.45, 1.75)):
        if i:
            K.box((-hw + 0.02, -d + 0.02, z - 0.012), (hw - 0.02, -0.03, z), S['white'])
            K.box((-hw + 0.02, -d + 0.015, z - 0.012), (hw - 0.02, -d + 0.025, z + 0.02), S['offwhite'])
        K.slot('shoes', (-hw + 0.03, -d + 0.03, z), (hw - 0.03, -0.04, z + 0.26), goods='shoes', n=i)
    return K


def bench(name, w=1.3, d=0.42, h=0.45):
    """An upholstered bench to try shoes on."""
    K = Kit(name, 'free', w, d, h)
    K.box((-w / 2, -d / 2, 0.32), (w / 2, d / 2, h), S['navy'], res=0.2)
    for dx in (-1, 1):
        for dy in (-1, 1):
            x, y = dx * (w / 2 - 0.06), dy * (d / 2 - 0.06)
            K.box((x - 0.025, y - 0.025, 0.0), (x + 0.025, y + 0.025, 0.32), T['wooddk'], skip=('+z',))
    return K


# ---------------------------------------------------------------- display cases, pegboards
def glass_case(name, w=1.2, d=0.55, h=0.95, anchor='wall', body='white', goods='glasses'):
    """A glass display case (glasses, phones, jewellery, cameras): a cabinet, the lit case on it with a glass front,
    top and ends."""
    K = Kit(name, anchor, w, d, h, goods=goods, row=anchor == 'wall')
    hw = w / 2
    y0, y1 = (-d, 0.0) if anchor == 'wall' else (-d / 2, d / 2)
    bz = 0.5
    K.box((-hw, y0 + 0.02, 0.08), (hw, y1, bz), S[body] if body in S else T['wood'], res=0.2, skip=('-z',) + (('+y',) if anchor == 'wall' else ()),
          faces={'+z': S['offwhite']})
    K.box((-hw + 0.02, y0 + 0.05, 0.0), (hw - 0.02, y1 - 0.02, 0.08), S['dark'], skip=('-z', '+z'))
    K.quad((-hw, y0, bz), (hw, y0, bz), (-hw, y0, h), GLASS, glass=True)
    K.quad((-hw, y0, h), (hw, y0, h), (-hw, y1, h), GLASS, glass=True)
    K.quad((-hw, y1, bz), (-hw, y0, bz), (-hw, y1, h), GLASS, glass=True)
    K.quad((hw, y0, bz), (hw, y1, bz), (hw, y0, h), GLASS, glass=True)
    if anchor != 'wall':
        K.quad((hw, y1, bz), (-hw, y1, bz), (hw, y1, h), GLASS, glass=True)
    for (a, b) in (((-hw, y0 - 0.008, h - 0.008), (hw, y0 + 0.008, h + 0.004)), ((-hw, y0 - 0.008, bz - 0.01), (hw, y0 + 0.008, bz + 0.01))):
        K.box(a, b, S['silver'])
    K.box((-hw + 0.03, y1 - 0.06, h - 0.03), (hw - 0.03, y1 - 0.03, h - 0.01), S['lightpanel'], glow=3.0)
    K.box((-hw + 0.1, y0 + 0.15, bz), (hw - 0.1, y1 - 0.1, bz + 0.08), S['offwhite'])                                  # a riser
    K.slot('case', (-hw + 0.04, y0 + 0.04, bz), (hw - 0.04, y1 - 0.06, bz + 0.22), front='+z', goods=goods)
    return K


def display_wall(name, w=1.2, d=0.3, h=2.2, board='white', goods='glasses'):
    """A wall display over a cupboard: a backboard, four glass shelves on chrome brackets, each lit from under the
    one above (LED strips), a lit header (glasses, phones, cameras, jewellery on the shelves: the game's)."""
    K = Kit(name, 'wall', w, d, h, goods=goods, row=True)
    hw = w / 2
    bs = S[board] if board in S else T[board]
    K.box((-hw, -0.02, 0.9), (hw, 0.0, h), bs, res=0.2, skip=('+y', '-x', '+x'))                                   # the board
    K.box((-hw, -d, 0.0), (hw, -0.02, 0.9), S['white'], res=0.2, skip=('+y', '-x', '+x'))                           # the cupboard
    K.box((-hw + 0.02, -d - 0.004, 0.08), (hw - 0.02, -d, 0.86), S['offwhite'], skip=('+y', '-z', '+z'))            # its doors
    K.box((-0.006, -d - 0.006, 0.08), (0.006, -d - 0.004, 0.86), S['midgrey'], skip=('+y',))                       # (the doors' gap)
    for sx in (-1, 1):
        K.box((sx * 0.1 - 0.05, -d - 0.02, 0.74), (sx * 0.1 + 0.05, -d - 0.004, 0.755), S['chrome'], skip=('+y',))      # handles
    sd = 0.22
    levels = (0.9, 1.22, 1.54, 1.86)
    for i, z in enumerate(levels):
        if i:
            K.quad((-hw + 0.03, -sd, z), (hw - 0.03, -sd, z), (-hw + 0.03, -0.02, z), GLASS, glass=True)            # a glass shelf
            K.box((-hw + 0.03, -sd - 0.004, z - 0.006), (hw - 0.03, -sd, z + 0.002), S['chrome'])                    # its edge
            for sx in (-1, 1):
                K.box((sx * (hw - 0.05) - 0.006, -sd + 0.02, z - 0.03), (sx * (hw - 0.05) + 0.006, -0.02, z), S['chrome'], skip=('+y',))
        top = levels[i + 1] if i + 1 < len(levels) else h - 0.12
        K.box((-hw + 0.05, -0.08, top - 0.016), (hw - 0.05, -0.05, top - 0.006), S['lightpanel'], glow=3.0)         # the light over it
        K.slot('case', (-hw + 0.04, -sd + 0.01, z), (hw - 0.04, -0.03, z + 0.2), goods=goods, n=i)
    K.box((-hw, -0.12, h - 0.12), (hw, -0.02, h), S['white'], skip=('+y', '-x', '+x'), faces={'-y': S['lightpanel']}, glow={'-y': 1.4})
    return K


def peg_wall(name, w=1.2, h=2.1, goods='cardtech'):
    """A pegboard wall on a low cabinet: five rows of hooks (the cards hanging on them: the game's)."""
    K = Kit(name, 'wall', w, 0.32, h, goods=goods, row=True)
    hw = w / 2
    K.box((-hw, -0.025, 0.32), (hw, 0.0, h), T['pegboard'], res=0.2, skip=('+y', '-x', '+x'))
    K.box((-hw, -0.32, 0.0), (hw, -0.0, 0.32), S['white'], res=0.2, skip=('-z', '+y', '-x', '+x'))
    for i, z in enumerate((0.7, 1.0, 1.3, 1.6, 1.9)):
        x0, x1 = -hw + 0.04, hw - 0.04
        for k in range(4):
            x = x0 + (x1 - x0) * (k + 0.5) / 4
            K.box((x - 0.003, -0.2, z - 0.003), (x + 0.003, -0.025, z + 0.003), S['chrome'], skip=('+y',))
        K.slot('peg', (x0, -0.21, z - 0.27), (x1, -0.03, z - 0.005), goods=goods, n=i)
    return K


# ---------------------------------------------------------------- barber, laundry, flowers, plants
def barber_station(name, w=1.1):
    """A barber's place on the wall: a lit mirror, a marble shelf with bottles, a cabinet of drawers."""
    K = Kit(name, 'wall', w, 0.4, 2.1, row=True)
    hw = w / 2
    K.box((-hw + 0.05, -0.03, 0.98), (hw - 0.05, 0.0, 1.98), S['black'], skip=('+y',))
    K.quad((-hw + 0.08, -0.0305, 1.01), (hw - 0.08, -0.0305, 1.01), (-hw + 0.08, -0.0305, 1.95), S['mirror'], glow=0.72)
    K.box((-hw + 0.08, -0.08, 2.0), (hw - 0.08, 0.0, 2.04), S['lightpanel'], skip=('+y',), glow=3.0)
    K.box((-hw + 0.02, -0.33, 0.8), (hw - 0.02, 0.0, 0.84), S['marble'], skip=('+y',))
    K.box((-0.25, -0.3, 0.1), (0.25, -0.0, 0.8), S['wooddark'], res=0.2, skip=('+y', '+z'))
    for k in range(3):
        K.box((-0.05, -0.305, 0.25 + k * 0.2), (0.05, -0.3, 0.27 + k * 0.2), S['chrome'], skip=('+y',))
    K.slot('shelf', (-hw + 0.05, -0.3, 0.84), (hw - 0.05, -0.03, 1.0), goods='barber')
    return K


def barber_chair(name):
    """A barber's chair: its chrome foot and column, a black leather seat, back and head rest, armrests, footrest."""
    K = Kit(name, 'free', 0.65, 0.8, 1.3)
    K.lathe([(0, 0), (0.3, 0), (0.28, 0.04), (0.08, 0.08), (0, 0.08)], S['chrome'], segs=20)
    K.cyl((0, 0, 0.08), 0.07, 0.0, 0.34, S['chrome'], segs=12)
    K.box((-0.26, -0.28, 0.42), (0.26, 0.22, 0.55), S['black'], res=0.2)
    K.box((-0.25, 0.2, 0.55), (0.25, 0.32, 1.12), S['black'], res=0.2)
    K.box((-0.12, 0.23, 1.15), (0.12, 0.32, 1.3), S['black'])
    K.box((-0.02, 0.26, 1.12), (0.02, 0.3, 1.15), S['chrome'])
    for sx in (-1, 1):
        K.box((sx * 0.3 - 0.04, -0.25, 0.64), (sx * 0.3 + 0.04, 0.18, 0.7), S['black'])
        K.box((sx * 0.29 - 0.012, -0.2, 0.5), (sx * 0.29 + 0.012, -0.17, 0.64), S['chrome'])
    K.box((-0.2, -0.58, 0.14), (0.2, -0.45, 0.17), S['chrome'])
    K.box((-0.02, -0.47, 0.17), (0.02, -0.26, 0.45), S['chrome'])
    return K


def washer(name, stack=False):
    """A front-loading washing machine (and a dryer on it): white cabinets, round doors with dark glass, a control
    panel with a dial and a lit display."""
    h = 1.76 if stack else 0.88
    K = Kit(name, 'wall', 0.62, 0.66, h, row=True)
    for k in range(2 if stack else 1):
        z0 = k * 0.88
        K.box((-0.3, -0.64, z0), (0.3, -0.02, z0 + 0.86), S['white'], res=0.15, skip=('+y',) + (('-z',) if k == 0 else ()))
        K.box((-0.3, -0.645, z0 + 0.72), (0.3, -0.64, z0 + 0.84), S['offwhite'], skip=('+y',))
        K.box((0.05, -0.648, z0 + 0.76), (0.2, -0.645, z0 + 0.8), S['black'], faces={'-y': S['screen']}, glow={'-y': 1.4})
        K.cyl((-0.17, -0.645, z0 + 0.78), 0.035, -0.025, 0.0, S['silver'], segs=12, axis='y')
        K.disc((0, -0.646, z0 + 0.38), 0.165, S['dark'], n=20)
        K.ring((0, -0.648, z0 + 0.38), 0.165, 0.22, S['silver'], n=20)
        K.ring((0, -0.647, z0 + 0.38), 0.11, 0.165, S['glassdark'], n=20)
    return K


def flower_stand(name, w=1.3, d=0.8):
    """A florist's stand: three steps of zinc buckets (the flowers in them: the game's)."""
    K = Kit(name, 'free', w, d, 0.95)
    hw, hd = w / 2, d / 2
    for k in range(3):
        y0 = -hd + k * d / 3
        z = 0.12 + k * 0.22
        K.box((-hw, y0, 0.0), (hw, y0 + d / 3, z), T['wooddk'], res=0.25, skip=('-z',))
        for i in range(3):
            cx, cy = -hw + w * (i + 0.5) / 3, y0 + d / 6
            K.lathe([(0, 0), (0.09, 0), (0.115, 0.26), (0.12, 0.27), (0.112, 0.27)], S['steel'], segs=16, at=(cx, cy, z), smooth=True)
            K.disc((cx, cy, z + 0.2), 0.108, S['water'], n=14, plane='z')
            K.slot('flowers', (cx - 0.12, cy - 0.12, z + 0.27), (cx + 0.12, cy + 0.12, z + 0.75), front='+z', goods='flowers', n=k * 3 + i)
    return K


def bucket_row(name, n=4):
    """A row of zinc buckets of flowers on the floor, by a wall."""
    K = Kit(name, 'wall', 0.3 * n, 0.32, 0.8, row=True)
    for i in range(n):
        cx = -0.15 * n + 0.3 * (i + 0.5)
        K.lathe([(0, 0), (0.1, 0), (0.125, 0.3), (0.13, 0.31), (0.122, 0.31)], S['steel'], segs=16, at=(cx, -0.16, 0.0))
        K.disc((cx, -0.16, 0.24), 0.12, S['water'], n=14, plane='z')
        K.slot('flowers', (cx - 0.13, -0.29, 0.31), (cx + 0.13, -0.03, 0.85), front='+z', goods='flowers', n=i)
    return K


def plant(name, h=1.5):
    """A potted rubber fig: a terracotta pot with a lip on a saucer, soil, a curved trunk and its branches, and
    leaves one by one along them (each folded at its midrib, a little drooping, both sides; older ones darker)."""
    K = Kit(name, 'free', 0.6, 0.6, h)
    rnd = random.Random(77)
    K.lathe([(0, 0), (0.2, 0), (0.215, 0.012), (0.21, 0.03), (0.2, 0.03), (0.192, 0.012), (0, 0.012)], S['terra'],
            segs=20)                                    # the saucer (its rim and the dish inside, under the pot)
    K.lathe([(0, 0.03), (0.145, 0.03), (0.175, 0.29), (0.178, 0.3), (0.198, 0.302), (0.2, 0.36), (0.19, 0.362),
             (0.183, 0.34)], S['terra'], segs=20)
    K.disc((0, 0, 0.335), 0.183, S['soil'], n=18, plane='z')

    def tube(p0, p1, r0, r1, n=6):
        """A tapered round stem from p0 to p1 (open ends: they meet the soil, the trunk or a leaf)."""
        p0, p1 = Vector(p0), Vector(p1)
        ax = (p1 - p0).normalized()
        a = ax.orthogonal().normalized()
        b = ax.cross(a)
        r0v = [K.bm.verts.new(p0 + (a * math.cos(2 * math.pi * i / n) + b * math.sin(2 * math.pi * i / n)) * r0) for i in range(n)]
        r1v = [K.bm.verts.new(p1 + (a * math.cos(2 * math.pi * i / n) + b * math.sin(2 * math.pi * i / n)) * r1) for i in range(n)]
        for i in range(n):
            j = (i + 1) % n
            f = K.bm.faces.new((r0v[i], r0v[j], r1v[j], r1v[i]))
            for l in f.loops:
                l[K.uvl].uv = S['brown'].uv(0.5, 0.5, 1, 1, 0.5, 0.5)
            f.smooth = True
            f[K.glow] = 0.0

    def leaf(base, out, L, W, droop, twist, surf):
        """A leaf from its stalk's end along `out` (horizontal), tilted down by droop, rolled by twist: two halves
        folded up 14 degrees at the midrib, and their backs."""
        base, out = Vector(base), Vector(out).normalized()
        d = (out * math.cos(droop) + Vector((0, 0, -math.sin(droop)))).normalized()
        side = d.cross(Vector((0, 0, 1))).normalized()
        up = side.cross(d).normalized()
        side, up = side * math.cos(twist) + up * math.sin(twist), up * math.cos(twist) - side * math.sin(twist)
        fold = math.radians(14)
        outl = [(0.0, 0.0), (0.12, 0.3), (0.35, 0.48), (0.62, 0.42), (0.86, 0.2), (1.0, 0.0)]
        for sg in (1, -1):
            pts = [base + d * (x * L) + (side * (sg * y * W * math.cos(fold)) + up * (y * W * math.sin(fold))) for x, y in outl]
            pts = pts if sg > 0 else pts[::-1]
            K.face(pts, surf)
            # (the back 1.5 mm behind: faces in one plane back to back start each other's bake rays)
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
            K.face([p - n * 0.0015 for p in pts[::-1]], surf)

    # the trunk: from the soil, bending a little, then three branches up and out
    top = Vector((0.03, -0.02, h * 0.55))
    mid = Vector((0.015, 0.0, 0.33 + (top.z - 0.33) * 0.5))
    tube((0, 0, 0.31), mid, 0.022, 0.019)
    tube(mid, top, 0.019, 0.015)
    tips = []
    for k, (ang, rise, reach) in enumerate(((0.4, 0.42, 0.2), (2.5, 0.36, 0.22), (4.4, 0.4, 0.18))):
        e = top + Vector((reach * math.cos(ang), reach * math.sin(ang), rise))
        m = top + (e - top) * 0.5 + Vector((0, 0, -0.03))
        tube(top, m, 0.013, 0.011)
        tube(m, e, 0.011, 0.007)
        tips.append((top, m, e))
    # the leaves: along each branch and the upper trunk, alternate sides, smaller and lighter towards the tips
    dark, light = S['olive'], S['leaf']
    for (a, m, e) in tips + [(mid, mid, top)]:
        n = 30 if a is not mid else 10
        for i in range(n):
            t = 0.12 + 0.88 * i / max(1, n - 1)
            p = (a + (m - a) * (t * 2)) if t < 0.5 else (m + (e - m) * (t * 2 - 1))
            ang = rnd.uniform(0, 2 * math.pi) if a is mid else i * 2.4 + rnd.uniform(-0.4, 0.4)
            o = Vector((math.cos(ang), math.sin(ang), 0.0))
            L = rnd.uniform(0.16, 0.24) * (1.0 - 0.35 * t)
            st = p + o * 0.035 + Vector((0, 0, 0.012))
            tube(p, st, 0.003, 0.0025, n=4)
            leaf(st, o, L, L * rnd.uniform(0.48, 0.58), rnd.uniform(0.1, 0.6) * (1.2 - t), rnd.uniform(-0.35, 0.35),
                 dark if (t < 0.45 and rnd.random() < 0.7) else light)
        # a new leaf rolled up at the tip
        K.lathe([(0, 0), (0.008, 0.02), (0.006, 0.06), (0, 0.075)], light, segs=5, at=tuple(e))
    return K


# ---------------------------------------------------------------- the list of fixtures
def fixtures():
    F = []
    for i, (g, body) in enumerate((('dry', 'white'), ('snack', 'white'), ('drinks', 'white'), ('clean', 'white'), ('deli', 'white'))):
        F.append(shelf_wall('ShelfWall_' + g, goods=g, body=body, seed=10 + i))
    F.append(shelf_wall('ShelfShallow', w=1.0, d=0.3, h=2.0, levels=(0.14, 0.5, 0.86, 1.22, 1.58), goods='small', seed=20))
    F.append(gondola('Gondola', goods=('dry', 'snack')))
    F.append(gondola_end('GondolaEnd'))
    F.append(fridge('Fridge', body='black', goods='drinks', seed=4))
    F.append(fridge('FridgeW', body='white', goods='dairy', seed=41))
    F.append(freezer('Freezer'))
    F.append(counter('Counter'))
    F.append(produce('Produce'))
    F.append(bread_rack('BreadRack'))
    F.append(water_stack('WaterStack'))
    F.append(light_panel('LightPanel'))
    F.append(ac_unit('ACUnit'))
    F.append(cctv('CCTV'))
    F.append(extinguisher('Extinguisher'))
    # the other shops' shelves
    F.append(shelf_wall('ShelfWall_pharm', goods='pharm', seed=21))
    F.append(shelf_wall('ShelfWall_toys', levels=(0.14, 0.62, 1.1, 1.58), goods='toys', seed=22))
    F.append(shelf_wall('ShelfWall_tools', body='midgrey', goods='tools', seed=23))
    F.append(shelf_wall('ShelfWood_books', body='woodlight', levels=(0.12, 0.45, 0.78, 1.11, 1.44, 1.77), goods='books', seed=24))
    F.append(shelf_wall('ShelfWood_wine', body='wooddark', goods='wine', seed=25))
    # food
    F.append(serve_counter('ServeCounter'))
    F.append(serve_counter('ServeCounterW', front='wood'))
    F.append(back_counter('BackCounter'))
    F.append(back_counter('BackCounterS', w=1.0))
    F.append(back_counter('BackCounterN', w=1.0, shelf=False))
    F.append(fryer('Fryer'))
    F.append(spit('Spit'))
    F.append(espresso('Espresso'))
    F.append(juicer('Juicer'))
    F.append(pots('Pots'))
    F.append(pizza_oven('PizzaOven'))
    F.append(menu_board('MenuBoard'))
    F.append(poster('Poster'))
    F.append(table_set('TableSet'))
    F.append(table_set('TableSetP', plastic=True))
    F.append(ledge('Ledge'))
    F.append(counter('CounterR', w=1.2, front='white', racks=False))
    # clothes, shoes, cases
    F.append(rail_wall('RailWall'))
    F.append(round_rack('RoundRack'))
    F.append(fold_table('FoldTable'))
    F.append(mannequin('Mannequin'))
    F.append(mannequin('Mannequin2', shirt='mint', pants='khaki'))
    F.append(mirror('Mirror'))
    F.append(fitting_room('FittingRoom'))
    F.append(shoe_wall('ShoeWall'))
    F.append(bench('Bench'))
    F.append(glass_case('GlassCase'))
    F.append(glass_case('GlassCaseC', anchor='free', body='woodlight'))
    F.append(display_wall('DisplayWall'))
    F.append(display_wall('DisplayWallW', board='wooddark', goods='jewels'))
    F.append(peg_wall('PegWall'))
    # barber, laundry, flowers
    F.append(barber_station('BarberStation'))
    F.append(barber_chair('BarberChair'))
    F.append(washer('Washer'))
    F.append(washer('WasherStack', stack=True))
    F.append(flower_stand('FlowerStand'))
    F.append(bucket_row('BucketRow'))
    F.append(plant('Plant'))
    if ONLY:   # (the first, the light's unit, always)
        F = F[:1] + [k for k in F[1:] if k.name in ONLY or k.name.split('_')[0] in ONLY]
    return F


# ---------------------------------------------------------------- the bake: the reference shop
def bake_material(name, kind):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    if kind == 'atlas':
        # (the colour no darker than 0.18: the baked light is Cycles' light divided by the colour, and black parts
        # (a fridge's cabinet, kick plates) would come out as 0 or noise)
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = ATLAS_IMG
        mix = nt.nodes.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.blend_type = 'LIGHTEN'
        ins = [s for s in mix.inputs if s.type == 'RGBA']
        mix.inputs['Factor'].default_value = 1.0
        ins[1].default_value = (0.18, 0.18, 0.18, 1)
        nt.links.new(tex.outputs['Color'], ins[0])
        nt.links.new([s for s in mix.outputs if s.type == 'RGBA'][0], p.inputs['Base Color'])
        p.inputs['Roughness'].default_value = 0.6
    elif kind == 'glass':
        # (see-through, as the game draws it: light passes straight through, with a little reflected; refracting
        # glass would let no direct light through, only caustics)
        nt.nodes.remove(p)
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        tr.inputs['Color'].default_value = (0.9, 0.9, 0.9, 1)
        nt.links.new(tr.outputs['BSDF'], nt.nodes['Material Output'].inputs['Surface'])
    elif kind == 'glow':
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = ATLAS_IMG
        nt.links.new(tex.outputs['Color'], p.inputs['Base Color'])
        nt.links.new(tex.outputs['Color'], p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value = 6.0
    else:
        p.inputs['Base Color'].default_value = kind
        p.inputs['Roughness'].default_value = 0.8
    return m


def plain_box(name, a, b, mat):
    bm = bmesh.new()
    r = bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=[b[i] - a[i] for i in range(3)], verts=r['verts'])
    bmesh.ops.translate(bm, vec=[(a[i] + b[i]) / 2 for i in range(3)], verts=r['verts'])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def reference_room():
    """The reference shop: its back wall at y = 0, its front (the window) at y = -6, x from -3 to 3."""
    W, D, H = ROOM['w'], ROOM['d'], ROOM['h']
    wall = bake_material('RefWall', (0.75, 0.74, 0.71, 1))
    flo = bake_material('RefFloor', (0.5, 0.49, 0.46, 1))
    cei = bake_material('RefCeil', (0.8, 0.8, 0.8, 1))
    lamp = bake_material('RefLamp', (1, 1, 1, 1))
    lamp.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1.0, 0.97, 0.92, 1)
    lamp.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 9.0
    obs = [plain_box('RefFloorB', (-W / 2 - 0.2, -D - 0.2, -0.2), (W / 2 + 0.2, 0.2, 0.0), flo),
           plain_box('RefBack', (-W / 2 - 0.2, 0.0, 0.0), (W / 2 + 0.2, 0.2, H), wall),
           plain_box('RefLeft', (-W / 2 - 0.2, -D, 0.0), (-W / 2, 0.0, H), wall),
           plain_box('RefRight', (W / 2, -D, 0.0), (W / 2 + 0.2, 0.0, H), wall),
           plain_box('RefCeil', (-W / 2 - 0.2, -D - 0.2, H), (W / 2 + 0.2, 0.2, H + 0.2), cei),
           plain_box('RefFront', (-W / 2 - 0.2, -D - 0.2, 2.6), (W / 2 + 0.2, -D, H), wall)]   # (over the window)
    for i in range(3):
        for j in range(2):
            x, y = -W / 2 + W * (i + 0.5) / 3, -D * (j + 0.5) / 2
            obs.append(plain_box('RefPanel%d%d' % (i, j), (x - 0.3, y - 0.3, H - 0.01), (x + 0.3, y + 0.3, H - 0.001), lamp))
    # the street's daylight through the window: the world (a bright sky seen through the open front)
    w = bpy.context.scene.world or bpy.data.worlds.new('World')
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.85, 0.9, 1.0, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.2
    return obs


def module_object(K, mats):
    me = bpy.data.meshes.new(K.name)
    K.bm.normal_update()
    K.bm.to_mesh(me)
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(K.name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def placement(K):
    """Where a fixture stands in the reference shop for its bake, and its neighbours (copies at its sides: for the
    fixtures that stand in rows, so their joins are lit as in a row)."""
    a = K.anchor
    nbs = [Vector((K.extras['w'], 0, 0)), Vector((-K.extras['w'], 0, 0))] if K.extras.get('row') else []
    if a == 'wall':
        return Vector((0, -0.0, 0)), nbs
    if a == 'wallhigh':
        return Vector((0, 0, 2.35)), []
    if a == 'ceiling':
        return Vector((0, -3.0, ROOM['h'])), []
    if a == 'top':
        return Vector((0, 0, 0.9)), []
    return Vector((0, -2.6, 0)), nbs

def goods_box(s):
    """The box the goods take in a slot (fixture axes): its front at the slot's front (less the gap), to the fill's
    depth and height; a heap in crates and bins ('+z')."""
    x0, y0, z0, x1, y1, z1 = s['b']
    gap, fd, fh = s['fill']
    top = z0 + (z1 - z0) * fh
    if s['f'] == '+z':
        return (x0, y0, z0), (x1, y1, top)
    dd = (y1 - y0) * fd
    if s['f'] == '-y':
        return (x0 + 0.005, y0 + gap, z0), (x1 - 0.005, y0 + gap + dd, top)
    return (x0 + 0.005, y1 - gap - dd, z0), (x1 - 0.005, y1 - gap, top)


def stand_ins(K, at, mat, rnd=None):
    """Stand-in goods in the slots, for the light on the fixture and in the probes: the box the goods take."""
    obs = []
    for s in K.slots:
        if s['fill'][1] <= 0 or s['fill'][2] <= 0:
            continue
        a, b = goods_box(s)
        obs.append(plain_box('si', at + Vector(a), at + Vector(b), mat))
    return obs


PROBE_FRONT = (5, 4)        # across x, up z: on the goods' front plane
PROBE_UP = (5, 3)           # across x, in y: under the slot's top


def probe_points(s):
    """The slot's probes: a grid on the goods' front face (across x, up z), turned to the front, and a grid just
    over their top (across x, in y from the front back), turned up. In a crate or bin both are over the heap."""
    (gx0, gy0, gz0), (gx1, gy1, gz1) = goods_box(s)
    f = s['f']
    pts = []
    nx, nz = PROBE_FRONT
    for j in range(nz):
        for i in range(nx):
            x = gx0 + (gx1 - gx0) * (i + 0.5) / nx
            z = gz0 + (gz1 - gz0) * (j + 0.5) / nz
            if f == '-y':
                pts.append(((x, gy0 - 0.006, z), (0, -1, 0)))
            elif f == '+y':
                pts.append(((x, gy1 + 0.006, z), (0, 1, 0)))
            else:
                pts.append(((x, gy0 + (gy1 - gy0) * (j + 0.5) / nz, gz1 + 0.006), (0, 0, 1)))
    nx, ny = PROBE_UP
    for j in range(ny):
        for i in range(nx):
            x = gx0 + (gx1 - gx0) * (i + 0.5) / nx
            y = gy0 + (gy1 - gy0) * (j + 0.5) / ny
            if f == '+y':
                y = gy1 - (gy1 - gy0) * (j + 0.5) / ny
            pts.append(((x, y, gz1 + 0.006), (0, 0, 1)))
    return pts


def probe_object(K, at, mat):
    """Small squares (1 cm) at the probes, turned to the probes' directions; their light, baked, is the probes'.
    (White: Cycles' light without the surface's colour is the light times the colour divided by the colour, 0 if it is
    black.)"""
    bm = bmesh.new()
    n = 0
    for s in K.slots:
        for (p, nrm) in probe_points(s):
            p = at + Vector(p)
            nrm = Vector(nrm)
            u = Vector((1, 0, 0)) if abs(nrm.x) < 0.9 else Vector((0, 1, 0))
            u = (u - nrm * u.dot(nrm)).normalized() * 0.005
            v = nrm.cross(u)
            vs = [bm.verts.new(p + a * u + b * v) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f = bm.faces.new(vs)
            if f.normal.dot(nrm) < 0:
                f.normal_flip()
            n += 1
    me = bpy.data.meshes.new(K.name + '_probes')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(K.name + '_probes', me)
    bpy.context.scene.collection.objects.link(ob)
    return ob, n


def coplanar_overlaps(K):
    """The check for faces lying on one another (two parts' faces in one plane, turned the same way, overlapping): in the bake each
    starts its rays inside the other and comes out black; drawn, they flicker. Returns [(centre, area)]."""
    groups = {}
    K.bm.normal_update()
    for f in K.bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        if abs(n[ax]) < 0.999:
            continue
        co = [v.co for v in f.verts]
        if len(co) != 4:                # (rectangles only: a fan's triangles share their middle without overlapping)
            continue
        key = (ax, round(co[0][ax], 4), n[ax] > 0)          # (the same way: back to back is two parts touching)
        o = [i for i in range(3) if i != ax]
        bb = (min(c[o[0]] for c in co), max(c[o[0]] for c in co), min(c[o[1]] for c in co), max(c[o[1]] for c in co))
        if abs((bb[1] - bb[0]) * (bb[3] - bb[2]) - f.calc_area()) > 0.02 * f.calc_area() + 1e-9:
            continue
        groups.setdefault(key, []).append((bb, f))
    out = []
    for key, fs in groups.items():
        fs.sort(key=lambda e: e[0][0])
        for i, (a, fa) in enumerate(fs):
            for b, fb in fs[i + 1:]:
                if b[0] >= a[1] - 1e-5:
                    break
                ov = (min(a[1], b[1]) - max(a[0], b[0])) * (min(a[3], b[3]) - max(a[2], b[2]))
                if ov > 1e-5 and min(a[3], b[3]) - max(a[2], b[2]) > 1e-4:
                    out.append((tuple(round(c, 3) for c in fa.calc_center_median()), round(ov, 5)))
    return out


def inset_copy(me, inset=0.003):
    """A copy of the mesh with every face on its own corners, each corner moved `inset` towards its face's middle
    (at most a quarter of the way). A corner on a joint (a shelf meeting an upright) lies on the other part's face:
    baked there, every ray starts inside it and the corner comes out black, and the face shades to black along the
    whole joint. 3 mm off it, it gets the joint's real shade. The faces and their corners keep their order."""
    tmp = me.copy()
    bm = bmesh.new()
    bm.from_mesh(tmp)
    bmesh.ops.split_edges(bm, edges=bm.edges[:])
    for f in bm.faces:
        c = f.calc_center_median()
        for v in f.verts:
            d = c - v.co
            L = d.length
            if L > 1e-7:
                v.co += d * min(inset / L, 0.25)
    bm.to_mesh(tmp)
    bm.free()
    return tmp


def bake(objs, samples):
    """(one object at a time: with several selected, Cycles writes only the active one's vertex colours; each baked
    on its inset copy, its light then copied back corner by corner)"""
    sc = bpy.context.scene
    sc.cycles.samples = samples
    for ob in objs:
        me = ob.data
        if 'light' not in me.color_attributes:
            me.color_attributes.new('light', 'FLOAT_COLOR', 'CORNER')
        tmp = inset_copy(me)
        assert len(tmp.polygons) == len(me.polygons) and len(tmp.loops) == len(me.loops)
        tmp.color_attributes.active_color = tmp.color_attributes['light']
        ob.data = tmp
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS', margin=0)
        src, dst = tmp.color_attributes['light'].data, me.color_attributes['light'].data
        for i in range(len(dst)):
            dst[i].color = src[i].color
        ob.data = me
        me.color_attributes.active_color = me.color_attributes['light']
        bpy.data.meshes.remove(tmp)


def lum(c):
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


# ---------------------------------------------------------------- go
def main():
    global ATLAS_IMG
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.max_bounces = 4
    ATLAS_IMG = bpy.data.images.load(os.path.join(ASSETS, 'tex', 'labels.jpg'))
    room = reference_room()
    M_ATLAS, M_GLASS, M_GLOW = bake_material('KitBake', 'atlas'), bake_material('KitGlassBake', 'glass'), bake_material('KitGlowBake', 'glow')
    M_SI = bake_material('StandIn', (0.38, 0.33, 0.28, 1))
    M_PROBE = bake_material('Probe', (1.0, 1.0, 1.0, 1))
    samples = 96 if QUICK else 640
    out = []
    REF = None
    for K in fixtures():
        glow_of = [f[K.glow] for f in K.bm.faces]
        # (glowing faces: an emitting material in the bake, so they light what is near them)
        for f in K.bm.faces:
            if f[K.glow] > 0:
                f.material_index = 2
        ov = coplanar_overlaps(K)
        ob = module_object(K, [M_ATLAS, M_GLASS, M_GLOW])
        at, nbs = placement(K)
        ob.location = at
        extra = []
        for k, off in enumerate(nbs):
            c = bpy.data.objects.new(K.name + '_nb%d' % k, ob.data)
            c.location = at + off
            sc.collection.objects.link(c)
            extra.append(c)
        si = stand_ins(K, at, M_SI)
        if K.anchor == 'top':           # (a machine: on a worktop)
            si.append(plain_box('worktop', (-1.2, -0.65, 0.0), (1.2, 0.0, 0.9), M_SI))
        for c in list(extra):           # the neighbours' goods too
            si += stand_ins(K, c.location, M_SI)
        pr, npr = probe_object(K, at, M_PROBE) if K.slots else (None, 0)
        t = time.time()
        bake([ob] + ([pr] if pr else []), samples)
        # the light: per face corner (luminance); the probes' light, by square
        me = ob.data
        col = me.color_attributes['light'].data
        L = [lum(c.color) for c in col]
        probes = []
        if pr:
            pc = pr.data.color_attributes['light'].data
            for i in range(npr):
                probes.append(sum(lum(pc[i * 4 + k].color) for k in range(4)) / 4)
        if REF is None:
            # the unit: the light on the first fixture's (a wall bay's) goods' fronts at eye height (the probes of its
            # fourth slot), i.e. what a well-lit shelf looks like
            s = K.slots[3] if len(K.slots) > 3 else K.slots[0]
            off = sum(PROBE_FRONT[0] * PROBE_FRONT[1] + PROBE_UP[0] * PROBE_UP[1] for _ in K.slots[:K.slots.index(s)])
            fr = probes[off:off + PROBE_FRONT[0] * PROBE_FRONT[1]]
            REF = sorted(fr)[len(fr) // 2] or 1.0
            log('light unit (a shelf front at eye height): %.4f' % REF)
        # a corner hidden under a part touching its face (an upright on a back panel, goods on a shelf) is black,
        # and the face would shade to black across its width: it takes the light of the face's lit corners (a
        # little darker: the joint's shade). (What shows of it: what the touching part leaves uncovered.)
        hid = 0.03 * REF
        nfix = 0
        for f in me.polygons:
            if glow_of[f.index] != 0 or f.material_index != 0:
                continue
            vals = [L[li] for li in f.loop_indices]
            lit = [v for v in vals if v > hid]
            if lit and len(lit) < len(vals):
                m = 0.75 * sum(lit) / len(lit)
                for li in f.loop_indices:
                    if L[li] <= hid:
                        L[li] = m
                        nfix += 1
        # a row's bay: its outer sides were baked against its neighbours (black), but the row's last bay shows
        # one: their light set as a free-standing side's (darker toward the floor)
        nend = 0
        if K.extras.get('row'):
            hw = K.extras['w'] / 2
            for f in me.polygons:
                if abs(f.normal.x) > 0.9 and abs(abs(f.center.x) - hw) < 0.003 and glow_of[f.index] == 0 and f.material_index == 0:
                    for li in f.loop_indices:
                        z = me.vertices[me.loops[li].vertex_index].co.z
                        L[li] = REF * (0.32 + 0.33 * min(1.0, z / 1.4))
                        nend += 1
        # glowing faces keep their glow as their light; the rest: baked light in units of REF
        for f in me.polygons:
            for li in f.loop_indices:
                v = abs(glow_of[f.index]) if glow_of[f.index] != 0 else L[li] / REF
                v = max(0.0, min(LIGHT_MAX, v)) / LIGHT_MAX
                col[li].color = (v, v, v, 1.0)
        for f in me.polygons:
            if f.material_index == 2:
                f.material_index = 0
        # the slots' probes, into the slots
        k = 0
        for s in K.slots:
            nf = PROBE_FRONT[0] * PROBE_FRONT[1]
            nu = PROBE_UP[0] * PROBE_UP[1]
            s['pf'] = [round(v / REF, 3) for v in probes[k:k + nf]]
            s['pu'] = [round(v / REF, 3) for v in probes[k + nf:k + nf + nu]]
            k += nf + nu
        lv = sorted(L)
        fv = sorted(L[li] for f in me.polygons if f.normal.y < -0.7 and glow_of[f.index] == 0 and f.material_index == 0
                    for li in f.loop_indices) or [0.0]
        fv = fv[len(fv) // 2:]            # (the front faces' better lit half: what is seen, not the back behind the goods)
        pv = sorted(probes) or [0.0]
        R_ = REPORT['modules'][K.name] = {'tris': sum(len(p.vertices) - 2 for p in me.polygons), 'slots': len(K.slots),
                                          'light_median': round(lv[len(lv) // 2] / REF, 3), 'front_median': round(fv[len(fv) // 2] / REF, 3),
                                          'probe_median': round(pv[len(pv) // 2] / REF, 3), 'bake_s': round(time.time() - t, 1)}
        R_['hidden_corners_filled'] = nfix
        R_['row_end_corners'] = nend
        R_['overlaps'] = len(ov)
        log('%-16s %6d tris  %2d slots  light: all %.2f, seen fronts %.2f, probes %.2f  (%.1f s)  %d hidden corners filled, %d faces on faces' % (
            K.name, R_['tris'], len(K.slots), R_['light_median'], R_['front_median'], R_['probe_median'], time.time() - t, nfix, len(ov)))
        for c in extra + si + ([pr] if pr else []):
            bpy.data.objects.remove(c)
        ob.location = (0, 0, 0)
        ob.hide_render = True             # (out of the next fixtures' bakes)
        ob['w'], ob['d'], ob['h'] = K.extras['w'], K.extras['d'], K.extras['h']
        for key, v in K.extras.items():
            ob[key] = v
        ob['anchor'] = K.anchor
        ob['slots'] = json.dumps(K.slots, separators=(',', ':'))
        out.append(ob)
    # export: the fixtures only, with plain materials named for the game ('Kit', 'KitGlass')
    for o in room:
        bpy.data.objects.remove(o)
    # (the two must differ: the glTF exporter merges materials that export the same, and the glass would be drawn
    # as the opaque atlas, black)
    kit_m = bpy.data.materials.new('Kit')
    glass_m = bpy.data.materials.new('KitGlass')
    glass_m.use_nodes = True
    gp = glass_m.node_tree.nodes['Principled BSDF']
    gp.inputs['Base Color'].default_value = (0.1, 0.12, 0.13, 1)
    gp.inputs['Alpha'].default_value = 0.15
    gp.inputs['Roughness'].default_value = 0.05
    for ob in out:
        me = ob.data
        # (the slots replaced in place: clearing them drops the faces' material indices, and the glass with them)
        ng = sum(1 for p in me.polygons if p.material_index == 1)
        me.materials[0] = kit_m
        me.materials[1] = glass_m
        while len(me.materials) > 2:
            me.materials.pop(index=len(me.materials) - 1)
        assert sum(1 for p in me.polygons if p.material_index == 1) == ng
        REPORT['modules'][ob.name]['glass_faces'] = ng
        me.color_attributes.active_color = me.color_attributes['light']
        me.color_attributes.render_color_index = me.color_attributes.active_color_index
    info = bpy.data.objects.new('KitInfo', None)
    sc.collection.objects.link(info)
    info['light_max'] = LIGHT_MAX
    info['light_unit'] = REF
    info['room'] = json.dumps(ROOM)
    info['probe_front'] = list(PROBE_FRONT)
    info['probe_up'] = list(PROBE_UP)
    info['fill'] = json.dumps(FILL)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in out + [info]:
        ob.select_set(True)
    path = next((a[6:] for a in sys.argv if a.startswith('--out=')), os.path.join(ASSETS, 'shopkit.glb'))
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_extras=True, export_yup=True,
                              export_apply=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False,
                              export_materials='EXPORT', export_image_format='NONE', export_normals=False, export_texcoords=True)
    log('wrote', path, os.path.getsize(path) // 1024, 'KB in %.0f s' % (time.time() - t0))
    json.dump(REPORT, open(os.path.join(HERE, '..', 'city', 'assets', 'shopkit_report.json') if '--report' in sys.argv else os.devnull, 'w'), indent=1)


main()

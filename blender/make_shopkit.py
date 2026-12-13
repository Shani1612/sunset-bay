"""The shops' fixtures for the game's walk-in shops: shelving, fridges, freezers, counters, produce stands, bread
racks, service counters and the cooks' equipment, clothes rails, shoe walls, barbers' chairs, washers, flower
stands, tables and chairs, menu boards, the ceilings' lights and the rest, modelled here and lit by Cycles.

    python make_shopkit.py [--quick] [--only=Name,Name] [--out=path.glb] [--unit=kit] [--report]   (Blender's bpy module; after shop_labels.js)
    (--only: those modules and the first, the light's unit, to --out; splice them into the kit with splice_kit.py;
     --unit=kit: in the light unit of the kit there now, so the part splices into it)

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
def shelf_wall(name, w=1.0, d=0.45, h=2.35, levels=(0.14, 0.51, 0.88, 1.25, 1.62, 1.99), body='white', seed=1, goods='dry'):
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


def gondola(name, w=1.0, d=0.9, h=2.0, levels=(0.14, 0.52, 0.9, 1.28, 1.66), seed=2, goods=('dry', 'snack')):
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
            top = levels[i + 1] if i + 1 < len(levels) else h + 0.08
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


def gondola_end(name, w=0.9, d=0.45, h=1.9, levels=(0.14, 0.52, 0.9, 1.28), seed=3, goods='snack'):
    """An aisle's end cap: shelves facing out of the aisle's end (a wall bay, smaller, standing free)."""
    K = shelf_wall(name, w, d, h, levels, seed=seed, goods=goods)
    K.anchor = K.extras['anchor'] = 'end'
    K.extras['row'] = False
    return K


def fridge(name, w=0.75, d=0.72, h=2.15, body='black', seed=4, goods='drinks'):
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


# ---------------------------------------------------------------- the cash register (on the counters)
# Parts in any pose: a box with rounded edges (bmesh bevel), a tube along a polyline, flat faces, all through a
# matrix M; faces take a surface by the side they face before M ('+x', '-y', ...; the rounded edges: the base).
def _emit(K, pts, surf, glow=0.0):
    """A flat polygon into the kit (as Kit.face, its normal by Newell's rule: robust to collinear first corners)."""
    P = [Vector(p) for p in pts]
    n = Vector((0, 0, 0))
    for a, b in zip(P, P[1:] + P[:1]):
        n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
    if n.length < 1e-12:
        return
    n.normalize()
    k = max(range(len(P)), key=lambda i: (P[(i + 1) % len(P)] - P[i]).length)
    U = (P[(k + 1) % len(P)] - P[k]).normalized()
    V = n.cross(U)
    f = K.bm.faces.new([K.bm.verts.new(p) for p in P])
    us, vs = [(p - P[0]).dot(U) for p in P], [(p - P[0]).dot(V) for p in P]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    for l, a, b in zip(f.loops, us, vs):
        l[K.uvl].uv = surf.uv((a - u0) / max(u1 - u0, 1e-6), (b - v0) / max(v1 - v0, 1e-6), u1 - u0, v1 - v0, 0.5, 0.5)
    f.material_index = 0
    f[K.glow] = glow
    f.smooth = False


def _side(n):
    ax = max(range(3), key=lambda i: abs(n[i]))
    return ('+' if n[ax] > 0 else '-') + 'xyz'[ax] if abs(n[ax]) > 0.97 else None


def solid(K, a, b, surf, r=0.0, segs=2, faces=None, glow=None, M=None, skip=(), hole=None):
    """A box from a to b with its edges rounded by r (segs steps), through M. hole=(x0, x1, z0, z1, depth, surf): an
    opening in its +y side, a pocket `depth` deep (its walls and back in surf, facing in)."""
    bm = bmesh.new()
    (x0, y0, z0), (x1, y1, z1) = [min(p, q) for p, q in zip(a, b)], [max(p, q) for p, q in zip(a, b)]
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((x0 if v.co.x < 0 else x1, y0 if v.co.y < 0 else y1, z0 if v.co.z < 0 else z1))
    if r > 0:
        bmesh.ops.bevel(bm, geom=list(bm.verts) + list(bm.edges), offset=r, segments=segs, profile=0.5, affect='EDGES',
                        clamp_overlap=True)
    pocket = set()
    if hole:
        hx0, hx1, hz0, hz1, depth, hs = hole
        bm.normal_update()
        fy = next(f for f in bm.faces if f.normal.y > 0.99 and abs(f.calc_center_median().y - y1) < 1e-6)
        bmesh.ops.inset_individual(bm, faces=[fy], thickness=min(hx0 - x0, x1 - hx1, hz0 - z0, z1 - hz1) * 0.5)
        vs = sorted(fy.verts, key=lambda v: (v.co.x, v.co.z))
        for v, (px, pz) in zip(vs, ((hx0, hz0), (hx0, hz1), (hx1, hz0), (hx1, hz1))):
            v.co.x, v.co.z = px, pz
        ret = bmesh.ops.extrude_face_region(bm, geom=[fy])
        nv = [e for e in ret['geom'] if isinstance(e, bmesh.types.BMVert)]
        for v in nv:
            v.co.y -= depth
        bmesh.ops.delete(bm, geom=[fy], context='FACES')
        bm.normal_update()
        cx, cz = (hx0 + hx1) / 2, (hz0 + hz1) / 2
        for f in bm.faces:
            c = f.calc_center_median()
            if hx0 - 1e-6 <= c.x <= hx1 + 1e-6 and hz0 - 1e-6 <= c.z <= hz1 + 1e-6 and y1 - depth - 1e-3 < c.y < y1 - 1e-5:
                pocket.add(f)
                inward = Vector((cx - c.x, 0.0, cz - c.z))
                if abs(f.normal.y) > 0.9:
                    if f.normal.y < 0:
                        f.normal_flip()
                elif f.normal.dot(inward) < 0:
                    f.normal_flip()
        bm.normal_update()
    bm.normal_update()
    for f in bm.faces:
        sd = _side(f.normal)
        if sd in skip:
            continue
        if f in pocket:
            s, g = hole[5], 0.0
        else:
            s = (faces or {}).get(sd, surf) if sd else surf
            g = (glow or {}).get(sd, 0.0) if sd else 0.0
        if s is None:
            continue
        pts = [v.co.copy() for v in f.verts]
        _emit(K, [M @ p for p in pts] if M else pts, s, g)
    bm.free()


def rod(K, pts, r, surf, n=8, caps=True):
    """A tube of radius r along a polyline (rings turned along the path)."""
    P = [Vector(p) for p in pts]
    rings = []
    ref = Vector((0, 0, 1))
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        if abs(t.dot(ref)) > 0.9:
            ref = Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 1, 0))
        u = t.cross(ref).normalized()
        v = t.cross(u)
        ref = v                                     # (parallel transport, roughly: no twist)
        rings.append([p + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * r for k in range(n)])
    for A, B in zip(rings, rings[1:]):
        for k in range(n):
            k1 = (k + 1) % n
            _emit(K, (A[k], A[k1], B[k1], B[k]), surf)
    if caps:
        _emit(K, rings[0][::-1], surf)
        _emit(K, rings[-1], surf)


def disk(K, c, nrm, r, t, top, side=None, n=16, M=None, glow=0.0):
    """A short cylinder (a coin, a lock barrel, a button): centre c of its bottom, axis nrm, radius r, height t."""
    c, a = Vector(c), Vector(nrm).normalized()
    u = a.cross(Vector((0, 0, 1)) if abs(a.z) < 0.9 else Vector((1, 0, 0))).normalized()
    v = a.cross(u)
    lo = [c + (u * math.cos(2 * math.pi * k / n) + v * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
    hi = [p + a * t for p in lo]
    T = (lambda p: M @ p) if M else (lambda p: p)
    _emit(K, [T(p) for p in hi], top, glow)
    _emit(K, [T(p) for p in lo[::-1]], side or top)
    for k in range(n):
        k1 = (k + 1) % n
        _emit(K, [T(lo[k]), T(lo[k1]), T(hi[k1]), T(hi[k])], side or top)


def flat(K, O, U, V, surf, glow=0.0, M=None):
    """A rectangle at O along U and V (normal U x V), through M."""
    O, U, V = Vector(O), Vector(U), Vector(V)
    q = [O, O + U, O + U + V, O + V]
    _emit(K, [M @ p for p in q] if M else q, surf, glow)


def tquad(K, BL, BR, TR, TL, surf, glow=0.0, M=None):
    """A picture on a quad: its bottom left, bottom right, top right and top left corners (seen from the front)."""
    P = [Vector(p) for p in (BL, BR, TR, TL)]
    if M:
        P = [M @ p for p in P]
    f = K.bm.faces.new([K.bm.verts.new(p) for p in P])
    for l, (u, v) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[K.uvl].uv = surf.uv(u, v, 1, 1, u, v)
    f.material_index = 0
    f[K.glow] = glow
    f.smooth = False


def rect_y(K, x0, x1, y, z0, z1, surf, s=1, glow=0.0, M=None):
    """A rectangle across x and z at y, facing +y (s = 1) or -y (s = -1)."""
    if s > 0:
        flat(K, (x0, y, z0), (0, 0, z1 - z0), (x1 - x0, 0, 0), surf, glow, M)
    else:
        flat(K, (x0, y, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), surf, glow, M)


def about(pivot, axis, ang, to=None):
    """The matrix turning by ang about an axis through pivot (then moved to `to`)."""
    p = Vector(pivot)
    return Matrix.Translation(Vector(to) if to else p) @ Matrix.Rotation(ang, 4, axis) @ Matrix.Translation(-p)


def PL():
    return LB('till:plastic')


def PLD():
    return LB('till:plasticd')


# the register's measures (the counter's axes: x across, +y to the keeper, z up; on the counter's top, h)
TILL = dict(R=0.28, hx=0.19, y0=-0.12, y1=0.30, foot=0.006, top=0.112,            # the drawer's housing
            ox=0.175, oz0=0.016, oz1=0.100,                                        # its opening (x: half width; z over h)
            open=0.24, comp=4, cw=0.084, by0=0.045, by1=0.195, cy0=0.215, cy1=0.29)  # the drawer's travel, compartments


def comp_x(j):
    """The middle of the drawer's j-th note compartment."""
    ox = TILL['ox'] - 0.003
    return TILL['R'] - ox + 0.003 + (j + 0.5) * (2 * ox - 0.006) / TILL['comp']


def till_front(K, h):
    """The drawer's front (closed: its back face on the housing's front), the pull under it, the lock, a blank plate."""
    R, y = TILL['R'], TILL['y1']
    solid(K, (R - 0.180, y, h + 0.014), (R + 0.180, y + 0.012, h + 0.102), PL(), r=0.003, segs=2)
    solid(K, (R - 0.065, y + 0.004, h + 0.010), (R + 0.065, y + 0.020, h + 0.019), PLD(), r=0.003, segs=2)   # the pull
    solid(K, (R - 0.058, y + 0.0185, h + 0.0105), (R + 0.058, y + 0.0205, h + 0.0135), S['steel'], r=0.0)
    for gz in (0.034, 0.082):                    # two pressed grooves across
        rect_y(K, R - 0.168, R + 0.168, y + 0.0121, h + gz, h + gz + 0.0016, PLD())
    lx, lz = R + 0.148, h + 0.062                  # the lock: a rim, a barrel, its keyway
    disk(K, (lx, y + 0.012, lz), (0, 1, 0), 0.0105, 0.0015, S['steel'], n=20)
    disk(K, (lx, y + 0.0135, lz), (0, 1, 0), 0.0078, 0.004, S['chrome'], n=20)
    rect_y(K, lx - 0.0008, lx + 0.0008, y + 0.0177, lz - 0.0045, lz + 0.0045, PL())
    rect_y(K, lx - 0.0035, lx + 0.0035, y + 0.0177, lz + 0.0028, lz + 0.004, PL())
    solid(K, (R - 0.168, y + 0.012, h + 0.060), (R - 0.112, y + 0.0135, h + 0.072), S['silver'], r=0.0008, segs=1)


def register(K, h):
    """The till on the counter: the cash drawer's housing (feet, vents, a pocket the drawer slides in), a keyboard on a
    sloped console (number keys, department keys, the big total key, a mode lock, lights), the cashier's screen on a
    hinged stand, a receipt printer with its paper, a customer's pole display, a barcode scanner in its cradle, the
    cables down to a grommet. Returns the points the game needs (the counter's axes)."""
    R, hx, y0, y1 = TILL['R'], TILL['hx'], TILL['y0'], TILL['y1']
    zb, zt = h + TILL['foot'], h + TILL['top']
    for fx in (-1, 1):                             # rubber feet
        for fy in (y0 + 0.03, y1 - 0.03):
            disk(K, (R + fx * (hx - 0.03), fy, h), (0, 0, 1), 0.012, TILL['foot'], S['rubber'], n=12)
    solid(K, (R - hx, y0, zb), (R + hx, y1, zt), PL(), r=0.007, segs=2,
          hole=(R - TILL['ox'], R + TILL['ox'], h + TILL['oz0'], h + TILL['oz1'], 0.33, PLD()))
    for k in range(7):                             # vents along the sides
        flat(K, (R + hx + 0.0004, y0 + 0.08 + k * 0.022, zb + 0.03), (0, 0.012, 0), (0, 0, 0.045), PLD())
        flat(K, (R - hx - 0.0004, y0 + 0.092 + k * 0.022, zb + 0.03), (0, -0.012, 0), (0, 0, 0.045), PLD())
    flat(K, (R - 0.12, y1 - 0.045, zt + 0.0005), (0.24, 0, 0), (0, 0.006, 0), PLD())      # the cheque slot on top
    # ---- the keyboard: a console sloped to the keeper
    th = math.radians(9)
    Mk = about((R, 0.25, 0.0), 'X', -th, to=(R, y1 - 0.012, zt))
    solid(K, (R - 0.178, 0.0, -0.045), (R + 0.178, 0.25, 0.03), PLD(), r=0.006, segs=2, M=Mk)
    flat(K, (R - 0.168, 0.012, 0.0301), (0.336, 0, 0), (0, 0.226, 0), PL(), M=Mk)       # the key bed
    pitch, ks = 0.027, 0.0115
    colx = lambda c: R + 0.1215 - c * pitch
    rowy = lambda r: 0.045 + r * pitch
    pastel = ['sky', 'sky', 'mint', 'mint', 'lemon', 'coral']
    rnd = random.Random(77)

    def key(cx, cy, wx, wy, surf, label):
        """A key: its cap, and on its top the printed legend (read by the keeper: its top away from them, -y)."""
        solid(K, (cx - wx, cy - wy, 0.0301), (cx + wx, cy + wy, 0.0385), surf, r=0.0018, segs=1, M=Mk)
        a, b, z = wx - 0.0016, wy - 0.0016, 0.0387
        tquad(K, (cx + a, cy + b, z), (cx - a, cy + b, z), (cx - a, cy - b, z), (cx + a, cy - b, z), LB('till:' + label), M=Mk)
    for c in range(6):
        for r in range(7):
            key(colx(c), rowy(r), ks, ks, S[pastel[c]], 'key_d%d' % (c * 7 + r))
    nums = ['7', '8', '9', '4', '5', '6', '1', '2', '3', '0', '00', 'dot']
    fns = ['QTY', 'X', 'PLU', 'SUB', 'pct', 'RTN']
    for c in range(6, 9):
        for r in range(2):
            key(colx(c), rowy(r), ks, ks, S['midgrey'], 'key_f' + fns[r * 3 + c - 6])
        for r in range(2, 6):
            key(colx(c), rowy(r), ks, ks, S['offwhite'], 'key_n' + nums[(r - 2) * 3 + c - 6])
    key((colx(6) + colx(8)) / 2, rowy(6), ks + pitch, ks, S['green'], 'key_total')
    key(colx(9), rowy(0), ks, ks, S['red'], 'key_void')
    key(colx(9), rowy(1), ks, ks, S['orange'], 'key_clr')
    key(colx(9), rowy(2), ks, ks, S['midgrey'], 'key_fNS')
    key(colx(9), rowy(3), ks, ks, S['midgrey'], 'key_fCARD')
    key(colx(9), (rowy(4) + rowy(6)) / 2, ks, ks + pitch, S['blue'], 'key_cash')
    # the mode lock and two lights behind the keys
    disk(K, (R + 0.12, 0.022, 0.0301), (0, 0, 1), 0.011, 0.002, S['steel'], n=18, M=Mk)
    disk(K, (R + 0.12, 0.022, 0.0321), (0, 0, 1), 0.0075, 0.003, S['chrome'], n=18, M=Mk)
    solid(K, (R + 0.1190, 0.0145, 0.0351), (R + 0.1210, 0.0295, 0.0441), S['silver'], M=Mk)           # the key's blade
    solid(K, (R + 0.1130, 0.0195, 0.0441), (R + 0.1270, 0.0245, 0.0581), PL(), r=0.002, segs=1, M=Mk)  # its head
    disk(K, (R - 0.10, 0.022, 0.0301), (0, 0, 1), 0.0028, 0.0015, S['green'], n=10, M=Mk, glow=1.8)
    disk(K, (R - 0.115, 0.022, 0.0301), (0, 0, 1), 0.0028, 0.0015, S['orange'], n=10, M=Mk, glow=0.6)
    # ---- the receipt printer (behind the keys, on the keeper's left)
    px0, px1, py0, py1, pz1 = R + 0.035, R + 0.185, y0 + 0.005, 0.035, zt + 0.105
    solid(K, (px0, py0, zt), (px1, py1, zt + 0.055), S['midgrey'], r=0.010, segs=2)
    solid(K, (px0 + 0.002, py0 + 0.002, zt + 0.05), (px1 - 0.002, py1 - 0.022, pz1), PLD(), r=0.016, segs=3)   # the lid
    solid(K, (px0 + 0.002, py1 - 0.020, zt + 0.05), (px1 - 0.002, py1 - 0.002, zt + 0.088), S['midgrey'], r=0.006, segs=2)
    pc = (px0 + px1) / 2
    solid(K, (pc - 0.045, py1 - 0.0225, zt + 0.087), (pc + 0.045, py1 - 0.0195, zt + 0.096), T['brushed'], r=0.0)  # tear bar
    for k in range(18):                            # its teeth
        x = pc - 0.045 + k * 0.005
        _emit(K, [(x, py1 - 0.0195, zt + 0.096), (x + 0.005, py1 - 0.0195, zt + 0.096), (x + 0.0025, py1 - 0.0195, zt + 0.1)], S['chrome'])
    # the receipt: out of the slot, up and curled over to the keeper; printed on its front (the shop's name at its end)
    pw = 0.029
    path = [(py1 - 0.0215 + 0.06 * (1 - math.cos(a)) * 0.6, zt + 0.096 + 0.07 * math.sin(a)) for a in [i * math.pi / 2 / 9 for i in range(10)]]
    path += [(path[-1][0] + 0.012 * i, path[-1][1] - 0.004 * i * i) for i in range(1, 5)]
    Lp = [0.0]
    for (ya, za), (yb, zb_) in zip(path, path[1:]):
        Lp.append(Lp[-1] + math.hypot(yb - ya, zb_ - za))
    for i, ((ya, za), (yb, zb_)) in enumerate(zip(path, path[1:])):
        v0, v1 = Lp[i] / Lp[-1], Lp[i + 1] / Lp[-1]
        tquad(K, (pc + pw, ya, za), (pc - pw, ya, za), (pc - pw, yb, zb_), (pc + pw, yb, zb_), LB('till:receipt', 0, 1, v0, v1))
        _emit(K, [(pc - pw, ya, za), (pc + pw, ya, za), (pc + pw, yb, zb_), (pc - pw, yb, zb_)], S['white'])
    solid(K, (px1 - 0.03, py1 - 0.0005, zt + 0.018), (px1 - 0.016, py1 + 0.003, zt + 0.03), S['grey'], r=0.0015, segs=1)   # feed
    disk(K, (px1 - 0.042, py1 - 0.0005, zt + 0.024), (0, 1, 0), 0.0022, 0.0015, S['green'], n=10, glow=1.6)
    disk(K, (px1 - 0.052, py1 - 0.0005, zt + 0.024), (0, 1, 0), 0.0022, 0.0015, S['red'], n=10, glow=0.5)
    # ---- the cashier's screen: a base, a neck, a hinge, the screen tilted back, what is on it
    sx = R - 0.075
    solid(K, (sx - 0.07, y0 + 0.01, zt), (sx + 0.07, y0 + 0.10, zt + 0.012), PL(), r=0.005, segs=2)
    solid(K, (sx - 0.025, y0 + 0.042, zt + 0.011), (sx + 0.025, y0 + 0.066, zt + 0.22), PLD(), r=0.006, segs=2)
    K.cyl((sx, y0 + 0.07, zt + 0.22), 0.014, -0.034, 0.034, PL(), segs=16, axis='x')
    Ms = about((0, 0, 0), 'X', math.radians(14), to=(sx, y0 + 0.098, zt + 0.22))
    sw, sh, st = 0.14, 0.098, 0.0125
    solid(K, (-sw, -st, -sh), (sw, st, sh), PL(), r=0.006, segs=2, M=Ms, faces={'-y': PLD()})
    solid(K, (-0.06, -st - 0.012, -0.05), (0.06, -st + 0.001, 0.05), PLD(), r=0.004, segs=1, M=Ms)    # the back's box
    for k in range(6):                             # vents on it
        rect_y(K, -0.045, 0.045, -st - 0.0122, -0.035 + k * 0.012, -0.031 + k * 0.012, PL(), s=-1, M=Ms)
    fz = st + 0.0004                               # the till's screen, seen from +y (its right: -x)
    ax, az = sw - 0.012, sh - 0.012
    tquad(K, (ax, fz, -az + 0.004), (-ax, fz, -az + 0.004), (-ax, fz, az), (ax, fz, az), LB('till:screen'), glow=1.4, M=Ms)
    disk(K, (sw - 0.012, st, -sh + 0.007), (0, 1, 0), 0.0018, 0.0008, S['mint'], n=8, M=Ms, glow=1.8)           # power light
    # ---- the customer's pole display (on the counter behind the till)
    qx, qy = R + 0.115, y0 - 0.06
    K.cyl((qx, qy, h), 0.05, 0.0, 0.012, PL(), segs=24)
    K.cyl((qx, qy, h), 0.012, 0.012, 0.44, S['silver'], segs=14)
    K.cyl((qx, qy, h + 0.44), 0.017, -0.018, 0.018, PL(), segs=14, axis='x')
    Mp = about((0, 0, 0), 'X', math.radians(-8), to=(qx, qy - 0.004, h + 0.475))
    solid(K, (-0.105, -0.022, -0.034), (0.105, 0.016, 0.034), PL(), r=0.008, segs=2, M=Mp)
    tquad(K, (-0.092, -0.0224, -0.024), (0.092, -0.0224, -0.024), (0.092, -0.0224, 0.024), (-0.092, -0.0224, 0.024),
          LB('till:vfd'), glow=1.5, M=Mp)                          # the window, read by the customer (from -y)
    # ---- the barcode scanner in its cradle (on the keeper's side, left of the till from the customer)
    bx, by = R - 0.34, 0.16
    solid(K, (bx - 0.035, by - 0.05, h), (bx + 0.035, by + 0.05, h + 0.018), PL(), r=0.006, segs=2)
    solid(K, (bx - 0.022, by - 0.01, h + 0.017), (bx + 0.022, by + 0.04, h + 0.05), PL(), r=0.005, segs=2)
    Mb = about((0, 0, 0), 'X', math.radians(-35), to=(bx, by + 0.005, h + 0.075))
    solid(K, (-0.018, -0.02, -0.055), (0.018, 0.02, 0.012), PLD(), r=0.008, segs=2, M=Mb)                  # the grip
    Mh = about((0, 0, 0), 'X', math.radians(-35 + 70), to=(bx, by - 0.012, h + 0.093))
    solid(K, (-0.03, -0.045, -0.022), (0.03, 0.015, 0.022), PLD(), r=0.01, segs=2, M=Mh)                   # the head
    rect_y(K, -0.024, 0.024, -0.0452, -0.016, 0.016, S['red'], s=-1, glow=0.7, M=Mh)                 # its window
    solid(K, (-0.006, 0.012, -0.03), (0.006, 0.026, -0.008), S['midgrey'], r=0.003, segs=1, M=Mb)              # the trigger
    # its coiled cord to the till's side
    a0, a1 = Vector((bx, by + 0.02, h + 0.02)), Vector((R - hx, 0.05, zb + 0.03))
    ax_ = (a1 - a0)
    tt = ax_.normalized()
    uu = tt.cross(Vector((0, 0, 1))).normalized()
    vv = tt.cross(uu)
    coil = [a0 + ax_ * (i / 160) + (uu * math.cos(i * 0.7) + vv * math.sin(i * 0.7)) * 0.007 - Vector((0, 0, 0.012 * math.sin(math.pi * i / 160)))
            for i in range(161)]
    rod(K, coil, 0.0018, PL(), n=5)
    # ---- the cables, down to a grommet in the counter's top behind the till
    gx, gy = R - 0.06, y0 - 0.05
    K.ring((gx, gy, h + 0.0006), 0.016, 0.026, PL(), n=20, plane='z')
    K.disc((gx, gy, h + 0.0005), 0.0165, PLD(), n=20, plane='z')

    def cable(p0, p1, mid, r=0.003):
        p0, p1, m = Vector(p0), Vector(p1), Vector(mid)
        rod(K, [(1 - t) ** 2 * p0 + 2 * (1 - t) * t * m + t * t * p1 for t in [i / 10 for i in range(11)]], r, PL(), n=6)
    cable((px0 + 0.03, py0 - 0.001, zt + 0.025), (gx + 0.006, gy, h - 0.01), (px0 + 0.02, y0 - 0.03, h + 0.02))
    rod(K, [(sx + 0.012, y0 + 0.0395, zt + 0.17), (sx + 0.012, y0 + 0.0395, zt + 0.016)], 0.003, PL(), n=6, caps=False)   # (down the neck)
    cable((sx + 0.012, y0 + 0.0395, zt + 0.016), (gx - 0.006, gy, h - 0.01), (sx + 0.015, y0 - 0.035, zt + 0.004))
    cable((qx - 0.02, qy, h + 0.004), (gx + 0.002, gy + 0.006, h - 0.01), (gx + 0.06, gy - 0.01, h + 0.003), r=0.0025)
    cable((R - 0.1, y0 - 0.001, zb + 0.04), (gx - 0.002, gy + 0.006, h - 0.01), (R - 0.1, y0 - 0.03, h + 0.004))
    # the game's points: a key in the middle of the numbers, the compartments' notes (closed), the pile above the
    # drawer's front when it is out
    k5 = Mk @ Vector((colx(7), rowy(3), 0.0385))
    comps = [[round(comp_x(j), 4), round((TILL['by0'] + TILL['by1']) / 2 + 0.004, 4), round(h + 0.036, 4)]
             for j in range(TILL['comp'])]
    return dict(key=[round(v, 4) for v in k5], comps=comps, pile=[round(R - 0.05, 4), round(y1 + TILL['open'] + 0.07, 4), round(h + 0.17, 4)],
                open=TILL['open'], front=[R, y1, h])


def till_drawer(name, h=1.0):
    """The cash drawer, closed (the game moves it out of the till's pocket): a steel tray on its runners, a black
    insert of four note compartments with their spring clips (flipped up) and a row of five coin cups with coins in,
    and the front (the same as the till's)."""
    K = Kit(name, 'free', 0.36, 0.33, 0.1)
    R, ox = TILL['R'], TILL['ox'] - 0.003
    yb, yf, z0, zw = -0.02, TILL['y1'], h + 0.018, h + 0.092
    rnd = random.Random(31)
    K.box((R - ox, yb, z0), (R + ox, yf, z0 + 0.003), T['brushed'], skip=('+y',))                    # the tray's floor
    for sx in (-1, 1):                                                                            # its sides, runners
        K.box((R + sx * (ox - 0.003), yb, z0), (R + sx * ox, yf, zw), T['brushed'])
        K.box((R + sx * ox, yb + 0.01, h + 0.042), (R + sx * (ox + 0.0025), yf - 0.012, h + 0.056), S['chrome'])
    K.box((R - ox + 0.003, yb, z0 + 0.003), (R + ox - 0.003, yb + 0.003, zw), T['brushed'])        # the back
    zi = z0 + 0.006                                                                               # the insert's floor
    K.box((R - ox + 0.003, yb + 0.003, z0 + 0.003), (R + ox - 0.003, TILL['cy0'] - 0.004, zi), PL(), skip=('-z', '+y'))
    x0, cw = R - ox + 0.003, (2 * ox - 0.006) / TILL['comp']
    for j in range(1, TILL['comp']):               # the dividers between the notes, with rounded tops
        xx = x0 + j * cw
        solid(K, (xx - 0.0016, TILL['by0'] - 0.04, zi), (xx + 0.0016, TILL['by1'] + 0.012, h + 0.076), PL(), r=0.0012, segs=1)
    solid(K, (R - ox + 0.003, TILL['cy0'] - 0.004, zi), (R + ox - 0.003, TILL['cy0'], h + 0.062), PL(), r=0.0012, segs=1)
    # the coin row: five cups, each a floor curving up into its front and back, walls between, coins in
    ccw = (2 * ox - 0.006) / 5
    metals = [('gold', 0.0125, None), ('silver', 0.0118, 'gold'), ('gold', 0.0105, None), ('silver', 0.0098, None), ('copper', 0.0092, None)]
    for i in range(5):
        cx0, cx1 = x0 + i * ccw + 0.0016, x0 + (i + 1) * ccw - 0.0016
        # (the profile along y: down the front wall, round into the floor, along it, round up the back; faces up, in)
        rc, qa = 0.012, [k * math.pi / 2 / 4 for k in range(5)]
        prof = [(TILL['cy0'], h + 0.06)] + [(TILL['cy0'] + rc - rc * math.cos(a), zi + rc - rc * math.sin(a)) for a in qa]
        prof += [(TILL['cy1'] - rc + rc * math.sin(a), zi + rc - rc * math.cos(a)) for a in qa] + [(TILL['cy1'], h + 0.06)]
        for (ya, za), (yb_, zb_) in zip(prof, prof[1:]):
            _emit(K, [(cx0, ya, za), (cx1, ya, za), (cx1, yb_, zb_), (cx0, yb_, zb_)], PLD())
        if i:
            solid(K, (cx0 - 0.0032, TILL['cy0'], zi), (cx0, TILL['cy1'], h + 0.058), PL(), r=0.001, segs=1)
        m, r, ring = metals[i]
        for k in range(rnd.randint(9, 13)):          # coins, heaped: some flat, some leaning on the others
            c = Vector((rnd.uniform(cx0 + r + 0.001, cx1 - r - 0.001), rnd.uniform(TILL['cy0'] + 0.016, TILL['cy1'] - 0.016), zi + 0.0005 + k * 0.0011))
            tilt = Vector((rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), 1.0)).normalized()
            disk(K, c, tilt, r, 0.0018, S[ring or m], side=S[m], n=14)
            if ring:                                   # (two metals: a gold ring round a silver middle)
                disk(K, c + tilt * 0.0018, tilt, r * 0.62, 0.0002, S[m], n=14)
    # the clips: one per note compartment, flipped up against the back: a spring on a rod, a wire bow, a pad
    for j in range(TILL['comp']):
        a, b = x0 + j * cw + 0.008, x0 + (j + 1) * cw - 0.008
        py, pz = TILL['by0'] - 0.012, h + 0.05
        rod(K, [(a, py, pz), (b, py, pz)], 0.0016, S['chrome'], n=6)
        K.cyl(((a + b) / 2, py, pz), 0.0042, -0.008, 0.008, S['steel'], segs=10, axis='x')
        ang = math.radians(62)
        tip = (py + 0.042 * math.cos(ang), pz + 0.042 * math.sin(ang))
        for xx in (a + 0.006, b - 0.006):
            rod(K, [(xx, py, pz), (xx, tip[0], tip[1])], 0.0013, S['chrome'], n=5)
        rod(K, [(a + 0.006, tip[0], tip[1]), (b - 0.006, tip[0], tip[1])], 0.0013, S['chrome'], n=5)
        Mc = about((0, 0, 0), 'X', ang - math.pi / 2, to=((a + b) / 2, tip[0], tip[1]))
        solid(K, (-(b - a) / 2 + 0.01, -0.0015, -0.012), ((b - a) / 2 - 0.01, 0.0015, 0.0), PL(), r=0.001, segs=1, M=Mc)
    flat(K, (R - ox + 0.01, TILL['by1'] + 0.014, zi + 0.0004), (2 * ox - 0.02, 0, 0), (0, 0.004, 0), PLD())   # slot under
    till_front(K, h)
    return K


def till_front_only(name, h=1.0):
    """The drawer's front alone: the shut drawer in every shop's till (what shows of it; the whole drawer only in a hold-up)."""
    K = Kit(name, 'free', 0.36, 0.02, 0.1)
    till_front(K, h)
    return K


# a compartment's notes: one-dollar bills (the picture in the atlas, till:dollar), a ragged stack, the paper's edge
# round it
def till_cash(name, j, h=1.0):
    K = Kit(name, 'free', TILL['cw'], 0.16, 0.02)
    cx, cy = comp_x(j), (TILL['by0'] + TILL['by1']) / 2 + 0.004
    rnd = random.Random(90 + j)
    zi = h + 0.018 + 0.006
    nw, nl, t = 0.033, 0.078, 0.0011                # (a dollar: 156 x 66 mm)
    note, edge = LB('till:dollar'), LB('till:noteedge')
    for k in range(9):
        z = zi + k * t
        M = about((0, 0, 0), 'Z', math.radians(rnd.uniform(-2.2, 2.2)), to=(cx + rnd.uniform(-0.002, 0.002), cy + rnd.uniform(-0.003, 0.003), z))
        solid(K, (-nw, -nl, 0.0), (nw, nl, t * 0.9), edge, M=M, skip=('-z', '+z') if k else ('+z',))
        zz = t * 0.9                               # (its face: the picture along it, the long side along y)
        tquad(K, (nw, -nl, zz), (nw, nl, zz), (-nw, nl, zz), (-nw, -nl, zz), note, M=M)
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
    # the till (its own function: the drawer's housing, keys, screens, printer, scanner, cables)
    K.extras['till'] = json.dumps(register(K, h), separators=(',', ':'))
    # the card terminal, on a swivel turned to the customer: a screen, the keys, the card's slot
    K.cyl((-0.05, -0.05, h), 0.036, 0.0, 0.012, S['black'], segs=20)
    K.cyl((-0.05, -0.05, h), 0.012, 0.012, 0.03, S['dark'], segs=12)
    Mt = about((0, 0, 0), "X", math.radians(28), to=(-0.05, -0.05, h + 0.058))
    solid(K, (-0.038, -0.085, -0.012), (0.038, 0.075, 0.012), S['dark'], r=0.008, segs=2, M=Mt)
    flat(K, (-0.03, 0.012, 0.0122), (0.06, 0, 0), (0, 0.052, 0), S['black'], M=Mt)                       # the screen's frame
    tquad(K, (-0.026, 0.016, 0.0125), (0.026, 0.016, 0.0125), (0.026, 0.06, 0.0125), (-0.026, 0.06, 0.0125), LB('till:card'),
          glow=1.0, M=Mt)                                  # its screen (read by the customer)
    for r in range(4):
        for c in range(3):
            solid(K, (-0.026 + c * 0.018, -0.002 - r * 0.014, 0.0118), (-0.014 + c * 0.018, 0.008 - r * 0.014, 0.0158),
                  S['grey'], r=0.0012, segs=1, M=Mt)
    for c, col in enumerate(('red', 'yellow', 'green')):
        solid(K, (-0.026 + c * 0.018, -0.07, 0.0118), (-0.014 + c * 0.018, -0.06, 0.0158), S[col], r=0.0012, segs=1, M=Mt)
    rect_y(K, -0.03, 0.03, -0.0852, -0.0025, 0.0025, S['black'], s=-1, M=Mt)                               # the chip slot
    flat(K, (0.0382, -0.07, -0.0015), (0, 0.13, 0), (0, 0, 0.003), S['black'], M=Mt)                       # the stripe's groove
    # a tiered tray of sweets at the front edge
    for k in range(3 if racks else 0):
        z0 = h + k * 0.06
        K.box((-hw + 0.05, -hd + 0.02 + k * 0.07, z0), (-0.25, -hd + 0.09 + k * 0.07, z0 + 0.06), S['white'])
        K.slot('rack', (-hw + 0.06, -hd + 0.02 + k * 0.07, z0 + 0.06), (-0.26, -hd + 0.09 + k * 0.07, z0 + 0.06 + 0.12), goods='sweets', n=k)
    if hw - 0.02 - 0.52 > 0.12:                    # (goods on the top, past the till)
        K.slot('top', (0.52, -hd + 0.05, h), (hw - 0.02, hd - 0.05, h + 0.25), goods='countertop')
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


def bar(K, a, b, r, surf):
    """A thin square bar from a to b (axis-aligned or not): four sides, no ends."""
    a, b = Vector(a), Vector(b)
    ax = (b - a)
    L = ax.length
    if L < 1e-6:
        return
    ax /= L
    u = ax.cross(Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))).normalized() * r
    v = ax.cross(u).normalized() * r
    for (p, q) in ((u, v), (v, -u), (-u, -v), (-v, u)):
        K.quad(a + p - q, a + p + q, b + p - q, surf)


def cart(K, y0, z0=0.0, last=False):
    """A shopping cart (its basket of chrome wire, the handle's red grip, the lower tray, four casters), its back at
    y0 and its nose towards -y; the ones nested into the next show only what sticks out (last: the whole of it)."""
    ch, pl = S['chrome'], S['red']
    L, W0, W1 = 0.82, 0.5, 0.42          # (the basket: long, wide at the back, narrower at the nose)
    zb, zt = 0.42, 0.88
    yb, yn = y0, y0 - L
    def at(y, side, z):
        w = (W1 + (W0 - W1) * (y - yn) / L) / 2
        return (side * w, y, z)
    # the basket's frame: the rims (top, bottom), its corners, the wires along the sides and across the nose and back
    for z in (zb, zt, (zb + zt) / 2):
        for sd in (-1, 1):
            bar(K, at(yb, sd, z), at(yn, sd, z - (0.04 if z == zb else 0)), 0.004, ch)
        bar(K, at(yn, -1, z - (0.04 if z == zb else 0)), at(yn, 1, z - (0.04 if z == zb else 0)), 0.004, ch)
        bar(K, at(yb, -1, z), at(yb, 1, z), 0.004, ch)
    n = 9
    for i in range(n + 1):
        y = yb - L * i / n
        for sd in (-1, 1):
            bar(K, at(y, sd, zb - 0.04 * i / n), at(y, sd, zt), 0.0025, ch)
    for i in range(1, 6):
        x = -W1 / 2 + W1 * i / 6
        bar(K, (x, yn, zb - 0.04), (x, yn, zt), 0.0025, ch)
        xb = -W0 / 2 + W0 * i / 6
        bar(K, (xb, yb, zb), (xb, yb, zt), 0.0025, ch)
        bar(K, (xb * 0.9, yb, zb), (x * 0.9, yn, zb - 0.04), 0.0025, ch)        # (the floor's wires)
    # the handle (the red grip across, its brackets) and the child seat's flap at the back
    bar(K, (-W0 / 2, yb, zt), (-W0 / 2 + 0.02, yb + 0.12, zt + 0.12), 0.007, ch)
    bar(K, (W0 / 2, yb, zt), (W0 / 2 - 0.02, yb + 0.12, zt + 0.12), 0.007, ch)
    K.cyl((0, yb + 0.12, zt + 0.12), 0.016, -W0 / 2 + 0.01, W0 / 2 - 0.01, pl, segs=10, axis='x')
    if not last:
        return
    # the chassis: two rails from the casters up to the basket, the lower tray, the casters
    for sd in (-1, 1):
        bar(K, (sd * 0.2, yb + 0.02, 0.1), (sd * 0.17, yn + 0.06, 0.1), 0.008, ch)
        bar(K, (sd * 0.2, yb + 0.02, 0.1), (sd * W0 / 2, yb, zb), 0.008, ch)
    for i in range(7):
        y = yb - 0.05 - 0.1 * i
        bar(K, (-0.17, y, 0.13), (0.17, y, 0.13), 0.003, ch)
    for x, y in ((-0.2, yb + 0.02), (0.2, yb + 0.02), (-0.17, yn + 0.06), (0.17, yn + 0.06)):
        K.box((x - 0.012, y - 0.012, 0.075), (x + 0.012, y + 0.012, 0.1), S['dark'])
        K.cyl((x, y, 0.04), 0.04, -0.012, 0.012, S['black'], cap=S['midgrey'], segs=10, axis='x')


def cart_row(name, n=4):
    """Shopping carts nested in a row by the way in."""
    L = 0.82 + 0.2 * (n - 1) + 0.15
    K = Kit(name, 'free', 0.6, L, 1.05)
    # (the first in the row is the whole cart, at the front (-y); the others nested behind it, each 0.2 m back)
    for i in range(n):
        cart(K, -L / 2 + 0.82 + 0.2 * i, last=(i == 0))
    return K


def basket_stand(name, n=7):
    """A stack of red plastic baskets (their sides slotted, the handles folded down) on a chrome stand."""
    K = Kit(name, 'free', 0.46, 0.36, 0.25 + n * 0.055 + 0.2)
    ch = S['chrome']
    for x in (-0.2, 0.2):
        bar(K, (x, -0.16, 0.06), (x, 0.16, 0.06), 0.006, ch)
        for y in (-0.16, 0.16):
            bar(K, (x, y, 0.0), (x, y, 0.06), 0.006, ch)
    bar(K, (-0.2, 0.16, 0.06), (-0.2, 0.17, 0.25 + n * 0.055 + 0.18), 0.006, ch)
    bar(K, (0.2, 0.16, 0.06), (0.2, 0.17, 0.25 + n * 0.055 + 0.18), 0.006, ch)
    bar(K, (-0.2, 0.17, 0.25 + n * 0.055 + 0.18), (0.2, 0.17, 0.25 + n * 0.055 + 0.18), 0.006, ch)
    for i in range(n):
        z0 = 0.07 + i * 0.055
        top = i == n - 1
        z1 = z0 + (0.22 if top else 0.055)
        hw, hd = 0.21, 0.155
        for (a, b) in (((-hw, -hd, z0), (hw, -hd + 0.006, z1)), ((-hw, hd - 0.006, z0), (hw, hd, z1)),
                       ((-hw, -hd, z0), (-hw + 0.006, hd, z1)), ((hw - 0.006, -hd, z0), (hw, hd, z1))):
            K.box(a, b, S['red'], skip=('-z',) if not top else ())
        K.box((-hw - 0.004, -hd - 0.004, z1 - 0.018), (hw + 0.004, hd + 0.004, z1), S['red'], skip=('-z',))     # (the rim)
        if top:
            K.box((-hw, -hd, z0), (hw, hd, z0 + 0.006), S['red'])
            for x in (-0.14, -0.07, 0.0, 0.07, 0.14):                                                  # (the slots)
                K.box((x - 0.012, -hd - 0.002, z0 + 0.05), (x + 0.012, -hd + 0.004, z0 + 0.17), S['black'], skip=('+y',))
                K.box((x - 0.012, hd - 0.004, z0 + 0.05), (x + 0.012, hd + 0.002, z0 + 0.17), S['black'], skip=('-y',))
            for y in (-0.08, 0.08):                                                                    # (the handles, down)
                K.box((-0.13, y - 0.008, z1 - 0.004), (0.13, y + 0.008, z1 + 0.012), S['black'])
    return K


def aisle_sign(name, key):
    """An aisle's sign hung from the ceiling on two wires: a board printed both sides (its number and its goods)."""
    K = Kit(name, 'hang', 1.0, 0.03, 0.75)
    w, h, t = 1.0, 0.26, 0.012
    K.box((-w / 2 - 0.01, -t - 0.002, -0.01), (w / 2 + 0.01, t + 0.002, h + 0.01), S['white'], skip=('-y', '+y'))
    lab = LB('shop:aisle_' + key)
    tquad(K, (-w / 2, -t, 0), (w / 2, -t, 0), (w / 2, -t, h), (-w / 2, -t, h), lab, glow=-1.2)
    tquad(K, (w / 2, t, 0), (-w / 2, t, 0), (-w / 2, t, h), (w / 2, t, h), lab, glow=-1.2)
    for x in (-0.38, 0.38):
        bar(K, (x, 0, h + 0.01), (x, 0, 0.75), 0.0015, S['steel'])
        K.box((x - 0.02, -0.02, 0.74), (x + 0.02, 0.02, 0.75), S['white'])
    return K


def exit_sign(name):
    """The way out: a lit sign high on the wall by the door (its arrow and the word)."""
    K = Kit(name, 'wallhigh', 0.42, 0.06, 0.16)
    K.box((-0.21, -0.06, 0.0), (0.21, 0.0, 0.16), S['white'], skip=('+y', '-y'))
    tquad(K, (-0.2, -0.06, 0.005), (0.2, -0.06, 0.005), (0.2, -0.06, 0.155), (-0.2, -0.06, 0.155), LB('shop:exit'), glow=2.0)
    return K


def door_mat(name):
    """The door mat inside the way in: ribbed rubber with a welcome."""
    K = Kit(name, 'mat', 1.2, 0.8, 0.012)
    K.box((-0.6, -0.4, 0.0), (0.6, 0.4, 0.012), S['dark'], skip=('-z', '+z'))
    tquad(K, (-0.6, -0.4, 0.012), (0.6, -0.4, 0.012), (0.6, 0.4, 0.012), (-0.6, 0.4, 0.012), LB('shop:mat'))
    return K


def wall_clock(name):
    """A round clock high on the wall: its rim, the face behind a glass."""
    K = Kit(name, 'wallhigh', 0.34, 0.05, 0.34)
    c = (0.0, 0.0, 0.17)
    K.cyl((0, -0.045, 0.17), 0.165, -0.045, 0.0, S['black'], cap=S['black'], segs=32, axis='y')
    lab = LB('shop:clock')
    n = 32
    f = K.bm.faces.new([K.bm.verts.new((0.15 * math.cos(2 * math.pi * i / n), -0.0465, 0.17 + 0.15 * math.sin(2 * math.pi * i / n))) for i in range(n)])
    for l, i in zip(f.loops, range(n)):
        a = 2 * math.pi * i / n
        l[K.uvl].uv = lab.uv(0.5 + 0.5 * math.cos(a) * 0.97, 0.5 + 0.5 * math.sin(a) * 0.97, 1, 1, 0.5, 0.5)
    f.material_index = 0
    f.smooth = False
    if f.normal.y > 0:
        f.normal_flip()
    return K


def pallet(name, w=1.2, d=0.8):
    """A pallet of goods: its slats and blocks, the packs stacked on it under a shrink-wrap, a sale board on a pole."""
    K = Kit(name, 'free', w, d, 1.35)
    wd = T['crate']
    for y in (-d / 2 + 0.05, 0.0, d / 2 - 0.05):
        for x in (-w / 2 + 0.05, 0.0, w / 2 - 0.05):
            K.box((x - 0.05, y - 0.05, 0.02), (x + 0.05, y + 0.05, 0.1), wd, skip=('-z',))
    for y in (-d / 2 + 0.05, 0.0, d / 2 - 0.05):
        K.box((-w / 2, y - 0.05, 0.0), (w / 2, y + 0.05, 0.02), wd, skip=('-z',))
    for i in range(7):
        x = -w / 2 + 0.06 + (w - 0.12) * i / 6
        K.box((x - 0.05, -d / 2, 0.1), (x + 0.05, d / 2, 0.12), wd)
    K.slot('stack', (-w / 2 + 0.02, -d / 2 + 0.02, 0.12), (w / 2 - 0.02, d / 2 - 0.02, 1.0), front='-y')
    bar(K, (w / 2 - 0.06, -d / 2 + 0.06, 0.12), (w / 2 - 0.06, -d / 2 + 0.06, 1.3), 0.008, S['chrome'])
    K.box((w / 2 - 0.3, -d / 2 + 0.05, 1.12), (w / 2 + 0.06, -d / 2 + 0.07, 1.34), S['red'], faces={'-y': LB('shop:aisle_drinks', 0.08, 0.72, 0.1, 0.9)})
    return K


def trash_bin(name):
    """A steel bin with a swing lid."""
    K = Kit(name, 'free', 0.38, 0.38, 0.78)
    K.lathe([(0, 0.0), (0.17, 0.0), (0.18, 0.02), (0.18, 0.66), (0.175, 0.68), (0, 0.68)], T['brushed'], segs=20)
    K.lathe([(0, 0.68), (0.18, 0.68), (0.17, 0.72), (0.12, 0.77), (0, 0.78)], S['black'], segs=20)
    K.box((-0.11, -0.13, 0.69), (0.11, -0.115, 0.76), S['dark'])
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


def tube(K, a, b, r, surf, n=8):
    """A round tube from a to b (n sides, no ends)."""
    a, b = Vector(a), Vector(b)
    ax = b - a
    if ax.length < 1e-6:
        return
    ax.normalize()
    u = ax.cross(Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))).normalized()
    v = ax.cross(u).normalized()
    P = [u * (r * math.cos(2 * math.pi * i / n)) + v * (r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i in range(n):
        p, q = P[i], P[(i + 1) % n]
        K.quad(a + p, a + q, b + p, surf)


def bistro_chair(K, cx, cy, face):
    """A bistro chair, its sitter facing +x (face 1) or -x (-1): four splayed steel tube legs on dark glides, a foot
    ring, a steel apron under a seat of five wooden slats, the back legs going on up as the back's posts (leaning
    back), a curved top rail and two slats across."""
    st, wd, dk = S['black'], T['wood'], S['dark']
    h, sd, sw = 0.46, 0.42, 0.42
    f = face
    legs = []
    for dx in (-1, 1):
        for dy in (-1, 1):
            top = Vector((cx + dx * (sd / 2 - 0.04), cy + dy * (sw / 2 - 0.04), h - 0.03))
            foot = Vector((cx + dx * (sd / 2 + 0.0), cy + dy * (sw / 2 + 0.0), 0.012))
            tube(K, foot, top, 0.011, st)
            K.cyl((foot.x, foot.y, 0.0), 0.013, 0.0, 0.012, dk, segs=8)
            legs.append((foot, top))
    zr = 0.17                                                         # the foot ring
    pts = [f0 + (t0 - f0) * ((zr - f0.z) / (t0.z - f0.z)) for (f0, t0) in legs]
    for i, j in ((0, 1), (1, 3), (3, 2), (2, 0)):
        tube(K, pts[i], pts[j], 0.007, st, n=6)
    K.box((cx - sd / 2 + 0.02, cy - sw / 2 + 0.02, h - 0.06), (cx + sd / 2 - 0.02, cy + sw / 2 - 0.02, h - 0.02), st, skip=('+z',))   # apron
    for k in range(5):                                                # the seat's slats (along the sitter's view)
        y0 = cy - sw / 2 + k * sw / 5 + 0.005
        K.box((cx - sd / 2, y0, h - 0.02), (cx + sd / 2, y0 + sw / 5 - 0.01, h + 0.008), wd)
    bx = cx - f * (sd / 2 - 0.03)                                     # the back: posts leaning back, rail and slats
    for dy in (-1, 1):
        y = cy + dy * (sw / 2 - 0.04)
        tube(K, (bx, y, h - 0.03), (bx - f * 0.07, y, h + 0.45), 0.011, st)
    for z, hh, surf in ((h + 0.42, 0.05, wd), (h + 0.3, 0.035, wd), (h + 0.19, 0.035, wd)):
        lean = f * 0.07 * (z - h) / 0.45
        K.box((bx - lean - 0.012, cy - sw / 2 + 0.03, z - hh / 2), (bx - lean + 0.012, cy + sw / 2 - 0.03, z + hh / 2), surf)


def shell_chair(K, cx, cy, face):
    """A café chair of a white moulded shell (its seat dished, its back curving round, a rolled front edge) on four
    straight chrome legs with cross braces and glides."""
    sh, ch, dk = S['white'], S['chrome'], S['dark']
    h, sd, sw = 0.45, 0.42, 0.44
    f = face
    for dx in (-1, 1):
        for dy in (-1, 1):
            x, y = cx + dx * (sd / 2 - 0.05), cy + dy * (sw / 2 - 0.05)
            tube(K, (x + dx * 0.02, y + dy * 0.02, 0.012), (x, y, h - 0.02), 0.01, ch)
            K.cyl((x + dx * 0.02, y + dy * 0.02, 0.0), 0.012, 0.0, 0.012, dk, segs=8)
    for dy in (-1, 1):
        y = cy + dy * (sw / 2 - 0.05)
        tube(K, (cx - sd / 2 + 0.06, y, 0.2), (cx + sd / 2 - 0.06, y, 0.2), 0.006, ch, n=6)
    tube(K, (cx, cy - sw / 2 + 0.06, 0.2), (cx, cy + sw / 2 - 0.06, 0.2), 0.006, ch, n=6)
    # the shell: the seat (a shallow dish: a raised rim round it), the rolled front edge, the back curving round
    K.box((cx - sd / 2, cy - sw / 2, h - 0.02), (cx + sd / 2, cy + sw / 2, h), sh)
    for dy in (-1, 1):
        K.box((cx - sd / 2, cy + dy * sw / 2 - (0.03 if dy > 0 else 0), h), (cx + sd / 2 - 0.02, cy + dy * sw / 2 + (0.0 if dy > 0 else 0.03), h + 0.03), sh)
    tube(K, (cx + f * (sd / 2 - 0.005), cy - sw / 2, h - 0.002), (cx + f * (sd / 2 - 0.005), cy + sw / 2, h - 0.002), 0.016, sh)
    bx = cx - f * (sd / 2 - 0.01)
    N = 5
    for k in range(N):                                                # (the back in five facets round the sitter)
        a0, a1 = -0.75 + 1.5 * k / N, -0.75 + 1.5 * (k + 1) / N
        R = sw / 2 / math.sin(0.75)
        p0 = (bx - f * (R * math.cos(a0) - R * math.cos(0.75)), cy + R * math.sin(a0))
        p1 = (bx - f * (R * math.cos(a1) - R * math.cos(0.75)), cy + R * math.sin(a1))
        for (z0, z1, tl) in ((h, h + 0.36, 0.0),):
            lean0, lean1 = 0.0, f * 0.06
            A = Vector((p0[0], p0[1], z0)); B = Vector((p1[0], p1[1], z0))
            C = Vector((p1[0] - lean1, p1[1], z1)); D = Vector((p0[0] - lean1, p0[1], z1))
            for off in (0.0, -0.012):
                o = Vector((-f * off, 0, 0))
                fa = K.bm.faces.new([K.bm.verts.new(v + o) for v in ((A, B, C, D) if (off == 0.0) == (f > 0) else (D, C, B, A))])
                for l in fa.loops:
                    l[K.uvl].uv = sh.uv(0.5, 0.5, 1, 1, 0.5, 0.5)
                fa[K.glow] = 0.0
            tube(K, D + Vector((-f * -0.006, 0, 0)), C + Vector((-f * -0.006, 0, 0)), 0.009, sh, n=6)      # (the back's rolled top edge)


def table_set(name, plastic=False):
    """A café table with two chairs at its sides. The café's: a round top of marble with a brushed steel edge band on
    a cast pedestal (a cross of four feet with levelling glides, a column with a collar, a spider under the top) and
    two bistro chairs. The other: a square top of wood-grain laminate with a dark edge band on four square steel
    legs (an apron frame, levelling feet) and two moulded shell chairs on chrome legs."""
    K = Kit(name, 'free', 1.5, 0.75, 0.95)
    if plastic:
        K.box((-0.36, -0.36, 0.715), (0.36, 0.36, 0.745), T['wood'], faces={'-x': S['dark'], '+x': S['dark'], '-y': S['dark'], '+y': S['dark']})
        K.box((-0.3, -0.3, 0.67), (0.3, 0.3, 0.715), S['steel'], skip=('+z',))
        for dx in (-1, 1):
            for dy in (-1, 1):
                x, y = dx * 0.31, dy * 0.31
                K.box((x - 0.018, y - 0.018, 0.02), (x + 0.018, y + 0.018, 0.715), S['steel'])
                K.cyl((x, y, 0.0), 0.016, 0.0, 0.02, S['dark'], segs=8)
        for sx in (-1, 1):
            shell_chair(K, sx * 0.56, 0.0, -sx)
    else:
        K.cyl((0, 0, 0.715), 0.36, 0.0, 0.025, S['marble'], segs=32)
        K.lathe([(0.358, 0.705), (0.364, 0.705), (0.364, 0.742), (0.358, 0.742)], T['brushed'], segs=32, smooth=True)
        K.lathe([(0, 0.66), (0.05, 0.66), (0.05, 0.69), (0.16, 0.705), (0.16, 0.715), (0, 0.715)], S['black'], segs=12)   # spider
        K.lathe([(0, 0.08), (0.04, 0.08), (0.045, 0.12), (0.03, 0.15), (0.03, 0.6), (0.04, 0.62), (0.04, 0.66), (0, 0.66)], S['black'], segs=12)
        for k in range(4):                                            # the cast feet
            a = math.pi / 4 + k * math.pi / 2
            ux, uy = math.cos(a), math.sin(a)
            tube(K, (ux * 0.03, uy * 0.03, 0.09), (ux * 0.26, uy * 0.26, 0.03), 0.022, S['black'])
            K.cyl((ux * 0.27, uy * 0.27, 0.0), 0.025, 0.0, 0.03, S['dark'], segs=10)
        for sx in (-1, 1):
            bistro_chair(K, sx * 0.56, 0.0, -sx)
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


def display_wall(name, w=1.2, d=0.3, h=2.3, board='white', goods='glasses'):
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


def peg_wall(name, w=1.2, h=2.3, goods='cardtech'):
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
    F.append(shelf_wall('ShelfShallow', w=1.0, d=0.3, h=2.2, levels=(0.14, 0.55, 0.96, 1.37, 1.78), goods='small', seed=20))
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
    F.append(cart_row('CartRow'))
    F.append(basket_stand('BasketStand'))
    for g in ('dry', 'snack', 'clean', 'dairy', 'drinks', 'house'):
        F.append(aisle_sign('AisleSign_' + g, g))
    F.append(exit_sign('ExitSign'))
    F.append(door_mat('DoorMat'))
    F.append(wall_clock('WallClock'))
    F.append(pallet('Pallet'))
    F.append(trash_bin('TrashBin'))
    # the other shops' shelves
    F.append(shelf_wall('ShelfWall_pharm', goods='pharm', seed=21))
    F.append(shelf_wall('ShelfWall_toys', levels=(0.14, 0.6, 1.06, 1.52, 1.94), goods='toys', seed=22))
    F.append(shelf_wall('ShelfWall_tools', body='midgrey', goods='tools', seed=23))
    F.append(shelf_wall('ShelfWood_books', body='woodlight', levels=(0.12, 0.47, 0.82, 1.17, 1.52, 1.87), goods='books', seed=24))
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
    # the till's drawer and its notes: not in the shops' layouts (the game puts them in the counters' tills)
    F.append(till_drawer('TillDrawer'))
    F.append(till_front_only('TillFront'))
    for j in range(TILL['comp']):
        F.append(till_cash('TillCash_%d' % j, j))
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
            if '--unit=kit' in sys.argv:     # (a part for splice_kit.py: in the kit's own unit, not this bake's noise)
                import struct
                b = open(os.path.join(ASSETS, 'shopkit.glb'), 'rb').read()
                jl = struct.unpack('<I', b[12:16])[0]
                kj = json.loads(b[20:20 + jl])
                ku = float(next(n for n in kj['nodes'] if n.get('name') == 'KitInfo')['extras']['light_unit'])
                log('light unit: this bake %.4f, the kit\'s %.4f (used)' % (REF, ku))
                REF = ku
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

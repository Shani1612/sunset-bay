"""The shops' fixtures for the game's walk-in shops: shelving, fridges, freezers, counters, produce stands, bread
racks, service counters and the cooks' equipment, clothes rails, shoe walls, barbers' chairs, washers, flower
stands, tables and chairs, menu boards, the ceilings' lights and the rest, modelled here and lit by Cycles.

    python make_shopkit.py [--quick] [--only Name,Name]        (Blender's bpy module; after shop_labels.js)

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
        'top': [0.0, 0.0, 0.0]}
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
        self.glow = self.bm.faces.layers.float.new('glow')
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
S = {k: SW(k) for k in ('white', 'offwhite', 'grey', 'midgrey', 'dark', 'black', 'chrome', 'steel', 'red', 'blue', 'green', 'yellow',
                         'orange', 'fridgein', 'lightpanel', 'screen', 'gold', 'silver', 'rubber', 'cream', 'beige', 'brown', 'woodlight',
                         'wooddark', 'mirror', 'marble', 'tilew', 'teal', 'glassdark', 'navy', 'maroon', 'terra', 'concrete', 'soil')}
T = {k: TX(k) for k in ('wood', 'wooddk', 'brushed', 'floor', 'terrazzo', 'mosaic', 'crate', 'pegboard', 'slatwall')}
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
    K = Kit(name, 'wall', w, d, h, goods=goods)
    hw = w / 2
    body_s = S[body]
    K.box((-hw, -0.03, 0.0), (hw, 0.0, h), body_s, res=0.1, skip=('+y',))                          # back panel
    for sx in (-1, 1):                                                                              # uprights
        x0 = sx * hw - (0.0125 if sx > 0 else -0.0125)
        K.box((min(x0, sx * hw), -d + 0.02, 0.0), (max(x0, sx * hw), -0.03, h), S['grey'], res=0.15)
    K.box((-hw, -d + 0.01, 0.0), (hw, -0.03, levels[0] - 0.02), S['dark'], res=0.1, skip=('-z', '+y'))  # plinth, kick plate
    for i, z in enumerate(levels):                                                                  # shelves
        top = levels[i + 1] if i + 1 < len(levels) else h - 0.12
        K.box((-hw + 0.0125, -d + 0.03, z - 0.022), (hw - 0.0125, -0.03, z), body_s, res=0.1)
        price_strip(K, -hw + 0.0125, hw - 0.0125, -d + 0.005, z - 0.04, 0.042, rnd)
        K.slot('shelf', (-hw + 0.015, -d + 0.035, z), (hw - 0.015, -0.035, top - 0.025), goods=goods, n=i)
    K.box((-hw, -0.3, h - 0.025), (hw, 0.0, h), body_s, res=0.1)                                    # top cap
    return K


def gondola(name, w=1.0, d=0.9, h=1.45, levels=(0.14, 0.5, 0.86, 1.22), seed=2, goods=('dry', 'snack')):
    """A double-sided aisle shelving section (the middle of the shop): a centre panel, shelves both sides."""
    rnd = random.Random(seed)
    K = Kit(name, 'free', w, d, h, goods=list(goods))
    hw, hd = w / 2, d / 2
    K.box((-hw, -0.025, 0), (hw, 0.025, h), S['white'], res=0.1, skip=('-x', '+x'))
    for sx in (-1, 1):
        K.box((sx * hw - (0.0125 if sx > 0 else -0.0125), -hd + 0.02, 0), (sx * hw, hd - 0.02, h), S['grey'], res=0.15)
    for side, g in ((-1, goods[0]), (1, goods[1])):
        y0, y1 = (-hd + 0.01, -0.025) if side < 0 else (0.025, hd - 0.01)
        K.box((-hw, y0, 0), (hw, y1, levels[0] - 0.02), S['dark'], res=0.1, skip=('-z',))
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
    K.box((-hw, -0.06, h - 0.02), (hw, 0.06, h), S['grey'])
    return K


def gondola_end(name, w=0.9, d=0.45, h=1.45, levels=(0.14, 0.5, 0.86, 1.22), seed=3, goods='snack'):
    """An aisle's end cap: shelves facing out of the aisle's end (a wall bay, smaller, standing free)."""
    K = shelf_wall(name, w, d, h, levels, seed=seed, goods=goods)
    K.anchor = K.extras['anchor'] = 'end'
    return K


def fridge(name, w=0.75, d=0.72, h=2.05, body='black', seed=4, goods='drinks'):
    """A glass-door drinks fridge: its cabinet, the lit inside (white liner, wire shelves, LED strips at the door's
    sides), the glass door in its frame with a handle, a lit header with a brand on it."""
    rnd = random.Random(seed)
    K = Kit(name, 'wall', w, d, h, goods=goods)
    hw = w / 2
    bs = S[body]
    K.box((-hw, -d, 0.0), (hw, 0.0, 0.12), S['black'], skip=('+y', '-z'))                          # base, its grille
    K.box((-hw, -d + 0.01, 0.12), (-hw + 0.04, 0.0, h - 0.22), bs, res=0.2, skip=('+y',))           # sides
    K.box((hw - 0.04, -d + 0.01, 0.12), (hw, 0.0, h - 0.22), bs, res=0.2, skip=('+y',))
    K.box((-hw, -d + 0.01, h - 0.22), (hw, 0.0, h), bs, skip=('+y',), faces={'-y': LB(pick('can', rnd), 0.5, 1.0, 0.1, 0.9)}, glow={'-y': 2.2})  # lit header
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


def counter(name, w=1.6, d=0.62, h=1.0, seed=6, front='woodlight'):
    """The checkout counter: a front panel (laminate), a top, the register (its drawer, keys, a screen turned to the
    shopkeeper and a small one to the customer), a card terminal, a tray of sweets and gum at the front."""
    rnd = random.Random(seed)
    K = Kit(name, 'free', w, d, h, keeper=[0.0, 0.55])
    hw, hd = w / 2, d / 2
    K.box((-hw, -hd, 0.0), (hw, hd - 0.05, h - 0.04), S[front] if front in S else T['wood'], res=0.15, skip=('-z',),
          faces={'-y': T['wood'] if front == 'woodlight' else S[front]})
    K.box((-hw - 0.03, -hd - 0.04, h - 0.04), (hw + 0.03, hd, h), S['beige'], res=0.2)              # top
    K.box((-hw, -hd - 0.005, 0.0), (hw, -hd + 0.02, 0.1), S['dark'], skip=('-z', '+y'))             # kick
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
    for k in range(3):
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
            for (a, b) in (((x0, cy0), (x1, cy0 + 0.012)), ((x0, cy1 - 0.012), (x1, cy1)), ((x0, cy0), (x0 + 0.012, cy1)), ((x1 - 0.012, cy0), (x1, cy1))):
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
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = ATLAS_IMG
        nt.links.new(tex.outputs['Color'], p.inputs['Base Color'])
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
    """Where a fixture stands in the reference shop for its bake (its neighbours: copies at the sides)."""
    a = K.anchor
    if a == 'wall':
        return Vector((0, -0.0, 0)), [Vector((K.extras['w'], 0, 0)), Vector((-K.extras['w'], 0, 0))]
    if a == 'wallhigh':
        return Vector((0, 0, 2.35)), []
    if a == 'ceiling':
        return Vector((0, -3.0, ROOM['h'])), []
    if a == 'end':
        return Vector((0, -2.6, 0)), []
    return Vector((0, -2.6, 0)), ([Vector((K.extras['w'], 0, 0)), Vector((-K.extras['w'], 0, 0))] if K.name.startswith('Gondola') else [])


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


def bake(objs, samples):
    """(one object at a time: with several selected, Cycles writes only the active one's vertex colours)"""
    sc = bpy.context.scene
    sc.cycles.samples = samples
    for ob in objs:
        if 'light' not in ob.data.color_attributes:
            ob.data.color_attributes.new('light', 'FLOAT_COLOR', 'CORNER')
        ob.data.color_attributes.active_color = ob.data.color_attributes['light']
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS', margin=0)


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
        # glowing faces keep their glow as their light; the rest: baked light in units of REF
        for f in me.polygons:
            for li in f.loop_indices:
                v = glow_of[f.index] if glow_of[f.index] > 0 else L[li] / REF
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
        fv = sorted(L[li] for f in me.polygons if f.normal.y < -0.7 and glow_of[f.index] <= 0 and f.material_index == 0
                    for li in f.loop_indices) or [0.0]
        fv = fv[len(fv) // 2:]            # (the front faces' better lit half: what is seen, not the back behind the goods)
        pv = sorted(probes) or [0.0]
        R_ = REPORT['modules'][K.name] = {'tris': sum(len(p.vertices) - 2 for p in me.polygons), 'slots': len(K.slots),
                                          'light_median': round(lv[len(lv) // 2] / REF, 3), 'front_median': round(fv[len(fv) // 2] / REF, 3),
                                          'probe_median': round(pv[len(pv) // 2] / REF, 3), 'bake_s': round(time.time() - t, 1)}
        log('%-16s %6d tris  %2d slots  light: all %.2f, seen fronts %.2f, probes %.2f  (%.1f s)' % (
            K.name, R_['tris'], len(K.slots), R_['light_median'], R_['front_median'], R_['probe_median'], time.time() - t))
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
    kit_m = bpy.data.materials.new('Kit')
    glass_m = bpy.data.materials.new('KitGlass')
    for ob in out:
        me = ob.data
        me.materials.clear()
        me.materials.append(kit_m)
        me.materials.append(glass_m)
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
    path = os.path.join(ASSETS, 'shopkit.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_extras=True, export_yup=True,
                              export_apply=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False,
                              export_materials='EXPORT', export_image_format='NONE', export_normals=True, export_texcoords=True)
    log('wrote', path, os.path.getsize(path) // 1024, 'KB in %.0f s' % (time.time() - t0))
    json.dump(REPORT, open(os.path.join(HERE, '..', 'city', 'assets', 'shopkit_report.json') if '--report' in sys.argv else os.devnull, 'w'), indent=1)


main()

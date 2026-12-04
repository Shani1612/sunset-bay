"""The shops behind the city's shop windows: six interiors modelled and lit in Blender, seen by the game through
the glass with depth ('interior mapping': each pixel of the glass finds the point of the room's box it looks at).

    python blender/make_interiors.py -- city/assets/tex [size]

Each shop is a room 6.6 m wide (along the street), 6 m deep and 3.4 m high, its window wall at y = 0 (Blender
axes: x along the street, y into the shop, z up), lit by its own lamps and, softly, by the day through its window.
It is rendered from the room's middle at eye height into the six faces of a cube (Cycles, each face a little wider
than 90 degrees: a guard band for the texture's filtering), and the six shops' faces go into one atlas:
  shops.jpg    6 shops x (3 x 2 faces), each face SIZE px (sRGB; the renders' linear light, not tone mapped)
  shops.json   the room, the camera's place, the faces' directions (forward, right, up, as Blender rendered them),
               their tiles in the atlas, the guard band, the shops' names
The game (city/index.html, shopGlass) intersects each view ray with the room's box and looks the hit point up in
the cube, from the camera's place, as these faces show it.

  cafe      counter with a pastry case and an espresso machine, menu boards, pendant lamps, small tables
  market    aisles of shelves full of goods, lit fridges along the back, a till by the window
  clothes   rails of hanging clothes along the walls, a table of folded ones, two mannequins, spotlights
  pharmacy  white shelves of small boxes on every wall, a counter, the green cross
  books     wooden bookcases on every wall, tables of books, warm light
  shoes     lit shelves of shoes, low benches, carpet

The shops' floors, walls and ceilings are the walk-in shops' own (make_shop_surfaces.py's textures, at the same
sizes): terrazzo and the 60 cm grid ceiling with LED panels in the market and the bookshop; porcelain and gypsum with
downlights in the others; the skirting the floor's tile.
"""
import bpy, os, sys, math, json, random, subprocess
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import propkit as K

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(A[0] if A else os.path.join(HERE, '..', 'city', 'assets', 'tex'))
SIZE = int(A[1]) if len(A) > 1 else 256
ONLY = os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else None
SAMPLES = int(os.environ.get('SAMPLES', '64'))
os.makedirs(OUT, exist_ok=True)
ROOMS = bool(os.environ.get('ROOMS'))        # the flats' rooms instead of the shops
if ROOMS:
    W, D, H = 3.6, 4.5, 3.0                  # a room behind a flat's window
    C = Vector((W / 2, 2.25, 1.5))
    MEAN = 0.2
    SHOPS = ['living', 'bedroom', 'kitchen', 'study', 'dining', 'kids']
    STEM = 'rooms'
else:
    W, D, H = 6.6, 6.0, 3.4                  # the shop
    C = Vector((W / 2, 3.0, 1.55))           # the camera: the room's middle, at eye height
    MEAN = 0.22                              # each room's mean light (linear)
    SHOPS = ['cafe', 'market', 'clothes', 'pharmacy', 'books', 'shoes']
    STEM = 'shops'
GUARD = 1.1                                  # tan of each face's half angle (1: exactly 90 degrees)


def log(*a):
    print('[shops]', *a, flush=True)


# ---------------------------------------------------------------- materials
def emit(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = tuple(col) + (1,); e.inputs[1].default_value = strength
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0])
    return m


def glass(name, tint=(0.95, 0.97, 0.97)):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = tuple(tint) + (1,); b.inputs['Roughness'].default_value = 0.02
    b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = 1.45
    return m


def flat(name, hexc, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = K.srgb(hexc) + (1,); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    return m


TEX = os.path.join(HERE, '..', 'city', 'assets', 'tex')
SURF = json.load(open(os.path.join(TEX, 'shop_surfaces.json')))


def surface(key):
    """'surf/<name>/<tint>/<rough scale>': a shop surface baked by make_shop_surfaces.py (the same textures the
    walk-in shops use): its albedo tinted, its roughness from the _n texture's blue, laid on the world's axes at its
    own size (each texture spans T metres), so the floors' tiles, the paint and the ceiling's tiles match in size."""
    _, name, tint, rs = key.split('/')
    S = SURF[name]
    m = bpy.data.materials.new(key); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    co = nt.nodes.new('ShaderNodeTexCoord')
    sc = nt.nodes.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs['Scale'].default_value = 1.0 / S['T']
    nt.links.new(co.outputs['Object'], sc.inputs[0])

    def img(suffix, space):
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(os.path.join(TEX, 'shop_%s_%s.jpg' % (name, suffix)), check_existing=True)
        t.image.colorspace_settings.name = space; t.projection = 'BOX'; t.projection_blend = 0.0
        nt.links.new(sc.outputs[0], t.inputs['Vector'])
        return t
    a = img('a', 'sRGB'); n = img('n', 'Non-Color')
    mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'
    # (the tint: '#rrggbb' (sRGB), 'r,g,b' (linear, as the game's floor tints), '-' none)
    mul.inputs[1].default_value = (K.srgb(tint) if tint.startswith('#') else
                                   tuple(float(v) for v in tint.split(',')) if ',' in tint else (1.0, 1.0, 1.0))
    nt.links.new(a.outputs['Color'], mul.inputs[0]); nt.links.new(mul.outputs[0], b.inputs['Base Color'])
    sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(n.outputs['Color'], sp.inputs[0])
    r = nt.nodes.new('ShaderNodeMath'); r.operation = 'MULTIPLY'; r.inputs[1].default_value = float(rs); r.use_clamp = True
    nt.links.new(sp.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Roughness'])
    return m


EXTRA = {}
_KIT = K.material


def mat(key):
    """propkit's materials, and this script's own (emission, glass, plain colours by '#rrggbb', the shop surfaces by
    'surf/...')."""
    if key in EXTRA:
        return EXTRA[key]
    if key.startswith('surf/'):
        EXTRA[key] = surface(key)
    elif key.startswith('#'):
        hexc, _, rough = key.partition('/')
        EXTRA[key] = flat('c' + hexc, hexc, float(rough) if rough else 0.5)
    elif key.startswith('emit'):
        _, hexc, s = key.split('/')
        EXTRA[key] = emit(key, K.srgb(hexc), float(s))
    elif key == 'glass':
        EXTRA[key] = glass('glass')
    else:
        return _KIT(key)
    return EXTRA[key]


K.material = mat                       # (propkit's Build.done looks its materials up here: this script's too)


PRODUCTS = ['#c8322a', '#e9b92c', '#2d6ab0', '#2f8a5a', '#e5772a', '#efefea', '#7a3a8a', '#1d8a93', '#d9cdb0',
            '#b51f1a', '#f2c6d2', '#3b3b3b', '#8bc34a', '#ffb74d', '#5d4037', '#90a4ae']
PASTEL = ['#efefea', '#e8f1f6', '#f6efe4', '#dfeee1', '#f5e1e1', '#e4e9f5', '#ffffff', '#cfe3ee', '#2f8a5a', '#1d8a93']
BOOKS = ['#7a1f1f', '#1f3f6a', '#2f5a3a', '#c8a24a', '#e9e4d6', '#3a2a22', '#a0522d', '#4a4a6a', '#b8860b', '#6a2a4a',
         '#d9cdb0', '#22303a']
CLOTHES = ['#1b1c1e', '#efefea', '#2d6ab0', '#c8322a', '#d9cdb0', '#6a7078', '#2f5a3a', '#e9b92c', '#8a5a3a', '#f2c6d2',
           '#1f3f6a', '#7a3a8a']


# ---------------------------------------------------------------- the room
# the shops' floors as the walk-in shops have them (city/index.html SHELL_FLOOR): the texture, its roughness scale
FLOORS = dict(terrazzo=('floor_terrazzo', 0.55), porcelain=('floor_porcelain', 0.6), quarry=('floor_quarry', 1.0))


class Room:
    """A shop being made: boxes by their centres (propkit's by their bottoms), cylinders from their bottoms.
    A shop's floor is one of FLOORS, its walls a paint tint ('#rrggbb') and its ceiling 'grid' (60 cm mineral tiles
    on T-bars) or 'gypsum' (smooth board): the walk-in shops' surfaces. (The flats' rooms keep propkit's keys.)"""
    def __init__(self, name, floor, walls='paint_white', ceiling='paint_white', ftint='-'):
        self.b = K.Build(name)
        self.rng = random.Random(name)
        shop = floor in FLOORS
        if shop:
            tex, rs = FLOORS[floor]
            floor = 'surf/%s/%s/%g' % (tex, ftint, rs)
            self.grid = ceiling == 'grid'
            ceiling = 'surf/ceiling_%s/-/1' % ('tile' if self.grid else 'gypsum')
            walls = 'surf/wall_paint/%s/1' % walls
        self.box((W, D, 0.1), floor, (W / 2, D / 2, -0.05))
        self.box((W, D, 0.1), ceiling, (W / 2, D / 2, H + 0.05))
        self.box((0.1, D, H), walls, (-0.05, D / 2, H / 2))
        self.box((0.1, D, H), walls, (W + 0.05, D / 2, H / 2))
        self.box((W, 0.1, H), walls, (W / 2, D + 0.05, H / 2))
        self.box((W, 0.1, H), walls, (W / 2, -0.05, H / 2))            # (the window wall, seen from inside)
        if not shop:
            self.box((W, 0.12, 0.12), '#d9d6cf/0.6', (W / 2, D - 0.06, 0.06))  # skirting
            return
        # the skirting: a 10 cm strip of the floor's own tile, 8 mm proud of the back and side walls
        self.box((W, 0.008, 0.1), floor, (W / 2, D - 0.004, 0.05))
        for x in (0.004, W - 0.004):
            self.box((0.008, D - 0.016, 0.1), floor, (x, D / 2 - 0.008, 0.05))
        if self.grid:
            # the grid: 24 mm white T-bars on the 60 cm lines (W and D are whole tiles), the angle along the walls
            bar = '#e6e5e1/0.45'
            for i in range(1, int(round(W / 0.6))):
                self.box((0.024, D, 0.012), bar, (i * 0.6, D / 2, H - 0.006))
            for j in range(1, int(round(D / 0.6))):
                self.box((W, 0.024, 0.012), bar, (W / 2, j * 0.6, H - 0.006))
            for y in (0.011, D - 0.011):
                self.box((W, 0.022, 0.012), bar, (W / 2, y, H - 0.006))
            for x in (0.011, W - 0.011):
                self.box((0.022, D, 0.012), bar, (x, D / 2, H - 0.006))

    def panels(self, cells, col='#f6f9ff', strength=30.0):
        """60 cm LED panels dropped into the grid's cells: an aluminium frame, the lit diffuser"""
        for (x, y) in cells:
            self.box((0.576, 0.576, 0.01), 'alu', (x, y, H - 0.005))
            self.box((0.54, 0.54, 0.002), 'emit/%s/%g' % (col, strength), (x, y, H - 0.011))

    def downlights(self, strength=25.0, nx=4, ny=3, col='#fff3e0'):
        """round downlights recessed in the gypsum: a white trim ring, the lit disc, on a grid clear of the walls"""
        for i in range(nx):
            for j in range(ny):
                x = 0.9 + i * (W - 1.8) / (nx - 1); y = 1.0 + j * (D - 2.0) / (ny - 1)
                self.cyl(0.09, 0.09, 0.005, 'paint_white', at=(x, y, H - 0.005))
                self.cyl(0.068, 0.068, 0.004, 'emit/%s/%g' % (col, strength), at=(x, y, H - 0.008))

    def box(self, size, key, at, **kw):
        self.b.box(size, key, at=(at[0], at[1], at[2] - size[2] / 2), **kw)

    def cyl(self, r1, r2, h, key, at, **kw):
        self.b.cyl(r1, r2, h, key, at=at, **kw)

    def goods(self, x0, x1, y0, y1, z, hmax, palette, kind='box', fill=0.9):
        """a row of goods standing on a shelf from x0 to x1 (or along y if the shelf runs along y)"""
        r = self.rng
        along_x = (x1 - x0) >= (y1 - y0)
        L = (x1 - x0) if along_x else (y1 - y0)
        dep = (y1 - y0) if along_x else (x1 - x0)
        t = 0.02
        while t < L - 0.05:
            if kind == 'book':
                w = r.uniform(0.025, 0.05); h = r.uniform(0.6, 1.0) * hmax; d = dep * r.uniform(0.7, 0.9)
            elif kind == 'shoe':
                w = 0.28; h = 0.11; d = 0.12
            else:
                w = r.uniform(0.06, 0.16); h = r.uniform(0.45, 1.0) * hmax; d = dep * r.uniform(0.6, 0.9)
            col = r.choice(palette)
            n = 1 if kind in ('book', 'shoe') else r.randint(1, 3)          # (a few of the same, side by side)
            for _ in range(n):
                if t + w > L - 0.02:
                    break
                if r.random() < fill:
                    if along_x:
                        at = (x0 + t + w / 2, (y0 + y1) / 2, z + h / 2)
                        size = (w * 0.94, d, h)
                    else:
                        at = ((x0 + x1) / 2, y0 + t + w / 2, z + h / 2)
                        size = (d, w * 0.94, h)
                    if kind == 'shoe':
                        self.box(size if along_x else (size[0], size[1], size[2]), col + '/0.45', at, bevel=0.03)
                    else:
                        self.box(size, col + ('/0.7' if kind == 'book' else '/0.4'), at, bevel=0.004)
                t += w
            t += r.uniform(0.0, 0.03)

    def shelves(self, x0, x1, y0, y1, levels, z0, dz, key, palette, kind='box', back=True):
        """a bookcase / shelving unit against a wall: shelves from x0..x1 (or along y), its levels filled"""
        along_x = (x1 - x0) >= (y1 - y0)
        for k in range(levels):
            z = z0 + k * dz
            self.box((x1 - x0, y1 - y0, 0.025), key, ((x0 + x1) / 2, (y0 + y1) / 2, z))
            self.goods(x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, z + 0.0125, dz - 0.06, palette, kind)
        top = z0 + levels * dz
        self.box((x1 - x0, y1 - y0, 0.03), key, ((x0 + x1) / 2, (y0 + y1) / 2, top))
        for s in (0, 1):                                                    # (the uprights)
            if along_x:
                self.box((0.03, y1 - y0, top), key, ((x0, x1)[s], (y0 + y1) / 2, top / 2))
            else:
                self.box((x1 - x0, 0.03, top), key, ((x0 + x1) / 2, (y0, y1)[s], top / 2))

    def ceiling_panels(self, n, col, strength, size=(1.2, 0.3)):
        for i in range(n):
            for j in range(2):
                x = W * (i + 0.5) / n; y = D * (0.3 + 0.4 * j)
                self.box((size[0], size[1], 0.03), 'emit/%s/%g' % (col, strength), (x, y, H - 0.02))

    def done(self):
        return self.b.done()


def lamp(kind, at, energy, size=1.0, col=(1.0, 0.92, 0.8), rot=(0, 0, 0)):
    L = bpy.data.lights.new('L', kind); L.energy = energy; L.color = col
    if kind == 'AREA':
        L.size = size
    if kind == 'SPOT':
        L.spot_size = math.radians(70); L.spot_blend = 0.6
    o = bpy.data.objects.new('L', L); o.location = at; o.rotation_euler = rot
    bpy.context.scene.collection.objects.link(o)
    return o


def daylight():
    """the day coming in through the window (the window wall at y = 0): a shop's wide one, a flat's"""
    L = bpy.data.lights.new('Day', 'AREA'); L.shape = 'RECTANGLE'
    if ROOMS:
        L.size = 1.8; L.size_y = 1.5; L.energy = 700
    else:
        L.size = W - 0.9; L.size_y = 2.8; L.energy = 900
    L.color = (0.92, 0.96, 1.0)
    o = bpy.data.objects.new('Day', L); o.location = (W / 2, 0.08, 1.55 if ROOMS else 1.9); o.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.scene.collection.objects.link(o)


# ---------------------------------------------------------------- the shops
def cafe():
    R = Room('cafe', 'porcelain', walls='#e8dccb', ceiling='gypsum', ftint='0.95,0.91,0.85')
    r = R.rng
    # counter along the back, its top marble, a pastry case and the espresso machine on it
    R.box((4.6, 0.7, 1.0), 'wood', (3.1, 4.95, 0.5))
    R.box((4.8, 0.8, 0.05), 'marble', (3.1, 4.95, 1.025))
    R.box((1.6, 0.6, 0.45), 'glass', (1.75, 4.85, 1.28))
    for i in range(10):
        R.box((0.12, 0.12, 0.06), r.choice(['#c98a4a', '#8a4a2a', '#e9cfa0', '#f2e6d0', '#b5651d']) + '/0.6',
              (1.05 + 0.15 * i, 4.8, 1.09), bevel=0.02)
    R.box((0.55, 0.45, 0.45), 'steel', (4.2, 4.95, 1.27), bevel=0.02)
    R.box((0.55, 0.05, 0.12), 'paint_black', (4.2, 4.7, 1.4))
    for i in range(6):                                                       # cups
        R.cyl(0.04, 0.035, 0.08, '#efefea/0.3', at=(4.75 + 0.1 * (i % 3), 5.0 + 0.1 * (i // 3), 1.05))
    # shelves with cups and jars on the back wall, menu boards over them
    for z in (1.45, 1.8):
        R.box((3.2, 0.25, 0.03), 'wood', (3.3, 5.85, z))
        for i in range(14):
            R.cyl(0.045, 0.04, 0.1, r.choice(['#efefea/0.3', '#c8a24a/0.3', '#7a3a2a/0.4']), at=(1.85 + 0.21 * i, 5.85, z + 0.015))
    for k, x in enumerate((1.6, 3.3, 5.0)):
        R.box((1.5, 0.04, 0.8), '#1c1d1f/0.8', (x, 5.97, 2.55))
        for j in range(5):
            R.box((r.uniform(0.6, 1.2), 0.01, 0.035), '#efefea/0.6', (x - 0.1, 5.945, 2.8 - j * 0.11))
    # pendant lamps over the counter
    for x in (1.6, 3.1, 4.6):
        R.cyl(0.006, 0.006, 0.7, 'paint_black', at=(x, 4.9, H - 0.7))
        R.cyl(0.22, 0.04, 0.22, 'paint_black', at=(x, 4.9, H - 0.92), caps=False)
        R.b.ball(0.06, 'emit/#ffd9a0/40', at=(x, 4.9, H - 0.86))
        lamp('POINT', (x, 4.9, H - 0.95), 60, col=(1.0, 0.85, 0.65))
    # small tables and chairs by the walls
    for (x, y) in ((0.9, 1.3), (0.9, 2.9), (5.7, 1.3), (5.7, 2.9)):
        R.cyl(0.35, 0.35, 0.03, 'marble', at=(x, y, 0.74))
        R.cyl(0.03, 0.03, 0.74, 'iron', at=(x, y, 0))
        R.cyl(0.25, 0.25, 0.02, 'iron', at=(x, y, 0))
        for s in (-1, 1):
            cy = y + s * 0.55
            R.box((0.42, 0.42, 0.04), 'wood', (x, cy, 0.46))
            R.box((0.42, 0.04, 0.45), 'wood', (x, cy + s * 0.2, 0.7))
            for dx in (-0.18, 0.18):
                for dy in (-0.18, 0.18):
                    R.cyl(0.015, 0.015, 0.46, 'iron', at=(x + dx, cy + dy, 0))
    R.cyl(0.25, 0.2, 0.5, 'concrete_dark', at=(6.2, 5.7, 0))                  # a plant
    R.b.ball(0.45, 'leaf', at=(6.2, 5.7, 1.0), noise=0.3, seed=3)
    R.downlights(25)
    lamp('AREA', (W / 2, D / 2, H - 0.05), 700, size=3.0, col=(1.0, 0.9, 0.78), rot=(0, 0, 0))
    return R.done()


def market():
    R = Room('market', 'terrazzo', walls='#eef0ee', ceiling='grid')
    # (the room's middle kept open: the game sees the shop as its box's walls, from its middle)
    # tall shelving along both side walls, full of goods
    for x0, x1 in ((0.02, 0.5), (W - 0.5, W - 0.02)):
        R.shelves(x0, x1, 0.8, 4.4, 5, 0.2, 0.38, 'paint_white', PRODUCTS)
    # a low display of goods at the back of the floor
    R.box((2.6, 0.9, 0.12), 'paint_grey', (3.3, 4.15, 0.06))
    for side in (-1, 1):
        y0, y1 = 4.15 + side * 0.03, 4.15 + side * 0.44
        R.shelves(1.95, 4.65, min(y0, y1), max(y0, y1), 2, 0.2, 0.42, 'paint_white', PRODUCTS)
    # lit fridges along the back wall: open cabinets, glass doors
    for k in range(4):
        x = 0.95 + k * 1.57
        R.box((1.5, 0.05, 2.1), 'emit/#f2f6ff/2.5', (x, 5.95, 1.05))                  # (the lit back)
        for dx in (-0.73, 0.73):
            R.box((0.04, 0.7, 2.1), 'paint_white', (x + dx, 5.6, 1.05))
        R.box((1.5, 0.7, 0.25), 'paint_white', (x, 5.6, 0.125))
        R.box((1.5, 0.7, 0.3), 'paint_white', (x, 5.6, 2.25))
        for z in (0.27, 0.72, 1.17, 1.62):
            R.box((1.42, 0.62, 0.02), 'glass', (x, 5.6, z))
            R.goods(x - 0.68, x + 0.68, 5.35, 5.8, z + 0.01, 0.34, PRODUCTS)
        R.box((1.44, 0.02, 1.85), 'glass', (x, 5.26, 1.2))
        R.box((0.035, 0.05, 1.85), 'alu', (x, 5.25, 1.2))
    # the till by the window, a stand of crates of fruit
    R.box((1.6, 0.6, 0.95), 'paint_grey', (5.4, 1.1, 0.475))
    R.box((1.7, 0.7, 0.04), 'plastic_black', (5.4, 1.1, 0.97))
    R.box((0.3, 0.25, 0.25), 'plastic_black', (5.2, 1.1, 1.12))
    for k in range(3):
        R.box((0.5, 0.4, 0.25), 'wood_light', (1.0 + k * 0.55, 1.0, 0.55))
        for j in range(8):
            R.b.ball(0.05, R.rng.choice(['#c8322a/0.4', '#e9b92c/0.4', '#e5772a/0.4', '#8bc34a/0.4']),
                     at=(0.85 + k * 0.55 + (j % 4) * 0.1, 0.92 + (j // 4) * 0.15, 0.72))
    R.box((1.8, 0.45, 0.4), 'wood_light', (1.55, 1.0, 0.2))
    R.panels([(x, y) for x in (0.9, 3.3, 5.7) for y in (0.9, 2.7, 5.1)], strength=30.0)
    lamp('AREA', (W / 2, D / 2, H - 0.05), 1100, size=4.0, col=(0.95, 0.98, 1.0))
    return R.done()


def clothes():
    R = Room('clothes', 'porcelain', walls='#f2efe9', ceiling='gypsum', ftint='0.98,0.94,0.85')
    r = R.rng
    # rails along the side walls and the back, hung with clothes
    for (x0, x1, y0, y1) in ((0.35, 0.35, 0.8, 5.2), (W - 0.35, W - 0.35, 0.8, 5.2), (0.8, W - 0.8, 5.55, 5.55)):
        along_y = x0 == x1
        L = (y1 - y0) if along_y else (x1 - x0)
        if along_y:
            R.cyl(0.015, 0.015, L, 'chrome', at=(x0, y0, 1.65), rot=K.RX(-90))
        else:
            R.cyl(0.015, 0.015, L, 'chrome', at=(x0, y0, 1.65), rot=K.RY(90))
        t = 0.1
        while t < L - 0.1:
            col = r.choice(CLOTHES); ln = r.uniform(0.6, 1.0)
            for _ in range(r.randint(2, 5)):
                if t > L - 0.1:
                    break
                if along_y:
                    R.box((0.48, 0.03, ln), col + '/0.9', (x0, y0 + t, 1.6 - ln / 2), bevel=0.01)
                else:
                    R.box((0.03, 0.48, ln), col + '/0.9', (x0 + t, y0, 1.6 - ln / 2), bevel=0.01)
                t += 0.06
            t += 0.08
    # shelves of folded clothes over the rails
    for x0, x1 in ((0.05, 0.45), (W - 0.45, W - 0.05)):
        for z in (2.0, 2.4):
            R.box((x1 - x0, 4.4, 0.03), 'wood_light', ((x0 + x1) / 2, 3.0, z))
            for k in range(10):
                R.box((0.32, 0.3, 0.12 * r.randint(1, 3)), r.choice(CLOTHES) + '/0.9', ((x0 + x1) / 2, 1.0 + k * 0.42, z + 0.07), bevel=0.02)
    # a table of folded clothes, mirror on the back wall
    R.box((1.8, 0.9, 0.08), 'wood_light', (3.3, 4.4, 0.8))
    for dx in (-0.8, 0.8):
        R.box((0.08, 0.8, 0.8), 'wood_light', (3.3 + dx, 4.4, 0.4))
    for k in range(6):
        R.box((0.32, 0.3, 0.06 * r.randint(2, 5)), r.choice(CLOTHES) + '/0.9', (2.6 + (k % 3) * 0.6, 4.2 + (k // 3) * 0.4, 0.98), bevel=0.02)
    R.box((1.2, 0.02, 2.0), 'chrome', (3.3, 5.97, 1.3))
    # mannequins by the window
    for x in (1.3, 5.3):
        R.cyl(0.18, 0.18, 0.02, 'paint_black', at=(x, 0.9, 0))
        R.cyl(0.015, 0.015, 0.8, 'chrome', at=(x, 0.9, 0))
        R.cyl(0.16, 0.2, 0.7, '#efefea/0.3', at=(x, 0.9, 0.8))
        R.box((0.46, 0.24, 0.55), r.choice(CLOTHES) + '/0.9', (x, 0.9, 1.25), bevel=0.08)
        R.b.ball(0.11, '#efefea/0.3', at=(x, 0.9, 1.7))
    R.downlights(25)
    lamp('AREA', (W / 2, D / 2, H - 0.05), 800, size=3.5, col=(1.0, 0.94, 0.86))
    for x in (1.3, 5.3):
        lamp('SPOT', (x, 1.6, H - 0.1), 120, col=(1.0, 0.92, 0.8), rot=(math.radians(25), 0, 0))
    return R.done()


def pharmacy():
    R = Room('pharmacy', 'porcelain', walls='#f4f6f6', ceiling='gypsum', ftint='0.76,0.76,0.77')
    # white shelving on the side walls and the back
    for x0, x1 in ((0.02, 0.42), (W - 0.42, W - 0.02)):
        R.shelves(x0, x1, 0.5, 5.5, 6, 0.3, 0.33, 'plastic_white', PASTEL)
    R.shelves(0.6, W - 0.6, D - 0.42, D - 0.02, 6, 0.3, 0.33, 'plastic_white', PASTEL)
    # the counter
    R.box((3.6, 0.6, 1.0), 'plastic_white', (3.3, 4.6, 0.5))
    R.box((3.7, 0.65, 0.04), '#cfe3ee/0.2', (3.3, 4.6, 1.02))
    R.box((0.35, 0.3, 0.3), 'plastic_black', (2.3, 4.6, 1.19))
    # the green cross
    R.box((0.6, 0.06, 0.2), 'emit/#2fd56a/8', (3.3, D - 0.46, 2.65))
    R.box((0.2, 0.06, 0.6), 'emit/#2fd56a/8', (3.3, D - 0.46, 2.65))
    R.downlights(30, col='#f4f9ff')
    lamp('AREA', (W / 2, D / 2, H - 0.05), 1200, size=4.0, col=(0.96, 0.98, 1.0))
    return R.done()


def books():
    R = Room('books', 'terrazzo', walls='#e9e1d2', ceiling='grid')
    r = R.rng
    for x0, x1 in ((0.02, 0.36), (W - 0.36, W - 0.02)):
        R.shelves(x0, x1, 0.4, 5.6, 7, 0.1, 0.36, 'wood', BOOKS, kind='book')
    R.shelves(0.5, W - 0.5, D - 0.36, D - 0.02, 7, 0.1, 0.36, 'wood', BOOKS, kind='book')
    # tables of books, a reading lamp
    for (x, y) in ((1.6, 4.2), (5.0, 4.2)):
        R.box((1.2, 0.8, 0.05), 'wood', (x, y, 0.76))
        for dx in (-0.55, 0.55):
            for dy in (-0.35, 0.35):
                R.box((0.05, 0.05, 0.76), 'wood', (x + dx, y + dy, 0.38))
        for k in range(6):
            n = r.randint(2, 6)
            for j in range(n):
                R.box((0.22, 0.3, 0.035), r.choice(BOOKS) + '/0.7', (x - 0.4 + (k % 3) * 0.4, y - 0.18 + (k // 3) * 0.36, 0.8 + 0.035 * j + 0.0175), bevel=0.003)
    R.box((2.0, 1.0, 0.02), 'canvas_red', (3.3, 4.2, 0.005))                 # a rug
    for i in range(3):
        R.cyl(0.25, 0.06, 0.25, '#2f5a3a/0.4', at=(1.4 + i * 1.9, 3.0, H - 0.75), caps=False)
        R.b.ball(0.06, 'emit/#ffd9a0/40', at=(1.4 + i * 1.9, 3.0, H - 0.7))
        R.cyl(0.006, 0.006, 0.5, 'paint_black', at=(1.4 + i * 1.9, 3.0, H - 0.5))
        lamp('POINT', (1.4 + i * 1.9, 3.0, H - 0.8), 45, col=(1.0, 0.85, 0.65))
    R.panels([(x, y) for x in (0.9, 3.3, 5.7) for y in (0.9, 5.1)], col='#fff1dc', strength=18.0)
    lamp('AREA', (W / 2, D / 2, H - 0.05), 550, size=3.5, col=(1.0, 0.88, 0.72))
    return R.done()


def shoes():
    R = Room('shoes', 'porcelain', walls='#ebe8e2', ceiling='gypsum', ftint='0.64,0.6,0.55')
    r = R.rng
    # lit shelves of shoes on the walls
    for (x0, x1, y0, y1) in ((0.02, 0.34, 0.6, 5.4), (W - 0.34, W - 0.02, 0.6, 5.4), (0.6, W - 0.6, D - 0.34, D - 0.02)):
        along_x = (x1 - x0) > (y1 - y0)
        for k in range(5):
            z = 0.45 + k * 0.38
            R.box((x1 - x0, y1 - y0, 0.03), 'paint_white', ((x0 + x1) / 2, (y0 + y1) / 2, z))
            # (a light strip under each shelf's front edge)
            if along_x:
                R.box((x1 - x0, 0.02, 0.01), 'emit/#fff6ea/6', ((x0 + x1) / 2, y0 + 0.02, z - 0.02))
            else:
                R.box((0.02, y1 - y0, 0.01), 'emit/#fff6ea/6', ((x1 if x0 < 1 else x0) + (-0.02 if x0 < 1 else 0.02), (y0 + y1) / 2, z - 0.02))
            L = (x1 - x0) if along_x else (y1 - y0)
            t = 0.15
            while t < L - 0.2:
                col = r.choice(['#efefea', '#1b1c1e', '#c8322a', '#2d6ab0', '#8a5a3a', '#d9cdb0', '#6a7078', '#e9b92c'])
                if along_x:
                    R.box((0.11, 0.27, 0.1), col + '/0.45', (x0 + t, (y0 + y1) / 2, z + 0.065), bevel=0.035)
                else:
                    R.box((0.27, 0.11, 0.1), col + '/0.45', ((x0 + x1) / 2, y0 + t, z + 0.065), bevel=0.035)
                t += r.uniform(0.38, 0.5)
    # low benches, a mirror
    for (x, y) in ((1.4, 3.6), (5.2, 3.6)):
        R.box((1.1, 0.5, 0.42), '#3a3a3a/0.8', (x, y, 0.21), bevel=0.04)
    R.box((0.6, 0.02, 1.6), 'chrome', (3.3, 5.6, 0.95))
    R.box((4.0, 3.0, 0.01), 'canvas_white', (3.3, 3.2, 0.005))
    R.downlights(25)
    lamp('AREA', (W / 2, D / 2, H - 0.05), 800, size=3.5, col=(1.0, 0.95, 0.88))
    return R.done()


BUILD = dict(cafe=cafe, market=market, clothes=clothes, pharmacy=pharmacy, books=books, shoes=shoes)


# ---------------------------------------------------------------- the flats' rooms (ROOMS=1)
FABRIC = ['#6a7078', '#8a5a3a', '#2d4a6a', '#a89a84', '#5a6a4a', '#7a3a3a', '#d9cdb0', '#3a3a3a']
WALLS = ['#efe9df/0.85', '#e8ecef/0.85', '#f2efe9/0.85', '#e9e2d6/0.85', '#e3ebe6/0.85']


def picture(R, at, size, along_x=True):
    """a framed picture on a wall"""
    r = R.rng
    w, h = size
    if along_x:
        R.box((w + 0.06, 0.03, h + 0.06), 'paint_black', at)
        R.box((w, 0.035, h), r.choice(['#c8a24a', '#2d6ab0', '#2f8a5a', '#c8322a', '#d9cdb0']) + '/0.6', at)
    else:
        R.box((0.03, w + 0.06, h + 0.06), 'paint_black', at)
        R.box((0.035, w, h), r.choice(['#c8a24a', '#2d6ab0', '#2f8a5a', '#c8322a', '#d9cdb0']) + '/0.6', at)


def ceiling_lamp(R, x, y, on=True):
    R.cyl(0.006, 0.006, 0.45, 'paint_black', at=(x, y, H - 0.45))
    R.cyl(0.18, 0.05, 0.18, '#efefea/0.4', at=(x, y, H - 0.62), caps=False)
    R.b.ball(0.05, 'emit/#ffe0b0/30', at=(x, y, H - 0.56))


def living():
    R = Room('living', 'wood', walls=R0().choice(WALLS))
    r = R.rng; f = r.choice(FABRIC)
    # a sofa against the back wall, a coffee table on a rug, the TV on a cabinet on the left wall
    R.box((2.2, 0.85, 0.42), f + '/0.9', (1.8, 4.0, 0.21), bevel=0.04)
    R.box((2.2, 0.22, 0.45), f + '/0.9', (1.8, 4.33, 0.62), bevel=0.05)
    for dx in (-1.0, 1.0):
        R.box((0.2, 0.85, 0.25), f + '/0.9', (1.8 + dx, 4.0, 0.55), bevel=0.05)
    for k in range(3):
        R.box((0.42, 0.14, 0.35), r.choice(FABRIC) + '/0.9', (1.2 + k * 0.6, 4.15, 0.72), bevel=0.06)
    R.box((2.0, 1.4, 0.01), r.choice(['canvas_white', 'canvas_red', 'canvas_blue']), (1.8, 2.9, 0.005))
    R.box((1.0, 0.55, 0.04), 'wood', (1.8, 3.0, 0.42))
    for dx in (-0.45, 0.45):
        R.box((0.04, 0.5, 0.4), 'wood', (1.8 + dx, 3.0, 0.2))
    R.box((0.45, 1.6, 0.5), 'wood_light', (0.25, 2.4, 0.25))
    R.box((0.06, 1.2, 0.7), 'plastic_black', (0.1, 2.4, 0.95))
    R.box((0.3, 0.9, 0.03), 'wood_light', (0.17, 1.2, 1.4))
    R.goods(0.05, 0.3, 0.8, 1.6, 1.42, 0.25, BOOKS, kind='book')
    picture(R, (1.8, D - 0.02, 1.7), (1.0, 0.7))
    R.cyl(0.18, 0.15, 0.35, 'concrete', at=(3.3, 4.2, 0))
    R.b.ball(0.35, 'leaf', at=(3.3, 4.2, 0.75), noise=0.3, seed=5)
    R.cyl(0.015, 0.015, 1.5, 'paint_black', at=(3.3, 3.4, 0))                # floor lamp
    R.cyl(0.18, 0.12, 0.25, '#efe9df/0.6', at=(3.3, 3.4, 1.4), caps=False)
    ceiling_lamp(R, 1.8, 2.4)
    lamp('POINT', (1.8, 2.4, H - 0.65), 25, col=(1.0, 0.86, 0.68))
    return R.done()


def bedroom():
    R = Room('bedroom', 'wood_light', walls=R0().choice(WALLS))
    r = R.rng
    duvet = r.choice(['#efefea', '#d9cdb0', '#a8bccf', '#c9b8a8', '#8a9a8a'])
    R.box((1.6, 2.0, 0.3), 'wood', (1.8, 3.45, 0.15))
    R.box((1.55, 1.95, 0.22), '#efefea/0.9', (1.8, 3.45, 0.41))
    R.box((1.62, 1.5, 0.08), duvet + '/0.9', (1.8, 3.2, 0.55), bevel=0.04)
    for dx in (-0.4, 0.4):
        R.box((0.55, 0.35, 0.14), '#f4f2ee/0.9', (1.8 + dx, 4.2, 0.58), bevel=0.06)
    R.box((1.7, 0.08, 0.9), 'wood', (1.8, 4.47, 0.75))                       # headboard
    for dx in (-1.15, 1.15):                                                  # bedside tables and lamps
        R.box((0.45, 0.4, 0.5), 'wood', (1.8 + dx, 4.2, 0.25))
        R.cyl(0.08, 0.08, 0.25, '#efe9df/0.6', at=(1.8 + dx, 4.2, 0.5))
        R.b.ball(0.08, 'emit/#ffd9a0/8', at=(1.8 + dx, 4.2, 0.85))
    R.box((0.6, 1.6, 2.2), 'paint_white', (W - 0.3, 1.6, 1.1))                # wardrobe
    R.box((0.02, 0.02, 0.3), 'chrome', (W - 0.62, 1.55, 1.1))
    R.box((0.02, 0.02, 0.3), 'chrome', (W - 0.62, 1.65, 1.1))
    R.box((1.6, 1.0, 0.01), r.choice(['canvas_white', 'canvas_blue']), (1.8, 2.0, 0.005))
    picture(R, (1.8, D - 0.02, 1.85), (0.9, 0.5))
    ceiling_lamp(R, 1.8, 2.2)
    lamp('POINT', (1.8, 2.2, H - 0.65), 18, col=(1.0, 0.86, 0.68))
    return R.done()


def kitchen():
    R = Room('kitchen', 'terrazzo', walls=R0().choice(WALLS))
    r = R.rng
    cab = r.choice(['paint_white', 'wood_light', '#8a9a8a/0.5', '#2d4a6a/0.5'])
    # cabinets along the left wall and the back, a fridge, a table with chairs
    R.box((0.6, 3.2, 0.88), cab, (0.3, 2.6, 0.44))
    R.box((0.62, 3.2, 0.04), 'marble', (0.31, 2.6, 0.9))
    R.box((0.35, 3.2, 0.7), cab, (0.18, 2.6, 1.85))
    R.box((0.02, 2.0, 0.55), r.choice(['#e8ecef/0.2', '#d9cdb0/0.3']), (0.02, 2.4, 1.2))   # tiles behind
    R.box((2.4, 0.6, 0.88), cab, (1.8, 4.2, 0.44))
    R.box((2.4, 0.62, 0.04), 'marble', (1.8, 4.19, 0.9))
    R.box((0.7, 0.7, 1.9), 'steel', (W - 0.4, 4.15, 0.95))
    R.box((0.55, 0.4, 0.04), 'iron', (0.3, 3.3, 0.93))                        # hob
    R.box((0.4, 0.35, 0.3), 'steel', (2.4, 4.25, 1.07))                       # microwave
    R.cyl(0.45, 0.45, 0.04, 'wood', at=(2.6, 1.7, 0.74))
    R.cyl(0.04, 0.04, 0.74, 'paint_black', at=(2.6, 1.7, 0))
    for (dx, dy) in ((0.7, 0), (-0.7, 0), (0, 0.7)):
        R.box((0.42, 0.42, 0.04), 'wood', (2.6 + dx, 1.7 + dy, 0.46))
        R.box((0.42, 0.04, 0.4), 'wood', (2.6 + dx, 1.7 + dy + (0.2 if dy >= 0 else -0.2), 0.68))
    ceiling_lamp(R, 2.0, 2.2)
    lamp('POINT', (2.0, 2.2, H - 0.65), 25, col=(1.0, 0.9, 0.75))
    return R.done()


def study():
    R = Room('study', 'wood', walls=R0().choice(WALLS))
    # a desk against the right wall with a screen, a chair, bookshelves on the left
    R.box((0.7, 1.4, 0.04), 'wood_light', (W - 0.38, 2.6, 0.74))
    for dy in (-0.65, 0.65):
        R.box((0.65, 0.04, 0.72), 'paint_white', (W - 0.38, 2.6 + dy, 0.36))
    R.box((0.05, 0.6, 0.38), 'plastic_black', (W - 0.15, 2.6, 1.0))
    R.box((0.03, 0.55, 0.33), 'emit/#cfe3ff/2', (W - 0.18, 2.6, 1.0))
    R.box((0.2, 0.45, 0.02), 'plastic_black', (W - 0.45, 2.6, 0.77))
    R.box((0.5, 0.5, 0.08), 'plastic_black', (W - 1.1, 2.6, 0.5))
    R.box((0.08, 0.5, 0.5), 'plastic_black', (W - 0.85, 2.6, 0.8))
    R.shelves(0.02, 0.36, 0.6, 4.2, 6, 0.1, 0.36, 'wood', BOOKS, kind='book')
    R.cyl(0.15, 0.13, 0.3, 'concrete', at=(W - 0.3, 4.2, 0))
    R.b.ball(0.3, 'leaf', at=(W - 0.3, 4.2, 0.6), noise=0.3, seed=7)
    picture(R, (1.8, D - 0.02, 1.7), (0.8, 0.6))
    ceiling_lamp(R, 1.8, 2.2)
    lamp('POINT', (1.8, 2.2, H - 0.65), 22, col=(1.0, 0.9, 0.78))
    return R.done()


def dining():
    R = Room('dining', 'terrazzo', walls=R0().choice(WALLS))
    r = R.rng
    R.box((1.8, 0.9, 0.05), 'wood', (1.8, 3.5, 0.75))
    for dx in (-0.8, 0.8):
        for dy in (-0.38, 0.38):
            R.box((0.06, 0.06, 0.73), 'wood', (1.8 + dx, 3.5 + dy, 0.365))
    for dx in (-0.5, 0.5):
        for s in (-1, 1):
            cy = 3.5 + s * 0.65
            R.box((0.42, 0.42, 0.04), 'wood', (1.8 + dx, cy, 0.46))
            R.box((0.42, 0.04, 0.5), 'wood', (1.8 + dx, cy + s * 0.2, 0.73))
    R.box((1.4, 0.45, 0.85), 'wood', (1.8, D - 0.25, 0.425))                  # sideboard
    for k in range(4):
        R.cyl(0.06, 0.05, 0.2, r.choice(['#efefea/0.3', '#2d6ab0/0.3', '#c8a24a/0.3']), at=(1.3 + k * 0.33, D - 0.25, 0.85))
    picture(R, (1.8, D - 0.02, 1.8), (1.2, 0.7))
    R.cyl(0.25, 0.25, 0.02, 'plastic_white', at=(1.8, 3.5, 0.78))             # a plate of fruit
    ceiling_lamp(R, 1.8, 3.5)
    lamp('POINT', (1.8, 3.5, H - 0.65), 25, col=(1.0, 0.86, 0.68))
    return R.done()


def kids():
    R = Room('kids', 'wood_light', walls=R0().choice(['#e3ebf3/0.85', '#f3e9e3/0.85', '#e6f0e2/0.85']))
    r = R.rng
    R.box((0.95, 1.95, 0.35), 'paint_white', (0.55, 3.4, 0.175))
    R.box((0.9, 1.9, 0.12), r.choice(['#2d6ab0', '#c8322a', '#e9b92c', '#2f8a5a']) + '/0.9', (0.55, 3.4, 0.41), bevel=0.04)
    R.box((0.5, 0.3, 0.12), '#f4f2ee/0.9', (0.55, 4.15, 0.5), bevel=0.05)
    R.box((1.2, 0.35, 1.2), 'paint_white', (2.4, D - 0.2, 0.6))
    R.goods(1.85, 2.95, D - 0.36, D - 0.05, 0.62, 0.3, PRODUCTS)
    R.goods(1.85, 2.95, D - 0.36, D - 0.05, 0.02, 0.3, PRODUCTS)
    R.box((1.4, 1.2, 0.01), r.choice(['canvas_blue', 'canvas_yellow', 'canvas_green']), (2.2, 2.4, 0.005))
    for k in range(6):                                                         # toys on the floor
        R.box((0.18, 0.18, 0.18), r.choice(PRODUCTS) + '/0.4', (1.8 + (k % 3) * 0.35, 2.2 + (k // 3) * 0.4, 0.09 + 0.18 * (k % 2)), bevel=0.02)
    R.box((0.6, 0.45, 0.04), 'wood_light', (W - 0.32, 1.6, 0.6))
    picture(R, (W - 0.02, 3.0, 1.6), (0.7, 0.5), along_x=False)
    ceiling_lamp(R, 1.8, 2.2)
    lamp('POINT', (1.8, 2.2, H - 0.65), 22, col=(1.0, 0.9, 0.78))
    return R.done()


def R0():
    return random.Random(len(bpy.data.objects))


BUILD.update(living=living, bedroom=bedroom, kitchen=kitchen, study=study, dining=dining, kids=kids)


# ---------------------------------------------------------------- rendering
def setup():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.angle = 2 * math.atan(GUARD); cam.data.sensor_fit = 'HORIZONTAL'
    cam.location = C
    return sc, cam


FACES = [('px', (1, 0, 0), (0, 0, 1)), ('nx', (-1, 0, 0), (0, 0, 1)), ('py', (0, 1, 0), (0, 0, 1)),
         ('ny', (0, -1, 0), (0, 0, 1)), ('pz', (0, 0, 1), (0, 1, 0)), ('nz', (0, 0, -1), (0, 1, 0))]


def render_faces(sc, cam, tag):
    out = {}
    for name, fwd, up in FACES:
        # (the camera looks along its -z: its x is the face's right, its y the face's up)
        cam.rotation_mode = 'QUATERNION'
        f = Vector(fwd); u = Vector(up)
        r = f.cross(u).normalized(); u = r.cross(f).normalized()
        M = Matrix((r, u, -f)).transposed()                 # columns: camera x = right, y = up, z = backward
        cam.rotation_quaternion = M.to_quaternion()
        bpy.context.view_layer.update()
        mw = cam.matrix_world
        R_ = [round(x, 6) for x in mw.col[0][:3]]; U_ = [round(x, 6) for x in mw.col[1][:3]]; F_ = [round(-x, 6) for x in mw.col[2][:3]]
        path = os.path.join(TMP, '%s_%s.exr' % (tag, name))
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(path); px = np.array(im.pixels[:], np.float32).reshape(SIZE, SIZE, 4)[..., :3]
        bpy.data.images.remove(im)
        out[name] = dict(px=px, F=F_, R=R_, U=U_)
    return out


def clear_scene():
    for o in list(bpy.data.objects):
        if o.name != 'Cam':
            bpy.data.objects.remove(o, do_unlink=True)


def to_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


TMP = os.path.join(OUT, '_%s_tmp' % STEM); os.makedirs(TMP, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc, cam = setup()
names = ONLY or SHOPS
ATLAS = np.zeros((3 * 2 * SIZE, 2 * 3 * SIZE, 3), np.float32)      # 3 rows of shops, 2 shops a row; a shop 3 x 2 faces
info = dict(room=[W, D, H], camera=list(C), guard=GUARD, size=SIZE, shops=SHOPS, faces=[], atlas=[2 * 3 * SIZE, 3 * 2 * SIZE],
            axes='Blender: x along the street (right, seen from outside), y into the room, z up', stats={})
for si, s in enumerate(SHOPS):
    if s not in names:
        continue
    clear_scene()
    daylight()
    ob = BUILD[s]()
    log(s, len(ob.data.polygons), 'faces')
    F = render_faces(sc, cam, s)
    bx, by = (si % 2) * 3 * SIZE, (si // 2) * 2 * SIZE
    # (each shop exposed to the same mean light, MEAN: the lamps' watts are only relative; the game sets how bright
    # a shop is against the street)
    lum = np.mean([(F[n]['px'] @ np.array([0.2126, 0.7152, 0.0722])).mean() for n in F])
    for n in F:
        F[n]['px'] = F[n]['px'] * (MEAN / lum)
    for fi, (name, _, _) in enumerate(FACES):
        col, row = fi % 3, fi // 3
        # (the atlas' rows go down from the top: image row 0 is the top; Blender's pixels go up)
        ATLAS[by + row * SIZE: by + (row + 1) * SIZE, bx + col * SIZE: bx + (col + 1) * SIZE] = F[name]['px'][::-1]
    info['stats'][s] = dict(exposed=round(float(MEAN / lum), 5), mean=[round(float(v), 4) for v in np.mean([F[n]['px'].reshape(-1, 3).mean(0) for n in F], 0)],
                            p99=round(float(np.percentile(np.concatenate([F[n]['px'].ravel() for n in F]), 99)), 3))
    log(s, info['stats'][s])
    if not info['faces']:
        info['faces'] = [dict(name=n, F=F[n]['F'], R=F[n]['R'], U=F[n]['U'], col=fi % 3, row=fi // 3) for fi, (n, _, _) in enumerate(FACES)]
img = (to_srgb(ATLAS) * 255 + 0.5).astype(np.uint8)
raw = os.path.join(TMP, 'atlas.rgb')
img.tofile(raw)
subprocess.run(['convert', '-size', '%dx%d' % (img.shape[1], img.shape[0]), '-depth', '8', 'rgb:' + raw, '-quality', '90',
                os.path.join(OUT, STEM + ('.jpg' if not ONLY else '_test.jpg'))], check=True)
json.dump(info, open(os.path.join(OUT, STEM + ('.json' if not ONLY else '_test.json')), 'w'), indent=1)
log('wrote', os.path.join(OUT, STEM + '.jpg'))

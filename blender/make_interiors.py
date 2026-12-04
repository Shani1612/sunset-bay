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
W, D, H = 6.6, 6.0, 3.4                      # the room
C = Vector((W / 2, 3.0, 1.55))               # the camera: the room's middle, at eye height
GUARD = 1.1                                  # tan of each face's half angle (1: exactly 90 degrees)
MEAN = 0.22                                  # each shop's mean light (linear)
SHOPS = ['cafe', 'market', 'clothes', 'pharmacy', 'books', 'shoes']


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


EXTRA = {}
_KIT = K.material


def mat(key):
    """propkit's materials, and this script's own (emission, glass, plain colours by '#rrggbb')."""
    if key in EXTRA:
        return EXTRA[key]
    if key.startswith('#'):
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
class Room:
    """A shop being made: boxes by their centres (propkit's by their bottoms), cylinders from their bottoms."""
    def __init__(self, name, floor, walls='paint_white', ceiling='paint_white'):
        self.b = K.Build(name)
        self.box((W, D, 0.1), floor, (W / 2, D / 2, -0.05))
        self.box((W, D, 0.1), ceiling, (W / 2, D / 2, H + 0.05))
        self.box((0.1, D, H), walls, (-0.05, D / 2, H / 2))
        self.box((0.1, D, H), walls, (W + 0.05, D / 2, H / 2))
        self.box((W, 0.1, H), walls, (W / 2, D + 0.05, H / 2))
        self.box((W, 0.1, H), walls, (W / 2, -0.05, H / 2))            # (the window wall, seen from inside)
        self.box((W, 0.12, 0.12), '#d9d6cf/0.6', (W / 2, D - 0.06, 0.06))  # skirting
        self.rng = random.Random(name)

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
    """the day coming in through the shop window (the window wall at y = 0)"""
    L = bpy.data.lights.new('Day', 'AREA'); L.shape = 'RECTANGLE'; L.size = W - 0.9; L.size_y = 2.8
    L.energy = 900; L.color = (0.92, 0.96, 1.0)
    o = bpy.data.objects.new('Day', L); o.location = (W / 2, 0.08, 1.9); o.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.scene.collection.objects.link(o)


# ---------------------------------------------------------------- the shops
def cafe():
    R = Room('cafe', 'wood', walls='#e8dccb/0.8')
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
    R.ceiling_panels(2, '#fff0d8', 3.0, size=(0.6, 0.6))
    lamp('AREA', (W / 2, D / 2, H - 0.05), 700, size=3.0, col=(1.0, 0.9, 0.78), rot=(0, 0, 0))
    return R.done()


def market():
    R = Room('market', 'terrazzo', walls='#eef0ee/0.7')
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
    for i in range(3):                                                       # strip lights
        R.box((0.18, 5.0, 0.04), 'emit/#f4f8ff/5', (1.2 + i * 2.1, 3.0, H - 0.03))
    lamp('AREA', (W / 2, D / 2, H - 0.05), 1100, size=4.0, col=(0.95, 0.98, 1.0))
    return R.done()


def clothes():
    R = Room('clothes', 'wood_light', walls='#f2efe9/0.8')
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
    for i in range(4):
        for j in range(3):
            x = 0.9 + i * 1.6; y = 1.0 + j * 1.8
            R.cyl(0.07, 0.07, 0.03, 'emit/#fff3e0/25', at=(x, y, H - 0.03))
    lamp('AREA', (W / 2, D / 2, H - 0.05), 800, size=3.5, col=(1.0, 0.94, 0.86))
    for x in (1.3, 5.3):
        lamp('SPOT', (x, 1.6, H - 0.1), 120, col=(1.0, 0.92, 0.8), rot=(math.radians(25), 0, 0))
    return R.done()


def pharmacy():
    R = Room('pharmacy', 'marble', walls='#f4f6f6/0.6')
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
    R.ceiling_panels(3, '#f4f9ff', 6.0, size=(1.2, 0.6))
    lamp('AREA', (W / 2, D / 2, H - 0.05), 1200, size=4.0, col=(0.96, 0.98, 1.0))
    return R.done()


def books():
    R = Room('books', 'wood', walls='#e9e1d2/0.8')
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
    lamp('AREA', (W / 2, D / 2, H - 0.05), 550, size=3.5, col=(1.0, 0.88, 0.72))
    return R.done()


def shoes():
    R = Room('shoes', 'concrete', walls='#ebe8e2/0.7')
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
    for i in range(4):
        for j in range(3):
            R.cyl(0.07, 0.07, 0.03, 'emit/#fff3e0/25', at=(0.9 + i * 1.6, 1.0 + j * 1.8, H - 0.03))
    lamp('AREA', (W / 2, D / 2, H - 0.05), 800, size=3.5, col=(1.0, 0.95, 0.88))
    return R.done()


BUILD = dict(cafe=cafe, market=market, clothes=clothes, pharmacy=pharmacy, books=books, shoes=shoes)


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


TMP = os.path.join(OUT, '_shops_tmp'); os.makedirs(TMP, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc, cam = setup()
names = ONLY or SHOPS
ATLAS = np.zeros((3 * 2 * SIZE, 2 * 3 * SIZE, 3), np.float32)      # 3 rows of shops, 2 shops a row; a shop 3 x 2 faces
info = dict(room=[W, D, H], camera=list(C), guard=GUARD, size=SIZE, shops=SHOPS, faces=[], atlas=[2 * 3 * SIZE, 3 * 2 * SIZE],
            axes='Blender: x along the street (right, seen from outside), y into the shop, z up', stats={})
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
                os.path.join(OUT, 'shops.jpg' if not ONLY else 'shops_test.jpg')], check=True)
json.dump(info, open(os.path.join(OUT, 'shops.json' if not ONLY else 'shops_test.json'), 'w'), indent=1)
log('wrote', os.path.join(OUT, 'shops.jpg'))

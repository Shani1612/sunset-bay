"""The country town's buildings, for the game: made with blender/propkit.py, baked to one texture set, exported to
city/assets/town.glb.

    python blender/make_town.py [--size 2048] [--renders DIR]

Every model stands on its origin, its front toward -y (the game's +z), metres; the street fronts at y = 0. Original
designs, after the main streets of small farm towns:

  ShopBrick   a two-storey brick block, 10 x 16 m: a shop front (big panes on a low base, a recessed door, a
              transom), a sign band, a striped canvas awning; three tall windows upstairs with stone sills and
              lintels; a corbelled cornice
  ShopTan     the same in tan brick, two windows upstairs, a flat steel canopy instead of the awning
  ShopFalse   a one-storey shop of painted boards behind a tall false front, a porch roof on posts over the walk
  Hall        the town hall: white lap siding, 14 x 20 m, its gable to the street, steps up to double doors, tall
              windows, a small louvred cupola
  WaterTower  a steel tank on four braced legs, a catwalk round it, a cone roof; 31 m
  Elevator    a grain elevator: four concrete bins in a row, the head house over them, a steel leg and its spout,
              a low steel shed by the track
  FuelStop    a small filling station: a canopy on two posts over two pumps, a little kiosk behind
  TownLamp    an old-style street lamp: a fluted cast-iron post, a lantern (its glass lit at night by the game)

The residential lanes' houses (each centred on x, its front (porch steps) toward -y; the game reads their bounds from
town_report.json's 'bounds'):
  Cottage     a storey and a half, 9 x 7.5 m: pale blue lap siding, a steep slate roof with two dormers, a gabled hood
              on posts over the red door, shuttered windows with flower boxes, a brick chimney
  Bungalow    one storey, 11 x 9 m: sage siding, a low roof running down over a deep porch on tapered columns on
              stone piers, paired windows, a stone chimney up its side
  Foursquare  two storeys, 9 x 9 m: ochre siding on a brick base, a hip roof with a dormer, a porch across the front
              with a rail, a band between the floors
  GableHouse  two storeys with its gable to the street, 8 x 11 m: grey siding, a red roof, a round attic window, a
              porch across the front with a pediment over the steps
  School      a one-storey brick schoolhouse, 24 x 12 m: tall windows, a gabled entrance with double doors and a sign
              board, a bell cupola on the ridge
  PicketFence a 2.4 m panel of white pickets (the game lines the front yards with them)
  Shed        a small red garden shed with a white door
  Swing       a playground swing: an A-frame of steel tubes, two seats on chains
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
    'brick_red': ('#8e3f2c', 0.88, 0.0, 'brick'), 'brick_tan': ('#b98f63', 0.88, 0.0, 'brick'),
    'stone_trim': ('#d6ccb6', 0.85, 0.0, 'concrete'), 'trim_green': ('#264a3a', 0.5, 0.0, 'paint'),
    'trim_cream': ('#ece3cc', 0.5, 0.0, 'paint'), 'trim_maroon': ('#5c2124', 0.5, 0.0, 'paint'),
    'siding_white': ('#eeece4', 0.6, 0.0, 'siding'), 'siding_sage': ('#9fae94', 0.6, 0.0, 'siding'),
    'shingle': ('#4a4846', 0.9, 0.0, 'concrete'), 'tower_steel': ('#d9dcdc', 0.4, 0.3, 'paint'),
    'bin_concrete': ('#cfc8b8', 0.92, 0.0, 'concrete'), 'tin': ('#9ea4a8', 0.45, 0.75, 'galv'),
    'canopy_white': ('#f1f1ee', 0.45, 0.0, 'paint'), 'pump_red': ('#a52a24', 0.4, 0.0, 'plastic'),
    'sign_board': ('#efe6cf', 0.6, 0.0, 'paint'), 'door_wood': ('#6b4428', 0.6, 0.0, 'wood'),
    'lamp_glass': ('#fff4dc', 0.2, 0.0, 'plain'),
    # (the lanes' houses)
    'siding_blue': ('#93adc2', 0.6, 0.0, 'paint'), 'siding_sagep': ('#8fa083', 0.6, 0.0, 'paint'),
    'siding_ochre': ('#cfa968', 0.6, 0.0, 'paint'), 'siding_grey': ('#a3a6a6', 0.6, 0.0, 'paint'),
    'trim_w': ('#f2f0ea', 0.5, 0.0, 'paint'), 'shutter_navy': ('#24324a', 0.5, 0.0, 'paint'),
    'shutter_green': ('#2b4632', 0.5, 0.0, 'paint'), 'door_red': ('#8c2a22', 0.5, 0.0, 'paint'),
    'door_green': ('#2c4a33', 0.5, 0.0, 'paint'), 'roof_slate': ('#46505a', 0.9, 0.0, 'concrete'),
    'roof_brown': ('#5b4636', 0.9, 0.0, 'concrete'), 'roof_red': ('#7a3a2c', 0.88, 0.0, 'concrete'),
    'stone_pier': ('#8d8578', 0.9, 0.0, 'concrete'), 'shed_red': ('#93362a', 0.7, 0.0, 'paint'),
    'chimney_brick': ('#8a4b3a', 0.9, 0.0, 'concrete'), 'flower_pink': ('#c4486a', 0.8, 0.0, 'paint'),
    'flower_yellow': ('#e0b83a', 0.8, 0.0, 'paint'), 'leaf_box': ('#3e6a34', 0.8, 0.0, 'paint'),
    'deck_grey': ('#8a8682', 0.8, 0.0, 'wood'), 'found_grey': ('#77736d', 0.9, 0.0, 'concrete'),
    'swing_blue': ('#2f5f8f', 0.45, 0.3, 'paint'), 'seat_black': ('#202020', 0.7, 0.0, 'rubber'),
})


# (the two surfaces the kit hasn't: brick in running bond, and lap siding; both as patterns in object space)
def _brick(m, base):
    S = K.N(m)
    # (the faces are upright and square to x or y: the courses run along x + y, up z)
    xyz = S.n('ShaderNodeSeparateXYZ'); S.link(S.co, xyz.inputs[0])
    uv = S.n('ShaderNodeCombineXYZ'); S.link(S.math('ADD', xyz.outputs[0], xyz.outputs[1]), uv.inputs[0]); S.link(xyz.outputs[2], uv.inputs[1])
    t = S.n('ShaderNodeTexBrick'); S.link(uv.outputs[0], t.inputs['Vector'])
    t.inputs['Color1'].default_value = base
    t.inputs['Color2'].default_value = tuple(c * 0.78 for c in base[:3]) + (1,)
    t.inputs['Mortar'].default_value = (0.62, 0.6, 0.56, 1)
    t.inputs['Scale'].default_value = 1.0; t.inputs['Mortar Size'].default_value = 0.012
    t.inputs['Brick Width'].default_value = 0.24; t.inputs['Row Height'].default_value = 0.082
    t.offset = 0.5; t.squash = 1.0
    col = S.mix(S.math('MULTIPLY', S.noise(3.0, 4.0), 0.25), t.outputs['Color'], tuple(c * 0.7 for c in base[:3]) + (1,))
    cav = S.ramp(S.ao(0.08), 0.45, 1.0)
    col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, cav), 0.45), col, (0.05, 0.04, 0.035, 1))
    S.bump(S.math('SUBTRACT', 1.0, t.outputs['Fac']), 0.35, 0.004)
    return S, col


def _siding(m, base):
    S = K.N(m)
    xyz = S.n('ShaderNodeSeparateXYZ'); S.link(S.co, xyz.inputs[0])
    f = S.math('FRACT', S.math('DIVIDE', xyz.outputs[2], 0.2))                    # (a board every 20 cm up)
    lip = S.ramp(f, 0.0, 0.12)                                                     # (the shadow under each board's lip)
    col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, lip), 0.35), base, tuple(c * 0.55 for c in base[:3]) + (1,))
    col = S.mix(S.math('MULTIPLY', S.noise(8.0, 3.0), 0.12), col, tuple(c * 0.85 for c in base[:3]) + (1,))
    cav = S.ramp(S.ao(0.08), 0.45, 1.0)
    col = S.mix(S.math('MULTIPLY', S.math('SUBTRACT', 1.0, cav), 0.4), col, (0.08, 0.08, 0.075, 1))
    S.bump(f, 0.4, 0.004)
    return S, col


_material0 = K.material


def material(key):
    if key in K.MATS:
        return K.MATS[key]
    hexc, rough, metal, kind = K.SPEC[key]
    if kind not in ('brick', 'siding'):
        return _material0(key)
    m = bpy.data.materials.new('kit_' + key); m.use_nodes = True
    base = K.srgb(hexc) + (1.0,)
    S, col = (_brick if kind == 'brick' else _siding)(m, base)
    S.set('Base Color', col); S.set('Roughness', rough); S.set('Metallic', metal)
    m['kit'] = dict(metal=metal)
    K.MATS[key] = m
    return m


K.material = material


def shop_front(b, W, trim, base_key='stone_trim'):
    """The ground floor's shop front across W at y = 0: a low base, the panes, a recessed door, a transom."""
    b.box((W, 0.3, 0.55), base_key, at=(0, -0.12, 0))                                      # (the stall riser)
    b.box((W - 0.4, 0.1, 2.35), 'glass_dark', at=(0, -0.02, 0.55))                         # (the panes)
    for x in (-W / 2 + 0.15, -0.95, 0.95, W / 2 - 0.15):
        b.box((0.16, 0.22, 3.6), trim, at=(x, -0.1, 0))                                    # (the mullions)
    for x in (-W / 4 - 0.5, W / 4 + 0.5):
        b.box((0.08, 0.16, 2.35), trim, at=(x, -0.08, 0.55))
    b.box((1.9, 1.3, 2.55), 'glass_dark', at=(0, 0.6, 0.0))                                # (the door's recess)
    b.box((1.0, 0.08, 2.3), 'door_wood', at=(0, -0.05, 0.02))                              # (the door, in it)
    b.box((0.9, 0.04, 1.4), 'glass_dark', at=(0, -0.1, 0.75))
    b.box((W, 0.24, 0.14), trim, at=(0, -0.12, 2.9))                                       # (the transom bar)
    b.box((W - 0.4, 0.08, 0.6), 'glass_dark', at=(0, -0.03, 3.0))                          # (the transom lights)
    b.box((W, 0.26, 0.16), trim, at=(0, -0.13, 3.6))


def shop_brick(name, brick, trim, awning, n_up):
    b = Build(name)
    W, D, H = 10.0, 16.0, 8.4
    b.box((W, D, H), brick, at=(0, D / 2, 0))                                             # (the block)
    shop_front(b, W, trim)
    b.box((W - 0.6, 0.12, 0.9), 'sign_board', at=(0, -0.04, 3.8))                          # (the sign band)
    b.box((W - 0.4, 0.16, 0.1), trim, at=(0, -0.08, 3.75)); b.box((W - 0.4, 0.16, 0.1), trim, at=(0, -0.08, 4.72))
    # upstairs: tall windows with stone sills and lintels
    xs = [(-W / 2 + W * (i + 0.5) / n_up) for i in range(n_up)]
    for x in xs:
        b.box((1.2, 0.1, 2.0), 'glass_dark', at=(x, -0.02, 5.2))
        b.box((0.08, 0.12, 2.0), trim, at=(x, -0.06, 5.2)); b.box((1.2, 0.12, 0.08), trim, at=(x, -0.06, 6.1))
        b.box((1.5, 0.22, 0.12), 'stone_trim', at=(x, -0.11, 5.08))                       # (the sill)
        b.box((1.6, 0.2, 0.3), 'stone_trim', at=(x, -0.1, 7.2))                           # (the lintel)
    # the cornice: corbelled courses, a cap
    for k, (dy, h) in enumerate([(0.1, 0.15), (0.2, 0.15), (0.32, 0.25)]):
        b.box((W + 0.02 * k, dy * 2, h), brick, at=(0, -dy + 0.1, H - 0.55 + k * 0.17))
    b.box((W + 0.2, 0.75, 0.16), 'stone_trim', at=(0, -0.2, H))
    for x in (-W / 2 + 0.25, W / 2 - 0.25):                                               # (the pilasters)
        b.box((0.5, 0.2, H - 0.6), brick, at=(x, -0.1, 0))
    if awning:
        # a canvas awning on its frame, sloping out 1.6 m over the walk
        b.prism([(0.0, 3.55), (-1.6, 2.75), (-1.6, 2.5), (-1.45, 2.5), (-1.45, 2.7), (0.0, 3.4)], W - 0.6, awning, axis='x')
        for x in (-W / 2 + 0.4, W / 2 - 0.4):
            b.box((0.04, 1.6, 0.04), 'iron', at=(x, -0.8, 3.0), rot=RX(-27))
    else:
        b.box((W - 0.3, 1.8, 0.18), 'tin', at=(0, -0.9, 3.25))                            # (a flat steel canopy)
        for x in (-W / 2 + 0.6, W / 2 - 0.6):
            b.box((0.05, 1.8, 0.05), 'iron', at=(x, -0.9, 4.1), rot=RX(-35))
    b.box((W, D, 0.1), 'shingle', at=(0, D / 2, H - 0.45))                               # (the roof deck behind the parapet)
    return b.done()


def shop_false():
    b = Build('ShopFalse')
    W, D = 10.0, 14.0
    b.box((W, D, 4.2), 'siding_sage', at=(0, D / 2, 0))
    b.prism([(-W / 2, 4.2), (W / 2, 4.2), (0, 6.0)], D - 0.4, 'shingle', axis='y', at=(0, D / 2 + 0.2, 0))  # (the gable roof)
    b.box((W + 0.2, 0.25, 6.8), 'siding_sage', at=(0, -0.05, 0))                         # (the false front)
    b.box((W + 0.4, 0.35, 0.22), 'trim_cream', at=(0, -0.08, 6.8))
    for k in range(5):
        b.box((0.5, 0.3, 0.3), 'trim_cream', at=(-W / 2 + 0.6 + k * (W - 1.2) / 4, -0.15, 6.5))    # (the brackets)
    b.box((W - 1.0, 0.1, 1.2), 'sign_board', at=(0, -0.22, 5.0))
    b.box((W - 0.8, 0.12, 0.1), 'trim_cream', at=(0, -0.24, 4.95)); b.box((W - 0.8, 0.12, 0.1), 'trim_cream', at=(0, -0.24, 6.2))
    shop_front(b, W, 'trim_cream', 'trim_cream')
    # the porch roof over the walk, on four turned posts
    b.box((W + 0.4, 2.8, 0.14), 'tin', at=(0, -1.4, 3.75), rot=RX(-6))
    for x in (-W / 2 + 0.2, -1.8, 1.8, W / 2 - 0.2):
        b.cyl(0.09, 0.09, 3.7, 'trim_cream', at=(x, -2.6, 0), segs=10)
        b.box((0.26, 0.26, 0.3), 'trim_cream', at=(x, -2.6, 0))
    b.box((W + 0.2, 0.12, 0.2), 'trim_cream', at=(0, -2.6, 3.6))
    return b.done()


def hall():
    b = Build('Hall')
    W, D, H = 14.0, 20.0, 5.6
    b.box((W + 0.6, D + 0.6, 0.6), 'stone_trim', at=(0, D / 2 + 2.0, 0))                 # (the foundation)
    b.box((W, D, H), 'siding_white', at=(0, D / 2 + 2.0, 0.6))
    b.prism([(-W / 2 - 0.5, H + 0.6), (W / 2 + 0.5, H + 0.6), (0, H + 0.6 + 4.2)], D + 1.0, 'shingle', axis='y', at=(0, D / 2 + 2.0, 0))
    b.prism([(-W / 2, H + 0.6), (W / 2, H + 0.6), (0, H + 0.6 + 3.9)], 0.2, 'siding_white', axis='y', at=(0, 1.38, 0))   # (the gable end, before the roof's)
    b.box((W + 0.2, 0.3, 0.25), 'trim_cream', at=(0, 1.9, H + 0.45))
    for x in (-W / 2, W / 2):
        b.box((0.3, 0.3, H), 'trim_cream', at=(x, 1.95, 0.6))
    # the steps and the double doors under a pediment
    for k in range(4):
        b.box((4.4 - k * 0.2, 0.4 + (3 - k) * 0.4, 0.15), 'stone_trim', at=(0, 2.0 - (3 - k) * 0.2 - 0.25, k * 0.15))
    b.box((2.2, 0.12, 2.8), 'door_wood', at=(0, 1.96, 0.6))
    b.box((0.06, 0.14, 2.8), 'trim_cream', at=(0, 1.9, 0.6))
    b.box((2.7, 0.2, 0.25), 'trim_cream', at=(0, 1.88, 3.45))
    b.prism([(-1.6, 3.7), (1.6, 3.7), (0, 4.4)], 0.3, 'trim_cream', axis='y', at=(0, 1.85, 0))
    for x in (-5.2, -2.8, 2.8, 5.2):                                                        # (tall windows at the front)
        b.box((1.1, 0.1, 2.4), 'glass_dark', at=(x, 1.96, 1.8)); b.box((1.4, 0.16, 0.12), 'trim_cream', at=(x, 1.92, 1.7))
        b.box((1.4, 0.16, 0.25), 'trim_cream', at=(x, 1.92, 4.2)); b.box((0.08, 0.14, 2.4), 'trim_cream', at=(x, 1.92, 1.8))
    for y in (6, 10, 14, 18):                                                               # (and down the sides)
        for sx in (-1, 1):
            b.box((0.1, 1.1, 2.4), 'glass_dark', at=(sx * (W / 2 + 0.02), y, 1.8))
            b.box((0.16, 1.4, 0.25), 'trim_cream', at=(sx * (W / 2 + 0.05), y, 4.2))
    b.box((5.0, 0.2, 0.8), 'sign_board', at=(0, 1.2, 6.6))                                # (the board in the gable)
    # the cupola on the ridge: a louvred box, a pyramid roof, a finial
    cy = D / 2 + 2.0
    b.box((2.0, 2.0, 1.2), 'siding_white', at=(0, cy, H + 0.6 + 3.6))
    for k in range(5):
        for r in (RZ(0), RZ(90)):
            b.box((1.7, 2.06, 0.06), 'trim_cream', at=(0, cy, H + 0.6 + 3.85 + k * 0.18), rot=r)
    b.lathe([(0.0, 0.0), (1.65, 0.0), (0.0, 1.5)], 'shingle', segs=4, rot=RZ(45), smooth=False, at=(0, cy, H + 0.6 + 4.8))
    b.cyl(0.04, 0.02, 1.0, 'iron', at=(0, cy, H + 0.6 + 6.2), segs=6)
    return b.done()


def water_tower():
    b = Build('WaterTower')
    R, Z0 = 4.8, 21.0                                                                       # (the tank's radius, its floor)
    legs = [(math.cos(a) * 4.2, math.sin(a) * 4.2) for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4)]
    for x, y in legs:
        b.box((1.2, 1.2, 0.5), 'concrete', at=(x * 1.12, y * 1.12, -0.2))
        # (each leg leaning in from its footing to under the tank)
        dx, dy = x * 0.12, y * 0.12; L = math.sqrt(Z0 ** 2 + dx ** 2 + dy ** 2)
        b.cyl(0.32, 0.3, L, 'tower_steel', at=(x * 1.12, y * 1.12, 0.3),
              rot=RY(-math.degrees(math.atan2(dx, Z0))) @ RX(math.degrees(math.atan2(dy, Z0))), segs=12)
    for k, z in enumerate((6.0, 12.5, 18.5)):                                               # (the ties and the X-braces)
        f = 1.12 - 0.12 * z / Z0
        for i in range(4):
            (x0, y0), (x1, y1) = legs[i], legs[(i + 1) % 4]
            ax, ay, bx, by = x0 * f, y0 * f, x1 * f, y1 * f
            L = math.hypot(bx - ax, by - ay); ang = math.degrees(math.atan2(by - ay, bx - ax))
            b.box((L, 0.14, 0.14), 'tower_steel', at=((ax + bx) / 2, (ay + by) / 2, z), rot=RZ(ang))
            if k < 2:
                z1 = (12.5, 18.5)[k]; f1 = 1.12 - 0.12 * z1 / Z0
                for s in (1, -1):
                    pa = (ax, ay, z) if s > 0 else (bx, by, z)
                    pb = (x1 * f1, y1 * f1, z1) if s > 0 else (x0 * f1, y0 * f1, z1)
                    b.tube([pa, pb], 0.04, 'iron', segs=5)
    b.cyl(0.5, 0.5, Z0 - 0.5, 'tower_steel', at=(0, 0, 0.3), segs=14)                       # (the riser)
    # the tank: a rounded bottom, the drum, the cone roof, a finial
    b.lathe([(0.0, Z0 - 1.8), (2.6, Z0 - 1.3), (4.3, Z0 - 0.4), (R, Z0 + 0.6), (R, Z0 + 6.2), (R + 0.15, Z0 + 6.3),
             (0.6, Z0 + 8.6), (0.0, Z0 + 8.8)], 'tower_steel', segs=40)
    b.cyl(0.08, 0.04, 1.4, 'iron', at=(0, 0, Z0 + 8.7), segs=8)
    # the catwalk round it, its rail
    b.lathe([(R, Z0 + 0.55), (R + 1.0, Z0 + 0.55), (R + 1.0, Z0 + 0.65), (R, Z0 + 0.65)], 'iron', segs=40, smooth=False)
    b.lathe([(R + 0.95, Z0 + 1.6), (R + 1.0, Z0 + 1.6), (R + 1.0, Z0 + 1.66), (R + 0.95, Z0 + 1.66)], 'iron', segs=40, smooth=False)
    for i in range(20):
        a = i * 2 * math.pi / 20
        b.box((0.05, 0.05, 1.0), 'iron', at=(math.cos(a) * (R + 0.97), math.sin(a) * (R + 0.97), Z0 + 0.65))
    for k in range(int(Z0 / 0.4)):                                                          # (the ladder up a leg)
        x, y = legs[0]
        b.box((0.5, 0.04, 0.04), 'iron', at=(x * 1.05 + 0.4, y * 1.05 - 0.4, 0.4 + k * 0.4), rot=RZ(45))
    return b.done()


def elevator():
    b = Build('Elevator')
    # four bins in a row along x, 6.4 m across, 27 m tall; the head house over them; the leg; a steel shed
    for i in range(4):
        x = -9.6 + i * 6.4
        b.cyl(3.2, 3.2, 27.0, 'bin_concrete', at=(x, 6.0, 0), segs=28)
        b.cyl(3.25, 3.25, 0.3, 'stone_trim', at=(x, 6.0, 27.0), segs=28)
    b.box((19.2, 3.0, 27.0), 'bin_concrete', at=(0, 6.0, 0))                               # (the web between them)
    b.box((10.0, 7.0, 9.0), 'bin_concrete', at=(-3.0, 6.0, 27.0))                           # (the head house)
    b.box((10.4, 7.4, 0.3), 'stone_trim', at=(-3.0, 6.0, 36.0))
    for x in (-6.5, -3.0, 0.5):
        b.box((1.0, 0.1, 1.5), 'glass_dark', at=(x, 2.47, 31.0))
    b.box((24.0, 0.15, 1.4), 'sign_board', at=(0, 2.6, 22.0))                               # (the board on the bins)
    # the leg up its side, the spout down to the road
    b.box((1.4, 1.4, 38.0), 'tin', at=(14.0, 6.0, 0))
    b.box((2.4, 2.4, 2.4), 'tin', at=(14.0, 6.0, 37.0))
    b.tube([(14.0, 4.8, 38.0), (17.0, 0.5, 30.0), (19.5, -3.0, 8.0)], 0.3, 'tin', segs=8)
    # the scale house and the drive-through shed in front of it
    b.box((12.0, 8.0, 0.25), 'concrete', at=(0, -4.0, 0))
    b.box((7.0, 8.0, 6.0), 'tin', at=(19.0, 2.0, 0))
    b.prism([(-3.7, 6.0), (3.7, 6.0), (0, 7.4)], 8.2, 'tin', axis='y', at=(19.0, 2.0, 0))
    b.box((4.0, 0.1, 4.2), 'glass_dark', at=(19.0, -2.04, 0.0))                             # (its open door)
    b.box((4.0, 3.5, 3.0), 'siding_white', at=(-17.0, -1.0, 0))                             # (the office)
    b.prism([(-2.2, 3.0), (2.2, 3.0), (0, 4.0)], 3.9, 'shingle', axis='y', at=(-17.0, -1.0, 0))
    b.box((0.9, 0.08, 2.0), 'door_wood', at=(-17.4, -2.8, 0)); b.box((1.0, 0.08, 0.9), 'glass_dark', at=(-16.0, -2.8, 1.1))
    return b.done()


def fuel_stop():
    b = Build('FuelStop')
    b.box((12.0, 9.0, 0.2), 'concrete', at=(0, 0, 0))
    for x in (-4.0, 4.0):
        b.box((0.4, 0.4, 4.8), 'canopy_white', at=(x, 0, 0.2))
        b.box((2.2, 1.0, 0.25), 'concrete', at=(x, 0, 0.2))                                 # (the island)
        b.box((0.9, 0.55, 1.6), 'pump_red', at=(x + (0.65 if x < 0 else -0.65), 0, 0.45), bevel=0.06)
        b.box((0.7, 0.58, 0.35), 'glass_dark', at=(x + (0.65 if x < 0 else -0.65), 0, 1.6))
    b.box((11.0, 7.0, 0.6), 'canopy_white', at=(0, 0, 5.0))
    b.box((11.1, 7.1, 0.25), 'trim_maroon', at=(0, 0, 5.15))
    # the kiosk behind
    b.box((6.0, 4.0, 3.2), 'siding_white', at=(0, 7.5, 0.2))
    b.box((6.6, 4.6, 0.3), 'trim_maroon', at=(0, 7.5, 3.4))
    b.box((3.0, 0.1, 1.5), 'glass_dark', at=(-1.0, 5.47, 1.2)); b.box((0.9, 0.1, 2.1), 'glass_dark', at=(1.9, 5.47, 0.2))
    b.box((0.6, 0.6, 1.0), 'paint_white', at=(-2.3, 5.0, 0.2))                               # (an ice chest)
    return b.done()


def town_lamp():
    b = Build('TownLamp')
    b.cyl(0.22, 0.2, 0.5, 'iron', at=(0, 0, 0), segs=12, bevel=0.03)
    b.cyl(0.08, 0.06, 3.6, 'iron', at=(0, 0, 0.5), segs=10)
    b.cyl(0.12, 0.12, 0.12, 'iron', at=(0, 0, 4.05), segs=10)
    # the lantern: a glass body, its iron cap
    b.cyl(0.14, 0.24, 0.55, 'lamp_glass', at=(0, 0, 4.17), segs=8)
    b.cyl(0.3, 0.05, 0.3, 'iron', at=(0, 0, 4.72), segs=8)
    b.cyl(0.03, 0.01, 0.2, 'iron', at=(0, 0, 5.0), segs=6)
    return b.done()


# ---------------------------------------------------------------- the lanes' houses
def lap_wall(b, L, H, key, at, axis, t=0.12, out=1):
    """A wall of lap siding, L long, H tall: its profile a saw of 20 cm boards (as make_farm.py's)"""
    prof, n = [], max(1, int(H / 0.2))
    for i in range(n):
        z0 = i * H / n
        prof += [(out * (t / 2 + 0.025), z0), (out * t / 2, z0 + H / n - 0.01)]
    prof += [(out * t / 2, H), (-out * t / 2, H), (-out * t / 2, 0)]
    if out < 0:
        prof = prof[::-1]
    b.prism(prof, L, key, axis=axis, at=at)


def walls(b, W, D, H, key, z0):
    """Four lap-sided walls round W x D (centred), from z0, and white corner boards"""
    lap_wall(b, W, H, key, (0, -D / 2, z0), 'x', out=-1)
    lap_wall(b, W, H, key, (0, D / 2, z0), 'x')
    lap_wall(b, D, H, key, (-W / 2, 0, z0), 'y', out=-1)
    lap_wall(b, D, H, key, (W / 2, 0, z0), 'y')
    for x in (-W / 2, W / 2):
        for y in (-D / 2, D / 2):
            b.box((0.2, 0.2, H), 'trim_w', at=(x, y, z0))


def roof_slabs(b, W, D, h0, rise, key, over=0.45, along='y', cx=0.0, cy=0.0, t=0.16):
    """A gable roof as two slabs from the eaves to the ridge (as make_farm.py's): W across the ridge, D along it"""
    for s in (-1, 1):
        e = (s * (W / 2 + over), h0 - over * rise / (W / 2))
        r = (0.0, h0 + rise)
        mx, mz = (e[0] + r[0]) / 2, (e[1] + r[1]) / 2
        L = math.hypot(e[0] - r[0], e[1] - r[1]) + 0.05
        ang = math.degrees(math.atan((r[1] - e[1]) / (r[0] - e[0])))
        if along == 'y':
            b.box((L, D + 2 * over, t), key, at=(cx + mx, cy, mz - t / 2), rot=RY(-ang))
        else:
            b.box((D + 2 * over, L, t), key, at=(cx, cy + mx, mz - t / 2), rot=RX(ang))


def window(b, at, w, h, face='-y', shutters=None, frame='trim_w', box=None):
    """A double-hung window on a wall's face (at: its sill's centre on the face): glass, frame, sash bar; shutters
    (their paint key) either side; a flower box under it (box: the flowers' key)"""
    x, y, z = at
    sg = 1 if face[0] == '+' else -1
    if face[1] == 'y':
        P = lambda u, o: (x + u, y + sg * (o + 0.03), z)
        S = lambda a, d, c: (a, d, c)
    else:
        P = lambda u, o: (x + sg * (o + 0.03), y + u, z)
        S = lambda a, d, c: (d, a, c)
    def put(size, key, u, o, dz):
        p = P(u, o)
        b.box(S(*size), key, at=(p[0], p[1], p[2] + dz))
    put((w + 0.16, 0.06, h + 0.16), frame, 0, 0.03, -0.08)
    put((w, 0.03, h), 'glass_dark', 0, 0.065, 0)
    put((w, 0.05, 0.05), frame, 0, 0.08, h / 2 - 0.025)
    put((0.04, 0.04, h), frame, 0, 0.085, 0)
    put((w + 0.3, 0.12, 0.06), frame, 0, 0.06, -0.12)                                   # (the sill)
    if shutters:
        for s_ in (-1, 1):
            put((w * 0.45, 0.05, h + 0.1), shutters, s_ * (w / 2 + w * 0.26), 0.04, -0.05)
    if box:
        put((w + 0.1, 0.28, 0.22), 'wood', 0, 0.2, -0.42)
        for k in range(5):
            p = P(-w / 2 + (k + 0.5) * w / 5, 0.22)
            b.ball(0.13, box if k % 2 == 0 else 'leaf_box', at=(p[0], p[1], p[2] - 0.17), sub=1)


def porch_rail(b, x0, x1, y, z0):
    """A porch rail from x0 to x1 at y: a top and a bottom rail, balusters"""
    b.box((x1 - x0, 0.08, 0.08), 'trim_w', at=((x0 + x1) / 2, y, z0 + 0.87))
    b.box((x1 - x0, 0.06, 0.06), 'trim_w', at=((x0 + x1) / 2, y, z0 + 0.1))
    n = max(1, int((x1 - x0) / 0.16))
    for k in range(n):
        b.box((0.04, 0.04, 0.8), 'trim_w', at=(x0 + (k + 0.5) * (x1 - x0) / n, y, z0 + 0.08))


def steps(b, w, y, n, key='found_grey', rise=0.17):
    """n steps down from y toward -y"""
    for k in range(n):
        b.box((w, 0.32, rise * (n - k)), key, at=(0, y - 0.16 - k * 0.3, 0))


def cottage():
    b = Build('Cottage')
    W, D, H, F = 9.0, 7.5, 3.0, 0.5
    b.box((W + 0.3, D + 0.3, F), 'found_grey', at=(0, 0, 0))
    walls(b, W, D, H, 'siding_blue', F)
    rise = 4.0
    for x in (-W / 2, W / 2):
        b.prism([(-D / 2, H + F), (D / 2, H + F), (0, H + F + rise)], 0.12, 'siding_blue', axis='x', at=(x, 0, 0))
    roof_slabs(b, D, W, H + F, rise, 'roof_slate', along='x')
    for y in (-D / 2, D / 2):
        b.box((W + 0.9, 0.24, 0.22), 'trim_w', at=(0, y + (0.4 if y > 0 else -0.4), H + F - 0.25))
    # (two dormers on the front slope: their fronts at y = -2.0, where the roof is 5.37 m up)
    for x in (-2.2, 2.2):
        b.box((1.5, 1.6, 1.5), 'siding_blue', at=(x, -1.2, 4.6))
        b.prism([(-0.95, 6.1), (0.95, 6.1), (0, 6.8)], 1.8, 'roof_slate', axis='y', at=(x, -1.1, 0))
        window(b, (x, -2.0, 4.85), 0.75, 0.9)
    b.box((0.8, 0.7, 4.2), 'chimney_brick', at=(W / 2 - 1.1, 1.0, 4.0))
    b.box((0.95, 0.85, 0.12), 'found_grey', at=(W / 2 - 1.1, 1.0, 8.2))
    # the hood over the door on two posts, the stoop and its steps
    b.box((2.6, 1.6, F), 'found_grey', at=(0, -D / 2 - 0.8, 0))
    for x in (-1.1, 1.1):
        b.box((0.14, 0.14, 2.4), 'trim_w', at=(x, -D / 2 - 1.45, F))
    b.prism([(-1.5, H + F - 0.15), (1.5, H + F - 0.15), (0, H + F + 0.65)], 1.8, 'roof_slate', axis='y', at=(0, -D / 2 - 0.85, 0))
    b.prism([(-1.3, H + F - 0.15), (1.3, H + F - 0.15), (0, H + F + 0.5)], 0.08, 'trim_w', axis='y', at=(0, -D / 2 - 1.7, 0))
    steps(b, 1.6, -D / 2 - 1.6, 2)
    b.box((1.2, 0.06, 2.25), 'trim_w', at=(0, -D / 2 - 0.02, F - 0.02))
    b.box((1.0, 0.08, 2.1), 'door_red', at=(0, -D / 2 - 0.05, F))
    for x in (-2.8, 2.8):
        window(b, (x, -D / 2 - 0.06, 1.4), 1.0, 1.4, shutters='shutter_navy', box='flower_pink')
    for sx in (-1, 1):
        for y in (-1.6, 1.6):
            window(b, (sx * (W / 2 + 0.06), y, 1.4), 0.9, 1.3, face=('+x' if sx > 0 else '-x'))
        window(b, (sx * (W / 2 + 0.06), 0, 4.3), 0.8, 1.0, face=('+x' if sx > 0 else '-x'))
    return b.done()


def bungalow():
    b = Build('Bungalow')
    W, D, H, F, P = 11.0, 9.0, 2.9, 0.6, 2.8
    b.box((W + 0.3, D + 0.3, F), 'found_grey', at=(0, 0, 0))
    walls(b, W, D, H, 'siding_sagep', F)
    # the porch across the front, under the main roof (which runs down over it)
    b.box((W + 0.4, P, F), 'stone_pier', at=(0, -D / 2 - P / 2, 0))
    b.box((W + 0.4, P, 0.06), 'deck_grey', at=(0, -D / 2 - P / 2, F))
    for x in (-W / 2 + 0.2, -1.6, 1.6, W / 2 - 0.2):
        b.box((0.7, 0.7, 1.0), 'stone_pier', at=(x, -D / 2 - P + 0.35, F))
        b.cyl(0.3, 0.19, 1.45, 'trim_w', at=(x, -D / 2 - P + 0.35, F + 1.0), segs=4, rot=RZ(45))
    b.box((W + 0.6, 0.3, 0.3), 'trim_w', at=(0, -D / 2 - P + 0.35, F + 2.45))
    for x0, x1 in ((-W / 2 + 0.55, -1.95), (1.95, W / 2 - 0.55)):
        porch_rail(b, x0, x1, -D / 2 - P + 0.35, F)
    span, cy, rise = D + P, -P / 2, 2.4
    roof_slabs(b, span, W, H + F, rise, 'roof_brown', along='x', cy=cy, over=0.5)
    for x in (-W / 2, W / 2):
        b.prism([(-D / 2 - P + 0.35, H + F), (D / 2, H + F), (cy, H + F + rise)], 0.12, 'siding_sagep', axis='x', at=(x, 0, 0))
    b.box((W + 1.0, 0.22, 0.25), 'trim_w', at=(0, D / 2 + 0.5, H + F - 0.3))
    # (a wide shed dormer on the front slope: its front at y = -6.0, where the roof is 4.03 m up; its back and its
    # roof under the roof at y = -3.6 (5.0 m))
    b.box((3.6, 2.4, 1.35), 'siding_sagep', at=(0, -4.8, 3.6))
    b.box((4.2, 2.8, 0.14), 'roof_brown', at=(0, -4.7, 4.95))
    for x in (-0.8, 0.8):
        window(b, (x, -6.0, 4.1), 0.7, 0.6)
    # the stone chimney up the left side
    b.box((1.0, 1.4, 6.6), 'stone_pier', at=(-W / 2 - 0.45, 1.0, 0))
    b.box((0.7, 1.0, 0.8), 'stone_pier', at=(-W / 2 - 0.45, 1.0, 6.6))
    steps(b, 2.4, -D / 2 - P, 3)
    b.box((1.25, 0.06, 2.3), 'trim_w', at=(0, -D / 2 - 0.02, F - 0.02))
    b.box((1.05, 0.08, 2.15), 'door_green', at=(0, -D / 2 - 0.05, F))
    b.box((0.6, 0.04, 0.5), 'glass_dark', at=(0, -D / 2 - 0.1, F + 1.35))
    for x in (-3.6, -2.7, 2.7, 3.6):
        window(b, (x, -D / 2 - 0.06, 1.45), 0.8, 1.35)
    for sx in (-1, 1):
        for y in (-2.2, 1.0 if sx > 0 else 2.8):
            window(b, (sx * (W / 2 + 0.06), y, 1.45), 0.9, 1.3, face=('+x' if sx > 0 else '-x'))
    for x in (-4.5, 4.5):                                                                      # (porch chairs)
        b.box((0.6, 0.6, 0.45), 'wood', at=(x * 0.8, -D / 2 - 1.0, F))
        b.box((0.6, 0.08, 0.6), 'wood', at=(x * 0.8, -D / 2 - 0.72, F + 0.45))
    return b.done()


def foursquare():
    b = Build('Foursquare')
    S, H, F = 9.0, 6.2, 0.7
    b.box((S + 0.3, S + 0.3, F), 'chimney_brick', at=(0, 0, 0))
    walls(b, S, S, H, 'siding_ochre', F)
    b.box((S + 0.3, S + 0.3, 0.2), 'trim_w', at=(0, 0, F + 3.05))                            # (the band between floors)
    b.box((S + 0.5, S + 0.5, 0.3), 'trim_w', at=(0, 0, F + H - 0.3))                           # (the frieze)
    R0 = (S / 2 + 0.6) * math.sqrt(2)
    b.lathe([(0.0, 0.0), (R0, 0.0), (0.0, 3.0)], 'roof_slate', segs=4, rot=RZ(45), smooth=False, at=(0, 0, F + H))
    # (a hipped dormer on the front slope: its front at y = -3.3, where the roof is 7.96 m up)
    b.box((2.2, 2.0, 1.3), 'siding_ochre', at=(0, -2.3, 7.3))
    b.prism([(-1.35, 8.6), (1.35, 8.6), (0, 9.2)], 2.2, 'roof_slate', axis='y', at=(0, -2.2, 0))
    window(b, (0, -3.3, 7.6), 1.2, 0.7)
    b.box((0.9, 0.9, 4.0), 'chimney_brick', at=(2.5, 2.5, 7.0))
    # the porch across the front: columns, a rail either side of the steps, its low roof
    b.box((S + 0.4, 2.6, F), 'chimney_brick', at=(0, -S / 2 - 1.3, 0))
    b.box((S + 0.4, 2.6, 0.06), 'deck_grey', at=(0, -S / 2 - 1.3, F))
    for x in (-S / 2, -1.5, 1.5, S / 2):
        b.box((0.3, 0.3, 2.8), 'trim_w', at=(x, -S / 2 - 2.45, F))
    b.box((S + 0.5, 0.3, 0.3), 'trim_w', at=(0, -S / 2 - 2.45, F + 2.8))
    b.box((S + 0.9, 3.0, 0.14), 'roof_slate', at=(0, -S / 2 - 1.5, F + 3.1), rot=RX(-8))
    for x0, x1 in ((-S / 2 + 0.15, -1.65), (1.65, S / 2 - 0.15)):
        porch_rail(b, x0, x1, -S / 2 - 2.45, F)
    steps(b, 2.6, -S / 2 - 2.6, 4)
    b.box((1.2, 0.06, 2.3), 'trim_w', at=(0, -S / 2 - 0.02, F - 0.02))
    b.box((1.0, 0.08, 2.15), 'door_red', at=(0, -S / 2 - 0.05, F))
    for x in (-2.6, 2.6):
        window(b, (x, -S / 2 - 0.06, F + 0.9), 1.0, 1.6, shutters='shutter_green')
        window(b, (x, -S / 2 - 0.06, F + 3.75), 1.0, 1.5, shutters='shutter_green')
    window(b, (0, -S / 2 - 0.06, F + 4.0), 0.6, 0.9)
    for sx in (-1, 1):
        for y in (-2.0, 2.0):
            for z in (F + 0.9, F + 3.75):
                window(b, (sx * (S / 2 + 0.06), y, z), 0.95, 1.5, face=('+x' if sx > 0 else '-x'))
    return b.done()


def gable_house():
    b = Build('GableHouse')
    W, D, H, F = 8.0, 11.0, 5.6, 0.6
    b.box((W + 0.3, D + 0.3, F), 'found_grey', at=(0, 0, 0))
    walls(b, W, D, H, 'siding_grey', F)
    rise = 3.6
    for y in (-D / 2, D / 2):
        b.prism([(-W / 2, H + F), (W / 2, H + F), (0, H + F + rise)], 0.12, 'siding_grey', axis='y', at=(0, y, 0))
    roof_slabs(b, W, D, H + F, rise, 'roof_red', along='y')
    b.box((W + 0.3, 0.2, 0.25), 'trim_w', at=(0, -D / 2 - 0.12, H + F - 0.05))                # (the gable's base trim)
    b.cyl(0.55, 0.55, 0.12, 'trim_w', at=(0, -D / 2 - 0.02, 7.7), rot=RX(90), segs=16)      # (the round attic window)
    b.cyl(0.42, 0.42, 0.1, 'glass_dark', at=(0, -D / 2 - 0.08, 7.7), rot=RX(90), segs=16)
    b.box((0.9, 0.7, 2.8), 'chimney_brick', at=(-1.6, 2.5, 7.0))
    # the porch across the front, a pediment over the steps
    b.box((W + 0.4, 2.4, F), 'found_grey', at=(0, -D / 2 - 1.2, 0))
    b.box((W + 0.4, 2.4, 0.06), 'deck_grey', at=(0, -D / 2 - 1.2, F))
    for x in (-W / 2, -1.2, 1.2, W / 2):
        b.cyl(0.1, 0.1, 2.6, 'trim_w', at=(x, -D / 2 - 2.25, F), segs=8)
    b.box((W + 0.5, 0.25, 0.25), 'trim_w', at=(0, -D / 2 - 2.25, F + 2.6))
    b.box((W + 0.9, 2.8, 0.14), 'roof_red', at=(0, -D / 2 - 1.3, F + 2.85), rot=RX(-8))
    b.prism([(-1.5, F + 2.85), (1.5, F + 2.85), (0, F + 3.75)], 0.6, 'trim_w', axis='y', at=(0, -D / 2 - 2.2, 0))
    for x0, x1 in ((-W / 2 + 0.1, -1.3), (1.3, W / 2 - 0.1)):
        porch_rail(b, x0, x1, -D / 2 - 2.25, F)
    steps(b, 2.2, -D / 2 - 2.4, 3)
    b.box((1.2, 0.06, 2.3), 'trim_w', at=(0, -D / 2 - 0.02, F - 0.02))
    b.box((1.0, 0.08, 2.15), 'door_green', at=(0, -D / 2 - 0.05, F))
    for x in (-2.4, 2.4):
        window(b, (x, -D / 2 - 0.06, F + 0.8), 1.0, 1.7, shutters='shutter_navy')
    for x in (-1.6, 1.6):
        window(b, (x, -D / 2 - 0.06, F + 3.5), 0.9, 1.5, shutters='shutter_navy')
    for sx in (-1, 1):
        for y in (-3.0, 0.0, 3.0):
            for z in (F + 0.8, F + 3.5):
                window(b, (sx * (W / 2 + 0.06), y, z), 0.9, 1.5, face=('+x' if sx > 0 else '-x'))
    return b.done()


def school():
    b = Build('School')
    W, D, H, F = 24.0, 12.0, 4.2, 0.6
    b.box((W + 0.4, D + 0.4, F), 'stone_trim', at=(0, 0, 0))
    b.box((W, D, H), 'brick_red', at=(0, 0, F))
    rise = 3.2
    roof_slabs(b, D, W, H + F, rise, 'shingle', along='x')
    for x in (-W / 2, W / 2):
        b.prism([(-D / 2, H + F), (D / 2, H + F), (0, H + F + rise)], 0.2, 'brick_red', axis='x', at=(x, 0, 0))
    b.box((W + 0.4, D + 0.4, 0.3), 'stone_trim', at=(0, 0, H + F - 0.3))
    # the entrance: a gabled bay, double doors, a transom, a sign board, steps
    b.box((6.0, 2.0, H), 'brick_red', at=(0, -D / 2 - 1.0, F))
    b.box((6.0, 2.0, F), 'stone_trim', at=(0, -D / 2 - 1.0, 0))
    b.prism([(-3.4, H + F), (3.4, H + F), (0, H + F + 2.2)], 2.6, 'shingle', axis='y', at=(0, -D / 2 - 0.85, 0))
    b.prism([(-3.0, H + F), (3.0, H + F), (0, H + F + 1.95)], 0.15, 'trim_cream', axis='y', at=(0, -D / 2 - 2.05, 0))
    b.box((2.0, 0.1, 2.6), 'door_wood', at=(0, -D / 2 - 2.05, F))
    b.box((0.06, 0.12, 2.6), 'trim_cream', at=(0, -D / 2 - 2.08, F))
    b.box((2.0, 0.06, 0.5), 'glass_dark', at=(0, -D / 2 - 2.04, F + 2.75))
    b.box((2.5, 0.16, 0.2), 'trim_cream', at=(0, -D / 2 - 2.08, F + 3.3))
    b.box((4.2, 0.15, 0.6), 'sign_board', at=(0, -D / 2 - 2.1, F + 3.55))
    for k in range(3):
        b.box((3.6 - k * 0.3, 0.35 + (2 - k) * 0.35, 0.2), 'stone_trim', at=(0, -D / 2 - 2.0 - (2 - k) * 0.175 - 0.17, k * 0.2))
    for x in (-10.0, -7.6, -5.2, 5.2, 7.6, 10.0):                                             # (tall windows)
        b.box((1.3, 0.1, 2.6), 'glass_dark', at=(x, -D / 2 - 0.02, F + 0.8))
        b.box((1.6, 0.18, 0.14), 'stone_trim', at=(x, -D / 2 - 0.08, F + 0.68))
        b.box((1.6, 0.18, 0.3), 'stone_trim', at=(x, -D / 2 - 0.08, F + 3.4))
        b.box((0.07, 0.12, 2.6), 'trim_cream', at=(x, -D / 2 - 0.06, F + 0.8))
        b.box((1.3, 0.12, 0.07), 'trim_cream', at=(x, -D / 2 - 0.06, F + 2.1))
    for sx in (-1, 1):
        for y in (-2.5, 2.5):
            b.box((0.1, 1.3, 2.6), 'glass_dark', at=(sx * (W / 2 + 0.02), y, F + 0.8))
            b.box((0.18, 1.6, 0.3), 'stone_trim', at=(sx * (W / 2 + 0.06), y, F + 3.4))
    # the bell cupola on the ridge
    rz = H + F + rise
    b.box((2.0, 2.0, 1.1), 'siding_white', at=(0, 0, rz - 0.6))
    for x in (-0.8, 0.8):
        for y in (-0.8, 0.8):
            b.box((0.16, 0.16, 1.2), 'trim_cream', at=(x, y, rz + 0.5))
    b.lathe([(0.0, 0.0), (0.4, 0.05), (0.42, 0.55), (0.12, 0.7), (0.0, 0.72)], 'tin', segs=12, at=(0, 0, rz + 0.75))
    b.lathe([(0.0, 0.0), (1.62, 0.0), (0.0, 1.3)], 'shingle', segs=4, rot=RZ(45), smooth=False, at=(0, 0, rz + 1.7))
    b.cyl(0.04, 0.02, 0.8, 'iron', at=(0, 0, rz + 2.95), segs=6)
    b.box((0.9, 0.8, 2.0), 'chimney_brick', at=(-7.0, 2.6, H + F + 1.0))
    return b.done()


def picket_fence():
    b = Build('PicketFence')
    L = 2.4
    for x in (-L / 2, L / 2):
        b.box((0.1, 0.1, 1.1), 'trim_w', at=(x, 0.0, 0))
    for z in (0.25, 0.72):
        b.box((L, 0.04, 0.08), 'trim_w', at=(0, 0.04, z))
    n = 16
    for k in range(n):
        b.box((0.075, 0.025, 0.95), 'trim_w', at=(-L / 2 + (k + 0.5) * L / n, -0.0, 0.05))
    return b.done()


def shed():
    b = Build('Shed')
    W, D, H = 3.0, 2.4, 2.1
    b.box((W + 0.2, D + 0.2, 0.15), 'found_grey', at=(0, 0, 0))
    b.box((W, D, H), 'shed_red', at=(0, 0, 0.15))
    for x in (-W / 2, W / 2):
        b.prism([(-D / 2, H + 0.15), (D / 2, H + 0.15), (0, H + 1.05)], 0.06, 'shed_red', axis='x', at=(x, 0, 0))
    roof_slabs(b, D, W, H + 0.15, 0.9, 'shingle', along='x', over=0.2, t=0.1)
    b.box((1.1, 0.06, 1.85), 'trim_w', at=(0, -D / 2 - 0.02, 0.15))
    b.box((0.06, 0.07, 1.6), 'shed_red', at=(0, -D / 2 - 0.05, 0.25))
    for x in (-W / 2, W / 2):
        b.box((0.1, 0.1, H), 'trim_w', at=(x, -D / 2, 0.15))
    window(b, (W / 2 + 0.03, 0, 1.0), 0.6, 0.5, face='+x')
    return b.done()


def swing():
    b = Build('Swing')
    W, H = 4.4, 2.6
    for x in (-W / 2, W / 2):
        for s in (-1, 1):
            b.tube([(x, s * 1.0, 0.0), (x, 0.0, H)], 0.05, 'swing_blue', segs=8)
    b.tube([(-W / 2 - 0.1, 0.0, H), (W / 2 + 0.1, 0.0, H)], 0.06, 'swing_blue', segs=8)
    for x in (-1.0, 1.0):
        for dx in (-0.22, 0.22):
            b.box((0.02, 0.02, H - 0.55), 'iron', at=(x + dx, 0.0, 0.55))
        b.box((0.55, 0.2, 0.04), 'seat_black', at=(x, 0.0, 0.52))
    return b.done()


ALL = [lambda: shop_brick('ShopBrick', 'brick_red', 'trim_green', 'canvas_green', 3),
       lambda: shop_brick('ShopTan', 'brick_tan', 'trim_maroon', None, 2),
       shop_false, hall, water_tower, elevator, fuel_stop, town_lamp,
       cottage, bungalow, foursquare, gable_house, school, picket_fence, shed, swing]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = [fn() for fn in ALL]
    for ob in obs:
        co = [v.co.z for v in ob.data.vertices]
        assert min(co) > -0.35, (ob.name, 'below the ground', min(co))
        K.log(ob.name, 'dims', tuple(round(d, 2) for d in ob.dimensions), 'verts', len(ob.data.vertices), 'faces', len(ob.data.polygons))
    out = os.path.abspath(os.path.join(OUT, 'town.glb'))
    bounds = {}
    for ob in obs:                                          # (in the game's terms: x across, f out of the front (-y))
        xs = [v.co.x for v in ob.data.vertices]; ys = [v.co.y for v in ob.data.vertices]
        bounds[ob.name] = [round(min(xs), 2), round(max(xs), 2), round(-max(ys), 2), round(-min(ys), 2)]
    report = K.bake_and_export(obs, out, size=SIZE, name='Town', samples=32)
    report['bounds'] = bounds
    import json
    json.dump(report, open(out.replace('.glb', '_report.json'), 'w'), indent=1)
    for n, r in report.items():
        K.log(n, r)
    if RENDERS:
        from mathutils import Vector
        os.makedirs(RENDERS, exist_ok=True)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24
        sc.render.resolution_x, sc.render.resolution_y = 2000, 800
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(sun)
        cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
        groups = [(0, 4), (4, 8), (8, 12), (12, 16)]
        for gi, (lo, hi) in enumerate(groups):
            x = 0.0
            for k in range(lo, hi):
                ob = obs[k]; wdt = max(ob.dimensions.x, 2.0)
                ob.location = (x + wdt / 2, 0, 0); x += wdt + 3.0
            for k in range(lo, hi):
                obs[k].location.x -= x / 2
            for k, ob in enumerate(obs):
                ob.hide_render = not (lo <= k < hi)
            hmax = max(obs[k].dimensions.z for k in range(lo, hi))
            span = max(x, hmax * 1.4)
            cz = hmax * 0.4
            cam.location = (span * 0.15, -span * 0.95, cz + span * 0.12); cam.data.lens = 35
            cam.rotation_euler = (Vector((0, 0, cz)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(RENDERS, 'Town%d.jpg' % gi); sc.render.image_settings.file_format = 'JPEG'
            bpy.ops.render.render(write_still=True)


main()

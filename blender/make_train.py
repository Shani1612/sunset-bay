"""The trains, for the game: made with blender/propkit.py, baked to one texture set, exported to
city/assets/train.glb.

    python blender/make_train.py [--size 2048] [--renders DIR]

Every car's origin is on its track's centre at the rails' top, midway between its bogies; its length along y, its
front (the end that leads when the game runs it forward) toward -y. Metres. Original designs and liveries.

  LocoF / LocoP  a diesel-electric locomotive, 21 m: a full-width cab at the front, the long hood behind it, two
                 three-axle bogies; in the freight livery (orange, a black frame, white stripes) and the
                 passengers' (white, a teal band)
  Hopper         a covered hopper wagon, 17 m, grey, three bays
  Boxcar         a boxcar, 17 m, oxide red, a sliding door
  Tank           a tank wagon, 16 m, black and white
  Flat           a flat wagon, 18.5 m, two 6 m containers on it (plain colours, no marks)
  Coach          a double-deck coach, 26.4 m: its lower deck dropped between the bogies, doors at both ends of it
  CabCar         the same coach with a driving cab at its front (-y) end
  <name>_L       each one's far version (a few dozen faces)

The report's extras give each car's length (LEN) and its bogies' distance from its middle (BOG).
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

LEN = dict(LocoF=21.0, LocoP=21.0, Hopper=17.0, Boxcar=17.0, Tank=16.0, Flat=18.5, Coach=26.4, CabCar=26.4)
BOG = dict(LocoF=6.6, LocoP=6.6, Hopper=6.1, Boxcar=6.1, Tank=5.6, Flat=6.7, Coach=9.5, CabCar=9.5)
WR = 0.46                                   # the wheels' radius
GAUGE = 0.7175                              # the wheels' treads' centres from the track's centre

K.SPEC.update({
    'livery_orange': ('#e1661c', 0.38, 0.0, 'paint'), 'livery_teal': ('#11808a', 0.38, 0.0, 'paint'),
    'livery_white': ('#eeeeea', 0.36, 0.0, 'paint'), 'frame_black': ('#1d1e20', 0.55, 0.2, 'paint'),
    'roof_grey': ('#5f6468', 0.55, 0.1, 'paint'), 'hopper_grey': ('#9aa0a3', 0.5, 0.1, 'paint'),
    'oxide': ('#7d2f22', 0.6, 0.0, 'paint'), 'tank_black': ('#232426', 0.42, 0.1, 'paint'),
    'cont_blue': ('#285a8c', 0.5, 0.1, 'paint'), 'cont_green': ('#3a7046', 0.5, 0.1, 'paint'),
    'cont_red': ('#a0372c', 0.5, 0.1, 'paint'), 'glass_tr': ('#4a6672', 0.08, 0.0, 'plain'),
    'band_dark': ('#2b3338', 0.4, 0.1, 'paint'), 'rubber': ('#18191b', 0.8, 0.0, 'plain'), 'livery_lime': ('#9cc63c', 0.4, 0.0, 'paint'),
    'seat_blue': ('#2e4f7a', 0.8, 0.0, 'plain'), 'bellows': ('#26282a', 0.85, 0.0, 'plain'),
    'grille': ('#2e3134', 0.6, 0.4, 'galv'), 'lamp': ('#fff4dc', 0.2, 0.0, 'plain'),
    'tail': ('#c3221c', 0.2, 0.0, 'plain'), 'steel_w': ('#4a4c4f', 0.5, 0.7, 'cast'),
    'door_grey': ('#3c4246', 0.45, 0.2, 'paint'),
})


def bogie(b, y, axles=2, wb=2.5):
    """A bogie at y: its frame, springs, axle boxes and wheelsets."""
    offs = [0.0] if axles == 1 else ([-wb / 2, wb / 2] if axles == 2 else [-wb, 0.0, wb])
    span = (offs[-1] - offs[0]) + 1.4
    for sx in (-1, 1):
        b.box((0.22, span, 0.38), 'steel_w', at=(sx * 1.0, y, WR - 0.1))                # the side frames
        for o in offs:
            b.cyl(WR, WR, 0.13, 'steel_w', at=(sx * (GAUGE + 0.065), y + o, WR), rot=RY(90), segs=20)
            b.box((0.3, 0.32, 0.3), 'iron', at=(sx * 1.16, y + o, WR - 0.15))           # the axle boxes
        b.cyl(0.13, 0.13, 0.35, 'paint_yellow', at=(sx * 1.0, y, WR + 0.28), segs=10)   # a spring
    for o in offs:
        b.cyl(0.08, 0.08, 2 * GAUGE + 0.3, 'iron', at=(-GAUGE - 0.15, y + o, WR), rot=RY(90), segs=8)
    b.box((2.2, 0.5, 0.3), 'steel_w', at=(0, y, WR + 0.15))                              # the bolster


def couplers(b, L, z=1.0):
    for sy in (-1, 1):
        y = sy * (L / 2)
        b.box((0.35, 0.6, 0.3), 'iron', at=(0, y - sy * 0.1, z - 0.15))
        b.box((0.5, 0.2, 0.35), 'iron', at=(0, y + sy * 0.15, z - 0.18))
        for sx in (-1, 1):                                                   # buffers
            b.cyl(0.18, 0.18, 0.4, 'iron', at=(sx * 0.9, y - sy * 0.2, z + 0.05), rot=RX(90), segs=12)


def window(b, sx, x, y, z, w, h):
    """a framed window on a side at x (sx the side): a black rubber frame, the glass set into it, and the seats'
    backs and a passenger's head or two just inside, seen through it"""
    b.box((0.03, w + 0.12, h + 0.12), 'rubber', at=(x, y, z - 0.06))
    b.box((0.03, w, h), 'glass_tr', at=(x + sx * 0.008, y, z))
    b.box((0.032, w * 0.92, h * 0.28), 'seat_blue', at=(x + sx * 0.004, y, z))     # (the seats' backs behind the lower glass)
    b.box((0.034, 0.04, h), 'rubber', at=(x + sx * 0.012, y, z))                     # (the mullion)


def handrail(b, x, y0, y1, z):
    b.box((0.04, abs(y1 - y0), 0.04), 'galv', at=(x, (y0 + y1) / 2, z))
    n = max(2, int(abs(y1 - y0) / 1.5))
    for k in range(n + 1):
        b.box((0.03, 0.03, 0.9), 'galv', at=(x, y0 + (y1 - y0) * k / n, z - 0.9))


def loco(name, body, band, stripe):
    b = Build(name)
    L = LEN[name]; L2 = L / 2
    b.box((2.9, L - 0.6, 0.45), 'frame_black', at=(0, 0, 1.15))                   # the frame
    b.box((3.0, L - 0.4, 0.12), body, at=(0, 0, 1.6))                              # the walkway
    for sy in (-1, 1):                                                              # the frame's sides: stripes
        b.box((3.02, L - 0.5, 0.08), stripe, at=(0, 0, 1.32))
    # the cab: full width at the front, its windscreen leaning back, side windows, a door each side
    cy0, cy1 = -L2 + 0.3, -L2 + 4.2
    b.prism([(cy0 + 0.9, 1.72), (cy1, 1.72), (cy1, 4.3), (cy0 + 1.6, 4.3), (cy0 + 0.9, 3.4), (cy0 + 0.3, 3.0), (cy0 + 0.3, 1.72)],
            2.96, body, axis='x')
    b.box((2.98, cy1 - cy0 - 0.4, 0.5), band, at=(0, (cy0 + cy1) / 2 + 0.2, 2.25))
    b.prism([(cy0 + 0.95, 3.45), (cy0 + 1.6, 4.22), (cy0 + 1.62, 4.18), (cy0 + 0.98, 3.42)], 2.5, 'glass_tr', axis='x', at=(-0.0, -0.03, 0))
    b.prism([(cy0 + 0.32, 2.2), (cy0 + 0.88, 3.38), (cy0 + 0.92, 3.36), (cy0 + 0.36, 2.18)], 2.0, 'frame_black', axis='x')
    for sx in (-1, 1):
        b.box((0.04, 1.3, 0.85), 'glass_tr', at=(sx * 1.49, cy0 + 2.0, 3.0))
        b.box((0.04, 0.7, 1.9), 'door_grey', at=(sx * 1.49, cy1 - 0.6, 1.8))
        for k in range(4):                                                          # the steps
            b.box((0.3, 0.6, 0.04), 'galv', at=(sx * 1.3, cy1 - 0.6, 0.55 + k * 0.3))
    for sx in (-1, 1):                                                              # the headlights, the marker lamps
        b.cyl(0.13, 0.13, 0.06, 'lamp', at=(sx * 0.65, cy0 + 0.33, 2.6), rot=RX(90), segs=14)
        b.cyl(0.07, 0.07, 0.05, 'tail', at=(sx * 1.15, cy0 + 0.33, 2.05), rot=RX(90), segs=12)
    b.cyl(0.11, 0.11, 0.06, 'lamp', at=(0, cy0 + 1.0, 4.0), rot=RX(70), segs=14)
    for sx in (-1, 1):                                                              # (the horns, the radio aerials)
        b.cyl(0.06, 0.1, 0.42, 'galv', at=(sx * 0.35, cy0 + 2.6, 4.45), rot=RX(-90), segs=10)
    b.box((0.08, 0.5, 0.06), 'frame_black', at=(0.8, cy1 - 1.0, 4.33))
    b.cyl(0.02, 0.02, 0.32, 'frame_black', at=(-0.8, cy1 - 1.2, 4.3), segs=6)
    for sx in (-1, 1):
        b.box((0.03, 1.42, 0.97), 'rubber', at=(sx * 1.495, cy0 + 2.0, 2.94))
    # the long hood: narrower, grilles and doors on its sides, fans and a stack on its roof
    hy0, hy1 = cy1, L2 - 0.6
    b.box((2.4, hy1 - hy0, 2.4), body, at=(0, (hy0 + hy1) / 2, 1.72), bevel=0.06)
    b.box((2.42, hy1 - hy0, 0.4), band, at=(0, (hy0 + hy1) / 2, 2.15))
    for sx in (-1, 1):
        for k in range(6):
            y = hy0 + 1.2 + k * 2.3
            b.box((0.03, 1.68, 1.48), 'rubber', at=(sx * 1.205, y, 2.56))           # (a hatch's outline)
            if k % 2:
                b.box((0.035, 1.6, 1.4), body, at=(sx * 1.21, y, 2.6))              # (a door in the body's colour)
                b.box((0.05, 0.3, 0.05), 'galv', at=(sx * 1.235, y + 0.5, 3.2))
            else:
                b.box((0.035, 1.6, 1.4), 'steel_w', at=(sx * 1.21, y, 2.6))         # (a grille: louvres)
                for j in range(9):
                    b.box((0.05, 1.5, 0.05), 'galv', at=(sx * 1.225, y, 2.66 + j * 0.15))
        handrail(b, sx * 1.45, cy1, hy1, 2.65)
    for k in range(3):
        b.cyl(0.62, 0.62, 0.18, 'grille', at=(0, hy1 - 1.6 - k * 1.6, 4.12), segs=20)
    b.cyl(0.18, 0.15, 0.45, 'frame_black', at=(0, hy0 + 3.0, 4.12), segs=10)
    b.box((2.3, 1.2, 0.3), 'roof_grey', at=(0, hy0 + 1.0, 4.12))
    # the rear: lamps, the end handrails
    for sx in (-1, 1):
        b.cyl(0.11, 0.11, 0.05, 'lamp', at=(sx * 0.65, hy1 + 0.02, 3.4), rot=RX(90), segs=12)
        b.cyl(0.07, 0.07, 0.05, 'tail', at=(sx * 1.0, hy1 + 0.02, 2.0), rot=RX(90), segs=12)
    # the fuel tank between the bogies, the bogies, the couplers
    b.box((2.4, 6.0, 0.85), 'frame_black', at=(0, 0, 0.32), bevel=0.15)
    for sy in (-1, 1):
        bogie(b, sy * BOG[name], axles=3, wb=1.9)
    couplers(b, L)
    return b.done()


def hopper():
    b = Build('Hopper'); L = LEN['Hopper']; L2 = L / 2
    b.box((2.9, L - 0.6, 0.35), 'frame_black', at=(0, 0, 1.05))
    b.box((3.0, L - 1.2, 2.7), 'hopper_grey', at=(0, 0, 1.4), bevel=0.12)
    for k in range(3):                                                    # the bays' funnels under it
        y = (k - 1) * 4.6
        b.prism([(y - 2.1, 1.4), (y + 2.1, 1.4), (y + 0.5, 0.55), (y - 0.5, 0.55)], 2.4, 'hopper_grey', axis='x')
        b.box((0.9, 0.7, 0.12), 'iron', at=(0, y, 0.5))
    for k in range(9):                                                    # the side posts
        y = -L2 + 1.0 + k * (L - 2.0) / 8
        for sx in (-1, 1):
            b.box((0.08, 0.16, 2.7), 'hopper_grey', at=(sx * 1.49, y, 1.4))
    b.prism([(-1.5, 4.1), (1.5, 4.1), (0.9, 4.42), (-0.9, 4.42)], L - 1.2, 'hopper_grey', axis='y')
    b.box((0.6, L - 2.0, 0.1), 'galv', at=(0, 0, 4.42))
    for k in range(6):
        b.cyl(0.32, 0.32, 0.12, 'hopper_grey', at=(0, -L2 + 2.2 + k * 2.5, 4.38), segs=14)
    for sy in (-1, 1):
        bogie(b, sy * BOG['Hopper'])
        handrail(b, 1.35, sy * (L2 - 0.6), sy * (L2 - 0.2), 4.2)
    couplers(b, L)
    return b.done()


def boxcar():
    b = Build('Boxcar'); L = LEN['Boxcar']; L2 = L / 2
    b.box((2.9, L - 0.6, 0.35), 'frame_black', at=(0, 0, 1.05))
    b.box((2.8, L - 0.8, 2.85), 'oxide', at=(0, 0, 1.4))
    b.prism([(-1.42, 4.25), (1.42, 4.25), (1.1, 4.5), (-1.1, 4.5)], L - 0.8, 'oxide', axis='y')
    for k in range(13):
        y = -L2 + 0.8 + k * (L - 1.6) / 12
        for sx in (-1, 1):
            b.box((0.06, 0.12, 2.85), 'oxide', at=(sx * 1.42, y, 1.4))
    for sx in (-1, 1):
        b.box((0.08, 3.0, 2.6), 'door_grey', at=(sx * 1.45, 1.0, 1.5))
        b.box((0.08, 6.2, 0.1), 'iron', at=(sx * 1.49, 1.0, 4.15))
        b.box((0.08, 6.2, 0.1), 'iron', at=(sx * 1.49, 1.0, 1.45))
    for sy in (-1, 1):
        bogie(b, sy * BOG['Boxcar'])
    couplers(b, L)
    return b.done()


def tank():
    b = Build('Tank'); L = LEN['Tank']; L2 = L / 2
    b.box((2.6, L - 0.6, 0.35), 'frame_black', at=(0, 0, 1.05))
    b.cyl(1.42, 1.42, L - 2.4, 'tank_black', at=(0, -(L - 2.4) / 2, 2.85), rot=RX(-90), segs=28)
    for sy in (-1, 1):
        b.ball(1.42, 'tank_black', at=(0, sy * (L - 2.4) / 2, 2.85), sub=2, scale=(1, 0.35, 1))
    b.box((3.0, 1.6, 0.06), 'livery_white', at=(0, 0, 4.2))
    b.cyl(0.55, 0.5, 0.5, 'tank_black', at=(0, 0, 4.15), segs=18)
    b.cyl(0.6, 0.6, 0.06, 'galv', at=(0, 0, 4.65), segs=18)
    for sx in (-1, 1):
        b.box((0.04, L - 3.0, 0.5), 'livery_white', at=(sx * 1.42, 0, 2.6))       # a white band
        b.box((0.3, L - 1.0, 0.05), 'galv', at=(sx * 1.35, 0, 1.4))               # the walkways
    for sy in (-1, 1):
        bogie(b, sy * BOG['Tank'])
    couplers(b, L)
    return b.done()


def flat():
    b = Build('Flat'); L = LEN['Flat']; L2 = L / 2
    b.box((2.8, L - 0.4, 0.45), 'frame_black', at=(0, 0, 0.95))
    b.box((2.9, L - 0.4, 0.06), 'steel_w', at=(0, 0, 1.4))
    for k in range(9):
        b.box((2.85, 0.08, 0.3), 'frame_black', at=(0, -L2 + 1.0 + k * (L - 2.0) / 8, 1.0))
    for k, key in enumerate(('cont_blue', 'cont_green')):
        y = (k - 0.5) * 6.4
        b.box((2.44, 6.06, 2.59), key, at=(0, y, 1.46))
        for j in range(15):                                                  # the corrugations
            yy = y - 2.8 + j * 0.4
            for sx in (-1, 1):
                b.box((0.05, 0.16, 2.4), key, at=(sx * 1.235, yy, 1.55))
        for sy in (-1, 1):                                                   # the doors' bars, the corner posts
            b.box((2.3, 0.05, 2.45), key, at=(0, y + sy * 3.04, 1.53))
            for sx in (-1, 1):
                b.box((0.16, 0.16, 2.59), 'iron', at=(sx * 1.14, y + sy * 2.95, 1.46))
        for x in (-0.6, -0.2, 0.2, 0.6):
            b.box((0.05, 0.05, 2.3), 'galv', at=(x, y - 3.08, 1.6))
    for sy in (-1, 1):
        bogie(b, sy * BOG['Flat'])
    couplers(b, L)
    return b.done()


def coach(name):
    b = Build(name); L = LEN[name]; L2 = L / 2
    W2, H = 1.42, 4.6
    lo0, lo1 = -BOG[name] + 2.3, BOG[name] - 2.3          # the dropped lower deck between the bogies
    # the body: its sides (the floor high over the bogies, low between them), rounded at the roof
    sec = [(-W2, 0.0), (W2, 0.0), (W2, H - 0.55), (W2 - 0.25, H - 0.12), (0.0, H), (-W2 + 0.25, H - 0.12), (-W2, H - 0.55)]
    y0 = -L2 + 0.3 + (3.2 if name == 'CabCar' else 0.0)
    for a, z0 in ((y0, 1.2), (lo0, 0.62), (lo1, 1.2)):
        pass
    b.prism([(x, max(z, 1.2) if True else z) for x, z in sec], lo0 - y0, 'livery_white', axis='y', at=(0, (y0 + lo0) / 2, 0))
    b.prism([(x, max(z, 0.62)) for x, z in sec], lo1 - lo0, 'livery_white', axis='y', at=(0, (lo0 + lo1) / 2, 0))
    b.prism([(x, max(z, 1.2)) for x, z in sec], L2 - 0.3 - lo1, 'livery_white', axis='y', at=(0, (lo1 + L2 - 0.3) / 2, 0))
    b.prism([(-W2 + 0.3, H - 0.05), (W2 - 0.3, H - 0.05), (W2 - 0.5, H + 0.02), (-W2 + 0.5, H + 0.02)], L - 0.8 - (3.2 if name == 'CabCar' else 0.0),
            'roof_grey', axis='y', at=(0, 0.0 + (1.6 if name == 'CabCar' else 0.0), 0))
    # the livery: a teal band low on the sides, a thin one under the roof
    for sx in (-1, 1):
        b.box((0.02, lo1 - lo0, 0.32), 'livery_teal', at=(sx * (W2 + 0.01), 0, 0.72))
        for a0, a1 in ((y0, lo0), (lo1, L2 - 0.3)):
            b.box((0.02, a1 - a0, 0.32), 'livery_teal', at=(sx * (W2 + 0.01), (a0 + a1) / 2, 1.3))
        b.box((0.02, L - 1.0 - (3.2 if name == 'CabCar' else 0.0), 0.12), 'livery_teal', at=(sx * (W2 + 0.01), (1.6 if name == 'CabCar' else 0.0), 3.85))
        b.box((0.02, lo1 - lo0 - 3.0, 1.06), 'band_dark', at=(sx * (W2 + 0.012), 0, 1.04))       # (the window bands)
        b.box((0.02, lo1 - lo0 - 3.0, 1.1), 'band_dark', at=(sx * (W2 + 0.012), 0, 2.58))
        for a0, a1 in ((y0 + 0.6, lo0 - 0.7), (lo1 + 0.7, L2 - 0.8)):
            b.box((0.02, a1 - a0, 1.08), 'band_dark', at=(sx * (W2 + 0.012), (a0 + a1) / 2, 1.91))
        b.box((0.02, L - 1.0 - (3.2 if name == 'CabCar' else 0.0), 0.06), 'livery_lime', at=(sx * (W2 + 0.012), (1.6 if name == 'CabCar' else 0.0), 3.7))
        # windows: two rows between the bogies, one row (the mid level) over them
        n = int((lo1 - lo0 - 3.6) / 1.9)
        for k in range(n):
            y = lo0 + 2.6 + k * (lo1 - lo0 - 5.2) / max(1, n - 1)
            window(b, sx, sx * (W2 + 0.02), y, 1.18, 1.5, 0.78)
            window(b, sx, sx * (W2 + 0.02), y, 2.72, 1.5, 0.82)
        for a0, a1 in ((y0 + 0.8, lo0 - 0.9), (lo1 + 0.9, L2 - 1.0)):
            m = max(1, int((a1 - a0) / 1.9))
            for k in range(m):
                window(b, sx, sx * (W2 + 0.02), a0 + (a1 - a0) * (k + 0.5) / m, 2.05, 1.3, 0.8)
        # the doors: by each end of the lower deck, a pair of leaves
        for y in (lo0 + 1.15, lo1 - 1.15):
            b.box((0.04, 1.52, 2.08), 'rubber', at=(sx * (W2 + 0.012), y, 0.62))
            b.box((0.045, 1.4, 2.0), 'livery_teal', at=(sx * (W2 + 0.016), y, 0.66))
            for dy in (-0.36, 0.36):
                b.box((0.05, 0.5, 0.9), 'glass_tr', at=(sx * (W2 + 0.02), y + dy, 1.5))
            b.box((0.05, 0.03, 2.0), 'rubber', at=(sx * (W2 + 0.022), y, 0.66))
            for dy in (-0.82, 0.82):
                b.box((0.06, 0.04, 1.1), 'galv', at=(sx * (W2 + 0.04), y + dy, 1.2))
    # the underframe things, the bogies, the ends' gangways, the couplers
    for y in (lo0 + 3.5, lo1 - 3.5):
        b.box((2.2, 2.4, 0.4), 'frame_black', at=(0, y, 0.22))
    for sy in (-1, 1):
        bogie(b, sy * BOG[name], wb=2.5)
    for y in ((-6.0, 6.0) if name == 'Coach' else (-2.5, 7.0)):                      # (the roof's air-conditioning units)
        b.box((1.6, 2.6, 0.25), 'roof_grey', at=(0, y, H - 0.2), bevel=0.05)
        b.box((1.3, 2.2, 0.03), 'grille', at=(0, y, H + 0.05))
    def gangway(y, sy):
        for k in range(5):
            b.box((1.35, 0.06, 2.25), 'bellows', at=(0, y - sy * k * 0.07, 1.2))
        b.box((1.5, 0.05, 2.4), 'rubber', at=(0, y - sy * 0.37, 1.15))
    gangway(L2 - 0.02, 1)
    if name == 'Coach':
        gangway(-L2 + 0.02, -1)
    else:
        # the cab: a raked nose with a wide windscreen, the lamps, a coupler under it
        c0 = -L2 + 0.2
        b.prism([(c0 + 3.5, 1.2), (c0 + 0.3, 1.2), (c0 + 0.1, 1.8), (c0 + 0.6, 2.7), (c0 + 2.2, 3.9), (c0 + 3.5, H - 0.12)],
                2 * W2, 'livery_white', axis='x')
        b.prism([(c0 + 0.62, 2.72), (c0 + 2.2, 3.92), (c0 + 2.25, 3.86), (c0 + 0.68, 2.68)], 2 * W2 - 0.4, 'glass_tr', axis='x', at=(0, -0.03, 0))
        b.prism([(c0 + 0.3, 1.2), (c0 + 0.12, 1.8), (c0 + 0.32, 2.05), (c0 + 0.5, 1.25)], 2 * W2 + 0.02, 'livery_teal', axis='x')
        for sx in (-1, 1):
            b.cyl(0.12, 0.12, 0.06, 'lamp', at=(sx * 0.8, c0 + 0.33, 2.2), rot=RX(70), segs=14)
            b.cyl(0.06, 0.06, 0.05, 'tail', at=(sx * 1.1, c0 + 0.25, 1.9), rot=RX(70), segs=10)
            b.box((0.03, 1.4, 0.8), 'glass_tr', at=(sx * (W2 + 0.012), c0 + 2.6, 2.05))
    couplers(b, L)
    return b.done()


def far(name, kind):
    """A far car: its body as a few boxes, coloured like the near one."""
    b = Build(name + '_L'); L = LEN[name]
    b.box((2.7, L - 0.2, 0.6), 'frame_black', at=(0, 0, 0.45))
    if kind == 'loco':
        body = 'livery_orange' if name == 'LocoF' else 'livery_white'
        b.box((3.0, 3.9, 2.6), body, at=(0, -L / 2 + 2.3, 1.7))
        b.box((2.4, L - 4.6, 2.4), body, at=(0, 2.0, 1.7))
    elif kind == 'coach':
        b.box((2.84, L - 0.6, 3.9), 'livery_white', at=(0, 0, 0.7))
        b.box((2.86, L - 4.0, 0.9), 'glass_tr', at=(0, 0, 2.3))
        b.box((2.4, L - 0.8, 0.2), 'roof_grey', at=(0, 0, 4.4))
    elif kind == 'flat':
        b.box((2.44, 6.06, 2.59), 'cont_blue', at=(0, -3.2, 1.46)); b.box((2.44, 6.06, 2.59), 'cont_green', at=(0, 3.2, 1.46))
    elif kind == 'tank':
        b.box((2.8, L - 2.0, 2.8), 'tank_black', at=(0, 0, 1.45))
    else:
        b.box((3.0, L - 0.8, 3.1), {'Hopper': 'hopper_grey', 'Boxcar': 'oxide'}[name], at=(0, 0, 1.4))
    return b.done()


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    near = [loco('LocoF', 'livery_orange', 'frame_black', 'livery_white'), loco('LocoP', 'livery_white', 'livery_teal', 'livery_teal'),
            hopper(), boxcar(), tank(), flat(), coach('Coach'), coach('CabCar')]
    kinds = dict(LocoF='loco', LocoP='loco', Hopper='box', Boxcar='box', Tank='tank', Flat='flat', Coach='coach', CabCar='coach')
    farr = [far(n, kinds[n]) for n in LEN]
    obs = near + farr
    for ob in obs:
        xs = [v.co.x for v in ob.data.vertices]; ys = [v.co.y for v in ob.data.vertices]; zs = [v.co.z for v in ob.data.vertices]
        K.log(ob.name, 'dims', tuple(round(d, 2) for d in ob.dimensions), 'faces', len(ob.data.polygons))
        n = ob.name.replace('_L', '')
        # checks: inside the loading gauge (3.1 m wide, 4.75 m tall), its length, nothing under the rails' top
        assert max(xs) - min(xs) < 3.15, (ob.name, 'too wide', max(xs) - min(xs))
        assert max(zs) < 4.75, (ob.name, 'too tall', max(zs))
        assert min(zs) > -0.02, (ob.name, 'under the rails', min(zs))
        assert abs((max(ys) - min(ys)) - LEN[n]) < 0.6, (ob.name, 'length', max(ys) - min(ys), LEN[n])
        assert len(ob.data.polygons) < (16000 if '_L' not in ob.name else 80), (ob.name, 'too heavy')
    for ob in obs:
        ob['texel'] = 0.35 if ob.name.endswith('_L') else 1.0
    out = os.path.abspath(os.path.join(OUT, 'train.glb'))
    report = K.bake_and_export(obs, out, size=SIZE, name='Train', samples=32, extras=dict(LEN=LEN, BOG=BOG))
    for n, r in report.items():
        K.log(n, r)
    if RENDERS:
        from mathutils import Vector
        os.makedirs(RENDERS, exist_ok=True)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24
        sc.render.resolution_x, sc.render.resolution_y = 1600, 900
        w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
        w.node_tree.nodes['Background'].inputs[0].default_value = (0.75, 0.78, 0.82, 1)
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(50), 0, math.radians(-30)); sc.collection.objects.link(sun)
        cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
        # the freight set in a row, then the passenger set, then the far versions
        for shot, names in (('Train0', ['LocoF', 'Hopper', 'Boxcar', 'Tank', 'Flat']), ('Train1', ['LocoP', 'Coach', 'CabCar']),
                            ('Train2', [o.name for o in farr])):
            y = 0.0
            for o in obs:
                o.hide_render = o.name not in names
            for nm in names:
                o = bpy.data.objects[nm]; L = LEN[nm.replace('_L', '')]
                o.location = (0, y + L / 2, 0); y += L + 1.0
            cam.location = (-14, y * 0.25 - 12, 6); cam.data.lens = 28
            cam.rotation_euler = (Vector((0, y * 0.35, 1.8)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(RENDERS, shot + '.jpg'); sc.render.image_settings.file_format = 'JPEG'
            bpy.ops.render.render(write_still=True)
        for o in obs:
            o.location = (0, 0, 0); o.hide_render = o.name not in ('LocoF', 'CabCar')
        bpy.data.objects['CabCar'].location = (5, 0, 0)
        cam.location = (-6, -24, 3.2); cam.data.lens = 40
        cam.rotation_euler = (Vector((2.5, -6, 2.2)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RENDERS, 'Train3.jpg')
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()

"""The railway's things, for the game: made with blender/propkit.py, baked to one texture set, exported to
city/assets/rail.glb.

    python blender/make_rail.py [--size 2048] [--renders DIR]

Metres. Every model's origin is on the line between the two tracks (they are 4.5 m apart) at the rails' top unless
said otherwise; the line runs along y and a train going the way the game counts (+s) goes toward -y (the game's +z
of the model). x is across: +x is the game's +v side (the passenger trains' track, the platforms). Original designs.

  TrussSpan     one 64 m span of a Pratt through truss (y -32..32): two trusses 11.8 m apart, 7.7 m over the rails
                at their top chords, inclined end posts, a ballasted deck (its trough 0.82 m under the rails' top),
                walkways and railings inside the trusses, bracing over the top, bearings at the ends (z -2.3)
  Pier          a concrete pier for two spans' ends: its cap's top at z -2.3, down to z -30
  Abutment      the bridge's end: its face at y = 0 toward -y (the span), the wing walls back to y = +10
  Platform      20 m of platform (y -10..10) on the +x side: its edge at x 3.9, 6 m wide, 0.6 m over the rails
  Canopy        20 m of the platform's canopy: two columns, a winged roof, benches and a bin under it
  HeadHouse     Central's station building, across the track ends: 52 x 28 m, its floor at z 0 (the platforms'
                level), a glazed vaulted hall between two stone wings; its front toward -y; the sign's board on the
                front (SIGN below)
  AirportStop   the airport station's building beside the platform: x 10.5..20.5, y -15..15, floor at z 0
  TunnelPortal  the tunnel's face at y = 0 looking toward +y (the line goes in toward -y): an arched opening
                11.2 m wide, 7.4 m high, a 40 m lined bore behind it, dark at its end; wing walls
  LCPost        a level crossing's post (origin at its foot): a cross board, two lamps' backboard, a bell
  LCLamp        the post's two lamps' lenses (x < 0 the left, x > 0 the right: the game flashes them in turn)
  GateBase      the barrier's cabinet (origin at its foot; the arm's pivot at GATE_PIVOT)
  GateArm       the barrier's arm, its pivot at the origin, along +x (7.2 m), red and white
  BufferStop    a track's end: a steel frame with two buffers facing -y (origin on the track's centre)
  Signal        a three-lamp signal on its mast (origin at its foot)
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

SPAN, TX, TOP = 64.0, 5.9, 7.7            # the span, the trusses' x, their top chords' top
PF0, PF1, PFH = 3.9, 9.9, 0.6             # the platform: edge, back, height over the rails
SIGN = dict(y=-14.0 - 0.3,  x0=-9.0, x1=9.0, z0=8.6, z1=10.2)          # the head house's sign board (front face)
ASIGN = dict(x=10.40, y0=-6.0, y1=6.0, z0=3.3, z1=4.1)                 # the airport stop's sign (its track-side face)
GATE_PIVOT = (0.0, 0.0, 1.05)

K.SPEC.update({
    'truss': ('#3e5b5f', 0.45, 0.25, 'paint'), 'truss_dark': ('#2c3f42', 0.5, 0.25, 'paint'),
    'stone_w': ('#e4dccb', 0.85, 0.0, 'concrete'), 'stone_c': ('#c9bc9f', 0.88, 0.0, 'concrete'),
    'glass_hall': ('#5d7a86', 0.06, 0.4, 'plain'), 'soot': ('#262422', 0.95, 0.0, 'concrete'),
    'black_matt': ('#0b0b0c', 0.95, 0.0, 'plain'), 'lens_red': ('#d0242a', 0.15, 0.0, 'plain'),
    'lens_green': ('#2fb34a', 0.15, 0.0, 'plain'), 'lens_amber': ('#e09a1c', 0.15, 0.0, 'plain'),
    'tactile': ('#d9b91e', 0.7, 0.0, 'plastic'), 'coping': ('#e8e5de', 0.6, 0.0, 'concrete'),
    'clock_face': ('#f3f1ea', 0.4, 0.0, 'plain'),
    'sleeper': ('#9a958b', 0.9, 0.0, 'concrete'), 'pad': ('#1a1b1c', 0.85, 0.0, 'plain'),
    'clip': ('#3a3d40', 0.5, 0.5, 'cast'), 'plat_pave': ('#b3ada2', 0.85, 0.0, 'concrete'),
    'joint': ('#6f6a62', 0.9, 0.0, 'plain'), 'post_conc': ('#a29e95', 0.9, 0.0, 'concrete'),
    'wire': ('#5d6266', 0.45, 0.8, 'galv'), 'pole_wood': ('#6b5038', 0.85, 0.0, 'wood'),
    'insul': ('#e8e4da', 0.25, 0.0, 'plain'), 'cab_grey': ('#8e9497', 0.55, 0.1, 'paint'),
    'shed_clad': ('#7f8a8e', 0.5, 0.3, 'galv'), 'door_roll': ('#c4c6c4', 0.5, 0.3, 'galv'),
    'lamp_glass': ('#f4f0de', 0.2, 0.0, 'plain'), 'sign_blue': ('#173a63', 0.4, 0.0, 'paint'),
})
TSEG = 6.5                                # a track segment's length (10 sleepers at 0.65 m)


def beam(b, p0, p1, r, key):
    """A square steel member between two points (a 4-sided tube, r its half side)."""
    b.tube([p0, p1], r * 1.41, key, segs=4, bend=0.0)


def truss_span():
    b = Build('TrussSpan')
    L2 = SPAN / 2
    for sx in (-1, 1):
        x = sx * TX
        b.box((0.7, SPAN - 0.4, 0.9), 'truss', at=(x, 0, -1.8))                                  # bottom chord
        b.box((0.7, SPAN - 16.0, 0.7), 'truss', at=(x, 0, TOP - 0.7))                           # top chord
        for sy in (-1, 1):                                                                       # inclined end posts
            beam(b, (x, sy * (L2 - 0.4), -1.35), (x, sy * (L2 - 8.0), TOP - 0.35), 0.34, 'truss')
        for k in range(-3, 4):                                                                    # verticals
            y = k * 8.0
            b.box((0.5, 0.42, TOP - 0.7 + 0.9), 'truss', at=(x, y, -0.9))
        for k in range(-3, 3):                                                                    # diagonals (Pratt: down toward the middle)
            y0, y1 = k * 8.0, (k + 1) * 8.0
            if y1 <= 0:
                beam(b, (x, y0, TOP - 0.7), (x, y1, -0.9), 0.18, 'truss')
            else:
                beam(b, (x, y1, TOP - 0.7), (x, y0, -0.9), 0.18, 'truss')
        # rivet strips (gusset plates at the joints)
        for k in range(-3, 4):
            for z in (-1.35, TOP - 0.35):
                b.box((0.78, 1.6, 1.1), 'truss_dark', at=(x, k * 8.0, z - 0.55))
        # bearings
        for sy in (-1, 1):
            b.box((1.2, 1.0, 0.5), 'iron', at=(x, sy * (L2 - 0.5), -2.3))
    # the top: struts at the verticals, X bracing between, portal frames at the ends
    for k in range(-3, 4):
        b.box((2 * TX, 0.4, 0.45), 'truss', at=(0, k * 8.0, TOP - 0.75))
    for k in range(-3, 3):
        y0, y1 = k * 8.0, (k + 1) * 8.0
        beam(b, (-TX, y0, TOP - 0.55), (TX, y1, TOP - 0.55), 0.1, 'truss')
        beam(b, (TX, y0, TOP - 0.55), (-TX, y1, TOP - 0.55), 0.1, 'truss')
    for sy in (-1, 1):
        y = sy * 24.0
        b.prism([(-TX, TOP - 0.7), (TX, TOP - 0.7), (TX, TOP - 2.2), (3.0, TOP - 1.5), (-3.0, TOP - 1.5), (-TX, TOP - 2.2)],
                0.3, 'truss', axis='y', at=(0, y, 0))
    # the deck: cross girders every 4 m, the ballast's trough, walkways with railings inside the trusses
    for k in range(-8, 9):
        b.box((2 * TX, 0.5, 0.75), 'truss_dark', at=(0, k * 3.95, -1.75))
    b.box((9.4, SPAN - 0.2, 0.1), 'truss_dark', at=(0, 0, -1.0))
    for sx in (-1, 1):
        b.box((0.2, SPAN - 0.2, 0.75), 'concrete', at=(sx * 4.75, 0, -1.0))                     # the trough's curbs
        b.box((0.9, SPAN - 0.4, 0.06), 'galv', at=(sx * 5.3, 0, -0.32))                          # the walkways
        for k in range(-16, 17):
            b.box((0.06, 0.06, 1.05), 'galv', at=(sx * 4.9, k * 1.95, -0.26))
        b.box((0.05, SPAN - 0.4, 0.06), 'galv', at=(sx * 4.9, 0, 0.73))
        b.box((0.04, SPAN - 0.4, 0.04), 'galv', at=(sx * 4.9, 0, 0.3))
    return b.done()


def pier():
    b = Build('Pier')
    b.box((15.0, 4.2, 1.3), 'concrete', at=(0, 0, -3.6))
    b.box((15.6, 4.6, 0.12), 'concrete_dark', at=(0, 0, -2.42))
    b.box((10.0, 3.0, 26.4), 'concrete', at=(0, 0, -30.0))
    for sx in (-1, 1):
        b.cyl(1.5, 1.5, 26.4, 'concrete', at=(sx * 5.0, 0, -30.0), segs=20)
    for sx in (-1, 1):                                       # plinths for the bearings
        for sy in (-1, 1):
            b.box((1.6, 1.3, 0.12), 'concrete_dark', at=(sx * TX, sy * 0.55, -2.42))
    return b.done()


def abutment():
    b = Build('Abutment')
    b.box((16.0, 3.0, 9.6), 'concrete', at=(0, 1.5, -12.0))           # the body, its face at y = 0
    b.box((16.0, 2.0, 1.95), 'concrete', at=(0, 2.0, -2.4))          # the backwall over the bearing shelf
    b.box((16.4, 0.5, 0.4), 'concrete_dark', at=(0, -0.05, -2.8))    # the shelf's nose
    for sx in (-1, 1):
        b.prism([(0.0, -12.0), (0.0, -0.45), (10.0, -0.9), (10.0, -9.0)], 0.6, 'concrete', axis='x', at=(sx * 7.7, 0, 0))
        b.box((0.8, 10.2, 0.25), 'concrete_dark', at=(sx * 7.7, 5.0, -0.6))
    return b.done()


def platform():
    b = Build('Platform')
    w = PF1 - PF0
    b.box((w, 20.0, PFH + 0.85), 'concrete', at=((PF0 + PF1) / 2, 0, -0.85))
    b.box((0.5, 20.0, 0.08), 'coping', at=(PF0 + 0.22, 0, PFH))                   # the coping, over the edge
    b.box((0.12, 20.0, 0.012), 'paint_yellow', at=(PF0 + 0.95, 0, PFH))           # the line not to cross
    b.box((0.6, 20.0, 0.015), 'tactile', at=(PF0 + 1.35, 0, PFH))                 # the tactile strip
    b.box((w - 1.8, 20.0, 0.02), 'plat_pave', at=(PF0 + 1.65 + (w - 1.8) / 2, 0, PFH - 0.01))
    for k in range(10):                                                            # the paving's joints
        b.box((w - 1.8, 0.03, 0.004), 'joint', at=(PF0 + 1.65 + (w - 1.8) / 2, -10 + 1.0 + k * 2.0, PFH + 0.01))
    for x in (PF0 + 3.2, PF0 + 4.6):
        b.box((0.03, 20.0, 0.004), 'joint', at=(x, 0, PFH + 0.01))
    b.box((0.25, 20.0, 0.55), 'concrete_dark', at=(PF0 + 0.12, 0, -0.85))        # the edge wall's shadow recess
    return b.done()


def canopy():
    b = Build('Canopy')
    xc, H = 7.4, 3.5
    for y in (-5.0, 5.0):
        b.cyl(0.14, 0.14, H, 'paint_white', at=(xc, y, PFH), segs=14)
        b.box((0.7, 0.5, 0.12), 'paint_white', at=(xc, y, PFH))
        b.prism([(xc - 2.6, PFH + H + 0.25), (xc + 2.4, PFH + H + 0.1), (xc + 0.2, PFH + H - 0.5)], 0.18, 'paint_white', axis='y', at=(0, y, 0))
    b.prism([(PF0 + 0.7, PFH + H + 0.35), (xc, PFH + H), (PF1 + 0.1, PFH + H + 0.55), (PF1 + 0.1, PFH + H + 0.68),
             (xc, PFH + H + 0.14), (PF0 + 0.7, PFH + H + 0.5)], 20.0, 'alu', axis='y')
    b.box((0.2, 20.0, 0.25), 'paint_white', at=(PF0 + 0.75, 0, PFH + H + 0.3))   # the gutter
    for y in (-7.5, -2.5, 2.5, 7.5):                                               # lights under it
        b.box((0.25, 1.4, 0.06), 'emit_warm', at=(xc - 1.0, y, PFH + H - 0.06))
    for y in (-2.4, 2.4):                                                          # benches
        b.box((0.45, 1.8, 0.05), 'wood_light', at=(xc + 1.1, y, PFH + 0.45))
        b.box((0.06, 1.8, 0.4), 'wood_light', at=(xc + 1.32, y, PFH + 0.5))
        for dy in (-0.75, 0.75):
            b.box((0.42, 0.06, 0.45), 'iron', at=(xc + 1.1, y + dy, PFH))
    b.cyl(0.24, 0.24, 0.85, 'paint_grey', at=(xc + 1.1, 0, PFH), segs=14)          # a bin
    zs = PFH + H - 1.05                                                            # the departures screen, hung under
    for dy in (-0.55, 0.55):                                                       # the roof over the middle
        b.box((0.03, 0.03, 0.55), 'iron', at=(xc - 1.0, dy, zs + 0.5))
    b.box((0.16, 1.5, 0.5), 'paint_black', at=(xc - 1.0, 0, zs), bevel=0.02)
    for sx in (-1, 1):
        for k in range(3):                                                         # its lines of amber text
            for j, ln in enumerate((0.42, 0.28, 0.2)):
                b.box((0.01, ln, 0.05), 'emit_warm', at=(xc - 1.0 + sx * 0.081, -0.6 + 0.08 + j * 0.5 + ln / 2 - 0.1, zs + 0.34 - k * 0.12))
    b.box((0.08, 0.9, 1.25), 'paint_white', at=(xc + 0.0, 5.0 + 0.62, PFH + 0.5))      # a timetable board by a column
    b.box((0.1, 0.8, 1.1), 'paint_blue', at=(xc + 0.0, 5.0 + 0.62, PFH + 0.57))
    for k in range(7):
        b.box((0.11, 0.6, 0.04), 'paint_white', at=(xc + 0.0, 5.0 + 0.62, PFH + 0.75 + k * 0.12))
    return b.done()


def head_house():
    b = Build('HeadHouse')
    W2, D2 = 26.0, 14.0
    b.box((2 * W2 + 1, 2 * D2 + 1, 0.3), 'stone_c', at=(0, 0, -0.3))
    # the wings: three floors of stone, tall windows in deep reveals, a cornice
    for sx in (-1, 1):
        x0, x1 = sx * 11.0, sx * W2
        cx = (x0 + x1) / 2
        b.box((15.0, 2 * D2, 11.0), 'stone_w', at=(cx, 0, 0))
        b.box((15.6, 2 * D2 + 0.6, 0.6), 'stone_c', at=(cx, 0, 11.0))
        b.box((15.2, 2 * D2 + 0.2, 0.9), 'stone_c', at=(cx, 0, 0))
        for f in range(3):
            z = 1.4 + f * 3.4
            for k in range(5):
                x = cx - 6.0 + k * 3.0
                for sy in (-1, 1):
                    b.box((1.5, 0.14, 2.2), 'glass_dark', at=(x, sy * (D2 + 0.02), z))
                    b.box((1.9, 0.3, 0.14), 'stone_c', at=(x, sy * (D2 + 0.08), z - 0.14))
        for k in range(8):
            y = -D2 + 2.5 + k * 3.3
            b.box((0.14, 1.5, 2.2), 'glass_dark', at=(x1 + sx * 0.02, y, 4.8))
    # the hall: a barrel vault of glass on steel ribs over x -11..11, its gable a big arched window
    R, zs = 11.0, 9.0
    n = 18
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        p0 = (R * math.cos(a0), zs + 0.45 * R * math.sin(a0)); p1 = (R * math.cos(a1), zs + 0.45 * R * math.sin(a1))
        b.prism([(p0[0], p0[1]), (p1[0], p1[1]), (p1[0] * 0.995, p1[1] + 0.08), (p0[0] * 0.995, p0[1] + 0.08)], 2 * D2, 'glass_hall', axis='y')
    for k in range(9):
        y = -D2 + k * (2 * D2) / 8
        pts = [(R * math.cos(math.pi * j / 16), y, zs + 0.45 * R * math.sin(math.pi * j / 16) + 0.1) for j in range(17)]
        b.tube(pts, 0.16, 'truss_dark', segs=6, bend=0.3)
    for sx in (-1, 1):
        b.box((0.8, 2 * D2, zs), 'stone_w', at=(sx * 10.6, 0, 0))
    for sy in (-1, 1):
        y = sy * D2
        # the gable: glazing in a stone arch frame
        pts = [(R * math.cos(math.pi * j / 16), zs + 0.45 * R * math.sin(math.pi * j / 16)) for j in range(17)]
        b.prism([(-10.2, 0.0), (10.2, 0.0)] + [(p[0] * 0.93, p[1] - 0.2) for p in pts], 0.12, 'glass_hall', axis='y', at=(0, y + sy * 0.05, 0))
        b.tube([(p[0], y + sy * 0.25, p[1]) for p in pts], 0.38, 'stone_c', segs=6, bend=0.3)
        for x in (-6.0, -2.0, 2.0, 6.0):
            b.box((0.22, 0.3, zs + 1.5 - abs(x) * 0.15), 'truss_dark', at=(x, y + sy * 0.12, 0))
        for z in (3.6, 7.0):
            b.box((20.4, 0.3, 0.2), 'truss_dark', at=(0, y + sy * 0.12, z))
    # the front (-y): the sign's board, a clock in the gable's crown, the entrance canopy on posts, steps
    b.box((SIGN['x1'] - SIGN['x0'] + 0.6, 0.3, SIGN['z1'] - SIGN['z0'] + 0.5), 'stone_c', at=(0, -D2 - 0.15, SIGN['z0'] - 0.25))
    b.cyl(1.2, 1.2, 0.25, 'clock_face', at=(0, -D2 - 0.3, 12.0), rot=RX(90), segs=32)
    b.cyl(1.38, 1.38, 0.2, 'truss_dark', at=(0, -D2 - 0.12, 12.0), rot=RX(90), segs=32)
    b.box((0.06, 0.05, 0.85), 'black_matt', at=(0, -D2 - 0.45, 12.0))
    b.box((0.6, 0.05, 0.06), 'black_matt', at=(0.3, -D2 - 0.45, 12.0))
    b.box((24.0, 5.0, 0.35), 'truss', at=(0, -D2 - 2.5, 4.2))
    for x in (-10.5, -3.5, 3.5, 10.5):
        b.cyl(0.16, 0.16, 4.2, 'truss_dark', at=(x, -D2 - 4.6, 0), segs=12)
    for k in range(3):
        b.box((20.0, 0.4, 0.15), 'stone_c', at=(0, -D2 - 5.2 - k * 0.4, -0.15 * (k + 1)))
    return b.done()


def airport_stop():
    b = Build('AirportStop')
    x0, x1, L = 10.5, 20.5, 30.0
    b.box((x1 - x0, L, 0.2), 'terrazzo', at=((x0 + x1) / 2, 0, -0.2))
    b.box((x1 - x0, L, 4.4), 'glass_hall', at=((x0 + x1) / 2, 0, 0))
    for k in range(11):                                                       # the mullions
        y = -L / 2 + k * L / 10
        for x in (x0 - 0.02, x1 + 0.02):
            b.box((0.1, 0.12, 4.4), 'alu', at=(x, y, 0))
    b.box((x1 - x0 + 0.1, L, 0.8), 'paint_white', at=((x0 + x1) / 2, 0, 4.4))  # the fascia
    n = 12
    for k in range(n):                                                         # a curved roof, out over the platform
        a0, a1 = k / n, (k + 1) / n
        f = lambda t: (PF0 + 0.6 + (x1 + 1.0 - PF0 - 0.6) * t, 5.6 + 1.4 * math.sin(math.pi * t))
        p0, p1 = f(a0), f(a1)
        b.prism([p0, p1, (p1[0], p1[1] + 0.25), (p0[0], p0[1] + 0.25)], L + 4.0, 'alu', axis='y')
    for y in (-14.0, -4.0, 4.0, 14.0):
        b.cyl(0.18, 0.12, 5.6 + 1.4 * math.sin(math.pi * (7.0 - PF0 - 0.6) / (x1 + 1.0 - PF0 - 0.6)) - PFH,
              'paint_white', at=(7.0, y, PFH), segs=12)
    b.box((0.1, ASIGN['y1'] - ASIGN['y0'] + 0.4, ASIGN['z1'] - ASIGN['z0'] + 0.3), 'truss_dark',
          at=(x0 - 0.05, 0, ASIGN['z0'] - 0.15))
    for y in (-11.0, 11.0):                                                    # doors
        b.box((0.06, 2.4, 2.3), 'truss_dark', at=(x0 - 0.03, y, 0))
    return b.done()


def tunnel_portal():
    b = Build('TunnelPortal')
    hw, sp, rise, T, H = 5.6, 4.0, 3.4, 6.0, 12.0
    arch = [(hw * math.cos(math.pi * j / 16), sp + rise * math.sin(math.pi * j / 16)) for j in range(17)]
    # the face: piers either side of the opening, the spandrel over it, a cornice and a parapet
    for sx in (-1, 1):
        b.box((3.8, T, H + 0.8), 'stone_c', at=(sx * (hw + 1.9), -T / 2, -0.8))
    b.prism(arch + [(-hw, H), (hw, H)], T, 'stone_c', axis='y', at=(0, -T / 2, 0))
    b.box((19.2, T + 0.6, 0.6), 'stone_w', at=(0, -T / 2 + 0.3, H))
    b.box((18.6, 0.7, 1.1), 'stone_c', at=(0, -0.35, H + 0.6))
    # the voussoirs round the opening, and the keystone
    for j in range(16):
        a = math.pi * (j + 0.5) / 16
        x, z = (hw + 0.5) * math.cos(a), sp + (rise + 0.5) * math.sin(a)
        b.box((0.9, 0.3, 1.1), 'stone_w', at=(x, 0.15, z - 0.55), rot=RY(-math.degrees(a) + 90))
    b.box((1.2, 0.4, 1.6), 'stone_w', at=(0, 0.2, sp + rise - 0.2))
    # the wing walls, back along the cutting's sides
    for sx in (-1, 1):
        b.prism([(0.0, -0.8), (0.0, H + 0.6), (12.0, 2.0), (12.0, -0.8)], 1.2, 'stone_c', axis='x',
                at=(sx * 9.3, 0, 0), rot=RZ(-sx * 18))
    # the bore: the walls, the vault in panels, sooty; a black end
    D = 40.0
    for sx in (-1, 1):
        b.box((0.4, D, sp + 0.8), 'soot', at=(sx * (hw + 0.2), -D / 2 - 0.2, -0.8))
    for j in range(16):
        p0, p1 = arch[j], arch[j + 1]
        b.prism([p0, p1, (p1[0] * 1.06, p1[1] + 0.3), (p0[0] * 1.06, p0[1] + 0.3)], D, 'soot', axis='y', at=(0, -D / 2 - 0.2, 0))
    b.box((2 * hw + 0.8, 0.3, sp + rise + 1.4), 'black_matt', at=(0, -D, -0.8))
    return b.done()


def lc_post():
    b = Build('LCPost')
    b.cyl(0.38, 0.38, 0.3, 'concrete', at=(0, 0, 0), segs=16)
    b.cyl(0.08, 0.08, 4.4, 'paint_white', at=(0, 0, 0.3), segs=12)
    for k in range(6):                                        # red bands on the post
        b.cyl(0.085, 0.085, 0.25, 'paint_red', at=(0, 0, 0.6 + k * 0.5), segs=12)
    # the cross board (white with a red rim), over the lamps
    for a in (35, -35):
        b.box((2.2, 0.06, 0.34), 'paint_red', at=(0, -0.12, 3.9), rot=RY(a))
        b.box((2.1, 0.07, 0.24), 'paint_white', at=(0, -0.13, 3.92), rot=RY(a))
    # the lamps' backboard and hoods
    b.box((1.7, 0.06, 0.62), 'black_matt', at=(0, -0.1, 2.55))
    b.box((0.06, 0.06, 0.4), 'paint_white', at=(0, -0.13, 2.66))
    for sx in (-1, 1):
        b.cyl(0.24, 0.24, 0.05, 'black_matt', at=(sx * 0.55, -0.16, 2.86), rot=RX(90), segs=20)
        b.prism([(-0.27, 0.0), (0.27, 0.0), (0.22, 0.3), (-0.22, 0.3)], 0.07, 'black_matt', axis='y',
                at=(sx * 0.55, -0.32, 2.86 + 0.24), rot=RX(-20))
    b.cyl(0.18, 0.12, 0.2, 'iron', at=(0, 0, 4.7), segs=14)   # the bell
    b.box((0.4, 0.3, 0.5), 'paint_grey', at=(0, 0.25, 1.2))   # its box
    return b.done()


def lc_lamp():
    b = Build('LCLamp')
    for sx in (-1, 1):
        b.cyl(0.17, 0.17, 0.06, 'lens_red', at=(sx * 0.55, -0.2, 2.86), rot=RX(90), segs=20)
    return b.done()


def gate_base():
    b = Build('GateBase')
    b.box((0.7, 0.6, 0.25), 'concrete', at=(0, 0, 0))
    b.box((0.5, 0.45, 1.2), 'paint_white', at=(0, 0, 0.25), bevel=0.04)
    b.box((0.54, 0.49, 0.06), 'paint_grey', at=(0, 0, 1.45))
    b.cyl(0.12, 0.12, 0.3, 'iron', at=(0, -0.3, GATE_PIVOT[2]), rot=RX(90), segs=14)
    return b.done()


def gate_arm():
    b = Build('GateArm')
    L = 7.2
    b.box((1.0, 0.2, 0.35), 'iron', at=(-0.5, 0, -0.17))          # the counterweight end
    for k in range(12):
        x0 = 0.1 + k * (L - 0.1) / 12
        b.box(((L - 0.1) / 12, 0.1, 0.14), 'paint_red' if k % 2 == 0 else 'paint_white', at=(x0 + (L - 0.1) / 24, 0, -0.07))
    for x in (2.0, 4.5, 6.9):
        b.cyl(0.06, 0.06, 0.05, 'lens_red', at=(x, -0.06, 0.12), rot=RX(90), segs=12)
    return b.done()


def buffer_stop():
    b = Build('BufferStop')
    for sx in (-1, 1):
        b.box((0.3, 2.8, 0.25), 'iron', at=(sx * 0.75, 0.9, -0.17), rot=None)
        beam(b, (sx * 0.75, -0.2, 1.05), (sx * 0.75, 2.4, -0.05), 0.12, 'paint_red')
        b.box((0.3, 0.3, 1.1), 'paint_red', at=(sx * 0.75, -0.2, -0.05))
        b.cyl(0.2, 0.2, 0.45, 'iron', at=(sx * 0.85, -0.35, 0.8), rot=RX(90), segs=16)
        b.cyl(0.32, 0.32, 0.06, 'galv', at=(sx * 0.85, -0.6, 0.8), rot=RX(90), segs=20)
    b.box((2.6, 0.25, 0.5), 'paint_red', at=(0, -0.2, 0.55))
    b.box((0.9, 0.05, 0.5), 'paint_white', at=(0, -0.34, 0.55))
    b.box((0.9, 0.06, 0.12), 'paint_red', at=(0, -0.36, 0.74))
    return b.done()


def signal():
    b = Build('Signal')
    b.cyl(0.3, 0.3, 0.3, 'concrete', at=(0, 0, 0), segs=14)
    b.cyl(0.09, 0.07, 5.2, 'galv', at=(0, 0, 0.3), segs=12)
    b.box((0.55, 0.3, 1.5), 'black_matt', at=(0, 0, 4.6), bevel=0.05)
    for k, key in enumerate(('lens_green', 'lens_amber', 'lens_red')):
        z = 4.85 + k * 0.45
        b.cyl(0.12, 0.12, 0.05, key, at=(0, -0.17, z), rot=RX(90), segs=16)
        b.prism([(-0.16, 0.0), (0.16, 0.0), (0.13, 0.2), (-0.13, 0.2)], 0.05, 'black_matt', axis='y', at=(0, -0.3, z + 0.12), rot=RX(-15))
    b.box((0.1, 0.6, 0.1), 'galv', at=(0, 0.3, 1.2))
    return b.done()


def track_seg():
    """6.5 m of one track: ten prestressed concrete sleepers (tapered), their rail pads, cast shoulders and spring
    clips (the rails are the game's), the origin on the track's centre at the rails' top."""
    b = Build('TrackSeg')
    for k in range(10):
        y = -TSEG / 2 + 0.325 + k * 0.65
        b.prism([(-0.15, -0.405), (0.15, -0.405), (0.11, -0.185), (-0.11, -0.185)], 2.6, 'sleeper', axis='x', at=(0, y, 0))
        for sx in (-1, 1):
            x = sx * 0.7525
            b.box((0.16, 0.19, 0.012), 'pad', at=(x, y, -0.185))
            for o in (-1, 1):
                b.box((0.05, 0.11, 0.06), 'clip', at=(x + o * 0.095, y, -0.185))
                b.box((0.07, 0.018, 0.018), 'clip', at=(x + o * 0.095, y, -0.145))
    return b.done()


def line_fence():
    """10 m of the lineside fence: concrete posts every 2.5 m, five tensioned wires, a strand of barbed wire on top."""
    b = Build('LineFence')
    for k in range(4):
        y = -5 + 1.25 + k * 2.5
        b.box((0.11, 0.11, 1.65), 'post_conc', at=(0, y, 0), bevel=0.015)
    for z in (0.25, 0.55, 0.85, 1.15, 1.45):
        b.box((0.012, 10.0, 0.012), 'wire', at=(0, 0, z))
    b.box((0.016, 10.0, 0.016), 'iron', at=(0, 0, 1.6))
    return b.done()


def km_post():
    """A kilometre post: a white concrete post with a black plate on both faces (the number is the game's)."""
    b = Build('KmPost')
    b.box((0.16, 0.16, 1.3), 'post_conc', at=(0, 0, 0), bevel=0.02)
    for sx in (-1, 1):
        b.box((0.012, 0.3, 0.22), 'black_matt', at=(sx * 0.085, 0, 0.95))
    b.box((0.2, 0.2, 0.05), 'concrete_dark', at=(0, 0, 1.3))
    return b.done()


def relay_box():
    """A relay cabinet on its concrete plinth beside the track: two doors, louvres, a cable duct into the ground."""
    b = Build('RelayBox')
    b.box((1.4, 0.8, 0.25), 'concrete', at=(0, 0, 0))
    b.box((1.2, 0.65, 1.55), 'cab_grey', at=(0, 0, 0.25), bevel=0.02)
    b.box((1.28, 0.72, 0.06), 'cab_grey', at=(0, 0, 1.8))
    for x in (-0.3, 0.3):
        b.box((0.56, 0.012, 1.4), 'galv', at=(x, -0.33, 0.32))
        b.box((0.03, 0.03, 0.12), 'iron', at=(x + (0.22 if x < 0 else -0.22), -0.345, 1.0))
        for k in range(5):
            b.box((0.4, 0.016, 0.025), 'iron', at=(x, -0.34, 1.3 + k * 0.05))
    b.box((0.35, 0.3, 0.3), 'concrete_dark', at=(0.0, 0.5, 0.0))
    return b.done()


def tele_pole():
    """A lineside pole: a tarred timber pole, 8 m, with a crossarm and four glass insulators."""
    b = Build('TelePole')
    b.cyl(0.13, 0.1, 8.0, 'pole_wood', at=(0, 0, 0), segs=10)
    b.box((1.7, 0.1, 0.1), 'pole_wood', at=(0, 0, 7.25))
    for x in (-0.75, -0.3, 0.3, 0.75):
        b.cyl(0.018, 0.018, 0.12, 'iron', at=(x, 0, 7.35), segs=6)
        b.cyl(0.045, 0.035, 0.1, 'insul', at=(x, 0, 7.45), segs=10)
    b.tube([(0, 0, 6.9), (-0.45, 0, 7.25)], 0.02, 'iron', segs=5, bend=0.0)
    return b.done()


def plat_lamp():
    """A platform lamp: a slim post, a curved arm, a lantern; a small blue board halfway up."""
    b = Build('PlatLamp')
    b.box((0.3, 0.3, 0.06), 'iron', at=(0, 0, 0))
    b.cyl(0.06, 0.05, 4.4, 'paint_grey', at=(0, 0, 0.06), segs=12)
    b.tube([(0, 0, 4.4), (0, 0, 4.6), (0.15, 0, 4.75), (0.55, 0, 4.75)], 0.035, 'paint_grey', segs=8, bend=0.1)
    b.box((0.5, 0.24, 0.12), 'paint_grey', at=(0.65, 0, 4.66))
    b.box((0.44, 0.2, 0.03), 'emit_warm', at=(0.65, 0, 4.63))
    b.box((0.04, 0.6, 0.35), 'sign_blue', at=(0.06, 0, 2.6))
    return b.done()


def plat_fence():
    """20 m of railing along a platform's back: posts every 2.5 m, a top rail, a mid rail and vertical bars."""
    b = Build('PlatFence')
    for k in range(9):
        b.box((0.06, 0.06, 1.15), 'paint_grey', at=(0, -10 + k * 2.5, 0))
    for z in (0.1, 0.55, 1.1):
        b.box((0.05, 20.0, 0.05), 'paint_grey', at=(0, 0, z))
    for k in range(80):
        b.box((0.02, 0.02, 1.0), 'paint_grey', at=(0, -10 + 0.125 + k * 0.25, 0.12))
    return b.done()


def maint_shed():
    """The track crew's shed at Central: 18 x 10 m, corrugated walls, two roller doors toward the track (-y), an
    office at one end with windows and a door, a roof with a ridge, a skip and a stack of spare sleepers."""
    b = Build('MaintShed')
    W, D, H = 18.0, 10.0, 5.2
    b.box((W + 1, D + 1, 0.2), 'concrete', at=(0, 0, 0))
    b.box((W, D, H), 'shed_clad', at=(0, 0, 0.2))
    b.prism([(-D / 2 - 0.3, H + 0.2), (D / 2 + 0.3, H + 0.2), (0, H + 1.6)], W + 0.6, 'paint_grey', axis='x')
    for x in (-4.5, 1.5):
        b.box((4.0, 0.06, 4.0), 'door_roll', at=(x, -D / 2 - 0.02, 0.2))
        b.box((4.3, 0.12, 0.3), 'paint_grey', at=(x, -D / 2 - 0.05, 4.2))
    b.box((4.8, 0.08, 4.4), 'paint_white', at=(6.5, -D / 2 - 0.03, 0.2))            # the office's front
    for x in (5.3, 7.7):
        b.box((1.2, 0.05, 1.0), 'glass_hall', at=(x, -D / 2 - 0.08, 1.6))
    b.box((0.95, 0.05, 2.1), 'paint_blue', at=(6.5, -D / 2 - 0.08, 0.2))
    b.box((3.6, 1.8, 1.2), 'paint_yellow', at=(-W / 2 - 2.5, -2.0, 0.0), bevel=0.03)   # a skip
    for k in range(6):                                                              # spare sleepers
        b.box((2.6, 0.26, 0.2), 'sleeper', at=(-W / 2 - 2.5, 2.0 + (k % 3) * 0.3, (k // 3) * 0.2))
    return b.done()


ALL = [truss_span, pier, abutment, platform, canopy, head_house, airport_stop, tunnel_portal, lc_post, lc_lamp,
       gate_base, gate_arm, buffer_stop, signal, track_seg, line_fence, km_post, relay_box, tele_pole, plat_lamp,
       plat_fence, maint_shed]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = [fn() for fn in ALL]
    by = {o.name: o for o in obs}
    for ob in obs:
        K.log(ob.name, 'dims', tuple(round(d, 2) for d in ob.dimensions), 'verts', len(ob.data.vertices), 'faces', len(ob.data.polygons))
        assert len(ob.data.polygons) < 30000, (ob.name, 'too heavy')
    # checks: the span's length and height; a train (4.65 m tall, 3.0 m wide, on tracks 2.25 out) clears the
    # trusses, the portal's frames and the tunnel's opening; the platform's edge clears a car's side (1.5 m)
    ts = by['TrussSpan']; xs = [v.co.x for v in ts.data.vertices]; ys = [v.co.y for v in ts.data.vertices]
    assert abs(max(ys) - min(ys) - SPAN) < 0.2, ('span length', max(ys) - min(ys))
    assert TX - 0.35 > 2.25 + 1.5 + 0.6, 'the trusses too close to the trains'
    pz = [v.co.z for v in ts.data.vertices if abs(v.co.x) < 3.05]
    assert min(z for z in pz if z > 0.5) > 4.65 + 0.6, ('the portal frames too low', min(z for z in pz if z > 0.5))
    assert PF0 - 2.25 > 1.5 + 0.08, 'the platform touches the trains'
    tp = by['TunnelPortal']
    for v in tp.data.vertices:
        c = v.co
        if -38 < c.y < -1 and abs(c.x) < 2.25 + 1.55 and 0.0 < c.z < 4.75:
            raise AssertionError(('the bore too tight', tuple(c)))
    out = os.path.abspath(os.path.join(OUT, 'rail.glb'))
    for ob in obs:                                       # (the big things get no more of the atlas than they need)
        if ob.name in ('TrussSpan', 'HeadHouse', 'TunnelPortal', 'Pier', 'Abutment', 'AirportStop', 'MaintShed', 'LineFence', 'PlatFence'):
            ob['texel'] = 0.6
    report = K.bake_and_export(obs, out, size=SIZE, name='Rail', samples=32,
                               extras=dict(TSEG=TSEG, SPAN=SPAN, TX=TX, TOP=TOP, PF0=PF0, PF1=PF1, PFH=PFH, SIGN=SIGN, ASIGN=ASIGN, GATE_PIVOT=GATE_PIVOT))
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
        shots = [('Rail0', ['TrussSpan'], (-40, -60, 25), (0, 0, 2), 35),
                 ('Rail1', ['HeadHouse'], (-40, -55, 15), (0, 0, 6), 32),
                 ('Rail2', ['TunnelPortal'], (-14, 28, 9), (0, 0, 5), 32),
                 ('Rail3', ['Platform', 'Canopy', 'AirportStop'], (-12, -40, 12), (10, 0, 2), 32),
                 ('Rail4', ['LCPost', 'LCLamp', 'GateBase', 'GateArm', 'BufferStop', 'Signal'], (6, -12, 4), (3, 0, 1.6), 35),
                 ('Rail5', ['TrackSeg'], (3.5, -5.5, 2.2), (0, 0, -0.3), 40),
                 ('Rail6', ['MaintShed', 'RelayBox', 'TelePole', 'KmPost', 'LineFence', 'PlatLamp', 'PlatFence'], (-26, -40, 12), (0, 0, 3), 40)]
        pos = {'LCPost': (0, 0, 0), 'LCLamp': (0, 0, 0), 'GateBase': (1.2, 0, 0), 'GateArm': (1.2, 0, 1.05),
               'BufferStop': (6, 2, 0), 'Signal': (9, 0, 0)}
        pos6 = {'RelayBox': (12, -9, 0), 'TelePole': (15, -9, 0), 'KmPost': (17, -10, 0), 'LineFence': (-15, -10, 0),
                'PlatLamp': (19, -8, 0), 'PlatFence': (-22, -14, 0)}
        for name, show, cl, tg, lens in shots:
            for o in obs:
                o.hide_render = o.name not in show
                o.location = pos.get(o.name, (0, 0, 0)) if name == 'Rail4' else pos6.get(o.name, (0, 0, 0)) if name == 'Rail6' else (0, 0, 0)
            cam.location = cl; cam.data.lens = lens
            cam.rotation_euler = (Vector(tg) - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = os.path.join(RENDERS, name + '.jpg'); sc.render.image_settings.file_format = 'JPEG'
            bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()

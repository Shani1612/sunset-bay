"""Which line and which cell of the sheet is what (numbers: python car/sheet.py suv --look / --faces VIEW OUT.png)."""
SIZE = 4.920, 1.980, 1.872, 2.850                       # length, width, height without the rails, wheelbase
VIEW = dict(side='side', top='top', rear='b', front='a')
FACES = dict(
    side=dict(deflector=[38], not_body=[39, 20, 45, 30, 61, 75, 35, 56], FD=[17, 2, 27, 46, 36, 62, 77, 30, 61, 75, 54, 100, 105, 107], RD=[15, 5, 21, 52, 29, 41, 37, 40, 53, 101, 103], GF=[2], GR=[5], GX=[21], GQ=[6], dlo_f=[2, 27, 46, 36, 62, 77, 30, 61, 75], dlo_r=[5, 21, 52, 29, 41, 37, 40], dlo_q=[6, 31], clad=[18, 12, 23, 26, 108, 9, 10, 19, 102, 34],
              head=[33, 76, 49], lamps=[33, 76, 49], taillamps=[32, 57, 47, 48], hood=[11], fbump=[25, 102, 34, 38, 22, 42, 96], rbump=[16, 19, 51, 50], tail=[32, 57, 47, 48], rwin=[58], spoiler=[78], mirror=[30, 61, 75], handle_f=[54], handle_r=[53], wind=[24], arch_f=[3, 9], arch_r=[4, 10]),
    top=dict(not_body=[34, 35, 67, 68, 48], roof=[0, 2, 4, 9], sun=[2, 4, 9], wind=[3, 10], cowl=[5], hood=[1], gate=[28, 29, 16], spoiler=[8], rwin=[16], GF=[18], GR=[22], GX=[38], GQ=[25], mirror=[34], tail=[47]),
    front=dict(not_body=[18, 19, 41, 42, 35, 36, 37, 38, 8, 9, 47], wind=[0, 3], wind_clear=[0], hood=[2], head=[12, 13], lamps=[12, 13], strip=[1, 15], nothood=[1, 5, 12, 13], ugrille=[5], mouth=[], fog=[25, 26], lip=[4, 6, 7], fbump=[1, 5, 15, 6, 7, 10, 11, 4, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34], mirror=[19, 42, 35]),
    rear=dict(not_body=[16, 17, 21, 22, 43, 44, 39, 40, 36, 37, 38, 11, 12], rwin=[1, 3, 29], rwin_clear=[1, 3], gate=[1, 3, 6, 18, 10, 29], tail=[14, 15, 25, 26, 27, 28], taillamps=[14, 15, 25, 26, 27, 28], spoiler=[13], hlamp=[29], rbump=[4, 5, 2, 32, 33, 34, 35], plate=[10], valance=[2, 32, 33, 34, 35], mirror=[17, 44, 40]))
_x, _z = lambda u: (u - 1013.5) * .0025886, lambda v: (768 - v) * .0025886           # (points read off the picture of the faces)
_B = [(901, 322), (905, 360), (909, 410), (911, 440), (909, 480), (903, 530), (897, 570), (893, 612)]; _A = [(1319, 330), (1320, 420), (1318, 480), (1313, 530), (1308, 570), (1305, 612)]; _p = lambda L: [(_x(u), _z(v)) for u, v in L]
# the doors, the back door and the bumper's mouth: the drawing's lines stop before they close these cells
PART = {('side', 'clad'): [(35, (-1.99, .37, -1.84, .66))], ('side', 'FD'): [(0, _p(_B + _A[::-1]))], ('side', 'RD'): [(0, _p([(500, 300)] + _B + [(500, 612)])), (23, _p([(500, 300), (720, 300), (720, 612), (500, 612)]))], ('front', 'mouth'): [(1, (-.37, .385, .37, .54))], ('rear', 'gate'): [(0, (-.655, .676, .655, 1.3))], ('rear', 'rbump'): [(0, (-.80, .29, .80, .700))], ('rear', 'valance'): [(0, (-.80, .28, .80, .545)), (4, (-1.1, .2, 0, .545)), (5, (0, .2, 1.1, .545))],
        ('front', 'fbump'): [(17, (-1.1, .3, 0, .905)), (16, (0, .3, 1.1, .905))],
        ('top', 'roof'): [(i, (-2.02, -.66, -1.5, .66)) for i in (6, 7, 59, 60)], ('top', 'spoiler'): [(i, (-2.4, -.575, -1.994, .575)) for i in (16, 28, 55, 56, 6, 7, 0)]}
CUT = dict(rear=.288)                                    # behind, one cell runs from the back door into the wheels
PAIRS = []
# the same cell in two views
CELLS = [('GF', 'side', 'top', 'Y'), ('GR', 'side', 'top', 'Y'), ('GX', 'side', 'top', 'Y'), ('GQ', 'side', 'top', 'Y'), ('lamps', 'side', 'front', 'NY', dict(edge=0)), ('wind', 'front', 'top', 'R', dict(edge=1)), ('rwin', 'rear', 'top', 'T', dict(edge=0)), ('hood', 'front', 'top', 'R', dict(edge=0))]
IGNORE = dict(top=[48], rear=[38], side=[35, 56])        # the aerial, the mud flaps
CLOSE = dict(front=.06, rear=.06)                        # the roof rails are not the body: the roof goes on under them
CLOSE_TO = .45                                          # (and the feet of the mirrors)
CROWN = .6                                               # the roof ends where it gets this steep
CREASE = [(212, .004, .030), (232, .004, .030)]          # lines along the side: how far they stand out, how wide
GAP = .034                                               # tyre to arch
CABIN = .60, -2.0, .98, 1.18                              # above the wings only the cabin says how wide the car is: from x to x, blending in from z to z
LIP = .001, .045                                         # the arches' edge stands out less: the plastic round it is the widest
WRAP = .75                                               # how far round the corners from the ends the bumpers are what is widest
CORNER = .024                                            # the corners of the ends built this much fuller: the round between the end and the side takes it off
HOLD = 1.08                                              # above this no part of the side is wider than the view from the front says
BODY = dict(side=[(35, .392)])                           # the mud flap covers a strip of the body: it goes on behind it, down to this height

CABIN_UP = .035, 1.12, 1.50                               # and where all of the cabin is narrower, let out by up to this
# the back, after photographs: an upright door over a step in the bumper, level lines, the corners drawn in tightly
TAIL = [(-2.464, .650), (-2.486, .76), (-2.492, .88), (-2.490, 1.08), (-2.470, 1.285)]
PLAN = dict(z=.650, draw=.35, at=[(0, 0), (.30, .010), (.50, .026), (.655, .055), (.74, .108), (.80, .178), (.84, .25), (.90, .40)])
CALM = [(1.25, 1.0, 9, 1.5), (-1.55, -1.95, 4, 6)]            # hull.fit: the side behind the wheels without waves
TAIL_FALL = 1.36, 1.74

NOSE = .35; NOSE_FREE = .28   # hull.smooth_nose, hull.flank
def _bk():
    import numpy as np; q = [(0, .28), (1.05, .28), (1.05, .817), (.836, .817), (.836, .690), (.818, .672), (.680, .672), (.655, .695), (0, .695)]; return [np.array(q + [(-y, z) for y, z in q[::-1] if y])]
def _bs(L):
    import numpy as np; q = max(L, key=lambda z: np.ptp(z, 0).prod())
    from shapely.geometry import Polygon, box; from shapely.ops import unary_union
    p = Polygon(q).buffer(0); t = Polygon([(-2.62, .55), (-1.95, .55), (-1.94, .70), (-1.90, .817), (-2.215, .817), (-2.232, .800), (-2.232, .690), (-2.250, .672), (-2.62, .672)]); g = unary_union([p.intersection(box(-3, 0, 0, .60)), t]).buffer(.001).buffer(-.001); return [np.array((max(g.geoms, key=lambda z: z.area) if g.geom_type != 'Polygon' else g).exterior.coords)[:-1]]
REDRAW = {('rear', 'rbump'): lambda qs: _bk(), ('side', 'rbump'): _bs}

# the front's openings, redrawn after photographs (what fills them: face.py)
def _round(p, r):
    import numpy as np; from shapely.geometry import Polygon
    a = Polygon(p).buffer(-r).buffer(2 * r).buffer(-r); return np.array(a.exterior.coords)[:-1]
def _both(p, r): a = _round(p, r); return [a, (a * [-1, 1])[::-1]]
REDRAW |= {('front', 'mouth'): lambda qs: [_round([(-.395, .392), (.395, .392), (.395, .572), (-.395, .572)], .008)]}

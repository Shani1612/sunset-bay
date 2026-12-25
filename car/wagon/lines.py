"""Which line and which cell of the sheet is what (numbers: python car/sheet.py wagon --look / --faces VIEW OUT.png)."""
SIZE = 4.650, 1.790, 1.460, 2.700                       # length, width, height, wheelbase
VIEW = dict(side='side', top='top', rear='a', front='b')
FACES = dict(
    side=dict(not_body=[60, 43, 45, 72], FD=[0, 12, 59, 104, 109, 4, 27, 34, 42, 41, 106, 110, 43, 45, 72, 103], RD=[2, 21, 58, 105, 108, 7, 22, 29, 75, 74, 37, 35, 44], GF=[4], GR=[7], GX=[22], GQ=[10], dlo_f=[4, 27, 34, 42, 41, 106, 110, 43, 45, 103], dlo_r=[7, 22, 29, 75, 74, 37, 44], dlo_q=[33, 10], sail=[57, 73],
              head=[20, 94], lamps=[20, 94], taillamps=[19, 71], hood=[11], fbump=[6, 40, 53, 28, 107], rbump=[5, 14, 38, 96], tail=[19, 71], rwin=[30, 32], spoiler=[36], mirror=[43, 45, 72], handle_f=[59], handle_r=[58], wind=[23], arch_f=[8, 16], arch_r=[9, 18]),
    top=dict(not_body=[30, 31, 48], roof=[0, 25, 26], wind=[2, 3], hood=[1], gate=[8, 16, 40, 41], spoiler=[7], rwin=[6], GF=[9], GR=[14], GX=[33], GQ=[23], dlo_f=[9, 37, 45, 46, 52, 64, 67], dlo_r=[14, 43, 60, 33, 57, 49], sail=[59, 62], mirror=[31], tail=[39, 40]),
    front=dict(not_body=[19, 20, 21, 22, 26, 27, 8, 9, 24, 25], wind=[0, 5], wind_clear=[0], hood=[1], head=[14, 15, 30, 31], lamps=[14, 15, 30, 31], strip=[13, 10, 23], nothood=[10, 13, 23], mouth=[2], vent=[17, 18], fog=[28, 29], lip=[7, 16], fbump=[3, 4, 2, 13, 23, 7, 16, 17, 18, 28, 29], mirror=[20, 21, 27]),
    rear=dict(not_body=[31, 17, 18, 24, 25, 32, 33, 8, 9, 27, 28], rwin=[2, 4, 23], rwin_clear=[2, 4], gate=[0, 2, 4, 23, 15, 16, 11, 26], tail=[13, 14, 15, 16], taillamps=[13, 14], spoiler=[12], hlamp=[23], rbump=[1, 5, 3, 19, 20, 29, 30], plate=[11], reflector=[29, 30], valance=[3, 5, 19, 20], mirror=[17, 32]))
PAIRS = []
# the same cell in two views
CELLS = [('GF', 'side', 'top', 'Y'), ('GR', 'side', 'top', 'Y'), ('GX', 'side', 'top', 'Y'), ('GQ', 'side', 'top', 'Y'), ('dlo_f', 'side', 'top', 'Y'), ('dlo_r', 'side', 'top', 'Y'), ('lamps', 'side', 'front', 'NY', dict(edge=0)), ('taillamps', 'side', 'rear', 'TY', dict(edge=1)), ('wind', 'front', 'top', 'R', dict(edge=1)), ('rwin', 'rear', 'top', 'T', dict(edge=0)), ('hood', 'front', 'top', 'R', dict(edge=0))]
IGNORE = dict(side=[60], top=[48], rear=[31])            # the aerial
CLOSE = dict(front=.06, rear=.06)                        # the roof rails are not the body: the roof goes on under them
CREASE = [(33, .007, .035), (35, -.006, .030)]           # lines along the side: how far they stand out, how wide
GAP = .020                                               # tyre to arch
CROWN = .6                                               # the roof ends where it gets this steep
WRAP = .55                                               # how far round the corners from the ends the bumpers are what is widest

# the front's openings, redrawn after photographs (what fills them: face.py)
def _round(p, r):
    import numpy as np; from shapely.geometry import Polygon
    a = Polygon(p).buffer(-r).buffer(2 * r).buffer(-r); return np.array(a.exterior.coords)[:-1]
def _both(p, r): a = _round(p, r); return [a, (a * [-1, 1])[::-1]]
def _band(qs):
    """A slim band from lamp to lamp: as high as the lamps' inner ends where it meets them, slimmer in the middle; the rest of the drawn cell is the bumper's paint."""
    import numpy as np; from shapely.geometry import Polygon
    y = np.linspace(-.302, .302, 121); k = (np.abs(y) / .29) ** 2; p = Polygon(np.vstack([np.column_stack([y, 0.6135 + 0.0050 * k]), np.column_stack([y, 0.6450 + 0.0250 * k])[::-1]])); out = []
    for q in qs: g = Polygon(q).buffer(0).intersection(p); out += [np.array(k.exterior.coords)[:-1] for k in (g.geoms if hasattr(g, 'geoms') else [g]) if k.area > 1e-4]
    return out
def _mouth(qs):
    """Without the dip at the top of the mouth, where the drawing has an emblem."""
    import numpy as np; from shapely.geometry import Polygon, box; from shapely.ops import unary_union
    p = unary_union([Polygon(q).buffer(0) for q in qs]); top = p.bounds[3] - .0005; return [np.array(unary_union([p, box(-.17, .45, .17, top)]).exterior.coords)[:-1]]
REDRAW = {('front', 'strip'): _band, ('front', 'mouth'): _mouth}

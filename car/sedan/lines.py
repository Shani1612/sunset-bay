"""Which line and which cell of the sheet is what (numbers: python car/sheet.py sedan --look / --faces VIEW OUT.png)."""
SIZE = 4.640, 1.780, 1.440, 2.700                       # length, width, height, wheelbase
VIEW = dict(side='side', top='top', rear='a', front='b')
FACES = dict(
    side=dict(not_body=[63, 38, 39, 61], FD=[1, 13, 41, 67, 73, 4, 24, 27, 33, 35, 66, 76, 38, 39, 61], RD=[2, 19, 42, 68, 74, 5, 16, 62, 23, 30, 32, 64], GF=[4], GR=[5], GX=[16], GQ=[37], dlo_f=[4, 24, 27, 33, 35, 66, 76, 38, 39], dlo_r=[5, 16, 62, 23, 30, 32, 64], dlo_q=[51, 37], sail=[40, 52, 75],
              head=[18, 69], lamps=[18, 69], taillamps=[20, 36], hood=[9], fbump=[8, 12, 34, 21], rbump=[3, 26, 31], tail=[20, 36], rwin=[25, 29], lid=[28, 36, 31], mirror=[38, 39, 61], handle_f=[41], handle_r=[42], wind=[22], arch_f=[6, 15], arch_r=[7, 14]),
    top=dict(not_body=[33, 34, 47], roof=[0, 29, 30], ditch=[29, 30], wind=[2, 7], cowl=[10], hood=[1], gate=[4, 19, 22], rwin=[3, 8], GF=[11], GR=[18], GX=[32], GQ=[53], dlo_f=[11, 39, 35, 37, 66, 49, 67], dlo_r=[18, 44, 61, 32, 46, 42, 70], sail=[57, 60], mirror=[34], tail=[50, 64]),
    front=dict(not_body=[15, 16, 19, 20, 7, 8, 26], wind=[1, 4], wind_clear=[1], hood=[2], head=[9, 10, 22, 23], lamps=[9, 10, 22, 23], strip=[12, 11, 21], nothood=[11, 12, 21], mouth=[3, 6], fbump=[0, 3, 6, 12, 21], mirror=[16, 20]),
    rear=dict(not_body=[25, 16, 17, 18, 19, 23, 24, 11, 12, 6], rwin=[2, 5], rwin_clear=[5], gate=[9, 4, 20, 8, 3, 7, 13], tail=[14, 15, 8], taillamps=[14, 15], rbump=[0, 1, 21, 22], plate=[13], reflector=[21, 22], valance=[1], mirror=[17, 23]))
# the same line in two views: (view, line, view, line, what it lies on)
PAIRS = [('side', 162, 'top', 162, 'R', dict(within=((-1, 0, .8), (1.2, 1, 1.5)))), ('side', 57, 'front', 36, 'NY'), ('side', 55, 'front', 34, 'NY', dict(edge=0))][:0]
# the same cell in two views
CELLS = [('GF', 'side', 'top', 'Y'), ('GR', 'side', 'top', 'Y'), ('GX', 'side', 'top', 'Y'), ('GQ', 'side', 'top', 'Y'), ('dlo_f', 'side', 'top', 'Y'), ('dlo_r', 'side', 'top', 'Y'), ('lamps', 'side', 'front', 'NY', dict(edge=0)), ('taillamps', 'side', 'rear', 'TY', dict(edge=1)), ('wind', 'front', 'top', 'R', dict(edge=1)), ('rwin', 'rear', 'top', 'T', dict(edge=0))]
IGNORE = dict(side=[63], top=[47], rear=[25])            # the aerial
CREASE = [(58, .007, .035), (49, -.006, .030)]           # lines along the side: how far they stand out, how wide
GAP = .032                                              # tyre to arch
CLOSE = dict(rear=.05)                                  # the aerial's foot on the roof
WRAP = .55                                               # how far round the corners from the ends the bumpers are what is widest

# the front's openings, redrawn after photographs (what fills them: face.py)
def _round(p, r):
    import numpy as np; from shapely.geometry import Polygon
    a = Polygon(p).buffer(-r).buffer(2 * r).buffer(-r); return np.array(a.exterior.coords)[:-1]
def _both(p, r): a = _round(p, r); return [a, (a * [-1, 1])[::-1]]
def _band(qs):
    """A slim band from lamp to lamp: as high as the lamps' inner ends where it meets them, slimmer in the middle; the rest of the drawn cell is the bumper's paint."""
    import numpy as np; from shapely.geometry import Polygon
    y = np.linspace(-.302, .302, 121); k = (np.abs(y) / .29) ** 2; p = Polygon(np.vstack([np.column_stack([y, 0.6165 + 0.0040 * k]), np.column_stack([y, 0.6400 + 0.0260 * k])[::-1]])); out = []
    for q in qs: g = Polygon(q).buffer(0).intersection(p); out += [np.array(k.exterior.coords)[:-1] for k in (g.geoms if hasattr(g, 'geoms') else [g]) if k.area > 1e-4]
    return out
REDRAW = {('front', 'strip'): _band, ('front', 'mouth'): lambda qs: [_round([(-.372, .578), (.372, .578), (.420, .548), (.560, .345), (.572, .290), (.545, .252), (-.545, .252), (-.572, .290), (-.560, .345), (-.420, .548)], .012)],
          ('front', 'fog'): lambda qs: _both([(.602, .530), (.798, .520), (.822, .496), (.833, .330), (.806, .290), (.610, .266), (.612, .277), (.690, .312), (.712, .372), (.772, .388), (.796, .416), (.792, .472), (.772, .498), (.602, .512)], .003)}

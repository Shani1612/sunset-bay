"""Which line and which cell of the sheet is what (numbers: python car/sheet.py city --look / --faces VIEW OUT.png)."""
SIZE = 3.595, 1.595, 1.485, 2.400                       # length, width, height, wheelbase
VIEW = dict(side='side', top='top', rear='a', front='b')
FACES = dict(
    side=dict(not_body=[71, 93, 38], FD=[1, 7, 17, 24, 3, 18, 29, 32, 39, 98, 96, 36, 68], RD=[0, 15, 25, 6, 19, 22, 63, 37, 95, 69], GF=[3], GR=[6], GX=[22], dlo_f=[3, 18, 24, 29, 32, 39, 98], dlo_r=[6, 19, 22, 25, 63], sail=[33],
              head=[16], lamps=[16], taillamps=[14], hood=[21, 70], fbump=[8, 62, 31, 64, 38], rbump=[11, 94, 67], tail=[14], rwin=[26, 30], spoiler=[27], mirror=[32, 39], handle_f=[36], handle_r=[37], wind=[23], arch_f=[9, 12], arch_r=[10, 13]),
    top=dict(not_body=[28, 29], roof=[0, 8, 10, 26, 27], sun=[8, 10], wind=[1, 5], cowl=[12], hood=[2, 20, 41], spoiler=[6], rwin=[7], GF=[13], GR=[18], GX=[42], dlo_f=[13, 30, 40, 44, 56], dlo_r=[18, 42, 54, 32, 37], sail=[47], mirror=[29], tail=[35]),
    front=dict(not_body=[18, 19, 27, 26, 40, 13, 14, 6], wind=[1, 4], wind_clear=[1], hood=[3, 7, 11, 12], head=[9], lamps=[9, 10, 15, 16], strip=[15, 16], nothood=[15, 16, 9, 10, 0], mouth=[2, 8, 23, 30, 22, 31], vent=[29, 34], lip=[6], fbump=[0, 2, 8, 22, 23, 30, 31, 28, 29, 34, 35, 6], mirror=[19, 26]),
    rear=dict(not_body=[15, 16, 26, 27, 30, 9, 10], rwin=[2, 5], rwin_clear=[5], gate=[1, 24, 2, 5], tail=[3], bar=[3], taillamps=[3], spoiler=[13, 11, 25], hlamp=[25], rbump=[0, 8, 20, 21, 12, 14, 6, 19, 4], plate=[8], reflector=[21], valance=[6, 12, 14, 19, 4], handle=[24], mirror=[15, 16]))
# the same line in two views: (view, line, view, line, what it lies on)
CLIP = {('rear', 'tail'): (.600, .5, .9, 1.2), ('rear', 'bar'): (0, .5, .5985, 1.2)}
PAIRS = [('side', 220, 'top', 168, 'RY'), ('side', 224, 'top', 164, 'R', dict(within=((0, 0, .8), (1.50, 1, 1.2)), out=.05)), ('side', 63, 'front', 37, 'NY'), ('side', 68, 'rear', 33, 'TY')]
# the same cell in two views
CELLS = [('GF', 'side', 'top', 'Y'), ('GR', 'side', 'top', 'Y'), ('GX', 'side', 'top', 'Y'), ('dlo_f', 'side', 'top', 'Y'), ('dlo_r', 'side', 'top', 'Y'), ('sail', 'side', 'top', 'Y'), ('lamps', 'side', 'front', 'NY', dict(edge=0)), ('taillamps', 'side', 'rear', 'TY', dict(edge=1)), ('wind', 'front', 'top', 'R', dict(edge=1)), ('rwin', 'rear', 'top', 'T', dict(edge=0))]
IGNORE = dict(side=[71, 93, 38])                         # the aerial, the soft flap under the nose
CREASE = [(71, .007, .030), (72, .005, .040), (73, -.008, .030)]           # lines along the side: how far they stand out, how wide

NOSE = .18            # how much of the nose's grooves is filled (hull.smooth_nose)

# the front's openings, redrawn after photographs (what fills them: face.py)
def _round(p, r):
    import numpy as np; from shapely.geometry import Polygon
    a = Polygon(p).buffer(-r).buffer(2 * r).buffer(-r); return np.array(a.exterior.coords)[:-1]
def _both(p, r): a = _round(p, r); return [a, (a * [-1, 1])[::-1]]
REDRAW = {('front', 'fog'): lambda qs: _both([(.672, .466), (.722, .488), (.731, .478), (.731, .290), (.722, .280), (.590, .274), (.600, .292), (.660, .300), (.670, .312)], .003), ('front', 'vent'): lambda qs: []}
import numpy as np
_aerial = lambda qs: [q[(np.abs(q[:, 1]) > .04) | (q[:, 0] < -1.34) | (q[:, 0] > -1.0)] for q in qs]      # (the aerial is drawn over the roof: its outline was cut out of the sheet)
REDRAW |= {('top', 'roof'): _aerial, ('top', 'spoiler'): _aerial}

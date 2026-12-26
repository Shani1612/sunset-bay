"""Which line and which cell of the sheet is what (numbers: python car/sheet.py coupe --look / --faces VIEW OUT.png)."""
SIZE = 4.537, 1.838, 1.390, 2.741                       # length, width, height, wheelbase
VIEW = dict(side='side', top='top', rear='b', front='a')
_G = [11, 12, 49] + list(range(29, 47))
FACES = dict(
    side=dict(not_body=[27, 41, 42], FD=[1, 15, 3, 19, 26, 70, 83, 97, 98, 27, 41, 44, 55], GF=[3], GQ=[6], dlo_f=[3, 19, 26, 70, 83, 97, 98, 27, 41], dlo_q=[6, 22, 40, 43],
              head=[17], lamps=[17], taillamps=[16], hood=[7], fbump=[5, 21, 39, 56, 69], rbump=[4, 13, 57], tail=[16], rwin=[20], mirror=[27, 41], handle_f=[44, 55], wind=[18], arch_f=[8, 12], arch_r=[9, 14]),
    top=dict(not_body=[31, 32, 48, 49, 41], roof=[1, 23, 24], ditch=[23, 24], wind=[2, 7], hood=[0], gate=[3, 14, 47], rwin=[4, 8], GF=[10], GQ=[17], mirror=[32, 49], tail=[35, 36]),
    front=dict(not_body=[19, 20, 25, 26, 53, 54, 7, 8], wind=[1, 5], wind_clear=[1], hood=[2], head=[9, 10], lamps=[9, 10], nothood=[0, 9, 10], ugrille=_G, mouth=[3], vent=[13, 14, 17, 18, 23, 24, 47, 48], lip=[6],
               fbump=[0, 3, 6, 13, 14, 17, 18, 23, 24, 47, 48, 50] + _G, mirror=[20, 25, 54]),
    rear=dict(not_body=[15, 16, 17, 18, 8, 9, 7], rwin=[3, 6], rwin_clear=[3], gate=[1, 12, 13, 21], tail=[10, 11], taillamps=[10, 11], rbump=[0, 2, 4, 14, 22, 23, 24, 25, 27, 28], plate=[13], reflector=[22, 23], valance=[2, 4, 14], mirror=[16, 18]))
PART = {('front', 'ugrille'): [(0, (-.125, .513, .125, .698))]}      # the sheet's two grilles belong to one maker: here a single wide one
PAIRS = []
# the same cell in two views
CELLS = [('GF', 'side', 'top', 'Y'), ('GQ', 'side', 'top', 'Y'), ('lamps', 'side', 'front', 'NY', dict(edge=0)), ('taillamps', 'side', 'rear', 'TY', dict(edge=1)), ('wind', 'front', 'top', 'R', dict(edge=1)), ('rwin', 'rear', 'top', 'T', dict(edge=0)), ('hood', 'front', 'top', 'R', dict(edge=0))]
IGNORE = dict(side=[42], top=[41], rear=[26])            # the aerial
CREASE = [(75, .008, .030), (80, -.006, .030)]           # lines along the side: how far they stand out, how wide
GAP = .026                                               # tyre to arch
WRAP = .55                                               # how far round the corners from the ends the bumpers are what is widest
CROWN = .22                                              # the roof ends where it gets this steep
EDGE = .035                                              # a softer turn from the roof into the sides
CORNER = .026                                            # the corners of the ends built this much fuller
CABIN = .45, -2.0, .78, .88                              # above the wings only the cabin and the hind quarters say how wide the car is
HOLD = .93                                               # above this no side is wider than the front view says
HOLD_UP = .014, 1.04, 1.12                                           # and where all of the cabin is narrower, let out by up to this
WIDTH = (.954, .776), (.984, .762), (1.053, .728)         # (z, y) read off the views from the ends where the mirrors hide the body's edge

NOSE = .30            # how much of the nose's grooves is filled (hull.smooth_nose)

# the front's openings, redrawn after photographs (what fills them: face.py)
def _round(p, r):
    import numpy as np; from shapely.geometry import Polygon
    a = Polygon(p).buffer(-r).buffer(2 * r).buffer(-r); return np.array(a.exterior.coords)[:-1]
def _both(p, r): a = _round(p, r); return [a, (a * [-1, 1])[::-1]]
REDRAW = {('front', 'ugrille'): lambda qs: [_round([(-.330, .560), (.330, .560), (.420, .588), (.468, .640), (.452, .662), (.300, .672), (-.300, .672), (-.452, .662), (-.468, .640), (-.420, .588)], .014)],      # one wide slim mouth
          ('front', 'mouth'): lambda qs: [_round([(-.362, .402), (.362, .402), (.396, .386), (.452, .262), (.430, .232), (-.430, .232), (-.452, .262), (-.396, .386)], .010)],
          ('front', 'vent'): lambda qs: [], ('front', 'fog'): lambda qs: _both([(.535, .222), (.560, .270), (.752, .500), (.782, .506), (.815, .470), (.822, .305), (.790, .262)], .010)}

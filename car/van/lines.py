"""Which line and which cell of the sheet is what (numbers: python car/sheet.py van --look / --faces VIEW OUT.png)."""
SIZE = 5.140, 1.928, 1.910, 3.200                       # length, width, height, wheelbase
VIEW = dict(side='side', top='top', rear='a', front='b')
X_B = .077                                              # where the front door ends: the sheet shows it only from above
FACES = dict(
    side=dict(not_body=[29, 30], FD=[8, 18, 29, 30, 31, 36], RD=[1, 22, 32, 35], GF=[8], dlo_f=[8, 18, 29, 30], sail=[23],
              head=[21], lamps=[21], taillamps=[27, 34], hood=[14], fbump=[9, 26, 33, 37, 38], rbump=[], tail=[27, 34], mirror=[29, 30], handle_f=[31, 36], handle_r=[32, 35], wind=[25], arch_f=[10, 13, 17, 19], arch_r=[11, 12, 15, 20]),
    top=dict(not_body=[30, 31], roof=[0], wind=[2, 3], hood=[1], GF=[20], dlo_f=[20, 34, 38], sail=[42], mirror=[31], tail=[32, 44]),
    front=dict(not_body=[13, 14, 9, 10], wind=[0, 5], wind_clear=[0], hood=[2], head=[7, 8], lamps=[7, 8], nothood=[6, 11, 12, 15, 16, 19], ugrille=[6, 11, 12, 15, 16, 19], mouth=[3, 20, 21], fog=[20, 21], fbump=[1, 3, 6, 11, 12, 15, 16, 19, 20, 21], mirror=[13]),
    rear=dict(not_body=[11, 12, 5, 6, 4], rwin=[1], rwin_clear=[1], gate=[0, 1, 3, 13, 14, 19, 20], hlamp=[13], tail=[9, 10, 17, 18], taillamps=[9, 10], rbump=[2, 25, 26], plate=[3], mirror=[11]))
_D = [(0, 0), (0, 2)]                                    # both doors are one cell on the sheet: divided at X_B
PART = {('side', 'FD'): [(i, (X_B, 0, 2.0, 2.0)) for _, i in _D], ('side', 'RD'): [(i, (-2.0, 0, X_B, 2.0)) for _, i in _D],
        ('rear', 'gate'): [(i, (-.7245, .5, .7245, 1.7)) for i in (22, 23)] + [(i, (-.7465, .5, .7465, 1.0)) for i in (21, 24)], ('rear', 'rbump'): [(21, (-.9, .5, -.7465, 1.0)), (24, (.7465, .5, .9, 1.0))]}
PART[('side', 'rbump')] = [(7, (-2.7, 0, -1.2, .80))]
PAIRS = []
# the same cell in two views
CELLS = [('GF', 'side', 'top', 'Y'), ('lamps', 'side', 'front', 'NY', dict(edge=0)), ('taillamps', 'side', 'rear', 'TY', dict(edge=1)), ('wind', 'front', 'top', 'R', dict(edge=1)), ('hood', 'front', 'top', 'R', dict(edge=0))]
IGNORE = dict()
CROWN = .6                                               # the roof ends where it gets this steep
CABIN = 1.10, -2.4, 1.02, 1.22                           # above the wings only the cabin says how wide the car is: from x to x, blending in from z to z
CREASE = [(27, .010, .030), (31, .006, .030)]            # lines along the side: how far they stand out, how wide
GAP = .029                                               # tyre to arch
HULL = dict(zn=(.92, .35), xn=(1.70, 2.35))              # the nose is only what is below the bonnet's front edge
STIFF = 9                                                # a stiffer sheet: no dents by the lamps
TOP = .012                                               # the outline from the front holds this near the roof (a box has no round shoulder)
CORNER = .008                                            # the corners of the ends built this much fuller
WRAP = .75

# the front's openings, redrawn after photographs (what fills them: face.py)
def _round(p, r):
    import numpy as np; from shapely.geometry import Polygon
    a = Polygon(p).buffer(-r).buffer(2 * r).buffer(-r); return np.array(a.exterior.coords)[:-1]
def _both(p, r): a = _round(p, r); return [a, (a * [-1, 1])[::-1]]
REDRAW = {('front', 'mouth'): lambda qs: [_round([(-.42, .462), (.42, .462), (.53, .436), (.605, .398), (.590, .348), (.45, .330), (-.45, .330), (-.590, .348), (-.605, .398), (-.53, .436)], .010)]}

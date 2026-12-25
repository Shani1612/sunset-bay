"""Which line and which cell of the sheet is what (numbers: python car/sheet.py cross --look / --faces VIEW OUT.png)."""
SIZE = 4.370, 1.800, 1.595, 2.630                       # length, width, height without the rails, wheelbase
VIEW = dict(side='side', top='top', rear='b', front='a')
FACES = dict(
    side=dict(not_body=[94, 32, 130, 48, 50, 46], FD=[0, 20, 53, 71, 107, 5, 26, 45, 66, 50, 46], RD=[2, 18, 54, 70, 108, 4, 25, 40, 49, 29], GF=[5], GR=[4], GX=[49], GQ=[19], dlo_f=[5, 26, 45, 66, 50, 46], dlo_r=[4, 25, 40, 49], dlo_q=[39, 19], clad=[1, 15, 16, 24, 10],
              head=[28, 36], lamps=[28, 36], taillamps=[21], hood=[17, 52], fbump=[12, 24, 44, 51, 69, 47], rbump=[11, 10, 33, 67], tail=[21], rwin=[38, 43], spoiler=[37], mirror=[50, 46], handle_f=[53], handle_r=[54], wind=[30], arch_f=[7, 14], arch_r=[8, 13]),
    top=dict(not_body=[43, 44, 60], roof=[0, 6, 9, 25, 26, 27, 28, 29, 30, 65, 66, 73, 74], sun=[6], wind=[2, 3], hood=[1, 12], gate=[19, 24, 33, 71, 72], spoiler=[4], rwin=[5], GF=[20], GR=[15], GX=[69], GQ=[39], dlo_f=[20, 45, 55, 64], dlo_r=[15, 41, 49, 69], mirror=[44], tail=[51]),
    front=dict(not_body=[23, 24, 27, 28, 8, 9, 35, 36], wind=[0, 4], wind_clear=[0], hood=[2, 11], head=[15, 16, 19, 20], lamps=[15, 16, 19, 20], strip=[13, 17], nothood=[13, 3, 15, 16], ugrille=[3, 25, 26], mouth=[6, 7], fog=[31, 32, 33, 34], lip=[5, 12, 14], fbump=[1, 5, 6, 7, 12, 14, 3, 17, 13, 25, 26, 31, 32, 33, 34], mirror=[24, 28]),
    rear=dict(not_body=[36, 37, 38, 19, 20, 28, 29, 39, 40, 7, 8], rwin=[1, 5, 27], rwin_clear=[1, 5], gate=[0, 6, 14, 15, 1, 5, 27], bar=[6], tail=[16, 17], taillamps=[16, 17], spoiler=[13], hlamp=[27], rbump=[10, 11, 4, 3, 2, 12, 18, 21, 22, 25, 26], plate=[14], reflector=[25, 26], valance=[4, 3, 2, 12, 18, 21, 22], mirror=[19, 39]))
PART = {('side', 'FD'): [(1, (-.2146, .325, 2, .75))], ('side', 'RD'): [(1, (-3, .325, -.2146, .86))]}            # the doors go down over the cladding; the drawing doesn't show where they end
PAIRS = []
# the same cell in two views
CELLS = [('GF', 'side', 'top', 'Y'), ('GR', 'side', 'top', 'Y'), ('GX', 'side', 'top', 'Y'), ('GQ', 'side', 'top', 'Y'), ('dlo_f', 'side', 'top', 'Y'), ('dlo_r', 'side', 'top', 'Y'), ('lamps', 'side', 'front', 'NY', dict(edge=0)), ('taillamps', 'side', 'rear', 'TY', dict(edge=1)), ('wind', 'front', 'top', 'R', dict(edge=1)), ('rwin', 'rear', 'top', 'T', dict(edge=0)), ('hood', 'front', 'top', 'R', dict(edge=0))]
IGNORE = dict(side=[94, 32], top=[60], rear=[38])        # the aerial
CLOSE = dict(side=.10, front=.05, rear=.05)              # the roof rails are not the body: the roof goes on under them
CROWN = .6                                               # the roof ends where it gets this steep
CREASE = [(61, .004, .035), (55, .004, .030), (60, .004, .030)]           # lines along the side: how far they stand out, how wide
GAP = .036                                               # tyre to arch
WRAP = .9                                               # how far round the corners from the ends the bumpers are what is widest
CORNER = .024                                            # the corners of the ends built this much fuller: the round between the end and the side takes it off
LIP = .001, .045                                         # the arches' edge stands out less: the plastic round it is the widest

# the front's openings, redrawn after photographs (what fills them: face.py)
def _round(p, r):
    import numpy as np; from shapely.geometry import Polygon
    a = Polygon(p).buffer(-r).buffer(2 * r).buffer(-r); return np.array(a.exterior.coords)[:-1]
def _both(p, r): a = _round(p, r); return [a, (a * [-1, 1])[::-1]]
REDRAW = {('front', 'mouth'): lambda qs: [_round([(-.505, .486), (.505, .486), (.535, .464), (.594, .322), (.560, .302), (-.560, .302), (-.594, .322), (-.535, .464)], .008)]}

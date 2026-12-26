"""Which line and which cell of the sheet is what (numbers: python car/sheet.py pickup --look / --faces VIEW OUT.png)."""
SIZE = 5.330, 1.855, 1.815, 3.090                       # length, width, height, wheelbase
VIEW = dict(side='side', top='top', rear='b', front='a')
FACES = dict(
    side=dict(not_body=[37, 32, 72, 74, 25, 35, 53, 73, 12, 14, 71, 30], FD=[1, 34, 77, 79, 7, 18, 28, 29, 75, 37, 32], RD=[2, 33, 76, 78, 9, 19, 22, 23, 56], GF=[7], GR=[9], GX=[23], dlo_f=[7, 18, 28, 29, 75, 37, 32], dlo_r=[9, 19, 22, 23, 56], bedside=[0, 16],
              head=[15, 31], lamps=[15, 31], taillamps=[16], hood=[13], fbump=[8, 26, 55, 36, 40, 54, 38], rbump=[39, 17], tail=[16], mirror=[37, 32], handle_f=[34], handle_r=[33], wind=[27], arch_f=[6, 11], arch_r=[5, 10]),
    top=dict(not_body=[33, 34], roof=[1], wind=[3, 4], cowl=[5], hood=[2], gate=[20, 29, 49], bedtop=[0, 6, 7], GF=[19], GR=[25], GX=[45], mirror=[33]),
    front=dict(not_body=[22, 23, 24, 25, 38, 39, 7, 8, 30, 31, 20, 21, 10], wind=[0, 6], wind_clear=[0], hood=[2], head=[12, 13], lamps=[12, 13], strip=[4], nothood=[1, 4, 12, 13], ugrille=[9, 11, 16, 17, 18, 19], mouth=[3], fog=[26, 27, 28, 29, 34, 35, 36, 37], fbump=[1, 3, 4, 9, 11, 16, 17, 18, 19, 26, 27, 28, 29, 34, 35, 36, 37], mirror=[24, 23, 39]),
    rear=dict(not_body=[17, 18, 21, 22, 28, 29, 7, 8, 11, 12, 10, 14, 15, 16], rwin=[1, 4], rwin_clear=[1], gate=[19, 20, 23, 24, 25], handle=[19, 23, 24, 25], tail=[], rbump=[2, 5, 6, 13], plate=[13], mirror=[17, 22, 29]))
# seen from behind the sheet has no line between the tailgate, the lamps and the sides: the lamps' height is the side view's
PART = {('rear', 'gate'): [(0, (-.700, .838, .700, 1.40))], ('rear', 'tail'): [(0, (.716, .868, .940, 1.252)), (0, (-.940, .868, -.716, 1.252))], ('rear', 'rbump'): [(0, (-.29, .565, .29, .796)), (2, (-.95, .52, .95, .845)), (0, (-.72, .70, .72, .845))]}
CUT = dict(rear=.53)                                     # behind, the bumper's cell runs on down to the frame
PAIRS = []
# the same cell in two views
CELLS = [('GF', 'side', 'top', 'Y'), ('GR', 'side', 'top', 'Y'), ('GX', 'side', 'top', 'Y'), ('lamps', 'side', 'front', 'NY', dict(edge=0)), ('wind', 'front', 'top', 'R', dict(edge=1)), ('hood', 'front', 'top', 'R', dict(edge=0))]
IGNORE = dict(side=[72, 74, 25, 35, 71, 73, 53, 30])             # the mud flaps, the tail pipe, the frame behind the wheels
CROWN = .6                                               # the roof ends where it gets this steep
CABIN = .90, -2.6, .95, 1.12                             # above the wings only the cab and the bed say how wide the car is: from x to x, blending in from z to z
CREASE = [(69, .012, .030), (67, .012, .030)]            # lines along the side: how far they stand out, how wide
GAP = .036                                               # tyre to arch
WRAP = .75                                               # how far round the corners from the ends the bumpers are what is widest
CORNER = .033                                            # the corners of the ends built this much fuller: the round between the end and the side takes it off
FLAT = -1.03, -.96, -2.655, -2.70                                       # behind the cab (between these two) the top is level: the bed's sides
BEHIND = .800, .012                                     # above this z nothing is further back than the side view's outline (but for so much): the step over the bumper goes right across


NOSE_FREE = .28         # over how much of its length the nose alone says how wide it is (hull.flank)

# the front, tidied: the bonnet's edge without the sheet's two ears, a pocket for the fog lamp without its notches, a skid plate under the mouth
def _edge(qs):
    import numpy as np
    out = []
    for q in qs: q = np.array(q, float); y = np.abs(q[:, 0]); t = np.clip((y - .34) / .134, 0, 1); lim = 1.083 - .010 * t * t * (3 - 2 * t); k = (y < .474) & (q[:, 1] > 1.06); q[k, 1] = np.minimum(q[k, 1], lim[k]); out.append(q)
    return out
def _strip(qs):
    import numpy as np
    out = _edge(qs)
    for q in out: k = q[:, 1] < .70; q[k, 1] = np.maximum(q[k, 1], .672)
    return out
def _nose(qs):
    import numpy as np
    for q in qs: y = np.abs(q[:, 1]); k = (y < .472) & (q[:, 0] > 2.3); q[k, 0] = np.maximum(q[k, 0], 2.475 - .087 * (y[k] / .472) ** 4)
    return qs
def _lamp(qs):
    """The lamp without the horn at its upper outer corner: its top edge runs on level."""
    import numpy as np
    out = []
    for q in qs: q = np.array(q, float); q[:, 1] = np.minimum(q[:, 1], 1.092); out.append(q)
    return out
def _foot(qs):
    """The bumper's lower rear corner: up to the arch's own foot, no tongue behind the tyre."""
    import numpy as np
    out = []
    for q in qs: q = np.array(q, float); q[:, 1] = np.maximum(q[:, 1], np.interp(q[:, 0], [2.03, 2.25, 2.35], [.424, .392, .2])); out.append(q)
    return out
def _round(p, r):
    import numpy as np; from shapely.geometry import Polygon
    a = Polygon(p).buffer(-r).buffer(2 * r).buffer(-r); return np.array(a.exterior.coords)[:-1]
REDRAW = {**{(v, k): _lamp for v in ('front', 'side') for k in ('lamps', 'head')}, ('side', 'fbump'): _foot, ('front', 'strip'): _strip, ('front', 'nothood'): _edge, ('front', 'fbump'): _edge,
          ('front', 'fog'): lambda qs: [_round([(.640, .552), (.832, .552), (.846, .640), (.838, .770), (.806, .770), (.776, .690), (.728, .655), (.640, .648)], .012)],
          ('front', 'mouth'): lambda qs: [_round([(-.405, .492), (.405, .492), (.438, .512), (.392, .612), (-.392, .612), (-.438, .512)], .012)],
          ('top', 'hood'): _nose}

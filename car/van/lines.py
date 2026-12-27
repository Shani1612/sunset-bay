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
PRESS = [(-1.00, -.10, 1.215, 1.715, .0085, .075), (-2.31, -1.27, 1.215, 1.700, .0085, .075)]      # the blanks where the glazed one has windows: sliding door, rear side
GAP = .029                                               # tyre to arch
HULL = dict(zn=(.92, .35), xn=(1.70, 2.35))              # the nose is only what is below the bonnet's front edge
STIFF = 9                                                # a stiffer sheet: no dents by the lamps
TOP = .012                                               # the outline from the front holds this near the roof (a box has no round shoulder)
CORNER = .008                                            # the corners of the ends built this much fuller
WRAP = .75

# the back, after photographs: one big door over the bumper's step, upright lamps at the corners
TAIL = [(-2.556, .487), (-2.553, .70), (-2.549, .95)]
PLAN = dict(z=.487, draw=.5, low=[(0, 0), (.60, .005), (.75, .026), (.82, .070), (.87, .135), (.92, .26)], at=[(0, 0), (.30, .004), (.60, .014), (.745, .034), (.82, .078), (.87, .135), (.92, .23)])
TAIL_FALL = 1.55, 1.86
CALM = [(-2.0, -2.3, 4, 6)]
def _r(p, r): from shapely.geometry import Polygon; import numpy as np; q = Polygon(p).buffer(0); q = q.buffer(-r).buffer(2 * r).buffer(-r); return np.array(q.exterior.coords)[:-1]
def _to_arch(L, x0, x1, z0, z1):
    """The bumper goes on to the wheel's opening: that is built closer to the tyre than drawn."""
    from shapely.geometry import Polygon, box; from shapely.ops import unary_union; import numpy as np
    p = unary_union([Polygon(q).buffer(0) for q in L] + [box(x0, z0, x1, z1)]).buffer(.002).buffer(-.002); return [np.array(g.exterior.coords)[:-1] for g in (p.geoms if p.geom_type != 'Polygon' else [p])]
import numpy as np
def _slide(L):
    """The sliding door's hinder edge: one easy curve."""
    r = []
    for q in L:
        q = np.array(q); m = (q[:, 0] < q[:, 0].min() + .09) & (q[:, 1] > .32) & (q[:, 1] < 1.80)
        if m.sum() > 5: q[m, 0] = np.polyval(np.polyfit(q[m, 1], q[m, 0], 2), q[m, 1])
        r.append(q)
    return r
_G = [(.0, .492), *[(.680 + .063 * np.sin(k), .555 - .063 * np.cos(k)) for k in np.linspace(0, np.pi / 2, 10)], (.7455, .62), (.7450, 1.00), (.7385, 1.30), (.7250, 1.60), (.7080, 1.80), (.690, 1.862), (0, 1.866)]
_T = [(.7475, .872), (.7470, 1.150), (.800, 1.203), (.862, 1.246), (.880, 1.240), (.892, 1.0), (.8915, .872)]
REDRAW = {('rear', 'gate'): lambda qs: [_r(_G + [(-y, z) for y, z in _G[::-1]], .012)],
          ('rear', 'tail'): lambda qs: [_r(_T, .012), _r([(-y, z) for y, z in _T], .012)], ('side', 'tail'): lambda qs: [_r([(-2.560, .872), (-2.560, 1.262), (-2.385, 1.262), (-2.362, .872)], .008)],
          ('side', 'rbump'): lambda qs: [_r([(-2.64, .24), (-1.74, .24), (-1.74, .722), (-2.36, .860), (-2.64, .860)], .004)],
          ('rear', 'rbump'): lambda qs: [np.array([(-1.0, .24), (1.0, .24), (1.0, .860), (-1.0, .860)])], ('side', 'RD'): _slide, ('side', 'fbump'): lambda qs: _to_arch(qs, 1.74, 2.10, .24, .700),
          ('rear', 'plate'): lambda qs: [_r([(-.30, .73), (.30, .73), (.30, .87), (-.30, .87)], .02)], ('rear', 'handle'): lambda qs: [_r([(-.30, .905), (.30, .905), (.30, .945), (-.30, .945)], .008)]}

# the front's openings, redrawn after photographs (what fills them: face.py)
def _round(p, r):
    import numpy as np; from shapely.geometry import Polygon
    a = Polygon(p).buffer(-r).buffer(2 * r).buffer(-r); return np.array(a.exterior.coords)[:-1]
def _both(p, r): a = _round(p, r); return [a, (a * [-1, 1])[::-1]]
REDRAW |= {('front', 'mouth'): lambda qs: [_round([(-.42, .462), (.42, .462), (.53, .436), (.605, .398), (.590, .348), (.45, .330), (-.45, .330), (-.590, .348), (-.605, .398), (-.53, .436)], .010)]}

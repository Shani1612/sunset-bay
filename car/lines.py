"""The drawing's lines (blueprint_lines.json, made by blueprint_lines.py) as curves, in metres: x forward from the middle of the
wheelbase, y left, z up. Nothing about the body's shape is invented here: shape.py lays its surfaces through these."""
import os, json, numpy as np
from surf import fair
J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blueprint_lines.json')))['views']
XF, XR = 1.320, -1.320                                  # the axles: wheelbase 2.64
ARCH, AZ = .366, .322                                   # wheel arches
FLARE = .006                                            # the arches' lips stand out this much


def L(view, name):
    """A line of the drawing, as points. 'outline' is the view's silhouette."""
    return np.array(J[view]['outline'] if name == 'outline' else J[view]['lines'][name])


def fn(p, ax=0, sigma=.02, keep=None, ends=()):
    """A curve as a function: the other coordinate over coordinate ax, through the points that keep() lets in and the added ends."""
    p = p if keep is None else p[keep(p)]; q = np.vstack([p[:, [ax, 1 - ax]], np.reshape(np.array(ends, float), (-1, 2))]); q = q[np.argsort(q[:, 0], kind='stable')]; k = np.r_[True, np.diff(q[:, 0]) > 1e-4]; return fair([tuple(z) for z in q[k]], sigma)


def dense(p, step=.004):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s = np.arange(0, d[-1], step); return np.column_stack([np.interp(s, d, p[:, i]) for i in (0, 1)])


def left(p): return p[p[:, 1] >= -1e-6] * 1.
def upper(p, x):
    """The highest crossing of a closed outline at each x."""
    a, b = p[:-1], p[1:]; r = []
    for q in np.atleast_1d(x): m = ((a[:, 0] - q) * (b[:, 0] - q) <= 0) & (a[:, 0] != b[:, 0]); r.append((a[m, 1] + (b[m, 1] - a[m, 1]) * (q - a[m, 0]) / (b[m, 0] - a[m, 0])).max())
    return np.array(r)
def lower(p, x): return -upper(p * [1, -1], x)
def sw(p): return p[:, ::-1]


O = L('side', 'outline'); TOP = L('top', 'outline'); GUT = L('side', 'gutter'); WO = L('side', 'window_outer'); WT = L('top', 'window_outer')
# 1. the profile: the glasshouse (roof and windscreen in one line, run on below the bonnet), the bonnet, the nose and the tail
_x = np.r_[np.arange(-1.500, -1.32, .02), np.arange(-1.04, 1.21, .02)]; roof = fn(np.column_stack([_x, upper(O, _x)]), 0, .018)
_x = np.arange(1.262, 2.20, .02); bonnet = fn(np.column_stack([_x, upper(O, _x)]), 0, .02, None, [(1.0, .950), (.6, .945)])
nose = fn(O, 1, .009, lambda p: (p[:, 0] > 2.14) & (p[:, 1] > .24) & (p[:, 1] < .655), [(.17, 2.225), (.19, 2.240), (.215, 2.240), (.236, 2.212), (.70, 2.206), (.80, 2.180)])
tail = fn(O, 1, .008, lambda p: (p[:, 0] < -1.93) & (p[:, 1] > .31) & (p[:, 1] < 1.004), [(.20, -2.090), (.30, -2.092)])
glass = fn(L('side', 'tailgate_glass'), 1, .02)                    # the tailgate's window: x over z
EDGE = -1.538                                           # the spoiler's edge
under = fn(np.array([(2.3, .182), (2.0, .180), (1.70, .177), (.94, .184), (-.94, .191), (-1.45, .215), (-1.68, .243), (-1.85, .259), (-1.965, .279), (-2.09, .302), (-2.2, .32)]), 0, .02)
# 2. from above: the body's half width, the nose's and the tail's curves, the bonnet's edge, the lamps', the window's, the spoiler's
_t = left(TOP); _m = (_t[:, 0] > .75) | (_t[:, 0] < .48); _t = _t[_m]; plan = fn(_t, 0, .03, lambda p: (p[:, 1] > .87) & (p[:, 0] < 1.55) & (p[:, 0] > -1.55), [(1.75, .893), (-1.8, .893), (-2.3, .893), (2.4, .893)])
front_plan = fn(left(TOP), 1, .012, lambda p: (p[:, 0] > 1.60) & (p[:, 1] > .12), [(0, 2.234), (.93, 1.25)])
rear_plan = fn(left(TOP), 1, .012, lambda p: (p[:, 0] < -1.60), [(0, -2.127), (.93, -1.35)])
bonnet_plan = fn(left(L('top', 'bonnet')), 1, .010, lambda p: p[:, 0] > 1.52, [(0, 2.220), (.80, 1.36), (.9, 1.05)])
bonnet_side = fn(left(L('top', 'bonnet')), 0, .02, lambda p: (p[:, 1] > .30) & (p[:, 0] > 1.13), [(1.0, .655), (2.19, .215), (2.25, .10)])
lamp_plan = fn(np.array([(0, -2.030), (.10, -2.028), (.20, -2.018), (.30, -1.987), (.40, -1.935), (.50, -1.867), (.60, -1.787), (.70, -1.688), (.75, -1.612), (.78, -1.550), (.82, -1.44), (.93, -1.10)]), 0, .014)    # (the tail lamps' top edge: 'tail_lamp' from above)
window_plan = fn(np.array([(0, -1.949), (.10, -1.945), (.20, -1.929), (.30, -1.895), (.40, -1.833), (.50, -1.738), (.55, -1.671), (.60, -1.565), (.66, -1.42), (.8, -1.0)]), 0, .014)                      # ('surround' from above) ...
window_foot = fn(L('rear', 'surround'), 0, .012, lambda p: (p[:, 0] >= 0) & (p[:, 1] < 1.14) & (p[:, 0] < .602), [(.66, 1.20)])                                                                    # ... and its height, from behind
spoiler_plan = fn(np.abs(L('top', 'spoiler_edge')), 1, .012, None, [(.66, 1.24)]); spoiler_foot = fn(L('rear', 'spoiler_low'), 0, .012, lambda p: p[:, 0] >= 0, [(.66, 1.225)])
gutter_y = fn(left(L('top', 'gutter')), 0, .04, lambda p: (p[:, 0] < 1.06), [(-1.6, .484), (1.3, .760)]); gutter_z = fn(GUT, 0, .04, lambda p: (p[:, 0] < 1.06) & (p[:, 1] > .98), [])
bonnet_edge = fn(GUT[np.argmax(GUT[:, 0]):], 0, .02, lambda p: (p[:, 0] < 2.205), [(1.05, 1.005), (2.25, .650)])        # the bonnet's side edge from the side
bonnet_front = fn(L('front', 'bonnet'), 0, .012, lambda p: (p[:, 0] >= 0) & (p[:, 1] < .80), [(.80, .835), (.9, .93)])    # and from the front
# 3. the flank: the section from the front and from behind, the creases, the window band's two edges
section_f = fn(L('front', 'fog'), 1, .012, lambda p: (p[:, 0] > .845) & (p[:, 1] < .80), [(.10, .835), (.80, .885), (.827, .876), (.865, .858), (.90, .836), (.95, .805)])
section_r = fn(L('rear', 'body'), 1, .012, lambda p: (p[:, 0] > .835) & (p[:, 1] < 1.01), [(.10, .81)])
crease = fn(L('side', 'crease'), 0, .04, lambda p: p[:, 0] > -.80, [(1.6, .745), (2.2, .74)]); shoulder = fn(L('side', 'shoulder'), 0, .04, None, [(-2.2, .99)])
_u = WO[:np.argmin(np.hypot(*(WO - (.953, .966)).T)) + 1]; top_edge_z = fn(_u, 0, .03, lambda p: (p[:, 1] > 1.09) & (p[:, 0] < .80) & (p[:, 0] > -1.17)); _v = left(WT); _i = np.argmax(_v[:, 0])
top_edge_y = fn(_v[:_i], 0, .03, lambda p: (p[:, 0] > -1.17) & (p[:, 0] < .80)); low_edge_y = fn(_v[_i:], 0, .03, lambda p: (p[:, 0] < .93), [(-1.205, .719)])
low_edge_z = fn(L('side', 'belt'), 0, .03, None, [(.71, .907), (.834, .915), (.92, .924)])
"""Where the drawing is silent (the lamps' faces, how a surface turns between two lines) shape.py says so."""

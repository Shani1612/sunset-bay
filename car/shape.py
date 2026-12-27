"""The hatchback's outer surface, as one smooth function (negative inside), laid through the drawing's lines (lines.py).
Five sheets, each a height over a grid, each through the drawing's lines, and the body is what lies inside them all:
  the flanks y(x, z) | the top z(x, y): windscreen, roof, bonnet | the nose x(y, z) | the tail x(y, z): bumper, lid, window, spoiler | the underside z(x)."""
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, spline_filter
from surf import fair, smax, smin, sabs, sstep, outline, poly_sd, cast
import lines as LN
from lines import *

HANDLES = ((-.095, .833), (-.972, .871))              # the middles of the door handles (x, z), as drawn
D = .01


class Sheet:
    """A height over a regular grid, read with cubic splines; cs is the cosine that turns a height difference into a distance."""
    def __init__(s, a0, b0, V, soft): V = gaussian_filter(V, [q / D for q in soft], mode='nearest'); g = np.gradient(V, D); s.o = np.array([a0, b0]); s.V = spline_filter(V, 3); s.C = spline_filter(gaussian_filter(1 / np.sqrt(1 + g[0] ** 2 + g[1] ** 2), 2.5, mode='nearest'), 3)
    def __call__(s, a, b, cs=False): q = np.array([(a - s.o[0]) / D, (b - s.o[1]) / D]); v = map_coordinates(s.V, q, order=3, mode='nearest', prefilter=False); return (v, map_coordinates(s.C, q, order=3, mode='nearest', prefilter=False)) if cs else v


def flanks():
    """Every section x runs through: the drawn section up to the widest point, the crease, the window band's lower and upper edge."""
    X, Z_ = np.arange(-2.4, 2.5, D), np.arange(0, 1.62, D); T = plan(X); V = []; I = lambda x, a, b: np.interp(x, a, b)
    for x, t in zip(X, T):
        r = float(sstep(-1.1, -1.6, x)); d = lambda z: .894 - (float(section_f(z)) * (1 - r) + float(section_r(z)) * r); P_ = [(z, t - d(z)) for z in (0, .16, .20, .24, .30, .40, .50, .60, .66, .725)]
        zc = float(crease(x)) if x > -.75 else float(crease(-.75)) + (float(shoulder(x)) - float(crease(-.75))) * float(sstep(-.70, -1.0, x)); yc = I(x, [-1.80, -1.63, -1.50, -1.24, -1.0, -.80, -.45, .0, .6, 1.2], [.735, .757, .780, .797, .815, .831, .846, .853, .860, t - .003])      # the shoulder: under the drawn section's envelope
        zm = I(x, [-1.75, -1.60, -1.45, -1.25, -.95, -.45, .3, 1.1], [.858, .862, .865, .865, .862, .825, .785, .735]); ym = I(x, [-1.80, -1.62, -1.50, -1.36, -1.2, -.95, -.45, .3, 1.1], [.775, .786, .830, .858, .860, .858, .868, .874, t - .001]); P_ += [((zm + .725) / 2, (ym + t) / 2 + .012 * float(sstep(-.95, -1.10, x))), (zm, ym)]
        if 1.05 < x < 1.38: P_ += [(.80, t - .009), (.827, t - .018)]
        if x < 1.05: P_ += [(zc, yc)]
        if -1.17 <= x <= .93:
            zl, yl = float(low_edge_z(x)), float(low_edge_y(x)); P_.append((zl, yl)); zu, yu = (1.30, I(x, [-1.17, -.95], [.607, .614])) if x < -.95 else (float(top_edge_z(x)), float(top_edge_y(x))) if x < .72 else (zl + .1, yl - .1 * .57); s = (yl - yu) / (zu - zl); P_ += [(zu, yu), (1.62, yu - s * (1.62 - zu))]
        elif x < -1.17:                                                                   # the rear pillar, down to the black surround of the window
            zl = I(x, [-1.95, -1.84, -1.70, -1.60, -1.53, -1.466, -1.32, -1.17], [.990, 1.008, 1.046, 1.078, 1.115, 1.155, 1.120, 1.077]); yl = I(x, [-1.95, -1.84, -1.70, -1.60, -1.53, -1.466, -1.32, -1.17], [.27, .395, .530, .585, .606, .613, .677, .726]); P_ += [(zl, yl), (1.30, I(x, [-1.95, -1.60, -1.50, -1.35, -1.17], [.27, .585, .600, .601, .607])), (1.62, I(x, [-1.95, -1.60, -1.35, -1.17], [.27, .55, .50, .455]))]
        elif x < 1.17: k = (x - .93) / .24; a, b = np.array([float(low_edge_z(.93)), float(low_edge_y(.93))]), np.array([.950, .706]); p = a + (b - a) * k; P_ += [tuple(p), (1.62, p[1] - .57 * (1.62 - p[0]))]
        else: ze, ye = float(bonnet_edge(x)), float(bonnet_side(min(x, 2.0))); ye = max(ye, .70); P_ += [(max(ze, .775), ye + (.0 if ze > .775 else 0)), (1.62, ye - .8 * (1.62 - ze))]
        P_ = np.array(sorted(P_)); V.append(np.interp(Z_, P_[:, 0], P_[:, 1]))
    V = np.array(V); w = sstep(.74, .92, X)[:, None] * sstep(1.46, 1.26, X)[:, None] * sstep(.76, .84, Z_)[None]      # where the wing's section hands over to the door's and the pillar's: one easy sweep (it bulged and dipped behind the wheel)
    V = V + (gaussian_filter(V, [.10 / D, .018 / D], mode='nearest') - V) * w
    return Sheet(-2.4, 0, V, (.030, .011))


def tops():
    X, Y = np.meshgrid(np.arange(-2.4, 2.5, D), np.arange(0, 1.1, D), indexing='ij'); g = np.clip(gutter_y(X), .4, .8); d = np.clip(roof(X) - gutter_z(X), .030, .062); a = roof(X) - d * (Y / g) ** 2.2
    e = np.clip(bonnet_side(X), .12, .80); h = np.maximum(bonnet(X) - bonnet_edge(X), .004); u = Y / e; b = bonnet(X) - h * np.where(u < 1, u ** 2.2, 1 + 2.2 * np.minimum(u - 1, 1.5)); cr = np.interp(X, *LN.L('top', 'bonnet_crease').T)
    b = b + .008 * sstep(1.22, 1.34, X) * sstep(2.16, 1.95, X) * (sstep(cr + .035, cr - .035, Y) - 1) * sstep(1.0, .75, u); return Sheet(-2.4, 0, smax(a, b, .010), (.008, .012))


def noses():
    Y, Z_ = np.meshgrid(np.arange(0, 1.1, D), np.arange(0, 1.4, D), indexing='ij'); lo = nose(Z_) - (2.234 - front_plan(Y)); zb = bonnet_front(Y); hi = bonnet_plan(Y) - .9 * (Z_ - zb) * (Z_ > zb); t = np.clip((Z_ - .55) / (zb - .55), 0, 1); return Sheet(0, 0, lo * (1 - t) + hi * t, (.012, .008))      # (between the bumper and the bonnet's edge: the lamps' faces)


def tails():
    Y, Z_ = np.meshgrid(np.arange(0, 1.1, D), np.arange(0, 1.62, D), indexing='ij'); I = np.interp
    rb = rear_plan(Y) + 2.127; ru = lamp_plan(Y) + 2.030; rm = I(Y, [0, .1, .2, .3, .4, .5, .6, .65, .70, .75, .78, .82, .93], [0, .002, .010, .030, .060, .103, .150, .180, .222, .285, .345, .45, .80]); rs = I(Y, [0, .3, .4, .5, .6, .7, .8, .85, .93], [0, .012, .036, .080, .155, .235, .335, .42, .72])
    z = np.array([0, .60, .665, .83, .95, 1.7]); w = lambda i: np.clip(1 - np.abs(I(Z_, z, np.arange(6)) - i), 0, 1); low = tail(Z_) + rb * (w(0) + w(1)) + rs * w(2) + rm * w(3) + ru * (w(4) + w(5))
    rg = window_plan(Y) - glass(window_foot(Y)); up = glass(Z_) + np.maximum(rg, 0); k = sstep(1.0 - .001 - .06 * sstep(.42, .60, Y), 1.0 + .06 * sstep(.42, .60, Y), Z_); v = low * (1 - k) + up * k; f = spoiler_foot(Y) - .028; s = sstep(f - .004, f + .008, Z_); return Sheet(0, 0, v * (1 - s) + np.minimum(-spoiler_plan(Y), up) * s, (.010, .006))


SIDE, TOPS, NOSE, TAILS = flanks(), tops(), noses(), tails()
def flank(x, z): return SIDE(x, z)


def body(P, dish=True, part=None):
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]; Y, c = SIDE(x, z, True)
    for cx in (XF, XR): r = np.hypot(x - cx, z - AZ); Y = Y + FLARE * (sstep(.452, .372, r) - 1) * sstep(.60, .45, r)      # the arches' lips
    Y = Y - .011 * sstep(.86, .60, np.abs(x + .02)) * np.exp(-((z - .375 + .045 * x) / .045) ** 2)          # the scallop along the doors
    for hx, hz in HANDLES if dish else ():                                          # the hollows behind the door handles
        q = np.sqrt(((x - hx) / .088) ** 4 + ((z - hz) / .034) ** 4 + 1e-9) ** .5; Y = Y - .020 * sstep(1.05, .45, q) * (np.abs(x - hx) < .15)
    f_side = (y - Y) * c
    if part == 'side': return f_side
    X, cr = TAILS(y, z, True); f_rear = (X - x) * cr
    if part == 'rear': return f_rear
    ay = sabs(y, .01); Z, ct = TOPS(x, ay, True); f_top = (z - Z) * ct; N, cn = NOSE(y, z, True); f_front = (x - N) * cn
    if part == 'top': return f_top
    f = smax(f_side, f_top, .034 + .02 * sstep(.95, 1.25, x)); f = smax(f, f_front, .022); f = smax(f, f_rear, .034 - .022 * sstep(1.25, 1.33, z)); return smax(f, under(x) - z, .02)


def lower(P, dish=True, part=None): return body(P, dish, part)
def cabin(P, part=None): return body(P, False, part)
def sides(P): return body(P, False, 'side')            # the flanks alone, without nose, tail and roof
def rears(P): return body(P, False, 'rear')


def at(P0, D_): return cast(lambda q: body(q, False), np.asarray(P0, float), np.array(D_, float), 2.6, 200)[0]
def on_front(yz): return at(np.column_stack([np.full(len(yz), 2.5), yz]), (-1, 0, 0))
def on_rear(yz): return at(np.column_stack([np.full(len(yz), -2.5), yz]), (1, 0, 0))
def on_side(xz): return at(np.column_stack([xz[:, 0], np.full(len(xz), 1.2), xz[:, 1]]), (0, -1, 0))


# ---------------------------------------------------------------- outlines, all from the drawing. Side ones are (x, z), top ones (x, y), end ones (y, z)
def every(p, n): i = np.unique(np.linspace(0, len(p) - 1, n).astype(int)); return p[i]
def soft(p, e=.00025):
    """A closed outline without the points it can do without."""
    from shapely.geometry import Polygon; q = Polygon(p).buffer(0); q = q if q.geom_type == 'Polygon' else max(q.geoms, key=lambda g: g.area); return np.array(q.simplify(e).exterior.coords)[:-1]
def inset(p, d): from shapely.geometry import Polygon; q = Polygon(p).buffer(0).buffer(-d, join_style=1); q = q if q.geom_type == 'Polygon' else max(q.geoms, key=lambda g: g.area); return soft(np.array(q.exterior.coords)[:-1])
def meet(p, q): from shapely.geometry import Polygon; r = Polygon(p).buffer(0).intersection(Polygon(q).buffer(0)); r = r if r.geom_type == 'Polygon' else max(r.geoms, key=lambda g: g.area); return soft(np.array(r.exterior.coords)[:-1])
def mirror(p): return np.vstack([p, p[::-1] * [-1, 1]])


_k = np.argmax(WO[:, 0]); _s = LN.L('side', 'door_split'); _b = LN.L('side', 'pillar_b_line'); _n = np.argmin(np.hypot(*(WO[:_k] - WO[0]).T) + 9 * (np.arange(_k) < 60)); DOORS = soft(WO[:_n + 1])                  # both doors: down the front edge, along the sill, up behind, back over the windows
_split = np.vstack([[_s[-1, 0] - .001, .1], _s[::-1], _b[::-1] if _b[0, 1] > _b[1, 1] else _b, [_b[:, 0].min() - .004, 1.6]]); FD = meet(DOORS, np.vstack([_split, [3, 1.6], [3, .1]])); RD = meet(DOORS, np.vstack([_split, [-3, 1.6], [-3, .1]]))
_r = np.argmin(np.abs(WO[:, 0] + 1.204) + 9 * (WO[:, 1] < 1.07)); DLO = soft(np.vstack([WO[_r:], sw(np.column_stack([low_edge_z(np.arange(.68, -1.19, -.02)), np.arange(.68, -1.19, -.02)]))]))        # the window band's outer edge
WI = np.vstack([LN.L('side', 'window_inner')]); BAND = soft(WI); _q = lambda n: LN.L('side', n)[np.argsort(LN.L('side', n)[:, 1])]; _lb = lambda a, b, d: np.array([a + (a - b) * .5 + [d, 0], b + (b - a) * .5 + [d, 0]])
_pb, _pf, _cf = _q('pillar_b_rear'), _q('pillar_b_front'), _q('pillar_c_front'); GR = meet(BAND, np.vstack([_lb(_pb[0], _pb[1], 0), [-3, 2], [-3, 0]])); GF = meet(BAND, np.vstack([_lb(_pf[0], _pf[1], 0), [3, 2], [3, 0]])); GQ = inset(meet(LN.L('side', 'window_nose'), np.array([(.802, 0), (.802, 2), (3, 2), (3, 0)])), .006)
_w = LN.L('front', 'windscreen')[:9] + [-.004, .004]; WIND = soft(mirror(np.vstack([[0, .964], [.60, .964], _w[::-1], [.30, 1.425], [0, 1.425]])))
_g = LN.L('front', 'glass'); _g = _g[_g[:, 0] > .135]; WGL = soft(mirror(_g[np.argsort(np.arctan2(_g[:, 1] - 1.16, _g[:, 0] - .2))]))     # what one sees through: without the mirror's black patch
_u = LN.L('rear', 'surround'); _u = _u[(_u[:, 0] >= 0) & (_u[:, 1] < 1.25)]; _u = _u[np.argsort(_u[:, 1])]; _w = LN.L('rear', 'spoiler_low'); _w = _w[_w[:, 0] >= 0]; _w = _w[np.argsort(-_w[:, 0])]; REARW = soft(mirror(np.vstack([_u - [.004, -.004], _w - [.006, .034]])))
_g = LN.L('rear', 'glass'); RGL = soft(_g[:-1])
_h = LN.L('top', 'bonnet'); _h = _h[(_h[:, 1] >= 0) & (_h[:, 0] > 1.165)]; _h = _h[np.argsort(np.arctan2(_h[:, 1], _h[:, 0] - 1.55))]; _c = LN.L('top', 'gutter'); _c = _c[(_c[:, 1] >= 0) & (_c[:, 0] > 1.09)]; _c = _c[np.argsort(-_c[:, 1])]; _h = np.vstack([_h, _c[_c[:, 1] < .690]]); HOOD = soft(np.vstack([_h, _h[::-1] * [1, -1]]))
_c = _c[::-1]; COWL = soft(np.vstack([_c, [1.02, .66], np.column_stack([1.175 - .30 * np.linspace(.62, 0, 9) ** 2, np.linspace(.62, 0, 9)]), np.column_stack([1.175 - .30 * np.linspace(0, .62, 9)[1:] ** 2, -np.linspace(0, .62, 9)[1:]]), [1.02, -.66], _c[::-1] * [1, -1]]))
_l = LN.L('rear', 'lamps_lid'); _i = np.argmin(np.hypot(*(_l - (.590, .847)).T)); _j = np.argmin(np.hypot(*(_l - (0, .661)).T)); GATE = soft(mirror(np.vstack([_l[_i:_j + 1][::-1], LN.L('rear', 'lid_top')[1:], [.612, 1.14], [.612, 1.6]])))
_a = LN.L('side', 'surround'); _a = _a[_a[:, 0] > -1.62]; FIN = soft(np.vstack([[-2.4, 1.07], [-1.625, 1.070], _a, [-1.345, 1.6], [-2.4, 1.6]]))                   # above the lid: the black surround's and the spoiler's edge, from the side


def gate(P):
    """The tailgate's edge (negative inside): the lid is a line seen from behind; above it, the window's surround and the spoiler as seen from the side."""
    z = P[:, 2]; k = sstep(1.072, 1.098, z); a = poly_sd(GATE, np.column_stack([P[:, 1], z])); b = poly_sd(FIN, P[:, [0, 2]]); return np.maximum(a * (1 - k) + b * k, P[:, 0] + 1.279)


def spoiler(P): return np.maximum(spoiler_foot(np.abs(P[:, 1])) - .030 - P[:, 2], gate(P))
def rear_glass(P): return np.maximum(poly_sd(REARW, P[:, 1:]), P[:, 2] - spoiler_foot(np.abs(P[:, 1])) + .036)


UGR = soft(mirror(np.array([(.0, .583), (.07, .583), (.104, .592), (.15, .604), (.225, .616), (.268, .621), (.292, .660), (.195, .652), (.0, .648)])))                       # the slot between the lamps
_m = LN.L('front', 'mouth'); _m = _m[np.argsort(_m[:, 0])]; _d = LN.L('front', 'mouth_low'); _d = _d[(_d[:, 0] >= 0) & (_d[:, 1] > np.maximum(.2365, .240 + (_d[:, 0] - .366) * .58))]; _d = _d[np.argsort(-_d[:, 0])]; MOUTH = soft(mirror(np.vstack([[0, .546], _m - [0, .002], [.592, .392], [.515, .390], _d[_d[:, 0] < .53], [0, .239]])))
_f = LN.L('front', 'fog'); FOG = soft(np.array([(.556, .369), (.600, .365), (.622, .354), (.632, .341), (.652, .299), (.654, .286), (.644, .278), (.590, .257), (.500, .232), (.475, .232), (.505, .268), (.545, .325), (.566, .352)]))
VALANCE = soft(mirror(np.array([(.0, .573), (.373, .573), (.450, .569), (.501, .559), (.529, .545), (.554, .519), (.585, .470), (.682, .286), (.70, .10), (0, .10)])))      # the dark insert of the rear bumper, with the plate in it
FUEL = outline([(-1.42, .905, .03), (-1.42, .775, .03), (-1.285, .775, .03), (-1.285, .905, .03)])
_e = LN.L('top', 'roof_line'); _e = _e[np.argsort(-_e[:, 0])]; ROOF = soft(np.vstack([[.80, .62], _e + [0, .010], [-2.2, .470], [-2.2, -.470], (_e + [0, .010])[::-1] * [1, -1], [.80, -.62]]))
FENDER = LN.L('side', 'bumper_front'); QUARTER = LN.L('side', 'bumper_rear')          # the seams between the bumpers and the wings
th = np.radians(38); HU, HD = np.array([-np.sin(th), np.cos(th), 0]), np.array([np.cos(th), np.sin(th), 0]); TU, TD = np.array([np.sin(th), np.cos(th), 0]), np.array([-np.cos(th), np.sin(th), 0])


def lamps():
    """The lamps' outlines (along HU or TU, z): the drawing's lines laid on the surface. The head lamp is drawn from the front; the tail lamp from behind, and its outer end from the side."""
    b = LN.L('front', 'bonnet'); b = b[(b[:, 0] > .315) & (b[:, 1] < .80)]; b = b[np.argsort(b[:, 0])]; g = LN.L('front', 'grille_and_lamps'); g = g[(g[:, 0] > .28) & (np.arange(len(g)) < 40)]; p = soft(np.vstack([b + [0, .004], g]), .006); q = on_front(p); H = np.column_stack([q @ HU, q[:, 2]])
    s = LN.L('side', 'head_lamp'); s = on_side(dense(s[np.argsort(s[:, 0])], .01)); s = s[np.argsort(s[:, 2])]; k = sstep(.60, .68, q[:, 1]) * sstep(.570, .640, q[:, 2]) * sstep(.800, .770, q[:, 2]); H[:, 0] += .5 * k * (np.interp(q[:, 2], s[:, 2], s @ HU) - H[:, 0])       # the outer end: the front view and the side view don't agree on it (4 cm), so half way between them
    r = _l[(_l[:, 0] > .30) & (_l[:, 0] < .60)]; r = r[r[:, 1] > .84]; t = r[(r[:, 1] > .90)]; t = t[np.argsort(-t[:, 0])]; u = r[(r[:, 1] <= .90) & (r[:, 1] > .846)]; u = u[np.argsort(u[:, 0])]; s = LN.L('side', 'tail_lamp'); i = np.argmin(np.hypot(*(s - (-1.738, .954)).T)); s = s[i:]; s = dense(s[s[:, 0] > -1.88], .006)
    a, b = on_rear(dense(np.vstack([t, u, [.590, .846], [.590, .800]]), .006)), on_side(s); w = np.vstack([a, b[::-1]]); return inset(H, .001), inset(np.column_stack([w @ TU, w[:, 2]]), .001)


HEAD, TAIL = lamps()

"""The hatchback's outer surface, as one smooth function (negative inside). x forward, y left, z up, metres."""
import numpy as np
from surf import fair, smax, smin, sabs, sstep, outline, poly_sd

from lines import *

HANDLES = ((-.02, .8505), (-1.050, .888))              # the middles of the door handles' cups (x, z)


def flank(x, z):
    """The body's half width at a height: widest at the waist crease, tucked in below it, leaning in above it."""
    w = waist(x); u = z - w; up = smax(u, 0 * u, .010); d = smax(-u, 0 * u, .010); lo = smax(.36 - z, 0 * z, .05)
    return plan(x) - .15 * up - .85 * up ** 2 - .028 * d - .045 * d ** 2 - .013 * sstep(1.05, .55, np.abs(x)) * np.exp(-((z - .50 - .03 * x) / .105) ** 2) - .10 * lo - 1.1 * lo ** 2


def lower(P, dish=True, part=None):
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]; ay = sabs(y, .02); Y = flank(x, z)
    for cx in (XF, XR): r = np.hypot(x - cx, z - AZ); Y = Y + FLARE * sstep(.445, .356, r)      # the arches' lips
    for hx, hz in HANDLES if dish else ():                                          # the hollows behind the door handles
        q = np.sqrt(((x - hx) / .088) ** 4 + ((z - hz) / .034) ** 4 + 1e-9) ** .5; Y = Y - .020 * sstep(1.05, .45, q) * (np.abs(x - hx) < .15)
    f_side = y - Y
    if part == 'side0': return f_side
    zt = bonnet(x) - .045 * ay ** 2 - .10 * smax(ay - .66, 0 * y, .14)
    hd = sstep(1.0, 1.35, x) * sstep(2.10, 1.80, x); w = .53 - .15 * (x - 1.2)        # the bonnet's middle stands a little proud, between two soft creases
    zt = zt + .010 * hd * sstep(w + .055, w - .01, ay); f_top = (z - zt) * .94
    if part == 'side': return smax(f_side, f_top, .060)
    f_front = (x - (nose(z) - nose_round(ay))) * .96
    pl = sstep(.290, .272, y) * sstep(.638, .652, z) * sstep(.786, .772, z)           # the number plate's recess
    f_rear = (tail(z) + tail_round(ay) + .018 * pl - x) * .96
    if part == 'rear': return f_rear
    f = smax(f_side, f_top, .060); f = smax(f, f_front, .070); f = smax(f, f_rear, .050); return smax(f, under(x) - z, .02)


def cabin(P, part=None):
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]; ay = sabs(y, .02)
    xs = x + .32 * sstep(.15, .85, x) * ay ** 2                                       # the windscreen is bowed
    f_top = (z - roof(xs) + .050 * ay ** 2 + .22 * smax(ay - .42, 0 * y, .16) ** 2) * (.98 - .12 * sstep(.2, .7, x)); t = z - .97
    f_side = (y - (glasshouse(x) - .40 * t - .30 * smax(t, 0 * t, .1) ** 2)) * .94
    if part == 'side': return f_side
    f_rear = (tail(z) + .10 * ay ** 2 + .7 * smax(ay - .42, 0 * y, .15) ** 2 - x) * .91
    return f_rear if part == 'rear' else smax(smax(f_top, f_side, .10), f_rear, .060)


def body(P, dish=True): return smin(lower(P, dish), smax(cabin(P), .80 - P[:, 2], .02), .030)
def sides(P): return np.minimum(lower(P, False, 'side'), np.maximum(cabin(P, 'side'), .80 - P[:, 2]))      # the flanks alone, without nose, tail and roof
def rears(P): return np.minimum(np.maximum(lower(P, False, 'rear'), P[:, 2] - .985), np.maximum(cabin(P, 'rear'), .9 - P[:, 2]))


# ---------------------------------------------------------------- outlines. Side ones are (x, z), top ones (x, y), end ones (y, z)
FD = outline([(.838, .285, .06), (.882, .60, .3), (.892, .900, .10), (.872, .985, .06), (.255, 1.340, .34), (-.06, 1.380, .3), (-.160, 1.383, .012), (-.190, .97, .4), (-.205, .60, .3), (-.190, .285, .05)])
RDP = [(-.62, 1.369, .5), (-1.080, 1.274, .34), (-1.335, 1.105, .09), (-1.215, .885, .16), (-1.060, .650, .12), (-.930, .430, .15), (-.880, .285, .05)]
RD = outline([(-.05, .285, .01), (-.05, 1.383, .01)] + RDP)
GF = outline([(.760, 1.004, .025), (.250, 1.288, .26), (-.02, 1.332, .25), (-.122, 1.335, .012), (-.140, .994, .012)])          # the glass in the doors
GR = outline([(-.232, .998, .012), (-.214, 1.335, .012), (-.58, 1.324, .4), (-1.045, 1.230, .28), (-1.255, 1.090, .03), (-1.195, 1.034, .04)])
DLO = outline([(.862, .968, .02), (.258, 1.312, .30), (-.02, 1.352, .3), (-.58, 1.345, .4), (-1.058, 1.247, .30), (-1.302, 1.092, .03), (-1.205, 1.014, .05), (-.6, .980, .5)])
WIND = outline([(.695, .992, .04), (.660, 1.12, .3), (.575, 1.335, .05), (.30, 1.358, .3)], mirror=True)                     # (y, z)
REARW = outline([(.636, 1.035, .06), (.572, 1.262, .06), (.25, 1.284, .4)], mirror=True)
HOOD = outline([(2.100, 0, .5), (2.066, .33, .5), (1.945, .60, .30), (1.72, .712, .5), (1.30, .750, .5), (1.042, .752, .03), (1.140, .55, .3), (1.210, .25, .3), (1.226, 0, .4), (1.210, -.25, .3), (1.140, -.55, .3), (1.042, -.752, .03), (1.30, -.750, .5), (1.72, -.712, .5), (1.945, -.60, .30), (2.066, -.33, .5)])
COWL = outline([(1.09, .712, .01), (.965, .712, .02), (1.00, .62, .1), (1.08, .30, .3), (1.115, 0, .3), (1.08, -.30, .3), (1.00, -.62, .1), (.965, -.712, .02), (1.09, -.712, .01)])
GATE = outline([(.560, .612, .05), (.585, .74, .3), (.672, .93, .12), (.660, 1.00, .1), (.600, 1.20, .3), (.552, 1.33, .05), (.57, 1.6, .01)], mirror=True)
def gate(P):
    """The tailgate's edge (negative inside): below the windows a line seen from behind, beside the glass one seen from the side."""
    z = P[:, 2]; k = sstep(.90, 1.05, z); a = poly_sd(GATE, np.column_stack([P[:, 1], np.minimum(z, 1.0 + .2 * sstep(1.0, 1.4, z))])); b = (P[:, 0] - tail(z) - .135) * .9
    return np.maximum(a * (1 - k) + b * k, P[:, 0] + 1.690)


def rear_glass(P): return np.maximum(poly_sd(REARW, P[:, 1:]), (P[:, 0] - tail(P[:, 2]) - .062) * .9)


BLADE = outline([(-1.485, 1.283, .012), (-1.735, 1.006, .02), (-2.3, .985, .01), (-2.3, 1.292, .01)])      # (x, z): the black blade between the rear window and the body
UGR = outline([(.445, .716, .02), (.460, .655, .015), (.36, .612, .06)], mirror=True)                                          # the upper grille
MOUTH = outline([(.520, .462, .04), (.630, .330, .05), (.560, .240, .04)], mirror=True)
FOG = outline([(.680, .452, .025), (.800, .470, .02), (.790, .330, .03), (.700, .300, .03)])
FUEL = outline([(-1.395, .888, .03), (-1.395, .752, .03), (-1.255, .752, .03), (-1.255, .888, .03)])
ROOF = outline([(.80, .590, .01), (.30, .580, .3), (-.5, .588, .5), (-1.2, .570, .3), (-2.2, .530, .01), (-2.2, -.530, .01), (-1.2, -.570, .3), (-.5, -.588, .5), (.30, -.580, .3), (.80, -.590, .01)])
th = np.radians(38); HU, HD = np.array([-np.sin(th), np.cos(th), 0]), np.array([np.cos(th), np.sin(th), 0]); TU, TD = np.array([np.sin(th), np.cos(th), 0]), np.array([-np.cos(th), np.sin(th), 0])
HEAD = outline([(-.955, .652, .012), (-.948, .716, .014), (-.76, .752, .2), (-.455, .806, .012), (-.480, .748, .03), (-.60, .672, .05), (-.80, .646, .15)])     # (along HU, z)
TAIL = outline([(-.945, .795, .016), (-.935, .868, .016), (-.72, .912, .15), (-.420, .945, .014), (-.440, .862, .05), (-.560, .772, .05), (-.76, .770, .05)])

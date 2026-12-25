"""The five lines the whole body is drawn from, in metres (x forward from the middle of the wheelbase, y left, z up).
1 PROFILE  the silhouette from the side: nose, bonnet, windscreen, roof, rear window, tailgate, bumper
2 UNDER    the silhouette's lower edge
3 WAIST    the crease along the flanks, where the body is widest
4 BELT     the lower edge of the windows, with the glasshouse's half width there
5 PLAN     the outline from above: the body's half width, and how the nose and the tail curve round
Every panel, window and lamp is cut from the surface these make (shape.py). Checked by tools/test/car_shape.py."""
from surf import fair, sstep, smax
XF, XR = 1.325, -1.325                                  # the axles: wheelbase 2.65
XN, XT = 2.195, -2.105                                  # nose and tail: 4.30 long, 0.87 in front of the axle and 0.78 behind
ARCH, AZ = .347, .316                                   # wheel arches: on the wheel's own centre, 31 mm round the tyre

# 1. the profile, in three runs: the bonnet over x; the glasshouse over x; the nose and the tail over z
BONNET = [(-2.4, 1.006), (-1.6, 1.004), (-.6, .985), (.5, .966), (1.0, .972), (1.22, .974), (1.45, .945), (1.70, .897), (1.90, .845), (2.03, .797), (2.11, .748), (2.18, .672), (2.3, .50)]
ROOF = [(2.0, .505), (1.170, .984), (.560, 1.336), (.36, 1.413), (.05, 1.450), (-.35, 1.447), (-.80, 1.427), (-1.25, 1.388), (-1.65, 1.336), (-1.9, 1.297), (-2.4, 1.215)]
NOSE = [(.0, 1.90), (.16, 2.085), (.23, 2.160), (.32, 2.187), (.46, 2.196), (.56, 2.194), (.65, 2.182), (.72, 2.158), (.78, 2.110), (.86, 2.01), (1.1, 1.66)]
TAIL = [(.0, -1.78), (.20, -1.955), (.29, -2.055), (.37, -2.096), (.47, -2.106), (.560, -2.102), (.61, -2.082), (.68, -2.056), (.80, -2.040), (.90, -2.022), (.965, -1.992), (1.08, -1.928), (1.25, -1.833), (1.40, -1.749), (1.6, -1.637)]
bonnet, roof = fair(BONNET, .060), fair(ROOF, .070)
nose, tail = fair(NOSE, .024), fair(TAIL, .017)
# 2.
under = fair([(-2.3, .235), (-2.05, .205), (-1.75, .168), (-1.3, .150), (1.4, .150), (1.8, .163), (2.05, .182), (2.3, .20)], .08)
# 3.
waist = fair([(-2.4, .905), (-1.325, .862), (-.4, .822), (.6, .786), (1.325, .762), (2.3, .735)], .25)
# 4.
belt = fair([(-2.4, 1.035), (-1.0, 1.000), (.0, .972), (.9, .958), (1.4, .955)], .25)
glasshouse = fair([(-2.4, .600), (-1.9, .686), (-1.3, .768), (-.6, .808), (.2, .810), (.8, .800), (1.3, .785)], .15)
# 5.
plan = fair([(-2.4, .842), (-1.95, .872), (-1.325, .889), (-.6, .8925), (.3, .8925), (.9, .891), (1.325, .888), (1.75, .872), (2.3, .83)], .16)
FLARE = .0095                                           # the arches' lips stand out this much


def nose_round(ay): return .080 * ay ** 2 + .40 * smax(ay - .38, 0 * ay, .3) ** 2 + 3.0 * smax(ay - .62, 0 * ay, .18) ** 2
def tail_round(ay): return .055 * ay ** 2 + .24 * smax(ay - .42, 0 * ay, .3) ** 2 + 2.4 * smax(ay - .68, 0 * ay, .15) ** 2

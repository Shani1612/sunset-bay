"""The numbers of ROADS_RULES.md, one place for the builder (roads_build.py) and the checker (roads_check.py)."""
import math
LOCAL = ('residential', 'living_street', 'unclassified', 'service', 'road')
def klass(t):
    if t == 'service': return 'service'
    if t in LOCAL: return 'local'
    if t == 'motorway': return 'motorway'
    if t.endswith('_link'): return 'link'
    return 'arterial' if t in ('primary', 'secondary', 'trunk') else 'collector'
V = dict(service=30, local=30, collector=50, link=50, arterial=50, motorway=90)              # design speed, km/h
R_MIN = dict(service=8, local=15, collector=25, link=20, arterial=45, motorway=250)         # the line's radius, m (built-up streets: the least, not the wish)
R_CORNER = dict(service=6, local=12, collector=12, link=12, arterial=15, motorway=250)      # a bend of more than 45 degrees between houses
BEND = 45
R_HAIR = dict(service=5, local=6, collector=9, link=12, arterial=15, motorway=250)       # a hairpin, a bend of more than 105 degrees
HAIR = 105
LANE = dict(service=(2.75, 3.6), local=(2.75, 3.6), collector=(3.0, 3.6), link=(3.0, 4.0), arterial=(3.0, 3.6), motorway=(3.5, 3.75))
LANE_SET = dict(service=3.0, local=3.0, collector=3.25, link=3.5, arterial=3.25, motorway=3.6)       # what a lane under the range gets
TAPER = dict(service=5, local=8, collector=10, link=10, arterial=10, motorway=45)            # metres along for a metre across (L/W)
APART = lambda turn, la, lb: turn > 95 or min(la, lb) < 12                                 # two one-way pieces that both come to a point, or both leave it (the map's edge): no road that runs on
SLANT = .5                                         # a crossing goes over the street within 30 degrees of square
PARK_TAPER = 3                                                                            # a parking bay's end: a short slant in the kerb
TAPER_CHECK = .8                                                                            # (the least a taper may have of it: short pieces)
KERB_R = dict(service=5, local=8, collector=10, link=12, arterial=15, motorway=15)           # the kerb's radius at a corner; between two classes the lower's
GRADE = dict(service=.12, local=.12, collector=.10, link=.10, arterial=.10, motorway=.08)    # the steepest (short lengths)
VR = dict(service=100, local=100, collector=230, link=230, arterial=230, motorway=1000)      # a vertical curve's radius, m
def untwist(T, L, os_):                                                                      # (a line beside the road's line T, os_ metres off: where the bend is tighter than that its little loop cut off, a corner)
    if not any((L[i + 1][0] - L[i][0]) * (T[i + 1][0] - T[i][0]) + (L[i + 1][1] - L[i][1]) * (T[i + 1][1] - T[i][1]) < 0 for i in range(len(L) - 1)): return L
    import shapely
    q = shapely.LineString(T)
    if max(os_) - min(os_) < .02:                                                            # (one width all along: the clean parallel line)
        g = q.offset_curve(sum(os_) / len(os_), quad_segs=6, join_style='round')
        g = max(getattr(g, 'geoms', [g]), key=lambda h: h.length)
        if g.geom_type == 'LineString' and len(g.coords) > 1 and g.is_simple:
            o = list(g.coords); return o if q.project(shapely.Point(o[0])) <= q.project(shapely.Point(o[-1])) else o[::-1]
    for tol in (.06, .02, .2, .4):
        o = [p for p, w in zip(L, os_) if q.distance(shapely.Point(p)) > abs(w) - tol]
        if len(o) > 1 and shapely.LineString(o).is_simple: return o
    return o if len(o) > 1 else L
KINK = 5                                                                                    # degrees between two pieces of a line: more is a break
def turn(a, b, c):
    t = math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]); return math.degrees((t + math.pi) % (2 * math.pi) - math.pi)

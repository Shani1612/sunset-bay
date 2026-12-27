"""Checks every road the game draws against ROADS_RULES.md and prints each fault with its place.
Run: tools/test/roads_check.sh, or: python tools/tlv/roads_check.py DUMP.json [-v] [-o faults.json]   (DUMP: tools/test/roads_dump.js's value)"""
import collections, json, math, sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import road_rules as RR, survey
import shapely
from numpy import arange as np_
from shapely import STRtree
from shapely.geometry import box, LineString, Point, Polygon
from shapely.ops import unary_union
t0 = time.time(); J = json.load(open(sys.argv[1])); J = json.loads(J) if isinstance(J, str) else J; E = {e['k']: e for e in J['e']}; N = J['n']; F = collections.defaultdict(list)
# (inside a surveyed crossing, ROADS_RULES.md 0a, the picture is the rule: its lanes, bends and lines are what is really there, and only what would be
# wrong anywhere counts: a house or a lawn on the road, a height that jumps, a marking off the asphalt or over a crossing, a crossing joined to nothing)
SEEN_ = {'off its OSM line', 'lanes not as in OSM', 'lanes change without a taper', 'width jumps', 'lane width', 'break in the line', 'radius too small', 'slanting crossing', 'marking not on its lane', 'marking across a junction', 'two crossings side by side', 'crossing that is not in the picture', 'step in the kerb', 'slit in an island', 'island not round', 'crossing on a crumb of an island', 'hook in a marking', 'lane crosses itself'}; SVN = collections.Counter()
def bad(k, x, z, why=''):
    if k in SEEN_ and survey.inside(x, z, 3): SVN[k] += 1; return
    F[k].append((round(x, 1), round(z, 1), why))
def norms(P):                                      # (as tlvNorms)
    o = []
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
        if 0 < i < len(P) - 1:
            d1, d2 = (p[0] - a[0], p[1] - a[1]), (b[0] - p[0], b[1] - p[1]); l1, l2 = math.hypot(*d1) or 1, math.hypot(*d2) or 1
            n1, n2 = (-d1[1] / l1, d1[0] / l1), (-d2[1] / l2, d2[0] / l2); m = (n1[0] + n2[0], n1[1] + n2[1]); ml = math.hypot(*m) or 1; c = max(.5, (m[0] * n1[0] + m[1] * n1[1]) / ml); o.append((m[0] / ml / c, m[1] / ml / c))
        else: d = (b[0] - a[0], b[1] - a[1]); l = math.hypot(*d) or 1; o.append((-d[1] / l, d[0] / l))
    return o
def cut(P, s0, s1):
    o = []; s = 0
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b)
        if L < 1e-9: continue
        if s + L >= s0 and s <= s1:
            for t in (max(0, min(1, (s0 - s) / L)), max(0, min(1, (s1 - s) / L))):
                p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                if not o or math.dist(o[-1], p) > 1e-4: o.append(p)
        s += L
    if len(o) > 2 and math.dist(o[0], o[1]) < .06: del o[1]
    if len(o) > 2 and math.dist(o[-1], o[-2]) < .06: del o[-2]
    return o
inc = collections.defaultdict(list)
for e in E.values():
    e['c'] = RR.klass(e['type']); e['T'] = cut(e['P'], e['s0'], e['s1']); e['N'] = norms(e['T']) if len(e['T']) > 1 else []
    if e['a'] != e['b']: inc[e['a']].append(e); inc[e['b']].append(e)
def wf(e):                                         # (a ramp drawn in to its neighbour's lanes at an end: its width at each point, a share of the whole)
    tw = e.get('tw')
    if not tw: return [1] * len(e['T'])
    s = e['s0']; o = []; sm = lambda t: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, t)))
    for i, p in enumerate(e['T']): s += math.dist(p, e['T'][i - 1]) if i else 0; o.append(min(tw[1] + (1 - tw[1]) * sm(s / tw[0]) if tw[0] else 1, tw[3] + (1 - tw[3]) * sm((e['L'] - s) / tw[2]) if tw[2] else 1))
    return o
off = lambda e, o: [(p[0] + n[0] * o * f, p[1] + n[1] * o * f) for p, n, f in zip(e['T'], e['N'], wf(e))]
# ---- the roadway: every band and junction
band = {}
for k, e in E.items():
    if len(e['T']) > 1:
        A, B = off(e, -e['hl']), off(e, e['hr']); q = [Polygon([A[i], A[i + 1], B[i + 1], B[i]]).buffer(0) for i in range(len(A) - 1)]; band[k] = unary_union(q).buffer(.01)
Jp = [Polygon(p).buffer(0) for p in J['P'].get('j', []) if len(p) > 2] + [shapely.make_valid(Polygon(r[0], r[1:])).buffer(0) for r in J['P'].get('jr', [])]; T = [Polygon(p) for p in J['P'].get('t', [])]
flat = {k: b for k, b in band.items() if not E[k]['lo']}
ROAD = list(flat.values()) + Jp + T + [Polygon(p).buffer(0) for p in J['P'].get('g', []) if len(p) > 2]; ROAD = [p for p in ROAD if not p.is_empty]; RT = STRtree(ROAD)
def onroad(p, m=.12): return len(RT.query(Point(p).buffer(m), predicate='intersects')) > 0
# ---- 1 a lane across itself or another of its road
for e in E.values():
    if e['inJ'] or len(e['T']) < 2: continue
    n = max(1, e['lf'] + e['lb']); H = e['LW'] / 2; O = sorted({-e['hl'], e['hr'], *[-H + i * e['LW'] / n for i in range(n + 1)]}); L = [RR.untwist(e['T'], off(e, o), [o * f for f in wf(e)]) for o in O]; hit = None
    for l in L:
        for i in range(len(l) - 1 if len(l) == len(e['T']) else 0):
            u = (e['T'][i + 1][0] - e['T'][i][0], e['T'][i + 1][1] - e['T'][i][1]); v = (l[i + 1][0] - l[i][0], l[i + 1][1] - l[i][1])
            if u[0] * v[0] + u[1] * v[1] < 0 and math.hypot(*v) > .05: hit = l[i]; break
        if hit is None and len(l) > 3 and not LineString(l).is_simple: hit = l[len(l) // 2]
        if hit: break
    if hit: bad('lane crosses itself', *hit, e['name'])
# ---- 2 radius and breaks (inside a road, and where a road runs on into the next)
def line_check(P, c, nm, skip=(), k0=0, k1=1 << 30):
    KP = set(map(tuple, P[k0:k1]))
    # the whole turn of a bend: the summed angle of the pieces turning one way
    P = [p for i, p in enumerate(P) if i == 0 or math.dist(p, P[i - 1]) > .02]; t = [0] + [RR.turn(a, b, d) for a, b, d in zip(P, P[1:], P[2:])] + [0]; L = [math.dist(a, b) for a, b in zip(P, P[1:])]; i = 1; nb = 0
    while i < len(P) - 1:
        if abs(t[i]) < .05: i += 1; continue
        j = i
        while j + 1 < len(P) - 1 and t[j + 1] * t[i] > 0 and L[j] < 12: j += 1
        tot = abs(sum(t[i:j + 1])); lim = (RR.R_HAIR if tot > RR.HAIR else RR.R_CORNER if tot > RR.BEND else RR.R_MIN)[c]; w = None
        for k in range(i, j + 1):
            a = abs(t[k]); s = (L[k - 1] + L[k]) / 2
            if a > RR.KINK and min(L[k - 1], L[k]) > 2.5: w = (k, 'break', a); break
        if not w and tot > RR.KINK:
            for k in range(i, j + 1):              # (the radius over about 4 m)
                a0 = k; b0 = k; g = abs(t[k]); s = (L[k - 1] + L[k]) / 2
                while s < 4 and (a0 > i or b0 < j):
                    if a0 > i: a0 -= 1; g += abs(t[a0]); s += (L[a0 - 1] + L[a0]) / 2
                    if s < 4 and b0 < j: b0 += 1; g += abs(t[b0]); s += (L[b0 - 1] + L[b0]) / 2
                r = s / math.radians(g) if g > 1 else 1e9
                if r < lim * .8 and g > RR.KINK and r < reach(P, k, lim) * .75: w = (k, 'radius', r); break
        if w:
            k, kd, v = w
            if P[k] in KP and not any(math.dist(P[k], q) < d for q, d in skip): bad('break in the line' if kd == 'break' else 'radius too small', *P[k], '%s %.0f%s' % (nm, v, '°' if kd == 'break' else ' m < %d, %.1f within 1 m of OSM, %d°' % (lim, reach(P, k, lim), tot)))
        i = j + 1
OW = {int(k): v for k, v in json.load(__import__('gzip').open(os.path.dirname(os.path.abspath(__file__)) + '/../../tools/tlv/osm_edges.json.gz')).items()}; OL = {k: LineString(v['P']) for k, v in OW.items()}
STEP = {}; CUR = []                                           # (OSM's lines of the road looked at)
SHARP = set()
def reach(P, k, lim):                              # (the widest bend a line can make here within 1 m of OSM's corner; under the class's radius: a corner as sharp as OSM draws it)
    pk = Point(P[k]); o_ = min(CUR, key=lambda o: o.distance(pk), default=None)
    if o_ is not None and o_.distance(pk) > 1.05: return lim      # (off OSM's line: no excuse)
    q = o_ if o_ is not None and 1 < o_.project(pk) < o_.length - 1 else LineString(P); s = q.project(pk); f = lambda a: q.interpolate(max(0, min(q.length, a))); m = 1e9
    for d in (2, 3.5, 7, 10):
        u, v = min(d, s * .6), min(d, (q.length - s) * .6)
        if min(u, v) < .5: continue
        a, b, c, e = f(s - u * 1.5), f(s - u), f(s + v), f(s + v * 1.5); w = (e.x - c.x, e.y - c.y); z = (b.x - a.x, b.y - a.y); g = min(2.6, abs(math.atan2(z[0] * w[1] - z[1] * w[0], z[0] * w[0] + z[1] * w[1]))); m = min(m, .75 / max(1e-9, 1 / math.cos(g / 2) - 1))
    if q is o_ and len(q.coords) > 2:              # (a bend one way and at once one the other way, in OSM: half the piece between them is all each has)
        c = list(q.coords); i = min(range(1, len(c) - 1), key=lambda i: math.dist(c[i], P[k])); t = [RR.turn(*c[j - 1:j + 2]) if 0 < j < len(c) - 1 else 0 for j in (i - 1, i, i + 1)]
        for j, l in ((0, math.dist(c[i - 1], c[i])), (2, math.dist(c[i], c[i + 1]))):
            if t[j] * t[1] < 0 and min(abs(t[j]), abs(t[1])) > 15: m = min(m, .6 * l / math.tan(math.radians(min(150, abs(t[1])) / 2)))
    if any(1.05 > o.distance(p) > .45 for o in CUR for p in (f(s + t) for t in np_(-6, 6.1, .5))): m = .35       # (the line stands as far off OSM's as it may: wider it cannot be)
    if m < lim: SHARP.add((round(P[k][0] / 6), round(P[k][1] / 6)))
    return min(lim, max(.35, m))
into = lambda e, n: (e['lf'] > 0) == (e['b'] == n)
def apart(n):                                      # (two one-way pieces that both come to n or both leave it)
    A, B = inc[n]; far = lambda e: LineString(e['P'] if e['a'] == n else e['P'][::-1]).interpolate(min(6, e['L'])); a, b = far(A), far(B)
    return A['one'] and B['one'] and into(A, n) == into(B, n) and RR.APART(abs(RR.turn((a.x, a.y), N[n][:2], (b.x, b.y))), A['L'], B['L'])
def ext(e, n, d=40, src=lambda e: e['P'], tol=.15):                               # (the road's line for 40 m past n, where it only runs on into the next piece)
    o = []; l = 0
    while l < d and len(inc[n]) == 2 and inc[n][0] is not inc[n][1] and not apart(n):
        f = inc[n][0] if inc[n][1] is e else inc[n][1]; Q = [tuple(p) for p in (src(f) if f['a'] == n else src(f)[::-1])]
        if math.dist(Q[0], tuple((o or [src(e)[0] if e['a'] == n else src(e)[-1]])[-1])) > tol: break
        for p, q in zip(Q, Q[1:]):
            l += math.dist(p, q); o.append(q)
            if l > d: break
        n = f['b'] if f['a'] == n else f['a']; e = f
    return o
osm_ = lambda e: list(OL[e['k']].coords) if e['k'] in OL else e['P']
def osml(e): P = ext(e, e['a'], src=osm_, tol=2)[::-1] + osm_(e) + ext(e, e['b'], src=osm_, tol=2); return LineString([p for i, p in enumerate(P) if i == 0 or math.dist(p, P[i - 1]) > .05])      # (OSM's line of the road, on past its ends)
for e in E.values():
    if e['inJ']: continue
    CUR[:] = [osml(e)] if e['k'] in OL else []; P = [tuple(p) for p in e['P']]; xa, xb = ext(e, e['a']), ext(e, e['b']); P = xa[::-1] + P + xb; sk = [(N[n][:2], (e['s0'] if n == e['a'] else e['L'] - e['s1']) + .3) for n in (e['a'], e['b']) if len(inc[n]) > 2]; line_check(P, e['c'], e['name'], sk, len(xa), len(P) - len(xb))
into = lambda e, n: (e['lf'] > 0) == (e['b'] == n)
for n, L in inc.items():
    if len(L) != 2 or L[0] is L[1]: continue
    if apart(n): continue      # (at the map's edge: a ramp and the Ayalon side by side, no road that runs on)
    if all((e['s0'] if e['a'] == n else e['L'] - e['s1']) > 2.5 for e in L) and any(0 < math.dist(N[n][:2], N[m][:2]) < 6 and not set(id(e) for e in M) & set(id(e) for e in L) for m, M in inc.items()): continue      # (a third road ends beside it: a junction, its lines stop before it)
    A, B = L; CUR[:] = [osml(A)] if A['k'] in OL else []; pa = [tuple(p) for p in (A['P'] if A['b'] == n else A['P'][::-1])]; pb = [tuple(p) for p in (B['P'] if B['a'] == n else B['P'][::-1])]
    pa = [p for p in pa[:-1] if math.dist(p, pa[-1]) > .1] + pa[-1:]; pb = pb[:1] + [p for p in pb[1:] if math.dist(p, pb[0]) > .1]
    if len(pa) > 1 and len(pb) > 1:
        a = abs(RR.turn(pa[-2], pa[-1], pb[1])); s = (math.dist(pa[-2], pa[-1]) + math.dist(pb[0], pb[1])) / 2; c = max(A['c'], B['c'], key=lambda k: RR.R_MIN[k])
        if A['one'] and B['one'] and math.dist(pa[-1], pb[0]) > 1 and not A['lo']: continue      # (the same: the two carriageways side by side)
        if a > (125 if not (A['one'] and B['one']) else 95) and math.dist(pa[-1], pb[0]) > .15: continue      # (a turning head: the two ways side by side, asphalt round their ends)
        if A['lo'] and .15 < math.dist(pa[-1], pb[0]) < 5.5: continue      # (the Ayalon where it gains or loses a lane: its middle moves, its lanes run on)
        if a > 80 and reach(pa[:-1] + pb, len(pa) - 1, RR.R_HAIR[c]) < 1.6: continue      # (OSM turns the street back on itself at a point: a corner, its kerb rounded)
        if a > RR.KINK and s > 2.5 or a > 2 * RR.KINK and math.degrees(s / (.85 * min(RR.R_HAIR[c], reach(pa[:-1] + pb, len(pa) - 1, RR.R_HAIR[c])))) < a: bad('break in the line', *pa[-1], 'between two pieces of %s %.0f°' % (A['name'], a))
        if math.dist(pa[-1], pb[0]) > .15: bad('unclean join', *pa[-1], 'the two lines do not meet')
# ---- 3 lane widths
for e in E.values():
    lo, hi = RR.LANE[e['c']]
    if e['inJ'] or not e['T']: continue
    if not lo - .01 <= e['lw'] <= hi + .01: bad('lane width', *e['T'][len(e['T']) // 2], '%s %.2f not in %.2f-%.2f' % (e['name'], e['lw'], lo, hi))
# ---- 4 a change of lanes or width without a taper (two pieces of one road)
endp = lambda e, n: (e['T'][-1], e['N'][-1], 1) if e['b'] == n else (e['T'][0], e['N'][0], -1)
for n, L in inc.items():
    if len(L) != 2 or L[0] is L[1] or any(len(e['T']) < 2 for e in L): continue
    if apart(n) or all(e['inJ'] for e in L): continue
    A, B = L; (p, u, sa), (q, v, sb) = endp(A, n), endp(B, n); ra, la = (A['hr'], A['hl']) if sa > 0 else (A['hl'], A['hr']); rb, lb = (B['hr'], B['hl']) if sb < 0 else (B['hl'], B['hr'])
    d = max(abs(ra - rb), abs(la - lb)); gap = sum(e['s0'] if e['a'] == n else e['L'] - e['s1'] for e in L);      # (along the road, round a bend)
    cl = min((A['c'], B['c']), key=lambda k: RR.TAPER[k]); na = (A['lf'], A['lb']) if sa > 0 else (A['lb'], A['lf']); nb = (B['lf'], B['lb']) if sb < 0 else (B['lb'], B['lf'])
    dw = abs(A['LW'] - B['LW']) / 2
    for e in L:                                    # (a ramp's own taper)
        t = e.get('tw'); i = 0 if e['a'] == n else 2
        if t and t[i] and abs(max(e['hl'], e['hr']) * t[i + 1] - min(max(o['hl'], o['hr']) for o in L)) < .06: gap += t[i]
    if d > .12 and gap < max(dw * RR.TAPER[cl], (d - dw) * RR.PARK_TAPER) * RR.TAPER_CHECK - .1: bad('lanes change without a taper' if na != nb else 'width jumps', *N[n][:2], '%s %s->%s, %.1f m across in %.1f m' % (A['name'], na, nb, d, gap))
# ---- 5 markings
NJ = [Point(N[n][:2]) for n, L in inc.items() if len(L) > 2]
# (a junction: the asphalt no street's own lanes cover, but for the tapers where a road only changes its lanes: round a node of two roads)
FB = STRtree(list(flat.values())); FL_ = list(flat.values()); TPZ = []
for n, L in inc.items():
    R2 = [e for e in L if e['tp'] and (e['s0'] if e['a'] == n else e['L'] - e['s1']) > .5 and e['c'] != 'service'] if len([e for e in L if e['c'] != 'service']) == 2 else []
    for e in R2: d = e['s0'] if e['a'] == n else e['L'] - e['s1']; TPZ.append(Point(N[n][:2]).buffer(d + 1.2))
TPZ = unary_union(TPZ); JG = []; TZ = {}
for e in E.values():                                # (a road's own lines run on through its tapers, where it gains or loses a lane)
    q = [LineString(p).buffer(max(e['hl'], e['hr']) + 1.2) for b, p in ((1, cut(e['P'], 0, e['s0'])), (2, cut(e['P'], e['s1'], e['L']))) if e['tp'] & b and len(p) > 1]
    if q:
        for m, b in ((e['a'], 1), (e['b'], 2)):
            if e['tp'] & b: TZ.setdefault(m, []).extend(q)
for p in Jp:
    if p.area < .3 or p.representative_point().within(TPZ): continue
    x0, z0, x1, z1 = p.bounds
    for X in range(int(x0 // 150), int(x1 // 150) + 1):      # (a great net of asphalt: square by square, a little over one another)
        for Z in range(int(z0 // 150), int(z1 // 150) + 1):
            t = p.intersection(box(X * 150 - 1, Z * 150 - 1, X * 150 + 151, Z * 150 + 151)) if p.length > 600 else p
            if t.is_empty: continue
            q = t.difference(unary_union([FL_[i] for i in FB.query(t)])).buffer(-.12)
            if not q.is_empty: JG.append(q)
            if t is p: break
        else: continue
        break
JT = STRtree(JG); FULL = [(LineString(e['P']), LineString(e['P']).buffer(min(e['hl'], e['hr']) - .5, cap_style=2)) for e in E.values() if not e['lo'] and e['L'] > 3 and e['c'] != 'service']; FQ = STRtree([b for _, b in FULL])
XG = [Polygon(p).buffer(-.05) for p in J['P'].get('x', [])]; XT = STRtree(XG); KN = {0: 'lane line', 1: 'crossing', 2: 'stop line', 3: 'yellow line', 4: 'arrow', 9: 'turn guide', 8: 'blocks', 7: 'island hatching'}
for x, z, r in J['P'].get('rc', []):               # (a roundabout's island is round)
    d = Point(x, z).buffer(r, quad_segs=32); g = d.difference(unary_union([ROAD[i].intersection(d.buffer(1)) for i in RT.query(d)]).buffer(.05)); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area)
    if g.is_empty or max((h.area for h in getattr(g.convex_hull.difference(g), 'geoms', [])), default=0) > .12: bad('island not round', x, z)
FLN = [LineString(e['P']) for e in E.values() if not e['lo']]; FLT = STRtree(FLN)
for p in J['P'].get('x', []):                      # (a crossing goes square over the street, or nearly)
    p = Polygon(p).minimum_rotated_rectangle; c = list(p.exterior.coords); o = [0, 0]
    for i in FLT.query(p.buffer(-.6), predicate='intersects'):
        q = FLN[i].intersection(p).centroid; t = FLN[i].project(q); a, b = FLN[i].interpolate(max(0, t - 2)), FLN[i].interpolate(min(FLN[i].length, t + 2)); m = math.dist((a.x, a.y), (b.x, b.y)) or 1
        for k in (0, 1): d = math.dist(c[k], c[k + 1]) or 1; o[k] = max(o[k], abs((c[k + 1][0] - c[k][0]) * (b.x - a.x) + (c[k + 1][1] - c[k][1]) * (b.y - a.y)) / d / m)
    if min(o) > RR.SLANT + .06: bad('slanting crossing', p.centroid.x, p.centroid.y, '%.0f deg' % (math.degrees(math.asin(min(1, min(o))))))
# ---- the crossings and the islands, from the drawing itself (ROADS_RULES.md, 5a and 6)
import base64, gzip, struct
D_ = os.path.dirname(os.path.abspath(__file__)); AZR = json.load(open(D_ + '/../../city/assets/tlv/azr.json.txt')); PIC = json.load(gzip.open(D_ + '/zebra_seen.json.gz'))
def shapes(L):
    o = []
    for cx, cz, Q in L:
        for q in Q:
            R_ = []
            for s in q:
                b = base64.b64decode(s); v = struct.unpack('<%dh' % (len(b) // 2), b); x = y = 0; r = []
                for i in range(0, len(v), 2): x += v[i]; y += v[i + 1]; r.append((cx + x / 100, cz + y / 100))
                R_.append(r)
            g = Polygon(R_[0], R_[1:]); o.append(g if g.is_valid else g.buffer(0))
    return o
WK_ = shapes(AZR['walk']) + [Polygon(list(zip(r[::2], r[1::2]))).buffer(.02) for r in AZR['ramp']]; IW_ = [g for g in shapes(AZR['isw']) + shapes(AZR['flush']) + shapes(AZR['grass']) if not g.is_empty]; WKT = STRtree(WK_); IWT = STRtree(IW_); GRP = list(range(len(IW_)))
def root(i):
    while GRP[i] != i: i = GRP[i]
    return i
for i, j in zip(*IWT.query(IW_, predicate='dwithin', distance=.08)):
    a, b = root(int(i)), root(int(j)); GRP[max(a, b)] = min(a, b)
GA = collections.Counter(); GN = collections.Counter(); ZE = []; ZI = collections.defaultdict(set); ZR = AZR['zq']; ZG = [Point(z[:2]) for z in ZR]; ZT = STRtree(ZG)
for i, g in enumerate(IW_): GA[root(i)] += g.area
for zi, z in enumerate(ZR):
    for sg, h in ((1, z[5]), (-1, -z[4])):
        f = lambda o, k: Point(z[0] - z[3] * sg * (h + o) + z[2] * k, z[1] + z[2] * sg * (h + o) + z[3] * k); miss = 0; isl_ = None
        for k in (-z[6] * .35, 0, z[6] * .35):
            on = False
            for o in (.3, .8, 1.3, 1.7, 2.1) + ((2.5, 2.9) if k else ()):
                p = f(o, k); w_ = len(WKT.query(p, predicate='dwithin', distance=.05)) > 0; q = IWT.query(p, predicate='dwithin', distance=.05); on |= w_ or len(q) > 0
                if len(q) and not w_: isl_ = root(int(q[0]))
            miss += not on
        if miss > 1: bad('crossing not joined to a pavement', f(.5, 0).x, f(.5, 0).y)
        if isl_ is not None: ZI[zi].add(isl_); GN[isl_] += 1; ZE.append((isl_, f(.5, 0)))
# ---- a kerb turned round: its stone lies over the asphalt and its face looks into the pavement, so the pavement seems to float (the pavement is on each kerb's right)
import numpy as np, shapely
KA_, KB2_ = [], []
for c in AZR['kerb']:
    q = np.cumsum(np.array(c[1:]).reshape(-1, 2), 0) / 100; KA_.append(q[:-1]); KB2_.append(q[1:])
KA_, KB2_ = np.concatenate(KA_), np.concatenate(KB2_); kl_ = np.hypot(*(KB2_ - KA_).T); ok_ = kl_ > .3; KA_, KB2_, kl_ = KA_[ok_], KB2_[ok_], kl_[ok_]; u_ = (KB2_ - KA_) / kl_[:, None]; r_ = np.stack([-u_[:, 1], u_[:, 0]], 1) * .06; WQ_ = STRtree(WK_ + IW_); m_ = (KA_ + KB2_) / 2
on2_ = lambda P: np.isin(np.arange(len(P)), WQ_.query(shapely.points(P), predicate='intersects')[0]); wrong_ = on2_(m_ - r_) & ~on2_(m_ + r_)
for i in np.nonzero(wrong_)[0]: bad('kerb turned round', float(m_[i][0]), float(m_[i][1]), '%.1f m' % kl_[i])
# ---- a floating floor: a pavement whose outer edge stands 15 cm over the ground, with nothing raised behind it, no kerb and no wall under it
def rings2_(v):
    for cx, cz, L in v:
        for q in L:
            for r in q: yield np.cumsum(np.frombuffer(base64.b64decode(r), '<i2').reshape(-1, 2).astype(int), 0) / 100 + (cx, cz)
_a, _b = [], []
for r in rings2_(AZR['walk'] + AZR['isw']): _a.append(r); _b.append(np.roll(r, -1, 0))
_a, _b = np.concatenate(_a), np.concatenate(_b); _l = np.hypot(*(_b - _a).T); _k = _l > .8; _a, _b, _l = _a[_k], _b[_k], _l[_k]; _m = (_a + _b) / 2; _d = (_b - _a) / _l[:, None]; _n = np.stack([-_d[:, 1], _d[:, 0]], 1) * .3
UP_ = [Polygon(r) for k in ('walk', 'isw', 'grass', 'gard', 'fill') for r in rings2_(AZR.get(k, [])) if len(r) > 2]; _u = STRtree(UP_)
hi_ = lambda P: np.isin(np.arange(len(P)), _u.query(shapely.points(P), predicate='dwithin', distance=.12)[0])
_c = [LineString(np.cumsum(np.array(c[k:]).reshape(-1, 2), 0) / 100) for k, L in ((1, AZR['kerb']), (0, AZR.get('edge', []))) for c in L] + [Polygon(np.array(q).reshape(-1, 2)) for q in AZR['ramp']]; _t = STRtree(_c)
_o = np.nonzero(~(hi_(_m + _n) & hi_(_m - _n)))[0]; _o = _o[~np.isin(np.arange(len(_o)), _t.query(shapely.points(_m[_o]), predicate='dwithin', distance=.6)[0])]
for i in _o: bad('floating pavement edge', float(_m[i][0]), float(_m[i][1]), '%.1f m' % _l[i])
class AS_:
    def at_(l): return unary_union([ROAD[i].buffer(.02) for i in RT.query(l, predicate='intersects')])
IWT_ = STRtree(IW_)
def ZI_(p): return len(IWT_.query(Point(p), predicate='intersects')) > 0
KB_ = WK_ + IW_; KBT = STRtree(KB_)
for z in ZR:                                       # (the crossing lies on the asphalt, climbs nothing, and the kerb at each end is straight and square to it: ROADS_RULES.md, 6)
    f = lambda h, k: (z[0] - z[3] * h + z[2] * k, z[1] + z[2] * h + z[3] * k); me = Polygon([f(z[4], -z[6] / 2), f(z[5], -z[6] / 2), f(z[5], z[6] / 2), f(z[4], z[6] / 2)]); on = sum(KB_[i].intersection(me).area for i in KBT.query(me, predicate='intersects'))
    if on > RR.CROSS_ON: bad('crossing not on the asphalt', z[0], z[1], '%.2f m2 on a pavement or an island' % on)
    for sg, h in ((1, z[5]), (-1, -z[4])):
        S = []
        for k in [(i / 8 - .5) * z[6] * .9 for i in range(9)]:
            p = f(sg * (h - 1.5), k); l = LineString([p, f(sg * (h + 2.5), k)]); q = [l.intersection(KB_[i]).distance(Point(p)) - 1.5 for i in KBT.query(l, predicate='intersects')]; S.append(min(q) if q else min(2.5, l.intersection(AS_.at_(l)).length - 1.5))      # (no pavement there, a house right by the road: where the asphalt ends)
        if ZI_(f(sg * (h + .6), 0)): S = S[1:-1]      # (an island may be a little narrower than its crossing)
        if max(S) - min(S) > RR.CROSS_KERB: bad('crooked kerb at a crossing', *f(sg * h, 0), '%.2f m over its width' % (max(S) - min(S)))
        elif min(S) > .6: bad('crossing that stops short of its kerb', *f(sg * h, 0), '%.2f m' % min(S))
for g, p in ZE:
    if GA[g] < RR.ISLAND_CROSS: bad('crossing on a crumb of an island', p.x, p.y, '%.1f m2' % GA[g])
    if GN[g] < 2: bad('crossing that ends on an island', p.x, p.y)
for i, z in enumerate(ZR):
    for j in ZT.query(ZG[i], predicate='dwithin', distance=RR.CROSS_APART + 2):
        y = ZR[j]
        if j <= i or abs(z[2] * y[2] + z[3] * y[3]) < .8: continue
        dx, dz = y[0] - z[0], y[1] - z[1]; al = abs(dx * z[2] + dz * z[3]); ac = abs(-dx * z[3] + dz * z[2])
        if al < RR.CROSS_APART and ac < ((z[5] - z[4]) + (y[5] - y[4])) / 2 * .6: bad('two crossings side by side', *z[:2], '%.1f m' % al)
PW_ = STRtree([Point(q[:2]) for q in PIC['weak'] + PIC['seen']]); PH_ = STRtree([Point(q) for q in PIC['hid']]); PS_ = STRtree([Point(q) for q in PIC['see']])
OK_ = [len(PW_.query(LineString([(z[0] - z[3] * o, z[1] + z[2] * o) for o in (z[4] - 6, z[5] + 6)]), predicate='dwithin', distance=RR.CROSS_SEEN)) > 0 for z in ZR]; FR_ = [len(PH_.query(p, predicate='dwithin', distance=9)) > 0 or len(PS_.query(p, predicate='dwithin', distance=9)) == 0 for p in ZG]; IO_ = {g for i, k in enumerate(OK_) if k or FR_[i] for g in ZI[i]}
for i, (z, p) in enumerate(zip(ZR, ZG)):
    if not OK_[i] and not ZI[i] & IO_ and len(PH_.query(p, predicate='dwithin', distance=9)) == 0 and len(PS_.query(p, predicate='dwithin', distance=9)): bad('crossing that is not in the picture', *z[:2])
AS_ = shapes(AZR['road']); AST_ = STRtree(AS_)
for i, g in enumerate(IW_):                        # (a slit of asphalt that runs to a point between two islands, or an island and the pavement)
    if g.length < 14 or root(i) != i and g.area < 4: continue
    b = g.buffer(2.4); near = unary_union([IW_[j] for j in IWT.query(b)] + [WK_[j] for j in WKT.query(b)]); s_ = near.intersection(b).buffer(.7).buffer(-.72).difference(near); r_ = unary_union([AS_[j].intersection(b) for j in AST_.query(b)])
    for q in getattr(s_.intersection(r_), 'geoms', [s_.intersection(r_)]):
        if q.geom_type == 'Polygon' and q.area > 1.5 and q.length > 8: c = q.representative_point(); bad('slit in an island', c.x, c.y, '%.1f m2' % q.area)
SQ_ = STRtree([LineString(m[3]) for m in J['mk'] if m[0] == 2 and len(m[3]) > 1])
for kd, k, w, P in [m[:4] for m in J['mk']]:
    if len(P) < 2: continue
    e = E.get(k); ln = LineString(P); m = ln.interpolate(.5, normalized=True)
    if e and e['lo']: continue
    if kd in (0, 3):                               # (its last metres before a stop line are where it belongs)
        for p in (P[0], P[-1]):
            p = Point(p)
            if len(SQ_.query(p.buffer(1.1), predicate='intersects')): ln = ln.difference(p.buffer(RR.STOP_REACH))
        if ln.is_empty: continue
    if kd not in (9, 7):
        if kd == 2:                                # (a stop line: across its own street, never in another that runs along it)
            u = (P[-1][0] - P[0][0], P[-1][1] - P[0][1]); lu = math.hypot(*u) or 1
            for i in FQ.query(ln, predicate='intersects'):
                q = FULL[i][0]; t = q.project(m); a, b = q.interpolate(max(0, t - 1)), q.interpolate(min(q.length, t + 1)); v = (b.x - a.x, b.y - a.y)
                if abs(u[0] * v[0] + u[1] * v[1]) / lu / (math.hypot(*v) or 1) > .8 and ln.intersection(FULL[i][1]).length > 1.5: bad('marking across a junction', m.x, m.y, 'stop line'); break
        elif kd != 1 and (lambda l: sum(l.intersection(JG[i]).length for i in JT.query(l)))(ln.difference(unary_union(TZ.get(e['a'], []) + TZ.get(e['b'], []))) if e else ln) > .4: bad('marking across a junction', m.x, m.y, '%s of %s' % (KN.get(kd, str(kd)), k))
    if kd in (0, 3, 4, 8):
        for i in XT.query(ln):
            if ln.intersection(XG[i]).length > .3: bad('marking over a crossing', m.x, m.y, KN[kd]); break
    st = [P[0], (m.x, m.y), P[-1]]
    if any(not onroad(q) for q in st): bad('marking off the road', m.x, m.y, KN.get(kd, str(kd)))
    if e and kd in (0, 3) and e['T'] and len(e['T']) > 1 and not e['tp']:
        c = LineString(e['T']); s = c.project(m)
        if 1 < s < c.length - 1:
            a, b = c.interpolate(s - .5), c.interpolate(s + .5); o = ((b.x - a.x) * (m.y - a.y) - (b.y - a.y) * (m.x - a.x)) / (math.dist((a.x, a.y), (b.x, b.y)) or 1); n_ = max(1, e['lf'] + e['lb']); H = e['LW'] / 2
            if min(abs(o - q) for q in [-H + i * e['LW'] / n_ for i in range(n_ + 1)] + [-e['hl'], e['hr'], -e['hl'] - .2, H + e.get('cr', 0), -H - e.get('cl', 0)]) > .35: bad('marking not on its lane', m.x, m.y, '%s %.2f' % (e['name'], o))
# ---- 6 every road's end meets the junction or the next road
RB = STRtree(ROAD)
ZN_ = STRtree([Polygon([(z[0] - z[3] * (h + i) + z[2] * k, z[1] + z[2] * (h + i) + z[3] * k) for i, k in ((-1, -z[6] / 2 - 1.6), (-1, z[6] / 2 + 1.6), (1, z[6] / 2 + 1.6), (1, -z[6] / 2 - 1.6))]) for z in ZR for h in (z[4], z[5])])
for e in E.values():
    if len(e['T']) < 2 or e['lo'] or e['inJ']: continue
    for n, i, d in ((e['a'], 0, -1), (e['b'], -1, 1)):
        if len(inc[n]) < 2: continue
        p, u = e['T'][i], e['N'][i]; f = (u[1] * d, -u[0] * d); miss = 0
        for o in (-e['hl'] + .7, 0, e['hr'] - .7):
            q = Point(p[0] + u[0] * o + f[0] * .35, p[1] + u[1] * o + f[1] * .35)
            if not any(ROAD[j] is not band.get(e['k']) for j in RB.query(q.buffer(.1), predicate='intersects')): miss += 1
        if miss == 1 and len(ZN_.query(Point(p).buffer(max(e['hl'], e['hr'])), predicate='intersects')): miss = 0      # (its corner cut by a crossing's straight kerb: rule 6)
        if miss: bad('unclean join', *p, '%s: %d of 3 points of its end on no road' % (e['name'], miss))
for p in J['P'].get('j', []):
    if len(p) > 3 and not Polygon(p).is_valid: bad('unclean join', p[0][0], p[0][1], 'the junction\'s outline crosses itself')
# ---- 7 heights
yend = lambda e, n: (e['y'][0] if e['a'] == n else e['y'][-1]) if e['y'] else 0
for n, L in inc.items():
    y = [yend(e, n) for e in L]
    if y and max(y) - min(y) > .06: bad('height jumps', *N[n][:2], '%.2f m' % (max(y) - min(y)))
for e in E.values():
    if not e['y'] or len(e['y']) < 3: continue
    Y = e['y']; ds = [min(e['L'], (i + 1) * 3) - i * 3 for i in range(len(Y) - 1)]; g = [(b - a) / d for a, b, d in zip(Y, Y[1:], ds) if d > .5]; pt = LineString(e['P'])
    i = max(range(len(g)), key=lambda i: abs(g[i]))
    if abs(g[i]) > RR.GRADE[e['c']] + .005: q = pt.interpolate(i * 3); bad('too steep', q.x, q.y, '%s %.0f%%' % (e['name'], abs(g[i]) * 100))
    for i in range(len(g) - 1):
        if abs(g[i + 1] - g[i]) > max(.013, 3.0 / RR.VR[e['c']] * 1.35): q = pt.interpolate(i * 3 + 3); bad('grade breaks', q.x, q.y, '%s %.1f%% in 3 m' % (e['name'], 100 * abs(g[i + 1] - g[i]))); break
# ---- 9b two low roads one inside the other at different heights (a ramp that climbs before it has left the road)
LW_ = [e for e in E.values() if e['lo'] and e['y'] and len(e['P']) > 1]; LQ_ = [LineString(e['P']) for e in LW_]; LB_ = STRtree([q.buffer(max(e['hl'], e['hr']) - .9, cap_style=2) for q, e in zip(LQ_, LW_)]); TWO = {}; edge_n = 0
yat = lambda e, s: (lambda Y, i: Y[int(i)] + (Y[min(int(i) + 1, len(Y) - 1)] - Y[int(i)]) * (i - int(i)))(e['y'], min(max(s / 3, 0), len(e['y']) - 1))
for i, (e, q) in enumerate(zip(LW_, LQ_)):
    for k in range(int(q.length / 3) + 1):
        a, b, p = q.interpolate(max(0, k * 3 - .5)), q.interpolate(min(q.length, k * 3 + .5)), q.interpolate(k * 3); l = math.dist((a.x, a.y), (b.x, b.y)) or 1; h = max(e['hl'], e['hr']) - .9      # (in the lanes, not on the shoulder)
        for o in (-h, 0, h):
            w = Point(p.x - (b.y - a.y) / l * o, p.y + (b.x - a.x) / l * o)
            for j in LB_.query(w, predicate='intersects'):
                d = abs(yat(e, k * 3) - yat(LW_[j], LQ_[j].project(w))) if j != i else 0
                if .35 < d < 3.8: TWO[(min(i, j), max(i, j))] = max(TWO.get((min(i, j), max(i, j)), (0,)), (d, w.x, w.y))
for (i, j), (d, x, z) in TWO.items():
    if any(len(inc[n]) == 1 for e in (LW_[i], LW_[j]) if e['type'] == 'motorway' for n in (e['a'], e['b'])): edge_n += 1; continue      # (the stub of the Ayalon at the map's edge)
    bad('height jumps', x, z, 'roads %d and %d one inside the other, %.1f m apart in height' % (LW_[i]['k'], LW_[j]['k'], d))
if edge_n: print('ramps inside a road that ends at the map\'s edge:', edge_n)
# ---- 10 OpenStreetMap: no road more than 1 m from its line there, nor another number of lanes than its lanes tag. (Where OSM draws a road into the
# middle of the one it joins or leaves, inside that road's asphalt, it runs beside it: that stretch is counted on its own. The streets at Dizengoff
# Center are as the player asked for them: counted on their own as well)
AT_ = collections.defaultdict(list); ex_ = collections.Counter()
for k in E:
    for n in (E[k]['a'], E[k]['b']): AT_[n].append(k)
for k, e in E.items():
    if k not in OW: ex_['no line of their own in the OSM data here'] += 1; continue
    w = OW[k]; q = LineString(e['P'])
    if w['keep']: ex_['Dizengoff Center'] += 1; continue
    if e.get('sv') or k in survey.EDGES: ex_['surveyed'] += 1; continue
    if w['n'] and w['n'] != e['lf'] + e['lb'] and not (w['n'] == 1 and e['lf'] == e['lb'] == 1): m = q.interpolate(.5, normalized=True); bad('lanes not as in OSM', m.x, m.y, 'edge %d: %d, OSM %d' % (k, e['lf'] + e['lb'], w['n']))
    near = {j for n in (e['a'], e['b']) for i in AT_[n] for m in (E[i]['a'], E[i]['b']) for j in AT_[m] if j != k and j in OL}; worst = (0,); joined = 0
    for i in range(int(q.length / 1.5) + 1):
        p = q.interpolate(i * 1.5); d = OL[k].distance(p)
        if d <= 1: continue
        o = OL[k].interpolate(OL[k].project(p)); h = max(e['hl'], e['hr'])
        if d < 1 + max([max(E[j]['hl'], E[j]['hr']) for j in near if OL[j].distance(o) < h + max(E[j]['hl'], E[j]['hr']) + 1.5], default=0): joined = 1; continue
        if d > worst[0]: worst = (d, p)
    if joined: ex_['beside the road they join'] += 1
    if worst[0] > 1: bad('off its OSM line', worst[1].x, worst[1].y, 'edge %d %s %.1f m' % (k, e['name'] or e['type'], worst[0]))
for n_, d_, c_, w_ in J.get('sv', []):
    if d_ > 3 or c_ < w_: bad('not as surveyed', *Polygon(survey.ALL[n_]['area']).centroid.coords[0], '%.1f m2 of asphalt, %d of %d crossings' % (d_, c_, w_))
print('surveyed crossings:', len(survey.ALL), dict(SVN)); print('bends as sharp as OSM draws them, under the class radius:', len(SHARP)); print('OSM:', len(OW), 'roads on a line of their own;', dict(ex_))
LOT_ = unary_union([Polygon(a[0], a[1:]).buffer(0) for a in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../../city/assets/tlv/az.json.txt')).get('lot2', [])])
ENDS = STRtree([Point(N[n][:2]) for n, L in inc.items() if len(L) == 1])      # (where a road ends its asphalt just stops)
# ---- a step in the kerb: out and back within 4.5 m, by a junction
for n, L in inc.items():
    if len(L) < 3 or any(e['lo'] for e in L): continue
    d = Point(N[n][:2]).buffer(26); edge_ = d.exterior; g = unary_union([ROAD[i].intersection(d) for i in RT.query(d)]).buffer(.15, join_style=2).buffer(-.15, join_style=2); edge = d.exterior
    f = unary_union([q for q in (lambda h: getattr(h, 'geoms', [h]))(d.difference(g.buffer(0))) if q.area > 60 and q.buffer(.05).intersection(edge_).length > 14])      # (a block's kerb, not an island's tip or a car park's divider; a street's middle is longer than the circle, but narrow where it leaves it)
    for b2_, b, _, w, _ in RR.steps(g):
        if len(ZN_.query(LineString([b, b2_]).interpolate(.5, normalized=True).buffer(2.5), predicate='intersects')) and (w > 3 or w < 1.7): continue      # (the straight piece of kerb a crossing comes to: rule 6)
        if w < 1.6 and len(ZN_.query(Point(b).buffer(4), predicate='intersects')) > 1: continue      # (the round nose of a street's middle, between its two crossings)
        if f.distance(Point(b)) > .5 or LOT_.distance(Point(b)) < 4: continue
        if w > 1.25 and edge.distance(Point(b)) > 5 and not len(ENDS.query(Point(b).buffer(9), predicate='intersects')): STEP[(round(b[0] / 3), round(b[1] / 3))] = (b, w)
for b, w in STEP.values(): bad('step in the kerb', b[0], b[1], '%.1f m' % w)
# ---- a park's lawn over the asphalt
for r in J.get('pk', []):
    k = shapely.make_valid(Polygon(r[0], r[1:])).buffer(-.25)
    for q in getattr(k, 'geoms', [k]):
        o_ = unary_union([ROAD[i].intersection(q) for i in RT.query(q)]) if not q.is_empty else q
        if o_.area > 3: c_ = o_.representative_point(); bad('grass over a road', c_.x, c_.y, '%d m2' % o_.area)
# ---- a line in a turn (the user's rule: none at all; an outline's own corners, over 60 degrees at a point, are none)
for m_ in J['mk']:
    if m_[0] not in (0, 3, 6, 8) or len(m_[3]) < 3: continue
    l_ = LineString(m_[3]); n_ = round(l_.length)
    if n_ < 6 or any(abs(RR.turn(*t_)) > 60 for t_ in zip(m_[3], m_[3][1:], m_[3][2:])): continue
    P_ = [l_.interpolate(i / n_, normalized=True).coords[0] for i in range(n_ + 1)]; h_ = [math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) for a, b in zip(P_, P_[1:])]
    for i in range(1, n_): h_[i] = h_[i - 1] + (h_[i] - h_[i - 1] + 180) % 360 - 180
    for i in range(n_):
        j = min(n_ - 1, i + 14)
        if j - i > 4 and abs(h_[j] - h_[i]) > RR.TURN_A + 8 and abs(h_[j] - h_[i]) / (j - i) > math.degrees(1 / RR.TURN_R) * 1.15: bad('line in a turn', *P_[(i + j) // 2], '%.0f deg in %d m' % (h_[j] - h_[i], j - i)); break
# ---- 8b the lanes' arrows and the bus lanes (ROADS_RULES.md, 5c and 5d)
D8 = os.path.dirname(os.path.abspath(__file__)); W8 = json.load(__import__('gzip').open(D8 + '/osm_ref.json.gz')); O8 = json.load(open(D8 + '/../../data/tlv_road_overrides.json'))['ways']; NB8 = collections.defaultdict(list); SRC8 = collections.Counter()
for e in E.values(): NB8[e['a']].append((e, 1)); NB8[e['b']].append((e, -1))
hd8 = lambda e, d, s: (lambda q, g: math.degrees(math.atan2(g[0] - q[0], q[1] - g[1])))(*[LineString(e['P'] if d > 0 else e['P'][::-1]).interpolate(v).coords[0] for v in s(e['L'])])
for k, end, src, bm, mv in J.get('app', []):       # (an arrow only where a street goes that way, looked for here anew: through the junction's own pieces, up to 90 m on)
    e = E[k]; SRC8[src] += 1; h = hd8(e, 1 if end else -1, lambda L: (L - min(L, 9), L - min(L, 1))); Q = [(e['b'] if end else e['a'], 0)]; seen = {Q[0][0]}; out = []
    for n, d in Q:
        for o, w in NB8[n]:
            if o is e or not (o['lf'] if w > 0 else o['lb']): continue
            m = o['b'] if w > 0 else o['a']; out.append((hd8(o, w, lambda L: (min(L * .4, max(1, o.get('s0', 0) if w > 0 else L - o.get('s1', L))), min(L, 9 + L * .4))) - h + 180) % 360 - 180)
            if (o['inJ'] or o['L'] < 48) and m not in seen and d < 90: seen.add(m); Q.append((m, d + o['L']))
    for i, w in enumerate(mv):
        for c in w:
            if not any({'l': -179 < a < -7, 'r': 7 < a < 179, 's': abs(a) < 86, 'u': abs(a) > 95}[c] for a in out): p = e['P'][-1 if end else 0]; bad('arrow to where no street goes', p[0], p[1], 'edge %d lane %d: %s, ways out %s' % (k, i, w, [round(a) for a in out]))
BUS8 = lambda e: e['way'] in O8 or any(k in ('psv', 'bus', 'busway') or k.startswith(('busway:', 'lanes:psv', 'lanes:bus', 'psv:lanes', 'bus:lanes', 'oneway:psv', 'oneway:bus', 'psv:', 'bus:')) for k in W8.get(e['way'], {}).get('t', {}))
for e in E.values():
    if not e['T']: continue
    m = e['T'][len(e['T']) // 2]
    if (e.get('bf') or e.get('bb')) and not survey.inside(*m, 40) and not BUS8(e): bad('bus lane without a source', *m, 'edge %d %s' % (e['k'], e['name']))
    if e['hl'] + e['hr'] < (e['lf'] + e['lb']) * 2.7 - .05 and e['c'] != 'service': bad('more lanes than its width holds', *m, 'edge %d: %d lanes in %.1f m' % (e['k'], e['lf'] + e['lb'], e['hl'] + e['hr']))
# (a bus lane keeps to its lane: its yellow line does not stop and go on from another lane's place)
HW_ = {e['k'] for e in J['e'] if 'motorway' in (e.get('type') or '')}      # (the Ayalon's yellow line is its edge, no bus lane)
YE = [(q, (b[0] - a[0], b[1] - a[1]), sg) for m_ in J['mk'] if m_[0] == 3 and m_[1] not in HW_ and len(m_[3]) > 1 for q, a, b, sg in ((m_[3][0], m_[3][0], m_[3][1], 1), (m_[3][-1], m_[3][-2], m_[3][-1], -1))]
def yon_(q, u, p, v): l_, m_ = math.hypot(*u), math.hypot(*v); return ((p[0] - q[0]) * u[0] + (p[1] - q[1]) * u[1]) / l_, abs((p[1] - q[1]) * u[0] - (p[0] - q[0]) * u[1]) / l_, l_ and m_ and (u[0] * v[0] + u[1] * v[1]) / l_ / m_ > .94
YA, YB = [y for y in YE if y[2] < 0], [y for y in YE if y[2] > 0]; YP = [(i, j, *yon_(q, u, p, v)) for i, (q, u, _) in enumerate(YA) for j, (p, v, _) in enumerate(YB) if abs(q[0] - p[0]) < 32 and abs(q[1] - p[1]) < 32]
YP = [y for y in YP if y[4] and -3 < y[2] < 30]; ga, gb = {y[0] for y in YP if y[3] < 1.8}, {y[1] for y in YP if y[3] < 1.8}      # (those that go straight on, or come from straight behind)
for i, j, al, ac, _ in YP:
    if 1.8 < ac < 11 and al < 12 and i not in ga and j not in gb: bad('bus lane that jumps to another lane', *YA[i][0], '%.1f m to the side, %.0f m on' % (ac, al))
if SRC8: print('approaches with arrows, by their source:', dict(SRC8))
# ---- two roads that lie over one another (each stands on its own ground: only where they part or join, 35 m from a shared node, 90 m for a slip road, may they touch)
OV = [e for e in E.values() if not e['inJ'] and e['type'] != 'service' and not e.get('lo') and e['s1'] - e['s0'] > 20 and len(e['P']) > 1 and not survey.inside(*e['P'][len(e['P']) // 2])]; OQ = [LineString(e['P']) for e in OV]; OT = STRtree(OQ)
for i, e in enumerate(OV):
    for j in OT.query(OQ[i].buffer(18)):
        f = OV[j]
        if j <= i or f['y'] != e['y']: continue
        n = 0; top = 0; at = None; near = [J['n'][k][:2] for k in {e['a'], e['b']} & {f['a'], f['b']}]; far = 90 if e['type'].endswith('_link') or f['type'].endswith('_link') or e['c'] == f['c'] == 'arterial' else 35
        for s in range(int(e['s0']) + 2, int(e['s1']) - 2, 2):
            p, p2 = OQ[i].interpolate(s), OQ[i].interpolate(s + 1); t = OQ[j].project(p)
            if not f['s0'] + 1 < t < f['s1'] - 1 or any(math.dist((p.x, p.y), k) < far for k in near): continue
            q, q2 = OQ[j].interpolate(t), OQ[j].interpolate(t + 1); u = (p2.x - p.x, p2.y - p.y); v = (q2.x - q.x, q2.y - q.y); c = u[0] * v[0] + u[1] * v[1]
            if abs(c) < .93: continue
            d = (q.y - p.y) * u[0] - (q.x - p.x) * u[1]; r = d > 0; m = (e['hr'] if r else e['hl']) + (f['hl'] if r == (c > 0) else f['hr']) - abs(d)
            if m > .8: n += 2; at = at or p
            top = max(top, m)
        if n >= 20: bad('roads over one another', at.x, at.y, 'edges %d %d %s: %.1f m, for %d m' % (e['k'], f['k'], e['name'], top, n))
# ---- a marking with a hook in it
for m_ in J['mk']:
    if m_[0] in (0, 3, 6, 8) and m_[1] >= 0:
        for a_, b_, c_ in zip(m_[3], m_[3][1:], m_[3][2:]):
            if abs(RR.turn(a_, b_, c_)) > 20 and min(math.dist(a_, b_), math.dist(b_, c_)) > .3: bad('hook in a marking', b_[0], b_[1], '%.0f deg' % RR.turn(a_, b_, c_)); break
            if abs(RR.turn(a_, b_, c_)) > RR.LINE_BEND + 3 and min(math.dist(a_, b_), math.dist(b_, c_)) > .1: bad('corner in a line', b_[0], b_[1], '%.0f deg' % RR.turn(a_, b_, c_)); break
        if len(m_) < 5 and LineString(m_[3]).length < RR.LINE_MIN - .6: bad('crumb of a line', *m_[3][0], '%.1f m' % LineString(m_[3]).length)
# ---- 8c a marking over a marking (ROADS_RULES.md, 5): lines that cross or run into one another, a sign on a line, two signs of one lane too near
LO_ = {k for k, e in E.items() if e['lo']}; MM_ = [(m[0], LineString(m[3]), m[2], m[4] if len(m) > 4 else '', E.get(m[1], {}).get('mp')) for m in J['mk'] if m[0] in (0, 2, 3, 4) and len(m[3]) > 1 and m[1] not in LO_]; MT_ = STRtree([m[1] for m in MM_])
end_ = lambda p, l: min(p.distance(Point(l.coords[0])), p.distance(Point(l.coords[-1]))) < .45
for i, (kd, l, w, s, mp_) in enumerate(MM_):
    for j in MT_.query(l.buffer(9 if kd == 4 else .6)):
        if j == i or kd != 4 and (MM_[j][0] == 4 or j < i) or kd == 4 == MM_[j][0] and j < i: continue
        g = MM_[j][1]; k2 = MM_[j][0]; c = l.interpolate(.5, normalized=True)
        if kd == 4 and k2 != 4:
            if l.buffer(RR.SYM(s) + .2, cap_style=2).intersects(g): bad('sign on a line', c.x, c.y, '%s on a %s' % (s, KN[k2]))
        elif kd == 4:
            d = g.interpolate(.5, normalized=True); (x0, y0), (x1, y1) = l.coords[0], l.coords[-1]; n = l.length; u = ((x1 - x0) / n, (y1 - y0) / n); v = (d.x - c.x, d.y - c.y)
            if abs(v[0] * u[0] + v[1] * u[1]) < RR.SYM_GAP - .5 and abs(v[0] * u[1] - v[1] * u[0]) < 1.5: bad('signs of a lane too near', c.x, c.y, '%s and %s' % (s, MM_[j][3]))
        elif mp_ and MM_[j][4] and l.distance(g) > .15: pass      # (Dizengoff Center: the double white line between its two ways)
        elif l.buffer(.3, cap_style=2).intersection(g).length > 1.2: p = l.buffer(.3, cap_style=2).intersection(g).centroid; bad('line over a line', p.x, p.y, '%s and %s side by side' % (KN[kd], KN[k2]))
        elif l.crosses(g):
            x_ = l.intersection(g)
            for p in getattr(x_, 'geoms', [x_]):
                if p.geom_type == 'Point' and not (end_(p, l) and end_(p, g)): bad('line over a line', p.x, p.y, '%s and %s' % (KN[kd], KN[k2])); break
# ---- 8d a lane line that ends in the air, metres before the stop line it points at; a crumb of an island in the middle of a junction
SL_ = [m[1] for m in MM_ if m[0] == 2]; ST_ = STRtree(SL_); on_ = shapely.unary_union(ROAD).buffer(-.12); shapely.prepare(on_); in_ = {tuple(m[3][0]) for m in J['mk'] if m[1] < 0 or m[0] == 0 and survey.inside(*m[3][0])}
for kd, l, w, s, mp_ in MM_:
    if kd not in (0, 3) or l.coords[0] in in_: continue
    for c in (l.coords[::-1], l.coords[:]):
        q = LineString(c); p0, p1 = q.interpolate(max(0, q.length - 2)), Point(c[-1]); d = p0.distance(p1)
        if d < .5: continue
        u = ((p1.x - p0.x) / d, (p1.y - p0.y) / d); ray = LineString([c[-1], (p1.x + u[0] * (RR.STOP_REACH - .3), p1.y + u[1] * (RR.STOP_REACH - .3))])
        for i in ST_.query(ray, predicate='intersects'):
            (x0, y0), (x1, y1) = SL_[i].coords[0], SL_[i].coords[-1]; t_ = SL_[i].intersection(ray)
            if t_.geom_type != 'Point' or t_.distance(p1) < 1.6 or SL_[i].length < 1.6 or abs((x1 - x0) * u[1] - (y1 - y0) * u[0]) / SL_[i].length < .72: continue
            g = LineString([c[-1], (t_.x - u[0] * .8, t_.y - u[1] * .8)])
            if on_.contains(g) and not len(XT.query(g, predicate='intersects')) and not any(clear_.distance(g) < .7 for clear_ in [MM_[j][1] for j in MT_.query(g.buffer(.7)) if MM_[j][1] is not l and MM_[j][0] != 4]): bad('a line short of its stop line', p1.x, p1.y, '%.1f m' % t_.distance(p1)); break
jm_ = set(J['P'].get('jn', [])); Xc_ = STRtree([g.centroid for g in XG])
for m in J['mk']:
    e = E.get(m[1])
    if m[0] not in (0, 3) or not e or e['lo'] or e['inJ'] or survey.inside(*m[3][0]): continue
    q = LineString(e['P']); c = LineString(m[3]).interpolate(.5, normalized=True); t = q.project(c); S = [q.project(XG[i].centroid) for i in XT.query(q, predicate='intersects')]
    if any(t < s and s - e['s0'] < RR.MOUTH and e['a'] in jm_ or t > s and e['s1'] - s < RR.MOUTH and e['b'] in jm_ for s in S): bad('a line past the crossing at a mouth', c.x, c.y, KN[m[0]])
def half_(a, b): dx, dy = b[0] - a[0], b[1] - a[1]; return abs(a[2] * b[2] + a[3] * b[3]) > .94 and abs(dx * a[2] + dy * a[3]) < RR.HALF[0] and a[5] - a[4] > 5 and b[5] - b[4] > 5 and abs(dx * a[3] - dy * a[2]) - (a[5] - a[4] + b[5] - b[4]) / 2 < RR.HALF[1]
ZL_ = list(zip(J['P'].get('zq', []), J['P'].get('xs', [])))
for a, s in ZL_:
    if not s and not survey.inside(*a[:2]) and any(o and math.dist(a[:2], b[:2]) < 30 and half_(a, b) for b, o in ZL_): bad('half a crossing without its lights', a[0], a[1], '')
dg_ = collections.Counter(n for e in E.values() for n in (e['a'], e['b'])); jn_ = STRtree([Point(J['n'][n][:2]) for n, c in dg_.items() if c > 2]); RC_ = [Point(x, z).buffer(r) for x, z, r in J['P'].get('rc', [])]
PI_ = [Polygon(i['p']) for i in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/paint/islands.json'))['islands']]
for p in J['P'].get('isl', []):
    h = Polygon(p); c = h.centroid
    if h.area > .5 * h.length ** 2 / 12.57 and len(jn_.query(h.buffer(21.5), predicate='intersects')) > 3 and not any(r.distance(h) < 14.5 for r in RC_) and not len(XT.query(h.buffer(6), predicate='intersects')) and not any(g.intersects(h) for g in PI_) and not survey.inside(c.x, c.y) and not any(math.dist(q, (c.x, c.y)) < 4 for q in RR.ISL_SEEN): bad('a crumb of an island in a junction', c.x, c.y, '%.0f m2' % h.area)
# ---- 9 a house on the road (one with a passage under it, base over 4 m, is none)
ASC = os.path.dirname(os.path.abspath(__file__)) + '/../../city/assets/tlv/'; HB = [LineString(e['P']).buffer(min(e['hl'], e['hr']) - .3, cap_style=2) for e in E.values() if e['type'] != 'service']; HT = STRtree(HB)
for f in sorted(__import__('glob').glob(ASC + 't_*.json.txt')) + [ASC + 'azt.json.txt']:
    T_ = json.load(open(f))
    for t in ([T_] if 'buildings' in T_ else map(json.loads, T_.values())):
        for b in t.get('buildings', []):
            if len(b['o']) < 3 or (b.get('base') or 0) > 4 or b.get('roofOnly'): continue
            g = Polygon([(x / 10, z / 10) for x, z in b['o']], [[(x / 10, z / 10) for x, z in h] for h in b.get('holes', [])]).buffer(0)
            for i in HT.query(g):
                q = g.intersection(HB[i])
                if q.area > 3 and not q.buffer(-.6).is_empty: bad('house on the road', q.centroid.x, q.centroid.y, '%s %.0f m2' % (b['id'], q.area)); break
tot = sum(map(len, F.values()))
for k in sorted(F, key=lambda k: -len(F[k])):
    print('%5d  %s' % (len(F[k]), k))
    for x in (F[k] if '-v' in sys.argv else F[k][:3]): print('          (%s, %s) %s' % x)
print('roads', len(E), 'markings', len(J['mk']), 'junctions', len(NJ), '| ERRORS', tot, '| %.0f s' % (time.time() - t0))
if '-o' in sys.argv: json.dump(F, open(sys.argv[sys.argv.index('-o') + 1], 'w'), ensure_ascii=False)
if '-t' not in sys.argv: json.dump(F, open(os.path.dirname(os.path.abspath(__file__)) + '/../../city/assets/tlv/roads_faults.json', 'w'), ensure_ascii=False)      # (for the game's ?roads=1)
if '--drop' in sys.argv:                           # (for the next build: roads_steps.py lays no crossing there)
    f_ = os.path.dirname(os.path.abspath(__file__)) + '/cross_drop.json'; o_ = json.load(open(f_)) if os.path.exists(f_) else []; PQ_ = STRtree([Point(q[:2]) for q in PIC['seen']])
    for k in ('crossing that ends on an island', 'crossing not joined to a pavement', 'crossing that stops short of its kerb', 'crooked kerb at a crossing', 'crossing that is not in the picture', 'two crossings side by side'):
        for x, z, _ in F.get(k, []):
            L_ = [y for y in ZR if math.dist(y[:2], (x, z)) < (14 if k[0] == 't' else 9)]
            if k[0] == 't': L_ = [max(sorted(L_, key=lambda y: math.dist(y[:2], (x, z)))[:2], key=lambda y: Point(y[:2]).distance(PQ_.geometries[PQ_.nearest(Point(y[:2]))]))] if L_ else []      # (of the two, the one farther from what is painted)
            else: L_ = sorted(L_, key=lambda y: math.dist(y[:2], (x, z)))[:1]
            for y in L_:
                if all(math.dist(y[:2], q) > 1 for q in o_): o_.append([round(y[0], 1), round(y[1], 1)])
    json.dump(o_, open(f_, 'w')); print('crossings to leave out', len(o_))
sys.exit(1 if tot else 0)

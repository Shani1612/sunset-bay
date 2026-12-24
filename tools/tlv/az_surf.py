"""The surface of the streets round Azrieli as one drawing: the asphalt of the junctions, the pavements, the kerbs, the traffic
islands and the dropped kerbs at the crossings, computed as shapes (no teeth, holes or overlaps where streets meet).
In: the game's own streets as it lays them out (raw-az-game.json, written by tools/test/az_dump.js: every edge's line, half-widths and
crossings), az.json.txt (the trench, the underpasses). Out: city/assets/tlv/azr.json.txt, drawn by azSurf() in city/index.html.
Run: python with shapely 2.1+ (tools/tlv/azrieli.py's own)."""
import base64, json, math, os, pickle, struct, sys, time
t0 = time.time()
import shapely
from shapely import wkb, STRtree, prepare, constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import substring, unary_union, linemerge
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, '../../city/assets/tlv')
G = json.load(open(os.path.join(D, 'raw-az-game.json'))); AZ = json.load(open(OUT + '/az.json.txt'))
Z0 = box(1080, -950, 2600, 1720); polys = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]
E = {e['k']: e for e in G['e']}; MAIN = ('primary', 'secondary'); SW_R = 5
X = lambda lon: (lon - 34.7741) * 111320 * math.cos(math.radians(32.0778)); Zl = lambda lat: (32.0778 - lat) * 110574
for e in E.values(): e['q'] = LineString([p[:2] for p in e['P']]); e['h'] = max(e['hl'], e['hr'])
def ext(q, a, b):                                  # (the line carried on straight, a at its start and b at its end)
    c = list(q.coords); u = lambda p, r, d: (p[0] + (p[0] - r[0]) * d / (math.dist(p, r) or 1), p[1] + (p[1] - r[1]) * d / (math.dist(p, r) or 1))
    return LineString([u(c[0], c[1], a)] * (a > 0) + c + [u(c[-1], c[-2], b)] * (b > 0))
def side(q, sg, w): return q.buffer(sg * w, cap_style=2, join_style=1, single_sided=True) if w > .01 else Polygon()       # (sg +1: the game's right)
def band(e, q=None, g=0): q = q or e['q']; return unary_union([side(q, 1, e['hr'] + g), side(q, -1, e['hl'] + g), q.buffer(.02, cap_style=2)]).buffer(.01)
flat = [e for e in E.values() if e['az'] and not e['lo']]; old = [e for e in E.values() if not e['az'] and not e['lo']]; low = [e for e in E.values() if e['lo']]
legs = {}
for e in E.values():
    if e['a'] == e['b']: continue
    for n in (e['a'], e['b']): legs.setdefault(n, []).append(e)
BA = {e['k']: band(e) for e in flat}; OLD = unary_union([band(e) for e in old] + [Polygon(j).buffer(0) for j in G['j'] if len(j) > 2])
fills = []
for e in low:                                      # (a ramp's first metres, level with the street)
    for at in ('a', 'b'):
        if G['y'].get(str(e[at]), 0) == 0: fills.append(band(e, substring(e['q'], 0, e['s0']) if at == 'a' else substring(e['q'], e['s1'], e['q'].length)))
def side_pt(q, s, o): a, b = q.interpolate(max(0, s - .3)), q.interpolate(min(q.length, s + .3)); l = math.dist((a.x, a.y), (b.x, b.y)) or 1; p = q.interpolate(s); return (p.x - (b.y - a.y) / l * o, p.y + (b.x - a.x) / l * o)
def out(e, n): return (lambda q, a: (q if a else LineString(list(q.coords)[::-1]), e['hr'] if a else e['hl'], e['hl'] if a else e['hr']))(e['q'], e['a'] == n)
tap = 0
for n, L in legs.items():                          # (where a street gets wider: its side runs out over some metres)
    F = [e for e in L if not e['lo'] and e['az']]
    for i, A in enumerate(F):
        for B in F[i + 1:]:
            (qa, ar, al), (qb, br, bl) = out(A, n), out(B, n); ua = side_pt(qa, 0, 0), qa.interpolate(min(4, qa.length)); ub = qb.interpolate(min(4, qb.length)); o_ = Point(G['n'][str(n)])
            v, w = (ua[1].x - o_.x, ua[1].y - o_.y), (ub.x - o_.x, ub.y - o_.y); c = (v[0] * w[0] + v[1] * w[1]) / ((math.hypot(*v) * math.hypot(*w)) or 1)
            if c > -.93: continue
            for wa, wb, sa, sb in ((ar, bl, 1, -1), (al, br, -1, 1)):
                if abs(wa - wb) < .3: continue
                q, nar, wide, sg = (qa, wa, wb, sa) if wa < wb else (qb, wb, wa, sb); ln_ = min(q.length * .9, 9 * (wide - nar)); k_ = 8; tap += 1
                fills.append(Polygon([side_pt(q, 0, sg * (nar - .1))] + [side_pt(q, 0, sg * wide)] + [side_pt(q, ln_ * t / k_, sg * (nar + (wide - nar) * (1 - (3 * (t / k_) ** 2 - 2 * (t / k_) ** 3)))) for t in range(1, k_ + 1)] + [side_pt(q, ln_ * t / k_, sg * (nar - .1)) for t in range(k_, 0, -1)]).buffer(0))
for n, L in legs.items():
    F = [e for e in L if not e['lo']]
    if len(F) < 2 or not any(e['az'] for e in F): continue
    p = Point(G['n'][str(n)]); mh = max(e['h'] for e in F); r = 6 if any(e['type'] in MAIN or e['type'] == 'tertiary' for e in F) else 4
    u = unary_union([band(e) for e in F]).intersection(p.buffer(mh + 26)); fills.append(u.buffer(r, join_style=1).buffer(-r, join_style=1).intersection(p.buffer(mh + r + 3)))
PG = lambda a: Polygon(a[0], a[1:]).buffer(0); LOT = unary_union([PG(a) for a in AZ.get('lot2', [])]); DRV = unary_union([PG(a) for a in AZ.get('drv', [])])
R0_ = unary_union(list(BA.values()) + fills)
DV = DRV.difference(R0_.buffer(-.5)); DV = unary_union([DV, unary_union([DRV, R0_]).buffer(3.5, join_style=1).buffer(-3.5, join_style=1).intersection(DRV.buffer(3.6)).difference(R0_)]) if not DRV.is_empty else DV      # (the ways into the car parks, their mouths rounded)
R = unary_union([R0_, DV, LOT]).buffer(.35, join_style=1).buffer(-.35, join_style=1)
def holes(R):                                      # (slivers between lanes: asphalt; the rest are islands or blocks)
    out = []
    for g in polys(R): out.append(Polygon(g.exterior, [h for h in g.interiors if not (Polygon(h).area < 6 or Polygon(h).buffer(-.55).is_empty)]))
    return unary_union(out)
RO = [Polygon(h) for g in polys(unary_union(list(BA.values())).buffer(.3).buffer(-.3)) for h in g.interiors]     # (a roundabout's middle stays)
RO = [h.buffer(-.8, join_style=1).buffer(.8, join_style=1) for h in RO if 12 < h.area < 1500 and h.area > .6 * h.length ** 2 / 12.57 and len([1 for n, L in legs.items() if Point(G['n'][str(n)]).distance(h) < 9]) >= 2]
R = holes(R.difference(unary_union(RO))).buffer(-.6, join_style=1).buffer(.6, join_style=1).simplify(.04); ALL = unary_union([R, OLD]); opened = unary_union([Polygon(c) for c in AZ['cut']] + [Polygon(AZ['trench'][0], AZ['trench'][1:])]).difference(unary_union([Polygon(d).buffer(.3) for d in AZ['deck']]))
dk = unary_union([Polygon(d) for d in AZ['deck']])
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'the islands')
# ---- the islands: the holes between carriageways
RB = R.buffer(1); prepare(RB); prepare(opened); et0 = STRtree([e['q'] for e in flat]); midJ = []; isl = []; cand = [Polygon(h) for g in polys(ALL) for h in g.interiors]; bld = STRtree([Point(b) for b in G['b']]) if G.get('b') else None
for h in cand:
    if not RB.intersects(h): continue
    # (the square in the middle of a junction of two dual carriageways: asphalt)
    if h.area < 300 and h.area > .62 * h.length ** 2 / 12.57 and not any(h.intersection(o).area > .5 * h.area for o in RO) and sum(Point(G['n'][str(n)]).distance(h) < 16 for n, L in legs.items() if len(L) > 2) > 3: midJ.append(h.buffer(.05)); continue
    thin = h.buffer(-6.5).is_empty or h.area < 450
    if thin and h.area < 6000 and h.intersection(opened).area < .2 * h.area and not (bld is not None and len(bld.query(h, predicate='contains'))): isl.append(h.buffer(-.02))
isl = unary_union(isl).difference(opened) if isl else Polygon()
isl0 = isl; isl = unary_union([g for g in polys(isl.buffer(-.65, join_style=1).buffer(.65, join_style=1).intersection(isl)) if g.area > 3])      # (no island's tail thinner than 1.3 m: asphalt)
midJ += [g.buffer(.06) for g in polys(isl0.difference(isl)) if g.area > .3]
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'the pavements')
# ---- the pavements
if midJ: R = unary_union([R] + midJ).simplify(.04); ALL = unary_union([ALL] + midJ).simplify(.02)
if '-v' in sys.argv: print('islands taken out', len(midJ), 'points', shapely.get_num_coordinates(R))
SB = []
for e in flat:
    q = ext(e['q'], 7 if len(legs[e['a']]) > 1 else 0, 7 if len(legs[e['b']]) > 1 else 0)
    for sg, s in ((1, e['sr']), (-1, e['sl'])):
        if s > .5: SB.append(side(q, sg, (e['hr'] if sg > 0 else e['hl']) + s))
SB.append(unary_union([LOT, DRV]).buffer(1.5, join_style=1))                                # (a path round each car park)
W = unary_union(SB).difference(unary_union([ALL, isl.buffer(.01), opened]))
W = W.buffer(1.2, join_style=1).buffer(-1.2, join_style=1).difference(unary_union([ALL, isl.buffer(.01), opened])).buffer(-.45, join_style=1).buffer(.45, join_style=1).intersection(Z0)
W = unary_union([g for g in polys(W.simplify(.04).difference(ALL)) if g.area > 4])
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'the crossings')
# ---- the crossings: a flush passage through an island, a dropped kerb on each side
XR = {}; XI = {}; passg = []; ramps = []; rampcut = []; AP = []
for i in range(8, 22):                             # (in squares, for speed)
    c_ = ALL.intersection(box(i * 125, -960, i * 125 + 125, 1730)); AP += [q for j in range(-8, 14) for q in polys(c_.intersection(box(i * 125, j * 125, i * 125 + 125, j * 125 + 125)))]
AT = STRtree(AP); prepare(isl); prepare(W)
def ray(p, d, mx=30):                              # (from a point on the asphalt out to its edge)
    l = LineString([p, (p[0] + d[0] * mx, p[1] + d[1] * mx)]); x = l.intersection(unary_union([AP[i] for i in AT.query(l)]))
    x = min(getattr(x, 'geoms', [x]), key=lambda g: g.distance(Point(p))) if not x.is_empty else None
    return x.length if x is not None and x.distance(Point(p)) < .05 else None
# (the real ones the game's streets can't hold: inside a junction, at a ramp's head)
RJ = json.load(open(OUT + '/roads.json.txt')); CW = [LineString([(X(a), Zl(b)) for a, b in wkb.loads(r['geometry']).coords]) for r in pickle.load(open(D + '/raw-az-segment.pkl', 'rb')) if r.get('subclass') == 'crosswalk']; MORE = []; prepare(R)
for c in RJ['crossings']:
    e = E.get(c['e'])
    if not e or c['k'] == 'unmarked' or not (e['az'] or RJ['edges'][c['e']].get('sf')) or any(x['e'] == c['e'] and abs((x['s0'] + x['s1']) / 2 - c['s']) < 5 for x in G['x']): continue
    p = e['q'].interpolate(c['s'])
    if not R.contains(p) or opened.contains(p) and not any(Polygon(d).contains(p) for d in AZ['deck']): continue
    l = next((l for l in CW if l.distance(p) < 1.5), None); q0, q1 = side_pt(e['q'], c['s'], 0), side_pt(e['q'], c['s'], 1); v = (q1[0] - q0[0], q1[1] - q0[1])
    if l:                                          # (along the surveyed crossing itself)
        t = l.project(p); a, b = l.interpolate(max(0, t - 1)), l.interpolate(min(l.length, t + 1)); m = math.dist((a.x, a.y), (b.x, b.y)); w = ((b.x - a.x) / m, (b.y - a.y) / m); g_ = w[0] * v[0] + w[1] * v[1]
        if abs(g_) > .5: v = w if g_ > 0 else (-w[0], -w[1])
    W_ = 4 if e['type'] in MAIN or e['type'] == 'tertiary' or 'link' in e['type'] else 3; MORE.append(dict(e=c['e'], s0=0, W=W_, zq=1, p=(p.x, p.y), u=(v[1], -v[0]), sig=c['k'] == 'signals'))
ZQ = []; ZX = []; HID = set(); LQ = []
rect = lambda c, u, h, w: Polygon([(c[0] + u[0] * i * w / 2 - u[1] * j * h, c[1] + u[1] * i * w / 2 + u[0] * j * h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
# (the surveyed crossings that have a line: from kerb to kerb along it, whatever streets it goes over)
RUN = []
for l in CW:                                       # (cut at its corners)
    c = list(l.coords); run = [c[0], c[1]]
    for q in c[2:]:
        a, b = run[0], run[-1]; t = math.atan2(q[1] - b[1], q[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])
        if abs(math.sin(t / 2)) > .13: RUN.append(LineString(run)); run = [b, q]
        else: run.append(q)
    RUN.append(LineString(run))
RUN = [LineString([l.coords[0], l.coords[-1]]) for l in RUN if l.length > 3.5]
for l in RUN:
    if not len(AT.query(l)): continue
    a, b = l.coords[0], l.coords[-1]; m = math.dist(a, b)
    w = ((b[0] - a[0]) / m, (b[1] - a[1]) / m); x_ = ext(LineString([a, b]), 4, 4); x_ = x_.intersection(unary_union([AP[i] for i in AT.query(x_)]))
    for g in getattr(x_, 'geoms', [x_]):
        if g.geom_type != 'LineString' or g.length < 2.4 or g.intersection(l).length < 1.5: continue
        f = lambda t: min(max(t, -.8), m + .8)      # (an end in mid-asphalt: where the survey ends it)
        t0_, t1_ = [(q[0] - a[0]) * w[0] + (q[1] - a[1]) * w[1] for q in (g.coords[0], g.coords[-1])]; t0_ = f(t0_) if abs(t0_ + 4) < .05 else t0_; t1_ = f(t1_) if abs(t1_ - m - 4) < .05 else t1_
        g = LineString([(a[0] + w[0] * t, a[1] + w[1] * t) for t in (t0_, t1_)]); c = g.interpolate(.5, normalized=True)
        if RB.contains(c) is False: continue
        c = (c.x, c.y); u = (w[1], -w[0]); h = g.length / 2; me = rect(c, u, h, 4)
        if any(q.intersection(me).area > 2 for q in ZX) or opened.intersects(Point(c)) and not dk.contains(Point(c)): continue
        ZX.append(me); LQ.append(me); ZQ.append([round(v, 3) for v in (*c, *u, -h, h, 4)]); ends = []
        for sg in (1, -1):                         # (its kerbs dropped, or a way through the island)
            pt = lambda k, o: (c[0] + u[0] * k * 2 + w[0] * sg * (h + o), c[1] + u[1] * k * 2 + w[1] * sg * (h + o)); md = Point(pt(0, .6))
            if isl.contains(md):
                st = [q for q in polys(Polygon([pt(-1, -1.5), pt(1, -1.5), pt(1, 40), pt(-1, 40)]).intersection(isl)) if q.distance(md) < .1]
                if st and st[0].length < 90: passg.append(st[0])
            elif W.contains(md):
                T = [ray((pt(k * .9, -1)), (w[0] * sg, w[1] * sg)) for k in (-1, 1)]
                if None in T or max(T) > 5: continue
                q = lambda i, o: (lambda p: (p[0] + w[0] * sg * (T[i] + o), p[1] + w[1] * sg * (T[i] + o)))(pt((-1, 1)[i] * .9, -1))
                ramps.append([q(0, 0), q(1, 0), q(1, 1.15), q(0, 1.15)]); rampcut.append(Polygon([q(0, -.4), q(1, -.4), q(1, 1.15), q(0, 1.15)]))
LU = unary_union(LQ) if LQ else Polygon(); prepare(LU); GX = []
for x in G['x']:
    e = E.get(x['e'])
    if not e or e['lo']: continue
    q = substring(e['q'], x['s0'], x['s1']).buffer(min(e['hl'], e['hr']) - .3, cap_style=2)
    if LU.intersection(q).area > .2 * q.area: HID.add('%d|%d' % (x['e'], round(x['s0'] * 10)))
    else: ZX.append(q); GX.append(x)
for x in GX + MORE:
    e = E.get(x['e'])
    if not e or not x.get('zq') and (e['lo'] or not e['az'] and not RJ['edges'][x['e']].get('sf')): continue
    if x.get('zq'): u = x['u']; a, b = (Point(x['p'][0] + u[0] * k * x['W'] / 2, x['p'][1] + u[1] * k * x['W'] / 2) for k in (-1, 1)); TT = {}
    else: a, b = e['q'].interpolate(x['s0']), e['q'].interpolate(x['s1']); u = ((b.x - a.x) / x['W'], (b.y - a.y) / x['W'])
    for sg in (1, -1):
        d = (-u[1] * sg, u[0] * sg); T = []
        for p, k in ((a, .2), (b, -.2)):
            o = (p.x + u[0] * k, p.y + u[1] * k); l = ray(o, d)
            if l is None: T = None; break
            T.append((o, l))
        if not T: continue
        hh = e['hr'] if sg > 0 else e['hl']
        if x.get('zq'):
            TT[sg] = min(l for _, l in T) if max(l for _, l in T) < 24 else hh
            if max(l for _, l in T) >= 24: continue
        else: XR.setdefault('%d|%d' % (x['e'], round(x['s0'] * 10)), {})[sg] = [(o, l if l < hh + 4.5 else hh + .1) for o, l in T]
        pt = lambda i, m: (T[i][0][0] + d[0] * (T[i][1] + m), T[i][0][1] + d[1] * (T[i][1] + m)); mid = ((pt(0, .6)[0] + pt(1, .6)[0]) / 2, (pt(0, .6)[1] + pt(1, .6)[1]) / 2)
        if not x.get('zq'): XI['%d|%d|%d' % (x['e'], round(x['s0'] * 10), sg)] = isl.contains(Point(mid))
        if isl.contains(Point(mid)):
            strip = Polygon([pt(0, -1.5), pt(1, -1.5), pt(1, 40), pt(0, 40)]).intersection(isl); strip = [g for g in polys(strip) if g.distance(Point(mid)) < .1]
            if strip and strip[0].length < 90: passg.append(strip[0])
        elif W.contains(Point(mid)) and abs(T[0][1] - T[1][1]) < 3.4:
            D1 = 1.15 if W.contains(Point((pt(0, 1.6)[0] + pt(1, 1.6)[0]) / 2, (pt(0, 1.6)[1] + pt(1, 1.6)[1]) / 2)) else .7
            ramps.append([pt(0, 0), pt(1, 0), pt(1, D1), pt(0, D1)]); rampcut.append(Polygon([pt(0, -.4), pt(1, -.4), pt(1, D1), pt(0, D1)]))
    if x.get('zq') and len(TT) == 2:
        k_ = (TT[1] - TT[-1]) / 2; d = (-u[1], u[0]); c_ = (x['p'][0] + d[0] * k_, x['p'][1] + d[1] * k_); h_ = (TT[1] + TT[-1]) / 2
        me = rect(c_, u, h_, x['W']); ot = [q for q in ZX if q.intersects(me) and q.intersection(me).area > 1.5]
        if h_ > 1.2 and not ot: ZX.append(me); ZQ.append([round(v, 3) for v in (*c_, *u, -h_, h_, x['W'])])
PS = unary_union(passg); I = isl.difference(PS).buffer(-.25, join_style=1).buffer(.25, join_style=1); W = W.difference(unary_union(rampcut))
I = unary_union([g for g in polys(I) if g.area > 1.2]); rest = isl.difference(I).difference(PS)      # (an island's crumbs: asphalt)
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'grass')
# ---- grass on the wide islands (paved by a crossing, on a bridge and where narrow), a kerb stone round it
grass = []
for g in polys(I):
    if g.intersection(dk.buffer(1)).area > .15 * g.area or g.buffer(-1.05).is_empty: continue
    q = g.buffer(-.3).difference(PS.buffer(1.6)).buffer(-.5, join_style=1).buffer(.5, join_style=1); grass += [a for a in polys(q) if a.area > 5]
GR = unary_union(grass); IP = I.difference(GR)
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'the kerbs')
# ---- the kerbs, each a line with the pavement on its right: 'k' plain stone, 'rw' red-white
jn = [Point(G['n'][str(n)]) for n, L in legs.items() if len([e for e in L if not e['lo']]) >= 3]; jt = STRtree(jn); et = STRtree([e['q'] for e in flat]); kerb = []
face = unary_union([ALL, PS, rest]).buffer(.07); inI = I.buffer(.05); LK = LOT.buffer(1); prepare(LK); prepare(face); prepare(inI)
for g in polys(W) + polys(I):
    for rg, hole in [(g.exterior, False)] + [(h, True) for h in g.interiors]:
        c = list(rg.coords); ccw = rg.is_ccw
        if ccw != hole: c = c[::-1]                # (clockwise outside, the other way round a hole: the inside on one hand)
        ln = LineString(c).segmentize(6).coords; run = None; kd = None
        for p, q in zip(ln, ln[1:]):
            m = Point((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); on = face.contains(m)
            e = flat[et.nearest(m)] if on else None; island = inI.contains(m)
            k = None if not on else 'k' if island or LK.contains(m) or e['type'] in MAIN or 'קפלן' in (e['name'] or '') or 'מוזס' in (e['name'] or '') else 'rw' if e['type'] == 'tertiary' or jn[jt.nearest(m)].distance(m) < 17 else 'k'
            if k != kd:
                if run and kd: kerb.append([kd, run])
                run = [p]; kd = k
            if k: run.append(q)
        if run and kd and len(run) > 1: kerb.append([kd, run])
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'the asphalt')
# ---- the asphalt that no street's own band covers
gb = unary_union([band(e, substring(e['q'], e['s0'], e['s1']), -.2) for e in flat if not e['inJ'] and e['s1'] - e['s0'] > .1])
Jc = []; WI = unary_union([W, I]); gb = gb.simplify(.01)
for i in range(4, 11):                             # (in squares, for speed)
    b_ = box(i * 250, -960, i * 250 + 250, 1730); cl = lambda g: shapely.clip_by_rect(g, *b_.bounds); col = [cl(g) for g in (R, rest, gb, WI)]
    for j in range(-4, 7):
        q = (i * 250, j * 250, i * 250 + 250, j * 250 + 250); a, r_, g_, w_ = [shapely.clip_by_rect(g, *q).buffer(0) for g in col]
        if not a.is_empty: Jc.append(unary_union([a, r_.buffer(.03)]).difference(g_).difference(w_.buffer(-.05)).buffer(-.004).buffer(.004))
J = Jc
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'out')
# ---- out, cut in squares of 125 m
r2 = lambda v: round(v, 2); ring = lambda c: [[r2(x), r2(y)] for x, y in list(c.coords)[:-1]]
def tiles(g):
    o = []
    for i in range(8, 21):
        c_ = (g if isinstance(g, list) else [g])
        c_ = unary_union([shapely.clip_by_rect(q, i * 125, -960, i * 125 + 125, 1730).buffer(0) for q in c_])
        for j in range(-8, 14):
            T = []
            for q in polys(c_.intersection(box(i * 125, j * 125, i * 125 + 125, j * 125 + 125))):
                q = q.simplify(.015)
                if q.area > .05: T += [t.exterior.coords[:3] for t in constrained_delaunay_triangles(q).geoms]
            if not T: continue
            cx, cz = i * 125 + 62, j * 125 + 62; V = {}; X = []
            for t in T:
                k = [V.setdefault((round((x - cx) * 100), round((y - cz) * 100)), len(V)) for x, y in t]
                if len(set(k)) == 3: X += k
            b64 = lambda f, l: base64.b64encode(struct.pack('<%d%s' % (len(l), f), *l)).decode()
            o.append([cx, cz, b64('h', [v for p in V for v in p]), b64('H', X)])
    return o
# ---- each crossing's reach from kerb to kerb, and its stop lines' (offsets from the street's line, right positive)
XO = {}; ZT = STRtree(ZX)
for x in G['x']:
    k = '%d|%d' % (x['e'], round(x['s0'] * 10)); T = XR.get(k); e = E.get(x['e'])
    if k in HID and e: T = {sg: [(None, e['hr'] if sg > 0 else e['hl'])] * 2 for sg in (1, -1)}
    if not T or 1 not in T or -1 not in T: continue
    f = lambda sg: (sum(l for _, l in T[sg]) / 2 if XI.get(k + '|%d' % sg) else max(l for _, l in T[sg])); o = [round(-f(-1), 2), round(f(1), 2)]
    for S in (x['s0'] - 1.75, x['s1'] + 1.75):
        q = None
        if 0 < S < e['q'].length:
            a, b = side_pt(e['q'], S, 0), side_pt(e['q'], S, 1); d = (b[0] - a[0], b[1] - a[1]); l1, l2 = ray(a, d), ray(a, (-d[0], -d[1])); q = (min(l1, e['hr'] + 3), min(l2, e['hl'] + 3)) if l1 and l2 else None
        o += [round(-q[1], 2), round(q[0], 2)] if q else [0, 0]
    fl_ = 7 if k in HID else 0                     # (1: its stripes are zq's; 2 and 4: no stop line there, it would lie on a crossing)
    for S, bit, i in ((x['s0'] - 1.75, 2, 2), (x['s1'] + 1.75, 4, 4)):
        if not 0 < S < e['q'].length: fl_ |= bit; continue
        a, b = side_pt(e['q'], S, o[i] or -e['hl'] + .3), side_pt(e['q'], S, o[i + 1] or e['hr'] - .3); q = LineString([a, b]).buffer(.3, cap_style=2)
        if any(ZX[int(i)].intersection(q).area > .15 for i in ZT.query(q)): fl_ |= bit
    XO[k] = o + ([fl_] if fl_ else [])
# ---- the stop lines before the surveyed crossings with lights: square to each street, 1.5 m back, across the lanes coming to it
SGP = [Point(E[c['e']]['q'].interpolate(c['s'])) for c in RJ['crossings'] if c['k'] == 'signals' and c['e'] in E]; SGT = STRtree(SGP); ZS = []; ZSQ = []
for me, z in zip(LQ, [z for z in ZQ if len(z) == 7][:len(LQ)]):
    if not len(SGT.query(me, predicate='intersects')): continue
    l = LineString([(z[0] - z[3] * h, z[1] + z[2] * h) for h in (z[4], z[5])])
    for e in list(flat) + [e for e in low if G['y'].get(str(e['a']), 0) == 0 or G['y'].get(str(e['b']), 0) == 0]:
        if not e['q'].intersects(l): continue
        g = e['q'].intersection(l); g = min(getattr(g, 'geoms', [g]), key=lambda t: t.distance(Point(z[:2]))); s = e['q'].project(Point(g.coords[0]))
        a, b = side_pt(e['q'], s, 0), side_pt(e['q'], s, 1); t = (b[1] - a[1], a[0] - b[0]); c_ = t[0] * z[2] + t[1] * z[3]      # (t: the street's way; its angle to the crossing's)
        if abs(c_) < .8: continue
        for way in ((1,) if e.get('one') else (1, -1)):
            k = -way * (1 if c_ > 0 else -1) * 3.75; f = LineString([(x + z[2] * k, y + z[3] * k) for x, y in l.coords]); q_ = substring(e['q'], max(0, s - 14), min(e['q'].length, s + 14))
            hb = (side(q_, 1, e['hr'] - .2).union(side(q_, -1, e['hl'] - .2)) if e.get('one') else side(q_, way, (e['hr'] if way > 0 else e['hl']) - .2).difference(q_.buffer(.2))).buffer(.01)
            f = f.intersection(hb); f = max(getattr(f, 'geoms', [f]), key=lambda g: g.length)
            if f.length < 2.2: continue
            q = f.buffer(.25, cap_style=2)
            if any(ZX[int(i)].intersection(q).area > .05 for i in ZT.query(q)) or R.intersection(q).area < .93 * q.area or any(o.intersects(q) for o in ZSQ): continue
            (x0, y0), (x1, y1) = f.coords[0], f.coords[-1]; ZSQ.append(q); ZS.append([round(v, 2) for i_, o in ((0, -.25), (1, -.25), (1, .25), (0, .25)) for v in ((x1 if i_ else x0) + z[2] * o, (y1 if i_ else y0) + z[3] * o)])
print('stop lines', len(ZS), 'of', len(LQ))
# ---- the palms along the grass islands: on the middle, every 9 m
palm = []; prepare(GR)
for e in sorted(flat, key=lambda e: e['k']):
    if e['inJ']: continue
    S = e['s0'] + 4
    while S < e['s1'] - 3:
        for sg in (1, -1):
            a, b = side_pt(e['q'], S, 0), side_pt(e['q'], S, sg); l = LineString([a, (a[0] + (b[0] - a[0]) * 30, a[1] + (b[1] - a[1]) * 30)]); h_ = l.intersection(GR)
            if h_.is_empty: continue
            g_ = min(getattr(h_, 'geoms', [h_]), key=lambda g: g.distance(Point(a)))
            if g_.length < 1 or g_.distance(Point(a)) > (e['hr'] if sg > 0 else e['hl']) + 4: continue
            m = g_.interpolate(.5, normalized=True)
            if GR.contains(m.buffer(.45)) and all(math.dist(p, (m.x, m.y)) > 8 for p in palm): palm.append((round(m.x, 1), round(m.y, 1)))
        S += 9
print('tapers', tap, 'palms', len(palm), 'reach', len(XO), 'mid squares', len(midJ))
O = dict(attribution='© OpenStreetMap contributors (ODbL)', road=tiles(J), walk=tiles(W), isw=tiles(IP), xo=XO, palm=palm, zq=ZQ, zs=ZS, grass=tiles(GR), flush=tiles(PS), kerb=[[k, (lambda c: [round(v * 100) for v in c[0]] + [round(b * 100) - round(a * 100) for p, q in zip(c, c[1:]) for a, b in zip(p, q)])(list(LineString(c).simplify(.012).coords))] for k, c in kerb if len(c) > 1],
         ramp=[[r2(v) for p in q for v in p] for q in ramps], isl=[ring(g.exterior) for g in polys(GR)])
json.dump(O, open(OUT + '/azr.json.txt', 'w'), ensure_ascii=False, separators=(',', ':'))
print(round(time.time() - t0), {k: len(v) for k, v in O.items() if k != 'attribution'}, 'islands', len(polys(I)), 'asphalt', round(R.area), 'pavement', round(W.area), 'size', os.path.getsize(OUT + '/azr.json.txt'))
if len(sys.argv) > 5:                              # (a picture of it, x0 z0 x1 z1 out.png)
    from PIL import Image, ImageDraw
    x0, z0, x1, z1 = map(float, sys.argv[1:5]); s = 1500 / (x1 - x0); im = Image.new('RGB', (1500, int((z1 - z0) * s)), (170, 160, 140)); d = ImageDraw.Draw(im); f = lambda c: [((x - x0) * s, (y - z0) * s) for x, y in c]
    for g_, col in ((opened, (60, 70, 90)), (OLD, (95, 95, 100)), (R, (50, 50, 52)), (W, (205, 200, 190)), (I, (225, 215, 180)), (GR, (90, 140, 60)), (PS, (150, 150, 200))):
        for q in polys(g_):
            t = Image.new('1', im.size); td = ImageDraw.Draw(t); td.polygon(f(q.exterior.coords), 1); [td.polygon(f(h.coords), 0) for h in q.interiors]; im.paste(col, (0, 0), t)
    for q in ramps: d.polygon(f(q), (240, 120, 200))
    for k, c in kerb: d.line(f(c), (220, 30, 30) if k == 'rw' else (250, 250, 250), 2)
    im.save(sys.argv[5])

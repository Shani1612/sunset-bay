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
RJ = json.load(open(OUT + '/roads.json.txt')); legs = {}      # (raw-az-bl.json: the houses, by azrieli.py)
BL = unary_union([Polygon(a).buffer(0) for a in json.load(open(os.path.join(D, 'raw-az-bl.json'))) if len(a) > 3])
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
RO = [h.buffer(-.8, join_style=1).buffer(.8, join_style=1) for h in RO if 12 < h.area < 1500 and h.area > (.86 if h.area < 120 else .6) * h.length ** 2 / 12.57 and len([1 for n, L in legs.items() if Point(G['n'][str(n)]).distance(h) < 9]) >= 2]
R = holes(R.difference(unary_union(RO))).buffer(-.6, join_style=1).buffer(.6, join_style=1).simplify(.04); ALL = unary_union([R, OLD]); opened = unary_union([Polygon(c) for c in AZ['cut']] + [Polygon(AZ['trench'][0], AZ['trench'][1:])]).difference(unary_union([Polygon(d).buffer(.3) for d in AZ['deck']]))
dk = unary_union([Polygon(d) for d in AZ['deck']])
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'the islands')
# ---- the islands: the holes between carriageways
RB = R.buffer(1); prepare(RB); prepare(opened); et0 = STRtree([e['q'] for e in flat]); midJ = []; isl = []; cand = [Polygon(h) for g in polys(ALL) for h in g.interiors]; BP = STRtree([g.representative_point() for g in polys(BL)]); jn3 = [Point(G['n'][str(n)]) for n, L in legs.items() if len(L) > 2]
zc = shapely.clip_by_rect(ALL, *Z0.bounds); cand += [g for g in polys(zc.buffer(1.7).buffer(-1.7).difference(ALL.buffer(.01))) if g.area > 5 and RB.intersects(g) and not any(g.within(h) for h in cand)]      # (a narrow strip between two carriageways, open at its end)
for h in cand:
    if not RB.intersects(h): continue
    # (the square in the middle of a junction of two dual carriageways: asphalt)
    if h.area < 300 and h.area > .62 * h.length ** 2 / 12.57 and not any(h.intersection(o).area > .5 * h.area for o in RO) and sum(Point(G['n'][str(n)]).distance(h) < 16 for n, L in legs.items() if len(L) > 2) > 3: midJ.append(h.buffer(.05)); continue
    if 1 < h.area < 150 and h.area > .5 * h.length ** 2 / 12.57 and sum(p.distance(h) < 22 for p in jn3) >= 3 and len({leg['name'] for n, L in legs.items() if len(L) > 2 and Point(G['n'][str(n)]).distance(h) < 22 for leg in L if leg['name']}) > 1 and not any(h.intersection(o).area > .5 * h.area for o in RO): midJ.append(h.buffer(.05)); continue
    for h in ([h] if h.intersection(opened).area < .01 * h.area else polys(h.difference(opened.buffer(.25)))):      # (beside an underpass: what is left of it)
        if (h.buffer(-6.5).is_empty or h.area < 450) and h.area < 6000 and not len(BP.query(h, predicate='contains')): isl.append(h.buffer(-.02))
isl = unary_union(isl).difference(opened) if isl else Polygon()
isl0 = isl; isl = unary_union([g for g in polys(isl.buffer(-.65, join_style=1).buffer(.65, join_style=1).intersection(isl)) if g.area > (3 if not g.buffer(-.95).is_empty else 60)])      # (no island's tail thinner than 1.3 m: asphalt)
midJ += [g.buffer(.06) for g in polys(isl0.difference(isl)) if g.area > .3]
J3 = unary_union([p.buffer(17) for p in jn3])      # (a notch or a tongue of pavement between two lanes at a junction: asphalt)
midJ += [g.buffer(.06) for g in polys(R.buffer(1.7, join_style=1).buffer(-1.7, join_style=1).difference(unary_union([ALL.buffer(.01), isl.buffer(.4)])).intersection(J3)) if 1.5 < g.area < 45 and not opened.intersects(g)]
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'the pavements')
# ---- the pavements
if midJ: R = unary_union([R] + midJ).simplify(.04); ALL = unary_union([ALL] + midJ).simplify(.02)
if '-v' in sys.argv: print('islands taken out', len(midJ), 'points', shapely.get_num_coordinates(R))
SB = []
for e in flat:
    q = ext(e['q'], 7 if len(legs[e['a']]) > 1 else 0, 7 if len(legs[e['b']]) > 1 else 0)
    for sg, s in ((1, e['sr']), (-1, e['sl'])):
        if s > .5: SB.append(side(q, sg, (e['hr'] if sg > 0 else e['hl']) + s))
for n, L in legs.items():                          # (a street that ends: the pavement goes round its end)
    if len(L) == 1 and len(RJ['nodes'][int(n)]['e']) == 1 and L[0]['az'] and not L[0]['lo']:
        e = L[0]; at = e['a'] == n; s_ = max(e['sr'], e['sl'], 1.5); q = ext(e['q'], s_ if at else 0, 0 if at else s_); q = substring(q, 0, s_ + .5) if at else substring(q, q.length - s_ - .5, q.length)
        SB.append(unary_union([side(q, 1, e['hr'] + e['sr']), side(q, -1, e['hl'] + e['sl'])]))
SB.append(unary_union([LOT, DRV]).buffer(1.5, join_style=1))                                # (a path round each car park)
W = unary_union(SB).difference(unary_union([ALL, isl.buffer(.01), opened]))
W = W.buffer(1.2, join_style=1).buffer(-1.2, join_style=1).difference(unary_union([ALL, isl.buffer(.01), opened])).buffer(-.45, join_style=1).buffer(.45, join_style=1).intersection(Z0)
W = unary_union([Polygon(g.exterior, [h for h in g.interiors if Polygon(h).area > 90 or len(BP.query(Polygon(h), predicate='contains'))]) for g in polys(W.buffer(1.3).buffer(-1.3))]).difference(unary_union([ALL, isl.buffer(.01), opened, BL.buffer(.02)])).buffer(-.4, join_style=1).buffer(.4, join_style=1)      # (no crumbs of earth in it, and round the houses)
W = unary_union([g for g in polys(W.simplify(.04).difference(ALL)) if g.area > 12])
# (at a junction the pavement goes on round the corner: a gap between two of its ends is closed along the kerb)
J4 = unary_union([p.buffer(24) for p in jn3 if not opened.buffer(1).contains(p) and W.distance(p) < 24]); st_ = R.buffer(2.6, join_style=1).difference(unary_union([ALL, isl.buffer(.7), opened.buffer(.6), W, BL.buffer(.02)])).intersection(J4).intersection(Z0)
gap = [g for g in polys(st_.buffer(-.4, join_style=1).buffer(.42, join_style=1)) if g.area > 3 and (lambda t: t.length > 2 or t.area > .02)(g.buffer(.15).intersection(W))]
if gap: W = unary_union([W] + gap).buffer(.3, join_style=1).buffer(-.7, join_style=1).buffer(.4, join_style=1).difference(unary_union([ALL, isl.buffer(.01), opened, BL.buffer(.02)])); W = unary_union([g for g in polys(W.simplify(.04).difference(ALL)) if g.area > 12])
if '-v' in sys.argv: print('pavement gaps closed', len(gap), round(sum(g.area for g in gap)))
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
CW = [LineString([(X(a), Zl(b)) for a, b in wkb.loads(r['geometry']).coords]) for r in pickle.load(open(D + '/raw-az-segment.pkl', 'rb')) if r.get('subclass') == 'crosswalk']; MORE = []; prepare(R)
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
# (every crossing round here is laid by one rule: straight, from kerb to kerb (a pavement or an island at each end), clear of every
# other crossing. One that can't be so where the survey has it is turned or moved a little; if that fails too, it is left out)
RUN = []
for l in CW:                                       # (a surveyed line cut at its corners)
    c = list(l.coords); run = [c[0], c[1]]
    for q in c[2:]:
        a, b = run[0], run[-1]; t = math.atan2(q[1] - b[1], q[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])
        if abs(math.sin(t / 2)) > .13: RUN.append(LineString(run)); run = [b, q]
        else: run.append(q)
    RUN.append(LineString(run))
RUN = [LineString([l.coords[0], l.coords[-1]]) for l in RUN if l.length > 3.5]
SGP = [Point(E[c['e']]['q'].interpolate(c['s'])) for c in RJ['crossings'] if c['k'] == 'signals' and c['e'] in E]; SGT = STRtree(SGP)
KB = unary_union([W, isl]); prepare(KB); WY = [(e, side(e['q'], 1, e['hr']).union(side(e['q'], -1, e['hl']))) for e in flat + old]; WT = STRtree([b for _, b in WY]); FL = {}; XW = {}
def fit(c, w, W_, far=1., own=None):               # (the best crossing near c along w: centre, across, half length)
    loc = unary_union([AP[i] for i in AT.query(Point(c).buffer(44))]).intersection(Point(c).buffer(44)); prepare(loc); best = None; k0 = math.atan2(w[1], w[0]); near = [z for z in ZX if z.distance(Point(c)) < 40]
    ways = [(e['q'], b) for e, b in (WY[i] for i in WT.query(Point(c).buffer(9)))]; T = [(abs(d) * .22 + abs(m) * 1., d, m) for d in range(-40, 41, 5) for m in (0, -1.5, 1.5, -3, 3, -4.5, 4.5, -6, 6, -8, 8) if abs(m) <= 8 * far and abs(d) <= 40 * far]
    for pen, d, m in sorted(T):
        if best and pen > best[0] - 4: break
        t = k0 + math.radians(d); v = (math.cos(t), math.sin(t)); u = (v[1], -v[0]); o = (c[0] + math.sin(k0) * m, c[1] - math.cos(k0) * m)
        if not loc.contains(Point(o)): continue
        L = []; P_ = [(o[0] + u[0] * k * W_ / 2, o[1] + u[1] * k * W_ / 2) for k in (-.96, 0, .96)]
        for sg in (1, -1):
            for q in P_:
                x = LineString([q, (q[0] + v[0] * sg * 36, q[1] + v[1] * sg * 36)]).intersection(loc); x = min(getattr(x, 'geoms', [x]), key=lambda g: g.distance(Point(q))) if not x.is_empty else None
                if x is None or x.distance(Point(q)) > .05 or x.length > 35 or not KB.contains(Point(q[0] + v[0] * sg * (x.length + .5), q[1] + v[1] * sg * (x.length + .5))): L = None; break
                L.append(x.length)
            if L is None: break
        if L is None: continue
        a, b = L[:3], L[3:]; sk = max(max(a) - min(a), max(b) - min(b))
        if sk > .8 * W_: continue
        hi, lo = min(a) + min(.3, sk / 3), -min(b) - min(.3, sk / 3); ln = hi - lo
        if not 2.6 < ln < 32: continue
        k = (hi + lo) / 2; q = (o[0] + v[0] * k, o[1] + v[1] * k); cost = pen + ln + sk * 1.5
        if best and cost >= best[0]: continue
        me = rect(q, u, ln / 2, W_); mb = me.buffer(.9, join_style=2)
        if any(z.intersects(mb) for z in near) or me.intersects(opened) and me.difference(dk).intersects(opened): continue
        al = [abs(v[0] * (y.x - x.x) + v[1] * (y.y - x.y)) / (math.dist((x.x, x.y), (y.x, y.y)) or 1) for g, b_ in ways if b_.intersects(me) for s_ in [g.project(Point(q))] for x, y in [(g.interpolate(max(0, s_ - 1)), g.interpolate(min(g.length, s_ + 1)))]]
        if al and min(al) > .62: continue          # (along the street, not over it)
        best = (cost, q, u, v, ln / 2, me)
    return best
def same(me, u, W_=4):                             # (one like it is there already, side by side)
    return any(abs(u[0] * z[2] + u[1] * z[3]) > .8 and rect(z[:2], z[2:4], max(.5, (z[5] - z[4]) / 2 - .5), z[6] + 19).intersection(me).area > .3 * me.area for z in ZQ)
def lay(b, W_, sig):
    _, q, u, v, h, me = b; ZX.append(me); LQ.append((me, sig)); ZQ.append([round(t, 3) for t in (*q, *u, -h, h, W_)])
CAND = []
for l in RUN:
    if not len(AT.query(l)): continue
    a, b = l.coords[0], l.coords[-1]; m = math.dist(a, b); w = ((b[0] - a[0]) / m, (b[1] - a[1]) / m); x_ = l.intersection(unary_union([AP[i] for i in AT.query(l)]))
    for g in getattr(x_, 'geoms', [x_]):
        if g.geom_type != 'LineString' or g.length < 2: continue
        c = g.interpolate(.5, normalized=True)
        if RB.contains(c) and (not opened.intersects(c) or dk.contains(c)): CAND.append((0, -g.length, (c.x, c.y), w, 4, len(SGT.query(g.buffer(4), predicate='intersects')) > 0))
for x in MORE: CAND.append((1, 0, x['p'], (-x['u'][1], x['u'][0]), x['W'], x['sig']))
for x in G['x']:
    e = E.get(x['e'])
    if not e or e['lo']: continue
    if not e['az'] and not RJ['edges'][x['e']].get('sf'): ZX.append(substring(e['q'], x['s0'], x['s1']).buffer(min(e['hl'], e['hr']) - .3, cap_style=2)); continue
    HID.add('%d|%d' % (x['e'], round(x['s0'] * 10))); m = (x['s0'] + x['s1']) / 2; a, b = side_pt(e['q'], m, 0), side_pt(e['q'], m, 1); CAND.append((2, 0, a, (b[0] - a[0], b[1] - a[1]), x['W'], bool(x['sig'])))
STR_ = unary_union(list(BA.values()) + fills).buffer(.1); prepare(STR_); EN1 = [Point(G['n'][str(n)]) for n, L in legs.items() if len(L) == 1 and len(RJ['nodes'][int(n)]['e']) == 1]
CAND.sort(key=lambda t: t[:2]); out_n = []
for pr, _, c, w, W_, sig in CAND:
    probe = rect(c, (w[1], -w[0]), 1.5, W_)
    if same(probe, (w[1], -w[0])): continue
    if not STR_.contains(Point(c)) or any(q.distance(Point(c)) < 11 for q in EN1): continue      # (in a car park, at a dead end)
    b = fit(c, w, W_) if RB.contains(Point(c)) else None
    if b and not same(b[5], b[2]): lay(b, W_, sig)
    elif not b: out_n.append((round(c[0]), round(c[1])))
# (one that ends on an island goes on over the next carriageway; if it can't, it isn't there)
def ends(z):
    c, u, w = z[:2], z[2:4], (-z[3], z[2])
    for sg in (1, -1):
        h = z[5] if sg > 0 else -z[4]; f = lambda o, k=0: (c[0] + w[0] * sg * (h + o) + u[0] * k, c[1] + w[1] * sg * (h + o) + u[1] * k); yield sg, (w[0] * sg, w[1] * sg), f
IS = polys(isl); IST = STRtree(IS); done = 0; bad = True; nadd = nrm = 0
for rnd_ in range(4):
    kill = []
    for n_, z in enumerate(list(ZQ)):
        for sg, w, f in ends(z):
            md = Point(f(.9))
            if not isl.contains(md): continue
            g = IS[min(IST.query(md.buffer(.5)), key=lambda i: IS[i].distance(md))]; x = LineString([f(-.2), f(60)]).intersection(g); x = min(getattr(x, 'geoms', [x]), key=lambda q: q.distance(md)); t = x.length
            far_ = f(t + 2)
            if any(y is not z and Point(far_).distance(q[0]) < 7 and not q[0].intersects(LineString([f(-.5), f(.2)])) for y, q in zip(ZQ, LQ)): continue
            b = fit(far_, w, z[6], .8) if RB.contains(Point(far_)) and t < 26 else None
            if b and not same(b[5], b[2]): lay(b, z[6], LQ[n_][1]); nadd += 1
            elif rnd_: kill.append(n_)
    for n_ in sorted(set(kill), reverse=True): ZQ.pop(n_); q = LQ.pop(n_); ZX.remove(q[0]); nrm += 1
    if not kill and rnd_ > 1: break
for z in ZQ:                                       # (their kerbs dropped, or a way through the island)
    for sg, w, f in ends(z):
        md = Point(f(.9))
        if isl.contains(md):
            st = [q for q in polys(Polygon([f(-1.5, -z[6] / 2), f(-1.5, z[6] / 2), f(40, z[6] / 2), f(40, -z[6] / 2)]).intersection(isl)) if q.distance(md) < .3]
            if st and st[0].length < 90: passg.append(st[0])
        elif W.contains(md):
            T = [ray(f(-1, k * (z[6] / 2 - .1)), w) for k in (-1, 1)]
            if None in T or max(T) > 5: continue
            q = lambda i, o: (lambda p: (p[0] + w[0] * (T[i] + o), p[1] + w[1] * (T[i] + o)))(f(-1, (-1, 1)[i] * (z[6] / 2 - .1)))
            ramps.append([q(0, 0), q(1, 0), q(1, 1.15), q(0, 1.15)]); rampcut.append(Polygon([q(0, -.4), q(1, -.4), q(1, 1.15), q(0, 1.15)]))
print('crossings', len(ZQ), 'of', len(CAND), 'over an island', nadd, 'taken out', nrm, 'no room', len(out_n), out_n)
PS = unary_union(passg); I = isl.difference(PS).buffer(-.25, join_style=1).buffer(.25, join_style=1); W = W.difference(unary_union(rampcut))
I = unary_union([g for g in polys(I) if g.area > 1.2]); rest = isl.difference(I).difference(PS)      # (an island's crumbs: asphalt)
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'grass')
# ---- grass on the wide islands (paved by a crossing, on a bridge and where narrow), a kerb stone round it
grass = []
for g in polys(I):
    if g.intersection(dk.buffer(1)).area > .15 * g.area or g.buffer(-1.05).is_empty: continue
    q = g.buffer(-.3).difference(PS.buffer(1.6)).buffer(-.5, join_style=1).buffer(.5, join_style=1); grass += [a for a in polys(q) if a.area > 5]
BARE = box(1500, 470, 1768, 514); grass = [b for a in grass for b in polys(a.difference(BARE))]      # (Kaplan's islands by the Azrieli Center are paved, no grass and no palms: the municipality's picture of 2023, photographs of 2023 and 2025)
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
ZS = []; ZSQ = []
for (me, sig), z in zip(LQ, ZQ):
    if not sig: continue
    l = LineString([(z[0] - z[3] * h, z[1] + z[2] * h) for h in (z[4], z[5])]); IV = {1: [], -1: []}
    for e in list(flat) + [e for e in low if G['y'].get(str(e['a']), 0) == 0 or G['y'].get(str(e['b']), 0) == 0]:
        if not e['q'].intersects(l): continue
        g = e['q'].intersection(l); g = min(getattr(g, 'geoms', [g]), key=lambda t: t.distance(Point(z[:2]))); s = e['q'].project(Point(g.coords[0]))
        a, b = side_pt(e['q'], s, 0), side_pt(e['q'], s, 1); t = (b[1] - a[1], a[0] - b[0]); c_ = t[0] * z[2] + t[1] * z[3]      # (t: the street's way; its angle to the crossing's)
        if abs(c_) < .7: continue
        for way in ((1,) if e.get('one') else (1, -1)):
            kw = -way * (1 if c_ > 0 else -1); k = kw * (z[6] / 2 + 1.75); f = LineString([(x + z[2] * k, y + z[3] * k) for x, y in l.coords]); q_ = substring(e['q'], max(0, s - 14), min(e['q'].length, s + 14))
            hb = (side(q_, 1, e['hr'] - .2).union(side(q_, -1, e['hl'] - .2)) if e.get('one') else side(q_, way, (e['hr'] if way > 0 else e['hl']) - .2).difference(q_.buffer(.2))).buffer(.01)
            f = f.intersection(hb).intersection(R); f = max(getattr(f, 'geoms', [f]), key=lambda g: g.length)
            if f.length > 2: IV[kw].append(sorted((x - z[0]) * -z[3] + (y - z[1]) * z[2] for x, y in (f.coords[0], f.coords[-1])))
    for kw, L_ in IV.items():                      # (one whole line for the lanes that come side by side)
        M_ = []
        for a, b in sorted(L_):
            if M_ and a - M_[-1][1] < 3.5: M_[-1][1] = max(b, M_[-1][1])
            else: M_.append([a, b])
        for a, b in M_:
            k = kw * (z[6] / 2 + 1.75); (x0, y0), (x1, y1) = [(z[0] + z[2] * k - z[3] * h, z[1] + z[3] * k + z[2] * h) for h in (a, b)]; q = LineString([(x0, y0), (x1, y1)]).buffer(.25, cap_style=2)
            if any(ZX[int(i)].intersection(q.buffer(.5)).area > .05 for i in ZT.query(q.buffer(.5))) or R.intersection(q).area < .97 * q.area or any(o.buffer(1).intersects(q) for o in ZSQ): continue
            ZSQ.append(q); ZS.append([round(v, 2) for i_, o in ((0, -.25), (1, -.25), (1, .25), (0, .25)) for v in ((x1 if i_ else x0) + z[2] * o, (y1 if i_ else y0) + z[3] * o)])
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

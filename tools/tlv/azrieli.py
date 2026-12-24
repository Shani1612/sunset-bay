#!/usr/bin/env python3
"""The Azrieli area joined to the city's data: python tools/tlv/azrieli.py (needs shapely, node; first az_fetch.py)
1. raw-az-*.pkl (Overture; OSM's own ways) to an OSM-like raw-az.json, built by build.mjs into a folder of its own.
2. Its streets joined to the city's roads.json (as it was in git at BASE, so it can be run again): a street already there is
   left out, a new node on an old street splits it. The city's own nodes and edges keep their numbers.
3. Levels: the Ayalon runs in its trench (node 'y', metres), its ramps climb to the streets, the bridges over it are level
   with the streets ('dk'). The covered lanes of the Begin underpass are left out (the street over them is all there).
4. az.json.txt: the trench's outline, the river, rails, platforms and foot bridges, for the game and blender/make_azrieli.py."""
import json, math, os, pickle, subprocess, sys, tempfile, glob, collections
from shapely import wkb
from shapely.geometry import LineString, Point, Polygon, MultiPolygon, mapping
from shapely.ops import unary_union, substring
D = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(D, '..', '..'); OUT = os.path.join(ROOT, 'city', 'assets', 'tlv')
BASE = '7ec14c4'; YT = -6.5                     # the city's roads before this area; the motorway's level
C = math.cos(math.radians(32.0778)); X = lambda lon: (lon - 34.7741) * 111320 * C; Z = lambda lat: (32.0778 - lat) * 110574
P = lambda p: (X(p[0]), Z(p[1])); L = lambda t: pickle.load(open(os.path.join(D, f'raw-az-{t}.pkl'), 'rb'))
nm = lambda r: (r.get('names') or {}).get('primary'); CX, CZ = 1665, 390
def rid(r):
    for s in r['sources']:
        if (s.get('record_id') or '-')[:1] in 'wrn' and not s['property']: return s['record_id'].split('@')[0]
    return 'x' + r['id'][:8]
# the buildings the model draws (blender/make_azrieli.py): the Center's, the tower in construction, the Sarona tower, the station
HIDE_NAMES = {'עזריאלי משולש', 'עזריאלי עגול', 'מרכז עזריאלי', 'עזריאלי מרובע', 'מגדל הספירלה', 'עזריאלי שרונה'}
# ---- 1. the raw file
els = []; nid = {}; crossn = {}
def node(lon, lat):
    k = (round(lon, 7), round(lat, 7))
    if k not in nid: nid[k] = 10 ** 9 + len(nid); els.append(dict(type='node', id=nid[k], lon=lon, lat=lat))
    return nid[k]
wid = [10 ** 8]
def way(coords, tags, i=None): wid[0] += 1; els.append(dict(type='way', id=i or wid[0], nodes=[node(*c[:2]) for c in coords], tags={k: str(v) for k, v in tags.items() if v is not None}))
hide = []; mall = None; feet = {}
def rings(g): return [g] if g.geom_type == 'Polygon' else list(g.geoms)
B = L('building'); parts = L('building_part'); specials = []
for r in B:
    g = wkb.loads(r['geometry']); c = P((g.centroid.x, g.centroid.y)); q = [Polygon([P(p) for p in a.exterior.coords]) for a in rings(g)]
    st = r.get('class') == 'train_station' or r.get('subtype') == 'transportation'
    if nm(r) in HIDE_NAMES or st and abs(c[0] - 1800) < 40 and 420 < c[1] < 660 or math.dist(c, (1686, 222)) < 14: hide.append(rid(r)); specials += q; feet[nm(r) or ('wing' if c[1] < 300 else 'station%d' % (c[1] > 560))] = [list(map(lambda p: [round(p[0], 2), round(p[1], 2)], a.exterior.coords[:-1])) for a in q]
# (the Center's four outlines: the municipality's. OpenStreetMap's round tower was drawn from its leaning top, 15 m too far north, and its mall lacks the corner of Begin)
MU = json.load(open(os.path.join(D, 'azrieli_mun.json'))); cr = MU['round']
for k_, v_ in (('מרכז עזריאלי', MU['mall']), ('עזריאלי מרובע', MU['square']), ('עזריאלי משולש', MU['triangle']), ('עזריאלי עגול', [[round(cr[0] + cr[2] * math.cos(i * math.pi / 22), 2), round(cr[1] + cr[2] * math.sin(i * math.pi / 22), 2)] for i in range(44)])): feet[k_] = [v_]; specials.append(Polygon(v_).buffer(0))
mask = unary_union([s.buffer(.5) for s in specials])
for t, part in ((B, 0), (parts, 1)):
    for r in t:
        g = wkb.loads(r['geometry']); 
        for a in rings(g):
            c = Point(*P((a.centroid.x, a.centroid.y)))
            if mask.contains(c) or r.get('is_underground'): continue
            k = r.get('class') or r.get('subtype') or 'yes'; tg = {'height': r.get('height'), 'building:levels': r.get('num_floors'), 'min_height': r.get('min_height'), 'name': nm(r), 'building:colour': r.get('facade_color')}
            tg['building:part' if part else 'building'] = k if not part else 'yes'; way(a.exterior.coords, tg)
def pieces(r):
    """a segment cut where its flags or level change: (coords in lon/lat, flags, level)"""
    g = wkb.loads(r['geometry']); cuts = {0., 1.}; F = r.get('road_flags') or r.get('rail_flags') or []; V = r.get('level_rules') or []
    for f in F + V:
        if f.get('between'): cuts |= set(f['between'])
    cuts = sorted(cuts); out = []
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 1e-6: continue
        m = (a + b) / 2; inn = lambda f: not f.get('between') or f['between'][0] <= m <= f['between'][1]
        fl = {v for f in F if inn(f) for v in f['values']}; lv = next((f['value'] for f in V if inn(f)), 0)
        q = substring(g, a, b, normalized=True)
        if q.length > 0: out.append((list(q.coords), fl, lv))
    return out
def lanes(cl, link, name, one, ln):
    if cl == 'motorway': return (2 if ln > 90 else 1) if link else 4
    if link: return 2 if ln > 120 else 1
    if cl in ('secondary', 'primary'): return 3
    if cl == 'tertiary': return 3 if name and ('קפלן' in name or 'שאול המלך' in name) else 2
    return 1
OSM = json.load(open(os.path.join(D, 'raw-az-osm.json')))      # (the streets' real lanes, tools/tlv/osm_ways.py)
def osm(r): i = rid(r); return OSM.get(i[1:]) or {} if i[0] == 'w' else {}
foot = []; rails = []; info = {}
for r in L('segment'):
    cl = r['class']; name = nm(r); link = r.get('subclass') == 'link'
    ow = any(a['access_type'] == 'denied' and (a.get('when') or {}).get('heading') == 'backward' for a in r.get('access_restrictions') or [])
    for co, fl, lv in pieces(r):
        q = LineString([P(p) for p in co])
        if r['subtype'] == 'rail':
            if 'is_tunnel' not in fl and cl == 'standard_gauge': rails.append(q)
            continue
        if r['subtype'] != 'road' or 'is_indoor' in fl: continue
        tn = 'is_tunnel' in fl or 'is_covered' in fl
        if tn and not (cl == 'secondary' and not link and q.length > 20): continue
        if cl in ('footway', 'path', 'steps', 'pedestrian', 'cycleway'):
            br = 'is_bridge' in fl or lv > 0
            foot.append((q, br, cl))
            if cl in ('footway', 'pedestrian') and not br and r.get('subclass') not in ('crosswalk',) and q.intersection(mask).length < 3: way(co, {'highway': cl, 'name': name})
            continue
        if cl not in ('motorway', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street', 'service'): continue
        if cl == 'service' and (r.get('subclass') in ('parking_aisle', 'driveway') or q.length < 15) or q.intersection(mask).length > 2: continue
        o_ = osm(r); n = lanes(cl, link, name, ow, q.length); nl = int(o_['lanes']) if o_.get('lanes', '').isdigit() else 0; bus = 1 if o_.get('lanes:psv') else 0
        if nl: n = nl if ow else max(1, nl // 2)
        TG = 'TN' if tn else 'B%d|%s' % (bus, o_.get('turn:lanes', '')) if bus or o_.get('turn:lanes') else None
        t = {'highway': cl + ('_link' if link else ''), 'name': name, 'oneway': 'yes' if ow else None, 'lanes': n if ow else 2 * n, 'maxspeed': 80 if cl == 'motorway' and not link else None, 'turn:lanes': TG, 'sidewalk': o_.get('sidewalk') if o_.get('sidewalk') in ('no', 'none', 'left', 'right') else None}
        if 'is_bridge' in fl and not cl == 'service': t['bridge'] = 'yes'; t['layer'] = 1
        way(co, t); info[wid[0]] = 1
for r in L('infrastructure'):
    if r['class'] in ('crossing', 'traffic_signals', 'stop', 'give_way'):
        p = wkb.loads(r['geometry'])
        if p.geom_type != 'Point': continue
        i = node(p.x, p.y); e = next((e for e in reversed(els) if e['type'] == 'node' and e['id'] == i)); e['tags'] = dict(r.get('source_tags') or []) | {'highway': r['class']}
for r in L('land_use'):
    if r['class'] in ('park', 'garden', 'grass', 'village_green', 'flowerbed', 'dog_park'):
        for a in rings(wkb.loads(r['geometry'])):
            if a.geom_type == 'Polygon': way(a.exterior.coords, {'leisure': 'park', 'name': nm(r)})
json.dump(dict(elements=els), open(os.path.join(D, 'raw-az.json'), 'w'))
T = tempfile.mkdtemp()
o = subprocess.run(['node', os.path.join(D, 'build.mjs'), '--area', 'az'], env=os.environ | {'TLV_OUT': T}, capture_output=True, text=True); print(o.stderr[-600:], '\n'.join(o.stdout.splitlines()[10:15]))
RD = json.load(open(T + '/roads.json.txt')); IX = json.load(open(T + '/index.json.txt'))
base = json.loads(subprocess.run(['git', '-C', ROOT, 'show', BASE + ':city/assets/tlv/roads.json.txt'], capture_output=True, text=True).stdout)
ix0 = json.loads(subprocess.run(['git', '-C', ROOT, 'show', BASE + ':city/assets/tlv/index.json.txt'], capture_output=True, text=True).stdout)
# ---- 2. the streets joined
N, E = base['nodes'], base['edges']; n0, e0 = len(N), len(E); M = lambda p: [(a / 10, b / 10) for a, b in p]
G = collections.defaultdict(set)
for k, e in enumerate(E):
    for (a, b), (c, d) in zip(M(e['p']), M(e['p'])[1:]):
        for i in range(int((min(a, c) - 4) // 50), int((max(a, c) + 4) // 50) + 1):
            for j in range(int((min(b, d) - 4) // 50), int((max(b, d) + 4) // 50) + 1): G[i, j].add(k)
LS = {}; ls = lambda k: LS.setdefault(k, LineString(M(E[k]['p'])))
def have(q):
    s = [q.interpolate(t, normalized=True) for t in (.1, .3, .5, .7, .9)]; ok = 0
    for p in s: ok += any(ls(k).distance(p) < 1.2 for k in G[int(p.x // 50), int(p.y // 50)] if k < e0)
    return ok >= 4
new = []
for k, e in enumerate(RD['edges']):
    q = LineString(M(e['p']))
    if have(q): continue
    new.append(k)
# (a turning lane or a lane of service lying mostly on a wider street's asphalt: that street has it already)
big = [(k, LineString(M(RD['edges'][k]['p'])).buffer(RD['edges'][k]['w'] / 2, cap_style=2)) for k in new if not RD['edges'][k]['type'].endswith('_link') and RD['edges'][k]['type'] != 'service']
def dup(k):
    e = RD['edges'][k]; q = LineString(M(e['p']))
    return (e['type'].endswith('_link') and e['type'][0] != 'm' or e['type'] == 'service') and sum(b.intersection(q).length for j, b in big if b.intersects(q)) > .6 * q.length
dp = {k for k in new if dup(k)}
while True:                                        # (but not one without which a street would end in nothing)
    dg = collections.Counter(RD['edges'][k][s_] for k in new if k not in dp for s_ in 'ab'); old_ = lambda i: any(ls(j).distance(Point(RD['nodes'][i]['x'] / 10, RD['nodes'][i]['z'] / 10)) < 1.2 for j in G[int(RD['nodes'][i]['x'] / 10 // 50), int(RD['nodes'][i]['z'] / 10 // 50)] if j < e0)
    back = [k for k in dp if RD['edges'][k]['type'] != 'service' and any(dg[RD['edges'][k][s_]] == 1 and not old_(RD['edges'][k][s_]) for s_ in 'ab')]
    if not back: break
    dp -= set(back); print('links put back', [tuple(v // 10 for v in RD['edges'][k]['p'][0]) for k in back])
new = [k for k in new if k not in dp]
# (a street drawn a second time beside itself, a few metres off, where the city's old data ends: the old one stays, the new ones around it go to its nodes)
force = {}; RP = lambda i: (RD['nodes'][i]['x'] / 10, RD['nodes'][i]['z'] / 10); NP = lambda j: (N[j]['x'] / 10, N[j]['z'] / 10); twin = []
def head(q, s): a, b = q.interpolate(max(0, s - 2)), q.interpolate(min(q.length, s + 2)); return np0((b.x - a.x, b.y - a.y))
np0 = lambda v: (v[0] / (math.hypot(*v) or 1), v[1] / (math.hypot(*v) or 1))
for k in new:
    e = RD['edges'][k]; q = LineString(M(e['p']))
    if q.length < 14 or not e.get('name') or e['type'].startswith('motorway'): continue
    hit = []; ok = 0
    for t in range(9):
        s_ = q.length * (t + .5) / 9; p = q.interpolate(s_); u = head(q, s_)
        c = min(((ls(j).distance(p), j) for j in G[int(p.x // 50), int(p.y // 50)] if j < e0 and E[j].get('name') == e['name'] and abs(sum(a * b for a, b in zip(u, head(ls(j), ls(j).project(p))))) > .9), default=(99, 0))
        if c[0] < 5.5: ok += 1; hit.append(c[1])
    ends = {i: min((math.dist(RP(i), NP(E[j][s_])), E[j][s_]) for j in hit for s_ in 'ab') for i in (e['a'], e['b'])} if ok >= 7 else {}
    on = {i for i in ends if min(ls(j).distance(Point(RP(i))) for j in hit) < .7}      # (on the old street's line: it is cut there, below)
    if ends and all(d < 9 or i in on for i, (d, _) in ends.items()): twin.append(k); force |= {i: j for i, (d, j) in ends.items() if d < 9 and i not in on}
for j in range(n0):                                # (the motorway: the new one stops where the old one begins)
    if len(N[j]['e']) != 1 or E[N[j]['e'][0]]['type'] != 'motorway': continue
    o = ls(N[j]['e'][0])
    for k in new:
        e = RD['edges'][k]; q = LineString(M(e['p'])); s_ = q.project(Point(NP(j)))
        if e['type'] != 'motorway' or q.distance(Point(NP(j))) > 4 or not 9 < s_ < q.length - 9: continue
        a, b = substring(q, 0, s_), substring(q, s_, q.length); at_b = b.interpolate(.5, normalized=True).distance(o) < a.interpolate(.5, normalized=True).distance(o); c = list((a if at_b else b).coords); RD['nodes'].append(dict(x=N[j]['x'], z=N[j]['z'], e=[])); i = len(RD['nodes']) - 1
        if at_b: c[-1] = NP(j); e['b'] = i
        else: c[0] = NP(j); e['a'] = i
        e['p'] = [[round(x * 10), round(z * 10)] for x, z in c]; print('motorway cut at', NP(j), 'left', round(LineString(c).length))
print('drawn twice', [(RD['edges'][k]['name'], RP(RD['edges'][k]['a'])) for k in twin]); new = [k for k in new if k not in twin]
# (two streets that stop a few metres from each other, face to face: one street; a ramp that stops beside the motorway runs into its end)
# (Namir's northbound carriageway stops at the survey's edge while the southbound one goes on: carried on beside it)
nk = next((k for k in new if 'נמיר' in (RD['edges'][k].get('name') or '') and math.dist(RP(RD['edges'][k]['b']), (1949, -575)) < 3), None); sk = next((k for k in new if 'נמיר' in (RD['edges'][k].get('name') or '') and math.dist(RP(RD['edges'][k]['a']), (1979, -853)) < 3), None)
if nk is not None and sk is not None:
    e = RD['edges'][nk]; q = LineString(M(RD['edges'][sk]['p'])); o = Point(RP(e['b'])); s0_ = q.project(o); D_ = q.distance(o); pt = []
    for t in range(0, 41):
        s_ = s0_ * (1 - t / 40); a = q.interpolate(s_); u = head(q, s_); pt.append([round((a.x - u[1] * D_) * 10), round((a.y + u[0] * D_) * 10)] if (o.x - q.interpolate(s0_).x) * -u[1] > 0 else [round((a.x + u[1] * D_) * 10), round((a.y - u[0] * D_) * 10)])
    pt[0] = [round(v * 10) for v in RP(e['b'])]; RD['nodes'].append(dict(x=pt[-1][0], z=pt[-1][1], e=[])); f = dict(e, a=e['b'], b=len(RD['nodes']) - 1, p=pt); RD['edges'].append(f); new.append(len(RD['edges']) - 1); print('Namir north', pt[0], pt[-1], round(D_, 1))
dg = collections.Counter(RD['edges'][k][s_] for k in new for s_ in 'ab'); ONE = {}
for k in new:
    for s_ in 'ab':
        i = RD['edges'][k][s_]
        if dg[i] == 1 and i not in force and not any(ls(j).distance(Point(RP(i))) < 1.2 for j in G[int(RP(i)[0] // 50), int(RP(i)[1] // 50)] if j < e0): ONE[i] = (k, s_)
def outw(i): k, s_ = ONE[i]; q = LineString(M(RD['edges'][k]['p'])); u = head(q, 0 if s_ == 'a' else q.length); return (-u[0], -u[1]) if s_ == 'a' else u
def go(i, p): k, s_ = ONE[i]; c = RD['edges'][k]['p']; c[0 if s_ == 'a' else -1:0 if s_ == 'a' else len(c)] = [[round(v * 10) for v in p]]
CL = lambda i: RD['edges'][ONE[i][0]]['type']; prs = sorted((math.dist(RP(i), RP(j)), i, j) for i in ONE for j in ONE if i < j and math.dist(RP(i), RP(j)) < 22 and ONE[i][0] != ONE[j][0]); dn = set()
for d, i, j in prs:
    v = np0((RP(j)[0] - RP(i)[0], RP(j)[1] - RP(i)[1])); f = sum(a * b for a, b in zip(v, outw(i))), -sum(a * b for a, b in zip(v, outw(j)))
    if {i, j} & dn or CL(i).startswith('motorway') or CL(j).startswith('motorway') or not (d < 5.5 and min(f) > -.3 or d < 11 and min(f) > .8 or math.dist(RP(i), (2452, -382)) < 6 or math.dist(RP(j), (2452, -382)) < 6): continue
    m = tuple((a + b) / 2 for a, b in zip(RP(i), RP(j))); go(i, m); go(j, m); RD['nodes'][i].update(x=round(m[0] * 10), z=round(m[1] * 10)); ej = RD['edges'][ONE[j][0]]; ej[ONE[j][1]] = i; dn |= {i, j}; print('joined', tuple(round(v) for v in m), CL(i))
for i in ONE:
    if CL(i) == 'motorway_link' and i not in dn:
        c = [(math.dist(RP(i), RP(j)), j) for j in ONE if CL(j) == 'motorway' and sum(a * b for a, b in zip(np0((RP(j)[0] - RP(i)[0], RP(j)[1] - RP(i)[1])), outw(i))) > .9]
        if c and min(c)[0] < 170: j = min(c)[1]; go(i, RP(j)); RD['edges'][ONE[i][0]][ONE[i][1]] = j; print('ramp to the motorway', RP(i), RP(j))
for k in new:                                     # (Begin, HaShalom, Shaul HaMelech: no parking along them)
    e = RD['edges'][k]
    if e['type'] in ('secondary', 'primary', 'tertiary'):
        for f in 'pl', 'pr': e['w'] = round(e['w'] - e.pop(f, 0), 1)
used = {RD['edges'][k][s] for k in new for s in 'ab'}; mp = {}; split = 0
for i in sorted(used):
    n = RD['nodes'][i]; p = Point(n['x'] / 10, n['z'] / 10); b = min(((math.hypot(m['x'] / 10 - p.x, m['z'] / 10 - p.y), j) for j, m in enumerate(N[:n0])), default=(9, 0))
    if i in force: mp[i] = force[i]; continue
    if b[0] < 1.2: mp[i] = b[1]; continue
    N.append(dict(x=n['x'], z=n['z'], e=[], az=1, **({'sig': 1} if n.get('sig') else {}))); j = mp[i] = len(N) - 1
    for k in list(G[int(p.x // 50), int(p.y // 50)]):            # (on an old street's line: the street cut there)
        if ls(k).distance(p) > .7: continue
        s = ls(k).project(p); ln = ls(k).length
        if s < 1.5 or s > ln - 1.5: continue
        e = E[k]; a, c = substring(ls(k), 0, s), substring(ls(k), s, ln); dm = lambda q: [[round(x * 10), round(z * 10)] for x, z in q.coords]
        f = dict(e, a=j, p=dm(c)); old = e['b']; e['b'] = j; e['p'] = dm(a); E.append(f); m = len(E) - 1; LS.pop(k); split += 1
        N[old]['e'] = [m if x == k else x for x in N[old]['e']]; N[j]['e'] += [k, m]
        for cs in base['crossings'], base['signs']:
            for t in cs:
                if t['e'] == k and t['s'] > s: t['e'] = m; t['s'] = round(t['s'] - s, 1)
        for t in base['restr']:
            for w in 'ft':
                if t[w] == k and t['v'] == old: t[w] = m
        for (i2, j2) in {(int(x // 50), int(z // 50)) for x, z in [c.interpolate(u, normalized=True).coords[0] for u in [q / 20 for q in range(21)]]}: G[i2, j2].add(m)
        break
em = {}
for k in new:
    e = dict(RD['edges'][k]); e['a'] = mp[e['a']]; e['b'] = mp[e['b']]; e['az'] = 1; e['p'] = [list(q) for q in e['p']]
    for s_, u in (('a', 0), ('b', -1)):
        if RD['edges'][k][s_] in force: e['p'][u] = [N[e[s_]]['x'], N[e[s_]]['z']]
    if e['a'] == e['b'] and len(e['p']) < 4: continue
    E.append(e); em[k] = len(E) - 1; N[e['a']]['e'].append(em[k]); N[e['b']]['e'].append(em[k])
for key in 'crossings', 'signs':
    for t in RD[key]:
        if t['e'] in em: base[key].append(dict(t, e=em[t['e']]))
for s in RD['signals']:
    if s['j'] in mp and mp[s['j']] >= n0: base['signals'].append(dict(s, j=mp[s['j']]))
# ---- 3. the levels
np_ = lambda v: (v[0] / (math.hypot(*v) or 1), v[1] / (math.hypot(*v) or 1))
low = {k for k in range(len(E)) if E[k]['type'] == 'motorway'}; lk = {k for k in range(len(E)) if E[k].get('az') and E[k]['type'] == 'motorway_link'}
Y = {}
for k in range(len(E)):
    for s in 'ab':
        if k in low: Y[E[k][s]] = YT
for k in range(len(E)):
    if k not in low and k not in lk or E[k].get('bridge'):
        for s in 'ab':
            if k not in low: Y.setdefault(E[k][s], 0.)
for k in range(e0, len(E)):                       # (a bus lane, the lanes' arrows)
    t = E[k].get('turn') or ''
    if t[:1] == 'B':
        E[k].pop('turn'); b, tl = t[1:].split('|', 1)
        if b == '1': E[k]['bl'] = 1
        if tl: E[k]['tl'] = tl
for e in E:                                        # (Kaplan's and the HaShalom bridge's bus lanes, on the right)
    n_ = e.get('name') or ''; x_ = [p[0] / 10 for p in e['p']]
    if e.get('oneway') and (e.get('lf') or 0) >= 3 and ('קפלן' in n_ and max(x_) > 700 or 'גבעת התחמושת' in n_ or n_ == 'השלום' and max(x_) > 1560) and 'link' not in e['type']: e['bl'] = 1
tun = {k for k in range(e0, len(E)) if E[k].get('turn') == 'TN'}; YU = -5.8
for k in tun: E[k].pop('turn'); E[k]['tn'] = 1; Y[E[k]['a']] = Y[E[k]['b']] = YU
free = {E[k][s] for k in lk for s in 'ab'} - set(Y); H = {i: -3. for i in free}
elen = lambda k: LineString(M(E[k]['p'])).length
for _ in range(400):
    for i in free:
        w = [(1 / max(4, elen(k)), E[k]['b'] if E[k]['a'] == i else E[k]['a']) for k in N[i]['e'] if k in lk or k in low]; s = sum(a for a, _ in w)
        if s: H[i] = sum(a * (Y[j] if j in Y else H[j]) for a, j in w) / s
# (the underpass's ramps: 88 m up from its mouths, over as many streets as that takes: 'yp' the heights along each)
ss = lambda t: 1 - t * t * (3 - 2 * t); todo = [(i, k, 0.) for k in range(e0, len(E)) if k not in tun for i in (E[k]['a'], E[k]['b']) if any(j in tun for j in N[i]['e'])]
while todo:
    i, k, d0 = todo.pop(); e = E[k]; ln = elen(k); fw = e['a'] == i; f = lambda s: round(YU * ss(min(1, (d0 + s) / 88)), 2); n = max(2, int(ln / 6))
    e['yp'] = [[round(ln * u / n, 1), f(ln * u / n if fw else ln * (1 - u / n))] for u in range(n + 1)]; j = e['b'] if fw else e['a']; Y[j] = f(ln)
    if d0 + ln < 86: todo += [(j, m, d0 + ln) for m in N[j]['e'] if m != k and m >= e0 and 'yp' not in E[m]]
for i, y in {**Y, **H}.items():
    if abs(y) > .05: N[i]['y'] = round(y, 2)
for k in range(len(E)):
    e = E[k]
    if not e.get('az'): continue
    if e.pop('bridge', None): e['dk'] = 1
    e.pop('layer', None); lo = N[e['a']].get('y') or N[e['b']].get('y')
    if lo or e.get('dk'):
        for f in ('pl', 'pr', 'gl', 'gr'): e.pop(f, None)
        if lo:
            for f in ('sl', 'sr', 'ml', 'mr'): e.pop(f, None)
        n = (e.get('lf') or 0) + (e.get('lb') or 0); e['w'] = round(n * e['lw'] + e.get('cl', 0) + e.get('cr', 0), 1)
# (three slip roads that pass under a street: down before it, 'yl')
for a, b, f in (((2149, -508), (2095, -150), [(0, -.08), (25, -.5), (150, -6.3), (175, -6.5), (1, -6.5)]), ((2129, -100), (2278, -303), [(0, -6.5), (122, -6.5), (145, -6.35), (205, -4.6), (250, -2.1), (1, -1.51)]), ((1276, 1633), (1094, 2035), [(0, -6.5), (22, -6.4), (60, -3.1), (98, 0), (1, 0)])):
    k = next(k for k in range(len(E)) if E[k]['type'] == 'motorway_link' and math.dist([v / 10 for v in E[k]['p'][0]], a) < 25 and math.dist([v / 10 for v in E[k]['p'][-1]], b) < 25); L_ = LineString(M(E[k]['p'])).length
    E[k]['yl'] = 1; E[k]['yp'] = [[round(L_ if s_ == 1 else s_, 1), y] for s_, y in f]
# (where the Ayalon or a ramp splits or joins: the lanes run on in line. The branch on the left keeps the wide road's left edge, the one on the
# right its right edge; both come back to their own lines within 80 m)
for k in range(len(E)):                            # (the slip road south of the Halacha bridge: two lanes)
    if E[k]['type'] == 'motorway_link' and E[k].get('yp') and (E[k].get('lf') or 0) > 3: E[k]['lf'] = 2; E[k]['w'] = round(2 * E[k]['lw'], 1)
mwy = [k for k in range(len(E)) if E[k]['type'] in ('motorway', 'motorway_link') and E[k].get('oneway') and (N[E[k]['a']].get('y') or N[E[k]['b']].get('y'))]; IN, OU, SH = {}, {}, {}
for k in mwy: IN.setdefault(E[k]['b'], []).append(k); OU.setdefault(E[k]['a'], []).append(k)
def ahead(k, i, d):                                # (a point d metres along edge k from node i)
    l = LineString(M(E[k]['p'])); return l.interpolate(min(d, l.length) if E[k]['a'] == i else max(0, l.length - d))
nsp = 0
for i in set(IN) | set(OU):
    for P1, C_ in ((IN.get(i, []), OU.get(i, [])), (OU.get(i, []), IN.get(i, []))):
        if len(P1) != 1 or len(C_) != 2: continue
        k = P1[0]; o, a = ahead(k, i, 0), ahead(k, i, 12); u = np_((o.x - a.x, o.y - a.y)); fwd = 1 if P1 is IN.get(i, []) else -1; lat = lambda c: (lambda q: (u[0] * (q.y - o.y) - u[1] * (q.x - o.x)))(ahead(c, i, 45)); C2 = sorted(C_, key=lat)
        for c, sg in ((C2[0], -1), (C2[1], 1)): SH.setdefault(c, {})[i] = sg * fwd * max(0, (E[k]['w'] - E[c]['w']) / 2); nsp += 1      # (to the right of the traffic: positive)
for k, sh_ in SH.items():
    e = E[k]; l = LineString(M(e['p'])); n = max(3, int(l.length / 6)); D_ = min(80, l.length * (.9 if len(sh_) < 2 else .45)); out_ = []
    for j in range(n + 1):
        t = l.length * j / n; p, q0, q1 = l.interpolate(t), l.interpolate(max(0, t - 1)), l.interpolate(min(l.length, t + 1)); u = np_((q1.x - q0.x, q1.y - q0.y)); o_ = 0
        for i, v in sh_.items(): f = min(1, (t if e['a'] == i else l.length - t) / D_); o_ += v * (1 - f * f * (3 - 2 * f))
        out_.append([round((p.x - u[1] * o_) * 10), round((p.y + u[0] * o_) * 10)])
    e['p'] = [a for a, b in zip(out_, out_[1:] + [None]) if a != b]
print('branches in line', nsp)
# (the other ramps: level with the road they leave until they are clear of its lanes, then up (or down) in an even curve)
EL = {k: LineString(M(E[k]['p'])) for k in range(len(E)) if k in low or E[k]['type'] == 'motorway_link'}
for k in EL:
    e = E[k]
    if e['type'] != 'motorway_link' or not e.get('az') or e.get('yp') or e.get('dk'): continue
    ya, yb = N[e['a']].get('y', 0), N[e['b']].get('y', 0); ln = EL[k].length
    if abs(ya - yb) < 1 or ln < 60: continue
    hold = {}
    for s_ in 'ab':
        q = EL[k] if s_ == 'a' else LineString(list(EL[k].coords)[::-1]); hold[s_] = 0
        for j in EL:
            if j == k or e[s_] not in (E[j]['a'], E[j]['b']): continue
            d = next((d for d in range(0, int(ln)) if EL[j].distance(q.interpolate(d)) > (E[j]['w'] + e['w']) / 2 + .3), int(ln)); t_ = EL[j].project(q.interpolate(min(d, 5) + 1))
            if .5 < t_ < EL[j].length - .5: hold[s_] = max(hold[s_], d + 3)
    a_, b_ = hold['a'], hold['b']; f_ = min(1, max(0, ln - 80) / (a_ + b_ or 1)); a_, b_ = a_ * f_, b_ * f_; n = max(8, int((ln - a_ - b_) / 7)); sm = lambda t: t * t * (3 - 2 * t) * .5 + t * .5
    e['yp'] = [[0, ya]] * (a_ > 1) + [[round(a_ + (ln - a_ - b_) * u / n, 1), round(ya + (yb - ya) * sm(u / n), 2)] for u in range(n + 1)] + [[round(ln, 1), yb]] * (b_ > 1); e['yl'] = 1
yat = lambda e, d: next((a[1] + (b[1] - a[1]) * (d - a[0]) / (b[0] - a[0]) for a, b in zip(e['yp'], e['yp'][1:]) if a[0] <= d <= b[0] + .06 and b[0] > a[0]), e['yp'][-1][1])
for k in EL:                                       # (a ramp still over the Ayalon's lanes when it is above them: moved aside, clear of them)
    e = E[k]
    if e['type'] != 'motorway_link' or not e.get('yp'): continue
    q = EL[k]; n = max(3, int(q.length / 6)); P_ = [q.interpolate(i / n, normalized=True) for i in range(n + 1)]; mvx = [(0., 0.)] * (n + 1)
    for j in low:
        if EL[j].distance(q) > 14: continue
        for i in range(1, n):
            p = P_[i]; d = EL[j].distance(p); t_ = EL[j].project(p); need = (E[j]['w'] + e['w']) / 2 + .5; dy = abs(yat(e, q.length * i / n) - YT)
            if not .5 < t_ < EL[j].length - .5 or d >= need or dy < .3 or d < 1 or dy > 4.5: continue
            c = EL[j].interpolate(t_); m = (need - d) * min(1, (dy - .3) / .5 + .3)
            if m > math.hypot(*mvx[i]): mvx[i] = ((p.x - c.x) / d * m, (p.y - c.y) / d * m)
    if not e.get('az'): continue
    if not any(math.hypot(*m) > .05 for m in mvx): continue
    for _ in range(14): mvx = [(0., 0.)] + [max(mvx[i], tuple((mvx[i - 1][z] + mvx[i + 1][z]) / 2 for z in (0, 1)), key=lambda v: math.hypot(*v)) for i in range(1, n)] + [(0., 0.)]
    e['p'] = [[round((p.x + m[0]) * 10), round((p.y + m[1]) * 10)] for p, m in zip(P_, mvx)]; f_ = LineString(M(e['p'])).length / q.length; e['yp'] = [[round(a * f_, 1), b] for a, b in e['yp']]
    print('ramp', k, 'moved', round(max(math.hypot(*m) for m in mvx), 1))
# (Kaplan and Begin west of the area, laid out before it: no parking on them either, and their surface drawn with the area's, 'sf')
for e in E[:e0]:
    x_ = [p[0] / 10 for p in e['p']]
    if min(x_) > 1080 and max(p[1] for p in e['p']) < 17000 and any(n_ in (e.get('name') or '') for n_ in ('קפלן', 'בגין')):
        for f in 'pl', 'pr': e['w'] = round(e['w'] - e.pop(f, 0), 1)
        e['sf'] = 1
# (the two carriageways of a street: no pavement on their inner sides, the lanes no wider than leaves 0.6 m between them;
# beside the underpass a narrow kerb)
from shapely import STRtree
zk = [k for k in range(len(E)) if E[k].get('az') or E[k].get('sf')]; zl = [LineString(M(E[k]['p'])) for k in zk]; zt = STRtree(zl); inner = shr = 0
hd = lambda q, s: (lambda a, b: ((b.x - a.x), (b.y - a.y)))(q.interpolate(max(0, s - .5)), q.interpolate(min(q.length, s + .5)))
low2 = lambda k: k in low or k in tun or bool(E[k].get('yp')) or k in lk
gapw = {}
for k, q in zip(zk, zl):
    e = E[k]; n = max(3, int(q.length / 5)); hit = {1: 0, -1: 0}; lowhit = {1: 0, -1: 0}; near_ = {}
    if q.length < 3: continue
    for i in range(1, n):
        s = q.length * i / n; p = q.interpolate(s); u = hd(q, s); L_ = math.hypot(*u) or 1; got = {}
        for j in zt.query(p.buffer(32)):
            m = zk[j]
            if m == k or zl[j].length < 3: continue
            t = zl[j].project(p); c = zl[j].interpolate(t); d = c.distance(p); v = hd(zl[j], t); L2 = math.hypot(*v) or 1; ct = (u[0] * v[0] + u[1] * v[1]) / L_ / L2
            if t <= 0 or t >= zl[j].length or d < 1 or abs(ct) < .94: continue
            lat = (u[0] * (c.y - p.y) - u[1] * (c.x - p.x)) / L_; sg = 1 if lat > 0 else -1
            if low2(k) == low2(m) and k not in low: got[m] = min(got.get(m, 99), d)
            if e.get('oneway') and E[m].get('oneway') and ct < 0 and (E[m].get('name') or 0) == (e.get('name') or 0) and not low2(k) and not low2(m): hit[sg] = hit[sg] + (1 if d < 30 else 0)
            if not low2(k) and (m in tun or E[m].get('yp')) and d < 14: lowhit[sg] += 1
        for m, d in got.items(): near_.setdefault(m, []).append(d)
    for m, ds in near_.items():
        if len(ds) >= max(2, .3 * n): gapw.setdefault((min(k, m), max(k, m)), []).append(min(ds))
    for sg, f in ((1, 'sr'), (-1, 'sl')):
        if hit[sg] > .5 * (n - 1) and e.get(f): e[f] = 0; inner += 1
        elif lowhit[sg] > .4 * (n - 1) and e.get(f): e[f] = 1.0
for (k, m), ds in sorted(gapw.items()):
    d = min(ds); a, b = E[k], E[m]; o = a['w'] / 2 + b['w'] / 2 + .6 - d
    if o <= 0 or a['lw'] < 2.7 and b['lw'] < 2.7 or k in low or m in low or k in lk or m in lk or {a['a'], a['b']} & {b['a'], b['b']}: continue
    f = max(.79, (d - .6) / (a['w'] / 2 + b['w'] / 2))
    for e in a, b: e['lw'] = round(max(2.6, e['lw'] * f), 2); n_ = (e.get('lf') or 0) + (e.get('lb') or 0); e['w'] = round(n_ * e['lw'] + sum(e.get(x, 0) for x in ('pl', 'pr', 'cl', 'cr')), 1); shr += 1
print('inner sides', inner, 'narrowed', shr, 'bus lanes', sum(1 for e in E if e.get('bl')))
# ---- 4. the trench: round everything that runs below the streets
yk = lambda k: (N[E[k]['a']].get('y', 0) + N[E[k]['b']].get('y', 0)) / 2
sh = []; ramps = []; YR = []
def rampy(k):                                    # (each low street's line with its heights, every 8 m: the walls beside it)
    e = E[k]; q = LineString(M(e['p'])); L_ = q.length; ya, yb = N[e['a']].get('y', 0), N[e['b']].get('y', 0); n = max(2, int(L_ / 8)); o = []
    for i in range(n + 1):
        d = i / n * L_; p = q.interpolate(d); y = ya + (yb - ya) * i / n
        if e.get('yp'): y = next((a[1] + (b[1] - a[1]) * (d - a[0]) / (b[0] - a[0]) for a, b in zip(e['yp'], e['yp'][1:]) if d <= b[0] + .06), y)
        o.append([round(p.x, 2), round(p.y, 2), round(y, 2)])
    return o
for k in sorted(low | lk):
    e = E[k]; q = LineString(M(e['p'])); w = e['w'] / 2; ya, yb = N[e['a']].get('y', 0), N[e['b']].get('y', 0)
    if k in low: sh.append(q.buffer(w + 2.2, cap_style=2, join_style=2)); continue
    if not (ya or yb): continue
    if e.get('yl'):
        z_ = [d for d, y in e['yp'] if y > -.03]; s = substring(q, 0, z_[0] if z_ and z_[0] > 1 else q.length); ramps.append((k, s)); sh.append(s.buffer(w + .8, cap_style=2, join_style=2)); continue
    t0, t1 = 0, 1                                    # (from where the ramp starts down)
    if ya > -.03: t0 = min(1, (.03 + ya) / max(.01, ya - yb))
    if yb > -.03: t1 = max(0, 1 - (.03 + yb) / max(.01, yb - ya))
    if t1 > t0: s = substring(q, t0, t1, normalized=True); ramps.append((k, s)); sh.append(s.buffer(w + .8, cap_style=2, join_style=2))
river = []
for r in L('water'):
    g = wkb.loads(r['geometry'])
    if g.geom_type in ('Polygon', 'MultiPolygon'):
        for a in rings(g):
            q = Polygon([P(p) for p in a.exterior.coords]).buffer(0)
            if 300 < q.area < 2e5 and q.intersects(LineString([(1700, 700), (1900, 700)]).buffer(300)) and max(q.bounds[2] - q.bounds[0], q.bounds[3] - q.bounds[1]) > 200: river.append(q)
river = unary_union(river); zone = Polygon([(1170, -950), (2600, -950), (2600, 1720), (1170, 1720)])
rl = [q for q in rails if q.length > 5]; sh += [q.buffer(4.2) for q in rl]; sh.append(river.buffer(1.2))
tr = unary_union(sh).buffer(7, join_style=2).buffer(-7, join_style=2).intersection(zone); tr = max(rings(tr), key=lambda a: a.area).simplify(.25)
tr = Polygon(tr.exterior, [h for h in tr.interiors if Polygon(h).area > 250])
# (no steps in its walls where a road gets wider: the notches filled over 40 m, short of the streets above)
up_ = unary_union([LineString(M(e['p'])).buffer(e['w'] / 2 + 2.6) for e in E if e.get('az') and not N[e['a']].get('y') and not N[e['b']].get('y')])
fl_ = tr.buffer(60, join_style=1, quad_segs=24).buffer(-60, join_style=1, quad_segs=24).intersection(tr.buffer(2.3)).difference(up_).intersection(zone); tr = unary_union([tr, fl_]).buffer(.4).buffer(-.4); tr = max(rings(tr), key=lambda a: a.area); tr = Polygon(tr.exterior, [h for h in tr.interiors if Polygon(h).area > 250]).simplify(.12)
rnd = lambda q: [[round(a, 2), round(b, 2)] for a, b in q]
cut = []; tnl = []
for k in range(e0, len(E)):
    e = E[k]; q = LineString(M(e['p']))
    if e.get('yp') and not e.get('yl'):
        g = [a for a, b in e['yp'] if b < -.03]
        if len(g) < 2: continue
        s = substring(q, max(0, g[0] - 3) if g[0] else 0, min(q.length, g[-1] + 3)); cut.append(s.buffer(e['w'] / 2 + .5, cap_style=2, join_style=2))
    if k in tun: tnl.append(dict(p=rnd(q.coords), w=e['w']))
cut = unary_union(cut).buffer(1.2, join_style=2).buffer(-1.2, join_style=2); cut = [c.simplify(.1) for c in (rings(cut) if not cut.is_empty else [])]
bnds = tr.bounds; print('trench', [round(v) for v in bnds], round(tr.area), 'holes', len(tr.interiors), 'rails', len(rl), 'river', round(river.area))
# (what crosses it level with the streets: the decks, their streets' own width with the walks beside)
fbd = [LineString(q.coords).buffer(1.8, cap_style=2) for q, br, c in foot if br and c in ('cycleway', 'path')]; dks = []; allcut = unary_union([tr] + cut)
for k in range(len(E)):
    e = E[k]; q = LineString(M(e['p']))
    if k in low or k in tun or N[e['a']].get('y') or N[e['b']].get('y'): continue
    if e.get('yp'): continue
    if q.intersection(allcut).length > 1.5: e['dk'] = 1
    if e.get('dk'):
        for f in ('ml', 'mr', 'pl', 'pr', 'gl', 'gr'): e.pop(f, None)
        dks.append(q.buffer(e['w'] / 2 + max(e.get('sl', 0), e.get('sr', 0)) + .4, cap_style=2, join_style=2))
dk = unary_union(dks); dk = unary_union([dk] + [f for f in fbd if f.distance(dk) < 6]).buffer(4, join_style=2).buffer(-4, join_style=2).intersection(allcut.buffer(1.5, join_style=2)); dk = [a.simplify(.1) for a in rings(dk) if a.area > 20]
SR = [Polygon(a) for n in feet if n.startswith('station') for a in feet[n]]; dk = [a for a in rings(unary_union(dk + [q.buffer(.3, join_style=2) for q in SR]).buffer(1.2, join_style=2).buffer(-1.2, join_style=2))]      # (the station's two halls: floors level with the streets)
# (no pavement where a street's edge hangs over an open underpass)
cu = unary_union(cut).difference(unary_union(dk)) if cut else Polygon()
for k in range(e0, len(E)):
    e = E[k]
    if k in low or k in tun or e.get('yp'): continue
    for sd, sg in (('sl', 1), ('sr', -1)):
        if e.get(sd, 0) < .5: continue
        q = LineString(M(e['p'])).offset_curve(-sg * (e['w'] / 2 + e[sd] / 2)); q2 = LineString(M(e['p'])).offset_curve(sg * (e['w'] / 2 + e[sd] / 2))
        if (q if sg > 0 else q).intersection(cu).length > 1: e[sd] = 0; print('no pavement', k, sd)
tun_u = unary_union([LineString(t['p']).buffer(t['w'] / 2 + 1, cap_style=2) for t in tnl])
Z0 = Polygon([(1160, -950), (2600, -950), (2600, 1720), (1160, 1720)]); land = [a for a in rings(Z0.difference(allcut)) if a.area > .5]
for k in range(len(E)):
    if N[E[k]['a']].get('y') or N[E[k]['b']].get('y'): YR.append(dict(k=k, p=rampy(k), w=E[k]['w'], t=0 if k in low else 2 if k in tun else 3 if E[k].get('yp') and not E[k].get('yl') else 1))
# the walls' tops: [ax, az, bx, bz, ya, yb, kind] (0 the trench's edge, 1 an underpass's, 2 a deck's, 3 a ramp's side)
par = []; dku = unary_union(dk); lows = [(LineString([(a, b) for a, b, _ in q['p']]), q) for q in YR]
def ylow(x, z, m=.4):                                 # (the highest low street within m of its asphalt at a point)
    b = None; p = Point(x, z)
    for l, q in lows:
        if l.distance(p) < q['w'] / 2 + m: i = min(range(len(q['p'])), key=lambda i: math.dist(q['p'][i][:2], (x, z))); y = q['p'][i][2]; b = y if b is None or y > b else b
    return b
def segs(R, step, closed=True):
    R = list(R); R = R + [R[0]] if closed and R[0] != R[-1] else R
    for a, b in zip(R, R[1:]):
        n = max(1, round(math.dist(a[:2], b[:2]) / step))
        for i in range(n): yield [a[j] + (b[j] - a[j]) * i / n for j in range(len(a))], [a[j] + (b[j] - a[j]) * (i + 1) / n for j in range(len(a))]
for g, kind in [(tr, 0)] + [(c, 1) for c in cut]:
    for R in [g.exterior] + list(g.interiors):
        for a, b in segs(R.coords[:-1], 4):
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            end = abs(m[1] + 950) < 1 or abs(m[1] - 1720) < 1; y = None if end else ylow(*m, .1); on = dku.buffer(-.3).contains(Point(m))
            if y is not None and y > -2.2: continue
            par.append([*a, *b, 0, 0, kind + (10 if on else 0) + (20 if y is not None else 0)])       # (+10 under a deck, +20 a mouth: a street passes below)
for g in dk:
    for R in [g.exterior] + list(g.interiors):
        for a, b in segs(R.coords[:-1], 4):
            m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if not allcut.buffer(-.2).contains(m) or any(s.distance(m) < 1 for s in SR): continue
            par.append([*a, *b, 0, 0, 2])
for l, q in lows:
    if q['t'] != 1: continue
    for sg in (1, -1):
        o = l.offset_curve(sg * (q['w'] / 2 + .35))
        for a, b in [t for c in (o.geoms if o.geom_type[0] == 'M' else [o]) for t in segs(c.coords, 6, False)]:
            m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if not tr.buffer(-.5).contains(m) or any(k is not q and l2.distance(m) < k['w'] / 2 + .3 for l2, k in lows): continue
            ya, yb = (min(q['p'], key=lambda p: math.dist(p[:2], c))[2] for c in (a, b))
            if (ya + yb) / 2 < YT + .5 or dku.contains(m) and (ya + yb) / 2 > -1: continue
            par.append([*a, *b, ya, yb, 3])
# (no parapet across a street's own asphalt at that height: +100)
hi = [(LineString(M(e['p'])), e['w'] / 2, None) for k, e in enumerate(E) if k >= e0 and k not in low and k not in tun and not N[e['a']].get('y') and not N[e['b']].get('y')] + [(l, q['w'] / 2, q['p']) for l, q in lows if q['t'] != 2]
from shapely import STRtree
tree_ = STRtree([l for l, _, _ in hi]); nb = 0
for p in par:
    s = LineString([p[:2], p[2:4]]); y = (p[4] + p[5]) / 2
    for i in tree_.query(s.buffer(6)):
        l, w, h = hi[i]
        if l.distance(s) > w - .25: continue
        yy = 0 if h is None else min(h, key=lambda t: math.dist(t[:2], s.centroid.coords[0]))[2]
        if abs(yy - y) < 1.2: p[6] += 100; nb += 1; break
print('open walls', nb, 'of', len(par))
par = [[round(v, 2) for v in p] for p in par]
plat = []
for q in L('infrastructure'):
    if 'platform' in q['class'] and wkb.loads(q['geometry']).geom_type == 'Polygon':
        a = Polygon([P(p) for p in wkb.loads(q['geometry']).exterior.coords])
        if tr.contains(a.centroid) and a.area > 60: plat.append(rnd(a.exterior.coords[:-1]))
# (no walking path across the trench or on a bridge: the model has those)
W = []; edgesNew = unary_union([LineString(M(E[k]['p'])).buffer(.1) for k in range(e0, len(E))])
old = [LineString(M(w['p'])) for w in base['walk'] if len(w['p']) > 1 and max(p[0] for p in w['p']) > 12000]
for w in RD['walk']:
    q = LineString(M(w['p']))
    if q.intersects(tr) or any(q.intersects(c) for c in cut) or any(o.distance(q.interpolate(.5, normalized=True)) < .4 for o in old): continue
    W.append(w)
base['walk'] += W
fb = [dict(p=rnd(q.coords), c=c) for q, br, c in foot if br and q.length > 6 and tr.buffer(60).intersects(q) or br and q.length > 6 and math.dist(q.centroid.coords[0], (1605, 280)) < 80]
# ---- the tiles and the index
for f in glob.glob(OUT + '/az_*.json.txt'): os.remove(f)
have0 = set()
for t in ix0['tiles']:
    if t['i'] * t['s'] < 900: continue
    for b in json.load(open(f"{OUT}/{t['f']}.json.txt"))['buildings']: have0.add((round(sum(p[0] for p in b['o']) / len(b['o']) / 40), round(sum(p[1] for p in b['o']) / len(b['o']) / 40)))
nb = 0; tiles = []; TW = []; AZT = {}      # (one file for all: the published page holds at most 512 files)
old_b = unary_union([Polygon([(x / 10, z / 10) for x, z in b['o']]).buffer(-.5) for t in ix0['tiles'] if t['i'] * t['s'] >= 900 for b in json.load(open(f"{OUT}/{t['f']}.json.txt"))['buildings'] if len(b['o']) > 2])
# (a house that stands into a street, by the map's own small errors, is cut back to 1.4 m from the asphalt)
from shapely import STRtree
RZ = [LineString(M(e['p'])).buffer(e['w'] / 2 + 1.4, cap_style=2) for e in E if not e.get('lo') and not e.get('yp') and max(p[0] for p in e['p']) > 12800]; RT = STRtree(RZ); NT = [0, 0.0]
def trim(b):
    q = Polygon([(x / 10, z / 10) for x, z in b['o']]).buffer(0); z_ = [RZ[i] for i in RT.query(q) if RZ[i].intersects(q)]
    if not z_: return
    d = q.difference(unary_union(z_)).buffer(-.4, join_style=2).buffer(.4, join_style=2); d = max(getattr(d, 'geoms', [d]), key=lambda g: g.area)
    if d.is_empty or q.area - d.area < .3 or d.area < .55 * q.area: return
    b['o'] = [[round(x * 10), round(z * 10)] for x, z in d.simplify(.15).exterior.coords[:-1]]; NT[0] += 1; NT[1] = max(NT[1], 1 - d.area / q.area)
for t in IX['tiles']:
    J = json.load(open(f"{T}/{t['f']}.json.txt")); K = []
    for b in J['buildings']:
        q = Polygon([(x / 10, z / 10) for x, z in b['o']]).buffer(0)
        if q.centroid.x < 1000 or old_b.intersects(q) and old_b.intersection(q).area > .3 * q.area or q.intersection(tr).area > 30: continue
        if b['h'] >= 85: TW.append(dict(o=[[x / 10, z / 10] for x, z in b['o']], h=b['h'], y=b.get('base') or 0, n=b.get('name') or ''))      # (the towers round it: in the model, seen from the whole city)
        else: trim(b); K.append(b)
    J['buildings'] = K; J['trees'] = []; J['poi'] = []
    if not K: continue
    nb += len(K); f = 'az_%d_%d' % (t['i'], t['j']) + ('' if t['s'] == 250 else 's'); AZT[f] = json.dumps(J, ensure_ascii=False, separators=(',', ':'))
    tiles.append(dict(t, f=f, n=len(K), hmax=round(max(b['h'] for b in K))))
print('cut back', NT); json.dump(AZT, open(OUT + '/azt.json.txt', 'w'), ensure_ascii=False, separators=(',', ':')); ix0['tiles'] += tiles; pk = [a for a in IX['park'] if not Polygon(M(a['o'])).buffer(0).intersects(tr) and min(p[0] for p in a['o']) > 13000]; ix0['park'] += pk; ix0['azX'] = 1300
rda = unary_union([LineString(M(E[k]['p'])).buffer(E[k]['w'] / 2 + .6) for k in range(len(E)) if E[k].get('az') or E[k].get('sf')]).buffer(3).buffer(-3); pk2 = []      # (the parks keep off the new streets)
for a in ix0['park']:
    g = Polygon(M(a['o']), [M(h) for h in a.get('h') or []]).buffer(0)
    if not g.intersects(rda): pk2.append(a); continue
    for q in rings(g.difference(rda).buffer(-.8).buffer(.8)):
        if q.geom_type == 'Polygon' and q.area > 25: q = q.simplify(.1); pk2.append(dict({k_: v for k_, v in a.items() if k_ not in 'oh'}, o=[[round(x * 10), round(z * 10)] for x, z in q.exterior.coords[:-1]], **({'h': [[[round(x * 10), round(z * 10)] for x, z in h.coords[:-1]] for h in q.interiors]} if q.interiors else {})))
print('parks', len(ix0['park']), 'to', len(pk2)); ix0['park'] = pk2
json.dump(ix0, open(OUT + '/index.json.txt', 'w'), ensure_ascii=False, separators=(',', ':')); json.dump(base, open(OUT + '/roads.json.txt', 'w'), ensure_ascii=False, separators=(',', ':'))
# (trees where nothing stands: thick in the parks and gardens, thinner between the houses and along the walls)
import random; rg = random.Random(5); own = unary_union([Polygon([(x, z) for x, z in b]).buffer(3) for v in feet.values() for b in v] + [Polygon(t['o']).buffer(3) for t in TW if len(t['o']) > 2])
bl = [Polygon([(x / 10, z / 10) for x, z in b['o']]).buffer(2.6) for t in tiles + ix0['tiles'] if (t['i'] + 1) * t['s'] > 1300 for b in (json.loads(AZT[t['f']]) if t['f'] in AZT else json.load(open(f"{OUT}/{t['f']}.json.txt")))['buildings'] if len(b['o']) > 2]; bl = unary_union(bl)
rdz = unary_union([LineString(M(E[k]['p'])).buffer(E[k]['w'] / 2 + max(E[k].get('sl', 0), E[k].get('sr', 0)) + 1.2) for k in range(len(E)) if max(p[0] for p in E[k]['p']) > 12800] + [LineString(M(w['p'])).buffer(1.8) for w in base['walk'] if len(w['p']) > 1 and max(p[0] for p in w['p']) > 12800])
fr_ = Polygon([(1315, -560), (2440, -560), (2440, 1290), (1315, 1290)]).difference(unary_union([bl, own, rdz, allcut.buffer(3), Point(1734, 219).buffer(44)])); prk = unary_union([Polygon(M(a['o'])).buffer(0) for a in ix0['park']]); import shapely.prepared as SP; # (the open ground between the houses: strips of earth and shrubs along the trench, asphalt lots with marked bays, bare earth; the rest is paved)
mal = [Polygon(o) for k, v in feet.items() if k in ('מרכז עזריאלי',) for o in v] or [Point(1660, 390).buffer(60)]
op_ = fr_.difference(unary_union([m.buffer(48) for m in mal])).difference(prk.buffer(1.5)); op_ = op_.buffer(-3.2).buffer(3.2); strip = op_.intersection(allcut.buffer(26)); rest = op_.difference(allcut.buffer(27.5)).difference(bl.buffer(1.6)).buffer(-5.5).buffer(5.5)
sim = lambda g, a: [q for q in (getattr(g, 'geoms', [g])) if q.geom_type == 'Polygon' and q.area > a]; EARTH, LOTS, BAYS, LINES, DRV, LTR = [], [], [], [], [], []
from shapely.ops import nearest_points
EARTH += [q.simplify(.4) for q in sim(strip, 60)]
for q in sim(rest, 220):
    mr = q.minimum_rotated_rectangle.exterior.coords; e_ = max(zip(mr, mr[1:]), key=lambda t: math.dist(*t)); an = math.atan2(e_[1][1] - e_[0][1], e_[1][0] - e_[0][0]); c_ = q.centroid
    if rg.random() < (.35 if q.area < 6000 else 0): EARTH.append(q.simplify(.4)); continue
    # (a car park: squared to its own axis, rows of bays 5 m deep on both sides of 6.4 m lanes, a planted island every ninth bay, a way out to the nearest street)
    R_ = math.dist((q.bounds[0], q.bounds[1]), (q.bounds[2], q.bounds[3])) / 2 + 9; ca, sa = math.cos(an), math.sin(an); W_ = lambda u, v: (c_.x + ca * u - sa * v, c_.y + sa * u + ca * v); rc = lambda u0, v0, u1, v1: Polygon([W_(u0, v0), W_(u1, v0), W_(u1, v1), W_(u0, v1)]); inn = SP.prep(q.buffer(.5)); cel = []
    for j in range(-int(R_ / 16.4) - 1, int(R_ / 16.4) + 2):
        for v0, v1 in ((-3.2, 3.2), (3.2, 8.2), (-8.2, -3.2)):
            for i in range(-int(R_ / 2.6), int(R_ / 2.6) + 1):
                r_ = rc(i * 2.6 - .01, j * 16.4 + v0 - .01, i * 2.6 + 2.61, j * 16.4 + v1 + .01)
                if inn.contains(r_): cel.append(r_)
    lot = unary_union(cel).buffer(-3.9, join_style=2).buffer(3.9, join_style=2) if cel else Polygon(); lot = [g for g in sim(lot.buffer(9).buffer(-9).intersection(q.buffer(.3)).simplify(.5).buffer(-1.5).buffer(1.5).simplify(.05), 330)] if not lot.is_empty else []      # (its stepped sides straightened)
    if not lot: EARTH.append(q.simplify(.4)); continue
    for g in lot:
        k = min((k for k in range(len(E)) if not N[E[k]['a']].get('y') and not N[E[k]['b']].get('y') and E[k]['type'] != 'motorway' and not E[k].get('dk')), key=lambda k: LineString(M(E[k]['p'])).distance(g)); l_ = LineString(M(E[k]['p'])); a_, b_ = nearest_points(g.exterior, l_); o_ = np_((b_.x - a_.x, b_.y - a_.y)); D_ = a_.distance(b_)
        drv = Polygon([(a_.x - o_[0] * 3 + o_[1] * 3.1 * t, a_.y - o_[1] * 3 - o_[0] * 3.1 * t) for t in (1, -1)] + [(b_.x + o_[1] * 3.1 * t, b_.y - o_[0] * 3.1 * t) for t in (-1, 1)])
        if D_ < 60 and not drv.intersects(bl.buffer(-1.5)) and not drv.intersects(allcut): DRV.append(drv)
        dz = unary_union(DRV) if DRV else Polygon(); ins = SP.prep(g.buffer(-.1)); isl_ = []
        for j in range(-int(R_ / 16.4) - 1, int(R_ / 16.4) + 2):
            for v0, v1, sd in ((3.2, 8.2, 1), (-8.2, -3.2, -1)):
                for i in range(-int(R_ / 2.6), int(R_ / 2.6) + 1):
                    u, v = i * 2.6 + 1.3, j * 16.4; b_x = rc(i * 2.6, v + v0, i * 2.6 + 2.6, v + v1)
                    if not ins.contains(b_x.buffer(-.15)) or b_x.intersects(dz): continue
                    if i % 9 == 8: isl_.append(rc(i * 2.6 + .3, v + v0 + .3, i * 2.6 + 2.3, v + v1 - (0 if sd < 0 else .3)).buffer(-.5).buffer(.5)); m_ = b_x.centroid; LTR.append([round(m_.x, 1), round(m_.y, 1), 0]); continue
                    for u_ in (i * 2.6, i * 2.6 + 2.6): LINES.append([round(t, 2) for p_ in (W_(u_, v + v0 + .1), W_(u_, v + v1 - .1)) for t in p_])
                    m_ = b_x.centroid; BAYS.append([round(m_.x, 1), round(m_.y, 1), round(math.atan2(-sa, ca), 3)])
        LOTS.append(g.difference(unary_union(isl_)) if isl_ else g)
LINES = [list(t) for t in dict.fromkeys(map(tuple, LINES))]; bayz = unary_union([Point(b[0], b[1]).buffer(2.6) for b in BAYS]); print('earth', len(EARTH), 'lots', len(LOTS), 'bays', len(BAYS))
json.dump([[[round(x, 2), round(z, 2)] for x, z in q.exterior.coords] for q in rings(bl.buffer(-2.6, join_style=2))], open(os.path.join(D, 'raw-az-bl.json'), 'w'))      # (the houses, for az_surf.py)
rp = lambda q: [[[round(x, 2), round(z, 2)] for x, z in list(h.coords)[:-1]] for h in [q.exterior] + list(q.interiors)]; eu = SP.prep(unary_union(EARTH)); lu = SP.prep(bayz); LT = SP.prep(unary_union(LOTS))
ff, pf, nb_ = SP.prep(fr_), SP.prep(prk), SP.prep(bl.buffer(7)); TREES = []
for i in range(1315, 2440, 9):
    for j in range(-560, 1290, 9):
        x, z = i + rg.uniform(-3.5, 3.5), j + rg.uniform(-3.5, 3.5); p = Point(x, z)
        if not ff.contains(p): continue
        if lu.contains(p): continue
        q = .46 if eu.contains(p) else .07 if LT.contains(p) else .42 if pf.contains(p) else .30 if nb_.contains(p) else .10
        if rg.random() < q: TREES.append([round(x, 1), round(z, 1), rg.choice((0, 0, 0, 1, 2, 2))])
TREES = [t for t in TREES if not any(Point(t[0], t[1]).within(d) for d in DRV)] + [[x, z, rg.choice((0, 1, 2))] for x, z, _ in LTR]; print('trees', len(TREES), 'ways in', len(DRV))
SAR = []
for q in parts:
    g = wkb.loads(q['geometry']); c = P((g.centroid.x, g.centroid.y))
    if math.dist(c, (1391, 628)) < 25: SAR += [dict(o=rnd([P(p) for p in a.exterior.coords[:-1]]), y=q.get('min_height') or 0, h=q['height']) for a in rings(g)]
# (the two tracks the trains run on, by the station's platforms, every 12 m; and where they stop)
from shapely.ops import linemerge
tz = Polygon([(1160, -948), (2600, -948), (2600, 1718), (1160, 1718)]); lm = linemerge([LineString(q.coords) for q in rails if q.length > 1]); lm = [q for q in getattr(lm, 'geoms', [lm]) if q.length > 2000]; TRK = []
for q in lm:
    c = q.intersection(tz); c = max(c.geoms, key=lambda t: t.length) if c.geom_type[0] == 'M' else c
    if c.coords[0][1] < c.coords[-1][1]: c = LineString(list(c.coords)[::-1])
    pc = unary_union([Polygon(t) for t in plat if 300 < Polygon(t).centroid.y < 900]).centroid; n_ = int(c.length / 12)
    TRK.append(dict(p=[[round(v, 2) for v in c.interpolate(i / n_, normalized=True).coords[0]] for i in range(n_ + 1)], stop=round(c.project(pc), 1), off=round(c.distance(pc), 1)))
print('tracks', [(len(t['p']), t['stop'], t['off']) for t in TRK])
A = dict(tracks=TRK, trees=TREES, bays=BAYS, lots=[], lot2=[rp(q) for q in LOTS], drv=[rp(q) for q in DRV], earth=[rp(q) for q in EARTH], lines=LINES, par=par, plat=plat, tw=TW, sar=SAR, attribution='© OpenStreetMap contributors (ODbL), Overture Maps Foundation', yt=YT, yu=YU, cut=[rnd(c.exterior.coords[:-1]) for c in cut], tn=tnl, land=[[rnd(a.exterior.coords[:-1])] + [rnd(h.coords[:-1]) for h in a.interiors] for a in land], deck=[rnd(a.exterior.coords[:-1]) for a in dk], ramps=YR, trench=[rnd(tr.exterior.coords[:-1])] + [rnd(h.coords[:-1]) for h in tr.interiors], river=[rnd(a.exterior.coords[:-1]) for a in rings(river)],
         rails=[rnd(q.simplify(.1).coords) for q in rl], fb=fb, feet=feet, hide=hide)
json.dump(A, open(OUT + '/az.json.txt', 'w'), ensure_ascii=False, separators=(',', ':'))
print('new edges', len(em), 'nodes', len(N) - n0, 'splits', split, 'buildings', nb, 'tiles', len(tiles), 'walks', len(W), 'parks', len(pk), 'low', len(low), 'links', len(lk), 'sizes', os.path.getsize(OUT + '/roads.json.txt'), os.path.getsize(OUT + '/az.json.txt'))
print({k: len(v) for k, v in feet.items()}, [(round(q['p'][0][0]), round(q['p'][0][1]), round(q['p'][-1][0]), round(q['p'][-1][1]), q['c']) for q in fb])

"""OpenStreetMap as it is, the one source of every road: osm_ref.json.gz {way id: tags, line in the game's metres}, from the raw downloads
(raw-core.json, Overpass; raw-az-segment.pkl, Overture's copy of OSM's own ways round Azrieli, with raw-az-osm.json, their tags).
Data (c) OpenStreetMap contributors, ODbL.  Run: python tools/tlv/osm_ref.py"""
import collections, gzip, heapq, json, math, os, pickle, shapely
from shapely.geometry import LineString
from shapely.ops import substring
D = os.path.dirname(os.path.abspath(__file__)); X = lambda lo, la: (round((lo - 34.7741) * 111320 * math.cos(math.radians(32.0778)), 2), round((32.0778 - la) * 110574, 2))
DRIVE = {'motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street', 'service', 'road'}; DRIVE |= {k + '_link' for k in ('motorway', 'trunk', 'primary', 'secondary', 'tertiary')}
KEEP = 'highway lanes lanes:forward lanes:backward oneway width turn:lanes turn:lanes:forward turn:lanes:backward junction bridge tunnel layer maxspeed sidewalk sidewalk:left sidewalk:right sidewalk:both name service covered lanes:psv access'.split()
def main():
    R = json.load(open(D + '/raw-core.json'))['elements']; P = {n['id']: X(n['lon'], n['lat']) for n in R if n['type'] == 'node'}; W = {}
    for w in R:
        t = w.get('tags', {})
        if w['type'] == 'way' and t.get('highway') in DRIVE | {'pedestrian'}: W[str(w['id'])] = dict(t={k: t[k] for k in KEEP if k in t}, L=[[P[n] for n in w['nodes'] if n in P]], src='overpass')
    T = json.load(open(D + '/raw-az-osm.json')); nt = 0
    if os.path.exists(D + '/raw-az-osm2.json'): T.update(json.load(open(D + '/raw-az-osm2.json')))
    for s in pickle.load(open(D + '/raw-az-segment.pkl', 'rb')):
        r = next((q for q in s['sources'] if q['dataset'] == 'OpenStreetMap'), None)
        if s['subtype'] != 'road' or not r: continue
        i = r['record_id'].split('@')[0]; i = i[1:] if i[0] == 'w' else i
        t = T.get(i) if r['record_id'][0] == 'w' else None      # (the Ayalon is one relation there: no tags of a way's)
        if t is None:
            if s['class'] not in DRIVE: continue
            nt += 1; t = dict(highway=s['class'] + ('_link' if s.get('subclass') == 'link' else ''), notags=1)
        if t.get('highway') == 'construction': t = dict(t, highway=s['class'], building=1)      # (being built today: the game has it as it will be)
        if t.get('highway') not in DRIVE | {'pedestrian'}: continue
        W.setdefault(i, dict(t={k: t[k] for k in KEEP + ['notags', 'building'] if k in t}, L=[], src='overture'))['L'].append([X(*c) for c in shapely.from_wkb(bytes(s['geometry'])).coords])
    gzip.open(D + '/osm_ref.json.gz', 'wt').write(json.dumps(W, ensure_ascii=False, separators=(',', ':'), sort_keys=True)); print(len(W), 'ways; without tags', nt)
# ---- the game's streets put on OSM's own lines, with the profile of OSM's tags. What a tag doesn't say comes from here (ROADS_RULES.md)
ONEWAY = dict(motorway=4, trunk=3, primary=3, secondary=2, tertiary=1); LINK = 1      # (lanes of a one-way street; every other kind 1)
def lanes(t, typ):                                 # -> lanes that go, lanes that come, does a tag say so, one lane for both ways
    num = lambda k: int(t[k]) if str(t.get(k, '')).isdigit() and int(t[k]) else 0; one = t.get('oneway') in ('yes', '1', '-1') or t.get('junction') == 'roundabout'; n = num('lanes'); link = typ.endswith('_link')
    if one: return n or (LINK if link else ONEWAY.get(typ, 1)), 0, bool(n), False
    f, b = num('lanes:forward'), num('lanes:backward')
    if f and b: return f, b, True, False
    if n == 1: return 1, 1, True, True
    if n: f = f or (n - b if b else (n + 1) // 2); return f, n - f, True, False
    return 1, 1, False, False
def apply(J):
    W = json.load(gzip.open(D + '/osm_ref.json.gz', 'rt')); E, N = J['edges'], J['nodes']; XY = [(n['x'] / 10, n['z'] / 10) for n in N]; PT = {}; G = collections.defaultdict(dict); key = lambda p: (round(p[0] * 20), round(p[1] * 20))
    for i, w in W.items():
        for l in w['L']:
            for a, b in zip(l, l[1:]):
                ka, kb = key(a), key(b); PT[ka] = tuple(a); PT[kb] = tuple(b)
                if ka != kb: G[ka][kb] = G[kb][ka] = (math.dist(a, b), i)
    DIR = {(key(a), key(b)) for w in W.values() for l in w['L'] for a, b in zip(l, l[1:])}; 
    en = [key(q) for w in W.values() for l in w['L'] if len(l) > 1 for q in (l[0], l[-1])]; et = shapely.STRtree([shapely.Point(PT[k]) for k in en])      # (ends a few metres apart, face to face, that the data's edge or a tag left unjoined: one street)
    for i, k in enumerate(en):
        for j in et.query(shapely.Point(PT[k]).buffer(6)):
            if en[j] != k and en[j] not in G[k]: G[k][en[j]] = G[en[j]][k] = (math.dist(PT[k], PT[en[j]]) * 2 + 2, None)
    KS = list(PT); T = shapely.STRtree([shapely.Point(PT[k]) for k in KS]); nn = [KS[T.nearest(shapely.Point(p))] for p in XY]; nn[2066] = key(max((q for l in W['1106734981']['L'] for q in l), key=lambda q: q[0])); XY[2066] = PT[nn[2066]]; N[2066]['x'], N[2066]['z'] = XY[2066][0] * 10, XY[2066][1] * 10;      # (Uzi Hitman: where OSM turns the street back)
    own = collections.defaultdict(list); st = collections.Counter(); note = []
    def path(a, b, P):
        if a == b: return None
        q = LineString(P); dq = {}; B = {}; H = [(0, a)]; S = {a: 0}
        while H:
            d, u = heapq.heappop(H)
            if d > S[u]: continue
            if u == b: break
            if d > q.length * 6 + 120: return None
            for v, (w, i) in G[u].items():
                if v not in dq: dq[v] = q.distance(shapely.Point(PT[v]))
                c = d + w * (1 + 3 * dq[v])
                if c < S.get(v, 1e9): S[v] = c; B[v] = u; heapq.heappush(H, (c, v))
        if b not in B: return None
        o = [b]
        while o[-1] != a: o.append(B[o[-1]])
        return o[::-1]
    for k, e in enumerate(E):
        P = [XY[e['a']]] + [(x / 10, z / 10) for x, z in e['p'][1:-1]] + [XY[e['b']]]
        if e['a'] == e['b'] or math.dist(P[0], P[-1]) < .05 and len(P) < 3: st['loops'] += 1; continue
        r = path(nn[e['a']], nn[e['b']], P); lo = e.get('yp') or N[e['a']].get('y') or N[e['b']].get('y')
        if not r: st['no path'] += 1; note.append((k, 'no path', e.get('name'), tuple(map(round, P[0])))); continue
        Q = [PT[u] for u in r]; q = LineString(Q); h = shapely.hausdorff_distance(q, LineString(P), .1)
        if h > 13 or h > 4 and not lo and h > .45 * q.length: st['another way'] += 1; note.append((k, 'far', e.get('name'), tuple(map(round, P[0])), round(h, 1))); continue
        c = collections.Counter()
        for a, b in zip(r, r[1:]): c[G[a][b][1]] += G[a][b][0] if G[a][b][1] else 0
        if not c.most_common(1)[0][0]: st['no path'] += 1; note.append((k, 'only a join', e.get('name'))); continue
        e['way'] = c.most_common(1)[0][0]; e['osm'] = Q; own[e['a']].append(k); own[e['b']].append(k); st['on their OSM line'] += 1
    for n, L in own.items():
        if math.dist(XY[n], PT[nn[n]]) < 13 and not N[n].get('y'): N[n]['x'], N[n]['z'] = PT[nn[n]][0] * 10, PT[nn[n]][1] * 10
    same = collections.defaultdict(collections.Counter)      # (a piece without the tag: as most of the same street's pieces that have it, then by its kind)
    for w in W.values():
        t = w['t']; v = lanes(t, t['highway'])
        if v[2] and t.get('name'): same[t['name'], t['highway'], v[1] == 0][v[:2]] += sum(math.dist(a, b) for l in w['L'] for a, b in zip(l, l[1:]))
    for k, e in enumerate(E):
        if 'way' not in e or e.get('mp') or e.get('ctr') or e.get('wk'): st['profile kept (Dizengoff Center, or no way)'] += 1; continue
        if not (e.get('yp') or N[e['a']].get('y') or N[e['b']].get('y')): e['p'] = [[x * 10, z * 10] for x, z in e['osm']]
        else:                                      # (it may stand beside OSM's line only where that runs inside the road it joins)
            st['a sunken road: its line by the lane it joins'] += 1; q = LineString(e['osm']); hw = lambda g: min(g['w'], sum(lanes(W[g['way']]['t'], g['type'])[:2]) * g['lw'] if W[g['way']]['t'].get('lanes') else 1e9) / 2; h = hw(e); oth = [(LineString(E[j]['osm']), hw(E[j])) for n in (e['a'], e['b']) for i in own[n] for m in (E[i]['a'], E[i]['b']) for j in own[m] if j != k]; o = []
            for x, z in e['p']:
                p = shapely.Point(x / 10, z / 10); f = q.interpolate(q.project(p)); d = p.distance(f)
                m = max([.6] + [h + w + .3 - l.distance(f) for l, w in oth])      # (no further than it takes to stand beside it)
                if d > m: x, z = (f.x + (p.x - f.x) * m / d) * 10, (f.y + (p.y - f.y) * m / d) * 10
                o.append([x, z])
            e['p'] = o
        t = W[e['way']]['t']; f, b, tag, sh = lanes(t, e['type']); e['tag'] = 1 if tag else 0; o = same.get((e.get('name'), e['type'], b == 0)) if not tag else None
        if o: f, b = o.most_common(1)[0][0]
        st['lanes from the tag' if tag else 'lanes as the same street elsewhere' if o else 'lanes by default, ' + e['type']] += 1
        if not tag and (e['type'].startswith('motorway') or e.get('oneway') and not b and t.get('notags')): st['of them left as they were'] += 1; continue
        if t.get('notags') and bool(e.get('oneway')) != (not (f and b)): st['of them left as they were'] += 1; continue
        if not (f and b):                          # (which way: as OSM draws the way)
            fwd = sum(math.dist(p, q) * ((key(p), key(q)) in DIR) - math.dist(p, q) * ((key(q), key(p)) in DIR) for p, q in zip(e['osm'], e['osm'][1:])) >= 0
            if fwd == (t.get('oneway') == '-1'): f, b = 0, f
            if (f > 0) != (e['lf'] > 0) and e.get('oneway'): note.append((k, 'direction', e.get('name'), t.get('oneway'))); st['one way: turned to OSM\'s way'] += 1
        if bool(e.get('oneway')) != (not (f and b)):
            st['one way: put as in OSM'] += 1; note.append((k, 'oneway', e['type'], e.get('name'), t.get('oneway'), t.get('junction')))
            if f and b: e.pop('oneway', None)
            else: e['oneway'] = 'yes'
        if (f, b) != (e['lf'], e['lb']): st['lanes changed'] += 1; note.append((k, 'lanes', e.get('name'), e['lf'], e['lb'], f, b)); e['w'] = round(e['w'] + (f + b - e['lf'] - e['lb']) * e['lw'], 2)
        e['lf'], e['lb'] = f, b
        if sh: e['sh'] = 1
        if t.get('maxspeed'): e['maxspeed'] = t['maxspeed']
        for a, b_ in (('turn:lanes', 'turn'),):
            if t.get(a): e[b_] = t[a]
    return dict(st), note
if __name__ == '__main__': main()

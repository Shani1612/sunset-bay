"""OpenStreetMap as it is, the one source of every road: osm_ref.json.gz {way id: tags, line in the game's metres}, from the raw downloads
(raw-core.json, Overpass; raw-az-segment.pkl, Overture's copy of OSM's own ways round Azrieli, with raw-az-osm.json, their tags).
Data (c) OpenStreetMap contributors, ODbL.  Run: python tools/tlv/osm_ref.py
The tags alone, fresh: python tools/tlv/osm_ref.py tags ANSWER.json (Overpass, [out:json]: way[highway](the box); out tags;)"""
import collections, gzip, heapq, json, math, os, pickle, shapely, sys
from shapely.geometry import LineString
from shapely.ops import substring
D = os.path.dirname(os.path.abspath(__file__)); X = lambda lo, la: (round((lo - 34.7741) * 111320 * math.cos(math.radians(32.0778)), 2), round((32.0778 - la) * 110574, 2))
DRIVE = {'motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street', 'service', 'road'}; DRIVE |= {k + '_link' for k in ('motorway', 'trunk', 'primary', 'secondary', 'tertiary')}
KEEP = 'highway lanes lanes:forward lanes:backward oneway width turn:lanes turn:lanes:forward turn:lanes:backward junction bridge tunnel layer maxspeed sidewalk sidewalk:left sidewalk:right sidewalk:both name service covered access'.split() + \
    [k + d for k in 'lanes:psv lanes:bus psv:lanes bus:lanes turn:lanes change:lanes busway psv bus oneway:psv oneway:bus'.split() for d in ('', ':forward', ':backward')] + 'busway:left busway:right busway:both placement lane_markings motor_vehicle taxi parking:left parking:right parking:both'.split(); KEEP = list(dict.fromkeys(KEEP))
OVER = D + '/../../data/tlv_road_overrides.json'      # (what is painted at the junctions, read from the municipality's pictures: before the tags)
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
def tags(f):                                       # (the tags as they are today, from an Overpass answer: every highway way with its tags. The lines stay)
    W = json.load(gzip.open(D + '/osm_ref.json.gz', 'rt')); n = 0
    for w in json.load(open(f))['elements']:
        i = str(w['id'])
        if w['type'] != 'way' or i not in W or 'highway' not in w.get('tags', {}): continue
        o = W[i]['t']; t = {k: w['tags'][k] for k in KEEP if k in w['tags']}
        if t['highway'] not in DRIVE | {'pedestrian'}: t['highway'] = o['highway']
        if o.get('building'): t['building'] = 1
        n += t != o; W[i]['t'] = t
    gzip.open(D + '/osm_ref.json.gz', 'wt').write(json.dumps(W, ensure_ascii=False, separators=(',', ':'), sort_keys=True)); print(len(W), 'ways; tags changed on', n)
# ---- the game's streets put on OSM's own lines, with the profile of OSM's tags. What a tag doesn't say comes from here (ROADS_RULES.md)
ONEWAY = dict(motorway=4, trunk=3, primary=3, secondary=2, tertiary=1); LINK = 1      # (lanes of a one-way street; every other kind 1)
def lanes(t, typ):                                 # -> lanes that go, lanes that come, does a tag say so, one lane for both ways
    num = lambda k: int(t[k]) if str(t.get(k, '')).isdigit() and int(t[k]) else 0; one = t.get('oneway') in ('yes', '1', '-1') or t.get('junction') == 'roundabout'; n = num('lanes'); link = typ.endswith('_link')
    if one and 'no' in (t.get('oneway:psv'), t.get('oneway:bus')): return max(1, n - 1), 1, bool(n), False      # (buses come against the one-way street, in a lane of their own)
    if one: return n or (LINK if link else ONEWAY.get(typ, 1)), 0, bool(n), False
    f, b = num('lanes:forward'), num('lanes:backward')
    if f and b: return f, b, True, False
    if n == 1: return 1, 1, True, True
    if n: f = f or (n - b if b else (n + 1) // 2); return f, n - f, True, False
    return 1, 1, False, False
def bus(t, f, b, typ):                             # -> the lanes for buses and taxis, of those that go and of those that come: a bit for each, the right lane's first
    num = lambda k: int(t[k]) if str(t.get(k, '')).isdigit() else 0; one = not (f and b); yes = lambda k: t.get(k) in ('yes', 'designated'); o = []
    whole = (t.get('access') in ('no', 'private') and t.get('motor_vehicle') not in ('yes', 'destination', 'permissive') or t.get('motor_vehicle') == 'no') and (yes('bus') or yes('psv'))      # (a street for them only)
    for d, n in (('forward', f), ('backward', b)):
        if not n: o.append(0); continue
        if whole or yes('psv:' + d) and t.get('psv:' + d) == 'designated' or d == 'backward' and t.get('oneway') == 'yes': o.append((1 << n) - 1); continue
        m = 0
        for k in ('psv:lanes', 'bus:lanes'):
            l = (t.get(k + ':' + d) or (t.get(k) if one else '') or '').split('|')[::-1]
            if len(l) == n > 1: m |= sum(1 << i for i, v in enumerate(l) if v == 'designated' or v == 'yes' and 'no' in l)
        c = max(num(k + ':' + d) or (num(k) if one else 0) for k in ('lanes:psv', 'lanes:bus')); lane = ('lane', 'yes', 'designated')
        if any(t.get(k) in lane for k in (('busway', 'busway:both', 'busway:right') if d == 'forward' else ('busway:both', 'busway:left'))): c = max(c, 1)
        if d == 'forward' and one and t.get('busway:left') in lane and n > 1: m |= 1 << n - 1
        o.append(m or ((1 << min(c, n)) - 1 if n > 1 or c and not one else 0))
    return o
LINKS = [('200564222', 1919, 1920, 4), ('1106734991', 1748, 1747, 4)]      # (Begin over Kaplan, both ways)
def apply(J):
    W = json.load(gzip.open(D + '/osm_ref.json.gz', 'rt')); E, N = J['edges'], J['nodes']; XY = [(n['x'] / 10, n['z'] / 10) for n in N]; PT = {}; G = collections.defaultdict(dict); key = lambda p: (round(p[0] * 20), round(p[1] * 20))
    for i, w in W.items():
        for l in w['L']:
            for a, b in zip(l, l[1:]):
                ka, kb = key(a), key(b); PT[ka] = tuple(a); PT[kb] = tuple(b)
                if ka != kb: G[ka][kb] = G[kb][ka] = (math.dist(a, b), i)
    for w, a, b, n in LINKS:                       # (pieces inside a junction that OSM has and the game's network lacked)
        if any((e['a'], e['b']) == (a, b) for e in E): continue
        N[a]['e'].append(len(E)); N[b]['e'].append(len(E)); q = W[w]['L'][0]; W[w]['t'].setdefault('lanes', str(n)); E.append(dict(a=a, b=b, type=W[w]['t']['highway'], name=W[w]['t'].get('name'), lf=n, lb=0, oneway='yes', lw=3.1, w=round(n * 3.1, 2), az=1, p=[[round(v[0] * 10, 2), round(v[1] * 10, 2)] for v in q]))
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
    only = [LineString(l) for w in W.values() if w['t'].get('access') == 'no' and w['t'].get('oneway') == 'yes' and 'designated' in (w['t'].get('psv'), w['t'].get('bus')) for l in w['L'] if len(l) > 1]
    for i, w in W.items():                         # (a bus lane against the traffic that has a line of its own beside the street: that line is the lane, the street has none)
        if w['t'].get('oneway') == 'yes' and 'no' in (w['t'].get('oneway:psv'), w['t'].get('oneway:bus')):
            q = [LineString(l) for l in w['L'] if len(l) > 1]; L_ = sum(l.length for l in q)
            if L_ and sum(l.intersection(b.buffer(9)).length for l in q for b in only) > .6 * L_: w['t'].pop('oneway:psv', None); w['t'].pop('oneway:bus', None); st['a bus lane with a line of its own'] += 1; note.append((i, 'bus lane beside', w['t'].get('name')))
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
        bf, bb = bus(t, f, b, e['type']) if tag or f + b < 3 else (0, 0); d_ = 'turn:lanes'; tf, tb = t.get(d_ + ':forward') or (t.get(d_) if not b else None), t.get(d_ + ':backward')
        fwd = sum(math.dist(p, q) * ((key(p), key(q)) in DIR) - math.dist(p, q) * ((key(q), key(p)) in DIR) for p, q in zip(e['osm'], e['osm'][1:])) >= 0      # (which way: as OSM draws the way)
        if fwd == (t.get('oneway') == '-1'): f, b, bf, bb, tf, tb = b, f, bb, bf, tb, tf
        if not (f and b):
            if (f > 0) != (e['lf'] > 0) and e.get('oneway'): note.append((k, 'direction', e.get('name'), t.get('oneway'))); st['one way: turned to OSM\'s way'] += 1
        if bool(e.get('oneway')) != (not (f and b)):
            st['one way: put as in OSM'] += 1; note.append((k, 'oneway', e['type'], e.get('name'), t.get('oneway'), t.get('junction')))
            if f and b: e.pop('oneway', None)
            else: e['oneway'] = 'yes'
        if (f, b) != (e['lf'], e['lb']): st['lanes changed'] += 1; note.append((k, 'lanes', e.get('name'), e['lf'], e['lb'], f, b)); e['w'] = round(e['w'] + (f + b - e['lf'] - e['lb']) * e['lw'], 2)
        e['lf'], e['lb'] = f, b; e['bf'], e['bb'] = bf, bb; e['tf'], e['tb'] = tf or '', tb or ''
        for a, s_ in (('pl', 'left' if fwd else 'right'), ('pr', 'right' if fwd else 'left')):
            if e.get(a) and 'no' in (t.get('parking:' + s_), t.get('parking:both')): e['w'] = round(e['w'] - e[a], 2); e[a] = 0; st['no parking, by the tag'] += 1
        if t.get('lane_markings') == 'no': e['nm'] = 1
        try: wd = float(str(t.get('width', '')).split()[0])
        except (ValueError, IndexError): wd = 0
        for pk in ((e.get('pl', 0), e.get('pr', 0)), (0, 0)) if wd and not e.get('yp') else ():      # (the width of the tag: the lanes share what the parked cars leave; if that is too little nobody parks there)
            if 2.75 <= (wd - sum(pk)) / (f + b) <= 5.6: e['lw'] = round(min(3.6, (wd - sum(pk)) / (f + b)), 2); e['pl'], e['pr'] = pk; e['w'] = wd; st['width from the tag'] += 1; break
        if sh: e['sh'] = 1
        if t.get('maxspeed'): e['maxspeed'] = t['maxspeed']
    over(J, st, note)
    for k, e in enumerate(E):                      # (a sunk piece with no line of its own in the data: the lanes of the piece it goes on from)
        if 'way' in e or not e.get('yp') or not e.get('oneway'): continue
        for n in (e['a'], e['b']):
            o = [E[i] for i in range(len(E)) if n in (E[i]['a'], E[i]['b']) and i != k]
            if len(o) == 1 and 'way' in o[0] and o[0].get('yp') and o[0].get('name') == e.get('name') and (o[0]['lf'], o[0]['lb']) != (e['lf'], e['lb']) and o[0]['lf'] + o[0]['lb'] < 4 and o[0]['lb'] == e['lb'] == 0:
                e['w'] = round(e['w'] + (o[0]['lf'] - e['lf']) * e['lw'], 2); e['lf'] = o[0]['lf']; st['sunk pieces with the lanes of the next one'] += 1; break
    BW = collections.defaultdict(list); R_ = J.setdefault('restr', []); had = {(r['f'], r['t'], r['k']) for r in R_}      # (the turns that are not allowed: the relations of today)
    for k, e in enumerate(E):
        if 'way' in e: BW[e['way']].append(k)
    for f_, p, t_, kd in json.load(open(D + '/osm_restr.json')):
        end = lambda k, into: [n for n in (E[k]['a'], E[k]['b']) if math.dist(XY[n], p) < 6 and ((E[k]['lf'] if n == E[k]['b'] else E[k]['lb']) if into else (E[k]['lf'] if n == E[k]['a'] else E[k]['lb']))]
        for a in BW[f_]:
            for v in end(a, True):
                for b in BW[t_]:
                    if v in end(b, False) and (a, b, kd) not in had: had.add((a, b, kd)); R_.append(dict(f=a, t=b, v=v, k=kd)); st['turn rules added'] += 1
    return dict(st), note
REV = lambda s: s.split('|')[::-1]
def prof(e, f, b, bf, bb):                         # (another profile for a street: a lane more takes the parked cars' room first; no parking beside a bus lane)
    d = f + b - e['lf'] - e['lb']; one = not (f and b)
    for a, m, n in (('pr', bf, f), ('pl', bb, b)):
        if e.get(a) and (m & 1 or d > 0 and n): e['w'] = round(e['w'] - e[a], 2); e[a] = 0
    if one and d > 0:
        for a in ('pl', 'pr'):
            if e.get(a): e['w'] = round(e['w'] - e[a], 2); e[a] = 0
    if d > 0 and e['lw'] > 3.1: e['w'] = round(e['w'] - (e['lw'] - 3.1) * (e['lf'] + e['lb']), 2); e['lw'] = 3.1
    e['w'] = round(e['w'] + d * e['lw'], 2); e['lf'], e['lb'], e['bf'], e['bb'] = f, b, bf, bb
    if one: e['oneway'] = 'yes'
def over(J, st, note):                             # (the lanes read at the junctions, on the streets they belong to; the rest of the same way has them too, without the pockets)
    if not os.path.exists(OVER): return
    import survey
    E, N = J['edges'], J['nodes']; O = json.load(open(OVER))['ways']; BW = collections.defaultdict(list)
    for k, e in enumerate(E):
        if 'way' in e and not (e.get('mp') or e.get('ctr') or e.get('wk')) and k not in survey.EDGES: BW[e['way']].append(k)
    for w, L in O.items():
        got = {}
        for x in L:
            c = []
            for k in BW[w]:
                e = E[k]; P = [(p[0] / 10, p[1] / 10) for p in e['p']]
                for end in (1, 0):
                    n = N[e['b' if end else 'a']]; q = P[::-1] if end else P; l = LineString(q); a = l.interpolate(min(4, l.length * .3)); b = l.interpolate(min(18, l.length)); h = math.degrees(math.atan2(a.x - b.x, b.y - a.y)) % 360
                    d = math.dist((n['x'] / 10, n['z'] / 10), x['at']); u = abs((h - x['heading'] + 180) % 360 - 180)
                    if d < 14 and u < 60: c.append((d + u / 20, k, end))
            if not c: st['readings without their street'] += 1; note.append((w, 'reading lost', x['name'], x['at'])); continue
            got[min(c)[1:]] = x
        S = {}                                     # (the street between the junctions, each way: without the lanes that only turn off)
        for (k, end), x in got.items():
            e = E[k]; T = REV(x['turn']); B = REV(x['bus']) if x.get('bus') else [''] * len(T); m = sum(1 << i for i, v in enumerate(B) if v); n = x['lanes']; f, b, bf, bb = e['lf'], e['lb'], e['bf'], e['bb']; was = f if end else b
            if not was and m == (1 << n) - 1 or not was and (e['bf'] if f else e['bb']) == (1 << f + b) - 1:      # (against a one-way street: buses only, in a lane of their own)
                prof(e, *((n, b, m, bb) if end else (f, n, bf, m))); e.pop('oneway', None); e['tag'] = 1; e['rd'] = e.get('rd', 0) | (2 if end else 1); e['tf' if end else 'tb'] = x['turn']; st['a lane against a one-way street, for buses'] += 1; continue
            if not was: st['readings against a one-way street'] += 1; note.append((k, 'reading against the way', x['name'], x['at'])); continue
            if x.get('oneway'): f, b, bf, bb = (n, 0, m, 0) if end else (0, n, 0, m)
            elif end: f, bf = n, m
            else: b, bb = n, m
            keep = [i for i, v in enumerate(T) if 'through' in v] or list(range(n))
            if x.get('oneway') or not (f and b):
                least = max(len(keep), min(n, was)); i0, i1 = keep[0], keep[-1]
                while i1 - i0 + 1 < least: i0, i1 = (i0, i1 + 1) if i1 < n - 1 else (i0 - 1, i1)      # (a tag that counts more lanes: the left pocket goes all along, then the right one)
                S.setdefault(end, []).append((i1 - i0 + 1, m >> i0 & (1 << i1 - i0 + 1) - 1))
                if i1 - i0 + 1 < n: e['pk'] = [end, i1 - i0 + 1, m >> i0 & (1 << i1 - i0 + 1) - 1]
            elif m: S.setdefault(end, []).append((n, m))
            if (f, b) != (e['lf'], e['lb']): st['lanes from a reading'] += 1
            prof(e, f, b, bf, bb); e['tag'] = 1; e['rd'] = e.get('rd', 0) | (2 if end else 1); e['tf' if end else 'tb'] = x['turn']; e.pop('nm', None); st['approaches read'] += 1
            if x.get('oneway'): e['one1'] = 1
        for end, v in S.items():
            n, m = collections.Counter(v).most_common(1)[0][0]
            for k in BW[w]:
                e = E[k]; was = e['lf'] if end else e['lb']
                if e.get('rd', 0) & (2 if end else 1) or not was: continue
                o1 = any(E[j].get('one1') for j, _ in got); n_ = max(n, was) if W_TAG(e) else n; f, b = (n_, e['lb']) if end else (e['lf'], n_); bf, bb = (m, e['bb']) if end else (e['bf'], m)
                if o1: f, b, bf, bb = (n_, 0, m, 0) if end else (0, n_, 0, m)
                if n_ > 1 or m: prof(e, f, b, bf, bb); e['tag'] = 1; e.pop('nm', None); st['pieces between the readings'] += 1
W_TAG = lambda e: e.get('tag')
if __name__ == '__main__': tags(sys.argv[2]) if sys.argv[1:2] == ['tags'] else main()

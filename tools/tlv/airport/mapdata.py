"""The airport and the way to it, for the game's map: one light file for the big map and the small one, and for the way's line -> city/assets/airport/map.txt.
Everything from the same data as the world itself (OpenStreetMap, Overture Maps): run it after pack.py. Roads in decimetres, areas and houses in half metres, each ring or line as differences.
python mapdata.py"""
import base64, collections as C, gzip, json, math, os
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
import ap, pack, surf
CELL = 500; R = ap.region()[1]; shapely.prepare(R)
cell = lambda x, z: f'{int(x // CELL)}_{int(z // CELL)}'
def dl(a, k=2): a = np.round(np.asarray(a) * k).astype(int); return np.diff(a, axis=0, prepend=0).ravel().tolist()
flat = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 6]
def pieces(g, s=100):                                                       # (cut along a 100 m grid: each piece lies on the ground as it is)
    o = []; x0, z0, x1, z1 = g.bounds
    for i in range(int(x0 // s), int(x1 // s) + 1):
        for j in range(int(z0 // s), int(z1 // s) + 1):
            for q in flat(g.intersection(box(i * s, j * s, i * s + s, j * s + s))): o.append((cell(i * s + 1, j * s + 1), q))
    return o
def main():
    N = surf.Net(); E = pack.edges(); H = pack.houses(); cells = C.defaultdict(lambda: dict(p=[], e=[], h=[])); names = []; ni = {}; KIND = {'motorway': 0, 'trunk': 0, 'primary': 1, 'secondary': 1, 'tertiary': 2}
    def area(k, g):
        g = shapely.union_all([q.buffer(0) for q in g]).intersection(R) if isinstance(g, list) else g.intersection(R)
        for p in flat(g.simplify(1.)):
            for c, q in pieces(p): q = q.simplify(.5); cells[c]['p'].append([k, dl(list(q.exterior.coords)[:-1])] + [dl(list(r.coords)[:-1]) for r in q.interiors if Polygon(r).area > 6])
    U = ap.layer('land_use'); pick = lambda *c: [g for r, g in U if r['class'] in c and g.geom_type in ('Polygon', 'MultiPolygon') and g.intersects(R)]
    air = N.air; A = air['all']; area('field', shapely.union_all([g.buffer(0) for g in pick('farmland', 'orchard', 'meadow', 'farmyard')]).difference(A)); area('green', shapely.union_all([g.buffer(0) for g in pick('park', 'garden', 'grass', 'village_green', 'recreation_ground', 'golf_course', 'pitch')]).difference(A))
    area('water', [g for r, g in ap.layer('water') if g.geom_type in ('Polygon', 'MultiPolygon') and g.intersects(R) and g.area > 200])
    area('shd', air['shd']); area('apron', air['apron']); area('taxi', air['taxi']); area('rwy', air['rwy']); area('lot', [g for r, g in N.lots if g.intersects(R) and g.area > 250]); area('paint', shapely.union_all([p[0].buffer(0) for p in air['paint'] if p[1] == 0 and p[0].area > 8]))
    n = 0
    for c, (L, X) in E.items():
        for e in L:
            p = np.array(e['p']).reshape(-1, 3); q = np.array(LineString(p).simplify(.7).coords); k = 3 if e.get('nt') else KIND.get(e['t'].replace('_link', ''), 2); nm = e.get('n'); i = -1
            if nm: i = ni.setdefault(nm, len(ni)); names.append(nm) if i == len(names) else 0
            cells[cell(*p[len(p) // 2][:2])]['e'].append([e['a'], e['b'], k, e['lf'], e['lb'], round((e['lf'] + e['lb']) * e['lw'] * 10), e.get('lv', 0), i, dl(q, 10)]); n += 1
    F = {b['id']: b for b in json.load(open(os.path.join(ap.RAW, 'blds.json')))}; hn = 0
    for b in H:
        if b['g'].area < 45: continue
        f = F.get(b['id']); g = b['g'].simplify(.8); h = f['h'] if f else b['h']; t = 3 if f and f['k'] in ('hall', 'core', 'pier', 'dish', 't1', 'tower') else 2 if f or b['g'].area > 900 else 1; c = b['g'].representative_point()
        cells[cell(c.x, c.y)]['h'].append([t, round(h * 10), dl(list(g.exterior.coords)[:-1])] + [dl(list(r.coords)[:-1]) for r in g.interiors if Polygon(r).area > 20]); hn += 1
    # ---- the names: only what the map's data has, and no company's name
    J = json.load(open(os.path.join(ap.OUT, 'parking.json.txt'))); B = list(F.values()); mid = lambda b: [round(v) for v in Polygon(b['o']).representative_point().coords[0]]; lab = []
    for b in B:
        if b['k'] == 'core': lab.append([*mid(b), '✈️', 'טרמינל 3', 1])
        elif b['k'] == 't1': lab.append([*mid(b), '✈️', 'טרמינל 1', 1])
        elif b['k'] == 'tower': lab.append([*mid(b), '🗼', 'מגדל הפיקוח', 1])
        elif b['k'] == 'station': lab.append([*mid(b), '🚆', 'תחנת הרכבת נתב״ג', 1])
    seen = {}
    for g in J['gates']:
        if g['ty'] == 'chk' and g['n'] and g['n'] not in seen: seen[g['n']] = 1; lab.append([round(g['x']), round(g['z']), '🛂', g['n'], 1])
    for g in J['gar']: lab.append([*[round(v) for v in Polygon(g['dk'][1]['o']).representative_point().coords[0]], '🅿️', g['n'], 1])
    for l in J['lots']:
        m = len(l['b']) // 3
        if l['n'] and m >= 90 and not any(w in l['n'] for w in ('אל על', 'אל-על')): lab.append([round(l['c'][0]), round(l['c'][1]), '🅿️', l['n'], 1 if m > 600 else 0])
    T = C.defaultdict(list)                                                  # (the towns: the middle of what is called by that name in the addresses)
    for r, g in ap.layer('place'):
        for a in r.get('addresses') or []:
            if a.get('locality') and R.contains(g): T[a['locality'].strip()].append(g.coords[0])
    town = sorted(((len(v), k, np.median(v, 0)) for k, v in T.items()), reverse=True)[:30]; print([(a, b) for a, b, c in town])
    WANT = ('יהוד', 'יהוד מונוסון', 'יהוד-מונוסון', 'אור יהודה', 'לוד', 'בית דגן', 'קריית שדה התעופה', 'נתב״ג', 'אזור', 'חולון', 'משמר השבעה', 'צפריה', 'כפר חב״ד', 'ניר צבי', 'גני תקווה'); hood = [[9250, 7900, 'נתב״ג']]; got = set()
    for a, k, c in town:
        w = 'יהוד' if k.startswith('יהוד') else k
        if k in WANT and a >= 15 and w not in got and all(math.dist(c, q[:2]) > 900 for q in hood): got.add(w); hood.append([round(c[0]), round(c[1]), w])
    o = dict(c={k: v for k, v in sorted(cells.items())}, n=names, lab=lab, hood=hood); s = json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode(); z = base64.b64encode(gzip.compress(s, 9, mtime=0)); open(os.path.join(ap.OUT, 'map.txt'), 'wb').write(z)
    print('squares', len(cells), 'roads', n, 'houses', hn, 'areas', sum(len(c['p']) for c in cells.values()), 'names', len(lab), [q[2] for q in hood], 'KB', len(z) // 1024)
if __name__ == '__main__': main()

#!/usr/bin/env python3
"""Where the city's shops stand: city/assets/tlv/city_shops.json.txt (python3 tools/tlv/shop_sites.py [how many]).

Each is one of the shop types of blender/make_street_shops.py (t: its number there) put into the ground floor of a real
building on a shopping street: o the point of the wall under the middle of its front, f the way in, host the building's
OSM id, gap the metres of ground from the wall to the sidewalk, he its made-up name, c the colours of its sign.
A place is taken only when the whole room is inside the building, the wall is straight and wide enough, the way from
the sidewalk to the door is clear of other buildings, and nothing else stands there; what failed is counted by reason."""
import json, glob, math, os, sys, collections, hashlib
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); T = os.path.join(R, 'city', 'assets', 'tlv')
N = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 500
W, D, SIDE = 6.5, 8.0, 0.55                     # (the widest room and the deepest; the wall kept either side of it)
STREETS = {'דיזנגוף': 27, 'אלנבי': 20, 'בן יהודה': 18, 'אבן גבירול': 16, "המלך ג'ורג'": 10, 'המלך ג׳ורג׳': 10, 'שינקין': 8, 'נחלת בנימין': 7, 'בוגרשוב': 7,
           'פרישמן': 5, 'גורדון': 4, 'שדרות רוטשילד': 5, 'הירקון': 4, 'יהודה הלוי': 3, 'ארלוזורוב': 4, 'פינסקר': 3, 'טשרניחובסקי': 2, "ז'בוטינסקי": 3, 'החשמונאים': 3, 'מנחם בגין': 2, 'נורדאו': 2, 'שדרות ח"ן': 2}
# how often each type is put (more kiosks, groceries and cafés than bicycle shops)
TYPES = {101: 11, 102: 7, 103: 9, 104: 9, 105: 5, 106: 7, 107: 8, 108: 10, 109: 7, 110: 6, 111: 12, 112: 8, 113: 9, 114: 12, 115: 5, 116: 8, 117: 7, 118: 7}
PRE = {101: 'פיצוציית|קיוסק', 102: 'בר מיצים|מיצי', 103: 'פלאפל|חומוס', 104: 'מאפיית|לחמי', 105: 'אופני', 106: 'פרחי|זרי', 107: 'מספרת|ספר', 108: 'מכולת|מינימרקט', 109: 'גלידת|גלידריית', 110: 'ספרי|מדף',
       111: 'בגדי|בוטיק', 112: 'נעלי|סנדלי', 113: 'בית מרקחת|מרקחת', 114: 'קפה|בית קפה', 115: 'צעצועי|משחקי', 116: 'סלולר|מעבדת', 117: 'אופטיקה|משקפי', 118: 'כלי בית|מטבחי'}
WORDS = 'השקד|הזית|האלון|התמר|החרוב|האורן|התאנה|הסביון|הרקפת|האיריס|השיטה|הצאלון|הסיגלית|החבצלת|הדולב|הערבה|היסמין|הלבנדר|המרווה|הרוזמרין|החמנית|הצבעוני|הנורית|הכרכום|המפרש|העוגן|המגדלור|הגלים|הצדף|האלמוג|השחף|הדוכיפת|הסנונית|העגור|הנחליאלי|הבולבול|החסידה|הצופית|השקנאי|הטווס'.split('|')
NAMES = {
    101: 'פיצוציית הלילה|קיוסק הפינה|פיצוציית הדקל|קיוסק גל|24 בשכונה|פיצוציית הירח|קיוסק השדרה|פיצוציית ברק|קיוסק צליל|פיצוציית האור|קיוסק התחנה|פיצוציית זית',
    102: 'בר מיצים תפוז|מיץ של בוקר|סחוט טרי|בר מיצים רימון|פרי וקרח|מיצי הגן|בר מיצים מנגו|לימון ונענע',
    103: 'פלאפל הזהב|פלאפל הכרם|חומוס ופול|פלאפל הדרך|פלאפל טחינה|פלאפל הפינה|פיתה חמה|פלאפל השלושה|חומוס השכונה|פלאפל גרגר',
    104: 'מאפיית השחר|לחם ועוד|מאפיית הקמח|מאפיית שיבולת|תנור אבן|מאפיית הרחוב|בורקס ומאפה|מאפיית דגן|פת במלח|מאפיית סולת',
    105: 'אופני העיר|שני גלגלים|דוושה|חישוק|אופני הטיילת|שרשרת וגלגל',
    106: 'פרחי הגן|זר ועציץ|פרחי נרקיס|בית הפרח|פרחי כלנית|עלה כותרת|פרחי סביון|פרחי הדרור',
    107: 'מספרת התער|מספרת הגברים|תספורת וזקן|מספרת הכיסא|מספרת הראי|מספריים|מספרת השדרה|קרוב לעור|מספרת הבלורית',
    108: 'מינימרקט השכונה|המכולת של דוד|מכולת הבית|מינימרקט הרחוב|מכולת הטרי|סל מלא|מינימרקט הפינה|מכולת האגוז|מינימרקט גפן|מכולת הדגן|קנייה קטנה',
    109: 'גלידת התות|גלידת הקרח|גלידת וניל|כדור ועוד כדור|גלידת הטיילת|גלידת פיסטוק|קצפת|גלידת הקיץ',
    110: 'ספרי השדרה|דף ישן|ספרים מהארגז|כריכה רכה|המדף השני|ספרי הסמטה|אות ודף',
    111: 'בגדי יומיום|כותנה|פשתן ומשי|קולב|מלתחה|בגדי הדר|חוט ומחט|סטודיו תמר|גזרה|אריג|בוטיק ורד|לבוש קל|שרוול',
    112: 'נעלי המדרכה|צעד ראשון|סוליה|נעלי נוחות|שרוך|עקב|נעלי הדרך|נעלי ליאור|כף רגל',
    113: 'בית מרקחת השדרה|מרקחת הבריאות|פארם הרחוב|בית מרקחת מרפא|מרקחת הצמח|פארם השכונה|בית מרקחת גלבוע|מרקחת האור|פארם ארז|בית מרקחת לבונה',
    114: 'קפה בצל|קפה הפינה|קפה ברוש|קפה שדרה|קפה של בוקר|קפה הל|קפה ארומי|קפה הבית|קפה תות|קפה מרפסת|קפה דובדבן|קפה סיגלון|קפה על הדרך',
    115: 'ארגז הצעצועים|ממלכת הילדים|קובייה|בלון|משחק ילדים|רכבת קטנה',
    116: 'סלולר בעיר|מסך ועוד|טלפון טוב|תיקון מסכים|נייד בשדרה|שקע ותקע|סלולר הדרך|מטען מלא|קליטה',
    117: 'משקפי העיר|עדשה|מבט חד|אופטיקה בשדרה|תכשיטי ענבר|משקפי שמש ועוד|תכשיטי אופל|אופטיקה מבט',
    118: 'כלי בית ועוד|סיר ומכסה|הכול למטבח|מגב ודלי|בית וגינה|כלים שלובים|הכול לבית הקטן|קומקום'}
# (words that are, or could be read as, a real chain: never used)
for bad in ('ארומי',): NAMES[114] = NAMES[114].replace('קפה ' + bad, 'קפה קינמון')


def h(s): return int(hashlib.md5(str(s).encode()).hexdigest()[:8], 16) / 0xffffffff
def inside(x, z, P):
    c = False
    for i in range(len(P)):
        (x1, z1), (x2, z2) = P[i], P[i - 1]
        if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1: c = not c
    return c
def segd(x, z, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]; L = dx * dx + dz * dz or 1e-9; t = max(0, min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / L)); return math.hypot(x - a[0] - t * dx, z - a[1] - t * dz)
def ringd(x, z, P): return min(segd(x, z, P[i - 1], P[i]) for i in range(len(P)))
def area(P): return abs(sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P)))) / 2


B = {}
for f in glob.glob(os.path.join(T, 't_*.json.txt')):
    for b in json.load(open(f))['buildings']: b['P'] = [(x / 10, z / 10) for x, z in b['o']]; B.setdefault(b['id'], b)
roads = json.load(open(os.path.join(T, 'roads.json.txt'))); hide = set(json.load(open(os.path.join(T, 'lm.json.txt')))['hide']); dz = json.load(open(os.path.join(T, 'dz.json.txt'))); hide |= set(dz['hide'])
old = json.load(open(os.path.join(T, 'street_shops.json.txt')))['shops']
G = collections.defaultdict(list)               # (buildings by 40 m cells)
for b in B.values():
    xs, zs = [p[0] for p in b['P']], [p[1] for p in b['P']]
    for i in range(int(min(xs) // 40), int(max(xs) // 40) + 1):
        for j in range(int(min(zs) // 40), int(max(zs) // 40) + 1): G[i, j].append(b)
E = collections.defaultdict(list)
for k, e in enumerate(roads['edges']):
    P = [(x / 10, z / 10) for x, z in e['p']]
    for a, b in zip(P, P[1:]):
        for i in range(int((min(a[0], b[0]) - 25) // 40), int((max(a[0], b[0]) + 25) // 40) + 1):
            for j in range(int((min(a[1], b[1]) - 25) // 40), int((max(a[1], b[1]) + 25) // 40) + 1): E[i, j].append((e, a, b))
for w in roads['walk']:                          # (a street for walkers: Nahalat Binyamin)
    if w.get('type') == 'pedestrian' and w.get('name'):
        P = [(x / 10, z / 10) for x, z in w['p']]; e = dict(name=w['name'], w=w.get('w', 6), sl=0, sr=0, ped=1)
        for a, b in zip(P, P[1:]):
            for i in range(int((min(a[0], b[0]) - 25) // 40), int((max(a[0], b[0]) + 25) // 40) + 1):
                for j in range(int((min(a[1], b[1]) - 25) // 40), int((max(a[1], b[1]) + 25) // 40) + 1): E[i, j].append((e, a, b))
why = collections.Counter(); C = []
KIND = set('school university college kindergarten public hospital civic government religious church synagogue mosque temple cathedral chapel train_station transportation stadium sports_hall museum library fire_station industrial warehouse garage garages shed hangar service carport kiosk construction parking fountain monument memorial tower ruins bridge roof'.split())
for b in B.values():
    P = b['P']; n = len(P)
    if b['id'] in hide or b.get('kind') in KIND or b.get('roofOnly') or b.get('part') or b.get('base', 0) > 0.4: continue
    if b['h'] < 6.5 or area(P) < 110: continue
    for k in range(n):
        a, c = P[k], P[(k + 1) % n]; L = math.hypot(c[0] - a[0], c[1] - a[1])
        if L < W + 2 * SIDE: continue
        ux, uz = (c[0] - a[0]) / L, (c[1] - a[1]) / L; nx, nz = uz, -ux          # (out of the wall, as the game draws it)
        m = int((L - 2 * SIDE + 0.9) // (W + 0.9)); s0 = (L - m * W - (m - 1) * 0.9) / 2 + W / 2
        for q in range(m):
            s = s0 + q * (W + 0.9); x, z = a[0] + ux * s, a[1] + uz * s
            best = None
            for e, p1, p2 in E[int(x // 40), int(z // 40)]:
                d = segd(x, z, p1, p2)
                if best is None or d < best[0]: best = (d, e, p1, p2)
            if not best: why['no street'] += 1; continue
            d, e, p1, p2 = best
            if e.get('name') not in STREETS: continue
            ex, ez = p2[0] - p1[0], p2[1] - p1[1]; l = math.hypot(ex, ez); ex /= l; ez /= l
            side = ex * (z - p1[1]) - ez * (x - p1[0])                              # (> 0: right of the way p1 to p2, y up)
            if abs(ex * ux + ez * uz) < 0.94 or (nx * (p1[0] + p2[0] - 2 * x) + nz * (p1[1] + p2[1] - 2 * z)) < 0: why['not facing it'] += 1; continue
            sw = e.get('sr', 0) if side > 0 else e.get('sl', 0); gap = d - e['w'] / 2 - (sw or 0)
            if not e.get('ped') and not sw: why['no sidewalk'] += 1; continue
            if not -0.4 <= gap <= 4.2: why['too far' if gap > 0 else 'on the sidewalk'] += 1; continue
            if d - e['w'] / 2 < 2.6: why['narrow'] += 1; continue
            loc = lambda u, v: (x + ux * u - nx * v, z + uz * u - nz * v)
            pts = [loc(u, v) for u in (-W / 2 - 0.3, -W / 4, 0, W / 4, W / 2 + 0.3) for v in (0.3, D / 2, D + 0.35)]
            if not all(inside(*p, P) for p in pts) or min(ringd(*p, P) for p in pts if True) < 0.12: why['the room does not fit'] += 1; continue
            if any(inside(*p, H) for H in b.get('holes', []) for p in pts): why['a yard'] += 1; continue
            out = [loc(u, -v) for u in (-W / 2 - 0.4, 0, W / 2 + 0.4) for v in (0.5, 1.5, 2.5, max(2.6, gap + 0.6))]
            near = {o['id']: o for i in (-1, 0, 1) for j in (-1, 0, 1) for o in G[int(x // 40) + i, int(z // 40) + j]}
            if any(inside(*p, o['P']) for o in near.values() if o is not b for p in out + pts): why['something in the way'] += 1; continue
            if any(math.hypot(x - o['o'][0], z - o['o'][1]) < 13 for o in old): why['a shop is there'] += 1; continue
            if min(math.hypot(x - v['x'], z - v['z']) for v in dz['shops']) < 26: why['the mall'] += 1; continue
            C.append(dict(o=(round(x, 3), round(z, 3)), f=(round(-nx, 5), round(-nz, 5)), host=b['id'], gap=round(gap, 2), st=e['name'], s=h(b['id'] + str(k) + str(q)), ped=e.get('ped', 0)))
# (places where the game's own asphalt, junctions included, comes up to the door: checked in the running game, `--all` writes
# every place there is, and what fails is kept in shop_sites_road.json as "x,z")
key = lambda c: '%.0f,%.0f' % c['o']; RF = os.path.join(R, 'tools', 'tlv', 'shop_sites_road.json')
if '--all' in sys.argv: json.dump([dict(k=key(c), o=c['o'], f=c['f']) for c in C], open(sys.argv[-1], 'w')); sys.exit()
bad = set(json.load(open(RF))) if os.path.exists(RF) else set(); why['asphalt at the door'] = sum(key(c) in bad for c in C); C = [c for c in C if key(c) not in bad]
by = collections.defaultdict(list)
for c in C: by[c['st']].append(c)
print(len(C), 'places;', dict(why)); print({k: len(v) for k, v in by.items()})
# (the shops of a street stand in groups, as real ones do: pick a place, then prefer those 7 to 30 m from one already taken)
tot = sum(STREETS[k] for k in by); pick = []
for st, L in sorted(by.items(), key=lambda t: -STREETS[t[0]]):
    want = round(STREETS[st] * N / tot); got = []; L.sort(key=lambda c: (c['gap'] > 2.5, c['s']))
    while L and len(got) < want:
        def score(c):
            d = min([math.hypot(c['o'][0] - g['o'][0], c['o'][1] - g['o'][1]) for g in got] + [math.hypot(c['o'][0] - o['o'][0], c['o'][1] - o['o'][1]) for o in old] + [999]); near = sum(math.hypot(c['o'][0] - g['o'][0], c['o'][1] - g['o'][1]) < 45 for g in pick + got) + sum(math.hypot(c['o'][0] - o['o'][0], c['o'][1] - o['o'][1]) < 45 for o in old)
            return (near >= 7) * 9 + (0 if 7 < d < 30 and len(got) % 4 else min(1, 60 / d)) + c['s'] * 0.5 + c['gap'] * 0.12
        c = min(L, key=score); L.remove(c)
        if any(math.hypot(c['o'][0] - g['o'][0], c['o'][1] - g['o'][1]) < 7.3 for g in got + pick): continue
        got.append(c)
    pick += got
_n = set(json.loads(json.dumps([o['n'] for o in old]))); TYPES = {t: w for t, w in TYPES.items() if t in _n}      # (only the types already made)
for t in TYPES:                               # (more names: the kind of shop and a word, no two shops alike)
    k = t * 7 % len(WORDS); NAMES[t] = '|'.join(dict.fromkeys(NAMES[t].split('|') + [a + ' ' + (WORDS[(i * 11 + k + 17 * j) % len(WORDS)]) for i in range(len(WORDS)) for j, a in enumerate(PRE[t].split('|'))]))
# the types: the one most behind its share, never the same within 90 m
have = collections.Counter(o['n'] for o in old); used = collections.Counter(); out = []; ts = sum(TYPES.values())
for i, c in enumerate(sorted(pick, key=lambda c: c['s'])):
    def cost(t):
        d = min([math.hypot(c['o'][0] - g['o'][0], c['o'][1] - g['o'][1]) for g in out if g['t'] == t] + [math.hypot(c['o'][0] - o['o'][0], c['o'][1] - o['o'][1]) for o in old if o['n'] == t] + [999])
        return (have[t] + 1) / TYPES[t] + (9 if d < 90 else 0) + 0.25 * h((t, i))
    t = min(TYPES, key=cost); have[t] += 1; nm = NAMES[t].split('|'); he = nm[used[t] % len(nm)]; used[t] += 1
    out.append(dict(id=201 + i, t=t, o=c['o'], f=c['f'], host=c['host'], gap=c['gap'], he=he, c=int(c['s'] * 997), st=c['st']))
print(len(out), 'taken;', dict(collections.Counter(o['st'] for o in out))); print(dict(have))
names = [o['he'] for o in out]; assert len(set(names)) == len(names), [k for k, v in collections.Counter(names).items() if v > 1]
json.dump(dict(note='The city\'s shops: which type (t) stands where (tools/tlv/shop_sites.py). Buildings: © OpenStreetMap contributors (ODbL)', shops=out), open(os.path.join(T, 'city_shops.json.txt'), 'w'), ensure_ascii=False, separators=(',', ':'))

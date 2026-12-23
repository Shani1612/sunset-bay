#!/usr/bin/env python3
"""The Center: does anything block its passages? For each floor, a 0.2 m grid of where one can stand (a body of 0.35 m between the
solids, inside the galleries), and from the gates, stairs and bridges how far one gets: shops whose door cannot be reached,
places people walk through that a shop or a wall stands on, and passages narrower than 1.6 m. No game needed."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import Polygon, LineString, Point
from scipy import ndimage as nd
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'city', 'assets', 'tlv'); R = os.environ.get('DATA', R); O = json.load(open(R + '/dzout.json.txt')); D = json.load(open(R + '/dz.json.txt'))
X0, Z0, S, W, H = 15, 200, .1, 1950, 1700; cell = lambda x, z: ((x - X0) / S, (z - Z0) / S)
sol = [(r, h, y) for r, h, y in O['solids']] + [(D['foot'][i], D['h'][i], D['y0'][i]) for i in O['keep']]
disk = lambda r: (lambda n: (np.add.outer(np.arange(-n, n + 1) ** 2, np.arange(-n, n + 1) ** 2) <= (r / S) ** 2))(int(r / S))
for y in (-4.86, .14, 5.12, 10.12):
    im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
    for r, y1 in O['gy']:
        if abs(y1 - y) < (1 if y < 0 else .3): d.polygon([cell(*p) for p in r], fill=1)
    fl = np.array(im, bool); im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
    if y > 0 and y < 1: fl[:] = True
    else:      # (the floors there are, their voids cut out, and the shops on them)
        for l in O['lv']:
            if abs(l['y'] - y) < 1:
                i2 = Image.new('L', (W, H)); d2 = ImageDraw.Draw(i2); d2.polygon([cell(*p) for p in l['ring']], fill=1, outline=1); [d2.polygon([cell(*p) for p in h], fill=0) for h in l['holes']]; fl |= np.array(i2, bool)
        i2 = Image.new('L', (W, H)); d2 = ImageDraw.Draw(i2); [d2.polygon([cell(*p) for p in s['r']], fill=1, outline=1) for s in O['sh'] if abs(s['y'] - y) < 1]; fl = nd.binary_closing(fl | np.array(i2, bool), iterations=2)
    for r, h, y0 in sol:
        if y0 < y + 1.5 and h > y + .45: d.polygon([cell(*p) for p in r], fill=1, outline=1)
    wall = np.array(im, bool); dist = nd.distance_transform_edt(~wall & fl) * S; free = dist > .35; lab, n = nd.label(free); N = O['walkB']['nodes']; big = 0
    if n: cnt = np.bincount(lab[tuple(np.array([[min(H - 1, max(0, int(cell(p[0], p[2])[1]))), min(W - 1, max(0, int(cell(p[0], p[2])[0])))] for p in N if abs(p[1] - y) < 1]).T)], minlength=n + 1); cnt[0] = 0; big = cnt.argmax() if y != .14 else lab[int(cell(0, 271)[1]), int(cell(114, 0)[0])]      # (on the ground: from the middle of the street)
    assert big, f'nothing to stand on at {y}'
    on = (lab == big) if 0 < y < 1 else np.isin(lab, np.where(cnt > 5)[0])      # (upstairs and below: each part people have places in; the two buildings' lowest floors do not meet)
    reach = nd.binary_dilation(on, iterations=2); bad = []; stand = []
    for i, s in enumerate(O.get('sh', [])):
        if abs(s['y'] - y) > 1: continue
        q = lambda u, v: (s['o'][0] - s['f'][1] * u + s['f'][0] * v, s['o'][1] + s['f'][0] * u + s['f'][1] * v)
        for v, nm in ((-1.0, 'front'), (1.0, 'inside')):
            a, b = cell(*q(s['u'], v))
            if not reach[int(b), int(a)]: bad.append((i, s['he'], nm, [round(c, 1) for c in q(s['u'], v)]))
        P = Polygon(s['r']).buffer(-.15)
        for e in O['walkB']['edges']:
            A, B = N[e[0]], N[e[1]]
            if abs(A[1] - y) < 1 and abs(B[1] - y) < 1 and P.intersects(LineString([(A[0], A[2]), (B[0], B[2])])): stand.append((i, s['he'])); break
    thin = []
    for k, e in enumerate(O['walkB']['edges']):
        A, B = N[e[0]], N[e[1]]
        if abs(A[1] - y) < 1 and abs(B[1] - y) < 1:
            for t in np.linspace(0, 1, max(2, int(Point(A[0], A[2]).distance(Point(B[0], B[2])) / .2))):
                a, b = cell(A[0] + (B[0] - A[0]) * t, A[2] + (B[2] - A[2]) * t)
                if 0 <= int(b) < H and 0 <= int(a) < W and wall[int(b), int(a)]: thin.append((k, round(A[0] + (B[0] - A[0]) * t, 1), round(A[2] + (B[2] - A[2]) * t, 1))); break
    far = [(round(p[0], 1), round(p[2], 1)) for p in N if abs(p[1] - y) < 1 and not reach[int(cell(p[0], p[2])[1]), int(cell(p[0], p[2])[0])]]
    if y == .14: print('gates one gets in through from the street', [g['n'] for g in O['gates'] if all(reach[int(cell(0, p[1])[1]), int(cell(p[0], 0)[0])] for p in O['walk'][O['gates'].index(g)][:3])], 'gates with the street before them', [g['n'] for g in O['gates'] if reach[int(cell(0, g['out'][1])[1]), int(cell(g['out'][0], 0)[0])]])
    if O.get('shell'):      # (places inside the buildings' walls that are neither hall nor shop nor covered walk, and can be got into)
        m = lambda P: (lambda im: ([ImageDraw.Draw(im).polygon([cell(*p) for p in r], fill=1) for r in P], np.array(im, bool))[1])(Image.new('L', (W, H)))
        ok = m([r for r, y1 in O['gy'] if abs(y1 - y) < .3 and 0 < y < 1] + [l['ring'] for l in O['lv'] if abs(l['y'] - y) < 1]) | m([x['r'] for x in O['sh'] if abs(x['y'] - y) < 1]) | m([x[3] for x in O['rooms'] if abs(x[0] - y) < 1]); cav = nd.binary_opening(on & m([Polygon(r).buffer(-.6).exterior.coords for r in O['shell']]) & ~nd.binary_dilation(ok, iterations=4), iterations=2); cl, cn = nd.label(cav)
        print('  behind the shops, reachable:', [(round(float((cl == i).sum()) * S * S, 1), [round(float(v), 1) for v in (X0 + np.where(cl == i)[1].mean() * S, Z0 + np.where(cl == i)[0].mean() * S)]) for i in range(1, cn + 1) if (cl == i).sum() * S * S > .4])
    print('floor', y, '| doors not reached', len(bad), bad[:14], '| shops on a walkway', stand[:14], '| walls on a walkway', thin[:12], '| walk points cut off', len(far), far[:8])
    if len(sys.argv) > 1: Image.fromarray(np.dstack([wall * 255, (reach * 160).astype('u1'), (fl * 90).astype('u1')]).astype('u1')).crop((0, 50, W, H)).save(f'{sys.argv[1]}/block_{int(y + 5)}.png')

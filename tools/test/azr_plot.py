"""Pictures of the roads' drawing (azr.json.txt) from above, without the game: azr_plot.py OUT.jpg 'x,z,half-width' ...  (red: what the checker's list CK=ck.txt marks there)"""
import base64, json, os, re, struct, sys
from PIL import Image, ImageDraw
A = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../../city/assets/tlv/azr.json.txt')); N = 440; V = [tuple(map(float, a.split(','))) for a in sys.argv[2:]]; c_ = min(4, len(V))
def rings(L):
    for cx, cz, Q in L:
        for q in Q:
            o = []
            for s in q:
                b = base64.b64decode(s); v = struct.unpack('<%dh' % (len(b) // 2), b); x = y = 0; r = []
                for i in range(0, len(v), 2): x += v[i]; y += v[i + 1]; r.append((cx + x / 100, cz + y / 100))
                o.append(r)
            yield o
IM = [Image.new('RGB', (N, N), '#998') for _ in V]; DR = [ImageDraw.Draw(i) for i in IM]
def put(r, fill, w=0):
    x0, x1, z0, z1 = min(p[0] for p in r), max(p[0] for p in r), min(p[1] for p in r), max(p[1] for p in r)
    for d, (x, z, h) in zip(DR, V):
        if x1 < x - h or x0 > x + h or z1 < z - h or z0 > z + h: continue
        P = [((p[0] - x + h) * N / 2 / h, (p[1] - z + h) * N / 2 / h) for p in r]
        if w: d.line(P, fill=fill, width=max(1, round(w * N / 2 / h)))
        elif len(P) > 2: d.polygon(P, fill=fill)
for k, c, hole in (('road', '#444', '#998'), ('walk', '#cbb', '#444'), ('isw', '#cdc', '#444'), ('flush', '#bca', '#444'), ('grass', '#6a5', '#444')):
    for o in rings(A.get(k) or []):
        put(o[0], c)
        for r in o[1:]: put(r, hole)
for r in A['ramp']: put(list(zip(r[::2], r[1::2])), '#eda')
for z in A['zq']:
    for i in range(int(z[6] * 0) + max(1, round(z[5] - z[4]))):
        if i % 2 == 0: h = z[4] + i; f = lambda a, k: (z[0] - z[3] * a + z[2] * k, z[1] + z[2] * a + z[3] * k); h1 = min(h + 1, z[5]); put([f(h, -z[6] / 2), f(h1, -z[6] / 2), f(h1, z[6] / 2), f(h, z[6] / 2)], '#fff')
for m in A['mk']:
    x, z = m[2] / 100, m[3] / 100; P = [(x, z)]
    for i in range(4, len(m) - 1, 2): x += m[i] / 100; z += m[i + 1] / 100; P.append((x, z))
    put(P, '#fd5' if m[0] == 5 else '#fff', .15)
if os.environ.get('CK'):
    for a, b in re.findall(r'^ +\((-?[\d.]+), (-?[\d.]+)\)', open(os.environ['CK']).read(), re.M):
        for d, (x, z, h) in zip(DR, V): X, Y = (float(a) - x + h) * N / 2 / h, (float(b) - z + h) * N / 2 / h; d.ellipse([X - 4, Y - 4, X + 4, Y + 4], outline='red', width=2)
O = Image.new('RGB', (c_ * (N + 4), -(-len(V) // c_) * (N + 4)))
for i, im in enumerate(IM): DR[i].text((4, 4), sys.argv[2 + i], fill='red'); O.paste(im, (i % c_ * (N + 4), i // c_ * (N + 4)))
O.save(sys.argv[1], quality=88)

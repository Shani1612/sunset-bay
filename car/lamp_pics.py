"""The lamps' pictures for the light levels (lods.py): each lamp of the full model photographed straight on (lamp_pics.js), put together on one sheet of 512 x 400:
the head lamp above, the tail lamp and its part on the back door below, and a strip of eight plain colours for the small lamps. A second sheet says what shines when."""
import os, json, pickle, subprocess, io, numpy as np
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 512, 400
BOX = {'headlamp_L/': (0, 0, 512, 192), 'taillamp_L/': (0, 192, 256, 192), 'taillamp_gate_L/': (256, 192, 256, 192)}
CELL = [('#f1f3f4', (255, 0, 0)), ('#7d0f12', (255, 0, 0)), ('#6d0b0e', (0, 255, 0)), ('#c9721c', (0, 0, 255)), ('#c9721c', (0, 0, 255)), ('#dfe3e6', (255, 255, 255)), ('#cfd8de', (0, 0, 0)), ('#1c0405', (0, 0, 0))]


def sheets(car, cache, hatch):
    """The two sheets as files' bytes (jpg, png), and for each lamp: U, D, its outline, and how its flat view goes onto the sheet."""
    raw = pickle.load(open(os.path.join(cache, 'lights.pkl' if hatch else 'coach.lamps.pkl'), 'rb')); L = {}
    for d in raw:
        k = d['name'].replace('housing', '')
        if k in BOX and '_keep' in d['x']: U, D, Q, f, _ = d['x']['_keep']; L[k] = (U, D, Q, f)
    v = lambda a: [float(a[1]), float(a[2]), float(a[0])]; jobs = []; M = {}
    for k, (U, D, Q, f) in L.items():
        lo, hi = Q.min(0), Q.max(0); m = (hi - lo) * .03 + .002; lo, hi = lo - m, hi + m; c = (lo + hi) / 2; w, h = hi - lo; x, y, bw, bh = BOX[k]; p = U * c[0] + np.array([0, 0, c[1]]) + D * float(f.ev(*c)); jobs.append(dict(base=k, D=v(D), c=v(p), w=float(w), h=float(h), W=bw, H=bh, flip=bool(D[0] < 0))); M[k] = (lo, hi)
    tmp = os.path.join(cache, 'lamps'); os.makedirs(tmp, exist_ok=True); j = os.path.join(tmp, 'jobs.json'); json.dump(jobs, open(j, 'w'))
    subprocess.run(['node', os.path.join(HERE, 'lamp_pics.js'), car, j, tmp], check=True, env=dict(os.environ, NODE_PATH=os.environ.get('NODE_PATH', '/opt/node22/lib/node_modules')))
    A, B = Image.new('RGB', (W, H), '#0c0d0e'), Image.new('RGB', (W, H))
    for k in L:
        x, y, bw, bh = BOX[k]; n = k.replace('/', ''); a, b = [Image.open(os.path.join(tmp, n + e + '.png')).convert('RGB') for e in ('_col', '_lit')]
        if k[0] == 't': a = a.point(lambda q: min(255, int(q * 1.35)))
        else: a = a.point(lambda q: int(q * .60))          # (chrome bowls are dark metal by day; as a plain colour they shone white from afar)
        A.paste(a, (x, y)); B.paste(b.filter(ImageFilter.GaussianBlur(.6)), (x, y))
    for i, (h, m) in enumerate(CELL): A.paste(h, (i * 64, 384, i * 64 + 64, 400)); B.paste(m, (i * 64, 384, i * 64 + 64, 400))
    A.save(os.path.join(tmp, 'col.png')); B.save(os.path.join(tmp, 'lit.png')); f, g = io.BytesIO(), io.BytesIO(); A.save(f, 'JPEG', quality=88); B.quantize(128).save(g, 'PNG'); return f.getvalue(), g.getvalue(), {k: L[k] + M[k] + (BOX[k],) for k in L}


def place(P, lamps):
    """Points on the skin (the car's axes, left side) -> their place on the sheet (u, v), by the lamp nearest."""
    from surf import poly_sd
    best = np.full(len(P), 9.); uv = np.zeros((len(P), 2))
    for U, D, Q, f, lo, hi, (x, y, w, h) in lamps:
        q = np.column_stack([P @ U, P[:, 2]]); d = poly_sd(Q, q) + np.abs(P @ D - f.ev(*q.T)) * .5; m = d < best; s = np.clip((q - lo) / (hi - lo), .004, .996); best[m] = d[m]; uv[m] = np.column_stack([(x + s[:, 0] * w) / W, (y + (1 - s[:, 1]) * h) / H])[m]
    return uv
CELLUV = lambda i: ((i + .5) / 8, 392 / H)


if __name__ == '__main__':
    import sys; sys.path.insert(0, HERE); from spec import CAR, HATCH
    from build import CACHE; r = sheets('hatch' if HATCH else CAR, CACHE, HATCH); print([len(x) for x in r[:2]], list(r[2]))

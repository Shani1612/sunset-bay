# The Carmel Market's photographed materials (CARMEL_LOG.md), one array of layers: python3 -I city/carmel/make_tex.py CACHE_DIR
# All CC0 from Poly Haven; cardboard and thin nylon are computed here (mine). Each layer's colour is over its own mean (the shader's tint is its colour in the game); the other picture
# holds the normal (R, G) and the roughness (B).
import json, os, sys, urllib.request
import numpy as np
from PIL import Image
D = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '../assets/carmel'); N = 512
UA = {'User-Agent': 'game-asset-builder/1.0'}
# the name, how much of its own colour stays, how even its large patches are made, contrast, the normal's strength
L = [('rusty_metal_sheet', .9, .2, 1, 1), ('green_metal_rust', .25, .4, 1, 1), ('rough_linen', .0, 1, .8, .9), ('CARD', 1, 0, 1, 1), ('weathered_planks', .7, .3, 1.15, 1.2),
     ('peeling_painted_wall', .6, .3, 1.1, 1.1), ('worn_asphalt', .4, .4, 1.1, 1.2), ('NYLON', 1, 0, 1, 1), ('hessian_230', .5, .8, 1.1, 1.3), ('concrete_pavement_03', .4, .4, 1.1, 1.2), ('dirty_tiles', .6, .4, 1, 1)]
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=80).read()
def pic(n, k, s):
    p = os.path.join(D, f'{n}_{s}.jpg')
    if not os.path.exists(p): open(p, 'wb').write(get(json.loads(get('https://api.polyhaven.com/files/' + n))[k]['1k']['jpg']['url']))
    return Image.open(p).convert('RGB').resize((N, N), Image.LANCZOS)
f = lambda i: np.asarray(i, float) / 255
def blur(a, r):
    n = a.shape[0]; w = np.fft.fftfreq(n) * n; g = np.exp(-2 * (np.pi * r / n) ** 2 * (w[:, None] ** 2 + w[None] ** 2)); return np.stack([np.fft.ifft2(np.fft.fft2(a[..., i]) * g).real for i in range(a.shape[2])], 2)
def noise(seed, ex, sx=1, sy=1):     # (noise that repeats, its spectrum falling as 1/f^ex, drawn out by sx, sy)
    g = np.random.default_rng(seed); w = np.fft.fftfreq(N) * N; q = np.sqrt((w[None] * sx) ** 2 + (w[:, None] * sy) ** 2) + 1; a = np.fft.ifft2(np.fft.fft2(g.normal(size=(N, N))) * q ** -ex).real; return (a - a.mean()) / a.std()
def made(n):
    if n == 'CARD':      # (the flutes showing through, fibres, stains, a crease or two)
        x = np.arange(N) / N * np.pi * 2; h = .35 * np.sin(x[None] * 64) + .25 * noise(1, 1.2) + .5 * noise(2, .6, 1, 5); c = 1 + .05 * np.sin(x[None] * 64) + .05 * noise(3, .5, 1, 6) + .10 * np.minimum(0, noise(4, 2.2)); r = .86 + .04 * noise(5, 1); k = .10
    else: a, b = noise(6, 2.0), noise(7, 2.0, 1, 3); h = 2.2 * (1 - np.abs(a)) + 1.6 * (1 - np.abs(b)) + .3 * noise(8, 1.3); c = 1 + .10 * (h - h.mean()) / h.std(); r = .30 + .05 * noise(9, 1); k = .28
    gx, gy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0); return np.repeat(np.clip(c, .3, 2)[..., None], 3, 2) * .5, np.clip(np.stack([.5 - gx * k, .5 + gy * k], 2), 0, 1), np.clip(r, 0, 1)[..., None]
A, B = [], []
for n, sat, flat, con, nk in L:
    c, m, r = made(n) if n.isupper() else (f(pic(n, 'Diffuse', 'd')) ** 2.2, f(pic(n, 'nor_gl', 'n')), f(pic(n, 'Rough', 'r'))[..., :1])
    c /= blur(c, 60) * flat + c.mean((0, 1)) * (1 - flat); g = c.mean(2, keepdims=True); c = np.clip(g + (c - g) * sat, 0, 4) ** con; c /= c.mean(); A.append(np.clip((c * .2140) ** (1 / 2.2), 0, 1)); B.append(np.concatenate([np.clip(.5 + (m[..., :2] - .5) * nk, 0, 1), r], 2)); print(n, round(float(r.mean()), 2))
for a, n, q in ((A, 'mat_d', 76), (B, 'mat_n', 72)):
    im = Image.fromarray((np.concatenate(a) * 255 + .5).astype('uint8')); im.save(os.path.join(OUT, n + '.jpg'), quality=q, optimize=True, progressive=True, subsampling=2); print(n, os.path.getsize(os.path.join(OUT, n + '.jpg')) // 1024, 'KB')

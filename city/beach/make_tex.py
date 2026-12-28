# The beach's photographed materials (BEACH_LOG.md), one array of layers: python3 -I city/beach/make_tex.py CACHE_DIR
# All CC0 from Poly Haven, fetched at 1k into CACHE_DIR. Each layer's colour is divided by its own mean, so that the shader's tint is its colour
# in the game and the photograph gives the rest; the other picture holds the normal (R, G) and the hollows (B: the height and the shade in them).
import io, json, os, sys, urllib.request
import numpy as np
from PIL import Image, ImageFilter
D = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '../assets/beach')
UA = {'User-Agent': 'game-asset-builder/1.0'}
# the name, how much of its own colour stays, how even its large patches are made (0..1), contrast, the normal's strength
L = [('concrete_pavement_02', .25, .3, 1.15, 1.2), ('pavement_02', .0, .3, .8, 1.3), ('pavement_05', .3, .3, 1.2, 1.5), ('dirty_concrete', .5, .75, .75, 1),
     ('old_planks_02', .7, .3, 1.2, 1.2), ('rock_boulder_dry', .6, .3, 1.1, 1.3), ('cliff_side', .45, .4, 1.1, 1.2), ('asphalt_04', .3, .5, 1, 1),
     ('playground_sand', .4, .8, 1, 1.5), ('park_sand', .3, .8, 1, 1.2), ('withered_grass', .8, .5, 1.1, 1.2), ('white_plaster_rough_01', .4, .6, 1, 1), ('cloth', 0, 1, 1, 1), ('palm_tree_bark', .4, .4, 1.15, 1.4)]
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=80).read()
def pic(n, k, s):
    p = os.path.join(D, f'{n}_{s}.jpg')
    if not os.path.exists(p): open(p, 'wb').write(get(json.loads(get('https://api.polyhaven.com/files/' + n))[k]['1k']['jpg']['url']))
    return Image.open(p).convert('RGB').resize((1024, 1024), Image.LANCZOS)
f = lambda i: np.asarray(i, float) / 255
def blur(a, r):      # (wrapped, so that the edges still meet)
    n = a.shape[0]; w = np.fft.fftfreq(n) * n; g = np.exp(-2 * (np.pi * r / n) ** 2 * (w[:, None] ** 2 + w[None] ** 2))
    return np.stack([np.fft.ifft2(np.fft.fft2(a[..., i]) * g).real for i in range(a.shape[2])], 2)
A, B = [], []
for n, sat, flat, con, nk in L:
    if n == 'cloth':
        c = f(Image.open(os.path.join(HERE, '../assets/tex/cloth_detail.jpg')).convert('RGB').resize((1024, 1024))).mean(2, keepdims=True).repeat(3, 2)
        m = f(Image.open(os.path.join(HERE, '../assets/tex/cloth_normal.jpg')).convert('RGB').resize((1024, 1024))); h = c[..., :1]; o = np.ones_like(h)
    else: c, m, h, o = f(pic(n, 'Diffuse', 'd')), f(pic(n, 'nor_gl', 'n')), f(pic(n, 'Displacement', 'h'))[..., :1], f(pic(n, 'AO', 'o'))[..., :1]
    c = c ** 2.2; g = c.mean(2, keepdims=True)
    if n == 'dirty_concrete': c = np.maximum(c, blur(c, 90) * .62)      # (its piles of leaves)
    c /= blur(c, 110) * flat + c.mean((0, 1)) * (1 - flat); g = c.mean(2, keepdims=True); c = g + (c - g) * sat; c = np.clip(c, 0, 4) ** con; c /= c.mean()
    A.append(np.clip((c * .2140) ** (1 / 2.2), 0, 1))
    h = h - blur(h, 60); h = np.clip(.5 + h / (h.std() * 5 + 1e-6), 0, 1); xy = np.clip(.5 + (m[..., :2] - .5) * nk, 0, 1)
    B.append(np.concatenate([xy, np.clip(h * (.35 + .65 * o), 0, 1)], 2))
for a, n, q in ((A, 'mat_d', 84), (B, 'mat_n', 80)):
    im = Image.fromarray((np.concatenate(a) * 255 + .5).astype('uint8')); im.save(os.path.join(OUT, n + '.jpg'), quality=q, optimize=True, progressive=True, subsampling=0 if n == 'mat_n' else 2)
    im.resize((512, 512 * len(L)), Image.LANCZOS).save(os.path.join(OUT, n + '_s.jpg'), quality=q, optimize=True, progressive=True, subsampling=0 if n == 'mat_n' else 2)

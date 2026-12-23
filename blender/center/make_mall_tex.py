#!/usr/bin/env python3
"""The mall's inside surfaces from scans (Poly Haven, CC0). For each: m_X.jpg (colour, evened out and toned) and m_X_n.jpg (the
normal's x and y in red and green, the roughness in blue). Writes them to city/assets/tex/."""
import os, json, urllib.request
import numpy as np
from PIL import Image, ImageFilter
C = os.path.expanduser('~/.cache/sunset-bay/mall/'); O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'city', 'assets', 'tex'); os.makedirs(C, exist_ok=True)
def get(u, p):
    if not os.path.exists(p): open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'game-asset-builder/1.0'}), timeout=60).read())
    return p
# source, name, mean colour, how much of its own colour stays, contrast, how much of its large patches go, size
for src, out, mean, sat, con, even, S in (('marble_01', 'tile', (203, 190, 168), .55, 1.35, .35, 1024), ('granite_tile_03', 'gran', (200, 196, 192), .1, 1.5, .5, 1024), ('terrazzo_tiles', 'terr', (206, 200, 190), .35, 1.0, .5, 1024),
                                          ('smooth_concrete_floor', 'conc', (158, 154, 148), .12, .8, .3, 1024), ('laminate_floor_02', 'wood', (176, 140, 103), .9, 1.1, .3, 1024), ('painted_plaster_wall', 'plas', (226, 226, 226), .0, .9, .5, 512)):
    F = json.load(open(get(f'https://api.polyhaven.com/files/{src}', C + src + '.json')))
    im = {k: Image.open(get(F[n]['2k']['jpg']['url'], C + src + '_' + k + '.jpg')).convert('RGB').resize((S, S), Image.LANCZOS) for k, n in (('a', 'Diffuse'), ('n', 'nor_gl'), ('r', 'Rough'))}
    a = np.asarray(im['a'], 'f4'); W = Image.fromarray(np.tile(np.asarray(im['a']), (3, 3, 1))).filter(ImageFilter.GaussianBlur(S / 7)); low = np.asarray(W, 'f4')[S:2 * S, S:2 * S]; a = a - (low - low.mean((0, 1))) * even
    m = a.mean((0, 1)); l = a.mean(2, keepdims=True); d = a - m; dl = l - l.mean(); a = np.array(mean) + (dl + (d - dl) * sat) * con
    Image.fromarray(np.clip(a, 0, 255).astype('u1')).save(f'{O}/m_{out}.jpg', quality=85); n = np.asarray(im['n']).copy(); n[..., 2] = np.asarray(im['r'])[..., 0]; Image.fromarray(n).save(f'{O}/m_{out}_n.jpg', quality=86, subsampling=0)
    i = json.load(open(get(f'https://api.polyhaven.com/info/{src}', C + src + '_i.json'))); print(src, m.round(), i.get('dimensions'), 'rough', np.asarray(im['r'])[..., 0].mean().round(), [os.path.getsize(f'{O}/m_{out}{k}.jpg') // 1024 for k in ('', '_n')])

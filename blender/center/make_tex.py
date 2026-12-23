#!/usr/bin/env python3
"""The Center's scanned surfaces (Poly Haven, CC0): stone cladding from marble_01, sidewalk slabs from concrete_pavement.
Writes city/assets/tex/{ctrstone,ctrpave}_{albedo,normal,rough}.jpg."""
import os, json, urllib.request
import numpy as np
from PIL import Image
C = os.path.expanduser('~/.cache/sunset-bay/center/'); O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'city', 'assets', 'tex'); os.makedirs(C, exist_ok=True)
def get(u, p):
    if not os.path.exists(p): open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'game-asset-builder/1.0'}), timeout=60).read())
    return p
for src, out, mean, sat, con in (('marble_01', 'ctrstone', (206, 196, 176), .55, 1.25), ('concrete_pavement', 'ctrpave', (128, 117, 104), .8, 1.1)):
    F = json.load(open(get(f'https://api.polyhaven.com/files/{src}', C + src + '.json')))
    im = {k: Image.open(get(F[n]['2k']['jpg']['url'], C + src + '_' + k + '.jpg')).convert('RGB').resize((1024, 1024), Image.LANCZOS) for k, n in (('a', 'Diffuse'), ('n', 'nor_gl'), ('r', 'Rough'))}
    a = np.asarray(im['a'], 'f4'); m = a.mean((0, 1)); g = a.mean(2, keepdims=True); d = a - m; dg = g - g.mean(); a = np.array(mean) + (dg + (d - dg) * sat) * con
    Image.fromarray(np.clip(a, 0, 255).astype('u1')).save(f'{O}/{out}_albedo.jpg', quality=86); im['n'].save(f'{O}/{out}_normal.jpg', quality=88)
    im['r'].convert('L').save(f'{O}/{out}_rough.jpg', quality=82); print(src, m, json.load(open(get(f'https://api.polyhaven.com/info/{src}', C + src + '_i.json'))).get('dimensions'), [os.path.getsize(f'{O}/{out}_{k}.jpg') // 1024 for k in ('albedo', 'normal', 'rough')], np.asarray(im['r']).mean())

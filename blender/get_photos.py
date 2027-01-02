"""The photographed surfaces (CC0, Poly Haven) that propkit's 'photo' paints use, into ~/.cache/sunset-bay/street: python3 blender/get_photos.py   (then make_tlvstreet.py)"""
import json, os, urllib.request
import numpy as np
from PIL import Image, ImageFilter
D = os.path.expanduser('~/.cache/sunset-bay/street'); os.makedirs(D, exist_ok=True); get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'game-asset-builder/1.0'}), timeout=90).read()
N = {n: n for n in 'brown_mud_leaves_01 curly_teddy_natural dirty_concrete floral_jacquard gingham_check green_metal_rust japanese_camphor_bark rough_wood rusty_metal_02 rusty_painted_metal weathered_planks'.split()}; N.update(marble='marble_01', linen='rough_linen', denim='denim_fabric', leather='brown_leather')
for n, a in N.items():
    p = f'{D}/{n}_col.jpg'
    if os.path.exists(p): continue
    F = json.loads(get('https://api.polyhaven.com/files/' + a)); k = next(k for k in ('Diffuse', 'diffuse', 'diff', 'col_01', 'col1', 'col_1') if k in F); open(p, 'wb').write(get(F[k]['1k']['jpg']['url'])); print(n, k, Image.open(p).size)
p = f'{D}/metal_col.jpg'      # (brushed metal: drawn, long fine lines)
if not os.path.exists(p): r = np.random.default_rng(3); a = r.normal(168, 26, (1024, 1024)).astype(np.float32); f = np.fft.irfft2(np.fft.rfft2(a) * np.exp(-(np.fft.rfftfreq(1024) * 60) ** 2)[None, :], s=(1024, 1024)); f = (f - f.mean()) / f.std() * 11 + 172; Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).convert('RGB').save(p, quality=92); print('metal')

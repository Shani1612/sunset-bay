#!/usr/bin/env python3
"""The Azrieli area's scanned textures (Poly Haven, CC0): python3 blender/make_azrieli_tex.py  (needs pillow)
Each set: _c colour, _n normal (GL), _a (R ambient occlusion, G roughness, B metalness), into city/assets/textures/azrieli."""
import json, os, subprocess, tempfile
from PIL import Image
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'city', 'assets', 'textures', 'azrieli'); os.makedirs(OUT, exist_ok=True); T = tempfile.mkdtemp()
get = lambda u, f: subprocess.run(['curl', '-sfL', '-A', 'game-asset-builder/1.0', '-o', f, u], check=True)
#          name      asset                        colour's size, the others'
SETS = dict(conc=('concrete_wall_008', 2048, 1024), raw=('concrete_layers_02', 1024, 1024), stone=('gravel_stones', 1024, 512), pave=('concrete_pavement', 1024, 1024), dirt=('grass_path_2', 1024, 512), roof=('gravel_embedded_concrete', 1024, 512))
for k, (a, c, n) in SETS.items():
    get('https://api.polyhaven.com/files/' + a, T + '/f.json'); F = json.load(open(T + '/f.json')); g = lambda m, s: F[m][s]['jpg']['url']
    for m, s, o in (('Diffuse', c, 'c'), ('nor_gl', n, 'n'), ('arm', n, 'a')):
        get(g(m, '2k' if s > 1024 else '1k'), T + '/i.jpg'); im = Image.open(T + '/i.jpg').convert('RGB'); im = im.resize((s, s), Image.LANCZOS) if im.width != s else im
        im.save(f'{OUT}/{k}_{o}.jpg', quality=82 if o == 'c' else 86 if o == 'n' else 78, optimize=True); print(k, o, os.path.getsize(f'{OUT}/{k}_{o}.jpg') // 1024, 'KB')

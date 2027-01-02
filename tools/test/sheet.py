"""One sheet from a folder of model_studio.js: a row a model, its views side by side. python sheet.py FOLDER OUT.jpg [models across] [from] [to]"""
import glob, os, sys
from PIL import Image, ImageDraw
F = sorted(glob.glob(sys.argv[1] + '/*' + os.environ.get('ONLY', '') + '.jpg')); G = {}
for f in F: G.setdefault(os.path.basename(f).split('~')[0], []).append(f)
K = list(G)[int(sys.argv[4]) if len(sys.argv) > 4 else 0:int(sys.argv[5]) if len(sys.argv) > 5 else None]; c = int(sys.argv[3]) if len(sys.argv) > 3 else 2; w, h = Image.open(F[0]).size; v = max(len(G[k]) for k in K); S = Image.new('RGB', (w * v * c, h * -(-len(K) // c))); d = ImageDraw.Draw(S)
for i, k in enumerate(K):
    for j, f in enumerate(G[k]): S.paste(Image.open(f), ((i % c * v + j) * w, i // c * h))
    d.rectangle((i % c * v * w, i // c * h, i % c * v * w + 7 * len(k) + 6, i // c * h + 14), fill='white'); d.text((i % c * v * w + 3, i // c * h + 2), k, fill='black')
if S.width > 2000: S = S.resize((2000, S.height * 2000 // S.width))
S.save(sys.argv[2], quality=85); print(S.size, len(K))

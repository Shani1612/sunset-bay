"""Tel Aviv's ground, from photographs (Poly Haven, CC0, in ~/.cache/sunset-bay/ground) -> city/assets/tex/:
pavers_*   the sidewalk: grey-brown concrete pavers 10 x 20 cm in running bond, 3.6 m a tile, each its own shade, trodden and spotted
tlvgrass_* a trodden city lawn, 2 m a tile;  tlvearth_* the bare sandy red-brown soil (hamra), 1.3 m a tile
Run: python3 blender/make_tlvground_tex.py"""
import os
import numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, '..', 'city', 'assets', 'tex'); C = os.path.expanduser('~/.cache/sunset-bay/ground/'); S = 1024
rg = np.random.default_rng(7)


def img(n, s): return np.asarray(Image.open(C + n + '.jpg').convert('RGB').resize((s, s), 1)).astype(np.float32)
def noise(n, base, octs=4):
    """tileable noise, 0..1"""
    a = np.zeros((n, n), np.float32); w = 0
    for o in range(octs):
        g = rg.random((base << o, base << o)).astype(np.float32); g = np.tile(g, (3, 3)); q = Image.fromarray(g).resize((3 * n, 3 * n), 3); a += np.asarray(q)[n:2 * n, n:2 * n] * 0.5 ** o; w += 0.5 ** o
    a /= w; return (a - a.min()) / (a.max() - a.min())
def save(n, a, q): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(O, n + '.jpg'), quality=q); print(n, os.path.getsize(os.path.join(O, n + '.jpg')) // 1024, 'KB', a.mean((0, 1)).round())
def soft(a, lo, hi): t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)


# the sidewalk
h = S // 2; a = img('pavement_06_col', h); nr = img('pavement_06_nor', h); L = a.mean(-1)
rows, cols = 18, 9; rh = h / rows; prof = L.mean(1); oy = min(range(int(rh)), key=lambda o: sum(prof[int(o + k * rh) % h] for k in range(rows)))   # (where the joints run)
shade = np.ones((S, S), np.float32); warm = np.zeros((S, S), np.float32); bw = h / cols
for j in range(2 * rows):
    y0 = int(round(oy + j * rh)); band = L[[(y0 + int(rh * f)) % h for f in (.3, .4, .5, .6, .7)]].mean(0); ox = min(range(int(bw)), key=lambda o: sum(band[int(o + k * bw) % h] + band[int(o + k * bw + 1) % h] for k in range(cols)))
    ys = np.arange(y0, y0 + int(round(rh)) + 1) % S
    for i in range(2 * cols): xs = np.arange(int(round(ox + i * bw)), int(round(ox + (i + 1) * bw)) + 1) % S; k = rg.normal(1, 0.055) * (0.86 if rg.random() < 0.07 else 1); shade[np.ix_(ys, xs)] = k; warm[np.ix_(ys, xs)] = rg.normal(0, 0.02)
a = np.tile(a, (2, 2, 1)); nr = np.tile(nr, (2, 2, 1)); L = a.mean(-1, keepdims=True); a = L + (a - L) * 0.2; a = a / a.mean() * 142; a = 142 + (a - 142) * 1.05
a *= shade[..., None]; a[..., 0] *= 1 + warm; a[..., 2] *= 1 - warm
n1, n2 = noise(S, 3), noise(S, 14, 3); a *= (0.90 + 0.17 * n1)[..., None]; a *= (1 - 0.13 * soft(n2, 0.60, 0.85))[..., None]                                   # (trodden and stained)
sp = np.zeros((S, S), np.float32)                                                                                                                             # (old gum, flattened grey)
for _ in range(26):
    x, y = rg.integers(0, S, 2); r = rg.uniform(2.5, 5.5); yy, xx = np.mgrid[-8:9, -8:9]; m = np.clip((r - np.hypot(xx, yy * rg.uniform(.8, 1.2))) / 1.4, 0, 1) * rg.uniform(.35, .75); sp[np.ix_((y + yy[:, 0]) % S, (x + xx[0]) % S)] = np.maximum(sp[np.ix_((y + yy[:, 0]) % S, (x + xx[0]) % S)], m)
a = a * (1 - sp[..., None]) + np.array([72, 70, 67]) * sp[..., None]; a *= np.array([1.012, 1.0, 0.968]); save('pavers_albedo', a, 86); save('pavers_normal', nr, 84)

# the lawn: the photograph's straw and leaves kept, its blades greener
a = img('leafy_grass_col', S); n = img('leafy_grass_nor', S); f = img('forrest_ground_01_col', S); L = a.mean(-1, keepdims=True) / a.mean(); gr = np.clip((a[..., 1:2] - a[..., 0:1]) / 40 + 0.42, 0, 1)
green = np.array([62, 88, 34]) * L ** 1.6; straw = np.array([112, 104, 62]) * L ** 1.4; m = soft(noise(S, 5, 5), 0.25, 0.75)[..., None]; g = np.clip(gr * 0.75 + 0.55 - 0.32 * m, 0, 1); a = green * g + straw * (1 - g); save('tlvgrass_albedo', a, 84); save('tlvgrass_normal', n, 78)

# the soil
a = img('brown_mud_col', S // 2); L = a.mean(-1, keepdims=True) / a.mean(); a = np.array([128, 96, 68]) * L ** 0.9; save('tlvearth_albedo', a, 84); save('tlvearth_normal', img('brown_mud_nor', S // 2), 80)

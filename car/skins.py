"""The cars' small surfaces, one picture for all of them: python car/skins.py -> city/assets/car/skins.jpg, eight squares of 512 one under the other
(the game reads them as the layers of one texture). Red and green: the normal's x and y; blue: how worn or hollow, for the roughness and the shade.
Leather and the headliner are Poly Haven's (CC0): leather_white and scuba_suede by polyhaven.com, their 1K maps in car/src; the rest is drawn here."""
import os, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); N = 512; R = np.random.default_rng(11)
#        layer: size of the square in metres (materials.py's `tex` names)
LAYERS = [('grain', .045), ('leather', .110), ('fabric', .064), ('carpet', .070), ('brushed', .120), ('cast', .060), ('suede', .140), ('orange', .050)]


def blur(h, s): return gaussian_filter(h, s, mode='wrap')
def norm(h, k):
    """A height field (in pixels' own unit, tiling) to normal x, y and a hollow value."""
    a = (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * k; b = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; l = np.sqrt(a * a + b * b + 1); w = h - blur(h, 24); w = .5 + w / (6 * w.std() + 1e-9); return np.dstack([a / l * .5 + .5, b / l * .5 + .5, np.clip(w, 0, 1)])
def cells(n):
    p = R.random((n, 2)) * N; q = np.vstack([p + [i * N, j * N] for i in (-1, 0, 1) for j in (-1, 0, 1)]); g = np.stack(np.meshgrid(np.arange(N), np.arange(N)), -1).reshape(-1, 2); d, _ = cKDTree(q).query(g, k=2); return (d[:, 1] - d[:, 0]).reshape(N, N)


def grain():      # moulded plastic: small rounded islands with narrow valleys
    c = cells(1700); return norm(blur(np.minimum(c / 5., 1), 1.1) + blur(R.random((N, N)), 1.2) * .35, 1.5)
def fabric():     # a plain weave of two-ply yarn, every few threads a lighter one
    y, x = np.mgrid[:N, :N]; T = 16; u, v = x / T, y / T; o = (np.floor(u) + np.floor(v)) % 2; a = np.sin((u % 1) * np.pi) ** .7 * (.55 + .45 * np.cos(((v % 1) - .5) * np.pi)); b = np.sin((v % 1) * np.pi) ** .7 * (.55 + .45 * np.cos(((u % 1) - .5) * np.pi))
    ply = np.where(o, np.sin((x + y * 1.2) * .9), np.sin((y - x * 1.2) * .9)) * .10; return norm(blur(np.where(o, a, b) + ply + R.random((N, N)) * .25, .8), 2.0)
def carpet():     # short tufts
    h = np.zeros((N, N)); p = R.random((9000, 2)) * N; d = R.normal(0, 1, (9000, 2)); z = R.random(9000)
    for i in range(9): h[((p[:, 1] + d[:, 1] * i * .8) % N).astype(int), ((p[:, 0] + d[:, 0] * i * .8) % N).astype(int)] = z * (i + 3) / 11
    return norm(blur(h, 1.0), 2.6)
def brushed():    # long fine scratches along x
    h = R.random((N, N)); f = np.fft.fft(h, axis=1); f *= np.exp(-(np.fft.fftfreq(N) * 70) ** 2); h = np.real(np.fft.ifft(f, axis=1)); h = h / h.std(); return norm(blur(h, (.5, 0)) * .16, 1.)
def cast():
    return norm(blur(R.random((N, N)), 1.6) * 5 + blur(R.random((N, N)), 5) * 9, .9)
def orange():     # the paint's own skin, very shallow
    h = blur(R.random((N, N)), 13); h = h / h.std(); return norm(h, .30)
def photo(n, k, crop=None):
    q = np.asarray(Image.open(os.path.join(HERE, 'src', n + '_nor_gl.jpg')).convert('RGB').resize((N, N), Image.LANCZOS)) / 255.; r = np.asarray(Image.open(os.path.join(HERE, 'src', n + '_rough.jpg')).convert('L').resize((N, N), Image.LANCZOS)) / 255.
    xy = q[..., :2] - q[..., :2].mean((0, 1)); r = r - blur(r, 30); return np.dstack([np.clip(.5 + xy * k, 0, 1), np.clip(.5 - r / (6 * r.std()), 0, 1)])
def leather():    # the photo's own pores, over drawn creases (its hide is smoother than a car seat's)
    p = photo('leather_white', 2.2); c = norm(blur(np.minimum(cells(900) / 5.5, 1), 1.5), 1.9); return np.clip(np.dstack([p[..., :2] * .6 + c[..., :2] - .3, p[..., 2] * .35 + c[..., 2] * .65]), 0, 1)
def suede(): return photo('scuba_suede', 2.6)


def main():
    A = np.vstack([globals()[n]() for n, _ in LAYERS]); out = os.path.join(HERE, '..', 'city', 'assets', 'car', 'skins.jpg')
    Image.fromarray((A * 255 + .5).astype(np.uint8)).save(out, quality=88, subsampling=0); print(os.path.getsize(out) // 1024, 'KB'); return A


if __name__ == '__main__': main()

"""The flat things on Tel Aviv's pavements and walls, one picture with a clear background (city/assets/tex/stdecals.png, 8 x 4 cells):
manhole lids, drain grates, tree pits, fallen leaves, stains, posters, notices, graffiti tags, grime under sills, plaster fallen
off. All drawn here from scratch: original designs, no real names. The game puts them on one instanced quad mesh (tlvStreet).

    python3 blender/make_street_decals.py [FONTS_DIR]
"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
F = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/.cache/sunset-bay/fonts')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'city', 'assets', 'tex', 'stdecals.png')
S = 512; C = 256; rg = np.random.default_rng(11)
def font(n, s): return ImageFont.truetype(os.path.join(F, n + '.ttf'), s)
def noise(oct_=5, base=4, seed=0, n=S):
    r = np.random.default_rng(seed); a = np.zeros((n, n)); amp = 1; tot = 0
    for o in range(oct_):
        k = base * 2 ** o
        if k > n: break
        im = Image.fromarray((r.random((k, k)) * 255).astype('uint8')).resize((n, n), Image.BICUBIC); a += np.asarray(im) / 255 * amp; tot += amp; amp *= 0.55
    a /= tot; return np.clip((a - a.min()) / (a.max() - a.min()), 0, 1)
def new(): return Image.new('RGBA', (S, S), (0, 0, 0, 0))
def soft(a, lo, hi): return np.clip((a - lo) / (hi - lo), 0, 1)
def rgba(rgb, a): return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), np.clip(a, 0, 1) * 255]).astype('uint8'), 'RGBA')
def flat(c): return np.ones((S, S, 3)) * np.array(c)
Y, X = np.mgrid[0:S, 0:S] / S - 0.5; R = np.hypot(X, Y)
def dirt(im, seed, k=0.35, rust=0.0):
    a = np.asarray(im).astype(float); n = noise(6, 4, seed); a[..., :3] *= (1 - k * n)[..., None]
    if rust: m = soft(noise(6, 6, seed + 50), 0.55, 0.7) * rust; a[..., :3] = a[..., :3] * (1 - m[..., None]) + np.array([112, 58, 28]) * m[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA')
def manhole(seed, sq=False):
    im = new(); d = ImageDraw.Draw(im)
    if not sq:
        d.ellipse((20, 20, 492, 492), fill=(120, 116, 108, 255)); d.ellipse((48, 48, 464, 464), fill=(38, 36, 34, 255)); d.ellipse((56, 56, 456, 456), fill=(92, 86, 80, 255))
        for r in (175, 130, 85): d.ellipse((256 - r, 256 - r, 256 + r, 256 + r), outline=(60, 56, 52, 255), width=9)
        for k in range(24): a = math.pi * k / 12; d.line((256 + 88 * math.cos(a), 256 + 88 * math.sin(a), 256 + 172 * math.cos(a), 256 + 172 * math.sin(a)), fill=(60, 56, 52, 255), width=8)
        for k in range(5):
            for j in range(5):
                if math.hypot(k - 2, j - 2) < 2.4: d.rectangle((256 + (k - 2) * 28 - 9, 256 + (j - 2) * 28 - 9, 256 + (k - 2) * 28 + 9, 256 + (j - 2) * 28 + 9), fill=(66, 62, 58, 255))
        for a in (0.6, 0.6 + math.pi): d.ellipse((256 + 150 * math.cos(a) - 12, 256 + 150 * math.sin(a) - 12, 256 + 150 * math.cos(a) + 12, 256 + 150 * math.sin(a) + 12), fill=(20, 19, 18, 255))
    else:
        d.rectangle((24, 24, 488, 488), fill=(126, 121, 112, 255)); d.rectangle((54, 54, 458, 458), fill=(30, 29, 28, 255)); d.rectangle((62, 62, 450, 450), fill=(98, 94, 90, 255))
        for j in range(13):
            for i in range(13): x, y = 76 + i * 29, 76 + j * 29; d.line((x, y + (0 if (i + j) % 2 else 18), x + 18, y + (18 if (i + j) % 2 else 0)), fill=(66, 63, 60, 255), width=6)
        d.rectangle((250, 62, 256, 450), fill=(34, 32, 31, 255))
    return dirt(im, seed, 0.45, 0.7)
def grate(seed):
    im = new(); d = ImageDraw.Draw(im); d.rectangle((16, 130, 496, 382), fill=(86, 80, 74, 255)); d.rectangle((34, 148, 478, 364), fill=(14, 13, 12, 255))
    for i in range(15): d.rectangle((40 + i * 30, 148, 40 + i * 30 + 13, 364), fill=(104, 94, 86, 255))
    for y in (205, 250, 300): d.rectangle((34, y, 478, y + 9), fill=(92, 84, 76, 255))
    return dirt(im, seed, 0.5, 0.9)
def pit(seed):
    im = new(); d = ImageDraw.Draw(im); d.rectangle((14, 14, 498, 498), fill=(150, 143, 132, 255)); d.rectangle((58, 58, 454, 454), fill=(74, 58, 44, 255))
    for k in range(8): p = 14 + k * 60.5; [d.line(q, fill=(96, 90, 82, 255), width=4) for q in ((p, 14, p, 58), (p, 454, p, 498), (14, p, 58, p), (454, p, 498, p))]
    a = np.asarray(im).astype(float); m = (np.maximum(abs(X), abs(Y)) < 0.387); n = noise(7, 8, seed); a[..., :3] *= np.where(m, 0.55 + 0.9 * n, 0.75 + 0.3 * n)[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA'); return leafs(im, 60, seed, 200, True)
def leafs(im, n, seed, spread=215, box=False):
    r = np.random.default_rng(seed)
    for k in range(n):
        x, y = (r.uniform(-spread, spread, 2) if box else r.normal(0, spread * 0.42, 2)) + 256
        if not (20 < x < 492 and 20 < y < 492): continue
        L = r.uniform(11, 21); w = L * r.uniform(0.34, 0.5); t = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(t); c = [(142, 112, 52), (168, 132, 58), (98, 88, 40), (120, 74, 38), (92, 104, 48), (156, 96, 44)][int(r.integers(6))]; c = tuple(int(v * r.uniform(0.75, 1.1)) for v in c)
        d.ellipse((32 - L, 34 - w, 32 + L, 36 + w), fill=(20, 16, 12, 90)); d.polygon([(32 - L, 32), (32 - L * 0.3, 32 - w), (32 + L * 0.4, 32 - w * 0.8), (32 + L, 32), (32 + L * 0.4, 32 + w * 0.8), (32 - L * 0.3, 32 + w)], fill=c + (255,)); d.line((32 - L - 4, 32, 32 + L, 32), fill=tuple(int(v * 0.65) for v in c) + (255,), width=2); t = t.rotate(r.uniform(0, 360), Image.BICUBIC); im.alpha_composite(t, (int(x - 32), int(y - 32)))
    return im
def stain(seed, c, k, r0=0.40):
    n = noise(6, 3, seed); a = soft(r0 - R + (n - 0.5) * 0.34, 0, 0.12) * (0.45 + 0.55 * noise(6, 6, seed + 1)) * k; return rgba(flat(c), a)
def spots(seed):
    im = new(); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    for k in range(70): x, y = r.uniform(24, 488, 2); q = r.uniform(3, 8); v = int(r.choice([30, 42, 170, 190], p=[0.45, 0.35, 0.1, 0.1])); d.ellipse((x - q, y - q * r.uniform(0.6, 1), x + q, y + q), fill=(v, v, int(v * 0.95), int(r.uniform(90, 170))))
    for k in range(9): x, y = r.uniform(60, 450, 2); d.rectangle((x, y, x + 14, y + 4), fill=(214, 196, 160, 255)); d.rectangle((x + 10, y, x + 14, y + 4), fill=(190, 120, 60, 255))
    return im.filter(ImageFilter.GaussianBlur(0.8))
def patch(seed):
    n = noise(6, 5, seed); m = soft(0.44 - np.maximum(abs(X), abs(Y) * 1.25) + (n - 0.5) * 0.05, 0, 0.012); g = 70 + 60 * noise(7, 64, seed + 1); rgb = np.dstack([g, g * 0.98, g * 0.95]); im = rgba(rgb, m); d = ImageDraw.Draw(im); r = np.random.default_rng(seed); x, y = 80.0, 256.0
    pts = [(x, y)]
    for k in range(14): x += r.uniform(15, 35); y += r.normal() * 22; pts.append((x, y))
    d.line(pts, fill=(28, 27, 26, 255), width=4); return im
def T(d, xy, s, f, fill, anchor='mm'): d.text(xy, s, font=f, fill=fill, anchor=anchor)
def wear_paper(im, seed, tear=0.05):
    n = noise(6, 5, seed); m = soft(0.485 - np.maximum(abs(X), abs(Y)) + (n - 0.62) * tear * 2, 0, 0.006); hole = 1 - soft(noise(6, 4, seed + 9), 0.80, 0.815); a = np.asarray(im).astype(float); cr = noise(7, 6, seed + 3)
    a[..., :3] = a[..., :3] * (0.72 + 0.34 * cr)[..., None] * np.array([1.0, 0.975, 0.92]); fade = soft(noise(5, 3, seed + 5), 0.35, 0.8) * 0.30; a[..., :3] = a[..., :3] * (1 - fade[..., None]) + np.array([205, 198, 184]) * fade[..., None]; a[..., 3] = 255 * m * hole; return Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA')
def poster(k, seed):
    P = [((28, 26, 40), (250, 196, 46), (228, 74, 60)), ((236, 90, 48), (252, 240, 214), (32, 32, 38)), ((22, 92, 96), (250, 232, 190), (240, 120, 70)), ((244, 214, 70), (30, 30, 34), (206, 44, 52)), ((120, 38, 92), (248, 214, 224), (250, 180, 60)), ((240, 236, 224), (26, 60, 120), (222, 60, 48))][k]; im = Image.new('RGBA', (S, S), P[0] + (255,)); d = ImageDraw.Draw(im); r = np.random.default_rng(seed)
    big = font('secular', 104); mid = font('rubik', 44); sm = font('rubik', 28)
    if k == 0: d.ellipse((116, 150, 396, 430), fill=P[1]); d.ellipse((176, 210, 336, 370), fill=P[0]); d.ellipse((236, 270, 276, 310), fill=P[2]); T(d, (256, 82), 'הופעה חיה', big, P[1]); T(d, (256, 470), 'יום חמישי · 21:00', mid, (240, 240, 240))
    if k == 1: [d.polygon([(256, 300), (256 + 520 * math.cos(a), 300 + 520 * math.sin(a)), (256 + 520 * math.cos(a + .16), 300 + 520 * math.sin(a + .16))], fill=(250, 150, 70)) for a in np.arange(0, 6.28, .392)]; T(d, (256, 200), 'מסיבת', font('secular', 130), P[2]); T(d, (256, 320), 'גג', font('secular', 170), P[1]); T(d, (256, 466), 'כל שישי מהצהריים', mid, P[2])
    if k == 2: [d.rectangle((40 + i * 54, 420 - h, 78 + i * 54, 420), fill=P[2] if i % 2 else P[1]) for i, h in enumerate((90, 180, 130, 230, 160, 250, 120, 190))]; T(d, (256, 90), 'ג׳ז ברחוב', big, P[1]); T(d, (256, 466), 'כניסה חופשית', mid, P[1])
    if k == 3: d.rectangle((0, 0, 512, 150), fill=P[2]); T(d, (256, 76), 'שוק פשפשים', font('secular', 88), P[0]); T(d, (256, 236), 'בגדים · תקליטים', mid, P[1]); T(d, (256, 300), 'רהיטים · ספרים', mid, P[1]); T(d, (256, 420), 'בשבת', font('secular', 130), P[1])
    if k == 4: d.ellipse((150, 60, 362, 330), fill=P[1]); d.ellipse((200, 160, 236, 196), fill=P[0]); d.ellipse((276, 160, 312, 196), fill=P[0]); d.arc((210, 200, 302, 280), 10, 170, fill=P[0], width=9); T(d, (256, 398), 'הצגה חדשה', font('secular', 92), P[2]); T(d, (256, 474), 'כרטיסים בקופה', mid, P[1])
    if k == 5: d.rectangle((30, 30, 482, 482), outline=P[1], width=10); T(d, (256, 118), 'דירה', font('secular', 130), P[1]); T(d, (256, 230), 'להשכרה', font('secular', 104), P[2]); T(d, (256, 330), '3 חדרים · קומה ב׳'.replace('3', '3'), mid, P[1]); T(d, (256, 400), 'מרפסת · מזגן', mid, P[1])
    return wear_paper(im, seed)
def notice(k, seed):
    im = Image.new('RGBA', (S, S), (238, 234, 222, 255)); d = ImageDraw.Draw(im)
    if k == 0:
        T(d, (256, 60), 'אבד חתול', font('rubik', 80), (190, 30, 30)); d.rectangle((116, 116, 396, 356), fill=(196, 180, 150)); d.ellipse((196, 176, 316, 300), fill=(120, 84, 50)); d.polygon([(200, 210), (204, 146), (246, 184)], fill=(120, 84, 50)); d.polygon([(312, 210), (308, 146), (266, 184)], fill=(120, 84, 50)); d.ellipse((222, 218, 238, 236), fill=(230, 210, 80)); d.ellipse((274, 218, 290, 236), fill=(230, 210, 80)); T(d, (256, 408), 'ג׳ינג׳י, חברותי מאוד', font('rubik', 38), (30, 30, 30)); y0 = 440
    else:
        T(d, (256, 80), 'שיעורי גיטרה' if k == 1 else 'הובלות קטנות', font('secular', 80), (30, 60, 130) if k == 1 else (20, 20, 20)); [d.rectangle((60, 150 + q * 42, 452 - (q * 37) % 120, 162 + q * 42), fill=(90, 90, 92)) for q in range(6)]; y0 = 412
    for q in range(9):
        x = 14 + q * 54; d.line((x, y0, x, 512), fill=(80, 80, 80), width=3); d.rectangle((x + 16, y0 + 12, x + 24, 500), fill=(120, 120, 122))
    a = wear_paper(im, seed, 0.02); q = np.asarray(a).copy()
    for i in rg.choice(9, 3, replace=False): q[y0:, 14 + i * 54:14 + (i + 1) * 54, 3] = 0
    return Image.fromarray(q, 'RGBA')
def layers(seed):
    """a wall of old posters pasted one on another and torn off"""
    im = new(); r = np.random.default_rng(seed)
    for k in range(16):
        q = [poster(int(r.integers(6)), int(r.integers(999))), notice(int(r.integers(3)), int(r.integers(999)))][int(r.random() < 0.3)]; z = int(r.uniform(150, 215)); q = q.resize((z, int(z * 1.35))).rotate(r.uniform(-7, 7), Image.BICUBIC, expand=True); im.alpha_composite(q, (int(r.uniform(0, S - q.width)), int(r.uniform(0, max(1, S - q.height)))))
    a = np.asarray(im).astype(float); t = soft(noise(6, 5, seed + 4), 0.60, 0.63); a[..., :3] = a[..., :3] * (1 - t[..., None]) + (np.array([214, 206, 190]) * (0.8 + 0.25 * noise(7, 16, 8))[..., None]) * t[..., None]; h = soft(noise(6, 4, seed + 7), 0.72, 0.74); a[..., 3] *= 1 - h; return Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA')
def tag(k, seed):
    """graffiti: letters-like strokes of a spray can, with overspray and runs; made-up shapes, no words of anyone's"""
    im = new(); r = np.random.default_rng(seed); col = [(24, 24, 28), (196, 30, 44), (30, 90, 190), (238, 238, 236), (40, 150, 90), (230, 120, 30)][k]; d = ImageDraw.Draw(im)
    if k in (3, 5):     # (a fat bubble piece: filled, outlined)
        x = 60; blobs = []
        for q in range(4): w = r.uniform(95, 120); h = r.uniform(170, 230); y = 256 + r.uniform(-25, 25); blobs.append((x, y - h / 2, x + w, y + h / 2)); x += w * 0.80
        for b in blobs: d.rounded_rectangle((b[0] - 11, b[1] - 11, b[2] + 11, b[3] + 11), 50, fill=(22, 22, 26, 255))
        for i, b in enumerate(blobs): d.rounded_rectangle(b, 44, fill=col + (255,)); cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; d.rounded_rectangle((cx - 13, cy + (10 if i % 2 else -52), cx + 13, cy + (56 if i % 2 else -10)), 12, fill=(22, 22, 26, 255)); d.line((b[0] + 16, b[1] + 60, b[0] + 28, b[1] + 26), fill=(255, 255, 255, 220), width=8); d.line((b[0], b[1] + 34, b[0], b[3] - 34), fill=(22, 22, 26, 255), width=8)
    else:
        x = 60; pts = []
        for q in range(7 if k != 4 else 5): pts += [(x, 256 + r.uniform(40, 110)), (x + r.uniform(10, 40), 256 - r.uniform(50, 130)), (x + r.uniform(30, 60), 256 + r.uniform(-30, 60))]; x += r.uniform(46, 62)
        c = []; P = [np.array(p) for p in pts]
        for i in range(1, len(P) - 2):
            for t in np.linspace(0, 1, 60, endpoint=False): c.append(tuple(0.5 * (2 * P[i] + (P[i + 1] - P[i - 1]) * t + (2 * P[i - 1] - 5 * P[i] + 4 * P[i + 1] - P[i + 2]) * t ** 2 + (3 * P[i] - P[i - 1] - 3 * P[i + 1] + P[i + 2]) * t ** 3)))
        for q, p in enumerate(c): w = 9 + 3 * math.sin(q * 0.2); d.ellipse((p[0] - w, p[1] - w, p[0] + w, p[1] + w), fill=col + (255,))
        d.line((70, 420, 430, 392), fill=col + (255,), width=13); d.ellipse((440, 380, 460, 400), fill=col + (255,))
    fog = im.filter(ImageFilter.GaussianBlur(13)); fa = np.asarray(fog).astype(float); fa[..., 3] *= 0.45 * (r.random((S, S)) > 0.35); base = Image.fromarray(fa.astype('uint8'), 'RGBA')
    for q in range(6): x = r.uniform(90, 420); y = r.uniform(300, 350); d.line((x, y, x, y + r.uniform(30, 100)), fill=col + (235,), width=int(r.integers(3, 6)))
    base.alpha_composite(im.filter(ImageFilter.GaussianBlur(1.1))); a = np.asarray(base).astype(float); a[..., 3] *= 0.80 + 0.2 * noise(6, 8, seed); return Image.fromarray(a.astype('uint8'), 'RGBA')
def drips(seed):
    r = np.random.default_rng(seed); a = np.zeros((S, S))
    for k in range(46): x = r.uniform(30, 482); w = r.uniform(3, 17); L = r.uniform(0.35, 1.0); t = np.arange(S) / S; a = np.maximum(a, np.exp(-((np.arange(S)[None, :] - x) / w) ** 2) * np.clip(1 - t / L, 0, 1)[:, None] ** 0.8 * r.uniform(0.35, 0.85))
    a *= soft(0.5 - abs(X), 0, 0.09) * (0.55 + 0.45 * noise(6, 8, seed)); return rgba(flat((52, 46, 38)), a * 0.75)
def peel(seed, brick=False):
    n = noise(6, 4, seed); f = 0.43 - np.hypot(X * 1.05, Y) + (n - 0.5) * 0.42; m = soft(f, 0, 0.008); rim = soft(f, 0, 0.008) - soft(f, 0.012, 0.026); g = noise(7, 32, seed + 1); rgb = flat((168, 158, 142)) * (0.74 + 0.36 * g)[..., None]
    if brick:
        yy = (np.arange(S) // 46)[:, None]; xx = (np.arange(S)[None, :] + (yy % 2) * 56) % 112; mort = (xx < 9) | ((np.arange(S)[:, None] % 46) < 8); inner = soft(f, 0.06, 0.075); rgb = rgb * (1 - inner[..., None]) + (np.where(mort[..., None], flat((150, 142, 128)), flat((158, 96, 66))) * (0.68 + 0.45 * g)[..., None]) * inner[..., None]
    rgb = rgb * (1 - 0.5 * rim[..., None]); sh = np.roll(m, 5, 0) * 0; return rgba(rgb, np.maximum(m, sh))
def sign_build(seed):
    im = Image.new('RGBA', (S, S), (238, 196, 40, 255)); d = ImageDraw.Draw(im); [d.polygon([(x, 0), (x + 40, 0), (x - 20, 70), (x - 60, 70)], fill=(28, 28, 30, 255)) for x in range(0, 640, 80)]; T(d, (256, 180), 'כאן בונים', font('rubik', 104), (28, 28, 30)); T(d, (256, 290), 'הכניסה לאתר', font('rubik', 60), (180, 30, 30)); T(d, (256, 360), 'אסורה', font('rubik', 78), (180, 30, 30)); d.rectangle((60, 430, 452, 444), fill=(28, 28, 30, 255)); d.rectangle((120, 462, 392, 474), fill=(28, 28, 30, 255)); return wear_paper(im, seed, 0.01)
def ad(k):
    im = new(); d = ImageDraw.Draw(im); a, b, c = [((252, 200, 90), (232, 92, 60), (60, 34, 70)), ((120, 206, 214), (250, 244, 226), (24, 70, 96))][k]
    for y in range(S): t = y / S; d.line((0, y, S, y), fill=tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3)) + (255,))
    if k == 0: d.ellipse((150, 170, 362, 382), fill=(255, 236, 170, 255)); [d.rectangle((0, 330 + q * 24, 512, 338 + q * 24), fill=(60, 34, 70, 60)) for q in range(7)]; d.rectangle((0, 330, 512, 512), fill=c + (150,)); T(d, (256, 96), 'קיץ בעיר', font('secular', 118), c); T(d, (256, 440), 'הופעות ליד הים', font('rubik', 54), (255, 240, 214))
    else: d.polygon([(130, 420), (210, 150), (302, 150), (382, 420)], fill=(255, 255, 255, 255)); d.rectangle((196, 130, 316, 156), fill=c); d.ellipse((190, 250, 322, 382), fill=(246, 150, 60, 255)); [d.line((256, 316, 256 + 62 * math.cos(q), 316 + 62 * math.sin(q)), fill=(255, 214, 150, 255), width=6) for q in np.arange(0, 6.28, .785)]; T(d, (256, 74), 'מיץ טרי', font('secular', 104), c); T(d, (256, 468), 'קר עכשיו', font('rubik', 54), c)
    return im
def timetable():
    im = Image.new('RGBA', (S, S), (244, 242, 236, 255)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 512, 96), fill=(30, 80, 140, 255)); T(d, (256, 48), 'תחנת אוטובוס', font('rubik', 62), (255, 255, 255))
    for q in range(5): d.rounded_rectangle((400, 116 + q * 78, 490, 176 + q * 78), 10, fill=(238, 160, 40, 255)); d.text((445, 146 + q * 78), str((4, 9, 18, 25, 61)[q]), font=font('rubik', 44), fill=(20, 20, 20), anchor='mm'); [d.rectangle((30 + j * 62, 128 + q * 78, 72 + j * 62, 138 + q * 78), fill=(90, 90, 96, 255)) for j in range(6)]; [d.rectangle((30 + j * 62, 152 + q * 78, 72 + j * 62, 160 + q * 78), fill=(150, 150, 154, 255)) for j in range(6)]
    return wear_paper(im, 77, 0.0)
def kioskS():
    im = new(); d = ImageDraw.Draw(im); T(d, (256, 256), 'קיוסק', font('secular', 220), (186, 44, 28)); return dirt(im, 3, 0.25)
def oil(seed): return Image.alpha_composite(stain(seed, (22, 21, 22), 0.75, 0.30), stain(seed + 3, (40, 36, 32), 0.4, 0.42))

cells = [manhole(1), manhole(2, True), grate(3), pit(4), leafs(new(), 95, 5), oil(6), stain(7, (46, 42, 36), 0.55), spots(8),
         patch(9), leafs(new(), 40, 10), stain(12, (120, 74, 40), 0.5, 0.34), poster(0, 21), poster(1, 22), poster(2, 23), poster(3, 24), poster(4, 25),
         poster(5, 26), notice(0, 27), notice(1, 28), notice(2, 29), layers(30), layers(31), tag(0, 41), tag(1, 42),
         tag(2, 43), tag(3, 44), tag(4, 45), tag(5, 46), drips(51), peel(52), peel(53, True), sign_build(54)]
im = Image.new('RGBA', (C * 8, C * 4), (0, 0, 0, 0))
extra = [ad(0), ad(1), timetable(), kioskS()]
im = Image.new('RGBA', (C * 8, C * 5), (0, 0, 0, 0)) if extra else im
for k, c in enumerate(cells + extra): im.paste(c.resize((C - 4, C - 4), Image.LANCZOS), ((k % 8) * C + 2, (k // 8) * C + 2))
# (colour under the clear pixels: the neighbours', so an edge doesn't go dark in the smaller mip levels)
a = np.asarray(im).astype(float); al = a[..., 3:4] / 255; blur = lambda x: np.dstack([np.asarray(Image.fromarray(np.clip(x[..., i], 0, 255).astype('uint8')).filter(ImageFilter.BoxBlur(12))) for i in range(x.shape[2])]); w = blur(al * 255) / 255; c = blur(a[..., :3] * al) / np.maximum(w, 1e-3); rgb = np.where(al > 0.02, a[..., :3], np.where(w > 1e-3, c, 110)); im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a[..., 3]]).astype('uint8'), 'RGBA').resize((2048, 1280))
full = Image.new('RGBA', (2048, 2048), (110, 110, 110, 0)); full.paste(im, (0, 0)); full = full.crop((0, 0, 2048, 1280)).resize((2048, 1024), Image.LANCZOS)
q = full.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG); q.save(OUT, optimize=True); print(OUT, os.path.getsize(OUT))
if len(sys.argv) > 2: bg = Image.new('RGBA', full.size, (176, 168, 152, 255)); bg.alpha_composite(q.convert('RGBA')); bg.convert('RGB').save(sys.argv[2])

"""The doors of the shops one walks into in Tel Aviv (city/assets/doors.glb): for each shop its two leaves, what is fixed
round them, a rolled-up metal shutter in its box over the front, the shutter's curtain, and a hanging "open" sign.
Run: tools/test/bvenv/bin/python blender/make_doors.py

In the game's axes about the middle of the doorway on the glass line, on the floor's level: x to the right as seen from
the street, y up, z out to the street. Parts: D<n>_L and D<n>_R (each about its own hinge: at the inner edge of the
frame, so a leaf opened by 90 degrees into the shop lies along the reveal and never enters the frame), D<n>_fix,
D<n>_curtain (hangs 1 m down from y = 0, scaled in the game), D<n>_open (about its hook, on the right leaf). What the game
needs to know is in D<n>_fix's extras. Doors: 101, 103, 105, 107-109 aluminium and glass; 104, 106, 110 old painted wood with panes;
20 automatic, sliding; 14, 19 glass leaves between two fixed panes; 102 (an open stall) only the shutter."""
import bpy, bmesh, math, os, json, io, random, sys, urllib.request
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'city', 'assets', 'doors.glb')
CACHE = os.path.join(os.path.expanduser('~'), '.cache', 'sunset-bay'); TMP = os.path.join(CACHE, 'doors'); os.makedirs(TMP, exist_ok=True)
FH, FS, FD = (os.path.join(CACHE, 'fonts', f) for f in ('amatic.ttf', 'rubik.ttf', 'secular.ttf'))

# n: kind, doorway width, front width, x of the front's middle from the door's, frame colour, the leaves' height
SHOPS = {
    101: dict(kind='alu', w=1.4, W=6.0, x0=-1.75, col='alu', H=2.22, stick=['hours', 'credit', 'camera'], sign='red'),
    102: dict(kind='none', w=1.3, W=6.0, x0=-1.65, col='green', H=2.22, stick=[], sign=None),
    103: dict(kind='alu', w=1.4, W=6.5, x0=-2.25, col='white', H=2.22, stick=['hours', 'delivery', 'credit'], sign='red'),
    104: dict(kind='wood', w=1.4, W=6.0, x0=1.8, col='woodA', H=2.22, stick=['hours2', 'credit'], sign='wood'),
    105: dict(kind='alu', w=1.8, W=6.5, x0=0.0, col='graph', H=2.22, stick=['hours', 'wanted', 'credit'], sign='blue'),
    106: dict(kind='wood', w=1.4, W=6.0, x0=-1.8, col='woodB', H=2.22, stick=['hours2', 'delivery'], sign='wood'),
    107: dict(kind='alu', w=1.4, W=6.0, x0=-1.7, col='graph', H=2.22, stick=['hours', 'credit', 'camera'], sign='red'),
    108: dict(kind='alu', w=1.4, W=6.5, x0=-2.25, col='alu', H=2.22, stick=['hours', 'delivery', 'credit'], sign='blue'),
    109: dict(kind='alu', w=1.4, W=6.0, x0=1.8, col='white', H=2.22, stick=['hours2', 'credit'], sign='red'),
    110: dict(kind='wood', w=1.4, W=6.5, x0=2.05, col='woodA', H=2.22, stick=['hours2', 'credit'], sign='wood'),
    111: dict(kind='alu', w=1.6, W=6.5, x0=0.0, col='graph', H=2.22, stick=['hours', 'credit', 'camera'], sign='red'),
    112: dict(kind='alu', w=1.5, W=6.5, x0=-1.9, col='graph', H=2.22, stick=['hours', 'credit'], sign='blue'),
    113: dict(kind='alu', w=1.7, W=6.5, x0=0.0, col='white', H=2.22, stick=['hours2', 'delivery', 'credit'], sign='blue'),
    114: dict(kind='alu', w=1.6, W=6.5, x0=-0.55, col='graph', H=2.22, stick=['hours2', 'credit'], sign='wood'),
    115: dict(kind='alu', w=1.6, W=6.5, x0=0.0, col='white', H=2.22, stick=['hours', 'credit'], sign='red'),
    116: dict(kind='slide', w=1.5, W=6.0, x0=-1.5, col='alu', H=2.22, stick=['auto', 'credit'], sign='blue'),
    117: dict(kind='alu', w=1.5, W=6.0, x0=0.0, col='brass', H=2.22, stick=['hours', 'camera', 'credit'], sign='wood'),
    118: dict(kind='alu', w=1.6, W=6.5, x0=-1.75, col='alu', H=2.22, stick=['hours', 'credit'], sign='red'),
    14: dict(kind='alu', w=2.6, W=5.4, x0=0, col='graph', H=2.5, side=0.36, stick=['hours', 'credit'], sign='wood', mall=1),
    19: dict(kind='alu', w=2.6, W=5.4, x0=0, col='graph', H=2.5, side=0.36, stick=['hours', 'credit'], sign='blue', mall=1),
    20: dict(kind='slide', w=2.6, W=5.4, x0=0, col='alu', H=2.5, stick=['auto', 'credit'], sign='blue', mall=1),
}
# the plain colours: a small palette (colour, roughness, metal)
PAL = dict(  # 16 at most
    alu=('#b9bdc2', .42, .75), white=('#e4e0d6', .5, .1), graph=('#4a4d52', .45, .5), green=('#3d6b52', .5, .2), rubber=('#1b1b1c', .85, 0),
           steel=('#c9cbcc', .28, 1), brass=('#b08a48', .38, 1), dark=('#26282a', .55, .3), chain=('#8d8f90', .4, 1), paper=('#efe9dc', .8, 0),
           sill=('#cfc8ba', .6, 0), sillw=('#a39c8f', .75, 0), led=('#3fae5a', .4, 0), box=('#c9c6bd', .6, .2), brush=('#3a3632', .95, 0), wood=('#7a5a3a', .7, 0))
KEYS = list(PAL)


def hx(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


# ---------------------------------------------------------------- the textures
def fetch(aid, m, res='1k'):
    p = os.path.join(TMP, aid + '_' + m + '.jpg')
    if not os.path.exists(p):
        ua = {'User-Agent': 'game-asset-builder/1.0'}; get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=ua), timeout=60).read()
        open(p, 'wb').write(get(json.loads(get('https://api.polyhaven.com/files/' + aid))[m][res]['jpg']['url']))
    return p


def noise(h, w, cy, cx, seed):
    r = np.random.default_rng(seed).random((cy, cx)).astype(np.float32)
    return np.asarray(Image.fromarray((r * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255


def tex_wood(name, paint, under):
    """old paint over wood, flaking (Poly Haven's 'wood_peeling_paint_weathered', CC0), the paint in another colour"""
    a = np.asarray(Image.open(fetch('wood_peeling_paint_weathered', 'Diffuse')).convert('RGB').resize((512, 512), Image.LANCZOS), np.float32) / 255
    m = np.clip((a[..., 2] - a[..., 0] * 0.62) * 9 + 0.1, 0, 1)[..., None]                         # (1 = paint, 0 = bare wood)
    k = np.clip((noise(512, 512, 7, 5, 3) - 0.30) / 0.35, 0, 1)[..., None]; k = k * k * (3 - 2 * k)
    m = np.clip(m + k * 1.1 + 0.18, 0, 1)                                                          # (most of it still holds; it goes in soft patches)
    L = a.mean(-1, keepdims=True); p = np.array(hx(paint), np.float32) / 255; u = np.array(hx(under), np.float32) / 255
    o = m * p * (0.92 + 1.1 * (L - 0.2)) + (1 - m) * u * (0.55 + 1.3 * L)
    o *= 0.88 + 0.2 * noise(512, 512, 9, 9, 5)[..., None]
    pth = os.path.join(TMP, name + '.jpg'); Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8)).save(pth, quality=88)
    g = np.asarray(Image.open(fetch('wood_peeling_paint_weathered', 'arm')).convert('RGB').resize((512, 512), Image.LANCZOS)); arm = os.path.join(TMP, name + '_arm.jpg')
    g = g.copy(); g[..., 1] = np.clip(g[..., 1].astype(int), 120, 255); g[..., 2] = 0; Image.fromarray(g).save(arm, quality=85)
    nor = os.path.join(TMP, name + '_nor.jpg'); Image.open(fetch('wood_peeling_paint_weathered', 'nor_gl')).convert('RGB').resize((512, 512), Image.LANCZOS).save(nor, quality=88)
    return pth, nor, arm


def tex_curtain():
    out = []
    for m, k in (('Diffuse', 'col'), ('nor_gl', 'nor'), ('arm', 'arm')):
        p = os.path.join(TMP, 'curtain_%s.jpg' % k); im = Image.open(fetch('painted_metal_shutter', m)).convert('RGB').resize((512, 512), Image.LANCZOS)
        if k == 'col':
            a = np.asarray(im, np.float32) / 255; a = a * 1.35 * np.array([1.04, 1.0, 0.93]); a *= (0.8 + 0.35 * noise(512, 512, 6, 14, 9))[..., None]; im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
        im.save(p, quality=86); out.append(p)
    return out


def tex_box():
    """the shutter's box: painted sheet metal seen from the front, with a seam every metre, run-off streaks and rust along
    the lower edge (v 0 at the bottom)"""
    W, H = 1024, 256; b = np.zeros((H, W, 3), np.float32) + np.array([0.76, 0.75, 0.70])
    b *= (0.9 + 0.16 * noise(H, W, 4, 12, 1))[..., None]
    st = noise(H, W, 2, 200, 2); ramp = np.linspace(0, 1, H)[:, None]                    # (rows run down)
    b *= (1 - 0.26 * np.clip((st - 0.58) * 3, 0, 1) * (0.25 + 0.75 * ramp))[..., None]
    ru = np.clip((noise(H, W, 6, 90, 4) - 0.62) * 4, 0, 1) * np.clip((ramp - 0.80) * 5, 0, 1)
    b = b * (1 - ru[..., None]) + ru[..., None] * np.array([0.43, 0.25, 0.14])
    sp = (noise(H, W, 40, 160, 7) > 0.86) * np.clip(noise(H, W, 5, 20, 8) - 0.35, 0, 1) * 1.2
    b = b * (1 - sp[..., None]) + sp[..., None] * np.array([0.45, 0.30, 0.2])
    for k in range(7):
        x = int(k * W / 6.2) + 60
        if x < W - 3: b[:, x:x + 2] *= 0.55; b[:, x + 2:x + 3] *= 1.12
    p = os.path.join(TMP, 'box.jpg'); Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8)).save(p, quality=86); return p


ATL = {}


def atlas():
    """everything printed or stuck on the glass: invented signs, hours, notes, and the dirt; a transparent atlas"""
    A = Image.new('RGBA', (1024, 1024), (255, 255, 255, 0)); d = ImageDraw.Draw(A); F = ImageFont.truetype
    def cell(k, x, y, w, h): ATL[k] = (x / 1024, 1 - (y + h) / 1024, (x + w) / 1024, 1 - y / 1024); return x, y, w, h
    def txt(x, y, s, f, size, col, an='mm'): d.text((x, y), s, font=F(f, size), fill=col, anchor=an)
    def sign(k, x, y, bg, fg, word, font, bord):
        cell(k, x, y, 256, 150); d.rounded_rectangle((x + 1, y + 1, x + 254, y + 148), 12, fill=bg, outline=bord, width=6)
        txt(x + 128, y + 76, word, font, 84, fg)
        for hx_ in (24, 232): d.ellipse((x + hx_ - 5, y + 10, x + hx_ + 5, y + 20), fill=(40, 40, 40, 255))
    sign('open_red', 0, 0, '#c4242b', '#fff8ec', 'פתוח', FS, '#f5efe2'); sign('shut_red', 256, 0, '#f2ecdf', '#b01f26', 'סגור', FS, '#b01f26')
    sign('open_blue', 512, 0, '#1f5f8c', '#fdfaf0', 'פתוח', FD, '#e9e4d6'); sign('shut_blue', 768, 0, '#ece7da', '#28404f', 'סגור', FD, '#28404f')
    for k, x, w in (('open_wood', 0, 'פתוח'), ('shut_wood', 256, 'סגור')):
        cell(k, x, 152, 256, 150)
        n = noise(150, 256, 60, 4, 11 + x); g = np.zeros((150, 256, 3), np.float32) + np.array([0.52, 0.36, 0.22]); g *= (0.72 + 0.5 * n)[..., None]
        A.paste(Image.fromarray((np.clip(g, 0, 1) * 255).astype(np.uint8)), (x, 152)); d.rectangle((x + 8, 160, x + 247, 293), outline='#efe3c8', width=3)
        txt(x + 128, 222, w, FH, 118, '#f6ecd4')
    x, y, w, h = cell('hours', 512, 152, 200, 260); d.rectangle((x, y, x + w, y + h), fill=(250, 250, 246, 235))
    d.rectangle((x, y, x + w, y + 46), fill='#22404f'); txt(x + 100, y + 23, 'שעות פתיחה', FS, 27, '#ffffff')
    for i, (a, b) in enumerate((("א׳-ה׳", '8:00 - 20:00'), ('ו׳', '8:00 - 15:00'), ('מוצ״ש', '20:00 - 23:30'))):
        txt(x + 186, y + 84 + i * 48, a, FS, 24, '#22333c', 'rm'); txt(x + 12, y + 84 + i * 48, b, FS, 22, '#22333c', 'lm')
    txt(x + 100, y + 232, 'נתראה!', FH, 40, '#b01f26')
    x, y, w, h = cell('hours2', 716, 152, 180, 240); d.rectangle((x, y, x + w, y + h), fill='#e8d9b8'); txt(x + 90, y + 30, 'שעות פתיחה', FH, 44, '#3a2a1c')
    for i, s in enumerate(('א׳-ה׳  7:00-19:00', 'שישי  6:30-15:00', 'שבת  סגור')): txt(x + 90, y + 84 + i * 48, s, FH, 34, '#3a2a1c')
    d.line((x + 20, y + 54, x + 160, y + 54), fill='#8a6b48', width=2); d.rectangle((x + 60, y - 0, x + 120, y + 10), fill=(230, 224, 200, 170))
    x, y, w, h = cell('credit', 0, 308, 200, 130); d.rounded_rectangle((x, y, x + w, y + h), 10, fill='#fbfbf8')          # (no real card marks: three plain cards)
    for i, c in enumerate(('#d9a441', '#3b74b8', '#4b9a68')): d.rounded_rectangle((x + 14 + i * 60, y + 16, x + 66 + i * 60, y + 50), 5, fill=c); d.rectangle((x + 14 + i * 60, y + 24, x + 66 + i * 60, y + 30), fill='#2b2b2b')
    txt(x + 100, y + 84, 'מקבלים אשראי', FS, 25, '#222'); txt(x + 100, y + 112, 'גם בלי מגע', FS, 17, '#666')
    x, y, w, h = cell('delivery', 204, 308, 230, 150); d.rounded_rectangle((x, y, x + w, y + h), 16, fill='#f0b429'); txt(x + 115, y + 42, 'משלוחים', FS, 46, '#1c1c1c'); txt(x + 115, y + 86, 'עד הבית, כל היום', FS, 23, '#1c1c1c')
    d.ellipse((x + 60, y + 108, x + 84, y + 132), outline='#1c1c1c', width=4); d.ellipse((x + 130, y + 108, x + 154, y + 132), outline='#1c1c1c', width=4); d.line((x + 72, y + 120, x + 100, y + 120, x + 126, y + 104, x + 142, y + 120), fill='#1c1c1c', width=5)
    x, y, w, h = cell('camera', 0, 462, 120, 120); d.polygon([(x + 60, y + 2), (x + 118, y + 112), (x + 2, y + 112)], fill='#f2c22e', outline='#1a1a1a'); d.rectangle((x + 40, y + 62, x + 74, y + 82), fill='#1a1a1a'); d.polygon([(x + 74, y + 70), (x + 88, y + 62), (x + 88, y + 82)], fill='#1a1a1a'); txt(x + 60, y + 100, 'מצולם', FS, 17, '#1a1a1a')
    x, y, w, h = cell('wanted', 438, 418, 160, 220); d.rectangle((x, y, x + w, y + h), fill='#f7f6f1'); txt(x + 80, y + 40, 'דרוש/ה', FS, 38, '#111'); txt(x + 80, y + 82, 'עובד/ת', FS, 38, '#111'); txt(x + 80, y + 126, 'לסופי שבוע', FS, 23, '#111'); txt(x + 80, y + 160, 'לפנות בפנים', FS, 21, '#b01f26')
    for q in ((x + 62, y - 0), (x + 62, y + h - 14)): d.rectangle((q[0], q[1], q[0] + 38, q[1] + 13), fill=(210, 200, 160, 190))
    x, y, w, h = cell('auto', 124, 462, 220, 90); d.rounded_rectangle((x, y, x + w, y + h), 8, fill='#23689b'); txt(x + 110, y + 30, 'דלת אוטומטית', FS, 28, '#fff')
    d.polygon([(x + 20, y + 64), (x + 44, y + 52), (x + 44, y + 76)], fill='#fff'); d.polygon([(x + 200, y + 64), (x + 176, y + 52), (x + 176, y + 76)], fill='#fff'); d.rectangle((x + 44, y + 60, x + 90, y + 68), fill='#fff'); d.rectangle((x + 130, y + 60, x + 176, y + 68), fill='#fff')
    for k, x0, s in (('push', 124, 'דחוף'), ('pull', 232, 'משוך')):
        x, y, w, h = cell(k, x0, 558, 104, 46); d.rounded_rectangle((x, y, x + w, y + h), 6, fill='#e6e6e2', outline='#666', width=2); txt(x + 52, y + 22, s, FS, 28, '#222')
    x, y, w, h = cell('tape', 602, 418, 110, 150)                                   # (what an old notice left: four bits of tape and glue)
    for q in ((4, 4), (80, 6), (6, 130), (78, 128)): d.polygon([(x + q[0], y + q[1]), (x + q[0] + 26, y + q[1] + 3), (x + q[0] + 24, y + q[1] + 15), (x + q[0] + 1, y + q[1] + 12)], fill=(225, 215, 180, 150))
    x, y, w, h = cell('flyer', 716, 418, 150, 210); d.rectangle((x, y, x + w, y + h), fill='#e65f3c'); d.ellipse((x + 20, y + 60, x + 130, y + 170), fill='#f6d35b'); txt(x + 75, y + 34, 'הופעה חיה', FS, 27, '#fff'); txt(x + 75, y + 112, 'ג׳אז', FD, 50, '#5a2130'); txt(x + 75, y + 190, 'חמישי, 21:00', FS, 20, '#fff')
    x, y, w, h = cell('flyer2', 870, 418, 150, 210); d.rectangle((x, y, x + w, y + h), fill='#3e7f78'); txt(x + 75, y + 40, 'שיעורי', FS, 30, '#f4efe0'); txt(x + 75, y + 84, 'גיטרה', FD, 50, '#f4d97a'); txt(x + 75, y + 130, 'למתחילים', FS, 24, '#f4efe0'); 
    for i in range(6): d.rectangle((x + 4 + i * 24, y + 168, x + 25 + i * 24, y + 208), fill='#f4efe0')
    cell('band', 0, 612, 430, 40)                                                      # (the dots that keep people from walking into the glass)
    for i in range(22):
        for j in range(2): d.ellipse((4 + i * 19.5, 616 + j * 18, 16 + i * 19.5, 628 + j * 18), fill=(244, 246, 246, 200))
    # the dirt on a pane: dust low down, wiped arcs, finger marks by the handle
    x, y, w, h = cell('dirt', 0, 664, 512, 360); r = np.linspace(0, 1, h)[:, None]
    al = 0.30 * np.clip((r - 0.72) / 0.28, 0, 1) ** 1.6 * (0.5 + noise(h, w, 8, 18, 21)) + 0.10 * np.clip(noise(h, w, 6, 9, 22) - 0.5, 0, 1) * 2 + 0.10 * np.clip(noise(h, w, 3, 90, 25) - 0.62, 0, 1) * 2
    ed = np.minimum(np.linspace(0, 1, w)[None], np.linspace(1, 0, w)[None]); al += 0.12 * np.clip(1 - ed * 26, 0, 1)
    rg = np.random.default_rng(5); yy, xx = np.mgrid[0:h, 0:w]
    for _ in range(26):
        cx, cy = rg.normal(430, 26), rg.normal(170, 45); al += 0.10 * np.exp(-(((xx - cx) / 5) ** 2 + ((yy - cy) / 8) ** 2))
    g = np.zeros((h, w, 4), np.uint8); g[..., :3] = (196, 188, 172); g[..., 3] = np.clip(al, 0, 0.6) * 255; A.paste(Image.fromarray(g, 'RGBA'), (x, y))
    # (paper fades: a breath of noise over everything printed)
    a = np.asarray(A, np.float32).copy(); a[:640, :, :3] *= (0.9 + 0.12 * noise(640, 1024, 30, 40, 31))[..., None]
    # under the clear parts the colour is kept, so the edges don't go white
    A = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'); p = os.path.join(TMP, 'decals.png'); A.quantize(200, method=Image.Quantize.FASTOCTREE).convert('RGBA').save(p, optimize=True); return p


def tex_pal():
    n = 16; c = Image.new('RGB', (n * 8, 8)); a = Image.new('RGB', (n * 8, 8))
    for i, k in enumerate(KEYS): c.paste(hx(PAL[k][0]), (i * 8, 0, i * 8 + 8, 8)); a.paste((255, int(PAL[k][1] * 255), int(PAL[k][2] * 255)), (i * 8, 0, i * 8 + 8, 8))
    pc, pa = os.path.join(TMP, 'pal.png'), os.path.join(TMP, 'pal_arm.png'); c.save(pc); a.save(pa); return pc, None, pa


# ---------------------------------------------------------------- the parts
class P:
    """a part: a mesh per material; M a transform for what is added; flip: mirrored in x (the right leaf)"""
    def __init__(self, flip=False): self.b = {}; self.flip = flip

    def bm(self, mat):
        if mat not in self.b: b = bmesh.new(); self.b[mat] = (b, b.loops.layers.uv.new('UVMap'))
        return self.b[mat]

    def add(self, mat, b, uvf, smooth=False):
        """b: a small bmesh, moved in; uvf(face, co) -> uv"""
        B, lay = self.bm(mat); vm = {}
        for v in b.verts: vm[v] = B.verts.new((-v.co.x if self.flip else v.co.x, v.co.y, v.co.z))
        for f in b.faces:
            vs = [vm[v] for v in f.verts]; uv = [uvf(f, v.co) for v in f.verts]
            if self.flip: vs.reverse(); uv.reverse()
            g = B.faces.new(vs); g.smooth = smooth and f.smooth
            for l, t in zip(g.loops, uv): l[lay].uv = t
        b.free()

    def _uv(self, mat, c, grain):
        if mat == 'pal': u = ((KEYS.index(c) + 0.5) / 16, 0.5); return lambda f, p: u
        def tri(f, p, s=0.9):                                                    # (wood: the texture's grain runs along its u)
            n = f.normal; a = (p.x, p.y) if abs(n.z) > 0.7 else (p.z, p.y) if abs(n.x) > 0.7 else (p.x, p.z)
            a = (a[0] + 0.39 * self.flip, a[1] + 0.27 * self.flip)                       # (the two leaves are not mirror images)
            if abs(n.y) > 0.7: return (a[0] / s, a[1] / s) if grain == 'x' else (a[1] / s, a[0] / s)
            return (a[0] / s + 0.13, a[1] / s) if grain == 'x' else (a[1] / s, a[0] / s + 0.37)
        return tri

    def box(self, x0, x1, y0, y1, z0, z1, c, r=0.003, mat='pal', grain='y', M=None):
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1.0)
        b.transform(Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
        if r: bmesh.ops.bevel(b, geom=list(b.edges), offset=min(r, 0.45 * min(x1 - x0, y1 - y0, z1 - z0)), segments=1, affect='EDGES', profile=0.5)
        if M: b.transform(M)
        b.normal_update(); self.add(mat, b, self._uv(mat, c, grain))

    def cyl(self, p, q, r, c, n=10, r2=None):
        p, q = Vector(p), Vector(q); d = q - p; b = bmesh.new(); bmesh.ops.create_cone(b, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
        b.transform(Matrix.Translation((p + q) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); b.normal_update()
        for f in b.faces: f.smooth = len(f.verts) == 4
        self.add('pal', b, self._uv('pal', c, 'y'), True)

    def quad(self, mat, x0, x1, y0, y1, z, uv, back=False):
        B, lay = self.bm(mat); s = -1 if self.flip else 1; q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; t = [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])]
        if self.flip: q = [(-x1, y0), (-x0, y0), (-x0, y1), (-x1, y1)]                   # (what is printed is never mirrored)
        if back: q = [q[1], q[0], q[3], q[2]]
        f = B.faces.new([B.verts.new((a, b, z)) for a, b in q])
        for l, u in zip(f.loops, t): l[lay].uv = u

    def done(self, name, mats, extras=None):
        out = []
        for m, (b, _) in self.b.items():
            me = bpy.data.meshes.new(name + '_' + m); b.to_mesh(me); b.free(); me.materials.append(mats[m])
            o = bpy.data.objects.new(name + '_' + m, me); bpy.context.scene.collection.objects.link(o); out.append(o)
        e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
        for o in out: o.parent = e
        for k, v in (extras or {}).items(): e[k] = v
        return e


def materials():
    def tx(nt, p, colour):
        im = bpy.data.images.load(p); im.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'; n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; return n
    def mk(name, col, nor, arm, alpha=False, double=False, nstr=1.0):
        m = bpy.data.materials.new('D_' + name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        c = tx(nt, col, True); nt.links.new(c.outputs[0], b.inputs['Base Color'])
        if alpha: nt.links.new(c.outputs[1], b.inputs['Alpha']); m.surface_render_method = 'BLENDED'
        if nor: n = tx(nt, nor, False); k = nt.nodes.new('ShaderNodeNormalMap'); k.inputs[0].default_value = nstr; nt.links.new(n.outputs[0], k.inputs[1]); nt.links.new(k.outputs[0], b.inputs['Normal'])
        if arm: a = tx(nt, arm, False); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(a.outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic'])
        else: b.inputs['Roughness'].default_value = 0.62
        m.use_backface_culling = not double; return m
    M = dict(pal=mk('pal', *tex_pal()), woodA=mk('woodA', *tex_wood('woodA', '#86a99a', '#a98058')), woodB=mk('woodB', *tex_wood('woodB', '#a9c4cf', '#a98058')),
             box=mk('box', tex_box(), None, None), curtain=mk('curtain', *tex_curtain(), double=True), decal=mk('decal', atlas(), None, None, alpha=True, double=True))
    g = bpy.data.materials.new('D_Glass'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.70, 0.78, 0.78, 1)
    b.inputs['Roughness'].default_value = 0.04; b.inputs['Alpha'].default_value = 0.14; g.surface_render_method = 'BLENDED'; g.use_backface_culling = False; M['glass'] = g
    return M


T = 0.045                       # (a leaf's thickness; z 0 its face to the room, T its face to the street)
Y0 = 0.036


def sticker(p, k, xc, yc, h, z):
    u = ATL[k]; w = h * (u[2] - u[0]) / (u[3] - u[1]); p.quad('decal', xc - w / 2, xc + w / 2, yc - h / 2, yc + h / 2, z, u)


def handle(p, x, y0, y1, c):
    """a D handle on both faces: a tube on two stand-offs"""
    for s, z in ((1, T), (-1, 0)):
        zz = z + s * 0.055; p.cyl((x, y0, zz), (x, y1, zz), 0.016, c, 12)
        for y in (y0 + 0.05, y1 - 0.05): p.cyl((x, y, z), (x, y, zz), 0.009, c, 8); p.cyl((x, y, z), (x, y, z + s * 0.006), 0.02, c, 12)


def leaf_alu(p, lw, H, c, right):
    a, b, t = 0.062, 0.115, 0.07
    p.box(0, a, Y0, H, 0, T, c); p.box(lw - a, lw, Y0, H, 0, T, c)
    p.box(a, lw - a, Y0, Y0 + b, 0.002, T - 0.002, c); p.box(a, lw - a, H - t, H, 0.002, T - 0.002, c)
    x0, x1, y0, y1 = a, lw - a, Y0 + b, H - t
    for q in ((x0, x0 + 0.008, y0, y1), (x1 - 0.008, x1, y0, y1), (x0, x1, y0, y0 + 0.008), (x0, x1, y1 - 0.008, y1)): p.box(*q, 0.010, T - 0.010, 'rubber', 0)       # (the gasket)
    p.quad('glass', x0, x1, y0, y1, T / 2, (0, 0, 1, 1)); p.quad('decal', x0, x1, y0, y1, T / 2 + 0.0015, ATL['dirt'])
    handle(p, lw - 0.031, 0.80, 1.55, 'dark' if c in ('alu', 'white') else 'steel')
    p.box(lw - 0.002, lw + 0.0035, Y0, H, 0.012, T - 0.012, 'rubber', 0)
    p.box(lw - 0.052, lw - 0.012, 0.66, 0.76, T, T + 0.006, 'steel', 0.002); p.cyl((lw - 0.031, 0.72, T), (lw - 0.031, 0.72, T + 0.014), 0.011, 'brass', 12)               # (the lock)
    p.box(lw - 0.052, lw - 0.012, 0.66, 0.76, -0.006, 0, 'steel', 0.002)
    p.box(0.004, lw - 0.004, Y0 - 0.016, Y0 + 0.004, 0.012, 0.030, 'brush', 0)                                                                                            # (the brush under it)
    for y in (0.24, H / 2 + 0.1, H - 0.22): p.cyl((-0.002, y - 0.05, -0.003), (-0.002, y + 0.05, -0.003), 0.009, 'steel', 8)                                             # (the hinges, on the pivot)
    p.box(0.08, 0.33, H - 0.066, H - 0.008, -0.045, 0, 'alu', 0.006); p.box(0.10, 0.12, H - 0.012, H + 0.006, -0.03, -0.01, 'steel', 0)                                   # (the closer)
    k = 'pull' if right else 'push'; sticker(p, k, lw - a - 0.075, 1.56, 0.045, T / 2 + 0.003)


def leaf_wood(p, lw, H, m, right):
    a = 0.098; W = dict(mat=m)
    p.box(0, a, Y0, H, 0, T, None, 0.004, **W); p.box(lw - a, lw, Y0, H, 0, T, None, 0.004, **W)
    for y0, y1 in ((Y0, Y0 + 0.19), (0.80, 0.93), (H - 0.105, H)): p.box(a, lw - a, y0, y1, 0.002, T - 0.002, None, 0.003, grain='x', **W)
    p.box(a, lw - a, Y0 + 0.19, 0.80, 0.014, T - 0.014, None, 0, **W); p.box(a + 0.045, lw - a - 0.045, Y0 + 0.235, 0.755, 0.006, T - 0.006, None, 0.007, **W)            # (the raised panel)
    x0, x1, y0, y1 = a, lw - a, 0.93, H - 0.105; xm = (x0 + x1) / 2
    p.box(xm - 0.012, xm + 0.012, y0, y1, 0.008, T - 0.008, None, 0.004, **W)
    for k in (1, 2): y = y0 + (y1 - y0) * k / 3; p.box(x0, x1, y - 0.012, y + 0.012, 0.009, T - 0.009, None, 0.004, grain='x', **W)
    p.quad('glass', x0, x1, y0, y1, T / 2, (0, 0, 1, 1)); p.quad('decal', x0, x1, y0, y1, T / 2 + 0.0015, ATL['dirt'])
    p.box(a - 0.02, lw - a + 0.02, Y0 + 0.012, Y0 + 0.15, T - 0.001, T + 0.002, 'brass', 0)                                                                               # (a brass kick plate)
    x = lw - 0.049
    if right: p.box(lw - 0.022, lw + 0.024, Y0 + 0.01, H - 0.01, T - 0.002, T + 0.012, None, 0.005, **W)                                                                       # (the strip over the join)
    if right:
        for s, z in ((1, T), (-1, 0)):                                                                                                                                 # (a lever on a long plate, a keyhole)
            p.box(x - 0.021, x + 0.021, 0.90, 1.12, min(z, z + s * 0.004), max(z, z + s * 0.004), 'brass', 0.002); p.cyl((x, 1.06, z), (x, 1.06, z + s * 0.05), 0.009, 'brass', 8); p.cyl((x + 0.006, 1.06, z + s * 0.048), (x - 0.105, 1.055, z + s * 0.048), 0.0085, 'brass', 8, 0.007)
            p.cyl((x, 0.95, z + s * 0.003), (x, 0.95, z + s * 0.0055), 0.006, 'rubber', 8)
    else: p.box(x - 0.012, x + 0.012, H - 0.32, H - 0.10, -0.008, 0, 'brass', 0.002); p.box(x - 0.012, x + 0.012, Y0 + 0.02, Y0 + 0.2, -0.008, 0, 'brass', 0.002)         # (the bolts of the other leaf)
    for y in (0.26, 1.1, H - 0.24): p.cyl((-0.002, y - 0.045, -0.004), (-0.002, y + 0.045, -0.004), 0.008, 'brass', 8)


def leaf_slide(p, lw, H, right):
    c = 'alu'; a = 0.035
    p.box(0, a, Y0, H, 0, T, c); p.box(lw - a, lw, Y0, H, 0, T, c); p.box(a, lw - a, Y0, Y0 + 0.09, 0.002, T - 0.002, c); p.box(a, lw - a, H - 0.05, H, 0.002, T - 0.002, c)
    p.quad('glass', a, lw - a, Y0 + 0.09, H - 0.05, T / 2, (0, 0, 1, 1)); p.quad('decal', a, lw - a, Y0 + 0.09, H - 0.05, T / 2 + 0.0015, ATL['dirt'])
    p.quad('decal', a, lw - a, 1.42, 1.42 + 0.075, T / 2 + 0.003, ATL['band'])
    p.box(lw - 0.006, lw + 0.004, Y0, H, 0.008, T - 0.008, 'rubber', 0)


def shutter(p, W, x0, yb, mall):
    """(as _shutter; in the mall clean, in the shop fronts' dark grey)"""
    if not mall: return _shutter(p, W, x0, yb, mall)
    q = P(); z = _shutter(q, W, x0, yb, mall)
    for m, (b, lay) in q.b.items():
        vm = {v: None for v in b.verts}; B, l2 = p.bm('pal')
        for v in vm: vm[v] = B.verts.new(v.co)
        for f in b.faces:
            g = B.faces.new([vm[v] for v in f.verts])
            for l, k in zip(g.loops, f.loops): l[l2].uv = ((KEYS.index('graph') + 0.5) / 16, 0.5) if m == 'box' else k[lay].uv
        b.free()
    return z


def _shutter(p, W, x0, yb, mall):
    """the box over the whole front, the guide rails down its sides, the last slats and the bottom bar showing below it"""
    a, b = x0 - W / 2, x0 + W / 2; z0, z1 = (-0.10, 0.17) if not mall else (0.05, 0.27); h = 0.33
    B, lay = p.bm('box'); R = 0.05                                  # the box's section: rounded at the front's top and bottom
    sec = [(z0, 0), (z1 - R, 0), (z1 - 0.015, 0.015), (z1, R), (z1, h - R), (z1 - 0.015, h - 0.015), (z1 - R, h), (z0, h)]; L = [0]
    for i in range(1, len(sec)): L.append(L[-1] + math.hypot(sec[i][0] - sec[i - 1][0], sec[i][1] - sec[i - 1][1]))
    vb = [0.02, 0.02, 0.05, 0.14, 0.86, 0.95, 0.98, 0.98]; n = max(1, round(W))
    for i in range(n):
        xa, xb = a + W * i / n, a + W * (i + 1) / n
        for j in range(len(sec) - 1):
            vs = [B.verts.new((xa, yb + sec[j][1], sec[j][0])), B.verts.new((xb, yb + sec[j][1], sec[j][0])), B.verts.new((xb, yb + sec[j + 1][1], sec[j + 1][0])), B.verts.new((xa, yb + sec[j + 1][1], sec[j + 1][0]))]
            f = B.faces.new(vs)
            for l, t in zip(f.loops, ((i / n, vb[j]), ((i + 1) / n, vb[j]), ((i + 1) / n, vb[j + 1]), (i / n, vb[j + 1]))): l[lay].uv = (t[0] * W / 6.6 + 0.01 * (W < 4), t[1])
    for x, s in ((a, -1), (b, 1)):                                   # (end plates, a touch bigger, with their bolts)
        p.box(min(x, x + s * 0.012), max(x, x + s * 0.012), yb - 0.008, yb + h + 0.008, z0, z1 + 0.008, 'box', 0.002)
        for q in ((0.05, 0.05), (h - 0.05, 0.05), (h / 2, 0.16)): p.cyl((x + s * 0.01, yb + q[0], z0 + q[1]), (x + s * 0.02, yb + q[0], z0 + q[1]), 0.011, 'steel', 6)
        zc = (z0 + z1) / 2 + 0.03
        p.box(x - s * 0.0 - (0.055 if s > 0 else 0), x + (0.055 if s < 0 else 0), 0.02, yb, zc - 0.026, zc - 0.012, 'box', 0.002); p.box(x - (0.055 if s > 0 else 0), x + (0.055 if s < 0 else 0), 0.02, yb, zc + 0.012, zc + 0.026, 'box', 0.002)
        p.box(x - (0.012 if s > 0 else 0), x + (0.012 if s < 0 else 0), 0.02, yb, zc - 0.012, zc + 0.012, 'box', 0)
    zc = (z0 + z1) / 2 + 0.03; w0, w1 = a + 0.05, b - 0.05
    for k in range(1): p.box(w0, w1, yb - 0.005 - 0.075 * (k + 1), yb - 0.005, zc - 0.005, zc + 0.006, 'box', 0.004)
    p.box(w0, w1, yb - 0.125, yb - 0.078, zc - 0.012, zc + 0.012, 'alu', 0.004); p.box(w0, w1, yb - 0.136, yb - 0.124, zc - 0.006, zc + 0.006, 'rubber', 0)
    for x in (x0 - W * 0.22, x0 + W * 0.22): p.box(x - 0.05, x + 0.05, yb - 0.118, yb - 0.088, zc + 0.012, zc + 0.024, 'steel', 0.004)   # (the finger grips)
    return zc


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True); M = materials(); st = []
    for n, S in SHOPS.items():
        w, W, H, mall = S['w'], S['W'], S['H'], S.get('mall'); k = S['kind']; col = S['col']
        fix = P(); hw = w / 2; zi = -0.04                            # (the frame's posts: 5 cm wide, 8 deep, about the glass line)
        yb = 2.29 if not mall else 2.68
        zc = shutter(fix, W, S['x0'], yb, mall); ex = dict(kind=k, w=w, H=H, cy=yb, cz=round(zc, 4), W=W)
        cur = P(); B, lay = cur.bm('curtain'); a, b = S['x0'] - W / 2 + 0.05, S['x0'] + W / 2 - 0.05
        f = B.faces.new([B.verts.new(q) for q in ((a, -1, 0), (b, -1, 0), (b, 0, 0), (a, 0, 0))])
        for l, t in zip(f.loops, ((0, 0), (b - a, 0), (b - a, 1), (0, 1))): l[lay].uv = t
        cur.box(a, b, -1.0, -0.98, -0.008, 0.008, 'alu', 0)
        cur.done('D%d_curtain' % n, M)
        # the threshold: a stone step worn in the middle, with an aluminium edge
        if k != 'slide':
            fix.box(-hw - 0.06, hw + 0.06, -0.01, 0.033, -0.09, 0.17, 'sill', 0.010); fix.box(-hw * 0.55, hw * 0.55, 0.0, 0.0338, -0.03, 0.15, 'sillw', 0.0)
            fix.box(-hw + 0.02, hw - 0.02, 0.03, 0.037, -0.035, 0.012, 'steel' if k != 'wood' else 'brass', 0.002)
        else:
            fix.box(-w, w, 0.022, 0.030, -0.115, -0.045, 'alu', 0.001); fix.box(-w, w, 0.029, 0.031, -0.086, -0.074, 'dark', 0)
            fix.box(-w + 0.1, w - 0.1, H - 0.02, H + 0.17, -0.20, -0.045, 'alu', 0.006)                               # (the operator)
            fix.box(-0.10, 0.10, H + 0.02, H + 0.075, 0.045, 0.085, 'rubber', 0.012); fix.cyl((0.06, H + 0.03, 0.08), (0.06, H + 0.03, 0.088), 0.005, 'led', 8)   # (the eye that sees one come)
            fix.box(-0.09, 0.09, H - 0.045, H - 0.02, -0.17, -0.12, 'rubber', 0.008)
        if k == 'alu' or k == 'wood':
            sd = S.get('side', 0); g = 0.03; px = hw - 0.025 - 0.006 - sd; lw = px - 0.004
            for s in (-1, 1):
                if not sd: break
                x0_, x1_ = sorted((s * (hw - 0.025), s * px))                                                          # (the fixed panes)
                fix.quad('glass', x0_, x1_, 0.05, H, 0, (0, 0, 1, 1)); fix.box(x0_, x1_, Y0, 0.12, -0.03, 0.03, col); fix.box(x0_, x1_, H - 0.05, H, -0.03, 0.03, col)
                fix.box(s * px - (0.045 if s < 0 else -0.0), s * px + (0.0 if s < 0 else 0.045), Y0, H, -0.04, 0.04, col)
            if sd: fix.box(-hw + 0.02, hw - 0.02, H + 0.004, H + 0.05, -0.04, 0.04, col)
            Lf, Rt = P(), P(True)
            for p, r in ((Lf, False), (Rt, True)): (leaf_alu(p, lw, H, col, r) if k == 'alu' else leaf_wood(p, lw, H, col, r))
            zg = T / 2 + 0.003
            sticks = list(S['stick']); xc = lw / 2 - 0.0
            if k == 'alu':
                sticker(Lf, sticks[0], xc - 0.02, 1.48, 0.30, zg)
                if len(sticks) > 1: sticker(Lf, sticks[1], xc - 0.03, 1.16, 0.13, zg)
                if len(sticks) > 2: sticker(Rt, sticks[2], xc - 0.06, 1.00, 0.12, zg)
                sticker(Lf, 'tape', xc + 0.05, 0.62, 0.2, zg); sticker(Rt, 'flyer' if n != 103 else 'flyer2', xc - 0.03, 0.62, 0.24, zg)
            else:
                q = (lw - 0.196) / 4
                sticker(Lf, sticks[0], xc - q, 1.72, 0.25, zg); sticker(Lf, sticks[1], xc + q, 1.10, 0.10, zg); sticker(Rt, 'flyer2', xc - q, 1.12, 0.21, zg); sticker(Rt, 'tape', xc + q, 1.95, 0.14, zg)
            ex.update(px=round(px, 4), pz=zi, lw=round(lw, 4)); hook = (-(lw / 2 if k == 'alu' else lw / 2), 1.72 if k == 'alu' else 1.86, T / 2 - 0.014)
            Lf.done('D%d_L' % n, M); Rt.done('D%d_R' % n, M)
        elif k == 'slide':
            lw = hw + 0.012; Lf, Rt = P(), P(True)
            for p, r in ((Lf, False), (Rt, True)): leaf_slide(p, lw, H, r)
            sticker(Lf, 'auto', lw * 0.62, 1.60, 0.11, T / 2 + 0.004); sticker(Rt, 'auto', lw * 0.62, 1.60, 0.11, T / 2 + 0.004); sticker(Rt, 'credit', lw * 0.2, 1.62, 0.12, T / 2 + 0.004)
            ex.update(px=round(hw + 0.012, 4), pz=-0.105, lw=round(lw, 4), go=round(hw - 0.05, 4)); hook = (-lw * 0.5, 1.95, T / 2 - 0.014)
            Lf.done('D%d_L' % n, M); Rt.done('D%d_R' % n, M)
        if S['sign']:                                            # the sign on its chain: one side "open", the other "closed"
            o = P(); hw_, h_ = 0.135, 0.158; top = -0.10
            o.box(-hw_, hw_, top - h_, top, -0.003, 0.003, 'paper' if S['sign'] != 'wood' else 'wood', 0.0015)
            o.quad('decal', -hw_, hw_, top - h_, top, 0.0042, ATL['open_' + S['sign']]); o.quad('decal', -hw_, hw_, top - h_, top, -0.0042, ATL['shut_' + S['sign']], back=True)
            for s in (-1, 1): o.cyl((0, 0, 0), (s * (hw_ - 0.014), top - 0.004, 0), 0.0016, 'chain', 5)
            o.cyl((0, 0, 0), (0, 0, 0.012), 0.012, 'chain', 10); o.done('D%d_open' % n, M); ex.update(hx=round(hook[0], 4), hy=hook[1], hz=round(hook[2], 4))
        fix.done('D%d_fix' % n, M, ex)
    bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_yup=False, export_extras=True, export_image_format='AUTO', export_animations=False, export_lights=False, export_cameras=False, export_draco_mesh_compression_enable=False)
    print('doors.glb %.2f MB' % (os.path.getsize(OUT) / 1e6), sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), 'faces')


build()

"""The printed goods of the four newer street shops (107 barber, 108 grocery, 109 ice cream, 110 second-hand books): one 2048 px
picture a shop, with a place for every spine, label, cover and flavour. Every title, name and design here is made up."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import goods
from goods import rgb, mix, grad, photo, lines, text

N = 2048


class Sheet:
    """a 2048 px picture filled in rows; cell(key, image) puts a picture in it; uv(key) = (u0, v0, u1, v1), v up"""
    def __init__(self):
        self.im = Image.new('RGB', (N, N), (120, 110, 100)); self.at = {}; self.x = self.y = self.h = 0

    def cell(self, key, im):
        w, h = im.size
        if self.x + w > N: self.x = 0; self.y += self.h + 2; self.h = 0
        if self.y + h > N: raise RuntimeError('sheet full at ' + key)
        self.im.paste(im, (self.x, self.y)); e = 1.0
        self.at[key] = ((self.x + e) / N, 1 - (self.y + h - e) / N, (self.x + w - e) / N, 1 - (self.y + e) / N)
        self.x += w + 2; self.h = max(self.h, h)

    def row(self):
        self.x = 0; self.y += self.h + 2; self.h = 0

    def save(self, tmp, key, GEN, rough=0.55):
        p = [os.path.join(tmp, '%s_%s.jpg' % (key, m)) for m in ('col', 'nor', 'arm')]
        self.im.save(p[0], quality=88); Image.new('RGB', (16, 16), (128, 128, 255)).save(p[1], quality=95)
        Image.new('RGB', (16, 16), (255, int(255 * rough), 0)).save(p[2], quality=95); GEN[key] = tuple(p)


def worn(im, rg, k=0.10, edge=0.35):
    """handled: uneven tone, pale rubbed edges, a few scuffs"""
    w, h = im.size; a = np.asarray(im, np.float32) / 255
    n = np.asarray(Image.fromarray((rg.random((max(2, h // 24), max(2, w // 24))) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32)[..., None] / 255
    f = np.asarray(Image.fromarray((rg.random((h, w)) * 255).astype(np.uint8)), np.float32)[..., None] / 255
    a = a * (1 - k + 2 * k * n) + (f - 0.5) * 0.03
    y, x = np.mgrid[0:h, 0:w]; d = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); e = np.clip(1 - d / 3.0, 0, 1)[..., None] * edge * n
    return Image.fromarray((np.clip(a * (1 - e) + 0.82 * e, 0, 1) * 255).astype(np.uint8))


TITLES = ['הלילה האחרון בנמל', 'גשם על הגג', 'מפת הרחובות הישנה', 'אבא של כולם', 'שלוש דודות וכלב', 'הקיץ של נורית', 'מכתבים מהצפון', 'הבית בקצה השדרה', 'סודות המטבח', 'דרך העפר', 'אנשי הטיילת', 'כוכב מעל היער',
          'הילד עם העפיפון', 'תפוזים בחורף', 'שירי בוקר', 'המרגלת מקומה שלוש', 'ארץ של רוח', 'ימים של אבק', 'קפה עם זרים', 'הרכבת של חצות', 'על גדות הנחל', 'צל התאנה', 'החנות של סבא', 'מסע אל הים', 'הכלב שידע לשיר',
          'רחוב ללא מוצא', 'ספר הבישול הגדול', 'אטלס העולם', 'מילון שימושי', 'תולדות העיר', 'פרחי הארץ', 'שחמט למתחילים', 'גינה במרפסת', 'צילום בשחור לבן', 'מסתרי החלל', 'הציפור הכחולה', 'אהבה בקומת קרקע', 'חידת המגדלור',
          'סיפורי ערב', 'האיש שאסף שעונים', 'חול בנעליים', 'בין שתי ערים', 'השכנה מלמעלה', 'נגינה לפסנתר', 'מתחת לעץ השקמה', 'שנת הלימון', 'הקוסם מהשוק', 'יומן של ספן', 'עד סוף הקיץ', 'כל הדרכים מובילות', 'חלון אל החצר', 'המנגינה שנשכחה']
WHO = ['ר. אלמוג', 'נ. שחף', 'ד. ברוש', 'מ. גלעדי', 'א. כרמון', 'ש. נחל', 'ת. אורן', 'י. סלע', 'ע. ארבל', 'ח. לוטם', 'ג. ערבה', 'ל. דקל']
BC = ['#7a1f23', '#1f3a5a', '#26493a', '#c9b48a', '#8a5a2a', '#2a2a2e', '#b8452a', '#e3d7bb', '#5a3a5a', '#3f6a78', '#c79a2e', '#6b7a4a', '#a8b0ae', '#d9c9a4', '#4a2a1c', '#a33a4a', '#35506b', '#f0ead8']


def spine(i, rg, w, h):
    c = rgb(BC[int(rg.integers(0, len(BC)))]); im = Image.new('RGB', (h, w), c); d = ImageDraw.Draw(im); L = sum(c) > 380; fg = (40, 30, 24) if L else [(226, 196, 120), (244, 238, 222)][int(rg.integers(0, 2))]
    k = int(rg.integers(0, 5))
    if k == 0: [d.rectangle((x, 0, x + 5, w), fill=fg) for x in (14, 24, h - 30, h - 20)]
    elif k == 1: d.rectangle((0, 0, int(h * 0.2), w), fill=mix(c, (255, 255, 255), 0.55) if not L else (150, 50, 40))
    elif k == 2: d.rectangle((int(h * 0.12), 4, int(h * 0.72), w - 5), outline=fg, width=2)
    elif k == 3: [d.rectangle((x, 0, x + 9, w), fill=mix(c, (0, 0, 0), 0.35)) for x in range(int(h * 0.1), h, int(h * 0.22))]
    text(d, (h * 0.43, w / 2 - 1), TITLES[i % len(TITLES)], int(w * 0.62), fg, ('b', 'd')[i % 2], h * 0.56); text(d, (h * 0.84, w / 2), WHO[(i * 5) % len(WHO)], int(w * 0.36), fg, 'b', h * 0.2)
    im = im.rotate(-90, expand=True); a = np.asarray(im, np.float32); x = np.linspace(-1, 1, a.shape[1])[None, :, None]; a = a * (1.06 - 0.34 * np.abs(x) ** 2.4)          # (the spine's round back; read from the top down)
    return worn(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), rg, 0.12, 0.5)


def cover(i, rg, w, h):
    c = rgb(BC[int(rg.integers(0, len(BC)))]); k = i % 4; L = sum(c) > 380; fg = (36, 28, 24) if L else (246, 238, 220)
    if k == 0: im = photo(w, h, rg, (BC[(i * 3) % len(BC)], BC[(i * 7 + 2) % len(BC)])); fg = (250, 246, 236)
    else: im = Image.new('RGB', (w, h), c)
    d = ImageDraw.Draw(im)
    if k == 1:
        for q in range(7): r = 12 + q * 13; d.ellipse((w / 2 - r, h * 0.58 - r, w / 2 + r, h * 0.58 + r), outline=mix(c, fg, 0.35 + 0.08 * q), width=3)
    elif k == 2: d.polygon([(0, h * 0.8), (w * 0.35, h * 0.5), (w * 0.6, h * 0.72), (w * 0.8, h * 0.46), (w, h * 0.7), (w, h), (0, h)], fill=mix(c, (0, 0, 0), 0.45)); d.ellipse((w * 0.6, h * 0.3, w * 0.8, h * 0.3 + w * 0.2), fill=mix(c, (255, 220, 140), 0.7))
    elif k == 3: d.rectangle((10, 10, w - 11, h - 11), outline=fg, width=3); im.paste(photo(w - 60, int(h * 0.42), rg), (30, int(h * 0.42))); d = ImageDraw.Draw(im)
    ws = TITLES[(i * 7 + 3) % len(TITLES)].split(); m = (len(ws) + 1) // 2; ls = [' '.join(ws[:m]), ' '.join(ws[m:])]
    for q, s in enumerate(ls):
        if s: text(d, (w / 2, h * (0.13 + 0.13 * q)), s, int(h * 0.14), fg, 'd', w * 0.86, 2 if k == 0 else 0, (20, 16, 12))
    text(d, (w / 2, h * 0.93), WHO[i % len(WHO)], int(h * 0.055), fg, 'b', w * 0.8); return worn(im, rg, 0.10, 0.6)


def books_sheet():
    rg = np.random.default_rng(110); S = Sheet()
    for i in range(128): S.cell('sp%d' % i, spine(i, rg, int(rg.integers(30, 58)), 330))
    S.row()
    for i in range(24): S.cell('cv%d' % i, cover(i, rg, 168, 236))
    S.row(); a = np.zeros((64, 200, 3), np.float32) + np.array([226, 212, 180]); a *= (0.84 + 0.2 * rg.random((64, 1, 1))); S.cell('pages', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    for i in range(4):                                                  # (records' sleeves, old maps and prints)
        im = photo(256, 256, rg, (BC[i * 3], BC[i * 4 + 1])); d = ImageDraw.Draw(im); text(d, (128, 40), ['שירי הדרך', 'תזמורת החוף', 'לילות בעיר', 'ואלס ישן'][i], 48, (250, 240, 220), 'd', 230, 3, (20, 16, 12)); S.cell('lp%d' % i, worn(im, rg, 0.1, 0.8))
    im = Image.new('RGB', (420, 300), rgb('#e6d6ae')); d = ImageDraw.Draw(im)
    for q in range(26):
        P = [(rg.random() * 420, rg.random() * 300)]
        for _ in range(9): P.append((P[-1][0] + rg.normal() * 45, P[-1][1] + rg.normal() * 30))
        d.line(P, fill=[(150, 110, 70), (90, 130, 150), (170, 60, 50)][q % 3], width=2 + q % 3)
    d.polygon([(0, 0), (90, 0), (60, 120), (80, 220), (50, 300), (0, 300)], fill=(140, 178, 186)); d.rectangle((5, 5, 414, 294), outline=(90, 60, 40), width=4); text(d, (300, 30), 'מפת החוף והעיר', 34, (80, 40, 30), 'd', 220); S.cell('map', worn(im, rg, 0.12, 0.5))
    return S


HAIR = [('שמפו', '#1f2a36', '#d8b46a'), ('מרכך', '#e9e3d6', '#1f2a36'), ('ווקס', '#b03a2a', '#f4ead2'), ('ג׳ל', '#2a6ab0', '#f2f6fa'), ('שמן זקן', '#5a3a1e', '#e8c888'), ('ספריי', '#c8ccd0', '#22262a'), ('קרם גילוח', '#2f6a4a', '#f4f0e0'), ('אפטר שייב', '#3a8ab0', '#ffffff'),
        ('טלק', '#f4f2ec', '#b02a3a'), ('חימר', '#3a3a3c', '#e8a03a'), ('מסכה', '#7a3a6a', '#f6e4ee'), ('סרום', '#c9a24a', '#2a1e10'), ('פומדה', '#7a1f23', '#f2dca8'), ('מי ורדים', '#e8a8b4', '#6a1f3a')]


def label(nm, c, fg, rg, w=220, h=220, sub='לשימוש יומיומי · 250 מ"ל', brand='סלסול'):
    c, fg = rgb(c), rgb(fg); im = Image.new('RGB', (w, h), c); d = ImageDraw.Draw(im); k = int(rg.integers(0, 3))
    if k == 0: d.rectangle((0, h * 0.24, w, h * 0.70), fill=fg); f2 = c
    elif k == 1: d.rectangle((10, 12, w - 11, h - 13), outline=fg, width=4); d.line((26, h * 0.68, w - 26, h * 0.68), fill=fg, width=3); f2 = fg
    else: d.polygon([(0, h * 0.62), (w, h * 0.80), (w, h), (0, h)], fill=mix(c, fg, 0.8)); f2 = fg
    text(d, (w / 2, h * 0.46), nm, int(h * 0.28), f2, 'd', w * 0.80); text(d, (w / 2, h * 0.88), sub, int(h * 0.075), c if k == 2 else fg, 'b', w * 0.8); text(d, (w / 2, h * 0.14), brand, int(h * 0.12), fg, 'h', w * 0.6); return im


def head(i, rg, w=200, h=250):
    """a haircut's picture: a head from the side or the front, drawn in two tones"""
    bg = rgb(['#c8bda8', '#a8b4b8', '#d0a890', '#b8b0c0'][i % 4]); im = grad(mix(bg, (255, 255, 255), 0.25), mix(bg, (0, 0, 0), 0.35)).resize((w, h)); d = ImageDraw.Draw(im); sk = rgb(['#d9a884', '#b98560', '#e8c0a0', '#8a5a3c'][(i * 3) % 4]); hr = rgb(['#2a1c14', '#5a3820', '#1a1a1c', '#a8783a'][(i * 5 + 1) % 4])
    x, y = w / 2, h * 0.46; d.polygon([(x - 26, y + 40), (x + 26, y + 40), (x + 70, h), (x - 70, h)], fill=mix(sk, (0, 0, 0), 0.18)); d.polygon([(x - 90, h), (x - 50, h * 0.80), (x + 50, h * 0.80), (x + 90, h)], fill=rgb(['#26303a', '#e8e4da', '#7a2a2a', '#3a4a3a'][i % 4]))
    d.ellipse((x - 46, y - 62, x + 46, y + 62), fill=sk); d.ellipse((x - 54, y - 10, x - 40, y + 18), fill=mix(sk, (0, 0, 0), 0.12)); d.ellipse((x + 40, y - 10, x + 54, y + 18), fill=mix(sk, (0, 0, 0), 0.12))
    t = i % 6; top = 70 + (t % 3) * 10
    d.pieslice((x - 50, y - top, x + 50, y + 40), 180 + (0 if t < 4 else 8), 360, fill=hr)
    if t in (0, 3): d.rectangle((x - 50, y - 16, x - 42, y + 8), fill=mix(hr, sk, 0.4)); d.rectangle((x + 42, y - 16, x + 50, y + 8), fill=mix(hr, sk, 0.4))
    if t in (1, 4): d.polygon([(x - 48, y - 18), (x + 48, y - 40), (x + 40, y - 62), (x - 30, y - 82)], fill=hr)
    if t == 2:
        for q in range(26): a = math.pi * (1 + q / 25); r = 48; d.ellipse((x + r * math.cos(a) - 12, y - 16 + (r + 4) * math.sin(a) - 12, x + r * math.cos(a) + 12, y - 16 + (r + 4) * math.sin(a) + 12), fill=mix(hr, (255, 255, 255), 0.08 * (q % 3)))
    if t in (0, 2, 5): d.pieslice((x - 46, y - 22, x + 46, y + 66), 12, 168, fill=hr); d.ellipse((x - 22, y + 14, x + 22, y + 40), fill=sk)
    d.line((x - 14, y + 30, x + 14, y + 30), fill=mix(sk, (90, 20, 20), 0.6), width=4)
    for s in (-1, 1): d.ellipse((x + s * 20 - 6, y - 6, x + s * 20 + 6, y + 2), fill=(30, 24, 20)); d.line((x + s * 20 - 11, y - 14, x + s * 20 + 11, y - 15), fill=hr, width=4)
    d.line((x, y + 2, x - 5, y + 18), fill=mix(sk, (0, 0, 0), 0.3), width=3); return im.filter(ImageFilter.GaussianBlur(0.8))


def barber_sheet():
    rg = np.random.default_rng(107); S = Sheet()
    for i, (n_, c, f) in enumerate(HAIR): S.cell('hp%d' % i, label(n_, c, f, rg))
    for i in range(12): S.cell('head%d' % i, head(i, rg))
    im = Image.new('RGB', (420, 560), (24, 26, 30)); d = ImageDraw.Draw(im); text(d, (210, 50), 'מחירון', 74, rgb('#d8b46a'), 'd', 300); d.line((40, 98, 380, 98), fill=rgb('#d8b46a'), width=3)
    for q, (a, b) in enumerate((('תספורת גבר', '70'), ('תספורת ילד', '55'), ('זקן ועיצוב', '45'), ('תספורת וזקן', '100'), ('גילוח בתער', '60'), ('חפיפה', '20'), ('צבע', '120'), ('חייל · סטודנט', '55'))): text(d, (390, 136 + q * 52), a, 34, (242, 236, 222), 'b', 250, anchor='rm'); text(d, (36, 136 + q * 52), b, 38, rgb('#d8b46a'), 'b', 80, anchor='lm')
    S.cell('prices', im)
    P = Image.new('RGB', (256, 512)); a = np.zeros((512, 256, 3), np.float32); y, x = np.mgrid[0:512, 0:256]; t = ((x / 256 + y / 256) % 1.0)
    a[:] = (240, 238, 230); a[t < 0.28] = (188, 28, 34); a[(t >= 0.50) & (t < 0.78)] = (28, 58, 140); S.cell('pole', Image.fromarray(a.astype(np.uint8)))
    a = np.zeros((256, 256, 3), np.float32) + np.array([232, 228, 218]); a *= (0.9 + 0.1 * np.sin(np.mgrid[0:256, 0:256][0] * 0.9))[..., None]; a[100:112] = a[124:136] = (60, 110, 160); S.cell('towel', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    return S


GROC = [('קורנפלקס', '#f0a020', '#8a1a1a'), ('פסטה', '#1f4e9a', '#ffd23f'), ('אורז', '#f4efe2', '#b02a2a'), ('עדשים', '#a8502a', '#fff2d8'), ('קוסקוס', '#e0c070', '#5a2a10'), ('קמח', '#f6f2e8', '#1f4e9a'), ('סוכר', '#2a8ab8', '#ffffff'), ('מלח', '#1a3a7a', '#ffffff'), ('קפה טורקי', '#5a2a16', '#f0c860'), ('תה', '#2f7a3a', '#fff6d8'),
        ('ביסקוויטים', '#d8a050', '#6a2a10'), ('וופלים', '#f2c8d0', '#8a1a4a'), ('חטיף אפוי', '#e8481e', '#fff06a'), ('פריכיות', '#cfe0a8', '#3a5a1a'), ('שוקולד', '#4a1f16', '#f4d8a0'), ('ממרח', '#7a3a1a', '#fff2d8'), ('קטשופ', '#c01f1f', '#ffffff'), ('מיונז', '#f4f0d8', '#1f5ab0'), ('טחינה', '#e8d8b0', '#7a3a10'), ('שמן', '#f0c818', '#1f5a2a'),
        ('חומץ', '#8a2a3a', '#fff0e0'), ('סבון כלים', '#7ad03a', '#0f4a2a'), ('אבקת כביסה', '#1f7ad0', '#ffffff'), ('אקונומיקה', '#f0f4f8', '#d02a2a'), ('נייר טואלט', '#d8e8f4', '#3a6ab0'), ('מגבונים', '#a8e0e0', '#1a5a6a'), ('מרק עוף', '#ffc82a', '#a01a1a'), ('אטריות', '#e84a2a', '#ffe88a'), ('זיתים', '#5a6a2a', '#fff2c8'), ('תירס', '#ffd21f', '#1f6a2a'),
        ('רסק', '#b01a1a', '#fff0d0'), ('טונה', '#1a5a9a', '#ffe06a'), ('מלפפונים', '#3a6a2a', '#fff8d8'), ('דבש', '#d88a1a', '#4a200a'), ('ריבה', '#a01a3a', '#ffe8d8'), ('גרנולה', '#8a6a3a', '#fff4dc')]
DAIRY = [('חלב 3%', '#1f6ac8'), ('חלב 1%', '#3ab0d8'), ('שוקו', '#6a3418'), ('שמנת', '#c89a3a'), ('יוגורט', '#d84a7a'), ('קוטג׳', '#2f9a5a'), ('לבן', '#5a7ac0'), ('גבינה צהובה', '#e8a81a'), ('בולגרית', '#1a7a8a'), ('חמאה', '#e0c02a'), ('מעדן', '#8a3a8a'), ('ביצים L', '#a87a4a')]


def pack(nm, c, fg, rg, w=200, h=200):
    c, fg = rgb(c), rgb(fg); im = grad(mix(c, (255, 255, 255), 0.12), mix(c, (0, 0, 0), 0.22)).resize((w, h)); d = ImageDraw.Draw(im); k = int(rg.integers(0, 4))
    if k == 0: d.ellipse((-w * 0.2, h * 0.46, w * 1.2, h * 1.4), fill=mix(c, fg, 0.75))
    elif k == 1: d.polygon([(0, h * 0.55), (w, h * 0.42), (w, h), (0, h)], fill=mix(c, fg, 0.6))
    elif k == 2: d.rectangle((0, h * 0.60, w, h), fill=mix(c, (255, 255, 255), 0.7))
    if k != 3: im.paste(photo(int(w * 0.52), int(h * 0.30), rg, ('#f0d8a0', '#b8743a')), (int(w * 0.24), int(h * 0.60))); d = ImageDraw.Draw(im)
    else:
        for q in range(22): x, y = rg.random() * w, h * (0.55 + 0.45 * rg.random()); d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=mix(fg, c, rg.random() * 0.5))
    d.rounded_rectangle((w * 0.06, h * 0.16, w * 0.94, h * 0.48), 12, fill=fg); text(d, (w / 2, h * 0.32), nm, int(h * 0.24), c, 'd', w * 0.80); text(d, (w / 2, h * 0.08), 'טעם הבית', int(h * 0.09), fg, 'b', w * 0.6); d.ellipse((w * 0.74, h * 0.78, w * 0.97, h * 0.97), fill=(255, 230, 40)); text(d, (w * 0.855, h * 0.875), '%d.90' % rg.integers(4, 20), int(h * 0.075), (180, 20, 20), 'b', w * 0.2)
    return im


def grocery_sheet():
    rg = np.random.default_rng(108); S = Sheet()
    for i, (n_, c, f) in enumerate(GROC): S.cell('g%d' % i, pack(n_, c, f, rg))
    for i, (n_, c) in enumerate(DAIRY):
        im = Image.new('RGB', (200, 200), (250, 250, 250)); d = ImageDraw.Draw(im); c = rgb(c); d.pieslice((-60, 90, 260, 330), 180, 360, fill=c); d.rectangle((0, 0, 200, 14), fill=c); text(d, (100, 62), n_, 58, c, 'd', 180); text(d, (100, 160), 'מחלבת העמק', 28, (255, 255, 255), 'b', 170); S.cell('d%d' % i, im)
    for i in range(6): S.cell('cig%d' % i, goods.draw('cig%d' % i, '#4b4431').resize((130, 130)))
    for i in range(8): S.cell('sn%d' % i, goods.draw('snack%d' % i, ['#e63946', '#1d70b7', '#f4b400', '#2a9d8f', '#8e44ad', '#ff7f11', '#151515', '#27ae60'][i]).convert('RGB').resize((190, 190)))
    for i in range(4): S.cell('w%d' % i, label(['אדום יבש', 'לבן חצי', 'ערק', 'מיץ ענבים'][i], ['#efe6d0', '#e8ecd8', '#f4f4f4', '#5a1f4a'][i], ['#6a1424', '#4a6a2a', '#1f5a9a', '#f4e0a8'][i], rg, 160, 160, 'יקב הגבעה · 750 מ"ל'))
    im = Image.new('RGB', (300, 60), (250, 236, 60)); d = ImageDraw.Draw(im); [(d.rectangle((q * 50 + 3, 6, q * 50 + 46, 54), fill=(255, 255, 255)), text(d, (q * 50 + 25, 30), '%d.%d0' % (rg.integers(3, 30), rg.integers(1, 10)), 20, (190, 20, 20), 'b', 40)) for q in range(6)]; S.cell('rail', im)
    return S


ICE = [('וניל', '#f3e4b4', 'v'), ('שוקולד', '#5a3220', 'c'), ('תות', '#e8788c', 's'), ('פיסטוק', '#a9b86a', 'n'), ('מנגו', '#f6a42a', ''), ('לימון', '#f8f0a0', ''), ('עוגיות', '#ddd6cc', 'o'), ('קרמל מלוח', '#c98a4a', 'k'), ('מנטה שוקו', '#9adcc0', 'o'), ('אוכמניות', '#7a5aa8', 's'), ('קוקוס', '#fbf8f0', ''), ('פסיפלורה', '#f2b81e', 'p')]


def gelato(i, rg, w=256):
    n_, c, k = ICE[i]; b = np.array(rgb(c), np.float32); y, x = np.mgrid[0:w, 0:w] / w
    f = lambda s: np.asarray(Image.fromarray((rg.random((s, s)) * 255).astype(np.uint8)).resize((w, w), Image.BICUBIC), np.float32) / 255
    r = np.sin((y * 7 + 1.2 * np.sin(x * 6.3) + 0.8 * f(5)) * 6.28) * 0.5 + 0.5; a = b[None, None] * (0.86 + 0.16 * r + 0.10 * f(40) - 0.05)[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    if k in 'sck' and k:
        sc = {'s': (170, 24, 50), 'c': (40, 18, 10), 'k': (130, 66, 20)}[k]
        for q in range(7):
            P = [(rg.random() * w, rg.random() * w)]
            for _ in range(8): P.append((P[-1][0] + rg.normal() * 24 + 14, P[-1][1] + rg.normal() * 16))
            d.line(P, fill=sc, width=int(rg.integers(4, 10)), joint='curve')
    for q in range({'n': 90, 'o': 70, 'v': 160, 'p': 60}.get(k, 0)):
        X, Y = rg.random(2) * w; s = {'n': 5, 'o': 6, 'v': 0.8, 'p': 2.6}[k] * (0.6 + rg.random()); d.polygon([(X + s * math.cos(t + q), Y + s * math.sin(t + q)) for t in (0, 1.4, 2.9, 4.4)], fill={'n': (120, 138, 50) if q % 2 else (150, 100, 50), 'o': (40, 24, 18), 'v': (60, 40, 20), 'p': (30, 22, 14)}[k])
    return im


def ice_sheet():
    rg = np.random.default_rng(109); S = Sheet()
    for i in range(12): S.cell('ice%d' % i, gelato(i, rg))
    for i, (n_, c, k) in enumerate(ICE):
        im = Image.new('RGB', (240, 110), (255, 252, 244)); d = ImageDraw.Draw(im); d.rectangle((0, 84, 240, 110), fill=rgb(c)); text(d, (120, 44), n_, 62, (70, 30, 50), 'd', 220); S.cell('fl%d' % i, im)
    a = np.zeros((256, 256, 3), np.float32) + np.array(rgb('#d9a050')); y, x = np.mgrid[0:256, 0:256]; g = (np.abs(((x + y) / 32) % 1 - 0.5) < 0.09) | (np.abs(((x - y) / 32) % 1 - 0.5) < 0.09); a[g] = rgb('#a8682a'); a *= (0.92 + 0.12 * rg.random((256, 256, 1))); S.cell('waffle', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    for i in range(3):
        c = rgb(['#e98aa4', '#7accc0', '#f6c84a'][i]); im = Image.new('RGB', (256, 128), c); d = ImageDraw.Draw(im); [d.ellipse((q * 32, 70 + 10 * math.sin(q), q * 32 + 40, 150), fill=(255, 250, 240)) for q in range(-1, 9)]; text(d, (128, 40), 'גלידת הגל', 44, (255, 255, 255), 'd', 200); S.cell('cup%d' % i, im)
    im = Image.new('RGB', (900, 560), rgb('#fbeee6')); d = ImageDraw.Draw(im); d.rectangle((0, 0, 900, 110), fill=rgb('#e98aa4')); text(d, (450, 55), 'מה בא לך היום?', 78, (255, 255, 255), 'd', 800)
    for q, (a_, b_) in enumerate((('כדור אחד', '16'), ('שני כדורים', '22'), ('שלושה כדורים', '27'), ('קילו הביתה', '95'), ('מילקשייק', '28'), ('וופל בלגי', '34'), ('גביע וניל טבול', '+4'), ('תוספות', '+3'))):
        X = 870 - 450 * (q // 4); Y = 170 + 100 * (q % 4); text(d, (X, Y), a_, 50, (90, 40, 60), 'b', 290, anchor='rm'); text(d, (X - 330, Y), b_, 56, rgb('#d8486a'), 'b', 90, anchor='mm')
    S.cell('menu', im)
    im = Image.new('RGB', (640, 420), rgb('#8fd4e4')); d = ImageDraw.Draw(im); d.rectangle((0, 250, 640, 420), fill=rgb('#f4dcae')); d.rectangle((0, 170, 640, 256), fill=rgb('#3a9ac0')); d.ellipse((470, 30, 560, 120), fill=rgb('#ffd65a'))
    for q in range(5): d.arc((q * 150 - 60, 236, q * 150 + 110, 290), 180, 360, fill=(255, 255, 255), width=8)
    for q, c in enumerate(('#e8788c', '#fbf8f0', '#7accc0')): x = 150 + q * 60; d.polygon([(x - 30, 260), (x + 30, 260), (x, 380)], fill=rgb('#d9a050')); d.ellipse((x - 38, 190, x + 38, 270), fill=rgb(c))
    text(d, (440, 330), 'קיץ כל השנה', 70, (216, 72, 106), 'd', 330); S.cell('mural', im); return S

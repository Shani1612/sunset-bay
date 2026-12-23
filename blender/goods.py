"""Printed goods for the street shops' items atlas (4096 px, 16 x 16 cells of 256): crisp packets, chocolate, drinks, cigarettes
in Israel's plain olive packs, newspapers, magazines, groceries, tubes and boxes. Every name and design here is made up."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

N = 256
FONTS = {}
# (name, main colour, roughness, metal) of the cells this file adds to the atlas
CELLS = [('rust', '#7a4a2c', 0.9, 0), ('concrete', '#a8a49a', 0.95, 0)] + [('cig%d' % i, '#4b4431', 0.55, 0) for i in range(6)] + [('mag%d' % i, '#d8d4cc', 0.25, 0) for i in range(6)] + \
        [('news2', '#e8e4da', 0.9, 0), ('news3', '#e4e0d4', 0.9, 0), ('lotto', '#f2c230', 0.35, 0), ('scratch', '#7a3aa8', 0.3, 0)] + \
        [('groc%d' % i, '#d8b060', 0.5, 0) for i in range(10)] + [('milk%d' % i, '#f4f6f8', 0.45, 0) for i in range(3)] + \
        [('tin%d' % i, '#c8c8c8', 0.3, 0.6) for i in range(4)] + [('jar%d' % i, '#c89050', 0.15, 0) for i in range(3)] + \
        [('tubebox%d' % i, '#2456a8', 0.5, 0) for i in range(3)] + [('seed%d' % i, '#5a9a4a', 0.5, 0) for i in range(3)] + \
        [('sackf', '#efe8d8', 0.95, 0), ('ticketroll', '#f4f0e4', 0.8, 0), ('calendar', '#f4f2ec', 0.7, 0), ('licence', '#f6f4ea', 0.4, 0), ('kosher', '#f2ecd8', 0.4, 0), ('exitsign', '#0f8a4a', 0.4, 0)]


def font(px, kind='b'):
    k = (px, kind)
    if k not in FONTS:
        FONTS[k] = ImageFont.truetype(PATH[kind], max(6, int(px)))
    return FONTS[k]


PATH = {}


def text(d, xy, t, px, fill, kind='b', w=None, stroke=0, sf=None, anchor='mm'):
    if w:
        while px > 8 and d.textlength(t, font=font(px, kind)) > w: px = int(px * 0.92)
    d.text(xy, t, font=font(px, kind), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf)


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def mix(a, b, t): return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def grad(a, b, ang=90):
    y, x = np.mgrid[0:N, 0:N] / N; t = np.clip(x * math.cos(math.radians(ang)) + y * math.sin(math.radians(ang)), 0, 1)[..., None]
    return Image.fromarray((np.array(a) * (1 - t) + np.array(b) * t).astype(np.uint8))


def lines(d, x0, y0, x1, n, step, col, rg, h=3, ragged=True):
    for i in range(n):
        d.rectangle((x0 + (rg.random() * (x1 - x0) * 0.4 if ragged and i == n - 1 else 0), y0 + i * step, x1, y0 + i * step + h), fill=col)


def photo(w, h, rg, pal=None):
    """a small 'photograph': sky, ground, a few soft shapes"""
    a = np.array(rgb(pal[0] if pal else ['#9db8c8', '#c8b49a', '#8a9a8a', '#d8c0a8'][int(rg.integers(0, 4))]), float); b = np.array(rgb(pal[1] if pal else ['#5a4a3a', '#3a4a5a', '#6a5a4a'][int(rg.integers(0, 3))]), float)
    t = np.linspace(0, 1, h)[:, None, None]; im = Image.fromarray((a * (1 - t) + b * t * np.ones((h, w, 1))).astype(np.uint8)); d = ImageDraw.Draw(im)
    for _ in range(6):
        x, y, r = rg.random() * w, (0.35 + 0.6 * rg.random()) * h, (0.08 + 0.2 * rg.random()) * w; c = mix(tuple(int(v) for v in a if True), tuple(int(v) for v in rg.integers(40, 200, 3)), 0.45); d.ellipse((x - r, y - r * 1.4, x + r, y + r * 1.4), fill=c)
    return im.filter(ImageFilter.GaussianBlur(max(1, w / 60)))


def crisps(im, cx, cy, r, col, rg, kind):
    d = ImageDraw.Draw(im); c = rgb(col)
    for i in range(16):
        a = rg.random() * 6.28; q = r * math.sqrt(rg.random()); x, y = cx + q * math.cos(a), cy + q * 0.6 * math.sin(a); s = r * (0.24 + 0.14 * rg.random()); cc = mix(c, (255, 240, 200), rg.random() * 0.4)
        if kind == 0: box = [(x + s * math.cos(t) * (1 + 0.1 * math.sin(5 * t + a)), y + s * 0.75 * math.sin(t)) for t in np.linspace(0, 6.2, 14)]
        elif kind == 1: box = [(x + s * 0.4 * math.cos(t) + s * 0.8 * math.sin(a) * (1 if t < 3.1 else -1), y + s * 0.4 * math.sin(t) + s * 0.4 * math.cos(a) * (1 if t < 3.1 else -1)) for t in np.linspace(0, 6.2, 12)]
        else: box = [(x + s * math.cos(a + t), y + s * math.sin(a + t)) for t in (0, 2.1, 4.2)]
        d.polygon([(px + 2, py + 3) for px, py in box], fill=mix(cc, (0, 0, 0), 0.55)); d.polygon(box, fill=cc, outline=mix(cc, (90, 40, 0), 0.4))


def draw(k, base):
    rg = np.random.default_rng(abs(hash(k)) % 1000 if False else sum(ord(c) * (i + 3) for i, c in enumerate(k))); b = rgb(base); W = (255, 255, 255); K = (24, 22, 20)
    i = int(k[-1]) if k[-1].isdigit() else 0; s = k.rstrip('0123456789')
    if s == 'snack':
        nm = ['קראנצ\'יק', 'גלינוש', 'בוטנוני', 'פריכול', 'טעמיקו', 'קורנלי', 'לילה חריף', 'ירוקי'][i]; sub = ['פפריקה', 'מלח ים', 'בוטנים', 'שמנת בצל', 'ברביקיו', 'תירס', 'חריף אש', 'עשבי תיבול'][i]
        im = grad(mix(b, W, 0.18), mix(b, (0, 0, 0), 0.30), 70); d = ImageDraw.Draw(im)
        for q in range(9):
            a = q * 0.7; d.polygon([(128, 120), (128 + 300 * math.cos(a), 120 + 300 * math.sin(a)), (128 + 300 * math.cos(a + 0.3), 120 + 300 * math.sin(a + 0.3))], fill=mix(b, W, 0.12))
        crisps(im, 128, 186, 78, ['#d8772a', '#ecc860', '#d8a050', '#e8d28a', '#a8522a', '#f0b830', '#c83a1a', '#d8cc80'][i], rg, i % 3); d = ImageDraw.Draw(im)
        d.rounded_rectangle((14, 34, 242, 106), 26, fill=W if i != 2 else (200, 30, 30), outline=mix(b, (0, 0, 0), 0.4), width=5); text(d, (128, 70), nm, 58, mix(b, (0, 0, 0), 0.25) if i != 2 else W, 'd', 205)
        d.ellipse((176, 104, 246, 146), fill=(255, 226, 60)); text(d, (211, 125), sub, 20, K, 'b', 62)
        for y in (0, 244): 
            for x in range(0, 256, 5): d.line((x, y, x, y + 12), fill=mix(b, W, 0.5 if x % 10 else 0.1), width=2)
        a = np.asarray(im).astype(float); xx = np.mgrid[0:N, 0:N][1] / N; a *= (0.86 + 0.24 * np.exp(-((xx - 0.3) / 0.10) ** 2) + 0.10 * np.exp(-((xx - 0.8) / 0.05) ** 2))[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if s == 'candy':
        nm = ['ורודינה', 'לימונית', 'קוקוס', 'קרמלון'][i]; im = grad(mix(b, W, 0.15), mix(b, (0, 0, 0), 0.15), 30); d = ImageDraw.Draw(im); d.ellipse((120, 90, 300, 270), fill=(70, 36, 20)); d.ellipse((138, 108, 282, 252), fill=(110, 60, 34))
        for q in range(7): d.arc((150 + q * 8, 120 + q * 8, 270 - q * 8, 240 - q * 8), 30, 200, fill=(150, 92, 56), width=3)
        d.polygon([(0, 30), (256, 14), (256, 88), (0, 104)], fill=mix(b, (0, 0, 0), 0.55)); text(d, (128, 60), nm, 58, W, 'd', 220); text(d, (62, 150), 'מצופה שוקולד', 20, K, 'b', 110); text(d, (52, 226), '45 גר\'', 18, K, 'b'); return im
    if s == 'can':
        nm = ['קולי', 'גל כחול', 'סודה', 'לימונטה', 'טרופי', 'אנרגון', 'תפוזינה', 'ענבית'][i]; fg = K if i in (2, 4) else W; im = grad(mix(b, W, 0.1), mix(b, (0, 0, 0), 0.25), 90); d = ImageDraw.Draw(im)
        d.polygon([(0, 150), (256, 90), (256, 130), (0, 190)], fill=mix(b, W, 0.75) if i != 2 else (40, 110, 200)); 
        for q in range(26): x, y, r = rg.random() * 256, rg.random() * 256, 2 + rg.random() * 6; d.ellipse((x, y, x + r, y + r), outline=mix(b, W, 0.55), width=1)
        for x in (64, 192): text(d, (x, 70), nm, 46, fg, 'd', 118, 2, mix(b, (0, 0, 0), 0.5) if i not in (2, 4) else W)
        d.rectangle((0, 0, 256, 10), fill=(200, 202, 205)); d.rectangle((0, 246, 256, 256), fill=(200, 202, 205)); text(d, (64, 220), '330 מ"ל', 18, fg); return im
    if s == 'cig':
        im = Image.new('RGB', (N, N), (74, 66, 46)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 256, 150), fill=(250, 248, 240)); d.rectangle((8, 8, 248, 142), outline=K, width=5); w = [['העישון', 'ממית'], ['עישון גורם', 'לסרטן'], ['העישון מזיק', 'לילדיך'], ['עישון מזיק', 'ללב'], ['קשה', 'להפסיק'], ['העישון', 'ממכר']][i]
        text(d, (128, 52), w[0], 46, K, 'b', 220); text(d, (128, 102), w[1], 46, K, 'b', 220); text(d, (128, 188), ['נוף', 'רותם', 'גלבוע', 'צוק', 'שדרה', 'נמל'][i], 36, (196, 190, 172), 'b'); text(d, (128, 226), '20 סיגריות', 20, (170, 164, 146)); return im
    if s == 'news':
        nm = ['הבוקר הזה', 'קול הרחוב', 'צהרי היום', 'עיתון השכונה'][i]; pap = rgb(base); im = Image.new('RGB', (N, N), pap); d = ImageDraw.Draw(im); red = i in (0, 2)
        d.rectangle((0, 0, 256, 48), fill=(188, 24, 30) if red else pap); text(d, (128, 25), nm, 44, W if red else K, 'd', 235); d.line((6, 52, 250, 52), fill=K, width=2)
        hd = ['סוף שבוע חם במיוחד', 'הרכבת הקלה מתקרבת', 'שיא מתרחצים בחוף', 'הפקקים: יש פתרון?'][i]; text(d, (128, 74), hd, 30, K, 'b', 240)
        im.paste(photo(134, 92, rg), (112 if i % 2 else 10, 94)); d = ImageDraw.Draw(im); x = 10 if i % 2 else 154; lines(d, x, 96, x + 92, 11, 8, (110, 108, 104), rg)
        for c in range(3): lines(d, 10 + c * 82, 198, 82 + c * 82, 7, 8, (118, 116, 112), rg)
        return im
    if s == 'mag':
        nm = ['סטייל', 'בית ונוי', 'מנוע', 'טעם', 'גלישה', 'חידות'][i]; pal = [('#f0b8c0', '#8a3a5a'), ('#c8d8c0', '#5a7a4a'), ('#a8b4c0', '#2a3038'), ('#f0d8a8', '#8a4a20'), ('#8ad0e8', '#1a5a8a'), ('#f4e060', '#d86a20')][i]
        im = photo(N, N, rg, pal); d = ImageDraw.Draw(im); text(d, (128, 38), nm, 76, W if i != 5 else (190, 20, 40), 'd', 235, 3, (20, 20, 20))
        for q in range(3): text(d, (236 if q % 2 else 20, 110 + q * 44), ['10 רעיונות לקיץ', 'המדריך המלא', 'מיוחד: תל אביב'][q], 23, (255, 240, 90) if q == 1 else W, 'b', 150, 2, (20, 20, 20), 'rm' if q % 2 else 'lm')
        d.rectangle((14, 214, 66, 246), fill=W)
        for x in range(18, 62, 4): d.line((x, 218, x, 242), fill=K, width=int(rg.integers(1, 4)))
        return im
    if s in ('lotto', 'scratch'):
        im = grad((250, 206, 50), (236, 120, 30), 60) if s == 'lotto' else grad((130, 60, 190), (40, 20, 110), 60); d = ImageDraw.Draw(im); text(d, (128, 48), 'מזל טוב' if s == 'lotto' else 'גרד וזכה', 54, W, 'd', 230, 3, (120, 20, 20))
        for y in range(3):
            for x in range(4): d.ellipse((22 + x * 54, 86 + y * 46, 62 + x * 54, 126 + y * 46), fill=(248, 246, 240) if s == 'lotto' else (186, 188, 194), outline=K, width=2); text(d, (42 + x * 54, 106 + y * 46), str(int(rg.integers(1, 38))) if s == 'lotto' else '₪', 24, K)
        text(d, (128, 238), 'פרס ראשון 100,000', 20, W, 'b', 230); return im
    if s == 'groc':
        nm = ['פסטה', 'אורז מלא', 'דגני בוקר', 'קמח לבן', 'תה צמחים', 'קפה שחור', 'ביסקוויט', 'סוכר', 'אבקת כביסה', 'פתיתים'][i]; c = rgb(['#1f4e9a', '#c8a050', '#e8b020', '#c02a2a', '#4a8a4a', '#5a2a1a', '#d87a2a', '#2a8ac0', '#2a5ad0', '#d8481f'][i])
        im = grad(mix(c, W, 0.1), mix(c, (0, 0, 0), 0.2), 90); d = ImageDraw.Draw(im); d.ellipse((-40, 116, 296, 330), fill=(248, 240, 222)); im.paste(photo(120, 70, rg, ('#f0d8a0', '#b87a3a')), (68, 160)); d = ImageDraw.Draw(im)
        d.rectangle((0, 22, 256, 96), fill=W); text(d, (128, 58), nm, 58, mix(c, (0, 0, 0), 0.2), 'd', 230); text(d, (128, 122), 'משפחתי · 500 גר\'', 22, W, 'b', 200, 2, K); return im
    if s == 'milk':
        nm, c = [('חלב 3%', '#1f6ac8'), ('חלב 1%', '#3ab0d8'), ('שוקו', '#6a3418')][i]; c = rgb(c); im = Image.new('RGB', (N, N), (250, 250, 252)); d = ImageDraw.Draw(im); d.pieslice((-60, 90, 316, 420), 180, 360, fill=c); text(d, (128, 60), nm, 60, c, 'd', 220); text(d, (128, 190), 'מהמשק', 40, W, 'd'); text(d, (128, 232), '1 ליטר', 22, W); return im
    if s == 'tin':
        nm, c = [('תירס מתוק', '#e8c020'), ('רסק עגבניות', '#c02a20'), ('חומוס', '#b88a3a'), ('זיתים', '#5a7a2a')][i]; c = rgb(c); im = grad(mix(c, W, 0.15), c, 90); d = ImageDraw.Draw(im)
        for x in (64, 192): d.ellipse((x - 54, 40, x + 54, 130), fill=W, outline=mix(c, (0, 0, 0), 0.4), width=4); text(d, (x, 85), nm, 30, K, 'd', 96)
        for q in range(30): x, y = rg.random() * 256, 160 + rg.random() * 80; d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=mix(c, (0, 0, 0), 0.15 + 0.3 * rg.random()))
        return im
    if s == 'jar':
        c = rgb(['#c8862a', '#8a1a2a', '#6a8a2a'][i]); im = Image.new('RGB', (N, N), c); d = ImageDraw.Draw(im); d.rectangle((0, 90, 256, 190), fill=(250, 244, 226)); [text(d, (x, 140), ['דבש', 'ריבת תות', 'מלפפונים'][i], 44, K, 'h', 118) for x in (64, 192)]; return im
    if s == 'tubebox':
        c = rgb(['#d82a2a', '#1a1a1a', '#1f6ab0'][i]); im = Image.new('RGB', (N, N), c); d = ImageDraw.Draw(im); d.rectangle((0, 70, 256, 170), fill=(246, 244, 238)); text(d, (128, 104), ['פנימית', 'צמיג', 'שרשרת'][i], 46, K, 'b', 220); text(d, (128, 148), ['28 x 1.75', '26 x 2.0', '9 הילוכים'][i], 28, c, 'b'); d.ellipse((90, 186, 166, 262), outline=W, width=7); return im
    if s == 'seed':
        im = photo(N, N, rg, [('#b8e08a', '#3a7a2a'), ('#f8d8e0', '#c84a7a'), ('#f8e890', '#d88a1a')][i]); d = ImageDraw.Draw(im); d.rectangle((0, 0, 256, 62), fill=(250, 246, 230)); text(d, (128, 32), ['זרעי בזיליקום', 'זרעי ציפורן', 'זרעי חמנית'][i], 38, (40, 90, 40), 'b', 236)
        for q in range(9): x, y = 40 + rg.random() * 176, 100 + rg.random() * 130; [d.ellipse((x + 15 * math.cos(a) - 11, y + 15 * math.sin(a) - 11, x + 15 * math.cos(a) + 11, y + 15 * math.sin(a) + 11), fill=[(60, 130, 50), (232, 90, 140), (250, 200, 30)][i]) for a in np.arange(0, 6.2, 1.05)]; d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(90, 50, 20))
        return im
    if s == 'sackf':
        a = np.random.default_rng(1).random((N, N, 1)) * 14; im = Image.fromarray(np.clip(np.array(b) - a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); d.rectangle((24, 60, 232, 196), outline=(150, 40, 30), width=5); text(d, (128, 104), 'קמח', 70, (150, 40, 30), 'd'); text(d, (128, 164), 'לחם · 25 ק"ג', 32, (150, 40, 30), 'b', 190); return im
    if s == 'calendar':
        im = Image.new('RGB', (N, N), (248, 246, 240)); im.paste(photo(256, 110, rg, ('#8ac0e0', '#d8c090')), (0, 0)); d = ImageDraw.Draw(im); text(d, (128, 126), 'כסלו · דצמבר', 24, (180, 30, 30))
        for q in range(35): text(d, (238 - (q % 7) * 36, 152 + (q // 7) * 22), str(q % 31 + 1), 16, (180, 30, 30) if q % 7 == 6 else K)
        return im
    if s in ('licence', 'kosher'):
        im = Image.new('RGB', (N, N), rgb(base)); d = ImageDraw.Draw(im); d.rectangle((8, 8, 248, 248), outline=(60, 80, 140) if s == 'licence' else (150, 110, 40), width=5); text(d, (128, 46), 'רישיון עסק' if s == 'licence' else 'תעודת כשרות', 38, (40, 50, 110) if s == 'licence' else (110, 70, 20), 'b', 220); lines(d, 34, 80, 222, 9, 14, (120, 118, 112), rg); d.ellipse((30, 200, 74, 244), outline=(180, 30, 40), width=4); return im
    if s == 'exitsign':
        im = Image.new('RGB', (N, N), (10, 130, 70)); d = ImageDraw.Draw(im); text(d, (128, 128), 'יציאה', 88, W, 'b', 230); return im
    if s == 'ticketroll':
        im = Image.new('RGB', (N, N), rgb(base)); d = ImageDraw.Draw(im); lines(d, 20, 20, 236, 14, 16, (140, 138, 130), rg); return im
    return None


if __name__ == '__main__':
    import sys
    F = os.path.expanduser('~/.cache/sunset-bay/fonts'); print(os.listdir(F))

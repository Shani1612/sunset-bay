"""The printed goods of the eight types of shop that stand all over the city and in the mall (111 clothes, 112 shoes, 113 pharmacy,
114 cafe, 115 toys, 116 phones, 117 glasses and jewellery, 118 housewares): one 2048 px picture a shop, as in shop_goods.py.
Every name and design here is made up."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from goods import rgb, mix, grad, photo, text
from shop_goods import Sheet, label, worn


def person(w, h, i, bg, cloth, cloth2, hat=False):
    """a fashion picture: a figure in clothes, in a few flat tones"""
    im = grad(mix(rgb(bg), (255, 255, 255), 0.3), mix(rgb(bg), (0, 0, 0), 0.18)).resize((w, h)); d = ImageDraw.Draw(im); sk = rgb(['#d9a884', '#8a5a3c', '#e8c0a0', '#b98560'][i % 4]); hr = rgb(['#2a1c14', '#1a1a1c', '#a8783a', '#5a3820'][i % 4]); c, c2 = rgb(cloth), rgb(cloth2)
    x, k = w * (0.5 + 0.06 * (-1) ** i), h / 10; y = k * 2.0
    d.polygon([(x - k * .55, y + k * 3.4), (x + k * .75, y + k * 3.4), (x + k * 1.2, h), (x + k * .35, h), (x + k * .1, y + k * 5), (x - k * .3, h), (x - k * 1.1, h)], fill=c2)
    d.polygon([(x - k * .95, y + k * 1.1), (x + k * .95, y + k * 1.1), (x + k * .9, y + k * 4), (x - k * .85, y + k * 4)], fill=c); d.polygon([(x - k * .95, y + k * 1.1), (x - k * 1.5, y + k * 3.6), (x - k * 1.1, y + k * 3.8), (x - k * .6, y + k * 1.9)], fill=mix(c, (0, 0, 0), 0.14))
    d.polygon([(x + k * .95, y + k * 1.1), (x + k * 1.6, y + k * 2.8), (x + k * .8, y + k * 3.6), (x + k * .6, y + k * 3.3), (x + k * 1.0, y + k * 2.7), (x + k * .6, y + k * 1.9)], fill=mix(c, (0, 0, 0), 0.08)); d.rectangle((x - k * .2, y + k * .6, x + k * .2, y + k * 1.3), fill=mix(sk, (0, 0, 0), 0.12))
    d.ellipse((x - k * .62, y - k * .75, x + k * .62, y + k * .75), fill=hr); d.ellipse((x - k * .45, y - k * .55, x + k * .45, y + k * .72), fill=sk); d.pieslice((x - k * .5, y - k * .75, x + k * .5, y + k * .3), 180, 360, fill=hr)
    if i % 2: d.rectangle((x - k * .62, y - k * .1, x - k * .42, y + k * 1.3), fill=hr); d.rectangle((x + k * .42, y - k * .1, x + k * .62, y + k * 1.3), fill=hr)
    if hat: d.ellipse((x - k * 1.0, y - k * .55, x + k * 1.0, y - k * .2), fill=rgb('#d8c090')); d.pieslice((x - k * .55, y - k * 1.1, x + k * .55, y + k * .1), 180, 360, fill=rgb('#d8c090'))
    return im.filter(ImageFilter.GaussianBlur(1.1))


def poster_(w, h, t, sub, bg, fg, kind='d'):
    im = Image.new('RGB', (w, h), rgb(bg)); d = ImageDraw.Draw(im); text(d, (w / 2, h * 0.42), t, int(h * 0.42), rgb(fg), kind, w * 0.88); text(d, (w / 2, h * 0.80), sub, int(h * 0.16), rgb(fg), 'b', w * 0.88); return im


def clothes_sheet():
    rg = np.random.default_rng(111); S = Sheet()
    for i, (bg, c, c2, hat) in enumerate((('#d8c8b0', '#e8e4da', '#3d4f6e', 1), ('#a8b8b4', '#a8322c', '#2a2a2c', 0), ('#d8a890', '#27324a', '#d8c6a6', 0))): im = person(420, 620, i, bg, c, c2, hat); d = ImageDraw.Draw(im); text(d, (210, 570), ('קיץ בעיר', 'קולקציה חדשה', 'פשתן')[i], 60, (255, 255, 255), 'd', 380); S.cell('look%d' % i, im)
    S.row(); S.cell('sale', poster_(420, 260, 'סוף עונה', 'עד 50% על כל הקולב', '#c8242c', '#ffffff')); S.cell('two', poster_(420, 260, '2 ב-120', 'על כל החולצות', '#f2d23c', '#1a1a1a')); S.cell('size', poster_(420, 160, 'S · M · L · XL', 'המידה חסרה? שאלו אותנו', '#f6f2ea', '#3a3a3a', 'b'))
    for i in range(4):          # (a handbag's side: grain, stitches, a clasp)
        c = rgb(('#7a4a2c', '#1f1f22', '#a33a3a', '#c8a878')[i]); a = np.zeros((200, 260, 3), np.float32) + c; a *= (0.92 + 0.16 * rg.random((200, 260, 1))); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)); d = ImageDraw.Draw(im); e = mix(c, (255, 240, 200), 0.45)
        for q in range(0, 260, 9): d.line((q, 8, q + 5, 8), fill=e); d.line((q, 192, q + 5, 192), fill=e)
        d.line((0, 74, 260, 74), fill=mix(c, (0, 0, 0), 0.4), width=3); d.rounded_rectangle((112, 60, 148, 92), 5, fill=rgb('#d4ad6e')); S.cell('hb%d' % i, im)
    im = Image.new('RGB', (160, 200), rgb('#e8ddc8')); d = ImageDraw.Draw(im); text(d, (80, 100), 'תודה', 60, rgb('#5a3a28'), 'd', 130); S.cell('bagp', im); return S


SHOE = [('#f2f2ee', '#c8242c', '#ffffff', 0), ('#1c1c1f', '#e8e8e8', '#f0f0ee', 0), ('#2456a8', '#f2c230', '#ffffff', 0), ('#8a8f94', '#1a1a1a', '#e8e8e4', 0), ('#5a3a24', '#3a2414', '#2a1a10', 1), ('#1a1a1c', '#1a1a1c', '#0e0e10', 1), ('#a8683a', '#7a4422', '#d8b888', 1),
        ('#c81d3a', '#c81d3a', '#1a1a1a', 2), ('#1a1a1c', '#d4ad6e', '#1a1a1c', 2), ('#d8b898', '#d8b898', '#b89878', 2), ('#7a4a2c', '#5a3218', '#3a2414', 3), ('#c9a26a', '#8a6236', '#e8dcc0', 3), ('#f08aa8', '#ffffff', '#ffffff', 0), ('#3ec1a3', '#ff8c42', '#ffffff', 0)]


def shoe_sheet():
    """a shoe's side as it goes on its body: 0 trainers, 1 leather, 2 heels, 3 boots"""
    rg = np.random.default_rng(112); S = Sheet()
    for i, (c, c2, so, k) in enumerate(SHOE):
        c, c2, so = rgb(c), rgb(c2), rgb(so); w, h = 360, 180; a = np.zeros((h, w, 3), np.float32) + c; a *= (0.93 + 0.12 * rg.random((h, w, 1))); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)); d = ImageDraw.Draw(im); lo = mix(c, (0, 0, 0), 0.35); hi = mix(c, (255, 255, 255), 0.25)
        d.rectangle((0, 158, w, h), fill=so)
        if k == 0:                        # (toe to the left)
            d.pieslice((-70, 80, 90, 240), 180, 360, fill=mix(c, c2, 0.25) if i % 2 else hi); d.polygon([(280, 40), (360, 30), (360, 158), (300, 158)], fill=c2); d.polygon([(110, 158), (170, 60), (196, 60), (140, 158)], fill=c2); d.polygon([(160, 158), (220, 60), (240, 60), (188, 158)], fill=c2 if i % 3 else hi)
            for q in range(5): d.line((90 + q * 26, 66 - q * 9, 116 + q * 26, 84 - q * 9), fill=(250, 250, 248), width=6)
            for q in range(0, w, 7): d.line((q, 154, q + 4, 154), fill=lo)
            d.rectangle((0, 160, w, 165), fill=mix(so, c2, 0.6))
        elif k == 1:
            d.arc((40, 40, 180, 230), 200, 290, fill=lo, width=3); d.line((120, 70, 330, 90), fill=lo, width=3)
            for q in range(120, 330, 8): d.line((q, 76 + (q - 120) * 0.1, q + 4, 76 + (q - 120) * 0.1), fill=hi)
            if i % 2 == 0: [d.line((110 + q * 22, 60 - q * 6, 134 + q * 22, 74 - q * 6), fill=lo, width=5) for q in range(4)]
        elif k == 3:
            d.line((230, 0, 230, 158), fill=lo, width=3); [d.line((130 + q * 3, 90 - q * 16, 168 + q * 3, 96 - q * 16), fill=mix(c, c2, 0.9), width=6) for q in range(6)]; d.rectangle((0, 148, w, 158), fill=mix(so, c, 0.4))
        S.cell('sh%d' % i, im)
    S.row()
    for i in range(8):                    # (the ends of the boxes)
        c = rgb(('#e8481e', '#f2ede2', '#1f3a5f', '#d8d4cc', '#2a2a2d', '#c8a878', '#3f8a6a', '#f4f4f2')[i]); im = Image.new('RGB', (240, 120), c); d = ImageDraw.Draw(im); fg = (30, 28, 26) if sum(c) > 380 else (245, 240, 230); text(d, (75, 60), ('שביל', 'סוליה', 'צעד', 'רגל')[i % 4], 50, fg, 'd', 130); d.rectangle((150, 24, 232, 98), fill=(250, 250, 248)); text(d, (191, 48), str(36 + i), 40, (20, 20, 20), 'b', 60); [d.line((156 + q * 5, 74, 156 + q * 5, 92), fill=(20, 20, 20), width=1 + q % 3) for q in range(14)]; S.cell('bx%d' % i, im)
    S.row(); S.cell('ad0', shoe_ad(rg, '#f2c230', 'הולכים רחוק')); S.cell('ad1', shoe_ad(rg, '#2d6e78', 'נוח מהצעד הראשון')); S.cell('sale', poster_(420, 260, 'זוג שני', 'בחצי מחיר', '#c8242c', '#ffffff')); S.cell('ruler', ruler()); return S


def shoe_ad(rg, bg, t):
    im = grad(mix(rgb(bg), (255, 255, 255), 0.25), mix(rgb(bg), (0, 0, 0), 0.25)).resize((620, 360)); d = ImageDraw.Draw(im); d.ellipse((90, 270, 540, 310), fill=mix(rgb(bg), (0, 0, 0), 0.45)); w = (250, 248, 244)
    d.polygon([(110, 270), (100, 230), (150, 205), (240, 190), (330, 120), (400, 130), (450, 110), (500, 130), (510, 270)], fill=w); d.rounded_rectangle((96, 262, 516, 292), 12, fill=(235, 90, 50)); d.polygon([(300, 262), (360, 150), (390, 150), (340, 262)], fill=(235, 90, 50))
    for q in range(5): d.line((236 + q * 22, 186 - q * 15, 262 + q * 22, 206 - q * 15), fill=(40, 40, 44), width=6)
    text(d, (310, 52), t, 64, w, 'd', 560); return im


def ruler():
    im = Image.new('RGB', (120, 360), rgb('#c8ccd0')); d = ImageDraw.Draw(im); d.rectangle((24, 14, 96, 346), fill=(30, 32, 36)); [(d.line((24, 40 + q * 22, 96, 40 + q * 22), fill=(240, 240, 240), width=2), text(d, (60, 50 + q * 22), str(48 - q), 16, (240, 240, 240), 'b')) for q in range(14)]; return im


MED = [('כדורי ראש', 'לכאב ולחום', '#1f6ab8', '#ffffff'), ('סירופ ילד', 'להורדת חום', '#e8641e', '#ffffff'), ('ויטמין D', '1000 יח׳', '#f4b81e', '#5a2a10'), ('ויטמין C', '500 מ"ג', '#f08a1c', '#ffffff'), ('מגנזיום', '60 כמוסות', '#4a8a3a', '#ffffff'), ('אומגה', 'שמן דגים', '#1a5a7a', '#f4e08a'), ('ברזל', 'סירופ עדין', '#8a2a2a', '#ffffff'), ('חיידקי מעי', 'חיידקים טובים', '#7a4aa8', '#ffffff'),
       ('גרון נעים', 'לכסניות', '#d8283a', '#ffffff'), ('אף נקי', 'תרסיס', '#2aa0c8', '#ffffff'), ('לילה שקט', 'צמחים', '#5a7a4a', '#f4f0d8'), ('פלסטרים', '40 יח׳', '#e8c0a0', '#8a3a1a'), ('תחבושת', 'סטרילית', '#f4f6f8', '#c81d2a'), ('כאב גב', 'משחה', '#c83a1e', '#ffe08a'), ('יתושית', 'דוחה יתושים', '#2a7a4a', '#ffffff'), ('עדשות', 'תמיסה', '#d8ecf4', '#1a5a8a')]
CARE = [('קרם לחות', '#f4e8e0', '#a8485a'), ('שמפו', '#7ac0b8', '#ffffff'), ('מרכך', '#c8a0c8', '#ffffff'), ('הגנה 50', '#f8c81e', '#c84a1a'), ('הגנה 30', '#fbe08a', '#c84a1a'), ('סבון גוף', '#e8f0f4', '#2a6a9a'), ('דאודורנט', '#2a3a5a', '#ffffff'), ('משחת שיניים', '#f4f8fa', '#1f7ac8'), ('מי פה', '#3ab8a0', '#ffffff'), ('קרם ידיים', '#f8f0d8', '#8a6a2a'), ('חיתולים', '#a8d8e8', '#1a5a8a'), ('מגבונים', '#d8f0d8', '#2a7a4a'),
        ('דייסה לתינוק', '#f4e4b8', '#8a4a1a'), ('סרום', '#e0d8ec', '#5a3a7a'), ('לק', '#d84a7a', '#ffffff'), ('קרם שיער', '#5a3a28', '#f4d8a0')]


def medbox(nm, sub, c, fg, rg, w=200, h=130):
    c, fg = rgb(c), rgb(fg); im = Image.new('RGB', (w, h), (250, 251, 252)); d = ImageDraw.Draw(im); k = int(rg.integers(0, 3))
    if k == 0: d.rectangle((0, 0, w, int(h * 0.62)), fill=c); f1 = fg
    elif k == 1: d.polygon([(0, 0), (w, 0), (w, h * 0.5), (0, h * 0.72)], fill=c); f1 = fg
    else: d.rectangle((0, 0, int(w * 0.10), h), fill=c); d.rectangle((0, int(h * 0.82), w, h), fill=c); f1 = c if sum(c) < 560 else (60, 60, 70)
    text(d, (w * 0.54, h * 0.30), nm, int(h * 0.34), f1, 'd', w * 0.82); text(d, (w * 0.54, h * 0.74), sub, int(h * 0.15), (60, 66, 76) if k < 2 else (60, 66, 76), 'b', w * 0.7)
    for q in range(3): d.ellipse((12 + q * 16, h - 22, 24 + q * 16, h - 10), fill=mix(c, (255, 255, 255), 0.2 * q))
    return im


def pharm_sheet():
    rg = np.random.default_rng(113); S = Sheet()
    for i, m in enumerate(MED): S.cell('m%d' % i, medbox(*m, rg))
    for i, (n_, c, f) in enumerate(CARE): S.cell('c%d' % i, label(n_, c, f, rg, 160, 200, 'לשימוש יומיומי', 'טבעי'))
    S.row()
    for i, (t, c) in enumerate((('ויטמינים', '#2a8a4a'), ('תינוקות', '#3a9ac8'), ('טיפוח', '#c85a8a'), ('שיער', '#7a5aa8'), ('בריאות', '#2a8a4a'), ('שמש', '#e89a1a'))): im = Image.new('RGB', (480, 70), rgb(c)); d = ImageDraw.Draw(im); text(d, (240, 36), t, 54, (255, 255, 255), 'd', 440); S.cell('hd%d' % i, im)
    im = Image.new('RGB', (420, 300), rgb('#0f3a5a')); d = ImageDraw.Draw(im); text(d, (210, 60), 'מספר בתור', 54, (220, 236, 246), 'b', 360); text(d, (210, 180), 'א 47', 150, (255, 214, 60), 'b', 380); S.cell('queue', im)
    im = grad(rgb('#f8d878'), rgb('#e88a3a')).resize((420, 600)); d = ImageDraw.Draw(im); d.ellipse((130, 60, 290, 220), fill=(255, 248, 210)); d.rounded_rectangle((150, 290, 270, 520), 18, fill=(250, 200, 30)); d.rectangle((165, 250, 255, 292), fill=(200, 80, 30)); text(d, (210, 400), '50', 90, (200, 80, 30), 'b', 100); text(d, (210, 560), 'קיץ מוגן', 70, (255, 255, 255), 'd', 380); S.cell('sun', im)
    im = grad(rgb('#e8f4ee'), rgb('#a8d8c0')).resize((420, 600)); d = ImageDraw.Draw(im); d.rectangle((180, 110, 240, 350), fill=rgb('#2a9a5a')); d.rectangle((90, 200, 330, 260), fill=rgb('#2a9a5a')); text(d, (210, 430), 'מודדים לחץ דם', 54, rgb('#1a5a3a'), 'd', 380); text(d, (210, 500), 'בלי תור, בלי תשלום', 38, rgb('#1a5a3a'), 'b', 360); S.cell('bp', im)
    im = Image.new('RGB', (300, 60), (250, 250, 250)); d = ImageDraw.Draw(im); [(d.rectangle((q * 50 + 3, 6, q * 50 + 46, 54), fill=(236, 244, 240)), text(d, (q * 50 + 25, 30), '%d.90' % rg.integers(9, 90), 18, (30, 90, 60), 'b', 40)) for q in range(6)]; S.cell('rail', im)
    im = Image.new('RGB', (200, 90), (246, 248, 250)); d = ImageDraw.Draw(im); d.rectangle((6, 6, 194, 84), outline=(190, 198, 204), width=3); d.rounded_rectangle((70, 50, 130, 64), 5, fill=(150, 158, 164)); text(d, (100, 28), 'א-ב', 28, (90, 98, 110), 'b'); S.cell('drawer', im); return S


def cafe_sheet():
    rg = np.random.default_rng(114); S = Sheet(); im = Image.new('RGB', (900, 640), (28, 30, 32)); d = ImageDraw.Draw(im); g = rgb('#e0b878'); text(d, (450, 56), 'התפריט שלנו', 76, g, 'd', 700); d.line((60, 108, 840, 108), fill=g, width=3)
    for q, (a_, b_) in enumerate((('אספרסו', '9'), ('הפוך קטן', '13'), ('הפוך גדול', '16'), ('אמריקנו', '12'), ('קפה קר', '18'), ('נענע עם לימון', '14'), ('קרואסון חמאה', '15'), ('קרואסון שקדים', '19'), ('כריך חלומי', '38'), ('שקשוקה', '54'), ('סלט הבית', '49'), ('עוגת גבינה', '34'))):
        X = 850 - 430 * (q // 6); Y = 160 + 78 * (q % 6); text(d, (X, Y), a_, 44, (244, 238, 224), 'b', 280, anchor='rm'); text(d, (X - 360, Y), b_, 46, g, 'b', 80, anchor='mm')
    S.cell('menu', im); S.row()
    for i, (nm, c, f) in enumerate((('בית קלייה', '#5a2a16', '#f0c860'), ('אתיופיה', '#c8553d', '#fff6e6'), ('תערובת הבית', '#20523c', '#f6f1df'), ('נטול', '#d8c6a6', '#4a2a18'))): S.cell('bag%d' % i, label(nm, c, f, rg, 200, 260, 'פולי קפה · 250 גרם', 'קלוי טרי'))
    for i in range(3): S.cell('pic%d' % i, photo(260, 340, rg, (('#e8c890', '#6a3a1a'), ('#a8c0b8', '#3a4a3a'), ('#e8d8c8', '#a85a3a'))[i]))
    return S


TOYS = [('כבאית', '#d8242c', 'car'), ('מכונית מרוץ', '#1f5ab8', 'car'), ('פאזל 100', '#3a9a5a', 'puz'), ('פאזל 500', '#7a4ab8', 'puz'), ('קוביות', '#f4b81e', 'blk'), ('בונים עיר', '#e8641e', 'blk'), ('בובת לילי', '#f08ab8', 'doll'), ('נסיכה', '#c88ae0', 'doll'), ('רובוט', '#3a4a5a', 'bot'), ('חללית', '#1a2a5a', 'bot'), ('סולמות', '#2a9ac8', 'game'), ('זוגות', '#f2d23c', 'game'), ('מי הגנב', '#5a2a4a', 'game'), ('לוטו חיות', '#8ac04a', 'game'), ('בצק צבעוני', '#f07a2a', 'blk'), ('צבעי מים', '#2ab8b0', 'puz'), ('דינוזאור', '#4a8a3a', 'bot'), ('רכבת', '#a83a2a', 'car')]


def toybox(nm, c, k, rg, w=220, h=170):
    c = rgb(c); im = grad(mix(c, (255, 255, 255), 0.2), mix(c, (0, 0, 0), 0.2)).resize((w, h)); d = ImageDraw.Draw(im); x, y = w * 0.5, h * 0.62; P = [(255, 214, 60), (232, 60, 60), (60, 140, 230), (80, 190, 90), (250, 250, 250)]; o = [q for q in P if sum(abs(a - b) for a, b in zip(q, c)) > 170]
    d.ellipse((w * .12, h * .30, w * .88, h * .96), fill=mix(c, (255, 255, 255), 0.55))
    if k == 'car': d.rounded_rectangle((x - 62, y - 14, x + 62, y + 20), 9, fill=o[0]); d.polygon([(x - 34, y - 14), (x - 20, y - 36), (x + 26, y - 36), (x + 42, y - 14)], fill=o[1]); [d.ellipse((x + s - 14, y + 8, x + s + 14, y + 36), fill=(30, 30, 34)) for s in (-36, 36)]
    elif k == 'puz': [d.rounded_rectangle((x - 50 + 34 * (q % 3), y - 34 + 34 * (q // 3), x - 20 + 34 * (q % 3), y - 4 + 34 * (q // 3)), 6, fill=o[q % len(o)]) for q in range(6)]; [d.ellipse((x - 26 + 34 * (q % 2), y - 28 + 34 * (q // 2), x - 10 + 34 * (q % 2), y - 12 + 34 * (q // 2)), fill=o[(q + 1) % len(o)]) for q in range(4)]
    elif k == 'blk': [d.rectangle((x - 54 + a * 28, y + 30 - b * 24, x - 28 + a * 28, y + 52 - b * 24), fill=o[(a * 2 + b) % len(o)]) for a in range(4) for b in range((2, 4, 3, 1)[a])]
    elif k == 'doll': d.polygon([(x, y - 14), (x - 36, y + 46), (x + 36, y + 46)], fill=o[0]); d.ellipse((x - 26, y - 56, x + 26, y - 2), fill=(120, 70, 30)); d.ellipse((x - 18, y - 46, x + 18, y - 6), fill=(238, 196, 160)); [d.ellipse((x + s * 8 - 3, y - 30, x + s * 8 + 3, y - 24), fill=(30, 30, 30)) for s in (-1, 1)]
    elif k == 'bot': d.rounded_rectangle((x - 26, y - 12, x + 26, y + 30), 5, fill=o[0]); d.rounded_rectangle((x - 18, y - 44, x + 18, y - 16), 6, fill=o[1]); [d.ellipse((x + s * 8 - 5, y - 36, x + s * 8 + 5, y - 26), fill=(255, 255, 255)) for s in (-1, 1)]; [d.rectangle((x + s * 38 - 7, y - 8, x + s * 38 + 7, y + 22), fill=o[1]) for s in (-1, 1)]; [d.rectangle((x + s * 14 - 8, y + 30, x + s * 14 + 8, y + 50), fill=o[1]) for s in (-1, 1)]
    else: [d.rounded_rectangle((x - 60 + q * 30, y - 24 + 9 * (q % 2), x - 34 + q * 30, y + 30 + 9 * (q % 2)), 5, fill=(250, 248, 240), outline=o[q % len(o)], width=5) for q in range(4)]
    d.rounded_rectangle((8, 6, w - 8, h * 0.27), 9, fill=(255, 255, 255)); text(d, (w / 2, h * 0.165), nm, int(h * 0.19), c if sum(c) < 520 else (60, 40, 30), 'd', w * 0.86); d.ellipse((w - 46, h - 44, w - 8, h - 6), fill=(255, 230, 40)); text(d, (w - 27, h - 25), '%d+' % rg.integers(3, 9), 20, (180, 20, 20), 'b'); return im


def toy_sheet():
    rg = np.random.default_rng(115); S = Sheet()
    for i, t in enumerate(TOYS): S.cell('t%d' % i, toybox(*t, rg))
    S.row()
    for i, (a, b) in enumerate((('#d8242c', '#f4f0e4'), ('#1f5ab8', '#f4c81e'), ('#3a9a5a', '#f4f0e4'), ('#e8641e', '#2a9ac8'))):          # (a ball's stripes)
        im = Image.new('RGB', (240, 120), rgb(a)); d = ImageDraw.Draw(im); [d.rectangle((q * 40, 0, q * 40 + 19, 120), fill=rgb(b)) for q in range(6)]; d.rectangle((0, 0, 240, 8), fill=(250, 250, 250)); d.rectangle((0, 112, 240, 120), fill=(250, 250, 250)); S.cell('ball%d' % i, im)
    for i, c in enumerate(('#a8743a', '#d8b080', '#8a8f98', '#e8a8b8', '#f0ece2', '#5a3a24')):             # (fur)
        a = np.zeros((150, 150, 3), np.float32) + rgb(c); n = rg.random((150, 150)); n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9)), np.float32) / 255; a *= (0.62 + 0.76 * n)[..., None]; S.cell('fur%d' % i, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    S.row(); im = Image.new('RGB', (700, 420), rgb('#8fd0ec')); d = ImageDraw.Draw(im); d.ellipse((-120, 250, 460, 620), fill=rgb('#7ac05a')); d.ellipse((300, 280, 900, 640), fill=rgb('#5aa848')); d.ellipse((560, 30, 650, 120), fill=rgb('#ffd83a'))
    for q, c in enumerate(('#e83a3a', '#f4b81e', '#7a4ab8')): x = 110 + q * 90; y = 90 + 26 * (q % 2); d.ellipse((x - 38, y - 46, x + 38, y + 40), fill=rgb(c)); d.line((x, y + 40, 200, 280), fill=(250, 250, 250), width=2)
    text(d, (380, 360), 'בואו לשחק', 90, (255, 255, 255), 'd', 560); S.cell('mural', im)
    for i, (t, c) in enumerate((('משחקי קופסה', '#7a4ab8'), ('בובות', '#e85a9a'), ('כלי רכב', '#1f5ab8'), ('יצירה', '#e8641e'))): im = Image.new('RGB', (460, 80), rgb(c)); d = ImageDraw.Draw(im); text(d, (230, 41), t, 60, (255, 255, 255), 'd', 420); S.cell('hd%d' % i, im)
    im = Image.new('RGB', (120, 120), rgb('#e8b060')); d = ImageDraw.Draw(im); d.rectangle((8, 8, 112, 112), outline=(180, 110, 50), width=8); text(d, (60, 62), 'א', 90, (200, 50, 40), 'd'); S.cell('block', im); return S


def phone_sheet():
    rg = np.random.default_rng(116); S = Sheet()
    for i in range(12):           # (cases)
        c = rgb(('#1c1c1f', '#d8242c', '#1f5ab8', '#f08ab8', '#e8e4da', '#2a8a6a', '#f4b81e', '#7a4ab8', '#8a5a3a', '#a8b8c0', '#e8641e', '#3a3a4a')[i]); im = Image.new('RGB', (110, 200), c); d = ImageDraw.Draw(im); e = mix(c, (255, 255, 255), 0.35); d.rounded_rectangle((3, 3, 106, 196), 16, outline=mix(c, (0, 0, 0), 0.3), width=4); d.rounded_rectangle((12, 12, 50, 52), 9, fill=(20, 20, 24)); d.ellipse((17, 17, 30, 30), fill=(60, 66, 80)); d.ellipse((32, 32, 45, 45), fill=(60, 66, 80))
        if i % 3 == 0: [d.line((0, 70 + q * 22, 110, 110 + q * 22), fill=e, width=6) for q in range(5)]
        elif i % 3 == 1: [d.ellipse((X - 16, Y - 16, X + 16, Y + 16), outline=e, width=3) for X, Y in rg.uniform((10, 70), (100, 190), (7, 2))]
        S.cell('case%d' % i, im)
    S.row()
    for i, (n_, c, f) in enumerate((('מטען מהיר', '#f4f6f8', '#1f5ab8'), ('כבל 2 מ׳', '#e8641e', '#ffffff'), ('אוזניות', '#1c1c1f', '#7fd3e6'), ('סוללה ניידת', '#2a8a6a', '#ffffff'), ('מגן מסך', '#d8ecf4', '#1a3a5a'), ('מעמד לרכב', '#3a3a4a', '#f4b81e'), ('רמקול', '#7a4ab8', '#ffffff'), ('שעון חכם', '#f4f4f2', '#1c1c1f'))): S.cell('ac%d' % i, label(n_, c, f, rg, 170, 220, 'שנה אחריות', 'חשמל טוב'))
    S.row()
    for i, (t, s_, bg, fg) in enumerate((('תיקון מסך', 'תוך 30 דקות', '#d8242c', '#ffffff'), ('קונים ישן', 'משלמים במקום', '#f4c81e', '#1c1c1f'), ('חבילת גלישה', 'בלי התחייבות', '#1f5ab8', '#ffffff'))): S.cell('ad%d' % i, poster_(440, 300, t, s_, bg, fg))
    im = Image.new('RGB', (420, 280), rgb('#2a6a8a')); d = ImageDraw.Draw(im); [d.line((q * 30, 0, q * 30, 280), fill=(70, 140, 170)) for q in range(15)]; [d.line((0, q * 30, 420, q * 30), fill=(70, 140, 170)) for q in range(10)]; S.cell('mat', im); return S


def optic_sheet():
    rg = np.random.default_rng(117); S = Sheet(); im = Image.new('RGB', (420, 620), (252, 252, 250)); d = ImageDraw.Draw(im); y = 60
    for r_, (t, px) in enumerate((('ש', 150), ('ב מ', 104), ('ל ק ר', 78), ('ח ת נ ה', 58), ('ד פ ס ע ג', 42), ('א ט ק ב ל מ', 30), ('ר ש ה נ ת ח צ', 22))): text(d, (210, y + px * 0.35), t, px, (18, 18, 20), 'b', 390); y += px * 0.86 + 18
    S.cell('chart', im)
    for i, (bg, c, c2) in enumerate((('#d8d0c4', '#f4f0e8', '#c8b090'), ('#a8c0c8', '#1c1c1f', '#3a4a5a'))):
        im = person(420, 620, i + 1, bg, c, c2); im = im.crop((60, 30, 360, 330)).resize((520, 520), Image.LANCZOS); d = ImageDraw.Draw(im); x0 = 272 if i else 240; x = 260 + (26 if (i + 1) % 2 == 0 else -26) * 0.9; y = 180
        for s_ in (-1, 1): d.rounded_rectangle((x + s_ * 34 - 28, y - 20, x + s_ * 34 + 28, y + 20), 14, fill=(24, 24, 28) if i else (200, 214, 220), outline=(24, 20, 18), width=6)
        d.line((x - 8, y - 6, x + 8, y - 6), fill=(24, 20, 18), width=6); text(d, (260, 470), ('רואים את ההבדל', 'שמש בסטייל')[i], 56, (255, 255, 255), 'd', 480); S.cell('look%d' % i, im)
    S.row()
    for i, c in enumerate(('#1f2a4a', '#5a1f2a', '#e8dcc8', '#1c1c1f')):               # (velvet)
        a = np.zeros((140, 140, 3), np.float32) + rgb(c); a *= (0.86 + 0.28 * rg.random((140, 140, 1))); S.cell('vel%d' % i, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    for i, (t, s_, bg, fg) in enumerate((('בדיקת ראייה', 'חינם בקניית משקפיים', '#1f5a6a', '#ffffff'), ('חריטה במקום', 'על כל טבעת', '#5a1f2a', '#f0d8a0'))): S.cell('ad%d' % i, poster_(460, 280, t, s_, bg, fg))
    for i in range(3):                # (a watch's face)
        im = Image.new('RGB', (128, 128), (20, 22, 26)); d = ImageDraw.Draw(im); d.ellipse((4, 4, 124, 124), fill=((246, 246, 244), (22, 30, 60), (244, 232, 206))[i]); f = ((30, 30, 30), (240, 240, 240), (60, 40, 20))[i]; [d.line((64 + 50 * math.sin(q * math.pi / 6), 64 - 50 * math.cos(q * math.pi / 6), 64 + 42 * math.sin(q * math.pi / 6), 64 - 42 * math.cos(q * math.pi / 6)), fill=f, width=4) for q in range(12)]; d.line((64, 64, 36, 48), fill=f, width=6); d.line((64, 64, 90, 34), fill=f, width=4); S.cell('dial%d' % i, im)
    return S


HOUSE = [('סיר נירוסטה', '#1f3a5f', 'pot'), ('מחבת', '#c8242c', 'pan'), ('קומקום', '#2d6e78', 'ket'), ('טוסטר', '#e8641e', 'ket'), ('כוסות x6', '#8a3a5a', 'glass'), ('סט צלחות', '#3a5a3a', 'pan'), ('בלנדר', '#1c1c1f', 'ket'), ('מסננת', '#f4b81e', 'pot'), ('קופסאות', '#2a9ac8', 'glass'), ('מאוורר', '#7a8a9a', 'pan'), ('נורה חמה', '#f2c230', 'glass'), ('תבנית', '#5a3a28', 'pan')]


def housebox(nm, c, k, rg, w=220, h=200):
    c = rgb(c); im = Image.new('RGB', (w, h), (246, 244, 238)); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, h * 0.30), fill=c); d.rectangle((0, h * 0.92, w, h), fill=c); text(d, (w / 2, h * 0.155), nm, int(h * 0.19), (255, 255, 255) if sum(c) < 560 else (40, 30, 20), 'd', w * 0.88); x, y = w / 2, h * 0.64; m = (168, 174, 180)
    if k == 'pot': d.rounded_rectangle((x - 48, y - 20, x + 48, y + 36), 10, fill=m); d.ellipse((x - 50, y - 32, x + 50, y - 8), fill=(206, 210, 214)); d.ellipse((x - 8, y - 42, x + 8, y - 28), fill=(40, 40, 44)); [d.rectangle((x + s * 58 - 10, y - 8, x + s * 58 + 10, y), fill=(40, 40, 44)) for s in (-1, 1)]
    elif k == 'pan': d.ellipse((x - 62, y - 34, x + 34, y + 38), fill=(60, 62, 68)); d.ellipse((x - 50, y - 26, x + 22, y + 28), fill=(96, 100, 108)); d.rounded_rectangle((x + 28, y - 6, x + 92, y + 8), 6, fill=(30, 30, 32))
    elif k == 'ket': d.polygon([(x - 30, y - 38), (x + 26, y - 38), (x + 38, y + 38), (x - 40, y + 38)], fill=m); d.arc((x + 14, y - 34, x + 66, y + 34), 270, 90, fill=(40, 40, 44), width=9); d.rectangle((x - 30, y - 46, x + 26, y - 36), fill=(40, 40, 44))
    else: [d.polygon([(x - 60 + q * 40, y - 30), (x - 30 + q * 40, y - 30), (x - 34 + q * 40, y + 34), (x - 56 + q * 40, y + 34)], fill=(176, 206, 216), outline=(120, 160, 176)) for q in range(3)]
    d.rounded_rectangle((8, h * 0.76, 66, h * 0.90), 6, fill=(255, 226, 40)); text(d, (37, h * 0.83), '%d.90' % rg.integers(19, 190), 21, (180, 20, 20), 'b', 54); return im


def house_sheet():
    rg = np.random.default_rng(118); S = Sheet()
    for i, t in enumerate(HOUSE): S.cell('h%d' % i, housebox(*t, rg))
    S.row()
    for i, (c, k) in enumerate((('#f4f2ec', 'r'), ('#e8eef0', 'b'), ('#f2e8d4', 'f'), ('#2d6e78', 'p'), ('#c8553d', 'p'), ('#f4f4f2', 'd'))):            # (plates, seen from above)
        im = Image.new('RGB', (200, 200), rgb(c)); d = ImageDraw.Draw(im); f = rgb(('#c8242c', '#1f4e8a', '#5a7a3a', '#e8f0ee', '#f4d8c0', '#1f3a5f')[i])
        for r_ in ((94, 88) if k in 'rbd' else (92,)): d.ellipse((100 - r_, 100 - r_, 100 + r_, 100 + r_), outline=f, width=3)
        if k in 'fd': [d.ellipse((100 + 74 * math.cos(q * 0.524) - 7, 100 + 74 * math.sin(q * 0.524) - 7, 100 + 74 * math.cos(q * 0.524) + 7, 100 + 74 * math.sin(q * 0.524) + 7), fill=f) for q in range(12)]
        d.ellipse((44, 44, 156, 156), outline=mix(rgb(c), (0, 0, 0), 0.18), width=2); S.cell('pl%d' % i, im)
    for i, (c, c2) in enumerate((('#e8e4da', '#3f8a9a'), ('#c8553d', '#f4e8d8'), ('#8aa88a', '#f4f0e4'), ('#e8c04a', '#ffffff'))):               # (towels)
        a = np.zeros((160, 160, 3), np.float32) + rgb(c); y = np.arange(160); a[(y % 40) < 9] = rgb(c2); a *= (0.86 + 0.24 * rg.random((160, 160, 1))); S.cell('tw%d' % i, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    im = Image.new('RGB', (300, 60), (250, 236, 60)); d = ImageDraw.Draw(im); [(d.rectangle((q * 50 + 3, 6, q * 50 + 46, 54), fill=(255, 255, 255)), text(d, (q * 50 + 25, 30), '%d.90' % rg.integers(5, 99), 20, (190, 20, 20), 'b', 40)) for q in range(6)]; S.cell('rail', im); S.row()
    S.cell('ten', poster_(420, 260, 'הכול ב-10', 'על כל הסל הזה', '#f4c81e', '#c81d1d')); S.cell('sale', poster_(420, 260, 'מבצע', 'שני סירים במחיר אחד', '#c8242c', '#ffffff')); return S


if __name__ == '__main__':
    import sys, os, goods
    F = os.path.expanduser('~/.cache/sunset-bay/fonts/'); goods.PATH.update(h=F + 'amatic.ttf', b=F + 'rubik.ttf', d=F + 'secular.ttf')
    for n, f in ((111, clothes_sheet), (112, shoe_sheet), (113, pharm_sheet), (114, cafe_sheet), (115, toy_sheet), (116, phone_sheet), (117, optic_sheet), (118, house_sheet)): f().im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(sys.argv[1], 'sheet_%d.jpg' % n), quality=88); print(n)

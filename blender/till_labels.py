"""The till's printed things, added to the shops' label atlas (city/assets/tex/labels.jpg / labels.json) in the strip
below what shop_labels.js uses, so nothing already in it moves: the dollar note (city/assets/tex/dollar.jpg) and its
stack's edge, the keys' tops with their legends, the cashier's screen, the receipt, the pole display's line, the card
terminal's screen, and two surfaces (black and dark plastic, a fine grain).

    python3 blender/till_labels.py        (Pillow; run it again after shop_labels.js, then bake the till's modules)
"""
import json, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, '..', 'city', 'assets', 'tex')
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FM = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
PAD = 4                     # (each design's edge pixels repeated round it: no bleeding at the smaller mip levels)
Y0 = 1600

J = json.load(open(os.path.join(TEX, 'labels.json')))
atlas = Image.open(os.path.join(TEX, 'labels.jpg')).convert('RGB')
AW, AH = atlas.size
assert J['used'][1] < Y0, 'the atlas has grown into the till strip'
for k in [k for k in J['items'] if k.startswith('till:') or k.startswith('shop:')]:
    del J['items'][k]
atlas.paste((40, 40, 40), (0, Y0 - PAD, AW, AH))

cur = [PAD, Y0, 0]          # x, y, the row's height


def put(name, im):
    w, h = im.size
    if cur[0] + w + PAD > AW:
        cur[0], cur[1], cur[2] = PAD, cur[1] + cur[2] + 2 * PAD, 0
    x, y = cur[0], cur[1]
    assert y + h + PAD <= AH, 'the till strip is full'
    big = Image.new('RGB', (w + 2 * PAD, h + 2 * PAD))
    big.paste(im.resize((w + 2 * PAD, h + 2 * PAD)), (0, 0))      # (the edges, smeared out)
    big.paste(im, (PAD, PAD))
    atlas.paste(big, (x - PAD, y - PAD))
    J['items'][name] = [x, y, w, h]
    cur[0] += w + 2 * PAD
    cur[2] = max(cur[2], h)


def heb(s):
    """Hebrew as it is (this Pillow lays text out with raqm: right to left by itself)."""
    from PIL import features
    return s if features.check('raqm') else s[::-1]


def font(f, s):
    return ImageFont.truetype(f, s)


rnd = random.Random(5)

# ---- the dollar, and the edge of a stack of them
dollar = Image.open(os.path.join(TEX, 'dollar.jpg')).convert('RGB')
put('till:dollar', dollar.resize((464, 200), Image.LANCZOS))
edge = Image.new('RGB', (128, 32), (226, 228, 214))
d = ImageDraw.Draw(edge)
for y in range(0, 32, 2):
    c = rnd.randint(196, 236)
    d.line((0, y, 127, y), fill=(c - 6, c, c - 14))
put('till:noteedge', edge)

# ---- plastic: black and dark, a fine grain round the swatches' colours
for name, base in (('plastic', (22, 23, 28)), ('plasticd', (60, 60, 68))):
    im = Image.new('RGB', (128, 128), base)
    px = im.load()
    for y in range(128):
        for x in range(128):
            n = rnd.gauss(0, 3.2)
            px[x, y] = tuple(max(0, min(255, int(c + n))) for c in base)
    put('till:' + name, im.filter(ImageFilter.GaussianBlur(0.6)))

# ---- the cashier's screen (3 : 2): the sale's lines, a keypad, the total
im = Image.new('RGB', (384, 256), (14, 34, 52))
d = ImageDraw.Draw(im)
d.rectangle((0, 0, 383, 26), fill=(22, 52, 112))
d.text((10, 13), 'POS 01', font=font(FB, 15), fill=(230, 240, 255), anchor='lm')
d.text((374, 13), '14:35', font=font(FB, 15), fill=(230, 240, 255), anchor='rm')
items = [('2', heb('חלב 3%'), '13.80'), ('1', heb('לחם אחיד'), '7.90'), ('1', heb('קפה שחור'), '16.90'),
         ('3', heb('מים 1.5 ל'), '10.50'), ('1', heb('שוקולד'), '5.90'), ('2', heb('לחמנייה'), '4.00')]
fl = font(FR, 15)
for i, (q, n, p) in enumerate(items):
    y = 42 + i * 24
    d.text((12, y), p, font=fl, fill=(236, 242, 248), anchor='lm')
    d.text((210, y), n, font=fl, fill=(236, 242, 248), anchor='rm')
    d.text((228, y), q + 'x', font=fl, fill=(150, 190, 220), anchor='rm')
    d.line((10, y + 12, 232, y + 12), fill=(36, 62, 84))
d.rectangle((244, 34, 376, 200), fill=(120, 124, 134))
for i in range(3):
    for j in range(3):
        x, y = 250 + i * 42, 40 + j * 40
        d.rounded_rectangle((x, y, x + 36, y + 34), radius=5, fill=(150, 210, 240) if j else (150, 226, 170))
        d.text((x + 18, y + 17), str(7 - 3 * j + i), font=font(FB, 16), fill=(20, 30, 40), anchor='mm')
d.rounded_rectangle((250, 162, 370, 196), radius=5, fill=(60, 170, 80))
d.text((310, 179), heb('תשלום'), font=font(FB, 17), fill=(255, 255, 255), anchor='mm')
d.rectangle((10, 206, 376, 248), fill=(22, 52, 112))
d.text((20, 227), '59.00', font=font(FB, 26), fill=(255, 255, 255), anchor='lm')
d.text((366, 227), heb('לתשלום:'), font=font(FB, 20), fill=(200, 220, 255), anchor='rm')
put('till:screen', im)

# ---- the receipt (its paper, printed: read from the top, the shop's name first)
im = Image.new('RGB', (128, 384), (246, 244, 238))
d = ImageDraw.Draw(im)
fs, fb = font(FR, 10), font(FB, 12)
d.text((64, 14), heb('מכולת השכונה'), font=fb, fill=(40, 40, 40), anchor='mm')
d.text((64, 30), '13/12  14:35', font=fs, fill=(70, 70, 70), anchor='mm')
d.line((6, 40, 122, 40), fill=(120, 120, 120))
for i, (q, n, p) in enumerate(items):
    y = 52 + i * 16
    d.text((8, y), p, font=fs, fill=(50, 50, 50), anchor='lm')
    d.text((120, y), n, font=fs, fill=(50, 50, 50), anchor='rm')
d.line((6, 152, 122, 152), fill=(120, 120, 120))
d.text((8, 166), '59.00', font=fb, fill=(30, 30, 30), anchor='lm')
d.text((120, 166), heb('סה"כ'), font=fb, fill=(30, 30, 30), anchor='rm')
for i in range(26):                                  # (the bar code)
    w = rnd.choice((1, 1, 2, 3))
    d.rectangle((20 + i * 3.4, 186, 20 + i * 3.4 + w, 214), fill=(30, 30, 30))
d.text((64, 232), heb('תודה ולהתראות'), font=fs, fill=(70, 70, 70), anchor='mm')
put('till:receipt', im.resize((96, 288), Image.LANCZOS))

# ---- the pole display: a dot-matrix line and the price (green on black)
im = Image.new('RGB', (512, 132), (6, 14, 12))
d = ImageDraw.Draw(im)
fm = font(FM, 38)
def dots(text, y, col):
    t = Image.new('L', (512, 60), 0)
    ImageDraw.Draw(t).text((256, 30), text, font=fm, fill=255, anchor='mm')
    t = t.resize((128, 15), Image.BILINEAR)           # (to the matrix's dots, then each dot drawn)
    for j in range(15):
        for i in range(128):
            v = t.getpixel((i, j))
            if v > 70:
                d.ellipse((i * 4, y + j * 4, i * 4 + 3, y + j * 4 + 3), fill=col)
dots('TOTAL', 2, (120, 255, 190))
dots('$ 59.00', 68, (120, 255, 190))
put('till:vfd', im)

# ---- the card terminal's screen
im = Image.new('RGB', (128, 112), (20, 40, 58))
d = ImageDraw.Draw(im)
d.text((64, 26), '59.00', font=font(FB, 24), fill=(255, 255, 255), anchor='mm')
d.text((64, 58), heb('הכנס כרטיס'), font=font(FB, 15), fill=(200, 230, 255), anchor='mm')
d.rounded_rectangle((44, 74, 84, 104), radius=4, outline=(200, 230, 255), width=2)
d.rectangle((50, 84, 62, 94), fill=(230, 200, 90))
put('till:card', im)

# ---- the keys' tops (each 64 px, the wide ones 128): the cap's colour, a soft dish, the legend
CAP = {'sky': (134, 196, 236), 'mint': (152, 222, 170), 'lemon': (246, 222, 92), 'coral': (244, 140, 120),
       'midgrey': (124, 127, 136), 'offwhite': (236, 233, 226), 'green': (60, 170, 80), 'red': (214, 52, 48),
       'orange': (240, 140, 40), 'blue': (40, 100, 200)}


def keycap(col, text, w=48, h=48, size=17, sub=None):
    c = CAP[col]
    im = Image.new('RGB', (w, h), c)
    d = ImageDraw.Draw(im)
    for i in range(6):                              # (the dish: a little darker to the rim)
        k = 1 - 0.025 * (6 - i)
        d.rounded_rectangle((i, i, w - 1 - i, h - 1 - i), radius=8, outline=tuple(int(v * k) for v in c))
    ink = (30, 30, 34) if sum(c) > 380 else (248, 248, 248)
    def fit(fn, sz, t, room):
        while sz > 7 and font(fn, sz).getlength(t) > room:
            sz -= 1
        return font(fn, sz)
    f = fit(FB, size, text, w - 12)
    if sub:                                         # (a department key: its paper insert, two lines)
        d.rectangle((6, 7, w - 7, h - 8), fill=tuple(min(255, int(v * 0.55 + 255 * 0.45)) for v in c))
        f1, f2 = fit(FB, 12, text, w - 14), font(FR, 9)
        d.text((w / 2, h / 2 - 6), text, font=f1, fill=ink, anchor='mm')
        d.text((w / 2, h / 2 + 8), sub, font=f2, fill=ink, anchor='mm')
    else:
        d.text((w / 2, h / 2), text, font=f, fill=ink, anchor='mm')
    return im


DEPT = ['חלב', 'לחם', 'ביצים', 'גבינה', 'ירקות', 'פירות', 'שתייה', 'מים', 'מיץ', 'קפה', 'תה', 'סוכר',
        'אורז', 'פסטה', 'שימורים', 'שמן', 'תבלין', 'חטיף', 'שוקולד', 'ממתק', 'גלידה', 'קפוא', 'בשר', 'עוף',
        'דגים', 'מאפה', 'עוגה', 'סלט', 'חומוס', 'טחינה', 'פיתה', 'עיתון', 'סיגריה', 'מצית', 'סוללה', 'ניקוי',
        'נייר', 'שקית', 'כללי', 'פיקדון', 'הנחה', 'שונות']
COLS = ['sky', 'sky', 'mint', 'mint', 'lemon', 'coral']
for c in range(6):
    for r in range(7):
        i = c * 7 + r
        put('till:key_d%d' % i, keycap(COLS[c], heb(DEPT[i]), sub='%d' % (i + 1)))
for t in ['7', '8', '9', '4', '5', '6', '1', '2', '3', '0', '00', '.']:
    put('till:key_n' + ('dot' if t == '.' else t), keycap('offwhite', t, size=22))
for t in ['QTY', 'X', 'PLU', 'SUB', '%', 'RTN', 'NS', 'CARD']:
    put('till:key_f' + t.replace('%', 'pct'), keycap('midgrey', t, size=14 if len(t) > 2 else 20))
put('till:key_void', keycap('red', 'VOID', size=13))
put('till:key_clr', keycap('orange', 'CLR', size=15))
put('till:key_total', keycap('green', 'TOTAL', w=96, size=20))
put('till:key_cash', keycap('blue', 'CASH', h=96, size=14))


# ---- the bigger shops' signs (shop:*): the aisles' hanging boards, the way out, the door mat, a wall clock
def board(text, col, w=280, h=72, num=None):
    im = Image.new('RGB', (w, h), col)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), outline=(255, 255, 255), width=3)
    x1 = w - 8
    if num is not None:                              # (the aisle's number in a white disc, at the right: read first)
        d.ellipse((w - 62, 10, w - 10, 62), fill=(255, 255, 255))
        d.text((w - 36, 36), str(num), font=font(FB, 30), fill=col, anchor='mm')
        x1 = w - 68
    f = font(FB, 30)
    t = heb(text)
    while d.textlength(t, font=f) > x1 - 12 and f.size > 14:
        f = font(FB, f.size - 2)
    d.text(((x1 + 8) / 2, h / 2), t, font=f, fill=(255, 255, 255), anchor='mm')
    return im


for i, (k, t, c) in enumerate((('dry', 'מזון יבש', (31, 95, 153)), ('snack', 'חטיפים ומתוקים', (196, 96, 24)),
                               ('clean', 'ניקיון ופארם', (22, 128, 120)), ('dairy', 'מוצרי חלב', (52, 132, 196)),
                               ('drinks', 'משקאות', (176, 40, 44)), ('house', 'כלי בית', (110, 70, 140)))):
    put('shop:aisle_' + k, board(t, c, num=i + 1))
im = board('יציאה', (24, 140, 70), w=200, h=72)
d = ImageDraw.Draw(im)
d.polygon(((14, 36), (34, 18), (34, 28), (52, 28), (52, 44), (34, 44), (34, 54)), fill=(255, 255, 255))   # (an arrow out)
put('shop:exit', im)
im = Image.new('RGB', (256, 128), (52, 54, 58))       # the door mat: a ribbed rubber mat, its border, a welcome
d = ImageDraw.Draw(im)
for y in range(8, 120, 4):
    d.line((8, y, 247, y), fill=(40, 42, 46), width=2)
d.rectangle((0, 0, 255, 127), outline=(30, 31, 34), width=8)
d.text((128, 64), heb('ברוכים הבאים'), font=font(FB, 30), fill=(150, 152, 156), anchor='mm')
put('shop:mat', im)
im = Image.new('RGB', (128, 128), (235, 235, 230))    # the clock's face: the hour marks, the hands at ten past ten
d = ImageDraw.Draw(im)
d.ellipse((2, 2, 125, 125), outline=(30, 30, 30), width=6)
import math as _m
for h in range(12):
    a = h / 12 * 2 * _m.pi
    r0 = 46 if h % 3 else 40
    d.line((64 + r0 * _m.sin(a), 64 - r0 * _m.cos(a), 64 + 54 * _m.sin(a), 64 - 54 * _m.cos(a)), fill=(20, 20, 20), width=4 if h % 3 == 0 else 2)
for a, L, wd in ((10 / 12 * 2 * _m.pi + 10 / 60 / 12 * 2 * _m.pi, 30, 6), (10 / 60 * 2 * _m.pi, 44, 4)):
    d.line((64, 64, 64 + L * _m.sin(a), 64 - L * _m.cos(a)), fill=(20, 20, 20), width=wd)
d.line((64, 64, 64 + 48 * _m.sin(4.4), 64 - 48 * _m.cos(4.4)), fill=(200, 30, 30), width=2)
d.ellipse((59, 59, 69, 69), fill=(20, 20, 20))
put('shop:clock', im)


J['used_till'] = [AW, cur[1] + cur[2] + PAD]
atlas.save(os.path.join(TEX, 'labels.jpg'), quality=92)
json.dump(J, open(os.path.join(TEX, 'labels.json'), 'w'), separators=(',', ':'))
print('till strip: %d items, to y %d of %d' % (sum(1 for k in J['items'] if k.startswith('till:') or k.startswith('shop:')), J['used_till'][1], AH))

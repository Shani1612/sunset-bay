"""The signs' sheet: names made up for the game (no real shops), drawn once each; put() lays one on a wall."""
import math, os
from PIL import Image, ImageDraw, ImageFont
F = os.path.expanduser('~/.cache/sunset-bay/fonts/'); W = 2048; H = 5120
def heb(s): return ' '.join((w[::-1] if any('\u0590' <= c <= '\u05ff' for c in w) else w) for w in s.split(' ')[::-1]) if any('\u0590' <= c <= '\u05ff' for c in s) else s
SHOPS = [('כותנה ולבן', '#f4f2ec', '#141414'), ('NOVELLA', '#efe9dc', '#101113'), ('סניקר סטריט', '#ffffff', '#1b1b1d'), ('פשתן', '#e8d9b8', '#20211f'), ('ORBITA', '#ffffff', '#0e1a2a'), ('מסגרת טובה', '#ffffff', '#18191b'), ('קפה התחנה', '#f3c969', '#15120f'), ('BRISA', '#ffffff', '#171717'), ('ספרים בפינה', '#ffffff', '#1c5b3a'),
         ('מתנות ועוד', '#ffffff', '#7a1f4b'), ('LUMO', '#ffd34d', '#151515'), ('גלידת השדרה', '#ffffff', '#c2416b'), ('דלי טרי', '#ffffff', '#2f7a35'), ('סטודיו אור', '#fff3d0', '#151515'), ('KIDO', '#ffffff', '#1f6fb2'), ('נעלי הצומת', '#ffffff', '#161616'), ('תיקים', '#e9c9a0', '#141210'), ('PARFUM 11', '#e7d9c0', '#121212')]


# (the mall's own shops, by what they sell; TYPE[i] is what shop i sells)
MORE = dict(clothes='אלמה|טוויל|NORTA|חולצה וחצי|VELUNA|דנים 42|קפלים|MODERA|ארון פתוח|STILLA|כפתור|LINARO|שמלה בכחול|FIBRA|סריג|חליפות הכיכר|OVERLO|מעיל גשם|KORDA|גרב אחת|בד ומידה|TRAMELLO|חוט ומחט|VESTORA', kids='קטנטנים|פיצפון|MINILU|צעד קטן|BIMBOLO|תינוק בעגלה|ילדי השמש|PUPINO',
            shoes='צעד ראשון|SOLENA|עקב ואצבע|נעל בית|PASSERO|שרוך|RUNETTO|סנדל ים', bags='ידית|TASCORA|תיק צד|מזוודה קלה|BORSELLA|ארנק', jewel='נצנוץ|AURELLA|טבעת ויהלום|כסף טהור|GEMMORA|ענבל ותליון|חרוז|שעון חול|PERLINA', sport='קו הזינוק|SPRINTO|אלוף השכונה|מגרש ביתי|ATLETO|גלשן ורוח|אוהל ותרמיל|YOGALIA',
            beauty='גוון|VELMEA|סבון ושמן|ROSSELLA|לק ועוד|קרם ושמש|BELLIVA|תמרוקי הים', kitchen='סיר וכף|מטבח קטן|PANNETTA|צלחת עמוקה|כוסות וספלים|CUCINELA|קרש חיתוך|אפייה ביתית', perfume='ניחוח|NOTTE 7|בושם ופרח|ESSENZA BLU', optics='עין טובה|VISORA|משקפיים ועוד|OCCHIALE|מבט חדש',
            phones='מסך ועוד|GADGETO|כיסוי ומטען|PIXELLO|אוזנייה|פינה דיגיטלית', toys='קוביה|ארץ הבובות|GIOKO|פאזל|דובון|המשחקייה', books='דף ועט|הפרק הבא|LIBRETTO|מחברת|עפרון צהוב', gifts='כרית ונר|בית חם|CASALINA|אגרטל|מצעים ומגבות|NIDO BELLO|שטיח קטן', deli='תבלין ודבש|יין וגבינה|DOLCETTA|פיצוחי הכיכר', cafe='קפה פינתי|קפה ויטרינה|MOKARINO|קפה של בוקר|קפה מעקה')
TYPE = ['clothes', 'clothes', 'shoes', 'clothes', 'phones', 'optics', 'cafe', 'clothes', 'books', 'gifts', 'clothes', 'cafe', 'deli', 'gifts', 'toys', 'shoes', 'bags', 'perfume']; COL = [('#ffffff', '#17181a'), ('#1c1c1c', '#f1ece1'), ('#f3e3c2', '#20342c'), ('#ffffff', '#8c2f39'), ('#ffe9c9', '#24364a'), ('#2b2420', '#e3c9a8'), ('#ffffff', '#3f6f73'), ('#f7f2e8', '#5a4632'), ('#22303c', '#cfe0e2'), ('#ffffff', '#b5562f'), ('#f2d27a', '#141414'), ('#ffffff', '#5d4a7a'), ('#3b2b2b', '#f0cfc9')]
N0 = len(SHOPS)
for i_, (_, t_, n_) in enumerate(sorted(((j + .5) / len(v.split('|')), t, n) for t, v in MORE.items() for j, n in enumerate(v.split('|')))): SHOPS.append((n_, *COL[i_ * 5 % 13])); TYPE.append(t_)

class Signs:
    def __init__(self):
        self.im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im); self.R = {}; self.x = self.y = self.h = 0
        for i, (t, c, b) in enumerate(SHOPS[:N0]): self.board(f's{i}', t, c, b, 'rubik' if i % 3 else 'secular', 500, 92)
        for n in range(1, 8): self.gate(n, 'A' if n in (1, 3, 5, 7) else 'B')
        self.text('cin_he', 'קולנוע הצומת', '#d3261f', 'amatic', 190, 5); self.text('cin_en', 'CINEMA JUNCTION', '#d3261f', 'amatic', 190, 5); self.heart()
        self.text('fash', 'MARENA', '#e8e8e6', 'secular', 150); self.text('pharm', 'בית מרקחת השדרה', '#2b3f8c', 'rubik', 90); self.text('pharmB', 'בית מרקחת  PHARMACY', '#4a2a8a', 'rubik', 90)
        for k, t in (('h42', '4.2'), ('h53', '5.3')): self.board(k, t, '#111', '#f4f4f2', 'rubik', 96, 84, ring='#c22')
        self.board('park', 'P', '#fff', '#1b57b0', 'rubik', 110, 110); self.board('parkt', 'חניון תת-קרקעי  24/7', '#fff', '#8c1f28', 'rubik', 520, 90); self.board('dir', 'דיזנגוף סנטר  שערים 7-1', '#fff', '#1d1d20', 'rubik', 620, 84)
        self.board('sale', 'WINTER SALE', '#fff', '#b3182a', 'rubik', 260, 330); self.board('new', 'קולקציה חדשה', '#222', '#f1e6d2', 'secular', 260, 330); self.board('p50', '-50%', '#fff', '#1d1d1f', 'rubik', 260, 330)

    def more(self):
        for n, t, c in (('toA', 'גשר לבניין A', '#22405e'), ('toB', 'גשר לבניין B', '#7a2230')): self.board(n, t, '#ffffff', c, 'rubik', 500, 74)
        for i, (t, c, b) in enumerate(SHOPS[N0:], N0): self.board(f's{i}', t, c, b, ('rubik', 'secular', 'rubik', 'secular', 'amatic')[i % 5] if any('\u0590' <= q <= '\u05ff' for q in t) else ('rubik', 'secular')[i % 2], 400, 74)

    def gates(self):
        """the entrances: each one's long lit board, the way out, and the guide to the floors that stands by it"""
        for n in range(1, 8):
            x, y, w, h = self.slot(f'gb{n}', 860, 122); self.d.rectangle([x - 2, y - 2, x + w + 2, y + h + 2], fill='#1b1a19'); r = 50; cx, cy = x + w - 70, y + h / 2
            self.d.ellipse([cx - r, cy - r, cx + r, cy + r], fill='#8c1f28', outline='#f4e9d8', width=4); self.d.text((cx, cy), str(n), '#ffffff', self.font('rubik', 70), anchor='mm')
            self.d.text((cx - r - 26, cy), heb('שער'), '#f4e9d8', self.font('rubik', 62), anchor='rm'); self.d.line([x + w - 300, y + 26, x + w - 300, y + h - 26], fill='#8a7a66', width=3)
            self.d.text((x + w - 326, cy), heb('דיזנגוף סנטר'), '#ffffff', self.font('rubik', 66), anchor='rm'); self.d.text((x + 26, cy), ('A ' if n in (1, 3, 5, 7) else 'B ') + heb('בניין'), '#cdbfa9', self.font('rubik', 36), anchor='lm')
        self.board('exit', 'יציאה לרחוב', '#ffffff', '#1f7a4a', 'rubik', 420, 84)
        x, y, w, h = self.slot('guide', 330, 700); self.d.rectangle([x - 2, y - 2, x + w + 2, y + h + 2], fill='#1b1a19'); self.d.rectangle([x, y, x + w, y + 120], fill='#8c1f28'); self.d.text((x + w / 2, y + 60), heb('מדריך הקומות'), '#fff', self.font('rubik', 42), anchor='mm')
        for i, (k, a, b) in enumerate((('3', 'אופנה, ספורט', 'ספרים ומתנות'), ('2', 'גשר בין הבניינים', 'נעליים ותיקים'), ('1', 'שערים 7-1', 'בתי קפה'), ('1-', 'אולם תחתון', 'ילדים וצעצועים'))):
            t = y + 150 + i * 134; self.d.rounded_rectangle([x + w - 86, t, x + w - 18, t + 96], 12, fill='#f4e9d8'); self.d.text((x + w - 52, t + 48), k if k != '1-' else '-1', '#1b1a19', self.font('rubik', 54), anchor='mm')
            self.d.text((x + w - 104, t + 26), heb(a), '#ffffff', self.font('rubik', 28), anchor='rm'); self.d.text((x + w - 104, t + 70), heb(b), '#cdbfa9', self.font('rubik', 26), anchor='rm')
            if i < 3: self.d.line([x + 18, t + 114, x + w - 18, t + 114], fill='#4a4541', width=2)

    def slot(self, n, w, h):
        if self.x + w + 6 > W: self.x = 0; self.y += self.h + 6; self.h = 0
        assert self.y + h < H, 'the sheet is full'
        r = (self.x + 3, self.y + 3, w, h); self.x += w + 6; self.h = max(self.h, h); self.R[n] = r; return r

    def font(self, f, s): return ImageFont.truetype(F + f + '.ttf', s, layout_engine=ImageFont.Layout.BASIC)

    def board(self, n, t, c, b, f, w, h, ring=None):
        x, y, w, h = self.slot(n, w, h); self.d.rectangle([x - 2, y - 2, x + w + 2, y + h + 2], fill=b); s = int(h * (.62 if f != 'amatic' else .86)); t = heb(t)
        if ring: self.d.ellipse([x + 4, y + 2, x + w - 4, y + h - 2], outline=ring, width=9); s = int(h * .42)
        while self.d.textlength(t, self.font(f, s)) > w * .88: s -= 2
        self.d.text((x + w / 2, y + h / 2), t, c, self.font(f, s), anchor='mm')

    def text(self, n, t, c, f, s, bold=0):
        t = heb(t); o = self.font(f, s); b = self.d.textbbox((0, 0), t, o); x, y, w, h = self.slot(n, b[2] - b[0] + 12, b[3] - b[1] + 12); self.d.rectangle([x - 2, y - 2, x + w + 2, y + h + 2], fill=c[:7] + '00'); self.d.text((x + 6 - b[0], y + 6 - b[1]), t, c, o, stroke_width=bold, stroke_fill=c)

    def gate(self, n, b):
        x, y, w, h = self.slot(f'g{n}', 230, 230); self.d.ellipse([x, y, x + w, y + h], fill='#5d1420', outline='#e9e2da', width=6)
        for t, s, k in ((heb('שער'), 40, .2), (str(n), 96, .5), (heb('בניין') + ' ' + b, 32, .8)): self.d.text((x + w / 2, y + h * k), t if s != 32 else b + ' ' + heb('בניין'), '#fff', self.font('rubik', s), anchor='mm')

    def heart(self):
        x, y, w, h = self.slot('cin_heart', 250, 250); d = self.d; d.rectangle([x, y, x + w, y + h], fill='#1a1413', outline='#c9b28a', width=8)
        P = [(x + w / 2 + 88 * math.sin(t) ** 3 * 1.0, y + h / 2 - 5.6 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in [k * math.pi / 40 for k in range(80)]]; d.polygon(P, fill='#d3261f')

    def uv(self, n):
        x, y, w, h = self.R[n]; return x / W, 1 - (y + h) / H, (x + w) / W, 1 - y / H

    def put(self, K, n, c, e, wd, bend=None, s=0, off=0, y=None, mat='ctr_sign'):
        """sign n, wd metres wide, its middle at c, facing e; bend: laid along that wall round the length s"""
        _, _, w, h = self.R[n]; ht = wd * h / w; u0, v0, u1, v1 = self.uv(n)
        if bend is None:
            d = (e[1], -e[0]); q = [(c[0] - d[0] * wd / 2, c[1] - ht / 2, c[2] - d[1] * wd / 2), (c[0] + d[0] * wd / 2, c[1] - ht / 2, c[2] + d[1] * wd / 2)]; q += [(q[1][0], c[1] + ht / 2, q[1][2]), (q[0][0], c[1] + ht / 2, q[0][2])]
            K.face(mat, q, (e[0], 0, e[1]), uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)]); return
        # (cut where the wall turns, and set off square to it, so the letters lie on the board round a corner)
        y = y if y is not None else c[1]; r = bend.cut([s + wd * t / 8 for t in range(-4, 5)]).sub(s - wd / 2, s + wd / 2); O = r.off(off)
        for i in range(len(O) - 1):
            a, b, e_ = O[i], O[i + 1], r.E[i]; ua, ub = (u0 + (u1 - u0) * r.S[k] / r.L for k in (i, i + 1))
            K.face(mat, [(a[0], y - ht / 2, a[1]), (b[0], y - ht / 2, b[1]), (b[0], y + ht / 2, b[1]), (a[0], y + ht / 2, a[1])], (e_[0], 0, e_[1]), uv=[(ua, v0), (ub, v0), (ub, v1), (ua, v1)])

    def save(self, p): self.im.save(p, optimize=True)

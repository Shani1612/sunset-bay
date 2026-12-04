// The shops' printed things, drawn in a browser's canvas (proper Hebrew, right to left, in real typefaces): the
// packaging of every product on the shelves (original designs and invented brands: cereal, crackers, pasta, rice,
// coffee, tea, spices, chocolate, snacks, soft drinks, water, juice and milk cartons, yogurts, tins, jars,
// cleaning things, toilet paper, shampoo, medicines, books, toys, shoe boxes, wine, phone and hardware cards,
// ice cream, sweets), the shelves' price strips, the posters and stickers in the windows, the menu boards of the
// food shops, the lit 'open' sign; and swatches of the fixtures' colours and surfaces (wood, steel, fabric, tiles).
//
//   node blender/shop_labels.js FONTDIR OUTDIR        (Playwright's Chromium)
//
// FONTDIR holds the typefaces as woff2 files (from npm: `npm pack @fontsource/heebo` etc. for the families in
// FONTS below, SIL Open Font License; their files/<family>-hebrew-<weight>-normal.woff2 and the latin ones).
// Writes OUTDIR/labels.jpg (an atlas, ATLAS_W x ATLAS_H) and OUTDIR/labels.json: each design's rectangle in
// pixels (x, y, w, h, from the top left), its kind, and the kinds' lists; make_shopkit.py maps the products'
// faces onto them.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const FONTDIR = process.argv[2], OUTDIR = process.argv[3];
const ATLAS_W = 4096, ATLAS_H = 2048;
const FONTS = { heebo: [400, 700, 900], rubik: [400, 700, 900], 'secular-one': [400], 'suez-one': [400], 'varela-round': [400],
  'amatic-sc': [400, 700], karantina: [400, 700], 'frank-ruhl-libre': [400, 700, 900], assistant: [400, 700], bellefair: [400],
  'david-libre': [400, 700], 'miriam-libre': [400, 700], alef: [400, 700], 'noto-sans-hebrew': [400, 700, 900], 'bona-nova': [400, 700], fredoka: [400, 700] };

function fontFaces() {
  let css = '';
  for (const [fam, ws] of Object.entries(FONTS)) for (const w of ws) for (const sub of ['hebrew', 'latin']) {
    const f = path.join(FONTDIR, `${fam}-${sub}-${w}-normal.woff2`);
    if (!fs.existsSync(f)) continue;
    css += `@font-face{font-family:'${fam}';font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(f).toString('base64')}) format('woff2');` +
      (sub === 'hebrew' ? 'unicode-range:U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F;' : 'unicode-range:U+0000-00FF,U+2000-206F,U+2190-21FF;') + '}\n';
  }
  return css;
}

// ---------------------------------------------------------------- the drawing (runs in the page)
function draw([ATLAS_W, ATLAS_H]) {
  const cv = document.createElement('canvas'); cv.width = ATLAS_W; cv.height = ATLAS_H;
  const X = cv.getContext('2d');
  let seed = 7;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  const pick = a => a[Math.floor(rnd() * a.length)];
  const rr = (a, b) => a + (b - a) * rnd();
  const hsl = (h, s, l, a) => `hsla(${h},${s}%,${l}%,${a === undefined ? 1 : a})`;
  const SANS = ['heebo', 'rubik', 'assistant', 'noto-sans-hebrew', 'alef', 'varela-round', 'fredoka'];
  const DISPLAY = ['secular-one', 'suez-one', 'rubik', 'heebo', 'fredoka', 'karantina', 'amatic-sc', 'frank-ruhl-libre', 'bona-nova'];
  const SERIF = ['frank-ruhl-libre', 'david-libre', 'bellefair', 'bona-nova', 'miriam-libre'];
  const W8 = { heebo: [400, 700, 900], rubik: [400, 700, 900], 'noto-sans-hebrew': [400, 700, 900], 'frank-ruhl-libre': [400, 700, 900] };
  const heavy = f => (W8[f] ? 900 : ['secular-one', 'suez-one', 'varela-round', 'bellefair'].includes(f) ? 400 : 700);
  function font(f, px, w) { X.font = `${w || heavy(f)} ${Math.max(4, px).toFixed(1)}px '${f}'`; }
  // text centred at (cx, cy), shrunk to fit maxW
  function text(t, cx, cy, maxW, px, f, col, opt) {
    opt = opt || {};
    font(f, px, opt.w);
    let s = px;
    while (X.measureText(t).width > maxW && s > 5) { s *= 0.92; font(f, s, opt.w); }
    X.direction = /[֐-׿]/.test(t) ? 'rtl' : 'ltr';
    X.textAlign = 'center'; X.textBaseline = 'middle';
    if (opt.stroke) { X.lineJoin = 'round'; X.lineWidth = opt.strokeW || Math.max(1.5, s * 0.14); X.strokeStyle = opt.stroke; X.strokeText(t, cx, cy); }
    if (opt.shadow) { X.fillStyle = opt.shadow; X.fillText(t, cx + s * 0.05, cy + s * 0.06); }
    X.fillStyle = col; X.fillText(t, cx, cy);
    return s;
  }
  function rrect(x, y, w, h, r) { X.beginPath(); X.moveTo(x + r, y); X.arcTo(x + w, y, x + w, y + h, r); X.arcTo(x + w, y + h, x, y + h, r); X.arcTo(x, y + h, x, y, r); X.arcTo(x, y, x + w, y, r); X.closePath(); }
  function ell(cx, cy, rx, ry, col, rot) { X.beginPath(); X.ellipse(cx, cy, Math.max(0.5, rx), Math.max(0.5, ry), rot || 0, 0, 7); X.fillStyle = col; X.fill(); }
  function grad(x, y, w, h, a, b, horiz) { const g = horiz ? X.createLinearGradient(x, y, x + w, y) : X.createLinearGradient(x, y, x, y + h); g.addColorStop(0, a); g.addColorStop(1, b); return g; }
  function burst(cx, cy, r, n, col) { X.beginPath(); for (let i = 0; i < n * 2; i++) { const a = i * Math.PI / n, q = i % 2 ? r * 0.72 : r; X.lineTo(cx + Math.cos(a) * q, cy + Math.sin(a) * q); } X.closePath(); X.fillStyle = col; X.fill(); }
  function noise(x, y, w, h, amt, n) { for (let i = 0; i < (n || w * h / 6); i++) { X.fillStyle = rnd() < 0.5 ? `rgba(0,0,0,${amt * rnd()})` : `rgba(255,255,255,${amt * rnd()})`; X.fillRect(x + rnd() * w, y + rnd() * h, 1, 1); } }

  // ---- words: invented brands, products, sizes
  const BR = {
    dry: ['שדה זהב', 'דגנית', 'גבעולים', 'אור הבוקר', 'שיבולים', 'קורנית', 'מגדים', 'ענבל', 'השקמה', 'בית האורז', 'טעמי הבית', 'גלגל זהב'],
    snack: ['פריכון', 'צ\'יפסי', 'קרנצ\'י', 'מלוחי', 'פופקו', 'חטיפון', 'קריספי', 'גלגלית', 'שוקולה', 'מתוקי'],
    drink: ['בועות', 'צלול', 'קרח כחול', 'הדרים', 'תפוזינה', 'נחל עדן', 'רענן', 'זריז', 'אננסי', 'מנטה קול'],
    dairy: ['חלבית', 'עמק ירוק', 'מחלבת הגבעה', 'שמנת הכפר', 'פרות השרון', 'לבנונית'],
    deli: ['חומוס הכפר', 'טחינה זהב', 'מלפפוני הבית', 'תבליני השוק', 'דג הכסף', 'זיתא', 'כרם לוז', 'סבתא רחל', 'רימונים', 'תמרים'],
    clean: ['ניקיון פלוס', 'ברק', 'רכות', 'עלה ירוק', 'אקווה', 'זוהר', 'פרחונית', 'נקי-לי'],
    pharm: ['מרפא', 'בריאות+', 'ויטל', 'פארמה', 'הרבל', 'דרמה', 'שמש-גן'],
    toy: ['כוכבית', 'גלגלים', 'משחקיה', 'קופצים', 'דמיון', 'בונים'],
    book: ['הוצאת התמר', 'ספרי הים', 'עם עובד הים', 'הוצאת גפן', 'ספרי אוריה', 'כנרת הים'],
    wine: ['יקב הגבעות', 'יקב שקד', 'כרמי הגליל העליון', 'יקב נחל', 'גפן ואבן', 'יקב סלעים', 'כרם הצוק'],
    shoe: ['צעד', 'ריצה', 'קלילה', 'URBAN STEP', 'WAVE', 'NORTH 9'],
    tech: ['פאוור+', 'טק-ליין', 'מטען מהיר', 'קווי', 'VOLTA', 'LINKO'],
    tool: ['כלי-פרו', 'הבונה', 'מסמר', 'בורג זהב', 'TOOLMAX'],
    ice: ['גלידת הים', 'קרחונית', 'שלגון', 'קר-קר', 'ארטיק הבית'],
    sweet: ['מתוקי', 'סוכריה', 'גומי-גומי', 'לקקן', 'מסטיק פלוס', 'שוקולה'],
  };
  const PR = {
    cereal: ['קורנפלקס', 'כריות שוקולד', 'גרנולה', 'פצפוצי אורז', 'דגני בוקר', 'שיבולת שועל', 'מוזלי פירות', 'טבעות דבש'],
    boxm: ['פתיתים', 'אורז פרסי', 'אטריות', 'ספגטי', 'קוסקוס', 'עדשים', 'בורגול', 'פריכיות', 'עוגיות', 'קרקרים', 'תה ירוק', 'קפה טורקי', 'קפה נמס', 'קמח לבן', 'סוכר', 'מלח שולחן', 'פודינג', 'אבקת אפייה'],
    boxs: ['פפריקה', 'כמון', 'כורכום', 'זעתר', 'הל', 'קינמון', 'תה נענע', 'תה קמומיל', 'אקמול', 'ויטמין C', 'סירופ', 'גפרורים', 'מסטיק', 'פלסטרים'],
    boxw: ['עוגיות חמאה', 'ופלים', 'קרקר מלוח', 'בונבוניירה', 'מצות', 'בפלות'],
    bag: ['צ\'יפס', 'חטיף תירס', 'בייגלה', 'פופקורן', 'חטיף בוטנים', 'גרעינים', 'צ\'יפס גלי', 'חטיף אפוי', 'נאצ\'וס', 'אגוזים'],
    bags: ['סוכריות', 'גומי', 'מרשמלו', 'טופי', 'שקדים', 'צימוקים'],
    can: ['קולה', 'סודה לימון', 'תפוזים מוגז', 'משקה ענבים', 'בירה שחורה', 'משקה אנרגיה', 'תה קר', 'קולה זירו', 'מי טוניק'],
    canf: ['חומוס', 'תירס מתוק', 'אפונה', 'שעועית', 'רסק עגבניות', 'טונה', 'זיתים', 'פטריות', 'אננס', 'חלב קוקוס'],
    bottle: ['קולה', 'מים מינרליים', 'סודה', 'תפוזים', 'לימונענע', 'משקה פירות', 'ענבים', 'מים בטעם', 'תה קר'],
    bottles: ['מים', 'מיץ תפוזים', 'משקה ספורט', 'קולה', 'לימונדה', 'שוקו', 'מים מינרליים'],
    jar: ['טחינה', 'ריבת תות', 'מלפפונים', 'דבש', 'ממרח שוקולד', 'זיתים', 'חמוצים', 'סילאן', 'חרדל', 'רסק'],
    carton: ['חלב 3%', 'חלב 1%', 'שוקו', 'מיץ תפוזים', 'מיץ ענבים', 'חלב סויה', 'שמנת מתוקה'],
    tub: ['יוגורט', 'גבינה לבנה', 'קוטג\'', 'שמנת', 'לבנה', 'מעדן', 'חומוס', 'סלט חצילים'],
    jug: ['אבקת כביסה', 'נוזל כלים', 'מרכך כביסה', 'אקונומיקה', 'מנקה רצפות', 'נוזל כביסה'],
    tp: ['נייר טואלט', 'מגבות נייר', 'ממחטות'],
    shampoo: ['שמפו', 'מרכך', 'סבון גוף', 'קרם ידיים', 'קרם הגנה', 'דאודורנט', 'משחת שיניים', 'ג\'ל'],
    choc: ['שוקולד חלב', 'שוקולד מריר', 'שוקולד אגוזים', 'וופל', 'חטיף שוקולד', 'שוקולד לבן'],
    ice: ['שלגון', 'ארטיק', 'קרטיב', 'גלידה וניל', 'סורבה', 'קסטה'],
  };
  const SIZE = { cereal: ['500 גרם', '375 גרם', '750 גרם'], boxm: ['500 גרם', '1 ק"ג', '250 גרם', '400 גרם'], boxs: ['100 גרם', '50 גרם', '20 שקיקים', '30 טבליות'],
    boxw: ['200 גרם', '300 גרם'], bag: ['80 גרם', '150 גרם', '200 גרם', '50 גרם'], bags: ['100 גרם', '200 גרם'], can: ['330 מ"ל'], canf: ['400 גרם', '540 גרם', '185 גרם'],
    bottle: ['1.5 ליטר', '2 ליטר'], bottles: ['500 מ"ל', '750 מ"ל'], jar: ['500 גרם', '350 גרם', '700 גרם'], carton: ['1 ליטר', '2 ליטר'], tub: ['200 גרם', '250 גרם', '500 גרם'],
    jug: ['3 ליטר', '1.5 ליטר', '4 ק"ג'], tp: ['32 גלילים', '8 גלילים', '6 גלילים'], shampoo: ['400 מ"ל', '700 מ"ל', '150 מ"ל'], choc: ['100 גרם'], ice: ['1 ליטר', '6 יח\''] };
  // hue families for the products: bright packaging
  const HUES = [0, 8, 20, 32, 45, 55, 95, 130, 160, 195, 210, 225, 260, 285, 320, 345];

  // ---- the atlas: shelf packing
  const OUT = { size: [ATLAS_W, ATLAS_H], items: {}, kinds: {} };
  const queue = [];
  function add(kind, w, h, fn, extra) { queue.push({ kind, w, h, fn, extra }); }
  const PAD = 3;

  // ---- illustrations (in a box x, y, w, h)
  function illus(k, x, y, w, h, c) {
    const cx = x + w / 2, cy = y + h / 2, s = Math.min(w, h);
    X.save();
    switch (k) {
      case 'bowl': {   // a bowl of flakes with milk and a spoon
        ell(cx, cy + s * 0.12, s * 0.42, s * 0.16, 'rgba(0,0,0,0.25)');
        X.beginPath(); X.ellipse(cx, cy, s * 0.42, s * 0.3, 0, 0, Math.PI); X.fillStyle = c[3] || '#fff'; X.fill();
        ell(cx, cy, s * 0.42, s * 0.11, '#f5f1e6');
        for (let i = 0; i < 26; i++) ell(cx + rr(-0.34, 0.34) * s, cy + rr(-0.07, 0.04) * s, s * rr(0.04, 0.07), s * rr(0.025, 0.045), pick(['#e0a440', '#d38f2a', '#f0c060', '#c77a22', c[2] || '#b5651d']), rnd() * 3);
        X.strokeStyle = '#c9ccd1'; X.lineWidth = s * 0.04; X.beginPath(); X.moveTo(cx + s * 0.1, cy - s * 0.02); X.lineTo(cx + s * 0.42, cy - s * 0.32); X.stroke();
        for (let i = 0; i < 4; i++) ell(cx + rr(-0.45, 0.45) * s, cy - rr(0.25, 0.4) * s, s * 0.06, s * 0.06, pick(['#d6264a', '#3b6fd8', '#f2c230']));
        break; }
      case 'grains': for (let i = 0; i < 40; i++) ell(x + rnd() * w, y + rnd() * h, s * 0.035, s * 0.013, pick(['#f6f0dc', '#efe3c0', '#e9dbb0']), rnd() * 3); break;
      case 'pasta': for (let i = 0; i < 9; i++) { const px = x + (0.15 + 0.7 * rnd()) * w, py = y + (0.15 + 0.7 * rnd()) * h; X.strokeStyle = pick(['#f0c76b', '#e8b64e', '#f5d58a']); X.lineWidth = s * 0.05; X.beginPath(); X.arc(px, py, s * 0.08, 0, 5); X.stroke(); } break;
      case 'beans': for (let i = 0; i < 14; i++) { const px = x + rnd() * w, py = y + rnd() * h, a = rnd() * 3; ell(px, py, s * 0.08, s * 0.055, pick(['#4a2a14', '#5c3418', '#3a200e']), a);
        X.strokeStyle = '#1e0f06'; X.lineWidth = s * 0.012; X.beginPath(); X.moveTo(px - Math.cos(a) * s * 0.06, py - Math.sin(a) * s * 0.06); X.lineTo(px + Math.cos(a) * s * 0.06, py + Math.sin(a) * s * 0.06); X.stroke(); } break;
      case 'cup': {
        ell(cx, cy + s * 0.3, s * 0.36, s * 0.07, 'rgba(0,0,0,0.2)');
        X.beginPath(); X.moveTo(cx - s * 0.28, cy - s * 0.15); X.lineTo(cx + s * 0.28, cy - s * 0.15); X.lineTo(cx + s * 0.2, cy + s * 0.28); X.lineTo(cx - s * 0.2, cy + s * 0.28); X.closePath(); X.fillStyle = c[3] || '#fff'; X.fill();
        ell(cx, cy - s * 0.15, s * 0.28, s * 0.06, c[2] || '#5a3214');
        X.strokeStyle = c[3] || '#fff'; X.lineWidth = s * 0.05; X.beginPath(); X.arc(cx + s * 0.28, cy, s * 0.09, -1.4, 1.4); X.stroke();
        X.strokeStyle = 'rgba(255,255,255,0.6)'; X.lineWidth = s * 0.03; for (const d of [-0.1, 0.04]) { X.beginPath(); X.moveTo(cx + d * s, cy - s * 0.24); X.bezierCurveTo(cx + (d + 0.08) * s, cy - s * 0.34, cx + (d - 0.06) * s, cy - s * 0.38, cx + d * s, cy - s * 0.48); X.stroke(); }
        break; }
      case 'leaf': for (let i = 0; i < 5; i++) ell(cx + rr(-0.3, 0.3) * s, cy + rr(-0.3, 0.3) * s, s * 0.2, s * 0.08, pick(['#3d8c3a', '#5aa846', '#2e6b2c']), rnd() * 3); break;
      case 'fruit': for (let i = 0; i < 4; i++) { const px = cx + rr(-0.28, 0.28) * s, py = cy + rr(-0.25, 0.25) * s, r = s * rr(0.14, 0.22), col = pick(['#e63b2e', '#f28c1e', '#f5d02a', '#8bc34a', '#9c27b0', '#e91e63']);
        ell(px, py, r, r, col); ell(px - r * 0.35, py - r * 0.35, r * 0.25, r * 0.18, 'rgba(255,255,255,0.45)', -0.6); ell(px + r * 0.15, py - r * 0.95, r * 0.3, r * 0.12, '#3e8e41', 0.5); } break;
      case 'chips': for (let i = 0; i < 7; i++) { const px = cx + rr(-0.32, 0.32) * s, py = cy + rr(-0.28, 0.28) * s; ell(px, py, s * 0.17, s * 0.12, pick(['#f2c14e', '#e8ad35', '#f7d070']), rnd() * 3);
        ell(px + s * 0.03, py - s * 0.02, s * 0.06, s * 0.03, 'rgba(160,90,20,0.35)', rnd() * 3); } break;
      case 'choc': { X.fillStyle = '#4a2512'; rrect(cx - s * 0.4, cy - s * 0.25, s * 0.8, s * 0.5, s * 0.04); X.fill();
        X.strokeStyle = '#2c140a'; X.lineWidth = s * 0.02; for (let i = 1; i < 4; i++) { X.beginPath(); X.moveTo(cx - s * 0.4 + i * s * 0.2, cy - s * 0.25); X.lineTo(cx - s * 0.4 + i * s * 0.2, cy + s * 0.25); X.stroke(); }
        X.beginPath(); X.moveTo(cx - s * 0.4, cy); X.lineTo(cx + s * 0.4, cy); X.stroke(); break; }
      case 'bubbles': for (let i = 0; i < 16; i++) { const r = s * rr(0.03, 0.11); X.strokeStyle = 'rgba(255,255,255,0.75)'; X.lineWidth = Math.max(1, s * 0.015); X.beginPath(); X.arc(x + rnd() * w, y + rnd() * h, r, 0, 7); X.stroke(); } break;
      case 'drop': { X.beginPath(); X.moveTo(cx, cy - s * 0.4); X.bezierCurveTo(cx + s * 0.35, cy, cx + s * 0.3, cy + s * 0.35, cx, cy + s * 0.35); X.bezierCurveTo(cx - s * 0.3, cy + s * 0.35, cx - s * 0.35, cy, cx, cy - s * 0.4); X.fillStyle = c[3] || '#7cc6f2'; X.fill();
        ell(cx - s * 0.1, cy + s * 0.05, s * 0.05, s * 0.1, 'rgba(255,255,255,0.6)'); break; }
      case 'mountain': { X.fillStyle = c[2] || '#2d6aa3'; X.beginPath(); X.moveTo(x, y + h); X.lineTo(x + w * 0.35, y + h * 0.2); X.lineTo(x + w * 0.55, y + h * 0.55); X.lineTo(x + w * 0.72, y + h * 0.35); X.lineTo(x + w, y + h); X.fill();
        X.fillStyle = '#fff'; X.beginPath(); X.moveTo(x + w * 0.27, y + h * 0.4); X.lineTo(x + w * 0.35, y + h * 0.2); X.lineTo(x + w * 0.43, y + h * 0.4); X.fill(); break; }
      case 'cow': { for (let i = 0; i < 6; i++) ell(x + rnd() * w, y + rnd() * h, s * rr(0.1, 0.2), s * rr(0.07, 0.14), '#1d1d1d', rnd() * 3); break; }
      case 'bowl2': {   // a bowl of hummus with oil and paprika
        ell(cx, cy, s * 0.42, s * 0.24, c[3] || '#f0efe8'); ell(cx, cy - s * 0.02, s * 0.34, s * 0.17, '#e8d3a3'); ell(cx, cy - s * 0.02, s * 0.14, s * 0.07, '#c8a44a');
        for (let i = 0; i < 8; i++) ell(cx + rr(-0.25, 0.25) * s, cy + rr(-0.12, 0.08) * s, s * 0.02, s * 0.015, '#c0392b'); ell(cx + s * 0.06, cy - s * 0.05, s * 0.04, s * 0.03, '#556b2f'); break; }
      case 'fish': { ell(cx, cy, s * 0.36, s * 0.16, '#7fa6c4'); X.beginPath(); X.moveTo(cx + s * 0.3, cy); X.lineTo(cx + s * 0.48, cy - s * 0.15); X.lineTo(cx + s * 0.48, cy + s * 0.15); X.fillStyle = '#6a92b1'; X.fill();
        ell(cx - s * 0.22, cy - s * 0.04, s * 0.03, s * 0.03, '#111'); break; }
      case 'veg': for (let i = 0; i < 5; i++) { const px = cx + rr(-0.3, 0.3) * s, py = cy + rr(-0.25, 0.25) * s; ell(px, py, s * 0.24, s * 0.08, pick(['#3f7d2c', '#4f8f35', '#2f6a22']), rnd() * 3); } break;
      case 'pepper': for (let i = 0; i < 4; i++) { const px = cx + rr(-0.3, 0.3) * s, py = cy + rr(-0.2, 0.2) * s; ell(px, py, s * 0.08, s * 0.24, pick(['#c62828', '#e65100', '#b71c1c']), rr(-0.6, 0.6)); } break;
      case 'wave': { X.fillStyle = c[3] || 'rgba(255,255,255,0.8)'; X.beginPath(); X.moveTo(x, y + h * 0.6); for (let i = 0; i <= 20; i++) X.lineTo(x + w * i / 20, y + h * (0.55 + 0.08 * Math.sin(i * 0.9))); X.lineTo(x + w, y + h); X.lineTo(x, y + h); X.fill();
        illus('bubbles', x, y, w, h * 0.6, c); break; }
      case 'flower': for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; ell(cx + Math.cos(a) * s * 0.18, cy + Math.sin(a) * s * 0.18, s * 0.14, s * 0.08, c[3] || '#f8bbd0', a); } ell(cx, cy, s * 0.09, s * 0.09, '#fbc02d'); break;
      case 'plus': { X.fillStyle = c[3] || '#fff'; X.fillRect(cx - s * 0.08, cy - s * 0.28, s * 0.16, s * 0.56); X.fillRect(cx - s * 0.28, cy - s * 0.08, s * 0.56, s * 0.16); break; }
      case 'pill': { X.save(); X.translate(cx, cy); X.rotate(-0.6); rrect(-s * 0.3, -s * 0.1, s * 0.3, s * 0.2, s * 0.1); X.fillStyle = c[3] || '#fff'; X.fill(); rrect(0, -s * 0.1, s * 0.3, s * 0.2, s * 0.1); X.fillStyle = c[2] || '#e53935'; X.fill(); X.restore(); break; }
      case 'star': burst(cx, cy, s * 0.4, 5, c[3] || '#ffd54f'); break;
      case 'robot': { X.fillStyle = c[3] || '#90a4ae'; rrect(cx - s * 0.2, cy - s * 0.32, s * 0.4, s * 0.3, s * 0.05); X.fill(); rrect(cx - s * 0.26, cy, s * 0.52, s * 0.36, s * 0.05); X.fill();
        ell(cx - s * 0.08, cy - s * 0.18, s * 0.05, s * 0.05, '#fff'); ell(cx + s * 0.08, cy - s * 0.18, s * 0.05, s * 0.05, '#fff'); break; }
      case 'car': { X.fillStyle = c[3] || '#e53935'; rrect(cx - s * 0.4, cy - s * 0.02, s * 0.8, s * 0.2, s * 0.06); X.fill(); rrect(cx - s * 0.22, cy - s * 0.18, s * 0.42, s * 0.2, s * 0.06); X.fill();
        ell(cx - s * 0.24, cy + s * 0.2, s * 0.09, s * 0.09, '#222'); ell(cx + s * 0.24, cy + s * 0.2, s * 0.09, s * 0.09, '#222'); break; }
      case 'grapes': for (let r = 0; r < 4; r++) for (let i = 0; i <= 3 - r; i++) ell(cx + (i - (3 - r) / 2) * s * 0.14, cy - s * 0.15 + r * s * 0.13, s * 0.075, s * 0.075, c[3] || '#5e2750'); break;
      case 'sesame': for (let i = 0; i < 30; i++) ell(x + rnd() * w, y + rnd() * h, s * 0.025, s * 0.012, '#f1e2b8', rnd() * 3); break;
      case 'plug': { X.fillStyle = c[3] || '#eee'; rrect(cx - s * 0.18, cy - s * 0.1, s * 0.36, s * 0.42, s * 0.06); X.fill(); X.fillStyle = '#bbb'; X.fillRect(cx - s * 0.1, cy - s * 0.28, s * 0.05, s * 0.18); X.fillRect(cx + s * 0.05, cy - s * 0.28, s * 0.05, s * 0.18);
        X.strokeStyle = '#333'; X.lineWidth = s * 0.05; X.beginPath(); X.moveTo(cx, cy + s * 0.32); X.bezierCurveTo(cx, cy + s * 0.5, cx + s * 0.3, cy + s * 0.4, cx + s * 0.35, cy + s * 0.5); X.stroke(); break; }
      case 'screw': { X.fillStyle = '#b0b6bd'; X.fillRect(cx - s * 0.05, cy - s * 0.2, s * 0.1, s * 0.5); ell(cx, cy - s * 0.22, s * 0.16, s * 0.06, '#c7ccd2'); X.strokeStyle = '#7d848c'; X.lineWidth = s * 0.02;
        for (let i = 0; i < 6; i++) { X.beginPath(); X.moveTo(cx - s * 0.05, cy - s * 0.12 + i * s * 0.07); X.lineTo(cx + s * 0.05, cy - s * 0.08 + i * s * 0.07); X.stroke(); } break; }
    }
    X.restore();
  }
  const ILL = { cereal: ['bowl', 'bowl', 'fruit', 'grains'], boxm: ['grains', 'pasta', 'beans', 'cup', 'leaf', 'grains', 'choc'], boxs: ['pepper', 'leaf', 'pill', 'plus', 'cup', 'flower'],
    boxw: ['choc', 'grains', 'star'], bag: ['chips', 'chips', 'grains', 'pepper'], bags: ['fruit', 'star', 'choc'], can: ['bubbles', 'fruit', 'star', 'wave'], canf: ['bowl2', 'veg', 'fish', 'fruit', 'pepper'],
    bottle: ['bubbles', 'fruit', 'mountain', 'wave'], bottles: ['drop', 'fruit', 'mountain', 'bubbles'], jar: ['sesame', 'fruit', 'veg', 'flower', 'choc'], carton: ['cow', 'fruit', 'drop', 'choc'],
    tub: ['fruit', 'cow', 'bowl2', 'flower'], jug: ['wave', 'flower', 'bubbles'], tp: ['flower', 'leaf'], shampoo: ['leaf', 'flower', 'drop', 'wave'], choc: ['choc', 'star'], ice: ['fruit', 'star', 'choc'] };

  // ---- a package front: background, brand, product, picture, size
  function pack(kind, x, y, w, h) {
    const hue = pick(HUES), sat = rr(55, 90), dark = rnd() < 0.3;
    const base = dark ? hsl(hue, sat, rr(14, 26)) : hsl(hue, sat, rr(38, 60));
    const pale = rnd() < 0.25;
    const bg = pale ? hsl(hue, rr(20, 50), rr(86, 94)) : base;
    const ink = pale ? hsl(hue, sat, 28) : '#fff';
    const acc = hsl((hue + pick([30, 150, 180, 200])) % 360, 85, rr(45, 60));
    const style = Math.floor(rnd() * 5);
    X.save(); X.beginPath(); X.rect(x, y, w, h); X.clip();
    X.fillStyle = rnd() < 0.5 ? bg : grad(x, y, w, h, bg, pale ? hsl(hue, 40, 80) : hsl(hue, sat, dark ? 10 : 30));
    X.fillRect(x, y, w, h);
    if (style === 1) { X.fillStyle = acc; X.beginPath(); X.moveTo(x, y + h * 0.7); X.lineTo(x + w, y + h * 0.45); X.lineTo(x + w, y + h); X.lineTo(x, y + h); X.fill(); }
    if (style === 2) { X.fillStyle = 'rgba(255,255,255,0.18)'; for (let i = -4; i < 12; i++) { X.beginPath(); X.moveTo(x + i * w * 0.2, y); X.lineTo(x + i * w * 0.2 + w * 0.1, y); X.lineTo(x + i * w * 0.2 - w * 0.4, y + h); X.lineTo(x + i * w * 0.2 - w * 0.5, y + h); X.fill(); } }
    if (style === 3) { ell(x + w * 0.5, y + h * 0.62, w * 0.62, h * 0.4, pale ? hsl(hue, 60, 70) : 'rgba(255,255,255,0.2)'); }
    if (style === 4) { X.fillStyle = acc; X.fillRect(x, y, w, h * 0.18); X.fillRect(x, y + h * 0.9, w, h * 0.1); }
    const ill = pick(ILL[kind] || ['star']);
    illus(ill, x + w * 0.12, y + h * 0.42, w * 0.76, h * 0.42, [base, acc, hsl(hue, 70, 30), pale ? '#fff' : hsl(hue, 30, 95)]);
    // brand: a band, a ribbon, an oval or bare
    const brands = BR[kind === 'cereal' || kind === 'boxm' || kind === 'boxw' ? 'dry' : kind === 'bag' || kind === 'bags' || kind === 'choc' ? 'snack'
      : kind === 'can' || kind === 'bottle' || kind === 'bottles' ? 'drink' : kind === 'carton' || kind === 'tub' ? 'dairy' : kind === 'jug' || kind === 'tp' ? 'clean'
      : kind === 'shampoo' || kind === 'boxs' && rnd() < 0.4 ? 'pharm' : kind === 'ice' ? 'ice' : 'deli'];
    const brand = pick(brands), bf = pick(DISPLAY), bs = Math.min(h * 0.16, w * 0.3);
    const mark = Math.floor(rnd() * 4);
    const by = y + h * (style === 4 ? 0.09 : 0.13);
    if (mark === 1) { rrect(x + w * 0.1, by - bs * 0.62, w * 0.8, bs * 1.24, bs * 0.6); X.fillStyle = pale ? hsl(hue, sat, 35) : '#fff'; X.fill(); text(brand, x + w / 2, by, w * 0.72, bs, bf, pale ? '#fff' : hsl(hue, sat, 32)); }
    else if (mark === 2) { ell(x + w / 2, by, w * 0.42, bs * 0.75, acc); text(brand, x + w / 2, by, w * 0.7, bs, bf, '#fff', { stroke: 'rgba(0,0,0,0.35)' }); }
    else text(brand, x + w / 2, by, w * 0.86, bs * 1.1, bf, mark === 3 ? acc : ink, { stroke: pale ? null : 'rgba(0,0,0,0.3)', shadow: pale ? null : 'rgba(0,0,0,0.25)' });
    const pname = pick(PR[kind] || PR.boxm);
    text(pname, x + w / 2, y + h * 0.32, w * 0.9, Math.min(h * 0.11, w * 0.2), pick(SANS), ink, { stroke: pale ? null : 'rgba(0,0,0,0.25)' });
    if (rnd() < 0.3) { burst(x + w * 0.2, y + h * 0.5, Math.min(w, h) * 0.13, 10, '#ffeb3b'); text(pick(['חדש!', 'מבצע', '+20%', 'NEW']), x + w * 0.2, y + h * 0.5, w * 0.2, Math.min(w, h) * 0.08, 'heebo', '#c62828'); }
    const sz = pick(SIZE[kind] || ['500 גרם']);
    text(sz, x + w * 0.5, y + h * 0.92, w * 0.6, Math.min(h * 0.06, w * 0.12), 'assistant', pale ? hsl(hue, 30, 30) : 'rgba(255,255,255,0.9)', { w: 700 });
    if (rnd() < 0.5) { ell(x + w * 0.86, y + h * 0.9, Math.min(w, h) * 0.07, Math.min(w, h) * 0.07, '#fff'); text('כשר', x + w * 0.86, y + h * 0.9, w * 0.12, Math.min(w, h) * 0.05, 'heebo', '#1a237e'); }
    noise(x, y, w, h, 0.05);
    X.restore();
    return { hue, base };
  }
  // a wrap label (cans, bottles, jars, tubs: the whole way round, front at the middle)
  function wrap(kind, x, y, w, h) {
    const hue = pick(HUES), sat = rr(60, 95), base = hsl(hue, sat, rr(30, 52)), acc = hsl((hue + pick([25, 160, 200])) % 360, 85, rr(45, 62));
    const metal = kind === 'can' && rnd() < 0.35;
    X.save(); X.beginPath(); X.rect(x, y, w, h); X.clip();
    X.fillStyle = metal ? grad(x, y, w, h, '#d9dde1', '#9aa1a8') : base; X.fillRect(x, y, w, h);
    const fx = x + w * 0.5, fw = w * 0.5;          // the front: the middle half
    if (rnd() < 0.5) { X.fillStyle = acc; X.beginPath(); X.moveTo(x, y + h * 0.75); for (let i = 0; i <= 24; i++) X.lineTo(x + w * i / 24, y + h * (0.72 + 0.1 * Math.sin(i * 0.8 + hue))); X.lineTo(x + w, y + h); X.lineTo(x, y + h); X.fill(); }
    else { X.fillStyle = acc; X.fillRect(x, y + h * 0.08, w, h * 0.1); X.fillRect(x, y + h * 0.82, w, h * 0.1); }
    illus(pick(ILL[kind] || ['bubbles']), fx - fw * 0.45, y + h * 0.15, fw * 0.3, h * 0.7, [base, acc, hsl(hue, 70, 25), '#fff']);
    const brands = BR[kind === 'can' || kind === 'bottle' || kind === 'bottles' ? 'drink' : kind === 'tub' ? 'dairy' : 'deli'];
    text(pick(brands), fx + fw * 0.1, y + h * 0.4, fw * 0.62, h * 0.36, pick(DISPLAY), metal ? hsl(hue, sat, 35) : '#fff', { stroke: 'rgba(0,0,0,0.35)' });
    text(pick(PR[kind] || PR.can), fx + fw * 0.1, y + h * 0.7, fw * 0.6, h * 0.17, pick(SANS), metal ? '#222' : '#fff');
    // the back: the small print
    for (let i = 0; i < 4; i++) { X.fillStyle = 'rgba(255,255,255,0.55)'; X.fillRect(x + w * 0.04, y + h * (0.3 + i * 0.1), w * 0.18, Math.max(1, h * 0.03)); }
    X.fillStyle = '#fff'; X.fillRect(x + w * 0.88, y + h * 0.3, w * 0.08, h * 0.35); X.fillStyle = '#000';
    for (let i = 0; i < 14; i++) X.fillRect(x + w * 0.885 + i * w * 0.005, y + h * 0.32, Math.max(1, w * 0.002 * (1 + (i % 3))), h * 0.3);
    text(pick(SIZE[kind] || ['330 מ"ל']), x + w * 0.62, y + h * 0.88, fw * 0.3, h * 0.1, 'assistant', '#fff', { w: 700 });
    noise(x, y, w, h, 0.05);
    X.restore();
  }
  // a book's spine, and its cover
  const TITLES = ['הים הגדול', 'קיץ בתל אביב', 'סודות העיר', 'בין הגלים', 'אור אחרון', 'המסע', 'שירים לחוף', 'ספר המתכונים', 'גן ההדרים', 'לילה לבן', 'הבית ברחוב רוטשילד', 'מפה של זמן',
    'עשר דקות', 'הדרך הביתה', 'מכתבים', 'רוח מזרחית', 'האי', 'שעון החול', 'חלומות', 'בית קפה', 'המגדלור', 'אגדות', 'צבעים', 'נמל יפו'];
  const AUTH = ['נועה לוי', 'יונתן כהן', 'מיכל אברהם', 'דניאל פרץ', 'רונית שגיא', 'אורי בן-דוד', 'תמר גולן', 'עידו שמיר', 'הדס רז', 'אלון ברק'];
  function spine(x, y, w, h) {
    const hue = pick(HUES), col = rnd() < 0.2 ? hsl(0, 0, rr(10, 95)) : hsl(hue, rr(30, 75), rr(22, 70));
    X.save(); X.beginPath(); X.rect(x, y, w, h); X.clip();
    X.fillStyle = col; X.fillRect(x, y, w, h);
    const light = /(\d+)%\)$/.exec(col); const ink = col.includes('%, 7') || col.includes('%, 8') || col.includes('%, 9') ? '#222' : '#fff';
    X.save(); X.translate(x + w / 2, y + h * 0.46); X.rotate(-Math.PI / 2);
    text(pick(TITLES), 0, 0, h * 0.7, w * 0.55, pick(SERIF.concat(SANS)), ink);
    X.restore();
    X.fillStyle = ink; X.globalAlpha = 0.6; X.fillRect(x + w * 0.2, y + h * 0.9, w * 0.6, h * 0.03); X.globalAlpha = 1;
    if (rnd() < 0.5) { X.fillStyle = 'rgba(0,0,0,0.25)'; X.fillRect(x, y + h * 0.06, w, h * 0.02); X.fillRect(x, y + h * 0.84, w, h * 0.02); }
    noise(x, y, w, h, 0.06);
    X.restore();
  }
  function cover(x, y, w, h) {
    const hue = pick(HUES), bg = hsl(hue, rr(25, 70), rr(25, 75)), ink = '#fff';
    X.save(); X.beginPath(); X.rect(x, y, w, h); X.clip();
    X.fillStyle = grad(x, y, w, h, bg, hsl(hue, 60, 18)); X.fillRect(x, y, w, h);
    illus(pick(['mountain', 'wave', 'flower', 'star', 'leaf', 'fruit']), x + w * 0.1, y + h * 0.35, w * 0.8, h * 0.45, [bg, '#fff', hsl((hue + 180) % 360, 60, 45), hsl((hue + 40) % 360, 70, 70)]);
    text(pick(TITLES), x + w / 2, y + h * 0.17, w * 0.86, h * 0.12, pick(SERIF.concat(DISPLAY)), ink, { stroke: 'rgba(0,0,0,0.3)' });
    text(pick(AUTH), x + w / 2, y + h * 0.88, w * 0.8, h * 0.06, pick(SANS), ink);
    noise(x, y, w, h, 0.05);
    X.restore();
  }
  // toy and shoe boxes, wine labels, blister cards, chocolate bars, ice cream, gum
  function toybox(x, y, w, h) {
    const hue = pick(HUES), bg = hsl(hue, 90, 50), acc = hsl((hue + 180) % 360, 90, 55);
    X.save(); X.beginPath(); X.rect(x, y, w, h); X.clip();
    X.fillStyle = bg; X.fillRect(x, y, w, h);
    burst(x + w * 0.5, y + h * 0.58, Math.min(w, h) * 0.45, 14, acc);
    rrect(x + w * 0.15, y + h * 0.3, w * 0.7, h * 0.55, w * 0.05); X.fillStyle = 'rgba(255,255,255,0.85)'; X.fill();
    illus(pick(['robot', 'car', 'star', 'fruit']), x + w * 0.2, y + h * 0.33, w * 0.6, h * 0.5, [bg, acc, '#333', hsl(hue, 80, 50)]);
    text(pick(BR.toy), x + w / 2, y + h * 0.14, w * 0.9, h * 0.13, pick(['fredoka', 'secular-one', 'rubik', 'varela-round']), '#fff', { stroke: hsl(hue, 80, 25) });
    text(pick(['גיל 3+', 'גיל 6+', '8+']), x + w * 0.82, y + h * 0.92, w * 0.3, h * 0.06, 'heebo', '#fff');
    X.restore();
  }
  function shoebox(x, y, w, h) {
    const col = pick(['#e7e3da', '#20242a', '#c8a27a', '#e05a2b', '#3c5a8a', '#f1f1f1']);
    X.fillStyle = col; X.fillRect(x, y, w, h);
    const dk = col === '#20242a' || col === '#3c5a8a' || col === '#e05a2b';
    X.fillStyle = dk ? 'rgba(255,255,255,0.85)' : 'rgba(0,0,0,0.8)'; X.fillRect(x, y, w, h * 0.12);
    text(pick(BR.shoe), x + w * 0.5, y + h * 0.5, w * 0.8, h * 0.3, pick(['rubik', 'heebo', 'secular-one']), dk ? '#fff' : '#222');
    X.fillStyle = '#fff'; X.fillRect(x + w * 0.7, y + h * 0.7, w * 0.25, h * 0.22); X.fillStyle = '#333'; for (let i = 0; i < 10; i++) X.fillRect(x + w * 0.72 + i * w * 0.02, y + h * 0.73, 1, h * 0.12);
  }
  function wine(x, y, w, h) {
    const bg = pick(['#f3ecdc', '#efe6d2', '#1f1f1f', '#f8f5ee', '#7a1f2b']), dk = bg === '#1f1f1f' || bg === '#7a1f2b';
    X.fillStyle = bg; X.fillRect(x, y, w, h);
    X.strokeStyle = dk ? '#c9a84c' : '#7a1f2b'; X.lineWidth = Math.max(1, w * 0.02); X.strokeRect(x + w * 0.06, y + h * 0.05, w * 0.88, h * 0.9);
    illus(pick(['grapes', 'leaf', 'mountain']), x + w * 0.25, y + h * 0.1, w * 0.5, h * 0.35, ['#000', '#000', '#5e2750', dk ? '#c9a84c' : '#5e2750']);
    text(pick(BR.wine), x + w / 2, y + h * 0.56, w * 0.82, h * 0.13, pick(SERIF), dk ? '#e9d8a6' : '#3b0d14');
    text(pick(['קברנה סוביניון', 'מרלו', 'שרדונה', 'סוביניון בלאן', 'כרם 2023', 'רוזה', 'סירה']), x + w / 2, y + h * 0.72, w * 0.8, h * 0.08, pick(SANS), dk ? '#e9d8a6' : '#3b0d14');
    text(String(2016 + Math.floor(rnd() * 8)), x + w / 2, y + h * 0.85, w * 0.5, h * 0.08, 'frank-ruhl-libre', dk ? '#c9a84c' : '#7a1f2b');
  }
  function card(x, y, w, h, t) {
    const hue = pick(HUES);
    X.save(); X.beginPath(); X.rect(x, y, w, h); X.clip();
    X.fillStyle = t === 'tool' ? pick(['#f2c230', '#e53935', '#1565c0', '#2e7d32']) : pick(['#111', '#f5f5f5', hsl(hue, 70, 45)]); X.fillRect(x, y, w, h);
    X.fillStyle = '#ddd'; ell(x + w / 2, y + h * 0.06, w * 0.12, h * 0.025, '#222');                 // the hanging hole
    rrect(x + w * 0.12, y + h * 0.28, w * 0.76, h * 0.5, w * 0.06); X.fillStyle = 'rgba(255,255,255,0.75)'; X.fill();
    illus(t === 'tool' ? pick(['screw', 'screw', 'star']) : 'plug', x + w * 0.15, y + h * 0.3, w * 0.7, h * 0.46, ['#000', '#000', '#444', pick(['#eee', '#222', hsl(hue, 70, 50)])]);
    text(pick(t === 'tool' ? BR.tool : BR.tech), x + w / 2, y + h * 0.17, w * 0.86, h * 0.1, pick(['rubik', 'heebo', 'secular-one']), '#fff', { stroke: 'rgba(0,0,0,0.6)' });
    text(t === 'tool' ? pick(['ברגים', 'מסמרים', 'דבק', 'סרט בידוד', 'מברג', 'מנעול']) : pick(['מטען', 'כבל USB-C', 'אוזניות', 'מגן מסך', 'כיסוי', 'סוללה']), x + w / 2, y + h * 0.88, w * 0.86, h * 0.08, 'heebo', '#fff', { stroke: 'rgba(0,0,0,0.6)' });
    X.restore();
  }
  // ---- price strips, posters, stickers, menus, the LED sign
  function price(x, y, w, h) {
    const yel = rnd() < 0.55;
    X.fillStyle = yel ? '#ffe14d' : '#fdfdfb'; X.fillRect(x, y, w, h);
    X.fillStyle = yel ? '#d32f2f' : '#1e3a8a'; X.fillRect(x, y, w, h * 0.22);
    const p = (pick([4, 5, 6, 7, 8, 9, 9, 10, 12, 13, 15, 17, 19, 22, 25, 29, 35]) + pick([0.9, 0.5, 0.9, 0.0, 0.9])).toFixed(2);
    text('₪' + p, x + w * 0.38, y + h * 0.62, w * 0.7, h * 0.56, 'heebo', '#111', { w: 900 });
    text(pick(PR.boxm.concat(PR.bag, PR.can)), x + w * 0.84, y + h * 0.6, w * 0.28, h * 0.2, 'assistant', '#333', { w: 700 });
    X.fillStyle = '#000'; for (let i = 0; i < 10; i++) X.fillRect(x + w * 0.73 + i * 2, y + h * 0.82, 1, h * 0.12);
  }
  function poster(x, y, w, h, i) {
    const P = [
      () => { X.fillStyle = '#e53935'; X.fillRect(x, y, w, h); burst(x + w / 2, y + h * 0.55, w * 0.42, 16, '#ffeb3b'); text('מבצע!', x + w / 2, y + h * 0.17, w * 0.9, h * 0.15, 'secular-one', '#fff', { stroke: '#8e0000' });
        text('2 ב-', x + w * 0.62, y + h * 0.5, w * 0.4, h * 0.11, 'heebo', '#c62828'); text('₪10', x + w * 0.45, y + h * 0.62, w * 0.6, h * 0.18, 'heebo', '#c62828', { w: 900 });
        text('על כל החטיפים', x + w / 2, y + h * 0.9, w * 0.9, h * 0.07, 'rubik', '#fff'); },
      () => { X.fillStyle = '#fff8e1'; X.fillRect(x, y, w, h); X.fillStyle = '#2e7d32'; X.fillRect(x, y, w, h * 0.25); text('משלוחים', x + w / 2, y + h * 0.13, w * 0.9, h * 0.13, 'secular-one', '#fff');
        text('עד הבית', x + w / 2, y + h * 0.36, w * 0.9, h * 0.1, 'rubik', '#2e7d32'); illus('car', x + w * 0.1, y + h * 0.45, w * 0.8, h * 0.3, ['', '', '', '#2e7d32']); text('03-555-0123', x + w / 2, y + h * 0.86, w * 0.9, h * 0.09, 'heebo', '#111', { w: 900 }); },
      () => { X.fillStyle = grad(x, y, w, h, '#4e342e', '#1b0f0b'); X.fillRect(x, y, w, h); illus('cup', x + w * 0.15, y + h * 0.3, w * 0.7, h * 0.35, ['', '', '#3e2215', '#f5f0e6']);
        text('קפה + מאפה', x + w / 2, y + h * 0.14, w * 0.9, h * 0.1, 'suez-one', '#ffe0b2'); text('₪15', x + w / 2, y + h * 0.8, w * 0.7, h * 0.16, 'heebo', '#ffcc80', { w: 900 }); },
      () => { X.fillStyle = '#1565c0'; X.fillRect(x, y, w, h); text('פתוח', x + w / 2, y + h * 0.3, w * 0.9, h * 0.2, 'secular-one', '#fff'); text('24/7', x + w / 2, y + h * 0.58, w * 0.8, h * 0.22, 'heebo', '#ffeb3b', { w: 900 });
        text('כל השבוע', x + w / 2, y + h * 0.85, w * 0.8, h * 0.08, 'rubik', '#fff'); },
      () => { X.fillStyle = '#fff'; X.fillRect(x, y, w, h); X.fillStyle = '#ff6f00'; X.beginPath(); X.moveTo(x, y); X.lineTo(x + w, y); X.lineTo(x + w, y + h * 0.4); X.lineTo(x, y + h * 0.55); X.fill();
        text('חדש!', x + w / 2, y + h * 0.18, w * 0.8, h * 0.17, 'secular-one', '#fff'); illus('fruit', x + w * 0.15, y + h * 0.5, w * 0.7, h * 0.3, []); text('מיצים טבעיים', x + w / 2, y + h * 0.9, w * 0.9, h * 0.08, 'rubik', '#e65100'); },
      () => { X.fillStyle = '#ffeb3b'; X.fillRect(x, y, w, h); text('הנחה', x + w / 2, y + h * 0.2, w * 0.8, h * 0.13, 'secular-one', '#d32f2f'); text('30%', x + w / 2, y + h * 0.5, w * 0.9, h * 0.32, 'heebo', '#d32f2f', { w: 900 });
        text('על הקולקציה', x + w / 2, y + h * 0.82, w * 0.9, h * 0.08, 'rubik', '#222'); },
      () => { X.fillStyle = '#212121'; X.fillRect(x, y, w, h); text('SALE', x + w / 2, y + h * 0.3, w * 0.9, h * 0.25, 'rubik', '#fff', { w: 900 }); text('סוף עונה', x + w / 2, y + h * 0.6, w * 0.8, h * 0.1, 'heebo', '#ff5252'); text('עד 50%-', x + w / 2, y + h * 0.78, w * 0.8, h * 0.1, 'heebo', '#fff'); },
      () => { X.fillStyle = '#e8f5e9'; X.fillRect(x, y, w, h); illus('plus', x + w * 0.3, y + h * 0.08, w * 0.4, h * 0.3, ['', '', '', '#2e7d32']); text('בית מרקחת', x + w / 2, y + h * 0.5, w * 0.9, h * 0.1, 'rubik', '#1b5e20');
        text('מבצע ויטמינים', x + w / 2, y + h * 0.65, w * 0.9, h * 0.08, 'heebo', '#c62828'); text('1+1', x + w / 2, y + h * 0.82, w * 0.6, h * 0.14, 'heebo', '#c62828', { w: 900 }); },
      () => { X.fillStyle = '#fce4ec'; X.fillRect(x, y, w, h); illus('flower', x + w * 0.15, y + h * 0.15, w * 0.7, h * 0.4, ['', '', '', '#ec407a']); text('זר ב-₪49', x + w / 2, y + h * 0.7, w * 0.9, h * 0.12, 'suez-one', '#ad1457'); },
      () => { X.fillStyle = '#263238'; X.fillRect(x, y, w, h); text('תיקון מסכים', x + w / 2, y + h * 0.2, w * 0.9, h * 0.1, 'heebo', '#fff'); text('תוך שעה', x + w / 2, y + h * 0.36, w * 0.9, h * 0.09, 'rubik', '#4fc3f7');
        illus('plug', x + w * 0.25, y + h * 0.45, w * 0.5, h * 0.35, ['', '', '', '#eceff1']); },
      () => { X.fillStyle = '#fff3e0'; X.fillRect(x, y, w, h); text('בורקס חם', x + w / 2, y + h * 0.2, w * 0.9, h * 0.12, 'suez-one', '#e65100'); for (let k = 0; k < 5; k++) ell(x + w * (0.25 + 0.12 * k), y + h * 0.5, w * 0.1, h * 0.06, '#e0a04a');
        text('כל הבוקר', x + w / 2, y + h * 0.8, w * 0.8, h * 0.09, 'rubik', '#6d4c41'); },
      () => { X.fillStyle = '#e3f2fd'; X.fillRect(x, y, w, h); text('גלידה', x + w / 2, y + h * 0.18, w * 0.9, h * 0.15, 'fredoka', '#1565c0'); for (let k = 0; k < 3; k++) ell(x + w * (0.3 + 0.2 * k), y + h * 0.5, w * 0.1, w * 0.1, pick(['#f8bbd0', '#fff59d', '#a5d6a7', '#d7ccc8']));
        text('3 כדורים ₪20', x + w / 2, y + h * 0.8, w * 0.9, h * 0.09, 'heebo', '#c62828'); },
    ];
    X.save(); X.beginPath(); X.rect(x, y, w, h); X.clip(); P[i % P.length](); noise(x, y, w, h, 0.04); X.restore();
  }
  function sticker(x, y, w, h, i) {
    X.save(); X.beginPath(); X.rect(x, y, w, h); X.clip();
    if (i === 0) { X.fillStyle = '#fff'; X.fillRect(x, y, w, h); text('כאן משלמים', x + w / 2, y + h * 0.15, w * 0.9, h * 0.12, 'heebo', '#333'); text('באשראי', x + w / 2, y + h * 0.3, w * 0.9, h * 0.12, 'heebo', '#333');
      for (let k = 0; k < 3; k++) { rrect(x + w * (0.08 + k * 0.3), y + h * 0.5, w * 0.26, h * 0.3, w * 0.03); X.fillStyle = ['#1a237e', '#ef6c00', '#2e7d32'][k]; X.fill(); X.fillStyle = '#ffd54f'; X.fillRect(x + w * (0.12 + k * 0.3), y + h * 0.58, w * 0.06, h * 0.06); } }
    else if (i === 1) { X.fillStyle = '#fafafa'; X.fillRect(x, y, w, h); text('שעות פתיחה', x + w / 2, y + h * 0.1, w * 0.9, h * 0.08, 'rubik', '#111');
      const L = ['א׳-ה׳  7:00 - 23:00', 'ו׳  7:00 - 15:00', 'שבת  סגור']; L.forEach((t, k) => text(t, x + w / 2, y + h * (0.32 + k * 0.17), w * 0.9, h * 0.08, 'assistant', '#333', { w: 700 })); }
    else if (i === 2) { ell(x + w / 2, y + h / 2, w * 0.48, h * 0.48, '#c62828'); text('ברוכים', x + w / 2, y + h * 0.4, w * 0.8, h * 0.18, 'secular-one', '#fff'); text('הבאים', x + w / 2, y + h * 0.62, w * 0.8, h * 0.18, 'secular-one', '#fff'); }
    else if (i === 3) { X.fillStyle = '#fff'; X.fillRect(x, y, w, h); X.fillStyle = '#c62828'; X.fillRect(x, y + h * 0.3, w, h * 0.4); text('משוך', x + w / 2, y + h / 2, w * 0.8, h * 0.3, 'heebo', '#fff'); }
    else if (i === 4) { X.fillStyle = '#fff'; X.fillRect(x, y, w, h); X.fillStyle = '#2e7d32'; X.fillRect(x, y + h * 0.3, w, h * 0.4); text('דחוף', x + w / 2, y + h / 2, w * 0.8, h * 0.3, 'heebo', '#fff'); }
    else { X.fillStyle = '#ffeb3b'; X.fillRect(x, y, w, h); text('מצלמות', x + w / 2, y + h * 0.35, w * 0.9, h * 0.2, 'heebo', '#111'); text('במקום', x + w / 2, y + h * 0.62, w * 0.9, h * 0.2, 'heebo', '#111'); }
    X.restore();
  }
  const MENUS = {
    falafel: ['פלאפל', [['מנה בפיתה', 18], ['חצי מנה', 14], ['בלאפה', 24], ['צלחת', 38], ['צ\'יפס', 12], ['שתייה', 8]]],
    shawarma: ['שווארמה', [['בפיתה', 42], ['בלאפה', 48], ['בבאגט', 46], ['צלחת', 62], ['צ\'יפס', 14], ['שתייה', 8]]],
    hummus: ['חומוס', [['חומוס פול', 32], ['חומוס מסבחה', 34], ['חומוס פטריות', 36], ['שקשוקה', 38], ['פלאפל (5)', 10], ['לימונדה', 10]]],
    pizza: ['פיצה', [['משולש', 12], ['מגש משפחתי', 55], ['תוספת', 5], ['פוקאצ\'ה', 18], ['קולה', 8], ['מגש + שתייה', 62]]],
    sushi: ['סושי', [['אינסייד אאוט', 36], ['ניגירי (2)', 22], ['קומבינציה', 79], ['מרק מיסו', 16], ['אדממה', 18], ['תה ירוק', 9]]],
    borekas: ['בורקס', [['בורקס גבינה', 14], ['בורקס תפו"א', 12], ['ביצה + חמוצים', 4], ['ג\'חנון', 22], ['אשתורה', 9], ['קפה', 9]]],
    juice: ['מיצים', [['תפוזים', 16], ['גזר', 16], ['תפוח-סלרי', 19], ['שייק פירות', 24], ['לימונענע', 14], ['קפה קר', 15]]],
    ice: ['גלידה', [['כדור', 12], ['2 כדורים', 20], ['3 כדורים', 26], ['גביע גדול', 30], ['מילקשייק', 24], ['ופל', 8]]],
    coffee: ['קפה', [['אספרסו', 9], ['הפוך', 13], ['אמריקנו', 11], ['קפה קר', 15], ['קרואסון', 12], ['עוגה', 18]]],
    bakery: ['מאפייה', [['חלה', 16], ['לחם שאור', 24], ['רוגלך (ק"ג)', 60], ['קרואסון', 9], ['בייגלה', 7], ['עוגת שמרים', 42]]],
    cake: ['קונדיטוריה', [['עוגת גבינה', 26], ['אקלר', 14], ['טארט פירות', 22], ['מוס שוקולד', 24], ['עוגה שלמה', 160], ['קפה', 11]]],
    rest: ['מסעדה', [['שניצל', 58], ['סלט עונתי', 46], ['פסטה', 54], ['המבורגר', 64], ['ארוחת בוקר', 69], ['קינוח', 34]]],
  };
  function menu(x, y, w, h, key, style) {
    const [title, items] = MENUS[key];
    X.save(); X.beginPath(); X.rect(x, y, w, h); X.clip();
    const chalk = style === 0;
    X.fillStyle = chalk ? '#1f2a24' : style === 1 ? '#111' : '#fff7e6'; X.fillRect(x, y, w, h);
    if (chalk) noise(x, y, w, h, 0.08, w * h / 3);
    const ink = chalk ? '#f2f2ee' : style === 1 ? '#fff' : '#3e2723', acc = chalk ? '#ffd54f' : style === 1 ? '#ffb300' : '#c62828';
    if (!chalk) { X.fillStyle = acc; X.fillRect(x, y, w, h * 0.2); }
    text(title, x + w / 2, y + h * 0.1, w * 0.8, h * 0.13, chalk ? 'amatic-sc' : pick(['secular-one', 'suez-one']), chalk ? acc : '#fff', { w: 700 });
    items.forEach(([n, p], k) => {
      const col = k % 2, row = Math.floor(k / 2), cx = x + (col ? 0.27 : 0.73) * w, cy = y + h * (0.33 + row * 0.22);
      ell(cx + w * 0.15, cy, h * 0.07, h * 0.07, pick(['#e0a04a', '#c0392b', '#8bc34a', '#f5d58a', '#795548']));
      text(n, cx - w * 0.02, cy - h * 0.035, w * 0.28, h * 0.07, chalk ? 'amatic-sc' : 'rubik', ink, { w: 700 });
      text('₪' + p, cx - w * 0.02, cy + h * 0.05, w * 0.2, h * 0.07, 'heebo', acc, { w: 900 });
    });
    X.restore();
  }
  function led(x, y, w, h) {
    X.fillStyle = '#060606'; X.fillRect(x, y, w, h);
    // the word drawn small, then shown as round LEDs
    const t = document.createElement('canvas'); t.width = 60; t.height = 20; const T = t.getContext('2d');
    T.fillStyle = '#000'; T.fillRect(0, 0, 60, 20); T.fillStyle = '#fff'; T.font = "900 17px 'heebo'"; T.textAlign = 'center'; T.textBaseline = 'middle'; T.direction = 'rtl'; T.fillText('פתוח', 30, 11);
    const d = T.getImageData(0, 0, 60, 20).data, sx = w / 60, sy = h / 20;
    for (let j = 0; j < 20; j++) for (let i = 0; i < 60; i++) { const on = d[(j * 60 + i) * 4] > 110, edge = i < 2 || i > 57 || j < 1 || j > 18;
      ell(x + (i + 0.5) * sx, y + (j + 0.5) * sy, sx * 0.38, sy * 0.38, on ? '#ff3b2f' : edge ? '#2a6cff' : '#1a0806'); }
  }
  // ---- swatches: the fixtures' colours (flat) and surfaces
  const SW = {
    white: '#f3f2ee', offwhite: '#e6e3dc', grey: '#a9adb2', midgrey: '#7b8087', dark: '#3a3d42', black: '#16171a', chrome: '#c9ced4', steel: '#9da3aa',
    woodlight: '#c69c6d', wooddark: '#6b4a32', red: '#c62828', blue: '#1e4f9c', green: '#2e7d32', yellow: '#f2c230', orange: '#ef6c00', teal: '#00897b',
    pink: '#ec407a', purple: '#6a1b9a', cream: '#f3e5c0', beige: '#d7c4a3', brown: '#6d4c41', mint: '#a5d6a7', sky: '#90caf9', rubber: '#26272a',
    fridgein: '#eef3f6', lightpanel: '#ffffff', screen: '#0d1b2a', gold: '#c9a84c', silver: '#d5d8dc', copper: '#b8733f', glassdark: '#202a33',
    skin: '#d9a77c', crust: '#c98a3e', bread: '#e2b26a', dough: '#f3dfb5', meat: '#8d4a2a', falafel: '#6b4a1f', salad: '#4c8c2f', tomato: '#d63a2a',
    cucumber: '#3f7d2c', onion: '#e8d9c0', lemon: '#f5d02a', orangef: '#f28c1e', apple: '#c62828', applegr: '#8bc34a', banana: '#f2d24b', potato: '#b08a5a',
    eggplant: '#4a2448', carrot: '#ef7d1a', pepperr: '#d32f2f', peppery: '#fbc02d', avocado: '#4b6b2a', grape: '#5e2750', watermelon: '#2e6b2c', melon: '#e9c46a',
    rice: '#f6f0dc', hummus: '#e8d3a3', tahini: '#d9c49c', icecr1: '#f8bbd0', icecr2: '#fff59d', icecr3: '#a5d6a7', icecr4: '#d7ccc8', icecr5: '#8d6e63', icecr6: '#ffffff',
    jean: '#3b5578', jean2: '#5677a0', khaki: '#a08f6a', olive: '#5d6b3a', navy: '#1f2a44', maroon: '#6d1f2b', mustard: '#c9a227', coral: '#ef7c6b', lilac: '#b39ddb',
    leaf: '#3d7a32', stem: '#5c8a3a', rose: '#d81b60', sunfl: '#fbc02d', lily: '#f8f4ec', tulip: '#e53935', lavender: '#9575cd', soil: '#4a3424',
    tilew: '#ecebe6', tileg: '#b9bcbe', marble: '#e9e6e0', terra: '#b5653a', concrete: '#9a968f', mirror: '#cfd8dc', towel: '#f5f5f5', cape: '#263238', water: '#6fa8c8',
  };
  for (const [k, c] of Object.entries(SW)) add('sw:' + k, 16, 16, (x, y, w, h) => { X.fillStyle = c; X.fillRect(x, y, w, h); });
  const tex = {
    wood: (x, y, w, h) => { X.fillStyle = '#b48658'; X.fillRect(x, y, w, h); for (let i = 0; i < 60; i++) { X.strokeStyle = `rgba(${90 + rnd() * 40},${55 + rnd() * 30},${30 + rnd() * 20},${0.25 + rnd() * 0.35})`; X.lineWidth = rr(0.5, 2.2);
      const yy = y + rnd() * h; X.beginPath(); X.moveTo(x, yy); for (let k = 0; k <= 8; k++) X.lineTo(x + w * k / 8, yy + Math.sin(k * 0.7 + yy) * 2.5); X.stroke(); } noise(x, y, w, h, 0.06); },
    wooddk: (x, y, w, h) => { X.fillStyle = '#5b3c26'; X.fillRect(x, y, w, h); for (let i = 0; i < 60; i++) { X.strokeStyle = `rgba(${30 + rnd() * 30},${18 + rnd() * 15},${8 + rnd() * 10},${0.3 + rnd() * 0.4})`; X.lineWidth = rr(0.5, 2);
      const yy = y + rnd() * h; X.beginPath(); X.moveTo(x, yy); for (let k = 0; k <= 8; k++) X.lineTo(x + w * k / 8, yy + Math.sin(k * 0.9 + yy) * 2); X.stroke(); } noise(x, y, w, h, 0.05); },
    brushed: (x, y, w, h) => { X.fillStyle = '#a7adb4'; X.fillRect(x, y, w, h); for (let i = 0; i < 300; i++) { { const v = rnd() < 0.5 ? 0 : 255; X.fillStyle = `rgba(${v},${v},${v},${0.05 + rnd() * 0.08})`; } X.fillRect(x, y + rnd() * h, w, 1); } },
    floor: (x, y, w, h) => { const n = 4, s = w / n; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const v = 228 + Math.floor(rnd() * 14); X.fillStyle = `rgb(${v},${v - 3},${v - 8})`; X.fillRect(x + i * s, y + j * s, s, s); }
      X.fillStyle = '#b9b4aa'; for (let i = 0; i <= n; i++) { X.fillRect(x + i * s - 1, y, 2, h); X.fillRect(x, y + i * s - 1, w, 2); } noise(x, y, w, h, 0.05); },
    terrazzo: (x, y, w, h) => { X.fillStyle = '#d9d3c7'; X.fillRect(x, y, w, h); for (let i = 0; i < 500; i++) ell(x + rnd() * w, y + rnd() * h, rr(0.6, 3), rr(0.6, 2.2), pick(['#8d8a84', '#b08a64', '#5f6a6e', '#e9e5dc', '#a33', '#6b7d5a']), rnd() * 3); },
    mosaic: (x, y, w, h) => { const s = w / 16; for (let i = 0; i < 16; i++) for (let j = 0; j < 16; j++) { X.fillStyle = hsl(195 + rr(-12, 12), rr(25, 45), rr(40, 58)); X.fillRect(x + i * s + 0.5, y + j * s + 0.5, s - 1, s - 1); } },
    fabric: (x, y, w, h) => { X.fillStyle = '#ddd'; X.fillRect(x, y, w, h); for (let i = 0; i < w; i += 2) { X.fillStyle = 'rgba(0,0,0,0.08)'; X.fillRect(x + i, y, 1, h); X.fillRect(x, y + i, w, 1); } noise(x, y, w, h, 0.07); },
    stripes: (x, y, w, h) => { for (let i = 0; i < 16; i++) { X.fillStyle = i % 2 ? '#f5f5f5' : '#1f2a44'; X.fillRect(x, y + i * h / 16, w, h / 16); } },
    checks: (x, y, w, h) => { X.fillStyle = '#b71c1c'; X.fillRect(x, y, w, h); X.fillStyle = 'rgba(255,255,255,0.35)'; for (let i = 0; i < 8; i++) { X.fillRect(x + i * w / 8, y, w / 24, h); X.fillRect(x, y + i * h / 8, w, h / 24); } },
    denim: (x, y, w, h) => { X.fillStyle = '#3b5578'; X.fillRect(x, y, w, h); for (let i = -h; i < w; i += 2) { X.strokeStyle = 'rgba(255,255,255,0.08)'; X.beginPath(); X.moveTo(x + i, y + h); X.lineTo(x + i + h, y); X.stroke(); } noise(x, y, w, h, 0.08); },
    crate: (x, y, w, h) => { X.fillStyle = '#c59a62'; X.fillRect(x, y, w, h); for (let i = 0; i < 4; i++) { X.fillStyle = 'rgba(70,40,15,0.6)'; X.fillRect(x, y + (i + 0.82) * h / 4, w, h / 18); } noise(x, y, w, h, 0.08); },
    pegboard: (x, y, w, h) => { X.fillStyle = '#e9e4d8'; X.fillRect(x, y, w, h); for (let i = 0; i < 16; i++) for (let j = 0; j < 16; j++) ell(x + (i + 0.5) * w / 16, y + (j + 0.5) * h / 16, 1.3, 1.3, '#6d675d'); },
    slatwall: (x, y, w, h) => { X.fillStyle = '#f1efea'; X.fillRect(x, y, w, h); for (let j = 0; j < 8; j++) { X.fillStyle = '#9a968f'; X.fillRect(x, y + (j + 0.5) * h / 8, w, 2); } },
    menuboard: (x, y, w, h) => { X.fillStyle = '#222'; X.fillRect(x, y, w, h); },
  };
  for (const [k, f] of Object.entries(tex)) add('tx:' + k, 128, 128, f);
  // ---- the designs, by kind (counts, pixel sizes)
  const KINDS = [['cereal', 14, 96, 136], ['boxm', 30, 80, 108], ['boxs', 26, 56, 74], ['boxw', 12, 112, 48], ['bag', 20, 92, 130], ['bags', 12, 64, 88],
    ['choc', 14, 96, 48], ['ice', 10, 96, 52], ['jug', 10, 64, 76], ['tp', 5, 120, 100], ['shampoo', 16, 44, 104], ['carton', 12, 80, 112]];
  for (const [k, n, w, h] of KINDS) for (let i = 0; i < n; i++) add(k, w, h, (x, y, w, h) => pack(k, x, y, w, h));
  const WRAPS = [['can', 16, 160, 92], ['canf', 14, 160, 64], ['bottle', 16, 160, 48], ['bottles', 14, 128, 42], ['jar', 14, 152, 40], ['tub', 12, 128, 36]];
  for (const [k, n, w, h] of WRAPS) for (let i = 0; i < n; i++) add(k, w, h, (x, y, w, h) => wrap(k, x, y, w, h));
  for (let i = 0; i < 60; i++) add('spine', 18, 128, spine);
  for (let i = 0; i < 18; i++) add('cover', 72, 104, cover);
  for (let i = 0; i < 14; i++) add('toybox', 104, 124, toybox);
  for (let i = 0; i < 8; i++) add('shoebox', 80, 48, shoebox);
  for (let i = 0; i < 14; i++) add('wine', 48, 60, wine);
  for (let i = 0; i < 12; i++) add('cardtech', 56, 92, (x, y, w, h) => card(x, y, w, h, 'tech'));
  for (let i = 0; i < 12; i++) add('cardtool', 56, 92, (x, y, w, h) => card(x, y, w, h, 'tool'));
  for (let i = 0; i < 48; i++) add('price', 96, 40, price);
  for (let i = 0; i < 12; i++) add('poster', 240, 336, (x, y, w, h) => poster(x, y, w, h, i));
  for (let i = 0; i < 6; i++) add('sticker', 128, 128, (x, y, w, h) => sticker(x, y, w, h, i));
  Object.keys(MENUS).forEach((k, i) => add('menu:' + k, 384, 240, (x, y, w, h) => menu(x, y, w, h, k, i % 3)));
  add('led', 300, 100, led);

  // pack: tallest first, in shelves
  X.fillStyle = '#808080'; X.fillRect(0, 0, ATLAS_W, ATLAS_H);
  queue.sort((a, b) => b.h - a.h || b.w - a.w);
  let sx = 0, sy = 0, sh = 0;
  for (const q of queue) {
    const w = q.w + 2 * PAD, h = q.h + 2 * PAD;
    if (sx + w > ATLAS_W) { sx = 0; sy += sh; sh = 0; }
    if (sy + h > ATLAS_H) throw new Error('atlas full at ' + q.kind);
    const x = sx + PAD, y = sy + PAD;
    q.fn(x, y, q.w, q.h);
    // the gutter: the design's edge pixels repeated outwards (no bleeding from the neighbours in the mipmaps)
    const id = X.getImageData(x, y, q.w, q.h);
    X.putImageData(id, x - PAD, y);  X.putImageData(id, x + PAD, y); X.putImageData(id, x, y - PAD); X.putImageData(id, x, y + PAD);
    X.putImageData(id, x, y);
    const key = q.kind.includes(':') ? q.kind : q.kind;
    const n = (OUT.kinds[q.kind] = OUT.kinds[q.kind] || []).length;
    const name = q.kind.includes(':') ? q.kind : q.kind + n;
    OUT.kinds[q.kind].push(name);
    OUT.items[name] = [x, y, q.w, q.h];
    sx += w; sh = Math.max(sh, h);
  }
  OUT.used = [ATLAS_W, sy + sh];
  return { url: cv.toDataURL('image/jpeg', 0.9), json: OUT };
}

(async () => {
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--no-sandbox'] });
  const page = await browser.newPage();
  await page.setContent(`<html><head><style>${fontFaces()}</style></head><body>` +
    Object.keys(FONTS).map(f => `<span style="font-family:'${f}';font-weight:900">אבג abc</span><span style="font-family:'${f}';font-weight:400">אבג abc</span>`).join('') + '</body></html>');
  await page.evaluate(async () => { await document.fonts.ready; for (const f of document.fonts) await f.load().catch(() => {}); });
  const loaded = await page.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').length);
  const r = await page.evaluate(draw, [ATLAS_W, ATLAS_H]).catch(e => { console.error(e); process.exit(1); });
  fs.mkdirSync(OUTDIR, { recursive: true });
  fs.writeFileSync(path.join(OUTDIR, 'labels.jpg'), Buffer.from(r.url.split(',')[1], 'base64'));
  fs.writeFileSync(path.join(OUTDIR, 'labels.json'), JSON.stringify(r.json));
  console.log('fonts loaded', loaded, '; designs', Object.keys(r.json.items).length, '; atlas used', r.json.used.join(' x '),
    '; kinds', Object.entries(r.json.kinds).filter(([k]) => !k.includes(':')).map(([k, v]) => k + ' ' + v.length).join(', '));
  await browser.close();
})();

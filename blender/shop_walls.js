// The things on a shop's walls and ceiling, drawn in a browser's canvas (Hebrew right to left, real typefaces):
// the framed business licence and kashrut certificate, the no-smoking sign, the lit exit sign, the fire
// extinguisher's sign, sockets and a light switch, the breaker panel's door, a wall clock, a calendar, the smoke
// detector, a ceiling speaker and a return-air grille, the door mat; and the marks of use, drawn on white for the
// game to multiply over the surfaces: water stains for the ceiling tiles, scuffs for the walls. The institutions
// and the businesses are invented (the city is Sunset Bay, "מפרץ השקיעה").
//
//   node blender/shop_walls.js FONTDIR OUTDIR        (Playwright's Chromium; FONTDIR as for shop_labels.js)
//
// Writes OUTDIR/shopwall.jpg (W x H) and OUTDIR/shopwall.json: each thing's rectangle in pixels (x, y, w, h, from the
// top left). A separate atlas from labels.jpg, so the kit's UVs into that one stay as they are.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const FONTDIR = process.argv[2], OUTDIR = process.argv[3];
const W = 2048, H = 1280;
const FONTS = { heebo: [400, 700, 900], rubik: [400, 700, 900], 'frank-ruhl-libre': [400, 700, 900], 'david-libre': [400, 700], assistant: [400, 700] };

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

function draw([W, H]) {
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const X = cv.getContext('2d');
  let seed = 11;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  const rr = (a, b) => a + (b - a) * rnd();
  function text(t, cx, cy, maxW, px, f, col, w) {
    let s = px;
    const set = () => { X.font = `${w || 700} ${s.toFixed(1)}px '${f}'`; };
    set();
    while (X.measureText(t).width > maxW && s > 5) { s *= 0.94; set(); }
    X.direction = /[֐-׿]/.test(t) ? 'rtl' : 'ltr';
    X.textAlign = 'center'; X.textBaseline = 'middle'; X.fillStyle = col; X.fillText(t, cx, cy);
  }
  function rect(x, y, w, h, c) { X.fillStyle = c; X.fillRect(x, y, w, h); }
  function circle(x, y, r, c, stroke, lw) { X.beginPath(); X.arc(x, y, r, 0, Math.PI * 2); if (stroke) { X.lineWidth = lw || 2; X.strokeStyle = c; X.stroke(); } else { X.fillStyle = c; X.fill(); } }
  function noise(x, y, w, h, a) { const id = X.getImageData(x, y, w, h), d = id.data; for (let i = 0; i < d.length; i += 4) { const n = (rnd() - 0.5) * 255 * a; d[i] += n; d[i + 1] += n; d[i + 2] += n; } X.putImageData(id, x, y); }
  function lines(x, y, w, n, gap, c, h) { for (let i = 0; i < n; i++) { const lw = w * rr(0.55, 1); rect(x + w - lw, y + i * gap, lw, h || 3, c); } }   // (fine print, right-aligned)
  function scribble(x, y, w, h, c) { X.beginPath(); X.moveTo(x, y + h / 2); for (let i = 1; i <= 14; i++) X.lineTo(x + w * i / 14, y + h / 2 + Math.sin(i * 1.9 + rnd()) * h / 2 * rr(0.4, 1)); X.strokeStyle = c; X.lineWidth = 1.6; X.stroke(); }
  function stamp(cx, cy, r, c, t1, t2) {
    X.save(); X.globalAlpha = 0.8; circle(cx, cy, r, c, true, 3); circle(cx, cy, r * 0.72, c, true, 1.5);
    text(t1, cx, cy - r * 0.05, r * 1.25, r * 0.36, 'heebo', c, 900); if (t2) text(t2, cx, cy + r * 0.42, r * 1.0, r * 0.18, 'heebo', c, 700); X.restore();
  }
  const D = {};
  // the framed licence: a black frame, a white mat, the municipality's paper
  D.licence = (x, y, w, h) => {
    rect(x, y, w, h, '#1c1c1e'); rect(x + 12, y + 12, w - 24, h - 24, '#f4f3ee'); const px = x + 30, py = y + 30, pw = w - 60, ph = h - 60;
    rect(px, py, pw, ph, '#fbfaf4'); noise(px, py, pw, ph, 0.03);
    // the city's mark: a sun over waves
    const cx = px + pw / 2; circle(cx, py + 34, 16, '#1f4e8c'); rect(cx - 22, py + 34, 44, 18, '#fbfaf4');
    for (let k = 0; k < 2; k++) { X.beginPath(); for (let i = 0; i <= 20; i++) X.lineTo(cx - 22 + i * 2.2, py + 40 + k * 6 + Math.sin(i * 0.9) * 2); X.strokeStyle = '#1f4e8c'; X.lineWidth = 2; X.stroke(); }
    text('עיריית מפרץ השקיעה', cx, py + 66, pw - 20, 15, 'heebo', '#1f4e8c', 700);
    text('רישיון עסק', cx, py + 100, pw - 30, 34, 'frank-ruhl-libre', '#111', 900);
    text('לפי חוק רישוי עסקים', cx, py + 126, pw - 30, 12, 'heebo', '#444', 400);
    const fields = ['שם העסק', 'מהות העסק', 'כתובת', 'בעל הרישיון'];
    fields.forEach((f, i) => { const yy = py + 152 + i * 26; text(f + ':', px + pw - 46, yy, 80, 12, 'heebo', '#222', 700); rect(px + 16, yy + 7, pw - 100, 1.2, '#999'); scribble(px + 40, yy - 6, pw - 150, 10, '#23305e'); });
    text('מס׳ 4512/26     בתוקף עד 31.12.2027', cx, py + 254, pw - 20, 11, 'heebo', '#333', 700);
    lines(px + 16, py + 270, pw - 32, 2, 9, '#b7b4ab', 2.5);
    stamp(px + 48, py + ph - 32, 26, '#2a4ea0', 'מפרץ', 'רישוי עסקים'); scribble(px + pw - 120, py + ph - 40, 90, 18, '#1b1b40');
  };
  // the kashrut certificate: a gilt frame, cream paper, the local rabbinate (invented)
  D.kosher = (x, y, w, h) => {
    const g = X.createLinearGradient(x, y, x + w, y + h); g.addColorStop(0, '#8a6a2e'); g.addColorStop(0.5, '#c9a95a'); g.addColorStop(1, '#7a5a22');
    X.fillStyle = g; X.fillRect(x, y, w, h); rect(x + 14, y + 14, w - 28, h - 28, '#f6efd9'); const px = x + 24, py = y + 24, pw = w - 48, ph = h - 48;
    X.strokeStyle = '#8a1c1c'; X.lineWidth = 2; X.strokeRect(px + 6, py + 6, pw - 12, ph - 12); noise(px, py, pw, ph, 0.03);
    text('בס״ד', px + pw - 26, py + 20, 40, 11, 'david-libre', '#333', 700);
    text('הרבנות המקומית מפרץ השקיעה', px + pw / 2, py + 44, pw - 30, 14, 'david-libre', '#222', 700);
    text('תעודת כשרות', px + pw / 2, py + 84, pw - 30, 36, 'frank-ruhl-libre', '#8a1c1c', 900);
    circle(px + pw / 2, py + 150, 38, '#8a1c1c', true, 3); text('כשר', px + pw / 2, py + 150, 60, 30, 'frank-ruhl-libre', '#8a1c1c', 900);
    text('בהשגחה תמידית', px + pw / 2, py + 204, pw - 40, 14, 'david-libre', '#222', 700);
    lines(px + 24, py + 224, pw - 48, 4, 10, '#b8a98a', 2.5);
    text('בתוקף עד: ל׳ אלול תשפ״ז', px + pw / 2, py + 270, pw - 40, 12, 'david-libre', '#333', 700);
    stamp(px + 54, py + ph - 36, 26, '#5b2a86', 'רבנות', 'מפרץ השקיעה'); scribble(px + pw - 120, py + ph - 42, 90, 18, '#1b1b40');
  };
  D.nosmoke = (x, y, w, h) => {
    rect(x, y, w, h, '#fbfbf8'); X.strokeStyle = '#d0d0cc'; X.lineWidth = 3; X.strokeRect(x + 2, y + 2, w - 4, h - 4);
    const cx = x + w / 2, cy = y + 78, r = 58;
    rect(cx - 42, cy - 6, 70, 14, '#1b1b1b'); rect(cx + 28, cy - 6, 14, 14, '#c7742c');
    X.beginPath(); X.moveTo(cx + 36, cy - 10); X.bezierCurveTo(cx + 26, cy - 24, cx + 46, cy - 30, cx + 36, cy - 44); X.strokeStyle = '#1b1b1b'; X.lineWidth = 3; X.stroke();
    circle(cx, cy, r, '#d21f26', true, 11); X.beginPath(); X.moveTo(cx - r * 0.7, cy - r * 0.7); X.lineTo(cx + r * 0.7, cy + r * 0.7); X.strokeStyle = '#d21f26'; X.lineWidth = 11; X.stroke();
    text('העישון אסור', cx, y + 166, w - 20, 26, 'heebo', '#111', 900);
    text('NO SMOKING · על פי החוק', cx, y + 196, w - 24, 12, 'heebo', '#333', 700);
  };
  // the exit sign (lit from inside: the game makes it glow)
  D.exit = (x, y, w, h) => {
    rect(x, y, w, h, '#0b8f47'); rect(x + 6, y + 6, w - 12, h - 12, '#0f9a4e');
    const fx = x + 70, fy = y + h / 2;
    X.fillStyle = '#fff'; rect(fx - 54, fy - 40, 46, 80, '#fff'); rect(fx - 48, fy - 34, 34, 74, '#0f9a4e');      // (the door)
    circle(fx + 10, fy - 30, 9, '#fff');
    X.strokeStyle = '#fff'; X.lineCap = 'round'; X.lineWidth = 11;
    X.beginPath(); X.moveTo(fx + 6, fy - 16); X.lineTo(fx - 4, fy + 10); X.lineTo(fx - 22, fy + 34); X.moveTo(fx - 4, fy + 10); X.lineTo(fx + 16, fy + 22); X.lineTo(fx + 12, fy + 40);
    X.moveTo(fx + 6, fy - 12); X.lineTo(fx - 16, fy - 2); X.moveTo(fx + 4, fy - 12); X.lineTo(fx + 24, fy - 2); X.stroke();
    X.beginPath(); X.moveTo(x + w - 30, fy); X.lineTo(x + w - 70, fy - 26); X.lineTo(x + w - 70, fy + 26); X.closePath(); X.fillStyle = '#fff'; X.fill(); rect(x + w - 112, fy - 9, 44, 18, '#fff');
    text('יציאה', x + w / 2 + 10, fy - 10, 120, 40, 'heebo', '#fff', 900); text('EXIT', x + w / 2 + 10, fy + 30, 100, 20, 'heebo', '#fff', 700);
  };
  D.extsign = (x, y, w, h) => {
    rect(x, y, w, h, '#c8102e'); const cx = x + w / 2;
    X.fillStyle = '#fff'; X.beginPath(); X.roundRect(cx - 22, y + 50, 44, 104, 14); X.fill(); rect(cx - 10, y + 34, 20, 18, '#fff'); rect(cx - 2, y + 26, 34, 8, '#fff');
    X.strokeStyle = '#fff'; X.lineWidth = 6; X.beginPath(); X.moveTo(cx + 12, y + 40); X.quadraticCurveTo(cx + 52, y + 60, cx + 38, y + 130); X.stroke();
    text('מטף כיבוי', cx, y + 186, w - 16, 30, 'heebo', '#fff', 900); text('אש', cx, y + 216, w - 16, 22, 'heebo', '#fff', 900);
  };
  // sockets (Israeli: three round holes in a V) and a switch, on white plates
  D.socket2 = (x, y, w, h) => {
    rect(x, y, w, h, '#efeeea'); X.strokeStyle = '#c9c7c1'; X.lineWidth = 3; X.strokeRect(x + 2, y + 2, w - 4, h - 4);
    for (const cx of [x + w * 0.27, x + w * 0.73]) {
      const cy = y + h / 2; circle(cx, cy, 40, '#e1dfd9'); circle(cx, cy, 40, '#bebbb4', true, 2);
      for (const [dx, dy] of [[-13, -10], [13, -10], [0, 16]]) { circle(cx + dx, cy + dy, 5.5, '#3b3a37'); }
    }
  };
  D.switch = (x, y, w, h) => {
    rect(x, y, w, h, '#efeeea'); X.strokeStyle = '#c9c7c1'; X.lineWidth = 3; X.strokeRect(x + 2, y + 2, w - 4, h - 4);
    rect(x + w * 0.3, y + h * 0.2, w * 0.4, h * 0.6, '#f7f6f2'); X.strokeStyle = '#b8b5ae'; X.lineWidth = 2; X.strokeRect(x + w * 0.3, y + h * 0.2, w * 0.4, h * 0.6);
    rect(x + w * 0.3, y + h * 0.5, w * 0.4, 2, '#d0cdc6');
  };
  D.breaker = (x, y, w, h) => {
    const g = X.createLinearGradient(x, y, x + w, y); g.addColorStop(0, '#cfd1cf'); g.addColorStop(0.5, '#dcdedb'); g.addColorStop(1, '#c6c8c5');
    X.fillStyle = g; X.fillRect(x, y, w, h); X.strokeStyle = '#9a9c99'; X.lineWidth = 4; X.strokeRect(x + 2, y + 2, w - 4, h - 4); noise(x, y, w, h, 0.03);
    // the window onto the breakers
    rect(x + 30, y + 90, w - 60, 90, '#41484c');
    for (let i = 0; i < 12; i++) { const bx = x + 36 + i * (w - 72) / 12; rect(bx, y + 98, (w - 72) / 12 - 3, 74, i % 4 === 0 ? '#2d2f31' : '#f1f1ee'); rect(bx + 4, y + 122, (w - 72) / 12 - 11, 14, i % 4 === 0 ? '#c33' : '#333'); }
    X.fillStyle = 'rgba(200,220,230,0.22)'; X.fillRect(x + 30, y + 90, w - 60, 90);
    // the warning: a yellow triangle with lightning
    const tx = x + w / 2, ty = y + 250; X.beginPath(); X.moveTo(tx, ty - 46); X.lineTo(tx + 50, ty + 40); X.lineTo(tx - 50, ty + 40); X.closePath(); X.fillStyle = '#f4c20d'; X.fill(); X.strokeStyle = '#111'; X.lineWidth = 5; X.stroke();
    X.beginPath(); X.moveTo(tx + 6, ty - 22); X.lineTo(tx - 12, ty + 8); X.lineTo(tx + 2, ty + 8); X.lineTo(tx - 6, ty + 30); X.lineTo(tx + 14, ty - 2); X.lineTo(tx, ty - 2); X.closePath(); X.fillStyle = '#111'; X.fill();
    text('סכנה! חשמל', tx, y + 324, w - 60, 26, 'heebo', '#b71c1c', 900); text('לוח חשמל', tx, y + 46, w - 60, 22, 'heebo', '#333', 700);
    circle(x + w - 40, y + h / 2 + 120, 12, '#8e908d'); circle(x + w - 40, y + h / 2 + 120, 4, '#333');
  };
  D.clock = (x, y, w, h) => {
    rect(x, y, w, h, '#202124'); const cx = x + w / 2, cy = y + h / 2, R = w / 2 - 4;
    circle(cx, cy, R, '#26272a'); circle(cx, cy, R - 16, '#fbfbf8');
    for (let i = 0; i < 60; i++) { const a = i / 60 * Math.PI * 2, l = i % 5 ? 8 : 18, r0 = R - 24; X.beginPath(); X.moveTo(cx + Math.sin(a) * r0, cy - Math.cos(a) * r0); X.lineTo(cx + Math.sin(a) * (r0 - l), cy - Math.cos(a) * (r0 - l)); X.strokeStyle = '#111'; X.lineWidth = i % 5 ? 2 : 5; X.stroke(); }
    for (let k = 1; k <= 12; k++) { const a = k / 12 * Math.PI * 2; text(String(k), cx + Math.sin(a) * (R - 64), cy - Math.cos(a) * (R - 64), 40, 30, 'heebo', '#111', 700); }
    const hand = (a, l, wdt, c) => { X.beginPath(); X.moveTo(cx - Math.sin(a) * 14, cy + Math.cos(a) * 14); X.lineTo(cx + Math.sin(a) * l, cy - Math.cos(a) * l); X.strokeStyle = c; X.lineWidth = wdt; X.lineCap = 'round'; X.stroke(); };
    hand((10 + 8 / 60) / 12 * Math.PI * 2, R * 0.5, 10, '#111'); hand(8 / 60 * Math.PI * 2, R * 0.75, 7, '#111'); hand(38 / 60 * Math.PI * 2, R * 0.82, 2.5, '#c62828'); circle(cx, cy, 9, '#c62828');
  };
  D.calendar = (x, y, w, h) => {
    rect(x, y, w, h, '#fbfaf6'); noise(x, y, w, h, 0.02);
    const g = X.createLinearGradient(0, y + 18, 0, y + 150); g.addColorStop(0, '#8fc3e6'); g.addColorStop(0.55, '#d9eef8'); g.addColorStop(0.56, '#2a7fa8'); g.addColorStop(1, '#1d5e80');
    X.fillStyle = g; X.fillRect(x + 12, y + 18, w - 24, 132); circle(x + w * 0.7, y + 60, 16, '#ffd27a'); rect(x + 12, y + 128, w - 24, 22, '#e8d6a8');
    for (let i = 0; i < 9; i++) circle(x + 22 + i * (w - 44) / 8, y + 9, 4, '#555', true, 2);
    text('דצמבר 2026', x + w / 2, y + 172, w - 30, 22, 'heebo', '#c62828', 900);
    const days = ['א', 'ב', 'ג', 'ד', 'ה', 'ו', 'ש'], cw = (w - 24) / 7;
    days.forEach((d, i) => text(d, x + w - 12 - cw * (i + 0.5), y + 198, cw, 13, 'heebo', '#444', 700));
    for (let n = 1; n <= 31; n++) { const k = n + 1, col = k % 7, row = Math.floor(k / 7); text(String(n), x + w - 12 - cw * (col + 0.5), y + 220 + row * 22, cw, 13, 'heebo', col === 6 ? '#c62828' : '#222', 700); }
    rect(x, y + h - 40, w, 40, '#c62828'); text('דפוס הים · 03-5550142', x + w / 2, y + h - 20, w - 20, 15, 'heebo', '#fff', 700);
  };
  D.smoke = (x, y, w, h) => {
    rect(x, y, w, h, '#efeeea'); const cx = x + w / 2, cy = y + h / 2;
    circle(cx, cy, w / 2 - 6, '#f6f5f1'); for (const r of [w * 0.36, w * 0.28, w * 0.2]) circle(cx, cy, r, '#cfcdc6', true, 4);
    circle(cx, cy, w * 0.1, '#f8f7f3'); circle(cx + w * 0.22, cy - h * 0.2, 4, '#c62828');
  };
  D.speaker = (x, y, w, h) => {
    rect(x, y, w, h, '#efeeea'); const cx = x + w / 2, cy = y + h / 2; circle(cx, cy, w / 2 - 6, '#f4f3ef');
    for (let i = -10; i <= 10; i++) for (let j = -10; j <= 10; j++) { const px = cx + i * 8, py = cy + j * 8; if (Math.hypot(px - cx, py - cy) < w * 0.4) circle(px, py, 2.2, '#5e5c57'); }
  };
  D.returnair = (x, y, w, h) => {
    rect(x, y, w, h, '#ecebe7'); X.strokeStyle = '#c9c7c1'; X.lineWidth = 6; X.strokeRect(x + 3, y + 3, w - 6, h - 6);
    for (let i = 0; i < 14; i++) { const yy = y + 22 + i * (h - 44) / 14; rect(x + 20, yy, w - 40, (h - 44) / 14 * 0.55, '#3a3936'); rect(x + 20, yy + (h - 44) / 14 * 0.55, w - 40, 2, '#fbfaf6'); }
  };
  D.mat = (x, y, w, h) => {
    rect(x, y, w, h, '#1e1f20'); for (let i = 0; i < (h - 36) / 6; i++) rect(x + 18, y + 18 + i * 6, w - 36, 3, '#2d2e30'); noise(x, y, w, h, 0.08);
    for (let i = 0; i < 40; i++) { X.fillStyle = `rgba(150,140,120,${rr(0.015, 0.04)})`; X.beginPath(); X.ellipse(x + rr(20, w - 20), y + rr(20, h - 20), rr(6, 22), rr(4, 12), rr(0, 3), 0, Math.PI * 2); X.fill(); }
  };
  // marks of use, on white (the game multiplies them over the surface)
  const stain = (x, y, w, h) => {
    rect(x, y, w, h, '#ffffff'); const cx = x + w / 2 + rr(-15, 15), cy = y + h / 2 + rr(-15, 15);
    for (let k = 0; k < 5; k++) {
      const R = rr(40, 95) * (1 - k * 0.12), pts = [], n = 28;
      for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2; pts.push([cx + Math.cos(a) * R * rr(0.75, 1.1), cy + Math.sin(a) * R * rr(0.75, 1.1)]); }
      X.beginPath(); pts.forEach(([px, py], i) => i ? X.lineTo(px, py) : X.moveTo(px, py)); X.closePath();
      X.fillStyle = `rgba(214,186,128,${rr(0.06, 0.12)})`; X.fill(); X.strokeStyle = `rgba(150,112,58,${rr(0.18, 0.35)})`; X.lineWidth = rr(1.5, 4); X.stroke();
    }
    X.filter = 'blur(1.5px)'; X.drawImage(cv, x, y, w, h, x, y, w, h); X.filter = 'none';
  };
  const scuff = (x, y, w, h) => {
    rect(x, y, w, h, '#ffffff');
    for (let i = 0; i < 9; i++) { const x0 = x + rr(20, w - 90), y0 = y + rr(25, h - 25); X.strokeStyle = `rgba(40,38,35,${rr(0.12, 0.35)})`; X.lineWidth = rr(1.5, 5); X.lineCap = 'round';
      X.beginPath(); X.moveTo(x0, y0); X.quadraticCurveTo(x0 + rr(20, 40), y0 + rr(-6, 6), x0 + rr(40, 80), y0 + rr(-10, 10)); X.stroke(); }
    for (let i = 0; i < 4; i++) { X.fillStyle = `rgba(90,84,76,${rr(0.05, 0.12)})`; X.beginPath(); X.ellipse(x + rr(40, w - 40), y + rr(30, h - 30), rr(20, 50), rr(8, 18), 0, 0, Math.PI * 2); X.fill(); }
    X.filter = 'blur(1px)'; X.drawImage(cv, x, y, w, h, x, y, w, h); X.filter = 'none';
  };
  const items = [['licence', 300, 400], ['kosher', 300, 400], ['breaker', 280, 420], ['calendar', 240, 380], ['clock', 320, 320], ['nosmoke', 220, 220],
    ['exit', 360, 144], ['extsign', 180, 240], ['socket2', 256, 128], ['switch', 128, 128], ['smoke', 160, 160], ['speaker', 200, 200],
    ['returnair', 256, 256], ['mat', 384, 256]];
  for (let i = 0; i < 4; i++) items.push(['stain' + i, 256, 256]);
  for (let i = 0; i < 4; i++) items.push(['scuff' + i, 256, 128]);
  items.sort((p, q) => q[2] - p[2]);
  // shelf packing with a gutter of the edge pixels (no bleeding in the mipmaps)
  const PAD = 6, OUT = { size: [W, H], items: {} };
  rect(0, 0, W, H, '#ffffff');
  let sx = PAD, sy = PAD, sh = 0;
  for (const [name, w, h] of items) {
    if (sx + w + PAD > W) { sx = PAD; sy += sh + 2 * PAD; sh = 0; }
    if (sy + h + PAD > H) throw new Error('atlas full at ' + name);
    const f = D[name] || (name.startsWith('stain') ? stain : scuff);
    X.save(); X.beginPath(); X.rect(sx, sy, w, h); X.clip(); f(sx, sy, w, h); X.restore();
    const id = X.getImageData(sx, sy, w, h);
    for (const [dx, dy] of [[-PAD, 0], [PAD, 0], [0, -PAD], [0, PAD]]) X.putImageData(id, sx + dx, sy + dy);
    X.putImageData(id, sx, sy);
    OUT.items[name] = [sx, sy, w, h];
    sx += w + 2 * PAD; sh = Math.max(sh, h);
  }
  OUT.used = [W, sy + sh + PAD];
  return { url: cv.toDataURL('image/jpeg', 0.92), json: OUT };
}

(async () => {
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--no-sandbox'] });
  const page = await browser.newPage();
  await page.setContent(`<html><head><style>${fontFaces()}</style></head><body>` +
    Object.keys(FONTS).map(f => `<span style="font-family:'${f}';font-weight:900">אבג abc</span><span style="font-family:'${f}';font-weight:400">אבג abc</span>`).join('') + '</body></html>');
  await page.evaluate(async () => { await document.fonts.ready; for (const f of document.fonts) await f.load().catch(() => {}); });
  const r = await page.evaluate(draw, [W, H]).catch(e => { console.error(e); process.exit(1); });
  fs.mkdirSync(OUTDIR, { recursive: true });
  fs.writeFileSync(path.join(OUTDIR, 'shopwall.jpg'), Buffer.from(r.url.split(',')[1], 'base64'));
  fs.writeFileSync(path.join(OUTDIR, 'shopwall.json'), JSON.stringify(r.json));
  console.log('things', Object.keys(r.json.items).length, '; atlas used', r.json.used.join(' x '));
  await browser.close();
})();

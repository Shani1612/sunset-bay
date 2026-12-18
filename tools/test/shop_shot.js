// the inside of shops: node shop_shot.js SP OUTDIR grocery,cafe,…  → OUTDIR/{kind}_{a|b}.png (from the front corners,
// at eye height, looking down the room to the far corner); env N: the n-th nearest shop of each kind (default 0)
const { chromium } = require('playwright');
const { open } = require('./cg1.js');
const SP = process.argv[2], OUT = SP + '/' + process.argv[3], KINDS = (process.argv[4] || 'grocery').split(',');
(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const { page, errors } = await open(browser, +(process.env.W || 960), +(process.env.H || 540));
  await page.goto('http://127.0.0.1:' + (process.env.PORT || 8765) + '/city/', { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('play').disabled || document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden, null, { timeout: 300000 });
  await page.evaluate(() => { const g = window.__city; g.start(); g.setQuality(0, false); for (const id of ['help', 'fps', 'hud', 'map']) { const e = document.getElementById(id); if (e) e.hidden = true; } });
  for (const kind of KINDS) {
    for (const side of ['a', 'b']) {
      const info = await page.evaluate(([kind, side, N, OUTV]) => { const g = window.__city, pl = g.player;
        const us = g.SHOP_UNITS.filter(u => (u.kind.a === kind || u.name === kind) && !u.plaza).sort((p, q) => Math.hypot(p.cx - pl.x, p.cz - pl.z) - Math.hypot(q.cx - pl.x, q.cz - pl.z));
        const U = us[Math.min(N, us.length - 1)];if (!U) return null;
        pl.x = U.cx + U.nx * 3;pl.z = U.cz + U.nz * 3;g.updateShops(0, true);g.tick(5, 1 / 30);g.updateShops(0, true);g.tick(10, 1 / 30);
        const D = U.back - U.T, W = U.W, rx = side === 'a' ? 0.35 : W - 0.35, tx = side === 'a' ? W - 0.6 : 0.6;
        const P = (s, t, y) => [U.ax + U.ux * (U.x0 + s) - U.nx * (U.T + t), U.fl + y, U.az + U.uz * (U.x0 + s) - U.nz * (U.T + t)];
        if (OUTV) g.freeCam(P(side === 'a' ? -2 : W + 2, -5, 1.7), P(W / 2, D * 0.6, 1.2), 60, true); else g.freeCam(P(rx, 0.35, 1.65), P(tx, D - 0.5, 0.9), 70, true);
        return { name: U.name, W: +W.toFixed(1), D: +D.toFixed(1), items: U.lay ? U.lay.items.length : -1, tris: U.tris }; }, [kind, side, +(process.env.N || 0), !!process.env.OUTV]);
      console.log(kind, side, JSON.stringify(info));
      if (!info) break;
      await page.evaluate(() => window.__city.step(1, 1 / 600));
      await page.screenshot({ path: OUT + '/' + kind + '_' + side + '.png', timeout: 240000 });
    }
  }
  console.log('errors', JSON.stringify(errors.filter(e => !/GPU stall/.test(e)).slice(0, 8)));
  await browser.close();
})();

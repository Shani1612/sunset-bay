// shoppers (v58) in stills: node shopper_shot.js SP OUTDIR  → OUTDIR/{pick,pay,out}.png: by the nearest supermarket,
// the game run till a customer is at each beat, the camera on them (env KIND: a shop kind instead, e.g. cafe)
const { chromium } = require('playwright');
const { open } = require('./cg1.js');
const SP = process.argv[2], OUT = SP + '/' + process.argv[3];
(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const { page, errors } = await open(browser, +(process.env.W || 960), +(process.env.H || 540));
  await page.goto('http://127.0.0.1:' + (process.env.PORT || 8765) + '/city/', { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('play').disabled || document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden, null, { timeout: 300000 });
  await page.evaluate(() => { const g = window.__city; g.start(); g.setQuality(0, false); for (const id of ['help', 'fps', 'hud', 'map']) { const e = document.getElementById(id); if (e) e.hidden = true; } });
  await page.waitForFunction(() => window.__city.NPC_T.length >= window.__city.npcIds.length, null, { timeout: 300000, polling: 1000 }).catch(() => {});
  await page.evaluate((KIND) => { const g = window.__city, pl = g.player;
    const us = g.SHOP_UNITS.filter(u => (KIND ? u.kind.a === KIND : u.super) && !u.plaza).sort((p, q) => Math.hypot(p.cx - pl.x, p.cz - pl.z) - Math.hypot(q.cx - pl.x, q.cz - pl.z));
    window.__U = us[0]; const U = window.__U; pl.x = U.cx + U.nx * 6; pl.z = U.cz + U.nz * 6; g.updateShops(0, true); g.tick(3, 1 / 30); }, process.env.KIND || '');
  for (const beat of (process.env.BEATS || 'pick,pay,out').split(',')) {
    const info = await page.evaluate((beat) => { const g = window.__city, h = g.hw, U = window.__U;
      const at = q => q.shop && (beat === 'pick' ? q.shop.ph === 'pick' && q.shop.t > 0.9 && q.shop.t < 1.2 : beat === 'pay' ? q.shop.ph === 'pay' && q.shop.t > 2.3 : beat === 'out' ? q.shop.ph === 'out' && q.carry && h.shopRD(U, q.x, q.z)[1] < 0.6 : false);
      let q = null; for (let f = 0; f < 4000 && !q; f++) { g.tick(1, 1 / 30); q = (U.cust || []).find(at); }
      if (!q) return null;
      const fx = Math.sin(q.a), fz = Math.cos(q.a), rx = Math.cos(q.a), rz = -Math.sin(q.a), y = q.y !== undefined ? q.y : g.groundY(q.x, q.z);
      let cam;
      if (beat === 'out') cam = [q.x + fx * 3.2 + rx * 1.2, y + 1.6, q.z + fz * 3.2 + rz * 1.2];
      else { const s = beat === 'pick' ? -1 : 1; cam = [q.x + fx * 1.1 + rx * 1.6 * s, y + 1.75, q.z + fz * 1.1 + rz * 1.6 * s]; }
      g.freeCam(cam, [q.x, y + 1.05, q.z], 55, true); g.step(1, 1 / 600);
      return { ph: q.shop.ph, t: +q.shop.t.toFixed(2), n: q.shop.n, carry: q.carry && q.carry.userData.kind, hold: q.hold && q.hold.visible && q.hold.userData.kind };
    }, beat);
    console.log(beat, JSON.stringify(info));
    if (info) await page.screenshot({ path: OUT + '/' + beat + '.png', timeout: 240000 });
  }
  console.log('errors', JSON.stringify(errors.filter(e => !/GPU stall/.test(e)).slice(0, 8)));
  await browser.close();
})();

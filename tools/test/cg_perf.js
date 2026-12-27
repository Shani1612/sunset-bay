// draw calls, triangles and the JS time of a frame in a few places of Tel Aviv (the quality held at its top level)
const { chromium } = require('playwright');
const { open } = require(process.env.CG_HELPER || './cg1.js');
const URL = process.argv[3] || 'http://127.0.0.1:8765/city/?warm=2000';
(async () => {
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const { page, errors } = await open(browser, 1280, 720);
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('play').disabled || document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden, null, { timeout: 240000 });
  await page.waitForFunction(() => window.__city.NPC_T.length >= 2, null, { timeout: 240000 }).catch(() => {});
  await page.evaluate(() => { window.requestAnimationFrame = () => 0; const g = window.__city; g.start(); if (g.setQuality) g.setQuality(0, false); g.tick(60, 1 / 60); });
  // the start, HaShalom and Begin, the Ayalon from the bridge, a junction in the centre: [x, z, the way it looks]
  const views = { start: null, hashalom: [1736, 533, .135], ayalon: [1828, 540, .146], centre: [330, 48, 0] }, r = {};
  for (const [name, v] of Object.entries(views)) {
    if (v) await page.evaluate(v => { const g = window.__city; g.player.x = v[0]; g.player.z = v[1]; if (g.setYaw) g.setYaw(v[2]); g.tick(30, 1 / 60); }, v);
    for (let i = 0; i < 5; i++) { await page.waitForTimeout(600); await page.evaluate(() => window.__city.tick(20, 1 / 30)); }      // (what is around there comes in)
    for (let i = 0; i < 60; i++) { if (await page.evaluate(() => { const g = window.__city; g.tick(4, 1 / 30); g.step(1, 1 / 60); return g.warm(); }) === 0) break; await page.waitForTimeout(100); }      // (and all that waits for its shaders is in the scene)
    r[name] = await page.evaluate(() => {
      const g = window.__city, t0 = performance.now(); for (let i = 0; i < 120; i++) g.tick(1, 1 / 120); const js = (performance.now() - t0) / 120;      // (the JS of an update at 120 Hz, the mean of 120)
      g.renderer.info.autoReset = true; g.renderer.render(g.scene, g.camera);
      const I = g.renderer.info.render; return { calls: I.calls, tris: I.triangles, js_ms: +js.toFixed(2), cars: g.cars.filter(c => !c.hidden).length, peds: g.peds.length };
    });
  }
  console.log(JSON.stringify(r));
  console.log('errors', JSON.stringify(errors.filter(e => !/GPU stall/.test(e)).slice(0, 8)));
  await browser.close();
})();

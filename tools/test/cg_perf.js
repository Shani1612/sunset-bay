// draw calls, triangles and the JS time of a frame in a few views (the quality held at its top level), old or new
const { chromium } = require('playwright');
const { open } = require(process.env.CG_HELPER || './cg1.js');
const URL = process.argv[3] || 'http://127.0.0.1:8765/city/';
(async () => {
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const { page, errors } = await open(browser, 1280, 720);
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('play').disabled || document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden, null, { timeout: 240000 });
  await page.waitForFunction(() => window.__city.NPC_T.length >= 8, null, { timeout: 240000 }).catch(() => {});
  const r = await page.evaluate(() => {
    const g = window.__city, out = {};
    g.start(); if (g.setQuality) g.setQuality(0, false);
    g.tick(60, 1 / 60);
    const views = { street: null, high: [0, 40, 0], sea: [g.Xs[0] - 40, 6, g.Zs[1]] };
    for (const [name, v] of Object.entries(views)) {
      if (v) { g.player.x = v[0]; g.player.z = v[2]; }
      g.tick(30, 1 / 60);
      if (name === 'high') { g.setPitch(0.9); g.tick(10, 1 / 60); }
      // JS time of an update at 120 Hz (the mean of 120)
      let t0 = performance.now(); for (let i = 0; i < 120; i++) g.tick(1, 1 / 120); const js = (performance.now() - t0) / 120;
      g.renderer.info.autoReset = true; g.renderer.render(g.scene, g.camera);
      const I = g.renderer.info.render; out[name] = { calls: I.calls, tris: I.triangles, js_ms: +js.toFixed(2) };
      g.setPitch(0.2);
    }
    out.counts = { cars: g.cars.length, peds: g.peds.length, chunks: g.CHUNKS.length, regions: (g.REGIONS || []).length, items: (g.ITEMS || []).length };
    return out;
  });
  console.log(JSON.stringify(r));
  console.log('errors', JSON.stringify(errors.filter(e => !/GPU stall/.test(e)).slice(0, 8)));
  await browser.close();
})();

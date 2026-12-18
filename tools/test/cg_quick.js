// quick: load, start, a few steps; errors and timings (no screenshots)
const { chromium } = require('playwright');
const { open } = require(process.env.CG_HELPER || './cg1.js');
(async () => {
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const { page, errors } = await open(browser, 800, 500);
  const t0 = Date.now();
  await page.goto('http://127.0.0.1:8765/city/'+(process.env.PAGE||''), { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('play').disabled || document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden, null, { timeout: 240000 }).catch(e => errors.push('load timeout'));
  console.log('loaded', Date.now() - t0, 'ms', await page.evaluate(() => document.getElementById('status').textContent + ' ' + document.getElementById('err').textContent));
  const r = await page.evaluate(() => { const g = window.__city; if (!g) return 'no __city'; g.start(); g.setQuality(0, false);
    let t = performance.now(); g.tick(10, 1 / 60); const first = performance.now() - t;
    t = performance.now(); g.tick(60, 1 / 120); const per = (performance.now() - t) / 60;
    return { cars: g.cars.length, ai: g.cars.filter(c => c.mode === 'ai').length, parked: g.cars.filter(c => c.mode === 'parked').length, vis: g.cars.filter(c => c.vis).length,
      peds: g.peds.length, first10_ms: +first.toFixed(1), ms_per_tick: +per.toFixed(2) }; });
  console.log(JSON.stringify(r));
  console.log('errors', JSON.stringify(errors.filter(e => !/GPU stall/.test(e)).slice(0, 10)));
  await browser.close();
})();

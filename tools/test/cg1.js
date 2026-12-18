const { chromium } = require('playwright');
const fs = require('fs');
const SP = process.argv[2], OUT = SP + '/cg', T = SP + '/three/package/examples/js';
async function open(browser, w, h) {
  const page = await browser.newPage({ viewport: { width: w || 1280, height: h || 720 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));
  // (the software GL driver's own performance notes, e.g. "GL Driver Message (OpenGL, Performance, ...)", are not the page's errors)
  page.on('console', m => { if ((m.type() === 'error' || m.type() === 'warning') && !/GL Driver Message \(OpenGL, Performance/.test(m.text())) errors.push(m.type() + ': ' + m.text().slice(0, 300)); });
  await page.route(/cdnjs\.cloudflare\.com|cdn\.jsdelivr/, r => r.abort());
  await page.route('**/three.js/r128/three.min.js', r => r.fulfill({ path: SP + '/three.min.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/loaders/GLTFLoader.js', r => r.fulfill({ path: T + '/loaders/GLTFLoader.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/utils/SkeletonUtils.js', r => r.fulfill({ path: T + '/utils/SkeletonUtils.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/loaders/DRACOLoader.js', r => r.fulfill({ path: T + '/loaders/DRACOLoader.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/libs/draco/**', r => { const f = r.request().url().split('/').pop(); r.fulfill({ path: T + '/libs/draco/' + f, contentType: f.endsWith('.wasm') ? 'application/wasm' : 'application/javascript' }); });
  return { page, errors };
}
module.exports = { open };
if (require.main === module) (async () => {
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const { page, errors } = await open(browser);
  const t0 = Date.now();
  await page.goto('http://127.0.0.1:8765/city/', { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('play').disabled || document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden, null, { timeout: 120000 }).catch(() => errors.push('timeout loading'));
  console.log('loaded in', Date.now() - t0, 'ms; status:', await page.evaluate(() => document.getElementById('status').textContent + ' ' + document.getElementById('err').textContent));
  await page.screenshot({ path: OUT + '/menu.png' });
  await page.evaluate(() => window.__city.start());
  await page.evaluate(() => window.__city.step(30));
  const info = await page.evaluate(() => { const g = window.__city, r = g.renderer.info; return { calls: r.render.calls, tris: r.render.triangles, geos: r.memory.geometries, cars: g.cars.length, ai: g.cars.filter(c => c.mode === 'ai').length, peds: g.peds.length, chunks: g.CHUNKS.length, signals: g.SIGNALS.length, money: g.money }; });
  console.log(JSON.stringify(info));
  await page.screenshot({ path: OUT + '/start.png' });
  console.log('messages:', errors.length ? errors.slice(0, 15).join('\n') : 'none');
  await browser.close();
})();

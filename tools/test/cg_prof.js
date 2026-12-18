// where a frame's JS time goes: loads the game (MOB=1: as a phone opens it: touch, a small screen), starts it at a
// view, then samples the JS with the DevTools profiler over N ticks (default 240 at 1/60 s, each with its render)
// and prints the functions by self time, and the mean tick and render times.
// usage: node cg_prof.js TOOLS [view: street|high|sea|country|hw] ; env MOB=1, N=240, RENDER=1
const { chromium } = require('playwright');
const SP = process.argv[2], T = SP + '/three/package/examples/js', VIEW = process.argv[3] || 'street';
(async () => {
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const mob = process.env.MOB === '1';
  const ctx = await browser.newContext(mob ? { viewport: { width: 844, height: 390 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true } : { viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage(); const errors = [];
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));
  page.on('console', m => { if ((m.type() === 'error' || m.type() === 'warning') && !/GL Driver Message/.test(m.text())) errors.push(m.type() + ': ' + m.text().slice(0, 300)); });
  await page.route(/cdnjs\.cloudflare\.com|cdn\.jsdelivr/, r => r.abort());
  await page.route('**/three.js/r128/three.min.js', r => r.fulfill({ path: SP + '/three.min.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/loaders/GLTFLoader.js', r => r.fulfill({ path: T + '/loaders/GLTFLoader.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/utils/SkeletonUtils.js', r => r.fulfill({ path: T + '/utils/SkeletonUtils.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/loaders/DRACOLoader.js', r => r.fulfill({ path: T + '/loaders/DRACOLoader.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/libs/draco/**', r => { const f = r.request().url().split('/').pop(); r.fulfill({ path: T + '/libs/draco/' + f, contentType: f.endsWith('.wasm') ? 'application/wasm' : 'application/javascript' }); });
  await page.goto(process.env.URL || 'http://127.0.0.1:8765/city/', { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('play').disabled || document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden, null, { timeout: 300000 });
  await page.waitForFunction(() => window.__city.NPC_T.length >= 8, null, { timeout: 240000 }).catch(() => {});
  const setup = await page.evaluate((view) => {
    const g = window.__city; g.start(); if (g.setQuality) g.setQuality(mob_q(), false);
    function mob_q() { return 0; }
    const V = { street: null, high: [0, 40, 0], sea: [g.Xs[0] - 40, 6, g.Zs[1]], country: [700, 2, 1200], hw: [960, 0, 1000] };
    const v = V[view]; if (v) { g.player.x = v[0]; g.player.z = v[2]; }
    g.tick(90, 1 / 60); if (view === 'high') g.setPitch(0.9);
    return { mobile: g.hw ? !!g.hw.MOB_STATS : null, cars: g.cars.length, peds: g.peds.length };
  }, VIEW);
  const N = +(process.env.N || 240), R = process.env.RENDER !== '0';
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 200 });
  await cdp.send('Profiler.start');
  const tm = await page.evaluate(({ N, R }) => {
    const g = window.__city; let tt = 0, tr = 0;
    for (let i = 0; i < N; i++) { let t0 = performance.now(); g.tick(1, 1 / 60); tt += performance.now() - t0;
      if (R) { t0 = performance.now(); g.renderer.render(g.scene, g.camera); tr += performance.now() - t0; } }
    return { tick_ms: +(tt / N).toFixed(2), render_ms: +(tr / N).toFixed(2), calls: g.renderer.info.render.calls };
  }, { N, R });
  const { profile } = await cdp.send('Profiler.stop');
  const self = new Map(), byId = new Map(); for (const n of profile.nodes) byId.set(n.id, n);
  const dt = profile.timeDeltas, cnt = new Map();
  for (let i = 0; i < profile.samples.length; i++) cnt.set(profile.samples[i], (cnt.get(profile.samples[i]) || 0) + (dt[i] || 0));
  let total = 0;
  for (const [id, t] of cnt) { const n = byId.get(id), f = n.callFrame, k = (f.functionName || '(anon)') + ' ' + (f.url.split('/').pop() || '') + ':' + (f.lineNumber + 1); self.set(k, (self.get(k) || 0) + t); total += t; }
  const top = [...self].sort((a, b) => b[1] - a[1]).slice(0, +(process.env.TOP || 35));
  console.log(JSON.stringify({ view: VIEW, mob, ...setup, ...tm }));
  for (const [k, t] of top) console.log((t / 1000 / N).toFixed(3).padStart(7), 'ms/frame', (100 * t / total).toFixed(1).padStart(5) + '%', k);
  console.log('errors', JSON.stringify(errors.slice(0, 8)));
  await browser.close();
})();

// the published page as a phone opens it (touch, a small screen, a phone's user agent): loads, taps Play, runs a
// few seconds; prints errors, the load time, the JS heap and the GPU's textures and geometries
const { chromium, devices } = require('playwright');
const { open } = require('./cg1.js');
(async () => {
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox', '--enable-precise-memory-info'] });
  const D = devices[process.env.DEV || 'iPhone 13 landscape'];
  const ctx = await browser.newContext({ ...D });
  const page = await ctx.newPage();const errors = [];
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));
  page.on('console', m => { if ((m.type() === 'error' || m.type() === 'warning') && !/GL Driver Message/.test(m.text())) errors.push(m.type() + ': ' + m.text().slice(0, 300)); });
  const SP = process.argv[2], T = SP + '/three/package/examples/js';
  await page.route(/cdnjs\.cloudflare\.com|cdn\.jsdelivr/, r => r.abort());
  await page.route('**/three.js/r128/three.min.js', r => r.fulfill({ path: SP + '/three.min.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/loaders/GLTFLoader.js', r => r.fulfill({ path: T + '/loaders/GLTFLoader.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/utils/SkeletonUtils.js', r => r.fulfill({ path: T + '/utils/SkeletonUtils.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/loaders/DRACOLoader.js', r => r.fulfill({ path: T + '/loaders/DRACOLoader.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/libs/draco/**', r => { const f = r.request().url().split('/').pop(); r.fulfill({ path: T + '/libs/draco/' + f, contentType: f.endsWith('.wasm') ? 'application/wasm' : 'application/javascript' }); });
  const t0 = Date.now();
  await page.goto('http://127.0.0.1:' + (process.env.PORT || 8766) + '/' + (process.env.PAGE || 'index.html'), { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('play').disabled || document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden, null, { timeout: 300000 }).catch(() => errors.push('timeout loading'));
  const st = await page.evaluate(() => ({ status: document.getElementById('status').textContent, err: document.getElementById('err').hidden ? '' : document.getElementById('err').textContent, heapMB: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1e6) : -1 }));
  console.log('loaded', Date.now() - t0, 'ms', JSON.stringify(st));
  await page.tap('#play').catch(e => errors.push('tap: ' + e.message));
  await page.waitForTimeout(4000);
  const r = await page.evaluate(() => { const g = window.__city, m = g.renderer.info.memory;
    const seen = new Set(), gs = new Set(); let tb = 0, cpu = 0;
    g.scene.traverse(o => { if (o.geometry && !gs.has(o.geometry)) { gs.add(o.geometry); const G = o.geometry; for (const k in G.attributes) cpu += G.attributes[k].array ? G.attributes[k].array.byteLength : 0; if (G.index && G.index.array) cpu += G.index.array.byteLength; }
      for (const mt of o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : []) for (const k in mt) { const t = mt[k]; if (t && t.isTexture && !seen.has(t)) { seen.add(t); const i = t.image || {}; tb += (i.width || 0) * (i.height || 0) * 4 * 1.33; } } });
    const big=[];seen.forEach(t=>{const i=t.image||{};if((i.width||0)*(i.height||0)>=5e5)big.push((t.name||"")+":"+i.width+"x"+i.height+(i.tagName||i.constructor.name));});return { mob: g.hw.MOB_STATS, big: big.length+" "+[...new Set(big)].join(","), texMB: Math.round(tb / 1e6), geoCpuMB: Math.round(cpu / 1e6), state: document.getElementById('start') && !document.getElementById('start').hidden ? 'menu' : 'play', touch: !document.getElementById('touch').hidden, tex: m.textures, geo: m.geometries, heapMB: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1e6) : -1, maxTex: g.renderer.capabilities.maxTextureSize, pr: g.renderer.getPixelRatio() }; });
  console.log(JSON.stringify(r));
  await page.screenshot({ path: SP + '/mob.png' });
  console.log('errors', JSON.stringify(errors.slice(0, 12)));
  await browser.close();
})();

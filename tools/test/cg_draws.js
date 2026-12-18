// what the draw calls are, at a view: each draw counted by the object's name (or its parent's, or its kind)
// usage: node cg_draws.js TOOLS [view] ; env MOB=1
const { chromium } = require('playwright');
const SP = process.argv[2], T = SP + '/three/package/examples/js', VIEW = process.argv[3] || 'street';
(async () => {
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const mob = process.env.MOB === '1';
  const ctx = await browser.newContext(mob ? { viewport: { width: 844, height: 390 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true } : { viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage(); const errors = [];
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));
  await page.route(/cdnjs\.cloudflare\.com|cdn\.jsdelivr/, r => r.abort());
  await page.route('**/three.js/r128/three.min.js', r => r.fulfill({ path: SP + '/three.min.js', contentType: 'application/javascript' }));
  for (const [p, f] of [['loaders/GLTFLoader.js'], ['utils/SkeletonUtils.js'], ['loaders/DRACOLoader.js']]) await page.route('**/examples/js/' + p, r => r.fulfill({ path: T + '/' + p, contentType: 'application/javascript' }));
  await page.route('**/examples/js/libs/draco/**', r => { const f = r.request().url().split('/').pop(); r.fulfill({ path: T + '/libs/draco/' + f, contentType: f.endsWith('.wasm') ? 'application/wasm' : 'application/javascript' }); });
  await page.goto(process.env.URL || 'http://127.0.0.1:8765/city/', { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('play').disabled || document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden, null, { timeout: 300000 });
  await page.waitForFunction(() => window.__city.NPC_T.length >= 8, null, { timeout: 240000 }).catch(() => {});
  const r = await page.evaluate((view) => {
    const g = window.__city; g.start(); g.setQuality(0, false);
    const V = { street: null, high: [0, 40, 0], sea: [g.Xs[0] - 40, 6, g.Zs[1]], country: [700, 2, 1200], hw: [960, 0, 1000] };
    const v = V[view]; if (v) { g.player.x = v[0]; g.player.z = v[2]; }
    g.tick(90, 1 / 60); if (view === 'high') { g.setPitch(0.9); g.tick(5, 1 / 60); }
    const R = g.renderer, orig = R.renderBufferDirect.bind(R), cnt = {}; let n = 0;
    const cp = g.camera.position, key = o => { let k = o.name; let p = o.parent; while (!k && p) { k = p.name; p = p.parent; } const d = o.isInstancedMesh ? 'i' : Math.round(Math.hypot(o.matrixWorld.elements[12] - cp.x, o.matrixWorld.elements[14] - cp.z) / 50) * 50; const ud = Object.keys(o.userData || {}).join(','); return ((k || (o.isInstancedMesh ? 'inst' : o.type)) + ' d' + d + (ud ? ' {' + ud + '}' : '') + ' v' + (o.geometry.attributes.position ? (o.geometry.attributes.position.count > 5000 ? 'big' : 'small') : '')).slice(0, 60); };
    R.renderBufferDirect = function (cam, sc, geo, mat, obj, grp) { const k = key(obj) + (cam !== g.camera ? ' [shadow]' : ''); cnt[k] = (cnt[k] || 0) + 1; n++; return orig(cam, sc, geo, mat, obj, grp); };
    g.renderer.shadowMap.needsUpdate = true; g.tick(1, 1 / 60); R.render(g.scene, g.camera);
    R.renderBufferDirect = orig;
    return { n, calls: R.info.render.calls, top: Object.entries(cnt).sort((a, b) => b[1] - a[1]).slice(0, 45) };
  }, VIEW);
  console.log(JSON.stringify({ view: VIEW, mob, n: r.n, calls: r.calls }));
  for (const [k, c] of r.top) console.log(String(c).padStart(5), k);
  console.log('errors', JSON.stringify(errors.slice(0, 5)));
  await browser.close();
})();

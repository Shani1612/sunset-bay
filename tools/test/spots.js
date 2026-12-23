// the same places in the game, for a before/after look: node spots.js TOOLS OUTDIR 'name|px,pz,pa|cx,cy,cz|tx,ty,tz|fov' ...
// (the player put there, everything near loaded, then the picture); env PAGE (another page of city/), MOB=1, W, H, Q
const { chromium } = require('playwright'), fs = require('fs'); const SP = process.argv[2], OUT = process.argv[3], T = SP + '/three/package/examples/js', mob = process.env.MOB === '1';
(async () => { fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const ctx = await b.newContext({ viewport: { width: +(process.env.W || 640), height: +(process.env.H || 360) }, deviceScaleFactor: 1, hasTouch: mob, isMobile: mob }), page = await ctx.newPage(), errors = [];
  page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (/error|warning/.test(m.type()) && !/GL Driver|GPU stall|ERR_FAILED/.test(m.text())) errors.push(m.text().slice(0, 200)); });
  for (const [re, f] of [['**/three.js/r128/three.min.js', SP + '/three.min.js'], ['**/loaders/GLTFLoader.js', T + '/loaders/GLTFLoader.js'], ['**/utils/SkeletonUtils.js', T + '/utils/SkeletonUtils.js'], ['**/loaders/DRACOLoader.js', T + '/loaders/DRACOLoader.js']]) await page.route(re, r => r.fulfill({ path: f, contentType: 'application/javascript' }));
  await page.route('**/libs/draco/**', r => { const f = r.request().url().split('/').pop(); r.fulfill({ path: T + '/libs/draco/' + f, contentType: f.endsWith('.wasm') ? 'application/wasm' : 'application/javascript' }); });
  await page.route(/fonts\.(googleapis|gstatic)/, r => r.abort());
  await page.goto('http://127.0.0.1:' + (process.env.PORT || 8765) + '/' + (process.env.DIR || 'city/') + (process.env.PAGE || '') + '?warm=2000' + (process.env.Q ? '&' + process.env.Q : ''), { waitUntil: 'commit' });
  await page.waitForFunction(() => window.__city && (document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden), null, { timeout: 200000 });
  await page.evaluate(() => { window.requestAnimationFrame = () => 0; const g = window.__city; g.start(); g.setQuality(0, false); });
  for (const v of process.argv.slice(4)) { const [name, P, C, L, fov] = v.split('|'), n = s => s.split(',').map(Number);
    const r = await page.evaluate(async ([P, C, L, fov]) => { const g = window.__city, pl = g.player, t0 = performance.now(); pl.x = P[0]; pl.z = P[1]; if (P.length > 2) pl.a = P[2]; pl.y = 0.2; g.freeCam(C, L, fov, true);
      for (let i = 0; i < 400 && performance.now() - t0 < 60000; i++) { g.tick(2, 1 / 30); if (i % 6 === 0) g.step(1, 1 / 60); await new Promise(r => setTimeout(r, 60)); if (i > 70 && (!g.warm || !g.warm())) break; }
      document.getElementById('msg').style.opacity = 0; g.step(2, 1 / 60); const u = g.renderer.domElement.toDataURL('image/jpeg', 0.9), i = g.renderer.info; return [u, i.render.calls, i.render.triangles, i.memory.textures, i.programs.length, g.warm ? g.warm() : -1]; }, [n(P), n(C), n(L), +(fov || 55)]);
    fs.writeFileSync(OUT + '/' + name + '.jpg', Buffer.from(r[0].split(',')[1], 'base64')); console.log(name, r.slice(1).join(' ')); }
  console.log('errors', JSON.stringify(errors.slice(0, 8))); await b.close(); })();

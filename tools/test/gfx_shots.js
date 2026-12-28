// The graphics task's viewpoints (city/graphics/points.json) by day, at sunset, at night and in the rain:
//   node tools/test/gfx_shots.js tools/test OUTDIR [points, comma] [moods, comma]      (env PTS another file of points, such as city/beach/points.json, MOB=1 a phone, QL=0.. the quality, W, H, Q more of the address, DEV an expression printed after each view)
// Writes OUTDIR/<point>_<mood>.jpg and adds each view's draws, triangles and script time to OUTDIR/numbers.json. About 25 s a point.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'); const SP = path.resolve(process.argv[2]), OUT = process.argv[3], T = SP + '/three/package/examples/js', mob = process.env.MOB === '1';
const D = JSON.parse(fs.readFileSync(process.env.PTS || __dirname + '/../../city/graphics/points.json')), pick = (l, a) => a && a !== 'all' ? l.filter(n => a.split(',').includes(n)) : l;
const PTS = pick(D.points.map(p => p.n), process.argv[4]), MOODS = pick(Object.keys(D.moods), process.argv[5]);
(async () => { fs.mkdirSync(OUT, { recursive: true }); const nf = OUT + '/numbers.json', N = fs.existsSync(nf) ? JSON.parse(fs.readFileSync(nf)) : {}, errors = [];
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const ctx = await b.newContext({ viewport: { width: +(process.env.W || (mob ? 844 : 960)), height: +(process.env.H || (mob ? 390 : 540)) }, deviceScaleFactor: 1, hasTouch: mob, isMobile: mob }), page = await ctx.newPage();
  page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (/error|warning/.test(m.type()) && !/GL Driver|GPU stall|ERR_FAILED/.test(m.text())) errors.push(m.text().slice(0, 300)); });
  await page.route('**/three.js/r128/three.min.js', r => r.fulfill({ path: SP + '/three.min.js' }));
  await page.route(/examples\/js\//, r => { const f = r.request().url().split('/examples/js/')[1].split('?')[0]; r.fulfill({ path: T + '/' + f, contentType: f.endsWith('.wasm') ? 'application/wasm' : 'application/javascript' }); });
  await page.route('**/libs/draco/**', r => { const f = r.request().url().split('/').pop(); r.fulfill({ path: T + '/libs/draco/' + f, contentType: f.endsWith('.wasm') ? 'application/wasm' : 'application/javascript' }); });
  await page.route(/fonts\.(googleapis|gstatic)/, r => r.abort());
  // (the game's own scope opened, in this page only: g.dev('...'))
  await page.route(u => /\/(city\/|index\.html)?$/.test(u.pathname), async r => { const a = await r.fetch(), t = await a.text(); r.fulfill({ response: a, body: t.replace('window.__city={', 'window.__city={dev:s=>eval(s),') }); });
  await page.goto('http://127.0.0.1:' + (process.env.PORT || 8765) + '/' + (process.env.DIR || 'city/') + '?warm=2000' + (process.env.Q ? '&' + process.env.Q : ''), { waitUntil: 'commit' });
  await page.waitForFunction(() => window.__city && (document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden), null, { timeout: 200000 });
  await page.evaluate(q => { window.requestAnimationFrame = () => 0; const g = window.__city; g.start(); g.setQuality(q, false); }, +(process.env.QL || 0));
  for (const p of D.points.filter(p => PTS.includes(p.n))) { let first = true;
    for (const m of MOODS) { const r = await page.evaluate(async ([p, M, first, DAY]) => { const g = window.__city, pl = g.player, W = t => new Promise(r => setTimeout(r, t)), t0 = performance.now();
      pl.x = p.at[0]; pl.z = p.at[1]; pl.y = 0.2; { const d = p.to.map((v, i) => v - p.cam[i]), k = Math.min(1, 45 / Math.hypot(...d)); g.freeCam(p.cam, p.cam.map((v, i) => v + d[i] * k), p.fov, false); }   // (looked at 45 m ahead at most: the near shadows stand round that point, as they stand round the player)
      // (the hour and the weather at once, as if they had held for a while)
      g.dev(`(()=>{let d=${M.hour}-gameHour();d=((d%24)+24)%24;${DAY<0?'':`{const e=Math.floor((d+gameHour())/24);d+=24*(((${DAY}-gameDay()-e)%7+7)%7);}`}DAYOFF+=d*120;SKY.h=${M.hour};WX.mode=WX.st='${M.wx}';WX.wet=${M.wx==='rain'?1:0};WX.T=1e9;SKY.dirty=true;})()`);
      for (let i = 0; i < 40; i++) g.dev('wxStep(0.5)');
      for (let i = 0; i < 400 && performance.now() - t0 < 60000; i++) { if (first || i < 8) g.tick(2, 1 / 30); if (i % 6 === 0) g.step(1, 1 / 60); await W(first ? 40 : 10); if (i > (first ? 60 : 14) && !g.warm()) break; }
      document.getElementById('msg').style.opacity = 0; g.dev('PP.adT0=-1'); g.step(1, 1 / 60); for (let i = 0; i < 40; i++) { g.step(1, 1 / 60); if (i > 8 && !g.dev('CUBES.length')) break; }   // (a reflection being taken is six frames of its own)
      { const I = g.renderer.info; I.autoReset = false; I.reset(); g.step(1, 1 / 60); I.autoReset = true; }
      const u = g.renderer.domElement.toDataURL('image/jpeg', 0.92), i = g.renderer.info.render, R = [i.calls, i.triangles]; let t = [];
      for (let k = 0; k < 12; k++) { const a = performance.now(); g.tick(1, 1 / 60); t.push(performance.now() - a); } t.sort((a, b) => a - b);
      return [u, R[0], R[1], +t[6].toFixed(2), g.warm(), g.dev('gameHour().toFixed(1)+" rain "+WX.rain.toFixed(2)')]; }, [p, D.moods[m], first, +(process.env.DAY || -1)]); first = false;
      fs.writeFileSync(`${OUT}/${p.n}_${m}.jpg`, Buffer.from(r[0].split(',')[1], 'base64')); N[p.n + '_' + m] = { draws_all: r[1], tris_all: r[2], js: r[3] }; fs.writeFileSync(nf, JSON.stringify(N, null, 1)); console.log(p.n, m, r.slice(1).join(' ')); if (process.env.DEV) console.log(await page.evaluate(s => window.__city.dev(s), process.env.DEV)); } }
  console.log('errors', JSON.stringify([...new Set(errors)].slice(0, 8))); await b.close(); })();

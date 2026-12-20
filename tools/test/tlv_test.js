// Tel Aviv (?city=tlv): load, let the tiles come in, report, and shots: node tlv_test.js SP OUTDIR ['name|[x,y,z]|[tx,ty,tz]|fov' ...]
// env PRE='js' runs (with g) after the tiles are in; env Q adds to the query
const { chromium } = require('playwright');
const { open } = require('./cg1.js');
const SP = process.argv[2], OUT = SP + '/' + (process.argv[3] || 'tlv'), VIEWS = process.argv.slice(4);
(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const { page, errors } = await open(browser, +(process.env.W || 768), +(process.env.H || 432));
  await page.goto('http://127.0.0.1:' + (process.env.PORT || 8765) + (process.env.PORT==='8766'?'/?city=tlv':'/city/?city=tlv') + (process.env.Q ? '&' + process.env.Q : ''), { waitUntil: 'load' });
  await page.waitForFunction(() => document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden, null, { timeout: 300000 });
  await page.evaluate(() => { const g = window.__city; g.start(); g.setQuality(0, false); document.getElementById('help').hidden = true; });
  let r;
  for (let k = 0; k < 120; k++) {
    r = await page.evaluate(() => { const g = window.__city; g.tick(4, 1 / 30); const T = g.tlv.tiles; return { loaded: T.filter(t => t.st === 2).length, want: T.filter(t => t.d < 900).length, busy: g.tlv.busy }; });
    if (r.loaded >= r.want && !r.busy) break; await page.waitForTimeout(150);
  }
  console.log('tiles', JSON.stringify(r));
  console.log('state', JSON.stringify(await page.evaluate(() => { const g = window.__city, P = g.player; return { p: [+P.x.toFixed(1), +P.z.toFixed(1)], polys: g.tlv.poly.size }; })));
  if (process.env.PRE) console.log('pre:', JSON.stringify(await page.evaluate(s => { const g = window.__city; return eval(s); }, process.env.PRE)));
  for (const v of VIEWS) {
    const [name, p, t, fov] = v.split('|');
    const q = await page.evaluate(([p, t, fov]) => { const g = window.__city; g.freeCam(eval(p), eval(t), +fov || 50, true); g.step(20, 1 / 60);
      const i = g.renderer.info.render; return { calls: i.calls, tris: i.triangles }; }, [p, t, fov]);
    for (let k = 0; k < 120; k++) { const w = await page.evaluate(() => { const g = window.__city; g.step(2, 1 / 60); const T = g.tlv.tiles; return T.filter(t => t.st === 2).length >= T.filter(t => t.d < 900).length && !g.tlv.busy && !T.some(t => t.dq || (t.bs && t.d < 100 && !t.Dc)); }); if (w) break; await page.waitForTimeout(150); }
    await page.screenshot({ path: OUT + '/' + name + '.png', timeout: 240000 });
    console.log(name, JSON.stringify(q));
  }
  console.log('errors', JSON.stringify(errors.filter(e => !/GPU stall|Trystero|esm/.test(e)).slice(0, 8)));
  await browser.close();
})();

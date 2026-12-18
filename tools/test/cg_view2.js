// free-camera views: node cg_view.js SP OUTDIR 'name|[px,py,pz]|[tx,ty,tz]|fov' ... (expressions may use g = window.__city)
// env PLAYER='[x,z,a]' puts the player there first; env PRE='js' runs code (with g) before the shots
const { chromium } = require('playwright');
const { open } = require('./cg1.js');
const SP = process.argv[2], OUT = SP + '/' + process.argv[3], VIEWS = process.argv.slice(4);
(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const { page, errors } = await open(browser, +(process.env.W || 768), +(process.env.H || 432));
  await page.goto('http://127.0.0.1:' + (process.env.PORT || 8765) + '/city/' + (process.env.PAGE||'') + (process.env.Q ? '?' + process.env.Q : ''), { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('play').disabled || document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden, null, { timeout: 300000 });
  const err = await page.evaluate(() => document.getElementById('err').hidden ? '' : document.getElementById('err').textContent);
  if (err) { console.log('LOAD ERROR', err); console.log('errors', JSON.stringify(errors.slice(0, 8))); await browser.close(); return; }
  await page.evaluate(() => { const g = window.__city; g.start(); g.setQuality(0, false); document.getElementById('help').hidden = true; });
  if (process.env.NPC) await page.waitForFunction(() => window.__city.NPC_T.length >= window.__city.npcIds.length, null, { timeout: 300000, polling: 1000 }).catch(() => {});
  if (process.env.PLAYER) await page.evaluate(s => { const g = window.__city, P = g.player, v = eval('(' + s + ')');
    P.x = v[0]; P.z = v[1]; P.y = g.groundY(P.x, P.z); P.a = v[2]; g.tick(30, 1 / 60); }, process.env.PLAYER);
  if (process.env.PRE) console.log('pre:', JSON.stringify(await page.evaluate(s => { const g = window.__city; return eval(s); }, process.env.PRE)));
  for (const v of VIEWS) {
    const [name, p, t, fov] = v.split('|');
    const r = await page.evaluate(([p, t, fov, show]) => { const g = window.__city; g.freeCam(eval(p), eval(t), +fov || 50, show); g.step(20, 1 / 60);
      const i = g.renderer.info.render; return { calls: i.calls, tris: i.triangles }; }, [p, t, fov, !!process.env.SHOW]);
    await page.waitForTimeout(200);
    await page.screenshot({ path: OUT + '/' + name + '.png', timeout: 240000 });
    console.log(name, JSON.stringify(r));
  }
  console.log('errors', JSON.stringify(errors.filter(e => !/GPU stall/.test(e)).slice(0, 8)));
  await browser.close();
})();

// The Debug game: its button, every gun, the jump from the list (on foot, from a car) and from the big map, and nothing of it saved.
// Usage: [MOB=1] node tools/test/debug_test.js tools/test [OUT.png prefix] [URL]
const { chromium, devices } = require('playwright'), { open } = require('./cg1.js');
(async () => {
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] }), mob = !!process.env.MOB, out = process.argv[3];
  const { page, errors } = await open(mob ? { newPage: async () => (await b.newContext({ ...devices['iPhone 13 landscape'], deviceScaleFactor: 1 })).newPage() } : b, 900, 560);
  await page.goto(process.argv[4] || 'http://127.0.0.1:8765/city/', { waitUntil: 'load' });
  await page.evaluate(() => localStorage.setItem('sb-rob', JSON.stringify({ own: { pistol: { in: 9, res: 20 } }, m: 777 }))); await page.reload({ waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('dbg').disabled, null, { timeout: 200000 });
  const shot = async n => { if (out) await page.screenshot({ path: out + n + '.png', timeout: 90000 }); }, ev = (f, a) => page.evaluate(f, a), R = {};
  await shot('0');
  await ev(() => { window.requestAnimationFrame = () => 0; });
  await page.evaluate(() => document.getElementById('dbg').click());
  const run = async (n, each = 6) => { for (let i = 0; i < n; i++) { await ev(k => window.__city.tick(k, 1 / 30), each); await page.waitForTimeout(40); } }, draw = () => ev(() => window.__city.step(1, 1 / 60));
  const land = async () => { let n = 0; do { await page.evaluate(() => window.__city.tick(6, 1 / 30)); await page.waitForTimeout(60); } while (++n < 150 && await ev(() => ROBD.going)); return n; };
  const at = () => ev(() => { const p = window.__city.player; return [Math.round(p.x), Math.round(p.z), +p.y.toFixed(1), !!p.car]; });
  await ev(() => window.__city.setQuality(0, false)); await run(10);
  R.guns = await ev(() => JSON.stringify(ROB.W.own)); R.name = await ev(() => ROBG.ORDER.length === Object.keys(ROB.W.own).length);
  await ev(() => document.getElementById('dB').click()); R.places = await ev(() => [...document.querySelectorAll('#dM .g button')].map(b => b.textContent + (b.at ? '' : '*'))); await draw(); await shot('1');
  const jump = async t => { await ev(() => { if (document.getElementById('dM').hidden) document.getElementById('dB').click(); }); await page.evaluate(t => [...document.querySelectorAll('#dM .g button')].find(b => b.textContent.includes(t)).click(), t).catch(async e => { throw new Error(t + ': ' + JSON.stringify(R) + await ev(() => JSON.stringify([ROB.menu, ROBD.going, ROBP.busy, document.querySelectorAll('#dM button').length, window.__city.player.down]))); }); const n = await land(); return [t, n, ...await at()]; };
  R.jumps = []; for (const t of process.env.ALL ? R.places.slice(1).map(p => p.split(' ').slice(1).join(' ')) : ['חוף הים', 'שוק הכרמל', 'חנות הנשק']) R.jumps.push(await jump(t));
  await draw(); await shot('2');
  await ev(() => { const g = window.__city, c = g.cars.filter(c => !c.hidden && c.mode === 'parked').sort((a, b) => Math.hypot(a.x - g.player.x, a.z - g.player.z) - Math.hypot(b.x - g.player.x, b.z - g.player.z))[0]; g.enterCar(c); g.tick(5, 1 / 30); });
  R.inCar = await at(); R.fromCar = await jump('כיכר רבין');
  // (the big map: a real tap on it, then the button)
  await ev(() => document.getElementById('dB').click()); await ev(() => document.querySelector('#dM .m').click());
  // (the map moves by the game's own frame)
  const frames = async (n, f) => { for (let i = 0; i < n; i++) { await ev(() => ROB.E.dev('frame')(performance.now())); await page.waitForTimeout(60); if (f && await ev(f)) break; } };
  await frames(60, () => !ROB.E.dev('BM').fly);
  const v = page.viewportSize(); await page.mouse.move(v.width * .4, v.height * .35); await page.mouse.down(); await page.mouse.up(); await page.waitForTimeout(300); await frames(2); R.goal = await ev(() => JSON.stringify(ROB.E.dev('BM').goal));
  R.mapBtn = await ev(() => { const j = document.getElementById('dJ'); if (j.hidden) return 'hidden'; const r = j.getBoundingClientRect(); return document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2) === j; }); await shot('3');
  await ev(() => document.getElementById('dJ').click()); await frames(60, () => !ROB.E.mapOn()); R.going = await ev(() => ROBD.going); R.mapJump = [await land(), ...await at()];
  R.saved = await ev(() => localStorage.getItem('sb-rob')); R.veil = await ev(() => document.getElementById('dV').hidden);
  delete R.places; console.log(JSON.stringify(R)); console.log('errors', JSON.stringify(errors.filter(e => !/GPU stall|GL Driver/.test(e)).slice(0, 6))); await b.close();
})().catch(e => { console.error('FAIL', e.message); process.exit(1); });

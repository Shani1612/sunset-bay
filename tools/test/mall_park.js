// A phone: into the Center, 400 m away (its inside is put away), and back: the same pictures before and after, no errors.
//   node tools/test/mall_park.js tools/test OUTDIR
const { chromium, devices } = require('playwright'), { open } = require('./cg1.js'), fs = require('fs'), O = process.argv[3] || '/tmp';
(async () => {
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const { page, errors } = await open({ newPage: async () => (await b.newContext({ ...devices['iPhone 13 landscape'], deviceScaleFactor: 1 })).newPage() });
  await page.route(/\/city\/(index\.html)?\?/, async r => { const q = await r.fetch(); r.fulfill({ response: q, body: (await q.text()).replace('window.__city={', 'window.__city={dev:s=>eval(s),') }); });
  await page.goto('http://127.0.0.1:8765/city/?city=tlv', { waitUntil: 'load' }); await page.waitForFunction(() => document.getElementById('start').classList.contains('ready'), null, { timeout: 120000 });
  await page.evaluate(() => { __city.start(); document.getElementById('help').hidden = true; });
  const at = (x, z, n) => page.evaluate(async ([x, z, n]) => { const g = __city; for (let i = 0; i < n; i++) { g.player.x = x; g.player.z = z; g.tick(2, 1 / 20); await new Promise(r => setTimeout(r, 120)); } }, [x, z, n]);
  const st = () => page.evaluate(() => __city.dev("JSON.stringify({blob:MPK.blob&&Math.round(MPK.blob.size/1048576),out:MPK.out,back:MPK.back&&MPK.back.length,n:MPK.things().length,pics:MPK.T.length,packed:MPK.T.filter(t=>t.packed).length,gone:MPK.T.filter(t=>t.gone).length,kb:Math.round(MPK.T.reduce((s,t)=>s+(t.packed?t.packed.size:0),0)/1024),tex:renderer.info.memory.textures,geos:renderer.info.memory.geometries,warm:WARM.q.length})"));
  const G = JSON.parse(await page.evaluate(() => __city.dev("JSON.stringify(TLVD.dzo.gates.slice(0,3).map(g=>[g.x,g.z]))"))), N = JSON.parse(await page.evaluate(() => __city.dev("JSON.stringify(TLVD.dz.walk.nodes.filter((q,i)=>i%9==0).slice(0,2))")));
  console.log('gates', JSON.stringify(G), 'nodes', JSON.stringify(N)); const P = [[G[0][0], G[0][1], 1.7], [G[1][0], G[1][1], 1.7]], n0 = [N[0][0], N[0][2]]; P.push([n0[0], n0[1], 1.7]);
  const shots = async t => { for (let i = 0; i < P.length; i++) { await at(P[i][0], P[i][1], 14); const u = await page.evaluate(([x, z, y]) => { const g = __city; g.freeCam([x, y, z], [x + 6, y, z + 5], 65, true); for (let k = 0; k < 3; k++) g.step(1, 1 / 600); const u = g.renderer.domElement.toDataURL('image/jpeg', .9); g.freeCam(null); return u; }, P[i]).catch(e => { console.log('shot', e.message.slice(0, 200)); return null; }); if (u) fs.writeFileSync(O + '/park_' + t + i + '.jpg', Buffer.from(u.split(',')[1], 'base64')); } };
  await at(...G[0], 60); for (let i = 0; i < 12 && !JSON.parse(await st()).blob; i++) await at(...G[0], 15);
  console.log('in', await st()); await shots('a'); await at(G[0][0] - 420, G[0][1] - 420, 25); console.log('away', await st()); await at(...G[0], 45); for (let i = 0; i < 10; i++) { const q = JSON.parse(await st()); if (!q.out && !q.back) break; console.log("  still", q.gone); await at(...G[0], 10); } console.log('back', await st()); await shots('b'); console.log('end', await st());
  console.log('errors', errors.filter(e => !/GPU stall|404/.test(e)).slice(0, 6)); await b.close();
})().catch(e => { console.log('FAIL', e.message.slice(0, 500)); process.exit(1); });

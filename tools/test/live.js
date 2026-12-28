// Tel Aviv kept open for many tries: node live.js SP [port 9099]. Then: curl -d 'js (with g)' localhost:9099/eval ;
// curl -d 'path.png' localhost:9099/shot ; curl -d @file.js localhost:9099/def (functions of the game redefined)
const { chromium } = require('playwright'), http = require('http'), { open } = require('./cg1.js');
(async () => {
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const { page, errors } = await open(b, +(process.env.W || 768), +(process.env.H || 432));
  if (process.env.MOB) await page.addInitScript(() => { window.ontouchstart = null; });      // (MOB=1: as a phone)
  // (the game's own scope opened for the tests, in this page only: g.dev('...'))
  await page.route(u => /\/(city\/|index\.html)?(\?.*)?$/.test(u.pathname + u.search), async r => { const a = await r.fetch(), t = await a.text(); r.fulfill({ response: a, body: t.replace('window.__city={', 'window.__city={dev:s=>eval(s),') }); });
  await page.goto('http://127.0.0.1:' + (process.env.PORT || 8765) + (process.env.PORT === '8766' ? '/?city=tlv' + (process.env.Q ? '&' + process.env.Q : '') : '/city/?city=tlv' + (process.env.Q ? '&' + process.env.Q : '')), { waitUntil: 'load' });
  await page.waitForFunction(() => document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden, null, { timeout: 300000 });
  await page.evaluate(() => { const g = window.__city; g.start(); g.setQuality(0, false); document.getElementById('help').hidden = true; });
  http.createServer((q, r) => { let s = ''; q.on('data', d => s += d); q.on('end', async () => { let o;
    try {
      if (q.url === '/eval') o = JSON.stringify(await page.evaluate(s => { const g = window.__city; return eval(s); }, s));
      else if (q.url === '/shot') { await page.screenshot({ path: s, timeout: 240000 }); o = 'ok'; }
      else if (q.url === '/def') { o = await page.evaluate(s => { const F = s.split(/\n(?=function )/).filter(x => /^function /.test(x)); for (const x of F) { const n = /^function (\w+)/.exec(x)[1]; let w = ''; try { window.__city.dev(n); } catch (e) { w = 'window.'; } window.__city.dev(w + n + '=' + x.replace(/\n(const|\/\/)[\s\S]*$/, '')); } return F.length; }, s) + ''; }
      else if (q.url === '/errors') o = JSON.stringify(errors.slice(-12));
      else if (q.url === '/quit') { r.end('bye'); await b.close(); process.exit(0); }
    } catch (e) { o = 'ERR ' + e.message.slice(0, 600); }
    r.end((o === undefined ? 'undefined' : o) + '\n'); }); }).listen(+(process.argv[3] || 9099), () => console.log('READY'));
})();

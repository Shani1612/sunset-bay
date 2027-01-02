// gore_stress.js on a phone (emulated) or a computer: node tools/test/gore_phone.js tools/test [pc] ; Q='&gore=0' turns it off
const { chromium, devices } = require('playwright'), { open } = require('./cg1.js'), fs = require('fs');
(async () => {
  const pc = process.argv[3] === 'pc', b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox', '--js-flags=--expose-gc', '--enable-precise-memory-info'] });
  const { page, errors } = await open({ newPage: async () => (await b.newContext(pc ? { viewport: { width: 768, height: 432 } } : { ...devices['iPhone 13 landscape'], deviceScaleFactor: 1 })).newPage() });
  await page.route(/\/city\/(index\.html)?\?/, async r => { const q = await r.fetch(); r.fulfill({ response: q, body: (await q.text()).replace('window.__city={', 'window.__city={dev:s=>eval(s),') }); });
  await page.goto('http://127.0.0.1:8765/city/?city=tlv&warm=2000' + (process.env.Q || ''), { waitUntil: 'load' });
  await page.waitForFunction(() => document.getElementById('start').classList.contains('ready'), null, { timeout: 120000 });
  await page.evaluate(() => { window.requestAnimationFrame = () => 0; __city.start(); });
  const ev = s => page.evaluate(async s => { const g = window.__city, D = g.dev, h = g.hw; window.gc && gc(); return JSON.stringify(await eval('(async()=>{' + s + '})()')); }, s);
  await ev(fs.readFileSync(__dirname + '/gore_street.js', 'utf8')); const mb = () => ev("return Math.round(performance.memory.usedJSHeapSize/1048576)");
  const m0 = await mb(); console.log(pc ? 'pc' : 'phone', 'mobile', await ev("return D('MOBILE')"), 'JS MB', m0);
  console.log(await ev(fs.readFileSync(__dirname + '/gore_stress.js', 'utf8'))); console.log('JS MB after', await mb(), 'errors', errors.filter(e => !/GPU stall|404/.test(e)).slice(0, 5)); await b.close();
})().catch(e => { console.log('FAIL', (e.stack || e.message).slice(0, 900)); process.exit(1); });

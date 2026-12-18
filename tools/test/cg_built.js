const { chromium } = require('playwright');
const { open } = require(process.env.CG_HELPER || './cg1.js');
(async () => {
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const { page, errors } = await open(browser, 800, 500);
  await page.goto('http://127.0.0.1:8766/index.html', { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('play').disabled || document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden, null, { timeout: 300000 }).catch(() => errors.push('load timeout'));
  await page.evaluate(() => window.__city.start());
  await page.waitForFunction(() => window.__city.NPC_T.length >= window.__city.npcIds.length && Object.keys(window.__city.CROWD).length > 0, null, { timeout: 300000, polling: 1000 }).catch(() => errors.push('people timeout'));
  const r = await page.evaluate(() => { const g = window.__city; g.tick(120, 1 / 60); return { err: document.getElementById('err').hidden ? '' : document.getElementById('err').textContent, people: g.npcIds, types: g.NPC_T.length, crowd: Object.keys(g.CROWD), hero: !!g.player.model.hero, clips: Object.keys(g.player.model.A || {}).length, cars: g.cars.length, peds: g.peds.length }; });
  console.log(JSON.stringify(r)); console.log('errors', JSON.stringify(errors.filter(e => !/GPU stall/.test(e)).slice(0, 8)));
  await browser.close();
})();

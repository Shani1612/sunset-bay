// evaluate an expression in the started game: node cg_eval.js SP 'expr' [steps]
const { chromium } = require('playwright');
const { open } = require('./cg1.js');
const SP = process.argv[2];
(async () => {
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const { page, errors } = await open(browser, 640, 360);
  await page.goto('http://127.0.0.1:8765/city/' + (process.env.PAGE||''), { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('play').disabled || !document.getElementById('err').hidden, null, { timeout: 300000 });
  const r = await page.evaluate(([src, n]) => { const g = window.__city; g.start(); if (n) g.step(n, 1 / 30); const H = g.hw; return JSON.stringify(eval(src)); }, [process.argv[3], +(process.argv[4] || 0)]);
  console.log(r);
  console.log('errors', JSON.stringify(errors.filter(e => !/GPU stall/.test(e)).slice(0, 12)));
  await browser.close();
})();

// what holds the page's memory: a sampling heap profile from load to Play (+3 s), after a full GC; the top
// functions by live bytes they allocated (self), and the heap before and after the GC
const { chromium, devices } = require('playwright');
(async () => {
  const SP = process.argv[2], T = SP + '/three/package/examples/js';
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox', '--js-flags=--expose-gc'] });
  const ctx = await browser.newContext({ ...devices['iPhone 13 landscape'] });
  const page = await ctx.newPage();
  await page.route(/cdnjs\.cloudflare\.com|cdn\.jsdelivr/, r => r.abort());
  await page.route('**/three.js/r128/three.min.js', r => r.fulfill({ path: SP + '/three.min.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/loaders/GLTFLoader.js', r => r.fulfill({ path: T + '/loaders/GLTFLoader.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/utils/SkeletonUtils.js', r => r.fulfill({ path: T + '/utils/SkeletonUtils.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/loaders/DRACOLoader.js', r => r.fulfill({ path: T + '/loaders/DRACOLoader.js', contentType: 'application/javascript' }));
  await page.route('**/examples/js/libs/draco/**', r => { const f = r.request().url().split('/').pop(); r.fulfill({ path: T + '/libs/draco/' + f, contentType: f.endsWith('.wasm') ? 'application/wasm' : 'application/javascript' }); });
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('HeapProfiler.enable');
  await cdp.send('HeapProfiler.startSampling', { samplingInterval: 65536 });
  await page.goto('http://127.0.0.1:' + (process.env.PORT || 8766) + '/' + (process.env.PAGE || 'index.html'), { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('play').disabled, null, { timeout: 300000 });
  await page.tap('#play');await page.waitForTimeout(3000);
  const before = await cdp.send('Runtime.getHeapUsage');
  await page.evaluate(() => { gc(); gc(); });
  const after = await cdp.send('Runtime.getHeapUsage');
  const { profile } = await cdp.send('HeapProfiler.stopSampling');
  const byFn = {};
  const walk = (n, path) => { const f = n.callFrame, k = (f.functionName || '(anon)') + ' ' + f.url.split('/').pop() + ':' + f.lineNumber;
    const self = n.selfSize; if (self) byFn[k] = (byFn[k] || 0) + self; for (const c of n.children) walk(c, path); };
  walk(profile.head);
  console.log('heap MB before gc', Math.round(before.usedSize / 1e6), 'after', Math.round(after.usedSize / 1e6), 'sampled live MB', Math.round(Object.values(byFn).reduce((a, b) => a + b, 0) / 1e6));
  console.log(Object.entries(byFn).sort((a, b) => b[1] - a[1]).slice(0, 25).map(([k, v]) => Math.round(v / 1e6) + ' MB  ' + k).join('\n'));
  await browser.close();
})();

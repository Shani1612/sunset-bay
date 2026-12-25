// The garage page as a person uses it: every car in turn, its doors, the lift, x-ray, taking apart, the drawing over it.
// node car_garage.js TOOLS OUTDIR [cars, with commas]
const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
const D = path.resolve(process.argv[2]), O = process.argv[3];
const CARS = (process.argv[4] || 'hatch,city,sedan,wagon,cross,suv,pickup,van,coupe').split(',');
const FULL = (process.env.FULL || 'hatch,suv,van').split(',');
fs.mkdirSync(O, { recursive: true });

(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 1100, height: 640 } }), E = [];
  p.on('pageerror', e => E.push(e.message));
  p.on('console', m => { if (m.type() === 'error') E.push(m.text()); });
  await p.route('**/three.min.js', r => r.fulfill({ path: D + '/three.min.js' }));
  await p.route('**/examples/js/**', r => {
    const f = r.request().url().split('/examples/js/')[1];
    r.fulfill({ path: D + '/three/package/examples/js/' + f, contentType: f.endsWith('.wasm') ? 'application/wasm' : 'application/javascript' });
  });
  await p.goto('http://127.0.0.1:8765/car/car_viewer.html?car=' + CARS[0]);
  const ready = () => p.waitForFunction('window.VIEW&&VIEW.ready', null, { timeout: 90000 });
  const shot = n => p.screenshot({ path: O + '/' + n + '.png' });
  const doors = async () => { for (const x of await p.$$('#opens button')) await x.click(); };
  await ready();
  for (const c of CARS) {
    if (!await p.$('#cars button[data-c=' + c + '][aria-pressed=true]')) { await p.click('#cars button[data-c=' + c + ']'); await ready(); }
    const n = await p.textContent('#count');
    await doors(); await p.click('#paint button:nth-child(3)'); await p.waitForTimeout(4000); await shot(c + '_open'); await doors();
    if (FULL.includes(c)) {
      await p.click('#li'); await p.waitForTimeout(4000); await shot(c + '_lift'); await p.click('#li');
      await p.click('#xr'); await p.waitForTimeout(3000); await shot(c + '_xray'); await p.click('#xr');
      await p.click('#bx'); await p.waitForTimeout(4000); await shot(c + '_apart'); await p.click('#bx');
      await p.waitForTimeout(3000); await p.click('#bps button:nth-child(2)'); await p.click('#orth button[data-k=side]');
      await p.waitForTimeout(2500); await shot(c + '_sheet'); await p.click('#bps button:nth-child(1)'); await p.click('#orth button[data-k=""]');
    }
    console.log(c, n, E.length ? E.splice(0).slice(0, 3) : 'ok');
  }
  await b.close();
})();

// Pictures of a car's lamps, taken from the full model straight at each lamp: node car/lamp_pics.js CAR JOBS.json OUTDIR   (server on 8765)
// <base>_col.png: as it looks unlit; <base>_lit.png: what shines in which light (red: day light / tail, green: beam / brake, blue: indicator, white: reverse)
const { chromium } = require('playwright'), fs = require('fs'), D = __dirname + '/../tools/test', [, , car, jobs, out] = process.argv;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 200, height: 200 } }); p.on('pageerror', e => console.log(e.message));
  await p.route('**/three.min.js', r => r.fulfill({ path: D + '/three.min.js' }));
  await p.route('**/examples/js/**', r => { const f = r.request().url().split('/examples/js/')[1]; r.fulfill({ path: D + '/three/package/examples/js/' + f, contentType: f.endsWith('.wasm') ? 'application/wasm' : 'application/javascript' }); });
  await p.goto('http://127.0.0.1:8765/car/car_viewer.html?shot&car=' + car); await p.waitForFunction('window.VIEW&&VIEW.rig&&VIEW.ready!==undefined', null, { timeout: 120000 });
  const r = await p.evaluate(async J => {
    const T = VIEW.THREE, rig = VIEW.rig, sc = VIEW.scene, R = VIEW.renderer, res = {}, S = 3;
    rig.root.updateMatrixWorld(true); R.setPixelRatio(1); R.autoClear = true; const s2 = new T.Scene(); s2.environment = sc.environment; s2.background = new T.Color(0); const black = new T.MeshBasicMaterial({ color: 0, side: 2 });
    for (const j of J) {
      const g = new T.Group(); s2.add(g); const L = []; rig.root.traverse(o => { if (!o.isMesh) return; let q = o, n = ''; while (q && !n) { if (q.name && q.name.startsWith(j.base)) n = q.name; q = q.parent; } if (n) L.push(o); });
      for (const o of L) { const m = new T.Mesh(o.geometry, o.material); m.matrixAutoUpdate = false; m.matrix.copy(o.matrixWorld); m.userData.m = o.material; if (o.material.name === 'lens_amber') { m.material = new T.MeshBasicMaterial({ color: new T.Color('#c06a16').convertSRGBToLinear(), toneMapped: false, transparent: true, opacity: .8, side: 2, depthWrite: false }); m.material.name = 'lens_amber'; } g.add(m); }      // (amber glass shows its colour with no light behind it)
      const d = new T.Vector3(...j.D), c = new T.Vector3(...j.c), cam = new T.OrthographicCamera(-j.w / 2, j.w / 2, j.h / 2, -j.h / 2, .01, 4); cam.position.copy(c).addScaledVector(d, 1.5); cam.lookAt(c); cam.updateMatrixWorld(true);
      const shoot = () => { R.setSize(j.W * S, j.H * S); R.render(s2, cam); const cv = document.createElement('canvas'); cv.width = j.W; cv.height = j.H; const x = cv.getContext('2d'); x.imageSmoothingQuality = 'high'; if (j.flip) { x.translate(j.W, 0); x.scale(-1, 1); } x.drawImage(R.domElement, 0, 0, j.W, j.H); return cv.toDataURL('image/png'); };
      R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = .9; const old = []; for (const m of g.children) if (/^lens/.test(m.material.name)) { old.push([m.material, m.material.envMapIntensity]); m.material.envMapIntensity = 0; } const col = shoot(); old.forEach(([m, v]) => m.envMapIntensity = v);
      R.toneMapping = T.NoToneMapping; const K = { drl: [1, 0, 0], low: [0, 1, 0], high: [0, .55, 0], tail: [1, 0, 0], brake: [0, 1, 0], ind: [0, 0, 1], rev: [1, 1, 1] };
      for (const m of g.children) { const n = m.userData.m.name; if (/^lens|^proj_glass/.test(n)) { m.visible = false; continue; } const k = n.startsWith('L_') ? K[n.slice(2).replace(/^ind.*/, 'ind')] : n === 'reflector_low' ? [0, .30, 0] : n === 'reflector_high' ? [0, .12, 0] : null; m.material = k ? new T.MeshBasicMaterial({ color: new T.Color(...k).convertSRGBToLinear(), side: 2 }) : black; }
      res[j.base] = [col, shoot()]; s2.remove(g);
    } return res;
  }, JSON.parse(fs.readFileSync(jobs)));
  for (const k in r) r[k].forEach((u, i) => fs.writeFileSync(out + '/' + k.replace('/', '') + ['_col', '_lit'][i] + '.png', Buffer.from(u.split(',')[1], 'base64'))); await b.close();
})();

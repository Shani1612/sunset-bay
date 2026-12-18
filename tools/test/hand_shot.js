// close looks at the keeper's hand and the money in it during a hold-up, everything else hidden:
// node hand_shot.js SP OUTDIR t1,t2 …  → OUTDIR/h{t}_{view}.png (views from the money's own axes: above it (the
// thumb's side), below it, its edge, and from its far end)
const { chromium } = require('playwright');
const { open } = require('./cg1.js');
const SP = process.argv[2], OUT = SP + '/' + process.argv[3], TS = (process.argv[4] || '3.3').split(',').map(Number);
(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const { page, errors } = await open(browser, +(process.env.W || 640), +(process.env.H || 480));
  await page.goto('http://127.0.0.1:' + (process.env.PORT || 8765) + '/city/', { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('play').disabled || document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden, null, { timeout: 300000 });
  await page.evaluate(() => { const g = window.__city; g.start(); g.setQuality(0, false); for (const id of ['help', 'fps', 'hud', 'map']) { const e = document.getElementById(id); if (e) e.hidden = true; } });
  await page.waitForFunction(() => window.__city.NPC_T.length >= window.__city.npcIds.length, null, { timeout: 300000, polling: 1000 }).catch(() => {});
  await page.evaluate(() => {
    const g = window.__city, pl = g.player;
    let U0 = null, bd = 1e9;for (const u of g.SHOP_UNITS) { const d = Math.hypot(u.cx - pl.x, u.cz - pl.z);if (d < bd) { bd = d;U0 = u; } }
    pl.x = U0.cx;pl.z = U0.cz;g.updateShops(0, true);g.tick(10, 1 / 30);g.updateShops(0, true);g.tick(30, 1 / 30);
    const U = (U0.keeper && U0.keeper.mode === 'keeper') ? U0 : g.SHOP_ACTIVE.find(u => u.keeper && u.keeper.mode === 'keeper');
    const q = U.keeper, f = q.keep.face;pl.x = q.keep.x + Math.sin(f) * 1.35;pl.z = q.keep.z + Math.cos(f) * 1.35;pl.a = f + Math.PI;g.tick(150, 1 / 30);
    g.hw.robKey();window.__hq = q; });
  for (const T of TS) {
    await page.evaluate(T => { const g = window.__city, R = g.hw.ROB;for (let i = 0; i < 400 && R.hold && R.hold.t < T; i++) g.tick(1, 1 / 30); }, T);
    for (const v of ['y', 'Y', 'z', 'x']) {
      const ok = await page.evaluate(([v, T]) => { const g = window.__city, R = g.hw.ROB, q = window.__hq;
        const o = R.carry && R.carry.visible ? R.carry : (R.wad && R.wad.visible ? R.wad : null);if (!o || !q.pm) return false;
        const keep = new Set([o, q.pm.p.g]);let s = q.pm.p.g;while (s.parent) { keep.add(s);s = s.parent; }
        const scene = s;for (const c of scene.children) if (!c.isLight && !keep.has(c)) { c.userData.hv = c.visible;c.visible = false; }
        const ax = new THREE.Vector3(...{ x: [1, 0, 0], y: [0, 1, 0], Y: [0, -1, 0], z: [0, 0, 1] }[v]).applyQuaternion(o.quaternion);
        const ctr = new THREE.Vector3(0.03, 0, 0).applyQuaternion(o.quaternion).add(o.position), d = 0.32;
        if (v === 'x') ax.multiplyScalar(1).add(new THREE.Vector3(0, 0.5, 0)).normalize();
        g.freeCam([ctr.x + ax.x * d, ctr.y + ax.y * d + 0.02, ctr.z + ax.z * d], [ctr.x, ctr.y, ctr.z], 45, true);
        window.__hide = () => { for (const c of scene.children) if (c.userData.hv !== undefined) { c.visible = c.userData.hv;delete c.userData.hv; } };
        return true; }, [v, T]);
      if (!ok) { console.log('no money in a hand at', T);break; }
      // (rendered with the game's own clock stopped: one tiny step)
      await page.evaluate(() => { const g = window.__city;g.step(1, 1 / 6000); });
      await page.screenshot({ path: OUT + '/h' + T + '_' + v + '.png', timeout: 240000 });
      await page.evaluate(() => window.__hide && window.__hide());
    }
    console.log('t', T);
  }
  console.log('errors', JSON.stringify(errors.filter(e => !/GPU stall/.test(e)).slice(0, 8)));
  await browser.close();
})();

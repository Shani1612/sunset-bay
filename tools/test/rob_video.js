// a video of a shop hold-up: node rob_video.js SP OUTDIR [seconds]  → OUTDIR/f0000.png … (then ffmpeg them);
// env STILLS='2.0,3.2' instead: stills at those hold-up times, OUTDIR/s2_close.png, s2_wide.png …
// The nearest shop with a keeper, the player in front of the counter; a wide camera and a close one on the register,
// each picked from candidates around it so that nothing of the shop stands between it and the people (rays against
// the shop's own meshes). Frames are stepped at 1/30 s, so the video plays at real speed whatever the render takes.
const { chromium } = require('playwright');
const { open } = require('./cg1.js');
const SP = process.argv[2], OUT = SP + '/' + process.argv[3], SECS = +(process.argv[4] || 8.6);
(async () => {
  const fs = require('fs');fs.mkdirSync(OUT, { recursive: true });
  for (const f of fs.readdirSync(OUT)) if (/^f\d+\.png$/.test(f)) fs.unlinkSync(OUT + '/' + f);
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox'] });
  const { page, errors } = await open(browser, +(process.env.W || 960), +(process.env.H || 540));
  await page.goto('http://127.0.0.1:' + (process.env.PORT || 8765) + '/city/', { waitUntil: 'load' });
  await page.waitForFunction(() => !document.getElementById('play').disabled || document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden, null, { timeout: 300000 });
  await page.evaluate(() => { const g = window.__city; g.start(); g.setQuality(0, false); document.getElementById('help').hidden = true; document.getElementById('fps').hidden = true; });
  await page.waitForFunction(() => window.__city.NPC_T.length >= window.__city.npcIds.length, null, { timeout: 300000, polling: 1000 }).catch(() => {});
  const setup = await page.evaluate(([HD, HU, HS]) => {
    const g = window.__city, h = g.hw, pl = g.player;
    let U0 = null, bd = 1e9;for (const u of g.SHOP_UNITS) { const d = Math.hypot(u.cx - pl.x, u.cz - pl.z);if (d < bd) { bd = d;U0 = u; } }
    pl.x = U0.cx;pl.z = U0.cz;g.updateShops(0, true);g.tick(10, 1 / 30);g.updateShops(0, true);g.tick(30, 1 / 30);
    const U = (U0.keeper && U0.keeper.mode === 'keeper') ? U0 : g.SHOP_ACTIVE.find(u => u.keeper && u.keeper.mode === 'keeper');
    const q = U.keeper, f = q.keep.face, fx = Math.sin(f), fz = Math.cos(f), y = U.fl;
    pl.x = q.keep.x + fx * 1.35;pl.z = q.keep.z + fz * 1.35;pl.a = f + Math.PI;g.tick(150, 1 / 30);
    // the register: where the drawer will be (robTill makes it; dropped again until the hold-up)
    const T = h.robTill(U, q), R0 = T.comp ? T.comp(1) : { x: q.x + fx * 0.5, y: y + 1, z: q.z + fz * 0.5 };h.robTillDrop(U);
    const ray = new THREE.Raycaster(), V = (a, b, c) => new THREE.Vector3(a, b, c);
    const clear = (c, p) => { const d = V(p.x - c.x, p.y - c.y, p.z - c.z), L = d.length();ray.set(c, d.normalize());ray.far = L - 0.15;
      return ray.intersectObject(U.g, true).length === 0; };
    const pick = (cx, cy, cz, rads, hs, looks, wantFront) => { let best = null, bs = -1e9;
      for (const r of rads) for (const hh of hs) for (let k = 0; k < 24; k++) { const a = k / 24 * Math.PI * 2;
        const c = V(cx + Math.sin(a) * r, y + hh, cz + Math.cos(a) * r);
        if (!looks.every(p => clear(c, p))) continue;
        // (on the customer side, a little to the side: the keeper's face and the player's back three-quarters)
        const front = (Math.sin(a) * fx + Math.cos(a) * fz), side = Math.abs(Math.sin(a) * fz - Math.cos(a) * fx);
        const s = (wantFront ? front * 1.2 : 0) + side * 0.8 - Math.abs(r - rads[0]) * 0.3;
        if (s > bs) { bs = s;best = [c.x, c.y, c.z]; } }
      return best; };
    const mx = (q.x + pl.x) / 2, mz = (q.z + pl.z) / 2;
    const heads = [{ x: q.x, y: y + 1.55, z: q.z }, { x: pl.x, y: y + 1.55, z: pl.z }, { x: q.x, y: y + 1.0, z: q.z }, { x: pl.x, y: y + 1.0, z: pl.z }];
    const wide = pick(mx, 0, mz, [2.2, 2.6, 1.9, 3.0], [1.9, 2.2, 1.7], heads, true);
    const close = pick(R0.x, 0, R0.z, [0.95, 1.15, 0.8], [1.75, 1.95], [{ x: R0.x, y: R0.y, z: R0.z }, { x: q.x, y: y + 1.45, z: q.z }], false);
    window.__vid = { hd: HD, hu: HU, hs: HS, wide, close, tw: [mx, y + 1.15, mz], tc: [R0.x * 0.7 + q.x * 0.3, R0.y + 0.08, R0.z * 0.7 + q.z * 0.3] };
    return { shop: U.name, kit: (U.lay.items.find(i => i.counter) || {}).n, wide, close };
  }, [process.env.HD || 0.55, +(process.env.HU || 0), process.env.HS || '']);
  console.log('setup', JSON.stringify(setup));
  if (!setup.wide) { console.log('no wide camera'); await browser.close(); return; }
  const N = Math.round(SECS * 30);
  if (process.env.STILLS) {       // (stills only: at these hold-up times (s), from the close camera and the wide one)
    const want = process.env.STILLS.split(',').map(Number);let k = 0;
    for (let i = 0; i < N && k < want.length; i++) {
      const t = await page.evaluate(i => { const g = window.__city, h = g.hw, R = h.ROB;if (i === 15) h.robKey();g.tick(1, 1 / 30);return R.hold ? R.hold.t : (i < 15 ? -1 : 99); }, i);
      if (want[k] < 0 ? i !== 10 : t < want[k]) continue;      // (a negative time: before the hold-up)
      for (const cam of ['close', 'wide'].concat(process.env.HANDS ? ['hand'] : [])) {
        await page.evaluate(cam => { const g = window.__city, V = window.__vid, R = g.hw.ROB;let c = V[cam] || V.wide, tg = cam === 'close' && V.close ? V.tc : V.tw, fov = cam === 'close' ? 40 : 52;
          if (cam === 'hand') {     // (env HANDS: a close look at the money in a hand, from the close camera's side)
            const o = R.carry && R.carry.visible ? R.carry : R.wad;const p = o.position;tg = [p.x, p.y, p.z];
            const k = V.close || V.wide;const d = [k[0] - p.x, k[1] - p.y, k[2] - p.z], L = Math.hypot(...d);if (V.hs) { for (const u of g.SHOP_ACTIVE) if (u.g) u.g.visible = false;const ax = new THREE.Vector3(...{ x: [1, 0, 0], y: [0, 1, 0], z: [0, 0, 1], X: [-1, 0, 0], Y: [0, -1, 0], Z: [0, 0, -1] }[V.hs]).applyQuaternion(o.quaternion);
              const ctr = new THREE.Vector3(0.05, 0, 0).applyQuaternion(o.quaternion).add(p);tg = [ctr.x, ctr.y, ctr.z];g.freeCam([ctr.x + ax.x * (+V.hd), ctr.y + ax.y * (+V.hd) + 0.03, ctr.z + ax.z * (+V.hd)], tg, 45, true);g.step(1, 1 / 600);return; }
            const r = +(V.hd || 0.55);c = [p.x + d[0] / L * r, p.y + d[1] / L * r + (V.hu || 0), p.z + d[2] / L * r];fov = 45; }
          g.freeCam(c, tg, fov, true);g.step(1, 1 / 600); }, cam);
        await page.screenshot({ path: OUT + '/s' + want[k] + '_' + cam + '.png', timeout: 240000 });
      }
      console.log('still', want[k], 't', t.toFixed(2));k++;
    }
    console.log('errors', JSON.stringify(errors.filter(e => !/GPU stall/.test(e)).slice(0, 8)));
    await browser.close();return;
  }
  for (let i = 0; i < N; i++) {
    const st = await page.evaluate(i => { const g = window.__city, h = g.hw, R = h.ROB, V = window.__vid;
      if (i === 15) h.robKey();
      const t = R.hold ? R.hold.t : (i < 15 ? -1 : 9);
      // the cut: wide, then close on the register while it is opened and emptied, then wide again
      const useClose = V.close && t >= 1.05 && t < 4.35;
      const c = useClose ? V.close : V.wide, tg = useClose ? V.tc : V.tw, s = i / 30;
      const dr = useClose ? 0 : 0.12 * Math.sin(s * 0.35);   // (a slow drift on the wide one)
      g.freeCam([c[0] + dr, c[1], c[2] - dr], tg, useClose ? 48 : 52, true);g.step(1, 1 / 30);
      return R.hold ? +R.hold.t.toFixed(2) : null; }, i);
    await page.screenshot({ path: OUT + '/f' + String(i).padStart(4, '0') + '.png', timeout: 240000 });
    if (i % 30 === 0) console.log('frame', i, 't', st);
  }
  console.log('errors', JSON.stringify(errors.filter(e => !/GPU stall/.test(e)).slice(0, 8)));
  await browser.close();
})();

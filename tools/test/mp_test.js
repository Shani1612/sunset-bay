// (v59) multiplayer on the local stand-in for the room (?mp=mock, a BroadcastChannel): three pages in one browser
// context, A the host, B and C guests. Checks: the host and guests, the puppets' looks and places, the players seen
// with names, a car taken and driven, two taking one car, a knock told to the host, the presence's size, the host
// leaving. Usage: node tools/test/mp_test.js tools/test [URLBASE]
const { chromium } = require('playwright');
const SP = process.argv[2], T = SP + '/three/package/examples/js', BASE = process.argv[3] || 'http://127.0.0.1:8765/city/';
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] });
  const ctx = await browser.newContext({ viewport: { width: 420, height: 260 }, deviceScaleFactor: 1 });
  await ctx.route(/cdnjs\.cloudflare\.com|cdn\.jsdelivr/, r => {
    const u = r.request().url();
    if (/three\.min\.js$/.test(u)) return r.fulfill({ path: SP + '/three.min.js', contentType: 'application/javascript' });
    const m = u.match(/examples\/js\/(.*)$/);
    if (m) return r.fulfill({ path: T + '/' + m[1], contentType: m[1].endsWith('.wasm') ? 'application/wasm' : 'application/javascript' });
    return r.abort();
  });
  const errors = {}, P = {};
  const open = async (k, name) => {
    const page = await ctx.newPage();errors[k] = [];
    page.on('pageerror', e => errors[k].push('pageerror: ' + e.message));
    page.on('console', m => { if (m.type() === 'error' && !/GL Driver|GPU stall/.test(m.text())) errors[k].push(m.text().slice(0, 300)); });
    await page.goto(BASE + '?mp=mock', { waitUntil: 'load', timeout: 300000 });
    await page.waitForFunction(() => !document.getElementById('play').disabled || !document.getElementById('err').hidden, null, { timeout: 300000 });
    await page.evaluate(n => { localStorage.setItem('sb-name', n); document.getElementById('mpName').value = n; document.getElementById('mpName').dispatchEvent(new Event('input')); window.__city.start(); window.__city.setQuality(0, false); }, name);
    P[k] = page;return page;
  };
  const ev = (k, f, a) => P[k].evaluate(f, a);
  const res = {};const t0=Date.now();const log=m=>console.log('['+((Date.now()-t0)/1000).toFixed(0)+'s] '+m);
  await open('A', 'Alpha');log('A open');await sleep(2500);
  await open('B', 'Bravo');log('B open');await sleep(1500);
  await open('C', 'Charlie');log('C open');
  await sleep(9000);
  log('// 1. roles');
  // 1. roles
  const role = k => ev(k, () => { const M = window.__city.MP; return { on: M.on, ready: M.ready, host: M.isHost && !M.guest, guest: M.guest, hostPeer: M.host, me: M.me, av: M.av.size, cars: M.cars.size, peds: M.peds.size, rx: M.stats.rx, max: M.stats.max }; });
  res.roles = { A: await role('A'), B: await role('B'), C: await role('C') };
  res.rolesOK = res.roles.A.host && res.roles.B.guest && res.roles.C.guest && res.roles.B.hostPeer === res.roles.A.me && res.roles.C.hostPeer === res.roles.A.me;
  log('// 2. the puppets');
  // 2. the puppets: looks and places (parked: the same place; moving: within what the delay allows)
  const hostCars = await ev('A', () => { const o = {}; for (const c of window.__city.cars) if (!c.hidden && c.nid) o[c.nid] = { k: c.kind, hex: c.hex, plate: c.plate, x: c.x, z: c.z, v: c.v || Math.hypot(c.vx || 0, c.vz || 0), m: c.mode }; return o; });
  const pup = await ev('B', () => { const o = {}; for (const [id, c] of window.__city.MP.cars) o[id] = { k: c.kind, hex: c.hex, plate: c.plate, x: c.x, z: c.z, v: c.v, pk: c.pk }; return o; });
  let n = 0, look = 0, parkE = 0, parkN = 0, moveE = 0, moveN = 0;
  for (const id in pup) { const h = hostCars[id], q = pup[id];if (!h) continue;n++;
    if (h.k === q.k && h.plate === q.plate && h.hex.toLowerCase() === q.hex.toLowerCase()) look++;
    const e = Math.hypot(h.x - q.x, h.z - q.z);
    if (h.m === 'parked') { parkE += e;parkN++; } else if (Math.abs(h.v) > 3) { moveE += e / Math.abs(h.v);moveN++; } }
  res.puppets = { n, sameLook: look, parkedMeanErr: +(parkE / Math.max(1, parkN)).toFixed(3), parkN, movingMeanLagS: +(moveE / Math.max(1, moveN)).toFixed(2), moveN };
  log('// 3. the players');
  // 3. the players: B walks; A sees B move, with a name
  const a0 = await ev('A', () => { const A = [...window.__city.MP.av.values()].find(a => a.nm === 'Bravo'); return A && A.cur ? { x: A.cur.x, z: A.cur.z, label: !!A.label, model: !!A.m } : null; });
  await ev('B', () => window.__city.keys.add('KeyW'));await sleep(3000);await ev('B', () => window.__city.keys.delete('KeyW'));await sleep(800);
  const b1 = await ev('B', () => ({ x: window.__city.player.x, z: window.__city.player.z }));
  const a1 = await ev('A', () => { const A = [...window.__city.MP.av.values()].find(a => a.nm === 'Bravo'); return A && A.m ? { x: A.m.g.position.x, z: A.m.g.position.z, vis: A.m.g.visible, names: [...window.__city.MP.av.values()].map(a => a.nm) } : null; });
  res.players = { before: a0, bTrue: b1, aSees: a1, err: a1 ? +Math.hypot(a1.x - b1.x, a1.z - b1.z).toFixed(2) : null, moved: a0 && a1 ? +Math.hypot(a1.x - a0.x, a1.z - a0.z).toFixed(2) : null };
  log('// 4. B takes');
  // 4. B takes a parked car of the host's (the nearest puppet), drives it; A and C see it driven by B
  const take = await ev('B', () => { const g = window.__city, M = g.MP, p = g.player;
    let best = null, bd = 1e9;for (const [, c] of M.cars) { if (!c.pk || c.police || c.drv) continue;const d = Math.hypot(c.x - p.x, c.z - p.z);if (d < bd) { bd = d;best = c; } }
    if (!best) return null;p.x = best.x + Math.cos(best.a) * (best.hw + 0.9);p.z = best.z - Math.sin(best.a) * (best.hw + 0.9);g.enterCar(best);return { hn: best.hn, d: bd }; });
  res.take = take;
  if (take) {
    await sleep(2500);
    await ev('B', () => window.__city.keys.add('KeyW'));await sleep(2500);await ev('B', () => window.__city.keys.delete('KeyW'));await sleep(1200);
    const bc = await ev('B', () => { const c = window.__city.player.car; return c ? { x: c.x, z: c.z, hn: c.hn } : null; });
    const ac = await ev('A', hn => { const c = window.__city.cars.find(c => c.nid === hn); return c ? { mode: c.mode, claim: !!c.claim, x: c.x, z: c.z } : null; }, take.hn);
    const cc = await ev('C', hn => { const c = window.__city.MP.cars.get(hn); return c ? { drv: !!c.drv, x: c.x, z: c.z } : null; }, take.hn);
    res.drive = { B: bc, A: ac, C: cc, errA: bc && ac ? +Math.hypot(ac.x - bc.x, ac.z - bc.z).toFixed(2) : null, errC: bc && cc ? +Math.hypot(cc.x - bc.x, cc.z - bc.z).toFixed(2) : null };
    // 5. C tries to take the same car: put out again
    const ctry = await ev('C', hn => { const g = window.__city, c = g.MP.cars.get(hn);if (!c) return 'no car';const was = c.drv;c.drv = null;g.player.x = c.x + 3;g.player.z = c.z;g.enterCar(c);return { entered: g.player.car === c, wasDriven: !!was }; }, take.hn);
    await sleep(5000);
    res.contest = { tried: ctry, C_inCar: await ev('C', () => !!window.__city.player.car), B_inCar: await ev('B', () => !!window.__city.player.car) };
    // B gets out: the host has the car back
    await ev('B', () => { const g = window.__city;g.player.car.v = 0;g.player.car.vx = g.player.car.vz = 0;g.exitCar(); });await sleep(2500);
    res.release = await ev('A', hn => { const c = window.__city.cars.find(c => c.nid === hn); return c ? { mode: c.mode, claim: c.claim || null } : null; }, take.hn);
  }
  log('// 6. C knocks');
  // 6. C knocks one of the host's people: down on all three
  const kn = await ev('C', () => { const g = window.__city, M = g.MP, p = g.player;let best = null, bd = 1e9;
    for (const [, q] of M.peds) { if (q.mode !== 'puppet') continue;const d = Math.hypot(q.x - p.x, q.z - p.z);if (d < bd) { bd = d;best = q; } }
    if (!best) return null;g.knock(best, { vx: 5, vz: 0, v: 5, a: 0 });return { id: best.nid, d: bd }; });
  res.knockSent = kn;
  if (kn) { await sleep(2500);
    res.knock = { A: await ev('A', id => { const q = window.__city.peds.find(q => q.nid === id); return q ? q.mode : null; }, kn.id),
      B: await ev('B', id => { const q = window.__city.MP.peds.get(id); return q ? q.mode : 'unseen'; }, kn.id),
      C: await ev('C', id => { const q = window.__city.MP.peds.get(id); return q ? q.mode : 'unseen'; }, kn.id) }; }
  // 7. presence sizes
  res.presenceMax = { A: (await role('A')).max, B: (await role('B')).max, C: (await role('C')).max };
  // 8. the clock and weather: the guests' follow the host's
  res.sky = { A: await ev('A', () => ({ h: +window.__city.hw.WX.st, st: window.__city.hw.WX.st })), B: await ev('B', () => ({ st: window.__city.hw.WX.st, mode: window.__city.hw.WX.mode })) };
  res.fps = { A: await ev('A', () => window.__city.quality.fps), B: await ev('B', () => window.__city.quality.fps) };
  log('// 9. the host leaves');
  // 9. the host leaves: B (the earlier guest) takes over; C follows B with moving cars
  await ev('A', () => window.__mpMock.kill());await P.A.close();
  await sleep(9000);
  res.after = { B: await role('B'), C: await role('C') };
  const mv = await ev('C', () => { let m = 0, n = 0;for (const [, c] of window.__city.MP.cars) { n++;if (!c.pk && Math.abs(c.v) > 1) m++; } return { n, moving: m }; });
  res.after.Cmoving = mv;
  res.after.ok = res.after.B.host && res.after.C.guest && res.after.C.hostPeer === res.after.B.me;
  res.errors = errors;
  console.log(JSON.stringify(res, null, 1));
  await browser.close();
})().catch(e => { console.error('FAIL', e); process.exit(1); });

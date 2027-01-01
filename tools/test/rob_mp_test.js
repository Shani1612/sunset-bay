// Robbing together (?rob=1&mp=mock): two pages, A the host, B a guest. B robs a shop with A beside: both get a share, the host's police come and B
// sees their stars; B's gun is in the hand A sees; A's officer arrests B. Usage: node tools/test/rob_mp_test.js tools/test
const { chromium } = require('playwright');
const SP = process.argv[2], T = SP + '/three/package/examples/js', BASE = 'http://127.0.0.1:8765/city/', sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const br = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist', '--no-sandbox', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'] });
  const ctx = await br.newContext({ viewport: { width: 480, height: 300 }, deviceScaleFactor: 1 });
  await ctx.route(/cdnjs\.cloudflare\.com|cdn\.jsdelivr|fonts\./, r => { const u = r.request().url(); if (/three\.min\.js$/.test(u)) return r.fulfill({ path: SP + '/three.min.js', contentType: 'application/javascript' }); const m = u.match(/examples\/js\/(.*)$/);
    return m ? r.fulfill({ path: T + '/' + m[1], contentType: m[1].endsWith('.wasm') ? 'application/wasm' : 'application/javascript' }) : r.abort(); });
  await ctx.route(u => /\/city\/$/.test(u.pathname), async r => { const a = await r.fetch(); r.fulfill({ response: a, body: (await a.text()).replace('window.__city={', 'window.__city={dev:s=>eval(s),') }); });
  const errors = {}, P = {};
  const open = async (k, name) => { const p = await ctx.newPage(); errors[k] = []; p.on('pageerror', e => errors[k].push(e.stack.slice(0, 400))); p.on('console', m => { if (m.type() === 'error' && !/GL Driver|GPU stall|ERR_FAILED/.test(m.text())) errors[k].push(m.text().slice(0, 300)); });
    await p.goto(BASE + '?mp=mock&rob=1&warm=2000', { waitUntil: 'commit', timeout: 200000 }); await p.waitForFunction(() => window.__city && (document.getElementById('start').classList.contains('ready') || !document.getElementById('err').hidden), null, { timeout: 200000 });
    await p.evaluate(n => { window.requestAnimationFrame = () => 0; document.getElementById('mpName').value = n; document.getElementById('mpName').dispatchEvent(new Event('input')); const g = window.__city; g.start(); g.setQuality(0, false); }, name); P[k] = p; };
  const ev = (k, js) => P[k].evaluate(s => window.__city.dev(s), js);
  // (both cities go on together, each by its own clockwork, at the pace of the wall clock that the net uses)
  const run = async (sec, each) => { const t0 = Date.now(); let n = 0; while ((Date.now() - t0) / 1000 < sec) { const t = Date.now(); await Promise.all(Object.keys(P).map(k => P[k].evaluate(([e, d]) => { const g = window.__city; if (e) g.dev(e); g.tick(Math.max(1, Math.round(d * 30)), 1 / 30); }, [each && each[k], Math.min(.3, run.d || .1)]))); run.d = (Date.now() - t) / 1000; n++; if (run.d < .03) await sleep(25); } return n; };
  const t0 = Date.now(), log = (...a) => console.log('[' + ((Date.now() - t0) / 1000 | 0) + 's]', ...a), res = {};
  await open('A', 'Alpha'); await run(3); await open('B', 'Bravo'); await run(5); log('open', errors);
  log('roles', await ev('A', 'MP.guest+" "+MP.av.size'), await ev('B', 'MP.guest+" "+MP.av.size+" cars "+MP.cars.size+" peds "+MP.peds.size'));
  const place = d => `(()=>{const S=TLVST.shops.filter(s=>s.o.kind==='grocery').sort((a,b)=>Math.hypot(a.x,a.z)-Math.hypot(b.x,b.z))[0];window.SS=S;const T=TILLS.list.find(t=>t.S===S);window.TT=T;player.x=T.x-T.d[0]*${d}+T.d[1]*${d > 2 ? .8 : 0};player.z=T.z-T.d[1]*${d}-T.d[0]*${d > 2 ? .8 : 0};player.y=S.o.y;player.a=camYaw=Math.atan2(T.d[0],T.d[1]);return 0})()`;
  await ev('A', place(3)); await ev('B', place(1.9)); await ev('A', "ROB.draw('rifle')"); await ev('B', "ROB.draw('pistol')"); await run(7);
  const aim = "(()=>{const q=SS.seller;if(!q)return 0;camYaw=Math.atan2(q.x-camera.position.x,q.z-camera.position.z);ROB.W.aimKey=true;return 1})()";
  res.sees = await ev('A', "JSON.stringify([...MP.av.values()].map(A=>[A.nm,A.rb&&A.rb.g,A.walker&&!!A.walker.gun]))");
  await run(10, { B: aim }); res.robB = await ev('B', "JSON.stringify(ROBX.cur&&[ROBX.cur.ph,ROBX.cur.bag,ROBX.cur.max])"); res.sellerA = await ev('A', "JSON.stringify([SS.seller&&SS.seller.hup,ROBX.closed(SS)>0])"); log('rob', res);
  
  const mA = await ev('A', 'money'), mB = await ev('B', 'money'); await ev('B', "ROB.W.aimKey=false;player.x=TT.x-TT.d[0]*1.4;player.z=TT.z-TT.d[1]*1.4;0"); await run(.4); await ev('B', "dispatchEvent(new KeyboardEvent('keydown',{code:'KeyE',bubbles:true}));0"); await run(2);
  res.share = { A: await ev('A', 'money') - mA, B: await ev('B', 'money') - mB };
  await ev('B', "ROBP.crime('alarm',player.x,player.z);0"); await run(3); res.level = { A: await ev('A', 'ROBP.level'), B: await ev('B', 'ROBP.level') }; log('share', res.share, 'level', res.level);
  // the host goes off; the guest waits in the street for the police
  await ev('A', "player.x+=160;ROB.draw(null);0"); await ev('B', "(()=>{const o=SS.o;player.x=o.outside[0];player.z=o.outside[1];player.y=0;ROB.draw(null);return 0})()");
  for (let i = 0; i < 9; i++) { await run(6); const s = await ev('A', "JSON.stringify([ROBP.level,ROBP.units.map(u=>[u.st,Math.round(u.d||0)]),ROBP.men.map(q=>[q.mode,Math.round(Math.min(...[...MP.av.values()].map(A=>Math.hypot(A.walker.x-q.x,A.walker.z-q.z))))])])"), b = await ev('B', "JSON.stringify([ROBP.level,ROBP.busy&&ROBP.busy.k,[...MP.cars.values()].filter(c=>c.cop).length,[...MP.peds.values()].filter(q=>q.gun).length])"); log(s, b); if (/bust/.test(b)) { res.bust = true; break; } }
  
  log(JSON.stringify(res), 'errors', JSON.stringify(errors)); await br.close();
})().catch(e => { console.error('FAIL', e.message); process.exit(1); });

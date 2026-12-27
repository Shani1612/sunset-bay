// What a phone's page doesn't let go: goes round the shops CYCLES times (3) and lists what the renderer still holds that is in no scene.
//   node tools/test/leak_phone.js tools/test   (server on 8765; AT='x,z x,z ...': walks between these places instead)
const { chromium, devices } = require('playwright'), { open } = require('./cg1.js');
(async()=>{const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium',args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--no-sandbox','--js-flags=--expose-gc']});
 let pg;const {page}=await open({newPage:async()=>{pg=await(await b.newContext({...devices['iPhone 13 landscape'],deviceScaleFactor:1})).newPage();return pg;}});
 await page.route(/\/city\/(index\.html)?\?/,async r=>{const q=await r.fetch();r.fulfill({response:q,body:(await q.text()).replace('window.__city={','window.__city={dev:s=>eval(s),')});});
 await page.goto('http://127.0.0.1:8765/city/?city=tlv',{waitUntil:'load'});
 await page.waitForFunction(()=>document.getElementById('start').classList.contains('ready'),null,{timeout:120000});
 await page.evaluate(()=>{const H=window.__held={G:new Map(),T:new Map()};
  for(const [C,M] of [[THREE.BufferGeometry,H.G],[THREE.Texture,H.T]]){const P=C.prototype,a=P.addEventListener,d=P.dispose;P.addEventListener=function(n,f){if(n==='dispose')M.set(this,Math.round(__city.dev('clock')));return a.call(this,n,f);};P.dispose=function(){M.delete(this);return d.call(this);};}
  __city.dev('{const f=mobShrink;mobShrink=function(t,c,r){if(t)t._by=(t.image&&(t.image.currentSrc||t.image.src)||"").slice(-34)+" "+(t.image?t.image.width:0)+" "+new Error().stack.split("\\n").slice(2,5).map(s=>s.trim().replace(/^at /,"").replace(/\\(?http.*?(:\\d+):\\d+\\)?/,"$1")).join("<");return f(t,c,r);};}');
  __city.start();document.getElementById('help').hidden=true;__city.tick(5,1/30);});
 const shops=await page.evaluate(()=>__city.dev('TLVST').shops.map(s=>[s.o.n,...s.o.inside]));const W=(process.env.AT||'').split(' ').filter(Boolean).map(q=>[0,...q.split(',').map(Number)]);const pick=W.length?W:shops.filter((s,i)=>i%Math.ceil(shops.length/9)===0);console.log(pick.length,'places');
 for(let c=0;c<(+process.env.CYCLES||3);c++){for(const s of pick)await page.evaluate(async([w,x,z])=>{const g=__city,P=g.player,x0=P.x,z0=P.z,n=w?0:Math.min(60,Math.ceil(Math.hypot(x-x0,z-z0)/6));for(let k=1;k<=n;k++){P.x=x0+(x-x0)*k/n;P.z=z0+(z-z0)*k/n;g.tick(3,1/30);await new Promise(r=>setTimeout(r,30));}P.x=x;P.z=z;for(let k=0;k<9;k++){g.tick(4,1/20);await new Promise(r=>setTimeout(r,350));}},s);
  const r=await page.evaluate(()=>{window.gc&&gc();const g=__city,sg=new Set(),st=new Set();g.scene.traverse(m=>{if(m.geometry)sg.add(m.geometry);for(const M of [].concat(m.material||[])){for(const k in M)if(M[k]&&M[k].isTexture)st.add(M[k]);if(M.uniforms)for(const k in M.uniforms){const v=M.uniforms[k].value;if(v&&v.isTexture)st.add(v);}}});
   const by=(M,S,f)=>{const o={};let n=0;for(const x of M.keys())if(!S.has(x)){n++;const k=f(x);o[k]=(o[k]||0)+1;}return [M.size,n,Object.entries(o).sort((a,b)=>b[1]-a[1]).slice(0,16)];};
   const seen={};for(const x of sg){const k=Object.keys(x.attributes)+'';seen[k]=(seen[k]||0)+1;}
   return {info:g.renderer.info.memory,scene:Object.entries(seen).sort((a,b)=>b[1]-a[1]).slice(0,8),geo:by(__held.G,sg,x=>(x.name||x.type)+' '+Object.keys(x.attributes)+' n'+(x.attributes.position?x.attributes.position.count:0)),tex:by(__held.T,st,x=>(x.name||'')+' '+(x.image?(x.image.currentSrc||x.image.src||x.image.nodeName||'data').slice(-40)+' '+x.image.width+'x'+x.image.height:'')+' '+(x.u||'')+' '+(x._by||''))};});
  const h=await(await page.context().newCDPSession(page)).send('Runtime.getHeapUsage');console.log('CYCLE',c,'JS',h.usedSize>>20,'backing',h.backingStorageSize>>20,JSON.stringify(r,null,1).replace(/\n\s+(?=[\d"\]])/g,' '));}
 await b.close();})();

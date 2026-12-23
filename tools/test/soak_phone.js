// The phone's memory: every texture, buffer and render target the page holds on the GPU (counted at the WebGL calls),
// the JS heap and the canvases/images kept, along a run through Tel Aviv's streets and in and out of the shops.
//   node tools/test/mem_phone.js tools/test [quick]
const { chromium, devices } = require('playwright'), { open } = require('./cg1.js');
const HOOK=()=>{const S=window.__mem={tex:0,buf:0,rb:0,T:new Map(),peak:0,big:[]};
 const P=WebGL2RenderingContext.prototype,W=n=>{const f=P[n];return f;};
 const BPP=(i,f,t)=>({35907:4,32856:4,6408:t===5126?16:t===36193?8:4,6407:t===5126?12:t===36193?6:4,34842:8,34836:16,33189:2,33190:4,35056:4,36012:4,33326:2,33325:2,33323:2,33321:1,35905:4,32849:4,35898:4}[i]||4);
 const bound={},unitOf=new Map();let unit=0;const at=P.activeTexture;P.activeTexture=function(u){unit=u;return at.call(this,u);};
 const bt=P.bindTexture;P.bindTexture=function(t,x){bound[unit+'|'+(t===34067?'c':'2')]=x;return bt.call(this,t,x);};
 const cur=t=>bound[unit+'|'+(t===3553?'2':'c')];
 const set=(o,k,b,info)=>{if(!o)return;let r=S.T.get(o);if(!r)S.T.set(o,r={b:0,l:{},info:''});if(r.l[k])r.b-=r.l[k],S.tex-=r.l[k];r.l[k]=b;r.b+=b;S.tex+=b;if(info)r.info=info;S.peak=Math.max(S.peak,S.tex+S.buf+S.rb);};
 const ti=P.texImage2D;P.texImage2D=function(...a){const r=ti.apply(this,a);let w,h,src=null;if(a.length>=9){w=a[3];h=a[4];}else{const s=a[5];w=s&&(s.width||s.videoWidth)||0;h=s&&(s.height||0)||0;src=s;}
  set(cur(a[0]),a[0]+'_'+a[1],w*h*BPP(a[2],a[a.length-3],a[a.length-2]),w+'x'+h+' '+(src?(src.currentSrc||src.src||src.constructor.name).slice(-50):'data'));return r;};
 const cti=P.compressedTexImage2D;P.compressedTexImage2D=function(...a){const r=cti.apply(this,a);set(cur(a[0]),a[0]+'_'+a[1],a[6].byteLength,'compressed');return r;};
 const ts=P.texStorage2D;P.texStorage2D=function(...a){const r=ts.apply(this,a);set(cur(a[0]),'s',a[3]*a[4]*BPP(a[2])*(a[0]===34067?6:1)*(a[1]>1?1.33:1),a[3]+'x'+a[4]+' st');return r;};
 const gm=P.generateMipmap;P.generateMipmap=function(t){const o=cur(t),r=o&&S.T.get(o);if(r&&!r.l.m){set(o,'m',r.b/3);}return gm.call(this,t);};
 const dt=P.deleteTexture;P.deleteTexture=function(o){const r=S.T.get(o);if(r){S.tex-=r.b;S.T.delete(o);}return dt.call(this,o);};
 const B=new Map();let bb={};const bi=P.bindBuffer;P.bindBuffer=function(t,o){bb[t]=o;return bi.call(this,t,o);};
 const bd=P.bufferData;P.bufferData=function(...a){const o=bb[a[0]],n=typeof a[1]==='number'?a[1]:a[1]?a[1].byteLength:0;if(o){S.buf+=n-(B.get(o)||0);B.set(o,n);}S.peak=Math.max(S.peak,S.tex+S.buf+S.rb);return bd.apply(this,a);};
 const db=P.deleteBuffer;P.deleteBuffer=function(o){S.buf-=B.get(o)||0;B.delete(o);return db.call(this,o);};
 let rb=null;const R=new Map(),br=P.bindRenderbuffer;P.bindRenderbuffer=function(t,o){rb=o;return br.call(this,t,o);};
 for(const n of ['renderbufferStorage','renderbufferStorageMultisample']){const f=P[n];P[n]=function(...a){const m=n.length>20,b=(m?a[3]*a[4]*a[1]:a[2]*a[3])*4;S.rb+=b-(R.get(rb)||0);R.set(rb,b);return f.apply(this,a);};}
 const dr=P.deleteRenderbuffer;P.deleteRenderbuffer=function(o){S.rb-=R.get(o)||0;R.delete(o);return dr.call(this,o);};
 S.top=n=>[...S.T.values()].sort((a,b)=>b.b-a.b).slice(0,n).map(r=>(r.b/1048576).toFixed(1)+' '+r.info);
 S.by=()=>{const o={};for(const r of S.T.values()){const m=(r.info.match(/ (.*)$/)||[])[1]||'?',k=/\/st\//.test(m)?'st':/\/([a-z0-9_]+)\/[^/]*$/i.test(m)?RegExp.$1:m.replace(/[\da-f-]{8,}/g,'').slice(0,24);o[k]=(o[k]||0)+r.b/1048576;}return Object.entries(o).sort((a,b)=>b[1]-a[1]).slice(0,12).map(([k,v])=>k+' '+v.toFixed(0));};};
(async()=>{const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium',args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--no-sandbox','--enable-precise-memory-info','--js-flags=--expose-gc']});
 let pg;const {page,errors}=await open({newPage:async()=>{pg=await(await b.newContext({...devices['iPhone 13 landscape'],deviceScaleFactor:1})).newPage();await pg.addInitScript(HOOK);return pg;}});
 const cdp=await page.context().newCDPSession(page);
 const M=async l=>{await page.evaluate(()=>window.gc&&gc());const h=await cdp.send('Runtime.getHeapUsage');const r=await page.evaluate(()=>{const S=__mem,i=__city.renderer.info;return {tex:S.tex,buf:S.buf,rb:S.rb,peak:S.peak,n:i.memory,ab:performance.memory.usedJSHeapSize,st:(__city.dev('TLVST').shops||[]).filter(s=>s.root).map(s=>s.o.n)};});
  const f=v=>Math.round(v/1048576);console.log(l.padEnd(16),'GPU',f(r.tex+r.buf+r.rb),'(tex',f(r.tex),'buf',f(r.buf),'rb',f(r.rb),') peak',f(r.peak),'| JS',f(h.usedSize),'backing',f(h.backingStorageSize||0),'| textures',r.n.textures,'geos',r.n.geometries,'shops',r.st.join());return r;};
 await page.route(/\/city\/(index\.html)?\?/,async r=>{const q=await r.fetch();r.fulfill({response:q,body:(await q.text()).replace('window.__city={','window.__city={dev:s=>eval(s),')});});   // (the page's internals, for the test only)
 await page.goto('http://127.0.0.1:8765/city/?city=tlv',{waitUntil:'load'});
 await page.waitForFunction(()=>document.getElementById('start').classList.contains('ready'),null,{timeout:120000});
 await page.evaluate(()=>{__city.start();document.getElementById('help').hidden=true;__city.tick(5,1/30);});await M('start');
 console.log(await page.evaluate(()=>[__mem.by(),__mem.top(14)]));
 console.log((await page.evaluate(()=>{const g=__city,o={};g.scene.traverse(m=>{for(const M of [].concat(m.material||[]))for(const k in M){const t=M[k];if(t&&t.isTexture&&!o[t.uuid]&&g.renderer.properties)o[t.uuid]=0;if(t&&t.isTexture&&t.image)o[t.uuid]=[(t.image.width||0)*(t.image.height||0),t.image.width+'x'+t.image.height,k,M.name,m.name||(m.parent||{}).name].join(' ');}});return Object.values(o).filter(Boolean).sort((a,b)=>parseInt(b)-parseInt(a)).slice(0,60);})).join('\n'));
 for(let r=0;r<14;r++){const o=await page.evaluate(async r=>{const g=__city,P=g.player,K=['KeyW','KeyA','KeyD','KeyS','ShiftLeft','Space','KeyF','KeyE','KeyQ','KeyR','KeyC','KeyM'],k=(t,c)=>dispatchEvent(new KeyboardEvent(t,{code:c,key:c.replace('Key','').toLowerCase(),bubbles:true}));
   const S=g.dev('TLVST').shops,s=S[r%S.length];if(r%2===0){P.x=s.x;P.z=s.z-12;if(P.car)P.car=null;}
   let bad=0,mx=0,n=0;for(let i=0;i<260;i++){for(const c of K){const p=c==='KeyW'?0.85:c==='ShiftLeft'?0.8:c==='KeyF'||c==='KeyM'?0.02:0.12;if(Math.random()<0.25)k(Math.random()<p?'keydown':'keyup',c);}
    if(Math.random()<0.1)document.dispatchEvent(new MouseEvent('mousedown',{button:0,bubbles:true}));if(Math.random()<0.1)document.dispatchEvent(new MouseEvent('mouseup',{button:0,bubbles:true}));
    const t=performance.now();g.tick(3,1/30);n++;mx=Math.max(mx,performance.now()-t);if(!isFinite(P.x+P.y+P.z))bad++;if(i%8===0)await new Promise(q=>setTimeout(q,5));}
   for(const c of K)k('keyup',c);return [r,Math.round(P.x),Math.round(P.z),!!P.car,'bad',bad,'max ms',Math.round(mx)];},r);await M(o.join(' '));if(errors.length)console.log(errors.filter(e=>!/GPU stall|404/.test(e)).slice(-3));}
 console.log('errors',errors.filter(e=>!/GPU stall|404/.test(e)).slice(0,5));await b.close();})().catch(e=>{console.log('FAIL',e.message.slice(0,400));process.exit(1)});

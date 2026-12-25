// What a phone holds while the game loads and just after Play: a line a second with the page's own process, the JS heap, the
// arrays beside it and the GPU (counted at the WebGL calls). The peak is what kills the page on a phone, not where it ends.
//   URL=http://127.0.0.1:8765/city/ SEC=55 node tools/test/mem_load.js tools/test
const { chromium, devices } = require('playwright'), { open } = require('./cg1.js'), { execSync } = require('child_process');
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
(async()=>{const srv=await chromium.launchServer({executablePath:'/opt/pw-browsers/chromium',args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--no-sandbox',...(process.env.HEAP?['--js-flags=--max-old-space-size='+process.env.HEAP]:[])]}),root=srv.process().pid,b=await chromium.connect(srv.wsEndpoint());
 const rss=()=>{const T=execSync('ps -eo pid,ppid,rss,args').toString().split('\n').slice(1).map(l=>l.trim().split(/\s+/)),K=new Set([String(root)]);for(let k=0;k<4;k++)for(const t of T)if(K.has(t[1]))K.add(t[0]);let r=0,g=0;
  for(const t of T)if(K.has(t[0])){const a=t.join(' ');if(/type=renderer/.test(a))r=Math.max(r,+t[2]);if(/type=gpu/.test(a))g=Math.max(g,+t[2]);}return [r/1024|0,g/1024|0];};
 const D=devices[process.env.DEV||'iPhone 13'];const {page,errors}=await open({newPage:async()=>{const p=await(await b.newContext({...D})).newPage();await p.addInitScript(HOOK);return p;}});
 const cdp=await page.context().newCDPSession(page);let on=true,pk=[0,0,0,0],note='';const t0=Date.now(),f=v=>Math.round(v/1048576);
 const loop=(async()=>{while(on){try{const h=await cdp.send('Runtime.getHeapUsage'),S=await page.evaluate(()=>window.__mem?[__mem.tex+__mem.buf+__mem.rb,__mem.peak]:[0,0]),r=rss(),v=[f(h.usedSize),f(h.backingStorageSize||0),f(S[0]),r[0]];pk=pk.map((p,i)=>Math.max(p,v[i]));
   console.log(((Date.now()-t0)/1000).toFixed(0).padStart(3)+'s','JS',v[0],'arrays',v[1],'GPU',v[2],'(peak',f(S[1])+')','process',r[0],note);note='';}catch(e){}await new Promise(r=>setTimeout(r,900));}})();
 page.on('crash',()=>console.log('CRASH'));
 await page.goto((process.env.URL||'http://127.0.0.1:8765/city/')+(process.env.Q||''),{waitUntil:'load'}).catch(e=>console.log(e.message));
 await page.waitForFunction(()=>document.getElementById('start').classList.contains('ready'),null,{timeout:60000}).catch(()=>{});note='<- ready';
 await new Promise(r=>setTimeout(r,2500));if(!process.env.MENU){await page.evaluate(()=>{__city.start();});note='<- play';}
 while(Date.now()-t0<(+process.env.SEC||55)*1000)await new Promise(r=>setTimeout(r,500));
 console.log('peak: JS',pk[0],'arrays',pk[1],'GPU',pk[2],'process',pk[3]);console.log(await page.evaluate(()=>[__mem.by().slice(0,14),__mem.top(12)]));on=false;await loop;console.log('errors',errors.slice(0,4));await srv.close();process.exit(0);})();

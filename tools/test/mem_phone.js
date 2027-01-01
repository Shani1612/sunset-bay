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
 const t3=P.texImage3D;P.texImage3D=function(...a){const r=t3.apply(this,a);set(cur(a[0]),a[0]+'_'+a[1],a[3]*a[4]*a[5]*BPP(a[2],a[7],a[8]),a[3]+'x'+a[4]+'x'+a[5]+' layers');return r;};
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
 await page.goto('http://127.0.0.1:8765/city/?city=tlv'+(process.env.Q||''),{waitUntil:'load'});
 await page.waitForFunction(()=>document.getElementById('start').classList.contains('ready'),null,{timeout:120000});
 await page.evaluate(()=>{__city.start();document.getElementById('help').hidden=true;__city.tick(5,1/30);});await M('start');
 console.log(await page.evaluate(()=>[__mem.by(),__mem.top(14)]));
 console.log((await page.evaluate(()=>{const g=__city,o={};g.scene.traverse(m=>{for(const M of [].concat(m.material||[]))for(const k in M){const t=M[k];if(t&&t.isTexture&&!o[t.uuid]&&g.renderer.properties)o[t.uuid]=0;if(t&&t.isTexture&&t.image)o[t.uuid]=[(t.image.width||0)*(t.image.height||0),t.image.width+'x'+t.image.height,k,M.name,m.name||(m.parent||{}).name].join(' ');}});return Object.values(o).filter(Boolean).sort((a,b)=>parseInt(b)-parseInt(a)).slice(0,60);})).join('\n'));
 // a run: 9 legs of 160 m along the main streets, 7 m a second as a runner sees them load
 const go=(l,x,z)=>page.evaluate(async([x,z])=>{const g=__city,P=g.player,x0=P.x,z0=P.z,L=Math.hypot(x-x0,z-z0),n=Math.min(60,Math.ceil(L/6));for(let k=1;k<=n;k++){P.x=x0+(x-x0)*k/n;P.z=z0+(z-z0)*k/n;P.a=Math.atan2(x-x0,z-z0);g.tick(3,1/30);await new Promise(r=>setTimeout(r,30));}},[x,z]).then(()=>M(l));
 // (AT='x,z x,z': only these places, a few seconds at each)
 if(process.env.AT){for(const q of process.env.AT.split(' ')){const [x,z]=q.split(',').map(Number);await go('near '+q,x,z);for(let k=0;k<12;k++)await page.evaluate(async()=>{__city.tick(4,1/20);await new Promise(r=>setTimeout(r,300));});await M('at '+q);
  // (SNAP=file: the heap written out at the last place, for tools/test/heap_who.py)
  if(process.env.SNAP&&q===process.env.AT.split(' ').pop()){const w=require('fs').createWriteStream(process.env.SNAP);cdp.on('HeapProfiler.addHeapSnapshotChunk',e=>w.write(e.chunk));await cdp.send('HeapProfiler.takeHeapSnapshot',{reportProgress:false});await new Promise(r=>w.end(r));}
  // (OWN=1: whose buffers they are, by the top object and the material: MB on the GPU, MB still kept in memory, meshes)
  if(process.env.OWN)console.log(await page.evaluate(()=>{const o={},seen=new Set(),g=__city;g.scene.traverse(m=>{const G=m.geometry;if(!G||seen.has(G))return;seen.add(G);let t=m;while(t.parent&&t.parent!==g.scene)t=t.parent;const k=(t.name||t.type)+(t===m?'':'/'+(m.name||'').replace(/[\d_.]+$/,''))+' '+([].concat(m.material)[0]||{}).name,r=o[k]||(o[k]=[0,0,0]);
    const b=new Set();for(const n in G.attributes){const a=G.attributes[n];b.add(a.isInterleavedBufferAttribute?a.data:a);}if(G.index)b.add(G.index);for(const a of b){const sz=a.count*(a.stride||a.itemSize)*(a.array?a.array.BYTES_PER_ELEMENT:4);r[0]+=sz;if(a.array)r[1]+=sz;}r[2]++;});
    return Object.entries(o).sort((a,b)=>b[1][0]-a[1][0]).slice(0,45).map(([k,r])=>k+': '+(r[0]/1048576).toFixed(1)+' '+(r[1]/1048576).toFixed(1)+' '+r[2]).join('\n');}));
  // (TEXW=1: whose textures they are: by the top object and the material, MB on the GPU; and those no object in the scene wears)
  if(process.env.TEXW)console.log(await page.evaluate(()=>{const g=__city,o={},R=new Map(),pr=g.renderer.properties;const put=(t,k)=>{if(!t||!t.isTexture)return;const h=pr.get(t).__webglTexture;if(h&&!R.has(h))R.set(h,k+' '+(t.image&&t.image.width||0));};
    g.scene.traverse(m=>{let t=m;while(t.parent&&t.parent.parent)t=t.parent;for(const M of [].concat(m.material||[],m.customDepthMaterial||[]))for(const k in M){put(M[k],(t.name||m.name||t.type).replace(/[\d_.]+$/,'')+(m.isSkinnedMesh?' SKIN':'')+' / '+M.name+' '+k);if(k==='uniforms')for(const u in M[k])put(M[k][u].value,'uniform '+u);}});
    for(const [h,r] of __mem.T){const k=R.get(h)||'NOBODY '+r.info,q=o[k]||(o[k]=[0,0]);q[0]+=r.b;q[1]++;}
    const L=Object.entries(o).sort((a,b)=>b[1][0]-a[1][0]);let nb=0;for(const [k,q] of L)if(/^NOBODY/.test(k))nb+=q[0];return 'nobody '+(nb/1048576).toFixed(0)+' MB\n'+L.slice(0,45).map(([k,q])=>(q[0]/1048576).toFixed(1)+' x'+q[1]+' '+k).join('\n');}));
  // (those with no name, by how they are made: attributes, material)
  if(process.env.OWN)console.log(await page.evaluate(()=>{const o={},seen=new Set();__city.scene.traverse(m=>{const G=m.geometry;if(!G||m.name||seen.has(G)||([].concat(m.material)[0]||{}).name)return;seen.add(G);const M=[].concat(m.material)[0]||{};let r0=0,r1=0;const A=[];
    for(const n in G.attributes){const a=G.attributes[n],z=a.count*a.itemSize*(a.array?a.array.BYTES_PER_ELEMENT:4);r0+=z;if(a.array)r1+=z;A.push(n+(a.usage===35048?'*':''));}if(G.index){r0+=G.index.count*4;if(G.index.array)r1+=G.index.array.byteLength;}
    const k=A.join(',')+' | '+M.type+' '+(M.color?M.color.getHexString():'')+' '+(M.map?(M.map.image&&(M.map.image.currentSrc||M.map.image.src)||'canvas').slice(-28)+(M.map.image?M.map.image.width:''):'')+' ro'+m.renderOrder+' y'+m.position.y.toFixed(1)+(m.isInstancedMesh?' INST':'')+' in '+(m.parent&&(m.parent.name||m.parent.type)),r=o[k]||(o[k]=[0,0,0]);r[0]+=r0;r[1]+=r1;r[2]++;});
    return Object.entries(o).sort((a,b)=>b[1][0]-a[1][0]).slice(0,22).map(([k,r])=>(r[0]/1048576).toFixed(1)+' '+(r[1]/1048576).toFixed(1)+' '+r[2]+' '+k).join('\n');}));
  if(process.env.MAP){await page.evaluate(async()=>{document.getElementById('mapwrap').click();for(let k=0;k<60;k++)await new Promise(r=>setTimeout(r,250));document.getElementById('bmOut').click();for(let k=0;k<5;k++)document.getElementById('bmOut').click();for(let k=0;k<30;k++)await new Promise(r=>setTimeout(r,250));});await M('map open '+q);      // (MAP=1: with the big map, all the city in it)
    await page.evaluate(async()=>{document.getElementById('bmX').click();for(let k=0;k<40;k++)await new Promise(r=>setTimeout(r,250));});await M('map closed '+q);}}console.log(await page.evaluate(()=>[__mem.by(),__mem.top(8)]));await b.close();return;}
 const shops=await page.evaluate(()=>__city.dev('TLVST').shops.map(s=>[s.o.n,...s.o.outside||s.o.inside,...s.o.inside]));
 for(const s of shops){await go('to '+s[0],s[1],s[2]);await go(' in '+s[0],s[3],s[4]);if(process.argv[3]==='quick'&&s[0]>=103)break;}
 await go('back',0,0);
 console.log(await page.evaluate(()=>[__mem.by(),__mem.top(14)]));
 console.log('errors',errors.filter(e=>!/GPU stall|404/.test(e)).slice(0,5));await b.close();})().catch(e=>{console.log('FAIL',(e.stack||e.message).slice(0,900));process.exit(1)});

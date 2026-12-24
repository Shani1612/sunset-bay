// every shop of the city, one after another (run it as it is, on live.js, again and again: it goes on from where it
// stopped, about 45 s at a time, until `next` is null; window.SHP=null starts over): its model comes, the player walks
// in at the door and out again, can't walk through its walls, floor and ceiling are there, no wall of its building stands in the
// opening or the room, a seller stands at the till, its name is on the sign and the till. Prints what is wrong, shop by shop, and a sum
(async()=>{const P=g.player,D=g.dev,V=D('TLVST'),W=window.SHP||(window.SHP={i:0,out:[],sum:{shops:0,ok:0},ms:[]}),out=W.out,sum=W.sum,t0=performance.now(),rc=D('new THREE.Raycaster()'),v3=()=>D('new THREE.Vector3()'),L0=W.L||(W.L=(()=>{const a=V.shops.slice(0,W.i),r=V.shops.slice(W.i);let c=a[a.length-1]||r[0];while(r.length){let b=0;r.forEach((s,k)=>{if(Math.hypot(s.x-c.x,s.z-c.z)<Math.hypot(r[b].x-c.x,r[b].z-c.z))b=k;});c=r.splice(b,1)[0];a.push(c);}return a;})());      // (the nearest next: every new part of the city takes time to come)
 const mem0=g.renderer.info.memory.geometries+'g '+g.renderer.info.memory.textures+'t';
 for(;W.i<L0.length&&performance.now()-t0<45000;W.i++){const S=L0[W.i],o=S.o,t1=performance.now(),id=o.id||o.n,bad=[],L=(u,v)=>D('stLocal')(o,u,v),UV=p=>D('stUV')(o,p.x,p.z),f=o.f;sum.shops++;
  const at=L(0,-3);P.x=at[0];P.z=at[1];P.y=o.y;P.spd=0;g.freeCam([at[0],2,at[1]],[o.o[0],1.5,o.o[1]],-55,true);
  for(let k=0;performance.now()-t1<40000&&!(S.root&&S.R&&S.R.lmOk&&S.door&&S.seller&&S.till&&S.till.g);k++){g.tick(1,1/30);if(k>4)await new Promise(r=>setTimeout(r,40));}
  W.ms.push(Math.round(performance.now()-t1));
  if(!S.root){out.push([id,o.n,'no model']);continue;}const K=S.door;if(!K)bad.push('no door');if(!S.seller)bad.push('no seller');else{const T=S.till,d=Math.hypot(S.seller.x-T.x,S.seller.z-T.z);if(d>2.6)bad.push('seller '+d.toFixed(1)+' m from the till');}
  if(!(S.till&&S.till.g&&S.till.cleared>0||S.till&&S.till.cleared===0))bad.push('no till');if(!S.R.lmOk)bad.push('no lightmap');
  if(o.id){if(!S.sign||S.sign.geometry.attributes.position.count<100)bad.push('no sign');const G=D('STFAR').GL[o.font];for(const c of o.name_he)if(c!==' '&&!G[c])bad.push('no letter '+c);}
  const pp=S.pp;S.pp=[];const go=(x,z,a,n)=>{const p={x,z,y:o.y};for(let k=0;k<n;k++){P.x=p.x;P.z=p.z;P.a=Math.atan2(a[0],a[1]);P.spd=2.2;D('stDoors')(1/30);p.x+=a[0]*2.2/30;p.z+=a[1]*2.2/30;const q={x:p.x,y:p.y,z:p.z};D('tlvCollide')(q,0.3);p.x=q.x;p.z=q.z;}return p;};
  if(K&&K.L){const a=go(K.mx-K.fx*2.4,K.mz-K.fz*2.4,[K.fx,K.fz],70),q=UV(a);if(q[1]<0.9)bad.push('could not walk in: '+q.map(v=>v.toFixed(2)));const b=go(o.inside[0],o.inside[1],[-K.fx,-K.fz],70),w=UV(b);if(w[1]>-0.9)bad.push('could not walk out: '+w.map(v=>v.toFixed(2)));}
  for(const [n,a] of [['back',[f[0],f[1]]],['right',[-f[1],f[0]]],['left',[f[1],-f[0]]]]){const p=go(o.inside[0],o.inside[1],a,150),q=UV(p);if(Math.abs(q[0])>o.W/2+0.05||q[1]>o.D+0.05)bad.push('through the '+n+' wall '+q.map(v=>v.toFixed(2)));}
  S.pp=pp;const gy=D('tlvGroundY')(o.inside[0],o.inside[1],0.2),gs=D('tlvGroundY')(...L(0,-1.6),0.2);if(Math.abs(gy-o.y)>0.06)bad.push('floor at '+gy);if(o.id&&Math.abs(gs-o.y)>0.2)bad.push('outside ground at '+(+gs).toFixed(2));
  // (rays: from the street into the room, against the buildings; up and down from the middle, against the shop)
  const B=g.tlv.tiles.filter(t=>t.near&&Math.abs(t.x0+t.s/2-S.x)<t.s&&Math.abs(t.z0+t.s/2-S.z)<t.s).map(t=>t.near),ray=(p,y,d,M,far)=>{const a=v3(),b=v3();a.set(p[0],y,p[1]);b.set(...d);rc.set(a,b.normalize());rc.far=far;return rc.intersectObjects(M,true);};let blk=0;
  if(o.id)for(const u of [-0.42,-0.2,0,0.2,0.42])for(const y of [0.5,1.5,2.5])if(ray(L(u*o.W,-0.7),o.y+y,[f[0],0,f[1]],B,o.D+0.5).length)blk++;if(blk)bad.push('a building in the opening ('+blk+' of 15 rays)');
  const lay=[];S.root.traverse(q=>{lay.push([q,q.layers.mask]);q.layers.mask=1;});      // (a model that still waits for its shaders has its layers off: the rays would miss it)
  const mid=L(0,o.D/2);if(!ray(mid,o.y+1.5,[0,1,0],[S.root],4).length)bad.push('no ceiling');if(!ray(mid,o.y+2.4,[0,-1,0],[S.root],4).length)bad.push('no floor');for(const [q,m] of lay)q.layers.mask=m;
  if(bad.length)out.push([id,o.n,o.name_he,...bad]);else sum.ok++;}
 return JSON.stringify({next:W.i<L0.length?W.i:null,sum,ms:W.ms.slice(-20),mem:[mem0,g.renderer.info.memory.geometries+'g '+g.renderer.info.memory.textures+'t'],out});})()

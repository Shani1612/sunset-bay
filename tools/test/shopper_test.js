// shoppers (v58): by a supermarket and a café for a while: people go in, take things, pay at the till and come out
// with a bag; none stuck, none in a fixture, no NaN
(()=>{const g=window.__city,h=g.hw,pl=g.player,out={};
  const run=(U,secs)=>{pl.x=U.cx+U.nx*4;pl.z=U.cz+U.nz*4;g.updateShops(0,true);g.tick(3,1/30);
    const seen=new Map(),r={U:U.name,started:0,picked:0,paid:0,out:0,bag:0,maxIn:0,nan:0,inFix:0,stuck:0,phases:{}};
    for(let f=0;f<secs*10;f++){g.tick(3,1/30);
      for(const q of (U.cust||[])){if(!seen.has(q))seen.set(q,{t:0,last:null,ph:null,n:0});const s=seen.get(q),S=q.shop;if(!S)continue;
        if(isNaN(q.x)||isNaN(q.z))r.nan++;r.phases[S.ph]=(r.phases[S.ph]||0)+1;
        if(S.ph!==s.ph){s.ph=S.ph;s.t=0;}else s.t+=0.1;if(s.t>40)r.stuck++;
        s.n=Math.max(s.n,S.n);if(S.paid&&!S.skip)s.paid=1;
        if(S.ph==='go'||S.ph==='pick'||S.ph==='pay'){const [rx,rd]=h.shopRD(U,q.x,q.z);if(rd>0.2&&U.rects.some(f=>rx>f[0]+0.05&&rx<f[1]-0.05&&rd>f[2]+0.05&&rd<f[3]-0.05))r.inFix++;}}
      r.maxIn=Math.max(r.maxIn,(U.cust||[]).length);
      for(const [q,s] of seen)if(!s.done&&!q.shop){s.done=1;r.out++;if(q.carry&&/bag|paper/.test(q.carry.userData.kind))r.bag++;}}
    r.started=seen.size;for(const s of seen.values()){if(s.n>0)r.picked++;if(s.paid)r.paid++;}r.stuck=Math.min(r.stuck,99);return r;};
  g.tick(3,1/30);
  const S=g.SHOP_UNITS.filter(u=>u.super&&!u.plaza).sort((a,b)=>Math.hypot(a.cx-pl.x,a.cz-pl.z)-Math.hypot(b.cx-pl.x,b.cz-pl.z));
  out.sup=run(S[0],90);
  const C=g.SHOP_UNITS.filter(u=>u.kind.a==='cafe'&&!u.plaza).sort((a,b)=>Math.hypot(a.cx-pl.x,a.cz-pl.z)-Math.hypot(b.cx-pl.x,b.cz-pl.z));
  if(C[0])out.cafe=run(C[0],60);
  out.meshes=h.SHOPPER.all.size;
  return out;})()

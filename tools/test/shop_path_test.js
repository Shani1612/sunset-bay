// every built shop (around a few places in the city): a way from its door to the front of its till, clear of the
// fixtures by a person's width; and the tables kept off the way (food places)
(()=>{const g=window.__city,h=g.hw,pl=g.player,S=g.SHOP_UNITS.filter(u=>!u.plaza),out={shops:0,ok:0,bad:[],kinds:{}};g.tick(3,1/30);
  for(let k=0;k<12;k++){const U0=S[(k*131+7)%S.length];pl.x=U0.cx;pl.z=U0.cz;g.updateShops(0,true);g.tick(2,1/30);
    for(const U of g.SHOP_ACTIVE){if(!U.lay||U.tested)continue;U.tested=1;const it=U.lay.items.find(i=>i.counter);if(!it)continue;out.shops++;
      const dc=(U.d0+U.d1)/2-U.x0,[fx,fz]=h.counterFront(U,it),P=h.shopPath(U,dc,-0.5,fx,fz);
      out.kinds[U.kind.a]=(out.kinds[U.kind.a]||0)+1;
      const end=P&&P[P.length-1],okEnd=end&&Math.hypot(end[0]-fx,end[1]-fz)<0.6;
      if(P&&okEnd)out.ok++;else out.bad.push([U.name,+U.W.toFixed(1),P?'far '+Math.hypot(end[0]-fx,end[1]-fz).toFixed(2):'none']);}}
  return out;})()

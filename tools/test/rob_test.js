(()=>{const g=window.__city,H=g.hw,pl=g.player,R=H.ROB,out={};g.tick(5,1/30);
// 1) a shop: the nearest furnished one, the player at its counter
let U0=null,bd=1e9;for(const u of g.SHOP_UNITS){const d=Math.hypot(u.cx-pl.x,u.cz-pl.z);if(d<bd){bd=d;U0=u;}}
pl.x=U0.cx;pl.z=U0.cz;g.updateShops(0,true);g.tick(10,1/30);g.updateShops(0,true);g.tick(30,1/30);
let U=g.SHOP_ACTIVE.find(u=>u===U0&&u.keeper&&u.keeper.mode==='keeper')||g.SHOP_ACTIVE.find(u=>u.keeper&&u.keeper.mode==='keeper');
out.active=g.SHOP_ACTIVE.length;
out.shop=!!U;
if(U){const q=U.keeper;pl.x=q.x+Math.sin(q.keep.face)*1.3;pl.z=q.z+Math.cos(q.keep.face)*1.3;g.tick(10,1/30);
  out.target=!!H.robTarget()&&!!H.robTarget().shop;H.robKey();out.holding=!!R.hold;g.tick(30,1/30);out.base=q.base;
  g.tick(30*9,1/30);out.holdDone=!R.hold;out.till=!!R.tills.get(U)&&R.tills.get(U).s>0.95&&R.tills.get(U).empty===3;
  {const T=R.tills.get(U);out.kitTill=!!(T&&T.tl&&T.g&&U.tillP&&U.kitM);   // (the kit's drawer out, the shop's own one hidden)
   if(out.kitTill){const a=U.kitM.geometry.attributes.position.array,v=U.tillV[0]*3;out.shutHidden=a[v]===a[v+3]&&a[v+1]===a[v+4]&&a[v+2]===a[v+5];}}out.loot1=R.loot;out.stars=H.WANTED.stars;out.empty=(R.robbed.get(U)||0)>0;}
// 2) the hideout with stars: kept; then without
const h=R.hide[0];pl.x=h.x;pl.z=h.z;g.tick(10,1/30);out.keptWithStars=R.loot;
H.clearWanted();const m0=g.money;g.tick(10,1/30);out.banked=g.money-m0;out.lootAfter=R.loot;
{const T=[...R.tills.values()][0];out.tillKept=!!T&&T.until>0;if(T)T.until=1;g.tick(2,1/30);out.tillGone=R.tills.size===0;
  if(U&&U.kitM&&U.tillV){const a=U.kitM.geometry.attributes.position.array,v=U.tillV[0]*3;out.shutBack=!U.tillP&&!(a[v]===a[v+3]&&a[v+1]===a[v+4]&&a[v+2]===a[v+5]);}}
// 3) the cash van: forced, rammed
R.vanT=0;pl.x=h.x+5;pl.z=h.z;g.tick(5,1/30);out.van=!!R.van;
if(R.van){const c=R.van;H.robRam(c,8);g.tick(30,1/30);H.robRam(c,8);g.tick(30,1/30);H.robRam(c,8);out.open=c.cash&&c.cash.open;out.bags=R.bags.length;
  const B=R.bags.slice();for(const b of B){pl.x=b.x;pl.z=b.z;pl.y=b.y;g.tick(3,1/30);}out.loot3=R.loot;out.bagsLeft=R.bags.length;}
// 4) busted: the loot taken
H.busted();out.lootBusted=R.loot;
// 5) a pickpocket: behind a walker
let q=g.peds.find(p=>p.mode==='loop'&&Math.hypot(p.x-pl.x,p.z-pl.z)<300);
if(q){pl.x=q.x-Math.sin(q.a)*0.8;pl.z=q.z-Math.cos(q.a)*0.8;const t=H.robTarget();out.pickT=!!(t&&t.pick);if(t&&t.pick){H.robKey();out.loot5=R.loot;}}
out.nan=!isFinite(pl.x+pl.z);return out;})()

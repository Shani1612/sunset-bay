(()=>{const g=window.__city,H=g.hw,R=H.RAIL,F=g.TRAINS.find(t=>t.kind==="F"),P=g.TRAINS[0];let out={};
P.A=R.N-4;P.state='wait';P.wait=1e9;
const c=g.cars.find(c=>c.mode==='parked'&&!c.hidden)||g.cars[0];c.mode='free';const q=H.alPt(R,R.sCZ,-2.25);c.x=q.x;c.z=q.z;c.v=c.vx=c.vz=0;c.a=0;
F.A=R.sCZ-300;F.dir=1;F.state='run';F.spd=22;F.stopI=0;
let maxD=0,nan=0,hitAt=null;const x0=c.x,z0=c.z;
for(let i=0;i<30*30;i++){g.tick(1,1/30);if(!isFinite(c.x)||!isFinite(c.z)||!isFinite(c.vx))nan++;const d=Math.hypot(c.x-x0,c.z-z0);if(d>0.5&&hitAt===null)hitAt=i/30;maxD=Math.max(maxD,d);}
const L=H.railSV(c.x,c.z);out={hitAt,maxD:+maxD.toFixed(1),nan,carV:L?+L.v.toFixed(2):null,carY:+(c.y||0).toFixed(2),trainA:Math.round(F.A),spd:+F.spd.toFixed(1)};
// the player standing on the track
const pl=g.player;const r=H.alPt(R,R.sCZ+400,-2.25);pl.x=r.x;pl.z=r.z;pl.y=H.countryY(r.x,r.z);const hp0=pl.hp;
let hmin=999,down=0;for(let i=0;i<30*30;i++){g.tick(1,1/30);hmin=Math.min(hmin,pl.hp);down=Math.max(down,pl.down||0);}
const L2=H.railSV(pl.x,pl.z);out.player={hmin,down,hp0,hp:pl.hp,v:L2?+L2.v.toFixed(2):null,nan:!isFinite(pl.x)};
return out;})()

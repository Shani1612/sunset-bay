(()=>{const g=window.__city,H=g.hw,R=H.RAIL,T=g.TRAINS,LC=g.RAILWAY.lc,out={trains:T.length,lc:LC?LC.length:0,models:g.RAILWAY.models};
if(!T.length)return out;
const ev=[],passes=[],bad=[];let nan=0,maxSpd=[0,0],states={};
const occ=LC.map(()=>false);
const t0=performance.now();
for(let step=0;step<18000;step++){g.tick(1,1/30);           // 10 minutes
  const t=step/30;
  for(const [i,tr] of T.entries()){if(!isFinite(tr.A)||!isFinite(tr.spd))nan++;maxSpd[i]=Math.max(maxSpd[i],tr.spd);
    const k=tr.kind+':'+tr.state+':'+tr.stopI;if(states[tr.kind]!==k){states[tr.kind]=k;if(tr.state==='wait')ev.push([+t.toFixed(0),tr.kind,Math.round(tr.A),tr.dir]);}}
  LC.forEach((L,i)=>{const on=T.some(tr=>L.c.s>tr.A-tr.len-0.5&&L.c.s<tr.A+0.5);
    if(on&&!occ[i]){const tr=T.find(tr=>L.c.s>tr.A-tr.len-0.5&&L.c.s<tr.A+0.5);passes.push([+t.toFixed(0),i,tr.kind,+L.down.toFixed(2),+tr.spd.toFixed(1)]);if(L.down<0.99&&tr.spd>0.5)bad.push(passes[passes.length-1]);}
    occ[i]=on;});}
out.ms=+((performance.now()-t0)/18000).toFixed(3);
out.nan=nan;out.maxSpd=maxSpd.map(v=>+v.toFixed(1));out.stops=ev;out.passes=passes.length;out.badGates=bad;
out.gatesUpNow=LC.map(L=>+L.down.toFixed(2));
// the cars drawn (near + far) and none in the tunnel shown
out.drawn=T.map(tr=>tr.at.filter(p=>!p.hidden).length);
return out;})()

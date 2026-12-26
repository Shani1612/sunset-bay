/* every door, boot and bonnet of the cars: opens, holds, shuts; beside another car and beside a wall it stops short.
   In the open game (live.js): (echo 'window.KS="hatch city";'; cat tools/test/car_doors.js) | curl -s --data-binary @- 127.0.0.1:9099/eval */
(async()=>{const out={},D=g.dev,S0=[g.player.x+3,g.player.z],wait=ms=>new Promise(r=>setTimeout(r,ms));
for(const k of (window.KS||'hatch city sedan wagon cross suv pickup van coupe taxi').split(' ')){
  const c=g.prof.makeCar(k,'#59636b');c.mode='parked';c.x=S0[0];c.z=S0[1];c.y=g.groundY(c.x,c.z);c.a=c.prevA=0.6;window.C=c;const hid=[];
  for(const o of g.cars)if(o!==c&&!o.hidden&&Math.hypot(o.x-c.x,o.z-c.z)<9){o.hidden=true;hid.push(o);}
  g.freeCam([c.x+5,c.y+2,c.z+3],[c.x,c.y+0.7,c.z],45,true);const t0=performance.now();
  while(performance.now()-t0<75000&&!(c.vis&&c.vis.full&&c.vis.full.on)){g.tick(1,1/60);g.step(1,1/60);await wait(30);}
  // an open place: first where no post or wall is in any door's way
  if(c.vis&&c.vis.full)for(let r=0;r<14;r+=0.7){let ok=false;for(let q=0;q<8&&!ok;q++){c.x=S0[0]+r*Math.sin(q*0.785);c.z=S0[1]+r*Math.cos(q*0.785);D('buildGrids()');ok=Object.keys(c.vis.full.G).every(n=>D(`doorRoom(window.C,'${n}')`)===1);}if(ok)break;}
  const F=c.vis&&c.vis.full;if(!F||!F.on){out[k]='no whole model';continue;}
  const run=s=>{for(let i=0;i<s*60;i++)D('carDoors(window.C,1/60)');},at=n=>n==='doorFL'?c.door.a/c.door.open:c.jt&&c.jt[n]?c.jt[n].a:0,bad=[],names=Object.keys(F.G);
  for(const n of names){D(`jointSet(window.C,'${n}',true)`);let most=0;for(let i=0;i<150;i++){D('carDoors(window.C,1/60)');most=Math.max(most,at(n));}
    const a=at(n),g0=F.G[n].g,moved=g0.position.distanceTo(F.G[n].p0)+2*Math.acos(Math.min(1,Math.abs(g0.quaternion.w)));if(a<0.93||most>1.001||moved<0.5)bad.push([n,'open',+a.toFixed(2),+most.toFixed(2),+moved.toFixed(2)]);
    D(`jointSet(window.C,'${n}',false)`);run(2.5);if(at(n)!==0)bad.push([n,'shut',at(n)]);}
  // a car standing 45 cm away on his left, then on the other side: the doors stop before it
  const o=g.prof.makeCar('sedan','#888888'),near={};o.mode='parked';o.y=c.y;o.a=o.prevA=c.a;const ca=Math.cos(c.a),sa=Math.sin(c.a);
  for(const s of [1,-1]){const d=c.hw+o.hw+0.45;o.x=c.x+ca*d*s;o.z=c.z-sa*d*s;if(!g.cars.includes(o))g.cars.push(o);D('buildGrids()');
    for(const n of names)if(/^door/.test(n)&&Math.sign(F.G[n].p0.x)===s){const r=D(`doorRoom(window.C,'${n}')`);near[n]=+r.toFixed(2);if(r>0.7&&!F.G[n].slide)bad.push([n,'into the car beside',r]);}}
  o.hidden=true;o.x+=500;for(const q of hid)q.hidden=false;c.hidden=true;c.x+=500;out[k]={parts:names.join(' '),near,bad};}
return out;})()

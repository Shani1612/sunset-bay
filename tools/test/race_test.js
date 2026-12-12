(()=>{const g=window.__city,H=g.hw,pl=g.player,out={};g.tick(2,1/30);
const R=H.RACE;out.races=R.list.map(D=>[D.id,D.gates.length,D.gates.map(G=>[Math.round(G.x),Math.round(G.z),+G.y.toFixed(1)])]);
// the car race: a car, put through each arch in turn
const D=R.list.find(d=>d.id==='xr');const c=g.cars.find(c=>c.mode==='parked'&&!c.hidden);g.enterCar(c);
const put=G=>{c.x=G.x;c.z=G.z;c.y=G.y;c.a=G.a;c.vx=c.vz=0;c.v=0;};
const m0=g.money;put(D.gates[0]);g.tick(2,1/30);out.started=!!R.cur;
for(let i=1;i<D.gates.length;i++){put(D.gates[i]);g.tick(2,1/30);}
out.finished=!R.cur;out.money=g.money-m0;try{out.best=localStorage.getItem('sb_best_xr');}catch(e){}
g.exitCar();
// the jet ski race
pl.x=H.SHORE+2;pl.z=-200;g.tick(3,1/30);const J=H.jsNear();H.enterJetSki(J);const B=R.list.find(d=>d.id==='bay');
for(let i=0;i<B.gates.length;i++){J.x=B.gates[i].x;J.z=B.gates[i].z;J.vx=J.vz=0;g.tick(2,1/30);if(i===0)out.jStarted=!!R.cur;}
out.jFinished=!R.cur;try{out.jBest=localStorage.getItem('sb_best_bay');}catch(e){}
return out;})()

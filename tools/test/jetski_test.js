(()=>{const g=window.__city,H=g.hw,pl=g.player,K=H.keys,out={};
const J0=H.JSK.find(j=>j.st==='park');pl.x=J0.x+1;pl.z=J0.z;pl.y=0;g.tick(3,1/30);
const J=H.jsNear();out.near=!!J;if(!J)return out;H.enterJetSki(J);out.riding=!!H.JSR;
const sp=()=>+Math.hypot(J.vx,J.vz).toFixed(1),log=[];let nan=0;
K.add('KeyW');for(let i=0;i<30*6;i++){g.tick(1,1/30);if(!isFinite(J.x+J.z+J.a))nan++;}out.v6=sp();out.x6=Math.round(J.x-H.SHORE);
K.add('KeyA');const a0=J.a;for(let i=0;i<30*2;i++)g.tick(1,1/30);out.turn=+(J.a-a0).toFixed(2);K.delete('KeyA');
// straight out to the breakwater: it must stop it
J.a=-Math.PI/2;J.vx=J.vz=0;J.z=-170;J.x=H.SHORE-60;let minX=1e9;
for(let i=0;i<30*8;i++){g.tick(1,1/30);minX=Math.min(minX,J.x);if(!isFinite(J.x))nan++;}
out.bwMin=Math.round(minX-H.SHORE);K.delete('KeyW');
// back to the shore and off
J.x=H.SHORE-8;J.vx=J.vz=0;g.tick(2,1/30);out.canLeave=H.canLeaveJetSki();if(out.canLeave)H.leaveJetSki();
g.tick(30,1/30);out.after={dx:+(pl.x-H.SHORE).toFixed(1),y:+pl.y.toFixed(2),ride:!!H.JSR,vis:pl.model.g.visible,hp:pl.hp};out.nan=nan;
return out;})()

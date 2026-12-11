(()=>{const g=window.__city,H=g.hw,R=H.RAIL,P=g.TRAINS.find(t=>t.kind==='P'),pl=g.player,out={};
const S=R.ST[1],mid=(S.s0+S.s1)/2;P.A=mid+P.len/2;P.dir=1;P.state='wait';P.wait=8;P.stopI=0;P.spd=0;
const q=H.alPt(R,P.A-70,5.2);pl.x=q.x;pl.z=q.z;pl.y=H.countryY(q.x,q.z);g.tick(5,1/30);
out.onPlat=[+pl.y.toFixed(2),+H.railSV(pl.x,pl.z).v.toFixed(2)];
const T=g.trainBoardable();out.boardable=!!T;if(!T)return out;g.boardTrain(T);
const log=[];let left=null,maxDev=0;
for(let i=0;i<30*400;i++){g.tick(1,1/30);
  const c=P.at[g.ride.k];maxDev=Math.max(maxDev,Math.hypot(pl.x-c.x,pl.z-c.z));
  if(i%(30*20)===0)log.push([i/30,Math.round(P.A),P.state,+P.spd.toFixed(1),g.canLeaveTrain()]);
  if(i>30*60&&g.canLeaveTrain()){left=i/30;g.leaveTrain();break;}}
out.log=log;out.left=left;out.maxDev=+maxDev.toFixed(2);
const L=H.railSV(pl.x,pl.z);out.after={v:+L.v.toFixed(2),s:Math.round(L.s),y:+pl.y.toFixed(2),ground:+H.countryY(pl.x,pl.z).toFixed(2),ride:!!g.ride};
g.tick(60,1/30);out.after2={y:+pl.y.toFixed(2),hp:pl.hp,down:pl.down};
return out;})()

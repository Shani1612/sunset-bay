/* The street in the cars' paint stays on all along a drive (in the open game, live.js; an expression, run as it is): a car goes at 14 m/s along a
   long street at every quality level; for each: the least the reflection was on (1 is all of it), how many times its picture was taken anew,
   and the farthest the car got from where the picture was taken. */
(async()=>{const T=g.prof.TLVT,D=g.dev,pl=g.player,out={};window.PL=pl;
const E=T.drive.filter(e=>/^(primary|secondary|tertiary)$/.test(e.type)&&!e.lo&&g.prof.tlvLanesN(e,1)).sort((a,b)=>Math.hypot(a.x0||0,0)-0||(b.s1-b.s0)-(a.s1-a.s0))[0];
const c=g.prof.makeCar('hatch','#59636b');c.mode='parked';const old=pl.car,R=g.renderer,real=R.render;
// (first a few real pictures, for the console's warnings; then the drive with the drawing itself left out, to be quick)
for(const lv of [0,2,4]){R.render=real;D('QI='+lv);let u=5,mn=9,taken=0,far=0,last=null,f=0;const t0=performance.now();
  while(u<E.s1-E.s0-5&&u<260&&performance.now()-t0<16000){const p=g.prof.tlvPos(E,1,0,u);c.x=p.x;c.z=p.z;c.y=g.groundY(p.x,p.z);c.a=c.prevA=p.a;c.v=14;pl.car=c;pl.x=p.x;pl.z=p.z;
    g.freeCam([p.x-Math.sin(p.a)*7,c.y+2.4,p.z-Math.cos(p.a)*7],[p.x,c.y+.8,p.z],50,true);D('streetTick(1/30)');D('cubeStep()');f++;if(lv||f>14)R.render=()=>{};if(f%10===0)await new Promise(r=>setTimeout(r,1));
    const S=D('STREET');if(S.at!==last){if(last)taken++;last=S.at;}if(f>90&&S.n1){mn=Math.min(mn,S.U.sOn.value);far=Math.max(far,Math.hypot(p.x-S.at.x,p.z-S.at.z));}u+=14/30;}
  out['level '+lv]={m:Math.round(u),least:+mn.toFixed(2),taken,farthest:+far.toFixed(1)};}
R.render=real;pl.car=old;c.hidden=true;D('QI=0');return out;})()

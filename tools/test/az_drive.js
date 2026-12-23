(()=>{ // the Azrieli area: a car's box down every lane of every street, a person along every sidewalk and foot bridge: the right height underfoot, nothing in the way
const D=k=>g.dev(k),R=D('TLVR'),A=D('AZ'),G=D('tlvGroundY'),car=D('collideCar'),col=D('collideCircle'),bad=[],seen={};let n=0,m=0,w=0;
const add=(t,e,s,v)=>{const k=t+e;if(seen[k])return seen[k][4]++;bad.push(seen[k]=[t,e,s|0,v,1]);};
const c={x:0,z:0,y:0,a:0,vx:0,vz:0,yr:0,kind:'sedan',mode:'test',len:4.4,hw:0.9,hidden:false,steer:0};const near=D('nearCars');
for(const e of R.edges){if(!e.T||!(e.az||e.lo||e.dk)||e.s1-e.s0<4)continue;for(const dir of [1,-1]){const N=dir>0?e.lf:e.lb;for(let k=0;k<(N?D('tlvLanesN')(e,dir):0);k++){let y=null;
  for(let s=1;s<e.s1-e.s0-1;s+=1.5){const p=D('tlvPos')(e,dir,k,s),want=e.lo?e.y(dir>0?e.s0+s:e.s1-s):null;if(y===null)y=want===null?G(p.x,p.z,1):want;const gy=G(p.x,p.z,y);
    if(want!==null&&Math.abs(gy-want)>0.35)add('h',e.k,s,[+(gy).toFixed(2),+want.toFixed(2),p.x|0,p.z|0]);y=gy;n++;
    c.x=p.x;c.z=p.z;c.a=p.a;c.y=y;c.vx=c.vz=c.yr=0;const B=D('carBox')(c);let hit=null;const H=D('tlvCarHit')(B,y);if(H)hit=['wall',+H.d.toFixed(2)];
    D('linesNear')(p.x,p.z,y,L=>{const h=D('boxHit')(B,{x:L.mx,z:L.mz,f:{x:L.ux,z:L.uz},l:{x:L.uz,z:-L.ux},hl:L.len/2,hw:L.hw});if(h&&h.d>0.02)hit=['line',+h.d.toFixed(2)];});
    for(const q of D('postsNear')(p.x,p.z,y)){const h=D('circleHit')(B,q);if(h&&!q.item)hit=['post',+h.d.toFixed(2)];}
    if(hit)add('car',e.k,s,[...hit,p.x|0,+y.toFixed(1),p.z|0]);}}}
  if(e.lo)continue;for(const sg of [1,-1]){if(D('tlvSw')(e,sg)<1.5)continue;for(let S=e.s0+3;S<e.s1-3;S+=1){const p=D('tlvWalkPt')(null,e,sg,S,0.5),o={x:p.x,z:p.z,y:G(p.x,p.z,1)};if(Math.abs(o.y)>0.5)add('wy',e.k,S,[o.y,p.x|0,p.z|0]);col(o,0.3);m++;if(Math.hypot(o.x-p.x,o.z-p.z)>0.6)add('walk',e.k,S,[+Math.hypot(o.x-p.x,o.z-p.z).toFixed(2),p.x|0,p.z|0]);}}}
for(const [i,S] of (A.wk||[]).entries()){let y=S.ha;for(let t=0.2;t<S.L;t+=0.25){const x=S.ax+S.ux*t,z=S.az+S.uz*t,ny=G(x,z,y),o={x,z,y:ny};if(Math.abs(ny-y)>0.5)add('step',i,t,[y,ny,x|0,z|0]);y=ny;col(o,0.3);w++;if(Math.hypot(o.x-x,o.z-z)>0.3)add('bridge',i,t,[+Math.hypot(o.x-x,o.z-z).toFixed(2),x|0,+y.toFixed(1),z|0]);}}
const T={};for(const b of bad)T[b[0]]=(T[b[0]]||0)+1;return {n,m,w,kinds:T,list:bad.sort((a,b)=>b[4]-a[4]).slice(0,45).map(b=>b.join(' '))};})()

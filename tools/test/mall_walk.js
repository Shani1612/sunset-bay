(()=>{ // building B's inside: every way people walk, and every stair and escalator, walked as the player walks: floor under the feet, nothing in the way
const G=g.dev('tlvGroundY'),C=g.dev('tlvCollide'),O=g.dev('TLVD').dzo,N=O.walkB.nodes,bad=[];let n=0;
const walk=(a,b,tag)=>{const L=Math.hypot(b[0]-a[0],b[2]-a[2]),k=Math.ceil(L/0.15);let y=a[1],worst=0,off=0;for(let i=0;i<=k;i++){const t=i/k,x=a[0]+(b[0]-a[0])*t,z=a[2]+(b[2]-a[2])*t;const gy=G(x,z,y);worst=Math.max(worst,Math.abs(gy-y));y=gy;const o={x,z,y};C(o,0.35);off=Math.max(off,Math.hypot(o.x-x,o.z-z));}
  n++;if(worst>0.5||off>0.12||Math.abs(y-b[1])>0.3)bad.push([tag,a.map(v=>+v.toFixed(1)),b.map(v=>+v.toFixed(1)),+worst.toFixed(2),+off.toFixed(2),+y.toFixed(2)]);};
O.walkB.edges.forEach((e,i)=>walk(N[e[0]],N[e[1]],'w'+i));O.ramps.forEach((r,i)=>{walk(r.a,r.b,'r'+i);walk(r.b,r.a,'d'+i);});
return {n,bad:bad.length,list:bad.slice(0,40)};})()

(()=>{ // the sunken roads' and ramps' open sides (Azrieli, the Ayalon): where the ground beside the road is over 45 cm off it and nothing stands between. Saved to tools/tlv/az_gaps.json, blender/make_azrieli.py puts a concrete barrier along each (azs lines of its own are left out here when it is run again: window.GAPS_NEW=1)
const R=g.dev('TLVR'),G=g.dev('tlvGroundY'),LN=g.dev('linesNear'),AT=g.dev('tlvAt'),low=R.edges.filter(e=>e.lo&&e.T),out=[];let steps=0;const f2=v=>+v.toFixed(2);
for(const e of low){if(e.s1-e.s0<2)continue;for(const sg of [1,-1]){let run=null;const end=()=>{if(run&&run.length>1)out.push(run);run=null;};
 for(let s=e.s0+.5;s<=e.s1-.4;s+=1){const p=AT(e,s),y=e.y(s),h=(sg>0?e.hr:e.hl),q=o=>[p[0]-p[3]*o*sg,p[1]+p[2]*o*sg],a=q(h-.6),b=q(h+1.2),ya=G(a[0],a[1],y),yb=G(b[0],b[1],y+.3),c=q(h+.3);
  if(Math.abs(ya-yb)<.45||Math.abs(ya-y)>.4){end();continue;}
  let w=false;for(const yy of [y,yb])LN(c[0],c[1],yy,L=>{const dx=c[0]-L.mx,dz=c[1]-L.mz,al=Math.abs(dx*L.ux+dz*L.uz),ac=Math.abs(dx*L.uz-dz*L.ux);if(al<L.len/2+.3&&ac<1.6)w=true;});if(w){end();continue;}
  let on=false;for(const o of low){if(o===e||o.x0>c[0]+9)continue;for(let i=1;i<o.P.length&&!on;i++){const A=o.P[i-1],B=o.P[i],L=Math.hypot(B[0]-A[0],B[1]-A[1])||1,t=((c[0]-A[0])*(B[0]-A[0])+(c[1]-A[1])*(B[1]-A[1]))/L/L;if(t<0||t>1)continue;const d=Math.hypot(A[0]+(B[0]-A[0])*t-c[0],A[1]+(B[1]-A[1])*t-c[1]),yo=o.y(A[2]+(B[2]-A[2])*t);if(d<Math.max(o.hl,o.hr)-.35&&Math.abs(yo-y)<2.6)on=true;}if(on)break;}
  if(on){steps++;end();continue;}
  (run||(run=[])).push([f2(c[0]),f2(c[1]),f2(y),f2(yb)]);}end();}}
return {n:out.length,m:out.reduce((t,r)=>t+r.length,0),steps,out};})()

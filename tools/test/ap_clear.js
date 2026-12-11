// the apron's clearances: 15 simulated minutes of the scheduler; each plane drawn in plan as segments (its fuselage,
// each wing from its root to its swept-back tip, its tailplane), heights ignored; the closest any moving ground plane
// came to a parked one or to another moving one (expect > 3 m), and where
(()=>{const F=g.hw.APF,TB={Jet:[3,4.4,6.2,14],Freighter:[3,4.4,6.2,14],Widebody:[5,11.5,10.6,22],RegionalJet:[2,3,4.3,12.6],BizJet:[1.5,2.4,3.6,8],Turboprop:[0,-0.5,4,12],LightPlane:[-1.5,-1.5,1.8,3.4]};
  const segs=p=>{const T=p.T,f=[Math.sin(p.yaw),Math.cos(p.yaw)],r=[Math.cos(p.yaw),-Math.sin(p.yaw)],[wr,wt,ts,ty]=TB[p.type],P=(a,b)=>[p.x+f[0]*a+r[0]*b,p.z+f[1]*a+r[1]*b];
    return [[P(T.nose,0),P(-T.tail,0)],[P(wr,0),P(-wt,T.span/2)],[P(wr,0),P(-wt,-T.span/2)],[P(-ty,-ts),P(-ty,ts)]];};
  const dps=(p,a,b)=>{const dx=b[0]-a[0],dz=b[1]-a[1],L=dx*dx+dz*dz||1;let t=((p[0]-a[0])*dx+(p[1]-a[1])*dz)/L;t=Math.max(0,Math.min(1,t));return Math.hypot(p[0]-a[0]-dx*t,p[1]-a[1]-dz*t);};
  const dss=(A,B)=>Math.min(dps(A[0],B[0],B[1]),dps(A[1],B[0],B[1]),dps(B[0],A[0],A[1]),dps(B[1],A[0],A[1]));
  let best={d:1e9};const N0=typeof N!=="undefined"?N:9000;
  for(let i=0;i<N0;i++){g.hw.apStep(0.1);
    const G=F.planes.filter(p=>(p.st==='roll'||p.st==='taxi'||p.st==='push')&&p.z>-1100&&p.y-F.Y<1),S=F.planes.filter(p=>p.st==='turn'||p.st==='park'||p.st==='hold'||(p.st==='roll'||p.st==='taxi'||p.st==='push')&&p.y-F.Y<1);
    for(const a of G)for(const b of S){if(a===b)continue;const A=segs(a),B=segs(b);for(const x of A)for(const y of B){const d=dss(x,y);if(d<best.d)best={d:+d.toFixed(2),a:a.type+':'+a.st,b:b.type+':'+b.st,at:[Math.round(a.x),Math.round(a.z),Math.round(b.x),Math.round(b.z)],t:Math.round(i/10)};}}}
  return JSON.stringify({best,log:F.log});})()

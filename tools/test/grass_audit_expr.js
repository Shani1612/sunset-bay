(()=>{const H=g.hw,u=H.GRASS.u,img=u.tG.value.image,D=img.data,nx=img.width,nz=img.height,x0=u.uF0.value.x,z0=u.uF0.value.y,st=5;
const hits={},add=(k,x,z)=>{const e=hits[k]||(hits[k]={n:0,ex:[]});e.n++;if(e.ex.length<4)e.ex.push([Math.round(x),Math.round(z)]);};
let tested=0;
const chk=(k,x,z)=>{const i=Math.floor((x-x0)/st+0.5),j=Math.floor((z-z0)/st+0.5);if(i<0||j<0||i>=nx||j>=nz)return;tested++;const o=(j*nx+i)*4;if(D[o+2]>0)add(k,x,z);};
// the highway (on the ground: off the big bridge)
for(let s=H.HWA.S0+30;s<H.HWA.S0+H.HWA.N-30;s+=2){if(s>H.HWBR.s0&&s<H.HWBR.s1)continue;for(let v=-17.5;v<=17.5;v+=1.5){const P=H.hwPt(s,v);chk('hw',P.x,P.z);}}
// the ramps and the interchange's paths
const HW=g.HWr||null;
for(const R of (H.HWramps||[]))for(let s=0;s<R.len;s+=1.5)for(const v of [-2.6,-1.3,0,1.3,2.6]){const q=H.polyAt(R,s),lx=Math.cos(q.a),lz=-Math.sin(q.a);chk('ramp',q.x+lx*v,q.z+lz*v);}
for(const k in (H.HWpaths||{})){const R=H.HWpaths[k];for(let s=0;s<R.len;s+=1.5){const q=H.polyAt(R,s);chk('path:'+k,q.x,q.z);}}
// H6 off its spans
const A=H.H6;for(let s=A.S0+30;s<A.S0+A.N-30;s+=2){for(let v=-12;v<=12;v+=1.5){const P=H.alPt(A,s,v);if(H.terrH(P.x,P.z)<H.alAt(A,s).y-3)continue;chk('h6',P.x,P.z);}}
// the railway's formation
const R=H.RAIL;for(let s=0;s<R.sPortal;s+=2)for(let v=-4;v<=4;v+=1){const P=H.alPt(R,s,v);if(R.spans.some(B=>s>B.s0-1&&s<B.s1+1))continue;chk('rail',P.x,P.z);}
// farm roads
for(const F of H.FARM.roads)for(let i=0;i<F.pr.length;i++){const t=F.a+i*5;for(const d of [-3.4,-1.7,0,1.7,3.4]){const x=F.ax==='z'?F.X+d:t,z=F.ax==='z'?t:F.X+d;chk('farm',x,z);}}
// the country road east of the interchange
for(let x=-1;x<1;x++);
if(H.HWstreet){const S=H.HWstreet;for(let s=0;s<S.len;s+=1.5)for(const v of [-4,-2,0,2,4]){const q=H.polyAt(S,s);chk('street',q.x,q.z+v);}}
// the plazas' paving
for(const Q of H.PLAZAS)for(let a=-330;a<330;a+=2)for(let w=0;w<130;w+=2){if(!H.plazaPaved(a,w))continue;const P=H.plazaPt(Q,a,w);if(P)chk('plaza',P.x,P.z);}
return {tested,hits};})()

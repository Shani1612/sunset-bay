// The airport and the way to it on the game's map (the big one, the small one, and the way's line): one light file, assets/airport/map.txt, made by
// tools/tlv/airport/mapdata.py. Squares of 500 m are built a few ms a frame round the place looked at; a square that stands in the game itself is left alone.
(()=>{'use strict';const A=AP,T=THREE,M=A.MP={J:null,st:0,on:false,m:new Map(),E:[],adj:new Map(),ms:4,lab:[],hood:[]};let G=null,mat=null,land=null,was=null;
const init=A.init;A.init=(D,g)=>{G=g;init(D,g);};
const un=(a,k,n)=>{const o=[],s=new Array(n).fill(0);for(let i=0;i<a.length;i+=n){const p=[];for(let q=0;q<n;q++)p.push((s[q]+=a[i+q])*k);o.push(p);}return o;};
// (the ground's height as the map draws it; the old city lies at nought)
M.gy=(x,z)=>A.on&&A.D&&A.owns(x,z)?A.farY(x,z):0;
M.load=()=>{if(M.st||!A.on||!A.D)return;M.st=1;fetch('assets/airport/map.txt').then(r=>{if(!r.ok)throw new Error(r.status);return r.text();}).then(t=>{const s=atob(t),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return G.gunzip(u);}).then(b=>{const J=JSON.parse(new TextDecoder().decode(b)),seen=new Map();
    for(const k in J.c){const c=J.c[k];for(const q of c.p)for(let i=1;i<q.length;i++)q[i]=un(q[i],.5,2);for(const q of c.h)for(let i=2;i<q.length;i++)q[i]=un(q[i],.5,2);
      c.e=c.e.map(([a,b,cl,lf,lb,w,lv,n,d])=>{const P=un(d,.1,3);let L=0;for(let i=1;i<P.length;i++)L+=Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]);const e={ap:1,a,b,P,L,gl:L,lf,lb,w:w/10,cl,lv,s0:0,s1:L,type:cl===3?'service':'road',name:n<0?'':J.n[n]};M.E.push(e);for(const q of [a,b]){const l=M.adj.get(q);if(l)l.push(e);else M.adj.set(q,[e]);}
        if(/[א-ת]/.test(e.name)&&L>40&&e.lv>=0){const i=Math.max(1,P.length>>1),m=P[i],p=P[i-1],l=seen.get(e.name)||[];if(!l.some(o=>Math.hypot(o[0]-m[0],o[1]-m[1])<160)){l.push(m);seen.set(e.name,l);G.TLVR.names.push({x:(m[0]+p[0])/2,z:(m[1]+p[1])/2,a:Math.atan2(m[1]-p[1],m[0]-p[0]),n:e.name});}}return e;});}
    M.lab=J.lab;M.hood=J.hood;M.J=J;M.st=2;G.TLVR.tiles.clear();}).catch(e=>{console.warn('airport map',e);M.st=3;});};
const hex=h=>{const c=new T.Color(h).convertSRGBToLinear();return [c.r*255,c.g*255,c.b*255];},C2={field:'#a9a468',green:'#6d9450',water:'#3f87ad',shd:'#8f8e82',apron:'#aaa9a2',taxi:'#73757a',rwy:'#45474c',lot:'#7b7e86',paint:'#f4f4ef',r0:'#55585f',r1:'#62656c',r2:'#72747a',r3:'#8b8c8e'},
  UP={field:.8,green:.9,water:1,shd:1,apron:1.15,lot:1.15,taxi:1.3,rwy:1.5,paint:1.75},ORD=Object.keys(UP),C={};for(const k in C2)C[k]=hex(C2[k]);
const WALL=[0,hex('#ded4c0'),hex('#c9cfd2'),hex('#8fb7cd')],ROOF=[0,hex('#cdc3b1'),hex('#e4e6e5'),hex('#ffffff')];
M.C2=C2;M.ORD=ORD;
function square(c){const p=[],n=[],l=[],I=[],v=(x,y,z,a,b,d,k,f)=>{p.push(x,y,z);n.push(a*127,b*127,d*127);l.push(k[0]*f,k[1]*f,k[2]*f);return p.length/3-1;};
  const flat=(R,k,y)=>{const r=R.map(q=>q.map(a=>new T.Vector2(a[0],a[1]))),pts=[].concat(...R),b=p.length/3;let F=[];try{F=T.ShapeUtils.triangulateShape(r[0],r.slice(1));}catch(e){}for(const a of pts)v(a[0],y(a[0],a[1]),a[1],0,1,0,k,1);
    for(const [i,j,q] of F){const a=pts[i],d=pts[j],e=pts[q];if((d[0]-a[0])*(e[1]-a[1])-(d[1]-a[1])*(e[0]-a[0])>0)I.push(b+i,b+q,b+j);else I.push(b+i,b+j,b+q);}};
  for(const q of c.p)flat(q.slice(1),C[q[0]],(x,z)=>A.farY(x,z)+UP[q[0]]);
  for(const e of c.e){if(e.lv<0||e.P.length<2)continue;const Q=[e.P[0]];for(let i=1;i<e.P.length;i++){const a=e.P[i-1],b=e.P[i],m=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/60);for(let j=1;j<=m;j++)Q.push([0,1,2].map(k=>a[k]+(b[k]-a[k])*j/m));}
    const N=Q.length,h=Math.max(1.6,e.w/2+.3),k=C['r'+e.cl],up=1.3+(3-e.cl)*.25;for(let i=0;i<N;i++){const a=Q[Math.max(0,i-1)],b=Q[Math.min(N-1,i+1)],L=Math.hypot(b[0]-a[0],b[1]-a[1])||1,ux=(b[0]-a[0])/L,uz=(b[1]-a[1])/L,o=i?i===N-1?h*.5:0:-h*.5,x=Q[i][0]+ux*o,z=Q[i][1]+uz*o,y=Math.max(Q[i][2]+.3,A.farY(x,z)+up);
      const t=v(x+uz*h,y,z-ux*h,0,1,0,k,1);v(x-uz*h,y,z+ux*h,0,1,0,k,1);if(i)I.push(t-2,t-1,t,t-1,t+1,t);}}
  for(const q of c.h){const R=q.slice(2),o=R[0],a0=o.reduce((s,a,i)=>{const b=o[(i+1)%o.length];return s+a[0]*b[1]-b[0]*a[1];},0);if(G.MOBILE&&Math.abs(a0)<300)continue;let g=1e9;for(const a of o)g=Math.min(g,A.farY(a[0],a[1]));const y1=g+1+q[1]/10,f=.9+.18*((Math.abs(o[0][0]*7+o[0][1]*13)%10)/10);
    R.forEach((r,ri)=>{let s=r.reduce((s,a,i)=>{const b=r[(i+1)%r.length];return s+a[0]*b[1]-b[0]*a[1];},0);const P=(s>0)===(ri===0)?r:r.slice().reverse();for(let i=0;i<P.length;i++){const a=P[i],b=P[(i+1)%P.length],L=Math.hypot(b[0]-a[0],b[1]-a[1]);if(L<.3)continue;const nx=(b[1]-a[1])/L,nz=-(b[0]-a[0])/L,w=WALL[q[0]],t=v(a[0],g-3,a[1],nx,0,nz,w,f*.72);v(b[0],g-3,b[1],nx,0,nz,w,f*.72);v(b[0],y1,b[1],nx,0,nz,w,f);v(a[0],y1,a[1],nx,0,nz,w,f);I.push(t,t+2,t+1,t,t+3,t+2);}});
    flat(R,ROOF[q[0]].map(x=>x*Math.min(1,f)),()=>y1);}
  if(!I.length)return null;const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.BufferAttribute(new Int8Array(n),3,true));g.setAttribute('color',new T.BufferAttribute(Uint8Array.from(l,x=>Math.min(255,x)),3,true));g.setIndex(I);
  const m=new T.Mesh(g,mat);m.name='APMAP';m.userData.noWait=true;m.matrixAutoUpdate=false;m.receiveShadow=true;G.scene.add(m);return m;}
// (the land between, every 100 m, in its own colours toned down to a map's; where the game's own squares stand it has a hole)
function ground(){const f=A.D.far,n=f.w*f.h,P=new Float32Array(n*3),a=new Float32Array(n*3),I=[],sand=hex('#b9ae93');for(let j=0;j<f.h;j++)for(let i=0;i<f.w;i++){const k=j*f.w+i;P[k*3]=f.x0+i*f.s;P[k*3+1]=f.Y[k]/10;P[k*3+2]=f.z0+j*f.s;for(let q=0;q<3;q++)a[k*3+q]=sand[q]/255*.62+(A.lin(f.M[k*3+q]/255)+A.lin(f.A[k*3+q]/255))*.19;}
  for(let j=0;j<f.h-1;j++)for(let i=0;i<f.w-1;i++){const x=f.x0+i*f.s+50,z=f.z0+j*f.s+50,c=A.cells.get(Math.floor(x/500)+'|'+Math.floor(z/500)),k=j*f.w+i;if(c?c.st===3||!A.owns(x,z):x<3400&&z<3100)continue;I.push(k,k+f.w,k+1,k+1,k+f.w,k+f.w+1);}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('color',new T.BufferAttribute(a,3));g.setIndex(I);g.computeVertexNormals();const m=new T.Mesh(g,mat);m.name='APMAPG';m.userData.noWait=true;m.matrixAutoUpdate=false;m.receiveShadow=true;G.scene.add(m);return m;}
M.open=()=>{if(!A.on||!A.D)return;M.load();M.on=true;if(!mat){mat=new T.MeshStandardMaterial({vertexColors:true,roughness:.92});mat.onBeforeCompile=sh=>{sh.uniforms.nK=G.NIGHT.U;sh.fragmentShader='uniform float nK;\n'+sh.fragmentShader.replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=vColor*vec3(1.,.82,.58)*nK*.2;');};mat.customProgramCacheKey=()=>'apmap';}
  was=[A.far,G.SKYL.land,G.SKYL.m].map(m=>m?m.visible:null);};
M.close=()=>{if(!M.on)return;M.on=false;if(land){G.scene.remove(land);land.geometry.dispose();land=null;}for(const [k,m] of M.m){if(!m)continue;if(G.MOBILE){G.scene.remove(m);m.geometry.dispose();M.m.delete(k);}else m.visible=false;}if(was)[A.far,G.SKYL.land,G.SKYL.m].forEach((m,i)=>{if(m&&was[i]!==null)m.visible=was[i];});was=null;};
// each frame of the big map: round (x, z), seen from d metres away
M.tick=(x,z,d)=>{if(!M.on)return;const R=d*2.1+900;const on=z>1600-R;if(G.SKYL.land)G.SKYL.land.visible=!on;if(G.SKYL.m)G.SKYL.m.visible=!on;if(land)land.visible=on;if(!on)return;if(!land)land=ground();if(A.far)A.far.visible=false;if(!M.J)return;
  const t0=performance.now(),L=[];for(const k in M.J.c){const [i,j]=k.split('_').map(Number),D=Math.hypot(i*500+250-x,j*500+250-z),m=M.m.get(k),c=A.cells.get(i+'|'+j);if(m)m.visible=D<R&&!(c&&c.st===3);if(m===undefined&&D<R)L.push([D,k]);}
  L.sort((a,b)=>a[0]-b[0]);for(const [,k] of L){M.m.set(k,square(M.J.c[k]));if(performance.now()-t0>M.ms)break;}M.left=L.length;};
// the small map's picture of a 250 m tile (m is already in metres)
M.tile=(m,x0,z0)=>{if(!M.J)return;const i0=Math.floor(x0/500),j0=Math.floor(z0/500),L=[];for(let i=i0-1;i<=i0+1;i++)for(let j=j0-1;j<=j0+1;j++){const c=M.J.c[i+'_'+j];if(c)L.push(c);}if(!L.length)return;
  const hit=(P,w)=>{let a=1e9,b=-1e9,c=1e9,d=-1e9;for(const p of P){a=Math.min(a,p[0]);b=Math.max(b,p[0]);c=Math.min(c,p[1]);d=Math.max(d,p[1]);}return b>x0-w&&a<x0+250+w&&d>z0-w&&c<z0+250+w;},path=R=>{m.beginPath();for(const r of R){r.forEach((p,k)=>k?m.lineTo(p[0],p[1]):m.moveTo(p[0],p[1]));m.closePath();}},
    col={field:'#d9d3a4',green:'#8fbf6a',water:'#3f97c4',shd:'#b9b6a6',apron:'#c2c1ba',taxi:'#a2a4a8',rwy:'#5d6066',lot:'#b4bfce',paint:'#ffffff'};
  for(const k of ORD)for(const c of L)for(const q of c.p)if(q[0]===k&&hit(q[1],0)){m.fillStyle=m.strokeStyle=col[k];m.lineWidth=.5;path(q.slice(1));m.fill('evenodd');m.stroke();}
  m.lineCap=m.lineJoin='round';for(const lv of [0,1])for(const cl of [3,2,1,0])for(const pass of [0,1])for(const c of L)for(const e of c.e)if(e.cl===cl&&(lv?e.lv>0:e.lv===0)&&hit(e.P,20)){m.strokeStyle=pass?cl<2?'#8d9096':'#9fa2a7':'#e9e4d8';m.lineWidth=e.w+(pass?0:2);m.beginPath();e.P.forEach((p,k)=>k?m.lineTo(p[0],p[1]):m.moveTo(p[0],p[1]));m.stroke();}
  m.strokeStyle='#b9b3a6';m.lineWidth=.6;for(const c of L)for(const q of c.h)if(hit(q[2],0)){m.fillStyle=q[0]===3?'#cfe6f3':'#f6f4ef';path(q.slice(2));m.fill('evenodd');m.stroke();}};
})();

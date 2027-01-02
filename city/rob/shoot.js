// What a shot does (off with ?rob=0): where it goes (the houses' outlines, the shops' furniture, cars, people, posts, the ground), its marks, flash, smoke,
// brass and sound. Nothing here looks at the scene's meshes: on a phone their points are gone once the graphics card has them.
(function(){'use strict';
const T=THREE;let E=null;const V=(x,y,z)=>new T.Vector3(x,y,z),rnd=(a,b)=>a+Math.random()*(b-a),clamp=(v,a,b)=>v<a?a:v>b?b:v;
// ---- where: O from, D the way (length 1), max metres; not: whom it passes through. {t, kind: wall glass car carglass person head ground post none, n, o}
const H={t:0,kind:'none',n:V(0,1,0),o:null,p:V()},_seen=new Set(),_o=V();
function slab(ox,dx,a,b,r){if(Math.abs(dx)<1e-9)return ox>a&&ox<b;let t0=(a-ox)/dx,t1=(b-ox)/dx,s=-1;if(t0>t1){const q=t0;t0=t1;t1=q;s=1;}if(t0>r.a){r.a=t0;r.s=s;r.ax=r.k;}if(t1<r.b)r.b=t1;return r.a<=r.b;}
const _r={a:0,b:0,s:0,k:0,ax:0};
function boxRay(O,D,x0,y0,z0,x1,y1,z1,t0,t1){const r=_r;r.a=t0;r.b=t1;r.ax=-1;r.k=0;if(!slab(O.x,D.x,x0,x1,r))return -1;r.k=1;if(!slab(O.y,D.y,y0,y1,r))return -1;r.k=2;if(!slab(O.z,D.z,z0,z1,r))return -1;return r.a;}
function ringRay(O,D,R,y0,y1,t0,best,hit){for(let k=0;k<R.length;k++){const a=R[k],c=R[(k+1)%R.length],ex=c[0]-a[0],ez=c[1]-a[1],den=D.x*ez-D.z*ex;if(Math.abs(den)<1e-9)continue;const qx=a[0]-O.x,qz=a[1]-O.z,t=(qx*ez-qz*ex)/den;if(t<t0||t>=best)continue;const u=(qx*D.z-qz*D.x)/den;if(u<0||u>1)continue;const y=O.y+D.y*t;if(y<y0||y>y1)continue;
    best=t;const L=Math.hypot(ex,ez);let nx=ez/L,nz=-ex/L;if(nx*D.x+nz*D.z>0){nx=-nx;nz=-nz;}hit(t,nx,nz);}return best;}
const CARH={bus:3.1,sherut:2.6,van:2.0,suv:1.75,cross:1.62,pickup:1.8};
function trace(O,D,max,o){o=o||{};const h=H;h.t=max;h.kind='none';h.o=null;h.zone='';const t0=o.t0||0,set=(t,k,nx,ny,nz,ob)=>{h.t=t;h.kind=k;h.n.set(nx,ny,nz);h.o=ob||null;};
  // the houses and the shops' walls, by the 32 m cells on the way
  _seen.clear();const L2=Math.hypot(D.x,D.z)||1e-6;{let x=O.x,z=O.z,i=Math.floor(x/32),j=Math.floor(z/32);const sx=D.x>0?1:-1,sz=D.z>0?1:-1;let tx=Math.abs(D.x)<1e-9?1e9:((i+(sx>0?1:0))*32-x)/D.x,tz=Math.abs(D.z)<1e-9?1e9:((j+(sz>0?1:0))*32-z)/D.z;const ax=Math.abs(32/(D.x||1e-9)),az=Math.abs(32/(D.z||1e-9));let t=0;
    for(let n=0;n<14&&t<h.t;n++){const l=E.TLVS.poly&&E.TLVS.poly.get(i+'|'+j);if(l)for(const B of l){if(B.off||_seen.has(B))continue;_seen.add(B);if(boxRay(O,D,B.x0,B.y0-0.2,B.z0,B.x1,B.h+0.1,B.z1,t0,h.t)<0)continue;
          const gl=!!B.door||B.glass;for(const R of B.rings)ringRay(O,D,R,B.y0-0.2,B.h+0.1,t0,h.t,(t,nx,nz)=>set(t,gl?'glass':'wall',nx,0,nz,B));}
      for(const s of E.solidsNear(i*32+16,j*32+16)){if(s.open||_seen.has(s))continue;_seen.add(s);const q=boxRay(O,D,s.x0,s.yMin===undefined?-1:s.yMin,s.z0,s.x1,s.h||(s.yMax===undefined?3:s.yMax),s.z1,t0,h.t);if(q>=0&&_r.ax>=0)set(q,'wall',_r.ax===0?_r.s:0,_r.ax===1?_r.s:0,_r.ax===2?_r.s:0,s);}
      if(tx<tz){t=tx;tx+=ax;i+=sx;}else{t=tz;tz+=az;j+=sz;}}}
  // a shop's furniture
  for(const S of E.TLVS.s3||[]){if(!S.solids||Math.hypot(S.x-O.x,S.z-O.z)>h.t+25)continue;for(const w of S.solids)if(w.ring)ringRay(O,D,w.ring,w.y0,w.y0+w.h,t0,h.t,(t,nx,nz)=>set(t,'wall',nx,0,nz,w));}
  // the cars: the body, and its upper half all glass
  for(const c of E.ALLCARS){if(c.hidden||c===o.car)continue;const dx=c.x-O.x,dz=c.z-O.z,al=(dx*D.x+dz*D.z)/L2,r=c.len/2+1;if(al<-r||al>h.t+r||Math.abs(dx*D.z-dz*D.x)/L2>r)continue;
    const s=Math.sin(c.a),k=Math.cos(c.a),y=c.y||0,ox=-dx*k+dz*s,oz=-dx*s-dz*k,ux=D.x*k-D.z*s,uz=D.x*s+D.z*k,top=CARH[c.kind]||1.45,big=top>2.3,lo=big?1.1:0.92,l=c.len/2;_o.set(ox,O.y-y,oz);const d={x:ux,y:D.y,z:uz};
    const put=(t,kd)=>{const nx=_r.ax===0?_r.s:0,ny=_r.ax===1?_r.s:0,nz=_r.ax===2?_r.s:0;set(t,kd,nx*k+nz*s,ny,-nx*s+nz*k,c);};
    let t=boxRay(_o,d,-c.hw,0.22,-l,c.hw,lo,l,t0,h.t);if(t>=0&&_r.ax>=0)put(t,'car');t=boxRay(_o,d,-c.hw*0.86,lo,big?-l:-l*0.62,c.hw*0.86,top,big?l:l*0.42,t0,h.t);if(t>=0&&_r.ax>=0)put(t,_r.ax===1?'car':'carglass');}
  // people: the legs and the trunk a post, the head a ball
  const man=(q,x,y,z)=>{const dx=x-O.x,dz=z-O.z,al=(dx*D.x+dz*D.z)/L2;if(al<0||al>h.t*L2+1)return;const c=Math.abs(dx*D.z-dz*D.x)/L2;if(c>0.5)return;const low=q.kn||q.mode==='knocked'?0.35:q.duck||q.crouch?1.15:1.78,t=(al-Math.sqrt(Math.max(0,0.06-c*c)))/L2;if(t<t0||t>=h.t)return;const yy=O.y+D.y*t-y;
      if(c<0.25&&yy>0.02&&yy<low-0.25||low<0.5&&c<0.45&&yy>-0.05&&yy<low)set(t,'person',-D.x,0,-D.z,q);else if(c<0.13&&yy>=low-0.27&&yy<low+0.02)set(t,'head',-D.x,0,-D.z,q);};
  if(!o.noPeople)for(const q of E.peds){if(q===o.not||q.mode==='ride'||q.hidden)continue;if(Math.abs(q.x-O.x)>h.t+1||Math.abs(q.z-O.z)>h.t+1)continue;if(GORE.on){const z=GORE.zone(q,O,D,t0,h.t);if(z&&z.t<h.t){set(z.t,z.z==='head'?'head':'person',-D.x,-D.y,-D.z,q);h.zone=z.z;h.side=z.s;h.bone=z.i;h.out=z.out;}else if(!z&&(q.kn||q.mode==='knocked')&&!q.pm)man(q,q.x,E.eY(q),q.z);continue;}man(q,q.x,E.eY(q),q.z);}
  if(o.player&&E.player!==o.not&&!E.player.car)man(E.player,E.player.x,E.player.y,E.player.z);
  if(E.MP.on&&!o.noPeople)for(const [,A] of E.MP.av)if(A.walker&&!A.carOn)man(A.walker,A.walker.x,E.eY(A.walker),A.walker.z);
  // posts, trunks
  if(!o.fast){const st=6;for(let t=0;t<Math.min(h.t,90);t+=st){for(const p of E.postsNear(O.x+D.x*t,O.z+D.z*t,O.y)){const dx=p.x-O.x,dz=p.z-O.z,al=(dx*D.x+dz*D.z)/L2,c=Math.abs(dx*D.z-dz*D.x)/L2;if(c>p.r||al<0)continue;const q=(al-Math.sqrt(p.r*p.r-c*c))/L2;if(q<t0||q>=h.t||O.y+D.y*q>5)continue;set(q,'post',-D.x/L2,0,-D.z/L2,p);}}}
  // the ground: where the line goes under it
  if(D.y<-0.002||O.y<0){let a=Math.max(0,t0),g=O.y+D.y*a-E.groundY(O.x+D.x*a,O.z+D.z*a,O.y+D.y*a);const st=Math.max(0.5,Math.min(4,h.t/40));if(g>=0)for(let t=a+st;t<h.t+st;t+=st){const q=Math.min(t,h.t),y=O.y+D.y*q,b=y-E.groundY(O.x+D.x*q,O.z+D.z*q,y+0.4);if(b<0){const u=q-st*(-b)/(g-b||1);set(Math.max(t0,Math.min(u,h.t)),'ground',0,1,0);break;}g=b;if(q===h.t)break;}}
  h.p.copy(O).addScaledVector(D,h.t);return h;}
// ---- the marks: one picture of four (plaster, metal, glass, tar), a plate each; on a car they go with it
const MARKS=90,DEC={m:null,a:[],i:0};
function markTex(){const c=document.createElement('canvas');c.width=256;c.height=256;const g=c.getContext('2d'),R=(a,b)=>a+Math.random()*(b-a);
  const blob=(x,y,r,n,j,f)=>{g.fillStyle=f;g.beginPath();for(let i=0;i<n;i++){const a=i/n*6.283,q=r*(1+R(-j,j));g.lineTo(x+Math.cos(a)*q,y+Math.sin(a)*q);}g.fill();};
  const grad=(x,y,r,a,b)=>{const q=g.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,a);q.addColorStop(1,b);g.fillStyle=q;g.fillRect(x-r,y-r,r*2,r*2);};
  // plaster: a pale chipped rim, the hole dark
  grad(64,64,56,'rgba(40,36,32,.55)','rgba(40,36,32,0)');blob(64,64,30,17,0.28,'rgba(214,206,192,.95)');blob(65,66,24,13,0.3,'rgba(160,150,136,.95)');blob(64,64,11,11,0.18,'#15120f');
  // metal: bare bright metal round a clean hole, the paint cracked off
  blob(192,64,24,15,0.2,'rgba(70,72,76,.9)');blob(192,64,19,13,0.14,'rgba(196,200,206,.98)');blob(191,65,13,12,0.1,'rgba(120,124,130,1)');blob(192,64,9,12,0.08,'#08090a');
  // glass: a hole with a white web
  g.strokeStyle='rgba(240,248,252,.85)';for(let i=0;i<15;i++){const a=i/15*6.283+R(-.15,.15);g.lineWidth=R(.8,2);g.beginPath();let x=64,y=192,q=8;g.moveTo(x+Math.cos(a)*q,y+Math.sin(a)*q);const l=R(34,60);while(q<l){q+=8;g.lineTo(x+Math.cos(a+R(-.07,.07))*q,y+Math.sin(a+R(-.07,.07))*q);}g.stroke();}
  for(const r of [15,25,38]){g.lineWidth=1;g.beginPath();for(let i=0;i<=15;i++){const a=i/15*6.283,q=r*R(.85,1.15);g.lineTo(64+Math.cos(a)*q,192+Math.sin(a)*q);}g.stroke();}grad(64,192,24,'rgba(245,250,252,.9)','rgba(245,250,252,0)');blob(64,192,7,10,.2,'rgba(12,16,18,.95)');
  // tar: a scrape and grey dust
  grad(192,192,46,'rgba(150,146,138,.6)','rgba(150,146,138,0)');blob(192,192,17,13,.35,'rgba(96,92,86,.95)');blob(192,192,10,11,.2,'#17161a');
  const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;t.anisotropy=4;return t;}
function decals(){if(DEC.m)return;const g=new T.PlaneGeometry(1,1),o=new Float32Array(MARKS*2);g.setAttribute('ro',new T.InstancedBufferAttribute(o,2));const m=new T.MeshStandardMaterial({map:markTex(),transparent:true,depthWrite:false,roughness:0.8,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-4});
  m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec2 ro;').replace('#include <uv_vertex>','#include <uv_vertex>\nvUv=uv*0.5+ro;');};m.customProgramCacheKey=()=>'robmark';
  const I=DEC.m=new T.InstancedMesh(g,m,MARKS);I.frustumCulled=false;I.count=0;I.receiveShadow=true;I.renderOrder=3;E.scene.add(I);}
const _m=new T.Matrix4(),_q=new T.Quaternion(),_q2=new T.Quaternion(),_z=V(0,0,1),_s=V(),_p=V(),_n=V(),UP=V(0,1,0);
function mark(h,size){decals();const kd={wall:0,post:0,glass:2,car:1,carglass:2,ground:3}[h.kind];if(kd===undefined)return;const i=DEC.i=(DEC.i+1)%MARKS;DEC.m.count=Math.max(DEC.m.count,i+1);const s=(kd===2?0.30:kd===1?0.075:0.11)*(size||1)*rnd(0.85,1.2);
  _q.setFromUnitVectors(_z,h.n).multiply(_q2.setFromAxisAngle(_z,rnd(0,6.28)));_p.copy(h.p).addScaledVector(h.n,0.012);DEC.m.geometry.attributes.ro.setXY(i,kd%2*0.5,kd<2?0.5:0);DEC.m.geometry.attributes.ro.needsUpdate=true;
  const c=/car/.test(h.kind)?h.o:null;DEC.a[i]=c?{c,l:V(_p.x-c.x,_p.y-(c.y||0),_p.z-c.z).applyAxisAngle(UP,-c.a),q:_q.clone().premultiply(_q2.setFromAxisAngle(UP,-c.a)),s}:null;DEC.m.setMatrixAt(i,_m.compose(_p,_q,_s.set(s,s,s)));DEC.m.instanceMatrix.needsUpdate=true;}
function marksTick(){if(!DEC.m)return;let ch=false;for(let i=0;i<DEC.a.length;i++){const d=DEC.a[i];if(!d||d.x===d.c.x&&d.z===d.c.z&&d.a===d.c.a&&!d.c.hidden)continue;const c=d.c;d.x=c.x;d.z=c.z;d.a=c.a;if(c.hidden||c.dead){DEC.a[i]=null;_s.set(0,0,0);}else _s.set(d.s,d.s,d.s);_q2.setFromAxisAngle(UP,c.a);DEC.m.setMatrixAt(i,_m.compose(_p.copy(d.l).applyQuaternion(_q2).add(_n.set(c.x,c.y||0,c.z)),_q.copy(_q2).multiply(d.q),_s));ch=true;}if(ch)DEC.m.instanceMatrix.needsUpdate=true;}
// ---- smoke, sparks, dust, fire and the flash: soft dots, in one draw. glow: added light (1) or a cover (0)
const N=420,PT={m:null,a:[],i:0,live:0};
function dots(){if(PT.m)return;const g=new T.BufferGeometry();for(const [k,n] of [['position',3],['col',4],['sz',2]])g.setAttribute(k,new T.BufferAttribute(new Float32Array(N*n),n).setUsage(T.DynamicDrawUsage));
  const m=new T.ShaderMaterial({uniforms:{h:{value:700}},transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,
    vertexShader:'attribute vec4 col;attribute vec2 sz;uniform float h;varying vec4 c;varying float k;void main(){c=col;k=sz.y;vec4 p=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*p;gl_PointSize=min(900.,sz.x*h*projectionMatrix[1][1]/max(.05,-p.z));}',
    fragmentShader:'varying vec4 c;varying float k;float n(vec2 p){return fract(sin(dot(floor(p),vec2(41.3,289.1))+k*7.)*43758.5);}float s(vec2 p){vec2 f=fract(p);f=f*f*(3.-2.*f);return mix(mix(n(p),n(p+vec2(1,0)),f.x),mix(n(p+vec2(0,1)),n(p+vec2(1,1)),f.x),f.y);}void main(){vec2 p=gl_PointCoord*2.-1.;float r=length(p),a=smoothstep(1.,.15,r);if(k>=1.||k<=-2.){a*=smoothstep(.15,.75,s(p*2.3+k)*.65+s(p*5.+k)*.35+(.35-r*.35));}a*=c.a;if(a<.004)discard;gl_FragColor=vec4(c.rgb*a,k<0.?(k<=-2.?a*.6:0.):a);}'});
  for(let i=0;i<N;i++)PT.a.push({t:0});PT.m=new T.Points(g,m);PT.m.frustumCulled=false;PT.m.renderOrder=9;PT.m.visible=false;E.scene.add(PT.m);}
// (k<0: light; 0..1: a plain soft dot; 1 and up: a torn puff)
function dot(x,y,z,o){dots();const p=PT.a[PT.i=(PT.i+1)%N];p.x=x;p.y=y;p.z=z;p.vx=o.vx||0;p.vy=o.vy||0;p.vz=o.vz||0;p.t=p.T=o.T||0.5;p.r=o.r;p.g=o.g;p.b=o.b;p.al=o.a===undefined?1:o.a;p.s0=o.s;p.s1=o.s1===undefined?o.s:o.s1;p.k=o.k||0;p.gr=o.gr||0;p.dr=o.dr===undefined?1.5:o.dr;p.inn=o.inn||0;return p;}
function dotsTick(dt){if(!PT.m)return;const g=PT.m.geometry,P=g.attributes.position,C=g.attributes.col,S=g.attributes.sz,dk=1-0.82*Math.max(0,E.NIGHT.n||0);let n=0;
  for(const p of PT.a){if(p.t<=0)continue;p.t-=dt;if(p.t<=0)continue;const d=Math.exp(-p.dr*dt);p.vx*=d;p.vz*=d;p.vy=p.vy*d-p.gr*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.z+=p.vz*dt;const u=1-p.t/p.T,l=p.k<0?1:dk,f=p.k<0?1-u*u:Math.min(1,p.inn?u/p.inn:1)*(1-u);
    P.setXYZ(n,p.x,p.y,p.z);C.setXYZW(n,p.r*l,p.g*l,p.b*l,p.al*f);S.setXY(n,p.s0+(p.s1-p.s0)*Math.sqrt(u),p.k);n++;}
  PT.m.visible=n>0;g.setDrawRange(0,n);if(n)P.needsUpdate=C.needsUpdate=S.needsUpdate=true;PT.m.material.uniforms.h.value=E.renderer.domElement.height/2;}
function flashAt(p,d,K){const s=K.pellets?0.85:K.long?0.6:0.5;dot(p.x+d.x*0.05,p.y+d.y*0.05,p.z+d.z*0.05,{T:0.05,s:0.5*s,r:1,g:0.62,b:0.22,a:0.85,k:-1});dot(p.x+d.x*0.07,p.y+d.y*0.07,p.z+d.z*0.07,{T:0.045,s:0.16*s,r:1,g:0.95,b:0.75,a:1,k:-1});
  for(let i=1;i<5;i++)dot(p.x+d.x*0.07*i*s,p.y+d.y*0.07*i*s,p.z+d.z*0.07*i*s,{T:0.04,s:(0.17-0.03*i)*s,r:1,g:0.75,b:0.35,a:0.9,k:-1});
  for(let i=0;i<(K.pellets?7:3);i++){const v=rnd(1,K.pellets?5:3);dot(p.x,p.y,p.z,{vx:d.x*v+rnd(-.3,.3),vy:d.y*v+rnd(-.1,.4),vz:d.z*v+rnd(-.3,.3),T:rnd(0.5,K.pellets?1.5:0.9),s:0.08,s1:rnd(0.35,0.6)*s,r:.62,g:.62,b:.64,a:K.pellets?0.32:0.17,k:1+Math.random()*50,dr:3.5,gr:-0.3});}}
function hitFx(h,D){const p=h.p,n=h.n,kd=h.kind;if(kd==='person'||kd==='head'){if(GORE.on&&GORE.mode==='off')return;for(let i=0;i<5;i++)dot(p.x,p.y,p.z,{vx:-D.x*rnd(.2,1.1)+rnd(-.5,.5),vy:rnd(-.2,.7),vz:-D.z*rnd(.2,1.1)+rnd(-.5,.5),T:rnd(.2,.4),s:.03,s1:.13,r:.30,g:.02,b:.02,a:.55,k:1+Math.random()*50,gr:3});return;}
  const metal=/^car$|post/.test(kd),gl=/glass/.test(kd);
  if(metal)for(let i=0;i<9;i++)dot(p.x,p.y,p.z,{vx:n.x*rnd(1,5)+rnd(-2.5,2.5),vy:n.y*rnd(1,5)+rnd(-1,3),vz:n.z*rnd(1,5)+rnd(-2.5,2.5),T:rnd(.12,.35),s:.022,r:1,g:.78,b:.4,k:-1,gr:9});
  if(gl)for(let i=0;i<12;i++)dot(p.x,p.y,p.z,{vx:n.x*rnd(.5,3)+rnd(-1,1),vy:rnd(-.3,1.6),vz:n.z*rnd(.5,3)+rnd(-1,1),T:rnd(.3,.7),s:.016,r:.85,g:.95,b:1,a:.9,gr:9});
  const c=kd==='ground'?[.55,.53,.49]:gl||metal?[.6,.6,.6]:[.80,.76,.69];for(let i=0;i<(metal||gl?2:6);i++){const v=rnd(.3,2.2);dot(p.x+n.x*.03,p.y+n.y*.03,p.z+n.z*.03,{vx:n.x*v+rnd(-.5,.5),vy:n.y*v+rnd(-.1,.6),vz:n.z*v+rnd(-.5,.5),T:rnd(.5,1.3),s:.06,s1:rnd(.25,.6),r:c[0],g:c[1],b:c[2],a:metal||gl?.16:.38,k:1+Math.random()*50,dr:3.5,gr:.2});}
  if(!metal&&!gl)for(let i=0;i<5;i++)dot(p.x,p.y,p.z,{vx:n.x*rnd(.5,3)+rnd(-1,1),vy:n.y*rnd(.5,3)+rnd(0,2),vz:n.z*rnd(.5,3)+rnd(-1,1),T:rnd(.3,.6),s:.018,r:c[0]*.8,g:c[1]*.8,b:c[2]*.8,gr:9});}
// ---- things that fall: the brass, the red shells, a dropped magazine
const FALL={k:{},a:[]};
function brass(kind){if(FALL.k[kind])return FALL.k[kind];const r=kind==='12'?0.0102:0.0052,l=kind==='12'?0.068:kind==='556'?0.045:0.019,g=new T.CylinderGeometry(r,r,l,10);if(kind==='556')for(let i=0,P=g.attributes.position;i<P.count;i++)if(P.getY(i)>0){P.setX(i,P.getX(i)*.66);P.setZ(i,P.getZ(i)*.66);}
  const c=kind==='12'?new Float32Array(g.attributes.position.count*3).map((v,i)=>[.42,.03,.025][i%3]):null;if(c)g.setAttribute('color',new T.BufferAttribute(c,3));const m=new T.InstancedMesh(g,new T.MeshStandardMaterial(kind==='12'?{vertexColors:true,roughness:.45}:{color:new T.Color(.72,.50,.19),metalness:1,roughness:.28}),24);m.frustumCulled=false;m.castShadow=true;m.count=0;E.scene.add(m);return FALL.k[kind]={m,i:0,r};}
function drop(o){o.w=V(rnd(-20,20),rnd(-20,20),rnd(-20,20));o.q=o.q||new T.Quaternion().setFromEuler(new T.Euler(rnd(0,6),rnd(0,6),0));o.t=o.T||7;FALL.a.push(o);}
function eject(p,R,U,D,kind,v){const K=brass(kind),i=K.i=(K.i+1)%24;K.m.count=Math.max(K.m.count,i+1);FALL.a=FALL.a.filter(o=>!(o.K===K&&o.i===i));const s=rnd(1.7,2.5);drop({K,i,r:K.r,p:p.clone(),v:R.clone().multiplyScalar(s).addScaledVector(U,rnd(1.1,1.9)).addScaledVector(D,rnd(-.7,.1)).add(v||_n.set(0,0,0)),snd:kind==='12'?'shell':'brass'});}
const _e=new T.Quaternion();
function fallTick(dt){for(let i=FALL.a.length-1;i>=0;i--){const o=FALL.a[i];o.t-=dt;if(!o.rest){o.v.y-=9.8*dt;o.p.addScaledVector(o.v,dt);const l=o.w.length();if(l>.01)o.q.premultiply(_e.setFromAxisAngle(_n.copy(o.w).divideScalar(l),l*dt));const g=E.groundY(o.p.x,o.p.z,o.p.y+.3)+o.r;
      if(o.p.y<g){o.p.y=g;if(o.v.y<-.5)ROB.snd(o.snd,o.p,Math.min(1,-o.v.y/4));o.v.y*=-.32;o.v.x*=.55;o.v.z*=.55;o.w.multiplyScalar(.5);if(Math.abs(o.v.y)<.35){o.rest=true;if(o.K){_n.set(0,1,0).applyQuaternion(o.q).setY(0);if(_n.lengthSq()<.01)_n.set(1,0,0);o.q.setFromUnitVectors(UP,_n.normalize());}}}}
    const end=o.t<=0;if(o.K){o.K.m.setMatrixAt(o.i,_m.compose(o.p,o.q,_s.set(1,1,1).multiplyScalar(end?0:1)));o.K.m.instanceMatrix.needsUpdate=true;}else{o.m.position.copy(o.p);o.m.quaternion.copy(o.q);if(end)E.scene.remove(o.m);}
    if(end)FALL.a.splice(i,1);else if(o.rest&&o.K&&!o.set)o.set=true;}}
function dropMesh(mesh,p,q,v){const m=new T.Mesh(mesh.geometry,mesh.material);m.castShadow=true;E.scene.add(m);drop({m,r:.014,p:p.clone(),q:q.clone(),v,snd:'mag',T:9});FALL.a[FALL.a.length-1].w.multiplyScalar(.2);}
// ---- the sounds: each gun's made once into a buffer (the crack, the blast, the body of it, the metal), played with the echoes of the houses round it
const SB={};
function shotBuf(A,k){if(SB[k])return SB[k];const C={pistol:[.34,1500,.05,150,.07,.9],smg:[.26,1900,.035,170,.05,.8],rifle:[.5,1150,.075,105,.1,1.15],shotgun:[.75,620,.12,68,.16,1.3]}[k],sr=A.sampleRate,n=Math.floor(sr*C[0]),b=A.createBuffer(1,n,sr),d=b.getChannelData(0);let l1=0,l2=0,l3=0,h=0,pv=0;const a=1-Math.exp(-6.283*C[1]/sr),c=1-Math.exp(-6.283*260/sr);
  for(let i=0;i<n;i++){const t=i/sr,w=Math.random()*2-1;l1+=(w-l1)*a;l2+=(l1-l2)*a;l3+=(w-l3)*c;h=w-pv;pv=w;const at=Math.min(1,t/.0004);let v=h*.5*Math.exp(-t/.0022)+l2*3.4*Math.exp(-t/C[2])+Math.sin(6.283*C[3]*t*(1+.9*Math.exp(-t*40)))*1.1*Math.exp(-t/C[4])+l3*2.4*Math.exp(-t/(C[0]*.28))*.5;
    if(k!=='shotgun'&&t>.03)v+=(Math.sin(t*6.283*3100)+Math.sin(t*6.283*4370))*.035*Math.exp(-(t-.03)/.018);d[i]=Math.tanh(v*1.7*C[5])*at*(1-i/n);}
  return SB[k]=b;}
const _d4=[V(1,0,0),V(-1,0,0),V(0,0,1),V(0,0,-1),V(.7,0,.7),V(-.7,0,-.7)];
function play(A,b,t,v,f,P,rate){const s=A.createBufferSource(),g=A.createGain();s.buffer=b;s.playbackRate.value=rate||1;g.gain.value=v;let o=s;if(f){const q=A.createBiquadFilter();q.type='lowpass';q.frequency.value=f;s.connect(q);o=q;}o.connect(g);g.connect(P||A.destination);s.start(t);return s;}
function shotSound(k,p,own){const A=E.AC();if(!A)return;const b=shotBuf(A,k),t=A.currentTime,d=E.camera.position.distanceTo(p),v=(own?.55:.6/(1+d*.035)),r=rnd(.97,1.03);if(d>260)return;let P=null;if(!own){P=E.panner();E.setPos(P,p.x,p.y,p.z);setTimeout(()=>P.disconnect(),2600);}
  play(A,b,t+d/343*(own?0:1),v,own?0:Math.max(900,9000-d*45),P,r);
  // (the houses round: each way the sound goes there and back)
  const in_=!!E.tlvShop3At(p.x,p.z,p.y);if(in_){for(let i=1;i<5;i++)play(A,b,t+.011*i+rnd(0,.006),v*.34/i,3200/i,null,r);return;}
  for(const q of _d4){const h=trace(p,q,90,{noPeople:true,fast:true});if(h.kind!=='wall'&&h.kind!=='glass')continue;const L=h.t;if(L<2)continue;play(A,b,t+L*2/343+d/343,v*.42*Math.exp(-L/38),Math.max(500,2600-L*24),null,r*.985);}
  play(A,b,t+.28+rnd(0,.08),v*.07,420,null,.72);play(A,b,t+.5+rnd(0,.1),v*.035,300,null,.6);}
function click(A,f,v,T0,at,P){const n=Math.floor(A.sampleRate*.05);if(!SB.n){SB.n=A.createBuffer(1,n,A.sampleRate);const d=SB.n.getChannelData(0);for(let i=0;i<n;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/n,4);}const s=A.createBufferSource(),q=A.createBiquadFilter(),g=A.createGain();s.buffer=SB.n;q.type='bandpass';q.frequency.value=f;q.Q.value=3;g.gain.value=v;s.connect(q);q.connect(g);g.connect(P||A.destination);s.start(A.currentTime+at);}
function snd(n,p,v){const A=E.AC();if(!A)return;const d=p?E.camera.position.distanceTo(p):0;if(d>28)return;v=(v===undefined?1:v)*(1-d/30);const ring=(f,g,l,at)=>{const o=A.createOscillator(),q=A.createGain(),t=A.currentTime+(at||0);o.frequency.value=f*rnd(.95,1.05);q.gain.setValueAtTime(g,t);q.gain.exponentialRampToValueAtTime(.0003,t+l);o.connect(q);q.connect(A.destination);o.start(t);o.stop(t+l);};
  if(n==='brass'){ring(4700,.018*v,.09);ring(7100,.012*v,.06);}else if(n==='shell'){click(A,1300,.13*v,0,0);}else if(n==='mag'){click(A,900,.35*v,0,0);click(A,2600,.12*v,0,.01);}
  else if(n==='magin'){click(A,1500,.6*v,0,0);click(A,3200,.4*v,0,.03);}else if(n==='magout'){click(A,2300,.4*v,0,0);}else if(n==='rack'){click(A,2100,.55*v,0,0);click(A,1300,.7*v,0,.09);click(A,3600,.35*v,0,.1);}
  else if(n==='pump'){click(A,1100,.9*v,0,0);click(A,2400,.45*v,0,.02);click(A,900,1*v,0,.16);click(A,2900,.5*v,0,.17);}else if(n==='dry'){click(A,3000,.35*v,0,0);}else if(n==='insert'){click(A,1700,.5*v,0,0);click(A,800,.35*v,0,.04);}
  else if(n==='hit'){click(A,2400,.16*v,0,0);}else if(n==='metal'){ring(1900,.03*v,.12);click(A,2800,.4*v,0,0);}else if(n==='glass'){for(let i=0;i<5;i++)ring(rnd(3500,8000),.018*v,rnd(.05,.2),i*.02);click(A,5200,.4*v,0,0);}else if(n==='wall'){click(A,1100,.4*v,0,0);}else if(n==='draw'){click(A,700,.25*v,0,0);click(A,2200,.16*v,0,.07);}}
window.ROBS={init(e){E=e;},trace,mark,dot,flashAt,hitFx,eject,dropMesh,shotSound,snd,play,shotBuf,tick(dt){dotsTick(dt);fallTick(dt);marksTick();},PT,DEC};
})();

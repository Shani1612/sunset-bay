// What bullets do to people: where on the body they hit, the wound there, the blood, a limb that comes off, and the fall. The bodies' physics is the game's own
// (Doll in index.html); the numbers are in damage.js; what was decided and why: DAMAGE_LOG.md.
(function(){'use strict';
const T=THREE,V=(x,y,z)=>new T.Vector3(x,y,z),rnd=(a,b)=>a+Math.random()*(b-a),clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t,sm=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
const LS='sb-gore',UP=V(0,1,0);let E=null,frame=0,now=0,M=0;const _fn={},D=n=>_fn[n]||(_fn[n]=E.dev(n)),C=window.DMG;
const G=window.GORE={on:!/[?&]gore=0/.test(location.search),mode:'full',init,zone,hit,flush,pose,tick,wear,unwear,splat,cut,gone:drop,clear,dash,told,dead,panic,pace,fingers,caps,stat:{},bodies:[],parts:[]};
try{const m=localStorage.getItem(LS);if(/^(full|nocut|off)$/.test(m))G.mode=m;}catch(e){}
G.set=m=>{G.mode=m;try{localStorage.setItem(LS,m);}catch(e){}};
const most=k=>C.most[k][M],blood=()=>G.mode!=='off';
// ---- 1. where a bullet meets a body: capsules on the bones. The bones' numbers are the game's (FBN): 0 pelvis, 1-3 the spine, 4 neck, 5 head, then each
// side's shoulder blade, arm, forearm, hand (6-9, 14-17), thigh, shin, foot, toes (10-13, 18-21)
const ZB={head:[3,3],neck:[3,3],chest:[2,2],belly:[1,1],pelvis:[0,0],arm:[4,6],fore:[5,7],hand:[5,7],thigh:[8,10],calf:[9,11],foot:[12,13]};      // (the doll's body of each: left, right)
const LIMB={fingers:3,hand:2,fore:1,arm:0,foot:2,calf:1,thigh:0};
function build(P){const k=Math.hypot(P[33]-P[30],P[34]-P[31],P[35]-P[32])/.415,A=i=>[P[i*3],P[i*3+1],P[i*3+2]],mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t),add=(a,x,y,z)=>[a[0]+x,a[1]+y,a[2]+z],L=[],put=(z,s,i,a,b,r)=>L.push({z,s,i,a,b,r});
  const nk=A(4),hd=A(5),sh=A(7),hp=A(10),w=sh[0];
  put('head',0,5,add(hd,0,.056*k,.022*k),add(hd,0,.128*k,.012*k),.087*k);put('neck',0,4,add(nk,0,-.045*k,.005),add(hd,0,.02*k,0),.064*k);
  put('chest',0,3,[-w*.5,sh[1]+.005*k,sh[2]-.01],[w*.5,sh[1]+.005*k,sh[2]-.01],.062*k);put('chest',0,3,[-w*.36,sh[1]-.075*k,sh[2]],[w*.36,sh[1]-.075*k,sh[2]],.118*k);put('chest',0,3,[-w*.27,sh[1]-.2*k,sh[2]+.015],[w*.27,sh[1]-.2*k,sh[2]+.015],.118*k);
  const wy=hp[1]+.045*k,cy=sh[1]-.2*k;put('belly',0,1,[-w*.28,lerp(wy,cy,.52),sh[2]+.02],[w*.28,lerp(wy,cy,.52),sh[2]+.02],.118*k);put('pelvis',0,0,[-hp[0]*.72,wy-.02*k,hp[2]],[hp[0]*.72,wy-.02*k,hp[2]],.128*k);
  for(const s of [0,1]){const u=A(s?15:7),l=A(s?16:8),h=A(s?17:9),t=A(s?18:10),c=A(s?19:11),f=A(s?20:12),o=A(s?21:13),ab=s?14:6,hb=s?18:10;
    put('arm',s,ab+1,u,mix(u,l,.97),.062*k);put('fore',s,ab+2,mix(l,h,.03),mix(l,h,.93),.046*k);const e=h.map((v,i)=>v+(v-l[i])/Math.hypot(h[0]-l[0],h[1]-l[1],h[2]-l[2])*.135*k);put('hand',s,ab+3,mix(h,e,.15),e,.042*k);
    put('thigh',s,hb,mix(t,c,.06),mix(t,c,.95),.083*k);put('calf',s,hb+1,mix(t,c,1),mix(c,f,.88),.06*k);put('foot',s,hb+2,add(f,0,-.015*k,-.02*k),mix(f,o,1.25),.045*k);}
  return L;}
// (standing with no skeleton of his own: the far crowd)
const STDP=[0,.95,0, 0,1.05,0, 0,1.15,0, 0,1.28,0, 0,1.46,0, 0,1.53,.01, .06,1.42,0, .18,1.4,0, .22,1.13,-.02, .24,.9,.06, .1,.92,0, .11,.5,.01, .11,.09,0, .12,.03,.13, -.06,1.42,0, -.18,1.4,0, -.22,1.13,-.02, -.24,.9,.06, -.1,.92,0, -.11,.5,.01, -.11,.09,0, -.12,.03,.13];let STDC=null;
const qv=(Q,i,x,y,z,o)=>{const a=Q[i],b=Q[i+1],c=Q[i+2],w=Q[i+3],u=2*(b*z-c*y),v=2*(c*x-a*z),t=2*(a*y-b*x);o[0]=x+w*u+b*t-c*v;o[1]=y+w*v+c*u-a*t;o[2]=z+w*t+a*v-b*u;return o;},qi=(Q,i,x,y,z,o)=>{const a=-Q[i],b=-Q[i+1],c=-Q[i+2],w=Q[i+3],u=2*(b*z-c*y),v=2*(c*x-a*z),t=2*(a*y-b*x);o[0]=x+w*u+b*t-c*v;o[1]=y+w*v+c*u-a*t;o[2]=z+w*t+a*v-b*u;return o;};
const rigNow=q=>{const r=D('eRig')(q);if(!r)return null;if(r.gf!==frame||r.gq!==q){D('fkNow')(r,q);r.gf=frame;r.gq=q;}if(!r.gz){r.gz=build(r.P);const o=[0,0,0];for(const c of r.gz){const i=c.i;c.la=qi(r.R,i*4,c.a[0]-r.P[i*3],c.a[1]-r.P[i*3+1],c.a[2]-r.P[i*3+2],o).slice();c.lb=qi(r.R,i*4,c.b[0]-r.P[i*3],c.b[1]-r.P[i*3+1],c.b[2]-r.P[i*3+2],o).slice();}}return r;};
const _a=[0,0,0],_b=[0,0,0],Z={t:0,z:'',s:0,i:0,out:0};
// a ray (o, d of length 1) and a capsule: where in, where out
function ray(ox,oy,oz,dx,dy,dz,A,B,r,R){const bx=B[0]-A[0],by=B[1]-A[1],bz=B[2]-A[2],ax=ox-A[0],ay=oy-A[1],az=oz-A[2],bb=bx*bx+by*by+bz*bz,bd=bx*dx+by*dy+bz*dz,ba=bx*ax+by*ay+bz*az,da=dx*ax+dy*ay+dz*az,aa=ax*ax+ay*ay+az*az;let t0=1e9,t1=-1e9;const tk=t=>{if(t<t0)t0=t;if(t>t1)t1=t;};
  const a=bb-bd*bd;if(a>1e-9){const b=bb*da-ba*bd,c=bb*aa-ba*ba-r*r*bb,h=b*b-a*c;if(h<0)return false;const s=Math.sqrt(h);for(const t of [(-b-s)/a,(-b+s)/a]){const y=ba+t*bd;if(y>0&&y<bb)tk(t);}}
  for(const P of [A,B]){const px=ox-P[0],py=oy-P[1],pz=oz-P[2],b=dx*px+dy*py+dz*pz,h=b*b-(px*px+py*py+pz*pz)+r*r;if(h<0)continue;const s=Math.sqrt(h);for(const t of [-b-s,-b+s]){const y=ba+t*bd;if(P===A?y<=0:y>=bb)tk(t);}}
  if(t1<t0)return false;R.a=t0;R.b=t1;return true;}
const _R={a:0,b:0};
// {t, z the part, s the side (0 left, 1 right), i its bone, out: where the line leaves him} or null. The place of his bones is the one last drawn
function zone(q,O,W,t0,max){const x=q.x-O.x,z=q.z-O.z,y0=E.eY(q),l2=W.x*W.x+W.z*W.z,al=l2>1e-6?(x*W.x+z*W.z)/l2:0,cx=x-W.x*al,cz=z-W.z*al,lie=q.kn||q.mode==='knocked';if(l2>1e-6&&(cx*cx+cz*cz>(lie?4:1)||al<-1.5||al>max+2))return null;
  const r=rigNow(q),s=Math.sin(-q.a),c=Math.cos(-q.a),ox=-x*c-z*s,oz=x*s-z*c,oy=O.y-y0,dx=W.x*c+W.z*s,dz=-W.x*s+W.z*c,dy=W.y;let L=r?r.gz:STDC||(STDC=build(STDP)),best=null,bt=max,out=-1;if(!r&&lie)return null;const X=r&&r.X,Q=r&&r.W,cuts=q.gr&&q.gr.cuts;
  for(const k of L){if(cuts&&gone(cuts,k))continue;let A=k.a,B=k.b;if(r){const i=k.i;qv(Q,i*4,k.la[0],k.la[1],k.la[2],_a);qv(Q,i*4,k.lb[0],k.lb[1],k.lb[2],_b);for(let n=0;n<3;n++){_a[n]+=X[i*3+n];_b[n]+=X[i*3+n];}A=_a;B=_b;}
    if(!ray(ox,oy,oz,dx,dy,dz,A,B,k.r,_R))continue;if(_R.b<t0)continue;const t=Math.max(t0,_R.a);if(t<bt){bt=t;best=k;}k.o=_R.b;k.f=frame;k.in=t;}
  if(!best)return null;out=best.o;const body=!LIMB.hasOwnProperty(best.z);if(body)for(const k of L)if(k.f===frame&&!LIMB.hasOwnProperty(k.z)&&k.in<bt+.25&&k.o>out&&k.in>=bt-.001)out=k.o;for(const k of L)k.f=-1;
  Z.t=bt;Z.z=best.z;Z.s=best.s;Z.i=best.i;Z.out=out;return Z;}
function gone(cuts,k){if(!LIMB.hasOwnProperty(k.z))return false;const leg=/thigh|calf|foot/.test(k.z);for(const c of cuts)if(c.s===k.s&&c.leg===leg&&(LIMB[k.z]>c.lv||LIMB[k.z]===c.lv&&c.lv===2))return true;return false;}
// (for the test page and the checks: the capsules in the world)
function caps(q){const r=rigNow(q);if(!r)return[];const y0=E.eY(q),s=Math.sin(q.a),c=Math.cos(q.a);return r.gz.map(k=>{const f=l=>{const o=qv(r.W,k.i*4,l[0],l[1],l[2],[0,0,0]);for(let n=0;n<3;n++)o[n]+=r.X[k.i*3+n];return V(q.x+o[0]*c+o[2]*s,y0+o[1],q.z-o[0]*s+o[2]*c);};return {z:k.z,s:k.s,a:f(k.la),b:f(k.lb),r:k.r};});}
// a place in the world as a place on him at rest (metres, where the wounds are kept), and a way
function toRest(r,q,i,p,o){const y0=E.eY(q),s=Math.sin(q.a),c=Math.cos(q.a),x=p.x-q.x,z=p.z-q.z,X=r.X;qi(r.W,i*4,x*c-z*s-X[i*3],p.y-y0-X[i*3+1],x*s+z*c-X[i*3+2],_a);qv(r.R,i*4,_a[0],_a[1],_a[2],_b);return o.set(_b[0]+r.P[i*3],_b[1]+r.P[i*3+1],_b[2]+r.P[i*3+2]);}
function wayRest(r,q,i,d,o){const s=Math.sin(q.a),c=Math.cos(q.a);qi(r.W,i*4,d.x*c-d.z*s,d.y,d.x*s+d.z*c,_a);qv(r.R,i*4,_a[0],_a[1],_a[2],_b);return o.set(_b[0],_b[1],_b[2]).normalize();}
// ---- 2. the wounds on him: his own material, a copy of what he wears with the holes, the blood that soaks from them and the limbs that are gone
const NOISE=`float gH(vec3 p){p=fract(p*vec3(.1031,.11369,.13787));p+=dot(p,p.yxz+19.19);return fract((p.x+p.y)*p.z);}
float gn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(gH(i),gH(i+vec3(1,0,0)),f.x),mix(gH(i+vec3(0,1,0)),gH(i+vec3(1,1,0)),f.x),f.y),mix(mix(gH(i+vec3(0,0,1)),gH(i+vec3(1,0,1)),f.x),mix(gH(i+vec3(0,1,1)),gH(i+vec3(1,1,1)),f.x),f.y),f.z);}
`;
const CUTS=`for(int i=0;i<4;i++){if(gE[i].w<=0.)continue;vec3 q=vRest-gC[i].xyz;float u=dot(q,gE[i].xyz),r=dot(vLimb,gF[i]),j=(gn(vRest*95.)-.5)*.014+(gn(vRest*31.)-.5)*.030;bool on=u>j&&r>.5;if(i==0&&gInv>.5)on=!on;if(on)discard;if(r>.35)gEdge=max(gEdge,1.-smoothstep(.0,.085,abs(u-j)+.03*gn(vRest*48.)));}`;
const PARS=n=>`#define NW ${n}
uniform vec4 gW[NW];uniform vec4 gD[NW];uniform vec4 gC[4];uniform vec4 gE[4];uniform vec4 gF[4];uniform float gInv,gFade,gSkinA;varying vec3 vRest;varying vec4 vLimb;
`+NOISE;
const LOOK=`{float gEdge=0.;${CUTS}
if(gFade<1.&&gH(vec3(gl_FragCoord.xy,1.))>gFade)discard;
float n1=gn(vRest*62.),n2=gn(vRest*190.),n3=gn(vRest*21.),gk=0.,hol=0.,raw=0.,sk=GSKIN;
for(int i=0;i<NW;i++){vec4 w=gW[i];if(w.w<=0.)continue;vec4 e=gD[i];vec3 d=vRest-w.xyz;float a=dot(d,e.xyz);if(abs(a)>.095)continue;vec3 c=d-a*e.xyz;float r=length(c)*(1.+(n2-.5)*.8);
 hol=max(hol,1.-smoothstep(w.w*.7,w.w*1.05,r));raw=max(raw,1.-smoothstep(w.w*1.05,w.w*2.1,r));
 vec3 s=c;if(sk>.5){s.y*=c.y<0.?.22:1.7;s.xz*=1.9+1.2*n1;}else s.y*=c.y<0.?.62:1.12;
 float q=length(s)*(1.+(n1-.5)*.75+(n3-.5)*.9+(n2-.5)*.22);gk=max(gk,1.-smoothstep(e.w*.74,e.w,q));}
gk=max(gk,gEdge);raw=max(raw,gEdge*.55);
float gl=dot(diffuseColor.rgb,vec3(.33));vec3 bl=mix(vec3(.105,.0045,.0035),vec3(.045,.0025,.002),n1);
diffuseColor.rgb=mix(diffuseColor.rgb,mix(bl,bl*(.4+gl*1.5),.5),gk*(.82+.16*n3));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.15,.012,.010)*(.5+n2),raw*.9);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.010,.0012,.0012),hol);
roughnessFactor=mix(roughnessFactor,sk>.5?.22:.42,max(gk*.9,raw));roughnessFactor=mix(roughnessFactor,.8,hol);}
`;
const MATS=new Map();      // (the kinds of copies made, for their shaders to be ready before the first shot)
function coat(o,U,still){const m=o.clone();m.extensions=o.extensions;m.name='gore_'+o.name;if(still){m.skinning=false;m.morphTargets=false;m.morphNormals=false;}const pp=/^PP_/.test(o.name),n=most('wounds'),f0=o.onBeforeCompile,k0=o.customProgramCacheKey;
  m.onBeforeCompile=(sh,re)=>{f0.call(o,sh,re);Object.assign(sh.uniforms,U);sh.vertexShader='uniform mat4 gX;varying vec3 vRest;attribute vec4 aLimb;varying vec4 vLimb;'+(still?'attribute vec3 aRest;':'')+'\n'+sh.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvRest=(gX*vec4('+(still?'aRest':'position')+',1.0)).xyz;vLimb=aLimb;');
    const a=sh.fragmentShader;sh.fragmentShader=PARS(n)+a.replace('#include <metalnessmap_fragment>',LOOK.replace('GSKIN',pp?'ppSkin':'gSkinA')+'#include <metalnessmap_fragment>');if(a.indexOf('#include <metalnessmap_fragment>')<0)console.warn('gore: the material changed',o.name);};
  m.customProgramCacheKey=()=>'gore'+(G.v||'')+(still?'S':'')+n+'|'+k0.call(o);return m;}
function depthOf(U,still){const m=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,skinning:!still});m.onBeforeCompile=sh=>{Object.assign(sh.uniforms,U);sh.vertexShader='uniform mat4 gX;varying vec3 vRest;attribute vec4 aLimb;varying vec4 vLimb;'+(still?'attribute vec3 aRest;':'')+'\n'+sh.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvRest=(gX*vec4('+(still?'aRest':'position')+',1.0)).xyz;vLimb=aLimb;');
    sh.fragmentShader=PARS(1)+sh.fragmentShader.replace('#include <clipping_planes_fragment>','#include <clipping_planes_fragment>\n{float gEdge=0.;'+CUTS+'}');};m.customProgramCacheKey=()=>'goreD'+(G.v||'')+(still?'S':'');return m;}
const unis=()=>{const n=most('wounds');return {gX:{value:new T.Matrix4()},gW:{value:[...Array(n)].map(()=>new T.Vector4(0,0,0,0))},gD:{value:[...Array(n)].map(()=>new T.Vector4(0,0,0,0))},gC:{value:[0,0,0,0].map(()=>new T.Vector4(0,0,0,0))},gE:{value:[0,0,0,0].map(()=>new T.Vector4(0,0,0,0))},gF:{value:[0,0,0,0].map(()=>new T.Vector4(0,0,0,0))},gInv:{value:0},gFade:{value:1},gSkinA:{value:0}};};
const state=q=>q.gr||(q.gr={w:[],wi:0,cuts:[],part:{},U:null,limp:-1,cl:null,t:now,on:false});
const _m=new T.Matrix4(),_m2=new T.Matrix4(),_m3=new T.Matrix4(),_q=new T.Quaternion(),_q2=new T.Quaternion(),_v=V(),_w=V(),_u=V(),_s=V(),_z=V(0,0,1);
// from a vertex as it is in the file to his rest pose in metres (the same sum rigOf makes)
function restOf(r,sk,out){const B=r.B,bi=i=>sk.boneInverses[sk.bones.indexOf(B[i])],a=_m.copy(bi(7)).invert(),b=_m2.copy(bi(15)).invert(),l=Math.hypot(a.elements[12]-b.elements[12],a.elements[13]-b.elements[13],a.elements[14]-b.elements[14]);const P=r.P,k=Math.hypot(P[21]-P[45],P[22]-P[46],P[23]-P[47])/l;
  // (the bone's own scale in the file)
  const e=_m3.copy(bi(0)).invert().elements,s0=Math.hypot(e[0],e[1],e[2]);return out.compose(_v.set(P[0],P[1],P[2]),_q.set(r.R[0],r.R[1],r.R[2],r.R[3]),_s.setScalar(k*s0)).multiply(bi(0));}
const skins=p=>{const L=[];p.root.traverse(m=>{if(m.isSkinnedMesh&&m.material&&!Array.isArray(m.material))L.push(m);});return L;};
function wear(q){const S=q.gr,e=q.pm,p=e?e.p:null;if(!S||!p||p.gore===S)return;if(p.gore)unwear(p);const r=D('rigOf')(p);if(!r)return;const L=skins(p);if(!L.length)return;if(!S.U)S.U=unis();restOf(r,L[0].skeleton,S.U.gX.value);S.X=S.U.gX.value;const K=new Map();p.gsv=[];p.gore=S;
  for(const m of L){p.gsv.push([m,m.material,m.customDepthMaterial,m.layers.mask]);let c=K.get(m.material);if(!c)K.set(m.material,c=coat(m.material,S.U));m.material=c;}S.mats=[...K.values()];if(S.cuts.length){for(const m of L){limbs(r,m);shade(S,m);}for(const c of S.cuts)capOn(q,S,c);}}
// (how much of each point is of each limb, by its bones: left arm, right arm, left leg, right leg; kept with the geometry, for a cut takes no more than the limb)
function limbs(r,m){const G=m.geometry;if(G.attributes.aLimb)return;const B=m.skeleton.bones,of=B.map(()=>-1);[7,15,10,18].forEach((i,k)=>r.B[i].traverse(b=>{const j=B.indexOf(b);if(j>=0)of[j]=k;}));const I=G.attributes.skinIndex,W=G.attributes.skinWeight,n=I.count,o=new Uint8Array(n*4),f=W.normalized?1/(W.array instanceof Uint8Array?255:65535):1;
  for(let i=0;i<n;i++){const t=[0,0,0,0];let s=0;for(let h=0;h<4;h++){const w=W.array[i*4+h]*f;s+=w;const k=of[I.array[i*4+h]];if(k>=0)t[k]+=w;}for(let k=0;k<4;k++)o[i*4+k]=Math.round(t[k]/(s||1)*255);}G.setAttribute('aLimb',new T.BufferAttribute(o,4,true));}
function shade(S,m){m.customDepthMaterial=S.dm||(S.dm=depthOf(S.U));m.layers.disable(6);}      // (the near people's own shadow picture knows nothing of cuts)
function unwear(p){const S=p.gore;if(!S)return;p.gore=null;for(const [m,a,d,l] of p.gsv){m.material=a;m.customDepthMaterial=d;m.layers.mask=l;}p.gsv=null;for(const m of S.mats||[])m.dispose();S.mats=null;for(const c of S.cuts)if(c.cap&&c.cap.parent)c.cap.parent.remove(c.cap);}
function wound(q,S,i,p,d,size,soak,t){const r=rigNow(q);if(!r)return;const a=toRest(r,q,i,p,V()),b=wayRest(r,q,i,d,V()),n=most('wounds');
  // (shot after shot in one place: one bigger wound)
  for(const w of S.w)if(w.p.distanceTo(a)<.034+w.r&&w.d.dot(b)>.3){w.p.lerp(a,.35);w.r=Math.min(.055,Math.hypot(w.r,size)*1.06);w.s=Math.min(.24,Math.hypot(w.s,soak*.8));return w;}
  const w={p:a,d:b,r:size,s:soak,t:now,i};if(S.w.length<n)S.w.push(w);else{S.w[S.wi]=w;S.wi=(S.wi+1)%n;}return w;}
function paint(S){const U=S.U;if(!U)return;const A=U.gW.value,B=U.gD.value;S.w.forEach((w,i)=>{A[i].set(w.p.x,w.p.y,w.p.z,w.r);B[i].set(w.d.x,w.d.y,w.d.z,w.s*(.28+.72*(1-Math.exp(-(now-w.t)/4.5))));});U.gFade.value=S.fade===undefined?1:S.fade;}
// ---- 3. a shot's bullets, kept till the whole shot is known
const PEND=[];
function hit(h,d,K,by,dist){const g=C.guns[K.k]||C.other;PEND.push({q:h.o,p:h.p.clone(),d:d.clone(),z:h.zone||'chest',s:h.side||0,i:h.bone||0,dist:dist===undefined?h.t:dist,deep:h.out>h.t?h.out-h.t:0,g,K,by});}
function flush(){if(!PEND.length)return null;const L=PEND.splice(0),Q=new Map();for(const h of L){if(!Q.has(h.q))Q.set(h.q,[]);Q.get(h.q).push(h);}let got=null;for(const [q,H] of Q){const r=shot(q,H);if(r&&got!=='kill')got=r;}return got;}
const fall=(d,a,b,m)=>lerp(1,m,clamp((d-a)/(b-a),0,1));
function near(q){if(!q.pm&&q.ped&&!q.puppet!==null){q.dc=Math.hypot(q.x-E.camera.position.x,q.z-E.camera.position.z);if(q.dc<95)try{D('takeModel')(q);if(q.pm){const P=D('placePed');P(q,0);}}catch(e){console.warn('gore: a model',e);}}}
function shot(q,H){if(!q)return null;const by=H[0].by,me=by===E.player,g=H[0].g,far=H[0].dist;let dmg=0,push=0,best=null,bd=-1;const d=V(),tear={};
  for(const h of H){const z=C.zones[h.z]||C.zones.chest,m=g.dmg*fall(h.dist,g.near,g.far,g.min)*z.mul;h.m=m;dmg+=m;push+=g.push*fall(h.dist,g.pNear,g.pFar,g.pMin);d.add(h.d);if(m>bd){bd=m;best=h;}}d.normalize();push=Math.min(C.pushMax,push);
  const S=state(q);S.last=now;S.gun=H[0].K.k;G.last=H;near(q);wear(q);const r=rigNow(q);
  // the wounds and the blood
  if(blood()){let n=0;for(const h of H){const i=h.i;if(r){const k=1+.5*Math.random();wound(q,S,i,h.p,h.d,g.hole*k,(LIMB.hasOwnProperty(h.z)?.042:.072)*(.7+g.blood/12)*rnd(.8,1.25));if(h.deep>.02&&h.deep<.6&&Math.random()<g.exit){const o=h.p.clone().addScaledVector(h.d,h.deep);h.o=o;wound(q,S,i,o,h.d,g.out*k,.085*(.7+g.blood/12)*rnd(.8,1.25));}}
      if(n++<5)spray(h.o||h.p,h.d,g,!!h.o,h.z==='head'||h.z==='neck'?1.6:1);}}
  sound(H,q);
  // what comes off
  const torn=[];if(G.mode==='full'&&r){for(const h of H){const z=C.zones[h.z],t=g.tear*clamp((g.tFar-h.dist)/(g.tFar-g.tNear||1),0,1);if(!z.tear||t<=0)continue;const k=h.z+h.s;if(!tear[k]){const o=S.part[k];tear[k]={z:h.z,s:h.s,h,v:o&&now-o.t<.45?o.v:0};}tear[k].v+=t;}
    for(const k in tear){const c=tear[k],z=C.zones[c.z];S.part[k]={v:c.v,t:now};if(c.v>=z.tear)torn.push([c.z,c]);else if(z.fingers&&c.v>=z.fingers)torn.push(['fingers',c]);}}
  const host=!(q.puppet&&me);if(torn.length){torn.sort((a,b)=>LIMB[a[0]]-LIMB[b[0]]);for(const [k,c] of torn)if(!S.cuts.some(x=>x.s===c.s&&x.leg===/thigh|calf|foot/.test(k)&&x.lv<=LIMB[k])){if(cut(q,k,c.s,c.h.d,push,c.h.p)){if(k!=='fingers'&&k!=='hand')dmg+=200;else S.bleed=Math.min(S.bleed||99,k==='hand'?rnd(4,7):rnd(12,20));}}}
  const cop=q.cop||/^p_pol/.test(q.look&&q.look.tid||'');
  if(q.remote)return null;if(me&&ROBM.ped(q,Math.min(dmg,160),d,[H[0].K.k,best.z,best.s,Math.round(best.dist),H.length])){ROB.crime(cop?'cop':'shot',q.x,q.z);return 'hit';}if(q.puppet)return null;
  if(q.shotDead||S.dead){nudge(q,H,g,push);return 'hit';}
  if(me)ROB.crime(q.cop?'cop':'shot',q.x,q.z);if(ROB.onHurt&&q.hp-dmg>0&&ROB.onHurt(q,dmg,d,by))return 'hit';E.hurt(q,me?E.player:null,dmg);
  if(q.hp<=0){die(q,H,d,push,best);if(me)ROB.crime(q.cop?'copkill':'kill',q.x,q.z);return 'kill';}
  for(const h of H){const k=h.z+h.s;S.lim=S.lim||{};S.lim[k]=(S.lim[k]||0)+h.m/(C.zones[h.z].mul||1);}
  feel(q,H,d,push,best);return 'hit';}
// (a guest's shot, told to the host; and one who died of something else: a blast)
function told(q,d,by,a){if(!Array.isArray(a)||!Object.prototype.hasOwnProperty.call(C.guns,a[0])||!Object.prototype.hasOwnProperty.call(C.zones,a[1]))return false;const s=a[2]?1:0,n=clamp(a[4]|0,1,9),dist=clamp(+a[3]||0,0,120),c=caps(q).find(c=>c.z===a[1]&&(c.s===s||!LIMB.hasOwnProperty(c.z))),p=c?c.a.clone().lerp(c.b,.5):V(q.x,E.eY(q)+1.1,q.z),i=ZI[a[1]]+(LIMB.hasOwnProperty(a[1])&&s?8:0);d=d.clone().normalize();
  shot(q,[...Array(n)].map(()=>({q,p:p.clone().addScaledVector(d,-.05).add(_v.set(rnd(-.04,.04),rnd(-.05,.05),rnd(-.04,.04))),d,z:a[1],s,i,dist,deep:.12,g:C.guns[a[0]],K:{k:a[0],pellets:n>1?n:0},by})));return true;}
const ZI={head:5,neck:4,chest:3,belly:1,pelvis:0,arm:7,fore:8,hand:9,thigh:10,calf:11,foot:12};
function dead(q,d,dmg){const h={q,p:V(q.x,E.eY(q)+1,q.z),d:d.clone(),z:'belly',s:0,i:1,dist:1,g:C.other,K:{k:''},by:null};state(q).last=now;near(q);wear(q);die(q,[h],h.d,clamp(dmg/45,.4,3),h);}
// ---- 4. hit, and alive
const isLeg=z=>/thigh|calf|foot/.test(z),isArm=z=>/^(arm|fore|hand)$/.test(z);
// (the wounds he walks on with, by where they are: how fast he can still go, how far he is bent over, and to which side)
function ache(S,b){const A=S.ac=S.ac||{pace:9,bend:0,lean:0,legs:[0,0],k:rnd(.9,1.12)};for(const k in S.lim||{}){const z=k.slice(0,-1),s=+k.slice(-1),o=C.after[z];if(!o||S.lim[k]<9&&z!==b.z)continue;A.pace=Math.min(A.pace,o.pace);A.bend=Math.max(A.bend,o.bend||0);if(o.lean&&Math.abs(A.lean)<o.lean)A.lean=(s?1:-1)*o.lean;if(isLeg(z))A.legs[s]=1;}if(A.legs[0]&&A.legs[1])A.pace=C.legs;}
function pace(q,v){const S=q.gr,A=S&&S.ac;return A&&!S.dead?Math.min(v,A.pace*A.k):v;}
function feel(q,H,d,push,b){const S=q.gr,F=E.fst(q),cop=!!q.cop,leg=isLeg(b.z),J=14+push*26,r=rigNow(q),K=C.zones[b.z];if(leg){S.limp=b.s;S.limpZ=b.z;S.limpT=now;}ache(S,b);S.on=true;if(!cop)S.cl={S,q,z:b.z,s:b.s,i:b.i,t:now,T:C.after[b.z]&&C.after[b.z].hold?1e9:2.4,p:null};
  if(r&&S.cl){const L=E.eY(q),s=Math.sin(q.a),c=Math.cos(q.a),x=b.p.x-q.x,z=b.p.z-q.z;S.cl.p=qi(r.W,b.i*4,x*c-z*s-r.X[b.i*3],b.p.y-L-r.X[b.i*3+1],x*s+z*c-r.X[b.i*3+2],[0,0,0]);}
  if(q.mode!=='knocked'){
    const down=push>1.5||leg&&S.lim[b.z+b.s]>K.hp||leg&&push>.7&&Math.random()<.5||S.cuts.some(c=>c.leg);
    if(down){if(room(q)&&E.letGo(q))shape(q,H,d,push*.8,b,false);E.goDown(q,null,S.ac.legs[0]&&S.ac.legs[1]?rnd(7,11):rnd(2.6,4.5),{x:d.x*push,z:d.z*push});}
    else{D('react')(q,b.by===q?null:b.by||E.player,{part:leg?'leg':isArm(b.z)?'arms':'belly',x:0,stag:.10+push*.22,dmg:10},leg?'leg':isArm(b.z)?'arms':'belly',J,d.x,d.y*.4,d.z,d.x,d.z);q.turnA=undefined;
      const B=F.doll,i=ZB[b.z][b.s];if(B){if(isArm(b.z)||b.z==='chest'){const sh=b.z==='chest'?2:i;B.push(sh,d.x*J*.55,d.y*J*.3,d.z*J*.55,b.p.x,b.p.y,b.p.z);}else B.push(i,d.x*J*.4,0,d.z*J*.4,b.p.x,b.p.y,b.p.z);}}
    q.fleeAfter=true;E.flee(q,q.x-d.x*4,q.z-d.z*4,rnd(12,20));if(q.mode==='path'&&q.path.length)D('awayFrom')(q,q.x-d.x*4,q.z-d.z*4);}
  else if(F.doll)nudge(q,H,b.g,push*.6);
  }
// (after the other poses, each frame: a limp, and the good hand on the wound)
const _to=V(),_po=V(),_A=V(),_H=V();
function pose(r,p,e,L,h,dt){const S=e.gr;if(!S||e.kn||S.dead)return;const F=e.F,sp=e.speed||0;S.dt=dt;
  if(S.limp>=0){const s=S.limp,a=s?18:10,b=s?10:18;E.rigFK(r,L,h);const X=r.X,mine=X[a*3+7],other=X[b*3+7],st=sm(-.02,.07,other-mine)*clamp(sp/.8,0,1);S.st=(S.st||0)+(st-(S.st||0))*Math.min(1,dt*14);const w=S.st,g=s?-1:1,f=[X[a*3+6],X[a*3+7],X[a*3+8]],o=[X[b*3+6],X[b*3+7],X[b*3+8]];
    const T0=(i,x,y,z,an)=>{const l=Math.hypot(x,y,z);_ax[0]=x/l*Math.sin(an/2);_ax[1]=y/l*Math.sin(an/2);_ax[2]=z/l*Math.sin(an/2);_ax[3]=Math.cos(an/2);E.worldTurn(r,L,i,_ax);E.rigFK(r,L,h);};
    // (the hurt leg bears him only for a moment: the hips drop, the body goes over it and up again; standing, it hardly touches)
    const Z=S.limpZ,th=Z==='thigh',ft=Z==='foot',sw=(1-w)*clamp(sp/.6,0,1);
    h[1]-=(th?.085:ft?.05:.07)*w+.015;T0(1,0,0,1,-g*(th?.27:.20)*w);T0(3,0,0,1,g*.07*w);T0(1,1,0,0,(th?.15:.09)+.10*w);const z=f[2]*(1-(th?.5:.42)*clamp(sp,0,1)),lo=Math.min(f[1],o[1]);
    // (a thigh: the leg is stiff, dragged along the ground and round; a foot: put down for a moment only, held up after; a shin: between the two)
    const y=sp<.25?f[1]+(ft?.07:.045):th?lo+(f[1]-lo)*.3+.01:ft?f[1]+.05*sw:f[1];E.legTo(r,L,h,a,f[0]-g*(th?.07*sw:-.01),y,sp<.25?f[2]+.05:z);E.rigFK(r,L,h);E.legTo(r,L,h,b,o[0],o[1],o[2]);E.rigFK(r,L,h);}
  // (bent over a wound of the trunk, to its side, more with each step; a breath when he stands)
  const A=S.ac;if(A&&(A.bend||A.lean)){S.bd=(S.bd||0)+(1-(S.bd||0))*Math.min(1,dt*3.5);E.rigFK(r,L,h);const k=S.bd*(1+.10*Math.sin(now*(sp>.3?7:2.6)));for(const i of [1,2,3]){_ax[0]=Math.sin(A.bend*k/6);_ax[1]=0;_ax[2]=Math.sin(A.lean*k/6);_ax[3]=Math.sqrt(1-_ax[0]*_ax[0]-_ax[2]*_ax[2]);E.worldTurn(r,L,i,_ax);E.rigFK(r,L,h);}}
  const c=S.cl;S.gw=0;if(c){const t=now-c.t,w=sm(.18,.5,t)*(1-sm(c.T-.7,c.T,t));if(t>c.T){S.cl=null;if(S.limp<0&&!S.cuts.length&&!S.ac)S.on=false;}
    if(w>.01&&c.p&&!(e.gun&&e.gun.G)&&!isLow(c.z)){E.rigFK(r,L,h);const cutOff=s=>S.cuts.some(k=>k.s===s&&!k.leg&&k.k!=='fingers'),arm=isArm(c.z);
      // (a hurt arm is held in: its hand lies on the belly)
      if(arm&&!cutOff(c.s)){const g=c.s?-1:1;place(r,_to.set(r.X[3]+g*.03,lerp(r.X[4],r.X[10],.45),r.X[5]+.3),V(g*.1,0,1),k=>!LIMB.hasOwnProperty(k.z),c,'own');hold1(r,p,L,h,c.s,c.own,c,'hw',w,S);}
      qv(r.W,c.i*4,c.p[0],c.p[1],c.p[2],_a);_to.set(_a[0]+r.X[c.i*3],_a[1]+r.X[c.i*3+1],_a[2]+r.X[c.i*3+2]);const i=c.i*3,n=_w.set(_to.x-r.X[i],0,_to.z-r.X[i+2]);if(arm||c.z==='thigh')n.set(c.s?-.35:.35,arm?.25:0,1);if(n.lengthSq()<1e-5)n.set(0,0,1);n.normalize();
      // (one behind him he can't press: the hand goes round to the side and the front of the same height)
      if(n.z<.45){n.z=.45;const l=Math.sqrt((1-.2025)/Math.max(1e-6,n.x*n.x+n.y*n.y));if(l<1e3){n.x*=l;n.y*=l;}n.normalize();}
      if(c.z==='neck'){const g=_to.x>=r.X[12]?1:-1;n.set(g*.75,0,.66).normalize();_to.set(r.X[12]+g*.045,lerp(r.X[13],r.X[16],.12),lerp(r.X[14],r.X[17],.4)+.04);}
      if(c.z==='arm')_to.lerp(_c1.set(r.X[i+3],r.X[i+4],r.X[i+5]),.35);
      // (out of the arm's reach: as near to it as he gets)
      if(c.z==='thigh'){const a=(c.s?15:7)*3,X=r.X,R=Math.hypot(X[a+3]-X[a],X[a+4]-X[a+1],X[a+5]-X[a+2])+Math.hypot(X[a+6]-X[a+3],X[a+7]-X[a+4],X[a+8]-X[a+5])+.03,j=i;for(let k=0;k<12&&Math.hypot(_to.x-X[a],_to.y-X[a+1],_to.z+.09-X[a+2])>R;k++){_to.x+=(X[j]-_to.x)*.1;_to.y+=(X[j+1]-_to.y)*.1;_to.z+=(X[j+2]-_to.z)*.1;}}
      place(r,_to,n.clone(),arm||c.z==='thigh'?k=>k.z===c.z&&k.s===c.s:c.z==='neck'?k=>k.z==='neck'||k.z==='chest':k=>!LIMB.hasOwnProperty(k.z)&&k.z!=='head',c,'at');
      if(c.hs===undefined)c.hs=arm?1-c.s:c.z==='thigh'?c.s:score(r,p,0,c.at,_sc)<=score(r,p,1,c.at,_sc)?0:1;if(!cutOff(c.hs)){hold1(r,p,L,h,c.hs,c.at,c,'gw',w,S);S.gw=w;S.gs=c.hs;S.gk=arm?GK[0]:c.z==='thigh'||c.z==='neck'?GK[1]:GK[2];}}}}
// ---- a hand laid on a place of the body: the palm flat on the skin or the cloth, never in it, the wrist straight, the elbow clear of the body
const GK=G.gk=[.42,0,-.2];
const isLow=z=>z==='calf'||z==='foot',_sc={},_hq2=new T.Quaternion(),_c1=V(),_c2=V(),_c3=V(),_c4=V(),_c5=V(),_c6=V();
// the capsules where the bones are now, in the model's own space
function capsM(r){for(const k of r.gz){const i=k.i;k.ma=k.ma||V();k.mb=k.mb||V();for(const [l,m] of [[k.la,k.ma],[k.lb,k.mb]]){qv(r.W,i*4,l[0],l[1],l[2],_a);m.set(_a[0]+r.X[i*3],_a[1]+r.X[i*3+1],_a[2]+r.X[i*3+2]);}}return r.gz;}
// how far from the nearest of them (below zero: inside), and the way out of it
function away(L,f,P,N){let d=9;for(const k of L){if(!f(k))continue;_c5.copy(k.mb).sub(k.ma);_c6.copy(P).sub(k.ma);const t=clamp(_c6.dot(_c5)/(_c5.lengthSq()||1e-9),0,1);_c6.addScaledVector(_c5,-t);const l=_c6.length()-k.r;if(l<d){d=l;away.k=k;if(N)N.copy(_c6).normalize();}}return d;}
// where on him: from outside towards the wound along n until the capsules are met, then out to the real surface there (looked up once in the mesh)
function place(r,P,n,f,c,key){const L=capsM(r),o=c[key]=c[key]||{C:V(),N:V(),off:null,round:c.z==='neck',z:c.z};let m=null,bd=9;for(const k of L)if(f(k)){_c5.copy(k.mb).sub(k.ma);const t=clamp(_c6.copy(P).sub(k.ma).dot(_c5)/(_c5.lengthSq()||1e-9),0,1);_c6.copy(k.ma).addScaledVector(_c5,t);const l=_c6.distanceTo(P)-k.r;if(l<bd){bd=l;m=_c4.copy(_c6);}}if(!m)return;
  o.C.copy(P).addScaledVector(n,.35);for(let i=0;i<24;i++){const d=away(L,f,o.C,o.N);if(d<.002)break;o.C.addScaledVector(n,-d);}const k=away.k;if(o.off===null)o.off=c.z==='neck'&&key==='at'?.012:skinOff(r,c,k,o.C,o.N);o.C.addScaledVector(o.N,o.off);}
// (how far the cloth stands out from the capsule there, over a palm's breadth)
function skinOff(r,c,k,C,N){const S=c.S,p=c.q.pm&&c.q.pm.p;let best=-1;const top=k.z==='thigh'?.12:.07,i=k.i,f=(v,way,o)=>{qi(r.W,i*4,v.x-(way?0:r.X[i*3]),v.y-(way?0:r.X[i*3+1]),v.z-(way?0:r.X[i*3+2]),_a);qv(r.R,i*4,_a[0],_a[1],_a[2],_b);return o.set(_b[0]+(way?0:r.P[i*3]),_b[1]+(way?0:r.P[i*3+1]),_b[2]+(way?0:r.P[i*3+2]));},c0=f(C,false,_c1),n0=f(N,true,_c2).normalize();
  try{for(const m of skins(p)){const G=m.geometry,P=G.attributes.position;if(!m.visible||!P||!P.array)continue;limbs(r,m);const A=G.attributes.aLimb.array,li=LIMB.hasOwnProperty(k.z)?(isLeg(k.z)?2+k.s:k.s):-1;for(let j=0;j<P.count;j++){const o=j*4;if(li<0?A[o]>90||A[o+1]>90||A[o+2]>200||A[o+3]>200:A[o+li]<128)continue;_c3.fromBufferAttribute(P,j).applyMatrix4(S.X).sub(c0);const d=_c3.dot(n0);if(d<-.06||d>top||d<=best)continue;if(_c3.addScaledVector(n0,-d).lengthSq()<.0016)best=d;}break;}}catch(e){console.warn('gore: the surface',e);}
  return best>-1?clamp(best,-.03,top-.01):.012;}
// the way an arm can reach it: for each turn of the elbow, how bent the wrist is and how deep the arm goes into the body; the best turn, the fingers' way, the wrist
function arm1(r,H,s,o,ph,R){const c_z=o.z;const a=(s?15:7)*3,X=r.X,g=s?-1:1,S=_c1.set(X[a],X[a+1],X[a+2]),l1=Math.hypot(X[a+3]-X[a],X[a+4]-X[a+1],X[a+5]-X[a+2]),l2=Math.hypot(X[a+6]-X[a+3],X[a+7]-X[a+4],X[a+8]-X[a+5]);R.H=R.H||V();R.W=R.W||V();R.E=R.E||V();R.P=R.P||V();R.H.copy(o.C).sub(S).addScaledVector(o.N,-R.H.dot(o.N));R.H.addScaledVector(o.N,-R.H.dot(o.N)).normalize();
  for(let n=0;n<4;n++){R.W.copy(o.C).addScaledVector(o.N,THICK+(c_z==='thigh'?.016:.004)).addScaledVector(R.H,-H.len*.80);const d=_c2.copy(R.W).sub(S),L0=d.length(),L=clamp(L0,Math.abs(l1-l2)+.02,(l1+l2)*.995);d.normalize();R.far=Math.max(0,L0-L);_c3.set(g*.75,-.65,.12);_c3.addScaledVector(d,-_c3.dot(d)).normalize();_c4.crossVectors(d,_c3);R.P.copy(_c3).multiplyScalar(Math.cos(ph)).addScaledVector(_c4,Math.sin(ph));const c=clamp((l1*l1+L*L-l2*l2)/(2*l1*L),-1,1);R.E.copy(S).addScaledVector(d,l1*c).addScaledVector(R.P,l1*Math.sqrt(1-c*c));
    _c3.copy(R.W).sub(R.E).normalize();R.bend=Math.acos(clamp(_c3.dot(R.H),-1,1));if(n<3){_c4.copy(_c3).addScaledVector(o.N,-_c3.dot(o.N));if(_c4.lengthSq()>.02)R.H.lerp(_c4.normalize(),.8);if(o.round){R.H.y=Math.min(R.H.y,.42);R.H.addScaledVector(o.N,-R.H.dot(o.N));}R.H.normalize();}}
  return R;}
const THICK=.035;
function score(r,p,s,o,R){const H=ROBH.handOf(r,p,s);if(!H)return 99;let best=1e9,bp=0;const body=k=>!LIMB.hasOwnProperty(k.z);for(let i=-9;i<=9;i++){const ph=i*.17;arm1(r,H,s,o,ph,R);let in_=0;for(const t of [0,.3,.6,.9]){const d=away(r.gz,body,_c4.copy(R.E).lerp(R.W,t),null)-(t>.8?.022:.04);if(d<0)in_+=d*d*900;}const q=R.bend*R.bend*1.6+in_+ph*ph*.12+Math.max(0,R.E.y-r.X[(s?15:7)*3+1]+.15)*5+R.far*R.far*200;if(q<best){best=q;bp=ph;}}R.ph=bp;return best;}
function hold1(r,p,L,h,s,o,c,key,w,S){const H=ROBH.handOf(r,p,s);if(!H||!o)return;capsM(r);const k=key+'p',R=c[key]=c[key]||{};score(r,p,s,o,_sc);c[k]=c[k]===undefined?_sc.ph:c[k]+(_sc.ph-c[k])*Math.min(1,(S.dt||.016)*6);arm1(r,H,s,o,c[k],R);
  // (the palm faces into the body: the first finger's side follows from the fingers' way and the palm's)
  _A.crossVectors(R.H,_c1.copy(o.N).negate()).multiplyScalar(H.sg);ROBH.handQ(H,R.H,_A,_q);ROBH.armTo(r,L,h,s?15:7,R.W,R.P,_hq2.copy(_q),w);E.rigFK(r,L,h);}
// the fingers of the hand that holds: round a limb, or nearly flat
function fingers(r,e){const S=e.gr,sd=S.gs?'_R':'_L';if(!r.fist)for(const f of r.fin)f.o.copy(f.b.quaternion);r.fist=1;for(const f of r.fin)if(f.b.name.endsWith(sd))f.b.quaternion.slerp(f.q,S.gk*S.gw);}
const _ax=[0,0,0,1];
// ---- 5. the fall
// (a body more than there may be: the oldest goes, one out of sight before one in sight)
function room(q){const B=G.bodies,max=most('bodies');while(B.length>=max){let k=-1;for(let i=0;i<B.length;i++)if(B[i]!==q&&!seen(B[i])){k=i;break;}if(k<0)k=B[0]===q?1:0;if(k>=B.length)break;drop(B[k]);}return true;}
const seen=q=>{const c=E.camera,x=q.x-c.position.x,z=q.z-c.position.z,d=Math.hypot(x,z);if(d<4)return true;c.getWorldDirection(_u);return d<60&&(x*_u.x+z*_u.z)/d>.35;};
function drop(q){const i=G.bodies.indexOf(q);if(i>=0)G.bodies.splice(i,1);if(E.peds.includes(q)){q.gone=true;E.removePed(q);}if(q.F&&q.F.doll)D('dollOff')(q);}
function die(q,H,d,push,b){const S=q.gr,F=E.fst(q);q.shotDead=true;q.hp=0;S.dead=true;S.deadT=now;S.on=false;S.cl=null;S.bleed=0;q.fellBy=null;room(q);if(!G.bodies.includes(q))G.bodies.push(q);
  if(q.mode==='knocked'){if(q.kn){q.kn.lie=1e9;if(q.kn.ph==='up'){q.kn=null;q.mode='loop';}}if(F.doll&&q.kn){F.doll.limp=F.doll.dead=true;nudge(q,H,b.g,push);return;}}
  q.vx=Math.sin(q.a)*(q.speed||0);q.vz=Math.cos(q.a)*(q.speed||0);const ok=E.letGo(q);q.vx=q.vz=0;if(ok)shape(q,H,d,push,b,true);E.goDown(q,null,1e9,{x:d.x*push*1.3,z:d.z*push*1.3});if(q.kn)q.kn.dead=true;
  }
// how the body is thrown: the whole of it by the shot's push, more the higher it is (he goes over his own feet), the part that was hit most
function shape(q,H,d,push,b,dead){const B=q.F.doll,x=B.x,v=B.v,g0=E.groundY(q.x,q.z,E.eY(q)),head=b.z==='head'||b.z==='neck',leg=isLeg(b.z),n=14;const front=Math.cos(Math.atan2(-d.x,-d.z)-q.a)>0,big=sm(.9,2.2,push);
  B.goal(false,head&&front);B.soft=head?0:.10+.16*(1-big);B.limp=head&&dead;B.dead=dead;q.gr.fallT=now;
  for(let i=0;i<n;i++){const f=clamp((x[i*3+1]-g0)/1.3,0,1.15),k=push*(.25+.85*f);v[i*3]+=d.x*k;v[i*3+2]+=d.z*k;v[i*3+1]+=big*.55*(i<4?1:.6)-(i<4?.25*(1-big):0);}
  // (a shot in the head: all of him lets go at once and he comes down where he stands; in the leg: it is swept from under him)
  if(head)for(let i=0;i<n;i++){v[i*3]*=i===3?1:.55;v[i*3+2]*=i===3?1:.55;v[i*3+1]-=.3;}
  if(leg){const L=b.s?[10,11,13]:[8,9,12];for(const i of L){v[i*3]+=d.x*(1.6+push*1.5);v[i*3+2]+=d.z*(1.6+push*1.5);v[i*3+1]+=.3;}for(let i=0;i<8;i++){v[i*3]-=d.x*push*.35;v[i*3+2]-=d.z*push*.35;}}
  else{const k=Math.random()<.5?8:10;for(const i of [k,k+1]){v[i*3]+=Math.sin(q.a)*rnd(.3,1);v[i*3+2]+=Math.cos(q.a)*rnd(.3,1);}}
  for(const h of H){const i=ZB[h.z][h.s],J=(h.g.push*fall(h.dist,h.g.pNear,h.g.pFar,h.g.pMin))*(i>=4?5:i===3?4.2:15);B.push(i,h.d.x*J,h.d.y*J*.5,h.d.z*J,h.p.x,h.p.y,h.p.z);}
  // (spun by a shot on one side)
  const s=Math.sin(q.a),c=Math.cos(q.a),sx=(b.p.x-q.x)*c-(b.p.z-q.z)*s,sp=clamp(sx*9,-1.4,1.4)*push*(front?1:-1);for(const i of [0,1,2])B.w[i*3+1]+=sp;cutsToDoll(q);}
// a body that lies, shot again: only what was hit moves
function nudge(q,H,g,push){const B=q.F&&q.F.doll;if(!B)return;B.asleep=false;B.still=0;if(B.lay)B.lay=Math.min(B.lay,.9);B.damp=Math.min(B.damp,3);for(const h of H){const i=ZB[h.z][h.s],J=h.g.push*fall(h.dist,h.g.pNear,h.g.pFar,h.g.pMin)*(i>=4?4:i===3?4:11);B.push(i,h.d.x*J,Math.max(0,h.d.y*J*.4)+J*.10,h.d.z*J,h.p.x,h.p.y,h.p.z);}}
// ---- 6. a limb off: cut at a place along its bone; what is beyond it is drawn no more on him, and falls by itself
const _P=V(),_D=V();
function where(r,k,s){const P=i=>V(r.P[i*3],r.P[i*3+1],r.P[i*3+2]),u=s?15:7,t=s?18:10,z=r.leg/.9;let a,b,f,i,len,R;
  if(k==='fingers'||k==='hand'){a=P(u+1);b=P(u+2);_D.copy(b).sub(a).normalize();i=u+2;_P.copy(b).addScaledVector(_D,(k==='hand'?-.012:.088)*z);return {i:k==='hand'?u+1:i,p:_P.clone(),d:_D.clone(),len:.22*z,R:.11*z,real:k};}
  if(k==='foot'){a=P(t+1);b=P(t+2);_D.copy(b).sub(a).normalize();return {i:t+1,p:b.clone().addScaledVector(_D,-.055*z),d:_D.clone(),len:.19*z,R:.25*z};}
  const [x,y,q,Rr]=k==='fore'?[u+1,u+2,.34,.15]:k==='arm'?[u,u+1,.5,.17]:k==='calf'?[t+1,t+2,.3,.17]:[t,t+1,.5,.19];a=P(x);b=P(y);_D.copy(b).sub(a);const l=_D.length();_D.divideScalar(l);return {i:x,p:a.clone().addScaledVector(_D,l*q),d:_D.clone(),len:(k==='fore'?.52:k==='arm'?.72:k==='calf'?.62:1.0)*z,R:Rr*z};}
function cut(q,k,s,d,push,at){const S=state(q);near(q);wear(q);const p=q.pm&&q.pm.p,r=p&&rigNow(q);if(!r||!S.U||!S.mats)return false;const leg=/thigh|calf|foot/.test(k),L=skins(p).filter(m=>{for(let o=m;o&&o!==p.g;o=o.parent)if(!o.visible)return false;return true;});if(L.some(m=>!m.geometry.attributes.position.array))return false;
  const W=where(r,k,s),c={k,s,leg,lv:LIMB[k],i:W.i,p:W.p,d:W.d,len:W.len,R:W.R,t:now,sp:0,seed:Math.random()};p.g.updateMatrixWorld(true);for(const m of L)m.skeleton.update();for(const m of skins(p))limbs(r,m);
  const old=S.cuts.filter(x=>x.s===s&&x.leg===leg),keep=S.cuts.filter(x=>!old.includes(x));c.size=girth(L,S,c);
  if(G.parts.length>=most('parts'))rid(G.parts[0]);const part=piece(q,S,c,L,old,d,push,r,at);
  for(const x of old)if(x.cap&&x.cap.parent)x.cap.parent.remove(x.cap);S.cuts=[...keep,c];cutUni(S.U,S.cuts);for(const m of skins(p))shade(S,m);capOn(q,S,c);if(!S.dead)S.on=true;cutsToDoll(q);G.stat.cut=(G.stat.cut||0)+1;
  if(part&&blood()){spray(part.at,d,C.guns.rifle,true,1.8);}return true;}
function cutUni(U,L){const A=U.gC.value,B=U.gE.value,F=U.gF.value;for(let i=0;i<4;i++){const c=L[i];if(c){A[i].set(c.p.x,c.p.y,c.p.z,c.len);B[i].set(c.d.x,c.d.y,c.d.z,c.R);F[i].set(0,0,0,0);F[i].setComponent(c.leg?2+c.s:c.s,1);}else B[i].w=0;}}
// how thick he is there, his clothes with him: the two ways across
function girth(L,S,c){const X=S.X,a=V(Math.abs(c.d.y)>.9?1:0,Math.abs(c.d.y)>.9?0:1,0),x=a.addScaledVector(c.d,-a.dot(c.d)).normalize(),y=V().crossVectors(c.d,x),A=[],B=[];for(const m of L){const P=m.geometry.attributes.position;for(let i=0;i<P.count;i++){_v.fromBufferAttribute(P,i).applyMatrix4(X).sub(c.p);const u=_v.dot(c.d);if(Math.abs(u)>.022)continue;const e=_v.dot(x),f=_v.dot(y);if(e*e+f*f>c.R*c.R)continue;A.push(e);B.push(f);}}
  const mid=Q=>{if(Q.length<6)return [0,.045];Q.sort((a,b)=>a-b);const a=Q[Math.floor(Q.length*.04)],b=Q[Math.floor(Q.length*.96)];return [(a+b)/2,(b-a)/2];},m=mid(A),n=mid(B);return {x,y,cx:m[0],cy:n[0],rx:clamp(m[1],.018,.16),ry:clamp(n[1],.018,.16)};}
// the wound's own model (blender/make_gore.py): on the stump looking out, on the piece looking back
const CAP={};function capGeo(k,w){const n=(k==='fingers'||k==='hand'?'wrist':k==='foot'?'ankle':k)+(w?'_part':'_stump');return CAP[n]||null;}
function capRest(c,w){const z=w?c.d.clone().negate():c.d.clone(),g=c.size,x=g.x.clone(),y=V().crossVectors(z,x);_m.makeBasis(x,y,z);const M=_m.clone().scale(_s.set(g.rx*.985,g.ry*.985,(g.rx+g.ry)/2));M.setPosition(V().copy(c.p).addScaledVector(g.x,g.cx).addScaledVector(g.y,g.cy));return M;}
function capOn(q,S,c){const p=q.pm&&q.pm.p,ge=capGeo(c.k,false);if(!p||!ge)return;if(!c.cap){c.cap=new T.Mesh(ge,CAP.mat);c.cap.castShadow=true;c.cap.matrixAutoUpdate=false;}const r=D('rigOf')(p),b=r.B[c.i],sk=skins(p)[0].skeleton,bi=sk.boneInverses[sk.bones.indexOf(b)];
  // (rest metres -> the file's space -> the bone's)
  c.cap.matrix.copy(bi).multiply(_m2.copy(S.X).invert()).multiply(capRest(c,false));b.add(c.cap);}
function cutsToDoll(q){const B=q.F&&q.F.doll,S=q.gr;if(!B||!S||!S.cuts.length)return;const off=B.off=new Set();for(const c of S.cuts){const L=c.leg?(c.s?[10,11,13]:[8,9,12]):(c.s?[6,7]:[4,5]);if(c.k==='fingers')continue;const own=c.k==='thigh'||c.k==='arm'?0:c.k==='calf'||c.k==='fore'?1:c.k==='foot'?1:1;for(let i=own+1;i<L.length;i++)off.add(L[i]);
    const b=L[own],a=B.a0[b];if(a&&a.length>1&&!a.cut){const f=c.k==='foot'||c.k==='hand'?.8:-.1;a[0]=a[0].map(v=>v*f);a.cut=1;}}}
// ---- the piece: his own limb, as it was bent, in his own sleeve
function piece(q,S,c,L,old,d,push,r,at){const U=unis();U.gX.value.copy(S.X);S.w.forEach((w,i)=>{U.gW.value[i].copy(S.U.gW.value[i]);U.gD.value[i].copy(S.U.gD.value[i]);});cutUni(U,[c,...old]);U.gInv.value=1;const g=new T.Group(),ctr=V(),bi=[],all=[];let n0=0;
  for(const m of L){const A=m.geometry.attributes,I=m.geometry.index,P=A.position,N=P.count,inn=new Uint8Array(N),lm=A.aLimb.array,li=c.leg?2+c.s:c.s;for(let i=0;i<N;i++){_v.fromBufferAttribute(P,i).applyMatrix4(S.X).sub(c.p);const u=_v.dot(c.d);if(u>-.03&&lm[i*4+li]>128)inn[i]=1;}
    const map=new Int32Array(N).fill(-1),V0=[],T0=[],M_=I?I.count:N;for(let t=0;t<M_;t+=3){const a=I?I.getX(t):t,b=I?I.getX(t+1):t+1,e=I?I.getX(t+2):t+2;if(!inn[a]||!inn[b]||!inn[e])continue;for(const v of [a,b,e]){if(map[v]<0){map[v]=V0.length;V0.push(v);}T0.push(map[v]);}}
    if(!T0.length)continue;const n=V0.length,ps=new Float32Array(n*3),no=new Float32Array(n*3),re=new Float32Array(n*3),bm=m.skeleton.boneMatrices,si=A.skinIndex,sw=A.skinWeight,wk=sw.normalized?1/(sw.array instanceof Uint8Array?255:65535):1,nn=A.normal,nk=nn.normalized?1/127:1,e=new Float32Array(12);
    V0.forEach((v,i)=>{e.fill(0);let tot=0;for(let h=0;h<4;h++){const w=sw.array[v*4+h]*wk;if(!w)continue;tot+=w;const o=si.array[v*4+h]*16;for(let k=0;k<4;k++)for(let j=0;j<3;j++)e[k*3+j]+=bm[o+k*4+j]*w;}if(!tot)tot=1;_v.fromBufferAttribute(P,v);_v.toArray(re,i*3);_v.applyMatrix4(m.bindMatrix);ps[i*3]=(e[0]*_v.x+e[3]*_v.y+e[6]*_v.z+e[9])/tot;ps[i*3+1]=(e[1]*_v.x+e[4]*_v.y+e[7]*_v.z+e[10])/tot;ps[i*3+2]=(e[2]*_v.x+e[5]*_v.y+e[8]*_v.z+e[11])/tot;
      const z=nn.itemSize,a=nn.array[v*z]*nk,b=nn.array[v*z+1]*nk,f=nn.array[v*z+2]*nk;no[i*3]=e[0]*a+e[3]*b+e[6]*f;no[i*3+1]=e[1]*a+e[4]*b+e[7]*f;no[i*3+2]=e[2]*a+e[5]*b+e[8]*f;ctr.x+=ps[i*3];ctr.y+=ps[i*3+1];ctr.z+=ps[i*3+2];});n0+=n;
    const G2=new T.BufferGeometry();G2.setAttribute('position',new T.BufferAttribute(ps,3));G2.setAttribute('normal',new T.BufferAttribute(no,3));G2.setAttribute('aRest',new T.BufferAttribute(re,3));for(const k in A)if(!/position|normal|skin/.test(k)&&!A[k].isInterleavedBufferAttribute){const a=A[k],z=a.itemSize,o=new a.array.constructor(n*z);V0.forEach((v,i)=>{for(let j=0;j<z;j++)o[i*z+j]=a.array[v*z+j];});G2.setAttribute(k,new T.BufferAttribute(o,z,a.normalized));}
    G2.setIndex(T0);all.push([G2,m]);}
  if(!n0)return null;ctr.divideScalar(n0);const sv=new Map((q.pm.p.gsv||[]).map(x=>[x[0],x[1]])),mats=[],dm=depthOf(U,true);
  for(const [G2,m] of all){const P=G2.attributes.position.array;for(let i=0;i<P.length;i+=3){P[i]-=ctr.x;P[i+1]-=ctr.y;P[i+2]-=ctr.z;}G2.computeBoundingSphere();const o=sv.get(m)||m.material;let mt=mats.find(x=>x.o===o);if(!mt)mats.push(mt={o,m:coat(o,U,true)});const e=new T.Mesh(G2,mt.m);e.castShadow=e.receiveShadow=true;e.customDepthMaterial=dm;g.add(e);}
  const ge=capGeo(c.k,true),b=r.B[c.i];if(ge){const k=new T.Mesh(ge,CAP.mat);k.matrixAutoUpdate=false;const sk=L[0].skeleton,bi=sk.boneInverses[sk.bones.indexOf(b)];k.matrix.copy(b.matrixWorld).multiply(bi).multiply(_m2.copy(S.X).invert()).multiply(capRest(c,true));k.matrix.premultiply(_m3.makeTranslation(-ctr.x,-ctr.y,-ctr.z));k.castShadow=true;g.add(k);}
  // (where it touches: the outermost points of it, fourteen ways)
  const pts=[],cw=V().copy(c.p).applyMatrix4(_m2.copy(S.X).invert()).applyMatrix4(_m.copy(b.matrixWorld).multiply(L[0].skeleton.boneInverses[L[0].skeleton.bones.indexOf(b)]));
  for(let x=-1;x<2;x++)for(let y=-1;y<2;y++)for(let z=-1;z<2;z++){const n=Math.abs(x)+Math.abs(y)+Math.abs(z);if(n!==1&&n!==3)continue;let bd=-1e9,w=null;for(const [G2] of all){const P=G2.attributes.position.array,re=G2.attributes.aRest.array;for(let i=0;i<P.length;i+=3){if((re[i]-c.p.x)*c.d.x+(re[i+1]-c.p.y)*c.d.y+(re[i+2]-c.p.z)*c.d.z<0)continue;const e=P[i]*x+P[i+1]*y+P[i+2]*z;if(e>bd){bd=e;w=[P[i],P[i+1],P[i+2]];}}}
    if(w&&!pts.some(p=>Math.hypot(p[0].x-w[0],p[0].y-w[1],p[0].z-w[2])<.02))pts.push([V(w[0],w[1],w[2]),.002,0]);}
  let I=0;const mass=c.k==='thigh'?7:c.k==='calf'?4:c.k==='arm'?3:c.k==='fore'?1.7:c.k==='foot'?1.1:.5;for(const x of pts){I+=mass/pts.length*(x[0].lengthSq()+.0025);}
  g.position.copy(ctr);g.userData.noWait=true;E.scene.add(g);const v=V(d.x,0,d.z).multiplyScalar(1.2+push*1.25).add(V(rnd(-.5,.5),rnd(1.2,2.4)+Math.max(0,d.y),rnd(-.5,.5))),o={g,p:ctr.clone(),q:new T.Quaternion(),v,w:V(rnd(-7,7),rnd(-5,5),rnd(-7,7)).multiplyScalar(c.leg&&c.k!=='foot'?.55:1),pts,I,mass,t:0,still:0,rest:false,U,mats,dm,at:cw,cut:cw.clone().sub(ctr),gy:-1e9,c,leak:0};G.parts.push(o);return o;}
function rid(o){const i=G.parts.indexOf(o);if(i>=0)G.parts.splice(i,1);E.scene.remove(o.g);o.g.traverse(m=>{if(m.isMesh&&m.material!==CAP.mat)m.geometry.dispose();});for(const m of o.mats)m.m.dispose();o.dm.dispose();}
const _e=V(),_f=V(),_g=V(),_ci={x:0,z:0,y:0};
function partTick(o,dt){o.t+=dt;if(o.fade!==undefined){o.fade-=dt*.6;o.U.gFade.value=Math.max(0,o.fade);if(o.fade<=0){rid(o);return;}}
  if(o.rest)return;const n=dt>.02?3:2,h=dt/n;for(let k=0;k<n;k++){o.v.y-=9.81*h;o.p.addScaledVector(o.v,h);const l=o.w.length();if(l>1e-3)o.q.premultiply(_q.setFromAxisAngle(_e.copy(o.w).divideScalar(l),l*h)).normalize();let on=0;
    for(const c of o.pts){const [a,r]=c;_f.copy(a).applyQuaternion(o.q);const x=o.p.x+_f.x,y=o.p.y+_f.y-r,z=o.p.z+_f.z;if(!k)c[2]=E.groundY(x,z,o.p.y+.25);const g=c[2];const pen=g-y;if(pen<=0)continue;on++;o.p.y+=pen*.4;_f.y-=r;
      // the speed of that point, a bounce and the rub of the ground
      _g.crossVectors(o.w,_f).add(o.v);const vn=_g.y;if(vn<0){const rn=_e.set(_f.z,0,-_f.x),im=1/o.mass+rn.lengthSq()/o.I,j=-(1+(vn<-.9?.22:0))*vn/im;if(vn<-1&&blood()&&Math.random()<.6)splat(x,g,z,UP,rnd(.04,.10),0);if(vn<-1.2)thud(o.p,o.mass,-vn);imp(o,_f,0,j,0);const vt=Math.hypot(_g.x,_g.z);if(vt>1e-3){const jt=Math.min(.7*j,vt/(1/o.mass+_f.lengthSq()/o.I));imp(o,_f,-_g.x/vt*jt,0,-_g.z/vt*jt);}}}
    if(on){o.w.multiplyScalar(Math.exp(-h*3.2));o.v.x*=Math.exp(-h*2);o.v.z*=Math.exp(-h*2);}}
  _ci.x=o.p.x;_ci.z=o.p.z;_ci.y=o.p.y;D('collideCircle')(_ci,.09);const dx=_ci.x-o.p.x,dz=_ci.z-o.p.z,l=Math.hypot(dx,dz);if(l>1e-3&&l<.8){o.p.x=_ci.x;o.p.z=_ci.z;const vn=(o.v.x*dx+o.v.z*dz)/l;if(vn<0){o.v.x-=1.3*vn*dx/l;o.v.z-=1.3*vn*dz/l;}}
  o.g.position.copy(o.p);o.g.quaternion.copy(o.q);
  if(o.v.length()+o.w.length()*.08<.16)o.still+=dt;else o.still=Math.max(0,o.still-dt);if(o.still>.45||o.t>9){o.rest=true;if(blood()){_f.copy(o.cut).applyQuaternion(o.q).add(o.p);pool(_f.x,_f.y+.2,_f.z,.07+.10*Math.sqrt(o.mass/3),3);}}
  else if(blood()&&o.t<1.6){o.leak+=dt*26;while(o.leak>1){o.leak--;_f.copy(o.cut).applyQuaternion(o.q).add(o.p);drip(_f.x,_f.y,_f.z,o.v.x*.5+rnd(-.5,.5),o.v.y*.4+rnd(-.2,.8),o.v.z*.5+rnd(-.5,.5),rnd(.006,.012));}}}
function imp(o,r,x,y,z){o.v.x+=x/o.mass;o.v.y+=y/o.mass;o.v.z+=z/o.mass;o.w.x+=(r.y*z-r.z*y)/o.I;o.w.y+=(r.z*x-r.x*z)/o.I;o.w.z+=(r.x*y-r.y*x)/o.I;const l=o.w.length();if(l>16)o.w.multiplyScalar(16/l);}
// ---- 7. blood in the air: drops, each a small stretched bead, all in one draw; where one lands it leaves a mark
const DR={m:null,a:[],i:0};
function drops(){if(DR.m)return;const g=new T.SphereGeometry(1,7,5),m=new T.MeshStandardMaterial({color:new T.Color(.085,.003,.003),roughness:.2,metalness:0});m.envMapIntensity=.4;const n=most('drops');DR.m=new T.InstancedMesh(g,m,n);DR.m.frustumCulled=false;DR.m.name='gore_drops';DR.m.count=0;DR.m.userData.noWait=true;E.scene.add(DR.m);for(let i=0;i<n;i++)DR.a.push({t:0});}
function drip(x,y,z,vx,vy,vz,r,wall){drops();const o=DR.a[DR.i=(DR.i+1)%DR.a.length];o.x=x;o.y=y;o.z=z;o.vx=vx;o.vy=vy;o.vz=vz;o.r=r;o.t=2.2;o.g=undefined;o.wall=wall||null;return o;}
function dropsTick(dt){const I=DR.m;if(!I)return;let n=0;for(const o of DR.a){if(o.t<=0)continue;o.t-=dt;o.vy-=9.81*dt;const k=Math.exp(-dt*.9);o.vx*=k;o.vz*=k;o.x+=o.vx*dt;o.y+=o.vy*dt;o.z+=o.vz*dt;
    if(o.g===undefined||o.y<o.g+.12&&!o.g2){o.g2=o.g!==undefined;o.g=E.groundY(o.x,o.z,o.y+.3);}
    const W=o.wall;if(W){const s=(o.x-W.p.x)*W.n.x+(o.y-W.p.y)*W.n.y+(o.z-W.p.z)*W.n.z;if(s<.012){o.wall=null;const l=Math.hypot(o.vx,o.vy,o.vz)||1;_e.set(o.vx/l,o.vy/l,o.vz/l);_w.set(o.x,o.y,o.z).addScaledVector(_e,-.22);const h=ROBS.trace(_w,_e,.5,{noPeople:true});if(h.kind==='wall'||h.kind==='glass'){o.t=0;splat(h.p.x+h.n.x*.005,h.p.y,h.p.z+h.n.z*.005,h.n,o.r*rnd(3.5,7),2);}continue;}}
    if(o.y<o.g+.004){o.t=0;const sp=Math.hypot(o.vx,o.vz);splat(o.x,o.g,o.z,UP,o.r*rnd(2.4,5.2),sp>1.6?1:0,Math.atan2(o.vx,o.vz),clamp(sp/2.2,1,2.6));continue;}
    _v.set(o.vx,o.vy,o.vz);const l=_v.length();_q.setFromUnitVectors(UP,l>.01?_v.divideScalar(l):UP);const st=1+Math.min(2.6,l*.35);I.setMatrixAt(n++,_m.compose(_w.set(o.x,o.y,o.z),_q,_s.set(o.r/Math.sqrt(st),o.r*st,o.r/Math.sqrt(st))));}
  I.count=n;I.visible=n>0;if(n)I.instanceMatrix.needsUpdate=true;}
// a hit's: most of it goes on with the bullet, a little comes back; on a wall close behind it lands at once
function spray(p,d,g,out,k){const far=p.distanceTo(E.camera.position),q=far>45?.25:far>22?.55:1,n=Math.round(g.blood*k*q*(out?1.25:.7)*(M?.6:1));let W=null;const h=ROBS.trace(p,d,3.2,{noPeople:true});if(h.kind==='wall'||h.kind==='glass'||h.kind==='car'||h.kind==='carglass')W={p:h.p.clone(),n:h.n.clone(),t:h.t,car:/car/.test(h.kind)};
  if(W&&!W.car&&W.t<2.6){const a=Math.ceil((2+g.blood*.6)*k*q),b=V();for(let i=0;i<a;i++){b.set(d.x+rnd(-.16,.16)*(i?1:.2),d.y+rnd(-.16,.14)*(i?1:.2),d.z+rnd(-.16,.16)*(i?1:.2)).normalize();const e=ROBS.trace(p,b,3.4,{noPeople:true});if(e.kind!=='wall'&&e.kind!=='glass')continue;splat(e.p.x+e.n.x*.006,e.p.y,e.p.z+e.n.z*.006,e.n,(i?rnd(.012,.05):rnd(.07,.11))*Math.sqrt(k)*(.7+g.blood/18),i%3&&i?3:2);}}
  for(let i=0;i<n;i++){const s=rnd(1.2,5.2)*(out?1:.55),a=out||Math.random()<.35?1:-.5,w=out?.24:.5;drip(p.x,p.y,p.z,d.x*s*a+rnd(-w,w)*s,d.y*s*a+rnd(-.12,.42)*s*.7+.25,d.z*s*a+rnd(-w,w)*s,rnd(.0035,.0085)*(k>1.5?1.35:1),W&&!W.car&&a>0?W:null);}
  const f=Math.round((2+g.mist*5)*k*q);for(let i=0;i<f;i++){const s=rnd(.4,2.6)*g.mist*(out?1:.5);ROBS.dot(p.x,p.y,p.z,{vx:d.x*s+rnd(-.35,.35),vy:d.y*s+rnd(-.2,.5),vz:d.z*s+rnd(-.35,.35),T:rnd(.16,.42),s:.025,s1:rnd(.10,.24)*(.6+g.mist*.5),r:.20,g:.010,b:.008,a:.42,k:1+Math.random()*50,gr:1.5,dr:4});}}
// ---- 8. blood on the ground and the walls: every mark one plate of one draw, its shape reckoned in the shader; the pools a sheet that follows the ground
const SHP=`float bH(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float bn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(bH(i),bH(i+vec2(1,0)),f.x),mix(bH(i+vec2(0,1)),bH(i+vec2(1,1)),f.x),f.y);}
vec3 bCol(float age,float n){vec3 a=vec3(.036,.0016,.0012),b=vec3(.021,.0020,.0015),c=vec3(.015,.0042,.0029);float k=smoothstep(4.,40.,age);return mix(mix(a,b,k),c,smoothstep(40.,120.,age)*.7)*(.82+.36*n)*(1.+bN*1.2);}      // (by night the eye is given a little more of it)
`;
const BU={bT:{value:0},bN:{value:0},bRain:{value:0}},SP={m:null,i:0,n:0};
function look(m,vp,vm,body){m.onBeforeCompile=sh=>{Object.assign(sh.uniforms,BU);sh.vertexShader='uniform float bT;varying vec4 vB;varying vec4 vC;'+vp+'\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n'+vm);
    sh.fragmentShader='uniform float bT,bRain,bN;varying vec4 vB;varying vec4 vC;float bWet=0.;vec2 bG=vec2(0.);\n'+SHP+sh.fragmentShader.replace('#include <map_fragment>',body).replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(.62,.13,bWet);').replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n{vec3 q0=dFdx(-vViewPosition),q1=dFdy(-vViewPosition);vec2 a=dFdx(vB.xy),b=dFdy(vB.xy);float k=a.x*b.y-a.y*b.x;if(abs(k)>1e-12){vec3 X=normalize((q0*b.y-q1*a.y)/k),Y=normalize((q1*a.x-q0*b.x)/k);normal=normalize(normal+X*bG.x+Y*bG.y);}}')
      // (the sky in it only as much as the place is open to the light: in a building's shade it would shine blue)
      .replace('#include <aomap_fragment>','#include <aomap_fragment>\n{float s=dot(reflectedLight.directDiffuse,vec3(.33))/max(dot(material.diffuseColor,vec3(.33)),1e-4);reflectedLight.indirectSpecular*=mix(vec3(.014,.005,.004),vec3(.42,.38,.37),clamp((s-.5)*1.2,0.,1.));}');};m.customProgramCacheKey=()=>'goreB'+(G.v||'')+vp;m.extensions={derivatives:true};}
function splats(){if(SP.m)return;const n=most('splats'),g=new T.PlaneGeometry(2,2);g.setAttribute('aS',new T.InstancedBufferAttribute(new Float32Array(n*4),4).setUsage(T.DynamicDrawUsage));
  const m=new T.MeshStandardMaterial({transparent:true,depthWrite:false,roughness:.3,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-3});m.envMapIntensity=.8;
  // (aS: seed, kind, when, how long it is drawn out. kinds: 0 a round drop, 1 one that came slanting, 2 on a wall, running down)
  look(m,'attribute vec4 aS;','vB=vec4(uv*2.-1.,aS.x,aS.y);vC=vec4(bT-aS.z,aS.w,0.,0.);',`{vec2 p=vB.xy;float sd=vB.z*97.,an=atan(p.y,p.x),r=length(p),age=vC.x,a=0.,n=bn(p*7.+sd);
   if(vB.w>1.5&&vB.w<2.5){vec2 q=p-vec2(0.,.35);float e=.34+.20*bn(vec2(an*2.2+sd,sd))+.12*bn(vec2(an*6.+sd,3.));a=1.-smoothstep(e-.05,e,length(q*vec2(1.,1.1)));
     for(int i=0;i<3;i++){float x=(bH(vec2(sd,float(i)))-.5)*.5,l=(.35+.9*bH(vec2(float(i),sd)))*(1.-exp(-age*.45)),w=.022+.022*bH(vec2(sd+2.,float(i)));float y=.25-l;float t=clamp((p.y-y)/max(l,.01),0.,1.);a=max(a,(1.-smoothstep(w*.7,w,abs(p.x-x-.02*sin(p.y*9.+sd)))) *step(y,p.y)*step(p.y,.3));a=max(a,1.-smoothstep(w*1.1,w*1.6,length(p-vec2(x,y))));}}
   else{float e=.50+.16*bn(vec2(an*1.9+sd,sd))+.20*pow(bn(vec2(an*5.5+sd,7.)),2.);a=1.-smoothstep(e-.06,e,r);}
   for(int i=0;i<7;i++){float f=float(i),b=bH(vec2(sd+f,1.))*6.283,l=.58+.38*bH(vec2(sd+f,2.)),w=.025+.05*bH(vec2(sd,f+3.));vec2 c=vec2(cos(b),sin(b))*l;if(vB.w>.5&&vB.w<1.5)c.y=abs(c.y);if(vB.w>1.5&&vB.w<2.5)continue;a=max(a,1.-smoothstep(w*.75,w,length((p-c)*vec2(1.,vB.w>.5&&vB.w<1.5?.6:1.))));}
   float old=smoothstep(60.,95.,age*(1.+bRain*1.5));a*=(1.-old)*(1.-.35*bRain);if(a<.01)discard;diffuseColor.rgb=bCol(age,n)*mix(1.35,.8,smoothstep(.2,1.,a)*bn(p*3.+sd+4.));diffuseColor.a=a*(.80+.18*bn(p*4.+sd));bWet=max(bRain*.8,1.-smoothstep(8.,45.,age))*smoothstep(.2,.9,a);}`);
  const I=SP.m=new T.InstancedMesh(g,m,n);I.frustumCulled=false;I.count=0;I.receiveShadow=true;I.renderOrder=3;I.userData.noWait=true;E.scene.add(I);}
// (a drawn out one: its long side goes the way the drop went)
function splat(x,y,z,n,s,kind,an,len){if(!blood())return;splats();const i=SP.i=(SP.i+1)%most('splats'),I=SP.m;I.count=Math.max(I.count,i+1);len=len||1;
  if(n===UP||n.y>.9){_q.setFromAxisAngle(_e.set(1,0,0),-Math.PI/2);_q.premultiply(_q2.setFromAxisAngle(UP,(kind===1?an+Math.PI:rnd(0,6.28))));_w.set(x,y+.008+.004*Math.random(),z);}else{_f.crossVectors(UP,n).normalize();_g.crossVectors(n,_f);_m2.makeBasis(_f,_g,n);_q.setFromRotationMatrix(_m2);_w.set(x+n.x*.004,y,z+n.z*.004);}
  if(kind===2)s*=1.25;I.setMatrixAt(i,_m.compose(_w,_q,_s.set(s,s*len,1)));I.instanceMatrix.needsUpdate=true;const A=I.geometry.attributes.aS;A.setXYZW(i,Math.random(),kind||0,now,len);A.needsUpdate=true;G.stat.splat=(G.stat.splat||0)+1;}
const PG=13,PO={m:null,a:[]};
function pools(){if(PO.m)return;const n=most('pools'),N=PG*PG,g=new T.BufferGeometry(),ix=[];for(let p=0;p<n;p++)for(let i=0;i<PG-1;i++)for(let j=0;j<PG-1;j++){const a=p*N+i*PG+j;ix.push(a,a+PG,a+1,a+1,a+PG,a+PG+1);}
  g.setAttribute('position',new T.BufferAttribute(new Float32Array(n*N*3),3));g.setAttribute('normal',new T.BufferAttribute(new Float32Array(n*N*3).map((v,i)=>i%3===1?1:0),3));g.setAttribute('uv',new T.BufferAttribute(new Float32Array(n*N*2),2));g.setAttribute('aP',new T.BufferAttribute(new Float32Array(n*N*4),4));g.setIndex(ix);
  const m=new T.MeshStandardMaterial({transparent:true,depthWrite:false,roughness:.1,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-4});m.envMapIntensity=1;
  // (aP: seed, when it began, seconds it grows, its size in metres)
  look(m,'attribute vec4 aP;','vB=vec4((uv*2.-1.)*aP.w*1.35,aP.x,aP.y);vC=vec4(bT-aP.y,aP.z,aP.w,0.);',`{vec2 p=vB.xy;float sd=vB.z*53.,age=vC.x,R=vC.z;if(R<=0.||age<0.)discard;float an=atan(p.y,p.x),r=length(p)/R,gr=1.-exp(-age/vC.y*2.6),
   sh=.62+.26*bn(vec2(cos(an),sin(an))*1.5+sd)+.20*(bn(p*9.+sd)-.5)+.14*(bn(vec2(cos(an),sin(an))*4.+sd*2.)-.5);float e=sh*gr*(1.+bRain*.18),w=.010/R*(1.+bRain*4.);float a=1.-smoothstep(e-w,e,r);if(a<.01)discard;
   float in_=clamp((e-r)*R/.03,0.,1.),dry=1.-smoothstep(0.,1.,clamp((age-45.)/80.,0.,1.)*(1.4-in_*.4));float old=smoothstep(125.,150.,age);float n=bn(p*22.+sd);
   diffuseColor.rgb=bCol(age*.55*(1.3-.5*in_),n*.5+.25)*mix(1.25,.72,in_);diffuseColor.a=a*(.90+.08*in_)*(1.-old)*(1.-.4*bRain);bWet=max(.55*bRain,dry*.97);vec2 dr=p/max(length(p),.001);bG=dr*(1.-in_)*.75*in_*4.*.35+(vec2(bn(p*14.+sd),bn(p*14.+sd+9.))-.5)*.035;}`);
  const I=PO.m=new T.Mesh(g,m);I.frustumCulled=false;I.receiveShadow=true;I.renderOrder=3;I.userData.noWait=true;E.scene.add(I);for(let i=0;i<n;i++)PO.a.push({t:-1e9});}
function pool(x,y,z,R,T0){if(!blood())return null;pools();let k=0;for(let i=1;i<PO.a.length;i++)if(PO.a[i].t<PO.a[k].t)k=i;const o=PO.a[k],N=PG*PG,A=PO.m.geometry.attributes,sd=Math.random(),g0=E.groundY(x,z,y+.25);o.t=now;o.x=x;o.z=z;o.R=R;
  for(let i=0;i<PG;i++)for(let j=0;j<PG;j++){const n=k*N+i*PG+j,u=j/(PG-1),v=i/(PG-1),px=x+(u*2-1)*R*1.35,pz=z+(v*2-1)*R*1.35;let g=E.groundY(px,pz,g0+.12);if(Math.abs(g-g0)>.35)g=g0;A.position.setXYZ(n,px,g+.011,pz);A.uv.setXY(n,u,v);A.aP.setXYZW(n,sd,now,T0||14,R);}
  A.position.needsUpdate=A.uv.needsUpdate=A.aP.needsUpdate=true;return o;}
function clear(){for(const o of G.parts.slice())rid(o);for(const o of DR.a)o.t=0;if(SP.m){SP.m.count=0;SP.i=0;}if(PO.m){PO.m.geometry.attributes.aP.array.fill(0);PO.m.geometry.attributes.aP.needsUpdate=true;for(const o of PO.a)o.t=-1e9;}}
// ---- 9. sound: the flesh, the fall of a piece (nobody cries out: the user's wish)
function sound(H,q){const d=q?Math.hypot(q.x-E.camera.position.x,q.z-E.camera.position.z):0;if(d>40)return;const v=(1-d/42)*(H[0].K.pellets?1.3:1);try{const N=D('noiseHit'),L=D('lowHit');N(rnd(520,760),.9,.30*v,.075,'lowpass',d/343);N(rnd(1700,2400),.8,.10*v,.05,'bandpass',d/343);L(rnd(90,120),.18*v,.11);if(C.guns[H[0].K.k]&&C.guns[H[0].K.k].out>.02)N(rnd(900,1300),1.2,.13*v,.12,'bandpass',.02+d/343);}catch(e){}}
function thud(p,m,v){const d=p.distanceTo(E.camera.position);if(d>20)return;try{D('lowHit')(150-m*9,.10*(1-d/22)*Math.min(1,v/3),.09);D('noiseHit')(500,.7,.10*(1-d/22)*Math.min(1,v/3),.08,'lowpass');}catch(e){}}
// ---- 10. the people round: a shot near makes some duck first, and a body is given a wide way round
function panic(x,z,r){let n=0;for(const q of E.peds){if(q.cop||q.puppet||q.shotDead||q.kn||q.mode==='knocked'||q.mode==='ride'||q.mode==='fight'||q.till||q.stRole==='seller'||q.sit||q.own)continue;const d=Math.hypot(q.x-x,q.z-z);if(d>r)continue;
    if(d<18&&q.mode==='path'&&!(q.ducks>0)&&!(q.gr&&q.gr.on)&&now-(q.dkT||-99)>12&&Math.random()<.45){q.dkT=now;const P=q.path,a=q.after;q.mode='still';q.base=null;q.ducks=1;E.fst(q);q.task={kind:'still',t:rnd(.6,1.7),face:q.a,done:()=>{q.ducks=0;q.mode='path';q.path=P;q.after=a;E.flee(q,x,z,rnd(8,14));D('awayFrom')(q,x,z);}};}}}
// (running for his life he does not wait for the green man, only for a car that would hit him)
function dash(q,dt){q.fleeT-=dt;q.dsT=(q.dsT||0)+dt;if(q.dsT<.25)return false;for(const c of E.ALLCARS)if(!c.hidden&&Math.abs(c.v)>1.5){const x=q.x-c.x,z=q.z-c.z,d=Math.hypot(x,z);if(d<5||d<15&&(x*Math.sin(c.a)+z*Math.cos(c.a))/d>.6)return false;}q.dsT=0;return true;}
let eyeT=0;
function eyes(){for(const b of G.bodies){for(const q of E.peds){if(q===b||q.cop||q.puppet||q.kn||q.shotDead||q.mode!=='path'||now-(q.eyT||-9)<(q.fleeT>0?2.2:1)||q.till)continue;const dx=b.x-q.x,dz=b.z-q.z,d=Math.hypot(dx,dz);if(d>13||Math.abs(E.eY(q)-E.eY(b))>2)continue;if(d>3&&(Math.sin(q.a)*dx+Math.cos(q.a)*dz)/d<.25)continue;const S=q.sawB||(q.sawB=new Set());const first=!S.has(b);S.add(b);q.eyT=now;
      // (they stop short of it and stare, or cry out; then away from it, quickly)
      E.fst(q).look={x:b.x,z:b.z,y:E.eY(b),eye:.2};q.gawk=3;q.runV=d<6||Math.random()<.5?rnd(3.4,4.6):rnd(1.9,2.4);if(!(q.fleeT>4))E.flee(q,b.x,b.z,rnd(5,9));if(q.path.length)D('awayFrom')(q,b.x,b.z);}}}
// ---- 11. each frame
function bodyTick(q,dt){const S=q.gr,F=q.F,B=F&&F.doll,K=q.kn;if(!E.peds.includes(q)){const i=G.bodies.indexOf(q);if(i>=0)G.bodies.splice(i,1);return;}const d=Math.hypot(q.x-E.camera.position.x,q.z-E.camera.position.z),t=now-S.deadT;
  // (a car that comes into it wakes it)
  if(B&&B.asleep){S.ck=(S.ck||0)-dt;if(S.ck<=0){S.ck=.15;for(const c of E.ALLCARS)if(!c.hidden&&Math.abs(c.v)+Math.hypot(c.vx||0,c.vz||0)>.4&&Math.hypot(c.x-q.x,c.z-q.z)<c.len/2+1.6){B.asleep=false;B.still=0;B.lay=.6;break;}}}
  if(blood()&&!S.pool&&(B?B.lay>.9||K&&K.ph==='lie'||t>3:t>1.6)){S.pool=true;const r=rigNow(q),c=S.cuts.find(c=>c.k!=='fingers');let x=q.x,z=q.z,R=.34;if(c&&c.cap){c.cap.getWorldPosition(_v);x=_v.x;z=_v.z;R=c.leg?.74:.64;}else{let w=null;for(const o of S.w)if(!w||o.s>w.s)w=o;if(w&&r){const i=w.i,e=[0,0,0],p=w.p;qi(r.R,i*4,p.x-r.P[i*3],p.y-r.P[i*3+1],p.z-r.P[i*3+2],_a);qv(r.W,i*4,_a[0],_a[1],_a[2],e);const sx=Math.sin(q.a),cx=Math.cos(q.a),X=e[0]+r.X[i*3],Zz=e[2]+r.X[i*3+2];x=q.x+X*cx+Zz*sx;z=q.z-X*sx+Zz*cx;R=i>=4&&i<=5?.56:i<4?.64:.42;R*=.8+Math.min(.45,S.w.length*.05);}}pool(x,E.eY(q),z,R*rnd(.9,1.12),rnd(13,18));}
  if(S.fade!==undefined){S.fade-=dt*.45;if(S.fade<=0){drop(q);return;}}else if(d>110||t>C.last.body&&d>C.last.away&&!seen(q)||t>C.last.body*2.4&&d>C.last.away*.6)S.fade=1;else if(d>C.last.away&&G.bodies.length>=most('bodies')&&G.bodies[0]===q)S.fade=1;}
function stumps(q,S,dt){for(const c of S.cuts){if(!c.cap||!c.cap.parent||!blood())continue;const t=now-c.t,big=c.k==='fingers'?.35:c.k==='hand'||c.k==='foot'?.7:1;if(t>14*big)continue;if(q.dc>40)continue;
    // (the heart's beats, weaker and weaker, then drops)
    const beat=Math.pow(Math.max(0,Math.sin(t*(q.shotDead?7.5:9.5))),3),f=Math.exp(-t/(2.1*big)),rate=(beat*120*f+5*Math.exp(-t/7))*big*(M?.5:1);c.sp+=rate*dt;if(c.sp<1)continue;c.cap.updateWorldMatrix(true,false);const e=c.cap.matrixWorld.elements;_v.set(e[12],e[13],e[14]);_w.set(e[8],e[9],e[10]).normalize();const v=.25+2.1*f*beat*big;while(c.sp>1){c.sp--;drip(_v.x+_w.x*.02+rnd(-.015,.015),_v.y+_w.y*.02+rnd(-.01,.01),_v.z+_w.z*.02+rnd(-.015,.015),_w.x*v+rnd(-.25,.25)*(.3+v*.3),_w.y*v+rnd(-.1,.3)*(.3+v*.4),_w.z*v+rnd(-.25,.25)*(.3+v*.3),rnd(.004,.0095));}}}
// (the limbs of the people near are counted before they are shot, one model at a time)
function ahead(){for(const q of E.peds){const p=q.pm&&q.pm.p;if(!p||p.lmb||!(q.dc<60))continue;const r=D('rigOf')(p);p.lmb=1;if(r){let n=0;for(const m of skins(p))if(!m.geometry.attributes.aLimb&&m.geometry.attributes.skinIndex.array){limbs(r,m);n++;}if(n)return;}}}
function tick(dt){if(!G.on)return;frame++;now+=dt;BU.bT.value=now;if(!G.ready)prep();else if(E.player.gun&&!(frame%7))ahead();const t0=performance.now();try{BU.bRain.value=D('WX').rain||0;BU.bN.value=clamp(D('NIGHT').n,0,1);}catch(e){}
  for(const q of E.peds){const S=q.gr;if(!S)continue;if(q.pm&&q.pm.p.gore!==S)wear(q);if(S.U)paint(S);if(S.cuts.length)stumps(q,S,dt);
    if(q.puppet&&!S.pool&&S.w.length&&q.mode==='knocked'){S.kt=(S.kt||0)+dt;if(S.kt>3.5&&blood()){S.pool=true;pool(q.x,E.eY(q),q.z,.6,16);}}
    if(!S.dead){if(S.bleed>0&&(S.bleed-=dt)<=0){S.bleed=0;const h={q,p:V(q.x,E.eY(q)+1.1,q.z),d:V(Math.sin(q.a),0,Math.cos(q.a)),z:'belly',s:0,i:1,dist:60,g:C.other,K:{k:''}};q.hp=0;die(q,[h],h.d,.25,h);}
      if(S.w.length&&blood()&&now-S.last<25&&q.dc<35){S.dr=(S.dr||0)+dt*(q.speed>.3?2.6:1.1);if(S.dr>1){S.dr=0;const w=S.w[Math.floor(Math.random()*S.w.length)];drip(q.x+rnd(-.12,.12),E.eY(q)+(w.i<6?1:.6),q.z+rnd(-.12,.12),0,0,0,rnd(.004,.007));}}}}
  for(const q of G.bodies.slice())bodyTick(q,dt);for(const o of G.parts.slice()){partTick(o,dt);if(o.rest&&o.fade===undefined&&o.t>C.last.body*.8&&Math.hypot(o.p.x-E.camera.position.x,o.p.z-E.camera.position.z)>C.last.away*.7)o.fade=1;}
  dropsTick(dt);eyeT-=dt;if(eyeT<=0&&G.bodies.length){eyeT=.35;eyes();}G.stat.ms=performance.now()-t0;}
// (the shaders of all this are built before the first shot, not at it; and the wounds' models come after the start)
function prep(){if(!D('NPC_T').length||!E.peds.some(q=>q.pm))return;G.ready=true;const L=new T.GLTFLoader();E.mobLoader(L);L.load('assets/gore/caps.glb',g=>{g.scene.updateMatrixWorld(true);g.scene.traverse(m=>{if(!m.isMesh)return;CAP[m.name]=m.geometry;CAP.mat=m.material;});CAP.mat.envMapIntensity=.45;CAP.mat.color.setRGB(.36,.30,.28);CAP.ok=G.ok=true;},undefined,e=>console.warn('gore: caps',e));
  drops();splats();pools();warm();}
function warm(){const q=E.peds.find(q=>q.pm&&/^PP_/.test(skins(q.pm.p)[0].material.name)),W=D('warmMat');if(!q||!W)return;const m=skins(q.pm.p)[0],U=unis();try{const a=coat(m.material,U),b=coat(m.material,U,true);W({isSkinnedMesh:true,geometry:m.geometry,skeleton:m.skeleton,receiveShadow:true},a);W({geometry:m.geometry,receiveShadow:true},b);for(const o of [DR.m,SP.m,PO.m])W(o,o.material);G.keep=[a,b];}catch(e){console.warn('gore: warm',e);}}
function init(e){E=e;G.E=e;M=e.MOBILE?1:0;if(!G.on)return;try{E.dev('DOLL_MAX='+(M?5:9)+';DOLL_R=90');}catch(x){console.warn('gore: dolls',x);}
  const gq=E.$('gq');if(gq){const d=document.createElement('div');d.id='gg';d.setAttribute('role','group');d.setAttribute('aria-label','דם ופגיעות');d.innerHTML='<span>דם ופגיעות</span>'+[['full','מלא'],['nocut','בלי תלישה'],['off','כבוי']].map(([k,n])=>`<button type="button" data-g="${k}">${n}</button>`).join('');gq.after(d);const sh=()=>d.querySelectorAll('button').forEach(b=>{b.classList.toggle('active',b.dataset.g===G.mode);b.setAttribute('aria-pressed',b.dataset.g===G.mode);});d.querySelectorAll('button').forEach(b=>b.onclick=()=>{G.set(b.dataset.g);sh();});sh();}}
})();

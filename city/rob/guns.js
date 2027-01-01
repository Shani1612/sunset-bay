// The guns as things (off with ?rob=0): loading the four models (blender/make_guns.py), their sizes and manners, a gun in somebody's hands.
// In a gun's own axes x is toward the muzzle, y up, z to the shooter's right; its origin is in the fist that holds it.
(function(){'use strict';
const T=THREE;
// how each one is: shots a minute, its magazine, how far a shot goes astray (degrees: aimed, from the hip), the kick (the camera's rise and its
// sway, in degrees), the damage, the reload's length in seconds; long: two hands and the shoulder
const KINDS={
  pistol:{he:'אקדח 9 מ"מ',file:'pistol',mag:17,rpm:380,auto:false,spread:[0.35,1.5],kick:[1.15,0.45],dmg:26,rel:1.5,long:false,price:900,ammo:60,pack:34,back:0.05,slideT:0.07,pitch:1,cal:'9'},
  smg:{he:'תת-מקלע',file:'smg',mag:32,rpm:600,auto:true,spread:[0.7,2.1],kick:[0.5,0.55],dmg:17,rel:2.0,long:true,price:2600,ammo:90,pack:64,back:0.028,slideT:0.05,pitch:1.12,cal:'9'},
  shotgun:{he:'רובה ציד',file:'shotgun',mag:6,rpm:68,auto:false,pump:true,pellets:9,spread:[1.9,2.6],kick:[3.4,0.8],dmg:15,rel:0.62,shells:true,long:true,price:3200,ammo:70,pack:12,back:0.085,slideT:0.42,pitch:0.62,cal:'12'},
  rifle:{he:'רובה סער',file:'rifle',mag:30,rpm:700,auto:true,spread:[0.3,1.7],kick:[0.62,0.4],dmg:31,rel:2.2,long:true,price:5800,ammo:150,pack:60,back:0.034,slideT:0.045,pitch:0.86,cal:'556'}};
for(const k in KINDS)KINDS[k].k=k;
const ORDER=['pistol','smg','shotgun','rifle'],MODEL={};let E=null;const lerp=(a,b,t)=>a+(b-a)*t,sm=(a,b,x)=>{const t=x<a?0:x>b?1:(x-a)/(b-a);return t*t*(3-2*t);};
function load(k){const K=KINDS[k];if(MODEL[k])return MODEL[k];return MODEL[k]=new Promise((ok,no)=>{const L=new T.GLTFLoader();E.mobLoader(L);L.load('assets/guns/'+K.file+'.glb',g=>{const P={},SK=[];let info=null;
    g.scene.traverse(o=>{if(o.userData.hold)SK.push(JSON.parse(o.userData.hold));if(!o.isMesh)return;P[o.name]=o;if(o.userData.gun)info=JSON.parse(o.userData.gun);const m=o.material;if(!m.userData.g){m.userData.g=1;m.envMapIntensity=1.5;      // (the game's tone curve eats the darks: a black gun lifted back to what Blender shows)
      m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\ndiffuseColor.rgb=pow(diffuseColor.rgb,vec3(0.83))*0.95;');};m.customProgramCacheKey=()=>'robgun';for(const t of [m.map,m.normalMap,m.roughnessMap])if(t)t.anisotropy=E.MOBILE?2:6;}o.castShadow=true;o.receiveShadow=true;});
    // (the two sockets: where each hand stands on it and its fingers, for the two kinds of body)
    info.hold={};for(const q of SK)for(const n in q.rigs)info.hold[n]=Object.assign(info.hold[n]||{},q.rigs[n]);
    const M={k,K,P,info,mat:P.body.material},mid=(n,f)=>{const q=P[n];if(!q)return null;q.geometry.computeBoundingBox();const B=q.geometry.boundingBox;return f(B).add(q.position);};
    // (where a hand takes the magazine, in the gun's space, and what it pulls: the slide's back, the handle)
    M.magG=k==='shotgun'?null:mid('mag',B=>new T.Vector3((B.min.x+B.max.x)/2,lerp(B.min.y,B.max.y,0.3),0));if(M.magG&&k==='rifle')M.magG.x=mid('mag',B=>new T.Vector3(lerp(B.min.x,B.max.x,0.6),0,0)).x;
    M.pull=k==='pistol'?mid('slide',B=>new T.Vector3(B.min.x+0.022,B.max.y-0.004,0)):k==='shotgun'?null:mid('charge',B=>B.getCenter(new T.Vector3()));M.icon=icon(P.far.geometry);MODEL[k].m=M;ok(M);},undefined,e=>{delete MODEL[k];no(e);});});}
// its outline from the side, white, for the screen
function icon(g){const A=g.attributes.position,I=g.index,c=document.createElement('canvas');g.computeBoundingBox();const B=g.boundingBox,w=B.max.x-B.min.x,h=B.max.y-B.min.y,S=250/w;c.width=256;c.height=Math.ceil(h*S)+6;const x=c.getContext('2d');x.fillStyle=x.strokeStyle='#fff';x.lineWidth=2.6;
  for(let i=0;i<I.count;i+=3){x.beginPath();for(let k=0;k<3;k++){const v=I.getX(i+k);x[k?'lineTo':'moveTo']((A.getX(v)-B.min.x)*S+3,(B.max.y-A.getY(v))*S+3);}x.closePath();x.fill();x.stroke();}return c.toDataURL();}
const model=k=>MODEL[k]&&MODEL[k].m||null;
// a gun to hold: near, its parts (they move); far, one light mesh
function make(k){const M=model(k);if(!M)return null;const g=new T.Group(),near=new T.Group(),parts={};
  for(const n in M.P)if(n!=='far'){const s=M.P[n],o=new T.Mesh(s.geometry,s.material);o.position.copy(s.position);o.castShadow=true;o.receiveShadow=true;o.userData.p0=s.position.clone();near.add(o);parts[n]=o;}
  const f=M.P.far,far=new T.Mesh(f.geometry,f.material);far.castShadow=true;far.visible=false;g.add(near,far);
  if(k==='shotgun')parts.mag.visible=false;      // (the loose shell)
  return {k,K:M.K,M,g,near,far,parts,info:M.info,slide:0,lod:0};}
// the near one or the far one; the parts' places (s: how far the slide, the bolt or the pump is back, 0 to 1; m: the magazine's way out in metres)
function setLod(G,far){if(G.lod===far)return;G.lod=far;G.near.visible=!far;G.far.visible=!!far;}
function setParts(G,s,m,trig,at){const P=G.parts,I=G.info,back=I.slide*s;
  for(const n of ['slide','bolt','charge','pump'])if(P[n]){const on=n==='charge'?(G.K.file==='smg'?s:0):s;P[n].position.x=P[n].userData.p0.x+(n==='charge'?I.slide*on:back);}
  if(G.k==='pistol'&&P.sights)P.sights.position.x=P.sights.userData.p0.x+back;
  if(P.mag&&G.k!=='shotgun'){const d=I.magdir;P.mag.position.copy(P.mag.userData.p0).addScaledVector(_v.set(d[0],d[1],d[2]).normalize(),m||0);if(at)P.mag.position.copy(P.mag.userData.p0).add(at);P.mag.visible=m>=0;}
  if(G.k==='shotgun'){P.mag.visible=!!at;if(at)P.mag.position.copy(at);}
  if(P.trigger)P.trigger.rotation.z=(trig||0)*0.3;}
const _v=new T.Vector3(),_g=new T.Vector3(),_iq=new T.Quaternion(),_w=new T.Vector3();
// ---- the reload, by its time (c.t): where the left hand is, and the magazine with it. The pistol's drops out by itself, a long gun's is pulled; a new
// one from the belt, in; then the slide or the handle back and let go. The shotgun's: a shell from the belt into the port, each on its own
const TL={pistol:{pull:0,out:0.10,belt:0.40,near:0.72,inn:0.92,rack0:1.06,rack1:1.20,rack2:1.27},smg:{pull:0.20,out:0.38,belt:0.76,near:1.14,inn:1.28,rack0:1.50,rack1:1.66,rack2:1.73},rifle:{pull:0.22,out:0.42,belt:0.84,near:1.26,inn:1.42,rack0:1.66,rack1:1.83,rack2:1.90}};
function path(out,K,t){let i=0;while(i<K.length-2&&t>K[i+1][0])i++;const a=K[i],b=K[i+1];return out.copy(a[1]).lerp(b[1],sm(a[0],b[0],t));}
const _k=Array.from({length:9},()=>new T.Vector3());
function loadHand(g,c,P,Q,D,U,R,lp,H,A,ld,ms){const M=g.G.M,I=M.info,t=c.t,L=(o,v)=>o.copy(v).applyQuaternion(Q).add(P),rest=_k[0].copy(lp),belt=_k[1].copy(c.belt);c.at=null;_iq.copy(Q).invert();
  if(g.G.k==='shotgun'){const q=I.load||[0.06,-0.02,0],port=L(_k[2],_w.set(q[0],q[1]-0.03,q[2])),inn=L(_k[3],_w.set(q[0]+0.035,q[1]-0.004,q[2])),u=c.t/c.T;
    path(lp,[[0,c.first?rest:inn],[0.34,belt],[0.72,port],[0.92,inn],[1,inn]],u);g.rk=0.9;g.rest=c.first?1-sm(0,0.15,u):0;H.copy(U).multiplyScalar(0.55).addScaledVector(D,0.7).addScaledVector(R,0.35);A.copy(D).multiplyScalar(0.6).addScaledVector(U,-0.5).addScaledVector(R,-0.6);
    if(u>0.34&&u<0.90){      // (the shell: between the thumb and the first finger)
      _g.copy(H).normalize();_w.copy(A).addScaledVector(_g,-A.dot(_g)).normalize();c.at=c._at=(c._at||new T.Vector3()).copy(lp).sub(P).addScaledVector(_w,0.030);_w.cross(_g);c.at.addScaledVector(_w,0.022).applyQuaternion(_iq);}return;}
  const T0=TL[g.G.k],d=_g.set(I.magdir[0],I.magdir[1],I.magdir[2]).normalize(),mg=ms?ms.palm:M.magG,W=L(_k[2],mg),O=L(_k[3],_w.copy(mg).addScaledVector(d,0.17)),C=L(_k[4],_w.copy(M.pull)),B=L(_k[5],_w.copy(M.pull).add(new T.Vector3(I.slide,0,0))),e=c.T;
  if(g.G.k==='pistol')path(lp,[[0,rest],[T0.belt,belt],[T0.near,O],[T0.inn,W],[T0.rack0,C],[T0.rack1,B],[T0.rack2,_k[6].copy(B).addScaledVector(D,-0.03)],[e,rest]],t);
  else path(lp,[[0,rest],[T0.pull,W],[T0.out,O],[T0.belt,belt],[T0.near,O],[T0.inn,W],[T0.rack0,C],[T0.rack1,B],[T0.rack2,_k[6].copy(B).addScaledVector(D,-0.03)],[e,rest]],t);
  // the palm: up under the magazine, over the slide, round the handle
  const up=sm(0.02,T0.pull+0.08,t)*(1-sm(T0.inn,T0.rack0,t)),ov=sm(T0.inn,T0.rack0,t)*(1-sm(T0.rack2,e,t));
  if(ms){H.lerp(_w.copy(ms.h).applyQuaternion(Q),up);A.lerp(_w.copy(ms.a).applyQuaternion(Q),up);}else{H.lerp(_w.copy(U).multiplyScalar(0.35).addScaledVector(R,0.85).addScaledVector(D,0.2),up);A.lerp(_w.copy(D).addScaledVector(U,0.1),up);}
  // (the fingers: closed on the magazine while it is in the hand, a pinch on the slide or the handle, at rest on the gun before and after)
  g.mg=Math.max(T0.pull?sm(T0.pull-0.08,T0.pull,t)*(1-sm(T0.out,T0.out+0.1,t)):0,sm(T0.belt-0.08,T0.belt,t)*(1-sm(T0.inn,T0.inn+0.08,t)));g.rk=ov;g.rest=Math.max(1-sm(0,0.10,t),sm(e-0.14,e,t));
  H.lerp(_w.copy(R).multiplyScalar(0.9).addScaledVector(D,0.15).addScaledVector(U,0.1),ov);A.lerp(_w.copy(g.G.k==='pistol'?D:U).multiplyScalar(g.G.k==='pistol'?-0.9:0.8).addScaledVector(g.G.k==='pistol'?U:D,0.3),ov);
  // the magazine: in, coming out with the hand, gone, new in the hand, in
  if(t<T0.out){c.mag=g.G.k==='pistol'?0.17*Math.pow(t/T0.out,2):0.17*sm(T0.pull,T0.out,t);}
  else if(t<T0.belt+0.02){c.mag=-1;if(!c.fell){c.fell=true;ROB.magFall(g);}}
  else if(t<T0.inn){c.mag=0;c.at=c._at=(c._at||new T.Vector3()).copy(lp).sub(P).applyQuaternion(_iq).sub(mg);}
  else{c.mag=0;if(!c.in){c.in=true;ROB.magIn(g);}}
  c.slide=sm(T0.rack0,T0.rack1,t)*(1-sm(T0.rack1+0.03,T0.rack2,t));if(t>T0.rack1&&!c.rk){c.rk=true;ROB.snd&&ROB.snd('rack',g.at);}}
window.ROBG={KINDS,ORDER,init(e){E=e;},load,model,make,setLod,setParts,loadHand};
})();

// How a gun is held (off with ?rob=0): one more layer on the bones after the walk and the fights (fightPose in index.html). The gun's place comes first, in
// the body's own space (x to the left, y up, z ahead); then the trunk, the head, the arms to it (two bones and an elbow's way), the hands, the fingers.
// The stances, and their times, are read off GTA VI's own film (ROBBERY_LOG.md): ready low across the chest, aiming with the stock in the shoulder
// and the right elbow out, a pistol in both hands ahead of the eyes.
(function(){'use strict';
const T=THREE,G=window.ROBG;let E=null;
const clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,t)=>a+(b-a)*t,smooth=(a,b,x)=>{const t=clamp((x-a)/(b-a),0,1);return t*t*(3-2*t);};
const V=(x,y,z)=>new T.Vector3(x,y,z),_a=V(),_b=V(),_c=V(),_d=V(),_e=V(),_f=V(),_m=new T.Matrix4(),_q=new T.Quaternion(),_q2=new T.Quaternion(),_fa=new Float64Array(4);
// a gun's turn from the way of its muzzle and the way of its top
function basis(out,f,u){_a.copy(f).normalize();_c.crossVectors(_a,u).normalize();_b.crossVectors(_c,_a);_m.makeBasis(_a,_b,_c);return out.setFromRotationMatrix(_m);}
// the hand as it grows: the fingers' way (h), from the little finger to the first (a), and where a thing lies in the palm, all in the hand bone's space
function handOf(r,p,s){const k='hf'+s;if(r[k])return r[k];const sd=s?'_R':'_L',B=n=>p.root.getObjectByName(n+'01'+sd),I=B('index'),M=B('middle'),K=B('pinky');if(!I||!M||!K)return null;
  const mid=M.position.clone().multiplyScalar(r.s),h=mid.clone().normalize(),a=I.position.clone().sub(K.position);a.addScaledVector(h,-a.dot(h)).normalize();const m=V().crossVectors(a,h);let sg=1;
  const f=p.rig.fin.find(x=>x.b===I),q=I.quaternion;if(V(0,0,1).applyQuaternion(q).dot(m)<0){m.negate();sg=-1;}
  const L=new T.Matrix4().makeBasis(h,a,m),iq=new T.Quaternion().setFromRotationMatrix(L.determinant()<0?new T.Matrix4().makeBasis(h,a,m.clone().negate()):L).invert();
  return r[k]={h,a,m,sg,iq,len:mid.length(),c:mid.clone().multiplyScalar(0.86).addScaledVector(m,0.026)};}
// the hand bone's turn for fingers along H and the first finger on the side A
function handQ(h,H,A,out){_a.copy(H).normalize();_b.copy(A).addScaledVector(_a,-_a.dot(A)).normalize();_c.crossVectors(_b,_a).multiplyScalar(h.sg);if(_d.crossVectors(_a,_b).dot(_c)<0)_c.negate();_m.makeBasis(_a,_b,_c);return out.setFromRotationMatrix(_m).multiply(h.iq);}
const wq=(r,i,q)=>q.set(r.W[i*4],r.W[i*4+1],r.W[i*4+2],r.W[i*4+3]),px=(r,i,v)=>v.set(r.X[i*3],r.X[i*3+1],r.X[i*3+2]);
function turnBone(r,L,h,i,q){_fa[0]=q.x;_fa[1]=q.y;_fa[2]=q.z;_fa[3]=q.w;E.worldTurn(r,L,i,_fa);E.rigFK(r,L,h);}
const _u=V(),_w=V(),_s=V(),_p=V(),_t=V(),_x=V(),_hq=new T.Quaternion(),_r1=new T.Quaternion(),_r2=new T.Quaternion();
// an arm (from its upper bone a) to a place for the wrist with the elbow toward a way, and the hand turned; w: how much of it
function armTo(r,L,h,a,to,pole,hq,w){if(w<0.01)return;const S=px(r,a,_s),l1=px(r,a+1,_u).distanceTo(S),l2=px(r,a+2,_w).distanceTo(_u),T0=_p.copy(px(r,a+2,_w)).lerp(to,w),d=_t.copy(T0).sub(S),n=clamp(d.length(),Math.abs(l1-l2)+0.02,(l1+l2)*0.998);d.normalize();
  const c=clamp((l1*l1+n*n-l2*l2)/(2*l1*n),-1,1),x=_x.copy(pole).addScaledVector(d,-pole.dot(d)).normalize();if(w<1){const o=px(r,a+1,_e).sub(S);o.addScaledVector(d,-o.dot(d)).normalize();x.lerp(o,1-w).normalize();}
  const el=_f.copy(S).addScaledVector(d,l1*c).addScaledVector(x,l1*Math.sqrt(1-c*c)),h0=wq(r,a+2,_r2).clone();
  _q.setFromUnitVectors(px(r,a+1,_e).sub(S).normalize(),_w.copy(el).sub(S).normalize());turnBone(r,L,h,a,_q);
  const wr=_w.copy(S).addScaledVector(d,n),e2=px(r,a+1,_u);_q.setFromUnitVectors(px(r,a+2,_e).sub(e2).normalize(),wr.sub(e2).normalize());turnBone(r,L,h,a+1,_q);
  // the hand, and half its roll taken by the forearm so the wrist isn't wrung
  const want=_hq.copy(h0).slerp(hq,w),ax=px(r,a+2,_e).sub(px(r,a+1,_u)).normalize(),rel=_q2.copy(wq(r,a+1,_r1)).multiply(rest(r,a+1,a+2)).invert().premultiply(want),tw=2*Math.atan2(rel.x*ax.x+rel.y*ax.y+rel.z*ax.z,rel.w);
  _q.setFromAxisAngle(ax,clamp(Math.atan2(Math.sin(tw),Math.cos(tw)),-2.2,2.2)*0.55);turnBone(r,L,h,a+1,_q);
  const now=wq(r,a+2,_r1);_q.copy(want).multiply(now.clone().invert());turnBone(r,L,h,a+2,_q);}
function rest(r,p,i){const k='rl'+i;if(r[k])return r[k];const A=new T.Quaternion(r.R[p*4],r.R[p*4+1],r.R[p*4+2],r.R[p*4+3]),B=new T.Quaternion(r.R[i*4],r.R[i*4+1],r.R[i*4+2],r.R[i*4+3]);return r[k]=A.invert().multiply(B);}
// the way a bone's own front looks now
function front(r,i,out){_q.set(-r.R[i*4],-r.R[i*4+1],-r.R[i*4+2],r.R[i*4+3]);out.set(0,0,1).applyQuaternion(_q);return out.applyQuaternion(wq(r,i,_q2));}
function topOf(r,i,out){_q.set(-r.R[i*4],-r.R[i*4+1],-r.R[i*4+2],r.R[i*4+3]);out.set(0,1,0).applyQuaternion(_q);return out.applyQuaternion(wq(r,i,_q2));}
// ---- the stances: where the gun is (its fist, or its butt against the shoulder), the muzzle's way, its top's way
const UP=V(0,1,0);
function stance(r,S,K,I,st,pit,o){const sh=px(r,15,_s),sl=px(r,7,_w),nk=px(r,4,_p),ce=Math.cos(pit),se=Math.sin(pit),P=o.P,D=o.D,U=o.U;
  if(st==='aim'&&!K.long){D.set(0,se,ce);P.set(nk.x-0.035,nk.y+0.085,nk.z).addScaledVector(D,0.50);P.y-=0.03;U.set(0.03,1,0);return;}
  if(st==='aim'){D.set(0.012,se,ce);const b=I.butt;U.set(-0.06,1,0);basis(o.Q,D,U);
    if(b){P.set(sh.x+0.045,sh.y+0.055,sh.z+0.075).sub(_d.set(b[0],b[1],b[2]).applyQuaternion(o.Q));P.y+=0.05;P.x+=0.022;}else P.set(nk.x-0.07,nk.y-0.04,nk.z).addScaledVector(D,0.33);return;}
  if(st==='low'&&!K.long){D.set(0.10,-0.52,0.85);P.set(nk.x-0.05,nk.y-0.34,nk.z+0.30);U.set(0,1,0.3);return;}
  if(st==='low'){D.set(0.60,-0.50,0.60);U.set(-0.10,0.9,0.35);const b=I.butt;basis(o.Q,D,U);if(b)P.set(sh.x+0.055,sh.y-0.03,sh.z+0.10).sub(_d.set(b[0],b[1],b[2]).applyQuaternion(o.Q));else P.set(nk.x-0.10,nk.y-0.30,nk.z+0.22);return;}
  if(st==='run'){D.set(0.72,0.50,0.30);U.set(-0.2,0.5,0.85);P.set(nk.x-0.19,nk.y-0.36,nk.z+0.21);return;}
  if(st==='load'&&!K.long){D.set(0.34,0.30,0.9);U.set(-0.45,1,-0.2);P.set(nk.x-0.07,nk.y-0.17,nk.z+0.34);return;}
  if(st==='load'){D.set(0.30,0.16,0.94);U.set(-0.5,1,0);P.set(nk.x-0.12,nk.y-0.24,nk.z+0.24);return;}
}
const NEW=()=>({P:V(),Q:new T.Quaternion(),D:V(),U:V(0,1,0)});
// ---- the layer itself. e.gun: {G the thing in the hand, aim 0..1, pit, run, kick, load {t,T,...}, trig}
function hold(r,p,e,dt,o,L,h){const g=e.gun;if(!g||!g.G)return;const K=g.G.K,I=g.G.info,R=handOf(r,p,1),Lh=handOf(r,p,0);if(!R||!Lh)return;
  if(g.G.g.parent!==p.g)p.g.add(g.G.g);const S=g.S||(g.S={P:null,Q:new T.Quaternion(),hl:1,hr:1,tw:0,LP:V(),LQ:new T.Quaternion()}),A=NEW_A,pit=g.pit||0;
  const down=e.kn||e.down>0||e.F&&e.F.doll,up=down?0:1;S.w=(S.w===undefined?up:S.w)+(up-(S.w||0))*Math.min(1,dt*9);const w=S.w;
  E.rigFK(r,L,h);
  // standing and aiming: the left foot ahead, the right one back and out, the knees a little bent
  {const k=smooth(0,1,g.aim||0)*w*(1-smooth(0.15,0.8,o.speed||0))*(o.ground===false?0:1);S.ft=(S.ft||0)+(k-(S.ft||0))*Math.min(1,dt*7);if(S.ft>0.01){const f=S.ft,X=r.X,l=[X[36],X[37],X[38]],q=[X[60],X[61],X[62]];h[1]-=0.035*f;h[2]+=0.01*f;E.rigFK(r,L,h);E.legTo(r,L,h,10,l[0]+0.03*f,l[1],l[2]+0.15*f);E.rigFK(r,L,h);E.legTo(r,L,h,18,q[0]-0.05*f,q[1],q[2]-0.13*f);E.rigFK(r,L,h);}}
  // the trunk: for a long gun the left shoulder comes ahead; bent with the aim
  const ai=smooth(0,1,g.aim||0),ld=smooth(0,1,g.ld=clamp((g.ld||0)+(g.load&&(g.load.shells||g.load.t<g.load.T-0.2)?1:-1)*dt*6,0,1)),run=(g.run||0)*(1-ai);
  const ty=(K.long?-0.50*ai-0.26*(1-ai)*(1-run):-0.10*ai),tp=pit*0.55*ai-(K.long?0.10:0.05)*ai-run*0;
  {const f=front(r,3,_a).clone(),y0=Math.atan2(f.x,f.z),p0=Math.asin(clamp(f.y,-1,1)),k=w*Math.max(ai,(1-run)*0.75),dy=Math.atan2(Math.sin(ty-y0),Math.cos(ty-y0))*k,dp=(tp-p0)*k*Math.max(ai,0.4);
    for(const [i,c] of [[1,0.3],[2,0.35],[3,0.35]]){_q.setFromAxisAngle(UP,dy*c);_q2.setFromAxisAngle(_d.set(Math.cos(ty),0,-Math.sin(ty)),-dp*c);_q.multiply(_q2);turnBone(r,L,h,i,_q.clone());}}
  // the gun's place: between the stances by their weights
  const sg=ld>0.5?'load':ai>0.02&&run<0.5?null:null;stance(r,S,K,I,'low',pit,A[0]);A[0].w=(1-ai)*(1-run);stance(r,S,K,I,'aim',pit,A[1]);A[1].w=ai;stance(r,S,K,I,'run',pit,A[2]);A[2].w=run;stance(r,S,K,I,'load',pit,A[3]);
  let W=0;const P=_P.set(0,0,0),Q=_Q;let first=true;for(let i=0;i<3;i++){const a=A[i];if(a.w<0.002)continue;basis(a.Q,a.D,a.U);W+=a.w;P.addScaledVector(a.P,a.w);if(first){Q.copy(a.Q);first=false;}else Q.slerp(a.Q,a.w/W);}P.multiplyScalar(1/W);
  if(ld>0){basis(A[3].Q,A[3].D,A[3].U);P.lerp(A[3].P,ld);Q.slerp(A[3].Q,ld);}
  // (eased, so that no change of stance jumps; while aiming it follows at once)
  if(!S.P){S.P=P.clone();S.Q.copy(Q);}else{const k=Math.min(1,dt*lerp(13,34,ai));S.P.lerp(P,k);S.Q.slerp(Q,k);}
  // the kick: back and up, in the hands
  const kk=g.kick||0;_D.set(1,0,0).applyQuaternion(S.Q);_U.set(0,1,0).applyQuaternion(S.Q);_R.set(0,0,1).applyQuaternion(S.Q);P.copy(S.P).addScaledVector(_D,-K.back*kk);Q.copy(S.Q);
  if(kk>0.001){_q.setFromAxisAngle(_R,(K.long?0.045:0.16)*kk);Q.premultiply(_q);_D.applyQuaternion(_q);_U.applyQuaternion(_q);}
  // running with a pistol: it is in the right hand alone, the arms go as they run
  const free=K.long?0:run;
  // the head: along the barrel, the cheek to the stock
  {const f=front(r,5,_a).clone(),want=_b.set(0,Math.sin(pit)*ai,1).normalize();_q.setFromUnitVectors(f,want);_q2.identity().slerp(_q,w*Math.max(ai,(1-run)*0.6));const q=_q2.clone();_q.identity().slerp(q,0.45);const q1=_q.clone();turnBone(r,L,h,4,q1);_q.copy(q).multiply(q1.invert());turnBone(r,L,h,5,_q.clone());
    if(K.long&&ai>0.01){_q.setFromAxisAngle(_d.set(1,0,0),0.16*ai*w);turnBone(r,L,h,4,_q.clone());_q.setFromAxisAngle(_d.set(1,0,0),-0.10*ai*w);turnBone(r,L,h,5,_q.clone());_q.setFromAxisAngle(want,0.27*ai*w);turnBone(r,L,h,5,_q.clone());}}
  // the right hand: round the grip, the fist's own middle on the gun's origin
  const sl=K.grip===undefined?0.38:K.grip;_H.copy(_D).multiplyScalar(Math.cos(sl)).addScaledVector(_U,-Math.sin(sl));_A.copy(_U).multiplyScalar(Math.cos(sl)).addScaledVector(_D,Math.sin(sl));handQ(R,_H,_A,_hR);
  _T.copy(R.c).applyQuaternion(_hR);_T.negate().add(P).addScaledVector(_D,-0.004);const pr=K.long?_p1.set(-1,lerp(-0.9,-0.42,ai),-0.25):_p1.set(-0.62,-1,-0.1);armTo(r,L,h,15,_T,pr,_hR,w*(1-free));
  // the left: under the handguard, or over the other hand; in a reload it goes its own way
  const c=g.load,lw=g.one?0:w*(1-free);let hand2=I.hand2;
  if(K.long){_lp.set(hand2[0],hand2[1],hand2[2]).applyQuaternion(Q).add(P);if(g.pumpBack)_lp.addScaledVector(_D,-0.08*g.pumpBack);_H.copy(_R).multiplyScalar(0.80).addScaledVector(_D,0.50).addScaledVector(_U,0.30);_A.copy(_D).addScaledVector(_R,-0.45);}
  else{_lp.copy(P).addScaledVector(_D,0.022).addScaledVector(_R,-0.016).addScaledVector(_U,-0.012);_H.copy(_D).multiplyScalar(0.80).addScaledVector(_R,0.55).addScaledVector(_U,-0.25);_A.copy(_U).addScaledVector(_D,0.3);}
  handQ(Lh,_H,_A,_hL);
  if(c){c.belt=c.belt||V();c.belt.copy(px(r,0,_x)).add(_d.set(0.17,0.03,0.10));G.loadHand(g,c,P,Q,_D,_U,_R,_lp,_H,_A,ld);handQ(Lh,_H,_A,_q2);_hL.slerp(_q2,1);}
  _T.copy(Lh.c).applyQuaternion(_hL);_T.negate().add(_lp);armTo(r,L,h,7,_T,K.long?_p1.set(0.55,-1,-0.05):_p1.set(0.7,-1,-0.1),_hL,lw);
  // where the right hand ended (or the running arm's own place) is where the gun is
  const hq=wq(r,17,_hq),ho=px(r,17,_x);if(w*(1-free)<0.995){_a.copy(R.h).applyQuaternion(hq);_b.copy(R.a).applyQuaternion(hq);_H.copy(_a).multiplyScalar(Math.cos(sl)).addScaledVector(_b,Math.sin(sl));_A.copy(_b).multiplyScalar(Math.cos(sl)).addScaledVector(_a,-Math.sin(sl));basis(_q2.clone(),_H,_A);Q.copy(basis(new T.Quaternion(),_H.clone(),_A.clone()));}
  P.copy(R.c).applyQuaternion(hq).add(ho).addScaledVector(_D.set(1,0,0).applyQuaternion(Q),0.004);
  const s=g.G.g;s.position.copy(P);s.quaternion.copy(Q);s.visible=true;G.setParts(g.G,Math.max(g.slide||0,c&&c.slide||0),c?c.mag||0:0,g.trig||0,c&&c.at||null);}
// both hands up beside the head, the palms ahead (e.hup 0..1: how far up)
function hands(r,p,e,L,h){const R=handOf(r,p,1),l=handOf(r,p,0);if(!R||!l||e.kn)return;const w=smooth(0,1,e.hup);E.rigFK(r,L,h);const sh=(e.ph||0)*6.28,t=performance.now()/1000;for(const s of [0,1]){const a=s?15:7,S0=px(r,a,_s),q=s?-1:1,to=V(S0.x+q*0.17,S0.y+0.30+0.012*Math.sin(t*2.1+sh+s),S0.z+0.10);_H.set(q*0.10,1,-0.06);_A.set(-q,0.1,0);handQ(s?R:l,_H,_A,_hR);armTo(r,L,h,a,to,_p1.set(q*1,-0.75,-0.25),_hR.clone(),w);}}
// down on the haunches, the back bent and the hands over the head (e.duck 0..1)
function duck(r,p,e,L,h){const R=handOf(r,p,1),l=handOf(r,p,0);if(!R||!l||e.kn)return;const w=smooth(0,1,e.duck);E.rigFK(r,L,h);const X=r.X,a=[X[36],X[37],X[38]],b=[X[60],X[61],X[62]];h[1]-=.50*w;h[2]-=.10*w;E.rigFK(r,L,h);E.legTo(r,L,h,10,a[0]+.05*w,a[1],a[2]+.10*w);E.rigFK(r,L,h);E.legTo(r,L,h,18,b[0]-.05*w,b[1]+.03*w,b[2]-.16*w);E.rigFK(r,L,h);
  for(const i of [1,2,3]){_q.setFromAxisAngle(_d.set(1,0,0),.27*w);turnBone(r,L,h,i,_q.clone());}_q.setFromAxisAngle(_d.set(1,0,0),.35*w);turnBone(r,L,h,4,_q.clone());const hd=px(r,5,_s).clone();for(const s of [0,1]){const q=s?-1:1,to=V(hd.x+q*.10,hd.y+.10,hd.z-.02);_H.set(-q*.75,.35,-.2);_A.set(0,.2,1);handQ(s?R:l,_H,_A,_hR);armTo(r,L,h,s?15:7,to,_p1.set(q*1,-.1,.5),_hR.clone(),w);}}
// the long gun he isn't holding: on his back, muzzle down to the left hip, on a strap over the right shoulder (it goes with the chest's own bone)
let STRAP=null;function strap(){if(STRAP)return STRAP;const C=V(0,-.02,.055),n=V(.86,.50,0).normalize(),a=V(-.50,.86,0).normalize(),N=40,ps=[],ix=[];for(let i=0;i<=N;i++){const t=i/N*6.2832,c=Math.cos(t),s=Math.sin(t),k=Math.pow(Math.pow(Math.abs(c),2.5)+Math.pow(Math.abs(s),2.5),-1/2.5),q=C.clone().addScaledVector(a,c*k*(c>0?SH.up:SH.dn));q.z+=s*k*(s>0?SH.f-.028*Math.max(0,c*k):SH.b);
    for(const e of [-.017,.017])ps.push(q.x+n.x*e,q.y+n.y*e,q.z);if(i<N){const b=i*2;ix.push(b,b+1,b+2,b+2,b+1,b+3);}}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(ps,3));g.setIndex(ix);g.computeVertexNormals();return STRAP={g,m:new T.MeshStandardMaterial({color:0x040404,roughness:1,envMapIntensity:.25,side:T.DoubleSide})};}
const SH={up:.222,dn:.30,f:.182,b:.145,P:[-.03,.10,-.105],D:[.50,-.86,.03],U:[-.86,-.50,0]};
function sling(p,G0){const o=p.sling;if(o&&(!G0||o.userData.G!==G0)){if(o.parent)o.parent.remove(o);p.sling=null;}if(!G0||p.sling)return;const r=p.rig,b=p.root.getObjectByName('spine03');if(!b)return;const g=new T.Group();g.userData.G=G0;const s=strap();STRAP=null;const m=new T.Mesh(s.g,s.m);m.castShadow=true;const h=G0.g;
  basis(h.quaternion,V(...SH.D),V(...SH.U));h.position.set(...SH.P).addScaledVector(V(...SH.D),{shotgun:.11,smg:.04}[G0.k]||0);h.visible=true;G.setParts(G0,0,0,0,null);g.add(m,h);g.quaternion.set(-r.R[12],-r.R[13],-r.R[14],r.R[15]);g.scale.setScalar(1/r.s);b.add(g);p.sling=g;}
const NEW_A=[NEW(),NEW(),NEW(),NEW()],_P=V(),_Q=new T.Quaternion(),_D=V(),_U=V(),_R=V(),_H=V(),_A=V(),_T=V(),_lp=V(),_p1=V(),_hR=new T.Quaternion(),_hL=new T.Quaternion();
// how far a finger is closed (k: its place in the list, 3 bones a finger, left hand first): the first finger on the trigger's side stays straighter
const CL={R:[0.34,0.62,0.66,0.70,0.45],L:[0.52,0.55,0.58,0.6,0.35]},CP={R:[0.34,0.62,0.66,0.70,0.45],L:[0.55,0.6,0.62,0.64,0.4]};
function finger(e,k){const g=e.gun,C=g.G.K.long?CL:CP,R=k>=15,f=Math.floor((k%15)/3),w=g.S?g.S.w:1;if(!R&&(g.one||!g.G.K.long&&(g.run||0)>0.5))return 0.25*w;let v=C[R?'R':'L'][f];if(R&&f===0)v=lerp(0.18,0.42,Math.max(g.trig||0,(g.aim||0)*0.6));return v*w;}
window.ROBH={init(e){E=e;},hold,hands,duck,sling,SH,finger,basis};
})();

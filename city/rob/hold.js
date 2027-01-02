// How a gun is held (off with ?rob=0): one more layer on the bones after the walk and the fights (fightPose in index.html). Each gun's file says where the
// two hands stand on it and how every finger is bent (socket_R, socket_L: found by closing the real hands on the real gun, blender/guns/hold.py). Here the
// stance says where the gun should be, in the body's own space (x to the left, y up, z ahead); the trunk and the head turn to it; the right arm brings the
// hand there (two bones, the elbow where the wrist is straightest); the gun goes wherever that hand ended, in its socket; and the left arm reaches for its
// own place on the gun. Why each thing is as it is: WEAPON_HOLD_LOG.md.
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
// an arm (from its upper bone a) to a place for the wrist, and the hand turned; w: how much of it. The elbow goes toward a way (pole), and from there round
// to where the wrist is bent least (st: the turn kept between frames, so it never jumps). Out of reach: the shoulder blade goes along
function armTo(r,L,h,a,to,pole,hq,w,st,H,dt){if(w<0.01)return;let S=px(r,a,_s);const l1=px(r,a+1,_u).distanceTo(S),l2=px(r,a+2,_w).distanceTo(_u),T0=_p.copy(px(r,a+2,_w)).lerp(to,w);
  if(st){const far=_d.copy(T0).sub(S).length()/(l1+l2),k=clamp((far-0.93)*3.2,0,0.42);st.sh=(st.sh||0)+(k-(st.sh||0))*Math.min(1,dt*14);if(st.sh>0.004){const c=px(r,a-1,_e);_a.copy(S).sub(c).normalize();_b.copy(T0).sub(c).normalize();_q.setFromUnitVectors(_a,_b);_q2.identity().slerp(_q,st.sh);turnBone(r,L,h,a-1,_q2);S=px(r,a,_s);}}
  const d=_t.copy(T0).sub(S),n=clamp(d.length(),Math.abs(l1-l2)+0.02,(l1+l2)*0.995);d.normalize();
  const c=clamp((l1*l1+n*n-l2*l2)/(2*l1*n),-1,1),sn=Math.sqrt(1-c*c),x=_x.copy(pole).addScaledVector(d,-pole.dot(d)).normalize();
  if(st&&H){const y=_yy.crossVectors(d,x);let best=0,bc=1e9;for(let i=-7;i<=7;i++){const p=i*0.15;_a.copy(x).multiplyScalar(Math.cos(p)).addScaledVector(y,Math.sin(p));_b.copy(d).multiplyScalar(n-l1*c).addScaledVector(_a,-l1*sn).normalize();const bend=Math.acos(clamp(_b.dot(H),-1,1)),up=Math.max(0,_a.y+(st.up||0.45),st.dn?(-_a.y-st.dn)*3:0),q=bend*bend*1.3+p*p*0.35+up*up*2.6+(st.sw===undefined?0:(p-st.sw)*(p-st.sw)*0.15);if(q<bc){bc=q;best=p;}}
    st.sw=st.sw===undefined?best:st.sw+(best-st.sw)*Math.min(1,dt*8);x.multiplyScalar(Math.cos(st.sw)).addScaledVector(y,Math.sin(st.sw));}
  if(w<1){const o=px(r,a+1,_e).sub(S);o.addScaledVector(d,-o.dot(d)).normalize();x.lerp(o,1-w).normalize();}
  const el=_f.copy(S).addScaledVector(d,l1*c).addScaledVector(x,l1*sn),h0=wq(r,a+2,_r2).clone();
  _q.setFromUnitVectors(px(r,a+1,_e).sub(S).normalize(),_w.copy(el).sub(S).normalize());turnBone(r,L,h,a,_q);
  const wr=_w.copy(S).addScaledVector(d,n),e2=px(r,a+1,_u);_q.setFromUnitVectors(px(r,a+2,_e).sub(e2).normalize(),wr.sub(e2).normalize());turnBone(r,L,h,a+1,_q);
  // the hand, and half its roll taken by the forearm so the wrist isn't wrung
  const want=_hq.copy(h0).slerp(hq,w),ax=px(r,a+2,_e).sub(px(r,a+1,_u)).normalize(),rel=_q2.copy(wq(r,a+1,_r1)).multiply(rest(r,a+1,a+2)).invert().premultiply(want),tw=2*Math.atan2(rel.x*ax.x+rel.y*ax.y+rel.z*ax.z,rel.w);
  _q.setFromAxisAngle(ax,clamp(Math.atan2(Math.sin(tw),Math.cos(tw)),-2.2,2.2)*0.62);turnBone(r,L,h,a+1,_q);
  const now=wq(r,a+2,_r1);_q.copy(want).multiply(now.clone().invert());turnBone(r,L,h,a+2,_q);}
const _yy=V();
function rest(r,p,i){const k='rl'+i;if(r[k])return r[k];const A=new T.Quaternion(r.R[p*4],r.R[p*4+1],r.R[p*4+2],r.R[p*4+3]),B=new T.Quaternion(r.R[i*4],r.R[i*4+1],r.R[i*4+2],r.R[i*4+3]);return r[k]=A.invert().multiply(B);}
// the way a bone's own front looks now
function front(r,i,out){_q.set(-r.R[i*4],-r.R[i*4+1],-r.R[i*4+2],r.R[i*4+3]);out.set(0,0,1).applyQuaternion(_q);return out.applyQuaternion(wq(r,i,_q2));}
function topOf(r,i,out){_q.set(-r.R[i*4],-r.R[i*4+1],-r.R[i*4+2],r.R[i*4+3]);out.set(0,1,0).applyQuaternion(_q);return out.applyQuaternion(wq(r,i,_q2));}
// ---- a gun's sockets for this body: the wrist's place in the gun, the fingers' way and the first finger's side there, the palm's middle; and every finger
// joint's own turn for it (once for a gun and a kind of body)
const PL=[0.105,0,0.026];
function sock(r,p,GM,n){const c=r.sk||(r.sk={}),key=GM.k+n;if(key in c)return c[key];const H=GM.info.hold,D=H&&(r.T==='hero'?H.hero:H.npc),q=D&&D[n],sd=n[0]==='R'?1:0,hf=handOf(r,p,sd);if(!q||!hf)return c[key]=null;
  const h=V(...q.h),a=V(...q.a),m=V().crossVectors(h,a);const F=r.fin[sd?'R':'L'],k=clamp(hf.len/D.len,0.8,1.25);if(V().crossVectors(hf.h,hf.a).dot(hf.m)<0)m.negate();
  // (a smaller or a bigger hand keeps its palm where the palm was)
  const palm=V(...q.p).addScaledVector(h,PL[0]).addScaledVector(m,PL[2]),w=palm.clone().addScaledVector(h,-PL[0]*k).addScaledVector(m,-PL[2]*k),f=[],L=r.fin.filter(x=>x.sd===(sd?'R':'L')),B=new T.Matrix4().makeBasis(F.h,F.a,F.m),det=B.determinant()<0?-1:1;let cum=null,up=null;
  L.forEach((x,i)=>{const t=q.f[i],ax=V(t[0],t[1],t[2]),v=V().addScaledVector(F.h,ax.x).addScaledVector(F.a,ax.y).addScaledVector(F.m,ax.z).multiplyScalar(det*HS),Q=new T.Quaternion(v.x,v.y,v.z,t[3]).normalize();if(x.k===1)cum=Q;else cum=cum.clone().multiply(Q);const W=cum.clone().multiply(x.w);f.push((x.k===1?x.pq:up).clone().invert().multiply(W));up=W;});
  return c[key]={h,a,m,w,palm,f};}
const HS=1;
// the hand bone's turn in a socket of a gun turned Q, and the wrist's place
function atSock(hf,s,Q,P,hq,to,H){_H.copy(s.h).applyQuaternion(Q);_A.copy(s.a).applyQuaternion(Q);if(H)H.copy(_H);handQ(hf,_H,_A,hq);to.copy(s.w).applyQuaternion(Q).add(P);}
// ---- the stances: the fist's place from the right shoulder, the muzzle's way, its top's way (STN: for each gun; low: the gun down, aimed at nothing (lowN: for the wider people),
// run: held close, load: up before the chest). aim: the sights before the eye (from the neck: across, up, along the aim), or the butt's place from the shoulder
const UP=V(0,1,0),STN={
 pistol:{aim:[0.005,0.025,0.565],low:[-.035,-.505,.135, .10,-.93,.36, .10,.36,.93],run:[0.008,-0.303,0.242,0.149,-0.003,0.751,-0.209,0.98,0.031],load:[.085,-.115,.32, .36,.34,.87, -.40,1,-.2]},
 smg:{aim:[-0.055,-0.045,0.41],low:[-0.003,-0.313,0.253,0.598,-0.773,0.339,0.384,1.034,1.015],run:[0.026,-0.28,0.251,0.334,0.226,0.541,-0.338,0.661,0.5],load:[0.103,-0.141,0.312,0.252,0.124,0.891,-0.911,1.035,0.104]},
 rifle:{aim:[0.055,0.055,0.15],low:[0.051,-0.28,0.298,0.517,-0.54,0.421,0.2,0.614,0.98],run:[0.065,-0.265,0.257,0.519,0.185,0.404,-0.339,0.115,0.494],load:[0.089,-0.132,0.296,0.323,0.064,0.844,-0.667,1.607,-0.018]},
 shotgun:{aim:[0.045,0.065,0.15],lowN:[.116,-.292,.354,.406,-.6,.424,-.803,.56,2.223],low:[0.081,-0.285,0.268,0.641,-0.565,0.92,-1.162,2.148,3.425],run:[0.036,-0.256,0.279,0.279,0.109,0.761,0.134,0.67,0.801],load:[0.105,-0.142,0.394,0.325,0.329,0.792,-0.965,1.927,0.404]}};
function butt(o,I,x,y,z){const b=I.butt;basis(o.Q,o.D,o.U);o.P.set(x,y,z).sub(_d.set(b[0],b[1],b[2]).applyQuaternion(o.Q));}
function stance(r,S,K,I,st,pit,o){const sh=px(r,15,_s),P=o.P,D=o.D,U=o.U;
  if(st!=='aim'){const t=STN[K.k],q=r.T!=='hero'&&t[st+'N']||t[st];P.set(sh.x+q[0],sh.y+q[1],sh.z+q[2]);D.set(q[3],q[4],q[5]);U.set(q[6],q[7],q[8]);return;}
  const nk=px(r,4,_p),ce=Math.cos(pit),se=Math.sin(pit),q=STN[K.k].aim;
  if(!K.long){D.set(0,se,ce);U.set(0.02,1,0);P.set(nk.x+q[0],nk.y+q[1],nk.z).addScaledVector(D,q[2]);return;}
  D.set(0.012,se,ce);U.set(-0.05,1,0);if(I.butt)butt(o,I,sh.x+q[0],sh.y+q[1],sh.z+q[2]-0.09*Math.min(0,se));else P.set(nk.x+q[0],nk.y+q[1],nk.z).addScaledVector(D,q[2]);}
// ---- where a gun waits on the body: a long one on the back (SH), a pistol in a holster on the right hip; in the body's space now
const HIP={P:[-0.178,0.035,0.012],D:[0.03,-0.985,0.17],U:[0,0.17,0.985]};
function onBody(r,k,Q,P){const long=G.KINDS[k].long,i=long?3:0,H=long?SH:HIP;_q.set(-r.R[i*4],-r.R[i*4+1],-r.R[i*4+2],r.R[i*4+3]).premultiply(wq(r,i,_q2));basis(Q,V(...H.D),V(...H.U));P.set(...H.P);if(long)P.addScaledVector(V(...SH.D),SHX[k]||0);Q.premultiply(_q);P.applyQuaternion(_q).add(px(r,i,_d));}
const NEW=()=>({P:V(),Q:new T.Quaternion(),D:V(),U:V(0,1,0)});
const ARM=()=>({up:0.45});
// ---- the layer itself. e.gun: {G the thing in the hand, aim 0..1, pit, run, kick, load {t,T,...}, trig, put 0..1: on its way to the body}
function hold(r,p,e,dt,o,L,h){const g=e.gun;if(!g||!g.G)return;const K=g.G.K,I=g.G.info,GM=g.G.M,R=handOf(r,p,1),Lh=handOf(r,p,0),sR=sock(r,p,GM,'R'),sL=sock(r,p,GM,'L');if(!R||!Lh||!sR||!sL)return;
  if(g.G.g.parent!==p.g)p.g.add(g.G.g);const S=r.hold||(r.hold={P:null,Q:new T.Quaternion(),aR:ARM(),aL:ARM(),lT:V(),lQ:new T.Quaternion(),lH:V()}),A=NEW_A,pit=g.pit||0,near=e===E.player||!(e.dc>12);
  const down=e.kn||e.down>0||e.F&&e.F.doll,up=down?0:1;S.w=(S.w===undefined?up:S.w)+(up-(S.w||0))*Math.min(1,dt*9);if(S.g!==g){S.g=g;S.P=null;}g.S=S;const w=S.w,put=smooth(0,1,g.put||0);
  E.rigFK(r,L,h);
  // standing and aiming: the left foot ahead, the right one back and out, the knees a little bent
  {const k=smooth(0,1,g.aim||0)*w*(1-smooth(0.15,0.8,o.speed||0))*(o.ground===false?0:1);S.ft=(S.ft||0)+(k-(S.ft||0))*Math.min(1,dt*7);if(S.ft>0.01){const f=S.ft,X=r.X,l=[X[36],X[37],X[38]],q=[X[60],X[61],X[62]];h[1]-=0.035*f;h[2]+=0.01*f;E.rigFK(r,L,h);E.legTo(r,L,h,10,l[0]+0.03*f,l[1],l[2]+0.15*f);E.rigFK(r,L,h);E.legTo(r,L,h,18,q[0]-0.05*f,q[1],q[2]-0.13*f);E.rigFK(r,L,h);}}
  // the trunk: for a long gun the left shoulder comes ahead; bent with the aim; a shot pushes the right shoulder back
  const ai=smooth(0,1,g.aim||0),ld=smooth(0,1,g.ld=clamp((g.ld||0)+(g.load&&(g.load.shells||g.load.t<g.load.T-0.2)?1:-1)*dt*5,0,1)),run=smooth(0,1,g.run||0)*(1-ai),kk=S.kk=(S.kk||0)+((g.kick||0)-(S.kk||0))*Math.min(1,dt*((g.kick||0)>(S.kk||0)?48:60));
  S.lg=S.lg===undefined?(K.long?1:0):S.lg+((K.long?1:0)-S.lg)*Math.min(1,dt*9);const ty=(S.lg*(-0.50*ai-0.20*(1-ai)*(1-run)-0.16*run)-(1-S.lg)*0.12*ai)-(K.long?0.05:0.025)*kk*ai,tp=pit*0.62*ai-(K.long?0.10:0.06)*ai+(K.long?0.035:0.02)*kk*ai;
  {const f=front(r,3,_a).clone(),y0=Math.atan2(f.x,f.z),p0=Math.asin(clamp(f.y,-1,1)),k=w*Math.max(ai,lerp(0.15,0.75,S.lg),ld*0.8),dy=Math.atan2(Math.sin(ty-y0),Math.cos(ty-y0))*k,dp=(tp-p0)*w*Math.max(ai,0.3*(1-run));
    for(const [i,c] of [[1,0.3],[2,0.35],[3,0.35]]){_q.setFromAxisAngle(UP,dy*c);_q2.setFromAxisAngle(_d.set(Math.cos(ty),0,-Math.sin(ty)),-dp*c);_q.multiply(_q2);turnBone(r,L,h,i,_q.clone());}}
  // the gun's place: between the stances by their weights
  stance(r,S,K,I,'low',pit,A[0]);A[0].w=(1-ai)*(1-run);stance(r,S,K,I,'aim',pit,A[1]);A[1].w=ai;stance(r,S,K,I,'run',pit,A[2]);A[2].w=run;stance(r,S,K,I,'load',pit,A[3]);
  let W=0;const P=_P.set(0,0,0),Q=_Q;let first=true;for(let i=0;i<3;i++){const a=A[i];if(a.w<0.002)continue;basis(a.Q,a.D,a.U);W+=a.w;P.addScaledVector(a.P,a.w);if(first){Q.copy(a.Q);first=false;}else Q.slerp(a.Q,a.w/W);}P.multiplyScalar(1/W);
  // (on the way from low to aimed the hands go out in front, not through the chest)
  {const m=4*ai*(1-ai);P.z+=0.05*m;}
  if(ld>0){basis(A[3].Q,A[3].D,A[3].U);P.lerp(A[3].P,ld);Q.slerp(A[3].Q,ld);}
  // (eased, so that no change of stance jumps; while aiming it follows at once)
  if(!S.P){S.P=P.clone();S.Q.copy(Q);}else{const k=1-Math.exp(-dt*lerp(16,40,ai));S.P.lerp(P,k);S.Q.slerp(Q,k);}
  // the kick: back and up, in the hands
  _D.set(1,0,0).applyQuaternion(S.Q);_U.set(0,1,0).applyQuaternion(S.Q);_R.set(0,0,1).applyQuaternion(S.Q);P.copy(S.P).addScaledVector(_D,-K.back*kk);Q.copy(S.Q);
  if(kk>0.001){_q.setFromAxisAngle(_R,(K.long?0.04:0.15)*kk);Q.premultiply(_q);}
  // to its place on the body, or from there: the hand takes it over the shoulder, or down to the hip, and lets go of it there
  let body=0;if(put>0){onBody(r,g.G.k,_bQ,_bP);const t=smooth(0,0.72,put);body=smooth(0.72,1,put);if(K.long){_a.copy(px(r,15,_s));_a.x-=0.10;_a.y+=0.17;_a.z+=0.02;}else _a.copy(_bP);_b.copy(P).lerp(_a,t);if(K.long)_b.addScaledVector(_c.set(-0.16,0.06,0.12),4*t*(1-t));else _b.addScaledVector(_c.set(-0.06,0.02,0.05),4*t*(1-t));P.copy(_b);Q.slerp(_bQ,K.long?t*0.8:t);}
  // the head: along the barrel, the cheek to the stock
  {const f=front(r,5,_a).clone(),want=_b.set(0,Math.sin(pit)*ai,1).normalize();_q.setFromUnitVectors(f,want);_q2.identity().slerp(_q,w*Math.max(ai,(1-run)*0.6));const q=_q2.clone();_q.identity().slerp(q,0.45);const q1=_q.clone();turnBone(r,L,h,4,q1);_q.copy(q).multiply(q1.invert());turnBone(r,L,h,5,_q.clone());
    if(K.long&&ai>0.01){const t=I.butt?1:0.45;_q.setFromAxisAngle(_d.set(1,0,0),0.15*ai*w*t);turnBone(r,L,h,4,_q.clone());_q.setFromAxisAngle(_d.set(1,0,0),-0.10*ai*w*t);turnBone(r,L,h,5,_q.clone());_q.setFromAxisAngle(want,0.22*ai*w*t);turnBone(r,L,h,5,_q.clone());}}
  // the right arm: the hand to its socket. With a pistol down by his side a part of the walk's own swing stays
  const free=K.long||e.one?0:(1-ai)*(1-ld)*(1-put)*lerp(0.22*smooth(0.3,1.2,o.speed||0),0.35,run),wr=w*(1-free);atSock(R,sR,Q,P,_hR,_T,_hh);
  S.aR.up=lerp(0.45,K.k==='shotgun'?0.80:0.55,ai);S.aR.dn=K.long&&ai>0.3?0.70:0;      // (the elbow of a long gun: out and down, about half way)
  armTo(r,L,h,15,_T,K.long?_p1.set(-0.85,lerp(-1,-0.62,ai),-0.30):_p1.set(lerp(-0.35,-0.62,ai),lerp(-0.25,-1,ai),lerp(-1,-0.1,ai)),_hR,wr,near?S.aR:null,_hh,dt);
  // the gun is in that hand now, wherever the arm brought it
  const hq=wq(r,17,_hq),ho=px(r,17,_x);_H.copy(R.h).applyQuaternion(hq);_A.copy(R.a).applyQuaternion(hq);_m.makeBasis(sR.h,sR.a,_c.crossVectors(sR.h,sR.a));_q.setFromRotationMatrix(_m).invert();_m.makeBasis(_H,_A,_c.crossVectors(_H,_A));Q.setFromRotationMatrix(_m).multiply(_q);P.copy(sR.w).applyQuaternion(Q).negate().add(ho);
  if(body>0){P.lerp(_bP,body);Q.slerp(_bQ,body);}
  _D.set(1,0,0).applyQuaternion(Q);_U.set(0,1,0).applyQuaternion(Q);_R.set(0,0,1).applyQuaternion(Q);
  // the left arm: to its own socket on the gun; with a pistol only while aiming or loading. In a reload it goes its own way
  const c=g.load,two=K.long?1:Math.max(smooth(0.25,0.95,g.aim||0),ld),lx=g.one?0:w*two*(1-smooth(0,0.6,g.put||0));S.lw=S.lw===undefined?lx:S.lw+clamp(lx-S.lw,-dt*6,dt*6);const lw=smooth(0,1,S.lw),off=g.putTo>0&&S.lk;
  if(lw>0.01){let roll=0;_lp.copy(sL.palm);if(g.pumpBack)_lp.x-=0.08*g.pumpBack;
    // (round a fore-end the hand turns to where the wrist is at ease; and comes nearer along it when the arm is too short)
    _hl.copy(sL.h);_al.copy(sL.a);_ml.copy(sL.m);if(K.long&&near){const X=r.X,e0=_e.set(X[24],X[25],X[26]);_b.copy(_lp).applyQuaternion(Q).add(P).sub(e0).normalize();_iq.copy(Q).invert();_b.applyQuaternion(_iq);let best=0,bc=1e9;const mx=I.butt?0.6:0.2;for(let i=-4;i<=4;i++){const a=i/4*mx,c0=Math.cos(a),s0=Math.sin(a),hy=sL.h.y*c0-sL.h.z*s0,hz=sL.h.y*s0+sL.h.z*c0,b=Math.acos(clamp(_b.x*sL.h.x+_b.y*hy+_b.z*hz,-1,1)),q=b*b+a*a*0.5;if(q<bc){bc=q;best=a;}}S.roll=(S.roll||0)+(best-(S.roll||0))*Math.min(1,dt*8);roll=S.roll;
      _q.setFromAxisAngle(_d.set(1,0,0),roll);_hl.applyQuaternion(_q);_al.applyQuaternion(_q);_ml.applyQuaternion(_q);const cy=(I.fore||I.hand2)[1];_lp.y-=cy;_lp.applyQuaternion(_q);_lp.y+=cy;}
    _lp.applyQuaternion(Q).add(P);_H.copy(_hl).applyQuaternion(Q);_A.copy(_al).applyQuaternion(Q);
    if(K.long){const X=r.X,l=(Math.hypot(X[24]-X[21],X[25]-X[22],X[26]-X[23])+Math.hypot(X[27]-X[24],X[28]-X[25],X[29]-X[26]))*1.03,d=Math.hypot(_lp.x-X[21],_lp.y-X[22],_lp.z-X[23])-0.085-l;S.sl=(S.sl||0)+(clamp(d*1.6,0,0.10)-(S.sl||0))*Math.min(1,dt*10);if(!g.pumpBack)_lp.addScaledVector(_D,-S.sl);}
    g.mg=0;g.rk=0;if(c){c.belt=c.belt||V();c.belt.copy(px(r,0,_x)).add(_d.set(0.165,0.045,0.115));G.loadHand(g,c,P,Q,_D,_U,_R,_lp,_H,_A,ld,sock(r,p,GM,'mag'));}
    _hh.copy(_H).normalize();handQ(Lh,_H,_A,_hL);_ml.copy(Lh.m).applyQuaternion(_hL);_T.copy(_lp).addScaledVector(_hh,-PL[0]*Lh.len/0.122*(r.T==='hero'?1:0.78)).addScaledVector(_ml,-PL[2]);
    // (letting go: from where it held, not after the gun that goes over the shoulder)
    if(off){_T.copy(S.lT);_hL.copy(S.lQ);_hh.copy(S.lH);}else{S.lT.copy(_T);S.lQ.copy(_hL);S.lH.copy(_hh);S.lk=true;}armTo(r,L,h,7,_T,K.long?_p1.set(0.55,-1,-0.05):_p1.set(0.7,-1,-0.1),_hL,lw,near?S.aL:null,_hh,dt);S.miss=px(r,9,_x).distanceTo(_T);}
  const s=g.G.g;s.position.copy(P);s.quaternion.copy(Q);s.visible=true;G.setParts(g.G,Math.max(g.slide||0,c&&c.slide||0),c?c.mag||0:0,g.trig||0,c&&c.at||null);}
const _bQ=new T.Quaternion(),_bP=V(),_hh=V(),_hl=V(),_al=V(),_ml=V(),_iq=new T.Quaternion(),NEW_A=[NEW(),NEW(),NEW(),NEW()],_P=V(),_Q=new T.Quaternion(),_D=V(),_U=V(),_R=V(),_H=V(),_A=V(),_T=V(),_lp=V(),_p1=V(),_hR=new T.Quaternion(),_hL=new T.Quaternion();
// both hands up beside the head, the palms ahead (e.hup 0..1: how far up)
function hands(r,p,e,L,h){const R=handOf(r,p,1),l=handOf(r,p,0);if(!R||!l||e.kn)return;const w=smooth(0,1,e.hup);E.rigFK(r,L,h);const sh=(e.ph||0)*6.28,t=performance.now()/1000;for(const s of [0,1]){const a=s?15:7,S0=px(r,a,_s),q=s?-1:1,to=V(S0.x+q*0.17,S0.y+0.30+0.012*Math.sin(t*2.1+sh+s),S0.z+0.10);_H.set(q*0.10,1,-0.06);_A.set(-q,0.1,0);handQ(s?R:l,_H,_A,_hR);armTo(r,L,h,a,to,_p1.set(q*1,-0.75,-0.25),_hR.clone(),w);}}
// down on the haunches, the back bent and the hands over the head (e.duck 0..1)
function duck(r,p,e,L,h){const R=handOf(r,p,1),l=handOf(r,p,0);if(!R||!l||e.kn)return;const w=smooth(0,1,e.duck);E.rigFK(r,L,h);const X=r.X,a=[X[36],X[37],X[38]],b=[X[60],X[61],X[62]];h[1]-=.50*w;h[2]-=.10*w;E.rigFK(r,L,h);E.legTo(r,L,h,10,a[0]+.05*w,a[1],a[2]+.10*w);E.rigFK(r,L,h);E.legTo(r,L,h,18,b[0]-.05*w,b[1]+.03*w,b[2]-.16*w);E.rigFK(r,L,h);
  for(const i of [1,2,3]){_q.setFromAxisAngle(_d.set(1,0,0),.27*w);turnBone(r,L,h,i,_q.clone());}_q.setFromAxisAngle(_d.set(1,0,0),.35*w);turnBone(r,L,h,4,_q.clone());const hd=px(r,5,_s).clone();for(const s of [0,1]){const q=s?-1:1,to=V(hd.x+q*.10,hd.y+.10,hd.z-.02);_H.set(-q*.75,.35,-.2);_A.set(0,.2,1);handQ(s?R:l,_H,_A,_hR);armTo(r,L,h,s?15:7,to,_p1.set(q*1,-.1,.5),_hR.clone(),w);}}
// the long gun he isn't holding: on his back, muzzle down to the left hip, on a strap over the right shoulder (it goes with the chest's own bone)
let STRAP=null;function strap(){if(STRAP)return STRAP;const C=V(0,-.02,.055),n=V(.86,.50,0).normalize(),a=V(-.50,.86,0).normalize(),N=40,ps=[],ix=[];for(let i=0;i<=N;i++){const t=i/N*6.2832,c=Math.cos(t),s=Math.sin(t),k=Math.pow(Math.pow(Math.abs(c),2.5)+Math.pow(Math.abs(s),2.5),-1/2.5),q=C.clone().addScaledVector(a,c*k*(c>0?SH.up:SH.dn));q.z+=s*k*(s>0?SH.f-.028*Math.max(0,c*k):SH.b);
    for(const e of [-.017,.017])ps.push(q.x+n.x*e,q.y+n.y*e,q.z);if(i<N){const b=i*2;ix.push(b,b+1,b+2,b+2,b+1,b+3);}}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(ps,3));g.setIndex(ix);g.computeVertexNormals();return STRAP={g,m:new T.MeshStandardMaterial({color:0x040404,roughness:1,envMapIntensity:.25,side:T.DoubleSide})};}
const SHX={shotgun:.11,smg:.04},SH={up:.222,dn:.30,f:.182,b:.145,P:[-.03,.10,-.105],D:[.50,-.86,.03],U:[-.86,-.50,0]};
function sling(p,G0){const o=p.sling;if(o&&(!G0||o.userData.G!==G0)){if(o.parent)o.parent.remove(o);p.sling=null;}if(!G0||p.sling)return;const r=p.rig,b=p.root.getObjectByName('spine03');if(!b)return;const g=new T.Group();g.userData.G=G0;const s=strap();STRAP=null;const m=new T.Mesh(s.g,s.m);m.castShadow=true;const h=G0.g;
  basis(h.quaternion,V(...SH.D),V(...SH.U));h.position.set(...SH.P).addScaledVector(V(...SH.D),SHX[G0.k]||0);h.visible=true;G.setParts(G0,0,0,0,null);g.add(m,h);g.quaternion.set(-r.R[12],-r.R[13],-r.R[14],r.R[15]);g.scale.setScalar(1/r.s);b.add(g);p.sling=g;}
// the pistol he isn't holding: in a plain holster on his right hip (it goes with the pelvis)
let HOLS=null;function belt(p,G0,on){let o=p.belt;if(!on){if(o)o.visible=false;return;}if(!o){const r=p.rig,b=p.root.getObjectByName('pelvis');if(!b)return;
    if(!HOLS){const s=new T.Shape(),y0=-.006,y1=.070,x0=.022,x1=.150,q=.008;s.moveTo(x0,y1);s.lineTo(x1-q,y1);s.quadraticCurveTo(x1,y1,x1,y1-q);s.lineTo(x1,.036);s.lineTo(.078,.030);s.lineTo(.074,y0);s.lineTo(x0,y0);s.lineTo(x0,y1);HOLS={g:new T.ExtrudeGeometry(s,{depth:.030,bevelEnabled:true,bevelThickness:.003,bevelSize:.003,bevelSegments:2}).translate(0,0,-.015),l:new T.BoxGeometry(.050,.062,.018).translate(.060,.040,-.024),m:new T.MeshStandardMaterial({color:0x0b0b0c,roughness:.75})};}
    o=p.belt=new T.Group();const q=new T.Group();basis(q.quaternion,V(...HIP.D),V(...HIP.U));q.position.set(...HIP.P);for(const g of [HOLS.g,HOLS.l]){const m=new T.Mesh(g,HOLS.m);m.castShadow=true;q.add(m);}o.add(q);o.userData.q=q;o.quaternion.set(-r.R[0],-r.R[1],-r.R[2],r.R[3]);o.scale.setScalar(1/r.s);b.add(o);}
  o.visible=true;const q=o.userData.q;if(G0){if(G0.g.parent!==q){q.add(G0.g);G0.g.position.set(0,0,0);G0.g.quaternion.identity();G0.g.visible=true;G.setParts(G0,0,0,0,null);}}}
// ---- the fingers: the right hand's as its socket says, the first one along the frame, on the trigger while aiming and pulled with the shot; the left's as its
// own socket says, open on its way to the magazine, closed on it, and a pinch for the slide or the handle
const _fq=new T.Quaternion();
function fingers(r,e){const g=e.gun,S=g.S,GM=g.G.M,c=r.sk;if(!S||!c)return;const a=c[GM.k+'R'],t=c[GM.k+'R_trig'],l=c[GM.k+'L'],m=c[GM.k+'mag'];if(!a||!l)return;if(e!==E.player&&e.dc>14&&S.fw&&(S.fk=(S.fk||0)+1)%8)return;S.fw=true;      // (far off: the fingers only now and then)
  const w=S.w*(1-smooth(0.80,1,g.put||0)),tr=t?smooth(0.3,0.8,g.aim||0)*(0.86+0.14*(g.trig||0)):0,lw=smooth(0,0.8,S.lw||0);let i=0,j=0;const ld=!!g.load;S.op=(S.op||0)+((ld?1:0)-(S.op||0))*0.35;
  for(const f of r.fin){if(f.sd==='R'){const k=j++;_fq.copy(a.f[k]);if(k<3&&t)_fq.slerp(t.f[k],tr);f.b.quaternion.copy(f.o).slerp(_fq,w);}
    else{const k=i++;_fq.copy(l.f[k]);if(S.op>0.01){const q=_r1.copy(f.o).slerp(f.q,f.t?0.15:0.28);if(m&&g.mg>0)q.slerp(m.f[k],g.mg);if(g.rk>0)q.slerp(_r2.copy(f.o).slerp(f.q,f.t?0.75:0.62),g.rk);_fq.slerp(q,S.op*(1-(g.rest||0)));}f.b.quaternion.copy(f.o).slerp(_fq,lw);}}}
window.ROBH={STN,init(e){E=e;},hold,hands,duck,sling,belt,SH,fingers,basis,onBody,armTo,handOf,handQ};
})();

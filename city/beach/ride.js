// How a person rides: an electric bicycle (they pedal) and an electric scooter (they stand on it, lean and now and then push off with a foot).
// Nothing is recorded: every frame the body is set against the machine itself, so the feet are on the pedals or the deck, the seat on the saddle and
// the hands on the grips, whatever the person's size. The machines are Blender's (blender/seafront/models.py: rideF.., scotF..); the places below are theirs.
// Lengths in metres, in the machine's own space: 0 on the ground under its middle, +z its front, +x the rider's left.
window.RIDE=(()=>{
const V=(x,y,z)=>new THREE.Vector3(x,y,z),X=V(1,0,0),Y=V(0,1,0),Z=V(0,0,1),RAD=Math.PI/180;
const R={BIKE:{r:0.331,bb:[0,0.285,0],cr:0.155,px:0.128,sad:[0,0.838,-0.200],grip:[0.262,1.048,0.174],bar:[0.105,-0.005,-0.140],wh:[[0,0.30,0.57],[0,0.30,-0.50]],gear:1.12},
  SCOT:{r:0.115,deck:0.1665,grip:[0.250,1.1435,0.3325],bar:[0.127,-0.007,-0.0355],wh:[[0,0.115,0.565],[0,0.115,-0.50]]}};
const LIMB={L:1,R:-1},NAMES=['pelvis','spine01','spine02','spine03','neck','head'];for(const s of 'LR')NAMES.push(...['clavicle_','upperarm_','lowerarm_','hand_','thigh_','calf_','foot_','toes_'].map(n=>n+s));
const FING=['index','middle','ring','pinky'];for(const s of 'LR')for(const f of [...FING,'thumb'])for(const k of [1,2,3])NAMES.push(f+'0'+k+'_'+s);
const T={v:V(0,0,0),w:V(0,0,0),u:V(0,0,0),q:new THREE.Quaternion(),m:new THREE.Matrix4(),a:V(0,0,0),b:V(0,0,0),c:V(0,0,0)};
// a turn that takes the frame (d0, n0) to (d1, n1): the first exactly, the second as near as it can
const basis=(d,n)=>{const a=d.clone().normalize(),b=n.clone().addScaledVector(a,-n.dot(a)).normalize();return new THREE.Quaternion().setFromRotationMatrix(T.m.makeBasis(a,b,V(0,0,0).crossVectors(a,b)));};
const turn=(B0i,d1,n1)=>basis(d1,n1).multiply(B0i);
const rx=a=>new THREE.Quaternion().setFromAxisAngle(X,a*RAD),ry=a=>new THREE.Quaternion().setFromAxisAngle(Y,a*RAD),rz=a=>new THREE.Quaternion().setFromAxisAngle(Z,a*RAD);
// the skeleton at rest (from its bind): once for each of the two bodies
const RIG={};
const rest=(sk,key)=>{if(RIG[key])return RIG[key];const o={p:{},q:{},par:{},B:{}},s=V(1,1,1),m=new THREE.Matrix4();sk.bones.forEach((b,i)=>{const p=V(0,0,0),q=new THREE.Quaternion();m.copy(sk.boneInverses[i]).invert().decompose(p,q,s);o.p[b.name]=p;o.q[b.name]=q;o.par[b.name]=b.parent&&b.parent.isBone?b.parent.name:null;});
  const P=o.p,d=(a,b)=>P[b].clone().sub(P[a]);for(const S of 'LR'){const g=LIMB[S],u=d('upperarm_'+S,'lowerarm_'+S),f=d('lowerarm_'+S,'hand_'+S),n=V(0,0,0).crossVectors(u,f);
    o.B['ua'+S]=basis(u,n).invert();o.B['la'+S]=basis(f,n).invert();o.B['ha'+S]=basis(d('hand_'+S,'middle01_'+S),d('index01_'+S,'pinky01_'+S)).invert();
    o.B['th'+S]=basis(d('thigh_'+S,'calf_'+S),X).invert();o.B['ca'+S]=basis(d('calf_'+S,'foot_'+S),X).invert();
    o['arm'+S]=[u.length(),f.length()];o['leg'+S]=[d('thigh_'+S,'calf_'+S).length(),d('calf_'+S,'foot_'+S).length()];o['palm'+S]=d('hand_'+S,'middle01_'+S).length();}
  o.cr=key==='F'?0.804:0.901;return RIG[key]=o;};      // (the crotch over the ground, standing)
const bones=o=>{let sk=null;o.traverse(m=>{if(!sk&&m.isSkinnedMesh)sk=m.skeleton;});const b={};sk.bones.forEach(x=>b[x.name]=x);return {sk,b};};
// two bones to a place: the middle joint toward the pole
const two=(A,t,l1,l2,pole)=>{const v=t.clone().sub(A);let d=v.length();const far=Math.min(d,(l1+l2)*0.996);v.normalize();const c=(l1*l1+far*far-l2*l2)/(2*l1*far),k=pole.clone().addScaledVector(v,-pole.dot(v)).normalize(),K=v.clone().multiplyScalar(l1*c).addScaledVector(k,l1*Math.sqrt(Math.max(0,1-c*c)));
  return {u:K.clone(),f:v.clone().multiplyScalar(far).sub(K),miss:d-far};};
const ease=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t);};
// ---- the pose. S: {b: the bones, r: rest(), k: the model's metres to a machine's metre, y: the ground in the model (its shoes' soles)}; o: {th: the left crank's turn, t: seconds, kick: 0..1 or -1, turn: how the way bends}
R.pose=(S,kind,o)=>{const {b,r,k}=S,M=R[kind==='bike'?'BIKE':'SCOT'],P=r.p,G={},A={},bike=kind==='bike',lift=S.lift||0,pt=(x,y,z)=>V(x*k,y*k-(S.y||0),z*k),t=o.t||0;
  const off=(n,p)=>P[n].clone().sub(P[p]),put=(n,p)=>A[n]=A[p].clone().add(off(n,p).applyQuaternion(G[p]));
  const kick=o.kick>=0?o.kick:-1,kd=kick<0?0:ease(0,0.18,kick)*(1-ease(0.72,1,kick)),bend=o.turn||0,c=Math.cos(o.th||0);
  // the hips: on the saddle, rocking a little with the legs; or over the deck, on soft knees
  let lean=bike?9:5;const roll=bike?-1.6*c:bend*4+1.2*Math.sin(t*0.9),yaw=bike?1.4*c:-9;
  const hips=()=>{G.pelvis=ry(yaw).multiply(rx(bike?7+lean*0.35:lean*0.5+kd*5)).multiply(rz(roll));
    if(bike){A.pelvis=pt(...M.sad);A.pelvis.y+=P.pelvis.y-r.cr+0.002*k;A.pelvis.x+=0.006*c*k;}
    else{A.pelvis=pt(0.010-0.015*kd+0.010*Math.sin(t*0.9)+bend*0.03,M.deck,-0.030+0.02*kd);A.pelvis.y+=P.pelvis.y+lift-(0.036+0.006*Math.sin(t*2.3)+0.150*kd)*k;}};
  const trunk=()=>{for(const [n,p,f] of [['spine01','pelvis',0.35],['spine02','spine01',0.7],['spine03','spine02',1]]){put(n,p);G[n]=ry(yaw*(1-f)).multiply(rx((bike?7:kd*5)*(1-f)+lean*(0.35+0.65*f)+kd*6*f)).multiply(rz(roll*(1-f)));}
    put('neck','spine03');G.neck=rx(lean*0.55);put('head','neck');G.head=ry((o.look||0)*18).multiply(rx(3+lean*0.12));for(const s of 'LR'){const n='clavicle_'+s;put(n,'spine03');G[n]=G.spine03.clone();put('upperarm_'+s,n);}};
  // the wrists: behind the grips, the palms on them, the fingers over
  const W={};for(const s of 'LR'){const g=LIMB[s],bar=V(M.bar[0]*g,M.bar[1],M.bar[2]).normalize(),f=V(0,-0.42,1);f.addScaledVector(bar,-f.dot(bar)).normalize();const up=V(0,0,0).crossVectors(f,bar).multiplyScalar(g);if(up.y<0)up.negate();const w=pt(M.grip[0]*g,M.grip[1],M.grip[2]);w.addScaledVector(f,-r['palm'+s]*0.86).addScaledVector(up,0.036);W[s]={w,f,bar,up};}
  for(let i=0;i<16;i++){hips();trunk();let miss=0;for(const s of 'LR'){const L=r['arm'+s];miss=Math.max(miss,W[s].w.distanceTo(A['upperarm_'+s])-(L[0]+L[1])*0.93);}if(miss<=0||lean>44)break;lean+=Math.max(0.7,miss*75);}
  for(const s of 'LR'){const g=LIMB[s],L=r['arm'+s],w=W[s],q=two(A['upperarm_'+s],w.w,L[0],L[1],V(g*(bike?0.62:0.75),-0.85,-0.35)),n=V(0,0,0).crossVectors(q.u,q.f);
    G['upperarm_'+s]=turn(r.B['ua'+s],q.u,n);G['lowerarm_'+s]=turn(r.B['la'+s],q.f,n);G['hand_'+s]=turn(r.B['ha'+s],w.f,w.bar);
    const ax=V(0,0,0).crossVectors(w.up,w.f);for(const f of FING){let a=0;for(const [j,d] of [[1,52],[2,68],[3,42]]){a+=d;G[f+'0'+j+'_'+s]=new THREE.Quaternion().setFromAxisAngle(ax,a*RAD).multiply(G['hand_'+s]);}}
    for(const [j,d] of [[1,12],[2,34],[3,52]])G['thumb0'+j+'_'+s]=new THREE.Quaternion().setFromAxisAngle(ax,d*RAD).multiply(G['hand_'+s]);}
  // the feet: the ball on the pedal, which goes round; or on the deck, one behind the other
  for(const s of 'LR'){const g=LIMB[s],an=P['foot_'+s],ba=P['toes_'+s];put('thigh_'+s,'pelvis');let at,F,kn=V(g*0.10,0.12,1);
    if(bike){const a=(o.th||0)+(g>0?0:Math.PI),sn=Math.sin(a),cs=Math.cos(a);at=pt(M.px*g,M.bb[1]-M.cr*sn+0.012,M.cr*cs);F=ry(g*4).multiply(rx(9+13*sn-7*cs));kn.set(g*0.05,0.12,1);}
    else if(s==='L'){at=pt(0.030,M.deck,0.165);F=ry(9);}
    else{const y0=M.deck;let x=-0.028,y=y0,z=-0.115,p=0,yw=-33;kn.set(-0.42,0.1,1);
      if(kick>=0){const K=kick,q=ease(0,0.24,K),s1=ease(0.24,0.52,K),q2=ease(0.52,1,K);x=-0.028-0.175*q+0.175*ease(0.70,1,K);z=-0.115+0.30*q-0.60*s1+0.30*q2;y=K<0.24?y0*(1-q)+0.07*Math.sin(Math.PI*q):K<0.52?0:y0*ease(0.52,0.86,K)+0.13*Math.sin(Math.PI*q2);p=K<0.24?-10*Math.sin(Math.PI*q):K<0.52?34*s1*s1:34*(1-ease(0.52,0.86,K));yw=-33+27*q-27*ease(0.74,1,K);kn.set(-0.42+0.34*kd,0.1,1);}
      at=pt(x,y,z);F=ry(yw).multiply(rx(p));}
    const ank=at.clone().add(V(an.x-ba.x,an.y+lift,an.z-ba.z+0.012).applyQuaternion(F)),L=r['leg'+s],q=two(A['thigh_'+s],ank,L[0],L[1],kn);let n=V(0,0,0).crossVectors(q.u,q.f);if(n.length()<1e-4)n=X.clone();
    G['thigh_'+s]=turn(r.B['th'+s],q.u,n);G['calf_'+s]=turn(r.B['ca'+s],q.f,n);G['foot_'+s]=F;G['toes_'+s]=!bike&&kick>0.24&&kick<0.6?ry(-8).multiply(rx(6)):F;(R.dbg||(R.dbg={}))[s]=q.miss;}
  onto(S,G,A);R.lean=lean;return lean;};
const onto=({b,r},G,A)=>{      // (onto the bones: each turned from its parent's turn; the hips also set in their place)
  const D={};for(const n of NAMES)if(G[n])D[n]=G[n].clone().multiply(r.q[n]);
  for(const n of NAMES){const e=b[n];if(!e||!D[n])continue;const p=r.par[n],Q=p&&(D[p]||r.q[p]);e.quaternion.copy(Q?T.q.copy(Q).invert().multiply(D[n]):D[n]);}
  const R0=r.par.pelvis;if(R0){const e=b[R0];e.position.copy(r.p[R0]);e.quaternion.copy(r.q[R0]);b.pelvis.position.copy(A.pelvis).sub(r.p[R0]).applyQuaternion(T.q.copy(r.q[R0]).invert());}else b.pelvis.position.copy(A.pelvis);};
// ---- lying on a towel: on the back (a knee up, a hand on the belly and one under the head), hands behind the head, up on the elbows; or on the front (the head on
// the arms, or up on the elbows with the feet in the air). They breathe, sway a knee, look about, and now and then turn from one to the next of their three or two.
// The body's heights are found from its own lengths, the arms and legs reach places on the ground. +z: where the feet are; k: a metre in the model's units
const Q0=()=>new THREE.Quaternion(),FAM=[['back','head','elb'],['front','read']];
const LIE={back:{p:-88,s:[-87,-86,-85],n:-74,h:-64},head:{p:-88,s:[-87,-86,-84],n:-70,h:-58},elb:{p:-76,s:[-66,-56,-50],n:-30,h:-10,up:1},front:{p:90,s:[89,86,82],n:80,h:78,pr:1},read:{p:86,s:[73,60,50],n:26,h:10,up:1,pr:1}};
R.lie=(S,from,to,w,t,sd)=>{const {b,r}=S,P=r.p,G={},A={},u=P.pelvis.y/1.067,off=(n,p)=>P[n].clone().sub(P[p]),put=(n,p)=>A[n]=A[p].clone().add(off(n,p).applyQuaternion(G[p])),br=Math.sin(t*1.45+sd*6),prone=!!LIE[from].pr,face=prone?ry(180):Q0(),
  L=[LIE[from],LIE[to]],mx=(a,b2)=>a+(b2-a)*w,look=prone?0:Math.sin(t*0.17+sd*9)+0.5*Math.sin(t*0.41+sd*4),side=sd<0.5?1:-1;
  // the shoulders' height, when up on the elbows: the back is bent until the upper arms just reach the ground
  const high=(P.upperarm_L.distanceTo(P.lowerarm_L)*0.95+0.045),pose=e=>{const q=(a,z)=>face.clone().multiply(rx(z+(a-z)*e));const flat=prone?90:-88;
    G.pelvis=q(mx(L[0].p,L[1].p),flat);A.pelvis=V(0,prone?0.126:0.115,-0.08*u*(prone?1.6:1));let pn='pelvis';['spine01','spine02','spine03'].forEach((n,i)=>{put(n,pn);G[n]=q(mx(L[0].s[i],L[1].s[i])+(i===2?1.0:0.4)*br*(prone?-0.5:0.8),flat);pn=n;});
    put('neck','spine03');for(const s of 'LR'){const n='clavicle_'+s;put(n,'spine03');G[n]=G.spine03.clone();put('upperarm_'+s,n);}};
  const up=mx(L[0].up||0,L[1].up||0);pose(1);if(up>0){let e0=0.4,e1=1.5;const want=high*up+(1-up)*A.upperarm_L.y;for(let i=0;i<7;i++){const e=(e0+e1)/2;pose(e);if(A.upperarm_L.y<want)e0=e;else e1=e;}}
  // the head: resting to a side on the front; looking about on the elbows
  const hq=l=>{const X0=l===LIE.front,E=l===LIE.elb||l===LIE.read;return face.clone().multiply(rx(l.h+(E?3*Math.sin(t*0.3+sd*5):0))).multiply(ry(X0?side*62:E?(prone?10*Math.sin(t*0.23+sd*7):22*look):10*look));},nq=l=>face.clone().multiply(rx(l.n)).multiply(ry(l===LIE.front?side*30:l===LIE.elb?9*look:0));
  G.neck=nq(L[0]).slerp(nq(L[1]),w);put('head','neck');G.head=hq(L[0]).slerp(hq(L[1]),w);
  for(const s of 'LR'){const g=LIMB[s],o=prone?-g:g,sh=A['upperarm_'+s],[l1,l2]=r['arm'+s],near=g===side;      // (o: outward, along x; near: the side that does more)
    put('thigh_'+s,'pelvis');const hip=A['thigh_'+s],[t1,t2]=r['leg'+s],an=P['foot_'+s],ll=t1+t2;
    const arm=k=>{if(k==='back'&&near||k==='head'){const h=A.head;return {w:V(h.x+o*(k==='head'?0.125:0.105)*u,0.042,h.z-0.055*u),f:V(-o,0.10,-0.12),u:V(0,-1,0),p:V(o,k==='head'?-0.10:-0.25,-0.35),c:14};}
      if(k==='back'){const m=A.spine01;return {w:V(o*0.115*u,m.y+0.118*u+0.006*br,m.z+0.03*u),f:V(-o*0.95,-0.10,0.30),u:V(0,1,0),p:V(o,-0.75,0.1),c:12};}
      if(k==='elb'){const E=V(sh.x+o*0.06,0.045,sh.z-0.09*u);return {w:E.clone().add(V(o*0.22,-0.012,0.95).normalize().multiplyScalar(l2)).setY(0.034),f:V(o*0.10,-0.03,1),u:V(0,1,0),p:E.clone().sub(sh),c:10};}
      if(k==='front'){const h=A.head;return {w:V(h.x+o*0.085*u,near?0.030:0.052,h.z-0.075*u+(near?0:0.02)),f:V(-o,0,near?-0.25:-0.1),u:V(0,1,0),p:V(o,-0.05,-0.12),c:8};}
      {const E=V(sh.x+o*0.05,0.045,sh.z-0.10*u);const q=E.clone().add(V(-o*0.62,-0.01,-0.78).normalize().multiplyScalar(l2)).setY(near?0.034:0.056);return {w:q,f:V(-o*0.8,0,-0.6),u:V(0,1,0),p:E.clone().sub(sh),c:14};}};
    const leg=k=>{if(!prone){const kn=(k==='back'||k==='elb')&&near;if(kn){const z=hip.z+0.46*ll*(k==='elb'?1.04:1);return {a:V(hip.x+o*0.035,an.y,z),F:ry(o*9),p:V(o*0.10+0.10*Math.sin(t*0.55+sd*3),1,0.15)};}
        const x=k==='head',top=x&&near;return {a:V(x?(top?-o*0.045:-o*0.005):hip.x+o*0.055,top?0.150*u:0.060*u,hip.z+ll*(top?0.970:0.985)),F:rz(-o*(x?10:24)).multiply(rx(-62+(top?7*Math.sin(t*1.9+sd):2*Math.sin(t*0.8+sd*2)))),p:V(o*0.28,1,0)};}
      const sw=k==='read'?72+24*Math.sin(t*1.05+(near?0:2.4)+sd*5):near?26*Math.max(0,Math.sin(t*0.33+sd*8)):0,a=sw*RAD,kz=hip.z+t1*0.988,kx=hip.x+o*0.035,ky=0.068*u;return {a:V(kx+(k==='read'?-o*0.05:o*0.02)*Math.min(1,sw/40),ky+t2*Math.sin(a),kz+t2*Math.cos(a)-0.002),F:rx(-sw).multiply(ry(180)).multiply(rx(90)).multiply(ry(o*(-10))).multiply(rx(sw>20?38:52)),p:V(o*0.12,-1,-0.0),kn:V(kx,ky,kz)};};
    const a0=arm(from),a1=arm(to),l0=leg(from),l1b=leg(to),arc=0.10*Math.sin(Math.PI*w)*(from===to?0:1);
    {const W=a0.w.lerp(a1.w,w);W.y+=arc;const f=a0.f.normalize().lerp(a1.f.normalize(),w).normalize(),uu=a0.u.lerp(a1.u,w);uu.x+=0.02;uu.z+=0.3*Math.sin(Math.PI*w);uu.addScaledVector(f,-uu.dot(f)).normalize();const bar=V(0,0,0).crossVectors(uu,f).multiplyScalar(g),q=two(sh,W,l1,l2,a0.p.normalize().lerp(a1.p.normalize(),w)),n=V(0,0,0).crossVectors(q.u,q.f);
      G['upperarm_'+s]=turn(r.B['ua'+s],q.u,n);G['lowerarm_'+s]=turn(r.B['la'+s],q.f,n);G['hand_'+s]=turn(r.B['ha'+s],f,bar);const ax=V(0,0,0).crossVectors(uu,f),c=mx(a0.c,a1.c);for(const F of FING)for(const j of [1,2,3])G[F+'0'+j+'_'+s]=new THREE.Quaternion().setFromAxisAngle(ax,c*j*RAD).multiply(G['hand_'+s]);for(const j of [1,2,3])G['thumb0'+j+'_'+s]=new THREE.Quaternion().setFromAxisAngle(ax,c*0.5*j*RAD).multiply(G['hand_'+s]);}
    {const a=l0.a.lerp(l1b.a,w);a.y+=from===to?0:0.06*Math.sin(Math.PI*w);const q=two(hip,a,t1,t2,l0.p.normalize().lerp(l1b.p.normalize(),w));let n=V(0,0,0).crossVectors(q.u,q.f);if(prone&&n.length()>1e-4&&n.x>0||!prone&&n.x<0)n.negate();if(n.length()<1e-4)n=V(prone?-1:1,0,0);
      G['thigh_'+s]=turn(r.B['th'+s],q.u,n);G['calf_'+s]=turn(r.B['ca'+s],q.f,n);G['foot_'+s]=l0.F.slerp(l1b.F,w);G['toes_'+s]=G['foot_'+s].clone();}}
  onto(S,G,A);};
// (what somebody does at a time: each a while, then slowly on to the next; sd: 0..1, which they are)
R.lieAt=(S,k,t,sd)=>{const F=FAM[LIE[k].pr?1:0],i0=F.indexOf(k),D=17+sd*14,T=t+sd*D*0.8,i=Math.floor(T/D),e=ease(0,2.6,T-i*D);R.lie(S,F[(i0+Math.max(0,i-1))%F.length],i?F[(i0+i)%F.length]:k,i?e:0,t,sd);};
R.rig=(o,key)=>{const B=bones(o);return {b:B.b,r:rest(B.sk,key),k:1};};
// ---- the machines, joined: aS says what turns: (its axle's y, z, how: 1 a wheel, 2 the cranks, 3 a pedal kept level); aT, each one's (wheel's turn, cranks' turn)
R.geo=(kind,g)=>{const bike=kind==='bike',M=bike?R.BIKE:R.SCOT,L=bike?[[g('rideF'),0,0,0,0],...M.wh.map(w=>[g('rideW'),...w,1]),[g('rideC'),...M.bb,2],...[1,-1].map(s=>[g('rideP'),s*(M.px+0.004),M.bb[1],s*M.cr,3])]:[[g('scotF'),0,0,0,0],...M.wh.map(w=>[g('scotW'),...w,1])];
  let nv=0,ni=0;for(const [q] of L){nv+=q.attributes.position.count;ni+=q.index.count;}const P=new Float32Array(nv*3),S=new Float32Array(nv*3),N=new Int8Array(nv*3),C=new Uint16Array(nv*4),K=new Uint8Array(nv),I=nv>65535?new Uint32Array(ni):new Uint16Array(ni);let v=0,j=0;
  for(const [q,x,y,z,how] of L){const a=q.attributes,n=a.position.count,cy=how===3?M.bb[1]:y,cz=how===3?M.bb[2]:z;for(let i=0;i<n;i++){P.set([a.position.getX(i)+x,a.position.getY(i)+y,a.position.getZ(i)+z],(v+i)*3);S.set([cy,cz,how],(v+i)*3);const f=a.normal.array instanceof Int8Array?1:127;for(let c=0;c<3;c++)N[(v+i)*3+c]=a.normal.array[i*a.normal.itemSize+c]*f;for(let c=0;c<4;c++)C[(v+i)*4+c]=a.color.array[i*4+c];K[v+i]=a.mt?a.mt.array[i*a.mt.itemSize]:0;}
    for(let i=0;i<q.index.count;i++)I[j++]=v+q.index.array[i];v+=n;}
  const G=new THREE.BufferGeometry(),A=(n,a,s,z)=>G.setAttribute(n,new THREE.BufferAttribute(a,s,z));A('position',P,3);A('normal',N,3,true);A('color',C,4,true);A('mt',K,1);A('aS',S,3);G.setIndex(new THREE.BufferAttribute(I,1));return G;};
R.VERT='if(aS.z>0.5){vec2 d=transformed.yz-aS.xy;if(aS.z<2.5){float a=aS.z<1.5?aT.x:aT.y,c=cos(a),s=sin(a);transformed.yz=aS.xy+vec2(c*d.x-s*d.y,s*d.x+c*d.y);}else{float c=cos(aT.y),s=sin(aT.y),z=transformed.x>0.0?'+R.BIKE.cr.toFixed(3)+':-'+R.BIKE.cr.toFixed(3)+';transformed.yz+=vec2(-s*z,c*z-z);}}\n';
// ---- far away: a simple figure, its legs' round worked into two numbers a corner (where = middle + c cos + s sin of the cranks)
R.far=(T0,key,kind,ctrPose,geo,ks)=>{const N=kind==='bike'?8:1,F=[];for(let i=0;i<N;i++)F.push(ctrPose(T0,geo(),'Idle',0,o=>{const S=R.rig(o,key);S.k=1/ks;R.pose(S,kind,{th:i/N*6.28318,t:0.4,kick:-1});},true));
  const g=F[0],n=g.attributes.position.count*3,m=new Float32Array(n),c=new Float32Array(n),s=new Float32Array(n);F.forEach((f,i)=>{const a=f.attributes.position.array,t=i/N*6.28318;for(let k=0;k<n;k++){m[k]+=a[k]/N;if(N>1){c[k]+=2*a[k]*Math.cos(t)/N;s[k]+=2*a[k]*Math.sin(t)/N;}}});
  g.setAttribute('position',new THREE.BufferAttribute(m,3));g.setAttribute('pB',new THREE.BufferAttribute(c,3));g.setAttribute('nB',new THREE.BufferAttribute(s,3));return g;};
return R;})();

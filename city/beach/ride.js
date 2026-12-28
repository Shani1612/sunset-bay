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
    else{A.pelvis=pt(0.010-0.015*kd+0.010*Math.sin(t*0.9)+bend*0.03,M.deck,-0.030+0.02*kd);A.pelvis.y+=P.pelvis.y+lift-(0.036+0.006*Math.sin(t*2.3)+0.115*kd)*k;}};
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
      if(kick>=0){const K=kick,q=ease(0,0.24,K),s1=ease(0.24,0.52,K),q2=ease(0.52,1,K);x=-0.028-0.175*q+0.175*ease(0.70,1,K);z=-0.115+0.30*q-0.64*s1+0.34*q2;y=K<0.24?y0*(1-q)+0.07*Math.sin(Math.PI*q):K<0.52?0:y0*ease(0.52,0.86,K)+0.13*Math.sin(Math.PI*q2);p=K<0.24?-10*Math.sin(Math.PI*q):K<0.52?34*s1*s1:34*(1-ease(0.52,0.86,K));yw=-33+27*q-27*ease(0.74,1,K);kn.set(-0.42+0.34*kd,0.1,1);}
      at=pt(x,y,z);F=ry(yw).multiply(rx(p));}
    const ank=at.clone().add(V(an.x-ba.x,an.y+lift,an.z-ba.z+0.012).applyQuaternion(F)),L=r['leg'+s],q=two(A['thigh_'+s],ank,L[0],L[1],kn);let n=V(0,0,0).crossVectors(q.u,q.f);if(n.length()<1e-4)n=X.clone();
    G['thigh_'+s]=turn(r.B['th'+s],q.u,n);G['calf_'+s]=turn(r.B['ca'+s],q.f,n);G['foot_'+s]=F;G['toes_'+s]=!bike&&kick>0.24&&kick<0.6?ry(-8).multiply(rx(6)):F;(R.dbg||(R.dbg={}))[s]=q.miss;}
  // (onto the bones: each turned from its parent's turn; the hips also set in their place)
  const D={};for(const n of NAMES)if(G[n])D[n]=G[n].clone().multiply(r.q[n]);
  for(const n of NAMES){const e=b[n];if(!e||!D[n])continue;const p=r.par[n],Q=p&&(D[p]||r.q[p]);e.quaternion.copy(Q?T.q.copy(Q).invert().multiply(D[n]):D[n]);}
  const R0=r.par.pelvis;if(R0){const e=b[R0];e.position.copy(r.p[R0]);e.quaternion.copy(r.q[R0]);b.pelvis.position.copy(A.pelvis).sub(r.p[R0]).applyQuaternion(T.q.copy(r.q[R0]).invert());}else b.pelvis.position.copy(A.pelvis);
  R.lean=lean;return lean;};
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

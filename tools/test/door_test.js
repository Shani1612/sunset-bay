// the doors, by walking: the player kept walking at each door (it must open and let him in), one that is locked (it must stop him), the leaf's sweep against the frame, a shopper's way in
(async()=>{const out=[],P=g.player,D=g.dev,st=D('TLVST'),fr=async n=>{for(let k=0;k<n;k++){D('stDoors')(1/30);}};
 for(const S of st.shops.concat(st.mall||[])){const L=(u,v)=>D('stLocal')(S.o,u,v);const o=S.o,f=o.f,mx=(o.door.a[0]+o.door.b[0])/2,mz=(o.door.a[1]+o.door.b[1])/2;
  P.x=mx-f[0]*5;P.z=mz-f[1]*5;P.y=o.y;g.freeCam([P.x,2,P.z],[mx,1.5,mz],-55,true);for(let k=0;k<300&&(!S.door||(!S.mall&&!S.root));k++){g.tick(1,1/30);await new Promise(r=>setTimeout(r,60));}
  const K=S.door;if(!K){out.push([o.n,'no door']);continue;}if(!K.L){out.push([o.n,'shutter only']);continue;}
  const walk=(lock)=>{D('stLock')(S,lock,true);K.t=0;for(const l of K.lv)l.a=l.o=0;P.a=Math.atan2(K.fx,K.fz);P.spd=2.2;D('doorPose')(K);const fx=K.fx,fz=K.fz;const p={x:K.mx-fx*2.6,z:K.mz-fz*2.6,y:o.y};let tmin=1,blk=0;
    for(let k=0;k<110;k++){P.x=p.x;P.z=p.z;D('stDoors')(1/30);const x0=p.x,z0=p.z;p.x+=fx*2.2/30;p.z+=fz*2.2/30;const q={x:p.x,y:p.y,z:p.z};D('tlvCollide')(q,0.3);if(Math.hypot(q.x-p.x,q.z-p.z)>1e-4)blk++;p.x=q.x;p.z=q.z;}
    return [+((p.x-K.mx)*fx+(p.z-K.mz)*fz).toFixed(2),blk,+K.t.toFixed(2)];};
  const pp=S.pp;S.pp=[];const a=walk(false),b=walk(true);S.pp=pp;D('stLock')(S,false,true);
  P.x=K.mx-K.fx*5;P.z=K.mz-K.fz*5;K.t=1;for(const l of K.lv)l.a=1.5;P.spd=0;for(let k=0;k<130;k++)D('stDoors')(1/30);
  // the leaf's corners in the doorway's own frame, all the way round: never past the frame's inner edge line
  let bad=0;const V=g.player.pos&&g.player.pos.clone?g.player.pos.clone():g.camera.position.clone(),inv=K.g.matrixWorld.clone().invert();for(let t=-1;t<=1.001;t+=0.05){K.t=Math.abs(t);for(const l of K.lv)l.a=t*1.6;D('doorPose')(K);K.g.updateMatrixWorld(true);for(const s of [K.L,K.R])s.traverse(m=>{if(!m.isMesh||m.parent===K.sg||(m.parent&&m.parent.parent===K.sg))return;const A=m.geometry.attributes.position;for(let i=0;i<A.count;i+=1){V.fromBufferAttribute(A,i).applyMatrix4(m.matrixWorld).applyMatrix4(inv);if(K.X.kind!=='slide'&&Math.abs(V.x)>K.hw-0.019&&Math.abs(V.z)<0.038)bad++;}});}
  K.t=0;for(const l of K.lv)l.a=l.o=0;D('doorPose')(K);
  out.push([o.n,K.X.kind,'in',a,'locked',b,'shut again',+K.t.toFixed(2),'in frame',bad]);}
 return out;})()

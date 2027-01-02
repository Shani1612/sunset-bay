// (run inside the page by ap_drive.js, in the game's own scope) The player's car is put at the start of a way and driven along it by the game's own physics: the wheel
// and the pedals go through the touch stick. It waits for the squares ahead as a real drive would have them by then. Looks for: a step in the ground, being stuck or
// thrown, leaving the way, a hole (no ground), damage. W: [x, z, speed, ...] 6 m apart.
async function apDrive(W,o){const n=W.length/3,P=i=>[W[i*3],W[i*3+1],W[i*3+2]],R={km:0,t:0,bad:[],js:[],stuck:0,slow:0},bad=(k,v)=>{if(R.bad.length<60)R.bad.push([k,Math.round(c.x),Math.round(c.z),+(+v).toFixed(2)]);};
  if(!player.car){const q=ALLCARS.find(q=>q.hidden&&!isBus(q.kind))||makeCar('sedan','#8a1216');q.hidden=false;q.mode='parked';const a=P(0);q.x=a[0];q.z=a[1];player.x=a[0];player.z=a[1];enterCar(q);}
  let py=0;const c=player.car,put=i=>{const a=P(i),b=P(Math.min(n-1,i+1));c.x=a[0];c.z=a[1];c.a=c.prevA=Math.atan2(b[0]-a[0],b[1]-a[1]);c.y=groundY(c.x,c.z,i>(o.from||0)?py+3:1e9);c.v=6;c.vx=Math.sin(c.a)*6;c.vz=Math.cos(c.a)*6;player.x=c.x;player.z=c.z;player.y=c.y;};
  let i=o.from||0;const end=Math.min(n-2,o.to||n);camera.position.set(P(i)[0],20,P(i)[1]);AP.ms=60;const wait=async()=>{for(let q=0;q<900;q++){AP.tick(.03,c.x,c.z);if(AP.S)AP.S.tick(.03,c.x,c.z);if(AP.idle())return;await new Promise(r=>setTimeout(r,3));}bad('the squares did not come',0);};
  c.x=P(i)[0];c.z=P(i)[1];await wait();if(o.y!==undefined)c.y=o.y;put(i);if(o.y!==undefined)c.y=o.y;py=c.y;let mk=0,still=0,k=0,t0=performance.now(),dh=0,last=i,steps=0,ppy=0;const dt=1/30;
  while(i<end&&performance.now()-t0<o.ms){
    let bd=1e9,bi=i;for(let q=i;q<Math.min(n,i+14);q++){const d=Math.hypot(P(q)[0]-c.x,P(q)[1]-c.z);if(d<bd){bd=d;bi=q;}}i=bi;const v=Math.hypot(c.vx,c.vz),L=Math.max(7,v*.75),j=Math.min(n-1,i+Math.ceil(L/6)),T=P(j),want=Math.atan2(T[0]-c.x,T[1]-c.z);let e=want-c.a;e-=Math.round(e/6.28319)*6.28319;
    touch.x=-Math.max(-1,Math.min(1,e*3.2));const V=Math.min(P(i)[2],P(Math.min(n-1,i+1))[2])*(o.k||1);touch.y=v<V-.5?-1:v>V+1.5?.9:-.3;
    if(!o.cars)for(const q of ALLCARS)if(q!==c&&q.mode==='ai'&&Math.hypot(q.x-c.x,q.z-c.z)<45){q.hidden=true;q.mode='parked';}
    const t1=performance.now();update(dt);R.js.push(performance.now()-t1);steps++;R.t+=dt;R.km+=v*dt/1000;const dy=c.y-py,vy=dy/dt;if(Math.abs(dy)>.16+v*dt*.13)bad('a step',dy);else if(Math.abs(vy-ppy)>4.5)bad('a jolt',vy-ppy);ppy=vy;py=c.y;
    if(bd>9){bad('off the way',bd);put(i+2);py=c.y;ppy=0;}if(v<.8)still+=dt;else still=0;if(still>3){bad('stuck',i);R.stuck++;i+=4;put(i);py=c.y;ppy=0;still=0;}
    const g=groundY(c.x,c.z,c.y);if(!(g>-50))bad('a hole',g||0);
    if(R.km>=mk){mk+=1.5;const m=renderer.info.memory;(R.mem=R.mem||[]).push([+R.km.toFixed(1),Math.round(performance.memory.usedJSHeapSize/1e6),m.geometries,m.textures,AP.cells.size]);}      // (km, heap MB, geometries, textures, squares)
    if(++k%8===0){await new Promise(r=>setTimeout(r,0));if(!AP.idle())await wait();}}
  touch.x=touch.y=0;R.i=i;R.n=n;R.y=c.y;R.done=i>=end;R.js.sort((a,b)=>a-b);const J=R.js;R.js=[J[J.length>>1],J[Math.floor(J.length*.99)],J[J.length-1]].map(v=>+v.toFixed(1));R.km=+R.km.toFixed(2);R.t=Math.round(R.t);R.hp=c.hp;R.dmg=c.dmg;return R;}

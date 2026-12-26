/* A close look at every side of each car, in the open game (live.js, W=1000 H=600), an expression: the pictures come back as [name, jpeg].
   (echo 'window.KS="hatch city";window.VS="front,rear";'; cat tools/test/car_detail.js) | curl -s --data-binary @- 127.0.0.1:9099/eval
   Views: front rear side roof wheel lamp tail mirror cabin doors boot bonnet and by distance d15 d40 d60 d100 d150. NIGHT is as the game's clock is. */
(async()=>{const T=g.prof.TLVT,pl=g.player,D=g.dev,wait=()=>new Promise(r=>setTimeout(r,25)),out=[];
const COL={hatch:'#a51d1f',city:'#d9a400',sedan:'#59636b',wagon:'#27406b',cross:'#4d5b45',suv:'#b08d57',pickup:'#7c1518',van:'#a9aaa8',coupe:'#1d4f8f',taxi:'#a9aaa8'};
if(!window.__at){const P=[330,48];pl.x=P[0];pl.z=P[1];pl.y=.2;g.freeCam([P[0],3,P[1]],[P[0]+5,2,P[1]],50,true);const t0=performance.now();
  for(let i=0;i<300&&performance.now()-t0<60000;i++){g.tick(2,1/30);if(i%6===0)g.step(1,1/60);await wait();if(i>90&&!g.warm())break;}
  let sun;g.scene.traverse(o=>{if(o.isDirectionalLight&&o.castShadow)sun=o;});const d=sun.position.clone().sub(sun.target.position).normalize(),L=[],S=[];
  g.scene.traverseVisible(o=>{if(o.isMesh&&!o.isSkinnedMesh&&o.geometry.attributes.position&&o.geometry.attributes.position.isBufferAttribute)S.push(o);});const R=new THREE.Raycaster();R.camera=g.camera;
  for(const e of T.drive)if(/^(primary|secondary|tertiary)$/.test(e.type)&&!e.lo)for(let u=25;u<e.s1-e.s0-25;u+=18)for(const q of [1,-1]){const N=g.prof.tlvLanesN(e,q);if(!N)continue;const p=g.prof.tlvPos(e,q,N-1,u);if(Math.hypot(p.x-P[0],p.z-P[1])<130)L.push({x:p.x,z:p.z,y:g.groundY(p.x,p.z),a:p.a,side:d.x*Math.cos(p.a)-d.z*Math.sin(p.a)});}
  for(const o of L){o.ok=0;if(o.side>.1)for(const f of [-2,0,2]){R.set(new THREE.Vector3(o.x+Math.sin(o.a)*f,o.y+2.6,o.z+Math.cos(o.a)*f),d);R.far=80;try{if(!R.intersectObjects(S,false).length)o.ok++;}catch(e){}}}
  L.sort((a,b)=>b.ok-a.ok||b.side-a.side);window.__at=L[0];}
const S=window.__at,s=Math.sin(S.a),q=Math.cos(S.a);
for(const k of (window.KS||'hatch').split(' ')){const c=g.prof.makeCar(k,window.HEX||COL[k]);if(!/pickup|van|taxi/.test(k))Object.assign(c,{tint:window.TINT===undefined?.5:TINT,two:false,rack:window.RACK||0,rimI:0,rimC:null});if(window.__last)window.__last.hidden=true;window.__last=c;c.dirt=.25;
  const X=c.vis?c.vis.T.x:D(`CARS['${k==='taxi'?'taxi':k}']`).x,hl=c.len/2,hw=c.hw;
  let turn=0;const clear=()=>{c.hidden=false;c.mode='parked';c.x=S.x;c.z=S.z;c.y=S.y;c.a=c.prevA=S.a+(turn||0);c.v=c.vx=c.vz=0;for(const o of g.cars)if(o!==c&&Math.hypot(o.x-c.x,o.z-c.z)<(window.CLR||13)&&T.cars.includes(o))o.hidden=true;for(const p of g.peds)if(p.g&&Math.hypot((p.x||0)-c.x,(p.z||0)-c.z)<6)p.g.visible=false;};
  // (f forward, l to its left, h up, all from the car's middle on the ground)
  const w=(f,l,h)=>[S.x+s*f+q*l,S.y+h,S.z+q*f-s*l],V={front:[[hl+3.1,2.6,1.35],[0.3,0,.62],36],rear:[[-hl-3.1,2.6,1.45],[-0.3,0,.68],36],side:[[0,6.6,1.15],[0,0,.68],40],roof:[[hl+1.8,2.3,3.4],[0,0,.8],44],
    wheel:[[X.wheels_front+.35,hw+1.15,.62],[X.wheels_front,hw-.1,.36],40],lamp:[[hl+1.25,hw*.5+.65,.95],[hl-.25,hw*.55,.66],38],nose:[[hl+2.3,0.15,.85],[hl-.5,0,.56],40],tail:[[-hl-1.3,hw*.5+.55,1.05],[-hl+.2,hw*.5,.78],40],back:[[-hl-2.4,0.1,1.1],[-hl+.4,0,.72],42],mirror:[[X.door_hinge[2]+1.2,hw+1.0,1.3],[X.door_hinge[2]-.5,hw-.1,.95],42],
    cabin:[[X.steer_c[2]-.95,.0,1.22],[X.steer_c[2]+.3,.12,.86],70],glass:[[X.steer_c[2]-.1,hw+1.4,1.35],[X.steer_c[2]-.35,0,.92],36],doors:[[1.2,5.2,1.7],[-0.1,0,.7],44],boot:[[-hl-2.7,1.3,1.8],[-hl+.6,0,.8],42],bonnet:[[hl+1.7,1.0,2.0],[hl-.6,0,.7],44]};
  for(const m of [15,40,60,100,150])V['d'+m]=[[m,2.2,1.7+m*.012],[0,0,.7],Math.max(3,36*8/m)];
  const cam=v=>{turn=/^d\d/.test(v)?-.75:0;if(/^d\d/.test(v)&&window.CP){const m=+v.slice(1);g.freeCam([S.x+s*m,S.y+1.7+m*.02,S.z+q*m],w(...V[v][1]),V[v][2],true);}else g.freeCam(w(...V[v][0]),w(...V[v][1]),V[v][2],true);};clear();pl.x=S.x+q*9;pl.z=S.z-s*9;cam('front');const t1=performance.now();
  for(let n=0;n<900&&performance.now()-t1<70000;n++){clear();g.tick(1,1/60);if(n%5===0)g.step(1,1/60);await wait();if(c.vis&&c.vis.full&&c.vis.full.on&&n>20&&(n>70||!g.warm()))break;}
  const J=n=>{window.C=c;const F=c.vis&&c.vis.full;if(!F)return;for(const m in F.G){const o=n==='doors'?/^door/.test(m):n==='boot'?/boot|gate|tail|barn/i.test(m):n==='bonnet'?/bonnet|hood/i.test(m):false;if(m==='doorFL')c.door.a=o?c.door.open:0;c.jt=c.jt||{};D(`jointSet(window.C,'${m}',${o})`);}for(let i=0;i<150;i++)D('carDoors(window.C,1/60)');};
  for(const v of (window.VS||'front,rear,side,roof,wheel,lamp,tail,mirror,cabin').split(',')){if(/doors|boot|bonnet/.test(v))J(v);else if(c.jt)J('');cam(v);clear();for(let i=0;i<(/^d\d/.test(v)?2:0);i++){clear();g.step(1,1/600);if(i>1&&!g.warm())break;await wait();}clear();g.step(1,1/600);out.push([k+' '+v,g.renderer.domElement.toDataURL('image/jpeg',.9),c.vis?(c.vis.full&&c.vis.full.on?'full':'near'):'far'+c.farI]);}
}return out;})()

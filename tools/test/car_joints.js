// The car's joints at the ends of their travel: node tools/test/car_joints.js   (every joint must stay together)
const {chromium}=require('playwright'),D=__dirname;(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:200,height:150}});const err=[];p.on('pageerror',e=>err.push(e.message));
  await p.route('**/three.min.js',r=>r.fulfill({path:D+'/three.min.js'}));await p.route('**/GLTFLoader.js',r=>r.fulfill({path:D+'/three/package/examples/js/loaders/GLTFLoader.js'}));await p.goto('http://127.0.0.1:8765/car/car_viewer.html?shot=1');await p.waitForFunction('window.VIEW&&VIEW.ready',null,{timeout:40000});
  const r=await p.evaluate(()=>{const g=VIEW.rig,T=VIEW.THREE,V=()=>new T.Vector3(),mm=v=>Math.round(v*10000)/10,max={},put=(k,v)=>{max[k]=Math.max(max[k]||0,v);};let ack=null;
    for(const st of [-.6,-.3,0,.3,.6])for(const tr of [-.07,0,.07])for(const o of [1,-1]){g.state.steer=st;g.state.travel=[tr,o*tr,tr,o*tr];g.update();
      for(const s of ['FL','FR']){const k=g.king[s],a=V(),c=V();g._at(k.bj,'upright_'+s,a);g._at(k.bj,'lower_arm_'+s,c);put('ball_joint_mm',mm(a.distanceTo(c)));}
      for(const q of g.aims){const a=V(),c=V();g._at(q.a,q.ap,a);g._at(q.b,q.bp,c);const l=a.distanceTo(c);if(/tie_rod|link/.test(q.o.name))put(q.o.name+'_length_change_mm',mm(Math.abs(l-q.len)));if(/spring|damper|strut/.test(q.o.name)&&/L/.test(q.o.name)){const K=q.o.name+' length mm';max[K]=max[K]||[1e9,0];max[K][0]=Math.min(max[K][0],mm(l));max[K][1]=Math.max(max[K][1],mm(l));}}
      if(st===.6&&tr===0)ack=[g.ack.FL,g.ack.FR].map(v=>+(v*57.2958).toFixed(2));}
    const d=ack.map(v=>1/Math.tan(v/57.2958));return {max,ack,'cot difference x wheelbase (= track 1.54)':+(2.65*Math.abs(d[0]-d[1])).toFixed(3)};});
  console.log(JSON.stringify(r,null,1),err);await b.close();})();

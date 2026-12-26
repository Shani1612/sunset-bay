// Beside VIEW.set's own keys: bp:1 (the drawing over the car), flat:'side|front|rear|top', sil:1 (black on white).
// Pictures of the car viewer: node tools/test/car_shots.js OUTDIR 'name|{json for VIEW.set}' ...   (W, H; the page is opened once)
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const D=__dirname,out=process.argv[2];fs.mkdirSync(out,{recursive:true});
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:+process.env.W||900,height:+process.env.H||520}});const err=[];p.on('pageerror',e=>err.push(e.message));p.on('console',m=>{if(m.type()==='error')err.push(m.text());});
  await p.route('**/three.min.js',r=>r.fulfill({path:D+'/three.min.js'}));await p.route('**/examples/js/**',r=>{const f=r.request().url().split('/examples/js/')[1];r.fulfill({path:D+'/three/package/examples/js/'+f,contentType:f.endsWith('.wasm')?'application/wasm':'application/javascript'});});
  await p.goto((process.env.URL||'http://127.0.0.1:8765/')+'car/car_viewer.html?shot=1'+(process.env.CAR?'&car='+process.env.CAR:''));await p.addStyleTag({content:'#panel,#open,#name{display:none!important}'});
  try{await p.waitForFunction('window.VIEW&&VIEW.ready',null,{timeout:40000});}catch(e){console.log('NOT READY',err);process.exit(1);}
  const base={ex:0,lift:0,open:{},xray:false,off:[],fov:32,state:{steer:0,travel:[0,0,0,0],lamps:{},speed:0,rpm:0}};
  for(const a of process.argv.slice(3)){const i=a.indexOf('|'),n=a.slice(0,i),o=eval('('+a.slice(i+1)+')');const s=Object.assign({},base,o);if(o.flat&&!o.fov)delete s.fov;s.view=Object.assign({yaw:.75,pitch:.2,dist:7.2},o.view);s.t=o.t||[0,.62,0];s.state=Object.assign({},base.state,o.state);
    const u=await p.evaluate(async s=>{await VIEW.sheet(s.bp);VIEW.set(s);return document.getElementById('c').toDataURL('image/jpeg',.9);},s);fs.writeFileSync(path.join(out,n+'.jpg'),Buffer.from(u.split(',')[1],'base64'));}
  console.log('errors',JSON.stringify(err.slice(0,4).map(e=>(e.match(/ERROR: 0:.*/g)||[e]).slice(0,3).join(' ').slice(0,400))));await b.close();})();

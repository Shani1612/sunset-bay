// How smooth the panels are: every painted part drawn with stripes as a car factory's light tunnel would show in it; a wave in the panel is a wave in the stripes.
// CAR=sedan node tools/test/car_zebra.js OUT.jpg      (six views on one sheet)
const {chromium}=require('playwright'),fs=require('fs');const D=__dirname;
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:900,height:460}});const err=[];p.on('pageerror',e=>err.push(e.message));
  await p.route('**/three.min.js',r=>r.fulfill({path:D+'/three.min.js'}));await p.route('**/examples/js/**',r=>{const f=r.request().url().split('/examples/js/')[1];r.fulfill({path:D+'/three/package/examples/js/'+f,contentType:f.endsWith('.wasm')?'application/wasm':'text/javascript'});});
  const C=process.env.CAR||'hatch';await p.goto('http://127.0.0.1:8765/car/car_viewer.html?shot=1'+(C==='hatch'?'':'&car='+C));await p.addStyleTag({content:'#panel,#open,#name{display:none!important}'});
  await p.waitForFunction('window.VIEW&&VIEW.ready',null,{timeout:60000});
  const u=await p.evaluate(async()=>{const T=VIEW.THREE,m=new T.ShaderMaterial({side:2,vertexShader:'varying vec3 n,w;void main(){n=normalize(mat3(modelMatrix)*normal);vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}',
      fragmentShader:'varying vec3 n,w;void main(){vec3 N=normalize(n);vec3 v=normalize(w-cameraPosition);if(dot(N,v)>0.)N=-N;vec3 r=reflect(v,N);float a=atan(r.y,length(r.xz))*18.;float f=fwidth(a);float s=smoothstep(-f,f,sin(a));gl_FragColor=vec4(vec3(mix(.08,.95,s)),1.);}',extensions:{derivatives:true}});
    const st=o=>{VIEW.set(Object.assign({ex:0,lift:0,open:{},xray:false,off:[],fov:26,t:[0,.62,0]},o));VIEW.scene.traverse(q=>{if(q.isMesh&&q.material&&/^paint$|^paint_in$/i.test(q.material.name||'')){q.userData.z0=q.material;q.material=m;}});};
    const S=document.createElement('canvas');S.width=1800;S.height=1380;const g=S.getContext('2d');let i=0;const n=new Set();VIEW.scene.traverse(q=>q.isMesh&&n.add(q.material.name));
    for(const v of [[1.5708,.08,7.6],[.65,.2,7.6],[2.5,.2,7.6],[0,.25,6.5],[3.1416,.2,6.5],[1.2,.9,8]]){st({view:{yaw:v[0],pitch:v[1],dist:v[2]*1.25}});VIEW.renderer.render(VIEW.scene,VIEW.camera);const c=document.getElementById('c');g.drawImage(c,i%2*900,(i>>1)*460,900,460);i++;}
    return {u:S.toDataURL('image/jpeg',.88),n:[...n].slice(0,40)};});
  fs.writeFileSync(process.argv[2],Buffer.from(u.u.split(',')[1],'base64'));if(process.env.SAY)console.log(u.n.join(' '));console.log('errors',JSON.stringify(err.slice(0,3)));await b.close();})();

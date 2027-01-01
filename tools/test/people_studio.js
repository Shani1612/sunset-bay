// the new people in the game's own light, in the studio (city/people/people2.js): node tools/test/people_studio.js tools/test OUT.png shots.json
//   shots.json: [{who:[["M",2003],["F",1009,{"L":{"swim":1}}]],h:13,turn:0,clip:"Idle",cam:[[x,y,z],[tx,ty,tz],fov]},..] metres from the middle of the row; one picture each, side by side (COLS)
const {chromium}=require('playwright'),fs=require('fs');const {open}=require('./cg1.js');
(async()=>{const shots=JSON.parse(fs.readFileSync(process.argv[4],'utf8')),W=+process.env.W||900,H=+process.env.H||600,C=+process.env.COLS||2;
  const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium',args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--no-sandbox']}),{page,errors}=await open(b,W,H);
  await page.route(u=>/\/city\/$/.test(u.pathname),async r=>{const a=await r.fetch();r.fulfill({response:a,body:(await a.text()).replace('window.__city={','window.__city={dev:s=>eval(s),')});});      // (the game's own scope, for the studio)
  await page.goto('http://127.0.0.1:8765/city/?studio=people'+(process.env.Q||''),{waitUntil:'load'});
  await page.waitForFunction(()=>!document.getElementById('play').disabled||document.getElementById('start').classList.contains('ready')||!document.getElementById('err').hidden,null,{timeout:200000}).catch(()=>errors.push('load timeout'));
  const r=await page.evaluate(async([shots,C])=>{const g=window.__city,out=[],wait=t=>new Promise(r=>setTimeout(r,t));window.requestAnimationFrame=()=>0;g.start();g.setQuality(0,false);const D=s=>g.dev(s);for(let i=0;i<60&&D('NPC_T.length')<2;i++)await wait(300);
    const cv=document.createElement('canvas'),R=g.renderer.domElement,n=shots.length;cv.width=R.width*Math.min(C,n);cv.height=R.height*Math.ceil(n/C);const c=cv.getContext('2d');let lh=-1;
    for(let k=0;k<n;k++){const o=shots[k];if(lh!==o.h){D(`(()=>{let d=${o.h}-gameHour();d=((d%24)+24)%24;DAYOFF+=d*120;SKY.h=${o.h};WX.mode=WX.st='clear';WX.wet=0;WX.T=1e9;SKY.dirty=true;})()`);}
      if(o.who)out.push(PP2.studioMake(D,o));const S=PP2.S,q=o.cam,at=v=>[S.x+v[0],S.y+v[1],S.z+v[2]];if(S.back)S.back.visible=!o.noback;g.freeCam(at(q[0]),at(q[1]),q[2],true);
      for(let i=0;i<(lh!==o.h?(k?10:60):4);i++){g.step(1,1/1000);await wait(k||i<2?(i<2?250:60):30);}lh=o.h;g.step(1,1/1000);c.drawImage(R,(k%C)*R.width,Math.floor(k/C)*R.height);}
    window.__ps=cv.toDataURL('image/png');return out;},[shots,C]).catch(e=>({e:String(e).slice(0,600)}));
  const d=await page.evaluate(()=>window.__ps);if(d)fs.writeFileSync(process.argv[3],Buffer.from(d.split(',')[1],'base64'));console.log(JSON.stringify(r));console.log('errors',JSON.stringify(errors.slice(0,6)));await b.close();})();

// The big map (city/index.html, mapOpen): opened and closed N times by its own steps (no drawing but one frame a time), with the
// zoom, the turn and a goal in between. Run in the page: tools/test/q.sh "$(cat tools/test/map3d_test.js)". Expect same: true
// (the player, the camera, the cars and the clock as they were) and no growth of geometries, textures or the scene
(async()=>{const D=g.dev,B=D('BM'),R=g.renderer,cam=D('camera'),cars=D('ALLCARS'),raf=window.requestAnimationFrame;window.requestAnimationFrame=f=>{window._mf=f;return 0;};
const st=()=>JSON.stringify([g.player.x,g.player.y,g.player.z,g.player.a,g.player.hp,D('camYaw'),D('camPitch'),D('clock'),D('paused'),cam.position.toArray(),cam.quaternion.toArray(),cam.fov,cam.near,cam.far]);
const cs=n=>cars.slice(0,n).filter(c=>!c.hidden).map(c=>[c.x,c.z,c.a,c.v,c.mode].join()).join('|'),mem=()=>[R.info.memory.geometries,R.info.memory.textures,D('scene').children.length,performance.memory?Math.round(performance.memory.usedJSHeapSize/1e6):0];
const bad=[],M=[];for(let i=0;i<(window.MAPN_||20);i++){const n=cars.length,a=st(),c=cs(n);D('mapOpen')();if(!B.on){bad.push('no map');break;}
  for(let k=0;k<45;k++)D('mapFrame')(1/30);B.goal=i%2?{x:300-i*40,z:200+i*30}:null;D('mapRoute')();D('mapZoom')(i%3?1.8:0.3);for(let k=0;k<25;k++)D('mapFrame')(1/30);if(i%5===0)D('frame')(performance.now());
  B.goal=null;D('mapClose')();for(let k=0;k<60&&B.on;k++)D('mapFrame')(1/30);if(B.on)bad.push('open '+i);if(st()!==a)bad.push('state '+i+' '+a+' > '+st());if(cs(n)!==c)bad.push('cars '+i);
  await new Promise(r=>setTimeout(r,30));if(i%5===4)M.push(mem());}
window.requestAnimationFrame=raf;if(window._mf)raf(window._mf);return JSON.stringify({same:!bad.length,bad:bad.slice(0,3),mem:M});})()

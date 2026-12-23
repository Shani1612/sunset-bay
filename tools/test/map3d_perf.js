// The big map's cost: draw calls, triangles and JS time a frame (its step, its picture's calls, its names) from four heights.
// Run in the page as map3d_test.js. The frames themselves can't be timed here (no graphics card)
(async()=>{const D=g.dev,B=D('BM'),R=g.renderer,raf=window.requestAnimationFrame,out=[];window.requestAnimationFrame=f=>{window._mf=f;return 0;};
if(!B.on)D('mapOpen')();for(let k=0;k<45;k++)D('mapFrame')(1/30);for(let i=0;i<500;i++){D('mapBlocks')();if(B.b&&!B.b.busy&&!B.b.q.length)break;await new Promise(r=>setTimeout(r,10));}
B.goal={x:470,z:520};D('mapRoute')();for(const [x,z,d] of [[20,60,90],[20,60,330],[200,250,900],[100,100,3200]]){B.x=x;B.z=z;B.d=d;B.fill=1;for(let k=0;k<40;k++)D('mapFrame')(1/30);D('frame')(performance.now());D('frame')(performance.now());
  let a=[],b=[],c=[];for(let k=0;k<20;k++){let t=performance.now();D('mapFrame')(1/60);a.push(performance.now()-t);t=performance.now();D('mapDraw')();b.push(performance.now()-t);}
  const med=v=>+v.sort((p,q)=>p-q)[v.length>>1].toFixed(2);let mx=0;for(let k=0;k<3;k++){D('frame')(performance.now());mx=Math.max(mx,D('FT').calls);}out.push({d,calls:mx,step:med(a),names:med(b)});}
B.goal=null;D('mapRoute')();D('mapClose')();for(let k=0;k<60&&B.on;k++)D('mapFrame')(1/30);window.requestAnimationFrame=raf;if(window._mf)raf(window._mf);return JSON.stringify(out);})()

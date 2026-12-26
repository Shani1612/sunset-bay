/* Does the picture's quality hold still (a computer)? An expression for the open game (live.js): five minutes of made-up frame times for a few
   kinds of computer; each says the levels it went through and when (s). A steady one: no change; a slow one: down once or twice, then never again. */
(()=>{const D=g.dev,out={},R=(()=>{let s=7;return()=>(s=(s*16807)%2147483647)/2147483647;})(),keep=g.quality.level,sv=(()=>{try{return localStorage.getItem('sbQuality');}catch(e){return null;}})();
const run=(name,ms)=>{g.setQuality(0,true);D('PCQ.L.length=PCQ.ups=PCQ.downs=PCQ.fine=0;PCQ.skip=12;FT.n=FT.sum=FT.work=0;FT.t0=0');let t=1e7,l=[0],q=0;while(t<1e7+3e5){const d=ms((t-1e7)/1000,q);t+=d;g.frameRate(t,d,3);if(g.quality.level!==q){q=g.quality.level;l.push(q+'@'+Math.round((t-1e7)/1000));}}out[name]=l.join(' ');};
run('fast, a hitch now and then',()=>R()<.004?180:16.7);
run('drops for 3 s every 20 s',t=>t%20<3?40:16.7);
run('48 a second',()=>1000/48+R()*4);
run('30, better at a lower level',(t,q)=>[33,29,24,20,18,14][q]+R()*3);
run('swings 28 to 60 each minute',t=>t%60<30?36:16.7);
run('12 a second',(t,q)=>[83,75,66,55,48,30][q]);
g.setQuality(keep,false);try{sv===null?localStorage.removeItem('sbQuality'):localStorage.setItem('sbQuality',sv);}catch(e){}
return out;})()

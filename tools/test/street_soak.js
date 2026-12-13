// (v58c) the wide streets: 3 minutes of the city's traffic and people; the cars along a street keep to their lanes'
// middles (no wheel on a sidewalk), the people walking round the blocks stay off the road
(()=>{const g=window.__city,h=g.hw,Xs=g.Xs,Zs=g.Zs,out={carS:0,offLane:0,onWalk:0,pedS:0,pedRoad:0,ex:[]};
  const near=(v,A)=>A.reduce((b,a)=>Math.abs(a-v)<Math.abs(b-v)?a:b,A[0]);
  for(let f=0;f<180*4;f++){g.tick(8,1/30);if(f%4)continue;
    for(const c of g.cars){if(c.mode!=='ai'||!c.ai||c.ai.phase!=='lane'||c.park)continue;
      const zx=near(c.z,Zs),xx=near(c.x,Xs),onX=Math.abs(c.z-zx)<12&&Math.abs(c.x-xx)>14,onZ=Math.abs(c.x-xx)<12&&Math.abs(c.z-zx)>14;
      if(!onX&&!onZ)continue;const o=Math.abs(onX?c.z-zx:c.x-xx);out.carS++;
      if(Math.min(Math.abs(o-2.0),Math.abs(o-5.6))>0.6){out.offLane++;if(out.ex.length<4)out.ex.push(['car',+c.x.toFixed(1),+c.z.toFixed(1),+o.toFixed(2)]);}
      if(o>10.75-1.0)out.onWalk++;}
    for(const q of g.peds){if(q.mode!=='loop')continue;out.pedS++;const zx=near(q.z,Zs),xx=near(q.x,Xs),dz=Math.abs(q.z-zx),dx=Math.abs(q.x-xx);
      if((dz<10.75&&dx>16)||(dx<10.75&&dz>16)){out.pedRoad++;if(out.ex.length<8)out.ex.push(['ped',+q.x.toFixed(1),+q.z.toFixed(1)]);}}}
  return out;})()

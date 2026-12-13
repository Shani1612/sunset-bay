// (v58c) the street out to the highway: the cars from the city up the entrances and the ones off the exits back into
// the city's wide street, through the narrowing; their side offset from the street's middle as they pass it
(()=>{const g=window.__city,h=g.hw,P=h.HWpaths,CZ=g.Zs[4],X0=g.Xs[6],out={toHw:0,toCity:0,nan:0,stuck:0,lat:{},maxJump:0};
  const st=new Map();
  for(let f=0;f<180*6;f++){g.tick(5,1/30);
    for(const c of g.cars){if(!isFinite(c.x)){out.nan++;continue;}const s=st.get(c)||{};
      const onP=c.hwy&&c.hwy.path&&(c.hwy.path===P.SBE||c.hwy.path===P.NBE)?'E':c.hwy&&c.hwy.path&&(c.hwy.path===P.SBX||c.hwy.path===P.NBX)?'X':null;
      if(onP==='E'&&s.p!=='E'&&s.mode==='ai')out.toHw++;
      if(c.mode==='ai'&&s.p==='X')out.toCity++;
      if(s.x!==undefined&&c.x>X0&&c.x<X0+60&&Math.abs(c.z-CZ)<12){const j=Math.hypot(c.x-s.x,c.z-s.z);if(j>out.maxJump&&j<20)out.maxJump=j;
        const b=Math.round((c.x-X0)/10)*10,k=(c.z>CZ?'+':'-')+b;const L=out.lat[k]||(out.lat[k]=[99,0]);const v=Math.abs(c.z-CZ);L[0]=Math.min(L[0],+v.toFixed(2));L[1]=Math.max(L[1],+v.toFixed(2));}
      s.p=onP;s.mode=c.mode;s.x=c.x;s.z=c.z;st.set(c,s);}}
  return out;})()

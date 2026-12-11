(()=>{const I=h.ICS,st={exit:0,ent:0,h6:0,nan:0,stuck:0,maxOn:0},seen=new Set();
for(let k=0;k<60;k++){g.step(90,1/30);let on=0;
  for(const c of g.cars){if(!isFinite(c.x)||!isFinite(c.z)||!isFinite(c.y)){st.nan++;continue;}
    const H=c.hwy;if(!H||!H.path||!H.path.ic)continue;on++;const key=c.id+'|'+(H.path.merge?'e':'x')+H.path.len.toFixed(0);
    if(!seen.has(key)){seen.add(key);if(H.path.merge)st.ent++;else st.exit++;if(H.path.ic.al)st.h6++;}
    if(c.v<0.2&&H.s<H.path.len-1)st.stuck++;}
  st.maxOn=Math.max(st.maxOn,on);}
return st;})()

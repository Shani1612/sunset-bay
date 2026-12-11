(()=>{const RW=h.RW,st={inZone:0,bad:0,badV:0,nan:0,stuck:0,maxV:0,ic:0};
for(let k=0;k<80;k++){g.step(90,1/30);
  for(const c of g.cars){if(!isFinite(c.x)||!isFinite(c.z)){st.nan++;continue;}const H=c.hwy;if(!H||H.path||H.al||H.dir!==RW.dir)continue;
    if(H.hs>RW.s0+40&&H.hs<RW.s1-20){st.inZone++;const L=h.hwSV(c.x,c.z);if(L&&Math.abs(L.s-H.hs)<5){st.maxV=Math.max(st.maxV,L.v);if(L.v>11.6)st.badV++;}else st.ic++;if(H.lane===3)st.bad++;}
    if(H.hs>RW.s0-800&&H.hs<RW.s1&&c.v<0.3)st.stuck++;}}
return st;})()

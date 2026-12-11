// (v38) the planes' gear over 40 simulated minutes (apStep + apGearStep): expect gearBad 0 (no landing with it not
// down), gearLate 0 (no departure gone with it not up), gearGround 0 (never up on the ground); the wheels rolled
// (rl) forward on landings and take-offs, back on pushbacks; each type's gear units and wheels as loaded
(()=>{const h=g.hw,F=h.APF,L=F.log,roll={},back={};
  for(let i=0;i<24000;i++){const r0=F.planes.map(p=>p.rl||0);h.apStep(0.1);h.apGearStep(0.1);
    F.planes.forEach((p,k)=>{const d=(p.rl||0)-r0[k];if(d>0)roll[p.type]=(roll[p.type]||0)+d;else if(p.st==='push'&&d<0)back[p.type]=(back[p.type]||0)-d;});}
  const units={};for(const t in h.APGEAR)units[t]=h.APGEAR[t].map(u=>u[0]+':'+u[8].length);
  return JSON.stringify({gearBad:L.gearBad||0,gearLate:L.gearLate||0,gearGround:L.gearGround||0,landings:L.landings,takeoffs:L.takeoffs,
    roll:Object.fromEntries(Object.entries(roll).map(([k,v])=>[k,Math.round(v)])),back:Object.fromEntries(Object.entries(back).map(([k,v])=>[k,Math.round(v)])),units});})()

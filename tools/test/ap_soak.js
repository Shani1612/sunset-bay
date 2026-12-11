// the airliners: 15 simulated minutes of the scheduler (g.hw.apStep, no drawing), then its log: runway violations
// (expect 0), the closest two ground planes came (expect > 35), landings and take-offs, go-arounds (expect 0: nobody is
// on the runway), planes stuck over 5 min (expect 0), each plane's cycles and the states it went through
(()=>{const F=g.hw.APF,seen=F.planes.map(()=>new Set());
  for(let i=0;i<(typeof N!=="undefined"?N:9000);i++){g.hw.apStep(0.1);F.planes.forEach((p,k)=>seen[k].add(p.st));}
  return JSON.stringify({log:F.log,planes:F.planes.map((p,k)=>({t:p.type,st:p.st,cyc:p.cyc,seen:[...seen[k]].join(',')})),rwy:F.rwy&&F.rwy.type,apron:F.apron&&F.apron.type});})()

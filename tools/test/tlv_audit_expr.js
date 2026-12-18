// Tel Aviv's roads audit (run as PRE of tlv_test.js after the world is in): counts and a few examples of each fault
(() => {
  const P = g.prof, R = P.TLVR, at = P.tlvRoadAt, E = R.edges, out = {}, ex = {};
  const bump = (k, x, z) => { out[k] = (out[k] || 0) + 1; if (!ex[k]) ex[k] = []; if (ex[k].length < 4) ex[k].push([Math.round(x), Math.round(z)]); };
  const pt = (e, S, o) => { const q = e.P; let acc = 0; for (let i = 1; i < q.length; i++) { const a = q[i - 1], b = q[i], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (acc + L >= S || i === q.length - 1) { const t = L ? Math.min(1, Math.max(0, (S - acc) / L)) : 0, ux = (b[0] - a[0]) / (L || 1), uz = (b[1] - a[1]) / (L || 1);
      return [a[0] + (b[0] - a[0]) * t - uz * o, a[1] + (b[1] - a[1]) * t + ux * o]; } acc += L; } };
  // the drawn footways and cycleways: their middle on the asphalt
  for (const [Q] of R.wdrawn) for (let i = 1; i < Q.length; i++) { const a = Q[i - 1], b = Q[i], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    for (let s = 0; s < L; s += 2) { const x = a[0] + (b[0] - a[0]) * s / L, z = a[1] + (b[1] - a[1]) * s / L; if (at(x, z)) bump('walkOnRoad', x, z); } }
  // things on the road
  for (const it of P.ITEMS) if (at(it.x, it.z, 0.3)) bump('thingOnRoad_' + it.name, it.x, it.z);
  for (const S of P.LODSETS) for (const p of S.list) if (at(p[0], p[2], 0.4)) bump('treeOnRoad', p[0], p[2]);
  // the drawn sidewalks and medians over another street's asphalt
  for (const [e, sg, ra, rb] of R.runs) { const h = sg > 0 ? e.hr : e.hl, sw = sg > 0 ? e.sr : e.sl, md = sg > 0 ? e.mr : e.ml;
    for (let S = ra + 1; S < rb - 1; S += 3) { const [x, z] = pt(e, S, sg * (h + (md || sw) / 2)), q = at(x, z, 0, e); if (q && q.e !== e && q.k === 'r') bump(md ? 'medianOverRoad' : 'walkOverRoad', x, z); } }
  // parked cars by junctions and crossings, or overlapping
  const T = P.TLVT, cr = (P.TLVD.roads.crossings || []).map(c => { const e = E[c.e]; return e && e.T ? pt(e, c.s, 0) : null; }).filter(Boolean);
  const pk = [...T.park.values()];
  for (const c of pk) { for (const n of R.nodes) if (n.e.length >= 3 && Math.hypot(n.x - c.x, n.z - c.z) < n.r + 5) { bump('parkByJunction', c.x, c.z); break; }
    if (cr.some(q => Math.hypot(q[0] - c.x, q[1] - c.z) < 6)) bump('parkByCrossing', c.x, c.z); }
  for (let i = 0; i < pk.length; i++) for (let j = i + 1; j < pk.length; j++) if (Math.hypot(pk[i].x - pk[j].x, pk[i].z - pk[j].z) < 4.5) bump('parkOverlap', pk[i].x, pk[i].z);
  // the traffic, after a minute: overlapping or stuck
  for (let k = 0; k < 60; k++) g.step(30, 1 / 30);
  const act = T.cars.filter(c => !c.hidden);
  for (let i = 0; i < act.length; i++) for (let j = i + 1; j < act.length; j++) if (Math.hypot(act[i].x - act[j].x, act[i].z - act[j].z) < 2.5) bump('carOverlap', act[i].x, act[i].z);
  for (const c of act) if (c.stuck > 5) bump('carStuck', c.x, c.z);
  for (const c of act) if (c.td && c.td.e && !c.td.turn && !at(c.x, c.z, 0.5)) bump('carOffRoad', c.x, c.z);
  for (const q of T.peds) if (at(q.x, q.z) && !(q.path && q.path[0] && (q.path[0].fast || q.path[0].wait))) bump('pedOnRoad', q.x, q.z);
  return { out, ex, cars: act.length, park: pk.length, peds: T.peds.length };
})()

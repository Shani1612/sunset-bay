// Tel Aviv's roads audit (run as PRE of tlv_test.js after the world is in): counts and a few examples of each fault
(() => {
  const P = g.prof, R = P.TLVR, at = P.tlvRoadAt, E = R.edges, out = {}, ex = {};
  const bump = (k, x, z) => { out[k] = (out[k] || 0) + 1; if (!ex[k]) ex[k] = []; if (ex[k].length < 4) ex[k].push([Math.round(x), Math.round(z)]); };
  const inP = P.tlvInPoly, cellQ = (x, z) => R.rq.get(Math.floor(x / 16) + '|' + Math.floor(z / 16)) || [];
  const kAt = (x, z, ks, e) => cellQ(x, z).find(q => ks.includes(q.k) && (e === undefined || q.e === e) && inP(q.p, x, z));
  // (the road, not a crossing's landing on the sidewalk)
  const road = (x, z, m) => { for (const [dx, dz] of m ? [[0, 0], [m, 0], [-m, 0], [0, m], [0, -m]] : [[0, 0]]) if (kAt(x + dx, z + dz, ['r', 'j', 'c', 'x'])) return true; return false; };
  const pt = (e, S, o) => { const q = e.P; let acc = 0; for (let i = 1; i < q.length; i++) { const a = q[i - 1], b = q[i], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    if (acc + L >= S || i === q.length - 1) { const t = L ? Math.min(1, Math.max(0, (S - acc) / L)) : 0, ux = (b[0] - a[0]) / (L || 1), uz = (b[1] - a[1]) / (L || 1);
      return [a[0] + (b[0] - a[0]) * t - uz * o, a[1] + (b[1] - a[1]) * t + ux * o]; } acc += L; } };
  // the drawn footways and cycleways: their middle on the asphalt
  for (const [Q] of R.wdrawn) for (let i = 1; i < Q.length; i++) { const a = Q[i - 1], b = Q[i], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    for (let s = 0; s < L; s += 2) { const x = a[0] + (b[0] - a[0]) * s / L, z = a[1] + (b[1] - a[1]) * s / L; if (road(x, z)) bump('walkOnRoad', x, z); } }
  // things on the road
  for (const it of P.ITEMS) if (road(it.x, it.z, 0.3)) bump('thingOnRoad_' + it.name, it.x, it.z);
  for (const S of P.LODSETS) for (const p of S.list) if (road(p[0], p[2], 0.4)) bump('treeOnRoad', p[0], p[2]);
  // the crossings: stripes off their own asphalt, inside a junction box, two too close, an end with no sidewalk, on a
  // bend; things standing in them or their landings
  const XS = R.xs, hd = (e, s) => { const a = pt(e, s, 0), b = pt(e, s + 0.5, 0); return Math.atan2(b[1] - a[1], b[0] - a[0]); };
  const gy = (x, z) => (R.gy.get(Math.floor(x / 8) + '|' + Math.floor(z / 8)) || []).some(q => P.tlvInQuad ? P.tlvInQuad(q.p, x, z) : inP(q.p, x, z));
  for (const x of XS) { const e = x.e, m = (x.s0 + x.s1) / 2;
    for (const S of [x.s0 + 0.2, m, x.s1 - 0.2]) for (const o of [-e.hl + 0.3, e.hr - 0.3]) { const [px, pz] = pt(e, S, o); if (!kAt(px, pz, ['r'], e)) { bump('xOffRoad', px, pz); break; } }
    { const [px, pz] = pt(e, m, 0); if (kAt(px, pz, ['c'])) bump('xInBox', px, pz); }
    for (const o of [-(e.hl + 0.6), e.hr + 0.6]) { const [px, pz] = pt(e, m, o); if (!gy(px, pz) && !kAt(px, pz, ['r', 'j', 'c'], undefined)) { const g = o > 0 ? 1 : -1, md = g > 0 ? e.mr : e.ml, sw = g > 0 ? e.sr : e.sl;
      if (md) { if ((!R.refuge || !R.refuge.has(x)) && !kAt(px, pz, ['x', 'g'])) bump('xNoCurb_median', px, pz); } else bump(sw < 1 ? 'xNoCurb_noSidewalk' : 'xNoCurb_cut', px, pz); } }
    { let d = Math.abs(hd(e, x.s0) - hd(e, x.s1 - 0.5)); if (d > Math.PI) d = 2 * Math.PI - d; if (d > 0.36) { const [px, pz] = pt(e, m, 0); bump('xBend', px, pz); } } }
  for (const e of new Set(XS.map(x => x.e))) { const L = e.xs; for (let i = 1; i < L.length; i++) if (L[i].s0 - L[i - 1].s1 < 5) { const [px, pz] = pt(e, L[i].s0, 0); bump('xDup', px, pz); } }
  for (const it of P.ITEMS) if (kAt(it.x, it.z, ['x', 'l'])) bump('xBlocked_' + it.name, it.x, it.z);
  for (const S of P.LODSETS) for (const p of S.list) if (kAt(p[0], p[2], ['x', 'l'])) bump('xBlocked_tree', p[0], p[2]);
  // the drawn sidewalks and medians over another street's asphalt
  for (const [e, sg, ra, rb] of R.runs) { const h = sg > 0 ? e.hr : e.hl, sw = sg > 0 ? e.sr : e.sl, md = sg > 0 ? e.mr : e.ml;
    for (let S = ra + 1; S < rb - 1; S += 3) for (const o of [h + 0.4, h + (md || sw) / 2, h + (md || sw) - 0.4]) { const [x, z] = pt(e, S, sg * o); if (cellQ(x, z).some(q => ((q.k === 'r' && q.e !== e) || q.k === 'j') && inP(q.p, x, z))) { bump(md ? 'medianOverRoad' : 'walkOverRoad', x, z); break; } } }
  // (the junctions) paint inside a junction; an island's lawn on the asphalt, a junction or a crossing; two streets'
  // crossings over each other; a stop line on a crossing
  for (const [e, s0, s1, o0, o1, z] of R.white || []) { const [x, y] = pt(e, (s0 + s1) / 2, (o0 + o1) / 2); if (cellQ(x, y).some(q => q.k === 'j' && !(q.e && q.e.jd <= 2) && inP(q.p, x, y))) bump(z ? (z === 2 ? 'stopInJ' : 'zebraInJ') : 'paintInJ', x, y);
    if (z === 2 && cellQ(x, y).some(q => q.k === 'x' && inP(q.p, x, y))) bump('stopOnX', x, y);
    if (z === 2) { for (const [S, o] of [[s0 - 0.3, o0], [s0 - 0.3, o1], [s1 + 0.3, o0], [s1 + 0.3, o1]]) { const [a, b] = pt(e, S, o); if (cellQ(a, b).some(q => q.k === 'x' && q.e !== e && inP(q.p, a, b))) { bump('stopNearX', a, b); break; } } }
    if (!z && s1 - s0 < 1.4 && Math.abs(o1 - o0) < 0.2) bump('dashStub', x, y); }
  // (a boulevard's two crossings side by side, out of line by 0.3..12 m)
  for (const x of XS) { const t = pt(x.e, (x.s0 + x.s1) / 2, 0), t2 = pt(x.e, (x.s0 + x.s1) / 2 + 0.5, 0), ux = (t2[0] - t[0]) * 2, uz = (t2[1] - t[1]) * 2;
    for (const y of XS) { if (y === x || y.e === x.e) continue; const u = pt(y.e, (y.s0 + y.s1) / 2, 0), u2 = pt(y.e, (y.s0 + y.s1) / 2 + 0.5, 0), vx = (u2[0] - u[0]) * 2, vz = (u2[1] - u[1]) * 2;
      if (Math.abs(ux * vx + uz * vz) < 0.9) continue; const dx = u[0] - t[0], dz = u[1] - t[1], d = Math.abs(dx * ux + dz * uz), lat = Math.abs(-dx * uz + dz * ux);
      if (lat > 2 && lat < x.e.hl + x.e.hr + y.e.hl + y.e.hr + 4 && d > 0.3 && d < 6) { bump('xMisaligned', t[0], t[1]); if ((out.xMisaligned || 0) <= 8) (ex.misDbg || (ex.misDbg = [])).push([x.end, y.end, !!x.tw, !!y.tw, x.tw === y, +d.toFixed(1), +lat.toFixed(1), +(x.e.hl + x.e.hr).toFixed(1), +(y.e.hl + y.e.hr).toFixed(1), x.e.ml || x.e.mr || 0]); break; } } }
  for (const [e, sg, i0, i1] of R.isl || []) { const h = sg > 0 ? e.hr : e.hl, md = sg > 0 ? e.mr : e.ml;
    for (let S = i0; S <= i1; S += 1) for (const o of [h + 0.3, h + md - 0.1]) { const [x, y] = pt(e, S, sg * o); if (cellQ(x, y).some(q => ((q.k === 'r' && q.e !== e) || q.k === 'j' || q.k === 'x') && inP(q.p, x, y))) { bump('islandOnRoad', x, y); S = 1e9; break; } } }
  { const seen = new Set(); for (const l of R.rq.values()) for (const q of l) { if (q.k !== 'x' || seen.has(q)) continue; seen.add(q);
    const c = [(q.p[0][0] + q.p[2][0]) / 2, (q.p[0][1] + q.p[2][1]) / 2], sh = q.p.map(p => [c[0] + (p[0] - c[0]) * 0.9, c[1] + (p[1] - c[1]) * 0.9]);
    for (const p of [c, ...sh]) if (cellQ(p[0], p[1]).some(o => o.k === 'x' && o.e !== q.e && !(q.x && q.x.tw === o.x) && inP(o.p, p[0], p[1]))) { bump('xOverlap', p[0], p[1]); break; } } }
  // parked cars by junctions and crossings, or overlapping
  const T = P.TLVT, cr = XS.map(x => pt(x.e, (x.s0 + x.s1) / 2, 0));
  const pk = [...T.park.values()];
  for (const c of pk) { for (const n of R.nodes) if (n.e.length >= 3 && Math.hypot(n.x - c.x, n.z - c.z) < n.r + 5) { bump('parkByJunction', c.x, c.z); break; }
    if (cr.some(q => Math.hypot(q[0] - c.x, q[1] - c.z) < 6) || kAt(c.x, c.z, ['x'])) bump('parkByCrossing', c.x, c.z); }
  for (let i = 0; i < pk.length; i++) for (let j = i + 1; j < pk.length; j++) if (Math.hypot(pk[i].x - pk[j].x, pk[i].z - pk[j].z) < 4.5) bump('parkOverlap', pk[i].x, pk[i].z);
  // the traffic, after a minute: overlapping or stuck
  for (let k = 0; k < 60; k++) g.step(30, 1 / 30);
  const act = T.cars.filter(c => !c.hidden);
  for (let i = 0; i < act.length; i++) for (let j = i + 1; j < act.length; j++) if (Math.hypot(act[i].x - act[j].x, act[i].z - act[j].z) < 2.5) bump('carOverlap', act[i].x, act[i].z);
  for (const c of act) if (c.stuck > 5) bump('carStuck', c.x, c.z);
  for (const c of act) if (c.td && c.td.e && !c.td.turn && !at(c.x, c.z, 0.5)) bump('carOffRoad', c.x, c.z);
  for (const q of T.peds) if (road(q.x, q.z) && !(q.path && q.path[0] && (q.path[0].fast || q.path[0].wait))) bump('pedOnRoad', q.x, q.z);
  // (people on the asphalt: on a crossing, or within 1.5 m of one)
  for (const q of T.peds) if (road(q.x, q.z) && ![[0, 0], [1.5, 0], [-1.5, 0], [0, 1.5], [0, -1.5]].some(([dx, dz]) => kAt(q.x + dx, q.z + dz, ['x']))) bump('pedOffCross', q.x, q.z);
  return { jn: R.jn, jmulti: R.jmulti, jfb: R.jfb, xdrop: Object.fromEntries(Object.entries(R.xdrop || {}).map(([k, v]) => [k, v.length])), out, ex, cars: act.length, park: pk.length, peds: T.peds.length, xs: XS.length, xsig: XS.filter(x => x.sig).length, xend: XS.filter(x => x.end != null).length };
})()

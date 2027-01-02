// Every road of the running game as it is drawn, for tools/tlv/roads_check.py: lines, cross-sections, junctions, crossings, markings, heights.
// An expression: its value is a JSON string.  Use: tools/test/roads_check.sh
(() => { const R = g.dev('TLVR'), TR = g.dev('TRI'), r = v => Math.round(v * 1000) / 1000, cut = g.dev('tlvCut'), nor = g.dev('tlvNorms'), gy = g.dev('tlvGroundY'), D = g.dev('TLVD');
  const E = R.edges.filter(e => !e.ap && e.draw && e.T), P = {}, seen = new Set(), mk = [];
  for (const l of R.rq.values()) for (const q of l) if (!seen.has(q)) { seen.add(q); if (q.k === 'j') (P[q.k] || (P[q.k] = [])).push((q.t === undefined ? q.p : [0, 2, 4].map(i => [TR.a[q.t + i], TR.a[q.t + i + 1]])).map(p => [r(p[0]), r(p[1])])); }
  const Z = D.azr;
  for (const c of Z.mk) { const Q = []; let x = 0, z = 0; for (let i = 2; i < c.length; i += 2) { x += c[i]; z += c[i + 1]; Q.push([r(x / 100), r(z / 100)]); } mk.push([[0, 0, 0, 0, 0, 3, 8, 7, 7, 0, 3][c[0]], c[1], [.1, .1, .3, .15, .1, .15, .3, .4, 1, 0, .36][c[0]], Q]); }
  for (const q of Z.zs) mk.push([2, -1, .3, [[r((q[0] + q[6]) / 2), r((q[1] + q[7]) / 2)], [r((q[2] + q[4]) / 2), r((q[3] + q[5]) / 2)]]]);
  P.x = Z.zq.map(z => [[-1, z[4]], [1, z[4]], [1, z[5]], [-1, z[5]]].map(([s, o]) => [r(z[0] + z[2] * s * z[6] / 2 - z[3] * o), r(z[1] + z[3] * s * z[6] / 2 + z[2] * o)]));
  for (const z of Z.zq) { const c = (z[4] + z[5]) / 2, h = (z[5] - z[4]) / 2; mk.push([1, -1, z[6], [-h + .2, h - .2].map(o => [r(z[0] - z[3] * (c + o)), r(z[1] + z[2] * (c + o))])]); }
  for (const a of Z.ar) mk.push([4, -1, 1, [-1.2, 1.2].map(d => [r(a[0] + a[2] * d * a[4]), r(a[1] + a[3] * d * a[4])]), a[5]]);
  for (const [e, s0, s1, o0, o1, z] of R.white) { const Q = cut(e.P, s0, s1); if (Q.length < 2) continue; const N = nor(Q), o = (o0 + o1) / 2; mk.push([z || 0, e.k, r(o1 - o0), Q.map((p, i) => [r(p[0] + N[i][0] * o), r(p[1] + N[i][1] * o)]), ...(s1 - s0 < 3.1 ? [1] : [])]); }      // (1: one dash of a line, as the game cuts it)
  return JSON.stringify({ e: E.map(e => ({ k: e.k, a: e.a, b: e.b, P: e.P.map(p => [r(p[0]), r(p[1])]), y: e.lo ? Array.from({ length: Math.ceil(e.L / 3) + 1 }, (_, i) => r(e.y(Math.min(e.L, i * 3)))) : 0, L: r(e.L), s0: r(e.s0), s1: r(e.s1), hl: r(e.hl), hr: r(e.hr), sl: r(e.sl), sr: r(e.sr), lf: e.lf, lb: e.lb, lw: e.lw, LW: r(e.LW), type: e.type, name: e.name || '', one: e.one ? 1 : 0, lo: e.lo, tn: e.tn ? 1 : 0, inJ: e.inJ ? 1 : 0, az: e.az ? 1 : 0, tp: e.tp || 0, cl: e.cl || 0, cr: e.cr || 0, tw: e.tw || 0, mp: e.mp || 0 })),
    n: R.nodes.filter(Boolean).map(n => [r(n.x), r(n.z), r(n.h)]), P, mk, lines: R.lines || 0, pk: (g.dev('TLVD').index.park || []).map(a => [a.o].concat(a.h || []).map(q => q.map(p => [p[0] / 10, p[1] / 10]))) }); })()

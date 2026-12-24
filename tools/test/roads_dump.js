// Every road of the running game as it is drawn, for tools/tlv/roads_check.py: lines, cross-sections, junctions, crossings, markings, heights.
// An expression: its value is a JSON string.  Use: tools/test/roads_check.sh
(() => { const R = g.dev('TLVR'), r = v => Math.round(v * 1000) / 1000, cut = g.dev('tlvCut'), nor = g.dev('tlvNorms'), gy = g.dev('tlvGroundY'), D = g.dev('TLVD');
  const E = R.edges.filter(e => e.draw && e.T), P = {}, seen = new Set(), mk = [];
  for (const l of R.rq.values()) for (const q of l) if (!seen.has(q)) { seen.add(q); if ('jgx'.includes(q.k)) (P[q.k] || (P[q.k] = [])).push(q.p.map(p => [r(p[0]), r(p[1])])); }
  const dec = (s, T) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new T(u.buffer); };
  for (const [cx, cz, vs, xs] of (D.azr && D.azr.road) || []) { const V = dec(vs, Int16Array), X = dec(xs, Uint16Array); for (let i = 0; i < X.length; i += 3) (P.t || (P.t = [])).push([0, 1, 2].map(k => [r(cx + V[X[i + k] * 2] / 100), r(cz + V[X[i + k] * 2 + 1] / 100)])); }
  for (const [e, s0, s1, o0, o1, z] of R.white) { const Q = cut(e.P, s0, s1); if (Q.length < 2) continue; const N = nor(Q), o = (o0 + o1) / 2; mk.push([z || 0, e.k, r(o1 - o0), Q.map((p, i) => [r(p[0] + N[i][0] * o), r(p[1] + N[i][1] * o)])]); }
  return JSON.stringify({ e: E.map(e => ({ k: e.k, a: e.a, b: e.b, P: e.P.map(p => [r(p[0]), r(p[1])]), y: e.lo || e.br || R.nodes[e.a].h || R.nodes[e.b].h ? Array.from({ length: Math.ceil(e.L / 3) + 1 }, (_, i) => r(e.y(Math.min(e.L, i * 3)))) : 0, L: r(e.L), s0: r(e.s0), s1: r(e.s1), hl: r(e.hl), hr: r(e.hr), sl: r(e.sl), sr: r(e.sr), lf: e.lf, lb: e.lb, lw: e.lw, LW: r(e.LW), type: e.type, name: e.name || '', one: e.one ? 1 : 0, lo: e.lo, tn: e.tn ? 1 : 0, inJ: e.inJ ? 1 : 0, az: e.az ? 1 : 0, tp: e.tp || 0, mp: e.mp || 0 })),
    n: R.nodes.map(n => [r(n.x), r(n.z), r(n.h)]), P, mk, lines: R.lines || 0 }); })()

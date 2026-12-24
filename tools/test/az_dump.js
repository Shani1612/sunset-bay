// The streets round Azrieli as the game lays them out (lines, half-widths, trims, crossings, old junctions), for tools/tlv/az_surf.py.
// In the running game: the expression's value (a JSON string) goes to tools/tlv/raw-az-game.json.
(() => { const R = g.dev('TLVR'), r = v => Math.round(v * 1000) / 1000, near = e => e.P.some(p => p[0] > 1130 && p[0] < 2620 && p[1] > -980 && p[1] < 1750);
  const E = R.edges.filter(e => e.draw && near(e)), n = {}, y = {}, j = [], seen = new Set();
  for (const e of E) for (const i of [e.a, e.b]) { n[i] = [r(R.nodes[i].x), r(R.nodes[i].z)]; y[i] = r(R.nodes[i].h); }
  const mixed = R.nodes.filter(d => d.e.some(e => !e.az && !e.sf));
  for (const [k, l] of R.rq) { if (+k.split('|')[0] < 70) continue; for (const q of l) if (q.k === 'j' && !seen.has(q)) { seen.add(q); if (mixed.some(d => Math.abs(d.x - q.p[0][0]) < 60 && Math.abs(d.z - q.p[0][1]) < 60 && g.dev('tlvInPoly')(q.p, d.x, d.z))) j.push(q.p.map(p => [r(p[0]), r(p[1])])); } }
  return JSON.stringify({ e: E.map(e => ({ k: e.k, a: e.a, b: e.b, P: e.P.map(p => [r(p[0]), r(p[1])]), s0: r(e.T ? e.T[0][2] : 0), s1: r(e.T ? e.T[e.T.length - 1][2] : 0), hl: r(e.hl), hr: r(e.hr), sl: r(e.sl), sr: r(e.sr), ml: e.ml, mr: e.mr, type: e.type, name: e.name || '', az: e.az || e.sf ? 1 : 0, lo: e.lo ? 1 : 0, inJ: e.inJ ? 1 : 0, dk: e.dk ? 1 : 0, one: e.one ? 1 : 0 })),
    n, y, j, x: R.xs.filter(x => near(x.e)).map(x => ({ e: x.e.k, s0: r(x.s0), s1: r(x.s1), W: r(x.W), end: x.end, sig: x.sig ? 1 : 0 })) }); })()

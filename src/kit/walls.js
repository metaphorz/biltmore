// walls.js : what the visitor's body bumps into, as plain line pieces [x0,z0,x1,z1,y0,y1] in metres, taken from the same faces the walls are built from
import { inPoly } from './arch.js'
const KEEPOUT = new Set(['floggia', 'wloggia', 'porch', 'porch2'])
const PASS = new Set(['door', 'arch', 'front', 'log', 'arcade'])
export const passable = op => !op.dead && !op.bar && !op.blind && (PASS.has(op.kind) || !!op.french)
export function walls (H) {
  const out = [], R = v => Math.round(v * 1000) / 1000, add = (a, b, y0, y1) => { if (y1 - y0 < .03 || Math.hypot(b[0] - a[0], b[1] - a[1]) < .004) return; out.push([R(a[0]), R(a[1]), R(b[0]), R(b[1]), R(y0), R(y1)]) }
  // an outside wall that runs on through the inside of the house (where a lower wing meets a higher one) is not there for the visitor
  const RM = [...H.rooms.values()].filter(r => !r.shell && !KEEPOUT.has(r.id)).map(r => { const xs = r.pts.map(p => p[0]), zs = r.pts.map(p => p[1]); return { P: r.pts, y0: r.y, y1: r.y1, b: [Math.min(...xs), Math.min(...zs), Math.max(...xs), Math.max(...zs)] } }); for (const op of H.ops.values()) { const [a, b] = op.side; if (!passable(op) || !a || !b || !a.pts || !b.pts) continue; const n = op.T.length - 1, P = [a.pts[0], a.pts[n], b.pts[n], b.pts[0]].map(p => [p.x, p.z]), xs = P.map(p => p[0]), zs = P.map(p => p[1]); RM.push({ P, y0: op.y0, y1: op.y1, b: [Math.min(...xs), Math.min(...zs), Math.max(...xs), Math.max(...zs)] }) }
  const within = (x, z, y0, y1) => { const c = []; for (const r of RM) { if (x < r.b[0] || x > r.b[2] || z < r.b[1] || z > r.b[3] || r.y1 < y0 + .3 || r.y0 > y1 - .3) continue; if (inPoly(r.P, x, z)) c.push([r.y0 - .3, r.y1 + .3]) } return c }
  let put = add; const shellPut = (a, b, y0, y1) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(l / .16)), at = t => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; let run = null; const flush = t => { if (run) { for (const [u, v] of run.k) add(at(run.t), at(t), u, v); run = null } }
    for (let i = 0; i < n; i++) { const m = at((i + .5) / n), c = within(m[0], m[1], y0, y1).sort((p, q) => p[0] - q[0]), k = []; let y = y0; for (const [u, v] of c) { if (u > y + .02) k.push([y, Math.min(u, y1)]); y = Math.max(y, v) } if (y < y1 - .02) k.push([y, y1]); const s = JSON.stringify(k); if (!run || run.s !== s) { flush(i / n); run = { t: i / n, k, s } } } flush(1) }
  for (const f of H.faces) { put = f.owner.shell ? shellPut : add
    const go = f.holes.filter(h => h.op ? passable(h.op) : h.cutAll), sh = f.owner.shell
    for (const e of f.E) { if (e.open) continue; const s0 = f.S[e.i], s1 = f.S[e.i + 1], cut = [], br = [s0, s1]
      for (const h of go) { const a = Math.max(s0, h.s0), b = Math.min(s1, h.s1); if (b - a < .004) continue; const m = (h.s0 + h.s1) / 2, lo = h.bot ? h.bot(m) : h.op.y0, hi = h.top(m); if (hi < e.y0 + .05 || lo > e.y1 + 40) continue; cut.push({ a, b, lo, hi }); br.push(a, b) }
      br.sort((p, q) => p - q); const P = u => f.at(u, e), T = u => Math.max(e.y0 + .05, Math.min(60, f.top ? f.topAt(u, e) : e.y1))
      // one strip after the other: whatever is left of its height between the openings, which can lie on top of one another in a stair well
      for (let i = 0; i + 1 < br.length; i++) { const a = br[i], b = br[i + 1]; if (b - a < .004) continue; const m = (a + b) / 2, t = Math.max(T(a), T(b)); let y = e.y0; for (const c of cut.filter(c => c.a < m && c.b > m).sort((p, q) => p.lo - q.lo)) { if (c.lo > y + .02) put(P(a), P(b), y, Math.min(t, c.lo)); y = Math.max(y, c.hi) } if (t > y + .02) put(P(a), P(b), y, t) } } }
  // the jambs between the two faces of an opening
  for (const op of H.ops.values()) { if (!passable(op)) continue; const [a, b] = op.side; if (!a || !b || !a.pts || !b.pts) continue; const n = op.T.length - 1; for (const i of [0, n]) { const p = a.pts[i], q = b.pts[i]; if (Math.hypot(p.x - q.x, p.z - q.z) > .004) add([p.x, p.z], [q.x, q.z], op.y0, op.y1) } }
  return out }

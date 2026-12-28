// lining.js : what a door closes against (photograph 158): boards on both sides and under the head of the opening, 12 mm proud of the lining, in the colour of the room behind the door; their edge is the stop.
// The strip in front of them, where the leaf lies, wears the colour of the room the door opens into. One board for the whole house, stretched to size
import { M4, V } from './geo.js'
import { headAt } from './arch.js'
const L = 2.3, D = .25, T = .012
const board = H => H.lib.get('lining', g => { g.mat = 0xff00; g.bx(0, 0, -D, T, L, 0, .0022, 'w'); return { foot: null } })
const strip = H => H.lib.get('rebate', g => { g.mat = 0xff00; g.quad([.0015, 0, 0], [.0015, 0, -D], [.0015, L, -D], [.0015, L, 0], [[0, 0], [D, 0], [D, L], [0, L]]); return { foot: null } })
// k = side of the room the leaf opens into, S = styles of the two rooms, mt = material reader, jam = [material, tint] of the lining as built
export function lining (H, op, k, S, mt, jam) {
  if (op.hd.rise > 1e-6 || op.rake || op.jib || op.liftD || !S[0] || !S[1]) return
  const of = s => s.case ? s.case.mat || 'white' : null, back = of(S[1 - k]), front = of(S[k]); if (!back) return
  const n = op.T.length - 1, F = op.frame(k, 0), G = op.frame(1 - k, 0), dep = V.len(V.sub(op.P(0, 0, 0), op.P(1, 0, 0))), dep2 = V.len(V.sub(op.P(0, n, 0), op.P(1, n, 0)))
  if (F[6] * G[6] + F[8] * G[8] > -.9995 || Math.abs(dep - dep2) > .004 || dep < .115) return // walls of uneven thickness keep their plain lining
  const hd = headAt(op), w = op.w / 2; if ([-w, 0, w].some(t => hd(t) < op.y1 - .006)) return
  const z = S[k] === undefined ? null : op.side[k].f.owner.z, set = Math.min(.04, dep * .3) + .054, h = op.y1 - op.y0
  const put = (mesh, d0, d1, c) => { const s = [1, h / L, (d1 - d0) / D], q = [1, op.w / L, (d1 - d0) / D], slots = [mt(c)]
    H.put(z, mesh, M4.mul(M4.mul(F, M4.t(-w, op.y0, -d0)), M4.s(...s)), slots, { solid: false }); H.put(z, mesh, M4.mul(M4.mul(F, M4.t(w, op.y0, -d0)), M4.s(-s[0], s[1], s[2])), slots, { solid: false })
    H.put(z, mesh, M4.mul(M4.mul(F, M4.t(-w, op.y1, -d0)), M4.mul(M4.rz(-Math.PI / 2), M4.s(...q))), slots, { solid: false }) }
  put(board(H), set, dep, back); if (front) { const f = mt(front); if (f[0] !== jam[0] || f[1] !== jam[1]) put(strip(H), 0, set, front) }
}

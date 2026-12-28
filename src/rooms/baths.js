// baths.js : guest bathrooms after the photographs int 216 and 378 (the one beside the Louis XV Room, seen from the south wing's hall): six-inch wall tiles, small white floor tiles with a border, fittings of kit/bathset.js
import * as K from '../kit/all.js'
const { M, M4, X, Z, stage } = K, WT = 0xffffff, B = K.BT
const OK = ['oakRd', 0xf0d8c0]
export const BATH = { like: 'bath', bands: [[0, 1.532, 'tileSq'], [1.532, null, ['plasterT', 0x9c4d36]]], base: { h: .158, d: .018, mat: ['ceram', 0xf0ebe0] }, rail: { y: 1.525, prof: K.PR.rail(.045, .02), mat: ['ceram', 0xf0ebe0] }, floor: 'tileBt', corn: { h: .16, d: .14, mat: ['cream', 0xe8dfc4] }, case: { w: .1, d: .03, mat: OK }, win: { wood: OK, stone: OK, fw: .05, bars: [1, 1] }, reveal: OK }
const C = [[M.porc, WT], [M.bronze, 0xe0c49c], [M.oakRd, 0xe0c8a8]], MB = t => [[M.marbleW, t]]
// strip of small tiles between two lines of plain ones, along the wall from (px,py) a to b, laid to its left
const border = (r, a, b) => { const g = r.g, p = [X(a[0]), Z(a[1])], q = [X(b[0]), Z(b[1])], l = Math.hypot(q[0] - p[0], q[1] - p[1]), t = [(q[0] - p[0]) / l, (q[1] - p[1]) / l], n = [t[1], -t[0]], N = Math.max(1, Math.round(l / .35)); g.chart = -1
  const S = (d0, d1, m, c, h) => { g.mat = M[m]; g.tint = c; for (let i = 0; i < N; i++) { const s0 = l * i / N, s1 = l * (i + 1) / N, P = (s, d) => [p[0] + t[0] * s + n[0] * d, r.y + h, p[1] + t[1] * s + n[1] * d]; g.quad([...P(s0, d0)], [...P(s1, d0)], [...P(s1, d1)], [...P(s0, d1)], [[d0, s0], [d0, s1], [d1, s1], [d1, s0]]) } }
  S(.058, .222, 'tileBt', WT, .0006); S(.076, .204, 'tileBd', WT, .0012); for (const d of [.058, .076, .204, .222]) S(d - .0012, d + .0012, 'slate', 0x8a7c70, .0017); g.tint = WT }
// o: tub [px, py, deg, tap, {l, off}] at its wall, wc [px, py, deg, cx], horse [px, py, deg], basin [px, py], bell [px, py, drop], border [[a, b], …], rug
export function bathSet (H, r, o) {
  const q = stage(H, r); if (o.tub) { const [x, y, d, tap = -1, t = {}] = o.tub, l = t.l || 1.65, a = d * Math.PI / 180, off = t.off ?? .03, w = .84 + off; q.put(B.tray(H, l + .2, w), x, y, d, MB(WT), 0, { solid: false }); q.put(B.tub(H, { tap, ...(t.l ? { l } : {}) }), x + Math.sin(a) * off / .1088, y + Math.cos(a) * off / .1072, d, C, .010) }
  if (o.wc) { const [x, y, d, cx = 0, side] = o.wc; q.put(B.tray(H, .71, .682), x, y, d, MB(0xf4efe4), 0, { solid: false }); q.put(B.closet(H, { cx, ...(side ? { side } : {}) }), x, y, d, C, .010) }
  if (o.horse) q.put(B.horse(H), ...o.horse, [[M.mahog, 0x8a6a5a], [M.linen, WT]])
  if (o.basin) { const b = q.wall(K.basin(H, { w: .72, d: .48, h: .8, k: 'legs', splash: 1 }), ...o.basin, K.SV('marbleW', 'brass', 'porc'), 0, 0); if (b) H.put(r.z, K.mirror(H, .45, .6, { fr: .04 }), M4.mul(b, M4.t(0, 1.25, .012)), [[M.oakRd, WT], [M.mirror, WT], [M.oakRd, WT]], { solid: false }) }
  if (o.bell) q.hang(B.bell(H, { drop: o.bell[2] || 1.09, i: 5.2 }), o.bell[0], o.bell[1], [[M.bronze, WT]])
  for (const [a, b] of o.border || []) border(r, a, b); if (o.rug) q.rug(...o.rug); q.curtains({ noCurt: 1, val: null, blind: .45, btint: 0xf0ead8 }); return q
}

// r_pavil.js : front of the south pavilion after the close-ups ext 152 and 154 and the straight-on view 061: canted balcony, arched bay with hanging cusps, cornice with round corners, balustrade with seated beasts.
// Local frame T0: x to the viewer's right seen from the forecourt (= north), y absolute height, z metres in front of the wall (py 454.7). Everything is symmetrical about the axis px 156.4.
// The great dormer above it is grand() in dormers.js.
import * as K from '../kit/all.js'
import * as A from '../kit/arch.js'
import * as SC from '../kit/sculpt.js'
import { beastOf } from '../kit/beasts.js'
import { lf, turn, vines, bell } from './r_tower.js'
import { skin, off, mirror } from '../kit/skin.js'
import { prism, ring } from './dormers.js'

const { M, M4, V, X, Z } = K, TAU = Math.PI * 2, S0 = 0xff00, WT = 0xffffff, WX = 0x7a756c, WX2 = 0x8f897f
export const PV = { px: 156.4, py: 454.7, floor: 8.42 }
const YF = PV.floor, STONE = [[M.limeXP, WT]], GREY = [[M.limeXP, 0xbdb7ad]], DARK = [[M.limeXP, 0x9c958a]]

// ---------- lines of the arch: superellipses with vertical jambs below the springing. outer line, light band, edge of the soffit (z .48), arris of the jamb (z .11), outer and inner edge of the window's frame (z -.27, -.36)
const sup = (r, sp, k, e) => ({ r, sp, f: t => sp + k * Math.pow(Math.max(0, 1 - Math.pow(Math.min(1, Math.abs(t / r)), e)), 1 / e) })
const CUR = [sup(2.36, 11.55, 1.29, 2.1), sup(2.25, 11.5, 1.2, 2.1), sup(2.13, 11.55, .9, 2.35), sup(1.82, 11.55, 1.07, 2.3), sup(1.45, 11.55, .72, 2.35), sup(1.34, 11.45, .61, 2.35)]
const NA = 44, NJ = 10, NR = NA + 2 * NJ
const row = (C, i) => { if (i <= NJ) return [-C.r, YF + (C.sp - YF) * i / NJ]; if (i >= NJ + NA) return [C.r, C.sp + (YF - C.sp) * (i - NJ - NA) / NJ]; const c = -Math.cos(Math.PI * (i - NJ) / NA), x = C.r * Math.sign(c) * Math.pow(Math.abs(c), .8); return [x, C.f(x)] }
const cross = (i, c) => { const k = Math.min(CUR.length - 2, Math.floor(c)), t = c - k, a = row(CUR[k], i), b = row(CUR[k + 1], i); return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t] }

const shaft = (g, x, z, prof, seg = 20) => { g.push(M4.t(x, 0, z)); g.lathe(prof, seg, { crease: 34 }); g.pop() }

// ---------- pieces used more than once
// hanging bunch of curled leaves, root at y 0, about .4 long
const bunch = H => H.lib.get('pv|bunch', g => { const mk = (g, q) => { g.mat = S0; g.ellipsoid(0, -.16, 0, .075, .165, .075, q < 1 ? 7 : 12, q < 1 ? 5 : 8); for (const [y, r, n, k, a0] of [[.0, .06, 7, .62, 0], [-.075, .078, 8, .7, .5], [-.16, .074, 7, .7, .2], [-.235, .055, 6, .62, .7]]) for (let i = 0; i < n; i++) turn(g, M4.ry((i + a0) * TAU / n), () => lf(g, [[r - .03, y + .025], [r + .025 * k, y + .012], [r + .068 * k, y - .03], [r + .078 * k, y - .08], [r + .045 * k, y - .11], [r + .02, y - .075]], .062 * k, { q: q * .6, n: 1, th: .03, cup: .03, s: -1 })); g.ellipsoid(0, -.325, 0, .042, .038, .042, 7, 4) }
  mk(g, 1); return { foot: null, lod: [H.lib.get('pv|bunch|lo', g2 => { mk(g2, .5); return { foot: null } }), 30] } })
// small lion's head under the balcony, back at z = 0
const mask = H => SC.sculpt(H, 'pvmask', p0 => { const p = [Math.abs(p0[0]), p0[1], p0[2]], e = SC.S.ell, m = SC.smin; let d = e(p, [0, .01, .03], [.105, .115, .09]) + .008 * Math.sin(Math.atan2(p[1], p[0]) * 13); d = m(d, e(p, [0, -.035, .115], [.055, .045, .055]), .03); d = m(d, e(p, [.045, .035, .1], [.03, .02, .03]), .02); d = m(d, e(p, [.085, .09, .05], [.03, .035, .025]), .02); return Math.max(d, -e(p, [0, -.075, .13], [.035, .016, .05])) }, [-.16, -.16, -.05], [.16, .16, .2], .024, { foot: null })
// ---------- the wall behind the bay gives way to the splayed recess
export function cuts (H) {
  const r = H.rooms.get('x_sw'); if (!r) return; const f = r.face, C = sup(1.77, 11.55, 1.01, 2.3), T = Array.from({ length: 25 }, (_, i) => -1.77 * Math.cos(Math.PI * i / 24)), x0 = X(PV.px), z = Z(PV.py), s = t => f.sOf(x0 + t, z), B = T.map(s)
  f.addHole({ s0: B[0], s1: B[B.length - 1], br: B, bot: () => YF, top: q => C.f(q - s(0)) })
}

export default H => { (H.opStyle = H.opStyle || {}).l15_E = { ...(H.opStyle.l15_E || {}), revFrom: .36 } }

export function features (H) {
  if (!H.want('ext') || !H.ops.get('l15_E')) return
  const z = H.zones.get('ext'), g = z.g, T0 = M4.t(X(PV.px), 0, Z(PV.py)), put = (h, m, sl = STONE) => H.put(z, h, M4.mul(T0, m), sl, { solid: false }), place = (x, y, d, yaw, s = 1) => M4.mul(M4.mul(M4.t(x, y, d), M4.ry(yaw)), M4.s(s))
  g.chart = -1; g.mat = M.limeXP; g.tint = WT; g.push(T0)
  { const x = X(214.2) - X(PV.px), q = Z(410.4) - Z(PV.py), sw = (y, pr) => { g.sweepF(pr, A.frames2([[x, 0], [x, q]], false, (a, b) => [a, y, b], (a, b) => [a, 0, b], [0, 1, 0], 1, 30), { caps: true, crease: 30, inv: false, wx: WX }) }; sw(.672 - .096, K.PR.stringG(.16, .12)) }
  bay(g); jambs(g); tracery(H, g, put); shafts(H, g, put); cornice(g); balustrade(H, g, z, T0, put); balcony(H, g, put)
  // beasts: seated on the drums, stretched out from the cornice, crouching on the balcony
  for (const q of [-1, 1]) { put(beastOf(H, q < 0 ? 'hood' : 'neck'), place(q * 2.745, 14.19, .4, q * .25, 1.02), DARK); put(beastOf(H, 'drag'), M4.mul(place(q * 2.62, 12.99, .74, q * .37), M4.rx(-.12)), DARK); put(beastOf(H, 'mane'), place(q * 2.5, 8.235, .72, q * .5, .95), DARK) }
  g.pop(); g.tint = WT; g.chart = -1
  // where one can walk, and what is in the way
  const at = (x, d) => [X(PV.px) + x, Z(PV.py) + d], blk = (P, y0, y1) => z.block.push({ c: P.map(p => at(...p)), y0, y1 })
  z.walk.push({ poly: [[-1.44, -.5], [1.44, -.5], [1.8, .02], [3.05, .02], [2.56, .6], [-2.56, .6], [-3.05, .02], [-1.8, .02]].map(p => at(...p)), y: YF, holes: [], id: 'balcony' })
  blk([[-2.75, .58], [2.75, .58], [2.75, .85], [-2.75, .85]], YF - .1, 9.3); for (const s of [-1, 1]) { const q = (...P) => s > 0 ? P : P.map(p => [-p[0], p[1]]).reverse(); blk(q([2.52, .55], [3.02, -.1], [3.25, .05], [2.72, .85]), YF - .1, 9.3); blk(q([1.98, .1], [2.98, .1], [2.98, .4], [2.4, .68]), YF - .1, 12.8) }
}

// plane of the spandrels, flat corner strips, moulded ring and splayed recess
function bay (g) {
  const O = CUR[0]; for (const s of [-1, 1]) { const L = Array.from({ length: 25 }, (_, i) => { const x = O.r * Math.cos(Math.PI / 2 * i / 24); return [s * x, O.f(x)] }); g.poly([...L, [0, 12.9], [s * O.r, 12.9]], null, (a, b) => [a, b, .6], [0, 0, 1]) }
  const RING = [[0, .6], [0, .7], [.08, .735], [.22, .747], [.36, .735], [.43, .7], [.52, .658], [.67, .64], [.83, .65], [.96, .676], [1.05, .673], [1.3, .643], [1.6, .588], [1.86, .53], [1.97, .505], [2, .48]]
  const IN = [[2, .48], [2.33, .357], [2.67, .233], [3, .11], [3.03, .06], [3.1, .043], [3.4, -.062], [3.7, -.167], [4, -.27]], FRM = [[4, -.27], [4.06, -.25], [4.16, -.238], [4.26, -.25], [4.32, -.278], [4.44, -.3], [4.56, -.286], [4.68, -.284], [4.78, -.305], [4.88, -.335], [5, -.36]]
  for (const [Q, cr] of [[RING, 40], [IN, 25], [FRM, 44]]) skin(g, NR, Q.length - 1, (i, j) => [...cross(i, Q[j][0]), Q[j][1]], { crease: cr })
  // flat strips with a bevelled outer half that run up to the cornice
  const P = [[2.36, .55], [2.36, .65], [2.6, .34], [2.6, -.02]]; for (const Q of [P, mirror(P)]) for (let k = 0; k < 11; k++) prism(g, Q, YF + (12.86 - YF) * k / 11, YF + (12.86 - YF) * (k + 1) / 11)
}
// every member of the jamb stands on a plinth with a moulded edge at 9.5-9.64
function jambs (g) {
  const PL = [[1.45, -.27], [1.795, .045], [1.82, .11], [2.13, .48], [2.25, .67], [2.36, .67], [2.6, .34], [2.6, 0]], PR_ = [[0, -.02], [.028, -.012], [.05, .004], [.055, .024], [.046, .042], [.02, .055], [.022, .07], [.034, .082], [.036, .1], [.024, .114], [0, .125]]
  for (const Q of [PL, mirror(PL)]) { for (const [a, b] of [[YF, 8.95], [8.95, 9.5]]) prism(g, off(Q, .03), a, b); ring(g, Q, 9.5, PR_) }
}
// the plate with seven small arches and eight bunches of leaves, hanging from the soffit along the arch
function tracery (H, g, put) {
  const C = CUR[2], S = [[0, 0, C.f(0)]]; for (let i = 1; i <= 400; i++) { const x = C.r * Math.sin(Math.PI / 2 * i / 400), y = C.f(x), p = S[i - 1]; S.push([p[0] + Math.hypot(x - p[1], y - p[2]), x, y]) } const L = S[400][0], w = L / 4.42
  // point at the distance s along the arch from its crown, h below it
  const at = (s, h) => { const a = Math.abs(s), q = Math.min(L, a); let i = 1; while (i < 400 && S[i][0] < q) i++; const A0 = S[i - 1], B0 = S[i], t = (q - A0[0]) / (B0[0] - A0[0] || 1), l = Math.hypot(B0[1] - A0[1], B0[2] - A0[2]), tx = (B0[1] - A0[1]) / l, ty = (B0[2] - A0[2]) / l, x = A0[1] + (B0[1] - A0[1]) * t + tx * (a - q), y = A0[2] + (B0[2] - A0[2]) * t + ty * (a - q); return [(s < 0 ? -1 : 1) * (x + ty * h), y - tx * h] }
  // lower edge: round openings between broad stems, tops just above the edge of the soffit; at both ends half an arch that dies into the jamb
  const R = .145, sp = .17, foot = .225, st = w / 2, e = 4 * w, edge = [], add = (s, h) => edge.push(at(s, h)), arch = (c, a0, a1) => { for (let i = 0; i <= 12; i++) { const a = a0 + (a1 - a0) * i / 12; add(c + R * Math.cos(a), sp - R * Math.sin(a)) } }
  arch(-e, Math.PI / 2, 0); for (let k = -4; k < 4; k++) { const c = (k + .5) * w; add(c - .1, foot); add(c + .1, foot); arch((k + 1) * w, Math.PI, k === 3 ? Math.PI / 2 : 0) }
  const up = Array.from({ length: 41 }, (_, i) => at((1 - i / 20) * (L + .05), -.24)), tri = []; for (let k = -4; k < 4; k++) { const c = (k + .5) * w; tri.push([at(c, .085), at(c + .028, .03), at(c + .1, -.055), at(c - .1, -.055), at(c - .028, .03)]) }
  g.extrude([...edge, at(L + .05, -.1), ...up, at(-L - .05, -.1)], tri, .19, .35, { bevel: .013, back: true }); for (const t of tri) g.poly(t, null, (a, b) => [a, b, .27], [0, 0, 1])
  // three rolls round each opening, running down into the leaves
  for (let k = -4; k <= 4; k++) for (const [r, d, q] of [[.166, .352, .012], [.204, .356, .024], [.246, .35, .013]]) { const P = [], n = 16, a0 = k === 4 ? Math.PI * 1.08 : k === -4 ? Math.PI / 2 + .25 : Math.PI * 1.08, a1 = k === -4 ? -Math.PI * .08 : k === 4 ? Math.PI / 2 - .25 : -Math.PI * .08; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; P.push([...at(k * w + r * Math.cos(a), sp - r * Math.sin(a)), d]) } g.tube(P, q, 6, { caps: true }) }
  const b = bunch(H); for (let k = -4; k < 4; k++) { const c = (k + .5) * w, p = at(c, foot - .02), q = at(c, foot + .3), a = Math.atan2(q[0] - p[0], p[1] - q[1]); put(b, M4.mul(M4.mul(M4.t(p[0], p[1], .27), M4.rz(a)), M4.s(1.05)), GREY) }
}
// round shafts at both sides: tall base, ring, capital with two rows of leaves
function shafts (H, g, put) {
  const cap = bell(H, .15, .2, .27, 8); for (const s of [-1, 1]) { const x = s * 2.765, d = .22; shaft(g, x, d, [[.225, YF], [.225, 9.2], [.228, 9.42], [.215, 9.45], [.235, 9.47], [.238, 9.5], [.215, 9.525], [.185, 9.54], [.18, 9.56], [.19, 9.575], [.19, 9.6], [.17, 9.62], [.147, 9.64], [.145, 9.68], [.145, 10.2], [.145, 10.7], [.145, 11.07], [.168, 11.08], [.176, 11.105], [.168, 11.13], [.145, 11.14], [.145, 11.6], [.145, 12.1], [.145, 12.46], [.165, 12.475], [.17, 12.5], [.165, 12.525], [.15, 12.54]], 24); put(cap, M4.t(x, 12.52, d), GREY) }
}
// cornice of the bay: the wall's cornice carried forward; its corners are round and grow like a bowl out of the capitals
const CORN = [[.58, 12.7], [.735, 12.705], [.742, 12.72], [.742, 12.8], [.735, 12.815], [.715, 12.83], [.72, 12.86], [.745, 12.93], [.79, 13.0], [.825, 13.04], [.832, 13.06], [.828, 13.085], [.84, 13.1], [.885, 13.115], [.935, 13.14], [.952, 13.165], [.95, 13.19], [.93, 13.225], [.885, 13.29], [.862, 13.37], [.852, 13.47], [.85, 13.55], [.872, 13.57], [.885, 13.59], [.88, 13.61], [.84, 13.63]]
const BOWL = [[.2, 12.79, .22], [.262, 12.795, .22], [.272, 12.82, .225], [.262, 12.85, .235], [.275, 12.88, .26], [.32, 12.95, .32], [.38, 13.02, .375], [.405, 13.06, .4], [.402, 13.085, .405]]
function cornice (g) {
  const xc = 2.745, dc = .425, n = 18, fr = Array.from({ length: n + 1 }, (_, i) => ({ p: [-xc + 2 * xc * i / n, 0, 0], o: [0, 0, 1], u: [0, 1, 0], on: [0, 0, 1] })); g.sweepF(CORN, fr, { caps: true, crease: 34, inv: false, wx: WX, wy: 13.19 })
  const up = CORN.filter(p => p[1] > 13.09).map(p => [p[0] - dc, p[1], dc]), Q = [...BOWL, ...up], m = 16
  for (const s of [-1, 1]) skin(g, m, Q.length - 1, (i, j) => { const a = -.5 + (Math.PI / 2 + .5) * i / m, [r, y, d] = Q[j], c = j < BOWL.length ? 2.765 - .02 * j / BOWL.length : xc; return [s * (c + r * Math.cos(a)), y, d + r * Math.sin(a)] }, { flip: s < 0, crease: 40, tint: j => Q[j + 1][1] > 13.2 ? WX : WT })
  // lead behind the balustrade
  g.mat = M.lead; g.tint = 0xa8a49c; for (let i = 0; i < 12; i++) { const x0 = -3 + i * .5; g.quadS([x0, 13.56, .82], [x0 + .5, 13.56, .82], [x0 + .5, 13.56, -.06], [x0, 13.56, -.06], .5) } g.mat = M.limeXP; g.tint = WT
}
// five bays of three trefoil-headed lights between little buttresses, carved rail, drums at the ends
const foil = (c, w, y0, y1) => { const r = w / 2, a = r * .55, cy = y1 - a, sy = cy - r * .75, P = [[c - r, y0], [c + r, y0], [c + r, sy - .02]], arc = (x, y, q, a0, a1, n) => { for (let i = 0; i <= n; i++) { const t = a0 + (a1 - a0) * i / n; P.push([x + q * Math.cos(t), y + q * Math.sin(t)]) } }; arc(c + r * .5, sy, r * .5, 0, 1.56, 4); arc(c, cy, a, -.43, Math.PI + .43, 9); arc(c - r * .5, sy, r * .5, Math.PI - 1.56, Math.PI, 4); P.push([c - r, sy - .02]); return P }
function balustrade (H, g, z, T0, put) {
  const x0 = -2.4, b = .96, y0 = 13.6, y1 = 14.03, D0 = .7, D1 = .852
  for (let k = 0; k < 5; k++) { const a = x0 + k * b, hs = [], pt = (b - .13) / 3; for (let i = 0; i < 3; i++) hs.push(foil(a + .065 + pt * (i + .5), .19, 13.66, 13.985)); g.extrude([[a, y0], [a + b, y0], [a + b, y1], [a, y1]], hs, D0, D1, { bevel: .018, back: true })
    for (let i = 0; i < 3; i++) { const c = a + .065 + pt * (i + .5), r = .12; g.tube([[c - r, 13.68, D1 + .004], [c - r, 13.84, D1 + .004], ...Array.from({ length: 9 }, (_, j) => { const t = Math.PI - Math.PI * j / 8; return [c + r * Math.cos(t), 13.86 + (r + .03) * Math.sin(t), D1 + .004] }), [c + r, 13.84, D1 + .004], [c + r, 13.68, D1 + .004]], .013, 5) } }
  g.tint = WX2; for (let k = 0; k <= 5; k++) { const x = x0 + k * b; g.bx(x - .055, 13.42, .8, x + .055, 14.03, .975, .012); g.bx(x - .07, 13.4, .8, x + .07, 13.46, .995, .015); for (const [y, q] of [[13.36, .97], [13.32, .935]]) g.bx(x - .05, y, .8, x + .05, y + .06, q, .012) } g.tint = WT
  // rail: hollow below, a band of leaves on the face, weathered top
  const RAIL = [[.68, 14.02], [.87, 14.02], [.885, 14.03], [.9, 14.045], [.905, 14.06], [.905, 14.14], [.93, 14.15], [.965, 14.16], [.972, 14.175], [.96, 14.19], [.7, 14.205], [.66, 14.19], [.66, 14.03]]
  g.sweepF(RAIL, Array.from({ length: 11 }, (_, i) => ({ p: [-2.5 + .5 * i, 0, 0], o: [0, 0, 1], u: [0, 1, 0], on: [0, 0, 1] })), { caps: true, crease: 30, inv: false, wx: WX, wy: 14.14 })
  vines(H, z, [[-2.42, 14.1], [2.42, 14.1]], { F: T0, a: 0, z: .905, len: 4.84, w: .62, sl: DARK })
  for (const s of [-1, 1]) { shaft(g, s * 2.745, .425, [[.412, 13.6], [.412, 13.64], [.4, 13.66], [.4, 13.8], [.4, 14.0], [.41, 14.03], [.435, 14.05], [.48, 14.07], [.5, 14.1], [.5, 14.14]], 40); g.tint = WX; shaft(g, s * 2.745, .425, [[.5, 14.14], [.485, 14.17], [.455, 14.19], [.3, 14.2], [0, 14.2]], 40); g.tint = WT }
}
// balcony on stepped mouldings, canted at both ends; parapet with rings of tracery
const BASE = [[0, 7.5], [.12, 7.51], [.2, 7.53], [.25, 7.565], [.27, 7.6], [.268, 7.645], [.245, 7.67], [.25, 7.69], [.32, 7.705], [.41, 7.735], [.47, 7.77], [.497, 7.8], [.495, 7.835], [.515, 7.845], [.6, 7.853], [.655, 7.87], [.67, 7.89], [.655, 7.915], [.635, 7.935], [.645, 7.98], [.685, 8.03], [.76, 8.075], [.84, 8.1], [.9, 8.12], [.915, 8.145], [.9, 8.17], [.86, 8.19], [.8, 8.235], [.785, 8.28], [.6, 8.28]]
function balcony (H, g, put) {
  const x0 = 2.34, U = [0, 1, 0], nx = .806, nz = .592, dm = .6, fr = (x, o, on) => ({ p: [x + o[0] * dm, 0, o[2] * dm], o, u: U, on }), front = Array.from({ length: 19 }, (_, i) => { const t = -1 + 2 * i / 18; return fr(x0 * t, [.46 * t, 0, 1], [0, 0, 1]) }), side = s => { const F = Array.from({ length: 5 }, (_, i) => { const t = i / 4; return fr(s * x0, [s * (1.195 + (.46 - 1.195) * t), 0, t], [s * nx, 0, nz]) }); return s < 0 ? F : F.reverse() }, prof = BASE.map(p => [p[0] - dm, p[1]]), o = { caps: false, crease: 34, inv: false, wx: WX, wy: 8.19 }
  for (const F of [side(-1), front, side(1)]) g.sweepF(prof, F, o)
  for (const s of [-1, 1]) { put(mask(H), M4.t(s * 1.95, 8.04, .74), GREY); g.bx(s * 1.95 - .09, 7.88, .6, s * 1.95 + .09, 7.95, .72, .015) }
  // floor, step to the French window
  g.mat = M.pave; g.poly([[-3.12, -.01], [-2.6, .63], [2.6, .63], [3.12, -.01], [1.86, -.01], [1.46, -.36], [-1.46, -.36], [-1.86, -.01]].reverse(), null, (a, b) => [a, YF, b], [0, 1, 0]); g.mat = M.limeXP; g.bx(-1.46, YF, -.6, 1.46, 8.75, -.25, .02)
  // parapet: six bays of two rings over two small arches, plain panels at the ends and on the slanting sides
  const D0 = .61, D1 = .775, y0 = 8.24, y1 = 9.13, b = .66, arc = (x, y, r, a0, a1, n) => Array.from({ length: n + 1 }, (_, i) => { const a = a0 + (a1 - a0) * i / n; return [x + r * Math.cos(a), y + r * Math.sin(a)] })
  const RU = .27, yc = 8.88, m = .03, big = [...arc(0, yc, RU, -Math.acos(m / RU), 0, 9), [.236, yc + .0], [.268, yc + .035], ...arc(.149, yc + .02, .119, .12, Math.PI - .12, 10), [.064, yc], [m, yc - .03]], low = [[.045, 8.405], [.253, 8.405], [.253, 8.452], [.228, 8.47], [.256, 8.492], ...arc(.149, 8.485, .107, .07, Math.PI - .07, 9), [.042, 8.492], [.07, 8.47], [.045, 8.452]], slit = [[.045, 8.325], [.253, 8.325], [.253, 8.365], [.045, 8.365]], flip = P => P.map(p => [-p[0], p[1]]).reverse()
  for (let k = 0; k < 6; k++) { const c = (k - 2.5) * b, sh = P => P.map(p => [p[0] + c, p[1]]), hs = [big, low, slit].flatMap(P => [sh(P), sh(flip(P))]); g.extrude([[c - b / 2, y0], [c + b / 2, y0], [c + b / 2, y1], [c - b / 2, y1]], hs, D0, D1, { bevel: .013, back: true })
    const T = P => g.tube(P.map(p => [p[0] + c, p[1], D1 + .003]), .012, 5); T(arc(0, yc, RU + .018, Math.PI, TAU, 16)); for (const s of [-1, 1]) { T(arc(s * .149, yc + .02, .137, 0, Math.PI, 10)); T(arc(s * .149, 8.485, .125, 0, Math.PI, 10)) } }
  for (let k = 0; k <= 6; k++) { const x = (k - 3) * b; g.bx(x - .0375, y0 + .02, D0 - .02, x + .0375, y1, D1 + .032, .01) }
  const plain = (l, u) => { g.extrude([[0, y0], [l, y0], [l, y1], [0, y1]], [[[u, y0 + .1], [l - u, y0 + .1], [l - u, y1 - .07], [u, y1 - .07]]], 0, D1 - D0, { bevel: .012, back: true }); for (const [zz, n] of [[D1 - D0 - .026, 1], [.02, -1]]) for (let i = 0; i < 2; i++) { const a = u + (l - 2 * u) * i / 2, c = u + (l - 2 * u) * (i + 1) / 2, q = [[a, y0 + .09, zz], [c, y0 + .09, zz], [c, y1 - .06, zz], [a, y1 - .06, zz]]; n > 0 ? g.quad(...q) : g.quad(q[1], q[0], q[3], q[2]) } }
  for (const s of [-1, 1]) { const w = 2.7 - 1.98; g.push(M4.t(s > 0 ? 1.98 : -2.7, 0, D0)); plain(w, .07); g.pop(); const p = s > 0 ? [2.7, D1] : [-3.21, 0], q = s > 0 ? [3.21, 0] : [-2.7, D1], l = Math.hypot(q[0] - p[0], q[1] - p[1]), e = [(q[0] - p[0]) / l, 0, (q[1] - p[1]) / l], n = [-e[2], 0, e[0]], t = D1 - D0; g.push(M4.basis(e, U, n, [p[0] - n[0] * t, 0, p[1] - n[2] * t])); plain(l, .08); g.pop() }
  // rail
  const RL = [[-.19, 9.12], [0, 9.12], [.012, 9.125], [.035, 9.14], [.045, 9.165], [.07, 9.18], [.082, 9.2], [.082, 9.24], [.06, 9.275], [-.17, 9.295], [-.2, 9.28], [-.2, 9.13]], path = [[-3.21, 0], [-2.7, D1], ...Array.from({ length: 11 }, (_, i) => [-2.25 + .45 * i, D1]), [2.7, D1], [3.21, 0]]
  g.sweepF(RL, A.frames2(path, false, (a, c) => [a, 0, c], (a, c) => [a, 0, c], U, 1, 30), { caps: true, crease: 30, inv: false, wx: WX, wy: 9.23 })
}

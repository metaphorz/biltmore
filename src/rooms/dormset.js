// dormset.js : where the dormers stand and which kind each one is. The meshes are in dormers.js. r_ext.js calls plan() before the openings are resolved and place() before walls and roofs are drawn.
// Window positions and heights: plan/L2.js, L3.js, L4.js. Everything measured in the laser scan, kinds after the photographs.
import { M4 } from '../kit/geo.js'
import { M } from '../kit/mats.js'
import * as A from '../kit/arch.js'
import { X, Z, PX, PZ } from '../kit/arch.js'
import * as E from '../kit/ext.js'
import * as DO from './dormers.js'
import { hang } from './r_tower.js'

const DIR = { N: [1, 0], S: [-1, 0], E: [0, 1], W: [0, -1] }, SLANT = { crE: [.677, .736] }
const facing = id => SLANT[id] || DIR[/^agw/.test(id) ? 'W' : (/_([NSEW])/.exec(id) || [])[1] || id.replace(/[^NSEW]/g, '').slice(-1)]
// stone: mesh and its options, yr = ridge of the slated saddle roof (metres above the main floor), sl = its pitch, xe = half its width
const fr = (xp, k, yr, o = {}) => ({ kind: 'front', o: { xp, k, ...o }, yr, sl: 1.4, xe: xp + .18 }), STONE = {}
for (const [k, ids] of [[fr(1.38, 1, 17.64), 'h3_E1 h3_E2 l3_N1 l3_N2 l3_N3 l3_N4 c3_E1 c3_E2 c2_N c1_E c1_Sa'], [fr(1.46, 1.05, 17.88), 'md_W mo_W vd_W wt_W'], [fr(1.46, 1.05, 17.88, { low: 1.4 }), 'nk_S'], [fr(1.55, 1.05, 19.17), 'ra_W ea_W'], [fr(1.5, 1.04, 19.74, { pan: 2 }), 'wa_S ga_S ba_S'],
  [fr(1.35, 1, 22.7, { cap: 'flat', scr: 2.58, low: 1.9 }), 't4W1 t4S1 nr2_N nrW1'], [fr(1.33, 1, 14.79), 'pa_E pa_S pb_N'], [{ kind: 'slim', o: { xp: .78 }, yr: 18.35, sl: 1.6, xe: .94 }, 'hp_S hp_W sb2_N'], [{ kind: 'gabled', o: { b: .88 }, yr: 9.07, sl: 1.1, xe: .98 }, 'sd1_E sd2_E']]) for (const id of ids.split(' ')) STONE[id] = k
Object.assign(STONE, {
  sw_N: { ...fr(1.36, 1, 19.5, { blind: 1 }), at: [214.2, 367.7], w: 1.85 }, // half of this window lies behind a wall
  sp_W: { kind: 'slim', o: { xp: 1.13, e: 4.95, t: 5.75, c: 1 }, yr: 18.5, sl: 1.5, xe: 1.3 },
  ba_E: { kind: 'grand', o: { xp: DO.GR.xp }, yr: 14.26 + DO.GR.ridge, sl: DO.GR.slope, xe: DO.GR.xe },
  ms1_W: { kind: 'gabled', o: { b: 1.3, ks: 1.06, kn: 3.05, ap: 4.55, c: .85 }, yr: 13.95, sl: 1.1, xe: 1.42, base: 9.35, h: 2.55 }, // the lower part of the window lies below the floor of the room
  trE: { kind: 'tower' } // the entrance tower's dormer: r_tower.js
})
// windows that share one dormer across a partition
const PAIR = { c1_E: 'c2_E', c1_Sa: 'c1_Sb', pa_E: 'pb_E', t4W1: 't4W2', t4S1: 't4S2' }, SECOND = new Set(Object.values(PAIR))
const TENT = new Set('sb1_N sb3_N bb1_N bb2_N'.split(' ')), LOW = new Set('b3W1 b3W2 b3W3 b3W4 s1_E s2_E s3_E bp_S1 bp_S2 cy_N1 cy_N2 mb_W ms2_W ms2_E mh_E'.split(' '))
// copper dormers without a room behind them: px, py (anywhere near the front), direction, foot of the window, width, height, kind
const BLIND = [[771, 229.8, 'S', 20.0, .6, 1.12, 'dome'], [771, 333.9, 'S', 20.0, .6, 1.12, 'dome'], [838, 230.1, 'N', 20.0, .6, 1.12, 'dome'], [838, 334.3, 'N', 20.0, .6, 1.12, 'dome'], [476.6, 184.6, [-.722, .692], 18.35, .62, .95, 'tent']]

const march = (c, n, y) => { let t = null; for (let k = -1.4; k < 2.6; k += .02) { const h = E.roofAt(c[0] + n[0] * k, c[1] + n[1] * k); if (h > -50 && h <= y) { t = k; break } if (h < -50 && t === null && k > .6) break } return t }
const pitch = (F, n) => { const up = E.roofAt(F[0] - n[0] * 1.3, F[1] - n[1] * 1.3), lo = E.roofAt(F[0] - n[0] * .45, F[1] - n[1] * .45); return up > 0 && lo > 0 ? Math.max(.7, Math.min(4, (up - lo) / .85)) : 1.7 }

export function plan (H) {
  H.dorm = []; H.opStyle = H.opStyle || {}
  for (const op of [...H.ops.values()]) {
    if (!op.dormer || SECOND.has(op.id)) continue; const n = facing(op.id), d = [n[1], -n[0]], T = STONE[op.id]; let c = op.c.slice(), w = op.w, two = null
    if (PAIR[op.id]) { two = H.ops.get(PAIR[op.id]); w = Math.hypot(two.c[0] - c[0], two.c[1] - c[1]) + op.w; c = [(c[0] + two.c[0]) / 2, (c[1] + two.c[1]) / 2] }
    if (T) {
      if (T.at) { const q = [X(T.at[0]), Z(T.at[1])], s = (q[0] - c[0]) * d[0] + (q[1] - c[1]) * d[1]; c = [c[0] + d[0] * s, c[1] + d[1] * s]; w = T.w }
      let l = 9; if (T.kind !== 'tower') for (const f of H.faces) if (f.owner.shell && !f.owner.id.startsWith('x_d_')) { const h = f.ray(c, n, 1.4, .9, null); if (h && h.l > .1) l = Math.min(l, h.l) }
      if (l > 5) { l = T.kind === 'tower' ? .39 : .34; if (T.kind !== 'tower') H.warn(`dormer ${op.id}: no wall in front of it`) }
      const F = [c[0] + n[0] * l, c[1] + n[1] * l], base = T.base ?? op.y0, h = T.h ?? op.y1 - op.y0, half = T.kind === 'tower' ? w / 2 + .31 : T.kind === 'gabled' ? T.o.b : T.o.xp, p = s => [PX(F[0] + d[0] * s), PZ(F[1] + d[1] * s)]
      // foot of the dormer's own wall: below the cornice, above the head of a window underneath
      let y0 = T.kind === 'tower' ? op.y0 - .85 : T.kind === 'slim' ? base - .05 : T.kind === 'gabled' ? base - .03 : T.kind === 'grand' ? 13.2 : base - (T.o.low ? T.o.low - .25 : 1.6)
      if (T.kind === 'front') for (const o of H.ops.values()) { if (o.dormer || o.y1 > base - .3 || o.y1 < y0 - .4) continue; const q = [o.c[0] - F[0], o.c[1] - F[1]], a = Math.abs(q[0] * n[0] + q[1] * n[1]), s = Math.abs(q[0] * d[0] + q[1] * d[1]); if (a < 1.2 && s < half + o.w / 2) y0 = Math.max(y0, o.y1 + .3) }
      const y1 = T.kind === 'front' ? base + h + .47 * T.o.k : T.kind === 'slim' ? base + h + .22 : T.kind === 'gabled' ? base + h + .3 : T.kind === 'grand' ? base + 2.67 : op.y1 + .03
      H.shell('x_d_' + op.id, [p(-half), p(half)], { y0, y1 }); H.dorm.push({ op, two, n, F, W: half * 2, y0, y1, stone: true, T, w, h, base, yr: T.yr, sl: T.sl, xe: T.xe }); continue
    }
    const t = march(c, n, op.y0 - .16) ?? .1, F = [c[0] + n[0] * t, c[1] + n[1] * t], W = w + .02, p = s => [PX(F[0] + d[0] * s), PZ(F[1] + d[1] * s)]; op.c = [F[0] - n[0] * .14, F[1] - n[1] * .14]; op.x = PX(op.c[0]); op.y = PZ(op.c[1]); op.reach = 3.4
    H.shell('x_d_' + op.id, [p(-W / 2), p(W / 2)], { y0: op.y0 - .04, y1: op.y1 + .04 }); H.dorm.push({ op, n, F, W, y0: op.y0 - .04 }); H.opStyle[op.id] = { ...(H.opStyle[op.id] || {}), outMat: 'lead', win: { stone: 'lead', mull: .06, set: .05 } }
  }
}

// draws the dormers and cuts the walls behind them. returns the holes for the slates
export function place (H, ez, rz) {
  const holes = []; let nf = 0; const put = (h, m, sl) => H.put(ez, h, m, sl, { solid: false }), frame = (F, y, n) => M4.basis([n[1], 0, -n[0]], [0, 1, 0], [n[0], 0, n[1]], [F[0], y, F[1]])
  for (const D of H.dorm) {
    const { op, two, n, F, W, T } = D, r = H.rooms.get('x_d_' + op.id), f = r.face, d = [n[1], -n[0]], roof = (x, z) => E.roofAt(F[0] + d[0] * x + n[0] * z, F[1] + d[1] * x + n[1] * z), cut = (x, w, y0, y1) => holes.push({ x: F[0] + d[0] * x, z: F[1] + d[1] * x, n, w, y0, y1 })
    for (const o of two ? [op, two] : [op]) cut((o.c[0] - F[0]) * d[0] + (o.c[1] - F[1]) * d[1], o.w + .16, o.y0 - .12, o.y1 + .1)
    if (!D.stone) { const h = +(op.y1 - op.y0).toFixed(2), s = pitch(F, n); put(TENT.has(op.id) ? DO.tent(H, op.w, h, s) : DO.dome(H, op.w, h, s, { low: LOW.has(op.id) }), frame(F, op.y0, n), DO.COPPER); A.buildWall(r.g, f, [{ y0: op.y0 - .04, y1: op.y1 + .04, mat: M.lead }], {}); continue }
    const tower = T.kind === 'tower', wide = tower ? W / 2 + .12 : T.kind === 'gabled' ? W / 2 : T.kind === 'grand' ? W / 2 + .37 : T.kind === 'slim' ? W / 2 + .14 : W / 2 + .18
    // the wall behind the dormer stops at its foot: cornice and blocking course end at the piers
    for (const q of H.rooms.values()) if (q.shell && !q.id.startsWith('x_d_')) for (const e of q.face.E) { if (e.open || e.n[0] * n[0] + e.n[1] * n[1] < .95) continue; const l = (F[0] - e.a[0]) * e.n[0] + (F[1] - e.a[1]) * e.n[1]; if (Math.abs(l) > .3) continue; const s = (F[0] - e.a[0]) * e.d[0] + (F[1] - e.a[1]) * e.d[1]; if (s < -W / 2 || s > e.l + W / 2 || e.y1 < D.y0) continue; const a = Math.max(0, s - wide), b = Math.min(e.l, s + wide), S = q.face.S[e.i]; q.face.addHole({ s0: S + a, s1: S + b, br: [S + a, S + b], bot: () => D.y0 + (tower ? .02 : 0), top: () => 99 }) }
    if (tower) { A.buildWall(r.g, f, [{ y0: D.y0, y1: D.y1, mat: M.limeXP }], {}); continue }
    const Q = frame(F, D.base, n), w = +D.w.toFixed(3), h = +D.h.toFixed(3), o = { ...T.o }, dark = (a, b) => f.addHole({ s0: W / 2 + a, s1: W / 2 + b, br: [W / 2 + a, W / 2 + b], bot: () => D.base, top: () => D.base + h })
    if (two) { o.pair = +(w - 2 * op.w).toFixed(3); o.tr = op.rows && op.rows[0]; dark(-o.pair / 2, o.pair / 2) } if (o.blind) { o.tr = op.rows && op.rows[0]; o.blind > 0 ? dark(.06, w / 2) : dark(-w / 2, -.06) }
    A.buildWall(r.g, f, [{ y0: D.y0, y1: D.y1, mat: T.kind === 'gabled' ? M.limeX : M.limeXP }], {})
    put(T.kind === 'front' ? DO.front(H, w, h, o) : T.kind === 'slim' ? DO.slim(H, w, h, o) : T.kind === 'gabled' ? DO.gabled(H, w, h, o) : DO.grand(H), Q, DO.STONES)
    if (T.kind === 'front' || T.kind === 'slim') for (const s of [-1, 1]) put(DO.crouch(H, nf++ % 3), M4.mul(Q, M4.t(s * o.xp, T.kind === 'slim' ? 0 : -(o.low ?? 2.2), 0)), DO.STONES)
    if (o.pan === 2) for (let i = -2; i < 3; i++) hang(H, ez, M4.mul(Q, M4.t(i * .37, -.92, 0)), .185, 0, { h: .37, sl: [[M.limeXP, 0xffffff]] }) // hanging arches in the panel under the sill (ext 139, 263)
    DO.back(rz.g, w, h, (x, y, z) => [F[0] + d[0] * x + n[0] * z, D.base + y, F[1] + d[1] * x + n[1] * z], (x, y, z) => [d[0] * x + n[0] * z, y, d[1] * x + n[1] * z], (x, z) => roof(x, z) - D.base, { xe: T.xe, yr: T.yr - D.base, sl: T.sl })
    // slates and slate edge stop at the piers
    const ye = roof(0, -.02), yb = roof(0, -.3); if (ye > -50 && yb > -50) cut(0, 2 * wide - .04, ye - 1.2, yb + .05)
  }
  for (const [px, py, dir, y0, w, h, kind] of BLIND) { const n = typeof dir === 'string' ? DIR[dir] : dir, c = [X(px), Z(py)], t = march(c, n, y0 - .16); if (t === null) { H.warn(`blind dormer at ${px},${py}: no roof`); continue } const F = [c[0] + n[0] * t, c[1] + n[1] * t]; put((kind === 'tent' ? DO.tent : DO.dome)(H, w, h, pitch(F, n), { dark: 1 }), frame(F, y0, n), DO.COPPER) }
  // the paired copper window between the two gabled dormers of the bachelors' wing: only the slope lies behind it
  { const n = [0, 1], F = [X(891.9), Z(484) - .15], y = 5.68; let k = .2; while (k < 6 && E.roofAt(F[0], F[1] - k) < y + 2.62) k += .05; put(DO.pairC(H, +k.toFixed(1)), frame(F, y, n), DO.COPPERD); holes.push({ x: F[0], z: F[1], n, w: 2.36, y0: y - 1, y1: E.roofAt(F[0], F[1] - .2) + .05 }) }
  return holes
}

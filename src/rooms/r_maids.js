// r_maids.js : the five servants' bedrooms in the basement of the Music Room tower. tb5 after the photographs int 348, 349, tb2 after int 350 (cameras solved, all sizes and places measured there), the other three furnished in the same manner.
// Every window is a slit in a wall 1.2 m thick: outside it stays as the west front shows it (ext 012); inside stands a deep niche from the floor to 3.2 m with an oak window. The floor inside lies about 60 cm lower than in the model, so the shaft between the two windows slopes down outwards
import * as K from '../kit/all.js'
import * as A from '../kit/arch.js'
import { windowUnit } from '../kit/fit.js'
import { pipes } from './r_b2.js'
const { V, M, M4, SL, X, Z, MD, SD, stage, onWall } = K, WT = 0xffffff, PI = Math.PI
const { T, S, A: NA, B: NB, C: NC, D1, D2 } = MD.NICHE, EDGE = .05, WALL = ['plasterT', 0xefe2c4], NF = {}
const quadTo = (g, a, b, c, d, ref, dens = 2) => { const n = V.cross(V.sub(b, a), V.sub(d, a)), m = V.mul(V.add(V.add(a, b), V.add(c, d)), .25); V.dot(n, V.sub(ref, m)) < 0 ? K.lq(g, a, d, c, b, dens) : K.lq(g, a, b, c, d, dens) }
const SLITS = ['tb1W', 'tb2S', 'tb2SW', 'tb3N', 'tb4S', 'tb5S']
// profiles [out, up] measured in 348 and 350: chair rail .91 to 1.05, skirting .25
const RAIL = [[0, 0], [.012, 0], [.018, .004], [.020, .010], [.017, .017], [.013, .020], [.013, .026], [.017, .030], [.018, .084], [.022, .092], [.030, .099], [.034, .102], [.034, .110], [.041, .116], [.043, .124], [.041, .132], [.034, .138], [0, .140]]
export const SKIRT = [[0, 0], [.024, 0], [.024, .168], [.029, .173], [.031, .180], [.029, .187], [.022, .191], [.020, .204], [.014, .220], [.012, .230], [.014, .236], [.012, .243], [.006, .248], [0, .250]]
const R0 = .91
export default (H, R) => {
  R(['tb1', 'tb2', 'tb3', 'tb4', 'tb5'], { like: 'servant', wall: WALL, rail: { y: R0, prof: RAIL, mat: 'oakK' }, base: { h: .25, d: .024, prof: SKIRT, mat: 'oakK' }, case: { w: .12, mat: 'oakK', win: false }, door: { style: 'p4', mat: 'oakK' }, floor: ['mapleR', 0xd8c8bc] })
  R('tb1', { more: one }); R('tb2', { more: second }); R('tb3', { more: three }); R('tb4', { more: four }); R('tb5', { more: large })
}
// the wall opens for the whole niche; behind the first 5 cm of rail and skirting beside it the wall is left out, because the mouldings of the niche begin there and turn the corner in one piece
export function cuts (H) {
  const O = H.opStyle ||= {}
  for (const id of SLITS) { const op = H.ops.get(id); if (!op || !op.side[0] || !op.side[1]) continue
    const I = op.side[op.side[0].f.owner.shell ? 1 : 0], f = I.f, y = f.owner.y, h = I.hit(0), c = h.s, k = f.holes.findIndex(q => q.op === op), n = h.e.n
    f.holes.splice(k, 1); f.addHole({ s0: c - NA, s1: c + NA, br: [], bot: () => y, top: () => y + T, flush: 1 }); for (const s of [-1, 1]) for (const [a, b] of [[0, .25], [R0, R0 + .14]]) f.addHole({ s0: Math.min(c + s * NA, c + s * (NA + EDGE)), s1: Math.max(c + s * NA, c + s * (NA + EDGE)), br: [], bot: () => y + a + .002, top: () => y + b - .002, flush: 1 })
    NF[id] = M4.basis([n[1], 0, -n[0]], [0, 1, 0], [n[0], 0, n[1]], [h.x, y, h.z]); O[id] = { ...O[id], custom: niche } }
}
function niche (H, op) {
  const inn = op.side[0].f.owner.shell ? 1 : 0, out = 1 - inn, r = op.side[inn].f.owner, g = r.g, y = r.y, F = NF[op.id], w = ([x, z]) => { const p = M4.p(F, x, 0, z); return [p[0], p[2]] }, wm = M[WALL[0]], wt = WALL[1]
  // outside: slit, frame and pane as on the other windows of this front
  const go = op.side[out].f.owner.g, len = i => V.len(V.sub(op.P(0, i, 0), op.P(1, i, 0))), DP = .345
  windowUnit(H, op, { cols: 1, set: .2, stone: M.limeXP, wood: M.sash, wt: op.wto ?? WT, gIn: null, glass: M.glassW, zone: op.side[out].f.owner.z }); A.reveal(go, op, M.limeXP, out === 0 ? { from: 0, to: i => DP / len(i) } : { from: i => 1 - DP / len(i), to: 1 })
  // shaft down to it, whitened stone
  { const n = op.T.length - 1, fr = i => out === 0 ? DP / len(i) : 1 - DP / len(i), lo = op.y0, P = [], Q = [], sg = Math.sign(V.dot(V.sub(op.at(n, 0, fr(n)), op.at(0, 0, fr(0))), [F[0], 0, F[2]])) || 1, b = .264, sp = 2.836, z = -D2 - .066, at = (x, h) => M4.p(F, x, h, z)
    for (const t of [0, .5]) { P.push(op.at(0, lo + (op.topT(op.T[0]) - lo) * t, fr(0))); Q.push(at(-sg * b, S + (sp - S) * t)) } for (let i = 0; i <= n; i++) { const a = Math.acos(Math.max(-1, Math.min(1, -op.T[i] / (op.w / 2)))); P.push(op.at(i, op.topT(op.T[i]), fr(i))); Q.push(at(-sg * b * Math.cos(a), sp + b * Math.sin(a))) } for (const t of [.5, 0]) { P.push(op.at(n, lo + (op.topT(op.T[n]) - lo) * t, fr(n))); Q.push(at(sg * b, S + (sp - S) * t)) }
    const m = P.length - 1, L = (p, u) => { const q = Math.min(m, Math.max(0, u * m)), i = Math.min(m - 1, Math.floor(q)); return V.lerp(p[i], p[i + 1], q - i) }, mid = V.lerp(V.lerp(P[0], P[m], .5), V.lerp(Q[0], Q[m], .5), .5), c = [mid[0], mid[1] + .9, mid[2]], f = (u, v) => V.lerp(L(P, u), L(Q, u), v)
    const a0 = f(.2, .5), nn = V.cross(V.sub(f(.21, .5), a0), V.sub(f(.2, .6), a0)), inv = V.dot(nn, V.sub(c, a0)) < 0; g.mat = M.plasterT; g.tint = 0xe9e4d8; g.chart = -1; g.grid(m, 3, f, { inv, uvf: (u, v, p) => [u * 4, v * .6] }); quadTo(g, P[0], P[m], Q[m], Q[0], c) }
  // cheeks and back of the recess under the sill, cheeks above it, top, floor
  const wall = (L, y0, y1) => A.buildWall(g, new A.Face({ id: r.id }, L.map(w), { closed: false, y0, y1 }), [{ y0, y1, mat: wm, tint: wt }], { dens: 3 })
  wall([[-NA, 0], [-NB, -D1], [NB, -D1], [NA, 0]], y, y + S); wall([[-NA, 0], [-NC, -D2]], y + S, y + T); wall([[NC, -D2], [NA, 0]], y + S, y + T)
  g.mat = wm; g.tint = wt; g.chart = g.newChart(2 * NA, D2, 4); g.poly([[-NA, 0], [NA, 0], [NC, -D2], [-NC, -D2]], null, (a, b) => M4.p(F, a, T, b), [0, -1, 0], { u0: -NA, v0: -D2 }); g.chart = -1; g.tint = WT
  { const P = [[-NA, 0], [NA, 0], [NB, -D1], [-NB, -D1]].map(w); A.plate(g, P, y, true, M.mapleR, { dens: 3, tint: 0xd8c8bc }) }
  // rail and skirting go round in one piece
  { const f = new A.Face({ id: r.id }, [[-NA - EDGE, 0], [-NA, 0], [-NB, -D1], [NB, -D1], [NA, 0], [NA + EDGE, 0]].map(w), { closed: false, y0: y, y1: y + 2 }); A.moulding(g, f, y, SKIRT, M.oakK, {}); A.moulding(g, f, y + R0, RAIL, M.oakK, {}) }
  H.put(r.z, MD.slitSash(H, BL[op.id] || 2.03), F, [[M.oakK, 0xf0d8c8], [M.iron, WT], [M.blind, WT]], { solid: false }); H.put(r.z, MD.slitBlind(H, BL[op.id] || 2.03), M4.mul(F, M4.t(0, 2.836, 0)), [[M.blind, WT]], { solid: false, b: 1 })
  const back = [[-NA, -.02], [NA, -.02], [NA, -.4], [-NA, -.4]].map(w); r.z.block.push({ c: back, y0: y, y1: y + T })
}
const BL = { tb1W: 2.30, tb2S: 2.06, tb2SW: 1.80, tb3N: 2.16, tb4S: 2.45 }
const IRON = [M.white, 0xefe6d4], POT = [[M.porc, 0xf6f3ea], [M.cane, 0xd8a868]], WD = (w, t = WT) => [[M[w], t], [M.black, WT]]
// something on the niche's own axis: x to the right, h over the floor, z out of the wall
const at = (H, r, id, lib, x, h, z, slots, deg = 0, o = {}) => { let F = M4.mul(NF[id], M4.mul(M4.t(x, h, z), M4.ry(deg * PI / 180))); if (o.s) F = M4.mul(F, M4.s(o.s, o.s, o.s)); H.put(r.z, lib, F, slots, { solid: false, ...o }); return F }
const stand = (H, q, F, k) => { // what belongs on a washstand; k = 1: basin hung in the top, small jug, marked china
  if (k) { q.on(F, MD.bowl(H), 0, .6845, .285, POT); q.on(F, MD.jug(H, 1), .012, .701, .275, POT, 180); q.on(F, MD.pot(H, 1), -.165, .198, .27, POT); q.on(F, MD.slop(H, 1), .125, .198, .27, POT); return }
  q.on(F, MD.bowl(H), 0, .6975, .285, POT, 40); q.on(F, MD.ring(H), 0, .765, .285, [IRON]); q.on(F, MD.jug(H, 0), 0, .714, .285, POT, 180); q.on(F, MD.soap(H), -.02, .908, .07, POT); q.on(F, MD.slop(H, 0), .115, .198, .24, [POT[0], [M.oakDk, WT]], 155); q.on(F, MD.pot(H, 0), -.10, .198, .30, POT, 60) }
const chest = (H, q, px, py, deg, wood = 'oakRd', o = {}) => { const F = q.put(MD.drawers(H), px, py, deg, WD(wood)); q.on(F, MD.swing(H, .22), 0, .88, -.075, [[M[wood], 0xe0c8b8], [M.mirror, WT], [M.brass, 0x9a8458]], 0, { s: 1.09 }); if (!o.bare) q.on(F, MD.runner(H), 0, .881, .262, [[M.linen, WT]]); return F }
const OAKFR = [[M.oakRd, 0xffe4c8]]
const lamp = (H, q, px, py) => q.hang(K.pendant(H, { kind: 'cone', drop: 1.6, r: .16, i: 7 }), px, py, K.BRASS(WT, 'paint', 0x3c5a48))

// large room at the corner of the tower (348, 349)
function large (H, r) {
  const q = stage(H, r)
  q.put(MD.brassBed(H), 493.1, 161.15, 0, [IRON, [M.brass, 0x6c5a3a], [M.wchk, WT], [M.wchk, WT], [M.linen, 0xe6dccb]])
  const W = at(H, r, 'tb5S', MD.enamel(H, 1), -.03, 0, .0, [IRON, [M.iron, WT]], 0, { solid: true }); stand(H, q, W, 1); at(H, r, 'tb5S', MD.cross(H), 0, S, -.35, [[M.oakDk, WT]], 0, { s: 1.9 })
  q.wall(K.chair(H, { w: .52, d: .45, sh: .40, bh: .90, back: 'ladder', seat: 'rush', leg: 'turn', arms: 1 }), 489.7, 193.5, SL('oakDk', 'cane', 'brass', 0xf0dcc8, 0x9a7a5c), 0, .06); q.put(MD.waste(H), 485.7, 187.5, 0, [[M.wicker, 0xf4e2c0]])
  q.pic(483.1, 187.2, 1.64, 'am13', { h: .228, w: .385, fr: 'oak', f: .045, slots: OAKFR }); chest(H, q, 507, 206.2, 180, 'oakRd')
  // upright pipe in the corner, over it the bundle with its small valves
  SD.pipe(r, X(479.15), Z(182.35), .027, M.paint, 0xe9dfc8, { rings: [3.2, 3.5, 3.66] }); const PT = 0xeae2cf; for (const [py, h, a] of [[180.6, 4.12, .040], [181.5, 4.02, .044], [182.6, 4.14, .036], [183.5, 4.00, .046], [184.5, 4.10, .038], [185.5, 4.03, .040]]) pipes(r, [[476.6 + (py - 179.2) * .99, py], [516.4, py]], [[h, a]], PT)
  const g = r.g, sv = [g.mat, g.tint, g.chart]; g.chart = -1; for (const [px, py, h] of [[484.2, 183.5, 4.00], [485.2, 184.5, 4.10], [486.4, 185.5, 4.03]]) { const x = X(px), z = Z(py), y = r.y + h; g.mat = M.paint; g.tint = PT; g.tube([[x, y, z], [x, y - .20, z]], .013, 12, {}); g.tint = 0x5a4a38; g.mat = M.brass; g.push(M4.t(x, 0, z)); g.lathe([[0, y - .165], [.018, y - .16], [.026, y - .13], [.018, y - .10], [0, y - .095]], 16, {}); g.tint = 0x6a4038; g.mat = M.paint; g.push(M4.mul(M4.t(0, y - .13, .055), M4.rx(PI / 2))); g.tube(Array.from({ length: 18 }, (_, i) => [.030 * Math.cos(i / 9 * PI), 0, .030 * Math.sin(i / 9 * PI)]), .005, 6, { closed: true }); for (const a of [0, PI / 2]) g.tube([[-.03 * Math.cos(a), 0, -.03 * Math.sin(a)], [.03 * Math.cos(a), 0, .03 * Math.sin(a)]], .0035, 6, {}); g.pop(); g.tube([[0, y - .13, .0], [0, y - .13, .056]], .005, 8, {}); g.pop() } [g.mat, g.tint, g.chart] = sv
  lamp(H, q, 503, 188)
}
// second room (350)
function second (H, r) {
  const q = stage(H, r), F = q.put(MD.enamel(H, 1), 493.65, 124.1, 180, [IRON, [M.iron, WT]]); stand(H, q, F, 0)
  const C = chest(H, q, 480.6, 124.1, 180, 'oakRd'); q.on(C, MD.workBowl(H), .13, .884, .27, [[M.wicker, 0x8a5a3c], [M.linen, WT]]); q.on(C, MD.brush(H), -.16, .884, .23, [[M.walnut, WT], [M.linen, 0xc8b494]], 12); q.on(C, MD.beaker(H), .40, .884, .24, POT); for (const [x, z, a, c] of [[-.20, .345, 6, 0xcfd0c8], [-.235, .40, -4, 0xe6e2d4]]) q.on(C, H.lib.get('md|leaflet', g => { g.mat = 0xff00; g.bx(-.055, 0, -.036, .055, .003, .036, .0008); return { foot: null } }), x, .885, z, [[M.linen, c]], a)
  q.put(MD.tubeBed(H), 474.35, 109.2, 90, [IRON, [M.iron, WT], [M.overs, WT], [M.wchk, WT], [M.linen, 0xd8cfc0]]); q.rug(483.0, 115.9, .70, 1.0, 'rug_ragb', 90)
  H.put(r.z, MD.card(H), onWall(r, 475.2, 120.1, 1.567, .004), [[M.linen, WT]], { solid: false }); at(H, r, 'tb2S', MD.sprig(H), .03, S, -.34, [[M.terra, WT], [M.leafD, 0x9fc0a8]], 20, { s: 1.45 }); at(H, r, 'tb2S', H.lib.get('md|orange', g => { g.mat = 0xff00; g.ellipsoid(0, .026, 0, .027, .026, .027, 20, 12); return { foot: null } }), .125, S, -.31, [[M.peel, 0xc87a34]])
  q.put(K.table(H, { w: .5, d: .42, h: .74, leg: 'turn' }), 477.6, 98.0, 90, SL('oakDk', 'black', 'brass')); q.put(MD.waste(H), 497.6, 122.75, 0, [[M.wicker, 0x7a563c]], 0, { s: .82 }); at(H, r, 'tb2SW', K.chair(H, { back: 'ladder', seat: 'rush', w: .46, d: .44, bh: 1.0 }), .05, 0, .36, SL('oakDk', 'cane'), 0, { solid: true })
  q.wall(K.cab(H, { w: 1.05, d: .5, parts: [{ h: 1.95, k: 'doors', n: 2, raise: 1 }], corn: .05, feet: 'bun' }), 501.4, 99.5, SL('oakRd', 'linen', 'brass')); lamp(H, q, 499, 113)
}
// the other three
const bed = (H, q, px, py, deg, cover = 'overs') => q.put(MD.tubeBed(H), px, py, deg, [IRON, [M.iron, WT], [M[cover], WT], [M.wchk, WT], [M.linen, 0xe0d8c8]])
const wash = (H, r, q, id, x = 0) => { const F = at(H, r, id, MD.enamel(H, 1), x, 0, .0, [IRON, [M.iron, WT]], 0, { solid: true }); stand(H, q, F, 1); return F }
function one (H, r) { const q = stage(H, r); wash(H, r, q, 'tb1W', .1); bed(H, q, 509.0, 72.6, 0, 'wchk'); chest(H, q, 530.9, 86.5, 270, 'oakK'); q.wall(K.chair(H, { back: 'ladder', seat: 'rush', w: .46, d: .44, bh: 1.0 }), 504, 98, SL('oakDk', 'cane'), 0, .05); q.rug(517.5, 84, .84, 1.3, 'rug_rag', 0); q.pic(504, 96, 1.62, 'bot2', { h: .27, fr: 'oak', f: .045, slots: OAKFR }); lamp(H, q, 518, 92) }
function three (H, r) { const q = stage(H, r); wash(H, r, q, 'tb3N'); bed(H, q, 554.5, 123.7, 180); chest(H, q, 534.1, 101, 90, 'oakRd'); q.wall(K.chair(H, { back: 'ladder', seat: 'rush', w: .46, d: .44, bh: 1.0 }), 559.7, 100, SL('oakDk', 'cane'), 0, .05); q.rug(546, 108, .84, 1.3, 'rug_ragb', 0); q.pic(559.7, 104, 1.62, 'view1', { h: .25, fr: 'oak', f: .045, slots: OAKFR }); q.pic(545, 124.3, 1.62, 'bot8', { h: .27, fr: 'oak', f: .045, slots: OAKFR }); lamp(H, q, 546, 104) }
function four (H, r) { const q = stage(H, r); wash(H, r, q, 'tb4S'); bed(H, q, 476.2, 152.3, 90, 'wchk'); chest(H, q, 489, 126.9, 0, 'oakK'); q.wall(K.chair(H, { back: 'spind', seat: 'wood', arms: 1, w: .56, d: .5, bh: 1.02 }), 503, 157.6, SL('oakDk', 'cane'), 0, .05); q.wall(K.cab(H, { w: 1.05, d: .5, parts: [{ h: 1.95, k: 'doors', n: 2, raise: 1 }], corn: .05, feet: 'bun' }), 502.5, 126.6, SL('oakK', 'linen', 'brass')); q.rug(494, 141.5, .84, 1.4, 'rug_rag', 90); q.pic(490, 157.6, 1.62, 'cow1', { h: .27, fr: 'oak', f: .045, slots: OAKFR }); lamp(H, q, 495, 142) }

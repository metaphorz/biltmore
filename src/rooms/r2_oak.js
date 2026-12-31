// r2_oak.js : the Oak Sitting Room between the two bedrooms, after photographs 96 and 319 to 324.
// The room has a fireplace at each end. Heights and spacing are measured from photograph 323 (north end) and checked with 319 (south end); see docs/ROOMS.md
import * as K from '../kit/all.js'
const { M, M4, X, Z, SL, stage, onWall, PT, OS, OW, OJ } = K, WT = 0xffffff, S0 = 0xff00
export const OAK = ['oakW', 0xe2cfae]
const PLA = ['plaster', 0xeed9a6], CREAM = ['plaster', 0xf6e8c4], WD = [[M.oakW, OAK[1]]], DK = [[M.oakDk, 0x80706a]], TWO = 3.18 // width of a chimney breast
const oneFire = at => ({ at, bw: TWO, bd: .30, w: 1.58, h: 1.16, st: 'none', own: 1, jw: .59, d: .30, sh: 1.74, fire: 0, hearth: [2.72, .66, ['slate', 0x9a948e], .014], over: oakOver })
export const oakFires = [oneFire([570.7, 139]), oneFire([701.1, 139])]
const isBreast = e => Math.abs(e.l - TWO) < .01
// columns of the wall panels: ten between corner and door on the long wall, four in a recess, five between the pilasters over the mantelshelf
const cols = (r, f, a, b, row) => { const e = f.edgeAt((a + b) / 2); if (isBreast(e)) return row.y0 - r.y < 1.8 ? null : { a: a + .23, b: b - .23, st: .120, n: 5 }; return undefined }
// what belongs to a column: hanging half baluster and reeded block over every stile, a carved field between them
const each = (H, r, s0, s1, y0, y1, row, c) => { if (!row.top) return; const f = r.face, e = f.edgeAt((s0 + s1) / 2), at = (s, y, k = 1) => { const p = f.at(s, e), n = f.nAt(s, e); return M4.mul(M4.basis([n[1], 0, -n[0]], [0, 1, 0], [n[0], 0, n[1]], [p[0], r.y + y, p[1]]), M4.s(k, 1, 1)) }, put = (m, M) => H.put(r.z, m, M, WD, { solid: false })
  put(OS.okCarv(H), at((s0 + s1) / 2, 3.352, Math.min(1.02, c.w / .415))); const L = [s0 - c.st / 2]; if (c.i === c.n - 1) L.push(s1 + c.st / 2); for (const s of L) { if (c.st > .10) put(OS.okTri(H), at(s, 3.335, Math.min(1, c.st / .125))); if (s > f.S[e.i] + .03 && s < f.S[e.i + 1] - .03) put(OJ.okDrop(H), at(s, 3.150)) } }
const CAP = [[0, -.030], [.040, -.030], [.046, -.022], [.056, -.018], [.074, -.006], [.110, .002], [.128, .004], [.128, .010], [.150, .012], [.156, .022], [.150, .036], [.136, .040], [0, .042]]
const CORN = [[0, 0], [.010, 0], [.016, .010], [.040, .030], [.046, .046], [.046, .062], [.020, .068], [.014, .078], [.012, .084], [.012, .345], [.030, .350], [.040, .362], [.040, .372], [.040, .470], [.115, .470], [.125, .480], [.132, .492], [.150, .505], [.180, .512], [.235, .513], [.262, .513], [.262, .520], [.30, .522]]
export const oakStyle = { like: 'guest', lm: 6, wall: PLA, dado: { h: 3.54, mat: OAK, rows: [[.35, .74], [.89, 1.30], [1.45, 1.89], [2.03, 2.44], [2.62, 3.06]].map(([a, b], i) => [a, b, .42, { raised: 1, m: 0, top: i === 4 }]), stile: .155, each, cols, cap: CAP, capMat: OAK }, base: { h: .24, d: .045, mat: OAK }, hpad: { oak_co: .40 }, corn: null, floor: 'oakF', ceil: oakCeil, case: { w: .2, d: .06, mat: OAK, by: { oak_co: { w: .10, d: .045 }, mv_oak: { w: .11, d: .045 }, oak_mrs: { w: .11, d: .045 } } }, door: { style: 'p6', mat: OAK }, win: { wood: 'oakW', stone: 'oakW', fw: .06, bars: [1, 1] }, reveal: OAK, more: oak }
// ---------- ceiling: great circles and cusped half circles in moulded ribs, six repeats long and three wide, inside a straight rib
function oakCeil (r) { const g = r.g, x0 = X(570.7), x1 = X(701.1), z0 = Z(103.9), z1 = Z(175.1), ex = .615, ez = .36; K.plateC(r, r.y1, ['plaster', 0xe4cc9c]);
  const a = x0 + ex, b = x1 - ex, c = z0 + ez, d = z1 - ez, L = (p, q) => Array.from({ length: 25 }, (_, i) => [p[0] + (q[0] - p[0]) * i / 24, p[1] + (q[1] - p[1]) * i / 24]); K.ribs(r, [L([a - .05, c], [b + .05, c]), L([a - .05, d], [b + .05, d]), L([a, c - .05], [a, d + .05]), L([b, c - .05], [b, d + .05])], { mat: ['plaster', 0xfaeed2], w: .10, h: .044 }) }
// ---------- chimneypiece with everything on it
function oakOver (H, r, f) { const g = r.g, z = r.z, F = f.F, at = (x, y, d = 0, ry = 0) => M4.mul(F, M4.mul(M4.t(x, y, d), M4.ry(ry))), put = (m, p, s) => H.put(z, m, p, s, { solid: false }); g.push(F); g.chart = -1; K.firebox(g, OJ.okMouth(), -.098, .44, ['brickR', 0xb09a90], { back: 0, splay: .84, drop: .93 }); g.pop(); g.tint = WT
  put(OJ.okChim(H), F, [[M.oakW, OAK[1]], [M.limeP, 0xfff6e6]]); put(OW.okCart(H), at(0, 1.560, .052), [[M.oakW, OAK[1]]])
  for (const s of [-1, 1]) { put(OJ.okPil(H, .23, 2.95), at(s * 1.475, 0), WD); put(OS.okConsole(H, .24), at(s * 1.475, 3.410), WD); put(OJ.okBlk(H), at(s * 1.475, 3.438), WD); put(OW.okSconce(H), at(s * 1.475, 2.48, .062), [[M.silver, 0x9a8a72], [M.glassF, 0xffe2b0]]) }
  put(OJ.okDogs(H), at(0, .016, -.04), [[M.iron, 0xb0a8a0], [M.brass, WT], [M.bark, 0xa89888], [M.plaster, 0xb8b2aa]])
  put(OW.okMirror(H), at(0, 2.41, .010), [[M.velvet, 0xc09078], [M.giltA, 0xdcd0b4], [M.mirror, WT]]); put(OW.okBudai(H), at(0, 1.740, .165), [[M.oakDk, 0x6a5a50], [M.bronze, 0xe0c890]])
  for (const s of [-1, 1]) { put(K.vase(H, { k: 'jar', h: .30 }), at(s * .82, 1.740, .165), [[M.china, WT]]); put(K.bouquet(H, { h: .34, n: 26, c: [0xf4ece0, 0xe8d0c0], seed: 12 + s }), at(s * .82, 2.00, .165)) } }
// ---------- the room
function oak (H, r) {
  const q = stage(H, r), z = r.z, f = r.face, W = (px, py, y, k = 1, off = 0) => M4.mul(onWall(r, px, py, y, off), M4.s(k, 1, 1)), put = (m, p, s) => H.put(z, m, p, s, { solid: false }), xN = 701.1, yE = 175.1, yW = 103.9, S = s => xN - s / .1088, A = a => yE - a / .1072, on = (F, m, x, y, d, deg, sl) => q.on(F, m, x, y, d, sl, deg)
  // string course under the carved fields
  K.trim(r, r.y + 3.140, [[0, 0], [.014, .004], [.024, .012], [.026, .024], [.018, .032], [.018, .040], [0, .046]], OAK, { pad: .2 })
  // double doors: pilasters, consoles, arch, three carved fields between the consoles
  { const c = 636; put(OJ.okArch(H), W(c, yE, 2.500, 1, .012) /* clear of the panels behind */, WD); for (const s of [-1, 1]) { const p = c + s * 1.07 / .1088; put(OJ.okPil(H, .2, 2.95), W(p, yE, 0), WD); put(OS.okConsole(H, .2), W(p, yE, 3.410), WD); put(OJ.okBlk(H), W(p, yE, 3.438), WD); put(OW.okSconce(H), W(p, yE, 2.48, 1, .062), [[M.silver, 0x9a8a72], [M.glassF, 0xffe2b0]]) } for (const i of [-1, 0, 1]) put(OS.okCarv(H), W(c + i * .610 / .1088, yE, 3.352, 1.04), WD); for (const i of [-1, 1]) put(OS.okTri(H), W(c + i * .305 / .1088, yE, 3.335), WD) }
  // plaster frieze
  const PY = 4.133, NO = [], pan = (px, py, w) => put(OS.okPanel(H, w), W(px, py, PY), NO), med = (px, py, k = 1) => put(OS.okMedal(H), W(px, py, PY, k), NO), gar = (px, py) => put(OS.okGar(H), W(px, py, PY), NO)
  for (let j = 0; j < 8; j++) { const s = .39 + 1.7607 * j; pan(S(s + .543), yE, 1.086); if (j < 7) med(S(s + 1.4234), yE) } gar(S(.195), yE); gar(S(13.995), yE)
  for (const [s, w] of [[1.375, 0], [12.78, 0]]) { pan(S(s), yW, 1.086); med(S(s - .86), yW, .86); med(S(s + .86), yW, .86) } for (const s of [6.23, 7.89]) pan(S(s), yW, 1.086); for (const s of [5.40, 7.06, 8.72]) med(S(s), yW, .9)
  for (const px of [570.7, 701.1]) { for (const a of [.5955, 1.650, 6.057, 7.0725]) pan(px, A(a), .917); for (const e of [-1, 1]) pan(px, A(3.855 + e * .910), 1.11); med(px, A(3.855)) }
  { const nx = 6, nz = 3, ex = .615, ez = .36, x0 = X(570.7), z0 = Z(yW), u = (X(xN) - x0 - 2 * ex) / nx / 2, v = (Z(yE) - z0 - 2 * ez) / nz / 2, m = OS.okRib(H, u, v); for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) put(m, M4.t(x0 + ex + 2 * u * i, r.y1, z0 + ez + 2 * v * j), [[M.plaster, WT]]) }
  // cornice: rosette band, dentils, cove
  K.trim(r, r.y + 4.780, CORN, CREAM, { over: true }); K.dentils(r, r.y + 5.152, { w: .070, gap: .047, h: .092, d: .066, off: .040 }, CREAM)
  for (const e of f.E) { if (e.l < .5) continue; const n = Math.max(1, Math.round(e.l / .53)), p = e.l / n; for (let i = 0; i < n; i++) { const s = f.S[e.i] + p * (i + .5), c = f.at(s, e), m = f.nAt(s, e); H.put(z, OS.okRos(H), M4.mul(M4.basis([m[1], 0, -m[0]], [0, 1, 0], [m[0], 0, m[1]], [c[0] + m[0] * .012, r.y + 4.860, c[1] + m[1] * .012]), M4.s(p / .53, .96, 1)), NO, { solid: false }) } }
  q.curtains({ cloth: ['damask', 0x6e7248], trim: ['silk', 0xb0a068], val: 'flat', vh: .42, vtrim: 2, up: .3, w: .3, tie: .35, sheer: 0xf4f0e4 })
  // ---- furniture. The big red carpet lies in the middle, a runner before each hearth
  q.rug(627.8, 150.4, 4.9, 7.0, 'rug_paisl', 0); q.rug(688.3, 139.2, .94, 2.8, 'rug_run_red', 0); q.rug(585.4, 139.2, .94, 2.8, 'rug_run_red', 0)
  const OK = [[M.oakDk, 0x8a7a70], [M.velvet, 0xb84c50], [M.brass, WT]], ch = OS.okChair(H), SH = K.pic(H, 'oakinlay', 'walnut').mat
  { const t = q.put(OS.okDesk(H), 632.6, 149.0, 205.5, [[M.oakDk, 0x8a7a70], [M.iron, WT]]); q.put(ch, 635.4, 142.0, 25.5, OK); q.put(ch, 645.0, 146.2, 240, OK)
    const dk = (m, a, s, y, deg, sl) => put(m, K.pos(r, S(s), A(a), deg, y), sl), y = .802, C = [[M.china, WT], [M.brass, WT], [M.linen, 0xf4eddc]]
    H.put(z, K.hawLamp(H), M4.mul(K.pos(r, S(6.77), A(2.98), 205, y), M4.s(1.3, 1.3, 1.3)), [[M.brass, WT], [M.glassF, WT], [K.pic(H, 'hawthorn', 'china', { cut: 1, rep: 1 }).mat, WT]], { solid: false })
    dk(OW.okPhoto(H), 2.89, 7.07, y, 180 + 40, [[M.bone, WT], [SH, WT]]); dk(OW.okRack(H), 2.74, 7.36, y, 180 + 40, DK); dk(OW.okBlot(H), 3.09, 7.45, y, 205.5, [[M.leather, 0x7a4a38], [M.china, WT], [M.brass, WT]]); dk(OW.okCup(H), 2.94, 7.76, y, 150, [[M.porc, WT]]); dk(OW.okTray(H), 2.60, 7.80, y, 205.5, C) }
  { const c = q.put(OW.okCard(H), 674.2, 149.3, 0, [[M.walnut, 0xc0a898], [M.leather, 0xc8a870]]); on(c, OW.okGame(H), 0, .7385, 0, 0, [[M.ebony, WT], [SH, WT], [M.brass, WT]]); q.put(ch, 666.9, 150.7, 143, OK); q.put(ch, 682.3, 148.5, 270, OK) }
  // north-east corner: ebony cabinet with its doors open, covered pot, inlaid chest with two bronzes, china case
  { const c = q.put(OW.okCab(H), 691.4, 164.3, 242, [[M.ebony, 0xe0d8d0], [SH, WT], [M.gold, WT]]); for (const x of [-.42, .42]) on(c, K.vase(H, { k: 'beak', h: .30 }), x, 2.02, .24, 0, [[M.china, WT]]); on(c, K.vase(H, { k: 'jar', h: .42 }), 0, 2.02, .24, 0, [[M.china, WT]]); q.put(OW.okTureen(H), 692.9, 152.4, 270, [[K.pic(H, 'hawthorn', 'china', { cut: 1, rep: 1 }).mat, 0x505c88], [M.porc, 0xf4ead0]]) }
  const chest = (px, k, port, pq) => { const F = q.wall(OW.okChest(H, k), px, yE, [[M.walnut, 0xb09888], [SH, 0xd8c0b0], [M.velvet, 0x4a3c34], [M.silk, 0xa04038]], 0, .02); on(F, K.vase(H, { k: 'bowl', h: .22 }), 0, .608, .26, 0, [[M.china, WT]]); on(F, K.bouquet(H, { h: .30, n: 24, c: [0xb8303c, 0xd86058], seed: 11 + k }), 0, .80, .26); on(F, OW.okWoman(H), -.50, .614, .26, 17, [[M.bronze, 0x8a7a68]]); on(F, OW.okMan(H), .52, .614, .26, -17, [[M.bronze, 0x8a7a68]]); q.pic(port, yE, k ? 2.05 : 2.20, k ? 'sargent_bacon' : 'sargent_kissam', { h: pq, fr: 'gilt' }) }
  chest(674.4, 0, 674.6, 1.56); chest(599.1, 1, 597.2, 1.74); q.pot(664.2, 171.3, 'broad', { r: .17, h: .34, l: .4, n: 20, seed: 6 })
  { const F = q.wall(OW.okVitrine(H), 654.2, yE, [[M.ebony, WT], [M.bone, WT], [M.china, WT]], 0, .02); for (const x of [-.30, .30]) on(F, OW.okVas(H, 1), x, 1.734, .20, 0, [[M.porc, 0xe0c8a0]]); on(F, OW.okVas(H, 0), 0, 1.734, .20, 0, [[M.china, 0x90a4e8]]) }
  // south half: robed figure on its pedestal, plant stand, breakfast table, tall cabinet
  { const F = q.wall(OW.okPed(H), 615.2, yE, [[M.oakDk, 0xb09888]], 0, .06); on(F, OW.okMonk(H), 0, 1.12, .0, 0, [[M.porc, WT]]) } { const c = q.put(OW.okStand(H), 609.6, 170.8, 0, [[M.ebony, WT]]); on(c, K.vase(H, { k: 'bowl', h: .20 }), 0, .915, 0, 0, [[M.china, WT]]); on(c, K.bouquet(H, { h: .30, n: 24, c: [0xb8303c, 0xd86058], seed: 4 }), 0, 1.09, 0) }
  { const c = q.put(OW.okDraw(H), 601.0, 143.5, 24, [[M.oakDk, 0x9a8a80]]); on(c, OW.okCloth(H), 0, 0, 0, 0, [[M.linen, 0xfcf8f0]]); on(c, OW.okBreak(H), 0, .783, 0, 0, [[M.porc, WT], [M.copper, WT], [M.silver, WT]]); on(c, K.vase(H, { k: 'bal', h: .16 }), .02, .783, -.24, 0, [[M.china, WT]]); on(c, K.bouquet(H, { h: .24, n: 20, c: [0xd8a038, 0xb8303c, 0xe8d8b0], seed: 8, clr: 1 }), .02, .92, -.24); q.put(ch, 609.8, 139.6, 294, OK); q.put(ch, 592.4, 147.4, 114, OK) }
  q.wall(OW.okTall(H), 570.7, 163.4, [[M.oakDk, 0x7a6a62], [M.iron, WT]], 0, .02); q.pot(695.8, 126.2, 'broad', { r: .18, h: .30, l: .42, n: 22, seed: 9 }); q.pot(581, 126, 'fern', { r: .18, h: .32, seed: 2 })
  { const F = q.wall(K.table(H, { w: 1.5, d: .5, h: .82, leg: 'twist', str: 'box' }), 636, yW, SL('oakDk', 'velvet', 'brass'), 0, .3); on(F, K.bust(H, { h: .5, lady: 1, bun: 1 }), 0, .83, 0, 0, [[M.marbleW, WT], [M.marbleW, WT]]); for (const x of [-.5, .5]) on(F, K.vase(H, { k: 'jar', h: .3 }), x, .83, 0, 0, [[M.china, WT]]) }
}

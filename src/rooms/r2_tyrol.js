// r2_tyrol.js : the Tyrolean Chimney Room, after photographs int 390 to 394. Places of the furniture were measured with cameras solved from the tiles of the stove; see docs/ROOMS.md
import * as K from '../kit/all.js'
import * as T from '../kit/tyrol.js'
import { stove, scrollDogs } from '../kit/faience.js'
const { M, M4, X, Z, SL, stage, onWall, RM } = K, WT = 0xffffff
const TRIM = ['sage', 0xfff4f0], PLA = ['white', 0xf8efe0], CH = .41, PITCH = .134
// profile of the plaster cornice, taken along the mitre in int 390: [out of the wall, up]
const CORN = [[0, 0], [.028, 0], [.050, .006], [.066, .016], [.088, .018], [.094, .022], [.094, .030], [.104, .032], [.104, .082], [.112, .086], [.114, .096], [.124, .098], [.124, .152], [.146, .152], [.150, .158], [.160, .162], [.168, .170], [.170, .178], [.300, .178], [.306, .172], [.314, .172], [.320, .180], [.322, .188], [.340, .190], [.344, .196], [.344, .238], [.352, .240], [.356, .250], [.360, .268], [.368, .294], [.382, .314], [.394, .322], [.394, .336], [.404, .340], [.408, .356], [.418, .374], [.430, .386], [.432, .402], [.440, .404], [.440, .410]]
export const tyrolStyle = { wall: 'tyrpap', base: { h: .27, d: .04, mat: TRIM }, corn: { h: CH, d: .44, mat: PLA, prof: CORN }, ceil: { mat: ['ceil', 0xfcf4e6] }, case: { w: .16, d: .045, mat: TRIM }, win: { wood: TRIM, stone: TRIM, fw: .055, bars: [1, 1] }, reveal: TRIM, more: tyrol }
export const tyrolFire = [{ at: [145.3, 378.4], w: .90, h: .77, st: 'none', own: 1, fire: 0, jw: .38, d: .50, sh: 1.11, dep: .01, hearth: [1.74, .84, 'marbleW', .006], over: (H, r, f) => { const o = { solid: false }; H.put(r.z, stove(H), f.at(0, 0, 0), SL('porc'), o); H.put(r.z, scrollDogs(H), f.at(0, .008, .40), [[M.gold, 0xf0d8a0], [M.iron, WT]], o)
  for (const [i, x] of [-.77, -.53, -.27, .015, .23, .46, .75].entries()) { const e = Math.abs(x) > .7; H.put(r.z, T.tyVase(H, i), f.at(x, 1.112, e ? .482 : .520, .3 * (i % 3 - 1)), [e ? [M.walnut, 0x504038] : [M.crystal, WT], [M.leaf, WT]], o) } } }]
// rolls of plaster under the cornice, both rows meet in the corners
const blocks = (H, r) => { const E = r.face.E, y = r.h - CH; E.forEach((e, i) => { if (e.open || e.l < .5) return; const q = E[(i + 1) % E.length], p = E[(i - 1 + E.length) % E.length], turn = (a, b) => (a.d[0] * b.d[1] - a.d[1] * b.d[0]) * (e.d[0] * e.n[1] - e.d[1] * e.n[0]) > 0 ? .147 : -.147, a = turn(p, e), b = turn(e, q), L = e.l - a - b, n = Math.max(2, Math.round(L / PITCH) + 1), s = (a + e.l - b) / 2, nn = e.n; H.put(r.z, T.tyBlocks(H, n, L / (n - 1)), M4.basis([nn[1], 0, -nn[0]], [0, 1, 0], [nn[0], 0, nn[1]], [e.a[0] + e.d[0] * s, r.y + y, e.a[1] + e.d[1] * s]), [[M[PLA[0]], PLA[1]]], { solid: false }) }) }
export function tyrol (H, r) {
  const q = stage(H, r), GILT = [[M.gold, 0xfff0d0]], silk = K.pic(H, 'tyrdam', 'silk').mat, CH3 = [[M.walnut, 0xf0e0d4], [silk, WT], [M.silk, 0xf0e2cc]], WAL = [[M.walnut, 0xf4e4d8], [M.walnutL, 0xe8d0c0], [M.iron, WT]], LAMP = [[M.gold, 0xfff0d0], [M.shade, 0xf4e8d0]], VAS = [[M.crystal, WT], [M.leaf, WT]], no = { solid: false }
  blocks(H, r)
  q.curtains({ cloth: ['damask', 0x9a2a48], trim: ['silk', 0xe8dcc0], val: 'shaped', vh: .44, vtrim: 1, up: .4, w: .3, cover: .3, tie: .45, blind: .45, btint: 0xf6ecd4, off: .06 })
  // carpet with its worn fringes, the two armchairs on it, a third by the window
  q.rug(144.2, 358.6, 2.13, 1.77, 'rug_tyrol', 180); q.put(T.tyFringe(H), 153.99, 358.6, 0, [[M.linen, 0xc8c0b0]], 0, no); q.put(T.tyFringe(H), 134.41, 358.6, 180, [[M.linen, 0xc8c0b0]], 0, no)
  q.put(T.tyFaut(H), 139.2, 358.6, 18, CH3); q.put(T.tyFaut(H), 149.2, 357.6, 324, CH3); q.put(T.tyFaut(H), 113.6, 362.5, 68, CH3)
  q.put(T.tyChair(H), 134.4, 374.9, 162, [[M.white, 0xb2bfb9], [silk, WT], [K.pic(H, 'canework', 'cane', { cut: 1, rep: 1 }).mat, WT]])
  // bed and cupboard
  q.wall(T.tyBed(H), 151.9, 325.4, [[M.mahog, WT], [K.pic(H, 'tyrcov', 'velvet').mat, WT], [M.linen, 0xf4eee2]], 0, .03, { solid: true })
  { const F = q.wall(T.tyNight(H), 162.4, 325.4, [[M.mahog, WT], [M.ebony, WT], [M.bone, WT], [M.brass, WT]], 0, .03); q.on(F, T.tyLamp(H), -.03, .717, -.01, LAMP); q.on(F, T.tyJar(H, .07, .024), .15, .717, .08, SL('crystal', 'silver')) }
  // wardrobe and commode on the north wall, a wall light between them
  q.wall(T.tyArm(H), 165, 352.9, [[M.armW, 0xccc8c8], [M.armW, WT], [M.iron, WT]], 0, .03, { solid: true })
  { const F = q.wall(T.tyCom(H), 165, 369, [[M.walnut, 0xf4e4d8], [M.walnut, 0xfff0e4], [M.brass, 0xf0dcb0]], 0, .02), y = .862; q.on(F, T.tyLamp(H), -.42, y, .30, LAMP, 40); q.on(F, T.tyMir(H), .08, y, .24, [[M.gold, 0xfff0d0], [M.mirror, WT], [M.walnut, WT]]); q.on(F, T.tyPhoto(H), .44, y, .27, [[M.gold, WT], [M.linen, 0xf6f0e4], [K.pic(H, 'sargent_kissam', 'canvasG').mat, 0xe8dcc8], [M.walnut, WT]], -18); q.on(F, T.tyJar(H, .10, .032), .33, y, .43, SL('crystal', 'silver')); q.on(F, T.tyJar(H, .075, .027), .24, y, .47, SL('crystal', 'silver')); q.on(F, T.tyVase(H, 4), -.16, y, .43, VAS, 30) }
  q.sconces(T.tySconce(H), [[M.brass, WT]], [[165.2, 361.7], [131, 325.2], [108, 348]], 1.85)
  // writing table between the windows
  { const F = q.wall(K.desk(H, { w: 1.2, d: .6, h: .76, top: 1 }), 109, 331, SL('walnut', 'leather', 'brass'), 0, .06); q.put(K.chair(H, { w: .52, d: .5, sh: .45, bh: .96, leg: 'cab', back: 'cane', arms: 0, seat: 'cane' }), 115.4, 331, 180, SL('walnut')); q.on(F, K.inkstand(H), 0, .78, .3, SL('brass', 'glassF', 'brass')) }
  // plants on the hearth
  q.put(T.tyPot(H), 138.7, 371.4, 0, [[M.brass, WT], [M.ebony, WT], [M.leaf, 0xc8d8b0]], .006); q.put(T.tyJard(H), 149.9, 368.6, 0, [[M.brass, WT], [M.leaf, WT]])
  // stipple engravings on cords: three over the bed, two and two beside the stove. [plan x, y, name, width and height of the paper, oval, height of the middle]
  const CORD = ['silk', 0x8a4a34], yT = r.h - CH, g = r.g
  for (const [x, y, n, w, h, ov, yc] of [[145.2, 325.4, 'kauf1', .325, .355, 0, 1.99], [150.7, 325.4, 'kauf2', .446, .373, 1, 2.06], [155.9, 325.4, 'kauf3', .307, .355, 0, 1.99], [158.9, 378, 'kauf4', .350, .350, 1, 2.00], [158.7, 378, 'kauf5', .302, .363, 0, 1.535], [132.3, 378, 'kauf6', .298, .345, 0, 2.025], [132.1, 378, 'kauf7', .335, .360, 0, 1.55]]) {
    q.pic(x, y, yc, n, { w, h, fr: ov ? 'oval' : 'thin', slots: [[M.gold, 0xfff0d0], [M.gold, 0xe8c888]] }); if (yc > 1.9) RM.wires(r, x, y, w * 1.05, yc + h / 2 + .02, yT, CORD); else { g.push(onWall(r, x, y)); const sv = [g.mat, g.tint, g.chart]; g.chart = -1; g.mat = M.silk; g.tint = CORD[1]; for (const s of [-1, 1]) g.tube([[s * w * .32, yc + h / 2 + .02, .012], [s * w * .32, 1.86, .012]], .0022, 4, { caps: false });[g.mat, g.tint, g.chart] = sv; g.pop() } }
}

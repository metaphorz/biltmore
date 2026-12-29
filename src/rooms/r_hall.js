// r_hall.js : Entrance Hall and Vestibule
import * as K from '../kit/all.js'
import { arcadeStone, leafCorbel, ring, PEDROWS, stoneArch } from '../kit/pier.js'
import { heightCeil, wallDist, barrelWeb, webs } from '../kit/vaults.js'
const { M, M4, X, Z, SL, stage, at, onWall } = K
const LP = [[M.limeP, 0xffffff]]
export default (H, R) => {
  const corbel = (r, p, d, w) => H.put(r.z, leafCorbel(H, .56, .52, .46), M4.basis([d[1], 0, -d[0]], [0, 1, 0], [d[0], 0, d[1]], [p[0], p[1], p[2]]), LP, { solid: false })
  R('hall', { like: 'stoneHall', lm: 7, ev: 1.35, wall: 'lime', base: null, corn: null, floor: 'flag', win: { wood: 'oakRd', stone: 'limeP', fw: .07 }, ceil: { mat: 'oakDk', beams: { dir: 0, n: 6, at: [222, 246, 284, 328.4, 373.7, 409].map(Z), w: .36, h: .4, y: 6.13, mat: 'oakDk', jgap: .4, jw: .14, jh: .19, bevel: .03, corbel, stripe: ['oakRd', 0xd8a060] } }, more: hall })
  R('vestibule', { like: 'stoneHall', lm: 6, wall: 'lime', base: null, floor: null, ceil: () => {}, more: vestibule })
  // the two loggias: iron lanterns on the back wall (photo of the front loggia), palms, plain benches
  const lamp = (q, r, L, y) => { const m = K.lantern(H, { w: .32, h: .56, n: 6, i: 3.2, wall: 1 }); for (const [x, py] of L) H.put(r.z, m, onWall(r, x, py, y, .29), K.IRON, { solid: false }) }
  // windows and glazed doors onto the west loggia and the terrace porch: a moulded limestone frame, like those of the outer walls. The open arches have their own
  R(['wloggia', 'lgend', 'porch2'], { case: { ...H.S.stoneHall.case, by: { lgS: { w: 0 }, p2_a: { w: 0 } } }, reveal: 'limeXP' })
  R('floggia', { floor: null, ceil: { mat: 'guast', holes: [[[214.6, 333.4], [223.2, 333.4], [223.2, 339.4], [214.6, 339.4]]] } /* the hidden stair hangs through here in a stone casing */, more: (H, r) => { const q = stage(H, r); lamp(q, r, [[257.6, 333.4], [293, 333.4], [326.4, 333.4], [355, 333.4], [214.6, 378]], 2.35); q.pot(218.6, 337.6, 'palm', { y: .45, ph: 1.4, l: 1.0, n: 13, seed: 9, pm: 'terra', r: .26, h: .46 }) } })
  R('lgend', { more: (H, r) => lamp(stage(H, r), r, [[186.4, 227]], 2.45) })
  R('wloggia', { more: (H, r) => { const q = stage(H, r); lamp(q, r, [[252.9, 238.7], [339.4, 238.7], [424.8, 238.7]], 2.45); const b = K.bench(H, { w: 1.9, d: .5, h: .46, back: 1 }); for (const x of [296, 382.3]) q.wall(b, x, 238.7, SL('oakW', 'oakW'), 0, .04); for (const [x, y, s] of [[252.9, 235, 3], [339.4, 235, 5], [424.8, 235, 8]]) q.pot(x, y, 'broad', { ph: 1.1, l: .8, n: 14, seed: s, pm: 'terra', r: .22, h: .4 }) } })
  // the porch over the terrace door: a barrel running in from the wide arch meets a cove round the walls (ext 139)
  R('porch2', { ceil: r => { const zc = Z(212.2), fn = (x, z) => { const t = Math.min(1, Math.abs(z - zc) / 1.86), d = Math.min(1, wallDist(r.pts, x, z, i => Math.abs(r.pts[i][0] - r.pts[(i + 1) % r.pts.length][0]) < .01) / .95); return 9.25 + Math.max(1.29 * Math.sqrt(1 - t * t), 1.33 * Math.sqrt(1 - (1 - d) ** 2)) }; heightCeil(r, r.pts, fn, 'limeP', { step: .16 }) } })
  H.opStyle = H.opStyle || {}
  for (const i of ['hS1', 'hS2', 'hS3', 'hS4', 'hN1', 'hN2', 'hN3', 'hN4', 'vi1', 'vi2', 'vi3', 'hW', 'hWn']) H.opStyle[i] = { ...(H.opStyle[i] || {}), custom: () => {} } // built with the piers
}
const has = (H, ...ids) => ids.filter(i => H.ops.has(i))
function hall (H, r) {
  const q = stage(H, r), z = r.z, f = r.face
  arcadeStone(H, has(H, 'hS1', 'hS2', 'hS3', 'hS4'), f, z, { x0: .5, x1: .4 }); arcadeStone(H, has(H, 'hN4', 'hN3', 'hN2', 'hN1'), f, z, { x0: .4, x1: .5 }); arcadeStone(H, has(H, 'vi1', 'vi2', 'vi3').reverse(), f, z, { x0: .3, x1: .3 }); if (H.ops.has('hW')) arcadeStone(H, ['hW'], f, z, { x0: .35, x1: .35, w: .3 }); if (H.ops.has('hWn')) arcadeStone(H, ['hWn'], f, z, { x0: .3, x1: .3, w: .28 })
  // iron balustrades towards the Winter Garden, which lies lower
  for (const id of has(H, 'hN1', 'hN2')) { const o = H.ops.get(id), x = X(565.2), a = Z(o.y) - o.w / 2, b = Z(o.y) + o.w / 2; K.rail(H, z, [[x, .02, a + .02], [x, .02, b - .02]], { h: 1.0, w: 2.1, kind: 'grand', rings: 1, hand: 'oakRd' }); z.block.push({ c: [[x - .08, a], [x + .08, a], [x + .08, b], [x - .08, b]], y0: 0, y1: 1.1 }) }
  // green velvet in the Gallery arches, on heavy iron rods at the height of the capitals
  for (const id of has(H, 'hS1', 'hS2')) { const o = H.ops.get(id), k = o.side[0].f === f ? 0 : 1, F = o.frame(k, -.62), y = 3.36, c = K.curtain(H, .62, 3.33, { n: 8 }); H.put(z, K.pole(H, o.w - .06, { r: .045 }), M4.mul(F, M4.t(0, y, -.1)), SL('ebony'), { solid: false }); for (const s of [-1, 1]) H.put(z, c, M4.mul(F, M4.t(s * (o.w / 2 - .36), y - .05, 0)), [[M.velvet, 0x1f3324]], { solid: false }) }
  // furniture
  const box = K.hallLantern(H); for (const [x, y] of [[556, 284], [556, 328.4], [556, 373.7], [479, 328.4], [479, 373.7]]) q.put(box, x, y, 0, K.IRON)
  const cl = q.wall(K.table(H, { w: .74, d: .5, h: .1, leg: 'sq', t: .1, ap: .02 }), 476, 284, SL('oak'), 0, .03); q.on(cl, K.tallClock(H, {}), 0, .1, .02, SL('mahog', 'velvet', 'brass'))
  for (const [x, y] of [[480.5, 246.5], [480.5, 295], [554, 246.5]]) { q.put(K.urnStand(H, .55), x, y, 90, LP); q.pot(x, y, 'fern', { y: .55, r: .19, h: .3, pm: 'limeP', l: .42, n: 34, seed: 3 }) }
  // the long table under its olive cloth, with the big flowers; carved chairs and chests round the walls
  const t = q.put(K.table(H, { w: 3.3, d: 1.35, h: .8, leg: 'sq', cloth: .55, tile: .42, t: .05 }), 517, 335, 0, [[M.oak, 0xffffff], [K.pic(H, 'vinecloth', 'linen', { rep: 1 }).mat, 0xffffff], [M.brass, 0xffffff]]); q.on(t, K.vase(H, { k: 'urn', h: .42 }), 0, .8, 0, SL('bronze', 'bronze')); q.on(t, K.bouquet(H, { h: .75, n: 46, c: [0xe8a04a, 0xf0e4c8, 0xc85a3a, 0xe8d070] }), 0, 1.22, 0); for (const s of [-1, 1]) q.on(t, K.candles(H, { n: 3, h: .5 }), s * 1.05, .8, 0, SL('brass'))
  const ch = K.chair(H, { w: .62, d: .58, sh: .47, bh: 1.35, leg: 'twist', back: 'panel', top: 'crest', arms: 1, str: 'box' }), sl = SL('walnut', 'velvet', 'brass', 0x9a7a60, 0x6e2a22); for (const [x, y] of [[497, 217.5], [537, 217.5], [486, 226]]) q.put(ch, x, y, x < 490 ? 40 : 0, sl); for (const y of [303, 367]) q.put(ch, 555.5, y > 330 ? 339 : 295, 180, sl)
  for (const x of [503.5, 532.5]) q.put(K.trunk(H, { w: 1.5, d: .6, h: .72, dome: 0, n: 3, carve: 1 }), x, 411, 180, SL('oakDk', 'velvet', 'iron'))
}
function vestibule (H, r) {
  const q = stage(H, r), g = r.g, z = r.z, x0 = X(473.4), x1 = X(562), z0 = Z(420.5), z1 = Z(488.2), nx = 3, nz = 2, w = (x1 - x0) / nx, d = (z1 - z0) / nz, sp = 4.35, rise = 1.42, h = t => Math.sqrt(Math.max(0, 1 - (2 * t - 1) ** 2)), f = (u, v) => rise * Math.max(h(u), h(v))
  for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) { const a = x0 + w * i, b = z0 + d * j; { const e = [0, .022, .086, .191, .331, .5, .741].flatMap(k => [k / 2, 1 - k / 2]); heightCeil(r, [[a, b], [a + w, b], [a + w, b + d], [a, b + d]], (x, zz) => sp + f((x - a) / w, (zz - b) / d), 'guast', { step: .4, webs: webs([barrelWeb('u', [a + w / 2, b + d / 2], [1, 0], [0, 1], w / 2, sp, rise), barrelWeb('v', [a + w / 2, b + d / 2], [0, 1], [1, 0], d / 2, sp, rise)], e.map(k => a + w * k), e.map(k => b + d * k)) }) } g.mat = M.limeP; for (const s of [0, 1]) g.tube(Array.from({ length: 17 }, (_, k) => { const t = .5 - .5 * Math.cos(Math.PI * k / 16); return [a + w * t, sp + f(t, s ? 1 - t : t) - .02, b + d * (s ? 1 - t : t)] }), .06, 6, { caps: false }); g.push(M4.t(a + w / 2, sp + rise - .02, b + d / 2)); g.lathe([[0, -.16], [.1, -.14], [.17, -.06], [.19, .02]], 14); g.pop() }
  const V2 = a => { const l = Math.hypot(a[0], a[1]); return [a[0] / l, a[1] / l] }, arch = (p, e, l) => { g.mat = M.limeP; g.sweepF([[-.16, 0], [-.16, .12], [-.08, .2], [.08, .2], [.16, .12], [.16, 0]], Array.from({ length: 19 }, (_, k) => { const a = Math.PI * (1 - k / 18), c = l / 2 + l / 2 * Math.cos(a), y = sp + rise * Math.sin(a), n = V2([-Math.cos(a) / (l / 2), -Math.sin(a) / rise]); return { p: [p[0] + e[0] * c, y + .06, p[1] + e[1] * c], o: [-e[1], 0, e[0]], u: [e[0] * n[0], n[1], e[1] * n[0]], on: [-e[1], 0, e[0]] } }), { crease: 25 }) }
  for (let i = 1; i < nx; i++) for (let j = 0; j < nz; j++) arch([x0 + w * i, z0 + d * j], [0, 1], d); for (let i = 0; i < nx; i++) arch([x0 + w * i, z0 + d], [1, 0], w)
  // you come in at the level of the terrace; four broad steps lead up to the hall
  const zs = Z(449.6), ze = Z(460.4), LO = -.65; K.slab(H, z, [[x0, z0], [x1, z0], [x1, zs], [x0, zs]], 0, { mat: 'flag', under: null }); K.slab(H, z, [[x0, ze - .02], [x1, ze - .02], [x1, z1], [x0, z1]], LO, { mat: 'flag', under: null }); K.flight(H, z, K.straight([517.7, 460.4], [517.7, 449.6], 88.6)(3), 3, LO, 0, { tread: 'limeP', riser: 'limeP', soffit: false, string: null, nose: .02 })
  // leaf corbels carry the vault at the walls, carved bosses hang where the bays meet
  for (let i = 0; i <= nx; i++) for (let j = 0; j <= nz; j++) { const e = i === 0 || i === nx || j === 0 || j === nz, x = x0 + w * i, y = z0 + d * j; if (e) { const c = [i === 0 ? 1 : i === nx ? -1 : 0, j === 0 ? 1 : j === nz ? -1 : 0], l = Math.hypot(...c); H.put(z, leafCorbel(H, .5, .55, .34), M4.basis([c[1] / l, 0, -c[0] / l], [0, 1, 0], [c[0] / l, 0, c[1] / l], [x, sp + .02, y]), LP, { solid: false }) } else { g.push(M4.t(x, 0, y)); g.mat = M.limeP; g.lathe([[0, sp - .62], [.09, sp - .56], [.13, sp - .46], [.08, sp - .4], [.2, sp - .22], [.27, sp - .05], [.3, sp], [.3, sp + .05], [0, sp + .05]], 20, { crease: 35 }); g.pop(); q.hang(K.lantern(H, { w: .42, h: .62, drop: .55, n: 6, i: 9 }), 473.4 + (562 - 473.4) * i / nx, 454.35, K.IRON, sp - .55) } }
  q.put(K.settle(H, { w: 1.8, d: .6, sh: .46, bh: 1.35, n: 4 }), 476.8, 471.5, 90, SL('oakDk', 'velvet', 'brass'), LO); q.put(K.chair(H, { w: .7, d: .62, sh: .47, bh: 1.4, leg: 'twist', back: 'panel', top: 'crest', arms: 1, str: 'box' }), 556, 470, 270, SL('walnut', 'leather', 'brass', 0x9a7a60, 0x5a2a1c), LO); for (const x of [482, 553]) q.pot(x, 482.5, 'palm', { china: 1, ph: 1.7, s: 1.1, seed: x | 0, y: LO })
}

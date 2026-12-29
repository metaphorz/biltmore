// L1.js : main floor. px coordinates of plan pl1 (row offset 0). Widths in metres.
import { X, Z } from '../kit/arch.js'
import { INNER } from './sttower.js'
export const R4 = (a, b, c, d) => [[a, b], [c, b], [c, d], [a, d]]
export const arcP = (cx, cy, rx, ry, a0, a1, n) => Array.from({ length: n + 1 }, (_, i) => { const a = a0 + (a1 - a0) * i / n; return [cx + rx * Math.cos(a), cy + ry * Math.sin(a), i && i < n ? 's' : ''] })
export const ovalP = (cx, cy, rx, ry, n = 40, a0 = 0) => Array.from({ length: n }, (_, i) => { const a = a0 + Math.PI * 2 * i / n; return [cx + rx * Math.cos(a), cy + ry * Math.sin(a), i ? 's' : ''] })
export const win = (x, y, ax, w, y0, y1, o = {}) => ({ x, y, ax, w, y0, y1, kind: 'win', ...o })
export const dr = (x, y, ax, w, h, o = {}) => ({ x, y, ax, w, y0: o.fl ?? 0, y1: (o.fl ?? 0) + h, kind: 'door', ...o })
export const arch = (x, y, ax, w, spring, o = {}) => ({ x, y, ax, w, y0: o.fl ?? 0, y1: (o.fl ?? 0) + spring + (o.head === 'flat' ? 0 : Array.isArray(o.head) ? o.head[1] : w / 2), head: 'round', kind: 'arch', ...o })
export const HALL = { cx: 517.4, cy: 259.2, rx: 45.5, ry: 46.2, a: .405 }
// Banquet Hall vault: pointed barrel springing at 10.9, crown at 18.4 (measured from photographs), with a small lunette over each tall window
const bx0 = X(745.7), bx1 = X(862.2), bh = (bx1 - bx0) / 2, bc = (bx0 + bx1) / 2, bS = 10.9, bA = 18.4 - bS, bR = (bh * bh + bA * bA) / (2 * bh), bW = [265.9, 298.9].map(Z)
export const BQ = { x0: bx0, x1: bx1, c: bc, half: bh, R: bR, spring: bS, apex: 18.4, win: bW, lun: z => { let m = 0; for (const w of bW) m = Math.max(m, 2.0 * Math.sqrt(Math.max(0, 1 - ((z - w) / 1.6) ** 2))); return m }, prof: x => { const t = Math.min(bh, Math.abs(x - bc)) + bR - bh; return bS + Math.sqrt(Math.max(0, bR * bR - t * t)) }, top: (x, z) => (Math.abs(x - bx0) < .01 || Math.abs(x - bx1) < .01) ? bS + BQ.lun(z) : BQ.prof(x) }
export default function L1 (H) {
  const r = (id, name, poly, h, o = {}) => H.room({ id, name, level: 1, poly, y: 0, h, ...o }), op = (id, o) => H.open(id, o)
  // ---- rooms
  r('hall', 'Entrance Hall', [[475.6, 416], ...arcP(HALL.cx, HALL.cy, HALL.rx, HALL.ry, Math.PI + HALL.a, 2 * Math.PI - HALL.a, 18), [559.2, 416]].reverse().reverse(), 6.15)
  r('vestibule', 'Vestibule', [[473.4, 420.5], [562, 420.5], [562, 449.6, '', [-.65]], [562, 488.2, '', [-.65]], [473.4, 488.2, '', [-.65]], [473.4, 449.6]], 6.0, { walk: false })
  r('music', 'Music Room', [[473, 92], [495, 66], [540, 66], [560.8, 92], [560.8, 172], [533.2, 203.8], [500.8, 203.8], [473, 172]], 6.3)
  r('salon', 'Salon', R4(569.8, 100.7, 700.7, 174.3), 6.3)
  r('breakfast', 'Breakfast Room', [[709.4, 92], [731, 66.7], [777, 66.7], [798.3, 92], [798.3, 173.3], [709.4, 173.3]], 5.96)
  r('gallery', 'Tapestry Gallery', R4(214, 241.7, 464, 324.2), 6.25)
  r('library', 'Library', R4(107.4, 244.2, 207.2, 450), 8.3)
  r('libpass', 'Hidden passage', R4(196.4, 326.6, 206.4, 368.4), 2.25, { y: 3.8 })
  r('den', 'Den', [[91, 181.1], [174.1, 181.1], [174.1, 237.3], [93, 237.3], [74.2, 221.5], [74.2, 197.5]], 5.6)
  r('wloggia', 'Loggia', [[214.4, 191], [466, 191], [471.5, 194.5], [485.5, 210.5], [471.5, 228.5], [466, 238.7], [214.4, 238.7]], 5.75); r('lgend', 'Loggia', R4(186.4, 175.4, 203.4, 238.2), 5.75)
  // above the fourth floor the corner behind the round wall belongs to a closet with walls of its own (L4.js)
  const ST = [INNER[0], [440, 331.5, 's', [0, 16.6]], [464.2, 331.5, '', [0, 16.6]], [464.2, 361, 's'], ...INNER.slice(2)]
  r('stair', 'Grand Staircase', ST, 18.97, { holes: [[[402, 333.4], [432, 333.4], [432, 353.6], [402, 353.6]]] })
  r('lift1', 'Elevator', R4(450, 421.5, 466.8, 439.1), 2.6)
  // the walk round the Winter Garden: one C-shaped floor
  r('walk', 'Winter Garden walk', [[568.7, 232], [549, 214], [543.5, 209], [543.5, 201], [553, 190], [565.5, 180.8], [736.6, 180.8], [736.6, 385.6], [593.2, 385.6], [568.7, 410.6], [568.7, 332.1], [594.6, 358], [677.4, 358], [709.5, 325.9], [709.5, 241.5], [678, 210], [594, 210], [568.7, 235.3]], 5.7)
  r('garden', 'Winter Garden', [[568.7, 246.3], [599.5, 215.5], [672.5, 215.5], [703, 246], [703, 321.4], [672.4, 352], [599.6, 352], [568.7, 321.1]], 8.4, { y: -.92 })
  r('banquet', 'Banquet Hall', R4(745.7, 178.5, 862.2, 385.9), 18.5, { top: BQ.top })
  r('nook', 'Billiard Room alcove', R4(709.9, 393, 736, 457), 5.5)
  r('billiard', 'Billiard Room', R4(745.9, 392.9, 834.3, 486.9), 5.9)
  r('passage_e', 'Passage', R4(843.4, 392.6, 942, 420), 4.4)
  r('smoking', 'Smoking Room', [[843.5, 424.1], [894.4, 424.1], [894.4, 477.2], [885.31, 477.2], [884.6, 480.6], [865.6, 480.6], [864.91, 477.2], [843.5, 477.2]], 4.52)
  r('gun', 'Gun Room', R4(898.7, 424, 941.8, 477), 4.22)
  r('bhall', "Bachelors' Wing Hall", R4(945.8, 392.2, 1018, 455.5), 4.45)
  r('bvest', "Bachelors' Wing vestibule", R4(951.9, 465.3, 1012.1, 525.3), 4.4, { walk: false })
  r('floggia', 'Front loggia', [[214.6, 333.4], [365.6, 333.4], [365.6, 347.6], [237.7, 347.6], [237.7, 403.8], [214.6, 403.8]], 5.0, { y: -.62, h: 5.55, walk: false })
  r('porch', 'Carriage Porch', R4(940.2, 536.6, 1020.8, 597.2), 5.85, { y: -1.1 })
  r('tlobby', 'Lobby', R4(1020.7, 392.4, 1036.3, 420.4), 3.4)
  r('toilet', 'Cloakroom', R4(1020.7, 423.5, 1036.3, 455), 3.4)
  r('office', "Mr. Vanderbilt's Office", [[1045.6, 392.4], [1113.3, 392.4], [1113.3, 425.4], [1045.6, 425.4]], 4.4)
  r('pantry', "Butler's Pantry", R4(807.5, 110.4, 884.2, 152.2), 5.4)
  r('store', 'Silver storeroom', R4(894.4, 110.3, 932.2, 153.8), 4.4)
  r('passage_w', 'Service passage', R4(807.6, 156.2, 933, 172.6), 4.4)
  r('nwroom_a', "Housekeeper's room", R4(935, 110, 987, 140), 4.4)
  r('nwroom_b', 'Linen room', R4(935.1, 142.2, 993.1, 172.4), 4.4)
  r('scorr', 'Service corridor', R4(871.4, 222, 887.6, 341), 4.3); op('sc_nw', { x: 877.8, y: 220.3, ax: 'E', w: 1.3, y0: 0, y1: 2.9, head: 'flat', kind: 'arch', reach: .6 }); op('sc_ne', { x: 877.8, y: 342.7, ax: 'E', w: 1.3, y0: 0, y1: 2.9, head: 'flat', kind: 'arch', reach: .6 })
  // ---- openings: entrance hall
  const A = { spr: 3.5 }
  op('front', { x: 517.4, y: 492, ax: 'E', w: 3.46, y0: -.65, y1: 5.03, head: ['basket', 1.0], kind: 'front' })
  op('vi1', arch(488.3, 418.2, 'E', 2.15, 3.35)); op('vi2', arch(517.7, 418.2, 'E', 2.55, 3.2)); op('vi3', arch(548, 418.2, 'E', 2.15, 3.35))
  op('vestN', win(567.4, 454.2, 'N', 2.0, .95, 3.85, { head: 'round', cols: 2, rows: [.42, 1.88] }))
  for (const [i, y] of [[1, 263.7], [2, 304.3]]) op('hS' + i, arch(470, y, 'N', 3.27, 3.5, { to: 'gallery' }))
  for (const [i, y] of [[3, 352.7], [4, 394.6]]) op('hS' + i, arch(470, y, 'N', 3.3, 3.48, { to: 'stair' }))
  for (const [i, y] of [[1, 263.7], [2, 304.3]]) op('hN' + i, arch(564, y, 'N', 3.27, 3.5, { rail: true, to: 'garden' }))
  for (const [i, y] of [[3, 352.7], [4, 394.6]]) op('hN' + i, arch(564, y, 'N', 3.3, 3.48, { to: 'walk' }))
  op('hW', arch(517.2, 208.4, 'E', 2.1, 2.9, { to: 'music' }))
  op('hWs', { x: 482, y: 222.6, ax: 218, w: 1.55, y0: 0, y1: 4.35, head: 'round', kind: 'win', cols: 2, rows: [2.6], lone: true, reach: 2.4, french: true })
  op('hWn', { x: 553.4, y: 222.2, ax: -45, w: 1.75, y0: 0, y1: 4.35, head: 'round', kind: 'arch', reach: 2.6 })
  op('muLob', { x: 546.4, y: 193.4, ax: 40.8, w: 1.15, y0: 0, y1: 2.7, kind: 'door', reach: 1.6 })
  // music
  for (const [id, x, y, ax] of [['muW', 517.2, 61.6, 'E'], ['muSW', 481.5, 76.5, 230], ['muNW', 553, 76.5, -50]]) op(id, win(x, y, ax, 2.1, .26, 4.55, { head: ['oval', 1.04], cols: 2, rows: [1.92, 3.1], mull: .19 }))
  op('muS', win(467.6, 139.4, 'N', 3.37, .26, 4.55, { head: ['oval', 1.04], cols: 3, rows: [1.92, 3.1], mull: .19 })) /* ext 012, 139 */
  op('muLog', { x: 483, y: 198.4, ax: 139, w: 1.3, y0: 0, y1: 3.0, kind: 'win', cols: 1, rows: [2.2], french: true, reach: 2.2 })
  op('saMu', dr(565.3, 112.9, 'N', 1.66, 3.0, { pair: true })); op('saMu2', dr(565.3, 163.5, 'N', 1.55, 3.0, { blind: true, pair: true }))
  // salon
  op('saBr1', dr(705, 112.8, 'N', 1.66, 3.0, { pair: true })); op('saBr2', { ...dr(705, 163.4, 'N', 1.55, 3.0, { pair: true }), skip: true })
  op('saC1', arch(615.5, 177.5, 'E', 3.25, 3.45)); op('saC2', arch(655.6, 177.5, 'E', 3.25, 3.45))
  for (const [i, x] of [[1, 607], [2, 635.2], [3, 663.4]]) op('saW' + i, win(x, 96.8, 'E', 1.82, .05, 5.0, { head: ['seg', .35], cols: 2, rows: [2.75, 3.9], mull: .1, french: true }))
  // breakfast
  op('brW', win(753.9, 61.6, 'E', 2.1, .4, 4.9, { head: 'flat', cols: 2, rows: [2.9] })); op('brSW', win(716.6, 76, 230, 1.8, .4, 4.9, { cols: 2, rows: [2.9] })); op('brNW', win(791.2, 76, -50, 1.8, .4, 4.9, { cols: 2, rows: [2.9] }))
  op('brC', arch(722.8, 177, 'E', 2.2, 2.9, { head: 'flat' })); op('brBq', dr(753.8, 175.9, 'E', 1.1, 2.75)); op('brPa', dr(803, 165.6, 'N', .95, 2.35, { jib: 'breakfast', name: 'Hidden door' }))
  // gallery + loggia
  op('gLib', dr(210.6, 284, 'N', 2.9, 3.36, { pair: true }))
  for (const [i, x] of [[1, 233.6], [2, 272.4], [3, 319.8], [4, 359.1], [5, 405.5], [6, 444.1]]) op('gW' + i, win(x, 240.2, 'E', 2.0, .06, 4.75, { head: 'round', cols: 2, rows: [2.5, 3.6], mull: .1, set: .1, reach: 1, french: true }))
  for (const [i, x] of [[1, 233], [2, 272.2], [3, 319.9], [4, 358.5], [5, 405.8], [6, 444.4]]) op('lgW' + i, arch(x, 186, 'E', 3.5, 3.6, { stone: true, kind: 'log', head: ['oval', 1.22] }))
  op('lgS', arch(209, 212.4, 'N', 3.2, 3.2, { kind: 'log' })); op('lgW0', win(194.9, 173.6, 'E', 1.5, .04, 3.9, { cols: 1, rows: [2.5], french: true, reach: .8 })) /* glazed door to the walk round the Den (ext 139) */; op('lgN', { x: 473.5, y: 200.5, ax: 'N', w: .1, y0: 0, y1: .1, kind: 'none', skip: true })
  // library + den
  for (const [id, y] of [['lS1', 283.2], ['lS2', 410.2]]) op(id, win(102.7, y, 'N', 4.4, .08, 5.75, { head: ['oval', 1.55], cols: 4, rows: [2.52, 4.09], mull: .19, french: [1, 2] })) /* ext 263, 264 */
  op('lE1', win(119.2, 455, 'E', 1.02, .74, 3.57, { cols: 1, rows: [1.78] })); op('lE2', win(191.3, 455, 'E', 1.02, .74, 3.57, { cols: 1, rows: [1.78] }))
  op('lN1', dr(210.9, 395.7, 'N', 1.16, 2.45, { outer: true, name: 'Library' })); /* glazed door to the loggia under a carved hood (photographs ext 171, 193) */ op('lN2', win(212, 428.2, 'N', 1.02, .74, 3.57, { cols: 1, rows: [1.78] }))
  op('lDen', dr(117.9, 240.7, 'E', .98, 2.55)); op('lLog', dr(194, 241, 'E', .98, 2.55, { outer: true }))
  op('dW1', win(114.2, 176.2, 'E', 1.15, .9, 3.9, { cols: 1, rows: [2] })); op('dW2', win(158, 176.2, 'E', 1.15, .9, 3.9, { cols: 1, rows: [2] })); op('dN', win(180.4, 209.6, 'N', 1.2, .9, 3.9, { cols: 1, rows: [2], inner: true })); op('dS', win(69.2, 209.5, 'N', 1.2, .9, 3.9, { cols: 1, rows: [2] }))
  op('dSW', win(78.6, 184.8, 222, 1.2, .9, 3.9, { cols: 1, rows: [2] })); op('dSE', win(79.6, 234.2, 140, 1.2, .9, 3.9, { cols: 1, rows: [2] }))
  // staircase
  op('stLog', dr(374, 340, 'N', .82, 2.02, { outer: true }))
  // widths and heights measured in the large front photograph; the arm towards the south pavilion lies 45 cm higher and has balustrades in its arches (laser scan)
  for (const [i, x, w, p, q] of [[2, 256.3, 2.33, 237.7, 269.2], [3, 292.8, 2.94, 269.2, 315.3], [4, 328.5, 2.4, 315.3, 342.9], [5, 355.7, 2.04, 342.9, 365.6]]) op('flE' + i, { x, y: 350.4, ax: 'E', w, y0: -.62, y1: 4.3, head: ['basket', .67], kind: 'log', col: true, wide: [X(p), X(q)] })
  op('flN1', { x: 239.8, y: 367.1, ax: 'N', w: 2.15, y0: -.17, y1: 4.3, head: ['basket', .67], kind: 'log', bar: true, wide: [Z(353.4), Z(379.8)] }); op('flN2', { x: 239.8, y: 393.1, ax: 'N', w: 2.26, y0: -.17, y1: 4.3, head: ['basket', .67], kind: 'log', bar: true, wide: [Z(379.8), Z(403.6)] }); op('flE0', { x: 227.2, y: 407, ax: 'E', w: 2.26, y0: -.17, y1: 4.3, head: ['basket', .67], kind: 'log', bar: true, wide: [X(214.8), X(237.5)] }); op('lift1', dr(458.3, 418.7, 'E', .84, 2.2, { liftD: true }))
  // garden walk
  const gA = (id, x, y, ax, w, s) => op(id, { x, y, ax, w, y0: 0, y1: s + w / 2, head: 'round', kind: 'arcade' })
  gA('ga1', 617, 212.8, 'E', 3.05, 3.45); gA('ga2', 655, 212.8, 'E', 3.05, 3.45); gA('gb1', 706.2, 264, 'N', 3.05, 3.45); gA('gb2', 706.2, 303.4, 'N', 3.05, 3.45); gA('gc1', 617, 355, 'E', 3.05, 3.45); gA('gc2', 655, 355, 'E', 3.05, 3.45)
  gA('gd1', 581, 228.6, -135, 2.0, 3.6); gA('gd2', 690.7, 228.6, -45, 2.0, 3.6); gA('gd3', 690.7, 339, 45, 2.0, 3.6); gA('gd4', 581, 339, 135, 2.0, 3.6)
  // half ellipses springing at 3.79, measured in the photographs ext 061 and 307; splays, hoods and corbels: r_wgfront.js
  { const o = { head: ['oval', 1.04], rows: [2.44, 3.62], mull: .19, french: true, reach: 1 }; op('wW1', win(615.2, 388, 'E', 3.37, .02, 4.83, { ...o, cols: 3 })); op('wW2', win(655.4, 388, 'E', 3.37, .02, 4.83, { ...o, cols: 3 })); op('wW3', win(690.07, 388, 'E', 2.17, .02, 4.83, { ...o, cols: 2 })); op('wW0', win(581.7, 400.5, 45, 2.17, .02, 4.83, { ...o, cols: 2, reach: 1.2 })) }
  // library: jib doors on the balcony, on both sides of the chimneypiece
  for (const [k, y] of [['W', 325.2], ['E', 370]]) op('lb' + k, { x: 200.4, y, ax: 'E', w: .68, y0: 3.8, y1: 5.8, head: 'flat', kind: 'door', jib: 'library', reach: .5, name: 'Hidden door' })
  // banquet: tall arched pairs under the gables, small mullioned windows beside them on the Winter Garden side
  for (const [k, y] of [[1, 265.9], [2, 298.9]]) { op('bqwS' + k, win(741.9, y, 'N', 2.3, 7.15, 12.35, { head: 'round', cols: 3, rows: [1.35, 2.7, 4.05] })); op('bqwN' + k, win(865.6, y, 'N', 2.3, 7.15, 12.35, { head: 'round', cols: 3, rows: [1.35, 2.7, 4.05] })) }
  for (const [k, y] of [[3, 230.5], [4, 338], [5, 364]]) op('bqwS' + k, win(741.9, y, 'N', 1.85, 7.6, 9.9, { cols: 3, rows: [1.2] }))
  op('bqS1', arch(741, 265.9, 'N', 2.45, 3.3)); op('bqS2', arch(741, 298.9, 'N', 2.45, 3.3)); op('paBq', dr(853.5, 175.6, 'E', 1.06, 2.75)); op('bqBi', dr(754.7, 389.4, 'E', 1.06, 2.75)); op('bqPa', dr(854.2, 389.2, 'E', 1.06, 2.75))
  // billiard
  op('nkLob', arch(724, 390.8, 'E', 2.3, 2.9, { head: 'flat' })); op('nkE', win(723.7, 459.4, 'E', 2.2, .75, 4.83, { head: ['oval', 1.04], cols: 2, rows: [1.71, 2.89], mull: .19 })); /* the south window is a glazed door to the terrace with a fixed light beside it (ext 306) */ op('nkS', win(706.6, 423.8, 'N', 2.17, .02, 4.83, { head: ['oval', 1.04], cols: 2, rows: [2.44, 3.62], mull: .19, french: [1], reach: 1 }))
  op('biNk', arch(741, 426.5, 'N', 6.4, 4.7, { head: 'flat' })); op('biPa', dr(838.9, 406.8, 'N', 1.02, 2.31, { jib: 'billiard', name: 'Hidden door' })); op('biSm', dr(838.9, 469, 'N', 1.02, 2.31, { jib: 'billiard', name: 'Hidden door' }))
  op('biE', win(791.2, 492.5, 'E', 3.37, .75, 4.83, { head: ['oval', 1.04], cols: 3, rows: [1.71, 2.89], mull: .19 })) /* same arch as the Winter Garden's (ext 061, 305) */
  // bachelors' wing
  op('paSm', dr(853.6, 422, 'E', 1.0, 2.4)); op('paGu', dr(921.7, 422, 'E', .98, 2.4)); op('smGu', dr(896.5, 468.4, 'N', 1.02, 2.4)); op('smW', win(875.6, 481.5, 'E', 1.68, .78, 3.56, { cols: 2, rows: [1.74] })); op('guW', win(910.6, 481.5, 'E', 1.68, .78, 3.56, { cols: 2, rows: [1.74] }))
  op('scPa', dr(877.8, 387.3, 'E', 1.0, 2.4)); op('paBh', arch(943.9, 406.3, 'N', 2.2, 2.2, { head: ['seg', .4] })); op('bhW', win(980.3, 387.3, 'E', 1.7, .85, 3.6, { cols: 2, rows: [1.8] })); op('bhTl', dr(1019.4, 406.3, 'N', 1.3, 2.5)); op('bhVe', dr(981.1, 460.4, 'E', 1.66, 2.8, { pair: true }))
  op('tlTo', dr(1028.4, 422, 'E', .8, 2.1)); op('tlOf', dr(1041, 398.6, 'N', .95, 2.4)); op('ofW1', win(1056.6, 387.3, 'E', 1.6, .85, 3.6, { cols: 2, rows: [1.8] })); op('ofW2', win(1099.8, 387.3, 'E', 1.55, .85, 3.6, { cols: 2, rows: [1.8] }))
  op('bvS', win(946, 505.8, 'N', 1.68, .78, 3.56, { cols: 2, rows: [1.74] })); op('bvN', win(1018, 505.8, 'N', 1.68, .78, 3.56, { cols: 2, rows: [1.74], reach: 2 })); op('bvPo', arch(981.6, 530.9, 'E', 4.4, 2.75, { fl: -.95, head: ['basket', 1.45] }))
  /* splayed arches: r_porch.js */ op('poS', arch(935.3, 566.5, 'N', 3.4, 2.83, { fl: -1.1, kind: 'log' })); op('poN', arch(1025.7, 566.5, 'N', 3.4, 2.83, { fl: -1.1, kind: 'log' })); op('poE', arch(981.75, 601.5, 'E', 3.64, 2.83, { fl: -1.1, kind: 'log' }))
  // service wing
  op('pwP1', dr(825.1, 154.2, 'E', .82, 2.2)); op('pwP2', dr(872, 154.2, 'E', .82, 2.2)); op('pwSt', dr(912.5, 155, 'E', .84, 2.2)); op('pwNr', dr(934.1, 164.6, 'N', .82, 2.2)); op('paStr', dr(889.3, 124.7, 'N', .9, 2.2)); op('nrAB', dr(945.4, 141.1, 'E', .84, 2.2)); op('pwSc', dr(877.5, 178.3, 'E', .94, 2.3))
  op('pnW', win(843.9, 105.2, 'E', 2.0, .85, 4.7, { cols: 2, rows: [1.9], head: ['oval', 1.0] })); op('stW', win(903, 105.2, 'E', 1.8, 1.0, 3.7, { cols: 2, rows: [1.75] })); op('nrW', win(961.9, 105.2, 'E', 1.95, 1.0, 3.7, { cols: 2, rows: [1.75] })); op('nrE', win(923, 177.6, 'E', .1, 0, .1, { skip: true })); op('nbN', win(997, 161.5, 'N', .7, 1.2, 3.2, { cols: 1 }))
  for (const [i, y] of [[1, 248.2], [2, 282.4], [3, 316.6]]) op('scN' + i, win(890.6, y, 'N', .75, 1.0, 3.0, { cols: 1, rows: [1.4] }))
}

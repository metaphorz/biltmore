// r_stair.js : the grand staircase tower (its steps in kit/gstair.js, the domed room at the top in kit/gdome.js) and the basement stair below it
import { DHS, stairHall } from './r_b1.js'
import { V, M4, TAU, at } from '../kit/geo.js'
import { M } from '../kit/mats.js'
import * as A from '../kit/arch.js'
import * as T from '../kit/stairs.js'
import * as LK from '../kit/lamps.js'
import { trim, plateC, PR, mt } from '../kit/finish.js'
import { flights } from '../kit/gstair.js'
import { dome } from '../kit/gdome.js'
import { ledges } from './r_front.js'
import { pic } from '../kit/decor.js'
import { pine, LEAF } from '../kit/plants.js'
const { X, Z } = A, nn = (film, browser) => process.env.FILM ? film : browser
export default (H, R) => {
  R('stair', { ev: .84, like: 'stoneHall', wall: 'limeS', lm: 5, floor: 'flag', win: { wood: 'oakRd', stone: 'limeP', bars: [3, .3], fw: .07 }, ceil: () => {}, more: grand })
R('b_stair', { ...DHS, ceil: r => plateC(r, r.y1, ['ceil', 0xf4e8cc], { dens: 2, poly: [[382.8, 333.2], [402, 333.2], [402, 353.6], [430.4, 353.6], [430.4, 360.4], [462.4, 360.4], [462.4, 414.3], [411, 414.3], [382.8, 390]].map(p => [X(p[0]), Z(p[1])]) }), more: (H, r) => { below(H, r); stairHall(H, r) } })
}
function grand (H, r) {
  const z = r.z; flights(H, r); ledges(H, r); dome(H, r); furnish(H, r)
  // basement stair in the opening
  shaft(H, H.rooms.get('b_stair')); H.hole('b_stair', 'stair', [402, 333.4, 432, 353.6], -1.35, 0)
}
// after photographs 198, 205 and 214: three young Norfolk pines in one dark urn under the first flight, a small tapestry in a black frame on cords above the first landing
function furnish (H, r) {
  const g = r.g, z = r.z; g.chart = -1; g.tint = 0xffffff
  { const P = pic(H, 'tap_stair', 'linen'), W = .71, D = .58, f = .112, w = W - f + .006, h = D - f + .006, hook = 1.94, u = Math.PI / 2; g.push(at(X(382) + .003, 4.36, Z(344), u))
    g.mat = P ? P.mat : M.linen; g.grid(5, 4, (a, b) => [(2 * a - 1) * w, (2 * b - 1) * h, .02], { uvf: (a, b) => [a, b] })
    g.mat = M.ebony; g.sweepF([[0, 0], [0, .034], [.007, .044], [.02, .049], [.034, .045], [.043, .034], [.058, .029], [.084, .029], [.09, .035], [.1, .036], [.108, .03], [.112, .016]], A.frames2([[-W, -D], [W, -D], [W, D], [-W, D]], true, (x, y) => [x, y, 0], (x, y) => [x, y, 0], [0, 0, 1], 1, 20), { closed: true, crease: 34 })
    g.mat = M.canvasG; g.tint = 0x6a4c38; for (const s of [-1, 1]) g.tube([[s * .54, D - .01, .012], [s * .27, (D + hook) / 2, .016], [0, hook, .024]], .0036, 5, {}); g.mat = M.brass; g.tint = 0xffffff; g.ellipsoid(0, hook, .022, .012, .016, .018, 10, 8); g.pop() }
  { const urn = H.lib.get('stairurn', g => { g.mat = 0xff00; g.bx(-.185, 0, -.185, .185, .072, .185, .006); const F = nn(40, 18)
      g.lathe([[0, .07], [.163, .07], [.172, .084], [.174, .10], [.166, .118], [.152, .128], [.148, .134], [.132, .146], [.117, .164], [.109, .176], [.114, .181], [.118, .19], [.115, .199], [.106, .204], [.112, .222], [.135, .258], [.160, .305], [.182, .365], [.198, .435], [.207, .505], [.212, .57], [.214, .60], [.221, .606], [.221, .618], [.216, .622], [.217, .642], [.226, .650], [.240, .660], [.247, .674], [.246, .690], [.238, .699], [.224, .697], [.216, .684]], F, { crease: 30 })
      const ball = (a, y, r, w, h, d) => { g.push(M4.mul(M4.ry(-a), M4.t(r, y, 0))); g.ellipsoid(0, 0, 0, d, h, w, nn(9, 6), nn(7, 5)); g.pop() }, rnd = i => { const q = Math.sin(i * 127.1 + 3.7) * 43758.5453; return q - Math.floor(q) }
      for (let k = 0; k < 4; k++) { const a = TAU * k / 4 + .5; g.push(M4.mul(M4.ry(-a), M4.mul(M4.t(.222, .648, 0), M4.rz(-Math.PI / 2)))); g.lathe([[0, .022], [.012, .021], [.016, .014], [.018, .02], [.026, .019], [.030, .010], [.031, 0]], 16, { crease: 40 }); g.pop()
        const N = nn(26, 12); for (let i = 0; i <= N; i++) { const t = i / N, s = Math.sin(Math.PI * t); for (let j = 0; j < 3; j++) { const q = rnd(k * 101 + i * 7 + j), b = a + TAU / 4 * t + (q - .5) * .06; ball(b, .615 - .105 * s + (rnd(i * 13 + j * 5 + k) - .5) * .05 * (.4 + s), .212 + .012 * s + .012 * rnd(i + j * 31), .016 + .010 * q, .013 + .010 * s, .012 + .010 * s) } }
        for (let i = 0; i < nn(20, 9); i++) { const t = i / nn(20, 9), q = rnd(k * 57 + i * 3); ball(a + (q - .5) * .16 * (1 - t * .5), .60 - .15 * t, .208 + .010 * (1 - t), .013, .022, .014) } }
      g.mat = 0xff01; g.lathe([[.219, .676], [.17, .702], [.1, .712], [0, .714]].reverse().map(q => q), nn(28, 14), { inner: true, crease: 60 }); for (let i = 0; i < nn(90, 26); i++) { const q = rnd(i * 3 + 1), a = TAU * rnd(i * 5 + 2), k = .205 * Math.sqrt(q); g.ellipsoid(k * Math.cos(a), .70 + .012 * (1 - q), k * Math.sin(a), .022, .010 + .008 * rnd(i), .022, 6, 4) }
      return { foot: null } })
    const x = X(413.4), y = Z(361.4); H.put(z, urn, at(x, 0, y, .62), [[M.lead, 0x555c62], [M.soil, 0x8c8a48]], { solid: false })
    for (const [dx, dz, h, l, s, a, tx, tz] of [[.02, -.02, 2.12, .54, 3, .4, .012, -.01], [-.08, .06, 1.72, .5, 7, 1.7, -.05, .035], [.07, .07, 1.42, .46, 12, 2.9, .06, .05]]) H.put(z, pine(H, h, l, s), M4.mul(at(x + dx, .69, y + dz, a), M4.mul(M4.rx(tz), M4.rz(-tx))), [[M.leafC, 0xe4f4c8], ...LEAF(0xffffff).slice(1)], { solid: false })
    z.block.push({ c: [[x - .3, y - .3], [x + .3, y - .3], [x + .3, y + .3], [x - .3, y + .3]], y0: 0, y1: 2.6 }) }
  g.chart = -1; g.tint = 0xffffff }
function shaft (H, r) {
  const g = r.g, z = r.z, a = X(402), b = X(432), w = Z(333.4), e = Z(353.6), m = Z(343.4), y0 = -4.95, s = 4.95 / 30
  // lining of the opening between the two storeys
  g.mat = M.plasterT; g.tint = 0xe8dcb8; for (const [p, q] of [[[a, e], [a, w]], [[b, w], [b, e]], [[a, w], [b, w]], [[b, e], [a, e]]]) { g.chart = g.newChart(3, 1.4, 1); g.quad([p[0], -1.36, p[1]], [q[0], -1.36, q[1]], [q[0], 0, q[1]], [p[0], 0, p[1]]) } g.chart = -1; g.tint = 0xffffff
  const st = (x0, x1, za, zb, n) => t => [[x0 + (x1 - x0) * t / n, x1 < x0 ? zb : za], [x0 + (x1 - x0) * t / n, x1 < x0 ? za : zb]], o = { tread: 'oakDk', riser: 'oakDk', soffit: ['plasterT', 0xe8dcb8], thick: .24, go: .25, nu: 3 }
  const l1 = y0 + 11 * s, l2 = l1 + 9 * s, xl = X(393.2), f1 = st(X(423), a, w, m - .05, 10), f2 = st(a, X(423), m + .05, e, 8), f3 = st(X(423), a, w, m - .05, 9)
  T.flight(H, z, f1, 10, y0, l1, { ...o, string: ['wood', 'wood'] }); T.flight(H, z, f2, 8, l1, l2, { ...o, toe: .24, string: ['wood', 'wood'] }); T.flight(H, z, f3, 9, l2, 0, { ...o, toe: .24, string: ['wood', null] })
  T.slab(H, z, [[xl, w], [a, w], [a, e], [xl, e]], l1, { h: .24, mat: 'oakDk', under: ['plasterT', 0xe8dcb8] }); T.slab(H, z, [[X(423), w], [b, w], [b, e], [X(423), e]], l2, { h: .24, mat: 'oakDk', under: ['plasterT', 0xe8dcb8] })
  // back wall of the lower landing
  g.mat = M.plasterT; g.tint = 0xe8dcb8; g.chart = g.newChart(3, 3.4, 1); g.quad([xl, l1, e], [xl, l1, w], [xl, -1.35, w], [xl, -1.35, e]); g.chart = -1; g.tint = 0xffffff
  { const c0 = X(404.6), blk = (xa, xb, za, zb, ya, yb) => z.block.push({ c: [[xa, za], [xb, za], [xb, zb], [xa, zb]], y0: ya, y1: yb, k: 'under' }), top1 = x => y0 + s * (1 + 10 * (X(423) - x) / (X(423) - a)) - .02, th = .27
    blk(xl, a, w, e, y0, l1 - .05); blk(a, c0, m, e, y0, l1 - .05); for (let k = 2; k <= 10; k++) { const d = (X(423) - a) / 10; blk(X(423) - k * d, X(423) - (k - 1) * d, w, m - .04, y0, y0 + s * k - .08) }
    blk(b, b + .1, w, e, -1.3, -.03); blk(a + .3, b, w - .1, w, -1.3, -.03); blk(a + .3, b, e, e + .1, -1.3, -.03)
    g.mat = M.plasterT; g.tint = 0xe8dcb8; g.uvs = 1; const zm = m - .055, N = 8; for (let i = 0; i < N; i++) { const xa = a + (X(423) - a) * i / N, xb = a + (X(423) - a) * (i + 1) / N, ya = Math.max(y0 + .01, top1(xa) - th), yb = Math.max(y0 + .01, top1(xb) - th); g.quad([xa, y0, zm], [xb, y0, zm], [xb, yb, zm], [xa, ya, zm]); g.quad([xb, y0, w], [xa, y0, w], [xa, ya, w], [xb, yb, w]) }
    const ys = l1 + s * (1 + 8 * (c0 - a) / (X(423) - a)) - .24 - s; g.quad([c0, y0, e], [c0, y0, zm], [c0, ys, zm], [c0, ys, e]); g.quad([xl, y0, e], [c0, y0, e], [c0, ys, e], [xl, l1 - .24, e]); g.quad([xl - .02, y0, w], [xl - .02, y0, e], [xl - .02, -1.35, e], [xl - .02, -1.35, w]); g.quad([xl - .02, y0, e], [xl, y0, e], [xl, -1.35, e], [xl - .02, -1.35, e]); g.mat = M.oakDk; g.bx(xl - .02, l1 - .27, e - .03, a + .02, l1 + .012, e + .02, .006); g.bx(c0, y0, Z(345.6), c0 + .03, y0 + 1.42, Z(351.6), .008, 's'); g.mat = M.brass; g.ellipsoid(c0 + .06, y0 + .8, Z(346.3), .025, .025, .025, 8, 6); g.tint = 0xffffff }
  const rl = (p, q, n, ya, yb, zz) => T.rail(H, z, [[p, ya + s + .06, zz], [q, yb + .06, zz]], { h: .86, w: .5, kind: 'ess', post: 9, hand: 'oakDk' }); rl(X(423), a, 10, y0, l1, m - .06); rl(a, X(423), 8, l1, l2, m + .06); rl(X(423), a, 9, l2, 0, m - .06); rl(a, X(423), 8, l1, l2, e - .06); T.rail(H, z, [[xl + .03, l1 + .06, e - .06], [a, l1 + .06, e - .06]], { h: .86, w: .5, kind: 'ess', post: 9, hand: 'oakDk' }); T.rail(H, z, [[X(423), l2 + .06, e - .06], [X(430.3), l2 + .06, e - .06]], { h: .86, w: .5, kind: 'ess', post: 9, hand: 'oakDk' })
  // edges between the two storeys
  g.mat = M.oakDk; g.bx(X(423) - .02, l2 - .27, e - .03, b, l2 + .012, e + .02, .006); g.bx(a, -.1, Z(353.1), b, 0, e + .01, .01); g.bx(X(430.2), -1.37, w, b + .01, -1.33, e, 0)
  T.rail(H, z, [[a - .04, .0, m], [a - .04, .0, e - .05]], { h: .9, w: .5, kind: 'ess', post: 9, hand: 'oakDk' })
  H.put(z, LK.pendant(H, { kind: 'globe', drop: .3, r: .1, i: 6 }), at(X(397.5), 2.0, Z(343.6)), LK.BRASS(), { solid: false })
}
function below (H, r) { for (const [x, y] of [[440, 387], [398, 374]]) H.put(r.z, LK.pendant(H, { kind: 'globe', drop: .5, r: .13, i: 9 }), at(X(x), r.y1, Z(y)), LK.BRASS(), { solid: false }) }

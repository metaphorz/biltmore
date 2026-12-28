// forecourt.js : the edge of the front terrace after ext 061, 014, 094 and the scan: three flights of two steps between stone blocks, the marble lions, iron posts and chains
import { M4, at } from '../kit/geo.js'
import { M } from '../kit/mats.js'
import { X, Z } from '../kit/arch.js'
import { lionL, LION, pedestalL, PEDL } from '../kit/lion.js'
const T = -.65, F = -1.1, Z0 = 26.5, ZB = 27.42
export function forecourt (H, { g, ez, lz }) {
  // [first px, last px, breadth of the blocks (px), lions]
  for (const [a, b, w, lions] of [[471.7, 559.4, 9.6, 1], [775.6, 808.9, 5.4, 0], [140.5, 170.2, 5.2, 0]]) {
    const x0 = X(a), x1 = X(b), W = w * .1088
    for (let i = 1; i < 3; i++) { const y = T - .15 * i, z = Z0 + .31 * i; g.mat = M.limeXP; g.tint = 0xe6e0d6; g.bx(x0 - .03, y - .07, Z0 - .02, x1 + .03, y, z + .022, .012, 'b'); g.mat = M.limeXO; g.tint = 0xffffff; g.bx(x0 - .03, F - .15, Z0 - .02, x1 + .03, y - .07, z, 0, 'bt') }
    lz.walk.push({ ramp: true, poly: [[x0, Z0], [x0, Z0 + .74], [x1, Z0 + .74], [x1, Z0]], plane: [[x0, T, Z0], [x1, T, Z0], [x0, F, Z0 + .74]], y: F, holes: [], id: 'step' })
    for (const s of [0, 1]) {
      const l = s ? x1 : x0 - W, r = l + W, m = (l + r) / 2, zs = Z0 - .42, L = Math.hypot(ZB - zs, .078)
      g.push(M4.mul(M4.t(0, T + .026, zs), M4.rx(Math.asin(.078 / L)))); g.mat = M.limeXP; g.tint = 0xe6e0d6; g.bx(l, -.075, 0, r, 0, L, .02, 'b'); g.pop(); g.mat = M.limeXO; g.tint = 0xffffff; g.bx(l + .03, F - .2, Z0 - .02, r - .03, T - .1, ZB - .035, 0, 'bt'); lz.block.push({ c: [[l, Z0], [r, Z0], [r, ZB], [l, ZB]], y0: F - .2, y1: T - .04 })
      if (!lions) continue
      const cz = 26.55; H.put(ez, pedestalL(H), at(m, T - .055, cz, 0), PEDL, { solid: false }); H.put(ez, s ? lionL(H, 'n', -.62) : lionL(H, 's', .34), at(m, T + .415, cz + .05, 0), LION, { solid: false }); ez.block.push({ c: [[m - .41, cz - .685], [m + .41, cz - .685], [m + .41, cz + .685], [m - .41, cz + .685]], y0: F - .2, y1: 1.4 })
    }
  }
  // square iron posts on the drive close to the edge of the terrace, 2.66 m apart, a slack chain between them
  const post = H.lib.get('postF', h => { h.mat = M.iron; h.bx(-.026, 0, -.026, .026, 1.47, .026, .003, 'b'); h.bx(-.034, 1.47, -.034, .034, 1.505, .034, .008); h.cyl(0, 1.505, 0, 1.53, .016, .014, 8, false); h.ellipsoid(0, 1.556, 0, .032, .032, .032, 10, 7); h.bx(-.08, 0, -.08, .08, .014, .08, 0, 'b'); h.mat = M.ironK; h.bx(-.045, .385, -.12, .045, .455, .03, 0, ''); return { foot: null } })
  const chain = H.lib.get('chainF', h => { h.mat = M.iron; h.tube(Array.from({ length: 11 }, (_, i) => [2.66 * i / 10, 1.08 + .4 * (i / 5 - 1) ** 2, 0]), .013, 4, {}); return { foot: null } })
  const run = P => P.forEach((p, i) => { H.put(ez, post, at(X(p), F, Z0 + .13, 0), null, { solid: false }); if (i + 1 < P.length) H.put(ez, chain, M4.mul(M4.t(X(p), F, Z0 + .13), M4.s((X(P[i + 1]) - X(p)) / 2.66, 1, 1)), null, { solid: false }) })
  run([190.3, 214.8, 239.2, 263.7, 288.2, 312.7, 337.2, 361.6, 385.9, 410.3, 434.7, 457.5]); run([572.7, 597, 621.4, 645.9, 670.4, 694.8, 719.4, 743.9, 768.4]); run([817.6, 839.3, 862.7, 886, 909.4]); run([103.5, 131.5])
}

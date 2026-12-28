// lion.js : the two seated marble lions beside the front door after the close-ups ext 014 and 094; front = +z, foot of the plinth at y 0, 1.67 m high
import { M } from './mats.js'
import * as SC from './sculpt.js'
const { S, net, rot } = SC, U = SC.smin, { ell: E, cap: C, box: B } = S
const mir = p => [Math.abs(p[0]), p[1], p[2]], h1 = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s) }, ss = (a, b, v) => { v = Math.min(1, Math.max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v) }
// one layer of carved locks: s across, t along the fall (metres), w breadth and L length of a lock; 0 in the grooves, 1 on the crest near the tip
const layer = (s, t, w, L, q) => { const a = (s + .34 * w * Math.sin(t * 5.1 / L + q)) / w, i = Math.floor(a), r = h1(i * 3.1 + q), n = t / L + r, v = n - Math.floor(n), u = a - i - .5 + .16 * Math.sin(v * 6.3 + i * 2.1) * v, b = .53 - .36 * v * v * v, c = 1 - (u / b) * (u / b); return c <= 0 ? 0 : Math.sqrt(c) * (.4 + .6 * v) * (v > .88 ? (1 - v) / .12 : 1) * (1 - .22 * Math.abs(Math.sin((u / b) * 4.7))) }
const locks = (s, t, w, L, q = 0) => Math.max(layer(s, t, w, L, q), .7 * layer(s + w * .5, t + L * .45, w, L, q + 9.3))
const HEAD = [0, 1.345, .1]
const lion = turn => q => {
  const p = mir(q)
  let d = U(C(p, [0, .96, .0], [0, .5, -.34], .19, .2), E(p, [0, .88, .12], [.2, .3, .19]), .1)
  d = U(d, E(rot(p, [.19, .37, -.27], 0, .25), [.185, .37, -.27], [.1, .235, .255]), .05); d = U(d, C(p, [.215, .2, -.36], [.226, .185, .0], .062, .05), .035)
  // hind paws, forelegs with their paws and toes
  const paw = (x, z, k) => { let e = E(p, [x, .13 + .05 * k, z - .055 * k], [.078 * k, .07 * k, .1 * k]); for (const [o, f] of [[-.056, -.014], [-.02, .004], [.02, .004], [.056, -.014]]) e = U(e, E(p, [x + o * k, .13 + .042 * k, z + (.024 + f) * k], [.0235 * k, .047 * k, .056 * k]), .009 * k); return e }
  d = U(d, paw(.225, .085, .86), .03)
  let l = U(C(p, [.172, .22, .33], [.17, .52, .3], .064, .072), C(p, [.17, .52, .3], [.158, .88, .2], .078, .118), .05); l = U(l, E(p, [.168, .55, .275], [.066, .11, .085]), .04); l = U(l, paw(.17, .405, 1), .04); d = U(d, l, .035)
  d = U(d, B(p, [0, .42, -.02], [.075, .3, .1], .05), .09)
  d = Math.min(d, S.path(q, [[.08, .17, -.52], [.24, .17, -.53], [.3, .172, -.36], [.292, .176, -.14]], t => .03 + (t > .8 ? .017 : 0), .02))
  // mane on neck, shoulders and chest: locks falling down
  let m = U(C(q, [0, 1.24, -.04], [0, .98, .03], .215, .235), C(q, [0, 1.05, .15], [0, .66, .235], .165, .062), .09); m = U(m, C(q, [0, 1.28, -.12], [0, .86, -.24], .17, .12), .08); m = U(m, C(p, [.1, 1.1, .1], [.155, .86, .14], .15, .085), .06)
  const an = Math.atan2(q[0], q[2] + .06), s = an * .235 + (q[1] - 1.1) * q[0] * -.35, hn = locks(s, 1.6 - q[1], .068, .235, 1)
  m -= .046 * hn * ss(.56, .74, q[1]) - .017
  // head, turned and looking slightly down
  const h = rot(rot(q, HEAD, 1, turn), HEAD, 0, .2); h[1] -= HEAD[1]; h[2] -= HEAD[2]; const f = mir(h)
  let k = E(h, [0, .035, -.05], [.243, .262, .215]); k = U(k, C(f, [.1, .02, -.03], [.15, -.19, -.05], .12, .11), .06)
  const R = Math.hypot(h[0], h[1] + .02, h[2]) || 1, th = Math.acos(Math.max(-1, Math.min(1, h[2] / R))), ph = Math.atan2(h[0], h[1] + .02), hh = locks(ph * .19, th * .25 + .05, .074, .15, 4)
  k = SC.smax(k, -E(h, [0, -.075, .235], [.142, .2, .19]), .035); k -= (.047 + .02 * ss(.35, .9, Math.cos(ph))) * hh * ss(.42, .72, th) - .016
  m = U(m, k, .025)
  // face
  let c = E(f, [0, .0, .03], [.142, .155, .15]); c = U(c, E(f, [.088, -.055, .1], [.058, .1, .085]), .05); c = U(c, B(rot(h, [0, -.03, .17], 0, .42), [0, -.045, .19], [.07, .06, .112], .04), .045)
  c = U(c, E(f, [.046, -.126, .25], [.053, .052, .066]), .035); c = U(c, E(f, [0, -.196, .218], [.062, .04, .062]), .025); c = U(c, B(rot(h, [0, .0, .16], 0, .42), [0, .012, .19], [.034, .02, .11], .018), .025)
  c = U(c, E(f, [.058, .062, .155], [.062, .026, .036]), .022); c = U(c, E(f, [0, -.088, .306], [.05, .032, .03]), .016); c = SC.smax(c, -E(f, [.063, .022, .172], [.034, .02, .022]), .012); c = Math.min(c, E(f, [.06, .022, .152], [.027, .02, .02]))
  c = SC.smax(c, -E(f, [.027, -.102, .333], [.011, .012, .018]), .006); c = SC.smax(c, -B(f, [.0, -.166 + f[0] * f[0] * 4, .3], [.088, .006, .085], .005), .012); c = SC.smax(c, -S.sph(f, [.083, -.142, .235], .009), .008); c = SC.smax(c, -B(f, [0, -.13, .33], [.0025, .03, .02], .002), .005)
  d = U(U(d, m, .03), c, .014)
  return Math.min(d, B(q, [0, .065, -.05], [.283, .065, .56], .007))
}
// red Verona marble bleached where the rain runs: chest, foreheads, front of the legs
const tint = (p, N) => { const n = .5 + .5 * Math.sin(p[0] * 21 + 3 * Math.sin(p[1] * 9 + 1.7) + 2 * Math.sin(p[2] * 13)), u = .5 + .5 * Math.sin(p[1] * 31 + 2.4 * Math.sin(p[0] * 17) + p[2] * 11), chest = ss(.16, .05, Math.abs(p[0])) * ss(.6, .7, p[1]) * ss(1.2, 1.0, p[1]), leg = ss(.7, .5, p[1]) * ss(.16, .22, p[1]) * ss(.05, .5, N[2]) * ss(.09, .13, Math.abs(p[0])), w = Math.min(1, (chest + .8 * leg + .45 * ss(.1, 1, N[1]) + .12) * (.4 + .8 * n * u + .3 * n)), c = [.86 + .14 * w, .68 + .29 * w, .58 + .36 * w].map(v => Math.round(255 * Math.min(1, v))); return c[0] << 16 | c[1] << 8 | c[2] }
const mk = (H, key, turn, s) => H.lib.get('lion|' + key + '|' + s, g => { g.mat = 0xff00; net(g, lion(turn), [-.36, -.02, -.66], [.36, 1.74, .56], s, { tint }); return { foot: [-.29, -.61, .29, .51], lod: s < .03 ? [mk(H, key, turn, .045), 26] : undefined } })
export const lionL = (H, key, turn, s = .0155) => { mk(H, key, turn, .045); return mk(H, key, turn, s) }
export const LION = [[M.marbleL, 0xffffff]]
// moulded white pedestal under the lions: foot at y 0, .47 m high, slots stone and carved band
const PRO = [[.095, 0], [.095, .102], [.085, .112], [.074, .112], [.074, .128], [.068, .134], [.062, .15], [.046, .17], [.03, .194], [.021, .218], [.018, .232], [.026, .236], [.026, .246], [.004, .252], [0, .262], [0, .348], [.004, .356], [.012, .36], [.012, .368], [.022, .374], [.034, .388], [.04, .404], [.04, .432], [.034, .444], [.03, .47]]
export const pedestalL = H => H.lib.get('lionped', g => {
  const hx = .315, hz = .59, K = [[-1, 1], [1, 1], [1, -1], [-1, -1]], c = (i, d, y) => [K[i][0] * (hx + d), y, K[i][1] * (hz + d)]
  for (let j = 0; j + 1 < PRO.length; j++) for (let i = 0; i < 4; i++) { const [a, y0] = PRO[j], [b, y1] = PRO[j + 1], k = (i + 1) % 4, w = 2 * (i % 2 ? hz : hx), n = i % 2 ? 6 : 3; g.mat = j === 14 ? 0xff01 : 0xff00; const P = [c(i, a, y0), c(k, a, y0), c(k, b, y1), c(i, b, y1)], L = (p, q, t) => p.map((v, m) => v + (q[m] - v) * t); for (let s = 0; s < n; s++) g.quad(L(P[0], P[1], s / n), L(P[0], P[1], (s + 1) / n), L(P[3], P[2], (s + 1) / n), L(P[3], P[2], s / n), [[w * s / n * 2.6, .02], [w * (s + 1) / n * 2.6, .02], [w * (s + 1) / n * 2.6, .245], [w * s / n * 2.6, .245]]) }
  g.mat = 0xff00; const t = PRO[PRO.length - 1]; g.quad(c(0, t[0], t[1]), c(1, t[0], t[1]), c(2, t[0], t[1]), c(3, t[0], t[1])); return { foot: null }
})
export const PEDL = [[M.white, 0xf4f2ec], [M.whiteCarv, 0xe8e6df]]

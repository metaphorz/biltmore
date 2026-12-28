// copper.js : the copper on the roofs. Ridge crests, ridge caps, tower crowns, hip bands. Sizes measured in the laser scan and in the large front photograph
import { V, M4, TAU, arc, bez } from './geo.js'
import { M } from './mats.js'
import { X, Z } from './arch.js'
import * as ST from './stone.js'

// frame along a plan line a-b (metres) at height y: x = along, y = up, z = the side to the left of a->b seen from above with x to the right and z down (viewer in front of +z sees a on the left)
export function frame (a, b, y) { const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), u = [dx / l, dz / l]; return { F: [u[0], 0, u[1], 0, 1, 0, -u[1], 0, u[0], a[0], y, a[1]], l } }
// lofted hollow box standing on the line x 0..l. levels [half width, height, embossed, how far the ends stand beyond the line (default: half width)]
export function loft (g, l, L, o = {}) {
  const N = Math.max(1, Math.round(l / (o.step || 1.3))), t = o.tint ?? 0xffffff, hs = L.filter(v => v[2]).map(v => v[1]), i0 = L.findIndex(v => v[2]), ha = i0 > 0 ? L[i0 - 1][1] : 0, hb = hs.length ? hs[hs.length - 1] : 1
  for (let i = 0; i + 1 < L.length; i++) {
    const [w0, h0, , e0 = w0] = L[i], [w1, h1, em, e1 = w1] = L[i + 1]; if (Math.abs(w0 - w1) + Math.abs(h0 - h1) < 1e-5) continue; g.mat = em ? o.rib ? M.verdiCrst : M.verdiCarv : M.verdi; g.tint = t
    const v = o.rib ? h => .012 + .976 * (h - ha) / (hb - ha) : h => (h - ha) / (hb - ha) * .7, U = o.rib ? s => s / (2 * o.rib) : s => s / 1.17 * .7, q = (a, b, c, d, s0, s1) => em ? g.quad(a, b, c, d, [[U(s0), v(h0)], [U(s1), v(h0)], [U(s1), v(h1)], [U(s0), v(h1)]]) : g.quad(a, b, c, d)
    for (let j = 0; j < N; j++) { const s = (e, k) => -e + (l + 2 * e) * k / N, a = s(e0, j), b = s(e0, j + 1), c = s(e1, j + 1), d = s(e1, j); q([a, h0, w0], [b, h0, w0], [c, h1, w1], [d, h1, w1], a, b); o.rib ? q([b, h0, -w0], [a, h0, -w0], [d, h1, -w1], [c, h1, -w1], -b, -a) : q([b, h0, -w0], [a, h0, -w0], [d, h1, -w1], [c, h1, -w1], b + 7.3, a + 7.3) }
    if (o.ends !== false) { q([l + e0, h0, w0], [l + e0, h0, -w0], [l + e1, h1, -w1], [l + e1, h1, w1], 0, w0 * 2); q([-e0, h0, -w0], [-e0, h0, w0], [-e1, h1, w1], [-e1, h1, -w1], 3, 3 + w0 * 2) }
  }
  g.tint = 0xffffff
}
// heights count from the underside of the flat shelf, which lies about 25 cm above the line where the two slate slopes meet
const CREST = [[.26, -.06], [.3, -.02], [.335, 0], [.335, .05], [.27, .065], [.215, .14, 1], [.175, .27, 1], [.15, .45, 1], [.14, .66, 1], [.14, .79, 1], [.17, .83], [.17, .89], [.11, .9], [.11, .975], [.15, .985], [.17, 1.03], [.15, 1.075], [.1, 1.085], [.1, 1.1], [.135, 1.115], [.135, 1.155], [.07, 1.19], [0, 1.2]]
const CAP = [[.4, -.06], [.52, -.02], [.535, 0], [.535, .045], [.46, .055], [.39, .16], [.31, .36], [.245, .56], [.21, .69], [.245, .71], [.245, .76], [.17, .78], [.16, .85], [.16, .89], [.1, .93], [0, .945]]
const ROLL = [[.3, -.42], [.31, -.38], [.12, -.02], [.09, .04], [.05, .075], [0, .085]]
const rib = H => H.lib.get('crestRib', g => { g.mat = 0xff01; for (const s of [-1, 1]) { g.tube([[0, .05, s * .285], [0, .14, s * .23], [0, .27, s * .187], [0, .45, s * .162], [0, .66, s * .15], [0, .84, s * .165]], t => .034 - .008 * t, 5, { ex: 1.3 }); for (const [x, r] of [[-.2, .034], [0, .04], [.2, .034]]) g.ellipsoid(x, .937, s * .128, r, .036, r, 7, 5); g.bx(-.03, .975, Math.min(s * .12, s * .182), .03, 1.085, Math.max(s * .12, s * .182), .01) } return { foot: null, lod: null } })
const tip = H => H.lib.get('crestTip', g => { g.mat = 0xff01; ST.finialG(g, 0, 0, 0, 1.15); return { foot: null } })
export function ridge (H, z, r, roofAt) {
  const a = [X(r.a[0]), Z(r.a[1])], b = [X(r.b[0]), Z(r.b[1])], g = z.g, k = r.k || 'crest', { F, l } = frame(a, b, r.y), sl = ST.STONE()
  const nr = Math.max(1, Math.round(l / (r.rib || .908))); g.chart = -1; g.push(F); loft(g, l, k === 'crest' ? CREST : k === 'cap' ? CAP : ROLL, { rib: k === 'crest' ? l / nr : 0 })
  // the topmost courses of slates rise more steeply to the lip of the crest (photograph 061)
  if (k === 'crest' && roofAt) {
    const W = .8, w = .3, m = V.lerp([a[0], 0, a[1]], [b[0], 0, b[1]], .5), n = [F[6], F[8]], yf = s => { let y = -99; for (const t of [.5, .25, .75, .1, .9]) { const p = V.lerp([a[0], 0, a[1]], [b[0], 0, b[1]], t); y = Math.max(y, roofAt(p[0] + n[0] * W * s, p[2] + n[1] * W * s)) } return y < 0 ? -1.7 : Math.min(-.6, y - r.y) - .03 }, h = { 1: yf(1), '-1': yf(-1) }, he = Math.min(h[1], h[-1]); void m
    g.mat = M.slate; g.tint = 0xffffff; const N = Math.max(1, Math.round(l / 1.6)), uv = (s0, s1, y) => [[s0, 0], [s1, 0], [s1, y], [s0, y]]
    for (const s of [1, -1]) for (let i = 0; i < N; i++) { const p = [-W, l + W], q = [-w, l + w], at = ([c, d], t) => c + (d - c) * t, A = [at(p, i / N), h[s], s * W], B = [at(p, (i + 1) / N), h[s], s * W], C = [at(q, (i + 1) / N), -.02, s * w], D = [at(q, i / N), -.02, s * w]; s > 0 ? g.quad(A, B, C, D, uv(A[0], B[0], -h[s] * 1.05)) : g.quad(B, A, D, C, uv(-B[0], -A[0], -h[s] * 1.05)) }
    for (const [x, d] of [[l, 1], [0, -1]]) { const A = [x + d * W, he, d * W], B = [x + d * W, he, -d * W], C = [x + d * w, -.02, -d * w], D = [x + d * w, -.02, d * w]; g.quad(A, B, C, D, uv(0, 2 * W, -he * 1.05))
      if (!(r.end && r.end[d > 0 ? 1 : 0])) continue; g.mat = M.verdi; for (const s of [1, -1]) { const p0 = [x + d * W, he, s * W], p1 = [x + d * w, -.02, s * w], o = .035, e = .19; for (const [v, nn] of [[[-d * e, 0, 0], [0, .3, s]], [[0, 0, -s * e], [d, .3, 0]]]) { const m0 = V.mad(p0, nn, o), m1 = V.mad(p1, nn, o), q = [m0, V.add(m0, v), V.add(m1, v), m1]; V.dot(V.cross(V.sub(q[1], q[0]), V.sub(q[3], q[0])), nn) > 0 ? g.quad(...q) : g.quad(q[1], q[0], q[3], q[2]) } g.tube([V.mad(p0, [d, .4, s], .03), V.mad(p1, [d, .4, s], .03)], .035, 6, {}) } g.mat = M.slate }
  }
  g.pop()
  if (k === 'crest') { const n = nr, h = rib(H); for (let i = 0; i <= n; i++) H.put(z, h, M4.mul(F, M4.t(l * i / n, 0, 0)), sl, { solid: false }) }
  for (const [e, s] of [[0, -.02], [1, l + .02]]) if (r.end && r.end[e]) H.put(z, tip(H), M4.mul(F, M4.t(s, k === 'crest' ? 1.17 : .9, 0)), sl, { solid: false })
}

// ---------- crown of a tower roof: concave skirt with foliage, cornice, openwork railing with spikes, two tall end posts with leaf crowns
const CROWN = [[.24, -.02, 0, .2], [.2, .12, 1, .19], [.165, .3, 1, .142], [.135, .55, 1, .117], [.12, .8, 1, .098], [.12, 1.04, 1, .098], [.155, 1.06, 0, .13], [.155, 1.13, 0, .13], [.125, 1.14, 0, .1], [.125, 1.29, 0, .11], [.2, 1.32, 0, .18], [.215, 1.45, 0, .207], [.19, 1.47, 0, .18], [.09, 1.63, 0, .085], [.05, 1.64, 0, .05], [.05, 1.67, 0, .05], [0, 1.67, 0, 0]]
// eight-sided copper cap on the towers with cut-off corners: half width, height, how far it stands beyond the end posts
const SKIRT = [[.55, -.72, .86], [.6, -.67, .92], [.6, -.59, .92], [.54, -.56, .84], [.43, -.25, .62], [.345, .05, .45], [.275, .35, .33], [.22, .65, .24], [.18, .9, .17], [.15, 1.06, .13]]
const VSK = [[.55, -.72, .738], [.462, -.45, .646], [.37, -.2, .553], [.305, .05, .465], [.268, .3, .385], [.255, .43, .345]], APR = [[.262, .5, .312], [.22, .65, .24], [.18, .9, .17], [.155, 1.13, .135]], LIP = [[.27, .4, .325], [.325, .43, .38], [.325, .5, .38], [.262, .53, .312]]
function skirt (g, l, S) {
  const R = S.map(([w, y, e]) => { const c = .42 * w, m = .58 * w; return [[l + e, -c], [l + e, c], [l + e - m, w], [-e + m, w], [-e, c], [-e, -c], [-e + m, -w], [l + e - m, -w]].map(([x, z]) => [x, y, z]) })
  for (let j = 0; j + 1 < R.length; j++) for (let i = 0; i < 8; i++) { const k = (i + 1) % 8, q = [R[j][k], R[j][i], R[j + 1][i], R[j + 1][k]], n = V.cross(V.sub(q[1], q[0]), V.sub(q[3], q[0])), c = V.sub(V.lerp(q[0], q[1], .5), [l / 2, q[0][1], 0]); V.dot(n, c) > 0 ? g.quad(...q) : g.quad(q[1], q[0], q[3], q[2]) }
  if (S !== SKIRT) return R; for (let i = 0; i < 8; i++) g.tube(R.slice(3).map(r => r[i]), .026, 5, {})
}
// the slates run up to an apron whose corners hang down in tabs over the hips; studs and the two initials on the long sides (photograph 012)
function apron (g, l, tint) {
  g.mat = M.slate; g.tint = 0xffffff; const A = skirt(g, l, VSK); g.mat = M.verdi; g.tint = tint; const B = skirt(g, l, APR); skirt(g, l, LIP)
  const n = A.length - 1, y0 = -.12, k0 = 2; for (let i = 0; i < 8; i++) { g.tube(B.map(r => r[i]), .022, 5, {})
    for (const d of [-1, 1]) {
      const at = j => { const p = A[j][i], q = A[j][(i + d + 8) % 8], L = Math.hypot(q[0] - p[0], q[2] - p[2]), t = Math.min(.42, .24 / L), o = V.norm([p[0] < l / 2 ? -.6 : .6, .55, p[2] > 0 ? .6 : -.6]); return [V.mad(p, o, .022), V.mad(V.lerp(p, q, t), o, .022)] }
      const a = at(k0), b = at(k0 + 1), t = (y0 - a[0][1]) / (b[0][1] - a[0][1]), rows = [[V.lerp(a[0], b[0], t), V.lerp(a[1], b[1], t)], ...Array.from({ length: n - k0 }, (_, j) => at(k0 + 1 + j))]
      for (let j = 0; j + 1 < rows.length; j++) { const q = [rows[j][0], rows[j][1], rows[j + 1][1], rows[j + 1][0]], N = V.cross(V.sub(q[1], q[0]), V.sub(q[3], q[0])), m = V.sub(V.lerp(q[0], q[1], .5), [l / 2, q[0][1] - .3, 0]); V.dot(N, m) > 0 ? g.quad(...q) : g.quad(q[1], q[0], q[3], q[2]) }
      g.tube([rows[0][0], rows[0][1]], .024, 5, { caps: true }); g.tube(rows.map(r => r[1]), .016, 4, {})
    } }
  for (const s of [-1, 1]) { const at = (x, y) => { let j = 0; while (j < 2 && y > APR[j + 1][1]) j++; const a = APR[j], b = APR[j + 1], t = (y - a[1]) / (b[1] - a[1]); return [x, y, s * (a[0] + (b[0] - a[0]) * t + .008)] }
    const m = Math.max(3, Math.round(l / .5)); for (let i = 0; i < m; i++) for (const [y, o] of [[.63, 0], [.97, .5]]) { const x = l * (i + .25 + o) / m; if (x > l - .1 || Math.abs(x - l / 2) < .36) continue; const p = at(x, y); g.ellipsoid(p[0], p[1], p[2], .032, .032, .02, 6, 4); for (const [a, b] of [[.055, 0], [-.055, 0], [0, .055], [0, -.055]]) { const q = at(x + a, y + b); g.ellipsoid(q[0], q[1], q[2], .02, .02, .012, 5, 3) } }
    const T = P => g.tube(P.map(([x, y]) => at(l / 2 + s * x, y)), t => .02 + .016 * Math.sin(Math.PI * t), 5, { caps: true }); T([[-.24, 1.05], [-.16, 1.02], [-.08, .84], [0, .57]]); T([[.24, 1.05], [.16, 1.02], [.08, .84], [0, .57]]); T([[.13, .9], [.02, .98], [-.13, .93], [-.24, .8], [-.17, .66], [0, .63], [.17, .68], [.21, .79], [.1, .81]]) }
}
const leaves = (g, y, r, n = 4, th = .02, up = .55) => { for (let i = 0; i < n; i++) { g.push(M4.mul(M4.t(0, y, 0), M4.ry(i * TAU / n))); g.tube([[.02, -.02, 0], [r * .45, r * .12, 0], [r * .8, r * .1, 0], [r, r * up, 0]], t => th * (1 + 1.4 * Math.sin(Math.PI * Math.min(1, t * 1.05))), 5, { ex: 1.5 }); g.pop() } }
// pointed tracery: ogee diamonds with a quatrefoil in each and trefoils between them, a leaf flower over every point (photograph 012)
const railT = (H, u) => H.lib.get('crownRailT|' + u.toFixed(3), g => { g.mat = 0xff01; const h = .85, T = (p, q = .024) => g.tube(p, q, 4); g.bx(-u / 2, 0, -.03, u / 2, .05, .03, .01); g.bx(-u / 2, h - .055, -.034, u / 2, h, .034, .014)
  const y0 = .05, y1 = h - .055, c = (y0 + y1) / 2, q = (y1 - y0) / 2, foil = (x, y, n, a0, s, half) => { for (let i = 0; i < n; i++) { const a = a0 + i * TAU / n, e = [x + Math.cos(a) * s, y + Math.sin(a) * s], P = Array.from({ length: 9 }, (_, j) => { const b = a - 2.2 + 4.4 * j / 8; return [e[0] + Math.cos(b) * s * .82, e[1] + Math.sin(b) * s * .82, 0] }).filter(p => !half || p[0] * half <= u / 2 + .001); if (P.length > 2) T(P, .02) } }
  for (const s of [-1, 1]) for (const v of [-1, 1]) { T([[0, c + v * q, 0], [s * u * .035, c + v * q * .8, 0], [s * u * .14, c + v * q * .56, 0], [s * u * .3, c + v * q * .34, 0], [s * u * .43, c + v * q * .14, 0], [s * u / 2, c, 0]], .03); T([[s * u * .06, c + v * q * .66, 0], [s * u * .2, c + v * q * .36, 0], [s * u * .25, c, 0]], .018) }
  foil(0, c, 4, Math.PI / 4, .1); for (const s of [-1, 1]) { foil(s * u / 2, y1 - .13, 3, -Math.PI / 2, .078, s); foil(s * u / 2, y0 + .13, 3, Math.PI / 2, .078, s); T([[s * u * .1, y1 - .01, 0], [s * u * .28, y1 - .1, 0], [s * u * .4, c + q * .3, 0]], .018); T([[s * u * .1, y0 + .01, 0], [s * u * .28, y0 + .1, 0], [s * u * .4, c - q * .3, 0]], .018) }
  g.lathe([[.026, h - .01], [.016, h + .05], [.015, h + .12], [.04, h + .15], [.02, h + .19], [.036, h + .27], [.026, h + .33], [0, h + .38]], 6); leaves(g, h + .15, .155, 4, .024, .5); return { foot: null } })
const railU = (H, u) => H.lib.get('crownRail|' + u.toFixed(3), g => { g.mat = 0xff01; const h = .83, r = .018, T = (p, q = r) => g.tube(p, q, 4); g.bx(-u / 2, 0, -.025, u / 2, .045, .025, .008); g.bx(-u / 2, h - .05, -.026, u / 2, h, .026, .01)
  T([[0, h, 0], [0, h * .35, 0]], .021); T([[-u / 2, .04, 0], [-u / 2, h * .67, 0]], .021)
  for (const s of [-1, 1]) { T([[0, h * .37, 0], [s * u * .07, h * .22, 0], [s * u * .22, .03, 0]]); T([[s * u / 2, h * .65, 0], [s * u * .43, h * .8, 0], [s * u * .28, h - .03, 0]]); T([[s * u / 2, h * .25, 0], [s * u * .46, h * .36, 0], [s * u * .24, h * .5, 0], [0, h * .67, 0]]); for (const [x, y] of [[.13, .14], [.36, .86], [.33, .41], [.16, .6]]) g.ellipsoid(s * u * x, h * y + .03, 0, .026, .022, .014, 6, 4) }
  g.lathe([[.026, h - .01], [.016, h + .08], [.014, h + .28], [.03, h + .31], [.014, h + .36], [.02, h + .52], [.012, h + .6], [0, h + .63]], 6); leaves(g, h + .34, .13, 4, .014); return { foot: null } })
// post with a collar, a rope-twisted shaft, a ring of pearls and leaves, a leaf cross and a slender pole (photographs 012, 263)
const postT = (H, flag, low) => H.lib.get('crownPostT|' + (flag ? 1 : 0) + (low ? 'l' : ''), g => { const q = low ? .62 : 1, U = y => 3.62 + (y - 3.62) * q; g.mat = 0xff01; g.lathe([[.12, 1.3], [.155, 1.4], [.155, 1.47], [.1, 1.53], [.13, 1.6], [.13, 1.66], [.088, 1.7], [.08, 2.62], [.1, 2.66], [.155, 2.73], [.165, 2.8], [.11, 2.87], [.066, 2.95], [.058, 3.2], [.09, 3.27], [.06, 3.4], [.045, 3.5], [.04, 3.62], ...[[.034, 3.7], [.03, 4.15], [.046, 4.4], [.034, 4.72], [.024, 4.84], [.05, 4.92], [.058, 5.06], [.028, 5.12], [.04, 5.16], [0, 5.22]].map(([r, y]) => [r, U(y)])], 10)
  for (let i = 0; i < 3; i++) g.tube(Array.from({ length: 22 }, (_, j) => { const t = j / 21, a = i * TAU / 3 + t * 7.5; return [Math.cos(a) * .084, 1.74 + .86 * t, Math.sin(a) * .084] }), .02, 4, {})
  for (let i = 0; i < 10; i++) { const a = i * TAU / 10; g.ellipsoid(Math.cos(a) * .175, 2.77, Math.sin(a) * .175, .036, .04, .036, 6, 4) } leaves(g, 2.86, .24, 6, .018, .3); g.push(M4.ry(.39)); leaves(g, 3.1, .24, 4, .02, .6); g.pop(); leaves(g, 3.24, .37, 4, .027, .3); g.push(M4.ry(.785)); leaves(g, 3.3, .22, 4, .02, .5); g.pop(); leaves(g, 3.42, .15, 4, .018, .9)
  if (flag) { const P = [[.02, 4.0], [.8, 3.9], [.74, 4.14], [.86, 4.42], [.02, 4.38]]; g.extrude(P, [[[.16, 4.1], [.3, 4.09], [.23, 4.3]], [[.4, 4.07], [.58, 4.05], [.5, 4.31]]], -.008, .008, { back: true }) } return { foot: null } })
const post = (H, flag) => H.lib.get('crownPost|' + (flag ? 1 : 0), g => { g.mat = 0xff01; g.lathe([[.1, 1.44], [.09, 1.62], [.075, 1.8], [.07, 2.72], [.11, 2.76], [.075, 2.82], [.06, 3.24], [.1, 3.3], [.13, 3.36], [.07, 3.46], [.05, 3.6], [.085, 3.64], [.04, 3.7], [.026, 3.8], [.022, 4.86], [.05, 4.94], [.022, 5.02], [.02, 5.14], [.06, 5.24], [.07, 5.34], [.03, 5.42], [.05, 5.48], [0, 5.52]], 8); leaves(g, 2.76, .285, 4, .03, .18); leaves(g, 3.36, .4, 4, .036, .36); leaves(g, 4.95, .18, 4, .018, .4)
  if (flag) { const P = [[.02, 4.0], [.8, 3.9], [.74, 4.14], [.86, 4.42], [.02, 4.38]]; g.extrude(P, [[[.16, 4.1], [.3, 4.09], [.23, 4.3]], [[.4, 4.07], [.58, 4.05], [.5, 4.31]]], -.008, .008, { back: true }) } return { foot: null } })
export function crown (H, z, a0, b0, y, o = {}) {
  const k = o.k || 1, { F, l: l0 } = frame([X(a0[0]), Z(a0[1])], [X(b0[0]), Z(b0[1])], y), g = z.g, sl = [[M.limeXP, 0xffffff], [M.verdi, o.tint ?? 0xffffff], [M.verdi, 0xffffff]], l = l0 / k, Q = M4.mul(F, M4.s(k, k, k)); g.chart = -1; g.push(Q); loft(g, l, o.skirt ? CROWN.slice(5) : CROWN, { tint: o.tint }); g.mat = M.verdi; g.tint = o.tint ?? 0xffffff
  if (o.skirt) { o.skirt === 2 ? apron(g, l, o.tint ?? 0xffffff) : skirt(g, l, SKIRT); g.pop() } else {
  // shelf along both sides, and the aprons that run down over the four corners on to the slates
  for (const s of [-1, 1]) g.bx(.5, -.02, s > 0 ? .15 : -.3, l - .5, .035, s > 0 ? .3 : -.15, .008)
  const A = [[.03, .235, .2], [-.18, .275, .272], [-.42, .35, .376], [-.62, .42, .45], [-.65, .4, .43]]
  for (let i = 0; i + 1 < A.length; i++) { const [h1, w1, e1] = A[i], [h0, w0, e0] = A[i + 1]; for (const [s, d] of [[0, -1], [l, 1]]) { const p0 = s + d * e0, p1 = s + d * e1, m = s - d * .53; for (const w of [1, -1]) { const L = [[p0, h0, w * w0], [m, h0, w * w0], [m, h1, w * w1], [p1, h1, w * w1]]; d * w < 0 ? g.quad(...L) : g.quad(L[1], L[0], L[3], L[2]) } const E = [[p0, h0, w0], [p0, h0, -w0], [p1, h1, -w1], [p1, h1, w1]]; d > 0 ? g.quad(...E) : g.quad(E[1], E[0], E[3], E[2]) } }
  g.pop() } g.tint = 0xffffff
  const n = Math.max(1, Math.round(l / (o.trac ? .98 : .862))), u = +(l / n).toFixed(3), R = o.trac ? railT(H, u) : railU(H, u), Po = o.trac ? postT : post; for (let i = 0; i < n; i++) H.put(z, R, M4.mul(Q, M4.t(l * (i + .5) / n, 1.65, 0)), sl, { solid: false }); H.put(z, Po(H, o.flag), M4.mul(Q, M4.t(0, 0, 0)), sl, { solid: false }); H.put(z, Po(H, 0, o.skirt === 2), M4.mul(Q, M4.t(l, 0, 0)), sl, { solid: false })
}

// ---------- flat copper bands with a roll over the hips. F1, F2 = the two roof faces (left and right of the hip seen from outside), P(v) = point of the hip, N(F, v) = normal of a face
export function hip (g, F1, F2, P, N, o = {}) {
  const V0 = [0, .025, .06, .11, .18, .3, .5, .75, 1], w = o.w ?? .19, S = V0.map(v => { const p = P(v), a = P(Math.max(0, v - .01)), b = P(Math.min(1, v + .01)), T = V.norm(V.sub(b, a)), n1 = N(F1, v), n2 = N(F2, v); let e1 = V.norm(V.cross(T, n1)), e2 = V.norm(V.cross(T, n2)); if (e1[0] * F1.d[0] + e1[2] * F1.d[1] > 0) e1 = e1.map(q => -q); if (e2[0] * F2.d[0] + e2[2] * F2.d[1] < 0) e2 = e2.map(q => -q); const m = V.norm(V.add(n1, n2)), q = (e, n, s, h) => [0, 1, 2].map(i => p[i] + e[i] * s + n[i] * h); return [q(e1, n1, w, -.012), q(e1, n1, w, .028), q(e1, n1, .05, .034), q(e1, n1, .022, .062), q(m, m, 0, .078), q(e2, n2, .022, .062), q(e2, n2, .05, .034), q(e2, n2, w, .028), q(e2, n2, w, -.012)] })
  g.chart = -1; g.mat = M.verdi; g.tint = o.tint ?? 0xffffff; for (let j = 0; j + 1 < S.length; j++) for (let i = 0; i + 1 < S[j].length; i++) g.quad(S[j][i], S[j][i + 1], S[j + 1][i + 1], S[j + 1][i])
  const f = S[0]; for (let i = 1; i + 2 < f.length; i++) { const c = f[4].map((q, k) => k === 1 ? q - .1 : q); g.quad(c, f[i + 1], f[i], c) } g.tint = 0xffffff
}

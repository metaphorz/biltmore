// gstair.js : the Grand Staircase after the as-built plan and the photographs int 198, 205, 209, 214.
// 102 steps: sixteen straight up to a square landing, then 28, 29 and 29 round the open well. One stone string runs from the drum at the foot to the west wall of the top floor. The published plan lets the top landing end at the south wall; photographs 210 and 213 show that it ends at the west wall and leaves the south-west corner open.
import { V, M4, TAU, at, bez } from './geo.js'
import { M } from './mats.js'
import * as A from './arch.js'
import * as T from './stairs.js'
import { PR, trimIn } from './finish.js'
import { INNER, RC, RI, DOME, LW } from '../plan/sttower.js'
const { X, Z } = A, F = !!process.env.FILM, nn = (a, b) => F ? a : b, P = (a, b) => [X(a), Z(b)], RM = INNER.map(p => P(...p))
const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t), len = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]), dirTo = (a, b) => { const l = len(a, b) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l] }
// middle of the round wall of the top landing on the side of the closet
const ringLine = () => Array.from({ length: 21 }, (_, i) => { const t = (LW.a0 + (LW.a1 - LW.a0) * i / 20) * Math.PI / 180, k = (LW.ri + LW.ro) / 2; return [X(DOME.x) + k * Math.cos(t), Z(DOME.y) + k * Math.sin(t)] })
export const WC = P(422.5, 374), RW = 2.10 // middle of the well and its radius on the line of the string
const XT = X(433) // edge of the top landing where it meets the west wall
const XS = WC[0] - RW, ZE = WC[1] + RW, ZA = Z(354.2), ZW = Z(353.6), XN = X(443), R1 = 7 / 44, LAND = 16 * R1, CAP = .12, DEEP = .52, LH = .44
// risers of the turning flights on the plan: [inner px, py, outer px, py]
const TURN = [[396.04, 356.22, 384.58, 356.36], [396.04, 358.62, 384.58, 359.46], [396.04, 361.1, 384.58, 362.67], [396.04, 363.68, 384.58, 365.99], [396.04, 366.35, 384.58, 369.39], [396.04, 369.1, 384.58, 372.86], [396.04, 371.92, 384.66, 376.38], [396.05, 374.81, 385.05, 379.93], [396.31, 377.74, 385.78, 383.46], [396.89, 380.65, 386.85, 386.93], [397.81, 383.52, 388.26, 390.3], [399.06, 386.27, 390.0, 393.53], [400.62, 388.87, 392.04, 396.58], [402.46, 391.28, 394.38, 399.43], [404.57, 393.45, 396.98, 402.04], [406.9, 395.37, 399.81, 404.38], [409.42, 397.0, 402.85, 406.43], [412.08, 398.32, 406.06, 408.17], [414.86, 399.33, 409.41, 409.58], [417.71, 400.02, 412.84, 410.67], [420.59, 400.39, 416.34, 411.41], [423.46, 400.46, 419.85, 411.82], [426.29, 400.46, 423.34, 411.92], [429.07, 400.46, 426.78, 411.92], [431.8, 400.46, 430.16, 411.92], [434.46, 400.46, 433.48, 411.92], [437.02, 400.46, 436.72, 411.92], [439.46, 400.46, 439.87, 411.92]]
const TOP = [[396.04, 355.74, 384.58, 356.35], [396.04, 358.21, 384.58, 359.29], [396.04, 360.78, 384.58, 362.37], [396.04, 363.45, 384.58, 365.57], [396.04, 366.2, 384.58, 368.91], [396.04, 369.03, 384.58, 372.35], [396.04, 371.92, 384.63, 375.9], [396.06, 374.87, 384.99, 379.52], [396.32, 377.86, 385.71, 383.18], [396.94, 380.83, 386.82, 386.82], [397.9, 383.73, 388.31, 390.39], [399.19, 386.52, 390.18, 393.83], [400.81, 389.15, 392.44, 397.11], [402.72, 391.57, 395.04, 400.15], [404.89, 393.75, 397.98, 402.92], [407.29, 395.65, 401.21, 405.38], [409.85, 397.24, 404.7, 407.48], [412.55, 398.52, 408.38, 409.19], [415.33, 399.47, 412.23, 410.5], [418.13, 400.1, 416.17, 411.38], [420.92, 400.41, 420.15, 411.84], [423.65, 400.46, 424.13, 411.92], [426.29, 400.46, 428.05, 411.92], [428.83, 400.46, 431.93, 411.92], [431.27, 400.46, 435.73, 411.92], [433.59, 400.46, 439.46, 411.92]]
// distance from the line of the string, positive on the side of the steps
const away = (p, round) => p[1] > WC[1] && (round || p[0] < WC[0]) ? len(p, WC) - RW : p[0] < WC[0] ? XS - p[0] : p[1] - ZE
const lines = (L, n, round) => { const memo = new Map(); return t => { const key = Math.round(t * 1e5); if (memo.has(key)) return memo.get(key)
  const s = Math.max(0, Math.min(1, t / n)) * (L.length - 1), i = Math.min(L.length - 2, Math.floor(s)), q = mix(L[i], L[i + 1], s - i), a = P(q[0], q[1]), d = dirTo(a, P(q[2], q[3])); let lo = 0, hi = 1.7
  for (let k = 0; k < 24; k++) { const m = (lo + hi) / 2; away([a[0] - d[0] * m, a[1] - d[1] * m], round) > 0 ? lo = m : hi = m } const c = T.cast(a, d, RM), r = [[a[0] - d[0] * lo, a[1] - d[1] * lo], [a[0] + d[0] * (c + .012), a[1] + d[1] * (c + .012)]]; memo.set(key, r); return r } }
// flights above the landing: from, to, treads, riser lines
export const UP = [[LAND, 7.0, 27, lines(TURN, 27)], [7.0, 12.1, 28, lines(TURN, 28)], [12.1, 16.6, 28, lines(TOP, 28, true)]]
// the first flight: riser 6 (t = 0) to riser 16 (t = 10); its inner end follows the string, which bends away to the drum
const PYR = [[403.2, 354.2], [424, 354.2], [427.6, 354.8], [429.7, 355.7], [431.7, 357.1], [433.6, 358.9]], lin = (Q, x) => { let i = 1; while (i < Q.length - 1 && Q[i][0] < x) i++; const a = Q[i - 1], b = Q[i]; return a[1] + (b[1] - a[1]) * Math.max(0, Math.min(1, (x - a[0]) / (b[0] - a[0]))) }
const F0 = t => { const x = 430.8 - 2.76 * t; return [P(x, lin(PYR, x)), P(x, 331.5)] }
// even steps along a bent line; smooth curve through points; line moved d metres to the left of its travel
const even = (C, d) => { const S = [0]; for (let i = 1; i < C.length; i++) S.push(S[i - 1] + len(C[i - 1], C[i])); const L = S[S.length - 1], n = Math.max(1, Math.ceil(L / d)); let k = 1; return Array.from({ length: n + 1 }, (_, j) => { const s = L * j / n; while (k < S.length - 1 && S[k] < s) k++; return mix(C[k - 1], C[k], (s - S[k - 1]) / (S[k] - S[k - 1] || 1)) }) }
const spline = (Q, d = .05) => { const C = []; Q.forEach((p, i) => { if (i === Q.length - 1) return C.push(p); const a = Q[Math.max(0, i - 1)], c = Q[i + 1], e = Q[Math.min(Q.length - 1, i + 2)]; for (let j = 0; j < 10; j++) { const t = j / 10; C.push([0, 1].map(k => .5 * (2 * p[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * p[k] + 4 * c[k] - e[k]) * t * t + (3 * p[k] - a[k] - 3 * c[k] + e[k]) * t ** 3))) } }); return even(C, d) }
const lefts = C => C.map((p, i) => { const d = dirTo(C[Math.max(0, i - 1)], C[Math.min(C.length - 1, i + 1)]); return [d[1], -d[0]] })
const shift = (C, d) => { const N = lefts(C); return C.map((p, i) => [p[0] + N[i][0] * d, p[1] + N[i][1] * d]) }
// line of the string from the drum to the top: [x, z, metres from the start, height of the line through the edges of the steps]. Left of it lies the well
export const course = (() => {
  const W = [], H = [], st = .05; let L = 0
  const to = (x, z) => { const q = W[W.length - 1]; if (!q) return W.push([x, z, 0]); const d = Math.hypot(x - q[0], z - q[1]); if (d < .003) return; const n = Math.ceil(d / st); for (let i = 1; i <= n; i++) W.push([q[0] + (x - q[0]) * i / n, q[1] + (z - q[1]) * i / n, L + d * i / n]); L += d }
  const arc = (cx, cz, r, a, b) => { a *= Math.PI / 180; b *= Math.PI / 180; const n = Math.max(6, Math.ceil(Math.abs(b - a) * r / st)); for (let i = 0; i <= n; i++) to(cx + r * Math.cos(a + (b - a) * i / n), cz + r * Math.sin(a + (b - a) * i / n)) }
  const near = (p, s0, s1) => { let b = 1e9, s = s0; for (const w of W) if (w[2] >= s0 && w[2] <= s1) { const d = Math.hypot(w[0] - p[0], w[1] - p[1]); if (d < b) { b = d; s = w[2] } } return s }
  // steps passed at a point of the first flight
  const KP = [[403.2, 16], [424, 8.46], [427.6, 7], [429.7, 5.9], [431.7, 4.9], [433.6, 3.9], [436, 2.6]], up0 = () => { for (const w of W) H.push([w[2], Math.max(4.4 * R1 - .003, lin(KP, w[0] / .1088 + 517) * R1)]) }
  for (const p of spline([[435.57, 361.51], [434.66, 360.33], [433.7, 359.08], [431.7, 357.1], [429.7, 355.7], [427.6, 354.8], [424, 354.2], [418, 354.2], [412, 354.2]].map(p => P(...p)).concat([[XS + .35, ZA]]), st)) to(...p)
  up0(); arc(XS + .35, ZA + .35, .35, -90, -180)
  const seg = []
  UP.forEach(([y0, y1, n, ln], i) => { const s0 = L, top = i === 2; to(XS, WC[1]); arc(...WC, RW, 180, 90)
    if (top) { const a = 42 * Math.PI / 180, r = (WC[0] + RW * Math.cos(a) - XT) / (1 - Math.cos(a)); arc(...WC, RW, 90, -42); arc(XT + r, WC[1] - (RW + r) * Math.sin(a), r, 138, 180); to(XT, Z(331.2)) }
    else { to(XN - .42, ZE); arc(XN - .42, ZE - .42, .42, 90, 0); to(XN, ZW + .5); arc(XN - .5, ZW + .5, .5, 0, -90); to(XS + .45, ZW); arc(XS + .45, ZW + .45, .45, -90, -180) }
    const rs = (y1 - y0) / (n + 1), S = Array.from({ length: n + 1 }, (_, k) => near(ln(k)[0], s0 - .6, L)); H.push([S[0] - .03, y0]); S.forEach((s, k) => H.push([s, y0 + (k + 1) * rs])); seg.push([S[0], S[n], L, S]) })
  H.push([L, 16.6]); H.sort((a, b) => a[0] - b[0]); const hAt = s => lin(H, Math.max(H[0][0], Math.min(L, s))), ease = s => { let y = 0, w = 0; for (let m = -8; m <= 8; m++) { const k = 9 - Math.abs(m); y += k * hAt(s + .34 * m / 8); w += k } return y / w }
  return { W: W.map(([x, z, s]) => [x, z, s, ease(s)]), seg, L } })()
const thin = (Q, d) => { const o = [Q[0]]; for (const q of Q) if (q[2] - o[o.length - 1][2] >= d - 1e-6) o.push(q); if (o[o.length - 1] !== Q[Q.length - 1]) o.push(Q[Q.length - 1]); return o }
// section of the string: capped and moulded on both sides, a roll and a hollow along its foot. x towards the well, y from the edges of the steps
const h = CAP, STR = [[-.2, -.26], [-.2, h - .108], [-.208, h - .102], [-.221, h - .086], [-.225, h - .067], [-.22, h - .048], [-.207, h - .038], [-.207, h - .03], [-.214, h - .025], [-.216, h - .007], [-.209, h], [-.1, h + .001], [.009, h], [.016, h - .007], [.014, h - .025], [.007, h - .03], [.007, h - .038], [.02, h - .048], [.025, h - .067], [.021, h - .086], [.008, h - .102], [0, h - .108], [0, -.14], [0, -.295], [.014, -.30], [.016, -.318], [.01, -.33], [.01, -.342], [.034, -.355], [.05, -.38], [.053, -.405], [.043, -.43], [.022, -.444], [.022, -.456], [0, -.474], [-.03, -.494], [-.058, -.505], [-.058, -.52], [-.2, -.526]]
const SKIRT = [[0, -.32], [.02, -.32], [.02, .165], [.028, .172], [.034, .19], [.03, .208], [.016, .217], [.014, .232], [0, .245]]
// edges of the first five steps; the first two swing round the drum
const DR = P(434.7, 362.2), NOSE = [
  [[451.95, 330.4], [451.7, 338], [450.8, 345], [449.2, 351.5], [447.2, 356.5], [444.7, 361.3], [442.0, 365.1], [439.6, 367.0], [437, 367.9], [434.5, 367.9], [432.2, 367.0], [430.4, 365.2], [429.4, 362.8], [429.3, 360.2], [430.4, 358.2], [432.4, 356.4]],
  [[447.35, 330.4], [447.1, 338], [446.4, 344.5], [445.0, 350], [443.3, 354.6], [441.6, 358.5], [440.3, 361.2], [439.2, 363.5], [437.6, 365.2], [434.7, 365.9], [432.1, 364.8], [431.0, 362.2], [431.7, 359.9], [433.8, 357.8]],
  [[442.95, 330.4], [442.6, 338], [441.7, 344.5], [440.4, 350.5], [438.9, 355.5], [437.2, 360.2], [436.3, 362.4]], [[438.55, 330.4], [438.1, 338], [437.6, 344.5], [436.9, 350], [436.0, 354.5], [435.0, 358.0], [434.75, 359.6]], [[434.4, 330.4], [434.4, 338], [434.2, 344.5], [433.9, 350], [433.3, 353.5], [432.9, 355.2], [432.5, 356.5]]]
const block = (z, c, y0, y1) => z.block.push({ c, y0, y1 })
const plain = (g, a, b, y0a, y1a, y0b, y1b) => g.quad([a[0], y0a, a[1]], [b[0], y0b, b[1]], [b[0], y1b, b[1]], [a[0], y1a, a[1]])
function foot (g, z) {
  const R = R1, ns = .04, th = .05, pr = [[0, 0], [0, R - th - .012], [ns * .55, R - th], [ns, R - th], [ns + .012, R - th * .75], [ns + .012, R - th * .3], [ns, R]], C = NOSE.map(q => spline(q.map(p => P(...p)), nn(.04, .09)))
  C.forEach((c, k) => { const y = k * R, b = shift(c, -.052); g.chart = -1; T.sweepUp(g, pr, b.map(p => [p[0], y, p[1]]), lefts(b), 'limeP', { caps: false, inv: false, crease: 40 })
    const next = k < 4 ? shift(C[k + 1], -.052) : [P(430.8, 330.4), P(430.8, 355.5)], poly = [...shift(c, -.012), ...next.slice().reverse()]; A.plate(g, poly, y + R, true, M.limeP, { dens: 2 }); z.walk.push({ poly, y: y + R, holes: [], id: 'st' }) })
  // drum
  g.chart = -1; g.mat = M.limeP; g.push(M4.t(DR[0], 0, DR[1])); const t = 4.4 * R1 + CAP
  g.lathe([[.336, 2 * R], [.336, 2 * R + .028], [.32, 2 * R + .044], [.32, t - .30], [.32, t - .128], [.328, t - .122], [.334, t - .108], [.346, t - .098], [.356, t - .080], [.354, t - .060], [.342, t - .048], [.334, t - .044], [.334, t - .034], [.342, t - .030], [.344, t - .008], [.336, t], [0, t]], 48, { crease: 32 }); g.pop()
  block(z, Array.from({ length: 12 }, (_, i) => [DR[0] + .33 * Math.cos(TAU * i / 12), DR[1] + .33 * Math.sin(TAU * i / 12)]), 0, 1.75) }
// the wall under the first flight: plinth, a three-cornered panel, its end beside the way to the basement stair
function flank (g, z) {
  const C = course.W.filter(w => w[0] >= XS + .35 - 1e-6 && w[2] > .05 && w[2] < course.seg[0][0]), E = X(400.2), Q = C.map(w => [w[0], w[1], w[3] - .47]); for (let i = 1; i <= 8; i++) { const x = XS + .35 + (E - XS - .35) * i / 8; Q.push([x, ZA, x > XS ? Math.min(LAND - LH + .01, C[C.length - 1][3] - .47 + (XS + .35 - x) * 1.2) : LAND - LH + .01]) }
  const S = [0]; for (let i = 1; i < Q.length; i++) S.push(S[i - 1] + len(Q[i - 1], Q[i])); const L = S[S.length - 1], on = s => { let i = 1; while (i < S.length - 1 && S[i] < s) i++; return mix(Q[i - 1], Q[i], (s - S[i - 1]) / (S[i] - S[i - 1] || 1)) }, nm = s => { const d = dirTo(on(Math.max(0, s - .03)), on(Math.min(L, s + .03))); return [d[1], 0, -d[0]] }
  g.mat = M.limeS; g.tint = 0xffffff; g.chart = g.newChart(L, 2.2, 1.5); g.grid(Math.ceil(L / .08), 6, (u, v) => { const q = on(u * L); return [q[0], q[2] * v, q[1]] }, { inv: true, normal: u => { const n = nm(u * L); return [-n[0], 0, -n[2]] }, uvf: (u, v, p) => [u * L, p[1]], lmf: (u, v, p) => [u * L, p[1]] }); g.chart = -1
  T.sweepUp(g, PR.skirt(.3, .035), Q.filter(q => q[0] < X(432)).map(q => [q[0], 0, q[1]]), Q.filter(q => q[0] < X(432)).map((q, i, K) => { const d = dirTo(K[Math.max(0, i - 1)], K[Math.min(K.length - 1, i + 1)]); return [d[1], -d[0]] }), 'limeP', { caps: true })
  // moulding of the panel, bent with the wall
  const sX = x => { let i = 0; while (i < Q.length - 2 && Q[i + 1][0] >= x) i++; const a = Q[i], b = Q[i + 1]; return S[i] + (S[i + 1] - S[i]) * Math.max(0, Math.min(1, (a[0] - x) / (a[0] - b[0] || 1))) }, bot = .43, x0 = 408.6, x1 = 427.6, hy = x => R1 * (16 - (x - 403.2) / 2.76) - .70, xe = 403.2 + 2.76 * (16 - (bot + .70 + .05) / R1), T3 = [[x0, bot], [Math.min(x1, xe), bot], [Math.min(x1, xe), Math.max(bot + .03, hy(Math.min(x1, xe)))], [x0, hy(x0)]], pan = []
  T3.forEach((p, i) => { const q = T3[(i + 1) % 4], n = Math.max(1, Math.ceil(len(p, q) / .8)); for (let j = 0; j < n; j++) { const e = mix(p, q, j / n); pan.push([sX(X(e[0])), e[1]]) } })
  const put = (a, b) => { const q = on(a), n = nm(a); return [q[0] + n[0] * .001, b, q[1] + n[2] * .001] }, fr = pan.map((p, i) => { const a = pan[(i + pan.length - 1) % pan.length], c = pan[(i + 1) % pan.length], d0 = dirTo(a, p), d1 = dirTo(p, c), m = [d0[1] + d1[1], -d0[0] - d1[0]], k = 1 + d0[0] * d1[0] + d0[1] * d1[1], w = [m[0] / k, m[1] / k], n = nm(p[0]), t = [-n[2], 0, n[0]], O = [t[0] * w[0], w[1], t[2] * w[0]]; return { p: put(...p), o: O, u: n, on: V.norm(O) } })
  g.mat = M.limeP; for (const [d, k] of [[0, 1], [.085, .7]]) g.sweepF([[-.034, 0], [-.03, .012], [-.014, .018], [-.004, .034], [.012, .038], [.024, .028], [.028, .01], [.034, 0]].map(q => [q[0] * k - d, q[1] * k]), fr, { closed: true, crease: 40, inv: true })
  // back towards the basement stair, and the pier at the end
  g.mat = M.plasterT; g.tint = 0xe8dcb8; const zb = Z(353.6) + .004, top = x => Math.max(.47, R1 * (16 - (x - 403.2) / 2.76) - .50); for (let i = 0; i < 10; i++) { const a = 402 + 30 * i / 10, b = 402 + 30 * (i + 1) / 10; plain(g, [X(b), zb], [X(a), zb], 0, top(b), 0, Math.min(2.1, top(a))) } g.tint = 0xffffff
  g.mat = M.limeP; g.bx(E, 0, ZA - .235, X(402.4), LAND - LH + .004, ZA, .008, 'tb'); g.bx(E - .03, 0, ZA - .26, X(402.4), .26, ZA + .03, .012, 'b')
  // the opening in the floor ends under the fifth step
  g.mat = M.plasterT; g.tint = 0xe8dcb8; plain(g, P(432.05, 333.3), P(432.05, 353.7), -.1, .5, -.1, .5); g.tint = 0xffffff
  for (let i = 0; i + 1 < Q.length; i += 3) { const a = Q[i], b = Q[Math.min(Q.length - 1, i + 3)], n = nm(S[i]); block(z, [[a[0], a[1]], [b[0], b[1]], [b[0] - n[0] * .1, b[1] - n[2] * .1], [a[0] - n[0] * .1, a[1] - n[2] * .1]], 0, Math.max(.9, a[2])) } }
// sloping skirting along the outer wall: south side, quarter circle, east side
const WCW = P(...RC), foot2 = p => p[1] < WCW[1] ? [X(382), p[1], [1, 0]] : p[0] > WCW[0] ? [p[0], Z(414), [0, -1]] : (d => [WCW[0] - d[0] * RI, WCW[1] - d[1] * RI, d])(dirTo(p, WCW))
export const wallAt = p => foot2(p)
function skirts (g) {
  const run = Q => T.sweepUp(g, SKIRT, Q.map(q => [q[0], q[2], q[1]]), Q.map(q => q[3]), 'limeP', { crease: 34 }), W = [[453.2, 0], [451.9, 1], [447.3, 2], [442.9, 3], [438.5, 4], [434.4, 5], [430.8, 6], [403.4, 16], [402.6, 16]].map(([x, k]) => [x, k * R1]).reverse()
  g.chart = -1; { const Q = []; for (let x = 453; x > 402.6; x -= 1.2) { let y = 0; for (let m = -3; m <= 3; m++) y += lin(W, x + m * .7) / 7; Q.push([X(x), Z(331.5), y, [0, 1]]) } run(Q) }
  for (const [y0, y1, n, ln] of UP) { const rs = (y1 - y0) / (n + 1); run(Array.from({ length: n * 2 + 1 }, (_, i) => { const [x, z, d] = foot2(ln(i / 2)[1]); return [x, z, y0 + rs * (i / 2 + 1), d] })) } }
export function flights (H, r) {
  const g = r.g, z = r.z, W = course.W, st = { tread: 'limeP', soffit: 'limeP', string: [null, null], ext: [-.18, .3], nose: .04, fine: 2 }
  foot(g, z); T.flight(H, z, F0, 10, 5 * R1, LAND, { ...st, thick: DEEP - R1, go: .3, t0: 0 /* it stands on five more steps: closed from below down to the first line */ }); g.mat = M.limeP; g.quad([X(430.8), LAND - 11 * R1 - DEEP + R1 + .003, Z(331.5)], [X(432.3), 5 * R1 - DEEP + R1, Z(331.5)], [X(432.3), 5 * R1 - DEEP + R1, Z(355)], [X(430.8), LAND - 11 * R1 - DEEP + R1 + .003, Z(355)])
  // landings: the square one, two round the well, and the top floor
  T.slab(H, z, [[382, 331.5], [403.2, 331.5], [403.2, 353.1], [404.2, 354.6], [402.7, 356.4], [382, 356.62]].map(p => P(...p)), LAND, { h: LH, mat: 'limeP', under: 'limeP', dens: 2 })
  const inner = shift(W, -.1); UP.forEach(([y0, y1, n, ln], i) => { const rs = (y1 - y0) / (n + 1), top = i === 2, [s0, s1, sE] = course.seg[i], sN = top ? course.L : course.seg[i + 1][0]
    T.flight(H, z, ln, n, y0, y1, { ...st, soffit: false }); ramp(g, i, i ? .42 : LH, .42)
    const rim = inner.filter((_, k) => W[k][2] > s1 + .02 && W[k][2] < sN - .02).filter((_, k) => k % 2 === 0), e = ln(n)
    const out = [P(464.2, 414), [e[1][0], Z(414)], [e[0][0] + (e[1][0] - e[0][0]) * .05, e[0][1] + (e[1][1] - e[0][1]) * .05], ...rim, ...(top ? [[XT + .1, Z(331.5)]] : [(c => [c[0] - .1, c[1] + .004])(onC(sN)), [X(382), UP[i + 1][3](0)[1][1] + .03], P(382, 331.5)])]
    // on the top floor the corner behind the round wall is a closet with a floor of its own
    if (top) { T.slab(H, z, [P(439.6, 331.5), ...ringLine(), P(464.2, 366.2), ...out], y1, { h: .42, mat: 'flag', under: null }); A.plate(g, [P(464.2, 331.5), ...out], y1 - .42, false, M.limeP, { dens: .7 }) } else T.slab(H, z, [P(464.2, 331.5), ...out], y1, { h: .42, mat: 'flag', under: 'limeP' })
    // mouldings where the walls meet the landing and its underside
    const free = (x, zz) => (zz < Z(355.8) && (!top || x > XT + .1)) || (x > X(441.5) && zz > Z(357)), ce = y1 - .42 - .11; trimIn(r, ce, PR.crown(.11, .09), 'limeP', free, { over: true }); if (!top) trimIn(r, y1, SKIRT.slice(1).map(([a, b]) => [a, Math.max(0, b)]).concat([[0, .245]]), 'limeP', free, { pad: .02 }); else trimIn(r, y1, SKIRT.slice(1).map(([a, b]) => [a, Math.max(0, b)]).concat([[0, .245]]), 'limeP', (x, zz) => zz < Z(332.5) && x > XT + .1 && x < X(439.3), { pad: .02 }) })
  trimIn(r, LAND, SKIRT.slice(1).map(([a, b]) => [a, Math.max(0, b)]).concat([[0, .245]]), 'limeP', (x, zz) => x < X(402.6) && zz < Z(355.8), { pad: .02 }); trimIn(r, LAND - LH - .08, PR.crown(.08, .07), 'limeP', (x, zz) => x < X(403) && zz < Z(355.8), {})
  // string and railing in one piece
  g.chart = -1; const Q = thin(W, nn(.05, .15)); T.sweepUp(g, STR, Q.map(q => [q[0], q[3], q[1]]), Q.map(q => { const k = W.indexOf(q), d = dirTo(W[Math.max(0, k - 1)], W[Math.min(W.length - 1, k + 1)]); return [d[1], -d[0]] }), 'limeP', { crease: 28, caps: false })
  const ring = Array.from({ length: 41 }, (_, i) => { const a = (125 - 173 * i / 40) * Math.PI / 180; return [DR[0] + .2 * Math.cos(a), DR[1] + .2 * Math.sin(a)] }), rs = ring.map(p => [p[0], 4.4 * R1 + .115, p[1]]), RL = W.map((w, k) => [inner[k][0], w[3] + .115, inner[k][1]]).filter((_, k) => W[k][2] > .42)
  let Q3 = [...rs, ...RL]; const sm = Q => Q.map((p, i) => i && i < Q.length - 1 && i < 95 ? p.map((v, k) => v * .5 + (Q[i - 1][k] + Q[i + 1][k]) * .25) : p); for (let i = 0; i < 30; i++) Q3 = sm(Q3)
  T.rail(H, z, Q3, { h: .92, w: 2.1, kind: 'grand', step: nn(.05, .12) }); newel(g, ring[0], 4.4 * R1 + CAP)
  flank(g, z); skirts(g); g.tint = 0xffffff }
// underside of a turning flight, in line with the foot of the string: it leaves the landing below at the depth of its slab and ends with a hollow under the landing above
const onC = s => { const W = course.W; let i = 1, e = W.length - 1; while (i < e) { const m = (i + e) >> 1; if (W[m][2] < s) i = m + 1; else e = m } return mix(W[i - 1], W[i], (s - W[i - 1][2]) / (W[i][2] - W[i - 1][2] || 1)) }
function ramp (g, i, hb, ht) {
  const [y0, y1, n, ln] = UP[i], S = course.seg[i][3], R = [], sub = nn(4, 2), row = (s, dy = null) => { let t, q; if (s <= S[0]) { t = 0; q = s - S[0] } else if (s >= S[n]) { t = n; q = s - S[n] } else { let k = 1; while (S[k] < s) k++; t = k - 1 + (s - S[k - 1]) / (S[k] - S[k - 1]); q = 0 }
    const a = onC(s), e = ln(t), b = q ? (d => T.cast([e[0][0] + d[0] * q, e[0][1] + d[1] * q], dirTo(e[0], e[1]), RM))(dirTo(onC(S[t] - .02), onC(S[t] + .02))) : 0, o = q ? (d => { const c = [e[0][0] + d[0] * q, e[0][1] + d[1] * q], v = dirTo(e[0], e[1]); return [c[0] + v[0] * (b + .012), c[1] + v[1] * (b + .012)] })(dirTo(onC(S[t] - .02), onC(S[t] + .02))) : e[1], v = dirTo(onC(s - .03), onC(s + .03)); R.push([[a[0] - v[1] * .19, a[1] + v[0] * .19], o, dy === null ? a[3] - DEEP : dy, s, t]) }
  let s = S[0] - .3; while (onC(s)[3] - DEEP < y0 - hb - .003) s += .01; row(s, y0 - hb - .003); for (let k = 0; k < n; k++) for (let j = 0; j < sub; j++) { const q = S[k] + (S[k + 1] - S[k]) * j / sub; if (q > s + .02) row(q) } row(S[n]); row(S[n] + .1); row(S[n] + .2); const e = S[n] + .2, lo = onC(e)[3] - DEEP, hi = y1 - ht; for (const [a, b] of [[.03, .02], [.06, .12], [.085, .3], [.1, .55], [.107, .8], [.11, 1.02]]) row(e + a, lo + (hi - lo) * b)
  // the measured risers scatter by a centimetre or two: even out where they meet the wall
  const m = R.length - 1, wd = 2.3, along = p => p[1] < WCW[1] ? p[1] - WCW[1] : p[0] < WCW[0] ? RI * Math.atan2(p[1] - WCW[1], WCW[0] - p[0]) : RI * Math.PI / 2 + p[0] - WCW[0], back = a => a < 0 ? [X(382) - .012, WCW[1] + a] : a < RI * Math.PI / 2 ? [WCW[0] - (RI + .012) * Math.cos(a / RI), WCW[1] + (RI + .012) * Math.sin(a / RI)] : [WCW[0] + a - RI * Math.PI / 2, Z(414) + .012], AL = R.map(r => along(r[1]))
  for (let k = 1; k < m; k++) { let a = 0, w = 0; for (let j = -8; j <= 8; j++) { const r = R[k + j]; if (!r || !R[k - j]) continue; const q = 9 - Math.abs(j); a += q * AL[k + j]; w += q } R[k][1] = back(a / w) }
  const nr = R.map((r, k) => { const a = R[Math.max(0, k - 1)], b = R[Math.min(m, k + 1)]; return [0, 1].map(e => { const du = [r[1][0] - r[0][0], 0, r[1][1] - r[0][1]], dv = [b[e][0] - a[e][0], b[2] - a[2], b[e][1] - a[e][1]], c = V.norm(V.cross(du, dv)); return c[1] < 0 ? c : c.map(v => -v) }) })
  g.mat = M.limeS; g.tint = 0xffffff; g.chart = g.newChart(wd, R[m][3] - R[0][3], 1.2); g.grid(8, m, (u, v) => { const r = R[Math.round(v * m)], p = mix(r[0], r[1], u); return [p[0], r[2], p[1]] }, { uvf: (u, v) => [u * wd, R[Math.round(v * m)][3]], lmf: (u, v) => [u * wd, R[Math.round(v * m)][3] - R[0][3]], normal: (u, v) => { const n = nr[Math.round(v * m)]; return V.mul(V.norm(mix(n[0], n[1], u)), -1) }, inv: true }); g.chart = -1 }
// iron post on the drum: a square bar with collars and an acorn, a pair of scrolls round it and one lying along the handrail (photographs 205, 214)
function newel (g, p, y) {
  g.mat = M.ironGl; g.tint = 0xffffff; g.chart = -1; g.push(at(p[0], y, p[1], 1.37)); const b = (w, y0, y1) => g.bx(-w, y0, -w, w, y1, w, .003, 'b')
  b(.021, 0, 1.24); b(.028, 0, .03); b(.027, .36, .385); b(.027, .5, .52); b(.026, .985, 1.01); b(.015, 1.24, 1.42); b(.022, 1.225, 1.245); b(.021, 1.262, 1.272)
  g.lathe([[.015, 1.42], [.026, 1.43], [.027, 1.44], [.018, 1.448], [.026, 1.458], [.031, 1.475], [.03, 1.492], [.02, 1.51], [.012, 1.516], [.015, 1.525], [.015, 1.552], [.009, 1.562], [0, 1.566]], 16, { crease: 40 })
  const strap = (P, w = .011) => g.sweepF([[-.0035, -w], [-.0035, w], [.0035, w], [.0035, -w]], A.frames2(P, false, (a, c) => [a, c, 0], (a, c) => [a, c, 0], [0, 0, 1], 1, 40), { caps: true, crease: 30 })
  const spir = (x, y, r, a, turns, n = 26) => Array.from({ length: n + 1 }, (_, i) => { const t = i / n, q = a + TAU * turns * t, k = r * (1 - .72 * t); return [x + k * Math.cos(q), y + k * Math.sin(q)] })
  for (const s of [-1, 1]) { const S1 = spir(.094, 1.285, .034, Math.PI * .85, -1.25), C = bez([.022, 1.02, 0], [.028, 1.14, 0], [.036, 1.27, 0], [S1[0][0], S1[0][1], 0], 10).map(q => [q[0], q[1]]); strap([...C, ...S1.slice(1)].map(q => [q[0] * s, q[1]])) }
  { const S1 = spir(.215, 1.06, .06, -Math.PI * .5, 1.35, 32), C = bez([.02, 1.16, 0], [.05, 1.03, 0], [.13, .985, 0], [S1[0][0], S1[0][1], 0], 12).map(q => [q[0], q[1]]); strap([...C, ...S1.slice(1)]); for (const [x, y, r] of [[.215, 1.06, .017], [.2, 1.075, .012], [.23, 1.05, .012]]) g.ellipsoid(x, y, 0, r, r, r, 10, 7) }
  g.pop() }

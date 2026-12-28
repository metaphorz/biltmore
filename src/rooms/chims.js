// chims.js : the chimneys. Four designs: 'sw' with bowed ends and lozenge bands (south wing), 'gal' with quatrefoils over tall blind panels (gallery, main roofs), 'sal' slim, with lozenge tracery (Salon), 'bq' with ribs on corbels (Banquet Hall, service wings).
// Sizes after the front photograph 061, the south photographs 263 and 264 and the laser scan. Local frame: foot at y 0, x along the house (north), z towards the front. Heights below the top are written as T(depth).
import { M4, TAU, bez, scroll } from '../kit/geo.js'
import { M } from '../kit/mats.js'
import * as A from '../kit/arch.js'
import { X, Z } from '../kit/arch.js'
import * as E from '../kit/ext.js'
import { foil, trefArch } from '../kit/stone.js'
import { offP } from './r_tower.js'

const S0 = 0xff00, S1 = 0xff01, S2 = 0xff02, S3 = 0xff03
export const CH = [[M.limeXO, 0xffffff], [M.limeXP, 0xc9c6c0], [M.limeXP, 0x96928b], [M.black, 0xffffff]]
const rect = (a, b) => [[-a, b], [a, b], [a, -b], [-a, -b]]
const bowed = (L, D, b, n = 8) => { const d = D / 2, l = L / 2, R = (d * d + b * b) / (2 * b), t = Math.asin(d / R), q = i => { const a = t - 2 * t * i / n; return [l + b - R + R * Math.cos(a), R * Math.sin(a)] }, P = [[-l, d]]; for (let i = 0; i <= n; i++) P.push(q(i)); P.push([-l, -d]); for (let i = 1; i < n; i++) P.push(q(i).map(v => -v)); return P }
// upright walls over a plan, rounded where the plan is
const body = (g, mat, P, y0, y1, top) => {
  g.mat = mat; const n = P.length, N = P.map((a, i) => { const b = P[(i + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [-(b[1] - a[1]) / l, (b[0] - a[0]) / l, l] }), sm = (s, t) => { if (s[0] * t[0] + s[1] * t[1] < .8) return s; const x = s[0] + t[0], y = s[1] + t[1], l = Math.hypot(x, y); return [x / l, y / l] }, k = Math.max(1, Math.ceil((y1 - y0) / 1.3)); let u = 0
  for (let i = 0; i < n; i++) { const a = P[i], b = P[(i + 1) % n], e = N[i], na = sm(e, N[(i + n - 1) % n]), nb = sm(e, N[(i + 1) % n]), v = (p, y, m, s) => g.v(p[0], y, p[1], m[0], 0, m[1], s, y); for (let j = 0; j < k; j++) { const p = y0 + (y1 - y0) * j / k, q = y0 + (y1 - y0) * (j + 1) / k; g.quadI(v(a, p, na, u), v(b, p, nb, u + e[2]), v(b, q, nb, u + e[2]), v(a, q, na, u)) } u += e[2] }
  if (top) g.poly(P, null, (a, b) => [a, y1, b], [0, 1, 0]) }
const ring = (g, mat, P, y, prof) => { g.mat = mat; const s = g.uvr; g.uvr = true; g.sweepF(prof, A.frames2(P, true, (a, b) => [a, y, b], (a, b) => [a, 0, b], [0, 1, 0], 1, 30), { closed: true, crease: 28, inv: false }); g.uvr = s }
const top = (g, P, y, a, b, n, k) => { g.mat = S2; g.poly(P, null, (p, q) => [p, y, q], [0, 1, 0]); g.mat = S3; for (let i = 0; i < n; i++) for (let j = 0; j < k; j++) { const w = 2 * a / n, d = 2 * b / k, x = -a + w * (i + .5), z = -b + d * (j + .5), p = Math.min(w, d) * .3; g.quad([x - p, y + .006, z + p], [x + p, y + .006, z + p], [x + p, y + .006, z - p], [x - p, y + .006, z - p]) } }
// f(width, depth) on each of the four sides, z = 0 in the plane that lies d outside the plan
const sides = (g, sx, sz, d, f, only) => { for (let q = 0; q < 4; q++) { if (only !== undefined && q % 2 !== only) continue; const w = q % 2 ? sz : sx, p = (q % 2 ? sx : sz) / 2 + d; g.push(M4.mul(M4.ry(q * Math.PI / 2), M4.t(0, 0, p))); f(w + 2 * d, q); g.pop() } }
const plate = (g, w, y0, y1, holes, t = .06, b = .014) => g.extrude([[-w / 2, y0], [w / 2, y0], [w / 2, y1], [-w / 2, y1]], holes, -t, 0, { bevel: b, crease: 40 })
const loz = (x, y, a, b) => [[x - a, y], [x, y - b], [x + a, y], [x, y + b]]
// opening with a cusped, pointed head
const cusp = (x0, x1, y0, y1) => { const c = (x0 + x1) / 2, w = x1 - x0, s = y1 - .98 * w, R = [...bez([w / 2, 0], [w / 2, .3 * w], [.38 * w, .42 * w], [.2 * w, .36 * w], 4), ...bez([.2 * w, .36 * w], [.36 * w, .56 * w], [.2 * w, .8 * w], [0, .98 * w], 5).slice(1)]; return [[x0, y0], [x1, y0], ...R.map(p => [c + p[0], s + p[1]]), ...R.slice(0, -1).reverse().map(p => [c - p[0], s + p[1]])] }
const ogee = (x0, x1, y0, y1) => { const c = (x0 + x1) / 2, w = x1 - x0, s = y1 - 1.25 * w, R = bez([w / 2, 0], [w / 2, .6 * w], [.06 * w, .7 * w], [0, 1.25 * w], 7); return [[x0, y0], [x1, y0], ...R.map(p => [c + p[0], s + p[1]]), ...R.slice(0, -1).reverse().map(p => [c - p[0], s + p[1]])] }

const KIND = {
  gal (g, sx, sz, h, T, low) {
    const P = rect(sx / 2, sz / 2), O = d => offP(P, d)
    body(g, S0, O(-.03), 0, T(5.74)); ring(g, S2, P, T(5.78), [[-.04, 0], [.04, .02], [.1, .09], [.1, .15], [-.02, .3]])
    if (low) body(g, S1, P, T(5.5), T(1.2)); else { body(g, S1, O(-.07), T(5.52), T(1.2)); sides(g, sx, sz, 0, w => { const n = Math.max(2, Math.round((w - .34) / .57)), u = (w - .34) / n; plate(g, w, T(5.5), T(1.22), Array.from({ length: n }, (_, i) => { const x = -w / 2 + .17 + u * i; return cusp(x + .045, x + u - .045, T(5.1), T(1.42)) }), .07, .02); g.bx(-w / 2 + .1, T(5.24), 0, w / 2 - .1, T(5.16), .03, .012) }) }
    ring(g, S2, P, T(1.24), [[-.02, 0], [.06, .02], [.11, .06], [.17, .11], [.17, .16], [.04, .24]])
    if (low) body(g, S1, O(.07), T(1.02), T(.34)); else { body(g, S1, O(.0), T(1.02), T(.34)); sides(g, sx, sz, .07, w => { const n = Math.max(2, Math.round(w / .58)), u = w / n, y = T(.68); plate(g, w, T(1.02), T(.34), Array.from({ length: n }, (_, i) => foil(-w / 2 + u * (i + .5), y, Math.min(.275, u * .45), 4, 0, 5)), .07, .016); for (let i = 0; i < n; i++) { const x = -w / 2 + u * (i + .5); g.ellipsoid(x, y, -.05, .055, .055, .04, 8, 5); if (i) for (const s of [-1, 1]) g.extrude(loz(x - u / 2, y + s * .235, .045, .075), null, 0, .02, { bevel: .008 }) } }) }
    ring(g, S2, P, T(.37), [[.05, 0], [.12, .02], [.2, .08], [.2, .14], [-.1, .37]]); top(g, O(-.1), h, sx / 2 - .2, sz / 2 - .2, Math.max(1, Math.round(sx / .75)), Math.max(1, Math.round(sz / .75)))
  },
  sal (g, sx, sz, h, T, low) {
    const P = rect(sx / 2, sz / 2), O = d => offP(P, d)
    body(g, S0, O(.03), 0, T(4.5)); ring(g, S2, P, T(4.54), [[.02, 0], [.1, .03], [.17, .12], [.17, .2], [-.02, .36]])
    if (low) body(g, S1, P, T(4.22), T(1.1)); else { body(g, S1, O(-.07), T(4.22), T(1.1)); sides(g, sx, sz, 0, w => { const n = Math.max(1, Math.round(w / 1.1)), u = Math.min(1.04, w / n), H = []; for (let i = 0; i < n; i++) { const c = u * (i - (n - 1) / 2); for (const s of [-1, 1]) H.push(ogee(c + s * .2225 - .175, c + s * .2225 + .175, T(4.0), T(2.24)), loz(c + s * .23, T(1.72), .165, .3)); H.push(loz(c, T(2.13), .165, .3), loz(c, T(1.38), .1, .14)) } plate(g, w, T(4.22), T(1.1), H, .07, .02) }) }
    ring(g, S1, P, T(1.2), [[-.02, 0], [.05, .03], [.09, .1], [.09, .2]]); body(g, S1, O(.08), T(1.02), T(.46))
    ring(g, S2, P, T(.48), [[.06, 0], [.13, .04], [.16, .12], [.24, .22], [.27, .32], [.27, .48]]); if (!low) sides(g, sx, sz, .2, w => { const n = Math.round(w / .3); g.mat = S2; for (let i = 0; i < n; i++) g.ellipsoid(-w / 2 + w * (i + .5) / n, T(.27), .0, w / n * .46, .085, .045, 8, 5) })
    top(g, O(.27), h, sx / 2 - .1, sz / 2 - .1, 1, Math.max(1, Math.round(sz / .8)))
  },
  bq (g, sx, sz, h, T, low) {
    const P = rect(sx / 2, sz / 2), O = d => offP(P, d)
    body(g, S0, P, 0, T(1.18)); if (low) body(g, S1, O(.15), T(1.05), T(.34)); else body(g, S1, O(.08), T(1.05), T(.34))
    ring(g, S2, P, T(1.24), [[-.02, 0], [.27, .02], [.32, .07], [.32, .13], [.13, .23]])
    // corbels under the string, ribs above it
    const Q = [[0, 0], [.27, 0], [.27, -.12], [.24, -.19], [.17, -.22], [.17, -.34], [.14, -.41], [.07, -.46], [0, -.47]], cb = (x, w) => { if (low) { g.mat = S1; g.bx(x - w / 2, T(1.62), 0, x + w / 2, T(1.23), .2, 0, 's'); return } g.mat = S1; g.push(M4.mul(M4.t(x - w / 2, T(1.23), 0), M4.basis([0, 0, 1], [0, 1, 0], [-1, 0, 0]))); g.extrude(Q, null, -w, 0, { bevel: .015, back: true, crease: 30 }); g.pop() }
    sides(g, sx, sz, 0, w => { const n = Math.max(2, Math.round(w / .7) + 1); for (let i = 0; i < n; i++) cb(-w / 2 + .17 + (w - .34) * i / (n - 1), .3); if (!low) { g.mat = S1; const m = n; for (let i = 0; i < m; i++) { const x = -w / 2 + .1 + (w - .2) * i / (m - 1); g.bx(x - .11, T(1.03), .06, x + .11, T(.34), .17, .016, 's') } } })
    ring(g, S2, P, T(.37), [[.06, 0], [.4, .0], [.46, .05], [.46, .11], [.39, .2], [.28, .3], [.14, .37]]); top(g, O(.14), h, sx / 2, sz / 2, Math.max(1, Math.round(sx / .8)), Math.max(1, Math.round(sz / .8)))
  },
  sw (g, sx, sz, h, T, low, o) {
    const b = o.b ?? .36, L = sx - 2 * b, P = bowed(L, sz, b, low ? 4 : 8), O = d => offP(P, d), n = o.n || 3
    body(g, S0, O(-.02), 0, T(4.6)); ring(g, S2, P, T(4.7), [[-.03, 0], [.03, .02], [.1, .08], [.1, .13], [-.01, .2]]); body(g, S1, P, T(4.52), T(3.7)); ring(g, S2, P, T(3.8), [[-.01, 0], [.07, .03], [.1, .09], [.06, .16], [.02, .19], [-.02, .24]])
    body(g, S1, low ? P : O(-.05), T(3.58), T(1.8))
    if (!low) {
      // openwork wheel of three scrolls on the long sides, lozenges round the bowed ends
      sides(g, L, sz, 0, w => { const R = Math.min(w, 1.72) * .47, y = T(2.69), C = []; for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const x = i * (w / 2 - .07), z = y + j * .79; C.push([[x, z], [x - i * w * .2, z], [x, z - j * .32]]) } g.mat = S1; plate(g, w, T(3.58), T(1.8), [foil(0, y, R, 4, Math.PI / 4, 6), ...C], .05, .014); for (let k = 0; k < 3; k++) { const a = Math.PI / 2 + k * TAU / 3, c = [Math.cos(a) * R * .47, Math.sin(a) * R * .47], s = scroll(c[0], y + c[1], R * .4, R * .08, a + Math.PI, 1.35, 22, k % 2 ? -1 : 1); g.tube(s.map(p => [p[0], p[1], -.012]), t => .042 - .016 * t, 6); g.ellipsoid(c[0], y + c[1], -.01, .05, .05, .04, 7, 5) } g.ellipsoid(0, y, -.01, .07, .09, .05, 8, 5) }, 0)
      const D = sz / 2, l = L / 2, r = (D * D + b * b) / (2 * b), t = Math.asin(D / r), La = 2 * t * r, nu = Math.max(3, Math.round(La / .34)), nv = 5, at = (s, u, y, d) => { const a = t - u / r; return [s * (l + b - r + (r + d) * Math.cos(a)), y, s * (r + d) * Math.sin(a)] }; g.mat = S1
      for (const s of [-1, 1]) for (let j = 0; j < 2 * nv - 1; j++) for (let i = 0; i < nu - (j % 2 ? 1 : 0); i++) { const u = La / nu * (i + (j % 2 ? 1 : .5)), y = T(3.56) + 1.74 / nv * (j / 2 + .5), a = La / nu * .47, c = 1.74 / nv * .47, m = at(s, u, y, .035), K = [at(s, u - a, y, -.045), at(s, u, y - c, -.045), at(s, u + a, y, -.045), at(s, u, y + c, -.045)]; for (let q = 0; q < 4; q++) { const A1 = K[q], B1 = K[(q + 1) % 4], e1 = [B1[0] - A1[0], B1[1] - A1[1], B1[2] - A1[2]], e2 = [m[0] - A1[0], m[1] - A1[1], m[2] - A1[2]], N = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]], ln = Math.hypot(...N), V = [A1, B1, m].map(p => g.v(...p, N[0] / ln, N[1] / ln, N[2] / ln, p[0] + p[2], p[1])); g.tri(...V) } }
    }
    ring(g, S2, P, T(1.82), [[-.01, 0], [.05, .03], [.07, .07], [-.01, .12]]); body(g, S1, P, T(1.72), T(1.3)); if (!low) sides(g, L, sz, 0, w => { g.mat = S1; for (let i = 0; i < 5; i++) { const x = -w / 2 + w * (i + .5) / 5; g.bx(x - .035, T(1.71), -.01, x + .035, T(1.31), .06, .012, 's') } }, 0)
    ring(g, S2, P, T(1.33), [[-.01, 0], [.07, .02], [.13, .08], [.13, .14], [.0, .24]])
    if (low) body(g, S1, P, T(1.1), T(.38)); else { body(g, S1, O(-.05), T(1.1), T(.38)); body(g, S1, bowed(L, sz, b).filter(p => 1), T(1.1), T(1.08)); sides(g, L, sz, 0, w => { const u = Math.min(.44, (w - .24) / n); g.mat = S1; plate(g, w, T(1.1), T(.38), Array.from({ length: n }, (_, i) => { const c = u * (i - (n - 1) / 2); return cusp(c - u / 2 + .035, c + u / 2 - .035, T(1.04), T(.47)) }), .05, .012) }, 0); ends(g, L, sz, b, T(1.1), T(.38)) }
    ring(g, S2, P, T(.41), [[-.02, 0], [.08, .03], [.17, .1], [.17, .17], [-.07, .41]]); top(g, O(-.07), h, L / 2, sz / 2 - .15, 3, 1)
  }
}
// the bowed ends of a band whose long sides carry a plate
const ends = (g, L, sz, b, y0, y1) => { const P = bowed(L, sz, b), n = 8; for (const o of [1, 1 + n + 1]) { const Q = P.slice(o, o + n + 1); if (Q.length < n + 1) Q.push(...P.slice(0, n + 1 - Q.length)); g.mat = S1; g.grid(n, 1, (u, v) => { const i = Math.min(n - 1, Math.floor(u * n + 1e-6)), k = u * n - i, a = Q[i], c = Q[i + 1]; return [a[0] + (c[0] - a[0]) * k, y0 + (y1 - y0) * v, a[1] + (c[1] - a[1]) * k] }) } }

export const chimney = (H, sx, sz, h, kind, o = {}) => { const mk = low => H.lib.get(`chm|${kind}|${sx}|${sz}|${h.toFixed(2)}|${o.n || 0}|${low ? 'lo' : ''}`, g => { KIND[kind](g, sx, sz, h, d => h - d, low, o); return { foot: null, ...(low ? {} : { lod: [mk(1), 62] }) } }); return mk(0) }
// lead round the foot, laid on the slates
const apron = (z, x, y, sx, sz) => { const g = z.g, a = sx / 2, b = sz / 2, C = [[-a, b], [a, b], [a, -b], [-a, -b]]; g.mat = M.lead; g.tint = 0xffffff; g.chart = -1
  for (let i = 0; i < 4; i++) { const p = C[i], q = C[(i + 1) % 4], l = Math.hypot(q[0] - p[0], q[1] - p[1]), d = [(q[0] - p[0]) / l, (q[1] - p[1]) / l], n = [-d[1], d[0]], N = Math.max(2, Math.ceil(l / .5)), R = Array.from({ length: N + 1 }, (_, j) => { const s = -.16 + (l + .32) * j / N, w = [x + p[0] + d[0] * s, y + p[1] + d[1] * s], h0 = E.roofAt(w[0] + n[0] * .02, w[1] + n[1] * .02), h1 = E.roofAt(w[0] + n[0] * .2, w[1] + n[1] * .2); return h0 > -50 && h1 > -50 && Math.abs(h1 - h0) < .6 ? [w, h0, h1] : null })
    for (let j = 0; j < N; j++) { const u = R[j], v = R[j + 1]; if (!u || !v || Math.abs(u[1] - v[1]) > 1) continue; const pt = (r, o, h) => [r[0][0] + n[0] * o, h, r[0][1] + n[1] * o]; g.quad(pt(u, .2, u[2] + .03), pt(v, .2, v[2] + .03), pt(v, .015, v[1] + .05), pt(u, .015, u[1] + .05)); g.quad(pt(u, .015, u[1] - .02), pt(v, .015, v[1] - .02), pt(v, .015, v[1] + .2), pt(u, .015, u[1] + .2)) } } }
export const chimneys = (H, z) => E.chimneys(H, z, chimney, CH, apron)

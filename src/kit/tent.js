// tent.js : a ceiling hung with cloth in long lobes between twisted cords (Salon; photographs 122, 126, 336, 338, 339, 367)
import { V, M4, TAU, rng } from './geo.js'
import { M } from './mats.js'
// twisted cord, .48 m long along +x, two strands
const cord = (H, lo) => H.lib.get('tentcord' + (lo ? 'L' : ''), g => {
  if (lo) { g.mat = 0xff00; g.tube([[-.245, 0, 0], [.245, 0, 0]], .034, 6, {}); return { foot: null } }
  for (let s = 0; s < 2; s++) { g.mat = 0xff00 + s; g.tube(Array.from({ length: 37 }, (_, i) => { const t = i / 36, a = s * Math.PI + t * TAU * 3; return [-.24 + .48 * t, .017 * Math.sin(a), .017 * Math.cos(a)] }), .0215, 6, { caps: false }) }
  return { foot: null, lod: [cord(H, 1), 5] }
})
// o: { x0, x1, z0, z1, seams:[fn(x)…] heights of the edges and cords from west to east, sag, mat, tint, seed, xs:[extra column positions], back:[lobes with an upper side] }
export function tent (H, r, o) {
  const g = r.g, n = o.seams.length - 1, w = (o.z1 - o.z0) / n, L = o.x1 - o.x0, R = rng(o.seed || 5), lin = (a, b, t) => a + (b - a) * t, over = []; g.chart = -1
  for (let k = 0; k < n; k++) {
    // creases: a sharp upward tuck with one steep and one long side, strongest at the cords
    const C = []; let x = o.x0 + .22; while (x < o.x1 - .15) { const s = R() < .5 ? 1 : -1, lng = R() < .68, a = R() < .5; C.push({ a: x, b: x + (R() - .5) * .34, s, ga: lng ? .06 + R() * .11 : a ? .07 + R() * .08 : 0, gb: lng ? .06 + R() * .11 : a ? 0 : .07 + R() * .08, m: lng ? .35 + R() * .65 : 0, k: .014 + R() * .02, q: .07 + R() * .11 }); x += .17 + R() * .36 }
    for (let i = 1; i < C.length; i++) C[i].b = Math.max(C[i].b, C[i - 1].b + .1)
    const amp = (c, v) => { const e = Math.sin(Math.PI * v); return lin(c.ga, c.gb, v) * ((1 - e) + e * c.m) }
    // columns of the net follow the creases
    const col = []; for (const c of C) for (const d of [-1.3, -.5, -.16, 0, .5, 1.6, 3.4]) { const e = d < 0 ? d * c.q : d * c.k; col.push([c.a + c.s * e, c.b + c.s * e]) } col.push([o.x0, o.x0], [o.x1, o.x1]); for (const e of o.xs || []) col.push([e, e])
    col.sort((p, q) => p[0] + p[1] - q[0] - q[1]); const K = [col[0]]; for (const c of col) { const p = K[K.length - 1], a = Math.min(o.x1, Math.max(c[0], p[0])), b = Math.min(o.x1, Math.max(c[1], p[1])); if (a - p[0] < .006 && b - p[1] < .006) continue; const m = Math.ceil(Math.max(a - p[0], b - p[1]) / .13); for (let i = 1; i <= m; i++) K.push([lin(p[0], a, i / m), lin(p[1], b, i / m)]) }
    const N = K.length - 1, at = u => { const f = Math.min(N - 1e-6, Math.max(0, u * N)), i = Math.floor(f), t = f - i; return [lin(K[i][0], K[i + 1][0], t), lin(K[i][1], K[i + 1][1], t)] }, S0 = o.seams[k], S1 = o.seams[k + 1], sag = o.sag * (1 + (R() - .5) * .16), nv = 13
    const Y = (x, v) => { const e = Math.min(1, (x - o.x0) / .5, (o.x1 - x) / .5); const a = S0(x), b = S1(x), t = a > b ? v : 1 - v; return Math.min(a, b) + Math.abs(a - b) * (1 - t) ** 2.7 - sag * (1 + .1 * Math.sin(x * .9 + k * 2)) * (1 - Math.abs(2 * v - 1) ** 2.8) * (.93 + .07 * e) } // drops steeply from the higher side, then runs nearly level
    const y = (x, v) => { let s = 0; for (const c of C) { const d = (x - lin(c.a, c.b, v)) * c.s; if (d > .3 || d < -.6) continue; s += amp(c, v) * (d > 0 ? Math.exp(-d / c.k) : Math.exp(d / c.q)) } const e = Math.min(1, v * 9, (1 - v) * 9, (x - o.x0) * 9, (o.x1 - x) * 9); return Y(x, v) + Math.min(.19, s) * (.25 + .75 * Math.max(0, e)) }
    const sv = v => (1 - Math.cos(Math.PI * v)) / 2 * .55 + v * .45, ln = w * 1.24
    g.mat = o.mat; g.tint = o.tint; g.grid(N, nv, (u, v) => { const q = sv(v), c = at(u), x = lin(c[0], c[1], q); return [x, y(x, q), o.z0 + w * (k + q)] }, { uvf: (u, v, p) => [p[0], (k + sv(v)) * ln] })
    if ((o.back || []).includes(k)) g.grid(40, 9, (u, v) => { const x = lin(o.x0, o.x1, u); return [x, Y(x, v) + .055 + .17 * Math.min(1, v * 9, (1 - v) * 9), o.z0 + w * (k + v)] }, { inv: true, uvf: (u, v, p) => [p[0], (k + v) * ln] })
    if (k) { const m = Math.round(L / .48), s = L / m / .48; for (let i = 0; i < m; i++) { const x0 = o.x0 + L * i / m, x1 = o.x0 + L * (i + 1) / m, a = [x0, S0(x0) - .02, o.z0 + w * k], b = [x1, S0(x1) - .02, o.z0 + w * k], d = V.norm(V.sub(b, a)); H.put(r.z, cord(H), M4.basis(V.mul(d, s), [-d[1], d[0], 0], [0, 0, 1], V.lerp(a, b, .5)), o.cord, { solid: false }) } }
  }
  g.tint = 0xffffff
}

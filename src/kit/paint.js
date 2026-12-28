// paint.js : stencilled bands on walls and painted beam ceilings. The texture 'sten' holds eight bands side by side (1/8 of the width each, 1 m long):
// 0 leaf scroll on cream, 1 green squares, 2 salmon beam with rope edges, 3 crimson leaf scroll, 4 green-brown billets, 5 olive with gold trefoils, 6 gold with leaves, 7 blue with gold lilies
import { M, MATS } from './mats.js'
import * as A from './arch.js'
import { clipLine } from './finish.js'
import { M4 } from './geo.js'
const mt = v => Array.isArray(v) ? [M[v[0]], v[1] ?? 0xffffff] : [M[v], 0xffffff], E = .004
const U = (k, t) => (k + .02 + .96 * t) / 8
// band along the walls between y0 and y1 (absolute), leaving out openings
export function band (r, y0, y1, k, o = {}) {
  const g = r.g, f = r.face, L = o.len ?? (y1 - y0) * 8 * (o.k ?? 1); g.mat = o.m ?? M.sten; g.tint = o.tint ?? 0xffffff; g.chart = -1
  for (const [s0, s1] of A.unwrap(f, A.freeS(f, y0, y1, o.pad ?? 0))) for (const e of f.E) { const a = Math.max(s0, f.S[e.i]), b = Math.min(s1, f.S[e.i + 1]); if (b - a < .02) continue; const n = Math.max(1, Math.ceil((b - a) / .6)); for (let i = 0; i < n; i++) { const sa = a + (b - a) * i / n, sb = a + (b - a) * (i + 1) / n, p = f.at(sa, e), q = f.at(sb, e), m = f.nAt((a + b) / 2, e), d = o.off ?? .004, P = (w, y) => [w[0] + m[0] * d, y, w[1] + m[1] * d], c = [P(p, y0), P(q, y0), P(q, y1), P(p, y1)], uv = [[U(k, 0), sa / L], [U(k, 0), sb / L], [U(k, 1), sb / L], [U(k, 1), sa / L]]
    const fl = (c[1][0] - c[0][0]) * m[1] - (c[1][2] - c[0][2]) * m[0]; fl < 0 ? g.quad(c[1], c[0], c[3], c[2], [uv[1], uv[0], uv[3], uv[2]]) : g.quad(...c, uv) } }
  g.tint = 0xffffff
}
// beams and joists with painted undersides. o: dir (as beams: 0 = main beams at Z positions running along X), at (absolute metres), w,h main ; jw,jh,jgap joists ; strips [..] joists in turn, bs main beam ; mat, fill
export function ceiling (r, o) {
  const g = r.g, P = r.pts, y1 = r.y1, ax = o.dir ? 0 : 1, w = o.w ?? .28, h = o.h ?? .34, jw = o.jw ?? .15, jh = o.jh ?? .17, gap = o.jgap ?? .5, lo = Math.min(...P.map(p => p[1 - ax])), hi = Math.max(...P.map(p => p[1 - ax])), B = [...o.at].sort((a, b) => a - b), pt = (c, t, y) => ax ? [t, y, c] : [c, y, t]; g.chart = -1
  const bar = (axis, c, a, b, W, H, m, k, len) => { const [mm, t] = mt(m), F = axis ? (v, s, y) => [s, y, v] : (v, s, y) => [v, y, s], n = Math.max(1, Math.ceil((b - a) / .8)); g.mat = mm; g.tint = t; for (let i = 0; i < n; i++) { const s0 = a + (b - a) * i / n, s1 = a + (b - a) * (i + 1) / n; for (const s of [-1, 1]) { const q = [F(c + s * W / 2, s0, y1 - H), F(c + s * W / 2, s1, y1 - H), F(c + s * W / 2, s1, y1), F(c + s * W / 2, s0, y1)]; (axis ? s > 0 : s < 0) ? g.quad(...q) : g.quad(q[1], q[0], q[3], q[2]) } }
    if (k === undefined || k === null) { const q = [F(c - W / 2, a, y1 - H), F(c + W / 2, a, y1 - H), F(c + W / 2, b, y1 - H), F(c - W / 2, b, y1 - H)]; axis ? g.quad(q[1], q[0], q[3], q[2]) : g.quad(...q) } else { g.mat = o.m ?? M.sten; g.tint = 0xffffff; const K = k, T = len ?? W * 8, u0 = U(K, 0), u1 = U(K, 1); for (let i = 0; i < n; i++) { const s0 = a + (b - a) * i / n, s1 = a + (b - a) * (i + 1) / n, q = [F(c - W / 2, s0, y1 - H), F(c + W / 2, s0, y1 - H), F(c + W / 2, s1, y1 - H), F(c - W / 2, s1, y1 - H)], uv = [[u0, s0 / T], [u1, s0 / T], [u1, s1 / T], [u0, s1 / T]]; axis ? g.quad(q[1], q[0], q[3], q[2], [uv[1], uv[0], uv[3], uv[2]]) : g.quad(...q, uv) } } }
  for (const [i, c] of B.entries()) for (const [a, b] of clipLine(P, ax, c)) bar(ax, c, a, b, w, h, o.mat || 'oakDk', Array.isArray(o.bs) ? o.bs[i % o.bs.length] : o.bs ?? 2, o.bl)
  const n = Math.max(1, Math.round((hi - lo) / gap)); let k = 0; for (let i = 0; i < n; i++) { const c = lo + (hi - lo) * (i + .5) / n; for (const [a, b] of clipLine(P, 1 - ax, c)) { const cut = [a, ...B.filter(v => v > a && v < b).flatMap(v => [v - w / 2, v + w / 2]), b]; for (let j = 0; j + 1 < cut.length; j += 2) if (cut[j + 1] - cut[j] > .05) bar(1 - ax, c, cut[j], cut[j + 1], jw, jh, o.jmat || o.mat || 'oakDk', (o.strips || [0, 1])[k % (o.strips || [0, 1]).length], o.jl) } k++ }
  g.tint = 0xffffff
}

// carved ornament strip along the walls between y0 and y1 (absolute). kind: a carved material name such as 'whiteEgg', 'oakAcan', 'goldBead', 'ceilGuil'
const ASP = { Egg: 2.9, Acan: 3.4, Bead: 4.5, Guil: 3.36, Carv: 1.6, Strap: 1.6 }
export function orn (r, y0, y1, kind, o = {}) {
  const g = r.g, f = r.face, mt_ = Array.isArray(kind) ? kind : [kind, 0xffffff], mat = M[mt_[0]], m = MATS[mat].m, H = y1 - y0, L = H * (ASP[(/(Egg|Acan|Bead|Guil|Carv|Strap)$/.exec(mt_[0]) || [])[1]] || 3), d = o.off ?? .01; g.mat = mat; g.tint = mt_[1]; g.chart = -1
  for (const [s0, s1] of A.unwrap(f, A.freeS(f, y0, y1, o.pad ?? 0))) for (const e of f.E) { const a = Math.max(s0, f.S[e.i]), b = Math.min(s1, f.S[e.i + 1]); if (b - a < .02) continue; const n = Math.max(1, Math.ceil((b - a) / .7)); for (let i = 0; i < n; i++) { const sa = a + (b - a) * i / n, sb = a + (b - a) * (i + 1) / n, p = f.at(sa, e), q = f.at(sb, e), nn = f.nAt((a + b) / 2, e), P = (w, y) => [w[0] + nn[0] * d, y, w[1] + nn[1] * d], c = [P(p, y0), P(q, y0), P(q, y1), P(p, y1)], uv = [[sa / L * m, 0], [sb / L * m, 0], [sb / L * m, m], [sa / L * m, m]], fl = (c[1][0] - c[0][0]) * nn[1] - (c[1][2] - c[0][2]) * nn[0]; fl < 0 ? g.quad(c[1], c[0], c[3], c[2], [uv[1], uv[0], uv[3], uv[2]]) : g.quad(...c, uv) } }
  g.tint = 0xffffff
}
// flattened figures on a plaster slab, as a relief. F wall frame, L [[mesh, x, y, turn, scale]]
export function reliefSlab (H, z, F, w, h, L, o = {}) {
  const g = z.g, pl = o.mat || M.plaster, t = o.tint ?? 0xf0e8d8; g.push(F); g.chart = -1; g.mat = pl; g.tint = t; g.bx(-w / 2, 0, 0, w / 2, h, .05, .008, 'w'); g.pop(); g.tint = 0xffffff
  for (const [m, x, y, a, s, zz] of L) { const S = [[pl, t], [pl, t], [pl, t]], k = o.k ?? .22; H.put(z, m, M4.mul(M4.mul(F, M4.t(x, y, .045 + (zz || 0))), M4.mul([1, 0, 0, 0, 1, 0, 0, 0, k, 0, 0, 0], M4.mul(M4.ry(a), M4.s(s)))), S, { solid: false }) }
}

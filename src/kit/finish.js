// finish.js : profiles, room finishes (walls, trims, floors, ceilings), openings (reveals, casings, windows, doors)
import { Geo, V, M4, TAU, at, rng } from './geo.js'
import { M } from './mats.js'
import * as A from './arch.js'
import { atticCeil, flatLoops, ceilAt } from './attic.js'
import { X, Z, inPoly } from './arch.js'
import { windowUnit, door, LEAF } from './fit.js'
import { lining } from './lining.js'

// ---------- profiles. moves: l line, v convex quarter, c hollow quarter, s swell then hollow, S hollow then swell, t bead. Solid lies left of the path, outside right
export const pf = (x, y, ...mv) => {
  const P = [[x, y]], add = (a, b) => { x = a; y = b; P.push([+a.toFixed(5), +b.toFixed(5)]) }
  const q = (dx, dy, cx, n) => { const x0 = x, y0 = y, B = (dx * dy > 0) === cx; for (let i = 1; i <= n; i++) { const a = i / n * Math.PI / 2; B ? add(x0 + dx * Math.sin(a), y0 + dy - dy * Math.cos(a)) : add(x0 + dx - dx * Math.cos(a), y0 + dy * Math.sin(a)) } }
  for (const [k, dx, dy, n = 4] of mv) {
    if (k === 'l') add(x + dx, y + dy); else if (k === 'v') q(dx, dy, true, n); else if (k === 'c') q(dx, dy, false, n)
    else if (k === 's') { q(dx / 2, dy / 2, true, n - 1); q(dx / 2, dy / 2, false, n - 1) } else if (k === 'S') { q(dx / 2, dy / 2, false, n - 1); q(dx / 2, dy / 2, true, n - 1) }
    else if (k === 't') { const x0 = x, y0 = y, l = Math.hypot(dx, dy) / 2, a0 = Math.atan2(-dy, -dx); for (let i = 1; i <= n + 2; i++) { const a = a0 + Math.PI * i / (n + 2); add(x0 + dx / 2 + l * Math.cos(a), y0 + dy / 2 + l * Math.sin(a)) } }
  }
  return P
}
export const PR = {
  skirt: (h = .2, d = .022) => pf(d, 0, ['l', 0, h - .05], ['S', -d * .7, .04, 3], ['l', -d * .3, .01]),
  skirtB: (h = .34, d = .05) => pf(d, 0, ['l', 0, h * .55], ['c', -d * .3, .02, 3], ['l', 0, h * .3 - .02], ['S', -d * .5, h * .15 - .01, 3], ['l', -d * .2, .01]),
  skirtC: (h = .32, d = .042) => pf(d - .016, 0, ['l', 0, h - .086], ['l', .016, 0], ['l', 0, .014], ['l', -.004, .003], ['S', .020 - d, .043, 5], ['l', 0, .011], ['c', -.010, .010, 3], ['l', -.008, .005]) /* plain board under a planted moulding (third floor, west side) */,
  plinth: (h = .3, d = .06) => pf(d, 0, ['l', 0, h - d], ['l', -d, d]),
  rail: (h = .07, d = .035) => pf(0, 0, ['c', d * .5, h * .35, 3], ['l', d * .15, 0], ['v', d * .35, h * .3, 3], ['l', 0, h * .1], ['v', -d * .4, h * .25, 3], ['l', -d * .6, 0]),
  crown: (h = .12, d = .1) => pf(0, 0, ['l', d * .12, 0], ['l', 0, h * .12], ['c', d * .5, h * .45, 4], ['l', d * .08, 0], ['l', 0, h * .1], ['v', d * .3, h * .25, 3], ['l', 0, h * .08], ['l', -d, 0]),
  corn: (h = .32, d = .28) => pf(0, 0, ['l', d * .05, 0], ['l', 0, h * .07], ['c', d * .16, h * .14, 3], ['l', d * .03, 0], ['l', 0, h * .15], ['l', d * .04, 0], ['v', d * .1, h * .1, 3], ['l', d * .3, 0], ['l', 0, h * .17], ['l', d * .05, 0], ['l', 0, h * .04], ['S', d * .27, h * .24, 4], ['l', 0, h * .09], ['l', -d, 0]),
  cornW: (h = .35, d = .307) => { const k = h / .35, q = d / .307; return pf(0, 0, ...[['l', .012, 0], ['l', 0, .022], ['l', .006, 0], ['t', 0, .014, 3], ['S', .034, .048, 5], ['l', .008, 0], ['l', 0, .014], ['v', .022, .024, 4], ['l', .008, 0], ['l', 0, .012], ['c', .115, .120, 8], ['l', .012, 0], ['l', 0, .012], ['S', .080, .060, 6], ['l', .010, 0], ['l', 0, .024], ['l', -.307, 0]].map(([m, x, y, n]) => [m, x * q, y * k, n])) } /* third floor, west side: small mouldings, a cove and an ogee on the ceiling (int 300, 395) */,
  bed: (h = .1, d = .07) => pf(0, 0, ['v', d, h * .7, 4], ['l', 0, h * .3], ['l', -d, 0]),
  cove: (h = .4, d = .4, n = 8) => pf(0, 0, ['c', d, h, n]),
  arch: (w = .14, d = .03) => pf(w, 0, ['l', 0, d], ['l', -w * .1, 0], ['S', -w * .22, -d * .45, 3], ['l', -w * .3, 0], ['l', 0, -d * .12], ['l', -w * .24, 0], ['v', -w * .1, -d * .3, 3], ['l', -w * .04, 0], ['l', 0, -d * .13]),
  archB: (w = .22, d = .06) => pf(w, 0, ['l', 0, d], ['l', -w * .08, 0], ['c', -w * .16, -d * .4, 3], ['l', -w * .05, 0], ['l', 0, -d * .08], ['l', -w * .28, 0], ['t', -w * .1, 0, 3], ['l', -w * .2, 0], ['c', -w * .1, -d * .4, 3], ['l', -w * .03, 0], ['l', 0, -d * .12]),
  stoneA: (w = .2, d = .05) => pf(w, 0, ['v', -w * .22, d, 4], ['l', -w * .1, 0], ['c', -w * .3, -d * .7, 4], ['l', -w * .08, 0], ['t', -w * .16, 0, 4], ['l', -w * .14, 0], ['l', 0, -d * .3]),
  hood: (h = .16, d = .16) => pf(0, 0, ['c', d * .75, h * .5, 4], ['l', d * .1, 0], ['l', 0, h * .14], ['l', d * .15, 0], ['l', 0, h * .1], ['l', -d * .3, h * .14], ['l', -d * .7, h * .12]),
  string: (h = .2, d = .12) => pf(0, 0, ['c', d * .6, h * .4, 4], ['l', d * .1, 0], ['l', 0, h * .08], ['v', d * .3, h * .22, 4], ['l', 0, h * .1], ['l', -d, h * .2]),
  // main cornice after photograph 061: hollow below, a lip that catches the light, a tall hollow above it that leans back, a fillet and a weathered top
  // string course of the front: roll and hollow below, blunt nose, long weathered top (photographs ext 153, 193, 302); h .34 deep .16
  stringG: (h = .34, d = .16) => [[0, 0], [.028, 0], [.042, .012], [.045, .03], [.036, .05], [.034, .06], [.05, .095], [.085, .125], [.132, .142], [.148, .148], [.16, .16], [.16, .178], [.146, .19], [.09, .262], [.045, .318], [.02, .335], [0, .34]].map(p => [p[0] * d / .16, p[1] * h / .34]),
  cornG: (k = 1) => [[0, 0], [.045, 0], [.045, .035], ...[1, 2, 3, 4, 5].map(i => { const a = i / 5 * Math.PI / 2; return [.045 + .315 * (1 - Math.cos(a)), .035 + .215 * Math.sin(a)] }), [.375, .235], [.42, .235], [.455, .255], [.466, .29], [.455, .325], [.43, .345], [.375, .385], [.33, .44], [.302, .51], [.295, .57], [.31, .62], [.335, .655], [.37, .665], [.376, .685], [.376, .775], [.36, .785], [0, .86]].map(p => [p[0] * k, p[1] * k]),
  cornX: (h = .42, d = .42) => pf(0, 0, ['l', d * .08, 0], ['l', 0, h * .08], ['c', d * .22, h * .2, 4], ['l', d * .05, 0], ['l', 0, h * .1], ['l', d * .28, 0], ['l', 0, h * .2], ['l', d * .04, 0], ['S', d * .3, h * .28, 5], ['l', 0, h * .06], ['l', -d * .97, h * .08]),
  shelf: (h = .05, d = .03) => pf(0, 0, ['v', d * .5, h * .4, 3], ['l', d * .5, 0], ['l', 0, h * .6], ['l', -d, 0]),
  strap: (w = .05, h = .03) => pf(w / 2, 0, ['l', 0, h * .5], ['v', -w * .28, h * .5, 3], ['l', -w * .44, 0], ['v', -w * .28, -h * .5, 3], ['l', 0, -h * .5])
}
export const area2 = P => { let s = 0; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length]; s += a[0] * b[1] - b[0] * a[1] } return s / 2 }
// move every edge of a polygon inwards by d (number or fn(edge index))
export const inset = (P, d) => {
  const n = P.length, s = area2(P) > 0 ? 1 : -1, D = typeof d === 'function' ? d : () => d, E = P.map((a, i) => { const b = P[(i + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, m = [-(b[1] - a[1]) / l * s, (b[0] - a[0]) / l * s]; return { m, c: a[0] * m[0] + a[1] * m[1] + D(i), t: [(b[0] - a[0]) / l, (b[1] - a[1]) / l] } })
  return P.map((p, i) => { const a = E[(i - 1 + n) % n], b = E[i], det = a.m[0] * b.m[1] - a.m[1] * b.m[0]; if (Math.abs(det) < .02) { const k = D(i); return [p[0] + b.m[0] * k, p[1] + b.m[1] * k] } return [(a.c * b.m[1] - b.c * a.m[1]) / det, (a.m[0] * b.c - b.m[0] * a.c) / det] })
}
// intervals of the line (axis 0: x = c varies z ; axis 1: z = c varies x) inside a polygon
export const clipLine = (P, axis, c) => { const o = 1 - axis, h = []; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length]; if ((a[axis] > c) !== (b[axis] > c)) h.push(a[o] + (b[o] - a[o]) * (c - a[axis]) / (b[axis] - a[axis])) } h.sort((x, y) => x - y); const r = []; for (let i = 0; i + 1 < h.length; i += 2) r.push([h[i], h[i + 1]]); return r }
export const bounds = P => { let a = [1e9, 1e9, -1e9, -1e9]; for (const p of P) a = [Math.min(a[0], p[0]), Math.min(a[1], p[1]), Math.max(a[2], p[0]), Math.max(a[3], p[1])]; return a }
const mt = v => Array.isArray(v) ? [M[v[0]], v[1] ?? 0xffffff] : [M[v], 0xffffff]
export const trim = (r, y, prof, mat, o = {}) => { const [m, t] = mt(mat); if (typeof prof === 'number') prof = PR.rail(prof, prof * .6); A.moulding(r.g, r.face, y, prof, m, { tint: t, ...o }) }

// ---------- ceilings
// openings may touch the walls but never leave the outline of the room
const inRoom = (r, h) => { const x = r.pts.map(p => p[0]), z = r.pts.map(p => p[1]), cl = (v, a) => Math.max(Math.min(...a) + .002, Math.min(Math.max(...a) - .002, v)); return h.map(p => [cl(p[0], x), cl(p[1], z)]) }
// mouldings only where ok(x, z) holds: the rest of the walls counts as open
export function trimIn (r, y, prof, mat, ok, o = {}) { const f = r.face, H = []; for (const e of f.E) { let a = null; const s0 = f.S[e.i], n = Math.max(2, Math.ceil(e.l / .05)); for (let i = 0; i <= n; i++) { const s = e.l * i / n, p = [e.a[0] + e.d[0] * s, e.a[1] + e.d[1] * s], bad = !ok(p[0], p[1]); if (bad && a === null) a = s; if (a !== null && (!bad || i === n)) { H.push({ cutAll: true, s0: s0 + a, s1: s0 + s, br: [], bot: () => -99, top: () => 99 }); a = null } } } const q = Object.assign(Object.create(Object.getPrototypeOf(r)), r, { face: Object.assign(Object.create(Object.getPrototypeOf(f)), f, { holes: [...f.holes, ...H] }) }); trim(q, y, prof, mat, o) }
export function plateC (r, y, mat, o = {}) { const [m, t] = mt(mat); A.plate(r.g, o.poly || r.pts, y, false, m, { tint: t, dens: o.dens, holes: o.holes }) }
// beams across a room: main beams along 'dir' (0 = beams run along x, 1 = along z), joists the other way between them
export function beams (r, o) {
  const P = r.pts, [x0, z0, x1, z1] = bounds(P), ax = o.dir ? 0 : 1, lo = ax ? z0 : x0, hi = ax ? z1 : x1, y = o.y ?? r.y1, n = o.n ?? Math.max(1, Math.round((hi - lo) / (o.gap || 2.4)) - 1), w = o.w ?? .3, h = o.h ?? .34, [m, t] = mt(o.mat || 'oakDk'), [jm, jt] = o.jmat ? mt(o.jmat) : [m, t], c = Array.from({ length: n }, (_, i) => o.at ? o.at[i] : lo + (hi - lo) * (i + 1) / (n + 1))
  const L = (axis, v, a, b, w, h, mat, tint, prof, yy = y) => A.beam(r.g, axis ? [a, yy, v] : [v, yy, a], axis ? [b, yy, v] : [v, yy, b], w, h, mat, { tint, step: 1, prof, bevel: o.bevel ?? .02 })
  if (n) for (const v of c) for (const [a, b] of clipLine(P, ax, v)) { L(ax, v, a, b, w, h, m, t, o.prof); if (o.stripe) { const [sm, st] = mt(o.stripe); for (const s of [-1, 1]) L(ax, v + s * (w / 2 - .035), a, b, .03, .006, sm, st, null, y - h + .001) } if (o.corbel) for (const [p, s] of [[a, 1], [b, -1]]) o.corbel(r, ax ? [p, y - h, v] : [v, y - h, p], ax ? [s, 0] : [0, s], w) }
  if (o.wall !== false) { const e = w * .5; trim(r, y - h, pf(0, 0, ['l', e, 0], ['l', 0, h], ['l', -e, 0]), o.mat || 'oakDk', { over: true, step: 1 }) }
  if (o.jgap) { const jw = o.jw ?? .1, jh = o.jh ?? .13, bx = 1 - ax, l2 = bx ? z0 : x0, h2 = bx ? z1 : x1, k = Math.round((h2 - l2) / o.jgap), S = [lo, ...c, hi]
    for (let i = 1; i < k; i++) { const v = l2 + (h2 - l2) * i / k; for (const [a, b] of clipLine(P, bx, v)) for (let q = 0; q + 1 < S.length; q++) { const u = Math.max(a, S[q] + (q ? w / 2 : 0)), d = Math.min(b, S[q + 1] - (q + 2 < S.length ? w / 2 : 0)); if (d - u > .1) A.beam(r.g, bx ? [u, y, v] : [v, y, u], bx ? [d, y, v] : [v, y, d], jw, jh, jm, { tint: jt, step: 2, bevel: 0 }) } } }
  return c
}
// grid of moulded beams both ways
export function coffers (r, o) {
  const P = r.pts, [x0, z0, x1, z1] = bounds(P), y = o.y ?? r.y1, nx = o.nx, nz = o.nz, w = o.w ?? .22, h = o.h ?? .26, [m, t] = mt(o.mat), pr = pf(-w / 2, 0, ['l', 0, -h * .35], ['v', w * .12, -h * .25, 3], ['l', w * .05, 0], ['l', 0, -h * .4], ['l', w * .66, 0], ['l', 0, h * .4], ['l', w * .05, 0], ['v', w * .12, h * .25, 3], ['l', 0, h * .35])
  for (let i = 1; i < nx; i++) { const v = x0 + (x1 - x0) * i / nx; for (const [a, b] of clipLine(P, 0, v)) A.beam(r.g, [v, y, a], [v, y, b], w, h, m, { tint: t, prof: pr, step: .7 }) }
  for (let i = 1; i < nz; i++) { const v = z0 + (z1 - z0) * i / nz; for (const [a, b] of clipLine(P, 1, v)) A.beam(r.g, [a, y, v], [b, y, v], w, h * .995, m, { tint: t, prof: pr, step: .7 }) }
  if (o.boss) for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) { const x = x0 + (x1 - x0) * (i + .5) / nx, z = z0 + (z1 - z0) * (j + .5) / nz; if (inPoly(P, x, z)) o.boss(x, y, z) }
}
// thin ribs following 2D lines on a flat ceiling, clipped to the room
export function ribs (r, lines, o = {}) {
  const P = o.poly || r.pts, y = o.y ?? r.y1, [m, t] = mt(o.mat || 'ceil'), pr = o.prof || PR.strap(o.w ?? .06, o.h ?? .035); r.g.mat = m; r.g.tint = t
  for (const l of lines) { let run = []; const fl = () => { if (run.length > 1) r.g.sweepF(pr, A.frames2(run, false, (x, z) => [x, y, z], (a, b) => [a, 0, b], [0, -1, 0], 1, 40), { crease: 50 }); run = [] }; for (const p of l) { if (inPoly(P, p[0], p[1])) run.push(p); else fl() } fl() }
  r.g.tint = 0xffffff
}
// barrel vault over a rectangle; dir 0 = axis along x
export function barrel (r, o) {
  const [x0, z0, x1, z1] = bounds(o.poly || r.pts), sp = o.y ?? r.y1 - o.rise, w = o.dir ? x1 - x0 : z1 - z0, k = 2 * o.rise / w, f = t => { const u = Math.abs(2 * t - 1); return o.point ? o.rise * Math.sqrt(Math.max(0, 1 - u ** 1.7)) : k >= .99 ? o.rise * Math.sqrt(Math.max(0, 1 - u * u)) : (() => { const R = (w * w / 4 + o.rise * o.rise) / (2 * o.rise); return Math.sqrt(Math.max(0, R * R - (u * w / 2) ** 2)) - (R - o.rise) })() }
  const [m, t] = mt(o.mat); A.vault(r.g, x0, z0, x1, z1, sp, (u, v) => f(o.dir ? u : v), m, { tint: t, nu: o.dir ? 18 : Math.max(2, Math.round((x1 - x0) / 1.2)), nv: o.dir ? Math.max(2, Math.round((z1 - z0) / 1.2)) : 18 })
  return { spring: sp, f }
}
// walls that lean in under the roof between dormer windows. edges: list of edge indices
export function slopes (r, edges, y, d, mat, o = {}) {
  const f = r.face, g = r.g, [m, t] = mt(mat), top = o.top ?? r.y1
  for (const i of edges) { const e = f.E[i], s0 = f.S[i], s1 = f.S[i + 1]
    for (const [a0, b0] of A.unwrap(f, A.freeS(f, y + .02, top - .02, o.pad ?? .1))) { const a = Math.max(a0, s0), b = Math.min(b0, s1); if (b - a < .1) continue
      const p = s => f.at(s, e), n = e.n, A0 = p(a), B0 = p(b), q = (P, yy, k) => [P[0] + n[0] * k, yy, P[1] + n[1] * k]; g.mat = m; g.tint = t; g.chart = g.newChart(b - a, Math.hypot(top - y, d), 1); g.quad(q(A0, y, .004), q(B0, y, .004), q(B0, top, d), q(A0, top, d)); g.chart = -1
      const N = Math.max(1, Math.round((top - y) / .6)); for (const [P, s] of [[A0, -1], [B0, 1]]) { if (P === A0 && a <= s0 + .02 || P === B0 && b >= s1 - .02) continue; const c = [e.d[0] * s, 0, e.d[1] * s]
        for (let j = 0; j < N; j++) { const u = j / N, v = (j + 1) / N, Q = [q(P, y + (top - y) * u, 0), q(P, y + (top - y) * u, d * u + .004), q(P, y + (top - y) * v, d * v), q(P, y + (top - y) * v, 0)], id = Q.map((k, z) => g.v(...k, ...c, z === 0 || z === 3 ? 0 : d * u, k[1])); const nn = V.cross(V.sub(Q[1], Q[0]), V.sub(Q[2], Q[0])); V.dot(nn, c) > 0 ? g.quadI(...id) : g.quadI(id[0], id[3], id[2], id[1]) } } } }
  g.tint = 0xffffff
}
// ---------- a whole room from a style
export function finishRoom (H, r, s) {
  const g = r.g, f = r.face, y = r.y, y1 = r.y1, B = [], cw = s.case ? s.case.w ?? .13 : .02, dens = s.dens || 1
  const dado = s.dado, fr = s.frieze; const lo = Math.min(y, f.lo) /* parts of the outline that go down below the floor level */; let a = lo, b = y1 + (r.top ? 30 : 0); r.B = B; r.sty = s; if (s.hpad) r.hpad = s.hpad /* wider free strip beside single openings: { opening: metres } */; for (const h of f.holes) if (h.op && h.op.jib === r.id) h.flush = 1 // a hidden door: mouldings and panels run right up to it
  if (s.bands) for (const [p, q, mm] of s.bands) { const [m, t] = mt(mm); B.push({ y0: p === 0 ? lo : y + p, y1: q === null ? b : y + q, mat: m, tint: t }) }
  else { if (dado) { const [m, t] = mt(dado.mat); B.push({ y0: lo, y1: y + dado.h, mat: m, tint: t }); a = y + dado.h } if (fr) { const [m, t] = mt(fr.mat); B.push({ y0: y1 - fr.h, y1: y1, mat: m, tint: t }); b = y1 - fr.h } const [m, t] = mt(s.wall || 'plaster'); B.push({ y0: a, y1: b, mat: m, tint: t }) }
  if (s.wall !== null) A.buildWall(g, f, B, { dens })
  if (dado) { if (dado.rows) { const [m, t] = mt(dado.mat); if (dado.rows.some(q => q[3] && q[3].raised)) r.relief = .026; A.panels(g, f, dado.rows.map(([p, q, w, x = {}]) => ({ y0: y + p, y1: y + q, w, ...x })), m, { ptint: t, ftint: dado.ftint, stile: dado.stile, prof: dado.prof, pad: cw + .02, rand: H.R, tint: t, each: dado.each && ((...q) => dado.each(H, r, ...q)), cols: dado.cols && ((...q) => dado.cols(r, ...q)) }) } if (dado.cap !== null) trim(r, y + dado.h - .02, dado.cap || PR.rail(.07, .04), dado.capMat || dado.mat, { pad: cw }) }
  if (s.base !== null) { const bs = s.base || {}; trim(r, y, bs.prof || PR.skirt(bs.h ?? .2, bs.d ?? .022), bs.mat || (dado ? dado.mat : 'white'), { pad: cw }) }
  if (fr && fr.rail !== null) trim(r, y1 - fr.h - .02, fr.rail || PR.rail(.05, .03), fr.railMat || fr.mat, {})
  if (s.rail) trim(r, y + s.rail.y, s.rail.prof || PR.rail(.06, .03), s.rail.mat, { pad: cw })
  if (s.corn && s.corn !== false) { const c = s.corn, h = c.h ?? .22, P = c.prof || (h > .2 ? PR.corn(h, c.d ?? h * .9) : PR.crown(h, c.d ?? h * .85)); if (!r.cells) { trim(r, y1 - h - (c.drop || 0), P, c.mat || 'white', { over: true }); if (c.dent) dentils(r, y1 - h - (c.drop || 0) + h * .24, c.dent, c.mat || 'white') } else if (s.cornA) { const L = flatLoops(r); for (const l0 of L.loops) { if (l0.length < 3) continue; const l = c.sink ? sunkLoop(r, l0, L.y, h) : l0, q = { g, face: new A.Face(r, l, { y0: y, y1: L.y }) }; trim(q, L.y - h, P, c.mat || 'white', { over: true }); if (!c.sink) corniceBack(r, l, L.y, L.y - h + P[0][1], mt(c.mat || 'white')); if (c.dent) dentils(q, L.y - h + h * .24, c.dent, c.mat || 'white') } } }
  // floor
  if (s.floor !== null) { const [m, t] = mt(s.floor || 'oakF'), hs = (r.holes || []).map(h => h.map(p => [X(p[0]), Z(p[1])])); if (s.border) { let P = r.pts.map(p => [p[0], p[1]]), k = 0; for (const [d, w, mm] of s.border) { const O = inset(P, k), I1 = inset(P, d), I2 = inset(P, d + w), [bm, bt] = mt(mm); A.plate(g, O, y, true, m, { tint: t, dens, holes: [I1] }); A.plate(g, I1, y, true, bm, { tint: bt, dens, holes: [I2] }); k = d + w } A.plate(g, inset(P, k), y, true, m, { tint: t, dens, holes: hs }) } else A.plate(g, r.pts, y, true, m, { tint: t, dens, holes: hs, rot: s.frot }) }
  // ceiling
  const c = s.ceil === undefined ? {} : s.ceil
  if (typeof c === 'function') c(r, s); else if (c) { if (r.cells) atticCeil(r, mt(c.mat || 'ceil'), c.dens ?? dens * .7, c.holes && c.holes.map(h => h.map(p => [X(p[0]), Z(p[1])])), mt(s.cheek || (s.bands ? s.bands[s.bands.length - 1][2] : s.wall) || 'plaster'), s.slope && mt(s.slope === 'wall' ? (s.bands ? s.bands[s.bands.length - 1][2] : s.wall) || 'plaster' : s.slope)); else if (!c.none) plateC(r, y1, c.mat || 'ceil', { dens: c.dens ?? dens * .7, holes: c.holes && c.holes.map(h => inRoom(r, h.map(p => [X(p[0]), Z(p[1])]))) }); if (c.beams) beams(r, c.beams); if (c.coffers) coffers(r, { mat: c.mat || 'ceil', ...c.coffers }); if (c.ribs) ribs(r, c.ribs(r), { mat: c.mat || 'ceil', ...c.ribO }) }
  if (s.more) s.more(H, r, s)
}
export function dentils (r, y, o, mat) { const w = o.w ?? .05, gap = o.gap ?? .04, h = o.h ?? .06, d = o.d ?? .05, f = r.face, g = r.g, [m, t] = mt(mat); g.mat = m; g.tint = t; const FS = A.unwrap(f, A.freeS(f, y, y + h, o.pad ?? .02)); for (const e of f.E) { if (e.open || e.l < .3) continue; const n = Math.floor((e.l - .06) / (w + gap)), s = (e.l - n * (w + gap) + gap) / 2; for (let i = 0; i < n; i++) { const k = s + i * (w + gap) + w / 2, S0 = f.S[e.i] + k; if (!FS.some(q => S0 - w / 2 >= q[0] - 1e-6 && S0 + w / 2 <= q[1] + 1e-6)) continue; const ry = Math.atan2(e.n[0], e.n[1]); g.with(at(e.a[0] + e.d[0] * k + e.n[0] * (o.off ?? .05), y, e.a[1] + e.d[1] * k + e.n[1] * (o.off ?? .05), ry), q => q.box(0, h / 2, d / 2, w, h, d, 0, 'wt')) } } g.tint = 0xffffff }
// horizontal moulding of width w on a wall in local frame F (x right, y up, z out), with returned ends
export function ledge (g, F, x0, x1, y, prof, mat, o = {}) { const [m, t] = mt(mat), bk = o.back ?? .012; g.push(F); g.mat = m; g.tint = t; const sv = g.uvr; g.uvr = true; g.sweepF(prof, A.frames2([[x0, -bk], [x0, o.z || 0], [x1, o.z || 0], [x1, -bk]], false, (x, z) => [x, y, z], (a, b) => [a, 0, b], [0, 1, 0], 1, 20, 0), { caps: false, crease: o.crease }); if (o.top !== false) { const hi = prof[prof.length - 1], d = Math.max(...prof.map(p => p[0])); if (Math.abs(prof[prof.length - 2][1] - hi[1]) < 1e-4) { const yy = y + hi[1]; g.uvr = sv; g.quad([x0 - d, yy, (o.z || 0) + d], [x1 + d, yy, (o.z || 0) + d], [x1 + d, yy, -bk], [x0 - d, yy, -bk]) } } g.uvr = sv; g.pop(); g.tint = 0xffffff }
// matrix on a wall nearest to a plan point: x right (seen from the room), y up, z into the room
export function onWall (r, px, py, y = 0, off = 0) { const f = r.face, x = X(px), z = Z(py), s = f.sOf(x, z), e = f.edgeAt(s), p = f.at(s, e), n = f.nAt(s, e); return M4.basis([n[1], 0, -n[0]], [0, 1, 0], [n[0], 0, n[1]], [p[0] + n[0] * off, r.y + y, p[1] + n[1] * off]) }
// free standing matrix from plan px, heading in degrees: 0 faces +z (east), 90 faces +x (north)
export const pos = (r, px, py, deg = 0, y = 0, s = 1) => at(X(px), r.y + y, Z(py), deg * Math.PI / 180, s)

// ---------- openings
// the cornice sinks into the slopes until its foot lies on them (its line moves outwards there; walls and the cheeks of niches keep theirs)
function sunkLoop (r, l, yf, h) {
  const n = l.length, E = l.map((a, i) => { const b = l[(i + 1) % n], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, o = [(b[1] - a[1]) / L, -(b[0] - a[0]) / L], c = ceilAt(r, (a[0] + b[0]) / 2 + o[0] * .05, (a[1] + b[1]) / 2 + o[1] * .05), s = c === null || c > yf - .015 ? 0 : (yf - c) / .05, w = s && s < 6 ? h / s - .010 : 0; return { o, w, k: a[0] * o[0] + a[1] * o[1] + w } })
  return l.map((a, i) => { const p = E[(i + n - 1) % n], e = E[i], d = p.o[0] * e.o[1] - p.o[1] * e.o[0]; return Math.abs(d) < .05 ? [a[0] + e.o[0] * e.w, a[1] + e.o[1] * e.w] : [(p.k * e.o[1] - e.k * p.o[1]) / d, (p.o[0] * e.k - e.o[0] * p.k) / d] })
}
// a cornice round the flat part of an attic ceiling is closed towards the slope behind it; where the flat part ends at a wall there is nothing to close
function corniceBack (r, l, yf, y0, [m, t]) {
  const g = r.g, n = l.length, h = yf - y0, E = l.map((a, i) => { const b = l[(i + 1) % n], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, o = [(b[1] - a[1]) / L, -(b[0] - a[0]) / L], p = [(a[0] + b[0]) / 2 + o[0] * .05, (a[1] + b[1]) / 2 + o[1] * .05], c = ceilAt(r, p[0], p[1]), s = c === null || c > yf - .015 ? 0 : (yf - c) / .05; return { a, b, o, w: s ? Math.min(.5, h / s + .012) : 0 } })
  g.chart = -1; g.mat = m; g.tint = t; const q = P => { let s = 0; for (let i = 0; i < 4; i++) { const a = P[i], b = P[(i + 1) % 4]; s += a[0] * b[1] - b[0] * a[1] } const Q = (s > 0 ? P : P.slice().reverse()).map(p => [p[0], y0, p[1]]); g.quad(...Q) }
  E.forEach((e, i) => { const p = E[(i + n - 1) % n], off = (v, k) => [v[0] + k.o[0] * k.w, v[1] + k.o[1] * k.w]; if (e.w) q([e.a, e.b, off(e.b, e), off(e.a, e)]); if (e.w && p.w && p.o[0] * e.o[1] - p.o[1] * e.o[0] > .2) q([e.a, off(e.a, p), off(off(e.a, p), e), off(e.a, e)]) }); g.tint = 0xffffff
}
const HALLISH = /hall|corr|pass|lob|walk|stair|gallery|vest|loggia/i
export function finishOpenings (H, styleOf) {
  for (const op of H.ops.values()) {
    const [a, b] = op.side; if (!a || !b) continue
    const ra = a.f.owner, rb = b.f.owner, sa = ra.shell ? null : styleOf(ra), sb = rb.shell ? null : styleOf(rb), out = ra.shell ? 0 : rb.shell ? 1 : -1, inn = out < 0 ? -1 : 1 - out, S = [sa, sb]
    const os = { ...((inn < 0 ? (sa.pri || 0) >= (sb.pri || 0) ? sa : sb : S[inn]).op || {}), ...((H.opStyle || {})[op.id] || {}) }
    if (os.custom) { os.custom(H, op); continue }
    if (op.kind === 'win') {
      const st = inn < 0 ? sa : S[inn], w = { ...(st.win || {}), ...op, ...(os.win || {}) }, zone = out >= 0 ? op.side[out].f.owner.z : a.f.owner.z
      windowUnit(H, op, { cols: w.cols, rows: w.rows, mull: w.mull, md: w.md, set: w.set ?? .2, stone: M[op.outStone || (op.inner ? 'oak' : 'limeXP')], wood: M[out >= 0 ? 'sash' : w.wood || 'oakDk'], wt: out >= 0 ? w.wto ?? 0xffffff : w.wt, gIn: op.side[1 - (out < 0 ? 0 : out)].f.owner.g, stoneIn: mt(w.stone || (op.inner ? 'oak' : 'limeP'))[0], stIn: mt(w.stone || 'limeP')[1], woodIn: mt(w.wood || 'oakDk')[0], wtIn: w.wt ?? mt(w.wood || 'oakDk')[1], glass: M.glassW, fw: w.fw, bars: w.bars, colf: w.colf, zone, french: op.french }); if (op.french) walkSill(H, op, op.side[out < 0 ? 1 : inn].f.owner.z)
      // revFrom: the outside reveal starts that many metres behind the wall face (windows at the back of a carved recess)
      const k = out < 0 ? 0 : out, g0 = op.side[k].f.owner.g, g1 = op.side[1 - k].f.owner.g, len = i => V.len(V.sub(op.P(0, i, 0), op.P(1, i, 0))), dpt = i => { const p = op.P(0, i, 0), q = op.P(1, i, 0); return Math.max(.02, Math.abs((q[0] - p[0]) * op.nv[0] + (q[2] - p[2]) * op.nv[1])) } /* walls of uneven thickness (round rooms): the reveals must still end in the plane of the glass */, sf0 = op.setFrac ?? .3, l0 = dpt(0), rf = os.revFrom, even = op.T.every((_, i) => Math.abs(dpt(i) - l0) < .004), sf = even ? sf0 : k === 0 ? i => Math.min(.98, sf0 * l0 / dpt(i)) : i => Math.max(.02, 1 - (1 - sf0) * l0 / dpt(i))
      if (op.dormer) dormerReveal(H, op, st, k, sf, M[os.outMat || 'limeXP']); else {
        const rv = s => mt(s.reveal || s.rev || (s.case ? s.case.mat : 'plaster')), two = inn < 0 && sb
        if (two && !os.outMat) { const [m, t] = rv(sa); A.reveal(g0, op, m, { from: 0, to: sf, tint: t, smat: sa.sill ? M[sa.sill] : m, stint: sa.sill ? 0xffffff : t }) } else A.reveal(g0, op, M[os.outMat || (op.inner ? 'oak' : 'limeXP')], k === 0 ? { from: rf ? i => rf / len(i) : 0, to: sf } : { from: sf, to: rf ? i => 1 - rf / len(i) : 1 })
        const st = two ? sb : S[inn] || sa, [m, t] = rv(st); A.reveal(g1, op, m, { ...(k === 0 ? { from: sf, to: 1 } : { from: 0, to: sf }), tint: t, smat: st.sill ? M[st.sill] : m, stint: st.sill ? 0xffffff : t }) }
      // a window between two rooms has the frame of each room on that room's side
      if (inn < 0) { for (const i of [0, 1]) if (S[i] && S[i].case && S[i].case.win !== false) caseOn(H, op, i, S[i]) } else if (st.case && st.case.win !== false) caseOn(H, op, 1 - k, st)
      continue
    }
    if (out >= 0) { const st = S[inn], g = op.side[inn].f.owner.g; const k = 1 - out; const rf = os.revFrom, rl = i => V.len(V.sub(op.P(0, i, 0), op.P(1, i, 0))); A.reveal(g, op, M[os.jamb || 'limeXP'], { smat: M[os.sill || 'pave'], ...(rf ? out === 0 ? { from: i => rf / rl(i) } : { to: i => 1 - rf / rl(i) } : {}) }); if (st.case) caseOn(H, op, k, st); if (op.kind === 'door') leafIn(H, op, st, os, inn); walkSill(H, op, op.side[inn].f.owner.z); continue }
    const P = (sa.pri || 0) >= (sb.pri || 0) ? 0 : 1, sp = S[P], [jm, jt] = mt(os.jamb || sp.jamb || (sp.case ? sp.case.mat : sp.wall || 'plaster')), [fm, ft] = mt(os.sill || sp.sillF || sp.floor || 'oakF')
    A.reveal(op.side[P].f.owner.g, op, jm, { tint: jt, smat: fm, stint: ft }); for (const k of [0, 1]) if (S[k].case && !(op.jib && (op.jib === true ? k === (op.jibSide ?? 0) : op.side[k].f.owner.id === op.jib)) && op.kind !== 'organ') caseOn(H, op, k, S[k])
    if (op.kind === 'door' && !os.noLeaf) { const k = leafIn(H, op, null, os, -1, S); if (k !== undefined && (!os.jamb || os.lining)) lining(H, op, k, S, mt, [jm, jt]) } walkSill(H, op, op.side[P].f.owner.z)
  }
}
export function walkSill (H, op, z) { if (op.y0 > (op.side[0].f.owner.y ?? op.y0) + .5 && op.y0 > (op.side[1].f.owner.y ?? op.y0) + .5) return; const n = op.T.length - 1, w = op.w / 2, hd = A.headAt(op), ok = t => hd(t) > op.y0 + 1.78; let ta = -w, tb = w, run = null, best = null
  // only the part of the opening under which a visitor can stand upright (sloping ceilings cut some doorways)
  for (let i = 0; i <= 40; i++) { const t = -w + 2 * w * i / 40; if (ok(t)) { run = run ? [run[0], t] : [t, t]; if (!best || run[1] - run[0] > best[1] - best[0]) best = run } else run = null }
  if (best && best[1] - best[0] > .3) { ta = best[0] > -w + 1e-6 ? best[0] + .13 : -w; tb = best[1] < w - 1e-6 ? best[1] - .13 : w; if (tb - ta < .12) { const m = (best[0] + best[1]) / 2; ta = m - .06; tb = m + .06 } }
  const q = (k, t) => { const p = t === -w ? op.side[k].pts[0] : t === w ? op.side[k].pts[n] : op.side[k].hit(t) || op.side[k].pts[t < 0 ? 0 : n]; return [p.x, p.z] }; z.walk.push({ poly: [q(0, ta), q(0, tb), q(1, tb), q(1, ta)], y: op.y0, holes: [], id: 'op:' + op.id, op: op.id }) }
function caseOn (H, op, k, st) {
  const S = op.side[k]; if (!S || S.f.owner.shell || (st.case.by && st.case.by[op.id] && st.case.by[op.id].w === 0)) return; const r = S.f.owner, c = st.case.by && st.case.by[op.id] ? { ...st.case, ...st.case.by[op.id] } : st.case, g = r.g, [m, t] = mt(c.mat || 'white'), win = op.kind === 'win', tight = win && (r.dorm || []).some(d => d.id === op.id && d.tight), w = tight ? .022 : c.w ?? .13, pr = tight ? PR.arch(.022, .012) : c.prof || (c.big ? PR.archB(w, c.d ?? .05) : PR.arch(w, c.d ?? .028)), sill = win && op.y0 > r.y + .25
  const gp = c.gap ?? .012, wp = Math.max(...pr.map(p => p[0])) /* the profile reaches in to the edge of the opening: no strip of wall beside the lining */
  A.casing(g, op, k, pr.map(p => [p[0] - gp * (1 - p[0] / wp), p[1]]), m, { tint: t, gap: gp, y0: win && !sill ? r.y : op.y0, sill: sill && c.sill === 'round' })
  if (sill && c.sill !== 'round') { const F = op.frame(k, 0); ledge(g, F, -op.w / 2 - w, op.w / 2 + w, op.y0 - .045, PR.shelf(.045, tight ? .025 : .05), c.mat || 'white') }
  if (c.cap && op.hd.rise < .02) { const F = op.frame(k, 0), y = op.y1 + w + .01, h = c.cap.h ?? .2; if (y + h + .12 < r.y1 - .05) { const x = op.w / 2 + w * .85; g.push(F); g.mat = m; g.tint = t; g.bx(-x, y - .01, -.01, x, y + h, .02, .003, 'w'); g.pop(); g.tint = 0xffffff; ledge(g, F, -x - .02, x + .02, y + h, PR.corn(c.cap.c ?? .11, c.cap.d ?? .11), c.mat || 'white') } }
}
function leafIn (H, op, st, os, inn, S) {
  let k; if (S) { const A0 = op.side[0].f.owner, B0 = op.side[1].f.owner, h0 = HALLISH.test(A0.id) || HALLISH.test(A0.name), h1 = HALLISH.test(B0.id) || HALLISH.test(B0.name); k = op.into ?? os.into ?? (h0 !== h1 ? (h0 ? 1 : 0) : A0.area > B0.area ? 0 : 1); if (S[k].noDoorIn) k = 1 - k } else k = os.into ?? inn
  const jb = S && op.jib && op.jib !== true ? [0, 1].find(q => op.side[q].f.owner.id === op.jib) : undefined; if (jb !== undefined) k = jb
  const d0 = (S ? S[k] : st).door || {}, d1 = (S ? S[1 - k] : st).door || {}, tb = d1.tint ?? 0xffffff, ta = d0.tint ?? 0xffffff
  if (op.liftD) { return } // lift gates are built with the lift
  door(H, op, { into: k, style: os.style || d0.style || d1.style || 'p6', ...(os.styleB ? { styleB: os.styleB } : !os.style && d0.style !== d1.style && (LEAF[d0.style] || LEAF[d1.style]) ? { styleB: d1.style || 'p6' } : {}), mat: os.mat || d0.mat || 'oak', matB: os.matB || d1.mat || 'oak', tint: os.tint ?? ta, tintB: os.tintB ?? tb, metal: d0.metal, pair: op.pair, open: op.open ?? os.open, jib: op.jib, name: op.name, hinge: op.hinge || os.hinge, locked: op.locked, max: op.max ?? os.max, ...(jb === undefined ? {} : { set: 0, leaf: (w, h) => jibLeaf(H, op, jb, w, h, os, os.matB || d1.mat || 'oak') }) })
  return k
}
// leaf of a door hidden in the wall of a room: flush, without frame or knob, covered with the wall's own bands, panels and mouldings. os.face {bands, rows, stile, z} replaces the wall's finish
function jibLeaf (H, op, k, w, h, os, back) {
  const S = op.side[k], r = S.f.owner, s = r.sty || H.styleOf(r), hole = r.face.holes.find(q => q.op === op), u0 = hole ? hole.s0 : 0, y0 = op.y0, zf = .025 + ((os.face && os.face.z) || 0), fc = os.face, D = fc ? { rows: fc.rows, stile: fc.stile, mat: fc.bands[0][2], cap: null } : s.dado
  // everything one sees from the room. Built twice: as the moving leaf, and (code > 0, marked in the top byte of the tint) as part of the room's wall, lit like the wall, which the viewer shows while the door is shut
  const front = (g, code) => {
    const C = t => code ? (t & 0xffffff | code << 24) >>> 0 : t, B = fc ? fc.bands.map(([a, b, m]) => ({ y0: y0 + a, y1: b === null ? 99 : y0 + b, mat: mt(m)[0], tint: mt(m)[1] })) : r.B || [], face = (x0, x1, a, b, z, m, t, uo = 0) => { if (b - a < .002 || x1 - x0 < .002) return; g.mat = m; g.tint = C(t); const q = code ? [1, 1] : [Math.max(1, Math.ceil((x1 - x0) / .15)), Math.max(1, Math.ceil((b - a) / .15))]; if (code) g.chart = g.newChart(x1 - x0, b - a, s.dens || 1); g.grid(q[0], q[1], (u, v) => [x0 + (x1 - x0) * u, a + (b - a) * v, z], { normal: () => [0, 0, 1], uvf: (u, v, p) => [u0 + uo + p[0], y0 + p[1]], lmf: (u, v, p) => [p[0] - x0, p[1] - a] }); g.chart = -1 }
    for (const b of B) if (b.mat >= 0) face(0, w, Math.max(.002, b.y0 - y0), Math.min(h, b.y1 - y0), zf, b.mat, b.tint ?? 0xffffff)
    const ring = (...q) => ringOn(g, ...q)
    if (D && D.rows) { const [m, t] = mt(D.mat), st = D.stile ?? .11; for (const [p, q, pw, x = {}] of D.rows) { const e = x.m ?? st * .8, a = (fc ? 0 : r.y - y0) + p + e, b = (fc ? 0 : r.y - y0) + q - e; if (a < .02 || b > h - .02 || b - a < .06) continue; const n = Math.max(1, Math.round((w - st) / (pw + st))), W = (w - st * (n + 1)) / n; if (W < .08) continue; for (let i = 0; i < n; i++) { const x0 = st + i * (W + st), up = x.raised && W > .3 && b - a > .3; g.mat = m; g.tint = C(t); ring(x0, x0 + W, a, b, zf, up ? A.PROF.raised : D.prof || A.PROF.panel); const c = up ? .11 : .03; face(x0 + c, x0 + W - c, a + c, b - c, zf + (up ? .02 : .004), m, D.ftint ?? 0xf0f0f0, .37 * (i + 1)) } } }
    const run = (y, prof, spec) => { const a = r.y + y - y0; if (fc || a < -.001 || a > h - .01) return; const [m, t] = mt(spec); g.mat = m; g.tint = C(t); if (typeof prof === 'number') prof = PR.rail(prof, prof * .6); const q = g.uvr; g.uvr = true; g.sweepF(prof, A.frames2([[0, zf], [w, zf]], false, (x, z) => [x, a, z], (x, z) => [x, 0, z], [0, 1, 0], 1, 20, 0), { caps: true }); g.uvr = q }
    if (D && D.cap !== null) run(D.h - .02, D.cap || PR.rail(.07, .04), D.capMat || D.mat); if (s.base !== null) { const b = s.base || {}; run(0, b.prof || PR.skirt(b.h ?? .2, b.d ?? .022), b.mat || (D ? D.mat : 'white')) } if (s.rail) run(s.rail.y, s.rail.prof || PR.rail(.06, .03), s.rail.mat)
    g.tint = 0xffffff
  }
  const ringOn = (g, x0, x1, a, b, z, prof) => { const q = g.uvr; g.uvr = true; g.sweepF(prof, A.frames2([[x0, a], [x1, a], [x1, b], [x0, b]], true, (x, y) => [x, y, z], (x, y) => [x, y, 0], [0, 0, 1], 1, 30), { closed: true }); g.uvr = q }
  if (H.want(r.id)) { const J = H.jibs ||= []; J.push(op.id); const rg = r.g, sv = [rg.mat, rg.tint, rg.chart]; rg.push(M4.mul(op.frame(k, 0), M4.t(-w / 2, op.y0, -.025))); front(rg, J.length); rg.pop();[rg.mat, rg.tint, rg.chart] = sv }
  return H.lib.get('jib|' + op.id, g => {
    const [bm, bt] = mt(back); g.chart = -1; g.mat = bm; g.tint = bt; g.bx(0, .002, -.025, w, h, zf - .002, .001, 'e'); front(g, 0)
    // the back: two plain panels and a small knob, seen from the passage
    g.push(M4.mul(M4.t(w, 0, -.025), M4.ry(Math.PI))); g.mat = bm; g.tint = bt; for (const [a, b] of [[.18, h * .42], [h * .42 + .1, h - .12]]) ringOn(g, .1, w - .1, a, b, 0, [[0, 0], [.004, .012], [.014, .014], [.024, .004], [.03, .001]]); g.mat = M.brass; g.tint = 0xffffff; g.push(M4.mul(M4.t(.06, 1.02, 0), M4.rx(Math.PI / 2))); g.lathe([[.02, 0], [.02, .004], [.007, .006], [.007, .03], [.018, .038], [.02, .05], [0, .06]], 12); g.pop(); g.pop(); g.tint = 0xffffff
    return { foot: null }
  })
}
// a dormer window sits far out beyond the wall: build a short passage (cheeks, soffit, sill)
function dormerReveal (H, op, st, k, sf, om) { const g1 = op.side[1 - k].f.owner.g, g0 = op.side[k].f.owner.g, [m, t] = mt(st.wall && !st.dormPlain ? (st.dorm || st.ceil && st.ceil.mat || 'ceil') : 'ceil'); A.reveal(g0, op, om, k === 0 ? { from: 0, to: sf } : { from: sf, to: 1 }); A.reveal(g1, op, m, { ...(k === 0 ? { from: sf, to: 1 } : { from: 0, to: sf }), tint: t, smat: M[st.sill || (st.case ? Array.isArray(st.case.mat) ? st.case.mat[0] : st.case.mat || 'white' : 'white')] }) }
export { mt }

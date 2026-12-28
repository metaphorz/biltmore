// pier.js : stone arcades indoors: arch mouldings from the springing, carved capitals and pedestals round the piers, leaf corbels
import { V, M4, bez } from './geo.js'
import { M, MATS } from './mats.js'
import * as A from './arch.js'
import { PR, mt, walkSill } from './finish.js'
import { S0 } from './furn.js'
const seg = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [-(b[1] - a[1]) / l, (b[0] - a[0]) / l, l] } // room side is on this normal when walking with the wall face
const mitres = (P, closed) => { const n = P.length, m = closed ? n : n - 1, E = Array.from({ length: m }, (_, i) => seg(P[i], P[(i + 1) % n])); return { E, m, k: P.map((_, i) => { const a = closed ? E[(i - 1 + m) % m] : E[Math.max(0, i - 1)], b = closed ? E[i % m] : E[Math.min(m - 1, i)], q = 1 + a[0] * b[0] + a[1] * b[1]; return q < .12 ? [b[0], b[1]] : [(a[0] + b[0]) / q, (a[1] + b[1]) / q] }) } }
// mouldings round a plan path. rows [d0,y0,d1,y1,mat, carved strip aspect, v0, v1, strip height]
export function ring (g, P, closed, y, rows, o = {}) {
  const { E, m, k } = mitres(P, closed), n = P.length; let s = 0; const sv = [g.mat, g.tint, g.chart]; g.chart = -1
  for (let i = 0; i < m; i++) { const j = (i + 1) % n, a = P[i], b = P[j], l = E[i][2]; if (l < .004) continue
    for (const [d0, y0, d1, y1, mat, asp, v0 = 0, v1 = 1, H] of rows) { const [mm, t] = mt(mat); g.mat = mm; g.tint = t; const p = (q, c, d, yy) => [q[0] + c[0] * d, y + yy, q[1] + c[1] * d]; let uv; if (asp) { const w = MATS[mm].m, us = w / (asp * H); uv = [[s * us, v0 * w], [(s + l) * us, v0 * w], [(s + l) * us, v1 * w], [s * us, v1 * w]] } const nq = l > 1.2 ? Math.ceil(l / .9) : 1
      for (let c = 0; c < nq; c++) { const f0 = c / nq, f1 = (c + 1) / nq, L = (u, w, f) => V.lerp(u, w, f), p0 = p(a, k[i], d0, y0), p1 = p(b, k[j], d0, y0), p2 = p(b, k[j], d1, y1), p3 = p(a, k[i], d1, y1), U = uv && [0, 1, 2, 3].map(z => { const f = z === 0 || z === 3 ? f0 : f1; return [uv[0][0] + (uv[1][0] - uv[0][0]) * f, uv[z][1]] }); g.quad(L(p0, p1, f0), L(p0, p1, f1), L(p3, p2, f1), L(p3, p2, f0), U) } }
    s += l }
  if (!closed && o.caps !== false) for (const [i, sg] of [[0, 1], [n - 1, -1]]) { const e = E[i ? m - 1 : 0], q = P[i], prof = []; for (const r of rows) { if (!prof.length) prof.push([r[0], r[1]]); prof.push([r[2], r[3]]) } prof.push([0, prof.at(-1)[1]], [0, prof[0][1]]); const u = prof.filter((p, c) => !c || Math.hypot(p[0] - prof[c - 1][0], p[1] - prof[c - 1][1]) > 1e-4); g.mat = M.limeP; g.tint = 0xffffff; const tn = [e[1], -e[0]], nn = [-tn[0] * sg, 0, -tn[1] * sg]; try { g.poly(sg > 0 ? u : u.slice().reverse(), null, (d, yy) => [q[0] + e[0] * d, y + yy, q[1] + e[1] * d], nn) } catch {} }
  [g.mat, g.tint, g.chart] = sv
}
// one carved leaf of a capital, .27 wide, .3 high, bottom at the origin, facing +z
const capLow = H => H.lib.get('capleaflow', g => { g.mat = S0; const f = [[.004, 0], [.03, .15], [.12, .27], [.14, .24]]; for (const x of [-.066, .066]) g.grid(2, 3, (u, v) => { const [z, y] = f[Math.round(v * 3)] || f[3]; return [x + (u - .5) * .12 * (1 - .4 * v), y, z + .02 * (1 - (2 * u - 1) ** 2)] }, { normal: (u, v) => V.norm([(u - .5) * 1.4, v < .7 ? .15 : .9, .8]), uvf: (u, v) => [u * .2, v * .3] }); return { foot: null } })
export const capLeaf = (H, k = 0) => H.lib.get('capleaf' + k, g => {
  g.mat = S0; const C = bez([.004, 0], [.02, .13], [.05, .27], [.115, .275], 6).concat([[.14, .262], [.142, .24]]), f = v => { const q = v * (C.length - 1), i = Math.min(C.length - 2, Math.floor(q)), t = q - i; return [C[i][0] + (C[i + 1][0] - C[i][0]) * t, C[i][1] + (C[i + 1][1] - C[i][1]) * t] }
  if (k === 0) { g.grid(6, 9, (u, v) => { const s = (u - .5) * 2, [z, y] = f(v), w = .098 * (.72 + .5 * v - .62 * v * v * v) * (1 + .16 * Math.cos(v * 25)); return [s * w, y, z + .028 * (1 - s * s) * (1 - .4 * v) - .012 * Math.cos(s * 7) ] }, { uvf: (u, v) => [u * .2, v * .3] }); g.ellipsoid(0, .245, .135, .022, .02, .018, 7, 5) } else { // beast's head among tendrils
    g.ellipsoid(0, .17, .075, .05, .058, .055, 10, 8); g.ellipsoid(0, .148, .128, .026, .022, .03, 8, 6); for (const s of [-1, 1]) { g.ellipsoid(s * .034, .222, .062, .014, .03, .014, 6, 5); g.ellipsoid(s * .02, .183, .12, .009, .008, .008, 6, 4); g.tube(bez([s * .045, .13, .05], [s * .1, .17, .09], [s * .12, .26, .07], [s * .07, .272, .11], 7), t => .02 * (1 - t * .5), 5, {}) } g.tube([[-.03, .02, .02], [0, .1, .05], [.03, .13, .06]], .03, 6, {}) }
  for (const s of [-1, 1]) { g.tube(bez([s * .1, .0, .012], [s * .16, .1, .03], [s * .15, .2, .06], [s * .118, .232, .085], 7), t => .015 * (1 - t * .3), 5, {}); g.ellipsoid(s * .118, .228, .088, .024, .024, .02, 7, 5); g.ellipsoid(s * .135, .09, .032, .018, .028, .016, 6, 5) }
  return { foot: null, lod: [capLow(H), 6] } })
const CAPROWS = (h, d) => [[0, 0, .03, .008, 'limeP'], [.03, .008, .036, .024, 'limeP'], [.036, .024, .026, .044, 'limeP'], [.026, .044, .006, .052, 'limeP'], [.006, .052, .012, h * .4, 'limeCarv'], [.012, h * .4, .05, h * .78, 'limeCarv'], [.05, h * .78, d * .8, h * .79, 'limeP'], [d * .8, h * .79, d, h * .82, 'limeP'], [d, h * .82, d, h * .9, 'limeP'], [d, h * .9, d * .86, h * .915, 'limeP'], [d * .86, h * .915, d * .86, h, 'limeP'], [d * .86, h, 0, h, 'limeP']]
export const PEDROWS = (h = 1.06, d = .06) => [[d + .045, 0, d + .045, .17, 'limeP'], [d + .045, .17, d + .02, .215, 'limeP'], [d + .02, .215, d, .25, 'limeP'], [d, .25, d, h - .15, 'lime'], [d, h - .15, d + .022, h - .135, 'limeP'], [d + .022, h - .135, d + .028, h - .1, 'limeP'], [d + .028, h - .1, d + .008, h - .08, 'limeP'], [d + .008, h - .08, d * .4, h - .045, 'limeP'], [d * .4, h - .045, d * .3, h - .01, 'limeP'], [d * .3, h - .01, 0, h, 'limeP']]
export function capital (H, z, P, closed, y, o = {}) { // y = top of the capital (springing)
  const h = o.h ?? .46, d = o.d ?? .15; ring(z.g, P, closed, y - h, CAPROWS(h, d), o); const { E, m } = mitres(P, closed), n = P.length, s = (h * .78 - .05) / .275, W = .27 * s
  for (let i = 0; i < m; i++) { const a = P[i], b = P[(i + 1) % n], [nx, nz, l] = E[i]; if (l < W * .7) continue; const c = Math.max(1, Math.round(l / W)), dx = [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; for (let q = 0; q < c; q++) { const t = l * (q + .5) / c; H.put(z, capLeaf(H, (q + i) % 5 === 2 ? 1 : 0), M4.basis([dx[0] * l / c / .27, 0, dx[1] * l / c / .27], [0, s, 0], [nx * s, 0, nz * s], [a[0] + dx[0] * t, y - h + .05, a[1] + dx[1] * t]), [[M.limeP, 0xffffff]], { solid: false }) } }
}
// ---- paths round the piers between openings that stand side by side
const span = (f, a, b) => { const L = f.L; while (b < a) b += L; const P = [f.at(((a % L) + L) % L)]; for (let q = 0; q < 2; q++) for (let i = 0; i < f.m; i++) { const s = f.S[i] + q * L; if (s > a + .01 && s < b - .01) P.push([...f.P[i]]) } P.push(f.at(((b % L) + L) % L - (b % L < 1e-6 && b > 0 ? 1e-6 : 0))); return P }
const rng2 = S => [Math.min(S.s0, S.s1), Math.max(S.s0, S.s1)]
const sideOn = (op, f) => op.side[0].f === f ? 0 : op.side[1].f === f ? 1 : -1
export function pierPath (a, b, f) { const ka = sideOn(a, f), kb = sideOn(b, f), g = a.side[1 - ka].f; const p = span(f, rng2(a.side[ka])[1], rng2(b.side[kb])[0]); if (b.side[1 - kb].f !== g) return { P: [a.side[1 - ka].f.at(rng2(a.side[1 - ka])[0]), ...p, b.side[1 - kb].f.at(rng2(b.side[1 - kb])[1])], closed: false }; return { P: [...p, ...span(g, rng2(b.side[1 - kb])[1], rng2(a.side[1 - ka])[0])], closed: true } }
export function endPath (op, f, end, x0 = .3, x1 = .3) { const k = sideOn(op, f), g = op.side[1 - k].f, [a0, a1] = rng2(op.side[k]), [b0, b1] = rng2(op.side[1 - k]); const G0 = x1 ? span(g, b0 - x1, b0) : [g.at(b0)], G1 = x1 ? span(g, b1, b1 + x1) : [g.at(b1)]; return { P: end ? [...G0, ...span(f, a1, a1 + x0)] : [...span(f, a0 - x0, a0), ...G1], closed: false } }
// arch without jamb mouldings: archivolt from the springing up
export function stoneArch (H, op, o = {}) { const a = op.side[0].f.owner; A.reveal(a.g, op, M[o.jamb || 'lime'], { smat: M[o.sill || 'flag'] }); for (const k of o.sides || [0, 1]) { const r = op.side[k].f.owner; if (!r.shell) A.casing(r.g, op, k, r.id === 'music' ? PR.archB(o.w ?? .36, o.d ?? .075).map(([w, d]) => [w, d ? d + .05 : 0]) : PR.archB(o.w ?? .36, o.d ?? .075), M.limeP, { y0: op.spring - .001, gap: 0 }) } walkSill(H, op, a.z) }
// a whole row on face f, in walking order: piers between neighbours, half piers at the ends
export function arcadeStone (H, ids, f, z, o = {}) {
  const ops = ids.map(i => H.ops.get(i)).filter(q => q && q.side[0] && q.side[1]); if (!ops.length) return; const T = []; if (!o.loop) ops.sort((p, q) => rng2(p.side[sideOn(p, f)])[0] - rng2(q.side[sideOn(q, f)])[0]); ops.forEach((q, i) => { stoneArch(H, q, o); const n = o.loop ? ops[(i + 1) % ops.length] : ops[i + 1]; if (n) { const t = pierPath(q, n, f); if (o.half) { const a = q.side[1 - sideOn(q, f)], b = n.side[1 - sideOn(n, f)], k = span(f, rng2(q.side[sideOn(q, f)])[1], rng2(n.side[sideOn(n, f)])[0]); t.P = [a.f.at(rng2(a)[0]), ...k, b.f.at(rng2(b)[1])]; t.closed = false } T.push({ ...t, y: Math.max(q.spring, n.spring) }) } })
  if (!o.loop) { if (o.ends !== 1) T.push({ ...endPath(ops[0], f, 0, o.x0, o.x1), y: ops[0].spring }); if (o.ends !== 0) T.push({ ...endPath(ops.at(-1), f, 1, o.x0, o.x1), y: ops.at(-1).spring }) }
  for (const t of T) { capital(H, z, t.P, t.closed, t.y, { h: o.h, d: o.cd }); if (o.ped !== 0) ring(z.g, t.P, t.closed, o.y ?? ops[0].y0, PEDROWS(o.ped ?? 1.06, o.pd ?? .05)) }
  return T
}
// stone corbel under a ceiling beam; back at z 0, top at y 0
export const leafCorbel = (H, w = .5, h = .5, d = .42) => H.lib.get('leafcorbel|' + [w, h, d], g => {
  g.mat = S0; g.bx(-w / 2, -.09, 0, w / 2, 0, d, .012); g.bx(-w / 2 + .03, -.12, 0, w / 2 - .03, -.09, d - .03, .008)
  g.push(M4.basis([0, 0, 1], [0, 1, 0], [-1, 0, 0], [w / 2 - .06, 0, 0])); g.extrude([[0, -h], [.05, -h], [d * .42, -h * .82], [d - .12, -h * .45], [d - .1, -.12], [0, -.12]], null, 0, w - .12, {}); g.pop()
  for (const i of [-1, 0, 1]) { const x = i * w * .31; g.tube(bez([x * .7, -h + .02, .06], [x * .8, -h * .75, d * .62], [x, -h * .42, d * .82], [x, -.17, d * 1.0], 7), t => .075 * w / .5 * (1 - t * .25), 6, { ex: 1.7 }); g.ellipsoid(x, -.175, d * .98, .062 * w / .5, .05, .05, 8, 6); if (i < 1) { g.ellipsoid(x + w * .155, -.2, d * .84, .03, .04, .03, 6, 5); g.ellipsoid(x + w * .15, -h * .55, d * .62, .035, .06, .03, 6, 5) } }
  for (const s of [-1, 1]) for (const [z, y, r] of [[.1, -h * .5, .06], [d * .5, -h * .35, .07], [d * .75, -.18, .05]]) g.ellipsoid(s * (w / 2 - .055), y, z, .03, r, r, 6, 5)
  g.ellipsoid(0, -h, .05, w * .2, .05, .05, 8, 5); return { foot: null } })

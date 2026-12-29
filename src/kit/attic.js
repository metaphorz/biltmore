// attic.js : rooms under the roof. The ceiling is worked out from the real roof planes: flat part, slopes, knee walls, recesses at the dormer windows.
// Every such room gets r.cells (convex-ish plan pieces with a plane y = ax + bz + c for the ceiling) and a new outline where the roof comes too low.
import { X, Z, PX, PZ, Face, plate } from './arch.js'
import { V } from './geo.js'
import { roofFaces } from './ext.js'
import { FLATS, ROOFS } from '../plan/roofs.js'
const EPS = 1e-6
export const polyArea = P => { let s = 0; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length]; s += a[0] * b[1] - b[0] * a[1] } return s / 2 }
// split a plan polygon by a x + b z + c >= 0 -> [kept, rest]
export function cut2 (P, a, b, c) {
  const l = Math.hypot(a, b) || 1, D = P.map(p => (a * p[0] + b * p[1] + c) / l), A = [], B = []; let pos = 0, neg = 0
  for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length], d = D[i], e = D[(i + 1) % P.length]
    if (d >= -EPS) A.push(p); if (d <= EPS) B.push(p); if (d > EPS) pos++; if (d < -EPS) neg++
    if ((d > EPS && e < -EPS) || (d < -EPS && e > EPS)) { const t = d / (d - e), m = [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]; A.push(m); B.push(m) } }
  return [pos ? clean(A) : null, neg ? clean(B) : null]
}
const clean = P => { const Q = P.filter((p, i) => { const q = P[(i + 1) % P.length]; return Math.hypot(p[0] - q[0], p[1] - q[1]) > 1e-5 }); return Q.length > 2 && Math.abs(polyArea(Q)) > 2e-4 ? Q : null }
const ev = (h, x, z) => h[0] * x + h[1] * z + h[2]
// roof facets as convex plan polygons with the plane of their straight part
let FAC = null
export function facets () {
  if (FAC) return FAC; FAC = []
  for (const F of roofFaces()) { if (F.run < .01) continue; const f = F.f, k = f ? 1 - (.8 ** 8) : 0, h2 = f ? .2 * (1 - f) + f * k : 0, v2 = f ? .2 : 0, ry = F.y1 - F.y0, run = Math.max(F.run, F.runB) /* of a twisted face the flatter side: the plane never lies over the slates */, s = ry * (1 - v2) / (run * (1 - h2)), y0 = F.y0 + ry * v2 - s * h2 * run // y = y0 + s * distance up the slope
    let P = [[F.a0[0], F.a0[2]], [F.b0[0], F.b0[2]], [F.b1[0], F.b1[2]], [F.a1[0], F.a1[2]]]; P = P.filter((p, i) => { const q = P[(i + 1) % 4]; return Math.hypot(p[0] - q[0], p[1] - q[1]) > .01 }); if (P.length < 3) continue; if (polyArea(P) < 0) P.reverse()
    FAC.push({ P, id: F.R.id, s, h: [s * F.q[0], s * F.q[1], y0 - s * (F.a0[0] * F.q[0] + F.a0[2] * F.q[1])], t: .2 * Math.sqrt(1 + s * s) }) }
  for (const f of FLATS) { if (!f.p) continue; const P = f.p.map(p => [X(p[0]), Z(p[1])]); if (polyArea(P) < 0) P.reverse(); for (const Q of convex(P)) FAC.push({ P: Q, id: f.id, s: 0, h: [0, 0, f.y], t: .25, flat: true, to: f.to }) }
  for (const R of ROOFS) { if (R.open) continue; const T = R.rings[R.rings.length - 1], P = T.map(p => [X(p[0]), Z(p[1])]); if (polyArea(P) < 0) P.reverse(); if (polyArea(P) > .05) for (const Q of convex(P)) FAC.push({ P: Q, id: R.id + 'T', s: 0, h: [0, 0, T[0][2]], t: .25, flat: true }) }
  for (const f of FAC) { f.b = [Math.min(...f.P.map(p => p[0])), Math.min(...f.P.map(p => p[1])), Math.max(...f.P.map(p => p[0])), Math.max(...f.P.map(p => p[1]))] }
  return FAC
}
// the ceiling of a stair close under the slates, for heightCeil (vaults.js): off below the roof's faces, nowhere higher than cap. at, diff: heightCeil cuts its cells exactly where two faces meet; y is the top of the walls, cut at the same places
export const underRoof = (cap, off) => {
  let F = null; const mk = (id, h, P) => ({ id, h, P, n: () => { const l = Math.hypot(h[0], 1, h[1]); return [h[0] / l, -1 / l, h[1] / l] }, uv: (x, z) => [x, z] }), top = mk('cap', [0, 0, cap]), Y = (w, x, z) => w.h[0] * x + w.h[1] * z + w.h[2]
  const over = (P, x, z) => P.every((p, i) => { const q = P[(i + 1) % P.length], dx = q[0] - p[0], dz = q[1] - p[1]; return (dx * (z - p[1]) - dz * (x - p[0])) / Math.hypot(dx, dz) > -.01 })
  const at = (x, z) => { F ||= facets().map((f, i) => mk('r' + i, [f.h[0], f.h[1], f.h[2] - off], f.P)); let w = null, y = -99; for (const f of F) if (over(f.P, x, z) && Y(f, x, z) > y) { y = Y(f, x, z); w = f } return !w || y >= cap ? top : w }
  const y = (x, z) => Y(at(x, z), x, z); y.kinks = true; return { at, diff: (a, c, x, z) => Y(a, x, z) - Y(c, x, z), y } }
// convex pieces of a simple polygon (counter-clockwise): cut at reflex corners along one of the two walls
export function convex (P) {
  P = clean(P) || P; if (polyArea(P) < 0) P = P.slice().reverse(); const n = P.length
  for (let i = 0; i < n; i++) { const a = P[(i + n - 1) % n], b = P[i], c = P[(i + 1) % n], cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]), l = Math.hypot(b[0] - a[0], b[1] - a[1]) * Math.hypot(c[0] - b[0], c[1] - b[1]); if (cr / l > -1e-3) continue
    // ray from the reflex corner along the incoming wall to the next wall it meets
    const d = [(b[0] - a[0]), (b[1] - a[1])], L = Math.hypot(...d); d[0] /= L; d[1] /= L; let best = null
    for (let j = 0; j < n; j++) { if (j === i || j === (i + n - 1) % n) continue; const p = P[j], q = P[(j + 1) % n], ex = q[0] - p[0], ez = q[1] - p[1], den = d[0] * ez - d[1] * ex; if (Math.abs(den) < 1e-9) continue; const t = ((p[0] - b[0]) * ez - (p[1] - b[1]) * ex) / den, u = ((p[0] - b[0]) * d[1] - (p[1] - b[1]) * d[0]) / den; if (t > 1e-5 && u > -1e-7 && u < 1 + 1e-7 && (!best || t < best.t)) best = { t, j, m: [b[0] + d[0] * t, b[1] + d[1] * t] } }
    if (!best) continue; const A = [best.m], B = [b]; for (let k = (best.j + 1) % n; k !== i; k = (k + 1) % n) A.push(P[k]); A.push(b); for (let k = (i + 1) % n; ; k = (k + 1) % n) { B.push(P[k]); if (k === best.j) break } B.push(best.m)
    const out = []; for (const Q of [clean(A), clean(B)]) if (Q) out.push(...convex(Q)); return out }
  return [P]
}
// outer line of a set of touching cells: directed edges that have no partner. returns {loops:[[{p,c}]], inner:[[a,b,c1,c2]]}
export function outline (cells) {
  const V0 = [], id = p => { for (let i = 0; i < V0.length; i++) if (Math.abs(V0[i][0] - p[0]) < 2e-3 && Math.abs(V0[i][1] - p[1]) < 2e-3) return i; V0.push(p); return V0.length - 1 }
  const L = cells.map(c => c.P.map(id)).map(l => l.filter((v, i) => v !== l[(i + 1) % l.length])), E = new Map()
  L.forEach((l, c) => { if (l.length < 3 || Math.abs(polyArea(l.map(i => V0[i]))) < 2e-4) return /* a cell without width would take its neighbour's partner */; for (let i = 0; i < l.length; i++) { const a = l[i], b = l[(i + 1) % l.length], A = V0[a], B = V0[b], d = [B[0] - A[0], B[1] - A[1]], len = Math.hypot(...d), T = [[0, a], [1, b]]
    V0.forEach((v, k) => { if (k === a || k === b) return; const t = ((v[0] - A[0]) * d[0] + (v[1] - A[1]) * d[1]) / (len * len), o = Math.abs((v[0] - A[0]) * d[1] - (v[1] - A[1]) * d[0]) / len; if (t > 0 && t < 1 && o < 2e-3) T.push([t, k]) }); T.sort((p, q) => p[0] - q[0])
    for (let k = 0; k + 1 < T.length; k++) { const u = T[k][1], v = T[k + 1][1]; if (u !== v) { const key = u + ',' + v; if (!E.has(key)) E.set(key, []); E.get(key).push(c) } } } })
  const inner = [], from = new Map(); for (const [k, cs] of E) { const [u, v] = k.split(',').map(Number), r = E.get(v + ',' + u); if (r && r.length) { if (u < v) inner.push([V0[u], V0[v], cs[0], r[0]]); continue } if (!from.has(u)) from.set(u, []); from.get(u).push([v, cs[0]]) }
  const loops = []; while (from.size) { const s = from.keys().next().value; let u = s, l = [], pr = null, ok = false; for (let g = 0; g < 9999; g++) { const o = from.get(u); if (!o || !o.length) break; let k = 0; if (o.length > 1 && pr !== null) { const A = V0[pr], B = V0[u], w = Math.atan2(B[1] - A[1], B[0] - A[0]); let bd = -9; o.forEach(([v], i) => { const C = V0[v]; let a = w - Math.atan2(C[1] - B[1], C[0] - B[0]); while (a <= -Math.PI) a += 2 * Math.PI; while (a > Math.PI) a -= 2 * Math.PI; if (-a > bd) { bd = -a; k = i } }) } const [v, c] = o.splice(k, 1)[0]; if (!o.length) from.delete(u); l.push({ p: V0[u], c }); pr = u; u = v; if (u === s) { ok = true; break } } if (ok && l.length > 2) loops.push(l) }
  return { loops, inner }
}
const simple = l => { let P = l.map(q => q.p), again = true; while (again) { again = false; P = P.filter((p, i) => { if (again) return true; const a = P[(i + P.length - 1) % P.length], b = P[(i + 1) % P.length], d = [b[0] - a[0], b[1] - a[1]], L = Math.hypot(...d) || 1; if (Math.abs((p[0] - a[0]) * d[1] - (p[1] - a[1]) * d[0]) / L < 1.5e-3 && (p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1] > 0) { again = true; return false } return true }) } return P }
// cells of the room below the roofs: {P, h (plane of the ceiling), flat}
// pointed vault as strips: v {along:'x'|'z', c centre line (m), a half width, y springing (absolute), rise}
export const vaultR = v => (v.a * v.a + v.rise * v.rise) / (2 * v.a)
function vaultCells (P, v) { const R = vaultR(v), tm = Math.acos((R - v.a) / R), n = v.n || 9, k = v.along === 'x' ? 1 : 0, out = []
  for (const s of [-1, 1]) for (let i = 0; i < n; i++) { const [d0, d1] = [i, i + 1].map(j => R * (1 - Math.cos(tm * j / n))), [y0, y1] = [i, i + 1].map(j => v.y + R * Math.sin(tm * j / n)), u0 = v.c + s * (v.a - d0), u1 = v.c + s * (v.a - d1), lo = Math.min(u0, u1) - (i ? 0 : s < 0 ? .3 : 0), hi = Math.max(u0, u1) + (i ? 0 : s > 0 ? .3 : 0), A = k ? [0, 1] : [1, 0]; let [Q] = cut2(P, ...A, -lo); if (Q) [Q] = cut2(Q, -A[0], -A[1], hi); if (!Q) continue; const m = (y1 - y0) / (u1 - u0), h = [0, 0, y0 - m * u0]; h[k] = m; out.push({ P: Q, h, vault: { ...v, s, R, k } }) }
  return out }
// underside of a facet above the floor y. lin { py, h, m }: the slopes that rise to the east are lined inside: h above the floor at plan line py, m = rise per metre
const under = (f, lin, y) => lin && f.s > 0 && f.h[1] > .5 * f.s ? [0, lin.m, y + lin.h - lin.m * Z(lin.py)] : [f.h[0], f.h[1], f.h[2] - f.t]
export function cellsOf (P0, y, y1, dorm, knee, vault, only, lin, skip) {
  const b = [Math.min(...P0.map(p => p[0])), Math.min(...P0.map(p => p[1])), Math.max(...P0.map(p => p[0])), Math.max(...P0.map(p => p[1]))]; let C = vault ? vaultCells(P0, vault) : [{ P: P0, h: null }]
  const add = (F, h) => { const nx = []; for (const c of C) { let cur = c.P; for (let i = 0; i < F.length && cur; i++) { const p = F[i], q = F[(i + 1) % F.length], a = -(q[1] - p[1]), d = q[0] - p[0], [In, Out] = cut2(cur, a, d, -(a * p[0] + d * p[1])); if (Out) nx.push({ ...c, P: Out }); cur = In }
    if (!cur) continue; if (!c.h) { nx.push({ P: cur, h }); continue } const [hi, lo] = cut2(cur, h[0] - c.h[0], h[1] - c.h[1], h[2] - c.h[2] - 1e-4); if (hi) nx.push({ P: hi, h }); if (lo) nx.push({ ...c, P: lo }) } C = nx }
  const kn = typeof knee === 'function' ? knee : () => knee
  if (!vault) for (const f of facets()) { if ((only && !only.test(f.id)) || (skip && skip.has(f))) continue; if (f.b[0] > b[2] || f.b[2] < b[0] || f.b[1] > b[3] || f.b[3] < b[1]) continue; add(f.P, under(f, lin, y)) }
  // a strip narrower than a hand along the edge that no roof reaches: the roof beside it runs on
  if (!vault) for (const c of C) { if (c.h || depth([c.P]) > .1) continue; let b = null; c.P.forEach((p, i) => { const q = c.P[(i + 1) % c.P.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]), m = [(p[0] + q[0]) / 2 + (q[1] - p[1]) / l * .005, (p[1] + q[1]) / 2 - (q[0] - p[0]) / l * .005], n = C.find(d => d.h && !d.lent && d.P.every((u, k) => { const w = d.P[(k + 1) % d.P.length]; return (w[0] - u[0]) * (m[1] - u[1]) - (w[1] - u[1]) * (m[0] - u[0]) >= -1e-9 })); if (n && (!b || l > b.l)) b = { l, h: n.h } }); if (b) { c.h = b.h; c.lent = true } }
  for (const d of dorm) add(d.P, [0, 0, d.y])
  const out = []; for (const c of C) { if (c.vault) { out.push(c); continue } if (!c.h) { out.push({ P: c.P, h: [0, 0, y1], flat: true, open: true }); continue } let P = c.P; if (knee) { const kk = kn(c.h); [P] = cut2(P, c.h[0], c.h[1], c.h[2] - y - kk); if (Math.abs(c.h[0]) + Math.abs(c.h[1]) < 1e-9 && c.h[2] < y + kk) P = null } if (!P) continue; if (Math.abs(c.h[0]) + Math.abs(c.h[1]) < 1e-9) { out.push({ P, h: [0, 0, Math.min(y1, c.h[2])], flat: c.h[2] >= y1 - .002 }); continue }
    const [hi, lo] = cut2(P, c.h[0], c.h[1], c.h[2] - y1); if (hi) out.push({ P: hi, h: [0, 0, y1], flat: true }); if (lo) out.push({ P: lo, h: c.h }) }
  return out
}
// a neighbour's roof or gutter that covers no more of a room than a strip as deep as a wall, along its edge, and stands higher there than the room's own roof.
// It does not shape the ceiling, which would jump up in a slot behind the slope. Narrow pieces of the room's own roof stay: they meet the next piece at the same height
const minus = (P, F) => { const o = []; let cur = P; for (let i = 0; i < F.length && cur; i++) { const p = F[i], q = F[(i + 1) % F.length], a = -(q[1] - p[1]), d = q[0] - p[0], [In, Out] = cut2(cur, a, d, -(a * p[0] + d * p[1])); if (Out) o.push(Out); cur = In } return o }
const depth = Q => { const C = Q.flat(); let L = 0; for (const a of C) for (const b of C) L = Math.max(L, Math.hypot(a[0] - b[0], a[1] - b[1])); return Q.reduce((s, P) => s + Math.abs(polyArea(P)), 0) / (L || 1) }
export function slivers (conv, lin, y, max = .3) {
  const clip = (P, f) => { let Q = P; for (let i = 0; i < f.P.length && Q; i++) { const p = f.P[i], q = f.P[(i + 1) % f.P.length], a = -(q[1] - p[1]), d = q[0] - p[0]; [Q] = cut2(Q, a, d, -(a * p[0] + d * p[1])) } return Q }
  const inC = (P, p) => { for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length]; if ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) < -1e-6) return false } return true }
  const A = conv.flat(), bx = k => [Math.min(...A.map(p => p[k])), Math.max(...A.map(p => p[k]))], [bX, bZ] = [bx(0), bx(1)], near = facets().filter(f => f.b[0] < bX[1] && f.b[2] > bX[0] && f.b[1] < bZ[1] && f.b[3] > bZ[0]), out = new Set()
  for (const f of near) { const Q = conv.map(P => clip(P, f)).filter(Boolean), H = under(f, lin, y); if (!Q.length || depth(Q) > max || Q.some(P => near.reduce((L, q) => q === f ? L : L.flatMap(R => minus(R, q.P)), [P]).some(R => depth([R]) > .1))) continue
    const rest = p => { let h = null; for (const q of near) if (q !== f && inC(q.P, p)) h = Math.max(h ?? -99, ev(under(q, lin, y), ...p)); return h }; let up = 0
    for (const P of Q) P.forEach((a, i) => { const b = P[(i + 1) % P.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = [(b[1] - a[1]) / l * .02, (a[0] - b[0]) / l * .02]; for (const t of [.02, .25, .5, .75, .98]) { const p = [0, 1].map(k => a[k] + (b[k] - a[k]) * t), o = [p[0] + n[0], p[1] + n[1]]; if (conv.some(P => inC(P, o))) up = Math.max(up, ev(H, ...p) - (rest(o) ?? 99)) } })
    if (up > .2) out.add(f) }
  return out
}
export const ceilAt = (r, x, z) => { let y = null; for (const c of r.cells) { let ok = true; for (let i = 0; i < c.P.length && ok; i++) { const p = c.P[i], q = c.P[(i + 1) % c.P.length]; if ((q[0] - p[0]) * (z - p[1]) - (q[1] - p[1]) * (x - p[0]) < -.004 * Math.hypot(q[0] - p[0], q[1] - p[1])) ok = false } if (ok) { const h = ev(c.h, x, z); y = y === null ? h : Math.max(y, h) } } return y }
export function attics (H, opt = {}, log = () => {}) {
  H.dormLog = []; const OD = new Map(); for (const d of H.dorm || []) { OD.set(d.op.id, d); if (d.two) OD.set(d.two.id, d) }
  const w0 = H.warnings.length; H.resolve(); const W = new Map() // which window belongs to which room
  for (const op of H.ops.values()) for (const k of [0, 1]) { const S = op.side[k], T = op.side[1 - k]; if (!S || S.f.owner.shell || !T || !T.f.owner.shell && !op.cutRoof) continue; const c = S.hit(0); if (!c) continue; const id = S.f.owner.id; if (!W.has(id)) W.set(id, []); W.get(id).push({ op, c: [c.x, c.z], n: [op.nv[0] * S.sg, op.nv[1] * S.sg] }) }
  for (const f of H.faces) f.holes = []; H.warnings.length = w0; const rep = []
  for (const [id, r] of H.rooms) { const o = opt[id] || {}; if (r.shell || r.top || o === 0 || opt[id] === false) continue
    const P0 = r.pts.map(p => [p[0], p[1]]), conv = convex(P0), knee = o.knee ?? 1.15, skip = o.vault ? new Set() : slivers(conv, o.lin, r.y); const base = conv.flatMap(P => cellsOf(P, r.y, r.y1, [], 0, o.vault, undefined, o.lin, skip)); if (base.every(c => c.flat)) continue
    const hAt = (x, z) => { if (o.vault) { const v = o.vault, R = vaultR(v), d = v.a - Math.abs((v.along === 'x' ? z : x) - v.c); return v.y + Math.sqrt(Math.max(0, R * R - (R - Math.max(0, d)) ** 2)) } let y = -99; for (const f of facets()) { if (skip.has(f) || x < f.b[0] || x > f.b[2] || z < f.b[1] || z > f.b[3]) continue; let ok = true; for (let i = 0; i < f.P.length && ok; i++) { const p = f.P[i], q = f.P[(i + 1) % f.P.length]; if ((q[0] - p[0]) * (z - p[1]) - (q[1] - p[1]) * (x - p[0]) < -1e-6) ok = false } if (ok) y = Math.max(y, ev(under(f, o.lin, r.y), x, z)) } return y < -90 ? r.y1 : y }
    const dorm = []; for (const w of W.get(id) || []) { const t = [-w.n[1], w.n[0]], od = OD.get(w.op.id), tight = !!od && !od.stone; const [ns, no] = w.op.notch || []; let hw = w.op.w / 2 + (ns ?? o.side ?? .26), D = Math.min(r.y1, w.op.y1 + (no ?? o.over ?? .24)); if (od) { if (tight) { hw = w.op.w / 2 + .035; D = Math.min(r.y1, w.op.y1 + .045) } else if (od.yr) { /* under the saddle roof of a stone dormer */ const off = Math.abs((w.c[0] - od.F[0]) * t[0] + (w.c[1] - od.F[1]) * t[1]); hw = Math.min(hw, od.xe - .1 - off); D = Math.min(r.y1, o.over !== undefined ? w.op.y1 + o.over : 1e9, od.yr - od.sl * (off + hw) - .22) } else { const k = Math.min(1.15, .55 + od.W * .22), a = od.W / 2 + .36 * Math.min(1.3, k) * .4, ys = w.op.y1 + .4 * k, ap = ys + od.W * .8 + .3 * k, off = Math.abs((w.c[0] - od.F[0]) * t[0] + (w.c[1] - od.F[1]) * t[1]); hw = Math.min(hw, a - .1 - off); D = Math.min(r.y1, o.over !== undefined ? w.op.y1 + o.over : 1e9, ys - .06 + (ap - ys + .01) * (1 - (off + hw) / a) - .08) } } const pt = (s, d) => [w.c[0] + t[0] * s + w.n[0] * d, w.c[1] + t[1] * s + w.n[1] * d], lo = d => Math.min(...[-hw, 0, hw].map(s => hAt(...pt(s, d)))); if (lo(.04) >= D - .02) continue; let d = .04; while (d < 5 && lo(d) < D) d += .04; const Q = [pt(-hw, -.03), pt(hw, -.03), pt(hw, d + .06), pt(-hw, d + .06)]; if (polyArea(Q) < 0) Q.reverse(); dorm.push({ P: Q, y: D, id: w.op.id, tight }); H.dormLog.push({ room: id, id: w.op.id, c: w.c, t, n: w.n, hw, y1: w.op.y1, floor: r.y, ceil: r.y1 }) }
    const cells = conv.flatMap(P => cellsOf(P, r.y, r.y1, dorm, o.vault ? 0 : knee, o.vault, undefined, o.lin, skip)), O = outline(cells), big = O.loops.map(l => ({ l, a: polyArea(l.map(q => q.p)) })).sort((a, b) => b.a - a.a); if (!big.length || big[0].a < .5) { H.warn(`attic: nothing left of ${id}`); continue }
    const L = big[0].l, N = simple(L), keep = new Set(L.map(q => q.c)); let grow = true; while (grow) { grow = false; for (const [, , a, b] of O.inner) if (keep.has(a) !== keep.has(b)) { keep.add(a); keep.add(b); grow = true } }
    // flags of the old outline survive where the new outline follows it
    const pts = N.map((p, i) => { const q = N[(i + 1) % N.length], m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; let fl = '', ey = null; r.pts.forEach((a, k) => { const b = r.pts[(k + 1) % r.pts.length], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), t = ((m[0] - a[0]) * dx + (m[1] - a[1]) * dz) / l, o = Math.abs((m[0] - a[0]) * dz - (m[1] - a[1]) * dx) / l; if (o < .004 && t > 0 && t < l && a[3]) ey = a[3]; if (o < .004 && t > 0 && t < l && (a[2] || '').includes('o')) fl += 'o'; if ((a[2] || '').includes('s') && Math.hypot(a[0] - p[0], a[1] - p[1]) < .004) fl += 's' }); return ey ? [p[0], p[1], fl, ey] : [p[0], p[1], fl] })
    r.cells = cells.filter((c, i) => keep.has(i)); r.cheeks = []; for (const [a, b, i, j] of O.inner) { if (!keep.has(i)) continue; const A = cells[i], B = cells[j], d0 = ev(A.h, ...a) - ev(B.h, ...a), d1 = ev(A.h, ...b) - ev(B.h, ...b); if (Math.abs(d0) < .012 && Math.abs(d1) < .012) continue; r.cheeks.push(d0 + d1 > 0 ? { a, b, lo: [ev(B.h, ...a), ev(B.h, ...b)], hi: [ev(A.h, ...a), ev(A.h, ...b)] } : { a: b, b: a, lo: [ev(A.h, ...b), ev(A.h, ...a)], hi: [ev(B.h, ...b), ev(B.h, ...a)] }) }
    const top = (x, z) => ceilAt(r, x, z) ?? r.y1; r.top = top; r.pts = pts; r.poly = pts.map(p => [PX(p[0]), PZ(p[1])]); r.dorm = dorm; const old = r.face, f = r.face = new Face(r, pts, { y0: r.y, y1: r.y1, top }); H.faces[H.faces.indexOf(old)] = f; r.area = Math.abs(polyArea(pts))
    // wall tops: one stretch per cell
    f.seg = []; for (let i = 0; i < L.length; i++) { const a = L[i].p, b = L[(i + 1) % L.length].p, m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; let e = null, bd = 1e9; for (const q of f.E) { const t = (m[0] - q.a[0]) * q.d[0] + (m[1] - q.a[1]) * q.d[1], o = Math.abs((m[0] - q.a[0]) * q.d[1] - (m[1] - q.a[1]) * q.d[0]); if (t > -.01 && t < q.l + .01 && o < bd) { bd = o; e = q } } const s = p => f.S[e.i] + Math.max(0, Math.min(e.l, (p[0] - e.a[0]) * e.d[0] + (p[1] - e.a[1]) * e.d[1])); f.seg.push({ s0: s(a), s1: s(b), h: cells[L[i].c].h, e: e.i }) }
    f.seg.sort((a, b) => a.s0 - b.s0); f.topAt = function (s, e) { let y = -1e9; e = e || this.edgeAt(s); const p = this.at(s, e); for (const g of this.seg) if (g.e === e.i && s >= g.s0 - 1e-4 && s <= g.s1 + 1e-4) y = Math.max(y, ev(g.h, p[0], p[1])); return y < -1e8 ? this.y1 : Math.min(this.y1, y) }
    for (const c of r.cheeks) { const L = r.y + 1.74, [p, q] = c.lo; if (Math.min(p, q) > L || Math.max(...c.hi) < r.y + .5) continue
      const at = t => [c.a[0] + (c.b[0] - c.a[0]) * t, c.a[1] + (c.b[1] - c.a[1]) * t], t = p === q ? 0 : (L - p) / (q - p), a = p > L ? at(t) : c.a, b = q > L ? at(t) : c.b, dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz); if (l < .02) continue; const n = [-dz / l * .015, dx / l * .015] // only the stretch where the lower ceiling is below the head
      r.z.block.push({ c: [[a[0] - n[0], a[1] - n[1]], [b[0] - n[0], b[1] - n[1]], [b[0] + n[0], b[1] + n[1]], [a[0] + n[0], a[1] + n[1]]], y0: Math.min(p, q), y1: Math.max(...c.hi), k: 'cheek' }) }
    const w = r.z.walk.find(q => q.id === id); if (w) { const cw = conv.flatMap(P => cellsOf(P, r.y, r.y1, dorm, o.vault ? 0 : h => 1.76 + .27 * Math.hypot(h[0], h[1]), o.vault, undefined, o.lin, skip)), l = outline(cw).loops.map(l => ({ l, a: polyArea(l.map(q => q.p)) })).filter(l => l.a > .02).sort((a, b) => b.a - a.a); if (l.length) { w.poly = simple(l[0].l); for (const q of l.slice(1)) r.z.walk.push({ ...w, poly: simple(q.l) }) } }
    rep.push(`${id} ${(Math.abs(polyArea(P0)) - r.area).toFixed(1)}/${Math.abs(polyArea(P0)).toFixed(0)}m2 ${N.length}p ${dorm.length}d ${big.length > 1 ? big.length + ' parts ' : ''}`) }
  log(rep.length, 'rooms under the roof'); return rep
}
// steps and landings under a sloping ceiling: only where a visitor can stand upright
export function headClip (H, log = () => {}) {
  let n = 0, a0 = 0, a1 = 0; for (const r of H.rooms.values()) { if (r.shell || !r.cells || !H.want(r.id)) continue; const out = []
    for (const w of r.z.walk) { if (!w.poly || w.ramp || w.op || w.y < r.y + .05) { out.push(w); continue }
      const parts = []; for (const c of r.cells) for (const Q of convex(c.P)) { let P = w.poly; if (polyArea(P) < 0) P = P.slice().reverse(); for (let i = 0; i < Q.length && P.length > 2; i++) { const p = Q[i], q = Q[(i + 1) % Q.length], dx = q[0] - p[0], dz = q[1] - p[1]; P = cut2(P, -dz, dx, dz * p[0] - dx * p[1])[0] || [] } const lim = w.y + 1.74 + .27 * Math.hypot(c.h[0], c.h[1]); if (P.length > 2) P = cut2(P, c.h[0], c.h[1], c.h[2] - lim)[0] || []; if (P.length > 2 && Math.abs(polyArea(P)) > 1e-3) parts.push(P) }
      const A = Math.abs(polyArea(w.poly)), B = parts.reduce((s, P) => s + Math.abs(polyArea(P)), 0); if (B > A * .985) { out.push(w); continue } n++; a0 += A; a1 += B; for (const P of parts) out.push({ ...w, poly: P }) }
    r.z.walk.length = 0; r.z.walk.push(...out) }
  log('steps under slopes', n, 'pieces', a0.toFixed(1), '->', a1.toFixed(1), 'm2') }
// the ceiling itself
// outline of the highest flat part of the ceiling (a cornice follows it round the slopes and into the dormers)
export function flatLoops (r) { const F = r.cells.filter(c => c.flat); if (!F.length) return { y: r.y1, loops: [] }; const y = Math.max(...F.map(c => c.h[2])); return { y, loops: outline(r.cells.filter(c => Math.abs(c.h[0]) + Math.abs(c.h[1]) < 1e-9 && Math.abs(c.h[2] - y) < .003)).loops.map(simple) } }
export function atticCeil (r, mat, dens, holes, wall, slope) {
  const g = r.g, G = new Map(); vaultGeo(g, r, slope || mat, dens); for (const c of r.cells) { if (c.vault) continue; const k = c.h.map(v => v.toFixed(3)).join(','); if (!G.has(k)) G.set(k, []); G.get(k).push(c) }
  for (const cs of G.values()) { const h = cs[0].h, sl = Math.hypot(h[0], h[1]), [m, t] = sl > 1e-6 && slope ? slope : mat, O = outline(cs).loops.map(simple), out = O.filter(P => polyArea(P) > 0), hol = O.filter(P => polyArea(P) < 0)
    for (const P of out) { const inH = hol.filter(q => P.length && inside(P, q[0])); if (sl < 1e-6) { plate(g, P, h[2], false, m, { tint: t, dens, holes: [...inH, ...(holes || []).filter(q => q.every(p => inside(P, p)))] }); continue }
      const q = [h[0] / sl, h[1] / sl], d = [-q[1], q[0]], k = Math.sqrt(1 + sl * sl), Q = P.map(p => [p[0] * d[0] + p[1] * d[1], (p[0] * q[0] + p[1] * q[1]) * k]), u0 = Math.min(...Q.map(p => p[0])), v0 = Math.min(...Q.map(p => p[1])), n = V.norm([h[0], -1, h[1]])
      g.mat = m; g.tint = t; g.chart = g.newChart(Math.max(...Q.map(p => p[0])) - u0, Math.max(...Q.map(p => p[1])) - v0, dens); g.poly(Q, null, (u, v) => { const x = d[0] * u + q[0] * v / k, z = d[1] * u + q[1] * v / k; return [x, ev(h, x, z), z] }, n, { u0, v0 }); g.chart = -1 } }
  const [wm, wt] = wall; g.mat = wm; g.tint = wt; for (const c of r.cheeks) { const l = Math.hypot(c.b[0] - c.a[0], c.b[1] - c.a[1]); if (l < .002) continue /* the first strip of a finely divided vault is only 6 mm wide */; const Hh = Math.max(c.hi[0] - c.lo[0], c.hi[1] - c.lo[1]); g.chart = g.newChart(l, Hh, dens); const A = [c.a[0], c.lo[0], c.a[1]], B = [c.b[0], c.lo[1], c.b[1]], C = [c.b[0], c.hi[1], c.b[1]], D = [c.a[0], c.hi[0], c.a[1]], n = V.norm([c.a[1] - c.b[1], 0, c.b[0] - c.a[0]]), y0 = Math.min(c.lo[0], c.lo[1]), id = [[A, 0], [B, l], [C, l], [D, 0]].map(([p, s]) => g.v(p[0], p[1], p[2], n[0], 0, n[2], s, p[1], s, p[1] - y0)); const nn = V.cross(V.sub(B, A), V.sub(c.hi[1] - c.lo[1] < 1e-3 ? D : C, A)), f = V.dot(nn, n) > 0; if (c.hi[0] - c.lo[0] < 1e-3) { f ? g.tri(id[0], id[1], id[2]) : g.tri(id[0], id[2], id[1]) } else if (c.hi[1] - c.lo[1] < 1e-3) { f ? g.tri(id[0], id[1], id[3]) : g.tri(id[0], id[3], id[1]) } else f ? g.quadI(...id) : g.quadI(id[0], id[3], id[2], id[1]) } g.chart = -1; g.tint = 0xffffff
}
// the curved strips of a pointed vault, smooth, one light map per side
function vaultGeo (g, r, [m, t], dens) {
  const V0 = r.cells.filter(c => c.vault); if (!V0.length) return; g.mat = m; g.tint = t
  for (const s of [-1, 1]) { const cs = V0.filter(c => c.vault.s === s); if (!cs.length) continue; const v = cs[0].vault, k = v.k, al = cs.flatMap(c => c.P.map(p => p[1 - k])), a0 = Math.min(...al), tm = Math.acos((v.R - v.a) / v.R); g.chart = g.newChart(Math.max(...al) - a0, v.R * tm, dens)
    for (const c of cs) { const id = c.P.map(p => { const d = Math.max(0, v.a - Math.abs(p[k] - v.c)), th = Math.acos(Math.max(-1, Math.min(1, (v.R - d) / v.R))), n = [0, -Math.sin(th), 0]; n[k ? 2 : 0] = -s * Math.cos(th); return { i: g.v(p[0], ev(c.h, p[0], p[1]), p[1], ...n, p[1 - k], v.R * th, p[1 - k] - a0, v.R * th), p } }); for (let i = 1; i + 1 < id.length; i++) { const [A, B, C] = [id[0], id[i], id[i + 1]], ar = (B.p[0] - A.p[0]) * (C.p[1] - A.p[1]) - (B.p[1] - A.p[1]) * (C.p[0] - A.p[0]); if (Math.abs(ar) < 1e-7) continue; ar > 0 ? g.tri(A.i, B.i, C.i) : g.tri(A.i, C.i, B.i) } } }
  g.chart = -1; g.tint = 0xffffff }
const inside = (P, p) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if ((a[1] > p[1]) !== (b[1] > p[1]) && p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]) c = !c } return c }

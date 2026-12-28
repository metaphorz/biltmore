// wg.js : geometry of the Winter Garden roof, shared by the glass outside and the timber inside
import { V, TAU } from './geo.js'
import { X, Z } from './arch.js'
export const C = [X(635.8), Z(283.6)], EAVE = [6.6, 3.7, 7.5], WALL = [7.3, 4.05], PR = 3.45, PY = 9.78, LY = 10.72
export const oct = (a, b) => [[b, a], [a, b], [a, -b], [b, -a], [-b, -a], [-a, -b], [-a, b], [-b, a]].map(([u, v]) => [C[0] + u, C[1] + v])
export const ring8 = (r, y) => Array.from({ length: 8 }, (_, k) => { const a = TAU * k / 8; return [C[0] + r * Math.cos(a), y, C[1] + r * Math.sin(a)] }) // k*45 degrees from +x towards +z
const E = oct(EAVE[0], EAVE[1]).map(p => [p[0], EAVE[2], p[1]]), P = ring8(PR, PY)
// sides i: corner i to i+1; even = short diagonal side. direction of its middle in steps of 45 degrees
const dir = i => (1 - i + 8) % 8
// roof patches: each {a,b (eave), c,d (top, above b and a)}; triangles have c = d
export const PATCH = []
for (let i = 0; i < 8; i++) { const a = E[i], b = E[(i + 1) % 8], k = dir(i); if (i % 2 === 0) PATCH.push({ a, b, c: P[k], d: P[k], tri: true, n: 5 }); else { const m = V.lerp(a, b, .5), q0 = P[(k + 1) % 8], q1 = P[(k + 7) % 8]; PATCH.push({ a, b: m, c: P[k], d: q0, n: 6 }, { a: m, b, c: q1, d: P[k], n: 6 }) } }
// height of the glass over a point of the plan
export const glassY = (x, z) => { for (const q of PATCH) for (const [a, b, c] of [[q.a, q.b, q.c], [q.a, q.c, q.d]]) { const d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2]); if (Math.abs(d) < 1e-6) continue; const u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / d, v = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / d; if (u > -.02 && v > -.02 && u + v < 1.02) return a[1] + (b[1] - a[1]) * u + (c[1] - a[1]) * v } return Infinity }
export const CORNERS = E, POSTS = P, side = i => ({ a: E[i], b: E[(i + 1) % 8], k: dir(i) })
export const CAP = [[4.05, 10.72], [3.0, 11.16], [1.95, 11.75], [1.05, 12.35], [.35, 12.95]]
export const bil = (q, u, v) => V.lerp(V.lerp(q.a, q.b, u), V.lerp(q.d, q.c, u), v)
// bars of a patch: [p, q, main] lines on the glass plane
export const bars = q => { const L = []; if (q.tri) { const w = V.len(V.sub(q.b, q.a)), n = q.n, e = V.norm(V.sub(q.b, q.a)), m = V.lerp(q.a, q.b, .5), up = V.sub(q.c, m); for (let i = 1; i < n; i++) { const o = (i / n - .5) * w, t = 1 - Math.abs(o) / (w / 2); if (t > .05) { const p = V.mad(m, e, o); L.push([p, V.add(p, V.mul(up, t)), 1]) } } for (let j = 1; j < 5; j++) { const t = j / 5; L.push([V.lerp(q.a, q.c, t), V.lerp(q.b, q.c, t), 0]) } } else { for (let i = 1; i < q.n; i++) L.push([bil(q, i / q.n, 0), bil(q, i / q.n, 1), 1]); for (let j = 1; j < 5; j++) L.push([bil(q, 0, j / 5), bil(q, 1, j / 5), 0]) } return L }
export const nrm = q => { const n = V.norm(V.cross(V.sub(q.b, q.a), V.sub(q.d, q.a))), m = V.norm(V.cross(V.sub(q.c, q.a), V.sub(q.d, q.b))); const k = V.len(m) > .5 ? m : n; return k[1] < 0 ? V.mul(k, -1) : k }

// skin.js : surface through a lattice of points, and open lines of plan points moved sideways
import { V } from './geo.js'

// pos(i, j): i runs along (0…n), j across the profile (0…m); the front looks along (across x along). Smooth along i; along j only where the bend stays below the crease.
// o: crease (degrees), flip (other side), tint(j)
export const skin = (g, n, m, pos, o = {}) => {
  const P = Array.from({ length: n + 1 }, (_, i) => Array.from({ length: m + 1 }, (_, j) => pos(i, j))), cr = Math.cos((o.crease ?? 38) * Math.PI / 180), s = o.flip ? -1 : 1, L = [0], Q = [0], mid = n >> 1, len = (a, b) => V.len(V.sub(a, b))
  for (let i = 1; i <= n; i++) L.push(L[i - 1] + len(P[i][m >> 1], P[i - 1][m >> 1])); for (let j = 1; j <= m; j++) Q.push(Q[j - 1] + len(P[mid][j], P[mid][j - 1]))
  const seg = (i, j) => V.norm(V.cross(V.sub(P[i][j + 1], P[i][j]), V.sub(P[Math.min(n, i + 1)][j], P[Math.max(0, i - 1)][j]))), av = (a, b) => V.dot(a, b) > cr ? V.norm(V.add(a, b)) : a, T0 = g.tint
  for (let j = 0; j < m; j++) { if (o.tint) g.tint = o.tint(j); const R = []
    for (let i = 0; i <= n; i++) { const a = seg(i, j), na = j ? av(a, seg(i, j - 1)) : a, nb = j + 1 < m ? av(a, seg(i, j + 1)) : a; R.push([g.v(...P[i][j], ...V.mul(na, s), L[i], Q[j]), g.v(...P[i][j + 1], ...V.mul(nb, s), L[i], Q[j + 1])]) }
    for (let i = 0; i < n; i++) { const [a, b] = R[i], [c, d] = R[i + 1]; o.flip ? g.quadI(a, c, d, b) : g.quadI(a, b, d, c) } }
  g.tint = T0 }
// open line of plan points moved to its left by d
export const off = (P, d) => { const n = P.length, N = []; for (let i = 0; i + 1 < n; i++) { const l = Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]); N.push([-(P[i + 1][1] - P[i][1]) / l, (P[i + 1][0] - P[i][0]) / l]) } return P.map((p, i) => { const a = N[Math.max(0, i - 1)], b = N[Math.min(n - 2, i)], q = Math.max(.35, 1 + a[0] * b[0] + a[1] * b[1]); return [p[0] + (a[0] + b[0]) / q * d, p[1] + (a[1] + b[1]) / q * d] }) }
export const mirror = P => P.map(p => [-p[0], ...p.slice(1)]).reverse()
// smooth line through the points P (Catmull-Rom), k steps between neighbours
export const thru = (P, k = 4) => { const n = P.length, R = []; for (let i = 0; i + 1 < n; i++) { const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(n - 1, i + 2)]; for (let j = 0; j < k; j++) { const t = j / k; R.push(b.map((_, q) => .5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t * t * t))) } } R.push(P[n - 1].slice()); return R }

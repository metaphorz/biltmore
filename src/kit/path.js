// path.js : while a room is being furnished, keeps a way open between its doors. A place for a piece is refused when it would cut a door off.
import { X, Z, inPoly } from './arch.js'
import { passable } from './walls.js'
const G = .11, R = .27, LOW = .38, TALL = 1.7
const seg = (x, z, a, b) => { const dx = b[0] - a[0], dz = b[1] - a[1], l = dx * dx + dz * dz, t = l ? Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / l)) : 0; return Math.hypot(x - a[0] - dx * t, z - a[1] - dz * t) }
export class Path {
  constructor (r) {
    this.r = r; const P = r.pts, xs = P.map(p => p[0]), zs = P.map(p => p[1]); this.x0 = Math.min(...xs) - .4; this.z0 = Math.min(...zs) - .4; this.w = Math.ceil((Math.max(...xs) + .4 - this.x0) / G); this.h = Math.ceil((Math.max(...zs) + .4 - this.z0) / G); this.used = new Set(); this.doors = []
    const f = r.face, ap = []; for (const q of f.holes) { if (!q.op || !passable(q.op)) continue; const m = (q.s0 + q.s1) / 2, lo = q.bot ? q.bot(m) : q.op.y0; if (lo > r.y + .5) continue; const e = f.E.find(e => m >= f.S[e.i] - 1e-6 && m <= f.S[e.i + 1] + 1e-6); if (!e) continue; const c = f.at(m, e); ap.push({ c, w: (q.s1 - q.s0) / 2, e }); this.doors.push([c[0] + e.n[0] * .32, c[1] + e.n[1] * .32]) }
    const H = (r.holes || []).map(h => h.map(p => [X(p[0]), Z(p[1])])), B = this.B = new Uint8Array(this.w * this.h)
    for (let j = 0; j < this.h; j++) for (let i = 0; i < this.w; i++) { const x = this.x0 + (i + .5) * G, z = this.z0 + (j + .5) * G; let ok = inPoly(P, x, z) && !H.some(h => inPoly(h, x, z)); if (ok) { let near = false; for (const e of f.E) if (!e.open && seg(x, z, e.a, e.b) < R) { near = true; break } if (near && !ap.some(a => Math.abs((x - a.c[0]) * a.e.d[0] + (z - a.c[1]) * a.e.d[1]) < Math.max(.08, a.w - R + .06) && Math.abs((x - a.c[0]) * a.e.n[0] + (z - a.c[1]) * a.e.n[1]) < R + .1)) ok = false } if (!ok) B[j * this.w + i] = 1 }
  }
  cells (c) { const xs = c.map(p => p[0]), zs = c.map(p => p[1]), out = [], i0 = Math.max(0, Math.floor((Math.min(...xs) - R - this.x0) / G)), i1 = Math.min(this.w - 1, Math.ceil((Math.max(...xs) + R - this.x0) / G)), j0 = Math.max(0, Math.floor((Math.min(...zs) - R - this.z0) / G)), j1 = Math.min(this.h - 1, Math.ceil((Math.max(...zs) + R - this.z0) / G)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const x = this.x0 + (i + .5) * G, z = this.z0 + (j + .5) * G; if (inPoly(c, x, z) || c.some((p, k) => seg(x, z, p, c[(k + 1) % c.length]) < R)) out.push(j * this.w + i) } return out }
  body (b) { return !b.soft && b.y0 < this.r.y + TALL && b.y1 > this.r.y + LOW }
  sync () { for (const b of this.r.z.block) { if (this.used.has(b)) continue; if (b.soft) continue; this.used.add(b); if (this.body(b)) for (const k of this.cells(b.c)) this.B[k] = 1 } }
  // region reached from the first door that is free: [cells, doors reached]
  flood (B) { const w = this.w, h = this.h, S = new Uint8Array(w * h), at = p => Math.floor((p[1] - this.z0) / G) * w + Math.floor((p[0] - this.x0) / G); let best = [0, []]; const D = this.doors.map(at); for (const s of D) { if (B[s] || S[s]) continue; const st = [s]; S[s] = 1; let n = 0; const T = new Set([s]); while (st.length) { const k = st.pop(); n++; for (const q of [k + 1, k - 1, k + w, k - w]) if (q >= 0 && q < w * h && !B[q] && !S[q]) { S[q] = 1; T.add(q); st.push(q) } } const got = D.map((d, i) => T.has(d) ? i : -1).filter(i => i >= 0); if (got.length > best[1].length || (got.length === best[1].length && n > best[0])) best = [n, got] } return best }
  // may a piece stand on plan polygon c, from height y0 to y1 (absolute)?
  ok (c, y0, y1) { if (!this.doors.length) return true; if (!this.body({ y0, y1 })) return true; this.sync(); const a = this.flood(this.B); if (!a[1].length) return true; const B = this.B.slice(), add = this.cells(c); let n = 0; for (const k of add) if (!B[k]) { B[k] = 1; n++ } const b = this.flood(B); return b[1].length >= a[1].length && b[0] >= (a[0] - n) * .8 }
}
export const pathOf = r => r.path && r.path.r === r && r.path.face === r.face ? r.path : Object.assign(r.path = new Path(r), { face: r.face })

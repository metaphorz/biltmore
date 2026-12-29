// arch.js : faces (wall surfaces), openings, mouldings, panels, floors, ceilings
import { Geo, V, M4, TAU } from './geo.js'
import { M, MATS } from './mats.js'
export const X = p => (p - 517) * .1088, Z = p => (p - 283) * .1072, SX = .1088, SZ = .1072
export const PX = x => x / .1088 + 517, PZ = z => z / .1072 + 283
const area = P => { let s = 0; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length]; s += a[0] * b[1] - b[0] * a[1] } return s / 2 }
export const inPoly = (P, x, z) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if ((a[1] > z) !== (b[1] > z) && x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]) c = !c } return c }

// arch head shapes: returns {rise, f(t)} with t in [-w/2,w/2], f = height above springing
export const HEAD = {
  flat: w => ({ rise: 0, f: () => 0, T: [-w / 2, w / 2] }),
  round: (w, n = 14) => { const r = w / 2; return { rise: r, f: t => Math.sqrt(Math.max(0, r * r - t * t)), T: Array.from({ length: n + 1 }, (_, i) => -r * Math.cos(Math.PI * i / n)) } },
  seg: (w, rise, n = 10) => { const r = w / 2, R = (r * r + rise * rise) / (2 * rise); return { rise, f: t => Math.sqrt(Math.max(0, R * R - t * t)) - (R - rise), T: Array.from({ length: n + 1 }, (_, i) => -r + w * i / n) } },
  oval: (w, rise, n = 24) => { const r = w / 2; return { rise, f: t => rise * Math.sqrt(Math.max(0, 1 - (t / r) ** 2)), T: Array.from({ length: n + 1 }, (_, i) => -r * Math.cos(Math.PI * i / n)) } },
  basket: (w, rise, n = 16) => { const r = w / 2, e = 2.35; return { rise, f: t => rise * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(t / r), e)), 1 / e), T: Array.from({ length: n + 1 }, (_, i) => -r * Math.sign(Math.cos(Math.PI * i / n)) * Math.pow(Math.abs(Math.cos(Math.PI * i / n)), .8)) } },
  point: (w, rise, n = 14) => { const r = w / 2, R = (r * r + rise * rise) / (2 * r), c = R - r; return { rise, f: t => Math.sqrt(Math.max(0, R * R - (Math.abs(t) + c) ** 2)), T: Array.from({ length: n + 1 }, (_, i) => { if (n < 20) return -r + w * i / n; const k = 2 * i / n - 1; return Math.sign(k) * (R * Math.cos(Math.acos(c / R) * (1 - Math.abs(k))) - c) }) } }, // 20 steps or more: evenly along the curve
  tudor: (w, rise, n = 14) => { const r = w / 2; return { rise, f: t => { const k = Math.abs(t) / r; return rise * (k > .8 ? .62 * Math.sqrt(Math.max(0, 1 - ((k - .8) / .2) ** 2)) : .62 + .38 * (1 - k / .8)) }, T: [-1, -.98, -.94, -.88, -.8, -.4, 0, .4, .8, .88, .94, .98, 1].map(k => k * r) } },
  // trefoil: a narrow round lobe on two flat side lobes (small windows of the entrance tower; measured in photograph ext 061: lobe .3 of the width, side lobes .15 m high, their foot .35 m under the top).
  // J: half width of the narrow lobe, where the head jumps up. Samples nearer than 4 mm are dropped (Opening.resolve)
  tref: (w, rise = .59, n = 9) => { const r = w / 2, a = r * .3, c = rise - a, m = r * .44, bw = r - m, lo = rise * .41, bh = rise * .25, th = Math.acos((a + .0046 - m) / bw), f = t => { const x = Math.abs(t); return x <= a + 1e-9 ? c + Math.sqrt(Math.max(0, a * a - x * x)) : lo + bh * Math.sqrt(Math.max(0, 1 - ((x - m) / bw) ** 2)) }, S = [r, ...Array.from({ length: n - 1 }, (_, i) => m + bw * Math.cos(th * (i + 1.2) / (n - .8))), ...Array.from({ length: n }, (_, i) => a * Math.cos(Math.PI / 2 * i / n))].filter((t, i, L) => i < 2 || L[i - 1] - t > .0043 || t === a); return { rise, f, J: a, T: [...S.map(t => -t), 0, ...S.reverse()] } },
  shoulder: (w, r0 = .18, n = 5) => { const r = w / 2; return { rise: r0, f: t => { const d = r - Math.abs(t); return d >= r0 ? r0 : Math.sqrt(Math.max(0, r0 * r0 - (r0 - d) ** 2)) }, T: [...Array.from({ length: n + 1 }, (_, i) => -r + r0 - r0 * Math.cos(Math.PI / 2 * i / n)), ...Array.from({ length: n + 1 }, (_, i) => r - r0 + r0 * Math.sin(Math.PI / 2 * i / n))] } }
}
export const headOf = o => { const h = o.head || 'flat'; if (Array.isArray(h)) return HEAD[h[0]](o.w, ...h.slice(1)); return HEAD[h](o.w) }

let FID = 0
export class Face {
  // pts [[x,z,flag]] metres; normal of an edge = (-dz,dx). flag 'o' = edge starting here is open, 's' = smooth vertex
  constructor (owner, pts, o) {
    this.id = FID++; this.owner = owner; this.closed = o.closed !== false; this.y0 = o.y0; this.y1 = o.y1; this.top = o.top || null; this.holes = []
    this.P = pts.map(p => [p[0], p[1]]); this.fl = pts.map(p => p[2] || ''); this.ey = pts.map(p => p[3] || null); const n = this.n = pts.length, m = this.m = this.closed ? n : n - 1
    this.E = []; this.S = [0]
    for (let i = 0; i < m; i++) { const a = this.P[i], b = this.P[(i + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]), d = [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; this.E.push({ i, a, b, l, d, n: [-d[1], d[0]], open: this.fl[i].includes('o'), y0: this.ey[i] ? this.ey[i][0] : this.y0, y1: this.ey[i] && this.ey[i][1] !== undefined ? this.ey[i][1] : this.y1 }); this.S.push(this.S[i] + l) }
    this.L = this.S[m]; this.lo = Math.min(...this.E.map(e => e.y0)); this.hi = Math.max(this.y1, ...this.E.map(e => e.y1))
    // vertex normals + runs
    this.runs = []; let run = null
    for (let i = 0; i < m; i++) { const sm = this.fl[i].includes('s'); if (!run || !sm || i === 0) { run = { s0: this.S[i], chart: -1, e: [] }; this.runs.push(run) } run.e.push(i); run.s1 = this.S[i + 1]; this.E[i].run = run }
    this.VN = this.P.map((_, i) => { if (!this.fl[i].includes('s')) return null; const e = this.E[(i - 1 + m) % m], f = this.E[i % m]; const x = e.n[0] + f.n[0], z = e.n[1] + f.n[1], l = Math.hypot(x, z); return [x / l, z / l] })
  }
  edgeAt (s) { let i = 0; while (i < this.m - 1 && s > this.S[i + 1]) i++; return this.E[i] }
  at (s, e) { e = e || this.edgeAt(s); const k = (s - this.S[e.i]) / e.l; return [e.a[0] + (e.b[0] - e.a[0]) * k, e.a[1] + (e.b[1] - e.a[1]) * k] }
  nAt (s, e) { e = e || this.edgeAt(s); const k = (s - this.S[e.i]) / e.l, A = this.VN[e.i] || e.n, B = this.VN[(e.i + 1) % this.n] || e.n, x = A[0] + (B[0] - A[0]) * k, z = A[1] + (B[1] - A[1]) * k, l = Math.hypot(x, z) || 1; return [x / l, z / l] }
  topAt (s, e) { if (!this.top) return (e || this.edgeAt(s)).y1; const p = this.at(s, e); return this.top(p[0], p[1]) }
  // s of nearest point (px coords helper)
  sOf (x, z) { let b = null; for (const e of this.E) { const k = Math.max(0, Math.min(e.l, (x - e.a[0]) * e.d[0] + (z - e.a[1]) * e.d[1])), d = Math.hypot(e.a[0] + e.d[0] * k - x, e.a[1] + e.d[1] * k - z); if (!b || d < b.d) b = { d, s: this.S[e.i] + k, e } } return b.s }
  ray (c, n, max, tol = .25, y = null) { let best = null; for (const e of this.E) { if (e.open || (y !== null && (y < e.y0 || y > e.y1))) continue; const q = e.n[0] * n[0] + e.n[1] * n[1]; if (q < tol) continue; const l = ((e.a[0] - c[0]) * e.n[0] + (e.a[1] - c[1]) * e.n[1]) / q; if (l < -.06 || l > max) continue; const x = c[0] + n[0] * l, z = c[1] + n[1] * l, k = (x - e.a[0]) * e.d[0] + (z - e.a[1]) * e.d[1]; if (k < -.002 || k > e.l + .002) continue; if (!best || l < best.l) best = { l, s: this.S[e.i] + Math.max(0, Math.min(e.l, k)), e } } return best }
  addHole (h) { // h {s0,s1,top(s),bot(s),br[]}
    if (h.s0 > h.s1) { const w = this.L; this.holes.push({ ...h, s1: w, sEnd: true }, { ...h, s0: 0 }) } else this.holes.push(h); return h
  }
}

export class Opening {
  constructor (id, o) { Object.assign(this, o); this.id = id; const a = o.ax === 'N' ? 0 : o.ax === 'E' ? 90 : o.ax; const r = a * Math.PI / 180; this.nv = [Math.cos(r), Math.sin(r)]; if (Math.abs(this.nv[0]) < 1e-9) this.nv[0] = 0; if (Math.abs(this.nv[1]) < 1e-9) this.nv[1] = 0; this.tv = [-this.nv[1], this.nv[0]]; this.c = [X(o.x), Z(o.y)]; this.hd = headOf(this); this.spring = this.y1 - this.hd.rise }
  topT (t) { t = Math.max(-this.w / 2, Math.min(this.w / 2, t)); return this.spring + this.hd.f(t) + (this.rake || 0) * t }
  botT (t) { return this.y0 + (this.rake || 0) * Math.max(-this.w / 2, Math.min(this.w / 2, t)) }
  resolve (faces, warn) {
    this.side = [null, null]; const mid = (this.y0 + this.y1) / 2
    for (const [k, sg] of [[0, 1], [1, -1]]) {
      const n = [this.nv[0] * sg, this.nv[1] * sg]; let best = null
      for (const f of faces) { if (this.only && this.only[k] && f.owner.id !== this.only[k]) continue; if (mid < f.lo || mid > f.hi || (f.owner.shell && (this.kind === 'door' || this.kind === 'arch') && !this.toExt)) continue; const h = f.ray(this.c, n, this.reach || 1.7, .25, mid); if (h && (!best || h.l < best.h.l)) best = { f, h } }
      // an outside wall may stand a little behind the window's plan point (the plans show the foot of the base, not the wall above it)
      if (!best && !this.lone) for (const f of faces) { if (!f.owner.shell || (this.only && this.only[k] && f.owner.id !== this.only[k]) || mid < f.lo || mid > f.hi || ((this.kind === 'door' || this.kind === 'arch') && !this.toExt)) continue; const h = f.ray([this.c[0] - n[0] * .6, this.c[1] - n[1] * .6], n, .6, .25, mid); if (h && (!best || h.l > best.h.l + .6)) best = { f, h: { ...h, l: h.l - .6 } } }
      if (!best) { if (!(this.lone)) warn(`opening ${this.id}: no face on side ${sg > 0 ? '+' : '-'}`); continue }
      const f = best.f, sp = this.splay && this.splay[k] || 1
      const hit = t => { const c = [this.c[0] + this.tv[0] * t * sp, this.c[1] + this.tv[1] * t * sp]; let b = null; for (const e of f.E) { if (e.open) continue; const q = e.n[0] * n[0] + e.n[1] * n[1]; if (q < .12) continue; const l = ((e.a[0] - c[0]) * e.n[0] + (e.a[1] - c[1]) * e.n[1]) / q, x = c[0] + n[0] * l, z = c[1] + n[1] * l, kk = (x - e.a[0]) * e.d[0] + (z - e.a[1]) * e.d[1]; if (kk < -.03 || kk > e.l + .03) continue; const d = Math.abs(l - best.h.l); if (!b || d < b.d) b = { d, s: f.S[e.i] + Math.max(0, Math.min(e.l, kk)), x, z, e } } return b && b.d < 2 ? b : null }
      const a = hit(-this.w / 2), b = hit(this.w / 2)
      if (!a || !b) { warn(`opening ${this.id}: jamb misses the wall of ${f.owner && f.owner.id}`); continue }
      this.side[k] = { f, sg, hit, sp, a, b, dep: best.h.l }
    }
    const [A, B] = this.side; let T = [...this.hd.T]
    for (const S of [A, B]) if (S) { const f = S.f; let s0 = S.a.s, s1 = S.b.s; if (s0 > s1) [s0, s1] = [s1, s0]; if (f.closed && s1 - s0 > f.L / 2) { [s0, s1] = [s1, s0]; S.wrap = true } S.s0 = s0; S.s1 = s1
      f.P.forEach((p, i) => { const s = f.S[i]; const inn = S.wrap ? s > s0 + .01 || s < s1 - .01 : s > s0 + .01 && s < s1 - .01; if (inn) T.push(((p[0] - this.c[0]) * this.tv[0] + (p[1] - this.c[1]) * this.tv[1]) / S.sp) }) }
    T = T.filter(t => Math.abs(t) <= this.w / 2 + 1e-6).sort((a, b) => a - b).filter((t, i, a) => !i || t - a[i - 1] > .004); this.T = T
    for (const S of [A, B]) if (S) {
      const f = S.f, tOf = s => { const p = f.at(s); return ((p[0] - this.c[0]) * this.tv[0] + (p[1] - this.c[1]) * this.tv[1]) / S.sp }
      S.pts = T.map(t => S.hit(t)); if (S.sp !== 1) S.full = T.map(t => ({ x: this.c[0] + this.tv[0] * t + this.nv[0] * S.sg * S.dep, z: this.c[1] + this.tv[1] * t + this.nv[1] * S.sg * S.dep })) /* flat walls only */; const bad = S.pts.some(p => !p); if (bad) { warn(`opening ${this.id}: sample misses wall`); S.pts = S.pts.map((p, i) => p || S.a) }
      if (this.noHole && this.noHole.includes(S.sg > 0 ? '+' : '-')) continue
      f.addHole({ s0: S.s0, s1: S.s1, br: S.pts.map(p => p.s), top: s => this.topT(tOf(s)), bot: this.rake ? s => this.botT(tOf(s)) : () => this.y0, op: this, side: S })
    }
  }
  // point on side k at sample i / arbitrary depth fraction
  P (k, i, y) { const p = this.side[k].pts[i]; return [p.x, y, p.z] }
  // the same at fraction f of the wall's depth. splay: [k0, k1] makes the opening narrower in the face of one side; behind that face it widens to its full width
  at (i, y, f) { const [A, B] = this.side; if (!(A.full || B.full) || f <= 0 || f >= 1) return V.lerp(this.P(0, i, y), this.P(1, i, y), f); const p = (A.full || A.pts)[i], q = (B.full || B.pts)[i]; return V.lerp([p.x, y, p.z], [q.x, y, q.z], f) }
  // local frame at depth d metres measured from side k face at centre, axis into the wall
  frame (k = 0, d = 0) { const S = this.side[k], sg = S.sg, c = S.hit(0), n = [this.nv[0] * sg, this.nv[1] * sg]; const o = [c.x - n[0] * d, 0, c.z - n[1] * d]; // x axis so that viewer on side k sees it to the right: right = up x n
    const r = [n[1], 0, -n[0]]; if (this.rake) r[1] = this.rake * (r[0] * this.tv[0] + r[2] * this.tv[1]); return M4.basis(r, [0, 1, 0], [n[0], 0, n[1]], o) }
}

// ---------- wall surfaces ----------
export function buildWall (g, f, bands, o = {}) {
  const dens = o.dens || 1
  for (const r of f.runs) if (r.chart < 0 && !r.e.every(i => f.E[i].open)) { r.y0 = Math.min(...r.e.map(i => f.E[i].y0)); r.chart = g.newChart(r.s1 - r.s0, (o.yTop || Math.max(...r.e.map(i => f.E[i].y1))) - r.y0, dens) }
  for (const e of f.E) {
    if (e.open) continue
    const sa = f.S[e.i], sb = f.S[e.i + 1], H = f.holes.filter(h => h.s1 > sa + 1e-4 && h.s0 < sb - 1e-4), K = new Set([sa, sb]), add = s => { if (s > sa + .003 && s < sb - .003) K.add(s) }
    for (const h of H) { add(h.s0); add(h.s1); (h.br || []).forEach(add)
      for (const b of bands) { const br = [h.s0, ...(h.br || []), h.s1].filter(s => s >= sa - .01 && s <= sb + .01).sort((x, y) => x - y); for (let i = 0; i + 1 < br.length; i++) { let u = br[i], v = br[i + 1]; for (const fn of [h.top]) { let a = fn(u) - b.y1, c = fn(v) - b.y1; if (a * c < 0) { for (let q = 0; q < 24; q++) { const m = (u + v) / 2, z = fn(m) - b.y1; if (z * a > 0) { u = m; a = z } else v = m } add((u + v) / 2) } } } } }
    if (f.seg) { for (const q of f.seg) if (q.e === e.i) { add(q.s0); add(q.s1) } } else if (f.top) { const n = Math.ceil(e.l / .3); for (let i = 1; i < n; i++) add(sa + e.l * i / n)
      // a top made of flat faces (underRoof): one more cut exactly where two of them meet
      if (f.top.kinks) { const L = [...K].sort((x, y) => x - y), t = s => f.topAt(s, e), off = (u, v) => Math.abs(t((u + v) / 2) - (t(u + 1e-4) + t(v - 1e-4)) / 2); for (let i = 0; i + 1 < L.length; i++) { let u = L[i], v = L[i + 1]; if (off(u, v) < 5e-4) continue; for (let q = 0; q < 14 && v - u > .001; q++) { const m = (u + v) / 2; if (off(u, m) > off(m, v)) v = m; else u = m } add((u + v) / 2) } } }
    // where the sloping top of the wall crosses the edge of a band: without a cut there the band would stop short of the slope and leave a gap
    if (f.top) { const L = [...K].sort((x, y) => x - y); for (let i = 0; i + 1 < L.length; i++) for (const b of bands) { let u = L[i] + 1e-4, v = L[i + 1] - 1e-4, a = f.topAt(u, e) - b.y1, c = f.topAt(v, e) - b.y1; if (a * c >= 0) continue; for (let q = 0; q < 22; q++) { const m = (u + v) / 2, z = f.topAt(m, e) - b.y1; if (z * a > 0) u = m; else v = m } add((u + v) / 2) } }
    const k = [...K].sort((x, y) => x - y).filter((s, i, a) => !i || s - a[i - 1] > .0025), pc = [], Y = k.map(() => new Set())
    for (let c = 0; c + 1 < k.length; c++) {
      const u = k[c], v = k[c + 1], m = (u + v) / 2, act = H.filter(h => h.s0 < m && h.s1 > m); let iv = [[e.y0, f.topAt(u + 3e-4, e), e.y0, f.topAt(v - 3e-4, e)]] /* just inside the column: at a step in the ceiling the two sides have different heights */
      for (const h of act) { const bu = h.bot(u), bv = h.bot(v), tu = h.top(Math.max(u, h.s0)), tv = h.top(Math.min(v, h.s1)), nx = []; for (const q of iv) { if (Math.max(bu - q[0], bv - q[2]) > .002) nx.push([q[0], Math.min(q[1], Math.max(bu, q[0])), q[2], Math.min(q[3], Math.max(bv, q[2]))]); if (Math.max(q[1] - tu, q[3] - tv) > .002) nx.push([Math.max(q[0], Math.min(tu, q[1])), q[1], Math.max(q[2], Math.min(tv, q[3])), q[3]]) } iv = nx }
      for (const q of iv) for (const b of bands) { const cl = y => Math.min(b.y1, Math.max(b.y0, y)), w = [cl(q[0]), cl(q[1]), cl(q[2]), cl(q[3])]; if (w[1] - w[0] < .0015 && w[3] - w[2] < .0015) continue; pc.push({ c, w, b }); Y[c].add(w[0]).add(w[1]); Y[c + 1].add(w[2]).add(w[3]) }
    }
    const YS = Y.map(s => [...s].sort((a, b) => a - b).filter((y, i, a) => !i || y - a[i - 1] > 1e-4))
    for (const { c, w, b } of pc) {
      if (b.mat < 0) continue
      g.mat = b.mat; g.tint = b.tint ?? 0xffffff; g.chart = e.run.chart
      const mk = (s, y) => { const p = f.at(s, e), n = f.nAt(s, e); return g.v(p[0], y, p[1], n[0], 0, n[1], s, y, s - e.run.s0, y - e.run.y0) }
      const ch = (i, a, z) => [a, ...YS[i].filter(y => y > a + 1e-4 && y < z - 1e-4), ...(z - a > 1e-4 ? [z] : [])], A = ch(c, w[0], w[1]).map(y => [y, mk(k[c], y)]), B = ch(c + 1, w[2], w[3]).map(y => [y, mk(k[c + 1], y)])
      let i = 0, j = 0; while (i < A.length - 1 || j < B.length - 1) { if (j === B.length - 1 || (i < A.length - 1 && A[i + 1][0] <= B[j + 1][0])) { g.tri(A[i][1], B[j][1], A[i + 1][1]); i++ } else { g.tri(A[i][1], B[j][1], B[j + 1][1]); j++ } }
    }
  }
  g.chart = -1; g.tint = 0xffffff
}
// stretches of wall under a sloping ceiling that are lower than y
export function lowS (f, y, pad = 0) { const o = []; for (const q of f.seg) { const h = s => { const p = f.at(s, f.E[q.e]); return q.h[0] * p[0] + q.h[1] * p[1] + q.h[2] }, a = h(q.s0), b = h(q.s1); if (a >= y - .003 && b >= y - .003) continue; const t = a < y - .003 && b < y - .003 ? null : q.s0 + (q.s1 - q.s0) * (y - a) / (b - a); o.push(t === null ? [q.s0 - .002, q.s1 + .002] : a < b ? [q.s0 - .002, t + pad] : [t - pad, q.s1 + .002]) } return o }
// intervals of s with no hole between ya and yb
export function freeS (f, ya, yb, pad = 0) {
  const cut = []; for (const e of f.E) if (e.open || (f.owner && f.owner.shell && (ya > e.y1 + .02 || yb < e.y0 + .02))) cut.push([f.S[e.i], f.S[e.i + 1]])
  for (const h of f.holes) { const s = [h.s0, ...(h.br || []), h.s1].filter(q => q >= h.s0 - 1e-6 && q <= h.s1 + 1e-6); let a = 1e9, b = -1e9; const n = s.length; for (let i = 0; i < n; i++) { const t = h.top(Math.min(h.s1 - 1e-5, Math.max(h.s0 + 1e-5, s[i]))), bo = h.bot(s[i]); if (bo < yb && t > ya) { a = Math.min(a, i ? s[i - 1] : s[i]); b = Math.max(b, i < n - 1 ? s[i + 1] : s[i]) } } if (b >= a) { const hp = pad && f.owner && f.owner.hpad && h.op ? f.owner.hpad[h.op.id] : 0, p = h.flush ? 0 : Math.max(pad, hp || 0); cut.push([a - p, b + p]) } }
  if (f.seg) cut.push(...lowS(f, yb, pad))
  cut.sort((a, b) => a[0] - b[0]); const out = []; let p = 0; for (const c of cut) { if (c[0] > p + .02) out.push([p, c[0]]); p = Math.max(p, c[1]) } if (p < f.L - .02) out.push([p, f.L])
  if (f.closed && out.length > 1 && out[0][0] < 1e-6 && out[out.length - 1][1] > f.L - 1e-6) { const l = out.pop(); out[0] = [l[0] - f.L, out[0][1]]; }
  return out
}
// the same stretches cut where the outline of the room begins, for work that goes wall by wall (a stretch that runs past the beginning starts below 0)
export const unwrap = (f, I) => I.flatMap(([a, b]) => a < -1e-9 ? [[a + f.L, f.L], [0, b]].filter(q => q[1] - q[0] > 1e-6) : [[a, b]])
// frames along a wall between s0 and s1 (s0 may be negative = wraps)
export function wallFrames (f, s0, s1, y, step = .7) {
  const L = f.L, S = [s0, s1], md = s => ((s % L) + L) % L
  for (let q = -1; q <= 1; q++) for (let i = 0; i < f.m; i++) { const s = f.S[i] + q * L; if (s > s0 + .001 && s < s1 - .001) S.push(s) }
  S.sort((a, b) => a - b); const full = []; for (let i = 0; i < S.length - 1; i++) { full.push(S[i]); const n = Math.ceil((S[i + 1] - S[i]) / step); for (let k = 1; k < n; k++) full.push(S[i] + (S[i + 1] - S[i]) * k / n) } full.push(S[S.length - 1])
  return full.map((s, i) => {
    const vi = f.S.findIndex(q => Math.abs(q - md(s)) < 1e-4 || Math.abs(q - md(s) - 0) < 1e-4), end = i === 0 || i === full.length - 1, m = md(s)
    if (vi >= 0 && !end) { const k = vi % f.n, e0 = f.E[(k - 1 + f.m) % f.m], e1 = f.E[k % f.m], b = [e0.n[0] + e1.n[0], e0.n[1] + e1.n[1]], q = 1 + e0.n[0] * e1.n[0] + e0.n[1] * e1.n[1], o = q > .05 ? [b[0] / q, 0, b[1] / q] : [e1.n[0], 0, e1.n[1]], sm = f.VN[k]; const p = f.P[k]; return { p: [p[0], y, p[1]], o, u: [0, 1, 0], on: sm ? [sm[0], 0, sm[1]] : [e0.n[0], 0, e0.n[1]], on2: sm ? null : [e1.n[0], 0, e1.n[1]] } }
    const e = i === 0 ? f.edgeAt(m + 1e-4 > L ? 1e-4 : m + 1e-4) : f.edgeAt(m < 1e-6 && i === full.length - 1 ? L : m - (i === full.length - 1 ? 1e-4 : 0)), mm = m < 1e-6 && i === full.length - 1 ? L : m, p = f.at(mm, e), n = f.nAt(mm, e); return { p: [p[0], y, p[1]], o: [n[0], 0, n[1]], u: [0, 1, 0], on: [n[0], 0, n[1]] }
  })
}
// moulding along the walls at height y. prof [[out,up],...]
export function moulding (g, f, y, prof, mat, o = {}) {
  g.mat = mat; g.tint = o.tint ?? 0xffffff; g.chart = -1; const sv = g.uvr; g.uvr = true
  const lo = Math.min(...prof.map(p => p[1])), hi = Math.max(...prof.map(p => p[1]))
  { const e = prof[prof.length - 1][1] - prof[0][1]; if (o.inv === undefined && Math.abs(e) > .01) o = { ...o, inv: e < 0 } } // listed from below upwards the room is on the right of the line; a profile that does not come back to the wall would mislead sweepF
  const cutAll = f.holes.filter(h => h.cutAll), iv = o.over && cutAll.length ? freeS(Object.assign(Object.create(Object.getPrototypeOf(f)), f, { holes: cutAll }), y + lo + .002, y + hi - .002, 0) : o.over ? freeS(f.seg ? Object.assign(Object.create(Object.getPrototypeOf(f)), f, { holes: [] }) : { ...f, holes: [], E: f.E, S: f.S, L: f.L, closed: f.closed }, f.seg ? y + lo : 0, f.seg ? y + hi : 1) : freeS(f, y + lo + .002, y + hi - .002, o.pad ?? 0)
  for (const [a, b] of iv) {
    if (b - a < (o.min || .05)) continue
    if (f.closed && b - a > f.L - .01) { const fr = wallFrames(f, 0, f.L, y, o.step); fr.pop(); const k = 0, e0 = f.E[f.m - 1], e1 = f.E[0], q = 1 + e0.n[0] * e1.n[0] + e0.n[1] * e1.n[1], sm = f.VN[0]; fr[0] = { p: [f.P[0][0], y, f.P[0][1]], o: [(e0.n[0] + e1.n[0]) / q, 0, (e0.n[1] + e1.n[1]) / q], u: [0, 1, 0], on: sm ? [sm[0], 0, sm[1]] : [e0.n[0], 0, e0.n[1]], on2: sm ? null : [e1.n[0], 0, e1.n[1]] }; g.sweepF(prof, fr, { closed: true, crease: o.crease, inv: o.inv, wx: o.wx }) } else g.sweepF(prof, wallFrames(f, a, b, y, o.step), { caps: true, crease: o.crease, inv: o.inv, wx: o.wx })
  }
  g.tint = 0xffffff; g.uvr = sv
}
// 2D path -> frames with mitres. pts [[a,b]]; map(a,b)->3D ; up = 3D normal ; side = +1 left normal / -1 right normal as 'out'
export function frames2 (pts, closed, map, dir, up, side = 1, smooth = 30, step = 0) {
  if (step) { const q = []; const n = pts.length; for (let i = 0; i < n - (closed ? 0 : 1); i++) { const a = pts[i], b = pts[(i + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.ceil(l / step); for (let j = 0; j < k; j++) q.push([a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k]) } if (!closed) q.push(pts[n - 1]); pts = q }
  const n = pts.length, cs = Math.cos(smooth * Math.PI / 180), N = []; const m = closed ? n : n - 1
  for (let i = 0; i < m; i++) { const a = pts[i], b = pts[(i + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; N.push([-(b[1] - a[1]) / l * side, (b[0] - a[0]) / l * side]) }
  const D = v => dir(v[0], v[1])
  return pts.map((p, i) => { const a = N[closed ? (i - 1 + m) % m : Math.max(0, i - 1)], b = N[closed ? i % m : Math.min(m - 1, i)], q = 1 + a[0] * b[0] + a[1] * b[1], o = q > .1 ? [(a[0] + b[0]) / q, (a[1] + b[1]) / q] : b, sm = a[0] * b[0] + a[1] * b[1] > cs, s = V.norm([...o, 0]); return { p: map(p[0], p[1]), o: D(o), u: up, on: sm ? D([s[0], s[1]]) : D(a), on2: sm ? null : D(b) } })
}
// rectangle/any outline on a wall face in (s,y); prof sticks out along the wall normal
export function wallRing (g, f, pts, prof, mat, o = {}) {
  const c = pts.reduce((a, p) => a + p[0], 0) / pts.length, e = f.edgeAt(Math.max(0, Math.min(f.L, c))), n = f.nAt(c, e), up = [n[0], 0, n[1]], d = [e.d[0], 0, e.d[1]], b = f.at(c, e)
  const map = f.VN.some(Boolean) ? (s, y) => { const p = f.at(s); return [p[0], y, p[1]] } : (s, y) => [b[0] + d[0] * (s - c), y, b[1] + d[2] * (s - c)]
  g.mat = mat; g.tint = o.tint ?? 0xffffff; g.chart = -1; const sv = g.uvr; g.uvr = true
  g.sweepF(prof, frames2(pts, o.closed !== false, map, (a, z) => [d[0] * a, z, d[2] * a], up, o.side ?? 1, 30, o.step || .8), { closed: o.closed !== false, crease: o.crease, caps: o.caps }); g.tint = 0xffffff; g.uvr = sv
}
// flat decal lying on the wall, lit by the wall's own lightmap
export function wallQuad (g, f, s0, s1, y0, y1, off, mat, tint = 0xffffff, uv) {
  const e = f.edgeAt((s0 + s1) / 2), ch = e.run.chart; g.mat = mat; g.tint = tint; g.chart = ch
  const n = Math.max(1, f.VN.some(Boolean) ? Math.ceil((s1 - s0) / .3) : 1), ids = []
  for (let i = 0; i <= n; i++) { const s = s0 + (s1 - s0) * i / n, ee = n > 1 ? f.edgeAt(s) : e, p = f.at(s, ee), q = f.nAt(s, ee); for (const y of [y0, y1]) { const u = uv ? uv(i / n, (y - y0) / (y1 - y0)) : [s, y]; ids.push(g.v(p[0] + q[0] * off, y, p[1] + q[1] * off, q[0], 0, q[1], u[0], u[1], Math.max(0, s - e.run.s0), y - (e.run.y0 ?? f.y0))) } }
  for (let i = 0; i < n; i++) g.quadI(ids[i * 2], ids[i * 2 + 2], ids[i * 2 + 3], ids[i * 2 + 1]); g.chart = -1; g.tint = 0xffffff
}
// panelling: rows [{y0,y1,w}] within each straight wall
export const PROF = {
  // moulded frame, sloping margin and raised field in one (the field itself lies .11 inside, .02 in front of the wall)
  raised: [[0, 0], [.003, .015], [.011, .026], [.022, .028], [.031, .021], [.037, .009], [.041, .004], [.045, .004], [.1, .015], [.102, .02], [.112, .02]],
  panel: [[0, 0], [.004, .013], [.016, .018], [.026, .008], [.034, .003], [.036, 0]],
  panelBig: [[0, 0], [.004, .02], [.02, .03], [.036, .024], [.05, .01], [.066, .004], [.068, 0]],
  bead: [[0, 0], [.003, .008], [.01, .011], [.017, .008], [.02, 0]]
}
const tmul = (a = 0xffffff, b = 0xffffff) => [16, 8, 0].reduce((s, k) => s | Math.round((a >> k & 255) * (b >> k & 255) / 255) << k, 0)
export function panels (g, f, rows, mat, o = {}) {
  const st0 = o.stile ?? .11, pf = o.prof || PROF.panel, R = o.rand || (() => .5) // o.cols(face, a, b, row): null leaves the stretch out, { a, b, st, n } lays it out differently
  for (const r of rows) {
    for (const [a0, b0] of freeS(f, r.y0, r.y1, o.pad ?? .13)) {
      const cuts = [a0]; for (let q = -1; q <= 1; q++) for (let i = 0; i < f.m; i++) { const s = f.S[i] + q * f.L; if (!f.VN[i] && s > a0 + .01 && s < b0 - .01) cuts.push(s) } cuts.push(b0); cuts.sort((x, y) => x - y)
      for (let c = 0; c + 1 < cuts.length; c++) {
        let a = cuts[c], b = cuts[c + 1]; const sh = a < 0 ? f.L : 0; a += sh; b += sh; let st = st0, n0 = 0; if (o.cols) { const q = o.cols(f, a, b, r); if (q === null) continue; if (q) { a = q.a ?? a; b = q.b ?? b; st = q.st ?? st; n0 = q.n || 0 } } const l = b - a; if (l < st * 2 + .1) continue
        const n = n0 || Math.max(1, Math.round((l - st) / (r.w + st))), w = (l - st * (n + 1)) / n; if (w < .08) continue
        for (let i = 0; i < n; i++) { const s0 = a + st + i * (w + st), s1 = s0 + w, y0 = r.y0 + (r.m ?? st * .8), y1 = r.y1 - (r.m ?? st * .8); if (y1 - y0 < .06) continue
          wallRing(g, f, r.arch ? [[s0, y0], [s1, y0], [s1, y1 - w * .5], ...Array.from({ length: 9 }, (_, k) => [s0 + w / 2 + w / 2 * Math.cos(Math.PI * k / 8), y1 - w * .5 + w * .5 * Math.sin(Math.PI * k / 8)]), [s0, y1 - w * .5]] : [[s0, y0], [s1, y0], [s1, y1], [s0, y1]], r.raised && w > .3 && y1 - y0 > .3 ? PROF.raised : pf, o.pmat ?? mat, { tint: o.ptint, step: 1 })
          if (r.raised && w > .3 && y1 - y0 > .3) { const v = .86 + .28 * R(), k = Math.min(255, Math.round(244 * v)), t = o.ftint ?? (k << 16 | k << 8 | k), u0 = R() * 7, v0 = R() * 5; wallQuad(g, f, s0 + .11, s1 - .11, y0 + .11, y1 - .11, .02, o.fmat ?? mat, tmul(o.ptint, t), (u, q) => [u0 + u * w, v0 + q * (y1 - y0)]) } else if (o.field !== false) { const v = .9 + .2 * R(), k = Math.min(255, Math.round(255 * v * .94)), t = o.ftint ?? (k << 16 | k << 8 | k), u0 = R() * 7, v0 = R() * 5; wallQuad(g, f, s0 + .03, s1 - .03, y0 + .03, y1 - .03, .004, o.fmat ?? mat, t, (u, q) => [u0 + u * w, v0 + q * (y1 - y0)]) }
          if (o.each) o.each(s0, s1, y0, y1, r, { i, n, st, w }) }
      }
    }
  }
}
// casing (architrave) round an opening on side k
export function casing (g, op, k, prof, mat, o = {}) {
  const S = op.side[k]; if (!S) return; const y0 = o.y0 ?? op.y0, c = op.c, n = [op.nv[0] * S.sg, op.nv[1] * S.sg], pts = []
  const gap = o.gap ?? 0; const T = op.T, w = op.w / 2
  const rk = op.rake || 0; if (rk && op.hd.rise < 1e-6) pts.push([-w - gap, y0 - rk * (w + gap)], [-w - gap, op.y1 + gap - rk * (w + gap)], [w + gap, op.y1 + gap + rk * (w + gap)], [w + gap, y0 + rk * (w + gap)]); else if (op.hd.rise < 1e-6) pts.push([-w - gap, y0], [-w - gap, op.y1 + gap], [w + gap, op.y1 + gap], [w + gap, y0]); else { pts.push([-w - gap, y0 - rk * w]); const up = op.hd.J ? op.hd.f(-w) : 0, J = op.hd.J; if (op.spring > y0 + .05) pts.push([-w - gap, op.spring - rk * w + up]); for (const t of T) { const q = t / w, y = op.topT(t); if (J && Math.abs(Math.abs(t) - J) < .006) pts.push([Math.sign(t) * (J + gap), Math.abs(t) > J + 1e-6 ? y + gap : y]); else if (Math.abs(q) < .9999) { const tl = (op.topT(t + .002) - op.topT(t - .002)) / .004, l = Math.hypot(tl, 1); pts.push([t - tl / l * gap, y + gap / l]) } } if (op.spring > y0 + .05) pts.push([w + gap, op.spring + rk * w + up]); pts.push([w + gap, y0 + rk * w]) }
  if (o.sill) { pts.push([w + gap, y0 - gap + rk * w], [-w - gap, y0 - gap - rk * w]); }
  const Pt = (t, y) => { const h = S.hit(Math.max(-w, Math.min(w, t))), q = t - Math.max(-w, Math.min(w, t)); return [h.x + op.tv[0] * q + n[0] * (o.off || 0), y, h.z + op.tv[1] * q + n[1] * (o.off || 0)] }
  g.mat = mat; g.tint = o.tint ?? 0xffffff; g.chart = -1; const sv = g.uvr; g.uvr = true
  // outward (away from the opening) = left normal for a path going up the -t side: direction up => left = -t
  g.sweepF(prof, frames2(pts, !!o.sill, Pt, (a, b) => [op.tv[0] * a, b, op.tv[1] * a], [n[0], 0, n[1]], 1, 32, .8), { closed: !!o.sill, caps: !o.sill, crease: 30 }); g.tint = 0xffffff; g.uvr = sv
}
// reveals between the two faces of an opening
// free height of an opening at sample t (its head, or a sloping ceiling on either side)
export function headAt (op) { const C = op.side.map(S => S && S.f && !S.f.owner.shell && S.f.owner.cells ? S : null); return t => Math.min(op.topT(t), ...C.map(S => { const h = S && S.hit(t); return h ? S.f.topAt(h.s) : 1e9 })) }
// a sloping ceiling may cut through the head of an opening: heights of the opening at sample t on side k
function cutHead (op) {
  const cut = [0, 1].map(k => { const S = op.side[k], f = S.f; return !f.owner.shell && f.owner.cells ? t => { const h = S.hit(t); return h ? Math.min(op.topT(t), f.topAt(h.s)) : op.topT(t) } : null }); if (!cut[0] && !cut[1]) return null
  const w = op.w / 2, N = 32, U = Array.from({ length: N + 1 }, (_, i) => -w + op.w * i / N), low = (k, t) => cut[k] ? op.topT(t) - cut[k](t) : 0; if (!U.some(t => low(0, t) > .012 || low(1, t) > .012)) return null
  const T = new Set([...op.T, ...U]); for (const k of [0, 1]) if (cut[k]) for (let i = 0; i < N; i++) { let p = U[i], q = U[i + 1]; const lp = low(k, p) > .004; if (lp === low(k, q) > .004) continue; for (let j = 0; j < 12; j++) { const m = (p + q) / 2; (low(k, m) > .004) === lp ? p = m : q = m } T.add((p + q) / 2) }
  const L = [...T].sort((a, b) => a - b).filter((t, i, a) => !i || t - a[i - 1] > .002), y = [0, 1].map(k => L.map(t => Math.max(op.botT(t) + .01, cut[k] ? cut[k](t) : op.topT(t)))), P = [0, 1].map(k => L.map(t => op.side[k].hit(t) || op.side[k].a)); return { T: L, y, P }
}
const WOODS = new Set(MATS.flatMap((m, i) => m.layer === 'oak' || m.layer === 'walnut' ? [i] : []))
export function reveal (g, op, mat, o = {}) {
  const [A, B] = op.side; if (!A || !B) return; g.mat = mat; g.tint = o.tint ?? 0xffffff; g.chart = -1; const C = o.whole ? null : cutHead(op); if (C) return revealCut(g, op, mat, o, C); const T = op.T, n = T.length - 1
  const q0 = o.from || 0, q1 = o.to ?? 1, F0 = typeof q0 === 'function' ? q0 : () => q0, F1 = typeof q1 === 'function' ? q1 : () => q1, a = (i, y) => op.at(i, y, F0(i)), b = (i, y) => op.at(i, y, F1(i)), yt = i => op.topT(T[i]), dep = V.len(V.sub(a(0, 0), b(0, 0))), nd = Math.max(1, Math.round(dep / .3)), sp = Math.max(op.y0 + .001, Math.min(yt(0), yt(n)))
  // side 0 is on +n; standing in the opening. orient by explicit normals
  const strip = (P, Q, N, jamb) => { // P,Q arrays of points (along), swept in depth nd; on the upright sides courses of brick, tile and ashlar lie level, at the height of those of the wall
    const uvL = [0]; for (let i = 1; i < P.length; i++) uvL.push(uvL[i - 1] + V.len(V.sub(P[i], P[i - 1])))
    const id = P.map((p, i) => Array.from({ length: nd + 1 }, (_, k) => { const q = V.lerp(p, Q[i], k / nd); return WOODS.has(mat) ? g.v(...q, ...N[i], dep * k / nd, uvL[i]) : jamb ? g.v(...q, ...N[i], dep * k / nd, q[1]) : g.v(...q, ...N[i], uvL[i], dep * k / nd) }))
    for (let i = 0; i + 1 < P.length; i++) for (let k = 0; k < nd; k++) { const e1 = V.sub(P[i + 1], P[i]), e2 = V.sub(Q[i], P[i]); V.dot(V.cross(e1, e2), N[i]) > 0 ? g.quadI(id[i][k], id[i + 1][k], id[i + 1][k + 1], id[i][k + 1]) : g.quadI(id[i][k], id[i][k + 1], id[i + 1][k + 1], id[i + 1][k]) } }
  const tv = [op.tv[0], 0, op.tv[1]], ys = (y0, y1) => { const m = Math.max(1, Math.round((y1 - y0) / .7)); return Array.from({ length: m + 1 }, (_, i) => y0 + (y1 - y0) * i / m) }
  const yb = i => op.botT(T[i]); for (const [i, s] of [[0, 1], [n, -1]]) { const Y = ys(yb(i), yt(i)); if (yt(i) - yb(i) > .01) { let N = V.mul(tv, s); if (A.full || B.full) { const d = V.sub(b(i, 0), a(i, 0)), q = V.norm([-d[2], 0, d[0]]); N = V.dot(q, N) < 0 ? V.mul(q, -1) : q } strip(Y.map(y => a(i, y)), Y.map(y => b(i, y)), Y.map(() => N), true) } }
  const hn = i => { const t = T[i], d = .002, tl = (op.topT(Math.min(op.w / 2, t + d)) - op.topT(Math.max(-op.w / 2, t - d))) / (2 * d); if (Math.abs(Math.abs(t) - op.w / 2) < 1e-4 && op.hd.rise > 0) return V.mul(tv, -Math.sign(t)); return V.norm([tv[0] * tl, -1, tv[2] * tl]) }
  if (!op.hd.J) strip(T.map((_, i) => a(i, yt(i))), T.map((_, i) => b(i, yt(i))), T.map((_, i) => op.hd.rise > 0 || op.rake ? hn(i) : [0, -1, 0]))
  else { const run = (i0, i1, N) => { const I = Array.from({ length: i1 - i0 + 1 }, (_, i) => i0 + i); strip(I.map(i => a(i, yt(i))), I.map(i => b(i, yt(i))), I.map(i => N || hn(i))) }; let i0 = 0; for (let j = 0; j < n; j++) { const d = yt(j + 1) - yt(j); if (T[j + 1] - T[j] > .006 || Math.abs(d) < .03) continue; run(i0, j); run(j, j + 1, V.mul(tv, Math.sign(d))); i0 = j + 1 } run(i0, n) } // the upright steps of a trefoil are faces of their own
  if (o.sill !== false) { g.mat = o.smat ?? mat; g.tint = o.stint ?? 0xffffff; const sn = op.rake ? V.norm([-op.tv[0] * op.rake, 1, -op.tv[1] * op.rake]) : [0, 1, 0]; strip(T.map((_, i) => a(i, yb(i))), T.map((_, i) => b(i, yb(i))), T.map(() => sn)) }
  g.tint = 0xffffff
}
// floor / ceiling polygons with a lightmap chart
function revealCut (g, op, mat, o, C) {
  const { T, y, P } = C, n = T.length - 1, F0 = o.from || 0, F1 = o.to ?? 1, tv = [op.tv[0], 0, op.tv[1]], at = (i, F, h) => { const p = P[0][i], q = P[1][i], v = h(i); return [p.x + (q.x - p.x) * F, v[0] + (v[1] - v[0]) * F, p.z + (q.z - p.z) * F] }, top = i => [y[0][i], y[1][i]], bot = i => [op.botT(T[i]), op.botT(T[i])]
  const quad = (p, q, r, s, N, d0) => { const l = V.len(V.sub(q, p)), m = V.len(V.sub(s, p)), uv = d0 === undefined || WOODS.has(g.mat) ? [[0, 0], [l, 0], [l, m], [0, m]] : [[d0, p[1]], [d0 + l, q[1]], [d0 + l, r[1]], [d0, s[1]]], nn = V.cross(V.sub(q, p), V.sub(r, p)); V.dot(nn, N) >= 0 ? g.quad(p, q, r, s, uv) : g.quad(q, p, s, r, [uv[1], uv[0], uv[3], uv[2]]) }, D = Math.max(1, Math.round(V.len(V.sub(at(0, F1, bot), at(0, F0, bot))) / .3))
  for (let k = 0; k < D; k++) { const u = F0 + (F1 - F0) * k / D, v = F0 + (F1 - F0) * (k + 1) / D
    for (const [i, s] of [[0, 1], [n, -1]]) for (let j = 0; j < 3; j++) { const h = f => e => { const b = bot(e), t = top(e); return [b[0] + (t[0] - b[0]) * f, b[1] + (t[1] - b[1]) * f] }; quad(at(i, u, h(j / 3)), at(i, v, h(j / 3)), at(i, v, h((j + 1) / 3)), at(i, u, h((j + 1) / 3)), V.mul(tv, s), V.len(V.sub(at(i, u, bot), at(i, F0, bot)))) }
    for (let i = 0; i < n; i++) { const p = at(i, u, top), q = at(i + 1, u, top), N = V.norm(V.cross(V.sub(q, p), V.sub(at(i, v, top), p))); quad(p, q, at(i + 1, v, top), at(i, v, top), N[1] > 0 || Math.abs(N[1]) < 1e-6 && V.dot(N, tv) * (i < n / 2 ? 1 : -1) < 0 ? V.mul(N, -1) : N) }
    if (o.sill !== false) { const m0 = g.mat, t0 = g.tint; g.mat = o.smat ?? mat; g.tint = o.stint ?? 0xffffff; quad(at(0, u, bot), at(n, u, bot), at(n, v, bot), at(0, v, bot), [0, 1, 0]); g.mat = m0; g.tint = t0 } }
}
export function plate (g, pts, y, up, mat, o = {}) {
  let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9; for (const p of pts) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[1]); z1 = Math.max(z1, p[1]) }
  g.mat = mat; g.tint = o.tint ?? 0xffffff; g.chart = o.v ? -1 : g.newChart(x1 - x0, z1 - z0, o.dens || 1); const Y = typeof y === 'function' ? y : () => y
  const i0 = g.nv
  g.poly(pts.map(p => [p[0], p[1]]), (o.holes || []).map(h => h.map(p => [p[0], p[1]])), (a, b) => [a, Y(a, b), b], [0, up ? 1 : -1, 0], { u0: x0, v0: z0 }); if (o.rot) { const c = Math.cos(o.rot), k = Math.sin(o.rot); for (let i = i0; i < g.nv; i++) { const u = g.T[i * 2], v = g.T[i * 2 + 1]; g.T[i * 2] = c * u - k * v; g.T[i * 2 + 1] = k * u + c * v } } g.chart = -1; g.tint = 0xffffff
}
// curved ceiling surface over a rectangle: fn(u,v)->y offset, charted
export function vault (g, x0, z0, x1, z1, y, fn, mat, o = {}) {
  const nu = o.nu || 16, nv = o.nv || 16, w = x1 - x0, h = z1 - z0; let lu = w, lv = h
  const len = (a) => { let l = 0, p = null; for (let i = 0; i <= 24; i++) { const u = a ? i / 24 : .5, v = a ? .5 : i / 24, q = [x0 + w * u, y + fn(u, v), z0 + h * v]; if (p) l += V.len(V.sub(q, p)); p = q } return l }
  lu = len(true); lv = len(false); g.mat = mat; g.tint = o.tint ?? 0xffffff; g.chart = g.newChart(lu, lv, o.dens || 1)
  g.grid(nu, nv, (u, v) => [x0 + w * u, y + fn(u, v), z0 + h * v], { uv: [lu, lv], lmf: (u, v) => [u * lu, v * lv] }); g.chart = -1; g.tint = 0xffffff
}
// straight member with a rectangular/bevelled section, light sampled along its length
export function beam (g, p0, p1, w, h, mat, o = {}) {
  const d = V.norm(V.sub(p1, p0)), up = o.up || (Math.abs(d[1]) > .95 ? [1, 0, 0] : [0, 1, 0]), r = V.norm(V.cross(d, up)), u = V.cross(r, d), b = o.bevel ?? .012, l = V.len(V.sub(p1, p0)), n = Math.max(1, Math.ceil(l / (o.step || .8)))
  const pf = o.prof || (b ? [[-w / 2 + b, -h], [w / 2 - b, -h], [w / 2, -h + b], [w / 2, 0], ...(o.top ? [[-w / 2, 0]] : [])] : [[-w / 2, -h], [w / 2, -h], [w / 2, 0], ...(o.top ? [[-w / 2, 0]] : [])]); if (!o.prof) { pf.push(...(o.top ? [] : [])); if (b) pf.unshift([-w / 2, 0], [-w / 2, -h + b]); else pf.unshift([-w / 2, 0]) }
  g.mat = mat; g.tint = o.tint ?? 0xffffff; const sv = g.uvr; g.uvr = o.uvr ?? true
  g.sweepF(pf, Array.from({ length: n + 1 }, (_, i) => ({ p: V.lerp(p0, p1, i / n), o: r, u, on: r })), { caps: o.caps, crease: 20 }); g.uvr = sv; g.tint = 0xffffff
}

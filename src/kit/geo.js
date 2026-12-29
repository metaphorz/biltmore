// geo.js : mesh accumulator + primitives. Everything in metres.
import earcut from 'earcut'
export const UVY = []   // materials whose picture is taller than wide: factor on the upright texture coordinate, filled in by mats.js
export const TAU = Math.PI * 2
const F = Float32Array, U = Uint32Array, I = Int32Array
export const V = {
  add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]],
  mul: (a, s) => [a[0] * s, a[1] * s, a[2] * s], mad: (a, b, s) => [a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s],
  dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len: a => Math.hypot(a[0], a[1], a[2]),
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  norm: a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l] },
  lerp: (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]
}
// 3x4 matrices as 12 numbers, column vectors x,y,z,t
export const M4 = {
  id: () => [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0],
  mul: (a, b) => { const r = new Array(12); for (let c = 0; c < 4; c++) { const x = b[c * 3], y = b[c * 3 + 1], z = b[c * 3 + 2], w = c === 3 ? 1 : 0; for (let i = 0; i < 3; i++) r[c * 3 + i] = a[i] * x + a[3 + i] * y + a[6 + i] * z + a[9 + i] * w } return r },
  t: (x, y, z) => [1, 0, 0, 0, 1, 0, 0, 0, 1, x, y, z],
  s: (x, y = x, z = x) => [x, 0, 0, 0, y, 0, 0, 0, z, 0, 0, 0],
  ry: a => { const c = Math.cos(a), s = Math.sin(a); return [c, 0, -s, 0, 1, 0, s, 0, c, 0, 0, 0] },
  rx: a => { const c = Math.cos(a), s = Math.sin(a); return [1, 0, 0, 0, c, s, 0, -s, c, 0, 0, 0] },
  rz: a => { const c = Math.cos(a), s = Math.sin(a); return [c, s, 0, -s, c, 0, 0, 0, 1, 0, 0, 0] },
  basis: (x, y, z, t = [0, 0, 0]) => [...x, ...y, ...z, ...t],
  p: (m, x, y, z) => [m[0] * x + m[3] * y + m[6] * z + m[9], m[1] * x + m[4] * y + m[7] * z + m[10], m[2] * x + m[5] * y + m[8] * z + m[11]],
  n: (m, x, y, z) => { // inverse-transpose via cofactors
    const a = m[0], b = m[1], c = m[2], d = m[3], e = m[4], f = m[5], g = m[6], h = m[7], i = m[8]
    // cofactor matrix columns
    const C = [e * i - f * h, f * g - d * i, d * h - e * g, c * h - b * i, a * i - c * g, b * g - a * h, b * f - c * e, c * d - a * f, a * e - b * d]
    const nx = C[0] * x + C[3] * y + C[6] * z, ny = C[1] * x + C[4] * y + C[7] * z, nz = C[2] * x + C[5] * y + C[8] * z
    const l = Math.hypot(nx, ny, nz) || 1; return [nx / l, ny / l, nz / l]
  },
  det: m => m[0] * (m[4] * m[8] - m[5] * m[7]) - m[3] * (m[1] * m[8] - m[2] * m[7]) + m[6] * (m[1] * m[5] - m[2] * m[4]),
  inv: m => { const [a, b, c, d, e, f, g, h, i, x, y, z] = m, k = 1 / M4.det(m), r = [(e * i - f * h) * k, (h * c - i * b) * k, (b * f - c * e) * k, (f * g - d * i) * k, (i * a - g * c) * k, (c * d - a * f) * k, (d * h - e * g) * k, (g * b - h * a) * k, (a * e - b * d) * k]; return [...r, -(r[0] * x + r[3] * y + r[6] * z), -(r[1] * x + r[4] * y + r[7] * z), -(r[2] * x + r[5] * y + r[8] * z)] }
}
// place: position, y-rotation (radians), optional uniform or [x,y,z] scale
export const at = (x, y, z, ry = 0, s = 1) => { let m = M4.mul(M4.t(x, y, z), M4.ry(ry)); if (s !== 1) m = M4.mul(m, Array.isArray(s) ? M4.s(...s) : M4.s(s)); return m }

// points between the points of a bent path, where straight pieces would stray more than .7 mm from the curve; corners sharper than 50 degrees stay corners. at = place of each point along the old path, 0 to 1
function bendy (P, closed) {
  const n = P.length, N = closed ? n : n - 1, D = Array.from({ length: N }, (_, i) => V.sub(P[(i + 1) % n], P[i])), L = D.map(V.len), turn = i => { if (!closed && (i === 0 || i === n - 1)) return 0; const a = (i - 1 + N) % N, b = i % N; return L[a] < 1e-7 || L[b] < 1e-7 ? 9 : Math.acos(Math.max(-1, Math.min(1, V.dot(D[a], D[b]) / L[a] / L[b]))) }, W = P.map((_, i) => turn(i))
  const M = L.map((l, i) => { const a = W[i], b = W[(i + 1) % n], t = Math.max(a < .88 ? a : 0, b < .88 ? b : 0); return t < .03 ? 1 : Math.min(5, Math.ceil(Math.sqrt(l * t / 8 / .0007))) }); if (!M.some(m => m > 1)) return null
  const tan = i => { if (!closed && i === 0) return V.norm(D[0]); if (!closed && i === n - 1) return V.norm(D[N - 1]); const a = (i - 1 + N) % N, b = i % N; return V.norm(V.add(V.mul(D[a], L[b] / L[a]), V.mul(D[b], L[a] / L[b]))) }, pts = [], at = []
  for (let i = 0; i < N; i++) { const p = P[i], q = P[(i + 1) % n], l = L[i], m = M[i], c = i, e = (i + 1) % n, d = l > 1e-7 ? V.mul(D[i], 1 / l) : [0, 0, 0], A = W[c] < .88 && W[c] > 0 ? tan(c) : null, B = W[e] < .88 && W[e] > 0 ? tan(e) : null
    // an end without a bend of its own (or a corner) lets the curve run out: its direction mirrors the other end's
    const mir = t => V.norm(V.sub(V.mul(d, 2 * V.dot(d, t)), t)), a = A || (B ? mir(B) : d), b = B || (A ? mir(A) : d)
    for (let k = 0; k < m; k++) { const t = k / m, u = 1 - t; at.push((i + t) / N); pts.push(k ? V.add(V.add(V.mul(p, u * u * (1 + 2 * t)), V.mul(a, t * u * u * l)), V.add(V.mul(q, t * t * (3 - 2 * t)), V.mul(b, -t * t * u * l))) : p) } }
  at.push(1); if (!closed) pts.push(P[n - 1]); return { pts, at }
}
const LOG = typeof process !== 'undefined' && process.env.LATHE ? (p, st) => console.error('lathe turned round', st.split('\n').slice(2, 5).map(q => q.trim().replace(/^at /, '').replace(/file:.*\/src\//, '')).join(' < '), JSON.stringify(p.slice(0, 3))) : null
export class Geo {
  constructor (cap = 4096) {
    this.nv = 0; this.ni = 0; this.cap = cap; this.icap = cap * 3
    this.P = new F(cap * 3); this.N = new F(cap * 3); this.T = new F(cap * 2); this.M = new Uint16Array(cap); this.C = new U(cap); this.LC = new I(cap).fill(-1); this.LU = new F(cap * 2)
    this.X = new U(this.icap); this.mat = 0; this.tint = 0xffffff; this.chart = -1; this.xf = null; this.stack = []; this.flip = false; this.uvs = 1; this.uvo = [0, 0]; this.uvr = false
    this.charts = []
  }
  _grow () {
    const c = this.cap * 2, g = (A, a, k) => { const b = new A(c * k); b.set(a); return b }
    this.P = g(F, this.P, 3); this.N = g(F, this.N, 3); this.T = g(F, this.T, 2); this.M = g(Uint16Array, this.M, 1); this.C = g(U, this.C, 1)
    const l = new I(c).fill(-1); l.set(this.LC); this.LC = l; this.LU = g(F, this.LU, 2); this.cap = c
  }
  push (m) { this.stack.push([this.xf, this.flip]); this.xf = this.xf ? M4.mul(this.xf, m) : m; this.flip = M4.det(this.xf) < 0; return this }
  pop () { [this.xf, this.flip] = this.stack.pop(); return this }
  with (m, f) { this.push(m); f(this); this.pop(); return this }
  v (x, y, z, nx, ny, nz, u = 0, v = 0, lu = 0, lv = 0) {
    if (this.nv >= this.cap) this._grow()
    const i = this.nv++, a = i * 3, b = i * 2
    if (this.xf) { const p = M4.p(this.xf, x, y, z), n = M4.n(this.xf, nx, ny, nz), s = this.flip ? -1 : 1; x = p[0]; y = p[1]; z = p[2]; nx = n[0] * s; ny = n[1] * s; nz = n[2] * s; }
    this.P[a] = x; this.P[a + 1] = y; this.P[a + 2] = z; this.N[a] = nx; this.N[a + 1] = ny; this.N[a + 2] = nz
    u = u * this.uvs + this.uvo[0]; v = v * this.uvs + this.uvo[1]
    if (this.uvr) { this.T[b] = v; this.T[b + 1] = u } else { this.T[b] = u; this.T[b + 1] = v }
    if (UVY[this.mat]) this.T[b + 1] *= UVY[this.mat]
    this.M[i] = this.mat; this.C[i] = this.tint; this.LC[i] = this.chart; this.LU[b] = lu; this.LU[b + 1] = lv
    return i
  }
  tri (a, b, c) {
    if (a === b || b === c || a === c) return
    if (this.ni + 3 > this.icap) { this.icap *= 2; const n = new U(this.icap); n.set(this.X); this.X = n }
    if (this.flip) { const t = b; b = c; c = t }
    this.X[this.ni++] = a; this.X[this.ni++] = b; this.X[this.ni++] = c
  }
  quadI (a, b, c, d) { this.tri(a, b, c); this.tri(a, c, d) }
  newChart (w, h, dens = 1) { this.charts.push({ w, h, dens }); return this.charts.length - 1 }
  // flat quad, corners counter-clockwise seen from the front; uv in metres from p0 along p0->p1
  quad (p0, p1, p2, p3, uv) {
    const n0 = V.norm(V.cross(V.sub(p1, p0), V.sub(p2, p0))), n = V.len(n0) > .5 ? n0 : V.norm(V.cross(V.sub(p2, p0), V.sub(p3, p1))), e = V.sub(p1, p0) // two corners may lie on one another
    const ex = V.norm(V.len(e) > 1e-9 ? e : V.sub(p2, p3)), ey = V.cross(n, ex)
    const w = p => uv ? null : [V.dot(V.sub(p, p0), ex), V.dot(V.sub(p, p0), ey)]
    const P = [p0, p1, p2, p3], q = uv || P.map(w)
    const i = P.map((p, k) => this.v(p[0], p[1], p[2], n[0], n[1], n[2], q[k][0], q[k][1], q[k][0], q[k][1]))
    this.quadI(i[0], i[1], i[2], i[3]); return this
  }
  // quad subdivided n x m (vertex light)
  quadS (p0, p1, p2, p3, step = .6) {
    const L = (a, b) => V.len(V.sub(a, b)), nu = Math.max(1, Math.ceil(Math.max(L(p0, p1), L(p3, p2)) / step)), nv = Math.max(1, Math.ceil(Math.max(L(p0, p3), L(p1, p2)) / step))
    return this.grid(nu, nv, (u, v) => V.lerp(V.lerp(p0, p1, u), V.lerp(p3, p2, u), v), { uv: [L(p0, p1), L(p0, p3)], flat: true })
  }
  // parametric surface; fn(u,v)->[x,y,z]; normal = du x dv
  grid (nu, nv, fn, o = {}) {
    const E = 1e-3, ids = [], uv = o.uv || [1, 1]; let fnn = null
    if (o.flat) { const a = fn(0, 0), b = fn(1, 0), c = fn(0, 1); fnn = V.norm(V.cross(V.sub(b, a), V.sub(c, a))); if (!isFinite(fnn[0]) || V.len(fnn) < .5) fnn = V.norm(V.cross(V.sub(b, a), V.sub(fn(1, 1), a)))
      if (!(V.len(fnn) > .5)) { // a closed ring has no single direction: every field gets its own
        for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const q = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]].map(([a, b]) => [a / nu, b / nv]), p = q.map(([u, v]) => fn(u, v)); let n = V.norm(V.cross(V.sub(p[2], p[0]), V.sub(p[3], p[1]))); if (!(V.len(n) > .5)) continue; if (o.inv) n = V.mul(n, -1)
          const id = p.map((p, k) => { const [u, v] = q[k], t = o.uvf ? o.uvf(u, v, p) : [u * uv[0], v * uv[1]], l = o.lmf ? o.lmf(u, v, p) : t; if (o.tf) this.tint = o.tf(u, v, p); return this.v(p[0], p[1], p[2], n[0], n[1], n[2], t[0], t[1], l[0], l[1]) }); o.inv ? this.quadI(id[0], id[3], id[2], id[1]) : this.quadI(...id) }
        if (o.tf) this.tint = 0xffffff; return this } }
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
      const u = i / nu, v = j / nv, p = fn(u, v); let n = fnn
      if (!n) {
        if (o.normal) n = o.normal(u, v, p)
        else {
          let du = V.sub(fn(o.wrapU || u + E <= 1 ? u + E : u, v), fn(o.wrapU || u - E >= 0 ? u - E : u, v)), dv = V.sub(fn(u, o.wrapV || v + E <= 1 ? v + E : v), fn(u, o.wrapV || v - E >= 0 ? v - E : v))
          if (V.len(du) < 1e-7) { const w = v < .5 ? v + .01 : v - .01; du = V.sub(fn(o.wrapU || u + E <= 1 ? u + E : u, w), fn(o.wrapU || u - E >= 0 ? u - E : u, w)) }
          if (V.len(dv) < 1e-7) { const w = u < .5 ? u + .01 : u - .01; dv = V.sub(fn(w, Math.min(1, v + E)), fn(w, Math.max(0, v - E))) }
          n = V.norm(V.cross(du, dv))
          { // a function with steps (a list read with Math.round) has no slope of its own where the net still moves on: then the neighbouring points of the net give the direction
            const h = 1 / nu, k = 1 / nv, W = (x, w) => w ? x < -1e-9 ? x + 1 : x > 1 + 1e-9 ? x - 1 : x : Math.max(0, Math.min(1, x)), A = w => V.sub(fn(W(u + h, o.wrapU), w), fn(W(u - h, o.wrapU), w)), B = w => V.sub(fn(w, W(v + k, o.wrapV)), fn(w, W(v - k, o.wrapV))); let a = A(v), b = B(u)
            if (!(V.len(n) > .5) || V.len(du) / E < .08 * V.len(a) / h || V.len(dv) / E < .08 * V.len(b) / k) { if (V.len(a) < 1e-7) a = A(v < .5 ? v + k : v - k); if (V.len(b) < 1e-7) b = B(u < .5 ? u + h : u - h); const m = V.norm(V.cross(a, b)); if (V.len(m) > .5) n = m }
          }
        }
        if (o.inv) n = V.mul(n, -1)
      }
      const t = o.uvf ? o.uvf(u, v, p) : [u * uv[0], v * uv[1]], l = o.lmf ? o.lmf(u, v, p) : t
      if (o.tf) this.tint = o.tf(u, v, p)
      ids.push(this.v(p[0], p[1], p[2], n[0], n[1], n[2], t[0], t[1], l[0], l[1]))
    }
    if (o.tf) this.tint = 0xffffff
    const w = nu + 1, hf = o.fold && ids.map((_, k) => o.fold((k % w) / nu, Math.floor(k / w) / nv)) // fold(u, v): height of the stuffing; every field is cut along its lower diagonal, so that creases stay sharp
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const k = j * w + i, a = ids[k], b = ids[k + 1], c = ids[k + w + 1], d = ids[k + w]; if (hf && Math.max(hf[k], hf[k + w + 1]) > Math.max(hf[k + 1], hf[k + w])) { o.inv ? this.quadI(d, c, b, a) : this.quadI(b, c, d, a); continue } o.inv ? this.quadI(a, d, c, b) : this.quadI(a, b, c, d) }
    return this
  }
  // flat polygon with holes in a plane: pts [[a,b]..] ; map(a,b)->[x,y,z] ; n = normal
  poly (pts, holes, map, n, o = {}) {
    const flat = [], hi = []; for (const p of pts) flat.push(p[0], p[1]); for (const h of holes || []) { hi.push(flat.length / 2); for (const p of h) flat.push(p[0], p[1]) }
    const t = earcut(flat, hi), ids = [], ou = o.u0 || 0, ov = o.v0 || 0
    for (let i = 0; i < flat.length; i += 2) { const p = map(flat[i], flat[i + 1]); ids.push(this.v(p[0], p[1], p[2], n[0], n[1], n[2], flat[i], flat[i + 1], flat[i] - ou, flat[i + 1] - ov)) }
    for (let i = 0; i < t.length; i += 3) {
      const a = t[i], b = t[i + 1], c = t[i + 2], A = map(flat[a * 2], flat[a * 2 + 1]), B = map(flat[b * 2], flat[b * 2 + 1]), C = map(flat[c * 2], flat[c * 2 + 1])
      V.dot(V.cross(V.sub(B, A), V.sub(C, A)), n) > 0 ? this.tri(ids[a], ids[b], ids[c]) : this.tri(ids[a], ids[c], ids[b])
    }
    return this
  }
  // box centred at c with size s; bevel b (0 = sharp). faces: string of faces to skip e.g. 'b' bottom 't' top 'n' +x 's' -x 'e' +z 'w' -z
  box (cx, cy, cz, sx, sy, sz, b = 0, skip = '') {
    const hx = sx / 2, hy = sy / 2, hz = sz / 2; b = Math.min(b, hx * .9, hy * .9, hz * .9)
    const ax = [[0, hx, 1, hy, 2, hz], [1, hy, 2, hz, 0, hx], [2, hz, 0, hx, 1, hy]], code = ['ns', 'tb', 'ew'], c = [cx, cy, cz], h = [hx, hy, hz]
    if (!b) {
      for (let k = 0; k < 3; k++) for (const s of [1, -1]) {
        if (skip.includes(code[k][s > 0 ? 0 : 1])) continue
        const [n, hn, u, hu, v, hv] = ax[k], P = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, d]) => { const p = [...c]; p[n] += s * hn; p[u] += a * s * hu; p[v] += d * hv; return p })
        const N = [0, 0, 0]; N[n] = s
        const uvw = p => n === 1 ? [p[0], p[2]] : n === 0 ? [p[2], p[1]] : [p[0], p[1]]
        const i = P.map(p => { const t = uvw(p); return this.v(p[0], p[1], p[2], N[0], N[1], N[2], t[0], t[1]) }); this.quadI(i[0], i[1], i[2], i[3])
      }
      return this
    }
    // bevelled: 24 vertices with smoothed edge normals via separate edge strips
    const S = (sx, sy, sz, f) => { return [cx + sx * (hx - (f === 0 ? 0 : b)), cy + sy * (hy - (f === 1 ? 0 : b)), cz + sz * (hz - (f === 2 ? 0 : b))] }
    const id = {}; const key = (a, d, e, f) => a + ',' + d + ',' + e + ',' + f
    for (const a of [-1, 1]) for (const d of [-1, 1]) for (const e of [-1, 1]) for (let f = 0; f < 3; f++) {
      const p = S(a, d, e, f), n = [0, 0, 0]; n[f] = [a, d, e][f]; const t = f === 1 ? [p[0], p[2]] : f === 0 ? [p[2], p[1]] : [p[0], p[1]]
      id[key(a, d, e, f)] = this.v(p[0], p[1], p[2], n[0], n[1], n[2], t[0], t[1])
    }
    const q = (A, B, C, D) => { // orient by geometry
      const g = i => [this.P[i * 3], this.P[i * 3 + 1], this.P[i * 3 + 2]], a = g(A), n0 = V.cross(V.sub(g(B), a), V.sub(g(C), a)), m = i => [this.N[i * 3], this.N[i * 3 + 1], this.N[i * 3 + 2]], n1 = V.add(m(A), V.add(m(B), V.add(m(C), m(D))))
      const f = this.flip; this.flip = false; V.dot(n0, n1) >= 0 ? this.quadI(A, B, C, D) : this.quadI(A, D, C, B); this.flip = f
    }
    const T = (A, B, C) => { const g = i => [this.P[i * 3], this.P[i * 3 + 1], this.P[i * 3 + 2]], a = g(A), n0 = V.cross(V.sub(g(B), a), V.sub(g(C), a)), m = i => [this.N[i * 3], this.N[i * 3 + 1], this.N[i * 3 + 2]], n1 = V.add(m(A), V.add(m(B), m(C))); const f = this.flip; this.flip = false; V.dot(n0, n1) >= 0 ? this.tri(A, B, C) : this.tri(A, C, B); this.flip = f }
    const co = ['ns', 'tb', 'ew']
    for (let f = 0; f < 3; f++) for (const s of [1, -1]) { if (skip.includes(co[f][s > 0 ? 0 : 1])) continue; const g = (u, v) => { const k = [0, 0, 0]; k[f] = s; k[(f + 1) % 3] = u; k[(f + 2) % 3] = v; return id[key(k[0], k[1], k[2], f)] }; q(g(-1, -1), g(1, -1), g(1, 1), g(-1, 1)) }
    for (let f = 0; f < 3; f++) { const g = (f + 1) % 3, w = (f + 2) % 3; for (const a of [-1, 1]) for (const d of [-1, 1]) { const k = (e, F) => { const z = [0, 0, 0]; z[f] = a; z[g] = d; z[w] = e; return id[key(z[0], z[1], z[2], F)] }; q(k(-1, f), k(1, f), k(1, g), k(-1, g)) } }
    for (const a of [-1, 1]) for (const d of [-1, 1]) for (const e of [-1, 1]) T(id[key(a, d, e, 0)], id[key(a, d, e, 1)], id[key(a, d, e, 2)])
    return this
  }
  // box from corner to corner
  bx (x0, y0, z0, x1, y1, z1, b = 0, skip = '') { return this.box((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, Math.abs(x1 - x0), Math.abs(y1 - y0), Math.abs(z1 - z0), b, skip) }
  // pieces for the film (this.fine) get as many sides as an accuracy of .8 mm asks for; shapes of eight sides or fewer, and cut glass, are meant to have corners
  sides (r, n, most = 72) { return this.fine && r > .004 ? Math.max(n, Math.min(most, Math.ceil(Math.PI / Math.acos(Math.max(-1, 1 - Math.min(1, .0008 / r)))))) : n }
  // surface of revolution about Y. prof [[r,y],...] bottom to top (outside to the right). crease = angle above which normals split
  lathe (prof, seg = 16, o = {}) {
    { let R = 0, A = 0, L = 0; const k = prof.length - 1, a = prof[0], b = prof[k]; for (let i = 0; i <= k; i++) { R = Math.max(R, prof[i][0]); if (i) { A += (prof[i][0] + prof[i - 1][0]) * (prof[i][1] - prof[i - 1][1]); L += Math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]) } } const ring = Math.hypot(a[0] - b[0], a[1] - b[1]) < L * .1; if (ring) A += (a[0] + b[0]) * (a[1] - b[1]); // a turned body, or a ring closed in itself, drawn from the top down would face inwards. o.inner: meant that way
      if (A < 0 && !o.inner && (ring || Math.max(a[0], b[0]) < R * .72) && (o.a1 ?? TAU) - (o.a0 || 0) > 6.2) { prof = prof.slice().reverse(); if (LOG) LOG(prof, new Error().stack) } }
    const n = prof.length, cr = Math.cos((o.crease ?? 40) * Math.PI / 180), a0 = o.a0 || 0, a1 = o.a1 ?? TAU, sg = [], fine = this.fine && seg > 8 && (o.crease ?? 40) > 25 && !o.sharp; let RM = 0; for (const p of prof) RM = Math.max(RM, p[0]); if (fine) seg = Math.max(seg, Math.ceil(this.sides(RM, seg) * Math.min(1, Math.abs(a1 - a0) / TAU)))
    let L = 0; for (let i = 0; i < n - 1; i++) { const dr = prof[i + 1][0] - prof[i][0], dy = prof[i + 1][1] - prof[i][1], l = Math.hypot(dr, dy); if (l < 1e-6) continue; sg.push({ a: prof[i], b: prof[i + 1], n: [dy / l, -dr / l], v0: L, v1: L + l }); L += l }
    const rm = o.ur || prof.reduce((s, p) => Math.max(s, p[0]), 0)
    for (let k = 0; k < sg.length; k++) {
      const s = sg[k], p = sg[k - 1], q = sg[k + 1], av = (x, y) => { const r = [x[0] + y[0], x[1] + y[1]], l = Math.hypot(r[0], r[1]) || 1; return [r[0] / l, r[1] / l] }
      const na = p && p.n[0] * s.n[0] + p.n[1] * s.n[1] > cr ? av(p.n, s.n) : s.n, nb = q && q.n[0] * s.n[0] + q.n[1] * s.n[1] > cr ? av(q.n, s.n) : s.n
      const l = s.v1 - s.v0, m = fine && RM > .014 && l > .002 ? Math.min(6, Math.max(1, Math.ceil(Math.acos(Math.min(1, na[0] * nb[0] + na[1] * nb[1])) / .24))) : 1 // between smooth points the outline is a curve, not a chord
      const at = t => { if (t <= 0) return [s.a, na, s.v0]; if (t >= 1) return [s.b, nb, s.v1]; const u = 1 - t, h = [u * u * (1 + 2 * t), t * u * u * l, t * t * (3 - 2 * t), -t * t * u * l], e = [-6 * t * u, u * (1 - 3 * t) * l, 6 * t * u, t * (3 * t - 2) * l], T = [[-na[1], na[0]], [-nb[1], nb[0]]], P = [0, 1].map(x => h[0] * s.a[x] + h[1] * T[0][x] + h[2] * s.b[x] + h[3] * T[1][x]), D = [0, 1].map(x => e[0] * s.a[x] + e[1] * T[0][x] + e[2] * s.b[x] + e[3] * T[1][x]), L = Math.hypot(D[0], D[1]) || 1; return [[Math.max(0, P[0]), P[1]], [D[1] / L, -D[0] / L], s.v0 + l * t] }
      for (let w = 0; w < m; w++) { const [pa, qa, va] = at(w / m), [pb, qb, vb] = at((w + 1) / m), A = [], B = []
        for (let i = 0; i <= seg; i++) {
          const t = a0 + (a1 - a0) * i / seg, c = Math.cos(t), d = Math.sin(t), u = (a1 - a0) * i / seg * rm
          A.push(this.v(pa[0] * c, pa[1], -pa[0] * d, qa[0] * c, qa[1], -qa[0] * d, u, va)); B.push(this.v(pb[0] * c, pb[1], -pb[0] * d, qb[0] * c, qb[1], -qb[0] * d, u, vb))
        }
        for (let i = 0; i < seg; i++) { if (pa[0] < 1e-6) this.tri(A[i], B[i + 1], B[i]); else if (pb[0] < 1e-6) this.tri(A[i], A[i + 1], B[i]); else this.quadI(A[i], A[i + 1], B[i + 1], B[i]) }
      }
    }
    return this
  }
  cyl (x, y0, z, y1, r0, r1 = r0, seg = 12, caps = true) { this.push(M4.t(x, 0, z)); this.lathe(caps ? [[0, y0], [r0, y0], [r1, y1], [0, y1]] : [[r0, y0], [r1, y1]], seg); return this.pop() }
  ellipsoid (x, y, z, rx, ry, rz, nu = 16, nv = 10) {
    if (this.fine && (nu > 8 || Math.max(rx, rz) > .03)) { nu = this.sides(Math.max(rx, rz), nu); nv = Math.max(nv, Math.ceil(this.sides(Math.max(rx, ry, rz), nv * 2) / 2)) }
    return this.grid(nu, nv, (u, v) => { const a = -u * TAU, b = (v - .5) * Math.PI, c = Math.cos(b); return [x + rx * c * Math.cos(a), y + ry * Math.sin(b), z + rz * c * Math.sin(a)] },
      { normal: (u, v) => { const a = -u * TAU, b = (v - .5) * Math.PI, c = Math.cos(b); return V.norm([c * Math.cos(a) / rx, Math.sin(b) / ry, c * Math.sin(a) / rz]) }, uv: [TAU * (rx + rz) / 2, Math.PI * ry] })
  }
  // cushion: superellipsoid box, w x h x d centred; p = squareness
  cushion (x, y, z, w, h, d, o = {}) {
    const e1 = o.e1 ?? .45, e2 = o.e2 ?? .28, nu = o.nu || (this.fine ? 64 : 24), nv = o.nv || (this.fine ? 22 : 10), sp = (a, p) => Math.sign(a) * Math.pow(Math.abs(a), p)
    return this.grid(nu, nv, (u, v) => { const a = -u * TAU + .7853982, b = (v - .5) * Math.PI, cb = sp(Math.cos(b), e1); return [x + w / 2 * cb * sp(Math.cos(a), e2) * 1, y + h / 2 * sp(Math.sin(b), e1 * (o.top ?? 1.6)), z + d / 2 * cb * sp(Math.sin(a), e2)] }, { wrapU: true, uv: [w + d, h + d * .5], uvf: (u, v, p) => [p[0] - x, p[2] - z + (p[1] - y)] })
  }
  // tube along points; r number or fn(t)
  tube (pts, r, seg = 8, o = {}) {
    let Q = null; if (this.fine && !o.sharp && pts.length > 3) { const b = bendy(pts, !!o.closed); if (b) { pts = b.pts; Q = b.at } } // for the film a bent rod is a curve, not a chain of straight pieces
    const n = pts.length, closed = !!o.closed, R = typeof r === 'function' ? r : () => r, T = []; let L = 0; if (this.fine && (seg > 6 || R(.5) > .015) && !o.sharp) seg = this.sides(Math.max(R(0), R(.5), R(1)), seg, 40)
    for (let i = 0; i < n; i++) { const a = pts[closed ? (i - 1 + n) % n : Math.max(0, i - 1)], b = pts[closed ? (i + 1) % n : Math.min(n - 1, i + 1)]; T.push(V.norm(V.sub(b, a))) }
    let N = Math.abs(T[0][1]) < .9 ? V.norm(V.cross(T[0], [0, 1, 0])) : V.norm(V.cross(T[0], [1, 0, 0])); if (o.up) N = V.norm(V.cross(T[0], o.up))
    const rings = [], cnt = closed ? n + 1 : n
    const N0 = N
    for (let k = 0; k < cnt; k++) {
      const i = k % n; if (k) { L += V.len(V.sub(pts[i], pts[(k - 1) % n])); N = V.norm(V.sub(N, V.mul(T[i], V.dot(N, T[i])))) } if (closed && k === n) N = N0
      const B = V.cross(T[i], N), rr = R(Q ? Q[k] : k / (cnt - 1)), ring = [], ex = o.ex || 1
      for (let j = 0; j <= seg; j++) { const a = j / seg * TAU, c = Math.cos(a), s = Math.sin(a), d = V.add(V.mul(N, c), V.mul(B, s)), q = V.mad(V.mad(pts[i], N, c * rr), B, s * rr * ex); ring.push(this.v(q[0], q[1], q[2], d[0], d[1], d[2], j / seg * TAU * rr, L)) }
      rings.push(ring)
    }
    for (let k = 0; k + 1 < cnt; k++) for (let j = 0; j < seg; j++) this.quadI(rings[k][j], rings[k][j + 1], rings[k + 1][j + 1], rings[k + 1][j])
    if (!closed && o.caps !== false) for (const [k, s] of [[0, -1], [cnt - 1, 1]]) { const d = V.mul(T[k], s), c = this.v(...pts[k], ...d), ids = []; for (let j = 0; j < seg; j++) { const a = rings[k][j]; const sv = this.xf; this.xf = null; const fl = this.flip; const nn = sv ? M4.n(sv, ...d) : d; ids.push(this.v(this.P[a * 3], this.P[a * 3 + 1], this.P[a * 3 + 2], ...nn)); this.xf = sv; this.flip = fl } for (let j = 0; j < seg; j++) s > 0 ? this.tri(c, ids[j], ids[(j + 1) % seg]) : this.tri(c, ids[(j + 1) % seg], ids[j]) }
    return this
  }
  // sweep a profile [[out,up],...] along a path. path points {p:[x,y,z], o:[outward unit, already mitred], u:[up unit]}
  sweepF (prof, frames, o = {}) {
    const m = prof.length, n = frames.length, closed = !!o.closed, cr = Math.cos((o.crease ?? 35) * Math.PI / 180), sg = []; let L = 0, ar = 0
    for (let i = 0; i < m; i++) { const a = prof[i], b = prof[(i + 1) % m]; ar += a[0] * b[1] - b[0] * a[1] }
    const inv = o.inv ?? ar < 0 // the closing line of the profile lies on the wall, so its turning sense tells which side is outside
    for (let i = 0; i < m - 1; i++) { const a = prof[i], b = prof[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy); if (l < 1e-6) continue; sg.push({ a, b, n: [dy / l * (inv ? -1 : 1), -dx / l * (inv ? -1 : 1)], v0: L, v1: L + l }); L += l }
    const S = [0]; for (let i = 1; i < n + (closed ? 1 : 0); i++) S.push(S[i - 1] + V.len(V.sub(frames[i % n].p, frames[i - 1].p)))
    const pt = (f, q) => V.mad(V.mad(f.p, f.o, q[0]), f.u, q[1]), nm = (f, q) => V.norm(V.add(V.mul(f.on || V.norm(f.o), q[0]), V.mul(f.un || f.u, q[1]))) /* un: the way up for the light, where u only shifts the outline (a level cut through a sloping moulding) */
    for (let k = 0; k < sg.length; k++) {
      const s = sg[k], p = sg[k - 1], q = sg[k + 1], t0 = this.tint, av = (x, y) => { const r = [x[0] + y[0], x[1] + y[1]], l = Math.hypot(...r) || 1; return [r[0] / l, r[1] / l] }, dt = (x, y) => x.n[0] * y.n[0] + x.n[1] * y.n[1]
      const na = p && dt(p, s) > cr ? av(p.n, s.n) : s.n, nb = q && dt(q, s) > cr ? av(q.n, s.n) : s.n; if (o.wx && (s.n[1] > .3 || (o.wy !== undefined && s.a[1] >= o.wy && s.n[1] > -.25))) this.tint = o.wx; if (o.tf) this.tint = o.tf(s) // what faces the sky is dark from the weather
      for (let i = 0; i < n - (closed ? 0 : 1); i++) {
        const f = frames[i], g = frames[(i + 1) % n]; if (g.brk) continue
        // hard corners: use the segment normal
        const fo = { on: f.on2 || f.on }, go = { on: g.on }
        const A = pt(f, s.a), B = pt(g, s.a), C = pt(g, s.b), D = pt(f, s.b), F1 = { ...f, on: fo.on }, G1 = { ...g, on: go.on }
        const n1 = nm(F1, na), n2 = nm(G1, na), n3 = nm(G1, nb), n4 = nm(F1, nb)
        const a = this.v(...A, ...n1, S[i], s.v0), b = this.v(...B, ...n2, S[i + 1], s.v0), c = this.v(...C, ...n3, S[i + 1], s.v1), d = this.v(...D, ...n4, S[i], s.v1)
        const gn = V.cross(V.sub(B, A), V.sub(D, A)), al = V.len(gn) > 1e-12 ? V.dot(gn, n1) : V.dot(V.cross(V.sub(C, B), V.sub(D, B)), n1)
        al >= 0 ? this.quadI(a, b, c, d) : this.quadI(a, d, c, b)
      }
      this.tint = t0
    }
    if (!closed && o.caps) {
      for (const [k, s] of [[0, -1], [n - 1, 1]]) { const f = frames[k], t = V.norm(V.sub(frames[Math.min(n - 1, k + 1)].p, frames[Math.max(0, k - 1)].p)), nn = V.mul(t, s); this.poly(prof.map(q => [q[0], q[1]]), null, (a, b) => pt(f, [a, b]), nn) }
    }
    return this
  }
  // extrude polygon (x,y) with holes from z0 to z1; bevel optional on front (z1) edge
  extrude (pts, holes, z0, z1, o = {}) {
    const ar = p => { let s = 0; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; s += a[0] * b[1] - b[0] * a[1] } return s }
    const ccw = p => ar(p) >= 0 ? p : [...p].reverse(), cw = p => ar(p) < 0 ? p : [...p].reverse()
    const P = ccw(pts), H = (holes || []).map(cw), b = o.bevel || 0
    const inset = (p, d) => p.map((q, i) => { const a = p[(i - 1 + p.length) % p.length], c = p[(i + 1) % p.length], e1 = [q[0] - a[0], q[1] - a[1]], e2 = [c[0] - q[0], c[1] - q[1]], l1 = Math.hypot(...e1) || 1, l2 = Math.hypot(...e2) || 1, n1 = [-e1[1] / l1, e1[0] / l1], n2 = [-e2[1] / l2, e2[0] / l2], k = Math.max(.35, 1 + n1[0] * n2[0] + n1[1] * n2[1]); return [q[0] + (n1[0] + n2[0]) / k * d, q[1] + (n1[1] + n2[1]) / k * d] })
    const Pf = b ? inset(P, b) : P, Hf = b ? H.map(h => inset(h, b)) : H
    if (!o.noFront) this.poly(Pf, Hf, (x, y) => [x, y, z1], [0, 0, 1])
    if (o.back) this.poly(P, H, (x, y) => [x, y, z0], [0, 0, -1])
    const cr = Math.cos((o.crease ?? 35) * Math.PI / 180)
    for (const [q, qf] of [[P, Pf], ...H.map((h, i) => [h, Hf[i]])]) {
      const n = q.length, N = q.map((a, i) => { const c = q[(i + 1) % n], l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1; return [(c[1] - a[1]) / l, -(c[0] - a[0]) / l] }); let L = 0
      for (let i = 0; i < n; i++) {
        const a = q[i], c = q[(i + 1) % n], na = N[(i - 1 + n) % n], nb = N[i], nc = N[(i + 1) % n], l = Math.hypot(c[0] - a[0], c[1] - a[1]); if (l < 1e-7) continue
        const m1 = na[0] * nb[0] + na[1] * nb[1] > cr ? V.norm([na[0] + nb[0], na[1] + nb[1], 0]) : [...nb, 0], m2 = nc[0] * nb[0] + nc[1] * nb[1] > cr ? V.norm([nc[0] + nb[0], nc[1] + nb[1], 0]) : [...nb, 0]
        const zt = z1 - b, A = this.v(a[0], a[1], z0, ...m1, L, z0), B = this.v(c[0], c[1], z0, ...m2, L + l, z0), C = this.v(c[0], c[1], zt, ...m2, L + l, zt), D = this.v(a[0], a[1], zt, ...m1, L, zt); this.quadI(A, B, C, D)
        if (b) { const af = qf[i], cf = qf[(i + 1) % n], z = [0, 0, 1], k1 = V.norm(V.add(m1, z)), k2 = V.norm(V.add(m2, z)); const E = this.v(cf[0], cf[1], z1, ...k2, L + l, z1), G = this.v(af[0], af[1], z1, ...k1, L, z1), C2 = this.v(c[0], c[1], zt, ...k2, L + l, zt), D2 = this.v(a[0], a[1], zt, ...k1, L, zt); this.quadI(D2, C2, E, G) }
        L += l
      }
    }
    return this
  }
  bbox () { const a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9]; for (let i = 0; i < this.nv; i++) for (let k = 0; k < 3; k++) { const x = this.P[i * 3 + k]; if (x < a[k]) a[k] = x; if (x > b[k]) b[k] = x } return [a, b] }
}
// helpers for 2D outlines
export const arc = (cx, cy, r, a0, a1, n, ry = r) => Array.from({ length: n + 1 }, (_, i) => { const a = a0 + (a1 - a0) * i / n; return [cx + r * Math.cos(a), cy + ry * Math.sin(a)] })
export const bez = (p0, p1, p2, p3, n = 10) => Array.from({ length: n + 1 }, (_, i) => { const t = i / n, s = 1 - t, k = [s * s * s, 3 * s * s * t, 3 * s * t * t, t * t * t]; return p0.map((_, d) => k[0] * p0[d] + k[1] * p1[d] + k[2] * p2[d] + k[3] * p3[d]) })
export const rng = seed => { let s = seed >>> 0 || 1; return () => { s = Math.imul(s ^ s >>> 15, 1 | s); s = s + Math.imul(s ^ s >>> 7, 61 | s) ^ s; return ((s ^ s >>> 14) >>> 0) / 4294967296 } }
// scroll (volute) in 2D: n turns, from outer radius r0 to r1
export const scroll = (cx, cy, r0, r1, a0, turns, n = 24, dir = 1) => Array.from({ length: n + 1 }, (_, i) => { const t = i / n, r = r0 * Math.pow(r1 / r0, t), a = a0 + dir * turns * TAU * t; return [cx + r * Math.cos(a), cy + r * Math.sin(a)] })

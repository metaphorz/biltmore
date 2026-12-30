// player.js : the visitor. Moves on foot, climbs stairs, finds a way to a place that was tapped
import { inside } from './walk.js'
export const EYE = 1.62, LOW = .95 // eye of a visitor who stands, who crouches
const wrap = a => { while (a > Math.PI) a -= 2 * Math.PI; while (a < -Math.PI) a += 2 * Math.PI; return a }
export class Player {
  constructor (W, E) { this.W = W; this.air = null; this.crouch = false; this.base = null; this.A = E ? new Air(E, W) : null; this.p = { x: 0, y: 0, z: 0, f: null }; this.vx = 0; this.vz = 0; this.yaw = 0; this.pitch = 0; this.eyeY = 0; this.path = null; this.stuck = 0; this.dist = 0; this.steer = false; this.hit = null }
  // put the visitor somewhere: the nearest place with a floor and enough room
  place (x, y, z, yaw = 0, pitch = 0) {
    this.body(false); const W = this.W; let best = null
    for (let r = 0; r < 3 && !best; r += .15) for (let i = 0, n = r ? Math.ceil(r * 14) : 1; i < n && !best; i++) { const a = i / n * 6.2832, q = W.slide(x + Math.cos(a) * r, z + Math.sin(a) * r, y, .26); if (!q) continue; const f = W.floorAt(q[0], q[1], y + .1); if (f && Math.abs(f.y - y) < .75) best = { x: q[0], z: q[1], y: f.y, f: f.f } }
    if (!best) return false; Object.assign(this.p, best); this.yaw = yaw; this.pitch = pitch; this.vx = this.vz = 0; this.path = null; this.air = null; this.crouch = false; this.body(); this.eyeY = this.p.y + EYE; this.base = [this.p.x, this.p.y, this.p.z]; return true
  }
  // want: fwd, side (-1..1), run ; returns true while moving
  body (low = this.crouch) { this.W.tall = low ? 1.05 : 1.7; this.W.low = .38 }
  // down on one's knees and up again, where there is room to stand
  stoop () { if (this.air) return false; if (this.crouch) { this.body(false); const q = this.W.slide(this.p.x, this.p.z, this.p.y, .24); if (!q || Math.hypot(q[0] - this.p.x, q[1] - this.p.z) > .05) { this.body(); return false } } this.crouch = !this.crouch; this.body(); return true }
  // in the air: want.up lifts, a floor under the feet ends the flight. this.air is the zone one is in
  fly (dt, want) {
    const p = this.p, A = this.A, W = this.W, s = Math.sin(this.yaw), c = Math.cos(this.yaw), out = A.ext(this.air), sp = (out ? 5.5 : 2.6) * (want.run ? 2.6 : 1), l = Math.max(1, Math.hypot(want.fwd, want.side)), wx = (s * want.fwd + c * want.side) / l * sp, wz = (-c * want.fwd + s * want.side) / l * sp, wy = want.up * (out ? 4 : 1.7) * (want.run ? 2.2 : 1), k = 1 - Math.exp(-dt * 6)
    this.path = null; this.wish = null; this.stuck = 0; this.vx += (wx - this.vx) * k; this.vz += (wz - this.vz) * k; this.vy += (wy - this.vy) * k; const d = Math.hypot(this.vx, this.vz, this.vy) * dt; if (d < 2e-4) { this.eyeY = p.y + EYE; return false }
    W.low = EYE - .3; W.tall = EYE + .15; const n = Math.ceil(d / .08), was = A.solid(p.x, p.y + EYE, p.z, this.air)
    const go = (dx, dy, dz) => { const q = dx || dz ? W.slide(p.x + dx, p.z + dz, p.y, .22) : [p.x, p.z]; if (!q) return false; const y = p.y + dy, e = y + EYE; if (dy) { const r = W.slide(q[0], q[1], y, .2); if (!r || Math.hypot(r[0] - q[0], r[1] - q[1]) > .03) return false } const z = A.at(q[0], e, q[1], this.air, dy); if (!z || !was && A.solid(q[0], e, q[1], z)) return false; p.x = q[0]; p.z = q[1]; p.y = y; this.air = z; return true }
    for (let i = 0; i < n && this.air; i++) { const dx = this.vx * dt / n, dz = this.vz * dt / n, dy = this.vy * dt / n; if ((dx || dz) && !go(dx, 0, dz) && !go(dx, 0, 0) && !go(0, 0, dz)) this.vx = this.vz = 0
      const f = W.floor1(p.x, p.z, p.y); if (f && p.y + dy <= f.y) { this.body(false); const q = dy < 0 && W.slide(p.x, p.z, f.y, .24), h = q && W.floorAt(q[0], q[1], f.y); if (h && Math.hypot(q[0] - p.x, q[1] - p.z) < .5) { Object.assign(p, { x: q[0], z: q[1], y: h.y, f: h.f }); this.air = null; this.vy = 0 } else { p.y = Math.max(p.y, f.y); this.vy = 0; W.low = EYE - .3; W.tall = EYE + .15 } } else if (dy && !go(0, dy, 0)) this.vy = 0 }
    if (this.air) p.f = { z: this.air }; this.body(); this.eyeY = p.y + EYE; return true
  }
  step (dt, want) {
    if (this.A && !this.air && want.up > 0) { this.crouch = false; this.air = this.p.f.z; this.vy = 0 } if (this.air) return this.fly(dt, want); this.base = [this.p.x, this.p.y, this.p.z]
    const p = this.p; let wx = 0, wz = 0, sp = this.crouch ? 1.1 : want.run ? 4.6 : 2.35; const s = Math.sin(this.yaw), c = Math.cos(this.yaw)
    if (want.fwd || want.side) { this.path = null; const l = Math.max(1, Math.hypot(want.fwd, want.side)); wx = (s * want.fwd + c * want.side) / l; wz = (-c * want.fwd + s * want.side) / l }
    else if (this.path) { const q = this.path[0], d = Math.hypot(q[0] - p.x, q[1] - p.z); if (d < (this.path.length > 1 ? .22 : .08)) { this.path.shift(); if (!this.path.length) { this.path = null; this.onArrive && this.onArrive() } } else { wx = (q[0] - p.x) / d; wz = (q[1] - p.z) / d; sp = this.path.length > 1 || d > .8 ? (this.far ? 3.6 : 2.6) : 1.6
      if (this.steer) { const t = this.path[Math.min(1, this.path.length - 1)], b = Math.atan2(t[0] - p.x, -(t[1] - p.z)), e = wrap(b - this.yaw); if (Math.abs(e) > .3) this.yaw += Math.sign(e) * Math.min(Math.abs(e) - .25, 1.7 * dt); this.pitch += (0 - this.pitch) * Math.min(1, dt * 1.2) } } }
    const k = 1 - Math.exp(-dt * (wx || wz ? 9 : 13)); this.vx += (wx * sp - this.vx) * k; this.vz += (wz * sp - this.vz) * k; const v = Math.hypot(this.vx, this.vz); let moved = 0; this.wish = wx || wz ? [wx, wz] : null
    if (v > .02) { const x = p.x, z = p.z; this.W.move(p, this.vx * dt, this.vz * dt); moved = Math.hypot(p.x - x, p.z - z); this.dist += moved; if (moved < v * dt * .5) { const f = moved / (v * dt); this.vx *= .5 + f; this.vz *= .5 + f; this.stuck += dt } else this.stuck = 0; if (this.path && this.stuck > .7) { this.path = null; this.stuck = 0; this.onArrive && this.onArrive() } } else { this.vx = this.vz = 0; this.stuck = 0 }
    const e = p.y + (this.crouch ? LOW : EYE), g = e - this.eyeY; if (Math.abs(g) > 1.2) this.eyeY = e; else this.eyeY += g * (1 - Math.exp(-dt * 10)); return v > .02 || Math.abs(g) > .002
  }
  // way to a place on foot. A* over a grid of places a body fits; ends as near as it can get
  route (x1, z1, y1, max = 5000) {
    const W = this.W, G = .22, R = .25, s = this.p, H = [], S = new Map(), key = (i, k, y) => i * 73856093 ^ k * 19349663 ^ Math.round(y / .45) * 83492791, push = n => { let i = H.push(n) - 1; while (i) { const j = i - 1 >> 1; if (H[j].f <= H[i].f) break; [H[i], H[j]] = [H[j], H[i]]; i = j } }, pop = () => { const t = H[0], l = H.pop(); if (H.length) { H[0] = l; let i = 0; for (;;) { let j = 2 * i + 1; if (j >= H.length) break; if (j + 1 < H.length && H[j + 1].f < H[j].f) j++; if (H[i].f <= H[j].f) break; [H[i], H[j]] = [H[j], H[i]]; i = j } } return t }
    const h = p => Math.hypot(p.x - x1, p.z - z1) + Math.abs(p.y - y1) * 1.5, n0 = { i: 0, k: 0, p: { x: s.x, y: s.y, z: s.z, f: s.f }, g: 0, up: null }; n0.h = n0.f = h(n0.p); push(n0); S.set(key(0, 0, s.y), n0); let best = n0, cnt = 0
    while (H.length && cnt++ < max) { const n = pop(); if (n.done) continue; n.done = true; if (n.h < best.h) best = n; if (n.h < G * 1.1) break
      for (let a = 0; a < 8; a++) { const di = [1, 1, 0, -1, -1, -1, 0, 1][a], dk = [0, 1, 1, 1, 0, -1, -1, -1][a], i = n.i + di, k = n.k + dk, tx = s.x + i * G, tz = s.z + k * G, q = { x: n.p.x, y: n.p.y, z: n.p.z, f: n.p.f }; if (!W.move(q, tx - q.x, tz - q.z, R) || Math.abs(q.x - tx) + Math.abs(q.z - tz) > .07) continue; const id = key(i, k, q.y), g = n.g + G * (di && dk ? 1.414 : 1), o = S.get(id); if (o && (o.done || o.g <= g)) continue; const m = { i, k, p: q, g, h: h(q), up: n }; m.f = g + m.h * 1.05; S.set(id, m); push(m) } }
    const P = []; for (let n = best; n; n = n.up) P.push([n.p.x, n.p.z, n.p.y]); P.reverse(); if (P.length < 2) return null
    // straighten: walk directly where nothing is in the way
    const out = []; let i = 0; while (i < P.length - 1) { let j = Math.min(P.length - 1, i + 40); for (; j > i + 1; j--) { const q = { x: P[i][0], y: P[i][2], z: P[i][1] }; const dx = P[j][0] - q.x, dz = P[j][1] - q.z; if (W.move(q, dx, dz, .25) && Math.hypot(q.x - P[j][0], q.z - P[j][1]) < .08 && Math.abs(q.y - P[j][2]) < .3) break } out.push(P[j]); i = j } if (best.h < .3) out[out.length - 1] = [x1, z1, y1]; out.len = best.g; out.short = best.h; return out
  }
  go (x, z, y, steer) { const r = this.route(x, z, y); this.path = r; this.far = r && r.len > 7; this.steer = steer; return r }
  // where a line of sight meets the floor or, first, a wall: [x, y, z, wall?]
  aim (o, d, far = 75) {
    const W = this.W, st = .07; let a = o.slice()
    for (let t = st; t < far; t += st) { const b = [o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t], f = W.floor1(b[0], b[2], a[1] - W.up + (t > .5 ? .42 : 0)) /* .42: the front of a step counts as the step */; if (f && f.y >= b[1] - .01) return [b[0], f.y, b[2], false]
      for (const s of W.hs.get((Math.floor(b[0] / 2) + 2048) * 4096 + Math.floor(b[2] / 2) + 2048) || []) { if (b[1] < s[4] || b[1] > s[5]) continue; const ex = s[2] - s[0], ez = s[3] - s[1], dx = b[0] - a[0], dz = b[2] - a[2], q = dx * ez - dz * ex; if (Math.abs(q) < 1e-9) continue; const u = ((s[0] - a[0]) * ez - (s[1] - a[2]) * ex) / q, v = ((s[0] - a[0]) * dz - (s[1] - a[2]) * dx) / q; if (u >= 0 && u <= 1 && v >= 0 && v <= 1) { const l = Math.hypot(d[0], d[2]) || 1, x = a[0] - d[0] / l * .3, z = a[2] - d[2] / l * .3, g = W.floor1(x, z, a[1]); return g ? [x, g.y, z, true] : null } } a = b }
    return null
  }
}
// doors.js part: every opening with leaves is one door for the visitor
export class Doors {
  constructor (E, W) { this.E = E; this.W = W; this.all = []; this.by = new Map(); this.busy = new Set()
    for (const [op, l] of E.byOp) { const g = { op, l, jib: l.some(d => d.jib), win: l.some(d => d.win), name: l.find(d => d.name)?.name || 'Door', locked: l.some(d => d.locked), seg: [], z: new Set() }; let x = 0, y = 1e9, z = 0; for (const d of l) { const b = E.M.libs[d.h].box, m = d.m, w = b[3]; g.seg.push([m[9], m[11], m[9] + m[0] * w, m[11] + m[2] * w, m[10] + b[1], m[10] + b[4]]); x += (m[9] + m[0] * w / 2) / l.length; z += (m[11] + m[2] * w / 2) / l.length; y = Math.min(y, m[10]); d.full = (d.open || 1) * d.max; g.z.add(d.zone) } g.c = [x, y, z]; g.t = g.to = l[0].jib || !l[0].open ? 0 : 1; this.all.push(g); this.by.set(op, g) }
    this.wall() }
  wall () { this.W.dyn = this.all.filter(g => g.t < .55).flatMap(g => g.seg) }
  set (g, to) { if (g.locked || g.to === to) return false; g.to = to; this.busy.add(g); if (this.moved) this.moved(g, to); return true }
  step (dt, p) { for (const g of this.busy) { if (g.to < g.t && this.touch(g, p, .34)) { g.to = 1; continue } const was = g.t < .55; g.t += Math.sign(g.to - g.t) * Math.min(Math.abs(g.to - g.t), dt / (g.win ? .7 : .85)); const e = g.t * g.t * (3 - 2 * g.t); for (const d of g.l) this.E.setDoor(this.E.M.doors.indexOf(d), d.full * e); if (was !== g.t < .55) this.wall(); if (g.t === g.to) { this.busy.delete(g); this.E.shadowDirty = true } } return this.busy.size > 0 }
  touch (g, p, r) { if (Math.abs(p.y - g.c[1]) > 1.2) return false; return g.seg.some(([a, b, c, d]) => { const x = c - a, z = d - b, t = Math.max(0, Math.min(1, ((p.x - a) * x + (p.z - b) * z) / (x * x + z * z || 1))); return Math.hypot(p.x - a - x * t, p.z - b - z * t) < r }) }
  // the door in front of the visitor
  front (p, yaw, far = 1.9) { let best = null, bs = 1e9; const dx = Math.sin(yaw), dz = -Math.cos(yaw); for (const g of this.all) { if (Math.abs(g.c[1] - p.y) > 1.3) continue; const x = g.c[0] - p.x, z = g.c[2] - p.z, d = Math.hypot(x, z); if (d > far + (g.t < .5 ? .3 : 0)) continue; const f = (x * dx + z * dz) / (d || 1); if (f < (d < .7 ? .3 : .72)) continue; const s = d * (2 - f) + (g.t < .5 ? 0 : .6); if (s < bs) { bs = s; best = g } } return best }
  // the leaf a line of sight meets: [door, distance]
  aim (o, d, far = 9) { let best = null; for (const g of this.all) { if (Math.hypot(g.c[0] - o[0], g.c[2] - o[2]) > far) continue; for (const l of g.l) { const m = l.m, b = this.E.M.libs[l.h].box, a = l.a, c = Math.cos(a), s = Math.sin(a), ux = m[0] * c + m[6] * s, uz = m[2] * c + m[8] * s, q = d[0] * uz - d[2] * ux; if (Math.abs(q) < 1e-6) continue; const ex = m[9] - o[0], ez = m[11] - o[2], t = (ex * uz - ez * ux) / q, u = (ex * d[2] - ez * d[0]) / q, y = o[1] + d[1] * t; if (t > .1 && t < far && u > 0 && u < b[3] && y > m[10] && y < m[10] + b[4] && (!best || t < best[1])) best = [g, t] } } return best }
}

// where one can fly: rooms up to their ceilings, from one to the next only where an opening joins them; outside over the ground and round the roofs
export class Air {
  constructor (E, W) { this.E = E; this.W = W; this.R = []; this.by = new Map(); this.L = new Map(); const add = (a, b) => { if (!this.L.has(a)) this.L.set(a, new Set()); this.L.get(a).add(b) }, K = id => { const z = E.byId.get(id); return z && !z.ext ? id : '' }; for (const l of E.M.links) { add(K(l.a), K(l.b)); add(K(l.b), K(l.a)) }
    for (const z of E.zones) if (z.room && !z.ext) { const P = z.room.poly, xs = P.map(p => p[0]), zs = P.map(p => p[1]), r = { id: z.id, P, y: z.room.y, h: z.room.h, c: z.room.cells, b: [Math.min(...xs), Math.min(...zs), Math.max(...xs), Math.max(...zs)] }; this.R.push(r); this.by.set(z.id, r) }
    const a = E.M.air, raw = t => Uint8Array.from(atob(t), c => c.charCodeAt(0)); if (a) { this.a = a; this.B = raw(a.b); this.G = new Int16Array(raw(a.g[3]).buffer) } }
  ext (id) { return !this.by.has(id) }
  over (r, x, z) { return x > r.b[0] && x < r.b[2] && z > r.b[1] && z < r.b[3] && inside(r.P, x, z) }
  top (r, x, z) { if (r.c) for (const c of r.c) if (inside(c.p, x, z)) return Math.min(r.y + r.h + 9, c.h[0] * x + c.h[1] * z + c.h[2]); return r.y + r.h }
  has (r, x, y, z) { return this.over(r, x, z) && y > r.y - .05 && y < this.top(r, x, z) - .14 }
  // the zone at a point for somebody who comes from zone cur; null: one cannot get there
  at (x, y, z, cur, dy) {
    const r = this.by.get(cur), L = this.L.get(r ? cur : '') || new Set(); if (r && this.has(r, x, y, z)) return cur; let other = false; for (const q of this.R) if (q !== r && this.has(q, x, y, z)) { if (L.has(q.id)) return q.id; other = true }
    if (other) return null; if (!r) return Math.abs(x) < 230 && Math.abs(z) < 230 && y < 90 && y > this.ground(x, z) + .7 ? cur : null
    if (this.over(r, x, z)) return null; if (dy > 0) return null /* in a doorway */; if (L.has('')) { const f = this.W.floor1(x, z, y), e = f && this.E.byId.get(f.f.z); if (e && e.ext) return e.id } return cur }
  ground (x, z) { if (!this.G) return -1e9; const [o, s, n] = this.a.g, u = (x - o) / s, v = (z - o) / s, i = Math.max(0, Math.min(n - 2, Math.floor(u))), k = Math.max(0, Math.min(n - 2, Math.floor(v))), a = u - i, b = v - k, h = (i, k) => this.G[k * n + i] / 20; return Math.max(-1e3, (h(i, k) * (1 - a) + h(i + 1, k) * a) * (1 - b) + (h(i, k + 1) * (1 - a) + h(i + 1, k + 1) * a) * b) }
  // inside the shell of a roof
  solid (x, y, z, id) { if (!this.B || !this.ext(id)) return false; const a = this.a, i = Math.floor((x - a.x0) / a.s), k = Math.floor((z - a.z0) / a.s); if (i < 0 || k < 0 || i >= a.nx || k >= a.nz) return false; const q = k * a.nx + i, h = this.B[a.nx * a.nz + q] * .2; return h > 0 && y < h + .4 && y > this.B[q] * .2 - .3 }
}
// blinds at the windows: rolled up, or down to where they usually hang
export class Shades {
  constructor (E, D) { this.E = E; this.busy = new Set(); const N = E.shades.filter(s => s.net)
    // the net curtains of one arch belong to the glass door in it
    for (const s of N) { let b = null, bd = 1.9; for (const g of D ? D.all : []) if (g.win) { const d = Math.hypot(g.c[0] - s.m[9], g.c[2] - s.m[11]); if (d < bd) { bd = d; b = g } } s.door = b; if (b) (b.nets = b.nets || []).push(s) } if (D) D.moved = (g, to) => { for (const s of g.nets || []) this.set(s, to ? 0 : 1) } }
  set (s, to) { if (s.to !== to) { s.to = to; this.busy.add(s) } }
  // the blind a line of sight meets, rolled up or not: [blind, distance]
  aim (o, d, zone, far = 6) { let best = null; for (const s of this.E.shades) { if (s.z !== zone && !(s.net && zone && zone.ext)) continue; const m = s.m, e = [m[9] + m[6] * s.d - o[0], m[10] + m[7] * s.d - o[1], m[11] + m[8] * s.d - o[2]], n = d[0] * m[6] + d[1] * m[7] + d[2] * m[8]; if (Math.abs(n) < 1e-4) continue; const t = (e[0] * m[6] + e[1] * m[7] + e[2] * m[8]) / n; if (t < .1 || t > far || best && t > best[1]) continue; const q = [0, 1, 2].map(k => d[k] * t - e[k]), u = q[0] * m[0] + q[1] * m[1] + q[2] * m[2], v = q[0] * m[3] + q[1] * m[4] + q[2] * m[5]; if (s.net && s.to === 0 && s.door && s.door.to && u * s.net < s.w * .55) continue /* an open doorway: only the gathered cloth counts */; if (Math.abs(u) < s.w + .04 && v < .1 && v > -s.len - .06) best = [s, t] } return best }
  use (s) { const to = s.to ? 0 : 1; for (const q of s.net && s.door ? s.door.nets : [s]) this.set(q, to) }
  step (dt) { for (const s of this.busy) { s.t += Math.sign(s.to - s.t) * Math.min(Math.abs(s.to - s.t), dt / .8); const e = s.t * s.t * (3 - 2 * s.t), a = s.net ? .17 : Math.min(.5, .1 / s.len); this.E.setShade(s, a + (1 - a) * e); if (s.t === s.to) { this.busy.delete(s); this.E.shadowDirty = true } } return this.busy.size > 0 }
}

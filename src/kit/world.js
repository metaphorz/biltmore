// world.js : the house as zones (rooms), faces, openings, instances, lights, doors, collision
import { Geo, V, M4, TAU, at, rng } from './geo.js'
import { M, MATS } from './mats.js'
import * as A from './arch.js'
import { X, Z, Face, Opening, inPoly } from './arch.js'

export class Zone { constructor (id, o) { this.id = id; this.name = o.name || id; this.level = o.level; this.ext = !!o.ext; this.veg = !!o.veg; this.when = o.when; this.lamps = o.lamps; this.g = new Geo(); this.inst = []; this.lights = []; this.art = []; this.walk = []; this.solid = []; this.block = []; this.notes = []; this.spots = [] } }

const FINE = typeof process !== 'undefined' && !!process.env.FILM
export class Lib {
  constructor () { this.map = new Map(); this.list = [] }
  get (key, make) { let i = this.map.get(key); if (i === undefined) { const g = new Geo(1024); g.fine = FINE; const r = make(g) || {}; const b = g.bbox(); i = this.list.length; this.list.push({ key, g, b, foot: r.foot === undefined ? [b[0][0], b[0][2], b[1][0], b[1][2]] : r.foot, lights: r.lights || [], tall: r.tall ?? b[1][1], low: r.low ?? b[0][1], meta: r }); this.map.set(key, i) } return i }
}

export class House {
  constructor () { this.zones = new Map(); this.rooms = new Map(); this.faces = []; this.ops = new Map(); this.lib = new Lib(); this.doors = []; this.warnings = []; this.R = rng(7); this.fires = {} }
  // chimney breasts and cut corners become part of the room outline. spec {at:[px,py], bw, bd} or {at, corner: metres along each side, shift: [px, py]}; b.mid = middle of the new face
  breasts (d) { const L = this.fires[d.id]; if (!L) return d; let P = d.poly.map(p => [...p]); const m = p => [p[0] * .1088, p[1] * .1072], u = p => [p[0] / .1088, p[1] / .1072]; for (const b of L) { const A = P.map(m), c = m(b.at), n = P.length; let ar = 0; for (let i = 0; i < n; i++) { const p = A[i], q = A[(i + 1) % n]; ar += p[0] * q[1] - q[0] * p[1] } const sg = ar > 0 ? 1 : -1
    if (b.corner) { let k = 0, bd = 1e9; A.forEach((p, i) => { const e = Math.hypot(p[0] - c[0], p[1] - c[1]); if (e < bd) { bd = e; k = i } }); const V0 = A[k], go = j => { const q = A[(j + n) % n], l = Math.hypot(q[0] - V0[0], q[1] - V0[1]); return u([V0[0] + (q[0] - V0[0]) / l * b.corner, V0[1] + (q[1] - V0[1]) / l * b.corner]) }, q1 = go(k - 1), q2 = go(k + 1), f = P[k].slice(2); P.splice(k, 1, q1, [...q2, ...f]); b.mid = [(q1[0] + q2[0]) / 2 + (b.shift ? b.shift[0] : 0), (q1[1] + q2[1]) / 2 + (b.shift ? b.shift[1] : 0)]; continue }
    if (!b.bd) { b.mid = b.at; continue } let best = null; for (let i = 0; i < n; i++) { const p = A[i], q = A[(i + 1) % n], l = Math.hypot(q[0] - p[0], q[1] - p[1]), e = [(q[0] - p[0]) / l, (q[1] - p[1]) / l], t = Math.max(0, Math.min(l, (c[0] - p[0]) * e[0] + (c[1] - p[1]) * e[1])), dd = Math.hypot(p[0] + e[0] * t - c[0], p[1] + e[1] * t - c[1]); if (!best || dd < best.dd) best = { dd, i, p, e, t, l } }
    const { i, p, e, l } = best, h = b.bw / 2, t = Math.max(h + .02, Math.min(l - h - .02, best.t)), N = [-e[1] * sg, e[0] * sg], pt = (s, k) => u([p[0] + e[0] * s + N[0] * k, p[1] + e[1] * s + N[1] * k]); if (l < b.bw + .05) this.warn(`breast wider than the wall in ${d.id}`); const tp = q => b.top ? [...q, '', [d.y || 0, b.top]] : q /* top: the breast ends below the ceiling */; P.splice(i + 1, 0, tp(pt(t - h, 0)), tp(pt(t - h, b.bd)), tp(pt(t + h, b.bd)), [...pt(t + h, 0), ...P[i].slice(2)]); b.mid = pt(t, b.bd) } return { ...d, poly: P } }
  warn (s) { this.warnings.push(s) }
  zone (id, o = {}) { let z = this.zones.get(id); if (!z) { z = new Zone(id, o); this.zones.set(id, z) } return z }
  // def: id,name,level,poly (px),y,h,...
  room (d) { if (this.rooms.has(d.id)) throw new Error('room twice ' + d.id); d = this.breasts(d)
    const z = this.zone(d.zone || d.id, d), P = d.poly.map(p => p[3] ? [X(p[0]), Z(p[1]), p[2] || '', p[3]] : [X(p[0]), Z(p[1]), p[2] || '']); let s = 0; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length]; s += a[0] * b[1] - b[0] * a[1] }
    if (s < 0) { if (P.some(p => p[3])) throw new Error('edge heights need a counter-clockwise outline: ' + d.id); const f = P.map(p => p[2]); P.reverse(); for (let i = 0; i < P.length; i++) { const k = (P.length - 1 - i), e = f[(k - 1 + P.length) % P.length]; P[i][2] = (f[k].includes('s') ? 's' : '') + (e.includes('o') ? 'o' : '') } }
    const r = { ...d, z, g: z.g, pts: P, y1: d.y + d.h }; r.face = new Face(r, P, { y0: d.y, y1: r.y1, top: d.top }); this.faces.push(r.face); this.rooms.set(d.id, r)
    let a = 0; for (let i = 0; i < P.length; i++) { const p = P[i], q = P[(i + 1) % P.length]; a += p[0] * q[1] - q[0] * p[1] } r.area = Math.abs(a / 2)
    if (d.walk !== false) z.walk.push({ poly: P.map(p => [p[0], p[1]]), y: d.y, holes: (d.holes || []).map(h => h.map(p => [X(p[0]), Z(p[1])])), id: d.id })
    return r
  }
  // sight and light link through an opening in a floor: rect in px [x0,y0,x1,y1], from ceiling level lo of room a to floor level hi of room b
  hole (a, b, [x0, y0, x1, y1], lo, hi, id) { const q = y => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]].map(p => [X(p[0]), y, Z(p[1])].map(v => +v.toFixed(3))); (this.links = this.links || []).push({ a, b, k: 'hole', id: id || a + '_' + b, q: [q(lo), q(hi)] }) }
  // outside wall faces. path in px, walked so that the outside is on the left normal; o {id,y0,y1,bands}
  shell (id, path, o) {
    const z = this.zone(o.zone || 'ext', { ext: true, name: 'Outside' }); const P = path.map(p => [X(p[0]), Z(p[1]), p[2] || '', p[3]])
    const r = { id, shell: true, z, g: z.g, ...o, pts: P }; r.face = new Face(r, P, { y0: o.y0, y1: o.y1, closed: !!o.closed, top: o.top }); this.faces.push(r.face); this.rooms.set(id, r); return r
  }
  open (id, o) { if (this.ops.has(id)) throw new Error('opening twice ' + id); const op = new Opening(id, o); this.ops.set(id, op); return op }
  resolve () { for (const o of this.ops.values()) o.resolve(this.faces, s => this.warn(s)) }
  // instance of a library mesh. slots: [[mat,tint],...]
  put (zone, h, m, slots, o = {}) {
    const z = typeof zone === 'string' ? this.zones.get(zone) : zone, L = this.lib.list[h]; slots = (slots || []).map(q => Array.isArray(q) && typeof q[0] === 'string' ? (this.named = (this.named || 0) + 1, (this.namedAt ||= {})[z.id + ' ' + L.key.split('|')[0]] = 1, [M[q[0]], q[1] ?? 0xffffff]) : q)
    for (const q of slots) if (!Array.isArray(q) || !Number.isInteger(q[0])) throw new Error('slot without a material: ' + JSON.stringify(q) + ' for ' + (L && L.key) + ' in ' + z.id) // it would silently turn into stone
    if (L.ns === undefined) { L.ns = 0; const g = L.g; for (let i = 0; i < g.nv; i++) if (g.M[i] >= 0xff00) L.ns = Math.max(L.ns, g.M[i] - 0xff00 + 1) }
    if (slots.length < L.ns) (this.bare ||= new Map()).set(L.key + ' in ' + z.id, slots.length + ' of ' + L.ns) // build.mjs lists these: a part without a colour of its own
    z.inst.push({ h, m, slots, ...(o.b ? { b: o.b } : {}) }) /* b 1: a blind the visitor can roll up; its origin is its upper edge. 2, 3: a net curtain that slides to its left, right end */
    for (const l of L.lights) z.lights.push({ ...l, p: M4.p(m, ...l.p), r: (l.r || .05) })
    if (L.foot && o.solid !== false) { const f = L.foot, c = [[f[0], f[1]], [f[2], f[1]], [f[2], f[3]], [f[0], f[3]]].map(([x, y]) => { const p = M4.p(m, x, 0, y); return [p[0], p[2]] }), y0 = M4.p(m, 0, L.low, 0)[1], y1 = M4.p(m, 0, L.tall, 0)[1]; z.block.push({ c, y0, y1 }) }
    return this
  }
  light (zone, l) { (typeof zone === 'string' ? this.zones.get(zone) : zone).lights.push(l) }
  note (zone, p, title, text) { (typeof zone === 'string' ? this.zones.get(zone) : zone).notes.push({ p, title, text }) }
}
export { A, M, MATS, V, M4, at, TAU, X, Z, inPoly }

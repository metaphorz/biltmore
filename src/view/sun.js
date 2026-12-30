// sun.js : where the sun stands at a time of day, and which openings it shines through. Used by the packer (for the usual morning) and by the page (for every other hour)
// The light of the rooms was worked out for one sun: 118 degrees from north, 38 high. Over Asheville (35.6 N) that is 9:03 by the sun on a day in late March
export const DAWN = 543, LAT = 35.6 * Math.PI / 180, SUN0 = (() => { const az = 118 * Math.PI / 180, el = 38 * Math.PI / 180; return [Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az)] })()
const DEC = Math.asin(Math.sin(LAT) * SUN0[1] + Math.cos(LAT) * SUN0[0])
// minutes after midnight -> direction (x north, y up, z east)
export function sunAt (min) { if (min === DAWN) return SUN0; const h = (min - 720) / 4 * Math.PI / 180, c = Math.cos(DEC), s = Math.sin(DEC); return [s * Math.cos(LAT) - c * Math.cos(h) * Math.sin(LAT), s * Math.sin(LAT) + c * Math.cos(h) * Math.cos(LAT), -c * Math.sin(h)] }
const NIGHT = [.011, .017, .034], cl = v => Math.max(0, Math.min(1, v)), sm = (a, b, v) => { v = cl((v - a) / (b - a)); return v * v * (3 - 2 * v) }
// colours of a time: kd daylight (sky and what it throws back), kl lamps, night (stars and moon), sun direction, st its own tint
export function light (min) {
  if (min === DAWN) return { kd: [1, 1, 1], kl: 1, night: 0, eve: 0, sun: SUN0, st: [1, 1, 1] }
  const s = sunAt(min), e = Math.asin(s[1]) * 180 / Math.PI, f = Math.sqrt(cl((e + 9) / 17)), w = Math.exp(-(((e - 1) / 7) ** 2)); const eve = sm(1.5, -3.5, e); /* the lamps before the house come on at sunset */ if (e < -7) return { kd: NIGHT, kl: 1.15, night: 1, eve, sun: SUN0, st: [1, 1, 1] } /* the moon stands where the morning sun does */
  const warm = [1 + .22 * w, 1 - .04 * w, 1 - .2 * w], kd = NIGHT.map((n, i) => Math.exp(Math.log(n) * (1 - f)) * warm[i]), k = sm(-.5, 5, e), h = sm(0, 26, e), a = Math.max(s[1], .02), l = Math.hypot(s[0], a, s[2])
  return { kd, kl: 1.15 - .15 * f, night: 0, eve, sun: s[1] < .02 ? [s[0] / l, a / l, s[2] / l] : s, st: [1, .52 + .48 * h, .22 + .78 * h].map((v, i) => v * k * Math.min(1.6, .75 / Math.max(.2, kd[i]) * (.35 + .65 * h) + h * .25)) }
}
const sb = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dt = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cr = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
// rooms that direct sun can reach: rays from the sun through every window, followed from opening to opening. Returns room -> openings (null: all of it)
export function sunRooms (links, extId, SUN) {
  const entry = new Map(), enter = (z, q) => { if (!entry.has(z)) entry.set(z, new Set()); entry.get(z).add(q) }, by = new Map(), D = SUN.map(v => -v)
  const hit = (Q, o, d) => { const e = sb(Q[1], Q[0]), f = sb(Q[3], Q[0]), n = cr(e, f), k = dt(n, d); if (Math.abs(k) < 1e-9) return 0; const t = dt(n, sb(Q[0], o)) / k; if (t < -.001) return 0; const p = sb([o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t], Q[0]), u = dt(p, e) / dt(e, e), v = dt(p, f) / dt(f, f); return u > -.04 && u < 1.04 && v > -.04 && v < 1.04 ? t + 1e-4 : 0 }
  for (const l of links) { if (l.q[0].length !== 4 || l.q[1].length !== 4) { for (const z of [l.a, l.b]) enter(z, null); continue } for (const [z, i] of [[l.a, 0], [l.b, 1]]) { if (!by.has(z)) by.set(z, []); by.get(z).push({ to: i ? l.a : l.b, near: l.q[i], far: l.q[1 - i] }) } }
  for (const x of extId) for (const w of by.get(x) || []) { if (extId.has(w.to)) continue; const Q = w.far; for (let i = 0; i < 17; i++) for (let j = 0; j < 17; j++) { const u = (i + .5) / 17, v = (j + .5) / 17, o = [0, 1, 2].map(k => Q[0][k] + (Q[1][k] - Q[0][k]) * u + (Q[3][k] - Q[0][k]) * v); if (!hit(w.near, o, SUN)) continue; let z = w.to, p = o, E = w.near; for (let s = 0; s < 5 && z; s++) { enter(z, E); let best = 0, nx = null; for (const m of by.get(z) || []) { if (m.near === Q || extId.has(m.to)) continue; const t = hit(m.near, p, D); if (t > .02 && (!best || t < best) && hit(m.far, p, D)) { best = t; nx = m } } if (!nx) break; E = nx.near; const T = hit(nx.far, p, D); p = [0, 1, 2].map(k => p[k] + D[k] * T); z = extId.has(nx.to) ? null : nx.to } } }
  return entry
}
// the openings a room gets its sun through, as three planes each: position across, position up (0..1 with 6 cm to spare) and distance along the ray, all linear in the point
export function sunQ (S, SUN) {
  if (!S || S.has(null) || S.size > 12) return undefined; const out = []
  for (const Q of S) { const e = sb(Q[1], Q[0]), f = sb(Q[3], Q[0]), n = cr(e, f), k = dt(n, SUN), le = Math.hypot(...e), lf = Math.hypot(...f); if (Math.abs(k) < 1e-6) continue; const T = [...n.map(v => -v / k), dt(n, Q[0]) / k] /* t = distance to the plane */, row = (a, l) => { const m = .06 / l, c = SUN[0] * a[0] + SUN[1] * a[1] + SUN[2] * a[2], w = [0, 1, 2, 3].map(i => (i < 3 ? a[i] : -dt(a, Q[0])) + c * T[i]).map(v => v / (l * l)); w[3] += m; return w.map(v => v / (1 + 2 * m)) }; out.push(...row(e, le), ...row(f, lf), ...T) }
  return out.map(v => +v.toFixed(5))
}

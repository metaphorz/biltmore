// set.js : furnishing helpers for room files. const q = stage(H, r)
import { V, M4, at, rng } from './geo.js'
import { M } from './mats.js'
import { X, Z, PX, PZ, inPoly, lowS } from './arch.js'
import { onWall, pos } from './finish.js'
import { hang, rug, dressAll, potted } from './decor.js'
import { ceilAt } from './attic.js'
import { pathOf } from './path.js'
const DIR = { N: [-1, 0], S: [1, 0], E: [0, -1], W: [0, 1] }, D2 = Math.PI / 180
export function stage (H, r) {
  const z = r.z, f = r.face, lib = m => H.lib.list[m]
  const q = {
    H, r, z,
    // on the floor. deg: 0 faces east, 90 north, 180 west, 270 south
    put (m, px, py, deg = 0, slots, y = 0, o = {}) { const F = pos(r, px, py, deg, y, o.s ?? 1); H.put(o.z || z, m, F, slots, o); return F },
    // against the wall nearest to a plan point; dx = metres along the wall, off = metres out of it
    wall (m, px, py, slots, y = 0, off = 0, o = {}) { const ft = lib(m).foot; if (ft && !o.deg && off + ft[1] < -.05) off = .04 - ft[1]; let F = onWall(r, px, py, y, off); if (o.dx || o.deg) F = M4.mul(F, at(o.dx || 0, 0, 0, (o.deg || 0) * D2)); H.put(o.z || z, m, F, slots, o); return F },
    // on top of (or beside) something already placed: x right, y up, d forward in that thing's own frame
    on (F, m, x = 0, y = 0, d = 0, slots, deg = 0, o = {}) { const G = M4.mul(F, at(x, y, d, deg * D2, o.s ?? 1)); H.put(o.z || z, m, G, slots, { solid: false, ...o }); return G },
    // hanging from the ceiling
    hang (m, px, py, slots, y, deg = 0, o = {}) { if (r.cells) { const c = ceilAt(r, X(px), Z(py)); if (c !== null) y = Math.min(y ?? r.h, c - r.y) } const F = pos(r, px, py, deg, y ?? r.h, o.s ?? 1); H.put(o.z || z, m, F, slots, { solid: false, ...o }); return F },
    pot (px, py, k = 'palm', o = {}) { // walls of the room within reach of the leaves: [direction, distance]
      const c = [X(px), Z(py)], W = []; for (let i = 0; i < r.pts.length && !o.walls; i++) { const p = r.pts[i], e = r.pts[(i + 1) % r.pts.length], l = Math.hypot(e[0] - p[0], e[1] - p[1]); if (l < .3) continue; const u = [(e[0] - p[0]) / l, (e[1] - p[1]) / l], t = (c[0] - p[0]) * u[0] + (c[1] - p[1]) * u[1]; if (t < -.4 || t > l + .4) continue; const f = [p[0] + u[0] * t - c[0], p[1] + u[1] * t - c[1]], d = Math.hypot(...f); if (d < .25 || d > 2.4) continue; const n = [f[0] / d, f[1] / d], same = W.find(w => w[0] * n[0] + w[1] * n[1] > .97); if (same) same[2] = Math.min(same[2], d); else W.push([...n, d]) }
      for (const [x, y, e] of o.by || []) { const f = [X(x) - c[0], Z(y) - c[1]], d = Math.hypot(...f); W.push([f[0] / d, f[1] / d, d - e + .1]) } /* by: a neighbour [px, py, radius] the leaves keep clear of */
      potted(H, o.z || z, pos(r, px, py, o.deg || 0, o.y || 0), k, { walls: W, ...o }) },
    pic: (px, py, yc, name, o) => hang(H, r, px, py, yc, name, o),
    // a row of framed prints between two plan points; where they would run into each other they are spaced by their widths, and made a little smaller if the wall is too short
    row: (px0, py0, px1, py1, yc, h, names, o = {}) => { const n = names.length, L = Math.hypot(X(px1) - X(px0), Z(py1) - Z(py0)), T = names.map((_, i) => (i + .5) / n), e = 2 * ((o.mount ?? (o.fr === 'mat' ? .06 : 0)) + (o.f ?? (o.fr === 'gilt' ? .07 : .03)) + .002), wd = k => names.map(m => { const a = m && (H.art || {})[m]; return m ? h * k * (a ? a.w / a.h : .8) + e : 0 }), sum = W => W.reduce((a, b) => a + b, 0); let k = 1, W = wd(1), P = T
      if (!o.w && W.some((w, i) => i && w && W[i - 1] && (W[i - 1] + w) / 2 + .02 > L / n)) { for (let i = 0; i < 14 && sum(W) + .06 * n > L; i++) { k *= .97; W = wd(k) } const gap = (L - sum(W)) / n; let s = gap / 2; P = W.map(w => { const c = s + w / 2; s += w + gap; return c / L }) }
      names.forEach((m, i) => { if (m) q.pic(px0 + (px1 - px0) * P[i], py0 + (py1 - py0) * P[i], yc, m, { h: h * k, fr: 'black', ...o }) }) },
    rug: (px, py, w, l, name, deg, o) => rug(H, r, px, py, w, l, name, deg, o),
    curtains: (o = {}) => dressAll(H, r, o),
    // free stretches of wall on one side for something w wide, d deep, from height y0 to y1 above the floor -> [{e, s0, s1}]
    free (side, w, d = .5, y0 = 0, y1 = 2, o = {}) { const out = [], want = side ? DIR[side] : null, A = r.y + y0, B = r.y + y1, pad = o.pad ?? .12
      for (const e of f.E) { if (e.open || e.l < w || (want && e.n[0] * want[0] + e.n[1] * want[1] < .92)) continue; const s0 = f.S[e.i], bl = []
        for (const h of f.holes) { const a = h.s0 - s0, b = h.s1 - s0; if (b < 0 || a > e.l) continue; const m = (h.s0 + h.s1) / 2, lo = h.bot ? h.bot(m) : r.y, hi = h.top ? h.top(m) : r.y1; if (hi > A + .02 && lo < B - .02) bl.push([a - pad, b + pad]) }
        for (const b of z.block) { if (b.y1 < A + .02 || b.y0 > B - .02) continue; let a0 = 1e9, a1 = -1e9, n0 = 1e9, n1 = -1e9; for (const c of b.c) { const x = c[0] - e.a[0], y = c[1] - e.a[1], a = x * e.d[0] + y * e.d[1], n = x * e.n[0] + y * e.n[1]; a0 = Math.min(a0, a); a1 = Math.max(a1, a); n0 = Math.min(n0, n); n1 = Math.max(n1, n) } if (n0 < d + .04 && n1 > -.3 && a1 > -.06 && a0 < e.l + .06) bl.push([a0 - .06, a1 + .06]) }
        if (f.seg) for (const c of lowS(f, B, .05)) { const a = c[0] - s0, b = c[1] - s0; if (b > 0 && a < e.l) bl.push([a, b]) }
        if (o.pics) for (const q of z.art) { if (q.p[1] - q.h / 2 > B || q.p[1] + q.h / 2 < A) continue; const x = q.p[0] - e.a[0], y = q.p[2] - e.a[1], a = x * e.d[0] + y * e.d[1], n = x * e.n[0] + y * e.n[1]; if (Math.abs(n) < .2 && a + q.w / 2 > 0 && a - q.w / 2 < e.l) bl.push([a - q.w / 2 - .03, a + q.w / 2 + .03]) } // pictures hung by hand
        bl.sort((a, b) => a[0] - b[0]); let t = .04; for (const b of [...bl, [e.l - .04, 1e9]]) { const c = Math.min(b[0], e.l - .04); if (c - t >= w) out.push({ e, s0: t, s1: c }); t = Math.max(t, b[1]) } }
      return out },
    // free place for a piece against a wall. side N S E W or null; o.near [px,py] or widest stretch; o.t 0..1 within the stretch
    fit (side, m, slots, o = {}) { const L = lib(m), F0 = L.foot || [L.b[0][0], L.b[0][2], L.b[1][0], L.b[1][2]], w = F0[2] - F0[0], d = F0[3] - F0[1], g = o.gap ?? (F0[1] < -.05 ? .04 : .0), S = q.free(side, w + .02, d + g, o.y || 0, (o.y || 0) + (o.h ?? Math.max(.4, L.tall))); if (!S.length) { if (!o.quiet) H.warn(`no space in ${r.id} ${side || ''} for ${L.key.slice(0, 40)}`); return null }
      const off = g - F0[1], tall = o.h ?? L.tall ?? 1, frame = p => { const e = p.e, n = e.n, c = [e.a[0] + e.d[0] * (p.s - (F0[0] + F0[2]) / 2), e.a[1] + e.d[1] * (p.s - (F0[0] + F0[2]) / 2)]; return M4.basis([n[1], 0, -n[0]], [0, 1, 0], [n[0], 0, n[1]], [c[0] + n[0] * off, r.y + (o.y || 0), c[1] + n[1] * off]) }
      // the best place first; when it would stand in the way between the doors, the next one
      let F = null; const way = o.solid === false || (o.y || 0) > 1.6 ? null : pathOf(r), foot = F => [[F0[0], F0[1]], [F0[2], F0[1]], [F0[2], F0[3]], [F0[0], F0[3]]].map(([x, y]) => { const p = M4.p(F, x, 0, y); return [p[0], p[2]] }), free = F => !way || way.ok(foot(F), r.y + (o.y || 0), r.y + (o.y || 0) + Math.max(.4, tall))
      const first = frame(q.pick(S, w, o)); if (free(first)) F = first; else { const C = []; for (const i of S) { const c0 = i.s0 + w / 2, c1 = i.s1 - w / 2, k = Math.min(9, Math.max(1, Math.ceil((c1 - c0) / .35))); for (let j = 0; j <= k; j++) C.push({ e: i.e, s: c0 + (c1 - c0) * j / k }) } const at0 = [first[9], first[11]]; C.sort((a, b) => { const p = frame(a), t = frame(b); return Math.hypot(p[9] - at0[0], p[11] - at0[1]) - Math.hypot(t[9] - at0[0], t[11] - at0[1]) }); for (const c of C) { const G = frame(c); if (free(G)) { F = G; break } } }
      if (!F) { if (!o.quiet) H.warn(`in the way in ${r.id} ${side || ''}: ${L.key.slice(0, 40)}`); return null }
      H.put(z, m, o.deg ? M4.mul(F, M4.ry(o.deg * D2)) : F, slots, o); return F },
    pick (S, w, o) { let b = null; for (const i of S) { const c0 = i.s0 + w / 2, c1 = i.s1 - w / 2; let s = o.t !== undefined ? c0 + (c1 - c0) * o.t : (c0 + c1) / 2, v = -(i.s1 - i.s0); if (o.near) { const x = X(o.near[0]) - i.e.a[0], y = Z(o.near[1]) - i.e.a[1]; s = Math.max(c0, Math.min(c1, x * i.e.d[0] + y * i.e.d[1])); v = Math.hypot(i.e.a[0] + i.e.d[0] * s - X(o.near[0]), i.e.a[1] + i.e.d[1] * s - Z(o.near[1])) } if (!b || v < b.v) b = { v, s, e: i.e } } return b },
    // one picture in a free piece of wall
    art (side, name, o = {}) { const a = (H.art || {})[name], asp = a ? a.w / a.h : .8, h = o.h ?? (o.w ? o.w / asp : .6), w = o.w ?? h * asp, yc = o.yc ?? 1.65, S = q.free(side, w + .24, .12, yc - h / 2 - .08, yc + h / 2 + .08, { pad: .1, pics: 1 }); if (!S.length) { H.warn(`no wall for picture ${name} in ${r.id} ${side || ''}`); return null } const p = q.pick(S, w + .24, o), e = p.e; hang(H, r, PX(e.a[0] + e.d[0] * p.s), PZ(e.a[1] + e.d[1] * p.s), yc, name, { h, w, ...o }); const k = [[-1, 0], [1, 0], [1, .1], [-1, .1]].map(([i, n]) => [e.a[0] + e.d[0] * (p.s + i * w / 2) + e.n[0] * n, e.a[1] + e.d[1] * (p.s + i * w / 2) + e.n[1] * n]); z.block.push({ c: k, y0: r.y + yc - h / 2, y1: r.y + yc + h / 2 }); return p },
    arts (names, o = {}) { for (const n of names) q.art(o.side || null, n, o) },
    // wall lights in pairs beside the middle of a side
    sconces (m, slots, L, y = 1.75) { for (const [px, py] of L) q.wall(m, px, py, slots, y, 0, { solid: false }) },
    zone: z
  }
  return q
}

// r_turret.js : the domed turret beside the entrance tower (lift shaft below, roof lobby at the top). Levels from the straight-on photograph, outline from the laser scan.
import { M4 } from '../kit/geo.js'
import { M } from '../kit/mats.js'
import * as A from '../kit/arch.js'
import { X, Z } from '../kit/arch.js'
import * as SC from '../kit/sculpt.js'
import { S, smin } from '../kit/sculpt.js'
import { ringMould } from './r_ext2.js'
import { hang, sweep, boss, bell } from './r_tower.js'

const S0 = 0xff00, WT = 0xffffff, WARM = [[M.limeXP, WT]], GREY = [[M.limeXP, 0xb4b2ae]], DOME = [[M.limeXP, 0xaeadab]]
export const TU = { x0: 442.6, x1: 472.9, y0: 411, y1: 443.6, ch: 2.8, top: 22.0 }
const WIN = [[4.12, 5.5], [7.72, 9.1], [12.7, 14.02], [16.7, 17.98]], WX = 458.3, HW = .27
const outline = [[TU.x0, TU.y0 + TU.ch], [TU.x0, TU.y1 - TU.ch], [TU.x0 + TU.ch, TU.y1], [TU.x1 - TU.ch, TU.y1], [TU.x1, TU.y1 - TU.ch], [TU.x1, TU.y0 + TU.ch], [TU.x1 - TU.ch, TU.y0], [TU.x0 + TU.ch, TU.y0]].map(p => [X(p[0]), Z(p[1])])
export default () => {}
const archP = (y0, y1, d = 0, n = 10) => { const r = HW + d, sp = y1 - HW; return [[-r, y0], ...Array.from({ length: n + 1 }, (_, i) => { const a = Math.PI * (1 - i / n); return [r * Math.cos(a), sp + r * Math.sin(a)] }), [r, y0]] }

export function cuts (H) {
  const f = H.rooms.get('x_lift').face, e = f.E.find(q => q.n[1] > .95 && q.a[0] < X(WX) && q.b[0] > X(WX)), c = f.S[e.i] + (X(WX) - e.a[0]) * e.d[0]
  for (const [y0, y1] of WIN) { const sp = y1 - HW, P = archP(y0, y1); f.addHole({ s0: c - HW, s1: c + HW, br: P.map(p => c + p[0]), bot: () => y0, top: s => sp + Math.sqrt(Math.max(0, HW * HW - (s - c) ** 2)) }) }
}

// the dome: a square with round corners that turns into a round neck, covered with hanging leaves in six courses
const PRO = [[22.44, 1.62, 1], [22.61, 1.65, 1], [22.99, 1.6, .95], [23.42, 1.45, .85], [23.8, 1.1, .7], [24.16, .68, .45], [24.55, .43, .2], [24.9, .315, .05], [25.22, .235, 0]]
const BANDS = [[22.61, 22.99, 56], [22.99, 23.46, 52], [23.46, 23.84, 44], [23.84, 24.2, 32], [24.2, 24.57, 20], [24.57, 25.18, 12]]
const pr = y => { let i = 0; while (i < PRO.length - 2 && PRO[i + 1][0] < y) i++; const p = k => PRO[Math.max(0, Math.min(PRO.length - 1, k))], a = p(i - 1), b = p(i), c = p(i + 1), d = p(i + 2), t = Math.max(0, Math.min(1, (y - b[0]) / (c[0] - b[0]))), m = (u, v, w) => (w[1] - u[1]) / (w[0] - u[0] || 1), h = c[0] - b[0], m0 = m(a, b, c) * h, m1 = m(b, c, d) * h, t2 = t * t, t3 = t2 * t; return [(2 * t3 - 3 * t2 + 1) * b[1] + (t3 - 2 * t2 + t) * m0 + (-2 * t3 + 3 * t2) * c[1] + (t3 - t2) * m1, b[2] + (c[2] - b[2]) * t] }
const ringAt = (u, y, out) => { const [r, q] = pr(y), k = u * 8, o = Math.floor(k), t = o % 2 ? 1 - (k - o) : k - o, w = (1 - q) * t * Math.PI / 4 + q * Math.atan(t), a = (o % 2 ? (o + 1) * Math.PI / 4 - w : o * Math.PI / 4 + w), n = 2 + 6 * q, c = Math.cos(a), s = Math.sin(a), R = r / Math.pow(Math.abs(c) ** n + Math.abs(s) ** n, 1 / n) + out; return [R * c, y, -R * s * (1 + .055 * q)] }
// one course: pointed leaves that stand away from the dome at their hanging tips, a second row of tips between them
const scale = (s, t) => { const one = (s, t0, k) => { const x = Math.abs(s - Math.round(s)), a = Math.max(0, Math.min(1, (t - t0) / .7)), w = .47 * Math.pow(Math.sin(a * Math.PI / 2), .72); if (x >= w) return 0; const q = x / w; return k * ((.026 + .016 * (1 - t)) * Math.pow(1 - q ** 5, .5) + .011 * Math.exp(-((x / .045) ** 2)) - .006 * Math.max(0, Math.sin((x * 9 + t * 5) * Math.PI)) * (1 - q)) }; return Math.max(one(s, .02, 1), one(s + .5, .36, .6)) }
const dome = H => { const mk = (g, k) => { g.mat = S0; const low = k < 1, nv = low ? 4 : 13; g.grid(low ? 32 : 64, 2, (u, v) => ringAt(u, 22.44 + .17 * Math.min(1, v * 2), .012 - .1 * Math.max(0, v * 2 - 1)), { wrapU: true }); for (const [a, b, N] of BANDS) { const out = (u, t) => low ? 0 : scale(u * N, t) - .026; g.grid(low ? Math.max(16, N) : N * 8, nv, (u, v) => { u = (u % 1 + 1) % 1; const w = Math.max(0, Math.min(nv, v * nv)); if (w < 1) return ringAt(u, a, -.06 + (out(u, 0) + .06) * w); if (w > nv - 1) return ringAt(u, b, out(u, 1) + (-.06 - out(u, 1)) * (w - nv + 1)); const t = (w - 1) / (nv - 2); return ringAt(u, a + (b - a) * t, out(u, t)) }, { wrapU: true }) } return { foot: null } }; const lo = H.lib.get('turdome|lo', g => mk(g, .3)); return H.lib.get('turdome', g => ({ ...mk(g, 1), lod: [lo, 45] })) }
// finial: leafy shaft, four arms that open into two curled lobes, a tall bud
const finial = H => SC.sculpt(H, 'turfin', p => { const y = p[1], a = Math.atan2(p[2], p[0]), ax = Math.max(Math.abs(p[0]), Math.abs(p[2])), q = Math.abs(p[0]) > Math.abs(p[2]) ? [ax, y, Math.abs(p[2])] : [ax, y, Math.abs(p[0])]; let d = S.box(p, [0, .5, 0], [.13, .55, .13], .04); const v = Math.abs(y - .61), m = [q[0], v, q[2]]
  d = smin(d, S.cap(m, [.05, .0, 0], [.42, .02, 0], .125, .1), .03); d = smin(d, S.cap(m, [.3, .05, 0], [.55, .115, 0], .06, .068), .02); d = smin(d, S.sph(m, [.585, .075, 0], .05), .015); d = smin(d, S.cap(m, [.24, .03, .06], [.4, .05, .125], .05, .055), .02); d = Math.max(d, -S.cap(m, [.5, 0, -.2], [.75, 0, .2], .028, .05)); d = smin(d, S.cap(p, [0, .85, 0], [0, 1.43, 0], .15, .205), .03)
  return d + (ax > .2 && y < .85 ? .008 * Math.cos(ax * 34) : .017 * Math.cos(y * 26 + (Math.round(a * 8 / Math.PI) % 2 ? Math.PI : 0)) * Math.abs(Math.cos(a * 4))) }, [-.7, -.08, -.7], [.7, 1.7, .7], .031, { foot: null })

export function features (H) {
  if (!H.want('ext')) return
  const ez = H.zones.get('ext'), g = ez.g, LX = M.limeXP, cx = X((TU.x0 + TU.x1) / 2), cz = Z((TU.y0 + TU.y1) / 2), zf = Z(TU.y1), put = (h, m, sl = WARM) => H.put(ez, h, m, sl, { solid: false }), rl = [[-.03, 0], [-.022, .03], [0, .042], [.022, .03], [.03, 0]]
  g.chart = -1; g.tint = WT
  // slit windows: deep reveal, leaded pane, roll and hood with two knobs
  g.push(M4.t(X(WX), 0, zf)); for (const [y0, y1] of WIN) { const P = archP(y0, y1), sp = y1 - HW, z = -.34; g.mat = LX; for (let i = 0; i + 1 < P.length; i++) { const a = P[i], b = P[i + 1]; g.quad([a[0], a[1], z], [b[0], b[1], z], [b[0], b[1], 0], [a[0], a[1], 0]) } g.quad([-HW, y0, 0], [HW, y0, 0], [HW, y0 + .1, z], [-HW, y0 + .1, z]); g.mat = M.glassK; g.poly(P, null, (a, b) => [a, b, z + .03], [0, 0, 1]); g.mat = M.lead; for (const x of [-.09, .09]) g.bx(x - .007, y0 + .06, z + .03, x + .007, y1 - .02, z + .042); for (let y = y0 + .22; y < y1 - .06; y += .17) { const w = y > sp ? Math.sqrt(Math.max(0, HW * HW - (y - sp) ** 2)) : HW; g.bx(-w, y - .006, z + .03, w, y + .006, z + .042) }
    g.mat = LX; sweep(g, [[0, -.02], [0, .02], [.03, .035], [.06, .03], [.07, 0]], P); sweep(g, [[-.02, 0], [-.02, .05], [.02, .1], [.05, .09], [.07, 0]], archP(sp - .16, y1 + .13, .13)); for (const s of [-1, 1]) put(boss(H), M4.mul(M4.t(X(WX) + s * (HW + .16), sp - .2, zf + .02), M4.s(.42))) } g.pop()
  // courses between the storeys, the third one a broad weathered ledge
  const Q = outline, lower = [Q[0], Q[1], Q[2], [X(464.75), zf]], open = (P, y, prof, tint = WT) => { g.mat = LX; g.tint = tint; g.uvr = true; g.sweepF(prof, A.frames2(P, false, (a, b) => [a, y, b], (a, b) => [a, 0, b], [0, 1, 0], 1, 20), { caps: true, crease: 30, inv: false }); g.uvr = false; g.tint = WT }, st = (h, d) => [[0, -h * .6], [d * .5, -h * .45], [d * .7, -h * .2], [d, -h * .05], [d, h * .15], [0, h * .5]]
  const low = [[X(TU.x0), Z(423.6)], Q[1], Q[2], [X(464.75), zf]]; for (const [y, h, d] of [[3.98, .22, .12], [7.55, .18, .11], [16.5, .22, .15]]) open(low, y, st(h, d)); open(low, 12.44, [[0, -.17], [.06, -.14], [.09, -.05], [.17, 0], [.17, .05], [.13, .1], [0, .17]], 0xdcdad6); ringMould(g, Q, 20.08, st(.2, .13), 'limeXP')
  // twisted shafts in the cut corners, a thin roll on each side of them
  const tw = H.lib.get('tw|twist', () => { throw new Error('turret: twisted shaft is made in r_tower.js') }), shaft = (c, runs, cap) => { const k = .72; for (const [a, b] of runs) { const n = Math.max(1, Math.round((b - a) / 1.0)), u = (b - a) / n; for (let i = 0; i < n; i++) put(tw, [k, 0, 0, 0, u, 0, 0, 0, k, c[0], a + i * u, c[1]]) } g.push(M4.t(c[0], 0, c[1])); g.mat = LX; for (const [a] of runs) g.lathe([[.2, a - .02], [.2, a + .02], [.165, a + .07], [.17, a + .1], [.13, a + .15]], 12, { crease: 30 }); g.pop(); if (cap) { put(bell(H, .13, .2, .3, 7), M4.t(c[0], 21.12, c[1])); g.push(M4.t(c[0], 0, c[1])); g.mat = LX; g.lathe([[.15, 21.4], [.24, 21.43], [.26, 21.5], [.16, 21.55]], 8, { crease: 20 }); g.pop() } }
  const cc = [[TU.x0, TU.y1, 1, -1], [TU.x0, TU.y0, 1, 1], [TU.x1, TU.y1, -1, -1]].map(([x, y, a, b]) => [X(x) + a * .135, Z(y) + b * .135]); shaft(cc[0], [[4.06, 7.46], [7.64, 12.28], [12.6, 16.4], [16.62, 19.98], [20.2, 21.12]], 1); for (const c of cc.slice(1)) shaft(c, [[20.2, 21.12]], 1)
  const x0 = X(TU.x0) + .6, x1 = X(TU.x1) - .6, z0 = Z(TU.y0) + .6, z1 = zf - .6, R = [[4.08, 7.46], [7.64, 12.28], [12.6, 16.4], [16.62, 19.98]]; g.mat = LX; g.push(M4.t(0, 0, zf)); for (const [a, b] of [...R, [20.18, 21.42]]) sweep(g, rl, [[x0, a], [x0, b]]); sweep(g, rl, [[x1, 20.18], [x1, 21.42]]); g.pop(); g.push([0, 0, 1, 0, 1, 0, -1, 0, 0, X(TU.x0), 0, 0]); for (const [a, b] of [...R, [20.18, 21.42]]) sweep(g, rl, [[z1, a], [z1, b]]); sweep(g, rl, [[z0, 20.18], [z0, 21.42]]); g.pop()
  // hanging arches under the cornice: front, south and rear side
  const side = (a, b, n) => { const L = Math.hypot(b[0] - a[0], b[1] - a[1]), d = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], N = Math.round(L / .5), w = L / N / 2; for (let i = 0; i <= N; i++) { const s = L * i / N; hang(H, ez, [d[0], 0, d[1], 0, 1, 0, n[0], 0, n[1], a[0] + d[0] * s, 21.52, a[1] + d[1] * s], w, i === 0 ? 1 : i === N ? -1 : 0, { sl: WARM }) } }
  side([x0, zf], [x1, zf], [0, 1]); side([X(TU.x0), z0], [X(TU.x0), z1], [-1, 0]); side([x1, Z(TU.y0)], [x0, Z(TU.y0)], [0, -1])
  // cornice, dome, neck ring, finial
  ringMould(g, Q, 21.98, [[0, -.02], [.05, 0], [.05, .1], [.08, .14], [.1, .19], [.19, .25], [.22, .29], [.22, .35], [.19, .39], [-.06, .5]], 'limeXP'); put(dome(H), M4.t(cx, 0, cz), DOME)
  g.push(M4.t(cx, 0, cz)); g.mat = LX; g.tint = 0xb4b2ae; g.lathe([[.235, 25.16], [.24, 25.2], [.31, 25.23], [.36, 25.29], [.36, 25.35], [.3, 25.41], [.2, 25.44]], 24, { crease: 35 }); g.tint = WT; g.pop(); put(finial(H), M4.t(cx, 25.42, cz), GREY)
}

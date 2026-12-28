// r_porch.js : the carriage porch between the forecourt and the stable court, after the photographs ext 063 and 201 (south face, camera p063 solved) and 303, 304 (north face); three arches from the plan.
// The arch mouldings die into a plain round jamb: every line of the profile starts where it leaves that jamb. Local frame: x to the viewer's right seen from outside, y absolute, z out of the wall.
import * as K from '../kit/all.js'
import * as A from '../kit/arch.js'
import { skin, thru } from '../kit/skin.js'
import { heightCeil, barrelWeb, webs } from '../kit/vaults.js'
import { crocket, cross, flames, boss } from './r_tower.js'
import { square, cab, OGEE } from './r_wgfront.js'
import { ring } from './dormers.js'
import { ground, WALK } from './r_land.js'

const { M, M4, V, X, Z } = K, PI = Math.PI, S0 = 0xff00, S1 = 0xff01, WT = 0xffffff
export const PO = { sp: 1.73, r: 1.7, reb: .16, cut: .562, dep: .53 }
const SP = PO.sp, IDS = ['poS', 'poN', 'poE'], KR = id => id === 'poE' ? .66 : 1
// windows of this wing with moulded stone frames: q = breadth of the frame, blk = blocks at the feet (ground floor), sl = fall of the sill, hl = half length of the own sill string, dx = its centre
export const SQ = {
  p1_S: { q: .5, sl: .13, hl: 1.16 }, p2_N: { q: .5, sl: .13, hl: 1.16 }, p1_E: { q: .5, sl: .13, hl: 1.28, dx: .56 }, p2_E: { q: .5, sl: .13 }, b2b_S: { q: .5, sl: .13, hl: 1.1 }, bc3_N: { q: .5, sl: .13, hl: 1.12 },
  bvS: { q: .6, blk: 1 }, smW: { q: .6, blk: 1 }, guW: { q: .6, blk: 1 },
  // south wing, standing on the string course (ext 139, 194, 263), and the Music Room tower with sills of their own (ext 012)
  ...Object.fromEntries('cl_S ty_S l15_S'.split(' ').map(k => [k, { q: .74, sl: .03 }])), ...Object.fromEntries('da_S da_SW da_SE da_W dab_W'.split(' ').map(k => [k, { q: .62, sl: .03 }])),
  mv_Wm: { q: .72, sl: .1, hl: 1.44 }, mv_SWm: { q: .72, sl: .1, hl: 1.39 }, mv_NWm: { q: .72, sl: .1, hl: 1.39 }, mv_S: { q: .72, sl: .1, hl: 1.46 }, st_W: { q: .66, sl: .1, hl: 1.42 }, st_SW: { q: .66, sl: .1, hl: 1.34 }, st_NW: { q: .66, sl: .1, hl: 1.34 }, st_S: { q: .66, sl: .1, hl: 1.38 }
}
const roll = (o, d, r, n) => Array.from({ length: n + 1 }, (_, i) => { const a = (-50 + 190 * i / n) * PI / 180; return [o - r * Math.sin(a), d - r * Math.cos(a)] })
// arch profile: [radius beyond the opening, depth behind the wall face]; plain jamb: depth -> distance beyond the opening
const ARC = [[.58, .003], [.562, 0], [.555, .012], [.535, .035], [.505, .052], [.47, .058], [.463, .052], ...roll(.428, .083, .037, 5), [.398, .118], [.39, .118], ...roll(.36, .15, .036, 5), [.33, .186], [.312, .19], [.31, .2], [.3, .225], [.285, .262], [.255, .295], [.22, .312], [.185, .316], [.178, .31], ...roll(.152, .335, .027, 4), [.128, .362], [.122, .362], [.11, .375], [.09, .4], [.06, .425], [.035, .45], [.015, .48], [0, .53]]
const JAM = [[0, .55], [.03, .43], [.08, .345], [.14, .265], [.2, .2], [.27, .135], [.34, .08], [.41, .035], [.47, .01], [.53, 0]]
const J = d => { if (d <= 0) return JAM[0][1]; for (let i = 1; i < JAM.length; i++) if (d <= JAM[i][0]) { const a = JAM[i - 1], b = JAM[i]; return a[1] + (b[1] - a[1]) * (d - a[0]) / (b[0] - a[0]) } return 0 }
const DJ = [0, .012, .03, .055, .08, .11, .14, .17, .2, .235, .27, .305, .34, .375, .41, .44, .47, .5, .53]
const hol = j => (j > 2 && j < 6) || (j > 11 && j < 14) || (j > 19 && j < 25) || j === 31 || j === 32 ? 0x968f84 : 0xe2dbcf

const thick = op => { const a = op.frame(0, 0), b = op.frame(1, 0); return Math.hypot(a[9] - b[9], a[11] - b[11]) }
const outer = op => op.side[0] && op.side[1] ? op.side[0].f.owner.shell ? 0 : op.side[1].f.owner.shell ? 1 : -1 : -1

// ---------- walls give way to the splayed arches and windows
export function cuts (H) {
  for (const id of IDS) {
    const op = H.ops.get(id); if (!op) continue; const k = outer(op); op.wide = null; if (k < 0) continue
    for (const s of [0, 1]) { const f = op.side[s].f, F = op.frame(s, 0), R = op.w / 2 + (s === k ? PO.cut : PO.reb + PO.cut * KR(id)), sm = f.sOf(F[9], F[11]), B = Array.from({ length: 49 }, (_, i) => sm - R * Math.cos(PI * i / 48)); f.addHole({ s0: B[0], s1: B[48], br: B, bot: () => op.y0 - .3, top: q => SP + Math.sqrt(Math.max(0, R * R - (q - sm) ** 2)) }) }
    const ew = id === 'poE', c = ew ? op.c[0] : op.c[1], r = op.w / 2 + PO.cut; op.wide = [c - r, c + r]; op.qtop = SP + r
  }
  for (const id in SQ) { const op = H.ops.get(id), k = op ? outer(op) : -1; if (k < 0) continue; const f = op.side[k].f, F = op.frame(k, 0), o = SQ[id], R = op.w / 2 + .3 * o.q, s = f.sOf(F[9], F[11]); f.addHole({ s0: s - R, s1: s + R, br: [s - R, s + R], bot: () => op.y0 - (o.sl || 0) - .01, top: () => op.y1 + .3 * o.q }) }
}
export default (H, R) => {
  H.opStyle = H.opStyle || {}; for (const id in SQ) H.opStyle[id] = { ...(H.opStyle[id] || {}), revFrom: .25, win: { set: .25, md: .17, wto: 0x7caaf8 } }; for (const id of IDS) H.opStyle[id] = { custom: portal }
  H.opStyle.bvPo = { ...(H.opStyle.bvPo || {}), sill: 'pave' }
  R('porch', { like: 'loggia', lm: 5, floor: 'paveY', ceil: vault, lamp: 'none', more: porch })
}

// ---------- one face of an arch: R = radius of its opening, q = scale of the depth, kr = scale of the breadth
function face (g, F, R, q, kr, y0) {
  const N = 48, n = 12, P = ARC.map(([o, d]) => { const r = R + o * kr, j = R + J(d) * kr; return [r, -d * q, r > j + 1e-4 ? Math.asin(Math.sqrt(r * r - j * j) / r) : 0] })
  g.push(F); g.chart = -1; g.mat = M.limeXP; g.tint = WT
  skin(g, N, P.length - 1, (i, j) => { const [r, z, t] = P[j], a = PI - t - (PI - 2 * t) * i / N; return [r * Math.cos(a), SP + r * Math.sin(a), z] }, { crease: 38, tint: hol })
  const top = d => { let h = 0; ARC.forEach(([, e], i) => { if (Math.abs(e - d) < .036) h = Math.max(h, P[i][0] * Math.sin(P[i][2])) }); return SP + h + .05 }, D = [[.58 * kr, .003], ...DJ.map(d => [J(d) * kr, d * q])], tp = [top(0), ...DJ.map(top)]
  for (const s of [-1, 1]) skin(g, n, D.length - 1, (i, j) => { const t = s < 0 ? i / n : 1 - i / n; return [s * (R + D[j][0]), y0 + (tp[j] - y0) * t, -D[j][1]] }, { crease: 38 })
  g.pop()
}
// rebate in the middle of the wall in which the gates close
function middle (g, F, R, T, qi, y0) {
  const Q = [[R, -.53], [R, -.55], [R + PO.reb, -.55], [R + PO.reb, -(T - PO.dep * qi)]], N = 40
  g.push(F); g.chart = -1; g.mat = M.limeXP; g.tint = 0xd8d0c2; skin(g, N, 3, (i, j) => { const a = PI - PI * i / N; return [Q[j][0] * Math.cos(a), SP + Q[j][0] * Math.sin(a), Q[j][1]] }, { crease: 30 })
  for (const s of [-1, 1]) skin(g, 8, 3, (i, j) => { const t = s < 0 ? i / 8 : 1 - i / 8; return [s * Q[j][0], y0 + (SP - y0) * t, Q[j][1]] }, { crease: 30 }); g.tint = WT; g.pop()
}
// round-topped guard stone at the foot of the jamb
const guard = H => H.lib.get('po|guard', g => { g.mat = S0; g.lathe([[.2, -.25], [.205, .24], [.196, .31], [.168, .375], [.12, .42], [.06, .445], [0, .45]], 14, { crease: 40 }); return { foot: [-.17, -.17, .17, .17], tall: .45 } })

function portal (H, op) {
  const k = outer(op); if (k < 0) return; const F = op.frame(k, 0), G = op.frame(1 - k, 0), ez = op.side[k].f.owner.z, zi = op.side[1 - k].f.owner.z, T = thick(op), R = op.w / 2, E = op.id === 'poE', No = op.id === 'poN', qi = Math.min(.9, (T - PO.dep - .08) / PO.dep), y0 = op.y0, yo = No ? -1.3 : y0
  face(ez.g, F, R, 1, 1, Math.min(yo - .2, y0 - .34)) /* down past the lower edge of the hole in the wall */; face(zi.g, G, R + PO.reb, qi, KR(op.id), y0 - .02); middle(zi.g, F, R, T, qi, yo - .02)
  // floor of the archway; towards the lower stable court it falls like a ramp
  { const g = zi.g, w = R + PO.cut + .02, z0 = No ? .55 : .03, yb = No ? yo + .012 : y0 + .012, L = T + z0, yz = z => yb + (y0 + .001 - yb) * (z0 - z) / L; for (const [q, za, zb] of [[ez.g, z0, -.012], [g, -.012, -T - .02]]) { q.push(F); q.mat = M.paveY; q.tint = WT; q.chart = q.newChart(2 * w, za - zb, 3); q.quad([-w, yz(za), za], [w, yz(za), za], [w, yz(zb), zb], [-w, yz(zb), zb], [[0, 0], [2 * w, 0], [2 * w, za - zb], [0, za - zb]]); q.chart = -1; q.pop() }
    if (No) { const p = (x, y, z) => M4.p(F, x, y, z), W = [[-R, -T], [R, -T], [R, z0], [-R, z0]].map(([x, z]) => { const v = p(x, 0, z); return [v[0], v[2]] }); let a = 0; W.forEach((u, i) => { const v = W[(i + 1) % 4]; a += u[0] * v[1] - v[0] * u[1] }); if (a < 0) W.reverse(); zi.walk.push({ ramp: true, poly: W, plane: [p(-R, y0, -T), p(R, y0, -T), p(-R, yo + .012, z0)], y: yo, holes: [], id: 'step', op: op.id }) } else K.walkSill(H, op, zi) }
  const on = (z, h, m, sl, o) => H.put(z, h, M4.mul(F, m), sl, o)
  for (const s of [-1, 1]) on(ez, guard(H), M4.t(s * (R + .1), yo, -.2), [[M.limeXP, 0xc9c2b4]])
  hood(H, ez, F, R + .7, !E)
  if (!E) gates(H, zi, F, R, No, y0)
}

// ---------- hood mould round the arch: dark from the weather, drawn up to an ogee with seven crockets a side and a leaf cross; field of light stone leaves (east arch: plain, a guess)
const TIP = [[.85, 2.27], [.72, 2.34], [.61, 2.41], [.47, 2.5], [.34, 2.65], [.22, 2.85], [.14, 3.03], [.09, 3.2], [.06, 3.34]]
function hood (H, z, F, a, og) {
  const g = z.g, a0 = og ? Math.acos(1.1 / a) : PI / 2, n0 = 18, wk = .138 / .104, up = p => [p[0], SP + p[1]], arc = Array.from({ length: n0 + 1 }, (_, i) => [a * Math.cos(a0 * i / n0), a * Math.sin(a0 * i / n0)])
  const R = [[a, -.07], ...(og ? [...arc.slice(0, n0), ...thru([arc[n0], ...TIP], 3)] : arc)].map(up), Lf = R.map(p => [-p[0], p[1]]), n = R.length - 1, wea = [[M.limeXP, 0x948e84]], lit = [[M.limeXP, 0xf2ece0]]
  g.push(F); g.chart = -1; g.mat = M.limeXP
  for (const s of [-1, 1]) { const P = s < 0 ? Lf : R.slice().reverse(), N = P.map((p, i) => { const q = P[Math.min(n, i + 1)], r = P[Math.max(0, i - 1)], l = Math.hypot(q[0] - r[0], q[1] - r[1]); return [(q[1] - r[1]) / l, -(q[0] - r[0]) / l] }); skin(g, n, OGEE.length - 1, (i, j) => { const w = OGEE[j][0] * wk * (og ? Math.min(1, Math.max(.3, Math.abs(P[i][0]) / .2)) : 1); return [P[i][0] + N[i][0] * w, P[i][1] + N[i][1] * w, OGEE[j][1]] }, { crease: 34, tint: j => j < 4 ? 0x86817a : 0xd8d1c4 }) }
  g.tint = 0xb4aea3; for (const s of [-1, 1]) ring(g, s > 0 ? [[a - .1, 0], [a + .4, 0]] : [[-a - .4, 0], [-a + .1, 0]], SP - .07, [[0, -.19], [.03, -.185], [.055, -.16], [.062, -.12], [.08, -.1], [.112, -.088], [.122, -.06], [.115, -.035], [.03, 0], [0, .006]])
  if (!og) { g.tint = WT; g.pop(); return }
  // light roll that closes the arch below the leaf field, and the field itself
  { const m = 20, e = .5, r = a - .138; g.tint = 0xe8e0d2; skin(g, m, 4, (i, j) => { const [o, d] = [[.075, .002], [.07, .032], [.045, .055], [.015, .042], [0, .002]][j], t = PI / 2 + e - 2 * e * i / m; return [(r + o) * Math.cos(t), SP + (r + o) * Math.sin(t), d] }, { crease: 40 })
    const U = R.filter(p => p[0] < .9 && p[0] > .05), lo = x => SP + Math.sqrt((a - .08) ** 2 - x * x), Q = [...Array.from({ length: 11 }, (_, i) => { const x = -.95 + 1.9 * i / 10; return [x, lo(x)] }), ...U, ...U.slice().reverse().map(p => [-p[0], p[1]])]; g.tint = 0xb9b1a3; g.poly(Q, null, (x, y) => [x, y, .018], [0, 0, 1], { u0: 0, v0: 0 }) }
  g.tint = 0x9a948a; g.push(M4.t(0, 0, .055)); g.lathe([[.1, 4.86], [.088, 5.02], [.075, 5.2], [.068, 5.4]], 8, { crease: 30 }); g.lathe([[.05, 5.5], [.045, 5.7], [.062, 5.73], [.045, 5.76], [.045, 5.8], [.064, 5.83], [.05, 5.87], [0, 5.885]], 8, { crease: 30 }); g.pop(); g.tint = WT; g.pop()
  const put = (h, m, sl = wea) => H.put(z, h, M4.mul(F, m), sl, { solid: false }), cro = (x, y, dx, dy, s) => { const l = Math.hypot(dx, dy), u = [dx / l, dy / l]; put(cab(H), M4.basis([u[1] * s, -u[0] * s, 0], [u[0] * s, u[1] * s, 0], [0, 0, s], [x, y, .05])) }
  for (const d of [13, 26.3, 39.3, 53, 67.5]) for (const q of [-1, 1]) { const c = Math.cos(d * PI / 180), s = Math.sin(d * PI / 180); cro(q * (a - .01) * c, SP + (a - .01) * s, q * c, s, 1.02) }
  for (const [x, y, dx, dy] of [[.33, 2.63, .75, .66], [.075, 3.15, .95, .3]]) for (const q of [-1, 1]) cro(q * x, SP + y, q * dx, dy, .98)
  put(cross(H), M4.mul(M4.t(0, 5.42, .07), M4.s(1, 1, .9))); put(flames(H), M4.mul(M4.t(0, 5.5, .06), M4.s(.46, .4, .46)))
  put(boss(H), M4.mul(M4.t(0, 4.285, .012), M4.s(.62, .62, .8)), lit); put(flames(H), M4.mul(M4.t(0, 4.38, .02), M4.s(.46, .5, .4)), lit)
  for (const q of [-1, 1]) { const lf = (s, dx, dy, x, y) => put(crocket(H), M4.basis([q * s * dy, -s * dx, 0], [q * s * dx, s * dy, 0], [0, 0, q * s], [q * x, y, .02]), lit); lf(.5, .42, .9, .15, 4.17); lf(.36, .75, .66, .33, 4.13); lf(.26, .85, .5, .5, 4.08) }
}

// ---------- gates: two leaves for each arch, each of two halves that fold. The half next to the jamb has the quarter arch filled with iron scrolls, oak panels with crossed braces below (ext 201)
const RG = PO.r + PO.reb - .012, W2 = .925, topAt = u => SP + Math.sqrt(Math.max(0, RG * RG - (PO.r + PO.reb - u) ** 2)) - .012
const leafG = (H, half) => {
  const mk = (hi, o) => H.lib.get(`po|leaf|${half}|${hi}`, g => {
    const u0 = half * W2, w = W2 - .01, yb = -1.05, tp = v => Math.max(SP - .01, topAt(u0 + v)), n = hi ? 14 : 6, a = half ? .14 : .2, b = half ? .8 : .72, P = [[0, yb], [w, yb], ...Array.from({ length: n + 1 }, (_, i) => { const v = w * (1 - (i / n) ** .7 * 1); return [Math.max(0, v), tp(Math.max(0, v))] })], th = .035
    const rect = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], pan = (y0, y1, c = .05) => [[a, y0], [b, y0], [b, y1 - c], [b - c * .35, y1 - c * .9], [b - c * .9, y1 - c * .35], [b - c, y1], [a + c, y1], [a + c * .9, y1 - c * .35], [a + c * .35, y1 - c * .9], [a, y1 - c]]
    const club = (x0, x1, y0) => { const c = (x0 + x1) / 2, r = (x1 - x0) / 2, arc = (cx, cy, q, s, e) => Array.from({ length: 6 }, (_, i) => { const t = (s + (e - s) * i / 5) * PI / 180; return [cx + q * Math.cos(t), cy + q * Math.sin(t)] }); return [[c - r * .72, y0], [c + r * .72, y0], ...arc(c + r * .5, y0 + .11, r * .5, -50, 100), ...arc(c, y0 + .155, r * .5, 0, 180), ...arc(c - r * .5, y0 + .11, r * .5, 80, 230)] }
    const light = [[a - .04, 2.1], [b + .02, 2.1], ...Array.from({ length: 9 }, (_, i) => { const v = b + .02 - (b - a + .06) * i / 8; return [v, Math.max(2.16, tp(v) - .1)] })]
    const X2 = rect(a, -.8, b, -.42), X1 = rect(a, -.25, b, .07), PN = pan(.29, 1.34), m = (a + b) / 2, HO = [X2, X1, PN, light, ...(hi ? [club(m - .225, m - .025, 1.46), club(m + .025, m + .225, 1.46)] : [])]
    g.mat = S0; g.extrude(P, HO, -th, th, { bevel: hi ? .009 : 0, back: true }); for (const [x0, y0, x1, y1] of [[a, -.8, b, .07], [a, .29, b, 1.34], ...(hi ? [[a, 1.44, b, 1.7]] : [])]) g.bx(x0 - .01, y0 - .01, -.008, x1 + .01, y1 + .01, .008, 0)
    for (const [y0, y1] of [[-.8, -.42], [-.25, .07]]) for (const s of [0, 1]) { const p = [a - .02, s ? y1 + .01 : y0 - .01], q = [b + .02, s ? y0 - .01 : y1 + .01], l = Math.hypot(q[0] - p[0], q[1] - p[1]), v = [-(q[1] - p[1]) / l * .036, (q[0] - p[0]) / l * .036]; g.extrude([[p[0] - v[0], p[1] - v[1]], [q[0] - v[0], q[1] - v[1]], [q[0] + v[0], q[1] + v[1]], [p[0] + v[0], p[1] + v[1]]], null, -.027 + s * .002, .027 - s * .002, { bevel: hi ? .006 : 0, back: true }) }
    // rail with bosses, slender shafts beside the light
    const B = hi ? .008 : 0; g.bx(.0, 1.77, -.05, w, 1.965, .05, B); g.bx(0, 1.965, -.066, w, 1.998, .066, B); g.bx(0, 1.742, -.062, w, 1.772, .062, B)
    if (hi) for (const z of [-1, 1]) { for (const x of [.13, .46, .79]) g.ellipsoid(x, 1.868, z * .05, .036, .036, .034, 8, 6); for (const x of [half ? .07 : w - .085, half ? w - .06 : .075]) { const t = tp(x) - .05; if (t > 2.3) { g.tube([[x, 2.14, z * .04], [x, t, z * .04]], .021, 7, {}); g.bx(x - .035, 1.998, z > 0 ? .02 : -.075, x + .035, 2.12, z > 0 ? .075 : -.02, .006); g.bx(x - .028, 2.12, z > 0 ? .02 : -.068, x + .028, 2.15, z > 0 ? .068 : -.02, .006) } } }
    // iron scrolls: pairs of C-curves with rosettes along an upright
    g.mat = S1; const uc = half ? .47 : .47, k = hi ? 26 : 9, lt = v => Math.max(2.16, tp(v) - .1); g.tube([[uc, 2.09, 0], [uc, lt(uc) + .03, 0]], .009, hi ? 5 : 3, {})
    for (let i = 0; i < 6; i++) for (const s of [-1, 1]) for (const e of [0, 1]) { const y = 2.2 + .25 * i + e * .125, r = .088 - e * .006, x = uc + s * .125; if (Math.min(lt(x - r), lt(x + r)) < y + r * .8 || (!hi && e)) continue; const Q = K.scroll(x, y, r, .02, s > 0 ? PI : 0, 1.35, k, (s > 0 ? -1 : 1) * (e ? -1 : 1)).map(p => [p[0], p[1], e ? .004 : -.004]); g.tube(Q, .0075, hi ? 5 : 3, {}); if (hi) { g.ellipsoid(x, y, 0, .022, .022, .014, 7, 4); if (!e) g.tube([[uc + s * .01, y + .1, 0], [uc + s * .045, y + .125, 0], [uc + s * .05, y + .16, 0], [uc + s * .03, y + .165, 0]], .006, 4, {}) } }
    return { foot: null, ...o } }); const lo = mk(0, {}); return mk(1, { lod: [lo, 26] })
}
function gates (H, z, F, R, north, y0) {
  // how far each leaf stands open, measured in the photographs: seen from outside [left, right]
  const an = north ? [47, 76] : [106, 43], sl = north ? [['oakDk', 0xc8b8a8], ['iron', WT]] : [['pine', 0xffeecb], ['iron', WT]], S = sl.map(([m, t]) => [M[m], t]), ph = R + PO.reb
  for (const s of [-1, 1]) {
    const t = an[s < 0 ? 0 : 1] * PI / 180, u = [-s * Math.cos(t), 0, -Math.sin(t)], w = [u[1] * 0 - u[2], 0, u[0]], Q = M4.mul(F, M4.basis(u, [0, 1, 0], w, [s * ph, 0, -.62])), bk = s < 0 ? -1 : 1 // bk: side of the leaf that faces into the porch when it is shut
    H.put(z, leafG(H, 0), Q, S, { solid: false }); const D = .145 * bk; H.put(z, leafG(H, 1), M4.mul(Q, M4.basis([-1, 0, 0], [0, 1, 0], [0, 0, -1], [W2 - .005, 0, D])), S, { solid: false })
    const c = (a, b) => { const p = M4.p(Q, a, 0, b); return [p[0], p[2]] }, lo = Math.min(-.06, D - .06), hi = Math.max(.06, D + .06); z.block.push({ c: [c(0, lo), c(W2, lo), c(W2, hi), c(0, hi)], y0, y1: y0 + 3, k: 'gate' })
  }
}

// ---------- tile vault: flat ellipse over the whole breadth, springing 3.5, crown 4.22; a cross vault makes room for the east arch
function vault (r) {
  const z0 = Math.min(...r.pts.map(p => p[1])), z1 = Math.max(...r.pts.map(p => p[1])), zc = (z0 + z1) / 2, a = (z1 - z0) / 2 + .002, S = 3.5, C = 4.22, xe = X(981.75)
  heightCeil(r, r.pts.map(p => [p[0], p[1]]), (x, z) => { let y = S + (C - S) * Math.sqrt(Math.max(0, 1 - ((z - zc) / a) ** 2)); const s = (x - xe) / 2.6; if (z > zc && Math.abs(s) < 1) y = Math.max(y, S + .7 * Math.sqrt(1 - s * s)); return y }, ['guast', 0xf6e6c8], { step: .3, dens: 3, webs: webs([barrelWeb('v', [0, zc], [0, 1], [1, 0], a, S, C - S, 1e4), barrelWeb('e', [xe, z1 + .01], [1, 0], [0, -1], 2.6, S, .7, z1 - zc, true)], [], [0, .022, .086, .191, .331, .5, .741].flatMap(k => [z0 + a * k, z1 - a * k])) })
}
// amber globe in iron straps on a bracket; origin on the wall at the arm, z out
const globe = H => H.lib.get('po|globe', g => {
  g.mat = S0; g.bx(-.022, -1.3, .012, .022, .1, .05, .006); for (const y of [-1.3, -.62, -.02]) g.bx(-.05, y, 0, .05, y + .07, .016, .004); g.bx(-.014, -.03, .03, .014, .0, .52, .004); g.lathe([[.0, .1], [.02, .11], [.012, .14], [0, .17]].map(p => [p[0], p[1]]), 6, {}); 
  g.tube(K.scroll(.19, -.2, .15, .03, PI, 1.3, 24, 1).map(p => [0, p[1], .02 + p[0]]), .009, 5, {}); g.tube(K.bez([0, -.6, .05], [0, -.42, .1], [0, -.4, .34], [0, -.03, .42], 10), .011, 5, {}); g.tube(K.scroll(.12, -.45, .07, .015, PI, 1.2, 16, -1).map(p => [0, p[1], .02 + p[0]]), .007, 4, {})
  g.push(M4.t(0, 0, .5)); g.lathe([[.0, -.05], [.03, -.04], [.02, 0], [.05, .02], [.075, .055]], 10, { crease: 30 }); g.lathe([[.07, .3], [.045, .325], [.02, .34], [.026, .36], [0, .385]], 10, { crease: 30 }); const R = .136, cy = .178; for (let k = 0; k < 4; k++) { const a = PI * k / 4; g.tube(Array.from({ length: 21 }, (_, i) => { const t = -PI / 2 + PI * 2 * i / 20; return [R * Math.cos(t) * Math.cos(a), cy + R * Math.sin(t), R * Math.cos(t) * Math.sin(a)] }), .005, 4, {}) } g.tube(Array.from({ length: 25 }, (_, i) => { const a = 2 * PI * i / 24; return [R * Math.cos(a), cy, R * Math.sin(a)] }), .006, 4, {})
  g.mat = S1; g.ellipsoid(0, cy, 0, R - .006, R - .006, R - .006, 16, 12); g.pop(); return { foot: null, lights: [{ p: [0, cy, .5], r: .13, c: [1, .72, .42], i: 3.2 }] } })
function porch (H, r) { for (const px of [959.4, 1003.8]) H.put(r.z, globe(H), K.pos(r, px, 536.65, 0, 3.12, 1), [[M.ironK, WT], [M.glassA, 0xffb050]], { solid: false }) }

// ---------- windows
const SIL = [[-.02, -.13], [.03, -.122], [.05, -.098], [.055, -.08], [.1, -.066], [.118, -.046], [.118, -.02], [.04, .008], [-.02, .012]]
// raised walk from the east arch: line, breadth and fall from the laser scan, .9 m high edges there; stone sides and iron railing are guesses
function walkway (H) {
  const lz = H.zones.get('land'), ez = H.zones.get('ext'), g = lz.g, C = thru(WALK.map(([a, b, y]) => [X(a), Z(b), y]), 3), n = C.length - 1, hw = .62, hg = .8
  const N = C.map((p, i) => { const a = C[Math.max(0, i - 1)], b = C[Math.min(n, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return i ? [(b[1] - a[1]) / l, -(b[0] - a[0]) / l] : [1, 0] }), at = (i, s, w, dy = 0) => [C[i][0] + N[i][0] * s * w, C[i][2] + dy, C[i][1] + N[i][1] * s * w] // s = 1: north side
  let len = 0; for (let i = 0; i < n; i++) {
    const l = Math.hypot(C[i + 1][0] - C[i][0], C[i + 1][1] - C[i][1]), q = [at(i, -1, hw), at(i + 1, -1, hw), at(i + 1, 1, hw), at(i, 1, hw)]; g.mat = M.asph; g.tint = 0xe9e6df; g.chart = g.newChart(2 * hw, l, 3); g.quad(...q, [[0, 0], [0, l], [2 * hw, l], [2 * hw, 0]]); g.chart = -1
    const P = q.map(v => [v[0], v[2]]); let a = 0; P.forEach((u, k) => { const v = P[(k + 1) % 4]; a += u[0] * v[1] - v[0] * u[1] }); lz.walk.push({ ramp: true, poly: a < 0 ? P.slice().reverse() : P, plane: [q[0], q[1], q[2]], y: Math.min(q[0][1], q[1][1]), holes: [], id: 'walkway' })
    for (const s of [-1, 1]) { const A = at(i, s, hg), B = at(i + 1, s, hg), lo = Math.min(ground(A[0], A[2]), ground(B[0], B[2]), A[1] - .3) - .4, dn = v => [v[0], lo, v[2]]; g.mat = M.rubble; g.tint = WT; const uv = [[len, lo], [len + l, lo], [len + l, B[1]], [len, A[1]]]; s > 0 ? g.quad(dn(B), dn(A), A, B, [uv[1], uv[0], uv[3], uv[2]]) : g.quad(dn(A), dn(B), B, A, uv) } len += l
  }
  // landing and three steps down to the grass
  { const e = C[n], t = [-N[n][1], N[n][0]], gy = ground(e[0] + t[0] * 1.2, e[1] + t[1] * 1.2), h = e[2] - gy, F = [N[n][0], 0, N[n][1], 0, 1, 0, t[0], 0, t[1], e[0], 0, e[1]], p = (x, y, z) => M4.p(F, x, y, z); g.push(F); g.mat = M.limeXP; g.tint = 0xcfc9be; for (let i = 0; i < 3; i++) g.bx(-hg, gy - .5, i ? .34 * i - .02 : -.02, hg, e[2] - h * i / 3 - (i ? 0 : .004), .34 * (i + 1), .012, 'b'); g.tint = WT; g.pop()
    const Q = [p(-hg, e[2], .3), p(hg, e[2], .3), p(hg, gy, 1.2), p(-hg, gy, 1.2)], W = Q.map(v => [v[0], v[2]]); let a = 0; W.forEach((u, k) => { const v = W[(k + 1) % 4]; a += u[0] * v[1] - v[0] * u[1] }); lz.walk.push({ ramp: true, poly: a < 0 ? W.reverse() : W, plane: [Q[0], Q[1], Q[2]], y: gy, holes: [], id: 'step' }); const L = [p(-hg, 0, -.02), p(hg, 0, -.02), p(hg, 0, .32), p(-hg, 0, .32)].map(v => [v[0], v[2]]); let b = 0; L.forEach((u, k) => { const v = L[(k + 1) % 4]; b += u[0] * v[1] - v[0] * u[1] }); lz.walk.push({ poly: b < 0 ? L.reverse() : L, y: e[2], holes: [], id: 'walkway' }) }
  for (const s of [-1, 1]) { const I = Array.from({ length: n + 1 }, (_, i) => i); g.mat = M.limeXP; g.tint = 0xcfc9be; g.sweepF([[.14, -.14], [.14, .05], [.12, .07], [-.08, .07], [-.1, .05], [-.1, -.14]], (s > 0 ? I.slice().reverse() : I).map(i => ({ p: at(i, s, .72), o: [N[i][0] * s, 0, N[i][1] * s], u: [0, 1, 0], on: [N[i][0] * s, 0, N[i][1] * s] })), { caps: true, crease: 30, inv: false }); g.tint = WT
    const xj = s > 0 ? X(998.5) + .02 : X(965) - .02, zw = Z(605.8) + .1; K.rail(H, ez, [[xj, C[0][2], zw], [C[0][0] + s * .72, C[0][2], zw], ...I.slice(1).map(i => at(i, s, .72, .06))], { kind: 'bars', h: .92, mat: 'ironK', hand: 'ironK' })
    // sill of the arch beside the walk
    g.mat = M.limeXP; const a = C[0][0] + s * .6, x0 = Math.min(a, xj + s * .56), x1 = Math.max(a, xj + s * .56) /* as far as the plinth */; g.bx(x0, -3, Z(605.8) - .05, x1, C[0][2] + .02, zw + .1, .012, 'b') }
}
export function features (H) {
  if (!H.want('ext')) return; const z = H.zones.get('ext'), g = z.g
  walkway(H)
  for (const id in SQ) { const op = H.ops.get(id), k = op ? outer(op) : -1; if (k < 0) continue; const o = SQ[id]; square(g, op, o); if (!o.hl) continue; g.push(op.frame(k, 0)); g.chart = -1; g.mat = M.limeXP; g.tint = 0xb9b3a8; const c = o.dx || 0; g.uvr = true; g.sweepF(SIL, [c - o.hl, c + o.hl].map(x => ({ p: [x, op.y0 - .155, 0], o: [0, 0, 1], u: [0, 1, 0], on: [0, 0, 1] })), { caps: true, crease: 32, inv: false, wx: 0x77716a }); g.uvr = false; g.tint = WT; g.pop() }
}

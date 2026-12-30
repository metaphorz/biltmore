// r_wgfront.js : front of the Winter Garden with the corner towards the Billiard Room alcove, after the large front photograph 061 and the close-ups ext 306 and 307 (cameras solved)
// Window lines are half ellipses springing at 3.79: at a distance o outside the timber the half width is w/2 + o and the rise 1.04 + 1.13 o. Local frame of a window: x to the viewer's right seen from outside, y absolute, z out of the wall.
import * as K from '../kit/all.js'
import * as A from '../kit/arch.js'
import * as SC from '../kit/sculpt.js'
import { skin, thru } from '../kit/skin.js'
import { beastOf } from '../kit/beasts.js'
import { vines, crocket, cross, flames, boss, leafLib, lf, turn, F3 } from './r_tower.js'
import { run } from './r_loggia.js'
import { ring } from './dormers.js'

const { M, M4, V, X, Z } = K, PI = Math.PI, S0 = 0xff00, S1 = 0xff01, S2 = 0xff02, WT = 0xffffff, WX = 0x7a756c, DARK = 0xa19b91
export const WG = { sp: 3.79, rise: 1.04, set: .25, md: .17, cor: 3.7, band: 1.045, ids: ['wW0', 'wW1', 'wW2', 'wW3', 'nkS', 'nkE', 'biE'] }
const TY = -.1 // terrace
const PTS = [[570, 415.2], [594.9, 390.5], [704.2, 390.5], [704.2, 461.8], [736.9, 461.8]].map(p => [X(p[0]), Z(p[1])])
const SEG = [0, 1, 2, 3].map(i => { const a = PTS[i], b = PTS[i + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]), d = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], n = [-d[1], d[0]]; return { a, L, d, n, F: [d[0], 0, d[1], 0, 1, 0, n[0], 0, n[1], a[0], 0, a[1]] } })
const bis = (m, n) => { const l = Math.hypot(m[0] + n[0], m[1] + n[1]); return [(m[0] + n[0]) / l, (m[1] + n[1]) / l] }, turnTo = n => Math.atan2(n[0], n[1])
// rain pipes: plan point, direction, distance of the back from that point
const PIPES = [[PTS[1], bis(SEG[0].n, SEG[1].n), .0], [[X(635.3), PTS[1][1]], [0, 1], 0], [[X(675.5), PTS[1][1]], [0, 1], 0], [PTS[2], bis(SEG[1].n, SEG[2].n), .075]]
// how far the blocks at the feet reach beyond the timber: [left, right], and whether that end stands free
const ENDS = { wW0: [.64, .81, 1, 0], wW1: [.53, .5, 0, 0], wW2: [.5, .5, 0, 0], wW3: [.5, .46, 0, 0], nkS: [.64, .64, 1, 1], nkE: [.64, .3, 1, 0], biE: [.6, .6, 1, 1], muS: [.6, .6, 1, 1], lS1: [.55, .55, 1, 1], lS2: [.55, .55, 1, 1], muW: [.45, .45, 1, 1], muSW: [.45, .45, 1, 1], muNW: [.45, .45, 1, 1] }

const curve = (h, o, yb, n, C) => [[-(h + o), yb], ...Array.from({ length: n - 1 }, (_, i) => { const a = PI * (1 - i / (n - 2)); return [(h + o) * Math.cos(a), C.sp + (C.ri + 1.13 * o) * Math.sin(a)] }), [h + o, yb]]
// the same arches elsewhere: yt = top of the blocks at the feet, yf = their foot, hl = half length of the sill string, og = ogee hood, ret = hood with level returns
export const BAY = { biE: { big: 1, og: 1 }, muS: { big: 1, og: 1, low: false, yt: .62, yf: .1, hl: 2.5 }, lS1: { big: 1, ret: .42 }, lS2: { big: 1, ret: .42 }, ...Object.fromEntries(['muW', 'muSW', 'muNW'].map(k => [k, { big: 1, ret: .22, low: false, yt: .62, yf: .1, hl: 1.6 }])) }
const arcOf = op => ({ sp: op.spring, ri: op.y1 - op.spring })
const roll = (o, z, r, a0, a1, n) => Array.from({ length: n + 1 }, (_, i) => { const a = (a0 + (a1 - a0) * i / n) * PI / 180; return [o - r * Math.sin(a), z + r * Math.cos(a)] })
// profiles as [distance outside the timber, depth], from the wall inwards
const SPLAY = [[.3, 0], [.296, -.01], [.287, .002], [.27, .004], [.254, -.006], [.246, -.022], [.238, -.024], [.238, -.046], [.221, -.066], ...roll(.209, -.084, .0135, -50, 150, 6), [.2, -.104], [.193, -.106], [.186, -.14], [.17, -.17], [.148, -.19], [.124, -.2], [.1205, -.212], ...roll(.108, -.222, .0115, -60, 100, 4), [.0967, -.244]]
const STRIP = [[.0967, -.244], [.095, -.236], [.056, -.236], [.053, -.245], [.045, -.245], [.042, -.236], [.007, -.236], [0, -.243], [0, -.254]]
// hollows keep the dirt
const HOLL = j => (j > 4 && j < 9) || (j > 14 && j < 19) || j === 21 || j === 22 || j === 28 ? 0xa29b8f : WT
// the hood is weathered grey right across
const HOOD = [[.4, -.004], [.392, .018], [.352, .088], [.338, .1], [.322, .098], [.312, .084], [.311, .066], [.322, .05], [.318, .03], [.304, .012], [.299, -.002]]
const BAND = [[0, 0], [.018, .012], [.021, .03], [.008, .042], [.007, .052], [.03, .063], [.035, .084], [.021, .1], [.004, .108], [-.07, .114]]

const facet = (g, P, n) => { const c = V.cross(V.sub(P[1], P[0]), V.sub(P[2], P[0])), Q = V.dot(c, n) < 0 ? P.slice().reverse() : P; if (Q.length === 4) return g.quadS(...Q, .4); const m = V.norm(V.cross(V.sub(Q[1], Q[0]), V.sub(Q[2], Q[0]))); g.tri(...Q.map(p => g.v(...p, ...m, p[0], p[1]))) }
const put0 = (H, h, m, sl) => H.put(H.zones.get('ext'), h, m, sl, { solid: false })

// ---------- the walls give way to the splayed recesses
export function cuts (H) {
  for (const id of new Set([...WG.ids, ...Object.keys(BAY)])) {
    const op = H.ops.get(id); if (!op) continue; const C = arcOf(op), k = [0, 1].find(i => op.side[i] && op.side[i].f.owner.shell); if (k === undefined) continue
    const f = op.side[k].f, F = op.frame(k, 0), R = op.w / 2 + .3, sm = f.sOf(F[9], F[11]), B = Array.from({ length: 33 }, (_, i) => sm - R * Math.cos(PI * i / 32)), y0 = (BAY[id] && BAY[id].low) ?? op.y0 < .3 ? -.02 : op.y0 - .01
    f.addHole({ s0: B[0], s1: B[32], br: B, bot: () => y0, top: s => C.sp + (C.ri + 1.13 * .3) * Math.sqrt(Math.max(0, 1 - ((s - sm) / R) ** 2)) })
  }
  { const op = H.ops.get('bw_E'), k = op ? [0, 1].find(i => op.side[i] && op.side[i].f.owner.shell) : undefined; if (k !== undefined) { const f = op.side[k].f, F = op.frame(k, 0), R = op.w / 2 + .3, s = f.sOf(F[9], F[11]); f.addHole({ s0: s - R, s1: s + R, br: [s - R, s + R], bot: () => op.y0 - .01, top: () => op.y1 + .3 }) } }
}
export default H => { H.opStyle = H.opStyle || {}; for (const id of [...WG.ids, ...Object.keys(BAY), 'bw_E']) H.opStyle[id] = { ...(H.opStyle[id] || {}), revFrom: WG.set, win: { set: WG.set, md: WG.md, wto: 0x7caaf8 } } }

// ---------- one window
function bay (g, op) {
  const k = op.side[0].f.owner.shell ? 0 : 1, h = op.w / 2, y0 = op.y0, B = BAY[op.id] || {}, C = arcOf(op), low = B.low ?? y0 < .3, big = !!B.big, BZ = big ? .02 : .05, N = 46, yt = B.yt ?? 1.07, D = yt - 1.07, yS = low ? .8 : y0 + .02, yf = B.yf ?? (low ? TY - .03 : .6), [eL, eR, fL, fR] = ENDS[op.id]
  g.push(op.frame(k, 0)); g.chart = -1; g.mat = M.limeXP; g.tint = WT
  const sk = (Q, yb, tint) => { const R = Q.map(q => curve(h, q[0], yb, N, C)); skin(g, N, Q.length - 1, (i, j) => [R[j][i][0], R[j][i][1], Q[j][1]], { crease: 38, tint }) }
  sk(SPLAY, 1.1 + D, HOLL); sk(STRIP, y0); sk(HOOD, C.sp - .1, j => big ? 0xece5d8 : j < 7 ? 0x8a857d : 0xcfc8bb); if (low) { g.tint = 0xe2ddd2; g.quadS([-(h + .3), .0165, .1], [h + .3, .0165, .1], [h + .3, .0165, -.275], [-(h + .3), .0165, -.275], .5); if (y0 > .03) g.quadS([-(h + .3), .0165, -.262], [h + .3, .0165, -.262], [h + .3, y0, -.262], [-(h + .3), y0, -.262], .5) /* front of the sill above the step */ } g.tint = WT
  for (const s of [-1, 1]) {
    const e = s < 0 ? eL : eR, free = s < 0 ? fL : fR, a = s * (h + .096), b = s * (h + .3), c = s * (h + e), A3 = y => [a, y, -.236], B3 = y => [b, y, BZ]
    facet(g, [A3(yS), B3(yS), B3(yt), A3(yt)], [-s, 0, 1]); if (low) { facet(g, [A3(yS), B3(yS), [a, .7, BZ]], [0, .3, 1]); facet(g, [[a, yf, -.236], [a, yf, BZ], [a, .7, BZ], [a, yS, -.236]], [-s, 0, 0]) }
    if (e > .3) g.poly(low ? [[a, yf], [c, yf], [c, yt], [b, yt], [b, yS], [a, .7]] : [[b, yf], [c, yf], [c, yt], [b, yt]], null, (x, y) => [x, y, BZ], [0, 0, 1])
    if (free) facet(g, [[c, yf, 0], [c, yf, BZ], [c, yt, BZ], [c, yt, 0]], [s, 0, 0])
    const P = [[h + .09, -.244], [h + .3, BZ], ...(e > .3 ? [[h + e, BZ]] : []), ...(free ? [[h + e, 0]] : [])], L = s > 0 ? P : P.map(p => [-p[0], p[1]]).reverse(), d = [L[1][0] - L[0][0], L[1][1] - L[0][1]]; run(g, big ? BAND.map(p => [p[0] * .45, p[1] * .7]) : BAND, L, WG.band + D, [-d[1], d[0]], 0xcfc8ba); g.mat = M.limeXP; g.tint = WT
    g.tube([[s * (h + .2), yS - .02, -.094], [s * (h + .2), 1.06 + D, -.094]], .0135, 7, {})
  }
  if (!low) { g.tint = 0xb0aa9e; g.quadS([-(h + .3), y0 - .012, .012], [h + .3, y0 - .012, .012], [h + .3, y0 + .03, -.262], [-(h + .3), y0 + .03, -.262], .5); g.tint = WT }
  // mullions with a slender nose down to a small base, transoms with a weathered top
  const n = op.cols; for (let i = 1; i < n; i++) { const x = -h + 2 * h * i / n, t = op.topT(x); g.bx(x - .034, 1.1 + D, -.262, x + .034, t + .01, -.221, .016, 'tbw'); g.bx(x - .1, 1.05 + D, -.27, x + .1, 1.09 + D, -.208, .014, 'w'); g.bx(x - .092, 1.088 + D, -.27, x + .092, 1.13 + D, -.222, .016, 'w'); g.bx(x - .097, y0, -.27, x + .097, 1.055 + D, -.231, .012, 'tbw') }
  for (const r of op.rows) { const y = y0 + r; g.uvr = true; g.sweepF([[0, -.075], [.02, -.07], [.026, -.045], [.04, -.03], [.052, -.012], [.05, .006], [.03, .022], [0, .1]], [-(h + .092), h + .092].map(x => ({ p: [x, y, -.25], o: [0, 0, 1], u: [0, 1, 0], on: [0, 0, 1] })), { caps: true, crease: 32, inv: false, wx: 0x8f897d }); g.uvr = false }
  if (B.hl) sillString(g, -B.hl, B.hl, y0 - .1)
  if (B.ret) { g.mat = M.limeXP; g.tint = 0xb4aea3; const a = h + .41; for (const s of [-1, 1]) ring(g, s > 0 ? [[a - .1, 0], [a + B.ret, 0]] : [[-a - B.ret, 0], [-a + .1, 0]], C.sp - .1, RETURN) }
  g.pop(); g.tint = WT
}
// level ends of a hood; weathered sill string between two points
const RETURN = [[0, -.19], [.03, -.185], [.055, -.16], [.062, -.12], [.08, -.1], [.112, -.088], [.122, -.06], [.115, -.035], [.03, 0], [0, .006]], SIL = [[-.02, -.13], [.03, -.122], [.05, -.098], [.055, -.08], [.1, -.066], [.118, -.046], [.118, -.02], [.04, .008], [-.02, .012]]
export function sillString (g, x0, x1, y) { g.chart = -1; g.mat = M.limeXP; g.tint = 0xb9b3a8; g.uvr = true; g.sweepF(SIL, [x0, x1].map(x => ({ p: [x, y, 0], o: [0, 0, 1], u: [0, 1, 0], on: [0, 0, 1] })), { caps: true, crease: 32, inv: false, wx: 0x77716a }); g.uvr = false; g.tint = WT }

// ---------- square-headed window with the same mouldings, standing on the string course (ext 305)
// q: breadth of the frame (1 = .3 m), sl: fall of the sill, blk: ground-floor windows of the north wing, whose frame ends on splayed blocks
export function square (g, op, { q = 1, sl = 0, blk = 0 } = {}) {
  const k = op.side[0].f.owner.shell ? 0 : 1, h = op.w / 2, y0 = op.y0, y1 = op.y1, W = .3 * q, yb = blk ? 1.1 : y0 - sl
  g.push(op.frame(k, 0)); g.chart = -1; g.mat = M.limeXP; const sk = (Q, yb, tint) => { for (const [a, b] of [[0, 1], [1, 2], [2, 3]]) { const at = (o, i) => [[-(h + o), yb], [-(h + o), y1 + o], [h + o, y1 + o], [h + o, yb]][i]; skin(g, a === 1 ? 2 : 4, Q.length - 1, (i, j) => { const u = at(Q[j][0] * q, a), v = at(Q[j][0] * q, b), t = i / (a === 1 ? 2 : 4); return [u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t, Q[j][1]] }, { crease: 38, tint }) } }
  sk(SPLAY, yb, HOLL); sk(STRIP, blk ? y0 : yb); g.tint = 0xb0aa9e; g.quadS([-(h + W), y0 - sl - .012, .012], [h + W, y0 - sl - .012, .012], [h + W, y0 + .03, -.262], [-(h + W), y0 + .03, -.262], .5); g.tint = WT
  if (blk) for (const s of [-1, 1]) {
    const a = s * (h + .096 * q), b = s * (h + W), c = s * (h + .5), BZ = .02, yf = y0 - .15, yS = y0 + .02, yt = 1.07, A3 = y => [a, y, -.236], B3 = y => [b, y, BZ]
    facet(g, [A3(yS), B3(yS), B3(yt), A3(yt)], [-s, 0, 1]); g.poly([[b, yf], [c, yf], [c, yt], [b, yt]], null, (x, y) => [x, y, BZ], [0, 0, 1]); facet(g, [[c, yf, 0], [c, yf, BZ], [c, yt, BZ], [c, yt, 0]], [s, 0, 0])
    const P = [[h + .09 * q, -.244], [h + W, BZ], [h + .5, BZ], [h + .5, 0]], L = s > 0 ? P : P.map(p => [-p[0], p[1]]).reverse(), d = [L[1][0] - L[0][0], L[1][1] - L[0][1]]; run(g, BAND.map(p => [p[0] * .45, p[1] * .7]), L, WG.band, [-d[1], d[0]], 0xcfc8ba); g.mat = M.limeXP; g.tint = WT
  } else for (const s of [-1, 1]) for (const [o, z, r0, t] of [[.274, .004, .036, .3], [.209, -.084, .03, .27], [.108, -.222, .026, .24]]) { const x = s * (h + o * q), r = r0 * (.45 + .55 * q), y = y0 - sl * (1 + Math.min(0, z) / .25) - .01; g.bx(x - r, y, z - r, x + r, y + t, z + r * .8, .012 * q, 'b'); g.bx(x - r - .008, y, z - r, x + r + .008, y + .1, z + r * .8 + .008, .01 * q, 'b') }
  const n = op.cols; for (let i = 1; i < n; i++) { const x = -h + 2 * h * i / n; g.bx(x - .034, y0 + .28, -.262, x + .034, y1, -.221, .016, 'tbw'); g.bx(x - .085, y0, -.27, x + .085, y0 + .28, -.231, .012, 'bw') }
  for (const r of op.rows) { const y = y0 + r; g.uvr = true; g.sweepF([[0, -.075], [.02, -.07], [.026, -.045], [.04, -.03], [.052, -.012], [.05, .006], [.03, .022], [0, .1]], [-(h + .092 * q), h + .092 * q].map(x => ({ p: [x, y, -.25], o: [0, 0, 1], u: [0, 1, 0], on: [0, 0, 1] })), { caps: true, crease: 32, inv: false, wx: 0x8f897d }); g.uvr = false }
  g.pop()
}

// ---------- ogee hood with crockets and a tall leaf cross (close-up ext 305, heights from ext 061). a, b = half width and rise of its outer edge, springing sp; F = frame of the wall face
export const OGEE = [[0, -.004], [.004, .03], [.03, .096], [.048, .12], [.064, .122], [.078, .105], [.082, .082], [.098, .07], [.104, .05], [.104, -.004]]
const EDGE = [[.7, .714], [.644, .772], [.525, .875], [.406, .972], [.286, 1.09], [.181, 1.224], [.0955, 1.357], [.043, 1.47], [.024, 1.62]]
// crocket that leans out over the moulding: y = away from it, z = towards the viewer
const cabbage = (g, q) => { turn(g, F3([0, 0, 1], [0, 1, 0], [-1, 0, 0]), () => { lf(g, [[-.03, -.1], [-.005, .01], [.0, .12], [.03, .215], [.095, .265], [.165, .24], [.19, .175], [.155, .125], [.115, .14]].map(([a, b]) => [a * .8, b * .82]), .075, { q, n: 3, th: .04, cup: .035 }); lf(g, [[.02, -.06], [.05, .03], [.09, .1], [.145, .105], [.16, .06], [.135, .035]], .062, { q, n: 2, th: .03 }) }); const u = q < 1 ? 5 : 8, v = q < 1 ? 4 : 6; g.ellipsoid(0, .14, .07, .1, .105, .062, u, v); for (const [x, y, z, r] of [[0, .215, .105, .046], [-.075, .2, .085, .046], [.075, .2, .085, .046], [-.1, .125, .07, .038], [.1, .125, .07, .038], [-.045, .145, .12, .034], [.045, .145, .12, .034], [-.066, .062, .075, .031], [.066, .062, .075, .031], [0, .085, .115, .03]]) g.ellipsoid(x, y, z, r * 1.12, r * .85, r * .85, u, v)
  for (const s of [-1, 1]) turn(g, M4.mul(M4.t(s * .025, -.01, .03), M4.ry(s > 0 ? -.5 : PI + .5)), () => { lf(g, [[-.005, -.06], [.012, .05], [.032, .14], [.075, .178], [.115, .15], [.11, .1], [.078, .105]], .055, { q, n: 2, th: .028 }); lf(g, [[.01, -.07], [.04, -.02], [.085, .015], [.12, -.005], [.11, -.04]], .045, { q, n: 2, th: .024 }) }) }
export const cab = H => leafLib(H, 'cabbage', cabbage)
export function ogee (H, g, z, F, a, b, sp, o = {}) {
  const k = a / 2.095, a0 = Math.acos(.7), R = [[a, sp - .1], ...Array.from({ length: 11 }, (_, i) => [a * Math.cos(a0 * i / 11), sp + b * Math.sin(a0 * i / 11)]), ...thru(EDGE.map(p => [p[0] * a, sp + p[1] * b]), 4)], L = R.map(p => [-p[0], p[1]]), n = R.length - 1, wea = [[M.limeXP, 0x948e84]], Y = y => sp + y * b
  g.push(F); g.chart = -1; g.mat = M.limeXP
  for (const s of [-1, 1]) { const P = s < 0 ? L : R.slice().reverse(), N = P.map((p, i) => { const q = P[Math.min(n, i + 1)], r = P[Math.max(0, i - 1)], l = Math.hypot(q[0] - r[0], q[1] - r[1]); return [(q[1] - r[1]) / l, -(q[0] - r[0]) / l] }); skin(g, n, OGEE.length - 1, (i, j) => { const w = OGEE[j][0] * Math.min(1, Math.max(.28, Math.abs(P[i][0]) / .12)); return [P[i][0] + N[i][0] * w, P[i][1] + N[i][1] * w, OGEE[j][1]] }, { crease: 34, tint: j => j < 4 ? 0x86817a : 0xd8d1c4 }) }
  g.tint = 0xb4aea3; for (const s of [-1, 1]) ring(g, s > 0 ? [[a - .1, 0], [a + .46 * k, 0]] : [[-a - .46 * k, 0], [-a + .1, 0]], sp - .1, RETURN)
  const y0 = Y(1.47); g.push(M4.t(0, 0, .055)); g.lathe([[.066 * k, y0 - .1], [.055 * k, y0 + .15], ...(o.short ? [[.05, y0 + .24]] : [[.047 * k, y0 + .45], [.045, y0 + .66 * k]])], 8, { crease: 30 }); if (!o.short) g.lathe([[.034, y0 + .8 * k], [.028, y0 + 1.16 * k]], 6, { crease: 30, }); g.pop(); g.pop(); g.tint = WT
  const put = (h, m) => H.put(z, h, M4.mul(F, m), wea, { solid: false }), cro = (x, y, dx, dy, s) => { const l = Math.hypot(dx, dy), u = [dx / l, dy / l], _ = 0; put(cab(H), M4.basis([u[1] * s, -u[0] * s, 0], [u[0] * s, u[1] * s, 0], [0, 0, s], [x, y, .05])) }
  for (const [x, y, dx, dy, s] of [[1.0, .3, 1, .62, .92], [.83, .62, .62, .8, .92], [.585, .845, .32, 1, .92], [.325, 1.07, .62, .8, .95], [.05, 1.44, .9, .5, .98]]) for (const q of [-1, 1]) cro(q * x * a, Y(y), q * dx, dy, s * k)
  if (o.short) put(cross(H), M4.mul(M4.t(0, y0 + .4, .06), M4.s(.8 * k, .8 * k, .8 * k))); else { put(cross(H), M4.mul(M4.t(0, y0 + .74 * k, .06), M4.s(.98 * k, .98 * k, .9 * k))); put(flames(H), M4.mul(M4.t(0, y0 + 1.13 * k, .05), M4.s(.42 * k, .42 * k, .42 * k))) }
  // carved leaves fill the field between the ogee and the arch
  { const U = R.filter(p => p[0] < .56 * a && p[0] > .03 * a), lo = x => sp + b * Math.sqrt(Math.max(0, 1 - (x / a) ** 2)) - .02, Q = [...Array.from({ length: 9 }, (_, i) => { const x = -.56 * a + 1.12 * a * i / 8; return [x, lo(x)] }), ...U, ...U.slice().reverse().map(p => [-p[0], p[1]])]
    g.push(F); g.mat = M.limeXCarv; g.tint = 0x8f897f; g.poly(Q, null, (x, y) => [x, y, .022], [0, 0, 1], { u0: 0, v0: 0 }); g.mat = M.limeXP; g.tint = WT; g.pop()
    put(boss(H), M4.mul(M4.t(0, Y(1.105), .0), M4.s(1.05 * k, 1.05 * k, .95 * k))); put(flames(H), M4.mul(M4.t(0, Y(1.23), .02), M4.s(.4 * k))); for (const q of [-1, 1]) { put(crocket(H), M4.basis([q * .42 * k, -.1 * k, 0], [.1 * q * k, .42 * k, 0], [0, 0, q * .42 * k], [q * .15 * a, Y(1.025), .02])); put(crocket(H), M4.basis([q * .24 * k, -.12 * k, 0], [.12 * q * k, .24 * k, 0], [0, 0, q * .26 * k], [q * .29 * a, Y(.985), .02])) } }
}

// ---------- corbels under the hoods: a pair of small beasts with a rosette, or a bearded head among leaves. Top of the abacus at y 0, back at z 0
const S = SC.S, U = SC.smin, wav = (p, a, k) => a * Math.sin(p[0] * k + 2 * Math.sin(p[1] * k * .6)) * Math.sin(p[1] * k * .9 + 1.6 * Math.sin(p[2] * k * .7))
// two squatting apes facing each other over a scroll and a shield (middle pipe)
const twin = p0 => { const p = [Math.abs(p0[0]), p0[1], p0[2]], C = (a, b, r, q) => S.cap(p, a, b, r, q), E = (c, r) => S.ell(p, c, r)
  let b = U(E([.19, -.3, .09], [.085, .12, .1]), E([.13, -.385, .13], [.1, .07, .085]), .03); b = U(b, C([.2, -.215, .13], [.14, -.285, .2], .044, .036), .015); b = U(b, C([.14, -.285, .2], [.06, -.235, .215], .034, .026), .012); b = U(b, C([.115, -.35, .175], [.07, -.43, .15], .046, .036), .015); b = U(b, C([.07, -.44, .13], [.045, -.455, .19], .03, .022), .012); b = b + wav(p, .005, 62)
  let k = U(E([.185, -.155, .14], [.075, .062, .075]), C([.15, -.165, .165], [.085, -.18, .18], .042, .03), .025); k = U(k, E([.215, -.115, .13], [.05, .034, .06]) + wav(p, .008, 90), .015); k = U(k, C([.16, -.13, .195], [.125, -.14, .205], .016, .014), .01); k = Math.max(k, -S.box(p, [.09, -.187, .2], [.035, .006, .06], .004)); k = Math.max(k, -E([.15, -.152, .212], [.012, .009, .012])); b = U(b, k, .018)
  const q = SC.rot(p0, [0, -.31, .19], 2, .12); let d = U(S.box(p, [0, -.24, .03], [.225, .22, .06], .02), b, .025); d = U(d, S.cap(p0, [-.035, -.165, .17], [.02, -.15, .245], .03, .034), .01); d = Math.max(d, -S.cap(p0, [.015, -.151, .24], [.03, -.148, .3], .017, .019)); d = U(d, S.cap(p0, [-.03, -.225, .17], [-.012, -.23, .25], .03, .033), .01); d = Math.max(d, -S.cap(p0, [-.013, -.23, .245], [-.01, -.23, .3], .016, .018)); d = U(d, Math.max(S.box(q, [0, -.32, .185], [.062, .1, .016 + Math.max(0, .03 - Math.abs(q[0]) * .5)], .006), (Math.abs(q[0]) * .9 - q[1] - .44) * .7), .006); return Math.max(d, p[1] + .07, -.02 - p[2]) }
// two hooded pipers with a leafy mask between them (the pipe further north and the corner)
const bard = p0 => { const p = [Math.abs(p0[0]), p0[1], p0[2]], C = (a, b, r, q) => S.cap(p, a, b, r, q), E = (c, r) => S.ell(p, c, r)
  let h = E([.16, -.145, .15], [.07, .088, .07]); h = U(h, C([.16, -.09, .14], [.16, -.075, .125], .03, .014), .02); h = Math.max(h, -E([.163, -.165, .215], [.044, .055, .05])); let f = U(E([.163, -.163, .165], [.042, .052, .045]), E([.164, -.168, .21], [.012, .014, .014]), .01); h = Math.min(h, f)
  let b = U(E([.165, -.295, .11], [.085, .105, .09]), C([.23, -.225, .13], [.215, -.31, .19], .036, .032), .02); b = U(b, C([.215, -.31, .19], [.13, -.29, .225], .032, .024), .012); b = U(b, C([.1, -.235, .15], [.09, -.31, .2], .034, .028), .015); b = U(b, E([.105, -.31, .2], [.05, .042, .045]), .01); b = U(b, C([.2, -.37, .13], [.205, -.45, .17], .046, .036), .015); b = U(b, C([.125, -.37, .14], [.11, -.445, .18], .046, .034), .015); b += .004 * Math.sin(p[0] * 130 + 5 * Math.sin(p[1] * 26)); b = U(b, S.cap(p, [.15, -.235, .22], [.06, -.2, .235], .012, .02), .006)
  let m = E([0, -.3, .15], [.062, .078, .07]) + wav(p, .012, 85); m = U(m, C([.02, -.235, .19], [.1, -.115, .16], .03, .04), .015); m = Math.max(m, -C([.04, -.2, .235], [.1, -.115, .21], .012, .018)); const d = U(U(S.box(p, [0, -.24, .03], [.225, .22, .06], .02), b, .02), Math.min(h, m), .01); return Math.max(d, p[1] + .07, -.02 - p[2]) }
const head = p => { const C = (a, b, r, q) => S.cap(p, a, b, r, q), E = (c, r) => S.ell(p, c, r), m = [Math.abs(p[0]), p[1], p[2]]
  let d = U(E([0, -.1, .02], [.15, .08, .13]), C([0, -.1, .03], [0, -.38, .015], .1, .028), .07), l = U(S.ell(m, [.115, -.17, .06], [.055, .1, .062]), S.cap(m, [.06, -.32, .05], [.135, -.37, .1], .034, .012), .03); d = U(d, l + wav(p, .012, 58), .02)
  let k = U(E([.01, -.165, .125], [.074, .085, .08]), E([.01, -.12, .19], [.06, .02, .022]), .02); k = U(k, C([.01, -.125, .2], [.012, -.168, .226], .012, .02), .012); k = U(k, C([.01, -.215, .165], [.0, -.335, .09], .058, .02) + .006 * Math.sin(p[0] * 150 + p[1] * 40), .02); k = U(k, C([-.06, -.1, .13], [.08, -.1, .13], .04, .04) + wav(p, .006, 90), .02); const e = [Math.abs(p[0] - .01), p[1], p[2]]; k = Math.max(k, -S.ell(e, [.031, -.145, .198], [.015, .009, .014])); k = Math.max(k, -E([.01, -.2, .222], [.022, .007, .02])); d = U(d, k, .014); return Math.max(d, p[1] + .072, -.02 - p[2]) }
const corbel = (H, w, k) => { const mk = (s, o) => H.lib.get(`wg|corb|${w}|${k}|${s}`, g => { const a = w / 2, d = k === 'head' ? .235 : .25, c = Math.min(.11, w * .22), P = [[-a, -.01], [-a, d - c], [-a + c, d], [a - c, d], [a, d - c], [a, -.01]]; g.mat = S0; ring(g, P, 0, s < .03 ? [[-.05, -.086], [-.042, -.085], [-.03, -.074], [-.037, -.062], [-.036, -.054], [-.012, -.036], [0, -.026], [0, -.004], [-.006, 0]] : [[-.05, -.086], [-.036, -.054], [0, -.026], [0, 0]]); g.poly(P.map(p => [p[0] * .985, p[1] * .98]), null, (x, z) => [x, -.0005, z], [0, 1, 0]); g.push(M4.s(w / (k === 'head' ? .36 : .5), 1, 1)); SC.net(g, { twin, bard, head }[k], [-.31, -.52, -.03], [.31, -.05, .33], s); g.pop(); return { foot: null, ...o } }); const lo = mk(.045, {}); return mk(.0165, { lod: [lo, 30] }) }

// ---------- rain pipe with leaf hopper, clamps and a square lead foot; foot at y 0 = terrace, back at z 0. Slots: 1 pipe, 2 lead
const pipe = H => { const mk = (hi, o) => H.lib.get('wg|pipe|' + hi, g => {
  const b = (x, y0, y1, z0, z1, c, m = S1) => { g.mat = m; g.bx(-x, y0, z0, x, y1, z1, hi ? c : 0) }; b(.07, .3, 5.1, .03, .155, .02); b(.084, 0, .37, .012, .178, .014, S2); b(.094, .355, .385, .006, .188, .008, S2)
  const U3 = (x, z) => [[-x, .005], [-x, z], [x, z], [x, .005]]; g.mat = S1; ring(g, U3(.088, .18), 0, [[0, 5.13], [.014, 5.22], [.04, 5.34], [.062, 5.42], [.06, 5.44], [.102, 5.455], [.108, 5.5], [.088, 5.52], [.09, 5.565], [.05, 5.6]]); g.quad([-.138, 5.6, .23], [.138, 5.6, .23], [.138, 5.6, 0], [-.138, 5.6, 0])
  if (hi) for (const [x, z, a] of [[-.105, .235, 0], [-.035, .24, 0], [.035, .24, 0], [.105, .235, 0], [-.128, .16, -PI / 2], [-.128, .08, -PI / 2], [.128, .16, PI / 2], [.128, .08, PI / 2]]) { g.push(M4.mul(M4.t(x, 5.25, z), M4.ry(a))); g.tube([[0, -.05, -.03], [0, .05, -.012], [0, .12, .02], [0, .14, .05], [0, .115, .062]], t => .034 - .018 * t, 6, { ex: 1.3 }); g.pop() }
  for (const y of [2.6, 5.03]) { b(.088, y, y + .1, .012, .173, .014); b(.097, y + .036, y + .066, .008, .181, .008); for (const s of [-1, 1]) { g.bx(Math.min(s * .08, s * .118), y + .03, .06, Math.max(s * .08, s * .118), y + .072, .12, hi ? .008 : 0); if (hi) for (const [q, p, r] of [[.132, .051, .027], [.118, .088, .017], [.118, .014, .017]]) g.ellipsoid(s * q, y + p, .09, r, r, .024, 7, 5) } } return { foot: null, ...o } }); const lo = mk(0, {}); return mk(1, { lod: [lo, 32] }) }

// ---------- string course: a light lower member that stops at the pipes, a dark weathered upper one that bends forward over them
const UP = [[-.32, 0], [.04, 0], [.052, .012], [.135, .02], [.163, .03], [.17, .044], [.163, .058], [.14, .064]], CRUST = [[.142, .062], [.14, .08], [.146, .1], [.138, .13], [.112, .165], [.07, .2], [.03, .225], [0, .245], [-.32, .265]], LO = [[0, 0], [.03, .004], [.055, .018], [.06, .034], [.048, .05], [.036, .054], [.034, .066], [.062, .078], [.068, .092], [.055, .106], [.02, .112]]
const FRZ = [[0, 0], [.04, 0], [.052, .012], [.045, .03], [.045, .205], [.085, .215], [.125, .228], [.135, .245], [.128, .262], [0, .29]]
function courses (H, g, z) {
  const P = [PTS[0]], bend = (c, da, db, n, h, w = .42) => { for (let i = -7; i <= 7; i++) { const t = i / 7, d = t < 0 ? da : db, q = h * Math.pow(.5 + .5 * Math.cos(PI * t), .8); P.push([c[0] + d[0] * t * w + n[0] * q, c[1] + d[1] * t * w + n[1] * q]) } }
  PIPES.forEach(([c, n], i) => bend(c, i === 0 ? SEG[0].d : SEG[1].d, i === 3 ? SEG[2].d : SEG[1].d, n, i === 3 ? .2 : .115)); P.push(PTS[3], [PTS[4][0] + .06, PTS[4][1]])
  g.tint = 0xe6dfd2; run(g, UP, P, 5.53, SEG[0].n, 0xe6dfd2); g.tint = 0x666159; run(g, CRUST, P, 5.53, SEG[0].n, 0x59554e); g.tint = WT
  const at = (k, s) => { const q = SEG[k]; return [q.a[0] + q.d[0] * s, q.a[1] + q.d[1] * s] }, p1 = X(635.3) - PTS[1][0], p2 = X(675.5) - PTS[1][0]
  for (const [Q, n] of [[[at(0, 0), at(0, SEG[0].L - .26)], 0], [[at(1, .26), at(1, p1 - .22)], 1], [[at(1, p1 + .22), at(1, p2 - .22)], 1], [[at(1, p2 + .22), at(1, SEG[1].L - .3)], 1], [[at(2, .3), PTS[3], [PTS[4][0] + .06, PTS[4][1]]], 2]]) run(g, LO, Q, 5.42, SEG[n].n, 0xd6cfc0)
  g.tint = 0xb4ada0; run(g, FRZ, [PTS[0], PTS[1], PTS[2], PTS[3], [PTS[4][0] + .06, PTS[4][1]]], 7.2, SEG[0].n); g.tint = WT
  SEG.forEach((q, i) => vines(H, z, [[.06, 7.318], [q.L - .06, 7.318]], { len: q.L - .12, F: M4.mul(q.F, M4.t(0, 0, .045)), a: PI / 2, z: 0, w: 1.15, up: 0, sl: [[M.limeXP, 0x9a9488]] }))
}
// flat strips with rolls at the edges over the pipes, a trefoil panel at the top
function strip (g, x0, x1, y0, y1, edge = [1, 1]) { const e = [[0, 0], [.004, .026], [.016, .038], [.03, .036], [.04, .022], [.05, .02], [.058, .034]], L = edge[0] ? e.map(p => [x0 + p[0], p[1]]) : [[x0, .034]], R = edge[1] ? e.map(p => [x1 - p[0], p[1]]).reverse() : [[x1, .034]], P = [...L, ...R]; g.mat = M.limeXP; for (let i = 0; i + 1 < P.length; i++) { const [a, c] = P[i], [b, d] = P[i + 1]; g.quadS([a, y0, c], [b, y0, d], [b, y1, d], [a, y1, c], .6) } }
const trefoil = H => H.lib.get('wg|tref', g => { g.mat = S0; g.extrude([[-.15, 0], [.15, 0], [.15, .42], [-.15, .42]], [K.ST.trefArch(-.105, .105, .045, .37, 6)], 0, .032, { bevel: .007 }); g.mat = S1; g.quad([-.12, .02, .004], [.12, .02, .004], [.12, .4, .004], [-.12, .4, .004]); return { foot: null } })

// ---------- basin on the terrace: guilloche band, column with spiral flutes, trough of rose marble
// one strand of three ribs in a running knot; centre line of a unit read from the photograph (tenths of a pixel), + over / - under
const KN = [[0, 170, -1], [100, 110, 0], [230, 190, 1], [360, 290, .3], [480, 390, -1], [620, 440, 0], [740, 360, 0], [770, 270, .5], [690, 140, 1], [500, 100, 0], [340, 150, -.5], [230, 240, -1], [190, 330, 0], [200, 400, 0], [290, 455, 0], [400, 410, .2], [520, 320, 1], [650, 225, -.5]], KU = .2575 / 740
const loops = H => { const mk = (n, m, o) => H.lib.get('wg|knot|' + n, g => { g.mat = S0; const N = KN.length, at = i => { const k = Math.floor(i / N), p = KN[i - k * N]; return [(p[0] + 740 * k) * KU, (277 - p[1]) * KU, p[2]] }, cr = (a, b, c, d, t) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t), f = u => { const i = Math.floor(u), t = u - i, q = [at(i - 1), at(i), at(i + 1), at(i + 2)]; return [0, 1, 2].map(k => cr(q[0][k], q[1][k], q[2][k], q[3][k], t)) }
  for (const e of [-.0128, 0, .0128]) g.tube(Array.from({ length: N * n + 1 }, (_, j) => { const u = j / n, p = f(u), a = f(u - .02), b = f(u + .02), l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [p[0] - (b[1] - a[1]) / l * e, p[1] + (b[0] - a[0]) / l * e, .0015 + .0055 * p[2]] }), .0072, m, { up: [0, 0, 1] }); return { foot: null, ...o } }); const lo = mk(1, 3, {}); return mk(3, 6, { lod: [lo, 14] }) }
// rough trough of rose marble with two lying beasts; ochre rock shows in two peaks between the lumps
const peak = (x, y) => { const v = Math.abs(x) - .13, h = .09 - (v > 0 ? v * .95 : -v * 1.5); return h - y }
const rough = (p, a) => { const n = (k, s) => Math.sin(p[0] * k + s + 2.1 * Math.sin(p[1] * k * .8 + s)) * Math.sin(p[1] * k * 1.1 + 1.8 * Math.sin(p[2] * k * .9 + p[0] * k * .35)); return a * (n(27, 0) * .9 + n(58, 1.3) * .5 - .55 * Math.exp(-40 * Math.abs(n(41, 2.2))) - .3 * Math.exp(-30 * Math.abs(n(77, .7)))) }
const trough = H => { const f = p0 => { const p = [Math.abs(p0[0]), p0[1], p0[2]], E = (c, r) => S.ell(p, c, r), C = (a, b, r, q) => S.cap(p, a, b, r, q); let d = S.box(p, [0, -.015, -.02], [.585, .145, .23], .06); d = U(d, C([.53, .07, .16], [.27, .085, .18], .09, .085), .05); d = U(d, E([0, .06, .185], [.09, .13, .075]), .03); d = U(d, E([.565, .075, .2], [.08, .08, .085]), .03); d = U(d, C([.575, .05, .24], [.61, .03, .285], .05, .034), .02); d = U(d, C([.6, -.115, .24], [.33, -.125, .225], .05, .045), .03); d = U(d, E([.4, -.06, .205], [.09, .05, .05]), .03)
  const w = peak(p[0], p[1]); if (p[2] > 0 && w > -.02) d = Math.max(d, p[2] - .2 - .1 * Math.max(0, w)); return Math.max(d + rough(p0, .0105), -S.box(p, [0, .16, -.02], [.47, .13, .13], .03), p[1] - .165) }
  const mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t), tint = p => { const w = Math.min(1, Math.max(0, peak(p[0], p[1]) / .035 + .5)) * (p[2] > .02 ? 1 : 0), n = .5 + .5 * Math.sin(p[0] * 23 + 2 * Math.sin(p[1] * 17)) * Math.sin(p[2] * 21 + p[1] * 29), c = mix(mix([238, 206, 200], [246, 228, 220], n), mix([186, 150, 110], [226, 200, 160], n), w), k = 1 + 14 * Math.min(0, rough(p, 1) * .02); return Math.round(c[0] * k) << 16 | Math.round(c[1] * k) << 8 | Math.round(c[2] * k) }
  const mk = (s, o) => H.lib.get('wg|trough|' + s, g => { g.mat = S0; SC.net(g, f, [-.72, -.22, -.34], [.72, .22, .38], s, { tint }); return { foot: null, ...o } }), lo = mk(.06, {}); return mk(.0215, { lod: [lo, 24] }) }
// slots: 0 dark green-brown stone, 1 pale pedestal, 2 pale green carving
const stem = H => H.lib.get('wg|stem', g => { g.mat = S1; for (let i = 0; i < 4; i++) { g.push(M4.ry(i * PI / 2)); g.quad([-.288, 0, .288], [.288, 0, .288], [.21, .105, .21], [-.21, .105, .21]); g.pop() } g.quad([-.21, .105, .21], [.21, .105, .21], [.21, .105, -.21], [-.21, .105, -.21])
  g.mat = S0; g.push(M4.ry(PI / 8)); g.lathe([[.222, .1], [.23, .108], [.23, .19], [.222, .2]], 8, { crease: 20 }); g.pop(); g.push(M4.t(0, .2, 0)); g.push(M4.rx(-PI / 2)); g.poly(Array.from({ length: 8 }, (_, i) => { const a = (i + .5) * PI / 4; return [.224 * Math.cos(a), .224 * Math.sin(a)] }), null, (x, y) => [x, y, 0], [0, 0, 1]); g.pop(); g.pop()
  g.lathe([[.198, .2], [.2, .212], [.194, .24], [.176, .268], [.148, .286], [.12, .295], [.114, .305]], 28, { crease: 40 })
  g.grid(112, 14, (u, v) => { const a = u * 2 * PI, r = .106 + .0075 * Math.sqrt(Math.abs(Math.cos(7 * (a - v * 1.7)))); return [r * Math.cos(a), .3 + .225 * v, -r * Math.sin(a)] }, { wrapU: true, uvf: (u, v) => [u * 1.4, v * .4] }); g.lathe([[.108, .52], [.12, .524], [.123, .536], [.118, .548], [.12, .553], [.114, .565], [.128, .578], [.158, .598], [.178, .628], [.189, .662], [.19, .745]], 30, { crease: 40 })
  g.mat = S2; for (let i = 0; i < 6; i++) { g.push(M4.ry((i + .5) * PI / 3)); for (const [x, y, l, w, a, z] of [[0, .665, .052, .015, 0, 0], [-.03, .662, .05, .013, .42, -.002], [.03, .662, .05, .013, -.42, -.002], [-.05, .635, .045, .012, .85, -.008], [.05, .635, .045, .012, -.85, -.008], [-.022, .612, .03, .011, .7, -.014], [.022, .612, .03, .011, -.7, -.014]]) { g.push(M4.mul(M4.t(x, y, .181 + z), M4.mul(M4.rx(-.12), M4.rz(a)))); g.ellipsoid(0, 0, 0, w, l, .012, 6, 5); g.pop() } g.pop() } return { foot: null } })
function basin (H, g, z) {
  const c = [X(635.4), Z(421.4)], a = 1.07, b = .685, R = .19, y1 = .15, T = M4.t(c[0], 0, c[1]), put = (h, m, sl) => put0(H, h, M4.mul(T, m), sl), sl = [[M.limeP, 0xeeece6]]
  g.push(T); g.chart = -1; g.mat = M.limeP; g.tint = 0xe6e4e0; const rect = (x, w) => [[-x, -w], [x, -w], [x, w], [-x, w]]
  g.sweepF([[-R, -.2], [-R, .1], [-R + .02, .12], [-R + .035, .14], [-R + .055, y1], [-.012, y1], [0, y1 - .012], [0, y1 - .046], [-.011, y1 - .05], [-.011, y1 - .216], [0, y1 - .22], [0, TY - .04]].slice().reverse(), A.frames2(rect(a, b), true, (x, w) => [x, 0, w], (x, w) => [x, 0, w], [0, 1, 0], -1, 20, .5), { closed: true, crease: 28, inv: false }); g.tint = 0xc4b698; g.quadS([-a + R, .015, b - R], [a - R, .015, b - R], [a - R, .015, -b + R], [-a + R, .015, -b + R], .4); g.tint = WT
  g.mat = M.limeP; g.tint = 0xe6e4e0; for (const [L, d, F] of [[a, b, 0], [a, b, PI], [b, a, PI / 2], [b, a, -PI / 2]]) { g.push(M4.ry(F)); for (const s of [-1, 1]) g.bx(Math.min(s * (L - .036), s * L), y1 - .218, d - .02, Math.max(s * (L - .036), s * L), y1 - .048, d, 0, 'tbw'); g.pop() } g.tint = WT; g.pop()
  for (const [n, d, F] of [[8, b, 0], [8, b, PI], [5, a, PI / 2], [5, a, -PI / 2]]) for (let i = 0; i < n; i++) put(loops(H), M4.mul(M4.ry(F), M4.t(-n * .2575 / 2 + i * .2575, y1 - .133, d - .011)), sl)
  put(stem(H), M4.t(0, .015, 0), [[M.limeP, 0x7d7258], [M.limeP, 0xc8bca2], [M.limeP, 0xb4c0a8]]); put(trough(H), M4.t(0, .92, 0), [[M.marbleW, WT]])
  z.block.push({ c: rect(a, b).map(p => [c[0] + p[0], c[1] + p[1]]), y0: TY, y1: 1.1 })
}
// spiky rosette on the end posts of the balustrade
const agave = H => H.lib.get('wg|agave', g => { g.mat = S0; const R = K.rng(4); for (let i = 0; i < 34; i++) { const a = i * 2.39996, e = .35 + 1.05 * Math.pow(i / 34, .8), l = .5 - .16 * i / 34, w = .036, c = [Math.cos(a), Math.sin(a)], p = t => [c[0] * l * t * Math.cos(e) * (1 + .1 * t), l * t * Math.sin(e) - .1 * t * t * (1.3 - e), c[1] * l * t * Math.cos(e) * (1 + .1 * t)], s = [-c[1], 0, c[0]]; g.grid(2, 5, (u, v) => { const q = p(v), k = (u * 2 - 1) * w * (1 - v) ** .6 * (.7 + 1.2 * v * (1 - v)); return [q[0] + s[0] * k - c[0] * Math.abs(u * 2 - 1) * -.012, q[1] + Math.abs(u * 2 - 1) * .014, q[2] + s[2] * k] }, {}) } return { foot: null } })

export function features (H) {
  if (!H.want('ext') || !H.ops.get('wW1')) return
  const z = H.zones.get('ext'), g = z.g, on = (c, n, y, d) => M4.mul(M4.t(c[0] + n[0] * d, y, c[1] + n[1] * d), M4.ry(turnTo(n))), sl = [[M.limeXP, 0xb9b2a6], [M.limeXP, 0x8f897f]]
  for (const id of new Set([...WG.ids, ...Object.keys(BAY)])) { const op = H.ops.get(id); if (!op || !op.side[0] || !op.side[1]) continue; bay(g, op); if (BAY[id] && BAY[id].og) { const C = arcOf(op); ogee(H, g, z, op.frame(op.side[0].f.owner.shell ? 0 : 1, 0), op.w / 2 + .41, C.ri + 1.13 * .41, C.sp) } }
  { const op = H.ops.get('p2_a'); if (op && op.side[0] && op.side[1]) ogee(H, g, z, op.frame(op.side[0].f.owner.shell ? 0 : 1, 0), op.w / 2 + .32, op.y1 - op.spring + .24, op.spring, { short: 1 }) } // the wide arch of the terrace porch (ext 139)
  { const up = H.ops.get('bw_E'); if (up && up.side[0] && up.side[1]) square(g, up) }
  courses(H, g, z)
  // pipes, corbels in front of them, strips and beasts above
  const PC = [[M.limeXP, WT], [M.pipeG, 0xc2a8b8], [M.lead, 0x9aa6b6]]
  PIPES.forEach(([c, n, d], i) => {
    put0(H, pipe(H), on(c, n, TY, d), PC); if (i < 3) { put0(H, corbel(H, [.76, .5, .52][i], ['bard', 'twin', 'bard'][i]), on(c, n, WG.cor, i ? 0 : .02), sl); put0(H, beastOf(H, ['sitL', 'sit', 'sitR'][i]), M4.mul(on(c, n, 5.69, i ? .075 : .13), M4.s([.88, .86, .88][i])), [[M.limeXP, DARK]]) }
  })
  const G = SEG[1].F, s1 = X(635.3) - PTS[1][0], s2 = X(675.5) - PTS[1][0], L0 = SEG[0].L, L1 = SEG[1].L; g.tint = 0xf4ecdf
  for (const [y0, y1] of [[5.72, 7.21], [WG.cor, 5.45]]) { g.push(G); strip(g, s1 - .252, s1 + .252, y0, y1); strip(g, s2 - .252, s2 + .252, y0, y1); strip(g, -.02, .27, y0, y1, [0, 1]); strip(g, L1 - .27, L1 + .02, y0, y1, [1, 0]); g.pop(); g.push(SEG[0].F); strip(g, L0 - .27, L0 + .02, y0, y1, [1, 0]); g.pop() }
  for (const s of [s1, s2]) for (const e of [-1, 1]) { g.push(G); g.mat = M.limeXP; g.bx(s + e * .128 - .026, 1.14, 0, s + e * .128 + .026, 3.3, .016, .01, 'w'); g.pop() }
  g.tint = WT; for (const s of [s1, s2]) put0(H, trefoil(H), M4.mul(G, M4.t(s, 6.75, .034)), sl)
  // single corbels at the free ends of the hoods
  for (const [id, sd] of [['wW0', -1], ['wW3', 1], ['nkS', -1], ['nkS', 1], ['nkE', -1], ['nkE', 1]]) { const op = H.ops.get(id), k = op.side[0].f.owner.shell ? 0 : 1; put0(H, corbel(H, .36, 'head'), M4.mul(op.frame(k, 0), M4.t(sd * (op.w / 2 + (id === 'wW3' ? .355 : .385)), WG.cor, 0)), sl) }
  // step along the foot of the wall and dark ledge round the corner block, stopping at the door
  g.tint = 0xe2ddd2; run(g, [[0, -.05], [.12, -.05], [.12, .1], [.108, .115], [-.05, .115]], [PTS[0], PTS[1], PTS[2]], TY, SEG[0].n, 0xe2ddd2); g.tint = WT
  const dz = H.ops.get('nkS'); if (dz) { const zc = dz.c[1], x = PTS[2][0], e = dz.w / 2 + .64; for (const P of [[[x, PTS[2][1]], [x, zc - e + .01]], [[x, zc + e - .01], PTS[3], [PTS[4][0] + .06, PTS[4][1]]]]) run(g, K.PR.stringG(.19, .13), P, .585, [-1, 0], WX) }
  basin(H, g, z)
  // pots: agaves on the end posts, shrubs beside the steps
  const terra = [[M.terra, WT], [M.soil, WT]]; for (const px of [613.3, 657.3]) { const m = M4.t(X(px), .78, Z(453.5)); put0(H, K.pot(H, .23, .3, 'terra'), m, terra); put0(H, agave(H), M4.mul(m, M4.mul(M4.t(0, .24, 0), M4.s(1.35, 1.35, 1.35))), [[M.leaf, 0xe4f0ea]]) }
}

// ---------- ivory sheers in every light, gathered like a sunburst in the corners of the arches
const sheet = (H, w, h) => H.lib.get(`wg|sheer|${w.toFixed(2)}|${h.toFixed(2)}`, g => { g.mat = M.sheer; const n = Math.max(5, Math.round(w / .062)); g.grid(n * 5, 3, (u, v) => [(u - .5) * w, -v * h, .0085 * Math.sin(u * n * 2 * PI + .9 * Math.sin(u * 9 + w * 7)) + .005 * Math.sin(u * 23 + v * 3) + .003 * Math.sin(u * 61 - v * 2)], { inv: true, uvf: (u, v) => [u * w * 1.6, v * h] }); return { foot: null } })
const rods = (H, w, h) => H.lib.get(`wg|rods|${w.toFixed(2)}|${h.toFixed(2)}`, g => { g.mat = M.brass; for (const y of [-.012, .012 - h]) { g.tube([[-w / 2 - .018, y, .004], [w / 2 + .018, y, .004]], .0042, 6, { caps: true }); for (const s of [-1, 1]) g.ellipsoid(s * (w / 2 + .02), y, .004, .008, .008, .008, 8, 6) } return { foot: null } })
const fan = (H, key, B, c) => H.lib.get('wg|fan|' + key, g => { g.mat = M.sheer; const n = 17, L = [0]; for (let i = 1; i < B.length; i++) L.push(L[i - 1] + Math.hypot(B[i][0] - B[i - 1][0], B[i][1] - B[i - 1][1])); const T = L[L.length - 1], q = u => { const s = u * T; let i = 1; while (i < L.length - 1 && L[i] < s) i++; const t = (s - L[i - 1]) / (L[i] - L[i - 1]); return [B[i - 1][0] + (B[i][0] - B[i - 1][0]) * t, B[i - 1][1] + (B[i][1] - B[i - 1][1]) * t] }; g.grid(n * 5, 4, (u, v) => { const b = q(u); return [c[0] + (b[0] - c[0]) * v, c[1] + (b[1] - c[1]) * v, .004 + .016 * Math.sin(u * n * 2 * PI) * Math.pow(v, .6)] }, { uvf: (u, v) => [u * 2.4, v] }); return { foot: null } })
export function sheers (H, r) {
  for (const id of ['wW0', 'wW1', 'wW2', 'wW3']) {
    const op = H.ops.get(id); if (!op || !op.side[0] || !op.side[1]) continue; const k = op.side[0].f.owner.id === r.id ? 0 : 1, F = op.frame(k, .165), h = op.w / 2, n = op.cols, m = op.mull / 2, sl = [[M.sheer, 0xfffaf0]], put = (q, x, y, b) => H.put(r.z, q, M4.mul(F, M4.t(x, y, .060)) /* all waves before the face of the frame */, sl, { solid: false, b }), ys = [op.y0, ...op.rows.map(v => op.y0 + v)], top = x => op.topT(x) - .05
    for (let i = 0; i < n; i++) { const a = -h + 2 * h * i / n + (i ? m : 0) + .045, b = -h + 2 * h * (i + 1) / n - (i < n - 1 ? m : 0) - .045; for (let j = 0; j < 3; j++) { const y0 = ys[j] + (j ? m : 0) + .045, y1 = j < 2 ? ys[j + 1] - m - .045 : Math.min(top(a), top(b)); if (j < 2 || (n === 3 && i === 1)) { put(sheet(H, b - a, y1 - y0), (a + b) / 2, y1, a + b > .1 ? 3 : 2) /* they slide outwards, with the glass door or at a click */; put(rods(H, b - a, y1 - y0), (a + b) / 2, y1); continue }
      const s = (a + b) / 2 < 0 ? 1 : -1, x0 = s > 0 ? a : -b, x1 = s > 0 ? b : -a, B = [[x0, 0], ...Array.from({ length: 15 }, (_, q) => { const x = x0 + (x1 - x0) * (1 - Math.cos(PI / 2 * q / 14)); return [x, top(x) - y0] })], key = `${op.w.toFixed(2)}|${n}|${s}`; put(s > 0 ? fan(H, key, B.map(p => [p[0] - x0, p[1]]), [x1 - x0, 0]) : fan(H, key, B.map(p => [x0 - p[0], p[1]]).reverse(), [x0 - x1, 0]), s > 0 ? x0 : -x0, y0) } }
  }
}

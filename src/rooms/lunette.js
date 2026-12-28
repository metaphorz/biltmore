// lunette.js : carved round field over a window: recessed relief, moulded ring, ogee hood with leaf crockets, leaf cross in two tiers on the wall (close-ups ext 154 and 194, south pavilion and den tower)
// Origin: middle of the window's head on the face of the wall. Drawn for a window 1.02 wide and scaled for others. Slots: 0xff00 stone, 0xff01 weathered stone
import * as K from '../kit/all.js'
import { skin, thru } from '../kit/skin.js'
import { sweep, turn } from './r_tower.js'
import { ring, look, bud, capD, STONES } from './dormers.js'

const { M, M4 } = K, S0 = 0xff00, S1 = 0xff01, SP = .335, RI = .49, PI = Math.PI
export const LUN = { sp: SP, hole: .6, w: 1.02 }

// ---------- reliefs: strokes [x0, y0, x1, y1, r0, r1] mirrored about the axis
const spiral = (cx, cy, r0, r1, a0, turns, n, w0, w1) => Array.from({ length: n }, (_, i) => { const f = t => { const r = r0 + (r1 - r0) * t, a = a0 + turns * 2 * PI * t; return [cx + r * Math.cos(a), cy + r * Math.sin(a)] }, a = f(i / n), b = f((i + 1) / n), w = t => w0 + (w1 - w0) * t; return [...a, ...b, w(i / n), w((i + 1) / n)] })
const REL = {
  // shield with scrollwork
  arms: { S: [...spiral(.29, .15, .1, .02, 2.6, 1.35, 16, .026, .02), ...spiral(.375, .09, .055, .012, .4, -1.2, 10, .02, .016), ...spiral(.25, .33, .06, .012, -2.4, 1.2, 10, .02, .016), [.12, .06, .27, .035, .02, .028], [.27, .035, .4, .03, .028, .018], [.0, .4, .05, .43, .035, .02], [.05, .43, .1, .4, .02, .016], [.16, .3, .2, .4, .02, .012]], f: (x, y) => { const t = (.345 - y) / .29, w = t < 0 || t > 1 ? -1 : .118 * Math.sqrt(1 - Math.pow(t, 2.6)); const a = Math.abs(x); if (a > w) return 0; return a > w - .018 || t < .06 ? .95 : .55 + (Math.abs(y - .215 + a * .8) < .022 ? .3 : 0) + (Math.hypot(a - .05, y - .285) < .02 || Math.hypot(a, y - .12) < .022 ? .3 : 0) } },
  // two winged beasts back to back with a vase
  beasts: { S: [[.12, .12, .2, .19, .06, .062], [.2, .19, .17, .31, .05, .038], [.17, .31, .12, .355, .04, .036], [.12, .355, .06, .345, .028, .018], [.17, .37, .2, .41, .016, .008], [.12, .12, .07, .03, .032, .024], [.18, .13, .2, .03, .034, .024], [.24, .18, .34, .26, .034, .04], [.34, .26, .43, .22, .04, .014], [.3, .21, .39, .17, .034, .012], [.27, .17, .35, .12, .03, .012], ...spiral(.36, .06, .05, .012, 1.8, -1.2, 10, .02, .014), [0, .02, 0, .06, .05, .02], [0, .06, 0, .13, .02, .05], [0, .13, 0, .2, .05, .03], [0, .2, 0, .24, .055, .05], [.0, .29, .0, .36, .022, .034]] },
  // bold leaf scrolls round a central leaf
  leaf: { S: [...spiral(.21, .19, .13, .02, 3.3, -1.35, 18, .03, .024), ...spiral(.39, .1, .065, .012, 2.8, 1.3, 11, .024, .016), [0, .03, 0, .2, .05, .035], [0, .2, 0, .38, .05, .02], [.03, .1, .09, .2, .03, .016], [.03, .22, .08, .33, .028, .014], [.12, .35, .2, .4, .024, .014], [.3, .27, .36, .33, .028, .014], [.33, .21, .42, .23, .026, .012], [.1, .03, .28, .03, .02, .024]] }
}
const relief = (k, x, y) => { const q = REL[k], a = Math.abs(x); let h = q.f ? q.f(x, y) : 0; for (const s of q.S) { const d = capD(a, y, s); if (d < 1) h = Math.max(h, Math.sqrt(1 - d * d) * (.45 + s[4] * 9)) } return Math.min(1.05, h) }

// ---------- ogee hood: right half from its foot to the tip
const RH = .725, A1 = 52 * PI / 180, HR = [...Array.from({ length: 8 }, (_, i) => { const a = A1 * i / 7; return [RH * Math.cos(a), RH * Math.sin(a)] }), ...Array.from({ length: 9 }, (_, i) => { const t = (i + 1) / 9, u = 1 - t, P = [[RH * Math.cos(A1), RH * Math.sin(A1)], [.29, .695], [.035, .86], [0, 1.16]]; return [0, 1].map(k => u * u * u * P[0][k] + 3 * u * u * t * P[1][k] + 3 * u * t * t * P[2][k] + t * t * t * P[3][k]) })]
// moulding between field and hood: [radius, depth]
const RG = [[.482, -.1], [.49, -.062], [.503, -.043], [.519, -.047], [.529, -.068], [.546, -.071], [.563, -.045], [.573, -.004], [.587, .014], [.604, .014], [.616, -.002], [.622, -.024], [.637, -.024], [.653, .004], [.666, .042], [.695, .05], [.7, 0]]
function draw (g, kind, corb, hi) {
  g.mat = S0; g.bx(-.7, .13, -.02, .7, .3, .03, hi ? .008 : 0, 'w'); g.mat = S1; ring(g, [[-.69, 0], [.69, 0]], SP - .045, hi ? [[.02, -.03], [.045, -.022], [.062, -.004], [.06, .016], [.04, .03], [-.1, .045]] : [[.02, -.03], [.06, 0], [-.1, .045]]); g.mat = S0
  if (hi) g.grid(104, 52, (u, v) => { const x = (u * 2 - 1) * .5, y = v * .5; return [x, SP - .005 + y, -.095 + .06 * relief(kind, x, y)] }, { uvf: (u, v) => [u, v / 2] }); else { g.mat = M.limeXCarv; g.quad([-.5, SP, -.08], [.5, SP, -.08], [.5, SP + .5, -.08], [-.5, SP + .5, -.08], [[0, 0], [1.4, 0], [1.4, .7], [0, .7]]); g.mat = S0 }
  const n = hi ? 34 : 10, Q = hi ? RG : [RG[0], RG[5], RG[8], RG[12], RG[15], RG[16]]; skin(g, n, Q.length - 1, (i, j) => { const [r, d] = Q[j]; if (!i || i === n) return [i ? -r : r, SP - .05, d]; const a = PI * (i - 1) / (n - 2); return [r * Math.cos(a), SP + r * Math.sin(a), d] }, { crease: 42 })
  const up = p => [p[0], SP + p[1]], R = hi ? HR : HR.filter((_, i) => i % 3 === 0 || i === HR.length - 1), L = R.map(p => [-p[0], p[1]]); g.mat = S1
  sweep(g, hi ? [[-.045, 0], [-.043, .056], [-.022, .094], [.012, .108], [.04, .095], [.054, .055], [.055, 0]] : [[-.045, 0], [-.02, .09], [.04, .09], [.055, 0]], [[-RH, SP - .04], ...L.map(up), ...R.slice(0, -1).reverse().map(up), [RH, SP - .04]], 0)
  // ledges at the foot of the hood, with carved corbels or a plain drop below
  for (const s of [-1, 1]) { g.mat = S1; ring(g, s > 0 ? [[.66, 0], [.985, 0], [.985, -.13]] : [[-.985, -.13], [-.985, 0], [-.66, 0]], SP - .03, hi ? [[-.02, -.05], [.03, -.045], [.055, -.025], [.09, -.016], [.108, .004], [.1, .022], [-.1, .06]] : [[-.02, -.05], [.108, 0], [-.1, .06]]); if (corb) { for (const [x, y, z, r, p] of [[.83, -.12, .045, .74, 0], [.83, -.12, .03, .62, s * 1.25], [.83, -.12, .03, .62, -s * 1.25]]) turn(g, M4.mul(look(s * x, SP + y - .02, z, p, r), M4.rz(PI * .92)), () => { g.push(M4.t(-.09, -.03, 0)); bud(g, hi); g.pop() }); g.ellipsoid(s * .83, SP - .13, .03, .062, .08, .05, 7, 5); g.ellipsoid(s * .83, SP - .255, .02, .03, .045, .028, 6, 4) } }
  // crockets
  g.mat = S1; for (const s of [-1, 1]) for (const [x, y, rz, k] of [[.755, .1, -.05, .95], [.61, .49, .3, .98], [.165, .93, .42, .95]]) { turn(g, M4.mul(look(s * x, SP + y, .05, s * PI / 2, k), M4.rz(rz - .45)), () => bud(g, hi)); if (hi) turn(g, M4.mul(look(s * x, SP + y - .02, .075, s * .75, k * .72), M4.rz(rz - .4)), () => bud(g, hi)) }
  // stem and two tiers of leaves
  g.mat = S0; const seg = hi ? 8 : 5; g.push(M4.t(0, SP, .02)); g.lathe([[.1, 1.06], [.088, 1.2], [.07, 1.36], [.075, 1.5], [.06, 1.62], [.045, 1.76], [.05, 1.94], [.055, 2.02], [.036, 2.09], [.028, 2.2]], seg, { crease: 50 }); g.mat = S1; g.lathe([[.028, 2.2], [.052, 2.26], [.058, 2.33], [.04, 2.38], [.025, 2.42], [0, 2.46]], seg, { crease: 50 }); g.pop()
  for (const [y, a, b] of [[1.45, .88, .7], [1.94, .58, .48]]) { for (const s of [-1, 1]) turn(g, M4.mul(look(s * .04, SP + y, .035, s * PI / 2, a), M4.rz(-.3)), () => bud(g, hi)); turn(g, look(0, SP + y - .01, .05, 0, b), () => bud(g, hi)) }
}
export const lunette = (H, w, kind = 'leaf', corb = 0) => { const k = w / LUN.w, key = `lun|${w.toFixed(2)}|${kind}|${corb}`, mk = (n, hi, o) => H.lib.get(n, g => { g.push(M4.s(k)); draw(g, kind, corb, hi); g.pop(); return { foot: null, ...o } }), lo = mk(key + '|lo', false, {}); return mk(key, true, { lod: [lo, 40] }) }
export { STONES }
// small blocks at the feet of the moulded frame
export const stops = (g, F, op) => { g.push(F); g.mat = M.limeXP; for (const s of [-1, 1]) { const x = s * (op.w / 2 + .08); g.bx(x - .088, op.y0, -.02, x + .088, op.y0 + .2, .074, .012); g.bx(x - .074, op.y0 + .19, -.02, x + .074, op.y0 + .25, .064, .02) } g.pop() }
// semicircular recess in the outside wall behind the relief
export function recess (H, op) {
  const k = [0, 1].find(i => op.side[i] && op.side[i].f.owner.shell); if (k === undefined) return; const S = op.side[k], f = S.f, k1 = op.w / LUN.w, r = LUN.hole * k1, y0 = op.y1 + (SP - .03) * k1, sm = (S.s0 + S.s1) / 2, B = Array.from({ length: 21 }, (_, i) => sm - r * Math.cos(PI * i / 20))
  f.addHole({ s0: B[0], s1: B[20], br: B, bot: () => y0, top: s => y0 + .03 * k1 + Math.sqrt(Math.max(0, r * r - (s - sm) ** 2)) })
}

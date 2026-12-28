// r_ext.js : the outside of the house. walls, dormers, roofs, towers, arcades
import { V, M4, at } from '../kit/geo.js'
import { M } from '../kit/mats.js'
import * as A from '../kit/arch.js'
import { X, Z, PX, PZ } from '../kit/arch.js'
import { pf, PR } from '../kit/finish.js'
import * as ST from '../kit/stone.js'
import * as E from '../kit/ext.js'
import * as SC from '../kit/sculpt.js'
import { FLATS } from '../plan/roofs.js'
import * as DS from './dormset.js'
import * as CH from './chims.js'
import { CARVED, cross } from './r_tower.js'
import * as LN from './lunette.js'
import { SQ } from './r_porch.js'
import { BAY } from './r_wgfront.js'

export default H => DS.plan(H)

const base = e => e.n[1] > .9 || e.n[0] < -.9, west = e => e.y0 < -7, tower = e => e.y1 > 15, main = e => e.y1 < 15
const W = {
  x_sw: { rockTo: -.3, strings: [[.672, .16, .12, base, 'stringG'], [.03, .05, .03, base], [7.42, .2, .13], [9.2, .16, .1], [14.06, .14, .08, tower]], corn: [[13.07, .5, .42, main], [14.99, .56, .46, tower]], plinth: [-.95, .75, .25] },
  x_denE: { corn: [14.99, .56, .46] },
  x_galE: { corn: [11.25, .5, .45] }, // string courses of the gallery front and of the loggia's arm: r_loggia.js
  x_galArm: {},
  x_galW: { corn: [11.25, .5, .45], strings: [[7.42, .16, .1]] },
  x_logW: { rockTo: -.3, strings: [[5.6, .2, .14], [7.38, .2, .14]] },
  x_stT: { plinth: [-.95, 1.57] }, // piers, windows, balustrades and cornice: r_front.js
  x_hut: { corn: [22.5, .2, .14] }, x_hut2: { corn: [22.45, .2, .14] },
  x_lift: { plinth: [-.95, .75] }, // courses and cornice: r_turret.js
  x_ent: { strings: [[7.57, .16, .1, e => e.n[1] < .5], [16.62, .22, .15]] }, // base, cornice and parapet: r_tower.js
  x_wgE: {}, x_nook: { plinth: [-.95, .3, .1] }, // courses, windows, corbels: r_wgfront.js
  x_bill: { plinth: [-.95, .93, .28, 'b'], strings: [[7.52, .2, .13], [.7, .16, .12, e => e.n[1] > .9 || e.n[0] < -.9, 'stringG']], corn: [12.5, .5, .42] },
  x_bach: { plinth: [-1.5, 1.52, .205, 'b', -4], strings: [[.7, .16, .12, e => (e.n[1] > .9 && e.y1 < 6) || (e.n[0] < -.9 && e.a[0] > X(941)), 'stringG']], corn: [[8.37, .48, .4, e => e.y1 > 9], [4.57, .48, .4, e => e.y1 < 6]] },
  x_link: { strings: [[5.6, .2, .14]] }, x_scorr: { wall: 'limeX', strings: [[4.84, .16, .1]] },
  x_stNE: { wall: 'limeX', corn: [16.93, .36, .2] }, x_stNW: { wall: 'limeX', corn: [16.93, .36, .2] },
  x_north: { rockTo: -.3, strings: [[4.9, .16, .1, west]], corn: [8.37, .48, .4] },
  x_brk: { rockTo: -.3, corn: [16.71, .54, .46] }, x_salW: { rockTo: -.3, corn: [13.5, .5, .42] }, x_mus: { rockTo: -.7, strings: [[-.55, .26, .15, west]], corn: [[16.71, .54, .46, e => e.y1 > 16]] }, x_musL: { corn: [12.72, .5, .42] },
  x_hallN: { corn: [12.45, .52, .42], strings: [[7.42, .16, .1]] }, x_bqS: { corn: [12.45, .55, .5, e => e.y1 < 13.2] }, x_bqN: { wall: 'limeXO', corn: [12.02, .5, .44, e => e.y1 < 13] }, x_bachU: { corn: [8.37, .48, .4] }
}
const HOOD = {}, TYMP = { lgW0: 'beasts', dW1: 'leaf', dW2: 'arms', dS: 'beasts', dSW: 'leaf', dSE: 'arms', lE1: 'arms', lE2: 'beasts', lN2: 'leaf' }
const ARCHB = new Set()
// tower of the Breakfast Room: depressed arches outside, flat heads inside (photographs ext 258 and 291)
const OARCH = { brW: { head: ['oval', 1.04] }, brSW: { head: ['oval', .9] }, brNW: { head: ['oval', .9] } }
// two windows of neighbouring rooms that are one double window outside: the pantries in the basement, the two small rooms under the dormer of the north wing (photograph ext 291)
const PAIRS = [['pnW2', 'spW'], ['mvb_W', 'mvc_W']]
const OUTER = new Set('cl_S ty_S l15_S'.split(' '))

export function cuts (H) {
  for (const id in TYMP) { const op = H.ops.get(id); if (op) LN.recess(H, op) }
  // arcades first: they cut the walls between their arches
  E.arcade(H, ['lgW1', 'lgW2', 'lgW3', 'lgW4', 'lgW5', 'lgW6'], { zone: 'ext', ped: .95, floor: 0, keep: [1, 3] })
  // the arches stand in pairs round one free column; half columns against the piers (ext 139)
  for (const id of ['lgW1', 'lgW2', 'lgW3', 'lgW4', 'lgW5', 'lgW6']) { const op = H.ops.get(id); if (!op || !op.side[0] || !op.side[1]) continue; const k = op.side[0].f.owner.shell ? 0 : 1, F = op.frame(k, op.side[k].dep ? .55 : .5); for (const s of [-1, 1]) { const near = [op.nextTo].some(o => o && ((o.c[0] - op.c[0]) * F[0] + (o.c[1] - op.c[1]) * F[2]) * s > 0); if (!near) H.put(H.zones.get('ext'), E.column(H, .25, op.spring - op.y0, .95, {}), M4.mul(F, M4.t(s * (op.w / 2 + .03), op.y0, 0)), ST.STONE(), { solid: false }) } }
  for (const id of ['lgW1', 'lgW2', 'lgW3', 'lgW4', 'lgW5', 'lgW6']) { const op = H.ops.get(id), n = op && op.nextTo; if (!n) continue; const c = op.c[0], m = (c + n.c[0]) / 2; op.wide = c < n.c[0] ? [c - op.w / 2, m] : [m, c + op.w / 2] } /* the opening one looks through reaches to the middle of the free column */
  E.arcadeFloor(H, ['lgW1', 'lgW2', 'lgW3', 'lgW4', 'lgW5', 'lgW6'], 0, { walk: false })
  for (const id of ['lgW1', 'lgW2', 'lgW3', 'lgW4', 'lgW5', 'lgW6']) (H.opStyle = H.opStyle || {})[id] = { custom: E.archReveal }
}
export function features (H) {
  if (!H.want('ext')) return
  const ez = H.zones.get('ext'), rz = H.zone('roof', { ext: true, name: 'Roofs' }); rz.roof = true; const sl = ST.STONE()
  const holes = DS.place(H, ez, rz)
  // walls
  for (const r of H.rooms.values()) if (r.shell && !r.id.startsWith('x_d_')) { const T = W[r.id] || {}, G = PAIRS.map(q => q.map(id => H.ops.get(id))).filter(q => q.every(p => p && p.side.some(z => z && z.f.owner === r)) && q[0].y1 > 8); E.wall(r, G.length ? { ...T, gaps: G } : T) }
  // window and arch surrounds
  for (const op of H.ops.values()) {
    const k = op.side[0] && op.side[0].f.owner.shell ? 0 : op.side[1] && op.side[1].f.owner.shell ? 1 : -1; if (k < 0 || op.dormer || op.kind === 'door' || CARVED.has(op.id)) continue; const b = op.side[k].f.owner.id, base = op.y1 < 0
    if (SQ[op.id] || BAY[op.id] || /^(fl|wW|nk|po[SNE])|^(bw_E|l15_E|swp_W|st_sl)$/.test(op.id)) continue; if (op.id === 'p2_a') { E.surround(H, op, { arch: .2, d: .05, y0: op.y0, sill: false }); continue } if (/^lg/.test(op.id) && op.id !== 'lgW0') { E.surround(H, op, { arch: .3, d: .1, y0: op.spring - .02, sill: false }); continue }
    { const q = PAIRS.find(q => q.includes(op.id)); if (q) { if (q[0] === op.id) E.pairAround(H, op, H.ops.get(q[1]), { w: .16, d: .05 }); continue } }
    if (base) { E.surround(H, op, { w: .16, d: .05 }); continue }
    if (OARCH[op.id]) { E.outArch(H, op, OARCH[op.id]); continue }
    if (/^lE[12]$/.test(op.id)) E.surround(H, op, { w: .165, d: .055, sill: false }); else E.surround(H, op, { arch: ARCHB.has(op.id) ? (op.w > 3 ? .36 : .28) : 0, d: ARCHB.has(op.id) ? .1 : undefined, hood: op.id in HOOD, fin: HOOD[op.id], sill: !/^h2_E[12]$/.test(op.id) })
    if (TYMP[op.id]) { H.put(ez, LN.lunette(H, op.w, TYMP[op.id], /^l[EN]/.test(op.id) ? 1 : 0), M4.mul(op.frame(k, 0), M4.t(0, op.y1, 0)), LN.STONES, { solid: false }); LN.stops(ez.g, op.frame(k, 0), op) }
  }
  // roofs
  E.buildRoofs(H, rz, holes); E.ridges(H, rz); CH.chimneys(H, rz)
  // stone gables: one over the pair of big windows on each side of the banquet hall (the south one after photographs, the north one as its twin), a plain one with a chimney at the end of the north wing
  const beast = SC.sculpt(H, 'beast', SC.beastSit, [-.4, -.05, -.45], [.4, 1.15, .45], .055, { foot: null }), grey = [[M.limeXP, 0xd8d2c8]]
  for (const [px, a, b, yf, mat] of [[738.6, 240.9, 323.9, 6.3, 'limeXO'], [869, 323.9, 240.9, 4.92, 'limeXO']]) { const o = { a: [px, a], b: [px, b], yf, ye: 13.47, ya: 19.7, z0: -.7, z1: .14, yb: 12.4, mat, arch: { w: 6.9, sp: 10.15 }, cope: { over: .18, h: .2 }, knee: .9, ky: 14.2 }; E.gable(H, ez, o); const { L, F } = E.gableF(o), c = L / 2, on = (h, x, y, z, s = 1, k = sl) => H.put(ez, h, M4.mul(F, M4.mul(M4.t(x, y, z), M4.s(s, s, s))), k, { solid: false })
    // finial with two tiers of leaves, dark from the weather (photograph 061)
    { const G = ez.g, dk = [[M.limeXP, 0x9c9996]]; G.chart = -1; G.push(M4.mul(F, M4.t(c, 19.86, -.18))); G.mat = M.limeXP; G.tint = 0xb8b4ac; G.push(M4.ry(Math.PI / 4)); G.lathe([[.5, -.2], [.46, .1], [.34, .22], [.2, .34]], 4, { crease: 10 }); G.pop(); G.tint = 0x9c9996; G.lathe([[.18, .3], [.27, .36], [.28, .44], [.17, .52], [.13, .7], [.12, 1.3], [.1, 1.5], [.085, 2.16], [.15, 2.25], [.175, 2.36], [.13, 2.48], [.05, 2.56], [0, 2.6]], 8, { crease: 40 }); G.tint = 0xffffff; G.pop(); on(cross(H), c, 20.97, -.18, 2.15, dk); on(cross(H), c, 21.72, -.18, 1.5, dk) }
    on(ST.hood(H, 7.5, 3.86, { fin: 1.7 }), c, 10.15, .14); for (const s of [-1, 1]) { on(ST.bracket(H, .34, .5, .4), c + s * 3.86, 10.1, .12); on(beast, c + s * 3.86, 10.12, .34, .62, grey); on(ST.bracket(H, .5, .5, .5), c + s * (L / 2 - .42), 13.98, .16); on(beast, c + s * (L / 2 - .42), 14.02, .5, .95, grey) } }
  E.gable(H, ez, { a: [999, 181.2], b: [999, 103.4], yf: 8.88, ye: 9.75, ya: 17.0, z0: -.87, z1: 0, yb: 8.7, cope: { over: .14, h: .22 }, knee: .7 })
  // walls that close the steps between the low middle of the north slope and the gutters beside the stair towers
  for (const [py, s] of [[228.4, 1], [336.4, -1]]) { const g = rz.g, P = [[853.9, 16], [871, 12.75], [871, 16.62], [853.9, 16.62]]; g.mat = M.limeXO; g.chart = g.newChart(2, 3.4, 1); g.poly(P.map(([x, y]) => [X(x), y]), null, (a, b) => [a, b, Z(py) + s * .03], [0, 0, s], { u0: X(853.9), v0: 12.75 }); g.chart = -1
    const a = s > 0 ? 181 : 337, b = s > 0 ? 227.8 : 387; g.mat = M.limeX; g.bx(X(861.4), 15.6, Z(a), X(868.6), 16.62, Z(b), 0, 'b'); g.mat = M.limeXP; g.bx(X(860.8), 16.62, Z(a), X(869.6), 16.8, Z(b), .03) }
  for (const f of FLATS) if (f.p) E.flat(rz.g, f.p, f.y, f.to, 'lead', { hole: f.hole })
  // the terrace on the library loggia: its parapet seen from the terrace; the loft in the taller block of the link, into which the last closet window looks
  { let g = rz.g; const q = (m, t, ...p) => { g.mat = M[m]; g.tint = t; g.chart = -1; g.quadS(...p, .9); g.tint = 0xffffff }
    { const xa = X(212.5), xb = X(464.2), z0 = Z(180.6), z1 = z0 + .3, y = 7.46, d = 6.62; q('limeXP', 0xb0aa9e, [xa, y, z1], [xb, y, z1], [xb, y, z0], [xa, y, z0]); q('limeX', 0xffffff, [xa, d, z1], [xb, d, z1], [xb, y, z1], [xa, y, z1]) }
    g = ez.g /* what stands inside a roof is cut out of the roofs' own mesh */
    { const xa = X(1044.7), xb = X(1083.6), z0 = Z(383.4), z1 = Z(436.4), a = 4.98, b = 8.6; q('pine', 0x9a8a74, [xa, a, z1], [xb, a, z1], [xb, a, z0], [xa, a, z0]); q('plaster', 0xcfc6b2, [xb, a, z0], [xb, a, z1], [xb, b, z1], [xb, b, z0]); q('plaster', 0xcfc6b2, [xb, a, z1], [xa, a, z1], [xa, b, z1], [xb, b, z1]); q('plaster', 0xcfc6b2, [xa, a, z0], [xb, a, z0], [xb, b, z0], [xa, b, z0]); q('plaster', 0xcfc6b2, [xa, b, z0], [xb, b, z0], [xb, b, z1], [xa, b, z1]) } }
  { const W = (id, y, ...p) => rz.walk.push({ poly: p.map(q => [X(q[0]), Z(q[1])]), y, holes: [], id }); W('loggiadeck', 6.62, [217.5, 185.6], [465.8, 185.6], [465.8, 233.2], [217.5, 233.2]); W('deckA', 20.0, [398.2, 303.6], [499.2, 303.6], [499.2, 323.6], [463.6, 323.6], [463.6, 331], [447.2, 331], [447.2, 326.4], [398.2, 326.4]); W('deckB', 20.2, [447, 331], [463.6, 331], [463.6, 339.4], [493.5, 339.4], [493.5, 408.6], [447, 408.6]) }
}

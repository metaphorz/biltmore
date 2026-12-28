// r2_damask.js : the Damask Room after photographs int 155 to 159 and 366. Imported by r2_south.js: damask (= more), damaskFire (= fires.damask), damaskStyle (= style of the room)
import * as K from '../kit/all.js'
import * as DS from '../kit/damaskset.js'
const { M, M4, stage, bez, TAU } = K, WT = 0xffffff, S0 = 0xff00, S1 = 0xff01, FILM = !!process.env.FILM
const MA = [M.mahog, 0xffe0d4], TR = ['sage', 0x9fa9a3], BRS = [M.brass, WT], GLD = [M.gold, WT]
const CW = .561, CP = .200, pc = (H, n, m, o) => { const p = K.pic(H, n, m, o); return p ? p.mat : M.damask }
const cloth = H => [pc(H, 'dam_paisley', 'silk', { rep: 1 }), WT], flame = (H, t = 0xc8d4cc) => [pc(H, 'flame_in', 'mahog', { rep: 1 }), t]
// ---------- chimneypiece
function damOver (H, r, f) { H.put(r.z, DS.damMantel(H), f.F, [[M.marbleW, WT], [M.marbleY, WT], [M.gold, 0xf4e0b8], [M.marbleW, 0x93a49c], BRS], { solid: false }) }
export const damaskFire = [{ at: [115, 236.9], bw: 2.6, bd: .3, w: 1.20, h: .86, st: 'none', own: 1, jw: .235, d: .145, sh: 1.456, fire: 0, hearth: [1.94, .52, ['marbleW', 0x93a49c], .012], over: damOver }]
export const damaskStyle = { wall: 'crimdam', base: { h: .32, d: .045, mat: TR }, corn: { h: .50, d: .46, mat: ['greenB', 0xf6ecd8] }, ceil: { mat: ['ceil', 0xfaf2e6] }, case: { w: .15, d: .05, mat: TR, gap: 0 }, win: { wood: TR, stone: TR, fw: .055, bars: [1, 1] }, reveal: TR, jamb: TR, door: { style: 'p2', mat: ['oakW', WT] } }
// ---------- curtains: one to each window, drawn to the left under a flat pelmet with a cream and green fringe, a striped sash round it. The builder of decor.js draws them; here the cloth becomes the room's own damask and the trimmings are exchanged
const CRM = 0xe6d8ac, GRN = 0x5c6c44
const fringe = (g, P, h, y, w = .017) => { let d = 0, k = 0; const L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][2] - P[i - 1][2])); const T = L[L.length - 1], at = s => { let i = 1; while (i < P.length - 1 && L[i] < s) i++; const t = Math.min(1, Math.max(0, (s - L[i - 1]) / (L[i] - L[i - 1] || 1))); return P[i].map((v, j) => P[i - 1][j] + (v - P[i - 1][j]) * t) }; g.mat = S1
  for (; d < T; d += w, k++) { const a = at(d + w * .06), b = at(Math.min(T, d + w * .94)), l = h * (.96 + .05 * Math.sin(k * 2.1)); g.tint = k % 2 ? GRN : CRM; g.quad([a[0], a[1] - l, a[2]], [b[0], b[1] - l, b[2]], [b[0], b[1] + .002, b[2]], [a[0], a[1] + .002, a[2]]) } g.tint = CRM; g.tube(P.map(p => [p[0], p[1] + .005, p[2]]), .0068, FILM ? 8 : 4, {}); g.tint = WT }
export const dressed = H => { const L = Object.create(H.lib), C = cloth(H), P = Object.create(H); let skip = false
  // the right-hand curtain is not wanted: a scrap that is never placed stands in for its mesh
  L.get = (key, f) => key.startsWith('curt|') && key.split('|')[5] === '1' ? H.lib.get('damnone', g => { g.mat = S0; g.quad([0, 0, 0], [.001, 0, 0], [.001, .001, 0], [0, .001, 0]); return { foot: null } }) : H.lib.get('damcur|' + key, g => { const R = f(g), kind = key.split('|')[0]; if (kind === 'cband2') { const { w } = JSON.parse(key.slice(key.indexOf('{'))), a = w / 2 + .014, b = .078, n = FILM ? 96 : 32, ring = y => Array.from({ length: n + 1 }, (_, i) => { const t = Math.PI + TAU * i / n; return [a * Math.cos(t), y - .26 * a * Math.cos(t), -b * Math.sin(t) - .008] }); g.nv = 0; g.ni = 0; g.mat = S1; const A = ring(.030), B = ring(-.002); g.tint = CRM; const sash = o => (u, v) => { const t = Math.PI + TAU * u, k = 1 + o; return [a * k * Math.cos(t), -.002 + .032 * v - .26 * a * Math.cos(t), -b * k * Math.sin(t) - .008] }; g.grid(n, 1, sash(0), { inv: false }); for (const v of [.30, .70]) { g.tint = GRN; g.tube(Array.from({ length: n + 1 }, (_, i) => sash(.004)(i / n, v)), .0030, FILM ? 6 : 4, {}) } g.tint = CRM; g.tube(A, .004, 5, {}); fringe(g, B, .044, 0, .021) }
    else { for (let i = 0; i < g.nv; i++) if (g.M[i] === S0) { const u = g.T[i * 2], v = g.T[i * 2 + 1]; g.T[i * 2] = v / CW; g.T[i * 2 + 1] = u / CP } if (kind === 'val') { const q = JSON.parse(key.slice(key.indexOf('{'))), n = 12, d = q.d + .006, y = -q.h, X = q.w / 2 + .003, Q = []; for (let i = 0; i <= 2; i++) Q.push([-X, y, d * i / 2]); for (let i = 1; i <= n; i++) Q.push([-X + 2 * X * i / n, y, d]); for (let i = 1; i <= 2; i++) Q.push([X, y, d * (1 - i / 2)]); fringe(g, Q, .040, y) } } return R })
  Object.defineProperty(P, 'lib', { value: L }); P.put = (z, h, m, s, o) => { const k = H.lib.list[h].key.split('|'); if (k[0] === 'damnone') { skip = true; return P } if (k[1] === 'curt') skip = false; else if (k[1] === 'cband2') { if (skip) return P; s = [[M.silk, WT], [M.silk, WT]] } H.put(z, h, m, k[1] === 'curt' ? [C] : k[1] === 'val' ? [C, [M.silk, WT]] : s, o); return P }; return P }
// ---------- the room
export function damask (H, r) {
  const q = stage(H, r), C = cloth(H), FL = flame(H), pr = n => [pc(H, n, 'canvasG'), WT], fl = { solid: false }
  K.dressAll(dressed(H), r, { cloth: ['paisley', WT], trim: ['silk', WT], val: 'flat', vh: .46, vtrim: 0, up: .42, w: .24, cover: .92, tie: .60, blind: .5, btint: 0xf6ecd4, off: .09 })
  q.rug(100, 205, 3.0, 4.2, 'rug_bokhara', 90); q.rug(130, 222, 1.3, 2.1, 'rug_caucas', 0)
  // bed between two night tables, two prints over it
  q.wall(DS.damBed(H), 143.5, 207.5, [MA, FL, C], 0, 0, { solid: true })
  for (const [py, x] of [[196.6, .02], [218.2, -.02]]) { const F = q.wall(DS.damNight(H), 143.5, py, [MA, FL, BRS], 0, .02, { solid: true }); q.on(F, DS.damLamp(H), x, .80, .150, [BRS, [M.shade, 0xd8b496], [M.silver, 0xf4ece4]]); q.on(F, DS.damBooks(H), x + .02, .80, .335, []) }
  for (const [x, n] of [[-.21, 'mez13'], [.44, 'mez14']]) q.wall(DS.damPrint(H, .53, .83, .33, .53, .02, .78), 143.8, 207.5 + x / .1072, [[M.ebony, WT], pr(n), GLD], 2.575, .004, fl)
  // chest of drawers with its glass
  { const F = q.wall(DS.damChest(H), 128.8, 181, [MA, FL, BRS], 0, .03, { solid: true }); q.on(F, DS.damGlass(H), 0, .950, .02, [MA, [M.mirror, WT], BRS]); q.on(F, DS.damToilet(H), 0, .951, .02, [MA, BRS, [M.glassW, WT], [pc(H, 'mez16', 'canvasG'), 0xe8c8a0]]) }
  q.put(DS.damChaise(H), 104.5, 217.4, 262, [MA, C, BRS, C])
  // framed prints on their wires: over the mantelpiece, two ladies over the secretaire, one gentleman over the washstand
  const wire = (yc, b) => +(3.79 - yc - b / 2).toFixed(2), prt = (px, py, yc, a, b, c, e, n) => q.wall(DS.damPrint(H, a, b, c, e, .02, wire(yc, b)), px, py, [[M.ebony, WT], pr(n), GLD], yc, .004, fl)
  prt(115, 233.6, 2.06, 1.14, .86, .815, .58, 'dam_market'); prt(97.3, 180.4, 1.99, .50, .78, .334, .56, 'mez3'); prt(102.9, 180.4, 1.99, .50, .78, .347, .56, 'mez17'); prt(95.6, 236.6, 2.02, .52, .74, .361, .48, 'mez4')
  for (const [px, py] of [[91.6, 180.4], [90.0, 236.6], [143.6, 197.0], [143.6, 217.6]]) q.wall(DS.damSconce(H), px, py, [BRS, [M.glassF, 0xffeed0]], 2.04, .004, fl)
  // breakfast table in the bay with two chairs, folding screen, cheval glass
  { const t = q.put(DS.damTable(H), 85.0, 205.4, 90, [MA, FL, BRS]); q.on(t, K.teaset(H), -.16, .736, .06, [[M.silver, WT], [M.porc, 0xf4ecdc]]); q.on(t, K.vase(H, { k: 'beak', h: .24 }), .27, .736, -.10, [[M.glassF, WT]]); q.on(t, K.bouquet(H, { h: .34, n: 22, c: [0x90182c, 0xa82a38, 0x6c1424], seed: 5 }), .27, .955, -.10) }
  for (const [x, y, d] of [[85.4, 195.6, 4], [84.8, 215.4, 184]]) q.put(DS.damChair(H), x, y, d, [MA, [M.leather, 0x4a403c]])
  q.put(DS.damScreen(H), 77.9, 197.4, 90, [[M.leather, 0x6a4a34], BRS]); q.put(DS.damCheval(H), 80.6, 221.4, 55, [MA, [M.mirror, WT], BRS])
  // secretaire on the west wall, washstand and a small pine on its stand beside the chimney breast
  { const F = q.wall(DS.damDesk(H), 100, 181, [MA, FL, BRS], 0, .03, { solid: true }), V = DS.damBeaker(H); for (const x of [-.24, .30]) q.on(F, V, x, 1.191, .22, [[M.porc, 0xf4e6b8], GLD]); q.on(F, DS.damTazza(H), .03, 1.191, .24, [[M.bronze, WT]]) }
  q.wall(DS.damWash(H), 95.6, 235.6, [MA, FL, [M.marbleW, WT], [M.porc, WT], GLD], 0, .02, { solid: true }); q.put(DS.damStand(H), 103.4, 231.6, 0, [[M.walnutL, WT]]); q.pot(103.4, 231.6, 'norfolk', { y: .62, r: .125, h: .17, pm: 'brass', ph: .62, l: .32, seed: 2 })
  q.pot(85.2, 226.8, 'palm', { ph: .8, l: .62, n: 13, seed: 3, pm: 'brass', r: .2, h: .3 }); q.pot(129.4, 233.6, 'fern', { r: .17, h: .28, seed: 4, pm: 'brass' })
  // the doors of this room have one tall and one low panel (155, 158); read later, when the openings are finished
  const S = H.opStyle ||= {}; for (const i of ['da_ba', 'da_pa']) S[i] = { ...S[i], style: 'p2', jamb: TR, lining: 1 }; S.da_cl = { ...S.da_cl, jamb: TR, lining: 1 }
}

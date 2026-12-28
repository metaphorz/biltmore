// fit.js : windows, door leaves, fireplaces' common parts, curtains, picture frames
import { Geo, V, M4, TAU, at, arc, scroll } from './geo.js'
import { M, MATS } from './mats.js'
import * as A from './arch.js'
import { tape } from './tape.js'

const rectProf = (w, d) => [[0, 0], [0, d], [w, d], [w, 0], [0, 0]]
// one half (z > 0 outside, z < 0 inside) of a glazed French-window leaf; hinge at x = 0
export const frLeaf = (H, w, h, half, mat, tint) => H.lib.get(['frleaf', w.toFixed(2), h.toFixed(2), half, mat, tint.toString(16)].join('|'), g => { const s = Math.min(.085, w * .13), z0 = half > 0 ? 0 : -.026, z1 = half > 0 ? .024 : 0, b = .24, t = .09, mid = .92; g.mat = M[mat]; g.tint = tint
  g.bx(0, .004, z0, s, h, z1, .003); g.bx(w - s, .004, z0, w, h, z1, .003); g.bx(s, .004, z0, w - s, b, z1, .003); g.bx(s, h - t, z0, w - s, h, z1, .003); if (h > 1.9) g.bx(s, mid - .02, z0 * .7, w - s, mid + .02, z1 * .7, .003); g.bx(s + .04, .05, half > 0 ? z1 - .002 : z0 - .008, w - s - .04, b - .05, half > 0 ? z1 + .008 : z0 + .002, .003)
  if (half > 0) { g.mat = M.glassW; g.tint = 0xffffff; g.quad([s, b, -.002], [w - s, b, -.002], [w - s, h - t, -.002], [s, h - t, -.002]) } g.mat = M.brass; g.tint = 0xffffff; const zz = half > 0 ? z1 : z0, d = half; g.bx(w - s * .5 - .018, .98, Math.min(zz, zz + d * .006), w - s * .5 + .018, 1.16, Math.max(zz, zz + d * .006), .002); g.tube([[w - s * .5, 1.08, zz], [w - s * .5, 1.08, zz + d * .045], [w - s * .5 - .1, 1.075, zz + d * .05]], .009, 6, { caps: true })
  return { foot: null } })
// window unit. spec: cols, rows (transom heights above sill), mull, set (m from outer face to stone face), stone mat, wood mat+tint, glass mat, frame width
export function windowUnit (H, op, s = {}) {
  const out = op.side[0] && op.side[0].f.owner.shell ? 0 : op.side[1] && op.side[1].f.owner.shell ? 1 : -1
  if (!op.side[0] || !op.side[1]) return
  const k = out < 0 ? 0 : out, dep = V.len(V.sub(op.P(0, 0, 0), op.P(1, 0, 0))), set = Math.min(s.set ?? .22, dep * .6), g = (s.zone || op.side[k].f.owner.z).g, F = op.frame(k, set), w = op.w / 2, stone = s.stone ?? M.limeXP, wood = s.wood ?? M.oakDk, wt = s.wt ?? 0xffffff
  const cols = s.cols ?? 2, rows = s.rows || [], mu = s.mull ?? .13, md = s.md ?? .17, y0 = op.y0, flipT = V.dot([F[0], F[1], F[2]], [op.tv[0], 0, op.tv[1]]) < 0 ? -1 : 1, top = t => op.topT(t * flipT)
  const xs = [-w]; for (let i = 1; i < cols; i++) xs.push(-w + 2 * w * (s.colf ? s.colf[i - 1] : i / cols)); xs.push(w)
  const ys = [y0, ...rows.map(r => y0 + r)], T = op.hd.T
  const g2 = s.gIn && s.gIn !== g ? s.gIn : g, stI = s.stoneIn ?? stone, wdI = s.woodIn ?? wood, wI = s.wtIn ?? wt, IN = s.gIn !== null, sI = s.stIn ?? 0xffffff, zi = -md, back = [0, 0, -1]; g.push(F); if (g2 !== g) g2.push(F); const sv2 = [g2.mat, g2.tint, g2.chart]; if (g2 !== g) g2.chart = -1
  if (mu > 0) {
    const pf = d => { const c = .03, m = mu / 2; return [[-m, -d], [-m, -c], [-m + c, 0], [m - c, 0], [m, -c], [m, -d]] }
    g.mat = stone; g.tint = 0xffffff
    for (let i = 1; i < xs.length - 1; i++) A.beam(g, [xs[i], y0, 0], [xs[i], top(xs[i]), 0], mu, md, stone, { prof: pf(md * .5), up: [0, 0, 1], step: .6, uvr: false }); if (IN) for (let i = 1; i < xs.length - 1; i++) A.beam(g2, [xs[i], y0, zi], [xs[i], top(xs[i]), zi], mu, md, stI, { prof: pf(md * .5), up: back, step: .6, uvr: false, tint: sI })
    for (const y of ys.slice(1)) { if (y > op.spring + op.hd.rise - .1) continue; let a = -w, b = w; if (y > op.spring && op.hd.rise) { for (const t of T) { if (top(t) >= y) { a = t; break } } b = -a } A.beam(g, [a, y, 0], [b, y, 0], mu, md, stone, { prof: pf(md * .5), up: [0, 0, 1], step: .6, uvr: false }); if (IN) A.beam(g2, [a, y, zi], [b, y, zi], mu, md, stI, { prof: pf(md * .5), up: back, step: .6, uvr: false, tint: sI }) }
  }
  // lights
  const fw = s.fw ?? .05, gl = s.glass ?? M.glassW, zf = -md * .45, yb = [...ys, null], m2 = mu / 2
  const isDoor = i => Array.isArray(s.french) ? s.french.includes(i) : cols < 3 || i === (cols - 1) / 2
  if (Array.isArray(s.french) && rows.length) { const z = op.side[1 - k].f.owner.z; for (let i = 0; i < cols; i++) if (!isDoor(i)) z.block.push({ c: [[xs[i] - (i ? m2 : 0), zf - .06], [xs[i + 1] + (i < cols - 1 ? m2 : 0), zf - .06], [xs[i + 1] + (i < cols - 1 ? m2 : 0), zf + .06], [xs[i] - (i ? m2 : 0), zf + .06]].map(p => { const q = M4.p(F, p[0], 0, p[1]); return [q[0], q[2]] }), y0, y1: y0 + rows[0] }) } else if (s.french && rows.length) { const z = op.side[1 - k].f.owner.z, bk = (a, b) => z.block.push({ c: [[a, zf - .06], [b, zf - .06], [b, zf + .06], [a, zf + .06]].map(p => { const q = M4.p(F, p[0], 0, p[1]); return [q[0], q[2]] }), y0, y1: y0 + rows[0] }); if (cols < 3) for (let i = 1; i < cols; i++) bk(xs[i] - m2, xs[i] + m2); else { const i = (cols - 1) / 2; bk(-w, xs[i] + m2); bk(xs[i + 1] - m2, w) } }
  for (let i = 0; i < xs.length - 1; i++) for (let j = 0; j < ys.length; j++) {
    const a = xs[i] + (i ? m2 : 0), b = xs[i + 1] - (i < xs.length - 2 ? m2 : 0), lo = ys[j] + (j ? m2 : 0), hi = j < ys.length - 1 ? ys[j + 1] - m2 : 1e9
    const tt = [a, ...T.map(t => t * flipT).filter(t => t > a + .02 && t < b - .02).sort((p, q) => p - q), b], tp = tt.map(t => [t, Math.min(hi, top(Math.max(-w, Math.min(w, t))))]).filter(p => p[1] > lo + .01); if (tp.length < 2) continue
    if (s.french && j === 0 && rows.length && isDoor(i)) { // this light is a glazed door in two halves: one belongs to the outside, one to the room
      const lw = b - a - .008, lh = hi - lo - .008, R0 = i > 0 && i === cols - 1, m = R0 ? M4.mul(M4.mul(F, M4.t(b - .004, lo + .002, zf)), M4.s(-1, 1, 1)) : M4.mul(F, M4.t(a + .004, lo + .002, zf)), zo = op.side[k].f.owner.z, zn = op.side[1 - k].f.owner.z, grp = op.id + ':' + i
      for (const [half, z, mt, ti] of [[1, zo, wood, wt], [-1, zn, wdI, wI]]) H.doors.push({ h: frLeaf(H, lw, lh, half, MATS[mt].name, ti), zone: z.id, op: op.id, m, max: -1.5, open: 0, slots: [], jib: false, win: true, grp, name: 'French window' }); continue }
    let poly = [[tp[0][0], lo], [tp[tp.length - 1][0], lo], ...tp.reverse()]
    poly = poly.filter((p, q) => { const r = poly[(q + 1) % poly.length]; return Math.hypot(p[0] - r[0], p[1] - r[1]) > .012 }); if (poly.length < 3) continue
    // drop collinear
    poly = poly.filter((p, q) => { const u = poly[(q - 1 + poly.length) % poly.length], v = poly[(q + 1) % poly.length], c = (p[0] - u[0]) * (v[1] - p[1]) - (p[1] - u[1]) * (v[0] - p[0]); return Math.abs(c) > 1e-6 }); if (poly.length < 3) continue
    g.mat = wood; g.tint = wt; const sv = g.uvr; g.uvr = true
    const gz = IN ? -.004 : -.03 /* the outer and the inner half of the frame meet in the plane of the glass */; if (fw > 0) g.sweepF([[0, gz], [0, .02], [fw * .7, .02], [fw, .008], [fw, gz]], A.frames2(poly, true, (x, y) => [x, y, zf], (x, y) => [x, y, 0], [0, 0, 1], 1, 30, 1), { closed: true, crease: 20 }); if (IN && fw > 0) { g2.mat = wdI; g2.tint = wI; const s3 = g2.uvr; g2.uvr = true; g2.sweepF([[0, .004], [0, .03], [fw * .62, .03], [fw * .8, .02], [fw, .016], [fw, .004]], A.frames2(poly, true, (x, y) => [x, y, zf], (x, y) => [x, y, 0], [0, 0, -1], 1, 30, 1), { closed: true, crease: 20 }); g2.uvr = s3; g.mat = wood; g.tint = wt }
    g.uvr = sv
    if (s.bars && (s.bars[0] > 1 || s.bars[1] < 1)) { const [bx, by] = s.bars; for (let q = 1; q < bx; q++) { const x = a + (b - a) * q / bx; const yt = Math.min(hi, top(x)); if (yt > lo + .1) A.beam(g, [x, lo, zf + .012], [x, yt, zf + .012], .022, .03, wood, { up: [0, 0, 1], bevel: 0, step: 2, tint: wt }); if (IN && yt > lo + .1) A.beam(g2, [x, lo, zf - .02], [x, yt, zf - .02], .024, .02, wdI, { up: back, bevel: 0, step: 2, tint: wI }) } const n = Math.max(1, Math.round((Math.min(hi, top((a + b) / 2)) - lo) / by)); for (let q = 1; q < n; q++) { const y = lo + (Math.min(hi, top((a + b) / 2)) - lo) * q / n; let l = a, r = b; while (l < b && top(l) < y) l += .02; while (r > a && top(r) < y) r -= .02; if (r > l) A.beam(g, [l, y, zf + .012], [r, y, zf + .012], .022, .03, wood, { up: [0, 0, 1], bevel: 0, step: 2, tint: wt }); if (IN && r > l) A.beam(g2, [l, y, zf - .02], [r, y, zf - .02], .024, .02, wdI, { up: back, bevel: 0, step: 2, tint: wI }) } }
    g.mat = gl; g.tint = s.gt ?? 0xffffff; g.poly(poly, null, (x, y) => [x, y, zf - .004], [0, 0, 1])
  }
  g.pop(); g.tint = 0xffffff; if (g2 !== g) { g2.pop(); [g2.mat, g2.tint, g2.chart] = sv2 }
  op.setFrac = k === 0 ? (set + md * .5) / dep : 1 - (set + md * .5) / dep
}
// panelled door leaf as a library mesh; origin = hinge at floor, leaf extends +x, thickness centred on z
// linenfold: three upright folds side by side, pointed at both ends, the middle one longest, a sharp ridge on each
const linen = (g, x0, y0, x1, y1) => { const W = x1 - x0, H = y1 - y0, k = g.fine ? 2 : 1, n = 3; for (let i = 0; i < n; i++) { const c = x0 + W * (i + .5) / n, a = W / n * .485, d = i === 1 ? .012 : .042, b0 = y0 + d, b1 = y1 - d, tip = .062
  const hw = y => { const t = Math.min(1, Math.min(y - b0, b1 - y) / tip); return a * (t < .5 ? 1.06 * Math.pow(t, .62) * .72 / Math.pow(.5, .62) * .94 : .72 + .28 * Math.sin((t - .5) * Math.PI)) }, Y = []; for (let j = 0; j <= 9 * k; j++) Y.push(b0 + tip * (j / (9 * k)) ** 1.6); for (let j = 1; j < 5; j++) Y.push(b0 + tip + (b1 - b0 - 2 * tip) * j / 5); for (let j = 9 * k; j >= 0; j--) Y.push(b1 - tip * (j / (9 * k)) ** 1.6)
  const m = 6 * k, z = t => .0005 + .0125 * Math.pow(Math.max(0, 1 - Math.abs(t)), .7) + .0035 * Math.max(0, 1 - Math.abs(t) * 6), id = Y.map(y => Array.from({ length: 2 * m + 1 }, (_, j) => { const t = (j - m) / m, q = Math.max(.0004, hw(y)), e = .02, s = (z(Math.min(1, t + e)) - z(Math.max(-1, t - e))) / (2 * e * q), l = Math.hypot(s, 1); return g.v(c + q * t, y, z(t), -s / l, 0, 1 / l, c + q * t, y) })); for (let r = 0; r + 1 < Y.length; r++) for (let j = 0; j < 2 * m; j++) g.quadI(id[r][j], id[r][j + 1], id[r + 1][j + 1], id[r + 1][j]) } }
// two round folds side by side with bowed ends, and cut lines that draw together beyond them (doors of the south wing, photographs 149 and 391)
const linen2 = (g, x0, y0, x1, y1) => { const pw = x1 - x0, ph = y1 - y0, c = (x0 + x1) / 2, r = pw * .158, B = .015, ya = y0 + ph * .150, yb = y1 - ph * .140, n = g.fine ? 20 : 8, m = 4, by = .013
  for (const s of [-1, 1]) { const cx = c + s * r, f = i => { const a = -Math.PI / 2 + Math.PI * i / n, t = Math.sin(a), q = Math.cos(a), l = Math.hypot(t * B, q * r) || 1; return [cx + r * t, B * q, t * B / l, q * r / l, by * (1 - t * t)] }, id = Array.from({ length: m + 1 }, (_, j) => Array.from({ length: n + 1 }, (_, i) => { const [x, z, nx, nz, e] = f(i), y = ya - e + (yb - ya + 2 * e) * j / m; return g.v(x, y, z, nx, 0, nz, x, y) }))
    for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) g.quadI(id[j][i], id[j][i + 1], id[j + 1][i + 1], id[j + 1][i])
    for (let i = 0; i < n; i++) { const A = f(i), C = f(i + 1); g.quad([A[0], ya - A[4], 0], [C[0], ya - C[4], 0], [C[0], ya - C[4], C[1]], [A[0], ya - A[4], A[1]]); g.quad([A[0], yb + A[4], A[1]], [C[0], yb + C[4], C[1]], [C[0], yb + C[4], 0], [A[0], yb + A[4], 0]) }
    const ax = c + s * r * .52, d = ph * .070; for (const [y, k] of [[ya, -1], [yb, 1]]) { g.tube([[c + s * 2 * r, y, .0004], [ax, y + k * d, .0004]], .0016, 5, {}); g.tube([[ax, y + k * d, .0004], [ax, y + k * by * .8, .0004]], .0016, 5, {}) } } }
// a lozenge between four corner pieces cut slantwise, each a raised moulding round a flat field (closet door of the Claude Room, photograph 145)
const strap = (g, A, x0, y0, x1, y1) => { const pw = x1 - x0, ph = y1 - y0, X = t => x0 + pw * t, Y = t => y0 + ph * t, ring = P => g.sweepF([[0, 0], [.002, .009], [.008, .0135], [.015, .012], [.023, .004], [.026, .001]], A.frames2(P, true, (x, y) => [x, y, 0], (x, y) => [x, y, 0], [0, 0, 1], 1, 30), { closed: true }), Q = [[.164, .537], [.262, .537], [.440, .731], [.440, .871], [.164, .871]]
  for (const mx of [0, 1]) for (const my of [0, 1]) { const P = Q.map(([a, b]) => [X(mx ? 1 - a : a), Y(my ? 1 - b : b)]); ring(mx ^ my ? P.reverse() : P) } ring([[.5, .350], [.648, .5], [.5, .650], [.352, .5]].map(([a, b]) => [X(a), Y(b)])) }
// further door faces by name: (g, w, h) => draws one face in the plane z = 0, hinge at x = 0, lock side at x = w
export const LEAF = {}
export function leaf (H, w, h, o = {}) {
  const key = ['leaf', w.toFixed(2), h.toFixed(2), o.style || 'p6', o.mat ?? 'oak', (o.tint ?? 0xffffff).toString(16), o.head || '', o.matB || '', o.tintB ?? '', o.right ? 'r' : ''].join('|') + (o.styleB ? '|' + o.styleB : '')
  return H.lib.get(key, g => {
    const m = M[o.mat || 'oak'], t = o.t || .05; g.tint = o.tint ?? 0xffffff
    const st = Math.min(.11, w * .16), sty = o.style || 'p6'; g.mat = m
    if (sty === 'glz') { // upper half glazed with obscured glass, boards below
      const yl = h * .43, a = st, b = w - st, y0 = yl + .13, y1 = h - .13, zt = t / 2; g.bx(0, .004, -zt, a, h, zt, .003); g.bx(b, .004, -zt, w, h, zt, .003); g.bx(a, .004, -zt, b, .2, zt, .003); g.bx(a, yl, -zt, b, y0, zt, .003); g.bx(a, y1, -zt, b, h, zt, .003)
      const n = Math.max(3, Math.round((b - a) / .09)); for (let i = 0; i < n; i++) g.bx(a + (b - a) * i / n + .001, .2, -.012, a + (b - a) * (i + 1) / n - .001, yl, .012, .003); const nc = w > .75 ? 2 : 1, nr = 3; for (let i = 1; i < nc; i++) g.bx(a + (b - a) * i / nc - .012, y0, -.016, a + (b - a) * i / nc + .012, y1, .016, .003); for (let j = 1; j < nr; j++) g.bx(a, y0 + (y1 - y0) * j / nr - .012, -.015, b, y0 + (y1 - y0) * j / nr + .012, .015, .003)
      g.mat = M[o.glass || 'frost']; const tt = g.tint; g.tint = 0xffffff; for (const s of [1, -1]) s > 0 ? g.quad([a, y0, .003], [b, y0, .003], [b, y1, .003], [a, y1, .003]) : g.quad([b, y0, -.003], [a, y0, -.003], [a, y1, -.003], [b, y1, -.003]); g.tint = tt
    } else g.bx(0, .004, -t / 2 + .006, w, h, t / 2 - .006, 0, 'ew')
    const LAY = { p6: [[0, .2, .5], [.24, .62, .5], [.66, 1, .5]], p4: [[0, .42, .5], [.46, 1, .5]], p2: [[0, .4, 1], [.44, 1, 1]], p3: [[0, .25, 1], [.29, .55, 1], [.59, 1, 1]], p1: [[0, 1, 1]], plank: [], tall: [[0, .16, 1], [.19, 1, 1]], p8: [[0, .16, .5], [.19, .46, .5], [.49, .78, .5], [.81, 1, .5]], lin: [[.012, .305, .5], [.385, .675, .5], [.755, 1, .5]], lin2: [[.01, .262, .5], [.332, .612, .5], [.677, .985, .5]], dia: [[.012, .455, 1], [.530, .985, 1]] }
    if (sty !== 'glz') for (const s of [1, -1]) { const sk = s > 0 ? sty : o.styleB || sty, lay = LAY[sk] || []
      g.push(s > 0 ? M4.t(0, 0, t / 2 - .006) : M4.mul(M4.t(w, 0, -t / 2 + .006), M4.ry(Math.PI))); g.tint = s > 0 ? (o.tint ?? 0xffffff) : (o.tintB ?? o.tint ?? 0xffffff); g.mat = s > 0 ? m : M[o.matB || o.mat || 'oak']
      if (LEAF[sk]) { LEAF[sk](g, w, h, s); g.pop(); continue }
      const b0 = .2, b1 = h - .12, H0 = b1 - b0
      // the face is cut along the panels, with a strip of 3 cm round each: every corner point lies in the open, none under a moulding or a raised field, where it would darken the leaf around it
      { const e = .03, ys = [.004, h], xs = [0, w], cols = lay.length ? (lay[0][2] === .5 ? 2 : 1) : 0, pw = cols ? (w - st * (cols + 1)) / cols : 0; for (let i = 0; i < cols; i++) { const x0 = st + i * (pw + st); xs.push(x0 - e, x0, x0 + pw, x0 + pw + e) } for (const [a, b] of lay) { const y0 = b0 + a * H0, y1 = b0 + b * H0; ys.push(y0 - e, y0, y1, y1 + e) }
        if (!lay.length) for (let y = .4; y < h - .2; y += .4) ys.push(y); const U = v => v.sort((p, q) => p - q).filter((p, i, a) => !i || p - a[i - 1] > .004), X1 = U(xs), Y1 = U(ys); for (let i = 0; i + 1 < X1.length; i++) for (let j = 0; j + 1 < Y1.length; j++) g.quad([X1[i], Y1[j], 0], [X1[i + 1], Y1[j], 0], [X1[i + 1], Y1[j + 1], 0], [X1[i], Y1[j + 1], 0], [[X1[i], Y1[j]], [X1[i + 1], Y1[j]], [X1[i + 1], Y1[j + 1]], [X1[i], Y1[j + 1]]]) }
      for (const [a, b, n] of lay) { const c = n === .5 ? 2 : 1, pw = (w - st * (c + 1)) / c; for (let i = 0; i < c; i++) { const x0 = st + i * (pw + st), y0 = b0 + a * H0, y1 = b0 + b * H0; const P = [[x0, y0], [x0 + pw, y0], [x0 + pw, y1], [x0, y1]]; const sv = g.uvr; g.uvr = true; g.sweepF([[0, 0], [.004, .012], [.014, .014], [.024, .004], [.03, .001]], A.frames2(P, true, (x, y) => [x, y, 0], (x, y) => [x, y, 0], [0, 0, 1], 1, 30), { closed: true }); g.uvr = sv; if (sk === 'lin') linen(g, x0 + .034, y0 + .034, x0 + pw - .034, y1 - .034); else if (sk === 'lin2') linen2(g, x0, y0, x0 + pw, y1); else if (sk === 'dia') strap(g, A, x0, y0, x0 + pw, y1); else if (pw > .16) g.bx(x0 + .05, y0 + .05, -.001, x0 + pw - .05, y1 - .05, .006, .005, 'w') } }
      if (sk === 'plank') { for (let i = 1; i < 5; i++) g.bx(w * i / 5 - .004, .01, 0, w * i / 5 + .004, h - .01, .003); g.mat = M.iron; for (const y of [.35, h - .35]) g.bx(.0, y - .03, 0, w * .75, y + .03, .008, .003) }
      g.pop()
    }
    // old iron furniture: hinges with a pair of curled horns, a box lock
    if (sty === 'dia') { g.tint = 0x2c2a2a; g.mat = M.iron; const z = t / 2; for (const y of [.36, h - .36]) { g.bx(-.010, y - .080, z - .004, .012, y + .080, z + .006, .002); g.bx(.010, y - .012, z, .040, y + .012, z + .005, .002); for (const q of [-1, 1]) { const C = scroll(.052, y + q * .044, .006, .024, q > 0 ? -1.9 : 1.9, .95, 18, q).map(p => [p[0], p[1], z + .004]); g.tube(C, .0062, g.fine ? 8 : 5, {}); g.ellipsoid(.046, y + q * .040, z + .003, .011, .017, .005, 10, 6) } }
      g.bx(w - .100, .900, z, w - .004, 1.080, z + .020, .004); g.bx(w - .108, .890, z, w, .905, z + .008, .003); g.bx(w - .108, 1.075, z, w, 1.090, z + .008, .003); for (const [a, b] of [[.018, .918], [.086, .918], [.018, 1.062], [.086, 1.062]]) g.ellipsoid(w - a, b, z + .020, .006, .006, .003, 8, 5) }
    // butt hinges: the knuckle on the side the door opens to, a plate let into the edge
    if (sty !== 'dia') { g.tint = o.metal ? 0xffffff : 0xb4a48c; g.mat = M[sty === 'plank' ? 'iron' : o.metal || 'brass']; for (const y of h > 2.05 ? [.24, h * .5, h - .24] : [.24, h - .24]) { g.push(M4.t(-.002, y - .052, t / 2 + .003)); g.lathe([[0, -.004], [.0045, -.002], [.0066, 0], [.0066, .104], [.0045, .106], [0, .108]], g.fine ? 14 : 6, { crease: 30, sharp: true }); g.pop(); g.bx(-.0012, y - .050, -t / 2 + .012, .0004, y + .050, t / 2 + .002, 0, 'e') } }
    // knob + plate
    g.tint = 0xffffff; g.mat = M[o.metal || 'brass']; for (const s of [1, -1]) { const sty = s > 0 ? o.style || 'p6' : o.styleB || o.style || 'p6'; if (sty === 'roc') { /* small gilt plate with a drop and a little knob */ g.mat = M.gold; const x = w - .036; g.ellipsoid(x, 1.0, s * t / 2, .013, .038, .006, 14, 8); for (const [dy, a, b] of [[.044, .009, .014], [-.044, .008, .016]]) g.ellipsoid(x, 1.0 + dy, s * t / 2, a, b, .005, 10, 6); g.push(M4.mul(M4.t(x, 1.0, s * t / 2), M4.rx(s * Math.PI / 2))); g.lathe([[.006, 0], [.006, .020], [.014, .026], [.0185, .036], [.014, .046], [0, .049]], 14); g.pop(); continue } if (sty === 'dia') { g.mat = s > 0 ? M.iron : M[o.metal || 'brass']; g.tint = s > 0 ? 0x2c2a2a : 0xffffff } if (sty !== 'dia' || s < 0) g.bx(w - .085, .92, s * t / 2 - .004, w - .045, 1.12, s * t / 2 + .004, .002); g.push(M4.mul(M4.t(w - .065, 1.02, s * t / 2), M4.rx(s * Math.PI / 2))); g.lathe([[.008, 0], [.008, .03], [.022, .04], [.026, .053], [.018, .066], [0, .07]], 12); g.pop() }
    return { foot: null }
  })
}
// put a door in an opening. o.style, mat, tint, swing (side k into which it opens), pair, open (0..1 default)
export function door (H, op, o = {}) {
  if (Array.isArray(o.mat)) o = { ...o, mat: o.mat[0], tint: o.mat[1] }; if (Array.isArray(o.matB)) o = { ...o, matB: o.matB[0], tintB: o.matB[1] }
  const [a, b] = op.side; if (!a || !b) return; const k = o.into ?? 0, S = op.side[k], zone = (o.zone && H.zones.get(o.zone)) || S.f.owner.z, dep = V.len(V.sub(op.P(0, 0, 0), op.P(1, 0, 0)))
  const hgt = (op.hd.rise && !o.full ? op.spring : op.y1) - op.y0 - .008, F = op.frame(k, o.set ?? Math.min(.04, dep * .3)), w = op.w - (o.leaf ? .007 : .01), pair = o.pair ?? op.w > 1.35
  const lw = pair ? w / 2 : w, h = o.leaf ? o.leaf(lw, hgt) : leaf(H, lw, hgt, o), mk = (left, ang) => ({ h, zone: zone.id, op: op.id, m: left ? M4.mul(F, M4.t(-w / 2, op.y0, -.025)) : M4.mul(M4.mul(F, M4.t(w / 2, op.y0, -.025)), M4.s(-1, 1, 1)), max: o.max ?? 1.75, open: o.open ?? .92, slots: [], jib: !!o.jib, name: o.name, locked: !!o.locked })
  if (pair) H.doors.push(mk(true), mk(false)); else H.doors.push(mk(o.hinge !== 'r'))
}
// curtains: a hanging panel w x h with n folds, gathered at the top; origin = top centre, hangs down -y, facing +z
const this_nv = h => Math.max(20, Math.round(h / (typeof process !== 'undefined' && process.env.FILM ? .035 : .12)))
export function curtain (H, w, h, o = {}) {
  const key = ['curt', w.toFixed(2), h.toFixed(2), o.tie || 0, o.n || 0, o.side || 0, o.mat || 'velvet', o.edge || 0, o.braid || 0].join('|')
  return H.lib.get(key, g => {
    // folds of uneven width and depth that wander a little on their way down
    const sh = o.mat === 'sheer', n = sh ? Math.max(4, Math.round((o.n || w / .07) * .72)) : o.n || Math.max(3, Math.round(w / .13)), nu = n * (sh ? 7 : 8), nv = o.tie ? 18 : sh ? 7 : 8, tie = o.tie || 0, sd = o.side || 0, e = w * 7.3 + h * 3.1; g.mat = sh ? M.sheer : 0xff00
    const wid = v => { if (!tie) return 1 - .06 * Math.sin(v * Math.PI); const t = .58, q = v < t ? v / t : (v - t) / (1 - t); return v < t ? 1 - tie * Math.pow(q, 2.2) : 1 - tie + tie * .45 * Math.pow(q, .7) }
    const ph = (u, v) => u * n * TAU + 1.25 * Math.sin(u * 7.1 + e) + .8 * Math.sin(u * 15.7 + e * 2.3) + v * (.55 * Math.sin(u * 11.3 + e) + .3 * Math.sin(v * 5 + u * 23)), dp = (u, v) => (sh ? .017 : .034) * (.62 + .38 * Math.sin(u * 19.1 + e * 1.7)) * (.55 + .45 * Math.min(1, v * 3 + .2)), fold = (u, v) => { const a = ph(u, v); return Math.sin(a) + .22 * Math.sin(2 * a + .8) + .12 * Math.sin(3 * a + v * 2) }
    const F = back => (u, v) => { const k = wid(v), x = (u - .5) * w * k + sd * w * .5 * (1 - k) + (sh ? .5 : .6) * dp(u, v) * Math.cos(ph(u, v)), d = dp(u, v) * (tie ? k * .5 + .6 : 1); return [x, -v * h + (sh ? 0 : .006 * Math.sin(u * 31 + e) * v), d * fold(u, v) + .009 * Math.sin(v * 6 + u * 9 + e) * v - (back ? .004 : 0)] }
    const gray = k => { const q = Math.round(255 * Math.max(0, Math.min(1, k))); return q << 16 | q << 8 | q }, tf = (u, v) => gray((sh ? .90 : .86) + (sh ? .085 : .14) * fold(u, v))
    // edge = share of the width, on the side that opens, made of the second cloth (slot 1) and finished with a cord
    if (o.edge) { const e = o.edge, L = sd > 0, m = Math.max(4, Math.round(nu * e)); for (const b of [0, 1]) { const q = 1 - .15 / h, U = u => L ? e + (1 - e) * u : (1 - e) * u; g.mat = 0xff00; g.grid(nu - m, nv, (u, v) => F(b)(U(u), v * q), { uvf: (u, v) => [u * w * 1.7 * (1 - e), (1 - v * q) * h], inv: !b, tf: (u, v) => tf(U(u), v * q) }); g.mat = 0xff01; g.grid(nu - m, 2, (u, v) => F(b)(U(u), q + (1 - q) * v), { uvf: (u, v) => [u * w * 1.7 * (1 - e), (1 - v) * .15], inv: !b, tf: (u, v) => tf(U(u), q + (1 - q) * v) }); g.mat = 0xff01; g.grid(m, nv, (u, v) => { const p = F(b)(L ? e * u : 1 - e + e * u, v); return [p[0], p[1], p[2] + (b ? -.002 : .003)] }, { uvf: (u, v) => [(u - .5) * w * 1.7 * e, (1 - v) * h], inv: !b }) }
      g.mat = 0xff02; for (const u of [L ? 0 : 1, L ? e : 1 - e]) g.tube(Array.from({ length: nv * 2 + 1 }, (_, i) => { const p = F(0)(u, i / nv / 2); return [p[0], p[1], p[2] + .005] }), .0045, 5, {}); return { foot: null } }
    if (o.braid) { const f = F(0), L = sd > 0, e = .004, at = (u, v) => { const n = V.norm(V.cross(V.sub(f(u, v + e), f(u, v - e)), V.sub(f(u + e, v), f(u - e, v)))); return [f(u, v), n] }, run = (q, n) => { const P = [], N = []; for (let i = 0; i <= n; i++) { const [a, b] = at(...q(i / n)); P.push(a); N.push(b) } tape(g, P, N, .036, [0xff01, 0xff02]) }, U = x => L ? .02 + x / w : .98 - x / w, sv = [g.mat, g.tint]; run(t => [U(.018), .004 + .992 * t], this_nv(h)); for (let y = .55; y < h - .4; y += .92) run(t => [U(.036 + .10 * t), y / h], 14);[g.mat, g.tint] = sv }
    g.grid(nu, nv, F(0), { uvf: (u, v) => [u * w * 1.7, (1 - v) * h], inv: true, tf }); if (!sh) g.grid(nu, nv, F(1), { uvf: (u, v) => [u * w * 1.7, (1 - v) * h], tf })
    return { foot: null }
  })
}

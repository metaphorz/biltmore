// thick.mjs [regex of shell ids] [min]: thickness of the outside walls = distance from every room wall to the outside face behind it; lists the thin and the pierced places
import { House } from '../src/kit/world.js'
import { PX, PZ } from '../src/kit/arch.js'
const H = new House(); H.S = {}; H.FN = {}; for (const l of ['L1', 'L2', 'L3', 'L4', 'B1', 'shell']) (await import('../src/plan/' + l + '.js')).default(H)
const re = new RegExp(process.argv[2] || '.'), min = +(process.argv[3] || .42), S = H.faces.filter(f => f.owner.shell && !f.owner.id.startsWith('x_d_') && re.test(f.owner.id)), out = []
for (const r of H.rooms.values()) { if (r.shell || !r.face) continue; for (const e of r.face.E) { if (e.open || e.l < .3) continue; let w = null; for (const y of [r.y + .6, r.y + 1.6, Math.min(r.y1 - .3, r.y + 2.6)]) for (const t of [.12, .5, .88]) { const p = [e.a[0] + e.d[0] * e.l * t, e.a[1] + e.d[1] * e.l * t], n = [-e.n[0], -e.n[1]]
  for (const f of S) for (const q of f.E) { if (q.open || y < q.y0 || y > q.y1) continue; const c = q.n[0] * n[0] + q.n[1] * n[1]; if (c < .8) continue; const l = ((q.a[0] - p[0]) * q.n[0] + (q.a[1] - p[1]) * q.n[1]) / c; if (l < -.9 || l > min) continue; const k = (p[0] + n[0] * l - q.a[0]) * q.d[0] + (p[1] + n[1] * l - q.a[1]) * q.d[1]; if (k < 0 || k > q.l) continue; if (!w || l < w.l) w = { l, y, id: f.owner.id, p: [PX(p[0]), PZ(p[1])], n } } }
  if (w) out.push([w.l, `${w.l.toFixed(2)}  ${r.id.padEnd(12)} ${w.id.padEnd(9)} at ${w.p.map(v => v.toFixed(1)).join(',')}  y ${w.y.toFixed(1)}  facing ${w.n.map(v => v.toFixed(1)).join(',')}`]) } }
out.sort((a, b) => a[0] - b[0]).forEach(o => console.log(o[1])); console.log(out.length, 'places thinner than', min)

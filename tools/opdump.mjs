// opdump.mjs out.json : every opening that touches the outside or is a dormer: id, kind, outline points on its outer face (metres), wall owner, facing normal
import { House } from '../src/kit/world.js'
import fs from 'fs'
const H = new House(); H.S = {}; H.FN = {}; for (const l of ['L1', 'L2', 'L3', 'L4', 'B1', 'shell']) (await import('../src/plan/' + l + '.js')).default(H)
for (const [k, o] of H.ops) if (o.skip) H.ops.delete(k); const o0 = console.warn; console.warn = () => {}; H.resolve(); console.warn = o0
const R = []
for (const o of H.ops.values()) { let k = [0, 1].find(k => o.side[k] && o.side[k].f.owner.shell); if (k === undefined && !o.dormer) continue; if (k === undefined) k = [0, 1].find(i => !o.side[i]) ?? 0
  const s = o.side[k], n = k === 0 ? o.nv : [-o.nv[0], -o.nv[1]], P = []; const at = t => s && s.hit ? s.hit(t) : [o.c[0] + o.tv[0] * t, o.c[1] + o.tv[1] * t]
  for (let i = 0; i <= 12; i++) { const t = o.w * (i / 12 - .5), p = at(t) || [o.c[0] + o.tv[0] * t, o.c[1] + o.tv[1] * t]; const q = Array.isArray(p) ? p : [p.x, p.z]; P.push([q[0], o.topT(t), q[1]]) }
  const lo = t => { const p = at(t), q = Array.isArray(p) ? p : [o.c[0] + o.tv[0] * t, o.c[1] + o.tv[1] * t]; return [q[0], o.botT(t), q[1]] }
  R.push({ id: o.id, kind: o.kind, dormer: !!o.dormer, x: o.x, y: o.y, w: o.w, y0: o.y0, y1: o.y1, n, own: s ? s.f.owner.id : '-', P: [lo(-o.w / 2), ...P, lo(o.w / 2)] }) }
fs.writeFileSync(process.argv[2], JSON.stringify(R)); console.log(R.length, 'openings')

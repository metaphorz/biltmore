// unmatched.mjs : openings that miss a wall face on one side
import { House } from '../src/kit/world.js'
const H = new House(); H.S = {}; H.FN = {}; for (const l of ['L1', 'L2', 'L3', 'L4', 'B1', 'shell']) (await import('../src/plan/' + l + '.js')).default(H)
for (const [k, o] of H.ops) if (o.skip) H.ops.delete(k); const w0 = console.warn; console.warn = () => {}; H.resolve(); console.warn = w0
for (const w of H.warnings || []) console.log(w)
for (const o of H.ops.values()) if (!o.lone && !o.dormer && (!o.side[0] || !o.side[1])) console.log(o.id, o.kind, o.x, o.y, o.ax, o.y0, o.y1, o.side.map(s => s ? s.f.owner.id : '-').join(' | '))

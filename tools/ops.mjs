// ops.mjs : list openings that touch the outside (or a named room). node tools/ops.mjs [room]
import { House } from '../src/kit/world.js'
const H = new House(); H.S = {}; H.FN = {}; for (const l of ['L1', 'L2', 'L3', 'L4', 'B1', 'shell']) (await import('../src/plan/' + l + '.js')).default(H)
for (const [k, o] of H.ops) if (o.skip) H.ops.delete(k); H.resolve(); const q = process.argv[2]
const F = s => s ? s.f.owner.id : '-'
for (const o of H.ops.values()) { const a = F(o.side[0]), b = F(o.side[1]); if (q ? a !== q && b !== q : !(a.startsWith('x_') || b.startsWith('x_')) || o.dormer) continue; console.log(o.id.padEnd(9), o.kind.padEnd(4), `${o.x},${o.y}`.padEnd(12), String(o.ax).padEnd(4), 'w' + o.w, (o.y0 + '..' + o.y1).padEnd(13), (Array.isArray(o.head) ? o.head.join(':') : o.head || '').padEnd(12), a, b, 'c' + (o.cols || ''), o.rows ? 'r' + o.rows : '', o.name || '') }

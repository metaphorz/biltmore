// plan.mjs [level regex] : every room with box in plan px, floor, height, corner count
import { House } from '../src/kit/world.js'
const H = new House(); H.FN = {}; H.S = {}
for (const l of ['L1', 'L2', 'L3', 'L4', 'B1', 'shell']) (await import('../src/plan/' + l + '.js')).default(H)
const lv = {}; for (const r of H.rooms.values()) { if (r.shell) continue; const P = r.poly || [], a = P.map(p => p[0]), b = P.map(p => p[1]), k = r.level ?? '?'; (lv[k] = lv[k] || []).push(`${r.id}:${(r.name || '').replace(/ room$/i, ' rm')} ${Math.round(Math.min(...a))},${Math.round(Math.min(...b))},${Math.round(Math.max(...a))},${Math.round(Math.max(...b))}${P.length > 4 ? '/' + P.length : ''} ${r.y}+${r.h}`) }
for (const k in lv) if (!process.argv[2] || new RegExp(process.argv[2]).test(k)) console.log(`## ${k} (${lv[k].length})\n` + lv[k].join(' | '))

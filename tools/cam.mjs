// cam.mjs out.json "name room px py height lookpx lookpy lookheight [fov]" … : camera file from plan positions; heights above that room's floor
import fs from 'fs'
import { House } from '../src/kit/world.js'
const H = new House(); H.fires = {}; for (const l of ['L1', 'L2', 'L3', 'L4', 'B1', 'shell']) (await import('../src/plan/' + l + '.js')).default(H)
const [out, ...L] = process.argv.slice(2), f = v => +v.toFixed(3), X = p => f((p - 517) * .1088), Z = p => f((p - 283) * .1072)
fs.writeFileSync(out, JSON.stringify(L.map(s => { const [n, id, x, y, h, a, b, c, fov] = s.trim().split(/\s+/), r = H.rooms.get(id); if (!r) throw new Error('no room ' + id); return { name: n, eye: [X(+x), f(r.y + +h), Z(+y)], look: [X(+a), f(r.y + +c), Z(+b)], fov: +(fov || 68) } })))

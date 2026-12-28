// dormroom.mjs OUTDIR : free height above every dormer window, inside the outer dormer (for the ceiling of the recess)
import { load } from './ray.mjs'
import fs from 'fs'
const L = load(process.argv[2], ['ext', 'roof']), W = JSON.parse(fs.readFileSync(process.argv[2] + '/scene/dorm.json'))
for (const w of W) { const o = []; for (const d of [.05, .5]) for (const s of [-1, 0, 1]) { const p = [w.c[0] + w.t[0] * s * w.hw + w.n[0] * d, w.y1 + .02, w.c[1] + w.t[1] * s * w.hw + w.n[1] * d], h = L.hit(p, [0, 1, 0], 1)[0]; o.push(h ? h.t.toFixed(1) : '-') } console.log(w.room.padEnd(12), w.id.padEnd(8), 'head', (w.y1 - w.floor).toFixed(2), 'ceiling', (w.ceil - w.floor).toFixed(2), 'free above head (front corner, middle, corner | half a metre in):', o.slice(0, 3).join(' '), '|', o.slice(3).join(' ')) }

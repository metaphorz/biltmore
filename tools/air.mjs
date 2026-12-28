// air.mjs OUTDIR : eyes in the air round the whole house (for tools/facing: what of the inside shows from outside?), written to OUTDIR/air.json
import fs from 'fs'; import { load } from './ray.mjs'
const D = process.argv[2], s = JSON.parse(fs.readFileSync(D + '/scene/scene.json')), Z = Object.fromEntries(s.zones.map(z => [z.id, z])), E = [], R = (() => { let a = 7; return () => (a = (a * 16807) % 2147483647) / 2147483647 })()
const rooms = s.zones.filter(z => z.room && !z.ext).map(z => ({ y0: z.room.y - .3, y1: z.room.y + z.room.h + 1.2, P: z.room.poly })), inP = (P, x, z) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const a = P[i], b = P[j]; if ((a[1] > z) !== (b[1] > z) && x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]) c = !c } return c }
const X0 = -62, X1 = 74, Z0 = -26, Z1 = 60
for (const y of [2, 6, 10, 14, 18, 22, 27, 34, 45]) for (let x = X0; x <= X1; x += 3.2) for (let z = Z0; z <= Z1; z += 3.2) { const p = [x + (R() - .5) * 2, y + (R() - .5) * 2, z + (R() - .5) * 2]; if (rooms.some(r => p[1] > r.y0 && p[1] < r.y1 && inP(r.P, p[0], p[2]))) continue; E.push([+p[0].toFixed(2), +p[1].toFixed(2), +p[2].toFixed(2), 'land']) }
fs.writeFileSync(D + '/air.json', JSON.stringify(E)); console.log(E.length, 'eyes in the air')

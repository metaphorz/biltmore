// letters.js : words carved in stone, from the outlines that tools/letters.py wrote to src/art/letters.json. x = middle of the line, y = base line, h = height of a capital
import { readFileSync } from 'node:fs'
const DATA = JSON.parse(readFileSync(new URL('../art/letters.json', import.meta.url), 'utf8'))
export function letters (g, name, x, y, h, z, o = {}) { const L = DATA[name], x0 = x - L.w * h / 2, f = P => P.map(p => [x0 + p[0] * h, y + p[1] * h]); for (const [P, ...I] of L.g) g.extrude(f(P), I.map(f), z, z + (o.d ?? .005), { bevel: o.bevel ?? h * .014, crease: 25 }) }

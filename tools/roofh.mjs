// roofh.mjs OUTDIR "px py" … : height of the roof (first surface from above) over plan positions
import { load } from './ray.mjs'
const [d, ...L] = process.argv.slice(2), S = load(d, ['ext', 'roof'], false); for (const s of L) { const [x, y] = s.trim().split(/\s+/).map(Number), h = S.hit([(x - 517) * .1088, 60, (y - 283) * .1072], [0.0001, -1, 0.0001], 1); console.log(s, '->', h[0] ? (60 - h[0].t).toFixed(2) + ' ' + h[0].mat : 'nothing') }

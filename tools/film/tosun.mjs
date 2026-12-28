// from a place towards the sun: what is in the way
import { load } from '../ray.mjs'
const w = load('out/fm', null, true), D = Math.PI / 180, az = 118 * D, el = 38 * D, [px, y, py] = process.argv[2].split(',').map(Number), o = [(px - 517) * .1088, y, (py - 283) * .1072]
// azimuth from north (+x) over east (+z)
const d = [Math.cos(az) * Math.cos(el), Math.sin(el), Math.sin(az) * Math.cos(el)]; for (const q of w.hit(o.map((v, i) => v + d[i] * .05), d, 12)) { const p = o.map((v, i) => v + d[i] * (q.t + .05)); console.log(q.t.toFixed(2), q.zone, q.mat, q.front ? '' : '(back)', 'px', (p[0] / .1088 + 517).toFixed(1), 'y', p[1].toFixed(2), 'py', (p[2] / .1072 + 283).toFixed(1)) }

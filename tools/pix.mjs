// what lies under a pixel of a still: node tools/pix.mjs OUTDIR cams.json NAME "u v" … [--n 3] (u, v in the still's own pixels)
import { readFileSync } from 'fs'
import { load } from './ray.mjs'
const A = process.argv.slice(2), n = A.includes('--n') ? +A.splice(A.indexOf('--n'), 2)[1] : 3, [dir, cams, name, ...P] = A
const C = JSON.parse(readFileSync(cams)).find(c => c.name === name), w = load(dir, null, true)
const sub = (a, b) => a.map((v, i) => v - b[i]), nm = a => { const l = Math.hypot(...a); return a.map(v => v / l) }, cr = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
const f = nm(sub(C.look, C.eye)), r = nm(cr(f, [0, 1, 0])), u = cr(r, f), t = Math.tan((C.fov || 60) * Math.PI / 360), asp = C.w / C.h
for (const p of P) { const [x, y] = p.split(/[ ,]+/).map(Number), a = (2 * (x + .5) / C.w - 1) * t * asp, b = (1 - 2 * (y + .5) / C.h) * t, d = nm(f.map((v, i) => v + r[i] * a + u[i] * b)); console.log(p); for (const h of w.hit(C.eye, d, n)) { const q = C.eye.map((v, i) => v + d[i] * h.t); console.log('   ', h.t.toFixed(3), h.zone, h.mat, h.front ? 'front' : 'BACK', `px ${(q[0] / .1088 + 517).toFixed(1)} py ${(q[2] / .1072 + 283).toFixed(1)} y ${q[1].toFixed(2)}`) } }

// which piece lies under a pixel of photograph 061: node hit61.mjs OUTDIR "u v" …
import { load } from './ray.mjs'
import { execFileSync } from 'child_process'
const w = load(process.argv[2], null, true), P = process.argv.slice(3).map(s => s.split(/[ ,]+/).map(Number))
const py = `import sys;sys.path.insert(0,'tools');import m61\nfor a in ${JSON.stringify(P)}:\n r=m61.ray(*a);print(*r)`
const out = execFileSync('.venv/bin/python', ['-c', py]).toString().trim().split('\n').map(l => l.split(' ').map(Number))
out.forEach((d, i) => { const h = w.hit([2.223, 8.881, 291.26], d, 3); console.log(P[i].join(','), h.map(q => { const p = [2.223 + d[0] * q.t, 8.881 + d[1] * q.t, 291.26 + d[2] * q.t]; return `${q.zone}|${q.mat}|${q.front ? 'f' : 'b'} px ${(p[0] / .1088 + 517).toFixed(1)} y ${p[1].toFixed(2)} py ${(p[2] / .1072 + 283).toFixed(1)}` }).join('  ;  ')) })

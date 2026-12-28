// at.mjs OUTDIR '[{"name","eye","look","fov","k","hide","doors"}]' [w h spp] : stills from anywhere, exposure by meter.mjs, no browser needed
import fs from 'fs'
import { spawnSync } from 'child_process'
import { meter } from './meter.mjs'
const [, , out, js, w = 1920, h = 1080, spp = 16] = process.argv, C = JSON.parse(js[0] === '[' ? js : fs.readFileSync(js)), M = meter(C.map(c => [...c.eye, c.light || null])); fs.mkdirSync(out, { recursive: true })
const stills = C.map((c, i) => ({ fov: 50, focus: 5, ...c, ...(c.light || {}), exp: M[i].exp * (c.k || 1), wb: M[i].wb, od: M[i].od }))
fs.writeFileSync(out + '/job.json', JSON.stringify({ w: +w, h: +h, spp: +spp, light: 2, warm: 8, denoise: false, ...(process.env.SKY ? { sky: JSON.parse(process.env.SKY) } : {}), out, stills })); const r = spawnSync('./out/filmbin', ['film', out + '/job.json'], { env: { OUT: 'out/fm', ...process.env }, encoding: 'utf8' }); console.log(r.stdout.split('\n').filter(l => /light \d|rror/.test(l)).join('\n'), r.stderr)

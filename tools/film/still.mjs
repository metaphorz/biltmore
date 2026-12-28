// still.mjs CAMS.json OUTDIR [w h spp] : test pictures from the film camera, with the exposure the viewer would choose there
import fs from 'fs'
import { execFileSync } from 'child_process'
const [, , cams, out, w = 1920, h = 1080, spp = 32] = process.argv, C = JSON.parse(fs.readFileSync(cams)), a = w / h, tmp = out + '/v'; fs.mkdirSync(tmp, { recursive: true })
fs.writeFileSync(out + '/v.json', JSON.stringify(C.map(c => ({ ...c, w: 960, h: Math.round(960 / a), js: 'JSON.stringify([window.E.exp,window.E.wb,window.E.od,window.E.kd,window.E.kl,window.E.night])' }))))
const t = execFileSync('node', ['tools/shot.mjs', out + '/v.json', tmp], { encoding: 'utf8', maxBuffer: 1e8 }), L = t.split('\n').filter(l => /\[\d/.test(l)); if (L.length !== C.length) { console.log(t.slice(0, 2000)); process.exit(1) }
const st = C.map((c, i) => { const m = JSON.parse(L[i].slice(L[i].indexOf('['))), [exp, wb, od, kd, kl, night] = typeof m === 'string' ? JSON.parse(m) : m; return { name: c.name, eye: c.eye, look: c.look, fov: (c.vf || (c.fov || 65) / Math.max(1, a * .62)), exp: exp * (c.k || 1), wb, od, kd, kl, night, ap: c.ap || 0, focus: c.focus || 4 } })
fs.writeFileSync(out + '/job.json', JSON.stringify({ w: +w, h: +h, spp: +spp, out, stills: st, denoise: process.env.RAW ? false : true })); console.log(execFileSync('./out/filmbin', ['film', out + '/job.json'], { encoding: 'utf8', maxBuffer: 1e8 }))

// nan.mjs OUTDIR : which zones and library meshes hold broken vertices
import fs from 'fs'
const D = process.argv[2] + '/scene/', s = JSON.parse(fs.readFileSync(D + 'scene.json')), b = fs.readFileSync(D + 'pos.bin'), P = new Float32Array(b.buffer, b.byteOffset, b.length / 4)
for (const L of [...s.zones.map(z => ['zone ' + z.id, z.v0, z.nv]), ...s.libs.map(l => [l.key, l.v0, l.nv])]) { let n = 0; for (let i = L[1] * 3; i < (L[1] + L[2]) * 3; i++) if (!Number.isFinite(P[i])) n++; if (n) console.log(n, L[0].slice(0, 160)) }
for (const z of s.zones) for (const i of z.inst) if (i.m.some(v => !Number.isFinite(v))) console.log('matrix', z.id, s.libs[i.h].key.slice(0, 100))

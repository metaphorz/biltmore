// stale.mjs OUTDIR : the rooms whose finished light no longer fits the house (another number of corners or of light points), as a comma list
import fs from 'fs'
const D = process.argv[2] || 'out/all', M = JSON.parse(fs.readFileSync(D + '/scene/scene.json')), l = []
for (const z of M.zones) { const f = `${D}/bake/${z.id}.bin`; let ok = false; if (fs.existsSync(f)) { const h = Buffer.alloc(16), d = fs.openSync(f); fs.readSync(d, h, 0, 16, 0); fs.closeSync(d); ok = h.readInt32LE(4) === z.lw && h.readInt32LE(8) === z.lh && h.readInt32LE(12) === z.nv } if (!ok) l.push(z.id) }
console.log(l.join(','))

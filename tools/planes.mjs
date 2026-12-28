// planes.mjs OUTDIR x|y|z lo hi [minArea] [a0 a1 b0 b1] : list large flat faces lying in a slab of space (metres), with the zone they belong to and the side they face
import fs from 'fs'
const [dir, ax, lo, hi, mina = '.3', a0 = '-1e9', a1 = '1e9', b0 = '-1e9', b1 = '1e9'] = process.argv.slice(2), D = dir + '/scene/', s = JSON.parse(fs.readFileSync(D + 'scene.json')), k = 'xyz'.indexOf(ax), o = [0, 1, 2].filter(i => i !== k)
const rd = (f, T) => { const b = fs.readFileSync(D + f); return new T(b.buffer, b.byteOffset, b.byteLength / T.BYTES_PER_ELEMENT) }, P = rd('pos.bin', Float32Array), I = rd('idx.bin', Uint32Array), M = rd('mat.bin', Uint16Array)
for (const z of s.zones) for (let i = z.i0; i < z.i0 + z.ni; i += 3) {
  const p = [0, 1, 2].map(j => { const v = I[i + j] + z.v0; return [P[v * 3], P[v * 3 + 1], P[v * 3 + 2]] }), c = p.map(q => q[k]), mn = Math.min(...c), mx = Math.max(...c); if (mn < +lo || mx > +hi || mx - mn > .02) continue
  const u = p[1].map((v, j) => v - p[0][j]), v = p[2].map((w, j) => w - p[0][j]), n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], A = Math.hypot(...n) / 2; if (A < +mina) continue
  const r = j => { const q = p.map(t => t[j]); return [Math.min(...q), Math.max(...q)] }, ra = r(o[0]), rb = r(o[1]); if (ra[1] < +a0 || ra[0] > +a1 || rb[1] < +b0 || rb[0] > +b1) continue
  const m = M[I[i] + z.v0]; console.log(z.id.padEnd(12), ax, c[0].toFixed(3), n[k] > 0 ? '+' : '-', A.toFixed(2).padStart(7), 'xyz'[o[0]], ra.map(t => t.toFixed(2)).join('..'), 'xyz'[o[1]], rb.map(t => t.toFixed(2)).join('..'), s.mats?.[m]?.name ?? m)
}

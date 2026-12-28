// normals.mjs : do the normals of library pieces agree with the way their triangles are wound?  node tools/film/normals.mjs MODULE [regex]
// prints for every exported piece the share of the surface whose normals point the other way, by material, with the place of the first one; leaves drawn from below on purpose show up too
process.env.FILM = '1'
import fs from 'node:fs'
import path from 'node:path'
import { pathToFileURL } from 'node:url'
const { Lib } = await import('../../src/kit/world.js'), { MATS } = await import('../../src/kit/mats.js'), m = await import(pathToFileURL(path.resolve(process.argv[2])).href), re = new RegExp(process.argv[3] || '.'), art = JSON.parse(fs.readFileSync('src/art/index.json')), ARGS = { tyBlocks: [4, .134], tyVase: [2] }
for (const [n, f] of Object.entries(m)) { if (typeof f !== 'function' || !re.test(n)) continue; const lib = new Lib(); try { f({ lib, art, warn () {} }, ...(ARGS[n] || [])) } catch (e) { continue }
  for (const { g, key } of lib.list) { const I = g.X || g.I, P = g.P, N = g.N, by = {}; for (let i = 0; i < g.ni; i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, u = [P[b] - P[a], P[b + 1] - P[a + 1], P[b + 2] - P[a + 2]], v = [P[c] - P[a], P[c + 1] - P[a + 1], P[c + 2] - P[a + 2]], q = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], w = Math.hypot(...q); if (w < 1e-10) continue
    const s = [0, 1, 2].map(k => N[a + k] + N[b + k] + N[c + k]), d = (q[0] * s[0] + q[1] * s[1] + q[2] * s[2]) / w / (Math.hypot(...s) || 1), o = by[g.M[I[i]]] ||= { area: 0, bad: 0 }; o.area += w; if (!(d > 0)) { o.bad += w; o.at ||= [P[a], P[a + 1], P[a + 2]].map(x => +x.toFixed(3)) } }
    console.log(key.slice(0, 16).padEnd(17), Object.entries(by).map(([k, o]) => `${+k >= 0xff00 ? 'S' + (k - 0xff00) : MATS[k]?.name || k}: ${(100 * o.bad / o.area).toFixed(1)}%${o.at ? ' at ' + o.at.join(',') : ''}`).join(' | ')) } }

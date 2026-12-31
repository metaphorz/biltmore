// r_zz_xmas.js : Christmas, only with XMAS=1 (for the night film; the house of the page stays as it is). Runs after all other rooms
// The Banquet Hall tree is a fir of 35 feet, as every year since 1895 (biltmore.com, "The Banquet Hall tree"); the other firs, wreaths and garlands are free
import * as K from '../kit/all.js'
import * as XM from '../kit/xmas.js'
const { M, M4, X, Z, at, onWall } = K, IN = Math.PI / 2
// room, x, floor, z, height, radius, options
export const TREES = [['banquet', 30.6, 0, 6.7, 10.67, 2.15, { gifts: 34, bulb: .019, n: 2600, b: 330, i: 3.4 }], ['hall', 3.9, 0, -4.7, 4.3, 1.15, { seed: 2 }], ['gallery', -24.6, 0, 3.3, 3.4, .95, { seed: 3 }], ['library', -43.6, 0, 11.6, 4.2, 1.1, { seed: 4 }], ['salon', 18.4, 0, -21.2, 2.9, .85, { seed: 5 }], ['living2', 3.2, 7, 12.6, 2.7, .8, { seed: 6 }], ['living3', 3.0, 12.12, -4.4, 2.3, .7, { seed: 7 }]]
export function features (H) {
  if (!process.env.XMAS) return
  const clear = (z, x, w, r, y0 = -1e9, y1 = 1e9, k = null) => { const n = z.inst.length; z.inst = z.inst.filter(i => { const L = H.lib.list[i.h]; return !(Math.hypot(i.m[9] - x, i.m[11] - w) < r && i.m[10] >= y0 && i.m[10] < y1 && (!k || k.test(L.key))) }); return n - z.inst.length }
  for (const [id, x, y, w, h, r, o] of TREES) { const q = H.rooms.get(id); if (!q || !H.want(id)) continue; const n = clear(q.z, x, w, r * .98, y - .1, y + 2.2); H.put(q.z, XM.tree(H, h, r, o), at(x, y, w, 0), []); console.log('xmas', id, n, 'pieces moved out of the way') }
  const bq = H.rooms.get('banquet'); if (bq && H.want('banquet')) { const F = onWall(bq, 803, 178.5, 0), D = 1.3, z = bq.z
    clear(z, 36.3, 9.5, 1, -1, 3) // the palm in the way of the camera
    for (const c of [-2.57, 0, 2.57]) fire(H, z, M4.mul(F, M4.t(c, .1, D - .62)), 1.15)
    const G = onWall(bq, 803, 385.9, 0); H.put(z, XM.garland(H, 7.6, 5, .3), M4.mul(G, M4.t(0, 7.02, 1.62)), [], { solid: false }) }
  for (const id of ['library', 'gallery', 'salon', 'music', 'living2', 'mrv', 'oak', 'mrsv', 'billiard', 'smoking', 'breakfast', 'damask', 'claude', 'tyrol', 'louis15', 'living3']) if (H.want(id)) for (const f of H.rooms.get(id).fires || []) if (f && f.F) fire(H, H.rooms.get(id).z, M4.mul(f.F, M4.t(0, .03, (f.front ?? -.1) - (id === 'library' ? .35 : .2))), id === 'library' ? 1 : .5)
  const ez = H.zones.get('ext'); if (ez && H.want('ext')) for (const s of [-1, 1]) H.put(ez, XM.wreath(H, .5), at(s * 3.7, 4.55, 22.84, 0), [], { solid: false })
}
export function fire (H, z, F, w) { H.put(z, XM.logs(H, w), F, [], { solid: false }); for (let i = 0; i < 5; i++) H.put(z, XM.flame(H, 1 + i % 3), M4.mul(F, M4.mul(M4.t((i - 2) * w * .17, .1 + .06 * (i % 2), .02 - .1 * (i % 2)), M4.s(1 + .3 * (2 - Math.abs(i - 2))))), [], { solid: false }) }

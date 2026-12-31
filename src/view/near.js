// near.js : how far the near plane may go out. From 240 m the depth of the picture is only good to 3 cm with the near plane at 12 cm, and surfaces close behind each other flicker. Far from the house, where little stands near the eye, it moves out.
// free(e): metres round the eye e in which there is surely nothing, 0 near the house, where it is not needed. A lower bound from the ground, the walls and blocks of walk.js and the boxes of placed things
const C = 8, R = 10, key = (i, k) => (i + 1024) * 2048 + k + 1024, cell = v => Math.floor(v / C)
export class Near {
  constructor (E, W) { this.W = W; this.H = E.byId.get('roof').box; this.g = new Map()
    const put = (x0, z0, x1, z1, b) => { for (let i = cell(x0); i <= cell(x1); i++) for (let k = cell(z0); k <= cell(z1); k++) { const q = key(i, k), l = this.g.get(q); if (l) l.push(b); else this.g.set(q, [b]) } }
    for (const z of E.zones) if (z.ext) for (const { h, m } of z.inst) { const o = E.M.libs[h].box, b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (let c = 0; c < 8; c++) for (let k = 0; k < 3; k++) { const v = m[k] * o[c & 1 ? 3 : 0] + m[3 + k] * o[c & 2 ? 4 : 1] + m[6 + k] * o[c & 4 ? 5 : 2] + m[9 + k]; b[k] = Math.min(b[k], v); b[k + 3] = Math.max(b[k + 3], v) } put(b[0], b[2], b[3], b[5], b) }
    for (const s of E.M.walls) put(Math.min(s[0], s[2]), Math.min(s[1], s[3]), Math.max(s[0], s[2]), Math.max(s[1], s[3]), [Math.min(s[0], s[2]), s[4], Math.min(s[1], s[3]), Math.max(s[0], s[2]), s[5], Math.max(s[1], s[3])])
    for (const z of E.zones) if (z.ext) for (const b of z.block || []) { const x = b.c.map(p => p[0]), y = b.c.map(p => p[1]), q = [Math.min(...x), b.y0, Math.min(...y), Math.max(...x), b.y1, Math.max(...y)]; put(q[0], q[2], q[3], q[5], q) } }
  free (e) { const d = b => Math.hypot(Math.max(b[0] - e[0], 0, e[0] - b[3]), Math.max(b[1] - e[1], 0, e[1] - b[4]), Math.max(b[2] - e[2], 0, e[2] - b[5])); if (d(this.H) < 40) return 0
    const f = this.W.floor1(e[0], e[2], e[1]); if (!f) return 0; let m = Math.min(R, (e[1] - f.y) * .85 /* slopes */)
    for (let i = cell(e[0] - R); i <= cell(e[0] + R); i++) for (let k = cell(e[2] - R); k <= cell(e[2] + R); k++) for (const b of this.g.get(key(i, k)) || []) { const q = d(b); if (q < m) m = q; if (!m) return 0 } return m }
}

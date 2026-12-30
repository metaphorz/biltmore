// evening.js : the winter evening before the house, after the photograph on Biltmore's own page: warm lamps on the front, one at the foot of every tree, a lit fir by the pool, lanterns along the drives
// These lamps are worked out in the page, not baked: they are only there when it is dark. The scene (src/rooms/r_land.js) takes the places from here
export const FIR = [3.4, 185], GY = -1.05 // lawn
export const BUSHES = Array.from({ length: 11 }, (_, i) => [i, .35 + i * 2 * Math.PI / 11 + .18 * Math.sin(i * 5), 5.0 + 1.1 * Math.sin(i * 7.3), 2.7 + .8 * Math.sin(i * 3.1 + 1)]) // which, angle, distance, height
export const foot = x => [-Math.sign(x) * .75, .95] // from the trunk to its lamp: towards the lawn and the far end of it
export const lanterns = () => { const L = []; for (let z = 55; z < 244; z += 3.6) L.push([-25.5, z], [25.5, z]); for (let x = -21.9; x < 23; x += 3.6) L.push([x, 53.8]); return L }
// lamps for the front: x, y, z, strength, how white (0..1), and the height from which on they count
export const FLOODS = [[-46, -1, 37, 24, 0, -9], [-33, -1, 37, 32, 0, -9], [-20, -1, 37, 34, 0, -9], [-7, -1, 37, 42, .7, -9], [7, -1, 37, 42, .7, -9], [20, -1, 37, 30, .1, -9], [33, -1, 38, 30, 0, -9], [0, 17, 29.5, 34, 1, 18.5]]
// light on the ground from above: a map 128 x 256 over x -62..62, z 24..264, linear, warm
export const GX = -62, GW = 124, GZ = 24, GH = 240
export function groundMap (trees) {
  const W = 128, H = 256, T = new Float32Array(W * H * 4), add = (x, z, r, c, h) => { const n = Math.ceil(r / GW * W), i0 = Math.round((x - GX) / GW * W - .5), j0 = Math.round((z - GZ) / GH * H - .5); for (let j = j0 - n; j <= j0 + n; j++) for (let i = i0 - n; i <= i0 + n; i++) { if (i < 0 || j < 0 || i >= W || j >= H) continue; const dx = GX + (i + .5) / W * GW - x, dz = GZ + (j + .5) / H * GH - z, d2 = dx * dx + dz * dz, e = Math.max(0, 1 - d2 / (r * r)); const v = e * e * h ** 3 / (d2 + h * h) ** 1.5; for (let k = 0; k < 3; k++) T[(j * W + i) * 4 + k] += c[k] * v } }
  for (const [x, z] of trees) add(x + foot(x)[0], z + foot(x)[1], 5, [.50, .30, .13], .9); for (const [x, z] of lanterns()) add(x, z, 2.4, [.09, .045, .016], .5); add(...FIR, 34, [.62, .44, .16], 5.5); for (let x = -44; x <= 40; x += 6) add(x, 27, 26, [.045, .028, .013], 6); return { W, H, T } }

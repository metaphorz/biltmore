// victrola.js : the gramophone of the Third Floor Living Hall, after photograph 382: chest on bun feet, two doors with clipped panels, carved corner blocks, a well with the brass tone arm, the lid leaning back on two stays
import { M4, bez } from './geo.js'
import { M } from './mats.js'
import { mould, box4 } from './oakset.js'
import { rosette } from './plaster.js'
const S0 = 0xff00, S1 = 0xff01, PI = Math.PI
export const LEAN = .38
export const victrola = H => H.lib.get('victrola', g => {
  const W = .37, F = .568, T = 1.045, fr = [[0, 0], [.002, .008], [.009, .011], [.016, .005], [.022, 0]]; g.mat = S0
  for (const x of [-.325, .325]) for (const z of [.06, .535]) { g.push(M4.t(x, 0, z)); g.lathe([[0, 0], [.030, 0], [.046, .010], [.052, .028], [.046, .046], [.030, .054], [.034, .062], [.042, .070], [.042, .082]], 20, { crease: 40 }); g.pop() }
  g.bx(-.405, .080, -.004, .405, .108, .606, .006); g.bx(-.392, .107, .002, .392, .132, .592, .009); g.bx(-.380, .131, .005, .380, .156, .580, .006)
  g.bx(-W, .154, .008, W, .948, F, .003)
  // narrow side panels with a knob on a turned plate, two doors with one frame running over both
  for (const s of [-1, 1]) { mould(g, box4(s * .300 - .054, .190, s * .300 + .054, .892), fr, F); g.push(M4.mul(M4.t(s * .300, .575, F), M4.rx(PI / 2))); g.lathe([[.023, 0], [.023, .003], [.017, .007], [.008, .009], [.007, .018], [.012, .024], [.012, .030], [.007, .035], [0, .036]], 18, { crease: 40 }); g.pop() }
  for (const s of [-1, 1]) { g.bx(s < 0 ? -.226 : .0012, .166, F - .002, s < 0 ? -.0012 : .226, .916, F + .011, .003); g.push(M4.mul(M4.t(s * .022, .572, F + .011), M4.rx(PI / 2))); g.lathe([[.006, 0], [.005, .010], [.0095, .016], [.0095, .021], [.005, .026], [0, .027]], 14, { crease: 40 }); g.pop() }
  mould(g, [[-.178, .374], [.178, .374], [.178, .800], [.136, .858], [-.136, .858], [-.178, .800]], fr, F + .011); mould(g, box4(-.178, .200, .178, .336), fr, F + .011)
  // string, frieze with carved corners and a roundel, rim of the well
  g.bx(-.381, .922, .003, .381, .936, F + .013, .004); g.bx(-.375, .935, .005, .375, .949, F + .007, .003)
  g.bx(-W, .946, F - .022, W, T, F, .002); g.bx(-W, .946, .008, W, T, .030, .002); for (const s of [-1, 1]) g.bx(s < 0 ? -W : W - .022, .946, .030, s < 0 ? -W + .022 : W, T, F - .022, .002)
  for (const s of [-1, 1]) { g.bx(s * .309 - .052, .956, F - .002, s * .309 + .052, 1.036, F + .006, .003); rosette(g, s * .309, .996, .036, F + .006, 4); for (const a of [-1, 1]) for (const b of [-1, 1]) g.ellipsoid(s * .309 + a * .036, .996 + b * .024, F + .007, .010, .008, .005, 10, 6) }
  mould(g, box4(-.243, .955, .243, 1.037), [[0, 0], [.0015, .006], [.007, .008], [.012, .003], [.016, 0]], F); g.push(M4.mul(M4.t(0, .996, F), M4.rx(PI / 2))); g.lathe([[.043, 0], [.043, .007], [.037, .013], [.029, .008], [.023, .013], [.014, .009], [.009, .017], [0, .019]], 26, { crease: 40 }); g.pop()
  g.bx(-.388, T - .001, F - .026, .388, T + .015, F + .018, .004); g.bx(-.388, T - .001, -.004, .388, T + .015, .028, .004); for (const s of [-1, 1]) g.bx(s < 0 ? -.388 : .346, T - .001, .028, s < 0 ? -.346 : .388, T + .015, F - .026, .004)
  // turntable, tone arm
  g.push(M4.t(-.02, .949, .32)); g.mat = M.black; g.lathe([[.155, 0], [.155, .012], [.150, .016], [.02, .017], [.006, .019], [.004, .030], [0, .031]], 40, { crease: 35 }); g.pop()
  g.mat = S1; g.tube(bez([-.10, .955, .13], [-.10, 1.075, .13], [-.075, 1.082, .17], [.015, 1.072, .205], 14), t => .0165 - .003 * t, 14, {}); g.tube(bez([.015, 1.072, .205], [.050, 1.070, .222], [.075, 1.080, .250], [.105, 1.040, .285], 12), .0125, 14, {}); g.ellipsoid(.018, 1.072, .206, .019, .017, .019, 14, 9)
  g.push(M4.mul(M4.t(.118, 1.018, .298), M4.mul(M4.ry(.6), M4.rx(PI / 2 - .5)))); g.lathe([[0, -.008], [.026, -.008], [.029, -.004], [.029, .006], [.024, .010], [0, .011]], 24, { crease: 35 }); g.pop()
  // the lid on its long hinge, two stays
  g.bx(-.335, T + .012, .024, .335, T + .019, .034, .002)
  g.mat = S0; g.push(M4.mul(M4.t(0, T + .018, .020), M4.rx(-LEAN))); g.bx(-.388, 0, -.034, .388, .590, 0, .006); g.bx(-.396, -.004, -.026, .396, .598, -.010, .006); mould(g, box4(-.388, .002, .388, .590), [[0, 0], [.001, .010], [.010, .012], [.016, .004], [.020, 0]], 0); g.pop()
  g.mat = S1; const c = Math.cos(LEAN), n = Math.sin(LEAN); for (const s of [-1, 1]) { const b = [s * .336, T + .016, .150], e = [s * .336, T + .018 + .205 * c + .010 * n, .020 - .205 * n + .010 * c]; g.tube([b, e], .0042, 10, {}); g.ellipsoid(...b, .009, .006, .009, 10, 6); g.ellipsoid(...e, .011, .009, .009, 10, 6); g.tube([[e[0] - .014, e[1] + .004, e[2]], [e[0] + .014, e[1] + .004, e[2]]], .0036, 8, {}) }
  return { foot: [-.405, 0, .405, .606] } })

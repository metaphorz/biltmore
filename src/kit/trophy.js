// trophy.js : mounted heads after the photographs int 018 (Banquet Hall), 004, 053 (Billiard Room), 220 (Gun Room): carved as distance fields, antlers as tubes.
// Back on the wall at z = 0, looking along +z, y 0 about the middle of the neck. Slots: 0 shield (small heads only), 1 fur (its lightest colour), 2 antler or horn
import { M } from './mats.js'
import { rng } from './geo.js'
import { thru } from './skin.js'
import * as SC from './sculpt.js'
const { S, net, rot } = SC, U = SC.smin, X = SC.smax, { ell: E, cap: C, box: B } = S, S0 = 0xff00, S1 = 0xff01, S2 = 0xff02
const ss = (a, b, v) => { v = Math.min(1, Math.max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v) }, h1 = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s) }, G = v => { v = Math.max(0, Math.min(255, Math.round(Math.pow(Math.max(0, v), .4545) * 255))); /* v = share of the light colour that remains */ return v << 16 | v << 8 | v }
// wisps of hair: s across, t along the fall; 0 in the furrows, 1 on the crest
const wisp = (s, t, w, L, q) => { const a = (s + .3 * w * Math.sin(t * 5 / L + q)) / w, i = Math.floor(a), v = (t / L + h1(i * 3.1 + q)) % 1, u = a - i - .5; return Math.max(0, 1 - (u / (.55 - .3 * v * v)) ** 2) * (.35 + .65 * v) }
// k size, L length of the face, m muzzle, nk neck breadth, mane, tilt of the face, ear [length, breadth], eye
const KIND = {
  elk: { k: 1.28, L: 1, m: 1, nk: 1.06, mane: .02, tilt: .5, ear: [.2, .05], dark: .42 },
  stag: { k: 1.1, L: .96, m: .95, nk: .96, mane: .016, tilt: .5, ear: [.18, .048], dark: .6 },
  deer: { k: .86, L: .9, m: .86, nk: .8, mane: .004, tilt: .46, ear: [.19, .052], dark: .82, shield: 1 },
  ante: { k: .76, L: .9, m: .8, nk: .74, mane: .003, tilt: .5, ear: [.17, .036], dark: .8, shield: 1 },
  ram: { k: .92, L: .86, m: 1.02, nk: 1.0, mane: .02, tilt: .62, ear: [.11, .034], dark: .8, shield: 1 },
  moose: { k: 1.42, L: 1.28, m: 1.3, nk: 1.1, mane: .012, tilt: .62, ear: [.2, .058], dark: .6, moose: 1 },
  boar: { k: 1.05, L: 1.02, m: .9, nk: 1.12, mane: .03, tilt: .3, ear: [.12, .045], dark: .7, boar: 1, shield: 1 }
}
const HC = [0, .2, .37]
const field = o => { const { L, m, nk } = o, fw = (y, z) => [0, HC[1] + y * Math.cos(o.tilt) - z * Math.sin(o.tilt), HC[2] + y * Math.sin(o.tilt) + z * Math.cos(o.tilt)]
  return q0 => {
    const p = [Math.abs(q0[0]), q0[1], q0[2]], n = [p[0] / (nk * .9), p[1], p[2]]
    // neck: from the wall forward and up, deeper than broad, with a flared cape
    let d = S.path(n, [[0, -.26, -.06], [0, -.13, .1], [0, .03, .22], [0, .15, .31]], t => (.205 - .098 * t) * (o.boar ? 1.06 : 1), .06)
    d = U(d, E(n, [0, -.3, -.02], [.2, .22, .13]), .09)
    if (o.moose) d = U(d, E(n, [0, .1, .05], [.13, .2, .16]), .1)
    if (o.mane) { const an = Math.atan2(q0[0], q0[1] + .45 - q0[2] * 1.1), t = p[1] * -.8 + p[2] * -.3 + 2, u = ss(.34, .16, p[2] + p[1] * .55), hair = Math.max(wisp(an * .2, t, .042, .13, 1), .7 * wisp(an * .2 + .02, t + .05, .042, .13, 7)); d -= o.mane * (hair - .35) * u }
    // head in its own frame: y up from the forehead, z along the nose
    const h = rot(q0, HC, 0, o.tilt); h[1] -= HC[1]; h[2] -= HC[2]; const f = [Math.abs(h[0]), h[1], h[2]]
    let k
    if (o.boar) {
      k = E(f, [0, 0, 0], [.115, .12, .15]); k = U(k, C(f, [0, -.005, .08], [0, -.035, .4 * L], .078, .043), .06); k = U(k, E(f, [.06, -.06, .03], [.05, .075, .1]), .05); k = U(k, C(f, [.02, -.085, .1], [.01, -.075, .34 * L], .035, .022), .03)
      k = U(k, E(f, [0, -.03, .405 * L], [.05, .045, .022]), .02); k = U(k, E(f, [.055, .055, .09], [.03, .02, .05]), .03); k = X(k, -E(f, [.02, -.03, .43 * L], [.011, .015, .02]), .005); k = X(k, -B(f, [0, -.075, .3 * L], [.07, .004, .12], .003), .01); k = X(k, -E(f, [.09, .03, .1], [.02, .016, .022]), .01)
    } else {
      k = E(f, [0, 0, -.015], [.073, .077, .105]); k = U(k, C(f, [0, .012, .05], [0, -.012, .25 * L], .05, .031 * m), .045)
      k = U(k, E(f, [0, -.03, .27 * L], [.04 * m, .038 * m, .055 * m]), .035); k = U(k, E(f, [.04, -.045, .035], [.033, .06, .075]), .045); k = U(k, C(f, [.017, -.082, .04], [.009, -.062 * m, .245 * L], .028, .0175 * m), .03)
      k = U(k, E(f, [0, -.068 * m, .275 * L], [.021 * m, .013 * m, .026]), .012); k = U(k, E(f, [.046, .036, .05], [.026, .017, .04]), .028)
      if (o.moose) { k = U(k, E(f, [0, -.03, .27 * L], [.062, .062, .085]), .05); k = U(k, E(f, [0, -.06, .32 * L], [.058, .045, .045]), .03) }
      k = X(k, -E(f, [.022 * m, -.018 * m, .322 * L + (o.moose ? .04 : 0)], [.009 * m, .012 * m, .013]), .006); k = X(k, -B(f, [0, -.05 * m, .27 * L], [.06, .0026, .075], .002), .008); k = X(k, -E(f, [.076, .017, .06], [.022, .018, .026]), .012); k = X(k, -E(f, [.055, -.004, .105], [.012, .008, .022]), .012)
      if (/elk|stag|deer|moose|ante|ram/.test(o.name)) k = U(k, C(f, [.036, .07, -.012], [.044, .1, -.028], .024, .021), .02)
    }
    d = U(d, k, .05)
    if (o.moose) d = U(d, C(p, fw(-.09, .1), [0, -.17, .4], .03, .016), .04)
    return Math.max(d, -p[2] + .002)
  } }
// colour: dark mane, paler flanks, pale ring round eye and chin, black nose; streaks along the hair
const paint = o => (p, N) => { const h = rot(p, HC, 0, o.tilt), y = h[1] - HC[1], z = h[2] - HC[2], x = Math.abs(p[0]), n = .5 + .5 * Math.sin(x * 260 + p[1] * 47 + 3 * Math.sin(p[1] * 31 + p[2] * 23)), neck = ss(.3, .1, p[2] + p[1] * .5)
  let c = o.dark * (1 - .42 * neck) * (.8 + .2 * n); c *= 1 - .25 * ss(-.2, .6, -N[1]) * (o.name === 'deer' || o.name === 'ante' ? 0 : 1); const white = /deer|ante/.test(o.name)
  if (white) c = Math.max(c, .98 * ss(.03, -.03, y + .055) * ss(.0, .05, z) * ss(.4, .2, z), .95 * ss(-.35, -.65, N[1]) * neck); if (o.name !== 'boar') { c = Math.max(c, (white ? .95 : .72) * ss(.034, .02, Math.hypot(x - .068, (y - .018) * 1.2, z - .058)), (white ? .95 : .66) * ss(.05, .035, Math.abs(z - .225 * o.L)) * ss(-.0, -.04, y)) }
  const nz = o.boar ? ss(.39 * o.L, .4 * o.L, z) * .55 : ss(.295 * o.L, .315 * o.L, z) * ss(-.055 * o.m, -.03 * o.m, y); c *= 1 - .88 * nz; return G(c) }
const ears = (g, o) => { const [l, w] = o.ear, a0 = o.boar ? [.075, .29, .29] : [.066, .262, .315]; for (const s of [-1, 1]) for (const back of [0, 1]) { g.mat = S1; const dir = o.boar ? [s * .35, .85, -.1] : [s * .86, .4, -.22], n = Math.hypot(...dir), d = dir.map(v => v / n), up = [-s * d[1], s * d[0] * s * s, 0]; const side = [d[1] * -s, Math.abs(d[0]), .1], nn = [0, 0, 1]
  g.grid(10, 6, (u, v) => { const t = u, b = w * Math.pow(Math.sin(Math.PI * Math.min(1, .12 + t * .88)), .75) * (1 - .25 * t), e = (v - .5) * 2, cup = (1 - e * e) * -.034 * Math.sin(Math.PI * Math.min(1, .2 + .8 * t)) - (back ? .006 : 0); g.tint = back ? G(o.dark * .72) : G(.3 + .5 * Math.abs(e)); return [a0[0] * s + d[0] * l * t + side[0] * b * e, a0[1] + d[1] * l * t + side[1] * b * e, a0[2] + d[2] * l * t + cup + .012 * e * e + side[2] * b * e] }, { inv: (s > 0) === !!back }) } g.tint = 0xffffff }
// horn and antler: brown at the root, pale at the tips
const tine = (g, P, r0, r1, o = {}) => { const Q = thru(P, o.k || 5), c0 = o.c0 ?? .62, c1 = o.c1 ?? 1; g.mat = S2; g.tube(Q, t => { const c = c0 + (c1 - c0) * t * t; g.tint = G(c); return (r0 + (r1 - r0) * Math.pow(t, o.e || .8)) * (o.ring ? 1 + o.ring * Math.abs(Math.sin(t * (o.n || 60))) : 1 + .05 * Math.sin(t * 47 + r0 * 900)) }, o.seg || 8, { caps: true }); g.tint = 0xffffff }
const sideOf = (s, j) => P => P.map(([x, y, z], i) => [s * x * (1 + j * .06), y * (1 + (y > .4 ? j * .04 * s : 0)), z + j * .012 * i * s])
function antlers (g, name, o, R) {
  const j = (R() - .5) * 2, at = (P, t) => { const Q = thru(P, 8), i = t * (Q.length - 1), a = Math.floor(i), f = i - a, b = Math.min(Q.length - 1, a + 1); return Q[a].map((v, q) => v + (Q[b][q] - v) * f) }
  for (const s of [-1, 1]) { const m = sideOf(s, j), T = (beam, t, d, r, o2) => { const a = at(beam, t), P = [a, ...d.map(v => a.map((c, q) => c + v[q]))]; tine(g, m(P), r, .0035, { c0: .7, c1: 1.0, ...o2 }) }
    if (name === 'elk' || name === 'stag') { const e = name === 'elk', b = e ? [[.043, .295, .345], [.095, .39, .275], [.2, .56, .18], [.32, .78, .11], [.4, 1.0, .11], [.41, 1.2, .19], [.36, 1.34, .29]] : [[.043, .295, .345], [.095, .4, .275], [.19, .56, .2], [.27, .74, .18], [.29, .9, .22]]
      tine(g, m(b), e ? .0245 : .021, e ? .006 : .011, { c0: .5, c1: .92 }); g.mat = S2; g.tint = G(.55); g.ellipsoid(s * .044, .3, .343, .034, .014, .032, 12, 6); g.tint = 0xffffff
      T(b, .03, [[.012, .015, .13], [.05, .08, .25], [.06, .19, .31]], .014); T(b, .12, [[.05, .01, .12], [.1, .09, .23], [.1, .19, .27]], .013); T(b, .42, [[.08, .02, .1], [.13, .1, .2], [.13, .2, .24]], .012)
      if (e) { T(b, .64, [[.09, .05, .08], [.14, .16, .14], [.13, .27, .16]], .012); T(b, .82, [[.07, .06, -.02], [.12, .17, -.01], [.11, .26, .02]], .01) } else { T(b, .97, [[-.02, .07, .03], [-.06, .15, .07]], .011); T(b, .97, [[.05, .06, .02], [.11, .13, .03]], .011); T(b, .95, [[.03, .08, -.05], [.05, .16, -.08]], .01) } }
    if (name === 'deer') { const b = [[.036, .285, .345], [.08, .36, .27], [.17, .44, .24], [.24, .5, .32], [.24, .54, .44], [.18, .56, .52]]; tine(g, m(b), .0165, .005, { c0: .55 }); T(b, .1, [[-.005, .05, .05], [-.01, .11, .07]], .008); T(b, .42, [[.01, .1, .0], [.0, .19, .02]], .0105); T(b, .63, [[.01, .1, .0], [-.01, .18, .0]], .01); T(b, .82, [[.0, .07, .0], [-.02, .13, .01]], .008) }
    if (name === 'ante') tine(g, m([[.03, .285, .345], [.045, .38, .29], [.085, .5, .255], [.095, .6, .29], [.06, .69, .33]]), .0185, .004, { c0: .3, c1: .5, ring: .16, n: 70, k: 8, seg: 9 })
    if (name === 'ram') { const P = Array.from({ length: 15 }, (_, i) => { const t = i / 14, a = -.5 + t * 7.1, r = .142 - .045 * t; return [.045 + .17 * t ** .8, .152 + r * Math.cos(a), .3 - r * Math.sin(a) + .02 * t] }); tine(g, m(P), .046, .007, { c0: .62, c1: .5, ring: .13, n: 78, k: 5, seg: 10, e: 1.3 }) }
    if (name === 'boar') { const f = (x, y, z) => { const c = Math.cos(o.tilt), q = Math.sin(o.tilt); return [x, HC[1] + y * c - z * q, HC[2] + y * q + z * c] }; tine(g, m([f(.045, -.075, .25), f(.075, -.06, .28), f(.085, -.015, .285), f(.078, .025, .265)]), .012, .002, { c0: 1, c1: 1 }); tine(g, m([f(.045, -.06, .22), f(.066, -.035, .235), f(.07, .0, .225)]), .01, .003, { c0: .95, c1: 1 }) }
    if (name === 'moose') { // a short stem, a broad hollow shovel with fingers along its edge
      tine(g, m([[.05, .285, .345], [.15, .31, .32], [.25, .34, .31]]), .026, .024, { c0: .55, c1: .62 }); const A = u => [.24 + .5 * u - .06 * u * u, .335 + .05 * u + .27 * u * u, .31 - .12 * u - .03 * u * u], w = u => .028 + .112 * Math.pow(Math.sin(Math.PI * Math.min(1, .05 + u * .8)), .9), up = u => { const d = [-.42 * (.2 + u * .5), .5, .28 - .75 * u], n = Math.hypot(...d); return d.map(v => v / n) }
      g.mat = S2; g.grid(16, 16, (u, v) => { const a = A(u), q = up(u), e = v * Math.PI * 2, c = Math.cos(e), k = Math.sin(e), th = .008 + .012 * (1 - u), dish = -.05 * (1 - c * c) + .02; g.tint = G(.6 + .3 * u); return m([[a[0] + q[0] * w(u) * c + th * k * .35, a[1] + q[1] * w(u) * c - th * k * .4, a[2] + q[2] * w(u) * c + th * k + dish * .7]])[0] }, { inv: s > 0 })
      for (const [u, c, l, x] of [[.04, 1, .2, -.1], [.2, 1, .17, .05], [.36, 1, .15, .1], [.52, 1, .15, .15], [.67, 1, .14, .25], [.81, 1, .13, .4], [.93, .8, .12, .7], [.97, .05, .11, 1.1], [.93, -.8, .08, 1.3], [.02, .3, .24, -.9]]) { const a = A(u), q = up(u), on = f => [a[0] + q[0] * w(u) * c * f, a[1] + q[1] * w(u) * c * f, a[2] + q[2] * w(u) * c * f - .035 * (1 - c * c * f * f) + .016], b = on(.97), d = [q[0] * c + x * .8, q[1] * c + x * .5, q[2] * c - .1 * x], n = Math.hypot(...d), e = f => b.map((v, i) => v + d[i] / n * l * f), Q = thru(m([on(.3), on(.65), b, e(.5), e(1).map((v, i) => v + [0, .03, .02][i])]), 4)
        g.tube(Q, t => { g.tint = G(.72 + .28 * t * t); return t < .45 ? .004 + .019 * ss(0, .45, t) : .0035 + .0195 * (1 - (t - .45) / .55) ** .8 }, 8, { caps: true }); g.tint = 0xffffff } }
  } }
const make = (H, k, seed, fine) => H.lib.get(`trophy|${k}|${seed}${fine ? '' : '|lo'}`, g => { const o = { ...KIND[k], name: k }, R = rng(seed * 31 + 5), low = fine ? make(H, k, seed, 0) : 0; g.push([o.k, 0, 0, 0, o.k, 0, 0, 0, o.k, 0, 0, 0])
  if (o.shield) { g.mat = S0; const P = [[0, -.52], [.13, -.44], [.215, -.28], [.235, -.08], [.2, .06], [.12, .11], [0, .15], [-.12, .11], [-.2, .06], [-.235, -.08], [-.215, -.28], [-.13, -.44]]; g.extrude(P, null, 0, .03, { bevel: .012 }) }
  g.mat = S1; net(g, field(o), [-.34, -.6, 0], [.34, .44, .37 + .5 * o.L], (fine ? .0125 : .03) / (o.k > 1.3 ? 1.15 : 1), { tint: paint(o) })
  // eyes: dark and shining
  g.mat = M.glassK; g.tint = 0xffffff; const c = Math.cos(o.tilt), q = Math.sin(o.tilt), ey = o.boar ? [.083, .03, .098, .012] : [.0585, .017, .06, .0165]; for (const s of [-1, 1]) g.ellipsoid(s * ey[0], HC[1] + ey[1] * c - ey[2] * q, HC[2] + ey[1] * q + ey[2] * c, ey[3], ey[3], ey[3], fine ? 12 : 6, fine ? 8 : 4)
  ears(g, o); antlers(g, k, o, R); g.pop(); return { foot: null, lod: fine ? [low, 9] : undefined } })
export const trophy = (H, k = 'stag', seed = 1) => make(H, k, seed, 1)
const FUR = { moose: 0x54463a, elk: 0x7c6a54, stag: 0x86705a, deer: 0xb48858, ante: 0xb08a5c, ram: 0xb8a68c, boar: 0x5a4a3e }
export const TR = (kind = 'stag', horn = 0xb09468) => [[M.oakDk, 0xffffff], [M.fur, FUR[kind] ?? kind], [M.bone, horn]]

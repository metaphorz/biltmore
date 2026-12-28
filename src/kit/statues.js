// statues.js : the house's own sculptures
import { S, smin, sculpt, rot } from './sculpt.js'
import { thru } from './skin.js'
const st = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t) }, L = Math.hypot
// fountain of the Winter Garden, after Karl Bitter's "Boy Stealing Geese" (photographs 013, 410): a boy in a short tunic hugs a goose whose neck
// stretches straight up past his head, a second goose lies at his feet. bronze, 1.5 m high, looks along +z
export const boy = H => sculpt(H, 'boygeese4', boyF(), [-.52, -.06, -.36], [.6, 1.56, .42], .0155, { foot: null })
// a wing: leading edge from the joint, feathers fan from pointing outwards to hanging down. o origin, e1 outwards, e2 up; size s
const wing = (p, o, e1, e2, s, a0, a1, n) => { const e3 = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]], q = [p[0] - o[0], p[1] - o[1], p[2] - o[2]], u = (q[0] * e1[0] + q[1] * e1[1] + q[2] * e1[2]) / s, v = (q[0] * e2[0] + q[1] * e2[1] + q[2] * e2[2]) / s, w = (q[0] * e3[0] + q[1] * e3[1] + q[2] * e3[2]) / s, bend = w + .35 * u * u, P = [u, v, 0]; let d = S.cap(P, [0, 0, 0], [.42, .16, 0], .1, .07), h = .045
  for (let i = 0; i < n; i++) { const t = i / (n - 1), a = a0 + (a1 - a0) * t, bx = .42 - .36 * t, by = .15 - .12 * t, l = .60 - .2 * t, f = S.cap(P, [bx, by, 0], [bx + l * Math.cos(a), by + l * Math.sin(a), 0], .085, .056); if (f < d) { d = f; h = .03 + .024 * Math.min(1, Math.max(0, -f / .06)) } } return Math.max(d, Math.abs(bend) - h) * s * .8 }
const NECK = thru([[.03, .97, .15], [.075, 1.1, .165], [.088, 1.2, .15], [.062, 1.3, .14], [.052, 1.39, .15]], 4), NECK2 = thru([[-.25, .22, .14], [-.33, .28, .19], [-.395, .255, .235], [-.42, .16, .265]], 4)
function boyF () {
  const hd = [-.03, 1.125, .035], hp = p => rot(p, hd, 1, .55)
  return p => {
    const an = Math.atan2(p[2] - .0, p[0])
    // rock
    let d = S.ell(p, [0, .03, .01], [.33, .115, .27]) + .014 * Math.sin(p[0] * 21 + 1) * Math.sin(p[2] * 19 + p[1] * 9) + .006 * Math.sin(p[0] * 47 + p[2] * 31) * Math.sin(p[1] * 60 + p[2] * 24); d = smin(d, S.ell(p, [.14, .1, -.06], [.12, .07, .12]), .05)
    // legs and feet: weight on the left leg, right one set back
    const leg = (h, k, a, f, s) => { let e = S.cap(p, h, k, .07, .047); e = smin(e, S.cap(p, k, a, .045, .029), .03); e = smin(e, S.ell(p, [(k[0] + a[0]) / 2, (k[1] + a[1]) / 2 + .03, (k[2] + a[2]) / 2 - .012], [.043, .07, .046]), .03); e = smin(e, S.cap(p, [a[0], a[1] - .035, a[2] - .012], f, .029, .024), .025); return e }
    d = smin(d, leg([.055, .6, 0], [.07, .39, .035], [.065, .2, -.015], [.085, .155, .085]), .012); d = smin(d, leg([-.055, .6, 0], [-.115, .41, .07], [-.15, .215, -.05], [-.175, .165, .045]), .012)
    // body
    let b = smin(S.ell(p, [0, .66, 0], [.103, .085, .085]), S.ell(p, [0, .755, .018], [.097, .105, .088]), .06); b = smin(b, S.ell(p, [0, .87, 0], [.107, .105, .08]), .06); b = smin(b, S.cap(p, [-.1, .935, -.005], [.1, .95, -.005], .046), .05); b = smin(b, S.cap(p, [0, .95, 0], [-.015, 1.04, .015], .042, .038), .035)
    // short tunic, belted, blown to one side
    const t = st(.98, .47, p[1]), t2 = Math.max(0, (.78 - p[1]) / .3), cx = .035 * t2 * t2, cz = -.035 * t2 * t2, r = L(p[0] - cx, (p[2] - cz) * 1.12), a2 = Math.atan2(p[2] - cz, p[0] - cx), R = .112 + .012 * t + .062 * Math.pow(t2, 1.15) + (.0035 + .011 * Math.min(1, t2 * 1.4)) * Math.sin(a2 * 10 + Math.sin(p[1] * 9 + a2 * 2) * .9) + .004 * Math.sin(a2 * 23 + p[1] * 12), hem = .485 + .02 * Math.sin(a2 * 3 + 1); let q = Math.max((r - R) * .8, p[1] - .93 + .5 * Math.max(0, .02 - p[0]) , hem - p[1]); q = Math.max(q, -Math.max((r - R + .03) * .8, p[1] - .515)); b = smin(b, q, .012); b = smin(b, S.tor(p, [0, .775, .006], .112, .011), .01)
    d = Math.min(d, b)
    // head: curls, brow, nose, cheeks, open mouth
    const h = hp(p), x = h[0] - hd[0], y = h[1] - hd[1], z = h[2] - hd[2], H = [x, y, z], X = [Math.abs(x), y, z]
    let e = smin(S.ell(H, [0, .012, 0], [.074, .084, .082]), S.ell(H, [0, -.042, .032], [.047, .044, .046]), .035); e = smin(e, S.sph(X, [.033, -.024, .052], .024), .02); e = Math.min(e, 9); e = smin(e, S.ell(X, [.028, .022, .071], [.026, .009, .012]), .012); e = Math.max(e, -S.ell(X, [.029, .004, .084], [.015, .009, .011])); e = Math.min(e, S.sph(X, [.028, .004, .07], .0125)); e = smin(e, S.cap(H, [0, .014, .076], [0, -.017, .09], .007, .012), .012); e = Math.max(e, -S.ell(H, [0, -.046, .08], [.017, .008, .013])); e = smin(e, S.ell(X, [.074, -.005, .0], [.011, .021, .014]), .008)
    const cu = Math.max(S.ell(H, [0, .03, -.014], [.089, .088, .09]) + .008 * Math.sin(x * 120 + Math.sin(y * 70)) * Math.sin(y * 105 + z * 60), z - .046 - Math.max(0, y - .035) * 1.6, -.075 - y); e = smin(e, cu, .012); d = smin(d, e, .02)
    // arms round the goose
    d = smin(d, S.cap(p, [-.125, .925, 0], [-.185, .80, .085], .041, .034), .03); d = smin(d, S.cap(p, [-.185, .80, .085], [-.02, .79, .215], .034, .024), .02); d = smin(d, S.ell(p, [.005, .795, .225], [.034, .022, .02]), .02); d = smin(d, S.cap(p, [.125, .94, -.005], [.215, .87, .085], .041, .034), .03); d = smin(d, S.cap(p, [.215, .87, .085], [.09, .945, .19], .034, .024), .02); d = smin(d, S.ell(p, [.07, .955, .2], [.026, .03, .02]), .02)
    // goose in his arms
    const g = rot(p, [.045, .87, .15], 2, .2); let o = S.ell(g, [.045, .87, .15], [.074, .155, .078]) + .003 * Math.sin(g[1] * 70 + Math.sin(g[0] * 60) * 2); o = smin(o, S.path(p, NECK, u => .048 - .021 * Math.min(1, u * 1.7), .012), .04); o = smin(o, S.cap(p, [.052, 1.395, .15], [.045, 1.425, .16], .028, .023), .015); o = smin(o, S.cap(p, [.04, 1.435, .163], [.02, 1.505, .172], .014, .005), .008); o = smin(o, S.cap(p, [.052, 1.435, .165], [.066, 1.5, .182], .012, .004), .008); o = smin(o, S.cap(p, [.075, .76, .15], [.115, .63, .15], .05, .018), .04); for (const f of [0, .05]) o = smin(o, S.cap(p, [.02 + f, .74, .2], [-.005 + f, .64, .235], .011, .009), .012)
    d = Math.min(d, o); d = Math.min(d, wing(p, [.12, .985, .1], [.93, .16, -.33], [-.11, .98, .16], .46, .12, -1.85, 11)); d = Math.min(d, wing(p, [-.03, 1.0, .1], [-.86, .42, -.29], [.45, .89, -.05], .32, .55, -1.4, 9))
    // second goose crouching at his feet
    let k = S.ell(rot(p, [-.17, .2, .12], 1, -.4), [-.17, .2, .12], [.135, .075, .08]); k = smin(k, S.path(p, NECK2, u => .04 - .015 * u, .012), .035); k = smin(k, S.ell(p, [-.425, .15, .27], [.024, .03, .025]), .015); k = smin(k, S.cap(p, [-.43, .135, .28], [-.45, .09, .3], .012, .004), .008); k = smin(k, S.cap(p, [-.06, .2, .07], [.04, .17, .0], .045, .015), .03); d = Math.min(d, k); d = Math.min(d, wing(p, [-.2, .24, .11], [-.55, .5, -.67], [.5, .83, .2], .32, .6, -1.3, 9)); return d
  }
}

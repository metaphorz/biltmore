// suite.js : furnish a whole bedroom from a short list. suite(H, r, {...}) ; mantel({...}) = a marble fireplace with a mirror or a picture above it
import { M4, TAU } from './geo.js'
import { M } from './mats.js'
import { mt, onWall } from './finish.js'
import { stage } from './set.js'
import * as RM from './room.js'
import * as DC from './decor.js'
import * as F1 from './furn.js'
import * as F2 from './furn2.js'
import * as LP from './lamps.js'
import * as SV from './service.js'
const WT = 0xffffff, S1 = 0xff01
const sl = (a, b, c = ['brass', WT]) => [a, b, c].map(v => { const [m, t] = mt(v); return [m, t] })
export function mantel (o = {}) {
  const { over = 'mirror', oh = 1.15, ow = 1.0, garn = 'gold', st = 'classic', mat = 'marbleW', slip = 'marbleG', wall, frame = 'gilt', ...rest } = o, sh = rest.sh ?? 1.28
  return { w: 1.0, h: .92, st, mat, jw: .2, sh, d: .16, slip: [.11, slip], in: 'iron', ak: 'ball', hearth: [1.9, .55, mat], ...rest, over (H, r, f) {
    const F = (x, y, d) => f.at(x, y, d); if (over === 'mirror') H.put(r.z, F2.mirror(H, ow, oh, { st: o.mst || 'arch', fr: .09, crest: .22 }), F(0, sh + .06, .03), [[M.gold, WT]], { solid: false }); else if (over) DC.hang(H, r, 0, 0, 0, over, { h: oh, fr: frame, mount: frame === 'black' ? .06 : 0, F: F(0, sh + .14 + oh / 2 + (frame === 'black' ? .06 : 0), .02) })
    H.put(r.z, F2.mantelClock(H, { h: .34 }), F(0, sh + .005, .1), sl(garn === 'gold' ? 'gold' : 'mahog', 'porc'), { solid: false }); for (const s of [-1, 1]) { H.put(r.z, DC.vase(H, { k: o.vase || 'urn', h: .24, solid: 1 }), F(s * .42, sh + .005, over && over !== 'mirror' ? .152 : .125), [[M.china, o.vt ?? WT], [M.gold, WT]], { solid: false }); if (!o.nocandle) H.put(r.z, LP.candles(H, { n: 1, h: .26 }), F(s * .62, sh + .005, .1), sl(garn === 'gold' ? 'gold' : 'silver', 'porc'), { solid: false }) } } }
}
// one room, several cloths: pieces without a cloth of their own take companions of the main one (plain velvet a shade deeper, a small pattern a shade lighter, a stripe)
const mixc = (a, b, k) => [16, 8, 0].reduce((v, s) => v | Math.round((a >> s & 255) * (1 - k) + (b >> s & 255) * k) << s, 0)
const DEEP = { chintz: 0x8c4c40, toile: 0x7c3a38, needle: 0x74452f, louis: 0x742636, verd: 0x46563a, geo: 0x66683f, vine: 0x8c6230, swag: 0x7a2c30, wpaper: 0x7a6a50 }, PLAIN = ['velvet', 'silk', 'linen', 'leather']
export const companions = (C, id = '') => { const [n, t] = Array.isArray(C) ? C : [C, WT], base = DEEP[n] && t === WT ? DEEP[n] : t, h = [...id].reduce((a, c) => a * 31 + c.charCodeAt(0) >>> 0, 7), lt = mixc(base, 0xf0e6d2, .5), dk = mixc(base, 0x20140c, DEEP[n] && t === WT ? .08 : .34), small = ['paisley', 'sprig'][h % 2]
  return PLAIN.includes(n) ? { main: C, deep: C, small: ['damask', mixc(base, 0xf0e6d2, .16)], stripe: ['stripe', lt], cover: [['damask', mixc(base, 0xf0e6d2, .3)], [small, lt], ['silk', lt]][h % 3] } : { main: C, deep: ['velvet', dk], small: [small, lt], stripe: ['stripe', lt], cover: [[small, lt], ['silk', mixc(base, 0xf0e6d2, .62)], ['stripe', lt]][h % 3] } }
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b)
// o { wood, cloth, metal, cur, rugs, bed:[px,py,opts,cover,canopy], night:[[px,py]], lamp, items:[[kind,px,py,deg|null,opts]], art:[[px,py,yc,name,h,fr]], sc:[[px,py]…]|{…}, hang:[px,py,mesh,slots,y] }
export function suite (H, r, o) {
  const q = stage(H, r), W = o.wood || 'mahog', C = o.cloth || 'velvet', B = o.metal || 'brass', S = (c = C, w = W) => sl(w, c, B), SX = o.shade ?? 0xf6e6c4, F0 = {}, CO = companions(C, r.id)
  if (o.cur !== null) q.curtains({ cloth: C, up: .3, w: .28, cover: .27, tie: .5, sheer: 1, off: .06, ...(o.cur || {}) }); for (const [x, y, w, l, n, d = 0] of o.rugs || []) q.rug(x, y, w, l, n, d)
  if (o.bed) for (const [px, py, b = {}, cov0 = C, can = cov0] of Array.isArray(o.bed[0]) ? o.bed : [o.bed]) { const cov = same(cov0, C) && o.plain !== 1 ? CO.cover : cov0; const { off = .05, ...bo } = b; F0.bed = q.wall(F2.bed(H, { w: 1.5, l: 2.08, st: 'panel', hh: 1.3, mh: .7, ...bo }), px, py, sl(b.wood || W, cov, can), 0, off, { solid: true }) }
  const lamp = (F, x, y, z, k = o.lamp || {}) => q.on(F, RM.TL(H, { body: k.body || 'jar', h: k.h || .5, i: k.i || 2.2 }), x, y, z, [[M[B] ?? M.brass, WT], [M.shade, SX], [M[k.m || 'china'], k.t ?? WT]])
  for (const [px, py, k = {}] of o.night || []) RM.night(H, q, px, py, S('leather'), { lamp: { body: (o.lamp || {}).body || 'jar' }, shade: SX, btint: (o.lamp || {}).t, body: (o.lamp || {}).m, ...k })
  const kit = {
    chest: k => { const F = put(k, F2.chest(H, { w: 1.12, d: .52, h: .95, rows: 4, st: 'serp', ...k.o }), S(k.top || 'leather')); if (k.mir !== 0) q.on(F, F2.mirror(H, .52, .64, { st: 'oval', fr: .05 }), 0, (k.o?.h || .95) + .01, .08, sl(W, C)); for (const x of [-.38, .38]) q.on(F, DC.vase(H, { k: 'bal', h: .24, solid: 1 }), x, (k.o?.h || .95) + .005, .24, [[M.china, k.vt ?? WT], [M.china, WT]]); return F },
    high: k => put(k, F2.cab(H, { w: 1.08, d: .53, parts: [{ h: .84, k: 'drawers', rows: 3 }, { h: .98, k: 'drawers', rows: 4, d: .47, w: 1.0 }], corn: .09, feet: 'br', ped: k.ped, ...k.o }), S()),
    robe: k => put(k, RM.armoire(H, { w: 1.45, h: 2.2, d: .56, ...k.o }), S(k.c || C)),
    press: k => put(k, F2.cab(H, { w: 1.3, d: .56, parts: [{ h: .5, k: 'drawers', rows: 2, n: 2 }, { h: 1.4, k: 'doors', n: 2, raise: 1, d: .52, w: 1.24 }], corn: .1, feet: 'br', ...k.o }), S()),
    case: k => put(k, F2.cab(H, { w: 1.2, d: .4, parts: [{ h: .62, k: 'doors', n: 2 }, { h: 1.15, k: 'glass', n: 2, fill: k.fill || 'books', bars: [2, 3], d: .34, w: 1.14 }], corn: .1, feet: 'plinth', seed: k.seed || 3, ...k.o }), S()),
    desk: k => { const F = put(k, F2.desk(H, { w: 1.2, d: .64, h: .77, leg: k.leg || 'cab', top: 1, ped: 0, ...k.o }), S(k.lt ? ['leather', k.lt] : ['leather', 0x4a5a3a])); q.on(F, DC.inkstand(H), .05, .775, .2, sl('brass', 'crystal')); q.on(F, DC.books3(H, k.seed || 3, 3), -.4, .775, .14); if (k.lamp !== 0) lamp(F, .42, .775, .2); if (k.ch !== 0) q.on(F, F1.chair(H, { w: .5, d: .48, sh: .45, bh: .94, leg: k.leg || 'cab', back: 'splat', ...(k.chair || {}) }), 0, 0, .98, S(k.cc || CO.stripe), 180); return F },
    bureau: k => { const F = put(k, F2.bureau(H, { w: 1.02, d: .54, up: 1, fill: 1, ...k.o }), S('leather')); if (k.ch !== 0) q.on(F, F1.chair(H, { w: .5, d: .48, sh: .45, bh: .94, leg: 'cab', back: 'splat' }), 0, 0, .95, S(k.cc || CO.stripe), 180); return F },
    dress: k => { const F = put(k, F2.dressing(H, { w: 1.15, d: .52, h: .76, skirt: k.skirt ?? 1, tri: 1, ...k.o }), S(k.c || C)); q.on(F, DC.vase(H, { k: 'bottle', h: .14, solid: 1 }), -.36, .765, .3, [[M.crystal, WT], [M.crystal, WT]]); q.on(F, F1.stool(H, { w: .5, d: .4, h: .46, leg: 'cab' }), 0, 0, .86, S(k.c || C)); return F },
    cheval: k => put(k, F2.cheval(H, {}), S()), screen: k => put(k, F2.screen(H, { n: 3, h: 1.65, ...k.o }), S(k.c || C)), trunk: k => put(k, F2.trunk(H, { w: 1.15, d: .52, h: .56, n: 3, ...k.o }), S(k.c || 'leather')),
    wash: k => put(k, F2.washstand(H, { w: .8, d: .46, h: .78 }), sl(W, 'china')),
    sofa: k => put(k, F1.sofa(H, { w: 1.75, d: .78, sh: .43, bh: .92, style: 'camel', leg: 'cab', ...k.o }), S(k.c || CO.deep)), chaise: k => put(k, F1.chaise(H, { w: .74, l: 1.75, sh: .42, eh: .86, tuft: 1, leg: 'turn', ...k.o }), S(k.c || CO.deep)),
    wing: k => put(k, F1.sofa(H, { w: .82, d: .82, sh: .43, bh: 1.12, style: 'wing', leg: 'cab', seats: 1, ...k.o }), S(k.c || C)), easy: k => put(k, F1.sofa(H, { w: .8, d: .82, sh: .42, bh: .86, style: 'tub', leg: 'turn', seats: 1, tuft: 1, ...k.o }), S(k.c || CO.small)),
    chair: k => put(k, F1.chair(H, { w: .52, d: .5, sh: .45, bh: .96, leg: 'cab', back: 'oval', ...k.o }), S(k.c || CO.stripe)), arm: k => put(k, F1.chair(H, { w: .62, d: .58, sh: .44, bh: 1.0, leg: 'cab', back: 'cart', arms: 1, ...k.o }), S(k.c || CO.small)),
    tea: k => { const F = put(k, F2.round(H, { w: .74, h: .71, base: 'tri', gal: 1, ...k.o }), S()); q.on(F, DC.teaset(H), 0, .72, 0, sl('silver', 'porc')); return F },
    round: k => { const F = put(k, F2.round(H, { w: .74, h: .71, base: 'tri', ...k.o }), S()); if (k.fl) q.on(F, DC.bouquet(H, { h: .36, n: 28, c: k.fl, seed: k.seed || 4 }), 0, .9, 0), q.on(F, DC.vase(H, { k: 'jar', h: .22, solid: 1 }), 0, .715, 0, [[M.china, k.vt ?? WT], [M.china, WT]]); else if (k.books) q.on(F, DC.books3(H, k.books, 4), 0, .715, 0); return F },
    side: k => { const F = put(k, F2.table(H, { w: .7, d: .48, h: .72, leg: 'cab', draw: 1, ...k.o }), S()); if (k.lamp !== 0) lamp(F, 0, .725, .24); return F }, clock: k => put(k, F2.tallClock(H, {}), sl(W, 'porc')),
    console: k => { const F = put(k, F2.console(H, { w: 1.2, d: .46, h: .86, ...k.o }), S('marbleW')); q.on(F, DC.vase(H, { k: 'urn', h: .34, solid: 1 }), 0, .865, .23, [[M.china, k.vt ?? WT], [M.gold, WT]]); return F },
    palm: k => q.pot(k.x, k.y, k.p || 'palm', { ph: .95, l: .8, n: 14, r: .19, h: .34, china: 1, seed: k.seed || 5, ...k.o }), stool: k => put(k, F1.stool(H, { w: .56, d: .42, h: .42, leg: 'cab', ...k.o }), S(k.c || C)), bench: k => put(k, F1.stool(H, { w: 1.15, d: .42, h: .44, leg: 'cab', ...k.o }), S(k.c || C))
  }
  const put = (k, m, s) => k.deg === null || k.deg === undefined ? q.wall(m, k.x, k.y, s, k.h || 0, k.off ?? .05, { solid: true }) : q.put(m, k.x, k.y, k.deg, s, k.h || 0)
  for (const [kind, x, y, deg, k = {}] of o.items || []) { if (!kit[kind]) throw new Error('suite: no ' + kind); (F0[kind] = F0[kind] || []).push(kit[kind]({ x, y, deg, ...k })) }
  for (const [x, y, yc, n, h = .5, fr = 'black'] of o.art || []) q.pic(x, y, yc, n, { h, fr, mount: fr === 'black' ? .05 : 0 })
  if (o.sc) q.sconces(o.sm ?? LP.sconce(H, { n: 2, style: 'opal', i: 1.7, ...(o.so || {}) }), o.ss || LP.BRASS(SX), o.sc, o.sy ?? 1.9)
  return { q, F0, S }
}

// r2_bach.js : the bachelors' chambers over the Billiard Room, in the bachelors' wing and over the porte-cochere. Outlines, doors, windows and most
// fireplaces come from the old plans; papers, furniture and prints are period guesses (no photographs exist)
import * as K from '../kit/all.js'
import { ST3 } from './r3_rooms.js'
const { SU } = K, { suite, mantel } = SU, WT = 0xffffff
const IV = ['cream', 0xf4ead2], OAK = ['oak', WT], WAL = ['walnut', 0xd8b8a0], MAH = ['mahog', 0x9a6c58], OLV = ['paint', 0x7a7a5c], GRY = ['paint', 0xb8b8a8]
const st = (wall, trim, o = {}) => ST3(wall, trim, { corn: { h: .3, d: .26, mat: IV }, base: { h: .24, d: .035, mat: trim }, door: { style: 'p6', mat: trim[0] === 'cream' || trim[0] === 'paint' ? OAK : trim }, ...o })
const BRZ = { ak: 'ball', fire: 'grate' }
export const fires = {
  billch_w: [mantel({ at: [775.5, 396.4], mat: 'marbleB', slip: 'marbleY', over: 'sport11', oh: .8, frame: 'black', garn: 'mahog', ...BRZ })],
  bch3: [mantel({ at: [991.5, 463.8], mat: 'marbleY', slip: 'marbleB', over: 'mirror', mst: 'oval', oh: 1.0, garn: 'mahog' })],
  pch1: [mantel({ at: [981.8, 536.1], corner: 1.6, mat: 'marbleW', slip: 'marbleG', over: 'claude3', oh: .72 })], pch2: [mantel({ at: [984.3, 536], corner: 1.6, mat: 'marbleR', slip: 'marbleW', over: 'claude6', oh: .8 })],
  courtyard3: [mantel({ at: [992.5, 463], mat: 'marbleG', slip: 'marbleW', over: 'am1', oh: .62, frame: 'black', garn: 'mahog', nocandle: 1 })]
}
const cur = (cloth, o = {}) => ({ cloth, val: null, pole: 'brass', up: .12, w: .28, cover: .26, tie: .5, sheer: 1, blind: .35, btint: 0x2e463c, ...o })
export default (H, R) => {
  R('billch_w', st(['stripe', 0xc4a878], OAK, { more: billW })); R('billch_e', st(['damaskB', 0x72866a], IV, { more: billE }))
  R('bch1', st(['wpaper', 0x98adb6], IV, { more: b1 })); R('bch2', st(['damf', 0xa86844], WAL, { more: b2 })); R('bch3', st(['stripe', 0x94a688], IV, { more: b3 }))
  R('pch1', st(['toile', 0xf4f0e4], IV, { more: p1 })); R('pch2', st(['damask', 0x9c5a4c], IV, { more: p2 }))
  R('bl3_ch1', st(['wpaper', 0xc8b078], OLV, { more: l1, corn: null, cornA: false })); R('bl3_ch2', st(['damaskB', 0xa8a488], WAL, { more: l2, corn: null, cornA: false })); R('courtyard3', st(['stripe', 0xb4bcc0], GRY, { more: cy, corn: null, cornA: false }))
  R('pch3a', st(['wpaper', 0xc49c94], IV, { more: p3a, corn: null, cornA: false })); R('pch3b', st(['stripe', 0x9cb0bc], IV, { more: p3b, corn: null, cornA: false }))
}
const hall = (H, q, r) => q.hang(K.pendant(H, { kind: 'globe', drop: Math.max(.35, Math.min(1.2, r.h - 2.35)), r: .13, i: 6 }), ...mid(r), K.BRASS()), mid = r => { const a = r.pts.map(p => p[0]), b = r.pts.map(p => p[1]); return [K.PX((Math.min(...a) + Math.max(...a)) / 2), K.PZ((Math.min(...b) + Math.max(...b)) / 2)] }
// ---------- over the Billiard Room
function billW (H, r) {
  const { q } = suite(H, r, { wood: 'oakDk', cloth: ['leather', 0x5a3424], cur: cur(['velvet', 0x5a3a2c]), rugs: [[776, 411, 1.9, 2.9, 'rug_caucas', 90]], bed: [776, 437.7, { w: 1.35, hh: 1.35, fh: .85, st: 'panel', top: 'arch' }, ['linen', 0xc8b088]], night: [[766.4, 437.7], [785.6, 437.7]], lamp: { body: 'column', m: 'bronze', t: WT },
    items: [['desk', 751, 423, 90, { leg: 'turn', lt: 0x4a2a1c, chair: { back: 'panel', leg: 'turn' } }], ['press', 804.7, 428.6, null, { o: { w: 1.25 } }], ['chest', 796, 437.7, null, { o: { w: .85, d: .46, st: 'str' } }], ['wing', 766.4, 408, 140, {}], ['easy', 785.6, 408, 225, {}], ['round', 776.4, 412.6, 0, { books: 3, o: { w: .56 } }]],
    art: [[776, 437.7, 1.95, 'sport1', .42], [764, 396.4, 1.72, 'sport2', .36], [788, 396.4, 1.72, 'sport4', .36], [746.4, 434.6, 1.7, 'sport3', .34], [746.4, 409, 1.7, 'gen1', .4], [804.7, 428.6, 1.75, 'fox1', .32]], sc: [[768.6, 396.4], [782.4, 396.4]] }); hall(H, q, r)
}
function billE (H, r) {
  const { q, S } = suite(H, r, { wood: ['mahog', 0x8a5c48], cloth: ['velvet', 0x6c3028], cur: cur(['damaskB', 0x6c7c5c]), rugs: [[774, 463, 2.3, 3.5, 'rug_bokhara', 90]], bed: [746.8, 463.5, { w: 1.4, st: 'half', post: 'turn', hh: 1.5, fh: .9, carve: 1 }, ['damaskB', 0x8c9474]], night: [[746.8, 453.4], [746.8, 473.6]], lamp: { body: 'urn', m: 'bronze' },
    items: [['desk', 790.8, 480.4, 180, { chair: { back: 'cart' } }], ['robe', 767, 440, null, {}], ['case', 804.7, 468, null, { seed: 5 }], ['sofa', 764, 487, null, { o: { style: 'chester', tuft: 1, w: 1.8 }, c: ['leather', 0x5c2c22] }], ['tea', 768, 474, 0, {}], ['wing', 786, 463, 200, {}], ['high', 787, 440, null, {}]],
    art: [[757, 440, 1.8, 'race2', .4], [777.6, 440, 1.8, 'race3', .4], [746.8, 463.5, 2.05, 'horse1', .46], [764, 487, 1.75, 'race1', .5], [776, 487, 1.7, 'cow1', .34], [804.7, 478.6, 1.7, 'stubbs4', .34]], sc: [[804.7, 457.6], [754.4, 487], [777.4, 440.1]].slice(0, 2) }); hall(H, q, r)
}
// ---------- bachelors' wing, second floor
function b1 (H, r) {
  const { q } = suite(H, r, { wood: ['mahog', 0x9a6c58], cloth: ['velvet', 0x34485c], cur: cur(['velvet', 0x3c5064]), rugs: [[871, 447, 1.9, 3.0, 'rug_navy', 90]], bed: [844.3, 446.5, { w: 1.4, st: 'sleigh', hh: 1.15, fh: .95 }, ['linen', 0xb8c4cc]], night: [[844.3, 436.4], [844.3, 456.6]], lamp: { t: 0x3a5a80 },
    items: [['desk', 875.6, 460.6, 180, { leg: 'taper', chair: { back: 'oval', leg: 'taper' } }], ['robe', 858, 423.5, null, { c: ['silk', 0x8a98a4] }], ['high', 896.7, 437, null, {}], ['chest', 896.7, 455, null, { o: { w: 1.0, st: 'bombe' } }], ['easy', 868, 438, 235, {}], ['side', 861, 433.6, 270, { o: { w: .5, d: .42 }, lamp: 0 }], ['chair', 852, 468.7, null, {}]],
    art: [[844.3, 446.5, 1.95, 'sea2', .42], [861, 468.7, 1.75, 'wave1', .42], [889, 468.7, 1.75, 'sea1', .42], [896.7, 446.4, 1.8, 'whistler_battersea', .3], [887.6, 423.5, 1.75, 'sea4', .42], [867.4, 423.5, 1.7, 'sea3', .28]], sc: [[866.6, 468.7], [884.6, 468.7]] }); hall(H, q, r)
}
function b2 (H, r) {
  const { q } = suite(H, r, { wood: WAL, cloth: ['damf', 0x9a7a4a], cur: cur(['damf', 0xb8925c]), rugs: [[918, 447, 1.8, 2.7, 'rug_heriz', 90]], bed: [942.6, 446, { w: 1.3, st: 'panel', top: 'arch', carve: 1, hh: 1.45 }, ['linen', 0xe8dcc4]], night: [[942.6, 436.2], [942.6, 455.8]], lamp: { body: 'vase', t: 0xa84a30 },
    items: [['desk', 911.6, 460.2, 180, { leg: 'turn', chair: { back: 'splat' } }], ['robe', 929.4, 468.2, null, { o: { w: 1.25 }, c: ['silk', 0xb89a6a] }], ['chest', 899.1, 445, null, { o: { w: 1.05 } }], ['case', 933.6, 423.4, null, { o: { w: 1.1 }, seed: 8 }], ['wing', 910.6, 436.6, 330, {}], ['round', 903.4, 432.4, 0, { fl: 0xd8a848, o: { w: .5 } }]],
    art: [[942.6, 446, 2.05, 'rel7', .36], [905.4, 423.4, 1.75, 'gen2', .4], [899.1, 459.6, 1.75, 'eng3', .4], [899.1, 433, 1.8, 'eng7', .4], [924, 468.2, 1.75, 'eng12', .38]], sc: [[903, 468.2], [919.6, 468.2]] }); hall(H, q, r)
}
function b3 (H, r) {
  const { q } = suite(H, r, { wood: ['walnutL', WT], cloth: ['chintz', WT], cur: cur(['chintz', WT]), rugs: [[990, 484, 2.0, 2.9, 'rug_tabriz', 0]], bed: [990, 512.1, { w: 1.35, st: 'panel', hh: 1.3, inlay: 1 }, ['linen', 0xe4e8d8]], night: [[980.2, 512.1], [999.8, 512.1]], lamp: { t: 0x7c9a78 },
    items: [['robe', 969.4, 497.4, null, { o: { w: 1.3 }, c: ['silk', 0xa8b490] }], ['chest', 969.4, 484.6, null, { o: { w: .9, d: .46 }, mir: 0 }], ['desk', 1006.6, 463.8, null, { o: { w: 1.0, d: .56 }, leg: 'taper', chair: { back: 'oval' } }], ['easy', 984, 475.6, 140, {}], ['side', 1008.4, 484, 270, { o: { w: .56 } }], ['arm', 1003.4, 492, 220, {}]],
    art: [[990, 512.1, 1.9, 'bot3', .34], [977.6, 463.8, 1.72, 'bot1', .46], [1005.6, 463.8, 1.72, 'bot6', .46], [1013.7, 474, 1.75, 'bot7', .46], [969.4, 484.6, 1.6, 'bot2', .42], [974.6, 512.1, 1.7, 'bot9', .4], [1006.6, 512.1, 1.7, 'bot10', .4]], sc: [[984.4, 463.8], [998.6, 463.8]] }); hall(H, q, r)
}
// ---------- over the porte-cochere
function p1 (H, r) {
  const { q } = suite(H, r, { wood: ['mahog', 0xa07460], cloth: ['toile', WT], cur: cur(['toile', WT], { val: 'flat', pole: null, vh: .36, vtrim: 1, trim: ['silk', 0x6a80a8] }), rugs: [[957, 569, 2.1, 3.4, 'rug_aubusson', 0]], bed: [981.8, 570, { w: 1.45, st: 'four', post: 'turn', hh: 1.4, ph: 2.3, vd: .26, foot: .2, drop: .3 }, ['toile', WT], ['toile', WT]], night: [[981.8, 559.4], [981.8, 580.6]], lamp: { t: 0x5a78a8 },
    items: [['desk', 946.6, 567, 90, { leg: 'cab', chair: { back: 'cart' } }], ['robe', 948, 536.1, null, { o: { w: 1.25 }, c: ['silk', 0x8a9cb8] }], ['chest', 981.8, 592.4, null, { o: { w: 1.0 } }], ['wing', 970.6, 548.6, 130, { c: ['velvet', 0x3c5078] }], ['sofa', 949, 600.2, null, { o: { w: 1.5, style: 'camel' }, c: ['velvet', 0x3c5078] }], ['round', 961, 590, 0, { fl: 0xe8e4f0, o: { w: .6 } }]],
    art: [[940.5, 548.6, 1.8, 'claude2', .44], [940.5, 588, 1.8, 'claude4', .44], [966, 600.2, 1.8, 'land2', .44], [948.6, 600.2, 1.7, 'land5', .4], [981.8, 552.4, 1.7, 'port6', .36]], sc: [[940.5, 556.4], [940.5, 577.8], [969.8, 600.2]] }); hall(H, q, r)
}
function p2 (H, r) {
  const { q } = suite(H, r, { wood: ['oakDk', WT], cloth: ['velvet', 0x7a3a2a], cur: cur(['velvet', 0x7a3a2a], { val: 'shaped', pole: null, vh: .4, vtrim: 1, trim: ['silk', 0xc8a468] }), rugs: [[1008, 569, 2.2, 3.5, 'rug_kerman', 0]], bed: [984.3, 570, { w: 1.45, st: 'half', post: 'twist', hh: 1.5, fh: 1.0, carve: 1 }, ['damask', 0xa87858], ['velvet', 0x7a3a2a]], night: [[984.3, 559.4], [984.3, 580.6]], lamp: { body: 'jar', t: 0xb8a060 },
    items: [['desk', 1019.2, 567, 270, { leg: 'twist', lt: 0x5a2a20, chair: { back: 'up', leg: 'twist' } }], ['robe', 1018, 536, null, { o: { w: 1.25 }, c: ['silk', 0xa06a4a] }], ['chest', 984.3, 592.4, null, { o: { w: 1.0, st: 'str' } }], ['wing', 995.8, 548.6, 230, { c: ['verd', 0xffffff] }], ['bench', 1016, 600.2, null, {}], ['round', 1004, 590, 0, { books: 5, o: { w: .62 } }]],
    art: [[1025.4, 548.6, 1.8, 'claude7', .46], [1025.4, 588, 1.8, 'map1', .5], [1002, 600.2, 1.8, 'view33', .44], [1017, 600.2, 1.8, 'view17', .44], [984.3, 552.4, 1.7, 'eng15', .38]], sc: [[1025.4, 556.4], [1025.4, 577.8], [995.4, 600.2]] }); hall(H, q, r)
}
// ---------- third floor of the wing, under the roof
function l1 (H, r) {
  const { q } = suite(H, r, { wood: 'pine', cloth: ['needle', 0x9a8468], cur: cur(['needle', 0xa89070]), rugs: [[769, 455, 2.0, 3.0, 'rug_oushak', 0]], bed: [789.8, 459, { w: 1.3, st: 'panel', hh: 1.25 }, ['linen', 0xe0d4b0]], night: [[789.8, 449.2], [789.8, 468.8]], lamp: { t: 0x8a8a4a },
    items: [['robe', 773, 424.9, null, { o: { w: 1.35, h: 2.1 }, c: ['silk', 0xa89868] }], ['desk', 754.4, 448, 90, { leg: 'turn', chair: { back: 'spind', seat: 'wood' } }], ['chest', 746.3, 466.6, null, { o: { w: 1.0, d: .5, st: 'str', h: .85 }, mir: 0 }], ['easy', 768.6, 468, 40, {}], ['bench', 785.4, 478.4, 180, { o: { w: .85 } }], ['trunk', 766.6, 485.4, null, {}]],
    art: [[759.6, 424.9, 1.75, 'bot8', .46], [783.4, 424.9, 1.75, 'bot5', .5], [789.8, 459, 1.8, 'bot4', .36], [789.8, 476, 1.7, 'bot11', .42]], sc: [[789.8, 440.6]] }); hall(H, q, r)
}
function l2 (H, r) {
  const { q } = suite(H, r, { wood: WAL, cloth: ['verd', WT], cur: cur(['verd', WT]), rugs: [[812, 459, 1.9, 2.8, 'rug_caucas', 90]], bed: [792.1, 459, { w: 1.3, st: 'sleigh', hh: 1.1, fh: .9 }, ['linen', 0xd0d4bc]], night: [[792.1, 449.2], [792.1, 468.8]], lamp: { t: 0x5a7a5a },
    items: [['robe', 802, 436.2, null, { o: { w: 1.2, h: 2.1 }, c: ['silk', 0x8a9470] }], ['desk', 827.6, 459.6, 270, { leg: 'taper', chair: { back: 'cane', seat: 'cane' } }], ['wing', 815, 470.6, 60, {}], ['chest', 820, 485.3, null, { o: { w: 1.0, d: .5, h: .85, st: 'str' }, mir: 0 }], ['round', 806.6, 477.6, 0, { books: 7, o: { w: .5 } }], ['chair', 826.4, 444, 200, {}]],
    art: [[823.6, 436.2, 1.7, 'jap2', .36], [792.1, 459, 1.8, 'audubon1', .42], [792.1, 474.6, 1.7, 'redoute2', .42], [792.1, 443.4, 1.7, 'jap3', .36]], sc: [[823, 436.3]].slice(1) }); hall(H, q, r)
}
function cy (H, r) {
  const { q } = suite(H, r, { wood: 'oak', cloth: ['fabric', 0x5a6a78], cur: cur(['fabric', 0x6a7a88]), rugs: [[990, 484, 1.8, 2.7, 'rug_run_navy', 0]].slice(1), bed: [990, 511.3, { w: 1.15, st: 'panel', hh: 1.2 }, ['linen', 0xc4ccd4]], night: [[981.2, 511.3]], lamp: { body: 'column', m: 'brass' },
    items: [['chest', 972.1, 494, null, { o: { w: 1.0, st: 'str' } }], ['press', 972.1, 466.4, null, { o: { w: .62, d: .5 } }].slice(0, 0), ['desk', 1000.6, 491.8, 270, { o: { w: 1.0, d: .56 }, leg: 'taper', chair: { back: 'ladder', seat: 'rush' } }], ['arm', 984.6, 474.6, 140, { o: { back: 'spind', seat: 'wood', leg: 'turn' } }], ['chair', 999, 470.6, 215, { o: { back: 'ladder', seat: 'rush', leg: 'turn' } }]].filter(i => i.length),
    art: [[972.1, 503.6, 1.65, 'am4', .32], [972.1, 484.6, 1.65, 'am6', .3], [979.4, 463, 1.6, 'am7', .3]], sc: [[985.6, 463]] }); q.rug(988, 487, 1.3, 2.2, 'rug_rag', 0); hall(H, q, r)
}
function p3a (H, r) {
  const { q } = suite(H, r, { wood: ['mahog', 0xa07460], cloth: ['chintz', WT], cur: cur(['chintz', WT]), rugs: [[964, 566, 2.0, 3.2, 'rug_aubusson', 0]], bed: [981.6, 562, { w: 1.3, st: 'panel', top: 'arch', hh: 1.35 }, ['linen', 0xf0e0d8]], night: [[981.6, 552.2], [981.6, 571.8]], lamp: { t: 0xd8a0a0 },
    items: [['desk', 952, 567, 90, { leg: 'cab', chair: { back: 'cart' } }], ['robe', 981.6, 541.6, null, { o: { w: 1.1, h: 2.1 }, c: ['silk', 0xc8a49c] }], ['chest', 981.6, 584, null, { o: { w: 1.0 } }], ['easy', 963, 585, 30, {}], ['round', 955, 587, 0, { fl: 0xf0c8c8, o: { w: .5 } }], ['chair', 950, 545, 60, {}]],
    art: [[947, 549, 1.7, 'mez11', .42], [947, 585.6, 1.7, 'mez19', .42], [981.6, 562, 1.85, 'bot12', .44], [972.6, 535, 1.7, 'flower2', .4]], sc: [[947, 553.6], [947, 580.4]] }); hall(H, q, r)
}
function p3b (H, r) {
  const { q } = suite(H, r, { wood: 'oakDk', cloth: ['velvet', 0x4a5a48], cur: cur(['velvet', 0x4a5a48]), rugs: [[1001, 566, 2.0, 3.2, 'rug_navy', 0]], bed: [984, 562, { w: 1.3, st: 'panel', hh: 1.3 }, ['linen', 0xc8d0c8]], night: [[984, 552.2], [984, 571.8]], lamp: { body: 'column', m: 'bronze' },
    items: [['desk', 1012.8, 567, 270, { leg: 'turn', lt: 0x3a4a34, chair: { back: 'panel', leg: 'turn' } }], ['press', 984, 541.4, null, { o: { w: 1.05, d: .5, parts: [{ h: .5, k: 'drawers', rows: 2, n: 2 }, { h: 1.35, k: 'doors', n: 2, raise: 1, d: .46, w: 1.0 }] } }], ['chest', 984, 583, null, { o: { w: .9, st: 'str' } }], ['wing', 1002, 585, 150, { c: ['leather', 0x5a3424] }], ['round', 1010.4, 587.4, 0, { books: 9, o: { w: .5 } }], ['chair', 1014, 546, 120, {}]],
    art: [[1018, 549, 1.7, 'coach2', .36], [1018, 585.6, 1.7, 'coach3', .36], [984, 562, 1.8, 'coach1', .4], [984, 583, 1.72, 'fox2', .36]], sc: [[1018, 553.6], [1018, 580.4]] }); hall(H, q, r)
}

// L2.js : second floor (y 7.0 main, 8.7 south wing, 4.96 service + bachelors' wing) and the half level above the north wing
import { R4, ovalP, win, dr, arch } from './L1.js'
export const F2 = 7.0, F2S = 8.7, F2B = 4.96
// height of the dressing lobby: plain ceiling, but open to the roof slope over the boxed stair
const mvTop = (x, z) => { const px = x / .1088 + 517, py = z / .1072 + 283; return py < 124.4 && px > 874.7 ? Math.min(11.9, 8.7 + (py - 98.2) / 6 - .765) : 9.85 }
export default function L2 (H) {
  const r = (id, name, p, h, o = {}) => H.room({ id, name, level: 2, poly: typeof p[0] === 'number' ? R4(...p) : p, y: F2, h, ...o }), op = (id, o) => H.open(id, o)
  const S = { y: F2S }, B = { y: F2B }
  // d: interior door. axis E (wall runs north-south on plan x) : x = along ; axis N : y = along
  const d = (id, x, y, ax, w, h, fl, o = {}) => op(id, dr(x, y, ax, w, h, { fl, ...o }))
  // ---- south wing
  r('damask', 'Damask Room', [[85, 180], [144.1, 180], [144.1, 236.9], [88.4, 236.9], [74.5, 223.8], [74.5, 191]], 4.3, S)
  r('damask_bath', 'Damask Room bath', [146.8, 180, 169.4, 214.4], 3.6, S)
  r('sw_passage', 'Passage', [[146.8, 217], [172, 217], [172, 180], [182.6, 180], [182.6, 217], [207.6, 217], [207.6, 236.8], [146.8, 236.8]], 3.9, S)
  r('damask_wc', 'Water closet', [185.1, 180, 207, 198.7], 3.4, S); r('damask_wc2', 'Water closet', [185.2, 201.2, 207, 214.2], 3.4, S)
  r('claude', 'Claude Room', [107.2, 243.8, 165.4, 312.3], 4.2, S)
  r('claude_cl', 'Closet', [148.6, 314.8, 165.3, 322.3], 3, S); r('tyrol_cl', 'Closet', [129.1, 314.8, 146.2, 322.3], 3, S)
  r('tyrol', 'Tyrolean Chimney Room', [[107.4, 314.8], [126.6, 314.8], [126.6, 325], [165.3, 325], [165.3, 378.4], [107.4, 378.4]], 4.2, S)
  r('swhall', 'South wing hall', [168.4, 245, 208.2, 378.5], 4.2, S)
  r('louis15', 'Louis XV Room', [107.8, 381.1, 181.9, 438.9], 4.4, S); r('l15_alcove', 'Louis XV alcove', [133.9, 441.4, 182, 447.9], 4.0, S); r('l15_dress', 'Closet', [107.8, 441.4, 131.1, 447.9], 3.4, S)
  /* both baths have their window in a shallow recess of the wall (plan; int 216, 378) */ r('l15_bath1', 'Bathroom', [[184.6, 381.2], [207.6, 381.2], [207.6, 389.2], [210.2, 389.2], [210.2, 398.6], [207.6, 398.6], [207.6, 412], [184.6, 412]], 3.6, S); r('l15_bath2', 'Louis XV bath', [[184.7, 416.3], [207.9, 416.3], [207.9, 421.4], [210.2, 421.4], [210.2, 431.2], [207.9, 431.2], [207.9, 447.9], [184.7, 447.9]], 3.6, S)
  // ---- gallery block
  r('sheraton', 'Sheraton Room', [214.4, 243.9, 274.7, 323.6], 4.3); r('sh_bath', 'Sheraton bath', [277, 244.9, 301.8, 272.2], 3.6); r('sh_closet', 'Closet', [277.1, 274.4, 301.8, 293.5], 3.4); r('linen', 'Linen closet', [277.1, 295.8, 301.8, 323.6], 3.6)
  r('chipp', 'Chippendale Room', [304.5, 243.9, 374, 323.6], 4.3); r('ch_bath', 'Chippendale bath', [376.8, 244.5, 401.3, 272.6], 3.6); r('ch_closet', 'Closet', [376.8, 275, 401.3, 294.1], 3.4); r('oe_closet', 'Closet', [376.8, 295.9, 401.4, 323.9], 3.4)
  r('oldeng', 'Old English Room', [404.1, 244.1, 463.1, 323.9], 4.3)
  r('hall2', 'Second floor hall', [[242, 331], [373, 331], [373, 348.1], [233.7, 348.1], [233.7, 339.9], [242, 339.9]], 4.1); op('h2_A', { x: 233.3, y: 344, ax: 'N', w: .85, y0: F2, y1: F2 + 3.3, head: 'flat', kind: 'arch' })
  r('stairA', 'Steps to the south wing', [208.6, 339.9, 232.9, 348.1], 4.95, { walk: false }); r('stairB', 'Hidden stair', [[209.8, 331.16, '', [3.8]], [217.4, 331.16, '', [4.4]], [222, 331.16, '', [4.96]], [240.6, 331.16, '', [4.96]], [240.6, 337.9, '', [4.96]], [222, 337.9, '', [4.4]], [217.4, 337.9, '', [3.8]], [209.8, 337.9, '', [3.8]]], 5.55, { y: 3.8, walk: false })
  // ---- middle
  r('living2', 'Second Floor Living Hall', [[471.9, 413.4], [471.9, 240], [493.4, 214.2], [540.6, 214.2], [563, 240], [563, 413.4]], 4.55)
  r('porch2', 'Terrace porch', [[471.6, 192.6], [488.17, 211.01], [471.6, 230.73]], 4.15, { y: 6.8 }); op('p2_a', arch(467, 212.2, 'N', 3.6, 2.45, { fl: 6.8, kind: 'log', head: ['oval', 1.25] })) /* ext 139 */; op('mb_p', { x: 482.7, y: 199.2, ax: 139, w: 1.0, y0: 7.0, y1: 9.9, head: 'flat', kind: 'win', cols: 1, rows: [2.15], french: true, inner: true, reach: 2.2, only: ['porch2', 'mrv_bath'] })
  r('louis16', 'Louis XVI Room', ovalP(517.6, 454.6, 45.2, 34.2, 48), 4.4); r('l16_lob', 'Lobby', [[472.6, 419], [491.6, 419], [491.6, 421.4], [479.4, 430.6], [472.6, 430.6]], 3.2)
  r('l16_bath', 'Closet', [[545.4, 419.4], [561.6, 419.4], [561.6, 432.6], [556.4, 430], [545.4, 422.6]], 3.2)
  r('lift2', 'Elevator', [449.9, 420.3, 466.8, 438], 2.6)
  r('mrv', "Mr. Vanderbilt's Bedroom", [[471.4, 92], [493.4, 66.7], [541.6, 66.7], [561.7, 92], [561.7, 176.9], [471.4, 176.9]], 4.98)
  r('mrv_cl', 'Hidden closet', [[563.4, 157.5], [569.4, 157.5], [569.4, 172.5], [563.4, 172.5]], 2.6); op('mv_hid', dr(562.6, 165, 'N', .74, 2.1, { fl: F2, jib: 'mrv', name: 'Hidden closet door' }))
  r('mrv_bath', "Mr. Vanderbilt's Bath", [[475, 179.4], [530.5, 179.4], [530.5, 189.4], [536.8, 191], [536.8, 202.7], [492.6, 202.7], [477, 188]], 3.8)
  r('lobby2', 'Lobby', [[541.4, 181], [550.8, 181], [555.6, 190], [565.4, 182.2], [591.5, 182.2], [591.5, 211.2], [568, 235.6], [541.4, 208.4]], 4.2)
  r('oak', 'Oak Sitting Room', [570.7, 103.9, 701.1, 175.1], 5.3)
  r('corr2_w', 'Corridor', [597.6, 182.2, 674.6, 211.2], 4.2); r('corr2_nw', 'Corridor', [680, 182.2, 738, 210.4], 4.2)
  r('mrsv', "Mrs. Vanderbilt's Bedroom", ovalP(753.8, 107.2, 44, 38.9, 56).filter(p => !(p[0] > 780 && Math.abs(p[1] - 106.5) < 9.4)), 5.1)
  r('mrsv_c1', 'Lobby', [[711, 129], [711, 146.4], [730.5, 146.4]], 4.2); r('mrsv_c2', 'Lobby', [[797.4, 128], [797.4, 146.4], [778, 146.4]], 4.2)
  r('mrsv_lobby', 'Lobby', [709.9, 148.7, 738.6, 173.9], 4.2)
  r('pass2_a', 'North tower stair', [741.4, 148.7, 798.6, 173], 6.05, { walk: false })
  r('pass2_b', 'Passage', [808, 156.4, 857, 172.3], 5.0, { y: F2B, walk: false }); r('pass2_n', 'Passage', [859.4, 156.4, 993.8, 172.3], 3.7, B)
  r('mv_bath', "Mrs. Vanderbilt's Bath", [807.7, 111.3, 842.9, 133.2], 2.8); r('mv_wc', 'Water closet', [845.6, 111.3, 858.2, 133], 2.7); r('mv_cl', 'Closet', [860.9, 111.3, 872.4, 133], 2.7)
  /* the boxed stair at its north end climbs behind the knee wall of the half storey */ r('mv_hall', 'Dressing lobby', [[808.6, 135.7], [874.8, 135.7], [874.8, 124.42], [874.8, 124.38, '', [7, 11.9]], [874.8, 119.9, '', [7, 11.9]], [874.8, 112.5, '', [7, 11.9]], [884.7, 112.5, '', [7, 11.9]], [884.7, 119.9, '', [7, 11.9]], [884.7, 124.38], [884.7, 124.42], [884.7, 154], [821, 154], [821, 147.4], [808.6, 147.4]], 2.85, { top: mvTop }); op('mv_mb', { x: 886.05, y: 120.1, ax: 'N', w: .64, y0: 9.2, y1: 10.96, head: 'flat', kind: 'arch' })
  r('maid1', "Maid's Room", [895, 110, 933.1, 153.2], 3.6, B); r('maid2', "Maid's Room", [935.9, 110.1, 961.1, 153.2], 3.6, B); r('maid3', "Maid's Room", [963.9, 110.2, 985.7, 153.5], 3.6, B)
  r('stair2_nw', 'Service stair', [869.7, 180.1, 908, 218.6], 24.7, { y: -8.5, walk: false, name: 'Northwest service stair' }); r('stair2_ne', 'Service stair', [870, 344.4, 908.2, 383.8], 21.15, { y: -4.95, walk: false, name: 'Northeast service stair' })
  // ---- billiard block and bachelors' wing
  r('billch_w', 'Chamber', [746.4, 396.4, 804.7, 437.7], 4.3); r('billch_e', 'Chamber', [746.8, 440, 804.7, 487], 4.3)
  r('billlob', 'Lobby', [[822, 396.4], [836.2, 396.4], [836.2, 392.4], [841.6, 392.4], [841.6, 419], [835.6, 419], [835.6, 453.6], [807, 453.6], [807, 441.6], [822, 441.6]], 4.1); r('billbath', 'Passage', [807, 409.6, 819.4, 420.4], 3.4, {}) /* open way between the two closets in the plan */; r('billcl1', 'Closet', [807, 396.4, 819.4, 407], 3.4); r('billcl2', 'Closet', [807, 423, 819.4, 439], 3.4); r('billbath2', 'Bathroom', [807, 456, 835.6, 486.4], 3.4)
  r('bstairD', "Bachelors' stair", [842.6, 391.9, 865.6, 419.5], 10.6, { y: F2B, walk: false }); op('bs_lo1', { x: 842.1, y: 397.2, ax: 'N', w: .98, y0: F2, y1: F2 + 2.6, head: 'flat', kind: 'arch' }); op('bs_lo2', { x: 842.1, y: 413.4, ax: 'N', w: .98, y0: F2, y1: F2 + 2.6, head: 'flat', kind: 'arch' }); op('bs_h2', { x: 866.8, y: 405.6, ax: 'N', w: 2.86, y0: F2B, y1: F2B + 3.4, head: 'flat', kind: 'arch' }); op('bs_h3', { x: 866.8, y: 405.4, ax: 'N', w: 2.72, y0: 9.5, y1: 12.35, head: 'flat', kind: 'arch' }); op('bs_l3', { x: 842.1, y: 413.2, ax: 'N', w: .98, y0: 12.1, y1: 14.4, head: 'flat', kind: 'arch' })
  r('bhall2', "Bachelors' Wing hall", [868, 391.7, 968.6, 419.5], 4.2, B); r('bch1', 'Chamber', [844.3, 423.5, 896.7, 468.7], 3.68, B); r('bch2', 'Chamber', [899.1, 423.4, 942.6, 468.2], 3.68, B)
  r('brm1', 'Bathroom', [971.1, 391.1, 991.9, 414.9], 3.4, B); r('brm2', 'Bathroom', [994.1, 390.8, 1014.9, 414.9], 3.4, B); r('brm3', 'Bathroom', [971.3, 432.3, 991.9, 454.7], 3.4, B); r('brm4', 'Bathroom', [994.3, 432.3, 1014.9, 454.7], 3.4, B)
  r('brm5', 'Closet', [1017.5, 432.3, 1038.8, 454.7], 3.4, B); r('brm6', 'Closet', [1017.4, 391, 1038.8, 414.9], 3.4, B); r('bpass2', 'Passage', [971, 417.3, 1038.8, 429.9], 3.8, B)
  r('bhall2b', 'Passage', [[946.7, 422], [968.4, 422], [968.4, 454.9], [966.5, 454.9], [966.5, 515], [1013.4, 515], [1013.4, 526], [951.7, 526], [951.7, 458], [946.7, 454.9]], 4.0, B)
  r('bch3', 'Chamber', [969.4, 463.8, 1013.7, 512.1], 4.2, B); r('pch1', 'Porte-cochere Chamber', [940.5, 536.1, 980.4, 600.2], 4.2, B); r('pch2', 'Porte-cochere Chamber', [982.9, 536, 1025.4, 600.2], 4.2, B)
  // ---- half level over the north wing
  r('m_serv1', "Servant's Room", [[822.2, 117], [872.6, 117], [872.6, 126.4], [884.2, 126.4], [884.2, 155.4], [822.2, 155.4]], 2.9, { y: 10.1, level: 2.5 }); r('m_cl', 'Closet', [808, 117, 819.6, 155], 2.8, { y: 10.1, level: 2.5 }); r('m_bath', 'Bathroom', [[887.4, 113.4], [896.6, 113.4], [896.6, 117], [933, 117], [933, 157], [894.4, 157], [894.4, 128], [887.4, 128]], 2.7, { y: 9.2, level: 2.5 }); r('m_serv2', "Servant's Room", [935.6, 117, 986.8, 169], 2.8, { y: 9.2, level: 2.5 })
  r('m_hall', 'Hall', [[859.3, 159.4], [928, 159.4], [928, 169], [908, 169], [908, 175], [859.3, 175]], 3.0, { y: 9.2, level: 2.5 }); r('m_hall_w', 'Hall', [808, 159.4, 857.4, 175], 2.9, { y: 10.1, level: 2.5 })
  // ================= openings
  // south wing: south windows, west, damask bay, balcony
  const w2 = (id, x, y, ax, w, o = {}) => op(id, win(x, y, ax, w, 9.25, 12.1, { cols: 2, rows: [1.95], ...o }))
  const SW = { y0: 9.3, y1: 12, rows: [1.62] }, S1 = { ...SW, cols: 1 }; w2('cl_S', 102.6, 283, 'N', 1.9, SW); w2('ty_S', 102.6, 346, 'N', 1.9, SW); w2('l15_S', 102.6, 409, 'N', 1.9, SW)
  w2('da_W', 115.4, 176, 'E', .86, S1); w2('dab_W', 157.6, 176, 'E', .92, S1); w2('swp_W', 177.4, 176, 'E', .56, { cols: 1, rows: [], y0: 9.7, y1: 11.15 }); w2('da_S', 70.2, 208.5, 'N', .86, S1); w2('da_SW', 78.4, 184.4, 222, .92, S1); w2('da_SE', 78.6, 231, 140, .92, S1)
  w2('dwc_N', 212, 191.5, 'N', .8, { cols: 1 }); w2('dwc2_N', 212, 208, 'N', .8, { cols: 1 }); w2('swp_N', 212, 227.2, 'N', .66, { cols: 1, y0: 9.56, rows: [1.27] }); w2('swh_E', 212.4, 367, 'N', 1.3, { cols: 2, y0: 8.72 }); w2('l15b_N', 212.4, 393.9, 'N', .85, { cols: 1, y0: 9.82, y1: 12.25, rows: [1.6] }); w2('l15b2_N', 212.4, 426.3, 'N', .85, { cols: 1, y0: 9.82, y1: 12.25, rows: [1.6] })
  op('l15_E', win(156.4, 453.4, 'E', 2.68, 8.75, 12.06, { head: ['basket', .61], cols: 3, rows: [2.155], mull: .15, french: true, setFrac: .62 }))
  op('l15_arch', arch(158, 440.1, 'E', 3.24, 2.98, { fl: F2S, head: ['basket', .68] })) /* its crown reaches the cornice (int 286) */; op('l15_a1', arch(138.2, 440.1, 'E', .7, 2.4, { fl: F2S, head: 'flat' })); op('l15_a2', arch(177.8, 440.1, 'E', .7, 2.4, { fl: F2S, head: 'flat' })); d('l15_dr', 132.5, 444.7, 'N', .56, 2.1, F2S)
  d('da_ba', 145.4, 187.4, 'N', .9, 2.3, F2S); d('da_pa', 145.4, 227, 'N', .95, 2.4, F2S); d('da_cl', 138.3, 240.4, 'E', .92, 2.4, F2S); d('ba_pa', 170.7, 194, 'N', .85, 2.3, F2S); d('pa_wc', 183.8, 193.6, 'N', .8, 2.2, F2S); d('pa_wc2', 192.4, 215.6, 'E', .8, 2.2, F2S)
  op('pa_sw', arch(188.65, 241, 'E', 3.64, 3.15, { fl: F2S, head: ['basket', .38] })) /* wide opening of the plan (px 171.9 to 205.4), plain plastered jambs with a corbel on each (int 161) */; d('cl_sw', 166.9, 283.8, 'N', .95, 2.5, F2S); d('cl_ty', 117.1, 313.6, 'E', .9, 2.4, F2S); d('cl_cc', 156.8, 313.6, 'E', .85, 2.3, F2S); d('ty_cc', 137.6, 323.7, 'E', .85, 2.3, F2S); d('ty_sw', 166.8, 332, 'N', .92, 2.5, F2S); d('ty_l15', 114.7, 379.8, 'E', .88, 2.4, F2S); d('sw_l15', 175.2, 379.8, 'E', .9, 2.5, F2S); d('sw_b1', 200.05, 379.8, 'E', .95, 2.4, F2S); d('l15_b2', 183.3, 431.8, 'N', .92, 2.4, F2S, { open: 0, into: 0 }) /* shut, and set deep in the wall (int 281, 283) */
  op('sw_A', { x: 208.4, y: 344, ax: 'N', w: .84, y0: F2S, y1: F2S + 2.3, head: 'flat', kind: 'arch' })
  // gallery block
  const w2m = (id, x, y, ax, w, o = {}) => op(id, win(x, y, ax, w, 7.5, 10.25, { cols: 2, rows: [1.87], ...o }))
  w2m('sh_W', 234, 239.6, 'E', 1.85); w2m('shb_W', 281.8, 239.6, 'E', .46, { cols: 1, rows: [], y0: 8.05, y1: 9.65 }); w2m('chp_W1', 319.4, 239.6, 'E', 1.85); w2m('chp_W2', 358.6, 239.6, 'E', 1.85); w2m('chb_W', 397, 239.6, 'E', .46, { cols: 1, rows: [], y0: 8.05, y1: 9.65 }); w2m('oe_W', 443.4, 239.6, 'E', 1.95)
  w2m('h2_E1', 257.3, 350.6, 'E', 1.72); w2m('h2_E2', 327.3, 350.6, 'E', 1.76)
  d('sh_ba', 275.9, 264, 'N', .9, 2.4, F2); d('sh_cc', 275.9, 284.1, 'N', .85, 2.3, F2); d('ba_ch', 303.1, 264.5, 'N', .9, 2.4, F2); d('li_h2', 296.4, 327.4, 'E', .92, 2.4, F2); d('ch_cc', 375.4, 283.7, 'N', .86, 2.3, F2); d('ch_h2', 362.1, 327.4, 'E', 1.02, 2.6, F2); d('cb_oe', 402.7, 257.5, 'N', .9, 2.4, F2); d('oc_oe', 402.7, 301.9, 'N', .9, 2.3, F2); d('oe_st', 452.6, 327.6, 'E', 1.02, 2.6, F2); d('sh_h2', 256.4, 327.4, 'E', .98, 2.6, F2)
  op('h2_st', arch(377.6, 339.6, 'N', 1.5, 2.3, { fl: F2, head: ['seg', .3] }))
  op('h2_B', { x: 237.5, y: 339.1, ax: 'E', w: .72, y0: F2, y1: F2 + 2.1, head: 'flat', kind: 'door', jib: 'hall2', name: 'Hidden door' })
  op('B_lib', { x: 208.1, y: 334.55, ax: 'N', w: .69, y0: 3.8, y1: 5.8, head: 'flat', kind: 'door', jib: true, name: 'Hidden door' })
  // stair hall to living hall: two arches ; living hall windows look on the winter garden roof
  op('s2a', arch(468.3, 351.8, 'N', 2.95, 2.45, { fl: F2, head: ['basket', .95] })); op('s2b', arch(468.3, 393.6, 'N', 2.95, 2.45, { fl: F2, head: ['basket', .95] }))
  for (const [i, y] of [[1, 262], [2, 304], [3, 350], [4, 392]]) w2m('l2_N' + i, 565.5, y, 'N', 1.75, { reach: 1.2, rows: [1.87] })
  // arched recess in the south-west corner for the gilt cassone and mirror
  r('l2_alc', 'Alcove', [[476.2, 233.2], [487.4, 219.6], [483.8, 216.6], [472.6, 230.2]], 3.7); op('l2_SW', { x: 482.15, y: 226.72, ax: 220.2, w: 1.86, y0: F2, y1: 10.3, head: 'round', kind: 'arch', reach: 1.6 })
  op('l2_NW', { x: 552, y: 225.2, ax: -48, w: 2.0, y0: F2, y1: 10.2, head: 'round', kind: 'arch', reach: 1.6 })
  d('l2_l16', 486.8, 416, 'E', .98, 2.5, F2); op('l16_l', dr(484.6, 429.2, 52, .86, 2.35, { fl: F2, reach: 1.2 })); op('l16_c', dr(551, 427.6, 122, .62, 2.3, { fl: F2, reach: 1.2 })); d('lift2', 458.3, 419.1, 'E', .84, 2.2, F2, { liftD: true })
  for (const [i, x] of [[1, 509.77], [2, 525.03]]) op('l16_E' + i, win(x, 492.3, 'E', 1.14, 7.75, 10.43, { cols: 1, rows: [1.71], mull: .1, reach: 1.7 })); op('l16_N', win(567.4, 454.6, 'N', 1.85, 7.72, 10.36, { cols: 2, rows: [1.72], reach: 1.5 })); op('l16_S', win(467.4, 454.4, 'N', .01, 7.62, 7.63, { skip: true }))
  // Mr V, bath, lobby
  for (const [id, x, y, ax, w] of [['mv_Wm', 517, 61.4, 'E', 1.95], ['mv_SWm', 481.6, 75.6, 229, 1.85], ['mv_NWm', 552.6, 75.6, -52, 1.85], ['mv_S', 467, 139.4, 'N', 2]]) op(id, win(x, y, ax, w, 7.38, 11.23, { cols: 2, rows: [1.76, 2.88] })) /* ext 012 */
  op('mv_oak', dr(566.2, 114.3, 'N', 1.1, 2.35, { fl: F2, pair: true })); d('mv_ba', 485.7, 178.2, 'E', .92, 2.6, F2); d('mv_lo', 546.2, 179, 'E', .92, 2.6, F2); d('ba_lo', 539.2, 197, 'N', .8, 2.3, F2)
  // oak + corridor
  op('oak_W1', win(607.6, 98.6, 'E', 2.0, 7.35, 10.9, { cols: 2, rows: [2.3] })); op('oak_W2', win(664.8, 98.6, 'E', 2.0, 7.35, 10.9, { cols: 2, rows: [2.3] }))
  op('oak_co', dr(636, 178.6, 'E', 1.55, 2.4, { fl: F2, pair: true })) /* int 319, 323 */; d('oak_mrs', 705.4, 113.8, 'N', .95, 2.35, F2)
  op('lo_co', arch(594.6, 196.6, 'N', 2.3, 2.5, { fl: F2 })); op('co_cn', arch(677.4, 196.4, 'N', 2.3, 2.5, { fl: F2 })); op('cn_ml', arch(723.6, 178, 'E', 2.15, 2.6, { fl: F2, head: ['basket', .75] }))
  w2m('co_E1', 612.6, 212.6, 'E', 1.75, { reach: 1.2 }); w2m('co_E2', 652, 212.6, 'E', 1.75, { reach: 1.2 }); w2m('cn_E1', 695.6, 212.6, 'E', 1.7, { reach: 1.2 }); w2m('cn_E2', 723.6, 212.6, 'E', .8, { cols: 1, reach: 1.2 }); op('lo_E', win(580.4, 224, 46, .8, 7.5, 10.25, { cols: 1, rows: [1.87], reach: 1.4 }))
  // Mrs V
  op('ms_W', win(753.8, 61.8, 'E', 2.0, 7.35, 10.95, { cols: 2, rows: [2.4], reach: 1.5 })); op('ms_SW', win(717.4, 76.2, 226, 1.85, 7.35, 10.95, { cols: 2, rows: [2.4], reach: 1.8 })); op('ms_NW', win(790.2, 76.2, -46, 1.85, 7.35, 10.95, { cols: 2, rows: [2.4], reach: 1.8 }))
  op('ms_c1', dr(720.4, 135.8, 130, .82, 3.5, { fl: F2, reach: 1.1, into: 0 })); op('ms_c2', dr(787.8, 135.6, 50, .82, 3.5, { fl: F2, reach: 1.1, into: 0 })) /* as tall as the windows (int 169, 173) */; d('c1_ml', 718.8, 147.5, 'E', .88, 2.4, F2); d('c2_mh', 803, 141.4, 'N', .85, 2.4, F2)
  d('ml_pa', 740, 161, 'N', 1.0, 2.5, F2); op('pa_pb', { x: 803.3, y: 164.9, ax: 'N', w: 1.42, y0: F2, y1: F2 + 2.64, head: 'flat', kind: 'arch', reach: .8 }); op('pb_pn', { x: 858.2, y: 164.4, ax: 'N', w: 1.6, y0: F2B, y1: F2B + 2.7, head: 'flat', kind: 'arch', reach: .8 }); d('mh_pb', 826.4, 155.2, 'E', .84, 2.2, F2)
  d('mb_wc', 844.2, 124.6, 'N', .8, 2.1, F2); d('mb_mh', 825.1, 134.4, 'E', .85, 2.2, F2); d('wc_mh', 851.9, 134.4, 'E', .75, 2.1, F2); d('cl_mh', 867.2, 134.4, 'E', .75, 2.1, F2)
  op('mvb_W', win(839.25, 105.6, 'E', .7, 7.45, 8.75, { cols: 1, reach: 1.3 })); op('mvc_W', win(849.15, 105.6, 'E', .7, 7.45, 8.75, { cols: 1, reach: 1.3 }))
  d('m1_pn', 909, 154.6, 'E', .85, 2.2, F2B); d('m2_pn', 953, 154.6, 'E', .75, 2.2, F2B); d('m3_pn', 971, 154.6, 'E', .72, 2.2, F2B); d('pn_st', 877.5, 176.2, 'E', .98, 2.3, F2B)
  const w2n = (id, x, y, ax, w, o = {}) => op(id, win(x, y, ax, w, 5.42, 7.58, { cols: 2, rows: [1.42], ...o })); w2n('m1_W', 903.4, 104.8, 'E', 1.7); w2n('m2_W', 955.4, 104.8, 'E', .8, { cols: 1 }); w2n('m3_W', 967, 104.8, 'E', .7, { cols: 1 }); w2n('m3_N', 994, 118, 'N', .8, { cols: 1, reach: 2 }); w2n('pn_N', 998, 164, 'N', .8, { cols: 1, reach: 2 }); w2n('pn_E', 924.4, 177.6, 'E', .95, { cols: 1 })
  // windows of the two service stairs, set between one turn of the stair and the next
  for (const [i, y0] of [[1, -1.45], [2, 3.5], [3, 8.5], [4, 13.4]]) op('ne_N' + i, win(912.9, 364.6, 'N', .95, y0, y0 + 2.0, { cols: 1, rows: [1.3] })); for (const [i, y0] of [[1, -1.45], [2, 3.5], [3, 8.1], [4, 12.3]]) op('nw_N' + i, win(912.9, 201, 'N', .95, y0, y0 + 2.0, { cols: 1, rows: [1.3] }))
  for (const [i, x, y0] of [[1, 903, 2.2], [2, 903, 7.15], [3, 889, 11.45], [4, 889, 14.45]]) op('ne_W' + i, win(x, 340.4, 'E', .85, y0, y0 + (i === 4 ? 1.5 : 1.85), { cols: 1, rows: [1.2] })); for (const [i, x, y0] of [[1, 903, -.3], [2, 903, 5.0], [3, 889, 9.8], [4, 889, 13.9]]) op('nw_E' + i, win(x, 223.5, 'E', .85, y0, y0 + 1.75, { cols: 1, rows: [1.15] }))
  // billiard block, bachelors
  op('bw_E', win(790.8, 492.6, 'E', 1.76, 7.64, 10.4, { cols: 2, rows: [1.86] })); op('bw_S1', win(741, 423, 'N', 1.55, 7.55, 10.3, { cols: 2, rows: [1.95] })); op('bw_S2', win(741, 460, 'N', .01, 7.55, 7.6, { skip: true })); op('bb_N', win(840.6, 480.6, 'N', .85, 7.9, 9.9, { cols: 1, reach: 1.4 }))
  op('bcw_bal', dr(754.6, 388.4, 'E', .86, 1.8, { fl: 7.05, name: 'Organ gallery' })) /* a low door under the carved tablet, hidden from the hall by the gallery's parapet (photograph int 027) */
  d('bw_l1', 805.8, 401.8, 'N', .75, 2.3, F2); d('bw_ba', 805.8, 415, 'N', .75, 2.3, F2); d('be_lo', 805.8, 447.4, 'N', .9, 2.4, F2); d('ba_lob', 820.7, 415, 'N', .75, 2.3, F2); d('lo_b2', 813, 454.8, 'E', .85, 2.3, F2); d('lo_c2', 813, 440.3, 'E', .75, 2.2, F2)
  op('lo_bs', { x: 842.2, y: 405, ax: 'N', w: .01, y0: 7, y1: 7.01, skip: true })
  d('bh_c1', 875.5, 421.5, 'E', .98, 2.4, F2B); d('bh_c2', 919.8, 421.5, 'E', .96, 2.4, F2B); d('st_bh', 878.5, 387.8, 'E', 1.0, 2.4, F2B); op('bh_bp', arch(969.8, 423.6 - 5, 'N', .01, 2, { skip: true }))
  const w2b = (id, x, y, ax, w, o = {}) => op(id, win(x, y, ax, w, 5.8, 8.1, { cols: 2, rows: [1.31], ...o })); w2b('bh_W', 924, 387.2, 'E', 1.0, { cols: 1 }); w2b('bh_W2', 960.4, 387.2, 'E', .75, { cols: 1 }); w2b('br1_W', 982, 387, 'E', .75, { cols: 1 }); w2b('br2_W', 1003.6, 387, 'E', .75, { cols: 1 }); w2b('br6_N', 1043, 398, 'N', .8, { cols: 1 }); w2b('br5_N', 1043, 447, 'N', .8, { cols: 1 })
  /* the front wall ends below these two windows: they stand as gabled dormers in the long roof slope */ for (const [id, x] of [['sd1_E', 873.9], ['sd2_E', 909.9]]) w2b(id, x, 481, 'E', .78, { cols: 1, y0: 5.68, y1: 7.93, rows: [1.32], reach: 2.2, dormer: true }); w2b('b2b_S', 945.6, 506, 'N', 1.6); w2b('bc3_N', 1018.6, 495, 'N', 1.7, { reach: 2 })
  op('p1_S', win(934.6, 566.5, 'N', 1.7, 5.77, 8.05, { cols: 2, rows: [1.16] })); op('p2_N', win(1029, 566.5, 'N', 1.7, 5.77, 8.05, { cols: 2, rows: [1.16] })); op('p1_E', win(976.5, 604, 'E', .8, 5.77, 8.05, { cols: 1, rows: [1.16] })); op('p2_E', win(986.8, 604, 'E', .8, 5.77, 8.05, { cols: 1, rows: [1.16] }))
  d('bp_r1', 981.5, 416.1, 'E', .75, 2.2, F2B); d('bp_r2', 1004.5, 416.1, 'E', .75, 2.2, F2B); d('bp_r3', 981.5, 431.1, 'E', .75, 2.2, F2B); d('bp_r4', 1004.5, 431.1, 'E', .75, 2.2, F2B); d('bp_r5', 1023.4, 431.1, 'E', .75, 2.2, F2B); d('bp_r6', 1028, 416.1, 'E', 1.0, 2.2, F2B)
  op('bh_b2', { x: 957.6, y: 420.7, ax: 'E', w: 1.9, y0: F2B, y1: F2B + 2.8, head: 'flat', kind: 'arch', reach: .7 }); op('bh_bpA', { x: 969.8, y: 418.4, ax: 'N', w: .2, y0: F2B, y1: F2B + 2.4, head: 'flat', kind: 'arch', skip: true }); op('b2_bp', { x: 969.7, y: 426, ax: 'N', w: .76, y0: F2B, y1: F2B + 2.4, head: 'flat', kind: 'arch', reach: .7 })
  d('b2_c3', 968, 473.9, 'N', .86, 2.3, F2B); d('b2_p1', 960.4, 531, 'E', .85, 2.4, F2B); d('b2_p2', 1005.2, 531, 'E', .88, 2.4, F2B)
  // half level
  d('ms1_h', 827.5, 157.4, 'E', .95, 2.0, 10.1); d('mc_s1', 820.9, 138.5, 'N', .9, 2.0, 10.1); d('mb_h', 925, 158.2, 'E', .7, 2.0, 9.2); d('ms2_h', 931.8, 164.2, 'N', .78, 2.0, 9.2); op('mh_up', { x: 858.35, y: 167.2, ax: 'N', w: 1.5, y0: 10.1, y1: 12.05, head: 'flat', kind: 'arch', reach: .6 }); op('mh_t', dr(803.3, 168.4, 'N', .95, 2.05, { fl: 10.1 })); d('mh_st', 878, 177.4, 'E', .92, 2.05, 9.2)
  op('ms1_W', win(843.5, 109.5, 'E', 1.74, 10.55, 11.9, { cols: 2, rows: [], reach: 2.2, dormer: true })); for (const [id, x, y] of [['mb_W', 901.5, 109.5], ['ms2_W', 961, 109.5], ['ms2_E', 959.2, 176], ['mh_E', 923.8, 176]]) op(id, win(x, y, 'E', .64, 9.95, 11.35, { cols: 1, rows: [], reach: 2.2, dormer: true }))
}

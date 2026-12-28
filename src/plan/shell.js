// shell.js : outside wall faces. Paths run south wall down, front right, north wall up, rear left, so the outside is on the left normal.
// point = [px, py, flags, [y0, y1] of the edge that starts here]
import { C1, C2, C3, SE, GF } from './sttower.js'
export const G = { terr: -.95, lib: -.35, south: -3.6, west: -11.8, court: -5.2, stable: -1.5 }
export default function shell (H) {
  const s = (id, path, y0, y1, o = {}) => H.shell('x_' + id, path, { y0, y1, ...o }), T = 16.2
  // every wall ends at the slate edge: cornice, then a plain blocking course of about 60 cm, then the slates (laser scan and photographs)
  // south wing
  s('sw', [[214.2, 333, '', [5.6]], [214.2, 246, '', [5.6]], [212.5, 246, '', [5.6, T]], [212.5, 180.4, '', [G.west, T]], [212.5, 171.8, '', [G.west, T]], [87.4, 171.8, '', [G.west, T]], [66.1, 193.1, '', [G.west, T]], [66.1, 222.7, '', [G.west, T]], [91.6, 246, '', [G.west, T]], [98, 246, '', [G.lib]], [98, 454.7, '', [G.terr]], [214.2, 454.7, '', [G.terr]], [214.2, 333]], G.west, 14.2)
  // gallery block : loggia arcade and the wall above it, west wall above the loggia, loggia west face
  s('galE', [[214.2, GF], [C1[0], GF]], G.terr, 12.37); s('galArm', [[214.2, 410.2, '', [G.terr]], [243, 410.2, '', [G.terr]], [243, GF]], G.terr, 7.4)
  s('galW', [[464.2, 234.6], [212.5, 234.6]], 6.0, 12.37); s('logW', [[464.2, 180.6], [212.5, 180.6]], G.west, 7.45)
  // stair tower, lift turret, entrance tower
  s('stT', [[466, 326, '', [12]], [C1[0], 326, '', [-.9]], C1, C2, C3, [C3[0], SE], [442.6, SE]], G.terr, 19.05); s('lift', [[442.6, 413.8, '', [18.9]], [442.6, SE - .4], [442.6, 440.8], [445.4, 443.6], [464.8, 443.6, '', [19.1]], [470.1, 443.6, '', [19.2]], [472.9, 440.8, '', [19.2]], [472.9, 413.8, '', [19.9]], [470.1, 411, '', [18.9]], [445.4, 411, '', [18.9]]], G.terr, 22.0, { closed: true }) // the turret: outline from the scan, top stage a full square above the roofs
  s('ent', [[570, 411, '', [15]], [464.8, 411, '', [15]], [464.8, 443.6], [464.8, 493], [467.74, 496], [567.06, 496], [570, 493], [570, 411]], G.terr, 19.1) // the walls stand about 30 cm behind the foot of the base that the plans show
  // winter garden front, alcove, billiard block, bachelors' wing, porch, curved link
  s('wgE', [[570, 415.2], [594.9, 390.5], [704.2, 390.5]], -.4, 7.6); s('nook', [[704.2, 388], [704.2, 461.8], [736.9, 461.8]], G.terr, 7.66)
  s('bill', [[846, 384, '', [8.5]], [736.9, 384, '', [6.4]], [736.9, 461.8, '', [G.terr]], [736.9, 493.7], [841.6, 493.7], [841.6, 484, '', [5.0]], [841.6, 425]], G.terr, 13.62)
  const cv = Array.from({ length: 17 }, (_, i) => { const a = Math.PI + Math.PI / 2 * i / 16; return [1120 + 96.6 * Math.cos(a), 531 + 96.6 * Math.sin(a), i && i < 16 ? 's' : '', [G.stable, 4.75]] }); cv[0][1] = 524.6
  s('bachU', [[942.1, 455], [942.1, 484]], 5.0, 9.37); s('bach', [[841.6, 484, '', [G.stable, 5.68]], [942.1, 484], [942.1, 524.6], [930.4, 524.6], [930.4, 605.8, '', [-3.4]], [1030.6, 605.8], [1030.6, 524.6], [1019.2, 524.6, '', [4.75]], [1019.2, 461.6, '', [4.75]], [1044.2, 461.6, '', [4.75]], [1044.2, 382.6, '', [G.court]], [915.6, 382.6]], G.stable, 9.37)
  s('link', [...cv.map(p => [p[0], p[1], p[2], [G.stable, 5.7]]), [1120, 382.6, '', [G.court, 5.7]], [1044.2, 382.6]], G.stable, 5.7)
  s('court', [[1119, 344], [1119, 299, '', [-10.6, -5.2]], [1119, 264], [1119, 174.3], [999, 174.3]], -10.6, -3.75) // wall of the kitchen court above the boiler rooms, seen from the dry area
  // service stairs, corridor, north wing
  s('stNE', [[915.6, 390.8, '', [9]], [915.6, 382.6], [915.6, 337.8], [869, 337.8, '', [15.6]], [869, 390.8, '', [9]], [915.6, 390.8]], G.court, 17.25); s('scorr', [[891.3, 338], [891.3, 226]], G.court, 4.9); s('stNW', [[869, 173.2, '', [15.6]], [869, 226.6], [915.6, 226.6], [915.6, 181.2, '', [9]], [915.6, 173.2, '', [9]], [869, 173.2]], G.court, 17.25)
  s('north', [[915.6, 181.2, '', [G.court]], [999, 181.2, '', [G.west]], [999, 103.4, '', [G.west]], [806.5, 103.4]], G.west, 9.37)
  // west side : towers and salon block
  s('brk', [[806.6, 181, '', [8]], [806.6, 103.4, '', [G.west]], [806.6, 91.1], [776, 59.1], [732.3, 59.1], [700.6, 92.5], [700.6, 94.5, '', [13.4]], [700.6, 181]], G.west, 17.85)
  s('salW', [[700.6, 94.5], [570.6, 94.5]], G.west, 14.65)
  s('denE', [[91.6, 246], [113, 246]], 13, T) // the turret's wall above the lower roof
  s('mus', [[570.6, 181, '', [13.4]], [570.6, 94.5], [570.6, 91.1], [539.9, 59], [495.9, 59], [464.2, 91.7], [464.2, 180.6, '', [12.6, 17.85]], [495, 211.2]], G.west, 17.85); s('musL', [[464.2, 180.6], [464.2, 236]], 6, 13.72)
  s('hut', [[464, 324], [464, 339], [513.6, 339], [513.6, 324]], 19.9, 22.7, { closed: true }); s('hut2', [[471, 409], [471, 431.5], [502.6, 431.5], [502.6, 409]], 19.0, 22.65, { closed: true })
  // walls round the winter garden roof
  s('hallN', [[570, 411, '', [6.2, 15.05]], [567.6, 411], [567.6, 240], [595.4, 213.8], [738.6, 213.8]], 6.2, 13.6); s('bqS', [[738.6, 181], [738.6, 240.8, '', [6.2, 13.9]], [738.6, 324], [738.6, 388]], 6.2, 13.6); s('bqN', [[869, 388, '', [4.9, 15.6]], [869, 336.4, '', [4.9, 12.5]], [869, 324, '', [4.9, 13.9]], [869, 240.8, '', [4.9, 12.5]], [869, 228.4, '', [4.9, 15.6]], [869, 181]], 4.9, 15.6)
}

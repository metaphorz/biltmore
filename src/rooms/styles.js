// styles.js : default finishes. A room file may override any room by id.
import { M } from '../kit/mats.js'
import { PR } from '../kit/finish.js'
const cr = 0xf0e4c4, br = 0x6b4429, buff = 0xe8d9b4
const winOak = { wood: 'oakRd', stone: 'oakRd', fw: .065 } // one large pane in every light: small panes only in the Banquet Hall, the Grand Staircase and the kitchens (photographs)
export const S = {
  servant: { pri: 1, lm: 4, wall: ['plasterT', cr], base: { h: .2, mat: ['paint', br] }, rail: { y: .92, mat: ['paint', br] }, floor: 'pineF', ceil: { mat: 'ceil' }, case: { w: .11, mat: ['paint', br] }, door: { style: 'p4', mat: 'oak', tint: 0xd8c8b8 }, win: winOak, lamp: 'bulb' },
  bath: { pri: 1, lm: 5, bands: [[0, 1.32, 'tileW'], [1.32, null, ['plasterT', 0xa8705e]]], base: { h: .15, d: .02, mat: ['ceram', 0xf0ebe0] }, rail: { y: 1.29, prof: PR.rail(.06, .025), mat: ['ceram', 0xf0ebe0] }, floor: 'tileMos', ceil: { mat: 'ceil' }, case: { w: .12, mat: 'oakRd' }, door: { style: 'p4', mat: 'oakRd' }, win: winOak, lamp: 'opal' },
  closet: { pri: 0, lm: 3, wall: ['plasterT', cr], base: { h: .15, mat: 'white' }, floor: 'pineF', ceil: { mat: 'ceil' }, case: { w: .1, mat: 'white' }, door: { style: 'p4', mat: 'paint', tint: 0xeee6d6 }, win: winOak },
  guest: { pri: 3, lm: 6, wall: ['damaskB', 0xb9b38a], base: { h: .22, mat: 'white' }, corn: { h: .2, mat: 'white' }, floor: 'oakF', ceil: { mat: 'ceil' }, case: { w: .15, mat: 'white', cap: { h: .14 } }, door: { style: 'p6', mat: 'oak' }, win: { wood: 'sash', fw: .065 }, lamp: 'none' },
  corridor: { pri: 2, lm: 5, wall: ['plasterT', 0xb07460], base: { h: .22, mat: 'oakDk' }, corn: { h: .16, mat: 'white' }, floor: 'oakB', ceil: { mat: 'ceil' }, case: { w: .13, mat: 'oakDk' }, door: { style: 'p6', mat: 'oak' }, win: winOak, lamp: 'opal' },
  hall2: { pri: 3, lm: 6, wall: ['plasterT', 0xb07058], dado: { h: 1.05, mat: 'oakDk', rows: [[.2, .98, .5]] }, base: { h: .2, mat: 'oakDk' }, corn: { h: .26, mat: 'white' }, floor: 'oakF', ceil: { mat: 'ceil' }, case: { w: .16, mat: 'oakDk', cap: { h: .14 } }, door: { style: 'p6', mat: 'oak' }, win: winOak, lamp: 'opal' },
  stoneHall: { pri: 5, lm: 8, wall: 'lime', base: { h: .3, d: .03, mat: 'limeP' }, floor: 'flag', ceil: { mat: 'ceil' }, case: { w: .2, d: .05, mat: 'limeP', prof: PR.stoneA() }, door: { style: 'p6', mat: 'oak' }, win: { stone: 'limeP', wood: 'sash', fw: .065 }, lamp: 'none' },
  loggia: { pri: 1, lm: 6, wall: 'limeX', base: null, floor: 'pave', ceil: { mat: 'plaster' }, case: null, win: winOak, lamp: 'lantern' },
  tiled: { pri: 2, lm: 5, bands: [[0, 1.55, 'tileW'], [1.55, null, ['plasterT', 0xefe3bf]]], base: { h: .15, d: .02, mat: ['ceram', 0xd8cdb8] }, rail: { y: 1.52, prof: PR.rail(.06, .025), mat: ['ceram', 0xf0ebe0] }, floor: 'tileFl', ceil: { mat: 'ceil' }, case: { w: .11, mat: 'oakRd' }, door: { style: 'p4', mat: 'oak' }, win: winOak, lamp: 'opal' },
  stoneCorr: { pri: 2, lm: 5, wall: 'rubble', base: null, floor: 'concrete', ceil: { mat: 'brickW' }, case: null, jamb: 'brickW', door: { style: 'plank', mat: 'oak' }, win: winOak, lamp: 'bulb' },
  brickRoom: { pri: 1, lm: 4, wall: 'brickW', base: null, floor: 'concrete', ceil: { mat: 'brickW' }, case: null, jamb: 'brickW', door: { style: 'plank', mat: 'oak' }, win: winOak, lamp: 'bulb' },
  sub: { pri: 0, lm: 3, wall: 'rubble', base: null, floor: 'concrete', ceil: { mat: 'brickW' }, case: null, jamb: 'brickW', door: { style: 'plank', mat: 'oak' }, win: winOak, lamp: 'bulb' },
  attic: { pri: 1, lm: 3, wall: ['plasterT', cr], base: { h: .16, mat: ['paint', br] }, floor: 'pineF', ceil: { mat: 'ceil' }, case: { w: .1, mat: ['paint', br] }, door: { style: 'p4', mat: 'oak', tint: 0xd8c8b8 }, win: winOak, lamp: 'bulb' },
  lift: { pri: 1, lm: 5, wall: 'oakRd', dado: { h: 2.0, mat: 'oakRd', rows: [[.16, 1.0, .5], [1.08, 1.9, .5]] }, base: { h: .12, mat: 'oakRd' }, floor: 'oakB', ceil: { mat: 'oakRd' }, case: null, jamb: 'oakRd', door: { style: 'glz', mat: 'oak' }, win: winOak, lamp: 'opal' },
  shaft: { pri: 1, lm: 4, wall: ['plasterT', 0xb07460], base: null, floor: 'concrete', ceil: { mat: 'ceil' }, case: { w: .1, mat: ['paint', br] }, door: { style: 'p4', mat: 'oak' }, win: winOak, lamp: 'none' }
}
// which style a room gets when no room file says otherwise
export function guess (r) {
  const n = r.name.toLowerCase(), L = r.level
  if (/^lift/.test(r.id)) return S.lift
  if (/stair2_/.test(r.id)) return S.shaft
  if (L < 0) return S.sub
  if (L === 0) { if (/stone corridor|brick arch/.test(n)) return S.stoneCorr; if (/store|safe|trunk|workroom|passage|lobby|stair/.test(n)) return S.brickRoom; if (/bedroom|servant's room/.test(n)) return S.servant; return S.tiled }
  if (/loggia|porch/.test(n)) return S.loggia
  if (/bath|closet \(w|water closet|toilet|cloak/.test(n)) return S.bath
  if (/closet|linen|store/.test(n)) return S.closet
  if (L >= 4) return S.attic
  if (/servant|maid|housekeeper/.test(n)) return S.servant
  if (/hall|corridor|lobby|passage|stair|nook|steps/.test(n)) return L === 1 ? S.stoneHall : S.corridor
  return L === 1 ? S.stoneHall : S.guest
}

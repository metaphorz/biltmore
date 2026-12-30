// mats.js : material table. col = sRGB, layer = texture layer (src/tex), m = metres per texture tile, rough, metal, nrm = bump strength,
// pat = pattern: [type, a, b, joint] 1 ashlar(course h, mean length) 2 square tile 3 herringbone(w, l) 4 chevron(w, run) 5 planks(w, l) 6 brick(h, l) 7 slates 8 basket tile(Guastavino herringbone, thin) ; pv = per-piece variation
import { UVY } from './geo.js'
export const MATS = []
const byName = {}
export const M = new Proxy(byName, { get: (t, k) => { if (!(k in t)) throw new Error('no material ' + String(k)); return t[k] } })
const def = (name, o) => { byName[name] = MATS.length; MATS.push({ name, layer: 'plain', m: 1, col: 0xffffff, rough: .6, metal: 0, nrm: 1, pat: [0, 1, 1, 0], pv: 0, spec: .5, sheen: 0, ...o }) }
// stone
def('lime', { layer: 'stone', m: 1.6, col: 0xcabda4, rough: .82, pat: [1, .38, .9, .004], pv: .07 })          // interior ashlar
def('limeP', { layer: 'stone', m: 1.6, col: 0xccbfa8, rough: .8 })                                             // plain dressed limestone (mouldings)
def('limeX', { layer: 'stone', m: 1.9, col: 0xbfb29b, rough: .88, pat: [1, .42, 1.05, .005], pv: .13 })         // exterior ashlar
def('limeXP', { layer: 'stone', m: 1.9, col: 0xbaae98, rough: .88 })                                           // exterior dressed
def('limeDk', { layer: 'stone', m: 1.4, col: 0x9d917c, rough: .9 })                                            // weathered tops
def('rock', { layer: 'rock', m: 2.4, col: 0xafa28c, rough: .95, nrm: 1.6, pat: [1, .5, 1.1, .02], pv: .16 })   // rock faced base
def('rubble', { layer: 'rubble', m: 2.1, col: 0x84807a, rough: .9, nrm: 1.7 })
def('sand', { layer: 'stone', m: 1.2, col: 0xb49b7d, rough: .85 })
def('flag', { layer: 'stone', m: 2.4, col: 0xe4d8be, rough: .34, pat: [1, .95, 1.42, .004], pv: .05, nrm: .22 })   // hall floor flags
def('flagW', { layer: 'stone', m: 2.4, col: 0xe8d6b0, rough: .36, pat: [1, .78, .78, .004], pv: .06, nrm: .22 })   // cream floor slabs of the Winter Garden
def('marbleW', { layer: 'marble', m: 1.8, col: 0xe9e4da, rough: .22, nrm: .1 })
def('marbleF', { layer: 'marble', m: 2.2, col: 0xe2d9c8, rough: .28, pat: [2, .95, .95, .003], pv: .06, nrm: .15 })
def('marbleB', { layer: 'nero', m: 1.5, col: 0xbcbcbc, avg: 0x2b2927, rough: .16, nrm: .1 })
def('marbleR', { layer: 'marbleR', m: 1.5, col: 0x8c3a2c, rough: .2, nrm: .1 })
def('marbleY', { layer: 'marbleR', m: 1.6, col: 0xc9a662, rough: .22, nrm: .1 })
def('marbleBC', { layer: 'marbleB', m: .9, col: 0x2b2a29, rough: .34, nrm: .2 })                                          // the same black marble where it is carved
def('steelB', { layer: 'worn', m: .4, col: 0xaeb1b4, rough: .3, metal: .72, nrm: .2 })                                             // brushed steel, seen as pale metal even in a dark room
def('ironF', { layer: 'worn', m: .5, col: 0x3b3a39, rough: .6, nrm: .5 })                                                           // blackened cast iron without metallic reflection
def('globe', { layer: 'globe', m: 1, col: 0xb8a070, rough: .3 })
def('brickH', { layer: 'stone', m: 1.2, col: 0x9a7058, rough: .9, pat: [3, .062, .25, .008], pv: .3, nrm: .7 })           // herringbone lining of the Library fire
def('marbleG', { layer: 'marbleB', m: 1.5, col: 0x2f3d31, rough: .18, nrm: .1 })
def('pinkmar', { layer: 'marbleR', m: .9, col: 0xb8796a, rough: .24, nrm: .1 })                                          // baluster of the Winter Garden fountain
def('pinkst', { layer: 'marbleR', m: 1.6, col: 0xc39c8b, rough: .4, nrm: .2 })
def('marbleL', { layer: 'marbleR', m: .62, col: 0xe2cdbf, rough: .6, nrm: .4 })                                            // red Verona marble of the lions, bleached by the weather
def('pave', { layer: 'stone', m: 2.2, col: 0xb3a895, rough: .85, pat: [2, 1.1, 1.1, .006], pv: .09 })          // terrace paving
def('brickT', { layer: 'stone', m: 1.2, col: 0xa87b63, rough: .85, pat: [3, .1, .2, .006], pv: .16 })          // tiled terrace, herringbone brick
def('gran', { layer: 'stone', m: 1.2, col: 0x8f8a83, rough: .8 })
def('verdiCrst', { layer: 'crst', m: 1, col: 0x668f88, rough: .75, nrm: 1.5 })                                                       // panels of the ridge crest
def('paveY', { layer: 'stone', m: 1.2, col: 0xb8a078, rough: .85, pat: [6, .11, .3, .007], pv: .13 })          // tan paving bricks of the carriage porch
// tile
def('guast', { layer: 'stone', m: .8, col: 0xd9c7a4, rough: .55, pat: [3, .152, .305, .012], pv: .1, nrm: .7 }) // Guastavino herringbone vault
def('tileW', { layer: 'plain', m: 1, col: 0xeee9dc, rough: .16, pat: [6, .076, .152, .003], pv: .05, spec: .6 }) // glazed brick tile
def('tileP', { layer: 'plain', m: 1, col: 0xe8dfc9, rough: .18, pat: [6, .1, .2, .004], pv: .06, spec: .6 })   // pool tile
def('poolV', { layer: 'plain', m: 1, col: 0xead9b8, rough: .2, pat: [6, .15, .3, .007], pv: .12, spec: .6, nrm: .8 })   // cream glazed vault tile
def('poolT', { layer: 'plain', m: 1, col: 0xe9dfc8, rough: .17, pat: [6, .066, .2, .005], pv: .09, spec: .6 })          // pool walls
def('brickP', { layer: 'plaster', m: 1.1, col: 0xe2d8c4, rough: .72, nrm: 1.2, pat: [6, .068, .21, .006], pv: .1 })          // whitewashed brick
def('mapleR', { layer: 'oak', m: 1.2, col: 0x8e5a34, rough: .2, pat: [5, .058, 1.9, .0012], pv: .22, nrm: .25, spec: .6 })  // old red-brown maple boards
def('mapleL', { layer: 'oak', m: 1.2, col: 0xa6702f, rough: .12, pat: [5, .03, 2.6, .0007], pv: .16, nrm: .2, spec: .6 })  // bowling lanes
def('poolF', { layer: 'plain', m: 1, col: 0xe9dfc8, rough: .15, pat: [6, .1, .205, .006], pv: .06, spec: .6 })          // pool floor
def('gymW', { layer: 'plain', m: 1, col: 0xe6dcc6, rough: .16, pat: [6, .152, .152, .003], pv: .05, spec: .6 })
def('gymF', { layer: 'plain', m: 1, col: 0xc8bba0, rough: .32, pat: [2, .1, .1, .0045], pv: .08, spec: .5 })
def('floorP', { layer: 'plaster', m: 2.4, col: 0xb8b2a2, rough: .24, nrm: .1 })                                         // painted concrete
def('tileK', { layer: 'plain', m: 1, col: 0xe8e1cf, rough: .15, pat: [6, .152, .2, .0025], pv: .05, spec: .6 })          // kitchen wall tile
def('tileKf', { layer: 'stone', m: 1, col: 0x7e4b3b, rough: .4, pat: [2, .152, .152, .003], pv: .1, nrm: .35 })          // kitchen floor, brown-red clay
def('tileTn', { layer: 'stone', m: 1, col: 0xa67a58, rough: .42, pat: [2, .152, .152, .003], pv: .12, nrm: .35 })         // laundry floor, tan
def('oakK', { layer: 'oak', m: 1.1, col: 0x6e462a, rough: .42, nrm: .6 })                                                // kitchen doors and frames
def('ironK', { layer: 'plaster', m: .9, col: 0x33312f, rough: .52, spec: .35, nrm: .25 })                                // blacked range and hood
def('copperK', { layer: 'worn', m: .5, col: 0xc87a4c, rough: .24, metal: .86, nrm: .2 })                                // polished kitchen copper
def('tileDk', { layer: 'stone', m: 1, col: 0x3c3a34, rough: .4, nrm: .3 })                                               // dark inset floor tile
def('zinc', { layer: 'worn', m: .9, col: 0xa8a69c, rough: .42, metal: .55, nrm: .5 })                                  // zinc sheets of the cold rooms
def('frost', { layer: 'plain', col: 0xe4d6b0, rough: .4, trans: .35, spec: .5, nrm: .6 })                                // obscured glass
def('tileFl', { layer: 'stone', m: 1, col: 0xc39a6b, rough: .45, pat: [2, .152, .152, .004], pv: .12, nrm: .4 })
def('tileRd', { layer: 'stone', m: 1, col: 0x9b4f38, rough: .45, pat: [2, .152, .152, .004], pv: .14, nrm: .4 })
def('tileMos', { layer: 'plain', m: 1, col: 0xe9e5da, rough: .3, pat: [2, .025, .025, .0025], pv: .06 })
def('jasper', { layer: 'plain', m: 1, col: 0x6f8fb0, rough: .3, pat: [2, .15, .15, .004], pv: .08 })
def('brickW', { layer: 'plaster', m: 1.2, col: 0xe2dbcb, rough: .8, pat: [6, .075, .215, .009], pv: .06, nrm: .7 })  // whitewashed brick
def('brickR', { layer: 'stone', m: 1.2, col: 0x9a5038, rough: .88, pat: [6, .075, .215, .01], pv: .2, nrm: .7 })
def('limeXO', { layer: 'stone', m: 1.2, col: 0x908a7c, rough: .92, pat: [1, .46, .95, .006], pv: .12, nrm: .7 })    // the same limestone high up on chimneys and gables, greyed by the weather
def('brickX', { layer: 'stone', m: 1.2, col: 0xc9a877, rough: .88, pat: [6, .068, .3, .008], pv: .14, nrm: .6 })     // buff brick of the rear walls
// wood
def('oakF', { layer: 'oak', m: 1.1, col: 0xa9773f, rough: .34, pat: [3, .09, .54, .0012], pv: .2, nrm: .35 })     // herringbone oak floor
def('oakChev', { layer: 'oak', m: 1.2, col: 0xb28249, rough: .3, pat: [4, .16, 1.15, .0014], pv: .18, nrm: .3 })  // Banquet Hall chevrons
def('oakB', { layer: 'oak', m: 1.2, col: 0x8d5c30, rough: .4, pat: [5, .11, 2.4, .0014], pv: .16, nrm: .4 })      // boards
def('pineF', { layer: 'oak', m: 1.2, col: 0x8a5a35, rough: .5, pat: [5, .09, 2.8, .0016], pv: .16, nrm: .5 })
def('mapleF', { layer: 'oak', m: 1.3, col: 0xc89a5c, rough: .25, pat: [5, .05, 2.2, .0008], pv: .12, nrm: .2 })
def('oak', { layer: 'oak', m: 1.1, col: 0x7d5230, rough: .45, nrm: .6 })
def('oakDk', { layer: 'oak', m: 1.1, col: 0x4a2f1c, rough: .46, nrm: .6 })
def('oakRd', { layer: 'oak', m: 1.1, col: 0x7a4a30, rough: .42, nrm: .6 })     // Oak Sitting Room, Billiard Room
def('oakHn', { layer: 'oak', m: 1.1, col: 0xa87743, rough: .45, nrm: .6 })     // Winter Garden ribs
def('walnut', { layer: 'walnut', m: 1.3, col: 0x65402a, rough: .36, nrm: .45 })
def('walnutL', { layer: 'walnut', m: 1.3, col: 0x8d5a38, rough: .36, nrm: .45 })
def('mahog', { layer: 'walnut', m: 1.4, col: 0x4e2a1d, rough: .28, nrm: .35 })
def('ebony', { layer: 'walnut', m: 1.2, col: 0x17120f, rough: .26, nrm: .3 })
def('vaultBd', { layer: 'oak', m: 1.4, col: 0x643322, rough: .5, pat: [5, .14, 3.2, .003], pv: .18, nrm: .7 })
def('pine', { layer: 'oak', m: 1.2, col: 0xb68c58, rough: .55, nrm: .5 })
def('white', { layer: 'plaster', m: 1.5, col: 0xece6d8, rough: .42, nrm: .12 })   // white painted wood
def('cream', { layer: 'plaster', m: 1.5, col: 0xe4d9bd, rough: .5, nrm: .15 })
def('paintG', { layer: 'plaster', m: 1.5, col: 0x2a3a2c, rough: .4, nrm: .15 })
def('paintBk', { layer: 'plaster', m: 1.5, col: 0x1b1a18, rough: .38, nrm: .15 })
def('sage', { layer: 'plaster', m: 1.5, col: 0x98a392, rough: .45, nrm: .12 })    // painted woodwork
def('buffP', { layer: 'plaster', m: 1.5, col: 0xc7a878, rough: .45, nrm: .12 })
def('creamP', { layer: 'plaster', m: 1.5, col: 0xe8dcbc, rough: .45, nrm: .12 })
def('pipeG', { layer: 'worn', m: .5, col: 0x33493f, rough: .5, nrm: .5 })
def('greenB', { layer: 'plaster', m: 1.5, col: 0x343d34, rough: .4, nrm: .12 })
def('oliveP', { layer: 'plaster', m: 1.5, col: 0x6b6a4a, rough: .45, nrm: .12 })
def('paint', { layer: 'plaster', m: 1.5, col: 0xffffff, rough: .5, nrm: .15 })    // any colour through tint
// plaster and wall coverings
def('plaster', { layer: 'plaster', m: 2.2, col: 0xe9e1cf, rough: .9, nrm: .24 })
def('plasterT', { layer: 'plaster', m: 2.2, col: 0xffffff, rough: .92, nrm: .2 }) // tintable
def('terra', { layer: 'plaster', m: 2.2, col: 0xb2806a, rough: .92, nrm: .4 })
def('terraB', { layer: 'plaster', m: 1.6, col: 0xd8b494, rough: .9, nrm: .4 })                                                    // buff terracotta of the garden figures
def('ceil', { layer: 'plaster', m: 2.4, col: 0xefe9db, rough: .95, nrm: .3 })
def('damask', { layer: 'damask', m: .62, col: 0xffffff, rough: .55, nrm: .5, sheen: .5 })
def('damaskB', { layer: 'damaskB', m: .8, col: 0xffffff, rough: .6, nrm: .4, sheen: .4 })
def('cutvel', { layer: 'cutvel', m: .7, col: 0xffffff, rough: .8, nrm: .7, sheen: .8 })
def('leatherW', { layer: 'damaskB', m: .42, col: 0x38241a, rough: .42, nrm: .7 })
def('canvasG', { layer: 'damaskB', m: .5, col: 0xb08d4c, rough: .5, nrm: .4, metal: .25 })
def('fabric', { layer: 'weave', m: .16, col: 0xffffff, rough: .9, nrm: .5, sheen: .3 })
def('velvet', { layer: 'velvet', m: .5, col: 0xffffff, rough: .85, nrm: .3, sheen: 1 })
def('silk', { layer: 'weave', m: .1, col: 0xffffff, rough: .45, nrm: .2, sheen: .6 })
def('linen', { layer: 'weave', m: .12, col: 0xf1ece0, rough: .9, nrm: .3 })
def('carpet', { layer: 'velvet', m: .4, col: 0xffffff, rough: 1, nrm: .8, sheen: .3 })
def('leather', { layer: 'leather', m: .4, col: 0xffffff, rough: .4, nrm: .5 })
def('sheer', { layer: 'weave', m: .1, col: 0xf4efe2, rough: .9, nrm: .2, trans: .62 })
def('blind', { layer: 'weave', m: .12, col: 0xf1ece0, rough: .9, nrm: .3, trans: .5 })
// metal
def('gold', { layer: 'worn', m: .5, col: 0xd8a647, rough: .32, metal: 1, nrm: .3 })
def('goldD', { layer: 'worn', m: .5, col: 0xa87c36, rough: .42, metal: 1, nrm: .4 })
def('brass', { layer: 'worn', m: .4, col: 0xc9a04e, rough: .25, metal: 1, nrm: .2 })
def('bronze', { layer: 'worn', m: .5, col: 0x5b4630, rough: .4, metal: 1, nrm: .5 })
def('bronzeS', { layer: 'worn', m: .4, col: 0x7a5c40, rough: .42, metal: .55, nrm: .4 })                                 // cast figures: brown skin with worn lights
def('iron', { layer: 'worn', m: .4, col: 0x2b2a28, rough: .5, metal: .7, nrm: .6 })
def('sash', { layer: 'worn', m: .5, col: 0x2c241d, rough: .5, nrm: .3 })
def('ironG', { layer: 'worn', m: .4, col: 0x6b6a62, rough: .42, metal: .8, nrm: .5 })
def('steel', { layer: 'worn', m: .4, col: 0xb9b7b0, rough: .24, metal: 1, nrm: .2 })
def('copper', { layer: 'worn', m: .4, col: 0xb56b45, rough: .25, metal: 1, nrm: .2 })
def('silver', { layer: 'worn', m: .4, col: 0xd9d6cf, rough: .2, metal: 1, nrm: .15 })
def('verdi', { layer: 'patina', m: 2, col: 0x5c9089, rough: .75, nrm: .7 })
def('lead', { layer: 'patina', m: 2, col: 0x80837f, rough: .7, nrm: .5 })
// other
def('slate', { layer: 'slate', m: 1.6, col: 0x5a656c, rough: .7, pat: [7, .2, .28, .004], pv: .22, nrm: .8 })
def('concrete', { layer: 'plaster', m: 2.4, col: 0xa7a197, rough: .6, nrm: .4 })
def('glassK', { layer: 'plain', col: 0x10161b, rough: .06, spec: 1.4 })            // dark window glass of buildings that are not entered
def('stucco', { layer: 'plaster', m: 1.5, col: 0xffffff, rough: .96, nrm: 1.3 })      // tinted rough-cast outside
def('glassW', { layer: 'plain', col: 0xe8f0ee, rough: .035, spec: 1, nrm: 0 })           // window glass (transparent pass)
def('glassA', { layer: 'plain', col: 0xffd8a0, rough: .3, spec: .6, emis: 1.7 })  // amber lantern panes
def('glassF', { layer: 'plain', col: 0xfff0d8, rough: .35, spec: .6, emis: 3.5 })  // lit lamp glass / shade
def('flame', { layer: 'plain', col: 0xffd9a0, rough: 1, emis: 14 })
def('crystal', { layer: 'plain', col: 0xc8d4d6, rough: .04, metal: .35, spec: 1 })   // cut glass (opaque stand-in)
def('shade', { layer: 'weave', m: .1, col: 0xf6e4bd, rough: .9, emis: 1.7 })
def('mirror', { layer: 'plain', col: 0xe6e8e6, rough: 0, metal: 1, nrm: 0 })
def('libw', { layer: 'libw', m: .92, col: 0xbcbcbc, avg: 0x984728, rough: .7, nrm: .5, sheen: .5 })       // wall cloth of the Library
def('dragon', { layer: 'dragon', m: 1, col: 0xbcbcbc, avg: 0xc9cfd8, rough: .1, spec: .7 })       // blue dragons on the deep bowls of the Library
def('china', { layer: 'china', m: .5, col: 0xbcbcbc, avg: 0xdfe3ee, rough: .1, spec: .7 })
def('porc', { layer: 'plain', col: 0xf0eee6, rough: .1, spec: .7 })
def('ceram', { layer: 'plain', col: 0xffffff, rough: .15, spec: .6 })
def('terrac', { layer: 'stone', m: .8, col: 0xb06a45, rough: .85 })
def('books', { layer: 'books', m: 1, col: 0xb8b2aa, avg: 0x6a4a38, rough: .6, nrm: 1 })
def('leaf', { layer: 'leaf', m: .3, col: 0x465c30, rough: .5, nrm: .5, trans: .3 })
def('leafC', { layer: 'leafc', m: 1, col: 0x47552f, rough: .75, spec: .25, trans: .36, pat: [-1, 1, 1, 0], avg: 0x414f2a })
def('conic', { layer: 'conic', m: 1, col: 0x3d5034, rough: .75, spec: .25, trans: .3, pat: [-1, 1, 1, 0], avg: 0x35462c })
def('leafD', { layer: 'leaf', m: .3, col: 0x2e4528, rough: .45, nrm: .5, trans: .3 })
def('bark', { layer: 'bark', m: .8, col: 0x6e6152, rough: .95, nrm: 1 })
def('soil', { layer: 'rock', m: .8, col: 0x3a2d22, rough: 1 })
def('grass', { layer: 'grass', m: 3, col: 0x566b34, rough: .95, nrm: .8 })
def('lawn', { layer: 'lawn', m: 3.25, col: 0x4f6230, rough: .95, nrm: .8 })                  // mown in passes
def('gravel', { layer: 'gravel', m: 1.6, col: 0xaaa7a3, rough: .95 })
def('asph', { layer: 'gravel', m: 1.2, col: 0x8d8a85, rough: .95, nrm: .5 })
def('water', { layer: 'plain', col: 0x2d4a44, rough: .03, spec: 1 })
def('fur', { layer: 'velvet', m: .4, col: 0xffffff, rough: .95, nrm: 1 })
def('bone', { layer: 'plaster', m: .6, col: 0xcdb994, rough: .6 })
def('baize', { layer: 'weave', m: .1, col: 0x1f5a3a, rough: .95, sheen: .4 })
def('plain', { layer: 'plain', col: 0xffffff, rough: .7 })
def('black', { layer: 'plain', col: 0x0b0a09, rough: .8 })
def('art', { layer: 'plain', col: 0xffffff, rough: .55 })                         // pictures: own texture
// coloured fabrics (the texture holds the colours)
def('needle', { layer: 'needle', m: .55, col: 0xbcbcbc, avg: 0x6d5a4c, rough: .95, nrm: .4, sheen: .3 })
def('toile', { layer: 'toile', m: .6, col: 0xbcbcbc, avg: 0xb9bfc4, rough: .9, nrm: .3 })
def('chintz', { layer: 'chintz', m: .72, col: 0xbcbcbc, avg: 0xcbb697, rough: .6, nrm: .2 })
def('vine', { layer: 'vine', m: .6, col: 0xbcbcbc, avg: 0xa07030, rough: .8, nrm: .4, sheen: .4 })
def('swag', { layer: 'swag', m: 1.0, col: 0xbcbcbc, avg: 0x9e7a53, rough: .85, nrm: .5, sheen: .5 })      // Salon ceiling
def('verd', { layer: 'verd', m: .85, col: 0xbcbcbc, avg: 0x8c8c78, rough: .85, nrm: .5, sheen: .3 })      // Salon chairs
def('sten', { layer: 'sten', m: 1, col: 0xbcbcbc, avg: 0x9a7050, rough: .72, nrm: 0 })                    // eight stencil bands, own uv
def('stamp', { layer: 'stamp', m: 1.2, col: 0xbcbcbc, avg: 0xb08a5c, rough: .7, nrm: .4 })                 // Music Room walls
def('scut', { layer: 'scut', m: .50, col: 0xbcbcbc, avg: 0x6e3c28, rough: .85, nrm: .8, sheen: .15 }); UVY[byName.scut] = 50 / 80       // Breakfast Room chairs
def('oakW', { layer: 'oak', m: 1.1, col: 0x99623e, rough: .4, nrm: .6 })       // red-brown panelling, second floor
def('gcanv', { layer: 'plaster', m: 1.6, col: 0xd2ab62, rough: .5, nrm: .3, metal: .12 })   // Mr Vanderbilt's gold canvas
def('louis', { layer: 'louis', m: 1.08, col: 0xbcbcbc, avg: 0x8c7562, rough: .85, nrm: .6, sheen: .5 }); UVY[byName.louis] = 1080 / 1242       // Louis XV Room walls
def('damf', { layer: 'damf', m: .92, col: 0xffffff, rough: .6, nrm: .4, sheen: .4 })
def('paisley', { layer: 'paisley', m: .62, col: 0xffffff, rough: .5, nrm: .4, sheen: .5 })
def('sprig', { layer: 'sprig', m: .6, col: 0xffffff, rough: .7, nrm: .2 })
def('clwp', { layer: 'clwp', m: 1.118, col: 0xbcbcbc, avg: 0x717c82, rough: .8, nrm: .06 }); UVY[byName.clwp] = 1.118 / .688 // Claude Room paper: the damask of the next room in blue
def('geo', { layer: 'geo', m: .6, col: 0xbcbcbc, rough: .8, nrm: .2 })                         // Tyrolean Room paper
def('stove', { layer: 'stove', m: .62, col: 0xbcbcbc, rough: .18, spec: .7, nrm: .5 })          // stove tiles
def('mvel', { layer: 'mvel', m: .52, col: 0xbcbcbc, avg: 0x4f3a31, rough: .85, nrm: .8, sheen: .1 }); UVY[byName.mvel] = 1000 / 1300       // Mrs Vanderbilt's bedroom
def('treeb', { layer: 'treeb', m: .6, col: 0xbcbcbc, avg: 0xa6a190, rough: .92, nrm: .4 })                                  // Salon chairs: one tile is one panel with one blue tree
def('copperB', { layer: 'worn', m: .22, col: 0xb07c5c, rough: .46, metal: .55, nrm: .5 })       // brushed bases of hanging pans
def('tin', { layer: 'worn', m: .3, col: 0x86827a, rough: .4, metal: .8, nrm: .3 })               // tinned insides
def('crust', { layer: 'plaster', m: .22, col: 0xffffff, rough: .84, nrm: .6 })               // bread and pastry
def('peel', { layer: 'plain', col: 0xffffff, rough: .5, spec: .4 })                           // fruit and vegetables, colour by tint
def('bilceil', { layer: 'bilceil', m: 2.4, col: 0xbcbcbc, avg: 0xd8aa78, rough: .6, nrm: 1 })      // Billiard Room ceiling
def('bfceil', { layer: 'bfceil', m: 1, col: 0xbcbcbc, avg: 0xb08a72, rough: .72, nrm: 1.3 })       // vine on the plaster ribs of the Breakfast Room ceiling, four lengths in one tile
def('smoke', { layer: 'smoke', m: 1.10, col: 0xbcbcbc, avg: 0x747768, rough: .86, nrm: .35 })
def('gleaf', { layer: 'gleaf', m: 1.0, col: 0xbcbcbc, avg: 0xb08030, rough: .42, nrm: .3, spec: .6 })
def('wpaper', { layer: 'wpaper', m: .7, col: 0xffffff, rough: .85, nrm: .3 })
def('stripe', { layer: 'stripe', m: .5, col: 0xffffff, rough: .6, nrm: .2, sheen: .3 })
def('cane', { layer: 'cane', m: .06, col: 0xc9a768, rough: .6, nrm: .8 })
def('wicker', { layer: 'wicker', m: .16, col: 0xb8915a, rough: .75, nrm: 1.4 })
// carved ornament: strips (egg, acan, bead, guil) want v = 0..1 over the strip; fields (carv, strapw, trac) repeat every m metres
for (const [n, col, o] of [['lime', 0xcfc0a4, { rough: .82, nrm: 1.6 }], ['limeX', 0xc4b291, { rough: .9, nrm: 1.8 }], ['oak', 0x7d5230, { rough: .45, nrm: 1.4 }], ['oakDk', 0x4a2f1c, { rough: .46, nrm: 1.4 }], ['walnut', 0x4b2d1c, { rough: .36, nrm: 1.3 }], ['gold', 0xd8a647, { rough: .34, metal: 1, nrm: 1.2 }], ['white', 0xece6d8, { rough: .45, nrm: 1.2 }], ['ceil', 0xefe9db, { rough: .9, nrm: 1.4 }], ['verdi', 0x5a8c85, { rough: .75, nrm: 1.4 }], ['marbleB', 0x282726, { rough: .30, nrm: 1.3 }], ['bronze', 0x6b5638, { rough: .42, metal: 1, nrm: 1.4 }]])
  for (const [k, l, m] of [['Egg', 'egg', 1], ['Acan', 'acan', 1], ['Bead', 'bead', 1], ['Guil', 'guil', 1], ['Carv', 'carv', .7], ['Strap', 'strapw', .8], ['Trac', 'trac', 1]]) def(n + k, { layer: l, m, col, ...o })
for (const [k, l] of [['Fleur', 'fleur'], ['Knot', 'knot'], ['Arab', 'arab']]) def('limeX' + k, { layer: l, m: 1, col: 0xc4b291, rough: .9, nrm: 1.5 })
def('canopy', { layer: 'grass', m: 3, col: 0x4a5f2e, rough: .95, nrm: .8 }) // the film's woods seen from afar
def('spray', { layer: 'plain', m: 1, col: 0xf4f8fa, rough: .5, trans: .7, pat: [-1, 1, 1, 0] }) // drops of a water jet, film only
def('ironGl', { layer: 'worn', m: .6, col: 0x1b1b1e, rough: .30, spec: .5, nrm: .22 }) // black enamelled ironwork of the Grand Staircase
def('globeW', { layer: 'plain', col: 0xe9ebe6, rough: .42, trans: .55, spec: .5, nrm: .1 }) // frosted lamp globe, unlit
def('clvel', { layer: 'clvel', m: .42, col: 0xbcbcbc, avg: 0x99695a, rough: .85, nrm: .8, sheen: .15 }); UVY[byName.clvel] = 42 / 54.6       // Claude Room: bed, curtains, cushion
def('rosedam', { layer: 'rosedam', m: .25, col: 0xbcbcbc, avg: 0xa83e58, rough: .55, nrm: .6, sheen: .10 }); UVY[byName.rosedam] = 25 / 43       // Library: chairs and sofas
def('crewel', { layer: 'crewel', m: 1.76, col: 0xbcbcbc, avg: 0x9a8a6c, rough: .9, nrm: .5, sheen: .2 }); UVY[byName.crewel] = 176 / 46 // embroidered strip 1.76 x .46 m: valances of the Second Floor Living Hall
def('golddam', { layer: 'golddam', m: .52, col: 0xbcbcbc, avg: 0xb39327, rough: .5, nrm: .5, sheen: .15 }) // gold damask with pineapples: settee and chairs there
def('giltA', { layer: 'worn', m: .5, col: 0xc6a566, rough: .4, metal: .85, nrm: .35 })                               // old water gilding, rubbed: cassone, tabernacle mirror
def('crimdam', { layer: 'crimdam', m: 1.118, col: 0xbcbcbc, avg: 0xa64d57, rough: .56, nrm: .06, sheen: .12 }); UVY[byName.crimdam] = 1.118 / .688   // Damask Room: wall
def('tyrpap', { layer: 'tyrpap', m: .457, col: 0xbcbcbc, avg: 0xc3baa4, rough: .8, nrm: .05 }); UVY[byName.tyrpap] = .457 / .510            // Tyrolean Chimney Room: wall
def('oakHun', { layer: 'oak', m: 1.2, col: 0xb0804c, rough: .3, pat: [4, .0523, .404, .0010], pv: .15, nrm: .3 })            // guest rooms in the south wing: narrow boards in point pattern, bands of 40 cm (measured in int 390)
def('limeS', { layer: 'stone', m: 1.6, col: 0xcabda4, rough: .82, pat: [1, .42, 1.15, .0016], pv: .055 }) // Grand Staircase: smooth ashlar with hair joints (photographs 198, 205)
def('fandam', { layer: 'fandam', m: .42, col: 0xbcbcbc, avg: 0xd2ae76, rough: .5, nrm: .3, sheen: .12 }) // Louis XV Room: gold silk damask of the daybed and armchairs (int 286, 288)
def('louisB', { layer: 'louisb', m: 1.08, col: 0xbcbcbc, avg: 0x7c6152, rough: .85, nrm: .6, sheen: .3 }); UVY[byName.louisB] = 1080 / 1242 // the same velvet lying on the bed
def('armW', { layer: 'walnut', m: 1.3, col: 0x744427, rough: .2, nrm: .5 })                                                   // wardrobe of the Tyrolean Chimney Room: burnished red walnut
def('persfl', { layer: 'persfl', m: .64, col: 0xbcbcbc, avg: 0xd5c9b1, rough: .85, nrm: .3, sheen: .1 })                             // armchairs of the Third Floor Living Hall: printed cloth
def('oakMh', { layer: 'oak', m: 1.1, col: 0x6e3623, rough: .34, nrm: .55 })                                              // rails, base boards, cases and doors of the second-floor halls (int 343, 344): stained reddish brown, .5 of the wall's brightness
def('marbleV', { layer: 'breche', m: .78, col: 0xbcbcbc, avg: 0xd5cac0, rough: .2, nrm: .1 })                              // mantel of Mrs. Vanderbilt's Bedroom: pale breccia with violet veins (int 308, 310)
def('goldW', { layer: 'worn', m: .5, col: 0xe6cf9c, rough: .30, metal: 1, nrm: .3 })   // pale gilding of the standing mirror in Mrs Vanderbilt's room
def('palam', { layer: 'palam', m: .92, col: 0xbcbcbc, avg: 0xc4b6a8, rough: .7, nrm: .25 })                                // Morland Room: tree-of-life chintz of the bed (int 300, 301)
def('spray', { layer: 'spray', m: .50, col: 0xbcbcbc, avg: 0xccc0ad, rough: .65, nrm: .25 })                               // Watson Room: tulip sprays of the bedspreads (int 399)
def('fernt', { layer: 'fernt', m: .62, col: 0xbcbcbc, avg: 0xa48b6d, rough: .85, nrm: .4, sheen: .2 })                     // Morland Room: woven foliage of the tufted settee (int 300)
def('lacq', { layer: 'plain', m: 1, col: 0x131210, rough: .13, spec: 1.1, nrm: 0 })                                          // Gun Room: black lacquer of cases, dado and hood (int 088, 218, 220)
def('tilePk', { layer: 'plain', m: 1, col: 0xb8928c, rough: .34, pat: [2, .145, .145, .0022], pv: .05, spec: .6 })          // Gun Room: dull pink tiles of the corner chimney (int 218)
def('gunred', { layer: 'gunred', m: .24, col: 0xbcbcbc, avg: 0x8c4a38, rough: .85, nrm: .4, sheen: .3 })                    // Gun Room: rust-red carpet cloth of the buttoned chairs (int 088, 219)
def('ging', { layer: 'ging', m: .088, col: 0xbcbcbc, avg: 0xd5aea7, rough: .9, nrm: .5 })                                       // servants' dining room: red and white checked cotton (int 099, 352)
def('tileSd', { layer: 'stone', m: 1, col: 0xc79a62, rough: .36, pat: [2, .1036, .1036, .0026], pv: .1, nrm: .35 })          // servants' dining room: tan floor tiles of four inches (measured in int 099)
def('overs', { layer: 'overs', m: .188, col: 0xbcbcbc, avg: 0x7d7e83, rough: .92, nrm: .6 })                                   // servants' bedroom: navy and white woven bed cover (int 350)
def('wchk', { layer: 'wchk', m: .12, col: 0xbcbcbc, avg: 0xcbbdad, rough: .92, nrm: .6 })                                      // servants' bedroom: cream bed cover with white cords (int 348, 349)

def('tinl', { layer: 'tins', m: 1, col: 0xbcbcbc, avg: 0xc2ab85, rough: .5, nrm: .25 })                                              // canning pantry: sixteen printed labels, four by four on one surface (int 326, 327)
def('tileSq', { layer: 'plain', m: 1, col: 0xeee9dc, rough: .16, pat: [6, .1524, .1524, .0026], pv: .05, spec: .6 })                    // guest bathrooms: white wall tiles of six inches, broken joints (int 216)
def('tileBt', { layer: 'plain', m: 1, col: 0xdcd8d4, rough: .30, pat: [2, .108, .108, .0024], pv: .07 })                              // guest bathrooms: white floor tiles of 4 1/4 inches (int 216)
def('tileBd', { layer: 'plain', m: 1, col: 0xd6d0c6, rough: .32, pat: [2, .027, .108, .0020], pv: .08 })                              // small tiles of the floor's border (int 216)
def('rustp', { layer: 'rustp', m: 2.62, col: 0xbcbcbc, avg: 0x99967d, rough: .5, nrm: .5 })                                             // walk-in refrigerator: flaking paint on the end wall (int 397), one picture for the whole height
def('leafW', { layer: 'wist', m: 1, col: 0x506134, rough: .7, spec: .25, trans: .4, cut: .73, pat: [-1, 1, 1, 0], avg: 0x49592e })                    // wisteria: twigs with feathered leaves (ext 041). cut: how much light passes one card, for the light rays
def('marbleT', { layer: 'tenn', m: .9, col: 0x9a857c, rough: .2, nrm: .1 })                                                 // washstands by the pool: grey-pink marble with dark level seams (int 164, 165)
def('ribbed', { layer: 'ribc', m: .25, col: 0xffffff, rough: 1, nrm: 1, sheen: .25 })     // ribbed cloth of the stairs and passages (int 318), ribs along v
def('chipd', { layer: 'chipd', m: .78, col: 0xbcbcbc, avg: 0xb9bc9b, rough: .75, nrm: .25 })                  // Chippendale Room: paper
def('chipc', { layer: 'chipd', m: .46, col: 0xc4c4bc, avg: 0xbdbf9f, rough: .7, nrm: .3, sheen: .3 })       // the same drawing, smaller: hangings and seats
def('sewp', { layer: 'sewp', m: .62, col: 0xffffff, rough: .8, nrm: .15 })                                  // sewing room
def('hkp', { layer: 'hkp', m: .56, col: 0xffffff, rough: .8, nrm: .15 })                                    // housekeeper's room on the fourth floor
def('barkm', { layer: 'barkm', m: 1.1, col: 0x75685a, rough: .95, nrm: 1 })                                  // tulip trees of the avenues, CC0 scan
def('candle', { layer: 'plain', col: 0xff8a3c, rough: 1, emis: 1.1 })                                    // paper bags with a candle in them
def('bulb', { layer: 'plain', col: 0xffc45a, rough: 1, emis: 15 })                                        // small lamps on the winter evening's trees
export const lin = h => [16, 8, 0].map(s => { const c = (h >> s & 255) / 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4 })

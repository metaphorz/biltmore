// attic.js : which rooms are shaped by the roof above them (all, unless listed here) and which rooms keep outside surfaces that lie inside them
// west rooms of the third floor: lined slopes from a knee wall of 1.57 m, windows in niches 1.70 m wide that reach the ceiling (measured in int 300 and 395)
const WEST = { lin: { py: 248.5, h: 1.57, m: 1.84 }, side: -.125 }
// vaulted corridor: walls upright for 1.70 m, crest 3.70 m over the floor (int 380); the ceiling of the window bays stays below the crest
const VLT = { vault: { along: 'x', c: -9.5209, a: 1.3309, y: 13.8, rise: 2, n: 16 }, over: .36, side: .13 }
export const ATTIC = { living3: { knee: 2.05 }, madonna: WEST, morland: WEST, vandyke: WEST, watson: WEST, sh_stair: { over: -.6 }, banquet: false, garden: false, stair: false, sh2_cl: false, walk: false,
  corr3: VLT, corr3b: VLT }
// rooms whose volume is bounded by their own roofs only, not by a higher neighbour that overlaps their edge
export const OWN = { banquet: /^(bq|gb)/, stair: /^deck/ /* a slate plane runs on unseen below the round tower */ }
// true = nothing is cut inside this room
export const KEEP = { floggia: true, wloggia: true, porch: true, garden: true, walk: true }

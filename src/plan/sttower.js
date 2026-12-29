// sttower.js : outline of the stair tower on the front. Solved from two photographs (the straight front view and a close-up from below) and checked with the laser scan. Plan pixels
export const C0 = [371.4, 347.4], C1 = [371.4, 390.6], C2 = [400.3, 420.1], C3 = [437.3, 420.1], SE = 426.4 // south wall, slanting wall, east wall, front of the narrow strip beside the turret
export const GF = 353.2 // front wall of the gallery block: the scan puts it 36 cm behind the line on the published plan
// inside the walls are round: a quarter circle between the south and the east wall, as on the plan and in photograph 214. The windows stand in niches of the eight-sided outer wall
export const RI = 4.288, RC = [421.4, 374]
export const INNER = [[382, 331.5], [464.2, 331.5], [464.2, 414], ...Array.from({ length: 41 }, (_, i) => { const a = Math.PI / 2 * (1 + i / 40); return [+(RC[0] + RI * Math.cos(a) / .1088).toFixed(3), +(RC[1] + RI * Math.sin(a) / .1072).toFixed(3), 's'] })]
export const DRUM = { x: 422.2, y: 370.7, r: 4.46 } // the round platform on the roof
export const DOME = { x: 422.5, y: 373.4 } // axis of the round room under it (photographs 210 and 213)
export const LW = { ri: 4.44, ro: 4.50, a0: 294.5, a1: 349.5 } // round wall of the top landing: radii in metres, and where it runs in front of the closet of the Model Room (degrees, 0 north, 90 east)
export const circ = (r, n = 40, a0 = 0, a1 = Math.PI * 2) => Array.from({ length: n + (a1 - a0 < 6.28 ? 1 : 0) }, (_, i) => { const a = a0 + (a1 - a0) * i / n; return [+(DRUM.x + r * Math.cos(a) / .1088).toFixed(2), +(DRUM.y + r * Math.sin(a) / .1072).toFixed(2)] })

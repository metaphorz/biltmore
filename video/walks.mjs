// walks.mjs : where the camera of the night film goes: the walk of film/walks.mjs with other ways where the night asks for them. Keys: see there and tools/film/path.mjs
import { shots as day } from '../film/walks.mjs'
const E = 1.62, S = Object.fromEntries(day.map(s => [s.id, { ...s, keys: s.keys.slice() }])), said = k => k[6]?.say && [].concat(k[6].say)[0], from = (s, id) => { const i = s.keys.findIndex(k => said(k) === id); if (i < 0) throw new Error('no line ' + id); return i }
// over the lit fir by the pool, along the lanterns, to the front door
const w = S.walk; w.keys.splice(0, 5,
  [-3.4, 21.5, 292, 1, 9, 14, { f: 34, say: ['open', 5.2] }],
  [-5.2, 17.5, 240, .5, 9.0, 14, { s: .095, f: 37 }],
  [-6.4, 12.2, 184, 0, 8.6, 14, { s: .085, f: 42 }],
  [-4.2, 7.4, 126, 0, 9, 14, { s: .088, f: 45 }],
  [-1.6, 3.8, 80, 0, 9.6, 14, { s: .11, f: 47 }])
// Banquet Hall: round the tree first, then along the table
{ const a = from(w, 'banquet'), b = from(w, 'organ'); w.keys.splice(a, b - a,
  [36.69, E, 11.4, 33.4, 3.2, 7.4, { say: ['banquet'], f: 54 }],
  [36.1, 1.64, 10.0, 31.0, 4.4, 6.8, { on: ['Banquet', -.4], f: 58 }],
  [35.75, 1.66, 8.8, 30.7, 7.6, 6.6, { on: ['vault', .3], f: 62 }],
  [35.6, 1.7, 7.6, 30.7, 6.4, 6.7, { on: ['tree', .4], f: 62 }],
  [35.4, 1.8, 5.9, 30.6, 3.8, 6.7, { on: ['raised', 0], f: 58 }],
  [35.0, 1.9, 4.2, 30.6, 1.7, 6.5, { say: ['gifts'], f: 52 }],
  [34.6, 2.0, 2.6, 30.5, 2.0, 6.3, { on: ['children', .2], f: 50 }],
  [34.3, 2.4, 1.2, 28.6, 2.6, -3.5, { say: ['table'] }],
  [33.9, 3.0, .7, 28.4, 3.4, -8.5, { on: ['tapestries', .2] }]) }
{ const i = w.keys.findIndex(k => k[6]?.on?.[0] === 'contest'); w.keys[i] = [28.2, 4.3, -2.25, 28.9, 6.6, 9, { on: ['contest', .1] }]; w.keys[i + 1] = [27.6, 3.8, -2.3, 30.0, 7.8, 9.5, { on: ['organ', .4] }] }
for (const [word, d] of [['windows', .9], ['Give', 1.6], ['time', .9], ['Vanderbilts', 4.6]]) w.keys = w.keys.map(k => k[6]?.on?.[0] === word ? [...k.slice(0, 6), { ...k[6], on: [word, d] }] : k) // this voice speaks a little faster
// Library: right under the painted canvas while the voice names it, not already turning to the edge of the ceiling, whose figures look squashed from the far end
{ const i = w.keys.findIndex(k => k[0] === -43.0 && k[1] === 2.5); if (i < 0) throw new Error('Library walk changed'); w.keys.splice(i, 2, [-43.05, 2.4, 7.0, -39.1, 8.3, 7.2, { on: ['ceiling', .9], f: 56 }], [-42.3, 3.3, 8.0, -39.0, 8.3, 7.5, { on: ['Pellegrini', .9], f: 54 }]); w.keys[i + 2] = [...w.keys[i + 2].slice(0, 3), -36.4, 5.9, 3.7, { f: 50 }] }
w.doors = []
// the roofs, then low round the dark side of the house instead of out over the forest
for (const s of Object.values(S)) for (const k of s.keys) if (k[6]) delete k[6].k // openings of the lens meant for the day
const t = S.top, roof = from(t, 'roof'); t.keys = t.keys.slice(0, roof + 3).concat([
  [-58, 30, 17, -8, 14.5, -2, { s: .17 }],
  [-67, 26.5, -8, -10, 12, -6, { s: .17, say: ['loggia', -1] }],
  [-68, 22, -34, -10, 10.5, -8, { s: .17, k: 1.5 }],
  [-55, 17.5, -58, -7, 9.4, -9, { s: .17, k: 1.6, f: 50 }],
  [-30, 14.5, -74, -2, 9, -11, { s: .17, k: 1.6 }],
  [-6, 13, -80, 4, 9, -12, { s: .22, k: 1.6, f: 48 }],
  [6, 12.6, -79, 7, 9, -12, { s: .4, k: 1.6, f: 47 }]])
for (const s of Object.values(S)) s.doors = []
// back from the house across the pool, until the fir stands before it
const c = S.close; c.tail = 9; c.name = 'Winter evening'; c.light = undefined; c.hide = []
c.keys = [[0, 3.0, 66, 0, 11.6, 14, { say: ['close', 0] }], [-.4, 2.7, 86, 0, 11.0, 14, { s: .2 }], [-1.6, 2.3, 112, 0, 9.8, 14, { s: .17 }], [-3.6, 1.9, 142, 0, 8.6, 14, { s: .16, f: 43 }], [-5.6, 1.7, 172, .2, 8.2, 14, { s: .15, f: 43, say: ['merry'] }], [-6.6, 1.7, 196, .8, 8.0, 40, { s: .17, f: 45 }], [-6.8, 1.8, 212, 1.2, 7.6, 80, { s: .24, f: 46 }], [-6.8, 1.85, 219, 1.3, 7.4, 90, { s: .5, f: 46 }]]
export const shots = day.map(s => S[s.id])

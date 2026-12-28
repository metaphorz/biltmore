// mats.mjs : the material table for the film camera, four rows of four numbers each, as the viewer packs it, then set right by the photographs: polished floors, dark shining furniture, bright copper, stone without a yellow cast
import fs from 'fs'
import { MATS, lin } from '../../src/kit/mats.js'
import { FILM } from '../../src/kit/filmmats.js'
const PAT = { canopy: [9, 0, 0, 0], asph: [10, 0, 0, 0], gravel: [10, 0, 0, 0], lawn: [11, 0, 0, 0], grass: [11, 0, 0, 0], water: [12, 0, 0, 0], spray: [-2, 0, 0, 0] } // drawn by the film's own shader: tree tops, fine stones without a repeat, grass in soft patches, moving water, the drops of a jet
const layers = JSON.parse(fs.readFileSync('out/tex/layers.json')), a = new Float32Array(MATS.length * 16)
MATS.forEach((m, i) => { const F = FILM[m.name] || (/^(walnut|oakDk|oak)(Egg|Acan|Bead|Guil|Carv|Strap|Trac)$/.test(m.name) ? [0, .3, 1] : [0, m.rough, 1]), l = layers.indexOf(m.layer); m = { ...m, col: F[0] || m.col, rough: F[1], nrm: m.nrm * F[2], spec: F[3] ?? m.spec, sheen: F[4] ?? m.sheen, metal: F[5] ?? m.metal }; if (l < 0) throw new Error('no layer ' + m.layer); a.set([...lin(m.col), l, m.m, m.rough, m.metal, m.nrm, ...(PAT[m.name] || m.pat), m.pv, m.spec, m.sheen, m.emis ? -m.emis : m.trans || 0], i * 16) })
fs.mkdirSync('out/film', { recursive: true }); fs.writeFileSync('out/film/mats.raw', Buffer.from(a.buffer)); console.log(MATS.length, 'materials')

// build.mjs : plan + finishes + furniture -> out/scene. usage: node build.mjs [room,room,...|all] [--fast]
import fs from 'fs'
import { House } from './src/kit/world.js'
import { MATS, M, lin } from './src/kit/mats.js'
import { V, M4, Geo } from './src/kit/geo.js'
import * as FN from './src/kit/finish.js'
import { pic } from './src/kit/decor.js'
import * as FI from './src/kit/fire.js'
import { write } from './src/kit/out.js'
import { S, guess } from './src/rooms/styles.js'
import { auto } from './src/kit/auto.js'
import { attics, headClip } from './src/kit/attic.js'
import { carve, hidden } from './src/kit/carve.js'
import { ATTIC, KEEP } from './src/plan/attic.js'
const t0 = Date.now(), arg = process.argv[2] || 'all', only = arg === 'all' ? null : new Set(arg.split(',')), log = (...a) => console.log(((Date.now() - t0) / 1000).toFixed(1) + 's', ...a)
const H = new House(); H.FN = FN; H.S = S
const files = fs.readdirSync('src/rooms').filter(f => /^r\d?_.*\.js$/.test(f)).sort(), mods = []; for (const f of files) { const m = await import('./src/rooms/' + f); mods.push([f, m]); for (const [id, l] of Object.entries(m.fires || {})) H.fires[id] = (H.fires[id] || []).concat(l) }
H.art = fs.existsSync('src/art/index.json') ? JSON.parse(fs.readFileSync('src/art/index.json')) : {}; H.caneMat = () => pic(H, 'canework', 'cane', { cut: 1, rep: 1 })?.mat
for (const l of ['L1', 'L2', 'L3', 'L4', 'B1', 'shell']) (await import('./src/plan/' + l + '.js')).default(H)
for (const [k, o] of H.ops) if (o.skip) H.ops.delete(k)
// room files: each exports default (H, R) where R(id, {style overrides, more}) registers a finish; and optional features(H)
const R = new Map(), feats = [], cuts = [], reg = (id, s) => { for (const i of [].concat(id)) { if (!H.rooms.has(i)) throw new Error('no room ' + i); R.set(i, { ...(R.get(i) || {}), ...s }) } }
for (const [f, m] of mods) { m.default && m.default(H, reg); m.features && feats.push([f, m.features]); m.cuts && cuts.push(m.cuts) }
H.atticRep = attics(H, ATTIC, log); H.resolve(); log(H.rooms.size, 'rooms', H.ops.size, 'openings', H.warnings.length, 'unmatched')
const cache = new Map(), styleOf = r => { let s = cache.get(r.id); if (!s) { const o = R.get(r.id) || {}; s = { ...(o.like ? S[o.like] : guess(r)), ...o }; cache.set(r.id, s) } return s }; H.styleOf = styleOf
const want = r => !only || only.has(r.id) || only.has(r.z.id) || (r.shell && only.has('ext'))
if (only) for (const [k, o] of H.ops) { const [a, b] = o.side; if (!((a && want(a.f.owner)) || (b && want(b.f.owner)))) H.ops.delete(k) }
H.want = id => !only || only.has(id) || only.has((H.rooms.get(id) || {}).z?.id); for (const f of cuts) f(H); for (const [id, l] of Object.entries(H.fires)) if (H.want(id)) for (const q of l) if (q.w !== 0) FI.fireCut(H, H.rooms.get(id), q) // openings joined before the walls are built
for (const r of H.rooms.values()) { if (r.shell || !want(r)) continue; const s = styleOf(r); if (s.custom) s.custom(H, r, s); else FN.finishRoom(H, r, s); if (!s.custom && !s.more && s.auto !== false) auto(H, r) }
for (const [id, l] of Object.entries(H.fires)) if (H.want(id)) { const r = H.rooms.get(id); r.fires = l.map(q => { if (q.w === 0) return q; const f = FI.fireplace(H, r, q.mid[0], q.mid[1], q); q.over && q.over(H, r, f, styleOf(r)); return f }); styleOf(r).hearth && styleOf(r).hearth(H, r, r.fires) }
log('rooms finished'); FN.finishOpenings(H, styleOf); log('openings finished')
for (const [f, fn] of feats) { try { fn(H) } catch (e) { e.message = f + ': ' + e.message; throw e } } log('features')
headClip(H, log); if (!only || only.has('ext')) carve(H, KEEP, log)
hidden(H, log)
write(H, styleOf, process.env.OUT || 'out', log)
if (H.dormLog) fs.writeFileSync((process.env.OUT || 'out') + '/scene/dorm.json', JSON.stringify(H.dormLog))
if (H.noArt) console.log('no picture yet:', [...H.noArt].join(' '))
if (process.argv.includes('--warn')) console.log(H.warnings.join('\n')); if (process.argv.includes('--attic')) console.log(H.atticRep.join('\n'))

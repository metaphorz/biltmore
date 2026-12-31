// film.js : the page that films: draws the frames of a camera walk one by one, each finished (all rooms, pictures and reflections there) before it is taken. Driven by shoot.mjs
import { Engine } from '../src/view/engine.js'
import { light as hour } from '../src/view/sun.js'
import { Walk } from '../src/view/walk.js'
import { Doors } from '../src/view/player.js'
import { Fires } from './fire.js'
const cv = document.getElementById('c'), E = new Engine(cv, { preserve: true, samples: 4, workers: 6, budget: 1e12, pics: 1e12 }), sleep = ms => new Promise(r => setTimeout(r, ms)); window.E = E
let FI, D, R, J, sched = [], INST, last = -9, sent = 0
window.boot = (async () => { const M = await E.load('data/'); await E.texReady; await E.winReady; D = new Doors(E, new Walk(M.zones, M.walls)); FI = new Fires(E); FI.glow = .9; for (const L of E.libs) if (L && L.lod) L.lod[1] = 1e9 /* always the full plants, never the simpler ones: changing between them shows as a pop */; INST = E.zones.map(z => z.inst.filter(i => !E.libs[i.h].key.startsWith('xflame'))); return true })()
const cam = i => { const o = i * 20; E.eye = [R[o], R[o + 1], R[o + 2]]; const d = [R[o + 3], R[o + 4], R[o + 5]]; E.yaw = Math.atan2(d[0], -d[2]); E.pitch = Math.asin(d[1]); E.fov = R[o + 6]; gain = R[o + 7] || 1; E.cur = E.find(E.eye) }
E.fovY = function () { return this.fov * Math.PI / 180 } // as in the walks: the height of the picture
const WIDE = { h2_B: 2.95 } // this door would stand across the narrow corridor: pushed right back to the wall
const mix = document.createElement('canvas'); let gain = 1; { const f = E.frameU, c = E.capture; E.frameU = function (...a) { const e = this.exp; this.exp = e * gain; f.apply(this, a); this.exp = e }; E.capture = function (z) { const q = gain; gain = 1; c.call(this, z); gain = q } } // k of the walks: the lens opened further
const busy = () => (E.set || []).some(z => z.state < 2 && !E.set.far.has(z)) || E.pics.some(q => q && q.busy)
const settle = async (n = 1) => { for (let k = 0, t = Date.now(); k < n && Date.now() - t < 60000;) { E.render(0); if (busy()) { await sleep(4); k = 0 } else k++ } }
// one take: hour of the day, cameras, things out of the way; every room on the way is fetched and gets its reflections first
window.take = async (job, bin) => { await window.boot; J = job; R = new Float32Array(Uint8Array.from(atob(bin), c => c.charCodeAt(0)).buffer); const n = R.length / 20, L = hour(job.min ?? 1290); E.resize(job.w, job.h)
  E.zones.forEach((z, k) => { z.inst = INST[k].filter(i => !(job.hide || []).some(([x, w, y, r]) => Math.hypot(i.m[9] - x, i.m[11] - w) < (r || .6) && (y === undefined || Math.abs(i.m[10] - y) < 1.2))) }); E.setSun(L.sun, L.st); E.setEve(L.eve); E.setLight(L.kd, L.kl, L.night)
  // doors on the way open before the camera
  sched = []; for (const g of D.all) { g.t = g.to = g.l[0].jib || !g.l[0].open ? 0 : 1; if (g.t) continue; for (let i = 0; i < n; i++) { const x = R[i * 20], y = R[i * 20 + 1], z = R[i * 20 + 2]; if (g.seg.some(([a, b, c, d, y0, y1]) => { if (y < y0 || y > y1 + .4) return false; const u = c - a, v = d - b, t = Math.max(0, Math.min(1, ((x - a) * u + (z - b) * v) / (u * u + v * v || 1))); return Math.hypot(x - a - u * t, z - b - v * t) < .6 })) { sched.push({ g, a: i - 75, b: i - 18 }); break } } }
  doors(0); const seen = new Set(); for (let i = 0; i < n; i += 9) { cam(i); E.render(0); if (busy()) await settle(); if (E.cur && !seen.has(E.cur)) { seen.add(E.cur); await settle(8) } } last = -9; return { n, doors: sched.map(s => [s.g.op, s.a, s.g.seg.map(q => q.map(v => +v.toFixed(2))), s.g.l.map(d => +d.full.toFixed(2))]), rooms: [...seen].map(z => z.id) } }
const doors = i => { for (const s of sched) { const t = Math.max(0, Math.min(1, (i - s.a) / (s.b - s.a))), e = t * t * (3 - 2 * t); if (s.e === e && i !== last + 1 + 1e9 && s.i === E.frame) continue; s.e = e; for (const d of s.g.l) E.setDoor(E.M.doors.indexOf(d), (WIDE[s.g.op] || d.full) * e) } }
// the fires: see fire.js. Their light on the room goes into the page's own shader
const flames = t => { FI.t = t; const g = E.g, [a, b] = FI.lights(E.eye); for (const p of [E.pS, E.pI]) { g.useProgram(p.p); g.uniform4fv(g.getUniformLocation(p.p, 'uFire'), a); g.uniform4fv(g.getUniformLocation(p.p, 'uFireS'), b) } }
{ const f = E.scene; E.scene = function (VP, eye, set, W, H, cap) { f.call(this, VP, eye, set, W, H, cap); if (FI) FI.draw(VP, eye, set, this.exp, cap) } }
// frame i; the eye gets used to the light as it does for a visitor. first: a cut, so it is used to it at once
window.frame = async (i, q = .96) => { cam(i); doors(i); E.time = i / 30; if (i !== last + 1) { E.shadowNow = E.shadowNow2 = true; await settle(10); E.snap = true; E.render(0) } E.exp0 = 0; E.render(0); if (busy()) await settle(4); flames(i / 30); E.render(i === last + 1 ? 1 / 30 : 0); last = i; let out = cv
  // a door that begins to open changes from the light of this room to its own: ten frames of dissolve instead of a jump
  const w = sched.filter(s => s.e > 0 && i - s.a < 13); if (w.length) { const k = Math.min(...w.map(s => (i - s.a - 2) / 11)); mix.width = cv.width; mix.height = cv.height; const x = mix.getContext('2d'); x.drawImage(cv, 0, 0); const A = w.flatMap(s => s.g.l).map(d => [d, d.a]); for (const [d] of A) d.a = 0; E.render(0); x.globalAlpha = Math.max(0, Math.min(1, 1 - k)); x.drawImage(cv, 0, 0); for (const [d, a] of A) d.a = a; out = mix }
  const b = await new Promise(r => out.toBlob(r, 'image/jpeg', q)); const id = String(++sent); for (let k = 0; ; k++) try { await fetch('/frame', { method: 'POST', headers: { 'x-shot': id }, body: b }); break } catch (e) { if (k > 4) throw e; await sleep(100) } return [E.cur ? E.cur.id : 'open', +E.exp.toFixed(3)] }

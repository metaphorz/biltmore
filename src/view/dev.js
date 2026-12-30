// dev.js : bare page for test pictures. window.shot(cam) draws one finished picture
import { Engine } from './engine.js'
import { light as hour } from './sun.js'
let clock = 543
const cv = document.getElementById('c'), E = new Engine(cv, { preserve: true, workers: 4 }); window.E = E
window.boot = E.load('data/').then(() => E.texReady).then(() => true)
window.shot = async c => { await window.boot; const m = c.min ?? 543; if (m !== clock) { clock = m; const L = hour(m); E.setSun(L.sun, L.st); E.setEve(L.eve); E.setLight(L.kd, L.kl, L.night) } E.resize(c.w || 1200, c.h || 750); E.eye = c.eye.slice(); if (c.look) { const d = c.look.map((v, i) => v - c.eye[i]), l = Math.hypot(...d); E.yaw = Math.atan2(d[0], -d[2]); E.pitch = Math.asin(d[1] / l) } else { E.yaw = (c.yaw || 0) * Math.PI / 180; E.pitch = (c.pitch || 0) * Math.PI / 180 } E.fov = c.fov || 65; E.debug = c.debug || 0; E.exp0 = c.exp || 0; E.cur = c.ext ? null : E.find(E.eye); const t = Date.now()
  for (let i = 0; i < 4000; i++) { E.snap = true; const s = E.render(.016); const wait = s.filter(z => z.state === 1 || z.state === 0); if (!wait.length) break; await Promise.all(wait.map(z => z.p)) } E.shadowNow = true; E.shadowNow2 = true; for (let i = 0; i < 40; i++) { E.snap = true; E.render(0); await 0 } for (let i = 0; i < (c.wait || 3); i++) { await new Promise(r => setTimeout(r, 60)); E.snap = true; E.render(0) } const g = E.g; g.finish(); return { ms: Date.now() - t, zone: E.cur && E.cur.id, exp: E.exp, ...E.stats, err: g.getError() } }

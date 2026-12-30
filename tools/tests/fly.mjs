// fly.mjs : visitor test: roll a blind up and down by click and key, crouch, fly inside and outside without passing walls, ceilings and roofs, land. DIST=out/all/dist OUT=out/all node tools/play.mjs tools/tests/fly.mjs out/play/fly
export default async ({ ev, shot, log, wait, click, key, down, upk }) => {
  const bad = [], ok = (n, c, x = '') => { log(c ? 'ok ' : 'BAD', n, x); if (!c) bad.push(n) }, until = async (x, ms = 60000) => { const t = Date.now(); while (Date.now() - t < ms) { if (await ev(x)) return true; await wait(150) } return false }
  const J = async x => JSON.parse(await ev(`JSON.stringify(${x})`)), pos = () => J(`[House.player.p.x,House.player.eyeY,House.player.p.z,House.player.air,House.player.p.f.z]`), hold = async (c, ms) => { await down(c); await wait(ms); await upk(c); await wait(500) }
  const jump = async id => { await ev(`House.jump('${id}')`); await until(`House.room&&House.room.id==='${id}'&&!document.getElementById('veil').className`, 25000); await wait(700) }
  ok('the page is ready', await until(`document.getElementById('enter')&&!document.getElementById('enter').hidden`)); await click('#enter'); await wait(800)
  // blinds: stand 1.6 m before one and look at it
  const face = i => ev(`(()=>{const s=House.engine.shades[${i}],m=s.m,x=m[9]+m[6]*1.7,z=m[11]+m[8]*1.7,P=House.player;P.place(x,s.z.room.y,z,0,0);const dx=m[9]-P.p.x,dz=m[11]-P.p.z;P.yaw=Math.atan2(dx,-dz);P.pitch=Math.atan2(m[10]-s.len*.5-P.eyeY,Math.hypot(dx,dz));House.engine.dirty=true;return s.z.id})()`)
  const ids = await J(`(()=>{const seen=new Set();return House.engine.shades.filter(s=>!seen.has(s.z.id)&&seen.add(s.z.id)).map(s=>s.i)})()`); log(await ev(`House.engine.shades.length`), 'blinds in', ids.length, 'rooms'); await jump('m_serv2')
  const mine = await ev(`House.engine.shades.findIndex(s=>s.z.id==='m_serv2')`); await face(mine); await wait(900); await shot('1_blind'); const f = () => ev(`House.engine.shades[${mine}].f`), t = () => ev(`document.getElementById('act').hidden?'':document.getElementById('act').innerText`)
  ok('the prompt offers the blind', /blind/.test(await t()), await t()); await key('KeyF'); await wait(1300); ok('F rolls it up', await f() < .5, await f()); await shot('2_up'); await key('KeyF'); await wait(1300); ok('F lowers it to where it was', await f() === 1); await click(720, 450); await wait(1300); ok('a click rolls it up', await f() < .5, await f()); await click(720, 450); await wait(1300); ok('a second click lowers it', await f() === 1)
  // crouch
  await jump('hall'); const h0 = (await pos())[1]; await key('KeyC'); await wait(900); const h1 = (await pos())[1]; ok('C crouches', h0 - h1 > .6, (h0 - h1).toFixed(2)); await key('KeyC'); await wait(900); ok('C stands up again', Math.abs((await pos())[1] - h0) < .02)
  // the door key and the turn
  const y0 = await ev(`House.player.yaw`); await key('KeyR'); await wait(1000); ok('R turns round', Math.abs(Math.abs(await ev(`House.player.yaw`) - y0) - Math.PI) < .02)
  // inside: up to the ceiling and no farther, along the walls, and down again
  for (const id of ['banquet', 'library', 'm_serv1', 'observ', 'stair']) { await jump(id); const a = await pos(); await hold('KeyE', 9000); const b = await pos(), z = await J(`(()=>{const z=House.room;return [z.id,z.room&&z.room.y,z.room&&z.room.h]})()`); await shot('3_' + id); ok(id + ': rises and stays inside', b[3] && b[1] > a[1] + .3 && z[1] !== null && b[1] < z[1] + z[2] + 4, `${a[1].toFixed(1)} to ${b[1].toFixed(1)} m in ${z}`); await hold('KeyQ', 12000); const c = await pos(); ok(id + ': lands', !c[3], c.slice(1, 5).join(' ')) }
  // outside: over the roof; down on it from above must not lead into the house
  await ev(`House.jump(House.spots.places[0].id)`); await wait(4000); log(...await pos()); await hold('KeyE', 9000); let p = await pos(); ok('outside: rises', p[3] && p[1] > 25, p[1].toFixed(1)); await wait(1500); await shot('4_above')
  const to = async (x, z, ms = 25000) => { const t = Date.now(); await down('KeyW'); while (Date.now() - t < ms) { const d = await ev(`(()=>{const P=House.player;P.yaw=Math.atan2(${x}-P.p.x,-(${z}-P.p.z));return Math.hypot(${x}-P.p.x,${z}-P.p.z)})()`); if (d < .6) break; await wait(30) } await upk('KeyW'); await wait(700) }
  await hold('KeyE', 5000)
  for (const [x, z, n] of [[-30, 5, 'south'], [35, -5, 'north'], [90, 25, 'stables'], [-4, 12, 'tower']]) { await to(x, z); await ev(`House.player.pitch=-.5;1`); await shot('5_' + n); await hold('KeyQ', 14000); p = await pos(); const inn = await ev(`!!House.room`); ok('coming down over the ' + n + ' the roof holds', !inn, p.join(' ')); await shot('6_' + n); await hold('KeyE', 14000) }
  log(bad.length ? 'NOT GOOD: ' + bad.join(', ') : 'all good')
}

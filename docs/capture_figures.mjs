// capture_figures.mjs : retakes the screenshots of docs/biltmore.tex from the locally built house, in a private headless Chrome.
//   DIST=out/all/dist node tools/play.mjs docs/capture_figures.mjs docs/figures
// engine.debug is the viewer's own switch (src/view/shaders.js): 0 finished, 2 baked light only, 3 surface colour only, 5 how the light is stored
export default async ({ ev, send, shot, click, wait, log, V }) => {
  await send('Emulation.setDeviceMetricsOverride', { ...V, width: 1440, height: 810, deviceScaleFactor: 1.5 })
  const until = async (x, ms = 90000) => { const t = Date.now(); while (Date.now() - t < ms) { if (await ev(x)) return true; await wait(200) } log('TIMED OUT', x); return false }
  await until(`!document.getElementById('enter').hidden`); await click('#enter'); await wait(2500)
  await ev(`(()=>{const s=document.createElement('style');s.textContent='body>*:not(canvas):not(#veil){visibility:hidden!important}';document.head.append(s)})()`)
  const settled = async () => { await wait(500); await until(`!document.getElementById('veil').classList.contains('on')`); await wait(4500) }
  const go = async id => { await ev(`House.jump(${JSON.stringify(id)});1`); await settled(); log(id, await ev(`House.room&&House.room.id`)) }
  const mode = async m => { await ev(`House.engine.debug=${m};House.engine.dirty=true;1`); await wait(900) }
  for (const id of ['front', 'southt', 'garden', 'hall', 'banquet', 'library', 'gallery', 'mainkit', 'pool', 'louis15']) { await go(id); await shot(id + '_day') }
  for (const id of ['library', 'banquet']) { await go(id); for (const [m, n] of [[2, 'light'], [3, 'colour'], [5, 'storage']]) { await mode(m); await shot(`${id}_${n}`) } await mode(0) }
  await ev(`House.night(true);1`); await settled()
  for (const id of ['front', 'library', 'banquet', 'garden']) { await go(id); await shot(id + '_night') }
}

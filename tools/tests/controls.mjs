// controls.mjs : visitor test: time slider, hide, photo, film. DIST=out/all/dist OUT=out/all node tools/play.mjs tools/tests/controls.mjs out/play/controls [phone|tablet]
export default async ({ ev, shot, log, wait, click, key, down, upk, send, V }) => {
  const bad = [], ok = (n, c, x = '') => { log(c ? 'ok ' : 'BAD', n, x); if (!c) bad.push(n) }, until = async (x, ms = 60000) => { const t = Date.now(); while (Date.now() - t < ms) { if (await ev(x)) return true; await wait(150) } return false }, free = () => until(`!document.getElementById('veil').className`, 30000)
  await send('Browser.setDownloadBehavior', { behavior: 'deny' })
  ok('the page is ready', await until(`document.getElementById('enter')&&!document.getElementById('enter').hidden`)); await click('#enter'); await wait(1200); await shot('0_start')
  const set = async m => { await ev(`(()=>{const t=document.getElementById('time');t.value=${m};t.dispatchEvent(new Event('input'));t.dispatchEvent(new Event('change'))})()`); await wait(900); await free(); await wait(900) }
  for (const [m, n] of [[365, 'dawn'], [720, 'noon'], [1020, 'late'], [1078, 'sunset'], [1100, 'dusk'], [1320, 'night'], [543, 'nine']]) { await set(m); ok(n, await ev(`document.getElementById('now').textContent`) === String(m / 60 | 0).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0')); await shot('1_' + n) }
  await ev(`House.jump('gallery')`); await wait(1500); await free(); for (const m of [543, 720, 990, 1320]) { await set(m); await shot('2_gallery_' + m) } await set(543)
  // hide
  const vis = () => ev(`getComputedStyle(document.getElementById('bar')).visibility==='visible'`); await click('#bHide'); await wait(300); ok('Hide takes the controls away', !await vis()); await shot('3_hidden'); await click('#bShow'); await wait(300); ok('Show brings them back', await vis())
  // photo: read the file back
  await ev(`window.__b=[];{const o=URL.createObjectURL;URL.createObjectURL=b=>{window.__b.push(b);return o.call(URL,b)}}`)
  await click('#bPhoto'); ok('a photo is saved', await until(`House.last&&/png/.test(House.last.type)`, 8000), JSON.stringify(await ev(`House.last`))); const lum = await ev(`(async()=>{const i=await createImageBitmap(window.__b.at(-1)),c=new OffscreenCanvas(64,36),g=c.getContext('2d');g.drawImage(i,0,0,64,36);const d=g.getImageData(0,0,64,36).data;let s=0;for(let k=0;k<d.length;k+=4)s+=d[k+1];return [i.width,i.height,s/(64*36)]})()`); ok('the photo is not black', lum[2] > 15, lum.join(' ')); ok('controls are back after it', await vis())
  // film
  await click('#bRec'); await wait(400); ok('controls are away while filming', !await vis()); if (!V.mobile) await down('KeyW'); await wait(4000); if (!V.mobile) await upk('KeyW'); await shot('4_filming'); await click('#bShow'); ok('a film is saved', await until(`House.last&&/video/.test(House.last.type)`, 8000), JSON.stringify(await ev(`House.last`)))
  const film = await ev(`(async()=>{const v=document.createElement('video');v.muted=true;v.src=URL.createObjectURL(window.__b.at(-1));await new Promise((r,n)=>{v.onloadeddata=r;v.onerror=()=>n(new Error('film cannot be played'));setTimeout(()=>n(new Error('film does not load')),8000)});await v.play();await new Promise(r=>setTimeout(r,1500));const c=new OffscreenCanvas(64,36),g=c.getContext('2d');g.drawImage(v,0,0,64,36);const d=g.getImageData(0,0,64,36).data;let s=0;for(let k=0;k<d.length;k+=4)s+=d[k+1];return [v.videoWidth,v.videoHeight,v.currentTime,s/(64*36)]})()`); ok('the film plays and is not black', film[2] > .5 && film[3] > 15, film.join(' ')); ok('controls are back', await vis())
  await key('KeyU'); await wait(200); ok('U hides', !await vis()); await key('KeyU'); await wait(200); ok('U shows', await vis())
  log(bad.length ? 'NOT GOOD: ' + bad.join(', ') : 'all good')
}

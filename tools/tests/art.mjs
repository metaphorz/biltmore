// art.mjs : visitor test: a picture says what it is, a click opens the page about it. DIST=out/all/dist OUT=out/all node tools/play.mjs tools/tests/art.mjs out/play/art [phone|tablet]
export default async ({ ev, shot, log, wait, click, send }) => {
  const bad = [], ok = (n, c, x = '') => { log(c ? 'ok ' : 'BAD', n, x); if (!c) bad.push(n) }, until = async (x, ms = 60000) => { const t = Date.now(); while (Date.now() - t < ms) { if (await ev(x)) return true; await wait(150) } return false }
  ok('the page is ready', await until(`document.getElementById('enter')&&!document.getElementById('enter').hidden`)); await click('#enter'); await wait(800)
  const coarse = await ev(`document.documentElement.classList.contains('coarse')||document.body.classList.contains('coarse')`), press = async (x, y) => { if (coarse) { await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] }); await wait(60); await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }) } else for (const type of ['mousePressed', 'mouseReleased']) { await send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1 }); await wait(60) } await wait(500) }
  await ev(`window.opened=[];window.block=false;window.open=(u,n,f)=>{if(!navigator.userActivation.isActive)opened.push('NO GESTURE');opened.push(u);return block?null:{focus(){},opener:1}};1`)
  const seen = () => ev(`document.getElementById('art').hidden?'':document.getElementById('art').innerText`), n = () => ev(`opened.length`), mid = await ev(`[innerWidth/2,innerHeight/2]`)
  await ev(`House.jump('gallery');1`); ok('in the Gallery', await until(`House.room&&House.room.id==='gallery'&&!document.getElementById('veil').className`)); await wait(2500)
  // stand before a picture that has a page
  const aim = async i => ev(`(()=>{const z=House.room,A=z.art.filter(a=>House.engine.M.titles[a[0]]&&House.engine.M.titles[a[0]][2]),a=A[${i}%A.length],p=House.player,e=House.engine.eye;p.yaw=Math.atan2(a[1]-e[0],-(a[3]-e[2]));p.pitch=Math.atan2(a[2]-e[1],Math.hypot(a[1]-e[0],a[3]-e[2]));House.engine.dirty=true;return a[0]})()`)
  const near = await ev(`(()=>{const e=House.engine.eye,A=House.room.art.filter(a=>House.engine.M.titles[a[0]]&&House.engine.M.titles[a[0]][2]);return A.map((a,i)=>[Math.hypot(a[1]-e[0],a[2]-e[1],a[3]-e[2]),i]).sort((a,b)=>a[0]-b[0])[0][1]})()`), name = await aim(near), want = await ev(`House.engine.M.titles['${name}'][2]`); await wait(1200); await shot('1_label'); log(name, want)
  ok('looking at it is enough for the label', !!await seen(), (await seen()).replace(/\n/g, ' / ')); await press(...mid)
  ok('one click opens its page', await n() === 1 && await ev(`opened[0]`) === want, JSON.stringify(await ev(`opened`))); ok('the mouse is free again', await ev(`!document.pointerLockElement`))
  if (!coarse) { await press(...mid); ok('back from the page, a click takes the view again', await n() === 1); await press(...mid); ok('and the next one opens the page', await n() === 2); await ev(`opened.pop();1`) }
  await wait(1200); await aim(near); await wait(1200); ok('the button on the label does the same', await ev(`!document.getElementById('more').hidden`)); await click('#more'); await wait(400); ok('it opened', await n() === 2 && await ev(`opened[1]`) === want)
  await ev(`block=true;1`); await wait(300); await aim(near); await wait(800); await click('#more'); await wait(300); ok('a blocked window is reported', await ev(`!document.getElementById('toast').hidden&&/blocked/.test(document.getElementById('toast').textContent)`)); await shot('3_blocked'); await ev(`block=false;1`)
  // plain floor or wall: nothing opens
  const k = await n(); await ev(`House.player.pitch=-1.4;1`); await wait(7000); await press(...mid); await press(...mid); ok('a click on the floor opens nothing', await n() === k)
  ok('every named picture has an address', await ev(`Object.values(House.engine.M.titles).every(t=>/^(https:|art\\/)/.test(t[2]))`), await ev(`Object.keys(House.engine.M.titles).length`))
  // the pages of our own: all there, with their pictures
  ok('our own pages answer', await ev(`(async()=>{const U=Object.values(House.engine.M.titles).map(t=>t[2]).filter(u=>u.startsWith('art/'));let n=0;for(const u of U)for(const v of [u,u.replace('.html','.webp')]){const r=await fetch(House.engine.base+v);if(r.ok)n++}return U.length>50&&n===U.length*2})()`))
  log(bad.length ? 'NOT GOOD: ' + bad.join(', ') : 'all good')
}

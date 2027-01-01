// pops.mjs : nothing may change to its simpler version as the visitor walks (a pop), indoors or out. Compares each view with the change switched on (E.lod) and off, and the time a picture takes. DIST=out/all/dist node tools/play.mjs tools/tests/pops.mjs out/test
export default async ({ ev, shot, log, wait, click }) => {
  for (let i = 0; i < 400 && !await ev(`!!document.getElementById('enter')&&!document.getElementById('enter').hidden`); i++) await wait(250); await click('#enter'); await wait(2500)
  await ev(`(()=>{const E=House.engine,g=E.g,R=E.render.bind(E);E.render=()=>{};E.resize(2400,1500);const px=new Uint8Array(4);window.T={E,R,sync(){g.bindFramebuffer(g.FRAMEBUFFER,null);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px)},grab(){const b=new Uint8Array(E.W*E.H*4);g.bindFramebuffer(g.FRAMEBUFFER,null);g.readPixels(0,0,E.W,E.H,g.RGBA,g.UNSIGNED_BYTE,b);return b}}})()`)
  let worst = 0
  for (const id of ['walk', 'hall', 'garden', 'banquet', 'music', 'salon', 'library', 'stair', 'billiard', 'gallery']) {
    const r = JSON.parse(await ev(`(async()=>{const {E,R,grab,sync}=T,z=E.zones.find(z=>z.id==='${id}'),out=[];const b=z.box,cx=(b[0]+b[3])/2,cz=(b[2]+b[5])/2,lx=b[3]-b[0]>b[5]-b[2],e=.42*(lx?b[3]-b[0]:b[5]-b[2]);
      for(const s of [-1,1]){const v=()=>{E.eye=[cx+(lx?s*e:0),b[1]+1.65,cz+(lx?0:s*e)];E.yaw=lx?(s<0?Math.PI/2:-Math.PI/2):(s<0?Math.PI:0);E.pitch=0;E.fov=66;E.cur=z;E.nearK=1};
        for(let k=0,t=Date.now();k<25&&Date.now()-t<40000;){v();E.snap=true;R(.016);const busy=(E.set||[]).some(z=>z.state<2&&!E.set.far.has(z))||E.zones.some(z=>z.state===1);await new Promise(r=>setTimeout(r,busy?20:2));k=busy?0:k+1}
        const time=on=>{E.lod=on;const q=[];for(let i=0;i<30;i++){v();const t=performance.now();R(0);sync();q.push(performance.now()-t)}return q.sort((a,b)=>a-b)[15]};
        v();E.exp0=E.exp;const f=E.frame,pic=on=>{E.lod=on;E.frame=f;v();R(0);return grab()},A=pic(true),B=pic(false);let n=0;for(let i=0;i<A.length;i+=4)if(Math.abs(A[i]-B[i])+Math.abs(A[i+1]-B[i+1])+Math.abs(A[i+2]-B[i+2])>40)n++;const a=time(true),c=time(false),a2=time(true),c2=time(false);E.exp0=0;out.push([n,Math.min(a,a2),Math.min(c,c2)])}
      return JSON.stringify(out)})()`)); for (const [n, a, c] of r) { worst = Math.max(worst, c); log(id, 'pixels that popped', n, ', one picture: changing', a.toFixed(1), 'ms, always full', c.toFixed(1), 'ms') }; await shot('pops_' + id) }
  for (const [x, z, yaw, y] of [[0, 150, 0], [0, 90, 0], [0, 45, 0], [30, 60, -.3], [-28, 120, .3], [0, 260, 0, 45], [0, 20, Math.PI]]) {
    const [n, a, c] = JSON.parse(await ev(`(async()=>{const {E,R,grab,sync}=T,W=House.walk,f0=W.floor1(${x},${z},60),y=${y ?? 'null'}??(f0?f0.y:0)+1.65,v=()=>{E.eye=[${x},y,${z}];E.yaw=${yaw};E.pitch=${y ? -.1 : .04};E.fov=66;E.cur=null;E.nearK=Math.max(1,House.near.free(E.eye)*.35/.12)};
      for(let k=0,t=Date.now();k<25&&Date.now()-t<40000;){v();E.snap=true;R(.016);const busy=(E.set||[]).some(z=>z.state<2&&!E.set.far.has(z))||E.zones.some(z=>z.state===1);await new Promise(r=>setTimeout(r,busy?20:2));k=busy?0:k+1}
      const time=on=>{E.lod=on;const q=[];for(let i=0;i<30;i++){v();const t=performance.now();R(0);sync();q.push(performance.now()-t)}return q.sort((a,b)=>a-b)[15]};
      v();E.noCube=true;E.exp0=E.exp;const f=E.frame,pic=on=>{E.lod=on;E.frame=f;v();R(0);return grab()},A=pic(true),B=pic(false);let n=0;for(let i=0;i<A.length;i+=4)if(Math.abs(A[i]-B[i])+Math.abs(A[i+1]-B[i+1])+Math.abs(A[i+2]-B[i+2])>40)n++;const a=time(true),c=time(false),a2=time(true),c2=time(false);E.exp0=0;E.noCube=false;return JSON.stringify([n,Math.min(a,a2),Math.min(c,c2)])})()`))
    worst = Math.max(worst, c); log('outdoors', [x, z, y || ''].join(' '), 'pixels that popped', n, ', one picture: changing', a.toFixed(1), 'ms, always full', c.toFixed(1), 'ms'); await shot(`pops_out_${x}_${z}`) }
  log('slowest picture with everything in full', worst.toFixed(1), 'ms')
}

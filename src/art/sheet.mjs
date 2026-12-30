// sheet.mjs : the page of our own about a work in the Art Institute of Chicago. Their site turns some visitors away, their catalogue data is free: src/art/aic.json, fetched by tools/aicdata.mjs
import fs from 'node:fs'
import { AIC } from './pages.mjs'
const e = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])
export function sheets (dir) { const R = JSON.parse(fs.readFileSync('src/art/aic.json', 'utf8')); fs.mkdirSync(dir, { recursive: true }); let k = 0
  for (const n of Object.keys(AIC)) { const d = R[AIC[n]]; if (!d) throw Error('no catalogue data for ' + n + ', run tools/aicdata.mjs'); k++; fs.copyFileSync(`src/art/${n}.webp`, `${dir}/${n}.webp`)
    const row = (a, b) => b ? `<dt>${a}</dt><dd>${e(b).replace(/\n/g, '<br>')}</dd>` : '', q = encodeURIComponent(`${d.t} ${d.a.split('\n')[0]}`)
    fs.writeFileSync(`${dir}/${n}.html`, `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${e(d.t)}</title>
<style>body{margin:0;background:#17120d;color:#efe7d6;font:16px/1.55 system-ui,sans-serif}main{max-width:52rem;margin:0 auto;padding:24px 20px 40px}img{display:block;max-width:100%;max-height:68vh;margin:0 auto 22px}h1{font:600 1.7rem/1.2 Georgia,serif;margin:0 0 14px;text-wrap:balance}dl{display:grid;grid-template-columns:max-content 1fr;gap:6px 18px;margin:0 0 20px}dt{color:#b8ac96}dd{margin:0}a{color:inherit;text-underline-offset:.18em}.s{font-size:.875rem;color:#b8ac96}</style></head>
<body><main><img src="${n}.webp" alt="${e(d.t)}"><h1>${e(d.t)}</h1>
<dl>${row('Artist', d.a)}${row('Date', d.d)}${row('Technique', d.m)}${row('Size', d.s)}${row('Museum', 'Art Institute of Chicago, ' + d.n)}${row('Credit', d.c)}</dl>
${d.x.map(t => `<p>${e(t)}</p>`).join('\n')}
<p><a href="https://www.artic.edu/artworks/${AIC[n]}" rel="noopener noreferrer">This work at the Art Institute of Chicago</a> &middot; <a href="https://en.wikipedia.org/w/index.php?search=${q}" rel="noopener noreferrer">Search Wikipedia</a></p>
<p class="s">Catalogue data from the museum's open collection (CC0)${d.x.length ? '; text by the Art Institute of Chicago, CC BY 4.0' : ''}. The museum's own site may ask you to prove that you are not a robot.</p></main></body></html>
`) } return k }

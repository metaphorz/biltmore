import { House } from '../src/kit/world.js'
const H = new House(); for (const l of ['L1','L2','L3','L4','B1','shell']) (await import('../src/plan/'+l+'.js')).default(H)
for (const [k, o] of H.ops) if (o.skip) H.ops.delete(k); H.resolve()
const L = {}; for (const r of H.rooms.values()) if (!r.shell) (L[r.level] ||= []).push(`${r.id}:${r.name.replace(/[a-z]* room$/i,m=>m)}(${r.y.toFixed(1)}+${r.h},${r.area.toFixed(0)})`)
for (const k of Object.keys(L).sort()) console.log('## '+k+'\n'+L[k].join(' | '))

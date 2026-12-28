// roofgrid.mjs OUT.f32 : height of the model's plain roofs (no dormers, crests, chimneys) on a grid of plan pixels, step .5, px 40..1140, py 40..620; -99 = no roof
import fs from 'fs'
import * as E from '../src/kit/ext.js'
import { X, Z } from '../src/kit/arch.js'
import { FLATS } from '../src/plan/roofs.js'
const inP = (P, x, y) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > y) !== (P[j][1] > y) && x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c }
const W = 2200, D = 1160, F = new Float32Array(W * D); for (let j = 0; j < D; j++) for (let i = 0; i < W; i++) { const px = 40 + (i + .5) / 2, py = 40 + (j + .5) / 2; let y = E.roofAt(X(px), Z(py)); for (const f of FLATS) if (f.p && f.y > y && inP(f.p, px, py)) y = f.y; F[j * W + i] = y < -50 ? -99 : y }
fs.writeFileSync(process.argv[2], Buffer.from(F.buffer)); console.log('ok')

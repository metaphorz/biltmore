// r_zmodel.js : puts the scale model on its base. The name sorts last on purpose: the outside of the house must be finished before it can be copied
import * as K from '../kit/all.js'
import { MODEL } from './r4_main.js'
export function features (H) { const r = H.rooms.get('servhall2'); if (!H.want('servhall2') || !H.zones.get('ext')?.g.ni) return; const { x, z, h, k } = MODEL; K.HM.scaleModel(H, r.z.g, K.M4.t(x, r.y + h + .002, z), k) }

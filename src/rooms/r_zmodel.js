// r_zmodel.js : puts the scale model on its plinth. The name sorts last on purpose: the outside of the house must be finished before it can be copied
import * as K from '../kit/all.js'
import { MODEL } from './r4_main.js'
export function features (H) { const r = H.rooms.get('servhall2'); if (!H.want('servhall2') || !H.zones.get('ext')?.g.ni) return; const { px, py, h, k } = MODEL; K.EX.scaleModel(H, r.z.g, K.M4.t(K.X(px) - 3 * k, r.y + h + .004, K.Z(py) - 3.6 * k), k) }

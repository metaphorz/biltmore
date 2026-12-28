#include <metal_stdlib>
#include <metal_raytracing>
using namespace metal; using namespace raytracing;
struct Mat { packed_float3 c; float rough, metal, emis, trans, flag; };
struct Inst { float4x3 m; uint v0, i0, kind, pad; uint sm[4]; uint st[4]; };   // slot materials and tints
struct Light { packed_float3 p; float r; packed_float3 c; float reach; };
struct Cell { uint o, n; };
struct U { uint n, spp, seed, bounces; uint nl, gx, gy, gz; packed_float3 g0; float gs; packed_float3 sun; float day; packed_float3 sunC; float lamp; uint W, H, mode, first; packed_float3 eye; float fov; packed_float3 fx; float aspect; packed_float3 fy; float focus; packed_float3 fz; float clampv; };
struct Smp { packed_float3 p; packed_float3 n; };
static inline uint pcg (thread uint &s) { s = s * 747796405u + 2891336453u; uint w = ((s >> ((s >> 28u) + 4u)) ^ s) * 277803737u; return (w >> 22u) ^ w; }
static inline float rnd (thread uint &s) { return float (pcg (s) >> 8) * (1.0 / 16777216.0); }
static inline uint hash (uint a) { a = (a ^ 61u) ^ (a >> 16); a *= 9u; a ^= a >> 4; a *= 0x27d4eb2du; a ^= a >> 15; return a; }
static inline void onb (float3 n, thread float3 &t, thread float3 &b) { float s = n.z >= 0 ? 1.0 : -1.0, a = -1.0 / (s + n.z), c = n.x * n.y * a; t = float3 (1 + s * n.x * n.x * a, s * c, -s * n.x); b = float3 (c, s + n.y * n.y * a, -n.y); }
static inline float3 cosDir (float3 n, float u, float v) { float3 t, b; onb (n, t, b); float r = sqrt (u), a = 6.2831853 * v; return normalize (t * (r * cos (a)) + b * (r * sin (a)) + n * sqrt (max (0.0, 1 - u))); }
// same sky as the viewer (without clouds)
static inline float3 sky (float3 d, float3 sun) {
  float h = max (d.y, 0.0), m = max (dot (d, sun), 0.0); float3 z = float3 (.52, .90, 1.56), hz = float3 (1.74, 2.02, 2.28);
  float3 c = mix (hz, z, pow (h, .42)) + float3 (1.0, .82, .58) * (.35 * pow (m, 6.0) + .9 * pow (m, 60.0)) * .6;
  return d.y >= 0 ? c : mix (hz * .75, float3 (.10, .13, .06), smoothstep (0.0, .12, -d.y));
}
struct Hit { bool ok; float t; float3 p, n, g; float3 alb; float rough, metal, emis, trans; bool back; uint flag; uint zone; bool ext; bool lib; };
typedef intersector<triangle_data, instancing> Isec;
struct Port { packed_float3 o; float area; packed_float3 u; float pad; packed_float3 v; float pad2; packed_float3 n; float pad3; };
struct Vpl { packed_float3 p; float a; packed_float3 n; uint zone; packed_float3 e; float lum; };
typedef packed_short2 Nq; // a direction folded onto a square (octahedron), 4 bytes instead of 12
static inline float3 nq (Nq v) { float2 e = max (float2 (short2 (v)) / 32767.0, -1.0); float3 n = float3 (e, 1 - abs (e.x) - abs (e.y)); if (n.z < 0) n.xy = (1 - abs (n.yx)) * select (float2 (-1), float2 (1), n.xy >= 0); return normalize (n); }
struct Ctx { instance_acceleration_structure as; device const Inst *inst; device const packed_float3 *P; device const Nq *N; device const ushort *M; device const uint *C; device const uint *X; device const Mat *mats; device const Port *ports; device const Cell *pcell; device const uint *plist; device const Vpl *vpl; device const Cell *vcell; device const uint *vlist; };
static inline float3 unpackTint (uint c) { float3 s = float3 ((c >> 16) & 255, (c >> 8) & 255, c & 255) / 255.0; return select (pow ((s + .055) / 1.055, 2.4), s / 12.92, s <= .04045); }
static Hit trace (thread const Ctx &c, float3 o, float3 d, float tmax, uint mask) {
  ray r; r.origin = o; r.direction = d; r.min_distance = 0; r.max_distance = tmax; Isec I; I.assume_geometry_type (geometry_type::triangle); I.force_opacity (forced_opacity::opaque);
  auto h = I.intersect (r, c.as, mask); Hit q; q.ok = h.type != intersection_type::none; if (!q.ok) return q;
  device const Inst &in = c.inst[h.instance_id]; uint k = in.i0 + h.primitive_id * 3, a = c.X[k] + in.v0, b = c.X[k + 1] + in.v0, e = c.X[k + 2] + in.v0; float2 w = h.triangle_barycentric_coord; float u0 = 1 - w.x - w.y;
  float3x3 R = float3x3 (in.m[0], in.m[1], in.m[2]); float3 pa = float3 (c.P[a]), pb = float3 (c.P[b]), pe = float3 (c.P[e]), g = cross (R * (pb - pa), R * (pe - pa)); float gl = length (g); g = gl > 0 ? g / gl : -d;
  float3x3 cof = float3x3 (cross (R[1], R[2]), cross (R[2], R[0]), cross (R[0], R[1])); float dt = dot (R[0], cof[0]); float3 n = normalize (cof * (nq (c.N[a]) * u0 + nq (c.N[b]) * w.x + nq (c.N[e]) * w.y)); if (dt < 0) { g = -g; n = -n; }
  uint mi = c.M[a], tc = c.C[a]; if (mi >= 0xff00u) { uint s = min (mi - 0xff00u, 3u); mi = in.sm[s]; float3 t2 = unpackTint (in.st[s]) * unpackTint (tc); q.alb = float3 (c.mats[mi].c) * t2; } else q.alb = float3 (c.mats[mi].c) * unpackTint (tc);
  device const Mat &m = c.mats[mi]; q.rough = m.rough; q.metal = m.metal; q.emis = m.emis; q.trans = m.trans; q.flag = uint (m.flag); q.zone = in.pad; q.ext = (in.kind & 256u) != 0; q.lib = (in.kind & 512u) != 0; q.t = h.distance; q.p = o + d * h.distance; q.back = dot (g, d) > 0; if (q.back) g = -g; if (dot (n, g) < 0) n = q.back ? -n : g; q.n = n; q.g = g; q.alb = min (q.alb, .92); return q;
}
// how much light passes from o along d up to tmax (leaves and thin cloth let some through)
static float vis (thread const Ctx &c, float3 o, float3 d, float tmax, uint mk = 25) {
  ray r; r.origin = o; r.direction = d; r.min_distance = 0; r.max_distance = tmax; Isec I; I.assume_geometry_type (geometry_type::triangle); I.force_opacity (forced_opacity::opaque); I.accept_any_intersection (true);
  if (I.intersect (r, c.as, mk).type != intersection_type::none) return 0; float T = 1, t0 = 0; Isec J; J.assume_geometry_type (geometry_type::triangle); J.force_opacity (forced_opacity::opaque);
  for (int k = 0; k < 6; k++) { r.min_distance = t0; auto h = J.intersect (r, c.as, 4); if (h.type == intersection_type::none) return T; T *= .38; if (T < .02) return 0; t0 = h.distance + .002; } return 0;
}
struct Lamps { device const Light *L; device const Cell *cells; device const uint *list; };
static float3 lampNEE (thread const Ctx &c, thread const Lamps &l, constant U &u, float3 p, float3 n, thread uint &s, float md = .12) { // md: nearest distance counted; bounced light uses .5 m, or rays that land beside a bulb leave bright dots
  int3 q = int3 (floor ((p - float3 (u.g0)) / u.gs)); if (any (q < 0) || q.x >= int (u.gx) || q.y >= int (u.gy) || q.z >= int (u.gz)) return 0; Cell ce = l.cells[(q.y * u.gz + q.z) * u.gx + q.x]; if (!ce.n) return 0;
  uint K = min (ce.n, 12u); float ws = 0, pw = 0; uint pick = 0; bool all = ce.n <= 12;
  for (uint i = 0; i < K; i++) { uint j = l.list[ce.o + (all ? i : min (uint (rnd (s) * ce.n), ce.n - 1))]; float3 v = float3 (l.L[j].p) - p; float d2 = max (dot (v, v), .01); float w = max (dot (v, n) / sqrt (d2) + .02, 0.0) / d2 * dot (float3 (l.L[j].c), float3 (.3, .6, .1)); ws += w; if (w > 0 && rnd (s) * ws < w) { pick = j; pw = w; } }
  if (ws <= 0) return 0; float W = ws / (all ? 1.0 : float (K) / float (ce.n)) / pw; Light L = l.L[pick]; float3 rd = normalize (float3 (rnd (s), rnd (s), rnd (s)) * 2 - 1 + 1e-4); float3 v = float3 (L.p) + rd * L.r - p; float d = length (v); v /= d; float co = dot (v, n); if (co <= 0) return 0; float far = d - L.r * 2.2 - .02; float V = far > .02 ? vis (c, p, v, far, 17) : 1.0; float dd = max (d, md); return float3 (L.c) * (co / (dd * dd) * W * V * .31830989);
}
static float3 sunNEE (thread const Ctx &c, constant U &u, float3 p, float3 n, thread uint &s, uint mk = 25) { float3 t, b, S = float3 (u.sun); onb (S, t, b); float a = 6.2831853 * rnd (s), r = .012 * sqrt (rnd (s)); float3 d = normalize (S + t * (r * cos (a)) + b * (r * sin (a))); float co = dot (n, d); if (co <= 0) return 0; return float3 (u.sunC) * (co * vis (c, p, d, 400, mk) * .31830989); }
// daylight through the windows and arches of a room: pick one by its apparent size, look through it
static float3 portNEE (thread const Ctx &c, constant U &u, uint zone, float3 p, float3 n, thread uint &s) {
  if (!zone) return 0; Cell ce = c.pcell[zone - 1]; if (!ce.n) return 0; bool all = ce.n <= 24; uint K = min (ce.n, 24u); float ws = 0, pw = 0; uint pick = 0;
  for (uint i = 0; i < K; i++) { uint j = c.plist[ce.o + (all ? i : min (uint (rnd (s) * ce.n), ce.n - 1))]; device const Port &P = c.ports[j]; float3 v = float3 (P.o) + (float3 (P.u) + float3 (P.v)) * .5 - p; float d2 = dot (v, v), d = sqrt (d2), cp = dot (v, float3 (P.n)) / max (d, 1e-3), cr = dot (v, n) / max (d, 1e-3); float r = length (float3 (P.u) + float3 (P.v)) * .5; if (dot (float3 (P.o) - p, float3 (P.n)) < .001 || dot (v, n) + r < 0) continue; float w = P.area * (max (cp, 0.0) + .02) * (max (cr, 0.0) + .06) / (d2 + r * r * .35); ws += w; if (rnd (s) * ws < w) { pick = j; pw = w; } }
  if (ws <= 0) return 0; float W = ws / pw / (all ? 1.0 : float (K) / float (ce.n)); device const Port &P = c.ports[pick]; float3 q = float3 (P.o) + float3 (P.u) * rnd (s) + float3 (P.v) * rnd (s), v = q - p; float d2 = max (dot (v, v), 1e-4), d = sqrt (d2); v /= d; float cr = dot (v, n), cp = dot (v, float3 (P.n)); if (cr <= 0 || cp <= 0) return 0;
  Hit h = trace (c, p, v, 600, 17); float3 L; if (!h.ok) L = sky (v, float3 (u.sun)); else { if (h.t < d - .03 || !h.ext || h.back) return 0; L = h.alb * (sunNEE (c, u, h.p + h.g * .01, h.n, s, 24) + mix (float3 (.07, .08, .06), float3 (.42, .52, .68), .5 + .5 * h.n.y) * .8); }
  return L * (min (cr * cp * P.area / d2, 12.0) * W * .31830989);
}
// sunlit patches indoors as small lamps
static float3 vplNEE (thread const Ctx &c, uint zone, float3 p, float3 n, thread uint &s) {
  if (!zone) return 0; Cell ce = c.vcell[zone - 1]; if (!ce.n) return 0; bool all = ce.n <= 16; uint K = min (ce.n, 16u); float ws = 0, pw = 0; uint pick = 0;
  for (uint i = 0; i < K; i++) { uint j = c.vlist[ce.o + (all ? i : min (uint (rnd (s) * ce.n), ce.n - 1))]; device const Vpl &V = c.vpl[j]; float3 v = float3 (V.p) - p; float d2 = dot (v, v) + 1e-5, d = sqrt (d2), w = V.lum * max (dot (v, n) / d, 0.0) * max (-dot (v, float3 (V.n)) / d, 0.0) / (d2 + V.a); ws += w; if (w > 0 && rnd (s) * ws < w) { pick = j; pw = w; } }
  if (ws <= 0) return 0; float W = ws / pw / (all ? 1.0 : float (K) / float (ce.n)); device const Vpl &V = c.vpl[pick]; float3 v = float3 (V.p) + float3 (V.n) * .004 - p; float d2 = dot (v, v) + 1e-5, d = sqrt (d2); v /= d; float a = dot (v, n), b = -dot (v, float3 (V.n)); if (a <= 0 || b <= 0) return 0; return float3 (V.e) * (a * b / (d2 + V.a) * W * .10132118 * vis (c, p, v, d - .012, 17));
}
#define ARGS instance_acceleration_structure as [[buffer(0)]], device const Inst *inst [[buffer(1)]], device const packed_float3 *P [[buffer(2)]], device const Nq *N [[buffer(3)]], device const ushort *M [[buffer(4)]], device const uint *C [[buffer(5)]], device const uint *X [[buffer(6)]], device const Mat *mats [[buffer(7)]], device const Light *L [[buffer(8)]], device const Cell *cells [[buffer(9)]], device const uint *llist [[buffer(10)]], constant U &u [[buffer(11)]], device const Port *ports [[buffer(14)]], device const Cell *pcell [[buffer(15)]], device const uint *plist [[buffer(16)]], device const Vpl *vpl [[buffer(17)]], device const Cell *vcell [[buffer(18)]], device const uint *vlist [[buffer(19)]]
// light arriving at sample points. out: 2 float4 per sample (day rgb + back count ; lamps rgb + sample count)
kernel void bake (ARGS, device const Smp *S [[buffer(12)]], device float4 *O [[buffer(13)]], uint id [[thread_position_in_grid]]) {
  Ctx c { as, inst, P, N, M, C, X, mats, ports, pcell, plist, vpl, vcell, vlist }; Lamps l { L, cells, llist }; uint i = id + u.first; float3 p0 = float3 (S[i].p), n0 = float3 (S[i].n); uint s = hash (i * 7919u + u.seed * 104729u + 17u); float3 D = 0, A = 0; float back = 0; uint rot = hash (i); float r1 = float (rot & 0xffff) / 65536.0, r2 = float (rot >> 16) / 65536.0; float3 o0 = p0 + n0 * .006;
  for (uint k = 0; k < u.spp; k++) { uint q = u.seed * u.spp + k; float a = fract (r1 + float (q) * .7548776662), b = fract (r2 + float (q) * .5698402910); float3 d = cosDir (n0, a, b), o = o0, T = 1, dd = 0, aa = 0, a1 = lampNEE (c, l, u, o0, n0, s); uint mk = u.H == 2 ? 24u : u.H ? 28u : 21u; bool pn = u.mode && pcell[u.mode - 1].n; if (pn) dd += portNEE (c, u, u.mode, o0, n0, s) + vplNEE (c, u.mode, o0, n0, s);
    for (uint z = 0; z < u.bounces; z++) { Hit h = trace (c, o, d, 500, mk); if (!h.ok) { if (!pn) dd += T * sky (d, float3 (u.sun)); break; } if (pn && h.ext) break; if (h.back && h.trans == 0) { if (z == 0) { back += 1; } break; } if (h.ext) mk = 28u;
      if (h.trans > 0 && rnd (s) < h.trans) { o = h.p + d * .003; T *= .85; continue; } T *= h.alb * (1 - h.metal * .25); float3 p = h.p + h.g * .004; if (!pn) dd += T * sunNEE (c, u, p, h.n, s, h.ext ? 24u : 25u); aa += T * lampNEE (c, l, u, p, h.n, s, .5); pn = h.zone && pcell[h.zone - 1].n; if (pn) dd += T * (portNEE (c, u, h.zone, p, h.n, s) + vplNEE (c, h.zone, p, h.n, s)); if (z > 1) { float m = max (T.x, max (T.y, T.z)); if (rnd (s) >= m) break; T /= m; } o = p; d = cosDir (h.n, rnd (s), rnd (s)); if (dot (d, h.g) <= 0) break; }
    // light that has bounced is capped: one lucky ray beside a lamp would leave a bright dot
    aa = min (aa, u.clampv); dd = min (dd, u.clampv); float am = max (aa.x, max (aa.y, aa.z)), dm = max (dd.x, max (dd.y, dd.z)), dc = u.H ? 14.0 : 7.0; /* min first: it also drops NaN */ if (am > 1.6) aa *= 1.6 / am; if (dm > dc) dd *= dc / dm; D += dd; A += min (a1, u.clampv) + aa; }
  O[i * 2] += float4 (D, back); O[i * 2 + 1] += float4 (A, float (u.spp));
}
// spherical harmonics (4 terms) of the light at probe points. out: 8 float4 per probe
kernel void probes (ARGS, device const Smp *S [[buffer(12)]], device float4 *O [[buffer(13)]], uint id [[thread_position_in_grid]]) {
  Ctx c { as, inst, P, N, M, C, X, mats, ports, pcell, plist, vpl, vcell, vlist }; Lamps l { L, cells, llist }; uint i = id + u.first; float3 p0 = float3 (S[i].p); uint s = hash (i * 6151u + u.seed * 13007u + 5u); float4 Dr = 0, Dg = 0, Db = 0, Ar = 0, Ag = 0, Ab = 0; float back = 0;
  for (uint k = 0; k < u.spp; k++) { float z = 1 - 2 * rnd (s), a = 6.2831853 * rnd (s), r = sqrt (max (0.0, 1 - z * z)); float3 d = float3 (r * cos (a), z, r * sin (a)), d0 = d, o = p0, T = 1, dd = 0, aa = 0; bool pn = false; uint mk = u.H == 2 ? 24u : u.H ? 28u : 21u;
    for (uint b = 0; b < u.bounces; b++) { Hit h = trace (c, o, d, 500, mk); if (!h.ok) { if (!pn) dd += T * sky (d, float3 (u.sun)); break; } if (pn && h.ext) break; if (h.back && h.trans == 0) { if (b == 0) back += 1; break; } if (h.ext) mk = 28u; if (h.trans > 0 && rnd (s) < h.trans) { o = h.p + d * .003; T *= .85; continue; } T *= h.alb * (1 - h.metal * .25); float3 p = h.p + h.g * .004; if (!pn) dd += T * sunNEE (c, u, p, h.n, s); aa += T * lampNEE (c, l, u, p, h.n, s, .5); pn = h.zone && pcell[h.zone - 1].n; if (pn) dd += T * (portNEE (c, u, h.zone, p, h.n, s) + vplNEE (c, h.zone, p, h.n, s)); if (b > 1) { float m = max (T.x, max (T.y, T.z)); if (rnd (s) >= m) break; T /= m; } o = p; d = cosDir (h.n, rnd (s), rnd (s)); if (dot (d, h.g) <= 0) break; }
    aa = min (aa, u.clampv); dd = min (dd, u.clampv); float am = max (aa.x, max (aa.y, aa.z)), dm = max (dd.x, max (dd.y, dd.z)); if (am > 2.5) aa *= 2.5 / am; if (dm > 12) dd *= 12 / dm; float4 Y = float4 (1, d0); Dr += Y * dd.x; Dg += Y * dd.y; Db += Y * dd.z; Ar += Y * aa.x; Ag += Y * aa.y; Ab += Y * aa.z; }
  // direct lamp light, added as light from a direction
  for (uint k = 0; k < u.spp / 4; k++) { for (int ax = 0; ax < 6; ax++) { float3 n = 0; n[ax / 2] = ax & 1 ? -1.0 : 1.0; float3 e = lampNEE (c, l, u, p0, n, s) * 4.0; Ar += float4 (e.x / 6 * 2, n * e.x * .5); Ag += float4 (e.y / 6 * 2, n * e.y * .5); Ab += float4 (e.z / 6 * 2, n * e.z * .5); } }
  device float4 *o = O + i * 8; o[0] += Dr; o[1] += Dg; o[2] += Db; o[3] += Ar; o[4] += Ag; o[5] += Ab; o[6] += float4 (back, float (u.spp), 0, 0);
}
// openness of library mesh vertices (rays up to 0.7 m, only their own mesh, plus the floor below)
kernel void ao (ARGS, device const Smp *S [[buffer(12)]], device float4 *O [[buffer(13)]], uint id [[thread_position_in_grid]]) {
  Ctx c { as, inst, P, N, M, C, X, mats, ports, pcell, plist, vpl, vcell, vlist }; uint i = id + u.first; float3 p0 = float3 (S[i].p), n0 = float3 (S[i].n); uint s = hash (i * 7919u + 31u); float a = 0; for (uint k = 0; k < u.spp; k++) { float3 d = cosDir (n0, (float (k) + rnd (s)) / float (u.spp), rnd (s)); ray r; r.origin = p0 + n0 * .004; r.direction = d; r.min_distance = 0; r.max_distance = u.focus; Isec I; I.assume_geometry_type (geometry_type::triangle); I.force_opacity (forced_opacity::opaque); auto h = I.intersect (r, as, 253); float t = h.type == intersection_type::none ? 1.0 : smoothstep (0.0, 1.0, h.distance / u.focus); if (d.y < 0 && u.day > 0) { float f = (p0.y + .004) / -d.y; if (f < u.focus) t = min (t, smoothstep (0.0, 1.0, f / u.focus)); } a += t; } O[i] = float4 (a / float (u.spp));
}
// a photograph
kernel void still (ARGS, device float4 *O [[buffer(13)]], uint2 id [[thread_position_in_grid]]) {
  Ctx c { as, inst, P, N, M, C, X, mats, ports, pcell, plist, vpl, vcell, vlist }; Lamps l { L, cells, llist }; uint px = id.y * u.W + id.x; uint s = hash (px * 7919u + u.seed * 104729u + 3u); float3 acc = 0; float3 first = 0;
  for (uint k = 0; k < u.spp; k++) { float2 q = (float2 (id) + float2 (rnd (s), rnd (s))) / float2 (u.W, u.H) * 2 - 1; float3 d = normalize (float3 (u.fz) + float3 (u.fx) * (q.x * u.fov * u.aspect) - float3 (u.fy) * (q.y * u.fov)), o = float3 (u.eye), T = 1, R = 0; bool pn = false; uint cul = 0;
    for (uint z = 0; z < u.bounces + 2; z++) { Hit h = trace (c, o, d, 2000, 31); if (!h.ok) { if (u.mode == 3) { R = float3 (.35, .75, 1.6); break; } if (!pn) R += T * sky (d, float3 (u.sun)) * u.day; break; } if (pn && h.ext) break; if (u.mode == 3 && h.back && !h.lib && h.flag != 1) { o = h.p + d * .001; z -= (z > 0 ? 1 : 0); if (++cul > 60) break; continue; }
      if (h.flag == 1) { float co = abs (dot (d, h.n)), F = .04 + .96 * pow (1 - co, 5.0); if (rnd (s) < F * 1.8) { d = reflect (d, h.n); o = h.p + d * .003; } else o = h.p + d * .003; T *= .97; continue; }
      if (h.emis > 0) { R += T * h.alb * h.emis * u.lamp * (z == 0 ? 6.0 : 0.0); if (z == 0) break; }
      if (u.mode == 1) { R = h.n * .5 + .5; break; } if (u.mode == 3) { R = h.alb * (.35 + .9 * max (.0f, dot (h.n, normalize (float3 (.3, .7, .5)))) + .35 * max (.0f, dot (h.n, normalize (-d)))); break; } if (u.mode == 2) { float w = max (.15, dot (h.n, normalize (-d))); R = (h.back ? float3 (1, 0, 1) : h.alb) * w; break; }
      if (h.trans > 0 && rnd (s) < h.trans) { o = h.p + d * .003; T *= .85; continue; }
      float co = max (dot (-d, h.n), 0.0); float3 F0 = mix (float3 (.04), h.alb, h.metal), F = F0 + (max (float3 (1 - h.rough), F0) - F0) * pow (1 - co, 5.0); float pf = clamp (max (F.x, max (F.y, F.z)), .0, 1.0); float3 p = h.p + h.g * .004;
      if (rnd (s) < pf) { float a = h.rough * h.rough, x1 = rnd (s), x2 = rnd (s); float ct = sqrt ((1 - x1) / (1 + (a * a - 1) * x1)), st = sqrt (max (0.0, 1 - ct * ct)), ph = 6.2831853 * x2; float3 t, b; onb (h.n, t, b); float3 m = t * (st * cos (ph)) + b * (st * sin (ph)) + h.n * ct; d = reflect (d, m); if (dot (d, h.g) <= 0) break; T *= F / pf; o = p; pn = false; continue; }
      T *= h.alb * (1 - h.metal) / (1 - pf) * (1 - F); R += T * ((pn ? float3 (0) : sunNEE (c, u, p, h.n, s)) * u.day + lampNEE (c, l, u, p, h.n, s) * u.lamp); pn = h.zone && pcell[h.zone - 1].n; if (pn) R += T * (portNEE (c, u, h.zone, p, h.n, s) + vplNEE (c, h.zone, p, h.n, s)) * u.day; if (z > 1) { float m = max (T.x, max (T.y, T.z)); if (rnd (s) > m) break; T /= max (m, .001); } o = p; d = cosDir (h.n, rnd (s), rnd (s)); if (dot (d, h.g) <= 0) break; }
    acc += min (R, u.clampv); }
  O[px] += float4 (acc, float (u.spp));
}
// edge-stopping blur of lightmaps in texture space. A,B: 2 float4 per texel ; G: position+valid, normal+chart
// what shows in a window from afar: one texel of its small picture, looking in from a point far out in front of it. Daylight and lamps apart
struct Win { packed_float3 o; float w; packed_float3 u; float h; packed_float3 v; float r; packed_float3 t; float pad; packed_float3 e; float pad2; };
kernel void winp (ARGS, device const Smp *S [[buffer(12)]], device float4 *O [[buffer(13)]], device const Win *W [[buffer(20)]], uint id [[thread_position_in_grid]]) {
  Ctx c { as, inst, P, N, M, C, X, mats, ports, pcell, plist, vpl, vcell, vlist }; Lamps l { L, cells, llist }; uint i = id + u.first; float3 sp = float3 (S[i].p); Win w = W[uint (sp.x)]; uint s = hash (i * 7919u + u.seed * 104729u + 5u); float3 D = 0, E = 0;
  for (uint k = 0; k < u.spp; k++) { float a = (sp.y + rnd (s)) / w.w, b = (sp.z + rnd (s)) / w.h; float3 p0 = float3 (w.o) + float3 (w.u) * a + float3 (w.v) * b + float3 (w.t) * (a * b), e = float3 (w.e) + (float3 (rnd (s), rnd (s), rnd (s)) - .5) * w.r, d = normalize (p0 - e), o = p0 + d * .001, T = 1, A = 0, B = 0; bool pn = false, cam = true, pale = false; uint cul = 0;
    for (uint z = 0; z < u.bounces + 2; z++) { Hit h = trace (c, o, d, 2000, 31); if (!h.ok) { if (!pn) A += T * sky (d, float3 (u.sun)); break; } if (pn && h.ext) break;
      if (z == 0 && h.back && !h.lib && h.flag != 1 && cul < 12) { cul++; o = h.p + d * .001; z -= 1; continue; }
      if (h.flag == 1) { float co = abs (dot (d, h.n)), F = .04 + .96 * pow (1 - co, 5.0); if (rnd (s) < F * 1.8) { d = reflect (d, h.n); o = h.p + d * .003; } else o = h.p + d * .003; T *= .97; continue; }
      if (h.emis > 0) { B += T * h.alb * h.emis * (z == 0 ? 6.0 : 0.0); if (z == 0) break; }
      /* curtains and blinds as the viewer draws them: sheers cover 56 % of what lies behind, blinds all of it; both glow a little by day and take light from both sides */
      bool cl = h.trans > 0 && cam; if (h.trans > 0 && !cam && rnd (s) < h.trans) { o = h.p + d * .003; T *= .85; continue; }
      if (cl) { bool sh = h.trans > .55; if (sh && rnd (s) < .44) { o = h.p + d * .003; continue; } float nv = abs (dot (d, h.n)); if (h.trans > .45) A += T * h.alb * (sh ? float3 (.60, .70, .78) * (.35 + .45 * nv) : float3 (.84, .79, .70) * (.32 + .36 * nv)); if (rnd (s) < .5) { T *= 1.4 * h.trans; h.n = -h.n; h.g = -h.g; } else T *= 2; pale = h.trans > .45; }
      float co = max (dot (-d, h.n), 0.0); float3 F0 = mix (float3 (.04), h.alb, h.metal), F = F0 + (max (float3 (1 - h.rough), F0) - F0) * pow (1 - co, 5.0); if (cl) F = 0; float pf = clamp (max (F.x, max (F.y, F.z)), .0, 1.0); float3 p = h.p + h.g * .004;
      if (rnd (s) < pf) { float q = h.rough * h.rough, x1 = rnd (s), x2 = rnd (s); float ct = sqrt ((1 - x1) / (1 + (q * q - 1) * x1)), st = sqrt (max (0.0, 1 - ct * ct)), ph = 6.2831853 * x2; float3 tt, bb; onb (h.n, tt, bb); float3 m = tt * (st * cos (ph)) + bb * (st * sin (ph)) + h.n * ct; d = reflect (d, m); if (dot (d, h.g) <= 0) break; T *= F / pf; o = p; pn = false; continue; }
      cam = false; T *= h.alb * (1 - h.metal) / (1 - pf) * (1 - F); if (!pn) A += T * sunNEE (c, u, p, h.n, s); B += T * lampNEE (c, l, u, p, h.n, s); pn = h.zone && pcell[h.zone - 1].n; if (pn) A += T * (portNEE (c, u, h.zone, p, h.n, s) + vplNEE (c, h.zone, p, h.n, s)); if (z > 1) { float m = max (T.x, max (T.y, T.z)); if (rnd (s) > m) break; T /= max (m, .001); } o = p; d = cosDir (h.n, rnd (s), rnd (s)); if (dot (d, h.g) <= 0) break; }
    if (pale) { A = mix (A, float3 (dot (A, float3 (.3, .59, .11))), .5); B = mix (B, float3 (dot (B, float3 (.3, .59, .11))), .5); }
    D += min (A, u.clampv); E += min (B, u.clampv); }
  O[i * 2] += float4 (D, float (u.spp)); O[i * 2 + 1] += float4 (E, float (u.spp));
}
struct DN { uint w, h, step, pad; float sig, dens, a, b; };
kernel void atrous (device const float4 *A [[buffer(0)]], device float4 *B [[buffer(1)]], device const float4 *G [[buffer(2)]], constant DN &u [[buffer(3)]], uint2 id [[thread_position_in_grid]]) {
  uint i = id.y * u.w + id.x; float4 p = G[i * 2], n = G[i * 2 + 1]; if (p.w <= 0) { B[i * 2] = A[i * 2]; B[i * 2 + 1] = A[i * 2 + 1]; return; } const float k[3] = { .375, .25, .0625 }; float4 s0 = 0, s1 = 0; float w0 = 0; float c0 = dot (A[i * 2].rgb, float3 (.3, .6, .1)), c1 = dot (A[i * 2 + 1].rgb, float3 (.3, .6, .1)), w1 = 0;
  for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) { int2 q = int2 (id) + int2 (x, y) * int (u.step); if (q.x < 0 || q.y < 0 || q.x >= int (u.w) || q.y >= int (u.h)) continue; uint j = q.y * u.w + q.x; float4 P = G[j * 2], N = G[j * 2 + 1]; if (P.w <= 0 || dot (N.xyz, n.xyz) < .8) continue; float3 d = P.xyz - p.xyz; float far = float (u.step) * 3.2 / u.dens + .05; if (dot (d, d) > far * far * 4 || abs (dot (d, n.xyz)) > .06) continue;
    float w = k[abs (x)] * k[abs (y)]; float a = dot (A[j * 2].rgb, float3 (.3, .6, .1)), b = dot (A[j * 2 + 1].rgb, float3 (.3, .6, .1)); float wa = w * exp (-abs (a - c0) / (u.sig * (c0 + a) * .5 + 1e-5)), wb = w * exp (-abs (b - c1) / (u.sig * (c1 + b) * .5 + 1e-5)); s0 += A[j * 2] * wa; w0 += wa; s1 += A[j * 2 + 1] * wb; w1 += wb; }
  B[i * 2] = s0 / max (w0, 1e-6); B[i * 2 + 1] = s1 / max (w1, 1e-6);
}

// follow the sun through every window into the rooms. S: portal index in n.x, sample number in n.y
kernel void patches (ARGS, device const Smp *S [[buffer(12)]], device float4 *O [[buffer(13)]], uint id [[thread_position_in_grid]]) {
  Ctx c { as, inst, P, N, M, C, X, mats, ports, pcell, plist, vpl, vcell, vlist }; uint i = id + u.first; O[i * 3] = 0; device const Port &Q = ports[uint (S[i].n[0])]; float k = S[i].n[1], K = S[i].n[2]; uint s = hash (i * 7919u + 3u); float a = fract (.5 + k * .7548776662), b = fract (.5 + k * .5698402910); float3 d = float3 (u.sun), n = float3 (Q.n); float co = dot (d, n); if (co <= .02) return;
  float3 q = float3 (Q.o) + float3 (Q.u) * a + float3 (Q.v) * b; float V = vis (c, q + n * .03, d, 400); if (V <= 0) return; Hit h = trace (c, q, -d, 80, 17); if (!h.ok || h.back || h.ext || !h.zone) return; float3 e = float3 (u.sunC) * h.alb * (V * co * Q.area / K); O[i * 3] = float4 (h.p, 1); O[i * 3 + 1] = float4 (h.g, float (h.zone)); O[i * 3 + 2] = float4 (e, co * Q.area / K / max (.15, dot (h.g, d)));
}
// check: which surfaces are seen from behind? Rays in all directions from points where a visitor can be. out: 2 float4 per ray (place, distance ; code, material, zone, first vertex of the piece)
kernel void facing (ARGS, device const Smp *S [[buffer(12)]], device float4 *O [[buffer(13)]], uint id [[thread_position_in_grid]]) {
  uint i = id + u.first; float3 o = float3 (S[i].p); uint s = hash (i * 7919u + 77u);
  for (uint k = 0; k < u.spp; k++) { float z = rnd (s) * 2 - 1, a = 6.2831853 * rnd (s), r0 = sqrt (max (0.0, 1 - z * z)); float3 d = float3 (r0 * cos (a), z, r0 * sin (a)), o1 = o; uint j = (id * u.spp + k) * 2; float4 A = 0; uint4 B = 0;
    // like the viewer: room surfaces seen from behind are not drawn, so look on through them. code 1 front, 2 back with a surface behind it, 5 back and nothing behind it
    for (uint q0 = 0; q0 < 8; q0++) { ray r; r.origin = o1; r.direction = d; r.min_distance = 0; r.max_distance = 80; Isec I; I.assume_geometry_type (geometry_type::triangle); I.force_opacity (forced_opacity::opaque); auto h = I.intersect (r, as, 25);
      if (h.type == intersection_type::none) { if (B.x) { B.x = 5; A.w = 99; } break; }
      device const Inst &in = inst[h.instance_id]; uint q = in.i0 + h.primitive_id * 3, va = X[q] + in.v0, vb = X[q + 1] + in.v0, vc = X[q + 2] + in.v0; float3x3 R = float3x3 (in.m[0], in.m[1], in.m[2]); float3 pa = float3 (P[va]), g = cross (R * (float3 (P[vb]) - pa), R * (float3 (P[vc]) - pa)); if (dot (R[0], cross (R[1], R[2])) < 0) g = -g;
      bool back = dot (g, d) > 0, lib = in.v0 >= u.W; if (!B.x) { A = float4 (o1 + d * h.distance, h.distance); B = uint4 (back ? 2u : 1u, uint (M[va]), in.pad, in.v0); } if (!back || lib) { if (q0) A.w = length (o1 + d * h.distance - A.xyz); break; } o1 += d * (h.distance + .0005); }
    O[j] = A; O[j + 1] = as_type<float4> (B); } }
// check: free height above every place a visitor can stand (S.n.x = eye height). out: height of the first surface above knee height, what it is, how near the nearest surface is around the eyes
kernel void headroom (ARGS, device const Smp *S [[buffer(12)]], device float4 *O [[buffer(13)]], uint id [[thread_position_in_grid]]) {
  uint i = id + u.first; float3 e = float3 (S[i].p), f = e - float3 (0, float3 (S[i].n).x, 0); Isec I; I.assume_geometry_type (geometry_type::triangle); I.force_opacity (forced_opacity::opaque); ray r; r.origin = f + float3 (0, .3, 0); r.direction = float3 (0, 1, 0); r.min_distance = 0; r.max_distance = 6; auto h = I.intersect (r, as, 1); float t = h.type == intersection_type::none ? 9.0 : h.distance + .3; float zn = h.type == intersection_type::none ? 0 : float (inst[h.instance_id].pad), lb = h.type == intersection_type::none ? 0 : float (inst[h.instance_id].v0 >= u.W), m = 9;
  for (int k = 0; k < 16; k++) { float a = float (k) * .3927; r.origin = e; r.direction = float3 (cos (a), 0, sin (a)); r.max_distance = .5; auto q = I.intersect (r, as, 1); if (q.type != intersection_type::none) m = min (m, q.distance); } O[id] = float4 (t, zn, lb, m);
}

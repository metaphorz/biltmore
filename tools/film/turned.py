"""turned.py : finds surfaces whose light directions (vertex normals) point to the other side than the surface itself.
Such places are lit from behind: dark or streaky. python tools/film/turned.py BUILD [least cm2]      (BUILD without /scene)"""
import json, sys, numpy as np
D = sys.argv[1] + '/scene/'; least = float(sys.argv[2]) if len(sys.argv) > 2 else 40; m = json.load(open(D + 'scene.json'))
P = np.memmap(D + 'pos.bin', np.float32).reshape(-1, 3); N = np.memmap(D + 'nrm.bin', np.float32).reshape(-1, 3); X = np.memmap(D + 'idx.bin', np.uint32); M = np.memmap(D + 'mat.bin', np.uint16)
tot = 0; rows = []
for kind, L in (('zone', m['zones']), ('piece', m['libs'])):
    for z in L:
        if not z['ni']: continue
        T = np.asarray(X[z['i0']:z['i0'] + z['ni']]).reshape(-1, 3).astype(np.int64) + z['v0']; a, b, c = (np.asarray(P[T[:, k]], np.float64) for k in range(3)); f = np.cross(b - a, c - a); A = np.linalg.norm(f, axis=1) / 2; n = sum(np.asarray(N[T[:, k]], np.float64) for k in range(3)); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        d = (f * n).sum(1) / np.maximum(2 * A, 1e-12); bad = (d < -.35) & (A > 1e-9); s = A[bad].sum() * 1e4
        if s < least: continue
        q = {}
        for k, w in zip(M[T[bad, 0]], A[bad]): q[int(k)] = q.get(int(k), 0) + w * 1e4
        i = T[bad][np.argmax(A[bad])][0]; rows.append((s, kind, z.get('id') or z.get('key'), len(A[bad]), {k: round(v) for k, v in sorted(q.items(), key=lambda t: -t[1])[:3]}, [round(float(v), 2) for v in P[i]]))
rows.sort(key=lambda r: -r[0])
for r in rows[:60]: print('%9.0f cm2  %-5s %-34s %5d triangles  materials %s  at %s' % r)
print(len(rows), 'zones or pieces with turned light directions')

# nonormal.py SCENEDIR [min area in cm2] [slant] : faces whose normals are missing (length zero or not a number; black in the browser, the film takes the face's own direction instead).
# With `slant`: faces whose normals stand more than 70 degrees off the face, a sign of a stepped function (Math.round) in a grid. By room and by library piece, with place, material and area
import json, sys, numpy as np
D = sys.argv[1] + '/scene/'; lim = float(sys.argv[2]) / 1e4 if len(sys.argv) > 2 else 5e-4; s = json.load(open(D + 'scene.json')); M = s['mats']
P = np.memmap(D + 'pos.bin', np.float32, 'r').reshape(-1, 3); N = np.memmap(D + 'nrm.bin', np.float32, 'r').reshape(-1, 3); T = np.memmap(D + 'mat.bin', np.uint16, 'r'); I = np.memmap(D + 'idx.bin', np.uint32, 'r')
SL = 'slant' in sys.argv; name = lambda m: ('S%d' % (m - 0xff00)) if m >= 0xff00 else ('pic ' + s['pics'][m - 0x8000]['f'].split('/')[-1]) if m >= 0x8000 else M[m]['n']
def look(o):
    v0, nv, i0, ni = o['v0'], o['nv'], o['i0'], o['ni']
    if not ni: return []
    n = np.asarray(N[v0:v0 + nv]); l = np.sqrt((n.astype(np.float64) ** 2).sum(1)); bad = ~(l > .5)
    if not bad.any() and not SL: return []
    x = np.asarray(I[i0:i0 + ni]).astype(np.int64); x = x - (v0 if x.min() >= v0 else 0); x = x.reshape(-1, 3); p = np.asarray(P[v0:v0 + nv]).astype(np.float64); c_ = np.cross(p[x[:, 1]] - p[x[:, 0]], p[x[:, 2]] - p[x[:, 0]]); a = .5 * np.linalg.norm(c_, axis=1)
    if SL: f = c_ / np.maximum(2 * a, 1e-12)[:, None]; k = (np.abs((n[x] * f[:, None, :]).sum(2)).max(1) < .34) & ~bad[x].any(1) & (a > 1e-7)
    else: k = bad[x].any(1)
    x = x[k]; a = a[k]; m = np.asarray(T[v0:v0 + nv])[x[:, 0]]; r = []
    for q in np.unique(m):
        j = m == q; A = a[j].sum()
        if A >= lim and A > 0: c = (p[x[j]].mean(1) * a[j][:, None]).sum(0) / A; b = np.argmax(a * j); r.append((A, name(int(q)), c, p[x[b]].mean(0), int(j.sum())))
    return r
R = []
for z in s['zones']:
    for A, m, c, b, n in look(z): R.append((A, 'room %-10s' % z['id'], m, 'largest at px %.1f py %.1f h %.2f' % (b[0] / .1088 + 517, b[2] / .1072 + 283, b[1]), n))
use = {}
for z in s['zones']:
    for i in z['inst']: use.setdefault(i['h'], []).append((z['id'], i['m']))
for h, l in enumerate(s['libs']):
    for A, m, c, b, n in look(l):
        u = use.get(h, []); w = ''
        if u: q = u[0][1]; e = [q[j] * b[0] + q[3 + j] * b[1] + q[6 + j] * b[2] + q[9 + j] for j in range(3)]; w = 'in %s, first at px %.1f py %.1f h %.2f' % (','.join(sorted({t[0] for t in u})[:5]), e[0] / .1088 + 517, e[2] / .1072 + 283, e[1])
        R.append((A, 'piece %-26s x%-3d' % (l.get('key', str(h))[:26], len(u)), m, w, n))
for A, a, m, w, n in sorted(R, key=lambda r: -r[0])[:80]: print('%9.1f cm2  %s %-14s %5d faces  %s' % (A * 1e4, a, m, n, w))
print(len(R), 'places,', round(sum(r[0] for r in R), 3), 'm2')

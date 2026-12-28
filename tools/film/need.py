# need.py : how large each picture has to be for the film. For every place a picture is used (walls, floors, pieces of furniture) it takes the nearest the camera ever comes, in all takes, and works out how many
# points of the picture then fall on one point of a 3840 x 2160 frame. shares(OUTDIR) gives one number per picture: 1 = as it is, .5 = half the width is enough. assets.py uses it, so that the film keeps no memory for detail nobody can see
import glob, json, os, sys
import numpy as np
from scipy.spatial import cKDTree
SHARP = 1.5
WHERE = {} # picture number: take and frame of its closest view
def shares(out, H=2160):
    S = json.load(open(out + '/scene/scene.json')); B = out + '/scene/'; nP = len(S['pics']); C = []; F = []
    for f in glob.glob('out/film/cam/*.f32'):
        a = np.fromfile(f, np.float32).reshape(-1, 20)[::4]; tv = np.tan(np.radians(a[:, 6]) / 2); d = a[:, 3:6] / np.linalg.norm(a[:, 3:6], axis=1, keepdims=True); r = np.c_[-d[:, 2], 0 * tv, d[:, 0]]; r /= np.linalg.norm(r, axis=1, keepdims=True); C.append(np.c_[a[:, :3], H / 2 / tv, d, r, np.cross(r, d), tv]); F += [(os.path.basename(f)[:-4], i * 4) for i in range(len(a))]
    if not C: return None
    C = np.concatenate(C); T = cKDTree(C[:, :3]); P = np.fromfile(B + 'pos.bin', np.float32).reshape(-1, 3); U = np.fromfile(B + 'uv.bin', np.float32).reshape(-1, 2); M = np.fromfile(B + 'mat.bin', np.uint16); X = np.memmap(B + 'idx.bin', np.uint32, 'r')
    best = np.zeros(nP) # want[i] = points of the picture per tile (mean of both directions) at the closest view
    def see(pts, size, pic): # pts in the world, size = metres one tile of the picture covers
        n = min(96, len(C)); d, i = T.query(pts, k=n, workers=-1); c = C[i]; v = pts[:, None] - c[..., :3]; z = (v * c[..., 4:7]).sum(-1); inn = (z > .05) & (abs((v * c[..., 7:10]).sum(-1)) < z * c[..., 13] * 1.8) & (abs((v * c[..., 10:13]).sum(-1)) < z * c[..., 13] * 1.02) # in the frame? walls in between are not looked at
        far = np.where(inn.any(1), np.where(inn, d, 1e9).min(1), d[:, -1]); j = np.where(inn, d, 1e9).argmin(1); w = c[np.arange(len(pts)), j, 3] * size / np.maximum(far, .25); q = int(w.argmax())
        if w[q] > best[pic]: best[pic] = float(w[q]); WHERE[pic] = F[i[q, j[q]]]
    def tris(g):
        m = M[g['v0']:g['v0'] + g['nv']]
        if not (m >= 0x8000).any(): return None
        t = np.asarray(X[g['i0']:g['i0'] + g['ni']]).reshape(-1, 3).astype(np.int64) + g['v0']; k = M[t[:, 0]]; t = t[k >= 0x8000]; k = M[t[:, 0]].astype(int); p, u = P[t].astype(np.float64), U[t].astype(np.float64)
        e, f = p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]; aw = np.linalg.norm(np.cross(e, f), axis=1); a, b = u[:, 1] - u[:, 0], u[:, 2] - u[:, 0]; au = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]); return k, p, np.sqrt(aw / np.maximum(au, 1e-9)), aw
    def spread(p): # points no further than about 60 cm apart over big triangles
        o = [p.mean(1)]; L = np.linalg.norm(p - np.roll(p, 1, 1), axis=2).max(1)
        for q, l in zip(p[L > .6], L[L > .6]): n = int(np.ceil(l / .6)); o.append(np.array([(q[0] * i + q[1] * j + q[2] * (n - i - j)) / n for i in range(n + 1) for j in range(n + 1 - i)]))
        return np.concatenate(o)
    def runs(k, p, s, aw):
        for c in np.unique(k):
            w = (k == c) & (aw > 1e-7)
            if w.any(): o = np.argsort(s[w]); cum = np.cumsum(aw[w][o]); yield int(c), spread(p[w]), float(s[w][o][min(len(o) - 1, np.searchsorted(cum, cum[-1] * .9))]) # nine tenths of the surface have the picture at this size or smaller
    L = []
    for g in S['libs']: r = tris(g); L.append([] if r is None else [(c, q[:: max(1, len(q) // 160)], s) for c, q, s in runs(*r)])
    for z in S['zones']:
        r = tris(z)
        if r is not None:
            for c, q, s in runs(*r):
                if c < 0xff00: see(q, s, c - 0x8000)
    for i in [i for z in S['zones'] for i in z['inst']] + S['doors']:
        m = np.array(i['m'], float); A = m[:9].reshape(3, 3); sl = i.get('s') or i.get('slots') or []; v = abs(np.linalg.det(A)) ** (1 / 3)
        for c, q, s in L[i['h']]:
            pic = c if c < 0xff00 else sl[c - 0xff00][0] if c - 0xff00 < len(sl) else 0
            if 0x8000 <= pic < 0xff00: see(q @ A + m[9:], s * v, pic - 0x8000)
    return best * SHARP
if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); O = sys.argv[1] if len(sys.argv) > 1 else 'out/fm'; w = shares(O); A = json.load(open('out/film/assets.json'))['pics']; S = json.load(open(O + '/scene/scene.json'))['pics']; a = b = 0; R = []
    for i, p in enumerate(A): h = np.sqrt(p['pw'] * p['ph']); f = min(1, w[i] / h); a += h * h * 4; b += h * h * 4 * f * f; R.append((f, S[i]['f'][4:-5], p['pw'], p['ph']))
    print(f'{a/1e6:.0f} MB -> {b/1e6:.0f} MB'); R.sort(); print('  '.join(f'{n} {f:.2f}' for f, n, *_ in R[::8])); print('kept whole:', sum(f >= 1 for f, *_ in R), 'of', len(R)); print('would like more:', '  '.join(f'{n} x{w[i]/np.sqrt(p["pw"]*p["ph"]):.1f} {WHERE[i][0]}:{WHERE[i][1]}' for i, p in enumerate(A) for n in [S[i]['f'][4:-5]] if w[i] > 2.2 * np.sqrt(p['pw'] * p['ph'])))

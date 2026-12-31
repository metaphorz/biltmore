"""flash.py : looks for flicker of any cause in a film: patches that turn brighter or darker for a moment and come back, while the picture around them goes on evenly.
python video/flash.py FILM [start seconds] [length] [name]  -> out/night/flash_NAME.json and .jpg (red: where it flickers)"""
import json, os, subprocess, sys
import numpy as np
from scipy.ndimage import maximum_filter, uniform_filter
from PIL import Image
D = os.environ.get('FILMOUT', 'out/night'); f = sys.argv[1]; t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0; n = float(sys.argv[3]) if len(sys.argv) > 3 else 1e5; name = sys.argv[4] if len(sys.argv) > 4 else 'all'
W, H, B = 960, 540, 20; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(n), '-i', f, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
S = [(y, x) for y in range(-3, 4) for x in range(-4, 5)]; C = [(y, x) for y in range(-5, 6) for x in range(-9, 10)]; YY, XX = np.mgrid[0:H, 0:W]
small = lambda a: a[:H // 4 * 4].reshape(H // 4, 4, W // 4, 4).mean((1, 3))
def onto(a, m): # the neighbour picture shifted, patch by patch, to where it fits best: takes the motion of the camera out. First roughly in a small picture (up to 36 pixels), then finely
    A, M = small(a), small(m); E = np.stack([uniform_filter(np.abs(np.roll(A, q, (0, 1)) - M), 7)[::2, ::2] + .02 * np.hypot(*q) for q in C]); k = np.repeat(np.repeat(np.argmin(E, 0), 8, 0), 8, 1); k = np.pad(k, ((0, max(0, H - k.shape[0])), (0, 0)), mode='edge')[:H, :W]; by, bx = np.array(C)[k].transpose(2, 0, 1) * 4
    B_, O = None, None
    for y, x in S:
        v = a[np.clip(YY - by - y, 0, H - 1), np.clip(XX - bx - x, 0, W - 1)]; e = uniform_filter(np.abs(v - m), 15)
        if B_ is None: B_, O = e, v
        else: q = e < B_; B_ = np.where(q, e, B_); O = np.where(q, v, O)
    return O
F = []; R = []; G = []; L = []; heat = np.zeros((H, W), np.float32); i = 0
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H: break
    F = (F + [np.frombuffer(b, np.uint8).reshape(H, W).astype(np.float32)])[-3:]; i += 1
    if len(F) < 3: continue
    a, m, c = F; u, v = m - onto(a, m), m - onto(c, m); u, v = uniform_filter(u, 7), uniform_filter(v, 7) # a patch as a whole, not single edges
    o = np.where(np.sign(u) == np.sign(v), np.minimum(np.abs(u), np.abs(v)), 0); o[np.abs(uniform_filter(F[1] - F[0], 101)) > 6] = 0; o[o < 3] = 0; g = o.reshape(H // B, B, W // B, B).mean((1, 3)); G.append(g); L.append(o); s = float(g.sum())
    if len(G) < 9: continue
    G = G[-9:]; L = L[-9:]; near = maximum_filter(np.median(np.stack(G[:3] + G[6:]), 0), 3); z = np.where(G[4] > 3 * near + 2, G[4], 0); z[:, [0, -1]] = 0; z[[0, -1]] = 0 # a flash: much more than is usual at this place in the pictures before and after
    s = float(z.sum())
    if s: heat += L[4] * np.kron(z > 0, np.ones((B, B))); y, x = np.unravel_index(z.argmax(), z.shape); R.append({'t': round(t0 + (i - 6) / 30, 3), 'sum': round(s, 1), 'x': round(float((x + .5) * B / W), 3), 'y': round(float((y + .5) * B / H), 3), 'most': round(float(z.max()), 1)})
json.dump(R, open(f'{D}/flash_{name}.json', 'w')); m = F[1] * .6; Image.fromarray(np.stack([np.clip(m + heat * 3, 0, 255), m, m], -1).astype(np.uint8)).save(f'{D}/flash_{name}.jpg', quality=88)
print(name, i, 'frames,', len(R), 'with a flash, sum', round(sum(r['sum'] for r in R)))
for r in sorted(R, key=lambda r: -r['sum'])[:12]: print('  ', r)

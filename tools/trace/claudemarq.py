# claudemarq.py : inlay of the marquetry mirror and chest of the Claude Room, straightened out of photograph int 147 (CC0), averaged with its mirror image, freed of glare and set in wood tones. Writes src/art/marq_claude.webp (1 px = 1 mm); parts: see PARTS (x, y, w, h in px), read by src/kit/claudemarq.js
import numpy as np, os
from PIL import Image, ImageOps
from scipy.ndimage import map_coordinates as mc, gaussian_filter as gf, percentile_filter as pf, median_filter, uniform_filter as uf, zoom
os.chdir(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
# camera of the photograph, solved from the wallpaper (22 x 27 inches) with the focal length of the phone: f in px, angles, place in units of 1.14 m from a mark on the wall; FL = floor
F, ANG, POS, FL, K, C = 1426., (.14133, -.27074, -.01656), (.20914, 1.07205, 2.84596), 2.459, 1.14, (640., 854.)
def rot(a):
    x, y, z = a; cx, sx, c, s, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
R = rot(ANG); A = np.asarray(ImageOps.exif_transpose(Image.open('ref/photos/int/147.jpg')).convert('RGB')).astype(np.float32); A = (A / 255) ** 2.2
def lift(o, e, w, h, res=1000): # o = lower left corner (along the wall, height, out of the wall) in m, e = direction of the width in plan
    X = (np.arange(round(w * res)) + .5) / res; Y = h - (np.arange(round(h * res)) + .5) / res; X, Y = np.meshgrid(X, Y); u, y, z = o[0] + X * e[0], o[1] + Y, o[2] + X * e[1]
    q = (np.stack([u / K + .78, FL - y / K, z / K], -1) - np.array(POS)) * np.array([1, 1, -1]) @ R.T; x, y = C[0] + F * q[..., 0] / q[..., 2], C[1] + F * q[..., 1] / q[..., 2]
    return np.stack([mc(A[..., i], [y, x], order=3, mode='nearest') for i in range(3)], -1).clip(0)
def lum(a): return a @ np.array([.35, .5, .15])
def smooth(I, r=5, eps=.022): # guided by itself: flat wood gets calm, edges stay
    m, v = uf(I, 2 * r + 1), uf(I * I, 2 * r + 1); v = (v - m * m).clip(0); a = v / (v + eps); return uf(a, 2 * r + 1) * I + uf(m * (1 - a), 2 * r + 1)
def tone(a, win=.11, ratio=.17, sharp=.55, cut=100, s0=.30, s1=.74): # 0 = dark ground, 1 = light wood
    L = lum(a); L = np.minimum(L, np.percentile(L, cut)); L = .5 * L + .5 * median_filter(L, 3); s = 4; l = zoom(gf(L, 1.5), 1 / s, order=1); n = max(3, int(win * 1000 / s)); hi = gf(pf(l, 90, size=(n, n), mode='reflect'), n * .45); hi = zoom(hi, (L.shape[0] / hi.shape[0], L.shape[1] / hi.shape[1]), order=1)[:L.shape[0], :L.shape[1]]
    t = L / (hi + 1e-5); t = t + sharp * (t - gf(t, 2.6)); t = smooth(((t - ratio) / (1 - ratio)).clip(0, 1.2)); e = ((t - s0) / (s1 - s0)).clip(0, 1); return .35 * t + .65 * (e * e * (3 - 2 * e)) * .98
def both(a): return .5 * (a + a[:, ::-1])
half = lambda t: both(t)[:, :t.shape[1] // 2]
crest = half(tone(lift((-.54, 2.570, .10), (1, 0), 1.08, .320))); frieze = half(tone(lift((-.54, 2.350, .10), (1, 0), 1.08, .147), .09))
pil = tone(lift((-.535, 1.150, .10), (1, 0), .130, 1.150), .10); pil = np.rot90(pil) # its top ends up on the left
mid = tone(lift((-.405, .690, .74), (1, 0), .355, .215), .12, .10, cut=90, s0=.18, s1=.62); w0, w1 = np.array([.305, .745]), np.array([.665, .815]); e = (w1 - w0) / np.linalg.norm(w1 - w0); wing = tone(lift((w0[0], .690, w0[1]), e, .325, .215), .12, .10, cut=91, s0=.20, s1=.66)
PARTS = dict(crest=(crest, 0, 0), frieze=(frieze, 544, 0), mid=(mid, 544, 151), wing=(wing, 904, 151), pil=(pil[:, :], 0, 370)); W, H = 1232, 502
T = np.full((H, W), .8, np.float32)
for k, (t, x, y) in PARTS.items(): h, w = t.shape; T[y:y + h, x:x + w] = t; print(k, (x, y, w, h))
rng = np.random.default_rng(3); g = gf(rng.standard_normal((H, W)), (.7, 16)); g /= g.std(); g2 = gf(rng.standard_normal((H, W)), (10, 40)); g2 /= g2.std()
ramp = np.array([[0, 46, 24, 16], [.22, 66, 34, 20], [.5, 136, 80, 40], [.8, 192, 130, 66], [1, 214, 156, 88], [1.25, 232, 184, 122]], float); t = np.clip(T, 0, 1.25); o = np.stack([np.interp(t, ramp[:, 0], ramp[:, i]) for i in (1, 2, 3)], -1); o *= (1 + .035 * g + .03 * g2)[..., None]
Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save('src/art/marq_claude.webp', quality=90, method=6); print('src/art/marq_claude.webp', W, H)

# vinecloth.py : cloth of the big table in the Entrance Hall after int 291: sage green ground, dense small cream scrolls and three-lobed leaves; one tile = .42 m, repeats both ways -> src/art/vinecloth.webp ; then tools/art_add.py vinecloth
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
N, Q = 1024, 3; M = N*Q; r = np.random.default_rng(11); U = M/.42
im = Image.new('L', (M, M), 0); d = ImageDraw.Draw(im)
def poly(P, f=255):
    P = np.asarray(P, float)
    for ox in (-M, 0, M):
        for oy in (-M, 0, M):
            q = P+[ox, oy]
            if q[:, 0].max() < 0 or q[:, 1].max() < 0 or q[:, 0].min() > M or q[:, 1].min() > M: continue
            d.polygon([tuple(p) for p in q], fill=f)
def stroke(P, w):  # band of changing width along a line
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9; n = np.stack([-T[:, 1], T[:, 0]], 1)*np.asarray(w)[:, None]; poly(np.concatenate([P+n, (P-n)[::-1]]))
def lobe(p, a, l, w):  # pointed oval leaf from p in direction a
    t = np.linspace(0, 1, 13); s = np.sin(np.pi*t**.78)*w; c, z = np.cos(a), np.sin(a); L = np.stack([t*l, s], 1); R = np.stack([t[::-1]*l, -s[::-1]], 1); K = np.concatenate([L, R]); poly(np.stack([p[0]+K[:, 0]*c-K[:, 1]*z, p[1]+K[:, 0]*z+K[:, 1]*c], 1))
def scroll(x, y, a, s, h):  # one motif: C-scroll that ends in a curl, leaves at its back, trefoil on the open end
    t = np.linspace(0, 1, 46); th = a+h*(t*5.6); R = s*(1.02-.80*t**.85); P = np.stack([x+R*np.cos(th), y+R*np.sin(th)], 1); stroke(P, .00062*U*(.75+.9*np.sin(np.pi*np.clip(t*.9+.08, 0, 1))))
    e = P[-1]; b = .0015*U; poly([[e[0]+b*np.cos(q), e[1]+b*np.sin(q)] for q in np.linspace(0, 2*np.pi, 14)])
    for k, m in ((9, .60), (21, .46)):
        q = P[k]; o = th[k]; lobe(q, o+h*r.uniform(.75, 1.25), s*m*r.uniform(.85, 1.1), .0026*U*(.6+m*.6))
    q = P[0]; o = a-h*1.35
    for g, l, w in ((-.75, .62, .0034), (0, .80, .0040), (.75, .62, .0034)): lobe(q, o+g, s*l, w*U)
# motifs on a torus with a least distance
S, G = [], .0225*U
for _ in range(30000):
    p = r.uniform(0, M, 2)
    if all(np.hypot(*(np.abs(p-q)-M*(np.abs(p-q) > M/2))) > G for q in S): S.append(p)
def tendril(x, y, a, s, h):  # thin S-shaped stem with a small leaf pair
    t = np.linspace(-1, 1, 40); k = np.cumsum(h*t*.125); P = np.stack([np.cumsum(np.cos(a+k)), np.cumsum(np.sin(a+k))], 1)*s/11; P += [x, y]-P[20]; stroke(P, .00055*U*(.7+.6*np.cos(t*1.4)))
    for j, o in ((3, 2.5), (36, -.6), (22, 1.2), (14, -1.9)): q = P[j]; T = P[min(39, j+1)]-P[j-1]; lobe(q, np.arctan2(T[1], T[0])+o*h, s*.52, .0024*U)
for i, p in enumerate(S): (scroll if i % 5 else tendril)(p[0], p[1], r.uniform(0, 2*np.pi), U*(r.uniform(.0098, .0132) if i % 5 else .0150), 1 if r.random() < .5 else -1)
f = np.asarray(im.resize((N, N), Image.LANCZOS), np.float32)/255
y, x = np.mgrid[0:N, 0:N].astype(np.float32)
def soft(k, s):  # repeating cloud
    z = np.asarray(Image.fromarray((r.random((k, k))*255).astype(np.uint8)), np.float32)/255; z = np.pad(z, 2, mode='wrap'); z = Image.fromarray((z*255).astype(np.uint8)).resize(((k+4)*N//k,)*2, Image.BICUBIC); c = 2*N//k; return (np.asarray(z, np.float32)[c:c+N, c:c+N]/255-.5)*s
thread = 1+.055*np.sin(2*np.pi*x*256/N)+.055*np.sin(2*np.pi*y*256/N)+r.normal(0, .035, (N, N))
hexc = lambda h: np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255], np.float32)/255
g = hexc(0x717a5e)*(1+soft(9, .07)+soft(64, .16))[..., None]; c = hexc(0xbfb796)+np.stack([soft(12, .07), 0*x, soft(12, .05)], -1); a = (f*(.88+soft(30, .25)))[..., None]
sh = np.roll(np.asarray(im.resize((N, N)).filter(ImageFilter.GaussianBlur(1.6)), np.float32)/255, (1, 1), (0, 1)); img = (g*(1-.10*sh[..., None])*(1-a)+c*a)*thread[..., None]
Image.fromarray((np.clip(img, 0, 1)*255+.5).astype(np.uint8)).save('src/art/vinecloth.webp', quality=88, method=6); print(len(S), 'motifs; cream', round(float(f.mean()), 3), 'mean', (np.clip(img, 0, 1)**2.2).mean((0, 1)).round(3))

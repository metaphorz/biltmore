# hawthorn.py : blue and white ginger jar of the Library lamps after int 271: white plum blossom on cobalt "cracked ice", a ruled band above and below -> src/art/hawthorn.webp ; then tools/art_add.py hawthorn. Runs once round the jar
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
W, H, K = 1400, 640, 2; w, h = W*K, H*K; r = np.random.default_rng(8); TAU = 2*math.pi
def scatter(d, seed, y0, y1):
    q = np.random.default_rng(seed); P = []
    for _ in range(9000):
        p = np.array([q.uniform(0, w), q.uniform(y0, y1)])
        if all(math.hypot(min(abs(p[0]-a), w-abs(p[0]-a)), p[1]-b) > d for a, b in P): P.append(p)
    return np.array(P)
C = scatter(62*K, 3, 0, h); T = cKDTree(np.concatenate([C+[o, 0] for o in (-w, 0, w)])); y, x = np.mgrid[0:H, 0:W]*float(K); D, I = T.query(np.stack([x.ravel()+6*np.sin(y.ravel()/40), y.ravel()], 1), k=2); edge = (D[:, 1]-D[:, 0]).reshape(H, W); cell = np.random.default_rng(4).uniform(.86, 1.12, len(C))[I[:, 0] % len(C)].reshape(H, W)
n = np.asarray(Image.fromarray((r.random((H//18, W//18))*255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32)/255
blue = np.array([26, 52, 134], np.float32); a = blue*(cell*(.82+.36*n))[..., None]; k = np.clip(1-edge/(5.0*K), 0, 1)[..., None]*.42; a = a*(1-k)+np.array([110, 142, 204], np.float32)*k
im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); ln = Image.new('L', (w, h), 0); e = ImageDraw.Draw(ln)
def blossom(x, y, R, t, five=1):
    for ox in (-w, 0, w):
        X = x+ox
        if X < -2*R or X > w+2*R: continue
        for i in range(5): b = t+TAU*i/5; q = R*.52; u, v = X+R*.56*math.cos(b), y+R*.56*math.sin(b); d.ellipse([u-q, v-q, u+q, v+q], fill=255)
        for i in range(5):
            b = t+TAU*(i+.5)/5; e.line([(X+R*.34*math.cos(b), y+R*.34*math.sin(b)), (X+R*.92*math.cos(b), y+R*.92*math.sin(b))], fill=255, width=int(1.6*K)); c = t+TAU*i/5; e.line([(X+R*.16*math.cos(c), y+R*.16*math.sin(c)), (X+R*.52*math.cos(c), y+R*.52*math.sin(c))], fill=255, width=int(1.3*K)); s = R*.05; u, v = X+R*.56*math.cos(c), y+R*.56*math.sin(c); e.ellipse([u-s, v-s, u+s, v+s], fill=255)
        s = R*.13; e.ellipse([X-s, y-s, X+s, y+s], fill=255)
for i, (px, py) in enumerate(scatter(88*K, 12, 70*K, h-70*K)): blossom(px, py, K*(38 if i % 3 else 47)*r.uniform(.9, 1.06), r.uniform(0, TAU))
for px, py in scatter(74*K, 40, 60*K, h-60*K): # buds between
    if np.asarray(im.crop((int(px-24*K), int(py-24*K), int(px+24*K), int(py+24*K)))).max() == 0: blossom(px, py, K*15, r.uniform(0, TAU))
m = np.asarray(im.resize((W, H), Image.BOX), np.float32)[..., None]/255; g = np.asarray(ln.resize((W, H), Image.BOX), np.float32)[..., None]/255*m; white = np.array([232, 236, 238], np.float32)*(.95+.06*n[..., None]); a = a*(1-m)+white*m; a = a*(1-.75*g)+blue*.9*.75*g
for y0, y1, c in ((0, 26, (228, 233, 236)), (26, 32, (24, 46, 120)), (38, 42, (228, 233, 236)), (H-42, H-38, (228, 233, 236)), (H-32, H-26, (24, 46, 120)), (H-26, H, (228, 233, 236))): a[y0:y1] = np.array(c, np.float32)
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save('src/art/hawthorn.webp', quality=88)

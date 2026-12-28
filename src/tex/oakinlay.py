# oakinlay.py : drawn sheet for the furniture of the Oak Sitting Room after int 322 to 324: inlaid panels of the walnut chest, star doors and painted scene of the ebony cabinet, a framed photograph -> src/art/oakinlay.webp ; then tools/art_add.py oakinlay
# areas in units of 1/1024 from the upper left corner: A chest panel 0,0-384,384 | B narrow panel 384,0-512,384 | C star door 512,0-768,304 | D landscape 768,0-1024,192 | E painted ceiling 768,192-1024,304 | F frieze 0,384-1024,480 | G photograph 0,480-256,672 | H plain amber wood 256,480-512,672 | I card backs 512,480-640,672
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
K = 3; N = 1024; r = np.random.default_rng(5); TAU = 2*math.pi
def noise(w, h, sx, sy, seed):
    q = np.random.default_rng(seed); return np.asarray(Image.fromarray((q.random((max(2, int(h/sy)), max(2, int(w/sx))))*255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32)/255
def wood(w, h, c, seed, along='y', amp=.34):
    a, b = (3, 70) if along == 'y' else (70, 3); n = .55*noise(w, h, a*K, b*K, seed)+.3*noise(w, h, a*3*K, b*3*K, seed+1)+.15*noise(w, h, 26*K, 26*K, seed+2); return np.array(c, np.float32)*(1-amp/2+amp*n)[..., None]
class Pad:
    def __init__(s, w, h, base): s.w, s.h = w*K, h*K; s.a = base(s.w, s.h) if callable(base) else np.ones((s.h, s.w, 3), np.float32)*np.array(base, np.float32)
    def lay(s, fn, c, blur=0, k=1.):  # fn draws white on black; c = colour or picture
        m = Image.new('L', (s.w, s.h), 0); fn(ImageDraw.Draw(m)); m = m.filter(ImageFilter.GaussianBlur(blur*K)) if blur else m; q = (np.asarray(m, np.float32)/255*k)[..., None]; s.a = s.a*(1-q)+(c if isinstance(c, np.ndarray) and c.ndim == 3 else np.array(c, np.float32))*q
    def out(s, W, H): return np.asarray(Image.fromarray(np.clip(s.a, 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS))
sc = lambda P: [(x*K, y*K) for x, y in P]
def leaf(d, x, y, a, l, w, bend=0., n=14):
    L, R = [], []
    for i in range(n+1):
        t = i/n; b = a+bend*t; px = x+l*t*math.cos(a+bend*t*.5); py = y+l*t*math.sin(a+bend*t*.5); e = w*math.sin(math.pi*min(1, t*1.02))**.8*(1-.25*t); L.append((px-e*math.sin(b), py+e*math.cos(b))); R.append((px+e*math.sin(b), py-e*math.cos(b)))
    d.polygon(sc(L+R[::-1]), fill=255)
def spiral(d, x, y, r0, r1, a0, turns, w, n=60, leaves=0):
    P = [(x+(r0+(r1-r0)*i/n)*math.cos(a0+turns*TAU*i/n), y+(r0+(r1-r0)*i/n)*math.sin(a0+turns*TAU*i/n)) for i in range(n+1)]; d.line(sc(P), fill=255, width=int(w*K), joint='curve')
    for j in range(leaves):
        t = .18+.7*j/max(1, leaves); i = int(t*n); a = a0+turns*TAU*t+(math.pi/2*.55 if turns > 0 else -math.pi/2*.55); leaf(d, *P[i], a, (r0*.62)*(1-.5*t), r0*.13*(1-.4*t), .7 if turns > 0 else -.7)
    return P
out = np.zeros((N, N, 3), np.uint8)
def put(p, x, y, w, h): out[y:y+h, x:x+w] = p.out(w, h)
AMB, DRK, LGT = (176, 112, 52), (58, 30, 18), (214, 164, 92)
# A: square panel, scrollwork round a disc
p = Pad(384, 384, lambda w, h: wood(w, h, AMB, 11, 'x'))
def ring4(fn): return lambda d: [fn(d, sx, sy) for sx in (-1, 1) for sy in (-1, 1)]
def scr(d, sx, sy):
    c = 192; f = lambda P: [(c+sx*x, c+sy*y) for x, y in P]
    for x, y, r0, a0, t in ((96, 92, 50, -2.6, 1.55), (150, 40, 24, 2.2, 1.3), (40, 150, 24, -.6, -1.3), (152, 152, 19, .8, 1.2)):
        n = 60; P = f([(x+(r0*(1-i/n)+3)*math.cos(a0+t*TAU*i/n), y+(r0*(1-i/n)+3)*math.sin(a0+t*TAU*i/n)) for i in range(n+1)]); d.line(sc(P), fill=255, width=int(5.2*K), joint='curve'); d.ellipse([P[-1][0]*K-7*K, P[-1][1]*K-7*K, P[-1][0]*K+7*K, P[-1][1]*K+7*K], fill=255)
        for j in range(7):
            i = int(n*(.05+.12*j)); q0, q1 = P[i], P[min(n, i+1)]; a = math.atan2(q1[1]-q0[1], q1[0]-q0[0]); s = -sx*sy*(1 if t > 0 else -1); leaf(d, *q0, a+s*.95, 27*(1-.10*j)*(r0/50)**.5, 6.0*(1-.08*j), s*.8)
    leaf(d, c+sx*22, c+sy*44, math.atan2(sy, sx*.35), 70, 8, sx*sy*.7); leaf(d, c+sx*44, c+sy*22, math.atan2(sy*.35, sx), 70, 8, -sx*sy*.7)
p.lay(ring4(scr), wood(384*K, 384*K, LGT, 31, 'y', .22)); p.lay(ring4(scr), DRK, 1.3, .22)
p.lay(lambda d: d.ellipse([146*K, 146*K, 238*K, 238*K], fill=255), DRK); p.lay(lambda d: d.ellipse([150*K, 150*K, 234*K, 234*K], fill=255), wood(384*K, 384*K, (196, 128, 60), 41, 'x'))
p.lay(lambda d: [leaf(d, 192, 192, i*TAU/12, 38, 6) for i in range(12)], LGT); p.lay(lambda d: d.ellipse([181*K, 181*K, 203*K, 203*K], fill=255), (120, 44, 26))
def frame(d, m, w, W=384, H=384): d.rectangle([m*K, m*K, (W-m)*K, (H-m)*K], outline=255, width=int(w*K))
p.lay(lambda d: frame(d, 3, 11), DRK); p.lay(lambda d: frame(d, 7, 3), LGT); p.lay(lambda d: frame(d, 20, 1.8), DRK); put(p, 0, 0, 384, 384)
# B: narrow upright panel, a candelabrum of leaves
p = Pad(128, 384, lambda w, h: wood(w, h, (168, 100, 46), 12, 'y'))
def cand(d):
    d.line(sc([(64, 40), (64, 344)]), fill=255, width=int(4*K))
    for y, s in ((330, 1.), (262, .95), (194, .9), (126, .85), (66, .6)):
        for e in (-1, 1):
            leaf(d, 64, y, math.pi/2*-1+e*.95, 46*s, 8*s, e*-1.1); spiral(d, 64+e*28*s, y-6*s, 12*s, 3, math.pi/2 if e > 0 else math.pi/2, -e*1.1, 3.4, 30)
        d.ellipse([(64-6)*K, (y-6)*K, (64+6)*K, (y+6)*K], fill=255)
p.lay(cand, wood(128*K, 384*K, LGT, 32, 'y', .2)); p.lay(lambda d: frame(d, 3, 9, 128, 384), DRK); p.lay(lambda d: frame(d, 6, 2.6, 128, 384), LGT); p.lay(lambda d: frame(d, 16, 1.6, 128, 384), DRK); put(p, 384, 0, 128, 384)
# C: star door
p = Pad(256, 304, lambda w, h: wood(w, h, (150, 66, 38), 13, 'x', .5)); lob = lambda k, n=220: [(128+k*(62+9*math.cos(4*t)+5.5*abs(math.sin(4*t)))*math.cos(t)*.92, 152+k*(84+9*math.cos(4*t)+5.5*abs(math.sin(4*t)))*math.sin(t)) for t in (TAU*i/n for i in range(n))]
p.lay(lambda d: [d.polygon(sc([(128+e*112, 152), (128+e*74, 116), (128+e*62, 152), (128+e*74, 188)]), fill=255) for e in (-1, 1)], DRK, 0, .55); p.lay(lambda d: [d.polygon(sc([(128+e*106, 152), (128+e*76, 123), (128+e*66, 152), (128+e*76, 181)]), fill=255) for e in (-1, 1)], wood(256*K, 304*K, (170, 82, 44), 19, 'y', .4))
p.lay(lambda d: d.polygon(sc(lob(1.08)), fill=255), (30, 14, 10)); p.lay(lambda d: d.polygon(sc(lob(1.0)), fill=255), (118, 50, 28)); p.lay(lambda d: d.polygon(sc(lob(.93)), fill=255), (34, 16, 11)); p.lay(lambda d: d.polygon(sc(lob(.87)), fill=255), wood(256*K, 304*K, (162, 72, 40), 23, 'y', .45))
def star(d):
    for i in range(8):
        a = TAU*i/8+TAU/16*0; l = 34 if i % 2 == 0 else 27; b = a+.0; c, s = math.cos(b), math.sin(b); w = 4.0; m = l*.36; d.polygon(sc([(128+3.2*c, 152+3.2*s), (128+m*c-w*s, 152+m*s+w*c), (128+l*c, 152+l*s), (128+m*c+w*s, 152+m*s-w*c)]), fill=255)
p.lay(star, (244, 234, 210)); p.lay(lambda d: frame(d, 2, 7, 256, 304), (40, 18, 12)); p.lay(lambda d: frame(d, 5, 1.8, 256, 304), (196, 120, 66)); p.lay(lambda d: frame(d, 14, 1.4, 256, 304), (52, 24, 15)); put(p, 512, 0, 256, 304)
# D: landscape in the niche: pale sky, water, brown trees on both sides
def land(w, h):
    y = np.linspace(0, 1, h)[:, None]; n = noise(w, h, 60*K, 26*K, 61)*.6+noise(w, h, 22*K, 10*K, 62)*.4; sky = np.array([196, 188, 150], np.float32)*(1-.28*y)[..., None]*(.80+.4*n)[..., None]; hill = .50+.05*np.sin(np.linspace(0, 7, w))+.04*noise(w, h, 30*K, h, 63)[0]; g = np.array([112, 108, 62], np.float32)*(.6+.8*noise(w, h, 9*K, 5*K, 64))[..., None]; m = np.clip((y-hill[None])*30, 0, 1)[..., None]; a = sky*(1-m)+g*m; q = np.clip(1-np.abs(y-.70)*14, 0, 1)*np.clip(1-np.abs(np.linspace(-1.2, 1.4, w))[None], 0, 1)**.4; return a*(1-q[..., None])+np.array([176, 178, 160], np.float32)*q[..., None]
p = Pad(256, 192, land)
def tree(x, y, h, s, dark=1.):
    p.lay(lambda d: d.line(sc([(x, y), (x+3*s, y-h*.5), (x-2*s, y-h)]), fill=255, width=int(4*K)), (52, 34, 20)); q = np.random.default_rng(int(x*7+h))
    for c in ((66, 56, 26), (104, 84, 36), (138, 112, 52)): p.lay(lambda d: [d.ellipse([(X-R)*K, (Y-R*.7)*K, (X+R)*K, (Y+R*.7)*K], fill=255) for X, Y, R in ((x+q.normal(0, h*.22), y-h+q.normal(0, h*.20), q.uniform(3, 8)) for _ in range(46))], c, .8, .85*dark)
tree(30, 170, 120, 1); tree(62, 160, 90, -1); tree(222, 172, 124, -1); tree(196, 158, 84, 1); tree(150, 118, 34, 1, .6); p.lay(lambda d: d.rectangle([0, 0, 256*K, 12*K], fill=255), (60, 40, 24), 8, .8); put(p, 768, 0, 256, 192)
# E: brown painted ceiling with clouds
p = Pad(256, 112, lambda w, h: np.array([118, 70, 40], np.float32)*(.35+1.1*(noise(w, h, 34*K, 14*K, 71)*.6+noise(w, h, 12*K, 6*K, 72)*.4))[..., None]); p.lay(lambda d: [d.ellipse([(x-R)*K, (y-R*.45)*K, (x+R)*K, (y+R*.45)*K], fill=255) for x, y, R in ((r.uniform(0, 256), r.uniform(20, 100), r.uniform(6, 20)) for _ in range(26))], (190, 140, 88), 3, .45); put(p, 768, 192, 256, 112)
# F: long frieze of tendrils with rosettes
p = Pad(1024, 96, lambda w, h: wood(w, h, (150, 88, 42), 14, 'x'))
def fr(d):
    for i in range(8):
        for e in (-1, 1):
            x = 64+128*i; spiral(d, x+e*34, 48, 22, 4, math.pi if e > 0 else 0, e*1.35*(1 if i % 2 else -1), 4.0, 46, 5); leaf(d, x, 48, -math.pi/2+e*.3, 26, 5, e*.6); leaf(d, x, 48, math.pi/2+e*.3, 26, 5, e*.6)
        d.ellipse([(x-9)*K, 39*K, (x+9)*K, 57*K], fill=255)
p.lay(fr, wood(1024*K, 96*K, LGT, 34, 'x', .2)); p.lay(lambda d: [d.rectangle([0, 2*K, 1024*K, 8*K], fill=255), d.rectangle([0, 88*K, 1024*K, 94*K], fill=255)], DRK); put(p, 0, 384, 1024, 96)
# G: faded photograph of a country house and trees
p = Pad(256, 192, lambda w, h: np.array([214, 200, 172], np.float32)*(.84+.22*noise(w, h, 30*K, 20*K, 81))[..., None]*(1-.18*np.linspace(0, 1, h)[:, None, None])); p.lay(lambda d: d.polygon(sc([(60, 128), (60, 84), (84, 62), (108, 84), (150, 84), (172, 60), (194, 84), (194, 128)]), fill=255), (150, 132, 104), .8); p.lay(lambda d: [d.rectangle([x*K, 94*K, (x+7)*K, 110*K], fill=255) for x in range(68, 190, 15)], (86, 72, 54), .5)
q = np.random.default_rng(9)
for c in ((96, 82, 60), (128, 110, 82)): p.lay(lambda d: [d.ellipse([(X-R)*K, (Y-R)*K, (X+R)*K, (Y+R)*K], fill=255) for X, Y, R in [(q.normal(30, 16), q.normal(92, 20), q.uniform(4, 11)) for _ in range(40)]+[(q.normal(226, 14), q.normal(86, 24), q.uniform(4, 11)) for _ in range(40)]], c, 1.2, .8)
p.lay(lambda d: d.rectangle([0, 128*K, 256*K, 192*K], fill=255), (168, 152, 122), 3, .8); put(p, 0, 480, 256, 192)
p = Pad(256, 192, lambda w, h: wood(w, h, (164, 98, 46), 15, 'x')); put(p, 256, 480, 256, 192)
# I: card back
p = Pad(128, 192, (150, 40, 34)); p.lay(lambda d: [d.line(sc([(x, 0), (x+192, 192)]), fill=255, width=2*K) for x in range(-192, 128, 12)]+[d.line(sc([(x, 192), (x+192, 0)]), fill=255, width=2*K) for x in range(-192, 128, 12)], (226, 206, 180)); p.lay(lambda d: frame(d, 0, 10, 128, 192), (240, 236, 226)); put(p, 512, 480, 128, 192)
Image.fromarray(out[:672]).save('src/art/oakinlay.webp', quality=92); print('ok')

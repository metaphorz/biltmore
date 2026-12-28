# ivory.py : ivory inlay on walnut and ebony for the writing desk of the Claude Room after int 145 -> src/art/ivory.webp ; then tools/art_add.py ivory
# sheet of 1536 x 1536: rows from the top: A long drawer 4:1 (0..1, .75..1) | B pedestal drawer 2.6:1 (0..1, .36..0.74) | C table top (0...8, 0..0.35) | D upright scroll for corner columns (.82.. .90, 0...35) | E stripes for the legs (.92..1, 0...35)
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
N, K = 1536, 2; M = N*K; r = np.random.default_rng(5); TAU = 2*math.pi
iv = Image.new('L', (M, M), 0); d = ImageDraw.Draw(iv); cut = Image.new('L', (M, M), 0); e = ImageDraw.Draw(cut) # ivory, engraved lines
def lens(t, a=.7): return math.sin(math.pi*min(1, max(0, t))**a)**.8
def cat(P, n=12):
    q = [P[0]]+list(P)+[P[-1]]; o = []
    for i in range(1, len(q)-2):
        a, b, c, f = (np.array(k, float) for k in q[i-1:i+3])
        for t in np.arange(n)/n: o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-f)*t*t+(3*b-a-3*c+f)*t**3)))
    return o+[tuple(q[-2])]
def band(C, w, dr=d):
    L, R = [], []; n = len(C)
    for i in range(n): a, b = C[max(0, i-1)], C[min(n-1, i+1)]; th = math.atan2(b[1]-a[1], b[0]-a[0]); q = w(i/(n-1))/2; L.append((C[i][0]-q*math.sin(th), C[i][1]+q*math.cos(th))); R.append((C[i][0]+q*math.sin(th), C[i][1]-q*math.cos(th)))
    dr.polygon(L+R[::-1], fill=255)
def leaf(x, y, a, l, w, bend=.5):
    C = [(x+l*t*math.cos(a+bend*t), y+l*t*math.sin(a+bend*t)) for t in np.linspace(0, 1, 14)]; band(C, lambda t: w*lens(t)); band(C[2:12], lambda t: max(2.2, w*.07), e)
def flower(x, y, R, n, a0=0):
    for i in range(n): a = a0+TAU*i/n; C = [(x+R*t*math.cos(a), y+R*t*math.sin(a)) for t in np.linspace(.12, 1, 12)]; band(C, lambda t: R*TAU/n*.98*math.sin(math.pi*min(1, .12+.86*t))**.6*(.35+.65*t)); band(C[2:9], lambda t: max(2.2, R*.04), e)
    d.ellipse([x-R*.26, y-R*.26, x+R*.26, y+R*.26], fill=255); e.ellipse([x-R*.17, y-R*.17, x+R*.17, y+R*.17], fill=255)
def spiral(x, y, R, a0, turn, w, leaves=5, s=1, bud=1):
    C = [(x+R*(1-.80*t)*math.cos(a0+turn*t), y+R*(1-.80*t)*math.sin(a0+turn*t)) for t in np.linspace(0, 1, 40)]; band(C, lambda t: w*(1-.45*t)); g = 1 if turn > 0 else -1
    for i in range(leaves):
        j = 3+int(i*30/leaves); a = math.atan2(C[j+1][1]-C[j][1], C[j+1][0]-C[j][0]); leaf(*C[j], a-g*.95, R*(.52-.05*i), R*.24, g*.7)
        if i < leaves-1: leaf(*C[j+2], a+g*1.0, R*(.26-.02*i), R*.13, -g*.5)
    if bud: flower(*C[-1], R*.30, 6, a0)
def frame(x0, y0, x1, y1, w=9, gap=0):
    for q in ((x0, y0, x1, y0+w), (x0, y1-w, x1, y1), (x0, y0, x0+w, y1), (x1-w, y0, x1, y1)): d.rectangle(q, fill=255)
def drawer(x0, y0, x1, y1): # flower in the middle, two scrolls to each side, small buds between
    frame(x0+22, y0+22, x1-22, y1-22); cx, cy, h, w = (x0+x1)/2, (y0+y1)/2, y1-y0, x1-x0; R = h*.21; flower(cx, cy, h*.17, 8, .2)
    for s in (1, -1):
        k = max(2, int(round(w/h*.72))); st = (w*.5-h*.30)/k
        Rr = min(R, st*.50); W0 = [(cx+s*h*.14, cy)]
        for i in range(k): x = cx+s*(h*.30+st*(i+.5)); up = 1 if i % 2 else -1; W0 += [(x-s*Rr, cy+up*h*.03), (x, cy+up*Rr*1.45)]
        W0 += [(cx+s*(h*.30+st*k-h*.05), cy)]; Cc = cat(W0); band(Cc, lambda t: h*.024); [leaf(*Cc[j], math.atan2(Cc[j+1][1]-Cc[j][1], Cc[j+1][0]-Cc[j][0])+g*.9, h*.12, h*.045, -g*.6) for q, j in enumerate(range(10, len(Cc)-8, 7)) for g in ((1, -1)[q % 2],)]
        for i in range(k):
            x = cx+s*(h*.30+st*(i+.5)); up = 1 if i % 2 else -1; spiral(x, cy+up*h*.03, min(R, st*.50), (math.pi if s > 0 else 0), s*up*5.0, h*.030, 4)
            if i == k-1: continue
            leaf(x+s*st*.40, cy-up*h*.25, s*.3+(0 if s > 0 else math.pi), h*.14, h*.05, .5); leaf(x-s*st*.30, cy+up*h*.30, s*.3+(0 if s > 0 else math.pi), h*.15, h*.05, -.5)
        leaf(cx+s*h*.16, cy-h*.20, -math.pi/2+s*.8, h*.17, h*.07, s*.6); leaf(cx+s*h*.16, cy+h*.20, math.pi/2-s*.8, h*.17, h*.07, -s*.6)
drawer(0, 0, M, M//4); drawer(0, int(M*.26), M, int(M*.64))
x0, y0, x1, y1 = 0, int(M*.65), int(M*.80), M; frame(x0+20, y0+20, x1-20, y1-20); frame(x0+60, y0+60, x1-60, y1-60, 5); cx, cy = (x0+x1)/2, (y0+y1)/2; flower(cx, cy, 130, 10, 0)
for sx in (1, -1):
    for sy in (1, -1):
        spiral(cx+sx*300, cy+sy*170, 150, math.pi if sx > 0 else 0, sx*sy*5.2, 17, 5); spiral(cx+sx*690, cy+sy*200, 165, math.pi if sx > 0 else 0, -sx*sy*5.2, 17, 5); spiral(cx+sx*1010, cy+sy*250, 120, math.pi if sx > 0 else 0, sx*sy*5.0, 14, 4)
for sx in (1, -1): flower(cx+sx*500, cy, 70, 7, .3); flower(cx+sx*930, cy, 76, 7, .1)
xa, xb = int(M*.82), int(M*.90); L = [((xa+xb)/2+(xb-xa)*.20*math.sin(y/M*70), y) for y in np.linspace(M*.66, M*.995, 160)]; band(L, lambda t: 13)
for i in range(6, 154, 10): s = 1 if (i//10) % 2 else -1; leaf(*L[i], math.pi/2-s*.9, 78, 30, s*.8); leaf(*L[i+4], math.pi/2+s*1.1, 48, 20, -s*.6)
for i in range(5): x = int(M*(.925+.0165*i)); d.rectangle([x, int(M*.655), x+16, int(M*.995)], fill=255)
A = lambda im: np.asarray(im.resize((N, N), Image.BOX), np.float32)/255
m, g = A(iv), A(cut)*A(iv); y, x = np.mgrid[0:N, 0:N].astype(np.float32); s = y+5*np.sin(x/210)+3*np.sin(x/83+1); v = np.zeros((N, N), np.float32)
for p, q in ((30, .8), (11, .7), (4.2, .5), (1.7, .4)): n = int(N/p)+9; c = r.normal(0, 1, n+2); u = np.clip(s/p+3, 0, n-2); i = u.astype(int); v += q*(c[i]*(1-(u-i))+c[i+1]*(u-i))
wood = np.array([74, 38, 24], np.float32)*(1+.14*v[..., None]); black = np.array([26, 20, 17], np.float32)*(1+.10*v[..., None]); k = np.zeros((N, N, 1), np.float32); k[:int(N*.64)] = 1; ground = wood*k+black*(1-k)
blot = np.asarray(Image.fromarray((r.random((40, 40))*255).astype(np.uint8)).resize((N, N), Image.BICUBIC), np.float32)/255
col = np.array([232, 220, 192], np.float32)*(.90+.12*blot[..., None]); a = ground*(1-m[..., None])+col*m[..., None]; a = a*(1-.62*g[..., None]); hal = np.asarray(iv.resize((N, N), Image.BOX).filter(ImageFilter.GaussianBlur(1.6)), np.float32)/255; a *= (1-.30*np.clip(hal-m, 0, 1))[..., None]
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save('src/art/ivory.webp', quality=88)

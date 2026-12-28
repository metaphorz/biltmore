# marq.py : veneer pictures for the bed of the Louis XV Room (after int 283): kingwood in quarters with the grain running slantwise, a sunburst in a scalloped field, dark leafy scrolls let in around it.
# usage: marq.py  -> src/art/bed_foot.webp, bed_head.webp ; then tools/art_add.py bed_foot bed_head
import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
OUT, S = 'src/art', 2
rng = np.random.default_rng(11)
def grain(w, h, ang, seed, k=1.0): # stripes along direction ang (degrees), value about 0 with spread 1
    r = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w].astype(np.float32); a = math.radians(ang); s = -x*math.sin(a)+y*math.cos(a); t = x*math.cos(a)+y*math.sin(a)
    s = s+6*np.sin(t/170+r.uniform(0, 6))+3*np.sin(t/61+s/90); o = np.zeros((h, w), np.float32)
    for p, q in ((46, .8), (17, .7), (6.2, .55), (2.3, .5)): # widths of the stripes in pixels
        n = int((abs(w)+abs(h))*2/p)+8; v = np.convolve(r.normal(0, 1, n+2), [.25, .5, .25], 'valid'); u = (s/p+n/2) % (n-1); i = u.astype(int); f = u-i; o += q*(v[i]*(1-f)+v[np.minimum(i+1, n-1)]*f)
    pores = np.random.default_rng(seed+5).random((h//2+1, w//2+1)); return o*k/1.1
def tone(c, g, amp=.17): c = np.array(c, np.float32); return np.clip(c*(1+amp*g[..., None]*np.array([.8, 1.0, 1.15], np.float32)), 0, 255)
class Pic:
    def __init__(s, w, h): s.w, s.h = w, h; s.a = np.zeros((h, w, 3), np.float32)
    def mask(s, P): m = Image.new('L', (s.w*S, s.h*S), 0); ImageDraw.Draw(m).polygon([(x*S, y*S) for x, y in P], fill=255); return np.asarray(m.resize((s.w, s.h), Image.LANCZOS), np.float32)/255
    def put(s, m, c): s.a = s.a*(1-m[..., None])+c*m[..., None]
    def seam(s, P, w=1.2, v=.55): m = Image.new('L', (s.w*S, s.h*S), 0); ImageDraw.Draw(m).line([(x*S, y*S) for x, y in P], fill=255, width=int(w*S)); s.a *= 1-(1-v)*(np.asarray(m.resize((s.w, s.h), Image.LANCZOS), np.float32)/255)[..., None]
def cat(P, n=14, closed=False):
    q = [P[-1]]+list(P)+[P[0], P[1]] if closed else [P[0]]+list(P)+[P[-1]]; o = []
    for i in range(1, len(q)-2):
        a, b, c, d = (np.array(k, float) for k in q[i-1:i+3])
        for t in np.arange(n)/n: o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return o+([] if closed else [tuple(q[-2])])
class Ink: # the dark inlay: scrolls with small acanthus leaves
    def __init__(s, w, h): s.w, s.h = w, h; s.im = Image.new('L', (w*S, h*S), 0); s.d = ImageDraw.Draw(s.im)
    def poly(s, P): s.d.polygon([(x*S, y*S) for x, y in P], fill=255)
    def leaf(s, x, y, a, l, w): P = [(0, -.12), (.18, -.55), (.30, -.42), (.46, -.95), (.55, -.5), (.75, -.62), (.80, -.25), (1, .1), (.78, .18), (.55, .30), (.3, .3), (0, .14)]; c, z = math.cos(a), math.sin(a); s.poly([(x+u*l*c-v*w*z, y+u*l*z+v*w*c) for u, v in P])
    def vine(s, P, w=7, step=30, l=26, side=0, curl=0): # w thickest in the middle
        w *= 1.35; step *= 1.4
        C = cat(P); n = len(C); d = 0; k = 0; L = []; R = []
        for i in range(n):
            a, b = C[max(0, i-1)], C[min(n-1, i+1)]; th = math.atan2(b[1]-a[1], b[0]-a[0]); q = w*(.35+.65*math.sin(math.pi*min(1, max(0, i/(n-1)*.92+.04))))/2; L.append((C[i][0]-q*math.sin(th), C[i][1]+q*math.cos(th))); R.append((C[i][0]+q*math.sin(th), C[i][1]-q*math.cos(th)))
            if i: d += math.dist(C[i], C[i-1])
            if d > step and i < n-4: d = 0; k += 1; m = side or (1 if k % 2 else -1); z = l*1.75*(.7+.5*((k*7) % 5)/5); s.leaf(*C[i], th+m*.62, z, z*.40*m); (k % 2 == 0) and s.leaf(*C[i], th-m*.9, z*.55, -z*.24*m)
        s.poly(L+R[::-1]); e = C[-1]; s.d.ellipse([(e[0]-w*.75)*S, (e[1]-w*.75)*S, (e[0]+w*.75)*S, (e[1]+w*.75)*S], fill=255)
    def get(s): return np.asarray(s.im.resize((s.w, s.h), Image.LANCZOS), np.float32)/255
def spiral(x, y, r, a0, turn, n=26, k=.25): return [(x+r*(1-(1-k)*t)*math.cos(a0+turn*2*math.pi*t), y+r*(1-(1-k)*t)*math.sin(a0+turn*2*math.pi*t)) for t in np.linspace(0, 1, n)]
def sunburst(p, cx, cy, P, n, seed): # wedges of light and dark wood, grain running from the middle
    r = np.random.default_rng(seed); y, x = np.mgrid[0:p.h, 0:p.w].astype(np.float32); th = np.arctan2(y-cy, x-cx); rr = np.hypot(x-cx, y-cy); e = np.sort((np.arange(n)+r.uniform(-.28, .28, n))/n)*2*math.pi-math.pi; i = np.searchsorted(e, th) % n
    T = np.array([(214, 142, 78), (150, 78, 38), (188, 112, 58), (120, 58, 28), (226, 160, 96), (166, 90, 46)], np.float32); c = T[np.where(np.arange(n) % 2 == 0, r.choice([0, 2, 4], n), r.choice([1, 3, 5], n))][i]
    f = np.interp((th*420) % 2600, np.arange(2601), np.convolve(r.normal(0, 1, 2603), [.25, .5, .25], 'valid')); c = c*(1+.10*f[..., None]); ed = np.min(np.abs((th[..., None]-e+math.pi) % (2*math.pi)-math.pi), -1)*rr; c = c*(1-.35*np.exp(-(ed/1.1)**2))[..., None]
    m = p.mask(P); p.put(m, c); d = p.mask([(cx+13*math.cos(t), cy+13*math.sin(t)) for t in np.linspace(0, 6.283, 30)]); p.put(d, np.array((232, 178, 112), np.float32)); p.seam(P+P[:2], 3.4, .32)
def scall(cx, cy, V, b=.16): # outline of arcs between the points V
    o = []
    for i in range(len(V)):
        a, c = np.array(V[i], float), np.array(V[(i+1) % len(V)], float); m = (a+c)/2; n = np.array([c[1]-a[1], a[0]-c[0]]); q = m+n*b if np.dot(n, m) > 0 else m-n*b
        for t in np.arange(12)/12: z = (1-t)**2*a+2*t*(1-t)*(2*q-m)+t*t*c; o.append((cx+z[0], cy+z[1]))
    return o
INK = np.array((52, 26, 15), np.float32)
def finish(p, ink, name):
    m = ink.get(); p.put(m, INK*(1+.10*grain(p.w, p.h, 30, 77)[..., None])); y, x = np.mgrid[0:p.h, 0:p.w].astype(np.float32); po = np.random.default_rng(3).random((p.h, p.w)); po = np.asarray(Image.fromarray((po*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)), np.float32)/255
    a = p.a*(1-.16*np.clip((po-.60)/.12, 0, 1))[..., None]; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f'{OUT}/{name}.webp', quality=90, method=6); print(name, p.w, p.h, a.reshape(-1, 3).mean(0).round())
def foot(w=1600, h=800):
    p = Pic(w, h); cx, cy = w/2, h*.47
    for x0, x1, y0, y1, a, c, sd in ((0, cx, 0, cy, -38, (176, 100, 52), 1), (cx, w, 0, cy, 38, (132, 66, 34), 2), (0, cx, cy, h, 38, (126, 62, 32), 3), (cx, w, cy, h, -38, (186, 110, 58), 4)):
        x0, x1, y0, y1 = map(int, (x0, x1, y0, y1)); p.a[y0:y1, x0:x1] = tone(c, grain(w, h, a, sd)[y0:y1, x0:x1])
    p.seam([(cx, 0), (cx, h)], 1.4); p.seam([(0, cy), (w, cy)], 1.4)
    P = scall(cx, cy, [(-150, -205), (-60, -178), (18, -196), (112, -172), (196, -120), (214, -40), (176, 34), (150, 104), (70, 178), (4, 232), (-74, 214), (-136, 146), (-196, 70), (-214, -30), (-206, -128)]); sunburst(p, cx, cy, P, 46, 5)
    k = Ink(w, h)
    for s in (1, -1):
        X = lambda u, v: (cx+s*u, cy+v)
        k.vine([X(10, 250), X(90, 232), X(165, 160), X(232, 60), X(250, -30), X(232, -110), X(190, -168)], 8, 34, 26, 0); k.vine([X(-6, -205), X(70, -232), X(150, -215), X(226, -180), X(268, -120), X(272, -60)], 7, 32, 24, 0)
        k.vine([X(20, 262), X(150, 300), X(280, 282), X(400, 236), X(520, 232), X(620, 226), X(676, 190), X(700, 130)], 7, 40, 26, 0); k.vine([X(150, -222), X(250, -282), X(380, -262), X(480, -286), X(590, -300), X(672, -272), X(706, -200), X(712, -110), X(700, -20), X(712, 60), X(700, 130)], 7, 42, 26, 0)
        for a, b, r, t0, t in ((632, -214, 44, 1.2, 1.2), (596, -176, 30, 4.2, -1.1), (640, 150, 40, -1.0, -1.2), (600, 118, 28, 2.4, 1.1), (660, -160, 24, .4, 1.1)): k.vine([X(a+u, b+v) for u, v in spiral(0, 0, r, t0, t)], 6, 24, 17, 0)
        k.vine([X(268, -60), X(300, 10), X(288, 90), X(320, 150), X(300, 210)], 6, 30, 22, 0)
    finish(p, k, 'bed_foot')
def head(w=1660, h=1320): # upper half: sunburst and scrolls; below a darker inset field with an arched top
    p = Pic(w, h); cx, cy = w/2, 312
    for x0, x1, y0, y1, a, c, sd in ((0, cx, 0, cy, -36, (150, 78, 42), 21), (cx, w, 0, cy, 36, (124, 62, 33), 22), (0, cx, cy, h, 36, (118, 56, 30), 23), (cx, w, cy, h, -36, (142, 74, 40), 24)):
        x0, x1, y0, y1 = map(int, (x0, x1, y0, y1)); p.a[y0:y1, x0:x1] = tone(c, grain(w, h, a, sd)[y0:y1, x0:x1])
    p.seam([(cx, 0), (cx, h)], 1.4); p.seam([(0, cy), (w, cy)], 1.4)
    Q = [(130, h), (130, 760), (150, 660), (230, 610), (360, 612), (500, 640), (620, 600), (740, 560), (cx, 552)]; Q = cat(Q, 10); Q = Q+[(w-x, y) for x, y in Q[::-1]]
    for a, sd, sg in ((40, 31, 0), (-40, 32, 1)): g = tone((86, 40, 24), grain(w, h, a, sd)); m = p.mask(Q); m[:, :int(cx)] *= 1-sg; m[:, int(cx):] *= sg; p.put(m, g)
    p.seam(Q, 3.2, .35); P = scall(cx, cy, [(-190, -186), (-96, -168), (0, -196), (96, -168), (190, -186), (250, -110), (232, -20), (270, 60), (196, 140), (84, 146), (0, 190), (-84, 146), (-196, 140), (-270, 60), (-232, -20), (-250, -110)]); sunburst(p, cx, cy, P, 52, 6)
    k = Ink(w, h)
    for s in (1, -1):
        X = lambda u, v: (cx+s*u, cy+v)
        k.vine([X(0, 206), X(90, 180), X(200, 172), X(284, 110), X(296, 30), X(262, -40), X(280, -120), X(230, -190)], 8, 34, 26, 0); k.vine([X(0, -216), X(110, -196), X(210, -214), X(290, -170)], 7, 32, 24, 0); k.vine([X(200, 180), X(320, 200), X(430, 150), X(560, 160), X(680, 130), X(738, 70)], 7, 40, 26, 0)
        k.vine([X(290, -170), X(400, -190), X(520, -160), X(640, -176), X(730, -130), X(752, -40), X(738, 70)], 7, 40, 26, 0)
        for a, b, r, t0, t in ((660, -90, 46, 1.2, 1.2), (612, -50, 32, 4.2, -1.1), (690, -30, 26, .4, 1.1)): k.vine([X(a+u, b+v) for u, v in spiral(0, 0, r, t0, t)], 6, 24, 17, 0)
    finish(p, k, 'bed_head')
foot(); head()

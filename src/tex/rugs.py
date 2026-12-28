# rugs.py : oriental carpets drawn with code. each design is drawn as one quarter, mirrored, woven into knots. usage: rugs.py [name ...]
import sys, math, os, random
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
OUT = os.environ.get('RUGOUT', 'src/art')
K, KN = float(os.environ.get('RUGK', 1)), float(os.environ.get('RUGN', 1))  # for the film: K times as many points and KN times as many knots each way (tools/film/rugs_film.py)
SS = max(2, math.ceil(2*K))  # drawing scale
RED, WINE, NAVY, BLUE, SKY, IVORY, CREAM, GOLD, RUST, ROSE, GREEN, SAGE, BROWN, BLACK, TERRA = [(142,34,30),(92,20,26),(24,32,62),(44,70,112),(122,150,172),(226,212,180),(236,226,200),(196,150,72),(168,74,38),(196,112,104),(58,84,62),(128,140,104),(82,50,34),(26,22,24),(178,90,52)]
def rot(p, a, o): c, s = math.cos(a), math.sin(a); return [(o[0]+x*c-y*s, o[1]+x*s+y*c) for x, y in p]
class Q:  # quarter: origin is the rug's outer corner (0,0); centre at (w,h)
    def __init__(s, w, h, bg): s.w, s.h = w, h; s.im = Image.new('RGB', (w*SS, h*SS), bg); s.d = ImageDraw.Draw(s.im)
    def P(s, pts, c): s.d.polygon([(x*SS, y*SS) for x, y in pts], fill=c)
    def E(s, x, y, rx, ry, c): s.d.ellipse([(x-rx)*SS, (y-ry)*SS, (x+rx)*SS, (y+ry)*SS], fill=c)
    def L(s, pts, c, w): s.d.line([(x*SS, y*SS) for x, y in pts], fill=c, width=max(1, int(w*SS)), joint='curve')
    def R(s, x0, y0, x1, y1, c): s.d.rectangle([x0*SS, y0*SS, x1*SS, y1*SS], fill=c)
def petals(q, x, y, r, n, c, a0=0, k=.42, ln=1.0):
    for i in range(n):
        a = a0 + 2*math.pi*i/n; q.P(rot([(0,0),(r*.45*ln,-r*k*.7),(r*.8*ln,-r*k*.62),(r*ln,0),(r*.8*ln,r*k*.62),(r*.45*ln,r*k*.7)], a, (x,y)), c)
def rosette(q, x, y, r, C, n=8):
    q.E(x, y, r*1.08, r*1.08, C[3] if len(C) > 3 else BLACK); petals(q, x, y, r, n, C[0]); petals(q, x, y, r*.66, n, C[1], math.pi/n); q.E(x, y, r*.26, r*.26, C[2])
def palmette(q, x, y, r, a, C):
    O = BLACK if len(C) < 4 else C[3]
    for k, c in ((1.1, O), (1.0, C[0])):
        f = [(-r*.55*k, 0)]
        for i in range(9):
            t = -1.25 + 2.5*i/8; rr = r*k*(1.0 - .18*abs(t)); f += [(rr*math.cos(t-.09)*.98, rr*math.sin(t-.09)), (rr*math.cos(t)*1.12, rr*math.sin(t)*1.1), (rr*math.cos(t+.09)*.98, rr*math.sin(t+.09))]
        q.P(rot(f, a, (x, y)), c)
    q.P(rot([(-r*.35,0),(r*.1,-r*.45),(r*.62,0),(r*.1,r*.45)], a, (x,y)), C[1]); q.P(rot([(-r*.1,0),(r*.12,-r*.2),(r*.4,0),(r*.12,r*.2)], a, (x,y)), C[2])
def leaf(q, x, y, l, a, c, k=.3): q.P(rot([(0,0),(l*.3,-l*k),(l*.7,-l*k*.8),(l,0),(l*.7,l*k*.35),(l*.3,l*k*.3)], a, (x,y)), c)
def boteh(q, x, y, s, a, C, m=1):
    def shp(k): return [(m*X*k*s, Y*k*s) for X, Y in [(0,.62),(-.34,.5),(-.46,.2),(-.4,-.12),(-.18,-.42),(.1,-.66),(.4,-.72),(.42,-.52),(.2,-.46),(.2,-.24),(.4,.08),(.42,.34),(.28,.54)]]
    q.P(rot(shp(1.12), a, (x,y)), C[3]); q.P(rot(shp(1), a, (x,y)), C[0]); q.P(rot([(X*.62-.02*s*m, Y*.62+.08*s) for X, Y in shp(1)], a, (x,y)), C[1]); q.E(*rot([(0,.12*s)], a, (x,y))[0], .11*s, .13*s, C[2])
def curve(pts, n=26):  # Catmull-Rom
    P = [pts[0]]+list(pts)+[pts[-1]]; o = []
    for i in range(1, len(P)-2):
        for k in range(n):
            t = k/n; a, b, c, d = P[i-1], P[i], P[i+1], P[i+2]; o.append(tuple(.5*((2*b[j])+(-a[j]+c[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(-a[j]+3*b[j]-3*c[j]+d[j])*t**3) for j in (0,1)))
    return o+[P[-2]]
def vine(q, pts, c, w, leaves=None, step=16, ln=11, flowers=None, R=None):
    C = curve(pts); q.L(C, c, w); d = 0; k = 0
    for i in range(1, len(C)):
        d += math.dist(C[i], C[i-1])
        if d > step:
            d = 0; k += 1; a = math.atan2(C[i][1]-C[i-1][1], C[i][0]-C[i-1][0]); s = 1 if k % 2 else -1
            if leaves: leaf(q, *C[i], ln, a+s*.9, leaves[k % len(leaves)], .3*s)
            if flowers and k % 3 == 0: f = flowers[(k//3) % len(flowers)]; x, y = C[i][0]-s*ln*.8*math.sin(a), C[i][1]+s*ln*.8*math.cos(a); rosette(q, x, y, ln*.62, f, 6)
def frame(q, a, b, c):  # band between insets a and b along the two outer arms
    q.R(a, a, q.w, b, c); q.R(a, a, b, q.h, c)
def along(q, mid, pitch, fn, corner=None):
    # motifs along the band centre line, symmetric about the rug's axes; fn(x,y,angle,i): angle 0 on the short (top) arm, 90 deg on the long arm
    for (L, hor) in ((q.w, 1), (q.h, 0)):
        n = max(1, round((L-mid-pitch*.45)/pitch)); p = (L-mid)/(n+.0)
        for i in range(n):
            t = L - p*i; fn(*((t, mid) if hor else (mid, t)), 0 if hor else -math.pi/2, i)
    if corner: corner(mid, mid)
def lines(q, spec):
    for a, b, c in spec: frame(q, a, b, c)
def checks(q, a, b, c1, c2, p):
    frame(q, a, b, c1); n = int(q.w/p)+1
    for i in range(n+int(q.h/p)):
        if q.w-i*p > a and i % 2 == 0: q.R(max(a, q.w-(i+1)*p), a, q.w-i*p, b, c2)
        if q.h-i*p > a and i % 2 == 0: q.R(a, max(a, q.h-(i+1)*p), b, q.h-i*p, c2)
def step_poly(cx, cy, rx, ry, n, w=1.0):  # quarter-visible stepped diamond
    p = []
    for i in range(n): p += [(cx-rx+rx*i/n, cy-ry*i/n*w), (cx-rx+rx*i/n, cy-ry*(i+1)/n*w)]
    return [(cx-rx, cy)]+p+[(cx, cy-ry*w), (cx, cy)]
def weave(q, name, kx, ky, seed=1, abrash=.05, fringe=(214,198,168), fr=.022, wear=.15, plain=False, mute=.26, gap=.38, full=False):
    w, h = round(q.w*K), round(q.h*K); kx, ky = round(kx*KN), round(ky*KN); im = q.im.resize((w, h), Image.LANCZOS); a = np.asarray(im).astype(np.float32)
    if not full: a = np.concatenate([a, a[:, ::-1]], 1); a = np.concatenate([a, a[::-1]], 0)
    H, W = a.shape[:2]
    rs = np.random.RandomState(seed); sm = np.asarray(Image.fromarray(a.astype(np.uint8)).resize((kx, ky), Image.BOX)).astype(np.float32)
    if KN > 1 and name != 'paisl': # close to the camera: every knot has the colour of one thread, taken from a point close by, so that outlines are a little uneven
        r2 = np.random.RandomState(seed+99); yy, xx = np.mgrid[0:ky, 0:kx]; sy = np.clip((yy+.5+r2.normal(0, .34, yy.shape))*H/ky, 0, H-1).astype(int); sx = np.clip((xx+.5+r2.normal(0, .34, xx.shape))*W/kx, 0, W-1).astype(int); sm = sm*.25+a[sy, sx]*.75
    n = rs.normal(0, 1, (ky, kx, 1)); band = np.repeat(np.interp(np.arange(ky), np.linspace(0, ky, max(6, round(ky/26/KN))), rs.normal(0, 1, max(6, round(ky/26/KN))))[:, None, None], kx, 1); lo = np.asarray(Image.fromarray(rs.normal(0, 1, (9, 7)).astype(np.float32)).resize((kx, ky), Image.BICUBIC))[:, :, None]
    sm = sm*(1+.055*n+abrash*band+.05*lo); g = sm.mean(2, keepdims=True); sm = sm*(1-wear)+ (g*.6+70)*wear
    if mute: g = sm.mean(2, keepdims=True); sm = g+(sm-g)*(1-mute); sm = sm*np.array([1.0, .985, .93], np.float32)  # dyes mellowed by a century of light
    b = np.asarray(Image.fromarray(np.clip(sm, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; b *= (1 - .10*(np.abs(np.sin(math.pi*yy*ky/H))**2 < .25) - .05*(np.abs(np.sin(math.pi*xx*kx/W))**2 < .2))[..., None]
    f = int(H*fr)
    if f:
        t = np.zeros((f, W, 3), np.float32); cols = W//5; ph = rs.uniform(0, 1, cols); amp = rs.uniform(.6, 1, cols); base = np.array(fringe, np.float32)
        c = (np.arange(W)*cols//W); u = (np.arange(W)*cols/W) % 1
        for y in range(f): s = np.clip(1-np.abs(u-.5-.18*np.sin(ph[c]*9+y*.12/K))*2.6, 0, 1); t[y] = base*(gap+(1-gap)*s*amp[c])[:, None]
        b[:f] = t[::-1]; b[-f:] = t
    im = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)); im.save(f'{OUT}/rug_{name}.webp', quality=78, method=5); print(name, im.size, os.path.getsize(f'{OUT}/rug_{name}.webp')//1024, 'KB', flush=True)
D = {}
def design(f): D[f.__name__] = f; return f
def main_border(q, a, b, bg, C1, C2, vinec, pitch, lf):
    frame(q, a, b, bg); m = (a+b)/2; r = (b-a)*.36
    for L, hor in ((q.w, 1), (q.h, 0)):
        n = max(1, round((L-m)/pitch)); p = (L-m)/n; pts = [(L-p*i*.5, m+(r*.72 if i % 2 else -r*.72)) for i in range(2*n+1)]; pts = [(x, y) if hor else (y, x) for x, y in pts]; vine(q, pts, vinec, r*.13, lf, p*.12, r*.62)
    along(q, m, pitch, lambda x, y, a, i: palmette(q, x, y, r, a+(math.pi/2 if i % 2 else -math.pi/2), C1) if i % 2 == 0 else rosette(q, x, y, r*.82, C2, 8), lambda x, y: rosette(q, x, y, r*.95, C2, 8))
def guard(q, a, b, bg, c1, c2):
    frame(q, a, b, bg); m = (a+b)/2; r = (b-a)*.34; along(q, m, r*5, lambda x, y, an, i: (rosette(q, x, y, r, (c1, c2, IVORY, bg), 5)), lambda x, y: q.E(x, y, r, r, c1))
    for L, hor in ((q.w, 1), (q.h, 0)):
        n = max(1, round((L-m-r*2.2)/(r*5))); p = (L-m)/n
        for i in range(n): t = L-p*(i+.5); X, Y = (t, m) if hor else (m, t); an = 0 if hor else math.pi/2; leaf(q, X, Y, r*1.5, an, c2); leaf(q, X, Y, r*1.5, an+math.pi, c2)
@design
def heriz():
    q = Q(400, 560, RED); lines(q, [(0,9,NAVY)]); guard(q, 9, 25, IVORY, RED, BLUE); main_border(q, 28, 78, NAVY, (RUST, IVORY, NAVY, SKY), (IVORY, RED, GOLD, RUST), SAGE, 74, (SKY, RUST, GOLD)); lines(q, [(25,28,BLACK),(78,81,BLACK)]); guard(q, 81, 96, IVORY, RUST, NAVY); lines(q, [(96,99,BLACK)])
    q.P([(99,99),(250,99),(238,130),(212,142),(204,170),(170,178),(164,214),(136,222),(132,268),(99,282)], IVORY); q.L([(250,99),(238,130),(212,142),(204,170),(170,178),(164,214),(136,222),(132,268),(99,282)], BLACK, 3)
    vine(q, [(108,262),(118,206),(152,190),(150,152),(196,146),(236,112)], NAVY, 2.5, (RUST, BLUE, SAGE), 17, 13); palmette(q, 132, 132, 24, math.pi*.25, (RUST, SKY, NAVY)); rosette(q, 186, 122, 12, (BLUE, IVORY, RUST)); rosette(q, 119, 190, 12, (BLUE, IVORY, RUST))
    c = (400, 560); big = [(400,250),(378,266),(372,300),(336,308),(328,346),(286,352),(280,396),(236,404),(230,452),(196,462),(190,520),(176,560)]
    for k, col in ((1.05, BLACK), (1.03, IVORY), (.985, NAVY)): q.P([(c[0]+(x-c[0])*k, c[1]+(y-c[1])*k) for x, y in big]+[c], col)
    vine(q, [(214,548),(236,486),(282,470),(300,410),(352,384),(372,318),(396,286)], SKY, 3, (RUST, GOLD, SAGE), 17, 15)
    for k, col in ((.62, BLACK), (.60, IVORY), (.57, RUST)): q.P([(c[0]+(x-c[0])*k, c[1]+(y-c[1])*k) for x, y in big]+[c], col)
    vine(q, [(292,556),(306,512),(338,500),(356,456),(392,430)], NAVY, 3, (IVORY, NAVY, GOLD), 15, 12)
    for k, col in ((.29, BLACK), (.275, SKY)): q.P([(c[0]+(x-c[0])*k, c[1]+(y-c[1])*k) for x, y in big]+[c], col)
    rosette(q, 400, 560, 34, (IVORY, RED, NAVY)); palmette(q, 400, 214, 26, -math.pi/2, (NAVY, IVORY, RUST)); palmette(q, 400, 158, 17, math.pi/2, (IVORY, BLUE, RUST)); palmette(q, 152, 560, 20, math.pi, (NAVY, SKY, RUST))
    vine(q, [(392,232),(330,226),(300,262),(258,270),(248,318),(206,334),(196,388),(160,420),(156,500)], NAVY, 3, (SAGE, SKY, IVORY), 18, 15, [(IVORY, BLUE, GOLD), (SKY, IVORY, NAVY)]); vine(q, [(392,176),(330,184),(286,212),(262,180),(268,124)], NAVY, 2.5, (IVORY, SKY, GOLD), 18, 13)
    for p, r in (((236,226),17),((190,290),17),((150,342),14),((320,140),14)): rosette(q, *p, r, (IVORY, BLUE, RUST))
    weave(q, 'heriz', 260, 364, 1)
# --- third floor living hall (photographs 381, 384, 386): cream fields with red and ochre
def octa(q, x, y, r, c, st=.30): # stepped octagon
    k = r*st; o = []
    for sx, sy, fl in ((1,-1,0),(1,1,1),(-1,1,0),(-1,-1,1)):
        P = [(r, r-2.35*k), (r-.55*k, r-1.75*k), (r-.95*k, r-1.15*k), (r-1.65*k, r-.65*k), (r-2.35*k, r)]
        P = P if not fl else P[::-1]
        o += [(x+sx*a_, y+sy*b_) for a_, b_ in ((P if (sx*sy > 0) else P)[::1])]
    c0 = (x, y); o = sorted(set(o), key=lambda p: math.atan2(p[1]-y, p[0]-x)); q.P(o, c)
def hook(q, x, y, l, a, c, w=6, m=1): # angular cloud band
    q.L(rot([(-l,m*l*.42),(-l*.62,m*l*.42),(-l*.62,-m*l*.05),(-l*.2,-m*l*.05),(-l*.2,m*l*.28),(l*.22,m*l*.28),(l*.22,-m*l*.12),(l*.66,-m*l*.12),(l*.66,-m*l*.46),(l,-m*l*.46)], a, (x,y)), c, w)
@design
def ushak():
    F = (222,204,160); q = Q(400, 540, F); O = (176,116,34); K = (70,34,24)
    lines(q, [(0,10,WINE)]); guard(q, 10, 26, F, RED, K); lines(q, [(26,30,K)]); main_border(q, 30, 88, O, (RED, F, K, F), (F, RED, K, WINE), K, 66, (RED, WINE, F)); lines(q, [(88,92,K)]); guard(q, 92, 106, RED, F, K); lines(q, [(106,109,K)])
    R = random.Random(8); C = []
    for j in range(4):
        for i in range(3):
            x, y = 400-i*178-(89 if j % 2 else 0), 540-j*132
            if x > 60 and y > 80: C.append((x, y, (i+j) % 3))
    for x, y, k in C: # links between the octagons
        for sx, sy in ((1,1),(1,-1),(-1,1),(-1,-1)): q.L([(x, y), (x+sx*89, y+sy*132)], K, 9); q.L([(x, y), (x+sx*89, y+sy*132)], (150,60,36), 4.5)
    for x, y, k in C:
        g = (RED, O, (206,186,142))[k]; octa(q, x, y, 84, K); octa(q, x, y, 80, g); octa(q, x, y, 72, F if k == 2 else (112,24,24) if k == 0 else (150,88,24)); octa(q, x, y, 69, g)
        for i in range(8): a_ = i*math.pi/4+.39; u, v = x+57*math.cos(a_), y+57*math.sin(a_); rosette(q, u, v, 9, ((F, RUST, K), (F, RED, K), (RED, O, K))[k], 6); leaf(q, x+50*math.cos(a_+.39), y+50*math.sin(a_+.39), 15, a_+.39, (F, F, (58,72,70))[k], .3)
        octa(q, x, y, 45, K); octa(q, x, y, 42, F); petals(q, x, y, 37, 8, (RED, (150,60,36), RED)[k], .39, .46); petals(q, x, y, 26, 8, (O, F, (90,110,116))[k], 0, .5); q.E(x, y, 11, 11, K); q.E(x, y, 8, 8, F); q.E(x, y, 4, 4, RED)
    for j in range(5):
        for i in range(4):
            x, y = 400-i*178+(0 if j % 2 else -89)-0, 540-j*132
            if x < 100: continue
            petals(q, x, y, 44, 4, K, .785, .30); petals(q, x, y, 40, 4, (150,60,36), .785, .28); rosette(q, x, y, 20, (O, F, RED, K), 8)
            for sx in (1,-1):
                hook(q, x+sx*2, y-62, 26, 0 if sx > 0 else math.pi, K, 6, sx); hook(q, x+sx*52, y, 15, math.pi/2, (58,72,70), 4, sx); rosette(q, x+sx*30, y+40, 9, (RED, F, K), 6); rosette(q, x+sx*30, y-40, 9, ((90,110,116), F, K), 6)
    frame(q, 0, 10, WINE); guard(q, 10, 26, F, RED, K); lines(q, [(26,30,K)]); main_border(q, 30, 88, O, (RED, F, K, F), (F, RED, K, WINE), K, 66, (RED, WINE, F)); lines(q, [(88,92,K)]); guard(q, 92, 106, RED, F, K); lines(q, [(106,109,K)])
    weave(q, 'ushak', 330, 446, 21, mute=.12)
def zig(q, p0, p1, w, n, c, ph=0):  # band with toothed edges
    dx, dy = p1[0]-p0[0], p1[1]-p0[1]; L = math.hypot(dx, dy); ux, uy = dx/L, dy/L; A, B = [], []
    for i in range(2*n+1): t = i/(2*n); k = w*(1 if (i+ph) % 2 else .52); A.append((p0[0]+dx*t-uy*k, p0[1]+dy*t+ux*k)); B.append((p0[0]+dx*t+uy*k, p0[1]+dy*t-ux*k))
    q.P(A+B[::-1], c)
def ragged(q, x, y, rx, ry, n, dep, c, R, a=0):  # roundel with an uneven, stepped outline
    P = []
    for i in range(n):
        t, d, e = a+2*math.pi*i/n, 1-dep*R.random(), .5*2*math.pi/n
        for z in (-.92, .10): P.append((x+rx*d*math.cos(t+e*z), y+ry*d*math.sin(t+e*z)))
        d -= dep*(.55+.5*R.random())
        for z in (.10, 1.02): P.append((x+rx*d*math.cos(t+e*z), y+ry*d*math.sin(t+e*z)))
    q.P(P, c)
def drop(q, x, y, l, a, c, k, f):  # leaf with a dark outline and a pale slit
    A = lambda z, w: rot([(-l*z, 0), (-l*.55*z, -l*w), (l*.25*z, -l*w*1.05), (l*z, 0), (l*.25*z, l*w*1.05), (-l*.55*z, l*w)], a, (x, y))
    q.P(A(1.16, .56), k); q.P(A(.94, .40), c); q.P(A(.52, .17), f)
@design
def smyrna():  # Third Floor Living Hall, photographs 386, 383: ivory field with ragged red roundels in staggered rows, between them ochre lozenges with a scrolled cross, slit leaves, chequered diamonds and dark toothed branches; golden border with aubergine rosettes between red and blue guards
    F = (208,188,142); q = Q(420, 520, F); O = (176,112,34); K = (64,28,34); T = (54,86,100); X = (172,54,24); RD = (142,30,28); V = (92,32,46); B = (104,128,134); Y = (186,140,54)
    PX, PY = 140, 104; R = random.Random(11); N = [(420-i*PX+(PX/2 if j % 2 else 0), 520-j*PY, i, j) for j in range(7) for i in range(5)]
    for x, y, i, j in N:  # toothed branches and small figures on the ground
        for sx in (1, -1):
            for sy in (1, -1):
                k = (i+j+(sx > 0)) % 2; zig(q, (x+sx*20, y+sy*38), (x+sx*58, y+sy*70), 6.0, 6, K); zig(q, (x+sx*23, y+sy*40.5), (x+sx*55, y+sy*67.5), 2.7, 5, (T, X)[k]); zig(q, (x+sx*46, y+sy*24), (x+sx*66, y+sy*41), 4.6, 3, K, 1); zig(q, (x+sx*48, y+sy*25.5), (x+sx*64, y+sy*39.5), 2.0, 3, (RD, O)[k], 1)
                hook(q, x+sx*12, y+sy*55, 8.5, .5*sx*sy, K, 4.4, sx*sy); hook(q, x+sx*12, y+sy*55, 8.5, .5*sx*sy, (O, RD)[k], 2.2, sx*sy); hook(q, x+sx*39, y+sy*42, 6.5, 2.0*sx*sy, (V, T)[k], 2.6, sx*sy)
        for sy in (1, -1): lozenge(q, x, y+sy*52, 10.5, (K, RD, F, RD)); q.L([(x-8, y+sy*52), (x+8, y+sy*52)], K, 1.6); q.L([(x, y+sy*52-8), (x, y+sy*52+8)], K, 1.6)
    for x, y, i, j in N:  # lozenges between the roundels of a row
        cx, k = x-PX/2, (i+j) % 2; lozenge(q, cx, y, 34, (K, F, K, K)); q.P([(cx, y-26), (cx-25, y), (cx, y+26), (cx+25, y)], K); q.P([(cx, y-23), (cx-22, y), (cx, y+23), (cx+22, y)], (O, RD)[k])
        for a in range(4): t = a*math.pi/2+.785; u, v = cx+9.5*math.cos(t), y+9.5*math.sin(t); q.L([(cx, y), (u, v)], K, 5.2); q.E(u, v, 5.6, 5.6, K); q.L([(cx, y), (u, v)], (RD, Y)[k], 2.8); q.E(u, v, 3.4, 3.4, (RD, Y)[k]); q.E(u, v, 1.4, 1.4, F)
        for sx in (1, -1):
            for sy in (1, -1): drop(q, cx+sx*27, y+sy*28, 11.5, math.atan2(sy*.9, sx), (RD, X, V)[(i+j+(sx > 0)) % 3], K, F)
            q.P([(cx+sx*31, y), (cx+sx*38, y-5), (cx+sx*36, y), (cx+sx*38, y+5)], K)
    for x, y, i, j in N:
        k = (i+2*j) % 3; body, inn = ((X, RD), (RD, V), (X, RD))[k]; ragged(q, x, y, 45, 38, 17, .11, K, R); ragged(q, x, y, 41, 34.5, 17, .12, body, R)
        for n in range(7): t = 2*math.pi*(n+.3)/7+k; u, v = x+30*math.cos(t), y+25*math.sin(t); hook(q, u, v, 4.6, t+1.2, K, 3.0, 1); hook(q, u, v, 4.6, t+1.2, (F, O, Y)[(n+k) % 3], 1.5, 1)
        ragged(q, x, y, 24, 20.5, 11, .2, K, R); ragged(q, x, y, 21, 17.8, 11, .2, inn, R); ragged(q, x-2, y+1, 17, 13.5, 8, .34, T, R); ragged(q, x+3, y-1, 10.5, 9, 7, .3, (O, B, O)[k], R); petals(q, x, y, 7.4, 6, K, .3, .5); petals(q, x, y, 5.2, 6, F, .3, .46); q.E(x, y, 2.2, 2.2, X)
    lines(q, [(0,4,K),(4,16,RD)]); along(q, 10, 17, lambda x, y, a, i: hook(q, x, y, 4.4, a, (F, Y, B)[i % 3], 2.0, 1)); lines(q, [(16,18,K),(18,24,X),(24,26,K)]); guard(q, 26, 38, V, T, F); lines(q, [(38,41,K)]); frame(q, 41, 92, O); m = 66.5
    for L, hor in ((q.w, 1), (q.h, 0)):
        n = max(1, round((L-m)/62)); p = (L-m)/n; at = lambda t, d=0: (t, m+d) if hor else (m+d, t)
        for i in range(n+1):
            t = L-p*i; x, y = at(t); g = 1 if i % 2 else -1
            if i < n:
                q.L([at(t-p*.24, -g*15), at(t-p*.40, -g*4), at(t-p*.60, g*4), at(t-p*.76, g*15)], (78, 74, 48), 2.0)
                for u, d, c in ((.36,-15,V),(.36,15,RD),(.64,-15,RD),(.64,15,V),(.50,0,(X, T)[i % 2])): z = at(t-p*u, d*g); petals(q, *z, 7.6, 5, K, i, .5); petals(q, *z, 5.8, 5, c, i, .46); q.E(*z, 1.7, 1.7, Y)
            rx, ry = (17.5, 20.5) if hor else (20.5, 17.5); ragged(q, x, y, rx, ry, 13, .13, K, R); ragged(q, x, y, rx-2.6, ry-2.6, 13, .13, (V, RD)[i % 2], R); ragged(q, x, y, rx*.52, ry*.52, 7, .22, (T, B)[i % 2], R); q.E(x, y, 5.2, 5.2, (Y, F)[i % 2]); q.E(x, y, 2.4, 2.4, RD)
    lines(q, [(92,95,K)]); frame(q, 95, 107, (58, 70, 74)); along(q, 101, 21, lambda x, y, a, i: (q.L(rot([(-5, -4), (5, 4)], a, (x, y)), K, 5.4), q.L(rot([(-5, -4), (5, 4)], a, (x, y)), (X, F, RD, Y)[i % 4], 3.0))); lines(q, [(107,109,K),(109,115,X),(115,117,K)]); weave(q, 'smyrna', 340, 420, 22, mute=.06, fr=.012)
@design
def ziegler():
    F = (224,206,168); q = Q(400, 540, F); X = (164,58,38); Y = (190,112,74); K = (112,54,40); G = (150,140,104)
    R = random.Random(12)
    for j in range(6):
        y0 = 560-j*92
        for m in (1,-1): vine(q, [(420, y0+m*8), (360, y0+m*34), (300, y0-m*6), (240, y0+m*36), (180, y0-m*4), (120, y0+m*34), (80, y0)], X, 3.4, (X, G, Y), 17, 19, [(X, F, K), (Y, F, X)])
    for j in range(7):
        for i in range(5):
            x, y = 400-i*84-(42 if j % 2 else 0), 540-j*74
            if x > 96 and y > 96: palmette(q, x, y, 25+3*(j % 2), -math.pi/2 if (i+j) % 2 else math.pi/2, ((X, F, Y, K), (Y, F, X, K), (X, Y, F, K))[(i+j) % 3])
    lines(q, [(0,9,F),(9,13,K)]); guard(q, 13, 27, Y, F, K); lines(q, [(27,30,K)]); main_border(q, 30, 84, (208,176,132), (X, F, K, K), (Y, F, X, K), X, 60, (X, G, Y)); lines(q, [(84,87,K)]); guard(q, 87, 99, Y, F, K); lines(q, [(99,102,K)])
    weave(q, 'ziegler', 330, 446, 23, mute=.10)
@design
def kerman():
    q = Q(400, 580, WINE); lines(q, [(0,8,NAVY)]); guard(q, 8, 22, RUST, IVORY, NAVY); main_border(q, 24, 82, NAVY, (ROSE, IVORY, WINE, GOLD), (IVORY, ROSE, GOLD, BLUE), SAGE, 62, (SAGE, SKY, GOLD)); lines(q, [(22,24,IVORY),(82,84,IVORY)]); guard(q, 84, 98, RUST, IVORY, NAVY); lines(q, [(98,100,IVORY)])
    R = random.Random(4)
    for i in range(9):
        y0 = 108+i*58; pts = [(108+j*42, y0+(16 if (i+j) % 2 else -14)) for j in range(9)]; vine(q, pts, SAGE, 1.8, (SAGE, SKY, GOLD, ROSE), 11, 9, [(IVORY, ROSE, GOLD, WINE), (SKY, NAVY, IVORY, WINE), (GOLD, WINE, IVORY, WINE)])
    for i in range(26): x, y = R.uniform(112, 395), R.uniform(112, 575); palmette(q, x, y, R.uniform(8, 13), R.uniform(0, 6.28), [(NAVY, ROSE, IVORY, GOLD), (IVORY, SKY, NAVY, NAVY), (ROSE, IVORY, WINE, NAVY)][i % 3])
    sp = [(100,100)]+curve([(292,100),(262,122),(268,150),(226,150),(214,182),(178,178),(170,216),(140,214),(140,262),(114,262),(100,300)], 8); q.P(sp, IVORY); q.L(sp[1:], NAVY, 3); vine(q, [(106,280),(126,226),(154,196),(196,166),(244,132),(284,108)], SAGE, 2, (SAGE, ROSE, BLUE), 12, 10, [(ROSE, IVORY, WINE, NAVY), (BLUE, IVORY, GOLD, NAVY)]); palmette(q, 134, 138, 22, math.pi*.28, (ROSE, NAVY, IVORY)); rosette(q, 190, 122, 13, (BLUE, IVORY, GOLD)); rosette(q, 116, 206, 11, (BLUE, IVORY, GOLD))
    c = (400, 580); m = curve([(400,300),(378,322),(374,360),(338,356),(330,400),(290,398),(288,446),(252,452),(256,504),(222,520),(218,580)], 10)
    for k, col in ((1.06, GOLD), (1.03, NAVY), (.9, IVORY), (.87, NAVY)): q.P([(c[0]+(x-c[0])*k, c[1]+(y-c[1])*k) for x, y in m]+[c], col)
    vine(q, [(250,574),(272,520),(300,480),(318,430),(360,404),(392,350)], GOLD, 2, (SAGE, ROSE, SKY), 12, 10, [(ROSE, IVORY, GOLD, WINE)]); 
    for k, col in ((.54, GOLD), (.51, RED)): q.P([(c[0]+(x-c[0])*k, c[1]+(y-c[1])*k) for x, y in m]+[c], col)
    vine(q, [(312,576),(330,536),(362,514),(388,470)], IVORY, 2, (IVORY, SKY, GOLD), 10, 9); rosette(q, 400, 580, 42, (IVORY, NAVY, GOLD), 12); palmette(q, 400, 278, 20, -math.pi/2, (NAVY, IVORY, ROSE)); palmette(q, 400, 246, 12, -math.pi/2, (IVORY, ROSE, NAVY))
    weave(q, 'kerman', 320, 464, 2)
def gul(q, x, y, w, h, C):
    o = [(-1,-.4),(-.62,-.4),(-.62,-.72),(-.3,-.72),(-.3,-1),(.3,-1),(.3,-.72),(.62,-.72),(.62,-.4),(1,-.4),(1,.4),(.62,.4),(.62,.72),(.3,.72),(.3,1),(-.3,1),(-.3,.72),(-.62,.72),(-.62,.4),(-1,.4)]
    for k, c in ((1.0, C[0]), (.9, C[1])): q.P([(x+a*w*k, y+b*h*k) for a, b in o], c)
    S = lambda sx, sy, c: q.P([(x, y), (x+sx*w*.52, y), (x+sx*w*.52, y+sy*h*.3), (x+sx*w*.26, y+sy*h*.55), (x, y+sy*h*.55)], c); S(1, 1, C[2]); S(-1, -1, C[2]); S(1, -1, C[3]); S(-1, 1, C[3])
    q.P([(x-w*.24, y), (x, y-h*.24), (x+w*.24, y), (x, y+h*.24)], C[0]); q.P([(x-w*.13, y), (x, y-h*.13), (x+w*.13, y), (x, y+h*.13)], C[4])
    for sx in (-1, 1): q.R(x+sx*w*.72-w*.04, y-h*.04, x+sx*w*.72+w*.04, y+h*.04, C[0]); q.R(x-w*.04, y+sx*h*.72-h*.04, x+w*.04, y+sx*h*.72+h*.04, C[0])
@design
def bokhara():
    F = (104, 26, 26); q = Q(400, 580, F); lines(q, [(0,8,BLACK)]); checks(q, 8, 15, IVORY, NAVY, 7); frame(q, 15, 62, (88,20,24)); along(q, 39, 34, lambda x, y, a, i: gul(q, x, y, 13 if a == 0 else 15, 15 if a == 0 else 13, (IVORY, F, NAVY, RUST, IVORY)), lambda x, y: rosette(q, x, y, 13, (IVORY, NAVY, RUST))); checks(q, 62, 69, IVORY, NAVY, 7); lines(q, [(69,73,BLACK)])
    px, py = 82, 101
    for i in range(6):
        for j in range(7): x, y = 400-i*px, 580-j*py; 
        for j in range(7):
            x, y = 400-i*px, 580-j*py
            if x > 100 and y > 100: gul(q, x, y, 33, 34, (IVORY, F, NAVY, TERRA, IVORY))
            x2, y2 = x-px/2, y-py/2
            if x2 > 92 and y2 > 95:
                for a in (0, math.pi/2, math.pi, -math.pi/2): q.P(rot([(3,-3),(17,-6),(24,0),(17,6),(3,3)], a, (x2, y2)), NAVY); 
                q.P([(x2-9,y2),(x2,y2-9),(x2+9,y2),(x2,y2+9)], IVORY); q.P([(x2-5,y2),(x2,y2-5),(x2+5,y2),(x2,y2+5)], TERRA)
    weave(q, 'bokhara', 300, 435, 3, .06)
@design
def caucas():
    q = Q(330, 560, NAVY); lines(q, [(0,8,WINE)]); checks(q, 8, 18, IVORY, RUST, 10); frame(q, 18, 62, IVORY); along(q, 40, 46, lambda x, y, a, i: (q.P(rot([(-18,0),(-8,-15),(8,-15),(18,0),(8,15),(-8,15)], a, (x, y)), [RED, BLUE, GOLD][i % 3]), q.P(rot([(-9,0),(0,-9),(9,0),(0,9)], a, (x, y)), IVORY), q.P(rot([(-5,0),(0,-5),(5,0),(0,5)], a, (x, y)), NAVY)), lambda x, y: rosette(q, x, y, 14, (RED, IVORY, NAVY))); checks(q, 62, 72, RUST, IVORY, 10); lines(q, [(72,76,BLACK)])
    def med(cy, C):
        for rx, ry, c in ((236,170,IVORY),(226,160,C[0]),(168,118,IVORY),(158,108,C[1]),(92,64,IVORY),(82,54,C[2])):
            p = step_poly(330, cy, rx, ry, 8); q.P(p, c); q.P([(x, 2*cy-y) for x, y in p], c)
        for i in range(4):
            for s in (-1, 1): q.R(330-118-18*i, cy+s*(18+i*0)-5, 330-106-18*i, cy+s*18+5, IVORY); q.P([(330-190+i*44, cy+s*(28+i*30)), (330-180+i*44, cy+s*(18+i*30)), (330-170+i*44, cy+s*(28+i*30)), (330-180+i*44, cy+s*(38+i*30))], GOLD)
        rosette(q, 330, cy, 26, (IVORY, C[0], GOLD))
    med(560, (RED, BLUE, RED)); med(236, (BLUE, RED, GOLD)); R = random.Random(2)
    for i in range(34):
        x, y = R.uniform(86, 320), R.uniform(86, 555)
        if q.im.getpixel((int(x*SS), int(y*SS))) == NAVY and q.im.getpixel((int(min(329,x+12)*SS), int(y*SS))) == NAVY: q.P([(x-7,y),(x,y-7),(x+7,y),(x,y+7)], [IVORY, RUST, GOLD, SKY][i % 4]); q.P([(x-3,y),(x,y-3),(x+3,y),(x,y+3)], WINE)
    weave(q, 'caucas', 190, 322, 4, .06)
def runner(name, F, C, seed):
    q = Q(200, 800, F); lines(q, [(0,6,BLACK)]); guard(q, 6, 17, IVORY, C[0], C[1]); frame(q, 17, 45, C[1]); along(q, 31, 30, lambda x, y, a, i: rosette(q, x, y, 9, (C[2], IVORY, C[0], C[1]), 6) if i % 2 else palmette(q, x, y, 10, a-math.pi/2, (C[0], IVORY, C[1])), lambda x, y: rosette(q, x, y, 10, (C[2], IVORY, C[0], C[1]))); guard(q, 45, 55, IVORY, C[0], C[1]); lines(q, [(55,57,BLACK)])
    for j in range(17):
        for i in range(4):
            x, y = 200-i*42-(21 if j % 2 else 0), 796-j*44
            if x > 66 and y > 70: boteh(q, x, y, 21, 0, ([IVORY, SKY, C[2], ROSE][(i+j) % 4], C[0], GOLD, BLACK), 1 if j % 2 else -1)
    weave(q, name, 170, 680, seed)
@design
def run_navy(): runner('run_navy', NAVY, (RUST, WINE, GOLD), 5)
@design
def run_red(): runner('run_red', (128,30,30), (NAVY, NAVY, TERRA), 6)
@design
def navy():
    q = Q(400, 580, NAVY); lines(q, [(0,8,WINE)]); guard(q, 8, 22, GOLD, WINE, NAVY); main_border(q, 24, 80, RED, (NAVY, IVORY, ROSE, GOLD), (IVORY, NAVY, GOLD, NAVY), GREEN, 66, (SAGE, NAVY, GOLD)); guard(q, 82, 96, GOLD, WINE, NAVY); lines(q, [(22,24,BLACK),(80,82,BLACK),(96,99,BLACK)])
    for j in range(12):
        for i in range(7):
            x, y = 400-i*56-(28 if j % 2 else 0), 580-j*44
            if x < 112 or y < 112: continue
            rosette(q, x, y, 11, (ROSE, IVORY, WINE, GOLD) if (i+j) % 2 else (IVORY, RUST, NAVY, GOLD), 8)
            for a in (.6, 2.5, 3.75, 5.7): p = (x+21*math.cos(a), y+18*math.sin(a)); leaf(q, *p, 15, a+1.35, SAGE if a < 3 else TERRA, .28)
            q.L([(x-26,y),(x,y-20),(x+26,y),(x,y+20),(x-26,y)], (86,104,120), 1.3)
    weave(q, 'navy', 320, 464, 7, .05)
@design
def oushak():
    F = (150, 50, 34); q = Q(420, 560, F); lines(q, [(0,8,(120,40,30))]); guard(q, 8, 24, (190,140,80), RED, BLUE); main_border(q, 26, 96, (40,58,92), (TERRA, IVORY, RED, GOLD), (IVORY, TERRA, BLUE, GOLD), GOLD, 96, (GOLD, TERRA, SAGE)); guard(q, 98, 114, (190,140,80), RED, BLUE); lines(q, [(24,26,BLACK),(96,98,BLACK),(114,117,BLACK)])
    vine(q, [(128,548),(170,470),(236,452),(262,380),(330,360),(350,286),(412,262)], GOLD, 5, (GOLD, IVORY, SAGE), 24, 24); vine(q, [(130,400),(180,340),(236,330),(268,262),(330,238),(356,176),(414,150)], (60,86,120), 5, (SKY, GOLD, SAGE), 24, 22); vine(q, [(130,250),(170,206),(222,196),(262,150),(320,134)], GOLD, 4, (IVORY, SAGE), 22, 18); vine(q, [(250,556),(290,500),(350,480),(410,430)], (60,86,120), 4, (SKY, GOLD), 22, 20)
    for x, y, r, a, k in ((420,560,58,-math.pi/2,0),(300,420,30,.8,1),(200,520,30,2.4,0),(420,330,38,-math.pi/2,1),(200,300,30,.6,0),(310,190,28,.4,1),(420,190,30,-math.pi/2,0),(150,150,24,.8,1)): palmette(q, x, y, r, a, [(BLUE, IVORY, RED, GOLD), (IVORY, SKY, BLUE, GOLD)][k])
    weave(q, 'oushak', 230, 306, 8, .07)
@design
def tabriz():
    F = (70, 96, 124); q = Q(400, 560, F); lines(q, [(0,8,NAVY)]); guard(q, 8, 22, IVORY, ROSE, BLUE); main_border(q, 24, 78, CREAM, (ROSE, BLUE, IVORY, GOLD), (BLUE, IVORY, ROSE, GOLD), SAGE, 58, (SAGE, ROSE, GOLD)); guard(q, 80, 94, IVORY, ROSE, BLUE); lines(q, [(22,24,NAVY),(78,80,NAVY),(94,97,NAVY)])
    for i in range(8): pts = [(104+j*40, 124+i*62+(18 if (i+j) % 2 else -16)) for j in range(9)]; vine(q, pts, IVORY, 1.8, (IVORY, SAGE, SKY, ROSE), 12, 10, [(IVORY, ROSE, GOLD, NAVY), (ROSE, IVORY, WINE, NAVY)])
    c = (400, 560); m = curve([(400,250),(374,290),(330,300),(318,350),(270,366),(262,420),(214,446),(210,510),(170,560)], 10)
    for k, col in ((1.05, NAVY), (1.02, CREAM), (.7, ROSE), (.67, NAVY), (.36, GOLD), (.34, CREAM)): q.P([(c[0]+(x-c[0])*k, c[1]+(y-c[1])*k) for x, y in m]+[c], col)
    vine(q, [(196,552),(232,500),(262,452),(300,410),(338,350),(394,294)], SAGE, 2, (SAGE, ROSE, BLUE), 13, 12, [(ROSE, IVORY, WINE, NAVY)]); vine(q, [(276,556),(306,500),(344,466),(388,400)], IVORY, 2, (IVORY, GOLD, SKY), 13, 11); rosette(q, 400, 560, 36, (ROSE, IVORY, NAVY), 10)
    weave(q, 'tabriz', 320, 448, 9)
@design
def aubusson():
    F = (232, 220, 194); q = Q(420, 560, F); lines(q, [(0,12,(150,124,104)),(12,20,(206,186,150)),(20,26,(150,60,66))]); frame(q, 26, 74, (214,196,164)); lines(q, [(74,79,(150,60,66)),(79,84,(190,164,116))])
    def rose(x, y, r):
        for k, c in ((1, (150,52,62)), (.8, (190,86,92)), (.58, (214,132,128)), (.34, (160,58,66))): petals(q, x, y, r*k, 7, c, k*3, .62); q.E(x, y, r*k*.72, r*k*.72, c)
    def spray(x, y, r, n=7, a0=0):
        for i in range(n): a = a0+2*math.pi*i/n; leaf(q, x+r*.6*math.cos(a), y+r*.6*math.sin(a), r*1.05, a+.3, [(92,112,74),(128,142,96),(70,92,66)][i % 3], .26)
        rose(x, y, r)
    along(q, 50, 92, lambda x, y, a, i: spray(x, y, 13, 6), lambda x, y: spray(x, y, 17, 8)); 
    for L, hor in ((q.w, 1), (q.h, 0)):
        for i in range(8): t = L-46-92*i; q.L([((t-22+4*k), 50+6*math.sin(k*.6)) if hor else (50+6*math.sin(k*.6), (t-22+4*k)) for k in range(12)], (150,128,84), 2.4)
    q.P(curve([(84,84),(230,84),(214,120),(176,128),(166,168),(130,178),(122,224),(84,250),(84,84)], 8), (206,176,150)); q.L(curve([(230,84),(214,120),(176,128),(166,168),(130,178),(122,224),(84,250)], 8), (160,128,76), 4); spray(128, 128, 24, 9)
    c = (420, 560); o = [(c[0]-218*math.cos(t), c[1]-270*math.sin(t)) for t in [math.pi/2*i/30 for i in range(31)]]
    for k, col in ((1.0, (160,128,76)), (.965, (222,204,168)), (.80, (160,128,76)), (.78, (176,96,92)), (.76, (236,226,202))): q.P([(c[0]+(x-c[0])*k, c[1]+(y-c[1])*k) for x, y in o]+[c], col)
    for i in range(9): t = math.pi/2*(i)/8; x, y = c[0]-193*math.cos(t), c[1]-239*math.sin(t); spray(x, y, 16 if i % 2 == 0 else 10, 6, t)
    for x, y, r in ((420,560,40),(360,536,24),(392,494,24),(338,574,17),(420,452,17),(330,500,14),(372,460,13)): spray(x, y, r, 9, r)
    weave(q, 'aubusson', 330, 440, 10, .02, (222,210,184), .012, .06)
@design
def rag():
    q = Q(200, 330, (170,150,126)); R = random.Random(3); y = 0
    while y < 330: h = R.uniform(3, 11); q.R(0, y, 200, y+h, R.choice([(150,60,54),(60,76,108),(196,182,150),(110,96,80),(176,142,90),(84,104,84),(214,206,186)])); y += h
    weave(q, 'rag', 100, 200, 11, .03, (210,200,180), .03)
@design
def ragb():  # servants' bedroom, photograph 350: rag rug, narrow strips of worn blue, grey and cream cloth, here and there a wine-red one, long blue fringe
    q = Q(430, 500, (96,100,112)); R = random.Random(8); y = 0; C = [(126,128,134),(150,146,142),(58,64,88),(44,50,72),(170,162,152),(98,104,122),(74,76,88),(134,122,116),(60,72,104)]
    while y < 500:
        h = R.uniform(4.5, 12); x = 0; c = R.choice(C)
        while x < 430: l = R.uniform(120, 420); q.R(x, y, x+l, y+h, (98,42,64) if R.random() < .035 else c); x += l; f = R.uniform(.74, 1.2); c = tuple(int(v*f*R.uniform(.97, 1.03)) for v in c) if R.random() < .7 else R.choice(C)
        q.R(0, y+h-1.1, 430, y+h, (40,42,54)); y += h
    weave(q, 'ragb', 110, 150, 12, .02, (58,72,124), .055, .04, mute=0, gap=.15, full=True)
# ---- all-over fields: small repeats, many colours, none of them loud
INK, RUSTY, DUSK, STRAW, BONE, MOSS, PLUM, OLDROSE = [(30,33,58),(142,62,44),(92,112,132),(190,158,104),(214,200,168),(104,108,78),(84,38,44),(178,118,104)]
NAVY, RUSTF, OCH, PINK, IVO, SKYB, OLI, REDB = [(34,38,68),(164,86,66),(190,152,98),(208,164,146),(196,184,158),(112,136,150),(170,154,90),(140,54,54)]
def star(q, x, y, r, c=IVO, m=RUSTF, n=6):  # small open flower
    for i in range(n): a = 2*math.pi*(i+.5)/n; q.E(x+r*.62*math.cos(a), y+r*.62*math.sin(a), r*.40, r*.40, c)
    q.E(x, y, r*.34, r*.34, m)
def lozenge(q, x, y, r, cs):  # stepped lozenge with a flower
    for z, c in zip((1, .80, .62, .40), cs):
        P = []; n = 5
        for k in range(4):
            for i in range(n): u, v = 1-i/n, i/n; P += [((u, v), (-v, u), (-u, -v), (v, -u))[k], ((u-1/n, v), (-v, u-1/n), (-u+1/n, -v), (v, -u+1/n))[k]] if i < n else []
        q.P([(x+a*r*z, y+b*r*z*1.05) for a, b in P], c)
def cluster(q, x, y, r):  # lozenge of nine pale mulberries
    for i in range(3):
        for j in range(3): X, Y = x+(i-j)*r*.36, y+(i+j-2)*r*.36; q.E(X, Y, r*.21, r*.21, PINK); q.E(X, Y, r*.09, r*.09, (188, 132, 116))
def twig(q, x, y, a, l, c, k):  # angular twig with two hooked leaves
    X, Y = x+l*math.cos(a), y+l*math.sin(a); q.L([(x, y), (X, Y)], c, 1.5)
    for s in (1, -1): b = a+s*.9; q.P(rot([(0, -1.6), (l*.34, -2.6), (l*.52, 0), (l*.34, 2.6), (0, 1.6)], b, (x+(X-x)*.55, y+(Y-y)*.55)), k)
def ferahan_cell(q, x, y, w, h, k):
    A = (OLI, RUSTF)[k % 2]; B = (RUSTF, OLI)[k % 2]
    for sx in (1, -1):
        for sy in (1, -1):
            P = [(x+sx*w*.10, y+sy*h*.17), (x+sx*w*.24, y+sy*h*.17), (x+sx*w*.33, y+sy*h*.29), (x+sx*w*.33, y+sy*h*.41), (x+sx*w*.40, y+sy*h*.50)]; q.L(P, A, 2.0)
            R = [(x+sx*w*.24, y), (x+sx*w*.38, y+sy*h*.13), (x+sx*w*.50, y+sy*h*.13)]; q.L(R, B, 1.8); q.L([(x, y+sy*h*.24), (x+sx*w*.12, y+sy*h*.33), (x+sx*w*.12, y+sy*h*.44), (x, y+sy*h*.5)], B, 1.8)
            star(q, *P[1], 7.2); star(q, *P[3], 7.2, IVO, REDB); star(q, *R[1], 6.6, (IVO, PINK)[(k+(sx > 0)) % 2]); star(q, x+sx*w*.12, y+sy*h*.385, 6.4, (SKYB, IVO)[(k+(sy > 0)) % 2], NAVY)
            twig(q, *P[2], math.atan2(-sy, sx)*.8, 13, A, SKYB); twig(q, x+sx*w*.17, y+sy*h*.17, sy*1.57, 13, A, (OCH, PINK)[k % 2]); twig(q, x+sx*w*.30, y+sy*h*.065, sx*sy*.7+(0 if sx > 0 else math.pi), 11, B, OCH); q.E(x+sx*w*.215, y+sy*h*.40, 3.2, 3.2, RUSTF); q.E(x+sx*w*.44, y+sy*h*.30, 3.2, 3.2, OCH)
    for s in (1, -1): rosette(q, x+s*w*.5, y, 11, (RUSTF, IVO, NAVY, OCH), 8); rosette(q, x, y+s*h*.27, 9, (OCH, NAVY, IVO, RUSTF), 8)
    if k % 3 == 0: q.L([(x-w*.2, y), (x, y-h*.17), (x+w*.2, y), (x, y+h*.17), (x-w*.2, y)], OLI, 1.6); cluster(q, x, y, w*.20)
    elif k % 3 == 1: lozenge(q, x, y, w*.20, (OCH, NAVY, RUSTF, IVO)); star(q, x, y, 6, RUSTF, IVO)
    else: lozenge(q, x, y, w*.19, (RUSTF, IVO, REDB, OCH)); star(q, x, y, 6, NAVY, IVO)
def bluebar(q, a, b):  # light blue guard with a running fret
    frame(q, a, b, SKYB); m = (a+b)/2; h = (b-a)*.26
    for L, hor in ((q.w, 1), (q.h, 0)):
        t = L
        while t > a: P = [(t, m-h), (t-7, m-h), (t-10, m+h), (t-17, m+h)]; q.L([(u, v) if hor else (v, u) for u, v in P], NAVY, 1.4); q.E(*((t-13, m-h) if hor else (m-h, t-13)), 1.4, 1.4, REDB); t -= 20
def fine_border(q, a, b, bg, sets, pitch, vinec, lf):  # reciprocal vine with palmettes and rosettes, closely set
    frame(q, a, b, bg); m = (a+b)/2; r = (b-a)*.30
    for L, hor in ((q.w, 1), (q.h, 0)):
        n = max(1, round((L-m)/pitch)); p = (L-m)/n; pts = [(L-p*i*.5, m+(r*.95 if i % 2 else -r*.95)) for i in range(2*n+1)]; pts = [(x, y) if hor else (y, x) for x, y in pts]; vine(q, pts, vinec, max(1.6, r*.10), lf, p*.10, r*.55)
    along(q, m, pitch*.5, lambda x, y, a, i: palmette(q, x, y, r*.92, a+(math.pi/2 if i % 4 == 1 else -math.pi/2), sets[i//2 % len(sets)]) if i % 2 else rosette(q, x, y, r*.72, sets[(i//2+1) % len(sets)], 8), lambda x, y: rosette(q, x, y, r*.9, sets[0], 8))
@design
def herati():  # Salon carpet, after photographs 337, 340, 367
    q = Q(700, 1120, NAVY); lines(q, [(0, 7, (92, 74, 92)), (7, 9, NAVY)]); bluebar(q, 9, 22); lines(q, [(22, 24, IVO)]); fine_border(q, 24, 50, NAVY, ((OCH, NAVY, RUSTF, IVO), (OCH, RUSTF, NAVY, IVO)), 34, OCH, (OCH, RUSTF)); lines(q, [(50, 52, IVO)]); bluebar(q, 52, 66); lines(q, [(66, 68, NAVY)])
    frame(q, 68, 120, REDB); m = 94
    for L, hor in ((q.w, 1), (q.h, 0)):
        n = round((L-m)/52); p = (L-m)/n; f = (lambda a, b: (a, b)) if hor else (lambda a, b: (b, a))
        for i in range(n):
            t = L-p*i; c = (NAVY, RUSTF)[i % 2]; q.P([f(t+a, m+b) for a, b in ((-19, 0), (-13, -13), (0, -19), (13, -13), (19, 0), (13, 13), (0, 19), (-13, 13))], c); star(q, *f(t, m), 11, (SKYB, IVO)[i % 2], (NAVY, REDB)[i % 2], 8); u = t-p/2
            q.L([f(u-7, m-20), f(u-7, m-6), f(u+7, m+6), f(u+7, m+20)], OCH, 2.2); q.L([f(u+7, m-20), f(u+7, m-9)], SKYB, 2.2); q.L([f(u-7, m+20), f(u-7, m+9)], SKYB, 2.2); star(q, *f(u, m), 5, PINK, NAVY)
    q.P([(m-20, m-20), (m+20, m-20), (m+20, m+20), (m-20, m+20)], NAVY); star(q, m, m, 12, IVO, SKYB, 8); lines(q, [(120, 122, NAVY)]); bluebar(q, 122, 135); lines(q, [(135, 137, IVO)]); frame(q, 137, 152, REDB); along(q, 144.5, 15, lambda x, y, a, i: star(q, x, y, 5.4, (PINK, OCH, SKYB)[i % 3], NAVY), lambda x, y: star(q, x, y, 5.4, IVO, NAVY)); lines(q, [(152, 154, IVO)]); bluebar(q, 154, 166); lines(q, [(166, 169, NAVY)])
    w, h = 172, 196; fq = Q(700, 1120, NAVY)
    for j in range(13):
        for i in range(6): x, y = 700-i*w-(w/2 if j % 2 else 0), 1120-j*h*.5; ferahan_cell(fq, x, y, w, h, (i+(j//2)*2+(j % 2)*4) % 6) if (x > 60 and y > 60) else None
    B = (169*SS, 169*SS); q.im.paste(fq.im.crop((B[0], B[1], 700*SS, 1120*SS)), B)
    weave(q, 'herati', 700, 1120, 21, .10, (196, 180, 150), .008, .17, mute=.10)
@design
def mahal():  # wine field with large, widely wandering vines and palmettes, navy border
    F = (104, 38, 38); q = Q(560, 820, F); lines(q, [(0, 8, INK)]); guard(q, 8, 26, STRAW, RUSTY, INK); lines(q, [(26, 29, INK)]); fine_border(q, 29, 98, INK, ((RUSTY, BONE, DUSK, STRAW), (BONE, RUSTY, INK, STRAW), (OLDROSE, INK, BONE, STRAW)), 86, MOSS, (DUSK, STRAW, MOSS)); lines(q, [(98, 101, BONE)]); guard(q, 101, 119, STRAW, RUSTY, INK); lines(q, [(119, 123, INK)])
    fq = Q(560, 820, F); R = random.Random(5); S = [(INK, OLDROSE, BONE, STRAW), (BONE, DUSK, RUSTY, INK), (DUSK, BONE, PLUM, STRAW), (OLDROSE, INK, STRAW, INK), (STRAW, RUSTY, INK, INK)]
    for i in range(12):
        y0 = 96+i*66; vine(fq, [(110+j*50, y0+(26 if (i+j) % 2 else -24)) for j in range(11)], (72, 84, 84) if i % 2 else MOSS, 2.4, (MOSS, DUSK, STRAW, OLDROSE), 13, 14, S[:3])
    for j in range(14):
        for i in range(6):
            x, y = 560-i*92-(46 if j % 2 else 0), 820-j*62
            if x > 100 and y > 100: palmette(fq, x, y, 21 if (i+j) % 2 else 17, (-math.pi/2 if j % 2 else math.pi/2)+((i*7+j*3) % 5-2)*.18, S[(i*2+j) % 5]) if (i+j) % 3 else rosette(fq, x, y, 16, S[(i+j*2) % 5], 9)
    q.im.paste(fq.im.crop((123*SS, 123*SS, 560*SS, 820*SS)), (123*SS, 123*SS)); weave(q, 'mahal', 560, 820, 22, .07, (196, 180, 150), .016, .18, mute=.14)
def crescent(q, x, y, r, a0, a1, w, c, rib, n=13):  # curved leaf with a toothed outer edge
    o = []; i_ = []
    for i in range(n+1):
        t = i/n; a = a0+(a1-a0)*t; k = w*math.sin(math.pi*min(1, t*1.02))**.8; o.append((x+(r+k*(.62 if i % 2 else .44))*math.cos(a), y+(r+k*(.62 if i % 2 else .44))*math.sin(a))); i_.append((x+(r-k*.42)*math.cos(a), y+(r-k*.42)*math.sin(a)))
    q.P(o+i_[::-1], c); q.L([(x+r*math.cos(a0+(a1-a0)*i/8), y+r*math.sin(a0+(a1-a0)*i/8)) for i in range(1, 8)], rib, max(.8, w*.13))
def farahan(name, BG, VN, w, seed, fringe, fr, mute):  # curved leaves round small rosettes on midnight blue, broad border with a vine
    MID, CRM, RSE, OCR, SKB, BRK, DK, OLV = (24, 27, 42), (214, 194, 158), (176, 98, 84), (178, 140, 90), (116, 134, 148), (142, 50, 46), (14, 16, 26), (96, 100, 78); q = Q(700, 1190, MID)
    def cell(q, x, y, w, k):
        T = [(x+w*.27, y), (x, y+w*.27), (x-w*.27, y), (x, y-w*.27)]; q.L(T+[T[0]], (OLV, OCR)[k % 2], 1.5); r0 = (CRM, RSE, SKB)[k % 3]; rosette(q, x, y, w*.135, (r0, BRK if r0 != BRK else CRM, OCR, DK), 8)
        for i, (u, v) in enumerate(T): star(q, u, v, w*.050, (CRM, OCR, RSE, CRM)[(i+k) % 4], BRK, 6)
        for i in range(4):
            a = math.pi/4+i*math.pi/2; c = (RSE, OCR, SKB, CRM)[(i+k*3) % 4] if (i+k) % 5 else BRK; cx, cy = x+w*.17*math.cos(a), y+w*.17*math.sin(a); crescent(q, cx, cy, w*.215, a-1.25+.25*(i % 2), a+1.0+.25*(i % 2), w*.155, c, DK)
            for d in (-.55, .55): u, v = x+w*.40*math.cos(a+d), y+w*.40*math.sin(a+d); star(q, u, v, w*.040, (CRM, RSE, OCR)[(i+k+(d > 0)) % 3], DK, 5); q.L([(u, v), (x+w*.30*math.cos(a+d*.6), y+w*.30*math.sin(a+d*.6))], OLV, 1.1)
        for s1, s2, c in ((.5, 0, 0), (0, .5, 1)): palmette(q, x+w*s1, y+w*s2, w*.095, (0 if s1 else math.pi/2)+(math.pi if k % 2 else 0), ((CRM, BRK, OCR, DK), (RSE, CRM, SKB, DK), (OCR, BRK, CRM, DK))[(k+c) % 3])
        for i in range(4): a = math.pi/4+i*math.pi/2; star(q, x+w*.5*math.cos(a)*1.414*.93, y+w*.5*math.sin(a)*1.414*.93, w*.042, (OCR, CRM, SKB, RSE)[(k+i) % 4], BRK, 6)
    fq = Q(700, 1190, MID); R0 = random.Random(seed); pts = []
    while len(pts) < 620:
        x, y = R0.uniform(120, 700), R0.uniform(120, 1190)
        if all((x-u)**2+(y-v)**2 > 380 for u, v in pts): pts.append((x, y))
    for i, (x, y) in enumerate(pts): a = R0.uniform(0, 6.28); q_ = fq; q_.L([(x-9*math.cos(a), y-9*math.sin(a)), (x+9*math.cos(a), y+9*math.sin(a))], OLV, 1.2); star(q_, x, y, 4.6, (CRM, RSE, OCR, BRK, SKB)[i % 5], DK, 5)
    for j in range(int(1100/w/.60)+1):
        for i in range(int(640/w)+2): x, y = 700-i*w-(w/2 if j % 2 else 0), 1190-j*w*.60; cell(fq, x, y, w, i*2+j*3+(i*j) % 2) if x > 80 and y > 80 else None
    lines(q, [(0, 7, DK), (7, 10, OCR)]); guard(q, 10, 24, SKB, BRK, DK); lines(q, [(24, 27, CRM)]); frame(q, 27, 132, BG); m, r = 79.5, 26
    for L, hor in ((q.w, 1), (q.h, 0)):
        n = max(1, round((L-m)/112)); p = (L-m)/n; f = (lambda a, b: (a, b)) if hor else (lambda a, b: (b, a)); pts = [f(L-p*i*.5, m+(30 if i % 2 else -30)) for i in range(2*n+1)]; vine(q, pts, VN, 3.0, (VN, OLV, CRM), 13, 12, [(CRM, BRK, OCR, DK), (SKB, CRM, BRK, DK)])
        for i in range(2*n):
            t = L-p*i*.5; b = m+(15 if i % 2 else -15); d = -1 if i % 2 else 1; u, v = f(t, b); palmette(q, u, v, 26, (math.pi/2*d if hor else (0 if d > 0 else math.pi)), (VN, CRM, BRK, CRM) if i % 4 < 2 else (CRM, VN, RSE, DK)); u, v = f(t-p*.25, m); rosette(q, u, v, 10, (CRM, BRK, OCR, DK), 7); [star(q, *f(t+z, m-b+m), 5.0, (CRM, OCR, SKB)[(i+(z > 0)) % 3], VN, 6) for z in (-13, 13)]
            for e in (-1, 1): cx, cy = f(t, b+d*4); a = (math.pi/2*d if hor else (0 if d > 0 else math.pi)); crescent(q, cx, cy, 37, a+e*.70, a+e*2.0, 15, VN if i % 4 >= 2 else SKB, CRM)
    q.P([(m-50, m-50), (m+50, m-50), (m+50, m+50), (m-50, m+50)], BG); rosette(q, m, m, 24, (CRM, VN, BRK, DK), 10); [crescent(q, m, m, 34, a+.2, a+1.37, 9, VN, CRM) for a in (0, math.pi/2, math.pi, -math.pi/2)]
    lines(q, [(132, 135, CRM)]); guard(q, 135, 149, SKB, BRK, DK); lines(q, [(149, 152, OCR), (152, 155, DK)]); q.im.paste(fq.im.crop((155*SS, 155*SS, 700*SS, 1190*SS)), (155*SS, 155*SS)); weave(q, name, 700, 1190, 33+seed, .06, fringe, fr, .10, mute=mute)
@design
def farah(): farahan('farah', (146, 78, 71), (30, 38, 66), 96, 11, (190, 172, 140), .010, .10)  # Music Room, photographs 314 to 316
@design
def clred(): farahan('clred', (112, 34, 38), (26, 28, 46), 140, 5, (240, 228, 200), .015, .06)  # Claude Room, photographs 144 and 149
def saw(q, x, y, rx, ry, n, dep, a, c):  # toothed oval, the outline of a palmette
    q.P(rot([(rx*(1 if i % 2 else 1-dep)*math.cos(math.pi*i/n), ry*(1 if i % 2 else 1-dep)*math.sin(math.pi*i/n)) for i in range(2*n)], a, (x, y)), c)
def heart(q, x, y, r, a, c): q.P(rot([(-r*.80, 0), (-r*.55, r*.55), (0, r*.72), (r*.45, r*.48), (r*1.05, 0), (r*.45, -r*.48), (0, -r*.72), (-r*.55, -r*.55)], a, (x, y)), c)
@design
def clmahal():  # Claude Room, drawn after the straightened floor of photograph 144 (and 145): midnight field, large toothed palmettes on two mirror axes, crosses of small red flowers, ivory stars; red border, ivory split leaves between palmettes and stars. 1.63 x 3.28 m
    MID, RED, MAD, ROS, WIN, BLU, OLV, CRM, OCR, DK, BRW = (24, 25, 45), (150, 38, 42), (158, 50, 52), (188, 84, 80), (88, 26, 38), (98, 122, 138), (136, 126, 84), (228, 212, 182), (196, 142, 88), (15, 14, 24), (92, 64, 44)
    W, H = 520, 1046; q = Q(W, H, MID); fq = Q(W, H, MID); R = random.Random(12); A, B, F0 = 189, 197, 195
    big = []  # places of the large flowers: x across, y along ; mirror axes at H, H-A, H-2A ...
    for j in range(-1, 6):
        for i in range(0, 3):
            x, y = W-i*B, H-j*A; k = (i+j) % 2
            if i % 2: big.append((x, y, 72 if j % 2 == 0 else 50, 'P' if j % 2 == 0 else 'R', i+j//2))
            else: big.append((x, y, 72 if j % 2 else 78, 'M' if j % 2 else 'X', j))
    stars = [(W+s*122-(0 if s < 0 else 0), H-(j+.55)*A) for j in range(0, 5) for s in (-1,)]+[(W-122, H-(j+.45)*A) for j in ()]
    pts = []
    def free(x, y, d): return all(math.hypot(x-u, y-v) > r+d for u, v, r, t, _ in big if t != 'X') and all(max(abs(x-u), abs(y-v)) > 84+d*.4 for u, v, r, t, _ in big if t == 'X') and all(math.hypot(x-u, y-v) > 34+d for u, v in stars)
    for x, y, r, t, _ in big:  # stems run from flower to flower
        for dx, dy in ((B, A), (B, -A)): fq.L(curve([(x, y), (x+dx*.30, y+dy*.16), (x+dx*.62, y+dy*.60), (x+dx, y+dy)]), OLV, 2.2); fq.L(curve([(x, y), (x+dx*.14, y+dy*.42), (x+dx*.55, y+dy*.78), (x+dx, y+dy)]), BRW, 2.0)
    n = 0
    while n < 9000:
        n += 1; x, y = R.uniform(F0, W), R.uniform(F0, H)
        if free(x, y, 7) and all((x-u)**2+(y-v)**2 > 330 for u, v in pts): pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        a = R.uniform(0, 6.28); c = i % 9; fq.L([(x-13*math.cos(a), y-13*math.sin(a)), (x+13*math.cos(a), y+13*math.sin(a))], (OLV, BRW, OCR)[i % 3], 1.7)
        if c < 4: petals(fq, x, y, 10.5, 5, (MAD, ROS, WIN, RED)[c], a, .52); fq.E(x, y, 3, 3, (CRM, DK, OCR)[i % 3])
        elif c < 7: leaf(fq, x-6*math.cos(a), y-6*math.sin(a), 14, a, CRM, .24); leaf(fq, x, y, 10, a+2.2, (CRM, ROS)[c % 2], .26)
        else: leaf(fq, x-7*math.cos(a), y-7*math.sin(a), 17, a, (OLV, BLU)[c % 2], .30); fq.E(x+8*math.cos(a), y+8*math.sin(a), 3.6, 3.6, ROS)
    def pal(x, y, r, a, C):  # outer teeth, inner teeth, dark heart, light heart with a small bush
        saw(fq, x, y, r*1.10, r*.98, 13, .15, a, DK); saw(fq, x, y, r*1.05, r*.93, 13, .15, a, C[0]); saw(fq, x, y, r*.82, r*.70, 11, .16, a, DK); saw(fq, x, y, r*.79, r*.67, 11, .16, a, C[1]); heart(fq, x, y, r*.47, a, DK); heart(fq, x, y, r*.41, a, C[2]); heart(fq, x, y, r*.31, a, C[3])
        for b in (-.5, 0, .5): fq.L(rot([(-r*.20, 0), (r*.16*math.cos(b), r*.22*math.sin(b))], a, (x, y)), C[4], 2.4); u, v = rot([(r*.18*math.cos(b), r*.24*math.sin(b))], a, (x, y))[0]; fq.E(u, v, r*.055, r*.055, C[4])
    for x, y, r, t, i in sorted(big, key=lambda b: -b[2]):
        if x < 60 or y < 60: continue
        if t == 'P': pal(x, y, r, 0 if x < W else 0, ((BLU, ROS, WIN, MAD, CRM), (RED, OLV, WIN, ROS, CRM))[i % 2])
        elif t == 'M': pal(x, y, r, math.pi/2, (WIN, BRW, RED, CRM, BLU)); 
        elif t == 'R': saw(fq, x, y, r*1.08, r*1.08, 11, .15, 0, DK); saw(fq, x, y, r*1.02, r*1.02, 11, .15, 0, BLU); petals(fq, x, y, r*.80, 8, DK, 0, .50); petals(fq, x, y, r*.75, 8, ROS, 0, .46); petals(fq, x, y, r*.42, 8, RED, .39, .5); fq.E(x, y, r*.20, r*.20, CRM); fq.E(x, y, r*.10, r*.10, RED)
        else:  # cross: ochre flower, four red ones, four dark ones at the corners
            for d in range(4): a = d*math.pi/2; u, v = x+52*math.cos(a), y+52*math.sin(a); petals(fq, u, v, 29, 4, DK, a+.785, .66); petals(fq, u, v, 26, 4, RED, a+.785, .62); fq.E(u, v, 5, 5, DK)
            for d in range(4): a = d*math.pi/2+.785; u, v = x+72*math.cos(a), y+72*math.sin(a); petals(fq, u, v, 26, 6, MAD, a, .52); fq.E(u, v, 10, 10, DK); fq.E(u, v, 4.5, 4.5, ROS)
            petals(fq, x, y, 31, 6, DK, 0, .58); petals(fq, x, y, 28, 6, OCR, 0, .54); fq.E(x, y, 7, 7, ROS); fq.E(x, y, 3, 3, CRM)
    for x, y in stars: petals(fq, x, y, 36, 8, DK, .39, .50); petals(fq, x, y, 33, 8, CRM, .39, .42); petals(fq, x, y, 20, 8, RED, 0, .5); fq.E(x, y, 6, 6, OCR)
    for x, y, r, t, i in big:  # hooked red leaves beside the palmettes
        if t in 'PM':
            for s1 in (-1, 1):
                for s2 in (-1, 1): u, v = (x+s1*r*.95, y+s2*r*1.02) if t == 'P' else (x+s1*r*1.02, y+s2*r*.95); a = math.atan2(s2, s1); crescent(fq, u-s1*6, v-s2*6, 25, a-1.15, a+1.15, 9, ROS if t == 'P' else MAD, DK)
    # border: dark guards with beads, red band
    lines(q, [(0, 5, BRW), (5, 8, DK)]); beads = lambda a, b: along(q, (a+b)/2, 14, lambda x, y, an, i: (leaf(q, *rot([(-6, 3)], an+.7, (x, y))[0], 13, an+.7, OCR if i % 2 else CRM, .30), q.E(x, y, 2.4, 2.4, RED)))
    frame(q, 8, 32, (44, 30, 30)); beads(8, 32); lines(q, [(32, 35, DK), (35, 163, MAD), (163, 166, DK)]); frame(q, 166, 190, (44, 30, 30)); beads(166, 190); lines(q, [(190, 195, DK)]); m = 99
    def split(x, y, an, s):  # ivory leaf across the band, split at both ends
        P = curve([(-15*s, -56), (6*s, -36), (13*s, -14), (0, 0), (-10*s, 16), (-4*s, 38), (18*s, 55)], 14); L = rot(P, an, (x, y)); q.L(L, DK, 13); q.L(L, CRM, 9.5)
        for px, py, a in ((6*s, -36, -2.6 if s > 0 else -.5), (13*s, -14, .2 if s > 0 else 2.9), (-10*s, 16, 2.9 if s > 0 else .2), (-4*s, 38, .5 if s > 0 else 2.6)): u, v = rot([(px, py)], an, (x, y))[0]; leaf(q, u, v, 19, an+a, CRM, .34)
    def motif(x, y, an, i):
        k = i % 4
        if k % 2: petals(q, x, y, 43, 6, RED, an, .46); petals(q, x, y, 27, 8, DK, an, .50); petals(q, x, y, 24, 8, ROS, an, .42); petals(q, x, y, 13, 4, CRM, an+.785, .5); q.E(x, y, 4, 4, RED); [leaf(q, *rot([(s1*20, s2*30)], an, (x, y))[0], 22, an+math.atan2(s2, s1*.55), (OLV, (26, 30, 56), BLU)[(i+s1+s2) % 3], .32) for s1 in (-1, 1) for s2 in (-1, 1)]; [petals(q, *rot([(0, s2*46)], an, (x, y))[0], 10, 5, (26, 30, 56), 0, .5) for s2 in (-1, 1)]
        else:
            C = ((26, 30, 56), CRM, BLU, OLV, ROS) if k == 0 else (OCR, BRW, CRM, RED, OLV); saw(q, x, y, 47, 40, 9, .12, an+math.pi/2, DK); saw(q, x, y, 44, 37, 9, .12, an+math.pi/2, C[1]); saw(q, x, y, 38, 31, 9, .12, an+math.pi/2, C[0]); heart(q, x, y, 21, an+math.pi/2, C[2]); heart(q, x, y, 14, an+math.pi/2, C[3]); q.E(x, y, 5, 5, C[4])
            for s in (-1, 1): u, v = rot([(s*45, 0)], an, (x, y))[0]; petals(q, u, v, 9, 5, CRM, 0, .5)
    for L, hor in ((W, 1), (H, 0)):
        n = round((L-m)/129); p = (L-m)/n
        for i in range(n+1):
            t = L-p*i; an = 0 if hor else -math.pi/2; X = lambda t: (t, m) if hor else (m, t)
            if i < n: split(*X(t-p*.5), an, 1 if i % 2 else -1)
            if i < n: motif(*X(t), an, i)
    q.P([(m-52, m-52), (m+52, m-52), (m+52, m+52), (m-52, m+52)], MAD); petals(q, m, m, 50, 8, DK, .39, .44); petals(q, m, m, 46, 8, CRM, .39, .38); petals(q, m, m, 30, 8, (26, 30, 56), 0, .5); petals(q, m, m, 17, 8, ROS, .39, .5); q.E(m, m, 5, 5, CRM)
    q.im.paste(fq.im.crop((F0*SS, F0*SS, W*SS, H*SS)), (F0*SS, F0*SS)); weave(q, 'clmahal', 640, 1287, 41, .06, (236, 226, 200), .016, .08, mute=.12)
@design
def bijar():  # Second Floor Living Hall, photographs 343 and 346: black field crowded with jagged dark red flowers, ivory rosettes with red hearts, ochre rings, curled taupe leaves; madder border
    MID, IVO, RED, ROS, RUS, OCR, OLV, SLT, DK, PLM = (22, 19, 30), (208, 180, 152), (134, 36, 42), (164, 84, 82), (138, 70, 60), (164, 128, 82), (112, 98, 84), (66, 72, 92), (13, 11, 18), (84, 32, 48); W, H = 700, 1190; q = Q(W, H, MID); fq = Q(W, H, MID); R = random.Random(23)
    pts, grid = [], {}
    for _ in range(60000):  # small flowers everywhere
        x, y = R.uniform(120, W), R.uniform(120, H); c = (int(x//13), int(y//13))
        if all((x-u)**2+(y-v)**2 > 150 for a in (-1, 0, 1) for b in (-1, 0, 1) for u, v in grid.get((c[0]+a, c[1]+b), ())): grid.setdefault(c, []).append((x, y)); pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        a = R.uniform(0, 6.28); r = R.uniform(4.2, 6.6); fq.L([(x-9*math.cos(a), y-9*math.sin(a)), (x+9*math.cos(a), y+9*math.sin(a))], (52, 56, 50), 1.3); star(fq, x, y, r, (RED, PLM, RED, ROS, PLM, SLT, RED, PLM, OCR)[i % 9], (DK, IVO, DK, RED)[i % 4], 5+i % 2)
    w, h = 118, 96  # half drop repeat
    IV = ((.5, 0), (.22, .5), (.0, .30), (-.24, .02)); LF = [((e, dx, dy)) for e, (dx, dy) in enumerate(((.31, .34), (-.31, .34), (-.31, -.34), (.31, -.34)))]; big, RR = [], random.Random(8)  # places of the large red flowers: wherever rosettes and leaves leave room, the same in every repeat
    def jag(x, y, r, n, c, a0, d):  # flower with a ragged, feathered outline
        P = [(x+r*(d if m % 2 else 1-.12*(m % 4 == 2))*math.cos(a0+math.pi*m/n), y+r*(d if m % 2 else 1-.12*(m % 4 == 2))*math.sin(a0+math.pi*m/n)) for m in range(2*n)]; fq.P(P, c)
        for m in range(0, 2*n, 2): t = a0+math.pi*m/n; fq.L([(x+r*.62*math.cos(t), y+r*.62*math.sin(t)), (x+r*.98*math.cos(t), y+r*.98*math.sin(t))], c, 2.6)
    def arc(e, dx, dy): a = math.atan2(dy, dx); return [(dx*w-7*math.cos(a)+27*math.cos(a-1.30+.35*(e % 2)+t*2.25/6), dy*h-7*math.sin(a)+27*math.sin(a-1.30+.35*(e % 2)+t*2.25/6)) for t in range(7)]
    occ = [(0, 0, 21)]+[(dx*w, dy*h, 9.4) for dx, dy in IV]+[(x, y, 5.5) for l in LF for x, y in arc(*l)]
    for r in (14.5, 13, 11.5, 10, 8.6):
        for _ in range(1500):
            x, y = RR.uniform(0, w), RR.uniform(0, h)
            if all(math.hypot(x-u-m*w-n*w/2, y-v-n*h) > r*.93+q0 for u, v, q0 in occ for m in (-2, -1, 0, 1, 2) for n in (-1, 0, 1)): occ.append((x, y, r*.93)); big.append((x, y, r, RR.uniform(0, 6)))
    for j in range(int(1100/h)+2):
        for i in range(int(640/w)+2):
            x, y = W-i*w-(w/2 if j % 2 else 0), H-j*h; k = i+2*j
            if x < 60 or y < 60: continue
            for n, (dx, dy, r, a0) in enumerate(big): u, v = x+dx, y+dy; c = ((122, 30, 42), (100, 26, 46), (134, 44, 50), (88, 30, 54), (110, 32, 40))[(n+k) % 5]; jag(u, v, r*1.12, 9, c, a0, .60); jag(u, v, r*.62, 7, ((66, 22, 38), DK, (150, 76, 78), (58, 62, 82))[(n+2*k) % 4], a0+.3, .55); fq.E(u, v, r*.17, r*.17, (ROS, IVO, DK, OCR)[(n+k) % 4])
            for e, (dx, dy) in enumerate(((.31, .34), (-.31, .34), (-.31, -.34), (.31, -.34))): # curled leaves in S shapes round the flower
                cx, cy = x+dx*w, y+dy*h; a = math.atan2(dy, dx); crescent(fq, cx-7*math.cos(a), cy-7*math.sin(a), 27, a-1.30+.35*(e % 2), a+.95+.35*(e % 2), 12.5, (OLV, (98, 90, 88), (106, 96, 78), (92, 80, 74))[(e+k) % 4], DK)
                for t in (-.9, .1, 1.0): fq.L([(cx-7*math.cos(a)+21*math.cos(a+t), cy-7*math.sin(a)+21*math.sin(a+t)), (cx-7*math.cos(a)+31*math.cos(a+t+.12), cy-7*math.sin(a)+31*math.sin(a+t+.12))], DK, 1.0)
            petals(fq, x, y, 21.5, 11, DK, 0, .52); petals(fq, x, y, 20, 11, OCR if k % 2 else RUS, 0, .50); fq.E(x, y, 14.6, 14.6, DK); petals(fq, x, y, 13, 9, (104, 62, 66) if k % 2 else (120, 46, 50), .2, .50); fq.E(x, y, 6.8, 6.8, DK); petals(fq, x, y, 5.8, 6, ROS if k % 2 else IVO, 0, .55); fq.E(x, y, 2.0, 2.0, RED)
            for dx, dy in ((.5, 0), (.22, .5), (.0, .30), (-.24, .02)): u, v = x+dx*w, y+dy*h; fq.E(u, v, 10.6, 10.6, DK); petals(fq, u, v, 9.4, 10, IVO, 0, .50); fq.E(u, v, 4.6, 4.6, RED); star(fq, u, v, 2.4, OCR, RED, 5)
    lines(q, [(0, 7, DK), (7, 9, OCR)])
    def pole(a, b): # slanting two-coloured cord
        frame(q, a, b, DK); [q.P([(t, a), (t+7, a), (t+4, b), (t-3, b)], IVO if i % 2 else RED) for i, t in enumerate(range(int(a), W, 14))]; [q.P([(a, t), (a, t+7), (b, t+4), (b, t-3)], IVO if i % 2 else RED) for i, t in enumerate(range(int(a), H, 14))]
    pole(9, 14); guard(q, 14, 34, (50, 58, 78), RED, DK); pole(34, 39); frame(q, 39, 126, (92, 26, 30)); m = 82.5; BD = Q(W, H, (92, 26, 30))
    for L, hor in ((W, 1), (H, 0)):
        n = max(1, round((L-m)/94)); p = (L-m)/n; f = (lambda a, b: (a, b)) if hor else (lambda a, b: (b, a)); r0 = random.Random(5+hor)
        for i in range(int(L/12)): u, v = f(r0.uniform(m, L), m+r0.uniform(-36, 36)); star(q, u, v, r0.uniform(4, 6), (ROS, MID, OCR, SLT, RUS)[i % 5], DK, 5)
        q.L([f(L-t, m+22*math.sin(t/p*math.pi)) for t in np.arange(0, L-m, 3)], OLV, 3.2)
        for i in range(n+1):
            u, v = f(L-i*p, m); petals(q, u, v, 30, 12, DK, 0, .5); petals(q, u, v, 28, 12, (MID if i % 2 else OCR), 0, .5); petals(q, u, v, 19, 9, (ROS if i % 2 else RED), .2, .55); q.E(u, v, 10, 10, DK); petals(q, u, v, 9, 8, IVO, 0, .55); q.E(u, v, 3.4, 3.4, RED)
            if i < n:
                for s in (-1, 1): u, v = f(L-(i+.5)*p, m+s*17); a = (math.pi/2*s if hor else (0 if s > 0 else math.pi)); crescent(q, u, v, 23, a-1.1, a+1.1, 9, OLV if s > 0 else SLT, DK); petals(q, u, v, 9.5, 8, IVO if (i+s) % 2 else OCR, 0, .55); q.E(u, v, 3.8, 3.8, RED)
    q.P([(m-43, m-43), (m+43, m-43), (m+43, m+43), (m-43, m+43)], (92, 26, 30)); petals(q, m, m, 36, 12, MID, 0, .5); petals(q, m, m, 25, 10, OCR, .2, .55); petals(q, m, m, 16, 8, RED, 0, .55); q.E(m, m, 8, 8, IVO); q.E(m, m, 3, 3, RED)
    pole(126, 131); guard(q, 131, 149, (50, 58, 78), RED, DK); pole(149, 154); lines(q, [(154, 156, DK)]); q.im.paste(fq.im.crop((156*SS, 156*SS, W*SS, H*SS)), (156*SS, 156*SS)); weave(q, 'bijar', W, H, 57, .06, (190, 172, 140), .008, .10, mute=.05)
@design
def paisl():  # Oak Sitting Room, photographs 320, 322, 324: machine-tufted carpet, large red paisleys edged in navy and cream, ragged cream rosettes, double vines, speckled ground
    K = 300; W, H = int(4.9*K), int(7.0*K); R = random.Random(12); RD, DR, OR, NV, BL, CR, TN, OL, BN = (160, 32, 28), (104, 22, 24), (172, 70, 42), (24, 28, 52), (54, 84, 116), (206, 184, 146), (164, 130, 88), (84, 76, 46), (90, 50, 34); q = Q(W, H, RD)
    def shape(P, k, x, y, a, m): C = curve([(m*X*k, Y*k) for X, Y in P]+[(m*P[0][0]*k, P[0][1]*k)], 8); return rot(C, a, (x, y))
    TEAR = [(0,.62),(-.30,.52),(-.46,.24),(-.44,-.10),(-.24,-.40),(.06,-.64),(.40,-.76),(.46,-.62),(.27,-.50),(.20,-.28),(.36,.02),(.43,.30),(.28,.54)]
    def ragged(x, y, r, n, c, d=.20, a0=0):
        P = []
        for i in range(n*2): a = a0+math.pi*i/n; k = r*(1+d*(.55+.45*R.random())*(1 if i % 2 else -1)); P.append((x+k*math.cos(a), y+k*math.sin(a)))
        q.P(P, c)
    def crumb(x, y, r, c):
        P = [(x+r*(.55+.75*R.random())*math.cos(2*math.pi*i/7), y+r*(.55+.75*R.random())*math.sin(2*math.pi*i/7)) for i in range(7)]; q.P(P, c)
    def bud(x, y, r, c1, c2, c3): ragged(x, y, r*1.25, 7, c1, .16); petals(q, x, y, r, 6, c2, R.random()*6, .55); q.E(x, y, r*.34, r*.34, c3)
    def spray(x, y, a, l, c): # small ragged leaf branch
        for j in range(4): t = l*(.25+.25*j); px, py = x+t*math.cos(a), y+t*math.sin(a); [crumb(px+6*math.cos(a+s*1.3), py+6*math.sin(a+s*1.3), 5.6-.6*j, c) for s in (-1, 1)]
    PAL = (RD, DR, BN, RD, OL, OR, DR, BN, RD, OL, DR, BL, OR, BN, RD, NV, TN, OL)
    for _ in range(int(W*H/150)): x, y = R.uniform(0, W), R.uniform(0, H); crumb(x, y, R.uniform(4, 13), (DR, BN, OL, DR, RD, OR, BN)[R.randrange(7)])
    for _ in range(int(W*H/75)): x, y = R.uniform(0, W), R.uniform(0, H); crumb(x, y, R.uniform(2.6, 6.8), PAL[R.randrange(18)])
    TX, TY = 1.16*K, .96*K
    cells = [(i, j) for j in range(-1, 9) for i in range(-1, 6)]
    at = lambda i, j: ((i+(.5 if j % 2 else 0))*TX, j*TY)
    def dvine(P):
        C = curve(P, 34); q.L(C, DR, 11)
        for off in (-5.4, 5.4):
            for i in range(1, len(C)):
                a = math.atan2(C[i][1]-C[i-1][1], C[i][0]-C[i-1][0]); x, y = C[i][0]-off*math.sin(a), C[i][1]+off*math.cos(a)
                if R.random() < .90: crumb(x+R.uniform(-1, 1), y+R.uniform(-1, 1), 2.4, CR if off < 0 else TN)
        for i in range(4, len(C)-3, 9): crumb(C[i][0], C[i][1], 3.2, (OL, OR, BL)[i % 3])
    for i, j in cells:
        x, y = at(i, j); dvine([(x+.10*K, y-.14*K), (x+.26*K, y-.34*K), (x+.52*K, y-.36*K), (x+.74*K, y-.47*K), (x+.98*K, y-.50*K)]); dvine([(x-.12*K, y+.17*K), (x+.02*K, y+.36*K), (x+.26*K, y+.44*K), (x+.52*K, y+.41*K)]); dvine([(x+.70*K, y-.10*K), (x+.86*K, y-.22*K), (x+.92*K, y-.06*K), (x+.84*K, y+.08*K)])
    for i, j in cells:
        x, y = at(i, j); px, py = x+.50*K, y+.05*K; A, B = ((RD, DR), (OR, RD))[(i+j) % 2]; z = .50*K
        q.P(shape(TEAR, z*1.135, px, py, .55, 1), CR if (i+j) % 2 else TN); q.P(shape(TEAR, z*1.10, px, py, .55, 1), NV); q.P(shape(TEAR, z, px, py, .55, 1), A)
        for k in range(150): a, u = R.uniform(0, 6.28), z*.50*math.sqrt(R.random()); crumb(px-.02*z+u*math.cos(a)*.86, py+z*.12+u*math.sin(a)*1.0, R.uniform(2.6, 6.2), (B, RD, OL, B, OR, BN, B, DR, RD, TN)[k % 10])
        for k in range(26): t = k/26; crumb(px+z*(.02+.36*t)+R.uniform(-6, 6), py-z*(.36+.28*t)+R.uniform(-6, 6), R.uniform(2.6, 5), (B, OR, BN, RD)[k % 4])
        bud(px+.0*z, py+.12*z, .125*z, OL, TN, RD); spray(px, py-.10*z, -1.15, .40*z, OL); spray(px-.10*z, py+.34*z, 2.4, .26*z, BN); spray(px+.16*z, py+.26*z, .5, .24*z, BL); bud(px+.17*z, py-.42*z, .060*z, NV, CR, RD)
        # ragged cream rosette, open like lace
        rx, ry = x+.02*K, y+.02*K; r = .20*K; ragged(rx, ry, r*1.12, 17, BN, .28); ragged(rx, ry, r, 15, CR, .34, .2)
        for k in range(120): a, u = R.uniform(0, 6.28), r*R.uniform(.52, 1.06); crumb(rx+u*math.cos(a), ry+u*math.sin(a), R.uniform(2.4, 4.6), (RD, OR, RD, DR, TN, RD)[k % 6])
        ragged(rx, ry, r*.60, 11, RD, .26); ragged(rx, ry, r*.44, 8, NV if (i+j) % 2 else BL, .30, .3)
        for k in range(16): a, u = R.uniform(0, 6.28), r*R.uniform(.25, .46); crumb(rx+u*math.cos(a), ry+u*math.sin(a), 3.0, (RD, BL, OR)[k % 3])
        ragged(rx, ry, r*.27, 7, RD, .25); ragged(rx, ry, r*.11, 5, CR, .2)
        for k in range(11): a = 2*math.pi*k/11; spray(rx+r*1.12*math.cos(a), ry+r*1.12*math.sin(a), a, 20, (OL, BN, DR, OL)[k % 4])
        # half rosette of the second kind, small flowers
        u, v = x+.93*K, y+.20*K; ragged(u, v, .105*K, 11, TN, .34); ragged(u, v, .075*K, 9, DR, .3); ragged(u, v, .050*K, 7, OR, .2); q.E(u, v, 4, 4, CR)
        for dx, dy, r1, c in ((.80, -.30, .060, 0), (.24, -.50, .054, 1), (.74, .44, .050, 0), (.10, .52, .044, 1), (1.02, -.06, .040, 0)):
            u, v = x+dx*K, y+dy*K; ragged(u, v, r1*K*1.2, 9, NV if c == 0 else DR, .22)
            for k in range(8): a = 2*math.pi*k/8+R.uniform(-.2, .2); crumb(u+r1*K*.72*math.cos(a), v+r1*K*.72*math.sin(a), 3.6, (CR, BL if c == 0 else TN)[k % 2])
            crumb(u, v, r1*K*.34, OR if c == 0 else CR)
        for dx, dy, c in ((.94, .06, BL), (.12, .24, OL), (.72, .30, BN), (.60, -.34, OL), (.98, -.32, BL), (.40, -.22, OL), (.30, .50, BL), (.52, -.48, OL)): spray(x+dx*K, y+dy*K, R.uniform(0, 6.28), R.uniform(24, 40), c); crumb(x+dx*K, y+dy*K, 6.5, (OR, TN, RD)[R.randrange(3)])
    # narrow border
    b = int(.17*K); BD = Q(W, H, NV); bq = BD
    def edge(a, c, col): [bq.R(*z, col) for z in ((a, a, W-a, c), (a, H-c, W-a, H-a), (a, a, c, H-a), (W-c, a, W-a, H-a))]
    edge(0, b, (70, 22, 24)); edge(2, 7, CR); edge(b-8, b-3, CR); edge(b-3, b, NV); m = b/2
    for L, f in ((W, lambda t: (t, m)), (W, lambda t: (t, H-m)), (H, lambda t: (m, t)), (H, lambda t: (W-m, t))):
        n = round(L/52)
        for k in range(n+1): u, v = f(L*k/n); sv = q; q = BD; bud(u, v, 11.5, (OL, BL, OR)[k % 3], CR if k % 2 else TN, RD); u, v = f(L*(k+.5)/n); crumb(u, v, 7.5, (RD, OL, BL, OR)[k % 4]); q = sv
    q.im.paste(BD.im.crop((0, 0, W*SS, b*SS)), (0, 0)); q.im.paste(BD.im.crop((0, (H-b)*SS, W*SS, H*SS)), (0, (H-b)*SS)); q.im.paste(BD.im.crop((0, 0, b*SS, H*SS)), (0, 0)); q.im.paste(BD.im.crop(((W-b)*SS, 0, W*SS, H*SS)), ((W-b)*SS, 0))
    # tufts: every one takes the colour of a point close by, so that all outlines are ragged
    kx, ky = int(4.9/.0066*KN), int(7.0/.0066*KN); rs = np.random.RandomState(4); im = np.asarray(q.im); yy, xx = np.mgrid[0:ky, 0:kx]; sx = np.clip((xx+.5+rs.normal(0, .55, xx.shape))*W*SS/kx, 0, W*SS-1).astype(int); sy = np.clip((yy+.5+rs.normal(0, .55, yy.shape))*H*SS/ky, 0, H*SS-1).astype(int)
    q.im = Image.fromarray(im[sy, sx]).resize((W*SS, H*SS), Image.NEAREST); weave(q, 'paisl', round(kx/KN), round(ky/KN), 12, .035, (170, 150, 120), 0, .08, mute=.06, full=True)
@design
def louis15():  # Louis XV Room, photographs 278, 282, 283: worn golden Savonnerie, wine-red band, border of shaded acanthus, soft rose sprays, a gold line with drawn-in corners. The cord fringe is modelled (l15.js)
    q = Q(520, 700, (218, 201, 174)); R0 = random.Random(4); R = random.Random(9); mix = lambda a, b, t: tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
    for i in range(330): x, y, r = R0.uniform(40, 540), R0.uniform(40, 720), R0.uniform(10, 36); q.E(x, y, r*1.5, r, R0.choice([(220, 204, 176), (208, 190, 162), (228, 214, 188), (222, 206, 178), (204, 184, 154), (214, 200, 178), (212, 188, 164)]))
    q.im = q.im.filter(ImageFilter.GaussianBlur(9*SS)); q.d = ImageDraw.Draw(q.im)
    def soft(k): q.im = q.im.filter(ImageFilter.GaussianBlur(k*SS)); q.d = ImageDraw.Draw(q.im)
    for i in range(44): frame(q, 15+i, 16.5+i, mix((178, 122, 88), (218, 201, 174), min(1, max(0, i/36))**1.6))
    # shaded acanthus along the border: overlapping lobes that point inwards and lean towards the corner
    for L, hor in ((q.w, 1), (q.h, 0)):
        f = (lambda a, b: (a, b)) if hor else (lambda a, b: (b, a)); n = int((L-20)/9.5)
        for k in range(n):
            t = L-9.5*k; dp = 26+7*math.sin(k*.83)+R.uniform(-5, 9); w = R.uniform(5, 10)
            for e in range(5): x, y = t+R.uniform(-9, 9), R.uniform(18, dp); c = R.choice([(186, 130, 96), (196, 146, 110), (174, 116, 82), (206, 162, 128), (184, 142, 84), (166, 104, 76)]); q.P([f(x-w*R.uniform(.5, 1), y), f(x-w*.3, y+R.uniform(4, 9)), f(x+w*.35, y+R.uniform(3, 8)), f(x+w*R.uniform(.5, 1), y+R.uniform(-2, 3)), f(x, y-R.uniform(3, 6))], c)
            q.P([f(t-w*.5, dp), f(t, dp+R.uniform(5, 12)), f(t+w*.5, dp+1), f(t, dp-6)], R.choice([(200, 154, 118), (190, 148, 92), (212, 176, 144)]))
    soft(.75); frame(q, 0, 15, (112, 12, 24)); frame(q, 15, 17, (190, 130, 104)); frame(q, 60, 62, (200, 172, 128)); frame(q, 66, 68, (196, 162, 112))
    PK = [(212, 78, 92), (226, 116, 122), (236, 158, 156), (202, 56, 74), (240, 184, 176)]; DK = [(176, 22, 42), (190, 36, 54), (146, 14, 32)]; LF = [(192, 144, 58), (178, 130, 52), (206, 164, 86), (160, 122, 60), (196, 156, 98), (170, 140, 92), (148, 128, 84)]
    def rose(x, y, r):
        for k in range(9): a = k*2.4+R.random(); d = r*R.uniform(.45, .72); e = r*R.uniform(.42, .60); q.E(x+d*math.cos(a), y+d*math.sin(a), e, e*R.uniform(.7, 1), R.choice(PK))
        for k in range(7): a = k*.9+R.random(); d = r*R.uniform(.18, .46); q.L([(x+d*math.cos(a+u*.25), y+d*math.sin(a+u*.25)) for u in range(5)], R.choice(DK if k % 2 else PK), r*.13)
        for k in range(4): a = R.uniform(0, 6.3); q.E(x+r*.16*math.cos(a), y+r*.16*math.sin(a), r*.20, r*.16, R.choice(DK))
        for k in range(3): a = R.uniform(3.4, 5.6); q.L([(x+r*.72*math.cos(a+u*.2), y+r*.72*math.sin(a+u*.2)) for u in range(4)], (242, 206, 180), r*.10)
    def cloud(x, y, r, n, k=.5):  # tone on tone leaves
        for i in range(n): a = R.uniform(0, 6.3); d = r*math.sqrt(R.random()); leaf(q, x+d*math.cos(a), y+d*.62*math.sin(a), R.uniform(12, 24), R.uniform(0, 6.3), mix(R.choice([(196, 172, 140), (188, 164, 132), (204, 170, 146), (190, 152, 92), (180, 160, 132), (208, 184, 158)]), (218, 201, 174), k), .40)
    def spray(x, y, r, n=3, fade=0):
        for k in range(5+3*n): a = R.uniform(0, 6.3); d = r*R.uniform(.7, 1.9); X, Y = x+d*math.cos(a), y+d*math.sin(a)*.8; c = mix(R.choice(LF), (218, 201, 174), fade); leaf(q, X, Y, r*R.uniform(.7, 1.15), a+R.uniform(-.7, .7), c, .36); q.L([(X, Y), (X+r*.7*math.cos(a), Y+r*.7*math.sin(a))], mix(c, (236, 214, 160), .5), max(.7, r*.05))
        for k in range(n): a = 2.1*k+R.uniform(-.3, .3); d = 0 if k == 0 else r*R.uniform(1.15, 1.45); rose(x+d*math.cos(a), y+d*math.sin(a)*.8, r*(1 if k == 0 else R.uniform(.52, .74)))
        for k in range(n+1): a = R.uniform(0, 6.3); d = r*R.uniform(1.7, 2.3); q.L([(x+r*.8*math.cos(a), y+r*.7*math.sin(a)), (x+d*math.cos(a+.15), y+d*.8*math.sin(a+.15))], R.choice(LF), 1.3); q.E(x+d*math.cos(a+.15), y+d*.8*math.sin(a+.15), r*.20, r*.17, R.choice(PK+DK))
    def trail(pts):
        P = curve(pts, 14); q.L(P, (158, 122, 70), 1.7)
        for k in range(4, len(P)-3, 5): a = math.atan2(P[k+1][1]-P[k][1], P[k+1][0]-P[k][0]); leaf(q, *P[k], R.uniform(9, 14), a+(1 if k % 2 else -1)*R.uniform(.6, 1.1), R.choice(LF), .36)
    for x, y in ((120, 122), (190, 108), (262, 110), (326, 104), (388, 108), (454, 106), (520, 110), (112, 196), (108, 268), (106, 336), (108, 404), (106, 472), (108, 540), (106, 620), (108, 700)): cloud(x, y, 40, 26, .22)
    soft(.6)
    trail([(112, 116), (170, 92), (230, 124), (300, 96), (360, 122), (430, 94), (520, 116)]); trail([(116, 112), (92, 180), (124, 250), (94, 330), (122, 410), (94, 490), (122, 570), (96, 640), (112, 700)])
    spray(120, 122, 21, 5); [spray(x, y, r, n) for x, y, r, n in ((262, 110, 14, 3), (388, 108, 15, 3), (520, 110, 17, 4), (108, 268, 14, 3), (108, 404, 16, 4), (108, 540, 14, 3), (108, 700, 17, 4))]
    ln = curve([(176, 700), (176, 560), (176, 420), (176, 300), (177, 262), (186, 240), (206, 232), (222, 242), (220, 256), (208, 254)], 12); l2 = curve([(222, 244), (232, 226), (236, 204), (232, 188), (244, 177), (270, 176), (350, 176), (440, 176), (520, 176)], 12)
    for P in (ln, l2): q.L([(x+1.4, y+1.4) for x, y in P], (160, 112, 52), 2.4); q.L(P, (200, 150, 66), 3.0); q.L([(x-.9, y-.9) for x, y in P], (228, 194, 126), 1.0)
    for x, y, a in ((206, 232, .6), (236, 204, 2.6), (232, 188, 1.2), (186, 240, 3.6)): leaf(q, x, y, 15, a, (196, 146, 62), .34)
    for x, y, r in ((262, 270, 46), (360, 236, 40), (470, 232, 40), (232, 380, 40), (226, 500, 42), (226, 640, 42)): cloud(x, y, r, 22, .55)
    for i in range(30): t = i/30*math.pi*.5; cloud(520-138*math.cos(t), 700-186*math.sin(t), 15, 4, .30)
    for t in (.12, .55, .98, 1.42): rose(520-138*math.cos(t), 700-186*math.sin(t), 11)
    cloud(520, 700, 66, 34, .25)
    spray(520, 700, 22, 5); soft(.8); weave(q, 'louis15', 520, 700, 23, .03, fr=0, wear=.14, mute=.05)
@design
def pale():  # Mrs. Vanderbilt's bedroom: nearly plain grey-beige carpet, a thin chain of small scrolls near its edge (int 307, 309)
    q = Q(520, 680, (212, 203, 186)); R0 = random.Random(8); R = random.Random(12)
    for i in range(330): x, y, r = R0.uniform(0, 540), R0.uniform(0, 700), R0.uniform(8, 22); q.E(x, y, r*1.3, r, R0.choice([(209, 200, 182), (215, 207, 190), (207, 197, 180), (214, 205, 187), (211, 204, 190)]))
    q.im = q.im.filter(ImageFilter.GaussianBlur(4*SS)); q.d = ImageDraw.Draw(q.im); A, B = (166, 140, 112), (178, 156, 130); lines(q, [(0, 7, (196, 180, 156)), (38, 40, A), (60, 61.6, A)])
    for L, hor in ((q.w, 1), (q.h, 0)):
        f = (lambda a, b: (a, b)) if hor else (lambda a, b: (b, a))
        for i in range(int((L-30)/22)):
            t = L-11-22*i; k = 1 if i % 2 else -1
            if t < 44: continue
            q.L(curve([f(t-10, 50-4*k), f(t-4, 50+5*k), f(t+4, 50+4*k), f(t+5, 50-2*k), f(t, 50-3*k), f(t-1, 50+k)], 6), A, 1.6); leaf(q, *f(t+6, 50), 6, i*1.3, B, .3)
    for i in range(70): # faint flowers in the field
        x, y = R.uniform(84, 520), R.uniform(84, 680); c = R.choice([(196, 182, 160), (200, 178, 158), (190, 184, 166), (204, 190, 166)]); petals(q, x, y, R.uniform(7, 13), 6, c, R.uniform(0, 3), .5); [leaf(q, x+9*math.cos(a), y+9*math.sin(a), R.uniform(12, 20), a+.4, (192, 184, 160), .3) for a in (R.uniform(0, 6), R.uniform(0, 6), R.uniform(0, 6))]
    weave(q, 'pale', 520, 680, 29, .014, (222, 212, 194), .012, .16, mute=.02, gap=.60)
os.makedirs(OUT, exist_ok=True)
@design
def stripe():  # Gun Room, photographs 088 and 219: rust and brown stripes with small flowers between narrow cream lines, cream border with a dark vine
    RF, BR, CR, DR, OL, DG = (150,58,40), (92,58,40), (204,182,136), (92,26,26), (158,112,62), (44,48,50)
    W, H = 344, 560; q = Q(W, H, RF); P, C = 51, 12; R = random.Random(9)
    for i in range(8):
        cx = W-i*P; col = (RF, BR)[i % 2]; hb = (P-C)/2; q.R(cx-hb, 0, cx+hb, H, col)
        for j in range(24): # flowers and buds along the stripe
            y = H-j*25-(12 if i % 2 else 0)
            if y < 40: continue
            if (i+j) % 2 == 0:
                q.E(cx, y, 9.5, 9.5, DR if i % 2 == 0 else (52,32,26)); petals(q, cx, y, 9, 6, (OL, RF)[i % 2]); petals(q, cx, y, 5.2, 6, (CR, OL)[i % 2], .5); q.E(cx, y, 1.8, 1.8, DR)
            else:
                for s in (-1, 1): leaf(q, cx, y, 13, math.pi/2+s*.95, (DG, DR)[i % 2], .22*s); leaf(q, cx, y, 13, -math.pi/2+s*.95, (DR, DG)[i % 2], .22*s)
                q.E(cx, y, 3.2, 3.2, (CR, OL)[i % 2])
        x0, x1 = cx-hb-C, cx-hb; q.R(x0, 0, x1, H, CR); q.R(x0, 0, x0+1.6, H, DR); q.R(x1-1.6, 0, x1, H, DR)
        for j in range(100): # crosswise dashes, or a chain of lozenges
            y = H-j*7
            if i % 2: q.P([(x0+2.6, y), ((x0+x1)/2, y-2.9), (x1-2.6, y), ((x0+x1)/2, y+2.9)], (DR, DG, RF)[j % 3])
            else: q.R(x0+3, y-1.4, x1-3, y+1.4, (DR, (120,60,36))[j % 2])
    # borders: rust edge, chequered line, cream band with a dark vine, line
    lines(q, [(0, 9, (70,34,28)), (9, 15, RF)]); checks(q, 15, 21, CR, DR, 6); frame(q, 21, 50, CR); m = 35.5
    for L, hor in ((W, 1), (H, 0)):
        n = round((L-m)/26); p = (L-m)/n; pts = [(L-p*i, m+(7 if i % 2 else -7)) for i in range(n+1)]; pts = [(x, y) if hor else (y, x) for x, y in pts]; q.L(curve(pts), DG, 1.9)
        for i in range(n):
            t = L-p*i; s = 1 if i % 2 else -1; X, Y = (t, m-s*3.5) if hor else (m-s*3.5, t); a = 0 if hor else math.pi/2
            q.P(rot([(-6.5,0),(-2.5,-5.6),(4,-4.4),(7,0),(4,4.4),(-2.5,5.6)], a+(.6 if i % 2 else -.6), (X, Y)), (DR, (120,66,34), DG)[i % 3]); q.E(X, Y, 2.0, 2.0, CR)
            for k in (-1, 1): leaf(q, *((t+k*p*.36, m+s*8) if hor else (m+s*8, t+k*p*.36)), 8.5, a+(0 if k > 0 else math.pi), (RF, DG)[i % 2], .30*k)
    checks(q, 50, 56, CR, DR, 6); lines(q, [(56, 59, DR)])
    weave(q, 'stripe', 280, 455, 7, .09, fringe=(206, 188, 150), fr=.012, wear=.24, mute=.16, gap=.55)
@design
def smoking():  # Smoking Room, straightened from photographs 100 and 354: red field with toothed ends, midnight medallion with small flowers round a terracotta heart, pendants, slate corners; two chequered cream bands. 1.92 x 3.32 m
    RD, SL, CR, NV, TE, BR, DK, OC = (152,46,32), (56,68,72), (192,170,126), (22,24,36), (168,86,62), (84,40,36), (28,20,22), (168,128,78); q = Q(350, 605, SL); R = random.Random(12); c = (350, 605)
    lines(q, [(0,17,(108,38,34)), (17,19,DK), (19,45,CR), (45,47,DK), (47,87,BR), (87,89,DK), (89,115,CR), (115,117,DK)])
    def lattice(a, b):  # chequered band: dark lozenges with a cream heart between dark half lozenges
        m, k = (a+b)/2, (b-a)/2-1.5
        def one(x, y, t, i):
            q.P(rot([(-k*.86,0),(0,-k*.86),(k*.86,0),(0,k*.86)], t, (x,y)), (BR, NV, (112,46,40))[i % 3]); q.P(rot([(-k*.34,0),(0,-k*.34),(k*.34,0),(0,k*.34)], t, (x,y)), CR)
            for u in (-1, 1): q.P(rot([(-k*.98-k*.42,u*(k+1.5)),(-k*.98,u*k*.42),(-k*.98+k*.42,u*(k+1.5))], t, (x,y)), DK)
        along(q, m, k*1.96, one, lambda x, y: one(x, y, 0, 0))
    lattice(19, 45); lattice(89, 115)
    along(q, 67, 21, lambda x, y, a, i: (star(q, x, y, 7.2, (RD, SL, OC, (120,96,80))[i % 4], CR if i % 2 else DK, 6), q.L(rot([(10,-9),(6,0),(10,9)], a, (x,y)), (116,84,70), 1.6)), lambda x, y: star(q, x, y, 9, RD, CR, 6))
    # slate ground: red branches, rosettes in red, ochre and cream
    for P in ([(124,560),(134,520),(158,500),(140,470),(128,440)], [(166,420),(140,398),(130,360),(152,340)], [(126,320),(148,300),(160,268),(134,250)], [(128,214),(150,196),(148,164),(176,150)], [(184,132),(212,150),(240,136),(262,158)], [(262,124),(286,136),(316,122)], [(186,204),(206,184),(232,200)]): q.L(curve(P, 9), (136,48,36), 5)
    for i, (x, y, r) in enumerate(((146,585,9),(138,545,10),(160,522,7),(132,492,8),(156,462,10),(136,424,9),(162,392,8),(134,376,8),(150,352,9),(132,334,7),(162,316,8),(138,284,10),(160,246,8),(134,230,8),(150,178,15),(131,146,10),(190,168,11),(222,166,15),(170,132,10),(206,134,12),(248,140,13),(262,176,9),(290,126,11),(240,190,8),(176,200,8),(322,124,6))): jag = (RD, (148,92,70), OC, (126,60,56))[i % 4]; star(q, x, y, r*1.16, DK, DK, 8); star(q, x, y, r, jag, CR, 8); q.E(x, y, r*.24, r*.24, NV)
    for _ in range(80): x, y = R.uniform(121, 345), R.uniform(121, 600); a = R.uniform(0, 6.28); (x < 172 or y < 200) and leaf(q, x, y, 9, a, ((92,108,102), OC, (120,60,50), (140,150,138))[_ % 4], .32)
    # red field with a gable and rounded teeth
    F = [(350,84),(337,97),(320,112),(302,130),(287,150),(276,172),(269,200)]
    for k in range(3): x = 269-29.67*k; F += [(x-3,199), (x-9,192.5), (x-16,192), (x-23,197), (x-28,207), (x-29.75,214)] if k < 2 else [(x-3,206), (x-9,199.5), (x-16,199), (x-24,203), (180,212)]
    F += [(180,605)]
    for g, col in ((5.5, DK), (3.2, OC), (0, RD)): q.P([(x-(g if x < 340 else 0), y-g*(1 if y < 600 else 0)) for x, y in F]+[c], col)
    # anchor in the gable
    A = curve([(350,176),(334,172),(318,160),(302,156),(294,166),(302,177),(313,173)], 8); q.L(A, DK, 11); q.L(A, CR, 7); q.L(A, (150,60,44), 2.4); q.L(curve([(350,160),(338,152),(332,142),(341,134),(350,132)], 6), CR, 5); star(q, 350, 122, 14, DK, DK, 6); star(q, 350, 122, 11.5, CR, (150,60,44), 6); q.P([(350,150),(340,160),(350,170)], CR)
    # midnight lozenge between gable and medallion
    Z = [(350,184),(340,190),(334,200),(322,202),(316,212),(304,214),(295,224),(304,234),(316,236),(322,246),(334,248),(340,258),(350,264)]
    for k, col in ((1.10, DK), (1.05, CR), (.95, NV)): q.P([(350+(x-350)*k, 224+(y-224)*k) for x, y in Z]+[(350,224)], col)
    for a in range(8): t = math.pi*a/4; leaf(q, 350, 224, (30 if a % 2 == 0 else 24), t, CR, .24)
    star(q, 350, 224, 8, (160,84,60), CR, 6); q.L([(350,264),(350,276)], CR, 3)
    # medallion with stepped, scalloped outline
    M = [(350,274),(342,286),(336,300),(329,306),(326,322),(316,328),(313,344),(303,350),(300,366),(288,370),(283,384),(270,386),(264,398),(250,400),(243,412),(229,414),(222,427),(209,429),(203,442),(192,448),(188,462),(188,605)]
    for g, col in ((6.0, DK), (4.0, OC), (1.6, CR), (0, NV)): q.P([(x-g*(1 if x < 346 else 0), y-g*1.2*(1 if y < 600 else 0)) for x, y in M]+[c], col)
    inside = lambda x, y, e=9: any(True for _ in (0,)) and y > 274 and x > max(188+e, min(350, 350-(y-e*1.4-274)*1.02 if y < 366 else 300-(y-e*1.4-366)*1.36)) and not (x > 252-e and y > 436-e and x > 350-(y-426+e)*1.25)
    C = [(CR, (150,62,48)), ((156,72,54), CR), (CR, OC), ((112,132,136), CR), (OC, DK), (CR, (92,108,112))]; pts = []
    for _ in range(9000):
        x, y = R.uniform(190, 352), R.uniform(276, 606)
        if inside(x, y, 13) and all((x-u)**2+(y-v)**2 > (r_+9.4)**2 for u, v, r_ in pts): pts.append((x, y, R.uniform(6.0, 11.5)))
    for a, b in zip(pts, pts[1:]): pass
    for i, (x, y, r) in enumerate(pts):
        n = min((p for p in pts if p != (x, y, r)), key=lambda p: (p[0]-x)**2+(p[1]-y)**2); q.L([(x, y), (n[0], n[1])], ((92,100,84), OC)[i % 2], 1.8)
    for i, (x, y, r) in enumerate(pts): a, b = C[i % 6]; star(q, x, y, r, a, b, 5+i % 3); leaf(q, x+r*.7, y+r*.5, 9, i*1.3, CR if i % 3 else OC, .34)
    # terracotta heart with a cream comb round it
    I = [(350,436),(338,450),(322,460),(308,474),(292,484),(279,500),(270,520),(266,542),(266,605)]; per = I[:]
    for (x0, y0), (x1, y1) in zip(per, per[1:]):
        L = math.dist((x0,y0),(x1,y1)); m = max(1, round(L/7.5)); nx, ny = -(y1-y0)/L, (x1-x0)/L
        for j in range(m): t = (j+.5)/m; x, y = x0+(x1-x0)*t, y0+(y1-y0)*t; s_ = 1 if (nx*(x-350)+ny*(y-605)) > 0 else -1; q.P([(x-(x1-x0)/L*2.6, y-(y1-y0)/L*2.6), (x+(x1-x0)/L*2.6, y+(y1-y0)/L*2.6), (x+s_*nx*11, y+s_*ny*11)], CR)
    for g, col in ((3, CR), (0, TE)): q.P([(x-g*(1 if x < 346 else 0), y-g*(1 if y < 600 else 0)) for x, y in I]+[c], col)
    q.L([(292,512),(292,600)], (88,42,38), 2.8); q.L([(296,500),(316,482),(336,470)], (88,42,38), 2.4); q.L(curve([(350,500),(326,512),(312,536),(322,560),(306,584)],8), (88,42,38), 2.2)
    for i, (x, y, r) in enumerate(((350,462,8),(350,492,9),(350,556,13),(350,526,8),(330,486,7),(322,512,8),(334,540,7),(318,560,8),(332,588,8),(304,528,7),(302,574,7),(280,552,6),(281,588,6),(304,498,6))): star(q, x, y, r*1.15, (92,44,40), (92,44,40), 6); star(q, x, y, r, ((196,136,104), (92,56,58), OC)[i % 3], CR if i % 2 else DK, 6); leaf(q, x-r, y+r, 10, 2.4+i, (100,52,44), .28)
    weave(q, 'smoking', 264, 456, 31, .05, (150,140,120), .012, .12)
for n in (sys.argv[1:] or D): D[n]()

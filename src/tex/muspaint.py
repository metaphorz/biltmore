# muspaint.py : the painted bands of the Music Room after the photographs int 313 and 317, eight side by side as in the layer 'sten' (1/8 of the width each, eight band widths long, v = 0 at the bottom)
# 0 joist with acanthus and bells, 1 joist with rosettes and bars, 2 beam with horseshoe links, 3 frieze with lilies, 4 beam with stars, 5 green ground of the billets
import numpy as np, math, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
N = 2048; Q = 2; W = N*Q; U = W/8; TAU = 2*math.pi
im = Image.new('RGB', (W, W), (120, 90, 70)); d = ImageDraw.Draw(im); C = lambda h: (h >> 16 & 255, h >> 8 & 255, h & 255)
NAVY, BLACK, RED, CREAM, GOLD, DARK = C(0x1d2f42), C(0x2a2224), C(0xb23a34), C(0xefd9a4), C(0xcfa348), C(0x3a2418)
def P(k, s, h): return ((k+.02+.96*h)*U, W-s*U)
def poly(k, p, c):
    s0, s1 = min(s for s, _ in p), max(s for s, _ in p)
    for o in (-8, 0, 8):
        if s1+o < -.05 or s0+o > 8.05: continue
        d.polygon([P(k, s+o, h) for s, h in p], fill=c)
def line(k, p, c, w):
    s0, s1 = min(s for s, _ in p), max(s for s, _ in p)
    for o in (-8, 0, 8):
        if s1+o < -.1 or s0+o > 8.1: continue
        q = [P(k, s+o, h) for s, h in p]; d.line(q, fill=c, width=max(1, round(w*U)), joint='curve'); r = w*U/2
        for x, y in (q[0], q[-1]): d.ellipse([x-r, y-r, x+r, y+r], fill=c)
def disc(k, s, h, r, c, e=1): poly(k, [(s+r*math.cos(a)*e, h+r*math.sin(a)) for a in np.linspace(0, TAU, 28)[:-1]], c)
def rect(k, h0, h1, c): d.rectangle([(k+.02+.96*h0)*U if h0 > 0 else k*U, 0, (k+.02+.96*h1)*U if h1 < 1 else (k+1)*U, W], fill=c)
def bez(a, b, c, e, n=14): t = np.linspace(0, 1, n)[:, None]; a, b, c, e = map(np.array, (a, b, c, e)); return [tuple(p) for p in (1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*e]
def leaf(k, s, h, a, l, w, c, bend=0): # leaf from its root, bent to one side
    n = 12; L, R = [], []; x, y = s, h
    for i in range(n+1):
        t = i/n; b = a+bend*t; ww = w*l*math.sin(math.pi*min(1, t*.93+.07)**.75)*.5; L.append((x-math.sin(b)*ww, y+math.cos(b)*ww)); R.append((x+math.sin(b)*ww, y-math.cos(b)*ww)); x += l/n*math.cos(b); y += l/n*math.sin(b)
    poly(k, L+R[::-1], c)
# 0 and 1: joists, pale green between gold lines
for k in (0, 1):
    rect(k, 0, 1, C(0x84b4a0)); rect(k, 0, .055, DARK); rect(k, .945, 1, DARK); rect(k, .055, .10, GOLD); rect(k, .90, .945, GOLD); rect(k, .10, .112, DARK); rect(k, .888, .90, DARK)
n = 5; T = 8/n
for i in range(n):
    s = i*T; m = lambda t: .50+.20*math.sin(TAU*t) # wavy stem, an acanthus on one side and a bell on the other in turn
    line(0, [(s+T*t, m(t)) for t in np.linspace(0, 1, 40)], NAVY, .030)
    for q, sg in ((0, 1), (.5, -1)):
        S = s+T*(q+.02); H = m(q+.02); sp = [(S+T*.50*t, .5+sg*(-.02+.30*math.sin(math.pi*(t*.86+.05)))) for t in np.linspace(0, 1, 26)]; line(0, sp[:22], NAVY, .055)
        for j in range(9): # lobes of the acanthus
            t = .10+.80*j/8; a = sp[int(t*25)]; b = sp[min(25, int(t*25)+1)]; an = math.atan2(b[1]-a[1], b[0]-a[0]); l = .20*(1-.45*t); leaf(0, a[0], a[1], an+sg*1.05, l, .42, NAVY, sg*.5); leaf(0, a[0], a[1], an-sg*.95, l*.75, .42, NAVY, -sg*.5)
        x, y = S+T*.40, .5-sg*.21; line(0, bez((S+T*.28, .5+sg*.12), (S+T*.33, .5), (S+T*.36, .5-sg*.10), (x, y)), NAVY, .024)
        for b, l, c in ((-.75, .23, RED), (.75, .23, RED), (0, .28, RED), (-.38, .15, CREAM), (.38, .15, CREAM)): leaf(0, x-.06, y, b, l, .50, c)
        disc(0, x-.05, y, .050, CREAM); disc(0, x+.30, y-sg*.02, .022, CREAM); disc(0, x-.20, y-sg*.02, .020, CREAM)
n = 4; T = 8/n
for i in range(n):
    s = i*T+.55
    for j in range(8):
        a = TAU*j/8; r = .335 if j % 2 == 0 else .42; line(1, [(s, .5), (s+r*.80*math.cos(a), .5+r*.80*math.sin(a))], NAVY, .036)
        for t, l in ((.42, .15), (.62, .14), (.80, .10)): [leaf(1, s+r*t*math.cos(a), .5+r*t*math.sin(a), a+b, l*r/.38, .42, NAVY, -b*.3) for b in (.85, -.85)]
        leaf(1, s+r*.62*math.cos(a), .5+r*.62*math.sin(a), a, r*.42, .55, NAVY)
    disc(1, s, .5, .098, CREAM); [disc(1, s+.075*math.cos(a), .5+.075*math.sin(a), .030, CREAM) for a in np.linspace(0, TAU, 9)[:-1]]; disc(1, s, .5, .035, GOLD)
    for h in (.36, .64): poly(1, [(s+.62, h-.050), (s+1.36, h-.050), (s+1.36, h+.050), (s+.62, h+.050)], RED)
# 2 and 4: main beams, brick red between ropes
for k in (2, 4):
    rect(k, 0, 1, C(0xa94c40)); rect(k, 0, .035, C(0x702a20)); rect(k, .965, 1, C(0x702a20))
    for h0, h1, sg in ((.055, .135, 1), (.865, .945, -1)):
        m = 56
        for j in range(m): s = 8*j/m; e = .085*sg; poly(k, [(s, h0), (s+.095, h0), (s+.095+e, h1), (s+e, h1)], CREAM if j % 2 else BLACK)
n = 6; T = 8/n
for i in range(n):
    s = (i+.5)*T
    for g in (-1, 1): # two horseshoes, open towards each other, linked by two bars
        arc = [(s+g*(.055+.185*(1-math.cos(a)) if False else .06)+g*.195+g*.195*math.cos(a), .5+.205*math.sin(a)) for a in np.linspace(-2.45, 2.45, 34)]; line(2, arc, BLACK, .062)
        for e in (arc[0], arc[-1]): u = 1 if e[1] > .5 else -1; leaf(2, e[0], e[1], math.atan2(u*.4, -g*1.), .11, .60, BLACK, 0); disc(2, e[0]+g*.01, e[1]+u*.05, .034, BLACK)
        x = s+g*.455; line(2, [(x+g*.02, .5), (x+g*.085, .5)], BLACK, .040)
        for u in (-1, 1): line(2, bez((x+g*.06, .5+u*.02), (x+g*.10, .5+u*.08), (x+g*.05, .5+u*.16), (x+g*.10, .5+u*.215)), BLACK, .036); disc(2, x+g*.105, .5+u*.225, .034, BLACK); leaf(2, x+g*.075, .5+u*.12, math.atan2(u*.3, g*1.), .085, .5, BLACK)
    for u in (-1, 1): line(2, [(s-.10, .5+u*.055), (s+.10, .5+u*.055)], BLACK, .030)
    c = s+T/2; [disc(2, c+a*.062, .5+b*.085, .030, CREAM) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; disc(2, c, .5, .018, BLACK)
    # stars and arrowheads on the other beam
    for a in np.linspace(0, TAU, 5)[:-1]+TAU/8: leaf(4, s, .5, a, .30, .42, BLACK)
    for a in np.linspace(0, TAU, 5)[:-1]: leaf(4, s, .5, a, .20, .36, CREAM)
    disc(4, s, .5, .040, BLACK)
    for g in (-1, 1):
        x = s+g*.52; poly(4, [(x+g*.10, .5), (x-g*.10, .30), (x-g*.03, .5), (x-g*.10, .70)], BLACK); [disc(4, s+g*.30, .5+u*.20, .026, CREAM) for u in (-1, 1)]
    disc(4, c, .5, .036, CREAM); [disc(4, c, .5+u*.12, .022, CREAM) for u in (-1, 1)]
# 3: frieze, lilies and scrolling leaves growing upwards
rect(3, 0, 1, C(0xb0524a)); rect(3, 0, .03, C(0x6a2a24)); rect(3, .97, 1, C(0x6a2a24)); n = 4; T = 8/n; INK = C(0x33292a)
for i in range(n):
    s = (i+.5)*T
    line(3, [(s, .10), (s, .62)], INK, .050); disc(3, s, .13, .055, INK); disc(3, s, .40, .060, INK)
    for b, l in ((1.571, .36), (1.10, .30), (2.04, .30)): leaf(3, s, .56, b, l, .42, INK, (1.571-b)*.9)
    for g in (-1, 1):
        a = 0 if g > 0 else math.pi; arm = bez((s, .16), (s+g*.22, .05), (s+g*.46, .20), (s+g*.42, .46), 20)+bez((s+g*.42, .46), (s+g*.40, .66), (s+g*.58, .78), (s+g*.70, .66), 14)[1:]+bez((s+g*.70, .66), (s+g*.76, .56), (s+g*.64, .50), (s+g*.60, .58), 10)[1:]; line(3, arm, INK, .044); disc(3, *arm[-1], .042, INK)
        for j, l in ((9, .20), (14, .22), (19, .22), (24, .19), (28, .15)): p, q = arm[j], arm[j+1]; t = math.atan2(q[1]-p[1], q[0]-p[0]); leaf(3, *p, t+g*.95, l, .46, INK, -g*.8)
        for j, l in ((6, .13), (17, .15)): p, q = arm[j], arm[j+1]; t = math.atan2(q[1]-p[1], q[0]-p[0]); leaf(3, *p, t-g*.95, l, .46, INK, g*.8)
        leaf(3, s, .40, 1.571-g*1.0, .19, .44, INK, -g*.5)
    c = s+T/2; line(3, [(c, .08), (c, .42)], INK, .034); [leaf(3, c, .34, b, l, .44, INK, (1.571-b)*.7) for b, l in ((1.571, .30), (.85, .22), (2.29, .22))]; disc(3, c, .11, .046, INK); [line(3, bez((c, .12), (c+g*.12, .04), (c+g*.22, .10), (c+g*.26, .20)), INK, .030) for g in (-1, 1)]
rect(5, 0, 1, C(0x98c2a2)); rect(6, 0, 1, C(0x5a3a24)); rect(7, 0, 1, C(0xb0524a))
a = np.asarray(im.resize((N, N), Image.LANCZOS), dtype=np.float32)/255; r = np.random.default_rng(5)
from make import noise
g = 1+.045*np.asarray(Image.fromarray(noise(913, 1.6).astype(np.float32)).resize((N, N), Image.BICUBIC))[..., None]+.012*r.normal(0, 1, (N, N, 1))
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art', 'muspaint.webp'); Image.fromarray((np.clip(a*g, 0, 1)*255+.5).astype(np.uint8)).save(p, quality=88, method=6); print(os.path.getsize(p)//1024, 'KB')

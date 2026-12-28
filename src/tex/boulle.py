# boulle.py : two inlaid surfaces of the Salon, drawn after int 122 and 337. .venv/bin/python src/tex/boulle.py [boulle|pearltop]
# boulle.webp   : friezes of the writing table, pewter arabesques let into black: above the long one (5.74 : 1), below left a drawer with a keyhole, below right the middle drawer (both 3.5 : 1)
# pearltop.webp : top of the scalloped papier mache table: flakes of mother of pearl on black, a chapel in the middle, loose sprays towards the rim
import sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter
TAU = 2*math.pi; ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art'); Q = 3
hx = lambda h: (h >> 16 & 255, h >> 8 & 255, h & 255)
LF = [(0, .012), (.10, .05), (.17, .13), (.22, .105), (.30, .17), (.37, .20), (.41, .135), (.50, .175), (.58, .185), (.62, .12), (.72, .135), (.79, .115), (.84, .07), (.93, .04), (1, 0)] # half an acanthus leaf with rounded lobes
def bend(u, v, c): t = c*u; return (math.sin(t)/c if abs(c) > 1e-4 else u)-v*math.sin(t), ((1-math.cos(t))/c if abs(c) > 1e-4 else 0)+v*math.cos(t)
class Inlay:
    def __init__(s, w, h, x0, y0, u): s.w, s.h = w, h; s.im = Image.new('RGB', (w*Q, h*Q), (12, 10, 9)); s.d = ImageDraw.Draw(s.im); s.x0, s.y0, s.u = x0*Q, y0*Q, u*Q
    def P(s, p): return [(s.x0+a*s.u, s.y0-b*s.u) for a, b in p]
    def poly(s, p, c): s.d.polygon(s.P(p), fill=c)
    def line(s, p, w, c): q = s.P(p); s.d.line(q, fill=c, width=max(1, round(w*s.u)), joint='curve')
    def leaf(s, x, y, a, l, c=0, w=1., col=None, m=1): # m = -1: only drawn mirrored left to right by the caller
        ca, sa = math.cos(a), math.sin(a); f = lambda u, v: (lambda q: (x+(q[0]*ca-q[1]*sa)*l, y+(q[0]*sa+q[1]*ca)*l))(bend(u, v*w, c)); col = col or PEW
        s.poly([f(u, v) for u, v in LF]+[f(u, -v) for u, v in LF[::-1]], col); s.line([f(t, 0) for t in np.linspace(.04, .90, 12)], .008, ENG)
        for t, v in ((.24, .10), (.42, .12), (.62, .10)): [s.line([f(t-.10, 0), f(t+.02, k*v)], .005, ENG) for k in (1, -1)]
    def stem(s, p, w0, w1, col=None):
        n = len(p); L = []; R = []
        for i in range(n): a, b = p[max(0, i-1)], p[min(n-1, i+1)]; l = math.hypot(b[0]-a[0], b[1]-a[1]) or 1; nx, ny = -(b[1]-a[1])/l, (b[0]-a[0])/l; w = (w0+(w1-w0)*i/(n-1))/2; L.append((p[i][0]+nx*w, p[i][1]+ny*w)); R.append((p[i][0]-nx*w, p[i][1]-ny*w))
        s.poly(L+R[::-1], col or PEW); s.line(p, .006, ENG)
    def rose(s, x, y, r, n=6, a0=0, col=None):
        for i in range(n): a = a0+TAU*i/n; s.poly([(x+r*q*math.cos(a+b), y+r*q*math.sin(a+b)) for q, b in ((.2, -.3), (.62, -.42), (.92, -.26), (1, 0), (.92, .26), (.62, .42), (.2, .3))], col or PEW); s.line([(x+.3*r*math.cos(a), y+.3*r*math.sin(a)), (x+.8*r*math.cos(a), y+.8*r*math.sin(a))], .006, ENG)
        s.poly([(x+r*.26*math.cos(t), y+r*.26*math.sin(t)) for t in np.linspace(0, TAU, 20)[:-1]], BRA)
PEW, BRA, ENG = (164, 172, 178), (178, 140, 74), (58, 60, 64)
def spiral(cx, cy, r0, r1, a0, turns, d, n=60): return [(cx+(r0+(r1-r0)*(t**.8))*math.cos(a0+d*TAU*turns*t), cy+(r0+(r1-r0)*(t**.8))*math.sin(a0+d*TAU*turns*t)) for t in np.linspace(0, 1, n)]
def rinceau(I, m, X, seed, big): # scrolling branch from the middle to one end; m = 1 right, -1 left; X = half width of the field
    r = np.random.default_rng(seed); A = lambda a: a if m > 0 else math.pi-a; L = lambda x, y, a, l, c=0, w=1., col=None: I.leaf(m*x, y, A(a), l, c*m, w, col); S = lambda p, a, b, col=None: I.stem([(m*x, y) for x, y in p], a, b, col)
    n = 3 if big else 1; x0 = .42 if big else .30; pitch = (X-x0-.30)/n if n > 1 else X-x0-.36; R = min(.31, pitch*.44); sg = 1
    prev = (.10, -.26)
    for i in range(n):
        cx = x0+pitch*(i+.5)-(.02 if i else 0); cy = -.02*sg; a0 = math.pi*(1.0+.42*sg); p = spiral(cx, cy, R, R*.22, a0, 1.12, sg)
        a = p[0]; q = [prev, ((prev[0]+a[0])/2, prev[1]*.6+a[1]*.6-.10*sg), a]; b = [tuple((1-t)**2*np.array(q[0])+2*t*(1-t)*np.array(q[1])+t*t*np.array(q[2])) for t in np.linspace(0, 1, 16)]; S(b[:-1]+p, .050, .022)
        for k, t in enumerate(np.linspace(.04, .80, 9)): # leaves on the outside of the turn, smaller ones inside
            j = int(t*59); x, y = p[j]; e = p[min(59, j+1)]; h = math.atan2(e[1]-y, e[0]-x); l = R*(.78-.40*t); L(x, y, h-sg*(.62+.15*r.random()), l*(1 if y*0 == 0 and abs(y-sg*0) < .30 else .8), sg*1.3, 1.05)
            if k % 2: L(x, y, h+sg*.7, l*.55, -sg*1.2, 1.)
        I.rose(m*cx, cy, R*.34, 6, .3*i, None); prev = p[int(.30*59)]; prev = (cx+R*.98, cy+.02*sg); sg = -sg
    # the end: a spray that fills the corner side
    x = X-.30 if big else X-.36
    for k, (a, l, c) in enumerate(((.95, .40, -.7), (.32, .36, -.5), (-.32, .36, .5), (-.95, .40, .7), (0, .33, 0))): L(x-.02, 0, a, l*.86, c, .8)
def middle(I, s=1.):
    for a, l, c, w in ((2.55, .46, .9, .8), (.59, .46, -.9, .8), (2.15, .50, .6, .8), (.99, .50, -.6, .8), (1.82, .54, .3, .75), (1.32, .54, -.3, .75), (math.pi/2, .58, 0, .75)): I.leaf(0, -.20, a, l*s, c, w)
    for m in (1, -1): I.stem([(m*x, y) for x, y in spiral(.17, -.30, .13, .03, math.pi*.75, .95, -1, 40)], .04, .02, BRA); I.leaf(m*.10, -.28, 0 if m > 0 else math.pi, .30, -1.0*m, 1); I.leaf(m*.05, -.30, -.7 if m > 0 else math.pi+.7, .22, .8*m, 1)
    I.rose(0, -.22, .10, 8, 0, None)
def border(I, X, Y):
    for g, w, c in ((.055, .020, PEW), (.095, .010, BRA)): I.line([(-X+g, -Y+g), (X-g, -Y+g), (X-g, Y-g), (-X+g, Y-g), (-X+g, -Y+g), (X-g, -Y+g)], w, c)
def fill(I, X, r, emin=.050, n=120): # sprigs in what is still empty, the largest gaps first, alike on both sides
    from scipy import ndimage as nd
    k = Q*3
    for i in range(n):
        o = np.asarray(I.im.resize((I.w*Q//k, I.h*Q//k), Image.BOX).convert('L')) > 26; u = I.u/k; yy, xx = np.mgrid[0:o.shape[0], 0:o.shape[1]]; x = (xx-I.x0/k)/u; y = -(yy-I.y0/k)/u; e = nd.distance_transform_edt(~o)/u
        e = np.where((x < .012) | (x > X-.10) | (abs(y) > .40), 0, np.minimum(e, np.maximum(x-.004, 0)+.02)); j = int(np.argmax(e+.012*r.random(e.shape)*(e > 0))); c = float(e.flat[j])
        if c < emin: break
        a, b = float(x.flat[j]), float(y.flat[j]); f = math.atan2(-b, .3*r.normal())+.8*r.normal(); q = 1 if r.random() < .5 else -1
        for m in (1, -1):
            g = lambda t: t if m > 0 else math.pi-t
            if c > .085: I.stem([(m*px, py) for px, py in spiral(a, b, c*.74, c*.20, f, .95, q, 30)], .018, .010); [I.leaf(m*(a+c*.66*math.cos(f+q*t)), b+c*.66*math.sin(f+q*t), g(f+q*(t+.75)), c*.62, q*1.2*m, 1.) for t in (.4, 1.5, 2.6, 3.7, 4.8)]; I.rose(m*a, b, c*.30, 5, f)
            else: [I.leaf(m*(a-c*.75*math.cos(f)), b-c*.75*math.sin(f), g(f+t), c*l, m*w, 1.1) for t, l, w in ((.62, 1.25, -.8), (-.62, 1.25, .8), (0, 1.6, .2))]
def panel(w, h, kind):
    X = w/h/2; I = Inlay(w, h, w/2, h/2, h); border(I, X, .5)
    for m in (1, -1): rinceau(I, m, X-.10, 7, kind == 'long')
    if kind == 'lock': # brass plate with the keyhole
        for m in (1, -1): I.leaf(0, .0, math.pi/2*m, .36, 0, 1.1); I.leaf(m*.04, .0, .8 if m > 0 else math.pi-.8, .30, -.8*m, 1); I.leaf(m*.04, 0, -.8 if m > 0 else math.pi+.8, .30, .8*m, 1)
        I.poly([(.085*math.cos(t), .125*math.sin(t)) for t in np.linspace(0, TAU, 28)[:-1]], BRA); I.poly([(.02*math.cos(t), .03+.02*math.sin(t)) for t in np.linspace(0, TAU, 12)[:-1]], (10, 8, 8)); I.poly([(-.008, .02), (.008, .02), (.014, -.05), (-.014, -.05)], (10, 8, 8))
    else: middle(I, 1.0 if kind == 'long' else .92)
    fill(I, X, np.random.default_rng(5))
    return I.im.resize((w, h), Image.LANCZOS)
def boulle():
    W, H = 2048, 357+10+290; im = Image.new('RGB', (W, H), (12, 10, 9)); im.paste(panel(2048, 357, 'long'), (0, 0)); im.paste(panel(1016, 290, 'lock'), (0, 367)); im.paste(panel(1016, 290, 'mid'), (1032, 367))
    g = np.random.default_rng(3).normal(0, 2.0, (H, W, 1)); im = Image.fromarray(np.clip(np.asarray(im, dtype=np.float32)+g*(np.asarray(im)[..., :1] > 60), 0, 255).astype(np.uint8)); im.save(ART+'/boulle.webp', quality=88, method=6); print(im.size, os.path.getsize(ART+'/boulle.webp')//1024, 'KB')
def pearltop():
    n = 900; q = 2; r = np.random.default_rng(11); im = Image.new('RGB', (n*q, n*q), (30, 25, 22)); d = ImageDraw.Draw(im); U = n*q/2; f = lambda x, y: (U+x*U, U-y*U)
    def flake(p, k=0): # one piece of shell: broken edge, colour of its own
        c = np.array([(226, 220, 204), (214, 214, 206), (232, 214, 196), (200, 212, 208), (222, 206, 214)][int(r.integers(5))])*(.82+.2*r.random()); d.polygon([f(x+.004*r.normal(), y+.004*r.normal()) for x, y in p], fill=tuple(int(min(255, v)) for v in c))
    def quad(x, y, w, h, a): c, s = math.cos(a), math.sin(a); flake([(x+(u*w*c-v*h*s), y+(u*w*s+v*h*c)) for u, v in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))])
    def lf(x, y, a, l, w=.42): c, s = math.cos(a), math.sin(a); flake([(x+(u*c-v*s)*l, y+(u*s+v*c)*l) for u, v in ((0, 0), (.3, w*.8), (.6, w), (1, 0), (.6, -w), (.3, -w*.8))])
    # chapel on a rise: walls in courses, gable, bell turret, trees of flakes to both sides
    for j in range(4):
        for i in range(6): quad(-.14+.056*i, -.10+.052*j, .050, .046, .04*r.normal())
    for j in range(3): [quad(.10+.054*i, -.10+.052*j, .048, .046, .04*r.normal()) for i in range(1, 4)]
    for j in range(4): w = .17*(1-j/4.4); [quad(-.14+.14+(-w+2*w*(i+.5)/(5-j)), .125+.045*j, 2*w/(5-j)*.9, .040, 0) for i in range(5-j)]
    quad(0, .34, .05, .06, 0); quad(0, .40, .022, .07, 0)
    for i in range(60): x = (.30+.20*r.random())*(1 if i % 2 else -1); y = -.06+.30*r.random(); lf(x, y, r.random()*TAU, .035+.03*r.random())
    for i in range(46): quad(-.5+1.0*r.random(), -.16-.06*r.random(), .05+.05*r.random(), .012+.012*r.random(), .05*r.normal())
    # sprays of flowers round the rim: curved stalk painted in gold, leaves and flowers of shell
    for k in range(9):
        a0 = TAU*k/9+.1*r.normal(); s = 1 if k % 2 else -1; P = [(.80*math.cos(a0+s*t*.56), .80*math.sin(a0+s*t*.56)) for t in np.linspace(0, 1, 9)]; P = [(x*(1-.10*math.sin(math.pi*i/8)), y*(1-.10*math.sin(math.pi*i/8))) for i, (x, y) in enumerate(P)]; d.line([f(*p) for p in P], fill=(150, 116, 58), width=3*q)
        for i, (x, y) in enumerate(P): [lf(x, y, a0+s*.56*i/8+s*math.pi/2+m*1.0+.3*r.normal(), .055+.025*r.random()) for m in ((1, -1) if i % 2 else (1,))]
        for x, y in (P[-1], P[4]):
            for j in range(5): lf(x, y, TAU*j/5+k, .058, .5)
            d.ellipse([f(x-.016, y+.016), f(x+.016, y-.016)], fill=(168, 128, 62))
    im = im.resize((n, n), Image.LANCZOS); im.save(ART+'/pearltop.webp', quality=88, method=6); print(im.size, os.path.getsize(ART+'/pearltop.webp')//1024, 'KB')
if __name__ == '__main__':
    for k in sys.argv[1:] or ['boulle', 'pearltop']: globals()[k]()

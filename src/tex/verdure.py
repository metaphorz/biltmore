# verdure.py : the covers of the Salon's ebonised seats, a verdure tapestry: one blue tree with hanging sprays before pale, olive and brown leafage (int 336, 337, 339, 367). Painted leaf by leaf. Used by make.py for the layer 'treeb'.
# One tile is one panel of a chair's back. x to the right, y down, both 0 to 1; everything wraps round, so that tiles may stand side by side.
import numpy as np, math
from PIL import Image, ImageDraw
from make import N, Q, TAU, noise, blur, hexc, mix, save, bez, rs
P2 = math.pi/2
hx = lambda h: np.array([h >> 16 & 255, h >> 8 & 255, h & 255], dtype=np.float32)
# dark to light
PAL = {'blue': (0x111a2e, 0x1d3557, 0x355a80, 0x64879f, 0xaebcc0), 'navy': (0x111828, 0x1c2b44, 0x2e4862, 0x4d6980, 0x859cab), 'ivory': (0x6a6a66, 0x9f9983, 0xc6bea2, 0xdfd7bd, 0xf2ecda), 'khaki': (0x45432f, 0x716b4a, 0x978d64, 0xb7ac82, 0xdcd3b2),
       'olive': (0x2f342c, 0x4f5242, 0x737357, 0x969271, 0xc0b999), 'grey': (0x465058, 0x6b7478, 0x929488, 0xb4b19e, 0xd8d1bb), 'brown': (0x30241f, 0x573f30, 0x80624a, 0xa58a6b, 0xcdb897), 'mist': (0x959a9c, 0xadaea6, 0xc0bca9, 0xcfc8b2, 0xe2dbc6)}
PAL = {k: np.array([hx(h) for h in v]) for k, v in PAL.items()}
def tone(p, t): t = min(3.999, max(0., t*4)); i = int(t); c = PAL[p][i]*(1-t+i)+PAL[p][i+1]*(t-i); return tuple(int(v) for v in c)
class Paint:
    def __init__(s, bg): s.n = N*Q; s.im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)); s.d = ImageDraw.Draw(s.im)
    def poly(s, p, c):
        xs = [a for a, _ in p]; n = s.n
        for ox in ((0, 1) if min(xs) < 0 else (0, -1) if max(xs) > 1 else (0,)):
            s.d.polygon([((a+ox)*n, b*n) for a, b in p], fill=c)
    def line(s, p, w, c): # w: width at t
        for i in range(len(p)-1):
            (a, b), (e, f) = p[i], p[i+1]; l = math.hypot(e-a, f-b) or 1; nx, ny = -(f-b)/l, (e-a)/l; u, v = w(i/(len(p)-1))/2, w((i+1)/(len(p)-1))/2; s.poly([(a+nx*u, b+ny*u), (e+nx*v, f+ny*v), (e-nx*v, f-ny*v), (a-nx*u, b-ny*u)], c)
LF = [(0, .03), (.12, .09), (.28, .20), (.46, .36), (.64, .47), (.80, .45), (.92, .28), (1, .05), (1, 0)]
def leaf(P, x, y, a, l, w, pal, t, sharp=0, rim=.25): # one drop shaped leaf: thin dark rim, body dark at the stalk, light towards its tip and on the side that looks up and to the left
    c, s = math.cos(a), math.sin(a); f = lambda u, v: (x+(u*c-v*w*s)*l, y+(u*s+v*w*c)*l); q = LF if not sharp else [(0, .02), (.2, .2), (.45, .34), (.72, .26), (1, 0)]; full = lambda k, h, o=0: [f(o+u*(1-o)*k, v*h) for u, v in q]+[f(o+u*(1-o)*k, -v*h) for u, v in q[::-1]]
    m = 1 if (-s*(-.6)+c*(-.8)) > 0 else -1; g = .0022+.02*l; P.poly([(a_+g*.5, b_+g) for a_, b_ in full(1.02, 1.06)], tone(pal, t-rim)); P.poly(full(1, 1), tone(pal, t-.10)); P.poly(full(.985, .84, .34), tone(pal, t+.03))
    P.poly([f(.36+.61*u, m*v*.86) for u, v in q]+[f(.93, m*.10), f(.6, m*.10)], tone(pal, t+.15))
def bunch(P, r, x, y, a, l, n, w, pal, t, sp=2.9): # leaves spread from one stalk: the outer ones first, a few shorter and lighter ones upon them
    for q, k, u, s_ in ((0, n, 0, 1.), (1, max(2, n-3), .07, .74)):
        for i in sorted(range(k), key=lambda i: -abs(i-(k-1)/2)):
            f = (i+.5)/k-.5; leaf(P, x+.004*r.normal(), y+.004*r.normal(), a+sp*(1 if q == 0 else .72)*f+.13*r.normal(), l*s_*(1.08-.34*abs(2*f))*(.86+.28*r.random()), w*(.9+.2*r.random()), pal, t+u-.10*abs(2*f)+.05*r.normal())
def spray(P, r, x, y, a, L, n, l, w, pal, t, bend=.5, sharp=0): # leaves on both sides of a thin twig; the ones near the stalk lie on top
    p = [(x, y)]; st = L/n; b = a
    for i in range(n): b += (((P2-b+math.pi) % TAU)-math.pi)*bend/n; p.append((p[-1][0]+st*math.cos(b), p[-1][1]+st*math.sin(b)))
    P.line(p, lambda k: .0032*(1-.6*k), tone(pal, t-.35))
    for i in range(n, 0, -1):
        k = i/n; X, Y = p[i]; d = math.atan2(p[i][1]-p[i-1][1], p[i][0]-p[i-1][0]); q = l*(.72+.42*math.sin(math.pi*min(1, k*.8+.15)))
        if i == n: leaf(P, X, Y, d+.1*r.normal(), q, w, pal, t+.05*r.normal(), sharp)
        for m in (1, -1): leaf(P, X, Y, d+m*(1.02-.45*k)+.13*r.normal(), q*(.88+.24*r.random()), w, pal, t-.05*m*math.cos(d)+.06*r.normal()+.05*(1-k), sharp)
def mass(P, r, cx, cy, rx, ry, pal, t, l=.045, w=.44, d=.84, n=6, amp=.26, under=.5, fan=1.1, sp=2.9): # a clump of bunches about d*l apart, lower ones first; lighter towards the upper left; under: how much of it has a dark layer behind
    S = []; k = max(1, int(1.9*rx*ry*4/(d*l)**2))
    for i in range(k*6):
        u, v = 2*r.random()-1, 2*r.random()-1
        if u*u+v*v < 1 and all(((u-a)*rx)**2+((v-b)*ry)**2 > (d*l)**2 for a, b in S): S.append((u, v))
        if len(S) >= k: break
    if not S: S = [(0, 0)]
    D = lambda u, v: P2-u*fan+.32*r.normal()
    for u, v in sorted(S, key=lambda s: -s[1]):
        if r.random() < under: bunch(P, r, cx+rx*u*.9+.008, cy+ry*v*.9+.012-.4*l, D(u, v), l*1.05, n, w*1.1, pal, t-.24)
    for u, v in sorted(S, key=lambda s: -s[1]+.35*r.normal()): bunch(P, r, cx+rx*u, cy+ry*v-.45*l, D(u, v), l*(.86+.3*r.random()), n, w, pal, t+amp*(-.55*u-.75*v)+.06*r.normal(), sp)
def t_treeb():
    r = rs(4417); sr = lambda s, e=2.2, hi=0: noise(s, e, hi=hi) if hi else noise(s, e)
    k = np.clip(sr(4418, 2.6)*.7+.5, 0, 1)[..., None]; k2 = np.clip(sr(4419, 2.4)*.8+.45, 0, 1)[..., None]; one = np.ones((N, N, 3), dtype=np.float32); bg = one*hx(0xcfc7ae)*(1-k)+one*hx(0xb2b1a6)*k; bg = bg*(1-.45*k2)+one*hx(0xa79f7c)*.45*k2
    P = Paint(np.asarray(Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).resize((N*Q, N*Q), Image.BICUBIC), dtype=np.float32))
    M = lambda *a, **q: mass(P, r, *a, **q)
    # far leafage: mist and grey over the whole ground, dark hollows above, then ivory, khaki, grey and olive clumps in tiers
    for x, y in ((.06, .60), (.30, .55), (.55, .62), (.80, .58), (.98, .66), (.18, .80), (.52, .86), (.72, .90), (.34, .92), (.92, .84), (.62, .74), (.40, .70)): M(x, y, .15, .09, 'mist', .48, .052, .46, 1.0, 5, .14, .3)
    for x, y, p in ((.20, .12, 'navy'), (.55, .07, 'olive'), (.86, .14, 'navy'), (.98, .20, 'olive'), (.10, .26, 'navy'), (.42, .20, 'olive'), (.74, .26, 'olive'), (.02, .06, 'olive'), (.36, .04, 'navy'), (.70, .04, 'olive')): M(x, y, .16, .085, p, .20, .058, .55, .7, 6, .10, .6)
    for x, y, p, t, a, b in ((.02, .40, 'olive', .45, .08, .06), (.96, .39, 'olive', .42, .10, .05), (.30, .36, 'khaki', .50, .12, .05), (.72, .37, 'grey', .48, .10, .05), (.88, .30, 'brown', .40, .08, .045), (.14, .34, 'ivory', .50, .10, .045), (.55, .28, 'khaki', .50, .12, .045), (.42, .16, 'khaki', .52, .13, .045), (.62, .13, 'khaki', .60, .11, .045), (.77, .16, 'olive', .52, .08, .04), (.93, .09, 'khaki', .48, .08, .04), (.07, .19, 'ivory', .62, .09, .05), (.23, .23, 'ivory', .72, .10, .05), (.31, .09, 'ivory', .60, .09, .04), (.13, .06, 'khaki', .55, .10, .035), (.52, .02, 'khaki', .62, .10, .03), (.80, .02, 'grey', .52, .09, .03), (.98, .01, 'ivory', .55, .08, .03)): M(x, y, a, b, p, t, .060, .46, .74, 7, .30, .35)
    # a pale plant with upright pointed leaves on the right, bushes on the left and right
    for i in range(30): x = .87+.09*r.normal(); y = .47-.05*r.random(); spray(P, r, x, y, -P2+(x-.87)*3.4+.15*r.normal(), .12+.06*r.random(), 4, .058, .30, 'ivory' if i % 4 else 'brown', .42+.26*r.random(), 0, 1)
    for x, y, p, t, a, b in ((.90, .50, 'olive', .42, .08, .03), (.05, .50, 'navy', .42, .05, .05), (.10, .57, 'navy', .50, .05, .04), (.03, .66, 'olive', .45, .06, .045), (.09, .74, 'khaki', .48, .06, .04), (.20, .72, 'grey', .55, .06, .04), (.99, .74, 'grey', .50, .06, .04), (.95, .81, 'brown', .46, .06, .035), (.86, .88, 'brown', .40, .07, .03), (.12, .86, 'olive', .46, .08, .04), (.25, .89, 'grey', .55, .07, .035)): M(x, y, a, b, p, t, .044, .52, .75, 6, .22, .4)
    # grass and brush in the clearing under the tree
    for i in range(150): x, y = .30+.62*r.random(), .76+.24*r.random(); leaf(P, x, y, -P2+.5*r.normal(), .04+.05*r.random(), .14, 'mist' if i % 5 else 'grey', .35+.5*r.random(), 1, .08)
    # trunk in two strands, fork, branches: dark side first, light upon it
    B = [(bez((.40, 1.02), (.33, .90), (.40, .86), (.47, .77), 40), .034, .45), (bez((.36, 1.02), (.30, .93), (.36, .84), (.33, .72), 24), .017, .55), (bez((.47, .775), (.53, .70), (.485, .60), (.495, .46), 40), .021, .4), (bez((.495, .47), (.50, .38), (.52, .30), (.54, .20), 14), .012, .6), (bez((.47, .775), (.54, .72), (.57, .69), (.61, .62), 12), .012, .5),
         (bez((.55, .60), (.62, .58), (.67, .64), (.72, .73), 14), .009, .5), (bez((.58, .56), (.68, .47), (.79, .47), (.89, .53), 20), .010, .6), (bez((.49, .55), (.42, .50), (.37, .47), (.30, .46), 12), .010, .6), (bez((.49, .63), (.42, .60), (.36, .60), (.27, .63), 12), .009, .6), (bez((.50, .44), (.57, .38), (.62, .36), (.70, .33), 12), .009, .6)]
    def wood(q):
        for p, w, f in q: P.line(p, lambda t: w*(1-f*t), (62, 46, 46)); P.line([(x-w*.10, y) for x, y in p], lambda t: w*.66*(1-f*t), (124, 104, 96)); P.line([(x-w*.20, y) for x, y in p], lambda t: w*.24*(1-f*t), (186, 170, 152))
    # the blue tree: clumps behind the branches, branches, clumps before them
    for x, y, a, b in ((.52, .33, .13, .06), (.46, .45, .17, .055), (.38, .56, .18, .06), (.60, .47, .08, .05), (.31, .66, .11, .035)): M(x, y, a, b, 'navy', .22, .046, .46, 1.02, 6, .10, .1)
    wood(B)
    for x, y, a, b, t in ((.72, .20, .045, .028, .34), (.60, .235, .065, .035, .46), (.49, .24, .045, .030, .52), (.41, .315, .085, .035, .56), (.58, .325, .07, .035, .42), (.71, .335, .055, .035, .34), (.34, .415, .075, .032, .58), (.48, .42, .06, .030, .46), (.62, .43, .065, .038, .32), (.725, .44, .040, .045, .30), (.25, .50, .075, .032, .56), (.38, .515, .065, .032, .46), (.57, .53, .045, .040, .30), (.19, .60, .055, .040, .52), (.31, .615, .065, .032, .42), (.42, .61, .035, .028, .36), (.18, .70, .030, .040, .44), (.32, .725, .040, .026, .42),
                          (.61, .64, .045, .030, .42), (.67, .70, .045, .030, .36), (.72, .78, .050, .040, .22), (.79, .845, .040, .030, .18), (.86, .515, .050, .022, .26), (.90, .59, .040, .040, .24), (.88, .67, .032, .035, .22)): M(x, y, a, b, 'blue', t, .046, .42, .80, 7, .30, .42)
    wood([B[2]]+B[5:7])
    for x, y, t in ((.44, .37, .56), (.52, .50, .38), (.40, .47, .50), (.54, .28, .48), (.52, .66, .38)): M(x, y, .035, .020, 'blue', t, .040, .48, .8, 6, .2, .2)
    # dark undergrowth along the ground, a few small light flowers
    for i in range(17): x = (i+.5)/17; M(x, .985+.012*r.normal(), .045, .018, ('navy', 'brown', 'navy', 'olive', 'brown')[i % 5], .30+.10*r.random(), .042, .5, .7, 6, .2, .4)
    a = np.asarray(P.im.resize((N, N), Image.LANCZOS), dtype=np.float32)/255; c = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
    # woven: fine ribs across, colours broken up a little from thread to thread
    y = np.arange(N)[:, None]/N; x = np.arange(N)[None, :]/N; rib = np.sin(TAU*170*x); g = rs(4420).random((N, N)); g = blur(g, .8); g = (g-g.mean())/g.std()
    save('treeb', c*(1+.05*rib+.045*g)[..., None], rib*.5+.2*g, 1, .5, mean=None)

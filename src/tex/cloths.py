# cloths.py : figured cloths and wall papers drawn the way they are designed: flowing stems, serrated leaves, layered flowers, every gap filled evenly.
# After the close-ups int 339 (Salon ceiling), 278, 283, 287 (Louis XV Room), 155 (Damask Room), 395, 399. Used by make.py for the layers named here.
import numpy as np, math
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from make import N, Q, TAU, U, W, Draw, noise, blur, relief, mirror, hexc, mix, save, bez, rs
P2 = math.pi/2
class Cl(Draw):
    # shape with a clear line of width g round it, so that overlapping leaves and petals stay readable
    def cut(s, p, g=.004, v=255):
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                P = [((a+ox)*s.w*Q, (b+oy)*s.h*Q) for a, b in p]; xs = [a for a, _ in P]; ys = [b for _, b in P]
                if max(xs) < -9 or min(xs) > s.w*Q+9 or max(ys) < -9 or min(ys) > s.h*Q+9: continue
                if g: s.d.line(P+P[:2], fill=0, width=max(1, int(2*g*N*Q)), joint='curve')
                s.d.polygon(P, fill=v)
    def occ(s, n=192): return np.asarray(s.im.resize((n, n), Image.BOX), dtype=np.float32) > 40
def gap(d, r, n=192, top=6, lim=1): # middle and radius of one of the largest empty circles
    o = d.occ(n) if not isinstance(d, (list, tuple)) else np.logical_or.reduce([k.occ(n) for k in d]); p = 40; e = nd.distance_transform_edt(~np.pad(o, p, mode='wrap'))[p:-p, p:-p] if o.any() else np.full((n, n), 40.)
    e = np.minimum(e, lim*n); f = e+r.random((n, n))*.8; i = np.argpartition(-f.ravel(), top)[:top]; j = int(i[r.integers(top)]); return (j % n+.5)/n, (j//n+.5)/n, e.flat[j]/n
def T(p, x, y, a, l, m=1): c, s = math.cos(a), math.sin(a); return [(x+(u*c-v*m*s)*l, y+(u*s+v*m*c)*l) for u, v in p]
VL = [(0, .02), (.10, .10), (.02, .22), (.06, .36), (.17, .43), (.22, .33), (.31, .40), (.36, .25), (.33, .15), (.46, .22), (.49, .38), (.60, .47), (.63, .35), (.74, .36), (.71, .22), (.68, .13), (.80, .17), (.90, .13), (1.0, 0)]
def vleaf(x, y, a, l): p = VL; return T(p+[(u, -v) for u, v in p[::-1]], x, y, a, l) # vine leaf with five pointed lobes
SL = [(0, .01), (.16, .10), (.20, .17), (.28, .14), (.37, .24), (.44, .17), (.56, .25), (.62, .16), (.74, .19), (.80, .10), (1, 0)]
def sleaf(x, y, a, l, w=1, c=0): # serrated long leaf, curved by c
    def b(u, v): t = c*u; return (u*math.cos(t*.5)-v*w*math.sin(t), u*math.sin(t*.5)+v*w*math.cos(t))
    return T([b(u, v) for u, v in SL]+[b(u, -v) for u, v in SL[::-1]], x, y, a, l)
def pleaf(x, y, a, l, w=.34, c=0): # plain pointed leaf
    n = 9; q = [(i/n, w*.5*math.sin(math.pi*(i/n)**.8)) for i in range(n+1)]
    def b(u, v): t = c*u; return (u*math.cos(t*.5)-v*math.sin(t), u*math.sin(t*.5)+v*math.cos(t))
    return T([b(u, v) for u, v in q]+[b(u, -v) for u, v in q[::-1]], x, y, a, l)
def petal(x, y, a, r, w, n=2, dep=.05): # broad petal with a softly notched rim
    q = [(.10, .0), (.26, w*.34), (.50, w*.82), (.72, w*1.02), (.88, w*.92)]; k = 9
    rim = [(1-.13*(abs(i/(k-1)-.5)*2)**2.2-dep*(1-abs(math.cos((i/(k-1)-.5)*math.pi*(n-1))))*(n > 1)-dep*1.2*math.exp(-((i/(k-1)-.5)/.09)**2)*(n % 2 == 0), w*.72*(1-2*i/(k-1))) for i in range(k)]
    return T(q+rim+[(u, -v) for u, v in q[::-1]], x, y, a, r)
def peony(d, x, y, r, n=9, a0=0, g=.004, rings=3, veins=1, wf=.98):
    for k in range(rings):
        R = r*(1, .70, .44)[k]; m = (n, n-2, n-4)[k]
        for i in range(m): a = a0+k*.4+TAU*i/m; d.cut(petal(x, y, a, R, math.tan(math.pi/m)*wf, 2 if wf > .9 else 1), g)
        if veins:
            for i in range(m):
                a = a0+k*.4+TAU*i/m
                for b in ((-.13, 0, .13) if k == 0 else (0,)): d.line([(x+R*t*math.cos(a+b), y+R*t*math.sin(a+b)) for t in (.62, .86)], g*.75, 0)
    d.disc(x, y, r*.17, 0); d.disc(x, y, r*.12)
def small(d, x, y, r, n=5, a0=0, g=.003): # open flower
    for i in range(n): d.cut(petal(x, y, a0+TAU*i/n, r, math.tan(math.pi/n)*.8, 1), g)
    d.disc(x, y, r*.26, 0); d.disc(x, y, r*.16)
def pome(d, x, y, a, l, g=.004): # pomegranate: body with a light drop inside, crown, two sepals
    for m in (1, -1): d.cut(T([(u, v) for u, v in ((0, 0), (-.02, .30), (.20, .52), (.52, .60), (.30, .36), (.22, .1))], x, y, a, l, m), g)
    c = [(.10+.36*(1-math.cos(t)), .30*math.sin(t)*(1.1-.2*math.cos(t))) for t in np.linspace(0, TAU, 28)[:-1]]; d.cut(T(c, x, y, a, l), g); d.cut(T([(.72, .16), (1.0, .26), (.90, .08), (1.08, 0), (.90, -.08), (1.0, -.26), (.72, -.16)], x, y, a, l), g*.6)
    d.poly(T([(.28+.2*(1-math.cos(t)), .13*math.sin(t)) for t in np.linspace(0, TAU, 22)[:-1]], x, y, a, l), 0); d.poly(T([(.36+.12*(1-math.cos(t)), .065*math.sin(t)) for t in np.linspace(0, TAU, 18)[:-1]], x, y, a, l))
def trace(F, x, y, a, l, curl, r, hit=None, st=.006): # line that follows the field F of directions, backwards from (x, y)
    p = [(x, y)]; n = int(l/st);
    for i in range(n):
        t = F[int(y*N) % N, int(x*N) % N]+math.pi; e = (t-a+math.pi) % TAU-math.pi; a += max(-.16, min(.16, e*.10+curl*(1-i/n))); x += st*math.cos(a); y += st*math.sin(a); p.append((x, y))
        if hit is not None and i > 7 and hit[int((y % 1)*len(hit)) % len(hit), int((x % 1)*len(hit)) % len(hit)]: break
    return p
def scroll(d, r, F, heads, nh, sw, side, sl, g=.004, lmax=.34, rmax=.055, rmin=.022, k=1, st=None): # heads on flowing stems with leaves on both sides
    S = st or d
    for i in range(nh):
        x, y, q = gap([d, S], r);
        if q < rmin: break
        q = min(q*.92, rmax); a = F[int(y*N) % N, int(x*N) % N]+r.normal()*.25; o = np.logical_or(d.occ(), S.occ()); s = 1 if r.random() < .5 else -1
        bx, by = x-q*.7*math.cos(a), y-q*.7*math.sin(a); p = trace(F, bx, by, a+math.pi, lmax*(.6+.4*r.random()), s*.05, r, o); S.line(p, sw, 255, lambda t: .6+.5*t); heads(d, x, y, a, q, i)
        for j in range(5, len(p)-3, max(4, int(side/.006))):
            X, Y = p[j]; b = math.atan2(p[j-1][1]-Y, p[j-1][0]-X); s = -s; L = sl*(.75+.5*r.random()); e = b+s*(.75+.3*r.random()); mx, my = X+L*.6*math.cos(e), Y+L*.6*math.sin(e); oo = d.occ(96)
            if not oo[int((my % 1)*96) % 96, int((mx % 1)*96) % 96]: d.cut(sleaf(X, Y, e, L, 1, -s*.7), g*.8)
def filler(d, r, F, shapes, n, rmin, k=1.7, rmax=.05, others=()): # leaves into the remaining gaps
    for i in range(n):
        x, y, q = gap([d, *others], r)
        if q < rmin: break
        a = F[int(y*N) % N, int(x*N) % N]+(.7 if i % 2 else -.7); l = min(q*k, rmax); shapes(d, x-l*.5*math.cos(a), y-l*.5*math.sin(a), a, l, i)
def flow(seed, a0, amp, hi=3): return a0+amp*noise(seed, 3.0, hi=hi)
thread = lambda n=150: np.sin(W*n*TAU)
def near(ds, r, n=192, top=5): # a large gap and the closest point of the drawing: middle, radius, point on the edge
    o = np.logical_or.reduce([k.occ(n) for k in ds]); p = 40; e, ix = nd.distance_transform_edt(~np.pad(o, p, mode='wrap'), return_indices=True); f = e[p:-p, p:-p]+r.random((n, n))*.8; i = np.argpartition(-f.ravel(), top)[:top]; j = int(i[r.integers(top)]); a, b = j//n, j % n
    return (b+.5)/n, (a+.5)/n, e[a+p, b+p]/n, (ix[1, a+p, b+p]-p+.5)/n, (ix[0, a+p, b+p]-p+.5)/n
def curls(d, r, n, rmin, w=.0085, turn=5.2, others=()): # tendrils that leave the nearest stem and roll up in the middle of a gap, ending in a bud
    for i in range(n):
        x, y, q, X, Y = near([d, *others], r)
        if q < rmin: break
        a = math.atan2(Y-y, X-x); s = 1 if r.random() < .5 else -1; P = []
        for k in range(25): t = k/24; R = q*(1.0-.80*t**.8); b = a+s*turn*t**1.1; P.append((x+R*math.cos(b), y+R*math.sin(b)))
        d.line([(X, Y)]+P, w, 255, lambda t: 1.15-.55*t); d.disc(*P[-1], w*.95)
        for t in (7, 13): u, v = P[t]; b = math.atan2(P[t+1][1]-v, P[t+1][0]-u); d.poly(pleaf(u, v, b-s*.55, min(q*.95, .045), .36, -s*.9))
def crescents(d, r, n, rmin, k=1.9, w=.42, rmax=.06, others=()): # pointed curved leaves grown from the nearest stem into the remaining gaps
    for i in range(n):
        x, y, q, X, Y = near([d, *others], r)
        if q < rmin: break
        a = math.atan2(y-Y, x-X); s = 1 if i % 2 else -1; d.poly(pleaf(X, Y, a-s*.35, min(q*k, rmax), w, s*1.0))
# ---------- Salon ceiling: crimson vine on old gold
def t_swag():
    r = rs(163); d = Cl(); L = Cl(); F = flow(162, -.6, 1.15)
    def head(d, x, y, a, q, i):
        if i % 5 in (1, 3): pome(d, x-q*.8*math.cos(a), y-q*.8*math.sin(a), a, q*1.8, .003)
        else:
            X, Y = x-q*.95*math.cos(a), y-q*.95*math.sin(a); L.poly(vleaf(X, Y, a, q*2.05)); d.cut(vleaf(X, Y, a, q*2.05), .003)
            for b, l in ((0, 1.6), (.62, 1.15), (-.62, 1.15)): L.line([(x-q*.45*math.cos(a), y-q*.45*math.sin(a)), (x-q*.45*math.cos(a)+q*l*.8*math.cos(a+b), y-q*.45*math.sin(a)+q*l*.8*math.sin(a+b))], .004, 0)
    for i in range(27):
        x, y, q = gap(d, r)
        if q < .036: break
        q = min(q*.9, .060); a = F[int(y*N) % N, int(x*N) % N]+r.normal()*.3; s = 1 if i % 2 else -1; p = trace(F, x-q*.7*math.cos(a), y-q*.7*math.sin(a), a+math.pi, .5*(.6+.4*r.random()), s*.075, r, d.occ()); d.line(p, .0115, 255, lambda t: .55+.6*t); head(d, x, y, a, q, i)
        for j in range(7, len(p)-4, 9): X, Y = p[j]; b = math.atan2(p[j-1][1]-Y, p[j-1][0]-X); s = -s; d.poly(pleaf(X, Y, b+s*.6, .062*(.8+.4*r.random()), .40, -s*1.1))
    curls(d, r, 60, .021); crescents(d, r, 230, .0098, 1.9, .44, .05)
    m = d.get(); g = hexc(0xb09f70)*(1+.05*noise(163, 1.5)+.05*thread())[..., None]; k = hexc(0x762430)*(1+.10*noise(164, .8, lo=30))[..., None]; save('swag', mix(mix(g, k, blur(m, .4)), hexc(0x93484c), L.get()*m*.8), relief(m, 3)*.4+thread()*.12, 1.2, .75, mean=None)
# ---------- large figured velvet: peonies over scaled pomegranates, lace ribbons in ogees, acanthus (Louis XV Room walls; tone in tone in other rooms)
def ogee(): # one unit is P wide and two P tall with half drop; the tile holds two units side by side. Returns velvet mask and mask of the fine crimson lines
    from make import leaf
    P = .5; d = Cl(); e = Cl()
    def at(cx, cy): return lambda x, y: (cx+x*P, cy+y*P)
    def bl(A, *q, w=.012, n=16, v=255, tp=None, D=None): (D or d).line(bez(*[A(*k) for k in q], n), w*P, v, tp)
    def rose(A, x, y, R, n, a0, heart=1, sq=1.0):
        X, Y = A(x, y); R *= P; out = lambda k, m, b: [(X+k*R*(.80+.20*abs(math.cos(m/2*(t-b)))**.7)*math.cos(t), Y+k*R*sq*(.80+.20*abs(math.cos(m/2*(t-b)))**.7)*math.sin(t)) for t in np.linspace(0, TAU, 90)[:-1]]
        d.cut(out(1, n, a0), .0030); e.cut(out(1, n, a0), 0, 0)
        for k, m, b in ((.70, n, a0+math.pi/n), (.45, n-1, a0)): q = out(k, m, b); e.line(q+q[:2], .0032)
        for i in range(n):
            t = a0+TAU*(i+.5)/n; e.line([(X+R*u*math.cos(t), Y+R*sq*u*math.sin(t)) for u in (.70, .84)], .003)
            for o in (-.16, .16): t = a0+TAU*i/n+o; e.line([(X+R*u*math.cos(t), Y+R*sq*u*math.sin(t)) for u in (.78, .92)], .002)
        if heart:
            for i in range(5): t = -P2+(i-2)*.62; d.poly(pleaf(X, Y+R*.13, t, R*.40, .42), 0)
            for i in range(3): t = -P2+(i-1)*.7; d.line([(X, Y+R*.10), (X+R*.22*math.cos(t), Y+R*.10+R*.22*math.sin(t))], .0025); d.disc(X+R*.24*math.cos(t), Y+R*.10+R*.24*math.sin(t), .0032)
    def blossom(A, x, y, r, n=5): X, Y = A(x, y); r *= P; [d.disc(X+r*.62*math.cos(-P2+TAU*i/n), Y+r*.62*math.sin(-P2+TAU*i/n), r*.44) for i in range(n)]; d.disc(X, Y, r*.24, 0)
    def bud(A, x, y, a, l): X, Y = A(x, y); l *= P; d.poly(pleaf(X, Y, a, l, .55)); [d.poly(pleaf(X, Y, a+k*.42, l*.95, .30, .5*k)) for k in (1, -1)]; d.line([(X+l*.35*math.cos(a), Y+l*.35*math.sin(a)), (X+l*.8*math.cos(a), Y+l*.8*math.sin(a))], .0025, 0)
    C = [(cx, cy) for cx, cy in ((.25, .30), (.75, .30), (0, .80), (.5, .80))]
    for c in C: # lace ribbons to the two flowers below
        A = at(*c)
        for s in (1, -1):
            p = bez(A(s*.02, .34), A(s*.05, .52), A(s*.33, .50), A(s*.33, .70), 40)[:-1]+bez(A(s*.33, .70), A(s*.33, .82), A(s*.42, .88), A(s*.5, .98), 26); d.line(p, .135*P, 255); L = 0; k = 0
            for i in range(1, len(p)-1):
                L += math.dist(p[i], p[i-1])
                if L > .040*P:
                    L = 0; k += 1; t = math.atan2(p[i+1][1]-p[i][1], p[i+1][0]-p[i][0])+P2
                    for o in ((-.034, .034) if k % 2 else (0,)): X, Y = p[i][0]+o*P*math.cos(t), p[i][1]+o*P*math.sin(t); [d.disc(X+.0112*P*math.cos(u), Y+.0112*P*math.sin(u), .0064*P, 0) for u in np.linspace(0, TAU, 6)[:-1]]
    for c in C:
        A = at(*c)
        for s in (1, -1): # long serrated leaf beside each ribbon, side rose
            X, Y = A(s*.355, .90); b = -P2-s*.62; l = .40*P; d.cut(sleaf(X, Y, b, l, 1.12, s*1.0), .003); e.line([(X+l*t*math.cos(b+s*t*.5), Y+l*t*math.sin(b+s*t*.5)) for t in np.linspace(.1, .85, 9)], .0035)
            for t in (.3, .5, .68): q = (X+l*t*math.cos(b+s*t*.5), Y+l*t*math.sin(b+s*t*.5)); [e.line([q, (q[0]+l*.13*math.cos(b+s*t+k), q[1]+l*.13*math.sin(b+s*t+k))], .0025) for k in (.75, -.75)]
            rose(A, s*.245, .575, .125, 6, .3*s, 1)
        for s in (1, -1): # wings with light sprigs
            for a, l, w, c2 in ((-.98, .43, .27, .55), (.10, .40, .25, -.75)):
                b = a if s > 0 else math.pi-a; X, Y = A(s*.02, .30); d.cut(leaf(X, Y, b, l*P, w*P, 6, .26, c2*s), .0028)
                q = [(X+l*P*t*math.cos(b+c2*s*t*.5), Y+l*P*t*math.sin(b+c2*s*t*.5)) for t in np.linspace(.30, .80, 14)]; d.line(q, .0042, 0)
                for i, k in ((2, 1), (4, -1), (6, 1), (8, -1), (10, 1), (13, 0)): t = b+c2*s*.6+k*.85; m = .045*P*(1-.03*i); z = (q[i][0]+m*math.cos(t), q[i][1]+m*math.sin(t)); d.line([q[i], z], .0034, 0); d.disc(*z, .0055, 0)
        X, Y = A(0, .40)
        for a, l, w in ((-P2-.42, .21, .36), (-P2+.42, .21, .36), (-P2, .22, .40)): d.cut(pleaf(X, Y, a, l*P, w, .35*(1 if a > -P2 else -1 if a < -P2 else 0)), .003); e.line([(X+l*P*t*math.cos(a), Y+l*P*t*math.sin(a)) for t in (.35, .85)], .003)
        for s in (1, -1): bl(A, (s*.02, .40), (s*.06, .46), (s*.10, .44), (s*.09, .40), w=.016)
        # crown of buds on curling stems over the peony
        for s in (1, -1):
            bl(A, (s*.03, -.14), (s*.05, -.24), (s*.11, -.24), (s*.10, -.31), w=.013); bud(A, s*.10, -.30, -P2+s*.25, .105); bl(A, (s*.06, -.14), (s*.12, -.24), (s*.20, -.22), (s*.18, -.17), w=.012); bl(A, (s*.05, -.12), (s*.17, -.18), (s*.25, -.12), (s*.20, -.09), w=.011)
        bl(A, (0, -.14), (0, -.2), (0, -.28), (0, -.36), w=.014); bud(A, 0, -.34, -P2, .125); rose(A, 0, 0, .185, 7, -P2, 1, .92)
        # candelabrum spray high above it
        bl(A, (0, -.50), (0, -.58), (0, -.70), (0, -.80), w=.012); blossom(A, 0, -.82, .042); bud(A, 0, -.60, -P2, .10)
        for s in (1, -1):
            bl(A, (0, -.52), (s*.05, -.62), (s*.13, -.60), (s*.135, -.69), w=.011); blossom(A, s*.135, -.72, .044); bl(A, (0, -.53), (s*.03, -.50), (s*.09, -.50), (s*.10, -.55), w=.011); bud(A, s*.085, -.52, -P2+s*.7, .085); bl(A, (s*.135, -.69), (s*.19, -.66), (s*.20, -.72), (s*.17, -.73), w=.008); d.poly(pleaf(*A(s*.02, -.64), -P2+s*.9, .07*P, .4))
        # bouquet between the ribbons
        bl(A, (0, -.86), (0, -.95), (0, -1.02), (0, -1.10), w=.012)
        for s in (1, -1):
            bl(A, (0, -.93), (s*.05, -1.02), (s*.15, -.98), (s*.165, -1.07), w=.011); bud(A, s*.165, -1.06, -P2+s*.35, .10); bl(A, (0, -.98), (s*.08, -1.10), (s*.21, -1.12), (s*.19, -1.03), w=.009, tp=lambda t: 1.2-.7*t); d.poly(pleaf(*A(s*.01, -.90), -P2+s*1.0, .13*P, .42, -s*.6)); bl(A, (s*.03, -1.20), (s*.08, -1.30), (s*.15, -1.28), (s*.13, -1.22), w=.009); d.cut(sleaf(*A(s*.05, -1.10), -P2+s*1.05, .13*P, 1.05, s*.5), .0022)
        rose(A, 0, -1.15, .085, 6, -P2, 1, .95)
        # branch with berries between neighbours
        x0 = .5; bl(A, (x0, .06), (x0, .16), (x0, .30), (x0, .42), w=.012)
        for s in (1, -1):
            for y, l in ((.12, .10), (.22, .12), (.33, .09)): bl(A, (x0, y+.05), (x0+s*l*.5, y+.05), (x0+s*l, y+.02), (x0+s*l, y-.03), w=.010); blossom(A, x0+s*l, y-.045, .034, 5); d.poly(pleaf(*A(x0+s*l*.45, y+.045), P2-s*.8, .055*P, .5))
        blossom(A, x0, .04, .042)
    m = np.clip(d.get(), 0, 1); return m, np.clip(e.get(), 0, 1)*m

from velvet import t_louis, t_louisb # Louis XV Room: its cut velvet has a file of its own
def t_damf():
    m, e = ogee(); m = m*(1-.75*e); w = np.sin((U*150)*TAU)*.5+.5; w2 = np.sin((W*150)*TAU)*.5+.5; save('damf', .84+.32*blur(m, .6)+.03*noise(305, 1.5), relief(m, 5)*.45+m*w2*.12+(1-m)*w*.12, 1.3, np.clip(.62-.24*m, 0, 1))
# ---------- wall damask of the third floor rooms and the Damask Room: sprays of roses and scrolled leaves, tone in tone
def t_damask():
    r = rs(118); d = Cl(); F = flow(116, -P2, 1.0, 2)
    def head(d, x, y, a, q, i):
        if i % 3 == 0:
            for b in (a+.9, a-.9, a+2.2, a-2.2, a+math.pi): d.cut(sleaf(x+q*.4*math.cos(b), y+q*.4*math.sin(b), b, q*1.15, 1.1, .4), .0045)
            peony(d, x, y, q*.98, 8, a, .0045, 3, 1)
        elif i % 3 == 1: d.cut(vleaf(x-q*.95*math.cos(a), y-q*.95*math.sin(a), a, q*1.95), .0045); d.line([(x-q*.8*math.cos(a), y-q*.8*math.sin(a)), (x+q*.6*math.cos(a), y+q*.6*math.sin(a))], .005, 0); [d.line([(x-q*.2*math.cos(a), y-q*.2*math.sin(a)), (x+q*.55*math.cos(a+b), y+q*.55*math.sin(a+b))], .004, 0) for b in (.8, -.8)]
        else: pome(d, x-q*.8*math.cos(a), y-q*.8*math.sin(a), a, q*1.75, .0045)
    scroll(d, r, F, head, 13, .014, .07, .085, .0045, .46, .104, .045); curls(d, r, 40, .030, .0105, 5.0); crescents(d, r, 150, .0135, 1.9, .46, .075)
    m = d.get(); w = np.sin((U*160)*TAU)*.5+.5; w2 = np.sin((W*160)*TAU)*.5+.5; save('damask', .86+.28*blur(m, .6)+.03*noise(110, 1.5), relief(m, 5)*.5+m*w2*.12+(1-m)*w*.12, 1.4, np.clip(.62-.26*m, 0, 1))
# ---------- chintz: loose upright sprays, brick, tan and plum on cream
def t_paisley():
    d = Cl(); r = rs(321)
    def pine(x, y, s, m, a):
        c = [(0, .62), (-.30, .54), (-.46, .28), (-.46, -.02), (-.30, -.34), (-.02, -.60), (.30, -.72), (.52, -.60), (.50, -.40), (.32, -.36), (.26, -.44), (.18, -.36), (.26, -.12), (.42, .14), (.42, .38), (.26, .56)]; pts = c+c[:3]; sm = []
        for i in range(1, len(c)+1):
            p0, p1, p2, p3 = pts[i-1], pts[i], pts[(i+1) % len(pts)], pts[(i+2) % len(pts)]
            for t in np.linspace(0, 1, 5)[:-1]: sm.append(tuple(.5*(2*p1[k]+(p2[k]-p0[k])*t+(2*p0[k]-5*p1[k]+4*p2[k]-p3[k])*t*t+(3*p1[k]-p0[k]-3*p2[k]+p3[k])*t**3) for k in (0, 1)))
        for k, v in ((1.0, 255), (.86, 0), (.76, 255), (.60, 0)): d.poly(T([(u*k-.01*(1-k), w*k+.10*(1-k)) for u, w in sm], x, y, a, s, m), v)
        for i in range(0, len(sm), 3): u, w = sm[i]; X, Y = T([(u*1.10, w*1.10)], x, y, a, s, m)[0]; d.disc(X, Y, s*.05)
        X, Y = T([(-.02, .12)], x, y, a, s, m)[0]; small(d, X, Y, s*.24, 7, a, .002); [d.disc(*T([(u, w)], x, y, a, s, m)[0], s*.045) for u, w in ((.0, -.26), (.12, -.44), (-.16, -.14), (.18, -.10))]
    for j in range(4):
        for i in range(3): pine((i+.5*(j % 2)+.2)/3, (j+.5)/4, .155, 1 if j % 2 else -1, .15*(1 if j % 2 else -1))
    F = flow(322, 0, 1.2); filler(d, r, F, lambda d, x, y, a, l, i: (small(d, x+l*.5*math.cos(a), y+l*.5*math.sin(a), l*.42, 5, a, .002) if i % 4 == 0 else d.cut(sleaf(x, y, a, l, 1.0, .9 if i % 2 else -.9), .0025)), 150, .0125, 1.6, .05)
    m = d.get(); w = thread(170); save('paisley', .74+.46*blur(m, .4)+.03*noise(323, 1.6), relief(m, 3)*.3+w*.1, 1, np.clip(.52-.18*m, 0, 1))
# ---------- small sprigs between fine stripes: papers and covers of the plainer bedrooms
def t_sprig():
    d = Cl(); e = Cl(); r = rs(331)
    for i in range(4):
        x = i/4; [d.line([(x+o, 0), (x+o, 1)], .0035) for o in (-.012, .012)]; d.line([(x+.0055*math.sin(TAU*8*t), t) for t in np.linspace(0, 1, 150)], .0035)
        for j in range(4):
            X, Y = x+.125, (j+.5*(i % 2)+.25)/4; e.line(bez((X-.012, Y+.055), (X-.004, Y+.02), (X+.012, Y), (X, Y-.03)), .004); small(e, X, Y-.036, .024, 5, -P2, .002)
            for a, qy, l in ((-.55, .03, .045), (math.pi+.55, .018, .042), (-.8, .0, .035), (math.pi+.9, -.008, .03)): e.cut(pleaf(X, Y+qy, a, l, .42, .4), .0015)
    m = np.maximum(d.get()*.55, e.get()); save('sprig', 1.06-.34*m+.02*noise(332, 1.6), m*.1, 1, .7)
# ---------- Salon chairs: one blue tree among pale leaves, woven like a verdure tapestry (int 336, 339, 367)
from verdure import t_treeb # painted leaf by leaf, has a file of its own
from musicroom import t_stamp # stencilled walls of the Music Room
from purple import t_mvel # Mrs. Vanderbilt's bedroom: purple and gold cut velvet
from crimson import t_scut # Breakfast Room chairs: red and gold cut velvet
from rosedam import t_rosedam # Library: crimson damask with roses
from guestrooms import t_crimdam, t_clwp, t_tyrpap # Damask Room and Tyrolean Chimney Room: wallpapers from photographs
from clvel import t_clvel # Claude Room: red and cream velvet of bed, curtains, cushion
from carving import *  # acanthus carving, cut velvet, strapwork ceiling
from fandam import t_fandam # gold damask of the Louis XV Room
from persflor import t_persfl
from thirdfloor import t_palam, t_spray, t_fernt, t_gunred
from servcloth import t_ging # servants' dining room: red and white checks
from maidcloth import t_overs, t_wchk, t_rustp # servants' bedrooms: two woven bed covers; walk-in refrigerator: flaking paint
from tinlabels import t_tins # canning pantry: printed labels
from floral import t_chintz, t_needle, t_toile, t_china, t_crewel, t_golddam # printed cottons, needlework, blue-and-white china: one set of flowers

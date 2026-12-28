# carving.py : acanthus ornament for carved friezes and panels, cut velvet and the strapwork ceiling of the Breakfast Room (photographs 061, 137, 206, 303). Loaded by cloths.py.
import numpy as np, math
from make import N, TAU, U, W, noise, blur, relief, hexc, mix, save, ss, rs, bez, orn
from cloths import Cl, T, peony, small, gap, pleaf
def _b(c): return lambda u, v: (u*math.cos(c*u*.5)-v*math.sin(c*u), u*math.sin(c*u*.5)+v*math.cos(c*u))
def _env(w): return lambda t: w*.5*math.sin(math.pi*min(1, max(0, t))**.70)**.8 if t < 1 else 0
def aleaf(d, x, y, a, l, w=.46, c=0, L=4, g=.004, vein=1): # acanthus leaf: forward-curling lobes of three teeth, a rib and a vein to every lobe
    b, e = _b(c), _env(w); S = [(0, .035)]
    for k in range(L):
        for f, q in ((.06, .36), (.20, .74), (.33, .60), (.58, 1.0), (.72, .80), (.98, .95), (1.10, .62)):
            t = min(.985, (k+f)/L+.015); S.append((t, max(.006, e(t)*q)))
    S.append((1, 0)); d.cut(T([b(u, v) for u, v in S]+[b(u, -v) for u, v in S[::-1]], x, y, a, l), g)
    if vein:
        d.line(T([b(u, 0) for u in np.linspace(.05, .90, 12)], x, y, a, l), .0055*min(1.4, l/.2), 0, lambda t: 1.2-.8*t)
        for k in range(L):
            for s in (1, -1): t = (k+.12)/L; t2 = min(.95, (k+.70)/L); d.line(T([b(t, 0), b((t+t2)/2, s*e(t2)*.30), b(t2, s*e(t2)*.66)], x, y, a, l), .0036*min(1.4, l/.2), 0)
def vol(x, y, r0, r1, a0, turns, n=70): return [(x+(r0*(r1/r0)**(i/n))*math.cos(a0+turns*TAU*i/n), y+(r0*(r1/r0)**(i/n))*math.sin(a0+turns*TAU*i/n)) for i in range(n+1)]
def rinceau(d, x, y, r, a0, s, w=.030, k=3, l=.95, ros=.30, turns=1.2): # spiral stem with big leaves springing outwards and a rosette in the eye
    p = vol(x, y, r, r*.30, a0, turns*s); d.line(p, w, 255, lambda t: 1.1-.45*t); n = len(p)
    for i in range(k):
        j = int(n*(.10+.52*i/k)); X, Y = p[j]; q = p[j+1]; a = math.atan2(q[1]-Y, q[0]-X); f = 1-.42*i/k; aleaf(d, X, Y, a-s*.50, r*l*f, .62, s*1.25, 3, .0045)
    for i in range(k):
        j = int(n*(.20+.55*i/k)); X, Y = p[j]; q = p[j+1]; a = math.atan2(q[1]-Y, q[0]-X); aleaf(d, X, Y, a+s*.55, r*l*.50*(1-.35*i/k), .62, -s*.8, 2, .004)
    if ros: d.disc(x, y, r*ros*1.12, 0); peony(d, x, y, r*ros, 7, .3, .004, 2, 0)
    return p
def fill(d, r, n, lo, hi, kind=0, k=1.9): # leaves and little flowers into the remaining gaps
    for i in range(n):
        x, y, q = gap(d, r, top=3)
        if q < lo: break
        a = i*2.4; m = min(hi, q*k)
        if i % 4 == 3: small(d, x, y, min(hi*.42, q*.8), 5, r.random())
        elif kind: d.cut(pleaf(x-m*.5*math.cos(a), y-m*.5*math.sin(a), a, m, .46, .7), .003)
        else: aleaf(d, x-m*.5*math.cos(a), y-m*.5*math.sin(a), a, m, .58, .7 if i % 2 else -.7, 3 if m > .10 else 2, .004, m > .07)
def t_acan(): # running scroll: a wave with a spiral in every hollow, leaves over the joints
    d = Cl(); f = lambda x: .5-.33*math.cos(TAU*(x-.25)); d.line([(t, f(t)) for t in np.linspace(-.02, 1.02, 120)], .040)
    for cx, s in ((.25, 1), (.75, -1)):
        rinceau(d, cx+.01, .5+s*.045, .205, -.25*s, s, .034, 3, .92, .33, 1.25)
        X = cx+.205; Y = f(X); aleaf(d, X-.02, Y-s*.02, math.atan2(s*.33, .12), .23, .56, -s*.8, 4, .0045); aleaf(d, X+.02, Y-s*.05, -s*.50, .27, .52, s*.9, 4, .0045); aleaf(d, cx-.19, f(cx-.19)-s*.02, math.pi+s*.55, .20, .55, -s*.9, 3, .0045)
    fill(d, rs(192), 26, .020, .15); m = d.get(); m[:14] = 1; m[-14:] = 1; orn('acan', m, 10, k=2.6)
def t_carv(): # panel ornament: four spirals about an axis of palmettes
    d = Cl(); d.line([(.5, 1.0), (.5, .0)], .024)
    for s in (1, -1):
        A = lambda a: a if s > 0 else math.pi-a
        d.line(bez((.5, .985), (.5+s*.10, .97), (.5+s*.34, .98), (.5+s*.425, .80)), .032); rinceau(d, .5+s*.262, .755, .165, A(.25), -s, .028, 3, .95, .32, 1.25)
        d.line(bez((.5, .52), (.5+s*.04, .40), (.5+s*.06, .30), (.5+s*.095, .235)), .028); rinceau(d, .5+s*.235, .270, .142, A(math.pi+.25), s, .026, 3, .95, .32, 1.25)
        aleaf(d, .5+s*.01, .60, A(-.55), .23, .52, -s*.9, 4, .0045); aleaf(d, .5+s*.01, .56, A(.35), .17, .55, s*.9, 3, .0045); aleaf(d, .5+s*.01, .98, A(-.95), .20, .5, -s*.8, 3, .0045); aleaf(d, .5+s*.5, .52, -math.pi/2-s*.0, .24, .5, 0, 4, .0045)
    for k in (2, -2, 1, -1, 0): aleaf(d, .5, .16, -math.pi/2+k*.44, .17-.02*abs(k), .40, k*.25, 3, .0045)
    for k in (1, -1, 0): aleaf(d, .5, .72, -math.pi/2+k*.5, .20-.03*abs(k), .46, k*.3, 4, .0045)
    peony(d, .5, .545, .048, 7, 0, .004, 2, 0); peony(d, .5, .17, .036, 7, 0, .004, 2, 0); fill(d, rs(191), 60, .019, .15); orn('carv', d.get(), 8, k=2.4)
def _velvet(seed): # foliate ogees round pomegranate palmettes, half drop
    d = Cl(); og = lambda t, s: (s*.262*math.sin(math.pi*t)**1.15, .5-t)
    for ox, oy in ((.5, .5), (0, 0)):
        for s in (1, -1):
            P = [(ox+og(t, s)[0], oy+og(t, s)[1]) for t in np.linspace(0, 1, 60)]; d.line(P, .030, 255, lambda t: .7+.9*math.sin(math.pi*t))
            for i, t in enumerate(np.linspace(.07, .86, 9)):
                j = int(t*59); X, Y = P[j]; q = P[j+1]; a = math.atan2(q[1]-Y, q[0]-X); l = .125+.05*math.sin(math.pi*t); aleaf(d, X, Y, a+s*.85, l, .55, -s*.9, 3, .0045, 0); aleaf(d, X, Y, a-s*.85, l*.82, .55, s*.9, 3, .0045, 0)
    for ox, oy in ((.5, .5), (0, 0)): # palmette in the middle of each ogee
        for s in (1, -1): A = lambda a: a if s > 0 else math.pi-a; aleaf(d, ox, oy+.155, A(-.25), .19, .5, -s*1.6, 3, .0055, 0); aleaf(d, ox, oy+.175, A(.55), .14, .55, s*1.4, 3, .0055, 0)
        for k in (4, -4, 3, -3, 2, -2, 1, -1, 0): d.cut(pleaf(ox, oy+.07, -math.pi/2+k*.34, .27-.030*abs(k), .20, k*.20), .0055)
        d.cut([(ox+.058*math.cos(t), oy+.075+.072*math.sin(t)) for t in np.linspace(0, TAU, 30)[:-1]], .006); d.disc(ox, oy+.075, .036, 0, .048); d.disc(ox, oy+.075, .021, 255, .032); aleaf(d, ox, oy+.155, math.pi/2, .13, .55, 0, 3, .005, 0); d.disc(ox, oy+.5, .040, 0); peony(d, ox, oy+.5, .036, 7, 0, .004, 1, 0)
    fill(d, rs(seed), 90, .0135, .085, 1); return d.get()
def t_cutvel(): # the same design in one colour, to be tinted
    m = np.clip(_velvet(204), 0, 1); c = 1.18-.72*m*(.8+.3*blur(m, 2.2))+.04*noise(205, 1.5); save('cutvel', c, relief(m, 5)*3.2, .8, .78)
def t_bfceil(): # four lengths of running vine for the plaster ribs of the Breakfast Room ceiling (photograph 137): one tile = four times the width of the band, rows v = k/4 .. (k+1)/4; pale rose on a red-brown ground
    d = Cl(); r = rs(371); lf = lambda x, y, a, l, w=.66, c=0, L=3, v=0: aleaf(d, x, y, a, l, w, c, L, .0030, v)
    for row in range(4):
        y0 = (row+.5)/4; ph = (0, .125, .0625, .1875)[row]; A = .083; f = lambda x: y0-A*math.cos(TAU*2*(x-ph)); an = lambda x: math.atan2(f(x+.004)-f(x-.004), .008)
        for k in range(4): # every hollow of the wave holds a curl with a rosette in its eye; leaves fill the corners on its open side
            s = 1 if k % 2 == 0 else -1; cx = ph+k*.25; cy = y0+s*.014; X = cx-.125; a0 = math.atan2(f(X)-cy, X-cx); r0 = math.hypot(X-cx, f(X)-cy)
            lf(cx-.052, cy+s*.044, math.pi-s*.10, .086, .90, s*.5); lf(cx+.046, cy+s*.050, s*.30, .092, .90, -s*.7); lf(cx-.008, cy+s*.056, math.pi-s*.95, .062, .90, s*.9, 2)
            d.line(vol(cx, cy, r0, .050, a0, s*-1.12), .0215, 255, lambda t: 1.0-.30*t); d.disc(cx % 1, cy, .0400, 0)
            for q in range(6): a = TAU*q/6+row; d.cut(pleaf(cx+.007*math.cos(a), cy+.007*math.sin(a), a, .034, .92, .8), .0016)
            d.disc(cx % 1, cy, .0120, 0); d.disc(cx % 1, cy, .0095, 255)
        d.line([(t, f(t)) for t in np.linspace(-.02, 1.02, 200)], .0225)
        for k in range(4): # leaves over the crossing, berries beside them
            s = 1 if k % 2 == 0 else -1; X = ph+k*.25+.125; a = an(X); lf(X-.052, f(X-.052), a-s*.42, .104, .80, s*.9, 3, 1); lf(X+.046, f(X+.046), a+math.pi-s*.42, .098, .80, s*.9, 3, 1)
            for q in (-1, 0, 1): d.disc((X+.006*s+.021*q) % 1, y0-s*(.090-.012*abs(q)), .0098, 0); d.disc((X+.006*s+.021*q) % 1, y0-s*(.090-.012*abs(q)), .0084, 255)
    m = d.get(); y = (np.arange(N)+.5)/N*4 % 1; e = np.minimum(y, 1-y); m = m*ss(.020, .045, e)[:, None]
    h = relief(m, 8); o = np.clip(1-1.6*np.clip(blur(h, 6)-h, 0, 1), .30, 1.1); t = ss(.10, .70, blur(h, .8)); save('bfceil', mix(np.ones((N, N, 3))*hexc(0x74493a), np.ones((N, N, 3))*hexc(0xe2c4ae), t)*(o*(1+.05*noise(206, 1.7)))[..., None], h*8, 1.0, .6, mean=None)

def t_bilceil(): # strapwork of the Billiard Room (photograph 051); a pendant hangs at the corners of the tile
    x, y = np.abs(U-np.round(U)), np.abs(W-np.round(W)); S = [((0, 0), (.382, .118)), ((0, 0), (.118, .382)), ((.382, .118), (.5, .236)), ((.382, .118), (.5, 0)), ((.118, .382), (.236, .5)), ((.118, .382), (0, .5))]
    A = [(.5-.064*math.sin(math.pi*t), .226+.252*t) for t in np.linspace(0, 1, 15)]; S += list(zip(A, A[1:])); B = [(q, p) for p, q in A]; S += list(zip(B, B[1:])); d = np.full((N, N), 9., np.float32)
    for (ax, ay), (bx, by) in S:
        ex, ey = bx-ax, by-ay; t = np.clip(((x-ax)*ex+(y-ay)*ey)/(ex*ex+ey*ey), 0, 1); d = np.minimum(d, np.hypot(x-ax-ex*t, y-ay-ey*t))
    hw = .031; body = 1-ss(hw-.001, hw+.0055, d); lip = np.exp(-((d-.0245)/.0042)**2); gro = np.exp(-((d-.0165)/.0026)**2); step = np.exp(-((d-.044)/.0028)**2); h = .62*body+.38*lip*body-.12*gro+.10*step; h = blur(h, .9*N/1024+.35)
    cl = noise(931, 2.1); o = np.clip(1-1.35*(blur(h, 6*N/512)-h), .42, 1.10)*np.clip(1-1.0*(blur(h, 1.6*N/512)-h), .55, 1.12); t = np.clip(body*.8+.35*lip*body, 0, 1); c = mix(np.ones((N, N, 3))*hexc(0xd4a26c), np.ones((N, N, 3))*hexc(0xdfb37e), t)
    save('bilceil', c*(o*(1+.075*cl*(1-.6*body)+.03*noise(932, 1.3)))[..., None], h*9+.10*noise(933, 1.7)*(1-body), 1.0, .58, mean=None)
# ---------- wall cloth of the Library (photograph 123): crimson on orange, leafy ogee frames with a fan of leaves in each; three units across, two down, half drop
def t_libw():
    from cloths import Cl, sleaf, pleaf, small, T
    d = Cl(); UW, UH = 1/3, 1/2
    def put(p, g=.0026):
        for i in range(3):
            for j in range(2):
                for (ox, oy) in ((0, 0), (.5, .5)):
                    cx, cy = (i+.5+ox)*UW, (j+.5+oy)*UH; d.cut([(cx+x*UW, cy+y*UH) for x, y in p], g)
    def both(p, g=.0026): put(p, g); put([(-x, y) for x, y in p[::-1]], g)
    K = UW/UH; L = lambda x, y, a, l, w=1, c=0: [(px, y+(py-y)*K) for px, py in sleaf(x, y, a, l, w, c)]; P = lambda x, y, a, l, w=.34, c=0: [(px, y+(py-y)*K) for px, py in pleaf(x, y, a, l, w, c)]
    # frame: from the lower knot out to the side knots and back to the upper knot
    fr = lambda t: (.25*(1-math.cos(TAU*t)), .5-t); D = lambda t: (fr(t+.01)[0]-fr(t-.01)[0], (fr(t+.01)[1]-fr(t-.01)[1])/K)
    ts = [i/40 for i in range(1, 40)]; A = [(fr(t)[0]*.92+.012, fr(t)[1]) for t in ts]; B2 = [(fr(t)[0]*.92+.050, fr(t)[1]) for t in ts][::-1]; both(A+B2, .002); A = [(fr(t)[0]*.80-.02, fr(t)[1]) for t in ts[5:-5]]; B2 = [(fr(t)[0]*.80, fr(t)[1]) for t in ts[5:-5]][::-1]; both(A+B2, .002)
    for t, s, l in ((.13, 1, .19), (.22, -1, .20), (.31, 1, .16), (.38, -1, .17), (.58, 1, .15), (.64, -1, .19), (.75, 1, .17), (.80, -1, .15)):
        dx, dy = D(t); a = math.atan2(dy, dx); x, y = fr(t); both(L(x*.92+.02, y, a+s*.50, l, .92, s*.8), .0034)
    # knots where the frames meet
    for a in (-2.2, -1.57, -.94, .94, 1.57, 2.2): put(L(0, -.5, a, .13 if abs(abs(a)-1.57) < .1 else .11, 1.5))
    # bouquet
    for a, l, y in ((.62, .15, .13), (.28, .20, .10), (-.08, .23, .07), (-.42, .27, .04), (-.76, .30, .02), (-1.12, .33, 0)): both(L(.02, y, a, l, .74, .35), .0040)
    put(L(0, 0, -math.pi/2, .37, .80), .0040); both(P(.03, .16, .80, .17, .42, .7), .0036); both(P(.01, .17, 1.22, .17, .42, .4), .0036); put(P(0, .17, math.pi/2, .19, .42), .0036)
    both(P(.14, -.235, -1.15, .08, .5)); both(P(.115, .30, .9, .08, .5)); both(P(.30, .01, .1, .07, .6))
    for i in range(3):
        for j in range(2):
            for (ox, oy) in ((0, 0), (.5, .5)): small(d, (i+.5+ox)*UW % 1, ((j+.5+oy)*UH+.030) % 1, .030, 6, 0, .0022)
    m = blur(d.get(), .5); w = np.sin((U*170)*TAU)*.5+.5; g = 1+.05*noise(911, 1.4)+.05*(w-.5)
    col = mix(np.ones((N, N, 3))*hexc(0xbe8a5e), hexc(0x86493a), np.clip(m, 0, 1))*g[..., None]
    save('libw', np.clip(col, 0, 1), relief(m, 4)*.35+(1-m)*w*.12, 1.2, np.clip(.62-.18*m, 0, 1), mean=None)

# ---------- blue dragons on white for the deep bowls of the Library (photographs 123, 131, 272): the tile covers half the circumference (1.04 m) and the full height (.52 m)
def t_dragon():
    from cloths import Cl
    d = Cl(); r = np.random.default_rng(77); X = 2.0; pt = lambda x, y: (x/X, y) # x in units of the height, 0..2
    def poly(p, v=255, g=0): d.cut([pt(*q) for q in p], g, v)
    def line(p, w, v=255): [poly([(a[0]-(b[1]-a[1])/h*w/2, a[1]+(b[0]-a[0])/h*w/2), (b[0]-(b[1]-a[1])/h*w/2, b[1]+(b[0]-a[0])/h*w/2), (b[0]+(b[1]-a[1])/h*w/2, b[1]-(b[0]-a[0])/h*w/2), (a[0]+(b[1]-a[1])/h*w/2, a[1]-(b[0]-a[0])/h*w/2)], v) for a, b in zip(p, p[1:]) for h in (max(1e-6, math.hypot(b[0]-a[0], b[1]-a[1])),)]
    def crv(p, k=7): # smooth line through the points
        q = [p[0]]+list(p)+[p[-1]]; o = []
        for i in range(1, len(q)-2):
            a, b, c, e = q[i-1], q[i], q[i+1], q[i+2]
            for j in range(k): t = j/k; o.append(tuple(.5*(2*b[m]+(c[m]-a[m])*t+(2*a[m]-5*b[m]+4*c[m]-e[m])*t*t+(3*b[m]-a[m]-3*c[m]+e[m])*t**3) for m in (0, 1)))
        return o+[p[-1]]
    def brush(p, w, v=255): # stroke that swells and runs out
        q = crv(p); n = len(q); [line([q[i], q[i+1]], w*(.35+.65*math.sin(math.pi*min(1, (i+1)/n*1.05))**.7), v) for i in range(n-1)]; [circ(a[0], a[1], w*.42*(.35+.65*math.sin(math.pi*min(1, (i+1)/n*1.05))**.7), v, 8) for i, a in enumerate(q)]
    circ = lambda x, y, q, v=255, n=18: poly([(x+q*math.cos(TAU*i/n), y+q*math.sin(TAU*i/n)) for i in range(n)], v)
    # borders: panels with a ring and a drop
    for y0, y1, n in ((.045, .205, 14), (.835, .965, 14)):
        line([(0, y0), (2, y0)], .012); line([(0, y1), (2, y1)], .010); line([(0, y0+.02), (2, y0+.02)], .004)
        for i in range(n):
            w = 2/n; x = (i+.5)*w; h = y1-y0-.03; c = y0+.02+h*.5; line([(x-w*.5, y0+.02), (x-w*.5, y1)], .006); line([(x-w*.40, y1-.012), (x-w*.40, y0+.05), (x-w*.25, y0+.032), (x+w*.25, y0+.032), (x+w*.40, y0+.05), (x+w*.40, y1-.012)], .009); circ(x, c-h*.06, .031); circ(x, c-h*.06, .014, 0); poly([(x-.020, c+h*.22), (x, c+h*.12), (x+.020, c+h*.22), (x, c+h*.44)])
    line([(0, .018), (2, .018)], .016)
    # dragon: thick winding body, crest, legs with claws, head with mane and whiskers
    n = 150; T = [i/n for i in range(n+1)]; C = [(.40+1.42*t+.045*math.sin(6.2*math.pi*t+1.9), .525+.155*math.sin(3.1*math.pi*t+.25)*(1-.18*t)) for t in T]; W = [.064*(min(1, t*6+.55))*(1-t)**.50+.007 for t in T]
    def nor(i): a, b = C[max(0, i-1)], C[min(n, i+1)]; h = math.hypot(b[0]-a[0], b[1]-a[1]); return (-(b[1]-a[1])/h, (b[0]-a[0])/h), ((b[0]-a[0])/h, (b[1]-a[1])/h)
    up = [(C[i][0]-nor(i)[0][0]*W[i], C[i][1]-nor(i)[0][1]*W[i]) for i in range(n+1)]; dn = [(C[i][0]+nor(i)[0][0]*W[i], C[i][1]+nor(i)[0][1]*W[i]) for i in range(n+1)]
    for i in range(4, n-6, 4): # crest
        N1, D1 = nor(i); w = W[i]; b = up[i]; poly([(b[0]-D1[0]*.016, b[1]-D1[1]*.016), (b[0]-N1[0]*(.012+w*.5)+D1[0]*.028, b[1]-N1[1]*(.012+w*.5)+D1[1]*.028), (b[0]+D1[0]*.018, b[1]+D1[1]*.018)])
    poly(up+dn[::-1])
    for i in range(8, n-14, 3): # scales left open, belly bars
        N1, D1 = nor(i); w = W[i]
        for k in ((-.55, -.12, .3) if i % 6 < 3 else (-.33, .1)): c = (C[i][0]+N1[0]*w*k, C[i][1]+N1[1]*w*k); line([(c[0]+w*.20*math.cos(a), c[1]+w*.20*math.sin(a)) for a in [math.atan2(D1[1], D1[0])+q for q in (-1.3, -.65, 0, .65, 1.3)]], .0045, 0)
        b = C[i]; line([(b[0]+N1[0]*w*.55, b[1]+N1[1]*w*.55), (b[0]+N1[0]*w*.93, b[1]+N1[1]*w*.93)], .0045, 0)
    for i, s, a in ((20, -1, -2.2), (40, 1, 1.15), (78, -1, -1.1), (106, 1, .85)): # legs
        N1, _ = nor(i); b = (C[i][0]+s*N1[0]*W[i]*.6, C[i][1]+s*N1[1]*W[i]*.6); k = (b[0]+.10*math.cos(a+.5*s), b[1]+.075*math.sin(a+.5*s)); f = (k[0]+.075*math.cos(a-.9*s), k[1]+.055*math.sin(a-.9*s)); line([b, k], .042); line([k, f], .026); circ(k[0], k[1], .021); circ(f[0], f[1], .017)
        for q in (-1.5, -.75, 0, .75, 1.5): e = (f[0]+.052*math.cos(a-.7*s+q), f[1]+.052*math.sin(a-.7*s+q)); poly([(f[0]+.010*math.cos(a-.7*s+q+1.57), f[1]+.010*math.sin(a-.7*s+q+1.57)), e, (f[0]-.010*math.cos(a-.7*s+q+1.57), f[1]-.010*math.sin(a-.7*s+q+1.57))])
    hx, hy = C[0][0]-.01, C[0][1]-.02 # head looking left
    poly([(hx+.05, hy-.07), (hx-.02, hy-.085), (hx-.075, hy-.052), (hx-.145, hy-.050), (hx-.165, hy-.018), (hx-.10, hy-.002), (hx-.155, hy+.030), (hx-.10, hy+.052), (hx-.03, hy+.060), (hx+.05, hy+.07)], g=.004); circ(hx-.030, hy-.040, .016, 0); circ(hx-.030, hy-.040, .008); line([(hx-.135, hy-.012), (hx-.05, hy+.006)], .006, 0)
    for q in range(7): a = -2.2+q*.30; brush([(hx+.02, hy-.04+q*.012), (hx+.07+.02*q, hy-.10+q*.030), (hx+.13, hy-.115+q*.036), (hx+.19-.008*q, hy-.15+q*.044)], .017)
    for s in (-1, 1): brush([(hx-.15, hy-.03), (hx-.20, hy-.03+s*.05), (hx-.17, hy-.03+s*.10), (hx-.22, hy-.03+s*.15)], .009)
    circ(.10, .46, .030); circ(.10, .46, .016, 0) # pearl
    for q in range(5): a = q*TAU/5; brush([(.10+.034*math.cos(a), .46+.034*math.sin(a)), (.10+.062*math.cos(a+.4), .46+.062*math.sin(a+.4)), (.10+.088*math.cos(a+.1), .46+.088*math.sin(a+.1))], .012)
    occ = [(c[0], c[1], w+.075) for c, w in zip(C, W)]+[(.10, .46, .13), (hx-.08, hy, .16)] # flame clouds in the open places
    k = 0
    for _ in range(900):
        x, y = r.random()*2, .27+r.random()*.50; q = .035+.03*r.random()
        if any((min(abs(x-a), 2-abs(x-a)))**2+(y-b)**2 < (c+q*.75)**2 for a, b, c in occ): continue
        for s, l in ((0, 1.25), (.50, .95), (-.50, .80)): brush([(x-q*.9+q*l*t*2.1, y+s*q*(.3+t)+q*.22*math.sin(t*7.5+s*3)) for t in (0, .25, .5, .75, 1)], .0135)
        circ(x-q*1.0, y, .017); circ(x-q*1.0, y, .006, 0); occ.append((x, y, q*1.5)); k += 1
        if k > 24: break
    m = np.clip(blur(d.get(), .55), 0, 1); wash = np.clip(.90+.055*noise(912, 2.2, hi=16), .72, 1); base = np.ones((N, N, 3))*np.array([.83, .87, .90])*(1+.02*noise(913, 1.8))[..., None]
    save('dragon', np.clip(mix(base, hexc(0x1e3a78), np.clip(m*wash, 0, 1)), 0, 1), None, 0, .5, mean=None)

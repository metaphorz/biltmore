# musicroom.py : the two patterns of the Music Room. t_stamp: walls, canvas stencilled in brown after int 313, scalloped net with rosettes, acorns and lilies over small crowns by turns (used by make.py for the layer 'stamp').
# .venv/bin/python src/tex/musicroom.py : src/art/grospoint.webp, cover of the tall carved chairs after int 315, rose brown flowers and grey scrolling leaves on cream, stitched; repeats
import numpy as np, math, os, sys
if __name__ == '__main__': sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('TEXN', '1024')
from make import N, Q, TAU, U, W, noise, blur, hexc, mix, save, bez, rs
P2 = math.pi/2
def t_stamp():
    from cloths import Cl
    A = Cl(); B = Cl(); K = 4. # A dark, B the light bands of the crowns ; units: one motif is 1 wide, rows are 1 apart
    def cell(kind, ox, oy):
        f = lambda x, y: ((ox+x)/K, (oy+y)/K); poly = lambda p, v=255, L=A: L.poly([f(x, y) for x, y in p], v); line = lambda p, w, v=255, L=A: L.line([f(x, y) for x, y in p], w/K, v)
        def blob(x, y, a, l, w, v=255, L=A, e=.8): # pointed oval from its root
            c, s = math.cos(a), math.sin(a); q = [(t, w/l*.5*math.sin(math.pi*t**e)) for t in np.linspace(0, 1, 11)]; poly([(x+(u*c-k*s)*l, y+(u*s+k*c)*l) for u, k in q+[(u, -k) for u, k in q[::-1]]], v, L)
        def dash(x, y, a, l, w0, w1, v=255): c, s = math.cos(a), math.sin(a); poly([(x-w0*s/2, y+w0*c/2), (x+l*c-w1*s/2, y+l*s+w1*c/2), (x+l*c+w1*s/2, y+l*s-w1*c/2), (x+w0*s/2, y-w0*c/2)], v)
        dot = lambda x, y, r: A.disc(*f(x, y), r/K)
        # rosette on the crossing, net of double scallops down to the next crossings
        dot(0, 0, .021); [dot(.056*math.cos(TAU*i/8), .056*math.sin(TAU*i/8), .017) for i in range(8)]; [dot(.095*math.cos(TAU*(i+.5)/8), .095*math.sin(TAU*(i+.5)/8), .007) for i in range(8)]
        for s in (1, -1):
            for o, w in ((0, .020), (.040, .022)):
                a = bez((.105-.2*o, .035+1.1*o), (.215-.6*o, .11+.9*o), (.30-.9*o, .26+.5*o), (.315-1.0*o, .455+.2*o), 14); line([(s*x, y) for x, y in a], w)
                b = bez((.285-.5*o, .475+1.0*o), (.385-.8*o, .54+.9*o), (.460-1.0*o, .68+.5*o), (.478-1.1*o, .895), 14); line([(s*x, y) for x, y in b], w)
        if kind == 0: # acorn with two oak leaves
            t = .16; R = lambda p: [(.045+x*math.cos(t)-y*math.sin(t), .36+x*math.sin(t)+y*math.cos(t)) for x, y in p]; poly(R([(0, -.165), (.022, -.135), (.052, -.10), (.070, -.045), (.074, .012), (0, .030), (-.074, .012), (-.070, -.045), (-.052, -.10), (-.022, -.135)])); poly(R([(-.078, .030), (0, .050), (.078, .030), (.072, .075), (.045, .112), (0, .128), (-.045, .112), (-.072, .075)]))
            line(bez((.02, .49), (.015, .60), (.055, .62), (.075, .66), 10)+bez((.075, .66), (.10, .72), (.09, .78), (.13, .80), 8)[1:], .026); line(bez((.055, .62), (-.01, .72), (.01, .80), (-.045, .90), 10), .014); line(bez((.075, .66), (.05, .76), (.06, .82), (.03, .88), 10), .012)
            def oak(x, y, a, l, w, n): # lobed leaf, its veins left open
                c, s = math.cos(a), math.sin(a); g = lambda u, v: (x+(u*c-v*s)*l, y+(u*s+v*c)*l); up = [(0, .02)]
                for i in range(n): u = .08+.80*(i+.5)/n; h = w*math.sin(math.pi*(.12+.80*(i+.5)/n))**.7; up += [(u-.36/n, h*.50), (u-.16/n, h*.94), (u+.14/n, h), (u+.34/n, h*.72)]
                up += [(1, 0)]; poly([g(*p) for p in up]+[g(u, -v) for u, v in up[::-1]]); line([g(.0, 0), g(.86, 0)], .013, 0)
                for i in range(n-1): u = .16+.70*i/(n-1); [line([g(u, 0), g(u+.13, k*w*.72)], .010, 0) for k in (1, -1)]
            oak(-.05, .72, math.pi+.42, .235, .62, 4); oak(.075, .625, -.78, .235, .40, 5)
            for x, y, a, l, w in ((.13, .815, -.50, .135, .080), (.03, .885, -.3, .11, .055), (-.10, .91, math.pi-.35, .14, .085)): blob(x, y, a, l, w); line([(x+.02*math.cos(a), y+.02*math.sin(a)), (x+l*.85*math.cos(a), y+l*.85*math.sin(a))], .010, 0)
            blob(.150, .385, -1.05, .065, .040); blob(.190, .335, -1.0, .035, .018); blob(-.135, .505, .15, .085, .075); [dot(x, y, .012) for x, y in ((-.115, .30), (.155, .25), (-.255, .60), (.29, .66), (-.27, .86), (.235, .80), (.155, .46), (-.04, .55))]
        else: # three lilies on long stalks
            def lily(x, y, a, r, rays=1): # bell of three petals, dots of the stamens above it
                c, s = math.cos(a), math.sin(a); g = lambda u, v: (x+u*c-v*s, y+u*s+v*c); poly([g(*p) for p in ((0, .012), (r*.55, .026), (r*.80, .060), (r*1.15, .100), (r*1.05, .055), (r*.78, .012), (r*.62, 0), (r*.78, -.012), (r*1.05, -.055), (r*1.15, -.100), (r*.80, -.060), (r*.55, -.026), (0, -.012))]); blob(*g(r*.72, 0), a, r*.36, .032)
                if rays: [dash(*g(r*1.26, v), a+v*2.0, .034, .012, .016) for v in (-.075, 0, .075)]; dot(*g(r*1.28, .035), .008); dot(*g(r*1.28, -.035), .008)
            lily(0, .45, -P2, .165); line([(0, .47), (0, .985)], .017); blob(.095, .565, -1.42, .22, .062, e=1.1); blob(-.060, .62, -1.72, .20, .060, e=1.1)
            lily(.115, .72, -.92, .115); lily(-.105, .78, -2.35, .10); line(bez((.115, .72), (.075, .78), (.055, .86), (.05, .96), 8), .013); line(bez((-.105, .78), (-.075, .84), (-.055, .90), (-.05, .97), 8), .013)
            for s in (1, -1): poly([(s*x, y) for x, y in bez((.055, .985), (.06, .90), (.13, .85), (.235, .835), 9)+bez((.235, .835), (.255, .875), (.22, .915), (.185, .90), 6)+bez((.185, .90), (.14, .89), (.09, .93), (.085, .985), 7)]); blob(s*.035, .86, -P2+s*.40, .125, .040); dash(s*.095, .985, -P2+s*.75, .09, .010, .020)
            [dot(x, y, .010) for x, y in ((-.12, .40), (.14, .36), (-.19, .62), (.24, .60), (.27, .72), (-.27, .74))]
        # crown: points with curls on a banded ring, three strokes under it
        for i in range(5):
            x = -.125+.0625*i; y = 1.075+.030*abs(i-2)/2*0; dash(x, 1.105, -P2, .060, .030, .012); dot(x, 1.036, .013)
            if i < 4: line(bez((x+.012, 1.10), (x+.020, 1.055), (x+.043, 1.055), (x+.050, 1.10), 7), .010)
        poly([(-.150, 1.098), (.150, 1.098), (.146, 1.120), (-.146, 1.120)])
        for k in range(4): line([(x*(1-.05*k), 1.140+.026*k+.010*math.cos(x*9)) for x in np.linspace(-.148, .148, 7)], .013, 255, B)
        for x, l in ((-.055, .115), (0, .150), (.055, .115)): dash(x, 1.285, P2, l, .024, .006); dash(x-.014, 1.285, P2+.25, l*.45, .010, .004); dash(x+.014, 1.285, P2-.25, l*.45, .010, .004)
    for j in range(4):
        for i in range(4): cell(j % 2, i+.5*(j % 2), j)
    a = A.get(); b = B.get()*(1-a); one = np.ones((N, N, 3)); st = np.sin(U*150*TAU)*np.sin(W*150*TAU); g = one*hexc(0xe8d3b8)*(1+.05*noise(168, 1.6)[..., None]); wear = np.clip(.93+.05*noise(169, 1.8), 0, 1)
    img = mix(g, one*hexc(0xbc8c70), b*.85); img = mix(img, one*hexc(0x643a2b), a*wear); save('stamp', img*(1+.04*st[..., None]), a*.15+st*.1, 1, .7, mean=None)
class Pn: # paints outlined shapes over one another, wraps round on all sides
    def __init__(s, c):
        from PIL import Image, ImageDraw
        s.n = N*Q; s.im = Image.new('RGB', (s.n, s.n), c); s.oc = Image.new('L', (s.n//8, s.n//8), 0); s.d = ImageDraw.Draw(s.im); s.o = ImageDraw.Draw(s.oc)
    def poly(s, p, c, ln=None, w=.0026):
        xs = [a for a, _ in p]; ys = [b for _, b in p]
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                if max(xs)+ox < -.02 or min(xs)+ox > 1.02 or max(ys)+oy < -.02 or min(ys)+oy > 1.02: continue
                q = [((a+ox)*s.n, (b+oy)*s.n) for a, b in p]; s.d.polygon(q, fill=c); s.o.polygon([(a/8, b/8) for a, b in q], fill=255)
                if ln: s.d.line(q+q[:2], fill=ln, width=max(1, round(w*s.n)), joint='curve')
    def line(s, p, c, w):
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1): q = [((a+ox)*s.n, (b+oy)*s.n) for a, b in p]; s.d.line(q, fill=c, width=max(1, round(w*s.n)), joint='curve'); s.o.line([(a/8, b/8) for a, b in q], fill=255, width=2)
def grospoint():
    from PIL import Image
    from scipy import ndimage as nd
    r = rs(771); P = Pn((226, 211, 178)); T = lambda p, x, y, a, l: [(x+(u*math.cos(a)-v*math.sin(a))*l, y+(u*math.sin(a)+v*math.cos(a))*l) for u, v in p]; mir = lambda q: q+[(u, -v) for u, v in q[::-1]]
    ROSE = [((197, 146, 120), (143, 88, 70), (229, 199, 172)), ((184, 128, 104), (128, 74, 58), (222, 188, 160)), ((206, 164, 136), (150, 98, 78), (234, 208, 182))]; OL = [((178, 170, 144), (134, 125, 101), (212, 204, 180)), ((190, 178, 142), (142, 129, 96), (220, 209, 178)), ((168, 164, 148), (122, 118, 104), (204, 200, 184))]
    PT = mir([(0, .05), (.20, .13), (.33, .30), (.47, .35), (.53, .25), (.66, .30), (.77, .22), (.80, .11), (.92, .08), (1, 0)])
    def petal_(x, y, a, l, w, c): P.poly(T([(u, v*w) for u, v in PT], x, y, a, l), c[0], c[1]); P.line(T([(.12, 0), (.78, 0)], x, y, a, l), c[2], .0030); [P.line(T([(.34, 0), (.52, k*.17*w)], x, y, a, l), c[2], .0022) for k in (1, -1)]
    def rosette(x, y, R, a0, c): # seen from the front
        for m, q, o in ((7, 1., 0), (7, .70, .5)): [petal_(x, y, a0+TAU*(j+o)/m+.05*r.normal(), R*q*(.92+.16*r.random()), 1.15, c) for j in range(m)]
        for j in range(5): P.poly(T([(0, 0), (.5, .22), (1, 0), (.5, -.22)], x, y, a0+TAU*j/5, R*.27), (238, 224, 196), c[1], .0018)
        P.poly([(x+R*.07*math.cos(t), y+R*.07*math.sin(t)) for t in np.linspace(0, TAU, 10)[:-1]], c[1])
    def bell(x, y, R, a, c, g): # seen from the side, in its green cup
        for k in sorted(range(-2, 3), key=lambda k: -abs(k)): petal_(x, y, a+k*.42, R*(1.12-.07*abs(k)), 1.0, c)
        for k in (-1, 1, 0): P.poly(T(mir([(0, .06), (.35, .20), (.7, .13), (1, 0)]), x-R*.12*math.cos(a), y-R*.12*math.sin(a), a+k*.55, R*.52), g[0], g[1])
    def curl(x, y, a, l, d, c): # acanthus tendril rolled in at its tip, lobes on the outside
        n = 26; X, Y = x, y; L, R_ = [], []
        for i in range(n+1): t = i/n; b = a+d*(.4+3.6*t**1.7)*t; w = l*(.115*(1-t)**.55+.012)*min(1, t*5+.35); u = w+l*.055*(1-t)*abs(math.sin(TAU*2.0*t)); L.append((X+d*w*-math.sin(b)*1., Y+d*w*math.cos(b))); R_.append((X+d*u*math.sin(b), Y-d*u*math.cos(b))); X += l*1.15/n*math.cos(b); Y += l*1.15/n*math.sin(b)
        P.poly(L+R_[::-1], c[0], c[1]); P.line([((p[0]+q[0])/2, (p[1]+q[1])/2) for p, q in list(zip(L, R_))[2:18]], c[2], .0026)
    HD = [(.22, .17, .100, 0), (.70, .28, .094, 0), (.40, .56, .098, 0), (.88, .72, .098, 0), (.12, .80, .094, 0), (.60, .90, .092, 0), (.47, .13, .088, 1), (.95, .10, .086, 1), (.08, .47, .088, 1), (.66, .59, .088, 1), (.36, .84, .086, 1), (.91, .42, .080, 1)]
    for i, (x, y, R, k) in enumerate(HD): # stalks run on from flower to flower
        z = HD[(i+5) % len(HD)]; dx, dy = z[0]-x, z[1]-y; dx -= round(dx); dy -= round(dy); q = bez((x, y), (x+.30*dx-.35*dy, y+.30*dy+.35*dx), (x+.70*dx+.30*dy, y+.70*dy-.30*dx), (x+dx, y+dy), 40); P.line(q, OL[i % 3][1], .0105); P.line(q, OL[i % 3][0], .0060)
        for j in range(6, 36, 6): a = math.atan2(q[j+1][1]-q[j-1][1], q[j+1][0]-q[j-1][0]); s = 1 if (j//6) % 2 else -1; curl(*q[j], a+s*.55, .085+.035*r.random(), s, OL[int(r.integers(3))])
    for i, (x, y, R, k) in enumerate(HD): (bell(x, y, R*1.05, r.random()*TAU, ROSE[i % 3], OL[(i+1) % 3]) if k else rosette(x, y, R, r.random(), ROSE[i % 3]))
    for i in range(130): # what is still empty: small tendrils, leaves and buds
        o = np.asarray(P.oc) > 0; m = len(o); e = nd.distance_transform_edt(~np.pad(o, 30, mode='wrap'))[30:-30, 30:-30]/m; f = e+.010*r.random(e.shape)*(e > 0); j = int(np.argmax(f)); x, y, c = (j % m+.5)/m, (j//m+.5)/m, float(e.flat[j])
        if c < .017: break
        c = min(c, .05); a = r.random()*TAU; g = OL[int(r.integers(3))]; h = ROSE[int(r.integers(3))]
        if i % 5 == 0: [P.poly(T(mir([(0, .06), (.5, .34), (.85, .26), (1, 0)]), x, y, a+TAU*j/5, c*.86), h[0], h[1], .0020) for j in range(5)]; P.poly([(x+c*.18*math.cos(t), y+c*.18*math.sin(t)) for t in np.linspace(0, TAU, 8)[:-1]], h[2])
        elif i % 5 in (1, 3): curl(x-c*.6*math.cos(a), y-c*.6*math.sin(a), a, c*1.75, 1 if r.random() < .5 else -1, g)
        else: [P.poly(T(mir([(0, .03), (.35, .24), (.7, .20), (1, 0)]), x-c*.7*math.cos(a), y-c*.7*math.sin(a), a+t, c*l), g[0] if t else h[0], g[1] if t else h[1], .0020) for t, l in ((.7, .95), (-.7, .95), (0, 1.35))]
    a = np.asarray(P.im.resize((N, N), Image.LANCZOS), dtype=np.float32)/255; img = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4); img = img*.80+hexc(0xe6d4b0)*.20; img = img*(1+.08*noise(772, 2.0))[..., None] # faded
    # stitches, each a little lighter in its middle
    n = 256; q = N//n; img = img.reshape(n, q, n, q, 3).mean((1, 3)); g = r.normal(0, 1, (n, n, 1))*.03; img = np.repeat(np.repeat(np.clip(img*(1+g), 0, 1), q, 0), q, 1); t = (np.arange(N) % q+.5)/q; s = np.sin(math.pi*t)**.6; img = img*(.84+.24*np.minimum(s[:, None], s[None, :]))[..., None]
    c = np.clip(img, 0, 1); c = np.where(c <= .0031308, c*12.92, 1.055*np.power(np.maximum(c, 1e-8), 1/2.4)-.055); p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'art', 'grospoint.webp'); Image.fromarray((c*255+.5).astype(np.uint8)).save(p, quality=86, method=6); print(os.path.getsize(p)//1024, 'KB')
if __name__ == '__main__': grospoint()

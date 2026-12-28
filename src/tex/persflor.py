# persflor.py : the printed cloth of the armchairs and the settee in the Third Floor Living Hall after int 005, 383 and 386: ivory ground; down the middle a panel closely filled with leaves,
# a red lotus and a salmon carnation by turns, between two taupe bands of small flowers; on the plain ground beside it a wreath with two red rosettes. 1000 units = one repeat (.64 m); the panel lies on the edge of the tile, so that u = 0 is its middle.
from make import *
K4=3
class Print:
    def __init__(s,bg): s.n=K4*N; s.k=s.n/1000; s.im=Image.new('RGB',(s.n,s.n),bg); s.d=ImageDraw.Draw(s.im)
    def tiles(s,P):
        for ox in (-1000,0,1000):
            for oy in (-1000,0,1000):
                R=[((x+ox)*s.k,(y+oy)*s.k) for x,y in P]; xs=[a for a,_ in R]; ys=[b for _,b in R]
                if max(xs)>-30 and min(xs)<s.n+30 and max(ys)>-30 and min(ys)<s.n+30: yield R
    def poly(s,P,c): [s.d.polygon(R,fill=c) for R in s.tiles(P)]
    def line(s,P,w,c):
        for R in s.tiles(P): s.d.line(R,fill=c,width=max(1,round(w*s.k)),joint='curve')
IV,PG,OL,BL,TE,RE,DR,PK,SA,TA,LI,WH=[tuple((h>>q)&255 for q in (16,8,0)) for h in (0xe7d9b6,0xeadfc2,0x84835e,0x6c7f92,0x5d7a78,0xa93f48,0x792a38,0xd59488,0xc8795f,0xbdae9b,0x6a6a72,0xf3ead2)]
def pl(x,y,a,P): c,z=math.cos(a),math.sin(a); return [(x+u*c-v*z,y+u*z+v*c) for u,v in P]
def leaf(C,x,y,a,l,w,c,rim=None,vein=None):
    U=np.linspace(0,1,13); P=[(l*u,w*math.sin(math.pi*u**.75)) for u in U]+[(l*u,-w*math.sin(math.pi*u**.75)) for u in U[::-1]]
    if rim: C.poly(pl(x,y,a,[(p*1.12-l*.05,q*1.5) for p,q in P]),rim)
    C.poly(pl(x,y,a,P),c)
    if vein: C.line(pl(x,y,a,[(l*.1,0),(l*.82,0)]),max(1.6,w*.16),vein)
def disc(C,x,y,rx,ry,c,n=26,wob=0,m=5): C.poly([(x+rx*(1+wob*math.cos(m*t))*math.cos(t),y+ry*(1+wob*math.cos(m*t))*math.sin(t)) for t in np.linspace(0,TAU,n)[:-1]],c)
def bud(C,x,y,r,c,c2,n=5): disc(C,x,y,r*1.22,r*1.22,WH); [disc(C,x+r*.60*math.cos(t),y+r*.60*math.sin(t),r*.44,r*.44,c,14) for t in np.linspace(-.3,TAU-.3,n+1)[:-1]]; disc(C,x,y,r*.34,r*.34,c2,14)
def lotus(C,x,y,s): # spiky petals in two rows over a calyx, every petal with a pale rim and a darker heart
    for t,l,w,c in ((-2.05,.86,.15,RE),(2.05,.86,.15,RE),(-1.52,1.02,.17,RE),(1.52,1.02,.17,RE),(-1.02,1.08,.18,RE),(1.02,1.08,.18,RE),(-.52,1.10,.19,RE),(.52,1.10,.19,RE),(0,1.16,.20,RE)):
        b=(x+.10*s*math.sin(t),y-.10*s*math.cos(t)+.16*s); a=t-math.pi/2; leaf(C,*b,a,l*s*.92,w*s*.92,c,WH); leaf(C,b[0]+.20*s*math.sin(t),b[1]-.20*s*math.cos(t),a,l*s*.52,w*s*.42,DR); leaf(C,b[0]+.55*s*math.sin(t),b[1]-.55*s*math.cos(t),a,l*s*.30,w*s*.26,PK)
    for t in (-.72,-.25,.25,.72): leaf(C,x,y+.20*s,t-math.pi/2,.52*s,.12*s,PK,WH,RE)
    disc(C,x,y+.18*s,.17*s,.13*s,WH); disc(C,x,y+.18*s,.13*s,.09*s,(190,150,84))
    for t in (-2.5,-1.95,1.95,2.5): leaf(C,x,y+.26*s,t-math.pi/2,.50*s,.10*s,TE,WH,WH)
def carnation(C,x,y,s): # fan of toothed petals
    P=lambda r,d: [(x+r*s*(1+d*(1 if i%2 else -1))*math.sin(t),y+.34*s-r*s*(1+d*(1 if i%2 else -1))*math.cos(t)*.96) for i,t in enumerate(np.linspace(-1.42,1.42,31))]+[(x,y+.42*s)]
    C.poly(P(1.09,.05),WH); C.poly(P(1.0,.055),SA); C.poly(P(.74,.05),PK); C.poly(P(.66,.06),SA); C.poly(P(.40,.05),RE)
    for t in np.linspace(-1.15,1.15,7): C.line([(x+.30*s*math.sin(t),y+.34*s-.30*s*math.cos(t)),(x+.90*s*math.sin(t),y+.34*s-.90*s*math.cos(t))],3.2,(178,96,78))
    leaf(C,x-.02*s,y+.36*s,-2.5,.46*s,.10*s,OL,WH); leaf(C,x+.02*s,y+.36*s,-.64,.46*s,.10*s,OL,WH); disc(C,x,y+.42*s,.11*s,.15*s,OL)
def draw_print():
    C=Print(IV); r=rs(77)
    for a,b,c in ((-262,262,LI),(-257,257,TA),(-192,192,LI),(-187,187,PG)): C.poly([(a,-10),(b,-10),(b,1010),(a,1010)],c)
    # two garlands that part and meet round the blossoms
    og=lambda y,s,w=1: (s*(20+142*w*math.sin(math.pi*((y-60)%500)/500)**1.25),y)
    for s in (-1,1):
        P=[og(y,s) for y in np.linspace(60,1060,120)]; C.line(P,4.2,OL)
        for i in range(2,118,3):
            x,y=P[i]; a=math.atan2(P[i+1][1]-y,P[i+1][0]-x)
            for q in (-1,1): c=(BL,OL,TE,BL,RE)[(i//3+(q>0)*2)%5]; leaf(C,x,y,a+q*(.80+.25*r.random()),34+8*r.random(),7.6,c,None,WH if i%2 else None)
    for y0,f in ((300,'l'),(800,'c')): # stems and small flowers beside the blossoms
        for s in (-1,1):
            for u,v,a,c in ((62,-150,.4,BL),(34,-182,1.0,OL),(100,150,-.5,TE),(58,176,-1.1,BL),(142,-20,.1,OL)): leaf(C,s*u,y0+v,(math.pi/2-s*(math.pi/2-a)) if True else a,36,8.5,c,None,WH)
            bud(C,s*(118 if f=='l' else 112),y0-112,15,BL if f=='l' else RE,(196,152,84)); bud(C,s*92,y0+116,13,RE if f=='l' else BL,WH); bud(C,s*158,y0+34,11,SA,DR); bud(C,s*160,y0-190,10.5,RE,WH)
            C.line([(0,y0+90),(s*26,y0+128),(s*70,y0+140),(s*92,y0+122)],3.2,OL); C.line([(0,y0-140),(s*40,y0-150),(s*84,y0-140),(s*112,y0-118)],3.0,OL)
            for t in np.linspace(.1,.95,5): leaf(C,s*(20+66*t),y0+128+14*math.sin(3*t),(.7 if s>0 else math.pi-.7)+(-1.5*s if t>.5 else 0),22,5.5,OL)
        (lotus if f=='l' else carnation)(C,0,y0,122 if f=='l' else 104)
    for y0 in (60,560): # sprigs in the corners outside the garlands and round the narrow places
        for s in (-1,1):
            for u,v,a,c in ((166,0,-1.5,BL),(166,0,-.7,OL),(166,0,-2.4,TE),(166,0,1.5,BL),(166,0,.7,OL),(166,0,2.4,TE),(112,-34,-1.0,OL),(104,38,1.0,BL),(138,-74,-1.2,TE),(136,76,1.2,OL),(52,-6,-.2,BL),(66,14,.5,OL)): leaf(C,s*u,y0+v,a if s>0 else math.pi-a,30,7.4,c,None,WH if c is BL else None)
            bud(C,s*166,y0,12,RE,(196,152,84))
    # side bands: rosettes and paired leaves between dotted lines
    for s in (-1,1):
        for i in range(10):
            y=50+100*i; x=s*224.5; bud(C,x,y,14.5,(RE,SA)[i%2],WH,6); [leaf(C,x,y+50*q,math.pi/2*(1 if q>0 else -1)*-1+e*.75,24,6,(BL,OL)[(i+(e>0))%2]) for q in (-1,1) for e in (-1,1)]; disc(C,x,y+50,5,5,DR,12)
        for x in (s*198,s*251):
            for i in range(50): disc(C,x,10+20*i,3.0,3.0,WH,10)
    # wreath on the plain ground, a spray half a repeat away
    for i in range(34):
        t=TAU*i/34; x,y=500+128*math.cos(t),500+88*math.sin(t); leaf(C,x,y,t+math.pi/2+(.55 if i%2 else -.55),27,6.4,(BL,TE,OL)[i%3]);
        t2=t+TAU/68; leaf(C,500+150*math.cos(t2),500+108*math.sin(t2),t2+math.pi/2+(.9 if i%2 else -.9),25,6.2,(OL,BL,TE)[i%3])
        if i%4==0: bud(C,500+168*math.cos(t),500+124*math.sin(t),9,(PK,SA)[(i//4)%2],DR)
    P=[(500+100*(1+.05*math.cos(12*t))*math.cos(t),500+62*(1+.06*math.cos(12*t))*math.sin(t)) for t in np.linspace(0,TAU,73)]; C.line(P,6.5,(203,164,146)); C.line([(500+(p-500)*.84,500+(q-500)*.80) for p,q in P],2.4,BL)
    for s in (-1,1): disc(C,500+s*34,500,27,25,PK,30,.05,8); disc(C,500+s*34,500,21,19.5,RE,30,.07,8); disc(C,500+s*34,500,8,7.5,DR,14); disc(C,500+s*34,500,3.5,3.5,WH,10)
    for s in (-1,1):
        C.line([(500,40),(500+s*30,14),(500+s*66,8),(500+s*98,-12)],3.4,OL)
        for u,v,a,c in ((24,16,-.9,BL),(46,10,.6,OL),(70,6,-.7,TE),(90,-8,.5,BL)): leaf(C,500+s*u,v,a if s>0 else math.pi-a,30,7,c)
    bud(C,500,30,17,RE,WH,6); bud(C,402,-14,11,SA,DR); bud(C,598,-14,11,SA,DR); leaf(C,500,52,math.pi/2,40,8,OL)
    return np.asarray(C.im.resize((N,N),Image.LANCZOS),dtype=np.float32)/255
def t_persfl():
    a=draw_print(); c=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); g=np.float32([.2126,.7152,.0722]); l=(c@g)[...,None]; c=l+(c-l)*.86; wv=np.sin(U*230*TAU)*np.sin(W*230*TAU); n1=noise(1541,1.5); c=c*(1+.05*wv+.045*n1)[...,None]
    save('persfl',c,.5+.5*wv,.45,.84,mean=None); m=c.reshape(-1,3).mean(0); print('persfl: average 0x%02x%02x%02x'%tuple(int(round(255*(v*12.92 if v<=.0031308 else 1.055*v**(1/2.4)-.055))) for v in m))

def runner(out='src/art/hallrun.webp',W0=2300,H0=416,K=3): # woven runner of the long table: narrow stripes along its length, each with a row of small figures (int 005, 386). 2.76 m by .50 m
    from PIL import ImageFilter
    k=W0*K/2760; im=Image.new('RGB',(W0*K,H0*K),(150,118,78)); d=ImageDraw.Draw(im); CR,OC,RD,BU,DK,GN,BR=(214,196,154),(176,134,72),(134,44,40),(70,92,112),(52,36,32),(96,102,70),(110,72,46)
    A=[(10,DK,None),(26,OC,('f',RD,CR,30)),(5,DK,None),(30,CR,('d',BU,RD,40)),(5,BR,None),(22,RD,('e',CR,OC,26)),(5,DK,None),(34,CR,('f',RD,BU,38)),(5,GN,None),(20,BU,('e',CR,OC,24)),(5,DK,None),(30,OC,('d',RD,BU,36)),(5,DK,None)]; Q=A+[(500-2*sum(a[0] for a in A),CR,('f',BU,RD,66))]+A[::-1]; y=0
    P=lambda pts,c: d.polygon([(a*k,b*k) for a,b in pts],fill=c); E=lambda x,y,r,c: d.ellipse([(x-r)*k,(y-r)*k,(x+r)*k,(y+r)*k],fill=c)
    for w,bg,m in Q:
        P([(0,y),(2760,y),(2760,y+w),(0,y+w)],bg); c=y+w/2; r=w*.40
        if m:
            t,a,b,p=m
            for i in range(int(2760/p)+1):
                x=p*(i+.5)
                if t=='f': [E(x+r*.52*math.cos(q),c+r*.52*math.sin(q),r*.40,(a,b)[i%2]) for q in np.linspace(0,TAU,6)[:-1]]; E(x,c,r*.28,bg); P([(x+p*.36,c-r*.5),(x+p*.5,c),(x+p*.36,c+r*.5),(x+p*.44,c)],GN); P([(x+p*.64,c-r*.5),(x+p*.5,c),(x+p*.64,c+r*.5),(x+p*.56,c)],GN)
                elif t=='d': P([(x-r*1.15,c),(x,c-r),(x+r*1.15,c),(x,c+r)],(a,b)[i%2]); P([(x-r*.62,c),(x,c-r*.55),(x+r*.62,c),(x,c+r*.55)],bg); P([(x-r*.34,c),(x,c-r*.3),(x+r*.34,c),(x,c+r*.3)],(b,a)[i%2]); [P([(x+p/2-2.2,c+s*r*.8-2.2),(x+p/2+2.2,c+s*r*.8-2.2),(x+p/2+2.2,c+s*r*.8+2.2),(x+p/2-2.2,c+s*r*.8+2.2)],GN) for s in (-1,1)]
                else: d.line([((x+u*p)*k,(c+v*r)*k) for u,v in ((-.36,.7),(-.36,-.7),(0,-.7),(0,.7),(.36,.7),(.36,-.7))],fill=(a,b)[i%2],width=round(3.1*k),joint='curve')
        y+=w
    a=np.asarray(im.resize((W0,H0),Image.LANCZOS),dtype=np.float32); g=np.random.RandomState(9); yy,xx=np.mgrid[0:H0,0:W0]; a*=(1+.05*g.normal(0,1,(H0,W0))+.06*np.sin(xx*TAU/4.2)*np.sin(yy*TAU/4.2))[...,None]; l=a@np.float32([.3,.59,.11]); a=l[...,None]+(a-l[...,None])*.85; Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(out,quality=84,method=6)
if __name__=='__main__': runner()

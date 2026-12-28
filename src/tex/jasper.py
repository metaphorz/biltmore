# jasper.py : the blue and white stoneware plaques round the Breakfast Room fire, drawn after photographs 061 and 141: standing and seated draped figures, garlands beside an altar, a chain of rings. usage: jasper.py -> src/art/jasper.webp
# one picture, 1600 pixels per metre: row 1 centre plaque .54 x .18 and garland plaque .42 x .18; row 2 corner figure .11 x .18 and side strip .54 x .11 (lying)
import numpy as np, math
from PIL import Image, ImageDraw
from scipy import ndimage as nd
K=1600; Q=3; TAU=2*math.pi
def bez(p0,p1,p2,p3,n=18): return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d for a,b,c,d in zip(p0,p1,p2,p3)) for t in np.linspace(0,1,n+1)]
class R: # relief in millimetres; every shape has a rounded edge and its own height
    def __init__(s,w,h): s.w,s.h=w,h; s.n=(round(h*K/1000)*Q,round(w*K/1000)*Q); s.z=np.zeros(s.n,np.float32)
    def _put(s,f,h,r,tex=None):
        im=Image.new('L',(s.n[1],s.n[0]),0); f(ImageDraw.Draw(im)); m=np.asarray(im)>127
        if not m.any(): return
        d=nd.distance_transform_edt(m)/(r*K/1000*Q); e=np.clip(d,0,1); e=np.sqrt(np.maximum(0,1-(1-e)**2)); z=h*e
        if tex is not None: z=z*(1+tex)
        s.z=np.where(m,np.maximum(s.z*.999,z),s.z) if h>0 else np.where(m,np.maximum(0,s.z+h*e),s.z)
    def P(s,p): return [(x*K/1000*Q,(s.h-y)*K/1000*Q) for x,y in p]
    def poly(s,p,h=1,r=4,tex=None): s._put(lambda d:d.polygon(s.P(p),fill=255),h,r,tex)
    def oval(s,x,y,a,b=None,h=1,r=4):
        b=b or a; (x0,y0),(x1,y1)=s.P([(x-a,y+b),(x+a,y-b)]); s._put(lambda d:d.ellipse([x0,y0,x1,y1],fill=255),h,r)
    def line(s,p,w0,w1=None,h=1,r=None):
        w1=w0 if w1 is None else w1; q=s.P(p); n=len(q)
        def f(d):
            for i in range(n-1):
                for k in range(8): t=(i+k/8)/(n-1); a,b=q[i],q[i+1]; x=a[0]+(b[0]-a[0])*k/8; y=a[1]+(b[1]-a[1])*k/8; w=(w0+(w1-w0)*t)/2*K/1000*Q; d.ellipse([x-w,y-w,x+w,y+w],fill=255)
        s._put(f,h,r or max(w0,w1)/2)
    def folds(s,x0,x1,y0,y1,lean,n,deep=.35): # hanging cloth: upright folds that open downwards
        yy,xx=np.mgrid[0:s.n[0],0:s.n[1]]; X=xx/(K/1000*Q); Y=s.h-yy/(K/1000*Q); v=np.clip((y1-Y)/(y1-y0),0,1); c=(x0+x1)/2+lean*v; u=(X-c)/((x1-x0)/2*(.55+.45*v)); return deep*np.sin(u*n*math.pi+1.4*np.sin(v*2.2+u))*(.35+.65*v)
def robe(r,x,y,h,m=1,lean=0,arm=0,sit=0,veil=0): # draped figure on foot, or seated; h height; m looks right (1) or left (-1)
    X=lambda a:x+m*a*h; Y=lambda b:y+b*h; q=lambda L:[(X(a),Y(b)) for a,b in L]
    if sit:
        body=q([(-.16,.02),(-.20,.30),(-.13,.42),(-.10,.62),(-.03,.72),(.06,.72),(.09,.60),(.10,.46),(.30,.44),(.36,.36),(.34,.10),(.40,.02)]); r.poly(q([(-.24,.0),(-.24,.34),(.12,.34),(.12,.0)]),1.0,3); r.poly(body,2.2,7,r.folds(X(-.2),X(.4),Y(0),Y(.75),m*.1*h,5)); hx,hy=.03,.86
        r.line(q([(.03,.66),(.16,.56),(.30,.60)]),.055*h,.04*h,2.8); r.line(q([(-.02,.66),(-.12,.52),(-.05,.44)]),.055*h,.04*h,2.6)
    else:
        body=q([(-.15,.0),(-.12,.25),(-.10,.45),(-.085,.60),(-.10,.76),(-.05,.82),(.05,.82),(.095,.76),(.075,.60),(.10,.42),(.13,.20),(.18,.0)]); r.poly([(a+lean*h*(b-y)/h,b) for a,b in body],2.2,6,r.folds(X(-.15),X(.18),Y(0),Y(.62),m*.03*h,4)); hx,hy=.02+lean*m,.90
        r.poly(q([(-.10,.62),(-.085,.45),(.02,.40),(.12,.46),(.085,.63)]),2.6,4,r.folds(X(-.1),X(.12),Y(.4),Y(.63),0,3,.2)); A={0:[(.06,.76),(.16,.62),(.24,.70)],1:[(.06,.77),(.20,.82),(.28,.95)],2:[(.06,.76),(.12,.60),(.02,.50)],3:[(.06,.76),(.20,.72),(.33,.72)]}[arm]; r.line(q(A),.05*h,.032*h,2.9); r.line(q([(-.07,.76),(-.15,.62),(-.12,.48)]),.05*h,.034*h,2.5)
        for f in (-.05,.09): r.oval(X(f),Y(.0),.035*h,.014*h,1.6,2)
    r.line(q([(hx-.005,hy-.12),(hx,hy-.03)]),.045*h,.04*h,2.2); r.oval(X(hx),Y(hy),.042*h,.055*h,2.9,3.4); r.oval(X(hx-.03),Y(hy+.018),.045*h,.047*h,2.6,3.5); r.oval(X(hx-.075),Y(hy+.005),.022*h,.022*h,2.4,2.5)
    if veil: r.poly(q([(hx-.03,hy+.07),(hx-.13,hy-.05),(-.20,.52),(-.15,.45),(-.08,.72)]),1.9,3)
def leaf(r,x,y,a,l,w,h=1.6): c,s=math.cos(a),math.sin(a); L=[(0,0),(.3,.8),(.6,1),(.85,.55),(1,0),(.85,-.55),(.6,-1),(.3,-.8)]; r.poly([(x+c*u*l-s*v*w,y+s*u*l+c*v*w) for u,v in L],h,w*.9)
def garland(r,x0,x1,y,drop,n=26):
    for i in range(n+1):
        t=i/n; x=x0+(x1-x0)*t; b=y-drop*4*t*(1-t); a=math.atan2(-drop*4*(1-2*t),(x1-x0)); k=.55+.9*math.sin(math.pi*t); [leaf(r,x,b,a+s*(.9 if i%2 else .55),7*k+3,2.2*k+.6) for s in (1,-1)]; r.oval(x,b,2.0*k+.5,None,2.4,2)
        if i%4==2: r.oval(x+1.5,b-1.5*k,3.0*k,None,3.0,2.8)
def bow(r,x,y,k=1):
    for s in (1,-1): r.line(bez((x,y),(x+s*9*k,y+11*k),(x+s*17*k,y+5*k),(x+s*2*k,y)),2.6*k,2.2*k,1.7); r.line(bez((x,y),(x+s*4*k,y-8*k),(x+s*13*k,y-6*k),(x+s*11*k,y-18*k)),2.6*k,1.6*k,1.5)
    r.oval(x,y,2.6*k,None,2.6,2.4)
def centre():
    r=R(540,180); r.poly([(14,16),(526,16),(526,21),(14,21)],1.1,1.5)
    for a in ((44,1,0,0,0),(92,1,0,1,0),(152,-1,0,0,1),(214,1,0,3,0),(272,1,0,2,1),(330,-1,0,3,0),(392,1,0,0,1),(446,-1,0,1,0),(498,-1,0,2,0)): robe(r,a[0],21,(134 if not a[4] else 122)+(a[0]*7)%9,a[1],0,a[3],a[4],a[0] in (44,272,498))
    r.poly([(296,21),(296,58),(291,62),(316,62),(311,58),(311,21)],1.6,3); r.oval(303,68,9,6,2.2,4); return r
def garlands():
    r=R(420,180); r.poly([(160,30),(166,96),(150,112),(156,126),(264,126),(270,112),(254,96),(260,30)],2.0,6); r.oval(210,124,50,9,2.6,5); r.poly([(150,22),(270,22),(262,32),(158,32)],1.8,3); r.poly([(172,40),(178,92),(242,92),(248,40)],-1.0,2)
    for k in range(-2,3): r.line(bez((210,46),(210+k*8,60),(210+k*16,70),(210+k*13,86)),5,2,1.8)
    for s in (1,-1): X=lambda a:210+s*a; r.line(bez((X(56),112),(X(74),118),(X(76),92),(X(62),92)),5,3,1.8); garland(r,X(70),X(168),140,46); bow(r,X(172),146); garland(r,X(172),X(172)+s*1,120,0,1); [leaf(r,X(172),124-13*i,-math.pi/2+(.6 if i%2 else -.6),13,4) for i in range(7)]; [r.oval(X(172),118-13*i,3.4,None,2.6,3) for i in range(7)]; robe(r,X(112),22,58,-s,0,3,0); [leaf(r,X(96+9*i),26,math.pi/2+(i-3)*.22,16,4.4) for i in range(7)]
    return r
def corner(): r=R(110,180); r.poly([(12,16),(98,16),(98,21),(12,21)],1.1,1.5); robe(r,46,21,140,1,0,0,1,1); robe(r,82,21,112,-1,0,3,0); return r
def side():
    r=R(540,110)
    for i in range(5):
        x=54+108*i; r.oval(x,55,45,None,1.8,3); r.oval(x,55,38,None,-1.8,2.5); r.oval(x,55,30,None,1.2,2); r.oval(x,55,26,None,-1.2,2)
        for k in range(8): a=k*TAU/8; leaf(r,x+5*math.cos(a),55+5*math.sin(a),a,17,5,2.0); 
        r.oval(x,55,5.5,None,3,4)
        for s in (1,-1): r.oval(x+54,55+s*32,6,None,1.8,4); leaf(r,x+54,55+s*24,-s*math.pi/2,14,4,1.6); leaf(r,x+54,55+s*36,s*math.pi/2,12,4,1.6)
        r.oval(x+54,55,5,None,2.4,4) if i<4 else None
    return r
def shade(r,seed):
    z=nd.gaussian_filter(r.z,Q*.55); gx=nd.sobel(z,1); gy=nd.sobel(z,0); lg=np.clip(1+(gx*.55+gy*.85)*.42,.42,1.35); m=np.clip(z/.55,0,1); ao=1-.35*np.clip(nd.gaussian_filter(z,Q*3.2)-z,0,1.6)/1.6; rng=np.random.default_rng(seed); n=nd.gaussian_filter(rng.normal(size=z.shape),Q*1.2); n/=n.std()
    g=np.array([0x3b,0x52,0x76])/255; w=np.array([0xf1,0xee,0xe4])/255; thin=np.clip(z/2.2,0,1); c=g*(1-m[...,None])+(w*(.80+.20*thin[...,None]))*m[...,None]; c=c*(np.where(m>.05,lg,1)*ao*(1+.018*n))[...,None]; im=Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)); return im.resize((z.shape[1]//Q,z.shape[0]//Q),Image.LANCZOS)
A,B,C,D=[shade(f(),i) for i,f in enumerate((centre,garlands,corner,side))]; W=A.width+B.width+8; H=A.height+max(C.height,D.height)+8; I=Image.new('RGB',(W,H),(0x3b,0x52,0x76)); I.paste(A,(0,0)); I.paste(B,(A.width+8,0)); I.paste(C,(0,A.height+8)); I.paste(D,(C.width+8,A.height+8)); I.save('src/art/jasper.webp',quality=90); print(I.size,[x.size for x in (A,B,C,D)])

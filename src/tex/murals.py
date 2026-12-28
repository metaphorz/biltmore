# murals.py : the Halloween Room murals, painted with code after the subjects of the 1925 originals. usage: murals.py [name...]
import numpy as np, math, sys, json, os
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
PX=int(os.environ.get('MUPX',150)); Q=2; HT=4.1; Z=PX/150; OUT=os.environ.get('MUOUT','src/art') # for the film: more points to the metre (tools/film/art.py)
Y=(224,186,36); LY=(238,212,92); PY=(232,216,150); G=(104,124,44); DG=(52,74,36); LG=(150,160,66); B=(60,74,158); LB=(128,144,196); W=(216,210,198); K=(26,23,25); R=(140,40,30); O=(202,108,40); BR=(98,64,42); GR=(118,116,126); PK=(206,176,160); SK=(222,186,156)
rs=np.random.default_rng(7)
class C:
    def __init__(s,w,bg): s.w=w; s.im=Image.new('RGB',(int(w*PX*Q),int(HT*PX*Q)),bg); s.d=ImageDraw.Draw(s.im)
    def p(s,q): return [(x*PX*Q,(HT-y)*PX*Q) for x,y in q]
    def poly(s,q,c,ink=None,iw=.022,wob=.012):
        q=[(x+rs.normal(0,wob),y+rs.normal(0,wob)) for x,y in q]; s.d.polygon(s.p(q),fill=c)
        if ink: s.line(q+[q[0]],ink,iw)
    def line(s,q,c=K,w=.022):
        P=s.p(q); r=max(1,w*PX*Q/2)
        for i in range(len(P)-1):
            a,b=P[i],P[i+1]; n=max(1,int(math.hypot(b[0]-a[0],b[1]-a[1])/(r*.7))); f=1+.35*math.sin(i*2.1)
            for k in range(n+1): x=a[0]+(b[0]-a[0])*k/n; y=a[1]+(b[1]-a[1])*k/n; s.d.ellipse([x-r*f,y-r*f,x+r*f,y+r*f],fill=c)
    def disc(s,x,y,r,c,ry=None,ink=None): ry=ry or r; q=[(x+r*math.cos(a),y+ry*math.sin(a)) for a in np.linspace(0,2*math.pi,40,endpoint=False)]; s.poly(q,c,ink,wob=.004)
    def rect(s,x0,y0,x1,y1,c,ink=None): s.poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],c,ink)
    def band(s,ys,c): # filled area under a wavy line
        n=len(ys); s.poly([(s.w*i/(n-1),y) for i,y in enumerate(ys)]+[(s.w+.1,-.1),(-.1,-.1)],c)
    def daub(s,x,y,rx,ry,c,n,l=.12,w=.03,ang=None): # leafy brush strokes in an ellipse
        for _ in range(n):
            a=rs.uniform(0,2*math.pi); k=math.sqrt(rs.uniform(0,1)); px=x+rx*k*math.cos(a); py=y+ry*k*math.sin(a); t=rs.uniform(0,2*math.pi) if ang is None else ang+rs.normal(0,.35); cc=tuple(int(max(0,min(255,v+rs.normal(0,14)))) for v in c); s.line([(px,py),(px+l*math.cos(t),py+l*math.sin(t))],cc,w*rs.uniform(.6,1.3))
    def hatch(s,x0,y0,x1,y1,c,n,w=.03,sl=.1):
        for _ in range(n): x=rs.uniform(x0,x1); y=rs.uniform(y0,y1); l=rs.uniform(.2,.7); s.line([(x,y),(x+l,y+rs.normal(0,sl))],tuple(int(max(0,min(255,v+rs.normal(0,12)))) for v in c),w)
def pine(c,x,y0,h,w,col=DG):
    c.rect(x-.07,y0-.3,x+.07,y0+.4,BR)
    for i in range(16):
        t=i/16; y=y0+h*t; r=w*(1-t)**.85+.05; c.poly([(x-r,y-.05),(x-r*.6,y+h*.02),(x-r*.25,y+h*.12),(x+r*.25,y+h*.12),(x+r*.6,y+h*.02),(x+r,y-.05),(x,y+.02)],col)
        for s in (-1,1): c.daub(x+s*r*.55,y+.03,r*.5,.08,tuple(int(v*rs.uniform(.8,1.5)) for v in col),14,.16,.022,-math.pi/2+s*1.0)
def tree(c,x,y0,h,col=(58,56,62),leaf=None,seed=1):
    r=np.random.default_rng(seed)
    def br(x,y,a,l,w,d):
        x1=x+l*math.cos(a); y1=y+l*math.sin(a); c.poly([(x-w*math.sin(a),y+w*math.cos(a)),(x+w*math.sin(a),y-w*math.cos(a)),(x1+w*.62*math.sin(a),y1-w*.62*math.cos(a)),(x1-w*.62*math.sin(a),y1+w*.62*math.cos(a))],col,wob=.002)
        if d==0:
            if leaf: c.daub(x1,y1,.34,.24,leaf[int(r.integers(len(leaf)))],26,.13,.035)
            return
        for k in range(2+(r.random()<.5)): br(x1,y1,a+(k-.6)*r.uniform(.45,.8)+r.normal(0,.12),l*r.uniform(.62,.8),w*.62,d-1)
    c.poly([(x-.26,y0-.1),(x+.26,y0-.1),(x+.13,y0+.4),(x-.13,y0+.4)],col); br(x,y0+.2,math.pi/2+.08,h*.36,.14,4)
    c.hatch(x-.12,y0,x-.02,y0+h*.4,(92,90,98),14,.012,.2)
def cat(c,x,y,k=1,m=1):
    P=lambda q:[(x+m*a*k,y+b*k) for a,b in q]
    c.poly(P([(-.3,.0),(-.27,.0),(-.24,.16),(-.1,.2),(.02,.14),(.06,.0),(.1,.0),(.1,.18),(.2,.24),(.26,.22),(.3,.27),(.29,.36),(.25,.4),(.24,.35),(.18,.35),(.17,.4),(.12,.33),(.02,.34),(-.1,.42),(-.22,.34),(-.28,.24)]),K); c.line(P([(-.27,.3),(-.38,.42),(-.34,.6),(-.4,.72)]),K,.035*k); c.disc(x+m*.24*k,y+.31*k,.012*k,Y)
def bat(c,x,y,k=1,a=0):
    P=lambda q:[(x+(u*math.cos(a)-v*math.sin(a))*k,y+(u*math.sin(a)+v*math.cos(a))*k) for u,v in q]
    for s in (-1,1): c.poly(P([(0,.06),(s*.12,.14),(s*.3,.26),(s*.55,.2),(s*.72,.0),(s*.55,.03),(s*.45,-.08),(s*.33,.0),(s*.22,-.12),(s*.12,-.04),(0,-.12)]),K,(52,58,120),.012,.004)
    c.disc(x,y,.075*k,K,.13*k); c.disc(*P([(0,.15)])[0],.06*k,K); [c.poly(P([(s*.02,.18),(s*.06,.27),(s*.065,.16)]),K,wob=0) for s in (-1,1)]; [c.disc(*P([(s*.022,.155)])[0],.011*k,Y) for s in (-1,1)]
def lattice(c,x0,y0,x1,y1,bg,ink,n=4,m=5,dia=False):
    c.rect(x0,y0,x1,y1,bg,ink)
    if dia:
        for i in range(-m,n+1):
            a=(x1-x0)/n; q=[(x0+i*a+t*(y1-y0)*.6,y0+t*(y1-y0)) for t in np.linspace(0,1,24)]; q2=[(x1-(u-x0),v) for u,v in q]; [c.line([u for u in z if x0<=u[0]<=x1],ink,.012) for z in (q,q2) if len([u for u in z if x0<=u[0]<=x1])>1]
    else:
        for i in range(1,n): c.line([(x0+(x1-x0)*i/n,y0),(x0+(x1-x0)*i/n,y1)],ink,.014)
        for i in range(1,m): c.line([(x0,y0+(y1-y0)*i/m),(x1,y0+(y1-y0)*i/m)],ink,.014)
def fig(c,x,y,h,o): # standing figure. o: skirt/coat colours, hair, hat, arms
    k=h; P=lambda q:[(x+u*k,y+v*k) for u,v in q]; sk=o.get('skin',SK); top=o['top']; low=o['low']
    if o.get('legs'):
        for s in (-1,1): c.poly(P([(s*.03,.0),(s*.13,.0),(s*.11,.08),(s*.115,.46),(s*.0,.46)]),low,K,.012,.002); c.poly(P([(s*.03,.0),(s*.17,.0),(s*.13,.08),(s*.04,.08)]),K,wob=.002)
    else: c.poly(P([(-.2,.02),(-.1,.0),(.1,.0),(.21,.02),(.13,.35),(.08,.58),(-.08,.58),(-.13,.35)]),low,K,.014,.003); [c.line(P([(u*.4,.55),(u,.04)]),K,.008) for u in (-.12,-.05,.04,.11)]
    if o.get('apron'): c.poly(P([(-.08,.08),(.08,.08),(.055,.56),(-.055,.56)]),o['apron'],K,.01,.002)
    c.poly(P([(-.09,.5),(.09,.5),(.12,.74),(.05,.8),(-.05,.8),(-.12,.74)]),top,K,.014,.002)
    for s in (-1,1): e=o.get('arm',(.16,.5)); c.line(P([(s*.11,.74),(s*.17,.62),(s*e[0],e[1])]),top,.075*k); c.disc(*P([(s*e[0],e[1])])[0],.028*k,sk)
    if o.get('straps'): c.line(P([(-.09,.76),(.09,.52)]),W,.028*k); c.line(P([(.09,.76),(-.09,.52)]),W,.028*k); c.disc(*P([(0,.64)])[0],.014*k,Y)
    c.rect(x-.025*k,y+.78*k,x+.025*k,y+.84*k,sk); c.disc(x,y+.89*k,.058*k,sk,.07*k,K); hr=o.get('hair',K)
    if not o.get('cap'): c.poly(P([(-.075,.84),(-.075,.94),(-.03,.98),(.03,.98),(.075,.94),(.075,.84),(.055,.9),(.03,.945),(-.03,.945),(-.055,.9)]),hr,wob=.002)
    if o.get('beard'): c.poly(P([(-.055,.88),(.055,.88),(.05,.8),(0,.76),(-.05,.8)]),hr,wob=.002)
    for s in (-1,1): c.disc(*P([(s*.022,.905)])[0],.007*k,K)
    c.line(P([(-.02,.865),(.02,.865)]),R,.01*k); h2=o.get('hat')
    if h2=='shako': c.poly(P([(-.07,.94),(.07,.94),(.085,1.12),(-.085,1.12)]),K,wob=.002); c.disc(*P([(0,1.02)])[0],.018*k,Y); c.line(P([(0,1.12),(0,1.2)]),R,.03*k)
    if h2=='bicorne': c.poly(P([(-.17,.93),(.17,.93),(.12,1.02),(0,1.08),(-.12,1.02)]),K,wob=.002); c.disc(*P([(0,.99)])[0],.03*k,W)
    if h2=='witch': c.poly(P([(-.13,.94),(.13,.94),(.05,.98),(.02,1.24),(-.05,.98)]),K,wob=.002)
def dormer(c,x,y,w,h,body,trim,sh): # gabled window house front
    c.rect(x-w/2,y,x+w/2,y+h,body,K); c.poly([(x-w*.64,y+h-.04),(x+w*.64,y+h-.04),(x,y+h+w*.62)],body,K); c.line([(x-w*.66,y+h-.06),(x,y+h+w*.66),(x+w*.66,y+h-.06)],sh,.06)
    for s in (-1,1): c.disc(x+s*w*.2,y+h+w*.16,.07,sh,ink=K)
    c.disc(x,y+h+w*.3,.07,sh,ink=K); c.rect(x-w*.4,y+.12,x+w*.4,y+h-.12,K,trim)
def houses(w=5.5):
    c=C(w,(116,116,136)); c.hatch(0,2.2,w,4.1,(140,140,170),160,.05); c.disc(2.35,3.12,.62,Y); c.disc(2.3,3.16,.5,LY); c.daub(.7,3.75,1.1,.45,(168,160,40),240,.2,.05,.6); c.daub(4.4,3.7,1.3,.5,(176,164,48),320,.2,.05,-.4)
    c.poly([(3.4,1.4),(4.2,2.1),(4.7,1.75),(5.6,2.2),(5.6,0),(3.4,0)],B); c.poly([(3.4,1.25),(4.4,1.65),(5.6,1.5),(5.6,0),(3.4,0)],G); c.hatch(3.6,.2,5.2,1.4,LG,120,.035); c.rect(0,0,3.75,1.75,(206,168,58)); c.hatch(0,.1,3.4,1.7,(222,190,96),150,.05,.02); c.rect(0,1.68,3.75,1.82,(150,128,60),K)
    dormer(c,.95,1.85,1.35,1.0,(214,178,44),LY,DG); dormer(c,2.95,1.85,1.35,1.0,(200,196,182),LY,DG)
    c.poly([(1.42,1.98),(1.42,2.72),(1.68,2.66),(1.68,1.9)],LY,K); [c.line([(1.42,v),(1.68,v-.05)],K,.014) for v in (2.2,2.42,2.6)]; c.poly([(.48,1.98),(.48,2.72),(.22,2.66),(.22,1.9)],LY,K)
    c.poly([(.62,2.0),(1.16,2.0),(1.1,2.3),(.9,2.42),(.68,2.3)],B,K); c.disc(.86,2.5,.11,SK,.13,K); c.daub(.8,2.58,.14,.1,K,40,.12,.03); c.line([(.98,2.24),(1.22,2.46)],SK,.05); c.disc(1.14,2.22,.13,O,.1,K); c.line([(1.2,2.28),(1.4,2.6)],BR,.035)
    c.poly([(2.62,2.0),(3.2,2.0),(3.12,2.32),(2.92,2.42),(2.7,2.32)],W,K); c.disc(2.9,2.5,.1,SK,.12,K); c.poly([(2.72,2.56),(3.08,2.56),(3.02,2.7),(2.78,2.7)],BR,K); c.disc(2.56,2.1,.1,DG); c.disc(3.3,2.12,.12,DG)
    lattice(c,.35,.35,1.3,1.25,(196,176,96),K,5,4); c.poly([(1.75,.05),(2.4,.05),(2.4,1.0),(2.3,1.24),(2.08,1.34),(1.86,1.24),(1.75,1.0)],DG,K); c.line([(2.08,.05),(2.08,1.3)],K,.014); lattice(c,2.72,.35,3.5,1.25,(196,176,96),K,4,4)
    cat(c,2.0,2.42 if False else 1.86,1.0,1); tree(c,4.5,.9,3.4,leaf=[(176,164,48),(120,130,50),(196,176,60)],seed=4); return c
def hills(w=5.4):
    c=C(w,LY); [c.line([(3.6,2.9),(3.6+3*math.cos(a),2.9+3*math.sin(a))],Y,.07) for a in np.linspace(0,math.pi,15)]; c.disc(3.6,2.9,.5,(246,224,120),ink=O); c.hatch(0,2.6,w,4.1,(226,200,80),110,.05)
    c.band([2.2,2.7,2.3,2.9,2.4,2.7,2.2],B); c.band([1.9,2.2,2.0,2.3,2.0,2.2,2.0],LB); c.band([1.5,1.7,1.9,1.6,1.5,1.7,1.8],G); c.hatch(0,.3,w,1.6,LG,240,.035); c.poly([(1.4,-.1),(2.5,-.1),(2.4,.7),(3.1,1.1),(2.9,1.5),(2.7,1.1),(1.9,.75)],PY)
    for x,y,k in ((.5,1.5,1.0),(1.0,1.55,.8),(4.8,1.6,1.1),(4.3,1.65,.7)): pine(c,x,y,k*1.2,k*.36)
    c.rect(3.3,1.35,3.95,1.75,W,K); c.poly([(3.22,1.72),(4.03,1.72),(3.62,2.1)],R,K); [c.line([(.2+i*.36,.4),(.2+i*.36,.8)],K,.03) for i in range(4)]; c.line([(.1,.68),(1.4,.68)],K,.022); c.line([(.1,.52),(1.4,.52)],K,.022); [c.line([(x-.12,y+.06),(x,y),(x+.12,y+.07)],K,.018) for x,y in ((1.3,3.3),(1.8,3.5),(2.2,3.2),(1.6,3.0))]; return c
def palace(w=5.4):
    c=C(w,(58,44,54)); c.hatch(0,3.0,w,4.1,(70,60,90),100,.05); c.rect(0,1.35,w,3.05,PK); c.hatch(0,1.4,w,3.0,(184,150,138),200,.03,.01)
    for x,r,t in ((.75,.55,3.0),(2.1,.62,3.12),(3.5,.72,2.9),(4.85,.5,3.05)):
        c.rect(x-r,1.3,x+r,t,(214,190,176),K); c.poly([(x-r,t+.02)]+[(x-r*math.cos(a),t+r*.95*math.sin(a)) for a in np.linspace(.05,math.pi-.05,22)]+[(x+r,t+.02)],B,K); c.hatch(x-r*.6,t+.1,x+r*.1,t+r*.7,(96,108,190),18,.04); [c.rect(x-r+i*2*r/8,t-.1,x-r+(i+.55)*2*r/8,t,W,K) for i in range(8)]
    for x,y,h in ((.45,2.1,.5),(1.05,2.1,.5),(1.85,2.2,.5),(2.35,2.2,.5),(3.2,2.05,.42),(3.8,2.05,.42),(4.85,2.15,.5)): c.rect(x-.1,y,x+.1,y+h,Y,K); lattice(c,x-.1,y,x+.1,y+h,LY,K,2,4,True)
    for x in (1.55,2.15,2.75): c.poly([(x-.22,1.3)]+[(x-.22,1.85)]+[(x-.22*math.cos(a),1.85+.24*math.sin(a)) for a in np.linspace(0,math.pi,12)]+[(x+.22,1.3)],LY,K); lattice(c,x-.2,1.32,x+.2,1.86,LY,K,4,5,True)
    c.band([1.35,1.3,1.38,1.3,1.4,1.32],(186,170,40)); c.hatch(0,.1,w,1.2,LG,200,.05); c.hatch(0,.1,w,1.1,G,120,.05)
    for x,h in ((.35,1.5),(1.15,1.7),(3.15,2.0),(4.25,1.7),(5.1,1.45)):
        c.line([(x,0),(x+.04,h*.5),(x-.02,h)],BR,.09)
        for a in np.linspace(-.35,math.pi+.35,9): q=[(x-.02+t*.62*math.cos(a),h+t*.62*math.sin(a)-.42*t*t) for t in np.linspace(0,1,8)]; c.line(q,DG,.05); [c.line([p,(p[0]+.05*math.cos(a-1.2),p[1]-.13)],(78,104,50),.02) for p in q[2:]]
    return c
def soldiers(w=5.2):
    c=C(w,(190,190,204)); c.hatch(0,2.6,w,4.1,LB,130,.05); c.hatch(0,2.7,w,4.1,W,80,.06); c.poly([(1.5,3.45),(2.2,3.75),(2.55,3.55),(2.9,3.76),(3.65,3.5),(3.2,3.42),(2.95,3.3),(2.75,3.14),(2.62,3.2),(2.4,3.12),(2.25,3.3)],Y,K); [c.line([(2.0+i*.12,3.62-abs(i-5)*.01),(2.1+i*.09,3.36)],K,.012) for i in range(11)]; c.disc(2.58,3.62,.08,W,ink=K); c.poly([(2.62,3.62),(2.74,3.58),(2.63,3.57)],O)
    c.band([2.35,2.4,2.38,2.42,2.36],G); c.hatch(0,1.9,w,2.35,DG,70,.04)
    for x0,x1,h in ((.35,1.6,.36),(1.6,3.5,.5),(3.5,4.85,.36)): c.rect(x0,2.3,x1,2.3+h,(232,228,220),K); [c.rect(x,2.38,x+.07,2.54,(120,120,136),K) for x in np.arange(x0+.1,x1-.1,.18)]
    c.poly([(2.15,2.78),(2.95,2.78),(2.55,3.02)],(232,228,220),K); [c.rect(x,2.3,x+.05,2.78,W,K) for x in np.linspace(2.18,2.86,5)]; [pine(c,x,2.3,.7,.2) for x in (.16,5.02)]
    c.poly([(1.4,2.25),(3.7,2.25),(5.4,1.0),(5.4,-.1),(-.1,-.1),(-.1,1.0)],Y); c.hatch(.2,.2,4.9,1.7,LY,170,.05); c.band([.24,.2,.26,.2,.24],G)
    for i,x in enumerate((.55,1.35,2.6,3.85,4.65)): fig(c,x,.22,1.32 if i!=2 else 1.4,dict(top=B,low=W,legs=1,straps=i!=2,hat='bicorne' if i==2 else 'shako',cap=1,arm=(.13,.46)))
    c.line([(.35,.6),(.35,1.9)],K,.03); c.line([(4.86,.6),(4.86,1.9)],K,.03); return c
def pines(w=5.1):
    c=C(w,Y); c.hatch(0,.6,w,4.1,LY,260,.06); c.hatch(0,1.0,w,4.1,(206,164,30),120,.05); pine(c,1.05,.55,3.4,1.0); pine(c,4.4,.6,3.3,.95); pine(c,.1,.4,2.3,.6,(74,92,44))
    c.poly([(.55,.2),(2.7,2.85),(4.75,.2)],(208,198,188),(120,110,110)); c.hatch(1.5,.3,3.6,1.8,W,120,.04,.02); c.rect(2.5,2.6,2.78,3.35,(120,60,40),K); c.rect(2.44,3.32,2.84,3.42,(140,72,46),K); [c.line([(2.64+.07*math.sin(t*5+k),3.45+t*.55) for t in np.linspace(0,1,9)],LB,.03) for k in (0,1.5,3)]
    def bay(x,y,k): lattice(c,x-.2*k,y,x+.2*k,y+.46*k,LY,DG,4,5); c.poly([(x-.27*k,y+.45*k),(x+.27*k,y+.45*k),(x+.1*k,y+.62*k),(x,y+.82*k),(x-.1*k,y+.62*k)],(110,122,60),DG); c.poly([(x-.24*k,y),(x+.24*k,y),(x+.08*k,y-.14*k),(x,y-.26*k),(x-.08*k,y-.14*k)],(110,122,60),DG)
    bay(2.7,1.55,1.0); bay(1.95,.92,.95); bay(3.45,.92,.95); c.rect(2.42,.2,3.0,1.18,(118,134,60),Y); [c.line([(2.42+i*.145,.22),(2.42+i*.145,1.16)],DG,.012) for i in range(1,4)]; c.disc(2.9,.68,.02,K); c.band([.2,.22,.18,.2,.2],(120,110,96)); [c.line([(x,y),(x+.05,y-.2)],B,.03) for x,y in ((2.1,2.1),(2.2,2.25),(3.2,2.2),(3.05,2.38),(2.35,2.42))]; return c
def sunbat(w=2.4):
    c=C(w,B); c.hatch(0,1.4,w,4.1,LB,170,.06); c.hatch(0,2.2,w,4.1,W,60,.05); q=[(1.35+(.62 if i%2 else .84)*math.cos(a),3.0+(.62 if i%2 else .84)*math.sin(a)) for i,a in enumerate(np.linspace(0,2*math.pi,44,endpoint=False))]; c.poly(q,Y,O); c.disc(1.35,3.0,.55,LY,ink=O); [c.disc(1.35+s*.2,3.1,.06,K) for s in (-1,1)]; c.line([(1.35,3.06),(1.3,2.9),(1.38,2.88)],O,.025); c.line([(1.15,2.78),(1.28,2.7),(1.45,2.7),(1.57,2.8)],R,.03)
    c.band([1.5,1.35,1.55,1.4],G); c.hatch(0,.3,w,1.4,LG,90,.05); c.disc(1.3,.6,.62,Y,.8); c.hatch(.9,.2,1.5,1.0,LY,30,.05); bat(c,.62,2.25,.95,.25); bat(c,1.7,1.75,.6,-.2); return c
def witch(w=8.2):
    c=C(w,LY); [c.disc(3.4,1.7,r,(int(224+8*(i%2)),int(186+14*i),40+18*i)) for i,r in enumerate((3.1,2.75,2.4,2.05,1.7))]; c.hatch(0,2.0,w,4.1,(236,206,84),200,.06); c.disc(6.6,3.05,.6,(244,232,170),ink=(180,160,90))
    c.band([1.5,1.7,1.5,1.6,1.9,1.6,1.8,1.6],G); c.band([1.0,1.15,1.05,1.1,1.2,1.0,1.15,1.0],LB); c.hatch(0,.45,w,1.0,B,150,.03,.02); c.hatch(0,.5,w,1.05,W,70,.02,.02); c.band([.5,.42,.55,.5,.4,.52,.45,.5],DG); c.hatch(0,.05,w,.45,LG,120,.035)
    tree(c,1.5,.4,4.0,(64,74,56),None,3); tree(c,4.9,.45,3.6,(70,80,58),None,8); pine(c,7.75,.5,3.2,.6); pine(c,.15,.5,2.6,.5); [bat(c,x,y,k,a) for x,y,k,a in ((3.3,3.3,.7,.2),(2.6,2.7,.5,-.2),(4.1,2.75,.45,.3),(5.6,3.5,.55,-.1))]
    x,y=6.45,2.75; c.line([(x-.95,y-.25),(x+.8,y+.18)],BR,.05); c.daub(x-1.1,y-.29,.24,.12,O,40,.22,.03,math.pi+.2); c.poly([(x-.35,y-.05),(x+.2,y+.08),(x+.16,y+.5),(x-.02,y+.56),(x-.5,y+.34)],K); c.poly([(x+.05,y+.0),(x+.3,y-.35),(x+.4,y-.33),(x+.22,y+.08)],K); c.disc(x+.13,y+.66,.1,(196,180,110),.12,K); c.poly([(x-.12,y+.7),(x+.36,y+.74),(x+.16,y+.82),(x-.02,y+1.16),(x+.02,y+.8)],K); c.line([(x+.1,y+.4),(x+.42,y+.13)],K,.06); c.poly([(x-.1,y+.54),(x-.75,y+.55),(x-.5,y+.3)],K); return c
def lady(w=3.3):
    c=C(w,Y); c.hatch(0,.5,w,4.1,LY,170,.06); c.poly([(-.1,1.2),(.3,1.5),(.7,1.1),(.7,0),(-.1,0)],(110,126,130)); c.band([.62,.5,.4,.3,.35],(70,112,92)); c.hatch(0,.1,1.4,.5,DG,40,.04)
    fig(c,.62,.35,1.75,dict(top=W,low=(86,108,130),apron=LY,arm=(.07,.6)))
    for x,y in ((.2,2.1),(1.2,2.0),(1.1,1.5)): c.line([(x,y),(x+.06,y-.9)],DG,.025); c.poly([(x-.1,y+.05),(x-.12,y+.28),(x-.04,y+.16),(x,y+.3),(x+.04,y+.16),(x+.12,y+.28),(x+.1,y+.05),(x,y-.04)],(208,120,60),R)
    for x,y in ((2.85,1.9),(3.1,1.2)): c.line([(x,y),(x-.03,.2)],DG,.035); [c.poly([(x,y),(x+s*.1,y+.12),(x+s*.2,y+.02),(x+s*.13,y-.14)],(150,120,170) if x<3 else W,DG) for s in (-1,1)]; c.poly([(x-.07,y),(x+.07,y),(x+.04,y+.26),(x,y+.32),(x-.04,y+.26)],(120,96,160),DG); [c.poly([(x-.03,.2),(x+s*.2,.9),(x+s*.12,.3)],DG,K) for s in (-1,1)]
    v=[(t*w,3.05+.18*math.sin(t*9)) for t in np.linspace(0,1,30)]; c.line(v,DG,.035)
    for i in range(2,30,4): x,y=v[i]; k=.26; a=1.2*math.sin(i); c.poly([(x+k*r*math.cos(t+a),y+.2*(1 if i%8<4 else -1)+k*r*math.sin(t+a)) for t,r in zip(np.linspace(0,2*math.pi,11),(1,.55,.95,.5,.9,.4,.9,.5,.95,.55,1))],(70,96,48),K,.012)
    return c
def cloak(w=2.0):
    c=C(w,Y); c.hatch(0,0,w,4.1,LY,120,.06); c.band([1.2,1.5,1.3],G); c.hatch(0,.2,w,1.2,LG,60,.05); x=1.0
    c.poly([(x-.62,.35),(x+.62,.35),(x+.5,1.3),(x+.36,2.05),(x+.2,2.42),(x,2.54),(x-.2,2.42),(x-.36,2.05),(x-.5,1.3)],(88,116,46),K); [c.line([(x+u*.4,2.0),(x+u,.45)],DG,.03) for u in (-.5,-.36,.38,.52)]; c.poly([(x-.24,.4),(x+.24,.4),(x+.16,1.5),(x+.17,1.95),(x-.17,1.95),(x-.16,1.5)],W,K); c.poly([(x-.2,.4),(x+.2,.4),(x+.08,1.2),(x-.08,1.2)],LY,K); c.disc(x,2.2,.13,SK,.16,K); c.poly([(x-.15,2.12),(x-.13,2.36),(x,2.42),(x+.13,2.36),(x+.15,2.12),(x+.1,2.28),(x-.1,2.28)],BR); [c.disc(x+s*.05,2.23,.014,K) for s in (-1,1)]; c.line([(x-.04,2.13),(x+.04,2.13)],R,.018)
    c.poly([(x-.5,3.35),(x-.1,3.2),(x-.05,3.6),(x+.12,3.25),(x+.5,3.4),(x+.2,3.1),(x+.05,2.96),(x-.15,3.05)],W,K); c.disc(x-.54,3.38,.06,W,ink=K); return c
def tent(w=1.25):
    c=C(w,Y); c.hatch(0,0,w,4.1,LY,80,.05); c.poly([(.62,3.6),(1.1,2.9),(.14,2.9)],(110,126,60),R); c.line([(.14,2.9),(.14,.8)],R,.03); c.line([(1.1,2.9),(1.1,.8)],R,.03); c.poly([(.14,2.6)]+[(.62-.48*math.cos(a),2.4+.42*math.sin(a)) for a in np.linspace(0,math.pi,14)]+[(1.1,2.6),(1.1,2.9),(.14,2.9)],O,R); c.band([.8,.86,.8],(196,160,40)); x=.62
    c.poly([(x-.3,.9),(x+.3,.9),(x+.34,1.5),(x+.22,1.95),(x-.22,1.95),(x-.34,1.5)],(148,150,140),K); [c.rect(x+s*.16-.08,.74,x+s*.16+.08,.92,(120,96,70),K) for s in (-1,1)]; [c.line([(x+s*.24,1.85),(x+s*.36,1.55),(x+s*.12,1.4)],(148,150,140),.12) for s in (-1,1)]; c.disc(x,2.1,.14,SK,.16,K); c.poly([(x-.14,2.1),(x+.14,2.1),(x+.12,1.9),(x,1.8),(x-.12,1.9)],K); [c.disc(x+s*.05,2.14,.013,K) for s in (-1,1)]; cat(c,x+.28,.78,.45,-1); return c
def crone(w=1.25):
    c=C(w,Y); c.hatch(0,0,w,4.1,LY,80,.05); c.poly([(.62,3.75),(.9,3.3),(.86,2.55),(.38,2.55),(.34,3.3)],(170,60,36),R); lattice(c,.46,2.75,.78,3.2,LY,R,3,3); c.band([.9,1.0,.9],B); c.hatch(0,.5,w,.95,LB,30,.04); c.band([.5,.55,.5],(196,160,40)); x=.62; c.poly([(x-.36,.95),(x+.36,.95),(x+.24,1.6),(x+.12,1.95),(x,2.06),(x-.12,1.95),(x-.24,1.6)],(66,92,44),K); c.disc(x,1.78,.09,(180,170,120),.13,K); c.poly([(x-.08,1.7),(x+.08,1.7),(x+.03,1.5),(x-.03,1.5)],W); [c.disc(x+s*.035,1.81,.012,K) for s in (-1,1)]; c.line([(x-.2,1.3),(x-.42,1.12)],(66,92,44),.09); return c
def vines(w=5.0):
    c=C(w,B); c.hatch(0,0,w,4.1,LB,170,.06); c.hatch(0,0,w,1.0,W,40,.04)
    for x0 in np.arange(.3,w,1.15):
        q=[(x0+.22*math.sin(t*7),.3+t*3.5) for t in np.linspace(0,1,40)]; c.line(q,Y,.035)
        for i in range(4,40,6): s=1 if i%12<6 else -1; x,y=q[i]; c.line([(x+s*.28*(1-r)*math.cos(r*5),y+.24*(1-r)*math.sin(r*5)) for r in np.linspace(0,.85,16)],LY,.028); c.disc(x+s*.1,y-.12,.045,LY)
    c.rect(-.1,3.86,w+.1,4.2,Y); c.line([(0,3.84),(w,3.84)],DG,.05); return c
def flank(w=1.55):
    c=C(w,(196,164,52)); c.hatch(0,0,w,4.1,LY,70,.05); c.hatch(0,0,w,2.4,G,70,.06); bat(c,.75,2.95,.85,.15); [c.line([(0,y),(w,y+.12)],K,.02) for y in (1.1,1.7,2.3)]; bat(c,.8,.75,.6,-.2); return c
S=dict(houses=houses,hills=hills,palace=palace,soldiers=soldiers,pines=pines,sunbat=sunbat,witch=witch,lady=lady,cloak=cloak,tent=tent,crone=crone,vines=vines,flank=flank)
def finish(c):
    a=np.asarray(c.im.resize((int(c.w*PX),int(HT*PX)),Image.LANCZOS),dtype=np.float32); H,Wd=a.shape[:2]; r=np.random.default_rng(3); no=lambda s:nd.gaussian_filter(r.normal(0,1,(H,Wd)),s*Z)*s*Z*3.5
    dx,dy=(no(6)*1.2+no(1.6)*.45)*Z,(no(6)*1.2+no(1.6)*.45)*Z; yy,xx=np.mgrid[0:H,0:Wd].astype(np.float32); a=np.stack([nd.map_coordinates(a[...,k],[yy+dy,xx+dx],order=1,mode='nearest') for k in range(3)],-1)
    bh=.0675*PX; bw=.215*PX; row=np.floor(yy/bh).astype(int); off=(row%2)*bw/2; col=np.floor((xx+off)/bw).astype(int); fy=(yy/bh)%1; fx=((xx+off)/bw)%1; hsh=lambda i,j,k:np.modf(np.abs(np.sin(i*12.9898+j*78.233+k*37.7)*43758.5453))[0]
    e=np.minimum(np.minimum(fy,1-fy)*bh,np.minimum(fx,1-fx)*bw)+no(1.2)*.35*Z; mort=np.clip((1.35*Z-e)/max(1,Z*.6),0,1); v=.86+.24*hsh(row,col,1); bare=(hsh(row,col,2)>.93)&(no(9)>-.2)
    st=nd.gaussian_filter(r.normal(0,1,(H,Wd)),(.7*Z,5*Z))*3.2*Z; a=a*(v+st*.09)[...,None]; brick=np.array([150,104,84])*(.8+.4*hsh(row,col,5))[...,None]; a=np.where(bare[...,None],a*.45+brick*.55,a); wear=np.clip((no(16)*.9+no(5)*.45+no(1.5)*.35-1.15)*.75,0,.42)[...,None]; a=a*(1-wear)+np.array([196,186,170])*wear
    mc=a*.35+np.array([198,188,172])*.65; m=(mort*np.clip(.62+no(6)*.35,.15,1))[...,None]; a=a*(1-m)+mc*m; sh=np.roll(mort,round(Z),0)*(1-mort); a*=(1-.22*sh)[...,None]; low=np.clip((yy/H-.93)/.07,0,1)[...,None]; a=a*(1-low*.4)+np.array([120,96,74])*low*.4
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
if __name__=='__main__':
    ix=json.load(open('src/art/index.json')); names=sys.argv[1:] or list(S)
    for n in names:
        rs=np.random.default_rng(7) if Z>1 else rs; im=finish(S[n]()); f=f'mu_{n}.webp'; im.save(OUT+'/'+f,quality=88 if Z>1 else 80,method=4 if Z>1 else 6)
        if Z>1: print(im.size); continue
        m=(np.asarray(im,dtype=np.float32)/255)**2.2; ix['mu_'+n]=dict(f=f,w=im.width,h=im.height,avg=[round(float(v),4) for v in m.mean((0,1))]); print(n,im.size,os.path.getsize('src/art/'+f)//1024,'KB')
    if Z==1: json.dump(ix,open('src/art/index.json','w'))

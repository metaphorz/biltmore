# reliefs.py : painted plaster reliefs drawn with code (Breakfast Room overmantel). usage: reliefs.py
import numpy as np, math
from PIL import Image, ImageDraw
from scipy import ndimage as nd
W,H=1200,860; Q=2
def bez(p0,p1,p2,p3,n=24): return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d for a,b,c,d in zip(p0,p1,p2,p3)) for t in np.linspace(0,1,n+1)]
class L:
    def __init__(s): s.im=Image.new('L',(W*Q,H*Q),0); s.d=ImageDraw.Draw(s.im)
    def poly(s,p,v=255): s.d.polygon([(x*Q,y*Q) for x,y in p],fill=v)
    def disc(s,x,y,r,v=255,ry=None): ry=ry or r; s.d.ellipse([(x-r)*Q,(y-ry)*Q,(x+r)*Q,(y+ry)*Q],fill=v)
    def stroke(s,p,w0,w1=None,v=255): # tapering stroke
        w1=w0 if w1 is None else w1; n=len(p)
        for i in range(n-1):
            for k in range(6):
                t=(i+k/6)/(n-1); a,b=p[i],p[i+1]; f=k/6; s.disc(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,(w0+(w1-w0)*t)/2,v)
    def get(s): return np.asarray(s.im.resize((W,H),Image.LANCZOS),dtype=np.float32)/255
def lion(d,cx,cy,k,m): # rampant, facing +x when m=1
    P=lambda x,y:(cx+m*(x-.5)*k,cy-(y-.5)*k); S=lambda pts,a,b=None:d.stroke([P(*q) for q in pts],a*k,(b if b is not None else a)*k)
    S(bez((.33,.36),(.36,.5),(.46,.6),(.55,.70)),.19,.23); S(bez((.55,.70),(.58,.76),(.60,.80),(.62,.83)),.2,.15); d.disc(*P(.64,.86),.085*k); S([(.66,.85),(.74,.84)],.085,.06); d.disc(*P(.60,.95),.028*k)
    for i in range(9): a=.9+i*.42; S([(.60,.83),(.60+.17*math.cos(a+1.0),.83+.17*math.sin(a+1.0))],.05,.012)
    S(bez((.58,.68),(.70,.72),(.76,.80),(.86,.76)),.085,.05); S([(.86,.76),(.92,.80)],.05,.015); S([(.86,.76),(.93,.75)],.05,.015); S(bez((.55,.60),(.68,.58),(.74,.62),(.82,.55)),.085,.05); S([(.82,.55),(.88,.58)],.045,.015); S([(.82,.55),(.88,.52)],.045,.015)
    S(bez((.33,.36),(.40,.26),(.42,.24),(.34,.14)),.14,.06); S([(.34,.14),(.36,.05),(.45,.04)],.055,.03); S(bez((.36,.34),(.50,.34),(.58,.30),(.56,.18)),.14,.06); S([(.56,.18),(.58,.09),(.67,.08)],.055,.03)
    S(bez((.28,.36),(.10,.30),(.06,.48),(.16,.58)),.035,.03); S(bez((.16,.58),(.24,.66),(.20,.76),(.10,.78)),.03,.025); S([(.10,.78),(.04,.84)],.07,.01); S([(.10,.78),(.02,.76)],.06,.01)
def spiral(x,y,r0,r1,a0,turn,n=50): return [(x+r0*(r1/r0)**(i/n)*math.cos(a0+turn*2*math.pi*i/n),y+r0*(r1/r0)**(i/n)*math.sin(a0+turn*2*math.pi*i/n)) for i in range(n+1)]
h=np.zeros((H,W))
def add(d,z,b):
    global h; m=d.get(); h=np.maximum(h,(nd.gaussian_filter(m,b)*z*np.clip(nd.distance_transform_edt(m>.5)/(b*6),0,1)**.45+m*z*.35)) if z>0 else h
d=L(); d.poly([(40,40),(W-40,40),(W-40,H-40),(40,H-40)]); d.poly([(70,70),(W-70,70),(W-70,H-70),(70,H-70)],0); add(d,.55,3)
d=L(); lion(d,330,470,560,1); lion(d,W-330,470,560,-1); add(d,1.0,5)
c=W/2; d=L(); d.poly([(c-105,250),(c+105,250),(c+112,400)]+bez((c+112,400),(c+110,520),(c+60,590),(c,630))+bez((c,630),(c-60,590),(c-110,520),(c-112,400))); add(d,.75,4)
d=L(); d.poly([(c-86,268),(c+86,268),(c+92,400)]+bez((c+92,400),(c+90,505),(c+50,570),(c,604))+bez((c,604),(c-50,570),(c-90,505),(c-92,400)),255); sh=d.get(); d=L()
for y in (330,400): d.poly([(c-90,y+60),(c,y),(c+90,y+60),(c+90,y+95),(c,y+35),(c-90,y+95)])
for x,y in ((c-50,315),(c+50,315),(c,515)): d.disc(x,y,17)
h=np.maximum(h*(1-sh)+sh*.42,nd.gaussian_filter(d.get()*sh,2)*.85)
d=L()
for s in (1,-1): # crown, ribbons and scroll-work round the shield
    d.stroke(spiral(c+s*150,215,10,52,math.pi/2 if s>0 else math.pi/2,1.6*s),14,26); d.stroke(bez((c+s*60,235),(c+s*90,180),(c+s*40,140),(c,150)),24,12); d.stroke(bez((c+s*30,640),(c+s*120,690),(c+s*200,640),(c+s*250,700)),26,14); d.stroke(spiral(c+s*280,725,8,34,0 if s>0 else math.pi,1.4*s),12,20)
    d.stroke(spiral(c+s*470,120,8,40,math.pi/2,1.5*s),10,22); d.stroke(bez((c+s*440,130),(c+s*380,90),(c+s*300,130),(c+s*240,100)),20,8); d.stroke(spiral(c+s*470,H-125,8,40,-math.pi/2,-1.5*s),10,22); d.stroke(bez((c+s*440,H-130),(c+s*380,H-95),(c+s*330,H-120),(c+s*300,H-100)),20,8)
    for k in range(5): d.disc(c+s*(505),240+k*95,17)
    for k in range(4): d.poly([(c+s*488,265+k*95),(c+s*522,265+k*95),(c+s*522,310+k*95),(c+s*488,310+k*95)])
for k in range(-2,3): d.disc(c+k*30,150-abs(k)*-9,12)
add(d,.7,3)
h=nd.gaussian_filter(h,1.1); gx=nd.sobel(h,1); gy=nd.sobel(h,0); light=np.clip(1+(-gx*.5-gy*.75)*1.15,.45,1.75); r=np.random.default_rng(5); n=nd.gaussian_filter(r.normal(size=(H,W)),6); n/=n.std()
g=np.array([196,132,58])/255; f=np.array([233,190,118])/255; t=np.clip(h*1.25,0,1)[...,None]; img=(g*(1-t)+f*t)*light[...,None]*(1+.03*n[...,None]); e=np.clip(nd.gaussian_filter(np.abs(gx)+np.abs(gy),1.2)*.5,0,1)[...,None]; img=img*(1-e*.35)+np.array([140,62,30])/255*e*.35
Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8)).save('src/art/bf_relief.webp',quality=88)

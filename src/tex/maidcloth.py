# maidcloth.py : two hand-woven bed covers of the servants' bedrooms. overs: navy wool over white cotton, rounded ovals between chains (photograph int 350), one repeat = 4 x 3 figures = .188 m.
# wchk: cream twill with white double cords, three and three, crossing each other (int 348, 349), one repeat = 2 x 2 checks = .12 m. Drawn thread by thread
from make import *
hx=lambda h: np.array([((h>>q)&255)/255 for q in (16,8,0)])**2.2
def show(n,c): m=c.reshape(-1,3).mean(0); s=lambda v:'%02x'%int(round(255*float(v)**(1/2.2))); print(n,'col 0x'+s(m.mean())*3,'avg 0x'+''.join(s(v) for v in m),flush=True)
def t_overs():
    nx,ny=152,150; r=rs(921); X,Y=U*nx,W*ny; i,j=np.floor(X).astype(int)%nx,np.floor(Y).astype(int)%ny; cx,cy=(i+.5)/nx*4,(j+.5)/ny*3
    dx,dy=((cx%1)-.5)*4.7,((cy%1)-.5)*6.27; ex=2.35-np.abs(dx); ey=3.135-np.abs(dy)                                   # cm from the middle of a figure, from the edge of its field
    qx,qy=np.abs(dx)-.45,np.abs(dy)-.95; s=np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-.52          # rounded oval
    ring=(s>.04)&(s<.35); ch=np.abs(ex-.44*np.abs(np.cos(np.pi*dy/1.5675)))<.125; e2=np.hypot(np.abs(dx)-.72,ey-.10); small=(e2>.33)&(e2<.55); mid=np.hypot(dx,ey)<.16
    half=((s>.35)&(s<.60))|((e2>.55)&(e2<.72)); w=ring|ch|small|mid|(half&((i+j)%2==0)); w=w^((r.random((ny,nx))[j,i]<.006))              # some threads uneven
    navy,wht=hx(0x232f52),hx(0xcfcdc6); v=1+.22*(r.random(ny)-.5)[j][...,None]; c=np.where(w[...,None],wht*(1+.10*(r.random(nx)-.5)[i][...,None]),navy*v)
    rnd=lambda t:np.clip(np.cos((t%1-.5)*math.pi),0,1)**.55; a=np.where(w,rnd(X)*(.6+.4*np.sin((Y%1)*math.pi)),rnd(Y)*(.75+.25*np.sin((X/3%1)*math.pi))); c=c*(.58+.52*a)[...,None]*(1+.07*noise(922,1.5))[...,None]; show('overs',c)
    save('overs',c,a+.5*blur(np.where(w,0.,1.),1.5),1.3,.92,mean=None)
def t_wchk():
    n=96; r=rs(931); X,Y=U*n,W*n; i,j=np.floor(X).astype(int)%n,np.floor(Y).astype(int)%n; over=((i+j)%4)<2; rnd=lambda t:np.clip(np.cos((t%1-.5)*math.pi),0,1)**.55
    a=np.where(over,rnd(X)*(.65+.35*np.sin(((X+Y)/4%1)*math.pi)),rnd(Y)*(.65+.35*np.sin(((X+Y)/4%1)*math.pi))); g,g2,wht=hx(0xd3c3b1),hx(0xc3b19e),hx(0xf5eee6)
    c=np.where(over[...,None],g*(1+.10*(r.random(n)-.5)[i][...,None]),g2*(1+.10*(r.random(n)-.5)[j][...,None]))*(.66+.42*a)[...,None]; h=a*.8
    P=[(k+q)/6 for k in (.55,1.45,2.35) for q in (0,.30)]                                                             # cords, in parts of a check of 6 cm
    def cord(t,u,ph): # t across, u along: a thick soft thread, now above, now below the ground
        b=np.zeros_like(t); 
        for q,p in enumerate(P): d=np.abs(((t*2-p+.5)%1)-.5)*6; b=np.maximum(b,np.clip(1-(d/.105)**2,0,1)*np.clip(.62+.75*np.sin(2*math.pi*(u*2*11+ph+q*.5)),0,1))
        return b
    b=np.maximum(cord(U,W,.0),cord(W,U,.25)); c=c*(1-b)[...,None]+wht*(.72+.3*b)[...,None]*b[...,None]; h=h+1.1*b; c=c*(1+.04*noise(932,1.6))[...,None]; show('wchk',c)
    save('wchk',c,h,1.2,.92,mean=None)

def t_rustp():   # flaking grey-green paint on sheet iron, end wall of a walk-in refrigerator (int 397): one picture for the whole wall, 2.62 m high
    def lay(t,a,b): return a*(1-t[...,None])+b*t[...,None]
    b=noise(951,2.5,1,1.7)*.62+noise(952,1.5,1,1.35,lo=9)*.40+noise(953,.9,1,1,lo=60)*.12+.80*(W-.56)+.55*ss(.18,0,U)+.35*ss(.80,.98,U); t=1.20
    hole=ss(t,t+.05,b); rim=ss(t-.34,t,b)*(1-hole); fl=ss(2.5,2.9,noise(954,.6,1,1,lo=70)+1.0*b)*(1-hole)                      # where the paint has gone, its loosened edge, single flecks
    s=np.zeros_like(W); a=np.zeros(N)
    for i in range(N): a=np.maximum(a*(1-7/N),hole[i]); s[i]=a                                                        # rust running down
    s=nd.gaussian_filter(s,(0,1.2),mode='wrap')*(1-hole); st=noise(955,1.3,.35,9); v=noise(956,2.2)
    c=lay(ss(-1.4,1.6,st*.6+v*.7),hx(0x9a9c82),hx(0xb2b49a)); c=c*(1-.16*W[...,None]); c=lay(s*.42,c,hx(0x8a6844)); c=lay(rim*.45,c,hx(0x94794f)); c=lay(np.clip(hole+fl*.8,0,1),c,lay(ss(-1.2,1.4,noise(957,1.6)),hx(0x4c2f20),hx(0x74492f)))
    seam=np.minimum(np.abs(U-.345),np.abs(U-.72))*N; c=c*(1-.45*np.exp(-(seam/1.4)**2))[...,None]; show('rustp',c)
    save('rustp',c,(1-hole)*.5+.12*rim+.04*noise(958,1.2),.8,.42+.40*hole+.10*s,mean=None)

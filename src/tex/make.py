# make.py : every surface texture, drawn by code. Output: out/tex/<layer>_a.webp (colour, mean about .5 linear-ish) and _n.webp (normal x, normal y, roughness)
import numpy as np, os, sys, math
from PIL import Image, ImageDraw
from scipy import ndimage as nd
N=int(os.environ.get('TEXN',512)); OUT=os.environ.get('TEXOUT','out/tex'); os.makedirs(OUT,exist_ok=True); TAU=math.pi*2
def rs(s): return np.random.default_rng(s)
fx=np.fft.fftfreq(N)*N; FX,FY=np.meshgrid(fx,fx)
def noise(seed,beta=2.0,ax=1.0,ay=1.0,lo=1,hi=256):   # periodic noise, unit variance. ax>1 stretches along x
    w=np.fft.fft2(rs(seed).standard_normal((N,N))); r=np.sqrt((FX*ax)**2+(FY*ay)**2); r[0,0]=1; f=r**(-beta/2); f[(r<lo)|(r>hi)]=0; f[0,0]=0; a=np.real(np.fft.ifft2(w*f)); return (a-a.mean())/(a.std()+1e-9)
def blur(a,s): return nd.gaussian_filter(a,s,mode='wrap')
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
Y,X=np.mgrid[0:N,0:N].astype(np.float32); U=X/N; W=Y/N
def nrm(h,k): # height (up = out of the wall) -> normal xy ; image y goes down, v goes up
    k=k*(N/512)**.55; gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*k; l=np.sqrt(gx*gx+gy*gy+1); return -gx/l, gy/l
def cav(h,s=6,k=.35): d=h-blur(h,s*N/512); return np.clip(1+k*d/(np.abs(d).max()+1e-6),.4,1.25)
LAY=[]
def save(name,col,h=None,k=1.0,rough=None,mean=.5,q=86):
    c=np.asarray(col,dtype=np.float32); c=c if c.ndim==3 else np.repeat(c[...,None],3,2)
    if mean: c=c*(mean/ c.mean())      # linear mean
    c=np.clip(c,0,1); s=np.where(c<=.0031308,c*12.92,1.055*np.power(np.maximum(c,1e-8),1/2.4)-.055)
    Image.fromarray((s*255+.5).astype(np.uint8)).save(f'{OUT}/{name}_a.webp',quality=q,method=6)
    nx,ny=nrm(h,k) if h is not None else (np.zeros((N,N)),np.zeros((N,N))); r=np.broadcast_to(np.clip(.5 if rough is None else rough,0,1),(N,N))
    Image.fromarray(np.stack([(nx*.5+.5),(ny*.5+.5),r],2).__mul__(255).__add__(.5).clip(0,255).astype(np.uint8)).save(f'{OUT}/{name}_n.webp',quality=90,method=6); LAY.append(name)
# ---- drawing helpers (periodic, supersampled)
Q=2
class Draw:
    def __init__(s,sx=N,sy=N): s.w,s.h=sx,sy; s.im=Image.new('L',(sx*Q,sy*Q),0); s.d=ImageDraw.Draw(s.im)
    def poly(s,p,v=255,wrap=True):
        for ox in ((-1,0,1) if wrap else (0,)):
            for oy in ((-1,0,1) if wrap else (0,)):
                P=[((a+ox)*s.w*Q,(b+oy)*s.h*Q) for a,b in p]
                xs=[a for a,_ in P]; ys=[b for _,b in P]
                if max(xs)<0 or min(xs)>s.w*Q or max(ys)<0 or min(ys)>s.h*Q: continue
                s.d.polygon(P,fill=v)
    def line(s,p,w,v=255,taper=None):
        n=len(p); 
        L=[];R=[]
        for i,(a,b) in enumerate(p):
            c=p[min(n-1,i+1)]; e=p[max(0,i-1)]; dx,dy=c[0]-e[0],c[1]-e[1]; l=math.hypot(dx,dy) or 1; k=w*(taper(i/(n-1)) if taper else 1)/2; L.append((a-dy/l*k,b+dx/l*k)); R.append((a+dy/l*k,b-dx/l*k))
        s.poly(L+R[::-1],v)
    def disc(s,x,y,r,v=255,ry=None): ry=ry or r; s.poly([(x+r*math.cos(t),y+ry*math.sin(t)) for t in np.linspace(0,TAU,40)],v)
    def get(s): return np.asarray(s.im.resize((s.w,s.h),Image.LANCZOS),dtype=np.float32)/255
def leaf(x,y,a,l,w,lob=5,dep=.35,curl=0): # acanthus-like leaf outline from its base
    p=[];q=[]
    for i in range(41):
        t=i/40; b=math.sin(math.pi*min(1,t*1.02)**.8)*(1-.25*t); lo=1-dep*(.5+.5*math.cos(TAU*lob*t)) if lob else 1; ww=w*b*lo/2; an=a+curl*t*t; cx=x+l*t*math.cos(a+curl*t*.5); cy=y+l*t*math.sin(a+curl*t*.5); p.append((cx-ww*math.sin(an),cy+ww*math.cos(an))); q.append((cx+ww*math.sin(an),cy-ww*math.cos(an)))
    return p+q[::-1]
def spiral(x,y,r0,r1,a0,turn,n=60): return [(x+r0*(r1/r0)**(i/n)*math.cos(a0+turn*TAU*i/n),y+r0*(r1/r0)**(i/n)*math.sin(a0+turn*TAU*i/n)) for i in range(n+1)]
def bez(p0,p1,p2,p3,n=24): return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d for a,b,c,d in zip(p0,p1,p2,p3)) for t in np.linspace(0,1,n+1)]
def flower(d,x,y,r,n=6,v=255,a0=0,sq=.55): 
    for i in range(n): d.poly(leaf(x,y,a0+TAU*i/n,r,r*TAU/n*sq*1.5,0),v)
def relief(m,r=10): # carved look from a mask
    t=np.tile(m>.5,(3,3)); e=nd.distance_transform_edt(t)[N:2*N,N:2*N]; return np.sqrt(np.clip(e/(r*N/512),0,1))*m
def mirror(d): return np.maximum(d,d[:,::-1])
W3=lambda *c:np.array(c,dtype=np.float32)
def hexc(h): s=np.array([(h>>16&255),(h>>8&255),(h&255)],dtype=np.float32)/255; return np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
def mix(a,b,t): t=t[...,None] if t.ndim==2 else t; return a*(1-t)+b*t
# ---------- plain things
def t_plain(): save('plain',1+.012*noise(1,1.2),noise(2,1.5)*.02,1,.5+.02*noise(3,1.5),q=80)
def t_stone():
    f=noise(10,1.2,lo=20); m=noise(11,2.4,hi=30); pit=ss(1.9,2.6,noise(12,.6,lo=30)); tool=np.sin((X*.35+Y*.9)*TAU/9+noise(13,2.2)*1.2)*.5*ss(-.5,1,noise(14,2.5,hi=8)); h=f*.25+m*.35-pit*1.2+tool*.22
    c=1+.045*m+.03*f-.22*pit; col=np.stack([c*(1+.012*noise(15,2.5,hi=12)),c,c*(1-.02*noise(16,2.5,hi=12))],2); save('stone',col*cav(h,5,.22)[...,None],h,1.1,.55+.08*f)
def t_rock():
    h=noise(20,2.6)*1.5+np.abs(noise(21,2.2))*-1.2+noise(22,1.4,lo=16)*.35; c=1+.10*noise(23,2.2)+.06*noise(24,1.2); save('rock',c[...,None]*cav(h,9,.5)[...,None]*W3(1.02,1,.96),h,7,.6+.1*noise(25,1.5))
def voro(n,seed,jx=1,jy=1):
    r=rs(seed); g=[]; 
    for j in range(n[1]):
        for i in range(n[0]): g.append(((i+.5*(j%2)+.5+(r.random()-.5)*.55)/n[0],(j+.5+(r.random()-.5)*.5)/n[1]))
    g=np.array(g); D1=np.full((N,N),9.);D2=D1.copy();I=np.zeros((N,N),int)
    for k,(a,b) in enumerate(g):
        dx=np.abs(U-a%1); dx=np.minimum(dx,1-dx); dy=np.abs(W-b%1); dy=np.minimum(dy,1-dy); d=np.power((dx*jx)**2.6+(dy*jy)**2.6,1/2.6); m=d<D1; D2=np.where(m,D1,np.minimum(D2,d)); D1=np.where(m,d,D1); I=np.where(m,k,I)
    return D1,D2,I,len(g)
def t_rubble():
    D1,D2,I,n=voro((8,11),31,.95,1.5); e=D2-D1+.005*noise(32,1.6); j=1-ss(.007,.019,e); r=rs(33); pal=np.array([[.26,.255,.25],[.31,.27,.225],[.235,.24,.255],[.36,.285,.205],[.30,.29,.275],[.38,.345,.29]]); base=pal[r.integers(0,len(pal),n)]*(.72+.6*r.random(n))[:,None]; st=ss(.1,1.3,noise(35,1.5)); col=base[I]*(1+.17*noise(34,1.8)[...,None]+.06*noise(40,1.2,lo=24)[...,None]); col=mix(col,W3(.42,.30,.17),st*.32); tilt=(r.random((n,2))-.5); yy,xx=np.mgrid[0:N,0:N]/N; face=(tilt[I,0]*np.sin(xx*20+I)+tilt[I,1]*np.cos(yy*20+I))*1.6; h=ss(0,.05,e)*6+face+noise(36,2.1)*1.9+noise(37,1.6,lo=14)*.6; rib=np.exp(-((e)/.0075)**2); h=h*(1-j)+j*(6.2+rib*2.4+noise(38,1.4)*.3); col=mix(col,W3(.74,.69,.58)*(1+.1*noise(39,1.5)[...,None]),j); save('rubble',col*cav(h,7,.5)[...,None],h,2.3,.66-.1*j,mean=.4)
def veins(seed,k,w): a=noise(seed,2.6,hi=40); return np.exp(-(np.abs(a+k)/w)**1.0)
def t_marble():
    v=.5*veins(40,.2,.05)+.35*veins(41,-.5,.03)+.3*veins(42,.9,.06); c=1-.16*v-.05*np.abs(noise(43,2.6)); save('marble',np.stack([c,c*(1-.004*v),c*(1-.03+.03*v)],2),None,0,.5+.04*noise(44,1.5))
def t_marbleB():
    v=np.clip(veins(46,.1,.018)*1.0+veins(47,.6,.012)*.8+veins(48,-.9,.02)*.6,0,1); c=.8+.25*noise(49,2.4); save('marbleB',mix(np.clip(c,.3,2)[...,None]*W3(1,1,1),W3(9,8.4,7.2),v*.8),None,0,.5,mean=.32)
def t_nero(): # black marble after photograph int 271: short broken white dashes that run one way, here and there a knot of bolder veins, a little smoke
    r=rs(461); fine=Draw(); bold=Draw()
    def dash(d,x,y,a,w,n,bend=.16):
        p=[(x,y)]; c=0
        for i in range(n): c=c*.7+r.normal(0,bend); x+=.0075*math.cos(a+c); y+=.0075*math.sin(a+c); p.append((x,y))
        q=r.random()*6; d.line(p,w,taper=lambda t:min(1,t*5,(1-t)*5)*(.55+.45*math.sin(q+t*7)**2)+.05); return p,a
    for _ in range(170): dash(fine,r.random(),r.random(),1.02+r.normal(0,.16),.0021*(.35+r.random()),int(3+r.random()*11)) # dashes along the grain
    for _ in range(46): dash(fine,r.random(),r.random(),-.25+r.normal(0,.30),.0013*(.35+r.random()),int(2+r.random()*6)) # and some across it
    for _ in range(9): # loose zigzags: strokes end to end that change direction, each fading out
        x,y=r.random(),r.random(); a=1.0+r.normal(0,.2)
        for k in range(int(2+r.random()*3)):
            p,b=dash(bold,x,y,a+(0 if k%2==0 else -1.05)+r.normal(0,.22),.0036*(.45+.6*r.random()),int(5+r.random()*9),.2); x,y=p[-2]; x+=r.normal(0,.006); y+=r.normal(0,.006)
            if r.random()<.6: q=p[len(p)//2]; dash(fine,q[0],q[1],b+r.choice([-1,1])*(.5+.4*r.random()),.0018*(.5+r.random()),int(3+r.random()*5))
    b=bold.get(); v=np.clip(np.maximum(b*.80,fine.get()*.50)*(.25+.75*ss(-1.0,.8,noise(47,2.2,hi=14))),0,1); s=blur(b,6)+.5*blur(b,16); c=.8+.2*noise(49,2.4)
    save('nero',mix((np.clip(c,.35,2)*.0135)[...,None]*W3(.99,1,1.03)+s[...,None]*.040,W3(.64,.63,.60),v),None,0,.5+.02*noise(44,1.5),mean=None)
def t_tenn(): # Tennessee marble: warm grey-pink ground with small pale flecks and dark saw-toothed seams that run level (int 164: washroom by the pool)
    r=rs(521); d=Draw(); f=Draw(); n=460
    def seam(dr,y0,a,w,k,lo=0.,hi=1.):
        ph=r.random(9)*TAU; am=r.normal(0,1,9)/np.arange(1,10)**1.15; J=nd.gaussian_filter1d(r.normal(0,1,n),.9,mode='wrap')*np.clip(1+.8*np.sin(np.arange(n)/n*TAU*3+r.random()*6),.15,2); q=r.random()*6; p=[]
        for i in range(n+1): t=lo+(hi-lo)*i/n; p.append((t,y0+a*sum(am[j]*math.sin(TAU*(j+1)*t+ph[j]) for j in range(9))+.0042*k*J[i%n]))
        e=0 if hi-lo>.99 else 1; dr.line(p,w,taper=lambda t:(min(1,t*6,(1-t)*6) if e else 1)*(.40+.60*abs(math.sin(q+round(t*9)*0+t*TAU*2))))
    for i in range(7): seam(d,(i+.5+.55*(r.random()-.5))/7,.010+.010*r.random(),.0030*(.7+.8*r.random()),1)
    for i in range(16): a=r.random(); seam(f,r.random(),.006,.0018*(.6+.8*r.random()),.6,a,a+.18+.42*r.random())
    m=.35+.65*ss(-1.1,.7,noise(525,2.0,ax=.5,hi=10)); v=np.clip(np.maximum(d.get()*.92,f.get()*.55)*m,0,1); halo=blur(d.get(),5*N/512); fl=ss(1.1,2.4,noise(524,1.3,ax=.6,lo=12))*.13; c=1+.060*noise(522,2.3)+.030*noise(523,1.1,lo=18)+fl-.10*halo
    save('tenn',mix(np.clip(c,.4,2)[...,None]*W3(1,1,1),W3(.30,.235,.20),v*.90),None,0,.5+.03*noise(526,1.5))
def t_ribc(): # ribbed loop cloth, 25 cm a repeat: 40 ribs across, 62 loops along (int 318: carpet of the north staircase)
    x=X/N*40; y=Y/N*62+.5*(np.floor(x)%2)+.18*noise(603,1.6,hi=40); u=np.abs(x%1-.5)*2; v=y%1-.5; h=(1-u**2.4)*(.72+.28*np.cos(TAU*v)); r=rs(601); t=r.normal(0,1,(62,40))[np.floor(y).astype(int)%62,np.floor(x).astype(int)%40]
    save('ribc',(.50+.50*h)*(1+.11*t)*(1+.05*noise(602,1.8,hi=14))*(1+.06*noise(604,.4,lo=60)),h*.8+.05*t,2.0,.95)
def t_marbleR():
    D1,D2,I,n=voro((6,6),51); r=rs(52); t=(.7+.6*r.random(n))[I]; e=D2-D1; v=np.clip(1-ss(0,.02,e+.01*noise(53,1.8)),0,1)*.6+.7*veins(54,.3,.03); c=t*(1+.16*noise(55,2)); save('marbleR',mix(c[...,None]*W3(1,1,1),W3(1.9,1.75,1.6),np.clip(v,0,1)*.65),None,0,.5+.05*noise(56,1.6))
def t_breche(): # pale breccia, its angular pieces caught in a net of violet veins (int 308, 310: mantel of Mrs. Vanderbilt's Bedroom)
    wx=(noise(471,2.7,hi=20)*.030+noise(472,1.9,lo=5,hi=90)*.0085)*N; wy=(noise(473,2.7,hi=20)*.026+noise(474,1.9,lo=5,hi=90)*.0085)*N
    at=lambda a,k=1,o=1: nd.map_coordinates(a.astype(np.float32),[(Y+wy*k)%N,(X+wx*k)%N],order=o,mode='grid-wrap')
    D1,D2,I,n=voro((4,9),475,1.0,1.0); e=at(D2-D1); J=at(I,1,0).astype(int); d1,d2,i2,m=voro((11,23),476,1.0,1.0); f=at(d2-d1,.8); j2=at(i2,.8,0).astype(int)
    r=rs(477); pal=np.array([[.86,.79,.68],[.84,.74,.64],[.90,.85,.76],[.70,.63,.60],[.80,.68,.60],[.88,.81,.70]]); base=pal[r.integers(0,len(pal),n)][J]*(.90+.16*r.random(n))[J][...,None]; sml=pal[r.integers(0,len(pal),m)][j2]*(.82+.24*r.random(m))[j2][...,None]
    k=ss(-.15,.55,noise(478,2.6,hi=16)); col=mix(base,sml,k*.75)*(1+.055*noise(479,2.2)[...,None]+.02*noise(480,1.2,lo=24)[...,None])
    w=.010+.030*ss(-.9,1.6,noise(481,2.4,hi=22)); v=1-ss(.25,1.0,(e+.003*noise(482,1.6))/w); w2=.004+.014*ss(-.6,1.5,noise(483,2.2,hi=30)); u=(1-ss(.2,1.0,(f+.0015*noise(484,1.6))/w2))*k; hair=.55*veins(485,.25,.022)+.40*veins(486,-.6,.016)
    t=np.clip(np.maximum(np.maximum(v*.92,u*.80),hair*.42),0,1)*(.80+.20*ss(-1.2,.8,noise(487,2.0)))
    q=ss(-.8,.9,noise(488,2.3,hi=18))[...,None]; vein=W3(.155,.098,.118)*(1-q)+W3(.300,.235,.245)*q
    save('breche',mix(col,vein,t),None,0,.5+.03*noise(489,1.6),mean=None)
# ---------- wood: grain runs along u
def t_oak():
    g=noise(60,1.7,.06,1.0,lo=1); fine=noise(61,.9,.05,1,lo=24); warp=blur(noise(62,2.6,.4,1,hi=10),3); ring=.5+.5*np.sin((W*18+warp*.55+.12*g)*TAU); pore=ss(1.5,2.4,noise(63,.4,.045,1,lo=30))*ss(.3,.9,ring); ray=ss(2.0,2.8,noise(64,1.0,.5,.9,lo=16))*.5
    c=1+.10*g+.08*(ring-.5)+.05*fine-.34*pore+.10*ray; h=-pore*1.1+fine*.12+ring*.12; col=np.stack([c**.92,c,c**1.12],2); save('oak',col,h,1.2,.5+.05*fine+.12*pore)
def t_walnut():
    warp=noise(66,2.8,.5,1,hi=8); fig=np.sin((W*9+warp*.85)*TAU)*.5+.5; g=noise(67,1.6,.07,1); f=noise(68,.8,.05,1,lo=30); pore=ss(1.7,2.6,noise(69,.3,.05,1,lo=40)); c=1+.17*(fig-.5)+.10*g+.05*f-.22*pore; save('walnut',np.stack([c**.9,c,c**1.15],2),-pore*.7+f*.1,1,.5+.04*g)
def t_plaster():
    h=noise(70,2.4,hi=60)*.6+noise(71,1.4,lo=20)*.16; c=1+.018*noise(72,2.6,hi=14)+.01*noise(73,1.2); save('plaster',c,h,1.0,.55+.04*noise(74,1.6))
def t_worn():
    s=np.zeros((N,N)); r=rs(80); d=Draw()
    for _ in range(160): x,y,a,l=r.random(),r.random(),r.random()*TAU,.03+.16*r.random(); d.line([(x,y),(x+l*math.cos(a),y+l*math.sin(a))],.0012,int(60+160*r.random()))
    s=d.get(); t=ss(.4,2.2,noise(81,2.3)); c=1-.22*t+.06*noise(82,1.6)+.08*s; save('worn',c,noise(83,1.8)*.35-s*.4,1.2,np.clip(.45+.25*t+.06*noise(84,1.5)-.1*s,0,1))
def t_patina():
    st=noise(85,2.0,1,.10,hi=120); m=noise(86,2.4); c=W3(1,1,1)*(1+.10*m[...,None])+W3(.16,.02,-.03)*np.clip(st,-1.5,2)[...,None]*.6; dk=ss(.8,2.2,noise(87,2.2,1,.2))[...,None]; c=c*(1-.42*dk)+W3(.10,.06,.03)*dk; save('patina',c,m*.5+noise(88,1.2)*.15,1,.6+.06*m)
def t_slate():
    h=noise(90,2.3,.6,1)*.9+noise(91,1.3,lo=18)*.25; c=1+.07*noise(92,2.2)+.05*noise(93,1); save('slate',c[...,None]*W3(1,1,1.01)*cav(h,6,.25)[...,None],h,1.6,.5+.07*noise(94,1.5))
# ---------- cloth
def t_weave():
    n=64; a=np.sin(U*n*TAU)*.5+.5; b=np.sin(W*n*TAU)*.5+.5; chk=((np.floor(U*n)+np.floor(W*n))%2); h=np.where(chk>0,a**.7*1.0+b*.25,b**.7+a*.25); c=.82+.28*h+.05*noise(100,1.4); save('weave',c,h*1.1,1.4,.55+.1*(1-h))
def t_velvet():
    m=noise(102,2.4,hi=40); f=noise(103,.3,lo=60); c=1+.09*m+.05*f; save('velvet',c,m*.7+f*.14,1.4,.6+.03*f)
def t_leather():
    D1,D2,I,n=voro((26,26),104); e=ss(0,.02,D2-D1); m=noise(105,2.4,hi=20); h=e*.9+m*.4; c=(.86+.16*e)*(1+.05*m)*(1-.06*np.abs(noise(106,2.6,hi=12))); save('leather',c,h,1.5,.5-.06*e+.05*m)
def motif_damask(d,cx,cy,s,v=255): # tall pomegranate palmette
    for sg in (1,-1):
        for i,(a,l,w) in enumerate([(-1.45,.40,.10),(-1.10,.36,.12),(-.72,.31,.12),(-.30,.25,.11),(.15,.19,.10)]):
            ang=a if sg>0 else math.pi-a; d.poly(leaf(cx,cy+.02*s,ang,l*s,w*s,4,.4,curl=.5*sg),v)
        d.line(spiral(cx+sg*.15*s,cy+.20*s,.10*s,.018*s,(math.pi if sg>0 else 0),.95*-sg),.022*s,v,lambda t:1-.5*t)
    d.poly(leaf(cx,cy+.05*s,-math.pi/2,.42*s,.13*s,6,.35),v); d.disc(cx,cy-.05*s,.055*s,0,.085*s); d.disc(cx,cy-.05*s,.035*s,v,.06*s)
def damask_mask():
    d=Draw(); motif_damask(d,.5,.42,1.0); motif_damask(d,0,.92,1.0)
    for ox,oy in ((.5,.42),(0,.92)):
        for sg in (1,-1):
            p=bez((ox,oy+.36),(ox+sg*.16,oy+.33),(ox+sg*.33,oy+.10),(ox+sg*.25,oy-.12)); d.line(p,.018); q=bez((ox+sg*.25,oy-.12),(ox+sg*.22,oy-.24),(ox+sg*.10,oy-.36),(ox,oy-.5)); d.line(q,.018)
            for k,t in enumerate((6,13,20)): x,y=p[t]; d.poly(leaf(x,y,(-.4+k*-.5) if sg>0 else math.pi-(-.4+k*-.5),.10,.045,3,.3),255)
    m=d.get(); return mirror(m)
def t_damask():
    m=damask_mask(); w=np.sin((U*160)*TAU)*.5+.5; w2=np.sin((W*160)*TAU)*.5+.5; h=relief(m,5)*.6+m*w2*.12+(1-m)*w*.12; c=.80+.40*blur(m,.6)+.03*noise(110,1.5); save('damask',c,h,1.5,np.clip(.62-.26*m,0,1))
def t_damaskB():
    d=Draw(); 
    for gx in range(2):
        for gy in range(2):
            for q in (0,.25): x=(gx+.5*(q>0))/2+.25*0; y=gy/2+q; d.poly([(x+.115*math.cos(t)*(1+.22*math.cos(4*t)),y+.115*math.sin(t)*(1+.22*math.cos(4*t))) for t in np.linspace(0,TAU,80)],255); flower(d,x,y,.075,8,0); flower(d,x,y,.05,6,255,.3); d.disc(x,y,.012,0)
    for i in range(2):
        for s in (1,-1):
            for o in (0,.5): d.line([(o+s*t*.5+.055*math.sin(t*TAU*2)*0,(i*.5+t*.5)%9) for t in np.linspace(0,1,40)],.012,255)
    for x in (0,.25,.5,.75):
        for y in (.125,.375,.625,.875): flower(d,x+.125*0+(.125 if True else 0),y,.032,4,255,.785)
    m=mirror(d.get()); h=relief(m,4); c=.84+.32*m+.03*noise(112,1.5); save('damaskB',c,h,1.4,.6-.18*m)
def t_cutvel():
    d=Draw(); motif_damask(d,.5,.45,.95); motif_damask(d,0,.95,.95); r=rs(113)
    for ox,oy in ((.25,.2),(.75,.2),(.25,.7),(.75,.7)): flower(d,ox,oy,.075,7,255); d.disc(ox,oy,.018,0); [d.poly(leaf(ox,oy,a,.13,.04,3,.3),255) for a in (.8,2.3,3.9,5.5)]
    m=mirror(d.get()); h=relief(m,4)*1.0+m*noise(114,.4,lo=60)*.08; g=.045*np.sin(W*128*TAU); c=np.where(m>.5,.62,1.35)+g*(1-m); c=blur(c,.7); save('cutvel',c*(1+.04*noise(115,1.8)),h,2.2,.55+.2*m)
def floral(seed,ground,cols,n,s,extra=None,stem=None):
    r=rs(seed); img=np.ones((N,N,3),dtype=np.float32)*hexc(ground); H=np.zeros((N,N))
    def put(d,c,k=1):
        nonlocal img,H; m=d.get()*k; img=mix(img,hexc(c),m); H=np.maximum(H,m)
    if stem is not None:
        d=Draw()
        for i in range(n//2): x,y=r.random(),r.random(); a=r.random()*TAU; d.line(bez((x,y),(x+.12*math.cos(a),y+.12*math.sin(a)),(x+.2*math.cos(a+1.4),y+.2*math.sin(a+1.4)),(x+.26*math.cos(a+.6),y+.26*math.sin(a+.6))),.007)
        put(d,stem)
    for c in cols[1]:
        d=Draw()
        for i in range(n*2): x,y=r.random(),r.random(); d.poly(leaf(x,y,r.random()*TAU,s*(.8+.7*r.random()),s*.45,4 if r.random()<.6 else 0,.3,r.random()-.5))
        put(d,c)
    for c in cols[0]:
        d=Draw(); e=Draw(); P=[(r.random(),r.random(),s*(.45+.45*r.random()),r.integers(5,9),r.random()*6) for _ in range(n)]
        for x,y,q,k,a in P: flower(d,x,y,q,int(k),255,a,.7)
        put(d,c); 
        for x,y,q,k,a in P: flower(e,x,y,q*.55,int(k),255,a+.4,.7)
        put(e,c,.0); d2=Draw(); [d2.disc(x,y,q*.18) for x,y,q,k,a in P]; put(d2,extra or 0xe0c080)
    return img,H
def t_vine():
    d=Draw(); r=rs(128)
    for k in range(4):
        x0=k/4+.125; p=[(x0+.055*math.sin(TAU*t*2+k*math.pi/2),t) for t in np.linspace(0,1,90)]; d.line(p,.013)
        for i in range(12): x,y=p[int((i+.5)/12*89)]; s=1 if i%2 else -1; d.poly(leaf(x,y,(0 if s>0 else math.pi)-.7*s,.095,.05,4,.35,.5*s)); flower(d,x+s*.07,y+.045,.026,5)
    m=d.get(); save('vine',mix(np.ones((N,N,3))*hexc(0xb5873e)*(1+.05*noise(129,1.6)[...,None]),hexc(0x7a2418),m),relief(m,4)*.7+np.sin(W*150*TAU)*.12,1.3,.6-.1*m,mean=None)
def t_wpaper(): # outlined foliage on a tinted ground
    d=Draw(); r=rs(131)
    for i in range(34): x,y,a=r.random(),r.random(),r.random()*TAU; L=leaf(x,y,a,.17,.085,4,.35,r.random()-.5); d.line(L+L[:1],.005); d.line([(x,y),(x+.15*math.cos(a),y+.15*math.sin(a))],.004)
    for i in range(14): x,y=r.random(),r.random(); [d.line((lambda q:q+q[:1])(leaf(x,y,TAU*k/6+x*6,.07,.05,0)),.005) for k in range(6)]
    m=d.get(); save('wpaper',.9+.45*m+.02*noise(132,1.6),m*.15,1,.6)
def t_stripe():
    s=.5+.5*np.sign(np.sin(U*8*TAU)); d=Draw(); [flower(d,(i+.25)/8*1.0+.0625*0,(j+.5*(i%2))/8,.028,5) for i in range(8) for j in range(8)]; save('stripe',.93+.14*blur(s,.8)+.15*d.get(),np.sin(W*200*TAU)*.05,1,.6)
# ---------- pictures of things
def t_books(): # 32 spines side by side, each 1/32 of the width and the full height of the tile
    r=rs(150); img=np.zeros((N,N,3)); h=np.zeros((N,N)); ro=np.full((N,N),.55); gold=hexc(0xd2a24a); w=N//32
    pal=[0x5a2c1a,0x6e3a20,0x3e2416,0x7a4826,0x6a1d18,0x7c2418,0x2a3a26,0x1f2c40,0x4a3020,0xc2a878,0x8a6238,0x2c1a12,0x5e1d1d,0x3a4a3a,0x9a7448,0x4e1a16,0x64401f,0x23211f,0x73522f,0xa8895a,0x59241a,0x36302a,0x7d3a1e,0x40281a,0x6b4a2c,0x2f3b4c,0x86291c,0x54361f,0xb89a68,0x482a18,0x6f5636,0x331d16]
    t=(np.arange(w)+.5)/w; cur=np.sqrt(np.clip(1-(2*t-1)**2,0,1)); sh=.45+.6*cur
    for i,c in enumerate(pal):
        x=i*w; base=hexc(c); img[:,x:x+w]=base*sh[None,:,None]; h[:,x:x+w]=cur*w*.42; bands=int(r.integers(3,7)); lab=hexc([0x1c1512,0x6a1a16,0x20301f,0x2b1a10][int(r.integers(4))]); fancy=r.random()
        ys=[int(N*(.06+.88*k/(bands))) for k in range(bands+1)]
        for y in ys[1:-1]: img[y-6:y+6,x:x+w]*=1.35; h[y-7:y+7,x:x+w]+=2.4; img[y-9:y-7,x+1:x+w-1]=gold*sh[1:-1,None]; img[y+7:y+9,x+1:x+w-1]=gold*sh[1:-1,None]
        for y in (ys[0]-14,ys[-1]+10): img[y:y+3,x+1:x+w-1]=gold*sh[1:-1,None]
        for q in ((1,) if fancy<.4 else (1,3) if bands>3 else (1,)):
            if q<bands: a,b=ys[q]+16,ys[q+1]-16; img[a:b,x+1:x+w-1]=lab*sh[1:-1,None]*1.15; m=(a+b)//2; [img.__setitem__((slice(m+k*18-3,m+k*18+3),slice(x+7+2*abs(k),x+w-7-2*abs(k))),gold*.95) for k in (-1,0,1)]
        if fancy>.35:
            for k in range(bands):
                if k in (1,3): continue
                m=(ys[k]+ys[k+1])//2; yy,xx=np.mgrid[-14:15,-w//2+2:w//2-2]; d=np.abs(xx)*1.2+np.abs(yy)*.9; s1=((d>8)&(d<11))|(d<3); reg=img[m-14:m+15,x+2:x+w-2]; reg[s1]=gold*.9
    img*=(1+.16*noise(151,2)[...,None]); h+=1.2*noise(152,2.2); save('books',img,h,.7,ro,mean=None)
def t_leaf():
    v=np.abs(((U*1.0)%1)-.5); r=np.sin((W*9+v*5)*TAU); c=1+.10*r+.12*noise(160,2); c=np.where(v<.02,1.35,c); save('leaf',np.stack([c*1.02,c,c*.8],2),r*.4,1.2,.5+.05*noise(161,1.5))
def savecut(name,im,rough=.6,nm=None): # im: RGBA picture (sRGB) drawn at 2x; colours bleed under the transparent parts
    a=np.asarray(im.resize((N,N),Image.LANCZOS),dtype=np.float32)/255; al=a[...,3]; c=np.where(a[...,:3]<=.04045,a[...,:3]/12.92,((a[...,:3]+.055)/1.055)**2.4); w=al**2+1e-6
    acc=c*w[...,None]; ws=w.copy()
    for s in (2,5,12,40): acc=acc+blur3(c*w[...,None],s)*.02; ws=ws+blur(w,s)*.02
    c=acc/ws[...,None]; c=c*(.5/ (c[al>.5].mean())); c=np.clip(c,0,1); s=np.where(c<=.0031308,c*12.92,1.055*np.power(np.maximum(c,1e-8),1/2.4)-.055)
    Image.fromarray((np.dstack([s,al])*255+.5).astype(np.uint8),'RGBA').save(f'{OUT}/{name}_a.webp',quality=88,method=6,exact=True)
    q=np.dstack([np.full((N,N),.5),np.full((N,N),.5)]) if nm is None else np.asarray(nm.resize((N,N),Image.LANCZOS),dtype=np.float32)[...,:2]/255
    Image.fromarray((np.dstack([q,np.full((N,N),rough)])*255+.5).astype(np.uint8)).save(f'{OUT}/{name}_n.webp',quality=88 if nm else 80); LAY.append(name)
def blur3(a,s): return np.dstack([nd.gaussian_filter(a[...,i],s) for i in range(a.shape[2])])
def blade(cx,cy,a,l,w,lob): # outline of one leaf from its stalk
    R=[];Lf=[]
    for i in range(25):
        t=i/24; b=math.sin(math.pi*t**.75)**.8*(1+.28*math.cos(TAU*lob*t+2.6)*(t>.12)) if lob else math.sin(math.pi*t**.8)
        x=cx+l*t*math.cos(a); y=cy+l*t*math.sin(a); R.append((x-w*b*math.sin(a),y+w*b*math.cos(a))); Lf.append((x+w*b*math.sin(a),y-w*b*math.cos(a)))
    return R,Lf
def t_leafc(): # sprays of leaves on a few twigs, with sky between them
    K=2048; im=Image.new('RGBA',(K,K),(0,0,0,0)); d=ImageDraw.Draw(im); nm=Image.new('RGB',(K,K),(128,128,128)); dn=ImageDraw.Draw(nm); rt=rs(303); r=rs(301); tw=[]; L=[]
    main=bez((K*.5,K*.98),(K*.46,K*.74),(K*.55,K*.46),(K*.47,K*.10),40); tw.append((main,9)); B=[]
    for i,(k,q,l) in enumerate([(6,-1,.40),(9,1,.44),(15,-1,.40),(18,1,.36),(24,-1,.34),(27,1,.29),(33,-1,.22),(35,1,.20)]):
        p=main[k]; o=main[k-2]; a=math.atan2(p[1]-o[1],p[0]-o[0])+q*(.92+.22*r.random()); e=(p[0]+K*l*math.cos(a),p[1]+K*l*math.sin(a)); m=((p[0]+e[0])/2+K*.03*q,(p[1]+e[1])/2-K*.02); t=bez(p,m,m,e,26); tw.append((t,6)); B.append((t,.25+.75*r.random()))
    B.append((main,.6))
    for t,z in B:
        n=len(t)
        for k in range(3,n,2):
            for q in (-1,1):
                if r.random()<.12: continue
                p=t[k]; o=t[k-1]; a=math.atan2(p[1]-o[1],p[0]-o[0])
                if k>5 and r.random()<.42:
                    b=a+q*(.7+.4*r.random()); l=K*(.05+.05*r.random()); e=(p[0]+l*math.cos(b),p[1]+l*math.sin(b)); tw.append(([p,e],3))
                    for j in range(4): u=.35+.65*j/3; L.append((z*.6+.4*r.random(),(p[0]+l*u*math.cos(b),p[1]+l*u*math.sin(b)),b+(1 if j%2 else -1)*(.3+.7*r.random())*(j<3)))
                else: L.append((z*.6+.4*r.random(),p,a+q*(.55+.6*r.random())))
        L.append((z,t[-1],a))
    for t,w in tw: d.line(t,fill=(84,72,54,255),width=w)
    L.sort(key=lambda q:q[0])
    for z,p,a in L:
        l=K*(.040+.026*r.random()); w=l*(.25+.07*r.random()); R,F=blade(p[0],p[1],a,l,w,0); g=.62+.50*r.random(); y=r.normal()*.04; c=lambda k:(int(np.clip(112*g*k*(1+y),0,255)),int(np.clip(128*g*k,0,255)),int(np.clip(76*g*k*(1-y),0,255)),255)
        if max(x for x,_ in R+F)>K-4 or min(x for x,_ in R+F)<4 or min(yy for _,yy in R+F)<4: continue
        d.polygon(R+F[::-1],fill=c(1)); m=[((x0+x1)/2,(y0+y1)/2) for (x0,y0),(x1,y1) in zip(R,F)]; d.polygon(R+m[::-1],fill=c(.88))
        tx,ty=rt.normal()*.42,rt.normal()*.42; px,py=-math.sin(a)*.18,math.cos(a)*.18; q=lambda e:(int(np.clip(128+127*(tx+e*px),0,255)),int(np.clip(128-127*(ty+e*py),0,255)),128); dn.polygon(R+m[::-1],fill=q(1)); dn.polygon(m+F[::-1],fill=q(-1)) # every leaf hangs at its own angle, folded a little along its rib
    savecut('leafc',im,.62,nm)
def t_wist(): # wisteria: long feathered leaves along two shoots, the leaflets in pairs and slightly folded (photograph ext 041)
    K=2048; im=Image.new('RGBA',(K,K),(0,0,0,0)); d=ImageDraw.Draw(im); nm=Image.new('RGB',(K,K),(128,128,128)); dn=ImageDraw.Draw(nm); rt=rs(913); r=rs(911); L=[]; tw=[]
    main=bez((K*.50,K*.99),(K*.47,K*.80),(K*.54,K*.62),(K*.50,K*.40),40); tw.append((main,9))
    for i,(k,q,l,an) in enumerate([(3,-1,.43,1.25),(5,1,.44,1.18),(12,-1,.46,1.02),(15,1,.45,.98),(23,-1,.43,.74),(27,1,.43,.70),(35,-1,.38,.34),(39,1,.37,.20)]):
        p=main[k]; o=main[k-2]; a=math.atan2(p[1]-o[1],p[0]-o[0])+q*an*(.92+.16*r.random()); l*=K*(.94+.12*r.random()); b=a-q*(.25+.25*r.random())*-1; e=(p[0]+l*.55*math.cos(a)+l*.45*math.cos(b),p[1]+l*.55*math.sin(a)+l*.45*math.sin(b)); m=(p[0]+l*.5*math.cos(a),p[1]+l*.5*math.sin(a)); t=bez(p,m,m,e,30); tw.append((t,5)); z=.2+.8*r.random(); n=9
        for j in range(n+1):
            u=.17+.80*j/n; f=u*(len(t)-1); c=int(f); c2=min(len(t)-1,c+1); x=t[c][0]+(t[c2][0]-t[c][0])*(f-c); y=t[c][1]+(t[c2][1]-t[c][1])*(f-c); g=math.atan2(t[c2][1]-t[max(0,c-1)][1],t[c2][0]-t[max(0,c-1)][0]); s=K*.074*(.80+.38*math.sin(math.pi*min(1,.18+u*.80)))
            if j==n: L.append((z+.02,(x,y),g+r.normal()*.08,s*1.12,z)); continue
            for w in (-1,1): L.append((z+.01*r.random(),(x,y),g+w*(.98-.22*u+r.normal()*.10),s*(.92+.16*r.random()),z))
    for t,w in tw: d.line(t,fill=(96,92,52,255),width=w)
    L.sort(key=lambda q:q[0])
    for _,p,a,l,z in L:
        w=l*(.205+.03*r.random()); R,F=blade(p[0],p[1],a,l,w,0); g=.66+.42*z+.10*r.random(); y=r.normal()*.03; c=lambda k:(int(np.clip(104*g*k*(1+y),0,255)),int(np.clip(130*g*k,0,255)),int(np.clip(66*g*k*(1-y),0,255)),255)
        if max(x for x,_ in R+F)>K-4 or min(x for x,_ in R+F)<4 or min(yy for _,yy in R+F)<4 or max(yy for _,yy in R+F)>K-4: continue
        d.polygon(R+F[::-1],fill=c(1)); m=[((x0+x1)/2,(y0+y1)/2) for (x0,y0),(x1,y1) in zip(R,F)]; d.polygon(R+m[::-1],fill=c(.86)); d.line(m,fill=c(1.16),width=3)
        tx,ty=rt.normal()*.34,rt.normal()*.34; px,py=-math.sin(a)*.24,math.cos(a)*.24; q=lambda e:(int(np.clip(128+127*(tx+e*px),0,255)),int(np.clip(128-127*(ty+e*py),0,255)),128); dn.polygon(R+m[::-1],fill=q(1)); dn.polygon(m+F[::-1],fill=q(-1))
    savecut('wist',im,.60,nm)
def t_bark(): # long fissures between corky plates
    a=.034*noise(171,1.6,1,3,hi=7); b=.10*noise(174,1.6,hi=8); f=np.zeros((N,N),np.float32)
    for m,o,g in ((13,0,1.),(21,.37,.6)):
        x=(U+a*(1 if o==0 else .7))*m+o; c=np.floor(x)%m; k=np.abs((x%1)-.5)*2; y=W*3+b+((c*.618)%1); q=np.abs((y%1)-.5)*2; f=np.maximum(f,g*np.clip((.93-k)/.42,0,1)**.6*np.clip((.97-q)/.16,0,1)**.5)
    n=noise(175,.9,1,5,lo=6,hi=90); r=np.clip(f+.10*n*f,0,1.3); c=.40+.72*r+.05*noise(176,2); w=noise(177,1.8,hi=20); save('bark',np.stack([c,c*(.985+.015*w),c*(.95+.03*w)],2),r*2.6+.25*n,3.0,.92)
def t_conic():
    K=1024; im=Image.new('RGBA',(K,K),(0,0,0,0)); d=ImageDraw.Draw(im); r=rs(302)
    def sprig(p0,a,l,w,g): # needles both sides of a twig
        n=int(l/4.2); x,y=p0
        for i in range(n):
            t=i/n; x+=l/n*math.cos(a); y+=l/n*math.sin(a); a+=.0018*(1 if math.cos(a)>0 else -1)
            for s in (-1,1):
                b=a+s*(.75+.25*r.random()); q=w*(1-.55*t)*(.8+.4*r.random()); k=g*(.75+.5*r.random()); d.line([(x,y),(x+q*math.cos(b),y+q*math.sin(b))],fill=(int(min(255,92*k)),int(min(255,122*k)),int(min(255,86*k)),255),width=4)
    J=[]
    for i in range(15):
        t=.06+.9*i/14; x=K*(.02+.94*t); y=K*(.5+.05*math.sin(t*3)); 
        for s in (-1,1): J.append((r.random(),(x,y),s*(1.05-.4*t)+r.normal()*.05,K*(.40*(1-t)**.8+.09)*(.75+.35*r.random())))
    J.sort(key=lambda q:q[0])
    for z,p,a,l in J:
        sprig(p,a,l,34,.6+.6*z)
        for k in (.35,.6,.82):
            q=(p[0]+l*k*math.cos(a),p[1]+l*k*math.sin(a))
            for s in (-1,1): sprig(q,a+s*.6,l*.34*(1.15-k),28,.65+.6*z)
    sprig((K*.01,K*.5),.02,K*.95,34,1.1); d.line([(0,K*.5),(K*.6,K*.53)],fill=(86,70,52,255),width=9); savecut('conic',im,.7)
def t_grass():
    f=noise(165,.7,1,.35,lo=20); m=noise(166,2.4); c=1+.22*f+.12*m; save('grass',np.stack([c*(1+.06*m),c,c*(.86-.05*m)],2),f*.9,2,.7)
def t_lawn(): # mown grass: one dark and one light pass of the mower per 3.25 m, pale lines at the edges of the light pass (measured in photograph 061)
    f=noise(165,.7,1,.35,lo=20); m=noise(166,2.4); wob=.010*noise(167,2.6,1,.5,hi=7)+.004*noise(168,1.2,1,.5,lo=6,hi=60); u=(U+wob)%1
    lite=ss(.44,.49,u)*(1-ss(.975,1.0,u))+(1-ss(0,.03,u)); lite=np.clip(lite,0,1); ln=np.exp(-((u-.545)/.028)**2)+np.exp(-((u-.93)/.028)**2); st=nd.uniform_filter1d(noise(169,.5,lo=30),90,axis=0,mode='wrap'); st/=st.std()
    c=(.76+.25*lite+.13*ln*(1+.4*st))*(1+.06*st*lite)*(1+.21*f+.03*m); pale=np.clip(ln*.5+.12*lite,0,1); dry=ss(.9,2.4,noise(170,1.6,lo=5,hi=60))*(0 if 'tex1k' in OUT else .3)
    col=np.stack([c*(1+.05*m+.10*pale+.30*dry),c*(1+.02*pale),c*(.86-.03*m+.22*pale)],2); save('lawn',col,f*.9,2,.7)
def t_gravel():
    D1,D2,I,n=voro((34,34),170); r=rs(171); t=(.65+.7*r.random(n))[I]; e=ss(0,.014,D2-D1); save('gravel',(t*(.45+.6*e))[...,None]*W3(1.02,1,.95),e*1.6,1.6,.7)
def t_cane():
    n=24; a=np.abs(np.sin(U*n*math.pi)); b=np.abs(np.sin(W*n*math.pi)); c1=np.abs(np.sin((U+W)*n*math.pi)); c2=np.abs(np.sin((U-W)*n*math.pi)); m=np.maximum.reduce([a>.86,b>.86,c1>.9,c2>.9]).astype(float); m=blur(m,.7); save('cane',.25+.95*m,m*2,1.4,.5)
def t_wicker():
    n=20; chk=((np.floor(U*n)+np.floor(W*n/2))%2); a=np.sin(W*n*3*math.pi)**2; b=np.sin(U*n*math.pi)**2; h=np.where(chk>0,a*b,a*.6*b+.2*b); save('wicker',.45+.75*h+.04*noise(175,1.5),h*2.4,1.6,.55)
# ---------- carved ornament. strips repeat along u; v covers the strip height
def orn(name,m,r=9,h2=None,k=2.0,dark=.42): h=relief(m,r)+(h2 if h2 is not None else 0); c=(1-dark*(1-ss(0,.45,blur(h,1.2))))*(1+.03*noise(180,1.6)); save(name,c,h*4,k*.7,.52)
def t_egg():
    d=Draw(); n=4
    for i in range(n):
        x=(i+.5)/n; p=[(x+.082*math.cos(t)*(1-.18*math.sin(t)),.47+.36*math.sin(t)) for t in np.linspace(0,TAU,50)]; d.poly([(x+.115*math.cos(t),.47+.45*math.sin(t)) for t in np.linspace(0,TAU,50)],255); d.poly([(x+.096*math.cos(t),.47+.40*math.sin(t)) for t in np.linspace(0,TAU,50)],0); d.poly(p,255); y=(i)/n; d.poly([(y,.12),(y+.02,.45),(y+.006,.62),(y+.018,.72),(y,.95),(y-.018,.72),(y-.006,.62),(y-.02,.45)],255)
    m=d.get(); m[:14]=1; m[-14:]=1; orn('egg',m,20,k=2.4)
def t_acan(): # running scroll with leaves
    d=Draw(); 
    for i in range(2):
        s=1 if i%2 else -1; cx=(i+.5)/2; d.line([(cx-.25+.5*t,.5+s*.36*math.cos(math.pi*(t*2-0))*.9) for t in np.linspace(0,1,60)],.028); d.line(spiral(cx,.5,.20,.035,-s*math.pi/2,1.35*s),.026,255,lambda t:1-.35*t); flower(d,cx,.5,.055,6)
        for a in np.linspace(0,TAU,7)[:-1]: x,y=cx+.17*math.cos(a),.5+.30*math.sin(a); d.poly(leaf(x,y,a+.9*s,.15,.085,5,.38,.8*s))
    m=d.get(); m[:12]=1; m[-12:]=1; orn('acan',m,8)
def t_bead():
    d=Draw(); n=8
    for i in range(n): x=(i+.5)/n; d.disc(x,.5,.038,255,.30); d.disc((i)/n+.012,.5,.008,255,.26); d.disc((i)/n-.012,.5,.008,255,.26)
    m=d.get(); m[:40]=1; m[-40:]=1; orn('bead',m,16)
def t_guil():
    d=Draw(); 
    for i in range(4): x=(i+.5)/4; d.disc(x,.5,.125,255,.42); d.disc(x,.5,.10,0,.335); flower(d,x,.5,.085,8); d.disc(x,.5,.02,0); d.disc(x,.5,.013); d.poly([(x+.125,.2),(x+.14,.12),(x+.11,.12)],255); d.poly([(x+.125,.8),(x+.14,.88),(x+.11,.88)],255)
    m=d.get(); m[:12]=1; m[-12:]=1; orn('guil',m,9)
def t_carv():
    d=Draw(); r=rs(190)
    for i in range(40): x,y,a=r.random(),r.random(),r.random()*TAU; d.poly(leaf(x,y,a,.24,.12,5,.4,r.random()*1.6-.8),0); d.poly(leaf(x+.006,y+.006,a,.21,.095,5,.4,r.random()*1.6-.8),255)
    for i in range(9): x,y=r.random(),r.random(); d.disc(x,y,.075,0); flower(d,x,y,.07,8); d.disc(x,y,.014)
    orn('carv',d.get(),8)
def t_strapw(): # plaster ceiling: thin double ribs in quatrefoils and diamonds
    d=Draw(); 
    def ring(p): d.line(p,.034,255); d.line(p,.012,0)
    for cx,cy in ((0,0),(.5,.5)): 
        P=[(cx+(.20+.055*math.cos(4*t))*math.cos(t),cy+(.20+.055*math.cos(4*t))*math.sin(t)) for t in np.linspace(0,TAU,120)]; ring(P)
    for cx,cy in ((.5,0),(0,.5)): ring([(cx-.17,cy),(cx,cy-.17),(cx+.17,cy),(cx,cy+.17),(cx-.17,cy)])
    for a,b in (((.22,.22),(.33,.33)),((.78,.22),(.67,.33)),((.22,.78),(.33,.67)),((.78,.78),(.67,.67))): ring([a,b])
    for cx,cy in ((0,0),(.5,.5),(.5,0),(0,.5)): flower(d,cx,cy,.07,8); d.disc(cx,cy,.016,0)
    m=d.get(); h=relief(m,6); c=1-.10*(1-ss(0,.5,blur(h,2)))-.10*ss(.02,.3,blur(m,5))*(1-m); save('strapw',c,h*5,1.6,.55)
def t_trac(): # blind Gothic tracery, two lights per tile
    d=Draw(); d.poly([(0,0),(1,0),(1,1),(0,1)],255)
    for i in range(2):
        x0=i/2+.045; x1=(i+1)/2-.045; c=(x0+x1)/2; w=(x1-x0); d.poly([(x0,1.2),(x0,.42)]+[(x1-w*1.0*math.cos(t),.42-w*1.0*math.sin(t)) for t in np.linspace(0,1.047,14)]+[(x0+w*math.cos(t),.42-w*math.sin(t)) for t in np.linspace(1.047,0,14)]+[(x1,1.2)],0,False)
        for s in (1,-1): d.line([(c+s*w*.5,.47),(c+s*w*.30,.40),(c+s*w*.16,.45),(c+s*w*.02,.30)],.018,255); 
    for x in (.0,.5,1.0): d.disc(x,.07,.075,0); [d.disc(x+.034*math.cos(a),.07+.034*math.sin(a),.03,0) for a in (0,1.57,3.14,4.71)]; [d.line([(x,.07),(x+.075*math.cos(a),.07+.075*math.sin(a))],.014) for a in (.785,2.356,3.927,5.498)]
    m=d.get(); orn('trac',m,9)
def t_linen():
    p=np.zeros((N,N)); f=np.abs(((U*5)%1)-.5)*2; e=.06*np.sin(U*10*TAU)+0; top=ss(.07+e*.5,.10+e*.5,W)*ss(.07+e*.5,.10+e*.5,1-W); h=(f**.7)*top*1.6; save('linen',.72+.35*ss(0,1,h),h*9,.55,.5)
# ---------- cloths and stencils of single rooms
def t_smoke(): # Smoking Room paper, has a file of its own
    import smokepaper; smokepaper.draw()
def t_gleaf(): # squares of gold leaf
    r=rs(181); n=4; img=np.ones((N,N,3))*hexc(0xb98a34); h=np.zeros((N,N)); q=N//n
    for i in range(n):
        for j in range(n): v=.82+.36*r.random(); img[i*q:(i+1)*q,j*q:(j+1)*q]*=v; img[i*q:(i+1)*q,j*q:(j+1)*q]*=np.array([1,1-.06*r.random(),1-.12*r.random()]); img[i*q:i*q+3,j*q:(j+1)*q]*=1.22; img[i*q:(i+1)*q,j*q:j*q+3]*=.8
    save('gleaf',img*(1+.16*noise(182,1.6)[...,None]),h+.12*noise(183,1.8),.8,.36,mean=None)
def t_swag(): # Salon ceiling: crimson flower scrolls on old gold
    r=rs(161); m=np.zeros((N,N)); d=Draw()
    for i in range(49):
        x,y=(i%7+.5+.5*((i//7)%2)+.25*r.normal()*.6)/7,(i//7+.5+.25*r.normal()*.6)/7; a=r.random()*TAU; k=1 if r.random()<.5 else -1; p=spiral(x,y,.012,.078,a,1.25*k,40); d.line(p,.011); q=p[-1]; e=a+1.25*k*TAU
        for t in range(6): z=p[8+t*5]; b=a+1.25*k*TAU*(8+t*5)/40; d.poly(leaf(z[0],z[1],b+(1.1 if t%2 else -1.1)*k,.05,.024,3,.3,.4*k),255)
        flower(d,x,y,.030,6); d.disc(x,y,.007,0)
    for i in range(80): x,y=r.random(),r.random(); d.poly(leaf(x,y,r.random()*TAU,.055,.024,3,.3,.3),255)
    m=d.get(); fold=.06*noise(162,2.2)[...,None]; save('swag',mix(np.ones((N,N,3))*hexc(0xb99a5e)*(1+.05*noise(163,1.5)[...,None]),hexc(0x7c1f26),m)*(1+fold),relief(m,3)*.4+np.sin(W*150*TAU)*.12,1.2,.75,mean=None)
def t_verd(): # Salon chairs: blue and olive foliage on ivory
    r=rs(165); img=np.ones((N,N,3),dtype=np.float32)*hexc(0xcfc3a0)*(1+.05*noise(166,1.6)[...,None]); H=np.zeros((N,N))
    for c,n,s in ((0xa8a27c,60,.085),(0x7f8a68,50,.08),(0x8fa0a4,40,.075),(0x50688c,60,.07),(0x2f4468,46,.06),(0xe0d8bc,30,.05),(0x5a5a3c,24,.05)):
        d=Draw()
        for i in range(n):
            cx,cy=r.random(),r.random(); a=r.random()*TAU
            if c in (0x50688c,0x2f4468): cx,cy=[(.27,.3),(.75,.78)][i%2]; cx+=r.normal()*.10; cy+=r.normal()*.12
            for k in range(3): d.poly(leaf(cx,cy,a+k*.7-.7,s*(.7+.6*r.random()),s*.5,4,.35,r.random()-.5))
        m=d.get(); img=mix(img,hexc(c),m); H=np.maximum(H,m)
    d=Draw(); [d.line([(x,y),(x+.01,y+.10),(x-.012,y+.24)],.016) for x,y in ((.27,.3),(.75,.78))]; img=mix(img,hexc(0x3a3428),d.get()*.8); st=np.sin(U*120*TAU)*.5+.5; save('verd',img*(.9+.2*st[...,None]),st*.5+H*.3,1.2,.8,mean=None)
def t_sten(): # eight painted bands side by side, each 1/8 of the tile: joists, beams and friezes
    img=np.ones((N,N,3),dtype=np.float32)*.5; w=1/8
    def put(d,c):
        nonlocal img; img=mix(img,hexc(c),d.get())
    def fill(i,c,a=0,b=1): d=Draw(); d.poly([((i+a)*w,0),((i+b)*w,0),((i+b)*w,1),((i+a)*w,1)],255,False); put(d,c)
    B=[(0xe2d3aa,0),(0xdccfa4,0),(0xb4524a,0),(0xa2343a,0),(0xd8c898,0),(0x6a5c38,0),(0xc39a48,0),(0x2f4a6e,0)]
    for i,(c,_) in enumerate(B): fill(i,c)
    for i in (0,1): [fill(i,0x2a1c14,*q) for q in ((0,.07),(.93,1))]; [fill(i,0xc49a3c,*q) for q in ((.07,.13),(.87,.93))]
    # 0 wavy leaf scroll in dark teal ; 1 green squares with rosettes, red ticks
    d=Draw(); c=.5*w; d.line([(c+.022*math.sin(t*TAU*4),t) for t in np.linspace(0,1,160)],.007); [d.poly(leaf(c+.018*math.sin(k/16*TAU*4),k/16,(.5 if k%2 else math.pi-.5)+.9,.055,.026,4,.3,.3)) for k in range(16)]; put(d,0x1f4a4c); d=Draw(); [d.disc(c+(.022 if k%2 else -.022),(k+.5)/8,.008) for k in range(8)]; put(d,0xb24a30)
    c=1.5*w; d=Draw(); [d.poly([(c-.033,y-.05),(c+.033,y-.05),(c+.033,y+.05),(c-.033,y+.05)]) for y in (.125,.375,.625,.875)]; put(d,0x8fb092); d=Draw(); [flower(d,c,y,.03,8) for y in (.125,.375,.625,.875)]; put(d,0x20484a); d=Draw(); [d.poly([(c+o-.005,y-.035),(c+o+.005,y-.035),(c+o+.005,y+.035),(c+o-.005,y+.035)]) for y in (0,.25,.5,.75) for o in (-.018,.018)]; put(d,0xb24a30)
    # 2 beam: rope edges, dark arabesque on salmon
    for a in (.05,.95):
        d=Draw(); d.poly([((2+a-.045)*w,0),((2+a+.045)*w,0),((2+a+.045)*w,1),((2+a-.045)*w,1)],255,False); put(d,0xe8dcb8); d=Draw(); [d.poly([((2+a-.045)*w,(k+0)/40),((2+a+.045)*w,(k+.45)/40),((2+a+.045)*w,(k+.95)/40),((2+a-.045)*w,(k+.5)/40)]) for k in range(40)]; put(d,0x241812)
    c=2.5*w; d=Draw(); 
    for k in range(6):
        y=(k+.5)/6
        for s in (1,-1): d.line(spiral(c+s*.02,y,.004,.022,math.pi/2,1.3*s,30),.0045); d.line(spiral(c+s*.02,y+1/12,.003,.014,-math.pi/2,-1.2*s,24),.004)
        flower(d,c,y+1/12,.014,4)
    put(d,0x4a1a18)
    # 3 crimson frieze with leaf scroll ; 4 billets ; 5 olive with gold trefoils ; 6 gold with green leaves ; 7 blue with gold lilies
    c=3.5*w; d=Draw(); d.line([(c+.026*math.sin(t*TAU*3),t) for t in np.linspace(0,1,160)],.006); [d.poly(leaf(c+.026*math.sin((k+.3)/12*TAU*3),(k+.3)/12,(0 if (k//2)%2 else math.pi)+.8*(k%2),.045,.022,3,.3,.4)) for k in range(12)]; put(d,0x3c1216); fill(3,0x2a1612,0,.05); fill(3,0x2a1612,.95,1)
    for a,b,o in ((0,.34,0),(.34,.67,.5),(.67,1,0)):
        for j,cc in enumerate((0x7f9c78,0x5a3a24)): 
            d=Draw(); [d.poly([((4+a)*w,(k+o+j*.5)/12),((4+b)*w,(k+o+j*.5)/12),((4+b)*w,(k+o+j*.5+.5)/12),((4+a)*w,(k+o+j*.5+.5)/12)]) for k in range(12)]; put(d,cc)
    d=Draw(); [flower(d,(5.5 + (.18 if k%2 else -.18))*w,(k+.5)/12,.020,3,255,1.57 if k%2 else -1.57,.8) for k in range(12)]; [d.line(bez(((5.5+(.18 if k%2 else -.18))*w,(k+.5)/12),((5.5)*w,(k+.8)/12),((5.5)*w,(k+1.0)/12),((5.5+(-.18 if k%2 else .18))*w,(k+1.5)/12)),.005) for k in range(12)]; put(d,0xc49a48)
    d=Draw(); [d.poly(leaf(6.5*w,(k+.1)/6,1.57+s*.75,.085,.04,4,.3,s*.4)) for k in range(6) for s in (1,-1)]; put(d,0x4a6a42); d=Draw(); [flower(d,6.5*w,(k+.55)/6,.016,5) for k in range(6)]; put(d,0x8c2c2a)
    d=Draw(); [(d.poly(leaf(7.5*w,(k+.2)/6,1.57+q,.085-abs(q)*.02,.03,0,0,q*.8))) for k in range(6) for q in (-.9,0,.9)]; put(d,0xd0a850)
    save('sten',img*(1+.05*noise(167,1.6)[...,None]),None,0,.72,mean=None)
def big_mask(k=1.0): # dense flowers, palmette and scrolled leaves on a vertical axis (Louis XV Room, Damask Room)
    d=Draw(); r=rs(301)
    for a in np.linspace(-1.35,1.35,9): d.poly(leaf(.5,.27,-math.pi/2+a,.23-.05*abs(a),.062,4,.3,.25*a))
    for a in np.linspace(-1.2,1.2,7): d.poly(leaf(.5,.80,-math.pi/2+a*1.25,.17-.02*abs(a),.05,4,.3,.2*a))
    d.poly([(.5+.055*math.cos(t),.40+.095*math.sin(t)) for t in np.linspace(0,TAU,40)])
    for x,y,q in ((.20,.20,.135),(.155,.665,.13),(.36,.545,.085),(.0,.92,.105),(.0,.42,.10),(.335,.93,.075)):
        flower(d,x,y,q,7,255,x*9,.8); [d.poly(leaf(x,y,b+x*7,q*1.75,q*.55,4,.35,.4)) for b in np.linspace(0,TAU,6)[:-1]]
    for P,w in (((.46,.44),(.36,.40),(.30,.30),(.23,.22)),.022),(((.46,.42),(.38,.56),(.26,.50),(.17,.62)),.022),(((.5,.80),(.38,.86),(.30,.72),(.17,.68)),.02),(((.155,.69),(.12,.80),(.05,.80),(.0,.90)),.02),(((.20,.22),(.12,.30),(.04,.30),(.0,.40)),.02): d.line(bez(*P),w)
    for i in range(30): x,y=r.random()*.5,r.random(); d.poly(leaf(x,y,r.random()*TAU,.105,.042,4,.32,.5))
    m=mirror(d.get()); e=Draw()
    for x,y,q in ((.20,.20,.135),(.155,.665,.13),(.36,.545,.085),(.0,.92,.105),(.0,.42,.10),(.335,.93,.075)):
        e.disc(x,y,q*.17)
        for t in range(7): b=TAU*t/7+x*9; e.line([(x+q*.30*math.cos(b),y+q*.30*math.sin(b)),(x+q*.72*math.cos(b),y+q*.72*math.sin(b))],.0055)
    for k2 in range(-3,4): e.line([(.5-.05,.40+k2*.026-.03),(.5+.05,.40+k2*.026+.03)],.005); e.line([(.5-.05,.40+k2*.026+.03),(.5+.05,.40+k2*.026-.03)],.005)
    return np.clip(m-mirror(e.get()),0,1)
def t_louis(): # Louis XV Room: burgundy cut velvet on cream silk
    m=big_mask(); g=np.sin(W*150*TAU)*.04; save('louis',mix(np.ones((N,N,3))*hexc(0xd8c79c)*(1+g[...,None]),hexc(0x4e1220)*(1+.12*noise(303,.7,lo=50)[...,None]),blur(m,.5)),relief(m,4)+m*noise(304,.4,lo=60)*.07,2.0,.5+.32*m,mean=None)
def t_damf(): # Damask Room: the same drawing, tone in tone
    m=big_mask(); w=np.sin((U*150)*TAU)*.5+.5; w2=np.sin((W*150)*TAU)*.5+.5; save('damf',.80+.46*blur(m,.6)+.03*noise(305,1.5),relief(m,5)*.5+m*w2*.12+(1-m)*w*.12,1.4,np.clip(.64-.26*m,0,1))
def t_chipd(): # Chippendale Room: large cream scrolls of leaves, closely set, green only in the gaps between them (films of 1988-95). Mirrored, with half drop
    n=N*3; im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im); r=rs(327)
    def discs(L,grow,v): # L: x, y, r in units of the tile; wraps round and is mirrored
        for x,y,q in L:
            q=(q+grow)*n
            if q<=0: continue
            for sx in (1,-1):
                for ox,oy in ((0,0),(.5,.5)):
                    cx=((.5+sx*(x-.5)+ox)%1)*n; cy=((y+oy)%1)*n
                    for i in (-n,0,n):
                        for j in (-n,0,n):
                            if -q<cx+i<n+q and -q<cy+j<n+q: d.ellipse((cx+i-q,cy+j-q,cx+i+q,cy+j+q),fill=v)
    def scroll(x,y,a,R,turn,w,lobes=7): # a leaf rolled up at its end: stem first, round lobes on the outer side
        T=np.linspace(0,1,70); th=a+turn*T**1.25*4.6; st=R*(1-.80*T)*.075; px=x+np.cumsum(np.cos(th)*st); py=y+np.cumsum(np.sin(th)*st); wd=w*(.35+.95*np.sin(math.pi*np.clip(T*1.06,0,1))**.8)
        L=[(p,q,k) for p,q,k in zip(px,py,wd)]; s=-np.sign(turn); LB=[]
        for i in range(lobes): k=int(8+i*52/lobes); nx,ny=-math.sin(th[k])*s,math.cos(th[k])*s; LB+=[(px[k]+nx*wd[k]*(.7+.22*m)+math.cos(th[k])*wd[k]*.16*m,py[k]+ny*wd[k]*(.7+.22*m)+math.sin(th[k])*wd[k]*.16*m,wd[k]*(.52-.07*m)) for m in range(4)]
        discs(L+LB,.0065,0); discs(L+LB,0,255); discs([(p,q,.0030) for p,q in zip(px[4:56],py[4:56])],0,0)
    G=[(.50,.42,-1.9,.30,-1,.034),(.50,.30,-2.6,.22,1,.028),(.33,.55,2.4,.26,-1,.032),(.12,.16,.4,.24,1,.030),(.40,.05,3.3,.24,1,.030),(.22,.36,2.9,.20,1,.026),(.30,.80,-.6,.18,-1,.024)]
    for q in G: scroll(*q)
    for x,y,q in ((.5,.12,.040),(.5,.47,.030)): # palmettes on the axis
        for a in (-1.15,-.75,-.36,0): L=[(x+math.sin(a)*q*t*2.1,y-math.cos(a)*q*t*2.1,q*(.16+.24*t)) for t in np.linspace(.2,1,9)]; discs(L,.005,0); discs(L,0,255)
        discs([(x,y,q*.5)],.005,0); discs([(x,y,q*.5)],0,255)
    m=blur(np.asarray(im.resize((N,N),Image.LANCZOS),dtype=np.float32)/255,.5); s=np.sin((U*150)*TAU)*.5+.5
    save('chipd',mix(np.ones((N,N,3))*hexc(0x9ca68c),hexc(0xe6e2ce),m)*(1+.05*(s-.5)+.03*noise(321,1.4))[...,None],relief(m,4)*.4,1.0,.62-.14*m,mean=None)
def _paper(name,base,draw,wash=.03,seed=340): # small repeating drawing on a plain ground: draw(d,n,at) paints in sRGB on a picture twice as large as the tile, at() repeats round the edges
    n=N*2; im=Image.new('RGB',(n,n),base); d=ImageDraw.Draw(im); draw(d,n); c=np.asarray(im.resize((N,N),Image.LANCZOS),dtype=np.float32)/255; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    save(name,c*(1+wash*noise(seed,1.4))[...,None],None,1.0,.75,mean=None)
def t_sewp(): # sewing room: pale trefoils in close rows on olive brown (film of 2019)
    def dr(d,n):
        k=6; e=n/k
        for i in range(-1,k+1):
            for j in range(-1,2*k+1):
                x=(i+.5*(j%2)+.25)*e; y=(j+.5)*e/2*1.0; q=e*.105
                for a in (-math.pi/2,math.pi*.12,math.pi*.88): d.ellipse((x+1.25*q*math.cos(a)-q,y+1.25*q*math.sin(a)-q,x+1.25*q*math.cos(a)+q,y+1.25*q*math.sin(a)+q),fill=(214,202,164))
                d.line((x,y,x,y+2.5*q),fill=(214,202,164),width=max(2,int(q*.45)))
    _paper('sewp',(132,122,88),dr)
def t_hkp(): # housekeeper's room, fourth floor: small nosegays in pale ovals on old rose
    def dr(d,n):
        k=3; e=n/k
        for i in range(-1,k+1):
            for j in range(-1,2*k+1):
                x=(i+.5*(j%2)+.25)*e; y=(j+.5)*e/2; w=e*.13; h=e*.19
                for t in np.linspace(0,TAU,26)[:-1]: X0=x+w*math.cos(t); Y0=y+h*math.sin(t); d.ellipse((X0-3,Y0-3,X0+3,Y0+3),fill=(178,140,122))
                d.ellipse((x-w*.86,y-h*.88,x+w*.86,y+h*.88),fill=(208,178,164))
                for a in np.linspace(.4,2.7,6): d.line((x,y+h*.1,x+w*.62*math.cos(a),y+h*.1+h*.55*math.sin(a)),fill=(112,118,84),width=4)
                for u,v,q,c in ((-.3,-.25,.16,(178,72,70)),(.28,-.3,.15,(196,96,84)),(0,-.02,.2,(170,58,62)),(0,-.52,.12,(214,140,96))): d.ellipse((x+u*w-q*w*1.3,y+v*h-q*w*1.3,x+u*w+q*w*1.3,y+v*h+q*w*1.3),fill=c)
                x2=x+e*.5; d.ellipse((x2-5,y-5,x2+5,y+5),fill=(176,110,98))
    _paper('hkp',(203,170,158),dr,seed=341)
def t_clwp(): # Claude Room: outlined foliage on blue
    r=rs(311); m=np.zeros((N,N))
    def ol(P,w=.0042): d.line(P+P[:1],w)
    d=Draw()
    for cx,cy in ((.5,.26),(0,.76)):
        for a in np.linspace(-1.5,1.5,9): ol(leaf(cx,cy+.05,-math.pi/2+a,.22,.07,4,.35,.3*a))
        [ol([(cx+q*math.cos(t),cy+.05+q*1.2*math.sin(t)) for t in np.linspace(0,TAU,26)[:-1]]) for q in (.03,.05)]
        for sg in (1,-1):
            for a,l,qx,qy in ((.5,.17,.05,.12),(1.2,.17,.04,.13),(-.1,.17,.12,.02),(2.1,.12,.03,.15),(.2,.15,.20,.16),(1.1,.13,.20,.18)): ol(leaf(cx+sg*qx,cy+qy,a if sg>0 else math.pi-a,l,.062,5,.36,.4*sg))
            d.line(bez((cx,cy+.1),(cx+sg*.10,cy+.22),(cx+sg*.24,cy+.16),(cx+sg*.25,cy-.02)),.005)
    for x,y in ((.25,.02),(.25,.52),(.25,.27),(.25,.77)):
        for k in range(8): ol(leaf(x,y,TAU*k/8,.068,.05,0)); 
        d.disc(x,y,.012)
    for i in range(64): ol(leaf(r.random()*.5,r.random(),r.random()*TAU,.09+.05*r.random(),.055,4,.35,.5))
    for i in range(16): x,y,a=r.random()*.5,r.random(),r.random()*TAU; d.line(bez((x,y),(x+.1*math.cos(a),y+.1*math.sin(a)),(x+.18*math.cos(a+1.2),y+.18*math.sin(a+1.2)),(x+.2*math.cos(a+2),y+.2*math.sin(a+2))),.0045)
    m=np.clip(mirror(d.get()),0,1); save('clwp',mix(np.ones((N,N,3))*hexc(0x55676f)*(1+.06*noise(312,1.5)[...,None]),hexc(0xcfcab4),blur(m,.5)*.86),m*.12,1,.7,mean=None)
def t_geo(): # Tyrolean Room: a trellis of small lozenges on the slant, joined into chains, a flower in each; cream on olive (photograph int 391)
    n=9; q=1/n; d=Draw(); f=Draw(); o=Draw()
    for j in range(2*n):
        for i in range(n):
            cx,cy=(i+.5*(j%2)+.25)*q,(j*.5+.25)*q; R0=.375*q
            d.poly([(cx+R0*(abs(math.cos(t))**1.15*(1 if math.cos(t)>0 else -1))*(1+.10*math.sin(4*t+.6)),cy+R0*(abs(math.sin(t))**1.15*(1 if math.sin(t)>0 else -1))*(1+.10*math.sin(4*t+.6))) for t in np.linspace(0,TAU,49)[:-1]])
            d.line([(cx+.16*q,cy+.16*q),(cx+.34*q,cy+.34*q)],.016)                                  # link to the next one down the slant
            o.line([(cx-.27*q,cy+.02*q),(cx-.10*q,cy-.17*q),(cx+.03*q,cy-.27*q)],.0062); o.line([(cx+.27*q,cy-.02*q),(cx+.10*q,cy+.17*q),(cx-.03*q,cy+.27*q)],.0062)   # the two hooks inside
            for k in range(4): a0=TAU*k/4+.35; f.disc(cx+.075*q*math.cos(a0),cy+.075*q*math.sin(a0),.062*q)
    m=blur(d.get(),.7); c=mix(np.ones((N,N,3))*hexc(0x978a60)*(1+.04*noise(321,1.5)[...,None]),hexc(0xe2d8ba),m*.9); c=mix(c,hexc(0x85794f),blur(np.maximum(f.get(),o.get()*.8),.6)*.8); save('geo',c,m*.06,1,.65,mean=None)
def t_stove(): # stove tiles, 2 x 2: bunches of flowers on white faience
    img=np.ones((N,N,3))*hexc(0xece6d8); H=np.zeros((N,N)); r=rs(331)
    def put(d,c,k=1.0): nonlocal img,H; m=blur(d.get(),.6)*k; img=mix(img,hexc(c),m)
    for i in range(2):
        for j in range(2):
            cx,cy=(i+.5)/2,(j+.5)/2; g=Draw(); st=Draw()
            for k in range(9): a=-math.pi/2+(r.random()-.5)*3.4; l=.15+.06*r.random(); st.line(bez((cx,cy+.14),(cx+.02*math.cos(a),cy+.08),(cx+l*.6*math.cos(a),cy+.03+l*.5*math.sin(a)),(cx+l*math.cos(a),cy+.02+l*math.sin(a))),.0035); g.poly(leaf(cx+l*.55*math.cos(a),cy+.04+l*.5*math.sin(a),a+(r.random()-.5)*2,.10,.04,4,.3,.4))
            put(st,0x5c6c3a); put(g,0x64793e)
            for k in range(17):
                a=r.random()*TAU; l=.125*math.sqrt((k+.4)/17); x,y=cx+l*math.cos(a),cy-.02+l*.95*math.sin(a); q=.022+.018*r.random(); c=[0x7c2036,0x5a3a7c,0x8e4a30,0xc48a34,0x96405e,0x48406e][k%6]; f=Draw(); flower(f,x,y,q,6,255,a,.8); put(f,c); f=Draw(); flower(f,x,y,q*.6,5,255,a+.5,.8); put(f,[0xb04860,0x8a6cb0,0xc87850,0xe8c868,0xc87a92,0x7468a4][k%6],.8); f=Draw(); f.disc(x,y,q*.16); put(f,0xe0b850)
            ln=Draw(); x0,x1,y0,y1=i/2+.008,(i+1)/2-.008,j/2+.03,(j+1)/2-.03
            for yy in (y0,y1): ln.line([(x0,yy),(x1,yy)],.004); 
            put(ln,0x6a3850)
            gp=Draw()
            for (a0,b0),(a1,b1) in (((i/2,0),(i/2,1)),((0,j/2),(1,j/2))): gp.line([(a0,b0),(a1,b1)],.006)
            put(gp,0xb8ae9a); H=np.maximum(H,gp.get())
    save('stove',img*(1+.03*noise(332,1.8)[...,None]),-H*.6+.06*noise(333,1.8),1.2,.3,mean=None)
# ---------- the front loggia: shafts with diamonds or interlaced bands round fleurs-de-lis, panels with a candelabrum (photographs ext 004, 171, 193). Drawn in metres, then squeezed into the square layer
class Cv:
    def __init__(s,W,H,P=1100): s.W,s.H=W,H; s.k=P*2; s.im=Image.new('L',(round(W*s.k),round(H*s.k)),0); s.d=ImageDraw.Draw(s.im)
    def poly(s,p,v=255):
        for ox in (-1,0,1):
            for oy in (-1,0,1):
                P=[((a+ox*s.W)*s.k,(b+oy*s.H)*s.k) for a,b in p]; xs=[a for a,_ in P]; ys=[b for _,b in P]
                if max(xs)<0 or min(xs)>s.im.width or max(ys)<0 or min(ys)>s.im.height: continue
                s.d.polygon(P,fill=v)
    line=Draw.line; disc=Draw.disc
    def save(s,name,deep=.013,r=.006,dirt=.34,seed=700,mul=None):
        m=np.asarray(s.im.resize((s.im.width//2,s.im.height//2),Image.LANCZOS),dtype=np.float32)/255; px=s.k/2; t=np.tile(m>.5,(3,3)); h,w=m.shape; e=nd.distance_transform_edt(t)[h:2*h,w:2*w]/px; hh=np.sqrt(np.clip(e/r,0,1))*m
        f=nd.gaussian_filter(np.where(m>.5,1.,0.),.008*px,mode='wrap'); c=1-dirt*(1-ss(.05,.7,nd.gaussian_filter(hh,.0012*px,mode='wrap')))-.10*(1-f)*(m>.5)
        q=lambda a:np.asarray(Image.fromarray(a.astype(np.float32),'F').resize((N,N),Image.LANCZOS)); H=q(hh)*deep; gx=(np.roll(H,-1,1)-np.roll(H,1,1))*.5*N/s.W*.9; gy=(np.roll(H,-1,0)-np.roll(H,1,0))*.5*N/s.H*.9; l=np.sqrt(gx*gx+gy*gy+1); global nrm; old=nrm; nrm=lambda *_:(-gx/l,gy/l)
        try: save(name,q(c)*(1+.035*noise(seed,1.7))*(1 if mul is None else mul()),H,1,.72)
        finally: nrm=old
def fleurlis(d,x,y,h): # (x, y) = the band; y goes down
    P=lambda L:[(x+a*h,y+b*h) for a,b in L]
    d.poly(P(bez((0,-.60),(.05,-.48),(.19,-.36),(.10,-.02),10)+bez((-.10,-.02),(-.19,-.36),(-.05,-.48),(0,-.60),10)))
    for s in (1,-1):
        d.line(P(bez((s*.07,-.02),(s*.12,-.34),(s*.44,-.46),(s*.43,-.17),14)),.15*h,255,lambda t:.55+.45*math.sin(math.pi*min(1,t*1.1))); d.disc(x+s*.355*h,y-.155*h,.092*h); d.disc(x+s*.355*h,y-.155*h,.03*h,0)
        d.line(P(bez((s*.05,.08),(s*.07,.24),(s*.20,.30),(s*.27,.18),10)),.09*h)
    d.line(P([(-.20,.05),(.20,.05)]),.028*h,0); d.poly(P([(-.19,-.01),(.19,-.01),(.19,.09),(-.19,.09)])); d.line(P([(-.19,.04),(.19,.04)]),.022*h,0); d.poly(P(bez((0,.36),(.03,.28),(.10,.22),(.06,.09),6)+bez((-.06,.09),(-.10,.22),(-.03,.28),(0,.36),6)))
def t_fleur():
    W0,H0=.392,.29; d=Cv(W0,H0); w=W0/2
    for i in range(-3,6):
        for s in (1,-1): d.line([((i+.5)*w-s*w,-H0),((i+.5)*w+s*w,H0)],.0165)
    for i in range(2):
        fleurlis(d,(i+.5)*w,H0*.5+.020,.138); x,y=i*w,0
        for a in (.0,1.5708,3.1416,4.7124): d.poly(leaf(x+.012*math.cos(a),y+.012*math.sin(a),a,.040 if a in (0,3.1416) else .072,.022,0)); 
        for a in (.86,2.28,4.0,5.42): u,v=x+.034*math.cos(a),y+.040*math.sin(a); d.disc(u,v,.0125); d.disc(u,v,.0042,0)
        d.disc(x,y,.0125); d.disc(x,y,.005,0)
    d.save('fleur',.014,.006,.50)
def t_knot():
    cw,ch=.19,.22; W0,H0=cw*2,ch*2; d=Cv(W0,H0); w=cw/2; A=w/2+.0125; n=4
    X0=lambda i,y:i*w+w/2+(1 if i%2==0 else -1)*A*math.cos(TAU*y/ch)
    seg=lambda i,a,b,k=60:[(X0(i,a+(b-a)*t/k),a+(b-a)*t/k) for t in range(k+1)]
    def band(p): d.line(p,.026,0); d.line(p,.0205); d.line(p,.0022,60)
    for i in range(n):
        for j in range(2): fleurlis(d,(i+1)*w,(j+(.5 if i%2==0 else 0))*ch+.020,.128)
    for i in range(n): band(seg(i,-.02,H0+.02,240))
    yc=math.acos(min(1,(w/2)/A))/TAU*ch
    for i in range(n):
        for j in range(3):
            y=(j+(0 if i%2==0 else .5))*ch # strands i and i+1 meet here
            band(seg(i,y-yc-.016,y-yc+.016,12)); band([(a+w,b) for a,b in [(X0(i+1,q)-w,q) for q in np.linspace(y+yc-.016,y+yc+.016,12)]])
    d.save('knot',.015,.006,.50)
def t_arab(): # two storeys of a candelabrum: leaf mask, vase, scrolls, bowl, urn with handles, palmette
    W0,H0=.27,1.0; d=Cv(W0,H0); c=W0/2; P=lambda L,z0=0:[(c+a,H0-(z0+b)) for a,b in L]
    def rev(L,z0): R=[]; [R.extend(bez(*L[i:i+4],8)) for i in range(0,len(L)-3,3)]; d.poly(P(R,z0)+P([(-a,b) for a,b in R],z0)[::-1])
    def lf(x,z,a,l,w,n=4,curl=0):
        for s in (1,-1): d.poly([(c+s*u,H0-v) for u,v in leaf(x,z,a,l,w,n,.35,curl)])
    def sc(x,z,r0,r1,a,turn,w=.011):
        for s in (1,-1): p=[(c+s*u,H0-v) for u,v in spiral(x,z,r0,r1,a,turn)]; d.line(p,w,255,lambda t:1-.45*t); d.disc(p[-1][0],p[-1][1],.0095); d.disc(p[-1][0],p[-1][1],.0035,0)
    def bar(z,w,h): d.poly(P([(-w,z),(w,z),(w,z+h),(-w,z+h)]))
    lf(.004,.02,.55,.115,.062,5,.9); lf(.0,.045,1.15,.085,.045,4,.5); d.disc(c,H0-.055,.021); d.disc(c-.008,H0-.06,.0038,0); d.disc(c+.008,H0-.06,.0038,0); bar(.112,.062,.009); bar(.126,.040,.007)
    rev([(.018,.0),(.022,.02),(.078,.03),(.072,.085),(.066,.12),(.022,.12),(.030,.15)],.135); d.line(P([(-.066,.226),(.066,.226)]),.004,0); [d.line(P([(x*.3,.15),(x,.215)]),.004,0) for x in (-.045,-.022,0,.022,.045)]; bar(.284,.046,.009)
    sc(.066,.345,.047,.010,-2.3,1.55,.013); lf(.086,.300,-.35,.045,.026,3); lf(.002,.296,1.5708,.085,.030,4); lf(.012,.300,1.0,.055,.022,3)
    bar(.392,.020,.007); rev([(.012,.0),(.020,.018),(.090,.012),(.098,.045)],.400); bar(.445,.102,.009); d.line(P(bez((-.092,.44),(-.05,.392),(.05,.392),(.092,.44),20)),.0,0)
    for s in (1,-1): d.line([(c+s*u,H0-v) for u,v in bez((.095,.440),(.118,.415),(.112,.375),(.098,.345),12)],.005); [d.disc(c+s*(.112-.0045*i),H0-(.402-.018*i),.0062) for i in range(4)]
    lf(.0,.458,1.5708,.115,.042,5); lf(.012,.458,1.05,.115,.036,5,-.7); lf(.030,.458,.60,.095,.032,4,-.6); lf(.055,.462,.25,.055,.024,3,.6)
    bar(.585,.030,.007); bar(.596,.052,.010); rev([(.020,.0),(.02,.02),(.060,.02),(.066,.075),(.068,.10),(.030,.105),(.034,.13)],.608); d.line(P([(-.058,.700),(.058,.700)]),.004,0); bar(.738,.048,.009)
    for s in (1,-1): d.line([(c+s*u,H0-v) for u,v in bez((.058,.69),(.112,.70),(.108,.755),(.050,.742),14)],.008); d.line([(c+s*u,H0-v) for u,v in bez((.052,.64),(.10,.60),(.112,.65),(.098,.675),14)],.006)
    sc(.060,.815,.044,.009,2.2,-1.5,.012); lf(.090,.850,.7,.050,.028,3); lf(.0,.752,1.5708,.075,.026,4); lf(.0,.850,1.5708,.120,.050,5); lf(.010,.862,1.02,.105,.036,5,.6); lf(.022,.868,.52,.085,.030,4,.7)
    for z,x,r,a,t in ((.175,.098,.026,-1.9,1.3),(.235,.102,.020,2.0,-1.3),(.515,.112,.018,2.4,-1.2),(.655,.100,.020,-2.0,1.2),(.930,.098,.024,2.3,-1.3),(.075,.098,.022,2.2,-1.3)): sc(x,z,r,.007,a,t,.009); lf(x-.004,z+r*.9,1.9,.040,.022,3,.5); lf(x+.006,z-r*.9,-1.2,.036,.020,3,-.5)
    for z in (.300,.560,.810): lf(.118,z,1.45,.055,.024,3,.4)
    for s in (1,-1): d.line([(c+s*u,H0-v) for u,v in bez((.0,.440),(.035,.375),(.075,.370),(.094,.436),16)],.007); d.line([(c+s*u,H0-v) for u,v in bez((.020,.105),(.075,.115),(.110,.12),(.100,.16),14)],.008); d.line([(c+s*u,H0-v) for u,v in bez((.045,.745),(.085,.765),(.105,.775),(.104,.80),14)],.009)
    d.save('arab',.019,.008,.55)
def t_crst(): # two panels of the copper ridge crest (ext 063, 201): the initials G V in a ring; a garland with two acorn sprigs. Row of hanging leaves along the top, y goes down
    W0,H0=1.3,.62; d=Cv(W0,H0,700); P=lambda L,x,y,k=1:[(x+a*k,y+b*k) for a,b in L]
    def ln(p,w,t=None): d.line(p,w,255,t) if t else d.line(p,w)
    def drop(x,l,w): d.poly(P(bez((-w*.4,-.02),(-w*.55,l*.4),(-w,l*.7),(0,l),8)+bez((0,l),(w,l*.7),(w*.55,l*.4),(w*.4,-.02),8),x,.03)); d.disc(x,.03+l+.008,.007)
    def acorn(x,y,k): d.poly(P(bez((0,-.085),(-.02,-.07),(-.034,-.04),(-.026,0),8)+bez((.026,0),(.034,-.04),(.02,-.07),(0,-.085),8),x,y,k)); d.poly(P([(-.034,-.004),(.034,-.004),(.026,.018),(-.026,.018)],x,y,k)); ln(P(bez((0,.018),(.004,.05),(-.004,.08),(0,.11),8),x,y,k),.009)
    for i in range(2):
        for x,l,w in ((.09,.055,.022),(.155,.10,.03),(.215,.05,.02),(.435,.05,.02),(.495,.10,.03),(.56,.055,.022)): drop(.65*i+x,l,w)
    c,y=.325,.345; ln([(c+.185*math.cos(a),y+.185*math.sin(a)) for a in np.linspace(-.62,-TAU+.12,70)],.026); ln([(c+.185,y-.005),(c+.185,y+.075)],.024); ln([(c+.115,y+.0),(c+.225,y+.0)],.018)
    ln([(c-.095,y-.115),(c+.004,y+.125)],.034); ln([(c+.105,y-.125),(c+.004,y+.125)],.016); ln([(c-.135,y-.12),(c-.055,y-.12)],.013); ln([(c+.065,y-.13),(c+.145,y-.13)],.013)
    for s in (1,-1): d.poly(leaf(c+s*.225,y-.10,-.9 if s>0 else math.pi+.9,.085,.034,3)); d.poly(leaf(c+s*.225,y+.12,.8 if s>0 else math.pi-.8,.085,.034,3)); d.disc(c+s*.255,y+.02,.012)
    c=.975; ln([(c+a,b) for a,b in bez((-.21,.075),(-.13,.20),(.13,.20),(.21,.075),24)],.022)
    for a,l in ((math.pi/2,.13),(.75,.15),(math.pi-.75,.15),(.12,.13),(math.pi-.12,.13)): d.poly(leaf(c,.155,a,l,.055,5,.35))
    d.disc(c,.155,.034); d.disc(c,.155,.013,0); d.disc(c,.305,.014)
    for s in (1,-1):
        acorn(c+s*.13,.44,1.05)
        for t in (1,-1): d.poly(leaf(c+s*.13,.545,-math.pi/2+t*1.0,.095,.032,3,.35,t*.7))
    for x in (.325,.975):
        ln([(x+a,b) for a,b in bez((-.25,.60),(-.12,.565),(.12,.565),(.25,.60),20)],.011); d.poly(leaf(x,.585,-math.pi/2,.05,.03,3))
    yy=np.linspace(0,1,N)[:,None]; d.save('crst',.017,.008,.46,720,lambda:1-.50*(1-ss(.10,.24,yy+.045*noise(721,1.6,3,1)))-.22*(1-ss(.0,.12,1-yy+.03*noise(722,1.5))))
def t_barkm(): # bark of the avenue trees: photoscan "Trident Maple Bark" by Poly Haven (CC0), the one of Paul Fishwick's forest project
    P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','bark_maple'); a=np.asarray(Image.open(P+'.jpg').resize((N,N),Image.LANCZOS),dtype=np.float32)/255; c=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); h=np.asarray(Image.open(P+'_h.png').resize((N,N),Image.LANCZOS),dtype=np.float32)/255; h=(h-h.mean())/(h.std()+1e-6)
    save('barkm',(c/c.mean((0,1)))*(1+.25*np.clip(h,-2.2,2.2))[...,None],h*.8,2.2,.9)
# ---------- all
ALL=['plain','stone','rock','rubble','marble','marbleB','marbleR','oak','walnut','plaster','worn','patina','slate','weave','velvet','leather','damask','damaskB','cutvel','needle','toile','chintz','vine','wpaper','stripe','china','books','leaf','leafc','conic','grass','gravel','cane','wicker','egg','acan','bead','guil','carv','strapw','trac','linen','swag','verd','sten','stamp','scut','smoke','gleaf','mvel','louis','damf','chipd','sewp','hkp','clwp','geo','stove','globe','nero','fleur','knot','arab','crst','paisley','sprig','bark', 'treeb', 'bfceil','lawn','libw','dragon','bilceil','clvel','rosedam','crewel','golddam','crimdam','tyrpap','fandam','louisb','persfl','breche','palam','spray','fernt','gunred','ging','overs','wchk','tins','rustp','wist','tenn','ribc','barkm']
def t_globe(): # terrestrial globe: engraved coasts under old varnish; the whole tile is the whole earth, north at the top
    from world import LAND, WATER
    K=3; w,h=N*2*K,N*K; im=Image.new('RGB',(w,h),(196,152,72)); d=ImageDraw.Draw(im); P=lambda q:[((x+180)/360*w,(90-y)/180*h) for x,y in q]; r=rs(909); pal=[(168,160,84),(206,170,86),(150,150,92),(196,148,80),(182,166,100)]
    for i,(k,q) in enumerate(LAND.items()): d.line(P(q)+P(q)[:1],fill=(120,104,60),width=9*K,joint='curve')
    for i,(k,q) in enumerate(LAND.items()): d.polygon(P(q),fill=pal[int(r.integers(len(pal)))]); d.line(P(q)+P(q)[:1],fill=(58,42,24),width=2*K,joint='curve')
    for q in WATER.values(): d.polygon(P(q),fill=(196,152,72),outline=(58,42,24))
    for x in range(-180,181,15): d.line([((x+180)/360*w,0),((x+180)/360*w,h)],fill=(140,104,52),width=K if x%90 else 2*K)
    for y in range(-75,90,15): d.line([(0,(90-y)/180*h),(w,(90-y)/180*h)],fill=(140,104,52),width=K if y else 3*K)
    for y in (23.5,-23.5,66.5,-66.5): d.line([(0,(90-y)/180*h),(w,(90-y)/180*h)],fill=(110,60,36),width=K)
    a=np.asarray(im.resize((N,N),Image.LANCZOS),dtype=np.float32)/255; c=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); save('globe',c*(1+.07*noise(910,2.2))[...,None],None,0,.45)
def one(k): # the figured cloths live in cloths.py
    import cloths
    (getattr(cloths,'t_'+k,None) or globals()['t_'+k])()
if __name__=='__main__':
    want=sys.argv[1:] or ALL
    from multiprocessing import Pool
    with Pool(6) as p: p.map(one,want,chunksize=1)
    S=128; C=10; R=(len(ALL)+C-1)//C; sh=Image.new('RGB',(S*C,S*2*R))
    for i,k in enumerate(ALL):
        for j,x in enumerate('an'): 
            try: sh.paste(Image.open(f'{OUT}/{k}_{x}.webp').resize((S,S)),(i%C*S,(i//C*2+j)*S))
            except Exception as e: print(k,e)
    sh.save('out/tex_sheet.jpg',quality=88); open('out/tex/layers.json','w').write(__import__('json').dumps(ALL)); print(sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT))//1024,'KB')

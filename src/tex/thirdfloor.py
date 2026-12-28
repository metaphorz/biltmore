# thirdfloor.py : three printed and woven cloths of the third-floor guest rooms, drawn after photographs. 1000 units = one repeat, seamless in both directions
#   palam   Morland Room, bed hangings (int 300, 301): Indian tree-of-life chintz, banded trunks, crimson flowers, blue-grey and brown-black leaves on cream (.92 m)
#   spray   Watson Room, bedspreads (int 399): sprays of rust and mauve tulips with long bent grey-green leaves on cream (.50 m)
#   fernt   Morland Room, tufted settee (int 300): woven foliage, dark fern fronds and red flowers on straw (.62 m)
from make import *
from persflor import Print, pl
def hx(h): return tuple((h>>q)&255 for q in (16,8,0))
def bz(a,b,c,d,n=16): t=np.linspace(0,1,n)[:,None]; a,b,c,d=(np.array(p,float) for p in (a,b,c,d)); return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d
def lens(l,w,bend=0,n=13,k=.8,tooth=0): # pointed leaf along +u, bent sideways, both halves separately
    U=np.linspace(0,1,n); c=np.stack([l*U,bend*l*U**2],1); h=w*np.sin(math.pi*U**k)**.9
    if tooth: h=h*(1-.22*np.abs(np.sin(U*tooth*math.pi)))
    return c,h
def leaf(C,x,y,a,l,w,col,bend=0,rim=None,vein=None,dark=None,tooth=0,g=1.0):
    c,h=lens(l,w,bend,15 if not tooth else 31,.8,tooth); up=[(p[0],p[1]+q) for p,q in zip(c,h)]; dn=[(p[0],p[1]-q) for p,q in zip(c,h)]
    if rim: C.poly(pl(x,y,a,[(p[0]*1.05-l*.02,p[1]+q+g*3) for p,q in zip(c,h)]+[(p[0]*1.05-l*.02,p[1]-q-g*3) for p,q in zip(c,h)][::-1]),rim)
    C.poly(pl(x,y,a,up+dn[::-1]),col)
    if dark: C.poly(pl(x,y,a,[tuple(p) for p in c]+dn[::-1]),dark)
    if vein: C.line(pl(x,y,a,[tuple(p) for p in c[1:-2]]),max(1.6,w*.13),vein)
def disc(C,x,y,r,col,n=22,wob=0,m=5,ph=0): C.poly([(x+r*(1+wob*math.cos(m*t+ph))*math.cos(t),y+r*(1+wob*math.cos(m*t+ph))*math.sin(t)) for t in np.linspace(0,TAU,n)[:-1]],col)
def stem(C,P,w,col,tip=.35): # tapering line
    P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.maximum(1e-9,np.hypot(T[:,0],T[:,1]))[:,None]; N_=np.stack([-T[:,1],T[:,0]],1); k=(w/2*np.linspace(1,tip,len(P)))[:,None]; C.poly([tuple(p) for p in P+N_*k]+[tuple(p) for p in (P-N_*k)[::-1]],col); return P,T
def lin(a): return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def finish(C,name,wv,sat=.94,rel=1.0,rough=.6):
    a=np.asarray(C.im.resize((N,N),Image.LANCZOS),dtype=np.float32)/255; c=lin(a); l=(c@np.float32([.2126,.7152,.0722]))[...,None]; c=l+(c-l)*sat; c=c*(1+.05*(wv-.5)+.04*noise(1711+len(name),1.5))[...,None]; save(name,c.astype(np.float32),wv,rel,rough,mean=None)
    m=c.reshape(-1,3).mean(0); print(name+': average 0x%02x%02x%02x'%tuple(int(round(255*(v*12.92 if v<=.0031308 else 1.055*v**(1/2.4)-.055))) for v in m))
def fill(C,ground,seed,draw,qmin,steps,k=.8,top=60,pack=1.18,tol=22): # figures into the largest empty places, each as large as fits
    from scipy.ndimage import distance_transform_edt as edt
    n=250; g=np.array(ground,float); m=np.abs(np.asarray(C.im.resize((n,n),Image.BOX),float)-g).sum(2)>tol; YY,XX=np.mgrid[0:n,0:n]; r=rs(seed)
    for i in range(steps):
        d=edt(np.tile(~m,(3,3)))[n:2*n,n:2*n]; j=int(d.argmax()); yy,xx=divmod(j,n); q=d.flat[j]*1000/n
        if q<qmin: break
        R=min(q*k,top); x,y=(xx+.5)*1000/n,(yy+.5)*1000/n; draw(i,x,y,R,r.random()*TAU,r); e=R*pack*n/1000; m|=np.hypot(np.minimum(abs(XX-xx),n-abs(XX-xx)),np.minimum(abs(YY-yy),n-abs(YY-yy)))<e
# ---------------- tree of life
CR,RD,DR,RO,BG,IN,BK,TN,OL,SK=[hx(h) for h in (0xece2cc,0xa8242e,0x6e1722,0xcf8a84,0x74839a,0x333a54,0x38292a,0xb4905c,0x7d7a4c,0xb7bccb)]
def blossom(C,x,y,r,a,kind):
    if kind==0: # open flower: eight round petals with a pale rim, blue ring, pale heart
        for i in range(8): t=a+TAU*i/8; disc(C,x+r*.62*math.cos(t),y+r*.62*math.sin(t),r*.40,BK,18); disc(C,x+r*.62*math.cos(t),y+r*.62*math.sin(t),r*.365,RD,18); disc(C,x+r*.80*math.cos(t),y+r*.80*math.sin(t),r*.15,RO,12)
        disc(C,x,y,r*.46,DR); disc(C,x,y,r*.40,CR,24,.10,8,-8*a); disc(C,x,y,r*.27,BG); disc(C,x,y,r*.15,BK); [disc(C,x+r*.34*math.cos(t),y+r*.34*math.sin(t),r*.04,RD,8) for t in np.linspace(0,TAU,9)[:-1]]
    elif kind==1: # tulip with pointed petals, seen from the side
        for t,l,w,c in ((-.78,1.0,.26,DR),(.78,1.0,.26,DR),(-.42,1.18,.27,RD),(.42,1.18,.27,RD),(0,1.26,.27,RD)): leaf(C,x-r*.30*math.cos(a),y-r*.30*math.sin(a),a+t,r*l,r*w,c,.10*np.sign(t),BK); 
        for t in (-.42,0,.42): leaf(C,x+r*.08*math.cos(a+t),y+r*.08*math.sin(a+t),a+t,r*.58,r*.075,RO)
        for t in (-1.35,1.35): leaf(C,x-r*.36*math.cos(a),y-r*.36*math.sin(a),a+t,r*.72,r*.13,BG,.5*np.sign(t),BK,SK)
        disc(C,x-r*.32*math.cos(a),y-r*.32*math.sin(a),r*.17,BK); disc(C,x-r*.32*math.cos(a),y-r*.32*math.sin(a),r*.11,TN)
    elif kind==2: # pomegranate: scaled fruit with crown
        P=[(x+r*(p*math.cos(a)-q*math.sin(a)),y+r*(p*math.sin(a)+q*math.cos(a))) for p,q in [(-.8+.8*(1-math.cos(t)),.62*math.sin(t)) for t in np.linspace(0,TAU,26)[:-1]]]; f=lambda p,q:(x+r*(p*math.cos(a)-q*math.sin(a)),y+r*(p*math.sin(a)+q*math.cos(a)))
        for t in (-.6,-.2,.2,.6): leaf(C,*f(.58,t*.25),a+t,r*.66,r*.13,RD,0,BK)
        C.poly([((p-x)*1.10+x,(q-y)*1.10+y) for p,q in P],BK); C.poly(P,TN); 
        for i in range(-2,3):
            for j in range(-2,3):
                u,v=.02+.27*i,.235*j+(.1175 if i%2 else 0)
                if (u/.66)**2+(v/.50)**2<1: disc(C,*f(u,v),r*.105,BK,12); disc(C,*f(u,v),r*.080,(RD,RO)[(i+j)%2],12)
        for t in (-2.2,2.2): leaf(C,*f(-.55,0),a+t*.62,r*1.0,r*.15,BG,.7*np.sign(t),BK,SK)
    else: # blue rosette
        for i in range(7): t=a+TAU*i/7; leaf(C,x,y,t,r,r*.30,BG,0,BK,SK)
        disc(C,x,y,r*.33,BK); disc(C,x,y,r*.27,RD,20,.12,6); disc(C,x,y,r*.11,CR)
def bird(C,x,y,s,m,c=BK):
    f=lambda P:[(x+m*u*s,y+v*s) for u,v in P]; C.poly(f([(-1.5,.55),(-.9,.05),(-.35,-.20),(.15,-.30),(.45,-.62),(.78,-.66),(.92,-.46),(1.18,-.36),(.90,-.28),(.78,.02),(.45,.38),(-.05,.50),(-.60,.42),(-1.36,.78)]),c)
    for i in range(6): C.line(f([(-.60+.19*i,.32-.05*i),(-.36+.19*i,-.02-.05*i)]),s*.07,(TN,RO,CR)[i%3])
    disc(C,x+m*.70*s,y-.50*s,s*.07,CR,10); [C.line(f([(-.02+.22*i,.44),(.02+.22*i,.80)]),s*.05,DR) for i in range(2)]
def t_palam():
    C=Print(CR); r=rs(411); tr=lambda k,t:(250+500*k+118*math.sin(TAU*(t+.5*k))+34*math.sin(TAU*2*(t+.23)),1000*t)
    B=[] # blossoms : trunk, place along it, side, length of the branch, kind, radius
    for k in (0,1):
        for j,(t,sd,ln,kd,R) in enumerate(((.06,1,170,0,66),(.22,-1,150,1,62),(.36,1,150,2,56),(.52,-1,165,0,58),(.66,1,170,1,66),(.80,-1,150,3,54),(.92,1,120,1,48))): B.append((k,(t+.5*k)%1,sd,ln,(kd+k*2*(j%2))%4,R))
    def way(k,t): a=np.array(tr(k,t)); b=np.array(tr(k,t+.004)); d=b-a; return a,math.atan2(d[1],d[0])
    ends=[]
    for k,t,sd,ln,kd,R in B: # branches with leaves and berries
        p,a=way(k,t); q=a+math.pi+sd*1.05; e=p+ln*np.array([math.cos(q-sd*.35),math.sin(q-sd*.35)]); P=bz(p,p+.4*ln*np.array([math.cos(q+sd*.5),math.sin(q+sd*.5)]),e-.45*ln*np.array([math.cos(q-sd*.9),math.sin(q-sd*.9)]),e,26); stem(C,P,9,BK,.45); ends.append((e,q-sd*.9,kd,R))
        for i in (5,9,13,17,21): 
            T=P[i+1]-P[i-1]; b=math.atan2(T[1],T[0]); m=1 if i%8==5 else -1; leaf(C,*P[i],b+m*.85,44+16*r.random(),9.5,(BG,IN,OL,BG,BK)[(i+k)%5],m*.35,BK if i%3 else None,(SK,CR)[i%2])
        s=P[11]; d=q+sd*1.4; E=bz(s,s+30*np.array([math.cos(d),math.sin(d)]),s+58*np.array([math.cos(d+sd*.5),math.sin(d+sd*.5)]),s+74*np.array([math.cos(d+sd*1.2),math.sin(d+sd*1.2)]),12); stem(C,E,4.5,BK); disc(C,*E[-1],13,BK,14); disc(C,*E[-1],10.5,RD,14); disc(C,*E[7],8,DR,12)
    for k in (0,1): # banded trunks
        T=[tr(k,t) for t in np.linspace(-.02,1.02,210)]; P=np.array(T); D_=np.gradient(P,axis=0); D_/=np.hypot(D_[:,0],D_[:,1])[:,None]; M=np.stack([-D_[:,1],D_[:,0]],1); w=13.5+2.5*np.sin(np.arange(210)*.35); C.poly([tuple(p) for p in P+M*(w+3.5)[:,None]]+[tuple(p) for p in (P-M*(w+3.5)[:,None])[::-1]],BK); C.poly([tuple(p) for p in P+M*w[:,None]]+[tuple(p) for p in (P-M*w[:,None])[::-1]],(92,66,58))
        for i in range(2,206,4): a,b=P[i]+M[i]*w[i]*.9,P[i]-M[i]*w[i]*.9; m=P[min(209,i+3)]; C.line([tuple(a),tuple(m),tuple(b)],4.2,(CR,TN,CR,RO)[(i//4)%4])
    for e,a,kd,R in ends: blossom(C,e[0],e[1],R,a,kd)
    bird(C,505,165,46,1); bird(C,8,668,46,-1); bird(C,430,905,34,-1,IN)
    def small(i,x,y,R,a,r): # sprays with two flowers in wide gaps, buds, hearts and twigs in narrow ones
        c,z=math.cos(a),math.sin(a); f=lambda u,v:(x+R*(u*c-v*z),y+R*(u*z+v*c))
        if R>46:
            P=bz(f(-.95,-.1),f(-.35,.75),f(.2,-.75),f(.72,.05),26); stem(C,P,7.5,BK,.45)
            for q in (3,7,11,15,19,23): T=P[min(25,q+1)]-P[q-1]; b=math.atan2(T[1],T[0]); m=1 if (q//4)%2 else -1; leaf(C,*P[q],b+m*.9,R*.42,R*.095,(BG,IN,OL,BK,BG,IN)[(q//4+i)%6],m*.35,BK if q%8==3 else None,SK)
            blossom(C,*f(.72,.05),R*.40,a+.3,(0,1,3,2)[i%4]); s_=P[12]; E=bz(s_,(s_+np.array(f(.1,.5)))/2,f(-.05,.55),f(-.30,.62),12); stem(C,E,4.5,BK); blossom(C,*f(-.34,.62),R*.26,a+2.2,(1,3,0)[i%3]); E=bz(P[8],f(-.5,-.2),f(-.35,-.55),f(-.02,-.60),12); stem(C,E,4.0,BK); disc(C,*f(.0,-.60),R*.13,BK,16); disc(C,*f(.0,-.60),R*.10,RD,16)
        elif R>25:
            for t,cl in ((-1.0,BG),(1.0,IN),(2.3,OL),(-2.3,BG)): leaf(C,x,y,a+t,R*1.0,R*.21,cl,.3*np.sign(t),BK if cl is BG else None,SK)
            blossom(C,x,y,R*.62,a,(1,3,0)[i%3])
        elif i%3==0: # heart-shaped bud
            for t in (-.35,.35): disc(C,x+R*.34*math.cos(a+t*2.6),y+R*.34*math.sin(a+t*2.6),R*.42,RD,14)
            leaf(C,x+R*.45*c,y+R*.45*z,a+math.pi,R*1.25,R*.40,RD); C.line([(x-R*.7*c,y-R*.7*z),(x-R*1.1*math.cos(a+.4),y-R*1.1*math.sin(a+.4))],3.2,BK)
        else:
            C.line([tuple(p) for p in bz(f(-1,0),f(-.3,.5),f(.3,-.5),f(1,0),9)],3.0,BK); [leaf(C,x+R*u*c,y+R*u*z,a+q,R*.72,R*.17,(IN,BG,OL)[(i+int(u*9))%3],.3*np.sign(q)) for u,q in ((-.5,.8),(-.1,-.8),(.3,.8))]; disc(C,*f(1,0),R*.20,RD,12)
    fill(C,CR,412,small,14,260,.86,96,1.08)
    finish(C,'palam',np.sin(U*190*TAU)*np.sin(W*190*TAU)*.5+.5,.94,.8,.66)
# ---------------- sprays of tulips
def t_spray():
    G=hx(0xefe5cd); RU,RL,RX,MV,MD,GG,GD,GL,TA=[hx(h) for h in (0x9e4a36,0xcf9078,0x6e3028,0x8e7680,0x64505a,0x86886e,0x5a6050,0xaeb096,0xb99a86)]; C=Print(G); r=rs(97)
    def tul(x,y,R,a,c,l,d): # feathered tulip seen from the side: closed cup, ragged tips, two petals falling outwards, streaks running up from the foot
        o=(x-R*.62*math.cos(a),y-R*.62*math.sin(a))
        def pet(t,k,w,b,col,rim,st,n=3):
            leaf(C,*o,a+t,R*k,R*w,col,b,rim,None,None,9,R/60)
            for j in range(n): # streaks follow the petal
                q=(j-(n-1)/2)*w*.62; Q=np.linspace(.22,.80-.12*abs(j-(n-1)/2),9); C.line(pl(*o,a+t,[(R*k*z,R*k*b*z*z+R*q*math.sin(math.pi*z**.8)) for z in Q]),R*.040,st)
        for m in (-1,1): pet(m*.98,1.18,.17,m*.62,l,None,c,2)
        pet(-.34,1.62,.25,-.10,d,l,c,2); pet(.34,1.62,.25,.10,d,l,c,2); pet(-.56,1.42,.27,-.05,c,l,d); pet(.56,1.42,.27,.05,c,l,d); pet(.02,1.48,.31,.02,c,l,d,4)
        for t in (-.5,.5): leaf(C,*o,a+t,R*.34,R*.10,GG,.3*np.sign(t))
    def daisy(x,y,R,c,d): [leaf(C,x,y,t,R,R*.27,c) for t in np.linspace(0,TAU,8)[:-1]]; disc(C,x,y,R*.27,d,12)
    def comma(P,w,c,d): # long leaf that swings and ends in a hook, one half darker, a fold of light along the rib
        P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.maximum(1e-9,np.hypot(T[:,0],T[:,1]))[:,None]; M=np.stack([-T[:,1],T[:,0]],1); t=np.linspace(0,1,len(P)); k=(w*np.sin(math.pi*t**.72)**.8)[:,None]; C.poly([tuple(p) for p in P+M*k]+[tuple(p) for p in (P-M*k)[::-1]],c); C.poly([tuple(p) for p in P]+[tuple(p) for p in (P-M*k)[::-1]],d); C.line([tuple(p) for p in P[2:-3]],w*.16,GL)
        for q in range(4,len(P)-5,4): C.line([tuple(P[q]),tuple(P[q+3]+M[q+3]*k[q+3]*.86)],w*.07,d); 
    def motif(x,y,m,s=1.0): # one spray leaning to one side: a tall flower, two smaller ones, swinging leaves, sprigs at the foot
        f=lambda u,v:(x+m*u*s,y+v*s); A=lambda a: a if m>0 else math.pi-a
        for P,w,c,d in (((( 0,210),(-150,150),(-250,20),(-150,-90)),21,GG,GD),(((10,210),(170,190),(280,70),(210,-60)),22,GG,GD),(((-5,205),(-190,215),(-300,130),(-292,10)),17,GL,GG),(((8,205),(90,120),(80,10),(170,-130)),17,GL,GG),(((0,205),(-60,100),(-120,-10),(-60,-160)),15,GG,GD),(((12,215),(150,255),(280,230),(330,120)),15,GL,GG)): comma([f(*p) for p in bz(*P,26)],w*s,c,d)
        for P in (((0,215),(30,110),(-30,20),(18,-70)),((6,210),(110,150),(170,80),(196,20)),((-6,210),(-80,150),(-170,110),(-196,60)),((0,210),(60,190),(120,190),(170,160))): stem(C,[f(*p) for p in bz(*P,18)],7*s,GD,.55)
        tul(*f(26,-128),112*s,A(-1.45),RU,RL,RX); tul(*f(224,-14),78*s,A(-.85),MV,TA,MD); tul(*f(-226,34),72*s,A(-2.35),RU,TA,RX); tul(*f(188,150),44*s,A(-.2),MV,RL,MD); daisy(*f(74,96),34*s,TA,RX); daisy(*f(-86,104),31*s,RL,MD); daisy(*f(8,34),28*s,MV,TA); daisy(*f(122,60),22*s,RL,RX); daisy(*f(-150,190),24*s,TA,MD); daisy(*f(-40,150),22*s,MV,RL)
        for u,v,a in ((110,-150,-.9),(-86,-190,-2.0),(300,60,.2),(-304,-40,-2.5),(70,-40,-.6),(-110,-40,-2.6),(60,238,.6),(-90,240,2.6)): 
            for q in (-.7,0,.7): leaf(C,*f(u,v),A(a+q),46*s,8.5*s,(GG,GL,GD)[int(q*2)%3],0)
    motif(262,262,1); motif(762,762,-1); motif(770,252,-1,.66); motif(268,752,1,.66)
    def small(i,x,y,R,a,r):
        P=bz((x-R*math.cos(a),y-R*math.sin(a)),(x-R*.3*math.cos(a+1),y-R*.3*math.sin(a+1)),(x+R*.3*math.cos(a-1),y+R*.3*math.sin(a-1)),(x+R*math.cos(a),y+R*math.sin(a)),12); stem(C,P,4.5,GD); [leaf(C,*P[q],a+t,R*.8,R*.15,(GG,GL,GD)[(q+i)%3],.35*np.sign(t)) for q,t in ((2,.8),(5,-.8),(8,.8))]; daisy(x+R*.86*math.cos(a),y+R*.86*math.sin(a),R*.48,(TA,RL,MV)[i%3],(RX,MD)[i%2])
        if R>32: daisy(x-R*.2*math.cos(a+1.3),y-R*.2*math.sin(a+1.3),R*.34,(MV,TA,RL)[i%3],RX)
    fill(C,G,98,small,18,120,.80,52,1.05,20)
    finish(C,'spray',np.sin(U*200*TAU)*np.sin(W*200*TAU)*.5+.5,.88,.6,.58)
# ---------------- woven foliage
def t_fernt():
    G=hx(0xcdb288); NV,BN,OB,RE,SA,GO=[hx(h) for h in (0x2b2a35,0x40302a,0x6a5a38,0x9c3428,0xc76a4a,0xb88e50)]; C=Print(G); r=rs(53)
    def frond(x,y,a,l,b,c): # fern: bent rib with narrow leaflets on both sides
        P=np.array([(x+l*t*math.cos(a+b*t),y+l*t*math.sin(a+b*t)) for t in np.linspace(0,1,24)]); stem(C,P,6.5,c,.4)
        for i in range(2,34):
            j=i*23/34; p=P[int(j)]+(P[min(23,int(j)+1)]-P[int(j)])*(j%1); T=P[min(23,int(j)+1)]-P[max(0,int(j)-1)]; q=math.atan2(T[1],T[0]); k=math.sin(math.pi*(i/34)**.66); s=1 if i%2 else -1; leaf(C,*p,q+s*.98,10+74*k*l/260,4.7,c,-.22*s)
    def sprig(x,y,a,l,c,d):
        P=bz((x,y),(x+.4*l*math.cos(a+.4),y+.4*l*math.sin(a+.4)),(x+.7*l*math.cos(a-.2),y+.7*l*math.sin(a-.2)),(x+l*math.cos(a),y+l*math.sin(a)),14); stem(C,P,6,c,.5)
        for i in range(3,14,2): T=P[min(13,i+1)]-P[i-1]; q=math.atan2(T[1],T[0]); [leaf(C,*P[i],q+s*.8,l*.30,l*.075,(c,d)[(i//2)%2],.2*s,None,G) for s in (-1,1)]
    def flower(x,y,R,a,c,d): [leaf(C,x-R*.3*math.cos(a),y-R*.3*math.sin(a),a+t,R*1.2,R*.30,(c,d)[k%2],.2*np.sign(t),BN) for k,t in enumerate((-1.0,1.0,-.5,.5,0))]; [leaf(C,x-R*.4*math.cos(a),y-R*.4*math.sin(a),a+t,R*.9,R*.18,OB,.4*np.sign(t),None) for t in (-1.7,1.7)]
    for k,(x,y,a) in enumerate(((120,250,-1.0),(620,750,-1.0),(430,130,-2.3),(930,630,-2.3),(330,560,-.5),(830,60,-.5),(560,430,-1.7),(60,930,-1.7),(210,830,.4),(710,330,.4))): frond(x,y,a,265,(.7,-.7)[k%2],(NV,BN)[k%3==2])
    for k,(x,y,a) in enumerate(((40,60,.6),(540,560,.6),(300,360,2.4),(800,860,2.4),(480,900,-.9),(980,400,-.9),(690,100,1.5),(190,600,1.5))): sprig(x,y,a,190,(NV,OB)[k%2],(OB,GO)[k%2])
    for k,(x,y,a) in enumerate(((250,120,-1.2),(750,620,-1.2),(430,700,-2.2),(930,200,-2.2),(90,440,-.4),(590,940,-.4),(560,270,-1.8),(60,770,-1.8))): flower(x,y,(62,50)[k%2 if k<4 else 1],a,(RE,SA)[(k//2)%2],(SA,RE)[(k//2)%2])
    def small(i,x,y,R,a,r):
        if R>34: (sprig(x-R*.9*math.cos(a),y-R*.9*math.sin(a),a,R*1.9,(NV,BN,OB)[i%3],(OB,NV,GO)[i%3]) if i%3 else flower(x,y,R*.72,a,(RE,SA)[i%2],(SA,RE)[i%2]))
        elif i%2: [leaf(C,x-R*.6*math.cos(a),y-R*.6*math.sin(a),a+t,R*1.5,R*.24,(NV,OB,BN)[(i//2)%3],.3*np.sign(t)) for t in (-.62,0,.62)]
        else: [leaf(C,x,y,a+t,R*1.0,R*.25,(NV,BN,OB)[(i//2)%3],.3) for t in (0,1.26,2.51,3.77,5.03)]; disc(C,x,y,R*.32,(RE,SA)[(i//2)%2],12)
    fill(C,G,54,small,12,330,.92,62,.98,24)
    wv=np.sin((U+W)*150*TAU)*.5+.5; finish(C,'fernt',wv*(.6+.4*np.sin((U-W)*150*TAU)**2),.92,1.4,.88)
# ---------------- Gun Room, buttoned chairs (int 088, 219): carpet cloth, rust red with rows of small stars, buds and dots (.24 m)
def t_gunred():
    G=hx(0x8a4030); DK,LT,RO,OC,BL=[hx(h) for h in (0x5c2820,0xba7856,0xa85a42,0xa4744a,0x563430)]; C=Print(G); r=rs(71); n=8; p=1000/n
    def star(x,y,R,c,d): [leaf(C,x,y,TAU*k/8,R*(1 if k%2 else .72),R*.20,c) for k in range(8)]; disc(C,x,y,R*.30,d,12); disc(C,x,y,R*.13,c,10)
    def bud(x,y,a,R,c): [leaf(C,x-R*.4*math.cos(a),y-R*.4*math.sin(a),a+t,R*w,R*.24,q) for t,w,q in ((-.75,1.0,BL),(.75,1.0,BL),(0,1.25,c))]
    for i in range(n):
        for j in range(n):
            x,y=(i+.25+(.5 if j%2 else 0))*p,(j+.5)*p; star(x,y,p*.25,(LT,OC)[(i+j)%2],DK)
            for k in range(4): bud(x+p*.5+p*.20*math.cos(TAU*k/4),y+p*.20*math.sin(TAU*k/4),TAU*k/4,p*.105,(RO,LT)[k%2])
            for u,v in ((0,.5),(.25,.42),(-.25,.42),(.25,-.42),(-.25,-.42)): disc(C,x+u*p,y+v*p,p*.030,(OC if u else DK),10)
    pile=noise(72,.6,1,1,30,256); finish(C,'gunred',.5+.5*pile/3,.92,1.0,.88)
if __name__=='__main__': [globals()['t_'+n]() for n in sys.argv[1:] or ('palam','spray','fernt','gunred')]

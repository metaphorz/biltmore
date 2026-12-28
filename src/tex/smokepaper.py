# smokepaper.py : wall paper of the Smoking Room, drawn after the photographs int 100, 354 and 355: carnations on a stem over paired flowers and a leaf fountain,
# pods with two buds, arches of cut leaves, shell fans and hanging double leaves. Repeat 1.10 m x .55 m, half drop. 1000 units = 1.10 m, seamless
from make import *
from persflor import Print
def hx(h): return tuple((h>>q)&255 for q in (16,8,0))
G,F,F2,L=hx(0x24272b),hx(0x586660),hx(0x3b4846),hx(0xaeac90) # ground, figure, darker figure, outline
def cr(P,n=10,closed=False): # smooth curve through points
    P=[np.array(p,float) for p in P]; m=len(P); R=[]
    for i in range(m if closed else m-1):
        a,b,c,d=(P[(i-1)%m],P[i],P[(i+1)%m],P[(i+2)%m]) if closed else (P[max(0,i-1)],P[i],P[i+1],P[min(m-1,i+2)])
        for t in np.linspace(0,1,n,endpoint=False): R.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    if not closed: R.append(tuple(P[-1]))
    return R
class Pen:
    def __init__(s,C): s.C=C; s.o=(0,0); s.m=1
    def at(s,P): return [(s.o[0]+s.m*x,s.o[1]+y) for x,y in P]
    def shape(s,P,f=F,w=5.2,c=L): P=s.at(P); s.C.poly(P,f) if f else None; s.C.line(P+P[:2],w,c)
    def line(s,P,w=5.2,c=L): s.C.line(s.at(P),w,c)
def rot(P,x,y,a,k=1): c,z=math.cos(a)*k,math.sin(a)*k; return [(x+u*c-v*z,y+u*z+v*c) for u,v in P]
def lobed(l,w,n=4,bend=0): # cut leaf along +u: round lobes on both sides, veins
    U=np.linspace(0,1,10*n+1); h=w*np.sin(math.pi*np.clip(U*.94+.06,0,1)**.72)**.8*(1-.36*np.abs(np.cos(U*n*math.pi))**2.4); b=bend*l*U**2
    return [(l*u,p+q) for u,p,q in zip(U,b,h)]+[(l*u,p-q) for u,p,q in list(zip(U,b,h))[::-1]],[(l*u,bend*l*u*u) for u in np.linspace(.04,.80,9)]
def leaf(d,x,y,a,l,w,n=4,bend=0,f=F,wl=4.6): P,v=lobed(l,w,n,bend); d.shape(rot(P,x,y,a),f,wl); d.line(rot(v,x,y,a),3.0)
def ell(x,y,a,b,t=0,n=22): return rot([(a*math.cos(q),b*math.sin(q)) for q in np.linspace(0,TAU,n)[:-1]],x,y,t)
def band(M,w0,w1,p=.8,ruf=None): # both edges of a scroll that swells and tapers; ruf (side, depth, count) = ruffled edge
    M=np.array(M,float); T=np.gradient(M,axis=0); T/=np.hypot(T[:,0],T[:,1])[:,None]; U=np.linspace(0,1,len(M)); h=(w0+(w1-w0)*np.sin(math.pi*U**p))[:,None]; Nn=np.stack([-T[:,1],T[:,0]],1); r=[np.ones_like(h),np.ones_like(h)]
    if ruf: r[0 if ruf[0]>0 else 1]=(1+ruf[1]*np.abs(np.sin(math.pi*ruf[2]*U))[:,None]*np.sin(math.pi*np.clip(U*1.15,0,1))[:,None])
    return [tuple(q) for q in M+Nn*h*r[0]]+[tuple(q) for q in (M-Nn*h*r[1])[::-1]],M,T,Nn
def carnation(d):
    A=np.radians(np.linspace(158,382,112)); t=np.linspace(0,1,112); r=1+.13*np.abs(np.sin(t*15*math.pi))-.05; top=[(111*q*math.cos(a),2+90*q*math.sin(a)) for a,q in zip(A,r)]
    d.shape(top+cr([(98,36),(68,58),(34,64),(14,82),(0,86),(-14,82),(-34,64),(-68,58),(-98,36)],6)[1:-1],F,6)
    B=np.radians(np.linspace(164,376,120)); r=1+.10*np.abs(np.sin(np.linspace(0,1,120)*13*math.pi)); d.line([(89*q*math.cos(a),7+70*q*math.sin(a)) for a,q in zip(B,r)],3.6)
    B=np.radians(np.linspace(168,372,90)); r=1+.12*np.abs(np.sin(np.linspace(0,1,90)*9*math.pi)); d.line([(70*q*math.cos(a),12+52*q*math.sin(a)) for a,q in zip(B,r)],4.6)
    for u,e in ((-64,-.9),(-42,-.55),(-20,-.22),(0,0),(20,.22),(42,.55),(64,.9)): d.line(cr([(u*.10,76),(u*.34,46),(u*.72,14-(.0 if u else 6)),(u*1.0,-6-22*math.cos(e*1.2))],7),4.8)
    for u in (-52,-31,-10,10,31,52): d.line(cr([(u*.45,40),(u*.95,8),(u*1.30,-22+abs(u)*.35)],6),3.4)
    for u in (-1,1): d.shape(cr([(u*20,70),(u*48,60),(u*78,34),(u*84,14),(u*72,18),(u*52,40),(u*26,56)],5,True),F2,4)
    d.shape(cr([(-13,-46),(-17,-62),(0,-72),(17,-62),(13,-46),(0,-54)],5,True),F2,4); d.line([(-13,-44),(-24,-38)],4); d.line([(13,-44),(24,-38)],4)
def flower(d,x,y,m): # open flower seen from the side
    for a,k in ((-150,1.0),(-95,1.08),(-40,1.02),(15,.95),(70,.86),(125,.80),(180,.9)): 
        q=math.radians(a if m>0 else 180-a); d.shape(ell(x+38*k*math.cos(q),y+36*k*math.sin(q),26*k,18*k,q),F2,5); d.line([(x+17*math.cos(q),y+16*math.sin(q)),(x+42*k*math.cos(q),y+40*k*math.sin(q))],2.8)
    d.shape(ell(x,y,15,14),F,4.6); d.line(ell(x,y,6,6)+[(x+6,y)],3)
def volute(d,P,w,lobes,f=F,side=1,k=1.32): # leaf scroll with cut lobes on its back
    M=cr(P,12); L_=sum(math.dist(M[i],M[i+1]) for i in range(len(M)-1)); E,M,T,Nn=band(M,3.2,w,.8,(side,.85,max(3,round(L_/21))))
    for t,l in lobes: i=int(t*(len(M)-1)); b=math.atan2(T[i][1],T[i][0]); leaf(d,*(M[i]+Nn[i]*side*w*.4),b+side*.92,l*k,l*.40*k,3,-.20*side,f,4.2)
    d.shape(E,f,4.8); d.line([tuple(q) for q in M[4:-6]],2.8); d.shape(ell(*M[-1],7.5,7.5,0,14),L,2)
def fountain(d):
    for s in (-1,1):
        X=lambda P: [(s*a,b) for a,b in P]
        volute(d,X([(6,268),(60,284),(128,268),(176,226),(188,176),(160,144),(128,156),(124,186),(146,196)]),13,((.16,40),(.30,46),(.43,48),(.55,46),(.67,40)),F,-s)
        volute(d,X([(6,258),(44,252),(80,232),(92,202),(72,184),(54,196),(62,212)]),9,((.30,30),(.50,32),(.66,26)),F,-s)
        for P in ([(5,262),(13,226),(38,192),(66,172)],[(4,262),(9,222),(22,190),(36,150)]): d.line(cr(X(P),9),4.8)
    d.shape([(-5,82),(5,82),(6.5,170),(5,262),(-5,262),(-6.5,170)],F2,4.4)
def pod(d):
    for a,l,w in ((-90,66,13),(-128,60,12),(-52,60,12),(-160,58,11),(-20,58,11)): q=math.radians(a); leaf(d,18*math.cos(q),306+10*math.sin(q),q,l,w,3,0)
    for s in (-1,1):
        d.line(cr([(0,352),(s*30,356),(s*50,344),(s*66,332)],8),4.6)
        for i in range(5): q=TAU*i/5-.3; d.shape(ell(s*70+14*math.cos(q),324+13*math.sin(q),11,9,q),F,4)
        d.shape(ell(s*70,324,6,6),F2,3); leaf(d,s*18,346,math.radians(90-s*62),44,11,3,0)
    d.shape(ell(0,324,34,25),L,3); d.shape(ell(0,324,26,18),F2,3)
def arch(d):
    d.line([(-17,356),(17,378)],5); d.line([(17,356),(-17,378)],5); d.shape(ell(0,367,7,6),F,3.4)
    for s in (-1,1):
        X=lambda P: [(s*a,b) for a,b in P]
        d.line(cr(X([(14,364),(58,352),(104,362),(150,384)]),9),5)
        for x,y,a,l in ((26,362,-30,52),(20,366,28,56),(52,352,30,66),(66,354,-26,58),(92,358,52,62),(104,360,-14,64),(128,370,22,62)): q=math.radians(a); leaf(d,s*x,y,q if s>0 else math.pi-q,l,l*.36,4,.10*s)
        if s<0: volute(d,X([(120,372),(172,374),(222,404),(240,452),(216,492),(178,488),(168,458),(190,446)]),13,((.10,38),(.24,42),(.38,44),(.52,42),(.66,36)),F,1)
        else:
            volute(d,X([(122,374),(170,384),(206,414),(202,446),(176,448),(172,428)]),10,((.16,34),(.36,36),(.56,32)),F,-1)
            E,M,T,Nn=band(cr([(96,424),(92,462),(112,492),(146,488),(158,462),(140,448),(126,462)],9),3,12); d.shape(E,F,4.8); d.line([tuple(q) for q in M[4:-5]],2.8)
def fan(d,x=238,y=6):
    for a in (196,-16,172,8,150,30,128,52,107,73,90): # the outer ones first
        q=math.radians(a); l=116-16*abs(math.cos(q))**1.5; P=[(18,-4),(l*.60,-12),(l*.86,-15),(l*.97,-9),(l*.94,0),(l*.97,9),(l*.86,15),(l*.60,12),(18,4)]; d.shape(rot(cr(P,5),x,y,q),F,5); d.line(rot([(26,0),(l*.86,0)],x,y,q),2.6)
    for s in (-1,1):
        d.shape(cr([(x+s*4,y-6),(x+s*16,y-52),(x+s*46,y-70),(x+s*70,y-50),(x+s*56,y-26),(x+s*30,y-20)],7,True),F,5); d.line(cr([(x+s*12,y-14),(x+s*28,y-46),(x+s*48,y-52)],6),3); d.line(cr([(x+s*20,y-14),(x+s*40,y-36),(x+s*56,y-42)],6),3)
        volute(d,[(x+s*52,y-44),(x+s*84,y-66),(x+s*114,y-46),(x+s*108,y-16),(x+s*90,y-20)],8,((.30,24),(.58,24)),F,-s)
    d.shape(ell(x,y-2,19,22),L,3); d.shape(ell(x,y-2,13,16),F2,3); d.line(cr([(x-22,y-60),(x,y-78),(x+22,y-60)],7),5)
def hang(d):
    def leafy(P,w,f=F):
        E,M,T,Nn=band(cr(P,12),2.5,w*1.25,.95,(-1 if P[-1][0]<P[0][0] else 1,.22,9)); n=len(M); d.shape(E,f,5); d.line([tuple(q) for q in M[3:-5]],3)
        for i in range(int(n*.62),n-3,4): d.line([tuple(M[i]),tuple(M[i]+Nn[i]*(-w*.7 if P[-1][0]<P[0][0] else w*.7))],2.6)
    leafy([(-190,-10),(-196,42),(-222,92),(-268,112)],21); leafy([(-150,-10),(-146,42),(-126,86),(-88,106)],19)
    d.line(cr([(-120,58),(-108,44),(-96,40)],5),4.4); [d.shape(ell(-86+13*math.cos(q),32+12*math.sin(q),10.5,8.5,q),F,4) for q in (TAU*i/5 for i in range(5))]; d.shape(ell(-86,32,5.5,5.5),F2,3)
    d.shape(cr([(-262,-22),(-205,-12),(-140,-12),(-86,-24),(-140,-24),(-205,-24)],6,True),F,4.6)
    volute(d,[(-250,-20),(-286,-34),(-304,-66),(-286,-92),(-262,-82),(-266,-64)],9,((.22,32),(.45,34),(.66,28)),F,1); volute(d,[(-92,-22),(-66,-38),(-60,-66),(-80,-80),(-92,-66)],8,((.25,28),(.55,28)),F,-1)
def draw():
    C=Print(G); d=Pen(C)
    for f in (fan,hang,arch,fountain,pod,carnation):
        for o in ((0,0),(0,500),(500,250),(500,750)):
            d.o=o; f(d)
            if f is fountain: flower(d,-96,146,-1); flower(d,96,146,1)
    a=np.asarray(C.im.resize((N,N),Image.LANCZOS),dtype=np.float32)/255; c=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); l=(c@np.float32([.2126,.7152,.0722]))
    h=np.clip(blur(l,.6*N/512)/.42,0,1); c=c*(1+.05*noise(1711,1.4)+.03*noise(1712,.6))[...,None]; save('smoke',c.astype(np.float32),h,.9,.80,mean=None)
    m=c.reshape(-1,3).mean(0); print('smoke: average 0x%02x%02x%02x'%tuple(int(round(255*(v*12.92 if v<=.0031308 else 1.055*v**(1/2.4)-.055))) for v in m))

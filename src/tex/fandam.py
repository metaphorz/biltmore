# fandam.py : the gold silk damask of the daybed and armchairs in the Louis XV Room after int 288, 286 and 282: ribbed fruits and fan-shaped leaves close together, pale and shining on a darker matt gold ground.
# 1000 units = one repeat (.42 m). Mask: 1 figure, 0 ground; veins and ribs are cut back to the ground.
from make import *
from scipy import ndimage as nd
K4=4
class Cloth:
    def __init__(s): s.n=K4*N; s.k=s.n/1000; s.im=Image.new('L',(s.n,s.n),0); s.d=ImageDraw.Draw(s.im)
    def tiles(s,P):
        for ox in (-1000,0,1000):
            for oy in (-1000,0,1000):
                R=[((x+ox)*s.k,(y+oy)*s.k) for x,y in P]; xs=[a for a,_ in R]; ys=[b for _,b in R]
                if max(xs)>-30 and min(xs)<s.n+30 and max(ys)>-30 and min(ys)<s.n+30: yield R
    def poly(s,P,v): [s.d.polygon(R,fill=v) for R in s.tiles(P)]
    def line(s,P,w,v):
        for R in s.tiles(P): s.d.line(R,fill=v,width=max(1,round(w*s.k)),joint='curve')
def place(x,y,a,P): c,z=math.cos(a),math.sin(a); return [(x+u*c-v*z,y+u*z+v*c) for u,v in P]
VN=135 # veins: half way between figure and ground
def fan(C,x,y,a,r,n,b=1.95): # broad leaf like an open shell: n feathers side by side, the outermost roll up
    T=np.linspace(-b,b,n*10+1); P=[]
    for i,t in enumerate(T):
        u=(i%10)/10; e=(1-abs(2*u-1)**2.6)*.17-.05; q=r*(1.50-.40*abs(t/b)**2.2)*(1+e*(1-.3*abs(t/b))); P.append((q*math.cos(t*.86)-r*.62,q*math.sin(t*.86)*.98))
    P=[(-r*.78,-r*.10)]+P+[(-r*.78,r*.10)]; C.poly(place(x,y,a,[(p*1.05+.02*r,q*1.05) for p,q in P]),0); C.poly(place(x,y,a,P),255)
    for i in range(1,n): t=-b+2*b*i/n; l=r*(1.50-.40*abs(t/b)**2.2); C.line(place(x,y,a,[(l*u*math.cos(t*(.52+.34*u))-r*.62,l*u*math.sin(t*(.52+.34*u))*.98) for u in np.linspace(.34,.90,9)]),6.5,VN); e=place(x,y,a,[(l*u*math.cos(t*.86)-r*.62,l*u*math.sin(t*.86)*.98) for u in (.88,.985)]); C.line(e,6,0)
    for k in (-1,1):
        c=(r*.02,k*r*1.02); q=r*.26; C.poly(place(x,y,a,[(c[0]+q*math.cos(t),c[1]+q*math.sin(t)) for t in np.linspace(0,TAU,26)[:-1]]),255); C.line(place(x,y,a,[(c[0]+q*(1-.8*u)*math.cos(k*(-1.6+5.2*u)),c[1]+q*(1-.8*u)*math.sin(k*(-1.6+5.2*u))) for u in np.linspace(0,1,20)]),7,VN)
def fruit(C,x,y,a,r,n=4): # ribbed fruit, a leaf wrapped round one side of it
    E=[(r*(1.04+.04*math.cos(2*t))*math.cos(t),r*.86*math.sin(t)) for t in np.linspace(0,TAU,60)[:-1]]; C.poly(place(x,y,a,[(p*1.10,q*1.12) for p,q in E]),0); C.poly(place(x,y,a,E),255)
    for i in range(1,n+1):
        f=-1+2*i/(n+1); L=[(r*.94*math.cos(t),r*.86*f*math.sin(t)) for t in np.linspace(.30,math.pi-.30,16)]; C.line(place(x,y,a,L),6,VN)
        for p,q in L[3:-3:2]: C.line(place(x,y,a,[(p,q),(p+r*.07,q+r*.10)]),4.5,VN)
    P=[(-r*1.18,0)]+[(r*1.16*math.cos(t),r*(1.02+.05*math.cos(11*t))*math.sin(t)) for t in np.linspace(math.pi*.96,math.pi*.10,34)]+[(r*(.98-.12*u)*math.cos(t),r*(.80-.42*math.sin(math.pi*u))*math.sin(t)) for u,t in zip(np.linspace(0,1,20),np.linspace(math.pi*.12,math.pi*.94,20))]
    C.poly(place(x,y,a,P),255); C.line(place(x,y,a,P[34:]),7,0); C.line(place(x,y,a,[(r*1.05*math.cos(t),r*.80*math.sin(t)) for t in np.linspace(math.pi*.88,math.pi*.24,16)]),5,VN)
def bloom(C,x,y,a,r): # half-open flower from the side: pointed petals over one another
    for t,l,w in ((-1.05,1.05,.40),(1.05,1.05,.40),(-.62,1.30,.44),(.62,1.30,.44),(0,1.52,.52)):
        P=[(l*u*r*math.cos(t*(1-.35*u))-r*.70-w*r*math.sin(math.pi*u**.8)**.8*math.sin(t*(1-.35*u))*k,l*u*r*math.sin(t*(1-.35*u))+w*r*math.sin(math.pi*u**.8)**.8*math.cos(t*(1-.35*u))*k) for k,U in ((1,np.linspace(0,1,16)),(-1,np.linspace(1,0,16))) for u in U]; C.poly(place(x,y,a,P),255); C.line(place(x,y,a,P+P[:1]),6.5,0)
        for z in (-.35,0,.35): C.line(place(x,y,a,[(l*u*r*math.cos(t*(1-.35*u))-r*.70-z*w*r*math.sin(math.pi*u)*math.sin(t),l*u*r*math.sin(t*(1-.35*u))+z*w*r*math.sin(math.pi*u)*math.cos(t)) for u in np.linspace(.35,.80,7)]),5,VN)
def curl(C,x,y,a,l,s): P=[(l*u*math.cos(s*1.9*u*u),l*u*math.sin(s*1.9*u*u)) for u in np.linspace(0,1,14)]; P=place(x,y,a,P); C.line(P,9,255); e=P[-1]; C.poly([(e[0]+11*math.cos(t),e[1]+11*math.sin(t)) for t in np.linspace(0,TAU,16)[:-1]],255)
def draw_fan(seed=1531):
    C=Cloth(); r=rs(seed); H=[] # half-drop of two staggered rows; the free places are filled afterwards
    M=[(125,120,-.5,'f',98),(372,60,2.4,'l',92),(610,150,.9,'f',94),(860,70,-2.2,'l',95),(250,300,1.2,'l',94),(480,330,-1.0,'b',96),(735,330,2.9,'l',95),(960,300,.3,'f',92),(110,480,-2.7,'b',94),(345,535,.2,'f',98),(585,545,1.9,'l',97),(845,520,-.6,'f',96),(215,720,2.2,'l',95),(455,760,-1.5,'l',92),(690,760,.6,'f',96),(935,730,-2.9,'b',98),(80,905,.9,'l',90),(325,925,-.2,'f',92),(570,945,2.7,'l',90),(790,930,-1.3,'f',90)]
    for i,(x,y,a,t,q) in enumerate(M): # stalks lie under everything
        d=sorted(((math.hypot((x-u+500)%1000-500,(y-v+500)%1000-500),u,v) for u,v,*_ in M if (u,v)!=(x,y)))[:2]
        for _,u,v in d: u=x+((u-x+500)%1000-500); v=y+((v-y+500)%1000-500); n=(y-v,u-x); C.line([(x+(u-x)*t2+n[0]*.16*math.sin(math.pi*t2),y+(v-y)*t2+n[1]*.16*math.sin(math.pi*t2)) for t2 in np.linspace(0,1,12)],10,255)
    for x,y,a,t,q in M: {'f':lambda: fruit(C,x,y,a,q),'l':lambda: fan(C,x,y,a,q*.86,11 if q>93 else 9),'b':lambda: bloom(C,x,y,a,q)}[t]()
    m=250
    for _ in range(260):
        o=np.asarray(C.im.resize((m,m),Image.BOX))>40; e=nd.distance_transform_edt(~np.pad(o,40,mode='wrap'))[40:-40,40:-40]*4; j=int(np.argmax(e+r.random(e.shape)*3)); y,x=divmod(j,m); R=e[y,x]
        if R<17: break
        x,y=(x+.5)*4,(y+.5)*4; a=r.random()*TAU
        if R>40: fan(C,x,y,a,R*.80,7)
        elif R>24: C.poly(place(x,y,a,[(R*1.15*math.cos(t),R*.62*math.sin(t)) for t in np.linspace(0,TAU,22)[:-1]]),255); C.line(place(x,y,a,[(-R*.8,0),(R*.8,0)]),3.6,0)
        else: C.poly(place(x,y,a,[(R*.98*math.cos(t)*(1+.18*math.cos(5*t)),R*.80*math.sin(t)*(1+.18*math.cos(5*t))) for t in np.linspace(0,TAU,30)[:-1]]),255)
    return np.asarray(C.im.resize((N,N),Image.BOX),dtype=np.float32)/255
def t_fandam():
    m=draw_fan(); one=np.ones((N,N,3),dtype=np.float32); rep=np.sin(W*150*TAU); tw=np.sin((U+W)*210*TAU); n1=noise(1532,1.4)
    c=one*hexc(0xa5793c)*((1-m)*(.96+.05*rep+.04*n1))[...,None]+one*hexc(0xe3c087)*(m*(1+.03*tw+.03*n1))[...,None]; save('fandam',c,np.clip(m*.8+.06*rep,0,1),.7,.60*(1-m)+.36*m,mean=None); print('fandam: figure %.2f, average %s'%(m.mean(),np.round(c.mean((0,1)),3)))

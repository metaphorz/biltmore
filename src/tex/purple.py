# purple.py : the purple and gold cut velvet of Mrs. Vanderbilt's bedroom (bed, valances, chairs, daybed), drawn leaf by leaf after the chair back in int 311 and 310, straightened and laid over its mirror image.
# Units: 1000 = one repeat across (axis A at 500, axis B at 0), 1300 = one repeat down; the height is squeezed into the square tile, which the material undoes (UVY in mats.js).
# Four grounds, painted over one another: 0 gold satin, 1 dark cut pile, 2 mauve uncut loops, 3 pale gold line
from make import *
HU=1300; GR,DK,MV,LT=0,85,170,255
RIM=.52 # the pale lines are fine: seen from the bed's foot the cloth is black and violet with flecks of gold
def smooth(P,n=10): # Catmull-Rom line through P
    P=[tuple(p) for p in P]; E=[(2*P[0][0]-P[1][0],2*P[0][1]-P[1][1])]+P+[(2*P[-1][0]-P[-2][0],2*P[-1][1]-P[-2][1])]; o=[]
    for i in range(1,len(E)-2):
        a,b,c,d=E[i-1:i+3]
        for k in range(n): t=k/n; o.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in (0,1)))
    return o+[P[-1]]
def side(P,w,k=0): # points beside a line; w(t) = distance to the left
    n=len(P); o=[]
    for i,(a,b) in enumerate(P):
        c,e=P[min(n-1,i+1)],P[max(0,i-1)]; dx,dy=c[0]-e[0],c[1]-e[1]; l=math.hypot(dx,dy) or 1; q=w(i/(n-1)); o.append((a-dy/l*q,b+dx/l*q))
    return o
lens=lambda t,a=.62: math.sin(math.pi*min(1,max(0,t))**a)**.75
class Pat:
    def __init__(s): s.k=4*N/1000; s.n=4*N; s.im=Image.new('L',(s.n,s.n),GR); s.d=ImageDraw.Draw(s.im)
    def each(s,P):
        for mi in (1,-1):
            for ox in (-1000,0,1000):
                for oy in (-HU,0,HU):
                    R=[(((x if mi>0 else 1000-x)+ox)*s.k,(y+oy)*s.n/HU) for x,y in P]; xs=[a for a,_ in R]; ys=[b for _,b in R]
                    if max(xs)<-40 or min(xs)>s.n+40 or max(ys)<-40 or min(ys)>s.n+40: continue
                    yield R
    def poly(s,P,v,rim=0,rv=LT):
        for R in s.each(P):
            if rim: s.d.line(R+R[:2],fill=rv,width=max(1,round(2*RIM*rim*s.k)),joint='curve')
            s.d.polygon(R,fill=v)
    def line(s,P,w,v=LT,tp=None):
        w=w*(RIM*1.15 if v==LT else 1); f=(lambda t:w/2*tp(t)) if tp else (lambda t:w/2); s.poly(side(P,f)+side(P,lambda t:-f(t))[::-1],v)
    def blade(s,P,w,v=DK,rim=3.6,veins=2,lobes=0,edge=0,prof=lens,cv=LT): # long leaf along P: lobes = teeth on each side, edge = row of pale dashes outside (+1 left, -1 right)
        L=smooth(P,14); n=len(L); t0=lambda t:1-.26*(1-abs(math.cos(math.pi*lobes*t)))**1.5 if lobes else 1
        f=lambda t:w/2*(prof(t)*t0(t)+.05); s.poly(side(L,f)+side(L,lambda t:-f(t))[::-1],v,rim,LT)
        for i in range(veins):
            q=(i-(veins-1)/2)/max(1,veins)*1.15; a,b=int(n*(.14+.05*abs(i-(veins-1)/2))),int(n*(.80-.10*abs(q))); M=side(L,lambda t:w*q*.5*prof(t)); s.line(M[a:b],3.4,cv,lambda t:.35+.65*math.sin(math.pi*t)**.5)
        if edge:
            m=max(3,int(sum(math.dist(L[i],L[i+1]) for i in range(n-1))/15))
            for i in range(m):
                t=.10+.78*i/m; j=int(t*(n-1)); c,e=L[min(n-1,j+1)],L[j]; dx,dy=c[0]-e[0],c[1]-e[1]; l=math.hypot(dx,dy) or 1; nx,ny=-dy/l*edge,dx/l*edge; r=f(t)+5; u=9+9*math.sin(math.pi*i/m)
                s.line([(L[j][0]+nx*r,L[j][1]+ny*r),(L[j][0]+nx*(r+u),L[j][1]+ny*(r+u))],8.5,DK); s.line([(L[j][0]+nx*(r+1)+dx/l*7,L[j][1]+ny*(r+1)+dy/l*7),(L[j][0]+nx*(r+u)+dx/l*7,L[j][1]+ny*(r+u)+dy/l*7)],3)
    def fan(s,x,y,r,a0,a1,n,bend=.7,w=.42,v=DK): # wing of curved feathers, each over the next
        for i in range(n):
            t=i/(n-1); a=math.radians(a0+(a1-a0)*t); q=r*(.80+.20*math.sin(math.pi*t)); P=[(x+q*u*math.cos(a+bend*(u-1)),y+q*u*math.sin(a+bend*(u-1))) for u in (.08,.3,.55,.8,1)]; s.blade(P,r*w,v,2.7,1,0,0,lambda t:(math.sin(math.pi*min(1,t*.80+.04)))**.7)
    def rose(s,x,y,r,n=6,a0=0,v=DK,iv=MV,rings=2):
        for k in range(rings):
            R=r*(1,.62)[k]; m=n-k
            for i in range(m):
                a=a0+k*.5+TAU*i/m; c,z=math.cos(a),math.sin(a); g=TAU/m*.56
                P=[(x+R*.12*c,y+R*.12*z)]+[(x+R*q*math.cos(a+u*g),y+R*q*math.sin(a+u*g)) for u,q in ((-.75,.45),(-1,.78),(-.62,.99),(-.18,.93),(.18,.93),(.62,.99),(1,.78),(.75,.45))]; s.poly(P,(v,iv)[k],2.4)
                if R>26: s.line([(x+R*.42*c,y+R*.42*z),(x+R*.74*c,y+R*.74*z)],3)
        s.poly([(x+r*.17*math.cos(t),y+r*.17*math.sin(t)) for t in np.linspace(0,TAU,13)[:-1]],LT); s.poly([(x+r*.09*math.cos(t),y+r*.09*math.sin(t)) for t in np.linspace(0,TAU,11)[:-1]],DK)
    def daisy(s,x,y,r,n=5,a0=0,v=MV): # little flower without outline
        s.poly([(x+r*(.66+.34*math.cos(n*(t-a0)))*math.cos(t),y+r*(.66+.34*math.cos(n*(t-a0)))*math.sin(t)) for t in np.linspace(0,TAU,n*9+1)[:-1]],v); s.poly([(x+r*.2*math.cos(t),y+r*.2*math.sin(t)) for t in np.linspace(0,TAU,9)[:-1]],LT)
    def twig(s,x,y,a,l,v=DK,n=3): # sprig: a stalk with pairs of small leaves
        c,z=math.cos(a),math.sin(a); s.line([(x,y),(x+l*c,y+l*z)],4.5,v)
        for i in range(n):
            t=.30+.62*i/n; q=l*(.44-.08*i)
            for k in (-1,1): b=a+k*.95; s.poly([(x+l*t*c+q*(u*math.cos(b)-h*math.sin(b)),y+l*t*z+q*(u*math.sin(b)+h*math.cos(b))) for u,h in ((0,0),(.3,.2),(.62,.19),(1,0),(.62,-.19),(.3,-.2))],v)
        s.poly([(x+l*(.86+.34*u)*c-l*h*z,y+l*(.86+.34*u)*z+l*h*c) for u,h in ((0,0),(.35,.10),(1,0),(.35,-.10))],v)
    def fill(s,r,lim=10.8): # small leaves and flowers into the largest empty places until only ragged bits of gold are left
        n=400; hy=int(n*1.3)
        for step in range(1400):
            o=np.asarray(s.im.resize((n,hy),Image.NEAREST))!=GR
            for y in (238,62): o[int((y-52)*.4):int((y+58)*.4),:10]=True; o[int((y-52)*.4):int((y+58)*.4),-10:]=True
            q=44; e=nd.distance_transform_edt(~np.pad(o,q,mode='wrap'))[q:-q,q:-q]/.4; e[:,n//2+1:]=0; j=int(np.argmax(e+r.random(e.shape)*2.5)); y,x=divmod(j,n); R=e[y,x]
            if R<lim: break
            x,y=(x+.5)/.4,(y+.5)/.4; t=r.random(); on=min(x,500-x)<R*.55
            if on: x=0 if x<250 else 500
            if R>30 and t<.45 or on and R>20: s.rose(x,y,min(R*1.12,60),6 if R>34 else 5,0 if on else r.random(),DK if r.random()<.55 else MV,MV if r.random()<.6 else DK,2 if R>30 else 1)
            elif t<.36: s.daisy(x,y,R*1.25,5+int(r.random()*3),math.pi/2 if on else r.random()*TAU,MV if r.random()<.55 else DK)
            else: # curled lobed leaf along the longest free direction
                best=(0,0)
                for k in range(16):
                    a=TAU*k/16; l=0
                    while l<95 and s.free(x+l*math.cos(a),y+l*math.sin(a)): l+=6
                    m=0
                    while m<95 and s.free(x-m*math.cos(a),y-m*math.sin(a)): m+=6
                    if l+m>best[0]: best=(l+m,a,l,m)
                L,a,l,m=best; l=min(l+7,62); m=min(m+7,62); c,z=math.cos(a),math.sin(a); b=(1 if r.random()<.5 else -1)*R*.55
                s.blade([(x-m*c,y-m*z),(x-m*.4*c-b*z*.7,y-m*.4*z+b*c*.7),(x+l*.45*c-b*z*.5,y+l*.45*z+b*c*.5),(x+l*c+b*z*.6,y+l*z-b*c*.6)],R*1.75,DK if r.random()<.72 else MV,1.8,1 if R>17 else 0,3)
    def free(s,x,y): return s.im.getpixel((int(x%1000*s.k)%s.n,int((y%HU)*s.n/HU)%s.n))==GR
    def ragged(s,r,share): # the pile spreads over the gold until only SHARE of the cloth is left of it: torn flecks between the leaves, as on the chairs
        a=np.asarray(s.im).copy(); n=s.n; q=90; e=nd.distance_transform_edt(np.pad(a==GR,q,mode='wrap'),sampling=(HU/n,1000/n))[q:-q,q:-q]
        w=sum(k*(lambda z:(z-z.mean())/z.std())(nd.gaussian_filter(r.random((n//4,n//4)),g,mode='wrap')) for g,k in ((2.2,.7),(5,.7))); w=np.asarray(Image.fromarray(((w+w[:,::-1])/2).astype(np.float32)).resize((n,n),Image.BICUBIC))
        v=np.where(a==GR,e-3.1*w,-99); a[(a==GR)&(v<=np.quantile(v,1-share))]=DK; s.im=Image.fromarray(a); s.d=ImageDraw.Draw(s.im)
    def crosses(s): # ragged gold crosses on axis B
        for y in (238,62): s.poly([(u,y+v) for u,v in ((-11,-52),(11,-52),(15,-28),(27,-22),(42,-11),(27,-4),(36,9),(16,15),(14,36),(7,60),(-7,60),(-14,36),(-16,15),(-36,9),(-27,-4),(-42,-11),(-27,-22),(-15,-28))],GR)
def draw_mvel():
    p=Pat(); r=rs(811)
    # small growth first: everything else lies on top of it
    for i in range(46):
        x,y=500*r.random(),HU*r.random(); q=r.random()
        if q<.45: p.twig(x,y,r.random()*TAU,38+34*r.random(),DK if r.random()<.6 else MV)
        elif q<.8: p.daisy(x,y,15+13*r.random(),5+int(r.random()*3),r.random()*TAU,MV if r.random()<.6 else DK)
        else: p.blade([(x,y),(x+30*math.cos(q*40),y+30*math.sin(q*40)),(x+54*math.cos(q*40+.6),y+54*math.sin(q*40+.6))],20,DK,2.6,0)
    # lower half of the repeat: pomegranate on axis A, a full rose on axis B, scrolls between
    for P,w,e in (([(498,1205),(440,1130),(350,1096),(262,1118),(226,1184),(262,1238),(318,1226)],58,-1),([(500,1222),(424,1206),(340,1236),(296,1306),(330,1348)],60,0),([(500,1196),(458,1070),(400,1010),(330,1000)],54,0)): p.blade(P,w,DK,3.0,2,0,e)
    p.rose(0,1132,104,8,TAU/16,DK,MV); p.fan(152,1048,92,150,318,7,-.6); p.rose(196,1282,58,6,.3,MV,DK)
    for P,w in (([(0,1250),(60,1236),(120,1252),(150,1300)],34),([(0,1016),(46,980),(92,984)],30)): p.blade(P,w,DK,2.9,1)
    # branch that swings round the palmette and ends in a feathered wing
    p.blade([(452,604),(350,600),(236,566),(152,494),(114,402),(118,312),(154,228),(214,140),(262,92)],58,DK,2.9,0,0,0,lambda t:min(1,(t+.05)*6,(1.03-t)*5)**.6); p.line(smooth([(320,588),(228,548),(158,476),(130,396)]),3.4,LT,lambda t:math.sin(math.pi*t)**.5)
    p.fan(196,140,122,70,250,9,.75,.36); p.rose(272,196,72,6,.2,DK,MV); p.rose(392,158,58,6,.7,DK,DK); p.rose(330,72,46,5,.1,MV,DK)
    # palmette
    p.blade([(500,590),(470,486),(404,428),(322,420),(252,456),(226,526),(256,590),(312,586)],62,DK,3.1,3,0,1,lambda t:min(1,(t+.04)*5)**.7*(1-.62*t)); p.blade([(494,600),(440,512),(376,482),(318,498),(298,546),(330,574)],36,DK,2.9,1,0,0,lambda t:min(1,(t+.04)*5)**.7*(1-.6*t))
    for x,y,q in ((372,536,17),(404,566,13),(346,522,12)): p.daisy(x,y,q,5,q)
    p.blade([(500,560),(430,410),(344,340),(250,322),(214,356)],76,DK,3.1,2,5); p.blade([(500,520),(456,366),(404,276),(352,232),(320,250)],64,DK,3.0,2,4); p.blade([(500,650),(462,574),(416,552),(384,574)],34,DK,3.0,1)
    p.rose(104,664,80,7,.35,DK,MV); p.blade([(500,694),(420,630),(306,600),(206,616),(166,664)],74,DK,3.1,3,4); p.blade([(500,706),(404,668),(296,672),(214,724),(222,770)],70,DK,3.1,2,4)
    for P,w in (([(500,744),(412,736),(318,760),(262,828),(290,872)],72),([(500,768),(430,776),(362,820),(332,896),(356,930)],68),([(500,796),(456,816),(418,866),(402,936),(420,964)],58),([(500,820),(476,860),(462,912),(462,976)],46)): p.blade(P,w,DK,3.1,2,4)
    for i in range(7): t=i/6; p.poly([(458-184*t+6*math.cos(a),716-6*math.sin(math.pi*t)+6*math.sin(a)) for a in np.linspace(0,TAU,9)[:-1]],LT)
    # arched leaf under it, feathered inside
    p.blade([(330,1000),(302,906),(222,858),(128,874),(66,944)],60,DK,3.1,1,0,-1); p.rose(196,952,44,6,.5,MV,DK); p.twig(96,1000,-1.9,70)
    # stem, bud and pomegranate on the axis (drawn once, alike on both sides)
    p.line([(500,1230),(500,560)],22,DK); p.poly([(500-34*math.sin(math.pi*t)**.8*(1-.3*t)*(1-.18*(i%2)),470-300*t) for i,t in enumerate(np.linspace(0,1,17))]+[(500+34*math.sin(math.pi*t)**.8*(1-.3*t)*(1-.18*(i%2)),470-300*t) for i,t in list(enumerate(np.linspace(0,1,17)))[::-1]],DK,3.6)
    for a,b in ((440,240),): p.line([(500,a),(500,b)],4)
    for t in (.25,.42,.59,.76): y=470-300*t; p.line([(500,y),(482,y-20)],3); 
    O=[(500+70*math.cos(t)*(1-.16*math.sin(t)),1112+84*math.sin(t)) for t in np.linspace(0,TAU,41)[:-1]]; p.poly(O,DK,4)
    for j in range(6):
        for i in range(-3,4):
            x,y=500+i*19+(j%2)*9.5,1052+j*22
            if ((x-500)/58)**2+((y-1112)/72)**2<1: p.poly([(x+7.5*math.cos(a),y+8.5*math.sin(a)) for a in np.linspace(0,TAU,9)[:-1]],MV,1.8)
    for dx,h in ((-34,40),(0,54)): p.blade([(500+dx*.5,1040),(500+dx*.9,1022),(500+dx*1.5,1030-h)],24,DK,3,0)
    p.poly([(500-13,700),(500,684),(513,700),(500,720)],LT); p.poly([(500-9,800),(500,788),(509,800),(500,814)],LT)
    # axis B: small flowers one above the other, ragged gold crosses between
    for y,q,n in ((330,30,6),(400,24,5),(474,34,6),(560,26,5),(784,32,6),(862,26,5)): p.rose(0,y,q,n,0,DK if q>28 else MV,MV,1)
    p.fill(r); p.ragged(r,.145); p.crosses()
    a=np.asarray(p.im); return [np.asarray(Image.fromarray(((a==v)*255).astype(np.uint8)).resize((N,N),Image.BOX),dtype=np.float32)/255 for v in (GR,DK,MV,LT)]
def t_mvel():
    g,d,m,l=[np.roll(x,N//2,1) for x in draw_mvel()]; n1=noise(812,1.5); pile=1+.12*noise(813,.6,lo=60); one=np.ones((N,N,3),dtype=np.float32)
    c=one*hexc(0xb08242)*(g*(1+.06*np.sin(W*170*TAU)+.05*n1))[...,None]+one*hexc(0x150e1a)*(d*pile)[...,None]+one*hexc(0x3a2334)*(m*(1+.10*np.sin(U*230*TAU)))[...,None]+one*hexc(0x75593a)*l[...,None]
    c=c+one*hexc(0x4a2c5c)*(d*np.clip(noise(814,2.6)*.5+.1,0,.55))[...,None]*.38
    save('mvel',c,np.clip(relief(d,3)+.45*m+.2*l,0,1)+d*noise(815,.4,lo=60)*.05,1.6,.42*g+.86*d+.74*m+.5*l,mean=None); print('mvel: gold %.2f dark %.2f mauve %.2f line %.2f, average %s'%(g.mean(),d.mean(),m.mean(),l.mean(),np.round(c.mean((0,1)),3)))

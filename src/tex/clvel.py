# clvel.py : the red and cream velvet of the Claude Room (bed, curtains, cushion), drawn after the cushion in int 147 and 149: wide waving bands, thin stems that curl round a pomegranate, leaves with a ladder of rungs.
# Units as in purple.py: 1000 = one repeat across, 1300 = one repeat down; two columns, the second dropped by half. No mirror image here.
from purple import *
class Pw(Pat):
    def each(s,P):
        for cx,cy in ((0,0),(500,650)):
            for ox in (-1000,0,1000):
                for oy in (-HU,0,HU):
                    R=[((x+cx+ox)*s.k,(y+cy+oy)*s.n/HU) for x,y in P]; xs=[a for a,_ in R]; ys=[b for _,b in R]
                    if max(xs)<-40 or min(xs)>s.n+40 or max(ys)<-40 or min(ys)>s.n+40: continue
                    yield R
def disc(x,y,a,b=None,n=15,t0=0): c,z=math.cos(t0),math.sin(t0); b=b or a; return [(x+a*math.cos(t)*c-b*math.sin(t)*z,y+a*math.cos(t)*z+b*math.sin(t)*c) for t in np.linspace(0,TAU,n)[:-1]]
def draw_clvel():
    p=Pw(); r=rs(77); full=lambda t:min(1,math.sin(math.pi*min(1,max(0,t*.94+.03)))**.42); tipw=lambda t:lens(1-t,.70); T=lambda P:[(500+x,975+y) for x,y in P] # the figure sits in the middle of the wide opening between two bands
    def curl(x,y,R,a0,turn,w,v=DK,q=.20,n=30):
        P=T([(x+R*(1-(1-q)*t)*math.cos(a0+turn*t),y+R*(1-(1-q)*t)*math.sin(a0+turn*t)) for t in np.linspace(0,1,n)]); p.line(P,w,v,lambda t:1-.45*t); p.poly(disc(*P[-1],w*.62,n=13),v)
    def rungs(P,k,step,v=GR,t0=.14,t1=.86):
        Q=smooth(T(P),16); n=len(Q); d=0; tot=sum(math.dist(Q[i],Q[i+1]) for i in range(n-1)); acc=0
        for i in range(1,n-1):
            q=math.dist(Q[i],Q[i-1]); acc+=q; d+=q; t=acc/tot
            if d>step and t0<t<t1: d=0; (a,b),(c,e)=Q[i-1],Q[i+1]; th=math.atan2(e-b,c-a); p.poly(disc(*Q[i],step*.27,k*math.sin(math.pi*t)**.6,13,th),v)
    B=lambda P,w,v=DK,rim=4.4,veins=1,lobes=0,prof=lens: p.blade(T(P),w,v,rim,veins,lobes,0,prof)
    # ---- leaves with a ladder of rungs on both sides, their feathered tips
    for P,w in (([(-222,236),(-262,150),(-250,70),(-204,26)],38),([(-268,-96),(-316,-150),(-322,-206),(-284,-240)],40),([(-226,-172),(-262,-236),(-248,-300),(-206,-322)],40),([(-190,-206),(-176,-270),(-134,-306),(-92,-300)],40)): B(P,w,DK,4.4,1,3)
    P=[(-176,316),(-262,214),(-300,84),(-282,-58),(-216,-178),(-164,-232)]; p.blade(T(P),82,DK,5,0,0,0,full); rungs(P,23,31)
    for P,w in (([(292,-24),(346,-52),(366,-100),(344,-142)],36),([(276,-90),(316,-140),(312,-200),(272,-232)],38),([(240,-128),(238,-196),(196,-240),(150,-238)],38)): B(P,w,DK,4.4,1,3)
    P=[(196,322),(276,226),(312,108),(296,-14),(246,-104),(212,-140)]; p.blade(T(P),66,DK,5,0,0,0,full); rungs(P,18,27)
    # ---- stem that comes from the left band, runs round below and turns up into the flower
    p.line(T(smooth([(-300,214),(-236,316),(-120,384),(16,404),(134,372),(178,300),(158,226),(104,164)],12)),25,DK,lambda t:1-.22*t)
    for P,w in (([(-126,380),(-150,318),(-128,262),(-76,246)],48),([(-30,398),(-10,340),(26,306),(74,302)],44),([(10,402),(64,442),(128,440),(170,410)],40),([(-214,336),(-226,392),(-190,436),(-136,440)],42)): B(P,w,DK,4.4,1,4)
    # ---- the flower: rows of petals over one another like an artichoke, seeds in its heart
    cx,cy,ax=92,150,-2.16; c,z=math.cos(ax),math.sin(ax); F=lambda P:[(cx+u*c-v*z,cy+u*z+v*c) for u,v in P]; O=[(-20,0),(40,-110),(160,-150),(290,-128),(400,-60),(440,0),(400,60),(290,128),(160,150),(40,110)]; p.poly(T(F(smooth(O+[O[0]],8))),GR)
    B(F([(150,0),(250,0),(350,0),(432,0)]),84,DK,6,1,0,tipw)
    for P,w in (([(140,4),(220,46),(310,64),(396,44)],74),([(100,6),(170,78),(262,116),(350,108)],74),([(60,8),(110,96),(196,146),(290,146)],70),([(30,10),(60,96),(130,154),(216,166)],64),([(6,12),(10,84),(56,144),(130,166)],54)):
        for g in (1,-1): B(F([(u,g*v) for u,v in P]),w,DK,6,1,0,tipw)
    for u,v in ((118,0),(158,-26),(158,26),(198,0),(196,-50),(196,50),(238,-24),(238,24),(280,0)): p.poly(T(F(disc(u,v,17,10))),LT); p.poly(T(F(disc(u,v,12,6))),MV)
    for P,w in (([(-6,-4),(24,-48),(70,-70),(112,-66)],40),([(-6,4),(24,48),(70,70),(112,66)],40),([(-10,0),(30,0),(70,0),(104,0)],38)): B(F(P),w,MV,5,1)
    # ---- crown under the upper clasp and hooks on the cream ground
    for P,w in (([(-8,-500),(-54,-436),(-96,-400),(-146,-396)],44),([(8,-500),(54,-436),(96,-400),(146,-396)],44),([(0,-500),(0,-440),(0,-390),(0,-346)],46)): B(P,w,DK,4.4,1,3)
    for x,y,R,a,t in ((-96,-352,30,.2,4.8),(92,-340,30,3.0,-4.8),(-330,10,24,.6,5.0),(-94,316,26,2.4,-4.8),(218,-300,26,.4,4.8),(76,-246,28,2.0,4.8),(-60,214,24,.4,5.0),(250,30,20,2.4,4.8),(214,-10,22,0,4.8)): curl(x,y,R,a,t,8.5)
    # ---- wide waving band: pale line inside both edges, half leaves and seeds within
    W2=100; C=[(250+178*math.sin(TAU*y/HU),y) for y in np.linspace(-90,HU+90,190)]; f=lambda q:(lambda t:q)
    p.poly(side(C,f(W2/2+10))+side(C,f(-W2/2-10))[::-1],GR); p.poly(side(C,f(W2/2))+side(C,f(-W2/2))[::-1],DK)
    for s in (1,-1): p.poly(side(C,f(s*(W2/2-9)))+side(C,f(s*(W2/2-13)))[::-1],LT)
    n=len(C)
    for i in range(6,n-12,8):
        s=1 if (i//8)%2 else -1; a,b=C[i-1],C[i+1]; l=math.dist(a,b); tx,ty=(b[0]-a[0])/l,(b[1]-a[1])/l; nx,ny=-ty*s,tx*s; o=C[i]; q=lambda P:[(o[0]+nx*u+tx*v,o[1]+ny*u+ty*v) for u,v in P]
        p.blade(q([(32,-26),(8,-8),(-10,24),(-6,60)]),27,MV,3.6,1); p.blade(q([(32,-2),(20,14),(14,36)]),15,MV,3,0)
        for u,v in ((-22,-12),(-30,4),(-14,2),(-26,20)): p.poly(q(disc(u,v,4.4,n=9)),LT)
    # ---- clasp of three leaves where two bands touch
    for P,w in (([(404,248),(450,296),(500,312),(550,296),(596,248)],44),([(404,402),(450,354),(500,338),(550,354),(596,402)],44),([(430,325),(470,325),(530,325),(570,325)],52)): p.blade(P,w,DK,5,1,0,0,full)
    p.poly(disc(500,325,15),LT); p.poly(disc(500,325,9),DK)
    # ---- small hooks and buds into the largest empty places
    from scipy.ndimage import distance_transform_edt as edt
    n=220; hy=int(n*1.3); u=1000/n
    for step in range(240):
        g=np.asarray(p.im.resize((n,hy),Image.BOX))<20; e=edt(np.tile(g,(3,3)))[hy:2*hy,n:2*n]*u; k=int(e.argmax()); y,x=divmod(k,n); R=e.flat[k]
        if R<17: break
        x,y=(x+.5)*u,(y+.5)*u; a=r.uniform(0,TAU); q=R*.80
        if R>34: p.blade([(x-q*math.cos(a),y-q*math.sin(a)),(x-q*.3*math.cos(a+.7),y-q*.3*math.sin(a+.7)),(x+q*.4*math.cos(a-.6),y+q*.4*math.sin(a-.6)),(x+q*math.cos(a),y+q*math.sin(a))],q*.62,DK,3.6,1,3)
        else: g1=1 if r.uniform()<.5 else -1; P=[(x+q*(1-.72*t)*math.cos(a+g1*4.6*t),y+q*(1-.72*t)*math.sin(a+g1*4.6*t)) for t in np.linspace(0,1,24)]; p.line(P,6.4,DK,lambda t:1-.4*t); p.poly(disc(*P[-1],4.6,n=11),DK)
    a=np.asarray(p.im); return [np.asarray(Image.fromarray(((a==v)*255).astype(np.uint8)).resize((N,N),Image.BOX),dtype=np.float32)/255 for v in (GR,DK,MV,LT)]
def t_clvel():
    g,d,m,l=draw_clvel(); n1=noise(412,1.5); pile=1+.15*noise(413,.6,lo=60); one=np.ones((N,N,3),dtype=np.float32); rib=1+.05*np.sin(W*190*TAU)+.05*n1
    c=one*hexc(0xe9dcc0)*(g*rib)[...,None]+one*hexc(0x6a1f1b)*(d*pile)[...,None]+one*hexc(0x7d2c24)*(m*pile)[...,None]+one*hexc(0xd2b496)*l[...,None]
    save('clvel',c,np.clip(relief(d+m,3)+.10*l,0,1)+(d+m)*noise(414,.4,lo=60)*.05,1.6,.55*g+.88*(d+m)+.6*l,mean=None); print('clvel: cream %.2f red %.2f inner %.2f line %.2f, average %s'%(g.mean(),d.mean(),m.mean(),l.mean(),np.round(c.mean((0,1)),3)))

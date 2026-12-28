# rosedam.py : the crimson damask of the Library chairs and sofas after int 269 and 271: cabbage roses with leaves, a small flower and berries on a finely dotted ground, half-drop repeat.
# Units: 1000 = one repeat across (.29 m), HR = one repeat down (.50 m); squeezed into the square tile, which the material undoes (UVY in mats.js). Tones: 0 ground, 1 dots, 2 mid pink, 3 light pink
from make import *
HR=1724; K4=4*N
from purple import smooth, side
class R4:
    def __init__(s): s.im=Image.new('L',(K4,K4),0); s.d=ImageDraw.Draw(s.im); s.o=(0,0,0,1)
    def at(s,x,y,a=0,k=1): s.o=(x,y,a,k)
    def poly(s,P,v):
        X,Y,a,k=s.o; c,z=math.cos(a)*k,math.sin(a)*k; Q=[(X+x*c-y*z,Y+x*z+y*c) for x,y in P]
        for cx,cy in ((0,0),(500,HR/2)):
            for ox in (-1000,0,1000):
                for oy in (-HR,0,HR):
                    q=[((x+cx+ox)*K4/1000,(y+cy+oy)*K4/HR) for x,y in Q]; xs=[t[0] for t in q]; ys=[t[1] for t in q]
                    if max(xs)<0 or min(xs)>K4 or max(ys)<0 or min(ys)>K4: continue
                    s.d.polygon(q,fill=v*85)
    def line(s,P,w,v,tp=lambda t:1): s.poly(side(P,lambda t:w/2*tp(t))+side(P,lambda t:-w/2*tp(t))[::-1],v)
def arc(x,y,rx,ry,a0,a1,n=22): return [(x+rx*math.cos(t),y+ry*math.sin(t)) for t in np.linspace(a0,a1,n)]
def draw_rose():
    p=R4(); sm=lambda t:math.sin(math.pi*min(1,max(0,t)))**.6
    def petal(a,r0,r1,w,lobes,v=3,edge=7,hatch=0): # fan-shaped petal with a scalloped rim, outlined in the ground colour
        def F(e): return [(r0*math.cos(a+u*w*.35),r0*math.sin(a+u*w*.35)) for u in (-1,0,1)]+[((r1+e)*(1-.16*abs(u)**3+.035*math.cos(u*math.pi*lobes))*math.cos(a+u*(w+e/r1)),(r1+e)*(1-.16*abs(u)**3+.035*math.cos(u*math.pi*lobes))*math.sin(a+u*(w+e/r1))) for u in np.linspace(1,-1,34)]
        p.poly(F(edge),0); p.poly(F(0),v)
        for i in range(hatch):
            u=(i+.5)/hatch*2-1; b=a+u*w*.74; p.line([(r1*q*math.cos(b),r1*q*math.sin(b)) for q in (.36,.52,.62+.12*(1-u*u))],4.4,0,lambda t:1-.6*t)
    def leaf(P,w,teeth=7,veins=7): # serrated leaf along P with dark midrib and side veins
        L=smooth(P,14); n=len(L); f=lambda t:w/2*(math.sin(math.pi*min(1,t*.96+.03)**.72)**.85)*(1-.24*((t*teeth)%1))+2; E=side(L,f)+side(L,lambda t:-f(t))[::-1]; p.poly([(x,y) for x,y in side(L,lambda t:f(t)+7)+side(L,lambda t:-f(t)-7)[::-1]],0); p.poly(E,3); p.line(L[2:n-3],7,0,lambda t:1-.65*t)
        for i in range(veins):
            t=.12+.74*i/veins; j=int(t*(n-1)); a,b=L[max(0,j-1)],L[j+1]; th=math.atan2(b[1]-a[1],b[0]-a[0])
            for g in (1,-1): l=f(t)*1.05; x,y=L[j]; p.line([(x,y),(x+l*.55*math.cos(th+g*.75),y+l*.55*math.sin(th+g*.75)),(x+l*math.cos(th+g*.62),y+l*math.sin(th+g*.62))],4.6,0,lambda t:1-.6*t)
    def ell(x,y,rx,ry,a,v,n=30,sc=0,k=0): c,z=math.cos(a),math.sin(a); return [(x+u*c-w*z,y+u*z+w*c) for u,w in (((rx*(1+sc*math.cos(k*t)))*math.cos(t),(ry*(1+sc*math.cos(k*t)))*math.sin(t)) for t in np.linspace(0,TAU,n)[:-1])]
    def big(P,w,teeth,g): # broad leaf with coarse teeth; the half on side g is woven in the mid tone
        L=smooth(P,16); n=len(L); f=lambda t:w/2*math.sin(math.pi*min(1,max(0,t*.97+.02))**.64)**.86*(1-.24*((t*teeth)%1)**1.4)+1; o=lambda e:side(L,lambda t:f(t)+e)+side(L,lambda t:-f(t)-e)[::-1]; p.poly(o(8),0); p.poly(o(0),3)
        M=L[int(n*.10):int(n*.90)]; p.poly(side(M,lambda t:g*f(.10+.80*t)*.74)+M[::-1],2); p.line(L[1:n-3],9,0,lambda t:1-.6*t)
        for q in range(teeth):
            t=.10+.78*q/teeth; k=int(t*(n-1)); a,b=L[max(0,k-1)],L[k+1]; th=math.atan2(b[1]-a[1],b[0]-a[0])
            for h in (1,-1): l=f(t)*1.10; x,y=L[k]; p.line([(x,y),(x+l*.55*math.cos(th+h*.9),y+l*.55*math.sin(th+h*.9)),(x+l*math.cos(th+h*.72),y+l*math.sin(th+h*.72))],6,0,lambda t:1-.6*t)
    def bloss(x,y,r,a,k=5):
        for i in range(k): b=a+TAU*i/k; p.poly(ell(x+r*.60*math.cos(b),y+r*.60*math.sin(b),r*.46,r*.40,b,3,16),0)
        for i in range(k): b=a+TAU*i/k; p.poly(ell(x+r*.60*math.cos(b),y+r*.60*math.sin(b),r*.40,r*.33,b,3,16),3)
        p.poly(ell(x,y,r*.17,r*.17,0,0,12),0)
    p.at(0,0)
    # ---- stem, broad leaves, small flower, sprig of blossoms
    p.line(smooth([(520,500),(560,600),(552,700),(600,800),(690,868)],10),15,3,lambda t:1-.4*t); p.line(smooth([(556,640),(480,690),(400,680),(330,700)],10),11,3); p.line(smooth([(552,720),(500,800),(520,880)],8),9,3)
    big([(400,470),(300,520),(180,520),(60,440)],250,5,1); big([(630,480),(740,560),(860,560),(985,450)],240,5,-1); big([(690,300),(790,250),(880,240),(960,190)],150,4,1); big([(585,610),(690,650),(790,680),(900,660)],170,4,1); big([(470,560),(400,620),(300,640),(210,600)],140,4,-1)
    for a in (-2.9,-1.75,-.6,.55,1.7): b=a; p.poly(ell(300+52*math.cos(b),770+52*math.sin(b),60,46,b,3),0); p.poly(ell(300+52*math.cos(b),770+52*math.sin(b),52,38,b,3),3)
    p.poly(ell(300,770,24,24,0,0),0); p.poly(ell(300,770,13,13,0,3),3); big([(236,800),(190,850),(180,910)],60,3,1); big([(330,826),(360,880),(420,900)],56,3,-1)
    for x,y,r,a in ((590,880,46,.2),(660,850,44,.9),(720,900,46,.4),(640,940,46,0),(560,950,42,.7),(700,970,42,1.1),(610,1005,40,.3),(664,1034,32,.2),(500,905,36,.5)): bloss(x,y,r,a)
    # ---- the rose half from the side: scalloped rim behind, cup with a dark eye, broad petals falling to the left and in front
    X,Y=570,268
    for q in range(9): b=math.radians(-212+q*30); p.poly(ell(X+142*math.cos(b),Y+136*math.sin(b),86,60,b,2),0); p.poly(ell(X+142*math.cos(b),Y+136*math.sin(b),77,51,b,2),3); p.poly(ell(X+122*math.cos(b),Y+116*math.sin(b),66,38,b,2),2)
    for x,y,rx,ry,a in ((392,330,150,104,-.55),(700,392,112,84,.75),(452,424,150,96,.35),(600,446,140,86,-.18)):
        p.poly(ell(x,y,rx+9,ry+9,a,0,44,.030,6),0); p.poly(ell(x,y,rx,ry,a,3,44,.030,6),3); c,z=math.cos(a),math.sin(a)
        for u in np.linspace(-.72,.72,8): P=[(rx*u*k1,ry*(.92*math.sqrt(1-u*u))*k2) for k1,k2 in ((.86,.52),(.94,.74),(1,.93))]; p.line([(x+q*c-w*z,y+q*z+w*c) for q,w in P],5.4,0,lambda t:.4+.6*t)
    p.poly(ell(X-6,Y+26,112,98,-.3,0,40),0); p.poly(ell(X-6,Y+26,103,89,-.3,3,40),3) # cup
    A,B,cr=X+4,Y-8,lambda P:[(A+q*math.cos(.32)-w*math.sin(.32),B+q*math.sin(.32)+w*math.cos(.32)) for q,w in P]; p.poly(cr(arc(0,0,70,42,math.pi,TAU)+arc(0,-2,66,8,0,math.pi)[1:-1]),0)
    for k in range(8): t=-1.05+k*.30; p.line([(A-4+26*math.sin(t),B+4+10*math.cos(t)),(A-10+(62+8*(k%2))*math.sin(t),B+6+(52+14*(k%2))*math.cos(t))],4.6,0,lambda t:1-.75*t)
    p.line(smooth([(X-104,Y+40),(X-60,Y+96),(X+6,Y+112),(X+76,Y+82)],10),8,0,sm); p.line(smooth([(X-84,Y+4),(X-66,Y+56),(X-14,Y+84)],8),5,0,sm)
    q=np.asarray(p.im).reshape(2*N,2,2*N,2); ly=[(q==v*85).mean((1,3),dtype=np.float32) for v in (0,2,3)]; lo=ly[0] # share of bare ground
    y,x=np.mgrid[0:2*N,0:2*N].astype(np.float32); nx,ny=44,76; u,v=x/(2*N)*nx,y/(2*N)*ny; w=(v.astype(int)%2)*.5; du=((u+w)%1-.5); dv=(v%1-.5)*1.0; dots=np.clip((.30-np.hypot(du,dv*1.0))*9+.5,0,1)*np.clip(lo*6-5,0,1)
    m,l=ly[1],ly[2]; g=np.clip(1-l-m,0,1); du2=np.hypot((u*1.5)%1-.5,(v*1.5)%1-.5); k=np.clip((.36-du2)*7+.5,0,1); l=l+m*(1-k)*.75; m=m*k+m*(1-k)*.25 # the mid tone is light pink with small holes
    half=lambda q:np.asarray(Image.fromarray((np.clip(q,0,1)*255).astype(np.uint8)).resize((N,N),Image.BOX),dtype=np.float32)/255
    return half(g*(1-dots)),half(g*dots),half(m),half(l)
def t_rosedam():
    g,o,m,l=draw_rose(); n1=noise(421,1.5); one=np.ones((N,N,3),dtype=np.float32); sat=1+.05*np.sin((U*210+W*60)*TAU)+.05*n1; rib=1+.06*np.sin(W*300*TAU)
    c=one*hexc(0x8a1632)*(g*rib)[...,None]+one*hexc(0xb43c5a)*o[...,None]+one*hexc(0xa83050)*(m*rib)[...,None]+one*hexc(0xd6668a)*(l*sat)[...,None]
    save('rosedam',c,np.clip(.55*l+.4*m+.35*o,0,1),1.0,.62*g+.60*o+.52*m+.40*l,mean=None); print('rosedam: ground %.2f dots %.2f mid %.2f light %.2f, average %s'%(g.mean(),o.mean(),m.mean(),l.mean(),np.round(c.mean((0,1)),3)))

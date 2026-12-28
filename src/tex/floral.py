# floral.py : one garden for the printed cottons, the needlework and the blue-and-white china: two winding stems a half drop apart with peonies, tulips, small flowers, buds and veined leaves. Drawn three times too large, painter's order, seamless
import math, numpy as np
from PIL import Image, ImageDraw
from make import *
def h3(c): return ((c>>16)&255,(c>>8)&255,c&255)
def bz(P,n=18):
    a,b,c,d=[np.array(p,float) for p in P]; t=np.linspace(0,1,n)[:,None]; return ((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d)
class Garden:
    def __init__(s,ground,seed):
        s.n=3*N; s.im=Image.new('RGB',(s.n,s.n),h3(ground)); s.hm=Image.new('L',(s.n,s.n),0); s.d=ImageDraw.Draw(s.im); s.e=ImageDraw.Draw(s.hm); s.r=np.random.default_rng(seed); s.at=[]
    def poly(s,P,c,h=None):
        P=np.asarray(P,float); a,b=P.min(0),P.max(0)
        for ox in range(-math.floor(b[0]),1-math.floor(a[0])):
            for oy in range(-math.floor(b[1]),1-math.floor(a[1])):
                Q=[((x+ox)*s.n,(y+oy)*s.n) for x,y in P]; s.d.polygon(Q,fill=h3(c))
                if h is not None: s.e.polygon(Q,fill=int(h*255))
    def line(s,P,w,c,h=None,tp=None):
        P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.maximum(1e-9,np.hypot(T[:,0],T[:,1]))[:,None]; M=np.stack([-T[:,1],T[:,0]],1); t=np.linspace(0,1,len(P)); k=(w/2*(np.array([tp(q) for q in t]) if tp else 1.0)*np.ones(len(P)))[:,None]; s.poly(np.concatenate([P+M*k,(P-M*k)[::-1]]),c,h)
    # petal from a base point: direction a, length l, half width w, rim with k scallops
    def petal(s,x,y,a,l,w,k=3,dep=.08,base=.16):
        t=np.linspace(0,1,34); u=2*t-1; r=l*(1-.30*np.abs(u)**2.4)*(1+dep*np.abs(np.cos(k*math.pi*(u+1)/2))-dep*.5); q=u*w/l*1.15; X=r*np.cos(q); Y=r*np.sin(q); n0=math.hypot(X[0],Y[0]); b=[(base*l*.2,-w*base),(0,0),(base*l*.2,w*base)]
        P=[(p,o) for p,o in zip(X,Y)]; P=[(b[0])]+P+[(b[2])]; c,z=math.cos(a),math.sin(a); return [(x+p*c-o*z,y+p*z+o*c) for p,o in P]
    def scale(s,P,x,y,k): return [(x+(p-x)*k,y+(q-y)*k) for p,q in P]
    def ring(s,x,y,R,n,a0,w,pal,k=3,veins=3,h=(.5,.8),squash=1.0,out=.05):
        D,Mi,L,O=pal; order=list(range(n)); 
        for i in order:
            a=a0+TAU*i/n+s.r.normal(0,.05); l=R*(1+s.r.normal(0,.04)); P=s.petal(x,y,a,l,w*l,k); s.poly(s.scale(P,x,y,1+out),O,h[0]*.4); s.poly(P,L,h[1]); s.poly(s.scale(P,x,y,.80),Mi,(h[0]+h[1])/2); s.poly(s.scale(P,x,y,.52),D,h[0])
            for v in range(veins):
                q=a+(v-(veins-1)/2)*w*.55; s.line([(x+l*.34*math.cos(q),y+l*.34*math.sin(q)),(x+l*.60*math.cos(q),y+l*.60*math.sin(q)),(x+l*.86*math.cos(q),y+l*.86*math.sin(q))],l*.022,D,h[0]*.8,lambda t:1-.8*t)
    def peony(s,x,y,R,a,pal,eye):
        s.at.append((x%1,y%1,R)); s.ring(x,y,R,8,a,.62,pal,3); s.ring(x,y,R*.70,7,a+.35,.62,pal,3,h=(.6,.9)); s.ring(x,y,R*.44,5,a+.1,.74,pal,2,2,h=(.7,1)); s.disc(x,y,R*.14,eye[0],.6)
        for i in range(9): q=a+TAU*i/9; s.disc(x+R*.17*math.cos(q),y+R*.17*math.sin(q),R*.036,eye[1],.9)
    def disc(s,x,y,r,c,h=None): s.poly([(x+r*math.cos(t),y+r*math.sin(t)) for t in np.linspace(0,TAU,20)[:-1]],c,h)
    def small(s,x,y,R,a,pal,eye,n=5):
        s.at.append((x%1,y%1,R)); s.ring(x,y,R,n,a,.72 if n<6 else .52,pal,2,1,out=.08); s.disc(x,y,R*.22,eye[0],.7); s.disc(x,y,R*.11,eye[1],.9)
    def tulip(s,x,y,R,a,pal,green): # seen from the side, opening in direction a
        s.at.append((x%1,y%1,R*.8)); D,Mi,L,O=pal; c,z=math.cos(a),math.sin(a); f=lambda P:[(x+R*(p*c-o*z),y+R*(p*z+o*c)) for p,o in P]; side=lambda m:[(-.02,0)]+[tuple(q) for q in bz([(0,0),(.20,.62*m),(.80,.70*m),(1.12,.42*m)],14)]+[tuple(q) for q in bz([(1.12,.42*m),(.80,.30*m),(.60,.12*m),(.40,.02*m)],10)]
        for m in (-1,1): P=f(side(m)); g=np.mean(P,0); s.poly(s.scale(P,*g,1.09),O,.3); s.poly(P,Mi,.7); s.line(f(bz([(.10,.10*m),(.34,.40*m),(.70,.50*m),(1.0,.42*m)],12)),R*.10,D,.5,lambda t:math.sin(math.pi*t)**.7+.05); s.line(f(bz([(.16,.20*m),(.40,.52*m),(.74,.58*m),(1.04,.44*m)],12)),R*.05,L,.9,lambda t:math.sin(math.pi*t)+.05)
        P=f([(-.02,-.05)]+[tuple(q) for q in bz([(0,-.12),(.30,-.44),(.72,-.36),(1.02,0)],14)]+[tuple(q) for q in bz([(1.02,0),(.72,.36),(.30,.44),(0,.12)],14)]); g=np.mean(P,0); s.poly(s.scale(P,*g,1.08),O,.4); s.poly(P,L,.95); s.poly(s.scale(P,*f([(0,0)])[0],.72),Mi,.85)
        for m in (-.5,0,.5): s.line(f(bz([(.08,.05*m),(.30,.50*m),(.62,.44*m),(.84,.12*m)],10)),R*.055,D,.6,lambda t:1-.85*t)
        for m in (-1,1): s.line(f(bz([(.02,0),(.02,.22*m),(.16,.40*m),(.34,.44*m)],10)),R*.13,green[1],.6,lambda t:1-.9*t)
    def bud(s,x,y,R,a,pal,green):
        D,Mi,L,O=pal; c,z=math.cos(a),math.sin(a); f=lambda P:[(x+R*(p*c-o*z),y+R*(p*z+o*c)) for p,o in P]; P=f([tuple(q) for q in bz([(0,0),(.20,-.52),(.80,-.44),(1.05,0)],12)]+[tuple(q) for q in bz([(1.05,0),(.80,.44),(.20,.52),(0,0)],12)]); g=np.mean(P,0); s.poly(s.scale(P,*g,1.12),O,.3); s.poly(P,Mi,.8); s.line(f([(.3,0),(.6,.03),(1.0,0)]),R*.20,L,.9,lambda t:math.sin(math.pi*t)+.05)
        for m in (-1,0,1): s.line(f(bz([(-.05,0),(.10,.30*m),(.36,.40*m),(.62,.26*m)],10)),R*.20,green[1],.6,lambda t:1-.9*t)
    def leaf(s,x,y,a,l,w,bend,green,teeth=0,out=None):
        D,Mi,L,O=green; c,z=math.cos(a),math.sin(a); S=bz([(x,y),(x+l*.33*c,y+l*.33*z),(x+l*.70*math.cos(a+bend*.6),y+l*.70*math.sin(a+bend*.6)),(x+l*math.cos(a+bend),y+l*math.sin(a+bend))],30); T=np.gradient(S,axis=0); T/=np.hypot(T[:,0],T[:,1])[:,None]; M=np.stack([-T[:,1],T[:,0]],1); t=np.linspace(0,1,30)
        k=w*np.sin(math.pi*t**.80)**.85*(1+(teeth and .16*np.abs(((t*teeth)%1)-.0)-.05)); g=w*.10; A=S+M*k[:,None]; B=S-M*k[:,None]; s.poly(np.concatenate([S+M*(k+g)[:,None],(S-M*(k+g)[:,None])[::-1]]),O,.25); s.poly(np.concatenate([A,S[::-1]]),L,.7); s.poly(np.concatenate([B,S[::-1]]),Mi,.6)
        for i in range(4,27,4):
            for m,cc in ((1,Mi),(-1,D)):
                j=min(29,i+4); e=S[j]+M[j]*m*k[j]*.82; s.line([S[i],(S[i]+e)/2+T[i]*l*.012,e],w*.09,cc,.45,lambda t:1-.7*t)
        s.line(S,w*.16,D,.4,lambda t:1-.8*t)
    def stem(s,P,w,c,o): s.line(P,w*1.7,o,.2); s.line(P,w,c,.55)
def garden(seed,ground,fl,gr,stem,eye,dense=1.0,scale=1.0):
    g=Garden(ground,seed); r=g.r; W=.115; path=lambda k,t:(.25+.5*k+W*math.sin(TAU*(t+.5*k)),t); D=lambda k,t:math.atan2(1,W*TAU*math.cos(TAU*(t+.5*k)))
    B=[] # (kind, x, y, R, angle, palette, base point)
    for k in (0,1):
        for j,(t,sd,ln,kind,R) in enumerate(((.06,1,.135,'p',.098),(.30,-1,.150,'t',.085),(.52,1,.120,'p',.080),(.72,-1,.130,'s',.056),(.90,-1,.120,'t',.074))):
            t=(t+.5*k)%1; x,y=path(k,t); a=D(k,t)-math.pi+sd*1.05+r.normal(0,.08); a2=a+sd*.55; e=(x+ln*math.cos(a2),y+ln*math.sin(a2)); B.append((kind,e[0],e[1],R*scale,a2,fl[(j+k*2)%len(fl)],(x,y,a)))
    for k in (0,1): # leaves first, then stems, then flowers on top
        for i in range(int(13*dense)): t=(i+.35)/int(13*dense); x,y=path(k,t); sd=1 if i%2 else -1; q=D(k,t)-math.pi+sd*(.75+.25*r.random()); g.leaf(x,y,q,(.105+.045*r.random())*scale,.021*scale,sd*(.5+.6*r.random()),gr[i%len(gr)],5 if i%3 else 0)
    for kind,x,y,R,a,pl,(bx,by,a0) in B:
        P=bz([(bx,by),(bx+.05*math.cos(a0),by+.05*math.sin(a0)),(x-.05*math.cos(a),y-.05*math.sin(a)),(x,y)],20); g.stem(P,.0040,stem[0],stem[1])
        for i in (7,12): sd=1 if i==7 else -1; T=P[i+1]-P[i]; g.leaf(P[i][0],P[i][1],math.atan2(T[1],T[0])+sd*.8,.062*scale,.013*scale,sd*.6,gr[(i+1)%len(gr)])
    for k in (0,1): g.stem(np.array([path(k,t) for t in np.linspace(-.02,1.02,140)]),.0052,stem[0],stem[1])
    for kind,x,y,R,a,pl,_ in B:
        if kind=='p':
            for i in range(4): q=a+i*TAU/4+.5; g.leaf(x+R*.55*math.cos(q),y+R*.55*math.sin(q),q,R*.85,R*.19,.5 if i%2 else -.5,gr[i%len(gr)],4)
            g.peony(x,y,R,a,pl,eye)
        elif kind=='t': g.tulip(x-R*.5*math.cos(a),y-R*.5*math.sin(a),R*1.05,a,pl,gr[0])
        else: g.small(x,y,R,a,pl,eye,6)
    # little sprigs in the largest empty places
    occ=np.asarray(g.im.resize((256,256),Image.BOX),float); gd=np.array(h3(ground)); m=np.abs(occ-gd).sum(2)>26
    from scipy.ndimage import distance_transform_edt as edt
    for i in range(int(46*dense)):
        d=edt(np.tile(~m,(3,3)))[256:512,256:512]; j=int(d.argmax()); yy,xx=divmod(j,256); rad=d.flat[j]/256
        if rad<.020: break
        x,y=(xx+.5)/256,(yy+.5)/256; R=min(rad*.62,.030*scale); a=r.random()*TAU; pl=fl[int(r.random()*len(fl))]
        if rad>.034:
            for sd in (-1,1): g.leaf(x,y,a+sd*1.9,R*1.9,R*.42,sd*.5,gr[i%len(gr)])
        if i%3==2: g.bud(x-R*.5*math.cos(a),y-R*.5*math.sin(a),R*1.3,a,pl,gr[0])
        else: g.small(x,y,R,a,pl,eye,5)
        YY,XX=np.mgrid[0:256,0:256]; dx=np.minimum(abs(XX-xx),256-abs(XX-xx)); dy=np.minimum(abs(YY-yy),256-abs(YY-yy)); m|=np.hypot(dx,dy)<(R*1.55 if rad<=.034 else R*2.1)*256
    im=np.asarray(g.im.resize((N,N),Image.LANCZOS),np.float32)/255; H=np.asarray(g.hm.resize((N,N),Image.BOX),np.float32)/255; lin=np.where(im<=.04045,im/12.92,((im+.055)/1.055)**2.4); return lin.astype(np.float32),H
G3=((0x33502c,0x5c7c42,0x86a05a,0x24381e),(0x3c5530,0x708448,0x9cac66,0x283a20),(0x2f5048,0x558070,0x82a890,0x1e3630))
def t_chintz(): # glazed English cotton: roses on cream
    c,H=garden(126,0xf1e8d5,((0x8e2038,0xc85a6a,0xeaa4a4,0x641428),(0xa04a30,0xd88a58,0xf0c49a,0x6e301c),(0x5a3a7c,0x8a6cab,0xbca6d2,0x3c2658),(0x9c2c50,0xd87a92,0xf2c0c8,0x6c1a38)),G3,(0x7a6a3c,0x4a4024),(0x8a5a1c,0xe8c060)); save('chintz',c,H*.4+.1*noise(127,1.5),1,.45,mean=None); print('chintz average',np.round(c.mean((0,1)),3))
def t_needle(): # wool on canvas, dark brown ground, muted colours, small stitches
    c,H=garden(120,0x43332a,((0x7a3024,0xb05c44,0xd49a78,0x3a1c16),(0x8a6a38,0xc49c58,0xe4cc92,0x4a3820),(0x3c4c64,0x6c8098,0xa4b4c0,0x222c3c)),((0x40502e,0x68784a,0x94a070,0x28301e),(0x35524c,0x5c7c70,0x8aa694,0x20322e)),(0x8c8050,0x3a3222),(0x5a3418,0xe0c078)); st=(np.sin((U+W)*170*TAU)*.5+.5)*(.6+.4*np.sin((U-W)*170*TAU)**2); save('needle',c*(.74+.40*st[...,None])*(1+.07*noise(121,1.2))[...,None],st*.7+H*.5,1.4,.72+.1*st,mean=None); print('needle average',np.round(c.mean((0,1)),3))
def t_toile(): # one blue on cream
    c,H=garden(124,0xefe6d2,((0x2f4c80,0x7e98be,0xd4dbe0,0x2a4474),(0x3c5a8c,0x90a8c8,0xdde2e2,0x2f4a7c)),((0x34548a,0x8aa2c4,0xc4d0dc,0x2c487a),(0x3a5a90,0xa0b4ce,0xd2dae0,0x2c487a)),(0x44639a,0x2f4c80),(0x2c487a,0xe4e0d4)); st=np.sin(U*220*TAU)*.5+.5; save('toile',c*(.95+.08*st[...,None]),H*.2+st*.2,1.0,.62,mean=None); print('toile average',np.round(c.mean((0,1)),3))
def t_china(): # cobalt under the glaze: three washes, outlines, a breath of blue in the white
    c,H=garden(140,0xe9eef3,((0x1c3888,0x5478bc,0xb4c8e6,0x142a70),(0x203f92,0x6a8cc8,0xc8d6ea,0x142a70)),((0x1a3684,0x3e62ac,0x7c9ad0,0x142a70),(0x213f90,0x5a7cbe,0x9ab2da,0x142a70)),(0x2c4c9c,0x1a3480),(0x142a70,0xe4ebf2),dense=.85); b=blur(np.clip(1-c[...,0]*1.1,0,1),2.2); k=1+.05*noise(141,1.8); c=c*(1-.10*b)[...,None]*k[...,None]+W3(.02,.05,.14)*(b*.10)[...,None]; save('china',np.clip(c,0,1),None,0,.5,mean=None); print('china average',np.round(c.mean((0,1)),3))
class Strip(Garden): # drawn in centimetres on a strip sx wide and sy high
    def __init__(s,ground,seed,sx,sy): Garden.__init__(s,ground,seed); s.sx,s.sy=sx,sy
    def poly(s,P,c,h=None): Garden.poly(s,np.asarray(P,float)/np.array([s.sx,s.sy]),c,h)
def acan(g,P,w,n,pal,tip=1): # acanthus: lobes on both sides of the spine P, light outer edge, dark rib
    D,Mi,L,O=pal; S=np.asarray(P,float); T=np.gradient(S,axis=0); T/=np.maximum(1e-9,np.hypot(T[:,0],T[:,1]))[:,None]; M=np.stack([-T[:,1],T[:,0]],1); m=len(S); t=np.linspace(0,1,m); env=np.sin(math.pi*np.clip(t*.90+.06,0,1))**.75
    lob=lambda ph:.62+.48*np.abs(np.sin(math.pi*(n*t+ph)))**.8; a,q=w*env*lob(0),w*env*lob(.5); rim=w*.13
    g.poly(np.concatenate([S+M*(a+rim)[:,None],(S-M*(q+rim)[:,None])[::-1]]),O,.3); g.poly(np.concatenate([S+M*a[:,None],(S-M*q[:,None])[::-1]]),Mi,.7); g.poly(np.concatenate([S+M*a[:,None],(S+M*(a*.45)[:,None])[::-1]]),L,.95); g.poly(np.concatenate([S-M*(q*.55)[:,None],(S-M*q[:,None])[::-1]]),D,.5)
    for k in range(2*n-1):
        i=int((k+.6)/(2*n)*m); i=min(m-4,max(2,i)); 
        for sg,kk in ((1,a),(-1,q)): j2=min(m-1,i+max(2,m//(3*n))); e=S[j2]+M[j2]*sg*kk[j2]*.78; g.line([S[i],(S[i]+e)/2,e],w*.10,D if sg>0 else O,.4,lambda t:1-.7*t)
    g.line(S,w*.20,O,.4,lambda t:1-.7*t); g.line(S,w*.09,L,.8,lambda t:1-.7*t)
def volute(x,y,r0,r1,a0,turn,n=46): return [(x+(r0+(r1-r0)*t)*math.cos(a0+turn*TAU*t),y+(r0+(r1-r0)*t)*math.sin(a0+turn*TAU*t)) for t in np.linspace(0,1,n)]
def t_crewel(): # embroidered valances of the Second Floor Living Hall after int 343, 346: 1.76 m by .46 m, the same to left and right of the middle: palmette, horns of plenty, blue and pink acanthus, borders of little lilies
    SX,SY,C=176,46,88; g=Strip(0xb3a07a,131,SX,SY); BL=(0x24405e,0x44688c,0x86a4b8,0x182a40); PK=(0xa8625a,0xcc8c80,0xeac0b0,0x7a4440); OL=(0x988a64,0xa2946c,0xaa9c74,0x988a64); GN=(0x5a6844,0x7e8c5c,0xa8b284,0x3c4630); NV=0x1a2540; CR=0xe6dabc; RD=0x963632
    both=lambda f:(f(lambda P:[(C+u,v) for u,v in P]),f(lambda P:[(C-u,v) for u,v in P]))
    cat=lambda *S:np.concatenate([bz(q,26) for q in S])
    for u0,k in ((22,1),(52,-1),(78,1)): both(lambda m:acan(g,m(volute(u0,23,13,3,1.2*k,.95*k)),3.4,5,OL)) # shadows on the ground
    both(lambda m:acan(g,m(cat([(40,40),(37,28),(33,13),(24,8.5)],[(24,8.5),(17,6),(12,12),(17,14.5)])),3.3,7,BL)); both(lambda m:acan(g,m(cat([(41,40),(47,30),(47,14),(57,9)],[(57,9),(66,6),(69,14),(62,15)])),3.1,7,PK))
    both(lambda m:acan(g,m(bz([(39,40),(32,41),(28,36),(29,31)],24)),2.2,3,BL)); both(lambda m:acan(g,m(bz([(42,40),(50,41),(54,35),(52,30)],24)),2.2,3,BL)); both(lambda m:acan(g,m(volute(7.2,12,5.4,1.2,2.4,.85)),1.7,4,PK)); both(lambda m:acan(g,m(volute(60,30,7.5,1.6,-2.2,-.9)),2.0,5,PK)); both(lambda m:acan(g,m(cat([(84,38),(80,28),(74,12),(80,8)],[(80,8),(86,6),(86,14),(82,14)])),2.8,6,BL))
    def horn(m,u0,k): # striped horn of plenty with a teal lip and leaves in it
        A=bz([(u0-4.4*k,17),(u0-4.0*k,27),(u0-1.0*k,35),(u0+4.5*k,38)],22); B=bz([(u0+5.2*k,16),(u0+5.6*k,24),(u0+5.4*k,31),(u0+4.5*k,38)],22)
        for i in range(21): g.poly(m([tuple(A[i]),tuple(B[i]),tuple(B[i+1]),tuple(A[i+1])]),[RD,RD,CR,0xb85a4a][i%4],.8)
        for q in (-.8,-.35,.1,.55,.95): g.leaf(*m([(u0+q*4*k,15)])[0],-math.pi/2+(q*.8*k if m([(1,0)])[0][0]>C else -q*.8*k),7,1.5,.3,GN)
        g.line(m([tuple(A[0]-[1.0*k,0]),(u0+.4*k,18.6),tuple(B[0]+[1.0*k,0])]),2.2,0x2c5a60,.9); g.line(m([tuple(A[0]-[1.0*k,.3]),(u0+.4*k,18.0),tuple(B[0]+[1.0*k,-.3])]),.6,CR,1)
    both(lambda m:horn(m,14,1)); both(lambda m:horn(m,70,-1))
    def daisy(m,u,v,a): x,y=m([(u,v)])[0]; g.line(m(bz([(u,v),(u+.5,v+4),(u+2,v+8),(40,38)],16)),.5,0x5a6844,.5); g.ring(x,y,3.3,9,a,.42,(0xb04a40,CR,0xf4ead2,0x8a5a48),1,0,out=.10); g.disc(x,y,1.1,RD,.9); g.disc(x,y,.5,0xe8c878,1)
    for u,v in ((31,20),(27,26),(46,21.5),(51,24)): both(lambda m:daisy(m,u,v,u))
    x,y=C,24; g.poly([(x-3,y+13),(x+3,y+13),(x+1.6,y+6),(x-1.6,y+6)],RD,.8); g.poly([(x-3.4,y+7),(x+3.4,y+7),(x+3.4,y+5.2),(x-3.4,y+5.2)],CR,.9) # palmette in the middle
    for a,l,w in ((-math.pi/2-1.1,9.5,2.2),(-math.pi/2+1.1,9.5,2.2),(-math.pi/2-.55,11.5,2.4),(-math.pi/2+.55,11.5,2.4),(-math.pi/2,13.5,2.8)): g.leaf(x,y+5.6,a,l,w,(.55 if a>-1.5 else -.55 if a<-1.6 else 0),PK)
    both(lambda m:acan(g,m(volute(5.6,33,3.6,.8,-2.6,.9)),1.2,3,PK))
    for y0,y1 in ((0,4.6),(SY-4.6,SY)): # borders
        g.poly([(0,y0),(SX,y0),(SX,y1),(0,y1)],0xc4b48c,.4); k=1 if y0==0 else -1; e=y0 if k>0 else y1; g.poly([(0,e),(SX,e),(SX,e+k*.7),(0,e+k*.7)],NV,.6); f=y1 if k>0 else y0; g.poly([(0,f),(SX,f),(SX,f-k*.55),(0,f-k*.55)],NV,.6)
        for i in range(40):
            u=(i+.5)*SX/40; c=NV if i%2 else 0x34506c; g.poly([(u-.35,e+k*.7),(u+.35,e+k*.7),(u+.28,e+k*3.6),(u,e+k*4.0),(u-.28,e+k*3.6)],c,.8)
            for m in (-1,1): g.poly([(u,e+k*1.3),(u+m*.8,e+k*1.7),(u+m*1.55,e+k*2.5),(u+m*1.7,e+k*3.3),(u+m*1.0,e+k*2.9),(u,e+k*2.3)],c,.8)
    im=np.asarray(g.im.resize((N,N),Image.LANCZOS),np.float32)/255; H=np.asarray(g.hm.resize((N,N),Image.BOX),np.float32)/255; c=np.where(im<=.04045,im/12.92,((im+.055)/1.055)**2.4); st=np.sin((U*3.83+W)*110*TAU)*.5+.5; save('crewel',c*(.86+.22*st[...,None])*(1+.08*noise(132,1.4))[...,None],st*.4+H*.6,1.2,.8,mean=None); print('crewel average',np.round(c.mean((0,1)),3))
def t_golddam(): # settee and chairs of the Second Floor Living Hall after int 344: gold damask, pineapples and full-blown flowers in turn inside ogees of leaves and stalks
    g=Garden(0x000000,7); LO,MD,HI=0x5a5a5a,0xa0a0a0,0xf0f0f0; G=0x000000
    def both(x0,P,f): f([(x0+u,v) for u,v in P]); f([(x0-u,v) for u,v in P][::-1])
    def frond(x0,y0,P,w,n,c=HI): # lobed leaf along P, mirrored about x0
        S=bz(P,40); T=np.gradient(S,axis=0); T/=np.hypot(T[:,0],T[:,1])[:,None]; M=np.stack([-T[:,1],T[:,0]],1); t=np.linspace(0,1,40); k=w*np.sin(math.pi*np.clip(t*.93+.05,0,1))**.7*(.70+.42*np.abs(np.sin(math.pi*n*t))); A=S+M*k[:,None]; B=S-M*k[:,None]
        both(x0,[(u,v+y0) for u,v in np.concatenate([A,B[::-1]])],lambda q:g.poly(q,c,.9)); both(x0,[(u,v+y0) for u,v in np.concatenate([S+M*w*.07,(S-M*w*.07)[::-1]])],lambda q:g.poly(q,G,.1))
        for i in range(5,36,4):
            for m in (1,-1): j=min(39,i+3); e=S[j]+M[j]*m*k[j]*.70; both(x0,[(u,v+y0) for u,v in ((S[i]-T[i]*w*.05),(S[i]+T[i]*w*.05),e)],lambda q:g.poly(q,G,.1))
    def oval(x,y,a,b,c,n=30): g.poly([(x+a*math.cos(t),y+b*math.sin(t)) for t in np.linspace(0,TAU,n)[:-1]],c,.9)
    def pine(x,y):
        frond(x,y,[(0,.105),(.075,.120),(.135,.075),(.122,-.010)],.026,5); frond(x,y,[(.006,.085),(.060,.080),(.092,.030),(.078,-.040)],.018,4,MD)
        for i in range(-4,5): q=-math.pi/2+i*.30; l=.120-.010*abs(i); g.poly([(x+.012*math.cos(q+1.57),y-.045+.012*math.sin(q+1.57)),(x+l*.6*math.cos(q+.10),y-.045+l*.6*math.sin(q+.10)),(x+l*math.cos(q),y-.045+l*math.sin(q)),(x+l*.6*math.cos(q-.10),y-.045+l*.6*math.sin(q-.10)),(x-.012*math.cos(q+1.57),y-.045-.012*math.sin(q+1.57))],HI if i%2==0 else MD,.9)
        oval(x,y+.016,.058,.072,G); oval(x,y+.016,.050,.064,HI)
        for i in range(-5,6):
            for m in (-1,1):
                e=[(x+i*.017+m*t,y+.016+t) for t in np.linspace(-.07,.07,60) if ((i*.017+m*t)/.049)**2+(t/.063)**2<1]
                if len(e)>3: g.line(e,.0026,LO)
        for t in np.linspace(0,TAU,17)[:-1]: oval(x+.054*math.cos(t),y+.016+.068*math.sin(t),.0072,.0072,HI,10)
    def bloom(x,y):
        frond(x,y,[(0,.10),(.080,.135),(.150,.080),(.150,-.010)],.024,5,MD); frond(x,y,[(0,-.05),(.050,-.100),(.100,-.105),(.128,-.070)],.018,4)
        pal=(LO,MD,HI,G); g.ring(x,y,.092,9,-math.pi/2,.56,pal,3); g.ring(x,y,.060,7,-math.pi/2+.2,.60,pal,3); oval(x,y,.026,.026,G); oval(x,y,.020,.020,HI)
        for i in range(8): oval(x+.028*math.cos(TAU*i/8),y+.028*math.sin(TAU*i/8),.005,.005,HI,9)
    for x0,s in ((.25,0),(.75,.5)): # stalks that swing from one column to the next, then figures
        both(x0,[tuple(p) for p in bz([(.025,s+.17),(.20,s+.22),(.20,s+.34),(.25,s+.42)],24)]+[tuple(p) for p in bz([(.25,s+.42),(.215,s+.35),(.215,s+.235),(.025,s+.19)],24)],lambda q:g.poly(q,MD,.7))
        for y0 in (s+.29,s+.37): frond(x0,0,[(.205,y0),(.165,y0-.035),(.125,y0-.030),(.098,y0+.006)],.013,3)
        pine(x0,s+.0); bloom(x0,s+.5); frond(x0,s+.25,[(.006,.03),(.055,.020),(.075,-.025),(.050,-.058)],.015,3); g.poly([(x0-.008,s+.12),(x0+.008,s+.12),(x0+.005,s+.36),(x0-.005,s+.36)],HI,.8)
        for y0,k in ((.205,.012),(.245,.014),(.285,.011)): oval(x0,s+y0,k*1.25,k,G); oval(x0,s+y0,k,k*.8,HI)
    from scipy.ndimage import distance_transform_edt as edt # leaves, sprigs and small flowers into every gap, mirrored about the columns
    r=np.random.default_rng(5); m=np.asarray(g.im.resize((256,256),Image.BOX))[...,0]>14; YY,XX=np.mgrid[0:256,0:256]
    for i in range(420):
        d=edt(np.tile(~m,(3,3)))[256:512,256:512]; j=int(d.argmax()); yy,xx=divmod(j,256); rad=d.flat[j]/256
        if rad<.0125: break
        x,y=(xx+.5)/256,(yy+.5)/256; x0=.25 if abs(x-.25)<.25 else .75; q=min(rad,.036); a=r.random()*TAU; kind=i%4
        for xm,sg in ((x,1),(2*x0-x,-1)):
            A=a if sg>0 else math.pi-a
            if kind==0 and rad>.018: g.ring(xm,y,q*.92,6,A,.62,(LO,MD,HI,G),2,1,out=.10); g.disc(xm,y,q*.24,G); g.disc(xm,y,q*.15,HI)
            elif kind==2 and rad>.018:
                for k in (-1,0,1): g.leaf(xm-q*.7*math.cos(A),y-q*.7*math.sin(A),A+k*.75,q*(1.7 if k==0 else 1.35),q*.34,.35*k,(G,HI,HI,G))
            else: g.leaf(xm-q*.95*math.cos(A),y-q*.95*math.sin(A),A,q*1.95,q*.50,.55*sg,(G,MD if kind==1 else HI,HI,G))
            dx=np.abs(XX-(xm%1)*256); dx=np.minimum(dx,256-dx); dy=np.abs(YY-yy); dy=np.minimum(dy,256-dy); m|=np.hypot(dx,dy)<q*1.02*256
    v=np.asarray(g.im.resize((N,N),Image.LANCZOS),np.float32)[...,0]/255; tw=.5+.5*np.sin((U*260+W*260)*TAU); rib=.5+.5*np.sin(W*330*TAU); one=np.ones((N,N,3),np.float32); a=hexc(0xd8c05a); b=hexc(0xa08020); k=np.clip(v,0,1)
    c=one*a*((1-k)*(.92+.10*rib))[...,None]+one*b*(k*(.86+.20*tw))[...,None]; save('golddam',c*(1+.04*noise(9,1.6))[...,None],k*.5,.8,.62*(1-k)+.40*k,mean=None); print('golddam average',np.round(c.mean((0,1)),3))

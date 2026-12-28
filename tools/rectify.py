# rectify.py : flat works of art (tapestries, painted hoods, reliefs, the library ceiling) straightened out of CC0 or public-domain views; writes src/art/NAME.webp
import numpy as np, sys
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter, maximum_filter
B='ref/photos/big/int%s.jpg'; O='src/art/'
def src(n): return Image.open(B%n).convert('RGB')
def persp(im,q,size):  # q: TL,TR,BR,BL in photo pixels, true perspective
    w,h=size; A=[];b=[]
    for (x,y),(X,Y) in zip([(0,0),(w,0),(w,h),(0,h)],q): A+=[[x,y,1,0,0,0,-X*x,-X*y],[0,0,0,x,y,1,-Y*x,-Y*y]]; b+=[X,Y]
    return im.transform(size,Image.PERSPECTIVE,np.linalg.solve(np.array(A,float),np.array(b,float)),Image.BICUBIC)
def quad(im,q,size): (a,b,c,d)=q; return im.transform(size,Image.QUAD,(*a,*d,*c,*b),Image.BICUBIC)  # row by row (for trapezoids)
def lin(a): a=np.asarray(a,np.float32)/255; return np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(a): a=np.clip(a,0,1); return Image.fromarray((np.where(a<.0031308,a*12.92,1.055*a**(1/2.4)-.055)*255+.5).astype(np.uint8))
def even(im,target,r=.09,k=1.0):  # divide out the uneven light, judged by the bright ground; target = linear rgb of the ground
    a=lin(im); s=max(a.shape)*r; g=np.stack([gaussian_filter(maximum_filter(gaussian_filter(a[...,c],2),int(s*.6)),s) for c in range(3)],-1); return srgb(a/np.maximum(g,.02)**k*np.array(target)*(1 if k==1 else 1))
def level(im,mean,k=.7,r=.25):  # soften uneven light and set the mean
    a=lin(im); g=np.stack([gaussian_filter(a.mean(2),max(a.shape)*r)]*3,-1); a=a/np.maximum(g,.01)**k; return srgb(a*(np.array(mean)/a.mean((0,1))))
def patch(im,d,s,flip=0,f=14):  # copy box s over box d (x0,y0,x1,y1), feathered
    p=im.crop(s).resize((d[2]-d[0],d[3]-d[1]),Image.BICUBIC)
    if flip&1: p=p.transpose(Image.FLIP_LEFT_RIGHT)
    if flip&2: p=p.transpose(Image.FLIP_TOP_BOTTOM)
    m=Image.new('L',p.size,0); W,H=im.size; m.paste(255,(0 if d[0]<=0 else f, 0 if d[1]<=0 else f, p.width if d[2]>=W else p.width-f, p.height if d[3]>=H else p.height-f)); m=np.asarray(m.filter(ImageFilter.GaussianBlur(f*.55))).copy()
    if d[0]<=0: m[:,:2*f]=np.maximum(m[:,:2*f],m[:,2*f:2*f+1])
    if d[2]>=W: m[:,-2*f:]=np.maximum(m[:,-2*f:],m[:,-2*f-1:-2*f])
    im.paste(p,d[:2],Image.fromarray(m))
def save(im,n,q=80): im.save(O+n+'.webp',quality=q,method=5); print(n,im.size,flush=True)
T={}
def job(f): T[f.__name__]=f; return f
@job
def monet(): im=src('304'); save(persp(im,[(338,143),(699,143),(699,437),(338,437)],(720,586)),'monet_belle'); save(persp(im,[(1204,101),(1653,79),(1657,412),(1206,414)],(860,640)),'monet_strada')
@job
def hoods():
    save(even(quad(src('187'),[(655,394),(1350,397),(1465,1411),(553,1411)],(760,880)),(.66,.60,.49),.10),'hood1'); save(even(quad(src('188'),[(594,375),(1311,375),(1445,1422),(535,1422)],(760,880)),(.66,.60,.49),.10),'hood2')
@job
def frieze():
    im=src('031'); f=persp(im,[(612,519),(1588,592),(1588,785),(605,735)],(1400,310)); save(level(f,(.42,.375,.30),.8,.12),'bq_frieze',84); save(level(persp(im,[(450,457),(519,452),(509,778),(433,775)],(150,520)),(.44,.39,.31),.7),'bq_pil',84)
@job
def minstrels():
    a,b=src('027'),src('024'); P=[(a,[(312,1129),(562,1121),(555,1233),(249,1256)]),(a,[(647,1114),(972,1099),(969,1226),(619,1238)]),(a,[(1058,1092),(1434,1077),(1446,1211),(1051,1223)]),(a,[(1524,1069),(1884,1047),(1904,1188),(1534,1200)])]
    for i,(im,q) in enumerate(P): m=persp(im,q,(560,216)); save(m,'minstrel%d'%(i+2),84); i==3 and save(m.transpose(Image.FLIP_LEFT_RIGHT),'minstrel1',84)
def bottom(t,y,src,h=96):  # new lower border made from a side border turned on its side
    q=t.crop(src).transpose(Image.ROTATE_90); q=q.resize((int(q.width*h/q.height),h)); W=t.width; r=Image.new('RGB',(W,h)); x=0; k=0
    while x<W: r.paste(q if k%2==0 else q.transpose(Image.FLIP_LEFT_RIGHT),(x,0)); x+=q.width; k+=1
    m=Image.new('L',(W,h),255); mm=np.asarray(m).copy(); mm[:8]=np.linspace(0,255,8)[:,None]; t.paste(r,(0,y),Image.fromarray(mm)); return t.crop((0,0,W,y+h))
def prud():
    t=level(persp(src('186'),[(320,72),(1702,212),(1748,1312),(286,1368)],(1500,1230)),(.16,.135,.095),.35,.3).crop((0,0,1468,1230))
    patch(t,(1392,850,1468,1230),(1392,470,1468,850),2); patch(t,(345,955,735,1140),(95,800,485,985),1,24); patch(t,(735,735,985,1135),(505,600,755,1000),1,30); patch(t,(1108,900,1160,1100),(1160,900,1212,1100),0,8); patch(t,(840,1060,1240,1140),(990,960,1390,1040),0,16); patch(t,(90,1060,360,1140),(600,860,870,940),0,16)
    return bottom(t,1118,(4,150,100,1080))
@job
def tap_prudence(): save(prud(),'tap_prudence',80)
@job
def tap_faith():
    t=level(persp(src('109'),[(1204,67),(1759,119),(1830,770),(1290,765)],(1500,1230)),(.16,.135,.095),.35,.3).crop((0,0,1444,1230)); W=1444
    patch(t,(20,205,345,500),(W-345,205,W-20,500),1,20); patch(t,(140,470,215,760),(215,470,290,760),0,10); patch(t,(1340,680,W,980),(0,560,W-1340,860),1,12); patch(t,(90,700,600,930),(W-600,700,W-90,930),1,30); patch(t,(0,480,96,900),(0,60,96,480),2,10)
    p=prud().transpose(Image.FLIP_LEFT_RIGHT).resize((W,1214)); m=np.zeros((1214,W),np.float32); m[:]=np.clip((np.arange(1214)-845)/60,0,1)[:,None]; t=t.crop((0,0,W,1214)); t.paste(p,(0,0),Image.fromarray((m*255).astype(np.uint8))); save(t,'tap_faith',80)
@job
def tap_vulcan():
    im=src('023'); t=persp(im,[(544,302),(1298,283),(1307,893),(541,893)],(1240,1010)); t.save('out/tv_raw.jpg'); u=Image.new('RGB',(1240,1130)); u.paste(t,(0,0)); u.paste(t.crop((0,0,1240,132)).transpose(Image.FLIP_TOP_BOTTOM),(0,998)); save(level(u,(.14,.14,.12),.6,.2),'tap_vulcan1',80)
    f=persp(src('060'),[(715,167),(1463,167),(1463,690),(727,676)],(1180,830)); W,H=1500,1130; v=Image.new('RGB',(W,H)); bt=u.crop((0,0,1240,140)).resize((W,140)); bl=u.crop((0,0,140,1130)); br=u.crop((1100,0,1240,1130)); v.paste(f.resize((W-240,H-250)),(120,125)); v.paste(bt,(0,0)); v.paste(bt.transpose(Image.FLIP_TOP_BOTTOM),(0,H-140)); v.paste(bl.crop((0,0,132,H)),(0,0)); v.paste(br.crop((8,0,140,H)),(W-132,0)); save(level(v,(.13,.13,.11),.6,.2),'tap_vulcan2',80)
@job
def lib_ceiling():  # the whole Library ceiling, straightened with a calibrated camera; what the photo does not show is completed by the ceiling's own symmetry
    from scipy.ndimage import zoom
    im=Image.open(B%'276').convert('RGB'); k=im.width/1920; A=np.asarray(im,np.float32)/255
    L=lambda p,q: np.cross([*p,1],[*q,1]); X=lambda a,b:(lambda r:r/r[2])(np.cross(a,b))
    V1=X(L((150,0),(700,997)),L((1185,0),(1245,975))); V2=X(L((700,997),(1245,975)),L((500,1290),(1640,1280))); c=np.array([960,720.]); f=np.sqrt(-np.dot(V1[:2]-c,V2[:2]-c))
    K=np.array([[f,0,c[0]],[0,f,c[1]],[0,0,1]]); Ki=np.linalg.inv(K); d1=Ki@V1; d1/=np.linalg.norm(d1); d2=-Ki@V2; d2/=np.linalg.norm(d2); O=Ki@np.array([700,997,1.]); S=6.03/abs(np.cross(d2,d1)@O)
    def smp(x,y):  # metres from the middle of the canvas: x along the room, y across
        v=(x-5)/S; u=(-y+.1715*S)/S; P=O[:,None,None]+u*d2[:,None,None]+v*d1[:,None,None]; q=np.tensordot(K,P,1); a=q[0]/q[2]*k; b=q[1]/q[2]*k; ok=(a>2)&(b>2)&(a<im.width-3)&(b<im.height-3)&(q[2]>0)
        a=np.clip(a,0,im.width-2); b=np.clip(b,0,im.height-2); i=a.astype(int); j=b.astype(int); s=(a-i)[...,None]; t=(b-j)[...,None]
        return (A[j,i]*(1-s)+A[j,i+1]*s)*(1-t)+(A[j+1,i]*(1-s)+A[j+1,i+1]*s)*t, ok
    ppm=104; LX,LY=10.42,5.5; W,H=int(2*LX*ppm),int(2*LY*ppm); y,x=np.mgrid[0:H,0:W].astype(np.float32); x=(x+.5)/ppm-LX; y=(y+.5)/ppm-LY; ax=np.abs(x)
    mix=lambda a,b,m: a*(1-m[...,None])+b*m[...,None]; ss=lambda a,b,t: (lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
    ay=np.abs(y); sg=np.where(x>0,1,-1).astype(np.float32); y1=y*sg      # the two ends are the same picture turned by 180 degrees
    # the light is evened out first (window glare, lamp spots), on the straightened photograph itself
    NX,NY=13.4,11.6; nh,nw=int(NY*ppm),int(NX*ppm); ny,nx=np.mgrid[0:nh,0:nw].astype(np.float32); N,okN=smp((nx+.5)/ppm-2.8,(ny+.5)/ppm-5.8); N[~okN]=.7
    def soft(z,d,q): zz=z[::8,::8]; return zoom(gaussian_filter(zz,(d/8,d/8)+(0,)*(zz.ndim-2)),(nh/zz.shape[0],nw/zz.shape[1])+(1,)*(zz.ndim-2),order=1)[:nh,:nw]
    g=soft(N,95,0); ground=np.array([.79,.725,.61]); e=N/np.maximum(g,.05)*ground; hot=ss(.74,.93,soft(N.mean(2),14,0)); e=ground+(e-ground)*(1+.9*hot)[...,None]; N=mix(N/np.maximum(g.mean(2,keepdims=True),.05)*ground.mean(),e,np.full(N.shape[:2],.8,np.float32)); N=np.clip(N,0,1).astype(np.float32)
    fig=ss(.10,.16,soft(np.abs(smp((nx+.5)/ppm-2.8,(ny+.5)/ppm-5.8)[0][...,0]-smp((nx+.5)/ppm-2.8,(ny+.5)/ppm-5.8)[0][...,1]),6,0))
    def sm(X_,Y_):
        a=np.clip((X_+2.8)*ppm-.5,0,nw-2); b=np.clip((Y_+5.8)*ppm-.5,0,nh-2); i=a.astype(int); j=b.astype(int); u=(a-i)[...,None]; v=(b-j)[...,None]; return (N[j,i]*(1-u)+N[j,i+1]*u)*(1-v)+(N[j+1,i]*(1-u)+N[j+1,i+1]*u)*v
    def end(X_,Y_): m=ss(9.55,9.75,X_)*ss(.62,.45,np.abs(Y_-.25)); return mix(sm(X_,Y_),sm(X_,Y_+1.0),m)
    Q=sm(ax,ay); line=np.interp(ax,[0,2.0,3.6,4.3,5.2,6.2],[3.3,3.3,3.9,4.5,5.5,6.5])
    R=mix(end(ax,y1),end(ax,ay),ss(-2.62,-2.95,y1)); r=mix(Q,R,ss(5.0,5.3,ax))
    t=5+(ay-2)*1.032; x1=x*np.where(y>0,1,-1); M=mix(end(t,x1),end(t,np.abs(x1)),ss(-2.62,-2.95,x1)); w=ss(-.1,.1,ay-line)*ss(4.75,4.35,ax); r=mix(r,M,w)
    F=sm(ax,-ay); r=mix(r,F,ss(1.1,.8,np.hypot((x-5.45)/.95,(y+4.45)/.55)))
    g2=zoom(gaussian_filter(r.mean(2)[::8,::8],16),(H/len(r[::8]),W/r[:,::8].shape[1]),order=1)[:H,:W,None]; r=r*(.70/np.maximum(g2,.2))**.6
    # canvas
    C,ok=smp(x,y); rng=np.random.default_rng(4)
    def fbm(n0):
        o=np.zeros((H,W),np.float32); a=1
        for i in range(6): n=n0*2**i; q=rng.random((max(3,int(n*H/W))+3,n+3)); z=zoom(q,(H/(q.shape[0]-2),W/(q.shape[1]-2)),order=3)[:H,:W]; o+=a*z; a*=.55
        return o/1.95
    d=fbm(5); e2=fbm(26); d=d+.10*(e2-.5); hh=np.roll(np.roll(d,14,1),-9,0); lit=np.clip(.45+7*(d-hh),0,1); far=ss(-1.6,-5,x); violet=np.array([.545,.49,.50]); pink=np.array([.86,.745,.70]); blue=np.array([.56,.68,.71]); pale=np.array([.84,.81,.79])
    sky=mix(np.ones((H,W,3))*blue,np.ones((H,W,3))*pale,np.clip(far*.75+.5*(fbm(9)-.4),0,1)); cl=mix(np.ones((H,W,3))*violet,np.ones((H,W,3))*pink,lit*(.55+.45*far)); sky=mix(sky,cl,ss(.455,.535,d)*(.95-.25*far)); sky=sky*(1+(e2-.5)[...,None]*.16+(fbm(70)-.5)[...,None]*.20)*np.array([1.0,1.0,.97])
    cut=-1.93-(y+2.0)*.1425; C=mix(C,sky.astype(np.float32),np.maximum(ss(.62,.12,x-cut),1-ok.astype(np.float32)))
    inside=(ax<5.0)&(np.abs(y)<2.0); r=np.where(inside[...,None],C,r)
    save(Image.fromarray((np.clip(r,0,1)*255+.5).astype(np.uint8)),'lib_ceiling',78)
@job
def lib_mantel(): save(level(persp(src('271'),[(692,496),(1164,710),(1184,1304),(690,1218)],(700,800)),(.24,.225,.15),.5,.3),'lib_mantel',80)
@job
def tap_stair(): # small framed tapestry over the first landing of the Grand Staircase, photograph 214 (CC0)
    s=782/230; q=[(1050+(x-955)/s,y/s) for x,y in ((1084,146),(1648,58),(1645,452),(1100,516))]; im=persp(Image.open('ref/photos/int/214.jpg').convert('RGB'),q,(900,680)).filter(ImageFilter.UnsharpMask(4,110,2))
    im=level(im,(.235,.180,.125),.35,.3); r=np.random.default_rng(5); w=np.asarray(im,np.float32); y,x=np.mgrid[:680,:900]; n=1+.05*np.sin(y*np.pi/2.0)*np.sin(x*.9)+.05*(gaussian_filter(r.standard_normal((680,900)),(.5,1.6))*2); save(Image.fromarray((np.clip(w*n[...,None],0,255)).astype(np.uint8)),'tap_stair',82)
for n in (sys.argv[1:] or T): T[n]()

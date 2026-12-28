# the stipple engravings of the Tyrolean Chimney Room straightened out of int 391 and 392 (both CC0): paper with a red-brown round or oval picture
import numpy as np
from PIL import Image
from scipy import ndimage as nd
S='out/trace/'
P={n:np.asarray(Image.open(f'ref/photos/int/{n}.jpg').convert('RGB'),np.float32)/255 for n in ('391','392')}
k1=420/1990; a=lambda x,y:(110+x*k1,55+y*k1)          # points read in the enlarged sheet
l=lambda x,y:(355+x/2,540+(y-790)/2); r=lambda x,y:(1160+(x-220)*120/180,480+(y-790)*360/540)
def homog(src,dst):
    A=[];
    for (x,y),(u,v) in zip(src,dst): A+= [[x,y,1,0,0,0,-u*x,-u*y,-u],[0,0,0,x,y,1,-v*x,-v*y,-v]]
    return np.linalg.svd(np.array(A,float))[2][-1].reshape(3,3)
def lin(x): return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def out(name,im,pts,w,h,oval=False,mirror=None,W=560,E=None):
    H=int(W*h/w); X,Y=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H)
    M=homog([(0,0),(1,0),(1,1),(0,1)] if not oval else [(.5,0),(1,.5),(.5,1),(0,.5)],pts); d=M[2,0]*X+M[2,1]*Y+M[2,2]; u=(M[0,0]*X+M[0,1]*Y+M[0,2])/d; v=(M[1,0]*X+M[1,1]*Y+M[1,2])/d
    i=P[im]; q=np.stack([nd.map_coordinates(i[...,c],[v,u],order=3,mode='nearest') for c in range(3)],-1)
    if mirror is not None:
        m=int(mirror*W); q0=q.copy(); q[:,m:]=q0[:,2*m-W:m][:,::-1]
        # where the mirrored part shows the paper outside the round picture, take the same place from its other half
        Xm=(2*m/W)-X; bad=(X>m/W)&(np.hypot((Xm-E[0])/E[2],(Y-E[1])/E[3])>.955); ix=np.clip(((2*E[0]-X)*W).astype(int),0,W-1); iy=np.arange(H)[:,None]+0*ix; alt=q0[iy,ix]; w=nd.gaussian_filter(bad.astype(float),3)[...,None]; q=q*(1-w)+alt*w
    q=lin(np.clip(q,0,1)); y=q@np.array([.35,.45,.20]); y=nd.gaussian_filter(np.sqrt(np.clip(y,0,1)),1.9); D=np.hypot((X-E[0])/E[2],(Y-E[1])/E[3]); inn=D<.97; lo,hi=np.percentile(y[inn],[1,99.5]); t=np.clip((y-lo)/(hi-lo),0,1); t=np.clip(t+.55*(t-nd.gaussian_filter(t,7)),0,1)*.97; e=np.clip((D-1)*E[2]*W/1.6+.5,0,1); ring=np.exp(-(((D-1.035)*E[2]*W)/1.3)**2)*(0 if oval else .45); t=t*(1-e)+e*(1-ring-.03)
    if not oval:
        cy=E[1]+E[3]; yy=(Y-cy)/(1-cy); xx=np.abs(X-E[0])/E[2]; rg=np.random.default_rng(5); let=nd.gaussian_filter(rg.random(t.shape),(1.1,1.5)); let=(let>np.percentile(let,56))
        for y0,hw,hh in ((.36,.42,.030),(.52,.62,.018),(.62,.50,.018)): t=np.where((np.abs(yy-y0)<hh)&(xx<hw)&let,np.minimum(t,.55),t)
    # red-brown ink on cream paper; the dots of the stipple stand closer where it is dark
    rng=np.random.default_rng(len(name)*7+W+ord(name[-1])); g=nd.gaussian_filter(rng.normal(0,1,t.shape),.75); g/=g.std(); inkv=np.clip(1-t,0,1); inkv=np.clip(inkv+.09*g*np.sqrt(inkv*(1-inkv)+1e-4)*1.6*(inkv>.10),0,1)[...,None]
    paper=lin(np.array([.955,.925,.865])); dark=lin(np.array([.455,.215,.160])); mid=lin(np.array([.755,.49,.405])); c=np.where(inkv<.5,paper*(1-2*inkv)+mid*2*inkv,mid*(2-2*inkv)+dark*(2*inkv-1)); c=np.clip(c,0,1); s=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055); im2=Image.fromarray((s*255).astype('uint8')); im2.save(f'src/art/{name}.webp',quality=90,method=6); return im2
L=[out('kauf1','391',[a(75,103),a(585,160),a(613,690),a(122,678)],.325,.355,E=(0.488, 0.451, 0.416, 0.373)), out('kauf2','391',[a(1062,98),a(1382,385),a(1100,638),a(768,352)],.424,.373,oval=True,E=(0.491, 0.5, 0.434, 0.414)), out('kauf3','391',[a(1513,243),a(1905,270),a(1885,733),a(1530,725)],.275,.355,E=(0.479, 0.431, 0.421, 0.365)),
   out('kauf4','392',[l(97,842),l(170,945),l(92,1044),l(16,938)],.235,.30,oval=True,E=(0.491, 0.51, 0.374, 0.379)), out('kauf5','392',[l(33,1096),l(166,1096),l(172,1306),l(40,1298)],.235,.33,E=(0.49, 0.463, 0.445, 0.369)), out('kauf6','392',[r(250,838),r(416.3,827),r(418,1035),r(248,1026)],.298,.345,mirror=.885,E=(.5,.4326,.4547,.3936)), out('kauf7','392',[r(243,1088),r(417.5,1089.8),r(417.5,1304.6),r(241,1292)],.298,.345,mirror=.872,E=(.5,.467,.424,.41))]
W=Image.new('RGB',(1990,1250),'grey'); x=0
for i,m in enumerate(L): m=m.resize((490,int(490*m.height/m.width))); W.paste(m,(i%4*497,i//4*625))
W.save(S+'z.jpg',quality=90)

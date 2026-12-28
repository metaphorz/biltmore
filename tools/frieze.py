# frieze.py : the running acanthus under the staircase dome, averaged out of photographs int 213 and 210 and stored as relief in src/kit/friezeleaf.js (cameras as in ringleaf.py)
import numpy as np, os, runpy, sys
from PIL import Image, ImageOps
from scipy.ndimage import map_coordinates, gaussian_filter, spline_filter
from scipy.optimize import minimize
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); X=lambda p:(p-517)*.1088; Z=lambda p:(p-283)*.1072
CAM={'213':((389.69,335.10,13.44),(410.18,359.47,17.07),42.1,-.7),'210':((389.90,335.60,13.30),(407.97,355.48,17.37),42.2,2.5)}; DC=(X(422.5),Z(373.4)); SP={n:spline_filter(np.asarray(ImageOps.exif_transpose(Image.open('ref/photos/int/%s.jpg'%n)).convert('L'),float)) for n in CAM}
def look(n):
    e,l,f,r=CAM[n]; E=np.array([X(e[0]),e[2],Z(e[1])]); z=np.array([X(l[0]),l[2],Z(l[1])])-E; z/=np.linalg.norm(z); x=np.cross(z,[0,1,0]); x/=np.linalg.norm(x); y=np.cross(x,z); a=np.radians(r); return E,x*np.cos(a)+y*np.sin(a),y*np.cos(a)-x*np.sin(a),z,np.tan(np.radians(f)/2)
L={n:look(n) for n in CAM}
def smp(n,A,y,R): a=SP[n]; H,W=a.shape; E,x,v,z,T=L[n]; q=np.stack([DC[0]+R*np.cos(np.radians(A)),y,DC[1]+R*np.sin(np.radians(A))],-1)-E; d=q@z; return map_coordinates(a,[(.5-q@v/d/T*.5)*H,(q@x/d/T/(960/720)*.5+.5)*W],order=3,mode='nearest',prefilter=False)
W1,H1=128,36; P=9.4; u=(np.arange(W1)+.5)/W1; v=np.linspace(0,1,H1); UU,VV=np.meshgrid(u,v)
SRC=[('213',4.28,19.490,.192,(82.5,91.9,101.3)),('210',4.40,19.535,.200,(91.9,101.3)),('213',4.02,19.345,.184,(32.2,51.0,58.6))] # photograph, radius at which the strip lies level, its upper edge and height, where the leaves begin
def norm(s): m=gaussian_filter(s,(9,16),mode=('nearest','wrap')); q=np.sqrt(gaussian_filter((s-m)**2,(9,16),mode=('nearest','wrap')))+3; return np.clip((s-m)/q,-2.4,2.4)
def unit(n,R,top,h,a,p): return norm(smp(n,a+P*UU*(1+p[3])+p[0],top+p[1]+p[2]*(UU-.5)-h*VV,R))
ref=unit(*SRC[0][:4],SRC[0][4][1],[0,0,0,0]); par={}
for it in range(3):
    out=[]
    for i,(n,R,top,h,A) in enumerate(SRC):
        for a in A:
            f=lambda p: float(((unit(n,R,top,h,a,p)-ref)**2).mean())+20*p[3]**2+8*p[2]**2; k=(i,a); t0=[par[k]] if k in par else [[d,0,0,0] for d in ((0,) if i<2 else np.arange(-4.7,4.7,.6))]; s=min((minimize(f,t,method='Nelder-Mead',options=dict(xatol=2e-4,fatol=1e-4,maxiter=120)) for t in t0),key=lambda r:r.fun); par[k]=s.x; out.append((s.fun,k,unit(n,R,top,h,a,s.x)))
    out.sort(key=lambda t:t[0]); good=[o[2] for o in out if o[0]<1.05 or o[1][0]<2]; ref=np.mean(good,0)
print([(k,round(f,2)) for f,k,_ in out],len(good),'leaves averaged'); m=ref; m=np.clip((m-np.percentile(m,2))/(np.percentile(m,98)-np.percentile(m,2)),0,1)
if len(sys.argv)>1: Image.fromarray((np.concatenate([m]*2,1)*255).astype(np.uint8)).resize((1792,252),Image.LANCZOS).save(sys.argv[1])
st=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); M=st(.17,.44,m); h=-.040*(1-M)+M*(-.010+.026*st(.36,.95,m)); w=st(0,.05,v)*(1-st(.95,1,v)); h=h*w[:,None]; lo,hi=-.041,.017; A='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz+/'
open('src/kit/friezeleaf.js','w').write("// friezeleaf.js : relief of the running acanthus under the staircase dome (made by tools/frieze.py from photographs int 210 and 213). u along the wall, one leaf wide; v from the top down; lo to hi in metres\nexport const FLEAF = { W: %d, H: %d, lo: %g, hi: %g, D: '%s' }\n"%(W1,H1,lo,hi,''.join(A[int(round(q*63))] for q in np.clip((h-lo)/(hi-lo),0,1).ravel())))
# the spandrel to the left of a shaft (photograph 213, about 113 degrees): brightness against its surroundings, 0 dark to 63 light. x from the edge of the shaft, y down from the moulding, both 8.5 mm a point; and where the arch runs
s0=.0085; WS,HS=136,100; mm=16*np.pi/180*4.28/900; xs=.0+s0*np.arange(WS); ys=s0*np.arange(HS); XX,YY=np.meshgrid(xs,ys); px=795-XX/mm; py=40+YY/mm; Yh=19.24-py*mm; Rr=4.28+.107*(19.24-Yh); q=smp('213',98+px/900*16,Yh,Rr); m=gaussian_filter(q,9); sd=np.sqrt(gaussian_filter((q-m)**2,9))+4; big=gaussian_filter(q,3.5); n=np.clip(((q-m)/sd+2)/4,0,1)
arch=np.interp(xs,[0,.007,.060,.127,.23,.34,.52,.70,.88,1.06,1.16],[.985,.957,.850,.745,.620,.505,.360,.240,.165,.106,.085]); dist=(arch[None,:]-YY); n=n*st(.0,.075,dist)*st(-.004,.02,YY) # the hollow that follows the arch is plain and dark
s=open('src/kit/friezeleaf.js').read(); open('src/kit/friezeleaf.js','w').write(s+"export const SPAN = { W: %d, H: %d, s: %g, arch: %s, D: '%s' }\n"%(WS,HS,s0,'['+','.join('%.3f'%a for a in arch)+']',''.join(A[int(round(v*63))] for v in n.ravel())))
if len(sys.argv)>2: Image.fromarray((n[:,::-1]*255).astype(np.uint8)).resize((WS*7,HS*7),Image.BICUBIC).save(sys.argv[2])

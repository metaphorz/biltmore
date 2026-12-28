# ringleaf.py : the carved leaf that runs sixty times round the ring of the staircase dome, averaged out of photographs int 213 and 210 (both solved cameras, docs/RESEARCH.md) and stored as relief in src/kit/ringleaf.js
import numpy as np, os, sys
from PIL import Image, ImageOps
from scipy.ndimage import map_coordinates, spline_filter
from scipy.optimize import minimize
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); X=lambda p:(p-517)*.1088; Z=lambda p:(p-283)*.1072
CAM={'213':((389.69,335.10,13.44),(410.18,359.47,17.07),42.1,-.7),'210':((389.90,335.60,13.30),(407.97,355.48,17.37),42.2,2.5)}; DC=(X(422.5),Z(373.4))
def look(n):
    e,l,f,r=CAM[n]; E=np.array([X(e[0]),e[2],Z(e[1])]); z=np.array([X(l[0]),l[2],Z(l[1])])-E; z/=np.linalg.norm(z); x=np.cross(z,[0,1,0]); x/=np.linalg.norm(x); y=np.cross(x,z); a=np.radians(r); x,y=x*np.cos(a)+y*np.sin(a),y*np.cos(a)-x*np.sin(a); return E,x,y,z,np.tan(np.radians(f)/2)
IM={n:np.asarray(ImageOps.exif_transpose(Image.open('ref/photos/int/%s.jpg'%n)).convert('L'),float) for n in CAM}; LK={}; SP={n:spline_filter(a) for n,a in IM.items()}
def at(n,A,t): # brightness at the angle A (degrees) and the place t along the slope: 0 next to the lip, 1 next to the flat underside
    a=SP[n]; H,W=a.shape; E,x,y,z,T=LK.setdefault(n,None) or LK.__setitem__(n,look(n)) or LK[n]; r=1.872+.090*t; q=np.stack([DC[0]+r*np.cos(np.radians(A)),20.236-.096*t,DC[1]+r*np.sin(np.radians(A))],-1)-E; d=q@z; return map_coordinates(a,[(.5-q@y/d/T*.5)*H,(q@x/d/T/(960/720)*.5+.5)*W],order=3,mode='nearest',prefilter=False)
W1,H1=72,48; u=(np.arange(W1)+.5)/W1; v=np.linspace(-.10,1.04,H1); UU,VV=np.meshgrid(u,v)
def units(n,p): # phase, drift of the height and of the angle along the arc
    out=[]
    for k in range(10,17): c=6*(k+p[0]+UU); s=at(n,c+p[3]*(c-80)*.1,VV+p[1]+p[2]*(c-80)/20); s=(s-s.min())/(s.max()-s.min()); out.append(s)
    return np.array(out)
B=np.load(sys.argv[1]) if len(sys.argv)>1 else None; best=[]
for n in CAM:
    f=lambda p: float(units(n,p).std(0).mean()); s=min((minimize(f,[0,a,b,0],method='Nelder-Mead',options=dict(xatol=1e-3,fatol=1e-5,maxiter=260)) for a in (0,) for b in (-.05,0,.05)),key=lambda r:r.fun); best.append(s.x); print(n,s.x.round(3),round(s.fun,4))
# bring the two photographs into step, then average
m0=units('213',best[0]).mean(0); g=lambda q: float(((units('210',[best[1][0]+q[0],best[1][1]+q[1],*best[1][2:]]).mean(0)-m0)**2).mean()); q=min((minimize(g,[a,0],method='Nelder-Mead') for a in np.arange(-.5,.5,.125)),key=lambda r:r.fun); print('210 against 213',q.x.round(3),round(q.fun,4))
U=np.concatenate([units('213',best[0]),units('210',[best[1][0]+q.x[0],best[1][1]+q.x[1],*best[1][2:]])]); m=np.median(U,0); lo,hi=np.percentile(m,2),np.percentile(m,98); m=np.clip((m-lo)/(hi-lo),0,1); print(len(U),'units')
# relief: black is a hole behind the leaf, grey a furrow in it
st=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); M=st(.18,.42,m); h=-.046*(1-M)+M*(-.011+.024*st(.35,.96,m)); w=st(-.075,-.025,v)*(1-st(.985,1.03,v)); h=h*w[:,None]; lo,hi=-.047,.014
A='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz+/'; d=''.join(A[int(round(q*63))] for q in np.clip((h-lo)/(hi-lo),0,1).ravel())
open('src/kit/ringleaf.js','w').write("// ringleaf.js : relief of the carved leaf on the ring of the staircase dome (made by tools/ringleaf.py from photographs int 210 and 213). u along the ring, one leaf wide; v from the lip (v0) to the flat underside (v1); lo to hi in metres\nconst W = %d, H = %d, A = '%s', D = '%s'\nexport const RLEAF = { v0: -.10, v1: 1.04, lo: %g, hi: %g, at (u, v) { const x = (u - Math.floor(u)) * W - .5, y = Math.max(0, Math.min(H - 1, (v + .10) / 1.14 * (H - 1))), i = Math.floor(x), j = Math.min(H - 2, Math.floor(y)), a = x - i, b = y - j, q = (i, j) => A.indexOf(D[j * W + (i + W) %% W]) / 63; return this.lo + (this.hi - this.lo) * ((q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b) } }\n"%(W1,H1,A,d,lo,hi)); print(len(d),'heights',h.min().round(4),h.max().round(4))

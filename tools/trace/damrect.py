# damrect.py : solve the wall plane of photo 157 from the repeat of the damask itself (half-drop: +1 across = half a repeat up or down)
import numpy as np
from PIL import Image
from scipy.optimize import least_squares, minimize
from scipy.ndimage import map_coordinates, gaussian_filter
S='out/trace/'; k=3.5
A=np.asarray(Image.open('ref/photos/int/157.jpg').convert('RGB'),dtype=np.float32)[:700,:420]
G=A[...,1]*.6+A[...,2]*.2+A[...,0]*.2
L=G-gaussian_filter(G,22); L/=np.sqrt(gaussian_filter(L*L,22))+4
# points (enlarged picture, factor 3.5) and lattice places with unknown phase
fan=[((180,715),(0,0)),((995,280),(1,-.5)),((1062,1835),(1,.5))]
cee=[((95,600),(0,0)),((938,165),(1,-.5)),((992,1750),(1,.5))]
hook=[((190,1470),(0,0)),((985,870),(1,-.5))]
def proj(h,u,v): d=h[6]*u+h[7]*v+1; return (h[0]*u+h[1]*v+h[2])/d,(h[3]*u+h[4]*v+h[5])/d
def res(p):
    r=[]
    for q,ph in ((fan,(0,0)),(cee,p[8:10]),(hook,p[10:12])):
        for (x,y),(u,v) in q: X,Y=proj(p,u+ph[0],v+ph[1]); r+=[X-x/k,Y-y/k]
    return r
p0=np.array([230,5,52,120,420,204,0.05,0.0,-.1,-.05,-.1,.5])
s=least_squares(res,p0); print('cost',s.cost,np.round(s.x,3))
def samp(h,U,V,I=L): X,Y=proj(h,U,V); return map_coordinates(I,[Y,X],order=1,cval=np.nan)
def score(h):
    U,V=np.meshgrid(np.linspace(-.35,1.0,150),np.linspace(-1.2,1.6,320)); a=samp(h,U,V); X,Y=proj(h,U,V); ok=(X>1)&(X<300)&(Y>1)&(Y<455); a=np.where(ok,a,np.nan); t=0;n=0
    for du,dv in ((1,.5),(1,-.5),(0,1)):
        b=samp(h,U+du,V+dv); X2,Y2=proj(h,U+du,V+dv); m=ok&(X2>1)&(X2<300)&(Y2>1)&(Y2<520)&np.isfinite(a)&np.isfinite(b)
        if m.sum()<400: continue
        x,y=a[m],b[m]; t+=np.corrcoef(x,y)[0,1]*m.sum(); n+=m.sum()
    return -t/max(n,1)
h=s.x[:8]; print('self match before',-score(h)); sc=np.array([4,4,4,4,4,4,.02,.02])
best=h
for r in range(4):
    q=minimize(lambda d:score(best+d*sc),np.zeros(8),method='Powell',options={'maxiter':14,'xtol':.01,'ftol':1e-4}); best=best+q.x*sc; sc=sc*.5; print(r,'match',-q.fun)
np.save(S+'dam_h.npy',best); print(np.round(best,4))
U,V=np.meshgrid(np.linspace(-.4,1.15,1240),np.linspace(-.9,1.1,1600)); X,Y=proj(best,U,V)
R=np.stack([map_coordinates(A[...,c],[Y,X],order=3,cval=0) for c in range(3)],-1); Image.fromarray(np.clip(R,0,255).astype(np.uint8)).save(S+'z2.jpg',quality=93)

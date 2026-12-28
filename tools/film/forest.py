# forest.py : woods and hills for the film's own copy of the house: every crown the scan shows near the house, finer hills out to 47 km -> out/film/forest.json
import numpy as np, json, math, contextlib, io, sys
from scipy import ndimage as nd
src=open('tools/land.py').read().split("rings=[395")[0]; g={}; exec(compile(src,'land','exec'),g); elev,F,T=g['elev'],g['F'],g['T'].copy(); rng=np.random.default_rng(12)
D=json.load(open('src/plan/land.json')); base=np.array([t for t in D['trees']])
# crowns that are still missing: walk down the canopy from the highest uncovered place
S=nd.gaussian_filter(T,1.0); cov=np.zeros_like(S); Y,X=np.mgrid[0:880,0:880]; X=X-439.5; Z=Y-439.5
def cover(x,z,r):
    i0,i1=int(max(0,x+439.5-r-1)),int(min(880,x+439.5+r+2)); j0,j1=int(max(0,z+439.5-r-1)),int(min(880,z+439.5+r+2)); d=np.hypot(X[j0:j1,i0:i1]-x,Z[j0:j1,i0:i1]-z); cov[j0:j1,i0:i1]=np.maximum(cov[j0:j1,i0:i1],d<r)
for x,z,y,h,r in base: cover(x,z,max(r,h*.24)*.92)
need=(S>5)&(cov<1); need[:, :]&=~((abs(X)<56)&(Z>-32)&(Z<262)); L=[]; W=S+rng.normal(0,1.2,S.shape)
order=np.argsort(-W.ravel()); 
for q in order:
    j,i=divmod(int(q),880)
    if not need[j,i] or cov[j,i]: continue
    h=float(T[max(0,j-1):j+2,max(0,i-1):i+2].max()); h=max(h,5.0); r=max(1.9,min(7.0,h*.24))
    if cov[max(0,j-1):j+2,max(0,i-1):i+2].mean()>.5 and rng.random()<.75: continue
    L.append([round(X[j,i]+rng.uniform(-.4,.4),1),round(Z[j,i]+rng.uniform(-.4,.4),1),round(float(F[j,i]),2),round(h,1),round(r,1)]); cover(X[j,i],Z[j,i],r*.86)
print('crowns added',len(L),'to',len(base),'uncovered share',((S>5)&(cov<1)).mean())
# finer hills
N=900; R=[395*1.04**k for k in range(124)]; R=[r for r in R if r<47600]; th=np.arange(N)/N*2*math.pi; H=np.array([elev(r*np.cos(th),r*np.sin(th),r)-(r*r/(2*6371000*1.15)) for r in R])
print('hills',H.shape,H.min(),H.max(),'highest at',[round(R[k]/1000,1) for k in np.argsort(-H.max(1))[:3]],'km')
json.dump(dict(trees=L,n=N,R=[round(r,1) for r in R],h=[int(v) for v in np.round(H*10).reshape(-1)]),open('out/film/forest.json','w'),separators=(',',':'))

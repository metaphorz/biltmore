import numpy as np
from PIL import Image
from scipy import ndimage as nd
S='out/trace/'
a=np.load(S+'cd_rgb.npy'); R,G,B=a[...,0],a[...,1],a[...,2]; h,w=R.shape
ok=nd.binary_opening((R-G)/(R+1e-3)>.52,iterations=3); ok=nd.binary_fill_holes(nd.binary_closing(np.pad(ok,40),iterations=14))[40:-40,40:-40]; l,n=nd.label(ok); ok=l==np.argmax(np.bincount(l.ravel())[1:])+1; ok=nd.binary_erosion(ok,iterations=11,border_value=1); print('cloth',ok.mean())
f=nd.gaussian_filter(.25*R+.35*G+.40*B,1.1); y,x=np.mgrid[0:h,0:w]; X=(x-w/2)/(w/2); Y=(y-h/2)/(h/2); T=np.stack([np.ones_like(X),X,Y,X*X,X*Y,Y*Y,Y**3,X*X*Y],-1)
s=(slice(None,None,5),)*2; A=T[s][ok[s]]; v=f[s][ok[s]]; g=np.zeros((2,8)); g[0,0],g[1,0]=np.percentile(v,[20,80])
for i in range(40):
    L0,L1=A@g[0],A@g[1]; c=np.abs(v-L1)<np.abs(v-L0)
    for k,m in ((0,~c),(1,c)):
        r=np.abs(v[m]-(A[m]@g[k])); q=r<np.percentile(r,85); lam=np.diag([0,.5,.5,2,2,2,4,4.])*len(v)*.004; g[k]=np.linalg.solve(A[m][q].T@A[m][q]+lam,A[m][q].T@v[m][q])
lo,hi=T@g[0],T@g[1]; print('gap',(hi-lo)[ok].min().round(3),(hi-lo)[ok].max().round(3),'share',c.mean())
v=(f-lo)/np.maximum(.03,hi-lo); wt=nd.gaussian_filter(ok.astype(float),5)*ok; vs=v*wt+(v*wt)[:,::-1]; ws=wt+wt[:,::-1]; v=np.where(ws>.02,vs/np.maximum(ws,.02),-.3)
m=np.clip((v-.42)/.22,0,1); m=m*m*(3-2*m); np.save(S+'cd_mask.npy',m); np.save(S+'cd_ok.npy',ws>.02); Image.fromarray((m*255).astype('uint8')).save(S+'z.jpg',quality=92); print(m.mean())

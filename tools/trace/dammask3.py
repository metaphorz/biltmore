import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, label, distance_transform_edt
S='out/trace/'
C,W=np.load(S+'dam_c.npy'); NV,NS=C.shape
D=distance_transform_edt(W>.22); w1=np.clip((D-3)/14,0,1)
yy,xx=np.mgrid[0:NV,0:NS]; mx=NS-1-xx; my=(yy-NV//2)%NV
C2=C[my,mx]; W2=w1[my,mx]; k=np.clip(1-w1,0,1)*W2; F=(C*w1+C2*k)/np.maximum(w1+k,1e-3); cov=w1+k
PX=60; hd=lambda a:np.concatenate([np.roll(a,NV//2,0)[:,-PX:],a,np.roll(a,NV//2,0)[:,:PX]],1); padw=lambda a:np.pad(hd(a),((PX,PX),(0,0)),mode='wrap'); F=padw(F); cov=padw(cov)
def lam(F,s): # largest second derivative: dark lines
    a=gaussian_filter(F,s,order=(0,2)); b=gaussian_filter(F,s,order=(2,0)); c=gaussian_filter(F,s,order=(1,1)); return ((a+b)/2+np.sqrt(((a-b)/2)**2+c*c))*s*s
r=np.maximum(lam(F,3.2),lam(F,4.6)); f1=gaussian_filter(F,2.0); f4=gaussian_filter(F,4.0)
print('ridge percentiles',np.round(np.percentile(r[cov>.5],[50,70,80,90,95,98]),2))
def hyst(hi,lo): l,c=label(lo,structure=np.ones((3,3))); ok=np.zeros(c+1,bool); ok[np.unique(l[hi])]=True; ok[0]=False; return ok[l]
line=hyst((r>.62)&(f1<-.25),(r>.30)&(f1<.02)); 
area=hyst(f4<-.55,f4<-.30)
dark=line|area
def clean(m,n,val): l,c=label(m==val); z=np.bincount(l.ravel()); q=(l>0)&(z[l]<n); m=m.copy(); m[q]=not val; return m
m=~dark; m=clean(m,150,False); m=clean(m,150,True); g=gaussian_filter(m.astype(float),1.7); m=g>.5; m=clean(m,130,False); m=clean(m,150,True)
m=m[PX:-PX,PX:-PX]; cov=cov[PX:-PX,PX:-PX]
print('figure share %.3f'%m.mean()); np.save(S+'dam_m.npy',m); np.save(S+'dam_cov.npy',cov)
Image.fromarray((np.where(cov>.35,np.where(m,230,40),120)).astype(np.uint8)).save(S+'z.png')

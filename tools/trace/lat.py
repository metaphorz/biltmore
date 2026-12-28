# lattice, copies, average: one tile of the paisley damask
import sys, numpy as np, time
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates
from scipy.signal import fftconvolve
D='out/trace/'; exec(open(D+'pais.py').read().split('best=None')[0]); q=np.load(D+'pais_q2.npy'); im=np.asarray(Image.open('ref/photos/int/155.jpg').convert('RGB'),np.float32); S=360; U0,V0=-1.2,6.2; NU,NV=int(4.9*S),int(7.3*S)
uu,vv=np.meshgrid(U0+np.arange(NU)/S,V0-np.arange(NV)/S); x,y=proj(q,uu.ravel(),vv.ravel()); x=x.reshape(uu.shape).astype(np.float32); y=y.reshape(uu.shape).astype(np.float32); L=sum(map_coordinates(im[...,c],[y,x],order=1,cval=0)*k for c,k in enumerate((.35,.5,.15))).astype(np.float32)
J=np.abs(np.gradient(x,axis=1)*np.gradient(y,axis=0)-np.gradient(x,axis=0)*np.gradient(y,axis=1)); w=((x>2)&(x<1277)&(y>2)&(y<1700)&~(gf((L<42).astype(np.float32),14)>.25)).astype(np.float32); sg=.15*S; wd=gf(w,sg)+1e-3; m=gf(L*w,sg)/wd; v=gf((L-m)**2*w,sg)/wd; N=np.clip((L-m)/np.sqrt(v+4),-3,3)*w; C=w*np.clip(np.sqrt(v)/14,.05,1)*np.clip(J*2.2,.05,1); C=C*(~(((uu>1.2)&(vv<2.25))|((uu>1.62)&(vv<3.02))|(uu<-1.07)|(vv<.75))); C=np.where(uu>1.5,np.minimum(C*2,1),C).astype(np.float32); del x,y,uu,vv
def ncc(t,s): t=t-t.mean(); n=t.size; one=np.ones_like(t); a=fftconvolve(s,t[::-1,::-1],'valid'); mm=fftconvolve(s,one,'valid')/n; e=fftconvolve(s*s,one,'valid')-n*mm*mm; return a/np.sqrt(np.maximum(e,1)*(t*t).sum())
Ns=gf(N,1.2); X=lambda u:int((u-U0)*S); Y=lambda v:int((V0-v)*S); T_=[]
for r in (1,2,3): # left paisley against the right column
    t=Ns[Y(r+.9):Y(r-.1),X(-.85):X(-.35)]; s=Ns[Y(r+1.6):Y(r-.8),X(1.7):X(3.1)]; c=ncc(t,s); k=np.unravel_index(c.argmax(),c.shape); T_.append((round(k[1]/S+1.7+.85,3),round(.7-k[0]/S,3),round(float(c.max()),2)))
print('second column',T_)

acc=0; n=0
for r in (3,4,5):
    for off in (0,.5):
        v1=r+.95+off-.5; t=Ns[Y(v1+.45):Y(v1-.45),X(-.98):X(-.40)]; s=Ns[Y(v1+.45+.55):Y(v1-.45-.25),X(2.3-.98):X(3.2-.40)]; c=ncc(t,s); k=np.unravel_index(c.argmax(),c.shape); print(r,off,'du',round(k[1]/S+2.3,3),'dv',round(.55-k[0]/S,3),round(float(c.max()),2)); acc=acc+c[:int(.79*S),:int(.89*S)]; n+=1
k=np.unravel_index(acc.argmax(),acc.shape); print('all','du',round(k[1]/S+2.3,3),'dv',round(.55-k[0]/S,3),round(float(acc.max()/n),2))

# one tile of the paisley damask (3 x 1 repeats) out of the straightened coverlet: rows and columns of copies aligned block by block and averaged
import sys, numpy as np
sys.argv=['x']; D='out/trace/'
src=open(D+'pais.py').read().split('best=None')[0]; exec(src)
from scipy.ndimage import gaussian_filter as gf, zoom
q=np.load(D+'pais_q.npy'); R=rot(q[:3]); n=np.cross(R[:,0],R[:,1]); hh=abs(n@q[3:6]); print('camera height over the cloth in repeats',hh,'-> repeat',.86/hh)
im=np.asarray(Image.open('ref/photos/int/155.jpg').convert('RGB'),np.float32); S=256; WU=3
def rect(u0,v0,nu,nv,du=None,dv=None): # tile coordinates, v down
    uu,vv=np.meshgrid(u0+np.arange(nu)/S,v0-np.arange(nv)/S)
    if du is not None: uu=uu+du; vv=vv+dv
    x,y=proj(q,uu.ravel(),vv.ravel()); x=x.reshape(uu.shape); y=y.reshape(uu.shape)
    a=np.stack([map_coordinates(im[...,c],[y,x],order=1,mode='constant',cval=0) for c in range(3)],-1); ok=(x>2)&(x<1277)&(y>2)&(y<1700)
    # foreshortened rows are blurred: sharpness = pixels of the photo per tile pixel
    j=np.abs(np.gradient(x,axis=1)*np.gradient(y,axis=0)-np.gradient(x,axis=0)*np.gradient(y,axis=1)); return a,ok,j
# one big sheet: u -1.3 … 3.4, v 6.2 … -.75
U0,V0=-1.2,5.9; NU,NV=int(4.7*S),int(6.6*S); A,ok,J=rect(U0,V0,NU,NV); L=A@np.array([.35,.5,.15],np.float32)
sat=A.max(-1)-A.min(-1); post=(L<42); post=gf(post.astype(np.float32),10)>.30; w=(ok&~post).astype(np.float32)
sg=.16*S; m=gf(L*w,sg)/(gf(w,sg)+1e-3); v=gf((L-m)**2*w,sg)/(gf(w,sg)+1e-3); N=np.clip((L-m)/np.sqrt(v+4),-3,3)*w; conf=w*np.clip(np.sqrt(v)/14,.05,1)*np.clip(J*1.6,.05,1)
np.save(D+'N.npy',N); np.save(D+'conf.npy',conf); Image.fromarray(np.clip(128+50*N,0,255).astype(np.uint8)).resize((NU//2,NV//2)).save(D+'p5.jpg',quality=88); print(N.shape)

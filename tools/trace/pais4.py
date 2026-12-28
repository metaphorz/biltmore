# better camera: blocks of one row found again in the other rows, then all solved together
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates
from scipy.optimize import least_squares
D='out/trace/'; src=open(D+'pais.py').read().split('best=None')[0]; exec(src); q=np.load(D+'pais_q.npy'); im=np.asarray(Image.open('ref/photos/int/155.jpg').convert('RGB'),np.float32); S=200; U0,V0=-1.2,6.2; NU,NV=int(3.6*S),int(7.0*S)
def sheet(q):
    uu,vv=np.meshgrid(U0+np.arange(NU)/S,V0-np.arange(NV)/S); x,y=proj(q,uu.ravel(),vv.ravel()); x=x.reshape(uu.shape); y=y.reshape(uu.shape); L=sum(map_coordinates(im[...,c],[y,x],order=1,cval=0)*k for c,k in enumerate((.35,.5,.15))); ok=(x>2)&(x<1277)&(y>2)&(y<1700); w=(ok&~(gf((L<42).astype(np.float32),8)>.3)).astype(np.float32); sg=.16*S; m=gf(L*w,sg)/(gf(w,sg)+1e-3); v=gf((L-m)**2*w,sg)/(gf(w,sg)+1e-3); return np.clip((L-m)/np.sqrt(v+4),-3,3)*w,w
def ncc(t,s): # template over search window
    from scipy.signal import fftconvolve
    t=t-t.mean(); n=t.size; one=np.ones_like(t); a=fftconvolve(s,t[::-1,::-1],'valid'); m=fftconvolve(s,one,'valid')/n; e=fftconvolve(s*s,one,'valid')-n*m*m; return a/np.sqrt(np.maximum(e,1)*(t*t).sum())
for it in range(4):
    N,w=sheet(q); Image.fromarray(np.clip(128+50*N,0,255).astype(np.uint8)).save(D+'p7_%d.jpg'%it,quality=88); N=gf(N,.8); B=int([.24,.22,.20,.18][it]*S); R=int([.30,.14,.08,.05][it]*S); jr=2; pts=[]; bl=[]
    for v0 in np.arange(.1,1.0,.2):
        for u0 in np.arange(-.75,2.1,.19):
            py0=int((V0-(jr+v0))*S); px0=int((u0-U0)*S); 
            if px0-B<0 or px0+B>=NU: continue
            t=N[py0-B:py0+B,px0-B:px0+B]
            if w[py0-B:py0+B,px0-B:px0+B].mean()<.95: continue
            row=[]
            for j in range(-1,6):
                if j==jr: row.append((j,px0,py0,1.)); continue
                y=int((V0-(j+v0))*S); a,b,c,d=y-B-R,y+B+R,px0-B-R,px0+B+R
                if a<0 or b>NV or c<0 or d>NU or w[a:b,c:d].mean()<.9: continue
                C=ncc(t,N[a:b,c:d]); k=np.unravel_index(C.argmax(),C.shape)
                if C.max()>.45: row.append((j,px0+k[1]-R,y+k[0]-R,C.max()))
            if len(row)>2:
                i=len(bl); bl.append((u0,v0)); pts+= [(i,j,U0+X/S,V0-Y/S,s) for j,X,Y,s in row]
    P=np.array(pts); ix=P[:,0].astype(int); xs,ys=proj(q,P[:,2],P[:,3]); bl=np.array(bl); n=len(bl)
    def res2(z):
        o=z[6:].reshape(-1,2); x,y=proj(z[:6],o[ix,0],o[ix,1]+P[:,1]); k=P[:,4]; return np.concatenate([(x-xs)*k,(y-ys)*k,[(o[:,0]-bl[:,0]).mean()*50,(o[:,1]-bl[:,1]).mean()*50]])
    s=least_squares(res2,np.concatenate([q[:6],bl.ravel()]),loss='soft_l1',f_scale=1.5); r=res2(s.x)[:-2].reshape(2,-1); print(it,'blocks',n,'matches',len(P),'rms px',round(float(np.sqrt((r**2).mean()*2)),2),'median',round(float(np.median(np.hypot(*r))),2)); q=np.concatenate([s.x[:6],np.zeros(4)]); o=s.x[6:].reshape(-1,2); print(np.round(q[:6],3),'block fit',np.round(np.linalg.lstsq(np.c_[bl,np.ones(n)],o,rcond=None)[0],3).tolist())
np.save(D+'pais_q2.npy',q); R=rot(q[:3]); print('height in repeats',abs(np.cross(R[:,0],R[:,1])@q[3:6])); N,w=sheet(q); Image.fromarray(np.clip(128+50*N,0,255).astype(np.uint8)).save(D+'p7.jpg',quality=90)

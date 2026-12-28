# lattice, copies, average: one tile of the paisley damask
import sys, numpy as np, time
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates
from scipy.signal import fftconvolve
D='out/trace/'; exec(open(D+'pais.py').read().split('best=None')[0]); q=np.load(D+'pais_q2.npy'); im=np.asarray(Image.open('ref/photos/int/155.jpg').convert('RGB'),np.float32); S=360; U0,V0=-1.2,6.2; NU,NV=int(4.9*S),int(7.3*S)
uu,vv=np.meshgrid(U0+np.arange(NU)/S,V0-np.arange(NV)/S); x,y=proj(q,uu.ravel(),vv.ravel()); x=x.reshape(uu.shape).astype(np.float32); y=y.reshape(uu.shape).astype(np.float32); L=sum(map_coordinates(im[...,c],[y,x],order=1,cval=0)*k for c,k in enumerate((.35,.5,.15))).astype(np.float32)
J=np.abs(np.gradient(x,axis=1)*np.gradient(y,axis=0)-np.gradient(x,axis=0)*np.gradient(y,axis=1)); w=((x>2)&(x<1277)&(y>2)&(y<1700)&~(gf((L<42).astype(np.float32),14)>.25)).astype(np.float32); sg=.15*S; wd=gf(w,sg)+1e-3; m=gf(L*w,sg)/wd; v=gf((L-m)**2*w,sg)/wd; N=np.clip((L-m)/np.sqrt(v+4),-3,3)*w; C=w*np.clip(np.sqrt(v)/14,.05,1)*np.clip(J*2.2,.05,1); C=C*(~(((uu>1.2)&(vv<2.25))|((uu>1.62)&(vv<3.02))|(uu<-.99)|(vv<.75))); C=np.where(uu>1.5,np.minimum(C*2,1),C).astype(np.float32); del x,y,uu,vv
def ncc(t,s): t=t-t.mean(); n=t.size; one=np.ones_like(t); a=fftconvolve(s,t[::-1,::-1],'valid'); mm=fftconvolve(s,one,'valid')/n; e=fftconvolve(s*s,one,'valid')-n*mm*mm; return a/np.sqrt(np.maximum(e,1)*(t*t).sum())
Ns=gf(N,1.2); X=lambda u:int((u-U0)*S); Y=lambda v:int((V0-v)*S); T_=[]
for r in (1,2,3): # left paisley against the right column
    t=Ns[Y(r+.9):Y(r-.1),X(-.85):X(-.35)]; s=Ns[Y(r+1.6):Y(r-.8),X(1.7):X(3.1)]; c=ncc(t,s); k=np.unravel_index(c.argmax(),c.shape); T_.append((round(k[1]/S+1.7+.85,3),round(.7-k[0]/S,3),round(float(c.max()),2)))
print('second column',T_)
B=np.array([2.806,.325]); print('b',B); np.save(D+'b.npy',B)
W,H=int(round(B[0]*S)),S; u0=-.985; tx=np.arange(W)/S; ty=np.arange(H)/S; gx,gy=np.meshgrid(tx,ty) # tile px → plane: u=u0+x, v=1-y + shear
sh=B[1]/B[0]; cop=[(j,0) for j in (1,2,3,4,5)]+[(j,1) for j in (1,2,3)]; Gx,Gy=17,7; F={c:np.zeros((2,Gy,Gx),np.float32) for c in cop}
def up(f): return np.stack([map_coordinates(f[i],[gy*(Gy-1),gx/tx[-1]*(Gx-1)],order=1,mode='nearest') for i in (0,1)])
def take(c):
    j,k=c; d=up(F[c]); a=u0+gx+k*B[0]; b=j+1-gy+sh*(gx+k*B[0]); yy=(V0-b)*S+d[0]; xx=(a-U0)*S+d[1]; return map_coordinates(N,[yy,xx],order=1,cval=0).astype(np.float32),map_coordinates(C,[yy,xx],order=1,cval=0).astype(np.float32)*np.where(k==1,np.clip(.12-1.2*gx/B[0],0,.12),1)
def mean(P,p=1.5,rob=None):
    n=np.stack([a for a,_ in P]); ww=np.stack([gf(b,5)*(b>0) for _,b in P])**p; T=(n*ww).sum(0)/(ww.sum(0)+1e-6)
    if rob: e=gf(np.abs(n-T),(0,7,7)); ww=ww*np.exp(-(e/rob)**2); T=(n*ww).sum(0)/(ww.sum(0)+1e-6)
    return T
t0=time.time(); REF=(3,0)
for it in range(7):
    P={c:take(c) for c in cop}
    if it==0: T=P[REF][0]
    elif it<3: T=mean([P[c] for c in [(2,0),(3,0),(4,0),(5,0)]],1.0)
    else: T=mean([P[c] for c in cop if (P[c][1]>.03).mean()>.03],1.6,.7)
    Bk=int([.16,.16,.15,.13,.12,.11,.10][it]*S); R=int([.13,.09,.06,.04,.03,.02,.015][it]*S); Tp=np.pad(gf(T,.8),Bk+R,mode='wrap'); mv=[]; sc=[]
    for c in cop:
        a,cw=P[c]
        if (cw>.03).mean()<.03 or (it==0 and (c==REF or c[1])) or (it<3 and c[1]==1): continue
        ap=np.pad(gf(a,.8),Bk); wp=np.pad((cw>.02).astype(np.float32),Bk); new=np.zeros((2,Gy,Gx)); wt=np.zeros((Gy,Gx))
        for i in range(Gy):
            for l in range(Gx):
                yy,xx=int(i/(Gy-1)*(H-1)),int(l/(Gx-1)*(W-1)); pa=ap[yy:yy+2*Bk,xx:xx+2*Bk]; pw=wp[yy:yy+2*Bk,xx:xx+2*Bk]
                if pw.mean()<.45: continue
                r=ncc(pa*pw,Tp[yy:yy+2*Bk+2*R,xx:xx+2*Bk+2*R]); z=np.unravel_index(r.argmax(),r.shape)
                if r.max()<.30: continue
                new[:,i,l]=(-(z[0]-R),-(z[1]-R)); wt[i,l]=r.max()**4*pw.mean()
        k=gf(wt,.7,mode='nearest')+1e-5; g=np.stack([gf(new[i]*wt,.7,mode='nearest')/k*np.minimum(1,k*20) for i in (0,1)]); F[c]=F[c]+g.astype(np.float32); mv.append(np.abs(g).mean()); sc.append((c,round(float(wt.max()**.25),2)))
    print(it,'mean move px',round(float(np.mean(mv)),2),sc if it in (0,6) else '',round(time.time()-t0),'s',flush=True)
P=[take(c) for c in cop]; P=[p for p in P if (p[1]>.03).mean()>.03]; T=mean(P,1.6,.55); np.save(D+'T.npy',T); print(T.shape,[round(float(np.corrcoef(T[b>.05],a[b>.05])[0,1]),2) for a,b in P]); I=np.clip(128+55*np.vstack([np.hstack([T,T])]*3),0,255).astype(np.uint8); Image.fromarray(I).resize((1980,int(1980*3*H/(2*W))),Image.LANCZOS).save(D+'p6.jpg',quality=90)
# upper and lower edge of the tile made to meet: strips compared, difference spread over the whole height
E_=int(.14*S); gx0,gy0=gx,gy; gx,gy=np.meshgrid(tx,(np.arange(H+2*E_)-E_)/S); P=[take(c) for c in cop]; P=[p for p in P if (p[1]>.03).mean()>.03]; Q=mean(P,1.6,.55); n=26; xs=np.linspace(0,W-1,n); dd=np.zeros((n,2)); ws=np.zeros(n); R=16; b=int(.10*S); Qp=np.pad(gf(Q,.8),((R,R),(b+R,b+R)),mode='edge')
for i,xx in enumerate(xs.astype(int)):
    lo=np.pad(gf(Q,.8),((0,0),(b,b)),mode='edge')[H:H+2*E_,xx:xx+2*b]; up_=Qp[0:2*E_+2*R,xx:xx+2*b+2*R]; r=ncc(lo,up_); z=np.unravel_index(r.argmax(),r.shape); dd[i]=(z[0]-R,z[1]-R); ws[i]=max(0,r.max())**3
k=gf(ws,1.2)+1e-6; dd=np.stack([gf(dd[:,i]*ws,1.2)/k for i in (0,1)],1); print('edge offsets px',np.round(np.abs(dd).max(0),1)); dy=np.interp(np.arange(W),xs,dd[:,0]); dx=np.interp(np.arange(W),xs,dd[:,1]); yy,xx=np.mgrid[-E_:H+E_,0:W].astype(np.float32); rr=(yy/H-.5); Qw=map_coordinates(Q,[yy+E_-rr*dy,xx-rr*dx],order=1,mode='nearest'); T2=Qw[E_:E_+H].copy(); h=E_//2
for i in range(h): w_=.5+.5*i/h; T2[i]=w_*Qw[E_+i]+(1-w_)*Qw[E_+H+i]; T2[H-1-i]=w_*Qw[E_+H-1-i]+(1-w_)*Qw[E_-1-i]
np.save(D+'T.npy',T2)

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates, zoom
D='out/trace/'; S=256; U0,V0=-1.2,5.9; N=np.load(D+'N.npy'); C=np.load(D+'conf.npy'); NV,NU=N.shape; W,H=3*S,S; u0=-.62 # tile: u0 … u0+3, v 0 … 1 (picture rows downwards)
copies=[]
for k in (0,1):
    for j in range(-1,6):
        cx=(u0+3*k-U0)*S; cy=(V0-(j+1))*S  # top left of the copy in the sheet
        copies.append([cx,cy])
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); G=8 # displacement grid
nx,ny=3*G,G; fld=[np.zeros((2,ny+1,nx+1),np.float32) for _ in copies]
def disp(f): return np.stack([map_coordinates(f[i],[yy/H*ny,xx/W*nx],order=1,mode='nearest') for i in (0,1)])
def take(c,f):
    d=disp(f); Y,X=c[1]+yy+d[0],c[0]+xx+d[1]; return map_coordinates(N,[Y,X],order=1,cval=0),map_coordinates(C,[Y,X],order=1,cval=0)
def mean(rob=False):
    P=[take(c,f) for c,f in zip(copies,fld)]; n=np.stack([p[0] for p in P]); w=np.stack([p[1] for p in P]); w=np.stack([gf(a,6)*(a>0) for a in w])**1.5; T=(n*w).sum(0)/(w.sum(0)+1e-6)
    if rob: e=gf(np.abs(n-T),(0,10,10)); w2=w*np.exp(-(e/.75)**2); T=(n*w2).sum(0)/(w2.sum(0)+1e-6)
    return T,n,w
def pad(T,p): return np.pad(T,((p,p),(p,p)),mode='wrap')
for it in range(7):
    T,n,w=mean(it>1); R=[26,20,14,10,8,6,5][it]; B=int([.30,.26,.22,.20,.18,.16,.15][it]*S); Tp=pad(gf(T,1.0 if it<3 else .6),B+R+2); mv=0
    for ci,(c,f) in enumerate(zip(copies,fld)):
        a,wa=take(c,f)
        if (wa>.02).mean()<.05: continue
        ap=np.pad(gf(a,.8),B); wp=np.pad(wa,B); new=np.zeros_like(f); wt=np.zeros((ny+1,nx+1))
        for gy in range(ny+1):
            for gx in range(nx+1):
                y,x=int(gy/ny*H),int(gx/nx*W); pa=ap[y:y+2*B,x:x+2*B]; pw=wp[y:y+2*B,x:x+2*B]
                if pw.mean()<.03: continue
                best=(-9,0,0)
                for st,rg in ((max(1,R//5),R),(1,max(1,R//5))):
                    by,bx=best[1],best[2]
                    for dy in range(by-rg,by+rg+1,st):
                        for dx in range(bx-rg,bx+rg+1,st):
                            if abs(dy)>R or abs(dx)>R: continue
                            t=Tp[y+R+2+dy:y+R+2+dy+2*B,x+R+2+dx:x+R+2+dx+2*B]; s=(t*pa*pw).sum()/np.sqrt((t*t*pw).sum()*(pa*pa*pw).sum()+1e-6)-.0006*(dy*dy+dx*dx)/R*2
                            if s>best[0]: best=(s,dy,dx)
                new[:,gy,gx]=(-best[1],-best[2]); wt[gy,gx]=max(0,best[0])**2*pw.mean()
        k=gf(wt,1.0)+1e-4; sm=np.stack([gf(new[i]*wt,1.0)/k for i in (0,1)]); fld[ci]=f+sm.astype(np.float32); mv+=np.abs(sm).mean()
    print(it,'mean move',round(mv,2),flush=True)
T,n,w=mean(True); np.save(D+'T.npy',T); q=[np.corrcoef(T[w_>.05],a[w_>.05])[0,1] if (w_>.05).sum()>500 else 0 for a,w_ in zip(n,w)]; print(np.round(q,2)); I=np.clip(128+55*np.vstack([T,T]),0,255).astype(np.uint8); Image.fromarray(I).resize((W*2,H*4),Image.LANCZOS).save(D+'p6.jpg',quality=90)

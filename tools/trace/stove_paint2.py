import sys; sys.argv=['x']
src=open('out/trace/stove_paint.py').read().split("\nif __name__")[0].replace("A={n:lin(np.asarray(Image.open(S+f'rect{n}.png').convert('RGB'),dtype=np.float64)/255) for n in (392,393)}",'')
exec(src)
from scipy.ndimage import map_coordinates
PH={n:lin(np.asarray(Image.open(f'ref/photos/int/{n}.jpg').convert('RGB'),dtype=np.float64)/255) for n in (392,393)}
def flat(n,x0,x1,a,b,dep=0,dr=0): # a piece of the unrolled surface out of photo n, dep = how far it lies behind the bands on the front, dr = in front of the corner column
    k=0 if n==392 else 1; w=int(round((x1-x0)*U)); h=int(round((b-a)*U)); sx=x0+(np.arange(w)+.5)/U; vy=a+(np.arange(h)+.5)/U; X=np.where(sx<=4,sx,np.where(sx<=4+ARC,4+(R+dr)*np.sin(np.clip((sx-4)/R,0,np.pi/2)),4+R+dr)); Z=np.where(sx<=4,dep-dr*0,np.where(sx<=4+ARC,R-(R+dr)*np.cos(np.clip((sx-4)/R,0,np.pi/2)),R+(sx-4-ARC))); P=np.stack([np.broadcast_to(X,(h,w)),np.broadcast_to(vy[:,None],(h,w)),np.broadcast_to(Z,(h,w))],-1); uv=cam(q[6*k:6*k+6],f,P); return np.clip(np.stack([map_coordinates(PH[n][...,c],[uv[...,1]-.5,uv[...,0]-.5],order=3,mode='nearest') for c in range(3)],-1),0,None)
def white(I,wy=71,wx=71,sg=12,it=5,thr=.94,tint=.09):
    L=I@Yl+1e-6; pad=40; Lp=np.pad(L,pad,mode='reflect'); Ip=np.pad(I,((pad,pad),(pad,pad),(0,0)),mode='reflect'); z=2; l=Lp[::z,::z]; M=zoom(percentile_filter(l,85,size=(max(3,wy//z),max(3,wx//z))),z,order=1)[:Lp.shape[0],:Lp.shape[1]]; m=Lp>thr*M; B=None; chi=Ip/(Lp[...,None]+1e-6)
    for t in range(it):
        mm=binary_erosion(m,iterations=2 if t<it-1 else 2).astype(float); mm[m.sum()<50]=1; B=np.zeros_like(Ip)
        for c in range(3): n1,d1=gaussian_filter(Ip[...,c]*mm,sg),gaussian_filter(mm,sg); n2,d2=gaussian_filter(Ip[...,c]*mm,sg*3.5),gaussian_filter(mm,sg*3.5); w=np.clip(d1/.10,0,1); B[...,c]=w*n1/(d1+1e-6)+(1-w)*n2/(d2+1e-6)
        BL=B@Yl+1e-6; cb=B/BL[...,None]; m=(Lp>thr*BL)&(Lp<1.12*BL)&(np.abs(chi-cb).max(-1)<tint)
    return B[pad:-pad,pad:-pad]
def pdark(I,**k): return 1-I/white(I,**k)
def weigh(D,cen,gain=.35): # both photographs, each where it shows more
    H={n:mtf(n,*cen,D[n].shape[:2],sig=.5) for n in D}; W=sum(H[n]**2 for n in D)+1e-4; F=sum((H[n]**2/W)[...,None]*np.fft.fft2(D[n],axes=(0,1)) for n in D); h=np.sqrt(np.max([H[n]**2 for n in D],0)); g=1+gain*(1-h)*(h>.12); return np.fft.ifft2(F*g[...,None],axes=(0,1)).real
def clean(D,lo=.045,hi=.12): m=np.abs(D).max(-1); m=np.maximum(m,gaussian_filter(m,1.0)); w=np.clip((m-lo)/(hi-lo),0,1); w=w*w*(3-2*w); return np.clip(D*w[...,None],0,.995)
def glare(D,ref,sg=45): g=lambda v:gaussian_filter(v,sg); al=np.clip(g((D*ref).sum(-1))/(g((ref**2).sum(-1))+3e-4),.4,1.2); return D/al[...,None]
C=np.zeros((ny,nx,3)) # darkness, whole unrolled face
def put(D,x0,a): i,j=ix(x0),iy(a); h=min(D.shape[0],ny-j); w=min(D.shape[1],nx-i); C[j:j+h,i:i+w]=np.maximum(C[j:j+h,i:i+w],D[:h,:w])
from scipy.ndimage import label, find_objects
DEP=.030; R4={0:(.045,.565),1:(.665,1.935),2:(2.03,3.305),3:(3.40,3.935)}
def edges(D,m=13): # shadows and strips caught at the border of the window go, flowers that reach it stay
    k=D.max(-1)>.09; lb,n=label(k,np.ones((3,3))); h,w=k.shape; inner=np.zeros_like(k); inner[m:h-m,m:w-m]=1; cnt=np.bincount(lb.ravel(),minlength=n+1); ci=np.bincount(lb.ravel(),weights=inner.ravel().astype(float),minlength=n+1); keep=ci>.45*cnt; keep[0]=False; g=gaussian_filter(keep[lb].astype(float),.8); return D*np.clip(g*1.6,0,1)[...,None]
def haze(D,s=41,q=22,top=.3): # a veil of shadow without flowers in it
    p=np.stack([gaussian_filter(percentile_filter(D[...,c],q,size=s),6) for c in range(3)],-1); p=np.clip(p,0,top); return (D-p)/(1-p)
def tile(i,j):
    x0,x1=(i-1+.035,i-1+.948) if i<5 else ((4.015,4+ARC-.01) if i==5 else (4+ARC+.02,L-1.03)); a,b=R4[j]; use=(392,393) if i<4 and j<3 else ((392,) if i<4 else (393,)); G=dict(wx=71,wy=71)
    if i==5: G=dict(wx=13,wy=91,sg=7,tint=.16)
    if j==3: G=dict(wx=61,wy=25,sg=9,tint=.16,thr=.92)
    if i==5 and j==3: G=dict(wx=13,wy=41,sg=7,tint=.18)
    D={n:pdark(flat(n,x0,x1,a,b,dep=DEP if i<5 else 0),**G) for n in use}; info=''; yy=(a+(np.arange(D[use[0]].shape[0])+.5)/U)[:,None,None]; xx=(x0+(np.arange(D[use[0]].shape[1])+.5)/U)[None,:,None]
    if len(use)==2:
        dj,di,cc=moved(D[392],D[393]); D[393]=nshift(D[393],(dj,di,0),order=3,mode='nearest'); D[393]=glare(D[393],D[392]); info=f'{dj:.1f} {di:.1f} {cc:.2f}'; T=weigh(D,((x0+x1)/2,(a+b)/2),gain=-.15); only=weigh({392:D[392]},((x0+x1)/2,(a+b)/2),gain=0)
        if (i,j) in ((2,2),(3,2)): w=np.clip((yy-2.60)/.12,0,1); T=T*w+only*(1-w)
        if (i,j)==(1,2): w=np.clip((yy-2.35)/.12,0,1); T=T*w+only*(1-w)
    else: T=weigh(D,((x0+x1)/2,(a+b)/2),gain=(0 if i<4 else .15) if i<5 else .1)
    if j==3 and i<5: T=haze(T); cut=(3.80,3.81,3.775,3.865,3.90)[i]; T=T*np.clip((cut-yy)/.02,0,1)
    if i==4 and j==3: T=np.where((yy>3.70+.55*(xx-3.05))&(xx<3.36),0,T)
    if i==6 and j==3: T=T*np.clip((3.885-yy)/.01,0,1)
    lo,hi=(.10,.2) if (i,j)==(4,2) else (.08,.17) if j==3 or i==5 else (.06,.15); print(i+1,j+1,info,flush=True); return edges(clean(T,lo,hi)),x0,a
LINES=[-.041,.034,.5745,.653,1.945,2.019,3.315,3.388]
def strip(use,x0,x1,a,b,dr=0,vert=False,lo=.10,hi=.22):
    G=dict(wx=71,wy=max(5,int((b-a)*U)*2),sg=10,tint=.2,thr=.88) if not vert else dict(wx=max(5,int((x1-x0)*U)*2),wy=71,sg=10,tint=.2,thr=.88)
    D={n:pdark(flat(n,x0,x1,a,b,dr=dr),**G) for n in use}
    if len(use)==2: D[393]=glare(D[393],D[392],20)
    return clean(weigh(D,((x0+x1)/2,(a+b)/2),gain=.6),lo,hi),x0,a
if __name__=='__main__':
    for i in range(7):
        for j in range(4): put(*tile(i,j))
    np.save(S+'stove_C1.npy',C)
    for k in range(4): # sprigs on the bands
        a,b=LINES[2*k]+.010,LINES[2*k+1]-.010
        for i in range(7):
            x0,x1=(i-1+.035,i-1+.948) if i<5 else ((4.01,4+ARC-.01) if i==5 else (4+ARC+.01,L-1.03)); put(*strip((392,393) if i<3 else (393,),x0,x1,a,b,dr=.04 if i==5 else 0))
    for i in range(4): put(*strip((392,),i-.05+.011,i+.03-.011,-.04,3.93,vert=True))
    for i in range(5): put(*strip((392,) if i<4 else (393,),i-1+.02,i-1+.98,-.375,-.115,lo=.12,hi=.24))
    put(*strip((393,),4.0,4+ARC,-.375,-.115,dr=.05,lo=.12,hi=.24)); put(*strip((393,),4+ARC+.01,L-1.03,-.375,-.115,lo=.12,hi=.24))
    np.save(S+'stove_C2.npy',C); foot={}
    for nm,a,b in (('torus',4.005,4.10),('swag',4.13,4.305)):
        c=strip((393,),4.0,4+ARC,a,b,dr=.06,lo=.12,hi=.24)[0]; sd=strip((393,),4+ARC+.02,4+ARC+.90,a,b,lo=.12,hi=.24)[0]; put(c,4.0,a); put(sd,4+ARC+.02,a)
        for i in range(5): put(sd if i%2 else sd[:,::-1],i-1+.06,a)
    np.save(S+'stove_C3.npy',C); Image.fromarray((np.clip(enc(1-C),0,1)*255).astype(np.uint8)).save(S+'z.jpg',quality=92)

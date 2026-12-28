import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter, label, distance_transform_edt, zoom
S='out/trace/'
A=np.asarray(Image.open('ref/photos/int/157.jpg').convert('RGB'),dtype=np.float32)[:700,:420]; h=np.load(S+'dam_h.npy')
def proj(u,v): d=h[6]*u+h[7]*v+1; return (h[0]*u+h[1]*v+h[2])/d,(h[3]*u+h[4]*v+h[5])/d
G=A[...,1]*.55+A[...,2]*.25+A[...,0]*.2
NS,NV=1024,1254; U0=.12
s,v=np.meshgrid((np.arange(NS)+.5)/NS,(np.arange(NV)+.5)/NV)
def ok(X,Y):
    x=X*3.5; y=Y*3.5; edge=1060+(y-300)*(1088-1060)/1300-10
    fl=np.interp(x,[0,160,330,480,520,660,700,800,1000,1100],[1590,1640,1700,1690,1660,1625,1850,1900,1960,1960])
    return np.clip(np.minimum.reduce([(x-6)/14,(edge-x)/14,(y-6)/14,(fl-y)/16]),0,1)
g0=gaussian_filter(G,16); sd=np.sqrt(gaussian_filter((G-g0)**2,16))+3; N0=(G-g0)/sd
C=np.zeros((NV,NS)); W=np.zeros((NV,NS)); lst=[]
for du,dv,pr in ((0,0,1.0),(-1,.5,.75)):
    for n in (-2,-1,0,1,2):
        X,Y=proj(U0+s+du,v+dv+n); w=ok(X,Y)*pr
        if (w>.3).mean()<.01: continue
        g=map_coordinates(N0,[Y,X],order=3,cval=0,mode='nearest'); lst.append((g,w)); print(du,dv,n,'covers %.2f'%(w>.3).mean())
# every copy moved a little onto the first by a slow block match, then the best copy wins
ref=np.zeros((NV,NS)); rw=np.zeros((NV,NS))
def fit(a,wa,b,wb,B=70,M=24):
    P=[]
    for y in range(B,NV-B+1,48):
        for x in range(B,NS-B+1,48):
            if wa[y-B:y+B:6,x-B:x+B:6].mean()<.75 or wb[y-B:y+B:6,x-B:x+B:6].mean()<.75: continue
            a0=a[y-B:y+B:3,x-B:x+B:3].ravel(); bst=(-9,0,0)
            for dy in range(-M,M+1,3):
                for dx in range(-M,M+1,3):
                    y0,x0=y-B+dy,x-B+dx
                    if y0<0 or x0<0 or y0+2*B>NV or x0+2*B>NS: continue
                    c=np.corrcoef(a0,b[y0:y0+2*B:3,x0:x0+2*B:3].ravel())[0,1]
                    if c>bst[0]: bst=(c,dx,dy)
            if bst[0]>.4: P.append((x,y,bst[1],bst[2],bst[0]))
    return np.array(P)
lst.sort(key=lambda t:-(t[1]>.3).mean()); ref,rw=lst[0][0].copy(),lst[0][1].copy()
for g,w in lst[1:]:
    P=fit(ref,rw,g,w)
    if len(P)>2:
        cx,cy=np.average(P[:,2],weights=P[:,4]),np.average(P[:,3],weights=P[:,4]); print(len(P),'blocks, shift %.1f %.1f, match %.2f, spread %.1f %.1f'%(cx,cy,P[:,4].mean(),P[:,2].std(),P[:,3].std()))
        g=np.roll(g,(-int(round(cy)),-int(round(cx))),(0,1)); w=np.roll(w,(-int(round(cy)),-int(round(cx))),(0,1))
    k=w*(1-np.clip(rw,0,1)); ref=(ref*rw+g*k)/np.maximum(rw+k,1e-3); rw=np.clip(rw+k,0,1)
print('covered',(rw>.3).mean()); np.save(S+'dam_c.npy',np.stack([ref,rw]).astype(np.float32))
Image.fromarray(np.clip(ref*42+110,0,255).astype(np.uint8)).save(S+'z.jpg',quality=92)

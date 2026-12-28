import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
S='out/trace/'
A=np.asarray(Image.open('ref/photos/int/393.jpg').convert('RGB'),dtype=np.float32); h=np.load(S+'geo_h.npy')
def proj(u,v): d=h[6]*u+h[7]*v+1; return (h[0]*u+h[1]*v+h[2])/d,(h[3]*u+h[4]*v+h[5])/d
G=A.mean(-1); m=gaussian_filter(G,26); sd=np.sqrt(gaussian_filter((G-m)**2,26)); L=(G-m)/sd
N=512; u,v=np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N); acc=np.zeros((N,N)); w=np.zeros((N,N)); col=np.zeros((N,N,3)); n=0
def warp(a,dx,dy): return np.roll(a,(-dy,-dx),(0,1))
T=[]
for i in range(-1,5):
    for j in range(-1,14):
        X,Y=proj(u+i,v+j); ok=(X>1062)&(X<1278)&(Y>331)&(Y<1010)
        if ok.mean()<.97: continue
        T.append((map_coordinates(L,[Y,X],order=3,mode='nearest'),np.stack([map_coordinates(A[...,c],[Y,X],order=1,mode='nearest') for c in range(3)],-1)))
print(len(T),'cells')
ref=np.mean([t[0] for t in T],0)
for it in range(3): # every cell moved by whole pixels onto the mean
    F=np.conj(np.fft.fft2(ref-ref.mean())); out=[]; cs=[]
    for g,c in T:
        cc=np.fft.ifft2(np.fft.fft2(g-g.mean())*F).real; y,x=np.unravel_index(cc.argmax(),cc.shape); y=(y+N//2)%N-N//2; x=(x+N//2)%N-N//2
        if abs(x)>40 or abs(y)>40: continue
        out.append(warp(g,x,y)); cs.append(warp(c,x,y))
    ref=np.mean(out,0); print(it,len(out),'sharpness',ref.std())
C=np.median(np.array(cs),0); np.save(S+'geo_t.npy',ref); 
im=np.clip(ref*60+140,0,255).astype(np.uint8); I=Image.fromarray(np.tile(im,(2,2))); J=Image.fromarray(np.tile(np.clip(C,0,255).astype(np.uint8),(2,2,1))); O=Image.new('RGB',(2060,1024)); O.paste(I.convert('RGB'),(0,0)); O.paste(J,(1036,0)); O.save(S+'z.jpg',quality=92)
print('colours: dark %s light %s'%(np.round(np.percentile(C.reshape(-1,3),12,0)),np.round(np.percentile(C.reshape(-1,3),92,0))))

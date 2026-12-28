import numpy as np
from PIL import Image
from scipy import ndimage as nd
S='out/trace/'
im=np.asarray(Image.open('ref/photos/int/394.jpg').convert('RGB'),np.float32)/255
f,cx,cy=1434.,640.,853.5; th=np.arctan(f/23780); h=1.0
def plane(u,v): x=(u-cx)/f; y=(v-cy)/f; yw=y*np.cos(th)+np.sin(th); zw=np.cos(th)-y*np.sin(th); return x/yw*h,zw/yw*h
def pix(X,Z): # world point (X, h, Z) to pixel
    y=h*np.cos(th)-Z*np.sin(th); z=h*np.sin(th)+Z*np.cos(th); return cx+f*X/z,cy+f*y/z
a=np.array(plane(0.,1461.)); b=np.array(plane(515.,1393.)); d=(b-a)/np.linalg.norm(b-a); n=np.array([d[1],-d[0]]); n=n if n[1]<0 else -n; print('far edge',a,b,'angle',np.degrees(np.arctan2(d[1],d[0])))
for q in ((0,1706),(700,1706),(660,1600),(560,1440)): p=np.array(plane(*map(float,q)))-a; print(q,'along',p@d,'across',p@n)
R=.5 # mm per pixel of the straightened picture times 1000
A0,A1,B0,B1=.0,1.05,.0,.95; px=.0008; X,Y=np.meshgrid(np.arange(A0,A1,px),np.arange(B0,B1,px)); P=a[:,None,None]+d[:,None,None]*X+n[:,None,None]*Y; u,v=pix(P[0],P[1]); out=np.stack([nd.map_coordinates(im[...,k],[v,u],order=3,cval=1) for k in range(3)],-1); np.save(S+'cov_rgb.npy',out); np.save(S+'cov_uv.npy',np.stack([u,v])); Image.fromarray((np.clip(out,0,1)*255).astype('uint8')).save(S+'z.jpg',quality=92); print(out.shape)

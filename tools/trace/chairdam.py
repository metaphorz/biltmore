# damask of the armchairs from int 390 (chair seen from behind): straighten, average with its mirror image, split into figure and ground
import numpy as np
from PIL import Image
from scipy import ndimage as nd, optimize as op
S='out/trace/'
im=np.asarray(Image.open('ref/photos/int/390.jpg').convert('RGB'),np.float32)/255
OX,OY=400,1640; q=lambda x,y:(OX+x/4,OY+y/4)
pairs=[((385,612),(1025,590)),((358,790),(1090,755)),((498,965),(980,950)),((365,543),(1032,512)),((672,940),(792,935))]; axis=[(683,365),(708,625),(745,1078)]
# image = A * (X, Y, 1) with a little perspective; X in metres to the right, Y downwards from the middle of the cloth
W,H=.250,.226; nx,ny=1000,904
def grid(p):
    X,Y=np.meshgrid((np.arange(nx)+.5)/nx*2*W-W,(np.arange(ny)+.5)/ny*2*H-H); d=1+p[6]*X+p[7]*Y; return OX+(p[0]*X+p[1]*Y+p[2])/d/4,OY+(p[3]*X+p[4]*Y+p[5])/d/4
p0=np.array([2241,150,712,-88,1950,660,0,0.])
f=.75*im[...,2]+.25*im[...,1]; lo=nd.gaussian_filter(f,14); sd=np.sqrt(nd.gaussian_filter((f-lo)**2,14)); n=(f-lo)/(sd+.02)
def samp(a,p,o=1): x,y=grid(p); return nd.map_coordinates(a,[y,x],order=o,mode='nearest')
def cost(d):
    p=p0+d*np.array([0,40,12,40,0,0,.12,.12]); a=samp(n,p)[::4,::4]; m=slice(20,206),slice(18,232); a=nd.gaussian_filter(a,1)[m]; b=a[:,::-1]; return -float(((a-a.mean())*(b-b.mean())).mean()/a.var())
print('start',cost(np.zeros(8))); r=op.minimize(cost,np.zeros(8),method='Powell',options=dict(maxiter=6,xtol=.01,ftol=1e-4)); print('sym',r.fun,r.x.round(2)); p=p0+r.x*np.array([0,40,12,40,0,0,.12,.12])
rgb=np.stack([samp(im[...,k],p,3) for k in range(3)],-1); np.save(S+'cd_rgb.npy',rgb); Image.fromarray((np.clip(rgb,0,1)*255).astype('uint8')).save(S+'cd_rect.png'); np.save(S+'cd_p.npy',p)

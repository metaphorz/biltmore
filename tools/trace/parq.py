import sys
S='out/trace/'
exec(open('out/trace/floorpt.py').read().split("k=1/.40625")[0])
from PIL import Image
from scipy.ndimage import map_coordinates
FLo=4.45+1.11/U; n=390; im=np.asarray(Image.open('ref/photos/int/390.jpg').convert('RGB'),float); p,f,c=CAM[n]
x0,x1,z0,z1,s=-1.1,1.6,2.6,3.9,500
W,H=int((x1-x0)*s),int((z1-z0)*s); Xs,Zs=np.meshgrid(x0+(np.arange(W)+.5)/s,z0+(np.arange(H)+.5)/s)
R=rot(p[:3]); P=np.stack([(Xs+.411)/U,np.full_like(Xs,FLo),(1.60*U-Zs)/U],-1).reshape(-1,3)
Q=P@R.T+p[3:6]; u=f*Q[:,0]/Q[:,2]+c[0]; v=f*Q[:,1]/Q[:,2]+c[1]
o=np.stack([map_coordinates(im[...,k],[v,u],order=1,cval=0) for k in range(3)],-1).reshape(H,W,3); Image.fromarray(o.clip(0,255).astype('uint8')).save(S+'parq.jpg',quality=92); print(W,H)

# Draw the roof height map in house axes: x = out of the front (east), y = north along the front.
import numpy as np, math, sys
from PIL import Image, ImageDraw
P=np.load('./ref/lidar/house.npz'); C=P['c']; I=P['i']; P=P['p']
A=math.radians(-16.0+float(sys.argv[1]) if len(sys.argv)>1 else -16.0)
u=P[:,0]*math.cos(A)+P[:,1]*math.sin(A); v=-P[:,0]*math.sin(A)+P[:,1]*math.cos(A)
z=P[:,2]
x0,x1,y0,y1=-125,60,-60,135
res=0.2
W=int((x1-x0)/res);H=int((y1-y0)/res)
ix=((u-x0)/res).astype(int); iy=((v-y0)/res).astype(int)
m=(ix>=0)&(ix<W)&(iy>=0)&(iy<H)&(C!=5)&(C!=4)&(C!=3)
g=np.full((H,W),np.nan)
o=np.argsort(z[m]); g[iy[m][o],ix[m][o]]=z[m][o]
np.save('./ref/lidar/dsm.npy',g)
# fill small holes
from scipy import ndimage as nd
bad=np.isnan(g); idx=nd.distance_transform_edt(bad,return_distances=False,return_indices=True); f=g[tuple(idx)]
gy,gx=np.gradient(f,res)
sh=np.clip(0.55+0.45*(-gx*0.6+gy*0.6)/np.sqrt(1+gx**2+gy**2),0,1)
t=np.clip((f-672)/(716-672),0,1)
import matplotlib; matplotlib.use('Agg'); from matplotlib import cm
rgb=(matplotlib.colormaps['turbo'](t)[:,:,:3]*sh[:,:,None]*255).astype(np.uint8)
im=Image.fromarray(rgb[::-1]); dr=ImageDraw.Draw(im)
for gx_ in range(-120,60,10):
    X=(gx_-x0)/res; dr.line([(X,0),(X,H)],fill=(255,255,255) if gx_%50==0 else (110,110,110),width=1); dr.text((X+2,2),str(gx_),fill=(255,255,255))
for gy_ in range(-60,135,10):
    Y=H-(gy_-y0)/res; dr.line([(0,Y),(W,Y)],fill=(255,255,255) if gy_%50==0 else (110,110,110),width=1); dr.text((2,Y+1),str(gy_),fill=(255,255,255))
im.save('./ref/lidar/dsm.png'); print(im.size)

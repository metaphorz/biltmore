import numpy as np, math
from scipy import ndimage as nd
from PIL import Image, ImageDraw
R='./ref/lidar/'
D=np.load(R+'house.npz'); C=D['c']; P=D['p']
sx,sz,rot=0.1088,0.1072,-15.95; tx,tz=-60.42,-103.98
A=math.radians(rot); u=P[:,0]*math.cos(A)+P[:,1]*math.sin(A); v=-P[:,0]*math.sin(A)+P[:,1]*math.cos(A)
px=(v-tx)/sx; py=(u-tz)/sz
np.savez_compressed(R+'plan_pts.npz',px=px.astype(np.float32),py=py.astype(np.float32),z=P[:,2],c=C)
x0,x1,y0,y1=20,1720,20,760   # include stables to the north
m=(px>x0)&(px<x1)&(py>y0)&(py<y1)&(C!=5)&(C!=4)&(C!=3)
k=1.0/1.0
W=int((x1-x0)*k);H=int((y1-y0)*k)
ix=((px[m]-x0)*k).astype(int);iy=((py[m]-y0)*k).astype(int);z=P[:,2][m]
g=np.full((H,W),np.nan); o=np.argsort(z); g[iy[o],ix[o]]=z[o]
bad=np.isnan(g); idx=nd.distance_transform_edt(bad,return_distances=False,return_indices=True); f=g[tuple(idx)]
f=nd.median_filter(f,3)
np.save(R+'planH.npy',f)   # row = py-20, col = px-20
def q(x,y,r=2):
    a=f[int(y-y0)-r:int(y-y0)+r+1,int(x-x0)-r:int(x-x0)+r+1]; return float(np.median(a))
pts=dict(drive_front=(517,560),drive_far=(517,700),front_terrace=(300,480),terrace_n=(800,515),winter_terrace=(635,430),porte=(983,620),stable_court=(1130,560),kitchen_court=(1000,300),
 library_terrace=(60,350),south_terrace=(40,600),loggia_roof=(340,205),loggia_front_roof=(228,385),wg_roof_edge=(720,300),wg_roof_low=(655,372),wg_top=(635,284),stair_roof=(423,373),stair_edge=(385,373),lift=(456,430),banq_ridge=(803,285),west_of_house=(516,30))
for n,(a,b) in pts.items(): print('%-18s %.2f'%(n,q(a,b)))

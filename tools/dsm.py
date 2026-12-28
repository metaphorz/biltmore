# Height map of the house from the laser scan, rotated so the front faces right (+X) and north is up-ish.
import numpy as np, sys, math
from PIL import Image
d=np.load('./ref/lidar/house.npz'); P=d['p']; C=d['c']
print('ground z near house', np.percentile(P[C==2][:,2],[5,25,50,75,95]))
# find rotation: maximise sharpness of the projection histogram of roof edge points
sel=(C==6)|((P[:,2]>672)&(C!=2))
box=(P[:,0]>-110)&(P[:,0]<-20)&(P[:,1]>-45)&(P[:,1]<85)
Q=P[box&(C==6)]
print('building pts',len(Q),'z',np.percentile(Q[:,2],[1,50,99,100]))
best=None
for a in np.arange(-20,-10,0.1):
    r=math.radians(a); u=Q[:,0]*math.cos(r)+Q[:,1]*math.sin(r); v=-Q[:,0]*math.sin(r)+Q[:,1]*math.cos(r)
    h1=np.histogram(u,bins=np.arange(u.min(),u.max(),0.1))[0]; h2=np.histogram(v,bins=np.arange(v.min(),v.max(),0.1))[0]
    s=(np.diff(h1)**2).sum()+(np.diff(h2)**2).sum()
    if best is None or s>best[0]: best=(s,a)
print('best rotation',best)

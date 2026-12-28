# dem.py : ground and tree tops in house coordinates (X north, Z east, Y up) from the scan points in ref/dem/near.npz -> ref/dem/grid.npz
import numpy as np, math
from scipy import ndimage as nd
d=np.load('ref/dem/near.npz'); P=d['p']; C=d['c']; sx,sy,v0,u0,a,_=np.load('ref/lidar/register.npy')
def conv(x,y):
    r=math.radians(a); u=x*math.cos(r)+y*math.sin(r); v=-x*math.sin(r)+y*math.cos(r); return ((v-v0)/sx-517)*.1088, ((u-u0)/sy-283)*.1072
X,Z=conv(P[:,0],P[:,1]); Y=P[:,2]-682.65; S=1.0; x0,z0=-440,-440; n=880
def grid(m,op):
    i=((X[m]-x0)/S).astype(int); j=((Z[m]-z0)/S).astype(int); k=(i>=0)&(i<n)&(j>=0)&(j<n); i,j,y=i[k],j[k],Y[m][k]
    if op=='mean': s=np.zeros((n,n)); c=np.zeros((n,n)); np.add.at(s,(j,i),y); np.add.at(c,(j,i),1); return np.where(c>0,s/np.maximum(c,1),np.nan)
    g=np.full((n,n),-1e9); np.maximum.at(g,(j,i),y); return np.where(g>-1e8,g,np.nan)
G=grid(C==2,'mean'); T=grid((C>=3)&(C<=5),'max')
bad=np.isnan(G); idx=nd.distance_transform_edt(bad,return_distances=False,return_indices=True); G=G[tuple(idx)]; G=np.where(bad,nd.gaussian_filter(G,2.5),G); G=nd.gaussian_filter(G,.7)
T=np.where(np.isnan(T),0,T-G); np.savez_compressed('ref/dem/grid.npz',G=G.astype(np.float32),T=T.astype(np.float32),B=bad); print('ground',G.min(),G.max(),'filled %.0f%%'%(100*bad.mean()))

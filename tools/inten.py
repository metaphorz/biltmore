# inten.py X0 Z0 X1 Z1 zoom out.jpg : laser brightness of the ground (grass bright, paving dark) in house metres
import sys,math,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
X0,Z0,X1,Z1=map(float,sys.argv[1:5]); k=float(sys.argv[5]); d=np.load('ref/dem/near.npz'); P=d['p']; C=d['c']; I=d['i'].astype(float); sx,sy,v0,u0,a,_=np.load('ref/lidar/register.npy'); r=math.radians(a)
m=(C==2)|(C==1); u=P[m,0]*math.cos(r)+P[m,1]*math.sin(r); v=-P[m,0]*math.sin(r)+P[m,1]*math.cos(r); X=((v-v0)/sx-517)*.1088; Z=((u-u0)/sy-283)*.1072; I=I[m]; s=.7; q=(X>X0)&(X<X1)&(Z>Z0)&(Z<Z1); w,h=int((X1-X0)/s),int((Z1-Z0)/s); i=((X[q]-X0)/s).astype(int).clip(0,w-1); j=((Z[q]-Z0)/s).astype(int).clip(0,h-1)
S=np.zeros((h,w)); N=np.zeros((h,w)); np.add.at(S,(j,i),I[q]); np.add.at(N,(j,i),1); A=nd.gaussian_filter(S,.7)/np.maximum(nd.gaussian_filter(N,.7),1e-3); lo,hi=np.percentile(A,[2,98]); im=Image.fromarray((np.clip((A-lo)/(hi-lo),0,1)*255).astype(np.uint8)).resize((int((X1-X0)*k),int((Z1-Z0)*k)),1).convert('RGB'); D=ImageDraw.Draw(im)
g=10
for x in range(int(X0//g+1)*g,int(X1),g): D.line([((x-X0)*k,0),((x-X0)*k,im.size[1])],fill=(200,60,0) if x%50==0 else (90,60,0)); D.text(((x-X0)*k+2,2),str(x),fill=(255,255,0))
for z in range(int(Z0//g+1)*g,int(Z1),g): D.line([(0,(z-Z0)*k),(im.size[0],(z-Z0)*k)],fill=(200,60,0) if z%50==0 else (90,60,0)); D.text((2,(z-Z0)*k+2),str(z),fill=(255,255,0))
im.save(sys.argv[6],quality=88); print(im.size)

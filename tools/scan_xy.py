# scan_xy.py OUT x0 y0 x1 y1 ZOOM ylo yhi [px,py ...] : scan points in plan pixels as a picture, coloured by height between ylo and yhi; optional model points as white crosses
import sys, numpy as np
from PIL import Image, ImageDraw
out=sys.argv[1]; x0,y0,x1,y1,k,lo,hi=map(float,sys.argv[2:9]); d=np.load('ref/lidar/plan_pts.npz'); px,py,z=d['px'],d['py'],d['z']-682.65
m=(px>=x0)&(px<x1)&(py>=y0)&(py<y1)&(z>=lo)&(z<=hi); px,py,z=px[m],py[m],z[m]; W,H=int((x1-x0)*k),int((y1-y0)*k); im=Image.new('RGB',(W,H),(12,12,16)); dr=ImageDraw.Draw(im)
import colorsys
o=np.argsort(z)
for a,b,c in zip(px[o],py[o],z[o]):
    t=(c-lo)/(hi-lo); col=tuple(int(255*v) for v in colorsys.hsv_to_rgb(.7*(1-t),.9,1)); u,v=(a-x0)*k,(b-y0)*k; dr.ellipse([u-1.4,v-1.4,u+1.4,v+1.4],fill=col)
for i in range(int(x0//10+1)*10,int(x1),10): dr.line([((i-x0)*k,0),((i-x0)*k,H)],fill=(70,70,70)); dr.text(((i-x0)*k+2,2),str(i),fill=(255,255,255))
for j in range(int(y0//10+1)*10,int(y1),10): dr.line([(0,(j-y0)*k),(W,(j-y0)*k)],fill=(70,70,70)); dr.text((2,(j-y0)*k+2),str(j),fill=(255,255,255))
for s in sys.argv[9:]:
    P=[tuple(map(float,q.split(','))) for q in s.split(';')]; dr.line([((a-x0)*k,(b-y0)*k) for a,b in P],fill=(255,255,255),width=1)
im.save(out,quality=88); print(len(px),'points',W,H)

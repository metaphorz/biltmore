# dormel.py : front elevations of dormers from the scan. .venv/bin/python tools/dormel.py OUT.jpg "name px py dir ylo" …  (dir N S E W or degrees; colour = distance from the wall plane, grid 1 m, thick line every 5 m)
import sys, numpy as np
from PIL import Image, ImageDraw
z=np.load('ref/lidar/plan_pts.npz'); X,Y,Z=z['px'],z['py'],z['z']-682.65; K=60; W=int(7*K); Hh=int(10*K); it=sys.argv[2:]; C=6; R=(len(it)+C-1)//C
im=Image.new('RGB',(C*W,R*Hh),(16,18,22)); d=ImageDraw.Draw(im)
for i,s in enumerate(it):
    n,px,py,di,ylo=s.split(); px=float(px); py=float(py); ylo=float(ylo); o=(i%C*W,i//C*Hh)
    N={'N':(1,0),'S':(-1,0),'E':(0,1),'W':(0,-1)}.get(di)
    if N is None: a=np.radians(float(di)); N=(np.cos(a),np.sin(a))
    dx=(X-px)*.10886831; dz=(Y-py)*.10687464; b=dx*N[0]+dz*N[1]; a=dx*N[1]-dz*N[0]; m=(abs(a)<3.5)&(b>-3)&(b<1.2)&(Z>ylo)&(Z<ylo+10)
    for t in range(-3,4): d.line([o[0]+W/2+t*K,o[1],o[0]+W/2+t*K,o[1]+Hh],fill=(50,54,60) if t else (90,90,60))
    for t in range(0,11): q=o[1]+Hh-t*K-(np.ceil(ylo)-ylo)*K; d.line([o[0],q,o[0]+W,q],fill=(120,120,130) if (np.ceil(ylo)+t)%5==0 else (50,54,60)); d.text((o[0]+3,q-11),f'{np.ceil(ylo)+t:.0f}',fill=(170,170,170))
    A,B,H=a[m],b[m],Z[m]; k=np.argsort(B)
    for A1,B1,H1 in zip(A[k],B[k],H[k]):
        t=np.clip((B1+3)/3.8,0,1); c=(int(255*t),int(200*(1-abs(t-.75)*1.6)) if abs(t-.75)<.6 else 40,int(255*(1-t))); x=o[0]+W/2+A1*K; y=o[1]+Hh-(H1-ylo)*K; d.rectangle([x-1,y-1,x+1,y+1],fill=c)
    d.rectangle([o[0],o[1],o[0]+W-1,o[1]+Hh-1],outline=(200,200,200)); d.text((o[0]+8,o[1]+6),s,fill=(255,255,120))
im.save(sys.argv[1],quality=90)

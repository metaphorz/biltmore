# bumps.py OUT.jpg x0 y0 x1 y1 ZOOM : scan points standing above the model's plain roof, coloured by the difference, with the model's dormers drawn in
import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
out,x0,y0,x1,y1,zm=sys.argv[1],*map(float,sys.argv[2:7]); zm=int(zm)
R=np.fromfile('out/roof.f32',np.float32).reshape(1160,2200); P=np.load('ref/lidar/plan_pts.npz'); px,py,z=P['px'],P['py'],P['z']-682.65
m=(px>x0)&(px<x1)&(py>y0)&(py<y1); px,py,z=px[m],py[m],z[m]; r=R[np.clip(((py-40)*2).astype(int),0,1159),np.clip(((px-40)*2).astype(int),0,2199)]; d=z-r
W,Hh=int((x1-x0)*zm),int((y1-y0)*zm); im=np.full((Hh,W,3),255,np.uint8); bg=np.isfinite(d)&(r>-50)
def put(sel,col,s=1):
    X=((px[sel]-x0)*zm).astype(int); Y=((py[sel]-y0)*zm).astype(int); c=col if np.ndim(col)==1 else col[sel]
    for a in range(-s,s+1):
        for b in range(-s,s+1): im[np.clip(Y+a,0,Hh-1),np.clip(X+b,0,W-1)]=c
o=np.argsort(z); px,py,z,r,d,bg=px[o],py[o],z[o],r[o],d[o],bg[o]
put(bg&(np.abs(d)<=.22),np.array([225,225,225])); put(bg&(d<-.22)&(d>-2.5),np.array([200,215,255]))
t=np.clip((d-.22)/2.2,0,1); col=np.stack([255*np.clip(1.6-1.4*t,0,1),200*(1-t)*(t>.0)+30*t,60+190*t],1).astype(np.uint8); put(bg&(d>.22)&(d<6),col)
I=Image.fromarray(im); dr=ImageDraw.Draw(I); f=ImageFont.load_default(size=12)
try:
    J=json.load(open('out/ops.json')); A=J if isinstance(J,list) else J.get('ops',[])
    for q in A:
        if not q.get('dormer'): continue
        X=np.array([p[0]/.1088+517 for p in q['P']]); Y=np.array([p[2]/.1072+283 for p in q['P']]); a=[(X.min()-x0)*zm,(Y.min()-y0)*zm,(X.max()-x0)*zm,(Y.max()-y0)*zm]; dr.line(a,fill=(0,120,0),width=3); dr.text((a[0],a[1]-14),q['id'],fill=(0,100,0),font=f)
except Exception as e: print('ops',e)
for v in range(int(np.ceil(x0/10)*10),int(x1),10): dr.line([((v-x0)*zm,0),((v-x0)*zm,Hh)],fill=(255,150,150) if v%50 else (220,40,40)); 
for v in range(int(np.ceil(y0/10)*10),int(y1),10): dr.line([(0,(v-y0)*zm),(W,(v-y0)*zm)],fill=(170,170,255) if v%50 else (50,50,230))
for v in range(int(np.ceil(x0/50)*50),int(x1),50): dr.text(((v-x0)*zm+2,2),str(v),fill=(200,0,0),font=f)
for v in range(int(np.ceil(y0/50)*50),int(y1),50): dr.text((2,(v-y0)*zm+2),str(v),fill=(0,0,200),font=f)
I.save(out,quality=88); print(I.size)

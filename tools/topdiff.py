# topdiff.py : model heights minus scan heights as a picture. topdiff.py x0 y0 x1 y1 zoom out.jpg
import sys, numpy as np
from PIL import Image, ImageDraw
x0,y0,x1,y1=map(int,sys.argv[1:5]); z=int(sys.argv[5]); out=sys.argv[6]
S=np.load('ref/lidar/planH.npy')-682.65; G=np.fromfile('out/top.f32',np.float32).reshape(740,1700); n=min(S.shape[0],740)
d=(G[:n]-S[:n])[y0-20:y1-20,x0-20:x1-20]; s=S[y0-20:y1-20,x0-20:x1-20]; g=G[y0-20:y1-20,x0-20:x1-20]
def cm(d):
    a=np.clip(np.abs(d)/4,0,1)**.7; r=np.where(d>0,1,1-a); b=np.where(d<0,1,1-a); gg=1-a; return np.stack([r,gg,b],-1)
im=cm(d); im[g<-90]=[.3,.3,.3]; im=Image.fromarray((im*255).astype(np.uint8)).resize(((x1-x0)*z,(y1-y0)*z),0); D=ImageDraw.Draw(im)
for x in range((x0//25+1)*25,x1,25):
    D.line([((x-x0)*z,0),((x-x0)*z,im.size[1])],fill=(0,0,0) if x%100==0 else (190,190,190)); D.text(((x-x0)*z+2,2),str(x),fill=(0,0,0))
for y in range((y0//25+1)*25,y1,25):
    D.line([(0,(y-y0)*z),(im.size[0],(y-y0)*z)],fill=(0,0,0) if y%100==0 else (190,190,190)); D.text((2,(y-y0)*z+2),str(y),fill=(0,0,0))
im.save(out,quality=88); m=(g>-90)&(s>5); print('red = model higher, blue = lower. within 0.5 m: %.0f%%, 1 m: %.0f%%, 2 m: %.0f%%'%tuple(100*(np.abs(d[m])<k).mean() for k in (.5,1,2)))

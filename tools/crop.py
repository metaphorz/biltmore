# crop.py src x0 y0 x1 y1 zoom out  [grid step px]
import sys
from PIL import Image, ImageDraw
s,x0,y0,x1,y1,z,o=sys.argv[1],*map(int,sys.argv[2:6]),float(sys.argv[6]),sys.argv[7]
g=int(sys.argv[8]) if len(sys.argv)>8 else 0
a=Image.open(s).convert('RGB').crop((x0,y0,x1,y1)); a=a.resize((int(a.width*z),int(a.height*z)),Image.LANCZOS)
if g:
    d=ImageDraw.Draw(a)
    for x in range((x0//g+1)*g,x1,g): d.line([((x-x0)*z,0),((x-x0)*z,a.height)],fill=(255,120,120) if x%(g*5) else (255,0,0)); d.text(((x-x0)*z+2,1),str(x),fill=(220,0,0))
    for y in range((y0//g+1)*g,y1,g): d.line([(0,(y-y0)*z),(a.width,(y-y0)*z)],fill=(120,120,255) if y%(g*5) else (0,0,255)); d.text((1,(y-y0)*z+1),str(y),fill=(0,0,220))
a.save(o,quality=92); print(a.size)

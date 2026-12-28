# pcrop.py img x0 y0 x1 y1 zoom out [grid]  : crop of a photo with a labelled pixel grid
import sys
from PIL import Image, ImageDraw
f,x0,y0,x1,y1,z,o=sys.argv[1:8]; x0,y0,x1,y1=map(int,(x0,y0,x1,y1)); z=float(z); g=int(sys.argv[8]) if len(sys.argv)>8 else 0
im=Image.open(f).convert('RGB').crop((x0,y0,x1,y1)); im=im.resize((int(im.width*z),int(im.height*z)),Image.LANCZOS); d=ImageDraw.Draw(im,'RGBA')
if g:
    for x in range((x0//g+1)*g,x1,g): d.line([((x-x0)*z,0),((x-x0)*z,im.height)],fill=(255,0,0,70)); d.text(((x-x0)*z+2,1),str(x),fill=(255,0,0,255))
    for y in range((y0//g+1)*g,y1,g): d.line([(0,(y-y0)*z),(im.width,(y-y0)*z)],fill=(0,0,255,70)); d.text((1,(y-y0)*z+1),str(y),fill=(0,0,255,255))
im.save(o,quality=88); print(im.size)

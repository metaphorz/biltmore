# pc.py level x0 y0 x1 y1 zoom out [grid] : gridded crop of a plan level in main-floor pixel coordinates
import sys
from PIL import Image, ImageDraw
L={'L1':('pl1',0),'B1':('pl1',660),'B2':('pl1',1348),'L4':('pl2',0),'L3':('pl2',662),'L2':('pl2',1347),'M2':('pl2',1218)}
l,x0,y0,x1,y1,z,o=sys.argv[1:8]; x0,y0,x1,y1=map(int,(x0,y0,x1,y1)); z=float(z); g=int(sys.argv[8]) if len(sys.argv)>8 else 10
n,dy=L[l]; im=Image.open('ref/plans/%s.png'%n).convert('RGB')
c=im.crop((x0,y0+dy,x1,y1+dy)).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.LANCZOS); d=ImageDraw.Draw(c,'RGBA')
for x in range((x0//g+1)*g,x1,g):
    d.line([((x-x0)*z,0),((x-x0)*z,c.height)],fill=(255,0,0,110 if x%50==0 else 45)); d.text(((x-x0)*z+2,1),str(x),fill=(255,0,0,255))
for y in range((y0//g+1)*g,y1,g):
    d.line([(0,(y-y0)*z),(c.width,(y-y0)*z)],fill=(0,0,255,110 if y%50==0 else 45)); d.text((1,(y-y0)*z+1),str(y),fill=(0,0,255,255))
c.save(o,quality=90); print(c.size)

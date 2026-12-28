# gridpic.py out.jpg file x0 y0 x1 y1 [zoom] : crop of a photo with a labelled 100 px grid
import sys
from PIL import Image, ImageDraw
o,f,x0,y0,x1,y1=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]); z=float(sys.argv[7]) if len(sys.argv)>7 else 1
im=Image.open(f).convert('RGB').crop((x0,y0,x1,y1)); im=im.resize((int(im.width*z),int(im.height*z))); d=ImageDraw.Draw(im)
for x in range((x0+99)//100*100,x1,100): X=(x-x0)*z; d.line([(X,0),(X,im.height)],fill=(255,255,0),width=1); d.text((X+2,2),str(x),fill=(0,255,255))
for y in range((y0+99)//100*100,y1,100): Y=(y-y0)*z; d.line([(0,Y),(im.width,Y)],fill=(255,255,0),width=1); d.text((2,Y+2),str(y),fill=(0,255,255))
im.save(o,quality=88)

# photo 061 (large copy) and the model from the same solved camera, one above the other: front.py OUT x0 y0 x1 y1 [zoom] (pixels of the 3840 photo)
import sys
from PIL import Image, ImageDraw
R='./'
out,x0,y0,x1,y1=sys.argv[1],*map(int,sys.argv[2:6]); z=float(sys.argv[6]) if len(sys.argv)>6 else 1
src=sys.argv[7] if len(sys.argv)>7 else 'out/all/f061/f061.jpg'
a=Image.open(R+'ref/photos/big/ext061.jpg').convert('RGB'); b=Image.open(R+src).convert('RGB'); k=b.width/3840
def crop(i,s): return i.crop((int(x0*s),int(y0*s),int(x1*s),int(y1*s))).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.LANCZOS)
A,B=crop(a,1),crop(b,k); wide=A.width>A.height*1.2; o=Image.new('RGB',(A.width,A.height*2+6) if wide else (A.width*2+6,A.height)); 
for i,im in enumerate((A,B)):
    d=ImageDraw.Draw(im)
    for x in range((x0//100+1)*100,x1,100): d.line([((x-x0)*z,0),((x-x0)*z,im.height)],fill=(255,0,0) if x%500==0 else (255,120,120),width=1); d.text(((x-x0)*z+2,1),str(x),fill=(255,0,0))
    for y in range((y0//100+1)*100,y1,100): d.line([(0,(y-y0)*z),(im.width,(y-y0)*z)],fill=(0,0,255) if y%500==0 else (120,120,255),width=1); d.text((1,(y-y0)*z+1),str(y),fill=(0,0,255))
    o.paste(im,(0,i*(A.height+6)) if wide else (i*(A.width+6),0))
o.save(R+out if not out.startswith('/') else out,quality=90); print(o.size)

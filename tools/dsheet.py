# dsheet.py out cols cellw cellh id id ...  : contact sheet of drawings in ref/loc/d
import sys
from PIL import Image, ImageDraw
D='./ref/loc/d/'
out,c,w,h=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); ids=sys.argv[5:]
r=(len(ids)+c-1)//c; im=Image.new('RGB',(c*w,r*h),(30,30,30)); d=ImageDraw.Draw(im)
for i,s in enumerate(ids):
    try: a=Image.open(D+s.replace('/','_')+'v.jpg').convert('RGB')
    except Exception as e: print('missing',s); continue
    a.thumbnail((w-4,h-16)); im.paste(a,((i%c)*w+2,(i//c)*h+14)); d.text(((i%c)*w+4,(i//c)*h+1),s,fill=(255,255,0))
im.save(out,quality=88)

# art_sheet.py out.jpg cols width files... : numbered contact sheet
import sys,os
from PIL import Image,ImageDraw
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); F=sys.argv[4:]; T=[]
for f in F: im=Image.open(f).convert('RGB'); im.thumbnail((w-6,w-6)); T.append((os.path.basename(f)[:-4],im))
H=w+14; S=Image.new('RGB',(c*w,-(-len(T)//c)*H),(40,40,44)); d=ImageDraw.Draw(S)
for i,(n,im) in enumerate(T): x,y=i%c*w,i//c*H; S.paste(im,(x+3,y+3)); d.text((x+4,y+w-1),n,fill=(255,230,120))
S.save(o,quality=88)

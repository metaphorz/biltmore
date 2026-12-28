# flag.py : the flag on the stair tower, drawn by code -> src/art/flag_us.webp
import math
from PIL import Image, ImageDraw
S=4; W,H=760,400; im=Image.new('RGB',(W*S,H*S),(244,240,232)); d=ImageDraw.Draw(im); s=H*S/13
for i in range(0,13,2): d.rectangle([0,i*s,W*S,(i+1)*s],fill=(168,34,48))
cw,ch=W*S*.4,7*s; d.rectangle([0,0,cw,ch],fill=(44,48,92)); r=s*.31
for j in range(9):
    for i in range(11):
        if (i+j)%2: continue
        x,y=cw*(i+1)/12,ch*(j+1)/10; d.polygon([(x+(r if k%2==0 else r*.4)*math.sin(k*math.pi/5),y-(r if k%2==0 else r*.4)*math.cos(k*math.pi/5)) for k in range(10)],fill=(250,248,242))
im.resize((W,H),Image.LANCZOS).save('src/art/flag_us.webp',quality=88)

import sys
from PIL import Image
out=sys.argv[1]; W=int(sys.argv[2]); cols=int(sys.argv[3]); fs=sys.argv[4:]
ims=[]
for f in fs:
    im=Image.open(f).convert('RGB'); ims.append(im.resize((W,int(im.height*W/im.width))))
rows=[ims[i:i+cols] for i in range(0,len(ims),cols)]
H=sum(max(i.height for i in r) for r in rows); S=Image.new('RGB',(W*cols,H)); y=0
for r in rows:
    x=0
    for i in r: S.paste(i,(x,y)); x+=W
    y+=max(i.height for i in r)
S.save(out,quality=88)

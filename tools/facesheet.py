# facesheet.py OUTDIR : contact sheets of OUTDIR/facing/*.jpg, 48 on each
import sys,glob
from PIL import Image,ImageDraw
D=sys.argv[1]; F=sorted(glob.glob(D+'/facing/*.jpg')); w,h,c=290,207,8
for q in range(0,len(F),48):
    L=F[q:q+48]; S=Image.new('RGB',(c*w,((len(L)+c-1)//c)*h))
    for i,f in enumerate(L):
        t=Image.open(f).convert('RGB').resize((w,h)); d=ImageDraw.Draw(t); d.rectangle((0,0,w,12),fill=(0,0,0)); d.text((2,0),f.split('/')[-1][:-4],fill=(255,255,120)); S.paste(t,((i%c)*w,(i//c)*h))
    S.save(f'{D}/facing{q//48}.jpg',quality=88); print(f'{D}/facing{q//48}.jpg',S.size)

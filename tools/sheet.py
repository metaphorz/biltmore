# sheet.py out.jpg width files… : contact sheet, each row only as high as its tallest picture. env C = columns
import sys, os
from PIL import Image
o=sys.argv[1]; w=int(sys.argv[2]); fs=sys.argv[3:]
def f3(f):
    if os.path.exists(f): return f
    d,b=f.rsplit("/",1); g=d+"/"+b.zfill(7); return g if os.path.exists(g) else f
I=[Image.open(f3(f)).convert("RGB") for f in fs]; c=int(os.environ.get('C',0)) or (1 if len(I)<2 else 2 if len(I)<5 else 3 if len(I)<10 else 4)
T=[i.resize((w,int(i.height*w/i.width))) for i in I]; rows=[T[k:k+c] for k in range(0,len(T),c)]; hs=[max(t.height for t in r) for r in rows]; S=Image.new('RGB',(w*c,sum(hs))); y=0
for r,h in zip(rows,hs):
    for k,t in enumerate(r): S.paste(t,(k*w,y))
    y+=h
S.save(o,quality=88); print(S.size)

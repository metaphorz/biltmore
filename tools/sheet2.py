# sheet2.py out.jpg cols cellw cellh n n n ...  (numbers from ref/photos/int)
import sys,os
from PIL import Image, ImageDraw, ImageOps
D='./ref/photos/'+(os.environ.get('SET') or 'int')+'/'
t={l.split('\t')[0]:l.split('\t')[1] for l in open(D+'index.tsv')}
out,cols,cw,ch=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); fs=sys.argv[5:]
rows=(len(fs)+cols-1)//cols
im=Image.new('RGB',(cols*cw,rows*ch),(20,20,20)); d=ImageDraw.Draw(im)
for i,f in enumerate(fs):
    f='%03d'%int(f)
    try: a=ImageOps.exif_transpose(Image.open(D+f+'.jpg')).convert('RGB')
    except Exception as e: print(f,e); continue
    a.thumbnail((cw-4,ch-16)); x=(i%cols)*cw;y=(i//cols)*ch
    im.paste(a,(x+2,y+14)); d.text((x+4,y+1),f+' '+t.get(f,'')[:int(cw/6.2)-4],fill=(255,255,0))
im.save(out,quality=86); print(im.size)

# grab.py OUT.jpg DIR columns width SHOT:FRAME[:x0,y0,x1,y1] … : single frames out of the finished pieces (DIR/SHOT_NNNNN.mov), without the renderer
import sys,glob,re,subprocess,os,tempfile
from PIL import Image,ImageDraw
out,d,cols,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); P={}
for f in glob.glob(d+'/*.mov'):
    m=re.match(r'(.+)_(\d{5})\.mov$',os.path.basename(f))
    if m: P.setdefault(m[1],[]).append((int(m[2]),f))
I=[]
for a in sys.argv[5:]:
    q=a.split(':'); s,n=q[0],int(q[1]); L=[p for p in sorted(P.get(s,[])) if p[0]<=n]
    if not L: print('missing',a); continue
    t=tempfile.mktemp(suffix='.png'); subprocess.run(['ffmpeg','-v','error','-y','-ss',str(max(0,(n-L[-1][0])/30-.001)),'-i',L[-1][1],'-frames:v','1',t])
    if not os.path.exists(t): print('missing',a); continue
    im=Image.open(t).convert('RGB'); os.remove(t)
    if len(q)>2: im=im.crop(tuple(int(v) for v in q[2].split(',')))
    im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS); ImageDraw.Draw(im).text((4,2),a,fill=(255,255,0)); I.append(im)
rows=[I[i:i+cols] for i in range(0,len(I),cols)]; H=sum(max(i.height for i in r)+4 for r in rows); W=Image.new('RGB',(cols*(w+4),H)); y=0
for r in rows:
    x=0
    for i in r: W.paste(i,(x,y)); x+=w+4
    y+=max(i.height for i in r)+4
W.save(out,quality=91); print(W.size)

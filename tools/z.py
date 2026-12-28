# z.py TAG out.jpg "name x0 y0 x1 y1" … : enlarged cut-outs of pictures out/TAG/shot/NAME.jpg; corners as fractions 0..1 of the picture
import sys
from PIL import Image
tag,out,*c=sys.argv[1:]; n=len(c); col=min(3,n); S=620; T=Image.new('RGB',(col*S,((n+col-1)//col)*S))
for i,q in enumerate(c):
    a=q.split(); m=Image.open(f'out/{tag}/shot/{a[0]}.jpg').convert('RGB'); x0,y0,x1,y1=[float(v) for v in a[1:5]]; m=m.crop((int(x0*m.width),int(y0*m.height),int(x1*m.width),int(y1*m.height))); s=min(S/m.width,S/m.height); m=m.resize((max(1,int(m.width*s)),max(1,int(m.height*s))),Image.LANCZOS); T.paste(m,((i%col)*S,(i//col)*S))
T.save(out,quality=90)

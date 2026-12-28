import numpy as np, sys
from PIL import Image, ImageDraw
import matplotlib; matplotlib.use('Agg')
R='./ref/lidar/'
f=np.load(R+'planH.npy'); x0=y0=20
a,b,c,d,z=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]); out=sys.argv[6]; step=int(sys.argv[7]) if len(sys.argv)>7 else 20
lo,hi=float(sys.argv[8]) if len(sys.argv)>8 else 680, float(sys.argv[9]) if len(sys.argv)>9 else 718
s=f[b-y0:d-y0,a-x0:c-x0]
im=np.asarray(Image.fromarray(s.astype(np.float32)).resize((int((c-a)*z),int((d-b)*z)),Image.BILINEAR))
gy,gx=np.gradient(im,0.108/z)
sh=np.clip(0.6+0.4*(-gx*0.6-gy*0.6)/np.sqrt(1+gx**2+gy**2)*1.4,0,1)
rgb=(matplotlib.colormaps['turbo'](np.clip((im-lo)/(hi-lo),0,1))[:,:,:3]*sh[:,:,None]*255).astype(np.uint8)
I=Image.fromarray(rgb); dr=ImageDraw.Draw(I)
for x in range((a//step+1)*step,c,step):
    X=(x-a)*z; dr.line([(X,0),(X,I.height)],fill=(90,90,90)); dr.text((X+1,0),str(x),fill=(255,255,255))
for y in range((b//step+1)*step,d,step):
    Y=(y-b)*z; dr.line([(0,Y),(I.width,Y)],fill=(90,90,90)); dr.text((0,Y),str(y),fill=(255,255,255))
for x in range((a//step+1)*step,c,step):
    for y in range((b//step+1)*step,d,step):
        v=f[y-y0,x-x0]
        if v>675: dr.text(((x-a)*z+2,(y-b)*z+10),'%.1f'%(v-682.65),fill=(0,0,0))
I.save(out,quality=92); print(I.size)

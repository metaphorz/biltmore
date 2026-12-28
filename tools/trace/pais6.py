# colours: sage ground, buff figure with its dark drawing; one repeat 2.797 : 1, written as a picture that tiles
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, zoom
D='out/trace/'; T=np.load(D+'T.npy'); H,W=T.shape; OW,OH=1664,int(round(1664*H/W/8))*8
# close the seam at the sides: cross fade over 3 percent
n=int(.03*W); a=T.copy()
P=np.pad(a,((30,30),(30,30)),mode='wrap'); B=zoom(P,(OH/H,OW/W),order=3); oy,ox=int(round(30*OH/H)),int(round(30*OW/W)); t=B[oy:oy+OH,ox:ox+OW]
def wrap(f,x,s): p=np.pad(x,40,mode='wrap'); return f(p,s)[40:-40,40:-40]
t=t+1.1*(t-wrap(gf,t,2.2)) # the photograph is a little soft at this size
lo,hi=-.62,.50; m=np.clip((t-lo)/(hi-lo),0,1); m=m*m*(3-2*m)
rs=np.random.RandomState(4); w=rs.rand(OH,OW); warp=wrap(gf,rs.randn(OH,OW),(3.0,.5)); weft=wrap(gf,rs.randn(OH,OW),(.5,3.0)); warp/=warp.std(); weft/=weft.std()
hexc=lambda h: np.array([((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in [(h>>s&255)/255 for s in (16,8,0)]])
g,f,d=hexc(0x6d7e60),hexc(0xc8c0a4),hexc(0x8f8c70)
# satin ground, matt figure ; the drawing inside the figure lets the ground show through
c=g[None,None]*(1+.055*warp[...,None])*(1-m[...,None])+f[None,None]*(1+.050*weft[...,None])*m[...,None]
s=np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,None)**(1/2.4)-.055); im=(np.clip(s,0,1)*255+.5).astype(np.uint8); I=Image.fromarray(im); I.save('./src/art/dam_paisley.webp',quality=90,method=6); print(im.shape,'share of figure',m.mean().round(3)); Image.fromarray(np.vstack([np.hstack([im,im])]*4)).resize((1990,int(1990*4*OH/(2*OW))),Image.LANCZOS).save(D+'p6.jpg',quality=92)

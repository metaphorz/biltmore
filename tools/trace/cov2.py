import numpy as np
from PIL import Image
from scipy import ndimage as nd
S='out/trace/'
a=np.load(S+'cov_rgb.npy')[0:742,60:902]; a=np.clip(a,0,1); lin=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
mx,mn=lin.max(-1),lin.min(-1); L=lin.mean(-1); u=np.load(S+'cov_uv.npy')[0][0:742,60:902]; ok=u>3
sat=(mx-mn)/(mx+1e-3); green=lin[...,1]-lin[...,0]
g=ok&(L>.42)&(sat<.62)&(green<.02); g=nd.binary_erosion(nd.binary_opening(g,iterations=2),iterations=2); print('ground share',g.mean())
w=nd.gaussian_filter(g.astype(float),55)+1e-4; F=np.stack([nd.gaussian_filter(np.where(g,lin[...,k],0),55)/w for k in range(3)],-1); hc=lambda c:np.array([((c>>s&255)/255) for s in (16,8,0)])**2.2; T=hc(0xefe3c9)
k=(T/np.clip(F,.12,2)); k=k**.92; b=np.clip(lin*k,0,1)
# steeper edges: walk towards the brighter or darker side of every contour
g2=lambda x,s: nd.gaussian_filter(x,(s,s,0))
def bil(x,ss,sr,r):  # smooths inside a colour, keeps contours
    q=np.sqrt(x); n=np.zeros_like(x); d=np.zeros(x.shape[:2]+(1,)); base=np.sqrt(g2(x,1.2))
    for dy in range(-r,r+1,2):
        for dx in range(-r,r+1,2):
            z=np.roll(q,(dy,dx),(0,1)); zb=np.roll(base,(dy,dx),(0,1)); w=np.exp(-(dx*dx+dy*dy)/(2*ss*ss)-((zb-base)**2).sum(-1,keepdims=True)/(2*sr*sr)); n+=z*w; d+=w
    return (n/d)**2
b=bil(b,4.5,.085,8); b=bil(b,4.5,.06,8)
for i in range(5):
    l=nd.gaussian_filter(np.sqrt(b).mean(-1),2.0); s=nd.laplace(l); st=np.clip(np.abs(s)*140-.02,0,1)[...,None]*.42; hi=nd.maximum_filter(b,(3,3,1)); lo=nd.minimum_filter(b,(3,3,1)); b=b+(np.where((s<0)[...,None],hi,lo)-b)*st
b=g2(b,.8); y=b.mean(-1,keepdims=True); b=np.clip(y+(b-y)*.86,0,1)*.97
# a missing strip on the left edge of the photograph is taken from the lower flower's own mirror image
c=48; x0=c; m=b[:,x0:]; okm=ok[:,x0:]; print('missing',1-okm.mean(), (~okm).any(1).nonzero()[0][[0,-1]] if (~okm).any() else '')
i=nd.distance_transform_edt(~okm,return_distances=False,return_indices=True); m=m[tuple(i)]
q=m.reshape(-1,3).mean(0); print('mean',q.round(3)); t=np.concatenate([m[:,::-1],m],1); t=np.concatenate([t,t[::-1]],0); im=Image.fromarray((t**(1/2.2)*255).astype('uint8')); im.save('src/art/tyrcov.webp',quality=90,method=6); im.save(S+'z.jpg',quality=90); print(im.size,'metres',np.array(im.size)*.0008)

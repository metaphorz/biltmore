# Fit plan pixels -> metres: maximise overlap between the plan's roofed blocks and the scan's high points.
import numpy as np, math
from scipy import ndimage as nd
from scipy.optimize import minimize
from PIL import Image, ImageDraw
R='./ref/lidar/'
D=np.load(R+'house.npz'); C=D['c']; P=D['p']
blocks=[[(98,242),(215,242),(215,457),(98,457)],[(83,172),(215,172),(215,246),(98,246),(83,242),(65,225),(65,192)],[(215,232),(463,232),(463,356),(215,356)],
[(463,90),(494,57),(541,57),(573,90),(573,499),(461,499),(461,440),(442,440),(442,420),(405,428),(372,392),(372,330),(463,330)],
[(565,94),(702,94),(702,214),(598,214),(565,242)],[(700,90),(733,57),(780,57),(808,90),(808,175),(871,175),(871,393),(736,393),(736,214),(700,214)],
[(736,390),(843,390),(843,498),(736,498)],[(861,175),(917,175),(917,228),(861,228)],[(861,337),(917,337),(917,393),(861,393)],
[(800,97),(1000,97),(1000,182),(800,182)],[(843,385),(1045,385),(1045,463),(1022,463),(1022,530),(1035,526),(1035,607),(930,607),(930,526),(942,526),(942,487),(843,487)]]
SS=2
im=Image.new('L',(1170*SS,700*SS),0); d=ImageDraw.Draw(im)
for b in blocks: d.polygon([(x*SS,y*SS) for x,y in b],fill=255)
M=np.asarray(im).astype(float)/255
res=0.2
def lid(rot):
    A=math.radians(rot); u=P[:,0]*math.cos(A)+P[:,1]*math.sin(A); v=-P[:,0]*math.sin(A)+P[:,1]*math.cos(A)
    m=(C==6)&(P[:,2]>687.5)&(u>-110)&(u<-25)&(v>-60)&(v<58)
    H,_,_=np.histogram2d(u[m],v[m],bins=[np.arange(-110,-24.9,res),np.arange(-60,58.1,res)])
    return nd.binary_closing(H>0,iterations=2)
cache={}
def score(p,full=False):
    sx,sz,tx,tz,rot,ov=p
    rk=round(rot,2)
    if rk not in cache: cache[rk]=lid(rk)
    L=cache[rk]
    uu=np.arange(-110,-24.9,res)[:-1]+res/2; vv=np.arange(-60,58.1,res)[:-1]+res/2
    px=(vv-tx)/sx; py=(uu-tz)/sz
    Y,X=np.meshgrid(py*SS,px*SS,indexing='ij')
    # overhang: sample a dilated mask
    K=Md[int(np.clip(round(ov/0.05),0,20))]
    W=nd.map_coordinates(K,[Y,X],order=1)
    inter=np.minimum(W,L).sum(); un=np.maximum(W,L).sum()
    if full: return inter/un,W,L
    return -inter/un
Md={}
for k in range(21):
    r=k*0.05/0.108*SS
    if r<0.5: Md[k]=M
    else:
        dist=nd.distance_transform_edt(M<0.5); Md[k]=(dist<=r).astype(float)
best=None
for s in (0.106,0.108,0.110):
    for ov in (0.2,0.4):
        r=minimize(score,[s,s,-50-98*s+0.3,-50.2-499*s,-16.0,ov],method='Nelder-Mead',options=dict(initial_simplex=None,maxiter=420,xatol=1e-4,fatol=1e-6))
        print(s,ov,'->',np.round(r.x,4),'IoU %.4f'%-r.fun,flush=True)
        if best is None or r.fun<best.fun: best=r
iou,W,L=score(best.x,True)
img=np.zeros(W.shape+(3,),np.uint8); img[...,0]=(W*255); img[...,1]=(L*255)
Image.fromarray(img).transpose(Image.ROTATE_90 if False else Image.FLIP_LEFT_RIGHT).transpose(Image.FLIP_LEFT_RIGHT).resize((img.shape[1]*2,img.shape[0]*2)).save(R+'register.png')
np.save(R+'register.npy',best.x)

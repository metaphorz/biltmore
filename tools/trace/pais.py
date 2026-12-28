# camera over the coverlet in photo 155, from three columns of repeated motifs (one repeat = 1)
import numpy as np
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates
from PIL import Image
D='out/trace/'; f,cx,cy=1430.,640.,853.5
ros=[(904.8,1200.4),(834.3,1055.7),(782.2,959.6),(739.6,890.9),(704.3,831.7),(675.2,785.7)]
p2=[(1094.8,1243.9),(1002.2,1101.3),(929.6,991.7),(873,917.8),(826,855.7),(789,804.8)]
p1=[(771.7,1233),None,(671.7,983),(640.4,911.3),(615.2,848.3)]
obs=[]
for k,c in enumerate((ros,p2,p1)):
    for j,q in enumerate(c):
        if q: obs.append((k,j,*q))
obs=np.array(obs)
def rot(w):
    t=np.linalg.norm(w)+1e-12; k=w/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def proj(q,u,v): R=rot(q[:3]); P=R[:,0][:,None]*u+R[:,1][:,None]*v+q[3:6][:,None]; return cx+f*P[0]/P[2],cy+f*P[1]/P[2]
def res(q):
    o=np.array([[0,0],[q[6],q[7]],[q[8],q[9]]]); k=obs[:,0].astype(int); x,y=proj(q,o[k,0],o[k,1]+obs[:,1]); return np.concatenate([x-obs[:,2],y-obs[:,3]])
best=None
for a in (-1.2,-1.0,-.8):
    for b in (-.5,0,.5):
        q0=np.array([a,0,b,.9,1.2,5.,1.0,-.1,-.8,-.1]); 
        try: s=least_squares(res,q0,method='lm',max_nfev=4000)
        except Exception as e: continue
        if s.x[5]>0 and (best is None or s.cost<best.cost): best=s
q=best.x; print('rms',np.sqrt(2*best.cost/len(obs)/2),np.round(q,3)); print(np.round(res(q).reshape(2,-1),1)); np.save(D+'pais_q.npy',q)
im=np.asarray(Image.open('ref/photos/int/155.jpg').convert('RGB'),np.float32)
S=300; U=np.arange(-1.3,3.2,1/S); Vv=np.arange(4.2,-.7,-1/S); uu,vv=np.meshgrid(U,Vv); x,y=proj(q,uu.ravel(),vv.ravel()); x=x.reshape(uu.shape); y=y.reshape(uu.shape)
out=np.stack([map_coordinates(im[...,c],[y,x],order=1,mode='constant',cval=0) for c in range(3)],-1); print(out.shape); Image.fromarray(out.astype(np.uint8)).save(D+'p4.png'); Image.fromarray(out.astype(np.uint8)).resize((out.shape[1]*3//4,out.shape[0]*3//4)).save(D+'p4.jpg',quality=90)

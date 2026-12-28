import numpy as np
from PIL import Image
from scipy.optimize import least_squares, minimize
from scipy.ndimage import map_coordinates, gaussian_filter
S='out/trace/'
A=np.asarray(Image.open('ref/photos/int/393.jpg').convert('RGB'),dtype=np.float32); X0,Y0,k=1060,330,5.0
P=[]
for i,(x,ys,j0) in enumerate(((62,(118,440,750,1065,1392,1708,2035),0),(305,(30,352,680,1005,1335,1667,2000),0),(562,(268,602,940,1282,1625,1970),1),(845,(172,518,868,1220,1575,1930),1))):
    for n,y in enumerate(ys): P.append((x/k+X0,y/k+Y0,i,j0+n))
P=np.array(P,float)
def proj(h,u,v): d=h[6]*u+h[7]*v+1; return (h[0]*u+h[1]*v+h[2])/d,(h[3]*u+h[4]*v+h[5])/d
f0=lambda h:np.concatenate([proj(h,P[:,2],P[:,3])[0]-P[:,0],proj(h,P[:,2],P[:,3])[1]-P[:,1]])
s=least_squares(f0,np.array([50,0,1072,-18,64,353,0,0.])); h=s.x; print('rms %.2f px'%np.sqrt((s.fun**2).mean()),np.round(h,4))
G=A.mean(-1); L=G-gaussian_filter(G,14); L/=np.sqrt(gaussian_filter(L*L,14))+3
def score(h):
    U,V=np.meshgrid(np.linspace(-.2,3.7,180),np.linspace(-.3,9.5,360)); X,Y=proj(h,U,V); ok=(X>1062)&(X<1277)&(Y>331)&(Y<1000); a=map_coordinates(L,[Y,X],order=1); t=n=0
    for du,dv in ((1,0),(0,1),(1,1),(0,3),(2,0),(3,2)):
        X2,Y2=proj(h,U+du,V+dv); m=ok&(X2>1062)&(X2<1277)&(Y2>331)&(Y2<1000); 
        if m.sum()<500: continue
        b=map_coordinates(L,[Y2[m],X2[m]],order=1); t+=np.corrcoef(a[m],b)[0,1]*m.sum(); n+=m.sum()
    return -t/n
print('match',-score(h)); sc=np.array([1,1,1,1,1,1,.004,.004]); best=h
for r in range(4):
    q=minimize(lambda d:score(best+d*sc),np.zeros(8),method='Powell',options={'maxiter':8,'xtol':.02,'ftol':1e-5}); best=best+q.x*sc; sc=sc*.5; print(r,-q.fun)
np.save(S+'geo_h.npy',best)
H=np.array([[best[0],best[1],best[2]],[best[3],best[4],best[5]],[best[6],best[7],1]])
for f in (1400,1500,1600):
    K=np.array([[f,0,640],[0,f,853.5],[0,0,1]]); R=np.linalg.inv(K)@H; a,b=R[:,0],R[:,1]; c=a@b/(b@b); q=a-c*b; print(f,'column step/period %.3f, offset of the next column pair %.3f periods'%(np.linalg.norm(q)/np.linalg.norm(b),c))

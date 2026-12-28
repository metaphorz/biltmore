import numpy as np
from scipy.optimize import least_squares
S='out/trace/'
P2=np.array([[(589.2,486.9),(670.5,480.4),(754.7,473.1),(843.5,464.2)],[(589.5,542.4),(669.9,537.3),(753.2,532.0),(841.7,525.1)],[(587.7,665.2),(667.5,663.8),(750.2,662.4),(838.5,659.8)],[(587.8,785.6),(666.0,788.0),(747.7,790.3),(835.0,792.7)]])
P3=np.array([[(352.1,525.8),(424.3,492.9),(506.3,452.4),(606.1,400.5)],[(351.0,614.3),(422.9,588.4),(504.8,558.1),(603.75,519.2)],[(344.0,813.6),(417.4,805.8),(501.0,796.0),(599.25,784.1)],[(338.75,1016.9),(411.4,1027.9),(494.1,1038.9),(594.25,1056.2)]])
# one camera each: rotation vector 3, place 3, focal length common; rows b c d in units of the column pitch
def rot(w): 
    t=np.linalg.norm(w)+1e-12; k=w/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def cam(p,f,X): Q=X@rot(p[:3]).T+p[3:6]; return np.stack([f*Q[...,0]/Q[...,2]+640,f*Q[...,1]/Q[...,2]+853.5],-1)
def grid(r): return np.array([[(i,y,0.) for i in range(4)] for y in (0,r[0],r[1],r[2])])
def res(q): r=q[12:15]; f=q[15]; G=grid(r); return np.concatenate([(cam(q[:6],f,G)-P2).ravel(),(cam(q[6:12],f,G)-P3).ravel(),[(f-1500)/60]])
best=None
for a in (-.3,.3,.7,-.7):
    q0=np.array([0,.1,0,-.6,-4,18, .2,a,0,-4,-4,20, .75,2.3,3.8,1500.]); s=least_squares(res,q0,x_scale=np.array([.1]*3+[1]*3+[.1]*3+[1]*3+[.1]*3+[50]),max_nfev=800)
    if best is None or s.cost<best.cost: best=s
q=best.x; e=best.fun[:-1].reshape(2,-1); print('rms',np.sqrt((e**2).mean(1)),'rows',np.round(q[12:15],3),'f %.0f'%q[15]); print('cam 392',np.round(q[:6],3),'cam 393',np.round(q[6:12],3)); np.save(S+'stove_q.npy',q)
def C(p): return -rot(p[:3]).T@p[3:6]
print('eye 392',np.round(C(q[:6]),2),'eye 393',np.round(C(q[6:12]),2))
# where verticals land in 393 (display of the enlarged crop: (x-260)*1.5,(y-120)*1.5)
r=q[12:15]
for X,Z in ((3.0,0),(3.9,0),(4.0,0),(4.1,0),(4.0,.5),(4.5,.5),(4.6,.6),(4.5,1.0),(4.5,1.5)):
    for y in (r[0]/2,r[1]*.9,r[2]): u,v=cam(q[6:12],q[15],np.array([X,y,Z])); print((X,Z,round(y,2)),'->',int((u-260)*1.5),int((v-120)*1.5),end='; ')
    print()

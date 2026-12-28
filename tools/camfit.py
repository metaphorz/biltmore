import numpy as np, json
from scipy.optimize import least_squares
X=lambda p:(p-517)*.1088
Z=lambda p:(p-283)*.1072
# (X,Y,Z, u or None, v or None, weight)
P=[
 (X(462.3),0,Z(499.3),1702,None,1),(X(573.2),0,Z(499.3),2137,None,.5),
 (X(734.9),0,Z(498),2796,None,1),(X(845.5),0,Z(498),3238,None,1),
 (X(568),30.65,Z(145),2111,718,.7),(X(702),30.65,Z(145),2584,718,.7),
 (X(803),29.15,Z(388),3032,702,.7),(X(145),28.6,Z(388),495,717,.7),(X(145),28.7,Z(247),575,757,.7),
 (X(375),26.5,Z(324),1400,806,.7),
 (X(640),25.75,Z(152),None,872,1),(X(300),24.0,Z(294),None,898,1),
 (X(640),-.65,Z(529.6),None,1778,1),(X(300),-.65,Z(529.6),None,1772,.8),
]
def proj(p,A):
    cx,cy,cz,yaw,pitch,roll,f=p
    d=A-np.array([cx,cy,cz])
    # camera looks to -Z (west) ; right = +X (north) when facing west? facing west, north is on the right: yes
    c,s=np.cos(yaw),np.sin(yaw); x=d[:,0]*c+d[:,2]*s; z=-(-d[:,0]*s+d[:,2]*c); y=d[:,1]
    c,s=np.cos(pitch),np.sin(pitch); y2=y*c+z*s; z2=z*c-y*s
    u=x/z2*f; v=-y2/z2*f
    c,s=np.cos(roll),np.sin(roll); return np.stack([1920+u*c-v*s,1280+u*s+v*c],1)
A=np.array([q[:3] for q in P],float)
def res(p):
    uv=proj(p,A); r=[]
    for (q,(u,v)) in zip(P,uv):
        r.append(0 if q[3] is None else (u-q[3])*q[5]); r.append(0 if q[4] is None else (v-q[4])*q[5])
    return np.array(r)
best=None
for z0 in (150,220,300):
    s=least_squares(res,[0,10,z0,0,0,0,35*z0],x_scale=[1,1,10,.01,.01,.01,300],loss='soft_l1',f_scale=3)
    if best is None or s.cost<best.cost: best=s
p=best.x; print('cam',np.round(p,3),'cost',best.cost)
uv=proj(p,A)
for q,(u,v) in zip(P,uv): print(np.round(q[:3],2),q[3],q[4],'->',round(u,1),round(v,1))
json.dump(list(p),open('ref/photos/cam061.json','w'))

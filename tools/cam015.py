# solves the camera of ref/photos/ext/015.jpg (stair tower from below) and measures points on the south bay's plane
import numpy as np, json, sys
from scipy.optimize import least_squares
X=lambda p:(p-517)*.1088
Z=lambda p:(p-283)*.1072
C1=np.array([X(373.8),Z(392.6)]); C2=np.array([X(402),Z(421)]); D=(C2-C1)/np.hypot(*(C2-C1)); N=np.array([-D[1],D[0]])
def d(s,y,off): q=C1+D*s+N*off; return (q[0],y,q[1])
tr=lambda s0,y0,s1,y1:(lambda s:y0+(y1-y0)*(s-s0)/(s1-s0))
w1,w3,w4=tr(.67,6.93,2.91,7.79),tr(.66,11.55,3.04,12.34),tr(.69,15.95,3.09,16.85)
O=-.2
P=[(d(1.545,w1(1.545),O),659.1,1055.9,1),(d(2.365,w1(2.365),O),754.1,1028.0,1),(d(1.545,w3(1.545),O),649.3,665.9,1),(d(2.365,w3(2.365),O),730.7,650.3,1),(d(1.545,w4(1.545),O),644.5,395.2,1),(d(2.365,w4(2.365),O),714.1,385.5,1),
 (d(.67,w1(.67),O),563.9,1082,.7),(d(.66,w3(.66),O),569.3,683.8,.7),(d(.69,w4(.69),O),575.2,404.5,.7),
 ((X(442.6)-.13,12.42,Z(441.6)+.12),1254,768,.6),((X(442.6)-.13,16.47,Z(441.6)+.12),1195.3,518.2,.6),((X(442.6)-.1,19.97,Z(441.6)+.1),1130.6,353.5,.4),((X(442.6)-.35,22.35,Z(441.6)+.35),1112.9,241.8,.3)]
W,H=1280,1920
def proj(p,A):
    cx,cy,cz,yaw,pitch,roll,f=p; q=np.atleast_2d(A)-np.array([cx,cy,cz])
    c,s=np.cos(yaw),np.sin(yaw); x=q[:,0]*c+q[:,2]*s; z=q[:,0]*s-q[:,2]*c; y=q[:,1]   # yaw 0 looks west (-Z), positive turns right (north)
    c,s=np.cos(pitch),np.sin(pitch); y2=y*c-z*s; z2=z*c+y*s
    u=x/z2*f; v=-y2/z2*f; c,s=np.cos(roll),np.sin(roll); return np.stack([W/2+u*c-v*s,H/2+u*s+v*c],1)
A=np.array([q[0] for q in P])
def res(p):
    uv=proj(p,A); r=[]
    for (q,(u,v)) in zip(P,uv): r+= [(u-q[1])*q[3],(v-q[2])*q[3]]
    return np.array(r)
best=None
for cx in (-22,-14,-8):
  for cz in (22,28,36):
    for yaw in (-.5,0,.4):
      try: s=least_squares(res,[cx,1.6,cz,yaw,.7,0,1500],x_scale=[1,1,1,.05,.05,.02,100],loss='soft_l1',f_scale=3)
      except Exception as e: continue
      if best is None or s.cost<best.cost: best=s
p=best.x
if __name__=='__main__':
    print('cam',np.round(p,3),'px',round(p[0]/.1088+517,1),'py',round(p[2]/.1072+283,1),'cost',round(best.cost,1)); uv=proj(p,A)
    for q,(u,v) in zip(P,uv): print(np.round(q[0],2),q[1],q[2],'->',round(u,1),round(v,1))
def ray(u,v):
    cx,cy,cz,yaw,pitch,roll,f=p; a,b=u-W/2,v-H/2; c,s=np.cos(-roll),np.sin(-roll); a,b=a*c-b*s,a*s+b*c; q=np.array([a/f,-b/f,1.])
    c,s=np.cos(pitch),np.sin(pitch); y=q[1]*c+q[2]*s; z=q[2]*c-q[1]*s; x=q[0]; c,s=np.cos(yaw),np.sin(yaw); return np.array([cx,cy,cz]),np.array([x*c+z*s,y,x*s-z*c])
def south(u,v,off=0): # on the plane px 373.8 moved outwards (south) by off -> (metres from c0 (py 357) eastwards, height)
    o,r=ray(u,v); t=(X(373.8)-off-o[0])/r[0]; q=o+r*t; return round((q[2]-Z(357)),2),round(q[1],2)
def diag(u,v,off=0):
    o,r=ray(u,v); a=np.array([o[0],o[2]])-(C1+N*off); b=np.array([r[0],r[2]]); t=-(a@N)/(b@N); q=o+r*t; return round(float((np.array([q[0],q[2]])-C1)@D),2),round(q[1],2)

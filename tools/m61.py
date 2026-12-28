# measure on photo 061: m61.py PY "u v [name]" ...  -> plan px and height y for a pixel (3840 photo) on the plane py = PY (or PX: "x=PX" plane)
import sys, json, numpy as np
cx,cy,cz,yaw,pitch,roll,f=json.load(open('./ref/photos/cam061.json'))
def ray(u,v):
    a,b=u-1920,v-1280; c,s=np.cos(roll),np.sin(roll); u2=a*c+b*s; v2=-a*s+b*c   # undo roll
    x,y2,z2=u2/f,-v2/f,1.0
    c,s=np.cos(pitch),np.sin(pitch); y=y2*c-z2*s; z=y2*s+z2*c
    c,s=np.cos(yaw),np.sin(yaw); return np.array([x*c+z*s,y,x*s-z*c])
if __name__=='__main__':
    pl=sys.argv[1]
    for a in sys.argv[2:]:
        q=a.split(); u,v=float(q[0]),float(q[1]); d=ray(u,v)
        if pl.startswith('x='): X=(float(pl[2:])-517)*.1088; t=(X-cx)/d[0]
        else: Z=(float(pl)-283)*.1072; t=(Z-cz)/d[2]
        P=np.array([cx,cy,cz])+d*t; print(f"{' '.join(q[2:]):14s} px {P[0]/.1088+517:7.1f}  py {P[2]/.1072+283:7.1f}  y {P[1]:6.2f}   X {P[0]:.2f}")

def proj(px,py,y):
    X,Z=(px-517)*.1088,(py-283)*.1072; d=np.array([X-cx,y-cy,Z-cz]); c,s=np.cos(yaw),np.sin(yaw); x=d[0]*c+d[2]*s; z=d[0]*s-d[2]*c; yy=d[1]
    c,s=np.cos(pitch),np.sin(pitch); y2=yy*c+z*s; z2=z*c-yy*s; u=x/z2*f; v=-y2/z2*f; c,s=np.cos(roll),np.sin(roll); return 1920+u*c-v*s,1280+u*s+v*c

# photo pixel (u, v) on the vertical plane through plan points p, q (px, py), moved outwards (left normal of p->q) by off metres: metres along p->q and height
def on(u,v,p,q,off=0):
    a=np.array([(p[0]-517)*.1088,(p[1]-283)*.1072]); b=np.array([(q[0]-517)*.1088,(q[1]-283)*.1072]); L=np.hypot(*(b-a)); t=(b-a)/L; n=np.array([-t[1],t[0]]); a=a+n*off; d=ray(u,v); o=np.array([cx,cz]); k=((a-o)@n)/(np.array([d[0],d[2]])@n); P=o+k*np.array([d[0],d[2]]); return float((P-a)@t),float(cy+d[1]*k),float(L)

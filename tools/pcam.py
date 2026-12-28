# cameras of reference photographs.  fit: pcam.py fit NAME PHOTO W H cx,cy,cz,yaw,f "px py y u v [w]" …  (u or v may be -)   other verbs: proj NAME "px py y"…   on NAME "px=.. u v"|"py=.. u v"|"y=.. u v"…   still NAME OUT.json u0 v0 u1 v1 W [mode spp exp]
# yaw 0 looks at -z (west), +90° looks north … camera axes: right = (cos yaw, 0, sin yaw), forward = (sin yaw cos p, sin p, -cos yaw cos p)
import json,sys,os
import numpy as np
R='./'; D=R+'ref/photos/cams/'
X=lambda p:(np.asarray(p,float)-517)*.1088
Z=lambda p:(np.asarray(p,float)-283)*.1072
def axes(p):
    yaw,pit,rol=p[3:6]; f=np.array([np.sin(yaw)*np.cos(pit),np.sin(pit),-np.cos(yaw)*np.cos(pit)]); r=np.array([np.cos(yaw),0,np.sin(yaw)]); u=np.cross(r,f); c,s=np.cos(rol),np.sin(rol); return r*c+u*s,-r*s+u*c,f
class Cam:
    def __init__(s,name): j=json.load(open(D+name+'.json')); s.p=np.array(j['p']); s.w,s.h=j['w'],j['h']; s.photo=j['photo']
    def pm(s,A): r,u,f=axes(s.p); d=np.atleast_2d(A)-s.p[:3]; z=d@f; return np.stack([s.w/2+d@r/z*s.p[6],s.h/2-d@u/z*s.p[6]],1)
    def proj(s,px,py,y): return s.pm([[X(px),y,Z(py)]])[0]
    def ray(s,u,v): r,q,f=axes(s.p); d=f+r*(u-s.w/2)/s.p[6]-q*(v-s.h/2)/s.p[6]; return s.p[:3],d/np.linalg.norm(d)
    def on(s,k,val,u,v):
        o,d=s.ray(u,v); i={'px':0,'y':1,'py':2}[k]; t=((X(val) if k=='px' else Z(val) if k=='py' else val)-o[i])/d[i]; q=o+d*t; return q[0]/.1088+517,q[2]/.1072+283,q[1]
    def edge(s,a,b,u,v): # point on the vertical plane through the plan points a, b (px): metres from a, height, px, py
        o,d=s.ray(u,v); A=np.array([X(a[0]),Z(a[1])]); B=np.array([X(b[0]),Z(b[1])]); T=(B-A)/np.hypot(*(B-A)); N=np.array([T[1],-T[0]]); t=((A-o[[0,2]])@N)/(d[[0,2]]@N); q=o+d*t; return (q[[0,2]]-A)@T,q[1],q[0]/.1088+517,q[2]/.1072+283
def fit(P,w,h,p0,free=(1,)*7):
    from scipy.optimize import least_squares
    A=np.array([[X(q[0]),q[2],Z(q[1])] for q in P]); p0=np.array(p0,float); fr=np.array(free,bool)
    def full(x): p=p0.copy(); p[fr]=x; return p
    def res(x):
        c=Cam.__new__(Cam); c.p=full(x); c.w,c.h=w,h; uv=c.pm(A); r=[]
        for q,(a,b) in zip(P,uv): k=q[5]; r+= [0 if q[3] is None else (a-q[3])*k,0 if q[4] is None else (b-q[4])*k]
        return np.array(r)
    sc=np.array([3,1,3,.02,.02,.02,max(50,p0[6]*.05)]); s=least_squares(res,p0[fr],x_scale=sc[fr],loss='soft_l1',f_scale=2,max_nfev=4000); return full(s.x),s.cost
if __name__=='__main__':
    os.makedirs(D,exist_ok=True); a=sys.argv
    if a[1]=='fit':
        name,ph,w,h=a[2],a[3],int(a[4]),int(a[5]); g=[float(v) for v in a[6].split(',')]; P=[]
        for t in a[7:]: q=t.split(); P.append([float(q[0]),float(q[1]),float(q[2]),None if q[3]=='-' else float(q[3]),None if q[4]=='-' else float(q[4]),float(q[5]) if len(q)>5 else 1])
        best=None; J=[0] if len(g)>5 else [0]
        for dy in (-.12,0,.12):
            for k in (.6,1,1.6):
                p,c=fit(P,w,h,[g[0],g[1],g[2],np.radians(g[3])+dy,0,0,g[4]*k])
                if p[6]>0 and (best is None or c<best[1]): best=(p,c)
        p,c=best; json.dump(dict(p=[float(v) for v in p],w=w,h=h,photo=ph),open(D+name+'.json','w')); C=Cam(name)
        print('eye px %.1f py %.1f y %.2f  yaw %.2f pitch %.2f roll %.2f  f %.0f  cost %.2f'%(p[0]/.1088+517,p[2]/.1072+283,p[1],*np.degrees(p[3:6]),p[6],c))
        for q in P: u,v=C.proj(*q[:3]); print('  %7.1f %6.1f %6.2f   %s %s -> %7.1f %7.1f   d %s %s'%(*q[:3],q[3],q[4],u,v,'-' if q[3] is None else '%+.1f'%(u-q[3]),'-' if q[4] is None else '%+.1f'%(v-q[4])))
    elif a[1]=='proj':
        C=Cam(a[2]); [print(t,'-> %.1f %.1f'%tuple(C.proj(*map(float,t.split())))) for t in a[3:]]
    elif a[1]=='on':
        C=Cam(a[2])
        for t in a[3:]:
            k,u,v=t.split(); n,val=k.split('='); q=C.on(n,float(val),float(u),float(v)); print('%-28s px %.1f py %.1f y %.2f'%(t,*q))
    elif a[1]=='still': # the photograph's own window u0 v0 u1 v1 as a still camera: exact, because the window is cut out of the same picture plane only when it is centred; otherwise the camera turns to the window's middle
        C=Cam(a[2]); u0,v0,u1,v1=map(float,a[4:8]); W=int(a[8]); mode=int(a[9]) if len(a)>9 else 0; spp=int(a[10]) if len(a)>10 else 24; ex=float(a[11]) if len(a)>11 else .32
        o,d=C.ray((u0+u1)/2,(v0+v1)/2); _,e=C.ray((u0+u1)/2,v0); _,g=C.ray((u0+u1)/2,v1); fov=np.degrees(np.arccos(np.clip(e@g,-1,1))); H=int(round(W*(v1-v0)/(u1-u0)))
        json.dump([dict(name=a[2],eye=list(map(float,o)),look=list(map(float,o+d*20)),fov=float(fov),w=W,h=H,mode=mode,spp=spp,exp=ex)],open(R+a[3],'w')); print('fov %.2f  %dx%d'%(fov,W,H))

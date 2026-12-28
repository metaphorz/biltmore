import numpy as np, math
R='./ref/lidar/'
D=np.load(R+'house.npz'); C=D['c']; P=D['p']
A=math.radians(-16.0)
u=P[:,0]*math.cos(A)+P[:,1]*math.sin(A); v=-P[:,0]*math.sin(A)+P[:,1]*math.cos(A); z=P[:,2]
hi=C==6
def ext(axis,lo,hi_,zmin,name,rng):
    # extent along axis of high points inside a strip
    a,b=(u,v) if axis=='u' else (v,u)
    m=(b>lo)&(b<hi_)&(z>zmin)&(a>rng[0])&(a<rng[1])
    s=np.sort(a[m]); 
    h,e=np.histogram(s,bins=np.arange(rng[0],rng[1],0.1))
    nz=np.where(h>max(2,np.median(h[h>0])*0.15))[0]
    print(name,axis,'extent %.2f .. %.2f'%(e[nz[0]],e[nz[-1]+1]),'n',m.sum())
ext('v',-70,-56,690,'library block N-S',(-56,-25))
ext('u',-46,-38,690,'library block E-W',(-95,-45))
ext('v',-57,-51.5,697,'entrance tower N-S',(-16,8))
ext('u',-7,0,697,'entrance tower/main hall E-W',(-104,-45))
ext('v',-97,-94,694,'south rear tower N-S',(-16,8))
ext('v',-97,-94,694,'north rear tower N-S',(12,34))
ext('v',-57,-52,690,'billiard block N-S',(14,40))
ext('u',21,30,690,'billiard/banquet E-W',(-104,-45))
ext('v',-78,-68,697,'banquet N-S',(14,40))
ext('v',-92,-85,686,'servants wing N-S',(28,56))
ext('v',-45,-41,686,'porte cochere N-S',(36,58))
ext('u',42,50,686,'porte cochere wing E-W',(-70,-30))
# rotation refine using long straight eaves: south eave of library block, front eave
def line(axis,lo,hi_,zmin,rng,side):
    a,b=(u,v) if axis=='u' else (v,u)
    m=(b>lo)&(b<hi_)&(z>zmin)&(a>rng[0])&(a<rng[1])
    xs=[];ys=[]
    for t in np.arange(lo,hi_,0.5):
        k=m&(b>=t)&(b<t+0.5)
        if k.sum()>5: xs.append(t+0.25); ys.append((np.sort(a[k])[2] if side<0 else np.sort(a[k])[-3]))
    p=np.polyfit(xs,ys,1); print(axis,side,'slope deg %.2f'%math.degrees(math.atan(p[0])),'at',np.polyval(p,(lo+hi_)/2))
line('v',-78,-58,692,(-56,-44),-1)
line('v',-78,-58,692,(-56,-30),1)
line('u',21,31,694,(-60,-45),1)
line('u',-48,-38,692,(-60,-45),1)

import numpy as np
D='out/trace/'; exec(open(D+'pais.py').read().split('best=None')[0]); q=np.load(D+'pais_q2.npy'); R=rot(q[:3]); P=.204; n=np.cross(R[:,0],R[:,1]); n=n if n@q[3:6]<0 else -n # up, towards the camera
top=.80; eye=abs(n@q[3:6])*P+top; o0=q[3:6]*P; ex=R[:,0]; ey=R[:,1]
def at(x,y,h): r=np.array([(x-cx)/f,(y-cy)/f,1.]); t=(h-eye)/(r@n); p=r*t; return np.array([(p-o0)@ex,(p-o0)@ey])
def hgt(x,y,xy): # height where the ray passes nearest above the floor point xy
    r=np.array([(x-cx)/f,(y-cy)/f,1.]); w=o0+ex*xy[0]+ey*xy[1]; w=w-n*((w@n)+eye) # foot point on the floor (height 0) in camera coordinates
    A=np.stack([r,-n],1); s=np.linalg.lstsq(A,w,rcond=None)[0]; return s[1]
print('eye',round(eye,3)); fp=at(440,1108,0); print('far post foot',fp.round(3),'top',round(hgt(448,550,fp),3),'shaft top',round(hgt(447,632,fp),3))
for h in (.95,1.0,1.05,1.1): print('near post if top is',h,at(608,985,h).round(3), 'shaft top',round(hgt(604,1185,at(608,985,h)),3), 'mushroom r',)
for name,p in dict(chest_l=(275,835),chest_r=(800,725)).items(): print(name,at(*p,0).round(3))
c=at(275,835,0); print('chest top',round(hgt(262,487,c),3),'mirror post top',round(hgt(258,115,c),3)); c2=at(800,725,0); print('chest r top',round(hgt(815,490,c2),3),'post',round(hgt(765,145,c2),3)); print('night table',[at(1238,615,h).round(3) for h in (.7,.74)])

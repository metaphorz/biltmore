# meas.py name:planeZpy:u:v ... -> plan px and height Y on the plane at that py
import json,sys,numpy as np
from scipy.optimize import fsolve
sys.argv0=sys.argv
exec(open('tools/camfit.py').read().split('def res')[0].split('from scipy')[0]); 
src=open('tools/camfit.py').read(); exec(src[src.index('X=lambda'):src.index('P=[')]); exec(src[src.index('def proj'):src.index('A=np.array')])
p=json.load(open('ref/photos/cam061.json'))
def inv(u,v,py):
    z=Z(py); f=lambda q:(proj(p,np.array([[q[0],q[1],z]]))[0]-np.array([u,v]))
    q=fsolve(f,[0,5]); return q[0]/.1088+517,q[1]
if __name__=='__main__':
    for a in sys.argv[1:]:
        n,py,*uv=a.split(':'); o=[]
        for w in uv:
            u,v=map(float,w.split(',')); x,y=inv(u,v,float(py)); o.append('(px %.1f, Y %.2f)'%(x,y))
        print('%-22s'%n,' '.join(o))

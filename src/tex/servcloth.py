# servcloth.py : red and white checked cotton of the servants' dining table (photographs int 099, 352). One repeat = 8 checks of 11 mm = .088 m, threads woven one by one
from make import *
def t_ging():
    n=64; r=rs(911); hexl=lambda h: np.array([((h>>q)&255)/255 for q in (16,8,0)])**2.2; red,wht=hexl(0xb0262c),hexl(0xf4ece0)
    x=U*n; y=W*n; i,j=np.floor(x).astype(int)%n,np.floor(y).astype(int)%n; over=(i+j)%2==0                      # warp thread on top
    var=1+.10*(r.random(n)-.5),1+.10*(r.random(n)-.5); isred=lambda k:(k//4)%2==0
    cw=np.where(isred(i)[...,None],red,wht)*var[0][i][...,None]; cf=np.where(isred(j)[...,None],red,wht)*var[1][j][...,None]
    rnd=lambda t:np.clip(np.cos((t%1-.5)*math.pi),0,1)**.6; a=rnd(x); b=rnd(y); bow=lambda t:np.sin((t%1)*math.pi)            # a thread is round, and dives under its neighbours
    h=np.where(over,a*(.55+.45*bow(y)),b*(.55+.45*bow(x))); c=np.where(over[...,None],cw,cf)*(.62+.45*h)[...,None]*(1+.05*noise(912,1.6))[...,None]
    save('ging',c,h*1.0,1.2,.85)

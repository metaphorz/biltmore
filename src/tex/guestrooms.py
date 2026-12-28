# guestrooms.py : wallpapers of the south wing taken from photographs of the walls (tools/trace/): the damask of the Damask Room (int 157), which the Claude Room has in blue, and the small olive paper of the Tyrolean Chimney Room (int 393)
from make import *
import os
from scipy.ndimage import distance_transform_edt, gaussian_filter
DATA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data')
fitN=lambda a:np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((N,N),Image.LANCZOS if a.shape[0]<N else Image.BOX),dtype=np.float32)/255
def damask(thick): # the traced pattern: shares of ground, figure and edge line. Tile .98 m wide, .603 m high: two lanes, the second half a repeat lower
    m=np.asarray(Image.open(os.path.join(DATA,'crimdam.png')).convert('L'),dtype=np.float32)/255; P=24; w=np.pad(m,P,mode='wrap'); d=distance_transform_edt(w>.5)[P:-P,P:-P]; s=gaussian_filter(w,.8)[P:-P,P:-P]
    line=s*np.clip((thick-d)/2.0,0,1); g,l=fitN(1-s),fitN(line); return g,np.clip(1-g-l,0,1),l
def t_crimdam(): # Damask Room: figure in satin with a light line along every edge
    g,f,l=damask(5.2); one=np.ones((N,N,3),dtype=np.float32); n1=noise(911,1.6)
    tw=1+.055*np.sin((U*980+W*603)/1.9*TAU/2) if N>=1024 else 1; sat=1+.05*n1+.025*np.sin(W*300*TAU)
    c=one*hexc(0x7b1c2e)*(g*tw)[...,None]+one*hexc(0xad4456)*(f*sat)[...,None]+one*hexc(0xd58a88)*l[...,None]
    save('crimdam',c,np.clip(.55*f+.95*l,0,1),1.0,.62*g+.46*f+.44*l,mean=None); print('crimdam: ground %.2f figure %.2f line %.2f, average %s'%(g.mean(),f.mean(),l.mean(),np.round(c.mean((0,1)),3)))
def t_clwp(): # Claude Room (int 147, 148): the same pattern in two blues, every edge drawn in a cream line
    g,f,l=damask(5.8); one=np.ones((N,N,3),dtype=np.float32); n1=noise(913,1.6); n2=noise(914,1.2)
    c=(one*hexc(0x2c4d5a)*g[...,None]+one*hexc(0x4a6683)*f[...,None])*(1+.05*n1)[...,None]+one*hexc(0xd2cab2)*(l*(1+.06*n2))[...,None]
    save('clwp',c,np.clip(.2*f+.95*l,0,1),1.0,.80*g+.74*f+.70*l,mean=None); print('clwp: average %s'%np.round(c.mean((0,1)),3))
def t_tyrpap(): # tile .457 m wide, .510 m high: six by six repeats
    t=np.asarray(Image.open(os.path.join(DATA,'tyrpap.png')).convert('L'),dtype=np.float32)/255; k=6; B=np.tile(t,(k,k)); q=np.asarray(Image.fromarray((B*255).astype(np.uint8)).resize((N,N),Image.LANCZOS),dtype=np.float32)/255
    q=np.clip((q-.06)/.86,0,1); one=np.ones((N,N,3),dtype=np.float32); n1=noise(917,1.8); c=(one*hexc(0x998f72)*(1-q)[...,None]+one*hexc(0xf0e8d6)*q[...,None])*(1+.025*n1)[...,None]
    save('tyrpap',c,.5*(1-q),.5,.86-.10*(1-q),mean=None); print('tyrpap: light %.2f, average %s'%(q.mean(),np.round(c.mean((0,1)),3)))

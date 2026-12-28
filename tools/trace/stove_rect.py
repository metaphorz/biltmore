import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
exec(open('out/trace/stovefit.py').read().split('# where verticals')[0].split('best=None')[0]); q=np.load(S+'stove_q.npy'); r=q[12:15]; f=q[15]
R=.349; U=300; y0,y1=-.50,4.80; W0=-1.0; ARC=R*np.pi/2; SIDE=1.30-R; L=5+ARC+SIDE
nx=int(L*U); ny=int((y1-y0)*U); s=(np.arange(nx)+.5)/U-1.0; y=(np.arange(ny)+.5)/U+y0
def place(s):
    X=np.where(s<=4,s,np.where(s<=4+ARC,4+R*np.sin(np.clip((s-4)/R,0,np.pi/2)),4+R)); Z=np.where(s<=4,0,np.where(s<=4+ARC,R*(1-np.cos(np.clip((s-4)/R,0,np.pi/2))),R+(s-4-ARC))); return X,Z
X,Z=place(s); XX,YY=np.meshgrid(X,y); ZZ=np.meshgrid(Z,y)[0]; P=np.stack([XX,YY,ZZ],-1)
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); enc=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,None)**(1/2.4)-.055)
if __name__=='__main__':
    for k,n in ((0,392),(1,393)):
        A=lin(np.asarray(Image.open(f'ref/photos/int/{n}.jpg').convert('RGB'),dtype=np.float64)/255); uv=cam(q[6*k:6*k+6],f,P)
        # photo pixels under one texel: blur the photo a little where the texel is larger than a pixel (it never is here)
        I=np.stack([map_coordinates(A[...,c],[uv[...,1]-.5,uv[...,0]-.5],order=3,mode='nearest') for c in range(3)],-1); Image.fromarray((np.clip(enc(np.clip(I,0,1)),0,1)*255).astype(np.uint8)).save(S+f'rect{n}.png'); print(n,I.shape)
    a=Image.open(S+'rect392.png'); b=Image.open(S+'rect393.png'); w,h=a.size; T=Image.new('RGB',(1980,int(2*1980*h/w)+6)); T.paste(a.resize((1980,int(1980*h/w)),Image.LANCZOS),(0,0)); T.paste(b.resize((1980,int(1980*h/w)),Image.LANCZOS),(0,int(1980*h/w)+6)); T.save(S+'z.jpg',quality=88); print(T.size)

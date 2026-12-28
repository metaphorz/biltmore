# scanfit.py : two scans of paintings by Sargent (Hunt, Mrs. Bacon) were far too yellow and strong in colour. Hunt is straightened out of photograph 344 (CC0; white from the cornice beside it), factors for the two colour axes are read from the evenly lit left part; both scans are toned down with them.
from PIL import Image, ImageOps, ImageFilter
import numpy as np
lin=lambda a: np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); srgb=lambda a: np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,None)**(1/2.4)-.055)
import io, subprocess; old=lambda n: Image.open(io.BytesIO(subprocess.check_output(['git','show','559e0f6:src/art/'+n+'.webp']))).convert('RGB') # the scans as they came
a=ImageOps.exif_transpose(Image.open('ref/photos/int/344.jpg')).convert('RGB'); W,H=a.size
x0,y0=int(.12*W),int(.25*H); k=(int(.36*W)-x0)/376; q=[(62,172),(297,92),(290,805),(48,770)]; q=[(x0+x*k,y0+y*(int(.68*H)-y0)/900) for x,y in q]
h=old('sargent_hunt'); w2,h2=364,544; hs=h.resize((w2,h2),Image.LANCZOS)
A=[];B=[]
for (x,y),(u,v) in zip([(0,0),(w2,0),(w2,h2),(0,h2)],q): A+= [[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]; B+=[u,v]
c=np.linalg.solve(np.array(A,float),np.array(B,float)); r=a.transform((w2,h2),Image.PERSPECTIVE,tuple(c),Image.BICUBIC)
wp=lin(np.array([215,196,167])/255); P=lin(np.asarray(r.filter(ImageFilter.GaussianBlur(4)),float)/255)/wp*.80; Q=lin(np.asarray(hs.filter(ImageFilter.GaussianBlur(4)),float)/255)
m=np.zeros((h2,w2),bool); m[int(.42*h2):int(.97*h2),int(.05*w2):int(.95*w2)]=1; p=P[m]; s=Q[m]
def lab(im):
    z=lin(np.asarray(im,float)/255) if isinstance(im,Image.Image) else im; X=z@np.array([[.4124,.2126,.0193],[.3576,.7152,.1192],[.1805,.0722,.9505]]); X=X/np.array([.9505,1,1.089]); f=np.where(X>.008856,np.cbrt(X),7.787*X+16/116); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def unlab(L):
    fy=(L[...,0]+16)/116; f=np.stack([fy+L[...,1]/500,fy,fy-L[...,2]/200],-1); X=np.where(f>.2069,f**3,(f-16/116)/7.787)*np.array([.9505,1,1.089]); z=X@np.array([[3.2406,-.9689,.0557],[-1.5372,1.8758,-.2040],[-.4986,.0415,1.0570]]); return Image.fromarray((np.clip(srgb(np.clip(z,0,1)),0,1)*255+.5).astype(np.uint8))
m=np.zeros((h2,w2),bool); m[int(.44*h2):int(.80*h2),int(.05*w2):int(.62*w2)]=1; p=lab(np.clip(P,0,1))[m]; s=lab(np.clip(Q,0,1))[m]
for i,n in enumerate('Lab'):
    g=np.ones(len(s),bool)
    for _ in range(5):
        k=np.polyfit(s[g,i],p[g,i],1); e=np.abs(np.polyval(k,s[:,i])-p[:,i]); g=e<np.percentile(e,80)
    print(n,'factor %.2f shift %.1f'%tuple(k),'mean scan %.1f photo %.1f'%(s[:,i].mean(),p[:,i].mean()))
def soft(im,ka=.72,ca=2.2,kb=.50,cb=1.5,kl=.96,top=100):
    L=lab(im); l=L[...,0]*kl; l=np.where(l>top-14,top-14+(l-top+14)*.45,l); return unlab(np.stack([l,L[...,1]*ka+ca*np.clip(l/40,0,1),L[...,2]*kb+cb*np.clip(l/40,0,1)],-1))
soft(h,kb=.55).save('src/art/sargent_hunt.webp',quality=93,method=6); soft(old('sargent_bacon'),kb=.52,top=84,kl=.92).save('src/art/sargent_bacon.webp',quality=93,method=6)

# art_index.py : src/art/index.json = name -> file, size in pixels, mean colour (linear)
import glob,json,os
import numpy as np
from PIL import Image
D={}
for f in sorted(glob.glob('src/art/*.webp')):
    im=Image.open(f); a=np.asarray(im.convert('RGB').resize((48,48),Image.BOX),np.float32)/255; a=np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
    D[os.path.basename(f)[:-5]]=dict(f=os.path.basename(f),w=im.width,h=im.height,avg=[round(float(x),4) for x in a.mean((0,1))])
json.dump(D,open('src/art/index.json','w'),separators=(',',':')); print(len(D),'pictures',round(sum(os.path.getsize(f) for f in glob.glob('src/art/*.webp'))/1e6,1),'MB')

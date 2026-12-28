# art_add.py NAME… : enters or refreshes single pictures of src/art in index.json (size and mean colour), leaves all others alone
import json,sys
import numpy as np
from PIL import Image
P='src/art/index.json'; D=json.load(open(P))
for n in sys.argv[1:]:
    im=Image.open(f'src/art/{n}.webp'); a=np.asarray(im.convert('RGB').resize((48,48),Image.BOX),np.float32)/255; a=np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4); D[n]=dict(f=f'{n}.webp',w=im.width,h=im.height,avg=[round(float(x),4) for x in a.mean((0,1))]); print(n,D[n])
json.dump(D,open(P,'w'),separators=(',',':'))

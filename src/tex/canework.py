# canework.py : see-through chair cane as a picture with holes (after int 287), 8 x 8 cells of 13 mm, repeats in both directions -> src/art/canework.webp ; then tools/art_add.py canework
import numpy as np
from PIL import Image
N, C, A = 512, 8, 3; M = N*A; r = np.random.default_rng(5); y, x = np.mgrid[0:M, 0:M].astype(np.float32)*C/M
rgb = np.zeros((M, M, 3), np.float32); al = np.zeros((M, M), np.float32); base = np.array([.760, .580, .355], np.float32)
def lay(s, t, w, off, per, dark=1.0): # strands along t, across s, one in every cell at s = off
    k = np.floor(s-off+.5); d = np.abs(s-off-k)/w; i = (k.astype(int) % per); tone = r.uniform(.84, 1.10, per)[i]; warm = r.uniform(-.05, .05, per)[i]; on = d < 1
    f = (.60+.40*np.sqrt(np.clip(1-d*d, 0, 1)))*tone*dark*(1+.05*np.sin(t*7.1+i*2.3)+.035*np.sin(t*23+i)); c = base*(1+np.stack([warm, 0*warm, -1.6*warm], -1))*f[..., None]
    # soft shadow of the strand on what lies under it
    e = np.clip((1.75-d)/.75, 0, 1)*(~on); rgb[:] = rgb*(1-.45*e[..., None]); rgb[on] = c[on]; al[on] = 1
for o in (-.088, .088): lay(x, y, .070, o, 8, .90)
for o in (-.088, .088): lay(y, x, .070, o, 8, .97)
q = 1/np.sqrt(2)
lay(x+y, x-y, .075/q, .5, 8, 1.0); lay(x-y, x+y, .075/q, .5, 8, 1.05)
g = rgb.reshape(N, A, N, A, 3).sum((1, 3)); a = al.reshape(N, A, N, A).mean((1, 3)); c = g/np.maximum(a*A*A, 1e-3)[..., None]; c[a < .02] = base*.55
im = np.concatenate([np.clip(c*255, 0, 255), (a*255)[..., None]], -1).astype(np.uint8); Image.fromarray(im, 'RGBA').save('src/art/canework.webp', lossless=True, exact=True); print('open', round(float((a < .5).mean()), 3))

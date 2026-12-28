# flame.py : flame-figured mahogany veneers for the bed of the Claude Room after int 145 -> src/art/flame_in.webp (inner field: a dark plume lying across, the grain leaving it in long flat arcs, two halves mirrored on the upright middle line)
# and flame_out.webp (one frame strip of 1.5 m: upright grain that fans out a little between dark plumes standing upright). The furniture of the Damask Room uses flame_in too.
# usage: flame.py ; then tools/art_add.py flame_in flame_out
import sys, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
def nz(seed, n=512): return gaussian_filter(np.random.default_rng(seed).normal(0, 1, (n, n)), .8, mode='wrap')/.38
def at(g, x, y): return map_coordinates(g, [np.mod(y, g.shape[0]), np.mod(x, g.shape[1])], order=1, mode='grid-wrap')
def soft(g, x, y, o=4): return sum(at(g, x*2**i+17*i, y*2**i+31*i)*.55**i for i in range(o))/1.7
lin = lambda c: (np.asarray(c, np.float32)/255)**2.2
def paint(grain, plume, silk, light, dark): # colours in linear light: light wood, dark plume, the fine grain as thin darker pores
    k = np.clip(.62+.30*silk-.20*grain, 0, 1.25)[..., None]; c = lin(dark)+(lin(light)-lin(dark))*k; return c*(1-.70*np.clip(plume, 0, 1)[..., None]*np.array([.92, 1.0, 1.02], np.float32))
def grainof(s, y, G, px): # s = place across the grain in metres, y = along it: broad bands, narrow bands and pores
    return .55*at(G[0], s*95, y*2.2)+.45*at(G[1], s*260, y*3.5)+.42*at(G[2], s*720, y*9)+.22*at(G[3], s*1500, y*30)
def save(c, name): Image.fromarray((np.clip(c, 0, 1)**(1/2.2)*255).astype(np.uint8)).save(name, quality=90)
# ---- frame strip: x 0..1.5 m, y 0..0.5 m (v = 0 below)
W, H, L = 1536, 512, 1.5; y, x = np.mgrid[0:H, 0:W].astype(np.float32); x = x/W*L; y = (H-1-y)/W*L; G = [nz(100+i) for i in range(6)]
C = [.185, .735, 1.27]; wob = .016*soft(G[4], x*0+3.3, y*7)+.007*soft(G[5], x*0+8.1, y*30); s = x.copy(); plume = np.zeros_like(x); cover = np.zeros_like(x)
for i, c in enumerate(C):
    d = x-c-wob*(1+.4*i)-.05*(y-.2)*(-1)**i; a = np.abs(d); s = s-np.sign(d)*.55*(y-.1)*np.exp(-(a/.16))*np.tanh(a/.012)*.34 # the grain leaves the plume upwards and outwards
    tongue = .5*soft(G[1], (x-np.sign(d)*(y*.5))*120+i*40, y*9, 3)+.5*soft(G[2], x*30, y*22, 3); w = (.019+.006*np.sin(y*9+i*2))*(1+.55*np.clip(tongue, -1.2, 1.8)); plume = np.maximum(plume, np.exp(-(a/w)**1.7)*(.80+.25*soft(G[3], x*22, y*14, 2))); plume = np.maximum(plume, .30*np.exp(-(a/(w*2.6))**1.3))
s = s+.004*soft(G[4], x*6, y*5); silk = .55*soft(G[5], s*13, y*2.0, 3)+.30*np.sin(s*46+soft(G[3], x*3, y*3)*1.2)
save(paint(grainof(s, y, G, W/L), plume, silk, (139, 58, 41), (74, 26, 23)), 'src/art/flame_out.webp')
# ---- inner field 1.25 x .62 m, left half drawn and mirrored
W2, H2, L2 = 768, 768, .625; y, x = np.mgrid[0:H2, 0:W2].astype(np.float32); x = x/W2*L2; y = (H2/2-y)/H2*.62; G = [nz(200+i) for i in range(6)] # x = 0 at the left edge, .625 in the middle; y up from the plume
u = L2-x; y0 = .012+.030*np.sin(u*6.5)*(u/L2)+.010*soft(G[4], x*7, x*0+2.2, 2)+.003*soft(G[5], x*40, x*0+1.1, 2); d = y-y0; a = np.abs(d)
s = a-.135*(1-np.exp(-a/.19))*(np.sqrt((1-u/L2)**2+.03)-.17)+.010*soft(G[4], x*3, y*3, 1)*(1-np.exp(-a/.05)) # above and below the plume the grain runs in long arcs, farthest from it in the middle; s grows with a everywhere, so no closed rings
tongue = .50*soft(G[1], x*30, d*24, 3)+.70*soft(G[2], x*110-np.sign(d)*a*90, d*16, 3); w = (.024+.012*np.clip(soft(G[3], x*9, x*0+5, 2), -.8, 1.4))*(1+.60*np.clip(tongue, -1.2, 1.9)); plume = np.maximum(np.exp(-(a/w)**1.6)*(.78+.30*soft(G[5], x*20, y*30, 2)), .24*np.exp(-(a/(w*3))**1.2))
silk = .50*soft(G[5], s*11, u*3, 3)+.28*np.sin(s*38+soft(G[3], x*3, y*3)*1.4); c = paint(grainof(s, u, G, W2/L2), plume, silk*.8, (118, 53, 45), (66, 26, 25)); c = np.concatenate([c, c[:, ::-1]], 1); save(c, 'src/art/flame_in.webp')

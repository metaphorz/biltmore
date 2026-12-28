# crisp.py : enlarges a painting or tapestry for the film without the blur (and the halos) of plain enlarging: every point close to an edge takes its colour from a little farther away from it, once and only at strong contours (more of it breaks faces and folds into patches), and gets a trace of thread grain
import numpy as np
from PIL import Image
from scipy import ndimage as nd
def crisp(im, s, k=1.0, grain=.012, seed=5):
    A = im.convert('RGBA'); w, h = round(A.size[0] * s), round(A.size[1] * s); a = np.asarray(A.resize((w, h), Image.LANCZOS)).astype(np.float32); c = a[..., :3]
    for n in range(1):
        l = nd.gaussian_filter(c @ np.float32([.3, .59, .11]), .42 * s); g = np.hypot(nd.sobel(l, 0), nd.sobel(l, 1)) / 8; e = nd.gaussian_filter(g, 1.1 * s) * s; e = np.clip((e - 4) / 12, 0, 1); e = e * e * (3 - 2 * e); g = nd.gaussian_filter(np.minimum(g, 14 / s), .45 * s); d = nd.gaussian_filter(g, 4 * s) + 1.6 / s; dy, dx = nd.sobel(g, 0) / 8, nd.sobel(g, 1) / 8 # slope of the edge strength, measured against its neighbourhood; e = 0 where there is only a soft change of tone
        f = k * 1.1 * s * s * e / d; dy, dx = dy * f, dx * f; m = np.hypot(dy, dx); q = np.minimum(1, .42 * s / np.maximum(m, 1e-6)) * .8; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); c = np.stack([nd.map_coordinates(c[..., i], [yy - dy * q, xx - dx * q], order=1, mode='nearest') for i in range(3)], -1)
    r = np.random.RandomState(seed); c = c * (1 + grain * nd.gaussian_filter(r.normal(0, 1, (h, w)).astype(np.float32), (.5, .9))[..., None] * 1.8); a[..., :3] = c; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
if __name__ == '__main__':
    import sys, time
    t = time.time(); im = Image.open(sys.argv[1]); s = float(sys.argv[3]); o = crisp(im, s); o.convert('RGB').save(sys.argv[2], quality=95); print(im.size, '->', o.size, f'{time.time() - t:.1f} s')

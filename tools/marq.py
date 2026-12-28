# marq.py : front of the inlaid cabinet under the porcelain shelves of the Music Room (after photograph int 313): banded rail, drop front with three towers in several woods, two drawers. My own drawing; writes src/art/marq_music.webp
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); W, H, K = 768, 832, 3; rng = np.random.default_rng(5)
WOOD = {'satin': (200, 146, 74), 'tan': (214, 170, 104), 'brown': (124, 70, 36), 'dark': (74, 40, 24), 'mid': (160, 100, 50), 'pale': (228, 194, 136), 'red': (142, 66, 40), 'green': (112, 98, 50)}
def grain(ang, sx, sy, amp, seed):
    r = np.random.default_rng(seed); n = gaussian_filter(r.standard_normal((H, W)), (sy, sx) if ang == 0 else (sx, sy)); n /= n.std() + 1e-9; m = gaussian_filter(r.standard_normal((H, W)), (18, 60) if ang == 0 else (60, 18)); m /= m.std(); return amp * (n * .6 + m * .55)
G = {k: grain(k % 2, 26, .8, 1, 11 + k) for k in range(6)}; ids = Image.new('L', (W * K, H * K), 0); d = ImageDraw.Draw(ids); PAL = []
def col(name, g=0, k=1.0): PAL.append((np.array(WOOD[name]) * k, g)); return len(PAL) - 1
P = lambda L: [(x * K, y * K) for x, y in L]
def poly(L, c): d.polygon(P(L), fill=c)
def rect(x0, y0, x1, y1, c): d.rectangle([x0 * K, y0 * K, x1 * K - 1, y1 * K - 1], fill=c)
sat, tan, bro, dar, mid, pal, red, gre = [col(n, i % 4) for i, n in enumerate(WOOD)]; satv = col('satin', 1, .96); band = [col('brown', 1), col('tan', 0), col('red', 3), col('pale', 2)]
rect(0, 0, W, H, tan)
def frame(x0, y0, x1, y1, cs, ws):
    for c, w in zip(cs, ws): rect(x0, y0, x1, y1, c); x0 += w; y0 += w; x1 -= w; y1 -= w
    return x0, y0, x1, y1
# rail of blocks
frame(8, 8, W - 8, 74, [dar, pal, dar], [3, 4, 2]); x = 17; i = 0
while x < W - 17: w = [30, 18, 26, 14][i % 4]; rect(x, 17, min(W - 17, x + w), 65, band[[0, 1, 2, 1][i % 4]]); x += w; i += 1
# drop front
def front():
    x0, y0, x1, y1 = frame(8, 84, W - 8, 578, [dar, pal, bro, pal, dar], [3, 5, 26, 3, 3])
    for t in np.arange(y0 + 6, y1 - 12, 34):
        for a, b in ((16, 42), (W - 42, W - 16)): rect(a, t, b, t + 12, band[1])
    for t in np.arange(x0 + 6, x1 - 8, 34):
        for a in (92, 544): rect(t, a, t + 12, a + 26, band[1])
    return x0, y0, x1, y1
x0, y0, x1, y1 = front()
rect(x0, y0, x1, y1, satv); hz = y0 + (y1 - y0) * .66; rect(x0, hz, x1, y1, tan); cx = W / 2
for q in np.linspace(-2.6, 2.6, 23): d.line(P([(cx + q * 60, hz), (cx + q * 330, y1)]), fill=mid, width=2 * K)
for q in (.06, .17, .34, .60): d.line(P([(x0, hz + (y1 - hz) * q), (x1, hz + (y1 - hz) * q)]), fill=mid, width=2 * K)
rect(x0, y1 - 0, x1, y1 + 3, dar)
def tower(cx, w, base, tiers, k=1):
    y = base
    for j, (h, ww) in enumerate(tiers):
        a = w * ww / 2; rect(cx - a, y - h, cx + a, y, pal if (j + k) % 2 else tan); poly([(cx + a * .30, y - h), (cx + a, y - h), (cx + a, y), (cx + a * .30, y)], mid); rect(cx - a - 5, y - h - 7, cx + a + 5, y - h, bro); rect(cx - a - 3, y - 5, cx + a + 3, y, dar); n = max(1, int(ww * w // 26)); s = 2 * a / n
        for i in range(n):
            u = cx - a + s * (i + .5); b = min(8, s * .30); t = y - h * .72; rect(u - b, t, u + b, y - 7, dar); d.pieslice([(u - b) * K, (t - b) * K, (u + b) * K, (t + b) * K], 180, 360, fill=dar)
        y -= h + 7
    a = w * tiers[-1][1] / 2; d.pieslice([(cx - a) * K, (y - a * 1.15) * K, (cx + a) * K, (y + a * 1.15) * K], 180, 360, fill=red); d.pieslice([(cx - a * .2) * K, (y - a * 1.15) * K, (cx + a) * K, (y + a * 1.15) * K], 270, 360, fill=bro); rect(cx - a * .22, y - a * 1.15 - 16, cx + a * .22, y - a * 1.10, tan); poly([(cx - a * .3, y - a * 1.15 - 15), (cx + a * .3, y - a * 1.15 - 15), (cx, y - a * 1.15 - 36)], dar)
def tree(x, y, h, w):
    rect(x - 3, y - h * .4, x + 3, y, dar)
    for j in range(7): a = rng.uniform(-1, 1) * w * .45; b = y - h * (.45 + .5 * rng.random()); r = w * (.22 + .16 * rng.random()); d.ellipse([(x + a - r) * K, (b - r * .8) * K, (x + a + r) * K, (b + r * .8) * K], fill=gre if j % 3 else bro)
def house(xa, xb, base, h, roof):
    rect(xa, base - h, xb, base, tan); rect(xa + (xb - xa) * .62, base - h, xb, base, mid); poly([(xa - 7, base - h), (xb + 7, base - h), (xb - 16, base - h - roof), (xa + 16, base - h - roof)], red); n = max(2, int((xb - xa) // 24)); s = (xb - xa) / n
    for i in range(n):
        u = xa + s * (i + .5); rect(u - 5, base - h * .78, u + 5, base - h * .48, dar); rect(u - 6, base - h * .34, u + 6, base, dar)
house(x0 + 18, x0 + 150, hz + 8, 84, 30); house(x1 - 168, x1 - 22, hz + 8, 96, 34); tower(x0 + 118, 74, hz + 12, [(70, 1), (52, .8), (40, .58)]); tower(x1 - 120, 82, hz + 12, [(76, 1), (48, .78), (44, .56)], 0); tower(cx, 128, hz + 22, [(74, 1), (50, .80), (40, .58), (26, .40)]); tree(x0 + 40, hz + 16, 120, 60); tree(x1 - 34, hz + 18, 132, 64); tree(cx - 104, hz + 10, 70, 44); tree(cx + 102, hz + 10, 76, 44)
for u in (-150, 148): poly([(cx + u - 8, hz + 66), (cx + u + 8, hz + 66), (cx + u + 5, hz + 34), (cx + u - 5, hz + 34)], dar); d.ellipse([(cx + u - 5) * K, (hz + 23) * K, (cx + u + 5) * K, (hz + 34) * K], fill=pal)
SC = ids.crop((x0 * K, y0 * K, x1 * K, y1 * K)); front(); ids.paste(SC, (x0 * K, y0 * K))
# drawers
for a, b in ((588, 700), (710, 822)):
    q = frame(8, a, W - 8, b, [dar, pal, bro, pal, satv], [3, 4, 13, 3, 1]); m = (a + b) / 2
    for u in (W * .27, W * .73, W * .5): poly([(u - 46, m), (u, m - 22), (u + 46, m), (u, m + 22)], bro); poly([(u - 34, m), (u, m - 15), (u + 34, m), (u, m + 15)], pal); d.ellipse([(u - 8) * K, (m - 8) * K, (u + 8) * K, (m + 8) * K], fill=dar)
rect(0, 84, 8, 580, tan); rect(W - 8, 84, W, 580, tan); I = np.asarray(ids); C = np.zeros((H * K, W * K, 3), np.float32); g = np.stack([np.asarray(Image.fromarray(G[k].astype(np.float32)).resize((W * K, H * K), Image.BILINEAR)) for k in range(4)])
for i, (c, k) in enumerate(PAL): m = I == i; C[m] = c + (g[k][m] * 9)[:, None] * np.array([1, .86, .62])
e = np.zeros(I.shape, bool); e[1:] |= I[1:] != I[:-1]; e[:, 1:] |= I[:, 1:] != I[:, :-1]; C[e] *= .55; o = np.asarray(Image.fromarray(np.clip(C, 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)).astype(np.float32)
s = gaussian_filter(rng.standard_normal((H, W)), 40); o *= (1 + .05 * s / s.std())[..., None]; Image.fromarray(np.clip(o * .92, 0, 255).astype(np.uint8)).save('src/art/marq_music.webp', quality=88, method=6); print('src/art/marq_music.webp', W, H, os.path.getsize('src/art/marq_music.webp') // 1024, 'KB')

# sheet.py DIR FPS COLS ROWS : contact sheets of the pictures in DIR, each with its second
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
d, fps, C, R = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); F = sorted(glob.glob(d + '/*_[0-9][0-9][0-9][0-9][0-9].jpg')); f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 22)
for o in glob.glob(d + '/sheet*.jpg'): os.remove(o)
for k in range(0, len(F), C * R):
    P = F[k:k + C * R]; w, h = Image.open(P[0]).size; S = Image.new('RGB', (w * C, h * ((len(P) + C - 1) // C)))
    for i, p in enumerate(P):
        im = Image.open(p); g = ImageDraw.Draw(im); t = int(p[-9:-4]) / fps; g.text((8, 4), f'{t:.1f}', fill=(255, 230, 90), font=f, stroke_width=2, stroke_fill=(0, 0, 0)); S.paste(im, (i % C * w, i // C * h))
    n = f'{d}/sheet{k // (C * R)}.jpg'; S.save(n, quality=88); print(n, S.size)

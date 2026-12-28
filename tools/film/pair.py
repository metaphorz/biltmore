# pair.py OUT.jpg W H  A/name.jpg,B/name.jpg,x,y ... : full-size crops side by side
import sys
from PIL import Image
o, w, h = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); R = [a.split(',') for a in sys.argv[4:]]; n = max(len(r) - 2 for r in R)
S = Image.new('RGB', (n * (w + 6) - 6, len(R) * (h + 6)))
for i, r in enumerate(R):
    x, y = int(r[-2]), int(r[-1])
    for k, f in enumerate(r[:-2]): S.paste(Image.open(f).convert('RGB').crop((x, y, x + w, y + h)), (k * (w + 6), i * (h + 6)))
S.save(o, quality=93)

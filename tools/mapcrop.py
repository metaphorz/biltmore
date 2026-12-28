# mapcrop.py OUTDIR LEVEL px0 py0 px1 py1 zoom out.jpg : piece of a reach map, labelled in plan px
import sys
from PIL import Image, ImageDraw
d, l, x0, y0, x1, y1, z, o = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:8]), sys.argv[8]
im = Image.open(f'{d}/reach/{l}.ppm'); k = 1.4; q = im.crop([int((x0 - 20) * k), int((y0 - 20) * k), int((x1 - 20) * k), int((y1 - 20) * k)]); q = q.resize((int((x1 - x0) * z), int((y1 - y0) * z)), 0); g = ImageDraw.Draw(q)
for x in range(int(x0 // 20 + 1) * 20, int(x1), 20): g.line([((x - x0) * z, 0), ((x - x0) * z, q.height)], fill=(70, 70, 40)); g.text(((x - x0) * z + 2, 1), str(x), fill=(255, 230, 120))
for y in range(int(y0 // 20 + 1) * 20, int(y1), 20): g.line([(0, (y - y0) * z), (q.width, (y - y0) * z)], fill=(40, 60, 70)); g.text((1, (y - y0) * z + 1), str(y), fill=(130, 220, 255))
q.save(o, quality=88); print(q.size)

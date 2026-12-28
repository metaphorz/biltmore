# grid.py JOB.json : metre lines and numbers over the maps
import json, sys
from PIL import Image, ImageDraw, ImageFont
j = json.load(open(sys.argv[1])); F = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 15)
for m in j['plans']:
    p = j['out'] + '/' + m['name'] + '.png'; im = Image.open(p).convert('RGB'); d = ImageDraw.Draw(im); k = m.get('ppm', 40)
    for x in range(int(-(-m['x0'] // 1)), int(m['x1']) + 1): X = (x - m['x0']) * k; d.line([(X, 0), (X, im.height)], fill=(0, 90, 200) if x % 5 == 0 else (150, 180, 215), width=2 if x % 5 == 0 else 1); [d.text((X + 2, y), str(x), fill=(0, 40, 160), font=F) for y in (1, im.height // 2, im.height - 17)] if x % 2 == 0 else 0
    for z in range(int(-(-m['z0'] // 1)), int(m['z1']) + 1): Y = (z - m['z0']) * k; d.line([(0, Y), (im.width, Y)], fill=(0, 90, 200) if z % 5 == 0 else (150, 180, 215), width=2 if z % 5 == 0 else 1); [d.text((x, Y + 1), str(z), fill=(160, 0, 60), font=F) for x in (1, im.width // 2, im.width - 26)] if z % 2 == 0 else 0
    im.save(p)

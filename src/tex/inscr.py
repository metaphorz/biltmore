# inscr.py : letters cut into stone (a dark recess with a light lower edge) for the Banquet Hall: src/art/txt_<name>.webp and the entries in index.json
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
R = os.path.dirname(os.path.abspath(__file__)) + '/../art/'
def inscr(name, text, h=160, size=132, gap=.16):
    f = ImageFont.truetype('/System/Library/Fonts/Optima.ttc', size * 3); w = int(sum(f.getlength(c) + gap * size * 3 for c in text) + size * 3 * .4); W, H = w, h * 3
    m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); x = size * 3 * .28
    for c in text: d.text((x, H / 2), c, font=f, fill=255, anchor='lm'); x += f.getlength(c) + gap * size * 3
    m = m.resize((W // 3, h), Image.LANCZOS); lit = ImageChops.subtract(ImageChops.offset(m, 3, 4), m); a = ImageChops.lighter(m, lit); M = np.asarray(m, float)[..., None] / 255
    rgb = np.array([104, 90, 66]) * M + np.array([238, 226, 202]) * (1 - M); im = Image.fromarray(np.dstack([rgb, np.asarray(a, float)]).astype('uint8'), 'RGBA'); im.save(R + f'txt_{name}.webp', quality=90)
    I = json.load(open(R + 'index.json')); I['txt_' + name] = {'f': f'txt_{name}.webp', 'w': im.width, 'h': im.height, 'avg': [.55, .47, .35]}; json.dump(I, open(R + 'index.json', 'w'), separators=(',', ':')); print(name, im.size)
inscr('gounod', 'GOUNOD'); inscr('wagner', 'WAGNER')

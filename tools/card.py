# card.py : the picture shown with a shared link (src/site/card.jpg) and the icon (src/site/icon.png, icon32.png). Both drawn from the model's own front view and by code.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
SER = '/System/Library/Fonts/Supplemental/Iowan Old Style.ttc'
im = Image.open('src/view/front.webp').convert('RGB'); W, H = 1200, 630
k = 1.06 * W / im.width; b = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); x = (b.width - W) // 2; im = b.crop((x, 14, x + W, 14 + H))
sh = Image.new('L', (1, H)); [sh.putpixel((0, y), int(232 * max(0, min(1, (y - 270) / 250)) ** 1.1)) for y in range(H)]; im = Image.composite(Image.new('RGB', (W, H), (18, 13, 9)), im, sh.resize((W, H)))
d = ImageDraw.Draw(im); f = lambda s, i=0: ImageFont.truetype(SER, s, index=i)
d.text((56, 440), 'Biltmore House', font=f(92, 0), fill=(239, 231, 214)); d.text((60, 552), 'An unofficial model you can walk through', font=f(36, 0), fill=(214, 202, 178))
im.save('src/site/card.jpg', quality=88, optimize=True)
# icon: the entrance tower
S = 1024; ic = Image.new('RGB', (S, S), (23, 18, 13)); d = ImageDraw.Draw(ic); st, sd, ro, co, li = (222, 208, 180), (188, 171, 140), (86, 104, 122), (143, 196, 174), (255, 196, 112)
d.polygon([(512, 92), (300, 470), (724, 470)], fill=ro); d.polygon([(512, 92), (300, 470), (338, 470), (512, 150), (686, 470), (724, 470)], fill=co); d.rectangle((452, 84, 572, 118), fill=co); d.rectangle((464, 44, 480, 90), fill=co); d.rectangle((544, 44, 560, 90), fill=co)
d.rectangle((272, 470, 752, 520), fill=sd); d.rectangle((300, 520, 724, 944), fill=st); d.rectangle((240, 944, 784, 984), fill=sd)
d.polygon([(512, 262), (424, 420), (424, 470), (600, 470), (600, 420)], fill=st); d.rectangle((470, 392, 554, 470), fill=(40, 30, 22))
for x0 in (396, 532): d.rounded_rectangle((x0, 562, x0 + 96, 668), 26, fill=(40, 30, 22))
d.pieslice((392, 716, 632, 956), 180, 360, fill=(40, 30, 22)); d.rectangle((392, 836, 632, 944), fill=(40, 30, 22)); d.pieslice((440, 764, 584, 908), 180, 360, fill=li); d.rectangle((440, 836, 584, 944), fill=li)
ic.resize((180, 180), Image.LANCZOS).save('src/site/icon.png', optimize=True); ic.resize((32, 32), Image.LANCZOS).save('src/site/icon32.png', optimize=True); ic.resize((360, 360), Image.LANCZOS).save(sys.argv[1] if len(sys.argv) > 1 else 'out/icon_big.png')

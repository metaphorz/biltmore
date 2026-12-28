"""quads.py OUT PIC… : four full-HD pictures to a sheet, for looking closely"""
import sys
from PIL import Image, ImageDraw, ImageFont
o, F = sys.argv[1], sys.argv[2:]; f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 34)
for k in range(0, len(F), 4):
    S = Image.new('RGB', (3840, 2160 if len(F[k:]) > 2 else 1080))
    for i, p in enumerate(F[k:k + 4]):
        im = Image.open(p).convert('RGB').resize((1920, 1080), Image.LANCZOS); ImageDraw.Draw(im).text((14, 8), p.split('/')[-1].rsplit('.', 1)[0], fill=(255, 230, 90), font=f, stroke_width=3, stroke_fill=(0, 0, 0)); S.paste(im, (i % 2 * 1920, i // 2 * 1080))
    n = f'{o}{k // 4:02d}.jpg'; S.save(n, quality=88); print(n)

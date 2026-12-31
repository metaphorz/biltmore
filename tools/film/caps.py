# caps.py : draws the title, the names of the rooms and the closing credits as transparent pictures for a 3840 x 2160 film (out/film/caps/*.png, caps.json says where and when). A test sheet: caps.py -t PICTURE
import json, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 3840, 2160; F = '/System/Library/Fonts/Supplemental/Cochin.ttc'; O = os.environ.get('FILMOUT', 'out/film'); D = O + '/caps/'; os.makedirs(D, exist_ok=True); T = json.load(open(O + '/timeline.json'))
def face(size, style): # 0 regular, 1 bold, 2 italic, 3 bold italic, whatever order the file has them in
    for i in range(8):
        f = ImageFont.truetype(F, size, index=i); n = f.getname()[1].lower(); 
        if n == style: return f
    raise SystemExit('no ' + style)
def width(f, s, tr): return sum(f.getlength(c) for c in s) + tr * (len(s) - 1)
def text(d, x, y, s, f, tr, fill): # letters set one by one, so that they can stand apart; kerning kept
    for i, c in enumerate(s):
        d.text((x, y), c, font=f, fill=fill, anchor='ls'); x += f.getlength(s[i:i + 2]) - f.getlength(s[i + 1:i + 2]) + tr if i + 1 < len(s) else f.getlength(c)
    return x
def finish(im, name, shade, blur): # a soft shadow keeps the letters readable on bright walls; cut to what is drawn
    a = im.getchannel('A'); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); m = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: min(255, int(v * shade))); m2 = a.filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * .55)); sh.putalpha(Image.fromarray(__import__('numpy').maximum(__import__('numpy').asarray(m), __import__('numpy').asarray(m2)))); sh.alpha_composite(im); bb = sh.getbbox(); bb = (bb[0] & ~1, bb[1] & ~1, bb[2] + (bb[2] & 1), bb[3] + (bb[3] & 1)); sh.crop(bb).save(D + name + '.png'); return bb[:2]
FLOOR = {'hall': 'First Floor', 'garden': 'First Floor', 'billiard': 'First Floor', 'smoking': 'First Floor', 'banquet': 'First Floor', 'breakfast': 'First Floor', 'salon': 'First Floor', 'music': 'First Floor', 'gallery': 'First Floor', 'library': 'First Floor', 'living2': 'Second Floor', 'mrv': 'Second Floor', 'oak': 'Second Floor', 'mrsv': 'Second Floor', 'guests': 'Second Floor', 'claude': 'Second Floor', 'tyrol': 'Second Floor', 'louis': 'Second Floor', 'living3': 'Third Floor', 'model': 'Fourth Floor', 'observ': 'Fourth Floor', 'hallow': 'Basement', 'bowling': 'Basement', 'pool': 'Basement', 'gym': 'Basement', 'kmain': 'Basement', 'krot': 'Basement', 'kpas': 'Basement', 'klau': 'Basement'}
C = []; CREAM = (250, 243, 226, 255); GOLD = (226, 200, 140, 255)
def cap(id, title, sub):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = face(92, 'regular'); g = face(64, 'italic'); x, y = 206, 1922; d.rectangle((x + 3, y - 142, x + 113, y - 138), fill=GOLD); text(d, x, y - 26, title.upper().replace("'", '’'), f, 13, CREAM)
    if sub: text(d, x + 3, y + 62, sub, g, 2, (244, 236, 216, 245))
    return finish(im, id, .62, 26)
L = T['lines']
for i, l in enumerate(L):
    if not l.get('title'): continue
    a = l['s'] + .15; nxt = next((q['s'] for q in L[i + 1:] if q.get('title')), 1e9); sh = next(s for s in T['shots'] if s['id'] == l['shot']); b = min(a + 5.2, nxt - .5, sh['s'] + sh['dur'] - .4); x, y = cap(l['id'], l['title'], FLOOR.get(l['id'])); C.append(dict(id=l['id'], s=round(a, 3), e=round(b, 3), x=x, y=y, i=.7, o=.9))
def title():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = face(236, 'regular'); g = face(96, 'italic'); s = 'BILTMORE HOUSE'; w = width(f, s, 54); y = 560; text(d, (W - w) / 2, y, s, f, 54, (255, 251, 240, 255)); d.rectangle((W / 2 - 170, y + 84, W / 2 + 170, y + 88), fill=(255, 251, 240, 235)); q = os.environ.get('SUBTITLE', 'An unofficial digital model, built in code'); w = width(g, q, 3); text(d, (W - w) / 2, y + 212, q, g, 4, (255, 251, 240, 250)); return finish(im, 'title', .85, 30)
x, y = title(); C.insert(0, dict(id='title', s=.9, e=6.6, x=x, y=y, i=1.2, o=1.1))
def credits():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = face(118, 'regular'); g = face(58, 'italic'); h = face(54, 'regular'); mid = lambda y, s, ff, tr, c: text(d, (W - width(ff, s, tr)) / 2, y, s, ff, tr, c)
    mid(640, 'BILTMORE HOUSE', f, 30, CREAM); d.rectangle((W / 2 - 110, 706, W / 2 + 110, 709), fill=GOLD); mid(822, 'Modeled, furnished, lit, filmed, narrated and scored in code', g, 2, CREAM)
    for i, s in enumerate(['An unofficial digital model, not connected with The Biltmore Company', 'After published floor plans, the National Historic Landmark record and photographs', 'Paintings, prints and tapestries: public-domain and openly licensed pictures of the works', 'Land: U.S. Geological Survey, © OpenStreetMap contributors', *os.environ.get('CREDITS', 'Voice: Frederick Surrey, ElevenLabs (synthetic)     Instruments: MuseScore General').split('|')]): mid(1050 + i * 104, s, h, 1.5, (214, 206, 188, 255))
    return finish(im, 'credits', 0, 2)
x, y = credits(); C.append(dict(id='credits', s=T['len'] + .3, e=T['len'] + 7.6, x=x, y=y, i=.9, o=1.0, black=1))
json.dump(C, open(D + 'caps.json', 'w'), indent=0); print(len(C), 'captions'); short = [(c['id'], round(c['e'] - c['s'], 1)) for c in C if c['e'] - c['s'] < 3.2]; print('short ones:', short)
if '-t' in sys.argv: # each caption on a picture, to look at
    bg = Image.open(sys.argv[-1]).convert('RGBA').resize((W, H)); ids = ['title', 'hall', 'mrsv', 'tyrol']; s = Image.new('RGB', (1920, 1080 + 540))
    for k, i in enumerate(ids):
        c = next(q for q in C if q['id'] == i); b = bg.copy(); b.alpha_composite(Image.open(D + i + '.png'), (c['x'], c['y'])); b = b.convert('RGB'); s.paste(b.resize((960, 540), Image.LANCZOS), (k % 2 * 960, k // 2 * 540))
    b = Image.new('RGBA', (W, H), (0, 0, 0, 255)); c = C[-1]; b.alpha_composite(Image.open(D + 'credits.png'), (c['x'], c['y'])); s.paste(b.convert('RGB').resize((960, 540), Image.LANCZOS), (0, 1080)); s.save(D + 'test.jpg', quality=92)

# facepair.py OUTDIR out.jpg i i i … : the listed places of facing.json, reversed faces magenta (left) and as the viewer shows them (right)
import sys, json, subprocess, os, shutil
from PIL import Image, ImageDraw
D, out, *I = sys.argv[1:]; C = json.load(open(D + '/facing.json')); T = D + '/pair'; shutil.rmtree(T, ignore_errors=True); L = []
for i in map(int, I):
    for m in (2, 3): L.append({**C[i], 'name': f'{i:03d}_{m}', 'mode': m, 'w': 480, 'h': 340, 'spp': 6})
json.dump(L, open(D + '/pair.json', 'w')); subprocess.run(['./out/bakebin', 'still', D + '/pair.json', T], env={**os.environ, 'OUT': D}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
w, h, c = 330, 234, 6; n = len(L); S = Image.new('RGB', (c * w, (n + c - 1) // c * h))
for k, q in enumerate(L):
    t = Image.open(f"{T}/{q['name']}.jpg").convert('RGB').resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(t)
    if k % 2 == 0: d.rectangle((0, 0, 170, 12), fill=(0, 0, 0)); d.text((2, 0), C[int(q['name'][:3])]['name'], fill=(255, 255, 120))
    S.paste(t, (k % c * w, k // c * h))
S.save(out, quality=88)

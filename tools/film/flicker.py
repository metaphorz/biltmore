# flicker.py MOVIE from to : how much each pixel still trembles while the camera stands (8-bit levels), and a map
import sys, subprocess, numpy as np
from PIL import Image
f, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); out = sys.argv[4] if len(sys.argv) > 4 else None
p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip().split(','); W, H = int(p[0]), int(p[1])
d = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', f"select='between(n,{a},{b})'", '-vsync', '0', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
v = np.frombuffer(d, np.uint8).reshape(-1, H, W, 3).astype(np.float32); s = v.std(0).mean(2); lo = v.reshape(len(v), H // 8, 8, W // 8, 8, 3).mean((2, 4, 5)).std(0)
print(f.split('/')[-2:], 'frames', len(v), 'pixel tremble mean %.2f  p99 %.2f ; blotches (8 px) mean %.2f p99 %.2f max %.2f' % (s.mean(), np.percentile(s, 99), lo.mean(), np.percentile(lo, 99), lo.max()))
if out: Image.fromarray(np.clip(s * 16, 0, 255).astype(np.uint8)).save(out)

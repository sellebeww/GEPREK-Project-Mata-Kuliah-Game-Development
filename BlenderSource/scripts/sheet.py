"""Pratinjau: letakkan sprite berdampingan di atas lantai (tile yang dipilih), diperbesar 3x."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import *

a = args()
out, floor, names = a[0], a[1], a[2:]
f = load_rgba(os.path.join(OUT, floor + ".png"))
imgs = [load_rgba(os.path.join(OUT, n + ".png")) for n in names]
W = sum(i.shape[1] for i in imgs) + 20 * (len(imgs) + 1)
H = max(i.shape[0] for i in imgs) + 40
bg = np.tile(f, (H // 256 + 1, W // 256 + 1, 1))[:H, :W].copy()
x = 20
for im in imgs:
    h, w = im.shape[:2]
    y = H - 20 - h
    al = im[..., 3:4]
    bg[y:y + h, x:x + w, :3] = im[..., :3] * al + bg[y:y + h, x:x + w, :3] * (1 - al)
    x += w + 20
bg = np.repeat(np.repeat(bg, 3, 0), 3, 1)
save_rgba(bg, os.path.join(OUT, "_preview", out + ".png"))
print("SHEET", bg.shape)

"""Lembar kontak: tiap tekstur diulang 2x2 supaya sambungan tile terlihat."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import *

names = args()
out = names[0]
tiles = []
for n in names[1:]:
    a = load_rgba(os.path.join(OUT, n + ".png"))
    tiles.append(np.tile(a, (2, 2, 1)))
cols = 3
rows = (len(tiles) + cols - 1) // cols
h, w = tiles[0].shape[:2]
sheet = np.zeros((rows * h, cols * w, 4), np.float32)
for i, t in enumerate(tiles):
    r, c = divmod(i, cols)
    sheet[r * h:(r + 1) * h, c * w:(c + 1) * w] = t
save_rgba(sheet, os.path.join(OUT, "_preview", out + ".png"))
print("SHEET", sheet.shape)

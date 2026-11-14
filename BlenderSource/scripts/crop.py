"""Potong & perbesar bagian gambar: blender -P crop.py -- nama x y w h skala"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import *
n, x, y, w, h, k = args()
x, y, w, h, k = int(x), int(y), int(w), int(h), int(k)
a = load_rgba(os.path.join(OUT, n + ".png"))[y:y + h, x:x + w]
save_rgba(np.repeat(np.repeat(a, k, 0), k, 1), os.path.join(OUT, "_preview", f"crop_{n}.png"))

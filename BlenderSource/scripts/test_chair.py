import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from common import *

def build():
    teal = mat("teal", (0.05, 0.36, 0.38), 0.4)
    dark = mat("metal", (0.10, 0.10, 0.12), 0.3, 0.8)
    obj = []
    obj.append(box("seat", (0, 0, 0.45), (0.46, 0.46, 0.07), teal, 0.03))
    obj.append(box("back", (0, 0.21, 0.76), (0.46, 0.05, 0.46), teal, 0.03))
    for x in (-0.19, 0.19):
        for y in (-0.19, 0.19):
            obj.append(cyl("leg", (x, y, 0.21), 0.02, 0.42, dark))
    for o in obj: o.rotation_euler[2] = math.radians(-28)

sprite("test_chair", 96, 1.25, build, target=(0, 0, 0.42), elevation=42)

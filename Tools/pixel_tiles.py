import os
import random
import struct
import sys
import zlib

SCALE = 4
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "_Project", "Art", "Tiles")


def hexc(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


class Canvas:
    def __init__(self, w, h, color):
        self.w, self.h = w, h
        self.px = [[color for _ in range(w)] for _ in range(h)]

    def get(self, x, y):
        return self.px[y % self.h][x % self.w]

    def set(self, x, y, c):
        self.px[y % self.h][x % self.w] = c

    def rect(self, x0, y0, x1, y1, c):
        for y in range(y0, y1):
            for x in range(x0, x1):
                self.set(x, y, c)

    def save(self, name):
        os.makedirs(OUT, exist_ok=True)
        rows = []
        for y in range(self.h):
            line = bytearray()
            for x in range(self.w):
                line += bytes(self.px[y][x]) * SCALE
            rows.extend([b"\x00" + bytes(line)] * SCALE)
        raw = b"".join(rows)
        w, h = self.w * SCALE, self.h * SCALE

        def chunk(tag, data):
            c = tag + data
            return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)

        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
        with open(os.path.join(OUT, name + ".png"), "wb") as f:
            f.write(png)


def value_noise(w, h, cell, rng):
    gw, gh = max(1, w // cell), max(1, h // cell)
    grid = [[rng.random() for _ in range(gw)] for _ in range(gh)]
    out = [[0.0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            fx, fy = x / cell, y / cell
            x0, y0 = int(fx) % gw, int(fy) % gh
            x1, y1 = (x0 + 1) % gw, (y0 + 1) % gh
            tx, ty = fx - int(fx), fy - int(fy)
            tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
            a = grid[y0][x0] + (grid[y0][x1] - grid[y0][x0]) * tx
            b = grid[y1][x0] + (grid[y1][x1] - grid[y1][x0]) * tx
            out[y][x] = a + (b - a) * ty
    return out


def ramp_fill(cv, ramp, rng, cell=8, grain=0.18, area=None):
    x0, y0, x1, y1 = area or (0, 0, cv.w, cv.h)
    n = value_noise(cv.w, cv.h, cell, rng)
    for y in range(y0, y1):
        for x in range(x0, x1):
            v = n[y][x] * (1 - grain) + rng.random() * grain
            i = max(0, min(len(ramp) - 1, int(v * len(ramp))))
            cv.set(x, y, ramp[i])


def blob(cv, cx, cy, rx, ry, c, rng, rim=None):
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            d = ((x - cx) / max(1, rx)) ** 2 + ((y - cy) / max(1, ry)) ** 2
            edge = 1.0 + (rng.random() - 0.5) * 0.45
            if d < edge * 0.72:
                cv.set(x, y, c)
            elif rim and d < edge:
                cv.set(x, y, rim)


def crack(cv, x, y, length, dark, light, rng):
    dx = rng.choice([-1, 1])
    for _ in range(length):
        cv.set(x, y, dark)
        if rng.random() < 0.5:
            cv.set(x + 1, y + 1, light)
        if rng.random() < 0.6:
            x += dx
        else:
            y += 1
        if rng.random() < 0.15:
            dx = -dx
        if rng.random() < 0.06:
            crack(cv, x, y, length // 3, dark, light, rng)


def tiles(cv, size, face, light, dark, grout, rng=None, chip=0.0, stain=None, stains=0):
    for y in range(cv.h):
        for x in range(cv.w):
            lx, ly = x % size, y % size
            if lx == 0 or ly == 0:
                cv.set(x, y, grout)
            elif lx == 1 or ly == 1:
                cv.set(x, y, light)
            elif lx == size - 1 or ly == size - 1:
                cv.set(x, y, dark)
            else:
                cv.set(x, y, face(x, y) if callable(face) else face)
    if rng and chip:
        for ty in range(0, cv.h, size):
            for tx in range(0, cv.w, size):
                if rng.random() < chip:
                    cx, cy = tx + rng.choice([1, size - 2]), ty + rng.choice([1, size - 2])
                    cv.set(cx, cy, grout)
                    cv.set(cx + (1 if cx < tx + 4 else -1), cy, dark)
    if rng and stain:
        for _ in range(stains):
            blob(cv, rng.randrange(cv.w), rng.randrange(cv.h), rng.randint(1, 3), rng.randint(1, 2), stain, rng)


def vein(cv, x, y, length, c, rng, area=None, faint=None):
    x0, y0, x1, y1 = area or (0, 0, cv.w, cv.h)
    dy = rng.choice([-1, 1])
    for _ in range(length):
        if x0 <= x < x1 and y0 <= y < y1:
            cv.set(x, y, c)
            if faint and rng.random() < 0.35 and y + 1 < y1:
                cv.set(x, y + 1, faint)
        x += 1
        if rng.random() < 0.45:
            y += dy
        if rng.random() < 0.12:
            dy = -dy


def planks(cv, ramp, seam, edge_light, rng, plank_h=8, lengths=(24, 32, 40), area=None):
    x0, y0, x1, y1 = area or (0, 0, cv.w, cv.h)
    width = x1 - x0
    for py in range(y0, y1, plank_h):
        tone = rng.randint(1, len(ramp) - 2)
        x = -rng.randrange(0, 16)
        while x < width:
            ln = rng.choice(lengths)
            t = max(1, min(len(ramp) - 2, tone + rng.choice([-1, 0, 0, 1])))
            for yy in range(py, min(py + plank_h, y1)):
                for xx in range(x, x + ln):
                    cv.set(x0 + xx, yy, ramp[t + 1] if rng.random() < 0.1 else ramp[t])
            for gy in range(py + 2, py + plank_h - 1, 2):
                gx = x + rng.randrange(2, max(3, ln - 6))
                for k in range(rng.randint(3, 8)):
                    cv.set(x0 + gx + k, gy, ramp[t - 1])
            for yy in range(py + 1, min(py + plank_h - 1, y1)):
                cv.set(x0 + x, yy, seam)
                cv.set(x0 + x + 1, yy, edge_light)
            x += ln
        for xx in range(x0, x1):
            cv.set(xx, py, edge_light)
            cv.set(xx, min(py + plank_h, y1) - 1, seam)


def marble(cv, size, ramp, grout, vein_c, vein_faint, gold, rng, area=None, veins=5):
    x0, y0, x1, y1 = area or (0, 0, cv.w, cv.h)
    ramp_fill(cv, ramp, rng, cell=12, grain=0.06, area=area)
    for _ in range(veins):
        vein(cv, rng.randrange(x0, x1) - 12, rng.randrange(y0, y1), rng.randint(14, 30), vein_c, rng, area, vein_faint)
    if gold:
        vein(cv, rng.randrange(x0, x1) - 10, rng.randrange(y0, y1), rng.randint(10, 18), gold, rng, area)
    for y in range(y0, y1):
        for x in range(x0, x1):
            if (x - x0) % size == 0 or (y - y0) % size == 0:
                cv.set(x, y, grout)


def warung(rng):
    floor = Canvas(128, 128, hexc("#6F5F4F"))
    ramp_fill(floor, [hexc(c) for c in ("#5E4F41", "#685849", "#6F5F4F", "#776756", "#7F6E5C")], rng, cell=16, grain=0.22)
    for _ in range(9):
        blob(floor, rng.randrange(128), rng.randrange(128), rng.randint(3, 8), rng.randint(2, 5),
             hexc("#5F5042"), rng, rim=hexc("#655546"))
    for _ in range(3):
        crack(floor, rng.randrange(128), rng.randrange(128), rng.randint(12, 22), hexc("#4A3D32"), hexc("#80705E"), rng)
    for i in range(128):
        for k in (0, 64):
            floor.set(i, k, hexc("#5A4B3E"))
            floor.set(k, i, hexc("#5A4B3E"))
    floor.save("warung_floor")

    kitchen = Canvas(64, 64, hexc("#C9C3B6"))
    face = lambda x, y: hexc("#C9C3B6") if (x * 7 + y * 13) % 11 else hexc("#C1BAAC")
    tiles(kitchen, 16, face, hexc("#D8D3C8"), hexc("#B3AC9F"), hexc("#8E877A"),
          rng=rng, chip=0.35, stain=hexc("#AE9F86"), stains=9)
    kitchen.save("warung_kitchen")

    wall = Canvas(64, 96, hexc("#B29A79"))
    ramp_fill(wall, [hexc(c) for c in ("#9C8466", "#A68E6E", "#B29A79", "#BCA483", "#C6AE8C")], rng,
              cell=12, grain=0.16, area=(0, 0, 64, 84))
    for _ in range(4):
        blob(wall, rng.randrange(64), rng.randrange(52, 80), rng.randint(4, 9), rng.randint(3, 7),
             hexc("#9A7F60"), rng, rim=hexc("#A58A6A"))
    for _ in range(2):
        crack(wall, rng.randrange(64), rng.randrange(20, 60), rng.randint(10, 18), hexc("#7F6649"), hexc("#C9B291"), rng)
    wall.rect(0, 84, 64, 85, hexc("#8FA27F"))
    wall.rect(0, 85, 64, 91, hexc("#6F8A62"))
    for x in range(64):
        if rng.random() < 0.25:
            wall.set(x, rng.randint(85, 90), hexc("#7E9670"))
    wall.rect(0, 91, 64, 93, hexc("#5B7350"))
    wall.rect(0, 93, 64, 96, hexc("#3F3428"))
    wall.save("warung_wall")

    counter = Canvas(64, 30, hexc("#604835"))
    planks(counter, [hexc(c) for c in ("#4E3A2A", "#5A4331", "#604835", "#6B513C", "#765A43")],
           hexc("#3B2B1F"), hexc("#7A5E47"), rng, plank_h=6, lengths=(28, 36, 48), area=(0, 0, 64, 18))
    counter.rect(0, 0, 64, 1, hexc("#8A6C52"))
    counter.rect(0, 18, 64, 20, hexc("#3B2B1F"))
    counter.rect(0, 20, 64, 28, hexc("#4A3727"))
    for x in range(0, 64, 16):
        counter.rect(x, 20, x + 1, 28, hexc("#3B2B1F"))
        counter.rect(x + 1, 20, x + 2, 28, hexc("#57412F"))
    counter.rect(0, 28, 64, 30, hexc("#2B2019"))
    counter.save("warung_counter")


def ruko(rng):
    floor = Canvas(64, 64, hexc("#9F653B"))
    planks(floor, [hexc(c) for c in ("#7E4C2B", "#8E5832", "#9F653B", "#AD7145", "#BB7E50")],
           hexc("#6A3F23"), hexc("#C08757"), rng, plank_h=8, lengths=(24, 32, 40))
    floor.save("ruko_floor")

    kitchen = Canvas(64, 64, hexc("#D9C4A0"))
    tiles(kitchen, 16, hexc("#D9C4A0"), hexc("#E7D5B6"), hexc("#C5AE89"), hexc("#A88F6C"),
          rng=rng, chip=0.08, stain=hexc("#CDB690"), stains=4)
    kitchen.save("ruko_kitchen")

    wall = Canvas(64, 96, hexc("#D2B892"))
    ramp_fill(wall, [hexc(c) for c in ("#C7AC86", "#CDB28C", "#D2B892", "#D8BF99")], rng,
              cell=16, grain=0.08, area=(0, 0, 64, 86))
    wall.rect(0, 52, 64, 53, hexc("#9C6C45"))
    wall.rect(0, 53, 64, 55, hexc("#B98455"))
    wall.rect(0, 55, 64, 56, hexc("#7A5235"))
    wall.rect(0, 86, 64, 87, hexc("#C99566"))
    wall.rect(0, 87, 64, 93, hexc("#9A6740"))
    for x in range(0, 64, 32):
        wall.rect(x, 87, x + 1, 93, hexc("#7A5235"))
    wall.rect(0, 93, 64, 96, hexc("#5E3E27"))
    wall.save("ruko_wall")

    counter = Canvas(64, 30, hexc("#B67D49"))
    planks(counter, [hexc(c) for c in ("#985F33", "#A66B3D", "#B67D49", "#C38A55", "#CF9862")],
           hexc("#7F4E2A"), hexc("#D9A46E"), rng, plank_h=6, lengths=(32, 48, 64), area=(0, 0, 64, 18))
    counter.rect(0, 0, 64, 1, hexc("#E2B07C"))
    counter.rect(0, 18, 64, 20, hexc("#7F4E2A"))
    counter.rect(0, 20, 64, 28, hexc("#9A6438"))
    counter.rect(0, 22, 64, 23, hexc("#AE7646"))
    counter.rect(0, 28, 64, 30, hexc("#5E3A20"))
    counter.save("ruko_counter")


def resto(rng):
    floor = Canvas(128, 128, hexc("#E2CDAE"))
    marble(floor, 32, [hexc(c) for c in ("#D9C2A0", "#DEC8A8", "#E2CDAE", "#E7D4B8")],
           hexc("#BDA482"), hexc("#D2B994"), hexc("#D9C2A0"), None, rng, veins=16)
    for t in range(4):
        ox, oy = rng.randrange(0, 96, 32), rng.randrange(0, 96, 32)
        for i in range(6):
            floor.set(ox + 5 + i * 2, oy + 4 + i, hexc("#F1E4CE"))
    floor.save("resto_floor")

    kitchen = Canvas(64, 64, hexc("#E6D3B5"))
    marble(kitchen, 16, [hexc(c) for c in ("#DCC6A4", "#E2CDAE", "#E8D6BA", "#EEDFC6")],
           hexc("#BFA582"), hexc("#D0B794"), None, None, rng, veins=6)
    kitchen.save("resto_kitchen")

    wall = Canvas(64, 96, hexc("#E8D3B4"))
    marble(wall, 64, [hexc(c) for c in ("#DEC7A5", "#E4CEAD", "#E8D3B4", "#EEDCC0")],
           hexc("#E8D3B4"), hexc("#D7BF9A"), hexc("#DEC7A4"), None, rng, area=(0, 6, 64, 84), veins=6)
    wall.rect(0, 0, 64, 4, hexc("#2E2620"))
    wall.rect(0, 4, 64, 6, hexc("#C8963E"))
    for x in range(0, 64, 32):
        wall.rect(x, 6, x + 1, 84, hexc("#C8963E"))
        wall.rect(x + 1, 6, x + 2, 84, hexc("#F0DFC2"))
    wall.rect(0, 84, 64, 86, hexc("#D9AE5C"))
    wall.rect(0, 86, 64, 94, hexc("#2E2620"))
    for _ in range(3):
        vein(wall, rng.randrange(-10, 64), rng.randrange(86, 94), rng.randint(8, 16), hexc("#8C6A32"), rng, (0, 86, 64, 94))
    wall.rect(0, 94, 64, 96, hexc("#1C1612"))
    wall.save("resto_wall")

    counter = Canvas(64, 30, hexc("#33261D"))
    marble(counter, 64, [hexc(c) for c in ("#2A1F18", "#30241B", "#36291F", "#3E3025")],
           hexc("#33261D"), hexc("#4A3A2E"), None, hexc("#B8893A"), rng, area=(0, 1, 64, 18), veins=3)
    counter.rect(0, 0, 64, 1, hexc("#5A4838"))
    counter.rect(0, 18, 64, 19, hexc("#F0C470"))
    counter.rect(0, 19, 64, 21, hexc("#C8963E"))
    counter.rect(0, 21, 64, 28, hexc("#241B15"))
    for x in range(0, 64, 16):
        counter.rect(x, 21, x + 1, 28, hexc("#3A2D23"))
    counter.rect(0, 28, 64, 30, hexc("#7A5A28"))
    counter.save("resto_counter")


def home(rng):
    floor = Canvas(64, 64, hexc("#D9CDB5"))
    cream = lambda x, y: hexc("#D9CDB5") if (x + y) % 9 else hexc("#D2C5AB")
    grey = lambda x, y: hexc("#A79C8B") if (x * 3 + y) % 7 else hexc("#A0947F")
    tiles(floor, 16, lambda x, y: cream(x, y) if ((x // 16) + (y // 16)) % 2 == 0 else grey(x, y),
          hexc("#E6DCC8"), hexc("#958A78"), hexc("#7F7464"), rng=rng, chip=0.1)
    floor.save("home_floor")

    wall = Canvas(64, 96, hexc("#B9C9A8"))
    ramp_fill(wall, [hexc(c) for c in ("#AEBF9C", "#B4C4A2", "#B9C9A8", "#BFCEAE")], rng,
              cell=16, grain=0.07, area=(0, 0, 64, 86))
    wall.rect(0, 40, 64, 41, hexc("#8C6A48"))
    wall.rect(0, 41, 64, 43, hexc("#A98159"))
    wall.rect(0, 43, 64, 44, hexc("#6E5034"))
    wall.rect(0, 86, 64, 87, hexc("#B48A60"))
    wall.rect(0, 87, 64, 93, hexc("#8A6243"))
    wall.rect(0, 93, 64, 96, hexc("#5A3E28"))
    wall.save("home_wall")

FONT = {
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "I": ["111", "010", "010", "010", "010", "010", "111"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}


def text(cv, x, y, s, c, shadow=None):
    for ch in s:
        g = FONT[ch]
        for gy, row in enumerate(g):
            for gx, bit in enumerate(row):
                if bit == "1":
                    if shadow:
                        cv.set(x + gx + 1, y + gy + 1, shadow)
                    cv.set(x + gx, y + gy, c)
        x += len(g[0]) + 1
    return x


def text_width(s):
    return sum(len(FONT[ch][0]) + 1 for ch in s) - 1


def outline_rect(cv, x0, y0, x1, y1, fill, line):
    cv.rect(x0, y0, x1, y1, line)
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)


def save_resource(cv, name):
    global OUT, SCALE
    keep, old_scale = OUT, SCALE
    OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "_Project", "Resources", "Art")
    SCALE = 6
    cv.save(name)
    OUT, SCALE = keep, old_scale


def campus(rng):
    W, H = 320, 180
    cv = Canvas(W, H, hexc("#E3D6B8"))
    ramp_fill(cv, [hexc(c) for c in ("#DCCDAD", "#E0D2B3", "#E3D6B8", "#E7DBBF")], rng, cell=16, grain=0.06, area=(0, 0, W, 112))
    cv.rect(0, 112, W, 140, hexc("#9DB58C"))
    ramp_fill(cv, [hexc(c) for c in ("#94AD83", "#9AB289", "#9DB58C")], rng, cell=12, grain=0.05, area=(0, 113, W, 140))
    cv.rect(0, 111, W, 113, hexc("#7C6447"))
    cv.rect(0, 0, W, 6, hexc("#C9BA98"))
    cv.rect(0, 6, W, 7, hexc("#B5A584"))
    floor = Canvas(16, 16, hexc("#C7BCA8"))
    for y in range(140, H):
        for x in range(W):
            lx, ly = x % 16, (y - 140) % 16
            dark = ((x // 16) + ((y - 140) // 16)) % 2
            c = hexc("#BDB29D") if dark else hexc("#CDC3AF")
            if lx == 0 or ly == 0:
                c = hexc("#9C927F")
            cv.set(x, y, c)
    cv.rect(0, 140, W, 142, hexc("#6E5A42"))

    wx0, wy0, wx1, wy1 = 10, 26, 58, 98
    outline_rect(cv, wx0, wy0, wx1, wy1, hexc("#F2EEE4"), hexc("#7A6A55"))
    for y in range(wy0 + 2, wy1 - 2):
        t = (y - wy0) / (wy1 - wy0)
        c = hexc("#9CCBE6") if t < 0.45 else hexc("#B7DAEC") if t < 0.75 else hexc("#CFE6D2")
        cv.rect(wx0 + 2, y, wx1 - 2, y + 1, c)
    for k in range(3):
        blob(cv, wx0 + 12 + k * 12, wy0 + 14 + (k % 2) * 6, 5, 3, hexc("#F4F8FA"), rng)
    cv.rect(wx0 + 2, wy1 - 14, wx1 - 2, wy1 - 2, hexc("#7FA86A"))
    cv.rect((wx0 + wx1) // 2, wy0 + 1, (wx0 + wx1) // 2 + 1, wy1 - 1, hexc("#7A6A55"))
    cv.rect(wx0 + 1, (wy0 + wy1) // 2, wx1 - 1, (wy0 + wy1) // 2 + 1, hexc("#7A6A55"))
    for cx in (wx0 - 3, wx1 - 4):
        cv.rect(cx, wy0 - 2, cx + 7, wy1 + 4, hexc("#D9B98A"))
        for yy in range(wy0 - 2, wy1 + 4, 3):
            cv.set(cx + 2, yy, hexc("#C4A374"))
            cv.set(cx + 5, yy + 1, hexc("#C4A374"))
    cv.rect(wx0 - 6, wy0 - 4, wx1 + 6, wy0 - 2, hexc("#6E5A42"))

    bx0, by0, bx1, by1 = 72, 22, 252, 100
    outline_rect(cv, bx0 - 4, by0 - 4, bx1 + 4, by1 + 4, hexc("#8A6444"), hexc("#3E2B1E"))
    cv.rect(bx0, by0, bx1, by1, hexc("#2F4A3A"))
    for _ in range(9):
        blob(cv, rng.randrange(bx0 + 6, bx1 - 6), rng.randrange(by0 + 6, by1 - 6), rng.randint(5, 12), rng.randint(2, 4),
             hexc("#36523F"), rng)
    chalk = hexc("#EEEBDD")
    title = "KEWIRAUSAHAAN"
    text(cv, (bx0 + bx1 - text_width(title)) // 2, by0 + 8, title, chalk)
    cv.rect((bx0 + bx1 - text_width(title)) // 2, by0 + 17, (bx0 + bx1 + text_width(title)) // 2, by0 + 18, hexc("#CFCBBB"))
    sub = "BANGUN BISNIS NYATA"
    text(cv, bx0 + 8, by0 + 26, sub, hexc("#F2D58A"))
    for i, h in enumerate((10, 16, 24)):
        x = bx0 + 128 + i * 12
        cv.rect(x, by1 - 10 - h, x + 7, by1 - 10, chalk)
        cv.rect(x + 1, by1 - 9 - h, x + 6, by1 - 11, hexc("#2F4A3A"))
    for k in range(34):
        cv.set(bx0 + 124 + k, by1 - 14 - k * 2 // 3, hexc("#F2D58A"))
    for k in range(4):
        cv.set(bx0 + 157 - k, by1 - 36 + k, hexc("#F2D58A"))
        cv.set(bx0 + 157 - k, by1 - 36 - k + 1, hexc("#F2D58A"))
    for row, ln in enumerate((52, 40, 46, 30)):
        y = by0 + 40 + row * 8
        cv.rect(bx0 + 10, y, bx0 + 10 + ln, y + 1, hexc("#CFCBBB"))
        cv.set(bx0 + 7, y, chalk)
    cv.rect(bx0 - 2, by1 + 4, bx1 + 2, by1 + 7, hexc("#6E4E36"))
    for cx in (bx0 + 20, bx0 + 30, bx1 - 40):
        cv.rect(cx, by1 + 3, cx + 5, by1 + 4, chalk)

    cx0, cy0 = 290, 30
    for y in range(-9, 10):
        for x in range(-9, 10):
            d = x * x + y * y
            if d <= 81:
                cv.set(cx0 + x, cy0 + y, hexc("#3E2B1E") if d > 64 else hexc("#F6F1E6"))
    cv.rect(cx0, cy0 - 6, cx0 + 1, cy0 + 1, hexc("#2E2620"))
    cv.rect(cx0, cy0, cx0 + 5, cy0 + 1, hexc("#2E2620"))
    outline_rect(cv, 266, 50, 312, 96, hexc("#C49A62"), hexc("#6E4E36"))
    for nx, ny, col in ((270, 54, "#F4F0E2"), (286, 56, "#F2D58A"), (298, 54, "#E9B7A6"), (274, 74, "#BFD9EE"), (292, 72, "#F4F0E2")):
        cv.rect(nx, ny, nx + 11, ny + 13, hexc(col))
        cv.set(nx + 5, ny + 1, hexc("#C8382E"))
        for k in range(3):
            cv.rect(nx + 2, ny + 4 + k * 3, nx + 9, ny + 5 + k * 3, hexc("#8C8270"))

    dx0, dy0, dx1 = 200, 108, 262
    outline_rect(cv, dx0, dy0, dx1, dy0 + 5, hexc("#9C7652"), hexc("#3E2B1E"))
    outline_rect(cv, dx0 + 2, dy0 + 5, dx1 - 2, 140, hexc("#7A5A3E"), hexc("#3E2B1E"))
    cv.rect(dx0 + 6, dy0 + 10, dx1 - 6, dy0 + 11, hexc("#5E432E"))
    outline_rect(cv, dx0 + 8, dy0 - 6, dx0 + 22, dy0, hexc("#C8382E"), hexc("#3A1A14"))
    outline_rect(cv, dx0 + 10, dy0 - 10, dx0 + 24, dy0 - 6, hexc("#3E6E9E"), hexc("#1E2E44"))
    outline_rect(cv, dx1 - 26, dy0 - 9, dx1 - 8, dy0, hexc("#2E2A28"), hexc("#141210"))
    cv.rect(dx1 - 24, dy0 - 7, dx1 - 10, dy0 - 2, hexc("#7FB3D9"))
    cv.rect(dx1 - 28, dy0 - 1, dx1 - 6, dy0, hexc("#4A4644"))

    for i, sx in enumerate(range(18, W, 76)):
        top = 152
        cv.rect(sx + 8, top + 9, sx + 10, H, hexc("#6E6A66"))
        cv.rect(sx + 50, top + 9, sx + 52, H, hexc("#6E6A66"))
        outline_rect(cv, sx, top, sx + 60, top + 9, hexc("#B98A5C"), hexc("#3E2B1E"))
        cv.rect(sx + 1, top + 1, sx + 59, top + 2, hexc("#D3A574"))
        outline_rect(cv, sx + 18, top + 13, sx + 42, H, hexc("#4E6E9A"), hexc("#1E2E44"))
        cv.rect(sx + 20, top + 15, sx + 40, top + 16, hexc("#6A8CB8"))
        if i % 2 == 0:
            outline_rect(cv, sx + 6, top - 4, sx + 20, top, hexc("#F4F0E2"), hexc("#8C8270"))
    save_resource(cv, "campus")


def menu(rng):
    W, H = 320, 180
    cv = Canvas(W, H, hexc("#2E2238"))
    sky = ["#2E2238", "#3B2A48", "#4E3352", "#6B3F55", "#8D4C52", "#B5604A", "#D47D4E", "#E89A5A"]
    for y in range(0, 92):
        cv.rect(0, y, W, y + 1, hexc(sky[min(len(sky) - 1, y * len(sky) // 92)]))
    for _ in range(28):
        cv.set(rng.randrange(W), rng.randrange(0, 34), hexc("#F2E2C4"))
    x = 0
    while x < W:
        bw, bh = rng.randint(22, 46), rng.randint(26, 52)
        cv.rect(x, 96 - bh, x + bw, 96, hexc("#3A2B33"))
        cv.rect(x, 96 - bh, x + bw, 97 - bh, hexc("#4A3842"))
        for wy in range(96 - bh + 5, 92, 8):
            for wx in range(x + 4, x + bw - 4, 7):
                if rng.random() < 0.35:
                    cv.rect(wx, wy, wx + 3, wy + 4, hexc("#E9B865"))
        x += bw + rng.randint(0, 3)
    cv.rect(0, 96, W, 104, hexc("#5C524C"))
    cv.rect(0, 96, W, 97, hexc("#746962"))
    cv.rect(0, 104, W, 150, hexc("#342E31"))
    for lx in range(4, W, 22):
        cv.rect(lx, 126, lx + 10, 128, hexc("#8C8270"))
    for _ in range(160):
        cv.set(rng.randrange(W), rng.randrange(105, 150), hexc("#3D3639"))

    bx0, bx1, by0 = 128, 312, 46
    outline_rect(cv, bx0, by0, bx1, 150, hexc("#C9A57A"), hexc("#3E2B1E"))
    ramp_fill(cv, [hexc(c) for c in ("#B8936A", "#C09C72", "#C9A57A", "#D1AE83")], rng, cell=10, grain=0.12,
              area=(bx0 + 1, by0 + 1, bx1 - 1, 149))
    for _ in range(3):
        crack(cv, rng.randrange(bx0 + 6, bx1 - 6), rng.randrange(by0 + 22, by0 + 32), rng.randint(6, 10),
              hexc("#8A6A48"), hexc("#DAB98F"), rng)
    cv.rect(bx0 - 4, by0 - 5, bx1 + 4, by0 + 1, hexc("#4E3626"))
    cv.rect(bx0 - 4, by0 - 5, bx1 + 4, by0 - 4, hexc("#6E4E36"))

    sx0, sx1, sy0, sy1 = 150, 290, by0 + 5, by0 + 27
    outline_rect(cv, sx0, sy0, sx1, sy1, hexc("#6B4A30"), hexc("#2E1F15"))
    cv.rect(sx0 + 2, sy0 + 2, sx1 - 2, sy0 + 3, hexc("#8A6444"))
    title = "WARUNG GEPREK"
    tx = (sx0 + sx1 - text_width(title)) // 2
    text(cv, tx, sy0 + 5, title, hexc("#F6E7C8"), hexc("#2E1F15"))
    sub = "IBU"
    text(cv, (sx0 + sx1 - text_width(sub)) // 2, sy0 + 14, sub, hexc("#F2C14E"), hexc("#2E1F15"))

    ay0, ay1 = by0 + 31, by0 + 47
    for x in range(bx0 - 6, bx1 + 6):
        red = ((x - bx0) // 10) % 2 == 0
        c = hexc("#C8382E") if red else hexc("#F2E6D0")
        d = hexc("#9E2A23") if red else hexc("#D9CBB0")
        for y in range(ay0, ay1):
            cv.set(x, y, c if y < ay1 - 3 else d)
        if (x - bx0) % 10 in (3, 4, 5, 6):
            cv.set(x, ay1, d)
            if (x - bx0) % 10 in (4, 5):
                cv.set(x, ay1 + 1, d)
    cv.rect(bx0 - 6, ay0 - 1, bx1 + 6, ay0, hexc("#5E2A20"))

    oy0, oy1 = ay1 + 2, 132
    cv.rect(bx0 + 10, oy0, bx1 - 10, oy1, hexc("#4A2F20"))
    cv.rect(bx0 + 11, oy0, bx1 - 11, oy1, hexc("#5E3D29"))
    for px in range(bx0 + 22, bx1 - 11, 12):
        cv.rect(px, oy0, px + 1, oy1, hexc("#4A2F20"))
    cv.rect(bx0 + 11, oy0, bx1 - 11, oy0 + 3, hexc("#8A5E3A"))
    cv.rect(bx0 + 11, oy0 + 3, bx1 - 11, oy0 + 5, hexc("#7A5236"))
    shelf_y = oy0 + 10
    cv.rect(bx0 + 30, shelf_y, bx1 - 30, shelf_y + 2, hexc("#3B2719"))
    for jx in range(bx0 + 36, bx1 - 34, 9):
        jar = rng.choice(["#C8382E", "#5E9A4A", "#E0A43A", "#B7542F"])
        cv.rect(jx, shelf_y - 6, jx + 5, shelf_y, hexc("#D9CFC0"))
        cv.rect(jx + 1, shelf_y - 4, jx + 4, shelf_y, hexc(jar))

    cy0 = 120
    outline_rect(cv, bx0 + 8, cy0, bx1 - 8, 142, hexc("#7A5A3E"), hexc("#2E1F15"))
    cv.rect(bx0 + 9, cy0 + 1, bx1 - 9, cy0 + 3, hexc("#9C7652"))
    for px in range(bx0 + 24, bx1 - 10, 24):
        cv.rect(px, cy0 + 4, px + 1, 141, hexc("#5E432E"))
    outline_rect(cv, bx0 + 30, cy0 - 9, bx0 + 42, cy0, hexc("#C8382E"), hexc("#3A1A14"))
    cv.rect(bx0 + 32, cy0 - 7, bx0 + 40, cy0 - 6, hexc("#E86A5A"))
    cv.rect(bx0 + 34, cy0 - 4, bx0 + 38, cy0 - 3, hexc("#F2E6D0"))
    outline_rect(cv, bx0 + 60, cy0 - 5, bx0 + 78, cy0, hexc("#3E3A38"), hexc("#1E1A18"))
    cv.rect(bx0 + 62, cy0 - 7, bx0 + 76, cy0 - 5, hexc("#2A2624"))
    for k in range(6):
        cv.set(bx0 + 64 + k * 2, cy0 - 9 - (k % 2), hexc("#D9CFC0"))
    outline_rect(cv, bx1 - 60, cy0 - 7, bx1 - 46, cy0, hexc("#6E6A66"), hexc("#2A2624"))
    cv.rect(bx1 - 58, cy0 - 5, bx1 - 48, cy0 - 3, hexc("#D2493A"))

    for lx in range(bx0 + 4, bx1 - 2, 16):
        ly = ay1 + 3 + (2 if ((lx - bx0) // 16) % 2 else 0)
        for k in range(-3, 4):
            for j in range(-3, 4):
                if k * k + j * j <= 9 and rng.random() < 0.55:
                    old = cv.get(lx + k, ly + j)
                    cv.set(lx + k, ly + j, tuple(min(255, int(o * 0.6 + n * 0.4)) for o, n in zip(old[:3], (255, 214, 130))) + (255,))
        cv.rect(lx, ly - 2, lx + 1, ly, hexc("#2E1F15"))
        cv.set(lx, ly, hexc("#FFE7A3"))
        cv.set(lx + 1, ly, hexc("#FFD36A"))

    cv.rect(0, 150, W, H, hexc("#6E655C"))
    for y in range(150, H):
        for x in range(W):
            if (y - 150) % 10 == 0 or (x + (5 if ((y - 150) // 10) % 2 else 0)) % 16 == 0:
                cv.set(x, y, hexc("#5A524A"))
            elif rng.random() < 0.08:
                cv.set(x, y, hexc("#776D63"))
    cv.rect(0, 150, W, 152, hexc("#8C8378"))
    for i, sx in enumerate((bx0 + 40, bx0 + 78, bx1 - 70, bx1 - 32)):
        top = 138
        outline_rect(cv, sx - 7, top, sx + 7, top + 4, hexc("#D2392E"), hexc("#5E1A14"))
        cv.rect(sx - 6, top + 4, sx - 4, top + 14, hexc("#B02E25"))
        cv.rect(sx + 4, top + 4, sx + 6, top + 14, hexc("#B02E25"))
        cv.rect(sx - 4, top + 8, sx + 4, top + 9, hexc("#B02E25"))
        cv.rect(sx - 5, top + 1, sx + 5, top + 2, hexc("#EE6A5C"))
    for px in (bx0 - 10, bx1 + 2):
        outline_rect(cv, px, 136, px + 12, 150, hexc("#B5643C"), hexc("#4A2414"))
        for cx, cy, r in ((px + 6, 128, 7), (px + 1, 131, 5), (px + 11, 131, 5), (px + 6, 121, 5)):
            blob(cv, cx, cy, r, r - 1, hexc("#3E7A3A"), rng, rim=hexc("#2F5E2E"))
        for _ in range(14):
            cv.set(px + rng.randint(0, 12), rng.randint(119, 134), hexc("#64A852"))
    chalk_x = bx0 - 30
    outline_rect(cv, chalk_x, 124, chalk_x + 18, 148, hexc("#2C3A30"), hexc("#3E2B1E"))
    for k in range(4):
        cv.rect(chalk_x + 4, 129 + k * 4, chalk_x + 14 - (k % 2) * 3, 130 + k * 4, hexc("#E6E1D3"))
    cv.rect(chalk_x + 1, 148, chalk_x + 3, 152, hexc("#3E2B1E"))
    cv.rect(chalk_x + 15, 148, chalk_x + 17, 152, hexc("#3E2B1E"))

    global OUT
    keep = OUT
    OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "_Project", "Resources", "Art")
    global SCALE
    old_scale = SCALE
    SCALE = 6
    cv.save("menu_warung")
    SCALE = old_scale
    OUT = keep


def overlays():
    strip = Canvas(16, 16, (0, 0, 0, 0))
    for y, a in enumerate((92, 78, 66, 56, 46, 38, 30, 24, 18, 13, 9, 6, 4, 2, 1, 0)):
        strip.rect(0, y, 16, y + 1, (20, 12, 8, a))
    strip.save("shadow_strip")

    global SCALE
    old, SCALE = SCALE, 4
    w, h = 160, 90
    vig = Canvas(w, h, (0, 0, 0, 0))
    for y in range(h):
        for x in range(w):
            dx, dy = (x - w / 2 + 0.5) / (w / 2), (y - h / 2 + 0.5) / (h / 2)
            d = max(0.0, (dx * dx * 0.85 + dy * dy) ** 0.5 - 0.62)
            vig.set(x, y, (18, 10, 6, min(150, int(d * d * 520))))
    save_resource(vig, "vignette")
    SCALE = old


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    warung(random.Random(seed))
    ruko(random.Random(seed + 1))
    resto(random.Random(seed + 2))
    home(random.Random(seed + 3))
    menu(random.Random(seed + 4))
    campus(random.Random(seed + 5))
    overlays()
    print("tiles ->", os.path.normpath(OUT))

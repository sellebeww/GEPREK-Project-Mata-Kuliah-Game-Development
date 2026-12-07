import math
import os
import random
import struct
import wave

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Assets", "_Project", "Audio", "SFX")


def write(name, samples):
    os.makedirs(OUT, exist_ok=True)
    peak = max(1e-6, max(abs(s) for s in samples))
    gain = 0.85 / peak
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, s * gain)) * 32767)) for s in samples))


def env(t, attack, decay):
    a = min(1.0, t / attack) if attack > 0 else 1.0
    return a * math.exp(-t / decay)


def bell():
    out = []
    for i in range(int(RATE * 1.1)):
        t = i / RATE
        s = (math.sin(2 * math.pi * 1760 * t) * env(t, 0.002, 0.35)
             + 0.55 * math.sin(2 * math.pi * 2637 * t) * env(t, 0.002, 0.22)
             + 0.30 * math.sin(2 * math.pi * 4186 * t) * env(t, 0.001, 0.09)
             + 0.25 * math.sin(2 * math.pi * 880 * t) * env(t, 0.004, 0.6))
        out.append(s)
    return out


def star():
    out = []
    notes = (1046.5, 1318.5, 1568.0, 2093.0)
    step = 0.07
    length = step * len(notes) + 0.5
    for i in range(int(RATE * length)):
        t = i / RATE
        s = 0.0
        for k, f in enumerate(notes):
            lt = t - k * step
            if lt < 0:
                continue
            tri = 2 / math.pi * math.asin(math.sin(2 * math.pi * f * lt))
            s += (0.7 * tri + 0.3 * math.sin(4 * math.pi * f * lt)) * env(lt, 0.003, 0.18)
        out.append(s)
    return out


def burnt(rng):
    out = []
    lp = 0.0
    for i in range(int(RATE * 0.75)):
        t = i / RATE
        f = 300 * math.exp(-t * 3.2) + 70
        tone = math.sin(2 * math.pi * f * t) * env(t, 0.01, 0.25)
        noise = rng.uniform(-1, 1)
        lp += (noise - lp) * 0.08
        crackle = (rng.random() < 0.012) * rng.uniform(-1, 1) * env(t, 0.0, 0.3)
        out.append(0.7 * tone + 0.6 * lp * env(t, 0.02, 0.35) + 0.5 * crackle)
    return out


def warning():
    out = []
    for i in range(int(RATE * 0.32)):
        t = i / RATE
        on = (t < 0.09) or (0.15 < t < 0.24)
        lt = t if t < 0.12 else t - 0.15
        sq = math.tanh(3 * math.sin(2 * math.pi * 988 * t))
        out.append(sq * env(lt, 0.004, 0.06) if on else 0.0)
    return out


if __name__ == "__main__":
    rng = random.Random(11)
    write("sfx_bell", bell())
    write("sfx_star", star())
    write("sfx_burnt", burnt(rng))
    write("sfx_warning", warning())
    print("sfx ->", os.path.normpath(OUT))

"""Оригинальный фонк/трэп-бит для шортсов (синтез с нуля, без сэмплов -> без проблем с Content ID).
python3 phonk.py out.wav --dur 26.5 --drop 3.6 --whoosh 11.2,15.8 --impacts 10.3 [--transpose 0]
Темп 133.33 BPM (half-time), ре минор: ковбелл-мелодия, дисторшн 808 со слайдами, трэп-хэты с роллами."""
import argparse, wave
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--dur", type=float, default=30.0)
ap.add_argument("--drop", type=float, default=3.6)
ap.add_argument("--transpose", type=int, default=0)
ap.add_argument("--whoosh", default="")
ap.add_argument("--impacts", default="")
a = ap.parse_args()

SR = 44100; N = int(SR * a.dur); BEAT = 0.45; S16 = BEAT / 4; BAR = BEAT * 4
rng = np.random.default_rng(11)
buses = {k: np.zeros((N, 2)) for k in ("drums", "bass", "mel", "fx")}

def hz(m): return 440 * 2 ** ((m + a.transpose - 69) / 12)
def put(bus, sig, t, g=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N: return
    if i < 0: sig = sig[-i:]; i = 0
    s = sig[: N - i] * g
    buses[bus][i:i + len(s), 0] += s * np.sqrt(1 - pan) / 1.414 * 1.414
    buses[bus][i:i + len(s), 1] += s * np.sqrt(1 + pan) / 1.414 * 1.414
def tt(d): return np.arange(int(d * SR)) / SR

def sq(f, t, nh=11):  # «аналоговый» меандр: нечётные гармоники
    return sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 2 * nh, 2) if f * k < 9000) * 0.9

def cowbell(m, d=0.28):
    t = tt(d); f = hz(m)
    x = sq(f, t) * 0.6 + sq(f * 1.4836, t) * 0.4
    x = np.diff(x, prepend=0) * 3 + x * 0.4          # грубый «полосовой» характер
    return np.tanh(x * 1.6) * np.exp(-t * 11) * np.minimum(1, t / 0.002)

def b808(m, d, slide_to=None):
    t = tt(d); f0 = hz(m)
    f = np.full_like(t, f0)
    if slide_to is not None:
        f = f0 * (hz(slide_to) / f0) ** np.clip((t - d * 0.55) / (d * 0.3), 0, 1)
    f = f * (1 + 2.2 * np.exp(-t * 40))                # удар бочки в атаке
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    x = np.tanh(x * 3.2) * 0.8                         # дисторшн
    return x * np.minimum(1, (d - t) / 0.03) * np.exp(-t * 0.9)

def snare():
    t = tt(0.3); n = np.diff(rng.standard_normal(len(t)), prepend=0)
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25)
    return (n * np.exp(-t * 14) * 0.55 + body * 0.6) * np.minimum(1, t / 0.001)

def clap():
    t = tt(0.25); n = np.diff(rng.standard_normal(len(t)), prepend=0)
    e = sum(np.exp(-np.maximum(0, t - o) * 60) * (t >= o) for o in (0, 0.01, 0.022)) * np.exp(-t * 8)
    return n * e * 0.35

def hat(d=0.04):
    t = tt(d); n = np.diff(np.diff(rng.standard_normal(len(t)), prepend=0), prepend=0)
    return n * np.exp(-t / (d / 4)) * 0.1

def riser(d):
    t = tt(d); n = np.diff(rng.standard_normal(len(t)), prepend=0)
    return n * (t / d) ** 2.2 * 0.3

def impact():
    t = tt(1.3)
    return (np.tanh(np.sin(2 * np.pi * (38 + 70 * np.exp(-t * 7)) * t) * 3) * np.exp(-t * 2.5) * 0.9 +
            np.diff(rng.standard_normal(len(t)), prepend=0) * np.exp(-t * 10) * 0.25)

def reverse_cymbal(d):
    t = tt(d); n = np.diff(np.diff(rng.standard_normal(len(t)), prepend=0), prepend=0)
    return n * (t / d) ** 3 * 0.12

# ре минор. Ковбелл-рифф на 2 такта (32 шестнадцатых): (шаг, нота)
D5, C5, A4, F5, E5, G5, Bb4 = 74, 72, 69, 77, 76, 79, 70
riffA = [(0, D5), (3, D5), (6, F5), (8, E5), (10, D5), (12, C5), (14, A4),
         (16, D5), (19, D5), (22, F5), (24, G5), (26, F5), (28, E5), (30, C5)]
riffB = [(0, D5), (3, D5), (6, F5), (8, E5), (10, D5), (12, C5), (14, A4),
         (16, Bb4), (19, Bb4), (22, D5), (24, C5), (26, A4), (28, C5), (30, E5)]
# 808: (шаг, нота, длина в 16-х, слайд)
bassA = [(0, 38, 6, None), (6, 38, 4, None), (10, 41, 6, 38), (16, 34, 6, None), (22, 34, 4, None), (26, 36, 6, 38)]

start = a.drop - 2 * BAR
nbars = int((a.dur - start) / BAR) + 2
for b in range(0, nbars, 2):
    t0 = start + b * BAR
    riff = riffA if (b // 2) % 2 == 0 else riffB
    pre = t0 < a.drop - 1e-6
    for s, m in riff:
        put("mel", cowbell(m), t0 + s * S16, 0.32 if pre else 0.42, -0.15)
        put("mel", cowbell(m + 12, 0.12), t0 + s * S16 + S16 * 0.5, 0.05, 0.4)   # «эхо»
    if pre:
        continue
    for bb in range(2):
        tb = t0 + bb * BAR
        put("drums", snare(), tb + 2 * BEAT, 0.7)                     # half-time
        put("drums", clap(), tb + 2 * BEAT, 0.6, 0.1)
        last = (bb == 1)
        for s in range(16):
            if last and s >= 12:
                for r in range(3):                                   # ролл триолями
                    put("drums", hat(0.03), tb + s * S16 + r * S16 / 3, 0.8, 0.3)
            else:
                put("drums", hat(), tb + s * S16, 1.0 if s % 2 == 0 else 0.6, 0.3 if s % 2 else -0.2)
    for s, m, ln, sl in bassA:
        put("bass", b808(m, ln * S16, sl), t0 + s * S16, 0.85)

put("fx", riser(a.drop - start - 0.2), start + 0.2, 0.9)
put("fx", impact(), a.drop, 1.0)
for w in [float(x) for x in a.whoosh.split(",") if x]:
    put("fx", reverse_cymbal(0.7), w - 0.7, 1.0)
for w in [float(x) for x in a.impacts.split(",") if x]:
    put("fx", impact(), w, 0.8)

# сайдчейн мелодии и хэтов от 808
duck = np.ones(N)
for b in range(0, nbars, 2):
    t0 = start + b * BAR
    if t0 < a.drop - 1e-6: continue
    for s, *_ in bassA:
        i = int((t0 + s * S16) * SR)
        if i < N:
            k = min(N - i, int(0.18 * SR))
            duck[i:i + k] = np.minimum(duck[i:i + k], 0.45 + 0.55 * np.arange(k) / k)
mix = buses["drums"] + buses["bass"] + buses["mel"] * duck[:, None] + buses["fx"]
fade = np.ones(N); fn = int(1.2 * SR); fade[-fn:] = np.linspace(1, 0, fn)
mix *= fade[:, None]
mix = np.tanh(mix * 1.4) / np.tanh(1.4)
mix /= np.abs(mix).max() * 1.1
with wave.open(a.out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("ok", a.out)

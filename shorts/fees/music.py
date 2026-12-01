"""Оригинальный бит под шортс (синтез с нуля, без чужих сэмплов — никаких проблем с авторскими правами).
python3 music.py out/music.wav [--dur 30 --transpose 0 --whoosh 8.2,17.2 --impacts 13]  — по умолчанию 30 с, 133.33 BPM, ля минор, дроп на 3.6 с (смена сцены)."""
import sys, wave
import numpy as np

import argparse
ap = argparse.ArgumentParser()
ap.add_argument("out", nargs="?", default="out/music.wav")
ap.add_argument("--dur", type=float, default=30.0)
ap.add_argument("--transpose", type=int, default=0)        # полутоны
ap.add_argument("--whoosh", default="8.2,17.2,22.0")      # риcеры перед сменой сцен
ap.add_argument("--impacts", default="13.0")              # удары
args = ap.parse_args()
SR = 44100
DUR = args.dur
BEAT = 0.45            # 133.33 BPM -> 8 долей = 3.6 c, дроп совпадает со 2-й сценой
DROP = 3.6
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)

def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i + len(sig) <= 0: return
    s = sig[: N - i]
    L[i:i + len(s)] += s * gain * (1 - pan) ** 0.5
    R[i:i + len(s)] += s * gain * (1 + pan) ** 0.5

def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def tone(f, dur, harm=8, det=0.0):
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for d in ([0] if not det else [-det, det]):
        for k in range(1, harm + 1):
            out += np.sin(2 * np.pi * f * (1 + d) * k * t) / k
    return out / (1.7 if not det else 3.4)

def hz(m): return 440 * 2 ** ((m + args.transpose - 69) / 12)

def kick():
    t = np.arange(int(0.35 * SR)) / SR
    f = 45 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)

def clap():
    n = int(0.22 * SR); x = rng.standard_normal(n); x = np.diff(x, prepend=0)
    return x * env(n, 0.001, 0.06) * 0.5

def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR); x = np.diff(np.diff(rng.standard_normal(n), prepend=0), prepend=0)
    return x * env(n, 0.001, 0.05 if open_ else 0.012) * 0.12

def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    x = np.diff(rng.standard_normal(n), prepend=0) * (t / dur) ** 2
    return x * 0.25

def impact():
    t = np.arange(int(1.2 * SR)) / SR
    return (np.sin(2 * np.pi * (40 + 60 * np.exp(-t * 6)) * t) * np.exp(-t * 3) +
            np.diff(rng.standard_normal(len(t)), prepend=0) * np.exp(-t * 12) * 0.3)

# Am – F – C – G
chords = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [55, 60, 64]), (55, [55, 59, 62])]
BAR = BEAT * 4
start = DROP - 2 * BAR  # 0.0
nbars = int(DUR / BAR) + 1

for b in range(nbars):
    t0 = start + b * BAR
    root, ch = chords[b % 4]
    after_drop = t0 >= DROP - 1e-6
    # пэд
    pad = sum(tone(hz(m), BAR, harm=5, det=0.004) for m in ch) / 3
    a = np.minimum(1, np.arange(len(pad)) / (0.25 * SR)); r = np.minimum(1, (len(pad) - np.arange(len(pad))) / (0.2 * SR))
    add(pad * a * r, t0, 0.22 if after_drop else 0.3, -0.2)
    # арпеджио 16-ми
    for s in range(16):
        m = ch[s % 3] + 12 * (1 + (s // 3) % 2)
        p = tone(hz(m), 0.2, harm=4) * env(int(0.2 * SR), 0.002, 0.07)
        add(p, t0 + s * BEAT / 4, 0.16 if after_drop else 0.12, 0.35 if s % 2 else -0.35)
    if not after_drop: continue
    for q in range(4):
        tb = t0 + q * BEAT
        add(kick(), tb, 0.9)
        if q in (1, 3): add(clap(), tb, 0.55, 0.1)
        add(hat(), tb + BEAT / 2, 1.0, 0.3)
        add(hat(), tb + BEAT / 4, 0.6, -0.3); add(hat(), tb + 3 * BEAT / 4, 0.6, -0.3)
        # бас на офф-битах
        bs = tone(hz(root - 12), BEAT / 2, harm=6) * env(int(BEAT / 2 * SR), 0.004, 0.18)
        add(bs, tb + BEAT / 2, 0.45)

# саунд-дизайн под монтаж
add(riser(3.4), DROP - 3.4, 0.45)
add(impact(), DROP, 0.8)
for tt in [float(x) for x in args.whoosh.split(",") if x]:
    add(riser(0.6), tt - 0.6, 0.6)
for tt in [float(x) for x in args.impacts.split(",") if x]:
    add(impact(), tt, 0.7)

mix = np.stack([L, R], 1)
fade = np.ones(N); fn = int(1.5 * SR); fade[-fn:] = np.linspace(1, 0, fn)
mix *= fade[:, None]
mix = np.tanh(mix * 1.2) / np.tanh(1.2)
mix /= np.abs(mix).max() * 1.12
out = args.out
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("ok", out)

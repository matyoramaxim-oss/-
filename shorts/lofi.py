"""Спокойный lo-fi фон для шортсов (синтез с нуля, без сэмплов -> без проблем с Content ID).
python3 lofi.py out.wav --dur 26.5
84 BPM, мягкие «родес»-аккорды Dm9–G13–Cmaj9–Am7, тёплый бас, тихие ударные со свингом, винтажный треск."""
import argparse, wave
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--dur", type=float, default=30.0)
a = ap.parse_args()

SR = 44100; N = int(SR * a.dur); BEAT = 60 / 84; BAR = BEAT * 4
rng = np.random.default_rng(5)
mix = np.zeros((N, 2))

def hz(m): return 440 * 2 ** ((m - 69) / 12)
def tt(d): return np.arange(int(d * SR)) / SR
def lp(x, k):  # мягкий фильтр низких частот (скользящее среднее)
    return np.convolve(x, np.ones(k) / k, mode="same")
def put(sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    s = sig[: N - i] * g
    mix[i:i + len(s), 0] += s * (1 - pan * 0.5)
    mix[i:i + len(s), 1] += s * (1 + pan * 0.5)

def rhodes(m, d, vel=1.0):
    t = tt(d); f = hz(m) * (1 + 0.0025 * np.sin(2 * np.pi * 0.6 * t))   # лёгкий «плавающий» строй
    mod = np.sin(2 * np.pi * f * t) * 1.2 * np.exp(-t * 3)
    x = np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 1.1)
    x *= np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.15)
    return x * vel

def bass(m, d):
    t = tt(d); x = np.sin(2 * np.pi * hz(m) * t) + 0.25 * np.sin(4 * np.pi * hz(m) * t)
    return x * np.minimum(1, t / 0.02) * np.exp(-t * 1.2) * np.minimum(1, (d - t) / 0.08)

def kick():
    t = tt(0.4); f = 50 + 60 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8)

def snare():
    t = tt(0.3); n = lp(rng.standard_normal(len(t)), 6)
    return n * np.exp(-t * 16) * 0.5 + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 30) * 0.3

def hat():
    t = tt(0.06); n = np.diff(rng.standard_normal(len(t)), prepend=0)
    return lp(n, 2) * np.exp(-t * 70) * 0.08

# ii–V–I–vi в до мажоре, мягкие воисинги
chords = [(38, [53, 57, 60, 64]),   # Dm9
          (43, [53, 57, 59, 64]),   # G13
          (36, [52, 55, 59, 62]),   # Cmaj9
          (45, [55, 60, 64, 67])]   # Am7
nbars = int(a.dur / BAR) + 1
for b in range(nbars):
    t0 = b * BAR
    root, ch = chords[b % 4]
    for j, m in enumerate(ch):                      # лёгкое «арпеджированное» взятие
        put(rhodes(m, BAR * 0.95, 0.22), t0 + j * 0.018, 1.0, -0.3 + j * 0.2)
    put(rhodes(ch[-1] + 12, BEAT * 1.5, 0.07), t0 + BEAT * 2.5, 1.0, 0.4)   # отзвук сверху
    put(bass(root, BEAT * 1.8), t0, 0.32)
    put(bass(root + 7, BEAT * 1.2), t0 + BEAT * 2.5, 0.22)
    if b == 0: continue                              # первый такт — без ударных
    sw = BEAT / 2 * 0.16                             # свинг
    put(kick(), t0, 0.45); put(kick(), t0 + BEAT * 2.5, 0.35)
    put(snare(), t0 + BEAT, 0.28); put(snare(), t0 + BEAT * 3, 0.28)
    for e in range(8):
        put(hat(), t0 + e * BEAT / 2 + (sw if e % 2 else 0), 1.0 if e % 2 == 0 else 0.6, 0.3)

# винтажный треск и шум
crackle = np.zeros(N)
idx = rng.integers(0, N, int(a.dur * 14)); crackle[idx] = rng.uniform(-1, 1, len(idx)) * 0.12
crackle = lp(crackle, 3) + lp(rng.standard_normal(N), 30) * 0.004
mix += crackle[:, None]

# общий тёплый фильтр, фейды
for c in range(2): mix[:, c] = lp(mix[:, c], 4)
fade = np.ones(N); fi = int(1.0 * SR); fo = int(2.0 * SR)
fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo)
mix *= fade[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix /= np.abs(mix).max() * 1.12
with wave.open(a.out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("ok", a.out)

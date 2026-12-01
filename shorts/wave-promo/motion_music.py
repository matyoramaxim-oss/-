"""Lo-fi трек под моушн-версию промо. Сетка долей и акценты берутся из timeline.js —
той же, по которой анимируется видео. Пишет out.wav и audio_env.js (огибающие для визуала).
python3 motion_music.py out/music.wav audio_env.js"""
import json, re, sys, wave
import numpy as np

TL = json.loads(re.search(r"=\s*(\{.*\})", open("timeline.js", encoding="utf-8").read(), re.S).group(1))
SR = 44100; B = 60 / TL["bpm"]; DUR = TL["beats"] * B; N = int(SR * DUR)
rng = np.random.default_rng(5)
mix = np.zeros((N, 2))

def hz(m): return 440 * 2 ** ((m - 69) / 12)
def tt(d): return np.arange(int(d * SR)) / SR
def lp(x, k): return np.convolve(x, np.ones(k) / k, mode="same")
def put(sig, t, g=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N: return
    s = sig[: N - i] * g
    mix[i:i + len(s), 0] += s * (1 - pan * 0.5); mix[i:i + len(s), 1] += s * (1 + pan * 0.5)

def rhodes(m, d, vel):
    t = tt(d); f = hz(m) * (1 + 0.0025 * np.sin(2 * np.pi * 0.6 * t))
    x = np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * f * t) * 1.1 * np.exp(-t * 3)) * np.exp(-t * 1.0)
    return x * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.15) * vel
def bell(m, d=1.6):
    t = tt(d); f = hz(m)
    x = np.sin(2 * np.pi * f * t + 1.3 * np.sin(2 * np.pi * f * 3.5 * t) * np.exp(-t * 7)) * np.exp(-t * 2.6)
    return (x + 0.3 * np.sin(np.pi * f * t) * np.exp(-t * 3)) * np.minimum(1, t / 0.003)
def bass(m, d):
    t = tt(d); x = np.sin(2 * np.pi * hz(m) * t) + 0.25 * np.sin(4 * np.pi * hz(m) * t)
    return x * np.minimum(1, t / 0.02) * np.exp(-t * 1.1) * np.minimum(1, (d - t) / 0.08)
def kick():
    t = tt(0.4); f = 50 + 65 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8)
def snare():
    t = tt(0.3); n = lp(rng.standard_normal(len(t)), 6)
    return n * np.exp(-t * 16) * 0.5 + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 30) * 0.3
def hat():
    t = tt(0.06); return lp(np.diff(rng.standard_normal(len(t)), prepend=0), 2) * np.exp(-t * 70) * 0.08
def swell(d):
    t = tt(d); n = lp(rng.standard_normal(len(t)), 12)
    return n * np.sin(np.pi * t / d) ** 2 * 0.35

# по такту: Dm9 G13 Cmaj9 Am7 ×2, Fmaj7, Cmaj9 (разрешение в конце)
CH = {"Dm9": (38, [53, 57, 60, 64]), "G13": (43, [53, 57, 59, 64]), "Cmaj9": (36, [52, 55, 59, 62]),
      "Am7": (45, [55, 60, 64, 67]), "Fmaj7": (41, [52, 57, 60, 64])}
prog = ["Dm9", "G13", "Cmaj9", "Am7", "Dm9", "G13", "Cmaj9", "Am7", "Fmaj7", "Cmaj9"]
kicks = []
for bar, name in enumerate(prog):
    t0 = bar * 4 * B; root, ch = CH[name]
    for j, m in enumerate(ch):
        put(rhodes(m, 4 * B * 0.97, 0.2), t0 + j * 0.016, 1.0, -0.3 + j * 0.2)
    put(bass(root, B * 1.8), t0, 0.3); put(bass(root + 7, B * 1.2), t0 + B * 2.5, 0.2)
    for q in range(4):
        b = bar * 4 + q; tb = b * B
        if not (TL["drumsIn"] <= b < TL["drumsOut"]): continue
        if q in (0, 2):
            put(kick(), tb + (B / 2 if q == 2 else 0), 0.42); kicks.append(round(tb + (B / 2 if q == 2 else 0), 4))
        if q in (1, 3): put(snare(), tb, 0.26)
        for e in range(2):
            put(hat(), tb + e * B / 2 + (B * 0.08 if e else 0), 1.0 if e == 0 else 0.6, 0.3)

for b, m in TL["accents"]:                                  # колокольчик + эхо на каждый визуальный акцент
    for k, g in enumerate((0.16, 0.07, 0.03)):
        put(bell(m), b * B + k * B * 0.75, g, (-0.35, 0.35, 0)[k])
for b in TL["transitions"]:
    put(swell(B * 1.2), b * B - B * 0.9, 1.0)

crackle = np.zeros(N); idx = rng.integers(0, N, int(DUR * 14)); crackle[idx] = rng.uniform(-1, 1, len(idx)) * 0.1
mix += (lp(crackle, 3) + lp(rng.standard_normal(N), 30) * 0.004)[:, None]
for c in range(2): mix[:, c] = lp(mix[:, c], 3)
fade = np.ones(N); fi, fo = int(0.25 * SR), int(1.5 * SR)
fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo)
mix *= fade[:, None]; mix = np.tanh(mix * 1.1) / np.tanh(1.1); mix /= np.abs(mix).max() * 1.12

with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())

# огибающие для визуала: 12 полос спектра + общая громкость на каждый кадр
fps = TL["fps"]; mono = mix.mean(1); W = 2048; win = np.hanning(W)
edges = np.geomspace(40, 9000, 13); freqs = np.fft.rfftfreq(W, 1 / SR)
bands, rms = [], []
for f in range(int(DUR * fps)):
    c = int(f / fps * SR); seg = mono[max(0, c - W // 2): c + W // 2]
    seg = np.pad(seg, (0, W - len(seg))) * win
    sp = np.abs(np.fft.rfft(seg))
    db = [20 * np.log10(sp[(freqs >= edges[i]) & (freqs < edges[i + 1])].mean() + 1e-9) for i in range(12)]
    bands.append([round(float(np.clip((d + 10) / 60, 0, 1)), 2) for d in db])
    rms.append(round(float(np.sqrt((seg ** 2).mean()) * 4), 3))
bands = np.array(bands)
for i in range(12):  # нормировка каждой полосы
    lo, hi = np.percentile(bands[:, i], 5), np.percentile(bands[:, i], 99)
    bands[:, i] = np.clip((bands[:, i] - lo) / (hi - lo + 1e-9), 0, 1)
with open(sys.argv[2], "w") as fh:
    fh.write("window.AENV = " + json.dumps({"kicks": kicks, "bands": np.round(bands, 2).tolist(),
                                              "rms": rms}) + ";\n")
print("ok", sys.argv[1], len(kicks), "kicks")

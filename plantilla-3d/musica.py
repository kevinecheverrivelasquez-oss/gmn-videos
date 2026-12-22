import sys, wave
import numpy as np

SR = 44100
BPM = 124
BEAT = 60 / BPM
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 25.0
N = int(SR * DUR)
out = np.zeros((N, 2))
rng = np.random.default_rng(7)


def add(sig, t, pan=0.0, gain=1.0):
    i = int(t * SR)
    if i >= N:
        return
    sig = sig[: N - i] * gain
    l = np.sqrt(0.5 * (1 - pan)); r = np.sqrt(0.5 * (1 + pan))
    out[i:i + len(sig), 0] += sig * l
    out[i:i + len(sig), 1] += sig * r


def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / a) * np.exp(-t / d)
    return e


def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 45 + 110 * np.exp(-t * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9) * 1.0


def clap():
    n = int(0.25 * SR)
    nz = rng.standard_normal(n)
    # simple band emphasis
    nz = np.convolve(nz, [1, -0.6], 'same')
    e = env(n, 0.001, 0.07)
    return nz * e * 0.35


def hat(open_=False):
    n = int((0.18 if open_ else 0.05) * SR)
    nz = rng.standard_normal(n)
    nz = np.diff(np.concatenate([[0], nz]))
    return nz * env(n, 0.0005, 0.06 if open_ else 0.015) * 0.18


def saw(freq, n):
    t = np.arange(n) / SR
    s = np.zeros(n)
    for k in range(1, 12):
        s += ((-1) ** (k + 1)) * np.sin(2 * np.pi * freq * k * t) / k
    return s * 0.6


def bass(freq, dur):
    n = int(dur * SR)
    s = saw(freq, n) * 0.5 + np.sin(2 * np.pi * freq * np.arange(n) / SR) * 0.6
    e = env(n, 0.004, dur * 0.8)
    e[-200:] *= np.linspace(1, 0, 200)
    return s * e * 0.45


def pluck(freqs, dur):
    n = int(dur * SR)
    s = sum(saw(f, n) + saw(f * 1.005, n) for f in freqs) / len(freqs)
    # one-pole lowpass with decaying cutoff
    y = np.zeros(n); a_env = 0.05 + 0.5 * np.exp(-np.arange(n) / SR * 12)
    acc = 0.0
    for i in range(n):
        acc += a_env[i] * (s[i] - acc); y[i] = acc
    return y * env(n, 0.003, 0.22) * 0.32


def hit():
    n = int(0.9 * SR); t = np.arange(n) / SR
    nz = rng.standard_normal(n) * np.exp(-t * 6) * 0.25
    boom = np.sin(2 * np.pi * (40 + 60 * np.exp(-t * 18)) * t) * np.exp(-t * 4)
    return nz + boom * 0.9


def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    nz = rng.standard_normal(n)
    nz = np.diff(np.concatenate([[0], nz]))
    return nz * (t / dur) ** 2 * 0.12


def note(m):
    return 440 * 2 ** ((m - 69) / 12)

# A minor-ish energetic progression: Am F C G
prog = [(57, [69, 72, 76]), (53, [69, 72, 77]), (48, [67, 72, 76]), (55, [67, 71, 74])]
bar = 4 * BEAT
nbars = int(DUR / bar) + 1
for b in range(nbars):
    t0 = b * bar
    root, chord = prog[b % 4]
    for q in range(4):
        tb = t0 + q * BEAT
        add(kick(), tb, gain=0.95)
        add(hat(), tb + BEAT / 2, pan=0.3)
        add(hat(), tb + BEAT / 4, pan=-0.2, gain=0.6)
        add(hat(), tb + 3 * BEAT / 4, pan=-0.2, gain=0.6)
        if q in (1, 3):
            add(clap(), tb, gain=0.9)
        # offbeat bass
        add(bass(note(root - 12), BEAT / 2 * 0.9), tb + BEAT / 2)
    # pluck rhythm (3-3-2 feel in eighths)
    for e8 in (0, 3, 6):
        add(pluck([note(m) for m in chord], BEAT * 0.9), t0 + e8 * BEAT / 2, pan=0.15 if e8 % 2 else -0.15)

for t in map(float, sys.argv[3].split(',')) if len(sys.argv) > 3 else []:
    add(hit(), t, gain=0.55)
    if t > 0.6:
        add(riser(0.6), t - 0.6, gain=0.8)

# gentle master: fade out last 1.2 s, soft clip
fo = int(1.2 * SR)
out[-fo:] *= np.linspace(1, 0, fo)[:, None]
out = np.tanh(out * 1.1)
out /= np.max(np.abs(out)) / 0.89
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print('ok', DUR)

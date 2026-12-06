"""Original royal-sweet instrumental for Hellow Export reels (numpy only, no samples, no copyrighted material).

Usage: python3 -I make_music.py out.wav
76 BPM, C major: C | Am | F | G | C (final chord rings out). Harp-like arpeggio, music-box bells,
string pad, soft bass, plus a rising harp flourish for the product reveal. About 15.8 seconds.
"""
import sys

import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
BPM = 76
BEAT = 60.0 / BPM
BAR = 4 * BEAT
TOTAL = 5 * BAR
N = int(TOTAL * SR)
rng = np.random.default_rng(7)

NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def hz(name):
    n = NOTE[name[0]]
    acc = name[1] if len(name) == 3 else ""
    n += {"#": 1, "b": -1, "": 0}[acc]
    octv = int(name[-1])
    return 440.0 * 2 ** ((12 * (octv + 1) + n - 69) / 12.0)


def tarr(dur):
    return np.arange(int(dur * SR)) / SR


def pluck(f, dur=2.4):
    t = tarr(dur)
    s = (np.sin(2 * np.pi * f * t)
         + 0.50 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.30)
         + 0.25 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / 0.20)
         + 0.12 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / 0.12))
    return s * np.exp(-t / 0.65) * (1 - np.exp(-t / 0.004))


def bell(f, dur=3.4):
    t = tarr(dur)
    parts = [(1.0, 1.00, 1.9), (2.0, 0.40, 1.2), (2.76, 0.28, 0.9), (5.40, 0.12, 0.45)]
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d) for r, a, d in parts)
    return s * (1 - np.exp(-t / 0.003))


def bass(f, dur=3.0):
    t = tarr(dur)
    s = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * 2 * f * t) + 0.2 * np.sin(2 * np.pi * 3 * f * t)
    return s * np.exp(-t / 1.4) * (1 - np.exp(-t / 0.02))


def pad(freqs, dur):
    t = tarr(dur)
    out = np.zeros_like(t)
    for f in freqs:
        for cents in (-8, 0, 8):
            ff = f * 2 ** (cents / 1200.0)
            out += signal.sawtooth(2 * np.pi * ff * t + rng.random() * 6.28)
    sos = signal.butter(2, 1300, fs=SR, output="sos")
    out = signal.sosfilt(sos, out) / (len(freqs) * 3)
    env = np.minimum(1, t / 0.9) * np.minimum(1, np.maximum(dur - t, 0) / 1.2)
    return out * env


L = np.zeros(N + SR * 6)
R = np.zeros(N + SR * 6)


def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR)
    j = min(i + len(sig), len(L))
    seg = sig[: j - i] * gain
    L[i:j] += seg * (1 - pan) / 2 * 1.4
    R[i:j] += seg * (1 + pan) / 2 * 1.4


bars = [
    dict(pad=["C3", "E3", "G3", "C4"], bass="C2", arp=["C4", "E4", "G4", "C5", "E5", "C5", "G4", "E4"]),
    dict(pad=["A2", "C3", "E3", "A3"], bass="A2", arp=["A3", "C4", "E4", "A4", "C5", "A4", "E4", "C4"]),
    dict(pad=["F2", "A2", "C3", "F3"], bass="F2", arp=["F3", "A3", "C4", "F4", "A4", "F4", "C4", "A3"]),
    dict(pad=["G2", "B2", "D3", "G3"], bass="G2", arp=["G3", "B3", "D4", "G4", "B4", "G4", "D4", "B3"]),
    dict(pad=["C3", "E3", "G3", "C4"], bass="C2", arp=None),
]
melody = {
    0: [("E5", 0), ("G5", 2)],
    1: [("E5", 0), ("A5", 2), ("C6", 3)],
    2: [("F5", 0), ("A5", 1.5), ("C6", 3)],
    3: [("D6", 0), ("B5", 2), ("G5", 3)],
    4: [("C6", 0), ("E6", 2.5)],
}

for b, spec in enumerate(bars):
    t0 = b * BAR
    last = b == len(bars) - 1
    dur = BAR + 0.4 if not last else BAR
    add(pad([hz(n) for n in spec["pad"]], dur), t0 - (0.15 if b else 0), gain=0.22 if not last else 0.30, pan=0.0)
    add(bass(hz(spec["bass"]), 3.4), t0, gain=0.34)
    if not last:
        add(bass(hz(spec["bass"]), 2.0), t0 + 2 * BEAT, gain=0.20)
    if spec["arp"]:
        for k, n in enumerate(spec["arp"]):
            vel = 0.85 if k % 4 == 0 else 0.62
            add(pluck(hz(n)), t0 + k * BEAT / 2, gain=vel, pan=-0.35 + 0.1 * (k % 4))
    else:  # final chord: slow harp roll
        for k, n in enumerate(["C3", "G3", "C4", "E4", "G4", "C5", "E5", "G5"]):
            add(pluck(hz(n), 3.2), t0 + k * 0.07, gain=0.6, pan=-0.4 + 0.1 * k)
    for n, beat in melody[b]:
        add(bell(hz(n)), t0 + beat * BEAT, gain=0.55 if not last else 0.62, pan=0.25)

# rising harp flourish for the product reveal (about 1.0 s)
for k, n in enumerate(["C4", "D4", "E4", "G4", "A4", "C5", "D5", "E5", "G5", "A5", "C6"]):
    add(pluck(hz(n), 2.0), 1.0 + k * 0.05, gain=0.42, pan=-0.5 + 0.1 * k)
# soft chime when the title appears (start of bar 2) and at the shimmer (bar 3, beat 3)
add(bell(hz("G6"), 3.0), BAR, gain=0.30, pan=0.3)
add(bell(hz("E6"), 3.0), 2 * BAR + 2 * BEAT, gain=0.26, pan=-0.3)

# reverb: stereo decaying noise
rt = 2.2
n_ir = int(rt * SR)
tt = np.arange(n_ir) / SR
ir = []
for _ in range(2):
    x = rng.standard_normal(n_ir) * np.exp(-6.9 * tt / rt)
    x[: int(0.02 * SR)] = 0
    ir.append(signal.sosfilt(signal.butter(2, 5500, fs=SR, output="sos"), x) * 0.02)
wetL = signal.fftconvolve(L, ir[0])[: len(L)]
wetR = signal.fftconvolve(R, ir[1])[: len(R)]
outL = L * 0.8 + wetL * 0.7
outR = R * 0.8 + wetR * 0.7

out = np.stack([outL, outR], axis=1)[: int(TOTAL * SR)]
hp = signal.butter(2, 60, btype="highpass", fs=SR, output="sos")
out = signal.sosfilt(hp, out, axis=0)
n = out.shape[0]
fade_in = np.minimum(1, np.arange(n) / (0.06 * SR))
fade_out = np.minimum(1, (n - np.arange(n)) / (1.4 * SR))
out *= (fade_in * fade_out)[:, None]
out *= 0.2 / np.sqrt(np.mean(out ** 2))       # about -14 dBFS RMS, a normal level for reels
if np.max(np.abs(out)) > 0.92:
    out *= 0.92 / np.max(np.abs(out))
wavfile.write(sys.argv[1], SR, (out * 32767).astype(np.int16))
print("wrote", sys.argv[1], f"{n / SR:.2f}s", "peak", float(np.max(np.abs(out))), "rms", float(np.sqrt(np.mean(out ** 2))))

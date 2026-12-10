"""Deep AUM chant for Lily Mellow. Fully synthesized, no samples, no real voice.
Usage: python3 om2.py <seconds> <out.wav> <seed>
A low choir of four detuned voices sings a long 'aa-oo-mmm' every ~14 s,
overlapping so the sound never stops, in a large soft room.
"""
import sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 1)


def lp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, "lowpass", fs=SR, output="sos"), x)
def hp(x, f, o=2): return signal.sosfilt(signal.butter(o, f, "highpass", fs=SR, output="sos"), x)


def res(x, f, bw, g):
    """add a formant resonance (2-pole) with gain g"""
    r = np.exp(-np.pi * bw / SR); th = 2 * np.pi * f / SR
    return x + g * signal.lfilter([1 - r], [1, -2 * r * np.cos(th), r * r], x)


def voice(f0, n):
    t = np.arange(n) / SR
    vib = 1 + 0.003 * np.sin(2 * np.pi * rng.uniform(4.2, 5.2) * t + rng.uniform(0, 6))
    drift = 1 + 0.002 * np.sin(2 * np.pi * rng.uniform(0.05, 0.12) * t + rng.uniform(0, 6))
    jit = 1 + signal.sosfilt(signal.butter(1, 8, fs=SR, output="sos"), rng.standard_normal(n)) * 0.01
    ph = 2 * np.pi * np.cumsum(f0 * vib * drift * jit) / SR
    x = np.zeros(n)
    kmax = int(4200 / f0)
    for k in range(1, kmax):
        x += np.sin(k * ph + rng.uniform(0, 6)) / k ** 1.25
    shimmer = 1 + 0.04 * signal.sosfilt(signal.butter(1, 6, fs=SR, output="sos"), rng.standard_normal(n))
    return x * shimmer + 0.01 * hp(rng.standard_normal(n), 300)


def vowel(src, f1, f2, f3, g):
    y = res(src, f1, 80, 9 * g)
    y = res(y, f2, 110, 5 * g)
    y = res(y, f3, 180, 1.2 * g)
    return y


def aum(f0, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    out = np.zeros(n)
    for v in range(4):  # small choir, slightly detuned
        cents = rng.uniform(-9, 9)
        src = voice(f0 * 2 ** (cents / 1200), n)
        a = vowel(src, 600, 1000, 2400, 1.0)      # aa
        o = vowel(src, 380, 700, 2400, 1.0)       # oo
        m = lp(src, 260, 4); m = res(m, 180, 50, 12); m = res(m, 1100, 200, -0.6)  # mmm, closed and nasal
        for arr in (a, o, m):
            arr /= np.sqrt(np.mean(arr ** 2)) + 1e-9
        wa = np.clip(1 - t / 1.6, 0, 1)
        wo = np.clip(t / 1.6, 0, 1) * np.clip(1 - (t - 3.2) / 2.2, 0, 1)
        wm = 1 - wa - wo
        out += a * wa * 0.55 + o * wo * 0.8 + m * wm * 1.0
    sub = lp(voice(f0 / 2, n), 140, 4); sub /= np.sqrt(np.mean(sub ** 2)) + 1e-9
    out += sub * 1.6
    env = (0.5 - 0.5 * np.cos(np.pi * np.minimum(1, t / 2.2))) * np.clip((dur - t) / 3.5, 0, 1) ** 1.4
    out = lp(out, 1900, 3) * env
    return out / (np.sqrt(np.mean(out[int(SR * 2):int(SR * (dur - 3))] ** 2)) + 1e-9)


def build(seconds):
    n = int(seconds * SR)
    out = np.zeros((2, n))
    f0s = [49.0, 49.0, 46.25, 49.0, 55.0]  # G1, G1, F#1, G1, A1
    pos, i = int(SR * 1), 0
    while pos < n:
        dur = rng.uniform(13.5, 16.0)
        s = aum(f0s[i % len(f0s)], dur) * 0.12 * rng.uniform(0.92, 1.0)
        L = min(len(s), n - pos)
        pan = rng.uniform(-0.2, 0.2)
        out[0, pos:pos + L] += s[:L] * (1 - pan)
        out[1, pos:pos + L] += s[:L] * (1 + pan)
        pos += int(SR * (dur - rng.uniform(3.0, 4.0)))  # overlap: the next aum starts as this one closes
        i += 1
    # deep sub drone on C1 / C2
    t = np.arange(n) / SR
    dr = np.sin(2 * np.pi * 24.5 * t) * 0.4 + np.sin(2 * np.pi * 49.0 * t + 1) * 0.5 + np.sin(2 * np.pi * 73.5 * t + 2) * 0.15
    out += dr * 0.06 * (1 + 0.2 * np.sin(2 * np.pi * t / 41))
    # large, dark room (two decorrelated tails for width)
    ir_n = int(SR * 4.5)
    for c in range(2):
        ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / (SR * 0.9))
        ir = lp(ir, 1500); ir /= np.sqrt(np.sum(ir ** 2))
        wet = signal.fftconvolve(out[c], ir)[:n]
        out[c] = out[c] * 0.65 + wet * 0.55
    out = hp(out, 22)
    return out


if __name__ == "__main__":
    y = build(float(sys.argv[1]))
    y /= np.max(np.abs(y)) + 1e-9
    wavfile.write(sys.argv[2], SR, (y.T * 0.8 * 32767).astype(np.int16))
    print("ok")

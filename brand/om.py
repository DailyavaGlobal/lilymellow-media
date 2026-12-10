"""Soft 'ohmmm' humming for Lily Mellow. Fully synthesized, no samples, no real voice.
Usage: python3 om.py <seconds> <out.wav> [fade_out_s]
A warm hummed 'ohm' every ~12 s over a quiet low drone, stereo, slow.
"""
import sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
rng = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 7)
NOTE = lambda m: 440.0 * 2 ** ((m - 69) / 12)


def peak(x, f, q, gain_db):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return signal.lfilter(b, a, x)


def lp(x, f, o=2):
    return signal.sosfilt(signal.butter(o, f, "lowpass", fs=SR, output="sos"), x)


def hp(x, f, o=2):
    return signal.sosfilt(signal.butter(o, f, "highpass", fs=SR, output="sos"), x)


def source(f0, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 4.6 * t + rng.uniform(0, 6)) + 0.002 * np.sin(2 * np.pi * 0.3 * t)
    jit = 1 + np.cumsum(rng.standard_normal(n)) / np.sqrt(n) * 0.002
    ph = 2 * np.pi * np.cumsum(f0 * vib * jit) / SR
    x = np.zeros(n)
    for k in range(1, 28):
        if f0 * k > 6000: break
        x += np.sin(k * ph) / k ** 1.35
    x += 0.004 * rng.standard_normal(n)  # breathiness
    return x


def syllable(f0, dur=8.5):
    src = source(f0, dur); n = len(src); t = np.arange(n) / SR
    # "oh" colour
    o = peak(peak(peak(src, 480, 3, 14), 820, 4, 10), 2600, 4, -6); o = lp(o, 2400)
    # "mmm" colour: nasal, closed, warm
    m = peak(lp(src, 380, 4), 250, 2, 6); m = peak(m, 1000, 3, -12)
    o /= np.max(np.abs(o)) + 1e-9; m /= np.max(np.abs(m)) + 1e-9
    a = np.clip(1 - (t - 1.2) / 1.6, 0, 1)            # "o" for ~1.2 s, glide into "mmm"
    y = a * o * 0.8 + (1 - a) * m
    env = np.minimum(1, t / 1.6) ** 2 * np.clip((dur - t) / 2.4, 0, 1) ** 1.3
    return y * env


def breath(dur=1.4):
    n = int(dur * SR); t = np.arange(n) / SR
    b = hp(lp(rng.standard_normal(n), 2500), 400)
    return b * np.sin(np.pi * t / dur) ** 2 * 0.035


def build(seconds, fade):
    n = int(seconds * SR)
    out = np.zeros((2, n))
    # quiet drone on D2 + A2
    t = np.arange(n) / SR
    dr = (np.sin(2 * np.pi * NOTE(38) * t) + 0.6 * np.sin(2 * np.pi * NOTE(45) * t)
          + 0.25 * np.sin(2 * np.pi * NOTE(50) * t)) * (1 + 0.15 * np.sin(2 * np.pi * t / 37))
    dr = lp(dr, 300) * 0.02
    out += dr
    pitches = [NOTE(50), NOTE(50), NOTE(45), NOTE(50), NOTE(57) / 2 * 2 * 0.5 * 2]  # D3, A2, A3 occasionally
    variants = {}
    pos = int(SR * 3)
    i = 0
    while pos < n - SR * 10:
        f0 = [NOTE(50), NOTE(50), NOTE(57), NOTE(50), NOTE(53)][i % 5]
        key = round(f0, 1)
        if key not in variants or rng.random() < 0.3:
            variants[key] = syllable(f0 * rng.uniform(0.995, 1.005), rng.uniform(8.0, 9.5))
        s = variants[key] / (np.max(np.abs(variants[key])) + 1e-9) * 0.5 * rng.uniform(0.85, 1.0)
        pan = rng.uniform(-0.15, 0.15)
        L = len(s)
        out[0, pos:pos + L] += s * (1 - pan) * 0.55
        out[1, pos:pos + L] += s * (1 + pan) * 0.55
        # a soft second voice an octave down every third ohm
        if False:
            s2 = syllable(f0 / 2, L / SR); s2 = s2 / (np.sqrt(np.mean(s2 ** 2)) + 1e-9) * 0.04
            out[:, pos + 2000:pos + 2000 + L] += s2[: min(L, n - pos - 2000)] * 0.55
        b = breath()
        bp = pos + L + int(SR * 0.3)
        if bp + len(b) < n:
            out[:, bp:bp + len(b)] += b
        pos += L + int(SR * rng.uniform(2.6, 3.6))
        i += 1
    # small room
    ir_n = int(SR * 2.2); ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / (SR * 0.45))
    ir = lp(ir, 3500); ir /= np.sqrt(np.sum(ir ** 2))
    for c in range(2):
        wet = signal.fftconvolve(out[c], ir)[:n]
        out[c] = out[c] * 0.8 + wet * 0.35
    out = hp(out, 35)
    # slow leveller: even out ohms without pumping
    mono = np.mean(out, 0) ** 2
    w = int(SR * 1.5); cs = np.concatenate([[0], np.cumsum(mono)]); idx = np.arange(len(mono)); lo = np.clip(idx - w // 2, 0, len(mono)); hi = np.clip(idx + w // 2, 0, len(mono)); env = np.sqrt((cs[hi] - cs[lo]) / np.maximum(hi - lo, 1)) + 1e-6
    tgt = np.percentile(env, 75)
    g = np.clip(tgt / env, 0.5, 1.0)
    g = signal.sosfiltfilt(signal.butter(1, 0.5, 'lowpass', fs=SR, output='sos'), g)
    out *= g
    if fade:
        f = int(fade * SR); out[:, -f:] *= np.linspace(1, 0, f) ** 2
    out[:, :SR * 2] *= np.linspace(0, 1, SR * 2)
    out /= np.max(np.abs(out)) + 1e-9
    out *= 10 ** (-3 / 20)
    return out


if __name__ == "__main__":
    secs = float(sys.argv[1]); fade = float(sys.argv[3]) if len(sys.argv) > 3 else 0
    y = build(secs, fade)
    wavfile.write(sys.argv[2], SR, (y.T * 32767).astype(np.int16))
    print("ok")

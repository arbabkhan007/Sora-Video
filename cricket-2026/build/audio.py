#!/usr/bin/env python3
"""
audio.py - cricket-2026: stadium score, SFX and announcer, mixed per cut.

usage: python3 build/audio.py [master promo30 teaser15 reel]
"""
import os
import re
import sys
import subprocess
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = os.path.join(ROOT, "assets", "audio")
OUT = os.path.join(ROOT, "output")
CACHE = os.path.join(ROOT, "build", "cache")
SEG = os.path.join(CACHE, "vo_seg")
os.makedirs(OUT, exist_ok=True)
os.makedirs(SEG, exist_ok=True)

FFMPEG = os.environ.get("FFMPEG") or (
    "/tmp/videoenv/node_modules/@ffmpeg-installer/linux-x64/ffmpeg"
    if os.path.exists("/tmp/videoenv/node_modules/@ffmpeg-installer/linux-x64/ffmpeg") else "ffmpeg")

SR = 48000
BPM = 128.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT

NOTE = {"Em": 82.41, "C": 65.41, "G": 98.00, "D": 73.42}
CHORD = {"Em": [82.41, 123.47, 164.81, 196.00],
         "C": [65.41, 130.81, 164.81, 196.00],
         "G": [98.00, 123.47, 196.00, 246.94],
         "D": [73.42, 110.00, 146.83, 185.00]}

rng = np.random.default_rng(2026)

EQ_CURVE = [(20, -12.0), (45, -7.0), (90, -4.0), (200, -2.0), (500, 0.0),
            (1200, 1.4), (2600, 2.6), (5000, 3.0), (9000, 2.0), (16000, 0.5)]


# ------------------------------------------------------------------ utils
def n_of(s):
    return int(round(s * SR))


def tline(n):
    return np.arange(n, dtype=np.float64) / SR


def add(buf, sig, at, gain=1.0, pan=0.0):
    i = n_of(at)
    if i >= buf.shape[0]:
        return
    if sig.ndim == 1:
        gl = gain * (1.0 - max(0.0, pan)) ** 0.5
        gr = gain * (1.0 + min(0.0, pan)) ** 0.5
        st = np.stack([sig * gl, sig * gr], 1)
    else:
        st = sig * gain
    j = min(buf.shape[0], i + st.shape[0])
    buf[i:j] += st[:j - i]


def box(a, w):
    if w <= 1:
        return a
    return np.convolve(a, np.ones(w) / w, mode="same")


def lp(a, cutoff):
    if np.isscalar(cutoff):
        c = np.full(len(a), cutoff, np.float64)
    else:
        c = cutoff
    al = 1.0 - np.exp(-2 * np.pi * c / SR)
    out = np.empty_like(a)
    y = 0.0
    for i in range(len(a)):
        y += al[i] * (a[i] - y)
        out[i] = y
    return out


def exp_env(n, tau, attack=0.003):
    t = tline(n)
    e = np.exp(-t / tau)
    na = max(1, n_of(attack))
    if na < n:
        e[:na] *= np.linspace(0, 1, na)
    return e


def saw(f, n, nh=9, detune=1.0):
    t = tline(n)
    out = np.zeros(n)
    for k in range(1, nh + 1):
        out += np.sin(2 * np.pi * f * detune * k * t) / k
    return out * (2 / np.pi)


def noise(n):
    return rng.standard_normal(n)


# ------------------------------------------------------------------ voices
def kick(dur=0.38, f0=130, f1=46, amp=1.0):
    n = n_of(dur)
    t = tline(n)
    fr = f1 + (f0 - f1) * np.exp(-t / 0.032)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    body = np.sin(ph) * exp_env(n, 0.12, 0.002)
    click = lp(noise(n), 3000) * exp_env(n, 0.006, 0.0005) * 0.4
    return (body + click) * amp


def sub_boom(dur=1.6, amp=1.0):
    n = n_of(dur)
    t = tline(n)
    fr = 32 + 34 * np.exp(-t / 0.08)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    return np.sin(ph) * exp_env(n, 0.45, 0.008) * amp


def snare(dur=0.18, amp=1.0):
    n = n_of(dur)
    nz = noise(n)
    nz = nz - lp(nz, 900) * 0.5
    t = tline(n)
    body = np.sin(2 * np.pi * 210 * t) * exp_env(n, 0.04, 0.001) * 0.5
    return (nz * 0.6 + body) * exp_env(n, 0.05, 0.001) * amp


def clap(dur=0.22, amp=1.0):
    n = n_of(dur)
    nz = noise(n)
    nz = nz - lp(nz, 1400) * 0.6
    e = np.zeros(n)
    for o, g in ((0.0, 1.0), (0.010, 0.8), (0.021, 0.6)):
        i = n_of(o)
        e[i:] += exp_env(n - i, 0.028, 0.0005) * g
    return nz * e * amp


def hat(dur=0.055, amp=1.0):
    n = n_of(dur)
    nz = noise(n)
    nz = nz - lp(nz, 6000)
    return nz * exp_env(n, 0.012, 0.0003) * amp


def crash(dur=2.0, amp=1.0):
    n = n_of(dur)
    nz = noise(n)
    nz = nz - lp(nz, 3200) * 0.7
    return nz * exp_env(n, 0.5, 0.002) * amp


def brass(f, dur=0.8, amp=1.0, bright=4200):
    n = n_of(dur)
    s = saw(f, n, 8) + 0.5 * saw(f, n, 8, 1.006) + 0.3 * saw(f * 1.5, n, 6)
    s = lp(s, bright)
    e = np.ones(n)
    na = min(n_of(0.02), n // 4)
    nr = min(n_of(0.3), n // 2)
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr) ** 1.4
    return np.tanh(s * e * 1.6) * amp * 0.5


def pad(freqs, dur, amp=1.0):
    n = n_of(dur)
    s = np.zeros(n)
    for f in freqs:
        s += saw(f, n, 6) / len(freqs) + 0.5 * saw(f * 1.004, n, 6) / len(freqs)
    s = lp(s, 1400)
    t = tline(n)
    e = np.minimum(1.0, t / 0.7) * np.minimum(1.0, np.maximum(0.0, (dur - t) / 1.0))
    return s * e * amp * 0.26


def riser(dur=1.6, amp=1.0):
    n = n_of(dur)
    t = tline(n)
    p = t / dur
    nz = lp(noise(n), 300 + 7000 * p ** 2)
    sw = np.sin(2 * np.pi * np.cumsum(160 + 1100 * p ** 2) / SR) * 0.5
    return (nz * 0.8 + sw) * (p ** 2.2) * amp


def whoosh(dur=0.5, amp=1.0):
    n = n_of(dur)
    p = tline(n) / dur
    nz = noise(n)
    return lp(nz, 600 + 5000 * np.sin(np.pi * p)) * np.sin(np.pi * p) ** 1.3 * amp


def firework(dur=1.4, amp=1.0):
    n = n_of(dur)
    t = tline(n)
    thump = np.sin(2 * np.pi * np.cumsum(80 - 40 * np.minimum(t / 0.25, 1)) / SR) * exp_env(n, 0.07, 0.001)
    nz = noise(n) * exp_env(n, 0.45, 0.002)
    return (thump * 0.9 + (nz - lp(nz, 2500) * 0.5) * 0.5) * amp


def crackle(nb=10, spread=0.6, amp=1.0):
    n = n_of(spread + 0.3)
    out = np.zeros(n)
    for _ in range(nb):
        i = int(rng.uniform(0, n * 0.7))
        L = int(rng.uniform(0.004, 0.018) * SR)
        seg = noise(L) * np.exp(-np.arange(L) / (L * 0.35)) * rng.uniform(0.3, 1.0)
        out[i:i + L] += seg[:max(0, min(L, n - i))]
    return out * amp


# ------------------------------------------------------------------ score
def compose(dur, sections, hits, risers, crowd, fire):
    buf = np.zeros((n_of(dur) + SR, 2))
    for (t0, t1, level, ch) in sections:
        fr = CHORD[ch]
        root = NOTE[ch]
        add(buf, pad(fr, t1 - t0 + 0.4, 0.9 if level < 2 else 0.6), t0, 1.0)
        if level == 0:
            continue
        if level == 1:
            for k in np.arange(t0, t1 - 0.2, BEAT * 2):
                add(buf, kick(0.45, 100, 42, 0.55), k, 0.8)
                add(buf, hat(0.07, 0.35), k + BEAT, 0.45, 0.25)
            continue
        b = np.ceil(t0 / BAR) * BAR
        while b < t1 - 0.05:
            for beat in range(4):
                tb = b + beat * BEAT
                if tb >= t1 - 0.02:
                    break
                add(buf, kick(0.36, 130, 46, 1.0), tb, 0.9)
                if beat in (1, 3):
                    add(buf, clap(0.2, 1.0), tb, 0.42, 0.05)
                    add(buf, snare(0.16, 0.8), tb, 0.28, -0.1)
                steps = 4 if level >= 3 else 2
                for s in range(steps):
                    th = tb + s * BEAT / steps
                    if th < t1 - 0.02:
                        add(buf, hat(0.05, 0.7 if s % 2 else 0.4), th, 0.36 if s % 2 else 0.24, 0.2)
            for s in range(8):
                tt = b + s * BEAT / 2
                if tt >= t1 - 0.02:
                    break
                f = root * (2 if s % 4 == 3 else 1)
                add(buf, brass(f, 0.2, 0.9 if level >= 3 else 0.55, 1000), tt, 0.42)
            if level >= 3 and int(round(b / BAR)) % 2 == 0:
                add(buf, brass(fr[1], 0.5, 0.5, 3200), b, 0.3)
                add(buf, brass(fr[2], 0.5, 0.4, 3200), b, 0.22)
            b += BAR

    for (t, ch, g) in hits:
        add(buf, sub_boom(1.7, 1.0), t, 0.68 * g)
        add(buf, crash(2.0, 0.8), t, 0.26 * g)
        add(buf, brass(CHORD[ch][1], 0.9, 0.7, 2600), t, 0.26 * g)
        add(buf, whoosh(0.45, 1.0), t - 0.32, 0.18 * g)

    for (t, d) in risers:
        add(buf, riser(d, 0.55), t, 0.5)

    for (t0, t1) in crowd:
        n = n_of(t1 - t0)
        nz = lp(noise(n), 1100)
        t = tline(n)
        mod = 1 + 0.3 * np.sin(2 * np.pi * 0.23 * t) + 0.18 * np.sin(2 * np.pi * 0.5 * t + 1.1)
        e = np.minimum(1.0, t / 0.8) * np.minimum(1.0, np.maximum(0.0, (t1 - t0 - t) / 0.8))
        add(buf, nz * mod * e * 0.32, t0, 0.55)

    for (t, d, g) in fire:
        add(buf, firework(d, 0.9), t, 0.4 * g)
        add(buf, crackle(12, 0.6, 0.8), t + 0.2, 0.26 * g)
    return buf


def eq(buf, points):
    n = buf.shape[0]
    nfft = 1 << (n - 1).bit_length()
    f = np.fft.rfftfreq(nfft, 1.0 / SR)
    fx = np.array([p[0] for p in points], np.float64)
    db = np.array([p[1] for p in points], np.float64)
    g = 10 ** (np.interp(np.log(np.maximum(f, 1.0)), np.log(fx), db) / 20.0)
    out = np.empty_like(buf)
    for c in range(2):
        out[:, c] = np.fft.irfft(np.fft.rfft(buf[:, c], nfft) * g, nfft)[:n]
    return out


def reverb(buf, wet=0.14, tau=0.5):
    n = buf.shape[0]
    ir = rng.standard_normal(n_of(1.2)) * np.exp(-tline(n_of(1.2)) / tau)
    L = n + len(ir)
    nfft = 1 << (L - 1).bit_length()
    IRf = np.fft.rfft(ir, nfft)
    out = np.empty_like(buf)
    for c in range(2):
        out[:, c] = np.fft.irfft(np.fft.rfft(buf[:, c], nfft) * IRf, nfft)[:n] / np.sqrt(len(ir))
    return (1 - wet) * buf + wet * out


# ------------------------------------------------------------------ narration
def pcm16k(path):
    out = subprocess.run([FFMPEG, "-v", "error", "-i", path, "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(out, dtype=np.float32).astype(np.float64)


def speech_regions(path, rel=0.055, floor=0.006, gap=0.075):
    x = pcm16k(path)
    if x.size == 0:
        return [(0.0, 1.0)]
    hop = 160
    n = x.size // hop
    rms = box(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)), 3)
    act = rms > max(floor, rms.max() * rel)
    regs, i = [], 0
    while i < n:
        if act[i]:
            j = i
            while j < n and act[j]:
                j += 1
            regs.append([i * 0.01, j * 0.01])
            i = j
        else:
            i += 1
    if not regs:
        return [(0.0, x.size / 16000.0)]
    merged = [regs[0]]
    for r in regs[1:]:
        if r[0] - merged[-1][1] < gap:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return merged or regs


def split_regions(path, count):
    regs = speech_regions(path)
    while len(regs) > count:
        gaps = [(regs[i + 1][0] - regs[i][1], i) for i in range(len(regs) - 1)]
        _, i = min(gaps)
        regs[i:i + 2] = [[regs[i][0], regs[i + 1][1]]]
    if len(regs) < count:
        print("    ! %s -> %d regions (wanted %d)" % (os.path.basename(path), len(regs), count))
    return [(a, b) for (a, b) in regs]


def load_seg(path, count, idx, key):
    tag = os.path.join(SEG, "%s_%d.wav" % (key, idx))
    if not os.path.exists(tag):
        regs = split_regions(path, count)
        a, b = regs[min(idx, len(regs) - 1)]
        a = max(0.0, a - 0.05)
        b = b + 0.14
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", path, "-ss", "%.3f" % a, "-to", "%.3f" % b,
                        "-af", "highpass=f=80,acompressor=threshold=0.12:ratio=2.6:attack=8:"
                        "release=120,loudnorm=I=-15:TP=-1.5:LRA=9,afade=t=in:st=0:d=0.015",
                        "-ar", str(SR), "-ac", "1", tag], check=True)
    w = wave.open(tag, "rb")
    d = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768.0
    w.close()
    return d


TAKES = {
    "open": ("vo1_open.mp3", 3),
    "falcons": ("vo2_falcons.mp3", 3),
    "lions": ("vo3_lions.mp3", 3),
    "dolphins": ("vo4_dolphins.mp3", 3),
    "date": ("vo5_date.mp3", 2),
    "finale": ("vo6_finale.mp3", 2),
    "falcons_s": ("vo2b_falcons.mp3", 1),
    "lions_s": ("vo3b_lions.mp3", 1),
    "dolphins_s": ("vo4b_dolphins.mp3", 1),
}

# (take, segment, time, gain, count_override)
PLANS = {
    "master": (60.0, [
        ("open", 0, 1.35, 1.00, None),
        ("open", 1, 3.55, 1.00, None),
        ("falcons", 0, 10.55, 1.00, 1),
        ("lions", 0, 16.55, 1.00, 1),
        ("dolphins", 0, 22.55, 1.00, 1),
        ("date", 0, 47.25, 1.00, 1),
        ("finale", 0, 55.65, 1.00, None),
        ("finale", 1, 56.60, 1.10, None),
    ]),
    "promo30": (30.0, [
        ("open", 0, 1.10, 1.00, None),
        ("open", 1, 3.15, 1.00, None),
        ("falcons_s", 0, 7.10, 1.05, None),
        ("lions_s", 0, 10.10, 1.05, None),
        ("dolphins_s", 0, 13.10, 1.05, None),
        ("date", 0, 26.05, 1.00, 1),
        ("finale", 1, 28.85, 1.10, None),
    ]),
    "teaser15": (15.0, [
        ("open", 0, 1.00, 1.00, None),
        ("open", 1, 2.55, 1.00, None),
        ("falcons_s", 0, 4.30, 1.05, None),
        ("lions_s", 0, 6.30, 1.05, None),
        ("dolphins_s", 0, 8.30, 1.05, None),
        ("date", 0, 12.45, 1.00, 1),
    ]),
    "reel": (28.0, [
        ("open", 0, 1.05, 1.00, None),
        ("open", 1, 2.55, 1.00, None),
        ("falcons", 0, 5.70, 1.00, 1),
        ("lions", 0, 9.70, 1.00, 1),
        ("dolphins", 0, 13.70, 1.00, 1),
        ("date", 0, 19.80, 1.00, 1),
        ("finale", 0, 24.05, 1.00, None),
        ("finale", 1, 25.05, 1.10, None),
    ]),
}

SECTIONS = {
    "master": [(0, 1.2, 0, "Em"), (1.2, 7.8, 2, "Em"), (7.8, 10.2, 1, "C"),
               (10.2, 16.2, 2, "Em"), (16.2, 22.2, 2, "C"), (22.2, 28.2, 2, "G"),
               (28.2, 34.2, 3, "Em"), (34.2, 40.2, 3, "C"), (40.2, 46.2, 1, "Em"),
               (46.2, 55.2, 2, "G"), (55.2, 60, 3, "Em")],
    "promo30": [(0, 1.0, 0, "Em"), (1.0, 4.8, 2, "Em"), (4.8, 7.0, 1, "C"),
                (7.0, 16.0, 2, "Em"), (16.0, 22.0, 3, "C"), (22.0, 25.6, 1, "G"),
                (25.6, 30, 3, "Em")],
    "teaser15": [(0, 0.8, 0, "Em"), (0.8, 4.2, 2, "Em"), (4.2, 10.2, 2, "C"),
                 (10.2, 12.2, 3, "Em"), (12.2, 15, 2, "G")],
    "reel": [(0, 1.0, 0, "Em"), (1.0, 5.6, 2, "Em"), (5.6, 17.6, 2, "C"),
             (17.6, 19.4, 3, "Em"), (19.4, 23.4, 2, "G"), (23.4, 28, 3, "Em")],
}

HITS = {
    "master": [(1.2, "Em", 0.9), (3.4, "Em", 0.55), (5.6, "C", 0.6), (7.8, "C", 1.0),
               (10.2, "Em", 1.0), (16.2, "C", 0.9), (22.2, "G", 0.9), (28.2, "Em", 1.0),
               (31.2, "C", 0.6), (34.2, "C", 0.6), (37.2, "G", 0.6), (40.2, "Em", 1.0),
               (46.2, "G", 1.0), (55.2, "Em", 1.0)],
    "promo30": [(1.0, "Em", 0.9), (3.0, "Em", 0.5), (4.8, "C", 0.8), (7.0, "Em", 0.9),
                (10.0, "C", 0.7), (13.0, "G", 0.7), (16.0, "Em", 0.9), (22.0, "G", 0.8),
                (25.6, "Em", 1.0)],
    "teaser15": [(0.8, "Em", 0.8), (2.4, "Em", 0.5), (4.2, "C", 0.7), (10.2, "Em", 0.9),
                 (12.2, "Em", 1.0)],
    "reel": [(1.0, "Em", 0.9), (4.2, "Em", 0.7), (5.6, "C", 0.9), (9.6, "C", 0.7),
             (13.6, "G", 0.7), (19.4, "G", 0.9), (23.4, "Em", 1.0)],
}

RISERS = {
    "master": [(6.2, 1.6), (8.6, 1.6), (38.6, 1.6), (44.6, 1.6), (53.6, 1.6)],
    "promo30": [(3.2, 1.6), (5.6, 1.4), (24.0, 1.6)],
    "teaser15": [(2.6, 1.6), (11.0, 1.2)],
    "reel": [(3.0, 1.4), (17.8, 1.6), (22.0, 1.4)],
}

CROWD = {
    "master": [(1.2, 10.2), (28.2, 40.2), (55.2, 60.0)],
    "promo30": [(1.0, 7.0), (16.0, 22.0), (25.6, 30.0)],
    "teaser15": [(0.8, 10.2), (12.2, 15.0)],
    "reel": [(1.0, 5.6), (23.4, 28.0)],
}

FIRE = {
    "master": [(55.3, 1.4, 1.0), (56.3, 1.2, 0.8), (57.4, 1.2, 0.7), (58.6, 1.2, 0.7)],
    "promo30": [(25.7, 1.3, 0.9)],
    "teaser15": [(12.3, 1.2, 0.8)],
    "reel": [(23.5, 1.3, 0.9)],
}


def vo_bus(name):
    total = PLANS[name][0]
    buf = np.zeros((n_of(total) + SR // 2, 2))
    spans = []
    for (take, idx, t, g, cnt) in PLANS[name][1]:
        path, count = TAKES[take]
        n = count if cnt is None else cnt
        sig = load_seg(os.path.join(VO, path), n, idx, "%s_c%d" % (take, n))
        spans.append((t, t + len(sig) / SR, take, idx))
        if t + len(sig) / SR > total:
            sig = sig[:max(0, n_of(total - t) - n_of(0.05))]
        add(buf, sig, t, 0.95 * g)
    spans.sort()
    for i in range(len(spans) - 1):
        if spans[i][1] > spans[i + 1][0] + 0.06:
            print("    ! overlap %.2fs: %s#%d -> %s#%d" % (spans[i][1] - spans[i + 1][0],
                                                           spans[i][2], spans[i][3],
                                                           spans[i + 1][2], spans[i + 1][3]))
    return buf, total


def write_wav(x, path):
    w = wave.open(path, "wb")
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()


def measure_lufs(path):
    out = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", path,
                          "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[0-9.]+) LUFS", out)
    return float(m[-1]) if m else -16.0


def build(name):
    print("  %-8s score ..." % name)
    mus = compose(PLANS[name][0] + 0.5, SECTIONS[name], HITS[name], RISERS[name],
                  CROWD[name], FIRE[name])
    mus = eq(mus, EQ_CURVE)
    mus = reverb(mus, 0.15, 0.5)
    print("  %-8s narration ..." % name)
    vo, total = vo_bus(name)
    n = min(mus.shape[0], vo.shape[0])
    mus, vo = mus[:n], vo[:n]
    env = box(np.abs(vo).max(1), n_of(0.2))
    duck = 1.0 - 0.42 * np.clip(env / (env.max() + 1e-9) * 3.0, 0, 1)
    mus *= duck[:, None]
    mix = (mus * 0.85 + vo * 0.95)[:n_of(total)]
    fi, fo = n_of(0.25), n_of(1.0)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.2
    env = box(np.abs(mix).max(1), n_of(0.08))
    ref = float(np.percentile(env, 80)) + 1e-9
    comp = np.clip((ref / np.maximum(env, ref * 0.55)) ** 0.45, 0.55, 2.2)
    mix *= comp[:, None]
    mix /= max(np.abs(mix).max(), 1e-9)
    mix = np.tanh(mix * 1.35) / np.tanh(1.35) * 0.92
    out = os.path.join(OUT, "audio_%s.wav" % name)
    write_wav(mix, out)
    lufs = measure_lufs(out)
    g = 10 ** ((-14.0 - lufs) / 20.0)
    pk = np.abs(mix).max() * g
    if pk > 0.89:
        g *= 0.89 / pk
    write_wav(mix * g, out)
    print("  %-8s -> %s (%.1f LUFS -> %.1f LUFS)" % (name, out, lufs, measure_lufs(out)))


if __name__ == "__main__":
    for nm in (sys.argv[1:] if len(sys.argv) > 1 else ["master", "promo30", "teaser15", "reel"]):
        build(nm)

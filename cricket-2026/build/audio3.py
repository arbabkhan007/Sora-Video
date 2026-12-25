#!/usr/bin/env python3
"""
audio3.py - voice-first mix for the 60s Inter-House Cricket Tournament promo.

Every narration line is its own file. Lines are grouped into the brief's seven
scenes, time-compressed to fit the scene window, level-matched, placed, then the
score is dropped 7 dB under them.

usage: python3 build/audio3.py
"""
import os
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A

ROOT = A.ROOT
VO = os.path.join(ROOT, "assets", "audio")
OUT = os.path.join(ROOT, "output")
SEG = os.path.join(A.CACHE, "vo3")
os.makedirs(SEG, exist_ok=True)

SR = A.SR
TOTAL = 60.0
SEG_RMS = -18.5          # every line lands on the same speech level
SIG = "v1"

TAKES = {
    "s1a": "v3_s1a.mp3",
    "s1b": "v3_s1b.mp3",
    "s2a": "v3_s2a.mp3",
    "s2b": "v3_s2b.mp3",
    "s3a": "v3_s3a.mp3",
    "s3b": "v3_s3b.mp3",
    "s4a": "v3_s4a.mp3",
    "s4b": "v3_s4b.mp3",
    "s5a": "v3_s5a.mp3",
    "s5b": "v3_s5b.mp3",
    "s6a": "v3_s6a.mp3",
    "s6b": "v3_s6b.mp3",
    "s7a": "v3_s7a.mp3",
    "s7b": "v3_s7b.mp3",
}

# scene -> (start, must end by, [(line, gain)...], gap between lines)
SCENES = [
    (0.15, 8.40, [("s1a", 1.0), ("s1b", 1.02)], 0.16),
    (8.55, 13.95, [("s2a", 1.0), ("s2b", 1.04)], 0.14),
    (14.15, 23.95, [("s3a", 1.0), ("s3b", 1.06)], 0.14),
    (24.15, 33.95, [("s4a", 1.0), ("s4b", 1.06)], 0.14),
    (34.15, 43.95, [("s5a", 1.0), ("s5b", 1.06)], 0.14),
    (44.10, 52.90, [("s6a", 1.0), ("s6b", 1.08)], 0.14),
    (53.10, 59.10, [("s7a", 1.0), ("s7b", 1.06)], 0.12),
]

MAX_TEMPO = 1.32

# natural voice chain: warm low end, presence, tame sibilance, gentle compression,
# a very short room. No loudnorm - short clips cannot be measured by it.
VC = ("highpass=f=85,"
      "equalizer=f=160:t=q:w=1.1:g=2.0,"
      "equalizer=f=1200:t=q:w=1.4:g=0.9,"
      "equalizer=f=3100:t=q:w=1.6:g=1.7,"
      "equalizer=f=7200:t=q:w=1.2:g=-2.4,"
      "acompressor=threshold=0.08:ratio=2.4:attack=10:release=170:makeup=1.0,"
      "aecho=0.86:0.34:13|23:0.16|0.09")


def _read(path):
    w = wave.open(path, "rb")
    d = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768.0
    w.close()
    return d


def load(key):
    """trimmed + voiced + levelled line, cached."""
    tag = os.path.join(SEG, "%s_%s.wav" % (key, SIG))
    if not os.path.exists(tag):
        src = os.path.join(VO, TAKES[key])
        regs = A.speech_regions(src)
        a = max(0.0, regs[0][0] - 0.06)
        b = regs[-1][1] + 0.15
        subprocess.run([A.FFMPEG, "-y", "-v", "error", "-i", src, "-ss", "%.3f" % a,
                        "-to", "%.3f" % b, "-af", VC,
                        "-ar", str(SR), "-ac", "1", tag], check=True)
    d = _read(tag)
    fr = int(0.02 * SR)
    m = len(d) // fr
    r = np.sqrt((d[:m * fr].reshape(m, fr) ** 2).mean(1))
    act = r[r > max(1e-4, r.max() * 0.15)]
    if act.size:
        d = d * (10 ** (SEG_RMS / 20.0) / (np.median(act) + 1e-9))
    pk = np.abs(d).max()
    if pk > 0.96:
        d = d * (0.96 / pk)
    return d


def stretch(key, d, tempo):
    """time-compress a line (pitch preserved) when a scene script is long."""
    if abs(tempo - 1.0) < 0.012:
        return d
    tag = os.path.join(SEG, "%s_t%.3f.wav" % (key, tempo))
    if not os.path.exists(tag):
        tmp = os.path.join(SEG, "_raw_%s.wav" % key)
        A.write_wav(np.stack([d, d], 1), tmp)
        subprocess.run([A.FFMPEG, "-y", "-v", "error", "-i", tmp, "-af", "atempo=%.3f" % tempo,
                        "-ar", str(SR), "-ac", "1", tag], check=True)
        os.remove(tmp)
    return _read(tag)


def make_plan():
    segs = {k: load(k) for k in TAKES}
    cues, report = [], []
    for (t0, t1, lines, gap) in SCENES:
        nat = sum(len(segs[k]) / SR for k, _ in lines) + gap * (len(lines) - 1)
        tempo = min(MAX_TEMPO, max(1.0, nat / max(0.1, (t1 - t0))))
        t = t0
        for k, g in lines:
            d = stretch(k, segs[k], tempo)
            cues.append((k, t, g, d))
            t += len(d) / SR + gap
        report.append((lines[0][0], t0, t - gap, nat, tempo))
    return cues, report


def vo_bus():
    cues, report = make_plan()
    buf = np.zeros((A.n_of(TOTAL) + SR // 2, 2))
    spans = []
    for (k, t, g, d) in cues:
        A.add(buf, d, t, g)
        spans.append((t, t + len(d) / SR, k))
    spans.sort()
    for a, b in zip(spans, spans[1:]):
        if a[1] > b[0] + 0.02:
            print("    ! overlap %.2fs %s -> %s" % (a[1] - b[0], a[2], b[2]))
    for (k, t0, t1, nat, tempo) in report:
        print("    %-4s %.2f-%.2f  (natural %.2fs, tempo %.2f)" % (k, t0, t1, nat, tempo))
    return buf[:A.n_of(TOTAL)], spans


# ------------------------------------------------------------------ score
SECTIONS = [(0, 3.0, 0, "Em"), (3.0, 7.0, 2, "Em"), (7.0, 10.4, 3, "Em"),
            (10.4, 14.0, 1, "C"),
            (14.0, 16.6, 3, "Em"), (16.6, 24.0, 2, "Em"),
            (24.0, 26.6, 3, "C"), (26.6, 34.0, 2, "C"),
            (34.0, 36.6, 3, "G"), (36.6, 44.0, 2, "G"),
            (44.0, 53.0, 3, "Em"),
            (53.0, 56.0, 1, "C"), (56.0, 60.0, 3, "Em")]

HITS = [(3.0, "Em", 0.85), (7.0, "Em", 1.00), (10.4, "C", 0.55), (14.0, "Em", 1.00),
        (16.6, "Em", 0.85), (24.0, "C", 1.00), (26.6, "C", 0.85), (34.0, "G", 1.00),
        (36.6, "G", 0.85), (44.0, "Em", 1.00), (47.0, "Em", 0.60), (50.0, "G", 0.70),
        (53.0, "C", 1.00), (56.0, "Em", 1.00)]

RISERS = [(2.0, 1.2), (12.6, 1.4), (22.6, 1.4), (32.6, 1.4), (42.6, 1.4), (51.2, 1.8), (54.6, 1.0)]

CROWD = [(3.0, 7.0), (7.0, 14.0), (16.6, 24.0), (26.6, 34.0), (36.6, 44.0),
         (44.0, 53.0), (53.0, 56.0)]

FIRE = [(53.4, 1.3, 1.0), (55.0, 1.2, 0.8), (56.6, 1.3, 0.9), (58.0, 1.2, 0.8)]

MUS_TARGET = -28.0
DUCK_DB = -7.0
GAP_LIFT = 6.0


def measure(path):
    return A.measure_lufs(path)


def write(x, path):
    w = wave.open(path, "wb")
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    w.close()


def build():
    print("  score ...")
    mus = A.compose(TOTAL + 0.5, SECTIONS, HITS, RISERS, CROWD, FIRE)
    # heartbeat under the opening black
    for t in (0.30, 1.45, 2.60):
        A.add(mus, A.kick(0.55, 66, 36, 1.0), t, 0.62)
        A.add(mus, A.kick(0.40, 66, 36, 0.55), t + 0.22, 0.34)
    mus = A.eq(mus, A.EQ_CURVE)
    mus = A.reverb(mus, 0.13, 0.45)[:A.n_of(TOTAL)]

    print("  voice ...")
    vo, spans = vo_bus()

    tmp = os.path.join(OUT, "_mus3.wav")
    write(mus, tmp)
    m_lufs = measure(tmp)
    mus *= 10 ** ((MUS_TARGET - m_lufs) / 20.0)

    env = A.box(np.abs(vo).max(1), A.n_of(0.18))
    duck = 1.0 + (10 ** (DUCK_DB / 20.0) - 1.0) * np.clip(env / (env.max() + 1e-9) * 2.5, 0, 1)
    mus *= duck[:, None]

    n = A.n_of(TOTAL)
    pres = np.zeros(n)
    for a, b, _ in spans:
        pres[A.n_of(a):min(n, A.n_of(b))] = 1.0
    pres = np.clip(A.box(pres, A.n_of(0.34)), 0, 1)
    mus[:n] *= (10 ** ((GAP_LIFT * (1.0 - pres)) / 20.0))[:, None]

    mix = mus + vo
    mix = mix[:n]
    fi, fo = A.n_of(0.25), A.n_of(1.4)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.2
    mix /= max(np.abs(mix).max(), 1e-9)
    mix = np.tanh(mix * 1.35) / np.tanh(1.35) * 0.86

    out = os.path.join(OUT, "audio_final.wav")
    write(mix, out)
    lufs = measure(out)
    g = 10 ** ((-14.0 - lufs) / 20.0)
    pk = np.abs(mix).max() * g
    if pk > 0.86:
        g *= 0.86 / pk
    write(mix * g, out)

    vv, mm = vo * g, (mus * g)[:n]
    idx = []
    for a, b, _ in spans:
        i0, i1 = A.n_of(a + 0.10), min(n, A.n_of(b - 0.08))
        if i1 > i0:
            idx.extend(range(i0, i1))
    idx = np.array(sorted(set(idx)))

    def lvl(x, i):
        z = x[i]
        return 20 * np.log10(np.sqrt((z ** 2).mean()) + 1e-9)

    if len(idx):
        print("    in speech: voice %+.1f dB  music %+.1f dB  ->  voice/music %+.1f dB"
              % (lvl(vv, idx), lvl(mm, idx), lvl(vv, idx) - lvl(mm, idx)))
        sp = np.zeros(n)
        sp[idx] = 1.0
        sp = A.box(sp, A.n_of(0.05))
        rest = np.where(sp < 0.01)[0]
        if len(rest):
            print("    music only: %+.1f dB  ->  duck %.1f dB"
                  % (lvl(mm, rest), lvl(mm, rest) - lvl(mm, idx)))
    print("  final audio -> %s (%.1f LUFS, peak %.2f)" % (out, measure(out), np.abs(mix * g).max()))


if __name__ == "__main__":
    build()

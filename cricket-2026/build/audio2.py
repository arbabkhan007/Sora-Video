#!/usr/bin/env python3
"""
audio2.py - FINAL 60s mix: voice first, music well behind it.

Music sits around -27 LUFS while the announcer speaks (and ducks another 6 dB),
the voice is mastered to about -14 LUFS with a short natural room, so every word is
clear on phone speakers.

usage: python3 build/audio2.py
"""
import os
import re
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio as A          # synth voices, composer, helpers

ROOT = A.ROOT
VO = os.path.join(ROOT, "assets", "audio")
OUT = os.path.join(ROOT, "output")
SEG = os.path.join(A.CACHE, "vo2")
os.makedirs(SEG, exist_ok=True)

SR = A.SR
TOTAL = 60.0

# ---------------------------------------------------------------- narration
# one file per line: TTS merges sentences inside a single take, so every beat is
# its own clip and the timeline below decides where it lands.
TAKES = {
    "open1": "v2_open1.mp3",
    "open2": "v2_open2.mp3",
    "open3": "v2_open3.mp3",
    "falcons": "v2_falcons.mp3",
    "lions": "v2_lions.mp3",
    "dolphins": "v2_dolphins.mp3",
    "date1": "v2_date1.mp3",
    "date2": "v2_date2.mp3",
    "champ": "v2_final1.mp3",
    "begin": "v2_final3.mp3",
}

# natural-sounding voice chain: warm low end, tame sibilance, gentle compression,
# a very short room so it is not bone dry, then a fixed loudness
VC = ("highpass=f=85,"
      "equalizer=f=160:t=q:w=1.1:g=2.0,"
      "equalizer=f=1200:t=q:w=1.4:g=0.9,"
      "equalizer=f=3100:t=q:w=1.6:g=1.7,"
      "equalizer=f=7200:t=q:w=1.2:g=-2.4,"
      "acompressor=threshold=0.08:ratio=2.4:attack=10:release=170:makeup=1.0,"
      "aecho=0.86:0.34:13|23:0.16|0.09")
SIG = "v4"
SEG_RMS = -18.5      # every line lands on the same speech level


def load(key):
    tag = os.path.join(SEG, "%s_%s.wav" % (key, SIG))
    src = os.path.join(VO, TAKES[key])
    if not os.path.exists(tag):
        regs = A.speech_regions(src)
        a = max(0.0, regs[0][0] - 0.06)
        b = regs[-1][1] + 0.16
        subprocess.run([A.FFMPEG, "-y", "-v", "error", "-i", src, "-ss", "%.3f" % a,
                        "-to", "%.3f" % b, "-af", VC,
                        "-ar", str(SR), "-ac", "1", tag], check=True)
    w = wave.open(tag, "rb")
    d = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768.0
    w.close()
    # level every line to the same speech RMS: loudnorm cannot judge clips this short,
    # which left the one-line takes far quieter than the sentences.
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


def seq(segs, t0, keys, gap=0.16, gains=None):
    out, t = [], t0
    for i, k in enumerate(keys):
        g = 1.0 if gains is None else gains[i]
        out.append((k, t, g))
        t += len(segs[k]) / SR + gap
    return out


def make_plan(segs):
    cues = []
    cues += seq(segs, 2.32, ["open1", "open2", "open3"], 0.13, [1.00, 1.00, 1.02])
    cues += [("falcons", 10.70, 1.00), ("lions", 17.60, 1.00), ("dolphins", 24.60, 1.00)]
    cues += [("champ", 41.75, 1.00)]
    cues += seq(segs, 46.25, ["date1", "date2"], 0.16)
    fin = seq(segs, 0.0, ["open1", "open2", "begin"], 0.12, [1.00, 1.04, 1.10])
    fin_dur = fin[-1][1] + len(segs["begin"]) / SR
    off = min(54.80, 58.80 - fin_dur)
    cues += [(k, t + off, g) for (k, t, g) in fin]
    return cues


def vo_bus():
    segs = {k: load(k) for k in TAKES}
    cues = make_plan(segs)
    buf = np.zeros((A.n_of(TOTAL) + SR // 2, 2))
    spans = []
    for (k, t, g) in cues:
        sig = segs[k]
        spans.append((t, t + len(sig) / SR, k, g))
        A.add(buf, sig, t, g)
    spans.sort()
    for i in range(len(spans) - 1):
        if spans[i][1] > spans[i + 1][0] + 0.02:
            print("    ! overlap %.2fs %s -> %s" % (spans[i][1] - spans[i + 1][0],
                                                    spans[i][2], spans[i + 1][2]))
    print("    voice spans: " + ", ".join("%s %.2f-%.2f" % (k, a, b) for a, b, k, g in spans))
    return buf[:A.n_of(TOTAL)], spans


# ---------------------------------------------------------------- music
SECTIONS = [(0, 2.2, 0, "Em"), (2.2, 6.4, 2, "Em"), (6.4, 10.4, 1, "C"),
            (10.4, 17.4, 2, "Em"), (17.4, 24.4, 2, "C"), (24.4, 31.4, 2, "G"),
            (31.4, 36.4, 3, "Em"), (36.4, 41.4, 3, "C"), (41.4, 45.4, 2, "G"),
            (45.4, 54.4, 1, "C"), (54.4, 60, 3, "Em")]

HITS = [(2.2, "Em", 0.9), (6.4, "C", 0.8), (10.4, "Em", 1.0), (17.4, "C", 0.85),
        (24.4, "G", 0.85), (31.4, "Em", 1.0), (33.9, "Em", 0.5), (36.4, "C", 0.5),
        (38.9, "G", 0.5), (41.4, "G", 0.9), (45.4, "C", 1.0), (54.4, "Em", 1.0)]

RISERS = [(4.6, 1.6), (8.4, 1.6), (39.6, 1.6), (43.8, 1.6), (52.8, 1.6)]

CROWD = [(2.2, 10.4), (31.4, 41.4), (54.4, 60.0)]

FIRE = [(54.5, 1.4, 1.0), (55.4, 1.2, 0.8), (56.5, 1.2, 0.7), (57.6, 1.2, 0.7)]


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
    print("  music ...")
    mus = A.compose(TOTAL + 0.5, SECTIONS, HITS, RISERS, CROWD, FIRE)
    mus = A.eq(mus, A.EQ_CURVE)
    mus = A.reverb(mus, 0.13, 0.45)[:A.n_of(TOTAL)]

    print("  voice ...")
    vo, spans = vo_bus()

    tmp = os.path.join(OUT, "_mus.wav")
    write(mus, tmp)
    m_lufs = measure(tmp)
    # voice level target, music target, duck depth
    MUS_TARGET = -28.0
    DUCK_DB = -7.0
    GAP_LIFT = 6.0
    mg = 10 ** ((MUS_TARGET - m_lufs) / 20.0)
    mus *= mg

    # measured speech loudness for reporting
    vmask = np.zeros(A.n_of(TOTAL))
    for a, b, _, _ in spans:
        vmask[A.n_of(a):min(len(vmask), A.n_of(b))] = 1
    env = A.box(np.abs(vo).max(1), A.n_of(0.18))
    duck = 1.0 + (10 ** (DUCK_DB / 20.0) - 1.0) * np.clip(env / (env.max() + 1e-9) * 2.5, 0, 1)
    mus *= duck[:, None]

    # in the gaps the music is allowed to come forward again (never while the announcer
    # is talking), so the montage keeps trailer energy without ever fighting the voice
    n0 = A.n_of(TOTAL)
    pres = np.zeros(n0)
    for a, b, _, _ in spans:
        pres[A.n_of(a):min(n0, A.n_of(b))] = 1.0
    pres = np.clip(A.box(pres, A.n_of(0.34)), 0, 1)
    mus[:n0] *= (10 ** ((GAP_LIFT * (1.0 - pres)) / 20.0))[:, None]

    mix = mus * 1.0 + vo * 1.0
    n = A.n_of(TOTAL)
    mix = mix[:n]
    fi, fo = A.n_of(0.3), A.n_of(1.2)
    mix[:fi] *= np.linspace(0, 1, fi)[:, None]
    mix[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.2
    mix /= max(np.abs(mix).max(), 1e-9)
    mix = np.tanh(mix * 1.35) / np.tanh(1.35) * 0.93

    out = os.path.join(OUT, "audio_final.wav")
    write(mix, out)
    lufs = measure(out)
    g = 10 ** ((-14.0 - lufs) / 20.0)
    pk = np.abs(mix).max() * g
    if pk > 0.89:
        g *= 0.89 / pk
    write(mix * g, out)

    # report the balance in speech windows (real spans, not a percentile guess)
    vv = vo * g
    mm = (mus * g)[:n]
    idx = []
    for a, b, _, _ in spans:
        i0, i1 = A.n_of(a + 0.12), min(n, A.n_of(b - 0.10))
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

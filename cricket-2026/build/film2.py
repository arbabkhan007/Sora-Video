#!/usr/bin/env python3
"""
film2.py - FINAL 60s cricket film: voice-first cut, one deliverable only.

usage: python3 build/film2.py [stills|render]
"""
import os
import sys
import subprocess

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core as C

ROOT = C.ROOT
CACHE = C.CACHE
OUT = os.path.join(ROOT, "output")
os.makedirs(OUT, exist_ok=True)
PL = lambda n: os.path.join(ROOT, "assets", "plates", n + ".png")

FFMPEG = os.environ.get("FFMPEG") or (
    "/tmp/videoenv/node_modules/@ffmpeg-installer/linux-x64/ffmpeg"
    if os.path.exists("/tmp/videoenv/node_modules/@ffmpeg-installer/linux-x64/ffmpeg") else "ffmpeg")

SCHOOL = "THE EDUCATORS  \u00b7  ABDALI CAMPUS"
DATE = "30 DECEMBER 2026"
VENUE = "SAEED SPORTS CITY  \u00b7  LAHORE"

TEAMS = {
    "falcons": dict(num="TEAM 01", name=["FALCON", "STRIKERS"], grade="GRADE 8",
                    captain="Muhammad Arbab Khan", tag="STRIKE FAST. FLY HIGH. WIN BIG!",
                    plate="bowler", g="gold", accent=(1.00, 0.80, 0.22), glow=(1.0, 0.72, 0.20)),
    "lions": dict(num="TEAM 02", name=["LION", "KINGS"], grade="GRADES 9 & 10",
                  captain="Amir Rasheed", tag="RULE WITH COURAGE. ROAR FOR VICTORY!",
                  plate="celebration", g="red", accent=(1.00, 0.34, 0.20), glow=(1.0, 0.26, 0.12)),
    "dolphins": dict(num="TEAM 03", name=["DOLPHIN", "WARRIORS"], grade="GRADE 7",
                     captain="Rashid Ashiq", tag="RIDE THE WAVE. RULE THE GAME!",
                     plate="catch", g="green", accent=(0.30, 1.00, 0.58), glow=(0.16, 1.0, 0.52)),
}


class Film:
    def __init__(self, W=1920, H=1080, fps=24):
        self.W, self.H, self.fps = W, H, fps
        self.bank = C.Bank(3)
        self.grain = C.Grain(W, H)
        self.vig = C.vignette(W, H, 0.32, 2.3)
        self.streaks = C.Streaks(W, H)
        self.k = H / 1080.0
        self.cx = W / 2
        self._sp = {}

    # ---------------------------------------------------------------- type
    def fit(self, text, font, size, tracking, max_w):
        s = size
        while s > 12:
            sp = C.Sprite(text=text, font=font, size=int(s), tracking=tracking)
            if sp.w <= max_w:
                return int(s)
            s *= 0.94
        return int(s)

    def word(self, key, text, font=C.F_ANTON, size=120, tracking=0.01, fill="white",
             max_w=None, depth=0, outline=3, glow=16, glow_color=(1.0, 0.66, 0.18), italic=0.0):
        if key not in self._sp:
            s = self.fit(text, font, int(size * self.k), tracking, max_w) if max_w else int(size * self.k)
            self._sp[key] = C.Sprite(text=text, font=font, size=int(s), tracking=tracking,
                                     fill=fill, italic=italic, depth=depth, outline=outline,
                                     glow=glow, glow_color=glow_color)
        return self._sp[key]

    def crest(self, team):
        key = "crest_" + team
        if key not in self._sp:
            self._sp[key] = C.Sprite(image=Image.open(
                os.path.join(CACHE, "crest_%s.png" % team)).convert("RGBA"))
        return self._sp[key]

    def bg(self, name, zoom=1.05, cx=0.5, cy=0.5, g="night", dark=0.0, streak=0.0, t=0.0):
        p = self.bank(PL(name))
        a = np.asarray(p.view(self.W, self.H, zoom, cx, cy), np.float32) / 255.0
        a = C.grade(a, g)
        a = C.contrast(a, 1.06, 0.45)
        if dark:
            a *= (1 - dark)
        if streak:
            a = self.streaks.draw(a, t, streak)
        return C.bloom(a, 0.20, 0.62, 9.0)

    # ---------------------------------------------------------------- shots
    def sh_open(self, p, t, d):
        a = np.zeros((self.H, self.W, 3), np.float32)
        a[:] = np.array([0.010, 0.011, 0.016], np.float32)
        a = self.streaks.draw(a, t * 0.7, 0.50 * C.span(p, 0.0, 0.5), (1.0, 0.80, 0.45))
        k = self.word("o1", SCHOOL, C.F_BARLOW_B, 42, 0.42, "white", self.W * 0.8, glow=10)
        k.draw(a, self.cx, self.H * 0.478, alpha=C.span(p, 0.10, 0.5))
        rw = self.W * 0.14 * C.ease_out(C.span(p, 0.2, 0.8))
        C.bar(a, self.cx - rw / 2, self.H * 0.535, rw, 3, 0.85, (1.0, 0.80, 0.32))
        return C.flare(a, 0.5, 0.5, self.W * 0.28, (1.0, 0.78, 0.42), 0.22 * C.span(p, 0.1, 0.95))

    def sh_stadium(self, p, t, d):
        a = self.bg("stadium_night", 1.30 - 0.20 * C.ease_out(p), 0.5, 0.5, "night", 0.22, 0.18, t)
        w = self.word("s1", "THREE TEAMS.", C.F_ANTON, 152, 0.01, "white", self.W * 0.86,
                      depth=7, glow=18)
        w.draw(a, self.cx, self.H * 0.455, alpha=C.span(p, 0.02, 0.16),
               scale=C.lerp(1.18, 1.0, C.ease_out_back(C.span(p, 0.02, 0.32), 1.7)),
               sweep=C.span(p, 0.05, 0.5))
        k = self.word("s1k", "ONE TROPHY  \u00b7  ONE DAY", C.F_BARLOW_B, 40, 0.34, "white",
                      self.W * 0.7, glow=10)
        k.draw(a, self.cx, self.H * 0.585, alpha=C.span(p, 0.18, 0.4) * 0.95)
        return a

    def sh_trophy_intro(self, p, t, d):
        a = self.bg("trophy", 1.18 - 0.12 * C.ease_out(p), 0.5, 0.48, "victory", 0.12, 0.22, t)
        k = self.word("t0", "THE CUP AWAITS", C.F_BARLOW_B, 36, 0.46, "white", self.W * 0.7, glow=10)
        k.draw(a, self.cx, self.H * 0.185, alpha=C.span(p, 0.06, 0.28))
        w = self.word("t1", "WHO TAKES IT?", C.F_ANTON, 148, 0.01, "gold", self.W * 0.86,
                      depth=8, glow=24)
        w.draw(a, self.cx, self.H * 0.855, alpha=C.span(p, 0.10, 0.28),
               scale=C.lerp(1.18, 1.0, C.ease_out_back(C.span(p, 0.10, 0.38), 1.7)),
               sweep=C.span(p, 0.14, 0.66))
        return C.flare(a, 0.5, 0.40, self.W * 0.24, (1.0, 0.78, 0.36), 0.20)

    def sh_team(self, p, t, d, team):
        T = TEAMS[team]
        a = self.bg(T["plate"], 1.20 - 0.14 * C.ease_out(p), 0.42, 0.5, T["g"], 0.26, 0.20, t)
        xw = np.linspace(0, 1, self.W, dtype=np.float32)
        wsh = np.clip(1 - xw / 0.66, 0, 1) ** 1.3
        a = a * (1 - 0.62 * wsh[None, :, None]) + \
            np.array(T["accent"], np.float32) * (0.14 * wsh[None, :, None])

        cw = self.H * 0.42
        chh = cw * 2.0
        x0 = self.W - cw - self.W * 0.045
        cy = self.H * 0.50
        e = C.ease_out(p)
        cr = self.crest(team)
        cr.draw(a, x0 + cw / 2 + (1 - e) * self.W * 0.08, cy, alpha=C.span(p, 0.04, 0.26),
                scale=chh / cr.h)
        C.flare(a, (x0 + cw / 2) / self.W, 0.5, cw * 0.85, T["glow"], 0.28 * C.span(p, 0.04, 0.4))

        L = self.W * 0.085
        num = self.word("n" + team, T["num"], C.F_BARLOW_B, 36, 0.5, "white", glow=8)
        num.draw(a, L + num.w / 2, self.H * 0.225, alpha=C.span(p, 0.05, 0.24) * 0.9)
        n1 = self.word("a" + team, T["name"][0], C.F_ANTON, 132, 0.01, "gold", self.W * 0.44,
                       depth=7, glow=20, glow_color=T["glow"])
        n1.draw(a, L + n1.w / 2, self.H * 0.335, alpha=C.span(p, 0.07, 0.26),
                scale=C.lerp(1.12, 1.0, C.ease_out_back(C.span(p, 0.07, 0.33), 1.6)),
                sweep=C.span(p, 0.10, 0.5))
        n2 = self.word("b" + team, T["name"][1], C.F_ANTON, 132, 0.01, "white", self.W * 0.44,
                       depth=7, glow=18, glow_color=T["glow"])
        n2.draw(a, L + n2.w / 2, self.H * 0.470, alpha=C.span(p, 0.11, 0.30),
                scale=C.lerp(1.12, 1.0, C.ease_out_back(C.span(p, 0.11, 0.37), 1.6)),
                sweep=C.span(p, 0.14, 0.56))
        rw = self.W * 0.26 * C.ease_out(C.span(p, 0.18, 0.46))
        C.bar(a, L, self.H * 0.545, rw, 3, 0.9, T["accent"])

        grd = self.word("g" + team, T["grade"], C.F_BARLOW_B, 40, 0.36, "white", self.W * 0.36, glow=10)
        grd.draw(a, L + grd.w / 2, self.H * 0.625, alpha=C.span(p, 0.22, 0.40) * 0.95)

        cl = self.word("cl" + team, "CAPTAIN", C.F_BARLOW_B, 26, 0.52, "white", self.W * 0.2, glow=8)
        cl.draw(a, L + cl.w / 2, self.H * 0.700, alpha=C.span(p, 0.26, 0.44) * 0.75)
        cap = self.word("c" + team, T["captain"], C.F_ANTON, 60, 0.05, "white", self.W * 0.40,
                        depth=2, glow=14, glow_color=T["glow"])
        cap.draw(a, L + cap.w / 2, self.H * 0.762, alpha=min(1, C.span(p, 0.28, 0.46) * 1.1),
                 scale=C.lerp(1.06, 1.0, C.ease_out(C.span(p, 0.28, 0.52))),
                 sweep=C.span(p, 0.30, 0.66))
        tag = self.word("tg" + team, T["tag"], C.F_BARLOW_B, 32, 0.20, "white", self.W * 0.44,
                        glow=10)
        tag.draw(a, L + tag.w / 2, self.H * 0.855, alpha=C.span(p, 0.36, 0.56) * 0.95)
        return a

    def sh_action(self, p, t, d, plate, word, g="gold"):
        a = self.bg(plate, 1.16 - 0.12 * C.ease_out(p), 0.5, 0.5, g, 0.20, 0.28, t)
        y = np.linspace(0, 1, self.H, dtype=np.float32)[:, None]
        band = np.exp(-((y - 0.68) ** 2) / (2 * 0.11 ** 2))
        a *= (1 - 0.5 * band[..., None])
        w = self.word("act" + word, word, C.F_ANTON, 172, 0.02, "gold", self.W * 0.82, depth=9, glow=24)
        w.draw(a, self.cx, self.H * 0.70, alpha=C.span(p, 0.02, 0.16),
               scale=C.lerp(1.20, 1.0, C.ease_out_back(C.span(p, 0.02, 0.30), 1.7)),
               sweep=C.span(p, 0.05, 0.55))
        return a

    def sh_champion(self, p, t, d):
        a = self.bg("crowd", 1.22 - 0.12 * C.ease_out(p), 0.5, 0.52, "gold", 0.24, 0.22, t)
        k = self.word("ch0", "ONE DAY. ONE CUP.", C.F_BARLOW_B, 38, 0.4, "white", self.W * 0.7, glow=10)
        k.draw(a, self.cx, self.H * 0.235, alpha=C.span(p, 0.06, 0.28) * 0.9)
        w = self.word("ch1", "ONE CHAMPION.", C.F_ANTON, 156, 0.01, "gold", self.W * 0.88,
                      depth=8, glow=24)
        w.draw(a, self.cx, self.H * 0.560, alpha=C.span(p, 0.10, 0.28),
               scale=C.lerp(1.18, 1.0, C.ease_out_back(C.span(p, 0.10, 0.38), 1.7)),
               sweep=C.span(p, 0.14, 0.62))
        return C.flare(a, 0.5, 0.45, self.W * 0.26, (1.0, 0.78, 0.36), 0.18)

    def sh_announce(self, p, t, d):
        a = self.bg("pitch", 1.20 - 0.10 * C.ease_out(p), 0.5, 0.55, "night", 0.46, 0.20, t)
        pw = self.W * 0.86
        ph = self.H * 0.62
        py = self.H * 0.5
        top = py - ph / 2
        C.panel(a, self.cx, py, pw, ph, alpha=0.66 * C.span(p, 0.0, 0.10), radius=18)
        inner = pw * 0.9
        k = self.word("a0", SCHOOL, C.F_BARLOW_B, 34, 0.42, "white", inner * 0.95, glow=8)
        k.draw(a, self.cx, top + ph * 0.13, alpha=C.span(p, 0.05, 0.18) * 0.95)
        dd = self.word("a1", DATE, C.F_ANTON, 154, 0.02, "gold", inner, depth=9, glow=26)
        dd.draw(a, self.cx, top + ph * 0.335, alpha=C.span(p, 0.08, 0.22),
                scale=C.lerp(1.14, 1.0, C.ease_out_back(C.span(p, 0.08, 0.30), 1.7)),
                sweep=C.span(p, 0.12, 0.58))
        rw = inner * 0.84 * C.ease_out(C.span(p, 0.16, 0.38))
        C.bar(a, self.cx - rw / 2, top + ph * 0.445, rw, 3, 0.9, (1.0, 0.80, 0.32))
        v = self.word("a2", VENUE, C.F_BEBAS, 100, 0.10, "white", inner, depth=4, glow=14)
        v.draw(a, self.cx, top + ph * 0.595, alpha=C.span(p, 0.20, 0.36),
               scale=C.lerp(1.08, 1.0, C.ease_out_back(C.span(p, 0.20, 0.42), 1.5)),
               sweep=C.span(p, 0.26, 0.64))
        tt = self.word("a3", "THREE TEAMS  \u00b7  ONE TROPHY  \u00b7  ONE CHAMPION",
                       C.F_BARLOW_B, 34, 0.24, "white", inner * 0.95, glow=10)
        tt.draw(a, self.cx, top + ph * 0.755, alpha=C.span(p, 0.30, 0.46) * 0.95)
        return C.flare(a, 0.5, 0.36, self.W * 0.22, (1.0, 0.80, 0.40), 0.15)

    def sh_finale(self, p, t, d):
        a = self.bg("fireworks", 1.10 + 0.08 * C.ease_out(p), 0.5, 0.45, "victory", 0.16, 0.28, t)
        w = self.word("f0", "LET THE GAME BEGIN!", C.F_ANTON, 132, 0.01, "white", self.W * 0.88,
                      depth=7, glow=22)
        w.draw(a, self.cx, self.H * 0.205, alpha=C.span(p, 0.03, 0.18),
               scale=C.lerp(1.16, 1.0, C.ease_out_back(C.span(p, 0.03, 0.30), 1.7)),
               sweep=C.span(p, 0.06, 0.46))
        bh = self.H * 0.40
        gap = self.W * 0.024
        tot = sum(bh * (self.crest(h).w / self.crest(h).h) for h in TEAMS) + gap * 2
        x = self.cx - tot / 2
        for i, h in enumerate(TEAMS):
            cr = self.crest(h)
            s = bh / cr.h
            ww = cr.w * s
            ap = C.span(p, 0.14 + 0.05 * i, 0.30 + 0.05 * i)
            cr.draw(a, x + ww / 2, self.H * 0.565 + (1 - C.ease_out(ap)) * self.H * 0.03,
                    alpha=ap, scale=s)
            C.flare(a, (x + ww / 2) / self.W, 0.565, ww * 0.7, TEAMS[h]["glow"], 0.20 * ap)
            x += ww + gap
        yy = np.linspace(0, 1, self.H, dtype=np.float32)[:, None]
        scrim = np.clip((yy - 0.70) / 0.30, 0, 1) ** 1.3
        a *= (1 - 0.66 * scrim[..., None])
        s2 = self.word("f1", "30 DECEMBER 2026  \u00b7  SAEED SPORTS CITY, LAHORE", C.F_BARLOW_B,
                       38, 0.24, "white", self.W * 0.86, glow=12)
        s2.draw(a, self.cx, self.H * 0.842, alpha=C.span(p, 0.34, 0.54) * 1.0)
        k = self.word("f2", SCHOOL, C.F_BARLOW_B, 30, 0.42, "gold", self.W * 0.7, glow=10)
        k.draw(a, self.cx, self.H * 0.912, alpha=C.span(p, 0.40, 0.60) * 0.95)
        return C.flare(a, 0.5, 0.18, self.W * 0.24, (1.0, 0.84, 0.45), 0.18 * C.ease_out(p))


def shots():
    return [
        (0.0, 2.2, lambda f, p, t, d: f.sh_open(p, t, d)),
        (2.2, 4.2, lambda f, p, t, d: f.sh_stadium(p, t, d)),
        (6.4, 4.0, lambda f, p, t, d: f.sh_trophy_intro(p, t, d)),
        (10.4, 7.0, lambda f, p, t, d: f.sh_team(p, t, d, "falcons")),
        (17.4, 7.0, lambda f, p, t, d: f.sh_team(p, t, d, "lions")),
        (24.4, 7.0, lambda f, p, t, d: f.sh_team(p, t, d, "dolphins")),
        (31.4, 2.5, lambda f, p, t, d: f.sh_action(p, t, d, "pitch", "POWER")),
        (33.9, 2.5, lambda f, p, t, d: f.sh_action(p, t, d, "bowler", "PACE")),
        (36.4, 2.5, lambda f, p, t, d: f.sh_action(p, t, d, "batsman", "SKILL")),
        (38.9, 2.5, lambda f, p, t, d: f.sh_action(p, t, d, "celebration", "PASSION")),
        (41.4, 4.0, lambda f, p, t, d: f.sh_champion(p, t, d)),
        (45.4, 9.0, lambda f, p, t, d: f.sh_announce(p, t, d)),
        (54.4, 5.6, lambda f, p, t, d: f.sh_finale(p, t, d)),
    ]


def render(path, crf=20, maxrate="8M"):
    S = shots()
    total = S[-1][0] + S[-1][1]
    nframes = int(round(total * 24))
    film = Film()
    log = os.path.join(ROOT, "build", "ffmpeg_final.log")
    cmd = [FFMPEG, "-y", "-nostats", "-loglevel", "warning", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "24", "-i", "-", "-an",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
           "-maxrate", maxrate, "-bufsize", "16M", "-x264-params", "aq-mode=3",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
           "-movflags", "+faststart", path]
    errf = open(log, "wb")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=errf)
    for n in range(nframes):
        t = n / 24
        idx = len(S) - 1
        for i, (s, d, _) in enumerate(S):
            if t < s + d:
                idx = i
                break
        s, d, fn = S[idx]
        p = C.clamp((t - s) / d)
        frame = fn(film, p, t - s, d)
        lt = t - s
        if idx > 0 and lt < 0.09:
            frame = frame + (1 - lt / 0.09) * 0.30
        fade = 0.0
        if t < 0.6:
            fade = 1 - t / 0.6
        if t > total - 1.0:
            fade = (t - (total - 1.0)) / 1.0
        frame = np.clip(frame, 0, 1) * film.vig
        frame = film.grain(frame, n, 0.018)
        if fade > 0:
            frame = frame * (1 - fade)
        proc.stdin.write((np.clip(frame, 0, 1) * 255).astype(np.uint8).tobytes())
        if n % 24 == 0:
            sys.stdout.write("\r  final %5.1fs / %.1fs" % (t, total))
            sys.stdout.flush()
    proc.stdin.close()
    proc.wait()
    errf.close()
    if proc.returncode != 0:
        print("\nffmpeg error:\n" + open(log, "rb").read().decode("utf-8", "ignore")[-2000:])
        raise SystemExit(1)
    print("\r  done: %s" % path)


def stills():
    S = shots()
    film = Film(640, 360, 24)
    ts = [1.0, 3.0, 7.5, 12.0, 19.0, 26.0, 32.0, 40.0, 43.5, 47.0, 50.0, 57.0]
    tiles = []
    for t in ts:
        idx = len(S) - 1
        for i, (s, d, _) in enumerate(S):
            if t < s + d:
                idx = i
                break
        s, d, fn = S[idx]
        p = C.clamp((t - s) / d)
        a = fn(film, p, t - s, d)
        a = np.clip(a, 0, 1) * film.vig
        a = film.grain(a, int(t * 24), 0.018)
        tiles.append(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)))
    tw, th = 480, 270
    sheet = Image.new("RGB", (tw * 4, th * 3))
    for i, im in enumerate(tiles):
        sheet.paste(im.resize((tw, th), Image.LANCZOS), ((i % 4) * tw, (i // 4) * th))
    out = os.path.join(ROOT, "build", "qc_final.png")
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        stills()
    else:
        render(os.path.join(OUT, "Cricket2026_FINAL_60s_16x9.mp4"))

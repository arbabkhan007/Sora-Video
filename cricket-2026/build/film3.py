#!/usr/bin/env python3
"""
film3.py - Inter-House Cricket Tournament 2026, official 60s promo.

Seven scenes exactly as briefed:
  S1 00:00-00:07  grand opening (dark -> stadium reveal, drone push, ball to camera)
  S2 00:07-00:14  one ground / three teams / one champion + date + venue
  S3 00:14-00:24  FALCON STRIKERS
  S4 00:24-00:34  LION KINGS
  S5 00:34-00:44  DOLPHIN WARRIORS
  S6 00:44-00:53  the battle montage
  S7 00:53-01:00  trophy, fireworks, end card

usage: python3 build/film3.py stills [4k|1440|1080]
       python3 build/film3.py render [4k|1440|1080]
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

SCHOOL_A = "THE EDUCATORS"
SCHOOL_B = "ABDALI CAMPUS"
TITLE_A = "INTER-HOUSE"
TITLE_B = "CRICKET TOURNAMENT"
YEAR = "2026"
DATE = "30 DECEMBER 2026"
DAY = "WEDNESDAY"
VENUE = "SAEED SPORTS CITY"
GOLD = (1.00, 0.80, 0.24)

TEAMS = {
    "falcons": dict(num="TEAM 01", grade="GRADE 8", name=["FALCON", "STRIKERS"],
                    captain="MUHAMMAD ARBAB KHAN",
                    tag="STRIKE FAST. FLY HIGH. WIN BIG!",
                    plate="bowler", g="gold",
                    accent=(1.00, 0.80, 0.22), glow=(1.0, 0.72, 0.20)),
    "lions": dict(num="TEAM 02", grade="GRADES 9 & 10", name=["LION", "KINGS"],
                  captain="AMER RASHEED",
                  tag="RULE WITH COURAGE. ROAR FOR VICTORY!",
                  plate="celebration", g="red",
                  accent=(1.00, 0.34, 0.20), glow=(1.0, 0.26, 0.12)),
    "dolphins": dict(num="TEAM 03", grade="GRADE 7", name=["DOLPHIN", "WARRIORS"],
                     captain="RASHID ASHIQ",
                     tag="RIDE THE WAVE. RULE THE GAME!",
                     plate="catch", g="green",
                     accent=(0.30, 1.00, 0.58), glow=(0.16, 1.0, 0.52)),
}


class Film:
    def __init__(self, W=1920, H=1080, fps=24):
        self.W, self.H, self.fps = W, H, fps
        self.bank = C.Bank(3)
        self.grain = C.Grain(W, H)
        self.vig = C.vignette(W, H, 0.34, 2.3)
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

    def bg(self, name, zoom=1.05, cx=0.5, cy=0.5, g="night", dark=0.0, streak=0.0, t=0.0,
           shake=0.0):
        if shake:
            cx += np.sin(t * 61.0) * 0.006 * shake
            cy += np.cos(t * 47.0) * 0.006 * shake
        p = self.bank(PL(name))
        a = np.asarray(p.view(self.W, self.H, zoom, cx, cy), np.float32) / 255.0
        a = C.grade(a, g)
        a = C.contrast(a, 1.07, 0.44)
        if dark:
            a *= (1 - dark)
        if streak:
            a = self.streaks.draw(a, t, streak, (1.0, 0.78, 0.45))
        return C.bloom(a, 0.22, 0.60, 9.0)

    def ball(self, a, cx, cy, r, alpha=1.0, color=(0.46, 0.09, 0.05)):
        """procedural cricket ball: lambert shading, specular, seam."""
        H, W = a.shape[:2]
        x0, x1 = int(max(0, cx - r)), int(min(W, cx + r + 1))
        y0, y1 = int(max(0, cy - r)), int(min(H, cy + r + 1))
        if x1 <= x0 or y1 <= y0:
            return a
        sub = a[y0:y1, x0:x1]
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        nx, ny = (xx - cx) / r, (yy - cy) / r
        d = np.sqrt(nx * nx + ny * ny)
        mask = np.clip((1.0 - d) * max(2.0, 900.0 / max(r, 1)), 0, 1)[..., None] * alpha
        shade = np.clip(0.30 + 0.95 * (0.55 - 0.55 * (nx * 0.55 + ny * 0.62)), 0, 1.6)
        col = np.array(color, np.float32)[None, None, :] * shade[..., None]
        spec = np.clip(1.0 - 2.6 * np.sqrt((nx + 0.34) ** 2 + (ny + 0.40) ** 2), 0, 1) ** 2
        col = col + spec[..., None] * np.array([1.0, 0.92, 0.82], np.float32)
        seam = np.abs(nx * 0.72 - ny * 0.69) < 0.040
        col = np.where(seam[..., None], col * 0.45 + np.array([0.90, 0.84, 0.70], np.float32) * 0.34,
                       col)
        a[y0:y1, x0:x1] = sub * (1 - mask) + np.clip(col, 0, 1) * mask
        return a

    # ---------------------------------------------------------------- shots
    def sh_open_dark(self, p, t, d):
        a = np.zeros((self.H, self.W, 3), np.float32)
        a[:] = np.array([0.008, 0.009, 0.013], np.float32)
        a = self.streaks.draw(a, t * 0.6, 0.42 * C.span(p, 0.0, 0.55), GOLD)
        ka = C.span(p, 0.14, 0.42)
        k = self.word("o1", SCHOOL_A, C.F_BARLOW_B, 54, 0.46, "white", self.W * 0.8, glow=12)
        k.draw(a, self.cx, self.H * 0.430, alpha=ka)
        kb = self.word("o2", SCHOOL_B, C.F_BARLOW_B, 54, 0.46, "gold", self.W * 0.8, glow=14)
        kb.draw(a, self.cx, self.H * 0.505, alpha=C.span(p, 0.26, 0.52))
        rw = self.W * 0.12 * C.ease_out(C.span(p, 0.30, 0.70))
        C.bar(a, self.cx - rw / 2, self.H * 0.565, rw, 3 * self.k, 0.9, GOLD)
        pp = self.word("o3", "PROUDLY PRESENTS", C.F_BARLOW_B, 30, 0.62, "white", self.W * 0.6, glow=8)
        pp.draw(a, self.cx, self.H * 0.640, alpha=C.span(p, 0.48, 0.80) * 0.92)
        pulse = 1.0 + 0.05 * np.sin(t * 6.0)
        a = C.flare(a, 0.5, 0.5, self.W * 0.26 * pulse, (1.0, 0.76, 0.40), 0.16 * C.span(p, 0.1, 0.9))
        return a

    def sh_open_stadium(self, p, t, d):
        a = self.bg("stadium_night", 1.38 - 0.30 * C.ease_out(p), 0.5, 0.52, "night", 0.26, 0.24, t)
        e = C.ease_out(p)
        k = self.word("s0", SCHOOL_A + "  \u00b7  " + SCHOOL_B, C.F_BARLOW_B, 32, 0.42,
                      "white", self.W * 0.8, glow=10)
        k.draw(a, self.cx, self.H * 0.185, alpha=C.span(p, 0.06, 0.24) * 0.95)
        ta = self.word("s1", TITLE_A, C.F_BARLOW_B, 60, 0.44, "gold", self.W * 0.8, glow=14)
        ta.draw(a, self.cx, self.H * 0.290, alpha=C.span(p, 0.12, 0.30),
                scale=C.lerp(1.10, 1.0, C.ease_out(C.span(p, 0.12, 0.42))))
        tb = self.word("s2", TITLE_B, C.F_ANTON, 118, 0.02, "white", self.W * 0.90, depth=7, glow=20)
        tb.draw(a, self.cx, self.H * 0.408, alpha=C.span(p, 0.18, 0.34),
                scale=C.lerp(1.16, 1.0, C.ease_out_back(C.span(p, 0.18, 0.46), 1.6)),
                sweep=C.span(p, 0.22, 0.62))
        yr = self.word("s3", YEAR, C.F_ANTON, 142, 0.10, "gold", self.W * 0.6, depth=9, glow=26)
        yr.draw(a, self.cx, self.H * 0.600, alpha=C.span(p, 0.30, 0.48),
                scale=C.lerp(1.20, 1.0, C.ease_out_back(C.span(p, 0.30, 0.58), 1.7)),
                sweep=C.span(p, 0.36, 0.76))
        # ball flying at the lens for the cut into scene 2
        if p > 0.74:
            q = (p - 0.74) / 0.26
            r = self.H * (0.028 + 0.085 * q ** 1.35)
            bx = self.W * C.lerp(0.615, 0.545, q)
            by = self.H * C.lerp(0.790, 0.545, q)
            for i in range(4, 0, -1):
                a = self.ball(a, bx + i * 26 * self.k, by + i * 34 * self.k, r * 0.62,
                              alpha=0.16 * C.span(q, 0.05, 0.5))
            a = self.ball(a, bx, by, r, alpha=C.span(q, 0.02, 0.22) * 0.98)
            a = C.flare(a, bx / self.W, by / self.H, r * 2.6, (1.0, 0.80, 0.46),
                        0.20 * C.span(q, 0.02, 0.4))
        return C.flare(a, 0.5, 0.5, self.W * 0.30, (1.0, 0.78, 0.42), 0.22 * C.span(p, 0.05, 0.4))

    def sh_three_lines(self, p, t, d):
        a = self.bg("batsman", 1.22 - 0.14 * C.ease_out(p), 0.5, 0.5, "gold", 0.30, 0.18, t)
        L = self.W * 0.085
        rows = [("ONE GROUND.", 0.14, "white", 0.400),
                ("THREE TEAMS.", 0.46, "gold", 0.500),
                ("ONE CHAMPION.", 0.74, "white", 0.600)]
        for i, (txt, at, col, y) in enumerate(rows):
            w = self.word("tl%d" % i, txt, C.F_ANTON, 96, 0.02, col, self.W * 0.80,
                          depth=5, glow=18)
            w.draw(a, L + w.w / 2, self.H * y, alpha=C.span(p, at, at + 0.14),
                   scale=C.lerp(1.10, 1.0, C.ease_out_back(C.span(p, at, at + 0.28), 1.6)),
                   sweep=C.span(p, at + 0.02, at + 0.34))
        return a

    def sh_date(self, p, t, d):
        a = self.bg("pitch", 1.20 - 0.10 * C.ease_out(p), 0.5, 0.55, "night", 0.52, 0.16, t)
        pw, ph = self.W * 0.90, self.H * 0.58
        py = self.H * 0.50
        top = py - ph / 2
        C.panel(a, self.cx, py, pw, ph, alpha=0.70 * C.span(p, 0.0, 0.10), radius=18 * self.k)
        k = self.word("d0", SCHOOL_A + "  \u00b7  " + SCHOOL_B, C.F_BARLOW_B, 30, 0.42,
                      "white", pw * 0.9, glow=8)
        k.draw(a, self.cx, top + ph * 0.135, alpha=C.span(p, 0.04, 0.18) * 0.92)
        dd = self.word("d1", DATE, C.F_ANTON, 138, 0.03, "gold", pw * 0.92, depth=8, glow=26)
        dd.draw(a, self.cx, top + ph * 0.320, alpha=C.span(p, 0.08, 0.22),
                scale=C.lerp(1.14, 1.0, C.ease_out_back(C.span(p, 0.08, 0.30), 1.7)),
                sweep=C.span(p, 0.12, 0.56))
        dy = self.word("d2", DAY, C.F_BARLOW_B, 54, 0.62, "white", pw * 0.6, glow=12)
        dy.draw(a, self.cx, top + ph * 0.500, alpha=C.span(p, 0.18, 0.34))
        rw = pw * 0.70 * C.ease_out(C.span(p, 0.22, 0.44))
        C.bar(a, self.cx - rw / 2, top + ph * 0.590, rw, 3 * self.k, 0.9, GOLD)
        v = self.word("d3", VENUE, C.F_BEBAS, 104, 0.12, "white", pw * 0.9, depth=4, glow=16)
        v.draw(a, self.cx, top + ph * 0.735, alpha=C.span(p, 0.26, 0.42),
               scale=C.lerp(1.08, 1.0, C.ease_out_back(C.span(p, 0.26, 0.48), 1.5)),
               sweep=C.span(p, 0.30, 0.66))
        return C.flare(a, 0.5, 0.36, self.W * 0.22, (1.0, 0.80, 0.40), 0.14)

    def sh_team_slam(self, p, t, d, team):
        T = TEAMS[team]
        a = self.bg(T["plate"], 1.26 - 0.16 * C.ease_out(p), 0.5, 0.46, T["g"], 0.40, 0.30, t)
        a = self.streaks.draw(a, t * 1.4, 0.30 * C.span(p, 0.0, 0.4), T["accent"])
        nb = self.word("sn" + team, T["num"] + "   \u00b7   " + T["grade"], C.F_BARLOW_B, 34, 0.46,
                       "white", self.W * 0.8, glow=10)
        nb.draw(a, self.cx, self.H * 0.300, alpha=C.span(p, 0.04, 0.20) * 0.95)
        n1 = self.word("sa" + team, T["name"][0], C.F_ANTON, 172, 0.015, "gold", self.W * 0.88,
                       depth=10, glow=28, glow_color=T["glow"])
        n1.draw(a, self.cx, self.H * 0.455, alpha=C.span(p, 0.02, 0.14),
                scale=C.lerp(1.24, 1.0, C.ease_out_back(C.span(p, 0.02, 0.26), 1.8)),
                sweep=C.span(p, 0.06, 0.50))
        n2 = self.word("sb" + team, T["name"][1], C.F_ANTON, 172, 0.015, "white", self.W * 0.88,
                       depth=10, glow=24, glow_color=T["glow"])
        n2.draw(a, self.cx, self.H * 0.625, alpha=C.span(p, 0.12, 0.26),
                scale=C.lerp(1.24, 1.0, C.ease_out_back(C.span(p, 0.12, 0.38), 1.8)),
                sweep=C.span(p, 0.16, 0.62))
        return C.flare(a, 0.5, 0.54, self.W * 0.34, T["glow"], 0.26 * C.span(p, 0.0, 0.5))

    def sh_team_card(self, p, t, d, team):
        T = TEAMS[team]
        a = self.bg(T["plate"], 1.20 - 0.13 * C.ease_out(p), 0.42, 0.5, T["g"], 0.30, 0.18, t)
        xw = np.linspace(0, 1, self.W, dtype=np.float32)
        wsh = np.clip(1 - xw / 0.68, 0, 1) ** 1.25
        a = a * (1 - 0.64 * wsh[None, :, None]) + \
            np.array(T["accent"], np.float32) * (0.13 * wsh[None, :, None])

        cr = self.crest(team)
        chh = self.H * 0.52
        cww = chh * cr.w / cr.h
        x1 = self.W * 0.952
        cxc = x1 - cww / 2
        e = C.ease_out(C.span(p, 0.0, 0.22))
        cr.draw(a, cxc + (1 - e) * self.W * 0.07, self.H * 0.50, alpha=C.span(p, 0.02, 0.22),
                scale=chh / cr.h)
        C.flare(a, cxc / self.W, 0.5, cww * 0.80, T["glow"], 0.26 * C.span(p, 0.04, 0.40))

        L = self.W * 0.085
        num = self.word("n" + team, T["num"], C.F_BARLOW_B, 36, 0.50, "white", glow=8)
        num.draw(a, L + num.w / 2, self.H * 0.205, alpha=C.span(p, 0.04, 0.20) * 0.92)
        n1 = self.word("a" + team, T["name"][0], C.F_ANTON, 130, 0.01, "gold", self.W * 0.42,
                       depth=7, glow=20, glow_color=T["glow"])
        n1.draw(a, L + n1.w / 2, self.H * 0.315, alpha=C.span(p, 0.06, 0.22),
                scale=C.lerp(1.10, 1.0, C.ease_out_back(C.span(p, 0.06, 0.30), 1.6)),
                sweep=C.span(p, 0.08, 0.46))
        n2 = self.word("b" + team, T["name"][1], C.F_ANTON, 130, 0.01, "white", self.W * 0.42,
                       depth=7, glow=18, glow_color=T["glow"])
        n2.draw(a, L + n2.w / 2, self.H * 0.450, alpha=C.span(p, 0.10, 0.26),
                scale=C.lerp(1.10, 1.0, C.ease_out_back(C.span(p, 0.10, 0.34), 1.6)),
                sweep=C.span(p, 0.13, 0.52))
        rw = self.W * 0.25 * C.ease_out(C.span(p, 0.16, 0.42))
        C.bar(a, L, self.H * 0.522, rw, 3 * self.k, 0.9, T["accent"])

        grd = self.word("g" + team, T["grade"], C.F_BARLOW_B, 44, 0.36, "white", self.W * 0.36, glow=12)
        grd.draw(a, L + grd.w / 2, self.H * 0.600, alpha=C.span(p, 0.20, 0.36))
        cl = self.word("cl" + team, "CAPTAIN", C.F_BARLOW_B, 26, 0.54, "white", self.W * 0.2, glow=8)
        cl.draw(a, L + cl.w / 2, self.H * 0.678, alpha=C.span(p, 0.24, 0.40) * 0.78)
        cap = self.word("c" + team, T["captain"], C.F_ANTON, 62, 0.05, "white", self.W * 0.44,
                        depth=2, glow=15, glow_color=T["glow"])
        cap.draw(a, L + cap.w / 2, self.H * 0.742, alpha=min(1, C.span(p, 0.26, 0.42) * 1.15),
                 scale=C.lerp(1.06, 1.0, C.ease_out(C.span(p, 0.26, 0.50))),
                 sweep=C.span(p, 0.28, 0.62))
        tag = self.word("tg" + team, T["tag"], C.F_BARLOW_B, 32, 0.20, "white", self.W * 0.44, glow=10)
        tag.draw(a, L + tag.w / 2, self.H * 0.842, alpha=C.span(p, 0.34, 0.54) * 0.96)
        return a

    def sh_slogan(self, p, t, d, plate, line1, line2, g="gold", shake=0.0):
        a = self.bg(plate, 1.18 - 0.12 * C.ease_out(p), 0.5, 0.5, g, 0.26, 0.30, t, shake=shake)
        y = np.linspace(0, 1, self.H, dtype=np.float32)[:, None]
        band = np.exp(-((y - 0.70) ** 2) / (2 * 0.13 ** 2))
        a *= (1 - 0.46 * band[..., None])
        w1 = self.word("k1" + line1, line1, C.F_ANTON, 126, 0.02, "white", self.W * 0.86,
                       depth=8, glow=22)
        w1.draw(a, self.cx, self.H * 0.640, alpha=C.span(p, 0.02, 0.16),
                scale=C.lerp(1.18, 1.0, C.ease_out_back(C.span(p, 0.02, 0.28), 1.7)),
                sweep=C.span(p, 0.05, 0.45))
        w2 = self.word("k2" + line2, line2, C.F_ANTON, 126, 0.02, "gold", self.W * 0.86,
                       depth=8, glow=26)
        w2.draw(a, self.cx, self.H * 0.775, alpha=C.span(p, 0.10, 0.26),
                scale=C.lerp(1.18, 1.0, C.ease_out_back(C.span(p, 0.10, 0.34), 1.7)),
                sweep=C.span(p, 0.13, 0.55))
        return a

    def sh_three_short(self, p, t, d):
        a = self.bg("celebration", 1.20 - 0.12 * C.ease_out(p), 0.5, 0.5, "gold", 0.34, 0.26, t)
        L = self.cx
        rows = [("THREE TEAMS.", 0.04, "white", 0.380),
                ("ONE DREAM.", 0.22, "gold", 0.500),
                ("ONE CHAMPION.", 0.40, "white", 0.620)]
        for i, (txt, at, col, y) in enumerate(rows):
            w = self.word("ts%d" % i, txt, C.F_ANTON, 104, 0.02, col, self.W * 0.8,
                          depth=6, glow=20)
            w.draw(a, L, self.H * y, alpha=C.span(p, at, at + 0.14),
                   scale=C.lerp(1.12, 1.0, C.ease_out_back(C.span(p, at, at + 0.26), 1.6)),
                   sweep=C.span(p, at + 0.02, at + 0.30))
        return a

    def sh_trophy_final(self, p, t, d):
        a = self.bg("trophy", 1.30 - 0.20 * C.ease_out(p), 0.5, 0.44, "victory", 0.10, 0.26, t)
        k = self.word("t0", TITLE_A + "  \u00b7  " + TITLE_B, C.F_BARLOW_B, 34, 0.46, "white",
                      self.W * 0.8, glow=10)
        k.draw(a, self.cx, self.H * 0.180, alpha=C.span(p, 0.06, 0.24) * 0.92)
        yy = np.linspace(0, 1, self.H, dtype=np.float32)[:, None]
        scrim = np.clip((yy - 0.62) / 0.38, 0, 1) ** 1.3
        a *= (1 - 0.80 * scrim[..., None])
        dt = self.word("t1", DATE + "  \u00b7  " + DAY, C.F_BARLOW_B, 50, 0.30, "gold",
                       self.W * 0.86, glow=16)
        dt.draw(a, self.cx, self.H * 0.800, alpha=C.span(p, 0.16, 0.34),
                scale=C.lerp(1.06, 1.0, C.ease_out(C.span(p, 0.16, 0.42))))
        vn = self.word("t2", VENUE, C.F_BEBAS, 84, 0.16, "white", self.W * 0.8, depth=4, glow=16)
        vn.draw(a, self.cx, self.H * 0.892, alpha=C.span(p, 0.24, 0.42),
                sweep=C.span(p, 0.28, 0.66))
        fl = C.flare(a, 0.5, 0.42, self.W * 0.26, (1.0, 0.80, 0.40), 0.20 + 0.06 * np.sin(t * 5.0))
        return fl

    def sh_endcard(self, p, t, d):
        a = self.bg("fireworks", 1.16 + 0.06 * C.ease_out(p), 0.5, 0.5, "victory", 0.44, 0.22, t)
        pw, ph = self.W * 0.86, self.H * 0.82
        C.panel(a, self.cx, self.H * 0.50, pw, ph, alpha=0.80 * C.span(p, 0.0, 0.12), radius=20 * self.k)
        top = self.H * 0.50 - ph / 2
        k = self.word("e0", SCHOOL_A + "  \u00b7  " + SCHOOL_B, C.F_BARLOW_B, 38, 0.36, "gold",
                      pw * 0.86, glow=16)
        k.draw(a, self.cx, top + ph * 0.135, alpha=C.span(p, 0.04, 0.20))
        t1 = self.word("e1", "INTER-HOUSE CRICKET TOURNAMENT", C.F_ANTON, 92, 0.02, "white",
                       pw * 0.94, depth=5, glow=18)
        t1.draw(a, self.cx, top + ph * 0.285, alpha=C.span(p, 0.10, 0.26),
                scale=C.lerp(1.08, 1.0, C.ease_out_back(C.span(p, 0.10, 0.32), 1.6)),
                sweep=C.span(p, 0.14, 0.52))
        y = self.word("e2", YEAR, C.F_ANTON, 132, 0.10, "gold", pw * 0.5, depth=8, glow=26)
        y.draw(a, self.cx, top + ph * 0.435, alpha=C.span(p, 0.18, 0.34),
               scale=C.lerp(1.14, 1.0, C.ease_out_back(C.span(p, 0.18, 0.40), 1.7)),
               sweep=C.span(p, 0.22, 0.60))
        dt = self.word("e3", DATE + "   |   " + DAY, C.F_BARLOW_B, 50, 0.26, "white",
                       pw * 0.9, glow=14)
        dt.draw(a, self.cx, top + ph * 0.585, alpha=C.span(p, 0.28, 0.44))
        vn = self.word("e4", VENUE, C.F_BEBAS, 76, 0.18, "white", pw * 0.9, depth=3, glow=14)
        vn.draw(a, self.cx, top + ph * 0.690, alpha=C.span(p, 0.34, 0.50),
                sweep=C.span(p, 0.38, 0.70))
        rw = pw * 0.55 * C.ease_out(C.span(p, 0.40, 0.60))
        C.bar(a, self.cx - rw / 2, top + ph * 0.770, rw, 3 * self.k, 0.9, GOLD)
        lb = self.word("e5", "LET THE GAME BEGIN!", C.F_ANTON, 92, 0.025, "gold", pw * 0.86,
                       depth=7, glow=28)
        lb.draw(a, self.cx, top + ph * 0.880, alpha=C.span(p, 0.50, 0.70),
                scale=C.lerp(1.16, 1.0, C.ease_out_back(C.span(p, 0.50, 0.74), 1.7)),
                sweep=C.span(p, 0.56, 0.92))
        return C.flare(a, 0.5, 0.30, self.W * 0.22, (1.0, 0.82, 0.44), 0.16)


def shots():
    return [
        (0.0, 3.0, lambda f, p, t, d: f.sh_open_dark(p, t, d)),
        (3.0, 4.0, lambda f, p, t, d: f.sh_open_stadium(p, t, d)),
        (7.0, 3.4, lambda f, p, t, d: f.sh_three_lines(p, t, d)),
        (10.4, 3.6, lambda f, p, t, d: f.sh_date(p, t, d)),
        (14.0, 2.6, lambda f, p, t, d: f.sh_team_slam(p, t, d, "falcons")),
        (16.6, 7.4, lambda f, p, t, d: f.sh_team_card(p, t, d, "falcons")),
        (24.0, 2.6, lambda f, p, t, d: f.sh_team_slam(p, t, d, "lions")),
        (26.6, 7.4, lambda f, p, t, d: f.sh_team_card(p, t, d, "lions")),
        (34.0, 2.6, lambda f, p, t, d: f.sh_team_slam(p, t, d, "dolphins")),
        (36.6, 7.4, lambda f, p, t, d: f.sh_team_card(p, t, d, "dolphins")),
        (44.0, 3.0, lambda f, p, t, d: f.sh_slogan(p, t, d, "catch", "WHO WILL RULE", "THE PITCH?", "gold", 1.0)),
        (47.0, 3.0, lambda f, p, t, d: f.sh_slogan(p, t, d, "bowler", "WHO WILL LIFT", "THE TROPHY?", "night", 1.0)),
        (50.0, 3.0, lambda f, p, t, d: f.sh_three_short(p, t, d)),
        (53.0, 3.0, lambda f, p, t, d: f.sh_trophy_final(p, t, d)),
        (56.0, 4.0, lambda f, p, t, d: f.sh_endcard(p, t, d)),
    ]


SIZES = {"1080": (1920, 1080), "1440": (2560, 1440), "4k": (3840, 2160)}


def render(path, W=1920, H=1080, crf=20, maxrate="8M"):
    S = shots()
    total = S[-1][0] + S[-1][1]
    nframes = int(round(total * 24))
    film = Film(W, H)
    log = os.path.join(ROOT, "build", "ffmpeg_final.log")
    cmd = [FFMPEG, "-y", "-nostats", "-loglevel", "warning", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", "24", "-i", "-", "-an",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
           "-maxrate", maxrate, "-bufsize", "16M", "-x264-params", "aq-mode=3",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "5.1" if H > 1440 else "4.2",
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
        if idx > 0 and lt < 0.08:
            frame = frame + (1 - lt / 0.08) * 0.26
        fade = 0.0
        if t < 0.5:
            fade = 1 - t / 0.5
        if t > total - 1.1:
            fade = (t - (total - 1.1)) / 1.1
        frame = np.clip(frame, 0, 1) * film.vig
        frame = film.grain(frame, n, 0.017)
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
    print("\r  done: %s  (%dx%d)" % (path, W, H))


def stills(size="1080"):
    S = shots()
    film = Film(640, 360, 24)
    ts = [1.6, 5.0, 8.2, 12.0, 15.2, 20.0, 25.2, 30.0, 35.2, 40.0, 45.5, 48.5,
          51.5, 54.6, 58.4]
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
        a = film.grain(a, int(t * 24), 0.017)
        tiles.append(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)))
    tw, th = 480, 270
    sheet = Image.new("RGB", (tw * 5, th * 3))
    for i, im in enumerate(tiles):
        sheet.paste(im.resize((tw, th), Image.LANCZOS), ((i % 5) * tw, (i // 5) * th))
    out = os.path.join(ROOT, "build", "qc_final.png")
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "render"
    size = sys.argv[2] if len(sys.argv) > 2 else "1080"
    W, H = SIZES.get(size, SIZES["1080"])
    if mode == "stills":
        stills()
    else:
        name = "Cricket2026_InterHouse_60s_4K_16x9.mp4" if H >= 2160 else \
               "Cricket2026_InterHouse_60s_16x9.mp4"
        render(os.path.join(OUT, name), W, H,
               crf=21 if H >= 2160 else 20, maxrate="9M" if H >= 2160 else "8M")

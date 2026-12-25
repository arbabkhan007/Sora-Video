#!/usr/bin/env python3
"""
film.py - cricket-2026: three-team tournament trailer (Big Bash / PSL energy).

usage: python3 build/film.py master|promo30|teaser15|reel|stills [name]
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
TITLE = "CRICKET TOURNAMENT 2026"
DATE = "30 DECEMBER 2026"
VENUE = "SAEED SPORTS CITY  \u00b7  LAHORE"

TEAMS = {
    "falcons": dict(num="TEAM 01", name=["FALCON", "STRIKERS"], grade="GRADE 8",
                    captain="MUHAMMAD ARBAB KHAN", tag="STRIKE FAST. FLY HIGH. WIN BIG!",
                    plate="bowler", g="gold", accent=(1.00, 0.80, 0.22), glow=(1.0, 0.72, 0.20)),
    "lions": dict(num="TEAM 02", name=["LION", "KINGS"], grade="GRADES 9 & 10",
                  captain="AMIR RASHEED", tag="RULE WITH COURAGE. ROAR FOR VICTORY!",
                  plate="celebration", g="red", accent=(1.00, 0.34, 0.20), glow=(1.0, 0.26, 0.12)),
    "dolphins": dict(num="TEAM 03", name=["DOLPHIN", "WARRIORS"], grade="GRADE 7",
                     captain="RASHID ASHIQ", tag="RIDE THE WAVE. RULE THE GAME!",
                     plate="catch", g="green", accent=(0.30, 1.00, 0.58), glow=(0.16, 1.0, 0.52)),
}


# ------------------------------------------------------------------ film
class Film:
    def __init__(self, W=1920, H=1080, fps=24, vertical=False):
        self.W, self.H, self.fps, self.vertical = W, H, fps, vertical
        self.bank = C.Bank(3)
        self.grain = C.Grain(W, H)
        self.vig = C.vignette(W, H, 0.34 if not vertical else 0.28, 2.2)
        self.streaks = C.Streaks(W, H)
        self.k = H / 1080.0
        self.cx, self.cy = W / 2, H / 2
        self._sp = {}

    # ---------------------------------------------------------- building blocks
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
            s = self.fit(text, font, int(size * self.k), tracking, max_w or self.W * 0.9) \
                if max_w else int(size * self.k)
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

    # ---------------------------------------------------------- shots
    def sh_open(self, p, t, d):
        a = np.zeros((self.H, self.W, 3), np.float32)
        a[:] = np.array([0.010, 0.011, 0.016], np.float32)
        a = self.streaks.draw(a, t * 0.7, 0.55 * C.span(p, 0.0, 0.5), (1.0, 0.80, 0.45))
        k = self.word("s0k", SCHOOL, C.F_BARLOW_B, 40, 0.42, "white", glow=10)
        k.draw(a, self.cx, self.cy - 20 * self.k, alpha=C.span(p, 0.15, 0.6))
        rw = self.W * 0.16 * C.ease_out(C.span(p, 0.2, 0.8))
        C.bar(a, self.cx - rw / 2, self.cy + 34 * self.k, rw, 3, 0.85, (1.0, 0.80, 0.32))
        return C.flare(a, 0.5, 0.5, self.W * 0.25, (1.0, 0.78, 0.42), 0.25 * C.span(p, 0.1, 0.9))

    def sh_teams(self, p, t, d):
        a = self.bg("stadium_night", 1.30 - 0.18 * C.ease_out(p), 0.5, 0.5, "night", 0.18, 0.20, t)
        w = self.word("s1", "THREE TEAMS.", C.F_ANTON, 150, 0.01, "white", self.W * 0.86,
                      depth=6, glow=18)
        w.draw(a, self.cx, self.cy + 10 * self.k, alpha=C.span(p, 0.0, 0.14),
               scale=C.lerp(1.24, 1.0, C.ease_out_back(C.span(p, 0.0, 0.34), 1.8)),
               sweep=C.span(p, 0.06, 0.55))
        return a

    def sh_cup(self, p, t, d):
        a = self.bg("crowd", 1.26 - 0.14 * C.ease_out(p), 0.5, 0.52, "gold", 0.22, 0.26, t)
        w = self.word("s2", "ONE CUP.", C.F_ANTON, 168, 0.01, "gold", self.W * 0.86,
                      depth=8, glow=22)
        w.draw(a, self.cx, self.cy, alpha=C.span(p, 0.0, 0.12),
               scale=C.lerp(1.26, 1.0, C.ease_out_back(C.span(p, 0.0, 0.32), 1.9)),
               sweep=C.span(p, 0.05, 0.5))
        return C.flare(a, 0.5, 0.42, self.W * 0.30, (1.0, 0.76, 0.34), 0.20 * C.span(p, 0.0, 0.5))

    def sh_champion(self, p, t, d):
        a = self.bg("batsman", 1.24 - 0.16 * C.ease_out(p), 0.52, 0.48, "cool", 0.10, 0.22, t)
        w = self.word("s3", "ONE CHAMPION.", C.F_ANTON, 142, 0.01, "white", self.W * 0.88,
                      depth=7, glow=20)
        w.draw(a, self.cx, self.cy + 20 * self.k, alpha=C.span(p, 0.0, 0.12),
               scale=C.lerp(1.20, 1.0, C.ease_out_back(C.span(p, 0.0, 0.30), 1.7)),
               sweep=C.span(p, 0.04, 0.5))
        return a

    def sh_title(self, p, t, d):
        a = np.zeros((self.H, self.W, 3), np.float32)
        a[:] = np.array([0.014, 0.014, 0.020], np.float32)
        a = self.streaks.draw(a, t, 0.30 * (1 - C.span(p, 0.6, 1.0)), (1.0, 0.74, 0.36))
        C.bar(a, 0, self.H * 0.5 - 3, self.W, 6, 0.10, (1.0, 0.78, 0.36))
        k = self.word("t0", SCHOOL, C.F_BARLOW_B, 38, 0.44, "white", glow=10)
        k.draw(a, self.cx, self.H * 0.325, alpha=C.span(p, 0.05, 0.35))
        tw = self.word("t1", "CRICKET", C.F_ANTON, 190, 0.02, "gold", self.W * 0.62, depth=9, glow=26)
        tw.draw(a, self.cx, self.H * 0.475, alpha=C.span(p, 0.02, 0.20),
                scale=C.lerp(1.15, 1.0, C.ease_out_back(C.span(p, 0.02, 0.32), 1.6)),
                sweep=C.span(p, 0.05, 0.5))
        t2 = self.word("t2", "TOURNAMENT 2026", C.F_BEBAS, 128, 0.14, "white", self.W * 0.66,
                       depth=4, glow=16)
        t2.draw(a, self.cx, self.H * 0.615, alpha=C.span(p, 0.12, 0.34),
                scale=C.lerp(1.10, 1.0, C.ease_out_back(C.span(p, 0.12, 0.42), 1.5)),
                sweep=C.span(p, 0.2, 0.7))
        v = self.word("t3", VENUE, C.F_BARLOW_B, 46, 0.34, "white", glow=10)
        v.draw(a, self.cx, self.H * 0.725, alpha=C.span(p, 0.26, 0.5))
        return C.flare(a, 0.5, 0.48, self.W * 0.22, (1.0, 0.80, 0.40), 0.18 * C.span(p, 0.0, 0.4))

    def sh_team(self, p, t, d, team):
        T = TEAMS[team]
        a = self.bg(T["plate"], 1.22 - 0.14 * C.ease_out(p), 0.44 if not self.vertical else 0.5, 0.5,
                    T["g"], 0.22, 0.22, t)
        # team-coloured wash on the left
        if not self.vertical:
            xw = np.linspace(0, 1, self.W, dtype=np.float32)
            wsh = np.clip(1 - xw / 0.62, 0, 1) ** 1.4
            a = a * (1 - 0.55 * wsh[None, :, None]) + \
                np.array(T["accent"], np.float32) * (0.16 * wsh[None, :, None])
        e = C.ease_out(p)
        if self.vertical:
            cx = self.W * 0.5
            chh = self.H * 0.56
            cw = chh * 0.5
            cy = self.H * 0.545
            x0 = cx - cw / 2
            name_y = self.H * 0.135
            cap_y = self.H * 0.905
        else:
            cw = self.H * 0.40
            chh = cw * 2.0
            x0 = self.W - cw - self.W * 0.042
            cy = self.H * 0.5
            name_y = self.H * 0.44
            cap_y = self.H * 0.735
        cr = self.crest(team)
        scl = chh / cr.h
        cr.draw(a, x0 + cw / 2 + (1 - e) * self.W * 0.10, cy, alpha=C.span(p, 0.05, 0.30),
                scale=scl)
        C.flare(a, (x0 + cw / 2) / self.W, 0.5, cw * 0.9, T["glow"], 0.30 * C.span(p, 0.05, 0.4))

        lx = self.W * 0.075 if not self.vertical else self.W * 0.5
        align = "left" if not self.vertical else "center"
        num = self.word("n" + team, T["num"], C.F_BARLOW_B, 34, 0.5, "white", glow=8)
        grd = self.word("g" + team, T["grade"], C.F_BARLOW_B, 38, 0.38, "white", glow=8)
        n1 = self.word("a" + team, T["name"][0], C.F_ANTON, 128, 0.01, "gold",
                       self.W * (0.46 if not self.vertical else 0.9), depth=7, glow=20,
                       glow_color=T["glow"])
        n2 = self.word("b" + team, T["name"][1], C.F_ANTON, 128, 0.01, "white",
                       self.W * (0.46 if not self.vertical else 0.9), depth=7, glow=18,
                       glow_color=T["glow"])
        cap_lbl = self.word("cl" + team, "CAPTAIN", C.F_BARLOW_B, 26, 0.5, "white", glow=6)
        cap = self.word("c" + team, T["captain"], C.F_BEBAS, 62, 0.10, "white",
                        self.W * (0.44 if not self.vertical else 0.86), depth=2, glow=12)
        tag = self.word("tg" + team, T["tag"], C.F_BARLOW_B, 33, 0.20, "white",
                        self.W * (0.46 if not self.vertical else 0.9), glow=8)

        def place(sp, x, y, al, sc=1.0):
            if align == "center":
                sp.draw(a, x, y, alpha=al, scale=sc)
            else:
                sp.draw(a, x + sp.w * sc / 2, y, alpha=al, scale=sc)

        if not self.vertical:
            a0 = C.span(p, 0.06, 0.28)
            place(num, self.W * 0.075, self.H * 0.245, a0)
            place(n1, self.W * 0.075, self.H * 0.345, C.span(p, 0.08, 0.26),
                  C.lerp(1.14, 1.0, C.ease_out_back(C.span(p, 0.08, 0.34), 1.7)))
            place(n2, self.W * 0.075, self.H * 0.475, C.span(p, 0.13, 0.31),
                  C.lerp(1.14, 1.0, C.ease_out_back(C.span(p, 0.13, 0.39), 1.7)))
            rw = self.W * 0.30 * C.ease_out(C.span(p, 0.2, 0.5))
            C.bar(a, self.W * 0.075, self.H * 0.548, rw, 3, 0.9, T["accent"])
            place(grd, self.W * 0.075, self.H * 0.625, C.span(p, 0.26, 0.44))
            place(cap_lbl, self.W * 0.075, self.H * 0.705, C.span(p, 0.3, 0.46) * 0.85)
            place(cap, self.W * 0.075, self.H * 0.775, C.span(p, 0.32, 0.5) * 0.98,
                  C.lerp(1.08, 1.0, C.ease_out(C.span(p, 0.32, 0.55))))
            place(tag, self.W * 0.075, self.H * 0.865, C.span(p, 0.4, 0.6) * 0.95)
        else:
            place(num, self.W * 0.5, self.H * 0.034, C.span(p, 0.06, 0.26))
            place(n1, self.W * 0.5, self.H * 0.104, C.span(p, 0.08, 0.26),
                  C.lerp(1.12, 1.0, C.ease_out_back(C.span(p, 0.08, 0.34), 1.7)))
            place(n2, self.W * 0.5, self.H * 0.158, C.span(p, 0.12, 0.30),
                  C.lerp(1.12, 1.0, C.ease_out_back(C.span(p, 0.12, 0.38), 1.7)))
            place(grd, self.W * 0.5, self.H * 0.882, C.span(p, 0.3, 0.5))
            place(cap_lbl, self.W * 0.5, self.H * 0.920, C.span(p, 0.34, 0.5) * 0.85)
            place(cap, self.W * 0.5, self.H * 0.958, C.span(p, 0.36, 0.54) * 0.95)
        return a

    def sh_action(self, p, t, d, plate, word, g="gold"):
        a = self.bg(plate, 1.18 - 0.12 * C.ease_out(p), 0.5, 0.5, g, 0.18, 0.30, t)
        xw = np.linspace(0, 1, self.H, dtype=np.float32)[:, None]
        bandm = np.exp(-((xw - 0.66) ** 2) / (2 * 0.10 ** 2))
        a *= (1 - 0.45 * bandm[..., None])
        w = self.word("act" + word, word, C.F_ANTON, 170, 0.02, "gold", self.W * 0.80, depth=9, glow=24)
        w.draw(a, self.cx, self.H * 0.72, alpha=C.span(p, 0.02, 0.16),
               scale=C.lerp(1.22, 1.0, C.ease_out_back(C.span(p, 0.02, 0.30), 1.8)),
               sweep=C.span(p, 0.05, 0.55))
        return a

    def sh_trophy(self, p, t, d):
        a = self.bg("trophy", 1.16 - 0.10 * C.ease_out(p), 0.5, 0.5, "victory", 0.10, 0.26, t)
        k = self.word("tr0", "THE CUP AWAITS", C.F_BARLOW_B, 34, 0.46, "white", glow=10)
        k.draw(a, self.cx, self.H * 0.205, alpha=C.span(p, 0.08, 0.3))
        w = self.word("tr1", "WHO TAKES IT?", C.F_ANTON, 150, 0.01, "gold", self.W * 0.86, depth=8, glow=24)
        w.draw(a, self.cx, self.H * 0.855, alpha=C.span(p, 0.12, 0.3),
               scale=C.lerp(1.20, 1.0, C.ease_out_back(C.span(p, 0.12, 0.4), 1.7)),
               sweep=C.span(p, 0.16, 0.7))
        return C.flare(a, 0.5, 0.36, self.W * 0.26, (1.0, 0.78, 0.36), 0.22)

    def sh_announce(self, p, t, d):
        a = self.bg("pitch", 1.22 - 0.10 * C.ease_out(p), 0.5, 0.55, "night", 0.42, 0.24, t)
        pp = C.clamp(p * (10.0 / max(d, 0.6)))
        pw = self.W * (0.86 if not self.vertical else 0.92)
        ph = self.H * (0.60 if not self.vertical else 0.46)
        py = self.H * (0.5 if not self.vertical else 0.5)
        top = py - ph / 2
        C.panel(a, self.cx, py, pw, ph, alpha=0.62 * C.span(pp, 0.0, 0.12), radius=18)
        inner = pw * 0.9
        k = self.word("an0", SCHOOL, C.F_BARLOW_B, 32, 0.42, "white", self.W * 0.80, glow=8)
        k.draw(a, self.cx, top + ph * 0.14, alpha=C.span(pp, 0.06, 0.2) * 0.95)
        d1 = self.word("an1", DATE, C.F_ANTON, 148, 0.02, "gold", inner, depth=9, glow=26)
        d1.draw(a, self.cx, top + ph * 0.34, alpha=C.span(pp, 0.10, 0.24),
                scale=C.lerp(1.16, 1.0, C.ease_out_back(C.span(pp, 0.10, 0.32), 1.7)),
                sweep=C.span(pp, 0.14, 0.62))
        rw = inner * 0.86 * C.ease_out(C.span(pp, 0.18, 0.4))
        C.bar(a, self.cx - rw / 2, top + ph * 0.455, rw, 3, 0.9, (1.0, 0.80, 0.32))
        v = self.word("an2", VENUE, C.F_BEBAS, 96, 0.10, "white", inner, depth=4, glow=14)
        v.draw(a, self.cx, top + ph * 0.60, alpha=C.span(pp, 0.24, 0.4),
               scale=C.lerp(1.10, 1.0, C.ease_out_back(C.span(pp, 0.24, 0.46), 1.5)),
               sweep=C.span(pp, 0.3, 0.7))
        tt = self.word("an3", TITLE, C.F_BARLOW_B, 44, 0.34, "white", self.W * 0.84, glow=10)
        tt.draw(a, self.cx, top + ph * 0.755, alpha=C.span(pp, 0.34, 0.5) * 0.95)
        b = self.word("an4", "3 TEAMS  \u00b7  1 CUP  \u00b7  ONE CHAMPION", C.F_BARLOW_B, 34, 0.24,
                      "white", self.W * 0.80, glow=8)
        b.draw(a, self.cx, top + ph * 0.875, alpha=C.span(pp, 0.44, 0.6) * 0.95)
        return C.flare(a, 0.5, 0.35, self.W * 0.22, (1.0, 0.80, 0.40), 0.16 * C.span(pp, 0.1, 0.5))

    def sh_finale(self, p, t, d):
        a = self.bg("fireworks", 1.10 + 0.08 * C.ease_out(p), 0.5, 0.45, "victory", 0.14, 0.30, t)
        e = C.ease_out(p)
        if not self.vertical:
            w = self.word("f0", "LET THE GAMES BEGIN!", C.F_ANTON, 130, 0.01, "white",
                          self.W * 0.88, depth=7, glow=22)
            w.draw(a, self.cx, self.H * 0.20, alpha=C.span(p, 0.04, 0.2),
                   scale=C.lerp(1.18, 1.0, C.ease_out_back(C.span(p, 0.04, 0.34), 1.7)),
                   sweep=C.span(p, 0.08, 0.5))
            bh = self.H * 0.40
            gap = self.W * 0.022
            tot = sum(bh * (self.crest(h).w / self.crest(h).h) for h in TEAMS) + gap * 2
            x = self.cx - tot / 2
            for i, h in enumerate(TEAMS):
                cr = self.crest(h)
                s = bh / cr.h
                ww = cr.w * s
                ap = C.span(p, 0.16 + 0.06 * i, 0.34 + 0.06 * i)
                cr.draw(a, x + ww / 2, self.H * 0.56 + (1 - C.ease_out(ap)) * self.H * 0.04,
                        alpha=ap, scale=s)
                C.flare(a, (x + ww / 2) / self.W, 0.56, ww * 0.7, TEAMS[h]["glow"], 0.22 * ap)
                x += ww + gap
            k = self.word("f1", SCHOOL, C.F_BARLOW_B, 34, 0.42, "white", glow=8)
            k.draw(a, self.cx, self.H * 0.845, alpha=C.span(p, 0.4, 0.6) * 0.9)
            s2 = self.word("f2", "30 DECEMBER 2026  \u00b7  SAEED SPORTS CITY, LAHORE", C.F_BARLOW_B,
                           36, 0.24, "white", self.W * 0.86, glow=10)
            s2.draw(a, self.cx, self.H * 0.905, alpha=C.span(p, 0.46, 0.66) * 0.95)
        else:
            w = self.word("f0", "LET'S PLAY!", C.F_ANTON, 110, 0.01, "white", self.W * 0.86,
                          depth=6, glow=20)
            w.draw(a, self.cx, self.H * 0.09, alpha=C.span(p, 0.04, 0.2),
                   scale=C.lerp(1.16, 1.0, C.ease_out_back(C.span(p, 0.04, 0.34), 1.7)))
            bh = self.H * 0.30
            gap = self.W * 0.022
            tot = sum(bh * (self.crest(h).w / self.crest(h).h) for h in TEAMS) + gap * 2
            x = self.cx - tot / 2
            for i, h in enumerate(TEAMS):
                cr = self.crest(h)
                s = bh / cr.h
                ww = cr.w * s
                ap = C.span(p, 0.14 + 0.05 * i, 0.3 + 0.05 * i)
                cr.draw(a, x + ww / 2, self.H * 0.45, alpha=ap, scale=s)
                x += ww + gap
            s2 = self.word("f2", "30 DEC 2026", C.F_BEBAS, 74, 0.12, "gold", self.W * 0.8,
                           depth=3, glow=14)
            s2.draw(a, self.cx, self.H * 0.72, alpha=C.span(p, 0.4, 0.6))
            s3 = self.word("f3", "SAEED SPORTS CITY, LAHORE", C.F_BARLOW_B, 40, 0.26, "white",
                           self.W * 0.86, glow=8)
            s3.draw(a, self.cx, self.H * 0.79, alpha=C.span(p, 0.46, 0.66) * 0.95)
        return C.flare(a, 0.5, 0.18, self.W * 0.24, (1.0, 0.84, 0.45), 0.20 * C.ease_out(p))


# ------------------------------------------------------------------ timelines
def master_shots():
    return [
        (0.0, 1.2, lambda f, p, t, d: f.sh_open(p, t, d)),
        (1.2, 2.2, lambda f, p, t, d: f.sh_teams(p, t, d)),
        (3.4, 2.2, lambda f, p, t, d: f.sh_cup(p, t, d)),
        (5.6, 2.2, lambda f, p, t, d: f.sh_champion(p, t, d)),
        (7.8, 2.4, lambda f, p, t, d: f.sh_title(p, t, d)),
        (10.2, 6.0, lambda f, p, t, d: f.sh_team(p, t, d, "falcons")),
        (16.2, 6.0, lambda f, p, t, d: f.sh_team(p, t, d, "lions")),
        (22.2, 6.0, lambda f, p, t, d: f.sh_team(p, t, d, "dolphins")),
        (28.2, 3.0, lambda f, p, t, d: f.sh_action(p, t, d, "pitch", "POWER")),
        (31.2, 3.0, lambda f, p, t, d: f.sh_action(p, t, d, "bowler", "PACE")),
        (34.2, 3.0, lambda f, p, t, d: f.sh_action(p, t, d, "batsman", "SKILL")),
        (37.2, 3.0, lambda f, p, t, d: f.sh_action(p, t, d, "celebration", "PASSION", "gold")),
        (40.2, 6.0, lambda f, p, t, d: f.sh_trophy(p, t, d)),
        (46.2, 9.0, lambda f, p, t, d: f.sh_announce(p, t, d)),
        (55.2, 4.8, lambda f, p, t, d: f.sh_finale(p, t, d)),
    ]


def promo30_shots():
    return [
        (0.0, 1.0, lambda f, p, t, d: f.sh_open(p, t, d)),
        (1.0, 2.0, lambda f, p, t, d: f.sh_teams(p, t, d)),
        (3.0, 1.8, lambda f, p, t, d: f.sh_cup(p, t, d)),
        (4.8, 2.2, lambda f, p, t, d: f.sh_title(p, t, d)),
        (7.0, 3.0, lambda f, p, t, d: f.sh_team(p, t, d, "falcons")),
        (10.0, 3.0, lambda f, p, t, d: f.sh_team(p, t, d, "lions")),
        (13.0, 3.0, lambda f, p, t, d: f.sh_team(p, t, d, "dolphins")),
        (16.0, 2.0, lambda f, p, t, d: f.sh_action(p, t, d, "batsman", "POWER")),
        (18.0, 2.0, lambda f, p, t, d: f.sh_action(p, t, d, "bowler", "PACE")),
        (20.0, 2.0, lambda f, p, t, d: f.sh_action(p, t, d, "celebration", "PASSION")),
        (22.0, 3.6, lambda f, p, t, d: f.sh_trophy(p, t, d)),
        (25.6, 4.4, lambda f, p, t, d: f.sh_announce(p, t, d)),
    ]


def teaser15_shots():
    return [
        (0.0, 0.8, lambda f, p, t, d: f.sh_open(p, t, d)),
        (0.8, 1.6, lambda f, p, t, d: f.sh_teams(p, t, d)),
        (2.4, 1.8, lambda f, p, t, d: f.sh_cup(p, t, d)),
        (4.2, 2.0, lambda f, p, t, d: f.sh_team(p, t, d, "falcons")),
        (6.2, 2.0, lambda f, p, t, d: f.sh_team(p, t, d, "lions")),
        (8.2, 2.0, lambda f, p, t, d: f.sh_team(p, t, d, "dolphins")),
        (10.2, 2.0, lambda f, p, t, d: f.sh_action(p, t, d, "fireworks", "THE CUP")),
        (12.2, 2.8, lambda f, p, t, d: f.sh_announce(p, t, d)),
    ]


def reel_shots():
    return [
        (0.0, 1.0, lambda f, p, t, d: f.sh_open(p, t, d)),
        (1.0, 1.6, lambda f, p, t, d: f.sh_teams(p, t, d)),
        (2.6, 1.6, lambda f, p, t, d: f.sh_cup(p, t, d)),
        (4.2, 1.4, lambda f, p, t, d: f.sh_title(p, t, d)),
        (5.6, 4.0, lambda f, p, t, d: f.sh_team(p, t, d, "falcons")),
        (9.6, 4.0, lambda f, p, t, d: f.sh_team(p, t, d, "lions")),
        (13.6, 4.0, lambda f, p, t, d: f.sh_team(p, t, d, "dolphins")),
        (17.6, 1.8, lambda f, p, t, d: f.sh_action(p, t, d, "celebration", "PASSION")),
        (19.4, 4.0, lambda f, p, t, d: f.sh_announce(p, t, d)),
        (23.4, 4.6, lambda f, p, t, d: f.sh_finale(p, t, d)),
    ]


# ------------------------------------------------------------------ render
def render(name, shots, W, H, fps, path, vertical=False, crf=20, maxrate="8M"):
    total = shots[-1][0] + shots[-1][1]
    nframes = int(round(total * fps))
    film = Film(W, H, fps, vertical)
    log = os.path.join(ROOT, "build", "ffmpeg_%s.log" % name)
    cmd = [FFMPEG, "-y", "-nostats", "-loglevel", "warning", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(fps), "-i", "-",
           "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
           "-maxrate", maxrate, "-bufsize", "16M", "-x264-params", "aq-mode=3",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.2",
           "-movflags", "+faststart", path]
    errf = open(log, "wb")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=errf)
    for n in range(nframes):
        t = n / fps
        idx = len(shots) - 1
        for i, (s, d, _) in enumerate(shots):
            if t < s + d:
                idx = i
                break
        s, d, fn = shots[idx]
        p = C.clamp((t - s) / d)
        frame = fn(film, p, t - s, d)
        # cut flash: quick white bloom in the first frames of each shot
        lt = t - s
        if idx > 0 and lt < 0.10:
            frame = frame + (1 - lt / 0.10) * 0.35
        fade = 0.0
        if t < 0.5:
            fade = 1 - t / 0.5
        if t > total - 0.9:
            fade = (t - (total - 0.9)) / 0.9
        frame = np.clip(frame, 0, 1) * film.vig
        frame = film.grain(frame, n, 0.020)
        if fade > 0:
            frame = frame * (1 - fade)
        proc.stdin.write((np.clip(frame, 0, 1) * 255).astype(np.uint8).tobytes())
        if n % 24 == 0:
            sys.stdout.write("\r  %s %5.1fs / %.1fs" % (name, t, total))
            sys.stdout.flush()
    proc.stdin.close()
    proc.wait()
    errf.close()
    if proc.returncode != 0:
        print("\nffmpeg error:\n" + open(log, "rb").read().decode("utf-8", "ignore")[-2000:])
        raise SystemExit(1)
    print("\r  %s done: %s (%.1fs)" % (name, path, total))


def stills():
    shots = master_shots()
    film = Film(640, 360, 24, False)
    times = [0.6, 2.0, 4.6, 6.6, 9.0, 12.5, 18.5, 24.5, 29.5, 32.5, 41.5, 44.0, 50.0, 53.0, 57.5, 59.0]
    tiles = []
    idx = 0
    for t in times:
        while idx < len(shots) - 1 and t >= shots[idx][0] + shots[idx][1]:
            idx += 1
        s, d, fn = shots[idx]
        p = C.clamp((t - s) / d)
        a = fn(film, p, t - s, d)
        a = np.clip(a, 0, 1) * film.vig
        a = film.grain(a, int(t * 24), 0.02)
        tiles.append(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)))
    tw, th = 480, 270
    sheet = Image.new("RGB", (tw * 4, th * 4))
    for i, im in enumerate(tiles):
        sheet.paste(im.resize((tw, th), Image.LANCZOS), ((i % 4) * tw, (i // 4) * th))
    out = os.path.join(ROOT, "build", "qc_sheet.png")
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "master"
    if which == "stills":
        stills()
    elif which == "master":
        render("master", master_shots(), 1920, 1080, 24,
               os.path.join(OUT, "Cricket2026_60s_16x9.mp4"))
    elif which == "promo30":
        render("promo30", promo30_shots(), 1920, 1080, 24,
               os.path.join(OUT, "Cricket2026_30s_16x9.mp4"))
    elif which == "teaser15":
        render("teaser15", teaser15_shots(), 1920, 1080, 24,
               os.path.join(OUT, "Cricket2026_15s_teaser_16x9.mp4"))
    elif which == "reel":
        render("reel", reel_shots(), 1080, 1920, 24,
               os.path.join(OUT, "Cricket2026_reel_9x16.mp4"), vertical=True)

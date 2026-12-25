#!/usr/bin/env python3
"""core.py - cricket-2026: type engine, light, motion helpers (fast paths only)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")
CACHE = os.path.join(ROOT, "build", "cache")
os.makedirs(CACHE, exist_ok=True)

F_ANTON = os.path.join(FONTS, "Anton-Regular.ttf")
F_BEBAS = os.path.join(FONTS, "BebasNeue-Regular.ttf")
F_ARCHIVO = os.path.join(FONTS, "ArchivoBlack-Regular.ttf")
F_BARLOW = os.path.join(FONTS, "BarlowCondensed-SemiBold.ttf")
F_BARLOW_B = os.path.join(FONTS, "BarlowCondensed-Bold.ttf")

W, H = 1920, 1080


def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)


def lerp(a, b, t):
    return a + (b - a) * t


def span(t, a, b):
    return clamp((t - a) / (b - a)) if b > a else (1.0 if t >= b else 0.0)


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_out_back(t, s=1.7):
    t = clamp(t) - 1.0
    return 1 + t * t * ((s + 1) * t + s)


def ease_in(t):
    return clamp(t) ** 2


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ sprites
GOLD = [(0.00, (1.00, 0.99, 0.90)), (0.18, (1.00, 0.92, 0.56)),
        (0.44, (1.00, 0.78, 0.20)), (0.58, (0.92, 0.62, 0.10)),
        (0.74, (1.00, 0.86, 0.38)), (1.00, (0.86, 0.55, 0.09))]
WHITE = [(0.00, (1.0, 1.0, 1.0)), (0.60, (0.99, 0.99, 1.0)), (1.00, (0.84, 0.88, 0.94))]


def _vgrad(h, w, stops):
    ys = np.arange(h, dtype=np.float32)[:, None] / max(1, h - 1)
    cols = np.zeros((h, w, 3), np.float32)
    for i in range(len(stops) - 1):
        a, ca = stops[i]
        b, cb = stops[i + 1]
        m = (ys[:, 0] >= a) & (ys[:, 0] <= b)
        if not m.any():
            continue
        t = ((ys[m, 0] - a) / max(b - a, 1e-6))[:, None]
        cols[m] = (np.array(ca, np.float32) * (1 - t) + np.array(cb, np.float32) * t)[:, None, :]
    return cols


def text_mask(text, font, size, tracking=0.0, italic=0.0, pad=8, ss=1):
    f = ImageFont.truetype(font, size)
    asc, desc = f.getmetrics()
    widths = [f.getlength(ch) for ch in text]
    tw = int(sum(widths) + tracking * size * max(0, len(text) - 1))
    th = asc + desc
    im = Image.new("L", (tw + pad * 2, th + pad * 2), 0)
    d = ImageDraw.Draw(im)
    x = pad
    for ch, cw in zip(text, widths):
        d.text((x, pad), ch, font=f, fill=255)
        x += cw + tracking * size
    if italic:
        im = im.transform(im.size, Image.AFFINE, (1, -italic, italic * (th + pad * 2) * 0.5, 0, 1, 0),
                          resample=Image.BICUBIC)
    bb = im.getbbox()
    return im.crop(bb) if bb else im


class Sprite:
    def __init__(self, text=None, font=F_ANTON, size=120, tracking=0.0, fill="gold",
                 italic=0.0, depth=0, outline=3, glow=14, glow_color=(1.0, 0.66, 0.18),
                 shadow=0.0, image=None):
        self._scaled = {}
        self.scale_q = 0.04
        if image is not None:
            a = np.asarray(image, np.float32) / 255.0
            self.rgb, self.alpha = a[..., :3], a[..., 3]
            self.h, self.w = self.alpha.shape
            return
        m = np.asarray(text_mask(text, font, size, tracking, italic,
                                 pad=depth + outline + 3), np.float32) / 255.0
        h, w = m.shape
        base = np.zeros((h, w, 3), np.float32)
        if fill == "gold":
            base[:] = _vgrad(h, w, GOLD)
        elif fill == "white":
            base[:] = _vgrad(h, w, WHITE)
        elif isinstance(fill, str):
            base[:] = np.array([1.0, 1.0, 1.0], np.float32)
        else:
            base[:] = np.array(fill, np.float32)
        alpha = m.copy()
        if depth:
            src = Image.fromarray((m * 255).astype(np.uint8))
            dark = np.array([0.16, 0.07, 0.02], np.float32)
            lit = np.array([0.95, 0.62, 0.16], np.float32)
            for i in range(depth, 0, -1):
                off = src.transform(src.size, Image.AFFINE, (1, 0, 0, 0, 1, -i), resample=Image.BILINEAR)
                om = np.asarray(off, np.float32) / 255.0
                k = i / depth
                base[om > alpha] = dark * (1 - 0.5 * k) + lit * (0.5 * k)
                alpha = np.maximum(alpha, om)
        if shadow:
            sh = Image.fromarray((alpha * 255).astype(np.uint8)).filter(
                ImageFilter.GaussianBlur(size * 0.045 * shadow))
            sh = np.asarray(sh, np.float32) / 255.0 * 0.55
            p = int(size * 0.12 * shadow) + 2
            base = np.pad(base, ((p, p), (p, p), (0, 0)))
            alpha = np.pad(alpha, ((p, p), (p, p)))
            base *= (1 - np.pad(sh, ((p, p), (p, p)))[..., None])
        if outline:
            ol = Image.fromarray((m * 255).astype(np.uint8)).filter(
                ImageFilter.GaussianBlur(outline * 0.5)).point(lambda v: 255 if v > 110 else 0)
            olm = np.asarray(ol, np.float32) / 255.0
            base[olm > alpha] = np.array([0.06, 0.03, 0.01], np.float32)
            alpha = np.maximum(alpha, olm)
        if glow:
            gl = Image.fromarray((m * 255).astype(np.uint8)).filter(
                ImageFilter.GaussianBlur(size * 0.05 + glow * 0.35))
            gl = np.asarray(gl, np.float32) / 255.0
            p = int(size * 0.05 + glow * 0.5) + 2
            base = np.pad(base, ((p, p), (p, p), (0, 0)))
            alpha = np.pad(alpha, ((p, p), (p, p)))
            gm = np.pad(gl, ((p, p), (p, p)))
            base += gm[..., None] * np.array(glow_color, np.float32) * 1.15
        base = np.clip(base, 0, 1)
        self.rgb, self.alpha = base, np.clip(alpha, 0, 1)
        self.h, self.w = alpha.shape

    def at(self, scale):
        q = round(scale / self.scale_q) * self.scale_q
        if q in self._scaled:
            return self._scaled[q]
        w, h = max(1, int(self.w * q)), max(1, int(self.h * q))
        if len(self._scaled) > 24:
            self._scaled.clear()
        rgb = np.asarray(Image.fromarray((self.rgb * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR),
                         np.float32) / 255.0
        a = np.asarray(Image.fromarray((self.alpha * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR),
                       np.float32) / 255.0
        self._scaled[q] = (rgb, a)
        return rgb, a

    def draw(self, frame, cx, cy, alpha=1.0, scale=1.0, sweep=None):
        if alpha <= 0.003:
            return
        rgb, a = self.at(scale)
        h, w = a.shape
        x0, y0 = int(cx - w / 2), int(cy - h / 2)
        X0, Y0 = max(0, x0), max(0, y0)
        X1, Y1 = min(frame.shape[1], x0 + w), min(frame.shape[0], y0 + h)
        if X1 <= X0 or Y1 <= Y0:
            return
        sub_a = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0][..., None] * alpha
        sub_rgb = rgb[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
        if sweep is not None and 0 < sweep < 1:
            xs = np.linspace(0, 1, X1 - X0, dtype=np.float32)[None, :]
            band = np.exp(-((xs - (sweep * 1.6 - 0.3)) ** 2) / (2 * 0.05 ** 2))
            sub_rgb = np.clip(sub_rgb + band[..., None] * 0.9, 0, 1)
        dst = frame[Y0:Y1, X0:X1]
        dst *= (1 - sub_a)
        dst += sub_rgb * sub_a


# ------------------------------------------------------------------ plates
class Plate:
    def __init__(self, path):
        im = Image.open(path).convert("RGB")
        self.raw = im
        w, h = im.size
        f = 2.0 if w < 2000 else 1.0
        self.im = im.resize((int(w * f), int(h * f)), Image.LANCZOS).filter(
            ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=2)) if f > 1 else im
        self.w, self.h = self.im.size

    def view(self, W, Hh, zoom=1.0, cx=0.5, cy=0.5):
        ar = W / Hh
        sw = self.w / zoom
        sh = self.h / zoom
        if sw / sh > ar:
            sw = sh * ar
        else:
            sh = sw / ar
        x0 = clamp(cx * self.w - sw / 2, 0, self.w - sw)
        y0 = clamp(cy * self.h - sh / 2, 0, self.h - sh)
        return self.im.resize((W, Hh), Image.BILINEAR, box=(x0, y0, x0 + sw, y0 + sh))


class Bank:
    def __init__(self, limit=3):
        self.P, self.order, self.limit = {}, [], limit

    def __call__(self, path):
        if path not in self.P:
            self.P[path] = Plate(path)
            self.order.append(path)
            while len(self.order) > self.limit:
                self.P.pop(self.order.pop(0), None)
        return self.P[path]


GRADES = {
    "night":   ((1.02, 1.00, 1.02), (0.004, 0.008, 0.014), 1.06, 1.10),
    "gold":    ((1.12, 1.02, 0.86), (0.012, 0.006, 0.000), 1.04, 1.12),
    "red":     ((1.14, 0.94, 0.90), (0.014, 0.002, 0.002), 1.06, 1.14),
    "green":   ((0.90, 1.10, 0.94), (0.000, 0.010, 0.008), 1.04, 1.12),
    "cool":    ((0.96, 1.00, 1.08), (0.002, 0.006, 0.016), 1.08, 1.06),
    "victory": ((1.08, 1.00, 0.90), (0.008, 0.004, 0.004), 1.02, 1.14),
}


def grade(a, name="night", amount=1.0):
    gain, lift, gamma, sat = GRADES[name]
    if amount != 1.0:
        gain = tuple(1 + (g - 1) * amount for g in gain)
        sat = 1 + (sat - 1) * amount
    lum = (a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722)[..., None]
    a = lum + (a - lum) * sat
    a = a * np.array(gain, np.float32) + np.array(lift, np.float32)
    return np.clip(a, 0, 1) ** (1.0 / gamma)


def contrast(a, k=1.08, pivot=0.42):
    return np.clip((a - pivot) * k + pivot, 0, 1)


def bloom(a, k=0.22, thresh=0.66, radius=10.0):
    Hh, Ww = a.shape[:2]
    small = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
                       .resize((Ww // 4, Hh // 4), Image.BILINEAR), np.float32) / 255.0
    hi = np.maximum(small - thresh, 0) / max(1e-3, 1 - thresh)
    hi = np.asarray(Image.fromarray((hi * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius)),
                    np.float32) / 255.0
    hi = np.asarray(Image.fromarray((hi * 255).astype(np.uint8)).resize((Ww, Hh), Image.BILINEAR),
                    np.float32) / 255.0
    return a + hi * k


def vignette(W, Hh, s=0.36, p=2.2):
    yy, xx = np.mgrid[0:Hh, 0:W].astype(np.float32)
    x = (xx / W - 0.5) * 2
    y = (yy / Hh - 0.5) * 2
    r = np.sqrt(x * x + y * y * 1.1)
    return (1 - s * np.clip(r, 0, 1.5) ** p)[..., None]


class Grain:
    def __init__(self, W, Hh, tiles=5, seed=9):
        r = np.random.default_rng(seed)
        self.t = []
        for _ in range(tiles):
            n = r.standard_normal((Hh // 2, W // 2)).astype(np.float32)
            n = np.asarray(Image.fromarray(((n * 42) + 128).clip(0, 255).astype(np.uint8))
                           .filter(ImageFilter.GaussianBlur(0.5)).resize((W, Hh), Image.BILINEAR),
                           np.float32) - 128
            self.t.append((n / 128)[..., None])

    def __call__(self, a, fi, amt=0.022):
        return a + self.t[fi % len(self.t)] * amt


class Streaks:
    """anamorphic light streaks / speed lines, additive."""

    def __init__(self, W, Hh, seed=21):
        r = np.random.default_rng(seed)
        self.W, self.H, self.t = W, Hh, []
        for k in range(3):
            im = Image.new("L", (W, Hh), 0)
            d = ImageDraw.Draw(im)
            for _ in range(26):
                y = r.uniform(0, Hh)
                x0 = r.uniform(-0.3, 0.8) * W
                ln = r.uniform(0.18, 0.55) * W
                wdt = r.uniform(1, 4)
                d.line([(x0, y), (x0 + ln, y - r.uniform(-40, 40))],
                       fill=int(r.uniform(90, 255)), width=int(wdt))
            im = im.filter(ImageFilter.GaussianBlur(2.2))
            self.t.append(np.asarray(im, np.float32) / 255.0)

    def draw(self, a, tt, alpha=0.5, color=(1.0, 0.86, 0.55), dx=0.0):
        if alpha <= 0.004:
            return a
        src = self.t[int(tt * 9) % 3]
        s = int((dx * self.W) + tt * 120) % self.W
        src = np.roll(src, s, axis=1)
        return a + src[..., None] * np.array(color, np.float32) * alpha


def flare(a, cx, cy, r, color=(1.0, 0.82, 0.5), alpha=0.5):
    if alpha <= 0.004 or r < 2:
        return a
    Hh, Ww = a.shape[:2]
    s = 4
    hh, ww = Hh // s, Ww // s
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    d = np.sqrt(((xx - cx * ww) / (r / s)) ** 2 + ((yy - cy * hh) / (r / s)) ** 2)
    g = np.exp(-d * d * 1.6)
    g = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((Ww, Hh), Image.BILINEAR),
                   np.float32) / 255.0
    return a + g[..., None] * np.array(color, np.float32) * alpha


def panel(a, cx, cy, w, h, alpha=0.72, radius=14, border=(1.0, 0.78, 0.30), bwidth=2):
    if alpha <= 0.004:
        return a
    im = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=(6, 8, 12, int(230 * alpha)),
                        outline=(int(border[0] * 255), int(border[1] * 255), int(border[2] * 255), 235),
                        width=bwidth)
    arr = np.asarray(im, np.float32) / 255.0
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    X0, Y0 = max(0, x0), max(0, y0)
    X1, Y1 = min(a.shape[1], x0 + int(w)), min(a.shape[0], y0 + int(h))
    if X1 <= X0 or Y1 <= Y0:
        return a
    sub = arr[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    al = sub[..., 3:4] * alpha
    a[Y0:Y1, X0:X1] = a[Y0:Y1, X0:X1] * (1 - al) + sub[..., :3] * al
    return a


def bar(a, x, y, w, h, alpha=0.8, color=(1.0, 0.78, 0.28)):
    if alpha <= 0.004:
        return a
    x0, y0 = int(max(0, x)), int(max(0, y))
    x1, y1 = int(min(a.shape[1], x + w)), int(min(a.shape[0], y + h))
    if x1 <= x0 or y1 <= y0:
        return a
    a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - alpha) + np.array(color, np.float32) * alpha
    return a

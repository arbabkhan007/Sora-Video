#!/usr/bin/env python3
"""prep.py - crest cards from the supplied 4K team posters."""
import os
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "source")
CACHE = os.path.join(ROOT, "build", "cache")
os.makedirs(CACHE, exist_ok=True)

POSTERS = {"falcons": "falcons.jpg", "lions": "lions.jpg", "dolphins": "dolphins.jpg"}


def crest(path, height=1700, border=10, glow=46):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    im = im.resize((int(w * height / h), height), Image.LANCZOS)
    w, h = im.size
    radius = int(w * 0.035)
    pad = glow + border
    card = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))

    # soft outer glow
    g = Image.new("L", card.size, 0)
    ImageDraw.Draw(g).rounded_rectangle([pad - glow, pad - glow, pad + w + glow, pad + h + glow],
                                        radius=radius + glow, fill=255)
    g = g.filter(ImageFilter.GaussianBlur(glow * 0.55))
    glow_layer = Image.new("RGBA", card.size, (255, 196, 96, 0))
    glow_layer.putalpha(g.point(lambda v: int(v * 0.85)))
    card = Image.alpha_composite(card, glow_layer)

    # gold frame
    fr = Image.new("L", card.size, 0)
    ImageDraw.Draw(fr).rounded_rectangle([pad - border, pad - border, pad + w + border, pad + h + border],
                                         radius=radius + border, fill=255)
    card.paste(Image.new("RGBA", card.size, (255, 214, 132, 255)), (0, 0), fr)

    # artwork with rounded corners
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    art = im.convert("RGBA")
    art.putalpha(mask)
    card.paste(art, (pad, pad), art)

    # inner highlight line
    hl = Image.new("RGBA", card.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).rounded_rectangle([pad + 6, pad + 6, pad + w - 7, pad + h - 7],
                                         radius=radius, outline=(255, 245, 210, 90), width=2)
    card = Image.alpha_composite(card, hl)
    return card


if __name__ == "__main__":
    for k, f in POSTERS.items():
        c = crest(os.path.join(SRC, f))
        out = os.path.join(CACHE, "crest_%s.png" % k)
        c.save(out)
        print("  %-9s %s" % (k, c.size))

#!/usr/bin/env python3
"""mux.py - attach each soundtrack to its render (video stream copied)."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "output")
FFMPEG = os.environ.get("FFMPEG") or (
    "/tmp/videoenv/node_modules/@ffmpeg-installer/linux-x64/ffmpeg"
    if os.path.exists("/tmp/videoenv/node_modules/@ffmpeg-installer/linux-x64/ffmpeg") else "ffmpeg")

CUTS = {
    "master": "Cricket2026_60s_16x9.mp4",
    "promo30": "Cricket2026_30s_16x9.mp4",
    "teaser15": "Cricket2026_15s_teaser_16x9.mp4",
    "reel": "Cricket2026_reel_9x16.mp4",
}


def mux(name):
    vid = os.path.join(OUT, CUTS[name])
    wav = os.path.join(OUT, "audio_%s.wav" % name)
    tmp = os.path.join(OUT, "_mux_%s.mp4" % name)
    if not (os.path.exists(vid) and os.path.exists(wav)):
        print("  skip %-8s" % name)
        return
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", vid, "-i", wav,
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, vid)
    print("  %-8s -> %s (%.1f MB)" % (name, CUTS[name], os.path.getsize(vid) / 1e6))


if __name__ == "__main__":
    for nm in (sys.argv[1:] or list(CUTS)):
        mux(nm)
